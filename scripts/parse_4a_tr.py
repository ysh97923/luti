# -*- coding: utf-8 -*-
"""
Structured DOCX-Draft Parser for `4A_TR` (培生 高中數學與生活【教师资源 英文版】 4A).

Reuses formula cleanup / KaTeX safety / logical image widths from
`scripts/parse_1b_tr.py` and 3A_TR's marked/trailing parsers, while adding
Pearson MIA-specific parsers:
  - Continuous Assessment Kit & Term Exams: clean stems + Marking-scheme docs
    (MCQ letter on first line; short answers derived from underlined/concluding lines).
  - Question Bank (QBW): `(4A01A001)` ID-headed items inside Qs_SOL, split into
    per-section leaves (23) across Levels 1-3.
  - Advanced / Cross-topic MCQ Training: `Question N` headers + bare option
    paragraphs, Answers letter tables, Solutions working docs.
  - Exam Focus Plus: Paper I/II numbered stems + FullSol table cells.
  - Additional Revision / Basic+Enhanced Worksheets: stems + shared Ans/Sol docs
    split by Level / Worksheet-section headers.
  - Lesson Worksheets: TE edition only (Let's Check + Let's Try; Examples excluded),
    answers from the shared Ans_e doc.
  - Remedial Worksheets: TE edition (worked equations inline / scaffold paragraphs /
    whole-sheet tables), answers from underlined segments.
"""
import collections
import hashlib
import json
import math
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
from weixue_builder import ChapterBuilder, escape_hkd_currency_safe, register_book_manifest, split_parts

BOOK_ID = "4A_TR"
BOOK_NAME = "培生 高中數學與生活【教师资源 英文版】 4A"
WS_DIR = os.path.join(ROOT, "workspaces", BOOK_ID)
DRAFT_DIR = os.path.join(WS_DIR, "docx_draft")
RAW_MEDIA_DIR = os.path.join(DRAFT_DIR, "raw_media")
MANIFEST_PATH = os.path.join(ROOT, "books", BOOK_ID, "sources.json")

for _m in (base, p1b):
    _m.BOOK_ID = BOOK_ID
    _m.BOOK_NAME = BOOK_NAME
    _m.WS_DIR = WS_DIR
    _m.DRAFT_DIR = DRAFT_DIR
    _m.RAW_MEDIA_DIR = RAW_MEDIA_DIR
    _m.MANIFEST_PATH = MANIFEST_PATH

CH_TITLES = {
    1: "Quadratic Equations in One Unknown (I)",
    2: "Quadratic Equations in One Unknown (II)",
    3: "Functions and Graphs",
    4: "Equations of Straight Lines",
    5: "More about Polynomials",
}
SEC_TITLES = {
    "1.1": "1.1 Real Number System",
    "1.2": "1.2 Solving Quadratic Equations by the Factor Method",
    "1.3": "1.3 Solving Quadratic Equations by the Quadratic Formula",
    "1.4": "1.4 Solving Quadratic Equations by the Graphical Method",
    "1.5": "1.5 Problems Leading to Quadratic Equations",
    "2.1": "2.1 Nature of Roots of a Quadratic Equation",
    "2.2": "2.2 Forming a Quadratic Equation with Given Roots",
    "2.3": "2.3 Relations between Roots and Coefficients",
    "2.4": "2.4 Complex Number System",
    "3.1": "3.1 Introduction to Functions",
    "3.2": "3.2 Notation of a Function",
    "3.3": "3.3 Some Common Functions and their Graphs",
    "3.4": "3.4 Optimum Values of Quadratic Functions",
    "4.1": "4.1 Slope and Inclination",
    "4.2": "4.2 Equations of Straight Lines",
    "4.3": "4.3 General Form of Equations of Straight Lines",
    "4.4": "4.4 Possible Intersection of Straight Lines",
    "5.1": "5.1 More about Polynomials",
    "5.2": "5.2 Division of Polynomials",
    "5.3": "5.3 Remainder Theorem",
    "5.4": "5.4 Factor Theorem",
    "5.5": "5.5 H.C.F. and L.C.M. of Polynomials",
    "5.6": "5.6 Rational Functions and their Manipulations",
}
SEC_ORDER = list(SEC_TITLES.keys())

Q_START_RE = base.Q_START_RE
OPT_LINE_RE = base.OPT_LINE_RE
TAG_RE = re.compile(r"\[\[(?:[^\[\]]|\[[^\]]*\])*\]\]")
NF_TAG_RE = re.compile(r"\[\[DRAWING[^\]]*\bNF\b[^\]]*\]\]")
INSTR_RANGE_RE = re.compile(r"^(.*?)\s*\((\d{1,3})\s*[–—-]\s*(\d{1,3})\)\s*$")
CUSTOM_SKIP_RE = re.compile(
    r"^(?:name:|class:|date:|time allowed|instructions?:|general instructions|total marks|"
    r"answer all|unless otherwise|this paper consists|there are \d+ questions|"
    r"the diagrams in this paper|\(write your answers|for questions \d+\s*[–-]|~.*~$|\*+\s*$|"
    r"s\d+\s+first term|mathematics\s*\(paper|section quiz|chapter\s+\d+\s*[–-]\s*test|"
    r"objectives?:|key points|remedial worksheet|do you remember|"
    r"advanced\s*$|mcq training|exam[-\s]type questions|paper\s+(?:i{1,3}|ii|1|2)\s*$|"
    r"suggested solutions|answers?\s*\(?(?:basic|enhanced)\)?\s*:?$|solutions?\s*\(?(?:basic|enhanced)\)?\s*:?$|"
    r"basic worksheet\s+\d+\.\d+\s*$|enhanced worksheet\s+\d+\.\d+\s*$|"
    r"lesson worksheet\s+\d+\.\d+\s*$|^\d+\s+.*(?:quadratic|functions|equations|polynomials).*\s*$)",
    re.I,
)


_UNIT_SPAN_RE = re.compile(
    r"-?\d[\d.,]*\s*(?:sq\.?\s*units?|units?|(?:cm|m)\^\{[23]\}|cm|m|km|mm|kg|g|s|min|h)"
)
_PROSE_WORD_RE = re.compile(r"(?<![\\A-Za-z])[A-Za-z]{3,}")
_MATH_SPAN_RE = re.compile(r"(?<![\\$])\$([^$\n]*?)\$")
_DIGIT_MATH_SPAN_RE = re.compile(r"(?<![\\$])\$(-?\d[^$\n]*?)\$")
_DISPLAY_RE = re.compile(r"\$\$[\s\S]+?\$\$")
_MATH_SPAN_ML_RE = re.compile(r"(?<![\\$])\$(?:\\.|[^$\\])+\$")
_MATH_TOKENS = ("\\", "^", "_", "=", "(", ")", "+", "<", ">")
_MATH_WORDS = {"sin", "cos", "tan", "log", "ln", "sqrt", "frac", "pi", "circ"}


def _is_math_span_4a(inner: str) -> bool:
    if not inner or inner != inner.strip():
        return False
    if any(t in inner for t in _MATH_TOKENS):
        return True
    words = [w for w in _PROSE_WORD_RE.findall(inner) if w.lower() not in _MATH_WORDS]
    return not words


def _split_parts_4a(text: str):
    def _mask(m):
        core = m.group(0).strip("$")
        if "\\" not in core and "^{" not in core and "_{" not in core:
            return m.group(0)
        return re.sub(r"\(([a-f])\)", lambda k: f"\x03{k.group(1)}\x03", m.group(0))

    masked = _DISPLAY_RE.sub(_mask, text)
    masked = _MATH_SPAN_ML_RE.sub(_mask, masked)
    pfx, parts = split_parts(masked)
    if not parts:
        return split_parts(text)

    def _unmask(t):
        return re.sub(r"\x03([a-f])\x03", r"(\1)", t)

    return _unmask(pfx), [(lab, _unmask(seg)) for lab, seg in parts]


def _currency_escape_4a(s: str) -> str:
    kept = []

    def _keep(text):
        kept.append(text)
        return f"\x00{len(kept) - 1}\x00"

    def _protect(m):
        inner = m.group(1)
        if _UNIT_SPAN_RE.fullmatch(inner):
            return _keep(inner.replace("^{2}", "²").replace("^{3}", "³"))
        if _is_math_span_4a(inner):
            return _keep("$" + re.sub(r"(\d)'", r"\\dot{\1}", inner) + "$")
        return m.group(0)

    s = _DISPLAY_RE.sub(lambda m: _keep(m.group(0)), s)
    s = _MATH_SPAN_RE.sub(_protect, s)
    s = escape_hkd_currency_safe(s)
    return re.sub(r"\x00(\d+)\x00", lambda m: kept[int(m.group(1))], s)


def _normalize_4a_raw(s: str) -> str:
    if not s:
        return ""
    for a, b in [
        ("\uf07e", "∼"), ("\uf0a2", "'"), ("\u2032", "'"), ("\u2033", "''"),
        ("\uf0ae", "→"), ("\uf0e8", "⇒"), ("\uf0b0", "°"),
        ("\uf0d0", "∠"), ("\uf044", "△"), ("\uf05c", "∴"), ("\uf027", "'"),
        ("\uf02d", "-"), ("\uf03d", "="), ("\uf0b4", "×"), ("\uf0b8", "÷"),
        ("\uf0bb", "≈"), ("\uf040", "≅"), ("\uf05e", "⊥"), ("\uf02f", "/"),
        ("\uf050", "✓"), ("\uf04f", "✗"),
        ("\uf037", "7"), ("\uf02c", ","), ("\uf05b", "["), ("\uf07b", "{"),
        ("\uf07d", "}"), ("\uf072", "△"), ("\uf07c", "•"), ("\uf06c", "λ"),
        ("\u030a", ""), ("\u0306", ""),
    ]:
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
    s = re.sub(r"__FENCE:\s*", "", s)
    s = re.sub(r"\\langle\s*\\rangle", r"\\Delta ", s)
    s = re.sub(r"\(\$([A-Za-z])\)", r"(\1)", s)
    s = re.sub(r"\$\(\$([^$\n]+?)\$\)", r"$(\1)$", s)
    s = re.sub(
        r"(?<!\\)\$([A-Za-z]{1,2})([\s,]*)(?=(?:is|earned|when|given)\b)", r"\1\2", s
    )
    s = re.sub(r"(?<![A-Za-z0-9}\\])\$[ ]*=[ ]*\$", "= $", s)
    _lines = s.split("\n")
    for _i, _ln in enumerate(_lines):
        _st = _ln.strip()
        if re.match(r"\$(?:\\(?:approx|le|ge|lt|gt)\b|[<>=])", _st) and len(
            re.findall(r"(?<!\\)\$", _ln)
        ) % 2 == 1:
            _lines[_i] = _ln.rstrip() + "$"
    s = "\n".join(_lines)
    s = re.sub(
        r"(?<![A-Za-z0-9}\\])\$\(([^$\n]{1,6}?)\$\^\{([^{}]+)\}\$([^$\n]*?)\)",
        r"$(\1^{\2}\3)$",
        s,
    )
    s = re.sub(r"(?<![A-Za-z$])([A-Za-z])\$\(", r"$\1(", s)
    s = _currency_escape_4a(s)

    def _join_ml(m):
        inner = m.group(0)[1:-1]
        if "\n" in inner and ("\\" in inner or "^{" in inner):
            return m.group(0).replace("\n", " ")
        return m.group(0)

    s = _DISPLAY_RE.sub(
        lambda m: m.group(0).replace("\n", " ")
        if ("\\" in m.group(0) or "^{" in m.group(0))
        else m.group(0),
        s,
    )
    s = _MATH_SPAN_ML_RE.sub(_join_ml, s)
    s = re.sub(r"__EMB_\d+__", "[formula]", s)
    return s


def _drop_math_labels_span(m) -> str:
    inner = m.group(0)

    def rep(mm):
        if mm.start() == 0 or inner[mm.start() - 1] == "\n":
            return mm.group(0)
        pre = inner[: mm.start()].rstrip()
        if pre.endswith(("f", "sin", "cos", "tan", "log")):
            return mm.group(0)
        return mm.group(1)

    return re.sub(r"(?<=[\s{,])\(([a-f])\)", rep, inner)


def _repair_dollar_line(line: str) -> str:
    idx = [mm.start() for mm in re.finditer(r"(?<!\\)\$", line)]
    if len(idx) % 2 == 0:
        return line
    if r"\$" in line:
        cand = line.replace(r"\$", "$", 1)
        if len(re.findall(r"(?<!\\)\$", cand)) % 2 == 0:
            return cand
    if len(idx) >= 3:
        seg = line[idx[-2] + 1 : idx[-1]]
        if "\\" in seg or "^{" in seg:
            return line[: idx[-2] + 1] + "$" + line[idx[-2] + 1 :]
    last = line[idx[-1] + 1 :]
    if "\\" in last or "^{" in last:
        return line.rstrip() + "$"
    i = idx[-1]
    return line[:i] + line[i + 1 :]


def _hold_4a(held: list, text: str) -> str:
    held.append(text)
    return f"\x01{len(held) - 1}\x01"


def clean_text_4a(s: str, strip_underline: bool = False) -> tuple[str, list[str], bool]:
    s = _normalize_4a_raw(s)
    _has_check = ("[[CHECK]]" in s) or ("[[EQ_CHECK" in s)
    held: list[str] = []
    s = _DISPLAY_RE.sub(lambda m: _hold_4a(held, m.group(0)), s)
    s = _MATH_SPAN_RE.sub(
        lambda m: _hold_4a(held, m.group(0)) if _is_math_span_4a(m.group(1)) else m.group(0), s
    )
    txt, imgs, has_drw = p1b.clean_text_1b(s)
    txt = re.sub(r"\x01(\d+)\x01", lambda m: held[int(m.group(1))], txt)
    txt = re.sub(r"\b(from|in|see|by|using) \(([a-f])\)", r"\1 \2", txt)
    txt = re.sub(r"\b(from [a-f] and) \(([a-f])\)", r"\1 \2", txt)
    txt = _DISPLAY_RE.sub(_drop_math_labels_span, txt)
    txt = _MATH_SPAN_ML_RE.sub(_drop_math_labels_span, txt)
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
    txt = "\n".join(_repair_dollar_line(ln) for ln in txt.split("\n"))
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    if _has_check and "[[CHECK]]" not in txt:
        txt = (txt + " [[CHECK]]").strip()
    return txt, imgs, has_drw


def strip_mark_tokens(text: str, is_analysis: bool = False) -> str:
    if not text:
        return ""
    lines = []
    for ln in text.splitlines():
        ln = re.sub(r"\t+for\s+(both|each|all)\b.*$", "", ln)
        if re.match(r"^\s*(?:[1-9][AM](?:\s*[+,]\s*[1-9][AM])*|\(\d+\s*marks?\)|1M\s+for\b.*)\s*$", ln, re.I):
            continue
        ln = re.sub(r"(?:\t+|\s+)[1-9][AM](?:\s*[+,]\s*[1-9][AM])*\s*$", "", ln)
        ln = re.sub(r"(?:\t+|\s+)\(\d+\s*marks?\)\s*$", "", ln, flags=re.I)
        if is_analysis:
            ln = re.sub(r"\s+[1-9][AM](?:\s*\+\s*[1-9][AM])*(?=\s*$)", "", ln)
        ln = ln.strip()
        if ln:
            lines.append(ln)
    return "\n".join(lines).strip()


def realign_ans_parts(stem_txt: str, ans_txt: str) -> str:
    if not ans_txt or not stem_txt:
        return ans_txt
    _, stem_parts = split_parts(stem_txt)
    if not stem_parts:
        return ans_txt
    stem_labels = [lbl for lbl, _ in stem_parts]
    _, ans_parts = split_parts(ans_txt)
    if ans_parts and [lbl for lbl, _ in ans_parts] == stem_labels:
        return ans_txt
    matches = list(re.finditer(r"(?m)^[ \t]*\(([a-z])\)[ \t]*", ans_txt))
    if not matches:
        return ans_txt
    segments = []
    if matches[0].start() > 0 and ans_txt[:matches[0].start()].strip():
        segments.append((None, ans_txt[:matches[0].start()].strip()))
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(ans_txt)
        segments.append((m.group(1), ans_txt[m.end():end].strip()))
    if len(segments) < len(stem_labels):
        return ans_txt
    seg_map = {}
    orphans = []
    for lbl, seg in segments:
        if lbl is not None and lbl in stem_labels and lbl not in seg_map:
            seg_map[lbl] = seg
        elif lbl is not None and lbl in stem_labels and lbl in seg_map:
            kept = seg_map[lbl]
            if ("____" in kept or "___" in kept) and "____" not in seg and "___" not in seg:
                seg_map[lbl] = seg
            else:
                orphans.append(seg)
        else:
            orphans.append(seg)
    missing = [lbl for lbl in stem_labels if lbl not in seg_map]
    for seg in orphans:
        if missing:
            seg_map[missing.pop(0)] = seg
    if missing:
        return ans_txt
    return "\n".join(f"({lbl}) {seg_map[lbl]}".rstrip() for lbl in stem_labels)


