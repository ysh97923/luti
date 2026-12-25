# -*- coding: utf-8 -*-
"""
Apply pure-AI visually-read 0-1000 normalized bboxes (`books/2B_TR/precise_bboxes.json`)
to re-crop / recover figures at 3x lossless vector quality from `merged_source.pdf`
(NO auto-trimming, NO heuristic bbox guessing).

Schema of `books/2B_TR/precise_bboxes.json`:
{
  "qid": {
    "page": 199,
    "bbox": [x1, y1, x2, y2]          # 0..1000 normalized coords, OR
    "bboxes": [[x1,y1,x2,y2], ...]    # optional multiple boxes stacked vertically (e.g. table + blank grid without prose!)
  },
  "qid_no_fig": null                  # confirmed visually NO figure exists on page (remove false crop / clear flag)
}
"""
import collections
import json
import math
import os
import sys
from pathlib import Path
import fitz
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_dataset as ad
import recover_vector_figures as rv
sys.path.insert(0, str(ROOT / "books" / "2B_TR"))
import fix_all_remaining_figs as ff

BOOK = "2B_TR"
WS = ROOT / "workspaces" / BOOK
FULL_PATH = WS / "full_book_items.json"
MCP_PATH = WS / "full_book_mcp_import.json"
BBOX_PATH = ROOT / "books" / BOOK / "precise_bboxes.json"
VERIFY_DIR = WS / "verify_sheets" / "visual_repaired"


def render_bbox_3x(pg: fitz.Page, bbox_norm: list[float], scale: float = 3.0) -> Image.Image:
    x1, y1, x2, y2 = bbox_norm
    pw, ph = pg.rect.width, pg.rect.height
    rect = fitz.Rect(
        max(0.0, pw * x1 / 1000.0),
        max(0.0, ph * y1 / 1000.0),
        min(pw, pw * x2 / 1000.0),
        min(ph, ph * y2 / 1000.0),
    )
    pix = pg.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=rect, alpha=False)
    return Image.frombytes("RGB", [pix.width, pix.height], pix.samples)


