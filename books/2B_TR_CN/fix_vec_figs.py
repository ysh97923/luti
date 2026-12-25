# -*- coding: utf-8 -*-
"""
Post-recovery visual-QA fixes for 2B_TR_CN (from full vec gallery inspection):
  1. REMOVE wrong injections (section-header bands, QR blocks, wrong-question
     crops, text-only crops, fragments) -> delete image nodes + png files,
     restore VECTOR_DRAWING_CHECK flag.
  2. RECROP truncated diagrams: the original recovery band stopped at the
     score line `（2分）` / first writing line, cutting tall right-side figures.
     Re-cluster vector drawings between the question anchor and the NEXT
     question anchor (or 答案 line), ink-trim to the cluster bbox, rasterize 3x.
  3. Sync per-module items.json from full_book_items.json and regenerate
     full_book_mcp_import.json (same shape as recover_vector_figures.py).

Usage:
  python books/2B_TR_CN/fix_vec_figs.py            # remove + recrop + sync
  python books/2B_TR_CN/fix_vec_figs.py remove:<id>[,<id>...]   # remove only + sync
"""
import json
import os
import re
import sys

import fitz
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import recover_vector_figures as rv

BOOK = "2B_TR_CN"
WS_DIR = os.path.join(ROOT, "workspaces", BOOK)
FULL_PATH = os.path.join(WS_DIR, "full_book_items.json")
MCP_PATH = os.path.join(WS_DIR, "full_book_mcp_import.json")

REMOVE_IDS = [
    "wb_wb_03_30", "wb_wb_03_34", "wb_wb_03_41", "wb_wb_05_44", "wb_wb_03_48", "wb_wb_07_01",
    "prep_ws_prep_ws_10_07", "prep_ws_prep_ws_11_04",
    "mcq_practice_mcq_practice_01_04",
    "further_practice_further_practice_23_01",
    "dse_ws_dse_ws_01_02",
    "qb_qb_02_71", "qb_qb_28_55",
]

RECROP_IDS = [
    "wb_wb_06_18",
    "lesson_ws_lesson_ws_04_11", "lesson_ws_lesson_ws_11_01", "lesson_ws_lesson_ws_25_13",
    "lesson_ws_lesson_ws_31_13", "lesson_ws_lesson_ws_32_01",
    "further_practice_further_practice_03_04", "further_practice_further_practice_08_15",
    "further_practice_further_practice_08_21", "further_practice_further_practice_09_05",
    "further_practice_further_practice_18_19", "further_practice_further_practice_18_20",
    "further_practice_further_practice_18_21", "further_practice_further_practice_19_13",
    "further_practice_further_practice_19_24", "further_practice_further_practice_19_29",
    "further_practice_further_practice_19_34", "further_practice_further_practice_20_01",
    "further_practice_further_practice_20_02", "further_practice_further_practice_20_04",
    "further_practice_further_practice_20_06", "further_practice_further_practice_20_10",
    "further_practice_further_practice_20_12", "further_practice_further_practice_20_13",
    "further_practice_further_practice_20_18", "further_practice_further_practice_25_13",
    "further_practice_further_practice_25_16", "further_practice_further_practice_31_26",
    "further_practice_further_practice_34_04", "further_practice_further_practice_34_21",
    "further_practice_further_practice_34_23", "further_practice_further_practice_41_09",
    "further_practice_further_practice_41_25", "further_practice_further_practice_42_07",
    "further_practice_further_practice_42_08", "further_practice_further_practice_42_10",
    "further_practice_further_practice_42_20", "further_practice_further_practice_42_22",
    "further_practice_further_practice_42_23", "further_practice_further_practice_42_29",
    "further_practice_further_practice_43_12",
    "chapter_test_chapter_test_01_08", "chapter_test_chapter_test_02_08",
    "chapter_test_chapter_test_11_04", "chapter_test_chapter_test_12_03",
    "exam_exam_02_07", "exam_exam_02_08", "exam_exam_02_15",
    "dse_ws_dse_ws_03_09", "dse_ws_dse_ws_03_13",
    "dse_mock_dse_mock_02_36",
    "ks2_ws_ks2_ws_08_36",
    "qb_qb_02_66", "qb_qb_03_58", "qb_qb_04_22", "qb_qb_26_55",
    "qb_qb_27_65", "qb_qb_27_83", "qb_qb_27_84",
]


def mod_of(it):
    pb = (it.get("_meta") or {}).get("page_base") or ""
    parts = pb.strip("/").split("/")
    return parts[2] if len(parts) > 2 else ""


