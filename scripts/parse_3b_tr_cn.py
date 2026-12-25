# -*- coding: utf-8 -*-
"""
Structured DOCX-Draft Parser for `3B_TR_CN` (教图 创新数学【教师资源 中文版】 3B).

Adapted from `scripts/parse_2b_tr_cn.py` (Chinese modules) plus 3B-specific
branches from `scripts/parse_3b_tr.py` (English 3B). Handles all 17 modules
(600 leaves, 882 sources):
  - Authoritative inline `答案：` + `題解：` modules (parsed from the Sol/QAS doc,
    which repeats the stem):
      wb (SolQAS), qb (self-contained), lesson_ws (_Sol_C),
      further_practice (_Sol_C), mcq_practice (_QAS),
      section_quiz (_Sol_C), chapter_test (_Sol_C), exam (_Sol_C),
      tsa_ws (_Sol_C), dse_ws (_Sol_C), bridging_senior (_S_Sol_C),
      exam_pack DSE papers (_Sol_C), dse_mock Paper 1 (_T_C)
  - Paired modules:
      prep_ws (inline trailing 答案 section)
      example_ws (per-chapter Ans doc segmented by 教師例題工作紙 X.Y headers)
      dse_ws DSE Pack 2025 (_C paired with _Sol by YYYYPNQNN codes, trailing 答案)
      bridging_senior topic 08 (no _Sol doc exists; Q doc + shared Answer doc)
      tsa_mock (QB 試題簿 from 甲部 + MS 評卷參考 table answers/rubrics)
      essential_ws (per-worksheet leaves; topic Sol/Ans segments by `(n)` headers)
      exam_pack topics 12-16 (Main/Answers/Solution keyed by (sub_code, qnum))
      dse_mock Paper 2 (_S_C paired with _T_C solutions + Answers_C)

Features:
  - Chinese `答錯回饋：` truncation (zero Wrong Answer Feedback leaks),
    `（題解略去。）` -> empty analysis, `公開試參考:` lines dropped from EP solutions
  - KaTeX-safe HKD currency escaping, bare `% -> \%`, split sub/superscript merging,
    multiline `\\` -> `aligned`, PUA Symbol/Wingdings glyph normalization
  - Decorative/avatar/QR icon MD5 filtering
  - 3-way page linkage (`question_doc`, `answer_doc`, `analysis_doc`) from each module's
    `page_map.json` + `merged_source.pdf` text-layer probe
  - Logical CSS display widths from `<wp:extent>`
  - Outputs per-module `items.json`, `full_book_items.json`, `full_book_mcp_import.json`,
    and registers `3B_TR_CN` in `workspaces/manifest.json`.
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

BOOK_ID = "3B_TR_CN"
BOOK_NAME = "教图 创新数学【教师资源 中文版】 3B"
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


# Visually verified decorative/avatar/QR icons (content MD5 prefixes)
DECORATIVE_MD5_BLACKLIST = {
    "31829632bc1b", "101e0f9501f6",  # cartoon girl avatar
    "f0a6ae218fb6", "22ff550d8f75",  # cartoon dad avatar
    "bcfedc93049c", "b486c1b8b1e6",  # cartoon glasses girl avatar
    "ac7d6d53bf71", "76cceb29d661",  # orange exclamation badge
    "750dd028b06c", "4fb2244dce81",  # black pushpin
    "7c3d7a383646", "1f4b7618e757",  # QR video player frame
    "9515edae7470",  # "NF" publisher badge (visual QA 2B_TR_CN exam_01 #19)
}

PUA_MAP = {
    "\uf0b7": "•",
    "\uf0d7": "×",
    "\uf0e8": "⇒",
    "\uf0ae": "→",
    "\uf0b0": "°",
    "\uf0d0": "∠",
    "\uf044": "△",
    "\uf05c": "∴",
    "\uf027": "'",
    "\uf02d": "-",
    "\uf03d": "=",
    "\uf0b4": "×",
    "\uf0b8": "÷",
    "\uf0bb": "≈",
    "\uf040": "≅",
    "\uf05e": "⊥",
    "\uf02f": "/",
    "\uf07e": "∼",
    "\uf0a2": "'",
    "\uf0a7": "■",
    "\uf0a8": "♣",
    "\uf0a9": "♦",
    "\uf0aa": "♥",
    "\uf0ab": "♠",
    "\uf063": "□",
    "\uf0f6": "★",
    "\uf0fc": "✓",
    "\uf0fb": "✗",
    "\uf081": "①",
    "\uf082": "②",
    "\uf083": "③",
    "\uf084": "④",
    "\uf085": "⑤",
    "\uf086": "⑥",
    "\uf087": "⑦",
    "\uf088": "⑧",
    "\uf089": "⑨",
    "\uf08a": "⑩",
    "\uf08c": "①",
    "\uf08d": "②",
    "\uf08e": "③",
    "\uf08f": "④",
    "\uf0be": "—",
    "\uf0c6": "∅",
    "\uf0d1": "∇",
    "\uf031": "1",
    "\uf02e": ".",
    "\u2032": "'",
    "\u2033": "''",
}


def normalize_cn_raw(s: str) -> str:
    if not s:
        return ""
    for k, v in PUA_MAP.items():
        if k in s:
            s = s.replace(k, v)
    # Strip any remaining stray PUA chars to avoid garbled tofu boxes
    s = re.sub(r"[\ue000-\uf8ff]", "", s)
    # Arc notation & left-brace systems from MTEF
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
    # Fix split negative exponents like `y-$^{2}$`
    s = re.sub(r"([A-Za-z0-9)\]])[-–−]\$\^\{([^{}]+)\}\$", r"\1$^{-\2}$", s)
    s = re.sub(r"(?<=[A-Za-z0-9)\]])\s*[-–−]\s*\$\^\{([^{}]+)\}\$", r"$^{-\1}$", s)
    # Merge split subscripts like `a$_{n}$+$_{2}$` or `a$_{n}$ +$_{2}$` -> `a$_{n+2}$`
    while re.search(r"\$_\{([^{}]+)\}\$\s*([+\-–−])\s*\$_\{([^{}]+)\}\$", s):
        s = re.sub(
            r"\$_\{([^{}]+)\}\$\s*([+\-–−])\s*\$_\{([^{}]+)\}\$",
            lambda m: f"$_{{{m.group(1)}{m.group(2).replace('–','-').replace('−','-')}{m.group(3)}}}$",
            s,
        )
    # Merge split superscripts like `y$^{1}$+$^{1}$` -> `y$^{1+1}$`
    while re.search(r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$", s):
        s = re.sub(
            r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$",
            lambda m: f"$^{{{m.group(1)}{m.group(2).replace('–','-').replace('−','-')}{m.group(3)}}}$",
            s,
        )
    return s


def clean_text_cn(s: str) -> tuple[str, list[str], bool]:
    s = normalize_cn_raw(s)
    txt, imgs, has_drw = p1b.clean_text_1b(s)
    # Remove leaked page/doc header lines
    lines = []
    for ln in txt.split("\n"):
        lns = ln.strip()
        if re.match(r"^(?:作業|課堂工作紙|延伸訓練|預習工作紙|本節小測|本章測驗|教師例題工作紙|MCQ強化練習|必備技巧工作紙|TSA 備試工作紙|DSE 備試工作紙|升高中銜接練習)\s*(?:1A|2B|3B)\b", lns):
            continue
        if lns in ("– 試卷完 –", "— 試卷完 —", "– 完 –", "完"):
            continue
        lines.append(ln)
    txt = "\n".join(lines)
    # Final KaTeX safety: ensure no bare `%` inside `$...$` and escape HKD currency outside `$...$`
    def _escape_math_pct(m):
        inner = m.group(1).strip()
        inner = re.sub(r"(?<!\\)%", r"\\%", inner)
        if "\\\\" in inner and "\\begin{" not in inner:
            return f"$$\\begin{{aligned}}{inner}\\end{{aligned}}$$"
        return f"${inner}$"
    # Protect $$...$$ first, then handle single $...$
    parts = re.split(r"(\$\$[\s\S]*?\$\$)", txt)
    out_parts = []
    for idx, part in enumerate(parts):
        if idx % 2 == 1:
            inner = re.sub(r"(?<!\\)%", r"\\%", part[2:-2].strip())
            out_parts.append(f"$${inner}$$")
        else:
            # Escape standalone HKD currency like `$1250`, `$18.5`, `$1 000` when not followed by math closing
            # Do this carefully: first protect valid inline math `$...$` that contains math tokens or is balanced
            sub_parts = re.split(r"((?<!\\)\$[^$\n]+?(?<!\\)\$)", part)
            fixed_subs = []
            for j, sp in enumerate(sub_parts):
                if j % 2 == 1:
                    inner = sp[1:-1]
                    # Check if this accidentally paired two HKD amounts: e.g. `$18.5, $32.4`
                    if re.match(r"^\d+(?:[ ,]\d{3})*(?:\.\d+)?\s*[,，、和及與至到\-\s]", inner):
                        # It's currency, not math! Escape the opening $ and process inner recursively
                        fixed_subs.append("\\$" + inner + "\\$")
                    else:
                        fixed_subs.append(_escape_math_pct(re.match(r"^\$(.*)\$$", sp)))
                else:
                    # Outside math: escape bare `$123` HKD currency
                    sp = re.sub(r"(?<!\\)\$(\d+(?:[ ,]\d{3})*(?:\.\d+)?)", r"\\$\1", sp)
                    fixed_subs.append(sp)
            out_parts.append("".join(fixed_subs))
    txt = "".join(out_parts)
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    return txt, imgs, has_drw


def copy_fig_to_mod(raw_fn: str, mod_fig_dir: str, extent_px=None, overwrite=False):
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
    w_css = None
    if extent_px and isinstance(extent_px, (list, tuple)) and len(extent_px) == 2:
        try:
            w0, h0 = float(extent_px[0]), float(extent_px[1])
            if w0 > 0 and h0 > 0:
                w_scaled = w0 * 1.35
                h_scaled = h0 * 1.35
                if h_scaled > 250.0:
                    w_scaled = w_scaled * (250.0 / h_scaled)
                w_css = int(round(max(84.0, min(440.0, w_scaled))))
        except Exception:
            w_css = None
    return {"url": url, "local_file": dst_fn, "width": w_css}


def load_draft_lines(doc_key: str) -> tuple[list[str], dict]:
    jp = os.path.join(DRAFT_DIR, doc_key + ".json")
    d = json.load(open(jp, encoding="utf-8"))
    extents = d.get("media_extents") or {}
    lines = []
    for b in d.get("blocks", []):
        t = b.get("type")
        if t == "p":
            txt = b.get("text") or ""
            # Some paragraphs carry internal manual line breaks; split them so
            # anchored regexes (`^N.\t`) match at fragment starts. Content is
            # preserved because parsers re-join lines with "\n".
            for frag in txt.split("\n"):
                # Strip anchor-only empty [[DRAWING]] at start of line
                frag = re.sub(r"^(?:\[\[DRAWING\]\]\s*)+", "", frag)
                if frag.strip():
                    lines.append(frag)
        elif t in ("table", "tbl"):
            rows = b.get("rows") or []
            if not rows:
                continue
            # Format table as compact pipe/markdown table lines
            cleaned_rows = []
            for r in rows:
                cells = [re.sub(r"\s+", " ", (c or "").strip()) for c in r]
                if any(cells):
                    cleaned_rows.append(cells)
            if cleaned_rows:
                ncols = max(len(r) for r in cleaned_rows)
                for r_idx, r in enumerate(cleaned_rows):
                    r_pad = r + [""] * (ncols - len(r))
                    row_line = "| " + " | ".join(r_pad) + " |"
                    # Prevent `(a)`..`(d)` inside matching tables from falsely triggering sub-question splits
                    row_line = re.sub(r"\(([a-z])\)", lambda m: f"（{m.group(1)}）", row_line)
                    lines.append(row_line)
                    if r_idx == 0:
                        lines.append("| " + " | ".join(["---"] * ncols) + " |")
    return lines, extents


def preprocess_lines(lines: list[str]) -> list[str]:
    """Apply DOCX preprocessor order:
    1. Move floating [[IMG:...]]/[[DRAWING...]] right before `1.\t` to after it
    2. Split two-column `1. ...\t\t2. ...` questions
    3. Fix missing dot after option letter `A\t` -> `A.\t`
    4. Split multi-column option rows `A.\t...\tB.\t...` using non-consuming lookahead
    """
    out = []
    pending_floats = []
    for ln in lines:
        s = ln.strip()
        # Check if standalone floating image/drawing before question 1
        if not out and re.match(r"^(?:\[\[IMG:[^\]]+\]\]|\[\[DRAWING[^\]]*\]\])$", s):
            pending_floats.append(s)
            continue
        if pending_floats and re.match(r"^1\.\s+", s):
            out.append(ln)
            out.extend(pending_floats)
            pending_floats.clear()
            continue
        # Drawing/image token(s) glued before a question number on the same
        # line, e.g. `[[DRAWING ...]]18.\t...`: move tokens after the Q line
        # so anchored question regexes match and the figure stays in the stem.
        m_pref = re.match(r"^((?:\[\[(?:IMG:[^\]]+|DRAWING[^\]]*)\]\]\s*)+)(\d+\.\s+.*)$", ln, flags=re.S)
        if m_pref:
            out.append(m_pref.group(2))
            out.append(m_pref.group(1).strip())
            continue
        # Split two-column questions on same line: e.g. `1.\tfoo\t\t2.\tbar`
        m2 = re.match(r"^(\d+\.\t.+?)\t{2,}(\d+\.\t.+)$", ln)
        if m2:
            out.append(m2.group(1))
            out.append(m2.group(2))
            continue
        # Split multi-column options: `A.\t104\t\tB.\t538\t\tC.\t716\t\tD.\t1244`
        if re.match(r"^[A-D]\.?\t", s) and re.search(r"\t+[B-D]\.?\t", ln):
            parts = re.split(r"\t+(?=[B-D]\.?\t)", ln)
            for p in parts:
                p = re.sub(r"^([A-D])\t", r"\1.\t", p.strip())
                if p:
                    out.append(p)
            continue
        # Single option missing dot: `A\tfoo`
        if re.match(r"^[A-D]\t", s):
            ln = re.sub(r"^([A-D])\t", r"\1.\t", ln)
        out.append(ln)
    if pending_floats:
        out.extend(pending_floats)
    return out


# ---- Marker Regexes (Chinese) ----
RE_Q_START = re.compile(r"^(\d+)\.(?:\t|\s+)(.*)$")
RE_ANS_HDR = re.compile(r"^答案\s*(?:[：:]\s*(.*)|$)")
RE_SOL_HDR = re.compile(r"^(?:題解|詳解)\s*(?:[：:]\s*(.*)|$)")
RE_WAF_HDR = re.compile(r"^(?:答錯回饋|錯誤答案回饋|Wrong Answer Feedback)\s*[：:]?", re.I)
RE_OPT_LINE = re.compile(r"^([A-D])\.\s*(.*)$")
RE_SCORE_ONLY = re.compile(r"^[（(]\s*\d+\s*分\s*[）)]$")
RE_SUB_HDR = re.compile(r"^(?:初階|進階|熱身題|挑戰題|概念測試|小測試|強化練習|甲部|乙部|丙部|A\.\s|B\.\s|C\.\s|作業\s*(?:1A|2B|3B)|第\d+\.\d+章|\d+\.\d+\s+\S)")


def parse_inline_sol_doc(doc_key: str) -> tuple[list[dict], dict]:
    """Parse any Chinese authoritative doc with inline `答案：` and `題解：` blocks."""
    raw_lines, extents = load_draft_lines(doc_key)
    return parse_inline_sol_lines(raw_lines, extents)


def parse_inline_sol_lines(raw_lines: list[str], extents: dict | None = None) -> tuple[list[dict], dict]:
    """Line-based core of parse_inline_sol_doc (for segmented Essential-Skills docs)."""
    if extents is None:
        extents = {}
    lines = preprocess_lines(raw_lines)
    items = []
    cur = None
    state = "preamble"  # preamble | stem | ans | sol | waf
    preamble_buf = []
    ks_group = -1  # KS2 worksheet group index, incremented on each `KS2-Axx` header

    def flush():
        nonlocal cur
        if cur is not None:
            items.append(cur)
            cur = None

    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if RE_WAF_HDR.match(s):
            state = "waf"
            continue

        if re.match(r"^KS[23]-[A-Z]\d+", s):
            # KS topic Sol docs aggregate many worksheets; header starts a new
            # worksheet group whose questions pair 1:1 with the Q worksheet docs.
            ks_group += 1
            continue

        mq = RE_Q_START.match(ln)
        if mq:
            qnum_cand = int(mq.group(1))
            rest = mq.group(2).strip()
            is_new_q = False
            if state in ("preamble", "sol", "waf"):
                if qnum_cand <= 150:
                    # Inside guided 5-step solution (`1. 金額減少了... 2. 設...`), don't split if cur was a guided stem
                    if state == "sol" and cur is not None and cur.get("is_guided") and qnum_cand <= 6 and cur["sol_lines"]:
                        # Check if this is step 2..5 of the guided solution
                        if qnum_cand > cur.get("last_sol_step", 0) and not rest.endswith("？") and not rest.endswith("?"):
                            cur["last_sol_step"] = qnum_cand
                            cur["sol_lines"].append(ln)
                            continue
                    is_new_q = True
            elif state == "stem":
                # Only split in stem if previous stem looks like a standalone question (has options or score)
                if cur is not None and not cur.get("is_guided") and qnum_cand == cur["orig_qnum"] + 1 and len(cur["stem_lines"]) >= 1:
                    if cur["options"] or any(RE_SCORE_ONLY.match(x.strip()) for x in cur["stem_lines"]):
                        is_new_q = True
            if is_new_q:
                if state == "preamble" and re.match(r"^(?:新增的基本能力重點|續因式分解|無理數與根式|三角學|坐標幾何|三角形的心|集中趨勢的度量|相似三角形|整數指數律|三角形與多邊形|面積和體積|統計圖)", rest):
                    continue
                flush()
                is_guided = any("完成以下步驟" in x for x in preamble_buf[-3:])
                stem_init = (preamble_buf[-2:] if is_guided else []) + ([f"{qnum_cand}.\t{rest}" if is_guided else rest] if rest else [])
                preamble_buf.clear()
                cur = {
                    "orig_qnum": qnum_cand,
                    "stem_lines": stem_init,
                    "options": {},
                    "ans_lines": [],
                    "sol_lines": [],
                    "is_guided": is_guided,
                    "last_sol_step": 1 if is_guided else 0,
                    "ks_group": ks_group,
                }
                state = "stem"
                continue

        if state == "preamble":
            if not re.match(r"^(?:課堂工作紙|延伸訓練|本節小測|本章測驗|作業|小測試|初階|進階|熱身題|挑戰題|BRAVO)", s):
                preamble_buf.append(s)
                if len(preamble_buf) > 4:
                    preamble_buf.pop(0)
            continue

        if state == "waf" or cur is None:
            continue

        ma = RE_ANS_HDR.match(s)
        if ma and state in ("stem", "ans"):
            state = "ans"
            if ma.group(1) and ma.group(1).strip():
                cur["ans_lines"].append(ma.group(1).strip())
            continue
        ms = RE_SOL_HDR.match(s)
        if ms and state in ("stem", "ans"):
            state = "sol"
            if ms.group(1) and ms.group(1).strip():
                cur["sol_lines"].append(ms.group(1).strip())
            continue

        if state == "sol" and re.match(r"^(?:初階|進階|熱身題|挑戰題|概念測試|小測試|即時訓練|甲部|乙部|丙部|作業\s*(?:1A|2B|3B)|課堂工作紙|延伸訓練|本節小測|本章測驗)", s):
            continue

        if state == "sol" and re.match(r"^\(\d+\)$", s):
            # Standalone mark-total lines in DSE Mock Paper 1 solutions, e.g. `(3)`
            continue

        if state == "stem":
            mo = RE_OPT_LINE.match(s)
            if mo:
                cur["options"][mo.group(1)] = mo.group(2).strip()
            else:
                cur["stem_lines"].append(ln)
        elif state == "ans":
            cur["ans_lines"].append(ln)
        elif state == "sol":
            cur["sol_lines"].append(ln)

    flush()
    return items, extents


def parse_prep_ws_doc(doc_key: str) -> tuple[list[dict], dict]:
    """Parse PreparationWS: questions before standalone `答案` line, answers after."""
    raw_lines, extents = load_draft_lines(doc_key)
    lines = preprocess_lines(raw_lines)
    q_lines = []
    a_lines = []
    in_ans = False
    for ln in lines:
        s = ln.strip()
        if re.match(r"^答案\s*[：:]?$", s):
            in_ans = True
            continue
        if in_ans:
            a_lines.append(ln)
        else:
            q_lines.append(ln)

    items = []
    cur = None
    for ln in q_lines:
        s = ln.strip()
        if not s:
            continue
        if re.match(r"^(?:嘗試以下|觀看以下|課前|回答下列問題|完|BRAVO|預習工作紙|\d+\.\d+\s)", s):
            continue
        mq = RE_Q_START.match(ln)
        if mq:
            if cur:
                items.append(cur)
            cur = {
                "orig_qnum": int(mq.group(1)),
                "stem_lines": [mq.group(2).strip()] if mq.group(2).strip() else [],
                "options": {},
                "ans_lines": [],
                "sol_lines": [],
            }
            continue
        if cur is None:
            continue
        mo = RE_OPT_LINE.match(s)
        if mo:
            cur["options"][mo.group(1)] = mo.group(2).strip()
        else:
            cur["stem_lines"].append(ln)
    if cur:
        items.append(cur)

    # Parse answers map
    ans_map = {}
    cur_aq = None
    for ln in a_lines:
        mq = RE_Q_START.match(ln)
        if mq:
            cur_aq = int(mq.group(1))
            ans_map[cur_aq] = [mq.group(2).strip()] if mq.group(2).strip() else []
        elif cur_aq is not None and ln.strip():
            ans_map[cur_aq].append(ln.strip())

    for it in items:
        it["ans_lines"] = ans_map.get(it["orig_qnum"], [])
        if not it["ans_lines"]:
            # Publisher omits answers for proof/construction/drawing tasks in
            # PrepWS (cf. QB 9.6 `（答案略去。）`); keep the convention explicit
            # rather than emitting a blank answer.
            it["ans_lines"] = ["（答案略去。）"]
    return items, extents


def parse_example_ws_ans(doc_key: str) -> dict[str, dict[int, list[str]]]:
    """Parse `C_1A_ChXX_ExampleWS_Ans` -> { '1.1': {1: [...], 2: [...]}, ... }."""
    raw_lines, _ = load_draft_lines(doc_key)
    lines = preprocess_lines(raw_lines)
    by_sec = collections.defaultdict(dict)
    cur_sec = None
    cur_q = None
    for ln in lines:
        s = ln.strip()
        ms = re.search(r"教師例題工作紙\s*(\d+\.\d+)", s)
        if ms:
            cur_sec = ms.group(1)
            cur_q = None
            continue
        if cur_sec is None:
            continue
        mq = RE_Q_START.match(ln)
        if mq:
            cur_q = int(mq.group(1))
            by_sec[cur_sec][cur_q] = [mq.group(2).strip()] if mq.group(2).strip() else []
        elif cur_q is not None and s:
            by_sec[cur_sec][cur_q].append(s)
    return by_sec


def parse_q_only_doc(doc_key: str) -> tuple[list[dict], dict]:
    """Parse a pure question worksheet (ExampleWS, TSA Pack Q, DSE Mock Paper 2 S)."""
    raw_lines, extents = load_draft_lines(doc_key)
    return parse_q_only_lines(raw_lines, extents)


def parse_q_only_lines(raw_lines: list[str], extents: dict | None = None) -> tuple[list[dict], dict]:
    """Line-based core of parse_q_only_doc."""
    if extents is None:
        extents = {}
    lines = preprocess_lines(raw_lines)
    # Merge lone `29.` number-only lines with the following stem line
    merged = []
    _i = 0
    while _i < len(lines):
        if re.fullmatch(r"\d{1,3}\.", lines[_i].strip()) and _i + 1 < len(lines):
            merged.append(lines[_i].strip() + "\t" + lines[_i + 1].strip())
            _i += 2
        else:
            merged.append(lines[_i])
            _i += 1
    lines = merged
    items = []
    cur = None
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if re.match(r"^(?:教師例題工作紙|香港教育圖書|初中課題|模擬試卷|試卷[一二]|試題答題簿|本試卷|考試時間|考生須知|\(一\)|\(二\)|\(三\)|\(四\)|\(五\)|甲部|乙部|丙部||(?:1A|2B|3B)\s*Ch)", s):
            continue
        mq = RE_Q_START.match(ln)
        if mq:
            if cur:
                items.append(cur)
            cur = {
                "orig_qnum": int(mq.group(1)),
                "stem_lines": [mq.group(2).strip()] if mq.group(2).strip() else [],
                "options": {},
                "ans_lines": [],
                "sol_lines": [],
            }
            continue
        if cur is None:
            continue
        mo = RE_OPT_LINE.match(s)
        if mo:
            cur["options"][mo.group(1)] = mo.group(2).strip()
        else:
            cur["stem_lines"].append(ln)
    if cur:
        items.append(cur)
    return items, extents


def parse_tsa_pack_set(q_key: str, a_key: str, s_key: str) -> tuple[list[dict], dict]:
    """Parse TSA Pack Q/A/S set. Questions reset at 1. per sub-topic in Q, A, S in identical order."""
    q_items, extents = parse_q_only_doc(q_key)

    # Parse A doc sequentially (splitting on every `N.\t`)
    a_lines, _ = load_draft_lines(a_key)
    a_seq = []
    cur_a = None
    for ln in preprocess_lines(a_lines):
        s = ln.strip()
        if re.match(r"^[A-Z]+\d+-\d+", s):
            continue
        mq = RE_Q_START.match(ln)
        if mq:
            if cur_a is not None:
                a_seq.append(cur_a)
            cur_a = [mq.group(2).strip()] if mq.group(2).strip() else []
        elif cur_a is not None and s:
            cur_a.append(s)
    if cur_a is not None:
        a_seq.append(cur_a)

    # Parse S doc sequentially
    s_lines, s_ext = load_draft_lines(s_key)
    extents.update(s_ext)
    s_seq = []
    cur_s = None
    for ln in preprocess_lines(s_lines):
        s = ln.strip()
        if re.match(r"^[A-Z]+\d+-\d+", s):
            continue
        mq = RE_Q_START.match(ln)
        if mq:
            if cur_s is not None:
                s_seq.append(cur_s)
            cur_s = [mq.group(2).strip()] if mq.group(2).strip() else []
        elif cur_s is not None and s:
            cur_s.append(s)
    if cur_s is not None:
        s_seq.append(cur_s)

    for i, it in enumerate(q_items):
        if i < len(a_seq):
            it["ans_lines"] = a_seq[i]
        if i < len(s_seq):
            it["sol_lines"] = s_seq[i]
    return q_items, extents


def parse_dse_pack_pair(q_key: str, s_key: str) -> tuple[list[dict], dict]:
    """Parse DSE Pack Q (with trailing 答案 by YYYYPNQNN) + Sol (by YYYYPNQNN)."""
    raw_lines, extents = load_draft_lines(q_key)
    lines = preprocess_lines(raw_lines)
    q_items = []
    ans_map = {}
    in_ans = False
    cur_code = ""
    cur = None
    cur_aq = None

    def norm_code(s: str) -> str:
        m = re.search(r"(\d{4})\s*試卷([一二])\s*Q0?(\d+)", s)
        if m:
            pno = "1" if m.group(2) == "一" else "2"
            return f"{m.group(1)}P{pno}Q{int(m.group(3))}"
        m2 = re.match(r"^(\d{4}P\d+Q)0?(\d+)$", s.strip())
        if m2:
            return f"{m2.group(1)}{int(m2.group(2))}"
        return ""

    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if re.match(r"^答案\s*[：:]?$", s):
            if cur:
                q_items.append(cur)
                cur = None
            in_ans = True
            cur_code = ""
            continue
        nc = norm_code(s)
        if nc:
            if cur:
                q_items.append(cur)
                cur = None
            cur_code = nc
            cur_aq = None
            continue
        if not in_ans:
            mq = RE_Q_START.match(ln)
            if mq:
                if cur:
                    q_items.append(cur)
                cur = {
                    "sub_code": cur_code,
                    "orig_qnum": int(mq.group(1)),
                    "stem_lines": [mq.group(2).strip()] if mq.group(2).strip() else [],
                    "options": {},
                    "ans_lines": [],
                    "sol_lines": [],
                }
                continue
            if cur is None:
                continue
            mo = RE_OPT_LINE.match(s)
            if mo:
                cur["options"][mo.group(1)] = mo.group(2).strip()
            else:
                cur["stem_lines"].append(ln)
        else:
            mq = RE_Q_START.match(ln)
            if mq:
                cur_aq = (cur_code, int(mq.group(1)))
                ans_map[cur_aq] = [mq.group(2).strip()] if mq.group(2).strip() else []
            elif cur_aq is not None:
                ans_map[cur_aq].append(s)
    if cur:
        q_items.append(cur)

    # Parse Sol
    s_lines, s_ext = load_draft_lines(s_key)
    extents.update(s_ext)
    sol_map = {}
    cur_code = ""
    cur_sq = None
    for ln in preprocess_lines(s_lines):
        s = ln.strip()
        # Only standalone code lines switch sections; item lines like
        # `1.\t參考 HKDSE 2012 試卷一 Q03` must start a new solution entry.
        nc = norm_code(s) if re.fullmatch(r"(?:\d{4}P[12]Q0?\d+|HKDSE\s*\d{4}\s*試卷[一二]\s*Q0?\d+|3B\s*\d{2})", s) else ""
        if nc:
            cur_code = nc
            cur_sq = None
            continue
        mq = RE_Q_START.match(ln)
        if mq and cur_code:
            cur_sq = (cur_code, int(mq.group(1)))
            sol_map[cur_sq] = [mq.group(2).strip()] if mq.group(2).strip() else []
        elif cur_sq is not None and s:
            sol_map[cur_sq].append(s)

    for it in q_items:
        k = (it["sub_code"], it["orig_qnum"])
        it["ans_lines"] = ans_map.get(k, [])
        it["sol_lines"] = sol_map.get(k, [])
    return q_items, extents


def parse_dse_mock_p2(q_key: str, t_key: str) -> tuple[list[dict], dict]:
    """Parse DSE Mock Paper 2 S_C paired with Paper 2 T_C (answer + solution after 甲部)."""
    q_items, extents = parse_q_only_doc(q_key)
    t_lines, t_ext = load_draft_lines(t_key)
    extents.update(t_ext)
    ans_map = {}
    sol_map = {}
    in_body = False
    cur_q = None
    for ln in preprocess_lines(t_lines):
        s = ln.strip()
        if s.startswith("甲部"):
            in_body = True
            continue
        if not in_body:
            continue
        if s.startswith("乙部"):
            continue
        mq = RE_Q_START.match(ln)
        if mq:
            cur_q = int(mq.group(1))
            rest = mq.group(2).strip()
            ans_map[cur_q] = [rest] if rest else []
            sol_map[cur_q] = []
        elif cur_q is not None and s:
            sol_map[cur_q].append(s)
    for it in q_items:
        it["ans_lines"] = ans_map.get(it["orig_qnum"], [])
        it["sol_lines"] = sol_map.get(it["orig_qnum"], [])
    return q_items, extents


# ---- 3B-specific paired parsers (essential_ws / bridging topic08 / tsa_mock / exam_pack) ----

def essential_parse_cn(label: str):
    m = re.match(r"^KS3_ESWS_(.+?)(?:(\d+)|_Ans|_Sol)_C$", label)
    if not m:
        return None, None
    return m.group(1), (int(m.group(2)) if m.group(2) else None)


def _segment_essential_lines(lines: list[str], is_sol_doc: bool) -> dict[int, list[str]]:
    """Segment a topic Ans/Sol doc by worksheet-number headers.

    Sol headers: `KS3-J13-01(a)-1\\t\\t代數分式 (1)` (trailing `(n)` = worksheet no).
    Ans headers: bare titles `代數分式 (1)`.
    """
    segments: dict[int, list[str]] = {}
    cur_ws = None
    for ln in lines:
        s = ln.strip()
        ws_no = None
        if is_sol_doc:
            if s.startswith("KS3-"):
                m = re.search(r"\((\d+)\)\s*$", s)
                if m and len(s) < 90:
                    ws_no = int(m.group(1))
        else:
            m = re.fullmatch(r"[\u4e00-\u9fff][\u4e00-\u9fff、， ]*\(\d+\)", s)
            if m:
                ws_no = int(re.search(r"\((\d+)\)$", s).group(1))
        if ws_no is not None:
            cur_ws = ws_no
            segments.setdefault(cur_ws, [])
            continue
        if cur_ws is not None:
            segments[cur_ws].append(ln)
    return segments


def _parse_essential_ans_segment(lines: list[str]) -> dict[int, list[str]]:
    """Ans segment -> {qnum: ans_lines}; answers pack several `N.\\t...\\tN.\\t...` per line."""
    out: dict[int, list[str]] = {}
    cur_q = None
    for ln in lines:
        frags = re.split(r"\t+(?=\d+\.\t)", ln)
        for frag in frags:
            frag = frag.strip()
            if not frag:
                continue
            mq = RE_Q_START.match(frag)
            if mq:
                cur_q = int(mq.group(1))
                out[cur_q] = [mq.group(2).strip()] if mq.group(2).strip() else []
            elif cur_q is not None:
                out[cur_q].append(frag)
    return {k: [x for x in v if x] for k, v in out.items()}


def build_essential_maps_cn(sol_entry, ans_entry):
    """Return ({ws: {qnum: (ans_lines, sol_lines)}}, {ws: {qnum: ans_lines}})."""
    sol_by_ws: dict[int, dict[int, tuple[list[str], list[str]]]] = {}
    ans_by_ws: dict[int, dict[int, list[str]]] = {}
    if sol_entry:
        raw_lines, _ = load_draft_lines(sol_entry["key"])
        for ws_no, seg in _segment_essential_lines(raw_lines, is_sol_doc=True).items():
            parsed, _ = parse_inline_sol_lines(seg, {})
            sol_by_ws[ws_no] = {
                q["orig_qnum"]: (q.get("ans_lines") or [], q.get("sol_lines") or []) for q in parsed
            }
    if ans_entry:
        raw_lines, _ = load_draft_lines(ans_entry["key"])
        for ws_no, seg in _segment_essential_lines(raw_lines, is_sol_doc=False).items():
            ans_by_ws[ws_no] = _parse_essential_ans_segment(seg)
    return sol_by_ws, ans_by_ws


def parse_essential_q_doc(q_key: str, seg_sol: dict, seg_ans: dict) -> tuple[list[dict], dict]:
    """Essential Q worksheet: real questions start at `即時訓練` (earlier 典型問題 /
    解題關鍵 sections carry their own numbered text that would hijack numbering)."""
    raw_lines, extents = load_draft_lines(q_key)
    lines = preprocess_lines(raw_lines)
    for i, ln in enumerate(lines):
        if ln.strip().startswith("即時訓練"):
            lines = lines[i:]
            break
    parsed, extents2 = parse_q_only_lines(lines, extents)
    extents.update(extents2)
    qnums = [q["orig_qnum"] for q in parsed]
    use_map = len(qnums) == len(set(qnums)) and all(qn in seg_sol or qn in seg_ans for qn in qnums)
    sol_items = list(seg_sol.items())
    for idx, q in enumerate(parsed):
        if use_map:
            a_lines, s_lines = seg_sol.get(q["orig_qnum"], ([], []))
        elif idx < len(sol_items):
            a_lines, s_lines = sol_items[idx][1]
        else:
            a_lines, s_lines = ([], [])
        ans_lines = list(a_lines) if a_lines else list(seg_ans.get(q["orig_qnum"], []))
        if not ans_lines and not use_map and idx + 1 in seg_ans:
            ans_lines = list(seg_ans.get(idx + 1, []))
        q["ans_lines"] = ans_lines
        q["sol_lines"] = list(s_lines)
    return parsed, extents


def parse_bridging_answer_doc(doc_key: str) -> dict[int, dict[int, list[str]]]:
    """Shared BridgingSenior Answer doc -> {topic: {qnum: ans_lines}}.

    Topic headers look like `1.\\t整數指數律`; answers pack two per line
    (`21.\\tB\\t\\t\\t22.\\tA`) which preprocess_lines splits into fragments.
    """
    raw_lines, _ = load_draft_lines(doc_key)
    lines = [ln for ln in preprocess_lines(raw_lines) if ln.strip()]
    by_topic: dict[int, dict[int, list[str]]] = collections.defaultdict(dict)
    cur_topic = None
    cur_q = None
    for ln in lines:
        s = ln.strip()
        m_topic = re.match(r"^(\d{1,2})\.\s+[\u4e00-\u9fff]", s)
        if m_topic and len(s) < 40 and not re.match(r"^\d+\.\t", ln):
            cur_topic = int(m_topic.group(1))
            cur_q = None
            continue
        if cur_topic is None:
            continue
        mq = RE_Q_START.match(ln)
        if mq:
            cur_q = int(mq.group(1))
            by_topic[cur_topic][cur_q] = [mq.group(2).strip()] if mq.group(2).strip() else []
        elif cur_q is not None and s and not re.match(r"^(?:即時訓練|習題)", s):
            by_topic[cur_topic][cur_q].append(s)
    return {t: {q: [x for x in v if x.strip()] for q, v in qs.items()} for t, qs in by_topic.items()}


def _split_ms_parts(txt: str) -> list[str]:
    """TSA MS cell packing `（a） … （b） …` parts -> one `(x) …` line per part."""
    if not re.search(r"（[b-e]）", txt):
        return [txt]
    out = []
    for part in re.split(r"(?=（[a-e]）)", txt):
        part = part.strip()
        if not part:
            continue
        m = re.match(r"^（([a-e])）\s*(.*)$", part)
        if m:
            body = m.group(2).strip() or "（評卷參考的答案為圖像，詳見解析文件原頁。）"
            out.append(f"({m.group(1)}) {body}")
        else:
            out.append(part)
    return out


def parse_tsa_mock_set(qb_key: str, ms_key: str) -> tuple[list[dict], dict]:
    """TSA Mock: questions from QB (from 甲部 onwards, continuous 1..N);
    answers/rubrics from MS 評卷參考 tables keyed by 題號."""
    raw_lines, extents = load_draft_lines(qb_key)
    lines = preprocess_lines(raw_lines)
    start = 0
    for i, ln in enumerate(lines):
        if ln.strip().startswith("甲部"):
            start = i
            break
    parsed, ext2 = parse_q_only_lines(lines[start:], extents)
    extents.update(ext2)

    ms_lines, ms_ext = load_draft_lines(ms_key)
    extents.update(ms_ext)
    ans_map: dict[int, list[str]] = {}
    sol_map: dict[int, list[str]] = collections.defaultdict(list)
    cur_q = None
    orphan: list[str] = []

    def _cells(line: str):
        s = line.strip()
        if not s.startswith("|"):
            return None
        return [c.strip() for c in s.strip("|").split("|")]

    for ln in ms_lines:
        cells = _cells(ln)
        if cells is None:
            continue
        if not cells or cells[0] == "題號" or all(set(c) <= set("- ") for c in cells if c):
            continue
        c0 = cells[0] if len(cells) > 0 else ""
        c1 = cells[1] if len(cells) > 1 else ""
        m_qn = re.match(r"^(\d+)\.?$", c0)
        if m_qn:
            new_q = int(m_qn.group(1))
            if orphan and new_q not in ans_map:
                sol_map[new_q].extend(orphan)
                orphan = []
            cur_q = new_q
            if c1:
                ans_map[cur_q] = _split_ms_parts(c1)
                if cur_q >= 41:
                    sol_map[cur_q].append(c1)
            else:
                ans_map.setdefault(cur_q, [])
        elif c1:
            if c1.startswith("評分標準") or re.match(r"^\(\d\)\s*(正確證明|證明)", c1):
                continue
            if cur_q is not None and (cur_q in ans_map or sol_map.get(cur_q)):
                # Continuation rubric/proof row belonging to the current question
                # (only when it is not a pre-header orphan for the next question).
                sol_map[cur_q].append(c1)
            else:
                orphan.append(c1)
    for it in parsed:
        qn = it["orig_qnum"]
        if qn in ans_map:
            a_txt = ans_map[qn]
            if qn >= 41 and a_txt and "∴" in a_txt[0]:
                it["ans_lines"] = [a_txt[0].split("∴")[-1].strip()]
            else:
                it["ans_lines"] = list(a_txt)
        if not it.get("ans_lines"):
            # Publisher MS answer cell is blank for drawing/completion tasks
            # (answer rendered as a figure, not extractable text).
            it["ans_lines"] = ["（評卷參考的答案為圖像，詳見解析文件原頁。）"]
        s_lines = sol_map.get(qn, [])
        # For part-C items the MS answer cell itself holds the worked solution;
        # avoid duplicating it verbatim as both answer and analysis.
        if qn >= 41 and s_lines and it.get("ans_lines") and s_lines[0] in it["ans_lines"]:
            it["sol_lines"] = list(s_lines)
        else:
            it["sol_lines"] = list(s_lines)
    return parsed, extents


_EP_SUB_RE_CN = re.compile(r"^(\d{1,2}[A-G])(?:\s|　)+(?=[\u4e00-\u9fffA-Z])")
_EP_TYPE_HDrs = ("多項選擇題", "結構式問題", "模仿題", "額外解釋題或乙部題目", "必備小幫手", "扼要概念", "乙部焦點技巧", "公開試立體圖片")


def _ep_clean_sol(txt: str) -> str:
    lines = []
    for ln in (txt or "").splitlines():
        if re.match(r"^(?:答錯回饋|錯誤答案回饋|Wrong\s+Answer\s+Feedback)\s*[：:]?", ln.strip(), re.I):
            break
        if "（題解略去" in ln or "(題解略去" in ln:
            continue
        if re.match(r"^公開試參考\s*[：:]", ln.strip()):
            continue
        lines.append(ln)
    return "\n".join(lines).strip()


def _merge_lone_qnum_lines(lines: list[str]) -> list[str]:
    out = []
    i = 0
    while i < len(lines):
        if re.fullmatch(r"\d{1,3}\.", lines[i].strip()) and i + 1 < len(lines):
            out.append(lines[i].strip() + "\t" + lines[i + 1].strip())
            i += 2
        else:
            out.append(lines[i])
            i += 1
    return out


def _ep_body_start(lines: list[str]) -> int:
    """ExamPack docs open with a TOC listing every sub_code, then 必備小幫手
    knowledge boxes with their own numbered lists, then the body restarts the
    first sub_code. Body start = first repeated sub_code header; if no repeat
    (Answers/Solution docs), start at the first sub header."""
    seen = set()
    first_sub_idx = 0
    for i, ln in enumerate(lines):
        m = _EP_SUB_RE_CN.match(ln.strip())
        if not m:
            continue
        if first_sub_idx == 0:
            first_sub_idx = i
        if m.group(1) in seen:
            return i
        seen.add(m.group(1))
    return first_sub_idx


def parse_ep_main_lines(lines: list[str]) -> list[dict]:
    """ExamPack Main doc -> items keyed by (sub_code, orig_qnum) via returned sub_code field."""
    lines = _merge_lone_qnum_lines(preprocess_lines(lines))
    lines = lines[_ep_body_start(lines):]
    items = []
    cur = None
    cur_sub = "ROOT"
    last_q = 0
    in_front = True

    def flush():
        nonlocal cur
        if cur and cur["stem_lines"]:
            items.append(cur)
        cur = None

    skip_kc = False
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if re.fullmatch(r"(?:必備小幫手|計算機程式|扼要概念|乙部焦點技巧)", s):
            flush()
            skip_kc = True
            continue
        m_sub = _EP_SUB_RE_CN.match(s)
        if m_sub:
            flush()
            cur_sub = m_sub.group(1)
            last_q = 0
            in_front = False
            skip_kc = False
            continue
        if in_front or skip_kc:
            continue
        if s.startswith(_EP_TYPE_HDrs) or re.match(r"^計算機程式", s):
            continue
        if re.match(r"^公開試參考\s*[：:]", s):
            continue
        if s.startswith("|"):
            if cur is not None and "輸入及執行程式" not in s and "刪除程式" not in s:
                cur["stem_lines"].append(s)
            continue
        mq = RE_Q_START.match(ln)
        if mq:
            qn = int(mq.group(1))
            if (cur is None and qn == 1) or (last_q + 1 <= qn <= last_q + 5) or (cur is not None and qn == 1 and last_q >= 3):
                flush()
                last_q = qn
                cur = {
                    "orig_qnum": qn,
                    "sub_code": cur_sub,
                    "stem_lines": [mq.group(2).strip()] if mq.group(2).strip() else [],
                    "options": {},
                    "ans_lines": [],
                    "sol_lines": [],
                }
                continue
        if cur is None:
            continue
        mo = RE_OPT_LINE.match(s)
        if mo:
            cur["options"][mo.group(1)] = mo.group(2).strip()
        else:
            cur["stem_lines"].append(ln)
    flush()
    return items


def parse_ep_map_lines(lines: list[str]) -> dict[tuple[str, int], str]:
    """ExamPack Answers/Solution doc -> {(sub_code, qnum): text} (WAF truncated by caller clean)."""
    lines = preprocess_lines(lines)
    lines = lines[_ep_body_start(lines):]
    out: dict[tuple[str, int], str] = {}
    cur_sub = "ROOT"
    cur_q = None
    buf: list[str] = []
    waf = False

    def flush():
        nonlocal cur_q, buf
        if cur_q is not None and buf:
            out[(cur_sub, cur_q)] = "\n".join(buf).strip()
        cur_q = None
        buf = []

    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if re.match(r"^(?:答錯回饋|錯誤答案回饋|Wrong\s+Answer\s+Feedback)\s*[：:]?", s, re.I):
            waf = True
            continue
        m_sub = _EP_SUB_RE_CN.match(s)
        if m_sub:
            if waf:
                waf = False
            flush()
            cur_sub = m_sub.group(1)
            continue
        mq = RE_Q_START.match(ln)
        if mq:
            qn = int(mq.group(1))
            if cur_q is None or qn == 1 or (1 <= qn <= cur_q + 5):
                flush()
                cur_q = qn
                buf = [mq.group(2).strip()] if mq.group(2).strip() else []
                waf = False
                continue
        if cur_q is not None and not waf:
            buf.append(ln)
    flush()
    return out


def build_page_index(mod: str) -> tuple[dict, int, str]:
    mdir = os.path.join(WS_DIR, mod)
    pmap_path = os.path.join(mdir, "page_map.json")
    page_base = f"/workspaces/{BOOK_ID}/{mod}/pages_3x"
    if not os.path.exists(pmap_path):
        return {}, 0, page_base
    pm = json.load(open(pmap_path, encoding="utf-8"))
    entries = pm.get("entries") or pm.get("docs") or []
    by_label = {}
    for e in entries:
        lbl = e.get("label") or os.path.splitext(os.path.basename(e.get("path", "")))[0]
        by_label[lbl] = {
            "label": lbl,
            "start_page": int(e.get("start_page") or 1),
            "end_page": int(e.get("end_page") or 1),
        }
    return by_label, int(pm.get("total_pages") or 0), page_base


def build_cn_pdf_pages(mod_key: str) -> dict[int, str]:
    import fitz
    pp = os.path.join(WS_DIR, mod_key, "merged_source.pdf")
    if not os.path.exists(pp):
        return {}
    out = {}
    doc = fitz.open(pp)
    try:
        for i, pg in enumerate(doc, 1):
            out[i] = re.sub(r"\s+", " ", pg.get_text("text") or "")
    finally:
        doc.close()
    return out


def locate_page_cn(
    page_idx: dict | None,
    cn_pages: dict[int, str],
    entry_key: str | None,
    orig_qn: int,
    text_hint: str,
    fallback: int | None = None,
) -> int | None:
    if not page_idx or not entry_key:
        return fallback
    e = page_idx["by_key"].get(entry_key)
    if not e:
        return fallback
    start_p, end_p = int(e["start_page"]), int(e["end_page"])
    if start_p == end_p:
        return start_p
    clean_hint = re.sub(r"\$[^$]*\$", " ", text_hint or "")
    cjk_phrases = [p for p in re.findall(r"[\u4e00-\u9fff]{3,8}", clean_hint) if p not in ("下列各數", "求下列各", "下列何者", "試解釋你")]
    cjk_bigrams = []
    for run in re.findall(r"[\u4e00-\u9fff]{2,}", clean_hint):
        for i in range(len(run) - 1):
            cjk_bigrams.append(run[i : i + 2])
    ascii_toks = re.findall(r"[A-Za-z0-9]{2,}", clean_hint)
    q_pat = re.compile(rf"(?:^|\s){orig_qn}\.(?:\s|$)")

    best_p = None
    best_score = -1.0
    for pno in range(start_p, end_p + 1):
        ptxt = cn_pages.get(pno, "")
        if not ptxt:
            continue
        score = 0.0
        if q_pat.search(ptxt):
            score += 4.0
        for ph in cjk_phrases[:6]:
            if ph in ptxt:
                score += 5.0
        if cjk_bigrams:
            hits = sum(1 for bg in cjk_bigrams[:18] if bg in ptxt)
            score += (hits / min(18, len(cjk_bigrams))) * 6.0
        if ascii_toks:
            ahits = sum(1 for tk in ascii_toks[:8] if tk in ptxt)
            score += (ahits / min(8, len(ascii_toks))) * 3.0
        if score > best_score:
            best_score = score
            best_p = pno
    if best_p is not None and best_score >= 4.0:
        return best_p
    return start_p


def emit_item(
    cb: ChapterBuilder,
    mod_idx: int,
    s_idx: int,
    mod_key: str,
    mod_full_title: str,
    leaf_title: str,
    q_seq: int,
    raw_item: dict,
    extents: dict,
    mod_fig_dir: str,
    mod_page_base: str,
    mod_total_pages: int,
    has_pdf: bool,
    page_idx: dict | None,
    cn_pages: dict[int, str],
    q_key: str,
    a_key: str | None,
    sol_key: str | None,
    stats: dict,
):
    sec_key = f"{mod_key}_{s_idx:02d}"
    node_name = f"{mod_idx:02d}.{s_idx:02d} {leaf_title}"
    orig_qn = int(raw_item.get("orig_qnum") or q_seq)

    stem_raw = "\n".join(raw_item.get("stem_lines") or [])
    stem_txt, stem_imgs, stem_drw = clean_text_cn(stem_raw)
    # Prevent inline `圖 (a)` / `圖 (b)` from falsely triggering sub-question splitting in ChapterBuilder
    stem_txt = re.sub(r"圖\s*\(([a-d])\)", lambda m: f"圖（{m.group(1)}）", stem_txt)

    # Options
    opts_raw = raw_item.get("options") or {}
    opt_letters = [L for L in ("A", "B", "C", "D") if L in opts_raw]
    is_mc = len(opt_letters) >= 2

    ans_raw = "\n".join(raw_item.get("ans_lines") or [])
    ans_txt, ans_imgs, _ = clean_text_cn(ans_raw)
    ans_txt = re.sub(r"\t+(?:\d+[AM](?:\s*\+\s*\d+[AM])?)\s*$", "", ans_txt, flags=re.M).strip()

    # Repair publisher sub-label quirks in answers so sub-questions align 1-to-1:
    # 1. Duplicate `(b)` -> `(c)` when stem has `(a)`, `(b)`, `(c)` (e.g. QB 5.2 Q17-18)
    if not is_mc and re.search(r"(?m)^\(c\)\s", stem_txt) and not re.search(r"(?m)^\(c\)\s", ans_txt):
        ans_lns = ans_txt.split("\n")
        b_idxs = [i for i, l in enumerate(ans_lns) if re.match(r"^\(b\)\s", l)]
        if len(b_idxs) >= 2:
            ans_lns[b_idxs[-1]] = re.sub(r"^\(b\)", "(c)", ans_lns[b_idxs[-1]])
            ans_txt = "\n".join(ans_lns)
    # 2. Stem has `(a)` and `(b)`, ans has 2 unlabelled lines (e.g. FurtherPractice 3.4 Q25)
    if not is_mc and re.search(r"(?m)^\(a\)\s", stem_txt) and re.search(r"(?m)^\(b\)\s", stem_txt):
        if ans_txt and not re.search(r"(?m)^\([a-z]\)\s", ans_txt):
            ans_lns = [l for l in ans_txt.split("\n") if l.strip()]
            if len(ans_lns) == 2:
                ans_txt = f"(a) {ans_lns[0]}\n(b) {ans_lns[1]}"
        # 3. `(a)` is a proof (`證明`) so publisher started `答案：` at `(b)`
        elif re.search(r"(?m)^\(b\)\s", ans_txt) and not re.search(r"(?m)^\(a\)\s", ans_txt):
            ans_txt = "(a) 見題解\n" + ans_txt
    # 4. Inline sub-labels packed on one answer line: `(a) ... (b) ...` -> split
    #    so ChapterBuilder sub-question alignment fills every part.
    if not is_mc and re.search(r"(?m)^\([a-z]\)\s", stem_txt):
        ans_txt = re.sub(r"(?<=[^\n])\s+(?=\([a-z]\)\s)", "\n", ans_txt)

    sol_raw = "\n".join(raw_item.get("sol_lines") or [])
    sol_txt, sol_imgs, sol_drw = clean_text_cn(sol_raw)

    # Copy figures
    stem_fig_objs = []
    for fn in stem_imgs:
        fo = copy_fig_to_mod(fn, mod_fig_dir, extents.get(fn))
        if fo:
            stem_fig_objs.append(fo)
    stats["stem_figs"] += len(stem_fig_objs)

    sol_fig_objs = []
    for fn in sol_imgs + ans_imgs:
        fo = copy_fig_to_mod(fn, mod_fig_dir, extents.get(fn))
        if fo:
            sol_fig_objs.append(fo)
    stats["sol_figs"] += len(sol_fig_objs)

    flags = []
    if stem_drw and not stem_fig_objs:
        flags.append("VECTOR_DRAWING_CHECK")
        stats["vector_check"] += 1
    if "[[EQ_CHECK]]" in stem_txt or "[[EQ_CHECK]]" in ans_txt or "[[EQ_CHECK]]" in sol_txt:
        flags.append("FORMULA_CHECK")
        stats["formula_check"] += 1
    if not ans_txt:
        stats["empty_ans"] += 1

    # Figure list format for ChapterBuilder
    figs_arg = [
        {"file": f["local_file"], "width": f["width"]} if f["width"] else f["local_file"]
        for f in stem_fig_objs
    ] or None
    sol_figs_arg = [
        {"file": f["local_file"], "width": f["width"]} if f["width"] else f["local_file"]
        for f in sol_fig_objs
    ] or None

    opt_list = None
    opt_figs = None
    correct = None

    if is_mc:
        opt_list = []
        opt_figs = []
        for L in opt_letters:
            otxt, oimgs, _ = clean_text_cn(opts_raw[L])
            ofigs = []
            for fn in oimgs:
                fo = copy_fig_to_mod(fn, mod_fig_dir, extents.get(fn))
                if fo:
                    ofigs.append(fo)
            stats["opt_figs"] += len(ofigs)
            opt_list.append(otxt)
            if ofigs:
                opt_figs.append(
                    {"file": ofigs[0]["local_file"], "width": ofigs[0]["width"]}
                    if ofigs[0]["width"]
                    else ofigs[0]["local_file"]
                )
            else:
                opt_figs.append(None)

        letters_found = re.findall(r"\b([A-D])\b", ans_txt.upper())
        if not letters_found and re.match(r"^[A-D](?:\s*[,，、/]\s*[A-D])*$", ans_txt.strip().upper()):
            letters_found = re.findall(r"[A-D]", ans_txt.upper())
        seen_l = []
        for ch in letters_found:
            if ch in opt_letters and ch not in seen_l:
                seen_l.append(ch)

        multi_cue = bool(re.search(r"多於一個答案|多個答案|all that apply", stem_txt))
        if len(seen_l) >= 2 or (multi_cue and len(seen_l) >= 1):
            qtype = "multiple_choice"
            correct = [opt_letters.index(ch) + 1 for ch in seen_l]
            stats["qtype_multiple_choice"] += 1
        elif len(seen_l) == 1:
            qtype = "single_choice"
            correct = opt_letters.index(seen_l[0]) + 1
            stats["qtype_single_choice"] += 1
        else:
            qtype = "single_choice"
            correct = 1
            stats["qtype_single_choice"] += 1
            flags.append("CHOICE_ALIGNMENT_CHECK")
            stats["choice_alignment_check"] += 1
    else:
        qtype = "short_answer"
        stats["qtype_short_answer"] += 1

    # 3-way page linkage via merged_source.pdf
    eff_a_key = a_key or sol_key or q_key
    eff_sol_key = sol_key or (q_key if sol_txt else None)
    q_page = locate_page_cn(page_idx, cn_pages, q_key, orig_qn, stem_txt, fallback=1) if has_pdf else 1
    a_page = locate_page_cn(page_idx, cn_pages, eff_a_key, orig_qn, (ans_txt or stem_txt), fallback=None) if has_pdf else None
    sol_page = locate_page_cn(page_idx, cn_pages, eff_sol_key, orig_qn, (sol_txt or ans_txt or stem_txt), fallback=None) if (has_pdf and eff_sol_key) else None
    if has_pdf and eff_a_key == eff_sol_key and sol_page:
        a_page = sol_page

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
        figure=figs_arg,
        option_figures=opt_figs if (opt_figs and any(opt_figs)) else None,
        title_num=f"#{q_seq:02d}",
        flags=sorted(set(flags)),
        answer_page=a_page,
        analysis=sol_txt if sol_txt else None,
        analysis_figure=sol_figs_arg,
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
    m["chapter_name"] = mod_full_title
    m["section_name"] = leaf_title
    m["chapter_path"] = f"{BOOK_NAME} > {mod_full_title} > {leaf_title}"
    m["page_base"] = mod_page_base
    m["source_key"] = q_key
    if sol_key:
        m["solution_key"] = sol_key
    if has_pdf and page_idx:
        m["total_pages"] = mod_total_pages
        m["analysis_page"] = sol_page
        q_e = page_idx["by_key"].get(q_key)
        a_e = page_idx["by_key"].get(eff_a_key) if eff_a_key else None
        s_e = page_idx["by_key"].get(eff_sol_key) if eff_sol_key else None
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



def main():
    cfg = json.load(open(MANIFEST_PATH, encoding="utf-8"))
    sources = cfg["sources"]
    mod_order = cfg["meta"]["module_order"]
    mod_titles = cfg["meta"]["module_titles"]
    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    by_mod = collections.defaultdict(list)
    for s in sources:
        by_mod[s["module"]].append(s)

    stats = collections.Counter()
    all_items = []
    chapter_tree = []
    chapter_datasets = []
    parse_errors = []
    first_page_base = f"/workspaces/{BOOK_ID}/wb/pages_3x"

    for mod_idx, mod_key in enumerate(mod_order, 1):
        mod_full_title = mod_titles[mod_key]
        mod_sources = by_mod[mod_key]
        mod_dir = os.path.join(WS_DIR, mod_key)
        mod_fig_dir = os.path.join(mod_dir, "figures")
        os.makedirs(mod_fig_dir, exist_ok=True)
        mod_page_base = f"/workspaces/{BOOK_ID}/{mod_key}/pages_3x"
        page_idx = base.build_mod_page_index(mod_key)
        cn_pages = build_cn_pdf_pages(mod_key) if page_idx else {}
        mod_total_pages = int(page_idx["total_pages"]) if page_idx else 0
        has_pdf = bool(page_idx and mod_total_pages > 0)

        cb = ChapterBuilder(
            ch_num=mod_idx,
            ch_title=mod_full_title,
            ws_sub=mod_key,
            book_prefix=BOOK_ID,
            book_name=BOOK_NAME,
            source_pdf=os.path.join(mod_dir, "merged_source.pdf"),
        )
        cb.page_base = mod_page_base
        cb.fig_url_prefix = f"/workspaces/{BOOK_ID}/{mod_key}/figures"

        # Group sources by role/leaf for clean pairing
        q_docs = [s for s in mod_sources if s["role"] == "question"]
        s_docs = [s for s in mod_sources if s["role"] == "solution"]
        a_docs = [s for s in mod_sources if s["role"] == "answer"]

        # Helper to find matching Sol doc for a Q doc (3B_CN normalized pair keys)
        def _norm_pair(label: str) -> str:
            x = label
            for _ in range(3):
                x2 = re.sub(r"_(?:S_Sol_C|Sol_C|S_C|Sol|QAS|C)$", "", x)
                if x2 == x:
                    break
                x = x2
            return x

        _sol_by_norm = {}
        for _s in s_docs:
            _sol_by_norm.setdefault(_norm_pair(_s["label"]), _s)

        def find_sol_for(q_src):
            ql = q_src["label"]
            if mod_key == "wb":
                if "RevMC" in ql:
                    return next((x for x in s_docs if "SolQAS_RevisionTest" in x["label"]), None)
                _m = re.search(r"Ch0?(\d+)", ql, re.I)
                _ch = int(_m.group(1)) if _m else 0
                return next(
                    (x for x in s_docs if "SolQAS" in x["label"] and re.search(rf"Ch{_ch:02d}(?=_|$)", x["label"])),
                    None,
                )
            return _sol_by_norm.get(_norm_pair(ql))

        # Pre-parse ExampleWS answers by chapter
        ex_ans_by_ch = {}
        if mod_key == "example_ws":
            for a in a_docs:
                m = re.search(r"Ch0?(\d+)", a["label"])
                if m:
                    ex_ans_by_ch[int(m.group(1))] = (a, parse_example_ws_ans(a["key"]))

        wb_ans_src = a_docs[0] if (mod_key == "wb" and a_docs) else None
        mock_ans_src = a_docs[0] if (mod_key == "dse_mock" and a_docs) else None

        # 3B_CN pre-parses: bridging shared Answer doc + essential topic maps
        bridging_ans_by_topic = {}
        if mod_key == "bridging_senior" and a_docs:
            try:
                bridging_ans_by_topic = parse_bridging_answer_doc(a_docs[0]["key"])
            except Exception as exc:
                parse_errors.append(f"bridging answer doc parse failed: {exc}")
        essential_sol_by_slug = {}
        essential_ans_by_slug = {}
        essential_maps_cache: dict[str, tuple] = {}
        if mod_key == "essential_ws":
            for _s in mod_sources:
                _slug, _num = essential_parse_cn(_s["label"])
                if _s["role"] == "solution" and _slug:
                    essential_sol_by_slug[_slug] = _s
                elif _s["role"] == "answer" and _slug:
                    essential_ans_by_slug[_slug] = _s

        def essential_maps(slug: str):
            if slug not in essential_maps_cache:
                essential_maps_cache[slug] = build_essential_maps_cn(
                    essential_sol_by_slug.get(slug), essential_ans_by_slug.get(slug)
                )
            return essential_maps_cache[slug]

        # Iterate over leaf units in canonical order. KS2 worksheets share one
        # leaf per topic (many Q docs -> one topic Sol doc); other modules are
        # one Q doc per leaf.
        if mod_key == "ks2_ws":
            leaf_units = []
            for _qs in q_docs:
                if _qs["leaf_title"] not in [u["leaf_title"] for u in leaf_units]:
                    leaf_units.append({
                        "leaf_title": _qs["leaf_title"],
                        "q_docs": [x for x in q_docs if x["leaf_title"] == _qs["leaf_title"]],
                    })
        else:
            leaf_units = [{"leaf_title": qs["leaf_title"], "q_docs": [qs]} for qs in q_docs]

        for s_idx, unit in enumerate(leaf_units, 1):
            q_src = unit["q_docs"][0]
            leaf_title = unit["leaf_title"]
            if not leaf_title:
                continue
            q_key = q_src["key"]
            a_key = None
            sol_key = None
            parsed = []
            extents = {}

            try:
                if mod_key in ("wb", "lesson_ws", "further_practice", "mcq_practice", "section_quiz", "chapter_test", "exam", "tsa_ws", "dse_ws"):
                    sol_src = find_sol_for(q_src)
                    if sol_src and mod_key == "dse_ws" and "_DSE_Pack" in q_src["label"]:
                        sol_key = sol_src["key"]
                        parsed, extents = parse_dse_pack_pair(q_src["key"], sol_src["key"])
                        for _it in parsed:
                            _sl = _it.get("sol_lines") or []
                            if _sl and re.match(r"^參考\s*HKDSE", _sl[0].strip()):
                                _it["sol_lines"] = _sl[1:]
                    elif sol_src:
                        sol_key = sol_src["key"]
                        parsed, extents = parse_inline_sol_doc(sol_src["key"])
                    else:
                        parse_errors.append(f"No sol doc for {q_src['key']}")
                        parsed, extents = parse_q_only_doc(q_src["key"])
                    if wb_ans_src:
                        a_key = wb_ans_src["key"]
                elif mod_key == "bridging_senior":
                    if a_docs:
                        a_key = a_docs[0]["key"]
                    sol_src = find_sol_for(q_src)
                    if sol_src:
                        sol_key = sol_src["key"]
                        parsed, extents = parse_inline_sol_doc(sol_src["key"])
                    else:
                        # Topic 08 has no _Sol doc in the CN pack: Q doc (authoritative
                        # stems) + shared Answer doc answers by (topic, qnum).
                        parsed, extents = parse_q_only_doc(q_src["key"])
                        _m08 = re.search(r"_(\d{2})_", q_src["label"])
                        _topic8 = int(_m08.group(1)) if _m08 else 8
                        _ans8 = bridging_ans_by_topic.get(_topic8, {})
                        _seq8 = [_ans8[k] for k in sorted(_ans8.keys())]
                        for _i8, _it8 in enumerate(parsed):
                            _al = _ans8.get(_it8["orig_qnum"])
                            if _al is None and _i8 < len(_seq8):
                                _al = _seq8[_i8]
                            _it8["ans_lines"] = list(_al or [])
                        parse_errors.append(f"Bridging topic {_topic8} parsed from Q+Answer docs (no _Sol doc exists): {q_src['key']}")
                elif mod_key == "tsa_mock":
                    _yr = re.search(r"_(\d{4})_", q_src["label"])
                    _yr_s = _yr.group(1) if _yr else ""
                    ms_src = next((x for x in s_docs if _yr_s in x["label"]), None)
                    ab_src = next((x for x in a_docs if _yr_s in x["label"]), None)
                    if ab_src:
                        a_key = ab_src["key"]
                    if ms_src:
                        sol_key = ms_src["key"]
                        parsed, extents = parse_tsa_mock_set(q_src["key"], ms_src["key"])
                    else:
                        parse_errors.append(f"No TSA MS doc for {q_src['key']}")
                        parsed, extents = parse_q_only_doc(q_src["key"])
                elif mod_key == "essential_ws":
                    _slug, _ws_no = essential_parse_cn(q_src["label"])
                    _sol_by_ws, _ans_by_ws = essential_maps(_slug or "")
                    _seg_sol = _sol_by_ws.get(_ws_no or -1, {})
                    _seg_ans = _ans_by_ws.get(_ws_no or -1, {})
                    if essential_sol_by_slug.get(_slug):
                        sol_key = essential_sol_by_slug[_slug]["key"]
                    if essential_ans_by_slug.get(_slug):
                        a_key = essential_ans_by_slug[_slug]["key"]
                    parsed, extents = parse_essential_q_doc(q_src["key"], _seg_sol, _seg_ans)
                elif mod_key == "exam_pack":
                    if re.match(r"^DSE\d{4}_Paper", q_src["label"], re.I):
                        sol_src = find_sol_for(q_src)
                        if sol_src:
                            sol_key = sol_src["key"]
                            parsed, extents = parse_inline_sol_doc(sol_src["key"])
                        else:
                            parsed, extents = parse_q_only_doc(q_src["key"])
                    else:
                        _prefix = re.match(r"^(\d{2})_", q_src["label"]).group(1)
                        ans_src = next((x for x in a_docs if x["label"].startswith(_prefix + "_")), None)
                        sol_src = next((x for x in s_docs if x["label"].startswith(_prefix + "_")), None)
                        if ans_src:
                            a_key = ans_src["key"]
                        if sol_src:
                            sol_key = sol_src["key"]
                        _raw_lines, extents = load_draft_lines(q_src["key"])
                        parsed = parse_ep_main_lines(_raw_lines)
                        _ep_ans = {}
                        _ep_sol = {}
                        if ans_src:
                            _alines, _aext = load_draft_lines(ans_src["key"])
                            extents.update(_aext)
                            _ep_ans = parse_ep_map_lines(_alines)
                        if sol_src:
                            _slines, _sext = load_draft_lines(sol_src["key"])
                            extents.update(_sext)
                            _ep_sol = parse_ep_map_lines(_slines)
                        for _it in parsed:
                            _ek = (_it.get("sub_code", "ROOT"), _it["orig_qnum"])
                            _it["ans_lines"] = [_ep_ans[_ek]] if _ep_ans.get(_ek) else []
                            _stxt = _ep_clean_sol(_ep_sol.get(_ek, ""))
                            _it["sol_lines"] = [_stxt] if _stxt else []
                            if not _it["ans_lines"] and _stxt and len(_it.get("options") or {}) >= 4:
                                _cand = [ln.strip() for ln in _stxt.splitlines() if ln.strip()
                                         and not re.match(r"^公開試參考\s*[：:]", ln.strip())]
                                if _cand and re.fullmatch(r"[A-D]", _cand[0]):
                                    _it["ans_lines"] = [_cand[0]]
                elif mod_key == "qb":
                    sol_key = q_key
                    parsed, extents = parse_inline_sol_doc(q_src["key"])
                elif mod_key == "prep_ws":
                    parsed, extents = parse_prep_ws_doc(q_src["key"])
                elif mod_key == "example_ws":
                    parsed, extents = parse_q_only_doc(q_src["key"])
                    m = re.search(r"Ch0?(\d+)_(\d+)_ExampleWS", q_src["label"])
                    if m:
                        ch_i = int(m.group(1))
                        sec_str = f"{ch_i}.{int(m.group(2))}"
                        if ch_i in ex_ans_by_ch:
                            a_src, ans_by_sec = ex_ans_by_ch[ch_i]
                            a_key = a_src["key"]
                            sec_ans = ans_by_sec.get(sec_str, {})
                            direct_hits = sum(1 for it in parsed if it["orig_qnum"] in sec_ans)
                            if direct_hits == 0 and len(sec_ans) == len(parsed) and len(parsed) > 0:
                                ordered_ans = [sec_ans[k] for k in sorted(sec_ans.keys())]
                                for it, al in zip(parsed, ordered_ans):
                                    it["ans_lines"] = al
                            else:
                                for it in parsed:
                                    it["ans_lines"] = sec_ans.get(it["orig_qnum"], [])
                elif mod_key == "tsa_pack":
                    code_prefix = q_src["label"][:-2]
                    a_src = next((x for x in a_docs if x["label"] == code_prefix + "_A"), None)
                    s_src = next((x for x in s_docs if x["label"] == code_prefix + "_S"), None)
                    a_key = a_src["key"] if a_src else None
                    sol_key = s_src["key"] if s_src else None
                    parsed, extents = parse_tsa_pack_set(q_src["key"], a_src["key"], s_src["key"])
                elif mod_key == "dse_pack":
                    sol_src = find_sol_for(q_src)
                    sol_key = sol_src["key"] if sol_src else None
                    parsed, extents = parse_dse_pack_pair(q_src["key"], sol_src["key"])
                elif mod_key == "ks2_ws":
                    sol_src = next((x for x in s_docs if x["leaf_title"] == leaf_title), None)
                    ans_src = next((x for x in a_docs if x["leaf_title"] == leaf_title), None)
                    if ans_src:
                        a_key = ans_src["key"]
                    if sol_src:
                        sol_key = sol_src["key"]
                        parsed, extents = parse_inline_sol_doc(sol_src["key"])
                    else:
                        parse_errors.append(f"No KS2 sol doc for leaf {leaf_title}")
                    # Pair Sol worksheet groups 1:1 (in order) with worksheet Q docs
                    _groups = sorted(set(it.get("ks_group", 0) for it in parsed))
                    _pair = {}
                    for _gi, _g in enumerate(_groups):
                        if _gi < len(unit["q_docs"]):
                            _pair[_g] = unit["q_docs"][_gi]["key"]
                    for _it in parsed:
                        _it["_q_key_override"] = _pair.get(_it.get("ks_group", 0), q_key)
                    if len(_groups) != len(unit["q_docs"]):
                        parse_errors.append(
                            f"KS2 group mismatch {leaf_title}: sol_groups={len(_groups)} q_docs={len(unit['q_docs'])}"
                        )
                elif mod_key == "dse_mock":
                    if mock_ans_src:
                        a_key = mock_ans_src["key"]
                    is_p1 = "paper1" in q_src["label"].lower()
                    sol_src = next((x for x in s_docs if ("paper1" in x["label"].lower()) == is_p1), None)
                    sol_key = sol_src["key"] if sol_src else None
                    if is_p1:
                        parsed, extents = parse_inline_sol_doc(sol_src["key"])
                    else:
                        parsed, extents = parse_dse_mock_p2(q_src["key"], sol_src["key"])
            except Exception as exc:
                parse_errors.append(f"{q_src['key']}: {exc}")
                continue

            if not parsed:
                parse_errors.append(f"0 questions parsed from {q_src['key']}")
                continue

            for seq_i, raw_it in enumerate(parsed, 1):
                emit_item(
                    cb=cb,
                    mod_idx=mod_idx,
                    s_idx=s_idx,
                    mod_key=mod_key,
                    mod_full_title=mod_full_title,
                    leaf_title=leaf_title,
                    q_seq=seq_i,
                    raw_item=raw_it,
                    extents=extents,
                    mod_fig_dir=mod_fig_dir,
                    mod_page_base=mod_page_base,
                    mod_total_pages=mod_total_pages,
                    has_pdf=has_pdf,
                    page_idx=page_idx,
                    cn_pages=cn_pages,
                    q_key=raw_it.get("_q_key_override", q_key),
                    a_key=a_key,
                    sol_key=sol_key,
                    stats=stats,
                )

        cb.save(label=f"{BOOK_NAME} · {mod_full_title}", update_manifest=False)
        all_items.extend(cb.items)

        sec_order = []
        sec_counts = collections.Counter()
        for it in cb.items:
            sn = it["_meta"]["section_name"]
            if sn not in sec_counts:
                sec_order.append(sn)
            sec_counts[sn] += 1

        chapter_tree.append({
            "name": mod_full_title,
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
        print(f"  [MOD] {mod_full_title:24s}: {len(cb.items):4d} items | {len(sec_order):2d} leaves | pdf_pages={mod_total_pages:4d}", flush=True)

    # Check invariants
    keys = [(it["_meta"]["chapter_name"], it["_meta"]["section_name"], int(it["_meta"]["qnum"])) for it in all_items]
    dups = len(keys) - len(set(keys))
    bad_codes = [
        f"{ch['name']} > {sec['name']}"
        for ch in chapter_tree
        for sec in ch["children"]
        if re.search(r"\b3B\b|_S_C|SolQAS", sec["name"])
    ]
    missing_imgs = 0
    for it in all_items:
        stack = [it["exercise"]]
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
        "vector_drawing_checks": stats["vector_check"],
        "formula_checks": stats["formula_check"],
    }

    full_path = os.path.join(WS_DIR, "full_book_items.json")
    full_payload = {
        "build_id": build_id,
        "book_id": BOOK_ID,
        "book_name": BOOK_NAME,
        "chapter_version": BOOK_NAME,
        "subject_id": 9,
        "subject_name": "必修数学",
        "pages_base_url": first_page_base,
        "total_pages": sum(ds["totalPages"] for ds in chapter_datasets),
        "chapter_tree": chapter_tree,
        "quality_gate": quality_gate,
        "items": all_items,
    }
    with open(full_path, "w", encoding="utf-8") as f:
        json.dump(full_payload, f, ensure_ascii=False, indent=2)

    mcp_path = os.path.join(WS_DIR, "full_book_mcp_import.json")
    mcp_payload = {
        "schema_target": "weixue-question-bank-线上 / question_import_submit",
        "subject": {"id": 9, "name": "必修数学"},
        "chapter_version": BOOK_NAME,
        "chapter_tree": chapter_tree,
        "summary": {
            "total_items": len(all_items),
            "total_sub_questions": sum(len(it["exercise"]["item_list"]) for it in all_items),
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
    }
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump(mcp_payload, f, ensure_ascii=False, indent=2)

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

    print("\n=== 3B_TR_CN BUILD SUMMARY ===")
    print(f"Items: {len(all_items)} | Subqs: {stats['subqs']} | Leaves: {sum(len(c['children']) for c in chapter_tree)}")
    print(f"QTypes: single={stats['qtype_single_choice']}, multi={stats['qtype_multiple_choice']}, short={stats['qtype_short_answer']}")
    print(f"Figures: stem={stats['stem_figs']}, opt={stats['opt_figs']}, sol={stats['sol_figs']} | missing={missing_imgs}")
    print(f"Checks: dups={dups} | bad_codes={len(bad_codes)} | parse_errors={len(parse_errors)} | empty_ans={stats['empty_ans']} | vector_check={stats['vector_check']} | formula_check={stats['formula_check']}")
    print(f"All PDFs exported: {all_pdfs_ready}")
    if parse_errors:
        print("Parse errors:")
        for e in parse_errors[:25]:
            print(" ", e)
    if bad_codes:
        print("Bad chapter codes:", bad_codes)


if __name__ == "__main__":
    main()
