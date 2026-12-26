# -*- coding: utf-8 -*-
"""Assemble the 5A_TR draft from per-module leaves.json files.

Inputs : workspaces/5A_TR/<module>/leaves.json (written by the family parsers)
Outputs: workspaces/5A_TR/<module>/items.json + mcp_import.json (ChapterBuilder.save)
         workspaces/5A_TR/full_book_items.json + full_book_mcp_import.json
         workspaces/manifest.json entry (register_book_manifest)

Figure placeholders ⟦IMG:raw⟧ in stem / answer / analysis / options become image
blocks at their position. Raw media are copied into workspaces/5A_TR/<module>/figures.
"""
import collections
import glob
import json
import os
import re
import sys
from datetime import datetime

sys.path.insert(0, r"D:\com\luti\books\5A_TR")
import common_5a as c  # noqa: E402
import parse_3a_tr as p3a  # noqa: E402
import weixue_builder as wb  # noqa: E402
from weixue_builder import ChapterBuilder, register_book_manifest  # noqa: E402

ROOT = c.ROOT
BOOK_ID = c.BOOK_ID
BOOK_NAME = c.BOOK_NAME
WS_DIR = c.WS_DIR
SUBJECT_ID = 9
SUBJECT_NAME = "必修数学"
MODULE_ORDER = ["cont_kit", "term_exam", "qb", "adv_mcq", "exam_focus", "cross_mcq",
                "add_rev", "worksheets", "lesson_ws", "remedial"]
EXPECTED = {"cont_kit": 32, "term_exam": 4, "qb": 46, "adv_mcq": 5, "exam_focus": 5,
            "cross_mcq": 5, "add_rev": 6, "worksheets": 52, "lesson_ws": 26, "remedial": 47}

PH_SPLIT_RE = re.compile(r"(⟦IMG:[^⟧]+⟧)")
PH_STRIP_RE = re.compile(r"\s*⟦IMG:[^⟧]+⟧\s*")

_ORIG_TEXT_TO_PT = wb.text_to_pt
_ORIG_TO_PLAIN = wb.to_plain
CURRENT_FIG = {}
EXTENTS = {}
MISSING_FIGS = collections.Counter()
FIG_REFS = [0]


def _image_block(seed: str, fig: dict):
    ikey = wb.make_key(f"{seed}_img_{fig['file']}")
    width = fig["width"]
    return {
        "_key": f"{ikey}-blk",
        "_type": "block",
        "style": "normal",
        "children": [{
            "_type": "image",
            "_key": ikey,
            "src": fig["url"],
            "url": fig["url"],
            "asset": None,
            "status": "success",
            "caption": fig["file"],
            "styles": {"display": "block", "alignment": "center", "verticalAlign": "baseline",
                       "width": width, "height": "auto"},
            "display": "block",
            "alignment": "center",
            "width": width,
            "height": "auto",
            "_local_file": fig["local_path"],
        }],
        "markDefs": [],
    }


def rich_text_to_pt(text, seed_prefix, figure=None, fig_url_prefix=""):
    blocks = []
    if not text:
        return blocks
    for li, line in enumerate(text.split("\n")):
        if not PH_SPLIT_RE.search(line):
            blocks.extend(_ORIG_TEXT_TO_PT(line, f"{seed_prefix}_L{li}", None, fig_url_prefix))
            continue
        for si, seg in enumerate(PH_SPLIT_RE.split(line)):
            if not seg:
                continue
            m = c.IMG_PH_RE.fullmatch(seg)
            if m:
                fig = CURRENT_FIG.get(m.group(1))
                if fig:
                    blocks.append(_image_block(f"{seed_prefix}_L{li}_S{si}", fig))
                continue
            if seg.strip():
                blocks.extend(_ORIG_TEXT_TO_PT(seg.strip(), f"{seed_prefix}_L{li}_S{si}", None, fig_url_prefix))
    return blocks


def rich_to_plain(text):
    return _ORIG_TO_PLAIN(PH_STRIP_RE.sub(" ", text or "")).strip()


wb.text_to_pt = rich_text_to_pt
wb.to_plain = rich_to_plain


def load_extents():
    for p in glob.glob(os.path.join(c.DRAFT_DIR, "*.json")):
        if os.path.basename(p).startswith("_"):
            continue
        with open(p, encoding="utf-8") as f:
            ext = json.load(f).get("media_extents") or {}
        EXTENTS.update(ext)


