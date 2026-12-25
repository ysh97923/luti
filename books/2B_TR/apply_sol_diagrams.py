# -*- coding: utf-8 -*-
"""Merge visually-read 0-1000 solution diagram bboxes, crop at 3x, verify via contact sheets, and inject into 2B_TR."""
import json
import pathlib
import sys
import fitz
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

sys.path.insert(0, str(pathlib.Path("scripts").resolve()))
sys.path.insert(0, str(pathlib.Path("books/2B_TR").resolve()))
from weixue_builder import text_to_pt
from apply_full_audit_fixes import make_img_block, sync_all_outputs

WS = pathlib.Path("workspaces/2B_TR")
VERIFY_DIR = WS / "verify_sheets"
MERGED_SPEC = pathlib.Path("books/2B_TR/precise_sol_bboxes.json")
FULL_ITEMS_PATH = WS / "full_book_items.json"


def trim_white(im: Image.Image, pad: int = 14, thresh: int = 248) -> Image.Image:
    gray = im.convert("L")
    mask = gray.point(lambda p: 255 if p < thresh else 0)
    bbox = mask.getbbox()
    if not bbox:
        return im
    x0, y0, x1, y1 = bbox
    return im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))


def enhance_sol_png(fp: pathlib.Path) -> int:
    im = Image.open(fp)
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        rgba = im.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, rgba).convert("RGB")
    else:
        im = im.convert("RGB")
    w0, h0 = im.size
    # Logical display width proportional to 3x PDF crop, comfortably readable for constructions & charts
    disp_w = int(round(w0 / 2.25))
    disp_w = max(140, min(390, disp_w))
    if w0 > 0 and (disp_w * h0 / w0) > 260:
        disp_w = max(120, int(round(260 * w0 / h0)))

    long_edge = max(w0, h0)
    if long_edge < 360:
        scale = min(2.5, 360.0 / long_edge)
        nw, nh = int(round(w0 * scale)), int(round(h0 * scale))
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
        im = ImageEnhance.Contrast(im).enhance(1.08)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.0, percent=85, threshold=4))
        im.save(fp, optimize=True)
    return disp_w


def load_page_3x(mod: str, page_1idx: int, pdf_cache: dict) -> Image.Image:
    p_path = WS / mod / "pages_3x" / f"p{page_1idx:04d}.png"
    if not p_path.exists():
        p_path = WS / mod / "pages_3x" / f"p{page_1idx:03d}.png"
    if p_path.exists():
        return Image.open(p_path).convert("RGB")
    if mod not in pdf_cache:
        pdf_cache[mod] = fitz.open(str(WS / mod / "merged_source.pdf"))
    doc = pdf_cache[mod]
    pix = doc[page_1idx - 1].get_pixmap(matrix=fitz.Matrix(3, 3), alpha=False)
    return Image.frombytes("RGB", [pix.width, pix.height], pix.samples)


