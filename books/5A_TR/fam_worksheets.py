# -*- coding: utf-8 -*-
"""5A_TR leaf builder for module `worksheets` (catalog section 08: Basic / Enhanced worksheets).

Each question doc is one leaf. Exercises are split by their numbers; the shared
per-chapter Ans (plain text) and Sol (worked solutions) docs are split per section
by their "Basic Worksheet X.Y" / "Enhanced Worksheet X.Y" headers.
"""
import collections
import json
import os
import re
import sys

sys.path.insert(0, r"D:\com\luti\books\5A_TR")
import common_5a as c  # noqa: E402

MODULE = "worksheets"
HERE = os.path.dirname(os.path.abspath(__file__))
CATALOG_PATH = os.path.join(HERE, "CATALOG.md")
EXPECTED_LEAVES = 52
EXPECTED_PER_TIER = 26

MARK_RE = re.compile(r"(?:^|(?<=[\t \]\u00a0]))(\d{1,2})\.(?=[\t \u00a0]|\[\[|\$|$)")
DRAW_RE = re.compile(r"\[\[DRAWING[^\]]*\]\]")
IMG_RE = re.compile(r"\[\[IMG:[^\]]+\]\]")
RANGE_RE = re.compile(r"\(\s*(\d{1,2})\s*[\u2013\-\u2014]\s*(\d{1,2})\s*\)\.?\s*$")
HDR_RE = re.compile(r"^(Basic|Enhanced) Worksheet\s+(\S.*?)\s*$")
SOL_LINE_RE = re.compile(r"^(?:Solution\b[\s|]*)+$")
NOTE_RE = re.compile(r"^\(In this worksheet")
INSTR_RE = re.compile(
    r"^(?:In each of the following|In each |In questions|Solve the following|Find the unknowns in the following|"
    r"Find the values? of x in the following|Find x in the following|Find \u03b8 in|Find B in|Solve \u25b3)"
)
LABEL_ONLY_RE = re.compile(r"^\(([a-h])\)$")
LABEL_TEXT_RE = re.compile(r"^\(([a-h])\)\s+(\S.*)$")
PUA_RE = re.compile(r"[\uE000-\uF8FF]")
ANS_TAIL_NOISE = re.compile(r"\s*\\\\\s*$")


def load_catalog():
    """(order, title, expected_count) for catalog section 08 (Worksheets).

    The catalog appends a question count such as "（9 题）"; it is not part of the title.
    """
    rows = []
    in_sec = False
    with open(CATALOG_PATH, encoding="utf-8") as f:
        for ln in f:
            if re.match(r"^- 08 ", ln):
                in_sec = True
                continue
            if in_sec and re.match(r"^- \d\d ", ln):
                break
            if in_sec:
                m = re.match(r"^\s+- 08\.(\d\d) (.+?)\s*(?:（(\d+) 题）)?\s*$", ln)
                if m:
                    rows.append((int(m.group(1)), m.group(2).strip(), int(m.group(3)) if m.group(3) else None))
    return rows


def draft_lines(draft):
    """Flatten a draft into (block_index, text) lines. Table rows become tab-joined cells."""
    out = []
    for bi, b in enumerate(draft["blocks"]):
        if b.get("type") == "p":
            for t in (b.get("text") or "").split("\n"):
                out.append((bi, t))
        else:
            for row in b.get("rows") or []:
                cells = [re.sub(r"\s*\n\s*", " ", (x or "")).strip() for x in row]
                cells = [x for x in cells if x]
                if cells:
                    out.append((bi, "\t".join(cells)))
    return out


def drawing_spans(t):
    return [(m.start(), m.end()) for m in DRAW_RE.finditer(t)]


def find_all_markers(lines, li=0, pos=0):
    """Every marker `N.` in lines[li:] from pos, as (line, start, end, num).

    Markers inside [[DRAWING ...]] text boxes (e.g. "Steps: 1. ... 2. ...") are not exercises.
    """
    out = []
    for j in range(li, len(lines)):
        t = lines[j][1]
        st = pos if j == li else 0
        spans = drawing_spans(t)
        for m in MARK_RE.finditer(t, st):
            if any(a <= m.start() < b for a, b in spans):
                continue
            out.append((j, m.start(), m.end(), int(m.group(1))))
    return out


