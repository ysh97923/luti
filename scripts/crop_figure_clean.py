"""Deterministic exact crop with text-band trimming for textbook figures.

Strategy: crop the seed bbox exactly (with margin), then remove text bands at
the top/bottom edges. A text band is a thin horizontal strip where ink is
organized into many small, roughly equal-height glyphs spanning a wide x-range.
Figure strokes are taller connected shapes; we keep rows whose ink belongs to
components substantially taller than a glyph (~>=34px at 3x) or to the central
figure mass.
"""
import os
import numpy as np
from PIL import Image

from crop_3x_tool import _get_doc, set_source, render_3x_lanczos_refined

GLYPH_H = 34  # px at 3x; text glyph cap-height ~28-32px


def _label(mask):
    h, w = mask.shape
    lab = np.zeros((h, w), np.int32)
    parent = [0]

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)

    cur = 0
    for y in range(h):
        xs = np.where(mask[y])[0]
        for x in xs:
            up = lab[y - 1, x] if y > 0 else 0
            le = lab[y, x - 1] if x > 0 else 0
            if up == 0 and le == 0:
                cur += 1
                parent.append(cur)
                lab[y, x] = cur
            elif up and not le:
                lab[y, x] = up
            elif le and not up:
                lab[y, x] = le
            else:
                lab[y, x] = min(up, le)
                union(int(up), int(le))
    for y in range(h):
        for x in np.where(mask[y])[0]:
            lab[y, x] = find(int(lab[y, x]))
    return lab, cur


