# -*- coding: utf-8 -*-
"""Remove junk figure nodes verified visually in full-book gallery QA (2026-12-25):
blank OLE previews, publisher logo (NF), 'End' decoration, single-token formula
preview images (WMF/olepreview) duplicating text, blank FP preview, and the
whole-example vec crop (lesson 11_01). Also removes the blank graph-paper /
axes-only bitmaps of Bridging S3_11 chart items (replaced by manual crops).
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WS = os.path.join(ROOT, "workspaces", "3A_TR")

FRAGMENTS = [
    # Bridging to S3 Topic 11 blank graph-paper backgrounds / axes only
    "S3_11_Sol_E__image14_7bf92eda9e.png",
    "S3_11_Sol_E__image23_158e491f15.png",
    "S3_11_Sol_E__image32_9b8e1d4696.png",
    "S3_11_Sol_E__image47_e8d3cc0dfb.png",
    "S3_11_Sol_E__image7_cb8e8d1862.png",
    # blank OLE previews
    "E__olepreview_rId39_1d2ac4b4bc.png",   # dse_papers 03_05
    "E__olepreview_rId76_d879926158.png",   # FP 13_10
    "E__olepreview_rId140_0860f19624.png",  # test 10_12
    # NF publisher logo (exam 2023 items; real figures recropped separately)
    "2023_Sol_E__image50_f912ce2d23.png",
    # FP single-token WMF answer previews
    "2_Sol_E__image10_wmf_29a0c7ee1a.png",
    "2_Sol_E__image33_wmf_1334ab32fa.png",
    "2_Sol_E__image35_wmf_430d2095bf.png",
    "2_Sol_E__image3_wmf_d62174f9a3.png",
    "2_Sol_E__image44_wmf_0ddab4956b.png",
    "2_Sol_E__image79_wmf_631db8ece5.png",
    "2_Sol_E__image8_wmf_5df383a4d2.png",
    "2_Sol_E__image9_wmf_55f6b2effa.png",
    # LessonWS single-token OLE preview formulas
    "E__olepreview_rId104_71881e60a1.png",
    "E__olepreview_rId124_ff41336f43.png",
    "E__olepreview_rId128_9e28fbb772.png",
    "E__olepreview_rId134_4afe750e66.png",
    "E__olepreview_rId142_179601f967.png",
    # lesson vec whole-example crop (Example 3.18T + QR, wrong content)
    "vec_lesson_ws_lesson_ws_11_01.png",
    # test_paper 'End' decoration
    "3_4_Sol_E__image20_2a8876f5d2.png",
]


def strip_mark(obj, marks):
    removed = 0
    if isinstance(obj, dict):
        if obj.get("_type") == "block" and isinstance(obj.get("children"), list):
            before = len(obj["children"])
            obj["children"] = [c for c in obj["children"]
                               if not (isinstance(c, dict) and c.get("_type") == "image"
                                       and any(m in (c.get("src") or "") for m in marks))]
            removed += before - len(obj["children"])
            return removed
        for v in obj.values():
            removed += strip_mark(v, marks)
    elif isinstance(obj, list):
        for v in obj:
            removed += strip_mark(v, marks)
    return removed


def main():
    full = json.load(open(os.path.join(WS, "full_book_items.json"), encoding="utf-8"))
    hit_items = []
    for it in full["items"]:
        n = strip_mark(it, FRAGMENTS)
        if n:
            hit_items.append((it["id"], n))
    print(f"items affected: {len(hit_items)}")
    for iid, n in hit_items:
        print(f"  {iid}: removed {n}")
    # delete files
    deleted = 0
    for mod in os.listdir(WS):
        fdir = os.path.join(WS, mod, "figures")
        if not os.path.isdir(fdir):
            continue
        for fn in os.listdir(fdir):
            if any(m in fn for m in FRAGMENTS):
                os.remove(os.path.join(fdir, fn))
                deleted += 1
                print(f"  deleted file {mod}/figures/{fn}")
    print(f"files deleted: {deleted}")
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
    print("saved full_book + regenerated mcp")


if __name__ == "__main__":
    main()
