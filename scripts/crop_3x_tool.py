import io
import os
import threading
import fitz
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps, PngImagePlugin

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 1A.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "1A", "pages_3x")

_DOC_LOCAL = threading.local()
_RAW_IMG_CACHE = {}
_RAW_IMG_LOCK = threading.Lock()
_SR_LOCK = threading.Lock()
_SR_SESSION = None
_SR_CHECKED = False
_SR_MODEL_CANDIDATES = [
    os.path.join(ROOT, "workspaces", "_models", "realesr-animevideov3_fp32.onnx"),
    os.path.join(ROOT, "scripts", "models", "realesr-animevideov3_fp32.onnx"),
]


def _get_sr_session():
    """Lazily load realesr-animevideov3 ONNX session if available (thread-safe)."""
    global _SR_SESSION, _SR_CHECKED
    if _SR_CHECKED:
        return _SR_SESSION
    with _SR_LOCK:
        if _SR_CHECKED:
            return _SR_SESSION
        _SR_CHECKED = True
        try:
            model_path = next((p for p in _SR_MODEL_CANDIDATES if os.path.exists(p)), None)
            if not model_path:
                return None
            import onnxruntime as ort
            sess_opts = ort.SessionOptions()
            sess_opts.intra_op_num_threads = 2
            sess_opts.inter_op_num_threads = 1
            _SR_SESSION = ort.InferenceSession(model_path, sess_options=sess_opts, providers=["CPUExecutionProvider"])
            return _SR_SESSION
        except Exception:
            return None


def _run_onnx_sr_4x(im: Image.Image, tile: int = 512, overlap: int = 16) -> Image.Image:
    """
    Run 4x Real-ESRGAN (realesr-animevideov3) directly on a native-resolution RGB image.
    Uses clean overlapping tiles for large crops to bound memory.
    """
    sess = _get_sr_session()
    if sess is None:
        return None
    in_name = sess.get_inputs()[0].name
    arr = np.array(im, dtype=np.float32) / 255.0
    h, w, _ = arr.shape
    if h <= tile and w <= tile:
        inp = arr.transpose(2, 0, 1)[None, ...]
        out = sess.run(None, {in_name: inp})[0][0]
        out_u8 = np.clip(out.transpose(1, 2, 0) * 255.0, 0, 255).astype(np.uint8)
        return Image.fromarray(out_u8, "RGB")

    # Tiled 4x inference
    scale = 4
    out_canvas = np.zeros((h * scale, w * scale, 3), dtype=np.uint8)
    for y0 in range(0, h, tile - overlap):
        y1 = min(h, y0 + tile)
        ty0 = max(0, y0 - overlap if y0 > 0 else 0)
        ty1 = min(h, y1 + overlap if y1 < h else h)
        for x0 in range(0, w, tile - overlap):
            x1 = min(w, x0 + tile)
            tx0 = max(0, x0 - overlap if x0 > 0 else 0)
            tx1 = min(w, x1 + overlap if x1 < w else w)

            patch = arr[ty0:ty1, tx0:tx1, :]
            inp = patch.transpose(2, 0, 1)[None, ...]
            res = sess.run(None, {in_name: inp})[0][0]
            res_u8 = np.clip(res.transpose(1, 2, 0) * 255.0, 0, 255).astype(np.uint8)

            # Copy only the non-overlapping valid interior
            cy0 = (y0 - ty0) * scale
            cx0 = (x0 - tx0) * scale
            cy1 = cy0 + (y1 - y0) * scale
            cx1 = cx0 + (x1 - x0) * scale
            out_canvas[y0 * scale:y1 * scale, x0 * scale:x1 * scale, :] = res_u8[cy0:cy1, cx0:cx1, :]
    return Image.fromarray(out_canvas, "RGB")


def set_source(pdf_path: str, pages_3x_dir: str = None):
    """Switch active PDF / rendered 3x pages directory for multi-book pipelines."""
    global PDF_PATH, PAGES_3X
    PDF_PATH = pdf_path
    if pages_3x_dir:
        PAGES_3X = pages_3x_dir


def _get_doc(pdf_path: str = None):
    target = pdf_path or PDF_PATH
    cache = getattr(_DOC_LOCAL, "cache", None)
    if cache is None:
        cache = {}
        _DOC_LOCAL.cache = cache
    if target not in cache:
        cache[target] = fitz.open(target)
    return cache[target]


