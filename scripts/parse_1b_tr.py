# -*- coding: utf-8 -*-
"""
Structured DOCX-Draft Parser for `1B_TR` (教图 创新数学【教师资源 英文版】 1B).

Reuses the battle-tested parsing, KaTeX safety, formula cleanup, logical image
width, and 3-way page-linkage helpers from `scripts/parse_1a_tr.py`, while mapping
1B's own 12 modules (including shared Workbook Answers, shared Bridging Exercise
Answers, Second Term Exam + Final Exam P1/P2, and official 1B Ch7-Ch12 section names)
with zero `1A` / `_E` / `_S_E` / folder junk in chapter names.

Outputs:
  - `workspaces/1B_TR/<mod>/items.json`
  - `workspaces/1B_TR/full_book_items.json`
  - `workspaces/1B_TR/full_book_mcp_import.json`
  - Updated `workspaces/manifest.json` with a unified `1B_TR` Home Page card.
"""
import hashlib
import json
import os
import re
import shutil
import sys
from datetime import datetime

import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import parse_1a_tr as base
from weixue_builder import ChapterBuilder, register_book_manifest

BOOK_ID = "1B_TR"
BOOK_NAME = "教图 创新数学【教师资源 英文版】 1B"
WS_DIR = os.path.join(ROOT, "workspaces", BOOK_ID)
DRAFT_DIR = os.path.join(WS_DIR, "docx_draft")
RAW_MEDIA_DIR = os.path.join(DRAFT_DIR, "raw_media")
MANIFEST_PATH = os.path.join(ROOT, "books", BOOK_ID, "sources.json")

# Point base module's media/workspace globals at 1B_TR
base.BOOK_ID = BOOK_ID
base.BOOK_NAME = BOOK_NAME
base.WS_DIR = WS_DIR
base.DRAFT_DIR = DRAFT_DIR
base.RAW_MEDIA_DIR = RAW_MEDIA_DIR
base.MANIFEST_PATH = MANIFEST_PATH


def _fix_latex_spans_1b(line: str) -> str:
    """
    Inside `$...$` math spans (skipping `$$...$$` display math):
      1) Trim leading/trailing spaces inside `$ ... $` so inline KaTeX always parses.
      2) Escape bare `%` -> `\\%` so KaTeX never comments out the rest of a macro/line.
      3) Convert multiline `$a \\\\ b$` -> `$$\\begin{aligned} a \\\\ b \\end{aligned}$$`
         (except existing `\\begin{cases}` blocks).
    Outside math spans: escape unambiguous HKD currency amounts like `$1250`, `$18.5`, `$x and $y`.
    """
    # Protect already-converted display math blocks `$$...$$`
    saved = []
    def _stash(m):
        saved.append(m.group(0))
        return f"\x00DISP{len(saved)-1}\x00"
    line = re.sub(r"\$\$.*?\$\$", _stash, line)

    # First escape unambiguous inline currency pairs like `$x and $y`
    line = re.sub(r"(?<!\\)\$([a-zA-Z])\s+(and|or)\s+\$([a-zA-Z])\b", r"\\$\1 \2 \\$\3", line)

    # Pre-escape unambiguous HKD currency amounts BEFORE scanning `$...$` math spans!
    # Matches `$15 000`, `$99.6`, `$100.05` when followed by whitespace/comma/period/closing-punct/×/÷/EOL,
    # while NEVER touching `$133\frac{1}{3}\%$` (`\` after digits), `$30=27+b$` (`=` tight after digits),
    # or `$12x^\circ...$` (`x` after digits).
    line = re.sub(
        r"(?<!\\)\$(\d+(?:[, ]\d{3})*(?:\.\d+)?)(?!\d)(?!\.\d)(?=(?:\s|$|[,.;:!?)\]]|[×÷]|[\u3000-\u9FFF\uFF00-\uFF5E]))",
        r"\\$\1",
        line,
    )
    # Also escape `$(19 + 33)` HKD parenthesized sum when line has odd number of unescaped `$`
    if len(re.findall(r"(?<!\\)\$", line)) % 2 == 1:
        line = re.sub(r"(?<!\\)\$\(", r"\\$(", line)

    # Process paired single-$ spans cleanly
    out = []
    pos = 0
    for m in re.finditer(r"(?<!\\)\$([^$]+?)(?<!\\)\$", line):
        before = line[pos:m.start()]
        out.append(before)
        inner = m.group(1)
        inner_s = inner.strip()
        if re.match(r"^\d+(?:[ ,]\d{3})*(?:\.\d+)?(?!\d)(?!\.\d)(?:\s*[,.;:\uFF0C\u3001]|\s+(?:and|or|to|with|for|is|was|are|less|more|than|each|per|in|at|of|by)\b)", inner_s, re.I):
            out.append("\\$" + inner + "\\$")
        elif re.match(r"^\d+(?:[ ,]\d{3})*(?:\.\d+)?$", inner_s):
            out.append("\\$" + inner_s + "\\$")
        else:
            # Real LaTeX math! Escape bare `%`, trim whitespace, upgrade multiline `\\`
            inner_s = re.sub(r"(?<!\\)%", r"\\%", inner_s)
            if "\\\\" in inner_s and "\\begin{" not in inner_s:
                out.append(f"\n$$\\begin{{aligned}} {inner_s} \\end{{aligned}}$$\n")
            else:
                out.append(f"${inner_s}$")
        pos = m.end()
    tail = line[pos:]
    tail = re.sub(r"(?<!\\)\$(\d+(?:[ ,]\d{3})*(?:\.\d+)?)(?!\d)(?!\.\d)(?![A-Za-z\\^{}_])", r"\\$\1", tail)
    out.append(tail)
    res = "".join(out)
    for i, blk in enumerate(saved):
        blk_fixed = re.sub(r"(?<!\\)%", r"\\%", blk)
        res = res.replace(f"\x00DISP{i}\x00", blk_fixed)
    return res


def clean_text_1b(s: str) -> tuple[str, list[str], bool]:
    """Normalize Symbol-font prime glyphs, fix KaTeX `%`/spaces/multiline, escape HKD `$` safely."""
    if not s:
        return "", [], False
    s = s.replace("\uf0a2", "'").replace("\u2032", "'").replace("\u2033", "''")
    # Reuse base cleanup without its naive currency regex corrupting `$133\frac{1}{3}\%$` or `$30=27+b$`
    imgs = base.IMG_TAG_RE.findall(s)
    has_drawing = bool(base.DRAWING_TAG_RE.search(s))
    s = base.IMG_TAG_RE.sub("", s)
    s = base.DRAWING_TAG_RE.sub("", s)
    s = base.CHECK_TAG_RE.sub("", s)
    s = base.EQ_CHK_RE.sub("[formula]", s)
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
    s = "\n".join(_fix_latex_spans_1b(ln) for ln in s.split("\n"))
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip(), imgs, has_drawing