def figs_for_module(mod: str, leaves: list):
    raws = []
    for lf in leaves:
        for it in lf["items"]:
            texts = [it.get("stem") or "", it.get("answer") or "", it.get("analysis") or ""]
            texts.extend(it.get("options") or [])
            for t in texts:
                for raw in c.figs_in(t):
                    if raw not in raws:
                        raws.append(raw)
    mod_fig_dir = os.path.join(WS_DIR, mod, "figures")
    fig_map = {}
    for raw in raws:
        fd = p3a.copy_fig_to_mod_2b(raw, mod_fig_dir, extent_px=EXTENTS.get(raw))
        if fd is None:
            MISSING_FIGS[raw] += 1
            continue
        fig_map[raw] = {"file": fd["file"], "url": fd["url"], "local_path": fd["local_path"],
                        "width": fd["width"]}
    return fig_map


def item_missing_fig(it: dict) -> bool:
    texts = [it.get("stem") or "", it.get("answer") or "", it.get("analysis") or ""]
    texts.extend(it.get("options") or [])
    return any(raw not in CURRENT_FIG for t in texts for raw in c.figs_in(t))


def build_module(mod_idx: int, mod: str, title_full: str):
    path = os.path.join(WS_DIR, mod, "leaves.json")
    if not os.path.exists(path):
        raise SystemExit(f"missing {path}")
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    leaves = sorted(doc["leaves"], key=lambda x: x["order"])
    if len(leaves) != EXPECTED[mod]:
        raise SystemExit(f"{mod}: {len(leaves)} leaves, expected {EXPECTED[mod]}")

    CURRENT_FIG.clear()
    CURRENT_FIG.update(figs_for_module(mod, leaves))

    cb = ChapterBuilder(
        ch_num=mod_idx,
        ch_title=title_full,
        ws_sub=mod,
        book_prefix=BOOK_ID,
        book_name=BOOK_NAME,
        source_pdf=os.path.join(WS_DIR, mod, "merged_source.pdf"),
    )
    cb.page_base = f"/workspaces/{BOOK_ID}/{mod}/pages_3x"
    cb.fig_url_prefix = f"/workspaces/{BOOK_ID}/{mod}/figures"

    children = []
    for lf in leaves:
        node = f"{mod_idx:02d}.{lf['order']:02d} {lf['title']}"
        sec_key = f"{mod}_{lf['order']:02d}"
        for i, it in enumerate(lf["items"], start=1):
            flags = list(it.get("flags") or [])
            if item_missing_fig(it) and "MISSING_FIG" not in flags:
                flags.append("MISSING_FIG")
            for text in (it.get("stem") or "", it.get("answer") or "", it.get("analysis") or ""):
                FIG_REFS[0] += len(c.figs_in(text))
            cb.add(
                section_key=sec_key,
                node_name=node,
                qnum=i,
                page=it.get("page"),
                level=it.get("level") or "",
                qtype=it["qtype"],
                stem=it.get("stem") or "",
                answer=it.get("answer") or "",
                options=it.get("options"),
                correct=it.get("correct"),
                title_num=it.get("orig") or None,
                flags=flags,
                answer_page=it.get("answer_page"),
                analysis=it.get("analysis") or "",
            )
        children.append({"name": node, "count": len(lf["items"])})

    cb.save(label=f"{BOOK_NAME} · {title_full}", update_manifest=False)
    return cb, children


