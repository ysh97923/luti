# -*- coding: utf-8 -*-
"""
Structured DOCX-Draft Parser for `4B_TR` （培生 高中數學與生活【教师资源 英文版】 4B, Ch06-10).

Modules: caq, final_exam, qb, adv_mcq, ct_mcq, efp, arev, bews, lesson_ws, remedial.
Reuses battle-tested helpers from parse_1a_tr / parse_1b_tr / parse_3b_tr
(clean_text, preprocessing, page linkage, figure widths) with 4B-specific parsers:
  - QB: code-keyed items `(4B06A001)` segmented by Level/§ headers, grouped by section
  - CAQ/FIN Marking, ADV/CT Solutions, AREV Sol: numbered solution maps ->
    answer derived from last underline{} per (sub)part, letter for MCQ
  - EFP FullSol: table-row solution entries
  - AREV/BEWS/Lesson Ans: expected-token packed answer maps (decimal-safe)
  - LessonWS: Let's Check / Example / Let's Try items from Q doc + TE tables + Ans doc
  - Remedial: SE stems x TE worked solutions paired per subpart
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
from weixue_builder import ChapterBuilder, register_book_manifest

BOOK_ID = "4B_TR"
BOOK_NAME = "培生 高中數學與生活【教师资源 英文版】 4B"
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
    6: "Exponential Functions",
    7: "Logarithmic Functions",
    8: "More about Equations",
    9: "Variations",
    10: "More about Trigonometry",
}
SEC_SHORT = {
    "6.1": "Laws of Rational Indices", "6.2": "Exponential Equations",
    "6.3": "Exponential Functions and their Graphs",
    "7.1A&B": "Definitions & Properties of Common Logs", "7.1C": "Logarithmic Equations",
    "7.2": "Applications of Common Logarithms", "7.3": "Logarithms to an Arbitrary Base",
    "7.4": "Graphs of Logarithmic Functions",
    "8.1": "Simultaneous Equations: Algebraic Method", "8.2": "Simultaneous Equations: Graphical Method",
    "8.3": "Equations Reducible to Quadratic Equations", "8.4": "Problems Leading to Quadratic Equations",
    "9.2": "Direct Variation", "9.3": "Inverse Variation", "9.4": "Joint Variation", "9.5": "Partial Variation",
    "10.1&10.2": "Angles of Rotation & Any-Angle Ratios", "10.3": "Graphs of Trigonometric Functions",
    "10.4": "Graphical Solutions of Trig. Equations", "10.5": "Trigonometric Identities",
    "10.6": "Solving Trigonometric Equations",
}
QB_SECTIONS = {
    6: [("6.1", "Laws of Rational Indices"), ("6.2", "Exponential Equations"), ("6.3", "Exponential Functions and their Graphs")],
    7: [("7.1", "Common Logarithms"), ("7.2", "Applications of Common Logarithms"),
        ("7.3", "Logarithms to an Arbitrary Base and their Applications"), ("7.4", "Graphs of Logarithmic Functions and their Features")],
    8: [("8.1", "Solving Simultaneous Equations by the Algebraic Method"), ("8.2", "Solving Simultaneous Equations by the Graphical Method"),
        ("8.3", "Equations Reducible to Quadratic Equations"), ("8.4", "Practical Problems Leading to Quadratic Equations")],
    9: [("9.2", "Direct Variation"), ("9.3", "Inverse Variation"), ("9.4", "Joint Variation"), ("9.5", "Partial Variation")],
    10: [("10.2", "Trigonometric Ratios of Any Angle"), ("10.3", "Graphs of Trigonometric Functions"),
         ("10.4", "Graphical Solutions of Trigonometric Equations"), ("10.5", "Trigonometric Identities"),
         ("10.6", "Solving Trigonometric Equations by Algebraic Methods")],
}


# ---------------------------------------------------------------- clean text
def _normalize_4b_raw(s: str) -> str:
    if not s:
        return ""
    # Drop extractor garbage tokens (flagged earlier from raw text in main loop)
    s = re.sub(r"\[\[DRAWING.*?\]\]", "", s, flags=re.S)
    s = re.sub(r"\[\[EQ_CHECK:[^\]]*\]\]", "", s)
    s = s.replace("[[CHECK]]", "")
    s = re.sub(r"__EMB_\d+__", "", s)
    s = re.sub(r"__FENCE:\s*", "", s)
    s = s.replace("Ȃ", "").replace("ȃ", "")
    # Leading `\\` left inside math after FENCE removal: `$\frac..` restore
    s = re.sub(r"\$(\s*\\\\\s*)+", "$", s)
    # Symbol-font glyphs seen in 培生 docs
    s = s.replace("\uf07e", "∼").replace("\uf0ae", "→").replace("\uf0e8", "⇒").replace("\uf0b0", "°")
    s = s.replace("\uf0d0", "∠").replace("\uf044", "△").replace("\uf05c", "∴").replace("\uf05e", "⊥")
    s = s.replace("\uf02d", "-").replace("\uf03d", "=").replace("\uf0b4", "×").replace("\uf0b8", "÷")
    s = s.replace("\uf0bb", "≈").replace("\uf040", "≅").replace("\uf02f", "/").replace("\uf027", "'")
    s = s.replace("\uf0a2", "'").replace("\u2032", "'").replace("\u2033", "''")
    s = s.replace("ü", "✓").replace("û", "✗")
    # Arc / cases leftovers (same fixes as 3B)
    s = re.sub(r"\$\s*([A-Za-z0-9'’ ]{1,8}?)\s*⌢\s*\$\s*\[\[CHECK\]\]",
               lambda m: rf"$\overset{{\frown}}{{{m.group(1).strip()}}}$", s)
    s = re.sub(r"([A-Za-z0-9)\]])[-–−]\$\^\{([^{}]+)\}\$", r"\1$^{-\2}$", s)
    s = re.sub(r"(?<=[A-Za-z0-9)\]])\s*[-–−]\s*\$\^\{([^{}]+)\}\$", r"$^{-\1}$", s)
    return s


def clean_text_4b(s: str) -> tuple[str, list[str], bool]:
    s = _normalize_4b_raw(s)
    # Drop pure-garbage lines (single non-ASCII glyph in math, e.g. `$গ$`)
    kept = []
    for ln in s.split("\n"):
        t = ln.strip()
        if re.fullmatch(r"\$[^\x00-\x7F$]{1,3}\$", t):
            continue
        kept.append(ln)
    s = "\n".join(kept)
    # Remove stray Bengali-block glyphs (misdecoded Symbol runs) outside words
    s = re.sub(r"[\u0980-\u09FF]", "", s)
    txt, imgs, has_drw = p1b.clean_text_1b(s)
    while re.search(r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$", txt):
        txt = re.sub(r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$",
                     lambda m: f"$^{{{m.group(1)}{m.group(2).replace('–','-').replace('−','-')}{m.group(3)}}}$", txt)
    txt = txt.replace("Area of \\Delta", "\\text{Area of }\\triangle ")
    lines = []
    for ln in txt.split("\n"):
        if re.match(r"^(?:Teacher|Answers?|Solutions?)\s*\(?(?:Basic|Enhanced)\)?\s*$", ln.strip(), re.I):
            continue
        lines.append(ln)
    txt = "\n".join(lines)
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    return txt, imgs, has_drw


DECORATIVE_MD5_BLACKLIST = {
    "31829632bc1b", "101e0f9501f6", "f0a6ae218fb6", "22ff550d8f75",
    "bcfedc93049c", "b486c1b8b1e6", "ac7d6d53bf71", "76cceb29d661",
    "750dd028b06c", "4fb2244dce81", "7c3d7a383646", "1f4b7618e757",
    # 4B_TR additions (verified via repeated-fig contact sheet):
    "d9289e3ab6af",  # blue pushpin tip icon (Remedial)
    "d4a9a0079aad",  # cartoon girl avatar (LessonWS)
    "0f84a4d5a4c5",  # EYA dashed badge (AREV/EFP)
}


def copy_fig_to_mod_4b(raw_fn: str, mod_fig_dir: str, extent_px=None, overwrite=False):
    src = os.path.join(RAW_MEDIA_DIR, raw_fn)
    if not os.path.exists(src) or os.path.getsize(src) < 600:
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
    if overwrite or not os.path.exists(dst):
        shutil.copy2(src, dst)
    mod_name = os.path.basename(os.path.dirname(mod_fig_dir))
    url = f"/workspaces/{BOOK_ID}/{mod_name}/figures/{dst_fn}"
    w_css = h_css = None
    if extent_px and isinstance(extent_px, (list, tuple)) and len(extent_px) == 2:
        try:
            ew, eh = float(extent_px[0]), float(extent_px[1])
            if ew > 0 and eh > 0:
                lw, lh = ew * 1.35, eh * 1.35
                if lw > 440:
                    r = 440.0 / lw; lw, lh = lw * r, lh * r
                if lh > 250:
                    r = 250.0 / lh; lw, lh = lw * r, lh * r
                if lw < 84 and ew >= 40:
                    r = 84.0 / lw; lw, lh = lw * r, lh * r
                w_css, h_css = int(round(lw)), int(round(lh))
        except Exception:
            pass
    if w_css is None:
        w_css = 220
    return {"file": dst_fn, "url": url, "local_path": dst, "width": f"{w_css}px", "width_int": w_css, "height_int": h_css}


def strip_mark_tokens(ans: str) -> str:
    if not ans:
        return ""
    lines = []
    for ln in ans.splitlines():
        ln = re.sub(r"\s+\d+[AM](?:\s*\+\s*\d+[AM])*\s*$", "", ln).strip()
        ln = re.sub(r"\s*\(\d+\s*marks?\)\s*$", "", ln, flags=re.I).strip()
        if ln:
            lines.append(ln)
    return "\n".join(lines).strip()


# ---------------------------------------------------------------- generic helpers
def _split_newline_blocks(blocks: list[dict]) -> list[dict]:
    out = []
    for blk in blocks:
        if blk.get("type") == "p" and "\n" in (blk.get("text") or ""):
            for j, part in enumerate(blk["text"].split("\n")):
                part = re.sub(r"^(\d{1,3})\.(\[\[(?:IMG|DRAWING)[^\]]*\]\])", r"\1. \2", part)
                nb = {"type": "p", "text": part}
                if j == 0 and blk.get("_orig_has_drawing"):
                    nb["_orig_has_drawing"] = True
                out.append(nb)
        elif blk.get("type") == "p":
            nb = dict(blk)
            nb["text"] = re.sub(r"^(\d{1,3})\.(\[\[(?:IMG|DRAWING)[^\]]*\]\])", r"\1. \2", nb.get("text") or "")
            out.append(nb)
        else:
            out.append(blk)
    return out


def _preprocess(blocks: list[dict]) -> list[dict]:
    # p1b leading-media split fails when DRAWING inner text contains `]`
    # (e.g. `\sqrt[n]{a}` inside a tip box); additionally split at `]]<qnum>.`
    out = []
    for blk in p1b._preprocess_blocks_for_parse(blocks):
        if blk.get("type") == "p" and "]]" in (blk.get("text") or ""):
            parts = re.split(r"(?<=\]\])\s*(?=\d{1,3}\.\s)", blk["text"])
            if len(parts) > 1:
                for part in parts:
                    if part.strip():
                        o2 = dict(blk)
                        o2["text"] = part.strip()
                        out.append(o2)
                continue
        out.append(blk)
    # Split tab-packed two-column question lines (`1. foo\t2. bar`) p1b's regex misses
    # when only a single tab separates ($729$\t2.) as in AREV/LessonWS worksheets.
    out2 = []
    for blk in out:
        if blk.get("type") == "p" and "\t" in (blk.get("text") or ""):
            parts = re.split(r"\t+(?=\d{1,3}\.\s)", blk["text"])
            if len(parts) > 1:
                for part in parts:
                    if part.strip():
                        o2 = dict(blk)
                        o2["text"] = part.strip()
                        out2.append(o2)
                continue
        out2.append(blk)
    return _split_newline_blocks(out2)


def _is_ref_badge_line(raw: str) -> bool:
    """Line that is only source-ref drawing badges and/or a marks tag (EFP etc.)."""
    t = re.sub(r"\[\[DRAWING[^\]]*\]\]", "", raw).strip()
    return t == "" or bool(re.fullmatch(r"\(\d+\s*marks?\)", t))


def _load_draft(key: str):
    path = os.path.join(DRAFT_DIR, f"{key}.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


_SKIP_LINE_RES = [
    base.HEADER_SKIP_RE,
    base.SECTION_SKIP_RE,
    re.compile(r"^(?:time allowed|total marks|this paper|unless otherwise|answer all|instructions?\s*:?|"
               r"\(\s*(?:i{1,3}|iv|write your answers)|for questions \d|part\s+[a-z]\b|"
               r"s\d\s+final exam|mathematics\s*\(paper|name:|class:|date:|\*+$)", re.I),
]
def _is_skip_line(raw: str) -> bool:
    return any(rx.match(raw) for rx in _SKIP_LINE_RES)


Q_NUM_RE = re.compile(r"^(\d{1,3})\.\s+(.*)$")
Q_WORD_RE = re.compile(r"^Question\s+(\d{1,3})\b\s*(.*)$")
INSTR_CARRY_RE = re.compile(r"\(\s*\d{1,3}\s*[–—-]\s*\d{1,3}\s*\)\s*$")
SUBPART_LINE_RE = re.compile(r"^\(([a-d])\)\s*(.*)$")


def _is_end_line(raw: str) -> bool:
    return bool(re.match(r"^(?:~?\s*end of\s+(?:quiz|test|paper|exercise)\s*~?|--?\s*end of paper\s*--?|end)$", raw, re.I))


def parse_questions_4b(blocks: list[dict], word_start=False, stop_headers=()):
    """Numbered/Word questions with opts; shared group instructions carrying to next stem."""
    re_q = Q_WORD_RE if word_start else Q_NUM_RE
    pre = _preprocess(blocks)
    items, cur, last_q = [], None, 0
    pending_instr = []

    def flush():
        nonlocal cur
        if cur and cur["stem_lines"]:
            # Bare unlabeled options (CT Ch6 Q6: trailing lines `2`,`4`,`6`,`8`)
            if word_start and not cur["opts"] and len(cur["stem_lines"]) >= 5:
                tail = cur["stem_lines"][-4:]
                if all(len(ln) <= 60 for ln in tail):
                    cur["opts"] = dict(zip("ABCD", tail))
                    cur["stem_lines"] = cur["stem_lines"][:-4]
            items.append(cur)
        cur = None

    for blk in pre:
        if blk["type"] == "tbl":
            if cur is None:
                continue
            rows = [" | ".join(c.replace("\n", " ").strip() for c in r) for r in blk.get("rows") or []]
            tbl_txt = "\n".join(x for x in rows if x.strip(" |"))
            if "QR Zone" in tbl_txt or "Teaching Video" in tbl_txt:
                continue
            if tbl_txt:
                cur["stem_lines"].append(tbl_txt)
            continue
        raw = blk["text"].strip()
        if not raw or base.BLANK_PAGE_RE.match(raw) or base.MARKS_LINE_RE.match(raw):
            continue
        if _is_ref_badge_line(raw):
            continue
        if _is_end_line(raw):
            break
        if any(re.match(h, raw) for h in stop_headers):
            break
        m_q = re_q.match(raw)
        if m_q:
            qn = int(m_q.group(1))
            ok = (cur is None and qn == 1) or (qn == last_q + 1) or (cur is not None and qn == 1 and last_q >= 3 and not word_start)
            if ok:
                flush()
                last_q = qn
                stem0 = m_q.group(2).strip()
                stem0 = re.sub(r"^\[Cross-topic:[^\]]*\]\s*", "", stem0)
                stem0 = re.sub(r"^NF\b\s*", "", stem0)
                cur = {"orig_qnum": qn, "stem_lines": [ln for ln in (pending_instr + [stem0]) if ln.strip()],
                       "opts": {}, "ans_lines": [], "sol_lines": [], "has_drawing": bool(blk.get("_orig_has_drawing"))}
                pending_instr = []
                continue
        if _is_skip_line(raw):
            continue
        if cur is None:
            if INSTR_CARRY_RE.search(raw) or re.match(r"^(?:Find|Simplify|Solve|Complete|Draw|Using|Without)\b.*\.\s*$", raw):
                pending_instr.append(raw)
            continue
        # Between-question group instruction (AREV): carry to next question instead of appending to prev stem
        if INSTR_CARRY_RE.search(raw) and not SUBPART_LINE_RE.match(raw) and not cur["opts"]:
            pending_instr.append(raw)
            continue
        if blk.get("_orig_has_drawing"):
            cur["has_drawing"] = True
        m_opt = base.OPT_LINE_RE.match(raw)
        if m_opt:
            cur["opts"][m_opt.group(1)] = m_opt.group(2).strip()
        else:
            in_opts = p1b.parse_inline_options_1b(raw)
            if in_opts:
                for lbl, val in in_opts:
                    cur["opts"][lbl] = val
            else:
                cur["stem_lines"].append(raw)
    flush()
    return items


def parse_numbered_map_4b(blocks: list[dict], word_start=False, stop_headers=()):
    """Split numbered solution/answer docs into {qnum: [lines]}."""
    re_q = Q_WORD_RE if word_start else Q_NUM_RE
    pre = _preprocess(blocks)
    out, cur_qn = {}, None
    for blk in pre:
        if blk["type"] == "tbl":
            rows = blk.get("rows") or []
            # Entry may start inside the first table cell (`35.\t(a)...`): start new entry there
            started_in_tbl = False
            if rows and rows[0]:
                m_t = re_q.match(str(rows[0][0]).strip())
                if m_t:
                    qn_t = int(m_t.group(1))
                    if cur_qn is None or qn_t == cur_qn + 1 or (qn_t == 1 and cur_qn and cur_qn >= 3 and not word_start):
                        cur_qn = qn_t
                        started_in_tbl = True
                        rest = str(rows[0][0]).strip()[m_t.start(2):] if m_t.lastindex and m_t.group(2) is not None else ""
                        first_row_txt = " | ".join([rest] + [c.replace("\n", " ").strip() for c in rows[0][1:]])
                        out.setdefault(cur_qn, []).append(first_row_txt)
                        rows = rows[1:]
            if cur_qn is None:
                continue
            for r in rows:
                out[cur_qn].append(" | ".join(c.replace("\n", " ").strip() for c in r))
            continue
        raw = blk["text"].strip()
        if not raw:
            continue
        if _is_end_line(raw) or any(re.match(h, raw) for h in stop_headers):
            break
        if re.match(r"^Suggested solutions\b", raw, re.I) or re.match(r"^(?:Marks|Remarks)$", raw):
            continue
        m_q = re_q.match(raw)
        if m_q:
            qn = int(m_q.group(1))
            if cur_qn is None or qn == cur_qn + 1 or (qn == 1 and cur_qn and cur_qn >= 3 and not word_start):
                cur_qn = qn
                out.setdefault(qn, []).append(m_q.group(2).strip() if not word_start else m_q.group(2).strip())
                continue
        elif not word_start:
            # No-dot entry start (`9\t(a)...` in FIN2026 P1 Marking): accept only sequential
            m_nd = re.match(r"^(\d{1,3})\t+(.*)$", raw)
            if m_nd:
                qn = int(m_nd.group(1))
                if (cur_qn is not None and qn == cur_qn + 1) or (cur_qn is None and qn == 1):
                    cur_qn = qn
                    out.setdefault(qn, []).append(m_nd.group(2).strip())
                    continue
        if cur_qn is not None:
            out[cur_qn].append(raw)
    return out


def segment_blocks_by_headers(blocks: list[dict], header_res):
    """header_res: list of (key_fn(match)->key, regex). Returns {key: [blocks]} in order, plus preamble key None."""
    segs, cur_key = {}, None
    for blk in blocks:
        key = None
        if blk.get("type") == "p":
            raw = (blk.get("text") or "").strip()
            for key_fn, rx in header_res:
                m = rx.match(raw)
                if m:
                    key = key_fn(m)
                    break
        if key is not None:
            cur_key = key
            segs.setdefault(cur_key, [])
            continue
        segs.setdefault(cur_key, []).append(blk)
    return segs


def extract_underlines(text: str) -> list[str]:
    out = []
    idx = 0
    needle = "\\underline{"
    while True:
        j = text.find(needle, idx)
        if j < 0:
            break
        i = j + len(needle)
        depth, k = 1, i
        while k < len(text) and depth > 0:
            c = text[k]
            if c == "\\":
                k += 2
                continue
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        out.append(text[i:k].strip())
        idx = k + 1
    return out


def split_subpart_segments(text: str):
    """Split (a)(b).. segments at line/tab starts. Returns [(label, seg)] or []."""
    matches = list(re.finditer(r"(?:^|\n|\t)\(([a-d])\)\s*", text))
    labels = [m.group(1) for m in matches]
    if len(labels) < 2 or labels != [chr(ord("a") + i) for i in range(len(labels))]:
        return []
    segs = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        segs.append((m.group(1), text[m.end():end].strip()))
    return segs


def derive_from_solution(text: str, is_mcq: bool):
    """Return (ans_str, ana_str) from a solution entry text."""
    lines = [ln.rstrip() for ln in text.splitlines()]
    ana_lines = list(lines)
    letter = None
    # MCQ letter: first non-empty line is lone letter or `Answer: X` prefix;
    # allow scanning up to 3 lines (figure line may precede the letter).
    scanned = 0
    for i, ln in enumerate(ana_lines):
        t = ln.strip()
        if not t:
            continue
        scanned += 1
        if scanned > 3:
            break
        m_ans = re.match(r"^Answer\s*:\s*([A-D])\b\s*(.*)$", t, re.I)
        m_lone = re.fullmatch(r"([A-D])[_.\s]*", t)
        # Marking-scheme MCQ header line: lone letter + tabs + mark token, e.g. `A\t\t2A`, QB Ch9 `D_`
        m_mark = re.match(r"^([A-D])[_]?[\t ]*(?:\d+[AM](?:\s*\+\s*\d+[AM])*)?[\t ]*$", t)
        if m_ans:
            letter = m_ans.group(1).upper()
            ana_lines[i] = m_ans.group(2)
            break
        elif is_mcq and m_lone:
            letter = m_lone.group(1).upper()
            ana_lines[i] = ""
            break
        elif is_mcq and m_mark:
            letter = m_mark.group(1).upper()
            ana_lines[i] = ""
            break
    ana = "\n".join(ana_lines).strip()
    if is_mcq and letter:
        return letter, ana
    segs = split_subpart_segments(text)
    if segs:
        parts = []
        for lbl, seg in segs:
            u = extract_underlines(seg)
            if u:
                parts.append(f"({lbl}) {u[-1]}")
            else:
                seg_lines = [ln.strip() for ln in seg.splitlines() if ln.strip()]
                parts.append(f"({lbl}) {strip_mark_tokens(seg_lines[-1]) if seg_lines else ''}")
        return "\n".join(parts), ana
    u = extract_underlines(text)
    if u:
        return u[-1], ana
    if is_mcq and letter:
        return letter, ana
    # Marking schemes without underlines: final answer is on the last line (often tagged 1A)
    tail_lines = [ln.strip() for ln in ana.splitlines() if ln.strip()]
    if tail_lines and not is_mcq:
        return strip_mark_tokens(tail_lines[-1]), ana
    return "", ana


def expected_token_map(text: str, tokens: list[str], token_re_fn):
    """Sequential scan for expected entry tokens; returns {token: segment_text}."""
    out = {}
    cursor = 0
    hits = []
    for tok in tokens:
        rx = token_re_fn(tok)
        m = rx.search(text, cursor)
        if not m:
            hits.append((tok, None))
            continue
        hits.append((tok, m))
        cursor = m.end()
    for i, (tok, m) in enumerate(hits):
        if m is None:
            continue
        end = len(text)
        for _, m2 in hits[i + 1:]:
            if m2 is not None:
                end = m2.start()
                break
        out[str(tok)] = text[m.end():end].strip()
    return out


def packed_ans_map(blocks_text: str, qnums: list[int]):
    """Packed answers doc segment: entries `N.\t...` possibly several per line."""
    def tok_re(n):
        return re.compile(r"(?:^|(?<=\n)|(?<=\t))" + str(n) + r"\.\s")
    return expected_token_map(blocks_text, [str(n) for n in qnums], tok_re)


def table_cell_mcq_items(tbl_blocks):
    """AREV MCQ tables: each cell is one MCQ (`N. stem A. .. B. ..`).
    Cells appear in column-interleaved order (1,5,7,11,...) in some chapters,
    so collect by qnum and sort numerically at the end."""
    by_qn, cur = {}, None
    for blk in tbl_blocks:
        if blk.get("type") != "tbl":
            continue
        for r in blk.get("rows") or []:
            for cell in r:
                for part in str(cell).split("\n"):
                    part = part.strip()
                    if not part or _is_ref_badge_line(part):
                        continue
                    part_clean = re.sub(r"^(\[\[(?:DRAWING|IMG)[^\]]*\]\]\s*)+", "", part)
                    m_q = Q_NUM_RE.match(part_clean)
                    if m_q and int(m_q.group(1)) not in by_qn:
                        qn = int(m_q.group(1))
                        cur = {"orig_qnum": qn, "stem_lines": [m_q.group(2).strip()],
                               "opts": {}, "ans_lines": [], "sol_lines": [], "seg": "mcq"}
                        by_qn[qn] = cur
                        continue
                    if cur is None:
                        continue
                    for piece in p1b._split_multi_opt_line(part_clean):
                        m_opt = base.OPT_LINE_RE.match(piece)
                        if m_opt:
                            cur["opts"][m_opt.group(1)] = m_opt.group(2).strip()
                        else:
                            in_opts = p1b.parse_inline_options_1b(piece)
                            if in_opts:
                                for lbl, val in in_opts:
                                    cur["opts"][lbl] = val
                            else:
                                cur["stem_lines"].append(piece)
    return [by_qn[k] for k in sorted(by_qn)]


# ---------------------------------------------------------------- QB parser
QB_CODE_RE = re.compile(r"^\((4B\d\d)([A-Z])(\d{3})\)\s*(.*)$")
QB_SEC_RE = re.compile(r"^§\s*(\d+\.\d+)\s+(.*)$")


def parse_qb_blocks(blocks: list[dict], chapter: int):
    pre = _preprocess(blocks)
    raw_items = []
    cur = None
    level, sec_code, sec_title, mcq_mode = 1, None, None, False
    state = "stem"
    for blk in pre:
        if blk["type"] == "tbl":
            if cur is None:
                continue
            tbl_txt = "\n".join(" | ".join(c.replace("\n", " ").strip() for c in r) for r in blk.get("rows") or [])
            (cur["sol_lines"] if state == "sol" else cur["stem_lines"]).append(tbl_txt)
            continue
        raw = blk["text"].strip()
        if not raw:
            continue
        m_lv = re.match(r"^Level\s+(\d+)\s+Questions\s*$", raw)
        if m_lv:
            level = int(m_lv.group(1))
            continue
        if re.match(r"^Multiple Choice Questions\s*$", raw):
            mcq_mode = True
            continue
        m_sec = QB_SEC_RE.match(raw)
        if m_sec and not mcq_mode:
            sec_code = m_sec.group(1)
            sec_title = re.sub(r"\s+NF\s*$", "", m_sec.group(2)).strip()
            continue
        if re.match(r"^Chapter\s+\d+", raw):
            continue
        m_code = QB_CODE_RE.match(raw)
        if m_code:
            cur = {"code": m_code.group(0).split(")")[0] + ")", "orig_qnum": int(m_code.group(3)),
                   "level": level, "sec_code": sec_code, "sec_title": sec_title, "mcq": mcq_mode,
                   "stem_lines": [], "opts": {}, "ans_lines": [], "sol_lines": [],
                   "has_drawing": bool(blk.get("_orig_has_drawing"))}
            raw_items.append(cur)
            state = "stem"
            continue
        if cur is None:
            continue
        if re.match(r"^Solution\s*$", raw):
            state = "sol"
            continue
        if base.MARKS_LINE_RE.match(raw):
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
                    cur["stem_lines"].append(raw)
        else:
            cur["sol_lines"].append(raw)
    # Group by section (levels merged), MCQ last
    sec_order = {code: i for i, (code, _) in enumerate(QB_SECTIONS.get(chapter, []))}
    for it in raw_items:
        sol_text = "\n".join(it["sol_lines"])
        is_mcq = it["mcq"] or len(it["opts"]) >= 4
        ans_str, ana_str = derive_from_solution(sol_text, is_mcq)
        it["ans_lines"] = [ans_str] if ans_str else []
        it["sol_lines"] = [ana_str] if ana_str else []
        it["is_mcq_hint"] = is_mcq
        if it["mcq"]:
            it["seg_title"] = f"Chapter {chapter} Multiple-choice Questions"
            it["seg_rank"] = 99
        else:
            title = it["sec_title"] or dict(QB_SECTIONS.get(chapter, [])).get(it["sec_code"], "")
            it["seg_title"] = f'{it["sec_code"]} {title}'.strip()
            it["seg_rank"] = sec_order.get(it["sec_code"], 50)
    raw_items.sort(key=lambda x: x["seg_rank"])  # stable: doc order within section
    return raw_items


# ---------------------------------------------------------------- EFP tables
def parse_efp_sol_blocks(blocks: list[dict]):
    out, cur_qn = {}, None
    for blk in blocks:
        if blk.get("type") != "tbl":
            continue
        for r in blk.get("rows") or []:
            if not r:
                continue
            cell0 = r[0]
            for ln in str(cell0).split("\n"):
                ln = ln.strip()
                m_e = re.match(r"^(\d{1,3})\.\s*(.*)$", ln)
                if m_e:
                    cur_qn = int(m_e.group(1))
                    out.setdefault(cur_qn, []).append(m_e.group(2))
                elif cur_qn is not None and ln:
                    out[cur_qn].append(ln)
    return {k: "\n".join(v) for k, v in out.items()}


# ---------------------------------------------------------------- BEWS
def _is_scaffold_line(raw: str) -> bool:
    t = re.sub(r"\[\[(?:IMG|DRAWING)[^\]]*\]\]", "", raw).strip()
    if re.fullmatch(r"Solution(?:\s+Solution)*", t):
        return True
    if "Do you remember" in raw or re.search(r"\[\[DRAWING[^\]]*e\.g\.", raw):
        return True
    if re.search(r"\(\s*\)", t) and "=" in t:
        return True
    if re.fullmatch(r"=\s*_{3,}.*", t):
        return True
    if re.match(r"^=\s*\$", t) and "_{2,}" in t:
        return True
    return False


def parse_bews_question_blocks(blocks: list[dict]):
    pre = _preprocess(blocks)
    items, cur, last_q = [], None, 0
    started = False
    seen_key_points = False
    has_key_points = any((b.get("text") or "").strip() == "Key Points" for b in pre if b.get("type") == "p")
    for blk in pre:
        if blk["type"] == "tbl":
            if cur is not None:
                tbl_txt = "\n".join(" | ".join(c.replace("\n", " ").strip() for c in r) for r in blk.get("rows") or [])
                if tbl_txt.strip(" |"):
                    cur["stem_lines"].append(tbl_txt)
            continue
        raw = blk["text"].strip()
        if not raw:
            continue
        if raw == "Key Points":
            seen_key_points = True
            continue
        if has_key_points and not seen_key_points:
            continue  # front matter: Objectives list `1. Understand...` must not hijack numbering
        if _is_ref_badge_line(raw):
            continue
        m_q = Q_NUM_RE.match(raw)
        if m_q:
            qn = int(m_q.group(1))
            if not started or qn == last_q + 1:
                started = True
                if cur and cur["stem_lines"]:
                    items.append(cur)
                last_q = qn
                cur = {"orig_qnum": qn, "stem_lines": [m_q.group(2).strip()], "opts": {},
                       "ans_lines": [], "sol_lines": [], "has_drawing": bool(blk.get("_orig_has_drawing"))}
                continue
        if not started or cur is None:
            continue  # front matter: Objectives / Key Points
        if _is_scaffold_line(raw):
            continue
        # Split tab-joined subparts onto own lines: `(a) .. \t (b) ..`
        parts = re.split(r"(?=\t\([a-d]\))", raw)
        for part in parts:
            part = part.strip()
            if part and not _is_scaffold_line(part):
                cur["stem_lines"].append(part)
        if blk.get("_orig_has_drawing"):
            cur["has_drawing"] = True
    if cur and cur["stem_lines"]:
        items.append(cur)
    return items


def _norm_ws_code(code_raw: str) -> str:
    c = re.sub(r"\s+", "", code_raw)
    m = re.fullmatch(r"(\d+)\.(\d+)A&B", c)
    if m:
        return f"{m.group(1)}.{m.group(2)}A&B"
    m = re.fullmatch(r"(\d+)\.(\d+)C", c)
    if m:
        return f"{m.group(1)}.{m.group(2)}C"
    m = re.fullmatch(r"(\d+)\.(\d+)&(\d+)\.(\d+)", c)
    if m:
        return f"{m.group(1)}.{m.group(2)}&{m.group(3)}.{m.group(4)}"
    return c


BEWS_SEG_RE = re.compile(r"^(Basic|Enhanced) Worksheet\s+(.+?)\s*$")


def segment_bews_ans_sol(blocks: list[dict]):
    """{sec_code_key: text} where key = f'{code}' (tier doc is single-tier)."""
    segs = {}
    cur = None
    for blk in blocks:
        if blk.get("type") == "p":
            raw = (blk.get("text") or "").strip()
            m = BEWS_SEG_RE.match(raw)
            if m:
                cur = _norm_ws_code(m.group(2))
                segs.setdefault(cur, [])
                continue
        if cur is not None:
            segs[cur].append(blk)
    return segs


# ---------------------------------------------------------------- LessonWS
LESSON_SHEET_RE = re.compile(r"^Lesson Worksheet\s+(.+?)\s*$")
TRY_HEAD_RE = re.compile(r"^Let[’']s Try\s+(\d+(?:\.\d+)?)\b\s*(.*)$")
EX_HEAD_RE = re.compile(r"^Example\s+(\d+)\b\s*(?:\(Level\s*\d+\))?\s*(.*)$", re.I)


def _lesson_cell_stem(cell: str, kind: str):
    """Strip `Example N (Level x)` / `Let's Try N` header prefix from a table cell."""
    txt = str(cell)
    lines = [ln for ln in txt.split("\n")]
    # Intra-cell solutions (Ch7+ TE/Q layout): stem ends at the `Solution` marker line
    for _i, _ln in enumerate(lines):
        if re.match(r"^Solution\b", _ln.strip()):
            lines = lines[:_i]
            break
    # header may be on first line or embedded before stem on same line
    first = lines[0] if lines else ""
    m = (EX_HEAD_RE if kind == "ex" else TRY_HEAD_RE).match(first.strip())
    if m:
        rest = m.group(2).strip()
        head = rest
        # stem may continue on following lines; subpart lines (a)... keep
        body = lines[1:]
        stem_lines = ([head] if head else []) + [ln.strip() for ln in body if ln.strip()]
        return stem_lines
    return [ln.strip() for ln in lines if ln.strip()]


def parse_lesson_items(blocks: list[dict], from_te=False):
    """Parse LessonWS / TE doc into ordered items [{kind,num,occ,stem_lines}]."""
    pre = _preprocess(blocks)
    items = []
    mode = None
    check_occ = 0
    cur = None
    last_q = 0
    in_sol = False

    check_pending = []
    check_numbered = False

    def flush():
        nonlocal cur
        if cur and cur["stem_lines"]:
            items.append(cur)
        cur = None

    def flush_check_pending():
        nonlocal check_pending
        if check_pending and not check_numbered and any("(a)" in ln or "(b)" in ln for ln in check_pending):
            items.append({"kind": "check", "num": "*", "occ": check_occ,
                          "stem_lines": list(check_pending), "opts": {}, "ans_lines": [],
                          "sol_lines": [], "orig_qnum": 1})
        check_pending = []

    for blk in pre:
        if blk["type"] == "tbl":
            # Example | Let's Try two-column tables; only header-row tables carry stems.
            # Continuation tables (subpart solution rows) and front-matter tables are ignored here.
            rows = blk.get("rows") or []
            if not rows or len(rows[0]) < 2:
                continue
            heads = []
            for ci, kind in ((0, "ex"), (1, "try")):
                cell0 = str(rows[0][ci]).split("\n")[0].strip()
                m = (EX_HEAD_RE.match(cell0) if kind == "ex" else TRY_HEAD_RE.match(cell0))
                heads.append((kind, m.group(1) if m else None))
            if all(num is None for _, num in heads):
                if mode == "check":
                    # Table-based Let's Check (complete-the-table): one synthetic item
                    flush()
                    tbl_lines = [" | ".join(c.replace("\n", " ").strip() for c in r) for r in rows]
                    items.append({"kind": "check", "num": "*", "occ": check_occ,
                                  "stem_lines": list(check_pending) + tbl_lines, "opts": {},
                                  "ans_lines": [], "sol_lines": [], "orig_qnum": 1})
                    check_pending = []
                    check_numbered = True
                    mode = None
                continue
            flush_check_pending()
            flush()
            for ci, (kind, num) in enumerate(heads):
                if num is None:
                    continue
                items.append({"kind": kind, "num": num, "occ": check_occ,
                              "stem_lines": _lesson_cell_stem(rows[0][ci], kind),
                              "opts": {}, "ans_lines": [], "sol_lines": [], "orig_qnum": 0})
            mode = None
            continue
        raw = blk["text"].strip()
        if not raw:
            continue
        if re.match(r"^Let[’']s Check\b", raw):
            flush_check_pending()
            flush()
            check_occ += 1
            check_numbered = False
            mode = "check"
            last_q = 0
            in_sol = False
            continue
        if re.match(r"^Let[’']s try the Further Practice", raw, re.I):
            flush_check_pending()
            flush()
            break
        if re.match(r"^Key Points\b", raw):
            flush_check_pending()
            flush()
            mode = None
            continue
        m_try = TRY_HEAD_RE.match(raw) if mode != "check" else None
        if m_try and not (raw.startswith("Let’s Try") and False):
            # standalone Let's Try N paragraph (non-table)
            flush_check_pending()
            flush()
            num = m_try.group(1)
            stem0 = re.sub(r"^\(from[^)]*\)\s*", "", m_try.group(2).strip())
            cur = {"kind": "try", "num": num, "occ": check_occ, "stem_lines": [stem0] if stem0 else [],
                   "opts": {}, "ans_lines": [], "sol_lines": [], "orig_qnum": 0}
            mode = "try_para"
            in_sol = False
            continue
        if mode == "check":
            m_q = Q_NUM_RE.match(raw)
            if m_q:
                qn = int(m_q.group(1))
                if cur is None or qn == last_q + 1:
                    flush()
                    last_q = qn
                    _stem = ([ln for ln in check_pending] if not check_numbered else []) + [m_q.group(2).strip()]
                    check_pending = []
                    check_numbered = True
                    cur = {"kind": "check", "num": qn, "occ": check_occ, "stem_lines": _stem,
                           "opts": {}, "ans_lines": [], "sol_lines": [], "orig_qnum": qn}
                    continue
            if cur is not None:
                cur["stem_lines"].append(raw)
            else:
                check_pending.append(raw)
            continue
        if mode == "try_para" and cur is not None:
            if re.match(r"^Solution\s*$", raw):
                in_sol = True
                continue
            if not in_sol:
                cur["stem_lines"].append(raw)
            continue
        # front matter / key points before first Let's Check: ignore
    flush_check_pending()
    flush()
    return items


def _unwrap_drawing_text(text: str) -> str:
    """Unwrap [[DRAWING <inner>]] -> <inner> (TE solution text lives in text boxes)."""
    if not text:
        return text
    prev = None
    s = text
    while prev != s:
        prev = s
        s = re.sub(r"\[\[DRAWING\s*(.*?)\]\]", r"\1", s, flags=re.S)
    return s


def _cell_sol_part(cell: str) -> str:
    """Text after an intra-cell `Solution` marker line, or ''."""
    lines = str(cell).split("\n")
    for i, ln in enumerate(lines):
        if re.match(r"^Solution\b", ln.strip()):
            return _unwrap_drawing_text("\n".join(lines[i:]).strip())
    return ""


def parse_lesson_te_solutions(blocks: list[dict]):
    """{(kind,num): [sol lines]} from TE tables (rows>0) + standalone try paragraphs."""
    pre = _preprocess(blocks)
    out = {}
    cur_key = None
    cur_pair = None  # (ex_key, try_key) persisting across split table blocks
    in_sol = False
    for blk in pre:
        if blk["type"] == "tbl":
            rows = blk.get("rows") or []
            if not rows:
                continue
            keys = []
            for ci, kind in ((0, "ex"), (1, "try")):
                if ci >= len(rows[0]):
                    keys.append(None); continue
                m = (EX_HEAD_RE.match(str(rows[0][ci]).split("\n")[0].strip()) if kind == "ex"
                     else TRY_HEAD_RE.match(str(rows[0][ci]).split("\n")[0].strip()))
                keys.append((kind, m.group(1)) if m else None)
            if any(keys):
                cur_pair = (keys[0], keys[1])
                cur_key = None
                data_rows = rows[1:]
                # Intra-cell solutions after `Solution` marker inside header cells
                for ci, key in enumerate(keys):
                    if key and ci < len(rows[0]):
                        sp = _cell_sol_part(rows[0][ci])
                        if sp:
                            out.setdefault(key, []).append(sp)
            else:
                # Continuation table (solution subpart rows split into own block)
                if cur_pair is None:
                    continue
                keys = list(cur_pair)
                data_rows = rows
            for row in data_rows:
                for ci, key in enumerate(keys):
                    if key and ci < len(row) and str(row[ci]).strip():
                        sp = _cell_sol_part(row[ci])
                        out.setdefault(key, []).append(_unwrap_drawing_text(str(row[ci]).strip()) if not sp else sp)
            continue
        raw = blk["text"].strip()
        m_try = TRY_HEAD_RE.match(raw)
        m_ex = EX_HEAD_RE.match(raw)
        if m_try:
            cur_key = ("try", m_try.group(1))
            cur_pair = None
            in_sol = False
            continue
        if m_ex:
            cur_key = ("ex", m_ex.group(1))
            cur_pair = None
            in_sol = False
            continue
        if re.match(r"^Let[’']s Check\b", raw):
            cur_key = None
            cur_pair = None
            in_sol = False
            continue
        if cur_key and re.match(r"^Solution\b", raw):
            in_sol = True
            rest = re.sub(r"^Solution\s*", "", raw)
            if rest:
                out.setdefault(cur_key, []).append(_unwrap_drawing_text(rest))
            continue
        if cur_key and in_sol and raw and not re.match(r"^Let[’']s", raw):
            out.setdefault(cur_key, []).append(_unwrap_drawing_text(raw))
    return out


def parse_lesson_ans(blocks: list[dict]):
    """{(sheet,kind,numkey): ans_text}; kind check occ-indexed, ex/try by token."""
    segs = segment_blocks_by_headers(blocks, [
        (lambda m: ("sheet", _norm_ws_code(m.group(1))), LESSON_SHEET_RE),
    ])
    ans = {}
    for key, seg_blocks in segs.items():
        if key is None or key[0] != "sheet":
            continue
        sheet = key[1]
        # split by kind headers
        kind_segs = {}
        cur_kind, occ = None, 0
        order = []
        for blk in seg_blocks:
            if blk.get("type") == "p":
                raw = (blk.get("text") or "").strip()
                if re.match(r"^Let[’']s Check\s*$", raw):
                    occ += 1
                    cur_kind = f"check{occ}"
                    order.append(cur_kind)
                    kind_segs.setdefault(cur_kind, [])
                    continue
                if re.match(r"^Example\s*$", raw):
                    cur_kind = "ex"; order.append(cur_kind); kind_segs.setdefault(cur_kind, []); continue
                if re.match(r"^Let[’']s Try\s*$", raw):
                    cur_kind = "try"; order.append(cur_kind); kind_segs.setdefault(cur_kind, []); continue
                # Kind header fused at end of an entry block (`17. ...\nExample`)
                m_suf = re.search(r"\n(Example|Let[’']s Try|Let[’']s Check)\s*$", raw)
                if m_suf:
                    head = raw[:m_suf.start()].strip()
                    if head and cur_kind is not None:
                        kind_segs[cur_kind].append({"type": "p", "text": head})
                    hk = m_suf.group(1)
                    if hk == "Example":
                        cur_kind = "ex"
                    elif hk.startswith("Let"):
                        if "Check" in hk:
                            occ += 1
                            cur_kind = f"check{occ}"
                        else:
                            cur_kind = "try"
                    order.append(cur_kind)
                    kind_segs.setdefault(cur_kind, [])
                    kind_segs.setdefault(cur_kind, [])  # ensure key exists even if switch repeats
                    if cur_kind.startswith("check") or cur_kind in ("ex", "try"):
                        kind_segs.setdefault(cur_kind, [])
                    continue
            if cur_kind is not None:
                kind_segs[cur_kind].append(blk)
        for kind_key, kblocks in kind_segs.items():
            text = "\n".join((b.get("text") or "").strip() if b.get("type") == "p" else
                             "\n".join(" | ".join(c.replace("\n", " ") for c in r) for r in (b.get("rows") or []))
                             for b in kblocks)
            if kind_key.startswith("check"):
                occ_n = int(kind_key[5:])
                ans[(sheet, "check", occ_n, "*")] = text.strip()
                # numbers 1.. sequential with dot
                toks = []
                n = 1
                # discover max by scanning `N.\t` patterns in order
                found = []
                for mm in re.finditer(r"(?:^|\n|\t)(\d{1,3})\.\s", text):
                    v = int(mm.group(1))
                    if v not in found:
                        found.append(v)
                seq = sorted(set(found))
                mp = packed_ans_map(text, seq)
                for tok, val in mp.items():
                    ans[(sheet, "check", occ_n, int(tok))] = val
            elif kind_key == "ex":
                found = []
                for mm in re.finditer(r"(?:^|\n|\t)(\d{1,3})\.\s", text):
                    v = int(mm.group(1))
                    if v not in found:
                        found.append(v)
                mp = packed_ans_map(text, sorted(set(found)))
                for tok, val in mp.items():
                    ans[(sheet, "ex", int(tok))] = val
            elif kind_key == "try":
                # tokens may be bare decimals (`4.1\t`) or dotted (`1.\t`)
                exp = []
                for mm in re.finditer(r"(?:^|\n|\t)(\d+(?:\.\d+)?)\.?(?=\t)", text):
                    tok = mm.group(1)
                    if tok not in exp:
                        exp.append(tok)
                def tok_re(tok):
                    return re.compile(r"(?:^|\n|\t)" + re.escape(tok) + r"\.?(?=\t|\s)")
                mp = expected_token_map(text, exp, tok_re)
                for tok, val in mp.items():
                    ans[(sheet, "try", tok)] = val
    return ans


# ---------------------------------------------------------------- Remedial
def _flatten_tbl_as_blocks(blk):
    out = []
    for r in blk.get("rows") or []:
        for c in r:
            for ln in str(c).split("\n"):
                if ln.strip():
                    out.append({"type": "p", "text": ln.strip()})
    return out


def parse_remedial_items(blocks: list[dict], is_te=False):
    """{qnum: {stem_lines, subparts:{lbl:[lines]}}} from SE or TE doc."""
    pre = []
    for blk in _preprocess(blocks):
        if blk.get("type") == "tbl":
            pre.extend(_flatten_tbl_as_blocks(blk))
        else:
            pre.append(blk)
    # Split tab-packed inline subparts `(a) .. \t (b) ..` into separate lines
    pre2 = []
    for blk in pre:
        if blk.get("type") == "p" and "\t" in (blk.get("text") or ""):
            parts = re.split(r"\t+(?=\([a-f]\)\s)", blk["text"])
            if len(parts) > 1:
                for part in parts:
                    if part.strip():
                        o2 = dict(blk)
                        o2["text"] = part.strip()
                        pre2.append(o2)
                continue
        pre2.append(blk)
    pre = pre2
    items, cur, cur_sub = {}, None, None
    order = []
    seen_img_only = set()
    for blk in pre:
        raw = blk["text"].strip()
        if not raw:
            continue
        m_img_only = re.fullmatch(r"\[\[IMG:([^\]]+)\]\]", raw)
        if m_img_only:
            # Repeated own-line images are tip icons (e.g. image2.png per question)
            if m_img_only.group(1) in seen_img_only:
                continue
            seen_img_only.add(m_img_only.group(1))
        if is_te:
            # Floating answer boxes: [[DRAWING $math$]] -> keep math as text (analysis)
            raw = re.sub(r"\[\[DRAWING\s*(\$[^$]*\$)\s*\]\]", r"\1", raw)
        if "Do you remember" in raw or re.search(r"\[\[DRAWING[^\]]*e\.g\.", raw):
            # Tip box may share the line with real content (stem/solution): keep remainder
            raw = re.sub(r"\[\[DRAWING[^\]]*\]\]", "", raw).strip()
            if not raw:
                continue
        m_draw = re.fullmatch(r"\[\[DRAWING\s*(.*?)\]\]", raw, flags=re.S)
        if m_draw:
            inner = m_draw.group(1).strip()
            if inner.startswith("(") or "$" in inner:
                # Subpart stem wrapped in a text box (Remedial SE (b)/(c) lines):
                # unwrap and trim trailing scaffold backslashes
                raw = re.sub(r"(?:\s*\\+\s*)+\$?$", "", inner).strip()
                if not raw:
                    continue
            else:
                continue
        # Leading media tags before a subpart/question marker: strip for matching
        m_lead = re.match(r"^((?:\[\[(?:DRAWING|IMG)[^\]]*\]\][ \t]*)+)(\d{1,3}\.\s.*|\([a-f]\)\s.*)$", raw)
        if m_lead:
            raw = m_lead.group(2).strip()
        m_q = Q_NUM_RE.match(raw)
        if not m_q:
            m_lone = re.fullmatch(r"(\d{1,3})\.", raw)
            if m_lone and (cur is None or int(m_lone.group(1)) not in items):
                m_q = m_lone
                raw = raw + " "
        if m_q:
            qn = int(m_q.group(1))
            if cur is None or qn not in items:
                cur = {"stem_lines": [], "subparts": {}}
                items[qn] = cur
                order.append(qn)
                cur_sub = None
                rest = (m_q.group(2) or "").strip() if m_q.lastindex and m_q.lastindex >= 2 else ""
                if rest:
                    m_sub = SUBPART_LINE_RE.match(rest)
                    if m_sub:
                        cur_sub = m_sub.group(1)
                        cur["subparts"][cur_sub] = [m_sub.group(2).strip()]
                    else:
                        cur["stem_lines"].append(rest)
                continue
        if cur is None:
            continue
        if _is_skip_line(raw) or re.match(r"^Remedial Worksheet\b", raw):
            continue
        m_sub = SUBPART_LINE_RE.match(raw)
        if m_sub:
            # Split tab-packed inline subparts: `(a) .. \t (b) .. \t (c) ..`
            for part in re.split(r"\t+(?=\([a-f]\)\s)", raw):
                part = part.strip()
                m_sp = SUBPART_LINE_RE.match(part)
                if not m_sp:
                    if cur_sub and part:
                        cur["subparts"][cur_sub].append(part)
                    continue
                cur_sub = m_sp.group(1)
                cur["subparts"].setdefault(cur_sub, [])
                rest = m_sp.group(2).strip()
                if rest:
                    cur["subparts"][cur_sub].append(rest)
            continue
        if not is_te and _is_scaffold_line(raw):
            continue
        if cur_sub:
            cur["subparts"][cur_sub].append(raw)
        else:
            cur["stem_lines"].append(raw)
    return items, order


def _trailing_number_ans(te_lines, se_first_line=""):
    """TE fill-in answers as trailing bare numbers (`$expr$   2.43`)."""
    if not te_lines:
        return ""
    last = te_lines[-1].strip()
    m = re.search(r"(?:\t| {2,})([+\-−]?\d+(?:\.\d+)?)\s*$", last)
    if m and "$" in last[:m.start()]:
        return m.group(1).replace("−", "-")
    return ""


def remedial_merge(se_items, te_items, qnums):
    """Build builder items from SE stems + TE solutions per subpart."""
    # Two-column TE layout (KS116): solution line for Qn-1 and Qn share one block
    # attached to Qn; move the first underline-terminated chunk back to Qn-1.
    te_items = {k: {"stem_lines": list(v.get("stem_lines") or []),
                    "subparts": {lbl: list(ls) for lbl, ls in (v.get("subparts") or {}).items()}}
                for k, v in te_items.items()}
    _nrm = lambda x: re.sub(r"[^a-z0-9]+", " ", (x or "").lower()).strip()
    for idx in range(1, len(qnums)):
        prev_qn, cur_qn = qnums[idx - 1], qnums[idx]
        prev_te, cur_te = te_items.get(prev_qn), te_items.get(cur_qn)
        se_prev = se_items.get(prev_qn)
        if not prev_te or not cur_te or prev_te["subparts"] or cur_te["subparts"] or not se_prev:
            continue
        if len(prev_te["stem_lines"]) != 1:
            continue
        if _nrm(prev_te["stem_lines"][0]) != _nrm((se_prev["stem_lines"] or [""])[0]):
            continue
        joined = "\n".join(cur_te["stem_lines"][1:]) if len(cur_te["stem_lines"]) > 1 else ""
        if joined.count("\\underline{") < 2:
            continue
        # cut after first balanced \underline{...}
        j = joined.find("\\underline{")
        p = j + len("\\underline{")
        depth, k = 1, p
        while k < len(joined) and depth > 0:
            if joined[k] == "\\":
                k += 2; continue
            if joined[k] == "{":
                depth += 1
            elif joined[k] == "}":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        cut = k + 1
        prev_te["stem_lines"].append(joined[:cut].strip())
        cur_te["stem_lines"] = cur_te["stem_lines"][:1] + ([joined[cut:].strip()] if joined[cut:].strip() else [])
    out = []
    for qn in qnums:
        se = se_items.get(qn)
        te = te_items.get(qn) or {"stem_lines": [], "subparts": {}}
        if not se:
            continue
        labels = sorted(set(list(se["subparts"].keys()) + list(te["subparts"].keys())))
        if labels:
            stem_lines = list(se["stem_lines"])
            ans_parts, ana_parts = [], []
            has_ans = False
            for lbl in labels:
                s_lines = se["subparts"].get(lbl) or te["subparts"].get(lbl) or []
                stem_lines.append(f"({lbl}) " + " ".join(s_lines).strip())
                t_lines = list(te["subparts"].get(lbl) or [])
                # Drop TE first line when it merely repeats the SE stem expr
                if t_lines and s_lines:
                    nrm = lambda x: re.sub(r"[^a-z0-9]+", " ", x.lower()).strip()[:60]
                    if nrm(t_lines[0]) == nrm(s_lines[0]):
                        t_lines = t_lines[1:]
                t_text = "\n".join(t_lines)
                u = extract_underlines(t_text)
                if u:
                    has_ans = True
                    _ans_part = u[-1]
                else:
                    _ans_part = _trailing_number_ans(t_lines)
                    if _ans_part:
                        has_ans = True
                ans_parts.append(f"({lbl}) {_ans_part}")
                if t_text.strip():
                    ana_parts.append(f"({lbl}) {t_text}")
            # TE preamble lines (floating answer boxes unwrapped) -> analysis head
            _nrm = lambda x: re.sub(r"[^a-z0-9]+", " ", x.lower()).strip()[:60]
            _se_norms = {_nrm(ln) for ln in se["stem_lines"]}
            _extra = [ln for ln in te["stem_lines"] if _nrm(ln) and _nrm(ln) not in _se_norms]
            if _extra:
                ana_parts.insert(0, "\n".join(_extra))
            out.append({"orig_qnum": qn, "stem_lines": stem_lines, "opts": {},
                        "ans_lines": ["\n".join(ans_parts)] if has_ans else [],
                        "sol_lines": ["\n".join(ana_parts)] if ana_parts else [], "has_drawing": False})
        else:
            te_text = "\n".join(te["stem_lines"])
            u = extract_underlines(te_text)
            ans_str = u[-1] if u else _trailing_number_ans(te["stem_lines"])
            # drop TE lines duplicating SE stem (first lines)
            ana_lines = []
            se_norm = [re.sub(r"[^a-z0-9]+", " ", ln.lower())[:50] for ln in se["stem_lines"]]
            for ln in te["stem_lines"]:
                nrm = re.sub(r"[^a-z0-9]+", " ", ln.lower())[:50]
                if nrm in se_norm and "∴" not in ln and "∵" not in ln:
                    continue
                ana_lines.append(ln)
            if not ans_str:
                concl = [ln for ln in te["stem_lines"] if "∴" in ln]
                if concl:
                    ans_str = re.sub(r"^.*?∴\s*(?:The solution is\s*)?", "", concl[-1]).strip()
            out.append({"orig_qnum": qn, "stem_lines": se["stem_lines"], "opts": {},
                        "ans_lines": [ans_str] if ans_str else [], "sol_lines": ["\n".join(ana_lines)] if ana_lines else [],
                        "has_drawing": False})
    return out


# ---------------------------------------------------------------- module pairing keys
def _caq_keylabel(label: str):
    m = re.search(r"4B(\d\d)_Section (.+?) Quiz", label)
    if m:
        tok = m.group(2).strip()
        if tok.isdigit():
            code = f"{int(m.group(1))}.{int(tok)}"
        elif tok == "1&2":
            code = f"{int(m.group(1))}.1&{int(m.group(1))}.2"
        elif tok == "1AB":
            code = f"{int(m.group(1))}.1A&B"
        elif tok == "1C":
            code = f"{int(m.group(1))}.1C"
        else:
            code = tok
        return (int(m.group(1)), code)
    m = re.search(r"4B(\d\d)_Test", label)
    if m:
        return (int(m.group(1)), "TEST")
    return None


def _qb_chapter(label: str):
    m = re.search(r"QBW_4B(\d\d)_", label)
    return int(m.group(1)) if m else None


def _chapter_of(label: str):
    m = re.search(r"4B(\d\d)", label)
    return int(m.group(1)) if m else None


def _ws_code_of(label: str):
    m = re.search(r"4B(\d\d)_(\d+AB|\d+C|\d+&\d+|\d+)e", label)
    if not m:
        return None
    ch, token = int(m.group(1)), m.group(2)
    if token == "01AB":
        return f"{ch}.1A&B"
    if token == "01C":
        return f"{ch}.1C"
    if token == "01&02":
        return f"{ch}.1&{ch}.2"
    return f"{ch}.{int(token)}"


def _parse_ws_label(label: str):
    """BEWS/Lesson label -> (chapter int, sec_code, tier or None)."""
    m = re.search(r"4B(\d\d)_(\d+AB|\d+C|\d+&\d+|\d+)e", label)
    if not m:
        return None, None, None
    ch = int(m.group(1))
    code = _ws_code_of(label)
    tier = None
    if "BasicWS" in label:
        tier = "Basic"
    elif "EnhancedWS" in label:
        tier = "Enhanced"
    return ch, code, tier


# ---------------------------------------------------------------- main
def main():
    with open(MANIFEST_PATH, encoding="utf-8") as f:
        cfg = json.load(f)
    sources = cfg["sources"]
    mod_order = cfg["meta"]["module_order"]
    mod_titles = cfg["meta"]["module_titles"]
    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    by_mod = collections.defaultdict(list)
    for s in sources:
        by_mod[s["module"]].append(s)

    draft_cache = {}
    def blocks_of(entry):
        if entry is None:
            return []
        k = entry["key"]
        if k not in draft_cache:
            doc = _load_draft(k)
            draft_cache[k] = doc
        doc = draft_cache[k]
        return (doc.get("blocks") or []) if doc else []

    def extents_of(*entries):
        ext = {}
        for e in entries:
            if not e:
                continue
            doc = draft_cache.get(e["key"]) or _load_draft(e["key"])
            if doc:
                draft_cache[e["key"]] = doc
                for kk, vv in (doc.get("media_extents") or {}).items():
                    ext.setdefault(kk, vv)
        return ext

    all_items, chapter_tree, chapter_datasets = [], [], []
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
        page_idx = base.build_mod_page_index(mod_key)
        mod_total_pages = int(page_idx["total_pages"]) if page_idx else 0
        has_pdf = bool(page_idx and mod_total_pages > 0)

        cb = ChapterBuilder(ch_num=mod_idx, ch_title=mod_full_title, ws_sub=mod_key,
                            book_prefix=BOOK_ID, book_name=BOOK_NAME,
                            source_pdf=os.path.join(mod_ws, "merged_source.pdf"))
        cb.page_base = mod_page_base
        cb.fig_url_prefix = f"/workspaces/{BOOK_ID}/{mod_key}/figures"

        q_sources = [s for s in by_mod[mod_key] if s["role"] == "question"]
        # ---- pairing indexes per module
        pair = {}
        if mod_key == "caq":
            for s in by_mod[mod_key]:
                if s["role"] == "solution":
                    kk = _caq_keylabel(s["label"])
                    if kk: pair[kk] = s
        elif mod_key == "final_exam":
            for s in by_mod[mod_key]:
                if s["role"] == "solution":
                    year = re.search(r"Final_Exam_(\d{4})", s.get("sub_dir", ""))
                    year = int(year.group(1)) if year else 2024
                    paper = "II" if "PaperII" in s["label"] else "I"
                    pair[(year, paper)] = s
        elif mod_key == "qb":
            for s in by_mod[mod_key]:
                ch = _qb_chapter(s["label"])
                slot = "qs_sol" if "_Qs_SOL_" in s["label"] else ("sol" if "_SOL_" in s["label"] else "qs")
                pair.setdefault(ch, {})[slot] = s
        elif mod_key in ("adv_mcq", "ct_mcq"):
            for s in by_mod[mod_key]:
                ch = _chapter_of(s["label"])
                if s["role"] == "answer": pair.setdefault(ch, {})["ans"] = s
                elif s["role"] == "solution": pair.setdefault(ch, {})["sol"] = s
        elif mod_key == "efp":
            for s in by_mod[mod_key]:
                if s["role"] == "solution":
                    pair[_chapter_of(s["label"])] = s
        elif mod_key == "arev":
            for s in by_mod[mod_key]:
                ch = _chapter_of(s["label"])
                if s["role"] == "answer": pair.setdefault(ch, {})["ans"] = s
                elif s["role"] == "solution": pair.setdefault(ch, {})["sol"] = s
        elif mod_key == "bews":
            for s in by_mod[mod_key]:
                ch = _chapter_of(s["label"])
                tier = "Basic" if "BasicWS" in s["label"] else "Enhanced"
                rig = pair.setdefault((tier, ch), {})
                if s["role"] == "answer": rig["ans"] = s
                elif s["role"] == "solution": rig["sol"] = s
        elif mod_key == "lesson_ws":
            for s in by_mod[mod_key]:
                ch = _chapter_of(s["label"])
                if s["role"] == "solution":
                    pair.setdefault(("te", _ws_code_of(s["label"])), s)
                elif s["role"] == "answer":
                    pair[("ans", ch)] = s
        elif mod_key == "remedial":
            for s in by_mod[mod_key]:
                if s["role"] == "solution":
                    m = re.search(r"(?:KS4_|RemedialWS_)(\d+)_", s["label"])
                    if m: pair[int(m.group(1))] = s

        bews_seg_cache = {}
        lesson_ans_cache = {}
        seg_order, seg_idx_of = [], {}
        seg_qseq = collections.Counter()

        def register_seg(seg_title):
            if seg_title not in seg_idx_of:
                seg_idx_of[seg_title] = len(seg_idx_of) + 1
                seg_order.append(seg_title)
            return seg_idx_of[seg_title]

        for qs in q_sources:
            leaf_title = qs["leaf_title"]
            try:
                parsed_qs = []
                a_entry = sol_entry = None
                doc_extents = {}
                if mod_key == "caq":
                    kk = _caq_keylabel(qs["label"])
                    sol_entry = pair.get(kk)
                    parsed_qs = parse_questions_4b(blocks_of(qs))
                    sol_map = parse_numbered_map_4b(blocks_of(sol_entry)) if sol_entry else {}
                    for q in parsed_qs:
                        txt = "\n".join(sol_map.get(q["orig_qnum"], []))
                        is_mcq = len(q.get("opts") or {}) >= 4
                        ans_str, ana_str = derive_from_solution(txt, is_mcq)
                        q["ans_lines"] = [ans_str] if ans_str else []
                        q["sol_lines"] = [ana_str] if ana_str else []
                    a_entry = sol_entry
                    doc_extents = extents_of(qs, sol_entry)
                elif mod_key == "final_exam":
                    year = re.search(r"Final_Exam_(\d{4})", qs.get("sub_dir", ""))
                    year = int(year.group(1)) if year else 2024
                    paper = "II" if "PaperII" in qs["label"] else "I"
                    sol_entry = pair.get((year, paper))
                    parsed_qs = parse_questions_4b(blocks_of(qs))
                    sol_map, ans_letters = {}, {}
                    if sol_entry:
                        mblocks = blocks_of(sol_entry)
                        # PaperII marking: Answers list then Suggested Solutions segment
                        split_at = None
                        for bi, b in enumerate(mblocks):
                            if b.get("type") == "p" and re.match(r"^Suggested Solutions\s*$", (b.get("text") or "").strip()):
                                split_at = bi
                                break
                        if paper == "II" and split_at:
                            ans_text = "\n".join((b.get("text") or "") for b in mblocks[:split_at] if b.get("type") == "p")
                            for mm in re.finditer(r"(?:^|\n)(\d{1,3})\.\s*([A-D])\s*(?:\n|$)", ans_text):
                                ans_letters[int(mm.group(1))] = mm.group(2)
                            sol_blocks = mblocks[split_at:]
                        else:
                            sol_blocks = mblocks
                        sol_map = parse_numbered_map_4b(sol_blocks)
                    for q in parsed_qs:
                        txt = "\n".join(sol_map.get(q["orig_qnum"], []))
                        is_mcq = len(q.get("opts") or {}) >= 4
                        ans_str, ana_str = derive_from_solution(txt, is_mcq)
                        if is_mcq and q["orig_qnum"] in ans_letters:
                            ans_str = ans_letters[q["orig_qnum"]]
                        q["ans_lines"] = [ans_str] if ans_str else []
                        q["sol_lines"] = [ana_str] if ana_str else []
                    a_entry = sol_entry
                    doc_extents = extents_of(qs, sol_entry)
                elif mod_key == "qb":
                    ch = _qb_chapter(qs["label"])
                    slots = pair.get(ch, {})
                    sol_entry = slots.get("qs_sol")
                    a_entry = slots.get("sol") or sol_entry  # analysis_doc linkage = SOL-only doc
                    parsed_qs = parse_qb_blocks(blocks_of(sol_entry), ch) if sol_entry else []
                    doc_extents = extents_of(qs, sol_entry, a_entry)
                elif mod_key in ("adv_mcq", "ct_mcq"):
                    ch = _chapter_of(qs["label"])
                    slots = pair.get(ch, {})
                    a_entry, sol_entry = slots.get("ans"), slots.get("sol")
                    parsed_qs = parse_questions_4b(blocks_of(qs), word_start=True)
                    # Answers table letters
                    letter_map = {}
                    for b in blocks_of(a_entry):
                        if b.get("type") == "tbl":
                            for r in b.get("rows") or []:
                                for c in r:
                                    for mm in re.finditer(r"(\d{1,3})\.\s*([A-D])\b", str(c)):
                                        letter_map[int(mm.group(1))] = mm.group(2)
                    sol_map = parse_numbered_map_4b(blocks_of(sol_entry)) if sol_entry else {}
                    for q in parsed_qs:
                        txt = "\n".join(sol_map.get(q["orig_qnum"], []))
                        ans_str, ana_str = derive_from_solution(txt, True)
                        if q["orig_qnum"] in letter_map:
                            ans_str = letter_map[q["orig_qnum"]]
                        q["ans_lines"] = [ans_str] if ans_str else []
                        q["sol_lines"] = [ana_str] if ana_str else []
                    doc_extents = extents_of(qs, a_entry, sol_entry)
                elif mod_key == "efp":
                    ch = _chapter_of(qs["label"])
                    sol_entry = pair.get(ch)
                    parsed_qs = parse_questions_4b(blocks_of(qs))
                    sol_map = parse_efp_sol_blocks(blocks_of(sol_entry)) if sol_entry else {}
                    for q in parsed_qs:
                        txt = sol_map.get(q["orig_qnum"], "")
                        ans_str, ana_str = derive_from_solution(txt, len(q.get("opts") or {}) >= 4)
                        q["ans_lines"] = [ans_str] if ans_str else []
                        q["sol_lines"] = [ana_str] if ana_str else []
                    a_entry = sol_entry
                    doc_extents = extents_of(qs, sol_entry)
                elif mod_key == "arev":
                    ch = _chapter_of(qs["label"])
                    slots = pair.get(ch, {})
                    a_entry, sol_entry = slots.get("ans"), slots.get("sol")
                    qblocks = blocks_of(qs)
                    # split main vs MCQ tables by header
                    main_blocks, mcq_tbls, in_mcq = [], [], False
                    for b in qblocks:
                        if b.get("type") == "p" and re.match(r"^Multiple Choice Questions\s*$", (b.get("text") or "").strip()):
                            in_mcq = True
                            continue
                        if re.match(r"^\[\[DRAWING[^\]]*\]\]\s*Multiple Choice Questions", (b.get("text") or "").strip()):
                            in_mcq = True
                            continue
                        (mcq_tbls if in_mcq else main_blocks).append(b)
                    main_qs = parse_questions_4b(main_blocks)
                    mcq_qs = table_cell_mcq_items(mcq_tbls)
                    # Ans doc: main packed + MCQ grid
                    ans_blocks = blocks_of(a_entry)
                    ans_main_blocks, ans_mcq_text = [], []
                    in_mcq = False
                    for b in ans_blocks:
                        raw = (b.get("text") or "").strip() if b.get("type") == "p" else ""
                        if re.match(r"^Multiple Choice Questions\s*$", raw):
                            in_mcq = True; continue
                        (ans_mcq_text if in_mcq else ans_main_blocks).append(b)
                    ans_main_text = "\n".join((b.get("text") or "") for b in ans_main_blocks if b.get("type") == "p")
                    main_qnums = [q["orig_qnum"] for q in main_qs]
                    ans_map = packed_ans_map(ans_main_text, main_qnums)
                    mcq_letter_text = "\n".join((b.get("text") or "") for b in ans_mcq_text if b.get("type") == "p")
                    mcq_letters = {int(m.group(1)): m.group(2) for m in re.finditer(r"(\d{1,3})\.\s*([A-D])\b", mcq_letter_text)}
                    # Sol doc: main numbered + MCQ numbered (Answer: X)
                    sol_blocks = blocks_of(sol_entry)
                    sol_main_blocks, sol_mcq_blocks, in_mcq = [], [], False
                    for b in sol_blocks:
                        raw = (b.get("text") or "").strip() if b.get("type") == "p" else ""
                        if re.match(r"^Multiple Choice Questions\s*$", raw):
                            in_mcq = True; continue
                        (sol_mcq_blocks if in_mcq else sol_main_blocks).append(b)
                    sol_map = parse_numbered_map_4b(sol_main_blocks)
                    sol_mcq_map = parse_numbered_map_4b(sol_mcq_blocks)
                    for q in main_qs:
                        txt = "\n".join(sol_map.get(q["orig_qnum"], []))
                        _, ana_str = derive_from_solution(txt, False)
                        ans_str = ans_map.get(str(q["orig_qnum"]), "")
                        if not ans_str:
                            ans_str, _ = derive_from_solution(txt, False)
                        q["ans_lines"] = [ans_str] if ans_str else []
                        q["sol_lines"] = [ana_str] if ana_str else []
                    for q in mcq_qs:
                        txt = "\n".join(sol_mcq_map.get(q["orig_qnum"], []))
                        ans_str, ana_str = derive_from_solution(txt, True)
                        if q["orig_qnum"] in mcq_letters:
                            ans_str = mcq_letters[q["orig_qnum"]]
                        q["ans_lines"] = [ans_str] if ans_str else []
                        q["sol_lines"] = [ana_str] if ana_str else []
                    parsed_qs = main_qs + mcq_qs
                    doc_extents = extents_of(qs, a_entry, sol_entry)
                elif mod_key == "bews":
                    ch, code, tier = _parse_ws_label(qs["label"])
                    slots = pair.get((tier, ch), {})
                    a_entry, sol_entry = slots.get("ans"), slots.get("sol")
                    parsed_qs = parse_bews_question_blocks(blocks_of(qs))
                    cache_key = (tier, ch)
                    if cache_key not in bews_seg_cache:
                        ans_segs = segment_bews_ans_sol(blocks_of(a_entry)) if a_entry else {}
                        sol_segs = segment_bews_ans_sol(blocks_of(sol_entry)) if sol_entry else {}
                        bews_seg_cache[cache_key] = (ans_segs, sol_segs)
                    ans_segs, sol_segs = bews_seg_cache[cache_key]
                    seg_code = code
                    def _seg_text(blks):
                        parts = []
                        for b in blks:
                            if b.get("type") == "p":
                                parts.append(b.get("text") or "")
                            elif b.get("type") == "tbl":
                                for r in b.get("rows") or []:
                                    parts.append(" | ".join(c.replace("\n", " ").strip() for c in r))
                        return "\n".join(parts)
                    ans_text_seg = _seg_text(ans_segs.get(seg_code, []))
                    ans_map = packed_ans_map(ans_text_seg, [q["orig_qnum"] for q in parsed_qs]) if ans_text_seg else {}
                    sol_map = parse_numbered_map_4b(sol_segs.get(seg_code, [])) if sol_segs.get(seg_code) else {}
                    for q in parsed_qs:
                        txt = "\n".join(sol_map.get(q["orig_qnum"], []))
                        ans_str = ans_map.get(str(q["orig_qnum"]), "")
                        sol_ans, ana_str = derive_from_solution(txt, False)
                        if not ans_str:
                            ans_str = sol_ans
                        q["ans_lines"] = [ans_str] if ans_str else []
                        q["sol_lines"] = [ana_str] if ana_str else []
                    doc_extents = extents_of(qs, a_entry, sol_entry)
                elif mod_key == "lesson_ws":
                    ch, code, _ = _parse_ws_label(qs["label"])
                    sol_entry = pair.get(("te", code))
                    a_entry = pair.get(("ans", ch))
                    parsed_qs = parse_lesson_items(blocks_of(qs))
                    te_sol = parse_lesson_te_solutions(blocks_of(sol_entry)) if sol_entry else {}
                    if ch not in lesson_ans_cache:
                        lesson_ans_cache[ch] = parse_lesson_ans(blocks_of(a_entry)) if a_entry else {}
                    ans_map_all = lesson_ans_cache[ch]
                    for q in parsed_qs:
                        kind, num = q["kind"], q["num"]
                        if kind == "check":
                            if q["num"] == "*":
                                ans_str = ans_map_all.get((code, "check", q["occ"], "*"), "")
                            else:
                                ans_str = ans_map_all.get((code, "check", q["occ"], q["num"]), "")
                            q["ans_lines"] = [ans_str] if ans_str else []
                            q["sol_lines"] = []
                        else:
                            key = (kind, str(num))
                            sol_lines = te_sol.get(key, [])
                            # TE table sol rows may include the stem repeated in row0 only; rows>0 are sol cells
                            ana_text = "\n".join(sol_lines)
                            if kind == "ex":
                                ans_str = ans_map_all.get((code, "ex", int(num)), "") if str(num).isdigit() else ""
                            else:
                                ans_str = ans_map_all.get((code, kind, str(num)), "")
                            if not ans_str:
                                ans_str, _ = derive_from_solution(ana_text, False)
                            q["ans_lines"] = [ans_str] if ans_str else []
                            q["sol_lines"] = [ana_text] if ana_text.strip() else []
                        if kind == "check":
                            q["orig_qnum"] = q["num"] if isinstance(q["num"], int) else 1
                        else:
                            try:
                                q["orig_qnum"] = int(str(num).split(".")[0])
                            except Exception:
                                q["orig_qnum"] = 1
                    doc_extents = extents_of(qs, sol_entry, a_entry)
                elif mod_key == "remedial":
                    m_num = re.search(r"(?:KS4_|RemedialWS_)(\d+)_", qs["label"])
                    num = int(m_num.group(1)) if m_num else 0
                    sol_entry = pair.get(num)
                    se_items, se_order = parse_remedial_items(blocks_of(qs), is_te=False)
                    te_items, _ = parse_remedial_items(blocks_of(sol_entry), is_te=True) if sol_entry else ({}, [])
                    parsed_qs = remedial_merge(se_items, te_items, se_order)
                    a_entry = sol_entry
                    doc_extents = extents_of(qs, sol_entry)
                else:
                    parsed_qs = parse_questions_4b(blocks_of(qs))
                    doc_extents = extents_of(qs)
            except Exception as exc:
                parse_errors.append({"source": qs["key"], "error": str(exc)})
                continue

            if not parsed_qs:
                parse_errors.append({"source": qs["key"], "error": "Zero questions extracted"})
                continue

            for q in parsed_qs:
                seg_title = q.get("seg_title") or leaf_title
                seg_idx = register_seg(seg_title)
                sec_key = f"{mod_key}_{seg_idx:02d}"
                node_name = f"{mod_idx:02d}.{seg_idx:02d} {seg_title}"
                orig_qn = q["orig_qnum"]
                raw_stem = "\n".join(q["stem_lines"])
                raw_ans = strip_mark_tokens("\n".join(q.get("ans_lines") or []))
                raw_sol = strip_mark_tokens("\n".join(q.get("sol_lines") or []))
                raw_all = raw_stem + "\n" + raw_ans + "\n" + raw_sol
                has_formula_tok = bool(re.search(r"\[\[(?:EQ_CHECK|CHECK)", raw_all))
                stem_txt, stem_imgs, stem_drw = clean_text_4b(raw_stem)
                if not stem_txt and not stem_imgs:
                    continue
                ans_txt, ans_imgs, ans_drw = clean_text_4b(raw_ans)
                sol_txt, sol_imgs, sol_drw = clean_text_4b(raw_sol)

                figs, path_meta_local = [], {}
                for im in dict.fromkeys(stem_imgs):
                    fd = copy_fig_to_mod_4b(im, mod_fig_dir, extent_px=doc_extents.get(im))
                    if fd:
                        figs.append({"file": fd["file"], "width": fd["width"]}); stats["stem_figs"] += 1
                sol_figs = []
                for im in dict.fromkeys(sol_imgs + ans_imgs):
                    fd = copy_fig_to_mod_4b(im, mod_fig_dir, extent_px=doc_extents.get(im))
                    if fd:
                        sol_figs.append({"file": fd["file"], "width": fd["width"]}); stats["sol_figs"] += 1

                opts = q.get("opts") or {}
                has_4_opts = all(k in opts for k in ("A", "B", "C", "D"))
                qtype, opt_list, opt_figs, correct = "short_answer", None, None, None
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
                        opt_list, opt_figs = [], []
                        for k in ("A", "B", "C", "D"):
                            ot, oimgs, odrw = clean_text_4b(opts[k])
                            of = None
                            if oimgs:
                                fd = copy_fig_to_mod_4b(oimgs[0], mod_fig_dir, extent_px=doc_extents.get(oimgs[0]))
                                if fd:
                                    of = {"file": fd["file"], "width": fd["width"]}; stats["opt_figs"] += 1
                            if odrw and not of:
                                flags.append("VECTOR_DRAWING_CHECK")
                            opt_list.append(ot if (ot or of) else f"Option {k}")
                            opt_figs.append(of)
                        correct = sorted(set(ord(ch) - ord("A") + 1 for ch in ans_letters))
                        if qtype == "single_choice":
                            correct = correct[0]
                    else:
                        flags.append("CHOICE_ALIGNMENT_CHECK")
                        opt_dump = [f"{k}. {clean_text_4b(opts[k])[0]}" for k in ("A", "B", "C", "D")]
                        stem_txt = (stem_txt + "\n" + "\n".join(opt_dump)).strip()
                elif opts:
                    flags.append("CHOICE_ALIGNMENT_CHECK")
                    opt_dump = [f"{k}. {clean_text_4b(opts[k])[0]}" for k in sorted(opts.keys())]
                    stem_txt = (stem_txt + "\n" + "\n".join(opt_dump)).strip()

                if qtype == "short_answer" and not ans_txt:
                    flags.append("NO_SOURCE_ANSWER"); stats["empty_ans"] += 1
                # Gate on figure/graph wording: tip badges ([[DRAWING ~ Example..]]/NF)
                # also set stem_drw but are not figures to recover.
                if (stem_drw or q.get("has_drawing")) and not figs and re.search(
                        r"figure|graph|diagram|coordinate plane|rectangular|sketch|pictur", stem_txt, re.I):
                    flags.append("VECTOR_DRAWING_CHECK"); stats["vector_check"] += 1
                if has_formula_tok:
                    flags.append("FORMULA_CHECK"); stats["formula_check"] += 1

                seg_qseq[seg_title] += 1
                q_seq = seg_qseq[seg_title]
                q_key = qs["key"]
                a_key = a_entry["key"] if a_entry else (sol_entry["key"] if sol_entry else q_key)
                sol_key = sol_entry["key"] if sol_entry else (q_key if sol_txt else None)
                if mod_key == "qb":
                    a_key = sol_entry["key"] if sol_entry else q_key
                    sol_key = a_entry["key"] if a_entry else sol_key
                q_page = base.locate_page(page_idx, q_key, orig_qn, stem_txt, fallback=1) if has_pdf else 1
                a_page = base.locate_page(page_idx, a_key, orig_qn, (ans_txt or stem_txt), fallback=None) if has_pdf else None
                sol_page = base.locate_page(page_idx, sol_key, orig_qn, (sol_txt or ans_txt or stem_txt), fallback=None) if (has_pdf and sol_key) else None
                if has_pdf and a_key == sol_key and sol_page:
                    a_page = sol_page

                cb.add(section_key=sec_key, node_name=node_name, qnum=q_seq, page=q_page or 1, level=1,
                       qtype=qtype, stem=stem_txt, answer=ans_txt, options=opt_list, correct=correct,
                       figure=figs if figs else None,
                       option_figures=opt_figs if (opt_figs and any(opt_figs)) else None,
                       title_num=f"#{q_seq:02d}", flags=sorted(set(flags)), answer_page=a_page,
                       analysis=sol_txt if sol_txt else None,
                       analysis_figure=sol_figs if sol_figs else None)
                it = cb.items[-1]
                it["exercise"]["title"] = f"{mod_full_title} · {seg_title} #{q_seq:02d}"
                for sq in it["exercise"].get("item_list", []):
                    sq["relationTags"] = [{
                        "subject": {"id": 9, "name": "必修数学"},
                        "chapter": [{"name": BOOK_NAME}, {"name": mod_full_title}, {"name": seg_title}],
                        "subject_tag": [{"node_id": 0, "node_name": f"{q_seq:02d}"}],
                    }]
                    stats["subqs"] += 1
                m = it["_meta"]
                m["chapter_name"] = mod_full_title
                m["section_name"] = seg_title
                m["chapter_path"] = f"{BOOK_NAME} > {mod_full_title} > {seg_title}"
                m["page_base"] = mod_page_base
                m["source_key"] = qs["key"]
                if sol_entry:
                    m["solution_key"] = sol_entry["key"]
                if has_pdf:
                    m["total_pages"] = mod_total_pages
                    m["analysis_page"] = sol_page
                    q_e = page_idx["by_key"].get(q_key)
                    a_e = page_idx["by_key"].get(a_key) if a_key else None
                    s_e = page_idx["by_key"].get(sol_key) if sol_key else None
                    if q_e:
                        m["question_doc"] = {"label": os.path.basename(q_e.get("source_docx") or q_e["label"]),
                                             "start_page": int(q_e["start_page"]), "end_page": int(q_e["end_page"])}
                    if a_e:
                        m["answer_doc"] = {"label": os.path.basename(a_e.get("source_docx") or a_e["label"]),
                                           "start_page": int(a_e["start_page"]), "end_page": int(a_e["end_page"])}
                        m["chapter_answer_pages"] = list(range(int(a_e["start_page"]), int(a_e["end_page"]) + 1))
                    if s_e:
                        m["analysis_doc"] = {"label": os.path.basename(s_e.get("source_docx") or s_e["label"]),
                                             "start_page": int(s_e["start_page"]), "end_page": int(s_e["end_page"])}
                if flags:
                    stats["flagged_items"] += 1
                stats["items"] += 1
                stats[f"qtype_{qtype}"] += 1

        if not cb.items:
            continue
        cb.save(label=f"{BOOK_NAME} · {mod_full_title}", update_manifest=False)
        for it in cb.items:
            all_items.append(it)
        chapter_tree.append({
            "name": mod_full_title, "full_name": mod_full_title, "count": len(cb.items), "answer_pages": [],
            "children": [{"name": sn, "count": seg_qseq[sn]} for sn in seg_order],
        })
        chapter_datasets.append({
            "id": f"{BOOK_ID}_{mod_key}",
            "label": f"{BOOK_NAME} · {mod_full_title} ({len(cb.items)}题)",
            "shortLabel": mod_full_title, "count": len(cb.items),
            "itemsUrl": f"/workspaces/{BOOK_ID}/{mod_key}/items.json",
            "pagesBaseUrl": mod_page_base, "totalPages": mod_total_pages,
            "storageKey": f"weixue_review_{BOOK_ID}_{mod_key}_v1",
        })
        print(f"  [MOD] {mod_full_title:42s}: {len(cb.items):4d} items | {len(seg_order):2d} leaves | pdf_pages={mod_total_pages:4d}", flush=True)

    keys = [(it["_meta"]["chapter_name"], it["_meta"]["section_name"], int(it["_meta"]["qnum"])) for it in all_items]
    dups = len(keys) - len(set(keys))
    bad_codes = [f"{ch['name']} > {sec['name']}" for ch in chapter_tree for sec in ch["children"]
                 if re.search(r"\b4B\d\d\b|_S_E|SolQAS|KS4_|RemedialWS", sec["name"])]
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
        "note": "Requires figure visual QA, user catalog confirmation, and review-app sign-off before setting ready_for_sync=True.",
    }
    full_path = os.path.join(WS_DIR, "full_book_items.json")
    with open(full_path, "w", encoding="utf-8") as f:
        json.dump({"build_id": build_id, "book_id": BOOK_ID, "book_name": BOOK_NAME, "subject_id": 9,
                   "subject_name": "必修数学", "pages_base_url": first_page_base,
                   "total_pages": sum(ds["totalPages"] for ds in chapter_datasets),
                   "chapter_tree": chapter_tree, "quality_gate": quality_gate, "items": all_items}, f, ensure_ascii=False, indent=2)
    mcp_path = os.path.join(WS_DIR, "full_book_mcp_import.json")
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump([it["exercise"] for it in all_items], f, ensure_ascii=False, indent=2)

    total_pages_all = sum(ds["totalPages"] for ds in chapter_datasets)
    default_ds = {"id": f"{BOOK_ID}_full", "label": f"{BOOK_NAME} · 全册 ({len(all_items)}题)", "shortLabel": "全册",
                  "count": len(all_items), "itemsUrl": f"/workspaces/{BOOK_ID}/full_book_items.json",
                  "pagesBaseUrl": first_page_base, "totalPages": total_pages_all,
                  "storageKey": f"weixue_review_{BOOK_ID}_full_v1"}
    register_book_manifest(book_id=BOOK_ID, title=BOOK_NAME, source_pdf_rel=cfg["base_dir"],
                           subject_name="必修数学", default_dataset=default_ds, chapter_datasets=chapter_datasets,
                           total_pages=total_pages_all, question_count=len(all_items), subquestion_count=stats["subqs"],
                           figure_count=stats["stem_figs"] + stats["opt_figs"] + stats["sol_figs"],
                           chapter_count=len(chapter_tree), build_id=build_id,
                           series=cfg["series"], category=cfg["category"])
    print("\n=== 4B_TR BUILD SUMMARY ===")
    print(f"Items: {len(all_items)} | Subqs: {stats['subqs']} | Leaves: {sum(len(c['children']) for c in chapter_tree)}")
    print(f"QTypes: single={stats['qtype_single_choice']}, multi={stats['qtype_multiple_choice']}, short={stats['qtype_short_answer']}")
    print(f"Figures: stem={stats['stem_figs']}, opt={stats['opt_figs']}, sol={stats['sol_figs']} | missing={missing_imgs}")
    print(f"Checks: dups={dups} | bad_codes={len(bad_codes)} | parse_errors={len(parse_errors)} | empty_ans={stats['empty_ans']} | vector_check={stats['vector_check']} | formula_check={stats['formula_check']} | flagged_items={stats['flagged_items']}")
    print(f"All PDFs exported: {all_pdfs_ready}")
    if parse_errors:
        print("Parse errors (first 30):")
        for e in parse_errors[:30]:
            print(" ", e)
    if bad_codes:
        print("Bad chapter codes:", bad_codes[:20])


if __name__ == "__main__":
    main()