def _strip_empty_drawing_tags(text: str) -> str:
    """Strip anchor-only [[DRAWING]] tags (no inner text) before option matching."""
    return re.sub(r"\[\[DRAWING\]\]\s*", "", text)


_INLINE_OPT_SPLIT_RE = re.compile(r"(?:^|\t+|\s{2,})([A-D])\.\s*")


def _split_multi_opt_line(text: str) -> list[str]:
    """Split a line containing multiple options (e.g. 'A. fig1\\tB. fig2' or 'A.\\t\\tB.') into separate lines."""
    if not re.match(r"^[A-D]\.(?:\s|$)", text):
        return [text]
    # Use non-consuming lookahead after the dot so 'A.\t\tB.' keeps the separator before 'B.'!
    matches = list(re.finditer(r"(?:^|\t+|\s{2,})([A-D])\.(?=\s|$)", text))
    if len(matches) < 2:
        return [text]
    labels = [m.group(1) for m in matches]
    # Ensure strictly increasing option labels (A->B->C->D or C->D or A->B)
    if any(ord(labels[i]) >= ord(labels[i + 1]) for i in range(len(labels) - 1)):
        return [text]
    parts = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        parts.append(f"{m.group(1)}. {text[m.end():end].strip()}")
    return parts


_LEADING_MEDIA_Q_RE = re.compile(r"^((?:\[\[(?:IMG|DRAWING)[^\]]*\]\][ \t]*)+)(\d{1,3}\.\s+.*)$")
_TWO_COL_Q_RE = re.compile(r"^(\d{1,3}\.\s+.*?)[ \t]+\t+(\d{1,3}\.\s+.*)$")


def _preprocess_blocks_for_parse(blocks: list[dict]) -> list[dict]:
    """
    Fix real-world Word DOCX parsing hazards found in 1B Exam/Worksheets:
      1) Anchor-only `[[DRAWING]]` right before `A./B./C./D.` hides options from OPT_LINE_RE.
      2) Floating images anchored BEFORE a question number (`[[IMG:x.png]]1.\\tFind...`)
         hide the question start from Q_START_RE (caused 9 zero-question docs in Ch08/Ch11!).
         Moving the media tag right AFTER the question line keeps 1-to-1 figure ownership.
      3) Two-column question rows (`1. foo\\t\\t2. bar`) split into two separate question lines.
      4) Multi-column option rows (`A. [[IMG]]\\tB. [[IMG]]`) split into separate option lines.
      5) Option label missing dot typo (`A\\t$72 cm^3$` -> `A.\\t$72 cm^3$`).
      6) `Wrong Answer Feedback:` blocks inside `_Sol` docs pollute `Solution:` text.
    """
    out = []
    for blk in blocks:
        if blk.get("type") != "p":
            out.append(blk)
            continue
        raw = blk.get("text", "")
        has_drw = "[[DRAWING" in raw
        raw_clean = _strip_empty_drawing_tags(raw)
        raw_clean = re.sub(r"^[ \t]+", "", raw_clean)

        # Move leading [[IMG:...]] / [[DRAWING ...]] right BEFORE `1. ...` to the line after it
        trailing_media = []
        m_lm = _LEADING_MEDIA_Q_RE.match(raw_clean)
        if m_lm:
            trailing_media.append(m_lm.group(1).strip())
            raw_clean = m_lm.group(2)

        # Word typo guard: option label missing dot before tab, e.g. 'A\t$72 cm^3$' -> 'A.\t$72 cm^3$'
        raw_clean = re.sub(r"^([A-D])\t+(?=\S)", r"\1.\t", raw_clean)

        # Split two-column numbered questions like '1. 2345 (hundred) __\t2. 9065 (thousand) __'
        m_2c = _TWO_COL_Q_RE.match(raw_clean)
        if m_2c:
            n1 = int(m_2c.group(1).split(".", 1)[0])
            n2 = int(m_2c.group(2).split(".", 1)[0])
            if n2 == n1 + 1:
                out.append({"type": "p", "text": m_2c.group(1).strip(), "_orig_has_drawing": has_drw})
                out.append({"type": "p", "text": m_2c.group(2).strip(), "_orig_has_drawing": has_drw})
                for tm in trailing_media:
                    out.append({"type": "p", "text": tm, "_orig_has_drawing": has_drw})
                continue

        for part in _split_multi_opt_line(raw_clean):
            out.append({"type": "p", "text": part, "_orig_has_drawing": has_drw})
        for tm in trailing_media:
            out.append({"type": "p", "text": tm, "_orig_has_drawing": has_drw})
    return out


def parse_inline_options_1b(text: str) -> list[tuple[str, str]]:
    """Split lines like 'A. foo   B. bar' OR 'C. foo   D. bar' cleanly."""
    matches = list(re.finditer(r"(?:^|\t+|\s{2,})([A-D])\.\s*", text))
    if len(matches) < 2:
        return []
    labels = [m.group(1) for m in matches]
    # Accept A..D or C..D pairs (two-column option layout)
    if labels[0] not in ("A", "C"):
        return []
    out = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        out.append((m.group(1), text[m.end() : end].strip()))
    return out


def parse_sol_file_maps_1b(blocks: list[dict]) -> tuple[dict[int, str], dict[int, str]]:
    """Like base.parse_sol_file_maps, but stops collecting Solution at Wrong Answer Feedback."""
    cleaned = []
    skip_waf = False
    for blk in blocks:
        if blk.get("type") == "p":
            raw = blk.get("text", "").strip()
            if re.match(r"^Wrong\s+Answer\s+Feedback\s*:?$", raw, re.I):
                skip_waf = True
                continue
            if skip_waf:
                if base.Q_START_RE.match(raw) or re.match(r"^(?:Answer|Solution)\s*:?$", raw, re.I):
                    skip_waf = False
                else:
                    continue
        elif skip_waf:
            continue
        cleaned.append(blk)
    return base.parse_sol_file_maps(_preprocess_blocks_for_parse(cleaned))