def _get_effective_scale(page_width_pt: float, target_width: float = 2800.0) -> float:
    """Compute effective PDF render scale so small-rect PDFs (e.g. 307pt wide 2A) render crisp >=2800px wide."""
    return max(3.0, float(target_width) / max(1.0, page_width_pt))


def _extract_native_page_patch(doc, pg, rect_pt: tuple, scale: float, pdf_key: str = None):
    """
    For pure raster-scan PDFs (no text layer, single full-page embedded image),
    bypass `fitz.get_pixmap(matrix=high_scale)` because PyMuPDF uses nearest-neighbor
    pixel replication when upscaling embedded raster images — causing severe jagged
    stair-stepping on diagonal lines and small math labels.

    Instead, extract the exact lossless native image pixels (`doc.extract_image(xref)`),
    crop in native pixel space, and upscale via ONNX Real-ESRGAN 4x (`realesr-animevideov3`)
    with Lanczos fallback.
    """
    try:
        if pg.get_text("text").strip():
            return None, False
        imgs_full = pg.get_images(full=True)
        imgs_info = pg.get_image_info()
        if len(imgs_full) != 1 or len(imgs_info) != 1:
            return None, False
        xref = imgs_full[0][0]
        info = imgs_info[0]
        bx0, by0, bx1, by1 = [float(v) for v in info["bbox"]]
        bw = bx1 - bx0
        bh = by1 - by0
        if bw <= 1.0 or bh <= 1.0:
            return None, False

        cache_key = (pdf_key or PDF_PATH, xref)
        with _RAW_IMG_LOCK:
            raw_im = _RAW_IMG_CACHE.get(cache_key)
        if raw_im is None:
            raw_bytes = doc.extract_image(xref)["image"]
            raw_im = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
            with _RAW_IMG_LOCK:
                _RAW_IMG_CACHE[cache_key] = raw_im
                if len(_RAW_IMG_CACHE) > 24:
                    _RAW_IMG_CACHE.pop(next(iter(_RAW_IMG_CACHE)))
        rw, rh = raw_im.size
        sx = rw / bw
        sy = rh / bh

        pw, ph = float(pg.rect.width), float(pg.rect.height)
        rx0, ry0, rx1, ry1 = rect_pt if rect_pt else (0.0, 0.0, pw, ph)

        # Map requested PDF-pt rect to exact native image pixel coordinates
        px0 = max(0, int(np.floor((rx0 - bx0) * sx)))
        py0 = max(0, int(np.floor((ry0 - by0) * sy)))
        px1 = min(rw, int(np.ceil((rx1 - bx0) * sx)))
        py1 = min(rh, int(np.ceil((ry1 - by0) * sy)))
        if px1 <= px0 or py1 <= py0:
            return None, False

        native_crop = raw_im.crop((px0, py0, px1, py1))
        out_w = max(1, int(round((rx1 - rx0) * scale)))
        out_h = max(1, int(round((ry1 - ry0) * scale)))

        # Prefer ONNX Real-ESRGAN 4x on raw native pixels when upscaling raster-scan diagrams
        upscale_ratio = max(scale / max(0.1, sx), scale / max(0.1, sy))
        if rect_pt is not None and upscale_ratio > 1.08 and _get_sr_session() is not None:
            sr_full = _run_onnx_sr_4x(native_crop)
            if sr_full is not None:
                # Sub-pixel crop box inside the 4x SR patch matching exact requested rect_pt
                fx0 = ((rx0 - bx0) * sx - px0) * 4.0
                fy0 = ((ry0 - by0) * sy - py0) * 4.0
                fx1 = ((rx1 - bx0) * sx - px0) * 4.0
                fy1 = ((ry1 - by0) * sy - py0) * 4.0
                fx0 = max(0.0, fx0)
                fy0 = max(0.0, fy0)
                fx1 = min(float(sr_full.width), fx1)
                fy1 = min(float(sr_full.height), fy1)
                im_out = sr_full.resize((out_w, out_h), Image.Resampling.LANCZOS, box=(fx0, fy0, fx1, fy1))
                return im_out, "sr"

        # Compute exact sub-pixel source box corresponding to rect_pt for zero drift
        crop_box_f = (
            (rx0 - bx0) * sx,
            (ry0 - by0) * sy,
            (rx1 - bx0) * sx,
            (ry1 - by0) * sy,
        )
        # If crop_box_f is fully inside native image, use PIL exact floating-point box resample
        if crop_box_f[0] >= 0 and crop_box_f[1] >= 0 and crop_box_f[2] <= rw and crop_box_f[3] <= rh:
            im_out = raw_im.resize((out_w, out_h), Image.Resampling.LANCZOS, box=crop_box_f)
        else:
            im_out = native_crop.resize((out_w, out_h), Image.Resampling.LANCZOS)
        return im_out, "lanczos"
    except Exception:
        return None, False