def find_seq(lines, nums, li=0, pos=0):
    """Locate markers for nums in order, skipping numbers that never appear after the last hit."""
    found, missing = [], []
    cur_li, cur_pos = li, pos
    marks = find_all_markers(lines, li, pos)
    for n in nums:
        hit = None
        for h in marks:
            if h[3] != n:
                continue
            if (h[0], h[1]) < (cur_li, cur_pos):
                continue
            hit = h
            break
        if hit is None:
            missing.append(n)
            continue
        found.append(hit)
        cur_li, cur_pos = hit[0], hit[2]
    return found, missing


def is_img_only(s):
    rest = DRAW_RE.sub("", IMG_RE.sub("", s)).strip()
    return bool(IMG_RE.search(s)) and rest == ""


def is_sol_line(tc):
    if SOL_LINE_RE.match(tc.replace("\t", " ").strip()):
        return True
    rest = re.sub(r"Solution", "", tc)
    rest = IMG_RE.sub("", rest)
    rest = re.sub(r"[\s\t]+", "", rest)
    return "Solution" in tc and rest == ""


def is_group_instr(tc):
    if RANGE_RE.search(tc):
        return True
    return bool(INSTR_RE.match(tc))


def strip_range(s):
    return RANGE_RE.sub("", s).strip()


def split_cols(raw):
    parts = [p.strip() for p in re.split(r"\t{2,}", raw)]
    return [p for p in parts if p]


def norm_line(raw):
    """Split a raw line into stem/answer lines with sub-parts (a), (b) on their own lines."""
    s = DRAW_RE.sub("", raw)
    pieces = [p.strip() for p in re.split(r"\t+", s)]
    pieces = [p for p in pieces if p]
    lines = []
    cur = None
    for p in pieces:
        m = LABEL_TEXT_RE.match(p)
        if LABEL_ONLY_RE.match(p) or m:
            if cur is not None:
                lines.append(cur)
            cur = p
            continue
        if cur is None:
            cur = p
        else:
            cur = cur + " " + p
    if cur is not None and cur.strip():
        lines.append(cur.strip())
    return [re.sub(r"\s{2,}", " ", x) for x in lines if x]


def join_lines(raw_parts):
    out = []
    for raw in raw_parts:
        out.extend(norm_line(raw))
    return "\n".join(x for x in out if x.strip())


def chain_from(L, first):
    """Exercise chain 1,2,3,... starting at marker `first` = (line, start, end, 1)."""
    found = [first]
    n = 2
    cur_li, cur_pos = first[0], first[2]
    while True:
        hit = None
        for h in find_all_markers(L, cur_li, cur_pos):
            if h[3] == n:
                hit = h
                break
        if hit is None:
            break
        found.append(hit)
        cur_li, cur_pos = hit[0], hit[2]
        n += 1
    return found, cur_li, cur_pos, n


