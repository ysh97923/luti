import argparse
from datetime import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(HERE))
WS_3A = os.path.join(REPO_ROOT, "workspaces", "3A")
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))
from weixue_builder import register_book_manifest
from enhance_figures import enhance_workspace_figures

PARTS = [
    ("ch1", "Chapter 1", "01 Chapter 1 Inequalities", [39, 40]),
    ("ch2", "Chapter 2", "02 Chapter 2 Percentages (2)", [96, 97, 98]),
    ("ch3", "Chapter 3", "03 Chapter 3 Area and Volume (3)", [170, 171, 172]),
    ("ch4", "Chapter 4", "04 Chapter 4 Quadrilaterals", [245, 246]),
    ("ch5", "Chapter 5", "05 Chapter 5 Probability", [301, 302, 303, 304]),
    ("ch6", "Chapter 6", "06 Chapter 6 More about Factorization", [336, 337, 338]),
    ("bonus", "Bonus Resources", "07 Bonus Resources", [355]),
]

NUM_PREFIX_RE = re.compile(r"^\d{2}(?:\.\d{2}){1,2}\s+")


def clean_section_name(raw: str) -> str:
    return NUM_PREFIX_RE.sub("", raw).strip()


def resolve_answer_page(ch_label: str, sec_clean: str, qnum: int) -> int:
    if ch_label == "Chapter 1":
        if sec_clean in ("Review Quiz", "Exercise 1.0", "Quick Drill", "Test Yourself", "Classwork", "Concept Check", "Consolidation", "Exercise 1.1"):
            return 39
        if sec_clean == "Exercise 1.2":
            return 39 if qnum <= 16 else 40
        return 40

    if ch_label == "Chapter 2":
        if sec_clean in ("Quick Drill", "Test Yourself", "Classwork", "Concept Check", "Discussion Corner", "Consolidation"):
            return 96
        if sec_clean == "Exercise 2.1":
            return 96 if qnum <= 2 else 97
        if sec_clean in ("Exercise 2.2", "Exercise 2.3", "Exercise 2.4"):
            return 97
        if sec_clean == "Exercise 2.5":
            return 97 if qnum <= 6 else 98
        return 98

    if ch_label == "Chapter 3":
        if sec_clean in (
            "Review Quiz",
            "Exercise 3.0",
            "Quick Drill",
            "Test Yourself",
            "Classwork",
            "Concept Check",
            "Concept Check 1",
            "Concept Check 2",
            "Concept Check 3",
            "Concept Check 4",
            "Concept Check 5",
            "Concept Check 6",
            "Consolidation",
            "Consolidation 1",
            "Consolidation 2",
            "Consolidation 3",
            "Consolidation 4",
            "Consolidation 5",
        ):
            return 170
        if sec_clean in ("Consolidation 6", "Exercise 3.1", "Exercise 3.2", "Exercise 3.3"):
            return 171
        if sec_clean == "Exercise 3.4":
            return 171 if qnum <= 12 else 172
        return 172

    if ch_label == "Chapter 4":
        if sec_clean in ("Exercise 4.0", "Classwork", "Concept Check", "Consolidation", "Exercise 4.1", "Exercise 4.2"):
            return 245
        return 246

    if ch_label == "Chapter 5":
        if sec_clean in ("Quick Drill", "Test Yourself", "Classwork", "Concept Check", "Consolidation"):
            return 301
        if sec_clean == "Exercise 5.1":
            return 301 if qnum <= 8 else 302
        if sec_clean == "Exercise 5.2":
            return 302
        if sec_clean == "Exercise 5.3":
            return 302 if qnum <= 10 else 303
        if sec_clean in ("Exercise 5.4", "Chapter Quiz"):
            return 303
        if sec_clean == "Revision Exercise 5":
            return 303 if qnum <= 7 else 304
        return 304

    if ch_label == "Chapter 6":
        if sec_clean in ("Review Quiz", "Exercise 6.0", "Quick Drill", "Test Yourself", "Classwork", "Concept Check", "Consolidation"):
            return 336
        if sec_clean in ("Exercise 6.1", "Exercise 6.2", "Exercise 6.3"):
            return 337
        if sec_clean == "Exercise 6.4":
            return 337 if qnum <= 6 else 338
        return 338

    return 355


