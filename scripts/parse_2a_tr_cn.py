# -*- coding: utf-8 -*-
"""
Structured DOCX-Draft Parser for `2A_TR_CN` (教图 创新数学【教师资源 中文版】 2A).

Handles all 13 Chinese modules (290 leaves, 474 unique .docx sources):
  - Authoritative inline `答案：` + `題解：` Sol docs paired per leaf:
      wb (SolQAS), lesson_ws, further_practice, mcq_practice (QAS),
      section_quiz, chapter_test, exam, tsa_ws, dse_ws, dse_mock (Paper 1 T_C)
  - Single-doc inline modules:
      qb (inline), prep_ws (trailing 答案 section)
  - essential_ws (KS2): per-topic Sol doc split into per-worksheet segments
      (`KS2-Axx-` headers) paired 1-to-1 with numbered Q docs + topic Ans doc
  - dse_mock Paper 2 (_S_C paired with _T_C `N.L` entries + Answers_C)

Features:
  - Chinese `答錯回饋：` truncation (zero Wrong Answer Feedback leaks)
  - KaTeX-safe HKD currency escaping, bare `% -> \%`, split sub/superscript merging,
    multiline `\\` -> `aligned`, PUA Symbol/Wingdings glyph normalization
  - Decorative/avatar/QR icon MD5 filtering
  - 3-way page linkage (`question_doc`, `answer_doc`, `analysis_doc`) from each module's
    `page_map.json` + `merged_source.pdf` text-layer probe
  - Logical CSS display widths from `<wp:extent>`
  - Outputs per-module `items.json`, `full_book_items.json`, `full_book_mcp_import.json`,
    and registers `1A_TR_CN` in `workspaces/manifest.json`.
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

BOOK_ID = "2A_TR_CN"
BOOK_NAME = "教图 创新数学【教师资源 中文版】 2A"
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
        if re.match(r"^(?:作業\s*2A|課堂工作紙|延伸訓練|預習工作紙|本節小測|本章測驗|教師例題工作紙|MCQ\s*強化練習|必備技巧工作紙|TSA\s*備試工作紙|DSE\s*備試工作紙|上學期考試|模擬試卷)", lns):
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
            # Strip anchor-only empty [[DRAWING]] at start of line
            txt = re.sub(r"^(?:\[\[DRAWING\]\]\s*)+", "", txt)
            if txt.strip():
                lines.append(txt)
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


RE_MARKER_ONLY = re.compile(r"^\[\[(?:IMG:[^\]]*|DRAWING[^\]]*)\]\]\s*$")
RE_MARKER_QNUM = re.compile(r"^(\[\[(?:IMG:[^\]]*|DRAWING[^\]]*)\]\])\s*(\d+\.(?:\t|\s+).*|[A-D]\.(?:\t|\s+).*|\([a-z]\)(?:\t|\s+).*)$", re.S)
RE_QNUM_LINE = re.compile(r"^\d+\.(?:\t|\s+)")


def preprocess_lines(lines: list[str]) -> list[str]:
    """Apply DOCX preprocessor order:
    0. Split mid-line `[[IMG:...]]N.\t...` / `[[DRAWING...]]N.\t...` so the question
       number starts its own line (marker moved after it, attaching to that stem);
       move standalone marker lines immediately before a question-number line to
       after it (figure belongs to the following question, not the previous sol/stem)
    1. Move floating [[IMG:...]]/[[DRAWING...]] right before `1.\t` to after it
    2. Split two-column `1. ...\t\t2. ...` questions
    3. Fix missing dot after option letter `A\t` -> `A.\t`
    4. Split multi-column option rows `A.\t...\tB.\t...` using non-consuming lookahead
    """
    out = []
    pending_floats = []
    idx = 0
    while idx < len(lines):
        ln = lines[idx]
        idx += 1
        s = ln.strip()
        # 0a. Mid-line marker glued to question number: `[[DRAWING ...]]18.\t...`
        m_pre = RE_MARKER_QNUM.match(s)
        if m_pre:
            out.append(m_pre.group(2))
            out.append(m_pre.group(1))
            continue
        # 0b. Standalone marker immediately before a question-number line -> after it
        if RE_MARKER_ONLY.match(s) and idx < len(lines) and RE_QNUM_LINE.match(lines[idx].strip()):
            out.append(lines[idx])
            out.append(s)
            idx += 1
            continue
        # Check if standalone floating image/drawing before question 1
        if not out and RE_MARKER_ONLY.match(s):
            pending_floats.append(s)
            continue
        if pending_floats and re.match(r"^1\.\s+", s):
            out.append(ln)
            out.extend(pending_floats)
            pending_floats.clear()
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
RE_Q_START = re.compile(r"^(\d+)\.(?:\t|\s+)(.*)$", re.S)
RE_ANS_HDR = re.compile(r"^答案\s*(?:[：:]\s*(.*)|$)", re.S)
RE_SOL_HDR = re.compile(r"^(?:題解|詳解)\s*(?:[：:]\s*(.*)|$)", re.S)
RE_WAF_HDR = re.compile(r"^(?:答錯回饋|錯誤答案回饋|Wrong Answer Feedback)\s*[：:]?", re.I)
RE_OPT_LINE = re.compile(r"^([A-D])\.\s*(.*)$", re.S)
RE_SCORE_ONLY = re.compile(r"^[（(]\s*\d+\s*分\s*[）)]$")
RE_SUB_HDR = re.compile(r"^(?:初階|進階|熱身題|挑戰題|概念測試|小測試|強化練習|甲部|乙部|丙部|A\.\s|B\.\s|C\.\s|作業\s*2A|第\d+\.\d+章|\d+\.\d+\s+\S)")


def _parse_inline_lines(lines: list[str]) -> list[dict]:
    """Core inline Sol parser over pre-loaded draft lines (shared by full docs & KS2 segments)."""
    items = []
    cur = None
    state = "preamble"  # preamble | stem | ans | sol | waf
    preamble_buf = []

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
                if state == "preamble" and re.match(r"^(?:新增的基本能力重點|\d+\.\d)", rest):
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
                }
                state = "stem"
                continue

        if state == "preamble":
            if not re.match(r"^(?:課堂工作紙|延伸訓練|本節小測|本章測驗|作業|小測試|初階|進階|熱身題|挑戰題|BRAVO|必備技巧工作紙|上學期考試|TSA|DSE\s*備試|模擬試卷|初中課題)", s):
                preamble_buf.append(s)
                if len(preamble_buf) > 4:
                    preamble_buf.pop(0)
            continue

        if state == "waf" or cur is None:
            continue

        ma = RE_ANS_HDR.match(s)
        if ma and state in ("stem", "ans"):
            # Duplicate `答案：` (stem fill-blank echo `答案：(a) m = ______` before the real
            # answer block, e.g. TSAWS congruent-triangle items): reset captured blanks.
            if state == "ans" and any("___" in l for l in cur["ans_lines"]):
                cur["ans_lines"] = []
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

        if state == "sol" and re.match(r"^(?:初階|進階|熱身題|挑戰題|概念測試|小測試|甲部|乙部|丙部|作業\s*2A|課堂工作紙|延伸訓練|本節小測|本章測驗|必備技巧工作紙|上學期考試|TSA|DSE\s*備試|模擬試卷)", s):
            continue

        if state == "stem":
            mo = RE_OPT_LINE.match(s)
            if mo:
                # Unlabelled first option (publisher dropped `A.` prefix, e.g. MCQ Ch05 Q1 `±18` then `B. 18`):
                # previous short stem line is really option A (or the missing previous letter).
                _letter = mo.group(1)
                _prev = chr(ord(_letter) - 1) if _letter > "A" else None
                if (
                    _prev
                    and _prev not in cur["options"]
                    and _letter not in cur["options"]
                    and len(cur["stem_lines"]) >= 2
                ):
                    _cand = cur["stem_lines"][-1].strip()
                    if (
                        0 < len(_cand) <= 30
                        and not _cand.startswith("(")
                        and "?" not in _cand
                        and "？" not in _cand
                        and not _cand.endswith("。")
                    ):
                        cur["options"][_prev] = _cand
                        cur["stem_lines"].pop()
                cur["options"][_letter] = mo.group(2).strip()
            else:
                cur["stem_lines"].append(ln)
        elif state == "ans":
            cur["ans_lines"].append(ln)
        elif state == "sol":
            cur["sol_lines"].append(ln)

    flush()
    return items


def parse_inline_sol_doc(doc_key: str) -> tuple[list[dict], dict]:
    """Parse any Chinese authoritative doc with inline `答案：` and `題解：` blocks."""
    raw_lines, extents = load_draft_lines(doc_key)
    lines = preprocess_lines(raw_lines)
    return _parse_inline_lines(lines), extents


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

    # Parse answers map (allow bare `N.` lines e.g. `6.` followed by a table)
    ans_map = {}
    cur_aq = None
    RE_PREP_ANS_Q = re.compile(r"^(\d+)\.(?:\t(.*)|\s+(.*)|$)")
    for ln in a_lines:
        mq = RE_PREP_ANS_Q.match(ln)
        if mq:
            rest_a = (mq.group(2) or mq.group(3) or "").strip()
            cur_aq = int(mq.group(1))
            ans_map[cur_aq] = [rest_a] if rest_a else []
        elif cur_aq is not None and ln.strip():
            ans_map[cur_aq].append(ln.strip())

    for it in items:
        it["ans_lines"] = ans_map.get(it["orig_qnum"], [])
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
    lines = preprocess_lines(raw_lines)
    items = []
    cur = None
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if re.match(r"^(?:教師例題工作紙|香港教育圖書|初中課題|模擬試卷|試卷[一二]|試題答題簿|本試卷|考試時間|考生須知|\(一\)|\(二\)|\(三\)|\(四\)|\(五\)|甲部|乙部|丙部||2A\s*(?:Ch|第|上學期)|TSA\s*備試工作紙|DSE\s*備試工作紙|上學期考試)", s):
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
        nc = norm_code(s)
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
    """Parse DSE Mock Paper 2 S_C paired with T_C `N.L` entries (2A format).

    T_C layout: answer-key lines (`1.D2.B3.C...`) then per-question entries
    `N.L` (letter alone on a line) followed by solution steps, across 甲部/乙部.
    """
    q_items, extents = parse_q_only_doc(q_key)
    t_lines, t_ext = load_draft_lines(t_key)
    extents.update(t_ext)
    ans_map = {}
    sol_map = {}
    cur_q = None
    for ln in preprocess_lines(t_lines):
        s = ln.strip()
        if not s:
            continue
        if s in ("甲部", "乙部") or s.startswith("甲部（") or s.startswith("乙部（"):
            continue
        m_entry = re.match(r"^(\d+)\.([A-D])\s*$", s)
        if m_entry:
            cur_q = int(m_entry.group(1))
            ans_map[cur_q] = [m_entry.group(2)]
            sol_map[cur_q] = []
            continue
        if cur_q is None:
            # Answer-key block before the first entry: `1.D2.B3.C...`
            for mm in re.finditer(r"(\d+)\.([A-D])(?=\d+\.|$)", s):
                ans_map[int(mm.group(1))] = [mm.group(2)]
            continue
        sol_map[cur_q].append(s)
    for it in q_items:
        qn = it["orig_qnum"]
        it["ans_lines"] = ans_map.get(qn, [])
        it["sol_lines"] = sol_map.get(qn, [])
    return q_items, extents


def parse_ks2_topic_segments(sol_key: str) -> list[list[dict]]:
    """Split a KS2 topic Sol doc into per-worksheet item lists on `KS2-Axx-` headers."""
    raw_lines, _ext = load_draft_lines(sol_key)
    lines = preprocess_lines(raw_lines)
    segs_lines: list[list[str]] = []
    cur_lines: list[str] | None = None
    for ln in lines:
        s = ln.strip()
        if re.match(r"^KS2-A\d+-", s):
            if cur_lines is not None:
                segs_lines.append(cur_lines)
            cur_lines = []
            continue
        if cur_lines is not None:
            cur_lines.append(ln)
    if cur_lines is not None:
        segs_lines.append(cur_lines)
    return [_parse_inline_lines(seg) for seg in segs_lines]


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

    # Figure-only MCQ options: 4 [[IMG]]/[[DRAWING]] markers in stem lines are options A-D
    # (e.g. QB Ch02 mc Q6-8 graph-choice items; captured option texts are bare `B.`/`D.` labels).
    opt_fig_markers = None
    if is_mc and len(opt_letters) < 4:
        _seq = []
        for _ln in (raw_item.get("stem_lines") or []):
            for _mm in re.finditer(r"\[\[(?:IMG:[^\]]+|DRAWING[^\]]*)\]\]", _ln):
                _seq.append(_mm.group(0))
        _opt_texts = [clean_text_cn(opts_raw[L])[0].strip() for L in opt_letters]
        if len(_seq) >= 4 and all((t == "" or re.match(r"^[A-D]\.?$", t)) for t in _opt_texts):
            opt_fig_markers = _seq[:4]
            opts_raw = {L: "" for L in ("A", "B", "C", "D")}
            opt_letters = ["A", "B", "C", "D"]
            stem_imgs = []
            stem_drw = False

    ans_raw = "\n".join(raw_item.get("ans_lines") or [])
    ans_txt, ans_imgs, _ = clean_text_cn(ans_raw)
    ans_txt = re.sub(r"\t+(?:\d+[AM](?:\s*\+\s*\d+[AM])?)\s*$", "", ans_txt, flags=re.M).strip()

    # 0. Table answers with sub-labels in first cell (`| (a) | x | ...` or `| | (a) | x | ...`
    #    -> `(a) | x | ...`) so ChapterBuilder can split (a)/(b) table answers (e.g. FP Basic 2.1 Q11-12).
    if not is_mc and re.search(r"(?m)^\([a-z]\)\s", stem_txt):
        ans_txt = re.sub(r"(?m)^\|\s*(?:\|\s*)?[（(]([a-z])[）)]\s*\|\s*", r"(\1) | ", ans_txt)
    # 0b. Stem pipe-table rows keep fullwidth `（a）` cell labels (load_draft_lines guard);
    #     restore ASCII `(a)` inside pipe rows so answer (a)/(b) alignment is detectable
    #     (e.g. PrepWS 3.1 Q8 completion table). Lines still start with `|` -> no false split.
    if not is_mc:
        stem_txt = re.sub(
            r"(?m)^\|[^\n]*",
            lambda m: re.sub(r"（([a-z])）", r"(\1)", m.group(0), count=1),
            stem_txt,
        )
    # 0c. Spurious single `(a)` answer label when stem has no sub-questions
    #     (e.g. PrepWS 2.2 Q1 answer `(a) 聯立二元一次方程` for a plain fill-blank).
    if not is_mc and not re.search(r"(?m)^\([a-z]\)\s", stem_txt):
        _ans_lns = [l for l in ans_txt.split("\n") if l.strip()]
        if len(_ans_lns) == 1 and re.match(r"^\([a-z]\)\s", _ans_lns[0]):
            ans_txt = re.sub(r"^\([a-z]\)\s*", "", ans_txt)

    # Repair publisher sub-label quirks in answers so sub-questions align 1-to-1:
    # 1a. Generic sequential relabel: duplicate label -> next expected letter
    #     (e.g. QB 5.3 Q68 `(a)(a)(c)` -> `(a)(b)(c)`; 1A case duplicate `(b)` -> `(c)`).
    if not is_mc and re.search(r"(?m)^\(a\)\s", stem_txt):
        ans_lns = ans_txt.split("\n")
        seen_labels: list[str] = []
        changed = False
        for i, l in enumerate(ans_lns):
            m_lab = re.match(r"^\(([a-z])\)\s", l)
            if not m_lab:
                continue
            lab = m_lab.group(1)
            if lab in seen_labels:
                # next letter after the maximum seen so far
                nxt_ord = max(ord(c) for c in seen_labels) + 1
                if nxt_ord <= ord("z"):
                    ans_lns[i] = re.sub(r"^\([a-z]\)", f"({chr(nxt_ord)})", l)
                    lab = chr(nxt_ord)
                    changed = True
            seen_labels.append(lab)
        if changed:
            ans_txt = "\n".join(ans_lns)
    # 1b. Duplicate `(b)` -> `(c)` when stem has `(a)`, `(b)`, `(c)` (e.g. QB 5.2 Q17-18)
    if not is_mc and re.search(r"(?m)^\(c\)\s", stem_txt) and not re.search(r"(?m)^\(c\)\s", ans_txt):
        ans_lns = ans_txt.split("\n")
        b_idxs = [i for i, l in enumerate(ans_lns) if re.match(r"^\(b\)\s", l)]
        if len(b_idxs) >= 2:
            ans_lns[b_idxs[-1]] = re.sub(r"^\(b\)", "(c)", ans_lns[b_idxs[-1]])
            ans_txt = "\n".join(ans_lns)
    # 1c. Publisher-omitted proof answers `（答案略去。）` -> `見題解`
    ans_txt = re.sub(r"（答案略去。?）", "見題解", ans_txt)
    # 2. Stem has `(a)` and `(b)`, ans has 2 unlabelled lines (e.g. FurtherPractice 3.4 Q25)
    if not is_mc and re.search(r"(?m)^\(a\)\s", stem_txt) and re.search(r"(?m)^\(b\)\s", stem_txt):
        if ans_txt and not re.search(r"(?m)^\([a-z]\)\s", ans_txt):
            ans_lns = [l for l in ans_txt.split("\n") if l.strip()]
            if len(ans_lns) == 2:
                ans_txt = f"(a) {ans_lns[0]}\n(b) {ans_lns[1]}"
        # 3. `(a)` is a proof (`證明`) so publisher started `答案：` at `(b)`
        elif re.search(r"(?m)^\(b\)\s", ans_txt) and not re.search(r"(?m)^\(a\)\s", ans_txt):
            ans_txt = "(a) 見題解\n" + ans_txt

    sol_raw = "\n".join(raw_item.get("sol_lines") or [])
    sol_txt, sol_imgs, sol_drw = clean_text_cn(sol_raw)
    if not is_mc and re.search(r"(?m)^\([a-z]\)\s", stem_txt):
        sol_txt = re.sub(r"(?m)^\|\s*(?:\|\s*)?[（(]([a-z])[）)]\s*\|\s*", r"(\1) | ", sol_txt)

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
        for _oi, L in enumerate(opt_letters):
            otxt, oimgs, _ = clean_text_cn(opts_raw[L])
            ofigs = []
            for fn in oimgs:
                fo = copy_fig_to_mod(fn, mod_fig_dir, extents.get(fn))
                if fo:
                    ofigs.append(fo)
            if opt_fig_markers:
                _mk = opt_fig_markers[_oi]
                _mimg = re.match(r"\[\[IMG:([^\]]+)\]\]", _mk)
                if _mimg:
                    fo = copy_fig_to_mod(_mimg.group(1), mod_fig_dir, extents.get(_mimg.group(1)))
                    if fo:
                        ofigs.append(fo)
                else:
                    stats["opt_vec_check"] += 1
                    if "OPT_VEC_CHECK" not in flags:
                        flags.append("OPT_VEC_CHECK")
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
    else:
        qtype = "short_answer"
        stats["qtype_short_answer"] += 1

    # 3-way page linkage via merged_source.pdf
    eff_a_key = a_key or sol_key or q_key
    eff_sol_key = sol_key or (q_key if sol_txt else None)
    q_page = base.locate_page(page_idx, q_key, orig_qn, stem_txt, fallback=1) if has_pdf else 1
    a_page = base.locate_page(page_idx, eff_a_key, orig_qn, (ans_txt or stem_txt), fallback=None) if has_pdf else None
    sol_page = base.locate_page(page_idx, eff_sol_key, orig_qn, (sol_txt or ans_txt or stem_txt), fallback=None) if (has_pdf and eff_sol_key) else None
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

        # Helper to find matching Sol doc for a Q doc (2A naming variants)
        def find_sol_for(q_src):
            ql = q_src["label"]
            if mod_key == "wb":
                cands = [ql.replace("WB_2A_", "WB_2A_SolQAS_")]
            elif mod_key == "mcq_practice":
                cands = [ql + "_QAS"]
            else:
                cands = [
                    ql.replace("_S_C", "_Sol_C"),
                    ql + "_Sol",
                    (ql[:-2] + "_Sol_C") if ql.endswith("_C") else ql + "_Sol_C",
                    ql.replace("_C", "_Sol_C"),
                ]
            for cand in cands:
                for s in s_docs:
                    if s["label"] == cand:
                        return s
            return None

        wb_ans_src = a_docs[0] if (mod_key == "wb" and a_docs) else None
        mock_ans_src = a_docs[0] if (mod_key == "dse_mock" and a_docs) else None

        # KS2 (essential_ws): pre-parse per-topic Sol segments + topic Ans/Sol srcs
        ks2_by_topic: dict[str, dict] = {}
        if mod_key == "essential_ws":
            for s_src in s_docs:
                mt = re.search(r"KS2_(A\d+)", s_src["path"])
                topic = mt.group(1) if mt else "?"
                ks2_by_topic.setdefault(topic, {})["sol_src"] = s_src
                ks2_by_topic[topic]["segments"] = parse_ks2_topic_segments(s_src["key"])
                ks2_by_topic[topic]["counter"] = 0
            for a_src in a_docs:
                mt = re.search(r"KS2_(A\d+)", a_src["path"])
                topic = mt.group(1) if mt else "?"
                ks2_by_topic.setdefault(topic, {})["ans_src"] = a_src

        # Iterate over leaf question docs in canonical order
        for s_idx, q_src in enumerate(q_docs, 1):
            leaf_title = q_src["leaf_title"]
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
                    if sol_src:
                        sol_key = sol_src["key"]
                        parsed, extents = parse_inline_sol_doc(sol_src["key"])
                    else:
                        parse_errors.append(f"No sol doc for {q_src['key']}")
                        parsed, extents = parse_q_only_doc(q_src["key"])
                    if wb_ans_src:
                        a_key = wb_ans_src["key"]
                elif mod_key == "qb":
                    sol_key = q_key
                    parsed, extents = parse_inline_sol_doc(q_src["key"])
                elif mod_key == "prep_ws":
                    parsed, extents = parse_prep_ws_doc(q_src["key"])
                elif mod_key == "essential_ws":
                    mt = re.search(r"KS2_(A\d+)", q_src["path"])
                    topic = mt.group(1) if mt else "?"
                    tinfo = ks2_by_topic.get(topic, {})
                    if "segments" not in tinfo:
                        parse_errors.append(f"No KS2 sol segments for topic {topic}")
                        parsed, extents = parse_q_only_doc(q_src["key"])
                    else:
                        seg_idx = tinfo.get("counter", 0)
                        tinfo["counter"] = seg_idx + 1
                        sol_key = tinfo["sol_src"]["key"] if tinfo.get("sol_src") else None
                        a_key = tinfo["ans_src"]["key"] if tinfo.get("ans_src") else None
                        segs = tinfo["segments"]
                        parsed = segs[seg_idx] if seg_idx < len(segs) else []
                        _ql, q_ext = load_draft_lines(q_key)
                        _sl, s_ext = load_draft_lines(sol_key) if sol_key else ([], {})
                        extents = {**q_ext, **s_ext}
                        if not parsed:
                            parse_errors.append(f"KS2 segment missing: topic={topic} idx={seg_idx} segs={len(segs)} q={q_key}")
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
                    q_key=q_key,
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
        if re.search(r"\b2A\b|_S_C|_C\b|SolQAS", sec["name"])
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
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump([it["exercise"] for it in all_items], f, ensure_ascii=False, indent=2)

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

    print("\n=== 2A_TR_CN BUILD SUMMARY ===")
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