def crop_figure_clean(page_num, seed_bbox, out_path, margin_px=26, color_thresh=24,
                      pad_norm=0, trim=True, margin=None, erase_rects=None):
    if margin is not None:
        margin_px = margin
    doc = _get_doc()
    pg = doc[page_num - 1]
    pw, ph = pg.rect.width, pg.rect.height
    W_full, H_full = int(round(pw * 3)), int(round(ph * 3))
    x1n, y1n, x2n, y2n = seed_bbox
    rx1, ry1 = int(x1n / 1000 * W_full), int(y1n / 1000 * H_full)
    rx2, ry2 = int(x2n / 1000 * W_full), int(y2n / 1000 * H_full)
    rect_pt = (rx1 / 3.0, ry1 / 3.0, rx2 / 3.0, ry2 / 3.0)
    patch = render_3x_lanczos_refined(page_num, rect_pt=rect_pt)
    arr = np.asarray(patch).astype(np.int16)
    h, w, _ = arr.shape
    band = np.concatenate([arr[0:4].reshape(-1, 3), arr[-4:].reshape(-1, 3),
                           arr[:, 0:4].reshape(-1, 3), arr[:, -4:].reshape(-1, 3)])
    bg = np.median(band, axis=0)
    # Apply erase_rects (page-normalized) by painting background over them.
    if erase_rects:
        for ex1n, ey1n, ex2n, ey2n in erase_rects:
            ex1 = int(round(ex1n / 1000 * W_full)) - rx1
            ey1 = int(round(ey1n / 1000 * H_full)) - ry1
            ex2 = int(round(ex2n / 1000 * W_full)) - rx1
            ey2 = int(round(ey2n / 1000 * H_full)) - ry1
            ex1, ey1 = max(0, ex1), max(0, ey1)
            ex2, ey2 = min(w, ex2), min(h, ey2)
            if ex2 > ex1 and ey2 > ey1:
                arr[ey1:ey2, ex1:ex2, :] = bg
    diff = np.max(np.abs(arr - bg), axis=2)
    ink = diff > color_thresh

    keep_rows = np.ones(h, bool)
    if trim and ink.any():
        lab, n = _label(ink)
        comp_for_row = {}
        # component bounding boxes
        boxes = {}
        for ly in range(1, n + 1):
            ys, xs = np.where(lab == ly)
            if len(xs) < 20:
                continue
            by1, by2 = ys.min(), ys.max() + 1
            boxes[ly] = (by1, by2, xs.min(), xs.max() + 1, len(xs))
        # Detect text bands: rows with MANY small glyph components of similar height
        # forming a horizontal line spanning MOST of the figure width. Such bands are
        # trimmed from edges. Short in-figure labels like "2x + 39°" never qualify.
        text_band = np.zeros(h, bool)
        glyphs = [(by1, by2, bx1, bx2) for ly, (by1, by2, bx1, bx2, area) in boxes.items()
                  if 12 <= (by2 - by1) <= 40 and (bx2 - bx1) <= 70 and area >= 40]
        if ink.any() and glyphs:
            ink_cols = np.where(ink.any(axis=0))[0]
            ink_span = max(1, ink_cols.max() - ink_cols.min())
            for by1, by2, bx1, bx2 in glyphs:
                aligned = [g for g in glyphs if abs(g[0] - by1) <= 8]
                span = max(g[3] for g in aligned) - min(g[2] for g in aligned)
                # >=7 glyphs => a stem sentence. Fewer glyphs (axis labels "0 1 2 3 4",
                # short labels like "Find a.") are figure content and must NOT be cut.
                if len(aligned) >= 7 and span > 0.55 * ink_span:
                    text_band[by1:by2] = True

        # figure rows: rows covered by a 'tall' component (>=GLYPH_H) or wide component.
        fig_rows = np.zeros(h, bool)
        for ly, (by1, by2, bx1, bx2, area) in boxes.items():
            tall = (by2 - by1) >= GLYPH_H
            wide = (bx2 - bx1) >= 120 and area > 300
            if tall or wide:
                fig_rows[by1:by2] = True
        # A text band is trimmed ONLY if it lies beyond the figure mass (above its
        # top / below its bottom) AND is separated by a blank row gap. In-figure
        # label rows (C/b/D/E) overlap the figure mass and are never cut.
        ys_fig = np.where(fig_rows)[0]
        if len(ys_fig) > 20:
            rc = ink.sum(axis=1)
            fy1 = max(0, ys_fig.min() - margin_px)
            fy2 = min(h, ys_fig.max() + 1 + margin_px)
            if text_band.any():
                tb_rows = np.where(text_band)[0]
                top_bands = tb_rows[tb_rows < ys_fig.min()]
                if len(top_bands):
                    lo, hi = int(top_bands.max()) + 1, int(ys_fig.min())
                    seg = rc[lo:hi] if hi > lo else np.array([0])
                    if seg.size == 0 or seg.max() <= 2:
                        fy1 = max(fy1, int(top_bands.max()) + 1)
                bot_bands = tb_rows[tb_rows > ys_fig.max()]
                if len(bot_bands):
                    lo, hi = int(ys_fig.max()) + 1, int(bot_bands.min())
                    seg = rc[lo:hi] if hi > lo else np.array([0])
                    if seg.size == 0 or seg.max() <= 2:
                        fy2 = min(fy2, int(bot_bands.min()))
            keep_rows[:] = False
            keep_rows[fy1:fy2] = True
        # also columns: keep cols with ink within kept rows
        sub = ink & keep_rows[:, None]
        cols = np.where(sub.any(axis=0))[0]
        fx1 = max(0, cols.min() - margin_px)
        fx2 = min(w, cols.max() + 1 + margin_px)
        fy1 = np.where(keep_rows)[0].min()
        fy2 = np.where(keep_rows)[0].max() + 1
        src = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
        crop = src.crop((fx1, fy1, fx2, fy2))
    else:
        fx1, fy1, fx2, fy2 = 0, 0, w, h
        crop = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    crop.save(out_path, "PNG", optimize=True)
    ax1, ay1 = rx1 + fx1, ry1 + fy1
    ax2, ay2 = rx1 + fx2, ry1 + fy2
    return {
        "page": page_num, "page_size": (W_full, H_full),
        "search_box": (rx1, ry1, rx2, ry2),
        "crop_box": (ax1, ay1, ax2, ay2),
        "crop_size": crop.size,
        "ink_margins": (margin_px, margin_px, margin_px, margin_px),
        "out_path": out_path,
    }