def stack_vertical(imgs: list[Image.Image], gap: int = 24) -> Image.Image:
    if len(imgs) == 1:
        return imgs[0]
    w = max(im.width for im in imgs)
    h = sum(im.height for im in imgs) + gap * (len(imgs) - 1)
    canvas = Image.new("RGB", (w, h), (255, 255, 255))
    y = 0
    for im in imgs:
        canvas.paste(im, ((w - im.width) // 2, y))
        y += im.height + gap
    return canvas


def compute_logical_width(nw: int, nh: int) -> str:
    w_disp = nw / 2.6
    h_disp = nh / 2.6
    if h_disp > 250.0:
        w_disp *= 250.0 / h_disp
    w_disp = max(84.0, min(440.0, w_disp))
    return f"{int(round(w_disp))}px"


def remove_vec_img(it: dict):
    imgs = []
    ad.collect_images(it.get("content", []), imgs)
    ad.collect_images(it["exercise"].get("item_list", []), imgs)
    it["content"] = [
        b for b in it.get("content", [])
        if not any(c.get("_type") == "image" and "/vec_" in (c.get("src") or "") for c in b.get("children", []))
    ]
    for sq in it["exercise"].get("item_list", []):
        sq["text"] = [
            b for b in sq.get("text", [])
            if not any(c.get("_type") == "image" and "/vec_" in (c.get("src") or "") for c in b.get("children", []))
        ]
    for u in imgs:
        if "/vec_" in u:
            lp = ROOT / u.lstrip("/")
            if lp.exists():
                lp.unlink()
    rem = []
    ad.collect_images(it.get("content", []), rem)
    ad.collect_images(it["exercise"].get("item_list", []), rem)
    if not rem:
        it["_meta"].pop("figure", None)


def make_repaired_sheets(entries: list[tuple[str, int, str]], out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in out_dir.glob("*.png"):
        f.unlink()
    per = 30
    cols, rows = 5, 6
    cw, ch = 360, 240
    sheets = []
    for idx in range(0, len(entries), per):
        batch = entries[idx : idx + per]
        part = idx // per + 1
        actual_rows = min(rows, math.ceil(len(batch) / cols))
        canvas = Image.new("RGB", (cols * cw, actual_rows * ch), (240, 244, 248))
        draw = ImageDraw.Draw(canvas)
        for i, (qid, pno, fp) in enumerate(batch):
            r, c = divmod(i, cols)
            x0, y0 = c * cw, r * ch
            draw.rectangle([x0 + 2, y0 + 2, x0 + cw - 3, y0 + ch - 3], fill=(255, 255, 255), outline=(180, 192, 208))
            with Image.open(fp) as im:
                w0, h0 = im.size
                im_rgb = im.convert("RGB")
                im_rgb.thumbnail((cw - 16, ch - 34))
                canvas.paste(im_rgb, (x0 + (cw - im_rgb.width) // 2, y0 + 6 + (ch - 34 - im_rgb.height) // 2))
            draw.text((x0 + 8, y0 + ch - 22), f"{qid} | p.{pno} ({w0}x{h0})"[:48], fill=(15, 23, 42))
        out_p = out_dir / f"repaired_p{part:02d}.png"
        canvas.save(out_p, "PNG", optimize=True)
        sheets.append(out_p.name)
    return sheets


def main():
    if not BBOX_PATH.exists():
        raise FileNotFoundError(f"Missing {BBOX_PATH}")
    spec_map = json.loads(BBOX_PATH.read_text(encoding="utf-8"))
    full = json.loads(FULL_PATH.read_text(encoding="utf-8"))
    items = full["items"]
    by_id = {it["id"]: it for it in items}

    pdfs = {}
    def get_pdf(mk):
        if mk not in pdfs:
            pdfs[mk] = fitz.open(str(WS / mk / "merged_source.pdf"))
        return pdfs[mk]

    repaired_entries = []
    cleared_no_fig = 0
    errors = []

    for qid, spec in spec_map.items():
        it = by_id.get(qid)
        if not it:
            errors.append(f"Unknown qid: {qid}")
            continue
        m = it["_meta"]
        mk = m["page_base"].strip("/").split("/")[2]

        if spec is None:
            remove_vec_img(it)
            m["flags"] = [fl for fl in (m.get("flags") or []) if fl != "VECTOR_DRAWING_CHECK"]
            cleared_no_fig += 1
            continue

        pno = int(spec.get("page") or m["page"])
        doc = get_pdf(mk)
        if not (1 <= pno <= len(doc)):
            errors.append(f"Invalid page {pno} for {qid}")
            continue
        pg = doc[pno - 1]
        boxes = spec.get("bboxes") or ([spec["bbox"]] if spec.get("bbox") else [])
        if not boxes:
            errors.append(f"No bbox for {qid}")
            continue

        imgs = [render_bbox_3x(pg, b, scale=3.0) for b in boxes]
        merged_im = stack_vertical(imgs, gap=24)
        out_p = WS / mk / "figures" / f"vec_{qid}.png"
        out_p.parent.mkdir(parents=True, exist_ok=True)
        merged_im.save(out_p, "PNG", optimize=True)

        width_css = compute_logical_width(merged_im.width, merged_im.height)
        url = f"/workspaces/{BOOK}/{mk}/figures/vec_{qid}.png"
        ff._replace_or_inject_img(it, url, width_css)
        m["page"] = pno
        m["figure"] = f"vec_{qid}.png"
        m["flags"] = [fl for fl in (m.get("flags") or []) if fl != "VECTOR_DRAWING_CHECK"]
        # Ensure single-subq image stays inside item_list[0].text
        il = it["exercise"].get("item_list") or []
        cnt = it.get("content") or []
        if len(il) == 1 and cnt:
            if all(b.get("_type") == "block" and all(c.get("_type") == "image" for c in b.get("children", [])) for b in cnt):
                il[0].setdefault("text", []).extend(cnt)
                it["content"] = []

        repaired_entries.append((qid, pno, str(out_p)))

    for d in pdfs.values():
        d.close()

    # Keep same-doc answer/analysis page >= page
    for it in items:
        m = it["_meta"]
        qp = int(m.get("page") or 0)
        qd = (m.get("question_doc") or {}).get("label")
        ad_d = (m.get("answer_doc") or {}).get("label")
        sd_d = (m.get("analysis_doc") or {}).get("label")
        if qd and qp > 0:
            if qd == ad_d and m.get("answer_page") and int(m["answer_page"]) < qp:
                m["answer_page"] = qp
            if qd == sd_d and m.get("analysis_page") and int(m["analysis_page"]) < qp:
                m["analysis_page"] = qp

    # Update quality_gate & write full_book, mcp_import, per-module items, manifest
    if "quality_gate" in full:
        full["quality_gate"]["vector_drawing_checks"] = sum(
            1 for it in items if "VECTOR_DRAWING_CHECK" in (it["_meta"].get("flags") or [])
        )

    FULL_PATH.write_text(json.dumps(full, ensure_ascii=False, indent=2), encoding="utf-8")
    mcp = {
        "schema_target": "weixue-question-bank-线上 / question_import_submit",
        "subject": full.get("subject", {"id": 9, "name": "必修数学"}),
        "chapter_version": full.get("chapter_version"),
        "chapter_tree": full.get("chapter_tree"),
        "summary": {
            "total_items": len(items),
            "total_sub_questions": sum(len(x["exercise"]["item_list"]) for x in items),
        },
        "list": [
            {
                "type": x["type"],
                "content": x["content"],
                "exercise": {
                    **x["exercise"],
                    "item_list": [{k: v for k, v in sq.items() if k != "relationTags"} for sq in x["exercise"]["item_list"]],
                },
            }
            for x in items
        ],
    }
    MCP_PATH.write_text(json.dumps(mcp, ensure_ascii=False, indent=2), encoding="utf-8")

    by_mod = collections.defaultdict(list)
    for it in items:
        by_mod[it["_meta"]["page_base"].strip("/").split("/")[2]].append(it)
    for mk, mod_items in by_mod.items():
        mp = WS / mk / "items.json"
        if mp.exists():
            md = json.loads(mp.read_text(encoding="utf-8"))
            md["items"] = mod_items
            mp.write_text(json.dumps(md, ensure_ascii=False, indent=2), encoding="utf-8")

    ref_list = []
    for it in items:
        ad.collect_images(it.get("content", []), ref_list)
        ad.collect_images(it["exercise"].get("item_list", []), ref_list)
    ref_set = set(ref_list)
    mpath = ROOT / "workspaces" / "manifest.json"
    man = json.loads(mpath.read_text(encoding="utf-8"))
    for d in man.get("documents", []):
        if d.get("id") == BOOK:
            d["figureCount"] = len(ref_set)
            d["questionCount"] = len(items)
            d["subQuestionCount"] = sum(len(x["exercise"]["item_list"]) for x in items)
    mpath.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")

    sheets = make_repaired_sheets(repaired_entries, VERIFY_DIR)
    print(f"[APPLY_VISUAL_REPAIRS] repaired={len(repaired_entries)} | cleared_no_fig={cleared_no_fig} | errors={len(errors)}")
    print(f"Verification sheets ({len(sheets)}): {sheets}")
    if errors:
        print("Errors:", errors[:20])


if __name__ == "__main__":
    main()