def build_question(draft, nums_hint=None):
    """Split a question doc into exercises. Returns dict with items and diagnostics."""
    L = draft_lines(draft)
    ones = find_all_markers(L, 0, 0)
    ones = [h for h in ones if h[3] == 1]
    if not ones:
        raise ValueError("no exercise 1 marker in " + draft["key"])
    best = None
    for h in reversed(ones):
        found_c, cur_li, cur_pos, n_next = chain_from(L, h)
        if len(found_c) >= 2 or h is ones[0]:
            best = (found_c, cur_li, cur_pos, n_next)
            break
    if best is None:
        best = chain_from(L, ones[-1])
    found, cur_li, cur_pos, n = best
    start = found[0][0]
    gap_after = [h[3] for h in find_all_markers(L, cur_li, cur_pos) if h[3] > n]

    notes, pre_instr = [], []
    j = start - 1
    while j >= 0:
        tc = DRAW_RE.sub("", L[j][1]).strip()
        if tc == "":
            j -= 1
            continue
        if NOTE_RE.match(tc):
            notes.insert(0, tc)
        elif is_group_instr(tc):
            pre_instr.insert(0, tc)
        else:
            break
        j -= 1

    by_line = collections.defaultdict(list)
    for h in found:
        by_line[h[0]].append(h)

    items = collections.OrderedDict()
    ranges = []
    pending_instr = []
    for tc in pre_instr:
        rm = RANGE_RE.search(tc)
        if rm:
            ranges.append((int(rm.group(1)), int(rm.group(2)), strip_range(tc)))
        else:
            pending_instr.append(tc)
    pending_pre = []
    row = []
    flags_by_item = collections.defaultdict(list)
    dropped = []

    for li in range(start, len(L)):
        t = L[li][1]
        if li in by_line:
            ms = by_line[li]
            lead = t[:ms[0][1]]
            lead_c = DRAW_RE.sub("", lead).strip()
            if lead_c and not is_img_only(lead_c) and row:
                row[-1]["body"].append(lead_c)
            new_row = []
            for k, (_, _, pe, n) in enumerate(ms):
                end = ms[k + 1][1] if k + 1 < len(ms) else len(t)
                seg = t[pe:end]
                it = {"n": n, "pre": [], "body": [], "closed": False, "labels": set(), "instr": []}
                if k == 0:
                    if lead_c and is_img_only(lead_c):
                        it["pre"].append(lead_c)
                    it["pre"] = pending_pre + it["pre"]
                    pending_pre = []
                    it["instr"] = list(pending_instr)
                    pending_instr = []
                if seg.strip():
                    it["body"].append(seg)
                items[n] = it
                new_row.append(it)
            row = new_row
            continue
        tc = DRAW_RE.sub("", t).strip()
        if tc == "" or not row:
            continue
        if is_sol_line(tc):
            for im in IMG_RE.findall(tc):
                row[0]["body"].append(im)
            for it in row:
                it["closed"] = True
            continue
        if NOTE_RE.match(tc):
            notes.append(tc)
            continue
        if is_group_instr(tc):
            rm = RANGE_RE.search(tc)
            if rm:
                ranges.append((int(rm.group(1)), int(rm.group(2)), strip_range(tc)))
            else:
                pending_instr.append(tc)
            continue
        if is_img_only(tc):
            if row[0]["closed"]:
                pending_pre.append(tc)
            else:
                row[0]["body"].append(tc)
            continue
        if row[0]["closed"]:
            mm = LABEL_TEXT_RE.match(tc)
            if mm and mm.group(1) not in row[0]["labels"]:
                row[0]["closed"] = False
                row[0]["body"].append(tc)
                row[0]["labels"].add(mm.group(1))
            else:
                dropped.append((row[0]["n"], tc))
            continue
        if len(row) >= 2:
            parts = split_cols(t)
            if len(parts) == len(row):
                for it, part in zip(row, parts):
                    it["body"].append(part)
            else:
                row[0]["body"].append(parts[0] if parts else tc)
                flags_by_item[row[0]["n"]].append("COLUMN_SPLIT_CHECK")
        else:
            row[0]["body"].append(t)
        for it in row:
            for ln in it["body"][-1:]:
                mm = LABEL_TEXT_RE.match(ln.strip()) or LABEL_ONLY_RE.match(ln.strip())
                if mm:
                    it["labels"].add(mm.group(1))
    return {
        "start_line": start,
        "found": found,
        "K": len(found),
        "gap_after": gap_after,
        "notes": notes,
        "ranges": ranges,
        "items": items,
        "dropped": dropped,
        "flags": flags_by_item,
        "pending_left": pending_instr,
    }


def stem_for(item, q, n):
    raw = []
    for note in q["notes"]:
        raw.append(note)
    for a, b, txt in q["ranges"]:
        if a <= n <= b:
            raw.append(txt)
    raw.extend(item["instr"])
    raw.extend(item["pre"])
    raw.extend(item["body"])
    return join_lines(raw)


def collect_sections(lines):
    """Split Ans/Sol lines into {code: [(bi, text), ...]} using the worksheet headers."""
    secs = collections.OrderedDict()
    cur = None
    for bi, t in lines:
        m = HDR_RE.match(t.strip())
        if m:
            code = norm_code(m.group(2))
            cur = secs.setdefault(code, [])
            continue
        if cur is not None:
            cur.append((bi, t))
    return secs


def norm_code(raw):
    s = raw.replace("&", "").replace(" ", "").strip()
    return s


def split_sections_items(sec_lines, nums):
    """Items of one Ans/Sol section as {num: raw_parts}, plus missing and extra numbers."""
    found, missing = find_seq(sec_lines, nums)
    out = {}
    for k, (li, _, pe, n) in enumerate(found):
        if k + 1 < len(found):
            nli, nps, _, _ = found[k + 1]
        else:
            nli, nps = len(sec_lines) - 1, None
        parts = []
        for j in range(li, nli + 1):
            t = sec_lines[j][1]
            lo = pe if j == li else 0
            hi = nps if (j == nli and nps is not None) else len(t)
            parts.append(t[lo:hi])
        out[n] = [p for p in parts if p.strip()]
    seen = {h[3] for h in find_all_markers(sec_lines)}
    extra = sorted(x for x in seen if x not in nums)
    return out, missing, extra


