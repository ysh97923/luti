# -*- coding: utf-8 -*-
"""Manual tight crops for true-figure cue_no_fig items, bboxes read visually
from 0-1000 grid pages (workspaces/3A_TR/tools/grid_*), 2026-12-24.
Replaces erroneous second-pass 'above' grabs removed by remove_bad_vec2.py.
Crops render from each module's 3x pages; logical width = px/2.6 clamped
84-440 (h<=250), same convention as recover_vector_figures.
Also corrects _meta.page for qb_14_68/70/84 (heuristic locate was off).
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
from PIL import Image
import recover_vector_figures as R

ROOT = R.ROOT
WS = os.path.join(ROOT, "workspaces", "3A_TR")
BOOK = "3A_TR"

# (mod, page_png, bbox, out_fn, item_id, correct_page_or_None)
CROPS = [
    ("qb", "p460.png", [295, 530, 700, 660], "man_qb_14_66.png", "qb_qb_14_66", 460),
    ("qb", "p461.png", [315, 725, 665, 825], "man_qb_14_68.png", "qb_qb_14_68", 461),
    ("qb", "p463.png", [315, 120, 680, 245], "man_qb_14_70.png", "qb_qb_14_70", 463),
    ("qb", "p472.png", [380, 120, 590, 295], "man_qb_14_84.png", "qb_qb_14_84", 472),
    ("qb", "p839.png", [358, 318, 618, 432], "man_qb_26_41.png", "qb_qb_26_41", 839),
    ("lesson_ws", "p124.png", [610, 455, 770, 565], "man_lesson_09_01.png", "lesson_ws_lesson_ws_09_01", 124),
    ("lesson_ws", "p131.png", [630, 710, 875, 830], "man_lesson_09_03.png", "lesson_ws_lesson_ws_09_03", 131),
    ("lesson_ws", "p207.png", [280, 520, 670, 610], "man_lesson_12_01.png", "lesson_ws_lesson_ws_12_01", 207),
    ("lesson_ws", "p522.png", [610, 455, 775, 565], "man_lesson_31_01.png", "lesson_ws_lesson_ws_31_01", 522),
    ("lesson_ws", "p529.png", [635, 710, 880, 830], "man_lesson_31_03.png", "lesson_ws_lesson_ws_31_03", 529),
    ("lesson_ws", "p602.png", [320, 530, 645, 630], "man_lesson_34_01.png", "lesson_ws_lesson_ws_34_01", 602),
    ("further_practice", "p124.png", [680, 280, 890, 380], "man_fp_09_02.png", "further_practice_further_practice_09_02", 124),
    ("dse_ws", "p027.png", [155, 200, 860, 390], "man_dse_03_04.png", "dse_ws_dse_ws_03_04", 27),
    ("dse_ws", "p044.png", [200, 130, 785, 630], "man_dse_03_25.png", "dse_ws_dse_ws_03_25", 44),
    ("essential_skills", "p080.png", [180, 322, 500, 515], "man_es_19_02.png", "essential_skills_essential_skills_19_02", 80),
    ("essential_skills", "p342.png", [675, 110, 880, 210], "man_es_82_01.png", "essential_skills_essential_skills_82_01", 342),
    ("essential_skills", "p342.png", [675, 260, 880, 365], "man_es_82_02.png", "essential_skills_essential_skills_82_02", 342),
    ("essential_skills", "p342.png", [675, 435, 835, 525], "man_es_82_03.png", "essential_skills_essential_skills_82_03", 342),
    ("essential_skills", "p343.png", [675, 515, 825, 590], "man_es_83_01.png", "essential_skills_essential_skills_83_01", 343),
    ("essential_skills", "p346.png", [690, 110, 850, 190], "man_es_84_01.png", "essential_skills_essential_skills_84_01", 346),
    ("essential_skills", "p347.png", [680, 590, 860, 680], "man_es_85_01.png", "essential_skills_essential_skills_85_01", 347),
    ("essential_skills", "p450.png", [315, 130, 625, 265], "man_es_111_01.png", "essential_skills_essential_skills_111_01", 450),
    ("essential_skills", "p735.png", [620, 220, 850, 300], "man_es_184_02.png", "essential_skills_essential_skills_184_02", 735),
    ("tsa_ws", "p055.png", [300, 700, 665, 810], "man_tsa_04_02.png", "tsa_ws_tsa_ws_04_02", 55),
    ("bridging_senior", "p089.png", [635, 585, 855, 715], "man_senior_08_01.png", "bridging_senior_bridging_senior_08_01", 89),
    ("essential_skills", "p682.png", [295, 135, 670, 335], "man_es_169_02.png", "essential_skills_essential_skills_169_02", 682),
    ("qb", "p658.png", [340, 160, 605, 275], "man_qb_19_07.png", "qb_qb_19_07", 658),
]


def main():
    full = json.load(open(os.path.join(WS, "full_book_items.json"), encoding="utf-8"))
    by_id = {it["id"]: it for it in full["items"]}
    gallery = []
    for mod, page_png, bbox, out_fn, iid, cpage in CROPS:
        src = os.path.join(WS, mod, "pages_3x", page_png)
        im = Image.open(src).convert("RGB")
        W, H = im.size
        x1, y1, x2, y2 = bbox
        crop = im.crop((int(x1 / 1000 * W), int(y1 / 1000 * H), int(x2 / 1000 * W), int(y2 / 1000 * H)))
        fig_dir = os.path.join(WS, mod, "figures")
        os.makedirs(fig_dir, exist_ok=True)
        dst = os.path.join(fig_dir, out_fn)
        crop.save(dst)
        nw, nh = crop.size
        w_disp, h_disp = nw / 2.6, nh / 2.6
        if h_disp > 250.0:
            w_disp *= 250.0 / h_disp
        w_disp = max(84.0, min(440.0, w_disp))
        width_css = f"{int(round(w_disp))}px"
        it = by_id[iid]
        # idempotent: strip prior man_ injection for this item if any
        mark = out_fn
        def _strip(o):
            n = 0
            if isinstance(o, dict):
                if o.get("_type") == "block" and isinstance(o.get("children"), list):
                    b = len(o["children"])
                    o["children"] = [c for c in o["children"] if not (isinstance(c, dict) and c.get("_type") == "image" and mark in (c.get("src") or ""))]
                    return b - len(o["children"])
                for v in o.values():
                    n += _strip(v)
            elif isinstance(o, list):
                for v in o:
                    n += _strip(v)
            return n
        _strip(it)
        R.inject_figure_block(it, f"/workspaces/{BOOK}/{mod}/figures/{out_fn}", width_css)
        if cpage:
            it["_meta"]["page"] = cpage
        if "flags" in it["_meta"]:
            it["_meta"]["flags"] = [f for f in it["_meta"]["flags"] if f != "VECTOR_DRAWING_CHECK"]
        gallery.append((f"{iid} p{cpage}", dst))
        print(f"{iid}: {page_png} {bbox} -> {out_fn} {crop.size} w={width_css}")

    with open(os.path.join(WS, "full_book_items.json"), "w", encoding="utf-8") as f:
        json.dump(full, f, ensure_ascii=False, indent=2)
    items = full["items"]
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
    with open(os.path.join(WS, "full_book_mcp_import.json"), "w", encoding="utf-8") as f:
        json.dump(mcp, f, ensure_ascii=False, indent=2)
    R.make_verify_gallery(gallery, os.path.join(WS, "tools", "manual_gallery.png"))
    print("saved full_book + regenerated mcp + manual_gallery.png")


if __name__ == "__main__":
    main()