def parse_embedded_qb_1b(blocks: list[dict]) -> list[dict]:
    """
    Like base.parse_embedded_qb_blocks, but handles:
      - Multi-column option rows & leading [[DRAWING]] already preprocessed
      - Section-header resets (e.g. `Workbook 1B Chapter 7.2`) where qnum resets to 1
      - Explicit `qnum == 1` reset after leaving stem state (prevents swallowing next section!)
    """
    items = []
    cur = None
    state = "stem"

    def flush():
        nonlocal cur
        if cur and cur["stem_lines"]:
            items.append(cur)
        cur = None

    for blk in blocks:
        if blk["type"] == "tbl":
            if cur is None:
                continue
            rows_txt = [" | ".join(c.replace("\n", " ") for c in r) for r in blk["rows"]]
            tbl_line = "\n".join(rows_txt)
            if state == "stem":
                cur["stem_lines"].append(tbl_line)
            elif state == "ans":
                cur["ans_lines"].append(tbl_line)
            else:
                cur["sol_lines"].append(tbl_line)
            continue

        raw = blk["text"].strip()
        if not raw or base.BLANK_PAGE_RE.match(raw) or base.MARKS_LINE_RE.match(raw):
            continue
        if re.match(r"^Workbook\s+1B\b", raw, re.I):
            flush()
            state = "stem"
            continue
        if re.match(r"^Wrong\s+Answer\s+Feedback\s*:?\s*$", raw, re.I):
            if cur:
                state = "waf"
            continue
        if re.match(r"^Answer\s*:\s*$", raw, re.I):
            if cur:
                state = "ans"
            continue
        if re.match(r"^Solution\s*:\s*$", raw, re.I):
            if cur:
                state = "sol"
            continue
        if state == "waf":
            # Skip feedback body until the next question starts
            m_q_waf = base.Q_START_RE.match(raw)
            if not m_q_waf:
                continue
        if base.HEADER_SKIP_RE.match(raw) or (state != "sol" and base.SECTION_SKIP_RE.match(raw) and not base.Q_START_RE.match(raw)):
            continue

        m_q = base.Q_START_RE.match(raw)
        if m_q:
            qn = int(m_q.group(1))
            can_start = (
                cur is None
                or (state != "stem" and (qn == cur["orig_qnum"] + 1 or (qn == 1 and cur["orig_qnum"] >= 3) or qn <= cur["orig_qnum"] + 3))
                or (state == "stem" and qn == cur["orig_qnum"] + 1)
            )
            if can_start:
                # Guard against '(a) 1. ...' inside solution
                if state == "sol" and cur is not None and not (qn == cur["orig_qnum"] + 1 or (qn == 1 and cur["orig_qnum"] >= 3) or (qn <= cur["orig_qnum"] + 3 and qn > cur["orig_qnum"])):
                    cur["sol_lines"].append(raw)
                    continue
                flush()
                cur = {
                    "orig_qnum": qn,
                    "stem_lines": [m_q.group(2).strip()],
                    "opts": {},
                    "ans_lines": [],
                    "sol_lines": [],
                }
                state = "stem"
                continue

        if cur is None:
            continue

        if state == "stem":
            m_opt = base.OPT_LINE_RE.match(raw)
            if m_opt:
                cur["opts"][m_opt.group(1)] = m_opt.group(2).strip()
            else:
                in_opts = parse_inline_options_1b(raw)
                if in_opts:
                    for lbl, val in in_opts:
                        cur["opts"][lbl] = val
                else:
                    cur["stem_lines"].append(raw)
        elif state == "ans":
            cur["ans_lines"].append(raw)
        else:
            cur["sol_lines"].append(raw)

    flush()
    return items


_EP_SUB_RE = re.compile(r"^(\d{1,2}[A-G])\s+(?=[A-Z][a-z])")


def parse_ep_by_subcode(blocks: list[dict], is_question_doc: bool = False):
    """
    Parse All-in-one Exam Pack docs keyed strictly by (sub_code, orig_qnum), e.g. ('1A', 9),
    eliminating collisions when 1A/1B/1C/1D each reset question numbers to 1!
    """
    pre = _preprocess_blocks_for_parse(blocks)
    if is_question_doc:
        items = []
        cur = None
        cur_sub = "ROOT"
        last_q = 0
        skip_kc = False
        for blk in pre:
            if blk["type"] == "tbl":
                if cur is None or skip_kc:
                    continue
                tbl_txt = "\n".join(" | ".join(c.replace("\n", " ") for c in r) for r in blk["rows"])
                if "QR Zone" in tbl_txt or "Teaching Video" in tbl_txt or "Skills Drilling" in tbl_txt:
                    continue
                cur["stem_lines"].append(tbl_txt)
                continue
            raw = blk["text"].strip()
            if not raw or base.BLANK_PAGE_RE.match(raw) or base.MARKS_LINE_RE.match(raw):
                continue
            # Skip front-matter Useful Tools / Key Concepts / Calculator Programs formula sheets
            if re.match(r"^(?:Useful Tools|Key Concepts|Calculator Programs)\s*$", raw, re.I):
                if cur and cur["stem_lines"]:
                    items.append(cur)
                cur = None
                skip_kc = True
                continue
            m_sub = _EP_SUB_RE.match(raw)
            if m_sub:
                if cur and cur["stem_lines"]:
                    items.append(cur)
                cur = None
                cur_sub = m_sub.group(1)
                last_q = 0
                skip_kc = False
                continue
            if skip_kc:
                continue
            if base.HEADER_SKIP_RE.match(raw) or base.SECTION_SKIP_RE.match(raw):
                continue
            if re.match(r"^(?:Public Exam Reference\s*:|Type\s+\d+\s+)", raw, re.I):
                continue
            m_q = base.Q_START_RE.match(raw)
            if m_q:
                qn = int(m_q.group(1))
                if (cur is None and qn == 1) or (qn >= last_q + 1 and qn <= last_q + 5) or (cur is not None and qn == 1 and last_q >= 3):
                    if cur and cur["stem_lines"]:
                        items.append(cur)
                    last_q = qn
                    cur = {
                        "orig_qnum": qn,
                        "sub_code": cur_sub,
                        "stem_lines": [m_q.group(2).strip()],
                        "opts": {},
                        "ans_lines": [],
                        "sol_lines": [],
                    }
                    continue
            if cur is None:
                continue
            m_opt = base.OPT_LINE_RE.match(raw)
            if m_opt:
                cur["opts"][m_opt.group(1)] = m_opt.group(2).strip()
            else:
                in_opts = parse_inline_options_1b(raw)
                if in_opts:
                    for lbl, val in in_opts:
                        cur["opts"][lbl] = val
                else:
                    cur["stem_lines"].append(raw)
        if cur and cur["stem_lines"]:
            items.append(cur)
        return items

    out: dict[tuple[str, int], str] = {}
    cur_sub = "ROOT"
    cur_q = None
    buf = []
    skip_waf_ep = False

    def flush():
        nonlocal cur_q, buf
        if cur_q is not None and buf:
            out[(cur_sub, cur_q)] = "\n".join(buf).strip()
        cur_q = None
        buf = []

    for blk in pre:
        if blk["type"] == "tbl":
            if cur_q is not None and not skip_waf_ep:
                buf.append("\n".join(" | ".join(c.replace("\n", " ") for c in r) for r in blk["rows"]))
            continue
        raw = blk["text"].strip()
        if not raw or base.BLANK_PAGE_RE.match(raw) or base.HEADER_SKIP_RE.match(raw):
            continue
        if re.match(r"^Wrong\s+Answer\s+Feedback\s*:?\s*$", raw, re.I):
            skip_waf_ep = True
            continue
        if skip_waf_ep:
            if _EP_SUB_RE.match(raw) or base.Q_START_RE.match(raw):
                skip_waf_ep = False
            else:
                continue
        m_sub = _EP_SUB_RE.match(raw)
        if m_sub:
            flush()
            cur_sub = m_sub.group(1)
            continue
        m_q = base.Q_START_RE.match(raw)
        if m_q:
            qn = int(m_q.group(1))
            if cur_q is None or qn == cur_q + 1 or qn == 1 or (1 <= qn <= cur_q + 5):
                flush()
                cur_q = qn
                buf = [m_q.group(2).strip()]
                continue
        if cur_q is not None:
            buf.append(raw)
    flush()
    return out


