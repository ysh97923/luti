"""
Idempotent post-crop figure HD enhancement pipeline for Weixue textbook entry.

Designed to run automatically after chapter/book figure cropping (zero heavy deps:
uses only Pillow + NumPy). Adaptive mode selection protects colored chart grids,
pastel fills, and real-world photos while making geometry diagrams, tables, and
math labels crisp on HiDPI / Retina displays.

Features:
- Content-aware classification: `diagram` (line art / geometry / charts / tables)
  vs `photo` (continuous-tone photography / shaded 3D objects).
- Gentle Lanczos upscaling for small crops (up to `max_scale`, keeping longest edge
  within `max_edge`), so sub-600px diagrams render sharp without pixelation.
- Chroma-aware paper cleanup: pulls near-white neutral halos to pure #FFFFFF while
  preserving colored gridlines (e.g. light-blue chart grids) and pastel fills.
- Ink-selective darkening + controlled unsharp masking (gentle on photos).
- PNG metadata idempotency marker (`weixue_enhanced=v1`) so repeated runs skip
  already-enhanced figures unless `--force` is passed.
- Automatic OSS size guard (keeps raw PNG <= 3.8 MB, safely under the 4.19 MB raw
  equivalent of the online upload API's 5,592,408-char base64 limit).
"""

import argparse
import concurrent.futures
import glob
import os
import sys
import time
from typing import Iterable, List, Tuple

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, PngImagePlugin

ENHANCE_VERSION = "v4"
META_KEY = "weixue_enhanced"
MAX_PNG_BYTES = 3_800_000  # Safely under online upload base64 cap (~4.19 MB raw)


def classify_image(arr: np.ndarray) -> str:
    """
    Classify cropped figure as 'diagram' or 'photo' using pure-NumPy stats.
    - Diagrams/charts/tables have high share of flat/near-white/pastel pixels and
      a sparse palette of distinct tones.
    - Photos have dense continuous mid-tones and higher local color variance.
    """
    luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    chroma = np.max(arr, axis=2) - np.min(arr, axis=2)

    near_white = float(np.mean((luma > 235) & (chroma < 18)))
    # Quantize to 4 bits per channel and measure how many color bins occupy significant area
    q = (np.clip(arr, 0, 255).astype(np.uint8) >> 4).astype(np.uint16)
    packed = (q[:, :, 0] << 8) | (q[:, :, 1] << 4) | q[:, :, 2]
    _, counts = np.unique(packed, return_counts=True)
    significant_bins = int(np.sum(counts >= max(12, arr.shape[0] * arr.shape[1] * 0.002)))

    # Local horizontal gradient richness
    gx = np.mean(np.abs(np.diff(luma, axis=1)))
    mid_colorful = float(np.mean((luma > 45) & (luma < 215) & (chroma > 22)))

    if significant_bins >= 38 and mid_colorful > 0.22 and near_white < 0.72:
        return "photo"
    if significant_bins >= 55 and gx > 9.0:
        return "photo"
    return "diagram"


def _compute_target_size(
    w: int,
    h: int,
    target_min_edge: int,
    max_edge: int,
    max_scale: float,
) -> Tuple[int, int, float]:
    """Compute crisp upscale dimensions without exceeding max_edge or max_scale."""
    long_edge = max(w, h)
    if long_edge > max_edge:
        scale = float(max_edge) / max(1, long_edge)
        return int(round(w * scale)), int(round(h * scale)), scale
    if long_edge >= target_min_edge:
        return w, h, 1.0
    scale = min(float(max_scale), float(target_min_edge) / max(1, long_edge))
    if long_edge * scale > max_edge:
        scale = float(max_edge) / max(1, long_edge)
    if scale < 1.08:
        return w, h, 1.0
    return int(round(w * scale)), int(round(h * scale)), scale


