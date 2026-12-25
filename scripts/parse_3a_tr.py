# -*- coding: utf-8 -*-
"""
Structured DOCX-Draft Parser for `3A_TR` (教图 创新数学【教师资源 英文版】 3A).

Reuses formula cleanup, KaTeX safety, logical image width, and 3-way page-linkage
helpers from `scripts/parse_1a_tr.py` and `scripts/parse_1b_tr.py`, while adding:
  - 3A-specific formula fixes (`$AB ⌢$[[CHECK]]` -> `\\overset{\\frown}{AB}`,
    `\\uf07e` -> `~`/sim, split superscripts, left-brace systems).
  - Exact 13-module, 403-leaf catalog matching `books/3A_TR/CATALOG.md` (adds Essential Skills,
    Bridging to Senior, TSA WS, DSE 2019/2020 papers beyond the 2B 9-module set).
  - Honest empty-answer handling (NO fabricated placeholders like "See solution.").
  - Full `quality_gate` metadata written to `full_book_items.json`.
"""
import collections
import hashlib
import json
import os
import re
import shutil
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import parse_1a_tr as base
import parse_1b_tr as p1b
from weixue_builder import ChapterBuilder, register_book_manifest, split_parts

BOOK_ID = "3A_TR"
BOOK_NAME = "教图 创新数学【教师资源 英文版】 3A"
WS_DIR = os.path.join(ROOT, "workspaces", BOOK_ID)
DRAFT_DIR = os.path.join(WS_DIR, "docx_draft")
RAW_MEDIA_DIR = os.path.join(DRAFT_DIR, "raw_media")
MANIFEST_PATH = os.path.join(ROOT, "books", BOOK_ID, "sources.json")

# Sync globals onto reused helpers
for _m in (base, p1b):
    _m.BOOK_ID = BOOK_ID
    _m.BOOK_NAME = BOOK_NAME
    _m.WS_DIR = WS_DIR
    _m.DRAFT_DIR = DRAFT_DIR
    _m.RAW_MEDIA_DIR = RAW_MEDIA_DIR
    _m.MANIFEST_PATH = MANIFEST_PATH


# Exact fixes for the 2 remaining OLE objects whose MTEF header skipped parsing
# (verified visually once PDF pages render — keep tagged EQ_CHECK_MANUAL for visual sign-off)
EQ_CHECK_MANUAL_NOTES = {}  # fill only after per-item visual verification in 3A


def _normalize_2b_raw(s: str) -> str:
    """Fix 3A-specific Symbol glyphs, arc [[CHECK]] tokens, and left-brace systems."""
    if not s:
        return ""
    # Private-use / Symbol glyphs
    s = s.replace("\uf07e", "∼").replace("\uf0a2", "'").replace("\u2032", "'").replace("\u2033", "''")
    s = s.replace("\uf0ae", "→").replace("\uf0e8", "⇒").replace("\uf0b0", "°")
    s = s.replace("\uf0d0", "∠").replace("\uf044", "△").replace("\uf05c", "∴").replace("\uf027", "'")
    s = s.replace("\uf02d", "-").replace("\uf03d", "=").replace("\uf0b4", "×").replace("\uf0b8", "÷")
    s = s.replace("\uf0bb", "≈").replace("\uf040", "≅").replace("\uf05e", "⊥").replace("\uf02f", "/")
    # Arc notation produced by MathType MTEF: `$AB ⌢$[[CHECK]]` / `$AB⌢$` -> `$\overset{\frown}{AB}$`
    s = re.sub(
        r"\$\s*([A-Za-z0-9'’ ]{1,8}?)\s*⌢\s*\$(?:\[\[CHECK\]\])?",
        lambda m: rf"$\overset{{\frown}}{{{m.group(1).strip()}}}$",
        s,
    )
    # arcs inside longer math segments, and bare-text arcs
    s = re.sub(r"\$([^$\n]+)\$", _arc_in_math, s)
    s = re.sub(r"(?<![A-Za-z\\$])([A-Z]{1,4})⌢", lambda m: rf"$\overset{{\frown}}{{{m.group(1)}}}$", s)
    # Left-brace system produced by MathType: `$eq1 \\ eq2{$[[CHECK]]` -> `$$\begin{cases} ... \end{cases}$$`
    def _sys_fix(m):
        inner = re.sub(r"(?<!\\)%", r"\\%", m.group(1).strip())
        return rf"$$\begin{{cases}} {inner} \end{{cases}}$$"

    s = re.sub(r"\$([^$\n]*?\\\\[^$\n]*?)\{\s*\$\s*\[\[CHECK\]\]", _sys_fix, s)
    # Trailing stray [[CHECK]] after balanced area expressions (Bridging 06)
    s = re.sub(r"\$\s*\[\[CHECK\]\]", "$", s)
    # Fix Word split negative exponents like `y-$^{2}$`, `)-$^{3}$`, `x-$^{n}$` -> `y$^{-2}$`
    s = re.sub(r"([A-Za-z0-9)\]])[-–−]\$\^\{([^{}]+)\}\$", r"\1$^{-\2}$", s)
    # Also fix `y^{6}x-$^{9}` when minus sits right before `$^{`
    s = re.sub(r"(?<=[A-Za-z0-9)\]])\s*[-–−]\s*\$\^\{([^{}]+)\}\$", r"$^{-\1}$", s)
    # Merge split MathType superscript/subscript runs ONLY when adjacent:
    # `$400 × (1-15%)$^{4}$` -> `$400 × (1-15%)^{4}$`; standalone $^{2}$ after
    # other text (`a$^{2}$ ≤ b$^{2}$`) must stay intact (segments not adjacent).
    def _merge_split_runs(txt):
        # Toggle-tokenize by unescaped '$'; merge MATH + TEXT('^{..}'/'_{..}') + MATH
        # into one MATH segment (shared-boundary MathType runs: $BASE$^{SUP}$rest).
        # $$...$$ block segments are kept intact as barriers (merge per segment).
        if "$$" in txt:
            parts = re.split(r"(\$\$[\s\S]+?\$\$)", txt)
            return "".join(p if p.startswith("$$") else _merge_split_runs(p) for p in parts)
        if len(re.findall(r"(?<!\\)\$", txt)) % 2 == 1:
            return txt  # unbalanced chunk: leave pairing to builder
        parts = []
        buf = []
        in_math = False
        i = 0
        while i < len(txt):
            c = txt[i]
            if c == "\\" and i + 1 < len(txt) and txt[i + 1] == "$":
                buf.append(txt[i:i + 2]); i += 2; continue
            if c == "$":
                parts.append((in_math, "".join(buf))); buf = []; in_math = not in_math; i += 1; continue
            buf.append(c); i += 1
        parts.append((in_math, "".join(buf)))
        changed = True
        while changed:
            changed = False
            for idx in range(len(parts) - 2):
                if parts[idx][0] and not parts[idx + 1][0] and parts[idx + 2][0]:
                    t = parts[idx + 1][1]
                    if t.startswith("^") or t.startswith("_"):
                        parts[idx] = (True, parts[idx][1] + t)
                        parts[idx + 1] = (False, parts[idx + 2][1])
                        del parts[idx + 2]
                        changed = True
                        break
        out = []
        for is_math, t in parts:
            out.append(("$" + t + "$") if is_math else t)
        return "".join(out)

    # Shared-boundary runs: `$BASE$^{4}$` (single $ between base and sup).
    # Guard: base must not start with whitespace/^/_ so a preceding segment's
    # closing $ (e.g. in `a$^{2}$ ≤ b$^{2}$`) can never be taken as the opener.
    s = re.sub(r"\$((?![\s\^_])[^$\n]+)\$\^(\{[^}]+\})", r"$\1^\2", s)
    s = re.sub(r"\$((?![\s\^_])[^$\n]+)\$_(\{[^}]+\})", r"$\1_\2", s)
    # Lone-$ variable markers from extraction: `Let $y be...` -> `Let $y$ be...`
    # Guard: only on lines whose unescaped-$ count is odd (a closing $ is missing)
    def _fix_lone_dollar_line(ln):
        cnt = len(re.findall(r"(?<!\\)\$", ln))
        if cnt % 2 == 1:
            ln = re.sub(r"\$([A-Za-z])(\s)", r"$\1$\2", ln, count=1)
        return ln

    s = "\n".join(_fix_lone_dollar_line(ln) for ln in s.split("\n"))
    # HKD currency escaping that preserves math openers ($7-...$, $30=...$, $2x+1$)
    s = _escape_currency(s)
    return s