def main():
    load_extents()
    with open(c.MANIFEST_PATH, encoding="utf-8") as f:
        cfg = json.load(f)
    titles = cfg["meta"]["module_titles"]
    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    all_items = []
    chapter_tree = []
    chapter_datasets = []
    subq_total = 0
    for mod_idx, mod in enumerate(MODULE_ORDER, start=1):
        title_full = titles[mod]
        cb, children = build_module(mod_idx, mod, title_full)
        all_items.extend(cb.items)
        n = len(cb.items)
        for it in cb.items:
            subq_total += len(it["exercise"]["item_list"])
        with open(os.path.join(WS_DIR, mod, "page_map.json"), encoding="utf-8") as f:
            total_pages = int(json.load(f).get("total_pages") or 0)
        chapter_tree.append({
            "name": title_full,
            "full_name": title_full,
            "count": n,
            "answer_pages": [],
            "children": children,
        })
        chapter_datasets.append({
            "id": f"{BOOK_ID}_{mod}",
            "label": f"{BOOK_NAME} · {title_full} ({n}题)",
            "shortLabel": title_full,
            "count": n,
            "itemsUrl": f"/workspaces/{BOOK_ID}/{mod}/items.json",
            "pagesBaseUrl": f"/workspaces/{BOOK_ID}/{mod}/pages_3x",
            "totalPages": total_pages,
            "storageKey": f"weixue_review_{BOOK_ID}_{mod}_v1",
        })
        print(f"[MOD] {title_full:40s}: {n:4d} items | {len(children):2d} leaves | pdf_pages={total_pages}", flush=True)

    ids = [it["id"] for it in all_items]
    dup_ids = len(ids) - len(set(ids))
    flag_counts = collections.Counter(f for it in all_items for f in it["_meta"]["flags"])
    qtype_counts = collections.Counter(it["type"] for it in all_items)
    total_pages_all = sum(ds["totalPages"] for ds in chapter_datasets)
    quality_gate = {
        "ready_for_sync": False,
        "status": "REVIEW_DRAFT",
        "duplicate_ids": dup_ids,
        "missing_figures": sum(MISSING_FIGS.values()),
        "missing_figure_names": list(MISSING_FIGS)[:50],
        "flag_counts": dict(flag_counts),
        "note": "Draft built from leaves.json; requires visual figure QA, audit gate, review-app sign-off before sync.",
    }

    full_payload = {
        "build_id": build_id,
        "pipeline": "docx",
        "book_id": BOOK_ID,
        "book_name": BOOK_NAME,
        "chapter_version": BOOK_NAME,
        "subject": {"id": SUBJECT_ID, "name": SUBJECT_NAME},
        "subject_id": SUBJECT_ID,
        "subject_name": SUBJECT_NAME,
        "source_pdf": os.path.join(ROOT, cfg["base_dir"]),
        "source_manifest": f"books/{BOOK_ID}/sources.json",
        "pages_base_url": f"/workspaces/{BOOK_ID}/{MODULE_ORDER[0]}/pages_3x",
        "total_pages": total_pages_all,
        "chapter_tree": chapter_tree,
        "quality_gate": quality_gate,
        "items": all_items,
    }
    with open(os.path.join(WS_DIR, "full_book_items.json"), "w", encoding="utf-8") as f:
        json.dump(full_payload, f, ensure_ascii=False, indent=2)

    with open(os.path.join(WS_DIR, "full_book_mcp_import.json"), "w", encoding="utf-8") as f:
        json.dump({
            "schema_target": "weixue-question-bank-线上 / question_import_submit",
            "subject": {"id": SUBJECT_ID, "name": SUBJECT_NAME},
            "chapter_version": BOOK_NAME,
            "chapter_tree": chapter_tree,
            "summary": {"total_items": len(all_items), "total_sub_questions": subq_total},
            "list": [
                {
                    "type": it["type"],
                    "content": it["content"],
                    "exercise": {
                        **it["exercise"],
                        "item_list": [{k: v for k, v in sq.items() if k != "relationTags"}
                                      for sq in it["exercise"]["item_list"]],
                    },
                }
                for it in all_items
            ],
        }, f, ensure_ascii=False, indent=2)

    default_ds = {
        "id": f"{BOOK_ID}_full",
        "label": f"{BOOK_NAME} · 全册 ({len(all_items)}题)",
        "shortLabel": "全册",
        "count": len(all_items),
        "itemsUrl": f"/workspaces/{BOOK_ID}/full_book_items.json",
        "pagesBaseUrl": f"/workspaces/{BOOK_ID}/{MODULE_ORDER[0]}/pages_3x",
        "totalPages": total_pages_all,
        "storageKey": f"weixue_review_{BOOK_ID}_full_v1",
    }
    register_book_manifest(
        book_id=BOOK_ID,
        title=BOOK_NAME,
        source_pdf_rel=cfg["base_dir"],
        subject_name=SUBJECT_NAME,
        default_dataset=default_ds,
        chapter_datasets=chapter_datasets,
        total_pages=total_pages_all,
        question_count=len(all_items),
        subquestion_count=subq_total,
        figure_count=FIG_REFS[0],
        chapter_count=len(chapter_tree),
        build_id=build_id,
        series=cfg["series"],
        category=cfg["category"],
    )

    leaves_total = sum(len(ch["children"]) for ch in chapter_tree)
    print("=== 5A_TR BUILD SUMMARY ===")
    print(f"items={len(all_items)} subqs={subq_total} leaves={leaves_total} qtypes={dict(qtype_counts)}")
    print(f"dup_ids={dup_ids} missing_figs={sum(MISSING_FIGS.values())} {dict(MISSING_FIGS.most_common(5))}")
    print("flags:", dict(flag_counts))
    print("PUA_LOG:", dict(c.PUA_LOG))


if __name__ == "__main__":
    main()
