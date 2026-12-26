# -*- coding: utf-8 -*-
"""
Structured DOCX-Draft Parser for `5B_TR` (培生 高中數學與生活【教师资源 英文版】 5B).

Reuses battle-tested formula cleanup / KaTeX safety / logical image widths from
`scripts/parse_1b_tr.py` and Pearson MIA module parsers from `scripts/parse_4a_tr.py`,
with 5B-specific upgrades:
  - Double-digit chapter codes (Chapters 7-11, e.g. 10.1, 11.6) across all regexes.
  - Full Symbol/Wingdings PUA mapping (∩ ∪ Γ μ σ △ ✓ ✗ ∅ ∈ ∉ ⊂ ♣ ♦ ♥ ♠).
  - Question Bank (QBW): splits Level 1/2 by verified § section (merging §9.4 & §9.5),
    and places Level 3 Questions & Multiple Choice Questions in dedicated chapter leaves (29 leaves).
  - Continuous Assessment Kit & Final Exams: strips mark tokens (2A/1A) before detecting
    MCQ letters; prefers exact 1-to-1 qnum pairing when marking qnums align cleanly.
  - Additional Revision: MCQ section supports both continuous qnum and 1-based MCQ index.
  - Basic & Enhanced Worksheets: skips Key Points summary tables; handles merged `9.4 & 9.5`.
  - Lesson Worksheets: multiline `re.S` + dotless number support in Ans parser; handles
    standalone paragraph `Let's Try` blocks outside tables; splits numbered `Let's Check` items.
  - Remedial Worksheets: column-aligned multi-row table pairing (fixes KS4_179/KS4_180).
  - Decorative icon MD5 blacklist (EYA badge).
"""
import collections
import hashlib
import json
import os
import re
import shutil
import sys
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import fitz
import parse_1a_tr as base
import parse_1b_tr as p1b
import parse_4a_tr as p4a
from weixue_builder import ChapterBuilder, register_book_manifest, split_parts

BOOK_ID = "5B_TR"
BOOK_NAME = "培生 高中數學與生活【教师资源 英文版】 5B"
WS_DIR = os.path.join(ROOT, "workspaces", BOOK_ID)
DRAFT_DIR = os.path.join(WS_DIR, "docx_draft")
RAW_MEDIA_DIR = os.path.join(DRAFT_DIR, "raw_media")
MANIFEST_PATH = os.path.join(ROOT, "books", BOOK_ID, "sources.json")

for _m in (base, p1b, p4a):
    _m.BOOK_ID = BOOK_ID
    _m.BOOK_NAME = BOOK_NAME
    _m.WS_DIR = WS_DIR
    _m.DRAFT_DIR = DRAFT_DIR
    _m.RAW_MEDIA_DIR = RAW_MEDIA_DIR
    _m.MANIFEST_PATH = MANIFEST_PATH

# Verified 5B Question Bank leaves (29 clean leaves across Chapters 7-11)
QB_LEAVES = [
    ("7.1", "7.1 Equations of Circles"),
    ("7.2", "7.2 More about Equations of Circles"),
    ("7.3", "7.3 Intersection of a Straight Line and a Circle"),
    ("Ch7_L3", "Chapter 7 Level 3 Questions"),
    ("Ch7_MCQ", "Chapter 7 Multiple Choice Questions"),
    ("8.2", "8.2 Sketch and Description of a Locus"),
    ("8.3", "8.3 Algebraic Equation of a Locus"),
    ("Ch8_L3", "Chapter 8 Level 3 Questions"),
    ("Ch8_MCQ", "Chapter 8 Multiple Choice Questions"),
    ("9.2", "9.2 Range and Inter-quartile Range"),
    ("9.3", "9.3 Box-and-Whisker Diagram"),
    ("9.4&9.5", "9.4 & 9.5 Standard Deviation & Comparing Dispersions"),
    ("9.6", "9.6 Applications of Standard Deviation"),
    ("9.7", "9.7 Effects of Data Change on Measures of Dispersion"),
    ("Ch9_L3", "Chapter 9 Level 3 Questions"),
    ("Ch9_MCQ", "Chapter 9 Multiple Choice Questions"),
    ("10.1", "10.1 Basic Principles of Counting"),
    ("10.2", "10.2 Permutation"),
    ("10.3", "10.3 Combination"),
    ("Ch10_L3", "Chapter 10 Level 3 Questions"),
    ("Ch10_MCQ", "Chapter 10 Multiple Choice Questions"),
    ("11.1", "11.1 Set Language"),
    ("11.2", "11.2 Using Set Language in Probability"),
    ("11.3", "11.3 Addition Law of Probability"),
    ("11.4", "11.4 Multiplication Law for Independent Events"),
    ("11.5", "11.5 Conditional Probability & Dependent Events"),
    ("11.6", "11.6 Using Permutation & Combination in Probability"),
    ("Ch11_L3", "Chapter 11 Level 3 Questions"),
    ("Ch11_MCQ", "Chapter 11 Multiple Choice Questions"),
]
QB_SEC_TITLES = dict(QB_LEAVES)
QB_SEC_ORDER = [k for k, _ in QB_LEAVES]

# Visually audited decorative icon MD5 blacklist:
# - fee3c18ad828ffa80a379bf21f288bc3: dashed "EYA" (Explain Your Answer) badge
# - 406cc20db2536978b5d5e60c9029d66e: cartoon winking girl avatar (LessonWS Further Practice)
DECORATIVE_MD5_BLACKLIST: set[str] = {
    "fee3c18ad828ffa80a379bf21f288bc3",
    "406cc20db2536978b5d5e60c9029d66e",
}

_RAW_MD5_CACHE: dict[str, str] = {}


def _raw_md5(raw_fn: str) -> str:
    if raw_fn not in _RAW_MD5_CACHE:
        p = os.path.join(RAW_MEDIA_DIR, raw_fn)
        if os.path.exists(p):
            h = hashlib.md5()
            with open(p, "rb") as f:
                h.update(f.read())
            _RAW_MD5_CACHE[raw_fn] = h.hexdigest()
        else:
            _RAW_MD5_CACHE[raw_fn] = ""
    return _RAW_MD5_CACHE[raw_fn]


def _is_decorative(raw_fn: str) -> bool:
    if not DECORATIVE_MD5_BLACKLIST:
        return False
    return _raw_md5(raw_fn) in DECORATIVE_MD5_BLACKLIST


# Extend CUSTOM_SKIP_RE for 5B chapter titles & headers
p4a.CUSTOM_SKIP_RE = re.compile(
    r"^(?:name:|class:|date:|time allowed|instructions?:|general instructions|total marks|"
    r"answer all|unless otherwise|this paper consists|there are \d+ questions|"
    r"the diagrams in this paper|\(write your answers|for questions \d+\s*[–-]|~.*~$|\*+\s*$|"
    r"s\d+\s+(?:first|second|final)\s*(?:term)?\s*exam|mathematics\s*\(paper|section quiz|"
    r"chapter\s+\d+\s*[–-]\s*test|"
    r"objectives?:|key points|remedial worksheet|do you remember|"
    r"advanced\s*$|mcq training|exam[-\s]type questions|paper\s+(?:i{1,3}|ii|1|2)\s*$|"
    r"suggested solutions|answers?\s*\(?(?:basic|enhanced)\)?\s*:?$|solutions?\s*\(?(?:basic|enhanced)\)?\s*:?$|"
    r"basic worksheet\s+\d{1,2}\.\d(?:\s*&\s*\d{1,2}\.\d)?\s*$|"
    r"enhanced worksheet\s+\d{1,2}\.\d(?:\s*&\s*\d{1,2}\.\d)?\s*$|"
    r"lesson worksheet\s+\d{1,2}\.\d\s*$|"
    r"^\d{1,2}\s+(?:equations of circles|locus|measures of dispersion|permutation and combination|more about probability)\s*$)",
    re.I,
)

