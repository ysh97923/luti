# -*- coding: utf-8 -*-
"""
Second-pass vector figure recovery for 1B_TR_CN remaining VECTOR_DRAWING_CHECK
items (after polish_vec_revert.py removed false-positive crops).

Method (adapted from books/1B_TR/fix_all_remaining_figs.py):
  - Strict monotonic page window per section from reliable anchors.
  - Unique (page, y-slot) ownership so two questions never share one crop.
  - rv.crop_vector_diagram_from_band first; pixel-ink tight crop fallback
    (catches Form XObjects / fragmented Word shape groups).
Saves full_book_items.json, rebuilds full_book_mcp_import.json (wrapper),
syncs per-module items.json, deletes orphan vec files, writes a gallery.
"""
import collections
import json
import os
import re
import sys

import fitz
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import recover_vector_figures as rv

BOOK = "1B_TR_CN"
BOOK_NAME = "教图 创新数学【教师资源 中文版】 1B"
WS = os.path.join(ROOT, "workspaces", BOOK)
FULL_PATH = os.path.join(WS, "full_book_items.json")
MCP_PATH = os.path.join(WS, "full_book_mcp_import.json")


def pixel_crop_between(pg, y_lo, y_hi, x_lo=28.0, x_hi=None, out_path="", scale=3.0):
    pw, ph = pg.rect.width, pg.rect.height
    if x_hi is None:
        x_hi = pw - 28.0
    y_lo = max(52.0, y_lo)
    y_hi = min(ph - 46.0, y_hi)
    if y_hi - y_lo < 22 or x_hi - x_lo < 28:
        return None
    rect = fitz.Rect(x_lo, y_lo, x_hi, y_hi)
    pix = pg.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=rect, alpha=False)
    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    arr = np.asarray(im)
    mask = np.min(arr, axis=2) < 235
    ys, xs = np.where(mask)
    if len(xs) < 60:
        return None
    pad = 18
    cx0, cy0 = max(0, int(xs.min()) - pad), max(0, int(ys.min()) - pad)
    cx1, cy1 = min(im.width, int(xs.max()) + pad), min(im.height, int(ys.max()) + pad)
    if cx1 - cx0 < 70 or cy1 - cy0 < 50:
        return None
    cropped = im.crop((cx0, cy0, cx1, cy1))
    nw, nh = cropped.size
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    cropped.save(out_path, "PNG", optimize=True)
    w_disp = nw / 2.6
    h_disp = nh / 2.6
    if h_disp > 250.0:
        r_h = 250.0 / h_disp
        w_disp *= r_h
        h_disp = 250.0
    w_disp = max(84.0, min(440.0, w_disp))
    return {"file": os.path.basename(out_path), "width": f"{int(round(w_disp))}px", "size": [nw, nh]}


def smart_crop(pg, lines, band5, out_path):
    q_y0, q_y1, stem_max_y1, opt_y0, start_r = band5
    res = rv.crop_vector_diagram_from_band(pg, lines, band5, out_path)
    if res and res["size"][0] >= 120 and res["size"][1] >= 75:
        return res
    y_lo = max(q_y0, stem_max_y1 + 2.0)
    y_hi = (opt_y0 - 2.0) if (opt_y0 and opt_y0 > y_lo + 25) else (q_y1 - 2.0)
    for r, txt in lines:
        if r.y0 <= stem_max_y1 + 4 or r.y0 > y_hi:
            continue
        if r.x0 < 150 and re.match(r"^(?:\([a-e]\)|[A-D]\.|Public Exam|\(\d+\s*分\)|_{5,}|答案[：:]|題解[：:])", txt):
            if r.y0 > y_lo + 24:
                y_hi = min(y_hi, r.y0 - 2.0)
                break
    if y_hi - y_lo >= 26:
        px = pixel_crop_between(pg, y_lo, y_hi, x_lo=45.0, out_path=out_path)
        if px:
            return px
    return res


