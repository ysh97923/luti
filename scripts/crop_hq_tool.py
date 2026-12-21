"""High-fidelity deterministic figure cropping for 3x rendered textbook pages.

Root cause this module fixes: smart_crop_3x auto-tightens to ink inside the search
box, so an imprecise bbox locks onto neighbour text / clipped strokes. Here the
crop is EXACTLY the supplied bbox (plus a fixed white margin) — no ink inference.
Coordinates must be read precisely from a zoom grid (make_zoom_grid).
"""
import os
import fitz
import numpy as np
from PIL import Image, ImageDraw

from crop_3x_tool import _get_doc, set_source, render_3x_lanczos_refined, _remove_tiny_edge_specks


def crop_exact_3x(
    page_num: int,
    bbox_norm: list,
    out_path: str,
    margin: int = 26,
    color_thresh: int = 18,
    erase_rects: list = None,
):
    """Deterministic crop: exactly bbox_norm expanded by `margin` pixels at 3x.

    No auto-tighten. `bbox_norm` = [x1,y1,x2,y2] in 0..1000 of the physical page.
    Returns info compatible with make_verification_sheets (crop_box/search_box).
    """
    doc = _get_doc()
    pg = doc[page_num - 1]
    pw, ph = pg.rect.width, pg.rect.height
    W_full, H_full = int(round(pw * 3)), int(round(ph * 3))

    x1_n, y1_n, x2_n, y2_n = bbox_norm
    # Exact target box in full-page 3x pixels.
    tx1 = int(round(x1_n / 1000.0 * W_full))
    ty1 = int(round(y1_n / 1000.0 * H_full))
    tx2 = int(round(x2_n / 1000.0 * W_full))
    ty2 = int(round(y2_n / 1000.0 * H_full))
    # Search box = target + margin (in px), clamped to page.
    sx1, sy1 = max(0, tx1 - margin), max(0, ty1 - margin)
    sx2, sy2 = min(W_full, tx2 + margin), min(H_full, ty2 + margin)

    rect_pt = (sx1 / 3.0, sy1 / 3.0, sx2 / 3.0, sy2 / 3.0)
    patch = render_3x_lanczos_refined(page_num, rect_pt=rect_pt)
    off_x, off_y = sx1, sy1
    px1, py1 = tx1 - off_x, ty1 - off_y
    px2, py2 = tx2 - off_x, ty2 - off_y

    roi = np.array(patch.crop((px1, py1, px2, py2)), dtype=np.int16)
    rh, rw, _ = roi.shape

    # Background from a thin band just inside the crop edge.
    band = np.concatenate([
        roi[0:3, :, :].reshape(-1, 3), roi[-3:, :, :].reshape(-1, 3),
        roi[:, 0:3, :].reshape(-1, 3), roi[:, -3:, :].reshape(-1, 3),
    ], axis=0)
    bg = np.median(band, axis=0).astype(np.uint8)

    if erase_rects:
        for ex1_n, ey1_n, ex2_n, ey2_n in erase_rects:
            ex1 = max(0, int(round(ex1_n / 1000.0 * W_full)) - tx1)
            ey1 = max(0, int(round(ey1_n / 1000.0 * H_full)) - ty1)
            ex2 = min(rw, int(round(ex2_n / 1000.0 * W_full)) - tx1)
            ey2 = min(rh, int(round(ey2_n / 1000.0 * H_full)) - ty1)
            if ex2 > ex1 and ey2 > ey1:
                roi[ey1:ey2, ex1:ex2, :] = bg

    roi_u8 = _remove_tiny_edge_specks(roi.astype(np.uint8), bg, color_thresh)
    diff = np.max(np.abs(roi_u8.astype(np.int16) - bg.astype(np.int16)), axis=2)
    ys, xs = np.where(diff > color_thresh)
    ink_margins = (int(xs.min()), int(ys.min()), int(rw - 1 - xs.max()), int(rh - 1 - ys.max())) if len(xs) > 20 else (margin, margin, margin, margin)

    cropped = Image.fromarray(roi_u8, "RGB")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    cropped.save(out_path, "PNG", optimize=True)

    return {
        "page": page_num,
        "page_size": (W_full, H_full),
        "search_box": (sx1, sy1, sx2, sy2),
        "crop_box": (tx1, ty1, tx2, ty2),
        "crop_size": cropped.size,
        "ink_margins": ink_margins,
        "out_path": out_path,
    }


def make_zoom_grid(page_num: int, bbox_norm: list, out_path: str, step: int = 25, width: int = 1600):
    """Render a zoomed region of a page with a fine 0..1000 coordinate grid.

    bbox_norm = [x1,y1,x2,y2] region to zoom into (0..1000 of the page).
    Grid labels show the PAGE-LEVEL 0..1000 coordinates, so bbox can be read
    directly. `step` = grid spacing in page-normalized units.
    """
    doc = _get_doc()
    pg = doc[page_num - 1]
    pw, ph = pg.rect.width, pg.rect.height
    x1_n, y1_n, x2_n, y2_n = bbox_norm
    rect_pt = (x1_n / 1000.0 * pw, y1_n / 1000.0 * ph, x2_n / 1000.0 * pw, y2_n / 1000.0 * ph)
    pix = pg.get_pixmap(matrix=fitz.Matrix(3.0, 3.0), clip=fitz.Rect(*rect_pt), alpha=False)
    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    scale = width / im.width
    im = im.resize((width, int(im.height * scale)), Image.Resampling.LANCZOS)
    d = ImageDraw.Draw(im)
    W, H = im.size
    # Grid lines at page-normalized multiples of `step`.
    start_x = int(np.ceil(x1_n / step) * step)
    start_y = int(np.ceil(y1_n / step) * step)
    gx = start_x
    while gx <= x2_n:
        px = int((gx - x1_n) / (x2_n - x1_n) * W)
        major = gx % 100 == 0
        d.line([(px, 0), (px, H)], fill=(220, 60, 60) if major else (150, 185, 235), width=1)
        if major:
            d.text((px + 2, 2), str(gx), fill=(200, 0, 0))
        gx += step
    gy = start_y
    while gy <= y2_n:
        py = int((gy - y1_n) / (y2_n - y1_n) * H)
        major = gy % 100 == 0
        d.line([(0, py), (W, py)], fill=(220, 60, 60) if major else (150, 185, 235), width=1)
        if major:
            d.text((2, py + 2), str(gy), fill=(200, 0, 0))
        gy += step
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    im.save(out_path)
    return out_path
