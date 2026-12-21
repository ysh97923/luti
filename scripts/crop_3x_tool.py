import os
import fitz
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 1A.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "1A", "pages_3x")

_DOC_CACHE = {}


def set_source(pdf_path: str, pages_3x_dir: str = None):
    """Switch active PDF / rendered 3x pages directory for multi-book pipelines."""
    global PDF_PATH, PAGES_3X
    PDF_PATH = pdf_path
    if pages_3x_dir:
        PAGES_3X = pages_3x_dir


def _get_doc():
    if PDF_PATH not in _DOC_CACHE:
        _DOC_CACHE[PDF_PATH] = fitz.open(PDF_PATH)
    return _DOC_CACHE[PDF_PATH]


def _get_effective_scale(page_width_pt: float, target_width: float = 2800.0) -> float:
    """Compute effective PDF render scale so small-rect PDFs (e.g. 307pt wide 2A) render crisp >=2800px wide."""
    return max(3.0, float(target_width) / max(1.0, page_width_pt))


def render_3x_lanczos_refined(page_num: int, rect_pt: tuple = None, target_width: float = 2800.0) -> Image.Image:
    """
    True high-res 3x refinement directly from source PDF:
    1) Render natively at effective scale = max(3.0, target_width / page_width_pt) so small-rect
       PDFs with 4K embedded scans keep full native sharpness instead of being downsampled to 1x first;
    2) Edge-preserving JPEG deblocking in smooth fills while leaving crisp ink/lines untouched;
    3) Near-white paper halo cleanup (removes faint >238 gray ringing around text on white paper
       while preserving colored/shaded fills);
    4) Ink-selective unsharp enhancement + gentle contrast.
    """
    doc = _get_doc()
    pg = doc[page_num - 1]
    scale = _get_effective_scale(pg.rect.width, target_width=target_width)
    clip = fitz.Rect(*rect_pt) if rect_pt else None
    pix = pg.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=clip, alpha=False)
    im3 = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    arr = np.array(im3, dtype=np.float32)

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