def main():
    full = json.load(open(FULL_PATH, encoding="utf-8"))
    full["chapter_version"] = BOOK_NAME
    items = full["items"]

    pdfs, lines_cache = {}, {}

    def get_pdf(mk):
        if mk not in pdfs:
            pp = os.path.join(WS, mk, "merged_source.pdf")
            pdfs[mk] = fitz.open(pp) if os.path.exists(pp) else None
        return pdfs[mk]

    def get_lines(mk, pno):
        k = (mk, pno)
        if k not in lines_cache:
            d = get_pdf(mk)
            lines_cache[k] = rv._line_spans_by_y(d[pno - 1]) if d and 1 <= pno <= len(d) else []
        return lines_cache[k]

    def mod_of(it):
        pb = (it["_meta"].get("page_base") or "").strip("/").split("/")
        return pb[2] if len(pb) >= 4 else ""

    targets = {}
    for it in items:
        if "VECTOR_DRAWING_CHECK" in (it["_meta"].get("flags") or []) and not rv.has_image(it):
            targets[it["id"]] = it
    print(f"[TARGETS] {len(targets)} items")

    by_sec = collections.defaultdict(list)
    for it in items:
        by_sec[(it["_meta"]["chapter_name"], it["_meta"]["section_name"])].append(it)

    used_slots = collections.defaultdict(set)
    fixed, still = [], []
    gallery = []

    for sec_key, sec_items in by_sec.items():
        sec_items.sort(key=lambda x: int(x["_meta"]["qnum"]))
        if not any(it["id"] in targets for it in sec_items):
            continue
        anchors = []
        for idx, it in enumerate(sec_items):
            pno = int(it["_meta"].get("page") or 0)
            if pno > 0 and it["id"] not in targets:
                anchors.append((idx, pno))
        for idx, it in enumerate(sec_items):
            qid = it["id"]
            if qid not in targets:
                continue
            m = it["_meta"]
            mk = mod_of(it)
            doc = get_pdf(mk)
            if not doc:
                still.append(qid)
                continue
            qdoc = m.get("question_doc") or {}
            d_lo = int(qdoc.get("start_page") or 1)
            d_hi = int(qdoc.get("end_page") or len(doc))
            left_p = max((p for i, p in anchors if i < idx), default=d_lo)
            right_p = min((p for i, p in anchors if i > idx), default=d_hi)
            if left_p > right_p:
                left_p, right_p = right_p, left_p
            win_lo = max(d_lo, max(1, left_p - 1))
            win_hi = min(d_hi, min(len(doc), right_p + 1))
            raw_txt = rv.item_full_text(it)
            probes = rv._extract_stem_probe(it)
            fw = rv._tokenize_bilingual(raw_txt)[:28]
            tok = set(re.findall(r"\b(?:[A-Z]'+|[A-Z]{2,4}|[-]?\d+(?:\.\d+)?)\b", raw_txt))

            best = None
            for pno in range(win_lo, win_hi + 1):
                pg = doc[pno - 1]
                lines = get_lines(mk, pno)
                band = rv.find_question_band_on_page(pg, lines, str(m.get("qnum")), probes, it.get("type", ""), full_words=fw, tok_set=tok)
                if not band:
                    continue
                slot_y = int(round(band[4].y0 / 20.0))
                if (pno, slot_y) in used_slots[(mk, pno)]:
                    continue
                cmp = (round(band[5], 2), -abs(pno - int(m.get("page") or pno)))
                if best is None or cmp > best[0]:
                    best = (cmp, pno, band[:5], slot_y)

            out_p = os.path.join(WS, mk, "figures", f"vec_{qid}.png")
            res = None
            if best:
                _, npno, band5, slot_y = best
                pg = doc[npno - 1]
                lines = get_lines(mk, npno)
                res = smart_crop(pg, lines, band5, out_p)
                if res:
                    used_slots[(mk, npno)].add((npno, slot_y))
                    src = f"/workspaces/{BOOK}/{mk}/figures/{res['file']}"
                    rv.inject_figure_block(it, src, res["width"])
                    m["page"] = npno
                    m["flags"] = [f for f in (m.get("flags") or []) if f != "VECTOR_DRAWING_CHECK"]
                    anchors.append((idx, npno))
                    anchors.sort()
                    fixed.append(qid)
                    gallery.append((f"{qid} p.{npno}", out_p))
                    print(f"[FIXED] {qid} p.{npno} {res['size']}")
                    continue
            still.append(qid)
            print(f"[MISS] {qid} win={win_lo}-{win_hi}")

    for d in pdfs.values():
        if d:
            d.close()

    # Save full + rebuild MCP wrapper (same format as recover_vector_figures)
    with open(FULL_PATH, "w", encoding="utf-8") as f:
        json.dump(full, f, ensure_ascii=False, indent=2)
    mcp = {
        "schema_target": "weixue-question-bank-線上 / question_import_submit",
        "subject": {"id": 9, "name": "必修数学"},
        "chapter_version": BOOK_NAME,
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
    with open(MCP_PATH, "w", encoding="utf-8") as f:
        json.dump(mcp, f, ensure_ascii=False, indent=2)

    # Sync per-module items.json from full items (preserve wrappers)
    by_ch = collections.defaultdict(list)
    for it in items:
        by_ch[it["_meta"]["chapter_name"]].append(it)
    for ch_name, ch_items in by_ch.items():
        mk = mod_of(ch_items[0])
        p = os.path.join(WS, mk, "items.json")
        if os.path.exists(p):
            mod_data = json.load(open(p, encoding="utf-8"))
            mod_data["items"] = ch_items
            with open(p, "w", encoding="utf-8") as f:
                json.dump(mod_data, f, ensure_ascii=False, indent=2)

    # Delete orphan vec files (reverted, unreferenced)
    referenced = set()
    def collect(o):
        if isinstance(o, dict):
            if o.get("_type") == "image" and o.get("src"):
                referenced.add(os.path.basename(o["src"]))
            for v in o.values():
                collect(v)
        elif isinstance(o, list):
            for v in o:
                collect(v)
    collect(items)
    deleted = 0
    for mk in {mod_of(it) for it in items}:
        fig_dir = os.path.join(WS, mk, "figures")
        if not os.path.isdir(fig_dir):
            continue
        for fn in os.listdir(fig_dir):
            if fn.startswith("vec_") and fn not in referenced:
                os.remove(os.path.join(fig_dir, fn))
                deleted += 1
    print(f"[ORPHANS] deleted vec files={deleted}")

    if gallery:
        rv.make_verify_gallery(gallery[:80], os.path.join(WS, "tools", "fix_recrop_gallery.png"))
    with open(os.path.join(WS, "tools", "fix_still_missed.txt"), "w", encoding="utf-8") as f:
        for x in still:
            f.write(x + "\n")
    print(f"[SUMMARY] fixed={len(fixed)} still_missed={len(still)}")
    for x in still:
        print("  MISS", x)


if __name__ == "__main__":
    main()