def parse_questions_1b(blocks: list[dict], embedded_qb: bool) -> tuple[list[dict], dict[int, str], dict[int, str]]:
    """Parse question blocks with fixed option detection (handles `[[DRAWING]] C.` and `C. ... D. ...`)."""
    pre = _preprocess_blocks_for_parse(blocks)
    if embedded_qb:
        return parse_embedded_qb_1b(pre), {}, {}
    orig_fn = base.parse_inline_options
    base.parse_inline_options = parse_inline_options_1b
    try:
        return base.parse_generic_blocks(pre)
    finally:
        base.parse_inline_options = orig_fn


def load_meta():
    cfg = json.load(open(MANIFEST_PATH, encoding="utf-8"))
    meta = cfg.get("meta", {})
    ch_titles = {int(k): v for k, v in meta.get("chapter_titles", {}).items()}
    sec_titles = dict(meta.get("section_titles", {}))
    ep_titles = dict(meta.get("exam_pack_titles", {}))
    br_titles = dict(meta.get("bridging_titles", {}))
    return cfg, ch_titles, sec_titles, ep_titles, br_titles


def clean_section_label_1b(mod_key: str, s: dict, ch_titles: dict, sec_titles: dict, ep_titles: dict, br_titles: dict) -> str | None:
    lbl = s["label"]
    low = lbl.lower()
    if "contents" in low or "appendix" in low:
        return None
    if mod_key == "wb":
        m_ch = re.search(r"WB_1B_Ch0?(\d+)", lbl, re.I)
        if m_ch:
            n = int(m_ch.group(1))
            return ch_titles.get(n, f"Chapter {n}")
        if "revmc" in low or "rev" in low:
            return "Revision Test (Multiple-choice Questions)"
    if mod_key == "qb":
        m_sec = re.search(r"Ch0?(\d+)_(\d+\.\d+)", lbl, re.I)
        if m_sec:
            return sec_titles.get(m_sec.group(2), m_sec.group(2))
        m_mc = re.search(r"Ch0?(\d+)_mc", lbl, re.I)
        if m_mc:
            return f"Chapter {int(m_mc.group(1))} Multiple-choice Questions"
        m_ic = re.search(r"Ch0?(\d+)_ic", lbl, re.I)
        if m_ic:
            return f"Chapter {int(m_ic.group(1))} Integrated Questions"
    if mod_key in ("lesson_ws", "further_practice"):
        tier = "Boosting" if "boosting" in low else "Basic"
        m_sec = re.search(r"Ch0?\d+_(\d+\.\d+)", lbl, re.I)
        if m_sec:
            return f"{tier} · {m_sec.group(1)}"
    if mod_key == "prep_ws":
        m_sec = re.search(r"Ch0?\d+_(\d+\.\d+)", lbl, re.I)
        if m_sec:
            return sec_titles.get(m_sec.group(1), m_sec.group(1))
    if mod_key == "test_paper":
        m_sq = re.search(r"SectionQuiz_1B_Ch0?\d+_(\d+\.\d+)", lbl, re.I)
        if m_sq:
            return f"Section Quiz {m_sq.group(1)}"
        m_ct = re.search(r"ChapterTest_1B_Ch0?(\d+)(_pre)?", lbl, re.I)
        if m_ct:
            ch_n = int(m_ct.group(1))
            return f"Chapter Test {ch_n} (Pre)" if m_ct.group(2) else f"Chapter Test {ch_n}"
    if mod_key == "exam":
        if "on_sa" in low:
            return "Second Term Exam"
        if "on_ya_p1" in low:
            return "Final Exam Paper 1"
        if "on_ya_p2" in low:
            return "Final Exam Paper 2"
        return "Term Exam"
    if mod_key in ("tsa_ws", "dse_ws"):
        m_ch = re.search(r"Ch0?(\d+)", lbl, re.I)
        if m_ch:
            n = int(m_ch.group(1))
            return ch_titles.get(n, f"Chapter {n}")
    if mod_key in ("bridging_ex", "bridging_course"):
        m_u = re.search(r"_(\d{2})_", lbl)
        if m_u:
            return br_titles.get(m_u.group(1), f"Unit {m_u.group(1)}")
    if mod_key == "exam_pack":
        m_ep = re.match(r"^(\d{2})_", lbl)
        if m_ep:
            return ep_titles.get(m_ep.group(1), lbl)
    return lbl


