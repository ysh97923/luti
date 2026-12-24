import argparse
from datetime import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(HERE))
WS_DIR = os.path.join(REPO_ROOT, "workspaces", "1A_WB")
sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))
from weixue_builder import register_book_manifest

BOOK_ID = "1A_WB"
BOOK_NAME = "教图 创新数学【作业簿 英文版】 1A"

# (part_dir, ch_label, ch_full, short_answer_pages)
# Note: SolQAS exact page per question is preserved in item._meta.answer_page;
# chapter_answer_pages includes both the short Answers page(s) and key SolQAS start page
# so reviewers can toggle between Answers and SolQAS in DocumentPane!
PARTS = [
    ("ch1", "Chapter 1", "01 Chapter 1 Basic Computation", [62]),
    ("ch2", "Chapter 2", "02 Chapter 2 Directed Numbers", [63]),
    ("ch3", "Chapter 3", "03 Chapter 3 Algebraic Expressions", [63]),
    ("ch4", "Chapter 4", "04 Chapter 4 Linear Equations in One Unknown", [64]),
    ("ch5", "Chapter 5", "05 Chapter 5 Polynomials", [64, 65]),
    ("ch6", "Chapter 6", "06 Chapter 6 Area and Volume (1)", [65]),
    ("rev", "Revision Test (MC)", "07 Revision Test (Multiple-choice Questions)", [65]),
]

NUM_PREFIX_RE = re.compile(r"^\d{2}(?:\.\d{2}){1,2}\s+")


def clean_section_name(raw: str) -> str:
    return NUM_PREFIX_RE.sub("", raw).strip()


