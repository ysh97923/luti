# -*- coding: utf-8 -*-
"""
Redistribute lumped sub-question answers in 1B_TR_CN by (a)/(b)/(c)... labels.

ChapterBuilder sometimes dumps all sub-answers into subq[0] when an answer
segment starts with a table row (`| （b） | ...`) or labels appear out of
order (qb_26_31). This pass re-splits the gathered answer blocks by label
and assigns them to the matching sub-questions. Source-omitted answers
(publisher prints no answer) remain empty and are reported, not fabricated.
"""
import collections
import copy
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WS = os.path.join(ROOT, "workspaces", "1B_TR_CN")
FULL_PATH = os.path.join(WS, "full_book_items.json")
MCP_PATH = os.path.join(WS, "full_book_mcp_import.json")

LABEL_RE = re.compile(r"^\s*(?:\(\s*([a-e])\s*\)|（\s*([a-e])\s*）|\|\s*(?:\|\s*)?（\s*([a-e])\s*）|\|\s*(?:\|\s*)?\(\s*([a-e])\s*\))")
SUBQ_LABEL_RE = re.compile(r"^\s*\(?\s*([a-e])\s*\)?\s*[\.\)、]")


def block_plain(b):
    out = []
    for c in b.get("children", []) if isinstance(b, dict) else []:
        if isinstance(c, dict) and isinstance(c.get("text"), str):
            out.append(c["text"])
    return "".join(out)


def block_label(b):
    m = LABEL_RE.match(block_plain(b))
    if not m:
        return None
    return next(g for g in m.groups() if g)


def subq_label(sq):
    m = SUBQ_LABEL_RE.match(sq.get("plain_text") or "")
    return m.group(1) if m else None


def main():
    full = json.load(open(FULL_PATH, encoding="utf-8"))
    full["chapter_version"] = "教图 创新数学【教师资源 中文版】 1B"
    items = full["items"]
    changed = []
    still_empty = []

    for it in items:
        sqs = it["exercise"]["item_list"]
        if len(sqs) < 2:
            continue
        labels = [subq_label(sq) for sq in sqs]
        if any(l is None for l in labels) or labels != sorted(labels) or len(set(labels)) != len(labels):
            continue
        if all(sq.get("answer") for sq in sqs):
            continue
        gathered = []  # (origin_subq_idx, deepcopy block)
        for oi, sq in enumerate(sqs):
            for b in (sq.get("answer") or []):
                gathered.append((oi, copy.deepcopy(b)))
        if not gathered:
            continue
        segments = collections.defaultdict(list)
        origin_keep = collections.defaultdict(list)
        cur = None
        seen_labels = set()
        for oi, b in gathered:
            lab = block_label(b)
            if lab and lab in labels:
                cur = lab
                seen_labels.add(lab)
            if cur is None:
                origin_keep[oi].append(b)
            else:
                segments[cur].append(b)
        empty_labels = {lab for sq, lab in zip(sqs, labels) if not sq.get("answer")}
        if not (seen_labels & empty_labels):
            continue
        # only apply when it improves: previously-empty subq gains blocks
        gains = any(not sq.get("answer") and segments.get(lab) for sq, lab in zip(sqs, labels))
        if not gains:
            continue
        for oi, (sq, lab) in enumerate(zip(sqs, labels)):
            blocks = origin_keep.get(oi, []) + segments.get(lab, [])
            for b in blocks:
                b["_key"] = f"{b.get('_key', 'blk')}-s{sq.get('sort')}"
                for c in b.get("children", []):
                    if isinstance(c, dict) and "_key" in c:
                        c["_key"] = f"{c['_key']}-s{sq.get('sort')}"
            sq["answer"] = blocks
        changed.append(it["id"])
        for sq, lab in zip(sqs, labels):
            if not sq.get("answer"):
                still_empty.append((it["id"], sq.get("sort"), lab))
        print(f"[REDISTRIBUTE] {it['id']} labels={labels} segments={ {k: len(v) for k, v in segments.items()} }")

    print(f"[SUMMARY] redistributed={len(changed)} still_empty_after={len(still_empty)}")
    for x in still_empty:
        print("  STILL_EMPTY", x)

    with open(FULL_PATH, "w", encoding="utf-8") as f:
        json.dump(full, f, ensure_ascii=False, indent=2)
    mcp = {
        "schema_target": "weixue-question-bank-線上 / question_import_submit",
        "subject": {"id": 9, "name": "必修数学"},
        "chapter_version": full["chapter_version"],
        "chapter_tree": full.get("chapter_tree"),
        "summary": {"total_items": len(items),
                    "total_sub_questions": sum(len(x["exercise"]["item_list"]) for x in items)},
        "list": [{"type": it["type"], "content": it["content"],
                  "exercise": {**it["exercise"],
                               "item_list": [{k: v for k, v in sq.items() if k != "relationTags"}
                                             for sq in it["exercise"]["item_list"]]}}
                 for it in items],
    }
    with open(MCP_PATH, "w", encoding="utf-8") as f:
        json.dump(mcp, f, ensure_ascii=False, indent=2)

    def mod_of(it):
        pb = (it["_meta"].get("page_base") or "").strip("/").split("/")
        return pb[2] if len(pb) >= 4 else ""

    by_ch = collections.defaultdict(list)
    for it in items:
        by_ch[it["_meta"]["chapter_name"]].append(it)
    for ch_items in by_ch.values():
        mk = mod_of(ch_items[0])
        p = os.path.join(WS, mk, "items.json")
        if os.path.exists(p):
            md = json.load(open(p, encoding="utf-8"))
            md["items"] = ch_items
            with open(p, "w", encoding="utf-8") as f:
                json.dump(md, f, ensure_ascii=False, indent=2)
    print("[DONE] polish_answers applied")


if __name__ == "__main__":
    main()
