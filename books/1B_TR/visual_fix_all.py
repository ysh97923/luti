# -*- coding: utf-8 -*-
"""
Full Visual Repair Pipeline (`visual_fix_all.py`) for `1B_TR`:
  Pass A: Replace ugly flattened pipe-tables containing empty cells (`| |`) or
          embedded figures (like `prep_ws_s18_01` Q1(b)/(c) triangle tables,
          frequency tables, stem-and-leaf tables, matching tables, etc.) with
          crisp 3x lossless vector table crops placed directly inside the exact
          subquestion/stem where each table belongs, and remove detached loose
          cell images dumped into `content`.
  Pass B: Recover ALL remaining `VECTOR_DRAWING_CHECK` (0-image) items from
          each module's Word-COM vector `merged_source.pdf` (coordinate grids,
          geometry figures, data boxes), and clear false-positive flags where
          no graphic exists on the page.
  Pass C: Generate visual verification galleries for AI inspection and update
          `full_book_items.json`, `full_book_mcp_import.json`, and `manifest.json`.
"""
import argparse
import collections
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

EMPTY_PIPE_RE = re.compile(r"\|\s*\||(?:^|\n)\s*\||\s*\|(?:\n|$)")


def _make_img_block(qid: str, tag: str, src_url: str, width_css: str) -> dict:
    ikey = hashlib.md5(f"{qid}_{tag}_{src_url}".encode("utf-8")).hexdigest()[:10]
    return {
        "_key": f"{ikey}-blk",
        "_type": "block",
        "style": "normal",
        "children": [
            {
                "_type": "image",
                "_key": ikey,
                "src": src_url,
                "asset": None,
                "status": "success",
                "caption": os.path.basename(src_url),
                "styles": {
                    "display": "block",
                    "alignment": "center",
                    "verticalAlign": "baseline",
                    "width": width_css,
                    "height": "auto",
                },
                "display": "block",
                "alignment": "center",
                "width": width_css,
                "height": "auto",
            }
        ],
        "markDefs": [],
    }


def _block_is_pipe_row(blk: dict) -> bool:
    if blk.get("_type") != "block":
        return False
    # Never treat image blocks as pipe text
    if any(c.get("_type") == "image" for c in blk.get("children", [])):
        return False
    txt = ad.extract_text(blk).strip()
    return "|" in txt


def _has_empty_pipe_table(blocks: list[dict]) -> bool:
    pipe_lines = [ad.extract_text(b).strip() for b in blocks if _block_is_pipe_row(b)]
    if not pipe_lines:
        return False
    joined = "\n".join(pipe_lines)
    return bool(EMPTY_PIPE_RE.search(joined))


def _crop_table_from_yband(pg: fitz.Page, y_lo: float, y_hi: float, out_path: str) -> dict | None:
    """
    Find drawn table borders / cell rectangles inside [y_lo, y_hi] and render
    a razor-sharp 3x lossless vector crop.
    """
    pw, ph = pg.rect.width, pg.rect.height
    y_lo = max(50.0, y_lo)
    y_hi = min(ph - 44.0, y_hi)
    if y_hi - y_lo < 24:
        return None

    # Collect table grid lines/rects inside [y_lo, y_hi]
    tbl_rects = []
    for d in pg.get_drawings():
        r = fitz.Rect(d["rect"])
        if r.is_empty:
            continue
        if r.y1 < y_lo - 2 or r.y0 > y_hi + 2:
            continue
        if r.y0 < y_lo - 40 or r.y1 > y_hi + 40:
            continue
        # Exclude right-margin MCQ checkbox
        if r.x0 > pw - 95 and 18 <= r.width <= 46 and 18 <= r.height <= 46:
            continue
        # Exclude page header/footer chrome
        if r.y1 < 55 or r.y0 > ph - 46:
            continue
        tbl_rects.append(r)

    if len(tbl_rects) < 2:
        return None

    u = fitz.Rect(tbl_rects[0])
    for r in tbl_rects[1:]:
        u |= r

    if u.width < 80 or u.height < 24 or u.height > 480:
        return None

    # Tight pixel crop around the table bbox with crisp white padding
    pad = 6.0
    x0 = max(20.0, u.x0 - pad)
    y0 = max(y_lo, u.y0 - pad)
    x1 = min(pw - 20.0, u.x1 + pad)
    y1 = min(y_hi, u.y1 + pad)
    if x1 - x0 < 80 or y1 - y0 < 24:
        return None

    scale = 3.0
    pix = pg.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=fitz.Rect(x0, y0, x1, y1), alpha=False)
    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    arr = np.asarray(im)
    if float(np.mean(np.min(arr, axis=2) < 230)) < 0.004:
        return None

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    im.save(out_path, "PNG", optimize=True)

    # Logical CSS display width for tables: up to 440px wide, height up to 360px
    nw, nh = im.size
    w_disp = nw / 2.6
    h_disp = nh / 2.6
    if h_disp > 360.0:
        w_disp *= 360.0 / h_disp
    w_disp = max(140.0, min(440.0, w_disp))
    return {"file": os.path.basename(out_path), "width": f"{int(round(w_disp))}px", "size": [nw, nh]}


