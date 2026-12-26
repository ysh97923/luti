# -*- coding: utf-8 -*-
"""5A_TR leaves for adv_mcq (04), cross_mcq (06), exam_focus (05) and add_rev (07)."""
import collections
import os
import re
import sys

sys.path.insert(0, r"D:\com\luti\books\5A_TR")
import common_5a as c  # noqa: E402

MODULES = ["adv_mcq", "cross_mcq", "exam_focus", "add_rev"]
CATALOG_SECTION = {"adv_mcq": "04", "cross_mcq": "06", "exam_focus": "05", "add_rev": "07"}
CHAPS = ["5A01", "5A02", "5A03", "5A04", "5A05_06"]
CHAPS_ADD_REV = ["5A01", "5A02", "5A03", "5A04", "5A05", "5A06"]
MCQ_SECTION_PROBE = {"MCQ": "Multiple Choice Questions"}
ROMAN = {"i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x"}
DRAWING_RE = re.compile(r"\[\[DRAWING([^\]]*)\]\]")
NUMBERED_CELL_RE = re.compile(r"(?:^|\n)\s*(?:\[\[[^\]]*\]\]\s*)*\d{1,2}\.\s")
NOISE_RE = re.compile(
    r"^(?:Paper\s+I{1,2}|Exam-type Questions|Exam Focus Plus|5A Chapter\s+\d.*|"
    r"Suggested Solutions.*|Answers|Book 5A.*|Additional Revision Exercise.*|"
    r"\(In this exercise.*|MCQ Training.*|Advanced)$",
    re.I,
)
IMG_ONLY_RE = re.compile(r"^(?:\[\[IMG:[^\]]+\]\]\s*)+$")
OPT_RE = {L: re.compile(r"(?<![^\s\]\)])%s\.(?![A-Za-z.])" % L) for L in "ABCD"}


def drop_badges(s):
    """Remove source badges (NF, DSE, ~ tips, empty anchors, PUA icons); keep figure label boxes."""

    def rep(m):
        inner = m.group(1).strip()
        if (not inner or inner in ("NF", "DSE") or inner.startswith("~")
                or re.fullmatch(r"[\uE000-\uF8FF]+", inner)):
            return ""
        return m.group(0)

    return DRAWING_RE.sub(rep, s)


def chap_of(key):
    if re.search(r"5A05_(?:5A)?06", key):
        return "5A05_06"
    m = re.search(r"5A(0[1-6])", key)
    return "5A" + m.group(1) if m else None


def sources_for(module):
    out = {}
    for s in c.load_sources():
        if s.get("module") == module:
            out[(chap_of(s["key"]), s.get("role"))] = s["key"]
    return out


def catalog_titles():
    out = {}
    path = os.path.join(c.ROOT, "books", "5A_TR", "CATALOG.md")
    with open(path, encoding="utf-8") as f:
        for ln in f:
            m = re.match(r"^\s*-\s+(\d{2})\.(\d{2})\s+(.+?)\s*$", ln)
            if m:
                out[(m.group(1), m.group(2))] = m.group(3)
    return out


def lines_of(key, module):
    """Flatten a draft into ordered text lines. Section markers: @MCQ, @LEVEL<n>."""
    d = c.load_draft(key)
    raw = []
    for blk in d["blocks"]:
        if blk["type"] == "p":
            raw.append(blk.get("text") or "")
        elif blk["type"] in ("tbl", "t"):
            rows = blk.get("rows") or []
            numbered = any(NUMBERED_CELL_RE.search(cell or "") for row in rows for cell in row)
            for row in rows:
                if numbered:
                    raw.extend(cell or "" for cell in row)
                else:
                    raw.append(" | ".join(re.sub(r"\s*\n\s*", " ", cell or "").strip() for cell in row))
    out = []
    for txt in raw:
        txt = DRAWING_RE.sub(lambda m: m.group(0).replace("\n", " "), txt)
        txt = re.sub(r"\[\[DRAWING\s+Multiple Choice Questions\s*\]\]", "\n@MCQ\n", txt)
        if module in ("adv_mcq", "cross_mcq"):
            txt = re.sub(r"\bQuestion\s+(\d{1,2})\b", r"\1.", txt)
            txt = re.sub(r"\[Cross-topic:[^\]]*\]", " ", txt)
        txt = re.sub(r"(?<=\]\])[ \t]*(?=\([a-f]\)[ \t])", "\n", txt)
        txt = re.sub(r"[ \t]*\t[ \t]*(?=\([a-f]\)[ \t])", "\n", txt)
        for part in txt.split("\n"):
            part = drop_badges(part).replace("\t", " ")
            part = re.sub(r"\s+", " ", part).strip()
            if not part:
                continue
            if part in ("@MCQ", "Multiple Choice Questions"):
                out.append("@MCQ")
                continue
            m = re.fullmatch(r"Level (\d)", part)
            if m:
                out.append("@LEVEL" + m.group(1))
                continue
            if NOISE_RE.match(part):
                continue
            out.append(part)
    return out