def _arc_in_math(m):
    inner = re.sub(r"([A-Za-z]{1,4})\s*⌢", r"\\overset{\\frown}{\1}", m.group(1))
    return "$" + inner + "$"


def _escape_currency(s: str) -> str:
    """Escape HKD currency `$` as `\\$` WITHOUT breaking math segments.

    A `$` starts currency only when an amount follows AND it is not a math
    opener: closing `$` right after amount, or operator/backslash/letter
    continuation (`$7-\\frac{m}{2}$`, `$30=27+b$`, `$2x+1$`) means math.
    """
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == "\\" and i + 1 < n and s[i + 1] == "$":
            out.append(s[i:i + 2]); i += 2; continue
        if c != "$":
            out.append(c); i += 1; continue
        m = re.match(r"\d+(?:[ ,]\d{3})*(?:\.\d+)?", s[i + 1:])
        if not m:
            out.append(c); i += 1; continue
        amount_end = i + 1 + m.end()
        rest = s[amount_end:]
        unit = re.match(r"(cm|mm|km|kg|g|m)(?![A-Za-z])", rest)
        after = amount_end + (unit.end() if unit else 0)
        nxt = s[after] if after < n else ""
        if nxt == "$":
            out.append(c); i += 1; continue  # $amount$ math segment
        # closing $ later whose segment contains math indicators -> math opener
        # (e.g. $3 × 4 ÷ 2$, $180 on 1 May...$x$ stays currency: prose segment)
        j = s.find("$", amount_end)
        if j != -1:
            seg = s[i + 1:j]
            if re.search(r"[×÷=<>^_\\+*/°]", seg) or re.search(r"\\[A-Za-z]", seg):
                out.append(c); i += 1; continue
            if re.fullmatch(r"[\d,.\s]+(cm|mm|km|kg|g|m|%)?\s*", seg):
                out.append(c); i += 1; continue
        if unit:
            # currency with unit, e.g. $6cm and... / $180cm.
            if nxt == "" or not (nxt.isalpha() or nxt in "=<>+-×÷*/%^_\\"):
                out.append("\\"); out.append(c); i += 1; continue
            out.append(c); i += 1; continue
        if nxt and (nxt.isalpha() or nxt in "=<>+-×÷*/%^_\\"):
            out.append(c); i += 1; continue  # math opener like $7-..., $30=...
        out.append("\\"); out.append(c); i += 1; continue
    return "".join(out)


def strip_mark_tokens(text: str, is_analysis: bool = False) -> str:
    """Clean Hong Kong DSE marking scheme tokens (`1A`, `1M`, `1M + 1A`, `(1 mark)`) from answers & analysis."""
    if not text:
        return ""
    lines = []
    for ln in text.splitlines():
        # Remove pure mark lines like `1M`, `1A`, `1M + 1A`, `(2 marks)`
        if re.match(r"^\s*(?:[1-9][AM](?:\s*[+,]\s*[1-9][AM])*|\(\d+\s*marks?\)|1M\s+for\b.*)\s*$", ln, re.I):
            continue
        # Remove trailing mark tokens preceded by tab or whitespace
        ln = re.sub(r"(?:\t+|\s+)[1-9][AM](?:\s*[+,]\s*[1-9][AM])*\s*$", "", ln)
        ln = re.sub(r"(?:\t+|\s+)\(\d+\s*marks?\)\s*$", "", ln, flags=re.I)
        # Also remove inline trailing marks after closing parenthesis or number when separated by spaces
        if is_analysis:
            ln = re.sub(r"\s+[1-9][AM](?:\s*\+\s*[1-9][AM])*(?=\s*$)", "", ln)
        ln = ln.strip()
        if ln:
            lines.append(ln)
    return "\n".join(lines).strip()


def realign_ans_parts(stem_txt: str, ans_txt: str) -> str:
    """Realign answer sub-part labels to stem labels when the source Answer block
    has label typos/duplicates (e.g. `(a) 3.6% (c) 4.60%` for stem (a)/(b), or a
    TSA-style `(b) ... = ____` template line followed by a second `(b) 1/6`).
    Builder split_parts() requires exact a,b,c... sequences, so mislabeled
    answers would otherwise leave later sub-questions empty."""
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
    segments = []  # (label_or_None, seg_text_without_marker)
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
            # Duplicate label: if the kept segment is a fill-in template ("= ____")
            # and the duplicate is clean, the duplicate carries the real answer.
            kept = seg_map[lbl]
            if ("____" in kept or "___" in kept) and "____" not in seg and "___" not in seg:
                seg_map[lbl] = seg
            else:
                orphans.append(seg)  # overflow to a missing label below
        else:
            orphans.append(seg)
    missing = [lbl for lbl in stem_labels if lbl not in seg_map]
    for seg in orphans:
        if missing:
            seg_map[missing.pop(0)] = seg
    if missing:
        return ans_txt
    return "\n".join(f"({lbl}) {seg_map[lbl]}".rstrip() for lbl in stem_labels)


