# -*- coding: utf-8 -*-
"""Question Bank (QB) family parser for 5A_TR.

Six chapter docs (*_Qs_SOL_ENG) -> 46 leaves:
  - one leaf per section (Level 1 + Level 2 items merged), 28 in total
  - per chapter: Level 3, Exam-type and Multiple Choice leaves (18 in total)
Items start at a code line such as "(5A01A001)". "Solution" starts the worked
solution. A \\underline{} result or a trailing 1A mark marks the answer line.
Source quirk: in chapter 3 the §3.1B heading is immediately followed by §3.1C,
and the 3.1B "Solve ... or ..." items sit under the §3.1C heading. They are
split out as the leading run of such items in each level.
"""
import collections
import re
import sys

sys.path.insert(0, r"D:\com\luti\books\5A_TR")
import common_5a as c  # noqa: E402

MOD = "qb"

CHAPTER_SECTIONS = {
    1: [("1.1", "Basic Terms of a Circle"), ("1.2", "Chords of a Circle"), ("1.3", "Angles in a Circle"),
        ("1.4", "Relationships among Arcs, Chords and Angles"), ("1.5", "Cyclic Quadrilaterals"),
        ("1.6", "Concyclic Points")],
    2: [("2.1", "Tangents to a Circle and their Properties"), ("2.2", "Tangents from an External Point"),
        ("2.3", "Angles in the Alternate Segment")],
    3: [("3.1A", "Compound Linear Inequalities (and)"), ("3.1B", "Compound Linear Inequalities (or)"),
        ("3.1C", "Problems Leading to Compound Linear Inequalities"),
        ("3.2", "Quadratic Inequalities (Graphical)"), ("3.3", "Quadratic Inequalities (Algebraic)"),
        ("3.4", "Problems on Quadratic Inequalities")],
    4: [("4.1", "Linear Inequality in Two Unknowns"), ("4.2", "Systems of Linear Inequalities Graphically"),
        ("4.3", "Linear Programming"), ("4.4", "Applications of Linear Programming")],
    5: [("5.1A", "Area of a Triangle (1/2 ab sin C)"), ("5.1B", "Area of a Triangle (Heron's Formula)"),
        ("5.2", "The Sine Formula"), ("5.3", "The Cosine Formula"),
        ("5.4A", "Angle of Elevation and Depression"), ("5.4B", "True Bearing and Compass Bearing")],
    6: [("6.1", "Basic Terminologies in 3D Problems"), ("6.2", "More Examples on 3D Problems"),
        ("6.3", "Practical 3D Problems")],
}
EXPECTED_CODES = {1: 363, 2: 333, 3: 502, 4: 285, 5: 302, 6: 221}

LEVEL_RE = re.compile(r"^(Level [123]|Exam-type[d]?|Multiple Choice) Questions$")
LEVEL_LABEL = {"Level 1": "Level 1", "Level 2": "Level 2", "Level 3": "Level 3",
               "Exam-type": "Exam-type", "Exam-typed": "Exam-type", "Multiple Choice": "Multiple Choice"}
SEC_RE = re.compile(r"^§\s*(\d+\.\d+[A-C]?)\b")
CODE_RE = re.compile(r"^\((5A\d{2}[A-E]\d{3})\)")
SOL_RE = re.compile(r"^Solutions?\s*:?$", re.I)
MARKS_RE = re.compile(r"^\(\d+\s*marks?\)$", re.I)
RUBRIC_LINE_RE = re.compile(r"\[\[DRAWING\s+\d+\s*marks?\b", re.I)
RUBRIC_CELL_RE = re.compile(r"\b\d[AM]\s+for\b|\b\d\s*marks?\s+for\b", re.I)
PART_RE = re.compile(r"^\(([a-f])\)\s*(.*)$")
STEM_LABEL_RE = re.compile(r"(?:^|(?<=\s))\(([a-f])\)(?=\s|\S)")
LETTERS_RE = re.compile(r"^[A-D](?:(?:\s*[,&/]\s*|\s+and\s+|\s+)[A-D])*$")
OPT_MARK_RE = re.compile(r"(?:^|(?<=[\s|\]$]))([A-D])\.(?=[\s\[$]|$)")
MARK_TAIL_RE = re.compile(r"[\t ]*\d\s?[AM](?:\s*\+\s*\d\s?[AM])*[\t ]*(?=\$?\s*$)")
A_TAIL_RE = re.compile(r"(?:^|[\t ])\d\s?A(?:\s*\+\s*\d\s?A)*[\t ]*(?=\$?\s*$)")
TRAIL_RUBRIC_RE = re.compile(r"\s+\d[AM]\s+for\b.*$")
B_STEM_RE = re.compile(r"^(\(a\)\s*)?(Solve|Find the range|Find all)\b")
OR_RE = re.compile(r"\bor\b")
MARK_ONLY_RE = re.compile(r"^\s*\d[AM](?:\s*\+\s*\d[AM])*\s*$")
RUBRIC_NOTE_RE = re.compile(r"^\d[AM]\s+for\b")
SOURCE_FIX = {"5A02B051": [("FO$_{1}$A$", "$FO_{1}A$")]}