EMPTY_ARRAY_RE = re.compile(r"\$?\s*\\begin\{array\}\{[a-z ]*\}[\s\\]*\\end\{array\}\s*\$?")
EMB_RE = re.compile(r"\$?__EMB_\d+__\$?")


def tidy_analysis(text):
    """Drop MathType placeholders that carry no content (empty arrays, EMB markers)."""
    t = EMPTY_ARRAY_RE.sub(" ", text or "")
    t = EMB_RE.sub("", t)
    t = re.sub(r"[ \t]{2,}", " ", t)
    t = re.sub(r"\n[ \t]+", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def probe_text(text, k=6):
    """About k distinctive words (math removed) for page location."""
    t = re.sub(r"\$[^$]*\$", " ", text or "")
    t = re.sub(r"⟦IMG:[^⟧]*⟧|\[\[IMG:[^\]]*\]\]", " ", t)
    words = [w.lower() for w in re.findall(r"[A-Za-z]{3,}", t)]
    return " ".join(words[:k])


def norm_page_text(s):
    return " ".join(re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).split())


class Pager:
    """Physical page lookup inside one source doc, verified against the merged PDF text."""

    def __init__(self, key):
        self.key = key
        pm = c.load_page_map(MODULE)[key]
        self.start = int(pm["start_page"])
        self.end = int(pm["end_page"])
        self.pages = c.page_index(MODULE)["norm_pages"]

    def _score(self, page, words):
        toks = set(self.pages.get(page, "").split())
        return sum(1 for w in words if w in toks)

    def find(self, qn, probe, header=None):
        """Return (page, verified). Probe words are matched by coverage on each page."""
        words = [w for w in norm_page_text(probe).split() if len(w) >= 3][:6]
        need = max(1, min(len(words), (len(words) * 3 + 4) // 5)) if words else 0
        if words:
            page = c.locate(MODULE, self.key, qn, probe)
            if page and self._score(page, words) >= need:
                return page, True
            best = None
            for p in range(self.start, self.end + 1):
                sc = self._score(p, words)
                if sc >= need and (best is None or sc > best[0]):
                    best = (sc, p)
            if best is not None:
                return best[1], True
        if header:
            hn = norm_page_text(header)
            for p in range(self.start, self.end + 1):
                if hn and hn in self.pages.get(p, ""):
                    return p, True
        return None, False


def sec_header_text(tier, code):
    return f"{tier} Worksheet {code}"


def tier_chapter(label):
    m = re.search(r"(Basic|Enhanced)WS_(5A0\d)_", label)
    return (m.group(1), m.group(2)) if m else (None, None)


def build_all():
    cat = load_catalog()
    sources = [s for s in c.load_sources() if s.get("module") == MODULE]
    by_title = {}
    for s in sources:
        if s["role"] == "question":
            by_title[s["leaf_title"]] = s
    docs = {}
    for s in sources:
        if s["role"] in ("answer", "solution"):
            tier, chap = tier_chapter(s["label"])
            docs[(tier, chap, s["role"])] = s
    sec_cache = {}
    leaves = []
    report = {"issues": [], "pua": None}
    for order, title, _cnt in cat:
        s = by_title.get(title)
        if s is None:
            raise RuntimeError("no question source for catalog title: " + title)
        tier, chap = tier_chapter(s["label"])
        d = c.load_draft(s["key"])
        q = build_question(d)
        nums = list(q["items"].keys())
        m_code = re.search(r"· (\d\.\d[A-C]*)", title)
        code = m_code.group(1)
        leaf_key = s["label"].replace("HKDSE_MIA_3E_", "")
        ans_src = docs[(tier, chap, "answer")]
        sol_src = docs[(tier, chap, "solution")]
        ck = (tier, chap)
        if ck not in sec_cache:
            ad = c.load_draft(ans_src["key"])
            sd = c.load_draft(sol_src["key"])
            sec_cache[ck] = {
                "ans": collect_sections(draft_lines(ad)),
                "sol": collect_sections(draft_lines(sd)),
            }
        ans_secs = sec_cache[ck]["ans"]
        sol_secs = sec_cache[ck]["sol"]
        ans_lines = ans_secs.get(code, [])
        sol_lines = sol_secs.get(code, [])
        ans_items, ans_missing, ans_extra = split_sections_items(ans_lines, nums)
        sol_items, sol_missing, sol_extra = split_sections_items(sol_lines, nums)
        qp = Pager(s["key"])
        ap = Pager(ans_src["key"])
        sp = Pager(sol_src["key"])
        items = []
        for n in nums:
            it = q["items"][n]
            stem_raw = stem_for(it, q, n)
            stem_txt, f_stem = c.clean(stem_raw)
            stem_txt = c.strip_marks(stem_txt, is_analysis=False)
            ans_raw = join_lines(ans_items.get(n, []))
            ans_txt, f_ans = c.clean(ans_raw)
            ans_txt = c.strip_marks(ans_txt, is_analysis=False)
            sol_raw = join_lines(sol_items.get(n, []))
            sol_txt, f_sol = c.clean(tidy_analysis(sol_raw))
            sol_txt = tidy_analysis(c.strip_marks(sol_txt, is_analysis=True))
            if ans_txt:
                ans_txt = c.realign(stem_txt, ans_txt)
            flags = []
            for f in f_stem + f_ans + f_sol:
                if f not in flags:
                    flags.append(f)
            raw_all = stem_raw + " " + " ".join(ans_items.get(n, [])) + " " + " ".join(sol_items.get(n, []))
            unknown_pua = sorted(set(PUA_RE.findall(raw_all)) - set(c.PUA_MAP))
            if unknown_pua:
                flags.append("PUA_UNKNOWN")
            if not ans_txt:
                flags.append("NO_ANSWER_SOURCE")
            if n in ans_missing or n in sol_missing:
                flags.append("COUNT_MISMATCH")
            stem_labels = re.findall(r"(?m)^\(([a-h])\) ", stem_txt)
            ans_labels = re.findall(r"(?m)^\(([a-h])\) ", ans_txt)
            if stem_labels and ans_txt and stem_labels != ans_labels:
                flags.append("ANSWER_SPLIT_FAIL")
            own_txt, _ = c.clean(join_lines(it["body"]) or join_lines(it["pre"]) or stem_raw)
            qpage, ok_q = qp.find(n, probe_text(own_txt) or probe_text(stem_txt), None)
            if qpage is None:
                qpage = qp.start
                flags.append("PAGE_UNLOCATED")
            ans_page = None
            if ans_txt:
                ap_hdr = sec_header_text(tier, code)
                ans_page, ok_a = ap.find(n, probe_text(ans_txt), ap_hdr)
                if ans_page is None:
                    ans_page = ap.start
                    flags.append("PAGE_UNLOCATED")
            sol_page = None
            if sol_txt:
                sp_hdr = sec_header_text(tier, code)
                sol_page, ok_s = sp.find(n, probe_text(sol_txt), sp_hdr)
                if sol_page is None:
                    sol_page = sp.start
                    if "PAGE_UNLOCATED" not in flags:
                        flags.append("PAGE_UNLOCATED")
            answer_page = ans_page if ans_txt else sol_page
            items.append({
                "orig": str(n),
                "level": tier,
                "qtype": "short_answer",
                "stem": stem_txt,
                "options": None,
                "correct": None,
                "answer": ans_txt,
                "analysis": sol_txt,
                "page": int(qpage),
                "answer_page": int(answer_page) if answer_page else None,
                "flags": flags,
            })
        leaves.append({
            "leaf_key": leaf_key,
            "order": order,
            "title": title,
            "items": items,
            "_meta": {
                "question_doc": s["key"],
                "answer_doc": ans_src["key"],
                "solution_doc": sol_src["key"],
                "section": code,
                "K": q["K"],
                "missing_ans": ans_missing,
                "missing_sol": sol_missing,
                "extra_ans": ans_extra,
                "extra_sol": sol_extra,
            },
        })
    return leaves


def main():
    leaves = build_all()
    out_leaves = [{k: v for k, v in lf.items() if k != "_meta"} for lf in leaves]
    if len(out_leaves) != EXPECTED_LEAVES:
        raise SystemExit("leaf count %d != %d" % (len(out_leaves), EXPECTED_LEAVES))
    out = c.write_leaves(MODULE, out_leaves)
    n_items = sum(len(lf["items"]) for lf in out_leaves)
    empty = sum(1 for lf in out_leaves for it in lf["items"] if not it["answer"])
    fl = collections.Counter(f for lf in out_leaves for it in lf["items"] for f in it["flags"])
    print("wrote", out)
    print("leaves", len(out_leaves), "items", n_items, "empty_answer", empty)
    print("flags", dict(fl))
    print("PUA_LOG", dict(c.PUA_LOG))
    return leaves


if __name__ == "__main__":
    main()