def remove_vec_images(obj, fname):
    """Recursively drop image nodes referencing vec_<fname> from every list
    in the structure; return count removed."""
    n = 0
    if isinstance(obj, dict):
        for k in list(obj.keys()):
            v = obj[k]
            if isinstance(v, list):
                new = []
                for el in v:
                    if isinstance(el, dict) and el.get("_type") == "image" and fname in (el.get("src") or ""):
                        n += 1
                        continue
                    n += remove_vec_images(el, fname)
                    new.append(el)
                obj[k] = new
            elif isinstance(v, dict):
                n += remove_vec_images(v, fname)
    elif isinstance(obj, list):
        # top-level list of blocks: recurse into each element (in place)
        for el in obj:
            n += remove_vec_images(el, fname)
    return n


def set_vec_width(it, fname, width_css):
    def walk(o):
        if isinstance(o, dict):
            if o.get("_type") == "image" and fname in (o.get("src") or ""):
                o["width"] = width_css
                if isinstance(o.get("styles"), dict):
                    o["styles"]["width"] = width_css
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(it.get("content", []))
    walk(it.get("exercise", {}).get("item_list", []))


def recrop_item(it, pdfs):
    m = it["_meta"]
    mk = mod_of(it)
    pno = int(m.get("page") or 1)
    doc = pdfs.get(mk)
    if not doc or not (1 <= pno <= len(doc)):
        return None, "no pdf/page"
    pg = doc[pno - 1]
    pw, ph = pg.rect.width, pg.rect.height
    lines = rv._line_spans_by_y(pg)
    probes = rv._extract_stem_probe(it)
    full_words = rv._tokenize_bilingual(rv.item_full_text(it))[:28]
    tok_set = set(re.findall(r"\b(?:[A-Z]'+|[A-Z]{2,4}|[-]?\d+(?:\.\d+)?)\b", rv.item_full_text(it)))
    band = rv.find_question_band_on_page(pg, lines, str(m.get("qnum")), probes, it.get("type", ""),
                                         full_words=full_words, tok_set=tok_set)
    if not band:
        return None, "anchor not found on hit page"
    q_y0, _old_y1, _stem_y1, _opt_y0, start_r = band[:5]
    y_lo = max(55.0, start_r.y0 - 4.0)
    # Expanded bottom: next question anchor or 答案 line (NOT the score line)
    y_hi = ph - 48.0
    for r, txt in lines:
        if r.y0 <= start_r.y0 + 18:
            continue
        if r.x0 < 140 and re.match(r"^\d{1,3}\.\s+", txt):
            y_hi = min(y_hi, r.y0 - 3.0)
            break
        if re.match(r"^答案\s*[：:]", txt) and r.y0 > y_lo + 60:
            y_hi = min(y_hi, r.y0 - 3.0)
            break
    rects = []
    for d in pg.get_drawings():
        r = fitz.Rect(d["rect"])
        if r.y1 <= y_lo or r.y0 >= y_hi or r.x1 <= 28 or r.x0 >= pw - 28:
            continue
        if rv._is_answer_checkbox_or_rule(r, pw, ph):
            continue
        if r.height < 2.2 and r.width > 80:      # writing ruled lines
            continue
        if r.width < 2.2 and r.height > 35 and (r.x0 < 55 or r.x1 > pw - 55):
            continue
        if r.width < 3 and r.height < 3:
            continue
        rects.append(r)
    if len(rects) < 2:
        return None, f"too few drawings ({len(rects)})"
    bbox = fitz.Rect(rects[0])
    for r in rects[1:]:
        bbox |= r
    # Absorb adjacent short labels (dimension texts) touching the cluster
    for _ in range(2):
        grown = fitz.Rect(bbox.x0 - 14, bbox.y0 - 18, bbox.x1 + 14, bbox.y1 + 18)
        merged = fitz.Rect(bbox)
        for r, txt in lines:
            if len(txt.strip()) > 24:
                continue
            if r.intersects(grown) and not rv._is_answer_checkbox_or_rule(r, pw, ph):
                merged |= fitz.Rect(r)
        if merged == bbox:
            break
        bbox = merged
    bbox.x0 = max(20.0, bbox.x0 - 8)
    bbox.y0 = max(55.0, bbox.y0 - 8)
    bbox.x1 = min(pw - 20.0, bbox.x1 + 8)
    bbox.y1 = min(ph - 48.0, bbox.y1 + 8)
    if bbox.width < 28 or bbox.height < 22:
        return None, "bbox too small"
    out_path = os.path.join(WS_DIR, mk, "figures", f"vec_{it['id']}.png")
    pix = pg.get_pixmap(matrix=fitz.Matrix(3, 3), clip=bbox, alpha=False)
    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    im.save(out_path, "PNG", optimize=True)
    nw, nh = im.size
    w_disp = nw / 2.6
    h_disp = nh / 2.6
    if h_disp > 250.0:
        w_disp *= 250.0 / h_disp
    w_disp = int(round(max(84.0, min(440.0, w_disp))))
    return {"file": os.path.basename(out_path), "width": f"{w_disp}px", "size": [nw, nh], "page": pno}, "ok"