def norm(line: str) -> str:
    return re.sub(r"\t+", " ", line).strip()


def norm_cell(cell: str) -> str:
    return re.sub(r"\s+", " ", (cell or "").replace("\n", " ")).strip()


def iter_lines(blocks):
    for b in blocks:
        if b.get("type") == "p":
            for ln in (b.get("text") or "").split("\n"):
                yield ln
        else:
            for r in b.get("rows", []):
                parts = []
                for cell in r:
                    t = norm_cell(cell)
                    m = RUBRIC_CELL_RE.search(t)
                    if m:
                        t = t[:m.start()].strip()
                    if t:
                        parts.append(t)
                if parts:
                    yield " | ".join(parts)


def strip_marks_line(line: str) -> str:
    return MARK_TAIL_RE.sub("", line.rstrip()).rstrip()


def is_answer_line(raw: str) -> bool:
    return "\\underline" in raw or bool(A_TAIL_RE.search(raw.rstrip()))


def balance_dollar(t: str) -> str:
    if len(re.findall(r"(?<!\\)\$", t)) % 2 == 0:
        return t
    if t.rstrip().endswith("$"):
        return "$" + t.strip()
    if t.lstrip().startswith("$"):
        return t.strip() + "$"
    return t


def answer_piece(raw: str) -> str:
    t = norm(strip_marks_line(raw))
    t = TRAIL_RUBRIC_RE.sub("", t)
    t = re.sub(r"^[∴∵]\s*", "", t)
    if "\\\\" in t and "\\begin{" not in t and "\\end{" not in t:
        seg = t.rsplit("\\\\", 1)[1].strip()
        if t.startswith("$") and not seg.startswith("$"):
            seg = "$" + seg
        t = seg
    t = re.sub(r"\s\d\s?[AM](?=\$\s*$)", "", t)
    return balance_dollar(t.strip())


def strip_inline_marks(t: str) -> str:
    return re.sub(r"\$\s*\d[AM](?:\s*\+\s*\d[AM])*\s*(?:\\\\)?\s*\$", "", t).strip()


def probe_words(text: str):
    t = re.sub(r"⟦IMG:[^⟧]*⟧", " ", text or "")
    t = re.sub(r"\\[a-zA-Z]+", " ", t)
    return re.findall(r"[a-z0-9]+", t.lower())


def find_code_page(norm_pages: dict, code: str, lo: int, hi: int):
    tok = " " + code.lower() + " "
    for p in range(lo, hi + 1):
        if tok in " " + norm_pages.get(p, "") + " ":
            return p
    return None


def find_overlap_page(norm_pages: dict, words, lo: int, hi: int, thresh: float = 0.7):
    probe = words[:12]
    if len(probe) < 4:
        return None
    for p in range(lo, hi + 1):
        toks = set(norm_pages.get(p, "").split())
        if sum(1 for w in probe if w in toks) / len(probe) >= thresh:
            return p
    return None


def split_mcq_line(line: str):
    marks = list(OPT_MARK_RE.finditer(line))
    if not marks:
        return "", []
    prefix = line[:marks[0].start()].strip(" |\t")
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(line)
        out.append((m.group(1), line[m.end():end].strip(" |\t")))
    return prefix, out


def segment(blocks):
    items = []
    level = None
    sec = None
    cur = None

    def flush():
        nonlocal cur
        if cur is not None:
            items.append(cur)
        cur = None

    for raw in iter_lines(blocks):
        s = raw.strip()
        if not s:
            continue
        m = LEVEL_RE.match(s)
        if m:
            flush()
            level = LEVEL_LABEL[m.group(1)]
            sec = None
            continue
        m = SEC_RE.match(s)
        if m:
            flush()
            sec = m.group(1)
            continue
        m = CODE_RE.match(s)
        if m:
            flush()
            cur = {"code": m.group(1), "level": level, "sec": sec, "lines": [], "flags": []}
            continue
        if cur is None:
            continue
        if RUBRIC_LINE_RE.search(s):
            if "MARK_SCHEME_NOTE" not in cur["flags"]:
                cur["flags"].append("MARK_SCHEME_NOTE")
            continue
        cur["lines"].append(raw.rstrip())
    flush()
    return items


def split_3_1b(raw_items):
    for lvl in ("Level 1", "Level 2"):
        in_run = True
        for cur in raw_items:
            if cur["level"] != lvl or cur["sec"] != "3.1C":
                continue
            first = next((ln.strip() for ln in cur["lines"] if ln.strip()), "")
            if in_run and B_STEM_RE.match(first) and OR_RE.search(" ".join(cur["lines"][:3])):
                cur["sec"] = "3.1B"
            else:
                in_run = False


