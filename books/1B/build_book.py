import argparse
from datetime import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(HERE))
WS_1B = os.path.join(REPO_ROOT, "workspaces", "1B")

PARTS = [
    ("ch7", "Chapter 7", "07 Chapter 7 Numerical Estimation", [35, 36]),
    ("ch8", "Chapter 8", "08 Chapter 8 Coordinate Geometry (1)", [104, 105, 106]),
    ("ch9", "Chapter 9", "09 Chapter 9 Percentages (1)", [174, 175, 176]),
    ("ch10", "Chapter 10", "10 Chapter 10 Identities", [209, 210]),
    ("ch11", "Chapter 11", "11 Chapter 11 Angles and Parallel Lines", [278, 279, 280]),
    ("ch12", "Chapter 12", "12 Chapter 12 Statistical Charts (1)", [342, 343, 344, 345, 346]),
    ("bonus", "Bonus Resources", "13 Bonus Resources", [371]),
]

NUM_PREFIX_RE = re.compile(r"^\d{2}(?:\.\d{2}){1,2}\s+")


def clean_section_name(raw: str) -> str:
    return NUM_PREFIX_RE.sub("", raw).strip()


def resolve_answer_page(ch_label: str, sec_clean: str, qnum: int) -> int:
    if ch_label == "Chapter 7":
        if sec_clean in ("Quick Drill", "Test Yourself", "Classwork", "Concept Check", "Discussion Corner", "Consolidation", "Exercise 7.1"):
            return 35
        return 36

    if ch_label == "Chapter 8":
        if sec_clean in ("Quick Drill", "Test Yourself", "Classwork", "Concept Check", "Consolidation", "Exercise 8.1"):
            return 104
        if sec_clean in ("Exercise 8.2", "Exercise 8.3"):
            return 105
        return 106

    if ch_label == "Chapter 9":
        if sec_clean in ("Review Quiz", "Exercise 9.0", "Quick Drill", "Test Yourself", "Classwork", "Concept Check", "Discussion Corner", "Consolidation", "Exercise 9.1"):
            return 174
        if sec_clean in ("Exercise 9.2", "Exercise 9.3"):
            return 175
        return 176

    if ch_label == "Chapter 10":
        if sec_clean in ("Review Quiz", "Exercise 10.0", "Quick Drill", "Test Yourself", "Classwork", "Consolidation", "Exercise 10.1"):
            return 209
        return 210

    if ch_label == "Chapter 11":
        if sec_clean in ("Quick Drill", "Test Yourself", "Classwork", "Concept Check", "Consolidation", "Exercise 11.1", "Exercise 11.2"):
            return 278
        if sec_clean in ("Exercise 11.3", "Exercise 11.4", "Exercise 11.5"):
            return 279
        return 280

    if ch_label == "Chapter 12":
        if sec_clean in ("Review Quiz", "Exercise 12.0", "Classwork", "Concept Check", "Consolidation", "Exercise 12.1"):
            return 342
        if sec_clean in ("Exercise 12.2",):
            return 343
        if sec_clean in ("Exercise 12.3",):
            return 344
        if sec_clean in ("Exercise 12.4", "Chapter Quiz 12"):
            return 345
        return 346

    return 371