def find_start(s, pos, expect, skip):
    best = None
    for k in range(expect, expect + skip + 1):
        m = re.compile(r"(?<![^\s\]\)])%d\.(?!\d)" % k).search(s, pos)
        if m and (best is None or m.start() < best[1].start()):
            best = (k, m)
    return best


def split_items(lines, skip):
    """Split flattened lines into numbered items keyed by section and number."""
    items = []
    sec = ""
    expect = 1
    cur = None
    for ln in lines:
        if ln == "@MCQ":
            sec, expect, cur = "MCQ", 1, None
            continue
        if ln.startswith("@LEVEL"):
            sec, cur = "Level " + ln[6:], None
            continue
        pos = 0
        while True:
            hit = find_start(ln, pos, expect, skip)
            if hit is None:
                break
            num, m = hit
            if cur is not None and ln[pos:m.start()].strip():
                cur["lines"].append(ln[pos:m.start()].strip())
            cur = {"sec": sec, "num": num, "lines": []}
            items.append(cur)
            expect = num + 1
            pos = m.end()
        rest = ln[pos:].strip()
        if cur is not None and rest:
            cur["lines"].append(rest)
    return items


def split_options(text):
    hits = []
    pos = 0
    for L in "ABCD":
        m = OPT_RE[L].search(text, pos)
        if not m:
            return None
        hits.append(m)
        pos = m.end()
    stem = text[:hits[0].start()]
    opts = []
    for i, m in enumerate(hits):
        end = hits[i + 1].start() if i < 3 else len(text)
        opts.append(" ".join(text[m.end():end].split()))
    return stem, opts


def split_unlettered(text):
    lines = [x for x in text.split("\n") if x.strip()]
    idx = [i for i, x in enumerate(lines) if not IMG_ONLY_RE.match(x.strip())]
    if len(idx) < 5:
        return None
    take = idx[-4:]
    stem = "\n".join(x for i, x in enumerate(lines) if i not in take)
    return stem, [lines[i].strip() for i in take]


def tidy_stem(text):
    out = []
    for ln in text.split("\n"):
        ln = re.sub(r"\(\s*\d+\s*marks?\s*\)", " ", ln, flags=re.I)
        ln = re.sub(r"\s+", " ", ln).strip()
        if not ln:
            continue
        m = re.match(r"^\(([a-z]{1,4})\)\s*(.*)$", ln)
        if m and m.group(1) in ROMAN and out:
            out[-1] = (out[-1] + " " + ln).strip()
            continue
        if m and m.group(1) not in ROMAN:
            ln = ("(%s) %s" % (m.group(1), m.group(2))).rstrip()
        out.append(ln)
    return "\n".join(out)


def build_question(lines, unlettered_ok):
    parts = []
    for ln in lines:
        ln = re.sub(r"(?<![A-Za-z])NF(?![A-Za-z])", " ", ln)
        ln = re.sub(r"\s+", " ", ln).strip()
        if ln:
            parts.append(ln)
    text = "\n".join(parts)
    got = split_options(text)
    if got is None and unlettered_ok:
        got = split_unlettered(text)
    if got is None:
        return tidy_stem(text), None
    stem_raw, opts = got
    return tidy_stem(stem_raw), opts


