import argparse
from datetime import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(HERE))
WS_2B = os.path.join(REPO_ROOT, "workspaces", "2B")
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))
from weixue_builder import register_book_manifest
from enhance_figures import enhance_workspace_figures

PARTS = [
    ("ch7", "Chapter 7", "07 Chapter 7 Similar Triangles", [55, 56]),
    ("ch8", "Chapter 8", "08 Chapter 8 Laws of Integral Indices", [104, 105, 106]),
    ("ch9", "Chapter 9", "09 Chapter 9 Triangles and Polygons", [179, 180]),
    ("ch10", "Chapter 10", "10 Chapter 10 Trigonometry (1)", [229, 230]),
    ("ch11", "Chapter 11", "11 Chapter 11 Area and Volume (2)", [286, 287, 288]),
    ("ch12", "Chapter 12", "12 Chapter 12 Statistical Charts (2)", [344, 345, 346]),
]

NUM_PREFIX_RE = re.compile(r"^\d{2}(?:\.\d{2}){1,2}\s+")


def clean_section_name(raw: str) -> str:
    return NUM_PREFIX_RE.sub("", raw).strip()


def resolve_answer_page(ch_label: str, sec_clean: str, qnum: int) -> int:
    if ch_label == "Chapter 7":
        if sec_clean in ("Review Quiz", "Exercise 7.0", "Classwork", "Concept Check", "Consolidation", "Exercise 7.1"):
            return 55
        if sec_clean == "Exercise 7.2":
            return 55 if qnum <= 3 else 56
        return 56

    if ch_label == "Chapter 8":
        if sec_clean in ("Review Quiz", "Exercise 8.0", "Quick Drill", "Test Yourself", "Classwork", "Concept Check", "Consolidation"):
            return 104
        if sec_clean == "Exercise 8.1":
            return 104 if qnum <= 5 else 105
        if sec_clean == "Exercise 8.2":
            return 105
        if sec_clean == "Exercise 8.3":
            return 105 if qnum <= 19 else 106
        return 106

    if ch_label == "Chapter 9":
        if sec_clean in (
            "Review Quiz",
            "Exercise 9.0",
            "Quick Drill",
            "Test Yourself",
            "Classwork",
            "Concept Check",
            "Consolidation",
            "Exercise 9.1",
            "Exercise 9.2",
        ):
            return 179
        if sec_clean == "Exercise 9.3":
            return 179 if qnum <= 21 else 180
        return 180

    if ch_label == "Chapter 10":
        if sec_clean in (
            "Review Quiz",
            "Exercise 10.0",
            "Quick Drill",
            "Test Yourself",
            "Classwork",
            "Concept Check",
            "Discussion Corner",
            "Consolidation",
            "Exercise 10.1",
            "Exercise 10.2",
        ):
            return 229
        if sec_clean == "Exercise 10.3":
            return 229 if qnum <= 18 else 230
        return 230

    if ch_label == "Chapter 11":
        if sec_clean in ("Quick Drill", "Test Yourself", "Classwork", "Concept Check", "Discussion Corner", "Consolidation"):
            return 286
        if sec_clean in ("Exercise 11.1", "Exercise 11.2", "Exercise 11.3", "Chapter Quiz"):
            return 287
        return 288

    if ch_label == "Chapter 12":
        if sec_clean in ("Review Quiz", "Exercise 12.0", "Classwork", "Concept Check", "Consolidation"):
            return 344
        if sec_clean == "Exercise 12.1":
            return 344 if qnum <= 8 else 345
        if sec_clean == "Exercise 12.2":
            return 345
        return 346

    return 346


def main():
    parser = argparse.ArgumentParser(description="Build / unify 2B textbook workspace with exact answer_page linkage.")
    parser.add_argument("--rebuild-chapters", action="store_true", help="Re-run all build_ch*.py first")
    args = parser.parse_args()

    if args.rebuild_chapters:
        for script in ["build_ch7.py", "build_ch8.py", "build_ch9.py", "build_ch10.py", "build_ch11.py", "build_ch12.py"]:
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
        p = os.path.join(WS_2B, part_dir, "items.json")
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
            m["chapter_path"] = f"教图 创新数学【教材 英文版】 2B > {ch_label} > {sec_clean}"
            m["page_base"] = "/workspaces/2B/pages_3x"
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
                            {"name": "教图 创新数学【教材 英文版】 2B"},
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

    full_items_path = os.path.join(WS_2B, "full_book_items.json")
    with open(full_items_path, "w", encoding="utf-8") as f:
        json.dump({
            "build_id": build_id,
            "total_pages": total_pages,
            "pages_base_url": "/workspaces/2B/pages_3x",
            "source_pdf": os.path.join(REPO_ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 2B.pdf"),
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": "教图 创新数学【教材 英文版】 2B",
            "answer_page_index": ans_idx.get("answer_pages", []),
            "chapter_tree": chapter_tree,
            "items": all_items,
        }, f, ensure_ascii=False, indent=2)

    mcp_path = os.path.join(WS_2B, "full_book_mcp_import.json")
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump({
            "schema_target": "weixue-question-bank-线上 / question_import_submit",
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": "教图 创新数学【教材 英文版】 2B",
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
    sync_map_path = os.path.join(WS_2B, "sync", "online_id_map.json")
    online_cnt = None
    if os.path.exists(sync_map_path):
        try:
            sm = json.load(open(sync_map_path, encoding="utf-8"))
            online_cnt = sum(1 for x in sm if x.get("online_id"))
        except Exception:
            pass

    default_ds = {
        "id": "2B_full",
        "label": f"教图 创新数学【教材 英文版】 2B · 全书 ({len(all_items)}题)",
        "shortLabel": f"全书 ({len(all_items)}题)",
        "count": len(all_items),
        "itemsUrl": "/workspaces/2B/full_book_items.json",
        "pagesBaseUrl": "/workspaces/2B/pages_3x",
        "totalPages": total_pages,
        "storageKey": "weixue_review_2B_full_v1",
    }
    chapter_ds = [
        {
            "id": f"2B_{part_dir}",
            "label": f"教图 创新数学 2B · {ch_label} ({next(c['count'] for c in chapter_tree if c['name'] == ch_label)}题)",
            "shortLabel": ch_label,
            "count": next(c["count"] for c in chapter_tree if c["name"] == ch_label),
            "itemsUrl": f"/workspaces/2B/{part_dir}/items.json",
            "pagesBaseUrl": "/workspaces/2B/pages_3x",
            "totalPages": total_pages,
            "storageKey": f"weixue_review_2B_{part_dir}_v1",
        }
        for part_dir, ch_label, _, _ in PARTS
    ]

    register_book_manifest(
        book_id="2B",
        title="教图 创新数学【教材 英文版】 2B",
        source_pdf_rel="docs/教图 创新数学【教材 英文版】/教图 创新数学【教材 英文版】 2B.pdf",
        subject_name="必修数学",
        default_dataset=default_ds,
        chapter_datasets=chapter_ds,
        total_pages=total_pages,
        question_count=len(all_items),
        subquestion_count=subq_total,
        figure_count=len(fig_urls),
        chapter_count=len(chapter_tree),
        build_id=build_id,
        cover_url="/workspaces/2B/pages_3x/p001.png",
        series="教图 创新数学【教材 英文版】",
        category="教材",
        online_count=online_cnt,
    )

    print(f"Unified {len(all_items)} items (subq={subq_total}, figs={len(fig_urls)}, build_id={build_id}) -> {full_items_path}")
    enhance_workspace_figures(workspace=WS_2B)


if __name__ == "__main__":
    main()
