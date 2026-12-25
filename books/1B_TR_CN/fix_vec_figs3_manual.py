# -*- coding: utf-8 -*-
"""
Manual bbox crops for remaining 1B_TR_CN VECTOR items (visually verified
against pages_3x page images; bbox = normalized 0-1000 estimates read by AI).

Also pure-reverts qb_qb_07_36 (text-only question, no figure in source).
Rebuilds MCP wrapper + syncs module items.json afterwards.
"""
import collections
import json
import os
import sys

import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import recover_vector_figures as rv

BOOK = "1B_TR_CN"
BOOK_NAME = "教图 创新数学【教师资源 中文版】 1B"
WS = os.path.join(ROOT, "workspaces", BOOK)
FULL_PATH = os.path.join(WS, "full_book_items.json")
MCP_PATH = os.path.join(WS, "full_book_mcp_import.json")

# (module, page_1based_in_merged, item_id, [x1,y1,x2,y2] normalized 0-1000)
MANUAL = [
    ("tsa_pack", 99, "tsa_pack_tsa_pack_05_19", [185, 495, 425, 585]),
    ("tsa_pack", 101, "tsa_pack_tsa_pack_05_25", [105, 330, 345, 480]),
    ("tsa_pack", 102, "tsa_pack_tsa_pack_05_29", [140, 720, 350, 870]),
    ("tsa_pack", 103, "tsa_pack_tsa_pack_05_30", [130, 105, 375, 260]),
    ("tsa_pack", 103, "tsa_pack_tsa_pack_05_31", [145, 355, 345, 450]),
    ("tsa_pack", 103, "tsa_pack_tsa_pack_05_32", [115, 545, 365, 680]),
    ("tsa_pack", 103, "tsa_pack_tsa_pack_05_33", [145, 775, 415, 875]),
    ("tsa_pack", 105, "tsa_pack_tsa_pack_05_38", [130, 540, 370, 780]),
    ("tsa_pack", 106, "tsa_pack_tsa_pack_05_39", [140, 105, 425, 275]),
    ("tsa_pack", 106, "tsa_pack_tsa_pack_05_40", [140, 375, 425, 465]),
    ("tsa_pack", 106, "tsa_pack_tsa_pack_05_41", [130, 620, 375, 725]),
    ("tsa_pack", 107, "tsa_pack_tsa_pack_05_42", [140, 105, 370, 275]),
    ("tsa_pack", 107, "tsa_pack_tsa_pack_05_44", [140, 610, 575, 775]),
    ("tsa_pack", 20, "tsa_pack_tsa_pack_02_16", [140, 105, 375, 275]),
    ("tsa_pack", 22, "tsa_pack_tsa_pack_02_22", [145, 110, 445, 270]),
    ("section_quiz", 109, "section_quiz_section_quiz_19_01", [185, 230, 335, 310]),
    ("section_quiz", 110, "section_quiz_section_quiz_19_02", [140, 110, 380, 190]),
    ("qb", 852, "qb_qb_25_93", [380, 480, 605, 625]),
    ("qb", 221, "qb_qb_07_100", [335, 295, 615, 425]),
    ("qb", 836, "qb_qb_25_14", [405, 705, 585, 780]),
    ("prep_ws", 58, "prep_ws_prep_ws_18_05", [270, 80, 450, 180]),
    ("lesson_ws", 621, "lesson_ws_lesson_ws_27_08", [125, 610, 445, 795]),
]
PURE_REVERT = {"qb_qb_07_36"}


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
    by_id = {it["id"]: it for it in items}

    pdfs = {}

    def get_pdf(mk):
        if mk not in pdfs:
            pdfs[mk] = fitz.open(os.path.join(WS, mk, "merged_source.pdf"))
        return pdfs[mk]

    gallery = []
    for mk, pno, iid, box in MANUAL:
        it = by_id[iid]
        n = remove_vec(it, iid)
        doc = get_pdf(mk)
        pg = doc[pno - 1]
        r = pg.rect
        clip = fitz.Rect(r.width * box[0] / 1000.0, r.height * box[1] / 1000.0,
                         r.width * box[2] / 1000.0, r.height * box[3] / 1000.0)
        out_path = os.path.join(WS, mk, "figures", f"vec_{iid}.png")
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        pix = pg.get_pixmap(matrix=fitz.Matrix(3, 3), clip=clip, alpha=False)
        pix.save(out_path)
        w_disp = max(84.0, min(440.0, pix.width / 2.6))
        h_disp = pix.height / 2.6
        if h_disp > 250:
            w_disp *= 250.0 / h_disp
        src = f"/workspaces/{BOOK}/{mk}/figures/vec_{iid}.png"
        rv.inject_figure_block(it, src, f"{int(round(w_disp))}px")
        it["_meta"]["page"] = pno
        it["_meta"]["flags"] = [f for f in (it["_meta"].get("flags") or []) if f != "VECTOR_DRAWING_CHECK"]
        gallery.append((f"{iid} p.{pno}", out_path))
        print(f"[MANUAL] {iid} p.{pno} removed_old={n} size={pix.width}x{pix.height}")

    for iid in PURE_REVERT:
        it = by_id[iid]
        n = remove_vec(it, iid)
        it["_meta"]["flags"] = [f for f in (it["_meta"].get("flags") or []) if f != "VECTOR_DRAWING_CHECK"]
        print(f"[PURE-REVERT] {iid} removed={n}")

    for d in pdfs.values():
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

    def mod_of(it):
        pb = (it["_meta"].get("page_base") or "").strip("/").split("/")
        return pb[2] if len(pb) >= 4 else ""

    by_ch = collections.defaultdict(list)
    for it in items:
        by_ch[it["_meta"]["chapter_name"]].append(it)
    for ch_items in by_ch.values():
        mk = mod_of(ch_items[0])
        p = os.path.join(WS, mk, "items.json")
        if os.path.exists(p):
            md = json.load(open(p, encoding="utf-8"))
            md["items"] = ch_items
            with open(p, "w", encoding="utf-8") as f:
                json.dump(md, f, ensure_ascii=False, indent=2)

    # delete orphan vec files unreferenced after replacements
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
    print(f"[ORPHANS] deleted={deleted}")

    if gallery:
        rv.make_verify_gallery(gallery, os.path.join(WS, "tools", "fix3_manual_gallery.png"))
    print("[DONE] manual crops applied")


if __name__ == "__main__":
    main()
