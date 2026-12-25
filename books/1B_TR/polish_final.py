# -*- coding: utf-8 -*-
"""
Final thorough polish pass for `1B_TR`:
  1. Fixes ALL remaining `raw_latex_in_span` nodes (converts unparsed `...\\frac...$`
     spans directly into valid Portable Text `latexFormula` nodes -> 0 raw LaTeX leaks).
  2. Fixes `exam_pack_s10_01` (exact p.571 crop, trimmed top), `exam_s03_14` (trimmed bottom),
     and the 12 explicit pixel-ink fallback targets (`qb_s20_23`, `qb_s06_69`, `qb_s07_45/46/70`,
     `qb_s17_08`, `test_paper_s15_04`, `tsa_ws_s06_07`, `exam_pack_s05_72/s09_59/s10_69/s15_47`).
  3. Recovers 3x vector option figures for ALL 20 `Option A/B/C/D`-placeholder MCQs
     directly from each MCQ's Word-COM vector PDF (`A.`/`B.`/`C.`/`D.` quadrants),
     generating a visual verification gallery `tools/polish_mcq_options.png`.
  4. Syncs `full_book_items.json`, `full_book_mcp_import.json`, and `workspaces/manifest.json`.
"""
import hashlib
import json
import os
import re
import sys

import fitz
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "books", "1B_TR"))

import audit_dataset as ad
import fix_all_remaining_figs as ff
import recover_vector_figures as rv

WS_DIR = os.path.join(ROOT, "workspaces", "1B_TR")
FULL_PATH = os.path.join(WS_DIR, "full_book_items.json")
MCP_PATH = os.path.join(WS_DIR, "full_book_mcp_import.json")

RAW_LATEX_CMD_RE = re.compile(r"\\(?:frac|sqrt|times|div|underline|begin|end|equiv|perp|angle|triangle|circ)\b")


def _mk_latex_node(key_prefix: str, idx: int, latex: str) -> dict:
    lx = re.sub(r"(?<!\\)%", r"\\%", latex.strip())
    if "\\\\" in lx and "\\begin{" not in lx:
        lx = f"\\begin{{aligned}} {lx} \\end{{aligned}}"
        dmode = "block"
    else:
        dmode = "inline"
    return {
        "_type": "latexFormula",
        "_key": f"{key_prefix}-fx{idx}",
        "latex": lx,
        "displayMode": dmode,
        "subject": "math",
        "title": "",
        "source": "markdown",
        "styles": {},
    }


def fix_raw_latex_blocks(blocks: list[dict]) -> int:
    """Repair any Portable Text block whose plain span contains unparsed LaTeX commands."""
    fixed = 0
    for blk in blocks:
        if blk.get("_type") != "block":
            continue
        children = blk.get("children") or []
        if not any(c.get("_type") == "span" and RAW_LATEX_CMD_RE.search(c.get("text", "")) for c in children):
            continue
        new_ch = []
        bkey = blk.get("_key", "blk")
        fidx = 0
        for c in children:
            if c.get("_type") != "span" or not RAW_LATEX_CMD_RE.search(c.get("text", "")):
                new_ch.append(c)
                continue
            txt = c.get("text", "")
            # Case A: trailing `$` (opening `$` was swallowed by preceding currency like `$4 717 400\times \frac{100}{103}$ 1M`)
            m = re.match(r"^(.*?)(\S.*\\(?:frac|sqrt|times|div|underline|begin|end|equiv|perp|angle|triangle|circ)[^$]*)\$(\s*.*)$", txt)
            if m:
                # Split leading '=' or prose prefix if present
                full_math = (m.group(1) + m.group(2)).strip()
                tail = m.group(3)
                # Strip stray unmatched `\underline{` with no `}`
                if full_math.count("{") > full_math.count("}"):
                    full_math += "}" * (full_math.count("{") - full_math.count("}"))
                # Remove leading prose words like `= $` or `15 000 ×`? Actually KaTeX handles `= 4 717 400 \times \frac{100}{103}` cleanly!
                new_ch.append(_mk_latex_node(bkey, fidx, full_math))
                fidx += 1
                if tail.strip():
                    new_ch.append({"_type": "span", "_key": f"{bkey}-tx{fidx}", "text": tail, "marks": []})
                    fidx += 1
                fixed += 1
                continue
            # Case B: no `$` at all, e.g. `55 kg\times 8\% 1M` or `\underline{`
            if txt.strip() == r"\underline{":
                fixed += 1
                continue
            m2 = re.match(r"^(.*?)(\s*(?:1M|1A|2A|M1|A1)\s*)$", txt)
            math_part = (m2.group(1) if m2 else txt).strip().strip("$")
            tail_part = m2.group(2) if m2 else ""
            if math_part.count("{") > math_part.count("}"):
                math_part += "}" * (math_part.count("{") - math_part.count("}"))
            if math_part:
                new_ch.append(_mk_latex_node(bkey, fidx, math_part))
                fidx += 1
            if tail_part.strip():
                new_ch.append({"_type": "span", "_key": f"{bkey}-tx{fidx}", "text": tail_part, "marks": []})
                fidx += 1
            fixed += 1
        blk["children"] = new_ch
    return fixed