def main():
    merged = {}
    for s in (1, 2, 3):
        sp = VERIFY_DIR / f"sol_bboxes_slice{s}.json"
        if sp.exists():
            data = json.loads(sp.read_text("utf-8"))
            print(f"Loaded {sp.name}: {len(data)} entries")
            merged.update(data)
    # Also preserve any manual refinements already in MERGED_SPEC if slices don't exist
    if not merged and MERGED_SPEC.exists():
        merged = json.loads(MERGED_SPEC.read_text("utf-8"))
    MERGED_SPEC.write_text(json.dumps(merged, indent=2, ensure_ascii=False), "utf-8")
    print(f"Merged total entries in {MERGED_SPEC}: {len(merged)}")

    raw_full = json.loads(FULL_ITEMS_PATH.read_text("utf-8"))
    items = raw_full["items"]
    by_id = {it["id"]: it for it in items}

    pdf_cache = {}
    page_cache = {}
    cells = []
    injected = 0

    for key, cfg in sorted(merged.items()):
        qid, sq_part = key.rsplit("__sq", 1)
        sort_num = int(sq_part)
        mod = cfg["mod"]
        page = int(cfg["page"])
        bboxes = []
        if cfg.get("bbox"):
            bboxes.append((page, cfg["bbox"]))
        for eb in cfg.get("extra_bboxes") or []:
            if isinstance(eb, dict):
                bboxes.append((int(eb.get("page", page)), eb["bbox"]))
            elif isinstance(eb, list) and len(eb) == 4:
                bboxes.append((page, eb))

        fig_dir = WS / mod / "figures"
        fig_dir.mkdir(parents=True, exist_ok=True)
        img_blocks = []

        for bi, (pg, bb) in enumerate(bboxes):
            if (mod, pg) not in page_cache:
                page_cache[(mod, pg)] = load_page_3x(mod, pg, pdf_cache)
            pim = page_cache[(mod, pg)]
            W, H = pim.size
            x0, y0, x1, y1 = bb
            crop = pim.crop((
                int(round(x0 / 1000.0 * W)),
                int(round(y0 / 1000.0 * H)),
                int(round(x1 / 1000.0 * W)),
                int(round(y1 / 1000.0 * H)),
            ))
            crop = trim_white(crop, pad=14)
            suffix = "" if bi == 0 else f"_{bi + 1}"
            fname = f"sol_{qid}_sq{sort_num}{suffix}.png"
            out_p = fig_dir / fname
            crop.save(out_p, optimize=True)
            disp_w = enhance_sol_png(out_p)
            src_url = f"/workspaces/2B_TR/{mod}/figures/{fname}"
            img_blocks.append(make_img_block(src_url, fname, disp_w, f"sol_{qid}_sq{sort_num}_{bi}"))
            cells.append((f"{qid} sq{sort_num}{suffix} [p.{pg}] ({crop.width}x{crop.height})", out_p))

        it = by_id[qid]
        # Update analysis_page to the exact visually-verified solution page so 3-way linkage lands right on target!
        meta = it["_meta"]
        meta["analysis_page"] = page
        if not meta.get("analysis_doc") and meta.get("question_doc"):
            meta["analysis_doc"] = meta["question_doc"]

        sq = next(s for s in it["exercise"]["item_list"] if s.get("sort") == sort_num)
        sol_blocks = []
        sol_txt = (cfg.get("sol_text") or "").strip()
        if sol_txt:
            sol_blocks.extend(text_to_pt(sol_txt, f"soltxt_{qid}_sq{sort_num}"))
        sol_blocks.extend(img_blocks)
        sq["analysis"] = sol_blocks
        injected += 1

    for d in pdf_cache.values():
        d.close()

    # Build verification contact sheets (20 per page, 4x5)
    per_page = 20
    for pi in range(0, len(cells), per_page):
        chunk = cells[pi : pi + per_page]
        cols, cw, ch = 4, 440, 310
        rows_n = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cw, rows_n * ch), (242, 242, 242))
        draw = ImageDraw.Draw(sheet)
        for idx, (label, fp) in enumerate(chunk):
            r, c = divmod(idx, cols)
            x0, y0 = c * cw, r * ch
            draw.rectangle([x0 + 3, y0 + 3, x0 + cw - 4, y0 + ch - 4], fill=(255, 255, 255), outline=(170, 170, 170))
            draw.text((x0 + 10, y0 + 6), label, fill=(0, 60, 170))
            im = Image.open(fp).convert("RGB")
            im.thumbnail((cw - 24, ch - 38))
            ix = x0 + (cw - im.width) // 2
            iy = y0 + 28 + (ch - 34 - im.height) // 2
            sheet.paste(im, (ix, iy))
        out_sheet = VERIFY_DIR / f"sol_figs_verify_p{pi // per_page + 1}.png"
        sheet.save(out_sheet)
        print(f"Saved {out_sheet} ({len(chunk)} crops)")

    print(f"Injected {injected} solution diagram entries ({len(cells)} total images).")
    sync_all_outputs(raw_full)
    print("DONE!")


if __name__ == "__main__":
    main()