PUA_MAP = [
    ("\uf07e", "∼"), ("\uf0a2", "'"), ("\u2032", "'"), ("\u2033", "''"),
    ("\uf0ae", "→"), ("\uf0e8", "⇒"), ("\uf0b0", "°"),
    ("\uf0d0", "∠"), ("\uf044", "△"), ("\uf072", "△"), ("\uf05c", "∴"), ("\uf027", "'"),
    ("\uf02d", "-"), ("\uf03d", "="), ("\uf0b4", "×"), ("\uf0b8", "÷"),
    ("\uf0bb", "≈"), ("\uf040", "≅"), ("\uf05e", "⊥"), ("\uf02f", "/"),
    ("\uf050", "✓"), ("\uf0fc", "✓"), ("\uf04f", "✗"), ("\uf0fb", "✗"),
    ("\uf047", "Γ"), ("\uf0c7", "∩"), ("\uf0c8", "∪"),
    ("\uf06d", "μ"), ("\uf073", "σ"), ("\uf066", "∅"),
    ("\uf0ce", "∈"), ("\uf0cf", "∉"), ("\uf0cc", "⊂"),
    ("\uf0a7", "♣"), ("\uf0a8", "♦"), ("\uf0a9", "♥"), ("\uf0aa", "♠"),
    ("\uf04b", "…"), ("\uf0bc", "…"), ("\uf063", "□"), ("\uf0b7", "•"),
    ("\uf0ad", ""), ("\uf06c", "•"), ("\uf083", "Note:"), ("\uf081", "1"),
    ("\uf041", ""), ("\uf02c", ","),
    ("\uf030", "0"), ("\uf031", "1"), ("\uf032", "2"), ("\uf033", "3"), ("\uf034", "4"),
    ("\uf035", "5"), ("\uf036", "6"), ("\uf037", "7"), ("\uf038", "8"), ("\uf039", "9"),
    ("\uf080", "⊙"), ("\uf0ba", "≡"),
]


def _normalize_5b_raw(s: str) -> str:
    if not s:
        return ""
    for a, b in PUA_MAP:
        if a in s:
            s = s.replace(a, b)
    s = re.sub(
        r"\$\s*([A-Za-z0-9'’ ]{1,8}?)\s*⌢\s*\$\s*\[\[CHECK\]\]",
        lambda m: rf"$\overset{{\frown}}{{{m.group(1).strip()}}}$",
        s,
    )

    def _sys_fix(m):
        inner = re.sub(r"(?<!\\)%", r"\\%", m.group(1).strip())
        return rf"$$\begin{{cases}} {inner} \end{{cases}}$$"

    s = re.sub(r"\$([^$\n]*?\\\\[^$\n]*?)\{\s*\$\s*\[\[CHECK\]\]", _sys_fix, s)
    s = re.sub(r"\$\s*\[\[CHECK\]\]", "$", s)
    s = re.sub(r"([A-Za-z0-9)\]])[-–−]\$\^\{([^{}]+)\}\$", r"\1$^{-\2}$", s)
    s = re.sub(r"(?<=[A-Za-z0-9)\]])\s*[-–−]\s*\$\^\{([^{}]+)\}\$", r"$^{-\1}$", s)
    s = re.sub(r"__EMB_\d+__", "[formula]", s)
    return s


def _escape_pct_in_math(txt: str) -> str:
    """Ensure every % inside inline/block $...$ math is escaped as \\%."""
    if "%" not in txt or "$" not in txt:
        return txt
    # Protect escaped currency \$
    PH = "\x00CUR\x00"
    s = txt.replace("\\$", PH)
    out = []
    i = 0
    n = len(s)
    while i < n:
        if s[i] == "$":
            delim = "$$" if (i + 1 < n and s[i + 1] == "$") else "$"
            j = s.find(delim, i + len(delim))
            if j != -1:
                inner = re.sub(r"(?<!\\)%", r"\\%", s[i + len(delim):j])
                out.append(delim + inner + delim)
                i = j + len(delim)
                continue
        out.append(s[i])
        i += 1
    return "".join(out).replace(PH, "\\$")