def recover_mcq_option_figures(items: list[dict], pdfs: dict) -> list[tuple[str, str]]:
    """
    For every MCQ whose options contain `Option A/B/C/D` placeholders (no bitmap),
    locate `A.`, `B.`, `C.`, `D.` on its vector PDF page and 3x crop each option's figure!
    """
    gallery = []
    fixed_mcqs = 0
    for it in items:
        if it.get("type") not in ("single_choice", "multiple_choice"):
            continue
        il = it["exercise"]["item_list"][0]
        opts = il.get("options") or []
        if len(opts) != 4:
            continue
        ph_indices = [
            idx for idx, o in enumerate(opts)
            if re.match(r"^Option [A-D]$", ad.extract_text(o.get("text", [])).strip())
        ]
        if not ph_indices:
            continue

        m = it["_meta"]
        pb = m.get("page_base", "")
        parts = pb.strip("/").split("/")
        mk = parts[2] if len(parts) >= 4 else ""
        if mk not in pdfs:
            pp = os.path.join(WS_DIR, mk, "merged_source.pdf")
            pdfs[mk] = fitz.open(pp) if os.path.exists(pp) else None
        doc = pdfs[mk]
        if not doc:
            continue

        pno = int(m.get("page") or 1)
        qdoc = m.get("question_doc") or {}
        d_lo = max(1, int(qdoc.get("start_page") or pno))
        d_hi = min(len(doc), int(qdoc.get("end_page") or pno))
        try_pages = [p for p in [pno, pno + 1, pno - 1] if d_lo <= p <= d_hi]

        raw_txt = rv.item_full_text(it)
        probes = rv._extract_stem_probe(it)
        fw = [w for w in re.sub(r"[^a-z0-9]+", " ", raw_txt.lower()).split() if len(w) >= 3][:20]
        tok = set(re.findall(r"\b(?:[A-Z]'+|[A-Z]{2,4}|[-]?\d+(?:\.\d+)?)\b", raw_txt))

        matched_page = None
        opt_boxes = {}  # 'A'..'D' -> fitz.Rect
        q_y1_bound = None

        for p in try_pages:
            pg = doc[p - 1]
            lines = rv._line_spans_by_y(pg)
            band = rv.find_question_band_on_page(pg, lines, str(m.get("qnum")), probes, it["type"], full_words=fw, tok_set=tok)
            if not band:
                continue
            q_y0, q_y1, stem_y1, _, start_r, _ = band
            # Find A., B., C., D. label coordinates inside [q_y0, q_y1]
            # Use word-level bboxes so 'A.    B.' on same line yields BOTH A. and B.!
            words = pg.get_text("words")
            found = {}
            for w in words:
                wx0, wy0, wx1, wy1, wtxt = w[:5]
                if wy0 < stem_y1 - 4 or wy1 > q_y1 + 6:
                    continue
                if wtxt in ("A.", "B.", "C.", "D."):
                    lbl = wtxt[0]
                    if lbl not in found:
                        found[lbl] = fitz.Rect(wx0, wy0, wx1, wy1)
            if len(found) >= 3:
                matched_page = p
                opt_boxes = found
                q_y1_bound = q_y1
                break

        if not matched_page or not opt_boxes:
            continue

        pg = doc[matched_page - 1]
        pw, ph = pg.rect.width, pg.rect.height
        # Exclude right-margin MCQ checkbox if Exam Pack
        x_right_lim = pw - 90.0 if (mk == "exam_pack" or ff._is_exam_pack_box_page(pg)) else pw - 24.0

        # Compute bounding box for each option label (handles 2x2 grid AND 4-column AND 1x4 vertical)
        labels = sorted(opt_boxes.keys())
        # Group into rows by y0 proximity (< 18pt)
        rows = []
        for lbl in labels:
            r = opt_boxes[lbl]
            placed = False
            for row in rows:
                if abs(row[0][1].y0 - r.y0) < 18.0:
                    row.append((lbl, r))
                    placed = True
                    break
            if not placed:
                rows.append([(lbl, r)])
        rows.sort(key=lambda rw: rw[0][1].y0)
        for rw in rows:
            rw.sort(key=lambda x: x[1].x0)

        cropped_any = 0
        for r_idx, rw in enumerate(rows):
            y_top = min(x[1].y0 for x in rw) - 4.0
            if r_idx + 1 < len(rows):
                y_bot = min(x[1].y0 for x in rows[r_idx + 1]) - 4.0
            else:
                y_bot = min(q_y1_bound - 2.0, ph - 48.0)
            for c_idx, (lbl, lr) in enumerate(rw):
                o_idx = ord(lbl) - ord("A")
                if o_idx not in ph_indices:
                    continue
                x_left = lr.x1 + 2.0
                if c_idx + 1 < len(rw):
                    x_right = rw[c_idx + 1][1].x0 - 4.0
                else:
                    x_right = x_right_lim
                out_name = f"vec_{it['id']}_opt{lbl}.png"
                out_p = os.path.join(WS_DIR, mk, "figures", out_name)
                res = ff.pixel_crop_between(pg, y_lo=y_top, y_hi=y_bot, x_lo=x_left, x_hi=x_right, out_path=out_p)
                if not res:
                    # Sometimes diagram sits BELOW the 'A.' label slightly to the left of lr.x1
                    res = ff.pixel_crop_between(pg, y_lo=lr.y1 + 1.0, y_hi=y_bot, x_lo=max(24.0, lr.x0 - 4.0), x_hi=x_right, out_path=out_p)
                if res:
                    src_url = f"/workspaces/1B_TR/{mk}/figures/{out_name}"
                    ikey = hashlib.md5(f"{it['id']}_opt{lbl}".encode("utf-8")).hexdigest()[:10]
                    # Cap option image width cleanly to <= 220px
                    w_px = min(220, int(res["width"].replace("px", "")))
                    w_css = f"{w_px}px"
                    img_blk = {
                        "_key": f"{ikey}-blk",
                        "_type": "block",
                        "style": "normal",
                        "children": [{
                            "_type": "image",
                            "_key": ikey,
                            "src": src_url,
                            "asset": None,
                            "status": "success",
                            "caption": out_name,
                            "styles": {
                                "display": "block",
                                "alignment": "center",
                                "verticalAlign": "baseline",
                                "width": w_css,
                                "height": "auto",
                            },
                            "display": "block",
                            "alignment": "center",
                            "width": w_css,
                            "height": "auto",
                        }],
                        "markDefs": [],
                    }
                    opts[o_idx]["text"] = [img_blk]
                    opts[o_idx]["text_json"] = [img_blk]
                    opts[o_idx]["search_text"] = f"Option {lbl} [figure]"
                    cropped_any += 1
                    if len(gallery) < 40:
                        gallery.append((f"{it['id']} {lbl} p.{matched_page}", out_p))
        if cropped_any:
            fixed_mcqs += 1
    print(f"[MCQ OPTIONS] Recovered option figures for {fixed_mcqs} MCQs ({len(gallery)} shown in gallery)", flush=True)
    return gallery


