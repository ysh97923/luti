import argparse
from datetime import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(HERE))
WS_3B = os.path.join(REPO_ROOT, "workspaces", "3B")
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))
from weixue_builder import register_book_manifest
from enhance_figures import enhance_workspace_figures

PARTS = [
    ("ch7", "Chapter 7", "01 Chapter 7 Irrational Numbers and Surds", [31, 32]),
    ("ch8", "Chapter 8", "02 Chapter 8 Trigonometry (2)", [111, 112, 113, 114]),
    ("ch9", "Chapter 9", "03 Chapter 9 Coordinate Geometry (2)", [182, 183, 184]),
    ("ch10", "Chapter 10", "04 Chapter 10 Centres of a Triangle", [241, 242]),
    ("ch11", "Chapter 11", "05 Chapter 11 Measures of Central Tendency", [275, 276]),
    ("bonus", "Bonus Resources", "06 Bonus Resources", [309]),
]

NUM_PREFIX_RE = re.compile(r"^\d{2}(?:\.\d{2}){1,2}\s+")


def clean_section_name(raw: str) -> str:
    return NUM_PREFIX_RE.sub("", raw).strip()


def resolve_answer_page(ch_label: str, sec_clean: str, qnum: int) -> int:
    if ch_label == "Chapter 7":
        if sec_clean in ("Quick Drill", "Test Yourself", "Classwork", "Concept Check", "Consolidation", "Exercise 7.1"):
            return 31
        if sec_clean == "Exercise 7.2":
            return 31 if qnum <= 18 else 32
        return 32

    if ch_label == "Chapter 8":
        if sec_clean in ("Review Quiz", "Exercise 8.0", "Quick Drill", "Test Yourself", "Classwork", "Concept Check"):
            return 111
        if sec_clean == "Consolidation":
            return 111 if qnum <= 19 else 112
        if sec_clean in ("Exercise 8.1", "Exercise 8.2", "Exercise 8.3", "Exercise 8.4"):
            return 112
        if sec_clean == "Exercise 8.5":
            return 112 if qnum <= 9 else 113
        if sec_clean in ("Exercise 8.6", "Exercise 8.7", "Exercise 8.8"):
            return 113
        if sec_clean == "Chapter Quiz":
            return 113 if qnum <= 12 else 114
        return 114

    if ch_label == "Chapter 9":
        if sec_clean in ("Review Quiz", "Exercise 9.0", "Classwork", "Concept Check", "Consolidation", "Exercise 9.1"):
            return 182
        if sec_clean in ("Exercise 9.2", "Exercise 9.3", "Exercise 9.4", "Exercise 9.5", "Chapter Quiz"):
            return 183
        if sec_clean == "Revision Exercise 9":
            return 183 if qnum <= 2 else 184
        return 184

    if ch_label == "Chapter 10":
        if sec_clean in ("Review Quiz", "Exercise 10.0", "Classwork", "Concept Check", "Consolidation", "Exercise 10.1", "Exercise 10.2"):
            return 241
        if sec_clean == "Exercise 10.3":
            return 241 if qnum <= 24 else 242
        return 242

    if ch_label == "Chapter 11":
        if sec_clean in ("Review Quiz", "Exercise 11.0", "Quick Drill", "Test Yourself", "Classwork", "Concept Check"):
            return 275
        if sec_clean == "Consolidation":
            return 275 if qnum <= 21 else 276
        return 276

    return 309


