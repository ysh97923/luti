# -*- coding: utf-8 -*-
"""5A_TR leaf builder for lesson_ws (09 Lesson Worksheets) and remedial (10 Remedial Worksheets).

Contract: workspaces/5A_TR/leaf_contract.md. Writes workspaces/5A_TR/<module>/leaves.json through c.write_leaves.
Usage: python books/5A_TR/fam_lesson_remedial.py [lesson|remedial]   (no argument builds both)
"""
import collections
import os
import re
import sys

sys.path.insert(0, r"D:\com\luti\books\5A_TR")
import common_5a as c  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
LESSON = "lesson_ws"
REMEDIAL = "remedial"

TAG_RE = re.compile(r"\[\[[^\[\]]*\]\]")
IMG_RE = re.compile(r"\[\[IMG:[^\[\]]+\]\]")
DRAWING_OPEN = "[[DRAWING"


def strip_tags(s):
    prev = None
    while prev != s:
        prev = s
        s = TAG_RE.sub("", s)
    return s


def plain(raw):
    return strip_tags(raw or "").replace("\u2019", "'").replace("\u2018", "'").replace("\u00a0", " ").strip()


def keep_img(raw):
    s = re.sub(r"\[\[DRAWING\s*(\[\[IMG:[^\[\]]+\]\])\s*\]\]", r"\1", raw or "")
    s = IMG_RE.sub(lambda m: "\u27e6IMG:" + m.group(0)[6:-2] + "\u27e7", s)
    return strip_tags(s).replace("\u2019", "'")


def norm_ws(code):
    s = re.sub(r"(?i)^\s*(lesson\s+)?worksheet\s*", "", code.strip())
    return re.sub(r"[^0-9A-Za-z]", "", s).upper()


def catalog_entries(code):
    """(title, expected_items) for each catalog child of a module, e.g. '  - 09.01 Worksheet 1.1 & 1.2（8 题）'."""
    out = []
    with open(os.path.join(HERE, "CATALOG.md"), encoding="utf-8") as f:
        for ln in f:
            m = re.match(r"^  - " + code + r"\.\d\d (.+?)\s*$", ln)
            if not m:
                continue
            body = m.group(1)
            cnt = re.search(r"[（(]\s*(\d+)\s*题\s*[）)]\s*$", body)
            expected = int(cnt.group(1)) if cnt else None
            title = re.sub(r"\s*[（(]\s*\d+\s*题\s*[）)]\s*$", "", body).strip()
            out.append((title, expected))
    return out


def module_leaves_plan(mod, code):
    entries = catalog_entries(code)
    te = {}
    for s in c.load_sources():
        if s["module"] == mod and s["role"] == "question":
            te[s["leaf_title"]] = s
    plan = []
    for i, (t, exp) in enumerate(entries, 1):
        if t not in te:
            raise SystemExit(f"{mod}: no TE source for catalog title {t!r}")
        plan.append((i, t, te[t], exp))
    extra = set(te) - {t for t, _ in entries}
    if extra:
        raise SystemExit(f"{mod}: sources without catalog title: {sorted(extra)}")
    return plan


def chapter_of(label):
    m = re.search(r"(5A\d\d)", label or "")
    return m.group(1) if m else ""


# ---------------------------------------------------------------------------
# Shared probes / pages
# ---------------------------------------------------------------------------

def probe_of(text):
    for ln in (text or "").split("\n"):
        words = re.findall(r"[A-Za-z]{3,}", re.sub(r"\$[^$]*\$", " ", ln))
        if len(words) >= 3:
            return " ".join(words[:8])
    words = re.findall(r"[A-Za-z]{3,}", re.sub(r"\$[^$]*\$", " ", text or ""))
    return " ".join(words[:8])


