# -*- coding: utf-8 -*-
"""Mechanical contact sheets for FULL visual QA of every figure asset in
workspaces/3A_TR/*/figures/ (1950 files). Script only assembles; defect
judgement is done by the agent viewing each sheet (read_file).
Output: workspaces/3A_TR/tools/allfigs/sheet_NN.png + manifest.txt
(index -> module/file, pixel size, ink ratio for triage reference).
"""
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WS = os.path.join(ROOT, "workspaces", "3A_TR")
OUT = os.path.join(WS, "tools", "allfigs")
PER_SHEET = 48
COLS, ROWS = 8, 6
CW, CH = 330, 232

os.makedirs(OUT, exist_ok=True)
files = []
for mod in sorted(os.listdir(WS)):
    fdir = os.path.join(WS, mod, "figures")
    if not os.path.isdir(fdir):
        continue
    for fn in sorted(os.listdir(fdir)):
        if fn.lower().endswith((".png", ".jpg", ".jpeg", ".gif")):
            files.append((mod, fn, os.path.join(fdir, fn)))
print(f"total figure files: {len(files)}")

manifest = []
sheets = (len(files) + PER_SHEET - 1) // PER_SHEET
for si in range(sheets):
    chunk = files[si * PER_SHEET:(si + 1) * PER_SHEET]
    canvas = Image.new("RGB", (COLS * CW, ROWS * CH), (242, 245, 250))
    draw = ImageDraw.Draw(canvas)
    for i, (mod, fn, fp) in enumerate(chunk):
        idx = si * PER_SHEET + i + 1
        r, c = divmod(i, COLS)
        x0, y0 = c * CW, r * CH
        draw.rectangle([x0, y0, x0 + CW - 2, y0 + CH - 2], fill=(255, 255, 255), outline=(190, 200, 215))
        try:
            im = Image.open(fp).convert("RGB")
            w0, h0 = im.size
            # ink ratio (non-white) for triage
            small = im.resize((max(1, im.width // 8), max(1, im.height // 8)))
            px = list(small.getdata())
            ink = sum(1 for p in px if min(p) < 230) / max(1, len(px))
            im.thumbnail((CW - 16, CH - 42))
            canvas.paste(im, (x0 + (CW - im.width) // 2, y0 + 8 + (CH - 42 - im.height) // 2))
            label = f"#{idx} {mod}/{fn}"
            if len(label) > 52:
                label = label[:26] + ".." + label[-24:]
            draw.text((x0 + 6, y0 + CH - 30), label, fill=(30, 41, 59))
            draw.text((x0 + 6, y0 + CH - 16), f"{w0}x{h0} ink{ink:.2f}", fill=(120, 130, 145))
            manifest.append(f"{idx}\t{mod}/{fn}\t{w0}x{h0}\tink={ink:.3f}")
        except Exception as e:
            draw.text((x0 + 6, y0 + 30), f"ERR {e}", fill=(200, 0, 0))
            manifest.append(f"{idx}\t{mod}/{fn}\tERROR {e}")
    out = os.path.join(OUT, f"sheet_{si + 1:02d}.png")
    canvas.save(out)
    print(f"sheet {si + 1}/{sheets}: {out}")

with open(os.path.join(OUT, "manifest.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(manifest) + "\n")
print("manifest written")