def merge_mark_only(lines):
    out = []
    for ln in lines:
        if MARK_ONLY_RE.match(ln) and out:
            out[-1] = out[-1].rstrip() + "\t" + ln.strip()
        else:
            out.append(ln)
    return out


def build_item(cur):
    flags = list(cur["flags"])
    raw = cur["lines"]
    si = next((i for i, ln in enumerate(raw) if SOL_RE.match(ln.strip())), None)
    if si is None:
        stem_raw, sol_raw = raw, []
        flags.append("NO_SOLUTION_SOURCE")
    else:
        stem_raw, sol_raw = raw[:si], raw[si + 1:]
    stem_lines = [norm(ln) for ln in stem_raw if ln.strip() and not MARKS_RE.match(ln.strip())]
    for old, new in SOURCE_FIX.get(cur["code"], []):
        stem_lines = [ln.replace(old, new) for ln in stem_lines]

    qtype = "short_answer"
    options = None
    correct = None
    letter_answer = None
    if cur["level"] == "Multiple Choice":
        opts, rest = {}, []
        for ln in stem_lines:
            prefix, found = split_mcq_line(ln)
            if found:
                if prefix:
                    rest.append(prefix)
                for letter, txt in found:
                    opts.setdefault(letter, txt)
            else:
                rest.append(ln)
        sol_nonempty = [x for x in sol_raw if x.strip()]
        letters = None
        if sol_nonempty:
            cand = norm(sol_nonempty[0]).replace("_", "").strip()
            if LETTERS_RE.match(cand):
                letters = re.findall(r"[A-D]", cand)
                sol_raw = sol_raw[sol_raw.index(sol_nonempty[0]) + 1:]
        if set(opts) == set("ABCD") and letters:
            options = [opts[k] for k in "ABCD"]
            stem_lines = rest
            letter_answer = ", ".join(letters)
            if len(set(letters)) > 1:
                qtype = "multiple_choice"
                correct = sorted({ord(x) - ord("A") + 1 for x in letters})
            else:
                qtype = "single_choice"
                correct = ord(letters[0]) - ord("A") + 1
        else:
            flags.append("CHOICE_ALIGNMENT_CHECK")
            flags.append("NO_ANSWER_SOURCE")
            if opts:
                stem_lines = rest + [f"{k}. {opts[k]}" for k in sorted(opts)]

    sol_raw = merge_mark_only(sol_raw)
    stem_labels = []
    for m in STEM_LABEL_RE.finditer("\n".join(stem_lines)):
        if m.group(1) not in stem_labels:
            stem_labels.append(m.group(1))
    stem_has_parts = bool(stem_labels)

    main, parts = [], collections.OrderedDict()
    cur_lbl = None
    for ln in sol_raw:
        t = ln.strip()
        if not t:
            continue
        m = re.match(r"^\(([a-f])\)(.*)$", t)
        if m:
            cur_lbl = m.group(1)
            parts.setdefault(cur_lbl, [])
            parts[cur_lbl].append(m.group(2))
            continue
        if cur_lbl is None:
            main.append(ln)
        else:
            parts[cur_lbl].append(ln)

    def part_answer(lines):
        cands = [ln for ln in lines if is_answer_line(ln) and answer_piece(ln)]
        if cands:
            return answer_piece(cands[-1]), False
        nonempty = [ln for ln in lines if ln.strip()]
        if nonempty:
            return answer_piece(nonempty[-1]), True
        return "", True

    derived = False
    if letter_answer is not None:
        answer_txt = letter_answer
    elif stem_has_parts:
        chunks = []
        for lbl in stem_labels:
            if lbl in parts:
                piece, d = part_answer(parts[lbl])
            else:
                piece, d = "", True
                flags.append("PART_ANSWER_MISSING")
            derived = derived or d
            chunks.append(f"({lbl}) {piece}".rstrip())
        answer_txt = "\n".join(chunks)
    else:
        all_lines = main + [x for v in parts.values() for x in v]
        answer_txt, derived = part_answer(all_lines)
    if derived and "ANSWER_DERIVED" not in flags:
        flags.append("ANSWER_DERIVED")

    analysis_lines = [strip_inline_marks(norm(strip_marks_line(ln))) for ln in main if ln.strip()]
    analysis_lines = [x for x in analysis_lines if not RUBRIC_NOTE_RE.match(x)]
    for lbl, lines in parts.items():
        norm_lines = [strip_inline_marks(norm(strip_marks_line(x))) for x in lines if x.strip()]
        norm_lines = [x for x in norm_lines if not RUBRIC_NOTE_RE.match(x)]
        if norm_lines:
            analysis_lines.append(f"({lbl}) {norm_lines[0]}")
            analysis_lines.extend(norm_lines[1:])
    analysis_lines = [x for x in analysis_lines if x]

    stem_txt, f1 = c.clean("\n".join(stem_lines))
    ans_txt, f2 = c.clean(answer_txt, strip_underline=True)
    ana_txt, f3 = c.clean("\n".join(analysis_lines))
    opts_txt = None
    f4 = []
    if options:
        opts_txt = []
        for o in options:
            ot, fo = c.clean(o)
            opts_txt.append(ot)
            f4.extend(fo)
    for f in f1 + f2 + f3 + f4:
        if f not in flags:
            flags.append(f)
    if not ans_txt.strip() and qtype == "short_answer" and "NO_ANSWER_SOURCE" not in flags:
        flags.append("NO_ANSWER_SOURCE")
    if not stem_txt.strip():
        flags.append("EMPTY_STEM_TEXT")
    if not ana_txt.strip():
        flags.append("NO_ANALYSIS_SOURCE")

    return {
        "orig": cur["code"],
        "level": cur["level"],
        "qtype": qtype,
        "stem": stem_txt,
        "options": opts_txt,
        "correct": correct,
        "answer": ans_txt,
        "analysis": ana_txt,
        "page": None,
        "answer_page": None,
        "flags": flags,
        "_sec": cur["sec"],
    }