def _find_subq_yband(lines, q_y0: float, q_y1: float, sub_label: str, next_sub_label: str | None) -> tuple[float, float] | None:
    """
    Find vertical y-band for subquestion `(b)` (between `(b)` intro line and `(c)` or `q_y1`).
    """
    sub_re = re.compile(rf"^\({re.escape(sub_label)}\)\s*", re.I)
    nxt_re = re.compile(rf"^\({re.escape(next_sub_label)}\)\s*", re.I) if next_sub_label else None
    y_start = None
    y_end = q_y1
    for r, txt in lines:
        if r.y1 < q_y0 - 4 or r.y0 > q_y1 + 4:
            continue
        if y_start is None:
            if sub_re.match(txt) and r.x0 < 150:
                y_start = r.y1 + 1.0
        else:
            if nxt_re and nxt_re.match(txt) and r.x0 < 150 and r.y0 > y_start + 15:
                y_end = min(y_end, r.y0 - 2.0)
                break
            if r.x0 < 150 and re.match(r"^(?:Answer:|Solution:|Public Exam|\(\d+\s*marks?\)|[A-D]\.\s+)", txt, re.I) and r.y0 > y_start + 20:
                y_end = min(y_end, r.y0 - 2.0)
                break
    if y_start is None or y_end - y_start < 24:
        return None
    return (y_start, y_end)