def _extract_underlines(text: str) -> list[str]:
    out = []
    i = 0
    while True:
        j = text.find("\\underline{", i)
        if j < 0:
            break
        k = j + len("\\underline{")
        depth = 1
        chars = []
        while k < len(text) and depth > 0:
            c = text[k]
            if c == "{":
                depth += 1
                chars.append(c)
            elif c == "}":
                depth -= 1
                if depth > 0:
                    chars.append(c)
            else:
                chars.append(c)
            k += 1
        out.append("".join(chars))
        i = k
    return out


def _replace_underlines(text: str) -> str:
    out = []
    i = 0
    while i < len(text):
        j = text.find("\\underline{", i)
        if j < 0:
            out.append(text[i:])
            break
        out.append(text[i:j])
        k = j + len("\\underline{")
        depth = 1
        chars = []
        while k < len(text) and depth > 0:
            c = text[k]
            if c == "{":
                depth += 1
                chars.append(c)
            elif c == "}":
                depth -= 1
                if depth > 0:
                    chars.append(c)
            else:
                chars.append(c)
            k += 1
        out.append("".join(chars))
        i = k
    return "".join(out)


def _segment_answer(seg_text: str) -> str:
    """Derive a clean final answer from one solution segment (raw text)."""
    lines = [ln.strip() for ln in seg_text.splitlines() if ln.strip()]
    if not lines:
        return ""
    ul_idx = [i for i, ln in enumerate(lines) if "\\underline{" in ln]
    if ul_idx:
        li = ul_idx[-1]
        ans = _replace_underlines(lines[li])
        ans = re.sub(r"^\s*[=∴∵]\s*", "", ans).strip()
        # Append a trailing predicate conclusion on the next line, e.g.
        # "∴ $...$ is irrational." -> keep only the tail after the last $...$.
        for nxt in lines[li + 1: li + 3]:
            if re.match(r"^(?:∴|So\b|Hence\b|Thus\b)", nxt) and ("is " in nxt or "are " in nxt):
                tail = re.sub(r"^\s*(?:∴|So|Hence|Thus)\s*", "", nxt)
                tail = re.sub(r"^\$[^$]*\$\s*", "", tail).strip()
                tail = re.sub(r"^(?:is|are)\s+", "", tail)
                if tail and len(tail) <= 40:
                    ans = f"{ans}; {tail.rstrip('.')}"
                break
        return ans
    plain_first = re.sub(r"\$[^$]*\$", " ", lines[0])
    if len(lines) >= 2 and len(plain_first.strip()) <= 70 and re.match(r"^(?:For |∵|Let |By |Using |∴)", lines[1]):
        return re.sub(r"^\s*\([a-z]\)\s*", "", lines[0]).strip()
    if len(lines) == 1:
        line = re.sub(r"^\s*\([a-z]\)\s*", "", lines[0]).strip()
        line = re.sub(r"^\s*(?:the answer is|∴|So|Hence)\s*", "", line, flags=re.I).strip()
        return line
    last = lines[-1]
    last = re.sub(r"^\s*\([a-z]\)\s*", "", last).strip()
    last = re.sub(r"^\s*(?:the answer is|∴|So|Hence|Thus)\s*", "", last, flags=re.I).strip()
    return last


def derive_answer(seg_text: str, stem_clean: str) -> str:
    """Derive answer text (raw, pre-clean) from a marking/solution segment."""
    if not seg_text or not seg_text.strip():
        return ""
    cleaned_probe, _, _ = clean_text_4a(seg_text)
    _, stem_parts = split_parts(stem_clean or "")
    if stem_parts:
        _, seg_parts = split_parts(cleaned_probe)
        seg_map = {}
        # Re-split the RAW text by (a)/(b) labels anywhere (line-start preferred)
        # to keep underlines intact even when labels follow $...$ on the same line.
        _stem_labels = {lbl for lbl, _ in stem_parts}
        raw_matches = [m for m in re.finditer(r"\(([a-z])\)", seg_text)
                       if m.group(1) in _stem_labels and (m.start() == 0 or seg_text[m.start() - 1] in " \t\n$")]
        # Prefer line-start matches when they cover enough labels.
        _line_matches = [m for m in raw_matches if m.start() == 0 or seg_text[max(0, m.start() - 12):m.start()].rstrip(" \t").endswith("\n") or seg_text[m.start() - 1] == "\n"]
        if len({m.group(1) for m in _line_matches}) >= 2:
            raw_matches = _line_matches
        raw_segs = {}
        for i, m in enumerate(raw_matches):
            end = raw_matches[i + 1].start() if i + 1 < len(raw_matches) else len(seg_text)
            raw_segs.setdefault(m.group(1), seg_text[m.end():end].strip())
        if not raw_segs and seg_parts:
            for lbl, seg in seg_parts:
                raw_segs.setdefault(lbl, seg)
        parts_out = []
        for lbl, _seg in stem_parts:
            raw_seg = raw_segs.get(lbl, "")
            a = _segment_answer(raw_seg) if raw_seg else ""
            parts_out.append(f"({lbl}) {a}".rstrip() if a else f"({lbl})")
        if any(p.strip(f"({''})ab") for p in parts_out) or raw_segs:
            return "\n".join(parts_out)
    return _segment_answer(seg_text)


def _normalize_ans_parts(stem_txt: str, ans_txt: str) -> str:
    """Split answer by (a)/(b) labels ANYWHERE (Ans docs often put (a)...(b)...
    on one tabbed line) and rebuild in stem-label order."""
    if not ans_txt:
        return ans_txt
    _, stem_parts = split_parts(stem_txt)
    if not stem_parts:
        return ans_txt
    labels = [lbl for lbl, _ in stem_parts]
    matches = [m for m in re.finditer(r"\(([a-z])\)", ans_txt)
               if m.group(1) in labels and (m.start() == 0 or ans_txt[m.start() - 1] in " \t\n")]
    if len(matches) < 2:
        return ans_txt
    seg_map = {}
    orphans = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(ans_txt)
        seg = ans_txt[m.end():end].strip()
        lbl = m.group(1)
        if lbl not in seg_map:
            seg_map[lbl] = seg
        else:
            orphans.append(seg)
    missing = [lbl for lbl in labels if lbl not in seg_map]
    for seg in orphans:
        if missing:
            seg_map[missing.pop(0)] = seg
    if missing:
        return ans_txt
    return "\n".join(f"({lbl}) {seg_map[lbl]}".rstrip() for lbl in labels)


def _fill_ans_from_sol(stem_txt: str, ans_txt: str, sol_txt: str) -> str:
    """Fill empty/missing answer subparts from the corresponding solution segments."""
    if not sol_txt:
        return ans_txt
    _, stem_parts = split_parts(stem_txt)
    if not stem_parts:
        return ans_txt
    _, ans_parts = split_parts(ans_txt) if ans_txt else (ans_txt, [])
    ans_map = {}
    for lbl, seg in ans_parts:
        ans_map[lbl] = re.sub(r"^\([a-z]\)\s*", "", seg).strip()
    _, sol_parts = split_parts(sol_txt)
    sol_map = {lbl: re.sub(r"^\([a-z]\)\s*", "", seg).strip() for lbl, seg in sol_parts}
    def _table_last_cells(text: str):
        rows = []
        for ln in (text or "").splitlines():
            if "|" not in ln:
                continue
            if "root" in ln.lower():
                continue
            cells = [c.strip() for c in ln.split("|")]
            rows.append(cells[-1] if cells else "")
        return rows

    changed = False
    out = []
    for lbl, _seg in stem_parts:
        cur = ans_map.get(lbl, "")
        if not cur and sol_map.get(lbl):
            derived = _segment_answer(sol_map[lbl])
            if derived:
                cur = derived
                changed = True
        out.append(f"({lbl}) {cur}".rstrip())
    # Table-completion fallback: pipe-joined rows in ans/sol, last cell = row answer.
    if any(not re.sub(r"^\([a-z]\)\s*", "", o).strip() for o in out):
        for src_text in (ans_txt, sol_txt):
            rows = _table_last_cells(src_text)
            if len(rows) == len(stem_parts):
                new_out = []
                for (lbl, _seg), row_ans in zip(stem_parts, rows):
                    cur = re.sub(r"^\([a-z]\)\s*", "", out[len(new_out)]).strip()
                    new_out.append(f"({lbl}) {cur or row_ans}".rstrip())
                    if row_ans and not cur:
                        changed = True
                out = new_out
                break
    return "\n".join(out) if changed else ans_txt


def strip_nf_blocks(blocks: list[dict]) -> list[dict]:
    out = []
    for blk in blocks:
        if blk.get("type") == "p":
            out.append({**blk, "text": NF_TAG_RE.sub("", blk.get("text", ""))})
        else:
            out.append(blk)
    return out


def match_text_of(raw: str) -> str:
    return TAG_RE.sub("", raw).strip()


def is_drawing_only(raw: str) -> bool:
    if "[[DRAWING" not in raw and "[[IMG:" not in raw:
        return False
    return match_text_of(raw) == ""


def _table_text(blk: dict) -> str:
    return "\n".join(" | ".join(c.replace("\n", " ").strip() for c in r) for r in blk.get("rows") or [])


def _expand_mcq_group_tables(blocks: list[dict], group_headers) -> list[dict]:
    """AddRev MCQ sections live inside big tables (cell lines = questions/options).
    Track group headers in order; once the MCQ group starts, expand table cells
    into paragraph blocks (row-major, line by line) for the generic parser."""
    if not group_headers:
        return blocks
    out = []
    group = "main"
    for blk in blocks:
        if blk.get("type") == "p":
            mt = match_text_of(blk.get("text", ""))
            for rx, gname in group_headers:
                m_g = re.match(rx, mt)
                if m_g:
                    group = gname(m_g) if callable(gname) else gname
                    break
            out.append(blk)
        elif blk.get("type") == "tbl" and group == "MCQ":
            for row in blk.get("rows") or []:
                for cell in row:
                    for ln in (cell or "").split("\n"):
                        if ln.strip():
                            out.append({"type": "p", "text": ln.strip()})
        else:
            out.append(blk)
    return out


def _expand_numbered_tables(blocks: list[dict]) -> list[dict]:
    """Whole-worksheet tables whose cells contain numbered questions (BasicWS 1.3
    style) are expanded into paragraph blocks; genuine stem-content tables
    (complete-the-table rows) have no 'N.' lines and stay tables."""
    out = []
    for blk in blocks:
        if blk.get("type") == "tbl":
            lines = [ln.strip() for row in (blk.get("rows") or []) for cell in row
                     for ln in (cell or "").split("\n") if ln.strip()]
            numbered = [ln for ln in lines if Q_START_RE.match(ln) or re.match(r"^\d{1,3}\.\s*$", ln)]
            if len(numbered) >= 2:
                for ln in lines:
                    out.append({"type": "p", "text": ln})
                continue
        out.append(blk)
    return out


def _split_two_col_paras(blocks: list[dict]) -> list[dict]:
    """Split paras packing two questions per line ('1.\\t...\\t2.\\t...', single tab)
    into separate paras. Matches inside [[...]] tag spans are ignored."""
    out = []
    seg_re = re.compile(r"(?:^|\t+)(\d{1,3})\.\s+")
    for blk in blocks:
        if blk.get("type") != "p":
            out.append(blk)
            continue
        raw = blk.get("text", "")
        tag_spans = [(m.start(), m.end()) for m in re.finditer(r"\[\[[^\]]*\]\]", raw)]

        def _inside(pos):
            return any(a <= pos < b for a, b in tag_spans)

        matches = [m for m in seg_re.finditer(raw) if not _inside(m.start())]
        qns = [int(m.group(1)) for m in matches]
        sequential = len(qns) >= 2 and all(qns[i] + 1 == qns[i + 1] for i in range(len(qns) - 1))
        if not sequential:
            out.append(blk)
            continue
        if matches[0].start() > 0:
            prefix = raw[:matches[0].start()].strip()
            if prefix:
                out.append({"type": "p", "text": prefix})
        for i, m in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(raw)
            seg = raw[m.start():end].strip().strip("\t").strip()
            if seg:
                out.append({"type": "p", "text": seg})
    return out


def parse_numbered_stems(blocks: list[dict], group_headers=None) -> list[dict]:
    """Generic numbered-question parser (cont/term/add_rev/basic worksheets)."""
    blocks = _expand_mcq_group_tables(blocks, group_headers)
    blocks = _expand_numbered_tables(blocks)
    pre = p1b._preprocess_blocks_for_parse(strip_nf_blocks(blocks))
    pre = _split_two_col_paras(pre)
    items = []
    cur = None
    last_qn = 0
    group = "main"
    group_changed = False
    active_instr = None  # (text, lo, hi)
    pending = []

    def flush():
        nonlocal cur
        if cur and (cur["stem_lines"] or cur["opts"]):
            items.append(cur)
        cur = None

    for blk in pre:
        if blk.get("type") == "tbl":
            if cur is not None:
                tt = _table_text(blk)
                if tt.strip():
                    cur["stem_lines"].append(tt)
            continue
        raw = blk.get("text", "")
        mt = match_text_of(raw)
        if not mt:
            # drawing/img-only para: attach to current (pre-options) or pend for next
            if TAG_RE.search(raw):
                if cur is not None and not cur["opts"]:
                    cur["stem_lines"].append(raw.strip())
                    cur["has_drawing"] = True
                elif cur is not None and cur["opts"]:
                    pending.append(raw.strip())
                # cur None: header art at doc start -> pend would wrongly attach to Q1;
                # only pend when a question has already been seen.
                elif items:
                    pending.append(raw.strip())
            continue
        # Residual ']' from bracketed DRAWING tags (e.g. [[DRAWING [Cross-Topic: ...]]])
        # must not hide the question number; pure-artifact lines carry no content.
        mt = re.sub(r"^\]+(?=\d{1,3}\.\s)", "", mt)
        if re.fullmatch(r"[\]\|]+", mt):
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
        if CUSTOM_SKIP_RE.match(mt) or base.HEADER_SKIP_RE.match(mt):
            continue
        if cur is None and not items and re.match(r"^\d{1,3}\.\s+(Understand|Discuss|Describe|Know|Appreciate|Realise|Realize|Explore|Solve|Use|Apply|Find|Determine)\b", mt) and "$" not in mt and "(" not in mt:
            continue
        if re.match(r"^(?:Solution\s*){1,2}$", mt, re.I):
            continue
        if re.match(r"^(?:End\s+of|~\s*End|END\s*$)", mt, re.I):
            continue
        m_instr = INSTR_RANGE_RE.match(mt)
        if m_instr and len(m_instr.group(1)) >= 12 and not Q_START_RE.match(mt):
            active_instr = (mt, int(m_instr.group(2)), int(m_instr.group(3)))
            continue
        first_line = mt.split("\n")[0]
        m_q = Q_START_RE.match(first_line)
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
                # Reattach raw IMG/DRAWING tags from the original para to the seed line.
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
        m_opt = OPT_LINE_RE.match(stripped)
        if m_opt and (not cur["opts"] or m_opt.group(1) not in cur["opts"] or len(cur["opts"]) < 4):
            # Avoid treating a stem sub-enumeration like "A. ..." mid-stem as first option
            # when previous stem text clearly continues; Pearson MCQ options follow stem directly.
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


def parse_numbered_map(blocks: list[dict], group_headers=None) -> dict:
    """{qnum or (group,qnum): [raw lines]} from Ans/Sol/Marking docs."""
    pre = p1b._preprocess_blocks_for_parse(strip_nf_blocks(blocks))
    out = {}
    cur_key = None
    group = "main"
    group_changed = False

    def key_for(qn):
        return (group, qn) if group_headers else qn

    for blk in pre:
        if blk.get("type") == "tbl":
            if cur_key is not None:
                tt = _table_text(blk)
                if tt.strip():
                    out[cur_key].append(tt)
            continue
        raw = blk.get("text", "")
        mt = match_text_of(raw)
        if not mt:
            continue
        # Residual ']' from bracketed DRAWING tags (e.g. [[DRAWING [Cross-Topic: ...]]])
        # must not hide the question number; pure-artifact lines carry no content.
        mt = re.sub(r"^\]+(?=\d{1,3}\.\s)", "", mt)
        if re.fullmatch(r"[\]\|]+", mt):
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
        if CUSTOM_SKIP_RE.match(mt) or base.HEADER_SKIP_RE.match(mt):
            continue
        first_line = mt.split("\n")[0]
        m_q = Q_START_RE.match(first_line)
        m_bare = None if m_q else re.match(r"^(\d{1,3})\.\s*$", first_line)
        if m_q or m_bare:
            qn = int((m_q or m_bare).group(1))
            cur_qn = cur_key[1] if isinstance(cur_key, tuple) else cur_key
            accept = (
                cur_key is None
                or group_changed
                or qn == (cur_qn or 0) + 1
                or (qn == 1 and (cur_qn or 0) >= 2)
                or (cur_qn is not None and cur_qn < qn <= cur_qn + 5 and out.get(cur_key))
            )
            if accept:
                # Split multi-question lines ("32.\t...\t33.\t...") on tabbed successors.
                base_text = m_q.group(2).strip() if m_q else ""
                if m_bare:
                    # Seed may be tags only (e.g. "3.\t[[IMG:...]]") stripped from mt.
                    seed_raw = re.sub(r"^\s*\d{1,3}\.\s*", "", raw).strip()
                    if seed_raw and TAG_RE.search(seed_raw):
                        base_text = seed_raw
                segments = [(qn, base_text)]
                for mm in re.finditer(r"\t+(\d{1,3})\.\s+", first_line):
                    nxt = int(mm.group(1))
                    if nxt == segments[-1][0] + 1:
                        prev_qn, prev_text = segments[-1]
                        # prev_text currently holds text from its number to line end; trim successor part.
                        # Recompute from first_line below instead.
                        segments.append((nxt, first_line[mm.end():].strip()))
                if len(segments) > 1:
                    # Rebuild segment texts from first_line slices.
                    bounds = []
                    for mm in re.finditer(r"(?:^|\t+)(\d{1,3})\.\s+", first_line):
                        bounds.append((int(mm.group(1)), mm.start(), mm.end()))
                    segments = []
                    for bi, (bqn, _bs, be) in enumerate(bounds):
                        bend = bounds[bi + 1][1] if bi + 1 < len(bounds) else len(first_line)
                        segments.append((bqn, first_line[be:bend].strip().strip("\t").strip()))
                rest_lines = [ln.strip() for ln in mt.split("\n")[1:] if ln.strip()]
                for sqn, sval in segments:
                    cur_key = key_for(sqn)
                    out.setdefault(cur_key, [])
                    if sval:
                        out[cur_key].append(sval)
                for rl in rest_lines:
                    out[cur_key].append(rl)
                group_changed = False
                continue
        if cur_key is not None:
            out[cur_key].append(raw.strip())
    return out


