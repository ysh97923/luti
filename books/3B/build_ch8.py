import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(HERE))
WS_CH8 = os.path.join(REPO_ROOT, "workspaces", "3B", "ch8")
PDF_PATH = os.path.join(
    REPO_ROOT,
    "docs",
    "教图 创新数学【教材 英文版】",
    "教图 创新数学【教材 英文版】 3B.pdf",
)

SECTION_ORDER = [
    "08.01 Review Quiz",
    "08.02 Exercise 8.0",
    "08.03 Quick Drill",
    "08.04 Test Yourself",
    "08.05 Classwork",
    "08.06 Concept Check",
    "08.07 Consolidation",
    "08.08 Exercise 8.1",
    "08.09 Exercise 8.2",
    "08.10 Exercise 8.3",
    "08.11 Exercise 8.4",
    "08.12 Exercise 8.5",
    "08.13 Exercise 8.6",
    "08.14 Exercise 8.7",
    "08.15 Exercise 8.8",
    "08.16 Chapter Quiz",
    "08.17 Revision Exercise 8",
    "08.18 Investigation Task",
]


def main():
    part_a_path = os.path.join(WS_CH8, "part_a_items.json")
    part_b_path = os.path.join(WS_CH8, "part_b_items.json")
    items = []
    for p in (part_a_path, part_b_path):
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            data = data.get("items", [])
        items.extend(data)

    rank = {name: i for i, name in enumerate(SECTION_ORDER)}
    items.sort(key=lambda it: (rank.get(it["_meta"]["node_name"], 999), int(it["_meta"]["qnum"])))

    # Ensure strictly sequential 1..N per section
    counts = {}
    for it in items:
        m = it["_meta"]
        node = m["node_name"]
        counts[node] = counts.get(node, 0) + 1
        qnum = counts[node]
        seq = f"{qnum:02d}"
        if int(m["qnum"]) != qnum:
            m["qnum"] = qnum
            m["seq"] = seq
            it["exercise"]["business_title_map"] = [{"subject_id": 9, "title": seq}]

    nodes = []
    seen = set()
    for it in items:
        n = it["_meta"]["node_name"]
        if n not in seen:
            seen.add(n)
            nodes.append({"name": n})

    tag_tree = {
        "category_id": 17,
        "category_name": "DSE业务标签",
        "group_id": 60,
        "group_name": "必修数学",
        "subject_id": 9,
        "subject_name": "必修数学",
        "book_node": {
            "name": "教图 创新数学【教材 英文版】 3B",
            "children": [{"name": "02 Chapter 8 Trigonometry (2)", "children": nodes}],
        },
    }

    items_path = os.path.join(WS_CH8, "items.json")
    with open(items_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "source_pdf": PDF_PATH,
                "chapter": "02 Chapter 8 Trigonometry (2)",
                "tag_tree": tag_tree,
                "items": items,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    mcp_path = os.path.join(WS_CH8, "mcp_import.json")
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "schema_target": "weixue-question-bank-线上 / question_import_submit",
                "tag_tree": tag_tree,
                "list": [
                    {
                        "type": it["type"],
                        "content": it["content"],
                        "exercise": {
                            **it["exercise"],
                            "item_list": [
                                {k: v for k, v in sq.items() if k != "relationTags"}
                                for sq in it["exercise"]["item_list"]
                            ],
                        },
                    }
                    for it in items
                ],
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    subq_total = sum(len(it["exercise"]["item_list"]) for it in items)
    print(f"[3B_ch8] Merged {len(items)} items ({subq_total} sub-questions) across {len(nodes)} sections -> {items_path}")


if __name__ == "__main__":
    main()
