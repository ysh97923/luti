# -*- coding: utf-8 -*-
"""Remove erroneous second-pass vec2 injections (gallery-verified 2026-12-24):
banner strips, previous-question figures/tables, whole-panel grabs.
Files vec2_<id>.png are deleted; items return to cue_no_fig until manual crops
(fix_manual_crops.py) re-inject tight verified crops.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WS = os.path.join(ROOT, "workspaces", "3A_TR")
sys.path.insert(0, os.path.join(ROOT, "scripts"))

BAD_IDS = [
    "qb_qb_14_66", "qb_qb_14_68", "qb_qb_14_70", "qb_qb_14_84", "qb_qb_26_41",
    "lesson_ws_lesson_ws_09_01", "lesson_ws_lesson_ws_09_03", "lesson_ws_lesson_ws_12_01",
    "lesson_ws_lesson_ws_31_01", "lesson_ws_lesson_ws_31_03", "lesson_ws_lesson_ws_34_01",
    "further_practice_further_practice_09_02",
    "dse_ws_dse_ws_03_04", "dse_ws_dse_ws_03_25",
    "essential_skills_essential_skills_19_02",
    "essential_skills_essential_skills_82_01", "essential_skills_essential_skills_82_02",
    "essential_skills_essential_skills_82_03", "essential_skills_essential_skills_83_01",
    "essential_skills_essential_skills_84_01", "essential_skills_essential_skills_85_01",
    "essential_skills_essential_skills_111_01", "essential_skills_essential_skills_184_02",
    "tsa_ws_tsa_ws_04_02", "tsa_ws_tsa_ws_05_09", "tsa_ws_tsa_ws_05_11",
    "bridging_senior_bridging_senior_08_01",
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
    for iid in BAD_IDS:
        it = by_id.get(iid)
        if not it:
            print("MISS", iid); continue
        mark = f"vec2_{iid}.png"
        n = strip_mark(it, mark)
        mod = (it["_meta"].get("page_base") or "").strip("/").split("/")[2]
        fp = os.path.join(WS, mod, "figures", mark)
        if os.path.exists(fp):
            os.remove(fp)
        print(f"{iid}: removed nodes={n} file_deleted={not os.path.exists(fp)}")
    with open(os.path.join(WS, "full_book_items.json"), "w", encoding="utf-8") as f:
        json.dump(full, f, ensure_ascii=False, indent=2)
    # regenerate MCP from full (same sync method as recover scripts)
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
    print("saved full_book + regenerated mcp")


if __name__ == "__main__":
    main()