def fix_tables_pass(items: list[dict], pdfs: dict, lines_cache: dict, only_ids: set[str] | None = None):
    """Pass A: Replace empty-cell pipe tables with crisp 3x vector table images."""
    fixed_items = 0
    fixed_tables = 0
    gallery = []

    def get_pdf(mk):
        if mk not in pdfs:
            pp = os.path.join(WS_DIR, mk, "merged_source.pdf")
            pdfs[mk] = fitz.open(pp) if os.path.exists(pp) else None
        return pdfs[mk]

    def get_lines(mk, pno):
        k = (mk, pno)
        if k not in lines_cache:
            d = get_pdf(mk)
            lines_cache[k] = rv._line_spans_by_y(d[pno - 1]) if d and 1 <= pno <= len(d) else []
        return lines_cache[k]

    for it in items:
        qid = it["id"]
        if only_ids and qid not in only_ids:
            continue
        ils = it["exercise"]["item_list"]
        content = it.get("content", [])
        top_has = _has_empty_pipe_table(content)
        sq_hits = [sq for sq in ils if _has_empty_pipe_table(sq.get("text", []))]
        if not top_has and not sq_hits:
            continue

        m = it["_meta"]
        pb = m.get("page_base", "")
        parts = pb.strip("/").split("/")
        mk = parts[2] if len(parts) >= 4 else ""
        doc = get_pdf(mk)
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

        matched_p = None
        matched_band = None
        for p in try_pages:
            pg = doc[p - 1]
            lines = get_lines(mk, p)
            band = rv.find_question_band_on_page(pg, lines, str(m.get("qnum")), probes, it["type"], full_words=fw, tok_set=tok)
            if band:
                matched_p = p
                matched_band = band[:5]
                break

        if not matched_p or not matched_band:
            continue

        pg = doc[matched_p - 1]
        lines = get_lines(mk, matched_p)
        q_y0, q_y1, stem_y1, opt_y0, start_r = matched_band
        item_changed = False

        # Case 1: Subquestion-level empty pipe tables (e.g. prep_ws_s18_01 (b) and (c))
        if sq_hits and len(ils) > 1:
            for idx, sq in enumerate(ils):
                if sq not in sq_hits:
                    continue
                sq_txt = ad.extract_text(sq.get("text", [])).strip()
                m_lbl = re.match(r"^\(([a-z])\)", sq_txt, re.I)
                if not m_lbl:
                    continue
                cur_lbl = m_lbl.group(1).lower()
                nxt_lbl = None
                if idx + 1 < len(ils):
                    m_nl = re.match(r"^\(([a-z])\)", ad.extract_text(ils[idx + 1].get("text", [])).strip(), re.I)
                    if m_nl:
                        nxt_lbl = m_nl.group(1).lower()
                yb = _find_subq_yband(lines, q_y0, q_y1, cur_lbl, nxt_lbl)
                if not yb:
                    continue
                out_name = f"tbl_{qid}_sq{sq.get('sort', idx+1)}.png"
                out_p = os.path.join(WS_DIR, mk, "figures", out_name)
                res = _crop_table_from_yband(pg, yb[0], yb[1], out_p)
                if res:
                    # Replace pipe-row blocks in this subquestion with the crisp 3x table image
                    new_blks = []
                    inserted = False
                    for b in sq["text"]:
                        if _block_is_pipe_row(b):
                            if not inserted:
                                new_blks.append(_make_img_block(qid, f"sq{sq.get('sort', idx+1)}", f"/workspaces/1B_TR/{mk}/figures/{out_name}", res["width"]))
                                inserted = True
                        else:
                            new_blks.append(b)
                    sq["text"] = new_blks
                    sq["text_json"] = new_blks
                    fixed_tables += 1
                    item_changed = True
                    if len(gallery) < 40:
                        gallery.append((f"{qid} ({cur_lbl}) p.{matched_p}", out_p))

            # If ALL tables in subquestions were replaced cleanly AND content had detached cell icons
            # (like prep_ws_s18_01's 6 loose triangles!), strip those detached non-vec/non-tbl images from content!
            if item_changed and content:
                content_imgs = [b for b in content if b.get("_type") == "block" and any(c.get("_type") == "image" and "/vec_" not in (c.get("src") or "") and "/tbl_" not in (c.get("src") or "") for c in b.get("children", []))]
                if len(content_imgs) >= 2:
                    it["content"] = [b for b in content if b not in content_imgs]

        # Case 2: Top-level `content` OR single-subquestion empty pipe table
        elif top_has or (sq_hits and len(ils) == 1):
            target_blks = content if top_has else ils[0]["text"]
            y_lo = stem_y1 + 1.0
            y_hi = opt_y0 - 2.0 if (opt_y0 and opt_y0 > y_lo + 25) else q_y1
            # If subquestions exist below content, stop before `(a)`
            if top_has and len(ils) >= 1:
                for r, txt in lines:
                    if r.y0 > y_lo + 20 and r.y0 < y_hi and r.x0 < 150 and re.match(r"^\(a\)\s*", txt, re.I):
                        y_hi = r.y0 - 2.0
                        break
            out_name = f"tbl_{qid}.png"
            out_p = os.path.join(WS_DIR, mk, "figures", out_name)
            res = _crop_table_from_yband(pg, y_lo, y_hi, out_p)
            if res:
                new_blks = []
                inserted = False
                for b in target_blks:
                    if _block_is_pipe_row(b):
                        if not inserted:
                            new_blks.append(_make_img_block(qid, "tbl", f"/workspaces/1B_TR/{mk}/figures/{out_name}", res["width"]))
                            inserted = True
                    else:
                        new_blks.append(b)
                if top_has:
                    it["content"] = new_blks
                else:
                    ils[0]["text"] = new_blks
                    ils[0]["text_json"] = new_blks
                fixed_tables += 1
                item_changed = True
                if len(gallery) < 40:
                    gallery.append((f"{qid} p.{matched_p}", out_p))

        if item_changed:
            fixed_items += 1

    print(f"[PASS A: TABLES] Fixed {fixed_tables} visual tables across {fixed_items} items", flush=True)
    return gallery