def assign_pages(items, entry, norm_pages):
    lo, hi = int(entry["start_page"]), int(entry["end_page"])
    cursor = lo
    unlocated = 0
    for it in items:
        words = probe_words(it["stem"]) or probe_words(it["analysis"])
        pg = find_code_page(norm_pages, it["orig"], cursor, hi)
        if pg is None:
            pg = find_overlap_page(norm_pages, words, cursor, hi)
        if pg is None:
            unlocated += 1
            it["flags"].append("PAGE_UNLOCATED")
            pg = cursor
        it["page"] = pg
        it["answer_page"] = pg
        cursor = pg
    return unlocated


def main():
    pm = c.load_page_map(MOD)
    keys = sorted(pm)
    norm_pages = c.page_index(MOD)["norm_pages"]
    leaves = []
    order = 0
    summary = []
    for n in range(1, 7):
        key = keys[n - 1]
        assert key.startswith(f"qb_00{n}_"), key
        raw_items = segment(c.load_draft(key)["blocks"])
        if len(raw_items) != EXPECTED_CODES[n]:
            print(f"!! chapter {n}: {len(raw_items)} code items, expected {EXPECTED_CODES[n]}")
        if n == 3:
            split_3_1b(raw_items)
        items = [build_item(cur) for cur in raw_items]
        unlocated = assign_pages(items, pm[key], norm_pages)
        summary.append((n, len(items), unlocated))

        by_sec = collections.defaultdict(list)
        extra = collections.defaultdict(list)
        for it in items:
            if it["level"] in ("Level 1", "Level 2"):
                by_sec[it["_sec"]].append(it)
            else:
                extra[it["level"]].append(it)
        for it in items:
            it.pop("_sec", None)
        known = {s for s, _ in CHAPTER_SECTIONS[n]}
        orphan = [s for s in by_sec if s not in known]
        if orphan:
            print(f"!! chapter {n}: unknown sections {orphan}")

        for sec, title in CHAPTER_SECTIONS[n]:
            order += 1
            leaves.append({
                "leaf_key": f"qb_c{n}_s{sec}",
                "order": order,
                "title": f"Ch{n} · {sec} {title}",
                "items": by_sec.get(sec, []),
            })
        for lvl, lbl, lk in (("Level 3", "Level 3 Questions", "L3"),
                             ("Exam-type", "Exam-type Questions", "ET"),
                             ("Multiple Choice", "Multiple Choice Questions", "MC")):
            order += 1
            leaves.append({
                "leaf_key": f"qb_c{n}_{lk}",
                "order": order,
                "title": f"Ch{n} · {lbl}",
                "items": extra.get(lvl, []),
            })

    out = c.write_leaves(MOD, leaves)
    total = sum(len(lf["items"]) for lf in leaves)
    print("leaves:", len(leaves), "items:", total, "->", out)
    for lf in leaves:
        n_empty = sum(1 for it in lf["items"] if not it["answer"].strip() and it["qtype"] == "short_answer")
        print(f"  {lf['order']:02d} {lf['title']}: items={len(lf['items'])} empty_ans={n_empty}")
    for n, cnt, unl in summary:
        print(f"chapter {n}: items={cnt} page_unlocated={unl}")
    print("PUA_LOG:", dict(c.PUA_LOG))
    flag_counts = collections.Counter(f for lf in leaves for it in lf["items"] for f in it["flags"])
    print("FLAGS:", dict(flag_counts))


if __name__ == "__main__":
    main()
