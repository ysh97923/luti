# -*- coding: utf-8 -*-
"""Post-parse polish for 3B_TR_CN (run after parse_3b_tr_cn.py and recover_vector_figures.py).

1. Relabel answers: a labelled answer block `(a)/(b)/...` that landed on the wrong
   sub-question is moved to the sub-question carrying the same label. Unlabelled
   blocks (table rows, continuation lines) stay with their sub-question.
2. Empty answers with a 題解 (analysis) get `見題解` (pointer to the stored solution).
3. Source-cited patches for the few sub-questions whose publisher answer sits in a
   table or in a rubric cell the parser cannot read. Applied only when the sub-question
   answer is empty or still holds a raw `[[...]]` marker. Each patch cites its source.
4. Re-sync every per-module `items.json` / `mcp_import.json` and the full-book
   `full_book_items.json` / `full_book_mcp_import.json` (wrapper) from the polished
   full book, so review-app chapter datasets and the sync payload match.

Anything still empty after these steps is reported, never fabricated.
"""
import collections
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WS = os.path.join(ROOT, "workspaces", "3B_TR_CN")
FULL_PATH = os.path.join(WS, "full_book_items.json")
MCP_PATH = os.path.join(WS, "full_book_mcp_import.json")

LABEL_RE = re.compile(r"^\s*(?:\(\s*([a-e])\s*\)|（\s*([a-e])\s*）)")
SUBQ_LABEL_RE = re.compile(r"^\s*\(?\s*([a-e])\s*\)?\s*[\.\)、]")

LEAK_TRIMS = {
    # 教師例題工作紙 11.2 Q12 answer doc: the Q13 solution table and `(b) 55 kg` leaked into Q12's answer
    ("example_ws_example_ws_24_12", 1): r"^\|\s*13\.\s*\|",
}

PATCHES = {
    # further_practice 6.3 Q1(b)(i)-(iii): Sol doc `答案：` block `(b)(i) (x + 1)(x + 22) ...`
    ("further_practice_further_practice_03_01", 2):
        "(i) (x + 1)(x + 22)\n(ii) (x - 2)(x - 11)\n(iii) (x + 2)(x + 11)",
    # prep_ws 9.5 Q1(b): publisher prints no answer; LessonWS 9.5 Sol doc says `(b) （答案略去。）`
    ("prep_ws_prep_ws_20_01", 2): "（答案略去。）",
    # 教師例題工作紙 11.2 answer doc, item 13: (a) completed table, (b) 55 kg
    ("example_ws_example_ws_24_13", 1):
        "40 – 49：組中點 44.5，頻數 5；50 – 59：組中點 54.5，頻數 9；60 – 69：組中點 64.5，頻數 6",
    ("example_ws_example_ws_24_13", 2): "55 kg",
    # TSA 2023 MS 評卷參考 row 45: table completion, line through (–2, 3) with x in [–2, 2]
    ("tsa_mock_tsa_mock_01_45", 1):
        "x = –2, 0, 2 時 y = 3, 2, 1；直線 x + 2y = 4 經過 (–2, 3)、(0, 2)、(2, 1)。",
    # Bridging topic 08 shared Answer doc lists only Q3(b) 134° and Q4(a) 75°;
    # these two proofs have no answer in the source pack (no _Sol doc exists for topic 08).
    ("bridging_senior_bridging_senior_08_03", 1): "（原書未提供答案）",
    ("bridging_senior_bridging_senior_08_04", 2): "（原書未提供答案）",
}


def block_plain(b):
    return "".join(
        c["text"] for c in (b.get("children", []) if isinstance(b, dict) else [])
        if isinstance(c, dict) and isinstance(c.get("text"), str)
    )


def block_label(b):
    m = LABEL_RE.match(block_plain(b))
    return next(g for g in m.groups() if g) if m else None


def subq_label(sq):
    m = SUBQ_LABEL_RE.match(sq.get("plain_text") or "")
    return m.group(1) if m else None


def make_answer_block(text: str, seed: str):
    key = hashlib.md5(seed.encode("utf-8")).hexdigest()[:10]
    return {
        "_key": key,
        "_type": "block",
        "style": "normal",
        "children": [{"_type": "span", "_key": f"{key}-0", "text": text, "marks": []}],
        "markDefs": [],
    }


def answer_text(sq):
    return "".join(block_plain(b) for b in (sq.get("answer") or []))


def relabel(item_id, sqs, labels):
    """Move labelled answer blocks to the sub-question with the same label."""
    if len(set(labels)) != len(labels):
        return 0
    idx_of = {lab: i for i, lab in enumerate(labels)}
    new = [[] for _ in sqs]
    moved = 0
    for oi, sq in enumerate(sqs):
        for b in sq.get("answer") or []:
            lab = block_label(b)
            target = idx_of.get(lab, oi) if lab else oi
            if target != oi:
                moved += 1
            new[target].append(b)
    if moved:
        for i, sq in enumerate(sqs):
            sq["answer"] = new[i]
    return moved