def main():
    parser = argparse.ArgumentParser(description="Build / unify 1A_WB Workbook workspace (DOCX pipeline).")
    parser.add_argument("--rebuild-chapters", action="store_true", help="Re-run all build_ch*.py + build_rev.py first")
    parser.add_argument("--skip-enhance", action="store_true", help="Skip post-parse figure enhancement")
    args = parser.parse_args()

    if args.rebuild_chapters:
        for script in ["build_ch1.py", "build_ch2.py", "build_ch3.py", "build_ch4.py", "build_ch5.py", "build_ch6.py", "build_rev.py"]:
            sp = os.path.join(HERE, script)
            print("Running", sp)
            subprocess.run([sys.executable, sp], check=True)

    pm_path = os.path.join(WS_DIR, "page_map.json")
    page_map = json.load(open(pm_path, encoding="utf-8"))
    total_pages = int(page_map["total_pages"])
    sol_ranges = {
        e["chapter"]: list(range(e["start_page"], e["end_page"] + 1))
        for e in page_map.get("entries", [])
        if e.get("role") == "solution"
    }

    all_items = []
    chapter_tree = []
    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    for part_dir, ch_label, ch_full, short_ans_pages in PARTS:
        p = os.path.join(WS_DIR, part_dir, "items.json")
        with open(p, "r", encoding="utf-8") as f:
            ds = json.load(f)

        sec_map = {}
        sec_order = []
        sol_pages_used = set()

        for it in ds.get("items", []):
            m = it["_meta"]
            sec_clean = clean_section_name(m["node_name"])
            qnum = int(m["qnum"])
            m["chapter_name"] = ch_label
            m["section_name"] = sec_clean
            m["chapter_path"] = f"{BOOK_NAME} > {ch_label} > {sec_clean}"
            m["page_base"] = f"/workspaces/{BOOK_ID}/pages_3x"
            if not m.get("answer_page"):
                m["answer_page"] = short_ans_pages[0]
            else:
                sol_pages_used.add(int(m["answer_page"]))

            if sec_clean not in sec_map:
                sec_map[sec_clean] = 0
                sec_order.append(sec_clean)
            sec_map[sec_clean] += 1

            for sq in it.get("exercise", {}).get("item_list", []):
                sq["relationTags"] = [
                    {
                        "subject": {"id": 9, "name": "必修数学"},
                        "chapter": [
                            {"name": BOOK_NAME},
                            {"name": ch_label},
                            {"name": sec_clean},
                        ],
                        "subject_tag": [
                            {"node_id": 0, "node_name": f"第{qnum}题"}
                        ],
                    }
                ]
            all_items.append(it)

        # Combine short Answers page(s) + SolQAS pages for quick switching in DocumentPane
        ch_ans_pages = sorted(set(short_ans_pages) | set(sol_ranges.get(part_dir, [])))
        for it in ds.get("items", []):
            it["_meta"]["chapter_answer_pages"] = ch_ans_pages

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

    if not args.skip_enhance:
        subprocess.run(
            [sys.executable, os.path.join(REPO_ROOT, "scripts", "enhance_figures.py"), "--workspace", WS_DIR],
            check=True,
        )

    full_items_path = os.path.join(WS_DIR, "full_book_items.json")
    with open(full_items_path, "w", encoding="utf-8") as f:
        json.dump({
            "build_id": build_id,
            "pipeline": "docx",
            "total_pages": total_pages,
            "pages_base_url": f"/workspaces/{BOOK_ID}/pages_3x",
            "source_pdf": os.path.join(WS_DIR, "merged_source.pdf"),
            "source_manifest": f"books/{BOOK_ID}/sources.json",
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": BOOK_NAME,
            "answer_page_index": [
                {"page": 62, "label": "Answers Ch1"},
                {"page": 63, "label": "Answers Ch2-Ch3"},
                {"page": 64, "label": "Answers Ch4-Ch5"},
                {"page": 65, "label": "Answers Ch5-Ch6 & RevMC"},
            ],
            "chapter_tree": chapter_tree,
            "items": all_items,
        }, f, ensure_ascii=False, indent=2)

    mcp_path = os.path.join(WS_DIR, "full_book_mcp_import.json")
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump({
            "schema_target": "weixue-question-bank-线上 / question_import_submit",
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": BOOK_NAME,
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
    sync_map_path = os.path.join(WS_DIR, "sync", "online_id_map.json")
    online_cnt = None
    if os.path.exists(sync_map_path):
        try:
            sm = json.load(open(sync_map_path, encoding="utf-8"))
            online_cnt = sum(1 for x in sm if x.get("online_id"))
        except Exception:
            pass

    default_ds = {
        "id": f"{BOOK_ID}_full",
        "label": f"{BOOK_NAME} · 全书 ({len(all_items)}题)",
        "shortLabel": f"全书 ({len(all_items)}题)",
        "count": len(all_items),
        "itemsUrl": f"/workspaces/{BOOK_ID}/full_book_items.json",
        "pagesBaseUrl": f"/workspaces/{BOOK_ID}/pages_3x",
        "totalPages": total_pages,
        "storageKey": f"weixue_review_{BOOK_ID}_full_v1",
    }
    chapter_ds = [
        {
            "id": f"{BOOK_ID}_{part_dir}",
            "label": f"教图 创新数学 1A 作业簿 · {ch_label} ({next(c['count'] for c in chapter_tree if c['name'] == ch_label)}题)",
            "shortLabel": ch_label,
            "count": next(c["count"] for c in chapter_tree if c["name"] == ch_label),
            "itemsUrl": f"/workspaces/{BOOK_ID}/{part_dir}/items.json",
            "pagesBaseUrl": f"/workspaces/{BOOK_ID}/pages_3x",
            "totalPages": total_pages,
            "storageKey": f"weixue_review_{BOOK_ID}_{part_dir}_v1",
        }
        for part_dir, ch_label, _, _ in PARTS
    ]

    register_book_manifest(
        book_id=BOOK_ID,
        title=BOOK_NAME,
        source_pdf_rel="docs/教图 创新数学【教师资源 英文版】/教图 创新数学【教师资源 英文版】1A/Workbook",
        subject_name="必修数学",
        default_dataset=default_ds,
        chapter_datasets=chapter_ds,
        total_pages=total_pages,
        question_count=len(all_items),
        subquestion_count=subq_total,
        figure_count=len(fig_urls),
        chapter_count=len(chapter_tree),
        build_id=build_id,
        cover_url=f"/workspaces/{BOOK_ID}/pages_3x/p001.png",
        series="教图 创新数学【教师资源 英文版】",
        category="作业簿",
        online_count=online_cnt,
    )

    print(f"Unified {len(all_items)} items ({subq_total} sub-questions, {len(fig_urls)} figures, build_id={build_id}) -> {full_items_path}")


if __name__ == "__main__":
    main()
