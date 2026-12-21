"""Robust figure isolation from a seed bbox using pure-numpy connected components.

Problem solved: a generous seed box contains the figure PLUS adjacent stem text.
We render the region at 3x, build an ink mask, find connected components, and
keep only the component(s) that form the diagram (large connected ink), dropping
thin text rows. Tables / charts are handled by a row-density fallback.
"""
import os
import fitz
import numpy as np
from PIL import Image

from crop_3x_tool import _get_doc, set_source, render_3x_lanczos_refined


def _label_components(mask):
    """4-connected component labeling via union-find (pure numpy loop)."""
    h, w = mask.shape
    labels = np.zeros((h, w), dtype=np.int32)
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
        row = mask[y]
        xs = np.where(row)[0]
        for x in xs:
            up = labels[y - 1, x] if y > 0 else 0
            left = labels[y, x - 1] if x > 0 else 0
            if up == 0 and left == 0:
                cur += 1
                parent.append(cur)
                labels[y, x] = cur
            elif up != 0 and left == 0:
                labels[y, x] = up
            elif up == 0 and left != 0:
                labels[y, x] = left
            else:
                labels[y, x] = min(up, left)
                union(int(up), int(left))
    # normalize
    for y in range(h):
        for x in np.where(mask[y])[0]:
            labels[y, x] = find(int(labels[y, x]))
    return labels, cur


def crop_figure_iso(page_num, seed_bbox, out_path, margin_px=30, color_thresh=26,
                    ink_thresh=0.16, pad_norm=34, erode=0, debug=False):
    """Isolate the figure near the seed center and crop deterministically.

    seed_bbox: [x1,y1,x2,y2] page-normalized 0..1000, roughly around the figure.
    Returns info compatible with make_verification_sheets.
    """
    doc = _get_doc()
    pg = doc[page_num - 1]
    pw, ph = pg.rect.width, pg.rect.height
    W_full, H_full = int(round(pw * 3)), int(round(ph * 3))

    x1n, y1n, x2n, y2n = seed_bbox
    sx1n, sy1n = max(0, x1n - pad_norm), max(0, y1n - pad_norm)
    sx2n, sy2n = min(1000, x2n + pad_norm), min(1000, y2n + pad_norm)
    rx1, ry1 = int(sx1n / 1000 * W_full), int(sy1n / 1000 * H_full)
    rx2, ry2 = int(sx2n / 1000 * W_full), int(sy2n / 1000 * H_full)
    rect_pt = (rx1 / 3.0, ry1 / 3.0, rx2 / 3.0, ry2 / 3.0)
    patch = render_3x_lanczos_refined(page_num, rect_pt=rect_pt)
    arr = np.asarray(patch).astype(np.int16)
    h, w, _ = arr.shape

    # background from frame
    band = np.concatenate([
        arr[0:4].reshape(-1, 3), arr[-4:].reshape(-1, 3),
        arr[:, 0:4].reshape(-1, 3), arr[:, -4:].reshape(-1, 3),
    ])
    bg = np.median(band, axis=0)
    diff = np.max(np.abs(arr - bg), axis=2)
    # ink mask; exclude very light colored fills by requiring reasonably dark
    ink = diff > color_thresh

    # Seed core in patch coords (the trusted figure center region)
    ctx1 = int((x1n - sx1n) / 1000.0 * W_full)
    cty1 = int((y1n - sy1n) / 1000.0 * H_full)
    ctx2 = int((x2n - sx1n) / 1000.0 * W_full)
    cty2 = int((y2n - sy1n) / 1000.0 * H_full)
    ctx1, cty1 = max(0, ctx1), max(0, cty1)
    ctx2, cty2 = min(w, ctx2), min(h, cty2)
    core = np.zeros((h, w), dtype=bool)
    core[cty1:cty2, ctx1:ctx2] = True

    labels, n = _label_components(ink)
    comps = []
    for lab in range(1, n + 1):
        ys, xs = np.where(labels == lab)
        if len(xs) < 40:
            continue
        area = len(xs)
        bx1, by1, bx2, by2 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        cw, ch = bx2 - bx1, by2 - by1
        overlap = int(core[by1:by2, bx1:bx2].sum())
        comps.append({
            "lab": lab, "area": area, "box": (bx1, by1, bx2, by2),
            "w": cw, "h": ch, "overlap": overlap,
        })

    # Select: components with meaningful overlap with seed core, or large blobs.
    keep = [c for c in comps if c["overlap"] > 30 or (c["area"] > 600 and c["w"] > 25 and c["h"] > 25)]
    if not keep:
        keep = comps
    kx1 = min(c["box"][0] for c in keep)
    ky1 = min(c["box"][1] for c in keep)
    kx2 = max(c["box"][2] for c in keep)
    ky2 = max(c["box"][3] for c in keep)

    # Add clean margin inside patch
    fx1, fy1 = max(0, kx1 - margin_px), max(0, ky1 - margin_px)
    fx2, fy2 = min(w, kx2 + margin_px), min(h, ky2 + margin_px)
    crop = patch.crop((fx1, fy1, fx2, fy2))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    crop.save(out_path, "PNG", optimize=True)

    # Absolute crop box in full-page 3x pixels
    abx1, aby1 = rx1 + fx1, ry1 + fy1
    abx2, aby2 = rx1 + fx2, ry1 + fy2
    ink_margins = (fx1 - kx1 if kx1 > fx1 else 0, fy1 - ky1 if ky1 > fy1 else 0,
                   fx2 - kx2 if kx2 < fx2 else 0, fy2 - ky2 if ky2 < fy2 else 0)
    return {
        "page": page_num,
        "page_size": (W_full, H_full),
        "search_box": (rx1, ry1, rx2, ry2),
        "crop_box": (abx1, aby1, abx2, aby2),
        "crop_size": crop.size,
        "ink_margins": ink_margins,
        "out_path": out_path,
        "n_comps": n,
        "kept": len(keep),
    }