def copy_fig_to_mod_4a(raw_fn: str, mod_fig_dir: str, extent_px=None):
    src = os.path.join(RAW_MEDIA_DIR, raw_fn)
    if not os.path.exists(src):
        return None
    os.makedirs(mod_fig_dir, exist_ok=True)
    stem, ext = os.path.splitext(raw_fn)
    short_hash = hashlib.md5(raw_fn.encode("utf-8")).hexdigest()[:10]
    safe_tail = re.sub(r"[^A-Za-z0-9_]+", "_", stem)[-20:].strip("_")
    dst_fn = f"{safe_tail}_{short_hash}{ext.lower() or '.png'}"
    if f"{os.path.basename(os.path.dirname(mod_fig_dir))}/{dst_fn}" in ICON_EXCLUSIONS:
        return None
    dst = os.path.join(mod_fig_dir, dst_fn)
    # Always overwrite: a stale enhanced copy in figures/ must never survive a
    # re-parse (repeated enhance --force degraded small formula PNGs).
    shutil.copy2(src, dst)
    mod_name = os.path.basename(os.path.dirname(mod_fig_dir))
    url = f"/workspaces/{BOOK_ID}/{mod_name}/figures/{dst_fn}"
    w_css, h_css = 220, None
    if extent_px and isinstance(extent_px, (list, tuple)) and len(extent_px) == 2:
        try:
            ew, eh = float(extent_px[0]), float(extent_px[1])
            if ew > 0 and eh > 0:
                lw, lh = ew * 1.35, eh * 1.35
                if lw > 440:
                    r_ = 440.0 / lw
                    lw, lh = lw * r_, lh * r_
                if lh > 250:
                    r_ = 250.0 / lh
                    lw, lh = lw * r_, lh * r_
                if lw < 84 and ew >= 40:
                    r_ = 84.0 / lw
                    lw, lh = lw * r_, lh * r_
                w_css = int(round(lw))
                h_css = int(round(lh))
        except Exception:
            pass
    return {"file": dst_fn, "url": url, "local_path": dst, "width": f"{w_css}px", "width_int": w_css, "height_int": h_css}


def build_page_index(mod_key: str):
    mod_dir = os.path.join(WS_DIR, mod_key)
    pm_path = os.path.join(mod_dir, "page_map.json")
    pdf_path = os.path.join(mod_dir, "merged_source.pdf")
    if not (os.path.exists(pm_path) and os.path.exists(pdf_path)):
        return None
    pm = json.load(open(pm_path, encoding="utf-8"))
    by_key = {e["key"]: e for e in pm.get("entries", [])}
    doc = fitz.open(pdf_path)
    norm_pages = {}
    for pno in range(1, len(doc) + 1):
        txt = doc[pno - 1].get_text("text")
        norm_pages[pno] = re.sub(r"[^a-z0-9]+", " ", txt.lower())
    doc.close()
    return {"total_pages": len(norm_pages), "by_key": by_key, "norm_pages": norm_pages}