def render_3x_lanczos_refined(page_num: int, rect_pt: tuple = None, target_width: float = 2800.0, pdf_path: str = None) -> Image.Image:
    """
    True high-res 3x refinement directly from source PDF:
    1) For raster-scan PDFs (no text layer, single embedded image), extract the native
       embedded image directly via `doc.extract_image(xref)` and upscale via ONNX
       Real-ESRGAN (`realesr-animevideov3_fp32.onnx`) when available — falling back to
       true `Image.Resampling.LANCZOS` (bypasses PyMuPDF's nearest-neighbor pixmap upscaling!);
    2) For vector PDFs, render natively via PyMuPDF at effective scale = max(3.0, target_width / pw);
    3) Gentle near-white neutral paper cleanup (preserves colored grids/pastel fills);
    4) Controlled anti-halo unsharp enhancement (skipped when ONNX SR already produced crisp strokes).
    """
    doc = _get_doc(pdf_path)
    pg = doc[page_num - 1]
    scale = _get_effective_scale(pg.rect.width, target_width=target_width)

    im3, scan_mode = _extract_native_page_patch(doc, pg, rect_pt, scale, pdf_key=pdf_path or PDF_PATH)
    if not scan_mode:
        clip = fitz.Rect(*rect_pt) if rect_pt else None
        pix = pg.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=clip, alpha=False)
        im3 = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

    if scan_mode == "sr":
        # ONNX Real-ESRGAN already outputs razor-sharp vector-like strokes and clean fills.
        # Only pull pure neutral near-white paper halos to #FFFFFF without touching pastel fills.
        arr = np.array(im3, dtype=np.float32)
        luma = np.mean(arr, axis=2, keepdims=True)
        chroma = np.max(arr, axis=2, keepdims=True) - np.min(arr, axis=2, keepdims=True)
        white_w = np.clip((luma - 242.0) / 10.0, 0.0, 1.0) * np.clip((8.0 - chroma) / 6.0, 0.0, 1.0)
        cleaned = arr * (1.0 - white_w) + 255.0 * white_w
        out = Image.fromarray(np.clip(cleaned, 0, 255).astype(np.uint8), "RGB")
        out.info["weixue_sr"] = "realesr-animevideov3"
        return out

    arr = np.array(im3, dtype=np.float32)

    if scan_mode == "lanczos":
        # Clean Lanczos-upscaled native scan: preserve smooth anti-aliased diagonals!
        luma = np.mean(arr, axis=2, keepdims=True)
        chroma = np.max(arr, axis=2, keepdims=True) - np.min(arr, axis=2, keepdims=True)
        white_w = np.clip((luma - 238.0) / 12.0, 0.0, 1.0) * np.clip((10.0 - chroma) / 6.0, 0.0, 1.0)
        cleaned = arr * (1.0 - white_w) + 255.0 * white_w

        clean_im = Image.fromarray(np.clip(cleaned, 0, 255).astype(np.uint8), "RGB")
        # Light, halo-free sharpening that keeps diagonals silky smooth
        clean_im = clean_im.filter(ImageFilter.UnsharpMask(radius=0.85, percent=45, threshold=8))
        clean_im = ImageEnhance.Contrast(clean_im).enhance(1.03)
        return clean_im

    smooth = np.array(im3.filter(ImageFilter.BoxBlur(radius=1.4)), dtype=np.float32)
    grad = np.max(np.abs(arr - smooth), axis=2, keepdims=True)
    flat_w = np.clip((24.0 - grad) / 16.0, 0.0, 1.0)
    deblocked = arr * (1.0 - 0.70 * flat_w) + smooth * (0.70 * flat_w)

    luma = np.mean(deblocked, axis=2, keepdims=True)
    chroma = np.max(deblocked, axis=2, keepdims=True) - np.min(deblocked, axis=2, keepdims=True)
    white_w = np.clip((luma - 238.0) / 12.0, 0.0, 1.0) * np.clip((10.0 - chroma) / 6.0, 0.0, 1.0)
    deblocked = deblocked * (1.0 - white_w) + 255.0 * white_w

    clean_im = Image.fromarray(np.clip(deblocked, 0, 255).astype(np.uint8), "RGB")
    clean_im = clean_im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=150, threshold=8))
    clean_im = ImageEnhance.Contrast(clean_im).enhance(1.05)
    return clean_im


