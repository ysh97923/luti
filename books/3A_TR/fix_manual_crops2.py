# -*- coding: utf-8 -*-
"""Second batch of manual tight crops from full-book visual QA (2026-12-25).
Bboxes read from 0-1000 grid pages in workspaces/3A_TR/tools/grid_*.
Replaces: ES trig grey-bar wide crops (8), ES multi-pair grabs (3, correct pair
identified via Sol answers), FP frustum clips (2), QB nested-square wide crop,
WB clipped/broad vec crops (3), test cone fragment, exam NF-logo items (2),
Bridging S3_11 blank-grid/axes/chart items (5, blank bitmaps removed earlier).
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

# (mod, page_png, bbox, out_fn, item_id, old_filename_fragment_or_None, correct_page)
CROPS = [
    ("essential_skills", "p722.png", [660, 310, 810, 390], "man2_es_175_01.png", "essential_skills_essential_skills_175_01", "vec_essential_skills_essential_skills_175_01.png", 722),
    ("essential_skills", "p722.png", [650, 535, 830, 638], "man2_es_175_02.png", "essential_skills_essential_skills_175_02", "vec_essential_skills_essential_skills_175_02.png", 722),
    ("essential_skills", "p725.png", [675, 320, 838, 390], "man2_es_177_01.png", "essential_skills_essential_skills_177_01", "vec_essential_skills_essential_skills_177_01.png", 725),
    ("essential_skills", "p726.png", [660, 320, 842, 390], "man2_es_178_01.png", "essential_skills_essential_skills_178_01", "vec_essential_skills_essential_skills_178_01.png", 726),
    ("essential_skills", "p726.png", [660, 540, 830, 620], "man2_es_178_02.png", "essential_skills_essential_skills_178_02", "vec_essential_skills_essential_skills_178_02.png", 726),
    ("essential_skills", "p729.png", [675, 320, 830, 395], "man2_es_180_01.png", "essential_skills_essential_skills_180_01", "vec_essential_skills_essential_skills_180_01.png", 729),
    ("essential_skills", "p730.png", [725, 298, 825, 390], "man2_es_181_01.png", "essential_skills_essential_skills_181_01", "vec_essential_skills_essential_skills_181_01.png", 730),
    ("essential_skills", "p733.png", [675, 320, 830, 390], "man2_es_183_01.png", "essential_skills_essential_skills_183_01", "vec_essential_skills_essential_skills_183_01.png", 733),
    ("essential_skills", "p468.png", [585, 345, 880, 475], "man2_es_120_04.png", "essential_skills_essential_skills_120_04", "vec_essential_skills_essential_skills_120_04.png", 468),
    ("essential_skills", "p470.png", [580, 280, 880, 440], "man2_es_121_04.png", "essential_skills_essential_skills_121_04", "vec_essential_skills_essential_skills_121_04.png", 470),
    ("essential_skills", "p472.png", [585, 360, 890, 455], "man2_es_122_04.png", "essential_skills_essential_skills_122_04", "vec_essential_skills_essential_skills_122_04.png", 472),
    ("further_practice", "p126.png", [595, 270, 855, 400], "man2_fp_09_10.png", "further_practice_further_practice_09_10", "vec_further_practice_further_practice_09_10.png", 126),
    ("further_practice", "p128.png", [705, 435, 905, 570], "man2_fp_09_16.png", "further_practice_further_practice_09_16", "vec_further_practice_further_practice_09_16.png", 128),
    ("qb", "p851.png", [450, 125, 590, 228], "man2_qb_26_55.png", "qb_qb_26_55", "vec_qb_qb_26_55.png", 851),
    ("wb", "p120.png", [610, 310, 878, 365], "man2_wb_04_12.png", "wb_wb_04_12", "vec_wb_wb_04_12.png", 120),
    ("wb", "p126.png", [635, 790, 880, 890], "man2_wb_04_34.png", "wb_wb_04_34", "vec_wb_wb_04_34.png", 126),
    ("wb", "p076.png", [738, 412, 918, 505], "man2_wb_03_43.png", "wb_wb_03_43", None, 76),
    ("lesson_ws", "p592.png", [645, 110, 898, 230], "man2_lesson_33_13.png", "lesson_ws_lesson_ws_33_13", None, 592),
    ("further_practice", "p227.png", [180, 105, 340, 205], "man2_fp_13_10.png", "further_practice_further_practice_13_10", None, 227),
    ("test_paper", "p225.png", [400, 150, 550, 245], "man2_test_22_03.png", "test_paper_test_paper_22_03", None, 225),
    ("test_paper", "p212.png", [390, 250, 560, 355], "man2_test_20_01.png", "test_paper_test_paper_20_01", "vec_test_paper_test_paper_20_01.png", 212),
    ("exam", "p041.png", [390, 120, 590, 280], "man2_exam_02_19.png", "exam_exam_02_19", None, 41),
    ("exam", "p043.png", [350, 185, 630, 300], "man2_exam_02_21.png", "exam_exam_02_21", None, 43),
    ("bridging_ex", "p237.png", [600, 715, 835, 815], "man2_bridging_11_08.png", "bridging_ex_bridging_ex_11_08", None, 237),
    ("bridging_ex", "p238.png", [130, 610, 455, 845], "man2_bridging_11_10.png", "bridging_ex_bridging_ex_11_10", None, 238),
    ("bridging_ex", "p239.png", [320, 376, 615, 545], "man2_bridging_11_12.png", "bridging_ex_bridging_ex_11_12", None, 239),
    ("bridging_ex", "p240.png", [520, 650, 705, 765], "man2_bridging_11_14.png", "bridging_ex_bridging_ex_11_14", None, 240),
    ("bridging_ex", "p242.png", [555, 295, 860, 680], "man2_bridging_11_17.png", "bridging_ex_bridging_ex_11_17", None, 242),
]


def strip_mark(obj, mark):
    removed = 0
    if isinstance(obj, dict):
        if obj.get("_type") == "block" and isinstance(obj.get("children"), list):
            before = len(obj["children"])
            obj["children"] = [c for c in obj["children"]
                               if not (isinstance(c, dict) and c.get("_type") == "image" and mark in (c.get("src") or ""))]
            removed += before - len(obj["children"])
            return removed
        for v in obj.values():
            removed += strip_mark(v, mark)
    elif isinstance(obj, list):
        for v in obj:
            removed += strip_mark(v, mark)
    return removed


def main():
    full = json.load(open(os.path.join(WS, "full_book_items.json"), encoding="utf-8"))
    by_id = {it["id"]: it for it in full["items"]}
    gallery = []
    for mod, page_png, bbox, out_fn, iid, old_frag, cpage in CROPS:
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
        if old_frag:
            n = strip_mark(it, old_frag)
            old_path = os.path.join(fig_dir, old_frag)
            if os.path.exists(old_path):
                os.remove(old_path)
            print(f"{iid}: stripped {n} old nodes, deleted={not os.path.exists(old_path)}")
        strip_mark(it, out_fn)  # idempotent re-run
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
    R.make_verify_gallery(gallery, os.path.join(WS, "tools", "manual2_gallery.png"))
    print("saved full_book + regenerated mcp + manual2_gallery.png")


if __name__ == "__main__":
    main()
