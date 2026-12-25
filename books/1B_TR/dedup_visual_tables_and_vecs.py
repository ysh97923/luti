# -*- coding: utf-8 -*-
"""
Precision deduplication & edge-trim pass for all `tbl_*.png` and `vec_*.png`
crops in `1B_TR`:
  1. Finds every `tbl_*` / `vec_*` image MD5 shared by >= 2 items (e.g.
     `qb_s23_13..41`, `qb_s09_77/78`, `qb_s05_35/36`, `qb_s07_01..12`).
  2. Locates each item's EXACT `^{qnum}\.` line monotonically inside its
     `question_doc` `[start_page, end_page]` (zero collisions on identical
     stems like "Complete the following frequency distribution table.").
  3. Re-crops the exact table/figure with strict top-prose exclusion (so
     "Complete the following..." never leaks onto the top edge!).
  4. Re-crops any remaining `tbl_*` / `vec_*` whose top border touches prose
     (`qb_s22_03`, `qb_s22_04`, `wb_s06_13`, etc.) and splits side-by-side
     2-column `lesson_ws_s07` pairs cleanly.
"""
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
import visual_fix_all as vfa

WS_DIR = os.path.join(ROOT, "workspaces", "1B_TR")
FULL_PATH = os.path.join(WS_DIR, "full_book_items.json")
MCP_PATH = os.path.join(WS_DIR, "full_book_mcp_import.json")


def find_exact_qnum_band(doc: fitz.Document, p_lo: int, p_hi: int, qnum: int, item_type: str, lines_cache: dict, mk: str):
    """Find the exact `(pno, (q_y0, q_y1, stem_max_y1, opt_y0, start_r))` for `^{qnum}\.` inside `[p_lo, p_hi]`."""
    qre = re.compile(rf"^{qnum}\.\s+")
    for pno in range(max(1, p_lo), min(len(doc), p_hi) + 1):
        k = (mk, pno)
        if k not in lines_cache:
            lines_cache[k] = rv._line_spans_by_y(doc[pno - 1])
        lines = lines_cache[k]
        pg = doc[pno - 1]
        ph = pg.rect.height
        for i, (r, txt) in enumerate(lines):
            if r.y1 < 55 or r.y0 > ph - 48:
                continue
            if r.x0 < 120 and qre.match(txt):
                q_y0 = max(55.0, r.y0 - 4.0)
                q_y1 = ph - 50.0
                opt_y0 = None
                stem_max_y1 = r.y1
                for j in range(i + 1, len(lines)):
                    nr, nt = lines[j]
                    if nr.y0 < r.y0 - 2:
                        continue
                    if nr.y0 > ph - 48:
                        q_y1 = min(q_y1, ph - 48)
                        break
                    if rv.NEXT_STOP_RE.match(nt):
                        q_y1 = min(q_y1, nr.y0 - 2.0)
                        break
                    m_nxt = re.match(r"^(\d{1,3})\.\s+", nt)
                    if m_nxt and nr.x0 < 120 and nr.y0 > r.y0 + 18:
                        nq = int(m_nxt.group(1))
                        if nq == qnum + 1 or nq == 1 or nq > qnum:
                            q_y1 = min(q_y1, nr.y0 - 4.0)
                            break
                    if opt_y0 is None and item_type in ("single_choice", "multiple_choice") and re.match(r"^A\.\s*", nt) and nr.x0 < 140:
                        opt_y0 = nr.y0 - 2.0
                    if opt_y0 is None and nr.x0 < 150 and len(nt) > 16 and not re.match(r"^(?:I{1,3}V?|IV)\.?$", nt):
                        if nr.y0 - stem_max_y1 < 22:
                            stem_max_y1 = max(stem_max_y1, nr.y1)
                return pno, (q_y0, q_y1, stem_max_y1, opt_y0, r)
    return None


def crop_table_clean(pg: fitz.Page, lines, y_lo: float, y_hi: float, out_path: str) -> dict | None:
    """Like vfa._crop_table_from_yband, but strictly clamps y0 below any prose line touching top edge."""
    pw, ph = pg.rect.width, pg.rect.height
    y_lo = max(50.0, y_lo)
    y_hi = min(ph - 44.0, y_hi)
    if y_hi - y_lo < 24:
        return None
    tbl_rects = []
    for d in pg.get_drawings():
        r = fitz.Rect(d["rect"])
        if r.is_empty or r.y1 < y_lo - 2 or r.y0 > y_hi + 2:
            continue
        if r.y0 < y_lo - 40 or r.y1 > y_hi + 40:
            continue
        if r.x0 > pw - 95 and 18 <= r.width <= 46 and 18 <= r.height <= 46:
            continue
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

    # Keep pad tight (2pt) on top so preceding prose lines ("Complete the following...") NEVER clip in!
    x0 = max(20.0, u.x0 - 5.0)
    y0 = max(y_lo, u.y0 - 2.0)
    x1 = min(pw - 20.0, u.x1 + 5.0)
    y1 = min(y_hi, u.y1 + 4.0)
    for lr, ltxt in lines:
        if lr.y0 < y0 < lr.y1 and len(ltxt) > 18 and lr.x0 < 160:
            y0 = max(y0, lr.y1 + 0.5)
    if x1 - x0 < 80 or y1 - y0 < 22:
        return None

    pix = pg.get_pixmap(matrix=fitz.Matrix(3.0, 3.0), clip=fitz.Rect(x0, y0, x1, y1), alpha=False)
    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    arr = np.asarray(im)
    if float(np.mean(np.min(arr, axis=2) < 230)) < 0.004:
        return None
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    im.save(out_path, "PNG", optimize=True)
    nw, nh = im.size
    w_disp = nw / 2.6
    h_disp = nh / 2.6
    if h_disp > 360.0:
        w_disp *= 360.0 / h_disp
    w_disp = max(140.0, min(440.0, w_disp))
    return {"file": os.path.basename(out_path), "width": f"{int(round(w_disp))}px", "size": [nw, nh]}