def _deblock_flat(arr: np.ndarray, strength: float = 0.55) -> np.ndarray:
    """Edge-preserving smoothing strictly in flat regions to suppress JPEG ringing."""
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    smooth = np.array(im.filter(ImageFilter.BoxBlur(radius=1.2)), dtype=np.float32)
    grad = np.max(np.abs(arr - smooth), axis=2, keepdims=True)
    flat_w = np.clip((20.0 - grad) / 14.0, 0.0, 1.0)
    return arr * (1.0 - strength * flat_w) + smooth * (strength * flat_w)


def _clean_neutral_paper(arr: np.ndarray) -> np.ndarray:
    """Pull near-white neutral halos to pure white while preserving colored grids/fills."""
    luma = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2])[..., None]
    chroma = (np.max(arr, axis=2) - np.min(arr, axis=2))[..., None]
    # Only touch very bright, low-chroma neutral pixels (won't erase light-blue grids)
    white_w = np.clip((luma - 232.0) / 14.0, 0.0, 1.0) * np.clip((14.0 - chroma) / 8.0, 0.0, 1.0)
    return arr * (1.0 - white_w) + 255.0 * white_w


def _darken_ink(arr: np.ndarray) -> np.ndarray:
    """Subtle gamma tightening on dark neutral strokes so text and axes stay crisp."""
    luma = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2])[..., None]
    chroma = (np.max(arr, axis=2) - np.min(arr, axis=2))[..., None]
    ink_w = np.clip((155.0 - luma) / 70.0, 0.0, 1.0) * np.clip((50.0 - chroma) / 30.0, 0.0, 1.0)
    darkened = 255.0 * np.power(np.clip(arr / 255.0, 0.0, 1.0), 1.18)
    return arr * (1.0 - 0.55 * ink_w) + darkened * (0.55 * ink_w)


def enhance_image(
    im: Image.Image,
    target_min_edge: int = 1100,
    max_edge: int = 2400,
    max_scale: float = 2.0,
) -> Tuple[Image.Image, str, float]:
    """Return (enhanced_rgb_image, mode, applied_scale)."""
    # Safely composite transparent RGBA/LA/palette-transparency PNGs onto pure white
    # instead of calling bare .convert("RGB"), which turns transparent pixels BLACK!
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        rgba = im.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        rgb = Image.alpha_composite(bg, rgba).convert("RGB")
    else:
        rgb = im.convert("RGB")
    arr0 = np.array(rgb, dtype=np.float32)
    mode = classify_image(arr0)

    w, h = rgb.size
    nw, nh, scale = _compute_target_size(w, h, target_min_edge, max_edge, max_scale)

    if scale != 1.0:
        rgb = rgb.resize((nw, nh), Image.Resampling.LANCZOS)
        arr = np.array(rgb, dtype=np.float32)
    else:
        arr = arr0

    if mode == "diagram":
        is_upscaled = scale > 1.20 or max(w, h) < 700
        if is_upscaled:
            # Clean Lanczos path for native-extracted diagrams: keep smooth anti-aliased lines
            # without aggressive sharpening halos or blocky darkening.
            arr = _clean_neutral_paper(arr)
            arr = _darken_ink(arr)
            out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
            out = out.filter(ImageFilter.UnsharpMask(radius=0.85, percent=48, threshold=8))
            out = ImageEnhance.Contrast(out).enhance(1.03)
        else:
            arr = _deblock_flat(arr, strength=0.45)
            arr = _clean_neutral_paper(arr)
            arr = _darken_ink(arr)
            out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
            radius = 1.0 if scale > 1.0 else 0.9
            percent = 85 if scale > 1.0 else 65
            out = out.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=7))
            out = ImageEnhance.Contrast(out).enhance(1.04)
    else:
        # Continuous-tone photo: preserve natural shading and gradients
        arr = _deblock_flat(arr, strength=0.35)
        out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
        out = out.filter(ImageFilter.UnsharpMask(radius=1.0, percent=85, threshold=8))
        out = ImageEnhance.Contrast(out).enhance(1.03)

    return out, mode, scale


