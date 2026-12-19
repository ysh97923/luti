import argparse
from datetime import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(HERE))
WS_1A = os.path.join(REPO_ROOT, "workspaces", "1A")

PARTS = [
    ("ch1", "Chapter 1", "01 Chapter 1 Basic Computation", [62, 63, 64]),
    ("ch2", "Chapter 2", "02 Chapter 2 Directed Numbers", [112, 113, 114]),
    ("ch3", "Chapter 3", "03 Chapter 3 Algebraic Expressions", [167, 168]),
    ("ch4", "Chapter 4", "04 Chapter 4 Linear Equations in One Unknown", [209, 210]),
    ("ch5", "Chapter 5", "05 Chapter 5 Polynomials", [264, 265, 266, 267, 268]),
    ("ch6", "Chapter 6", "06 Chapter 6 Area and Volume (1)", [317, 318]),
    ("bonus", "Bonus Resources", "07 Bonus Resources", [334]),
]

NUM_PREFIX_RE = re.compile(r"^\d{2}(?:\.\d{2}){1,2}\s+")


def clean_section_name(raw: str) -> str:
    return NUM_PREFIX_RE.sub("", raw).strip()


def resolve_answer_page(ch_label: str, sec_clean: str, qnum: int) -> int:
    if ch_label == "Chapter 1":
        if sec_clean in ("Quick Drill", "Test Yourself", "Classwork", "Concept Check", "Discussion Corner", "Consolidation"):
            return 62
        if sec_clean == "Exercise 1.1":
            return 62 if qnum <= 8 else 63
        if sec_clean in ("Exercise 1.2", "Exercise 1.3", "Exercise 1.4"):
            return 63
        if sec_clean == "Exercise 1.5":
            return 63 if qnum <= 13 else 64
        return 64

    if ch_label == "Chapter 2":
        if sec_clean in ("Classwork", "Concept Check", "Consolidation", "Exercise 2.1"):
            return 112
        if sec_clean in ("Exercise 2.2", "Exercise 2.3", "Chapter Quiz"):
            return 113
        if sec_clean == "Revision Exercise 2":
            return 113 if qnum <= 11 else 114
        return 114

    if ch_label == "Chapter 3":
        if sec_clean in ("Quick Drill", "Test Yourself", "Classwork", "Concept Check", "Consolidation", "Exercise 3.1"):
            return 167
        if sec_clean == "Exercise 3.2":
            return 167 if qnum <= 8 else 168
        return 168

    if ch_label == "Chapter 4":
        if sec_clean in ("Quick Drill", "Test Yourself", "Classwork", "Concept Check", "Discussion Corner", "Consolidation", "Exercise 4.1", "Exercise 4.2"):
            return 209
        return 210

    if ch_label == "Chapter 5":
        if sec_clean in ("Quick Drill", "Test Yourself", "Classwork", "Concept Check", "Discussion Corner"):
            return 264
        if sec_clean == "Consolidation":
            return 264 if qnum <= 6 else 265
        if sec_clean == "Exercise 5.1":
            return 265
        if sec_clean == "Exercise 5.2":
            return 265 if qnum <= 2 else 266
        if sec_clean == "Exercise 5.3":
            return 266
        if sec_clean in ("Exercise 5.4", "Chapter Quiz"):
            return 267
        if sec_clean == "Revision Exercise 5":
            return 267 if qnum <= 32 else 268
        return 268

    if ch_label == "Chapter 6":
        if sec_clean in ("Review Quiz", "Exercise 6.0", "Quick Drill", "Test Yourself", "Classwork", "Concept Check", "Consolidation", "Exercise 6.1"):
            return 317
        if sec_clean == "Exercise 6.2":
            return 317 if qnum <= 39 else 318
        return 318

    return 334


def main():
    parser = argparse.ArgumentParser(description="Build / unify 1A textbook workspace with exact answer_page linkage.")
    parser.add_argument("--rebuild-chapters", action="store_true", help="Re-run all build_ch*.py + build_bonus.py first")
    args = parser.parse_args()

    if args.rebuild_chapters:
        for script in ["build_ch1.py", "build_ch2.py", "build_ch3.py", "build_ch4.py", "build_ch5.py", "build_ch6.py", "build_bonus.py"]:
            sp = os.path.join(HERE, script)
            print("Running", sp)
            subprocess.run([sys.executable, sp], check=True)

    all_items = []
    chapter_tree = []
    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    total_pages = 338

    ans_idx_path = os.path.join(HERE, "answer_page_index.json")
    ans_idx = json.load(open(ans_idx_path, encoding="utf-8")) if os.path.exists(ans_idx_path) else {}

    for part_dir, ch_label, ch_full, ch_ans_pages in PARTS:
        p = os.path.join(WS_1A, part_dir, "items.json")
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
            m["chapter_path"] = f"教图 创新数学【教材 英文版】 1A > {ch_label} > {sec_clean}"
            m["page_base"] = "/workspaces/1A/pages_3x"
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
                            {"name": "教图 创新数学【教材 英文版】 1A"},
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

    full_items_path = os.path.join(WS_1A, "full_book_items.json")
    with open(full_items_path, "w", encoding="utf-8") as f:
        json.dump({
            "build_id": build_id,
            "total_pages": total_pages,
            "pages_base_url": "/workspaces/1A/pages_3x",
            "source_pdf": os.path.join(REPO_ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 1A.pdf"),
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": "教图 创新数学【教材 英文版】 1A",
            "answer_page_index": ans_idx.get("answer_pages", []),
            "chapter_tree": chapter_tree,
            "items": all_items,
        }, f, ensure_ascii=False, indent=2)

    mcp_path = os.path.join(WS_1A, "full_book_mcp_import.json")
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump({
            "schema_target": "weixue-question-bank-线上 / question_import_submit",
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": "教图 创新数学【教材 英文版】 1A",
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
        "id": "1A_full",
        "label": f"教图 创新数学【教材 英文版】 1A · 全书 ({len(all_items)}题)",
        "itemsUrl": "/workspaces/1A/full_book_items.json",
        "pagesBaseUrl": "/workspaces/1A/pages_3x",
        "totalPages": total_pages,
        "storageKey": "weixue_review_1A_full_v1",
    }
    datasets.append(full_entry)
    seen_ids.add("1A_full")
    for part_dir, ch_label, _, _ in PARTS:
        ds_id = f"1A_{part_dir}"
        cnt = next(c["count"] for c in chapter_tree if c["name"] == ch_label)
        datasets.append({
            "id": ds_id,
            "label": f"教图 创新数学 1A · {ch_label} ({cnt}题)",
            "itemsUrl": f"/workspaces/1A/{part_dir}/items.json",
            "pagesBaseUrl": "/workspaces/1A/pages_3x",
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
