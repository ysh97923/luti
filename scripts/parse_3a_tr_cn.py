# -*- coding: utf-8 -*-
"""
Structured DOCX-Draft Parser for `3A_TR_CN` (教图 创新数学【教师资源 中文版】 3A).

Handles all 18 Chinese modules (531 leaves, 776 unique .docx sources):
  - Authoritative inline `答案：` + `題解：` modules (parsed from the Sol/QAS doc,
    which repeats the stem):
      wb (SolQAS), qb (self-contained), lesson_ws (_Sol_C),
      further_practice (_Sol_C), mcq_practice (_QAS),
      section_quiz (_Sol_C), chapter_test (_Sol_C), exam (_Sol_C / _C_Sol),
      tsa_ws (_Sol_C), dse_ws (_Sol_C), dse_papers (_Sol_C), dse_mock Paper 1 (_T_C)
  - Paired modules:
      prep_ws (inline trailing 答案 section)
      example_ws (Q-only + per-chapter Ans doc by section)
      ks3_ws (topic _Sol_C authoritative, split by `KS3-... (<n>)` worksheet
              headers; leaf per numbered worksheet, paired with Q + Ans docs)
      exam_pack (應試萬用套 Main stems paired by (sub_code, qnum) with
                 Answers_C final answers + Solution_C worked steps)
      tsa_mock (QB stems paired by qnum with MS marking-scheme answers)
      dse_pack (Q + Sol by YYYYPNQNN codes)
      dse_mock Paper 2 (_S_C paired with _T_C solutions + Answers_C)

Features:
  - Chinese `答錯回饋：` truncation (zero Wrong Answer Feedback leaks)
  - KaTeX-safe HKD currency escaping, bare `% -> \%`, split sub/superscript merging,
    multiline `\\` -> `aligned`, PUA Symbol/Wingdings glyph normalization
  - Decorative/avatar/QR icon MD5 filtering
  - 3-way page linkage (`question_doc`, `answer_doc`, `analysis_doc`) from each module's
    `page_map.json` + `merged_source.pdf` text-layer probe
  - Logical CSS display widths from `<wp:extent>`
  - Outputs per-module `items.json`, `full_book_items.json`, `full_book_mcp_import.json`,
    and registers `3A_TR_CN` in `workspaces/manifest.json`.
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

BOOK_ID = "3A_TR_CN"
BOOK_NAME = "教图 创新数学【教师资源 中文版】 3A"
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
        if re.match(r"^(?:作業|課堂工作紙|延伸訓練|預習工作紙|本節小測|本章測驗|教師例題工作紙|MCQ強化練習|必備技巧工作紙|TSA 備試工作紙|DSE 備試工作紙)\s*(?:1A|2B|3A)\b", lns):
            continue
        if lns in ("– 試卷完 –", "— 試卷完 —", "– 完 –", "完"):
            continue
        lines.append(ln)
    txt = "\n".join(lines)
    # NOTE: `$`/`%` handling is delegated to p1b.clean_text_1b (per-line currency-safe
    # pairing, fullwidth-separator aware) and weixue_builder._fix_latex_symbols.
    # A second whole-text pairing pass here mis-paired HKD amounts with following
    # math openings and produced broken_dollar_math leaks.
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
RE_TBL_Q_START = re.compile(r"^\|\s*(\d+)\.\s*\|(.*)$")
RE_ANS_HDR = re.compile(r"^答案\s*(?:[：:]\s*(.*)|$)")
RE_SOL_HDR = re.compile(r"^(?:題解|詳解)\s*(?:[：:]\s*(.*)|$)")
RE_WAF_HDR = re.compile(r"^(?:答錯回饋|錯誤答案回饋|Wrong Answer Feedback)\s*[：:]?", re.I)
RE_OPT_LINE = re.compile(r"^([A-D])\.\s*(.*)$")
RE_SCORE_ONLY = re.compile(r"^[（(]\s*\d+\s*分\s*[）)]$")
RE_SUB_HDR = re.compile(r"^(?:初階|進階|熱身題|挑戰題|概念測試|小測試|強化練習|甲部|乙部|丙部|A\.\s|B\.\s|C\.\s|作業\s*1A|第\d+\.\d+章|\d+\.\d+\s+\S)")


def parse_inline_sol_doc(doc_key: str) -> tuple[list[dict], dict]:
    """Parse any Chinese authoritative doc with inline `答案：` and `題解：` blocks."""
    raw_lines, extents = load_draft_lines(doc_key)
    lines = preprocess_lines(raw_lines)
    items = []
    cur = None
    state = "preamble"  # preamble | stem | ans | sol | waf
    preamble_buf = []
    ks_group = -1  # KS worksheet group index, incremented on each `KS2-Axx`/`KS3-...` header
    ks_wnum = 0  # KS3 worksheet number from header suffix `(<n>)`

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

        if re.match(r"^KS[23]-[A-Z0-9]", s):
            # KS topic Sol docs aggregate many worksheets; header starts a new
            # worksheet group whose questions pair 1:1 with the Q worksheet docs.
            # KS3 headers look like `KS3-J05-01(a)-1\t百分法 (1)`.
            flush()
            state = "preamble"
            preamble_buf.clear()
            ks_group += 1
            m_wn = re.search(r"\((\d+)\)\s*$", s)
            if m_wn:
                ks_wnum = int(m_wn.group(1))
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
                if state == "preamble" and re.match(r"^(?:新增的基本能力重點|不等式|百分法|面積和體積|四邊形|概率)", rest):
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
                    "ks_wnum": ks_wnum,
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

        if state == "sol" and re.match(r"^(?:初階|進階|熱身題|挑戰題|概念測試|小測試|即時訓練|甲部|乙部|丙部|作業\s*3A|課堂工作紙|延伸訓練|本節小測|本章測驗)", s):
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
        mt = RE_TBL_Q_START.match(ln)
        if mq:
            cur_aq = int(mq.group(1))
            ans_map[cur_aq] = [mq.group(2).strip()] if mq.group(2).strip() else []
        elif mt:
            cur_aq = int(mt.group(1))
            ans_map[cur_aq] = ["|" + mt.group(2)]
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
        mt = RE_TBL_Q_START.match(s)
        if mq:
            cur_q = int(mq.group(1))
            by_sec[cur_sec][cur_q] = [mq.group(2).strip()] if mq.group(2).strip() else []
        elif mt:
            cur_q = int(mt.group(1))
            by_sec[cur_sec][cur_q] = ["|" + mt.group(2)]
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
        if re.match(r"^(?:教師例題工作紙|香港教育圖書|初中課題|模擬試卷|試卷[一二]|試題答題簿|本試卷|考試時間|考生須知|\(一\)|\(二\)|\(三\)|\(四\)|\(五\)|甲部|乙部|丙部||(?:1A|2B|3A)\s*Ch)", s):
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
        # Q lines first: Sol Q lines embed the past-paper reference inline
        # (`1.\t參考 HKDSE 2014 試卷二 Q06`), which norm_code would otherwise
        # swallow as a bare code header and drop all following steps (3A pack).
        mq = RE_Q_START.match(s)
        if mq and cur_code:
            cur_sq = (cur_code, int(mq.group(1)))
            _rest = mq.group(2).strip() if mq.group(2) else ""
            sol_map[cur_sq] = [] if _rest.startswith("參考") else ([_rest] if _rest else [])
            continue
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


RE_EP_SUBTOPIC = re.compile(r"^(\d{1,2})([A-Z])\b")
RE_EP_SECTION = re.compile(r"^(?:結構式問題|多項選擇題|額外解釋題或乙部題目|模仿題|必備小幫手|扼要概念|計算機程式)")


def _ep_subtopic_of(s: str):
    m = RE_EP_SUBTOPIC.match(s)
    if m and len(s) < 40:
        return f"{m.group(1)}{m.group(2)}"
    return None


def _strip_mark_tokens_cn(line: str) -> str:
    s = line.strip()
    if re.fullmatch(r"\d+[AM](?:\s*\+\s*\d+[AM])?", s):
        return ""
    s = re.sub(r"(?<=[\s\t])\d+[AM](?:\s*\+\s*\d+[AM])?\s*$", "", s)
    return s.rstrip()


def _ep_q_start(s: str):
    mq = RE_Q_START.match(s)
    if mq:
        return int(mq.group(1)), mq.group(2).strip()
    mb = re.match(r"^(\d+)\.\s*$", s)
    if mb:
        return int(mb.group(1)), ""
    md = re.match(r"^(\d+)\.(\$.*)$", s)
    if md:
        return int(md.group(1)), md.group(2).strip()
    return None


def parse_exam_pack_trio(main_key: str, ans_key: str, sol_key: str) -> tuple[list[dict], dict]:
    """應試萬用套: Main stems (after 必備小幫手 front matter) paired by
    (sub_code, printed_qnum) with Answers (final answers) + Solution (steps).
    Printed numbering is continuous within each sub-topic across the
    結構式問題 / 多項選擇題 sections in all three docs (verified on 01)."""
    raw_lines, extents = load_draft_lines(main_key)
    lines = preprocess_lines(raw_lines)

    # Body start: first sub-topic header followed (<=5 lines) by `1.` Q line.
    body_start = None
    for i, ln in enumerate(lines):
        s = ln.strip()
        if _ep_subtopic_of(s):
            window = [x.strip() for x in lines[i + 1:i + 6]]
            if any(re.match(r"^1\.\s", x) for x in window):
                body_start = i
                break
    if body_start is None:
        raise ValueError(f"exam_pack body start not found for {main_key}")

    items = []
    cur = None
    cur_sub = None
    for ln in lines[body_start:]:
        s = ln.strip()
        if not s:
            continue
        sub = _ep_subtopic_of(s)
        if sub:
            if cur:
                items.append(cur)
                cur = None
            cur_sub = sub
            continue
        if RE_EP_SECTION.match(s):
            continue
        hit = _ep_q_start(s)
        if hit and cur_sub:
            if cur:
                items.append(cur)
            cur = {
                "sub_code": cur_sub,
                "orig_qnum": hit[0],
                "stem_lines": [hit[1]] if hit[1] else [],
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
            cur["stem_lines"].append(s)
    if cur:
        items.append(cur)

    # Answers map (sub_code, qnum) -> lines
    ans_map = {}
    if ans_key:
        a_lines, a_ext = load_draft_lines(ans_key)
        extents.update({k: v for k, v in a_ext.items() if k not in extents})
        cur_sub = None
        cur_k = None
        for ln in preprocess_lines(a_lines):
            s = ln.strip()
            if not s or s.startswith("第") and "章" in s[:6]:
                continue
            sub = _ep_subtopic_of(s)
            if sub:
                cur_sub = sub
                cur_k = None
                continue
            hit = _ep_q_start(s)
            if hit and cur_sub:
                cur_k = (cur_sub, hit[0])
                ans_map[cur_k] = [hit[1]] if hit[1] else []
            elif cur_k is not None:
                ans_map[cur_k].append(s)

    # Solution map (sub_code, qnum) -> step lines (公開試參考 provenance dropped)
    sol_map = {}
    if sol_key:
        s_lines, s_ext = load_draft_lines(sol_key)
        extents.update({k: v for k, v in s_ext.items() if k not in extents})
        cur_sub = None
        cur_k = None
        for ln in preprocess_lines(s_lines):
            s = ln.strip()
            if not s or (s.startswith("第") and "章" in s[:6]):
                continue
            sub = _ep_subtopic_of(s)
            if sub:
                cur_sub = sub
                cur_k = None
                continue
            if RE_EP_SECTION.match(s):
                continue
            hit = _ep_q_start(s)
            if hit and cur_sub:
                cur_k = (cur_sub, hit[0])
                rest = hit[1]
                sol_map[cur_k] = []
                if rest and not rest.startswith("公開試參考"):
                    rest = _strip_mark_tokens_cn(rest)
                    if rest:
                        sol_map[cur_k].append(rest)
            elif cur_k is not None:
                if s.startswith("公開試參考"):
                    continue
                s2 = _strip_mark_tokens_cn(s)
                if s2:
                    sol_map[cur_k].append(s2)

    for it in items:
        k = (it["sub_code"], it["orig_qnum"])
        it["ans_lines"] = ans_map.get(k, [])
        it["sol_lines"] = sol_map.get(k, [])
    return items, extents


def parse_tsa_mock_pair(q_key: str, ms_key: str) -> tuple[list[dict], dict]:
    """TSA 模擬試卷: QB stems (甲/乙/丙部, continuous numbering 1..48) paired by
    qnum with MS 評卷參考 table answers (`| 題號. | 答案 | 佔分 | 註 |` rows).
    丙部 answers are worked steps -> also mirrored into sol_lines."""
    raw_lines, extents = load_draft_lines(q_key)
    lines = preprocess_lines(raw_lines)
    start = None
    for i, ln in enumerate(lines):
        if ln.strip().startswith("甲部"):
            start = i
            break
    if start is None:
        raise ValueError(f"tsa_mock 甲部 not found for {q_key}")

    items = []
    cur = None
    cur_sec = "甲部"
    for ln in lines[start:]:
        s = ln.strip()
        if not s:
            continue
        m_sec = re.match(r"^(甲部|乙部|丙部)", s)
        if m_sec:
            cur_sec = m_sec.group(1)
            continue
        if re.match(r"^(?:參考公式|完|返回|試題答題簿)", s):
            continue
        mq = RE_Q_START.match(s) or re.match(r"^(\d+)\.\s*$", s)
        if mq:
            if cur:
                items.append(cur)
            _rest = mq.group(2).strip() if mq.lastindex and mq.lastindex >= 2 and mq.group(2) else ""
            cur = {
                "orig_qnum": int(mq.group(1)),
                "stem_lines": [_rest] if _rest else [],
                "options": {},
                "ans_lines": [],
                "sol_lines": [],
                "_sec": cur_sec,
            }
            continue
        if cur is None:
            continue
        mo = RE_OPT_LINE.match(s)
        if mo:
            cur["options"][mo.group(1)] = mo.group(2).strip()
        else:
            cur["stem_lines"].append(s)
    if cur:
        items.append(cur)

    # MS answers from pipe-table rows. Vertically-merged 題號 cells put the
    # answer steps in an empty-first-cell row BEFORE the `| N. |` row (e.g.
    # Q47 proof steps precede `| 47. | (1) ...` marking tiers) -> pending.
    ans_map = {}
    if ms_key:
        ms_lines, ms_ext = load_draft_lines(ms_key)
        extents.update({k: v for k, v in ms_ext.items() if k not in extents})
        pending = []
        for ln in ms_lines:
            s = ln.strip()
            if not s.startswith("|"):
                continue
            cells = [c.strip() for c in s.strip("|").split("|")]
            if len(cells) < 2:
                continue
            if set(cells[1]) <= set("- ") and cells[1]:
                continue
            if cells[0] == "題號" or cells[1] == "答案":
                continue
            m_qn = re.match(r"^(\d+)\.$", cells[0])
            if m_qn:
                cell_ok = cells[1] and not cells[1].startswith("評分標準") and not re.match(r"^\(\d\)", cells[1])
                parts = pending + ([cells[1]] if cell_ok else [])
                ans_map[int(m_qn.group(1))] = " ".join(p for p in parts if p)
                pending = []
            elif cells[1] and not cells[1].startswith("評分標準") and not re.match(r"^\(\d\)", cells[1]):
                pending.append(cells[1])

    for it in items:
        a_txt = re.sub(r"^答案\s*", "", ans_map.get(it["orig_qnum"], "")).strip()
        if a_txt:
            it["ans_lines"] = [a_txt]
            if it.get("_sec") == "丙部":
                it["sol_lines"] = [a_txt]
    return items, extents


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


RE_PART_MARK = re.compile(r"(?<![A-Za-z0-9_\\{])\(([a-f])\)")
RE_FW_PART_MARK = re.compile(r"（([a-f])）")



def assign_part_lines(lines: list[str], stem_labels: list[str], allow_line_split: bool = False) -> tuple[dict, str]:
    """Group raw answer/solution text by sub-question label.

    A label is accepted at a line start, or inline when it is the next expected stem label
    (answers often run `…相等(b) …`). Anything before the first label belongs to the first
    part. Publisher label typos are repaired positionally when the accepted label count
    equals the stem part count. Returns ({label: lines}, note); note is "" when nothing was repaired."""
    text = RE_FW_PART_MARK.sub(lambda m: f"({m.group(1)})", "\n".join(lines))
    marks = []
    for m in RE_PART_MARK.finditer(text):
        lbl = m.group(1)
        nl = text.rfind("\n", 0, m.start())
        at_start = text[nl + 1:m.start()].strip() == ""
        last = stem_labels.index(marks[-1][0]) if marks and marks[-1][0] in stem_labels else -1
        inline_ok = lbl in stem_labels and stem_labels.index(lbl) > last
        if at_start or inline_ok:
            marks.append((lbl, m.start(), m.end()))
    if allow_line_split and len(stem_labels) >= 2 and {mk[0] for mk in marks} != set(stem_labels):
        # Publisher labelled only the first part; the remaining parts follow as
        # bare short lines (e.g. exam_pack `(a) 258.5 kg` then `3.75 m`).
        raw_lns = [ln.strip() for ln in text.split("\n") if ln.strip()]
        stripped = [re.sub(r"^\([a-z]\)\s*", "", ln) for ln in raw_lns]
        if (
            len(stripped) == len(stem_labels)
            and all(x and len(x) <= 60 and not x.startswith("|") and not re.search(r"[。？！]", x) for x in stripped)
        ):
            return {lbl: [x] for lbl, x in zip(stem_labels, stripped)}, "LINE_SPLIT"
    if not marks:
        nonempty = [x for x in lines if x.strip()]
        if allow_line_split and len(stem_labels) >= 2 and len(nonempty) == len(stem_labels):
            return {lbl: [x] for lbl, x in zip(stem_labels, nonempty)}, "LINE_SPLIT"
        return {stem_labels[0]: list(lines)}, ""
    labels = [mk[0] for mk in marks]
    idx = [stem_labels.index(x) for x in labels] if all(x in stem_labels for x in labels) else None
    if idx is not None and len(set(labels)) == len(labels) and idx == sorted(idx):
        names, keep, note = labels, list(range(len(marks))), ""
    elif len(marks) == len(stem_labels):
        names, keep, note = list(stem_labels), list(range(len(marks))), "LABEL_REPAIR"
    elif idx is not None:
        last = {}
        for i, lbl in enumerate(labels):
            last[lbl] = i
        keep = sorted(last.values())
        names, note = [labels[i] for i in keep], "LABEL_DEDUP"
    else:
        return {stem_labels[0]: list(lines)}, "LABEL_UNRESOLVED"
    bounds = [mk[1] for mk in marks] + [len(text)]
    out = {}
    for name, i in zip(names, keep):
        out[name] = text[marks[i][2]:bounds[i + 1]]
    out[stem_labels[0]] = text[:marks[0][1]] + out.get(stem_labels[0], "")
    return {k: v.split("\n") for k, v in out.items()}, note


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

    stem_lines = list(raw_item.get("stem_lines") or [])
    opts_raw = dict(raw_item.get("options") or {})
    ordering = bool(opts_raw) and any("按次序排列" in ln for ln in stem_lines)
    if ordering:
        pos = next((i for i, ln in enumerate(stem_lines) if re.match(r"^E\.\s", ln.strip())), len(stem_lines))
        stem_lines = stem_lines[:pos] + [f"{k}. {opts_raw[k]}" for k in sorted(opts_raw)] + stem_lines[pos:]
        opts_raw = {}
    stem_raw = "\n".join(stem_lines)
    stem_txt, stem_imgs, stem_drw = clean_text_cn(stem_raw)
    # Prevent inline `圖 (a)` / `圖 (b)` from falsely triggering sub-question splitting in ChapterBuilder
    stem_txt = re.sub(r"圖\s*\(([a-d])\)", lambda m: f"圖（{m.group(1)}）", stem_txt)
    stem_txt = re.sub(r"(?m)^(\([a-f]\))[ \t]*$", r"\1 （見圖）", stem_txt)

    # Options
    opt_letters = [L for L in ("A", "B", "C", "D") if L in opts_raw]
    is_mc = len(opt_letters) >= 2

    ans_raw = "\n".join(raw_item.get("ans_lines") or [])
    ans_txt, ans_imgs, ans_drw = clean_text_cn(ans_raw)
    ans_txt = re.sub(r"\t+(?:\d+[AM](?:\s*\+\s*\d+[AM])?)\s*$", "", ans_txt, flags=re.M).strip()
    sol_src = list(raw_item.get("sol_lines") or [])
    if ordering and not ans_txt and sol_src:
        m_ord = re.match(r"^\s*([A-F](?:\s*,\s*[A-F]){5})\b", sol_src[0])
        if m_ord:
            ans_txt = m_ord.group(1)
            alt = re.search(r"（或\s*([A-F](?:\s*,\s*[A-F]){5})\s*）", "\n".join(sol_src))
            if alt:
                ans_txt += f"（或{alt.group(1)}）"
            raw_item["sol_lines"] = sol_src[1:]
    if not ans_txt and not ans_imgs and sol_src:
        # Answer glyph lost to a symbol font (PUA char) in the Answers doc:
        # fall back to the publisher's underlined final value in Solution.
        for _ln in reversed(sol_src):
            _m = re.search(r"\\underline\{([^{}]+)\}", _ln)
            if _m:
                _v = _m.group(1).strip().strip("$").strip()
                if _v and len(_v) <= 40:
                    ans_txt = _v
                break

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

    stem_labels = [] if is_mc else [lbl for lbl, _ in split_parts(stem_txt)[1]]
    multi_part = len(stem_labels) >= 2
    part_flags = []
    ans_part_txt, ans_part_figs, ans_part_drw = {}, {}, {}
    sol_part_txt, sol_part_imgs = {}, {}
    if multi_part:
        a_lines, note = assign_part_lines(raw_item.get("ans_lines") or [], stem_labels, allow_line_split=True)
        if note:
            part_flags.append(f"ANS_{note}")
        for lbl, lns in a_lines.items():
            t, imgs, drw = clean_text_cn("\n".join(lns))
            ans_part_txt[lbl] = re.sub(r"\t+(?:\d+[AM](?:\s*\+\s*\d+[AM])?)\s*$", "", t, flags=re.M).strip()
            ans_part_figs[lbl] = imgs
            ans_part_drw[lbl] = drw
        ans_src = [x.strip() for x in (raw_item.get("ans_lines") or []) if x.strip()]
        if ans_src and all(re.fullmatch(r"[（(]?答案略去[。.]?[）)]?", x) for x in ans_src):
            for lbl in stem_labels:
                ans_part_txt[lbl] = "（答案略去。）"
        for lbl, seg in split_parts(stem_txt)[1]:
            if "證明" in seg and not ans_part_txt.get(lbl) and not ans_part_figs.get(lbl) and not ans_part_drw.get(lbl):
                ans_part_txt[lbl] = "見題解"
                part_flags.append("PROOF_SEE_SOL")
        s_lines, note = assign_part_lines(raw_item.get("sol_lines") or [], stem_labels)
        if note:
            part_flags.append(f"SOL_{note}")
        for lbl, lns in s_lines.items():
            t, imgs, _ = clean_text_cn("\n".join(lns))
            sol_part_txt[lbl] = t
            sol_part_imgs[lbl] = imgs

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
    ans_fig_objs = []
    ans_part_fig_args = {}
    sol_part_fig_args = {}
    if multi_part:
        for lbl, fns in ans_part_figs.items():
            objs = [fo for fo in (copy_fig_to_mod(fn, mod_fig_dir, extents.get(fn)) for fn in fns) if fo]
            if objs:
                ans_part_fig_args[lbl] = [{"file": f["local_file"], "width": f["width"]} if f["width"] else f["local_file"] for f in objs]
                stats["ans_figs"] += len(objs)
        for lbl, fns in sol_part_imgs.items():
            objs = [fo for fo in (copy_fig_to_mod(fn, mod_fig_dir, extents.get(fn)) for fn in fns) if fo]
            if objs:
                sol_part_fig_args[lbl] = [{"file": f["local_file"], "width": f["width"]} if f["width"] else f["local_file"] for f in objs]
                stats["sol_figs"] += len(objs)
    else:
        for fn in sol_imgs:
            fo = copy_fig_to_mod(fn, mod_fig_dir, extents.get(fn))
            if fo:
                sol_fig_objs.append(fo)
        for fn in ans_imgs:
            fo = copy_fig_to_mod(fn, mod_fig_dir, extents.get(fn))
            if fo:
                (sol_fig_objs if is_mc else ans_fig_objs).append(fo)
        stats["sol_figs"] += len(sol_fig_objs)
        stats["ans_figs"] += len(ans_fig_objs)

    flags = list(part_flags)
    if stem_drw and not stem_fig_objs:
        flags.append("VECTOR_DRAWING_CHECK")
        stats["vector_check"] += 1
    if multi_part:
        ans_vec = any(ans_part_drw.get(lbl) and not ans_part_fig_args.get(lbl) for lbl in ans_part_drw)
        missing_parts = [lbl for lbl in stem_labels if not ans_part_txt.get(lbl) and not ans_part_fig_args.get(lbl) and not ans_part_drw.get(lbl)]
        if missing_parts:
            flags.append("ANS_PART_MISSING")
            stats["ans_part_missing"] += len(missing_parts)
        has_ans = bool(ans_part_txt) or bool(ans_part_fig_args)
    else:
        ans_vec = bool(ans_drw) and not ans_fig_objs
        has_ans = bool(ans_txt) or bool(ans_fig_objs)
    if ans_vec:
        flags.append("ANS_VECTOR_CHECK")
        stats["ans_vector_check"] += 1
    if "[[EQ_CHECK]]" in stem_txt or "[[EQ_CHECK]]" in ans_txt or "[[EQ_CHECK]]" in sol_txt:
        flags.append("FORMULA_CHECK")
        stats["formula_check"] += 1
    if not has_ans:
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
    ans_figs_arg = [
        {"file": f["local_file"], "width": f["width"]} if f["width"] else f["local_file"]
        for f in ans_fig_objs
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
        answer=ans_part_txt if multi_part else ans_txt,
        options=opt_list,
        correct=correct,
        figure=figs_arg,
        option_figures=opt_figs if (opt_figs and any(opt_figs)) else None,
        title_num=f"#{q_seq:02d}",
        flags=sorted(set(flags)),
        answer_page=a_page,
        analysis=(sol_part_txt or None) if multi_part else (sol_txt if sol_txt else None),
        analysis_figure=(sol_part_fig_args or None) if multi_part else sol_figs_arg,
        answer_figure=(ans_part_fig_args or None) if multi_part else ans_figs_arg,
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
    m["orig_qnum"] = orig_qn
    m["stem_labels"] = stem_labels
    m["ans_vec_parts"] = (
        [lbl for lbl in stem_labels if ans_part_drw.get(lbl) and not ans_part_fig_args.get(lbl)]
        if multi_part
        else ([""] if ans_vec else [])
    )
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

        # Helper to find matching Sol doc for a Q doc (explicit 2B_CN transforms)
        def find_sol_for(q_src):
            ql = q_src["label"]
            cands = []
            if mod_key == "wb":
                if "RevMC" in ql:
                    cands = ["WB_3A_SolQAS_RevisionTest_C"]
                else:
                    _m = re.search(r"Ch0?(\d+)", ql, re.I)
                    _ch = int(_m.group(1)) if _m else 0
                    cands = [f"WB_3A_SolQAS_Ch{_ch:02d}_C"]
            else:
                cands = [ql.replace("_S_C", "_Sol_C"), ql + "_Sol", ql + "_QAS"]
                if ql.endswith("_C"):
                    cands.append(ql[:-2] + "_Sol_C")
            for _c in cands:
                _s = next((x for x in s_docs if x["label"] == _c), None)
                if _s:
                    return _s
            return None

        # Pre-parse ExampleWS answers by chapter
        ex_ans_by_ch = {}
        if mod_key == "example_ws":
            for a in a_docs:
                m = re.search(r"Ch0?(\d+)", a["label"])
                if m:
                    ex_ans_by_ch[int(m.group(1))] = (a, parse_example_ws_ans(a["key"]))

        ks3_cache = {}
        wb_ans_src = a_docs[0] if (mod_key == "wb" and a_docs) else None
        mock_ans_src = a_docs[0] if (mod_key == "dse_mock" and a_docs) else None

        # Iterate over leaf units in canonical order: one Q doc per leaf
        # (KS3: one numbered worksheet Q doc per leaf, Sol doc split by header).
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
                if mod_key in ("wb", "lesson_ws", "further_practice", "mcq_practice", "section_quiz", "chapter_test", "exam", "tsa_ws", "dse_ws", "dse_papers"):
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
                elif mod_key == "ks3_ws":
                    # Topic _Sol_C is authoritative (repeated stems + 答案/題解),
                    # split into worksheet groups by `KS3-... (<n>)` headers.
                    # Numbered Q doc = page linkage + count cross-check only.
                    _topic = q_src["sub_dir"]
                    sol_src = next((x for x in s_docs if x["sub_dir"] == _topic), None)
                    ans_src = next((x for x in a_docs if x["sub_dir"] == _topic), None)
                    if ans_src:
                        a_key = ans_src["key"]
                    if not sol_src:
                        parse_errors.append(f"No KS3 sol doc for topic {_topic}")
                    else:
                        sol_key = sol_src["key"]
                        if _topic not in ks3_cache:
                            _all, _ext = parse_inline_sol_doc(sol_src["key"])
                            _by_wnum = collections.defaultdict(list)
                            _by_group = collections.defaultdict(list)
                            for _it in _all:
                                _by_group[_it.get("ks_group", 0)].append(_it)
                                _by_wnum[_it.get("ks_wnum", 0)].append(_it)
                            ks3_cache[_topic] = (_by_wnum, _by_group, _ext)
                        _by_wnum, _by_group, extents = ks3_cache[_topic]
                        _mnum = re.search(r"(\d+)_C$", q_src["label"])
                        _wnum = int(_mnum.group(1)) if _mnum else 0
                        parsed = list(_by_wnum.get(_wnum) or [])
                        if not parsed and _by_group:
                            # Fallback: ordinal group -> ordinal worksheet of topic
                            _topic_qs = [x for x in q_docs if x["sub_dir"] == _topic]
                            _ord = _topic_qs.index(q_src) if q_src in _topic_qs else -1
                            _gkeys = sorted(_by_group.keys())
                            if 0 <= _ord < len(_gkeys):
                                parsed = list(_by_group[_gkeys[_ord]])
                        # Count cross-check vs Q doc exercises after 即時訓練
                        try:
                            _qlines, _ = load_draft_lines(q_key)
                            _qlines = preprocess_lines(_qlines)
                            _after = False
                            _qc = 0
                            for _ln in _qlines:
                                if "即時訓練" in _ln:
                                    _after = True
                                    continue
                                if _after and RE_Q_START.match(_ln.strip()):
                                    _qc += 1
                            if _qc and _qc != len(parsed):
                                parse_errors.append(
                                    f"KS3_COUNT_MISMATCH {q_src['key']}: q_doc={_qc} sol={len(parsed)}"
                                )
                        except Exception:
                            pass
                elif mod_key == "exam_pack":
                    _folder = q_src["sub_dir"]
                    a_src = next((x for x in a_docs if x["sub_dir"] == _folder), None)
                    s_src = next((x for x in s_docs if x["sub_dir"] == _folder), None)
                    a_key = a_src["key"] if a_src else None
                    sol_key = s_src["key"] if s_src else None
                    parsed, extents = parse_exam_pack_trio(
                        q_src["key"], a_src["key"] if a_src else None, s_src["key"] if s_src else None
                    )
                elif mod_key == "tsa_mock":
                    _year = re.search(r"(20\d\d)", q_src["label"])
                    _yr = _year.group(1) if _year else ""
                    sol_src = next((x for x in s_docs if _yr in x["label"]), None) or (s_docs[0] if s_docs else None)
                    sol_key = sol_src["key"] if sol_src else None
                    a_key = sol_key
                    parsed, extents = parse_tsa_mock_pair(q_src["key"], sol_src["key"] if sol_src else None)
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
        if re.search(r"\b3A\b|_S_C|_C\b|SolQAS", sec["name"])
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

    print("\n=== 3A_TR_CN BUILD SUMMARY ===")
    print(f"Items: {len(all_items)} | Subqs: {stats['subqs']} | Leaves: {sum(len(c['children']) for c in chapter_tree)}")
    print(f"QTypes: single={stats['qtype_single_choice']}, multi={stats['qtype_multiple_choice']}, short={stats['qtype_short_answer']}")
    print(f"Figures: stem={stats['stem_figs']}, opt={stats['opt_figs']}, sol={stats['sol_figs']}, ans={stats['ans_figs']} | missing={missing_imgs}")
    print(f"Checks: dups={dups} | bad_codes={len(bad_codes)} | parse_errors={len(parse_errors)} | empty_ans={stats['empty_ans']} | ans_part_missing={stats['ans_part_missing']} | vector_check={stats['vector_check']} | ans_vector_check={stats['ans_vector_check']} | formula_check={stats['formula_check']}")
    print(f"All PDFs exported: {all_pdfs_ready}")
    if parse_errors:
        with open(os.path.join(WS_DIR, "parse_errors.txt"), "w", encoding="utf-8") as ef:
            for e in parse_errors:
                ef.write(f"{e}\n")
        print(f"Parse errors: {len(parse_errors)} -> workspaces/{BOOK_ID}/parse_errors.txt")
    if bad_codes:
        print("Bad chapter codes:", bad_codes)


if __name__ == "__main__":
    main()