def main():
    parser = argparse.ArgumentParser(description="Build / unify 3A textbook workspace with exact answer_page linkage.")
    parser.add_argument("--rebuild-chapters", action="store_true", help="Re-run all build_*.py first")
    args = parser.parse_args()

    if args.rebuild_chapters:
        for script in ["build_ch1.py", "build_ch2.py", "build_ch3.py", "build_ch4.py", "build_ch5.py", "build_ch6.py", "build_bonus.py"]:
            sp = os.path.join(HERE, script)
            print("Running", sp)
            subprocess.run([sys.executable, sp], check=True)

    all_items = []
    chapter_tree = []
    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    total_pages = 358

    ans_idx_path = os.path.join(HERE, "answer_page_index.json")
    ans_idx = json.load(open(ans_idx_path, encoding="utf-8")) if os.path.exists(ans_idx_path) else {}

    for part_dir, ch_label, ch_full, ch_ans_pages in PARTS:
        p = os.path.join(WS_3A, part_dir, "items.json")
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
            m["chapter_path"] = f"教图 创新数学【教材 英文版】 3A > {ch_label} > {sec_clean}"
            m["page_base"] = "/workspaces/3A/pages_3x"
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
                            {"name": "教图 创新数学【教材 英文版】 3A"},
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

    full_items_path = os.path.join(WS_3A, "full_book_items.json")
    with open(full_items_path, "w", encoding="utf-8") as f:
        json.dump({
            "build_id": build_id,
            "total_pages": total_pages,
            "pages_base_url": "/workspaces/3A/pages_3x",
            "source_pdf": os.path.join(REPO_ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 3A.pdf"),
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": "教图 创新数学【教材 英文版】 3A",
            "answer_page_index": ans_idx.get("answer_pages", []),
            "chapter_tree": chapter_tree,
            "items": all_items,
        }, f, ensure_ascii=False, indent=2)

    mcp_path = os.path.join(WS_3A, "full_book_mcp_import.json")
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump({
            "schema_target": "weixue-question-bank-线上 / question_import_submit",
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": "教图 创新数学【教材 英文版】 3A",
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

    fig_urls = set()

    def collect_figs(obj):
        if isinstance(obj, list):
            for x in obj:
                collect_figs(x)
        elif isinstance(obj, dict):
            if obj.get("_type") == "image":
                u = obj.get("src") or obj.get("url")
                if u:
                    fig_urls.add(u)
            for v in obj.values():
                if isinstance(v, (list, dict)):
                    collect_figs(v)

    for it in all_items:
        collect_figs(it.get("content", []))
        collect_figs(it.get("exercise", {}).get("item_list", []))

    subq_total = sum(len(x["exercise"]["item_list"]) for x in all_items)
    sync_map_path = os.path.join(WS_3A, "sync", "online_id_map.json")
    online_cnt = None
    if os.path.exists(sync_map_path):
        try:
            sm = json.load(open(sync_map_path, encoding="utf-8"))
            online_cnt = sum(1 for x in sm if x.get("online_id"))
        except Exception:
            pass

    default_ds = {
        "id": "3A_full",
        "label": f"教图 创新数学【教材 英文版】 3A · 全书 ({len(all_items)}题)",
        "shortLabel": f"全书 ({len(all_items)}题)",
        "count": len(all_items),
        "itemsUrl": "/workspaces/3A/full_book_items.json",
        "pagesBaseUrl": "/workspaces/3A/pages_3x",
        "totalPages": total_pages,
        "storageKey": "weixue_review_3A_full_v1",
    }
    chapter_ds = [
        {
            "id": f"3A_{part_dir}",
            "label": f"教图 创新数学 3A · {ch_label} ({next(c['count'] for c in chapter_tree if c['name'] == ch_label)}题)",
            "shortLabel": ch_label,
            "count": next(c["count"] for c in chapter_tree if c["name"] == ch_label),
            "itemsUrl": f"/workspaces/3A/{part_dir}/items.json",
            "pagesBaseUrl": "/workspaces/3A/pages_3x",
            "totalPages": total_pages,
            "storageKey": f"weixue_review_3A_{part_dir}_v1",
        }
        for part_dir, ch_label, _, _ in PARTS
    ]

    register_book_manifest(
        book_id="3A",
        title="教图 创新数学【教材 英文版】 3A",
        source_pdf_rel="docs/教图 创新数学【教材 英文版】/教图 创新数学【教材 英文版】 3A.pdf",
        subject_name="必修数学",
        default_dataset=default_ds,
        chapter_datasets=chapter_ds,
        total_pages=total_pages,
        question_count=len(all_items),
        subquestion_count=subq_total,
        figure_count=len(fig_urls),
        chapter_count=len(chapter_tree),
        build_id=build_id,
        cover_url="/workspaces/3A/pages_3x/p001.png",
        series="教图 创新数学【教材 英文版】",
        category="教材",
        online_count=online_cnt,
    )

    print(f"Unified {len(all_items)} items (subq={subq_total}, figs={len(fig_urls)}, build_id={build_id}) -> {full_items_path}")
    enhance_workspace_figures(workspace=WS_3A)


if __name__ == "__main__":
    main()