def clean_text_2b(s: str, strip_underline: bool = False) -> tuple[str, list[str], bool]:
    s = _normalize_2b_raw(s)
    # [[CHECK]] tokens are stripped silently by clean_text_1b (CHECK_TAG_RE).
    # Re-inject a visible marker iff a CHECK survives _normalize_2b_raw
    # (left-brace systems already converted to \begin{cases} must NOT flag).
    _has_check = ("[[CHECK]]" in s) or ("[[EQ_CHECK" in s)
    txt, imgs, has_drw = p1b.clean_text_1b(s)
    # Merge split MathType/Word superscripts like `y$^{1}$+$^{1}$+$^{1}$` -> `y$^{1+1+1}$`
    while re.search(r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$", txt):
        txt = re.sub(
            r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$",
            lambda m: f"$^{{{m.group(1)}{m.group(2).replace('–','-').replace('−','-')}{m.group(3)}}}$",
            txt,
        )
    # Remove stray space before degree symbol: `78 °` -> `78°`
    txt = re.sub(r"(\d)\s+°", r"\1°", txt)
    # Strip double-underline answer emphasis `\underline{...}` cleanly in answers/analysis
    if strip_underline:
        while r"\underline{" in txt:
            nxt = re.sub(r"\\underline\{([^{}]*)\}", r"\1", txt)
            if nxt == txt:
                break
            txt = nxt
    # Wrap multi-word phrases inside \frac{...} cleanly so KaTeX keeps spaces
    txt = txt.replace("Area of \\Delta", "\\text{Area of }\\triangle ")
    txt = txt.replace("Area of ", "\\text{Area of }") if "\\frac{Area of " in txt else txt
    # Remove any leaked trailing workbook/lesson headers
    lines = []
    for ln in txt.split("\n"):
        if re.match(r"^(?:Workbook|Lesson Worksheets|Further Practice|Preparation Worksheet)\s+3A\b", ln, re.I):
            continue
        lines.append(ln)
    txt = "\n".join(lines)
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    if _has_check and "[[CHECK]]" not in txt:
        txt = (txt + " [[CHECK]]").strip()
    return txt, imgs, has_drw


def copy_fig_to_mod_2b(raw_fn: str, mod_fig_dir: str, extent_px=None, overwrite=False):
    src = os.path.join(RAW_MEDIA_DIR, raw_fn)
    if not os.path.exists(src):
        return None
    os.makedirs(mod_fig_dir, exist_ok=True)
    # Use short deterministic filename to stay well under Windows MAX_PATH
    stem, ext = os.path.splitext(raw_fn)
    short_hash = hashlib.md5(raw_fn.encode("utf-8")).hexdigest()[:10]
    safe_tail = re.sub(r"[^A-Za-z0-9_]+", "_", stem)[-20:].strip("_")
    dst_fn = f"{safe_tail}_{short_hash}{ext.lower() or '.png'}"
    dst = os.path.join(mod_fig_dir, dst_fn)
    if overwrite or not os.path.exists(dst):
        shutil.copy2(src, dst)
    mod_name = os.path.basename(os.path.dirname(mod_fig_dir))
    url = f"/workspaces/{BOOK_ID}/{mod_name}/figures/{dst_fn}"
    # Compute natural/logical CSS display width
    w_css = None
    h_css = None
    if extent_px and isinstance(extent_px, (list, tuple)) and len(extent_px) == 2:
        try:
            ew, eh = float(extent_px[0]), float(extent_px[1])
            if ew > 0 and eh > 0:
                scale = 1.35
                lw = ew * scale
                lh = eh * scale
                if lw > 440:
                    ratio = 440.0 / lw
                    lw, lh = lw * ratio, lh * ratio
                if lh > 250:
                    ratio = 250.0 / lh
                    lw, lh = lw * ratio, lh * ratio
                if lw < 84 and ew >= 40:
                    ratio = 84.0 / lw
                    lw, lh = lw * ratio, lh * ratio
                w_css = int(round(lw))
                h_css = int(round(lh))
        except Exception:
            pass
    if w_css is None:
        w_css = 220
    return {
        "file": dst_fn,
        "url": url,
        "local_path": dst,
        "width": f"{w_css}px",
        "width_int": w_css,
        "height_int": h_css,
    }


def norm_pair_key(mod: str, label: str) -> str:
    x = label.lower()
    x = x.replace("bridgingexercise_s2", "bridgingexercises2")
    x = x.replace("bridgingexercise_s3", "bridgingexercises3")
    x = x.replace("revmc", "revisiontest")
    x = re.sub(r"solqas_", "", x)
    x = re.sub(r"_(?:sol|solutions?|answers|ans|s|e)(?=_|$)", "", x)
    x = re.sub(r"_(?:sol|solutions?|answers|ans|s|e)(?=_|$)", "", x)
    return f"{mod}::{x}"


ES_HDR_RE = re.compile(r"^KS3-.*\((\d+)\)\s*$", re.S)


def es_topic_of(sub_dir: str) -> str:
    return (sub_dir or "").split("/")[0]


def es_worksheet_num(label: str) -> int:
    m = re.search(r"ESWS_.*?(\d+)_E$", label)
    return int(m.group(1)) if m else 0


def split_es_sol_blocks(blocks: list[dict]) -> dict:
    """Split an Essential Skills _Sol doc into {worksheet_num: blocks}.

    Headers look like `KS3-J13-01(a)-1\\t\\tAlgebraic Fractions (1)`.
    """
    groups = {}
    cur_num = None
    for blk in blocks:
        if blk.get("type") == "p":
            m = ES_HDR_RE.match((blk.get("text") or "").strip())
            if m:
                cur_num = int(m.group(1))
                groups.setdefault(cur_num, [])
                continue
        if cur_num is not None:
            groups[cur_num].append(blk)
    return groups


def parse_marked_blocks_2b(blocks: list[dict]) -> list[dict]:
    """Parse docs where each question is followed by `Answer:` and `Solution:` blocks."""
    cleaned = []
    for blk in p1b._preprocess_blocks_for_parse(blocks):
        if blk.get("type") == "p":
            raw = blk.get("text", "").strip()
            # Stop WB chapter header from being absorbed into previous question
            if re.match(r"^Workbook\s+3A\b", raw, re.I):
                cleaned.append({"type": "p", "text": "[[SECTION_BREAK]]"})
                continue
        cleaned.append(blk)

    items = []
    cur = None
    state = "stem"  # stem | ans | sol | waf

    def flush():
        nonlocal cur
        if cur and (cur["stem_lines"] or cur["opts"]):
            items.append(cur)
        cur = None

    for blk in cleaned:
        if blk["type"] == "tbl":
            if cur is None or state == "waf":
                continue
            rows_txt = [" | ".join(c.replace("\n", " ").strip() for c in r) for r in blk["rows"]]
            tbl_line = "\n".join(rows_txt)
            if "QR Zone" in tbl_line or "Teaching Video" in tbl_line or "Skills Drilling" in tbl_line:
                continue
            if state == "stem":
                cur["stem_lines"].append(tbl_line)
            elif state == "ans":
                cur["ans_lines"].append(tbl_line)
            elif state == "sol":
                cur["sol_lines"].append(tbl_line)
            continue

        raw = blk["text"].strip()
        if not raw or base.BLANK_PAGE_RE.match(raw) or base.MARKS_LINE_RE.match(raw):
            continue
        if raw == "[[SECTION_BREAK]]":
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
            if not base.Q_START_RE.match(raw):
                continue
        if base.HEADER_SKIP_RE.match(raw) or (state != "sol" and base.SECTION_SKIP_RE.match(raw) and not base.Q_START_RE.match(raw)):
            continue
        if re.match(r"^(?:END|End\s+of\s+Paper|Refer\s+to\s+(?:Book|HK|TSA)|Public\s+Exam\s+Reference:)", raw, re.I):
            if re.match(r"^(?:END|End\s+of\s+Paper)\s*$", raw, re.I):
                flush()
                state = "stem"
            continue

        # Match question start on the FIRST LINE only: block texts may embed "\n"
        # (e.g. "3.\tWithout drawing... C(3, 1) ... \n2x + 3y = 9."), which breaks
        # Q_START_RE's trailing $ anchor and silently merges questions.
        _raw_lines = raw.split("\n")
        m_q = base.Q_START_RE.match(_raw_lines[0])
        if m_q:
            qn = int(m_q.group(1))
            can_start = (
                cur is None
                or (state != "stem" and (qn == cur["orig_qnum"] + 1 or (qn == 1 and cur["orig_qnum"] >= 2) or (cur["orig_qnum"] < qn <= cur["orig_qnum"] + 5)))
                or (state == "stem" and qn == cur["orig_qnum"] + 1)
            )
            if can_start:
                flush()
                _seed = [m_q.group(2).strip()] + [ln.strip() for ln in _raw_lines[1:] if ln.strip()]
                cur = {
                    "orig_qnum": qn,
                    "stem_lines": _seed,
                    "opts": {},
                    "ans_lines": [],
                    "sol_lines": [],
                    "has_drawing": bool(blk.get("_orig_has_drawing")),
                }
                state = "stem"
                continue

        if cur is None:
            continue

        if blk.get("_orig_has_drawing"):
            cur["has_drawing"] = True

        if state == "stem":
            m_opt = base.OPT_LINE_RE.match(raw)
            if m_opt:
                cur["opts"][m_opt.group(1)] = m_opt.group(2).strip()
            else:
                in_opts = p1b.parse_inline_options_1b(raw)
                if in_opts:
                    for lbl, val in in_opts:
                        cur["opts"][lbl] = val
                else:
                    # Continuation line of last option? Only if opts already started and not a new (a)/(b)
                    cur["stem_lines"].append(raw)
        elif state == "ans":
            cur["ans_lines"].append(raw)
        elif state == "sol":
            cur["sol_lines"].append(raw)

    flush()
    return items


def parse_trailing_ans_doc_2b(blocks: list[dict]) -> list[dict]:
    """Parse docs with trailing `Answers` section (PrepWS, Further Practice Boosting).
    Also handles:
      - Skipping `Reflection` teacher/student feedback footer before `END` / `Answers`.
      - Reading table-based answer entries whose first cell holds the question number (e.g. Ch12 freq tables).
    """
    pre = p1b._preprocess_blocks_for_parse(blocks)
    q_blocks = []
    ans_blocks = []
    sol_blocks = []
    mode = "q"
    in_reflection = False

    for blk in pre:
        if blk.get("type") == "p":
            txt = blk.get("text", "").strip()
            if re.match(r"^Answers?\s*:?$", txt, re.I) and len(q_blocks) >= 2:
                mode = "ans"
                in_reflection = False
                continue
            if re.match(r"^Solutions?\s*:?$", txt, re.I) and len(q_blocks) >= 2:
                mode = "sol"
                in_reflection = False
                continue
            if mode == "q":
                if re.match(r"^Reflection\s*$", txt, re.I):
                    in_reflection = True
                    continue
                if in_reflection:
                    if re.match(r"^END\s*$", txt, re.I):
                        in_reflection = False
                    continue
                if re.match(r"^END\s*$", txt, re.I):
                    continue
        if in_reflection:
            continue
        if mode == "q":
            q_blocks.append(blk)
        elif mode == "ans":
            ans_blocks.append(blk)
        else:
            sol_blocks.append(blk)

    parsed, _, _ = base.parse_generic_blocks(q_blocks)

    def _build_map(blks):
        amap = {}
        cur_qn = None
        for blk in blks:
            if blk.get("type") == "tbl":
                rows = blk.get("rows") or []
                if not rows:
                    continue
                first_cell = (rows[0][0] or "").strip() if rows[0] else ""
                m_t = re.match(r"^(\d{1,3})\.\s*(.*)$", first_cell)
                if m_t:
                    cur_qn = int(m_t.group(1))
                    row0_rest = [m_t.group(2).strip()] + [c.replace("\n", " ").strip() for c in rows[0][1:]]
                    txt_rows = [" | ".join(x for x in row0_rest if x)]
                    for r in rows[1:]:
                        txt_rows.append(" | ".join(c.replace("\n", " ").strip() for c in r if c.strip()))
                    tbl_s = "\n".join(x for x in txt_rows if x)
                    amap[cur_qn] = (amap.get(cur_qn, "") + "\n" + tbl_s).strip()
                elif cur_qn is not None:
                    tbl_s = "\n".join(" | ".join(c.replace("\n", " ").strip() for c in r) for r in rows)
                    amap[cur_qn] = (amap.get(cur_qn, "") + "\n" + tbl_s).strip()
                continue
            txt = (blk.get("text") or "").strip()
            if not txt:
                continue
            # Support multi-question single lines like `1. foo\t2. bar`.
            # Match on first line only (embedded "\n" would break trailing $).
            _lines = txt.split("\n")
            m_q = re.match(r"^(\d{1,3})\.\s+(.*)$", _lines[0])
            if m_q:
                parts = re.split(r"(?:\t+|\s{2,})(?=\d{1,3}\.\s+)", _lines[0])
                for pt in parts:
                    mp = re.match(r"^(\d{1,3})\.\s+(.*)$", pt.strip())
                    if mp:
                        cur_qn = int(mp.group(1))
                        amap[cur_qn] = (amap.get(cur_qn, "") + "\n" + mp.group(2).strip()).strip()
                    elif cur_qn is not None:
                        amap[cur_qn] = (amap.get(cur_qn, "") + "\n" + pt.strip()).strip()
                if len(_lines) > 1 and cur_qn is not None:
                    amap[cur_qn] = (amap.get(cur_qn, "") + "\n" + "\n".join(_lines[1:]).strip()).strip()
            elif cur_qn is not None:
                amap[cur_qn] = (amap.get(cur_qn, "") + "\n" + txt).strip()
        return amap

    ans_map = _build_map(ans_blocks)
    sol_map = _build_map(sol_blocks)

    out = []
    for q in parsed:
        qn = q["orig_qnum"]
        out.append({
            "orig_qnum": qn,
            "stem_lines": q.get("stem_lines") or [],
            "opts": q.get("opts") or {},
            "ans_lines": [ans_map[qn]] if qn in ans_map and ans_map[qn] else [],
            "sol_lines": [sol_map[qn]] if qn in sol_map and sol_map[qn] else [],
            "has_drawing": any("[[DRAWING" in ln for ln in (q.get("stem_lines") or [])),
        })
    return out


def locate_page_monotonic(page_idx, entry_key: str, orig_qn: int, probe_text: str, min_page: int = 0, max_span: int = 0, fallback=None):
    """Locate question/answer/solution page inside `entry_key` enforcing monotonic progress
    so inline Answer/Solution in the same doc (e.g. QB) NEVER jumps backwards to page 1 cover!"""
    if not page_idx or not entry_key:
        return fallback
    e = page_idx["by_key"].get(entry_key)
    if not e:
        return fallback
    p_lo = max(int(e["start_page"]), min_page or int(e["start_page"]))
    p_hi = int(e["end_page"])
    if max_span and p_lo + max_span < p_hi:
        p_hi_search = p_lo + max_span
    else:
        p_hi_search = p_hi
    if p_lo > p_hi:
        p_lo = int(e["start_page"])
        p_hi_search = p_hi

    pages_txt = page_idx.get("pages_text") or {}
    q_pat = re.compile(rf"(?:^|\n)\s*{orig_qn}\.(?:\s|$)")
    # Build distinctive words from probe_text
    plain = re.sub(r"\$[^$]*\$", " ", probe_text or "")
    words = [w.lower() for w in re.findall(r"[A-Za-z0-9]{3,}", plain) if w.lower() not in ("the", "and", "find", "figure", "that", "for", "with", "are", "from", "each", "following")]
    probe_words = words[:6]

    best = None  # (score, -pno, pno)
    for pno in range(p_lo, p_hi_search + 1):
        pt = pages_txt.get(pno, "")
        if not pt:
            continue
        sc = 0
        if q_pat.search(pt):
            sc += 50
        pt_low = pt.lower()
        hits = sum(1 for w in probe_words if w in pt_low)
        sc += hits * 15
        if sc > 0:
            cand = (sc, -pno, pno)
            if best is None or cand > best:
                best = cand
    if best and best[0] >= 30:
        return best[2]
    # Fallback to base.locate_page ONLY if result is >= min_page
    res = base.locate_page(page_idx, entry_key, orig_qn, probe_text, fallback=None)
    if res and res >= p_lo:
        return res
    return fallback if fallback is not None else p_lo


def fig_dict_to_builder_spec(fdict: dict):
    """Pass path string to ChapterBuilder and patch width/url afterwards."""
    return fdict["local_path"]


def patch_pt_image_widths(nodes, path_to_meta: dict, mod_page_base_parent: str):
    """Replace local paths in Portable Text image nodes with `/workspaces/...` URLs and logical CSS widths."""
    if not isinstance(nodes, list):
        return
    for n in nodes:
        if isinstance(n, dict):
            if n.get("_type") == "image":
                src = n.get("src") or ""
                lf = n.get("_local_file") or src
                meta = path_to_meta.get(os.path.normcase(os.path.abspath(lf))) if lf else None
                if not meta and src in path_to_meta:
                    meta = path_to_meta[src]
                if meta:
                    n["src"] = meta["url"]
                    n["url"] = meta["url"]
                    if meta.get("width"):
                        n["width"] = meta["width"]
                        st = n.setdefault("styles", {})
                        st["width"] = f"{meta['width']}px"
                    n["_local_file"] = meta["local_path"]
            for v in n.values():
                if isinstance(v, (list, dict)):
                    patch_pt_image_widths(v if isinstance(v, list) else [v], path_to_meta, mod_page_base_parent)


def main():
    with open(MANIFEST_PATH, encoding="utf-8") as f:
        cfg = json.load(f)

    sources = cfg["sources"]
    mod_order = cfg["meta"]["module_order"]
    mod_titles = cfg["meta"]["module_titles"]
    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Index solutions and shared answers per module
    sol_by_pair = {}
    ans_by_mod = collections.defaultdict(list)
    for s in sources:
        if s["role"] == "solution":
            sol_by_pair[norm_pair_key(s["module"], s["label"])] = s
        elif s["role"] == "answer":
            ans_by_mod[s["module"]].append(s)

    all_items = []
    chapter_tree = []
    chapter_datasets = []
    parse_errors = []
    stats = collections.Counter()
    first_page_base = None

    # --- Essential Skills: _Sol doc is the authoritative source (repeated stems +
    # Answer:/Solution: per exercise, split by KS3 worksheet headers). The numbered
    # question doc only provides page linkage + a count cross-check (its
    # "Typical Question" example must never become an item). The _Ans doc provides
    # answer-page linkage only; answers themselves come from the _Sol doc.
    es_sol_by_topic = {}
    es_ans_by_topic = {}
    es_items_by_qkey = {}
    for s in sources:
        if s["module"] != "essential_skills":
            continue
        if s["role"] == "solution":
            es_sol_by_topic[es_topic_of(s["sub_dir"])] = s
        elif s["role"] == "answer":
            es_ans_by_topic[es_topic_of(s["sub_dir"])] = s
    for qs in (s for s in sources if s["module"] == "essential_skills" and s["role"] == "question"):
        topic = es_topic_of(qs["sub_dir"])
        wnum = es_worksheet_num(qs["label"])
        sol_s_es = es_sol_by_topic.get(topic)
        if not sol_s_es or not wnum:
            parse_errors.append({"source": qs["key"], "error": f"ES: no Sol doc / worksheet num for topic={topic}"})
            continue
        sol_draft = os.path.join(DRAFT_DIR, f"{sol_s_es['key']}.json")
        q_draft = os.path.join(DRAFT_DIR, f"{qs['key']}.json")
        if not (os.path.exists(sol_draft) and os.path.exists(q_draft)):
            parse_errors.append({"source": qs["key"], "error": "ES: missing Sol/question draft"})
            continue
        sol_groups = split_es_sol_blocks(json.load(open(sol_draft, encoding="utf-8"))["blocks"])
        grp = sol_groups.get(wnum)
        if not grp:
            parse_errors.append({"source": qs["key"], "error": f"ES: worksheet {wnum} section missing in Sol doc"})
            continue
        parsed_es = parse_marked_blocks_2b(grp)
        es_items_by_qkey[qs["key"]] = parsed_es
        # Cross-check: count numbered exercises in the question doc after "Instant Practice"
        q_blocks = json.load(open(q_draft, encoding="utf-8"))["blocks"]
        after_ip = False
        q_count = 0
        for blk in q_blocks:
            if blk.get("type") != "p":
                continue
            txt = (blk.get("text") or "").strip()
            if "Instant Practice" in txt:
                after_ip = True
                continue
            if after_ip:
                probe = re.sub(r"^(?:\[\[(?:IMG|DRAWING)[^\]]*\]\]\s*)+", "", txt.split("\n")[0])
                if base.Q_START_RE.match(probe):
                    q_count += 1
        if q_count != len(parsed_es):
            parse_errors.append({
                "source": qs["key"],
                "error": f"ES_COUNT_MISMATCH question_doc_exercises={q_count} sol_doc_items={len(parsed_es)}",
            })
            stats["es_count_mismatch"] += 1

    for mod_idx, mod_key in enumerate(mod_order, 1):
        mod_full_title = mod_titles[mod_key]
        mod_ws = os.path.join(WS_DIR, mod_key)
        mod_fig_dir = os.path.join(mod_ws, "figures")
        os.makedirs(mod_fig_dir, exist_ok=True)
        mod_page_base = f"/workspaces/{BOOK_ID}/{mod_key}/pages_3x"
        if first_page_base is None:
            first_page_base = mod_page_base

        page_idx = base.build_mod_page_index(mod_key)
        mod_total_pages = int(page_idx["total_pages"]) if page_idx else 0
        has_pdf = bool(page_idx and mod_total_pages > 0)

        cb = ChapterBuilder(
            ch_num=mod_idx,
            ch_title=mod_full_title,
            ws_sub=mod_key,
            book_prefix=BOOK_ID,
            book_name=BOOK_NAME,
            source_pdf=os.path.join(mod_ws, "merged_source.pdf"),
        )
        cb.page_base = mod_page_base
        cb.fig_url_prefix = f"/workspaces/{BOOK_ID}/{mod_key}/figures"

        q_sources = [s for s in sources if s["module"] == mod_key and s["role"] == "question"]
        sec_order = []
        sec_counts = {}
        path_to_meta = {}

        for s_idx, qs in enumerate(q_sources, 1):
            leaf_title = qs["leaf_title"]
            sec_key = f"{mod_key}_{s_idx:02d}"
            node_name = f"{mod_idx:02d}.{s_idx:02d} {leaf_title}"
            sol_s = sol_by_pair.get(norm_pair_key(mod_key, qs["label"]))
            ans_s = ans_by_mod[mod_key][0] if ans_by_mod.get(mod_key) else None
            if mod_key == "essential_skills":
                _topic = es_topic_of(qs["sub_dir"])
                sol_s = es_sol_by_topic.get(_topic) or sol_s
                ans_s = es_ans_by_topic.get(_topic) or ans_s

            canonical_s = sol_s or qs
            draft_path = os.path.join(DRAFT_DIR, f"{canonical_s['key']}.json")
            if not os.path.exists(draft_path):
                parse_errors.append({"source": qs["key"], "error": f"Missing draft: {draft_path}"})
                continue
            with open(draft_path, encoding="utf-8") as df:
                doc_data = json.load(df)
            doc_extents = doc_data.get("media_extents") or {}
            # Merge extents from question doc if solution doc differs
            if sol_s and sol_s["key"] != qs["key"]:
                q_draft_path = os.path.join(DRAFT_DIR, f"{qs['key']}.json")
                if os.path.exists(q_draft_path):
                    with open(q_draft_path, encoding="utf-8") as qdf:
                        q_ext = json.load(qdf).get("media_extents") or {}
                    for k, v in q_ext.items():
                        doc_extents.setdefault(k, v)

            try:
                if mod_key == "essential_skills":
                    parsed_qs = es_items_by_qkey.get(qs["key"]) or []
                elif sol_s or mod_key == "qb":
                    parsed_qs = parse_marked_blocks_2b(doc_data["blocks"])
                else:
                    parsed_qs = parse_trailing_ans_doc_2b(doc_data["blocks"])
            except Exception as exc:
                parse_errors.append({"source": qs["key"], "error": str(exc)})
                continue

            if not parsed_qs:
                parse_errors.append({"source": qs["key"], "error": "Zero questions extracted"})
                continue

            q_seq = 0
            cur_q_min_page = 0
            cur_a_min_page = 0
            cur_s_min_page = 0
            for q in parsed_qs:
                orig_qn = q["orig_qnum"]
                raw_stem = "\n".join(q["stem_lines"])
                stem_txt, stem_imgs, stem_drw = clean_text_2b(raw_stem)
                if not stem_txt and not stem_imgs:
                    continue

                raw_ans = strip_mark_tokens("\n".join(q["ans_lines"]), is_analysis=False)
                raw_sol = strip_mark_tokens("\n".join(q["sol_lines"]), is_analysis=True)
                ans_txt, ans_imgs, ans_drw = clean_text_2b(raw_ans, strip_underline=True)
                sol_txt, sol_imgs, sol_drw = clean_text_2b(raw_sol, strip_underline=True)
                ans_txt = realign_ans_parts(stem_txt, ans_txt)

                figs = []
                for im in dict.fromkeys(stem_imgs):
                    fd = copy_fig_to_mod_2b(im, mod_fig_dir, extent_px=doc_extents.get(im))
                    if fd:
                        figs.append({"file": fd["file"], "width": fd["width"]})
                        path_to_meta[fd["file"]] = fd
                        stats["stem_figs"] += 1

                sol_figs = []
                for im in dict.fromkeys(sol_imgs + ans_imgs):
                    fd = copy_fig_to_mod_2b(im, mod_fig_dir, extent_px=doc_extents.get(im))
                    if fd:
                        sol_figs.append({"file": fd["file"], "width": fd["width"]})
                        path_to_meta[fd["file"]] = fd
                        stats["sol_figs"] += 1

                # Images inside Answer: blocks (e.g. graphical number-line answers with
                # no text) must be attached to the answer itself, not only to analysis.
                ans_figs = []
                for im in dict.fromkeys(ans_imgs):
                    fd = copy_fig_to_mod_2b(im, mod_fig_dir, extent_px=doc_extents.get(im))
                    if fd:
                        ans_figs.append({"file": fd["file"], "width": fd["width"]})
                        path_to_meta[fd["file"]] = fd

                # Multiple-choice detection
                opts = q.get("opts") or {}
                has_4_opts = all(k in opts for k in ("A", "B", "C", "D"))
                qtype = "short_answer"
                opt_list = None
                opt_figs = None
                correct = None
                flags = []

                if has_4_opts:
                    is_multi = ("more than 1 answer" in stem_txt.lower()) or ("more than one answer" in stem_txt.lower())
                    ans_letters = re.findall(r"\b([A-D])\b", ans_txt.upper()) if re.fullmatch(r"[\sA-D,.;/()andor]+", ans_txt.strip(), re.I) else []
                    if not ans_letters and sol_txt:
                        m_ans = re.search(r"(?:the\s+)?answer\s+is\s+([A-D])\b", sol_txt, re.I)
                        if m_ans:
                            ans_letters = [m_ans.group(1).upper()]
                    if ans_letters:
                        qtype = "multiple_choice" if (is_multi or len(set(ans_letters)) > 1) else "single_choice"
                        opt_list = []
                        opt_figs = []
                        for k in ("A", "B", "C", "D"):
                            ot, oimgs, odrw = clean_text_2b(opts[k])
                            of = None
                            if oimgs:
                                fd = copy_fig_to_mod_2b(oimgs[0], mod_fig_dir, extent_px=doc_extents.get(oimgs[0]))
                                if fd:
                                    of = {"file": fd["file"], "width": fd["width"]}
                                    path_to_meta[fd["file"]] = fd
                                    stats["opt_figs"] += 1
                            if odrw and not of:
                                flags.append("VECTOR_DRAWING_CHECK")
                            opt_list.append(ot if (ot or of) else f"Option {k}")
                            opt_figs.append(of)
                        correct = sorted(set(ord(ch) - ord("A") + 1 for ch in ans_letters))
                        if qtype == "single_choice":
                            correct = correct[0]
                    else:
                        flags.append("CHOICE_ALIGNMENT_CHECK")
                        # Keep options visible in stem rather than dropping them
                        opt_dump = []
                        for k in ("A", "B", "C", "D"):
                            ot, oimgs, _ = clean_text_2b(opts[k])
                            opt_dump.append(f"{k}. {ot}")
                        stem_txt = (stem_txt + "\n" + "\n".join(opt_dump)).strip()
                elif opts:
                    flags.append("CHOICE_ALIGNMENT_CHECK")
                    opt_dump = []
                    for k in sorted(opts.keys()):
                        ot, _, _ = clean_text_2b(opts[k])
                        opt_dump.append(f"{k}. {ot}")
                    stem_txt = (stem_txt + "\n" + "\n".join(opt_dump)).strip()

                if qtype == "short_answer" and not ans_txt and not ans_figs:
                    flags.append("NO_SOURCE_ANSWER")
                    stats["empty_ans"] += 1
                if (stem_drw or q.get("has_drawing")) and not figs:
                    flags.append("VECTOR_DRAWING_CHECK")
                    stats["vector_check"] += 1
                if re.search(r"\[\[(?:CHECK|EQ_CHECK)", stem_txt + ans_txt + sol_txt):
                    flags.append("FORMULA_CHECK")
                    stats["formula_check"] += 1

                # Locate 3-way pages strictly monotonically so inline Answer/Solution NEVER jumps back to cover p.1!
                q_key = qs["key"]
                a_key = ans_s["key"] if ans_s else (sol_s["key"] if sol_s else q_key)
                sol_key = sol_s["key"] if sol_s else (q_key if sol_txt else None)
                if has_pdf:
                    q_e_tmp = page_idx["by_key"].get(q_key)
                    q_start = int(q_e_tmp["start_page"]) if q_e_tmp else 1
                    q_page = locate_page_monotonic(
                        page_idx, q_key, orig_qn, stem_txt,
                        min_page=cur_q_min_page or q_start, fallback=cur_q_min_page or q_start,
                    )
                    if q_page and q_page >= cur_q_min_page:
                        cur_q_min_page = q_page

                    if a_key == q_key:
                        a_page = locate_page_monotonic(
                            page_idx, a_key, orig_qn, (ans_txt or stem_txt),
                            min_page=q_page, max_span=2, fallback=q_page,
                        )
                    else:
                        a_e_tmp = page_idx["by_key"].get(a_key) if a_key else None
                        a_start = int(a_e_tmp["start_page"]) if a_e_tmp else 1
                        a_page = locate_page_monotonic(
                            page_idx, a_key, orig_qn, (ans_txt or stem_txt),
                            min_page=cur_a_min_page or a_start, fallback=cur_a_min_page or a_start,
                        )
                        if a_page and a_page >= cur_a_min_page:
                            cur_a_min_page = a_page

                    if sol_key == q_key:
                        sol_page = locate_page_monotonic(
                            page_idx, sol_key, orig_qn, (sol_txt or ans_txt or stem_txt),
                            min_page=a_page or q_page, max_span=2, fallback=a_page or q_page,
                        )
                    elif sol_key:
                        s_e_tmp = page_idx["by_key"].get(sol_key)
                        s_start = int(s_e_tmp["start_page"]) if s_e_tmp else 1
                        sol_page = locate_page_monotonic(
                            page_idx, sol_key, orig_qn, (sol_txt or ans_txt or stem_txt),
                            min_page=cur_s_min_page or s_start, fallback=cur_s_min_page or s_start,
                        )
                        if sol_page and sol_page >= cur_s_min_page:
                            cur_s_min_page = sol_page
                    else:
                        sol_page = None

                    if a_key == sol_key and sol_page:
                        a_page = sol_page
                else:
                    q_page, a_page, sol_page = 1, None, None

                q_seq += 1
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
                    answer_figure=ans_figs if ans_figs else None,
                )
                it = cb.items[-1]
                it["exercise"]["title"] = f"{mod_full_title} · {leaf_title} #{q_seq:02d}"
                for sq in it["exercise"].get("item_list", []):
                    sq["relationTags"] = [
                        {
                            "subject": {"id": 9, "name": "必修数学"},
                            "chapter": [
                                {"name": BOOK_NAME},
                                {"name": mod_full_title},
                                {"name": leaf_title},
                            ],
                            "subject_tag": [
                                {"node_id": 0, "node_name": f"{q_seq:02d}"}
                            ],
                        }
                    ]
                    stats["subqs"] += 1

                m = it["_meta"]
                # Strip noisy non-error auto-flags injected by ChapterBuilder (`HAS_FIGURE`, `SPECIAL_SYMBOL_CHECK`, duplicate `MISSING_ANSWER`)
                m["flags"] = [fl for fl in (m.get("flags") or []) if fl not in ("HAS_FIGURE", "SPECIAL_SYMBOL_CHECK", "MISSING_ANSWER")]
                m["chapter_name"] = mod_full_title
                m["section_name"] = leaf_title
                m["chapter_path"] = f"{BOOK_NAME} > {mod_full_title} > {leaf_title}"
                m["page_base"] = mod_page_base
                m["source_key"] = qs["key"]
                if sol_s:
                    m["solution_key"] = sol_s["key"]
                if has_pdf:
                    m["total_pages"] = mod_total_pages
                    m["analysis_page"] = sol_page
                    q_e = page_idx["by_key"].get(q_key)
                    a_e = page_idx["by_key"].get(a_key) if a_key else None
                    s_e = page_idx["by_key"].get(sol_key) if sol_key else None
                    if q_e:
                        m["question_doc"] = {
                            "label": os.path.basename(q_e.get("source_docx") or q_e["label"]),
                            "start_page": int(q_e["start_page"]),
                            "end_page": int(q_e["end_page"]),
                        }
                    if a_e:
                        m["answer_doc"] = {
                            "label": os.path.basename(a_e.get("source_docx") or a_e["label"]),
                            "start_page": int(a_e["start_page"]),
                            "end_page": int(a_e["end_page"]),
                        }
                        m["chapter_answer_pages"] = list(range(int(a_e["start_page"]), int(a_e["end_page"]) + 1))
                    if s_e:
                        m["analysis_doc"] = {
                            "label": os.path.basename(s_e.get("source_docx") or s_e["label"]),
                            "start_page": int(s_e["start_page"]),
                            "end_page": int(s_e["end_page"]),
                        }
                stats["items"] += 1
                stats[f"qtype_{qtype}"] += 1

            if q_seq > 0:
                sec_counts[leaf_title] = q_seq
                sec_order.append(leaf_title)

        if not cb.items:
            continue

        cb.save(label=f"{BOOK_NAME} · {mod_full_title}", update_manifest=False)
        for it in cb.items:
            all_items.append(it)

        chapter_tree.append({
            "name": mod_full_title,
            "full_name": mod_full_title,
            "count": len(cb.items),
            "answer_pages": [],
            "children": [{"name": sn, "count": sec_counts[sn]} for sn in sec_order],
        })
        chapter_datasets.append({
            "id": f"{BOOK_ID}_{mod_key}",
            "label": f"{BOOK_NAME} · {mod_full_title} ({len(cb.items)}题)",
            "shortLabel": mod_full_title,
            "count": len(cb.items),
            "itemsUrl": f"/workspaces/{BOOK_ID}/{mod_key}/items.json",
            "pagesBaseUrl": mod_page_base,
            "totalPages": mod_total_pages,
            "storageKey": f"weixue_review_{BOOK_ID}_{mod_key}_v1",
        })
        print(f"  [MOD] {mod_full_title:36s}: {len(cb.items):4d} items | {len(sec_order):2d} leaves | pdf_pages={mod_total_pages:4d}", flush=True)

    # Check duplicate (chapter_name, section_name, qnum) keys & bad chapter labels
    keys = [(it["_meta"]["chapter_name"], it["_meta"]["section_name"], int(it["_meta"]["qnum"])) for it in all_items]
    dups = len(keys) - len(set(keys))
    bad_codes = [
        f"{ch['name']} > {sec['name']}"
        for ch in chapter_tree
        for sec in ch["children"]
        if re.search(r"\b3A\b|_S_E|_E\b|SolQAS", sec["name"])
    ]
    missing_imgs = 0
    for it in all_items:
        mod_dir_for_it = (it["_meta"].get("page_base") or "").split("/")[-2] if "/pages_3x" in (it["_meta"].get("page_base") or "") else ""
        stack = [it["exercise"]]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                if cur.get("_type") == "image":
                    lf = cur.get("_local_file")
                    src = cur.get("src") or ""
                    disk_path = None
                    if src.startswith("/workspaces/"):
                        disk_path = os.path.join(ROOT, src.lstrip("/").replace("/", os.sep))
                    elif lf and mod_dir_for_it:
                        disk_path = os.path.join(WS_DIR, mod_dir_for_it, "figures", lf)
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
        "vector_drawing_checks": stats["vector_check"],
        "formula_checks": stats["formula_check"],
        "note": "Requires full PDF export completion, figure visual QA, user catalog confirmation, and review-app sign-off before setting ready_for_sync=True.",
    }

    full_path = os.path.join(WS_DIR, "full_book_items.json")
    full_payload = {
        "build_id": build_id,
        "pipeline": "docx",
        "book_id": BOOK_ID,
        "book_name": BOOK_NAME,
        "chapter_version": BOOK_NAME,
        "subject": {"id": 9, "name": "必修数学"},
        "subject_id": 9,
        "subject_name": "必修数学",
        "source_pdf": os.path.join(ROOT, cfg["base_dir"]),
        "source_manifest": f"books/{BOOK_ID}/sources.json",
        "pages_base_url": first_page_base,
        "total_pages": sum(ds["totalPages"] for ds in chapter_datasets),
        "chapter_tree": chapter_tree,
        "quality_gate": quality_gate,
        "items": all_items,
    }
    with open(full_path, "w", encoding="utf-8") as f:
        json.dump(full_payload, f, ensure_ascii=False, indent=2)

    mcp_path = os.path.join(WS_DIR, "full_book_mcp_import.json")
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump({
            "schema_target": "weixue-question-bank-线上 / question_import_submit",
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": BOOK_NAME,
            "chapter_tree": chapter_tree,
            "summary": {
                "total_items": len(all_items),
                "total_sub_questions": stats["subqs"],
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

    # Register in workspaces/manifest.json for review-app Home Page card
    total_pages_all = sum(ds["totalPages"] for ds in chapter_datasets)
    default_ds = {
        "id": f"{BOOK_ID}_full",
        "label": f"{BOOK_NAME} · 全册 ({len(all_items)}题)",
        "shortLabel": "全册",
        "count": len(all_items),
        "itemsUrl": f"/workspaces/{BOOK_ID}/full_book_items.json",
        "pagesBaseUrl": first_page_base,
        "totalPages": total_pages_all,
        "storageKey": f"weixue_review_{BOOK_ID}_full_v1",
    }
    register_book_manifest(
        book_id=BOOK_ID,
        title=BOOK_NAME,
        source_pdf_rel=cfg["base_dir"],
        subject_name="必修数学",
        default_dataset=default_ds,
        chapter_datasets=chapter_datasets,
        total_pages=total_pages_all,
        question_count=len(all_items),
        subquestion_count=stats["subqs"],
        figure_count=stats["stem_figs"] + stats["opt_figs"] + stats["sol_figs"],
        chapter_count=len(chapter_tree),
        build_id=build_id,
        series=cfg["series"],
        category=cfg["category"],
    )

    print("\n=== 3A_TR BUILD SUMMARY ===")
    print(f"Items: {len(all_items)} | Subqs: {stats['subqs']} | Leaves: {sum(len(c['children']) for c in chapter_tree)}")
    print(f"QTypes: single={stats['qtype_single_choice']}, multi={stats['qtype_multiple_choice']}, short={stats['qtype_short_answer']}")
    print(f"Figures: stem={stats['stem_figs']}, opt={stats['opt_figs']}, sol={stats['sol_figs']} | missing={missing_imgs}")
    print(f"Checks: dups={dups} | bad_codes={len(bad_codes)} | parse_errors={len(parse_errors)} | empty_ans={stats['empty_ans']} | vector_check={stats['vector_check']} | formula_check={stats['formula_check']}")
    print(f"All PDFs exported: {all_pdfs_ready}")
    if parse_errors:
        print("Parse errors:")
        for e in parse_errors[:20]:
            print(" ", e)
    if bad_codes:
        print("Bad chapter codes:", bad_codes)


if __name__ == "__main__":
    main()
