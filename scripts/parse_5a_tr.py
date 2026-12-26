# -*- coding: utf-8 -*-
r"""
Structured DOCX-Draft Parser for `5A_TR` (培生 高中數學與生活【教师资源 英文版】 5A, Ch01-06).

Reuses formula cleanup / KaTeX safety / logical image widths from
`scripts/parse_1a_tr.py` and `scripts/parse_1b_tr.py`, and extends the
Pearson MIA-specific parsers from `scripts/parse_4a_tr.py` & `parse_4b_tr.py`
with 5A-specific fixes:
  - Question Bank (QBW): multiline `(5A02A002)` ID paragraphs, pure metadata
    badge stripping, MCQ answer letter extraction (`5A0xE...`), clean per-section
    leaves + `Chapter X Level 3 & Exam-type Questions` + `Chapter X Multiple-choice Questions`.
  - Circle arc notation (`$AB ⌢:BC ⌢:CD ⌢=1:2:3$[[CHECK]]`) -> `\overset{\frown}{AB}`.
  - Normalized section codes for Worksheets (`3.1 B & C` / `3.1B & C` -> `3.1BC`,
    `5.1A`, `5.4B`) and Lesson Worksheets (`1.1 & 1.2` -> `1.1&1.2`).
  - Visually verified decorative MD5 blacklist (dividers, pushpins, stars,
    banners, graduation cap, pencil, EYA badge, cartoon avatar).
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
from weixue_builder import (
    ChapterBuilder,
    clean_pua_chars,
    escape_hkd_currency_safe,
    register_book_manifest,
    split_parts,
    strip_leaked_exam_headers,
)

BOOK_ID = "5A_TR"
BOOK_NAME = "培生 高中數學與生活【教师资源 英文版】 5A"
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

# Visually verified decorative / divider / banner / avatar / EYA badge hashes
# from workspaces/5A_TR/tools/repeated_media_sheet.png + 4B_TR carryover
DECORATIVE_MD5_BLACKLIST = {
    "fa69934dab05", "2322ed92318b", "e9dda5402a25", "8d89b08c1bcb",
    "3833b8063579", "ffe3f52937e9", "7ea57d69aa3f", "beee2dfb324c",
    "8ecbbf04fccc", "84ffc126511d", "6d6f15cf3e15", "e525ac6744b4",
    "45322537e66a", "406cc20db253", "e4378470db85", "759267ba933f",
    "fee3c18ad828", "7c0a14ee6bfa", "23fe7170f094",
    # 4B carryover
    "31829632bc1b", "101e0f9501f6", "f0a6ae218fb6", "22ff550d8f75",
    "bcfedc93049c", "b486c1b8b1e6", "ac7d6d53bf71", "76cceb29d661",
    "750dd028b06c", "4fb2244dce81", "7c3d7a383646", "1f4b7618e757",
}

QB_SEC_TITLES = {
    "1.1": "1.1 Basic Terms of a Circle",
    "1.2": "1.2 Chords of a Circle",
    "1.3": "1.3 Angles in a Circle",
    "1.4": "1.4 Relationships among Arcs, Chords and Angles",
    "1.5": "1.5 Cyclic Quadrilaterals",
    "1.6": "1.6 Concyclic Points",
    "2.1": "2.1 Tangents to a Circle and their Properties",
    "2.2": "2.2 Tangents from an External Point",
    "2.3": "2.3 Angles in the Alternate Segment",
    "3.1A": "3.1A Compound Linear Inequalities (and)",
    "3.1B": "3.1B & 3.1C Compound Linear Inequalities (or / Problems)",
    "3.1C": "3.1B & 3.1C Compound Linear Inequalities (or / Problems)",
    "3.2": "3.2 Quadratic Inequalities (Graphical)",
    "3.3": "3.3 Quadratic Inequalities (Algebraic)",
    "3.4": "3.4 Problems on Quadratic Inequalities",
    "4.1": "4.1 Linear Inequality in Two Unknowns",
    "4.2": "4.2 Systems of Linear Inequalities Graphically",
    "4.3": "4.3 Linear Programming",
    "4.4": "4.4 Applications of Linear Programming",
    "5.1A": "5.1A Area of a Triangle (1/2 ab sin C)",
    "5.1B": "5.1B Area of a Triangle (Heron's Formula)",
    "5.2": "5.2 The Sine Formula",
    "5.3": "5.3 The Cosine Formula",
    "5.4A": "5.4A Angle of Elevation and Depression",
    "5.4B": "5.4B True Bearing and Compass Bearing",
    "6.1": "6.1 Basic Terminologies in 3D Problems",
    "6.2": "6.2 More Examples on 3D Problems",
    "6.3": "6.3 Practical 3D Problems",
}

QB_LEAF_ORDER = [
    "1.1 Basic Terms of a Circle",
    "1.2 Chords of a Circle",
    "1.3 Angles in a Circle",
    "1.4 Relationships among Arcs, Chords and Angles",
    "1.5 Cyclic Quadrilaterals",
    "1.6 Concyclic Points",
    "Chapter 1 Level 3 & Exam-type Questions",
    "Chapter 1 Multiple-choice Questions",
    "2.1 Tangents to a Circle and their Properties",
    "2.2 Tangents from an External Point",
    "2.3 Angles in the Alternate Segment",
    "Chapter 2 Level 3 & Exam-type Questions",
    "Chapter 2 Multiple-choice Questions",
    "3.1A Compound Linear Inequalities (and)",
    "3.1B & 3.1C Compound Linear Inequalities (or / Problems)",
    "3.2 Quadratic Inequalities (Graphical)",
    "3.3 Quadratic Inequalities (Algebraic)",
    "3.4 Problems on Quadratic Inequalities",
    "Chapter 3 Level 3 & Exam-type Questions",
    "Chapter 3 Multiple-choice Questions",
    "4.1 Linear Inequality in Two Unknowns",
    "4.2 Systems of Linear Inequalities Graphically",
    "4.3 Linear Programming",
    "4.4 Applications of Linear Programming",
    "Chapter 4 Level 3 & Exam-type Questions",
    "Chapter 4 Multiple-choice Questions",
    "5.1A Area of a Triangle (1/2 ab sin C)",
    "5.1B Area of a Triangle (Heron's Formula)",
    "5.2 The Sine Formula",
    "5.3 The Cosine Formula",
    "5.4A Angle of Elevation and Depression",
    "5.4B True Bearing and Compass Bearing",
    "Chapter 5 Level 3 & Exam-type Questions",
    "Chapter 5 Multiple-choice Questions",
    "6.1 Basic Terminologies in 3D Problems",
    "6.2 More Examples on 3D Problems",
    "6.3 Practical 3D Problems",
    "Chapter 6 Level 3 & Exam-type Questions",
    "Chapter 6 Multiple-choice Questions",
]

Q_START_RE = base.Q_START_RE
OPT_LINE_RE = base.OPT_LINE_RE
TAG_RE = re.compile(r"\[\[[^\]]*\]\]")
NF_TAG_RE = re.compile(r"\[\[DRAWING[^\]]*\bNF\b[^\]]*\]\]")
INSTR_RANGE_RE = re.compile(r"^(.*?)\s*\((\d{1,3})\s*[–—-]\s*(\d{1,3})\)\s*$")
QB_BADGE_RE = re.compile(
    r"^(?:Non-foundation|New in 3rd edition\|?|DSE|EYA|Proof|Sketch\s*/\s*Construct|"
    r"Cross-topic|NF|Open-ended|Explaining|TSA|HKCEE|HKALE|HKDSE|Public Exam|\s|\|)+$",
    re.I,
)
CUSTOM_SKIP_RE = re.compile(
    r"^(?:name:|class:|date:|time allowed|instructions?:|general instructions|total marks|"
    r"answer all|unless otherwise|this paper consists|there are \d+ questions|"
    r"the diagrams in this paper|\(write your answers|for questions \d+\s*[–-]|~.*~$|\*+\s*$|"
    r"s\d+\s+(?:first|second)\s+term|mathematics\s*\(paper|section quiz|chapter\s+\d+\s*[–-]\s*test|"
    r"objectives?:|key points|remedial worksheet|do you remember|"
    r"advanced\s*$|mcq training|exam[-\s]type(?:d)? questions|paper\s+(?:i{1,3}|ii|1|2)\s*$|"
    r"suggested solutions|answers?\s*\(?(?:basic|enhanced)\)?\s*:?$|solutions?\s*\(?(?:basic|enhanced)\)?\s*:?$|"
    r"(?:basic|enhanced|lesson)\s+worksheet\s+[0-9A-Za-z.\s&]+$|"
    r"^\d+\s+(?:Basic Properties of Circles|Tangents to Circles|Inequalities|Linear Programming|"
    r"Applications? of Trigonometry.*)$)",
    re.I,
)


def norm_sec_code(raw: str) -> str:
    """Normalize section codes like '3.1 B & C' / '3.1B & C' -> '3.1BC', '1.1 & 1.2' -> '1.1&1.2'."""
    s = re.sub(r"\s+", "", raw.strip()).upper()
    s = re.sub(r"([A-Z])&([A-Z])", r"\1\2", s)
    return s


def _fix_arcs_in_math(s: str) -> str:
    r"""Convert `$AB ⌢:BC ⌢:CD ⌢=1:2:3$` (and single `$QRST ⌢$`) to KaTeX `\overset{\frown}{...}`."""
    def _repl_math(m):
        inner = m.group(1)
        if "⌢" not in inner:
            return m.group(0)
        fixed = re.sub(r"([A-Za-z0-9'’]{1,6})\s*⌢", lambda a: rf"\overset{{\frown}}{{{a.group(1)}}}", inner)
        return f"${fixed}$"

    s = re.sub(r"\$([^$\n]+)\$", _repl_math, s)
    return s


def _normalize_5a_raw(s: str) -> str:
    if not s:
        return ""
    s = re.sub(r"\[\[EQ_CHECK:[^\]]*\]\]", "", s)
    s = re.sub(r"__FENCE:\s*", "", s)
    s = s.replace("Ȃ", "").replace("ȃ", "")
    s = re.sub(r"\$(\s*\\\\\s*)+", "$", s)
    for a, b in [
        ("\uf07e", "∼"), ("\uf0a2", "'"), ("\u2032", "'"), ("\u2033", "''"),
        ("\uf0ae", "→"), ("\uf0e8", "⇒"), ("\uf0b0", "°"),
        ("\uf0d0", "∠"), ("\uf044", "△"), ("\uf05c", "∴"), ("\uf027", "'"),
        ("\uf02d", "-"), ("\uf03d", "="), ("\uf0b4", "×"), ("\uf0b8", "÷"),
        ("\uf0bb", "≈"), ("\uf040", "≅"), ("\uf05e", "⊥"), ("\uf02f", "/"),
        ("\uf050", "✓"), ("\uf04f", "✗"),
        ("\uf072", "△"), ("\uf080", "⊙"), ("\uf09d", "⊙"), ("\uf0fc", "✓"),
        ("\uf0fb", "✗"), ("\uf0b7", "•"), ("\uf0a8", "☐"), ("\uf067", "γ"),
        ("\uf066", "φ"), ("\uf052", "□"), ("\uf07c", "|"), ("\uf083", "←"),
        ("\uf029", ")"), ("\uf031", "1"), ("\uf04d", "M"),
    ]:
        s = s.replace(a, b)
    s = s.replace("ü", "✓").replace("û", "✗")

    # Convert circle arc notation BEFORE stripping [[CHECK]]
    s = _fix_arcs_in_math(s)

    def _sys_fix(m):
        inner = re.sub(r"(?<!\\)%", r"\\%", m.group(1).strip())
        return rf"$$\begin{{cases}} {inner} \end{{cases}}$$"

    s = re.sub(r"\$([^$\n]*?\\\\[^$\n]*?)\{\s*\$\s*\[\[CHECK\]\]", _sys_fix, s)
    s = re.sub(r"\$\s*\[\[CHECK\]\]", "$", s)
    s = s.replace("[[CHECK]]", "")
    s = re.sub(r"([A-Za-z0-9)\]])[-–−]\$\^\{([^{}]+)\}\$", r"\1$^{-\2}$", s)
    s = re.sub(r"(?<=[A-Za-z0-9)\]])\s*[-–−]\s*\$\^\{([^{}]+)\}\$", r"$^{-\1}$", s)
    s = re.sub(r"__EMB_\d+__", "", s)
    # Strip combining macron \u0304 (broken MTEF overbar in 5A01C005)
    s = s.replace("\u0304", "")
    # Replace lone pipe inside math `$|$` with plain `|` (prevents pipe_in_latex)
    s = re.sub(r"\$\s*\|\s*\$", "|", s)
    return s


def _fix_latex_spaces(s: str) -> str:
    """Fix glued LaTeX control sequences like \\circsin -> \\circ sin, \\ranglePRQ -> \\rangle PRQ, and trailing '{'."""
    def _fix_span(m):
        inner = m.group(1)
        inner = re.sub(r"\\circ(?=[A-Za-z])", r"\\circ ", inner)
        inner = re.sub(
            r"\\(angle|langle|rangle|triangle|perp|parallel|approx|equiv|cong|sim|pm|mp|times|div|le|ge|ne|cdot|pi|theta|alpha|beta|gamma|phi)(?=[A-Za-z])",
            r"\\\1 ",
            inner,
        )
        if inner.endswith("{") and inner.count("{") > inner.count("}"):
            inner = inner.rstrip("{")
        inner = inner.strip()
        if not inner:
            return ""
        return f"${inner}$"

    return re.sub(r"(?<!\\)\$([^$\n]+?)\$", _fix_span, s)


_HKD_PROSE_RE = re.compile(
    r"^\d+(?:[ ,]\d{3})*(?:\.\d+)?(?![0-9A-Za-z\\^{}_=+<>*/-])(?:\s*[,.;:\uFF0C\u3001](?!\d)|\s+(?:and|or|to|with|for|is|was|are|less|more|than|each|per|in|at|of|by|respectively|from|he|she|they|it|a|an|the|if|when|where|which|that|on|as|be|costs?|profit|total|price|monthly|weekly|yearly|million|thousand)\b)",
    re.I,
)


def _fix_latex_spans_5a(line: str) -> str:
    """
    Safe LaTeX + HKD currency processor that NEVER breaks valid math spans like
    `$4 cm$`, `$20$`, `$5<x<17$`, `$84-9x<14x-35$`, or `$18 cm=\\overset{\\frown}{2AB}$`.
    """
    if not line or "$" not in line:
        return line
    # Protect display math $$...$$
    saved = []

    def _stash(m):
        saved.append(re.sub(r"(?<!\\)%", r"\\%", m.group(0)))
        return f"\x00DISP{len(saved)-1}\x00"

    line = re.sub(r"\$\$.*?\$\$", _stash, line)
    line = re.sub(r"\(\$\)", r"(\\$)", line)
    # Escape unambiguous currency pairs like `$x and $y`
    line = re.sub(r"(?<!\\)\$([a-zA-Z])\s+(and|or)\s+\$([a-zA-Z])\b", r"\\$\1 \2 \\$\3", line)

    # Fix stray `$^{ce})` without closing `$` or unmatched `\$` at end of aligned block
    line = re.sub(r"(?<!\$)\$\^\{ce\}\)(?!\$)", r"$^{ce}$)", line)
    # Fix `=19 000-400x-200y=$[19 000-...]` where `$` starts currency before `[`
    line = re.sub(r"=\$\[", r"= \\$[", line)
    # Fix stray trailing `\\ \$` inside math
    line = re.sub(r"\\\\\s*\\\$\s*$", "", line)
    # Fix unpaired trailing `$` after an equation like "Let C=40x+100y$." -> "Let $C=40x+100y$."
    if len(re.findall(r"(?<!\\)\$", line)) % 2 == 1:
        line = re.sub(
            r"(?<!\$)\b([A-Za-z][A-Za-z0-9_]*\s*=\s*[^$\n]{2,60})\$(?!\$)",
            r"$\1$",
            line,
        )

    # Walk single-$ positions: pair genuine math spans, escape HKD prices
    out = []
    pos = 0
    n = len(line)
    while pos < n:
        m = re.search(r"(?<!\\)\$", line[pos:])
        if not m:
            out.append(line[pos:])
            break
        d1 = pos + m.start()
        out.append(line[pos:d1])
        # Check if there is a next unescaped '$' on this line
        m2 = re.search(r"(?<!\\)\$", line[d1 + 1:])
        if not m2:
            # Unpaired single '$' -> currency if followed by digit/variable, else strip stray '$'
            if re.match(r"\s*\d", line[d1 + 1:]):
                out.append(r"\$")
            else:
                out.append("")
            pos = d1 + 1
            continue
        d2 = d1 + 1 + m2.start()
        inner = line[d1 + 1:d2]
        inner_s = inner.strip()
        # NEVER treat a span containing LaTeX macros `\` or math relations `= < >` as HKD currency!
        has_math_syntax = any(tok in inner_s for tok in ("\\", "=", "<", ">", "^{", "_{"))
        if not inner_s or (
            not has_math_syntax
            and (
                _HKD_PROSE_RE.match(inner_s)
                or (
                    re.match(r"^\d", inner_s)
                    and len(inner_s) > 25
                    and re.search(r"\b(?:costs?|each|table|profit|more|less|make|buy|sell|total|price|monthly|weekly)\b", inner_s, re.I)
                )
            )
        ):
            out.append(r"\$")
            pos = d1 + 1
            continue
        # Valid math span!
        inner_s = re.sub(r"(?<!\\)%", r"\\%", inner_s)
        if "\\\\" in inner_s and "\\begin{" not in inner_s:
            out.append(f"\n$$\\begin{{aligned}} {inner_s} \\end{{aligned}}$$\n")
        else:
            out.append(f"${inner_s}$")
        pos = d2 + 1

    res = "".join(out)
    for i, blk in enumerate(saved):
        res = res.replace(f"\x00DISP{i}\x00", blk)
    return res


def clean_text_5a(s: str, strip_underline: bool = False) -> tuple[str, list[str], bool]:
    s = clean_pua_chars(_normalize_5a_raw(s))
    # Drop pure-garbage single non-ASCII math lines or empty math `$ $`
    kept = []
    for ln in s.split("\n"):
        t = ln.strip()
        if re.fullmatch(r"\$[^\x00-\x7F$]{1,3}\$", t) or re.fullmatch(r"\$\s*\$", t):
            continue
        kept.append(ln)
    s = "\n".join(kept)
    s = re.sub(r"[\u0980-\u09FF]", "", s)

    imgs = base.IMG_TAG_RE.findall(s)
    # Ignore badge-only drawings (NF, DSE, EYA, ~Example, Further Practice, Key Points) when setting has_drw
    _non_badge_drws = [
        m.group(0) for m in re.finditer(r"\[\[DRAWING[^\]]*\]\]", s, flags=re.S)
        if not re.fullmatch(
            r"\[\[DRAWING\s*(?:NF|DSE|EYA|Proof|New in 3rd edition|Non-foundation|~[^\]]*|Let's try the Further Practice[^\]]*|Key Points[^\]]*|Do you remember[^\]]*|\d+\s*marks?[^\]]*)?\s*\]\]",
            m.group(0),
            re.I | re.S,
        )
    ]
    has_drw = bool(_non_badge_drws)
    s = base.IMG_TAG_RE.sub("", s)
    s = re.sub(r"\[\[DRAWING[^\]]*\]\]", "", s, flags=re.S)
    s = base.CHECK_TAG_RE.sub("", s)
    s = base.EQ_CHK_RE.sub("", s)
    s = s.replace("\t", " ")
    s = re.sub(r"[ \u00a0]+", " ", s).strip()
    s = re.sub(r"\s*\(\d+\s*marks?\)\s*$", "", s, flags=re.I).strip()
    s = s.lstrip("•☑\u2022 ")

    def _fix_cases(m):
        inner = re.sub(r"(?<!\\)%", r"\\%", m.group(1).strip())
        return rf"$$\begin{{cases}} {inner} \end{{cases}}$$"

    s = re.sub(r"\$\\?\{([^$]*?\\\\[^$]*?)\\?\}\$?", _fix_cases, s)
    s = re.sub(r"\$([^$]*?\\\\[^$]*?)\{\s*\$", _fix_cases, s)
    while re.search(r"\^\{([^{}]+)\}\s*\^\{([^{}]+)\}", s):
        s = re.sub(
            r"\^\{([^{}]+)\}\s*\^\{([^{}]+)\}",
            lambda m: f"^{{{m.group(1).replace('–', '-').replace('−', '-')}{m.group(2).replace('–', '-').replace('−', '-')}}}",
            s,
        )
    s = re.sub(r"(\\end\{cases\}\$\$)\s*\+?\s*", r"\1\n", s)
    txt = "\n".join(_fix_latex_spans_5a(ln) for ln in s.split("\n"))
    while re.search(r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$", txt):
        txt = re.sub(
            r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$",
            lambda m: f"$^{{{m.group(1)}{m.group(2).replace('–','-').replace('−','-')}{m.group(3)}}}$",
            txt,
        )
    txt = txt.replace("Area of \\Delta", "\\text{Area of }\\triangle ")
    txt = re.sub(r"(\d)\s+°", r"\1°", txt)
    txt = _fix_latex_spaces(txt)
    txt = strip_leaked_exam_headers(txt)
    if strip_underline:
        while r"\underline{" in txt:
            nxt = re.sub(r"\\underline\{([^{}]*)\}", r"\1", txt)
            if nxt == txt:
                break
            txt = nxt
    lines = []
    for ln in txt.split("\n"):
        if re.match(r"^(?:Teacher|Answers?|Solutions?)\s*\(?(?:Basic|Enhanced)\)?\s*$", ln.strip(), re.I):
            continue
        lines.append(ln)
    txt = "\n".join(lines)
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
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
    lines = [ln.strip() for ln in seg_text.splitlines() if ln.strip()]
    # Filter out pure-tag / marking-rubric drawing lines (e.g. "[[DRAWING 4 marks for any correct proof...]]")
    clean_lines = []
    for ln in lines:
        no_tag = TAG_RE.sub("", ln).strip()
        if not no_tag and "[[DRAWING" in ln:
            continue
        if re.match(r"^\d+\s+marks?\s+for\s+any\s+correct\b", no_tag, re.I):
            continue
        clean_lines.append(ln)
    lines = clean_lines
    if not lines:
        return ""
    ul_idx = [i for i, ln in enumerate(lines) if "\\underline{" in ln]
    if ul_idx:
        li = ul_idx[-1]
        ans = _replace_underlines(lines[li])
        ans = re.sub(r"^\s*[=∴∵]\s*", "", ans).strip()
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
    if (
        len(lines) >= 2
        and len(plain_first.strip()) <= 70
        and re.match(r"^(?:For |∵|Let |By |Using |∴|Join )", lines[1])
        and not re.match(r"^(?:∵|∴|Let\b|Join\b|Consider\b|In\s+△|By\b|From\b|Since\b|For\b|When\b|Draw\b|Construct\b|Slope\b|With\b)", lines[0], re.I)
    ):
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
    if not seg_text or not seg_text.strip():
        return ""
    cleaned_probe, _, _ = clean_text_5a(seg_text)
    _, stem_parts = split_parts(stem_clean or "")
    if stem_parts:
        _, seg_parts = split_parts(cleaned_probe)
        _stem_labels = {lbl for lbl, _ in stem_parts}
        raw_matches = [
            m for m in re.finditer(r"\(([a-z])\)", seg_text)
            if m.group(1) in _stem_labels and (m.start() == 0 or seg_text[m.start() - 1] in " \t\n$")
        ]
        _line_matches = [
            m for m in raw_matches
            if m.start() == 0
            or seg_text[max(0, m.start() - 12):m.start()].rstrip(" \t").endswith("\n")
            or seg_text[m.start() - 1] == "\n"
        ]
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
        if any(re.sub(r"^\([a-z]\)\s*", "", p).strip() for p in parts_out) or raw_segs:
            return "\n".join(parts_out)
    return _segment_answer(seg_text)


def _normalize_ans_parts(stem_txt: str, ans_txt: str) -> str:
    if not ans_txt:
        return ans_txt
    _, stem_parts = split_parts(stem_txt)
    if not stem_parts:
        return ans_txt
    labels = [lbl for lbl, _ in stem_parts]
    matches = [
        m for m in re.finditer(r"\(([a-z])\)", ans_txt)
        if m.group(1) in labels and (m.start() == 0 or ans_txt[m.start() - 1] in " \t\n")
    ]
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
    if not sol_txt:
        return ans_txt
    _, stem_parts = split_parts(stem_txt)
    if not stem_parts:
        return ans_txt
    _, ans_parts = split_parts(ans_txt) if ans_txt else (ans_txt, [])
    ans_map = {lbl: re.sub(r"^\([a-z]\)\s*", "", seg).strip() for lbl, seg in ans_parts}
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


def _table_text(blk: dict) -> str:
    return "\n".join(" | ".join(c.replace("\n", " ").strip() for c in r) for r in blk.get("rows") or [])


def _expand_mcq_group_tables(blocks: list[dict], group_headers) -> list[dict]:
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
    out = []
    BARE_NUM_RE = re.compile(r"^(\d{1,3})\.\s*$")
    for blk in blocks:
        if blk.get("type") == "tbl":
            rows = blk.get("rows") or []
            # Case A: bare-number cell paired with adjacent content cell (BasicWS_5A05_02e style: ['1.', '[[IMG:...]]', '2.', '[[IMG:...]]'])
            bare_hits = sum(
                1 for row in rows for ci in range(0, len(row) - 1, 2)
                if BARE_NUM_RE.match((row[ci] or "").strip()) and (row[ci + 1] or "").strip()
            )
            if bare_hits >= 2:
                for row in rows:
                    ci = 0
                    while ci < len(row):
                        c0 = (row[ci] or "").strip()
                        if BARE_NUM_RE.match(c0) and ci + 1 < len(row):
                            c1 = (row[ci + 1] or "").strip()
                            if c1:
                                out.append({"type": "p", "text": f"{c0}\t{c1}"})
                            ci += 2
                        else:
                            if c0 and not re.match(r"^(?:Solution|\[\[DRAWING\s*~.*\]\]\s*Solution)$", c0, re.I):
                                for ln in c0.split("\n"):
                                    if ln.strip():
                                        out.append({"type": "p", "text": ln.strip()})
                            ci += 1
                continue
            # Case B: cells containing numbered lines ('1. text')
            lines = [
                ln.strip()
                for row in rows
                for cell in row
                for ln in (cell or "").split("\n")
                if ln.strip()
            ]
            numbered = [ln for ln in lines if Q_START_RE.match(ln)]
            if len(numbered) >= 2:
                for ln in lines:
                    out.append({"type": "p", "text": ln})
                continue
        out.append(blk)
    return out


def _strip_key_points_preamble(blocks: list[dict]) -> list[dict]:
    """Strip numbered theorems inside 'Key Points' before real worksheet exercises begin."""
    kp_idx = None
    for i, b in enumerate(blocks):
        if b.get("type") == "p" and re.search(r"\bKey\s+Points\b", match_text_of(b.get("text", "")), re.I):
            kp_idx = i
            break
    if kp_idx is None:
        return blocks
    # Scan after Key Points for a clear exercise start:
    # (1) '(In this worksheet...)' or instruction range '(1 – N)', or
    # (2) a reset back to '1.' after numbered key points were already seen.
    seen_kp_num = False
    ex_start = None
    for i in range(kp_idx + 1, len(blocks)):
        b = blocks[i]
        if b.get("type") == "tbl":
            # A bare-number exercise table ends Key Points
            rows = b.get("rows") or []
            if any(re.match(r"^1\.\s*$", (row[0] or "").strip()) for row in rows if row):
                ex_start = i
                break
            continue
        raw = b.get("text", "")
        mt = match_text_of(raw)
        if not mt:
            continue
        if re.match(r"^\(In this worksheet", mt, re.I) or INSTR_RANGE_RE.match(mt):
            ex_start = i
            break
        m_n = re.match(r"^(\d{1,2})\.(?:\s|$)", mt)
        if m_n:
            qn = int(m_n.group(1))
            if seen_kp_num and qn == 1:
                ex_start = i
                break
            if qn in (1, 2, 3):
                seen_kp_num = True
    if ex_start is not None and seen_kp_num:
        return blocks[:kp_idx] + blocks[ex_start:]
    return blocks


def _split_two_col_paras(blocks: list[dict]) -> list[dict]:
    out = []
    seg_re = re.compile(r"(?:^|\t+|(?<=\]\]))(\d{1,3})\.\s+")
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
            if prefix and not re.fullmatch(r"(?:\[\[DRAWING[^\]]*\]\]\s*)+", prefix):
                out.append({"type": "p", "text": prefix})
        for i, m in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(raw)
            seg = raw[m.start():end].strip().strip("\t").strip()
            if seg:
                out.append({"type": "p", "text": seg})
    return out


def _split_inline_opt_lines(blocks: list[dict]) -> list[dict]:
    """Split multi-line paragraphs where an option ('A.\\t...' / 'B.\\t...') begins on a subsequent line,
    and split 2-column option rows ('A.\\t...\\tB.\\t...' even when containing \\begin{cases})."""
    out = []
    for blk in blocks:
        if blk.get("type") != "p":
            out.append(blk)
            continue
        raw = blk.get("text", "")
        # 1. Split on newline before an option label `A.`..`D.`
        if "\n" in raw and re.search(r"\n[ \t]*(?:\[\[DRAWING\]\]\s*)?[A-D]\.[ \t]+", raw):
            segs = re.split(r"\n(?=[ \t]*(?:\[\[DRAWING\]\]\s*)?[A-D]\.[ \t]+)", raw)
            for s in segs:
                if s.strip():
                    out.append({**blk, "text": s.strip()})
            continue
        out.append(blk)

    # 2. Split 2-column option rows on same line (`A.\t...\tB.\t...` or `C.\t...\tD.\t...`)
    out2 = []
    for blk in out:
        if blk.get("type") != "p":
            out2.append(blk)
            continue
        raw = blk.get("text", "")
        stripped = re.sub(r"^(?:\[\[DRAWING\]\]\s*)+", "", raw.strip())
        if re.match(r"^[A-D]\.[ \t]+", stripped):
            cleaned_row = re.sub(r"\[\[DRAWING\]\]", "\t", raw.strip())
            parts = re.split(r"(?:\t+|\s{3,})(?=[A-D]\.[ \t]+)", cleaned_row)
            if len(parts) >= 2 and all(
                re.match(r"^[A-D]\.[ \t]+", p.strip()) for p in parts
            ):
                for p in parts:
                    out2.append({**blk, "text": p.strip()})
                continue
        out2.append(blk)
    return out2


def parse_numbered_stems(blocks: list[dict], group_headers=None) -> list[dict]:
    blocks = _expand_mcq_group_tables(blocks, group_headers)
    blocks = _expand_numbered_tables(blocks)
    blocks = _split_inline_opt_lines(strip_nf_blocks(blocks))
    pre = p1b._preprocess_blocks_for_parse(blocks)
    pre = _split_two_col_paras(pre)
    pre = _split_inline_opt_lines(pre)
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
                tt = _table_text(blk)
                if tt.strip():
                    cur["stem_lines"].append(tt)
            continue
        raw = blk.get("text", "")
        mt = match_text_of(raw)
        if not mt:
            if group_headers:
                drw_inners = [m_d.group(1).strip() for m_d in re.finditer(r"\[\[DRAWING\s+([^\]]+)\]\]", raw)]
                matched_gh = False
                for di in drw_inners:
                    for rx, gname in group_headers:
                        m_g = re.match(rx, di)
                        if m_g:
                            group = gname(m_g) if callable(gname) else gname
                            group_changed = True
                            active_instr = None
                            matched_gh = True
                            break
                    if matched_gh:
                        break
                if matched_gh:
                    continue
            if TAG_RE.search(raw):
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
                    active_instr = None
                    handled = True
                    break
            if handled:
                continue
        if CUSTOM_SKIP_RE.match(mt) or base.HEADER_SKIP_RE.match(mt):
            continue
        if cur is None and not items and re.match(r"^\d{1,3}\.\s+(Understand|Discuss|Describe|Know|Appreciate|Realise|Realize|Explore|Learn|Solve|Use|Apply|Find|Determine)\b", mt) and "$" not in mt and "(" not in mt:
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
        lead_tags = []
        stripped = raw.strip()
        while True:
            m_lt = re.match(r"^(\[\[(?:IMG|DRAWING)[^\]]*\]\])\s*", stripped)
            if not m_lt:
                break
            lead_tags.append(m_lt.group(1))
            stripped = stripped[m_lt.end():]
        m_opt = OPT_LINE_RE.match(stripped)
        if m_opt and (not cur["opts"] or m_opt.group(1) not in cur["opts"] or len(cur["opts"]) < 4):
            if lead_tags:
                non_empty_tags = [t for t in lead_tags if t != "[[DRAWING]]"]
                if non_empty_tags:
                    cur["stem_lines"].append(" ".join(non_empty_tags))
            cur["opts"][m_opt.group(1)] = m_opt.group(2).strip()
        else:
            in_opts = p1b.parse_inline_options_1b(stripped)
            if in_opts and not cur["opts"]:
                if lead_tags:
                    non_empty_tags = [t for t in lead_tags if t != "[[DRAWING]]"]
                    if non_empty_tags:
                        cur["stem_lines"].append(" ".join(non_empty_tags))
                for lbl, val in in_opts:
                    cur["opts"][lbl] = val
            else:
                cur["stem_lines"].append(raw.strip())
    flush()
    return items


def parse_numbered_map(blocks: list[dict], group_headers=None) -> dict:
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
            if group_headers:
                for m_d in re.finditer(r"\[\[DRAWING\s+([^\]]+)\]\]", raw):
                    di = m_d.group(1).strip()
                    for rx, gname in group_headers:
                        m_g = re.match(rx, di)
                        if m_g:
                            group = gname(m_g) if callable(gname) else gname
                            group_changed = True
                            break
            continue
        if group_headers:
            handled = False
            for rx, gname in group_headers:
                m_g = re.match(rx, mt)
                if m_g:
                    group = gname(m_g) if callable(gname) else gname
                    group_changed = True
                    active_instr = None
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
                base_text = m_q.group(2).strip() if m_q else ""
                if m_bare:
                    seed_raw = re.sub(r"^\s*\d{1,3}\.\s*", "", raw).strip()
                    if seed_raw and TAG_RE.search(seed_raw):
                        base_text = seed_raw
                segments = [(qn, base_text)]
                for mm in re.finditer(r"\t+(\d{1,3})\.\s+", first_line):
                    nxt = int(mm.group(1))
                    if nxt == segments[-1][0] + 1:
                        segments.append((nxt, first_line[mm.end():].strip()))
                if len(segments) > 1:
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


def copy_fig_to_mod_5a(raw_fn: str, mod_fig_dir: str, extent_px=None):
    src = os.path.join(RAW_MEDIA_DIR, raw_fn)
    if not os.path.exists(src) or os.path.getsize(src) < 300:
        return None
    try:
        if hashlib.md5(open(src, "rb").read()).hexdigest()[:12] in DECORATIVE_MD5_BLACKLIST:
            return None
    except OSError:
        return None
    os.makedirs(mod_fig_dir, exist_ok=True)
    stem, ext = os.path.splitext(raw_fn)
    short_hash = hashlib.md5(raw_fn.encode("utf-8")).hexdigest()[:10]
    safe_tail = re.sub(r"[^A-Za-z0-9_]+", "_", stem)[-20:].strip("_")
    dst_fn = f"{safe_tail}_{short_hash}{ext.lower() or '.png'}"
    dst = os.path.join(mod_fig_dir, dst_fn)
    if not os.path.exists(dst):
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
# Module-specific item producers
# ---------------------------------------------------------------------------

def items_from_stems_and_marking(stem_blocks, marking_blocks):
    stems = parse_numbered_stems(stem_blocks)
    if marking_blocks is None:
        return [
            {
                "orig_qnum": s["orig_qnum"], "stem_lines": s["stem_lines"], "opts": s["opts"],
                "ans_raw": None, "sol_raw": None, "mc_letter": None,
                "has_drawing": s.get("has_drawing", False),
            }
            for s in stems
        ]
    segmap = parse_numbered_map(marking_blocks)

    def _eq_tokens(text: str):
        t = re.sub(r"\\[a-zA-Z]+", " ", text or "")
        t = re.sub(r"[^a-z0-9]+", " ", t.lower())
        return [w for w in t.split() if len(w) >= 1][:14]

    def _seg_score(stem_lines, seg_lines):
        st = _eq_tokens("\n".join(stem_lines))
        sg = _eq_tokens("\n".join(seg_lines[:3]))
        if not st or not sg:
            return 0.0
        inter = len(set(st) & set(sg))
        return inter / max(1, min(len(set(st)), len(set(sg))))

    used_segs = set()
    mcq_assignment = {}
    for si, s in enumerate(stems):
        if s["opts"] and s["orig_qnum"] in segmap:
            mcq_assignment[si] = segmap[s["orig_qnum"]]
            used_segs.add(s["orig_qnum"])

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
                sc += 0.15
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
            s0 = seg_lines[0].strip()
            m_mc = re.match(r"^([A-D])(?:\s+[1-9][AM](?:\s*[+,]\s*[1-9][AM])*)?\s*$", s0)
            if m_mc:
                mc_letter = m_mc.group(1)
                sol_lines = seg_lines[1:]
        sol_raw = strip_mark_tokens("\n".join(sol_lines), is_analysis=True) if sol_lines else ""
        out.append({
            "orig_qnum": s["orig_qnum"], "stem_lines": s["stem_lines"], "opts": s["opts"],
            "ans_raw": None, "sol_raw": sol_raw or None, "mc_letter": mc_letter,
            "has_drawing": s.get("has_drawing", False), "_derive_from_sol": mc_letter is None,
        })
    return out


def items_qbw(qs_sol_blocks, ch_num: int):
    pre = p1b._preprocess_blocks_for_parse(strip_nf_blocks(qs_sol_blocks))
    items = []
    cur = None
    level = 1
    sec = None
    in_mcq_section = False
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
        first_line = mt.split("\n")[0].strip()
        m_lv = re.match(r"^Level\s+(\d)\s+Questions?\s*$", first_line, re.I)
        if m_lv:
            flush()
            level = int(m_lv.group(1))
            if level >= 3:
                sec = None
            in_mcq_section = False
            state = "stem"
            continue
        if re.match(r"^Exam-type(?:d)?\s+Questions?\s*$", first_line, re.I):
            flush()
            level = 3
            sec = None
            in_mcq_section = False
            state = "stem"
            continue
        if re.match(r"^Multiple\s+Choice\s+Questions?\s*$", first_line, re.I):
            flush()
            in_mcq_section = True
            sec = None
            state = "stem"
            continue
        m_sec = re.match(r"^§\s*(\d+\.\d+[A-Z]?)\b", first_line)
        if m_sec:
            flush()
            sec = norm_sec_code(m_sec.group(1))
            in_mcq_section = False
            state = "stem"
            continue
        if re.match(r"^Chapter\s+\d+\b", first_line):
            continue
        m_id = re.match(r"^\((5A\d{2})([A-Z])(\d{3})\)\s*(.*)$", first_line)
        if m_id:
            flush()
            orig_id = f"{m_id.group(1)}{m_id.group(2)}{m_id.group(3)}"
            letter_code = m_id.group(2)
            tail = m_id.group(4).strip()
            stem_seed = []
            if tail and not QB_BADGE_RE.match(tail):
                stem_seed.append(tail)
            raw_lines = raw.split("\n")
            for rl in raw_lines[1:]:
                if rl.strip():
                    stem_seed.append(rl.strip())
            if letter_code == "E" or in_mcq_section:
                leaf = f"Chapter {ch_num} Multiple-choice Questions"
            elif letter_code in ("C", "D") or level >= 3 or not sec:
                leaf = f"Chapter {ch_num} Level 3 & Exam-type Questions"
            else:
                leaf = QB_SEC_TITLES.get(sec, f"Chapter {ch_num} Level 3 & Exam-type Questions")
            cur = {
                "orig_id": orig_id, "level": level, "sec": sec, "leaf": leaf,
                "stem_lines": stem_seed,
                "sol_lines": [], "opts": {}, "has_drawing": bool(blk.get("_orig_has_drawing")),
            }
            state = "stem"
            continue
        if cur is None:
            continue
        if re.match(r"^Solution\s*:?\s*$", first_line, re.I):
            state = "sol"
            raw_lines = raw.split("\n")
            for rl in raw_lines[1:]:
                if rl.strip():
                    cur["sol_lines"].append(rl.strip())
            continue
        if re.match(r"^\(\d+\s*marks?\)\s*$", mt, re.I):
            continue
        if blk.get("_orig_has_drawing"):
            cur["has_drawing"] = True
        if state == "stem":
            lead_tags = []
            stripped = raw.strip()
            while True:
                m_lt = re.match(r"^(\[\[(?:IMG|DRAWING)[^\]]*\]\])\s*", stripped)
                if not m_lt:
                    break
                lead_tags.append(m_lt.group(1))
                stripped = stripped[m_lt.end():]
            m_opt = OPT_LINE_RE.match(stripped)
            if m_opt and m_opt.group(1) not in cur["opts"]:
                if lead_tags:
                    non_empty_tags = [t for t in lead_tags if t != "[[DRAWING]]"]
                    if non_empty_tags:
                        cur["stem_lines"].append(" ".join(non_empty_tags))
                cur["opts"][m_opt.group(1)] = m_opt.group(2).strip()
            else:
                in_opts = p1b.parse_inline_options_1b(stripped)
                if in_opts and not cur["opts"]:
                    if lead_tags:
                        non_empty_tags = [t for t in lead_tags if t != "[[DRAWING]]"]
                        if non_empty_tags:
                            cur["stem_lines"].append(" ".join(non_empty_tags))
                    for lbl, val in in_opts:
                        cur["opts"][lbl] = val
                else:
                    cur["stem_lines"].append(raw.strip())
        else:
            cur["sol_lines"].append(raw.strip())
    flush()

    out = []
    for it in items:
        sol_lines = [
            ln for ln in it["sol_lines"]
            if not re.match(r"^\[\[DRAWING\s+\d+\s+marks?\s+for\s+any\s+correct\b", ln.strip(), re.I)
        ]
        mc_letter = None
        if it["opts"] and sol_lines:
            first_sol = match_text_of(sol_lines[0]).strip()
            m_ans = re.match(r"^(?:Answer\s*:\s*)?([A-D])[_\s.:]*$", first_sol, re.I)
            if m_ans:
                mc_letter = m_ans.group(1).upper()
                sol_lines = sol_lines[1:]
        sol_raw = strip_mark_tokens("\n".join(sol_lines), is_analysis=True) if sol_lines else ""
        out.append({
            "orig_qnum": 0, "orig_id": it["orig_id"], "sec": it["sec"], "leaf": it["leaf"],
            "stem_lines": it["stem_lines"], "opts": it["opts"],
            "ans_raw": None, "sol_raw": sol_raw or None, "mc_letter": mc_letter,
            "has_drawing": it["has_drawing"], "_derive_from_sol": mc_letter is None,
        })
    return out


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
    groups = []
    cur = None
    for blk in pre:
        if blk.get("type") == "p":
            mt = match_text_of(blk.get("text", ""))
            m_q = re.match(r"^Question\s+(\d+)\b\s*(.*)$", mt)
            if m_q:
                cur = (int(m_q.group(1)), [])
                groups.append(cur)
                rest = m_q.group(2).strip()
                if rest:
                    cur[1].append({"type": "p", "text": rest})
                continue
        if cur is not None:
            cur[1].append(blk)
    out = []
    for qn, blks in groups:
        opts = {}
        stem_lines = []
        opt_raws = []
        tbl_done = False
        for b in blks:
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
        cur_qn = None
        for blk in sol_blocks:
            if blk.get("type") != "tbl":
                continue
            for row in blk.get("rows") or []:
                if not row:
                    continue
                cell0 = row[0].replace("\r", "")
                if re.match(r"^\s*Suggested\s+Solutions\b", cell0, re.I):
                    continue
                # Split multi-question FullSol cells by line-start "N.\t..." / "N. Answer: ..."
                lines = cell0.split("\n")
                for ln in lines:
                    ln_clean = re.sub(r"^\s*(?:\[\[[^\]]*\]\]\s*)+", "", ln)
                    m_q = re.match(r"^\s*(\d{1,3})\.\s+(.*)$", ln_clean)
                    if m_q:
                        cand = int(m_q.group(1))
                        if cur_qn is None or cand == cur_qn + 1 or (cur_qn < cand <= cur_qn + 3):
                            cur_qn = cand
                            sol_map[cur_qn] = m_q.group(2)
                            continue
                    if cur_qn is not None:
                        sol_map[cur_qn] = sol_map.get(cur_qn, "") + "\n" + ln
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


def items_grouped(stem_blocks, ans_blocks, sol_blocks, group_headers):
    stems = parse_numbered_stems(stem_blocks, group_headers=group_headers)
    ans_map = parse_numbered_map(ans_blocks, group_headers=group_headers) if ans_blocks else {}
    sol_map = parse_numbered_map(sol_blocks, group_headers=group_headers) if sol_blocks else {}
    out = []
    for s in stems:
        g = s.get("group", "main")
        qn = s["orig_qnum"]
        ans_lines = ans_map.get((g, qn)) or ans_map.get(qn) or []
        sol_lines = sol_map.get((g, qn)) or sol_map.get(qn) or []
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
    group_headers = [
        (re.compile(r"^(?:Basic|Enhanced)\s+Worksheet\s+([0-9A-Za-z.\s&]+)$", re.I),
         lambda m: norm_sec_code(m.group(1)))
    ]
    stems = parse_numbered_stems(_strip_key_points_preamble(stem_blocks))
    ans_map = parse_numbered_map(ans_blocks, group_headers=group_headers) if ans_blocks else {}
    sol_map = parse_numbered_map(sol_blocks, group_headers=group_headers) if sol_blocks else {}
    n_sec = norm_sec_code(sec_code)
    out = []
    for s in stems:
        qn = s["orig_qnum"]
        ans_lines = ans_map.get((n_sec, qn)) or []
        sol_lines = sol_map.get((n_sec, qn)) or []
        out.append({
            "orig_qnum": qn, "stem_lines": s["stem_lines"], "opts": s["opts"],
            "ans_raw": ("\n".join(ans_lines).strip() or None) if ans_lines else None,
            "sol_raw": (strip_mark_tokens("\n".join(sol_lines), is_analysis=True) or None) if sol_lines else None,
            "mc_letter": None, "has_drawing": s.get("has_drawing", False),
        })
    return out


def parse_lesson_ans(blocks):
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
        m_sec = re.match(r"^Lesson\s+Worksheet\s+([0-9A-Za-z.\s&]+)$", mt, re.I)
        if m_sec:
            flush()
            sec = norm_sec_code(m_sec.group(1))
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
    lines = [ln.rstrip() for ln in cell_text.split("\n")]
    token = None
    stem_lines = []
    segs = []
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
    stem_out = []
    sol_out = []
    if not segs:
        in_sol = False
        for ln in stem_lines:
            if not in_sol:
                m_sol = re.match(r"^Solution\b\s*(.*)$", ln.strip())
                if m_sol:
                    in_sol = True
                    if m_sol.group(1).strip():
                        sol_out.append(m_sol.group(1).strip())
                    continue
                if "Solution" in ln and any(k in ln for k in ("Let ", "∵", "i.e", "Draw ", "Join ", "In ", "Consider ")):
                    before, _s, after = ln.partition("Solution")
                    if before.strip():
                        stem_out.append(before.strip())
                    in_sol = True
                    if after.strip():
                        sol_out.append(after.strip())
                    continue
                stem_out.append(ln)
            else:
                sol_out.append(ln)
    else:
        stem_out = list(stem_lines)
        for lbl, seg_lines in segs:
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


def items_lesson_te(te_blocks, ans_by_sec, sec_code):
    pre = p1b._preprocess_blocks_for_parse(strip_nf_blocks(te_blocks))
    n_sec = norm_sec_code(sec_code)
    ans_entry = ans_by_sec.get(n_sec) or {"checks": [], "tries": {}}
    items = []
    check_buf = None
    check_idx = 0
    try_para_buf = None  # (token, stem_lines, sol_lines, in_sol)

    def flush_try_para():
        nonlocal try_para_buf
        if try_para_buf is None:
            return
        tok, slines, sollines, _ = try_para_buf
        try_para_buf = None
        if not any(ln.strip() for ln in slines):
            return
        ans_lines = ans_entry["tries"].get(tok) if tok else None
        items.append({
            "orig_qnum": 0, "try_token": tok, "stem_lines": slines, "opts": {},
            "ans_raw": ("\n".join(ans_lines).strip() or None) if ans_lines else None,
            "sol_raw": ("\n".join(sollines).strip() or None) if sollines else None,
            "mc_letter": None,
            "has_drawing": any("[[DRAWING" in ln for ln in slines + sollines),
            "_lesson_kind": "try", "_derive_from_sol": ans_lines is None,
        })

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
        stem_lines = [ln for ln in stem_lines if not re.search(r"Let's Check\s*$", ln.replace("’", "'"))]
        if not any(ln.strip() for ln in stem_lines):
            check_buf = None
            return
        ans_lines = ans_entry["checks"][check_idx] if check_idx < len(ans_entry["checks"]) else []
        check_idx += 1
        # Split numbered Let's Check items ('1. ...', '2. ...') into separate items (prevents unsplit_2col)
        num_starts = [
            i for i, ln in enumerate(stem_lines)
            if re.match(r"^(\d{1,2})\.\s+\S", match_text_of(ln))
        ]
        if len(num_starts) >= 2 and [int(re.match(r"^(\d{1,2})\.", match_text_of(stem_lines[i])).group(1)) for i in num_starts] == list(range(1, len(num_starts) + 1)):
            prefix = stem_lines[:num_starts[0]]
            bounds = num_starts + [len(stem_lines)]
            # Split ans_lines by '1.' / '2.' if numbered
            ans_by_n = {}
            cur_an = None
            for aln in ans_lines:
                ma = re.match(r"^(\d{1,2})\.\s*(.*)$", match_text_of(aln))
                if ma:
                    cur_an = int(ma.group(1))
                    ans_by_n.setdefault(cur_an, [])
                    if ma.group(2).strip():
                        ans_by_n[cur_an].append(ma.group(2).strip())
                elif cur_an is not None:
                    ans_by_n[cur_an].append(aln)
            for k in range(len(num_starts)):
                qn_k = k + 1
                seg_s = list(prefix) + stem_lines[bounds[k]:bounds[k + 1]]
                # Strip leading 'N. ' from first line of seg_s
                lead_idx = len(prefix)
                seg_s[lead_idx] = re.sub(r"^\s*\d{1,2}\.\s+", "", seg_s[lead_idx])
                sub_ans = ans_by_n.get(qn_k) or (ans_lines if k == 0 and not ans_by_n else [])
                items.append({
                    "orig_qnum": qn_k, "stem_lines": seg_s, "opts": {},
                    "ans_raw": ("\n".join(sub_ans).strip() or None) if sub_ans else None,
                    "sol_raw": None, "mc_letter": None,
                    "has_drawing": any("[[DRAWING" in ln for ln in seg_s),
                    "_lesson_kind": "check",
                })
        else:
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
                flush_try_para()
                try_col = 1
                for row in rows:
                    for ci, cell in enumerate(row):
                        if "Let's Try" in cell.replace("’", "'"):
                            try_col = ci
                cell_texts = []
                for row in rows:
                    if try_col < len(row) and row[try_col].strip():
                        cell_texts.append(row[try_col].strip())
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
                elif try_para_buf is not None:
                    tt = _table_text(blk)
                    if tt.strip():
                        (try_para_buf[2] if try_para_buf[3] else try_para_buf[1]).append(tt)
            continue
        raw = blk.get("text", "")
        mt = match_text_of(raw).replace("’", "'")
        if re.search(r"Let's Check\s*$", mt) or re.match(r"^Let's Check\b", mt):
            flush_check()
            flush_try_para()
            check_buf = []
            tail = re.sub(r"^.*?Let's Check\s*", "", mt).strip()
            if tail:
                check_buf.append({"type": "p", "text": tail})
            continue
        m_tp = re.match(r"^Let's Try\s+(\d+(?:\.\d+)?)\b(.*)$", mt)
        if m_tp:
            flush_check()
            flush_try_para()
            rest = re.sub(r"^\s*\(from[^)]*\)\s*", "", m_tp.group(2).strip()).strip()
            try_para_buf = [m_tp.group(1), [rest] if rest else [], [], False]
            continue
        if re.match(r"^(?:Key Points|Objectives:|Example\s+\d+|Let's try the Further Practice)\b", mt, re.I):
            flush_check()
            flush_try_para()
            continue
        if try_para_buf is not None:
            if re.match(r"^Solution\b", mt, re.I):
                try_para_buf[3] = True
                tail = re.sub(r"^Solution\s*:?\s*", "", raw.strip(), flags=re.I).strip()
                if tail:
                    try_para_buf[2].append(tail)
            else:
                if raw.strip():
                    (try_para_buf[2] if try_para_buf[3] else try_para_buf[1]).append(raw.strip())
            continue
        if check_buf is not None:
            check_buf.append(blk)
    flush_check()
    flush_try_para()
    for i, it in enumerate(items, 1):
        it["orig_qnum"] = i
    return items


WORKING_START_RE = re.compile(r"^(?:By\s|From\s*\(|∴|∵|Let\b|Solution\b|Alternative\b|Join\b|In\s+△|The given .*can be written)")
_EMPTY_ARRAY_RE = re.compile(r"(?:\\\\\s*)?\\begin\{array\}\{c\}\s*(?:\\\\\s*)?\\end\{array\}")
_EXPR_TASK_RE = re.compile(r"\b(?:Simplify|Expand|Factori[sz]e|Evaluate|Rationali[sz]e|Express)\b", re.I)


_REM_DRW_META_RE = re.compile(
    r"^(?:Do you remember\??|e\.g\.|NF|~.*|Step\s+\d+:|Choose\s+\(|Method of|A\s+(?:quadratic|linear)\b|"
    r"y\s*\|\s*x\b|x\s*\|\s*y\b|\d+\s*$|[xy]\s*=\s*[+-]?\d+\s*$)",
    re.I,
)


def _extract_remedial_drawing_ans(lines: list[str]) -> list[str]:
    """Extract teacher fill-in answers living inside [[DRAWING <ans>]] overlays in Remedial TE docs."""
    ans_pieces = []
    for ln in lines:
        for m in re.finditer(r"\[\[DRAWING\s+([^\]]+)\]\]", ln):
            inner = m.group(1).strip()
            if not inner or "[[IMG:" in inner:
                continue
            if _REM_DRW_META_RE.match(inner):
                continue
            # Skip coordinate-axis label boxes like "y | x | 0 | 4 | 2 | y = ..."
            if inner.count("|") >= 3:
                continue
            ans_pieces.append(inner)
    return ans_pieces


def _split_merged_underline_math(raw: str, n_cols: int):
    """Split a merged multi-column math span like `$eq1=\\underline{a} eq2=\\underline{b} eq3=\\underline{c}$` into n_cols chunks."""
    m = re.fullmatch(r"\s*\$([^$]+)\$\s*", raw)
    if not m or n_cols < 2:
        return None
    inner = m.group(1)
    # Find end positions of each \underline{...} (plus optional trailing unit/rounding like (cor. to 3 sig. fig.))
    ends = []
    i = 0
    while True:
        j = inner.find("\\underline{", i)
        if j < 0:
            break
        k = j + len("\\underline{")
        depth = 1
        while k < len(inner) and depth > 0:
            if inner[k] == "{":
                depth += 1
            elif inner[k] == "}":
                depth -= 1
            k += 1
        # Consume optional trailing "(cor. to ...)" or unit directly attached
        m_tail = re.match(r"^(?:\s*\(cor\.[^)]*\)|\s*(?:cm|m|mm|km)\^?\{?2?\}?)", inner[k:])
        if m_tail:
            k += m_tail.end()
        ends.append(k)
        i = k
    if len(ends) != n_cols:
        return None
    parts = []
    prev = 0
    for idx, e in enumerate(ends):
        chunk = inner[prev: (e if idx < n_cols - 1 else len(inner))].strip()
        parts.append(f"${chunk}$")
        prev = e
    return parts


def items_remedial(blocks):
    pre = p1b._preprocess_blocks_for_parse(strip_nf_blocks(blocks))
    items = []
    cur = None
    active_group = None  # list of items when 2+ questions share a multi-column row
    active_instr = None

    def flush():
        nonlocal cur, active_group
        if active_group:
            for it in active_group:
                if it["lines"] or it.get("instr"):
                    items.append(it)
            active_group = None
            cur = None
            return
        if cur and (cur["lines"] or cur.get("instr")):
            items.append(cur)
        cur = None

    def make_item(qn, seed_text):
        nonlocal active_instr
        instr = None
        if active_instr and active_instr[1] <= qn <= active_instr[2]:
            instr = active_instr[0]
        elif active_instr and qn > active_instr[2]:
            active_instr = None
        it = {"orig_qnum": qn, "lines": [], "instr": instr}
        if seed_text and seed_text.strip():
            it["lines"].append(seed_text.strip())
        return it

    def start(qn, seed_text):
        nonlocal cur
        flush()
        cur = make_item(qn, seed_text)

    CELL_NUM_RE = re.compile(r"^(\d{1,3})\.(?:\s+(.*)|\s*)$", re.S)
    SEG_NUM_RE = re.compile(r"(?:^|\t+|(?<=\]\]))(\d{1,3})\.(?:\s+|(?=\[\[)|$)")

    for blk in pre:
        if blk.get("type") == "tbl":
            for row in blk.get("rows") or []:
                for cell in row:
                    ct = (cell or "").strip()
                    if not ct:
                        continue
                    ct_no_tag = re.sub(r"^(?:\[\[[^\]]*\]\]\s*)+", "", ct)
                    m_cell = CELL_NUM_RE.match(ct_no_tag)
                    if m_cell and not re.match(r"^\d+\.\d", ct_no_tag):
                        tags_pref = ct[: len(ct) - len(ct_no_tag)]
                        start(int(m_cell.group(1)), (tags_pref + (m_cell.group(2) or "")).strip())
                    elif cur is not None:
                        cur["lines"].append(ct)
            continue
        raw = blk.get("text", "")
        mt = match_text_of(raw)
        if not mt:
            if active_group and TAG_RE.search(raw):
                n = len(active_group)
                cols = [c.strip() for c in re.split(r"\t{2,}", raw) if c.strip()]
                if len(cols) == n:
                    for k in range(n):
                        active_group[k]["lines"].append(cols[k])
                else:
                    active_group[0]["lines"].append(raw.strip())
            elif cur is not None and TAG_RE.search(raw):
                cur["lines"].append(raw.strip())
            continue
        if CUSTOM_SKIP_RE.match(mt):
            continue
        m_instr = INSTR_RANGE_RE.match(mt)
        if m_instr and len(m_instr.group(1)) >= 12 and not Q_START_RE.match(mt):
            flush()
            active_instr = (mt, int(m_instr.group(2)), int(m_instr.group(3)))
            continue
        tag_spans = [(m.start(), m.end()) for m in re.finditer(r"\[\[[^\]]*\]\]", raw)]
        matches = [m for m in SEG_NUM_RE.finditer(raw) if not any(a <= m.start() < b for a, b in tag_spans)]
        seg_qns = [int(m.group(1)) for m in matches]
        sequential = bool(seg_qns) and all(seg_qns[i] + 1 == seg_qns[i + 1] for i in range(len(seg_qns) - 1))
        at_start = bool(matches) and (matches[0].start() == 0 or not match_text_of(raw[: matches[0].start()]))
        if matches and (at_start or sequential) and len(seg_qns) >= 1:
            if len(matches) >= 2 and sequential:
                flush()
                grp = []
                for i, m in enumerate(matches):
                    end = matches[i + 1].start() if i + 1 < len(matches) else len(raw)
                    seed = raw[m.end():end].strip().strip("\t").strip()
                    if i == 0 and m.start() > 0:
                        pref0 = raw[:m.start()].strip()
                        if pref0 and not match_text_of(pref0):
                            seed = (pref0 + " " + seed).strip()
                    grp.append(make_item(seg_qns[i], seed))
                active_group = grp
                cur = active_group[-1]
            else:
                for i, m in enumerate(matches):
                    end = matches[i + 1].start() if i + 1 < len(matches) else len(raw)
                    seed = raw[m.end():end].strip().strip("\t").strip()
                    if i == 0 and m.start() > 0:
                        pre_text = raw[:m.start()].strip().strip("\t").strip()
                        if not match_text_of(pre_text):
                            seed = (pre_text + " " + seed).strip()
                        elif cur is not None:
                            cur["lines"].append(pre_text)
                    start(seg_qns[i], seed)
            continue
        if active_group:
            n = len(active_group)
            # Try multi-underline merged math split first (e.g., 3 equations in 1 math span)
            u_parts = _split_merged_underline_math(raw, n)
            if u_parts:
                for k in range(n):
                    active_group[k]["lines"].append(u_parts[k])
                continue
            cols = [c.strip() for c in re.split(r"\t{2,}", raw) if c.strip()]
            if len(cols) != n:
                cols1 = [c.strip() for c in re.split(r"\t+", raw) if c.strip()]
                if len(cols1) == n:
                    cols = cols1
            if len(cols) == n:
                for k in range(n):
                    active_group[k]["lines"].append(cols[k])
            elif len(cols) > n:
                # Chunk evenly across n columns
                step = len(cols) // n
                for k in range(n):
                    seg_c = cols[k * step : (len(cols) if k == n - 1 else (k + 1) * step)]
                    active_group[k]["lines"].append(" ".join(seg_c))
            else:
                # Special case: 2 columns where the 2nd column merged two angle equations "$∠BCD=(54°) ∠BAC=(70°)$"
                if n == 3 and len(cols) == 2:
                    m2 = re.match(r"^\$([^$]+)\$$", cols[1])
                    if m2 and len(re.findall(r"\\angle\s*[A-Z]{2,3}\s*=", m2.group(1))) == 2:
                        sp = re.split(r"(?=\\angle\s*[A-Z]{2,3}\s*=)", m2.group(1))
                        sp = [x.strip() for x in sp if x.strip()]
                        if len(sp) == 2:
                            active_group[0]["lines"].append(cols[0])
                            active_group[1]["lines"].append(f"${sp[0]}$")
                            active_group[2]["lines"].append(f"${sp[1]}$")
                            continue
                active_group[-1]["lines"].append(raw.strip())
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
        ans_override = None

        # Check for [[DRAWING <teacher fill-in>]] overlays (common in KS4/Remedial TE)
        drw_ans = _extract_remedial_drawing_ans(flat)
        has_blanks = any("____" in ln for ln in flat)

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
        if not _split_done:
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
            else:
                in_sol = False
                body = []
                for ln in flat:
                    mt_ln = match_text_of(ln)
                    if not in_sol and (body or instr) and (
                        WORKING_START_RE.match(mt_ln)
                        or ln.lstrip().startswith("$")
                        or "\\underline{" in ln
                        or re.match(r"^(?:The solutions?\s+of|Graphical representation:|Area\s+of\s+△|∠[A-Z]{2,3}\s*=|x\s*=|y\s*=)", mt_ln, re.I)
                    ):
                        in_sol = True
                    body.append(ln)
                    if in_sol:
                        sol_lines.append(ln)
                    else:
                        stem_lines.append(ln)
                if instr:
                    stem_lines = [instr] + stem_lines

        # If teacher fill-in answers live in [[DRAWING ...]] boxes, attach them cleanly
        if drw_ans and (has_blanks or not sol_lines):
            # Pair (a)/(b) parts if stem has subparts
            part_ans = []
            cur_p = None
            for ln in flat:
                mp = re.match(r"^\(([a-z])\)", match_text_of(ln))
                if mp:
                    cur_p = mp.group(1)
                da = _extract_remedial_drawing_ans([ln])
                if da:
                    if cur_p:
                        part_ans.append((cur_p, "; ".join(da)))
                    else:
                        part_ans.append((None, "; ".join(da)))
            if any(p for p, _ in part_ans):
                by_p = collections.OrderedDict()
                for p, v in part_ans:
                    if p:
                        by_p[p] = (by_p[p] + "; " + v) if p in by_p else v
                ans_override = "\n".join(f"({p}) {v}" for p, v in by_p.items())
            else:
                ans_override = "; ".join(drw_ans)
            if not sol_lines:
                sol_lines = [ans_override]

        # Graphical-only TE shading/sketching questions (answer is the shaded diagram in TE)
        stem_joined = " ".join(stem_lines).lower()
        if not ans_override and not sol_lines and re.search(r"\b(shade|sketch|draw|plot|represent.*graphically|solve.*graphically)\b", stem_joined):
            ans_override = "See graphical solution."

        out.append({
            "orig_qnum": it["orig_qnum"], "stem_lines": stem_lines, "opts": {},
            "ans_raw": ans_override,
            "sol_raw": ("\n".join(sol_lines).strip() or None) if sol_lines else None,
            "mc_letter": None,
            "has_drawing": any("[[DRAWING" in ln or "[[IMG:" in ln for ln in stem_lines),
            "_derive_from_sol": ans_override is None,
        })
    return out


# ---------------------------------------------------------------------------
# Pairing helpers for 5A_TR sources.json (which omits pair_key)
# ---------------------------------------------------------------------------

def pair_sources(sources: list[dict]):
    """Build lookup maps for pairing question docs with answer/solution docs."""
    by_mod_label = {(s["module"], s["label"]): s for s in sources}
    by_mod_subdir_role = {}
    for s in sources:
        if s["role"] in ("answer", "solution"):
            by_mod_subdir_role[(s["module"], s["sub_dir"], s["role"])] = s
    return by_mod_label, by_mod_subdir_role


def find_companions(qs: dict, by_mod_label: dict, by_mod_subdir_role: dict):
    mod = qs["module"]
    lbl = qs["label"]
    ans_s, sol_s = None, None
    if mod in ("cont_kit", "term_exam"):
        sol_s = by_mod_label.get((mod, lbl + "_Marking"))
    elif mod in ("adv_mcq", "cross_mcq"):
        if "_Questions_" in lbl:
            ans_s = by_mod_label.get((mod, lbl.replace("_Questions_", "_Answers_")))
            sol_s = by_mod_label.get((mod, lbl.replace("_Questions_", "_Solutions_")))
        elif "_Qs_" in lbl:
            ans_s = by_mod_label.get((mod, lbl.replace("_Qs_", "_Ans_")))
            sol_s = by_mod_label.get((mod, lbl.replace("_Qs_", "_Sol_")))
    elif mod == "exam_focus":
        sol_s = by_mod_label.get((mod, lbl.replace("_Exam-Focus-Plus_E", "_Exam-Focus-Plus_FullSol_E")))
    elif mod == "add_rev":
        ans_s = by_mod_label.get((mod, re.sub(r"_e$", "_Ans_e", lbl)))
        sol_s = by_mod_label.get((mod, re.sub(r"_e$", "_Sol_e", lbl)))
    elif mod == "worksheets":
        ans_s = by_mod_subdir_role.get((mod, qs["sub_dir"], "answer"))
        sol_s = by_mod_subdir_role.get((mod, qs["sub_dir"], "solution"))
    elif mod == "lesson_ws":
        ans_s = by_mod_subdir_role.get((mod, qs["sub_dir"], "answer"))
    return ans_s, sol_s


def extract_ws_sec_code(label: str) -> str:
    """Extract normalized section code from BasicWS/EnhancedWS/LessonWS filename."""
    m = re.search(r"WS_5A0(\d)_([0-9&A-Z]+)e", label)
    if not m:
        return ""
    ch = m.group(1)
    part = m.group(2)
    if "&" in part:
        segs = [f"{ch}.{int(p)}" if p.isdigit() else f"{ch}.{p.lstrip('0')}" for p in part.split("&")]
        return norm_sec_code("&".join(segs))
    m2 = re.match(r"^0*(\d+)([A-Z]*)$", part)
    if m2:
        return norm_sec_code(f"{ch}.{m2.group(1)}{m2.group(2)}")
    return norm_sec_code(f"{ch}.{part}")


# ---------------------------------------------------------------------------
# Item -> ChapterBuilder conversion
# ---------------------------------------------------------------------------

class ItemCtx:
    def __init__(self, stats):
        self.stats = stats
        self.min_page = {}


def process_item(cb, ctx, page_idx, mod_key, mod_fig_dir, path_to_meta,
                 raw_item, leaf_title, leaf_idx, q_seq,
                 q_key, a_key, sol_key, extents, derive_answer_flag):
    stats = ctx.stats
    mod_idx = cb.ch_num
    node_name = f"{mod_idx:02d}.{leaf_idx:02d} {leaf_title}"
    sec_key = f"{mod_key}_{leaf_idx:02d}"

    raw_stem = "\n".join(raw_item.get("stem_lines") or [])
    stem_txt, stem_imgs, stem_drw = clean_text_5a(raw_stem)
    if not stem_txt and not stem_imgs:
        return None

    sol_raw = raw_item.get("sol_raw") or ""
    ans_raw = raw_item.get("ans_raw")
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

    raw_ans = strip_mark_tokens(ans_raw or "", is_analysis=False)
    raw_sol = strip_mark_tokens(sol_raw or "", is_analysis=True)
    ans_txt, ans_imgs, ans_drw = clean_text_5a(raw_ans, strip_underline=True)
    sol_txt, sol_imgs, sol_drw = clean_text_5a(raw_sol, strip_underline=True)
    ans_txt = realign_ans_parts(stem_txt, ans_txt)
    ans_txt = _normalize_ans_parts(stem_txt, ans_txt)
    ans_txt = _fill_ans_from_sol(stem_txt, ans_txt, sol_txt)

    _pfx, _sparts = split_parts(stem_txt)
    if not _sparts and re.search(r"\(a\)", ans_txt):
        ans_txt = re.sub(r"(?m)^\s*\([a-z]\)\s*", "", ans_txt)
        ans_txt = re.sub(r"\s*\([a-z]\)\s*", " ", ans_txt).strip() if "(a)" in ans_txt else ans_txt

    figs = []
    for im in dict.fromkeys(stem_imgs):
        fd = copy_fig_to_mod_5a(im, mod_fig_dir, extent_px=extents.get(im))
        if fd:
            figs.append({"file": fd["file"], "width": fd["width"]})
            path_to_meta[fd["file"]] = fd
            path_to_meta[fd["local_path"]] = fd
            stats["stem_figs"] += 1

    sol_figs = []
    for im in dict.fromkeys(sol_imgs + ans_imgs):
        fd = copy_fig_to_mod_5a(im, mod_fig_dir, extent_px=extents.get(im))
        if fd:
            sol_figs.append({"file": fd["file"], "width": fd["width"]})
            path_to_meta[fd["file"]] = fd
            path_to_meta[fd["local_path"]] = fd
            stats["sol_figs"] += 1

    ans_figs = []
    for im in dict.fromkeys(ans_imgs):
        fd = copy_fig_to_mod_5a(im, mod_fig_dir, extent_px=extents.get(im))
        if fd:
            ans_figs.append({"file": fd["file"], "width": fd["width"]})
            path_to_meta[fd["file"]] = fd
            path_to_meta[fd["local_path"]] = fd

    ans_fig_by_part = {}
    if _sparts and raw_sol and not ans_figs:
        _matches = list(re.finditer(r"(?m)^[ \t]*\(([a-z])\)[ \t]*", raw_sol))
        if _matches:
            _labels = [l for l, _ in _sparts]
            _am = {l: re.sub(r"^\([a-z]\)\s*", "", s).strip() for l, s in (split_parts(ans_txt)[1] if ans_txt else [])}
            for _i, _m in enumerate(_matches):
                _lbl = _m.group(1)
                if _lbl not in _labels or _am.get(_lbl):
                    continue
                _end = _matches[_i + 1].start() if _i + 1 < len(_matches) else len(raw_sol)
                _seg = raw_sol[_m.end():_end]
                _t, _ims, _d = clean_text_5a(_seg, strip_underline=True)
                for _im in dict.fromkeys(_ims):
                    _fd = copy_fig_to_mod_5a(_im, mod_fig_dir, extent_px=extents.get(_im))
                    if _fd:
                        ans_fig_by_part[_lbl] = {"file": _fd["file"], "width": _fd["width"]}
                        path_to_meta[_fd["file"]] = _fd
                        path_to_meta[_fd["local_path"]] = _fd
                        break

    opts = raw_item.get("opts") or {}
    has_4_opts = all(k in opts for k in ("A", "B", "C", "D"))
    qtype = "short_answer"
    opt_list = None
    opt_figs = None
    correct = None
    flags = []

    if has_4_opts:
        is_multi = ("more than 1 answer" in stem_txt.lower()) or ("more than one answer" in stem_txt.lower())
        ans_letters = []
        if mc_letter:
            ans_letters = [mc_letter.upper()]
        elif re.fullmatch(r"[\sA-D,.;/()andor]+", ans_txt.strip(), re.I):
            ans_letters = re.findall(r"\b([A-D])\b", ans_txt.upper())
        if not ans_letters and sol_txt:
            m_ans = re.search(r"(?:answer\s*:\s*|(?:the\s+)?answer\s+is\s+)([A-D])\b", sol_txt, re.I)
            if m_ans:
                ans_letters = [m_ans.group(1).upper()]
        if ans_letters:
            qtype = "multiple_choice" if (is_multi or len(set(ans_letters)) > 1) else "single_choice"
            opt_list = []
            opt_figs = []
            for k in ("A", "B", "C", "D"):
                ot, oimgs, odrw = clean_text_5a(opts[k])
                of = None
                if oimgs:
                    fd = copy_fig_to_mod_5a(oimgs[0], mod_fig_dir, extent_px=extents.get(oimgs[0]))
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
                ot, _oi, _od = clean_text_5a(opts[k])
                opt_dump.append(f"{k}. {ot}")
            stem_txt = (stem_txt + "\n" + "\n".join(opt_dump)).strip()
    elif opts:
        flags.append("CHOICE_ALIGNMENT_CHECK")
        opt_dump = []
        for k in sorted(opts.keys()):
            ot, _oi, _od = clean_text_5a(opts[k])
            opt_dump.append(f"{k}. {ot}")
        stem_txt = (stem_txt + "\n" + "\n".join(opt_dump)).strip()

    if qtype == "short_answer" and not ans_txt and not ans_figs and not ans_fig_by_part:
        flags.append("NO_SOURCE_ANSWER")
        stats["empty_ans"] += 1
    cue_re = re.compile(r"\b(in the figure|as shown|table below|following table|diagram below|the figure shows|the figure below|figure shows)\b", re.I)
    if ((stem_drw or raw_item.get("has_drawing")) and not figs and not opt_figs) or (cue_re.search(stem_txt) and not figs and not opt_figs):
        flags.append("VECTOR_DRAWING_CHECK")
        stats["vector_check"] += 1
    if re.search(r"\[\[(?:EQ_CHECK)|__EMB_\d+__", raw_stem + (ans_raw or "") + sol_raw):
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

    cb.add(
        section_key=sec_key,
        node_name=node_name,
        qnum=q_seq,
        page=q_page or 1,
        level=1,
        qtype=qtype,
        stem=stem_txt,
        answer=ans_txt,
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
    mod_order = cfg["meta"]["module_order"]
    mod_titles = cfg["meta"]["module_titles"]
    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    by_mod_label, by_mod_subdir_role = pair_sources(sources)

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
        if mod_key == "qb":
            leaf_order = list(QB_LEAF_ORDER)
        else:
            leaf_order = []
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
                    d = load_draft(k)
                    if d:
                        for ek, ev in (d.get("media_extents") or {}).items():
                            merged.setdefault(ek, ev)
                extents_cache[cache_key] = merged
            return extents_cache[cache_key]

        def emit(raw_item, leaf_title, q_key, a_key, sol_key, derive_flag):
            if leaf_title not in leaf_idx_map:
                leaf_idx_map[leaf_title] = len(leaf_idx_map) + 1
            leaf_counters[leaf_title] += 1
            before = len(cb.items)
            process_item(
                cb, ctx, page_idx, mod_key, mod_fig_dir, path_to_meta,
                raw_item, leaf_title, leaf_idx_map[leaf_title], leaf_counters[leaf_title],
                q_key, a_key, sol_key, extents_for([q_key, a_key, sol_key]), derive_flag,
            )
            if len(cb.items) == before:
                leaf_counters[leaf_title] -= 1
                return False
            if leaf_title not in sec_order:
                sec_order.append(leaf_title)
            sec_counts[leaf_title] = leaf_counters[leaf_title]
            return True

        for qs in q_sources:
            ans_s, sol_s = find_companions(qs, by_mod_label, by_mod_subdir_role)
            try:
                if mod_key in ("cont_kit", "term_exam"):
                    md = load_draft(sol_s["key"]) if sol_s else None
                    qd = load_draft(qs["key"])
                    raw_items = items_from_stems_and_marking(qd["blocks"], md["blocks"] if md else None)
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], sol_s["key"] if sol_s else qs["key"],
                             sol_s["key"] if sol_s else None, bool(ri.get("_derive_from_sol")))
                elif mod_key == "qb":
                    m_ch = re.search(r"5A0(\d)", qs["label"])
                    ch_num = int(m_ch.group(1)) if m_ch else 1
                    sd = load_draft(qs["key"])
                    raw_items = items_qbw(sd["blocks"], ch_num=ch_num)
                    for ri in raw_items:
                        leaf = ri["leaf"]
                        emit(ri, leaf, qs["key"], qs["key"], qs["key"], bool(ri.get("_derive_from_sol")))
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
                elif mod_key == "worksheets":
                    sec_code = extract_ws_sec_code(qs["label"])
                    qd = load_draft(qs["key"])
                    ad = load_draft(ans_s["key"]) if ans_s else None
                    sd = load_draft(sol_s["key"]) if sol_s else None
                    raw_items = items_basic_enhanced(qd["blocks"], ad["blocks"] if ad else [], sd["blocks"] if sd else [], sec_code)
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], ans_s["key"] if ans_s else qs["key"],
                             sol_s["key"] if sol_s else None, False)
                elif mod_key == "lesson_ws":
                    sec_code = extract_ws_sec_code(qs["label"])
                    a_key_str = ans_s["key"] if ans_s else None
                    if a_key_str and a_key_str not in lesson_ans_cache:
                        lesson_ans_cache[a_key_str] = parse_lesson_ans(load_draft(a_key_str)["blocks"])
                    ans_by_sec = lesson_ans_cache.get(a_key_str, {})
                    td = load_draft(qs["key"])
                    raw_items = items_lesson_te(td["blocks"], ans_by_sec, sec_code)
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], a_key_str if a_key_str else qs["key"],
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

        # Sort QB chapter_tree children in canonical QB_LEAF_ORDER
        if mod_key == "qb":
            sec_order = [t for t in QB_LEAF_ORDER if t in sec_counts] + [t for t in sec_order if t not in QB_LEAF_ORDER]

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
        if re.search(r"\b5A\b|_S_E|_ENG\b|HKDSE|SolQAS", sec["name"])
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

    print("\n=== 5A_TR BUILD SUMMARY ===")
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