def main():
    parser = argparse.ArgumentParser(description="Build / unify 3B textbook workspace with exact answer_page linkage.")
    parser.add_argument("--rebuild-chapters", action="store_true", help="Re-run all build_*.py first")
    args = parser.parse_args()

    if args.rebuild_chapters:
        for script in ["build_ch7.py", "build_ch8.py", "build_ch9.py", "build_ch10.py", "build_ch11.py", "build_bonus.py"]:
            sp = os.path.join(HERE, script)
            print("Running", sp)
            subprocess.run([sys.executable, sp], check=True)

    all_items = []
    chapter_tree = []
    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    total_pages = 311

    ans_idx_path = os.path.join(HERE, "answer_page_index.json")
    ans_idx = json.load(open(ans_idx_path, encoding="utf-8")) if os.path.exists(ans_idx_path) else {}

    for part_dir, ch_label, ch_full, ch_ans_pages in PARTS:
        p = os.path.join(WS_3B, part_dir, "items.json")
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
            m["chapter_path"] = f"教图 创新数学【教材 英文版】 3B > {ch_label} > {sec_clean}"
            m["page_base"] = "/workspaces/3B/pages_3x"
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
                            {"name": "教图 创新数学【教材 英文版】 3B"},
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

    full_items_path = os.path.join(WS_3B, "full_book_items.json")
    with open(full_items_path, "w", encoding="utf-8") as f:
        json.dump({
            "build_id": build_id,
            "total_pages": total_pages,
            "pages_base_url": "/workspaces/3B/pages_3x",
            "source_pdf": os.path.join(REPO_ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 3B.pdf"),
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": "教图 创新数学【教材 英文版】 3B",
            "answer_page_index": ans_idx.get("answer_pages", []),
            "chapter_tree": chapter_tree,
            "items": all_items,
        }, f, ensure_ascii=False, indent=2)

    mcp_path = os.path.join(WS_3B, "full_book_mcp_import.json")
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump({
            "schema_target": "weixue-question-bank-线上 / question_import_submit",
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": "教图 创新数学【教材 英文版】 3B",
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
    sync_map_path = os.path.join(WS_3B, "sync", "online_id_map.json")
    online_cnt = None
    if os.path.exists(sync_map_path):
        try:
            sm = json.load(open(sync_map_path, encoding="utf-8"))
            online_cnt = sum(1 for x in sm if x.get("online_id"))
        except Exception:
            pass

    default_ds = {
        "id": "3B_full",
        "label": f"教图 创新数学【教材 英文版】 3B · 全书 ({len(all_items)}题)",
        "shortLabel": f"全书 ({len(all_items)}题)",
        "count": len(all_items),
        "itemsUrl": "/workspaces/3B/full_book_items.json",
        "pagesBaseUrl": "/workspaces/3B/pages_3x",
        "totalPages": total_pages,
        "storageKey": "weixue_review_3B_full_v1",
    }
    chapter_ds = [
        {
            "id": f"3B_{part_dir}",
            "label": f"教图 创新数学 3B · {ch_label} ({next(c['count'] for c in chapter_tree if c['name'] == ch_label)}题)",
            "shortLabel": ch_label,
            "count": next(c["count"] for c in chapter_tree if c["name"] == ch_label),
            "itemsUrl": f"/workspaces/3B/{part_dir}/items.json",
            "pagesBaseUrl": "/workspaces/3B/pages_3x",
            "totalPages": total_pages,
            "storageKey": f"weixue_review_3B_{part_dir}_v1",
        }
        for part_dir, ch_label, _, _ in PARTS
    ]

    register_book_manifest(
        book_id="3B",
        title="教图 创新数学【教材 英文版】 3B",
        source_pdf_rel="docs/教图 创新数学【教材 英文版】/教图 创新数学【教材 英文版】 3B.pdf",
        subject_name="必修数学",
        default_dataset=default_ds,
        chapter_datasets=chapter_ds,
        total_pages=total_pages,
        question_count=len(all_items),
        subquestion_count=subq_total,
        figure_count=len(fig_urls),
        chapter_count=len(chapter_tree),
        build_id=build_id,
        cover_url="/workspaces/3B/pages_3x/p001.png",
        series="教图 创新数学【教材 英文版】",
        category="教材",
        online_count=online_cnt,
    )

    print(f"Unified {len(all_items)} items (subq={subq_total}, figs={len(fig_urls)}, build_id={build_id}) -> {full_items_path}")
    enhance_workspace_figures(workspace=WS_3B)


if __name__ == "__main__":
    main()