def sync_all(full):
    items = full["items"]
    # per-module items.json
    by_mod = {}
    for it in items:
        by_mod.setdefault(mod_of(it), []).append(it)
    for mk, lst in by_mod.items():
        mp = os.path.join(WS_DIR, mk, "items.json")
        if os.path.exists(mp):
            base = json.load(open(mp, encoding="utf-8"))
            if isinstance(base, dict) and "items" in base:
                base["items"] = lst
                json.dump(base, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
                print(f"  synced {mk}/items.json ({len(lst)})")
    mcp = {
        "schema_target": "weixue-question-bank-线上 / question_import_submit",
        "subject": full.get("subject", {"id": 9, "name": "必修数学"}),
        "chapter_version": full.get("chapter_version") or full.get("book_name"),
        "chapter_tree": full.get("chapter_tree"),
        "summary": {
            "total_items": len(items),
            "total_sub_questions": sum(len(x["exercise"]["item_list"]) for x in items),
        },
        "list": [
            {
                "type": it["type"],
                "content": it["content"],
                "exercise": {
                    **it["exercise"],
                    "item_list": [{k: v for k, v in sq.items() if k != "relationTags"} for sq in it["exercise"]["item_list"]],
                },
            }
            for it in items
        ],
    }
    json.dump(mcp, open(MCP_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("  synced full_book_mcp_import.json")


def main():
    full = json.load(open(FULL_PATH, encoding="utf-8"))
    items = full["items"]
    by_id = {it["id"]: it for it in items}
    args = sys.argv[1:]
    remove_ids = list(REMOVE_IDS)
    do_recrop = True
    for a in args:
        if a.startswith("remove:"):
            remove_ids = a[len("remove:"):].split(",")
            do_recrop = False

    # 1) removals
    for qid in remove_ids:
        it = by_id.get(qid)
        if not it:
            print(f"[REMOVE-SKIP] {qid} not found")
            continue
        fname = f"vec_{qid}.png"
        n = remove_vec_images(it.get("content", []), fname)
        n += remove_vec_images(it.get("exercise", {}).get("item_list", []), fname)
        mk = mod_of(it)
        p = os.path.join(WS_DIR, mk, "figures", fname)
        if os.path.exists(p):
            os.remove(p)
        flags = it["_meta"].setdefault("flags", [])
        if "VECTOR_DRAWING_CHECK" not in flags:
            flags.append("VECTOR_DRAWING_CHECK")
        print(f"[REMOVED] {qid} nodes={n} file_deleted={not os.path.exists(p)}")

    # 2) recrops
    if do_recrop:
        pdfs = {}
        results = {}
        for qid in RECROP_IDS:
            it = by_id.get(qid)
            if not it:
                print(f"[RECROP-SKIP] {qid} not found")
                continue
            mk = mod_of(it)
            if mk not in pdfs:
                pp = os.path.join(WS_DIR, mk, "merged_source.pdf")
                pdfs[mk] = fitz.open(pp) if os.path.exists(pp) else None
            res, why = recrop_item(it, pdfs)
            if res:
                set_vec_width(it, f"vec_{qid}.png", res["width"])
                results[qid] = res
                print(f"[RECROP-OK] {qid} p.{res['page']} size={res['size']} w={res['width']}")
            else:
                print(f"[RECROP-FAIL] {qid}: {why}")
        for d in pdfs.values():
            if d:
                d.close()
        json.dump(results, open(os.path.join(WS_DIR, "tools", "recrop_results.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
        print(f"recrop ok={len(results)}/{len(RECROP_IDS)}")

    json.dump(full, open(FULL_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    sync_all(full)
    print("[DONE] saved full_book_items.json + synced per-module + mcp")


if __name__ == "__main__":
    main()