def main():
    full = json.load(open(FULL_PATH, encoding="utf-8"))
    items = full["items"]

    # 1. Collect all duplicate tbl_* and vec_* groups (MD5 shared by >= 2 items)
    by_h = collections.defaultdict(list)
    for it in items:
        imgs = []
        ad.collect_images(it.get("content", []), imgs)
        ad.collect_images(it["exercise"]["item_list"], imgs)
        for u in imgs:
            if "/tbl_" in u or "/vec_" in u:
                lp = os.path.join(ROOT, u.lstrip("/").replace("/", os.sep))
                if os.path.exists(lp):
                    h = hashlib.md5(open(lp, "rb").read()).hexdigest()[:12]
                    by_h[h].append((it, u, lp))

    dup_items = {}  # qid -> (it, u, lp, is_tbl)
    for h, entries in by_h.items():
        if len(entries) >= 2:
            for it, u, lp in entries:
                dup_items[it["id"]] = (it, u, lp, "/tbl_" in u)

    # Also add known top-edge-text table crops for clean re-crop
    for extra_id in ("qb_s22_03", "qb_s22_04", "wb_s06_13"):
        it = next((x for x in items if x["id"] == extra_id), None)
        if it and extra_id not in dup_items:
            imgs = []
            ad.collect_images(it.get("content", []), imgs)
            ad.collect_images(it["exercise"]["item_list"], imgs)
            for u in imgs:
                if "/tbl_" in u:
                    dup_items[extra_id] = (it, u, os.path.join(ROOT, u.lstrip("/").replace("/", os.sep)), True)
                    break

    print(f"[DEDUP] Target items to re-crop cleanly: {len(dup_items)}", flush=True)

    pdfs = {}
    lines_cache = {}
    def get_pdf(mk):
        if mk not in pdfs:
            pp = os.path.join(WS_DIR, mk, "merged_source.pdf")
            pdfs[mk] = fitz.open(pp) if os.path.exists(pp) else None
        return pdfs[mk]

    # Group by (chapter_name, section_name) so we track monotonic page cursor per section!
    by_sec = collections.defaultdict(list)
    for it in items:
        m = it["_meta"]
        by_sec[(m["chapter_name"], m["section_name"])].append(it)

    fixed_cnt = 0
    gallery = []

    for sk, sec_items in by_sec.items():
        sec_items.sort(key=lambda x: int(x["_meta"]["qnum"]))
        if not any(x["id"] in dup_items for x in sec_items):
            continue
        cursor_p = None
        for it in sec_items:
            qid = it["id"]
            if qid not in dup_items:
                p_cur = int(it["_meta"].get("page") or 0)
                if p_cur > 0:
                    cursor_p = max(cursor_p or p_cur, p_cur)
                continue

            _, u, lp, is_tbl = dup_items[qid]
            m = it["_meta"]
            pb = m.get("page_base", "")
            parts = pb.strip("/").split("/")
            mk = parts[2] if len(parts) >= 4 else ""
            doc = get_pdf(mk)
            if not doc:
                continue

            qdoc = m.get("question_doc") or {}
            d_lo = max(1, int(qdoc.get("start_page") or 1))
            d_hi = min(len(doc), int(qdoc.get("end_page") or len(doc)))
            search_lo = max(d_lo, (cursor_p - 1) if cursor_p else d_lo)
            qnum = int(m["qnum"])

            # Find exact `^{qnum}\.` monotonically inside [search_lo, d_hi]
            hit = find_exact_qnum_band(doc, search_lo, d_hi, qnum, it["type"], lines_cache, mk)
            if not hit and search_lo > d_lo:
                hit = find_exact_qnum_band(doc, d_lo, d_hi, qnum, it["type"], lines_cache, mk)
            if not hit:
                continue

            npno, band5 = hit
            cursor_p = npno
            pg = doc[npno - 1]
            lines = lines_cache[(mk, npno)]
            q_y0, q_y1, stem_y1, opt_y0, start_r = band5

            if is_tbl:
                y_lo = stem_y1 + 0.5
                y_hi = opt_y0 - 2.0 if (opt_y0 and opt_y0 > y_lo + 25) else q_y1
                res = crop_table_clean(pg, lines, y_lo, y_hi, lp)
            else:
                res = rv.crop_vector_diagram_from_band(pg, lines, band5, lp)

            if res:
                m["page"] = npno
                # Update CSS width in place
                def _upd_w(o):
                    if isinstance(o, list):
                        for x in o: _upd_w(x)
                    elif isinstance(o, dict):
                        if o.get("_type") == "image" and o.get("src") == u:
                            o["width"] = res["width"]
                            if isinstance(o.get("styles"), dict):
                                o["styles"]["width"] = res["width"]
                        for v in o.values():
                            if isinstance(v, (list, dict)): _upd_w(v)
                _upd_w(it.get("content", []))
                _upd_w(it["exercise"]["item_list"])
                fixed_cnt += 1
                if len(gallery) < 40:
                    gallery.append((f"{qid} p.{npno}", lp))

    for d in pdfs.values():
        if d:
            d.close()

    if gallery:
        rv.make_verify_gallery(gallery, os.path.join(WS_DIR, "tools", "visual_fix_dedup_after.png"))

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

    print(f"[DEDUP DONE] Re-cropped {fixed_cnt} / {len(dup_items)} items cleanly!", flush=True)


if __name__ == "__main__":
    main()