def doc_sort_key_1b(mod_key: str, s: dict):
    lbl = s["label"].lower()
    if mod_key == "wb":
        if "revmc" in lbl or "rev" in lbl:
            return (1, 99, lbl)
        m = re.search(r"ch0?(\d+)", lbl)
        return (0, int(m.group(1)) if m else 99, lbl)
    if mod_key in ("qb", "prep_ws"):
        m = re.search(r"ch0?(\d+)_(\d+)\.(\d+)", lbl)
        if m:
            return (0, int(m.group(1)), int(m.group(2)), int(m.group(3)), lbl)
        m_ch = re.search(r"ch0?(\d+)", lbl)
        ch_n = int(m_ch.group(1)) if m_ch else 99
        kind = 1 if "_mc" in lbl else (2 if "_ic" in lbl else 3)
        return (kind, ch_n, 0, 0, lbl)
    if mod_key in ("lesson_ws", "further_practice"):
        tier = 1 if "boosting" in lbl else 0
        m = re.search(r"ch0?(\d+)_(\d+)\.(\d+)", lbl)
        nums = (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else (99, 99, 99)
        return (tier, nums, lbl)
    if mod_key == "test_paper":
        is_ct = 1 if "chaptertest" in lbl else 0
        m = re.search(r"ch0?(\d+)(?:_(\d+)\.(\d+))?", lbl)
        ch_n = int(m.group(1)) if m else 99
        s1 = int(m.group(2)) if (m and m.group(2)) else 0
        s2 = int(m.group(3)) if (m and m.group(3)) else 0
        is_main = 0 if "_pre_" in lbl else 1
        return (is_ct, ch_n, s1, s2, is_main, lbl)
    if mod_key == "exam":
        if "on_sa" in lbl:
            return (0, lbl)
        if "on_ya_p1" in lbl:
            return (1, lbl)
        if "on_ya_p2" in lbl:
            return (2, lbl)
        return (9, lbl)
    return (0, lbl)


def match_key_1b(entry: dict) -> str:
    """Pair Q doc with its sibling Sol/Answers doc (handles WB_1B_SolQAS_Ch07_E <-> WB_1B_Ch07_E)."""
    stem = os.path.splitext(os.path.basename(entry["path"]))[0]
    stem = re.sub(r"_(?:SolQAS|Sol|Solution|Solutions|Answers|Ans|Main|S)(?=_|$)", "", stem, flags=re.I)
    stem = re.sub(r"_E$", "", stem, flags=re.I)
    sub = entry["sub_dir"].replace("/Solutions", "").replace("\\Solutions", "")
    return f"{entry['module']}::{sub}::{stem}".lower()


def parse_wb_shared_answers(blocks: list[dict]) -> dict[str, dict[int, str]]:
    """
    Parse `WB_1B_Answers_E.docx` into {'ch7': {1: ...}, ..., 'rev': {1: ...}}
    so every Workbook chapter receives its clean final answers.
    """
    out: dict[str, dict[int, str]] = {}
    cur_sec = None
    cur_q = None
    buf = []

    def flush_q():
        nonlocal cur_q, buf
        if cur_sec and cur_q is not None and buf:
            txt = "\n".join(buf).strip()
            d = out.setdefault(cur_sec, {})
            d[cur_q] = (d[cur_q] + "\n" + txt) if cur_q in d else txt
        cur_q = None
        buf = []

    for blk in blocks:
        if blk["type"] == "tbl":
            if cur_sec and cur_q is not None:
                buf.append("\n".join(" | ".join(c.replace("\n", " ") for c in r) for r in blk["rows"]))
            continue
        raw = blk["text"].strip()
        if not raw:
            continue
        m_ch = re.match(r"^Chapter\s+(\d+)\b", raw, re.I)
        if m_ch:
            flush_q()
            cur_sec = f"ch{int(m_ch.group(1))}"
            continue
        if re.match(r"^Revision\s+Test\b", raw, re.I):
            flush_q()
            cur_sec = "rev"
            continue
        if base.HEADER_SKIP_RE.match(raw) or base.BLANK_PAGE_RE.match(raw):
            continue
        m_q = base.Q_START_RE.match(raw)
        if m_q and cur_sec:
            qn = int(m_q.group(1))
            if cur_q is None or (1 <= qn <= cur_q + 5) or qn == 1:
                flush_q()
                cur_q = qn
                buf = [m_q.group(2).strip()]
                continue
        if cur_sec and cur_q is not None:
            buf.append(raw)
    flush_q()
    return out


# Visually verified decorative / cartoon-avatar / QR-frame icons (enhanced AND raw content MD5s)
DECORATIVE_MD5_BLACKLIST = {
    "31829632bc1b", "101e0f9501f6",  # cartoon girl avatar (alpha hairclip)
    "f0a6ae218fb6", "22ff550d8f75",  # cartoon dad avatar
    "bcfedc93049c", "b486c1b8b1e6",  # cartoon glasses girl avatar (pi hairclip)
    "ac7d6d53bf71", "76cceb29d661",  # orange exclamation badge icon
    "750dd028b06c", "4fb2244dce81",  # black pushpin icon
    "7c3d7a383646", "1f4b7618e757",  # QR video player frame
}


def copy_fig_to_mod_1b(raw_name: str, mod_fig_dir: str, extent_px: list | None = None, doc_label: str = "", overwrite: bool = False) -> dict | None:
    """Copy native image to module figures/; filter decorative icons and resolve `.bmp` as `{doc_label}__{stem}.png`."""
    candidates = [raw_name]
    stem, ext = os.path.splitext(raw_name)
    ext = ext.lower()
    if ext in (".bmp", ".tif", ".tiff", ".webp"):
        if doc_label:
            candidates.insert(0, f"{doc_label}__{stem}.png")
        candidates.append(f"{stem}.png")
    elif doc_label and "__" not in raw_name:
        candidates.insert(0, f"{doc_label}__{raw_name}")

    for cand in candidates:
        src = os.path.join(RAW_MEDIA_DIR, cand)
        if os.path.exists(src) and os.path.getsize(src) >= 600:
            # Skip visually verified decorative / avatar / QR icons
            raw_md5 = hashlib.md5(open(src, "rb").read()).hexdigest()[:12]
            if raw_md5 in DECORATIVE_MD5_BLACKLIST:
                return None
            cext = os.path.splitext(cand)[1].lower()
            if cext in (".png", ".jpg", ".jpeg", ".gif"):
                res = base.copy_fig_to_mod(cand, mod_fig_dir, extent_px=extent_px, overwrite=overwrite)
                if res:
                    dst = os.path.join(mod_fig_dir, res["file"])
                    if os.path.exists(dst):
                        dm = hashlib.md5(open(dst, "rb").read()).hexdigest()[:12]
                        if dm in DECORATIVE_MD5_BLACKLIST:
                            return None
                return res
            if cext in (".bmp", ".tif", ".tiff", ".webp"):
                try:
                    from PIL import Image
                    os.makedirs(mod_fig_dir, exist_ok=True)
                    short = hashlib.md5(cand.encode("utf-8")).hexdigest()[:12] + ".png"
                    dst = os.path.join(mod_fig_dir, short)
                    if overwrite or not os.path.exists(dst):
                        with Image.open(src) as im:
                            im.convert("RGB").save(dst, "PNG", optimize=True)
                    w_css = base.compute_logical_width(dst, extent_px=extent_px, is_vector_3x=False)
                    return {"file": short, "width": w_css}
                except Exception:
                    return None
    return None


def extract_missing_bmp_media(cfg: dict):
    """Extract embedded .bmp/.tif/.webp bitmaps from docx archives into raw_media as lossless PNGs."""
    import zipfile
    from PIL import Image
    import io
    base_dir = os.path.join(ROOT, cfg["base_dir"])
    os.makedirs(RAW_MEDIA_DIR, exist_ok=True)
    extracted = 0
    for s in cfg["sources"]:
        fp = os.path.join(base_dir, s["path"])
        if not os.path.exists(fp):
            continue
        lbl = s["label"]
        with zipfile.ZipFile(fp) as z:
            for n in z.namelist():
                if not n.startswith("word/media/"):
                    continue
                ext = os.path.splitext(n)[1].lower()
                if ext not in (".bmp", ".tif", ".tiff", ".webp"):
                    continue
                stem = os.path.splitext(os.path.basename(n))[0]
                out_name = f"{lbl}__{stem}.png"
                out_path = os.path.join(RAW_MEDIA_DIR, out_name)
                if not os.path.exists(out_path):
                    raw = z.read(n)
                    with Image.open(io.BytesIO(raw)) as im:
                        im.convert("RGB").save(out_path, "PNG", optimize=True)
                    extracted += 1
    if extracted:
        print(f"[bmp_recover] Extracted {extracted} .bmp/.tif/.webp bitmaps as lossless PNG into {RAW_MEDIA_DIR}", flush=True)


def main():
    cfg, ch_titles, sec_titles, ep_titles, br_titles = load_meta()
    extract_missing_bmp_media(cfg)
    sources = cfg["sources"]

    # Index external answers & solutions
    ans_docs = {}
    sol_docs = {}
    q_docs = []
    shared_wb_ans_entry = None
    shared_br_ans_entry = None
    for s in sources:
        if s["module"] == "wb" and s["role"] == "answer":
            shared_wb_ans_entry = s
            continue
        if s["module"] == "bridging_ex" and s["role"] == "answer":
            shared_br_ans_entry = s
            continue
        if s["role"] == "answer":
            ans_docs[match_key_1b(s)] = s
        elif s["role"] == "solution":
            sol_docs[match_key_1b(s)] = s
        else:
            q_docs.append(s)

    wb_shared_ans_maps = {}
    if shared_wb_ans_entry:
        jp = os.path.join(DRAFT_DIR, f"{shared_wb_ans_entry['key']}.json")
        if os.path.exists(jp):
            wb_shared_ans_maps = parse_wb_shared_answers(json.load(open(jp, encoding="utf-8")).get("blocks", []))

    br_shared_ans_blocks = []
    if shared_br_ans_entry:
        jp = os.path.join(DRAFT_DIR, f"{shared_br_ans_entry['key']}.json")
        if os.path.exists(jp):
            br_shared_ans_blocks = json.load(open(jp, encoding="utf-8")).get("blocks", [])

    # Group question docs by module
    by_mod = {}
    for s in q_docs:
        by_mod.setdefault(s["module"], []).append(s)

    MODULES_ORDER = [
        (1, "wb", "01 Workbook", "Workbook"),
        (2, "qb", "02 Question Bank", "Question Bank"),
        (3, "lesson_ws", "03 Lesson Worksheets", "Lesson Worksheets"),
        (4, "further_practice", "04 Further Practice", "Further Practice"),
        (5, "prep_ws", "05 Preparation Worksheets", "Preparation Worksheets"),
        (6, "test_paper", "06 Test Paper", "Test Paper"),
        (7, "exam", "07 Exam", "Exam"),
        (8, "tsa_ws", "08 TSA Preparation Worksheets", "TSA Preparation Worksheets"),
        (9, "dse_ws", "09 DSE Preparation Worksheets", "DSE Preparation Worksheets"),
        (10, "bridging_ex", "10 Exercises for Bridging to S1", "Exercises for Bridging to S1"),
        (11, "bridging_course", "11 Mathematics Bridging Course (P6 to S1)", "Mathematics Bridging Course (P6 to S1)"),
        (12, "exam_pack", "12 All-in-one Exam Pack", "All-in-one Exam Pack"),
    ]

    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    all_items = []
    chapter_tree = []
    chapter_datasets = []
    first_page_base = None
    first_total_pages = 0

    for ch_num, mod_key, ch_full, ch_short in MODULES_ORDER:
        docs = sorted(by_mod.get(mod_key, []), key=lambda x: doc_sort_key_1b(mod_key, x))
        if not docs:
            continue
        cb = ChapterBuilder(
            ch_num=ch_num,
            ch_title=ch_full,
            ws_sub=mod_key,
            book_prefix=BOOK_ID,
            book_name=BOOK_NAME,
            source_pdf=os.path.join(ROOT, cfg["base_dir"]),
        )
        mod_fig_dir = os.path.join(WS_DIR, mod_key, "figures")
        page_idx = base.build_mod_page_index(mod_key)
        mod_page_base = page_idx["page_base"] if page_idx else f"/workspaces/{BOOK_ID}/pages_3x"
        mod_total_pages = page_idx["total_pages"] if page_idx else 0
        if first_page_base is None and mod_total_pages > 0:
            first_page_base = mod_page_base
            first_total_pages = mod_total_pages
        cb.page_base = mod_page_base
        sec_idx = 0
        sec_counts = {}
        sec_order = []

        for s in docs:
            sec_label = clean_section_label_1b(mod_key, s, ch_titles, sec_titles, ep_titles, br_titles)
            if not sec_label:
                continue
            jpath = os.path.join(DRAFT_DIR, f"{s['key']}.json")
            if not os.path.exists(jpath):
                print(f"  [WARN] Missing draft: {jpath}")
                continue
            draft = json.load(open(jpath, encoding="utf-8"))
            blocks = draft.get("blocks", [])
            doc_extents = dict(draft.get("media_extents") or {})

            sec_idx += 1
            sec_code = f"{ch_num:02d}.{sec_idx:02d}"
            node_name = f"{sec_code} {sec_label}"
            sec_key = f"s{sec_idx:02d}"

            pair_key = match_key_1b(s)
            ans_entry_obj = ans_docs.get(pair_key)
            sol_entry_obj = sol_docs.get(pair_key)

            # All modules whose `_Sol.docx` carries clean single-column questions with repeated
            # shared instructions + inline Answer:/Solution: use `_Sol.docx` as authoritative source!
            SOL_AUTH_MODS = (
                "wb", "lesson_ws", "further_practice", "test_paper",
                "exam", "tsa_ws", "dse_ws", "bridging_ex", "bridging_course",
            )
            parse_draft = draft
            parse_label = s["label"]
            if mod_key in SOL_AUTH_MODS and sol_entry_obj:
                sj_wb = os.path.join(DRAFT_DIR, f"{sol_entry_obj['key']}.json")
                if os.path.exists(sj_wb):
                    parse_draft = json.load(open(sj_wb, encoding="utf-8"))
                    parse_label = sol_entry_obj["label"]
                    doc_extents.update(parse_draft.get("media_extents") or {})
            parse_blocks = parse_draft.get("blocks", [])

            has_inline_ans = any(
                b["type"] == "p" and re.match(r"^Answer\s*:\s*$", b["text"].strip(), re.I)
                for b in parse_blocks
            )
            ep_ans_map = {}
            ep_sol_map = {}
            if mod_key == "exam_pack":
                parsed = parse_ep_by_subcode(parse_blocks, is_question_doc=True)
                ext_ans, ext_sol = {}, {}
            else:
                parsed, ext_ans, ext_sol = parse_questions_1b(parse_blocks, embedded_qb=has_inline_ans)

            # Workbook shared Answers doc linkage (only for answer_doc metadata)
            if mod_key == "wb" and shared_wb_ans_entry:
                ans_entry_obj = ans_entry_obj or shared_wb_ans_entry

            # Bridging Exercises shared Answers doc linkage
            if mod_key == "bridging_ex" and shared_br_ans_entry and not ans_entry_obj:
                ans_entry_obj = shared_br_ans_entry

            if ans_entry_obj and ans_entry_obj is not shared_wb_ans_entry and ans_entry_obj is not shared_br_ans_entry:
                aj = os.path.join(DRAFT_DIR, f"{ans_entry_obj['key']}.json")
                if os.path.exists(aj):
                    ad = json.load(open(aj, encoding="utf-8"))
                    doc_extents.update(ad.get("media_extents") or {})
                    if mod_key == "exam_pack":
                        ep_ans_map = parse_ep_by_subcode(ad.get("blocks", []), is_question_doc=False)
                    else:
                        for k, v in base.parse_numbered_map(ad.get("blocks", [])).items():
                            ext_ans.setdefault(k, v)

            if sol_entry_obj and not (mod_key in SOL_AUTH_MODS and has_inline_ans):
                sj = os.path.join(DRAFT_DIR, f"{sol_entry_obj['key']}.json")
                if os.path.exists(sj):
                    sd = json.load(open(sj, encoding="utf-8"))
                    doc_extents.update(sd.get("media_extents") or {})
                    if mod_key == "exam_pack":
                        ep_sol_map = parse_ep_by_subcode(sd.get("blocks", []), is_question_doc=False)
                    else:
                        a_map, s_map = parse_sol_file_maps_1b(sd.get("blocks", []))
                        for k, v in a_map.items():
                            ext_ans.setdefault(k, v)
                        for k, v in s_map.items():
                            ext_sol.setdefault(k, v)

            if not parsed:
                print(f"  [WARN] 0 questions parsed from {s['key']} ({s['label']})")
                continue

            q_seq = 0
            for q in parsed:
                q_seq += 1
                orig_qn = q["orig_qnum"]

                raw_stem = "\n".join(q["stem_lines"])
                stem_txt, stem_imgs, stem_drw = clean_text_1b(raw_stem)
                if not stem_txt:
                    q_seq -= 1
                    continue

                figs = []
                for im in stem_imgs:
                    copied = copy_fig_to_mod_1b(im, mod_fig_dir, extent_px=doc_extents.get(im), doc_label=parse_label, overwrite=False)
                    if copied:
                        figs.append(copied)

                if mod_key == "exam_pack":
                    ek = (q.get("sub_code", "ROOT"), orig_qn)
                    raw_ans = "\n".join(q["ans_lines"]) if q["ans_lines"] else ep_ans_map.get(ek, "")
                    raw_sol = "\n".join(q["sol_lines"]) if q["sol_lines"] else ep_sol_map.get(ek, "")
                else:
                    raw_ans = "\n".join(q["ans_lines"]) if q["ans_lines"] else ext_ans.get(orig_qn, "")
                    raw_sol = "\n".join(q["sol_lines"]) if q["sol_lines"] else ext_sol.get(orig_qn, "")
                ans_txt, ans_imgs, _ = clean_text_1b(raw_ans)
                sol_txt, sol_imgs, _ = clean_text_1b(raw_sol)

                sol_figs = []
                sol_lbl = sol_entry_obj["label"] if sol_entry_obj else parse_label
                for im in sol_imgs + ans_imgs:
                    copied = copy_fig_to_mod_1b(im, mod_fig_dir, extent_px=doc_extents.get(im), doc_label=sol_lbl, overwrite=False)
                    if copied:
                        sol_figs.append(copied)

                opts = q.get("opts") or {}
                has_4_opts = all(k in opts for k in ("A", "B", "C", "D"))
                qtype = "short_answer"
                opt_list = None
                opt_figs = None
                correct = None
                if has_4_opts:
                    is_multi = "more than 1 answer" in stem_txt.lower() or "more than one answer" in stem_txt.lower()
                    ans_letters = re.findall(r"\b([A-D])\b", ans_txt.upper())
                    if not ans_letters and sol_txt:
                        m_ans = re.search(r"answer\s+is\s+([A-D])\b", sol_txt, re.I)
                        if m_ans:
                            ans_letters = [m_ans.group(1).upper()]
                    if ans_letters:
                        qtype = "multiple_choice" if (is_multi or len(set(ans_letters)) > 1) else "single_choice"
                        opt_list = []
                        opt_figs = []
                        for k in ("A", "B", "C", "D"):
                            ot, oimgs, _ = clean_text_1b(opts[k])
                            of = copy_fig_to_mod_1b(oimgs[0], mod_fig_dir, extent_px=doc_extents.get(oimgs[0]), doc_label=parse_label, overwrite=False) if oimgs else None
                            opt_list.append(ot if (ot or of) else f"Option {k}")
                            opt_figs.append(of)
                        correct = sorted(set(ord(ch) - ord("A") + 1 for ch in ans_letters))
                        if qtype == "single_choice":
                            correct = correct[0]

                if qtype == "short_answer" and not ans_txt:
                    if sol_txt:
                        ans_txt = sol_txt.splitlines()[-1][:200].strip() or "See solution."
                    else:
                        ans_txt = "Refer to source document."

                flags = []
                if stem_drw and not figs:
                    flags.append("VECTOR_DRAWING_CHECK")

                q_entry_key = s["key"]
                ans_entry_key = (
                    ans_entry_obj["key"]
                    if ans_entry_obj
                    else (sol_entry_obj["key"] if sol_entry_obj else q_entry_key)
                )
                sol_entry_key = (
                    sol_entry_obj["key"]
                    if sol_entry_obj
                    else (q_entry_key if sol_txt else None)
                )
                q_page = base.locate_page(page_idx, q_entry_key, orig_qn, stem_txt, fallback=1) or 1
                a_page = (
                    base.locate_page(page_idx, ans_entry_key, orig_qn, (ans_txt or stem_txt), fallback=None)
                    if (page_idx and ans_entry_key)
                    else None
                )
                sol_page = (
                    base.locate_page(page_idx, sol_entry_key, orig_qn, (sol_txt or ans_txt or stem_txt), fallback=None)
                    if (page_idx and sol_entry_key)
                    else None
                )
                if ans_entry_key == sol_entry_key and sol_page:
                    a_page = sol_page

                cb.add(
                    section_key=sec_key,
                    node_name=node_name,
                    qnum=q_seq,
                    page=q_page,
                    level=1,
                    qtype=qtype,
                    stem=stem_txt,
                    answer=ans_txt,
                    options=opt_list,
                    correct=correct,
                    figure=figs if figs else None,
                    option_figures=opt_figs if (opt_figs and any(opt_figs)) else None,
                    title_num=f"#{q_seq:02d}",
                    flags=flags,
                    answer_page=a_page,
                    analysis=sol_txt if sol_txt else None,
                    analysis_figure=sol_figs if sol_figs else None,
                )
                added_it = cb.items[-1]
                added_it["exercise"]["title"] = f"{ch_short} · {sec_label} #{q_seq:02d}"
                for sq in added_it["exercise"].get("item_list", []):
                    if sq.get("type_code") == "short_answer":
                        has_a = any(
                            (c.get("text", "").strip() or c.get("_type") in ("latexFormula", "image"))
                            for b in sq.get("answer", [])
                            for c in b.get("children", [])
                        )
                        if not has_a:
                            sq["answer"] = [{
                                "_key": f"{added_it['id']}_af{sq.get('sort',1)}",
                                "_type": "block",
                                "style": "normal",
                                "children": [{"_type": "span", "_key": f"{added_it['id']}_af{sq.get('sort',1)}-0", "text": "See solution.", "marks": []}],
                                "markDefs": [],
                            }]
                if page_idx:
                    meta_ref = added_it["_meta"]
                    meta_ref["total_pages"] = mod_total_pages
                    meta_ref["analysis_page"] = sol_page
                    q_e = page_idx["by_key"].get(q_entry_key)
                    a_e = page_idx["by_key"].get(ans_entry_key) if ans_entry_key else None
                    s_e = page_idx["by_key"].get(sol_entry_key) if sol_entry_key else None
                    if q_e:
                        meta_ref["question_doc"] = {
                            "label": os.path.basename(q_e.get("source_docx") or q_e["label"]),
                            "start_page": int(q_e["start_page"]),
                            "end_page": int(q_e["end_page"]),
                        }
                    if a_e:
                        meta_ref["answer_doc"] = {
                            "label": os.path.basename(a_e.get("source_docx") or a_e["label"]),
                            "start_page": int(a_e["start_page"]),
                            "end_page": int(a_e["end_page"]),
                        }
                        meta_ref["chapter_answer_pages"] = list(range(int(a_e["start_page"]), int(a_e["end_page"]) + 1))
                    if s_e:
                        meta_ref["analysis_doc"] = {
                            "label": os.path.basename(s_e.get("source_docx") or s_e["label"]),
                            "start_page": int(s_e["start_page"]),
                            "end_page": int(s_e["end_page"]),
                        }

            if q_seq > 0:
                sec_counts[sec_label] = q_seq
                sec_order.append(sec_label)

        if not cb.items:
            continue

        cb.page_base = mod_page_base
        for it in cb.items:
            m = it["_meta"]
            m["chapter_name"] = ch_short
            m["section_name"] = re.sub(r"^\d{2}\.\d{2}\s+", "", m["node_name"])
            m["chapter_path"] = f"{BOOK_NAME} > {ch_short} > {m['section_name']}"
            m["page_base"] = mod_page_base
            for sq in it.get("exercise", {}).get("item_list", []):
                sq["relationTags"] = [
                    {
                        "subject": {"id": 9, "name": "必修数学"},
                        "chapter": [
                            {"name": BOOK_NAME},
                            {"name": ch_short},
                            {"name": m["section_name"]},
                        ],
                        "subject_tag": [
                            {"node_id": 0, "node_name": f"第{int(m['qnum'])}题"}
                        ],
                    }
                ]
            all_items.append(it)

        cb.save(label=f"{BOOK_NAME} · {ch_short}", update_manifest=False)
        chapter_tree.append({
            "name": ch_short,
            "full_name": ch_full,
            "count": len(cb.items),
            "answer_pages": [],
            "children": [{"name": sn, "count": sec_counts[sn]} for sn in sec_order],
        })
        chapter_datasets.append({
            "id": f"{BOOK_ID}_{mod_key}",
            "label": f"{BOOK_NAME} · {ch_short} ({len(cb.items)}题)",
            "shortLabel": ch_short,
            "count": len(cb.items),
            "itemsUrl": f"/workspaces/{BOOK_ID}/{mod_key}/items.json",
            "pagesBaseUrl": mod_page_base,
            "totalPages": mod_total_pages,
            "storageKey": f"weixue_review_{BOOK_ID}_{mod_key}_v1",
        })
        print(f"  [MOD] {ch_full:42s}: {len(cb.items):4d} items, {len(sec_order):2d} sections", flush=True)

    # Save unified full_book_items.json
    full_path = os.path.join(WS_DIR, "full_book_items.json")
    default_pages_base = first_page_base or f"/workspaces/{BOOK_ID}/wb/pages_3x"
    with open(full_path, "w", encoding="utf-8") as f:
        json.dump({
            "build_id": build_id,
            "pipeline": "docx",
            "total_pages": first_total_pages,
            "pages_base_url": default_pages_base,
            "source_pdf": os.path.join(ROOT, cfg["base_dir"]),
            "source_manifest": f"books/{BOOK_ID}/sources.json",
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": BOOK_NAME,
            "chapter_tree": chapter_tree,
            "items": all_items,
        }, f, ensure_ascii=False, indent=2)

    subq_total = sum(len(x["exercise"]["item_list"]) for x in all_items)
    mcp_path = os.path.join(WS_DIR, "full_book_mcp_import.json")
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump({
            "schema_target": "weixue-question-bank-线上 / question_import_submit",
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": BOOK_NAME,
            "chapter_tree": chapter_tree,
            "summary": {
                "total_items": len(all_items),
                "total_sub_questions": subq_total,
            },
            "list": [
                {
                    "type": it["type"],
                    "content": it["content"],
                    "exercise": {
                        **it["exercise"],
                        "item_list": [{k: v for k, v in sq.items() if k != "relationTags"} for sq in it["exercise"]["item_list"]],
                    },
                }
                for it in all_items
            ],
        }, f, ensure_ascii=False, indent=2)

    fig_urls = set()

    def collect_figs(obj):
        if isinstance(obj, list):
            for x in obj:
                collect_figs(x)
        elif isinstance(obj, dict):
            if obj.get("_type") == "image":
                u = obj.get("src") or obj.get("url")
                if u:
                    fig_urls.add(u)
            for v in obj.values():
                if isinstance(v, (list, dict)):
                    collect_figs(v)

    for it in all_items:
        collect_figs(it.get("content", []))
        collect_figs(it.get("exercise", {}).get("item_list", []))

    default_ds = {
        "id": f"{BOOK_ID}_full",
        "label": f"{BOOK_NAME} · 全套资源 ({len(all_items)}题)",
        "shortLabel": f"全套 ({len(all_items)}题)",
        "count": len(all_items),
        "itemsUrl": f"/workspaces/{BOOK_ID}/full_book_items.json",
        "pagesBaseUrl": default_pages_base,
        "totalPages": first_total_pages,
        "storageKey": f"weixue_review_{BOOK_ID}_full_v1",
    }

    register_book_manifest(
        book_id=BOOK_ID,
        title=BOOK_NAME,
        source_pdf_rel=cfg["base_dir"],
        subject_name="必修数学",
        default_dataset=default_ds,
        chapter_datasets=chapter_datasets,
        total_pages=first_total_pages,
        question_count=len(all_items),
        subquestion_count=subq_total,
        figure_count=len(fig_urls),
        chapter_count=len(chapter_tree),
        build_id=build_id,
        cover_url=f"{default_pages_base}/p001.png",
        series="教图 创新数学【教师资源 英文版】",
        category="教师资源",
    )

    print(f"\n[DONE] Unified {BOOK_ID}: {len(all_items)} items, {subq_total} sub-questions, {len(fig_urls)} figures across {len(chapter_tree)} modules -> {full_path}")
    print(f"[DONE] MCP import payload -> {mcp_path}")


if __name__ == "__main__":
    main()