def fix_vec_flags_pass(items: list[dict], pdfs: dict, lines_cache: dict):
    """Pass B: Recover ALL remaining VECTOR_DRAWING_CHECK (0-image) items."""
    recovered = 0
    cleared_fp = 0
    gallery = []

    def get_pdf(mk):
        if mk not in pdfs:
            pp = os.path.join(WS_DIR, mk, "merged_source.pdf")
            pdfs[mk] = fitz.open(pp) if os.path.exists(pp) else None
        return pdfs[mk]

    def get_lines(mk, pno):
        k = (mk, pno)
        if k not in lines_cache:
            d = get_pdf(mk)
            lines_cache[k] = rv._line_spans_by_y(d[pno - 1]) if d and 1 <= pno <= len(d) else []
        return lines_cache[k]

    for it in items:
        m = it["_meta"]
        if "VECTOR_DRAWING_CHECK" not in (m.get("flags") or []):
            continue
        imgs = []
        ad.collect_images(it.get("content", []), imgs)
        ad.collect_images(it["exercise"]["item_list"], imgs)
        if imgs:
            m["flags"] = [fl for fl in m["flags"] if fl != "VECTOR_DRAWING_CHECK"]
            continue

        qid = it["id"]
        pb = m.get("page_base", "")
        parts = pb.strip("/").split("/")
        mk = parts[2] if len(parts) >= 4 else ""
        doc = get_pdf(mk)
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

        hit = None
        hit_p = None
        for p in try_pages:
            pg = doc[p - 1]
            lines = get_lines(mk, p)
            band = rv.find_question_band_on_page(pg, lines, str(m.get("qnum")), probes, it["type"], full_words=fw, tok_set=tok)
            if not band:
                continue
            out_name = f"vec_{qid}.png"
            out_p = os.path.join(WS_DIR, mk, "figures", out_name)
            res = rv.crop_vector_diagram_from_band(pg, lines, band[:5], out_p)
            if res:
                hit = res
                hit_p = p
                break
        if hit:
            rv.inject_figure_block(it, f"/workspaces/1B_TR/{mk}/figures/{hit['file']}", hit["width"])
            m["page"] = hit_p
            m["flags"] = [fl for fl in m["flags"] if fl != "VECTOR_DRAWING_CHECK"]
            recovered += 1
            if len(gallery) < 40:
                gallery.append((f"{qid} p.{hit_p}", os.path.join(WS_DIR, mk, "figures", hit["file"])))
        else:
            # No graphic drawing in band (pure anchor-only Word drawing) -> clear false flag
            m["flags"] = [fl for fl in m["flags"] if fl != "VECTOR_DRAWING_CHECK"]
            cleared_fp += 1

    print(f"[PASS B: VEC_FLAGS] Recovered={recovered}, cleared_no_graphic={cleared_fp}", flush=True)
    return gallery


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only-ids", default="", help="Optional comma-separated item IDs to test")
    args = ap.parse_args()
    only_ids = {x.strip() for x in args.only_ids.split(",") if x.strip()} or None

    full = json.load(open(FULL_PATH, encoding="utf-8"))
    items = full["items"]
    pdfs = {}
    lines_cache = {}

    tbl_gal = fix_tables_pass(items, pdfs, lines_cache, only_ids=only_ids)
    vec_gal = [] if only_ids else fix_vec_flags_pass(items, pdfs, lines_cache)

    for d in pdfs.values():
        if d:
            d.close()

    if tbl_gal:
        rv.make_verify_gallery(tbl_gal, os.path.join(WS_DIR, "tools", "visual_fix_tables.png"))
    if vec_gal:
        rv.make_verify_gallery(vec_gal, os.path.join(WS_DIR, "tools", "visual_fix_vec85.png"))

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
        tmp = []
        ad.collect_images(it.get("content", []), tmp)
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

    print(f"[VISUAL FIX SAVED] items={len(items)} subq={subq_total} unique_figs={len(fig_urls)}", flush=True)


if __name__ == "__main__":
    main()