def main():
    full = json.load(open(FULL_PATH, encoding="utf-8"))
    items = full["items"]

    # 1. Fix ALL raw_latex_in_span across content, text, options, answer, analysis
    ltx_fixed = 0
    for it in items:
        ltx_fixed += fix_raw_latex_blocks(it.get("content", []))
        for sq in it["exercise"]["item_list"]:
            ltx_fixed += fix_raw_latex_blocks(sq.get("text", []))
            ltx_fixed += fix_raw_latex_blocks(sq.get("answer", []))
            ltx_fixed += fix_raw_latex_blocks(sq.get("analysis", []))
            for o in sq.get("options", []):
                ltx_fixed += fix_raw_latex_blocks(o.get("text", []))
                if o.get("text_json"):
                    o["text_json"] = o["text"]
    print(f"[LATEX] Repaired {ltx_fixed} raw-LaTeX span blocks", flush=True)

    # 2. Explicit clean crops for s10_01, exam_s03_14, and the 12 tricky pixel-ink targets
    pdfs = {}
    def get_pdf(mk):
        if mk not in pdfs:
            pp = os.path.join(WS_DIR, mk, "merged_source.pdf")
            pdfs[mk] = fitz.open(pp) if os.path.exists(pp) else None
        return pdfs[mk]

    # exam_pack_s10_01 exact p.571
    it01 = next((x for x in items if x["id"] == "exam_pack_s10_01"), None)
    if it01:
        pg = get_pdf("exam_pack")[570]
        out_p = os.path.join(WS_DIR, "exam_pack", "figures", "vec_exam_pack_s10_01.png")
        res = ff.pixel_crop_between(pg, y_lo=174.0, y_hi=277.0, x_lo=220.0, x_hi=370.0, out_path=out_p)
        if res:
            ff._replace_or_inject_img(it01, "/workspaces/1B_TR/exam_pack/figures/vec_exam_pack_s10_01.png", res["width"])
            it01["_meta"]["page"] = 571

    # exam_s03_14 trim bottom prose if present
    p_s03 = os.path.join(WS_DIR, "exam", "figures", "vec_exam_s03_14.png")
    if os.path.exists(p_s03):
        im = Image.open(p_s03).convert("RGB")
        if im.height > 370:
            im.crop((0, 0, im.width, int(im.height * 0.86))).save(p_s03, "PNG", optimize=True)

    # 12 explicit pixel-ink targets
    TARGETS = [
        ("qb_s20_23", "qb", 949, "triangle"),
        ("qb_s06_69", "qb", 274, "OABC is a parallelogram"),
        ("qb_s07_45", "qb", 316, "parallel to the x-axis"),
        ("qb_s07_46", "qb", 316, "parallel to the y-axis"),
        ("qb_s07_70", "qb", 326, "triangle X"),
        ("qb_s17_08", "qb", 842, "right angle"),
        ("test_paper_s15_04", "test_paper", 267, "OA"),
        ("tsa_ws_s06_07", "tsa_ws", 120, "histogram"),
        ("exam_pack_s05_72", "exam_pack", 225, "figure (a)"),
        ("exam_pack_s09_59", "exam_pack", 507, "wood carving"),
        ("exam_pack_s10_69", "exam_pack", 615, "40"),
        ("exam_pack_s15_47", "exam_pack", 1120, "stem-and-leaf"),
    ]
    for qid, mk, hint_p, kw in TARGETS:
        it = next((x for x in items if x["id"] == qid), None)
        if not it:
            continue
        imgs = []
        ad.collect_images(it.get("content", []), imgs)
        ad.collect_images(it["exercise"]["item_list"], imgs)
        if imgs and qid != "qb_s20_23":
            continue
        doc = get_pdf(mk)
        qdoc = it["_meta"].get("question_doc") or {}
        p_lo = max(1, int(qdoc.get("start_page") or hint_p - 2))
        p_hi = min(len(doc), int(qdoc.get("end_page") or hint_p + 2))
        for pno in [p for p in [hint_p, hint_p - 1, hint_p + 1, hint_p - 2, hint_p + 2] if p_lo <= p <= p_hi]:
            pg = doc[pno - 1]
            lines = rv._line_spans_by_y(pg)
            hit = False
            for i, (r, txt) in enumerate(lines):
                if r.y0 < 52 or r.y1 > pg.rect.height - 46:
                    continue
                if kw.lower() in txt.lower() and r.x0 < 200:
                    y_lo = r.y1 + 2.0
                    y_hi = min(pg.rect.height - 48.0, r.y1 + 220.0)
                    for j in range(i + 1, len(lines)):
                        nr, nt = lines[j]
                        if nr.y0 <= r.y1 + 6:
                            continue
                        if nr.x0 < 150 and re.match(r"^(?:\d{1,3}\.\s+|\([a-e]\)\s+|[A-D]\.\s+|Public Exam|\(\d+\s*marks?\))", nt, re.I):
                            if nr.y0 > y_lo + 30:
                                y_hi = min(y_hi, nr.y0 - 2.0)
                                break
                    for d in pg.get_drawings():
                        dr = fitz.Rect(d["rect"])
                        if dr.y0 > y_lo + 30 and dr.y0 < y_hi and dr.width > 340 and dr.height < 2.0:
                            y_hi = min(y_hi, dr.y0 - 4.0)
                    out_p = os.path.join(WS_DIR, mk, "figures", f"vec_{qid}.png")
                    res = ff.pixel_crop_between(pg, y_lo, y_hi, x_lo=40.0, x_hi=pg.rect.width - 30.0, out_path=out_p)
                    if res:
                        ff._replace_or_inject_img(it, f"/workspaces/1B_TR/{mk}/figures/vec_{qid}.png", res["width"])
                        it["_meta"]["page"] = pno
                        hit = True
                        break
            if hit:
                break

    # 3. Recover 20 Option-placeholder MCQs
    mcq_gal = recover_mcq_option_figures(items, pdfs)
    if mcq_gal:
        rv.make_verify_gallery(mcq_gal, os.path.join(WS_DIR, "tools", "polish_mcq_options.png"))

    for d in pdfs.values():
        if d:
            d.close()

    # 4. Save full_book_items.json & full_book_mcp_import.json
    with open(FULL_PATH, "w", encoding="utf-8") as f:
        json.dump(full, f, ensure_ascii=False, indent=2)
    subq_total = sum(len(x["exercise"]["item_list"]) for x in items)
    mcp = {
        "schema_target": "weixue-question-bank-线上 / question_import_submit",
        "subject": full.get("subject", {"id": 9, "name": "必修数学"}),
        "chapter_version": full.get("chapter_version"),
        "chapter_tree": full.get("chapter_tree"),
        "summary": {"total_items": len(items), "total_sub_questions": subq_total},
        "list": [
            {
                "type": x["type"],
                "content": x["content"],
                "exercise": {**x["exercise"], "item_list": [{k: v for k, v in sq.items() if k != "relationTags"} for sq in x["exercise"]["item_list"]]},
            }
            for x in items
        ],
    }
    with open(MCP_PATH, "w", encoding="utf-8") as f:
        json.dump(mcp, f, ensure_ascii=False, indent=2)

    # Update manifest figure count
    fig_urls = set()
    for it in items:
        ad.collect_images(it.get("content", []), tmp := [])
        ad.collect_images(it["exercise"]["item_list"], tmp)
        fig_urls.update(tmp)
    mf_p = os.path.join(ROOT, "workspaces", "manifest.json")
    mf = json.load(open(mf_p, encoding="utf-8"))
    for d in mf.get("documents", []):
        if d.get("id") == "1B_TR":
            d["questionCount"] = len(items)
            d["subquestionCount"] = subq_total
            d["figureCount"] = len(fig_urls)
    with open(mf_p, "w", encoding="utf-8") as f:
        json.dump(mf, f, ensure_ascii=False, indent=2)

    print(f"[POLISH DONE] items={len(items)} subq={subq_total} unique_figs={len(fig_urls)}", flush=True)


if __name__ == "__main__":
    main()