def main():
    parser = argparse.ArgumentParser(description="Build / unify 1B textbook workspace with exact answer_page linkage.")
    parser.add_argument("--rebuild-chapters", action="store_true", help="Re-run all build_ch*.py + build_bonus.py first")
    args = parser.parse_args()

    if args.rebuild_chapters:
        for script in ["build_ch7.py", "build_ch8.py", "build_ch9.py", "build_ch10.py", "build_ch11.py", "build_ch12.py", "build_bonus.py"]:
            sp = os.path.join(HERE, script)
            print("Running", sp)
            subprocess.run([sys.executable, sp], check=True)

    all_items = []
    chapter_tree = []
    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    total_pages = 374

    ans_idx_path = os.path.join(HERE, "answer_page_index.json")
    ans_idx = json.load(open(ans_idx_path, encoding="utf-8")) if os.path.exists(ans_idx_path) else {}

    for part_dir, ch_label, ch_full, ch_ans_pages in PARTS:
        p = os.path.join(WS_1B, part_dir, "items.json")
        with open(p, "r", encoding="utf-8") as f:
            ds = json.load(f)

        sec_map = {}
        sec_order = []

        for it in ds.get("items", []):
            m = it["_meta"]
            sec_clean = clean_section_name(m["node_name"])
            qnum = int(m["qnum"])
            m["chapter_name"] = ch_label
            m["section_name"] = sec_clean
            m["chapter_path"] = f"教图 创新数学【教材 英文版】 1B > {ch_label} > {sec_clean}"
            m["page_base"] = "/workspaces/1B/pages_3x"
            m["answer_page"] = resolve_answer_page(ch_label, sec_clean, qnum)
            m["chapter_answer_pages"] = ch_ans_pages

            if sec_clean not in sec_map:
                sec_map[sec_clean] = 0
                sec_order.append(sec_clean)
            sec_map[sec_clean] += 1

            for sq in it.get("exercise", {}).get("item_list", []):
                sq["relationTags"] = [
                    {
                        "subject": {"id": 9, "name": "必修数学"},
                        "chapter": [
                            {"name": "教图 创新数学【教材 英文版】 1B"},
                            {"name": ch_label},
                            {"name": sec_clean},
                        ],
                        "subject_tag": [
                            {"node_id": 0, "node_name": f"第{qnum}题"}
                        ],
                    }
                ]
            all_items.append(it)

        ds["build_id"] = build_id
        ds["total_pages"] = total_pages
        ds["chapter_answer_pages"] = ch_ans_pages
        with open(p, "w", encoding="utf-8") as f:
            json.dump(ds, f, ensure_ascii=False, indent=2)

        chapter_tree.append({
            "name": ch_label,
            "full_name": ch_full,
            "count": sum(sec_map.values()),
            "answer_pages": ch_ans_pages,
            "children": [{"name": s, "count": sec_map[s]} for s in sec_order],
        })

    full_items_path = os.path.join(WS_1B, "full_book_items.json")
    with open(full_items_path, "w", encoding="utf-8") as f:
        json.dump({
            "build_id": build_id,
            "total_pages": total_pages,
            "pages_base_url": "/workspaces/1B/pages_3x",
            "source_pdf": os.path.join(REPO_ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 1B.pdf"),
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": "教图 创新数学【教材 英文版】 1B",
            "answer_page_index": ans_idx.get("answer_pages", []),
            "chapter_tree": chapter_tree,
            "items": all_items,
        }, f, ensure_ascii=False, indent=2)

    mcp_path = os.path.join(WS_1B, "full_book_mcp_import.json")
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump({
            "schema_target": "weixue-question-bank-线上 / question_import_submit",
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": "教图 创新数学【教材 英文版】 1B",
            "chapter_tree": chapter_tree,
            "summary": {
                "total_items": len(all_items),
                "total_sub_questions": sum(len(x["exercise"]["item_list"]) for x in all_items),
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
                for it in all_items
            ],
        }, f, ensure_ascii=False, indent=2)

    m_path = os.path.join(REPO_ROOT, "workspaces", "manifest.json")
    manifest = json.load(open(m_path, encoding="utf-8")) if os.path.exists(m_path) else {"datasets": []}
    datasets = []
    seen_ids = set()
    full_entry = {
        "id": "1B_full",
        "label": f"教图 创新数学【教材 英文版】 1B · 全书 ({len(all_items)}题)",
        "itemsUrl": "/workspaces/1B/full_book_items.json",
        "pagesBaseUrl": "/workspaces/1B/pages_3x",
        "totalPages": total_pages,
        "storageKey": "weixue_review_1B_full_v1",
    }
    datasets.append(full_entry)
    seen_ids.add("1B_full")
    for part_dir, ch_label, _, _ in PARTS:
        ds_id = f"1B_{part_dir}"
        cnt = next(c["count"] for c in chapter_tree if c["name"] == ch_label)
        datasets.append({
            "id": ds_id,
            "label": f"教图 创新数学 1B · {ch_label} ({cnt}题)",
            "itemsUrl": f"/workspaces/1B/{part_dir}/items.json",
            "pagesBaseUrl": "/workspaces/1B/pages_3x",
            "totalPages": total_pages,
            "storageKey": f"weixue_review_{ds_id}_v1",
        })
        seen_ids.add(ds_id)
    for d in manifest.get("datasets", []):
        if d["id"] not in seen_ids:
            datasets.append(d)
    manifest["datasets"] = datasets
    with open(m_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"Unified {len(all_items)} items (build_id={build_id}) -> {full_items_path}")


if __name__ == "__main__":
    main()
