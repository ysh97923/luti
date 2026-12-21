"""Mandatory crop quality gate.

Detects the ONE failure that matters: a horizontal band of stem text inside the
crop (many same-height, narrow glyphs aligned in a row spanning most of the
width). Uses connected components so figure grids / long lines never trigger.

Other checks: empty / too small.
"""
import os
import sys
import argparse
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crop_figure_clean import _label

MIN_GLYPHS = 8
SPAN_RATIO = 0.5


def check_crop(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(np.int16)
    h, w, _ = a.shape
    if h < 20 or w < 20:
        return ["too_small"]
    band = np.concatenate([a[0:4].reshape(-1, 3), a[-4:].reshape(-1, 3),
                           a[:, 0:4].reshape(-1, 3), a[:, -4:].reshape(-1, 3)])
    bg = np.median(band, axis=0)
    ink = np.max(np.abs(a - bg), axis=2) > 24
    if not ink.any():
        return ["empty"]
    problems = []
    rc = ink.sum(axis=1)
    if (rc < 3).mean() > 0.75:
        problems.append("near_empty")
    # contiguous glyph components: narrow + text-height
    lab, n = _label(ink)
    glyphs = []
    for ly in range(1, n + 1):
        ys, xs = np.where(lab == ly)
        if len(xs) < 30:
            continue
        by1, by2 = ys.min(), ys.max() + 1
        bx1, bx2 = xs.min(), xs.max() + 1
        gw, gh = bx2 - bx1, by2 - by1
        if 14 <= gh <= 42 and gw <= 75 and len(xs) >= 45 and gw / max(gh, 1) < 3.2:
            glyphs.append((by1, by2, bx1, bx2))
    if glyphs:
        ink_cols = np.where(ink.any(axis=0))[0]
        span_all = max(1, ink_cols.max() - ink_cols.min())
        for g in glyphs:
            aligned = [o for o in glyphs if abs(o[0] - g[0]) <= 8]
            span = max(o[3] for o in aligned) - min(o[2] for o in aligned)
            if len(aligned) >= MIN_GLYPHS and span > SPAN_RATIO * span_all:
                problems.append("stem_text")
                break
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", default="workspaces/1B")
    ap.add_argument("--parts", nargs="*", default=["ch7", "ch8", "ch9", "ch10", "ch11", "ch12", "bonus"])
    a = ap.parse_args()
    root = a.workspace
    if not os.path.isabs(root):
        root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), root)
    fails = []
    total = 0
    for part in a.parts:
        fd = os.path.join(root, part, "figures")
        if not os.path.isdir(fd):
            continue
        for f in sorted(os.listdir(fd)):
            if not f.endswith(".png"):
                continue
            total += 1
            probs = check_crop(os.path.join(fd, f))
            if probs:
                fails.append((part, f, probs))
    print(f"[crop-gate] {total} crops, {len(fails) if not fails else 'FAIL'} failures")
    for part, f, probs in fails:
        print(f"  FAIL {part}/{f}: {','.join(probs)}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
