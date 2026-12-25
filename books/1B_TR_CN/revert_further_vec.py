# -*- coding: utf-8 -*-
"""Targeted revert of false-positive vec crops whose IDs were mis-keyed in
polish_vec_revert.py (further_practice prefix bug), plus lesson_ws_01_01
header-bar crop found in review-app visual QA."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WS = os.path.join(ROOT, "workspaces", "1B_TR_CN")

IDS = set()
for suf in [
    "further_practice_09_23", "further_practice_20_03", "further_practice_20_04", "further_practice_20_05",
    "further_practice_20_08", "further_practice_20_09", "further_practice_20_13", "further_practice_20_15",
    "further_practice_21_01", "further_practice_21_02", "further_practice_21_03", "further_practice_21_04",
    "further_practice_21_05", "further_practice_21_06", "further_practice_21_08", "further_practice_21_09",
    "further_practice_21_10", "further_practice_21_11", "further_practice_21_12", "further_practice_21_13",
    "further_practice_21_15", "further_practice_21_16",
    "further_practice_22_03", "further_practice_22_04", "further_practice_22_05", "further_practice_22_06",
    "further_practice_22_07", "further_practice_31_08", "further_practice_32_16", "further_practice_32_18",
    "further_practice_38_24",
    "further_practice_43_05", "further_practice_43_11", "further_practice_43_12", "further_practice_43_13",
    "further_practice_43_14", "further_practice_43_15", "further_practice_43_17",
    "further_practice_44_01", "further_practice_44_04", "further_practice_44_05", "further_practice_44_06",
    "further_practice_44_07", "further_practice_44_08", "further_practice_44_09", "further_practice_44_10",
    "further_practice_44_11", "further_practice_44_12", "further_practice_44_13", "further_practice_44_14",
    "further_practice_45_01", "further_practice_45_02", "further_practice_45_03", "further_practice_45_04",
    "further_practice_45_05", "further_practice_45_11",
]:
    IDS.add("further_practice_" + suf)
IDS.add("lesson_ws_lesson_ws_01_01")
IDS.add("lesson_ws_lesson_ws_20_03")
IDS.add("lesson_ws_lesson_ws_21_08")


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
    full = json.load(open(os.path.join(WS, "full_book_items.json"), encoding="utf-8"))
    items = full["items"]
    done = 0
    for it in items:
        if it["id"] in IDS:
            n = remove_vec(it, it["id"])
            if n:
                it["_meta"]["flags"] = [f for f in (it["_meta"].get("flags") or []) if f != "VECTOR_DRAWING_CHECK"]
                done += 1
                print("REVERTED", it["id"], n)
    print("total reverted:", done)
    with open(os.path.join(WS, "full_book_items.json"), "w", encoding="utf-8") as f:
        json.dump(full, f, ensure_ascii=False, indent=2)
    mcp = {
        "schema_target": "weixue-question-bank-線上 / question_import_submit",
        "subject": {"id": 9, "name": "必修数学"},
        "chapter_version": full.get("chapter_version"),
        "chapter_tree": full.get("chapter_tree"),
        "summary": {"total_items": len(items),
                    "total_sub_questions": sum(len(x["exercise"]["item_list"]) for x in items)},
        "list": [{"type": it["type"], "content": it["content"],
                  "exercise": {**it["exercise"],
                               "item_list": [{k: v for k, v in sq.items() if k != "relationTags"}
                                             for sq in it["exercise"]["item_list"]]}}
                 for it in items],
    }
    with open(os.path.join(WS, "full_book_mcp_import.json"), "w", encoding="utf-8") as f:
        json.dump(mcp, f, ensure_ascii=False, indent=2)
    for ch, mk in [("04 延伸訓練", "further_practice"), ("03 課堂工作紙", "lesson_ws")]:
        p = os.path.join(WS, mk, "items.json")
        md = json.load(open(p, encoding="utf-8"))
        md["items"] = [x for x in items if x["_meta"]["chapter_name"] == ch]
        with open(p, "w", encoding="utf-8") as f:
            json.dump(md, f, ensure_ascii=False, indent=2)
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
    for iid in IDS:
        fn = f"vec_{iid}.png"
        for mk in ("further_practice", "lesson_ws"):
            fp = os.path.join(WS, mk, "figures", fn)
            if os.path.exists(fp) and fn not in referenced:
                os.remove(fp)
                deleted += 1
    print("orphan vec deleted:", deleted)


if __name__ == "__main__":
    main()