def locate_page_mono(page_idx, entry_key, orig_qn, probe_text, min_page=0, max_span=0, fallback=None):
    if not page_idx or not entry_key:
        return fallback
    e = page_idx["by_key"].get(entry_key)
    if not e:
        return fallback
    p_lo = max(int(e["start_page"]), min_page or int(e["start_page"]))
    p_hi = int(e["end_page"])
    if max_span and p_lo + max_span < p_hi:
        p_hi = p_lo + max_span
    if p_lo > p_hi:
        p_lo = int(e["start_page"])
        p_hi = int(e["end_page"])
    plain = re.sub(r"\$[^$]*\$", " ", probe_text or "")
    words = [w for w in re.sub(r"[^a-z0-9]+", " ", plain.lower()).split() if len(w) >= 3]
    probes = []
    if len(words) >= 6:
        probes.append(" ".join(words[:7]))
        probes.append(" ".join(words[2:8]))
    if len(words) >= 4:
        probes.append(" ".join(words[:4]))
    best_p, best_sc = None, 0
    for pno in range(p_lo, p_hi + 1):
        ptxt = page_idx["norm_pages"].get(pno, "")
        for pr in probes:
            if pr and pr in ptxt:
                return pno
        if words:
            sc = sum(1 for w in words[:12] if w in ptxt)
            if sc > best_sc:
                best_sc, best_p = sc, pno
    if best_p is not None and best_sc >= min(3, max(1, len(words) // 2)):
        return best_p
    return fallback if fallback is not None else p_lo


def load_draft(key: str):
    p = os.path.join(DRAFT_DIR, f"{key}.json")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Module-specific item producers. Each yields dicts:
# {orig_qnum, stem_lines, opts, ans_raw (str|None), sol_raw (str|None),
#  mc_letter (str|None), has_drawing (bool), leaf_title (str)}
# ans_raw/sol_raw are RAW (pre-clean, mark-stripped where appropriate) texts.
# ---------------------------------------------------------------------------

def items_from_stems_and_marking(stem_blocks, marking_blocks):
    stems = parse_numbered_stems(stem_blocks)
    if marking_blocks is None:
        return [{"orig_qnum": s["orig_qnum"], "stem_lines": s["stem_lines"], "opts": s["opts"],
                 "ans_raw": None, "sol_raw": None, "mc_letter": None,
                 "has_drawing": s.get("has_drawing", False)} for s in stems]
    segmap = parse_numbered_map(marking_blocks)

    def _eq_tokens(text: str):
        t = re.sub(r"\\[a-zA-Z]+", " ", text or "")
        t = re.sub(r"[^a-z0-9]+", " ", t.lower())
        return [w for w in t.split() if len(w) >= 1][:24]

    _INSTR_PHRASES = [
        r"find the roots of the following quadratic equations?",
        r"find the roots of (?:the )?quadratic equations?",
        r"find the roots of",
        r"solve the following quadratic equations? using the quadratic formula",
        r"solve the following quadratic equations?",
        r"solve the quadratic equations?",
        r"using the quadratic formula",
        r"give your answers correct to \d+ significant figures(?: if necessary)?\.?",
        r"leave your answers in surd form(?: if necessary)?\.?",
        r"if an equation has no real roots,? state so\.?",
        r"if necessary\.?",
    ]

    def _stem_tokens(stem_lines):
        # Shared instruction boilerplate (identical across sibling questions)
        # must not dominate overlap; strip the phrases, score on equations.
        cleaned = []
        for ln in stem_lines:
            s = ln
            for ph in _INSTR_PHRASES:
                s = re.sub(ph, " ", s, flags=re.I)
            cleaned.append(s)
        toks = _eq_tokens("\n".join(cleaned))
        return toks if toks else _eq_tokens("\n".join(stem_lines))

    def _seg_score(stem_lines, seg_lines):
        st = _stem_tokens(stem_lines)
        sg = _eq_tokens("\n".join(seg_lines[:3]))
        if not st or not sg:
            return 0.0
        inter = len(set(st) & set(sg))
        return inter / max(1, min(len(set(st)), len(set(sg))))

    used_segs = set()
    # MCQ stems pair strictly by number; consume those segments first.
    mcq_assignment = {}
    for si, s in enumerate(stems):
        if s["opts"] and s["orig_qnum"] in segmap:
            mcq_assignment[si] = segmap[s["orig_qnum"]]
            used_segs.add(s["orig_qnum"])
    # Short stems: global greedy assignment by equation-token overlap
    # (source marking docs sometimes misnumber, e.g. Pearson Section Quiz 1.2
    # marking 3,4,5 actually answers quiz 4,5,6; quiz 3's solution is absent).
    short_assignment = {}
    _pairs = []
    for si, s in enumerate(stems):
        if s["opts"]:
            continue
        for cand_qn, cand_lines in segmap.items():
            if cand_qn in used_segs:
                continue
            sc = _seg_score(s["stem_lines"], cand_lines)
            if cand_qn == s["orig_qnum"]:
                sc += 0.30
            _pairs.append((sc, si, cand_qn))
    _pairs.sort(reverse=True)
    _assigned_stems = set()
    for sc, si, cand_qn in _pairs:
        if sc < 0.35 or si in _assigned_stems or cand_qn in used_segs:
            continue
        short_assignment[si] = segmap[cand_qn]
        _assigned_stems.add(si)
        used_segs.add(cand_qn)
    out = []
    for si, s in enumerate(stems):
        if s["opts"]:
            seg_lines = mcq_assignment.get(si) or []
        elif si in short_assignment:
            seg_lines = short_assignment[si]
        elif s["orig_qnum"] in segmap and s["orig_qnum"] not in used_segs:
            seg_lines = segmap.get(s["orig_qnum"]) or []
            used_segs.add(s["orig_qnum"])
        else:
            seg_lines = []
        mc_letter = None
        sol_lines = seg_lines
        if seg_lines:
            m_letter = re.match(r"^\s*([A-D])\s*$", seg_lines[0].strip()) or re.match(r"^\s*([A-D])\s{2,}", seg_lines[0])
            # Marking first remainder often is just the letter (number stripped by map parser).
            if seg_lines[0].strip() in ("A", "B", "C", "D"):
                mc_letter = seg_lines[0].strip()
                sol_lines = seg_lines[1:]
        sol_raw = strip_mark_tokens("\n".join(sol_lines), is_analysis=True) if sol_lines else ""
        out.append({
            "orig_qnum": s["orig_qnum"], "stem_lines": s["stem_lines"], "opts": s["opts"],
            "ans_raw": None, "sol_raw": sol_raw or None, "mc_letter": mc_letter,
            "has_drawing": s.get("has_drawing", False), "_derive_from_sol": mc_letter is None,
        })
    return out


def items_qbw(qs_sol_blocks):
    pre = p1b._preprocess_blocks_for_parse(strip_nf_blocks(qs_sol_blocks))
    items = []
    cur = None
    level = 1
    sec = None
    state = "stem"

    def flush():
        nonlocal cur
        if cur and (cur["stem_lines"] or cur["sol_lines"]):
            items.append(cur)
        cur = None

    for blk in pre:
        if blk.get("type") == "tbl":
            if cur is not None:
                tt = _table_text(blk)
                if tt.strip():
                    (cur["stem_lines"] if state == "stem" else cur["sol_lines"]).append(tt)
            continue
        raw = blk.get("text", "")
        mt = match_text_of(raw)
        if not mt:
            if cur is not None and TAG_RE.search(raw):
                (cur["stem_lines"] if state == "stem" else cur["sol_lines"]).append(raw.strip())
                cur["has_drawing"] = True
            continue
        m_lv = re.match(r"^Level\s+(\d)\s+Questions?\s*$", mt, re.I)
        if m_lv:
            flush()
            level = int(m_lv.group(1))
            state = "stem"
            continue
        m_sec = re.match(r"^§\s*(\d\.\d)\s+(.*)$", mt) or re.match(r"^§\s*(\d\.\d)\s*$", mt)
        if m_sec:
            flush()
            sec = m_sec.group(1)
            state = "stem"
            continue
        if re.match(r"^Chapter\s+\d+\b", mt):
            continue
        m_id = re.match(r"^\((4A\d{2}[A-Z]\d{3})\)\s*(.*)$", mt)
        if m_id:
            flush()
            cur = {
                "orig_id": m_id.group(1), "level": level, "sec": sec,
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
            m_opt = OPT_LINE_RE.match(re.sub(r"^\[\[DRAWING\]\]\s*", "", raw.strip()))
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
        sol_raw = strip_mark_tokens("\n".join(it["sol_lines"]), is_analysis=True)
        out.append({
            "orig_qnum": 0, "orig_id": it["orig_id"], "sec": it["sec"] or "1.1", "level": it["level"],
            "stem_lines": it["stem_lines"], "opts": it["opts"],
            "ans_raw": None, "sol_raw": sol_raw or None, "mc_letter": None,
            "has_drawing": it["has_drawing"], "_derive_from_sol": True,
        })
    return out


QB_LEAF_CAP = 99


def _qb_plan(q_sources, by_pair):
    """QB leaves follow SEC_TITLES. A section over QB_LEAF_CAP (two-digit seq limit) is
    split by QBW Level 1/2/3, and any level still over the cap is chunked by 99."""
    raw_by_src = {}
    for qs in q_sources:
        roles = by_pair.get(("qb", qs.get("pair_key", "")), {})
        sol_s = roles.get("solution")
        sd = load_draft(sol_s["key"]) if sol_s else load_draft(qs["key"])
        raw_by_src[qs["key"]] = items_qbw(sd["blocks"])
    sec_total = collections.Counter()
    sec_level = collections.Counter()
    for its in raw_by_src.values():
        for ri in its:
            sec_total[ri["sec"]] += 1
            sec_level[(ri["sec"], ri["level"])] += 1
    leaf_order = []
    titles = {}
    for sec in SEC_ORDER:
        base = SEC_TITLES[sec]
        if sec_total[sec] <= QB_LEAF_CAP:
            leaf_order.append(base)
            continue
        for lv in (1, 2, 3):
            n = sec_level[(sec, lv)]
            parts = -(-n // QB_LEAF_CAP)
            for k in range(parts):
                titles[(sec, lv, k)] = f"{base} (L{lv})" if parts == 1 else f"{base} (L{lv} part {k + 1})"
                leaf_order.append(titles[(sec, lv, k)])
    seen = collections.Counter()
    for its in raw_by_src.values():
        for ri in its:
            sec = ri["sec"]
            if sec_total[sec] <= QB_LEAF_CAP:
                ri["_leaf"] = SEC_TITLES.get(sec)
                continue
            slot = seen[(sec, ri["level"])]
            seen[(sec, ri["level"])] += 1
            ri["_leaf"] = titles.get((sec, ri["level"], slot // QB_LEAF_CAP))
    split = {SEC_TITLES[s]: sec_total[s] for s in SEC_ORDER if sec_total[s] > QB_LEAF_CAP}
    print(f"[QB] leaves={len(leaf_order)} split={split}")
    return leaf_order, raw_by_src


def _mcq_answers_map(blocks) -> dict:
    txt = []
    for blk in blocks:
        if blk.get("type") == "tbl":
            for row in blk.get("rows") or []:
                txt.extend(row)
        else:
            txt.append(blk.get("text", ""))
    joined = "\n".join(txt)
    return {int(n): letter for n, letter in re.findall(r"(\d{1,3})\.\s*([A-D])\b", joined)}


def items_mcq_training(q_blocks, ans_blocks, sol_blocks):
    pre = p1b._preprocess_blocks_for_parse(strip_nf_blocks(q_blocks))
    ans_map = _mcq_answers_map(ans_blocks) if ans_blocks else {}
    sol_map = parse_numbered_map(sol_blocks) if sol_blocks else {}
    groups = []  # (qnum, [blocks])
    cur = None
    for blk in pre:
        if blk.get("type") == "p":
            mt = match_text_of(blk.get("text", ""))
            m_q = re.match(r"^Question\s+(\d+)\b\s*([^\n]*)", mt)
            if m_q:
                cur = (int(m_q.group(1)), [])
                groups.append(cur)
                rest_lines = [m_q.group(2).strip()] + [ln.strip() for ln in mt.split("\n")[1:] if ln.strip()]
                for rl in rest_lines:
                    if rl:
                        cur[1].append({"type": "p", "text": rl})
                continue
        if cur is not None:
            cur[1].append(blk)
    out = []
    for qn, blks in groups:
        # Split stem vs options: a 4-cell table => options; otherwise last 4 paras => options.
        paras = [(i, b) for i, b in enumerate(blks) if b.get("type") == "p" and match_text_of(b.get("text", ""))]
        tbl_idx = [i for i, b in enumerate(blks) if b.get("type") == "tbl"]
        opts = {}
        stem_lines = []
        opt_raws = []
        tbl_done = False
        for i, b in enumerate(blks):
            if b.get("type") == "tbl":
                cells = [c.strip() for row in (b.get("rows") or []) for c in row if c.strip()]
                if len(cells) == 4 and not tbl_done:
                    opt_raws = cells
                    tbl_done = True
                else:
                    stem_lines.append(_table_text(b))
                continue
            if not match_text_of(b.get("text", "")) and "[[IMG:" not in b.get("text", ""):
                continue
            stem_lines.append(b.get("text", "").strip())
        if not tbl_done:
            # Expand possible inline-option paras, then take last 4 as options.
            expanded = []
            for ln in stem_lines:
                in_opts = p1b.parse_inline_options_1b(ln)
                if in_opts and len(in_opts) >= 2 and re.match(r"^[A-D]\.", ln.strip()):
                    expanded.extend(v for _, v in in_opts)
                else:
                    expanded.append(ln)
            if len(expanded) >= 5:
                opt_raws = expanded[-4:]
                stem_lines = expanded[:-4]
            elif len(expanded) == 4:
                opt_raws = expanded
                stem_lines = []
            else:
                opt_raws = []
        for idx, ov in enumerate(opt_raws[:4]):
            opts[chr(ord("A") + idx)] = ov
        _ = paras  # (kept for clarity; IMG-only option paras now included via stem_lines below)
        seg = sol_map.get(qn) or []
        mc_letter = ans_map.get(qn)
        sol_lines = seg
        if seg and seg[0].strip() in ("A", "B", "C", "D"):
            mc_letter = mc_letter or seg[0].strip()
            sol_lines = seg[1:]
        sol_raw = strip_mark_tokens("\n".join(sol_lines), is_analysis=True) if sol_lines else ""
        if not mc_letter and sol_raw:
            m_ans = re.search(r"(?:the\s+)?answer\s+is\s+([A-D])\b", sol_raw, re.I)
            if m_ans:
                mc_letter = m_ans.group(1).upper()
        out.append({
            "orig_qnum": qn, "stem_lines": stem_lines, "opts": opts,
            "ans_raw": None, "sol_raw": sol_raw or None, "mc_letter": mc_letter,
            "has_drawing": any("[[DRAWING" in ln for ln in stem_lines),
        })
    return out


def items_exam_focus(q_blocks, sol_blocks):
    stems = parse_numbered_stems(q_blocks)
    sol_map = {}
    if sol_blocks:
        for blk in sol_blocks:
            if blk.get("type") != "tbl":
                continue
            for row in blk.get("rows") or []:
                if not row:
                    continue
                cell0 = re.sub(r"^\s*(?:" + TAG_RE.pattern + r"\s*)+", "", row[0].replace("\r", ""))
                m_q = re.match(r"^\s*(\d{1,3})\.\s*(.*)$", cell0, re.S)
                if m_q:
                    qn = int(m_q.group(1))
                    sol_map[qn] = m_q.group(2)
                elif sol_map:
                    last = max(sol_map.keys())
                    sol_map[last] = sol_map[last] + "\n" + cell0
    out = []
    for s in stems:
        seg = sol_map.get(s["orig_qnum"], "")
        mc_letter = None
        m_ans = re.search(r"Answer\s*:\s*([A-D])\b", seg)
        if m_ans:
            mc_letter = m_ans.group(1).upper()
            seg = re.sub(r"^\s*Answer\s*:\s*[A-D]\s*\n?", "", seg)
        sol_raw = strip_mark_tokens(seg, is_analysis=True) if seg.strip() else ""
        out.append({
            "orig_qnum": s["orig_qnum"], "stem_lines": s["stem_lines"], "opts": s["opts"],
            "ans_raw": None, "sol_raw": sol_raw or None, "mc_letter": mc_letter,
            "has_drawing": s.get("has_drawing", False), "_derive_from_sol": mc_letter is None,
        })
    return out


GROUP_HEADERS_ADDREV = [
    (re.compile(r"^Level\s+(\d)\s*$", re.I), lambda m: f"L{m.group(1)}"),
    (re.compile(r"^Multiple Choice Questions\s*$", re.I), "MCQ"),
]


def _truncate_sol_bleed(lines, qn, stem_text):
    """Cut solution-segment bleed from later questions (numbering resets in
    grouped Sol docs can merge following questions into one segment)."""
    if not lines:
        return lines
    out = []
    seen_labels = set()
    for i, ln in enumerate(lines):
        if i > 0:
            m = re.match(r"^\s*(\d{1,3})\.\s", ln)
            if m and int(m.group(1)) > qn:
                break
            m2 = re.match(r"^\s*\(([a-z])\)\s", ln)
            if m2 and m2.group(1) not in seen_labels and f"({m2.group(1)})" not in stem_text:
                break
        m2 = re.match(r"^\s*\(([a-z])\)\s", ln)
        if m2:
            seen_labels.add(m2.group(1))
        out.append(ln)
    return out


def items_grouped(stem_blocks, ans_blocks, sol_blocks, group_headers):
    stems = parse_numbered_stems(stem_blocks, group_headers=group_headers)
    ans_map = parse_numbered_map(ans_blocks, group_headers=group_headers) if ans_blocks else {}
    sol_map = parse_numbered_map(sol_blocks, group_headers=group_headers) if sol_blocks else {}
    out = []
    for s in stems:
        g = s.get("group", "main")
        qn = s["orig_qnum"]
        ans_lines = ans_map.get((g, qn)) or ans_map.get(qn) or []
        sol_lines = _truncate_sol_bleed(
            sol_map.get((g, qn)) or sol_map.get(qn) or [], qn, "\n".join(s.get("stem_lines") or [])
        )
        mc_letter = None
        if g == "MCQ":
            joined = " ".join(ans_lines)
            m_letter = re.search(r"\b([A-D])\b", joined)
            mc_letter = m_letter.group(1) if m_letter else None
        out.append({
            "orig_qnum": qn, "group": g, "stem_lines": s["stem_lines"], "opts": s["opts"],
            "ans_raw": ("\n".join(ans_lines).strip() or None) if ans_lines else None,
            "sol_raw": (strip_mark_tokens("\n".join(sol_lines), is_analysis=True) or None) if sol_lines else None,
            "mc_letter": mc_letter, "has_drawing": s.get("has_drawing", False),
        })
    return out


def items_basic_enhanced(stem_blocks, ans_blocks, sol_blocks, sec_code):
    group_headers = [(re.compile(r"^(?:Basic|Enhanced) Worksheet\s+(\d\.\d)\s*$", re.I), lambda m: m.group(1))]
    stems = parse_numbered_stems(stem_blocks)
    ans_map = parse_numbered_map(ans_blocks, group_headers=group_headers) if ans_blocks else {}
    sol_map = parse_numbered_map(sol_blocks, group_headers=group_headers) if sol_blocks else {}
    out = []
    for s in stems:
        qn = s["orig_qnum"]
        ans_lines = ans_map.get((sec_code, qn)) or []
        sol_lines = _truncate_sol_bleed(
            sol_map.get((sec_code, qn)) or [], qn, "\n".join(s.get("stem_lines") or [])
        )
        out.append({
            "orig_qnum": qn, "stem_lines": s["stem_lines"], "opts": s["opts"],
            "ans_raw": ("\n".join(ans_lines).strip() or None) if ans_lines else None,
            "sol_raw": (strip_mark_tokens("\n".join(sol_lines), is_analysis=True) or None) if sol_lines else None,
            "mc_letter": None, "has_drawing": s.get("has_drawing", False),
        })
    return out


def parse_lesson_ans(blocks):
    """{sec: {'checks': [[lines], ...], 'tries': {token: [lines]}}}"""
    pre = p1b._preprocess_blocks_for_parse(strip_nf_blocks(blocks))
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
            if cur_lines is not None:
                tt = _table_text(blk)
                if tt.strip():
                    cur_lines.append(tt)
            continue
        raw = blk.get("text", "")
        mt = match_text_of(raw).replace("’", "'")
        if not mt:
            continue
        m_sec = re.match(r"^Lesson Worksheet\s+(\d\.\d)\s*$", mt)
        if m_sec:
            flush()
            sec = m_sec.group(1)
            result.setdefault(sec, {"checks": [], "tries": {}})
            kind = None
            continue
        if re.match(r"^Let's Check\s*$", mt):
            flush()
            kind = "check"
            cur_lines = []
            continue
        if re.match(r"^Example\s*$", mt):
            flush()
            kind = "example"
            cur_lines = []
            continue
        if re.match(r"^Let's Try\s*$", mt):
            flush()
            kind = "try"
            cur_lines = []
            cur_token = None
            continue
        if sec is None or kind is None:
            continue
        if kind in ("example", "try"):
            # Entries look like "3.\t(a) ..." or "4.1\t(a) ..." (no trailing dot on dotted tokens).
            m_entry = re.match(r"^(\d+\.\d+|\d+\.)\s*(.*)$", mt)
            if m_entry:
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


def _strip_inline_answers(text: str) -> str:
    # "(a) terminating decimals?  $-5/2$  (b) recurring decimals?  $4/3,...$"
    parts = re.split(r"(?=\([a-z]\))", text)
    out = []
    for part in parts:
        if "?" in part:
            head, _sep, _tail = part.partition("?")
            out.append(head + "?")
        else:
            out.append(part)
    return "".join(out)


def _parse_try_cell(cell_text: str):
    """Return (token, stem_lines, sol_lines) from a Let's Try table cell."""
    lines = [ln.rstrip() for ln in cell_text.split("\n")]
    token = None
    stem_lines = []
    segs = []  # (label, [lines])
    cur_seg = None
    for ln in lines:
        stripped = ln.strip()
        m_try = re.search(r"Let's Try\s*(\d+(?:\.\d+)?)", stripped.replace("’", "'"))
        if m_try and token is None:
            token = m_try.group(1)
            continue
        m_part = re.match(r"^\(([a-z])\)\s*(.*)$", stripped)
        if m_part:
            cur_seg = (m_part.group(1), [m_part.group(2).strip()] if m_part.group(2).strip() else [])
            segs.append(cur_seg)
            continue
        if cur_seg is None:
            if stripped:
                stem_lines.append(stripped)
        else:
            cur_seg[1].append(ln.strip())
    stem_out = list(stem_lines)
    sol_out = []
    for lbl, seg_lines in segs:
        # Split expr vs solution at a "Solution" marker line/token.
        expr_lines = []
        sol_lines = []
        in_sol = False
        for ln in seg_lines:
            if not in_sol:
                m_sol = re.match(r"^Solution\b\s*(.*)$", ln.strip())
                if m_sol:
                    in_sol = True
                    if m_sol.group(1).strip():
                        sol_lines.append(m_sol.group(1).strip())
                    continue
                # Inline "Solution" inside a line (expr + Solution + working on one line)
                if "Solution" in ln and ("Let" in ln or "∵" in ln or "i.e" in ln):
                    before, _s, after = ln.partition("Solution")
                    if before.strip():
                        expr_lines.append(before.strip())
                    in_sol = True
                    if after.strip():
                        sol_lines.append(after.strip())
                    continue
                expr_lines.append(ln)
            else:
                sol_lines.append(ln)
        expr = " ".join(x.strip() for x in expr_lines if x.strip())
        stem_out.append(f"({lbl}) {expr}".rstrip())
        sol_text = "\n".join(x for x in sol_lines if x.strip())
        sol_out.append(f"({lbl}) {sol_text}".rstrip() if sol_text.strip() else f"({lbl})")
    return token, stem_out, sol_out


_INLINE_NUM_SPLIT_RE = re.compile(r"(?<=_)\s+(?=\d{1,2}\.\s)|\t+(?=\d{1,2}\.\s)")


def _split_sequential_numbered(lines):
    """Group lines at sequential 'N.' starts (1., 2., ...); None unless >= 2 groups.
    Lines before the first marker are an intro repeated in every group."""
    flat = []
    for ln in lines:
        s = ln.strip()
        if s and "[[" not in s:
            flat.extend(p.strip() for p in _INLINE_NUM_SPLIT_RE.split(s) if p.strip())
        elif s:
            flat.append(s)
    intro, groups, nxt = [], [], 1
    for ln in flat:
        m = re.match(r"^(\d{1,2})\.\s", ln)
        if m and int(m.group(1)) == nxt:
            groups.append([ln])
            nxt += 1
        elif groups:
            groups[-1].append(ln)
        else:
            intro.append(ln)
    if len(groups) < 2:
        return None
    return [intro + g for g in groups]


def items_lesson_te(te_blocks, ans_by_sec, sec_code):
    pre = p1b._preprocess_blocks_for_parse(strip_nf_blocks(te_blocks))
    ans_entry = ans_by_sec.get(sec_code) or {"checks": [], "tries": {}}
    items = []
    check_buf = None  # list of blocks
    check_idx = 0

    def flush_check():
        nonlocal check_buf, check_idx
        if check_buf is None:
            return
        stem_lines = []
        for b in check_buf:
            if b.get("type") == "tbl":
                for row in b.get("rows") or []:
                    cells = [c.strip() for c in row]
                    if len(cells) >= 2:
                        stem_lines.append(" ".join(c for c in cells[:2] if c))
                    elif cells and cells[0]:
                        stem_lines.append(cells[0])
            else:
                t = b.get("text", "").strip()
                if t:
                    stem_lines.append(_strip_inline_answers(t))
        # Drop residual header echoes
        stem_lines = [ln for ln in stem_lines if not re.search(r"Let's Check\s*$", ln.replace("’", "'"))]
        if not any(ln.strip() for ln in stem_lines):
            check_buf = None
            return
        ans_lines = ans_entry["checks"][check_idx] if check_idx < len(ans_entry["checks"]) else []
        check_idx += 1
        q_groups = _split_sequential_numbered(stem_lines)
        a_groups = _split_sequential_numbered(ans_lines) if ans_lines else None
        if q_groups and (not ans_lines or (a_groups and len(a_groups) == len(q_groups))):
            for k, grp in enumerate(q_groups):
                ag = a_groups[k] if a_groups else None
                items.append({
                    "orig_qnum": check_idx, "stem_lines": grp, "opts": {},
                    "ans_raw": ("\n".join(ag).strip() or None) if ag else None,
                    "sol_raw": None, "mc_letter": None,
                    "has_drawing": any("[[DRAWING" in (b.get("text") or "") for b in check_buf if b.get("type") == "p"),
                    "_lesson_kind": "check",
                })
            check_buf = None
            return
        items.append({
            "orig_qnum": check_idx, "stem_lines": stem_lines, "opts": {},
            "ans_raw": ("\n".join(ans_lines).strip() or None) if ans_lines else None,
            "sol_raw": None, "mc_letter": None,
            "has_drawing": any("[[DRAWING" in (b.get("text") or "") for b in check_buf if b.get("type") == "p"),
            "_lesson_kind": "check",
        })
        check_buf = None

    for blk in pre:
        if blk.get("type") == "tbl":
            rows = blk.get("rows") or []
            flat = " ".join(c for row in rows for c in row)
            if "Let's Try" in flat.replace("’", "'"):
                flush_check()
                # locate Try column from first row containing the marker
                try_col = 1
                for row in rows:
                    for ci, cell in enumerate(row):
                        if "Let's Try" in cell.replace("’", "'"):
                            try_col = ci
                cell_texts = []
                for row in rows:
                    if try_col < len(row) and row[try_col].strip():
                        cell_texts.append(row[try_col].strip())
                # Single-column tables pack Example + Let's Try into one cell:
                # keep only the portion from the Let's Try marker onward.
                if rows and all(len(r) == 1 for r in rows):
                    _joined0 = "\n".join(cell_texts)
                    _m_try = re.search(r"Let's Try\s*\d", _joined0.replace("’", "'"))
                    if _m_try and _m_try.start() > 0:
                        cell_texts = [_joined0[_m_try.start():]]
                _joined = "\n".join(cell_texts)
                _m_tok = re.search(r"Let's Try\s*(\d+(?:\.\d+)?)", _joined.replace("’", "'"))
                _base_token = _m_tok.group(1) if _m_tok else None
                _lines = _joined.split("\n")
                _num_idx = [i for i, ln in enumerate(_lines) if i > 0 and re.match(r"^\s*\d{1,3}\.\s", ln)]
                if _base_token and len(_num_idx) >= 2 and f"{_base_token}.1" in ans_entry["tries"]:
                    _intro = "\n".join(_lines[:_num_idx[0]])
                    _bounds = _num_idx + [len(_lines)]
                    for _k in range(len(_num_idx)):
                        _slice = _intro + "\n" + "\n".join(_lines[_bounds[_k]:_bounds[_k + 1]])
                        _tok2, _stem2, _sol2 = _parse_try_cell(_slice)
                        _sub_token = f"{_base_token}.{_k + 1}"
                        _sub_ans = ans_entry["tries"].get(_sub_token)
                        items.append({
                            "orig_qnum": 0, "try_token": _sub_token, "stem_lines": _stem2, "opts": {},
                            "ans_raw": ("\n".join(_sub_ans).strip() or None) if _sub_ans else None,
                            "sol_raw": None, "mc_letter": None,
                            "has_drawing": any("[[DRAWING" in ln for ln in _stem2),
                            "_lesson_kind": "try", "_derive_from_sol": False,
                        })
                    continue
                token, stem_lines, sol_lines = _parse_try_cell(_joined)
                # Some Try cells pack several numbered exercises ("1. ... 2. ... 3. ...")
                # that the Ans doc keys as dotted tokens (8.1, 8.2, ...). Split them.
                _num_idx = [i for i, ln in enumerate(stem_lines) if re.match(r"^\d{1,3}\.\s", ln.strip())]
                if token and len(_num_idx) >= 2 and f"{token}.1" in ans_entry["tries"]:
                    intro = stem_lines[:_num_idx[0]]
                    bounds = _num_idx + [len(stem_lines)]
                    for k in range(len(_num_idx)):
                        sub_token = f"{token}.{k + 1}"
                        sub_ans = ans_entry["tries"].get(sub_token)
                        items.append({
                            "orig_qnum": 0, "try_token": sub_token,
                            "stem_lines": intro + stem_lines[bounds[k]:bounds[k + 1]], "opts": {},
                            "ans_raw": ("\n".join(sub_ans).strip() or None) if sub_ans else None,
                            "sol_raw": None, "mc_letter": None,
                            "has_drawing": any("[[DRAWING" in ln for ln in stem_lines),
                            "_lesson_kind": "try", "_derive_from_sol": False,
                        })
                    continue
                ans_lines = ans_entry["tries"].get(token) if token else None
                items.append({
                    "orig_qnum": 0, "try_token": token, "stem_lines": stem_lines, "opts": {},
                    "ans_raw": ("\n".join(ans_lines).strip() or None) if ans_lines else None,
                    "sol_raw": ("\n".join(sol_lines).strip() or None) if sol_lines else None,
                    "mc_letter": None,
                    "has_drawing": any("[[DRAWING" in ln for ln in stem_lines + sol_lines),
                    "_lesson_kind": "try", "_derive_from_sol": ans_lines is None,
                })
            else:
                if check_buf is not None:
                    check_buf.append(blk)
            continue
        raw = blk.get("text", "")
        mt = match_text_of(raw).replace("’", "'")
        if re.search(r"Let's Check\s*$", mt) or re.match(r"^Let's Check\b", mt):
            flush_check()
            check_buf = []
            tail = re.sub(r"^.*?Let's Check\s*", "", mt).strip()
            if tail:
                check_buf.append({"type": "p", "text": tail})
            continue
        if re.match(r"^(?:Key Points|Objectives:)\b", mt):
            flush_check()
            continue
        if check_buf is not None:
            check_buf.append(blk)
    flush_check()
    # Sequential renumber in doc order
    for i, it in enumerate(items, 1):
        it["orig_qnum"] = i
    return items


WORKING_START_RE = re.compile(r"^(?:By\s|From\s*\(|∴|∵|Let\b|Solution\b|Alternative\b|The given .*can be written)")
_EMPTY_ARRAY_RE = re.compile(r"(?:\\\\\s*)?\\begin\{array\}\{c\}\s*(?:\\\\\s*)?\\end\{array\}")
_EXPR_TASK_RE = re.compile(r"\b(?:Simplify|Expand|Factori[sz]e|Evaluate|Rationali[sz]e|Express)\b", re.I)
# Source: basic_enhanced_006 (4A01 Basic WS Ans_e), table of item 5 (a)-(e), 'The root(s)' column.
BASIC_ANS_OVERRIDE_03_05 = (
    "(a) $\\frac{3\\pm \\sqrt{5}}{2}$\n"
    "(b) $\\frac{4\\pm \\sqrt{28}}{2}$ (or $2\\pm \\sqrt{7}$)\n"
    "(c) $\\frac{-9\\pm \\sqrt{61}}{2}$\n"
    "(d) $\\frac{1}{3}$ or $-1$\n"
    "(e) no real roots"
)
FLOAT_SOL_RE = re.compile(r"\[\[DRAWING\s+(\$[^\]]*\\underline\{[^\]]*\$)\]\]")
EXAMPLE_BOX_RE = re.compile(r"\[\[DRAWING\s+(?:Do you remember|e\.g\.|◄)[^\]]*\]\]")
LEAD_TAG_RE = re.compile(r"^(?:\[\[(?:DRAWING|IMG)(?:[^\[\]]|\[[^\]]*\])*\]\]\s*)+")


def _take_float_sols(text, pool):
    """Strip floating worked-solution DRAWING tags (remedial TE sheets anchor answers
    as text boxes) and collect their LaTeX pieces for numeric matching. Worked
    examples and hint boxes are dropped outright."""
    def _keep(m):
        for piece in re.findall(r"\$([^$]*)\$", m.group(1)):
            if "\\underline{" in piece:
                pool.append(piece)
        return ""
    return FLOAT_SOL_RE.sub(_keep, EXAMPLE_BOX_RE.sub("", text or ""))


def _tex_group(t, i):
    if i >= len(t) or t[i] != "{":
        return None, i
    depth = 0
    for j in range(i, len(t)):
        if t[j] == "{":
            depth += 1
        elif t[j] == "}":
            depth -= 1
            if depth == 0:
                return t[i + 1:j], j + 1
    return None, i


def _tex_to_py(t):
    out = []
    i = 0
    while i < len(t):
        if t.startswith("\\frac", i):
            a, j = _tex_group(t, i + 5)
            b, k = _tex_group(t, j)
            if a is None or b is None:
                return None
            ra, rb = _tex_to_py(a), _tex_to_py(b)
            if ra is None or rb is None:
                return None
            out.append(f"(({ra})/({rb}))")
            i = k
        elif t.startswith("\\sqrt", i):
            a, j = _tex_group(t, i + 5)
            ra = _tex_to_py(a) if a is not None else None
            if ra is None:
                return None
            out.append(f"sqrt({ra})")
            i = j
        else:
            out.append(t[i])
            i += 1
    return "".join(out)


def _latex_num_value(src):
    """Numeric value of a constant surd/fraction LaTeX expression, or None."""
    t = src.replace("\\left", "").replace("\\right", "").replace("\\,", "")
    t = t.replace("\\times", "*").replace("\\div", "/").replace("\\cdot", "*")
    t = re.sub(r"\s+", "", t)
    t = _tex_to_py(t)
    if t is None:
        return None
    t = re.sub(r"\^\{([^{}]*)\}", r"**(\1)", t)
    t = re.sub(r"\^(\d+)", r"**\1", t)
    t = re.sub(r"(\d|\))(?=sqrt\(|\()", r"\1*", t)
    if re.search(r"[\\{}_a-zA-Z]", t.replace("sqrt", "")):
        return None
    try:
        return float(eval(t, {"__builtins__": {}}, {"sqrt": math.sqrt}))
    except Exception:
        return None


def _first_math_src(lines):
    for ln in lines:
        m = re.search(r"\$([^$]*)\$", ln)
        if m:
            return re.sub(r"(?:\\\\\s*)+$", "", m.group(1).strip()).strip()
    return None


def items_remedial(blocks):
    """Unified TE remedial walker: handles (a) one-question-per-para sheets with
    scaffold equation paras, (b) two-questions-per-line paras (WS09 style),
    (c) whole-sheet tables with bare number cells (WS15/22/67 style)."""
    pre = p1b._preprocess_blocks_for_parse(strip_nf_blocks(blocks))
    items = []
    cur = None
    active_instr = None  # (text, lo, hi)
    float_pool = []

    def flush():
        nonlocal cur
        if cur and (cur["lines"] or cur.get("instr")):
            items.append(cur)
        cur = None

    def start(qn, seed_text):
        nonlocal cur, active_instr
        flush()
        instr = None
        if active_instr and active_instr[1] <= qn <= active_instr[2]:
            instr = active_instr[0]
        elif active_instr and qn > active_instr[2]:
            active_instr = None
        cur = {"orig_qnum": qn, "lines": [], "instr": instr}
        if seed_text and seed_text.strip():
            cur["lines"].append(seed_text.strip())

    CELL_NUM_RE = re.compile(r"^(\d{1,3})\.(?:\s+(.*)|\s*)$", re.S)
    SEG_NUM_RE = re.compile(r"(?:^|\t+|\n|(?<=\]\]))(\d{1,3})(?:\.|(?=\t))(?:\s+|$)")

    for blk in pre:
        if blk.get("type") == "tbl":
            prev_items = {}
            for row in blk.get("rows") or []:
                row_items = {}
                cores = [_take_float_sols((cell or "").strip(), float_pool).strip() for cell in row]
                row_has_num = any(
                    c and CELL_NUM_RE.match(LEAD_TAG_RE.sub("", c)) and not re.match(r"^\d+\.\d", c)
                    for c in cores
                )
                for ci, core in enumerate(cores):
                    if not core:
                        continue
                    stripped = LEAD_TAG_RE.sub("", core)
                    m_cell = CELL_NUM_RE.match(stripped)
                    if m_cell and not re.match(r"^\d+\.\d", core):
                        start(int(m_cell.group(1)), m_cell.group(2) or "")
                        lead = core[:len(core) - len(stripped)].strip()
                        if lead:
                            cur["lines"].insert(0, lead)
                        if (m_cell.group(2) or "").strip():
                            row_items[ci] = cur
                        else:
                            row_items[ci + 1] = cur
                    elif not row_has_num and ci in prev_items:
                        prev_items[ci]["lines"].append(core)
                    elif cur is not None:
                        cur["lines"].append(core)
                prev_items = row_items
            continue
        raw = _take_float_sols(blk.get("text", ""), float_pool)
        mt = match_text_of(raw)
        if not mt:
            if cur is not None and TAG_RE.search(raw):
                cur["lines"].append(raw.strip())
            continue
        if CUSTOM_SKIP_RE.match(mt):
            continue
        m_instr = INSTR_RANGE_RE.match(mt)
        if m_instr and len(m_instr.group(1)) >= 12 and not Q_START_RE.match(mt):
            flush()
            active_instr = (mt, int(m_instr.group(2)), int(m_instr.group(3)))
            continue
        # Multi-question paragraph segmentation ("1.\t$...$\t2.\t$...$").
        matches = list(SEG_NUM_RE.finditer(raw))
        seg_qns = [int(m.group(1)) for m in matches]
        sequential = bool(seg_qns) and all(seg_qns[i] + 1 == seg_qns[i + 1] for i in range(len(seg_qns) - 1))
        at_start = bool(matches) and matches[0].start() == 0
        if matches and (at_start or sequential) and len(seg_qns) >= 1:
            for i, m in enumerate(matches):
                end = matches[i + 1].start() if i + 1 < len(matches) else len(raw)
                seed = raw[m.end():end].strip().strip("\t").strip()
                # Text before the first number on a non-start para is a stem continuation.
                if i == 0 and m.start() > 0 and cur is not None:
                    pre_text = raw[:m.start()].strip().strip("\t").strip()
                    if pre_text:
                        cur["lines"].append(pre_text)
                start(seg_qns[i], seed)
            continue
        if cur is None:
            continue
        cur["lines"].append(raw.strip())
    flush()

    out = []
    for it in items:
        flat = []
        for ln in it["lines"]:
            flat.extend(x.strip() for x in ln.split("\n") if x.strip())
        instr = it.get("instr")
        stem_lines = []
        sol_lines = []
        # Two-formula single-line cells: "$expr$ / $=\\underline{ans}$" -> split at 2nd span.
        _split_done = False
        for _idx, _ln in enumerate(flat):
            _spans = list(re.finditer(r"\$[^$]*\$", _ln))
            if len(_spans) >= 2 and "\\underline{" in _ln[_spans[0].end():]:
                if instr:
                    stem_lines.append(instr)
                stem_lines.extend(flat[:_idx])
                stem_lines.append(_ln[:_spans[0].end()])
                sol_lines = [_ln[_spans[1].start():]] + flat[_idx + 1:]
                _split_done = True
                break
        if _split_done:
            out.append({
                "orig_qnum": it["orig_qnum"], "stem_lines": stem_lines, "opts": {},
                "ans_raw": None, "sol_raw": ("\n".join(sol_lines).strip() or None) if sol_lines else None,
                "mc_letter": None,
                "has_drawing": any("[[DRAWING" in ln or "[[IMG:" in ln for ln in stem_lines),
                "_derive_from_sol": True,
            })
            continue
        math_idx = None
        inner = None
        expr = None
        for idx in range(min(3, len(flat))):
            mm = re.match(r"^\$([^$]*)\$\s*$", flat[idx])
            if not mm:
                continue
            cand = _EMPTY_ARRAY_RE.sub("", mm.group(1)).strip()
            if "\\begin{" in cand:
                continue
            chunks = [c.strip() for c in cand.split("\\\\") if c.strip()]
            if len(chunks) >= 2:
                cexpr = chunks[0]
            elif "\\underline{" in cand:
                ul = cand.find("\\underline{")
                eq = cand.rfind("=", 0, ul)
                cexpr = cand[:eq].strip() if eq > 0 else ""
            else:
                cexpr = ""
            if cexpr:
                math_idx, inner, expr = idx, cand, cexpr
                break
        if math_idx is not None:
            task_txt = instr or " ".join(flat[:math_idx])
            if "=" in expr and _EXPR_TASK_RE.search(task_txt):
                expr = expr.split("=")[0].strip()
            if instr:
                stem_lines.append(instr)
            stem_lines.extend(flat[:math_idx])
            stem_lines.append(f"${expr}$")
            sol_lines = [f"${inner}$"] + flat[math_idx + 1:]
        if math_idx is None:
            in_sol = False
            body = []
            for ln in flat:
                if not in_sol and body and (WORKING_START_RE.match(ln) or ln.lstrip().startswith("$") or "\\underline{" in ln):
                    in_sol = True
                body.append(ln)
                if in_sol:
                    sol_lines.append(ln)
                else:
                    stem_lines.append(ln)
            if instr:
                stem_lines = [instr] + stem_lines
        out.append({
            "orig_qnum": it["orig_qnum"], "stem_lines": stem_lines, "opts": {},
            "ans_raw": None, "sol_raw": ("\n".join(sol_lines).strip() or None) if sol_lines else None,
            "mc_letter": None,
            "has_drawing": any("[[DRAWING" in ln or "[[IMG:" in ln for ln in stem_lines),
            "_derive_from_sol": True,
        })
    if float_pool:
        used = set()
        for ro in out:
            if ro.get("sol_raw") and "\\underline{" in ro["sol_raw"]:
                continue
            qv = _latex_num_value(_first_math_src(ro["stem_lines"]) or "")
            if qv is None:
                continue
            for pi, piece in enumerate(float_pool):
                if pi in used:
                    continue
                uls = _extract_underlines(piece)
                av = _latex_num_value(uls[-1]) if uls else None
                if av is not None and abs(av - qv) < 1e-9:
                    ro["sol_raw"] = f"${piece}$"
                    ro["_derive_from_sol"] = True
                    used.add(pi)
                    break
    return out

def _split_remedial_segment(cell_text: str):
    lines = [ln.strip() for ln in cell_text.split("\n")]
    stem_lines = []
    sol_lines = []
    in_sol = False
    for ln in lines:
        if not in_sol and stem_lines and WORKING_START_RE.match(ln):
            in_sol = True
        if in_sol:
            sol_lines.append(ln)
        elif ln:
            stem_lines.append(ln)
    return stem_lines, sol_lines


# ---------------------------------------------------------------------------
# Item -> ChapterBuilder conversion (shared tail logic, adapted from 3A_TR)
# ---------------------------------------------------------------------------

class ItemCtx:
    def __init__(self, stats):
        self.stats = stats
        self.min_page = {}  # entry_key -> last located page (monotonic)


def _load_override(name: str):
    path = os.path.join(ROOT, "books", BOOK_ID, name)
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


ANSWER_OVERRIDES = _load_override("answer_overrides.json")
FORMULA_IMAGE_TEXT = _load_override("formula_image_text.json")
# Publisher-verified identical options (source-parallel options B and C print
# identically in the original paper; audited via meta.allow_dup_options).
ALLOW_DUP_OPTIONS = {"term_exam_term_exam_06_35"}
ALLOW_UNSPLIT_SUBPARTS = set(_load_override("allow_unsplit.json").keys())
FIGURE_CROPS = _load_override("figure_crops.json")
FIGURE_EXCEPTIONS = _load_override("figure_text_exceptions.json")
ICON_EXCLUSIONS = _load_override("icon_exclusions.json")
SOURCE_MD5 = {}
_CROP_SOURCE = {"mod": None}


def _match_key(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def _crop_specs(qid: str) -> list:
    spec = FIGURE_CROPS.get(qid) or []
    return [spec] if isinstance(spec, dict) else list(spec)


def _check_match(qid: str, spec: dict, stem_txt: str) -> None:
    want = _match_key(spec.get("match", ""))
    if want and want[:40] not in _match_key(stem_txt):
        raise ValueError(f"{qid}: override match not found in stem: {spec.get('match')!r}")


def _clean_opt_segment(seg: str) -> str:
    seg = (seg or "").strip()
    if seg.startswith("|"):
        seg = seg.strip("|").strip()
        seg = re.sub(r"\s*\|\s*", " ; ", seg).strip()
    return seg.strip(" |").strip()


def _split_embedded_options(text: str):
    """Split A./B./C./D. option segments embedded in stem text (any order,
    last-letter-first two-column layouts included). Returns (opts, new_stem);
    opts is None unless exactly one segment per letter A-D is found."""
    matches = list(re.finditer(r"(?:^|(?<=\t))[ \t]*([A-D])\.\s*", text or "", re.M))
    if len(matches) != 4 or sorted(m.group(1) for m in matches) != ["A", "B", "C", "D"]:
        return None, text
    ordered = sorted(matches, key=lambda m: m.start())
    preamble = text[:ordered[0].start()].rstrip()
    lines = preamble.split("\n")
    while lines and lines[-1].strip().startswith("|"):
        lines.pop()
    new_stem = "\n".join(lines).strip()
    opts = {}
    for i, m in enumerate(ordered):
        end = ordered[i + 1].start() if i + 1 < len(ordered) else len(text)
        opts[m.group(1)] = _clean_opt_segment(text[m.end():end])
    return opts, new_stem


_GRAPHIC_OPTS_RE = re.compile(r"(?:^|\n)\s*A\.\s*B\.\s*C\.\s*D\.\s*$")


def _pipe_run_to_array(rows):
    """Convert a run of pipe-table lines to a KaTeX display array, or None to
    keep the pipe text (wide/text-heavy tables that math mode would mangle)."""
    parsed = []
    for ln in rows:
        cells = [c.strip() for c in ln.split("|")]
        parsed.append(cells)
    # Drop a uniform leading/trailing empty edge cell (leading-pipe artifact).
    if parsed and all(r and r[0] == "" for r in parsed):
        parsed = [r[1:] for r in parsed]
    if parsed and all(r and r[-1] == "" for r in parsed):
        parsed = [r[:-1] for r in parsed]
    if not parsed or not parsed[0]:
        return None
    cols = len(parsed[0])
    if cols < 2 or cols > 14 or len(parsed) > 14:
        return None
    if len(parsed) == 1 and cols < 3:
        return None
    if any(len(r) != cols for r in parsed):
        return None
    clean = []
    for r in parsed:
        crow = []
        for cell in r:
            if len(cell) > 18 or len(cell.split()) > 3:
                return None
            if "___" in cell:
                return None
            if re.search(r"[\u4e00-\u9fff]", cell):
                return None
            c = cell.replace("\\$", "")
            m = re.fullmatch(r"\$(.+)\$", c, re.S)
            if m:
                c = m.group(1).strip()
            c = c.replace("$", "")
            if re.search(r"\\(?![a-zA-Z%&])", c):
                return None
            c = re.sub(r"(?<!\\)%", r"\%", c)
            c = re.sub(r"(?<!\\)&", r"\&", c)
            if len(c) > 1 and re.fullmatch(r"[A-Za-z][A-Za-z ]*", c):
                c = r"\text{" + c.strip() + "}"
            crow.append(c)
        clean.append(crow)
    # Rows after the first that start with a part label "(b)" belong to separate
    # sub-questions: converting them into one array would let the builder split
    # inside the array. Decline whole-run conversion; per-row fallback applies.
    if len(clean) > 1 and any(
        re.match(r"^\([a-z]\)(?:\s|$)", r[0]) for r in clean[1:]
    ):
        return None
    # A leading "(a) " part label glued to the first cell must stay OUTSIDE the
    # array, or the builder's part-splitting can no longer see it.
    label_prefix = ""
    m_lab = re.match(r"^\(([a-z])\)(?:\s+(.*))?$", clean[0][0], re.S)
    if m_lab:
        label_prefix = f"({m_lab.group(1)}) "
        clean[0][0] = (m_lab.group(2) or "").strip()
    # Any remaining standalone part label inside the cells (e.g. layout tables
    # holding "(a) | <img> | (b) | <img>") would let the builder split inside
    # the array; keep such runs as pipe text.
    if any(re.search(r"(?:^|\s)\([a-z]\)(?:\s|$)", c) for r in clean for c in r):
        return None
    colspec = "c|" + "c" * (cols - 1)
    segs = [" & ".join(r) for r in clean]
    if len(segs) > 1:
        body = segs[0] + r" \\ \hline " + r" \\ ".join(segs[1:])
    else:
        body = segs[0]
    return label_prefix + r"$$\begin{array}{" + colspec + "}" + body + r"\end{array}$$"


def _convert_pipe_tables(text):
    if not text or "|" not in text:
        return text
    lines = text.split("\n")
    out = []
    i = 0
    while i < len(lines):
        if "|" in lines[i]:
            j = i
            rows = []
            while j < len(lines) and "|" in lines[j]:
                rows.append(lines[j])
                j += 1
            conv = _pipe_run_to_array(rows)
            if conv:
                out.append(conv)
                i = j
                continue
            if len(rows) > 1:
                # Multi-row table we decline to convert as a whole: keep it
                # intact, except rows that are independent "(a) ..." sub-parts
                # (convert those one by one; the builder splits parts later).
                for r in rows:
                    if re.match(r"^\s*\|?\s*\([a-z]\)(?:\s|\|)", r):
                        conv1 = _pipe_run_to_array([r])
                        out.append(conv1 if conv1 else r)
                    else:
                        out.append(r)
                i = j
                continue
        out.append(lines[i])
        i += 1
    return "\n".join(out)


def _substitute_formula_images(raw: str) -> str:
    """Replace mapped olepreview/formula screenshots with inline LaTeX (or ''
    for redundant trailing echoes already present as text)."""
    if not raw or not FORMULA_IMAGE_TEXT:
        return raw
    for fname, latex in FORMULA_IMAGE_TEXT.items():
        tag = f"[[IMG:{fname}]]"
        if tag in raw:
            raw = raw.replace(tag, f"${latex}$" if latex else "")
    return raw


_ROMAN_LABELS = ["i", "ii", "iii", "iv", "v", "vi"]


def _label_occurrences(text, labels):
    """First occurrences (in order) of each label token preceded by start/space."""
    res = []
    idx = 0
    for m in re.finditer(r"\(([a-z]{1,3})\)\s*(?=\S)", text or ""):
        if idx < len(labels) and m.group(1) == labels[idx] and (
            m.start() == 0 or text[m.start() - 1] in " \t\n"
        ):
            res.append(m)
            idx += 1
    return res


def _segmentize_parts(text):
    """Split text into (prefix, [(path, body)]) by first-occurrence part labels.
    Paths are 'a'..'f' top-level or 'b(i)' nested. None if <2 parts found."""
    if not text:
        return None
    tops = _label_occurrences(text, ["a", "b", "c", "d", "e", "f", "g", "h"])
    if len(tops) < 2:
        rom = _label_occurrences(text, _ROMAN_LABELS)
        if len(rom) < 2:
            return None
        segs = []
        for i, m in enumerate(rom):
            end = rom[i + 1].start() if i + 1 < len(rom) else len(text)
            segs.append((m.group(1), text[m.end():end].strip()))
        return text[:rom[0].start()].strip(), segs
    segs = []
    for i, m in enumerate(tops):
        end = tops[i + 1].start() if i + 1 < len(tops) else len(text)
        seg_text = text[m.end():end]
        rom = _label_occurrences(seg_text, _ROMAN_LABELS)
        if len(rom) >= 2:
            pre = seg_text[:rom[0].start()].strip()
            for j, rm in enumerate(rom):
                r_end = rom[j + 1].start() if j + 1 < len(rom) else len(seg_text)
                sub = seg_text[rm.end():r_end].strip()
                body = (pre + " " + sub).strip() if j == 0 and pre else sub
                segs.append((f"{m.group(1)}({rm.group(1)})", body))
        else:
            segs.append((m.group(1), seg_text.strip()))
    return text[:tops[0].start()].strip(), segs


def _neutralize_repeat_labels(body: str) -> str:
    # Rewrite repeat line-start part labels inside a segment to bracket form
    # so neither the builder splitter nor the audit unsplit check re-triggers.
    return re.sub(r"(?m)^(\s*)\(([a-z]{1,3})\)\s+", r"\1[\2] ", body or "")


def _rebuild_flattened(prefix, flat):
    """flat: [(display_label_or_None, body)] -> sequential (a)(b)(c)... text."""
    parts = []
    for i, (disp, body) in enumerate(flat):
        lab = chr(ord("a") + i)
        body2 = _neutralize_repeat_labels(body) if body.strip() else "\u200b"
        txt = f"({lab})" + (f" ({disp})" if disp else "") + (f" {body2}" if body2 else "")
        parts.append(txt.rstrip())
    return (prefix + "\n" if prefix else "") + "\n".join(parts)


def _to_flat(segs):
    flat = []
    for path, body in segs:
        m = re.fullmatch(r"[a-z]\(([a-z]{1,3})\)", path)
        flat.append((m.group(1) if m else None, body))
    return flat


def _mirror_flatten(text, stem_segs):
    """Segmentize ans/sol by the same label paths as the stem and rebuild with
    identical flattened labels. Unlabeled text is returned unchanged."""
    seg = _segmentize_parts(text)
    if not seg:
        return text
    _, asegs = seg
    amap = {}
    for path, body in asegs:
        amap.setdefault(path, body)
    # Top-level fallback: an ans segment for top 'b' without nested split maps
    # to its first flattened sub-part.
    flat = []
    for path, _ in stem_segs:
        disp_m = re.fullmatch(r"[a-z]\(([a-z]{1,3})\)", path)
        disp = disp_m.group(1) if disp_m else None
        if path in amap:
            flat.append((disp, amap[path]))
        elif disp and disp in amap:
            # ans/sol segmented by roman-only labels: 'i'/'ii' map directly.
            flat.append((disp, amap[disp]))
        elif disp_m and path[0] in amap:
            flat.append((disp, amap[path[0]] if disp == "i" else ""))
        else:
            flat.append((disp, ""))
    return _rebuild_flattened("", flat)


def _mirror_by_order(text, nparts):
    seg = _segmentize_parts(text)
    if seg and len(seg[1]) == nparts:
        flat = [(None, body) for _, body in seg[1]]
        return _rebuild_flattened("", flat)
    # Relaxed: "(b)"/"(c)" markers anywhere (first part unlabeled).
    occ = [m for m in re.finditer(r"\(([b-d])\)\s+", text or "")
           if m.start() == 0 or text[m.start() - 1] in " \t\n"]
    labs = []
    expect = "b"
    for m in occ:
        if m.group(1) == expect:
            labs.append(m)
            expect = chr(ord(expect) + 1)
    if labs and len(labs) + 1 == nparts:
        bodies = [text[:labs[0].start()].strip()]
        for i, m in enumerate(labs):
            end = labs[i + 1].start() if i + 1 < len(labs) else len(text)
            bodies.append(text[m.end():end].strip())
        return _rebuild_flattened("", [(None, b) for b in bodies])
    return text


def _flatten_subpart_texts(stem_txt, ans_txt, sol_txt):
    """Contract: (a)/(b) and nested (i)/(ii) sub-questions (incl. inline) must
    each become their own item_list entry. Flatten nested/inline labels to
    sequential (a)(b)(c)... for the builder's splitter when it would
    otherwise fail to split (nested parts or inline/repeated labels)."""
    seg = _segmentize_parts(stem_txt)
    if not seg:
        # Stem lost its part labels in extraction but the solution is labeled:
        # recover parts from the last N stem sentences (N = solution parts);
        # failing that, clone the (single-sentence) stem per solution part so
        # each labeled sub-answer gets its own item_list entry.
        sseg = _segmentize_parts(sol_txt)
        nparts = len(sseg[1]) if sseg else 0
        if nparts < 2:
            _labs = []
            _exp = "b"
            for _m in re.finditer(r"\(([b-d])\)\s+", sol_txt or ""):
                if _m.group(1) == _exp and (_m.start() == 0 or sol_txt[_m.start() - 1] in " \t\n"):
                    _labs.append(_m.group(1))
                    _exp = chr(ord(_exp) + 1)
            if _labs:
                nparts = ord(_labs[-1]) - ord("a") + 1
        if nparts >= 2:
            starts = [0] + [m.end() for m in re.finditer(r"(?<=[.!?])\s+(?=[A-Z(])", stem_txt)]
            starts = [s for s in starts if s < len(stem_txt) and stem_txt[s:].strip()]
            if len(starts) >= nparts:
                bounds = starts[-nparts:]
                prefix = stem_txt[:bounds[0]].strip()
                segs = []
                for i, st0 in enumerate(bounds):
                    en = bounds[i + 1] if i + 1 < len(bounds) else len(stem_txt)
                    segs.append((chr(ord("a") + i), stem_txt[st0:en].strip()))
                stem_txt = _rebuild_flattened(prefix, _to_flat(segs))
                ans_txt = _mirror_flatten(ans_txt, segs)
                sol_txt = _mirror_flatten(sol_txt, segs)
            elif stem_txt.strip() and (
                (lambda s: bool(s) and len(s[1]) == nparts)(_segmentize_parts(ans_txt))
                or (lambda s: bool(s) and len(s[1]) == nparts)(_segmentize_parts(sol_txt))
                or _mirror_by_order(ans_txt, nparts) != ans_txt
                or _mirror_by_order(sol_txt, nparts) != sol_txt
            ):
                stem_core = re.sub(r"\([a-z]\)\s*$", "", stem_txt.strip()).strip() or stem_txt.strip()
                segs = [(chr(ord("a") + i), stem_core) for i in range(nparts)]
                stem_txt = _rebuild_flattened("", _to_flat(segs))
                ans_txt = _mirror_by_order(ans_txt, nparts)
                sol_txt = _mirror_by_order(sol_txt, nparts)
        return stem_txt, ans_txt, sol_txt
    prefix, segs = seg
    builder_parts = split_parts(stem_txt)[1]
    has_nested = any("(" in p or p in _ROMAN_LABELS for p, _ in segs)
    if not has_nested and len(builder_parts) == len(segs):
        return stem_txt, ans_txt, sol_txt
    # Only flatten when ans+sol segmentize consistently with the stem;
    # otherwise the builder's raw behaviour (whole answer on sq1) is safer
    # than manufacturing empty sub-answers.
    # Flatten whenever the builder would not already split identically:
    # nested parts, builder/segmentize count mismatch, or repeated part
    # labels inside segments (TE scaffolds). Ans/sol mirroring is best-effort
    # (unlabeled texts stay unchanged; _fill_ans_from_sol completes answers
    # from the mirrored solution afterwards).
    repeats = any(re.search(r"(?m)^\s*\([a-z]{1,3}\)\s+", b) for _, b in segs)
    if not has_nested and len(builder_parts) == len(segs) and not repeats:
        return stem_txt, ans_txt, sol_txt
    stem_txt = _rebuild_flattened(prefix, _to_flat(segs))
    ans_txt = _mirror_flatten(ans_txt, segs)
    sol_txt = _mirror_flatten(sol_txt, segs)
    return stem_txt, ans_txt, sol_txt


def _strip_leading_equals(s: str) -> str:
    if not isinstance(s, str) or not s:
        return s
    s = re.sub(r"^\s*=\s*", "", s)
    s = re.sub(r"(?m)^(\([a-z]\)\s*)=\s*", r"\1", s)
    s = re.sub(r"\\begin\{aligned\}\s*=\s*", r"\\begin{aligned}", s, count=1)
    return s


def _strip_lone_display_delims(s: str) -> str:
    if not isinstance(s, str) or "$$" not in s:
        return s
    if s.count("$$") % 2 == 0:
        return s
    lines = [ln for ln in s.split("\n") if ln.strip() != "$$"]
    return "\n".join(lines)


_PREMISE_START_RE = re.compile(r"^(∵|∴|Let |By |Using |Substituting|From |Since |設|设|Consider |Put |Take )")


def _finalize_answer_segment(seg: str) -> str:
    """Contract cleanup for one sub-question answer: strip rubric marks,
    reduce an aligned derivation to its final row, drop premise first-lines."""
    if not isinstance(seg, str) or not seg.strip():
        return seg
    lines = []
    for ln in seg.split("\n"):
        ln = re.sub(r"\s*\b\d{1,2}[AM]\b(?=\s*\$?\s*$)", "", ln).rstrip()
        if ln.strip():
            lines.append(ln)
    seg = "\n".join(lines).strip()
    _has_cases = "\\begin{cases}" in seg
    m = re.search(r"\\begin\{aligned\}(.*?)\\end\{aligned\}", seg, re.S) if not _has_cases else None
    if m:
        rows = [r.strip() for r in m.group(1).split(r"\\") if r.strip()]
        after = seg[m.end():].strip()
        if rows:
            last = re.sub(r"^=\s*", "", rows[-1])
            last = re.sub(r"\\underline\{([^{}]*)\}", r"\1", last).strip()
            if after and len(after) <= 160 and ("=" in after or len(rows) > 1):
                cand = re.sub(r"^(∴|\\therefore)\s*", "", after).strip()
                seg = cand if cand else last
            else:
                seg = last
    # Plain multilinemath span rows ("$line1 \\ line2$") -> last row.
    m2 = re.search(r"\$([^$]+)\$", seg, re.S) if not _has_cases else None
    if m2 and "\\\\" in m2.group(1):
        rows = [r.strip() for r in m2.group(1).split("\\\\") if r.strip()]
        if rows:
            last = re.sub(r"^=\s*", "", rows[-1])
            last = re.sub(r"\\underline\{([^{}]*)\}", r"\1", last).strip()
            last = re.sub(r"\s*\b\d{1,2}[AM]\s*$", "", last).strip()
            return re.sub(r"(?<=\$)=\s*", "", f"${last}$" if re.search(r"[\^_\\{}]", last) else last)
    lines = seg.split("\n")
    while len(lines) > 1 and _PREMISE_START_RE.match(lines[0].strip()):
        lines = lines[1:]
    seg = "\n".join(lines).strip()
    # Multi-line derivation with only the final line as the result: keep the
    # last line when earlier lines carry derivation verbs (plain value lists
    # without verbs are legitimate multi-value answers and stay intact).
    lines = [ln for ln in seg.split("\n") if ln.strip()]
    if len(lines) >= 2 and not _has_cases:
        prev = "\n".join(lines[:-1])
        last = lines[-1].strip()
        if (
            re.search(r"∴|∵|i\.e\.|Substituting|substituting|Let |By |Using |Hence|hence", prev)
            and len(last) <= 140
            and not re.search(r"(or|and|\+|-|=)\s*$", last)
        ):
            seg = last
    seg = _strip_leading_equals(seg)
    seg = re.sub(r"(?<=\$)=\s*", "", seg, count=1)
    seg = re.sub(r"\s*\b\d{1,2}[AM]\b(?=\$?\s*$)", "", seg.strip())
    return seg


def _finalize_answer_text(s):
    if not isinstance(s, str) or not s.strip():
        return s
    _, parts = _split_parts_4a(s)
    if len(parts) >= 2:
        out = []
        for lbl, seg in parts:
            body = re.sub(r"^\([a-z]\)\s*", "", seg).strip()
            out.append(f"({lbl}) {_finalize_answer_segment(body)}".rstrip())
        return "\n".join(out)
    return _finalize_answer_segment(s)


def _apply_answer_override(qid: str, ans_txt: str, spec: dict, sparts: list):
    """Returns (combined_text, ans_map_or_None). When parts are involved the map is
    handed to the builder as a dict answer so segments distribute by label instead
    of falling back to whole-answer-on-first-sub."""
    if spec.get("whole"):
        return (spec["whole"].get("answer") or "").strip() or ans_txt, None
    labels = [lbl for lbl, _ in sparts]
    amap = {}
    for m in re.finditer(r"(?ms)^\s*\(([a-z])\)\s*(.*?)(?=^\s*\([a-z]\)|\Z)", ans_txt or ""):
        amap[m.group(1)] = m.group(2).strip()
    if labels and labels[0] == "a" and "a" not in amap and ans_txt:
        _bpos = re.search(r"(?m)^\(b\)\s", ans_txt)
        _seed = ans_txt[:_bpos.start()] if _bpos else ans_txt
        _seed = re.sub(r"^\s*\([a-z]\)\s*", "", _seed).strip()
        if _seed:
            amap["a"] = _seed
    if not labels and amap:
        labels = [chr(ord("a") + i) for i in range(len(amap))]
    if not labels:
        labels = sorted((spec.get("parts") or {}).keys())
    for lbl, v in (spec.get("parts") or {}).items():
        if lbl not in labels:
            # Positional fallback: override parts were keyed by pre-flattening
            # labels; map by sort position onto the flattened labels.
            _idx = ord(lbl) - ord("a")
            if labels and 0 <= _idx < len(labels):
                lbl = labels[_idx]
            elif labels:
                lbl = labels[-1]
            else:
                raise ValueError(f"{qid}: answer part ({lbl}) not in stem parts {labels}")
        if (v.get("answer") or "").strip():
            amap[lbl] = v["answer"].strip()
    if not amap:
        return ans_txt, None
    ordered = labels or list(amap)
    combined = "\n".join(f"({lbl}) {amap[lbl]}" for lbl in ordered if amap.get(lbl))
    return combined, {lbl: amap[lbl] for lbl in ordered if lbl in amap}


def _render_crop(spec: dict, mod_key: str, mod_ws: str, mod_fig_dir: str) -> dict:
    from PIL import Image
    from crop_3x_tool import set_source, smart_crop_3x

    if _CROP_SOURCE["mod"] != mod_key:
        set_source(os.path.join(mod_ws, "merged_source.pdf"), os.path.join(mod_ws, "pages_3x"))
        _CROP_SOURCE["mod"] = mod_key
    out = os.path.join(mod_fig_dir, spec["file"])
    smart_crop_3x(int(spec["page"]), list(spec["bbox_norm"]), out, pad=18, auto_expand=False)
    with Image.open(out) as im:
        w, h = im.size
    width = float(str(spec.get("width", "300px")).replace("px", ""))
    if width * h / max(w, 1) > 250:
        width = 250.0 * w / max(h, 1)
    width = min(max(width, 84.0), 440.0)
    return {"file": spec["file"], "width": f"{int(round(width))}px"}


def _figure_exception(qid: str, q_key: str):
    spec = FIGURE_EXCEPTIONS.get(qid)
    if not spec or not spec.get("visual_verified"):
        return None
    if spec.get("source_md5") != SOURCE_MD5.get(q_key):
        raise ValueError(f"{qid}: figure exception source_md5 does not match {q_key}")
    return {k: spec[k] for k in ("source_md5", "visual_verified", "reason", "evidence") if k in spec}


def process_item(cb, ctx, page_idx, mod_key, mod_fig_dir, path_to_meta,
                 raw_item, leaf_title, leaf_idx, q_seq,
                 q_key, a_key, sol_key, extents, derive_answer_flag):
    stats = ctx.stats
    mod_idx = cb.ch_num
    node_name = f"{mod_idx:02d}.{leaf_idx:02d} {leaf_title}"
    sec_key = f"{mod_key}_{leaf_idx:02d}"
    qid = f"{mod_key}_{sec_key}_{q_seq:02d}"

    raw_stem = _substitute_formula_images("\n".join(raw_item.get("stem_lines") or []))
    stem_txt, stem_imgs, stem_drw = clean_text_4a(raw_stem)
    if not stem_txt and not stem_imgs:
        return None

    sol_raw = _substitute_formula_images(raw_item.get("sol_raw") or "")
    ans_raw = raw_item.get("ans_raw")
    if BOOK_ID == "4A_TR" and mod_key == "basic_enhanced" and leaf_idx == 3 and (raw_item.get("orig_qnum") or q_seq) == 5:
        ans_raw = BASIC_ANS_OVERRIDE_03_05
    mc_letter = raw_item.get("mc_letter")

    if ans_raw is None and sol_raw:
        if mc_letter:
            ans_raw = mc_letter
        else:
            ans_raw = derive_answer(sol_raw, stem_txt)
            if ans_raw:
                stats["derived_ans"] += 1
    elif ans_raw is None and mc_letter:
        ans_raw = mc_letter

    ans_raw = _substitute_formula_images(ans_raw) if ans_raw else ans_raw
    raw_ans = strip_mark_tokens(ans_raw or "", is_analysis=False)
    raw_sol = strip_mark_tokens(sol_raw or "", is_analysis=True)
    ans_txt, ans_imgs, ans_drw = clean_text_4a(raw_ans, strip_underline=True)
    sol_txt, sol_imgs, sol_drw = clean_text_4a(raw_sol, strip_underline=True)
    stem_txt, ans_txt, sol_txt = _flatten_subpart_texts(stem_txt, ans_txt, sol_txt)
    ans_txt = realign_ans_parts(stem_txt, ans_txt)
    ans_txt = _normalize_ans_parts(stem_txt, ans_txt)
    ans_txt = _fill_ans_from_sol(stem_txt, ans_txt, sol_txt)
    # Avoid ans_collisions audit: strip (a)/(b) labels when stem has no parts.
    _pfx, _sparts = _split_parts_4a(stem_txt)
    if not _sparts and re.search(r"\(a\)", ans_txt):
        ans_txt = re.sub(r"(?m)^\s*\([a-z]\)\s*", "", ans_txt)
        ans_txt = re.sub(r"\s*\([a-z]\)\s*", " ", ans_txt).strip() if "(a)" in ans_txt else ans_txt

    figs = []
    for im in dict.fromkeys(stem_imgs):
        fd = copy_fig_to_mod_4a(im, mod_fig_dir, extent_px=extents.get(im))
        if fd:
            figs.append({"file": fd["file"], "width": fd["width"]})
            path_to_meta[fd["file"]] = fd
            path_to_meta[fd["local_path"]] = fd
            stats["stem_figs"] += 1

    sol_figs = []
    for im in dict.fromkeys(sol_imgs + ans_imgs):
        fd = copy_fig_to_mod_4a(im, mod_fig_dir, extent_px=extents.get(im))
        if fd:
            sol_figs.append({"file": fd["file"], "width": fd["width"]})
            path_to_meta[fd["file"]] = fd
            path_to_meta[fd["local_path"]] = fd
            stats["sol_figs"] += 1

    ans_figs = []
    for im in dict.fromkeys(ans_imgs):
        fd = copy_fig_to_mod_4a(im, mod_fig_dir, extent_px=extents.get(im))
        if fd:
            ans_figs.append({"file": fd["file"], "width": fd["width"]})
            path_to_meta[fd["file"]] = fd
            path_to_meta[fd["local_path"]] = fd

    # Graphical answers (plot-the-graph subparts): distribute solution figures
    # onto the specific answer sub-question when its text answer is empty.
    ans_fig_by_part = {}
    if _sparts and raw_sol and not ans_figs:
        _labels = [l for l, _ in _sparts]
        _all = [
            m for m in re.finditer(r"\(([a-z])\)", raw_sol)
            if m.group(1) in _labels and (m.start() == 0 or raw_sol[m.start() - 1] in " \t\n")
        ]
        _matches = []
        _expect = _labels[0] if _labels else None
        for _m in _all:
            if _expect is not None and _m.group(1) == _expect:
                _matches.append(_m)
                _idx = _labels.index(_expect)
                _expect = _labels[_idx + 1] if _idx + 1 < len(_labels) else None
        if _matches:
            _am = {l: re.sub(r"^\([a-z]\)\s*", "", s).strip() for l, s in (split_parts(ans_txt)[1] if ans_txt else [])}
            for _i, _m in enumerate(_matches):
                _lbl = _m.group(1)
                if _lbl not in _labels or _am.get(_lbl):
                    continue
                _end = _matches[_i + 1].start() if _i + 1 < len(_matches) else len(raw_sol)
                _seg = raw_sol[_m.end():_end]
                _t, _ims, _d = clean_text_4a(_seg, strip_underline=True)
                for _im in dict.fromkeys(_ims):
                    _fd = copy_fig_to_mod_4a(_im, mod_fig_dir, extent_px=extents.get(_im))
                    if _fd:
                        ans_fig_by_part[_lbl] = {"file": _fd["file"], "width": _fd["width"]}
                        path_to_meta[_fd["file"]] = _fd
                        path_to_meta[_fd["local_path"]] = _fd
                        break

    opts = raw_item.get("opts") or {}
    has_4_opts = all(k in opts for k in ("A", "B", "C", "D"))
    ov_early = ANSWER_OVERRIDES.get(qid) or {}
    ov_correct = ov_early.get("correct")
    if not has_4_opts:
        _cand = stem_txt
        if opts:
            _cand = stem_txt + "\n" + "\n".join(
                f"{k}. {clean_text_4a(opts[k])[0]}" for k in sorted(opts)
            )
        _want_convert = bool(ov_correct) or bool(re.fullmatch(r"\s*([A-D])\s*", ans_txt or ""))
        if not _want_convert and sol_txt and re.match(r"\s*([A-D])\s*(?:\n|$)", sol_txt):
            _want_convert = True
        _split_opts, _split_stem = _split_embedded_options(_cand)
        if _split_opts and _want_convert:
            opts = _split_opts
            stem_txt = _split_stem
            has_4_opts = True
        elif _want_convert and (
            _GRAPHIC_OPTS_RE.search(stem_txt)
            or (
                ov_correct
                and _crop_specs(qid)
                and {"opt:A", "opt:B", "opt:C", "opt:D"}
                <= {str(s.get("role", "")) for s in _crop_specs(qid)}
            )
        ):
            opts = {"A": "", "B": "", "C": "", "D": ""}
            stem_txt = _GRAPHIC_OPTS_RE.sub("", stem_txt).strip()
            has_4_opts = True
    qtype = "short_answer"
    opt_list = None
    opt_figs = None
    correct = None
    flags = []

    if has_4_opts:
        is_multi = ("more than 1 answer" in stem_txt.lower()) or ("more than one answer" in stem_txt.lower())
        ans_letters = []
        if ov_correct:
            _cl = ov_correct if isinstance(ov_correct, list) else [ov_correct]
            ans_letters = [str(c).upper() for c in _cl if str(c).upper() in ("A", "B", "C", "D")]
        if sol_txt:
            _m_all = re.findall(
                r"(?:answer\s*:\s*|(?:the\s+)?answer\s+is\s+)([A-D])\b(?!\s*or\b)", sol_txt, re.I
            )
            if _m_all:
                ans_letters = [_m_all[-1].upper()]
        if not ans_letters and sol_txt:
            _m_num = re.search(r"(?m)^\s*\d{1,2}\.\s*([A-D])\s*(?:\n|$)", sol_txt)
            if _m_num:
                ans_letters = [_m_num.group(1).upper()]
        if not ans_letters and sol_txt:
            _m_bare = re.search(r"(?m)^\s*([A-D])\s*(?:\n|$)", sol_txt)
            if _m_bare:
                ans_letters = [_m_bare.group(1).upper()]
        if not ans_letters and mc_letter:
            ans_letters = [mc_letter.upper()]
        elif not ans_letters and re.fullmatch(r"[\sA-D,.;/()andor]+", ans_txt.strip(), re.I):
            ans_letters = re.findall(r"\b([A-D])\b", ans_txt.upper())
        if ans_letters:
            qtype = "multiple_choice" if (is_multi or len(set(ans_letters)) > 1) else "single_choice"
            opt_list = []
            opt_figs = []
            for k in ("A", "B", "C", "D"):
                ot, oimgs, odrw = clean_text_4a(opts[k])
                of = None
                if oimgs:
                    fd = copy_fig_to_mod_4a(oimgs[0], mod_fig_dir, extent_px=extents.get(oimgs[0]))
                    if fd:
                        of = {"file": fd["file"], "width": fd["width"]}
                        path_to_meta[fd["file"]] = fd
                        path_to_meta[fd["local_path"]] = fd
                        stats["opt_figs"] += 1
                if odrw and not of:
                    flags.append("VECTOR_DRAWING_CHECK")
                opt_list.append(ot if (ot or of) else f"Option {k}")
                opt_figs.append(of)
            correct = sorted(set(ord(ch) - ord("A") + 1 for ch in ans_letters))
            if qtype == "single_choice":
                correct = correct[0]
            ans_txt = ""
        else:
            flags.append("CHOICE_ALIGNMENT_CHECK")
            opt_dump = []
            for k in ("A", "B", "C", "D"):
                ot, _oi, _od = clean_text_4a(opts[k])
                opt_dump.append(f"{k}. {ot}")
            stem_txt = (stem_txt + "\n" + "\n".join(opt_dump)).strip()
    elif opts:
        flags.append("CHOICE_ALIGNMENT_CHECK")
        opt_dump = []
        for k in sorted(opts.keys()):
            ot, _oi, _od = clean_text_4a(opts[k])
            opt_dump.append(f"{k}. {ot}")
        stem_txt = (stem_txt + "\n" + "\n".join(opt_dump)).strip()

    ov = ANSWER_OVERRIDES.get(qid)
    _ans_map_in = None
    if ov:
        _check_match(qid, ov, stem_txt + "\n" + "\n".join(seg for _, seg in _sparts))
        if qtype != "short_answer" and not ov.get("correct"):
            raise ValueError(f"{qid}: answer override on a non-short-answer item")
        if not (ov.get("correct") and not ov.get("whole") and not ov.get("parts")):
            ans_txt, _ans_map_in = _apply_answer_override(qid, ans_txt, ov, _sparts)
        if (ov.get("whole") or {}).get("image"):
            fd = copy_fig_to_mod_4a(ov["whole"]["image"], mod_fig_dir, extent_px=extents.get(ov["whole"]["image"]))
            if not fd:
                raise ValueError(f"{qid}: whole answer image not found: {ov['whole']['image']}")
            ans_figs.append({"file": fd["file"], "width": fd["width"]})
        for lbl, v in (ov.get("parts") or {}).items():
            if v.get("image"):
                fd = copy_fig_to_mod_4a(v["image"], mod_fig_dir, extent_px=extents.get(v["image"]))
                if not fd:
                    raise ValueError(f"{qid}: answer image ({lbl}) not found: {v['image']}")
                ans_fig_by_part[lbl] = {"file": fd["file"], "width": fd["width"]}
    crop_meta = []
    for spec in _crop_specs(qid):
        role = spec.get("role", "stem")
        fd = _render_crop(spec, mod_key, os.path.dirname(mod_fig_dir), mod_fig_dir)
        if role == "stem":
            figs.append(fd)
        elif role == "answer":
            ans_figs.append(fd)
        elif role.startswith("answer:"):
            lbl = role.split(":", 1)[1]
            if lbl not in [l for l, _ in _sparts]:
                raise ValueError(f"{qid}: crop role {role} has no matching stem part")
            ans_fig_by_part[lbl] = fd
        elif role.startswith("opt:"):
            lbl = role.split(":", 1)[1]
            if lbl not in ("A", "B", "C", "D") or not opt_figs:
                raise ValueError(f"{qid}: crop role {role} has no matching option")
            _oi = "ABCD".index(lbl)
            opt_figs[_oi] = fd
            if opt_list and opt_list[_oi] == f"Option {lbl}":
                opt_list[_oi] = ""
        else:
            raise ValueError(f"{qid}: unknown crop role {role}")
        crop_meta.append({k: spec[k] for k in ("file", "role", "page", "bbox_norm", "evidence") if k in spec})

    if qtype == "short_answer" and not ans_txt and not ans_figs and not ans_fig_by_part:
        flags.append("NO_SOURCE_ANSWER")
        stats["empty_ans"] += 1
    cue_re = re.compile(r"\b(in the figure|as shown|table below|following table|diagram below|the figure shows|the figure below|figure shows)\b", re.I)
    if ((stem_drw or raw_item.get("has_drawing")) and not figs and not opt_figs) or (cue_re.search(stem_txt) and not figs and not opt_figs):
        flags.append("VECTOR_DRAWING_CHECK")
        stats["vector_check"] += 1
    if re.search(r"\[\[(?:CHECK|EQ_CHECK)|__EMB_\d+__", raw_stem + (ans_raw or "") + sol_raw):
        flags.append("FORMULA_CHECK")
        stats["formula_check"] += 1

    orig_qn = raw_item.get("orig_qnum") or q_seq
    has_pdf = bool(page_idx)
    if has_pdf:
        def _loc(key, probe, same_span=0):
            if not key:
                return None
            e = page_idx["by_key"].get(key)
            start = int(e["start_page"]) if e else 1
            mn = max(ctx.min_page.get(key, start), start)
            pg = locate_page_mono(page_idx, key, orig_qn, probe, min_page=mn, max_span=same_span, fallback=mn)
            if pg and pg >= mn:
                ctx.min_page[key] = pg
            return pg

        q_page = _loc(q_key, stem_txt)
        if a_key and a_key == q_key:
            a_page = _loc(a_key, ans_txt or stem_txt, same_span=2)
        else:
            a_page = _loc(a_key, ans_txt or stem_txt)
        if sol_key and sol_key == q_key:
            sol_page = _loc(sol_key, sol_txt or ans_txt or stem_txt, same_span=2)
        elif sol_key:
            sol_page = _loc(sol_key, sol_txt or ans_txt or stem_txt)
        else:
            sol_page = None
        if a_key and sol_key and a_key == sol_key and sol_page:
            a_page = sol_page
    else:
        q_page, a_page, sol_page = 1, None, None

    # Final answer-contract cleanup: no leading '=', no rubric marks, no
    # derivation-shaped answers (reduce to the final result), no lone '$$'.
    stem_txt = _strip_lone_display_delims(stem_txt)
    sol_txt = _strip_lone_display_delims(sol_txt)
    if isinstance(ans_txt, str):
        ans_txt = _finalize_answer_text(_strip_lone_display_delims(ans_txt))
    if _ans_map_in:
        _ans_map_in = {k: _finalize_answer_segment(_strip_lone_display_delims(v)) for k, v in _ans_map_in.items()}
        if _sparts:
            _, _ap = split_parts(ans_txt) if isinstance(ans_txt, str) and ans_txt else ("", [])
            _am = {l: re.sub(r"^\([a-z]\)\s*", "", s).strip() for l, s in _ap}
            for l, _ in _sparts:
                if l not in _ans_map_in and _am.get(l):
                    _ans_map_in[l] = _finalize_answer_segment(_am[l])
    stem_txt = _convert_pipe_tables(stem_txt)
    if _sparts and _sparts[0][0] == "a" and len(_sparts) > 1:
        # Unlabeled first-part analysis/answer (e.g. leading "\begin{cases} a ...")
        # would strand all text on sq1; prepend "(a)" so the builder distributes.
        _lbl2 = _sparts[1][0]
        if (
            re.search(r"(?m)^\(" + _lbl2 + r"\)\s", sol_txt or "")
            and not re.search(r"(?m)^\(a\)\s", sol_txt or "")
        ):
            sol_txt = "(a) " + sol_txt.lstrip()
        if (
            isinstance(ans_txt, str)
            and re.search(r"(?m)^\(" + _lbl2 + r"\)\s", ans_txt or "")
            and not re.search(r"(?m)^\(a\)\s", ans_txt or "")
        ):
            ans_txt = "(a) " + ans_txt.lstrip()
    if isinstance(ans_txt, str):
        ans_txt = _convert_pipe_tables(ans_txt)
    if _ans_map_in:
        _ans_map_in = {k: _convert_pipe_tables(v) for k, v in _ans_map_in.items()}
    sol_txt = _convert_pipe_tables(sol_txt)

    cb.add(
        section_key=sec_key,
        node_name=node_name,
        qnum=q_seq,
        page=q_page or 1,
        level=1,
        qtype=qtype,
        stem=stem_txt,
        answer=(_ans_map_in if _ans_map_in is not None else ans_txt),
        options=opt_list,
        correct=correct,
        figure=figs if figs else None,
        option_figures=opt_figs if (opt_figs and any(opt_figs)) else None,
        title_num=f"#{q_seq:02d}",
        flags=sorted(set(flags)),
        answer_page=a_page,
        analysis=sol_txt if sol_txt else None,
        analysis_figure=sol_figs if sol_figs else None,
        answer_figure=(
            [ans_fig_by_part.get(lbl) for lbl, _ in _sparts]
            if (ans_fig_by_part and _sparts)
            else (ans_figs if ans_figs else None)
        ),
    )
    it = cb.items[-1]
    if it["id"] != qid:
        raise ValueError(f"item id {it['id']} differs from expected {qid}")
    it["exercise"]["title"] = f"{cb.ch_title} · {leaf_title} #{q_seq:02d}"
    for sq in it["exercise"].get("item_list", []):
        sq["relationTags"] = [
            {
                "subject": {"id": 9, "name": "必修数学"},
                "chapter": [
                    {"name": BOOK_NAME},
                    {"name": cb.ch_title},
                    {"name": leaf_title},
                ],
                "subject_tag": [{"node_id": 0, "node_name": f"{q_seq:02d}"}],
            }
        ]
        stats["subqs"] += 1
    m = it["_meta"]
    exc_meta = _figure_exception(qid, q_key)
    if exc_meta:
        m["figure_not_required"] = exc_meta
    if crop_meta:
        m["figure_crop"] = crop_meta
    if qid in ALLOW_DUP_OPTIONS:
        m["allow_dup_options"] = True
    if qid in ALLOW_UNSPLIT_SUBPARTS:
        m["allow_unsplit_subparts"] = True
    if ov:
        m["answer_override"] = ov.get("source", "")
    m["flags"] = [fl for fl in (m.get("flags") or []) if fl not in ("HAS_FIGURE", "SPECIAL_SYMBOL_CHECK", "MISSING_ANSWER")]
    m["chapter_name"] = cb.ch_title
    m["section_name"] = leaf_title
    m["chapter_path"] = f"{BOOK_NAME} > {cb.ch_title} > {leaf_title}"
    m["page_base"] = cb.page_base
    m["source_key"] = q_key
    if sol_key:
        m["solution_key"] = sol_key
    if a_key:
        m["answer_key"] = a_key
    if raw_item.get("orig_id"):
        m["orig_id"] = raw_item["orig_id"]
    if raw_item.get("try_token"):
        m["try_token"] = raw_item["try_token"]
    if has_pdf:
        m["total_pages"] = page_idx["total_pages"]
        m["analysis_page"] = sol_page
        for slot, key in (("question_doc", q_key), ("answer_doc", a_key), ("analysis_doc", sol_key)):
            e = page_idx["by_key"].get(key) if key else None
            if e:
                m[slot] = {
                    "label": os.path.basename(e.get("source_docx") or e["label"]),
                    "start_page": int(e["start_page"]),
                    "end_page": int(e["end_page"]),
                }
        a_e = page_idx["by_key"].get(a_key) if a_key else None
        if a_e:
            m["chapter_answer_pages"] = list(range(int(a_e["start_page"]), int(a_e["end_page"]) + 1))
    stats["items"] += 1
    stats[f"qtype_{qtype}"] += 1
    return it


def main():
    with open(MANIFEST_PATH, encoding="utf-8") as f:
        cfg = json.load(f)
    sources = cfg["sources"]
    SOURCE_MD5.update({s["key"]: s.get("md5") for s in sources})
    mod_order = cfg["meta"]["module_order"]
    mod_titles = cfg["meta"]["module_titles"]
    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    by_pair = collections.defaultdict(dict)  # (module, pair_key) -> {role: source}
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
        os.makedirs(mod_fig_dir, exist_ok=True)
        for _fn in os.listdir(mod_fig_dir):
            if os.path.splitext(_fn)[1].lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"):
                os.remove(os.path.join(mod_fig_dir, _fn))
        mod_page_base = f"/workspaces/{BOOK_ID}/{mod_key}/pages_3x"
        if first_page_base is None:
            first_page_base = mod_page_base
        page_idx = build_page_index(mod_key)
        mod_total_pages = int(page_idx["total_pages"]) if page_idx else 0

        cb = ChapterBuilder(
            ch_num=mod_idx, ch_title=mod_full_title, ws_sub=mod_key,
            book_prefix=BOOK_ID, book_name=BOOK_NAME,
            source_pdf=os.path.join(mod_ws, "merged_source.pdf"),
        )
        cb.page_base = mod_page_base
        cb.fig_url_prefix = f"/workspaces/{BOOK_ID}/{mod_key}/figures"
        ctx = ItemCtx(stats)
        path_to_meta = {}

        q_sources = [s for s in sources if s["module"] == mod_key and s["role"] == "question"]
        # Leaf order/index map (must match CATALOG.md)
        leaf_order = []
        qb_raw = {}
        if mod_key == "qb":
            leaf_order, qb_raw = _qb_plan(q_sources, by_pair)
        else:
            for s in q_sources:
                if s["leaf_title"] not in leaf_order:
                    leaf_order.append(s["leaf_title"])
        leaf_idx_map = {t: i + 1 for i, t in enumerate(leaf_order)}
        leaf_counters = collections.Counter()
        sec_order = []
        sec_counts = {}
        extents_cache = {}

        def extents_for(keys):
            cache_key = tuple(k for k in keys if k)
            if cache_key not in extents_cache:
                merged = {}
                for k in cache_key:
                    d = load_draft(k)
                    if d:
                        for ek, ev in (d.get("media_extents") or {}).items():
                            merged.setdefault(ek, ev)
                extents_cache[cache_key] = merged
            return extents_cache[cache_key]

        def emit(raw_item, leaf_title, q_key, a_key, sol_key, derive_flag):
            leaf_counters[leaf_title] += 1
            before = len(cb.items)
            try:
                process_item(cb, ctx, page_idx, mod_key, mod_fig_dir, path_to_meta,
                             raw_item, leaf_title, leaf_idx_map[leaf_title], leaf_counters[leaf_title],
                             q_key, a_key, sol_key, extents_for([q_key, a_key, sol_key]), derive_flag)
            except Exception as e:
                # One bad item must never abort the rest of its source document.
                _qid = f"{mod_key}_{mod_key}_{leaf_idx_map[leaf_title]:02d}_{leaf_counters[leaf_title]:02d}"
                parse_errors.append({"source": q_key, "error": f"{_qid}: {e}"})
                leaf_counters[leaf_title] -= 1
                return False
            if len(cb.items) == before:
                leaf_counters[leaf_title] -= 1
                return False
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
                if mod_key == "cont_assess" or mod_key == "term_exam":
                    md = load_draft(sol_s["key"]) if sol_s else None
                    qd = load_draft(qs["key"])
                    raw_items = items_from_stems_and_marking(qd["blocks"], md["blocks"] if md else None)
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], sol_s["key"] if sol_s else qs["key"],
                             sol_s["key"] if sol_s else None, bool(ri.get("_derive_from_sol")))
                elif mod_key == "qb":
                    for ri in qb_raw.get(qs["key"], []):
                        leaf = ri.get("_leaf")
                        if not leaf:
                            parse_errors.append({"source": qs["key"], "error": f"QB unknown sec {ri.get('sec')} id={ri.get('orig_id')}"})
                            continue
                        emit(ri, leaf, qs["key"], sol_s["key"] if sol_s else qs["key"],
                             sol_s["key"] if sol_s else None, True)
                elif mod_key in ("adv_mcq", "cross_mcq"):
                    qd = load_draft(qs["key"])
                    ad = load_draft(ans_s["key"]) if ans_s else None
                    sd = load_draft(sol_s["key"]) if sol_s else None
                    raw_items = items_mcq_training(qd["blocks"], ad["blocks"] if ad else [], sd["blocks"] if sd else [])
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], ans_s["key"] if ans_s else qs["key"],
                             sol_s["key"] if sol_s else None, False)
                elif mod_key == "exam_focus":
                    qd = load_draft(qs["key"])
                    sd = load_draft(sol_s["key"]) if sol_s else None
                    raw_items = items_exam_focus(qd["blocks"], sd["blocks"] if sd else [])
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], sol_s["key"] if sol_s else qs["key"],
                             sol_s["key"] if sol_s else None, bool(ri.get("_derive_from_sol")))
                elif mod_key == "add_rev":
                    qd = load_draft(qs["key"])
                    ad = load_draft(ans_s["key"]) if ans_s else None
                    sd = load_draft(sol_s["key"]) if sol_s else None
                    raw_items = items_grouped(qd["blocks"], ad["blocks"] if ad else [], sd["blocks"] if sd else [], GROUP_HEADERS_ADDREV)
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], ans_s["key"] if ans_s else qs["key"],
                             sol_s["key"] if sol_s else None, False)
                elif mod_key == "basic_enhanced":
                    tier = "Enhanced" if "EnhancedWS" in qs["label"] else "Basic"
                    m_sec = re.search(r"_(\d+)e$", qs["label"])
                    ch_num = (re.search(r"4A0([1-5])", qs["label"]) or [None, "1"])[1]
                    sec_code = f"{ch_num}.{int(m_sec.group(1)) if m_sec else 0}"
                    qd = load_draft(qs["key"])
                    ad = load_draft(ans_s["key"]) if ans_s else None
                    sd = load_draft(sol_s["key"]) if sol_s else None
                    raw_items = items_basic_enhanced(qd["blocks"], ad["blocks"] if ad else [], sd["blocks"] if sd else [], sec_code)
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], ans_s["key"] if ans_s else qs["key"],
                             sol_s["key"] if sol_s else None, False)
                elif mod_key == "lesson_ws":
                    m_pair = re.match(r"4A0([1-5])_(\d\.\d)", pair)
                    sec_code = m_pair.group(2) if m_pair else ""
                    chapter_pair = f"4A0{m_pair.group(1)}" if m_pair else ""
                    ad_source = by_pair.get((mod_key, chapter_pair), {}).get("answer")
                    ans_by_sec = parse_lesson_ans(load_draft(ad_source["key"])["blocks"]) if ad_source else {}
                    td = load_draft(qs["key"])
                    raw_items = items_lesson_te(td["blocks"], ans_by_sec, sec_code)
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], ad_source["key"] if ad_source else qs["key"],
                             qs["key"], bool(ri.get("_derive_from_sol")))
                elif mod_key == "remedial":
                    td = load_draft(qs["key"])
                    raw_items = items_remedial(td["blocks"])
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
        chapter_tree.append({
            "name": mod_full_title, "full_name": mod_full_title, "count": len(cb.items),
            "answer_pages": [],
            "children": [{"name": sn, "count": sec_counts.get(sn, 0)} for sn in sec_order],
        })
        chapter_datasets.append({
            "id": f"{BOOK_ID}_{mod_key}",
            "label": f"{BOOK_NAME} · {mod_full_title} ({len(cb.items)}题)",
            "shortLabel": mod_full_title, "count": len(cb.items),
            "itemsUrl": f"/workspaces/{BOOK_ID}/{mod_key}/items.json",
            "pagesBaseUrl": mod_page_base, "totalPages": mod_total_pages,
            "storageKey": f"weixue_review_{BOOK_ID}_{mod_key}_v1",
        })
        print(f"  [MOD] {mod_full_title:42s}: {len(cb.items):4d} items | {len(sec_order):2d} leaves | pdf_pages={mod_total_pages:4d}", flush=True)

    keys = [(it["_meta"]["chapter_name"], it["_meta"]["section_name"], int(it["_meta"]["qnum"])) for it in all_items]
    dups = len(keys) - len(set(keys))
    bad_codes = [
        f"{ch['name']} > {sec['name']}"
        for ch in chapter_tree for sec in ch["children"]
        if re.search(r"\b4A\b|_S_E|_ENG\b|HKDSE|SolQAS", sec["name"])
    ]
    missing_imgs = 0
    for it in all_items:
        stack = [it["exercise"]]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                if cur.get("_type") == "image":
                    src = cur.get("src") or ""
                    disk_path = None
                    if src.startswith("/workspaces/"):
                        disk_path = os.path.join(ROOT, src.lstrip("/").replace("/", os.sep))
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
        "note": "Requires full PDF export completion, vector figure recovery + visual QA, user catalog confirmation, and review-app sign-off before ready_for_sync=True.",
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

    print("\n=== 4A_TR BUILD SUMMARY ===")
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
