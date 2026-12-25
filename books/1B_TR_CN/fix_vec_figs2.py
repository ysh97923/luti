# -*- coding: utf-8 -*-
"""
Second-pass recovery for remaining VECTOR_DRAWING_CHECK items in 1B_TR_CN:
locates the stem line by CJK token overlap (printed qnums reset per set in
TSA packs, so rv's qnum-based band finder misses), then pixel-ink tight-crops
the figure band below the stem. Also reverts + re-crops BADFIX items whose
first-pass crops were fragments/wrong-band (visually verified).
Rebuilds MCP wrapper, syncs module items.json, regenerates gallery.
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

BADFIX = {
    "qb_qb_10_04", "qb_qb_26_03", "qb_qb_26_04", "qb_qb_28_43",
    "lesson_ws_lesson_ws_27_07", "lesson_ws_lesson_ws_27_08", "lesson_ws_lesson_ws_29_01",
    "lesson_ws_lesson_ws_30_05", "further_practice_further_practice_05_15",
    "exam_exam_02_07", "tsa_ws_tsa_ws_05_04", "tsa_ws_tsa_ws_06_08",
    "section_quiz_section_quiz_19_02", "prep_ws_prep_ws_18_05",
    "tsa_pack_tsa_pack_02_07", "tsa_pack_tsa_pack_02_08", "tsa_pack_tsa_pack_02_09",
    "tsa_pack_tsa_pack_02_10", "tsa_pack_tsa_pack_02_11", "tsa_pack_tsa_pack_02_12",
    "tsa_pack_tsa_pack_02_15", "tsa_pack_tsa_pack_02_16", "tsa_pack_tsa_pack_02_18",
    "tsa_pack_tsa_pack_02_38", "tsa_pack_tsa_pack_02_39", "tsa_pack_tsa_pack_02_40",
    "tsa_pack_tsa_pack_02_60",
    "tsa_pack_tsa_pack_05_20", "tsa_pack_tsa_pack_05_23", "tsa_pack_tsa_pack_05_24",
    "tsa_pack_tsa_pack_05_26", "tsa_pack_tsa_pack_05_31", "tsa_pack_tsa_pack_05_33",
    "tsa_pack_tsa_pack_05_40", "tsa_pack_tsa_pack_05_41", "tsa_pack_tsa_pack_05_44",
}


def pixel_crop(pg, y_lo, y_hi, x_lo, x_hi, out_path, scale=3.0):
    pw, ph = pg.rect.width, pg.rect.height
    y_lo = max(52.0, y_lo)
    y_hi = min(ph - 46.0, y_hi)
    if y_hi - y_lo < 24 or x_hi - x_lo < 40:
        return None
    pix = pg.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=fitz.Rect(x_lo, y_lo, x_hi, y_hi), alpha=False)
    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    arr = np.asarray(im)
    mask = np.min(arr, axis=2) < 235
    ys, xs = np.where(mask)
    if len(xs) < 80:
        return None
    pad = 16
    cx0, cy0 = max(0, int(xs.min()) - pad), max(0, int(ys.min()) - pad)
    cx1, cy1 = min(im.width, int(xs.max()) + pad), min(im.height, int(ys.max()) + pad)
    if cx1 - cx0 < 70 or cy1 - cy0 < 44:
        return None
    cropped = im.crop((cx0, cy0, cx1, cy1))
    nw, nh = cropped.size
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    cropped.save(out_path, "PNG", optimize=True)
    w_disp, h_disp = nw / 2.6, nh / 2.6
    if h_disp > 250.0:
        w_disp *= 250.0 / h_disp
        h_disp = 250.0
    w_disp = max(84.0, min(440.0, w_disp))
    return {"file": os.path.basename(out_path), "width": f"{int(round(w_disp))}px", "size": [nw, nh]}


def plain_text(it):
    parts = []

    def w(o):
        if isinstance(o, dict):
            if isinstance(o.get("text"), str):
                parts.append(o["text"])
            for v in o.values():
                w(v)
        elif isinstance(o, list):
            for v in o:
                w(v)

    w(it.get("content", []))
    w(it.get("exercise", {}).get("item_list", []))
    return "".join(parts)


def cjk_grams(s):
    s = re.sub(r"\$[^$]*\$", " ", s)
    s = re.sub(r"[^一-鿿]", " ", s)
    grams = set()
    for tok in s.split():
        for i in range(len(tok) - 2):
            grams.add(tok[i:i + 3])
    return grams


def remove_vec(it, iid):
    needle = f"vec_{iid}"
    removed = 0

    def clean(blocks):
        nonlocal removed
        if not isinstance(blocks, list):
            return blocks
        out = []
        for b in blocks:
            if isinstance(b, dict) and isinstance(b.get("children"), list):
                keep = []
                for c in b["children"]:
                    if isinstance(c, dict) and c.get("_type") == "image" and needle in (c.get("src") or ""):
                        removed += 1
                    else:
                        keep.append(c)
                if keep:
                    out.append({**b, "children": keep})
            else:
                out.append(b)
        return out

    def walk(o):
        if isinstance(o, dict):
            for k, v in list(o.items()):
                if k in ("content", "text") and isinstance(v, list):
                    o[k] = clean(v)
                else:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(it)
    return removed


def main():
    full = json.load(open(FULL_PATH, encoding="utf-8"))
    full["chapter_version"] = BOOK_NAME
    items = full["items"]

    # Revert bad first-pass crops
    for it in items:
        if it["id"] in BADFIX:
            n = remove_vec(it, it["id"])
            fl = it["_meta"].setdefault("flags", [])
            if "VECTOR_DRAWING_CHECK" not in fl:
                fl.append("VECTOR_DRAWING_CHECK")
            print(f"[REVERT-BAD] {it['id']} removed={n}")

    targets = [it for it in items
               if "VECTOR_DRAWING_CHECK" in (it["_meta"].get("flags") or []) and not rv.has_image(it)]
    print(f"[TARGETS] {len(targets)}")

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

    # process in section+seq order with monotonic page cursor
    targets.sort(key=lambda it: (it["_meta"]["chapter_name"], it["_meta"]["section_name"], int(it["_meta"]["qnum"])))
    cursor = {}
    fixed, still, gallery = [], [], []

    for it in targets:
        m = it["_meta"]
        qid = it["id"]
        mk = mod_of(it)
        doc = get_pdf(mk)
        if not doc:
            still.append(qid)
            continue
        qdoc = m.get("question_doc") or {}
        lo = int(qdoc.get("start_page") or m.get("page") or 1)
        hi = int(qdoc.get("end_page") or lo)
        lo = max(lo, cursor.get((mk, m["section_name"]), lo))
        grams = cjk_grams(plain_text(it))
        if len(grams) < 3:
            still.append(qid)
            continue
        best = None  # (score, pno, line_idx, rect)
        for pno in range(lo, hi + 1):
            for li, (r, txt) in enumerate(get_lines(mk, pno)):
                if r.x0 > 220 or r.y0 < 55:
                    continue
                lg = cjk_grams(txt)
                score = len(grams & lg)
                if best is None or score > best[0]:
                    best = (score, pno, li, r)
        if not best or best[0] < 3:
            still.append(qid)
            print(f"[MISS-locate] {qid} best={best[0] if best else 0}")
            continue
        _, pno, li, srect = best
        pg = doc[pno - 1]
        lines = get_lines(mk, pno)
        y_lo = srect.y1 - 2.0
        y_hi = min(pg.rect.height - 50.0, srect.y0 + 360.0)
        for r, txt in lines[li + 1:]:
            if r.x0 < 170 and r.y0 > srect.y0 + 24 and (
                re.match(r"^\d{1,3}\.\s", txt) or re.match(r"^(答案|題解|詳解)\s*[：:]", txt)
            ):
                y_hi = min(y_hi, r.y0 - 3.0)
                break
        out_p = os.path.join(WS, mk, "figures", f"vec_{qid}.png")
        res = pixel_crop(pg, y_lo, y_hi, 40.0, pg.rect.width - 28.0, out_p)
        if not res:
            still.append(qid)
            print(f"[MISS-crop] {qid} p.{pno} band={y_lo:.0f}-{y_hi:.0f}")
            continue
        src = f"/workspaces/{BOOK}/{mk}/figures/{res['file']}"
        rv.inject_figure_block(it, src, res["width"])
        m["page"] = pno
        m["flags"] = [f for f in (m.get("flags") or []) if f != "VECTOR_DRAWING_CHECK"]
        cursor[(mk, m["section_name"])] = pno
        fixed.append(qid)
        gallery.append((f"{qid} p.{pno}", out_p))
        print(f"[FIXED2] {qid} p.{pno} score={best[0]} {res['size']}")

    for d in pdfs.values():
        if d:
            d.close()

    with open(FULL_PATH, "w", encoding="utf-8") as f:
        json.dump(full, f, ensure_ascii=False, indent=2)
    mcp = {
        "schema_target": "weixue-question-bank-線上 / question_import_submit",
        "subject": {"id": 9, "name": "必修数学"},
        "chapter_version": BOOK_NAME,
        "chapter_tree": full.get("chapter_tree"),
        "summary": {"total_items": len(items),
                    "total_sub_questions": sum(len(x["exercise"]["item_list"]) for x in items)},
        "list": [{"type": it["type"], "content": it["content"],
                  "exercise": {**it["exercise"],
                               "item_list": [{k: v for k, v in sq.items() if k != "relationTags"}
                                             for sq in it["exercise"]["item_list"]]}}
                 for it in items],
    }
    with open(MCP_PATH, "w", encoding="utf-8") as f:
        json.dump(mcp, f, ensure_ascii=False, indent=2)

    by_ch = collections.defaultdict(list)
    for it in items:
        by_ch[it["_meta"]["chapter_name"]].append(it)
    for ch_name, ch_items in by_ch.items():
        mk = mod_of(ch_items[0])
        p = os.path.join(WS, mk, "items.json")
        if os.path.exists(p):
            md = json.load(open(p, encoding="utf-8"))
            md["items"] = ch_items
            with open(p, "w", encoding="utf-8") as f:
                json.dump(md, f, ensure_ascii=False, indent=2)

    if gallery:
        rv.make_verify_gallery(gallery[:80], os.path.join(WS, "tools", "fix2_gallery.png"))
    with open(os.path.join(WS, "tools", "fix2_still_missed.txt"), "w", encoding="utf-8") as f:
        for x in still:
            f.write(x + "\n")
    print(f"[SUMMARY2] fixed={len(fixed)} still={len(still)}")
    for x in still:
        print("  MISS", x)


if __name__ == "__main__":
    main()