def clean_marks(s):
    s = re.sub(r"\$?\s*\\overline\{\s*\(\s*\d+\s*\)\s*\}\s*\$?", " ", s)
    s = re.sub(r"\(\s*\d+\s*marks?\s*\)", " ", s, flags=re.I)
    for tok in ("^{^{^{}}}", "^{^{}}", "^{}"):
        s = s.replace(tok, "")
    s = re.sub(r"(?<![\w.^{])[1-9][AM](?:\s*[+,]\s*[1-9][AM])*(?!\w)", " ", s)
    s = re.sub(r"(?:\s*\\\\\s*)+(?=\$)", "", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    return s.strip()


def text_block(lines):
    out = []
    for ln in lines:
        ln = re.sub(r"\s+", " ", ln).strip()
        if ln:
            out.append(ln)
    return "\n".join(out)


def proc_text(text, is_analysis):
    txt, flags = c.clean(text)
    txt = c.strip_marks(txt, is_analysis=is_analysis)
    if is_analysis:
        txt = clean_marks(txt)
    return txt, flags


def letter_of(text):
    m = re.fullmatch(r"\s*_?\(?([A-D])\)?_?\s*", text or "")
    return m.group(1) if m else None


def split_sol_header(lines):
    """Return (letter or None, body lines) for a solution item whose first line may hold the MCQ letter."""
    if not lines:
        return None, []
    first = lines[0].strip()
    if re.fullmatch(r"_?\(?([A-D])\)?_?", first):
        return letter_of(first), lines[1:]
    m = re.match(r"Answer\s*:\s*_?\(?([A-D])\)?_?(?=\s|$)\s*(.*)$", first)
    if m:
        rest = [m.group(2)] if m.group(2) else []
        return m.group(1), rest + lines[1:]
    return None, lines


def unwrap_underline(line):
    segs = re.findall(r"\$[^$]*\\underline\{[^$]*\$", line)
    seg = segs[-1] if segs else line
    prev = None
    while seg != prev:
        prev = seg
        seg = re.sub(r"\\underline\{([^{}]*)\}", r"\1", seg)
    return seg.strip()


def part_answer(lines):
    cands = [clean_marks(x) for x in lines]
    cands = [x for x in cands if x.strip()]
    if not cands:
        return ""
    ul = [x for x in cands if "\\underline{" in x]
    if ul:
        pick = unwrap_underline(ul[-1])
    else:
        th = [x for x in cands if x.lstrip().startswith("\u2234")]
        pick = th[-1] if th else cands[-1]
    pick = re.sub(r"^\s*(?:\u2234|\u2235|Thus,?|Hence,?|So,?|Therefore,?|The answer is)\s*", "", pick).strip()
    m = re.search(r"\b(?:is|are)\s+([^.]+?)\.?$", pick)
    if m and len(pick) > 45:
        pick = m.group(1).strip()
    return pick.strip(" .")


def derive_structured(lines):
    """Final results per sub-part from a marking-table solution; returns (answer, empty part count)."""
    parts = [[None, []]]
    for ln in lines:
        m = re.match(r"^\(([a-h])\)\s*(.*)$", ln)
        if m:
            parts.append([m.group(1), [m.group(2)] if m.group(2) else []])
        else:
            parts[-1][1].append(ln)
    labelled = [(lbl, part_answer(body)) for lbl, body in parts if lbl is not None]
    if labelled:
        empty = sum(1 for _, a in labelled if not a)
        return "\n".join("(%s) %s" % (lbl, a) for lbl, a in labelled if a), empty
    return part_answer(parts[0][1]), 0


def probe_of(text):
    plain = re.sub(r"⟦IMG:[^⟧]*⟧|\[\[IMG:[^\]]*\]\]", " ", text or "")
    plain = re.sub(r"\$[^$]*\$", " ", plain)
    return " ".join(plain.split()[:14])


def loc(module, key, num, probe, pmap, flags):
    e = pmap[key]
    s, t = int(e["start_page"]), int(e["end_page"])
    if s == t:
        return s
    p = c.locate(module, key, num, probe, fallback=-1)
    if not p or p < s or p > t:
        add_flag(flags, "PAGE_UNLOCATED")
        return s
    return p


def add_flag(flags, f):
    if f not in flags:
        flags.append(f)


def raw_pua_flags(raw, flags):
    for ch in raw:
        if "\uE000" <= ch <= "\uF8FF" and ch not in c.PUA_MAP:
            add_flag(flags, "PUA_UNKNOWN")
            return
        if "\u0980" <= ch <= "\u09FF":
            add_flag(flags, "PUA_UNKNOWN")
            return


def build_item(module, it, a_it, s_it, qk, ak, sk, pmap):
    sec, num = it["sec"], it["num"]
    flags = []
    unlettered_ok = module in ("adv_mcq", "cross_mcq") or sec == "MCQ"
    stem_raw, opts = build_question(it["lines"], unlettered_ok)
    raw = " ".join(it["lines"]) + " " + " ".join(s_it["lines"] if s_it else [])
    raw_pua_flags(raw, flags)
    stem, fl = proc_text(stem_raw, False)
    for f in fl:
        add_flag(flags, f)
    page = loc(module, qk, num, probe_of(stem), pmap, flags)

    sol_letter, body = split_sol_header(s_it["lines"]) if s_it else (None, [])
    ans_text = text_block(a_it["lines"]) if a_it else ""

    qtype, correct, answer, options, ans_src = "short_answer", None, "", None, None
    if opts is not None:
        clean_opts = []
        for o in opts:
            t, fl = c.clean(o)
            for f in fl:
                add_flag(flags, f)
            clean_opts.append(t.strip())
        letter = letter_of(ans_text)
        if letter:
            ans_src = "ans"
        elif sol_letter:
            letter, ans_src = sol_letter, "sol"
        if letter and sol_letter and ans_src == "ans" and letter != sol_letter:
            add_flag(flags, "CHOICE_ALIGNMENT_CHECK")
        if letter:
            qtype, correct, answer, options = "single_choice", "ABCD".index(letter) + 1, letter, clean_opts
        else:
            add_flag(flags, "NO_ANSWER_SOURCE")
            stem = (stem + "\n" + "\n".join("%s. %s" % (L, o) for L, o in zip("ABCD", clean_opts))).strip()
    else:
        if module in ("adv_mcq", "cross_mcq"):
            add_flag(flags, "CHOICE_ALIGNMENT_CHECK")
        if a_it and ans_text:
            answer, fl = proc_text(ans_text, False)
            for f in fl:
                add_flag(flags, f)
            ans_src = "ans"
        elif module == "exam_focus" and body:
            derived, empty = derive_structured(body)
            answer, fl = proc_text(derived, False)
            for f in fl:
                add_flag(flags, f)
            ans_src = "sol" if answer else None
            if empty:
                add_flag(flags, "ANSWER_SPLIT_FAIL")
        if answer:
            answer = c.realign(stem, answer)
        else:
            add_flag(flags, "NO_ANSWER_SOURCE")

    analysis = ""
    if body:
        analysis, fl = proc_text(text_block(body), True)
        for f in fl:
            add_flag(flags, f)

    if ans_src == "ans":
        ap = loc(module, ak, num, MCQ_SECTION_PROBE.get(sec, sec), pmap, flags)
    elif analysis or ans_src == "sol":
        ap = loc(module, sk, num, probe_of(analysis), pmap, flags)
    else:
        ap = None

    return {
        "orig": str(num),
        "level": sec,
        "qtype": qtype,
        "stem": stem,
        "options": options,
        "correct": correct,
        "answer": answer,
        "analysis": analysis,
        "page": page,
        "answer_page": ap,
        "flags": flags,
    }


def build_chapter(module, ch, src, pmap, order, titles, report):
    qk = src[(ch, "question")]
    ak = src.get((ch, "answer"))
    sk = src[(ch, "solution")]
    q_items = split_items(lines_of(qk, module), 0)
    a_items = split_items(lines_of(ak, module), 2) if ak else []
    s_items = split_items(lines_of(sk, module), 0)
    a_map = {(x["sec"], x["num"]): x for x in a_items}
    s_map = {(x["sec"], x["num"]): x for x in s_items}
    q_keys = [(x["sec"], x["num"]) for x in q_items]
    tag = "%s %s" % (module, ch)
    for k in q_keys:
        if q_keys.count(k) > 1:
            report.append("%s: duplicate question key %s" % (tag, k))
    for label, mp in (("answer", a_map), ("solution", s_map)):
        for k in mp:
            if k not in q_keys:
                report.append("%s: %s key %s has no question" % (tag, label, k))
        missing = [k for k in q_keys if k not in mp]
        if missing and (label == "solution" or ak):
            report.append("%s: no %s for %s" % (tag, label, missing))
    items = []
    for it in q_items:
        key = (it["sec"], it["num"])
        items.append(build_item(module, it, a_map.get(key), s_map.get(key), qk, ak, sk, pmap))
    title = titles[(CATALOG_SECTION[module], "%02d" % order)]
    return {"leaf_key": ch, "order": order, "title": title, "items": items}


def main():
    titles = catalog_titles()
    report = []
    for module in MODULES:
        chaps = CHAPS_ADD_REV if module == "add_rev" else CHAPS
        src = sources_for(module)
        pmap = c.load_page_map(module)
        leaves = [build_chapter(module, ch, src, pmap, order, titles, report)
                  for order, ch in enumerate(chaps, 1)]
        out = c.write_leaves(module, leaves)
        n_items = sum(len(lf["items"]) for lf in leaves)
        flag_counts = collections.Counter(f for lf in leaves for it in lf["items"] for f in it["flags"])
        empty = [(lf["leaf_key"], it["orig"], it["level"]) for lf in leaves for it in lf["items"] if not it["answer"]]
        print("== %s: leaves=%d items=%d empty_answer=%d -> %s" % (module, len(leaves), n_items, len(empty), out))
        for lf in leaves:
            kinds = collections.Counter(it["qtype"] for it in lf["items"])
            print("   %-6s order=%d items=%-3d %s | %s" % (lf["leaf_key"], lf["order"], len(lf["items"]),
                                                         lf["title"], dict(kinds)))
        print("   flags:", dict(flag_counts))
        if empty:
            print("   empty answers:", empty)
    print("PUA_LOG:", dict(c.PUA_LOG))
    for line in report:
        print("REPORT:", line)


if __name__ == "__main__":
    main()
