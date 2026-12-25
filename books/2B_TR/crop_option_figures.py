# -*- coding: utf-8 -*-
"""Crop all 36 visually-verified MCQ option figures at 3x and build a verification contact sheet."""
import json
import pathlib
from PIL import Image, ImageDraw, ImageOps

WS = pathlib.Path("workspaces/2B_TR")
SPEC_PATH = pathlib.Path("books/2B_TR/precise_option_bboxes.json")


def trim_white(im: Image.Image, pad: int = 12, thresh: int = 248) -> Image.Image:
    gray = im.convert("L")
    mask = gray.point(lambda p: 255 if p < thresh else 0)
    bbox = mask.getbbox()
    if not bbox:
        return im
    x0, y0, x1, y1 = bbox
    x0 = max(0, x0 - pad)
    y0 = max(0, y0 - pad)
    x1 = min(im.width, x1 + pad)
    y1 = min(im.height, y1 + pad)
    return im.crop((x0, y0, x1, y1))


def main():
    spec = json.loads(SPEC_PATH.read_text("utf-8"))
    cells = []
    for qid, cfg in spec.items():
        mod = cfg["mod"]
        page = cfg["page"]
        p_path = WS / mod / "pages_3x" / f"p{page:04d}.png"
        if not p_path.exists():
            p_path = WS / mod / "pages_3x" / f"p{page:03d}.png"
        if not p_path.exists():
            # fallback render directly from merged_source.pdf at 3x
            import fitz
            pdf_path = WS / mod / "merged_source.pdf"
            doc = fitz.open(str(pdf_path))
            pix = doc[page - 1].get_pixmap(matrix=fitz.Matrix(3, 3), alpha=False)
            page_im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            doc.close()
        else:
            page_im = Image.open(p_path).convert("RGB")
        W, H = page_im.size
        fig_dir = WS / mod / "figures"
        fig_dir.mkdir(parents=True, exist_ok=True)
        for opt_letter, (x0, y0, x1, y1) in cfg["options"].items():
            px0 = int(round(x0 / 1000.0 * W))
            py0 = int(round(y0 / 1000.0 * H))
            px1 = int(round(x1 / 1000.0 * W))
            py1 = int(round(y1 / 1000.0 * H))
            crop = page_im.crop((px0, py0, px1, py1))
            crop = trim_white(crop, pad=14)
            out_name = f"opt_{qid}_{opt_letter}.png"
            out_path = fig_dir / out_name
            crop.save(out_path, optimize=True)
            cells.append((f"{qid} [{opt_letter}] ({crop.width}x{crop.height})", out_path))
            print(f"Saved {out_path} ({crop.width}x{crop.height})")

    # Build 4-column x 9-row contact sheet (each row = 1 question A, B, C, D)
    cols, cw, ch = 4, 420, 250
    rows = (len(cells) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw, rows * ch), (242, 242, 242))
    draw = ImageDraw.Draw(sheet)
    for idx, (label, fp) in enumerate(cells):
        r, c = divmod(idx, cols)
        x0, y0 = c * cw, r * ch
        draw.rectangle([x0 + 3, y0 + 3, x0 + cw - 4, y0 + ch - 4], fill=(255, 255, 255), outline=(170, 170, 170))
        draw.text((x0 + 10, y0 + 6), label, fill=(0, 60, 170))
        im = Image.open(fp).convert("RGB")
        im.thumbnail((cw - 24, ch - 38))
        ix = x0 + (cw - im.width) // 2
        iy = y0 + 28 + (ch - 34 - im.height) // 2
        sheet.paste(im, (ix, iy))
    out_sheet = WS / "verify_sheets" / "option_figs_verify.png"
    sheet.save(out_sheet)
    print(f"Saved 36-option verification sheet -> {out_sheet} ({sheet.width}x{sheet.height})")


if __name__ == "__main__":
    main()