def _remove_tiny_edge_specks(roi: np.ndarray, bg: np.ndarray, color_thresh: int, border_band: int = 18):
    """Remove tiny isolated specks strictly inside the outer border_band."""
    diff = np.max(np.abs(roi.astype(np.int16) - bg.astype(np.int16)), axis=2)
    rh, rw = diff.shape
    if rh < border_band * 3 or rw < border_band * 3:
        return roi
    out = roi.copy()
    fg = diff > color_thresh
    for y_sl, x_sl in [
        (slice(0, 4), slice(None)),
        (slice(rh - 4, rh), slice(None)),
        (slice(None), slice(0, 4)),
        (slice(None), slice(rw - 4, rw)),
    ]:
        if np.sum(fg[y_sl, x_sl]) <= 6:
            out[y_sl, x_sl] = bg
    return out


def _auto_expand_connected(
    fg_buf: np.ndarray,
    ix1: int,
    iy1: int,
    ix2: int,
    iy2: int,
    max_expand_px: int = 120,
    bridge_px: int = 3,
) -> tuple:
    """
    Pure-NumPy connected-stroke auto-expansion from the initial seed box (ix1, iy1, ix2, iy2)
    inside the larger binary foreground mask `fg_buf` (H, W).
    Any ink stroke touching/cut by the seed box edge is traced outward (8-connected BFS) until
    clean whitespace is reached, capped at `max_expand_px` per side so stray page borders cannot
    run away across the page.
    """
    H, W = fg_buf.shape
    ix1 = max(0, min(W - 1, ix1))
    iy1 = max(0, min(H - 1, iy1))
    ix2 = max(ix1 + 1, min(W, ix2))
    iy2 = max(iy1 + 1, min(H, iy2))

    # Optional tiny bridge dilation (1px -> 3x3) so hairline JPEG breaks inside a clipped letter stay linked
    if bridge_px >= 2:
        work_im = Image.fromarray((fg_buf.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(3))
        work = np.array(work_im) > 0
    else:
        work = fg_buf

    min_x = max(0, ix1 - max_expand_px)
    max_x = min(W - 1, ix2 - 1 + max_expand_px)
    min_y = max(0, iy1 - max_expand_px)
    max_y = min(H - 1, iy2 - 1 + max_expand_px)

    visited = np.zeros((H, W), dtype=bool)
    from collections import deque
    q = deque()

    # Seed ONLY pixels inside the initial box that lie on its boundary ring (thickness 3px)
    # so disconnected neighbor text outside the box is never pulled in.
    seed_slices = [
        (iy1, min(iy2, iy1 + 3), ix1, ix2),          # top edge
        (max(iy1, iy2 - 3), iy2, ix1, ix2),          # bottom edge
        (iy1, iy2, ix1, min(ix2, ix1 + 3)),          # left edge
        (iy1, iy2, max(ix1, ix2 - 3), ix2),          # right edge
    ]
    for y0, y1, x0, x1 in seed_slices:
        ys, xs = np.where(work[y0:y1, x0:x1])
        for dy, dx in zip(ys, xs):
            py, px = y0 + int(dy), x0 + int(dx)
            if not visited[py, px]:
                visited[py, px] = True
                q.append((py, px))

    ex1, ey1, ex2, ey2 = ix1, iy1, ix2, iy2
    while q:
        cy, cx = q.popleft()
        if cx < ex1:
            ex1 = cx
        if cx + 1 > ex2:
            ex2 = cx + 1
        if cy < ey1:
            ey1 = cy
        if cy + 1 > ey2:
            ey2 = cy + 1

        ny0 = cy - 1 if cy > min_y else min_y
        ny1 = cy + 1 if cy < max_y else max_y
        nx0 = cx - 1 if cx > min_x else min_x
        nx1 = cx + 1 if cx < max_x else max_x
        for ny in range(ny0, ny1 + 1):
            for nx in range(nx0, nx1 + 1):
                if work[ny, nx] and not visited[ny, nx]:
                    visited[ny, nx] = True
                    q.append((ny, nx))

    return ex1, ey1, ex2, ey2


def smart_crop_3x(
    page_num: int,
    bbox_norm: list,
    out_path: str,
    pad: int = 30,
    color_thresh: int = 18,
    erase_rects: list = None,
    use_lanczos_refine: bool = True,
    auto_expand: bool = True,
    max_expand_px: int = 120,
):
    """Crop a diagram at true high-res 3x refinement with connected-stroke auto-expansion & ink-margin check."""
    doc = _get_doc()
    pg = doc[page_num - 1]
    pw, ph = pg.rect.width, pg.rect.height

    x1_n, y1_n, x2_n, y2_n = bbox_norm
    if max(abs(x1_n), abs(y1_n), abs(x2_n), abs(y2_n)) <= 1.05:
        x1_n, y1_n, x2_n, y2_n = x1_n * 1000.0, y1_n * 1000.0, x2_n * 1000.0, y2_n * 1000.0
    mx, my = (48.0, 40.0) if auto_expand else (18.0, 18.0)
    rx1_n = max(0.0, x1_n - mx)
    ry1_n = max(0.0, y1_n - my)
    rx2_n = min(1000.0, x2_n + mx)
    ry2_n = min(1000.0, y2_n + my)

    scale = _get_effective_scale(pw)
    if use_lanczos_refine:
        rect_pt = (rx1_n / 1000.0 * pw, ry1_n / 1000.0 * ph, rx2_n / 1000.0 * pw, ry2_n / 1000.0 * ph)
        patch = render_3x_lanczos_refined(page_num, rect_pt=rect_pt)
        W_full, H_full = int(round(pw * scale)), int(round(ph * scale))
        off_x = int(round(rect_pt[0] * scale))
        off_y = int(round(rect_pt[1] * scale))
        sx1 = max(0, int(round(x1_n / 1000.0 * W_full)) - off_x)
        sy1 = max(0, int(round(y1_n / 1000.0 * H_full)) - off_y)
        sx2 = min(patch.width, int(round(x2_n / 1000.0 * W_full)) - off_x)
        sy2 = min(patch.height, int(round(y2_n / 1000.0 * H_full)) - off_y)
    else:
        p_path = os.path.join(PAGES_3X, f"p{page_num:03d}.png")
        patch = Image.open(p_path).convert("RGB")
        W_full, H_full = patch.size
        off_x, off_y = 0, 0
        sx1 = max(0, int(x1_n / 1000.0 * W_full))
        sy1 = max(0, int(y1_n / 1000.0 * H_full))
        sx2 = min(W_full, int(x2_n / 1000.0 * W_full))
        sy2 = min(H_full, int(y2_n / 1000.0 * H_full))

    patch_arr = np.array(patch, dtype=np.int16)
    seed_roi = patch_arr[sy1:sy2, sx1:sx2]
    border = np.concatenate([
        seed_roi[0:3, :, :].reshape(-1, 3),
        seed_roi[-3:, :, :].reshape(-1, 3),
        seed_roi[:, 0:3, :].reshape(-1, 3),
        seed_roi[:, -3:, :].reshape(-1, 3),
    ], axis=0)
    bg = np.median(border, axis=0).astype(np.uint8)

    # Erase neighbor labels inside patch coordinates before expansion so flood-fill never chases erased text
    if erase_rects:
        for ex1_n, ey1_n, ex2_n, ey2_n in erase_rects:
            ex1 = max(0, int(round(ex1_n / 1000.0 * W_full)) - off_x)
            ey1 = max(0, int(round(ey1_n / 1000.0 * H_full)) - off_y)
            ex2 = min(patch_arr.shape[1], int(round(ex2_n / 1000.0 * W_full)) - off_x)
            ey2 = min(patch_arr.shape[0], int(round(ey2_n / 1000.0 * H_full)) - off_y)
            if ex2 > ex1 and ey2 > ey1:
                patch_arr[ey1:ey2, ex1:ex2, :] = bg

    if auto_expand:
        fg_buf = np.max(np.abs(patch_arr - bg.astype(np.int16)), axis=2) > max(color_thresh, 28)
        sx1, sy1, sx2, sy2 = _auto_expand_connected(fg_buf, sx1, sy1, sx2, sy2, max_expand_px=max_expand_px)

    roi = patch_arr[sy1:sy2, sx1:sx2].copy()
    rh, rw, _ = roi.shape

    roi_u8 = _remove_tiny_edge_specks(roi.astype(np.uint8), bg, color_thresh)
    diff = np.max(np.abs(roi_u8.astype(np.int16) - bg.astype(np.int16)), axis=2)
    mask = diff > color_thresh
    ys, xs = np.where(mask)

    margins = (int(xs.min()), int(ys.min()), int(rw - 1 - xs.max()), int(rh - 1 - ys.max())) if len(xs) > 20 else (0, 0, 0, 0)

    if len(xs) > 20 and len(ys) > 20:
        rx1 = max(0, int(xs.min()) - pad)
        ry1 = max(0, int(ys.min()) - pad)
        rx2 = min(rw, int(xs.max()) + 1 + pad)
        ry2 = min(rh, int(ys.max()) + 1 + pad)
    else:
        rx1, ry1, rx2, ry2 = 0, 0, rw, rh

    cropped = Image.fromarray(roi_u8[ry1:ry2, rx1:rx2], "RGB")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    if patch.info.get("weixue_sr"):
        from PIL import PngImagePlugin
        pnginfo = PngImagePlugin.PngInfo()
        pnginfo.add_text("weixue_sr", patch.info["weixue_sr"])
        cropped.save(out_path, "PNG", optimize=True, pnginfo=pnginfo)
    else:
        cropped.save(out_path, "PNG", optimize=True)

    bx1 = off_x + sx1 + rx1
    by1 = off_y + sy1 + ry1
    bx2 = off_x + sx1 + rx2
    by2 = off_y + sy1 + ry2
    return {
        "page": page_num,
        "page_size": (W_full, H_full),
        "search_box": (off_x + sx1, off_y + sy1, off_x + sx2, off_y + sy2),
        "crop_box": (bx1, by1, bx2, by2),
        "crop_size": cropped.size,
        "ink_margins": margins,
        "out_path": out_path,
    }


def make_verification_sheets(specs_with_info: list, out_prefix: str, per_sheet: int = 8):
    sheets = []
    page_cache = {}
    for s_idx in range(0, len(specs_with_info), per_sheet):
        chunk = specs_with_info[s_idx:s_idx + per_sheet]
        row_h = 260
        W_sheet = 1600
        sheet = Image.new("RGB", (W_sheet, row_h * len(chunk)), (250, 250, 252))
        draw = ImageDraw.Draw(sheet)

        for r_i, item in enumerate(chunk):
            y_off = r_i * row_h
            info = item["info"]
            pno = info["page"]
            if pno not in page_cache:
                p_path = os.path.join(PAGES_3X, f"p{pno:03d}.png")
                page_cache[pno] = Image.open(p_path).convert("RGB")
            p_im = page_cache[pno]

            bx1, by1, bx2, by2 = info["crop_box"]
            sx1, sy1, sx2, sy2 = info["search_box"]
            cx1 = max(0, min(sx1, bx1) - 140)
            cy1 = max(0, min(sy1, by1) - 140)
            cx2 = min(p_im.width, max(sx2, bx2) + 140)
            cy2 = min(p_im.height, max(sy2, by2) + 140)
            ctx = p_im.crop((cx1, cy1, cx2, cy2))
            ctx_draw = ImageDraw.Draw(ctx)
            ctx_draw.rectangle([bx1 - cx1, by1 - cy1, bx2 - cx1, by2 - cy1], outline=(230, 30, 30), width=6)

            ctx.thumbnail((540, row_h - 20), Image.Resampling.LANCZOS)
            crop_im = Image.open(info["out_path"]).convert("RGB")
            crop_im.thumbnail((540, row_h - 20), Image.Resampling.LANCZOS)

            sheet.paste(ctx, (16, y_off + 10))
            sheet.paste(crop_im, (580, y_off + 10))

            m = info.get("ink_margins", (0, 0, 0, 0))
            flag = " [EDGE_CLIP_RISK]" if min(m) < 4 else ""
            txt = (
                f"ID: {item['id']} | p.{pno}{flag}\n"
                f"File: {os.path.basename(info['out_path'])} ({info['crop_size'][0]}x{info['crop_size'][1]})\n"
                f"Margins(L,T,R,B): {m}\n"
                f"Stem: {item['stem'][:140]}"
            )
            draw.text((1140, y_off + 20), txt, fill=(200, 20, 20) if flag else (20, 20, 30))
            draw.line([(0, y_off + row_h - 1), (W_sheet, y_off + row_h - 1)], fill=(210, 214, 220), width=2)

        out_sheet = f"{out_prefix}_{s_idx // per_sheet + 1:02d}.png"
        os.makedirs(os.path.dirname(out_sheet), exist_ok=True)
        sheet.save(out_sheet)
        sheets.append(out_sheet)
    return sheets


def compute_logical_css_width(img_w: int, img_h: int, page_px_w: float = 2800.0) -> str:
    """Compute crisp Retina logical CSS display width (`NNNpx`) proportional to rendered page width.
    Follows AGENTS.md rule 3: width in [96px..440px] (440px for wide aspect>2.5 tables/number lines,
    <=380px for normal diagrams) and rendered height strictly capped at <=250px.
    """
    w = max(1, int(img_w))
    h = max(1, int(img_h))
    denom = max(2.6, float(page_px_w) / 1020.0)
    w_css = int(round(w / denom))
    max_w = 440 if (w / h) >= 2.4 else 380
    w_css = max(96, min(max_w, w_css))
    if w_css * h / w > 250.0:
        w_css = max(96, int(round(250.0 * w / h)))
    w_css = min(w_css, max(96, w))
    return f"{w_css}px"


def clean_teacher_magenta(im: Image.Image) -> tuple:
    """Precision removal of HK textbook Teacher's Edition process-magenta overprint (#E5006E/#EC008C).
    Protects strictly neutral black ink, green lines, yellow/orange headers, and pure blue gridlines;
    removes 100% of magenta cores + anti-alias fringes; seamlessly reconstructs underlying light-blue
    graph paper gridlines via exact inside-grid row/column medians.
    Returns `(cleaned_rgb_image, cleaned_pixel_count)`.
    """
    arr = np.asarray(im.convert("RGB"), dtype=np.float32)
    H, W, _ = arr.shape
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    luma = 0.299 * r + 0.587 * g + 0.114 * b

    # Strong process-magenta core (hot pink/magenta: R >> G, B > G, excludes pure reds & oranges)
    core = (r > 130) & (g < 145) & ((r - g) > 58) & ((b - g) > 8) & ((r - b) < 148)
    if int(core.sum()) < 12:
        return im, 0

    chroma = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)
    is_neutral_black = (chroma < 22) & (luma < 155)
    # Only protect genuine green ink (exclude near-white SR cyan-green overshoot halos around magenta!)
    is_green = (g > r + 5) & (g > b - 15) & (luma < 228)
    is_yellow_orange = (r > 145) & (g > 125) & ((g - b) > 22)
    is_blue_grid_pure = (b > r + 5) & (g >= r) & (luma > 160)
    protected = is_neutral_black | is_green | is_yellow_orange

    near_core = np.asarray(Image.fromarray((core.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(11))) > 0
    is_non_white = luma < 252
    pink_body = near_core & is_non_white & (~protected) & (~is_blue_grid_pure) & (r > g + 2) & ((r - b) < 165)
    mask = core | pink_body

    m_dil = np.asarray(Image.fromarray((mask.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(7))) > 0
    aa_ring = m_dil & (~mask) & is_non_white & (~protected) & (~is_blue_grid_pure) & (
        ((r >= g - 3) & (r >= b - 20)) | (luma > 212)
    )
    mask = mask | aa_ring

    blue_grid_px = (b > r + 5) & (b > 185) & (r > 135) & (g > 170) & (~mask)
    blue_frac = float(blue_grid_px.mean())
    # Real graph paper has blue gridlines covering ~3%-55% of pixels mixed with white squares;
    # a solid pale-mint/cyan Concept Check box has >58% uniform tint and is NOT a graph grid!
    has_blue_grid = (0.03 < blue_frac < 0.58)

    out = arr.copy()
    if not has_blue_grid:
        # Also sweep any faint SR complementary halo (luma > 215) within 5px of removed magenta on flat paper
        m_halo = np.asarray(Image.fromarray((mask.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(11))) > 0
        mask = mask | (m_halo & (~protected) & (luma > 215))
        # Estimate true local paper/box background color around the magenta pixels
        # (returns pure (255,255,255) on white paper, or exact pastel tint e.g. (238,248,248) on Concept Check boxes!)
        ring = (np.asarray(Image.fromarray((mask.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(21))) > 0) & (~mask)
        ring_bg = ring & (luma > 210)
        if int(ring_bg.sum()) >= 30:
            fill_rgb = np.median(arr[ring_bg], axis=0)
        else:
            all_bg = (~mask) & (luma > 225)
            fill_rgb = np.median(arr[all_bg], axis=0) if int(all_bg.sum()) >= 30 else np.array([255.0, 255.0, 255.0], dtype=np.float32)
        # If nearly pure white, snap cleanly to 255
        if float(fill_rgb.min()) >= 247.0:
            fill_rgb = np.array([255.0, 255.0, 255.0], dtype=np.float32)
        out[mask] = fill_rgb
        cleaned = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")
        cleaned.info.update(getattr(im, "info", {}) or {})
        return cleaned, int(mask.sum())

    bys, bxs = np.where(blue_grid_px)
    gy1, gy2 = int(np.percentile(bys, 1)), int(np.percentile(bys, 99))
    gx1, gx2 = int(np.percentile(bxs, 1)), int(np.percentile(bxs, 99))

    bg_valid = (~mask) & (~protected) & (luma > 165) & (b >= r - 3) & (g >= r - 3)
    row_bg = np.full((H, 3), 255.0, dtype=np.float32)
    col_bg = np.full((W, 3), 255.0, dtype=np.float32)

    ys_m, xs_m = np.where(mask)
    in_grid = (ys_m >= gy1) & (ys_m <= gy2) & (xs_m >= gx1) & (xs_m <= gx2)
    out[ys_m[~in_grid], xs_m[~in_grid]] = 255.0

    g_ys, g_xs = ys_m[in_grid], xs_m[in_grid]
    for y in np.unique(g_ys):
        v = bg_valid[y, gx1:gx2 + 1]
        if v.sum() >= 12:
            row_bg[y] = np.median(arr[y, gx1:gx2 + 1][v], axis=0)
    for x in np.unique(g_xs):
        v = bg_valid[gy1:gy2 + 1, x]
        if v.sum() >= 12:
            col_bg[x] = np.median(arr[gy1:gy2 + 1, x][v], axis=0)

    out[g_ys, g_xs] = np.minimum(row_bg[g_ys], col_bg[g_xs])
    cleaned = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")
    cleaned.info.update(getattr(im, "info", {}) or {})
    return cleaned, int(mask.sum())


def crop_box_native_sr(
    pdf_path: str,
    page_num: int,
    box_1000: list,
    out_path: str,
    pad: int = 12,
    clean_magenta: bool = False,
    trim_white: bool = True,
) -> tuple:
    """Thread-safe exact [x1, y1, x2, y2] (0-1000) crop directly from native PDF pixels via ONNX Real-ESRGAN 4x.
    Returns `(img_w, img_h, page_px_w, sr_tag)`.
    """
    doc = _get_doc(pdf_path)
    pg = doc[page_num - 1]
    pw, ph = float(pg.rect.width), float(pg.rect.height)
    scale = _get_effective_scale(pw)
    page_px_w = pw * scale

    x1, y1, x2, y2 = [max(0.0, min(1000.0, float(v))) for v in box_1000]
    if x2 <= x1 + 3 or y2 <= y1 + 3:
        raise ValueError(f"Degenerate crop box: {box_1000}")

    rect_pt = (x1 / 1000.0 * pw, y1 / 1000.0 * ph, x2 / 1000.0 * pw, y2 / 1000.0 * ph)
    im = render_3x_lanczos_refined(page_num, rect_pt=rect_pt, pdf_path=pdf_path)
    sr_tag = im.info.get("weixue_sr")

    if clean_magenta:
        im, _ = clean_teacher_magenta(im)

    if trim_white:
        arr = np.asarray(im)
        dark = (arr[:, :, 0] < 242) | (arr[:, :, 1] < 242) | (arr[:, :, 2] < 242)
        ys, xs = np.where(dark)
        if len(ys) > 10:
            im = im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
        im = ImageOps.expand(im, border=pad, fill=(255, 255, 255))

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    if sr_tag:
        pnginfo = PngImagePlugin.PngInfo()
        pnginfo.add_text("weixue_sr", sr_tag)
        im.save(out_path, "PNG", optimize=True, pnginfo=pnginfo)
    else:
        im.save(out_path, "PNG", optimize=True)
    return im.width, im.height, page_px_w, sr_tag