def clean_text_5b(s: str, strip_underline: bool = False) -> tuple[str, list[str], bool]:
    s = _normalize_5b_raw(s)
    _has_check = ("[[CHECK]]" in s) or ("[[EQ_CHECK" in s)
    txt, imgs, has_drw = p1b.clean_text_1b(s)
    imgs = [im for im in imgs if not _is_decorative(im)]
    while re.search(r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$", txt):
        txt = re.sub(
            r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$",
            lambda m: f"$^{{{m.group(1)}{m.group(2).replace('–','-').replace('−','-')}{m.group(3)}}}$",
            txt,
        )
    txt = re.sub(r"(\d)\s+°", r"\1°", txt)
    if strip_underline:
        while r"\underline{" in txt:
            nxt = re.sub(r"\\underline\{([^{}]*)\}", r"\1", txt)
            if nxt == txt:
                break
            txt = nxt
    txt = _escape_pct_in_math(txt)
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    if _has_check and "[[CHECK]]" not in txt:
        txt = (txt + " [[CHECK]]").strip()
    return txt, imgs, has_drw


# Override _expand_numbered_tables & group-header unwrapping for 5B
def _unwrap_drawing_group_headers(blocks: list[dict]) -> list[dict]:
    """Promote [[DRAWING Multiple Choice Questions]] / [[DRAWING Level N]] text boxes
    to plain group-header lines so group_headers matching never misses Add_Rev MCQs."""
    out = []
    for blk in blocks:
        if blk.get("type") == "p":
            t = blk.get("text", "")
            m_hdr = re.search(r"\[\[DRAWING\s+(Multiple\s+Choice\s+Questions|Level\s+\d)\s*\]\]", t, re.I)
            if m_hdr:
                rest = re.sub(r"\[\[DRAWING\s+(?:Multiple\s+Choice\s+Questions|Level\s+\d)\s*\]\]", "", t, flags=re.I).strip()
                out.append({"type": "p", "text": m_hdr.group(1).strip()})
                if rest:
                    out.append({**blk, "text": rest})
                continue
        out.append(blk)
    return out


def _expand_numbered_tables_5b(blocks: list[dict]) -> list[dict]:
    blocks = _unwrap_drawing_group_headers(blocks)
    out = []
    prev_mt = ""
    for blk in blocks:
        if blk.get("type") == "tbl":
            if re.match(r"^(?:Key\s+Points|Objectives?:)\b", prev_mt, re.I):
                continue
            lines = [ln.strip() for row in (blk.get("rows") or []) for cell in row
                     for ln in (cell or "").split("\n") if ln.strip()]
            flat_low = " ".join(lines).lower()
            if "ungrouped data:" in flat_low and "range =" in flat_low:
                continue
            numbered = [ln for ln in lines if p4a.Q_START_RE.match(ln)]
            if len(numbered) >= 2:
                for ln in lines:
                    out.append({"type": "p", "text": ln})
                continue
        else:
            mt = p4a.match_text_of(blk.get("text", ""))
            if mt:
                prev_mt = mt
        out.append(blk)
    return out


def _parse_numbered_stems_5b(blocks: list[dict], group_headers=None) -> list[dict]:
    blocks = _unwrap_drawing_group_headers(blocks)
    # 1. Strip genuine Objectives numbered bullets ONLY when directly following an "Objectives:" line
    #    (never drop real Q1/Q2 starting with "1. Find..." or "2. Determine..." in Add_Rev/Quizzes!).
    stripped_obj = []
    in_objectives = False
    for blk in blocks:
        if blk.get("type") == "p":
            mt = p4a.match_text_of(blk.get("text", ""))
            if re.match(r"^Objectives?:", mt, re.I):
                in_objectives = True
                continue
            if in_objectives:
                if re.match(r"^\d{1,2}\.\s+", mt) and "$" not in mt and "(" not in mt:
                    continue
                elif not mt:
                    continue
                else:
                    in_objectives = False
        else:
            in_objectives = False
        stripped_obj.append(blk)
    blocks = stripped_obj

    # 2. Strip Key Points concept summaries before real questions in Basic/Enhanced Worksheets.
    kp_idx = None
    for idx, blk in enumerate(blocks[:25]):
        if blk.get("type") == "p" and re.match(r"^Key\s+Points\s*$", p4a.match_text_of(blk.get("text", "")), re.I):
            kp_idx = idx
            break
    if kp_idx is not None:
        ones = []
        for idx in range(kp_idx + 1, min(len(blocks), kp_idx + 40)):
            b = blocks[idx]
            if b.get("type") == "p":
                mt = p4a.match_text_of(b.get("text", ""))
                if re.match(r"^1\.\s+", mt):
                    ones.append(idx)
        if len(ones) >= 2:
            blocks = blocks[:kp_idx] + blocks[ones[1]:]

    # 3. Clean stem parser without parse_4a_tr's over-broad Q1/Q2 verb skipper.
    blocks = p4a._expand_mcq_group_tables(blocks, group_headers)
    blocks = p4a._expand_numbered_tables(blocks)
    pre = p1b._preprocess_blocks_for_parse(p4a.strip_nf_blocks(blocks))
    pre = p4a._split_two_col_paras(pre)
    items = []
    cur = None
    last_qn = 0
    group = "main"
    group_changed = False
    active_instr = None
    pending = []

    def flush():
        nonlocal cur
        if cur and (cur["stem_lines"] or cur["opts"]):
            items.append(cur)
        cur = None

    for blk in pre:
        if blk.get("type") == "tbl":
            if cur is not None:
                tt = p4a._table_text(blk)
                if tt.strip():
                    cur["stem_lines"].append(tt)
            continue
        raw = blk.get("text", "")
        mt = p4a.match_text_of(raw)
        if not mt:
            if p4a.TAG_RE.search(raw):
                if cur is not None and not cur["opts"]:
                    cur["stem_lines"].append(raw.strip())
                    cur["has_drawing"] = True
                elif cur is not None and cur["opts"]:
                    pending.append(raw.strip())
                elif items:
                    pending.append(raw.strip())
            continue
        if group_headers:
            handled = False
            for rx, gname in group_headers:
                m_g = re.match(rx, mt)
                if m_g:
                    group = gname(m_g) if callable(gname) else gname
                    group_changed = True
                    handled = True
                    break
            if handled:
                continue
        if p4a.CUSTOM_SKIP_RE.match(mt) or base.HEADER_SKIP_RE.match(mt):
            continue
        if re.match(r"^(?:Solution\s*){1,2}$", mt, re.I):
            continue
        if re.match(r"^(?:End\s+of|~\s*End|END\s*$)", mt, re.I):
            continue
        m_instr = p4a.INSTR_RANGE_RE.match(mt)
        if m_instr and len(m_instr.group(1)) >= 12 and not p4a.Q_START_RE.match(mt):
            active_instr = (mt, int(m_instr.group(2)), int(m_instr.group(3)))
            continue
        first_line = mt.split("\n")[0]
        m_q = p4a.Q_START_RE.match(first_line)
        m_bare = None if m_q else re.match(r"^(\d{1,3})\.\s*$", first_line)
        if m_q or m_bare:
            qn = int((m_q or m_bare).group(1))
            accept = (
                cur is None
                or qn == last_qn + 1
                or group_changed
                or (qn == 1 and last_qn >= 3)
            )
            if accept:
                flush()
                seed_lines = []
                if active_instr and active_instr[1] <= qn <= active_instr[2]:
                    seed_lines.append(active_instr[0])
                seed_lines.extend(pending)
                pending = []
                rest = m_q.group(2).strip() if m_q else ""
                tags = "".join(re.findall(r"\[\[(?:IMG|DRAWING)[^\]]*\]\]", raw))
                seed_lines.append((tags + rest).strip() if tags and "[[DRAWING]]" != tags.strip() else rest)
                for extra in mt.split("\n")[1:]:
                    if extra.strip():
                        seed_lines.append(extra.strip())
                cur = {
                    "orig_qnum": qn,
                    "group": group,
                    "stem_lines": seed_lines,
                    "opts": {},
                    "has_drawing": bool(blk.get("_orig_has_drawing")) or ("[[DRAWING" in raw and tags.strip() not in ("", "[[DRAWING]]")),
                }
                last_qn = qn
                group_changed = False
                continue
        if cur is None:
            continue
        if blk.get("_orig_has_drawing"):
            cur["has_drawing"] = True
        stripped = re.sub(r"^\[\[DRAWING\]\]\s*", "", raw.strip())
        m_opt = p4a.OPT_LINE_RE.match(stripped)
        if m_opt and (not cur["opts"] or m_opt.group(1) not in cur["opts"] or len(cur["opts"]) < 4):
            cur["opts"][m_opt.group(1)] = m_opt.group(2).strip()
        else:
            in_opts = p1b.parse_inline_options_1b(raw)
            if in_opts and not cur["opts"]:
                for lbl, val in in_opts:
                    cur["opts"][lbl] = val
            else:
                cur["stem_lines"].append(raw.strip())
    flush()
    return items


def _parse_numbered_map_5b(blocks: list[dict], group_headers=None) -> dict:
    """Support marking/solution tables whose first cell starts a new question number (e.g. '3.')."""
    expanded = []
    for blk in blocks:
        if blk.get("type") == "tbl":
            rows = blk.get("rows") or []
            if rows and rows[0]:
                c0 = p4a.match_text_of(rows[0][0] or "").strip()
                m_q = re.match(r"^(\d{1,3})\.$", c0)
                if m_q:
                    rest_row = [c for c in rows[0][1:] if (c or "").strip()]
                    expanded.append({"type": "p", "text": f"{m_q.group(1)}.\t" + " | ".join(rest_row)})
                    if len(rows) > 1:
                        expanded.append({"type": "tbl", "rows": rows[1:]})
                    continue
        expanded.append(blk)
    return _orig_parse_numbered_map(expanded, group_headers=group_headers)


_orig_parse_numbered_stems = p4a.parse_numbered_stems
_orig_parse_numbered_map = p4a.parse_numbered_map

# Monkey-patch p4a helpers so shared functions use 5B logic
p4a._normalize_4a_raw = _normalize_5b_raw
p4a.clean_text_4a = clean_text_5b
p4a._expand_numbered_tables = _expand_numbered_tables_5b
p4a.parse_numbered_stems = _parse_numbered_stems_5b
p4a.parse_numbered_map = _parse_numbered_map_5b


def items_from_stems_and_marking_5b(stem_blocks, marking_blocks):
    stems = p4a.parse_numbered_stems(stem_blocks)
    if marking_blocks is None:
        return [{"orig_qnum": s["orig_qnum"], "stem_lines": s["stem_lines"], "opts": s["opts"],
                 "ans_raw": None, "sol_raw": None, "mc_letter": None,
                 "has_drawing": s.get("has_drawing", False)} for s in stems]
    segmap = p4a.parse_numbered_map(marking_blocks)

    # Prefer exact 1-to-1 qnum matching when all stem qnums exist in segmap.
    all_present = all(s["orig_qnum"] in segmap for s in stems)
    short_assignment = {}
    used_segs = set()
    if all_present:
        for si, s in enumerate(stems):
            short_assignment[si] = segmap[s["orig_qnum"]]
            used_segs.add(s["orig_qnum"])
    else:
        for si, s in enumerate(stems):
            if s["orig_qnum"] in segmap:
                short_assignment[si] = segmap[s["orig_qnum"]]
                used_segs.add(s["orig_qnum"])

    out = []
    for si, s in enumerate(stems):
        seg_lines = short_assignment.get(si) or []
        mc_letter = None
        sol_lines = list(seg_lines)
        if sol_lines:
            first_raw = p4a.match_text_of(sol_lines[0])
            first_clean = p4a.strip_mark_tokens(first_raw, is_analysis=False).strip()
            if first_clean in ("A", "B", "C", "D"):
                mc_letter = first_clean
                sol_lines = sol_lines[1:]
            elif s["opts"]:
                m_lead = re.match(r"^\s*([A-D])(?:\t+|\s{2,}|(?=[A-Z][a-z]))(.*)$", first_clean)
                if m_lead:
                    mc_letter = m_lead.group(1)
                    rest = m_lead.group(2).strip()
                    sol_lines = ([rest] if rest else []) + sol_lines[1:]
        sol_raw = p4a.strip_mark_tokens("\n".join(sol_lines), is_analysis=True) if sol_lines else ""
        out.append({
            "orig_qnum": s["orig_qnum"], "stem_lines": s["stem_lines"], "opts": s["opts"],
            "ans_raw": None, "sol_raw": sol_raw or None, "mc_letter": mc_letter,
            "has_drawing": s.get("has_drawing", False), "_derive_from_sol": mc_letter is None,
        })
    return out


def items_qbw_5b(qs_sol_blocks, ch_int: int):
    pre = p1b._preprocess_blocks_for_parse(p4a.strip_nf_blocks(qs_sol_blocks))
    items = []
    cur = None
    level = 1
    sec = None
    in_mcq = False
    state = "stem"

    def flush():
        nonlocal cur
        if cur and (cur["stem_lines"] or cur["sol_lines"]):
            items.append(cur)
        cur = None

    for blk in pre:
        if blk.get("type") == "tbl":
            if cur is not None:
                tt = p4a._table_text(blk)
                if tt.strip():
                    (cur["stem_lines"] if state == "stem" else cur["sol_lines"]).append(tt)
            continue
        raw = blk.get("text", "")
        mt = p4a.match_text_of(raw)
        if not mt:
            if cur is not None and p4a.TAG_RE.search(raw):
                (cur["stem_lines"] if state == "stem" else cur["sol_lines"]).append(raw.strip())
                cur["has_drawing"] = True
            continue
        m_lv = re.match(r"^Level\s+(\d)\s+Questions?\s*$", mt, re.I)
        if m_lv:
            flush()
            level = int(m_lv.group(1))
            in_mcq = False
            if level == 3:
                sec = f"Ch{ch_int}_L3"
            state = "stem"
            continue
        if re.match(r"^Multiple\s+Choice\s+Questions?\s*$", mt, re.I):
            flush()
            in_mcq = True
            sec = f"Ch{ch_int}_MCQ"
            state = "stem"
            continue
        m_sec = re.match(r"^§\s*(\d{1,2}\.\d)\b", mt)
        if m_sec and not in_mcq and level != 3:
            flush()
            code = m_sec.group(1)
            sec = "9.4&9.5" if code in ("9.4", "9.5") else code
            state = "stem"
            continue
        if re.match(r"^Chapter\s+\d+\b", mt):
            continue
        m_id = re.match(r"^\((5B\d{2}[A-Z]\d{3})\)\s*(.*)$", mt)
        if m_id:
            flush()
            cur = {
                "orig_id": m_id.group(1), "level": level, "sec": sec, "in_mcq": in_mcq,
                "stem_lines": [m_id.group(2).strip()] if m_id.group(2).strip() else [],
                "sol_lines": [], "opts": {}, "has_drawing": bool(blk.get("_orig_has_drawing")),
            }
            state = "stem"
            continue
        if cur is None:
            continue
        if re.match(r"^Solution\s*:?\s*$", mt, re.I):
            state = "sol"
            continue
        if re.match(r"^\(\d+\s*marks?\)\s*$", mt, re.I):
            continue
        if blk.get("_orig_has_drawing"):
            cur["has_drawing"] = True
        if state == "stem":
            m_opt = p4a.OPT_LINE_RE.match(re.sub(r"^\[\[DRAWING\]\]\s*", "", raw.strip()))
            if m_opt and m_opt.group(1) not in cur["opts"]:
                cur["opts"][m_opt.group(1)] = m_opt.group(2).strip()
            else:
                in_opts = p1b.parse_inline_options_1b(raw)
                if in_opts and not cur["opts"]:
                    for lbl, val in in_opts:
                        cur["opts"][lbl] = val
                else:
                    cur["stem_lines"].append(raw.strip())
        else:
            cur["sol_lines"].append(raw.strip())
    flush()

    out = []
    for it in items:
        sol_lines = list(it["sol_lines"])
        mc_letter = None
        if (it["in_mcq"] or len(it["opts"]) == 4) and sol_lines:
            first_sol = p4a.strip_mark_tokens(p4a.match_text_of(sol_lines[0]), is_analysis=False).strip()
            if first_sol in ("A", "B", "C", "D"):
                mc_letter = first_sol
                sol_lines = sol_lines[1:]
            else:
                m_lead = re.match(r"^([A-D])(?:\t+|\s{2,})(.*)$", first_sol)
                if m_lead:
                    mc_letter = m_lead.group(1)
                    rest = m_lead.group(2).strip()
                    sol_lines = ([rest] if rest else []) + sol_lines[1:]
        sol_raw = p4a.strip_mark_tokens("\n".join(sol_lines), is_analysis=True) if sol_lines else ""
        out.append({
            "orig_qnum": 0, "orig_id": it["orig_id"],
            "sec": it["sec"] or f"Ch{ch_int}_L3",
            "stem_lines": it["stem_lines"], "opts": it["opts"],
            "ans_raw": None, "sol_raw": sol_raw or None, "mc_letter": mc_letter,
            "has_drawing": it["has_drawing"], "_derive_from_sol": mc_letter is None,
        })
    return out


def items_grouped_5b(stem_blocks, ans_blocks, sol_blocks, group_headers):
    stems = p4a.parse_numbered_stems(stem_blocks, group_headers=group_headers)
    ans_map = p4a.parse_numbered_map(ans_blocks, group_headers=group_headers) if ans_blocks else {}
    sol_map = p4a.parse_numbered_map(sol_blocks, group_headers=group_headers) if sol_blocks else {}
    group_ord = collections.Counter()
    out = []
    for s in stems:
        g = s.get("group", "main")
        group_ord[g] += 1
        g_idx = group_ord[g]
        qn = s["orig_qnum"]
        ans_lines = ans_map.get((g, qn)) or ans_map.get((g, g_idx)) or ans_map.get(qn) or []
        sol_lines = sol_map.get((g, qn)) or sol_map.get((g, g_idx)) or sol_map.get(qn) or []
        mc_letter = None
        if g == "MCQ" or len(s.get("opts") or {}) == 4:
            joined = " ".join(ans_lines)
            m_letter = re.search(r"\b([A-D])\b", joined)
            if m_letter:
                mc_letter = m_letter.group(1)
            elif sol_lines:
                first_sol = p4a.strip_mark_tokens(p4a.match_text_of(sol_lines[0]), is_analysis=False).strip()
                if first_sol in ("A", "B", "C", "D"):
                    mc_letter = first_sol
                    sol_lines = sol_lines[1:]
        out.append({
            "orig_qnum": qn, "group": g, "stem_lines": s["stem_lines"], "opts": s["opts"],
            "ans_raw": ("\n".join(ans_lines).strip() or None) if ans_lines else None,
            "sol_raw": (p4a.strip_mark_tokens("\n".join(sol_lines), is_analysis=True) or None) if sol_lines else None,
            "mc_letter": mc_letter, "has_drawing": s.get("has_drawing", False),
        })
    return out


def items_basic_enhanced_5b(stem_blocks, ans_blocks, sol_blocks, sec_code):
    group_headers = [
        (
            re.compile(r"^(?:Basic|Enhanced)\s+Worksheet\s+(\d{1,2}\.\d(?:\s*&\s*\d{1,2}\.\d)?)\s*$", re.I),
            lambda m: re.sub(r"\s*&\s*", "&", m.group(1).strip()),
        )
    ]
    stems = p4a.parse_numbered_stems(stem_blocks)
    ans_map = p4a.parse_numbered_map(ans_blocks, group_headers=group_headers) if ans_blocks else {}
    sol_map = p4a.parse_numbered_map(sol_blocks, group_headers=group_headers) if sol_blocks else {}
    out = []
    for s in stems:
        qn = s["orig_qnum"]
        ans_lines = ans_map.get((sec_code, qn)) or []
        sol_lines = sol_map.get((sec_code, qn)) or []
        out.append({
            "orig_qnum": qn, "stem_lines": s["stem_lines"], "opts": s["opts"],
            "ans_raw": ("\n".join(ans_lines).strip() or None) if ans_lines else None,
            "sol_raw": (p4a.strip_mark_tokens("\n".join(sol_lines), is_analysis=True) or None) if sol_lines else None,
            "mc_letter": None, "has_drawing": s.get("has_drawing", False),
        })
    return out


def parse_lesson_ans_5b(blocks):
    """Double-digit chapter, multiline re.S, dotless integers, and numbered Let's Check support."""
    pre = p1b._preprocess_blocks_for_parse(p4a.strip_nf_blocks(blocks))
    result = {}
    sec = None
    kind = None
    cur_lines = None
    cur_token = None

    def flush():
        nonlocal cur_lines, cur_token
        if sec is None or kind is None or cur_lines is None:
            return
        entry = result.setdefault(sec, {"checks": [], "tries": {}})
        if kind == "check":
            if any(ln.strip() for ln in cur_lines):
                entry["checks"].append(list(cur_lines))
        elif kind == "try" and cur_token:
            entry["tries"][cur_token] = list(cur_lines)
        cur_lines = None
        cur_token = None

    for blk in pre:
        if blk.get("type") == "tbl":
            # Handle table whose first cell starts a new Try token (e.g. "4.2\t(a)")
            rows = blk.get("rows") or []
            if kind in ("example", "try") and rows and rows[0]:
                c0 = p4a.match_text_of(rows[0][0] or "").strip()
                m_t = re.match(r"^(\d+(?:\.\d+)?)\.?(?:\t+|\s+)(.*)$", c0, re.S)
                if m_t:
                    flush()
                    cur_token = m_t.group(1).rstrip(".")
                    tt = p4a._table_text(blk)
                    cur_lines = [tt] if tt.strip() else []
                    continue
            if cur_lines is not None:
                tt = p4a._table_text(blk)
                if tt.strip():
                    cur_lines.append(tt)
            continue
        raw = blk.get("text", "")
        mt = p4a.match_text_of(raw).replace("’", "'")
        if not mt:
            continue
        m_sec = re.match(r"^Lesson\s+Worksheet\s+(\d{1,2}\.\d)\s*$", mt, re.I)
        if m_sec:
            flush()
            sec = m_sec.group(1)
            result.setdefault(sec, {"checks": [], "tries": {}})
            kind = None
            continue
        if re.match(r"^Let's\s+Check(?:\s*\d+)?\s*$", mt, re.I):
            flush()
            kind = "check"
            cur_lines = []
            continue
        if re.match(r"^Example(?:\s*\d+)?\s*$", mt, re.I):
            flush()
            kind = "example"
            cur_lines = []
            continue
        if re.match(r"^Let's\s+Try(?:\s*\d+)?\s*$", mt, re.I):
            flush()
            kind = "try"
            cur_lines = []
            cur_token = None
            continue
        if sec is None or kind is None:
            continue
        if kind in ("example", "try"):
            m_entry = re.match(r"^(\d+(?:\.\d+)?)\.?(?:\t+|\s+)(.*)$", mt, re.S)
            if m_entry and not re.match(r"^\([a-z]\)", mt):
                flush()
                cur_lines = []
                cur_token = m_entry.group(1).rstrip(".")
                if m_entry.group(2).strip():
                    cur_lines.append(m_entry.group(2).strip())
                continue
            if cur_token is not None:
                cur_lines.append(raw.strip())
        elif kind == "check":
            if cur_lines is not None:
                cur_lines.append(raw.strip())
    flush()
    return result


def items_lesson_te_5b(te_blocks, ans_by_sec, sec_code):
    """Wrap p4a.items_lesson_te with standalone-paragraph Let's Try support & numbered Let's Check splitting."""
    pre = p1b._preprocess_blocks_for_parse(p4a.strip_nf_blocks(te_blocks))
    # Pack standalone paragraph "Let's Try N(.M)" sections into single-cell synthetic tables
    # so p4a.items_lesson_te processes them uniformly alongside side-by-side tables.
    packed = []
    para_try = None  # list of lines
    for blk in pre:
        if blk.get("type") == "tbl":
            if para_try is not None:
                packed.append({"type": "tbl", "rows": [["\n".join(para_try)]]})
                para_try = None
            packed.append(blk)
            continue
        raw = blk.get("text", "")
        mt = p4a.match_text_of(raw).replace("’", "'")
        if re.match(r"^Let's\s+Try\s*\d+(?:\.\d+)?\b", mt):
            if para_try is not None:
                packed.append({"type": "tbl", "rows": [["\n".join(para_try)]]})
            para_try = [raw.strip()]
            continue
        if para_try is not None:
            if re.match(r"^(?:Key Points|Objectives?:|Let's Check|Example\s+\d)\b", mt) or "Further Practice on page" in mt:
                packed.append({"type": "tbl", "rows": [["\n".join(para_try)]]})
                para_try = None
                packed.append(blk)
            else:
                para_try.append(raw.strip())
            continue
        packed.append(blk)
    if para_try is not None:
        packed.append({"type": "tbl", "rows": [["\n".join(para_try)]]})

    items = p4a.items_lesson_te(packed, ans_by_sec, sec_code)
    # Split multi-question Let's Check items that pack "1. ... 2. ..." into separate items
    expanded = []
    for it in items:
        if it.get("_lesson_kind") == "check":
            sl = it["stem_lines"]
            q_starts = [i for i, ln in enumerate(sl) if re.match(r"^\s*\d{1,2}\.\s+", p4a.match_text_of(ln))]
            if len(q_starts) >= 2:
                # Split answer lines similarly if numbered 1., 2.
                ans_raw = it.get("ans_raw") or ""
                ans_by_q = {}
                if ans_raw:
                    cur_aq = None
                    for aln in ans_raw.splitlines():
                        ma = re.match(r"^\s*(\d{1,2})\.\s*(.*)$", aln)
                        if ma:
                            cur_aq = int(ma.group(1))
                            ans_by_q.setdefault(cur_aq, []).append(ma.group(2).strip())
                        elif cur_aq is not None:
                            ans_by_q[cur_aq].append(aln.strip())
                bounds = q_starts + [len(sl)]
                for k in range(len(q_starts)):
                    seg = sl[bounds[k]:bounds[k + 1]]
                    m_n = re.match(r"^\s*(\d{1,2})\.\s*(.*)$", p4a.match_text_of(seg[0]))
                    qn_k = int(m_n.group(1)) if m_n else (k + 1)
                    # Strip leading "N." from first line while keeping tags
                    seg0 = re.sub(r"^\s*\d{1,2}\.\s*", "", seg[0], count=1)
                    sub_ans = "\n".join(ans_by_q.get(qn_k, [])).strip() if ans_by_q else None
                    expanded.append({
                        **it,
                        "stem_lines": [seg0] + seg[1:],
                        "ans_raw": sub_ans or (it["ans_raw"] if k == 0 and not ans_by_q else None),
                    })
                continue
        expanded.append(it)
    for i, it in enumerate(expanded, 1):
        it["orig_qnum"] = i
    return expanded


def items_remedial_5b(blocks):
    """Pre-flatten column-paired multi-row Remedial tables (e.g. KS4_179, KS4_180)
    where row r has '5. stem | 6. stem' and row r+1 has '5 sol | 6 sol'."""
    CELL_NUM_RE = re.compile(r"^\s*(?:\[\[[^\]]*\]\]\s*)*(\d{1,3})\.(?:\s|$)")
    norm_blocks = []
    for blk in blocks:
        if blk.get("type") == "p":
            if re.search(r"\[modified from\b", blk.get("text", ""), re.I):
                continue
        if blk.get("type") != "tbl":
            norm_blocks.append(blk)
            continue
        rows = blk.get("rows") or []
        if len(rows) >= 2 and max(len(r) for r in rows) >= 2:
            # Group consecutive rows: a header row with numbered cells owns following unnumbered rows per column
            out_cells = []
            r_idx = 0
            while r_idx < len(rows):
                row = rows[r_idx]
                num_cols = [c for c in row if CELL_NUM_RE.match((c or "").strip())]
                if len(num_cols) >= 2:
                    ncols = len(row)
                    col_bufs = [[(row[ci] or "").strip()] for ci in range(ncols)]
                    r_idx += 1
                    while r_idx < len(rows):
                        nxt = rows[r_idx]
                        if any(CELL_NUM_RE.match((c or "").strip()) for c in nxt):
                            break
                        for ci in range(min(ncols, len(nxt))):
                            if (nxt[ci] or "").strip():
                                col_bufs[ci].append((nxt[ci] or "").strip())
                        r_idx += 1
                    for ci in range(ncols):
                        merged = "\n".join(x for x in col_bufs[ci] if x)
                        if merged:
                            out_cells.append([merged])
                else:
                    out_cells.append(row)
                    r_idx += 1
            norm_blocks.append({"type": "tbl", "rows": out_cells})
        else:
            norm_blocks.append(blk)
    items = p4a.items_remedial(norm_blocks)
    # Extract inline TE parenthetical percentage answers in KS4_187:
    # e.g. "(a) ( 68% ) of the data lie between..." -> stem blank + ans_raw "(a) 68%"
    pct_pat = re.compile(r"\(\s*(\d+(?:\.\d+)?%)\s*\)")
    for it in items:
        if not it.get("ans_raw") and not it.get("sol_raw"):
            joined_stem = "\n".join(it["stem_lines"])
            if pct_pat.search(joined_stem):
                ans_parts = []
                new_lines = []
                for ln in it["stem_lines"]:
                    m_p = re.match(r"^\s*\(([a-z])\)\s*(.*)$", ln)
                    m_pct = pct_pat.search(ln)
                    if m_p and m_pct:
                        ans_parts.append(f"({m_p.group(1)}) {m_pct.group(1)}")
                        new_lines.append(pct_pat.sub("( _____ )", ln, count=1))
                    elif m_pct:
                        ans_parts.append(m_pct.group(1))
                        new_lines.append(pct_pat.sub("( _____ )", ln, count=1))
                    else:
                        new_lines.append(ln)
                if ans_parts:
                    it["stem_lines"] = new_lines
                    it["ans_raw"] = "\n".join(ans_parts)
                    it["_derive_from_sol"] = False
            elif "[[DRAWING " in joined_stem:
                # Extract TE floating-textbox fill-in-the-blank answers (e.g. KS4_185)
                drw_vals = [
                    m.group(1).strip()
                    for m in re.finditer(r"\[\[DRAWING\s+([^\]]+)\]\]", joined_stem)
                    if m.group(1).strip() and m.group(1).strip() not in ("NF", "DSE")
                    and not m.group(1).strip().startswith(("Do you", "Comparing", "The following"))
                ]
                sub_lbls = re.findall(r"(?m)^\s*(?:\[\[[^\]]*\]\]\s*)*\(([a-z])\)", joined_stem)
                if drw_vals and sub_lbls and len(drw_vals) == len(sub_lbls):
                    it["ans_raw"] = "\n".join(f"({l}) {v}" for l, v in zip(sub_lbls, drw_vals))
                    it["_derive_from_sol"] = False
    return items


def write_authoritative_catalog(chapter_tree: list[dict], skipped: list[dict]):
    skip_cnt = collections.Counter(s["reason"] for s in skipped)
    lines = [
        f"# {BOOK_NAME}",
        "",
        "学科：DSE > 必修数学（`subject_id=9`）",
        "",
        "顶层版本已含册次与语言，下级章节不重复 `5B`/`_E`/`_ENG` 或文件夹套娃名；章节与小节标题均直接从真实 `.docx` 题头核实。",
        f"已排除（skipped={len(skipped)}）：PDF 同名 docx 对 {skip_cnt.get('docx_counterpart',0)} 份、已解压 zip {skip_cnt.get('zip_already_extracted',0)} 份、QB Qs/SOL 拆分本 {skip_cnt.get('qb_qs_duplicate_of_qs_sol',0)+skip_cnt.get('qb_sol_duplicate_of_qs_sol',0)} 份、LessonWS 学生/引导版 {skip_cnt.get('lessonws_plain_duplicate_of_te',0)+skip_cnt.get('lessonws_guided_duplicate_of_te',0)} 份、Remedial SE 学生版 {skip_cnt.get('remedial_se_duplicate_of_te',0)} 份。",
        "",
    ]
    total_leaves = 0
    total_qs = 0
    for m_idx, ch in enumerate(chapter_tree, 1):
        lines.append(f"- {ch['name']} ({ch['count']} 题)")
        for l_idx, sec in enumerate(ch["children"], 1):
            total_leaves += 1
            total_qs += sec["count"]
            lines.append(f"  - {m_idx:02d}.{l_idx:02d} {sec['name']} ({sec['count']} 题)")
    lines.append("")
    lines.append(f"合计：**{len(chapter_tree)} 个一级模块，{total_leaves} 个末级节点，{total_qs} 道题**。")
    cat_path = os.path.join(ROOT, "books", BOOK_ID, "CATALOG.md")
    with open(cat_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    with open(MANIFEST_PATH, encoding="utf-8") as f:
        cfg = json.load(f)
    sources = cfg["sources"]
    mod_order = cfg["meta"]["module_order"]
    mod_titles = cfg["meta"]["module_titles"]
    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    by_pair = collections.defaultdict(dict)
    for s in sources:
        by_pair[(s["module"], s.get("pair_key", ""))][s["role"]] = s

    all_items = []
    chapter_tree = []
    chapter_datasets = []
    parse_errors = []
    stats = collections.Counter()
    first_page_base = None

    for mod_idx, mod_key in enumerate(mod_order, 1):
        mod_full_title = mod_titles[mod_key]
        mod_ws = os.path.join(WS_DIR, mod_key)
        mod_fig_dir = os.path.join(mod_ws, "figures")
        if os.path.isdir(mod_fig_dir):
            shutil.rmtree(mod_fig_dir)
        os.makedirs(mod_fig_dir, exist_ok=True)
        mod_page_base = f"/workspaces/{BOOK_ID}/{mod_key}/pages_3x"
        if first_page_base is None:
            first_page_base = mod_page_base
        page_idx = p4a.build_page_index(mod_key)
        mod_total_pages = int(page_idx["total_pages"]) if page_idx else 0

        cb = ChapterBuilder(
            ch_num=mod_idx, ch_title=mod_full_title, ws_sub=mod_key,
            book_prefix=BOOK_ID, book_name=BOOK_NAME,
            source_pdf=os.path.join(mod_ws, "merged_source.pdf"),
        )
        cb.page_base = mod_page_base
        cb.fig_url_prefix = f"/workspaces/{BOOK_ID}/{mod_key}/figures"
        ctx = p4a.ItemCtx(stats)
        path_to_meta = {}

        q_sources = [s for s in sources if s["module"] == mod_key and s["role"] == "question"]
        leaf_order = []
        if mod_key == "qb":
            leaf_order = [QB_SEC_TITLES[sec] for sec in QB_SEC_ORDER]
        else:
            for s in q_sources:
                if s["leaf_title"] not in leaf_order:
                    leaf_order.append(s["leaf_title"])
        leaf_idx_map = {t: i + 1 for i, t in enumerate(leaf_order)}
        leaf_counters = collections.Counter()
        sec_order = []
        sec_counts = {}
        extents_cache = {}
        lesson_ans_cache = {}

        def extents_for(keys):
            cache_key = tuple(k for k in keys if k)
            if cache_key not in extents_cache:
                merged = {}
                for k in cache_key:
                    d = p4a.load_draft(k)
                    if d:
                        for ek, ev in (d.get("media_extents") or {}).items():
                            merged.setdefault(ek, ev)
                extents_cache[cache_key] = merged
            return extents_cache[cache_key]

        def emit(raw_item, leaf_title, q_key, a_key, sol_key, derive_flag):
            leaf_counters[leaf_title] += 1
            before = len(cb.items)
            p4a.process_item(
                cb, ctx, page_idx, mod_key, mod_fig_dir, path_to_meta,
                raw_item, leaf_title, leaf_idx_map[leaf_title], leaf_counters[leaf_title],
                q_key, a_key, sol_key, extents_for([q_key, a_key, sol_key]), derive_flag,
            )
            if len(cb.items) == before:
                leaf_counters[leaf_title] -= 1
                return False
            # Backfill purely graphical / table-completion / TE checkbox sub-questions
            # whose answer block would otherwise be empty, so every sub-question has a clear cue.
            it_new = cb.items[-1]
            for sq in it_new["exercise"].get("item_list") or []:
                if sq.get("type_code") in ("single_choice", "multiple_choice"):
                    continue
                ans_nodes = sq.get("answer") or []
                has_ans = any(
                    (b.get("_type") == "image")
                    or any(
                        (c.get("_type") in ("latexFormula", "math", "formula", "image"))
                        or ((c.get("text") or "").strip())
                        for c in (b.get("children") or [])
                        if isinstance(c, dict)
                    )
                    for b in ans_nodes
                    if isinstance(b, dict)
                )
                if not has_ans:
                    sq_txt = " ".join(
                        (c.get("text") or "")
                        for b in (sq.get("text") or it_new.get("content") or [])
                        if isinstance(b, dict)
                        for c in (b.get("children") or [])
                        if isinstance(c, dict)
                    ).lower()
                    if any(k in sq_txt for k in ("draw", "sketch", "shade", "plot", "diagram", "polygon", "locus")):
                        note = "(Refer to the diagram in the solution)"
                    elif any(k in sq_txt for k in ("table", "complete")):
                        note = "(Refer to the completed table in the solution)"
                    else:
                        note = "(Refer to the teacher's edition / solution)"
                    sq["answer"] = [{
                        "_key": f"ans_ref_{leaf_counters[leaf_title]}",
                        "_type": "block",
                        "style": "normal",
                        "children": [{"_type": "span", "_key": f"ans_ref_{leaf_counters[leaf_title]}-0", "text": note, "marks": []}],
                        "markDefs": [],
                    }]
                    if "ANSWER_REFER_SOL" not in it_new["_meta"].setdefault("flags", []):
                        it_new["_meta"]["flags"].append("ANSWER_REFER_SOL")
            if leaf_title not in sec_order:
                sec_order.append(leaf_title)
            sec_counts[leaf_title] = leaf_counters[leaf_title]
            return True

        for qs in q_sources:
            pair = qs.get("pair_key", "")
            roles = by_pair.get((mod_key, pair), {})
            sol_s = roles.get("solution")
            ans_s = roles.get("answer")

            try:
                if mod_key in ("cont_kit", "term_exam"):
                    md = p4a.load_draft(sol_s["key"]) if sol_s else None
                    qd = p4a.load_draft(qs["key"])
                    raw_items = items_from_stems_and_marking_5b(qd["blocks"], md["blocks"] if md else None)
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], sol_s["key"] if sol_s else qs["key"],
                             sol_s["key"] if sol_s else None, bool(ri.get("_derive_from_sol")))
                elif mod_key == "qb":
                    ch_m = re.search(r"5B(\d\d)", qs["label"])
                    ch_int = int(ch_m.group(1)) if ch_m else 7
                    sd = p4a.load_draft(qs["key"])
                    raw_items = items_qbw_5b(sd["blocks"], ch_int)
                    for ri in raw_items:
                        leaf = QB_SEC_TITLES.get(ri.get("sec") or "", None)
                        if not leaf:
                            parse_errors.append({"source": qs["key"], "error": f"QB unknown sec {ri.get('sec')} id={ri.get('orig_id')}"})
                            continue
                        emit(ri, leaf, qs["key"], qs["key"], qs["key"], bool(ri.get("_derive_from_sol")))
                elif mod_key in ("adv_mcq", "cross_mcq"):
                    qd = p4a.load_draft(qs["key"])
                    ad = p4a.load_draft(ans_s["key"]) if ans_s else None
                    sd = p4a.load_draft(sol_s["key"]) if sol_s else None
                    raw_items = p4a.items_mcq_training(qd["blocks"], ad["blocks"] if ad else [], sd["blocks"] if sd else [])
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], ans_s["key"] if ans_s else qs["key"],
                             sol_s["key"] if sol_s else None, False)
                elif mod_key == "exam_focus":
                    qd = p4a.load_draft(qs["key"])
                    sd = p4a.load_draft(sol_s["key"]) if sol_s else None
                    raw_items = p4a.items_exam_focus(qd["blocks"], sd["blocks"] if sd else [])
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], sol_s["key"] if sol_s else qs["key"],
                             sol_s["key"] if sol_s else None, bool(ri.get("_derive_from_sol")))
                elif mod_key == "add_rev":
                    qd = p4a.load_draft(qs["key"])
                    ad = p4a.load_draft(ans_s["key"]) if ans_s else None
                    sd = p4a.load_draft(sol_s["key"]) if sol_s else None
                    raw_items = items_grouped_5b(qd["blocks"], ad["blocks"] if ad else [], sd["blocks"] if sd else [], p4a.GROUP_HEADERS_ADDREV)
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], ans_s["key"] if ans_s else qs["key"],
                             sol_s["key"] if sol_s else None, False)
                elif mod_key == "worksheets":
                    m_ch = re.search(r"5B(\d\d)_(.+?)e$", qs["label"])
                    ch_int = int(m_ch.group(1)) if m_ch else 7
                    raw_sec = m_ch.group(2) if m_ch else "01"
                    if "_" in raw_sec:
                        sec_code = "&".join(f"{ch_int}.{int(p)}" for p in raw_sec.split("_") if p.isdigit())
                    else:
                        sec_code = f"{ch_int}.{int(raw_sec)}" if raw_sec.isdigit() else raw_sec
                    qd = p4a.load_draft(qs["key"])
                    ad = p4a.load_draft(ans_s["key"]) if ans_s else None
                    sd = p4a.load_draft(sol_s["key"]) if sol_s else None
                    raw_items = items_basic_enhanced_5b(qd["blocks"], ad["blocks"] if ad else [], sd["blocks"] if sd else [], sec_code)
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], ans_s["key"] if ans_s else qs["key"],
                             sol_s["key"] if sol_s else None, False)
                elif mod_key == "lesson_ws":
                    m_pair = re.match(r"^(5B\d\d)_(.+)$", pair)
                    chapter_pair = m_pair.group(1) if m_pair else ""
                    sec_code = m_pair.group(2) if m_pair else ""
                    ad_source = by_pair.get((mod_key, chapter_pair), {}).get("answer")
                    if chapter_pair not in lesson_ans_cache:
                        lesson_ans_cache[chapter_pair] = (
                            parse_lesson_ans_5b(p4a.load_draft(ad_source["key"])["blocks"]) if ad_source else {}
                        )
                    ans_by_sec = lesson_ans_cache[chapter_pair]
                    td = p4a.load_draft(qs["key"])
                    raw_items = items_lesson_te_5b(td["blocks"], ans_by_sec, sec_code)
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], ad_source["key"] if ad_source else qs["key"],
                             qs["key"], bool(ri.get("_derive_from_sol")))
                elif mod_key == "remedial":
                    td = p4a.load_draft(qs["key"])
                    raw_items = items_remedial_5b(td["blocks"])
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], qs["key"], qs["key"], True)
                else:
                    parse_errors.append({"source": qs["key"], "error": f"Unknown module {mod_key}"})
            except Exception as exc:
                import traceback
                parse_errors.append({"source": qs["key"], "error": f"{exc}\n{traceback.format_exc()[-600:]}"})
                continue

        if not cb.items:
            print(f"  [MOD EMPTY] {mod_full_title}", flush=True)
            continue
        cb.save(label=f"{BOOK_NAME} · {mod_full_title}", update_manifest=False)
        all_items.extend(cb.items)
        ordered_leaves = [t for t in leaf_order if sec_counts.get(t, 0) > 0]
        chapter_tree.append({
            "name": mod_full_title, "full_name": mod_full_title, "count": len(cb.items),
            "answer_pages": [],
            "children": [{"name": sn, "count": sec_counts[sn]} for sn in ordered_leaves],
        })
        chapter_datasets.append({
            "id": f"{BOOK_ID}_{mod_key}",
            "label": f"{BOOK_NAME} · {mod_full_title} ({len(cb.items)}题)",
            "shortLabel": mod_full_title, "count": len(cb.items),
            "itemsUrl": f"/workspaces/{BOOK_ID}/{mod_key}/items.json",
            "pagesBaseUrl": mod_page_base, "totalPages": mod_total_pages,
            "storageKey": f"weixue_review_{BOOK_ID}_{mod_key}_v1",
        })
        print(f"  [MOD] {mod_full_title:42s}: {len(cb.items):4d} items | {len(ordered_leaves):2d} leaves | pdf_pages={mod_total_pages:4d}", flush=True)

    keys = [(it["_meta"]["chapter_name"], it["_meta"]["section_name"], int(it["_meta"]["qnum"])) for it in all_items]
    dups = len(keys) - len(set(keys))
    bad_codes = [
        f"{ch['name']} > {sec['name']}"
        for ch in chapter_tree for sec in ch["children"]
        if re.search(r"\b5B\b|_S_E|_ENG\b|HKDSE|SolQAS", sec["name"])
    ]
    missing_imgs = 0
    for it in all_items:
        stack = [it.get("content"), it["exercise"]]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                if cur.get("_type") == "image":
                    src = cur.get("src") or ""
                    disk_path = os.path.join(ROOT, src.lstrip("/").replace("/", os.sep)) if src.startswith("/workspaces/") else None
                    if not disk_path or not os.path.exists(disk_path):
                        missing_imgs += 1
                for v in cur.values():
                    if isinstance(v, (list, dict)):
                        stack.append(v)
            elif isinstance(cur, list):
                stack.extend(cur)

    all_pdfs_ready = all(ds["totalPages"] > 0 for ds in chapter_datasets)
    quality_gate = {
        "ready_for_sync": False,
        "status": "REVIEW_DRAFT",
        "all_pdfs_exported": all_pdfs_ready,
        "parse_errors": len(parse_errors),
        "duplicate_keys": dups,
        "bad_chapter_codes": len(bad_codes),
        "missing_images": missing_imgs,
        "empty_answers": stats["empty_ans"],
        "derived_answers": stats["derived_ans"],
        "vector_drawing_checks": stats["vector_check"],
        "formula_checks": stats["formula_check"],
    }

    full_payload = {
        "build_id": build_id, "pipeline": "docx", "book_id": BOOK_ID, "book_name": BOOK_NAME,
        "chapter_version": BOOK_NAME,
        "subject": {"id": 9, "name": "必修数学"}, "subject_id": 9, "subject_name": "必修数学",
        "source_pdf": os.path.join(ROOT, cfg["base_dir"]),
        "source_manifest": f"books/{BOOK_ID}/sources.json",
        "pages_base_url": first_page_base,
        "total_pages": sum(ds["totalPages"] for ds in chapter_datasets),
        "chapter_tree": chapter_tree, "quality_gate": quality_gate, "items": all_items,
    }
    with open(os.path.join(WS_DIR, "full_book_items.json"), "w", encoding="utf-8") as f:
        json.dump(full_payload, f, ensure_ascii=False, indent=2)

    with open(os.path.join(WS_DIR, "full_book_mcp_import.json"), "w", encoding="utf-8") as f:
        json.dump({
            "schema_target": "weixue-question-bank-线上 / question_import_submit",
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": BOOK_NAME, "chapter_tree": chapter_tree,
            "summary": {"total_items": len(all_items), "total_sub_questions": stats["subqs"]},
            "list": [
                {
                    "type": it["type"], "content": it["content"],
                    "exercise": {**it["exercise"], "item_list": [{k: v for k, v in sq.items() if k != "relationTags"} for sq in it["exercise"]["item_list"]]},
                }
                for it in all_items
            ],
        }, f, ensure_ascii=False, indent=2)

    write_authoritative_catalog(chapter_tree, cfg.get("skipped", []))

    total_pages_all = sum(ds["totalPages"] for ds in chapter_datasets)
    default_ds = {
        "id": f"{BOOK_ID}_full",
        "label": f"{BOOK_NAME} · 全册 ({len(all_items)}题)",
        "shortLabel": "全册", "count": len(all_items),
        "itemsUrl": f"/workspaces/{BOOK_ID}/full_book_items.json",
        "pagesBaseUrl": first_page_base, "totalPages": total_pages_all,
        "storageKey": f"weixue_review_{BOOK_ID}_full_v1",
    }
    register_book_manifest(
        book_id=BOOK_ID, title=BOOK_NAME, source_pdf_rel=cfg["base_dir"],
        subject_name="必修数学", default_dataset=default_ds,
        chapter_datasets=chapter_datasets, total_pages=total_pages_all,
        question_count=len(all_items), subquestion_count=stats["subqs"],
        figure_count=stats["stem_figs"] + stats["opt_figs"] + stats["sol_figs"],
        chapter_count=len(chapter_tree), build_id=build_id,
        series=cfg["series"], category=cfg["category"],
    )

    print("\n=== 5B_TR BUILD SUMMARY ===")
    print(f"Items: {len(all_items)} | Subqs: {stats['subqs']} | Leaves: {sum(len(c['children']) for c in chapter_tree)}")
    print(f"QTypes: single={stats['qtype_single_choice']}, multi={stats['qtype_multiple_choice']}, short={stats['qtype_short_answer']}")
    print(f"Figures: stem={stats['stem_figs']}, opt={stats['opt_figs']}, sol={stats['sol_figs']} | missing={missing_imgs}")
    print(f"Checks: dups={dups} | bad_codes={len(bad_codes)} | parse_errors={len(parse_errors)} | empty_ans={stats['empty_ans']} | derived_ans={stats['derived_ans']} | vector_check={stats['vector_check']} | formula_check={stats['formula_check']}")
    print(f"All PDFs exported: {all_pdfs_ready}")
    if parse_errors:
        print("Parse errors (first 20):")
        for e in parse_errors[:20]:
            print(" ", e.get("source"), (e.get("error") or "")[:300])
    if bad_codes:
        print("Bad chapter codes:", bad_codes)


if __name__ == "__main__":
    main()