def fix_latex_text(s: str) -> str:
    s = re.sub(r"(?<!\\)%", r"\\%", s)
    s = re.sub(r"\\circ(?=[A-Za-z])", r"\\circ ", s)
    s = re.sub(r"_{3,}", r"\\underline{\\qquad}", s)
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r"_\{([^{}]*)\}\s*_\{([^{}]*)\}", r"_{\1\2}", s)
    while s.endswith("{") and s.count("{") > s.count("}"):
        s = s[:-1]
    return s


def fix_latex_pct(obj):
    n = 0
    stack = [obj]
    while stack:
        cur = stack.pop()
        if isinstance(cur, dict):
            if cur.get("_type") == "latexFormula" and isinstance(cur.get("latex"), str):
                new = fix_latex_text(cur["latex"])
                if new != cur["latex"]:
                    cur["latex"] = new
                    n += 1
            stack.extend(v for v in cur.values() if isinstance(v, (dict, list)))
        elif isinstance(cur, list):
            stack.extend(cur)
    return n


def polish_items(items, tag):
    changed, still_empty = [], []
    for it in items:
        item_id = it.get("id", "")
        pct = fix_latex_pct(it)
        if pct:
            changed.append(f"{tag} latex-pct {item_id} x{pct}")
        sqs = it["exercise"].get("item_list") or []
        labels = [subq_label(sq) for sq in sqs]
        if len(sqs) >= 2 and all(lab for lab in labels):
            moved = relabel(item_id, sqs, labels)
            if moved:
                changed.append(f"{tag} relabel {item_id} x{moved}")
        for idx, sq in enumerate(sqs):
            if sq.get("type_code") != "short_answer":
                continue
            lab = labels[idx] if idx < len(labels) else None
            key = (item_id, idx + 1)
            if key in LEAK_TRIMS and sq.get("answer"):
                cut = next((k for k, b in enumerate(sq["answer"]) if re.search(LEAK_TRIMS[key], block_plain(b))), None)
                if cut is not None:
                    sq["answer"] = sq["answer"][:cut]
                    changed.append(f"{tag} trim {item_id} sub{idx + 1}")
            if key in PATCHES and (not sq.get("answer") or "[[" in answer_text(sq)):
                sq["answer"] = [make_answer_block(PATCHES[key], f"{item_id}#{idx + 1}")]
                changed.append(f"{tag} patch {item_id} sub{idx + 1}")
                continue
            if sq.get("answer"):
                continue
            if sq.get("analysis"):
                sq["answer"] = [make_answer_block("見題解", f"{item_id}#{idx + 1}")]
                changed.append(f"{tag} proof-fill {item_id} sub{idx + 1}")
            else:
                still_empty.append((item_id, lab or "-", (sq.get("plain_text") or "")[:70].replace("\n", " ")))
    return changed, still_empty


def module_of(it):
    parts = (it["_meta"].get("page_base") or "").strip("/").split("/")
    return parts[2] if len(parts) >= 4 else ""


def mcp_entry(it):
    return {
        "type": it["type"],
        "content": it["content"],
        "exercise": {
            **it["exercise"],
            "item_list": [{k: v for k, v in sq.items() if k != "relationTags"} for sq in it["exercise"]["item_list"]],
        },
    }


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def sync_all(full):
    items = full["items"]
    write_json(FULL_PATH, full)
    write_json(MCP_PATH, {
        "schema_target": "weixue-question-bank-线上 / question_import_submit",
        "subject": {"id": 9, "name": "必修数学"},
        "chapter_version": full.get("chapter_version"),
        "chapter_tree": full.get("chapter_tree"),
        "summary": {
            "total_items": len(items),
            "total_sub_questions": sum(len(it["exercise"]["item_list"]) for it in items),
        },
        "list": [mcp_entry(it) for it in items],
    })
    by_mod = collections.defaultdict(list)
    for it in items:
        by_mod[module_of(it)].append(it)
    synced = []
    for mod, mod_items in by_mod.items():
        mod_dir = os.path.join(WS, mod)
        ip = os.path.join(mod_dir, "items.json")
        if not mod or not os.path.exists(ip):
            continue
        data = json.load(open(ip, encoding="utf-8"))
        data["items"] = mod_items
        write_json(ip, data)
        mp = os.path.join(mod_dir, "mcp_import.json")
        if os.path.exists(mp):
            mcp = json.load(open(mp, encoding="utf-8"))
            mcp["list"] = [mcp_entry(it) for it in mod_items]
            write_json(mp, mcp)
        synced.append(f"{mod}:{len(mod_items)}")
    print("synced modules:", ", ".join(synced))


def main():
    full = json.load(open(FULL_PATH, encoding="utf-8"))
    changed, still_empty = polish_items(full["items"], "full")
    kinds = collections.Counter(c.split(" ")[1] for c in changed)
    print(f"Polish changes: {dict(kinds)}")
    for c in changed:
        if " relabel " in c or " patch " in c or " trim " in c:
            print("  ", c)
    bracket = [(it.get("id", ""), i + 1) for it in full["items"]
               for i, sq in enumerate(it["exercise"]["item_list"]) if "[[" in answer_text(sq)]
    print(f"Answers still holding raw [[ markers: {len(bracket)} {bracket[:5]}")
    sync_all(full)
    print(f"Still empty sub-questions: {len(still_empty)}")
    for sid, lab, stem in still_empty[:80]:
        print("  EMPTY", sid, lab, stem)


if __name__ == "__main__":
    main()