def _save_png_with_meta(im: Image.Image, path: str, mode: str, scale: float) -> int:
    """Save optimized PNG with idempotency metadata; return saved byte size."""
    info = PngImagePlugin.PngInfo()
    info.add_text(META_KEY, ENHANCE_VERSION)
    info.add_text("weixue_enhance_mode", mode)
    info.add_text("weixue_enhance_scale", f"{scale:.2f}")

    tmp_path = path + ".tmp.png"
    im.save(tmp_path, "PNG", optimize=True, pnginfo=info)
    size = os.path.getsize(tmp_path)
    os.replace(tmp_path, path)
    return size


def _process_one(args: tuple) -> dict:
    path, target_min_edge, max_edge, max_scale, force, dry_run = args
    old_bytes = os.path.getsize(path)
    try:
        with Image.open(path) as im:
            meta = getattr(im, "info", {}) or {}
            if not force and meta.get(META_KEY) == ENHANCE_VERSION:
                return {"path": path, "status": "skipped", "mode": meta.get("weixue_enhance_mode", "?"), "old_bytes": old_bytes, "new_bytes": old_bytes, "scale": 1.0}
            if not force and meta.get("weixue_sr"):
                # Already super-resolved at native crop time via ONNX Real-ESRGAN: keep pure crisp output!
                return {"path": path, "status": "skipped", "mode": "sr", "old_bytes": old_bytes, "new_bytes": old_bytes, "scale": 1.0}
            orig_size = im.size
            if dry_run:
                arr0 = np.array(im.convert("RGB"), dtype=np.float32)
                mode = classify_image(arr0)
                _, _, scale = _compute_target_size(orig_size[0], orig_size[1], target_min_edge, max_edge, max_scale)
                return {"path": path, "status": "would_enhance", "mode": mode, "old_bytes": old_bytes, "new_bytes": old_bytes, "scale": scale, "orig_size": orig_size}
            out, mode, scale = enhance_image(im, target_min_edge, max_edge, max_scale)
            new_size = out.size

        # Guard against exceeding online OSS base64 upload cap
        if old_bytes > 0:
            new_bytes = _save_png_with_meta(out, path, mode, scale)
            if new_bytes > MAX_PNG_BYTES and scale > 1.0:
                # Re-encode at original resolution (still enhanced) to stay under OSS cap
                with Image.open(path) as im_check:
                    w0, h0 = orig_size
                    down = im_check.resize((w0, h0), Image.Resampling.LANCZOS)
                new_bytes = _save_png_with_meta(down, path, mode, 1.0)
                new_size = (w0, h0)
                scale = 1.0
            elif new_bytes > MAX_PNG_BYTES:
                # Downscaled output still too large: shrink further until under cap
                f = max(0.15, (MAX_PNG_BYTES / new_bytes) ** 0.5 * 0.95)
                smaller = out.resize(
                    (max(1, int(out.width * f)), max(1, int(out.height * f))),
                    Image.Resampling.LANCZOS,
                )
                new_bytes = _save_png_with_meta(smaller, path, mode, scale * f)
                new_size = smaller.size
                scale = scale * f
        else:
            new_bytes = old_bytes

        return {
            "path": path,
            "status": "enhanced",
            "mode": mode,
            "old_bytes": old_bytes,
            "new_bytes": new_bytes,
            "scale": scale,
            "orig_size": orig_size,
            "new_size": new_size,
        }
    except Exception as exc:
        return {"path": path, "status": "error", "error": str(exc), "old_bytes": old_bytes, "new_bytes": old_bytes, "scale": 1.0}


def collect_figure_paths(workspace: str = None, dirs: Iterable[str] = None) -> List[str]:
    paths: List[str] = []
    if workspace:
        patterns = [
            os.path.join(workspace, "*", "figures", "*.png"),
            os.path.join(workspace, "figures", "*.png"),
        ]
        for pat in patterns:
            paths.extend(glob.glob(pat))
    if dirs:
        for d in dirs:
            if os.path.isdir(d):
                paths.extend(glob.glob(os.path.join(d, "*.png")))
    # Deduplicate and exclude temporary files
    uniq = sorted({os.path.abspath(p) for p in paths if not p.endswith(".tmp.png")})
    return uniq