def probe_hit(mod, page, probe):
    idx = c.page_index(mod)
    if not idx or not page:
        return False
    txt = idx["norm_pages"].get(page, "")
    words = [w.lower() for w in re.findall(r"[A-Za-z]{4,}", probe or "")][:6]
    if not words:
        return True
    return sum(1 for w in words if w in txt) >= max(1, len(words) // 2)


def locate(mod, key, qn, probe, prev=0):
    page = c.locate(mod, key, qn, probe, min_page=prev or 0)
    ok = probe_hit(mod, page, probe)
    return page, ok


# ---------------------------------------------------------------------------
# Lesson worksheets: TE question docs
# ---------------------------------------------------------------------------

RE_CHECK = re.compile(r"^Let'?s Check\b\s*(.*)$", re.I)
RE_EX = re.compile(r"^Example\s+(\d{1,2})\b(.*)$")
RE_TRY = re.compile(r"^Let'?s Try\s+(\d{1,2}(?:\.\d{1,2})?)\b(.*)$", re.I)
RE_SOL_ONLY = re.compile(r"^Solutions?\s*:?\s*$", re.I)
RE_SOL_TEXT = re.compile(r"^Solutions?\s*:\s*(.+)$", re.I)
RE_KEY = re.compile(r"^(Key Points|Objectives\s*:)", re.I)
RE_FURTHER = re.compile(r"Let'?s try the Further Practice", re.I)
RE_LEVEL = re.compile(r"\(Level\s*(\d)\)", re.I)
RE_FROM = re.compile(r"\(from\b.*$", re.I)
RE_HEAD_CELL = re.compile(r"^(Example\s+\d|Let'?s Try\s+\d)", re.I)
RE_NUM_START = re.compile(r"(?<![\w.])(\d{1,2})\.(?=[\s\t])")


def is_pair_table(rows):
    if not rows or len(rows[0]) < 2:
        return False
    return sum(1 for x in rows[0] if RE_HEAD_CELL.match(plain(x))) >= 2


def ans_column(rows):
    if not rows:
        return None
    head = " ".join(plain(x) for r in rows[:2] for x in r)
    last0 = plain(rows[0][-1]) if rows[0] else ""
    if re.search(r"Solutions?\b|Algebraic|Answers?\b", head, re.I) or re.search(r"^Area$", last0):
        return max(len(r) for r in rows) - 1
    return None


def lesson_stream(blocks):
    out = []
    for bi, blk in enumerate(blocks):
        if blk.get("type") == "p":
            for ln in (blk.get("text") or "").split("\n"):
                out.append(((bi, 0, 0), ln, ""))
            continue
        rows = blk.get("rows") or []
        if is_pair_table(rows):
            ncol = max(len(r) for r in rows)
            for col in range(ncol):
                for ri, row in enumerate(rows):
                    if col < len(row) and (row[col] or "").strip():
                        for ln in row[col].split("\n"):
                            out.append(((bi, ri, col), ln, ""))
            continue
        ac = ans_column(rows)
        for ri, row in enumerate(rows):
            for col, cell in enumerate(row):
                role = "ans" if ac is not None and col == ac else ""
                for ln in (cell or "").split("\n"):
                    if ln.strip() or IMG_RE.search(ln):
                        out.append(((bi, ri, col), ln, role))
    return out


def split_num(raw, expect):
    """Return (prefix_raw, rest_raw) when raw starts with numbered item `expect` (tags may precede it)."""
    for m in RE_NUM_START.finditer(raw):
        if int(m.group(1)) != expect:
            continue
        pre = raw[: m.start()]
        if plain(pre) == "":
            return pre, raw[m.end():]
        return None
    return None


def te_lesson_items(blocks):
    items = []
    cur = None
    skipping = True
    seq = 0
    block_no = 0
    expect = 0

    def new_item(kind, orig, num_str, level, pos, stem):
        nonlocal seq
        seq += 1
        return {"kind": kind, "orig": orig, "num_str": num_str, "num": None, "level": level,
                "pos": pos, "seq": seq, "block": block_no, "stem": list(stem), "sol": [],
                "in_sol": False, "tans": []}

    for pos, raw, role in lesson_stream(blocks):
        t = plain(raw)
        if RE_FURTHER.search(raw.replace("\u2019", "'")) or RE_KEY.match(t):
            if cur is not None:
                items.append(cur)
            cur, skipping = None, True
            continue
        m = RE_CHECK.match(t)
        if m:
            if cur is not None:
                items.append(cur)
            block_no += 1
            expect = 0
            skipping = False
            rest = m.group(1).strip()
            cur = new_item("check", "", "", "", pos, [rest] if rest else [])
            continue
        m = RE_EX.match(t)
        if m:
            if cur is not None:
                items.append(cur)
            tail = m.group(2)
            lv = RE_LEVEL.search(tail)
            level = f"Level {lv.group(1)}" if lv else ""
            rest = RE_FROM.sub("", RE_LEVEL.sub("", tail)).strip()
            stem = IMG_RE.findall(raw) + ([rest] if rest else [])
            cur = new_item("example", f"Example {m.group(1)}", m.group(1), level, pos, stem)
            cur["num"] = int(m.group(1))
            skipping = False
            continue
        m = RE_TRY.match(t)
        if m:
            if cur is not None:
                items.append(cur)
            tok = m.group(1)
            rest = RE_FROM.sub("", m.group(2)).strip()
            stem = IMG_RE.findall(raw) + ([rest] if rest else [])
            cur = new_item("try", f"Let's Try {tok}", tok, "", pos, stem)
            skipping = False
            continue
        if skipping or cur is None:
            continue
        if RE_SOL_ONLY.match(t):
            cur["in_sol"] = True
            continue
        m = RE_SOL_TEXT.match(t)
        if m:
            cur["in_sol"] = True
            cur["sol"].append(m.group(1))
            continue
        if cur["kind"] == "check" and not cur["in_sol"]:
            sp = split_num(raw, expect + 1)
            if sp is not None:
                pre, rest = sp
                expect += 1
                if expect == 1 and not cur["orig"]:
                    cur["orig"] = "1"
                    cur["num"] = 1
                    cur["num_str"] = "1"
                    cur["stem"] = cur["stem"] + ([pre] if IMG_RE.search(pre) else []) + [rest.strip()]
                else:
                    items.append(cur)
                    cur = new_item("check", str(expect), str(expect), "", pos,
                                   ([pre] if IMG_RE.search(pre) else []) + [rest.strip()])
                    cur["num"] = expect
                continue
        if role == "ans":
            if t or IMG_RE.search(raw):
                cur["tans"].append(raw)
            continue
        if not t and not IMG_RE.search(raw):
            continue
        (cur["sol"] if cur["in_sol"] else cur["stem"]).append(raw)
    if cur is not None:
        items.append(cur)
    items.sort(key=lambda it: (it["pos"], it["seq"]))
    return items


# ---------------------------------------------------------------------------
# Lesson worksheets: answer keys (Ans docs)
# ---------------------------------------------------------------------------

LABEL_RE = re.compile(r"(?:^|(?<=\t)|(?<= ))(\d{1,2}\.\d{1,2}(?=\t)|\d{1,2}\.(?=[\t ]))")


def split_entries(line):
    ms = list(LABEL_RE.finditer(line))
    if not ms:
        return [(None, line.strip())]
    out = []
    head = line[: ms[0].start()].strip()
    if head:
        out.append((None, head))
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(line)
        out.append((m.group(1).rstrip("."), line[m.end(): end].strip()))
    return out


def ans_table_text(row):
    cells = list(row or [])
    if not cells:
        return ""
    if re.search(r"representation|solutions? of|compound inequality|graphical|algebraic|solution",
                 " ".join(plain(x) for x in cells), re.I):
        return ""
    last = keep_img(cells[-1]).strip()
    return last if plain(cells[-1]) else ""


def parse_ans_doc(blocks):
    secs = {}
    sec = None
    grp = None
    last = None
    for blk in blocks:
        if blk.get("type") == "p":
            seq = [("line", ln) for ln in (blk.get("text") or "").split("\n")]
        else:
            seq = [("row", r) for r in blk.get("rows") or []]
        for kind, val in seq:
            if kind == "row":
                if sec is not None and grp == "check" and sec["check"]:
                    txt = ans_table_text(val)
                    if txt:
                        blk_d = sec["check"][-1]
                        blk_d[None] = (blk_d.get(None, "") + "\n" + txt).strip("\n")
                continue
            t = plain(val)
            m = re.match(r"^Lesson\s+Worksheet\s+(.+)$", t, re.I)
            if m:
                sec = secs.setdefault(norm_ws(m.group(1)), {"check": [], "example": {}, "try": {}})
                grp, last = None, None
                continue
            if sec is None or not t:
                continue
            if re.match(r"^Let'?s Check\s*$", t, re.I):
                grp, last = "check", None
                sec["check"].append({})
                continue
            if re.match(r"^Example\s*$", t, re.I):
                grp, last = "example", None
                continue
            if re.match(r"^Let'?s Try\s*$", t, re.I):
                grp, last = "try", None
                continue
            if grp is None:
                continue
            entries = split_entries(keep_img(val))
            if grp == "check":
                if not sec["check"]:
                    sec["check"].append({})
                blk_d = sec["check"][-1]
                for lab, txt in entries:
                    if lab is not None:
                        blk_d[lab] = txt
                        last = lab
                    elif last is not None and txt:
                        blk_d[last] = (blk_d[last] + "\n" + txt).strip("\n")
                    elif txt:
                        blk_d[None] = (blk_d.get(None, "") + "\n" + txt).strip("\n")
                continue
            tgt = sec[grp]
            for lab, txt in entries:
                if lab is not None:
                    tgt[lab] = txt
                    last = lab
                elif last is not None and txt:
                    tgt[last] = (tgt[last] + "\n" + txt).strip("\n")
    return secs


# ---------------------------------------------------------------------------
# Text helpers for items
# ---------------------------------------------------------------------------

def split_subparts_raw(lines):
    out = []
    for ln in lines:
        out.extend(re.split(r"\t+(?=\([a-z]\)\s)", ln))
    return out


def clean_block(raw_lines, strip_underline=False):
    text = "\n".join(split_subparts_raw(raw_lines))
    clean, flags = c.clean(text, strip_underline=strip_underline)
    clean = re.sub(r"[ \t]+(?=\([a-z]\)\s)", "\n", clean)
    clean = re.sub(r"\n{3,}", "\n\n", clean).strip()
    return clean, flags


def first_probe_text(stem):
    return probe_of(stem)


def derive_answer(sol_clean):
    """Final results of a worked solution: underlined results or concluding (∴) lines, per (a)/(b) part."""
    parts = []
    label = ""
    cur = []
    for ln in (sol_clean or "").split("\n"):
        m = re.match(r"^\(([a-z])\)\s*(.*)$", ln.strip())
        if m:
            parts.append((label, cur))
            label = m.group(1)
            cur = [m.group(2)] if m.group(2).strip() else []
        else:
            cur.append(ln)
    parts.append((label, cur))
    out = []
    for lbl, lines in parts:
        under = [x.strip() for x in lines if "\\underline{" in x]
        concl = [x.strip() for x in lines if x.strip().startswith("\u2234")]
        picks = under or concl
        if not picks:
            continue
        val = picks[-1].lstrip("\u2234").strip()
        val = re.sub(r"\s*\([^()]*\)\s*$", "", val)
        val = c.clean(val, strip_underline=True)[0]
        if val:
            out.append(f"({lbl}) {val}" if lbl else val)
    return "\n".join(out)


def build_lesson_leaf(order, title, src, ans_sec, ans_key, prev_page_holder):
    blocks = c.load_draft(src["key"])["blocks"]
    raw_items = te_lesson_items(blocks)
    chapter = chapter_of(src["label"])
    leaf_items = []
    for it in raw_items:
        stem, f1 = clean_block(it["stem"])
        sol, f2 = clean_block(it["sol"])
        stem = c.strip_marks(stem, is_analysis=False)
        analysis = c.strip_marks(sol, is_analysis=True)
        flags = list(dict.fromkeys(f1 + f2))
        if not stem and not analysis and not it["tans"]:
            continue
        answer = ""
        answer_src = ""
        ans_raw = None
        if ans_sec is not None:
            if it["kind"] == "check":
                k = it["block"] - 1
                blk = ans_sec["check"][k] if 0 <= k < len(ans_sec["check"]) else None
                if blk is not None:
                    ans_raw = blk.get(it["num_str"]) if it["num"] is not None else blk.get(None)
                    if ans_raw is None and it["num"] is None:
                        ans_raw = blk.get(None)
                else:
                    flags.append("COUNT_MISMATCH")
            elif it["kind"] == "example":
                ans_raw = ans_sec["example"].get(it["num_str"])
            else:
                tok = it["num_str"]
                ans_raw = ans_sec["try"].get(tok)
                if ans_raw is None and "." not in tok:
                    ans_raw = ans_sec["try"].get(tok + ".1")
        if ans_raw:
            answer, f3 = clean_block([ans_raw], strip_underline=True)
            flags += f3
            answer_src = "ans"
            if stem and re.search(r"\([a-z]\)", stem):
                answer = c.realign(stem, answer)
        elif it["tans"]:
            answer, f4 = clean_block(it["tans"], strip_underline=True)
            flags += f4
            answer_src = "te_table"
        elif analysis:
            answer = derive_answer(sol)
            answer_src = "te_solution" if answer else ""
        if not answer:
            flags.append("NO_ANSWER_SOURCE")
        leaf_items.append({
            "orig": it["orig"], "level": it["level"], "qtype": "short_answer", "stem": stem,
            "options": None, "correct": None, "answer": answer, "analysis": analysis,
            "page": None, "answer_page": None, "flags": flags,
            "_src": (it["kind"], it["num_str"], answer_src, it["pos"]),
            "_probe": first_probe_text(stem),
        })
    return {"leaf_key": src["key"], "order": order, "title": title, "items": leaf_items}


def assign_pages(mod, leaf, te_key, ans_key, ans_code, prev_page=0):
    prev = prev_page
    for it in leaf["items"]:
        qn = 0
        if it["orig"] and re.match(r"^\d+$", it["orig"]):
            qn = int(it["orig"])
        probe = it.get("_probe") or ""
        page, ok = locate(mod, te_key, qn, probe, prev)
        if not ok:
            it["flags"].append("PAGE_UNLOCATED")
            page = max(prev, page)
        it["page"] = page
        prev = max(prev, page)
        kind, num_str, answer_src, pos = it["_src"]
        if answer_src == "ans":
            pgrp = {"check": "Let's Check", "example": "Example", "try": "Let's Try"}[kind]
            probe_a = f"Lesson Worksheet {ans_code} {pgrp}"
            ap, aok = locate(mod, ans_key, 0, probe_a, 0)
            if not aok:
                it["flags"].append("PAGE_UNLOCATED")
            it["answer_page"] = ap
        else:
            it["answer_page"] = page
        it["flags"] = list(dict.fromkeys(it["flags"]))
        del it["_src"]
        del it["_probe"]
    return leaf


def build_lesson():
    plan = module_leaves_plan(LESSON, "09")
    ans_by_ch = {}
    for s in c.load_sources():
        if s["module"] == LESSON and s["role"] == "answer":
            ans_by_ch[chapter_of(s["label"])] = (s["key"], parse_ans_doc(c.load_draft(s["key"])["blocks"]))
    leaves = []
    prev_page = 0
    for order, title, src, _exp in plan:
        ch = chapter_of(src["label"])
        ans_key, secs = ans_by_ch.get(ch, (None, {}))
        code = norm_ws(title)
        ans_sec = secs.get(code)
        leaf = build_lesson_leaf(order, title, src, ans_sec, ans_key, None)
        assign_pages(LESSON, leaf, src["key"], ans_key, title.replace("Worksheet ", "").strip(), 0)
        leaves.append(leaf)
    return leaves


# ---------------------------------------------------------------------------
# Remedial worksheets (TE docs only)
# ---------------------------------------------------------------------------

def build_remedial():
    raise NotImplementedError


def report(mod, leaves, expected):
    total = sum(len(lf["items"]) for lf in leaves)
    empty = sum(1 for lf in leaves for it in lf["items"] if not it["answer"])
    flags = collections.Counter(f for lf in leaves for it in lf["items"] for f in it["flags"])
    print(f"[{mod}] leaves={len(leaves)} expected={expected} items={total} empty_answers={empty}")
    print(f"[{mod}] flags={dict(flags)}")
    for lf in leaves:
        n_empty = sum(1 for it in lf["items"] if not it["answer"])
        print(f"  {lf['order']:02d} {lf['title'][:48]:48s} items={len(lf['items']):3d} empty={n_empty}")


def main(argv):
    targets = argv or ["lesson", "remedial"]
    if "lesson" in targets:
        leaves = build_lesson()
        report(LESSON, leaves, 26)
        print("wrote", c.write_leaves(LESSON, leaves))
    if "remedial" in targets:
        leaves = build_remedial()
        report(REMEDIAL, leaves, 47)
        print("wrote", c.write_leaves(REMEDIAL, leaves))
    print("PUA_LOG", dict(c.PUA_LOG))


if __name__ == "__main__":
    main(sys.argv[1:])