def enhance_workspace_figures(
    workspace: str = None,
    dirs: Iterable[str] = None,
    target_min_edge: int = 1100,
    max_edge: int = 2400,
    max_scale: float = 2.0,
    workers: int = 6,
    force: bool = False,
    dry_run: bool = False,
) -> dict:
    t0 = time.time()
    paths = collect_figure_paths(workspace=workspace, dirs=dirs)
    if not paths:
        print(f"[enhance_figures] No PNG figures found (workspace={workspace}, dirs={dirs})")
        return {"total": 0, "enhanced": 0, "skipped": 0, "errors": 0}

    tasks = [(p, target_min_edge, max_edge, max_scale, force, dry_run) for p in paths]
    results = []
    if workers > 1 and len(tasks) > 8:
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
            results = list(ex.map(_process_one, tasks))
    else:
        results = [_process_one(t) for t in tasks]

    enhanced = sum(1 for r in results if r["status"] == "enhanced")
    would_enhance = sum(1 for r in results if r["status"] == "would_enhance")
    skipped = sum(1 for r in results if r["status"] == "skipped")
    errors = [r for r in results if r["status"] == "error"]
    diagram_cnt = sum(1 for r in results if r.get("mode") == "diagram")
    photo_cnt = sum(1 for r in results if r.get("mode") == "photo")
    upscaled_cnt = sum(1 for r in results if r.get("scale", 1.0) > 1.0)
    old_mb = sum(r["old_bytes"] for r in results) / (1024 * 1024)
    new_mb = sum(r["new_bytes"] for r in results) / (1024 * 1024)
    dt = time.time() - t0

    if dry_run:
        print(
            f"[enhance_figures][DRY-RUN] {len(paths)} figs | would_enhance={would_enhance} "
            f"skipped={skipped} errors={len(errors)} | diagram={diagram_cnt} photo={photo_cnt} "
            f"upscaled={upscaled_cnt} | {dt:.1f}s"
        )
    else:
        print(
            f"[enhance_figures] {len(paths)} figs | enhanced={enhanced} skipped={skipped} "
            f"errors={len(errors)} | diagram={diagram_cnt} photo={photo_cnt} upscaled={upscaled_cnt} "
            f"| size {old_mb:.1f}MB -> {new_mb:.1f}MB | {dt:.1f}s"
        )
    for err in errors[:10]:
        print(f"  [ERROR] {err['path']}: {err.get('error')}", file=sys.stderr)

    return {
        "total": len(paths),
        "enhanced": enhanced,
        "would_enhance": would_enhance,
        "skipped": skipped,
        "errors": len(errors),
        "diagram": diagram_cnt,
        "photo": photo_cnt,
        "upscaled": upscaled_cnt,
    }


def main():
    parser = argparse.ArgumentParser(description="Idempotent HD enhancement for cropped textbook/exam figures.")
    parser.add_argument("--workspace", help="Book workspace path (e.g. workspaces/2B)")
    parser.add_argument("--dirs", nargs="*", help="Explicit figure directories to process")
    parser.add_argument("--target-min-edge", type=int, default=1100, help="Target longest edge for small crops (default: 1100)")
    parser.add_argument("--max-edge", type=int, default=2400, help="Maximum allowed output edge in px (default: 2400)")
    parser.add_argument("--max-scale", type=float, default=2.0, help="Maximum upscale factor (default: 2.0)")
    parser.add_argument("--workers", type=int, default=6, help="Parallel worker processes (default: 6)")
    parser.add_argument("--force", action="store_true", help="Re-enhance images even if already tagged v1")
    parser.add_argument("--dry-run", action="store_true", help="Classify and report plan without modifying files")
    args = parser.parse_args()

    if not args.workspace and not args.dirs:
        parser.error("Provide --workspace or --dirs")

    summary = enhance_workspace_figures(
        workspace=args.workspace,
        dirs=args.dirs,
        target_min_edge=args.target_min_edge,
        max_edge=args.max_edge,
        max_scale=args.max_scale,
        workers=args.workers,
        force=args.force,
        dry_run=args.dry_run,
    )
    if summary["errors"] > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
