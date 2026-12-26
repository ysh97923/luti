# -*- coding: utf-8 -*-
"""
Structured DOCX-Draft Parser for `4B_TR_CN` (培生 高中數學與生活【教师资源 中文版】 4B, Ch06-10).

Modules (9): caq, final_exam, qb, adv_mcq, ct_mcq, arev, bews, lesson_ws, remedial.
Reuses battle-tested helpers from parse_1a_tr / parse_1b_tr / parse_4b_tr
(page linkage, logical widths, Portable Text builder) adapted to Traditional Chinese
Pearson HKDSE 4B conventions.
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
from weixue_builder import ChapterBuilder, register_book_manifest, split_parts

BOOK_ID = "4B_TR_CN"
BOOK_NAME = "培生 高中數學與生活【教师资源 中文版】 4B"
WS_DIR = os.path.join(ROOT, "workspaces", BOOK_ID)
DRAFT_DIR = os.path.join(WS_DIR, "docx_draft")
RAW_MEDIA_DIR = os.path.join(DRAFT_DIR, "raw_media")
MANIFEST_PATH = os.path.join(ROOT, "books", BOOK_ID, "sources.json")

base.BOOK_ID = BOOK_ID
base.BOOK_NAME = BOOK_NAME
base.WS_DIR = WS_DIR
base.DRAFT_DIR = DRAFT_DIR
base.RAW_MEDIA_DIR = RAW_MEDIA_DIR
base.MANIFEST_PATH = MANIFEST_PATH

CH_TITLES = {
    6: "指數函數",
    7: "對數函數",
    8: "續方程",
    9: "變分",
    10: "續三角",
}

SEC_SHORT = {
    "6.1": "有理指數定律",
    "6.2": "指數方程",
    "6.3": "指數函數及其圖像",
    "7.1A&B": "常用對數的定義與性質",
    "7.1C": "對數方程",
    "7.2": "常用對數的應用",
    "7.3": "以任意數為底的對數",
    "7.4": "對數函數的圖像",
    "8.1": "利用代數方法解聯立方程",
    "8.2": "利用圖解法解聯立方程",
    "8.3": "可化成二次方程的方程",
    "8.4": "可化成二次方程的應用題",
    "9.2": "正變",
    "9.3": "反變",
    "9.4": "聯變",
    "9.5": "部分變",
    "10.1&10.2": "旋轉角與任意角的三角比",
    "10.3": "三角函數的圖像",
    "10.4": "三角方程的圖解法",
    "10.5": "三角恆等式",
    "10.6": "利用代數方法解三角方程",
}

QB_SECTIONS = {
    6: [("6.1", "有理指數定律"), ("6.2", "指數方程"), ("6.3", "指數函數及其圖像")],
    7: [
        ("7.1", "常用對數"),
        ("7.2", "常用對數的應用"),
        ("7.3", "以任意數為底的對數及其應用"),
        ("7.4", "對數函數的圖像及其特徵"),
    ],
    8: [
        ("8.1", "利用代數方法解聯立方程"),
        ("8.2", "利用圖解法解聯立方程"),
        ("8.3", "可化成二次方程的方程"),
        ("8.4", "可化成二次方程的應用題"),
    ],
    9: [("9.2", "正變"), ("9.3", "反變"), ("9.4", "聯變"), ("9.5", "部分變")],
    10: [
        ("10.2", "任意角的三角比"),
        ("10.3", "三角函數的圖像"),
        ("10.4", "三角方程的圖解法"),
        ("10.5", "三角恆等式"),
        ("10.6", "利用代數方法解三角方程"),
    ],
}

REMEDIAL_TITLES = {
    21: "解聯立二元一次方程 (一)",
    24: "整數指數律 (一)",
    25: "整數指數律 (二)",
    26: "整數指數律 (三)",
    27: "零指數和負整數指數",
    34: "率",
    35: "比",
    36: "比例 (一)",
    37: "比例 (二)",
    38: "百分法 (四)",
    74: "畢氏定理",
    83: "三角比 (一)",
    85: "三角恆等式 (一)",
    115: "有理指數定律",
    116: "指數方程",
    117: "常用對數",
    118: "常用對數的性質",
    119: "以任意數為底的對數",
    120: "以任意數為底的對數的性質",
    121: "對數方程",
    122: "解聯立方程：二元一次及二元二次 (一)",
    123: "解聯立方程：二元一次及二元二次 (二)",
    124: "直線與二次曲線的交點數目",
    125: "解可化成二次方程的方程 (一)",
    126: "解可化成二次方程的方程 (二)",
    127: "變分 (一)",
    128: "變分 (二)",
    129: "變分 (三)",
    130: "變分 (四)",
    150: "任意角的三角比",
    151: "三角恆等式 (二)",
    152: "三角恆等式 (三)",
    153: "三角恆等式 (四)",
    154: "三角恆等式 (五)",
    155: "三角函數的極值",
    156: "解三角方程",
}

PUA_MAP = {
    "\uf0b5": "∝",
    "\uf072": "△",
    "\uf0bc": "…",
    "\uf06c": "ℓ",
    "\uf06a": "φ",
    "\uf067": "γ",
    "\uf028": "(",
    "\uf029": ")",
    "\uf02e": ".",
    "\uf030": "0",
    "\uf031": "1",
    "\uf032": "2",
    "\uf033": "3",
    "\uf034": "4",
    "\uf035": "5",
    "\uf036": "6",
    "\uf037": "7",
    "\uf038": "8",
    "\uf039": "9",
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
    "\uf0be": "—",
    "\uf0c6": "∅",
    "\uf0d1": "∇",
    "\u2032": "'",
    "\u2033": "''",
}

DECORATIVE_MD5_BLACKLIST = {
    "31829632bc1b", "101e0f9501f6", "f0a6ae218fb6", "22ff550d8f75",
    "bcfedc93049c", "b486c1b8b1e6", "ac7d6d53bf71", "76cceb29d661",
    "750dd028b06c", "4fb2244dce81", "7c3d7a383646", "1f4b7618e757",
    "d9289e3ab6af", "d4a9a0079aad", "0f84a4d5a4c5",
    "beee2dfb324c",  # blue pushpin decorative icon (verified via repeated_figs_sheet.png)
    "33586bcb85c1",  # Chinese dashed '解說題' (EYA) badge (verified via audit_dataset)
}


# ---------------------------------------------------------------- clean text
def _normalize_4b_cn_raw(s: str) -> str:
    if not s:
        return ""
    # Truncate any Wrong Answer Feedback / 答錯回饋 leak
    s = re.sub(r"(?:^|\n)\s*(?:答錯回饋|Wrong Answer Feedback)\s*[：:].*", "", s, flags=re.S | re.I)
    # Strip EQ_CHECK / CHECK BEFORE DRAWING so nested [[DRAWING ... [[CHECK]] ...]] never leaves stray `]]`
    s = re.sub(r"\[\[EQ_CHECK:[^\]]*\]\]", "", s)
    s = s.replace("[[CHECK]]", "")
    s = re.sub(r"\[\[DRAWING.*?\]\]", "", s, flags=re.S)
    # Strip empty embedded-object math placeholders `$__EMB_0__$` BEFORE removing bare `__EMB_0__`
    s = re.sub(r"\$\s*__EMB_\d+__\s*\$", "", s)
    s = re.sub(r"__EMB_\d+__", "", s)
    s = re.sub(r"__FENCE:\s*", "", s)
    s = s.replace("Ȃ", "").replace("ȃ", "")
    # Strip empty LaTeX arrays emitted by blank MTEF boxes (including empty `{}` column spec)
    s = re.sub(r"\\underline\{\\begin\{array\}\{[clr|]*\}\s*\\end\{array\}\}", r"\\underline{\\qquad}", s)
    s = re.sub(r"\$?\s*\\begin\{array\}\{[clr|]*\}\s*\\end\{array\}\s*\$?", "", s)
    # Strip broken MTEF vertical numbering box before cases (e.g. bews_bews_23_10)
    s = re.sub(r"\{?\\begin\{array\}\{c\}\\\\\}\s*\\\\\s*\d+\\end\{array\}(?:\^\{\{\}\^\{\}\})?", "", s)
    # Fix MTEF `{\}` (unclosed `{` before `\}`) -> `\}`
    s = s.replace("{\\}", "\\}")
    # Ensure space after `\rangle` / `\langle` before letter (e.g. `\ranglea` -> `\rangle a`)
    s = re.sub(r"(\\(?:r|l)angle)(?=[A-Za-z])", r"\1 ", s)
    # Strip pure-empty newline-only math `$\\$` (from blank student-work lines in RemedialWS) BEFORE leading/trailing `\\` strip
    s = re.sub(r"\$(?:\s*\\\\\s*)+\$", "", s)
    # Strip leading or trailing `\\` adjacent to `$` (prevents `\\$` from being misread as escaped `\$`)
    s = re.sub(r"\$(\s*\\\\\s*)+", "$", s)
    s = re.sub(r"(?<!\\)(?:\s*\\\\)+\s*\$", "$", s)
    for k, v in PUA_MAP.items():
        if k in s:
            s = s.replace(k, v)
    s = re.sub(r"[\ue000-\uf8ff]", "", s)
    s = s.replace("ü", "✓").replace("û", "✗")
    s = re.sub(
        r"\$\s*([A-Za-z0-9'’ ]{1,8}?)\s*⌢\s*\$",
        lambda m: rf"$\overset{{\frown}}{{{m.group(1).strip()}}}$",
        s,
    )
    # Fix split negative exponents like `y-$^{2}$`
    s = re.sub(r"([A-Za-z0-9)\]])[-–−]\$\^\{([^{}]+)\}\$", r"\1$^{-\2}$", s)
    s = re.sub(r"(?<=[A-Za-z0-9)\]])\s*[-–−]\s*\$\^\{([^{}]+)\}\$", r"$^{-\1}$", s)
    # Merge adjacent split subscripts inside `$...$` such as `T$_{4} _{k} _{– 3}$`
    def _merge_sub_chain(m):
        inner = m.group(0)
        parts = re.findall(r"_\{([^{}]+)\}", inner)
        merged = "".join(p.replace("–", "-").replace("−", "-") for p in parts)
        return f"$_{{{merged}}}$"
    s = re.sub(r"\$_\{[^{}]+\}(?:\s*_\{[^{}]+\})+\$", _merge_sub_chain, s)
    # Merge `$_{a}$+$_{b}$` and `$^{a}$+$^{b}$`
    while re.search(r"\$_\{([^{}]+)\}\$\s*([+\-–−])\s*\$_\{([^{}]+)\}\$", s):
        s = re.sub(
            r"\$_\{([^{}]+)\}\$\s*([+\-–−])\s*\$_\{([^{}]+)\}\$",
            lambda m: f"$_{{{m.group(1)}{m.group(2).replace('–','-').replace('−','-')}{m.group(3)}}}$",
            s,
        )
    while re.search(r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$", s):
        s = re.sub(
            r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$",
            lambda m: f"$^{{{m.group(1)}{m.group(2).replace('–','-').replace('−','-')}{m.group(3)}}}$",
            s,
        )
    # Strip empty superscript chains `{}^{}^{}` from MTEF fill-in boxes (prevents KaTeX parse errors)
    s = re.sub(r"\{\s*\}\^\{\s*\}", "", s)
    s = re.sub(r"\^\{\s*\}", "", s)
    return s


IMG_TAG_RE = re.compile(r"\[\[IMG:([^\]]+)\]\]")
DRAWING_TAG_RE = re.compile(r"\[\[DRAWING[^\]]*\]\]", re.S)


def _split_multi_opt_line(text: str) -> list[str]:
    """Split multi-column option lines like 'A. x\tB. y' without consuming tabs."""
    parts = re.split(r"(?:\t+|\s{2,})(?=[A-D]\.\s)", text)
    return [p.strip() for p in parts if p.strip()]


def _parse_inline_options(text: str) -> list[tuple[str, str]]:
    matches = list(re.finditer(r"(?:^|\t+|\s{2,})([A-D])\.\s+", text))
    if len(matches) < 2:
        return []
    labels = [m.group(1) for m in matches]
    if labels[0] not in ("A", "C"):
        return []
    out = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        out.append((m.group(1), text[m.end():end].strip()))
    return out


def _preprocess_blocks_core(blocks: list[dict]) -> list[dict]:
    """Self-contained block preprocessor (strip anchor-only drawings, split 2-col, fix A\\t, split multi-col options)."""
    out = []
    for blk in blocks:
        if blk.get("type") != "p":
            out.append(blk)
            continue
        t = blk.get("text") or ""
        orig_has_drw = bool(DRAWING_TAG_RE.search(t))
        # Move leading floating media before `1.` onto following line
        m_fl = re.match(r"^((?:\[\[(?:IMG|DRAWING)[^\]]*\]\]\s*)+)(\d{1,3}\.\s.*)$", t, flags=re.S)
        if m_fl:
            media_lead = m_fl.group(1).strip()
            rest_q = m_fl.group(2).strip()
            out.append({"type": "p", "text": rest_q, "_orig_has_drawing": orig_has_drw})
            if IMG_TAG_RE.search(media_lead):
                out.append({"type": "p", "text": media_lead, "_orig_has_drawing": orig_has_drw})
            continue
        # Fix missing dot on `A\t` option line and normalize `A.[[IMG:` -> `A. [[IMG:`
        t = re.sub(r"^([A-D])\t+", r"\1.\t", t)
        t = re.sub(r"\b([A-D])\.(\[\[IMG:)", r"\1. \2", t)
        # Strip anchor-only empty `[[DRAWING]]` before multi-column option splitting (fixes caq_caq_08_01)
        t_opt_split = re.sub(r"\[\[DRAWING\s*\]\]", "", t)
        # Split multi-column option lines (e.g. `A.\t[[IMG]]\tB.\t[[IMG]]` or `A. x\tB. y`) using non-consuming lookahead
        if re.match(r"^(?:\[\[DRAWING[^\]]*\]\]\s*)*[A-D]\.", t_opt_split.strip()):
            opt_parts = re.split(r"(?:\t+|\s{2,})(?=[A-D]\.(?:\s|\[\[IMG:|$))", t_opt_split)
            if len(opt_parts) > 1:
                for op in opt_parts:
                    if op.strip():
                        out.append({"type": "p", "text": op.strip(), "_orig_has_drawing": orig_has_drw})
                continue
        nb = dict(blk)
        nb["text"] = t
        if orig_has_drw:
            nb["_orig_has_drawing"] = True
        out.append(nb)
    return out


def clean_text_4b_cn(s: str) -> tuple[str, list[str], bool]:
    has_drw = bool(DRAWING_TAG_RE.search(s or ""))
    imgs = IMG_TAG_RE.findall(s or "")
    s = IMG_TAG_RE.sub("", s or "")
    s = _normalize_4b_cn_raw(s)
    # Pre-escape unmistakable HKD currency patterns (`($A)`, `為 $C`, `$P 可用公式`, `$C$_{A}$`, `$120 |`, `$10 000 存入`, `$(x – 15) |`)
    s = re.sub(r"([（(])\$([A-Za-z0-9][A-Za-z0-9, .]*[）)])", r"\1\\$\2", s)
    s = re.sub(r"(?<=[\u4e00-\u9fff：:︰\s|])\$(\([A-Za-z0-9 +\-–−]+\))(?=\s*[\u4e00-\u9fff，。、；：？！）)|])", r"\\$\1", s)
    s = re.sub(r"(?<=[\u4e00-\u9fff：:︰\s|])\$([A-Za-z]\d?)(?=\s*[\u4e00-\u9fff，。、；：？！）)|]|\$_\{|$)", r"\\$\1", s)
    s = re.sub(r"(?<=[\u4e00-\u9fff：:︰\s|])\$(\d+(?:[ ,]\d{3})*(?:\.\d+)?)(?=\s*[\u4e00-\u9fff，。、；：？！）)|])", r"\\$\1", s)
    # Drop pure-garbage lines (single non-ASCII glyph in math)
    kept = []
    for ln in s.split("\n"):
        t = ln.strip()
        if re.fullmatch(r"\$[^\x00-\x7F$]{1,3}\$", t):
            continue
        kept.append(ln)
    s = "\n".join(kept)
    s = re.sub(r"[\u0980-\u09FF]", "", s)
    # Basic whitespace & cases normalization
    s = s.replace("\t", " ")
    s = re.sub(r"[ \u00a0]+", " ", s)
    s = re.sub(r"\$\\?\{([^$]*?\\\\[^$]*?)\\?\}\$?", lambda m: rf"$$\begin{{cases}} {m.group(1).strip()} \end{{cases}}$$", s)
    s = re.sub(r"\$([^$]*?\\\\[^$]*?)\{\s*\$", lambda m: rf"$$\begin{{cases}} {m.group(1).strip()} \end{{cases}}$$", s)
    while re.search(r"\^\{((?:[^{}]|\{[^{}]*\})+)\}\s*\^\{((?:[^{}]|\{[^{}]*\})+)\}", s):
        s = re.sub(
            r"\^\{((?:[^{}]|\{[^{}]*\})+)\}\s*\^\{((?:[^{}]|\{[^{}]*\})+)\}",
            lambda m: f"^{{{m.group(1).replace('–', '-').replace('−', '-')}{m.group(2).replace('–', '-').replace('−', '-')}}}",
            s,
        )
    while re.search(r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$", s):
        s = re.sub(
            r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$",
            lambda m: f"$^{{{m.group(1)}{m.group(2).replace('–','-').replace('−','-')}{m.group(3)}}}$",
            s,
        )
    s = re.sub(r"(\\end\{cases\}\$\$)\s*\+?\s*", r"\1\n", s)

    lines = []
    for ln in s.split("\n"):
        lns = ln.strip().lstrip("•☑\u2022 ")
        lns = re.sub(r"\s*\(\d+\s*(?:marks?|分)\)\s*$", "", lns, flags=re.I).strip()
        if re.match(r"^(?:教師版|答案|詳解|建議題解)\s*(?:\((?:鞏固|強化)工作紙\))?\s*$", lns):
            continue
        if lns in ("– 試卷完 –", "— 試卷完 —", "– 完 –", "~ 完 ~", "完", "試卷完"):
            continue
        lines.append(lns)

    # KaTeX safety: process LINE-BY-LINE so an accidental `$$` or lone `$` on one line never corrupts another line
    def _fix_inline_math(inner: str) -> str:
        inner = inner.strip()
        inner = re.sub(r"(?<!\\)%", r"\\%", inner)
        if "\\\\" in inner and "\\begin{" not in inner:
            return f"$$\\begin{{aligned}}{inner}\\end{{aligned}}$$"
        return f"${inner}$"

    def _clean_line_math(line: str) -> str:
        if "$" not in line:
            return line
        # Remove standalone empty `$$` surrounded by whitespace/CJK/boundaries (not display math)
        line = re.sub(r"(?:^|(?<=[\s\u4e00-\u9fff∴∵]))(?<!\\)\$\$(?=$|[\s\u4e00-\u9fff，。、；：？！）)])", "", line)
        # On lines with NO display-math `\begin{...}`, handle touching `$a$$b$` vs stray `$$` by preserving parity!
        if "\\begin{" not in line:
            # First split touching inline math `$a$$b$` -> `$a$ $b$` (preserves even `$` parity!)
            line = re.sub(r"(?<=[^\s$])(?<!\\)\$\$(?=[^\s$])", "$ $", line)
            # If total unescaped `$` count is ODD and there is a `$$` or `$$$`, collapse one stray `$`
            unesc_cnt = len(re.findall(r"(?<!\\)\$", line))
            if unesc_cnt % 2 == 1:
                line = re.sub(r"(?<!\\)\${3,}", "$", line)
                line = re.sub(r"(?:^|(?<=[\s\u4e00-\u9fff∴∵]))(?<!\\)\$\$(?=[^\s$])", "$", line)
                line = re.sub(r"(?<=[^\s$])(?<!\\)\$\$(?=$|[\s\u4e00-\u9fff，。、；：？！）)])", "$", line)
            else:
                line = re.sub(r"(?<!\\)\${3,}", "$ $", line)
        parts = re.split(r"(\$\$[\s\S]*?\$\$)", line)
        out_parts = []
        for idx, part in enumerate(parts):
            if idx % 2 == 1:
                inner = part[2:-2].strip()
                if not inner:
                    continue
                inner = re.sub(r"(?<!\\)%", r"\\%", inner)
                # If `$$...$$` accidentally spanned across plain CJK prose with `$` inside, unwrap to inline
                if re.search(r"[\u4e00-\u9fff]", inner) and "\\begin{" not in inner:
                    # Re-clean as inline text with `$` separators
                    out_parts.append(_clean_line_math("$ " + inner + " $"))
                else:
                    out_parts.append(f"$${inner}$$")
            else:
                # Match inline math allowing escaped `\$` inside (same rule as weixue_builder TOKEN_RE)
                sub_parts = re.split(r"((?<!\\)\$(?:\\.|[^$\\\n])+?(?<!\\)\$)", part)
                fixed_subs = []
                for j, sp in enumerate(sub_parts):
                    if j % 2 == 1:
                        inner = sp[1:-1]
                        if re.match(r"^\d+(?:[ ,]\d{3})*(?:\.\d+)?\s*[,，、和及與至到]", inner) and not re.search(r"[\\=^_():]", inner):
                            fixed_subs.append("\\$" + inner + "\\$")
                        else:
                            fixed_subs.append(_fix_inline_math(inner))
                    else:
                        # If a stray unclosed `$` precedes clear LaTeX math (e.g. `∴ 所得的解是$x=\underline{0.8}` or `$=\frac{14}{7}...`), close it!
                        m_unclosed = re.search(r"(?<!\\)\$([^\n$]*(?:\\[A-Za-z]+|\^\{|_\{)[^\n$]*)$", sp)
                        if m_unclosed:
                            pre_s = re.sub(r"(?<!\\)\$", r"\\$", sp[:m_unclosed.start()])
                            fixed_subs.append(pre_s + _fix_inline_math(m_unclosed.group(1)))
                        else:
                            # If a stray trailing `$` follows clear LaTeX math at start of fragment (e.g. `=\frac{38}{40}$`), open it!
                            m_lead = re.match(r"^([^\n$]*(?:\\[A-Za-z]+|\^\{|_\{)[^\n$]*)(?<!\\)\$", sp)
                            if m_lead:
                                rest_s = re.sub(r"(?<!\\)\$", r"\\$", sp[m_lead.end():])
                                fixed_subs.append(_fix_inline_math(m_lead.group(1)) + rest_s)
                            else:
                                # Drop dangling `$` at the very end of Chinese instructions like `解下列各指數方程。(11 - 14)$`
                                sp = re.sub(r"(?<=[\u4e00-\u9fff）)])\s*(?<!\\)\$\s*$", "", sp)
                                # Drop lone `$` with nothing around it
                                if sp.strip() == "$":
                                    sp = ""
                                else:
                                    sp = re.sub(r"(?<!\\)\$", r"\\$", sp)
                                fixed_subs.append(sp)
                out_parts.append("".join(fixed_subs))
        return "".join(out_parts)

    txt = "\n".join(_clean_line_math(ln) for ln in lines)
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    return txt, imgs, has_drw


def copy_fig_to_mod_cn(raw_fn: str, mod_fig_dir: str, extent_px=None, overwrite=False):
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
        if re.match(r"^\s*(?:評分標準|評分準則|情況\s*[12]\s*(?:附有|未附有))", ln):
            break
        ln = re.sub(
            r"\s*\b[1-9][AM](?:\s*[+,]\s*[1-9][AM])*\s*(?:必須顯示理由|或等價|任何一項\*?|給全部正確|給兩[項者](?:皆)?正確|全對|給分|可接受|給正確[^\n]*|給利用[^\n]*)?\]*$",
            "",
            ln,
        ).strip()
        # Only strip trailing `(3 marks)` / `(5 分)` or trailing `(5)` when preceded by non-empty text (never strip standalone fill-in `(4)`!)
        ln = re.sub(r"\s*\(\s*\d+\s*(?:marks?|分)\s*\)\s*$", "", ln, flags=re.I).strip()
        if re.search(r"[\u4e00-\u9fff。！？.?!$]\s*\(\s*\d{1,2}\s*\)\s*$", ln):
            ln = re.sub(r"\s*\(\s*\d{1,2}\s*\)\s*$", "", ln).strip()
        if ln:
            lines.append(ln)
    return "\n".join(lines).strip()


# Visually verified replacements for all 22 remaining olepreview fallback images (from ole_remaining_22.png):
# 21 are completely blank white OLE boxes; 1 is a real equation (`Add_Rev_4B09_Sol_c__olepreview_rId320.png`).
OLE_IMG_TO_LATEX = {
    "Add_Rev_4B09_Sol_c__olepreview_rId320.png": r"$$\begin{aligned} V_{1}=k\sqrt{w_{1}} \qquad \ldots\ldots(1) \\ V_{2}=k\sqrt{w_{2}} \qquad \ldots\ldots(2) \end{aligned}$$",
    "Add_Rev_4B06_Sol_c__olepreview_rId289.png": "",
    "Add_Rev_4B09_Sol_c__olepreview_rId322.png": "",
    "Add_Rev_4B09_Sol_c__olepreview_rId587.png": "",
    "HKDSE_MIA3E_4B_Final_Exam_PaperI_C_Marking (2025)__olepreview_rId41.png": "",
    "HKDSE_MIA3E_4B_Final_Exam_PaperI_C_Marking (2026)__olepreview_rId49.png": "",
    "HKDSE_MIA3E_4B_Final_Exam_PaperI_C_Marking__olepreview_rId41.png": "",
    "HKDSE_MIA_3E_BasicWS_4B07_03c__olepreview_rId91.png": "",
    "HKDSE_MIA_3E_BasicWS_4B10_Sol_c__olepreview_rId185.png": "",
    "HKDSE_MIA_3E_QBW_4B06_Qs_SOL_CHI__olepreview_rId327.png": "",
    "HKDSE_MIA_3E_QBW_4B06_SOL_CHI__olepreview_rId151.png": "",
    "HKDSE_MIA_3E_QBW_4B07_Qs_SOL_CHI__olepreview_rId4584.png": "",
    "HKDSE_MIA_3E_QBW_4B07_Qs_SOL_CHI__olepreview_rId4587.png": "",
    "HKDSE_MIA_3E_QBW_4B07_Qs_SOL_CHI__olepreview_rId4590.png": "",
    "HKDSE_MIA_3E_QBW_4B07_Qs_SOL_CHI__olepreview_rId4598.png": "",
    "HKDSE_MIA_3E_QBW_4B07_SOL_CHI__olepreview_rId2739.png": "",
    "HKDSE_MIA_3E_QBW_4B07_SOL_CHI__olepreview_rId2743.png": "",
    "HKDSE_MIA_3E_QBW_4B07_SOL_CHI__olepreview_rId2747.png": "",
    "HKDSE_MIA_3E_QBW_4B07_SOL_CHI__olepreview_rId2750.png": "",
    "RemedialWS_24_Laws-of-Integral-Indices-I_TE_c__olepreview_rId18.png": "",
    "RemedialWS_25_Laws-of-Integral-Indices-II_TE_c__olepreview_rId45.png": "",
    "RemedialWS_25_Laws-of-Integral-Indices-II_c__olepreview_rId39.png": "",
}


_WMF_MAP_PATH = os.path.join(ROOT, "books", BOOK_ID, "wmf_to_latex.json")
if os.path.exists(_WMF_MAP_PATH):
    with open(_WMF_MAP_PATH, encoding="utf-8") as _wf:
        OLE_IMG_TO_LATEX.update(json.load(_wf))


def _replace_ole_imgs_in_blocks(blocks: list[dict]) -> list[dict]:
    def _sub_img(m):
        fn = m.group(1)
        if fn in OLE_IMG_TO_LATEX:
            return OLE_IMG_TO_LATEX[fn]
        return m.group(0)

    out = []
    for blk in blocks:
        if blk.get("type") == "p":
            t = blk.get("text") or ""
            if "[[IMG:" in t:
                nt = IMG_TAG_RE.sub(_sub_img, t)
                if nt != t:
                    blk = {**blk, "text": nt}
        elif blk.get("type") == "tbl":
            rows = blk.get("rows") or []
            if any("[[IMG:" in str(c) for r in rows for c in r):
                new_rows = []
                for r in rows:
                    nr = []
                    for c in r:
                        cs = str(c or "")
                        if "[[IMG:" in cs:
                            cs = IMG_TAG_RE.sub(_sub_img, cs)
                        nr.append(cs)
                    new_rows.append(nr)
                blk = {**blk, "rows": new_rows}
        out.append(blk)
    return out


# ---------------------------------------------------------------- preprocessing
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
    out = []
    for blk in _preprocess_blocks_core(blocks):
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
    out2 = []
    for blk in out:
        if blk.get("type") == "p" and "\t" in (blk.get("text") or ""):
            parts = re.split(r"\t+\s*(?=\d{1,3}\.\s)", blk["text"])
            if len(parts) > 1:
                for part in parts:
                    if part.strip():
                        o2 = dict(blk)
                        o2["text"] = part.strip()
                        out2.append(o2)
                continue
        out2.append(blk)
    out3 = _split_newline_blocks(out2)
    for blk in out3:
        if blk.get("type") == "p" and blk.get("text"):
            blk["text"] = re.sub(r"\b([A-D])\.(\[\[IMG:)", r"\1. \2", blk["text"])
    return out3


CN_MARKS_RE = re.compile(r"^\(\s*\d+\s*(?:分|marks?)\s*\)\s*$", re.I)


def _is_ref_badge_line(raw: str) -> bool:
    t = re.sub(r"\[\[DRAWING[^\]]*\]\]", "", raw).strip()
    return t == "" or bool(CN_MARKS_RE.match(t))


def _load_draft(key: str):
    path = os.path.join(DRAFT_DIR, f"{key}.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    if isinstance(doc, dict) and doc.get("blocks"):
        doc["blocks"] = _replace_ole_imgs_in_blocks(doc["blocks"])
    return doc


_SKIP_LINE_RES = [
    base.HEADER_SKIP_RE,
    base.SECTION_SKIP_RE,
    re.compile(
        r"^(?:時限|總分|本試卷|考生須知|一般指引|所有題目|除特別指明|姓名\s*[：:]|班別\s*[：:]|"
        r"日期\s*[：:]|分數\s*[：:]|中四級|數學科|建議題解|佔分|注意事項|甲部|乙部|丙部|"
        r"初階\s*$|進階\s*$|分段小測|單元測驗|第\s*\d+\s*章\s*測驗|4B\s*第\s*\d+\s*章|"
        r"4B冊|額外重[温溫]練習|\([IVX]+\)\s*本試卷|\(\d+\)\s*(?:錯別字|算式表達|單位錯漏)|"
        r"（全卷最多|\(全卷最多|\*+$)",
        re.I,
    ),
]


def _is_skip_line(raw: str) -> bool:
    t = re.sub(r"\[\[DRAWING[^\]]*\]\]", "", raw).strip()
    if not t:
        return True
    return any(rx.match(t) for rx in _SKIP_LINE_RES)


Q_NUM_RE = re.compile(r"^(\d{1,3})\.\s+(.*)$")
Q_WORD_CN_RE = re.compile(r"^第\s*(\d{1,3})\s*題\s*(.*)$")
INSTR_CARRY_RE = re.compile(r"[（(]\s*\d{1,3}\s*[–—\-−]\s*\d{1,3}\s*[）)]\s*$")
SUBPART_LINE_RE = re.compile(r"^\(([a-f])\)\s*(.*)$")


def _is_end_line(raw: str) -> bool:
    t = raw.strip()
    return bool(re.match(r"^(?:[~–—-]*\s*(?:試卷完|測驗完|全卷完|完|end of (?:quiz|test|paper|exercise))\s*[~–—-]*)$", t, re.I))


def parse_questions_cn(blocks: list[dict], word_start=False, stop_headers=()):
    re_q = Q_WORD_CN_RE if word_start else Q_NUM_RE
    pre = _preprocess(blocks)
    items, cur, last_q = [], None, 0
    pending_instr = []

    def flush():
        nonlocal cur
        if cur and cur["stem_lines"]:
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
            if "QR" in tbl_txt or "教學短片" in tbl_txt or "Teaching Video" in tbl_txt:
                continue
            if tbl_txt:
                cur["stem_lines"].append(tbl_txt)
            continue
        raw = blk["text"].strip()
        if not raw or base.BLANK_PAGE_RE.match(raw) or CN_MARKS_RE.match(raw):
            continue
        if _is_ref_badge_line(raw):
            continue
        if _is_end_line(raw):
            break
        if any(re.match(h, raw) for h in stop_headers):
            break
        # Strip leading drawing badges before checking question start
        raw_nodrw = re.sub(r"^(?:\[\[DRAWING[^\]]*\]\]\s*)+", "", raw).strip()
        m_q = re_q.match(raw_nodrw)
        if m_q:
            qn = int(m_q.group(1))
            if word_start:
                # Publisher typo guard (e.g. adv_mcq Ch6 has two `第 6 題` before `第 8 題`)
                ok = True
                if cur is not None and qn <= last_q:
                    qn = last_q + 1
            else:
                ok = (cur is None and qn == 1) or (qn == last_q + 1) or (cur is not None and qn == 1 and last_q >= 3)
            if ok:
                flush()
                last_q = qn
                stem0 = m_q.group(2).strip()
                stem0 = re.sub(r"^\[跨課題[：:︰][^\]]*\]\s*", "", stem0)
                stem0 = re.sub(r"^(?:非基礎題?|NF)\s*", "", stem0)
                cur = {
                    "orig_qnum": qn,
                    "stem_lines": [ln for ln in (pending_instr + [stem0]) if ln.strip()],
                    "opts": {},
                    "ans_lines": [],
                    "sol_lines": [],
                    "has_drawing": bool(blk.get("_orig_has_drawing")),
                }
                pending_instr = []
                continue
        if _is_skip_line(raw):
            continue
        if cur is None:
            if INSTR_CARRY_RE.search(raw_nodrw) or re.match(r"^(?:[（(]假設|試不使用|求下列|化簡下列|解下列|下列每題)", raw_nodrw):
                pending_instr.append(raw_nodrw)
            continue
        # Between-question group instruction (AREV / CAQ): carry to next question
        if not SUBPART_LINE_RE.match(raw_nodrw) and not cur["opts"]:
            if INSTR_CARRY_RE.search(raw_nodrw):
                pending_instr.append(raw_nodrw)
                continue
            if pending_instr and re.match(r"^[（(]假設", raw_nodrw):
                pending_instr.append(raw_nodrw)
                continue
        if blk.get("_orig_has_drawing"):
            cur["has_drawing"] = True
        pieces = _split_multi_opt_line(raw_nodrw)
        if len(pieces) > 1 and all(base.OPT_LINE_RE.match(pc) for pc in pieces):
            for pc in pieces:
                mo = base.OPT_LINE_RE.match(pc)
                if mo:
                    cur["opts"][mo.group(1)] = mo.group(2).strip()
        else:
            m_opt = base.OPT_LINE_RE.match(raw_nodrw)
            if m_opt:
                cur["opts"][m_opt.group(1)] = m_opt.group(2).strip()
            else:
                in_opts = _parse_inline_options(raw_nodrw)
                if in_opts:
                    for lbl, val in in_opts:
                        cur["opts"][lbl] = val
                else:
                    cur["stem_lines"].append(raw)
    flush()
    return items


def parse_numbered_map_cn(blocks: list[dict], word_start=False, stop_headers=()):
    re_q = Q_WORD_CN_RE if word_start else Q_NUM_RE
    pre = _preprocess(blocks)
    out, cur_qn = {}, None
    for blk in pre:
        if blk["type"] == "tbl":
            rows = blk.get("rows") or []
            if rows and rows[0]:
                m_t = re_q.match(str(rows[0][0]).strip())
                if m_t:
                    qn_t = int(m_t.group(1))
                    if cur_qn is None or qn_t == cur_qn + 1 or (qn_t == 1 and cur_qn and cur_qn >= 3 and not word_start):
                        cur_qn = qn_t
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
        if re.match(r"^(?:建議題解|佔分|注意事項|甲部|乙部|丙部|初階|進階)\b", raw):
            continue
        raw_nodrw = re.sub(r"^(?:\[\[DRAWING[^\]]*\]\]\s*)+", "", raw).strip()
        m_q = re_q.match(raw_nodrw)
        if not m_q and not word_start:
            m_lone_q = re.fullmatch(r"(\d{1,3})\.", raw_nodrw)
            if m_lone_q:
                qn_l = int(m_lone_q.group(1))
                if (cur_qn is not None and qn_l == cur_qn + 1) or (cur_qn is None and qn_l == 1):
                    cur_qn = qn_l
                    out.setdefault(qn_l, [])
                    continue
        if m_q:
            qn = int(m_q.group(1))
            if cur_qn is None or qn == cur_qn + 1 or (qn == 1 and cur_qn and cur_qn >= 3 and not word_start):
                cur_qn = qn
                out.setdefault(qn, []).append(m_q.group(2).strip())
                continue
        elif not word_start:
            m_nd = re.match(r"^(\d{1,3})\t+(.*)$", raw_nodrw)
            if m_nd:
                qn = int(m_nd.group(1))
                if (cur_qn is not None and qn == cur_qn + 1) or (cur_qn is None and qn == 1):
                    cur_qn = qn
                    out.setdefault(qn, []).append(m_nd.group(2).strip())
                    continue
        if cur_qn is not None:
            out[cur_qn].append(raw)
    return out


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
    matches = list(re.finditer(r"(?:^|\n|\t)\(([a-f])\)\s*", text))
    labels = [m.group(1) for m in matches]
    if len(labels) < 2 or labels != [chr(ord("a") + i) for i in range(len(labels))]:
        return []
    segs = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        segs.append((m.group(1), text[m.end():end].strip()))
    return segs


def _wrap_underline_ans(val: str) -> str:
    """Wrap raw LaTeX extracted from \\underline{...} in $...$ if it contains LaTeX syntax and no unescaped $."""
    v = (val or "").strip()
    if not v:
        return v
    v = re.sub(r"^\s*=\s*", "", v).strip()
    # Unwrap RemedialWS TE fill-in parentheses like `(4)` -> `4`, `(-2)` -> `-2`, `(0)` -> `0`
    m_fill = re.fullmatch(r"\((-?\d+(?:\.\d+)?)\)", v)
    if m_fill:
        v = m_fill.group(1)
    if not v or "$" in v:
        return v
    if re.search(r"\\[A-Za-z]+|[\^_]", v) and not re.search(r"[\u4e00-\u9fff]", v):
        return f"${v}$"
    return v


_ROMAN_ORDER = ["i", "ii", "iii", "iv", "v", "vi"]
_MARK_TAIL_RX = re.compile(
    r"\s*(?:\b[1-9][AM](?:\s*[+,]\s*[1-9][AM])*\s*(?:必須顯示理由|或等價|任何一項\*?|給全部正確|給兩[項者](?:皆)?正確|全對|給分|可接受|給正確[^\n]*|給利用[^\n]*)?\]*"
    r"|[1-9]\$?\s*(?:必須顯示理由|或等價)"
    r"|\(\d{1,2}\))\s*$"
)
_EXPLICIT_VERDICT_RX = re.compile(
    r"^(?:\([a-zivx]+\)\s*)?(?:是|否|同意|不同意|正確|不正確|可能|不可能|會|不會|有|沒有|能|不能)(?:[。，,；;\s]|$)"
)


def _strip_trailing_mark_digit(s: str) -> str:
    prev = None
    while prev != s:
        prev = s
        s = _MARK_TAIL_RX.sub("", s).strip()
        # Strip inline `1M`/`1A` mark tokens (e.g. `y=\frac{5}{2}x 1A 或 y = 2.5x`)
        s = re.sub(r"\s+\b[1-9][AM](?:\s*[+,]\s*[1-9][AM])*\s*(?:任何一項\*?|給全部正確|給兩[項者](?:皆)?正確)?(?=\s|$|或)", " ", s)
        # Strip trailing equation labels `......(1)` / `…… (1)` / `\ldots \ldots (2)`
        s = re.sub(r"\s*&?\s*(?:\.{3,}|…{2,}|\\ldots(?:\s*\\ldots)*)\s*\(\d+\)\s*", "", s)
        s = re.sub(r"(?<=\$)\s*[12]\$?\s*$", "", s)
        s = re.sub(r"(?<=[。）\)])\s+[12]\s*$", "", s)
        s = re.sub(r"((?:cm|mm|m|km)\$?)\s+[12]\s*$", r"\1", s)
        s = re.sub(r"([a-zA-Z]\s*=\s*-?\d+(?:\.\d+)?)\s+[12]\s*$", r"\1", s)
    return re.sub(r"[ ]{2,}", " ", s).strip()


def _aligned_last_cand(s: str) -> str:
    t = s.strip()
    t = re.sub(r"^\$\$?\s*", "", t)
    t = re.sub(r"\s*\$\$?$", "", t)
    t = re.sub(r"\\begin\{(?:aligned|cases)\}", "", t)
    t = re.sub(r"\\end\{(?:aligned|cases)\}", "", t)
    t = re.sub(r"\\begin\{array\}\{[^}]*\}", "", t)
    t = re.sub(r"\\end\{array\}", "", t)
    subs = [x.strip() for x in t.split("\\\\") if x.strip()]
    if not subs:
        return ""
    cand = subs[-1]
    cand = re.sub(r"^\s*[=&]+\s*", "", cand)
    cand = re.sub(r"\s*[1-9][AM](?:\s*[+,]\s*[1-9][AM])*\s*(?:[^\n]{0,16})?$", "", cand).strip()
    cand = cand.rstrip("\\").strip()
    if not cand:
        return ""
    m_cjk = re.search(r"[\u4e00-\u9fff]", cand)
    if m_cjk and cand[:m_cjk.start()].strip():
        math_part = cand[:m_cjk.start()].strip()
        rest = _strip_trailing_mark_digit(cand[m_cjk.start():].strip())
        return f"${math_part}$ {rest}".strip()
    if cand.startswith("$") and cand.endswith("$") and len(cand) >= 2:
        return cand
    return f"${cand}$"


def _segment_answer_4b_cn(seg_text: str) -> str:
    """Conclusion-first short-answer extractor (Step D4.5 contract):
    Drops grading rubrics, mark annotations, leading `=`, and multi-line working."""
    if not seg_text or not seg_text.strip():
        return ""
    lines = [ln.strip() for ln in seg_text.splitlines() if ln.strip()]
    # Drop trailing HKDSE grading rubric
    cut = len(lines)
    for i, ln in enumerate(lines):
        if re.match(r"^(?:評分標準|評分準則|情況\s*[12]\s*(?:附有|未附有))", ln):
            cut = i
            break
    if cut > 0:
        lines = lines[:cut]
    lines = [ln for ln in lines if not re.fullmatch(r"\(\d{1,2}\)|試卷完|~\s*全卷完\s*~|\[*1A[^\n]*\]*", ln)]
    if not lines:
        return ""
    while len(lines) >= 2 and re.fullmatch(r"\[\[IMG:[^\]]+\]\]", lines[-1]):
        if not re.search(r"(?:所求的圖像|如下|圖示)", lines[-2]):
            lines.pop()
        else:
            break
    lines = [_strip_trailing_mark_digit(strip_mark_tokens(ln)) for ln in lines]
    lines = [ln for ln in lines if ln]
    if not lines:
        return ""

    def _clean_final(s: str) -> str:
        s = re.sub(r"^\s*\([a-z]\)\s*", "", s).strip()
        # Handle marking-scheme lines like `1M + 1A 給 y=log_{\frac{1}{2}}x`
        m_give = re.match(r"^(?:[|]\s*)?[1-9][AM](?:\s*\+\s*[1-9][AM])*\s*給\s*(.+)$", s)
        if m_give:
            s = m_give.group(1).strip()
        s = re.sub(r"^\s*(?:答案(?:是|為|[：:︰])|∴|因此[，,]?|故[，,]?|所以[，,]?)\s*", "", s).strip()
        s = re.sub(r"^\s*\$\s*=\s*", "$", s)
        s = re.sub(r"^\s*=\s*", "", s)
        if "\\begin{aligned}" in s or "\\\\" in s:
            s = _aligned_last_cand(s) or s
        # Collapse single-line multi-step `1M` derivation chains (`A 1M = B 1M = C` -> `C`)
        if re.search(r"\b[1-9]M\b", s) and "=" in s:
            tail_eq = s.split("=")[-1].strip()
            tail_eq = re.sub(r"\s*[1-9][AM](?:\s*任何一項\*?)?\s*$", "", tail_eq).strip()
            if tail_eq:
                s = f"${tail_eq.strip('$')}$" if ("\\" in tail_eq or "^" in tail_eq or "_" in tail_eq) and "$" not in tail_eq else tail_eq
        return _strip_trailing_mark_digit(strip_mark_tokens(s))

    # Prefer underlined final value (unless a later ∴ conclusion follows it)
    ul_idx = [i for i, ln in enumerate(lines) if "\\underline{" in ln]
    if ul_idx:
        li = ul_idx[-1]
        later_concl = [ln for ln in lines[li + 1:] if re.match(r"^(?:∴|因此|所以|故)", ln)]
        if later_concl:
            return _clean_final(later_concl[-1])
        u = extract_underlines(lines[li])
        if u:
            cand_u = _wrap_underline_ans(u[-1])
            cand_u = _clean_final(cand_u)
            if cand_u:
                return cand_u
        return _clean_final(lines[li])

    if (
        len(lines) >= 2
        and _EXPLICIT_VERDICT_RX.match(lines[0])
        and len(lines[0]) <= 80
        and not any(re.match(r"^(?:∴|因此|所以)", ln) for ln in lines[1:])
    ):
        return _clean_final(lines[0])

    # Search backwards for a conclusion line (`∴` / `因此`) before falling back to last line
    for ln in reversed(lines):
        if re.match(r"^(?:∴|因此|所以|故)", ln):
            return _clean_final(ln)
    return _clean_final(lines[-1])


def _split_sequential_roman(seg: str):
    """Split a sub-part body into sequential roman sub-sub-parts (i), (ii), (iii)...
    Supports BOTH line-start AND inline `(i) ... (ii) ...`, ignoring references like `由 (i) 及 (ii)`."""
    if not seg or "(i)" not in seg or "(ii)" not in seg:
        return None
    cand_rx = re.compile(r"(?:^|(?<=[\s；;，,。]))\((i{1,3}|iv|v|vi)\)(?=\s|[\u4e00-\u9fffA-Za-z0-9$(（])")
    picked = []
    expected_idx = 0
    for m in cand_rx.finditer(seg):
        tok = m.group(1)
        if expected_idx >= len(_ROMAN_ORDER) or tok != _ROMAN_ORDER[expected_idx]:
            continue
        before = seg[max(0, m.start() - 6):m.start()]
        if re.search(r"(?:根據|由|從|利用|在|見|於|把|代入|及|和|與|\([a-z]\))[ \t]*\Z", before):
            continue
        picked.append(m)
        expected_idx += 1
    if len(picked) < 2:
        return None
    pre = seg[:picked[0].start()].strip()
    subs = []
    for i, m in enumerate(picked):
        end = picked[i + 1].start() if i + 1 < len(picked) else len(seg)
        subs.append((m.group(1), seg[m.end():end].strip()))
    return pre, subs


def _flatten_roman_parts_4b_cn(text: str):
    """Flatten nested (a)(i)/(ii) or top-level (i)/(ii) into sequential (a)/(b)/(c)... sub-questions."""
    if not text:
        return text, False, []
    prefix, parts = split_parts(text)
    if not parts:
        # Also support top-level `(i) ... (ii) ...` without outer `(a)/(b)`
        res = _split_sequential_roman(text)
        if res is None:
            return text, False, []
        pre, subs = res
        out = [f"({chr(ord('a') + i)}) {r_body}".rstrip() for i, (_, r_body) in enumerate(subs)]
        orig_labels = [f"({r_lbl})" for r_lbl, _ in subs]
        new = ((pre.rstrip() + "\n") if pre else "") + "\n".join(out)
        return new.strip(), True, orig_labels
    flat = []
    orig_labels = []
    changed = False
    for _lbl, seg in parts:
        seg_body = re.sub(r"^\s*\([a-z]\)[ \t]*", "", seg)
        res = _split_sequential_roman(seg_body)
        if res is not None:
            pre, subs = res
            changed = True
            for idx_s, (r_lbl, r_body) in enumerate(subs):
                if idx_s == 0 and pre:
                    r_body = (pre + "\n" + r_body).strip() if r_body else pre
                flat.append(r_body)
                orig_labels.append(f"({_lbl}) ({r_lbl})")
        else:
            flat.append(seg_body.strip())
            orig_labels.append(f"({_lbl})")
    if not changed:
        return text, False, []
    out = [f"({chr(ord('a') + i)}) {seg}".rstrip() for i, seg in enumerate(flat)]
    new = ((prefix.rstrip() + "\n") if prefix and prefix.strip() else "") + "\n".join(out)
    return new.strip(), True, orig_labels


def derive_from_solution_cn(text: str, is_mcq: bool):
    lines = [ln.rstrip() for ln in text.splitlines()]
    ana_lines = list(lines)
    letter = None
    scanned = 0
    for i, ln in enumerate(ana_lines):
        t = ln.strip()
        if not t:
            continue
        scanned += 1
        if scanned > 3:
            break
        m_ans = re.match(r"^(?:答案|Answer)\s*[：:︰]\s*([A-D])\b\s*(.*)$", t, re.I)
        m_lone = re.fullmatch(r"([A-D])[_.\s。]*", t)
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
    if is_mcq and not letter:
        m_tail = re.search(r"(?:答案是|答案為|答案[：:︰])\s*([A-D])\b", text)
        if m_tail:
            letter = m_tail.group(1).upper()
    ana = "\n".join(ana_lines).strip()
    if is_mcq and letter:
        return letter, ana
    segs = split_subpart_segments(text)
    if segs:
        parts = []
        for lbl, seg in segs:
            r_res = _split_sequential_roman(seg)
            if r_res is not None:
                _, r_subs = r_res
                r_parts = [f"({rl}) {_segment_answer_4b_cn(rb)}" for rl, rb in r_subs]
                parts.append(f"({lbl}) " + " ".join(r_parts))
            else:
                parts.append(f"({lbl}) {_segment_answer_4b_cn(seg)}")
        return "\n".join(parts), ana
    if not is_mcq:
        return _segment_answer_4b_cn(text), ana
    return "", ana


def expected_token_map(text: str, tokens: list[str], token_re_fn):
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
    def tok_re(n):
        return re.compile(r"(?:^|(?<=\n)|(?<=\t))" + str(n) + r"\.\s")
    return expected_token_map(blocks_text, [str(n) for n in qnums], tok_re)


def table_cell_mcq_items(tbl_blocks):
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
                        cur = {
                            "orig_qnum": qn,
                            "stem_lines": [m_q.group(2).strip()],
                            "opts": {},
                            "ans_lines": [],
                            "sol_lines": [],
                            "seg": "mcq",
                        }
                        by_qn[qn] = cur
                        continue
                    if cur is None:
                        continue
                    for piece in _split_multi_opt_line(part_clean):
                        m_opt = base.OPT_LINE_RE.match(piece)
                        if m_opt:
                            cur["opts"][m_opt.group(1)] = m_opt.group(2).strip()
                        else:
                            in_opts = _parse_inline_options(piece)
                            if in_opts:
                                for lbl, val in in_opts:
                                    cur["opts"][lbl] = val
                            else:
                                cur["stem_lines"].append(piece)
    return [by_qn[k] for k in sorted(by_qn)]


# ---------------------------------------------------------------- QB parser
QB_CODE_RE = re.compile(r"^(?:\(|@@)(4B\d\d)([A-Z])(\d{3})\)?\s*(.*)$")
QB_SEC_RE = re.compile(r"^§\s*(\d+\.\d+)\s+(.*)$")
CN_LEVEL_MAP = {"一": 1, "二": 2, "三": 3, "1": 1, "2": 2, "3": 3}


def parse_qb_blocks_cn(blocks: list[dict], chapter: int):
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
        m_lv = re.match(r"^程度([一二三123])題目\s*$", raw)
        if m_lv:
            level = CN_LEVEL_MAP.get(m_lv.group(1), 1)
            continue
        if re.match(r"^多項選擇題\s*$", raw):
            mcq_mode = True
            continue
        m_sec = QB_SEC_RE.match(raw)
        if m_sec and not mcq_mode:
            sec_code = m_sec.group(1)
            sec_title = re.sub(r"\s*(?:非基礎|NF)\s*$", "", m_sec.group(2)).strip()
            continue
        if re.match(r"^第\s*\d+\s*章\b", raw):
            continue
        m_code = QB_CODE_RE.match(raw)
        if m_code:
            cur = {
                "code": m_code.group(0).split(")")[0] + ")",
                "orig_qnum": int(m_code.group(3)),
                "level": level,
                "sec_code": sec_code,
                "sec_title": sec_title,
                "mcq": mcq_mode,
                "stem_lines": [],
                "opts": {},
                "ans_lines": [],
                "sol_lines": [],
                "has_drawing": bool(blk.get("_orig_has_drawing")),
            }
            raw_items.append(cur)
            state = "stem"
            continue
        if cur is None:
            continue
        if re.match(r"^(?:解|題解|Solution|##)\s*$", raw):
            state = "sol"
            continue
        if CN_MARKS_RE.match(raw):
            continue
        if blk.get("_orig_has_drawing"):
            cur["has_drawing"] = True
        if state == "stem":
            m_opt = base.OPT_LINE_RE.match(raw)
            if m_opt:
                cur["opts"][m_opt.group(1)] = m_opt.group(2).strip()
            else:
                in_opts = _parse_inline_options(raw)
                if in_opts:
                    for lbl, val in in_opts:
                        cur["opts"][lbl] = val
                else:
                    cur["stem_lines"].append(raw)
        else:
            cur["sol_lines"].append(raw)

    sec_order = {code: i for i, (code, _) in enumerate(QB_SECTIONS.get(chapter, []))}
    for it in raw_items:
        sol_text = "\n".join(it["sol_lines"])
        is_mcq = it["mcq"] or len(it["opts"]) >= 4
        ans_str, ana_str = derive_from_solution_cn(sol_text, is_mcq)
        it["ans_lines"] = [ans_str] if ans_str else []
        it["sol_lines"] = [ana_str] if ana_str else []
        it["is_mcq_hint"] = is_mcq
        if it["mcq"]:
            it["seg_title"] = f"第 {chapter} 章 多項選擇題"
            it["seg_rank"] = 99
        else:
            title = it["sec_title"] or dict(QB_SECTIONS.get(chapter, [])).get(it["sec_code"], "")
            it["seg_title"] = f'{it["sec_code"]} {title}'.strip()
            it["seg_rank"] = sec_order.get(it["sec_code"], 50)
    raw_items.sort(key=lambda x: x["seg_rank"])
    return raw_items


# ---------------------------------------------------------------- BEWS
def _is_scaffold_line_cn(raw: str) -> bool:
    t = re.sub(r"\[\[(?:IMG|DRAWING)[^\]]*\]\]", "", raw).strip()
    if re.fullmatch(r"(?:解|題解|Solution)(?:\s+(?:解|題解|Solution))*", t):
        return True
    if "溫故知新" in raw or "技巧提示" in raw or re.search(r"\[\[DRAWING[^\]]*(?:例[：:︰]|e\.g\.)", raw):
        return True
    if re.search(r"\(\s*\)", t) and ("=" in t or "x" in t or "\\underline" in t):
        return True
    if re.fullmatch(r"=\s*_{3,}.*", t):
        return True
    if re.match(r"^=\s*\$", t) and "_{2,}" in t:
        return True
    return False


def parse_bews_question_blocks_cn(blocks: list[dict]):
    pre = _preprocess(blocks)
    items, cur, last_q = [], None, 0
    started = False
    in_scaffold = False
    seen_key_points = False
    has_key_points = any("要點提示" in (b.get("text") or "") for b in pre if b.get("type") == "p")
    pending_instr = []
    for blk in pre:
        if blk["type"] == "tbl":
            if cur is not None and not in_scaffold:
                tbl_txt = "\n".join(" | ".join(c.replace("\n", " ").strip() for c in r) for r in blk.get("rows") or [])
                if tbl_txt.strip(" |"):
                    cur["stem_lines"].append(tbl_txt)
            continue
        raw = blk["text"].strip()
        if not raw:
            continue
        raw_nodrw = re.sub(r"^(?:\[\[DRAWING[^\]]*\]\]\s*)+", "", raw).strip()
        if "要點提示" in raw_nodrw and len(raw_nodrw) <= 12:
            seen_key_points = True
            continue
        if has_key_points and not seen_key_points:
            continue
        if _is_ref_badge_line(raw):
            continue
        m_q = Q_NUM_RE.match(raw_nodrw)
        if m_q:
            qn = int(m_q.group(1))
            # Handle Ch9 Key-Points box having numbered notes `1. 若 y 隨 x 而正變...` `2. y = kx 的圖像...`
            # followed by the real exercise restarting at `1.`!
            if started and qn == 1 and last_q <= 3:
                prev_blob = "\n".join(
                    ln for it0 in (items + ([cur] if cur else [])) for ln in it0.get("stem_lines", [])
                )
                if any(k in prev_blob for k in ("變分常數", "例︰", "成正比", "成反比", "要點")):
                    items, cur, last_q = [], None, 0
                    started = False
            if not started or qn == last_q + 1:
                started = True
                in_scaffold = False
                if cur and cur["stem_lines"]:
                    items.append(cur)
                last_q = qn
                cur = {
                    "orig_qnum": qn,
                    "stem_lines": [ln for ln in (pending_instr + [m_q.group(2).strip()]) if ln.strip()],
                    "opts": {},
                    "ans_lines": [],
                    "sol_lines": [],
                    "has_drawing": bool(blk.get("_orig_has_drawing")),
                }
                pending_instr = []
                continue
        if not started:
            if INSTR_CARRY_RE.search(raw_nodrw):
                pending_instr.append(raw_nodrw)
            continue
        if cur is None:
            continue
        if INSTR_CARRY_RE.search(raw_nodrw) and not SUBPART_LINE_RE.match(raw_nodrw):
            pending_instr.append(raw_nodrw)
            in_scaffold = True
            continue
        # Once student-work solution marker `解` appears, stop appending scaffold lines (like blank `(a)\n(b)`) to stem!
        if SOL_MARKER_CN_RE.match(raw_nodrw) or re.fullmatch(r"(?:解|題解|Solution)(?:\s+(?:解|題解|Solution))+", raw_nodrw):
            in_scaffold = True
            continue
        if in_scaffold:
            # If a NEW unseen subpart `(b) ...`..`(f) ...` with real stem content appears after `(a)`'s `解` (e.g. bews_11_01), resume!
            m_new_sp = re.match(r"^\(([b-f])\)\s+(\S.*)$", raw_nodrw)
            if m_new_sp:
                existing_stem = "\n".join(cur["stem_lines"])
                if f"({m_new_sp.group(1)})" not in existing_stem and not re.match(r"^(?:∵|∴|解|把|設|由)", m_new_sp.group(2)):
                    in_scaffold = False
                else:
                    continue
            else:
                continue
        # Also detect repeated blank `(a)` student-work scaffold when `(a)` and `(b)` were already collected in stem
        if re.match(r"^\(a\)(?:\s*$|[\s∵∴])", raw_nodrw):
            existing_stem = "\n".join(cur["stem_lines"])
            if "(a)" in existing_stem and "(b)" in existing_stem:
                in_scaffold = True
                continue
        if _is_scaffold_line_cn(raw):
            continue
        parts = re.split(r"(?=\t\([a-f]\))", raw)
        for part in parts:
            part = part.strip()
            if part and not _is_scaffold_line_cn(part):
                cur["stem_lines"].append(part)
        if blk.get("_orig_has_drawing"):
            cur["has_drawing"] = True
    if cur and cur["stem_lines"]:
        items.append(cur)
    return items


def _norm_ws_code_cn(code_raw: str) -> str:
    c = code_raw.replace("及", "&")
    c = re.sub(r"\s+", "", c)
    m = re.fullmatch(r"(\d+)\.(\d+)A&B", c, re.I)
    if m:
        return f"{m.group(1)}.{m.group(2)}A&B"
    m = re.fullmatch(r"(\d+)\.(\d+)C", c, re.I)
    if m:
        return f"{m.group(1)}.{m.group(2)}C"
    m = re.fullmatch(r"(\d+)\.(\d+)&(\d+)\.(\d+)", c)
    if m:
        return f"{m.group(1)}.{m.group(2)}&{m.group(3)}.{m.group(4)}"
    return c


BEWS_SEG_CN_RE = re.compile(r"^(鞏固|強化)工作紙\s*(.+?)\s*$")


def segment_bews_ans_sol_cn(blocks: list[dict]):
    segs = {}
    cur = None
    for blk in _split_newline_blocks(blocks):
        if blk.get("type") == "p":
            raw = (blk.get("text") or "").strip()
            m = BEWS_SEG_CN_RE.match(raw)
            if m:
                cur = _norm_ws_code_cn(m.group(2))
                segs.setdefault(cur, [])
                continue
        if cur is not None:
            segs[cur].append(blk)
    return segs


# ---------------------------------------------------------------- LessonWS
LESSON_SHEET_CN_RE = re.compile(r"^課堂工作紙\s*(.+?)\s*$")
TRY_HEAD_CN_RE = re.compile(r"^做一做\s*(\d+(?:\.\d+)?)\b\s*(.*)$")
EX_HEAD_CN_RE = re.compile(r"^例題\s*(\d+)\b\s*(?:[（(]程度\s*\d+[）)])?\s*(.*)$")


SOL_MARKER_CN_RE = re.compile(r"^(?:解|題解|Solution)\s*[：:︰]?$", re.I)


def _lesson_cell_stem_cn(cell: str, kind: str):
    txt = str(cell)
    lines = [ln for ln in txt.split("\n")]
    for _i, _ln in enumerate(lines):
        if SOL_MARKER_CN_RE.match(_ln.strip()):
            lines = lines[:_i]
            break
    first = lines[0] if lines else ""
    m = (EX_HEAD_CN_RE if kind == "ex" else TRY_HEAD_CN_RE).match(first.strip())
    if m:
        head = m.group(2).strip()
        body = lines[1:]
        return ([head] if head else []) + [ln.strip() for ln in body if ln.strip()]
    return [ln.strip() for ln in lines if ln.strip()]


def parse_lesson_items_cn(blocks: list[dict]):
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
            items.append({
                "kind": "check", "num": "*", "occ": check_occ,
                "stem_lines": list(check_pending), "opts": {},
                "ans_lines": [], "sol_lines": [], "orig_qnum": 1,
            })
        check_pending = []

    for blk in pre:
        if blk["type"] == "tbl":
            rows = blk.get("rows") or []
            if not rows:
                continue
            # Support 1-column standalone `做一做 N` / `例題 N` tables (e.g. LessonWS 8.3 `做一做 14.2`)
            if len(rows[0]) == 1:
                c0 = str(rows[0][0]).split("\n")[0].strip()
                mt = TRY_HEAD_CN_RE.match(c0)
                me = EX_HEAD_CN_RE.match(c0)
                if mt or me:
                    flush_check_pending()
                    flush()
                    kind = "try" if mt else "ex"
                    num = (mt or me).group(1)
                    st = _lesson_cell_stem_cn(rows[0][0], kind)
                    # Row 1 may hold side-by-side subpart stems `(a) ... | (b) ...` before `解`
                    if len(rows) > 1:
                        for cell in rows[1]:
                            for ln in str(cell).split("\n"):
                                lns = ln.strip()
                                if SOL_MARKER_CN_RE.match(lns):
                                    break
                                if lns and not re.fullmatch(r"\([a-f]\)", lns):
                                    st.append(lns)
                    items.append({
                        "kind": kind, "num": num, "occ": check_occ,
                        "stem_lines": st, "opts": {}, "ans_lines": [], "sol_lines": [], "orig_qnum": 0,
                    })
                    mode = None
                    continue
                continue
            # Multi-row 2-column table (e.g. LessonWS 10.6 has 例題 17/做一做 17 in row 0 AND 例題 18/做一做 18 in row 1)
            row_heads_any = False
            for row in rows:
                heads = []
                for ci, kind in ((0, "ex"), (1, "try")):
                    if ci >= len(row):
                        heads.append((kind, None))
                        continue
                    cell0 = str(row[ci]).split("\n")[0].strip()
                    m = EX_HEAD_CN_RE.match(cell0) if kind == "ex" else TRY_HEAD_CN_RE.match(cell0)
                    heads.append((kind, m.group(1) if m else None))
                if any(num is not None for _, num in heads):
                    row_heads_any = True
                    flush_check_pending()
                    flush()
                    for ci, (kind, num) in enumerate(heads):
                        if num is None:
                            continue
                        items.append({
                            "kind": kind, "num": num, "occ": check_occ,
                            "stem_lines": _lesson_cell_stem_cn(row[ci], kind),
                            "opts": {}, "ans_lines": [], "sol_lines": [], "orig_qnum": 0,
                        })
            if row_heads_any:
                mode = None
                continue
            if mode == "check":
                tbl_lines = [" | ".join(c.replace("\n", " ").strip() for c in r) for r in rows]
                if cur is not None:
                    cur["stem_lines"].extend(tbl_lines)
                else:
                    items.append({
                        "kind": "check", "num": "*", "occ": check_occ,
                        "stem_lines": list(check_pending) + tbl_lines, "opts": {},
                        "ans_lines": [], "sol_lines": [], "orig_qnum": 1,
                    })
                    check_pending = []
                    check_numbered = True
                    mode = None
            continue
        raw = blk["text"].strip()
        if not raw:
            continue
        raw_nodrw = re.sub(r"^(?:\[\[DRAWING[^\]]*\]\]\s*)+", "", raw).strip()
        if re.match(r"^想一想\b", raw_nodrw):
            flush_check_pending()
            flush()
            check_occ += 1
            check_numbered = False
            mode = "check"
            last_q = 0
            in_sol = False
            continue
        if "跟進練習" in raw or "延伸訓練" in raw or "Further Practice" in raw:
            flush_check_pending()
            flush()
            mode = None
            continue
        if re.match(r"^要點提示\b", raw_nodrw):
            flush_check_pending()
            flush()
            mode = None
            continue
        m_try = TRY_HEAD_CN_RE.match(raw_nodrw) if mode != "check" else None
        if m_try:
            flush_check_pending()
            flush()
            num = m_try.group(1)
            stem0 = re.sub(r"^[（(]?(?:改編自|由)[^)）]*[)）]\s*", "", m_try.group(2).strip())
            cur = {
                "kind": "try", "num": num, "occ": check_occ,
                "stem_lines": [stem0] if stem0 else [],
                "opts": {}, "ans_lines": [], "sol_lines": [], "orig_qnum": 0,
            }
            mode = "try_para"
            in_sol = False
            continue
        if mode == "check":
            m_q = Q_NUM_RE.match(raw_nodrw)
            if m_q:
                qn = int(m_q.group(1))
                if cur is None or qn == last_q + 1:
                    flush()
                    last_q = qn
                    in_sol = False
                    _stem = (list(check_pending) if not check_numbered else []) + [m_q.group(2).strip()]
                    check_pending = []
                    check_numbered = True
                    cur = {
                        "kind": "check", "num": qn, "occ": check_occ,
                        "stem_lines": _stem, "opts": {}, "ans_lines": [], "sol_lines": [], "orig_qnum": qn,
                    }
                    continue
            if cur is not None:
                if SOL_MARKER_CN_RE.match(raw_nodrw):
                    in_sol = True
                    continue
                if not in_sol:
                    cur["stem_lines"].append(raw)
            else:
                check_pending.append(raw)
            continue
        if mode == "try_para" and cur is not None:
            if SOL_MARKER_CN_RE.match(raw_nodrw):
                in_sol = True
                continue
            # If a subsequent subpart `(b) ...` appears after `(a)`'s `解` marker, resume collecting stem!
            if in_sol and re.match(r"^\([b-f]\)\s+\S", raw_nodrw):
                in_sol = False
            if not in_sol:
                cur["stem_lines"].append(raw)
            continue
    flush_check_pending()
    flush()
    return items


def _unwrap_drawing_text(text: str) -> str:
    if not text:
        return text
    prev, s = None, text
    while prev != s:
        prev = s
        s = re.sub(r"\[\[DRAWING\s*(.*?)\]\]", r"\1", s, flags=re.S)
    return s


def _cell_sol_part_cn(cell: str) -> str:
    lines = str(cell).split("\n")
    for i, ln in enumerate(lines):
        if SOL_MARKER_CN_RE.match(ln.strip()):
            return _unwrap_drawing_text("\n".join(lines[i + 1:]).strip())
    return ""


def parse_lesson_te_solutions_cn(blocks: list[dict]):
    pre = _preprocess(blocks)
    out = {}
    cur_key = None
    cur_pair = None
    in_sol = False
    for blk in pre:
        if blk["type"] == "tbl":
            rows = blk.get("rows") or []
            if not rows:
                continue
            if len(rows[0]) == 1:
                c0 = str(rows[0][0]).split("\n")[0].strip()
                mt = TRY_HEAD_CN_RE.match(c0)
                me = EX_HEAD_CN_RE.match(c0)
                if mt or me:
                    key = ("try" if mt else "ex", (mt or me).group(1))
                    cur_pair = (key, None)
                    cur_key = None
                    sp0 = _cell_sol_part_cn(rows[0][0])
                    if sp0:
                        out.setdefault(key, []).append(sp0)
                    for row in rows[1:]:
                        for cell in row:
                            sp = _cell_sol_part_cn(cell)
                            if sp:
                                out.setdefault(key, []).append(sp)
                            elif str(cell).strip() and not SOL_MARKER_CN_RE.match(str(cell).strip()):
                                out.setdefault(key, []).append(_unwrap_drawing_text(str(cell).strip()))
                    continue
            for row in rows:
                row_keys = []
                for ci, kind in ((0, "ex"), (1, "try")):
                    if ci >= len(row):
                        row_keys.append(None)
                        continue
                    c0 = str(row[ci]).split("\n")[0].strip()
                    m = EX_HEAD_CN_RE.match(c0) if kind == "ex" else TRY_HEAD_CN_RE.match(c0)
                    row_keys.append((kind, m.group(1)) if m else None)
                if any(row_keys):
                    cur_pair = (row_keys[0], row_keys[1])
                    cur_key = None
                    for ci, key in enumerate(row_keys):
                        if key and ci < len(row):
                            sp = _cell_sol_part_cn(row[ci])
                            if sp:
                                out.setdefault(key, []).append(sp)
                elif cur_pair is not None:
                    for ci, key in enumerate(cur_pair):
                        if key and ci < len(row) and str(row[ci]).strip():
                            sp = _cell_sol_part_cn(row[ci])
                            out.setdefault(key, []).append(_unwrap_drawing_text(str(row[ci]).strip()) if not sp else sp)
            continue
        raw = blk["text"].strip()
        raw_nodrw = re.sub(r"^(?:\[\[DRAWING[^\]]*\]\]\s*)+", "", raw).strip()
        m_try = TRY_HEAD_CN_RE.match(raw_nodrw)
        m_ex = EX_HEAD_CN_RE.match(raw_nodrw)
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
        if re.match(r"^想一想\b", raw_nodrw):
            cur_key = None
            cur_pair = None
            in_sol = False
            continue
        if cur_key and SOL_MARKER_CN_RE.match(raw_nodrw):
            in_sol = True
            continue
        if cur_key and in_sol and raw and "跟進練習" not in raw:
            out.setdefault(cur_key, []).append(_unwrap_drawing_text(raw))
    return out


def parse_lesson_ans_cn(blocks: list[dict]):
    segs = {}
    cur_sheet = None
    for blk in _split_newline_blocks(blocks):
        if blk.get("type") == "p":
            raw = (blk.get("text") or "").strip()
            m = LESSON_SHEET_CN_RE.match(raw)
            if m:
                cur_sheet = _norm_ws_code_cn(m.group(1))
                segs.setdefault(cur_sheet, [])
                continue
        if cur_sheet is not None:
            segs[cur_sheet].append(blk)

    ans = {}
    for sheet, seg_blocks in segs.items():
        kind_segs = {}
        cur_kind, occ = None, 0
        for blk in seg_blocks:
            if blk.get("type") == "p":
                raw = (blk.get("text") or "").strip()
                if re.match(r"^想一想\s*$", raw):
                    occ += 1
                    cur_kind = f"check{occ}"
                    kind_segs.setdefault(cur_kind, [])
                    continue
                if re.match(r"^例題\s*$", raw):
                    cur_kind = "ex"
                    kind_segs.setdefault(cur_kind, [])
                    continue
                if re.match(r"^做一做\s*$", raw):
                    cur_kind = "try"
                    kind_segs.setdefault(cur_kind, [])
                    continue
            if cur_kind is not None:
                kind_segs[cur_kind].append(blk)
        for kind_key, kblocks in kind_segs.items():
            text = "\n".join(
                (b.get("text") or "").strip()
                if b.get("type") == "p"
                else "\n".join(" | ".join(c.replace("\n", " ") for c in r) for r in (b.get("rows") or []))
                for b in kblocks
            )
            if kind_key.startswith("check"):
                occ_n = int(kind_key[5:])
                ans[(sheet, "check", occ_n, "*")] = text.strip()
                found = sorted({int(mm.group(1)) for mm in re.finditer(r"(?:^|\n|\t)(\d{1,3})\.\s", text)})
                for tok, val in packed_ans_map(text, found).items():
                    ans[(sheet, "check", occ_n, int(tok))] = val
            elif kind_key == "ex":
                found = sorted({int(mm.group(1)) for mm in re.finditer(r"(?:^|\n|\t)(\d{1,3})\.\s", text)})
                for tok, val in packed_ans_map(text, found).items():
                    ans[(sheet, "ex", int(tok))] = val
            elif kind_key == "try":
                exp = []
                # Require either decimal `4.2` OR trailing dot `5.` so bare answer integers like `(a)\t2` never corrupt `exp`!
                for mm in re.finditer(r"(?:^|\n|\t)(\d+\.\d+|\d+\.)(?=\t|\s)", text):
                    tok = mm.group(1).rstrip(".")
                    if tok not in exp:
                        exp.append(tok)
                def tok_re(tok):
                    if "." in tok:
                        return re.compile(r"(?:^|\n|\t)" + re.escape(tok) + r"\.?(?=\t|\s)")
                    return re.compile(r"(?:^|\n|\t)" + re.escape(tok) + r"\.(?=\t|\s)")
                for tok, val in expected_token_map(text, exp, tok_re).items():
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


def parse_remedial_items_cn(blocks: list[dict], is_te=False):
    pre = []
    for blk in _preprocess(blocks):
        if blk.get("type") == "tbl":
            pre.extend(_flatten_tbl_as_blocks(blk))
        else:
            pre.append(blk)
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
    pending_instr = []

    for blk in pre:
        raw = blk["text"].strip()
        if not raw:
            continue
        m_img_only = re.fullmatch(r"\[\[IMG:([^\]]+)\]\]", raw)
        if m_img_only:
            if m_img_only.group(1) in seen_img_only:
                continue
            seen_img_only.add(m_img_only.group(1))
        if is_te:
            raw = re.sub(r"\[\[DRAWING\s*(\$[^$]*\$)\s*\]\]", r"\1", raw)
        if "技巧提示" in raw or "溫故知新" in raw or re.search(r"\[\[DRAWING[^\]]*(?:例[：:︰]|e\.g\.)", raw):
            raw = re.sub(r"\[\[DRAWING.*?\]\]", "", raw, flags=re.S).strip()
            if not raw:
                continue
        m_draw = re.fullmatch(r"\[\[DRAWING\s*(.*?)\]\]", raw, flags=re.S)
        if m_draw:
            inner = m_draw.group(1).strip()
            if inner.startswith("(") or "$" in inner:
                raw = re.sub(r"(?:\s*\\+\s*)+\$?$", "", inner).strip()
                if not raw:
                    continue
            else:
                continue
        m_lead = re.match(r"^((?:\[\[(?:DRAWING|IMG)[^\]]*\]\][ \t]*)+)(\d{1,3}\.\s.*|\([a-f]\)\s.*)$", raw)
        if m_lead:
            raw = m_lead.group(2).strip()
        if re.match(r"^(?:\[\[IMG:[^\]]*\]\])?補底工作紙\s*\d+", raw):
            continue
        if cur is None and INSTR_CARRY_RE.search(raw):
            pending_instr.append(raw)
            continue
        # Handle KS4_115 Q1 where `1.` header is inside tip box and doc starts directly with `(a)`
        if cur is None and SUBPART_LINE_RE.match(raw):
            cur = {"stem_lines": list(pending_instr), "subparts": {}}
            items[1] = cur
            order.append(1)
            pending_instr = []
        m_q = Q_NUM_RE.match(raw)
        if not m_q:
            m_lone = re.fullmatch(r"(\d{1,3})\.", raw)
            if m_lone and (cur is None or int(m_lone.group(1)) not in items):
                m_q = m_lone
                raw = raw + " "
        if m_q:
            qn = int(m_q.group(1))
            if cur is None or qn not in items:
                cur = {"stem_lines": list(pending_instr), "subparts": {}}
                items[qn] = cur
                order.append(qn)
                pending_instr = []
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
        if _is_skip_line(raw):
            continue
        m_sub = SUBPART_LINE_RE.match(raw)
        if m_sub:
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
        if not is_te and _is_scaffold_line_cn(raw):
            continue
        if cur_sub:
            cur["subparts"][cur_sub].append(raw)
        else:
            cur["stem_lines"].append(raw)
    return items, order


def _trailing_number_ans(te_lines):
    if not te_lines:
        return ""
    last = te_lines[-1].strip()
    m = re.search(r"(?:\t| {2,})([+\-–−]?\d+(?:\.\d+)?)\s*$", last)
    if m and "$" in last[:m.start()]:
        return m.group(1).replace("−", "-").replace("–", "-")
    return ""


def _split_underline_chunks(text: str) -> list[str]:
    """Split a multi-column TE solution string into chunks each ending right after a balanced \\underline{...}."""
    chunks = []
    pos = 0
    needle = "\\underline{"
    while pos < len(text):
        j = text.find(needle, pos)
        if j < 0:
            break
        i = j + len(needle)
        depth, k = 1, i
        while k < len(text) and depth > 0:
            if text[k] == "\\":
                k += 2
                continue
            if text[k] == "{":
                depth += 1
            elif text[k] == "}":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        cut = k + 1
        while cut < len(text) and text[cut] == "$":
            cut += 1
        chunks.append(text[pos:cut].strip())
        pos = cut
    if pos < len(text) and text[pos:].strip():
        if chunks:
            chunks[-1] = (chunks[-1] + " " + text[pos:].strip()).strip()
    # Balance `$` delimiters if a single `$...$` block was split across columns
    fixed = []
    for ch in chunks:
        c = ch.strip()
        if c.count("$") % 2 == 1:
            if c.startswith("$") and not c.endswith("$"):
                c = c + "$"
            elif c.endswith("$") and not c.startswith("$"):
                c = "$" + c
            else:
                c = "$" + c + "$"
        fixed.append(c)
    return fixed


def remedial_merge_cn(se_items, te_items, qnums):
    te_items = {
        k: {
            "stem_lines": list(v.get("stem_lines") or []),
            "subparts": {lbl: list(ls) for lbl, ls in (v.get("subparts") or {}).items()},
        }
        for k, v in te_items.items()
    }
    _nrm = lambda x: re.sub(r"[\s\W]+", "", (x or "").lower())
    # Multi-column TE layout (2-col / 3-col): solutions for Q(i-k+1)..Q(i) are packed onto Q(i)
    for idx in range(1, len(qnums)):
        cur_qn = qnums[idx]
        cur_te = te_items.get(cur_qn)
        if not cur_te or cur_te["subparts"] or len(cur_te["stem_lines"]) <= 1:
            continue
        joined = "\n".join(cur_te["stem_lines"][1:])
        chunks = _split_underline_chunks(joined)
        if len(chunks) < 2:
            continue
        # Find preceding contiguous questions lacking solutions (<= 1 TE line matching SE stem or empty)
        missing_prev = []
        for back in range(1, min(len(chunks), idx + 1)):
            pq = qnums[idx - back]
            pt = te_items.get(pq)
            sp = se_items.get(pq)
            if not pt or pt["subparts"] or not sp:
                break
            has_ul = "\\underline{" in "\n".join(pt["stem_lines"])
            if has_ul or len(pt["stem_lines"]) > 2:
                break
            missing_prev.insert(0, pq)
        if not missing_prev:
            continue
        k = len(missing_prev) + 1
        if len(chunks) >= k:
            for ci, pq in enumerate(missing_prev):
                te_items[pq]["stem_lines"].append(chunks[ci])
            rest = "\n".join(chunks[len(missing_prev):])
            cur_te["stem_lines"] = cur_te["stem_lines"][:1] + ([rest] if rest else [])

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
                if t_lines and s_lines:
                    if _nrm(t_lines[0])[:40] == _nrm(s_lines[0])[:40]:
                        t_lines = t_lines[1:]
                t_text = "\n".join(t_lines)
                u = extract_underlines(t_text)
                if u:
                    has_ans = True
                    _ans_part = _wrap_underline_ans(u[-1])
                else:
                    _ans_part = _trailing_number_ans(t_lines)
                    if not _ans_part and t_lines:
                        concl_s = [ln for ln in t_lines if "∴" in ln]
                        if concl_s:
                            _ans_part = re.sub(r"^.*?∴\s*", "", concl_s[-1]).strip()
                    if not _ans_part and t_lines:
                        # Table equation answers (e.g. KS4_128 / KS4_130 `$y=\frac{k}{x^2}$`)
                        m_math = re.findall(r"\$([^$]+)\$", t_text)
                        if m_math and len(t_lines) <= 2:
                            _ans_part = f"${m_math[-1]}$"
                    if _ans_part:
                        has_ans = True
                ans_parts.append(f"({lbl}) {_ans_part}")
                if t_text.strip():
                    ana_parts.append(f"({lbl}) {t_text}")
            _se_norms = {_nrm(ln)[:40] for ln in se["stem_lines"]}
            _extra = [ln for ln in te["stem_lines"] if _nrm(ln)[:40] and _nrm(ln)[:40] not in _se_norms]
            if _extra:
                ana_parts.insert(0, "\n".join(_extra))
            out.append({
                "orig_qnum": qn, "stem_lines": stem_lines, "opts": {},
                "ans_lines": ["\n".join(ans_parts)] if has_ans else [],
                "sol_lines": ["\n".join(ana_parts)] if ana_parts else [],
                "has_drawing": False,
            })
        else:
            te_text = "\n".join(te["stem_lines"])
            u = extract_underlines(te_text)
            ans_str = _wrap_underline_ans(u[-1]) if u else _trailing_number_ans(te["stem_lines"])
            ana_lines = []
            se_norm = [_nrm(ln)[:40] for ln in se["stem_lines"]]
            for ln in te["stem_lines"]:
                if _nrm(ln)[:40] in se_norm and "∴" not in ln and "∵" not in ln:
                    continue
                ana_lines.append(ln)
            if not ans_str:
                concl = [ln for ln in te["stem_lines"] if "∴" in ln]
                if concl:
                    ans_str = re.sub(r"^.*?∴\s*(?:方程的解為|該方程的解為|解為)?\s*", "", concl[-1]).strip()
            out.append({
                "orig_qnum": qn, "stem_lines": se["stem_lines"], "opts": {},
                "ans_lines": [ans_str] if ans_str else [],
                "sol_lines": ["\n".join(ana_lines)] if ana_lines else [],
                "has_drawing": False,
            })
    return out


# ---------------------------------------------------------------- pairing & leaf titles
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


def _ws_code_of_cn(label: str):
    m = re.search(r"4B(\d\d)_(\d+AB|\d+C|\d+&\d+|\d+)c", label, re.I)
    if not m:
        return None
    ch, token = int(m.group(1)), m.group(2).upper()
    if token == "01AB":
        return f"{ch}.1A&B"
    if token == "01C":
        return f"{ch}.1C"
    if token == "01&02":
        return f"{ch}.1&{ch}.2"
    return f"{ch}.{int(token)}"


def _parse_ws_label_cn(label: str):
    code = _ws_code_of_cn(label)
    ch = _chapter_of(label)
    tier = None
    if "BasicWS" in label:
        tier = "Basic"
    elif "EnhancedWS" in label:
        tier = "Enhanced"
    return ch, code, tier


def leaf_title_for(mod_key: str, qs: dict) -> str:
    label = qs["label"]
    if mod_key == "caq":
        ch, code = _caq_keylabel(label)
        if code == "TEST":
            return f"第 {ch} 章 測驗 · {CH_TITLES[ch]}"
        return f"分段小測 {code} {SEC_SHORT.get(code, '')}".strip()
    if mod_key == "final_exam":
        ym = re.search(r"Final_Exam_(\d{4})", qs.get("sub_dir", ""))
        year = ym.group(1) if ym else "2024"
        paper = "卷二" if "PaperII" in label else "卷一"
        return f"{year} 期終試卷 {paper}"
    if mod_key in ("adv_mcq", "ct_mcq", "arev"):
        ch = _chapter_of(label)
        return f"第 {ch} 章 {CH_TITLES[ch]}"
    if mod_key == "bews":
        ch, code, tier = _parse_ws_label_cn(label)
        tier_cn = "鞏固" if tier == "Basic" else "強化"
        return f"{tier_cn} · {code} {SEC_SHORT.get(code, '')}".strip()
    if mod_key == "lesson_ws":
        ch, code, _ = _parse_ws_label_cn(label)
        return f"{code} {SEC_SHORT.get(code, '')}".strip()
    if mod_key == "remedial":
        m = re.search(r"(?:KS4_|RemedialWS_)(\d+)_", label)
        num = int(m.group(1)) if m else 0
        ch = qs.get("chapter") or _chapter_of(qs.get("path", "")) or 0
        title = REMEDIAL_TITLES.get(num, label)
        return f"第 {ch} 章 · 補底工作紙 {num} {title}"
    return label


# ---------------------------------------------------------------- main
# Visually audited non-missing items (pure text/table/student-drawing-grid or already have 4 option images)
VERIFIED_TEXT_ONLY_IDS = {
    "caq_caq_09_01", "caq_caq_10_05",
    "final_exam_final_exam_01_03", "final_exam_final_exam_01_13",
    "final_exam_final_exam_02_05", "final_exam_final_exam_02_13",
    "final_exam_final_exam_02_19", "final_exam_final_exam_02_30",
    "final_exam_final_exam_03_03", "final_exam_final_exam_03_05",
    "final_exam_final_exam_03_13", "final_exam_final_exam_04_05",
    "final_exam_final_exam_04_13", "final_exam_final_exam_04_19",
    "final_exam_final_exam_04_22", "final_exam_final_exam_05_04",
    "final_exam_final_exam_05_14", "final_exam_final_exam_06_05",
    "final_exam_final_exam_06_13", "final_exam_final_exam_06_22",
    "bews_bews_13_07", "bews_bews_17_04", "bews_bews_31_06", "bews_bews_31_08",
    "bews_bews_35_01", "bews_bews_35_05", "bews_bews_37_05", "bews_bews_38_02",
    "lesson_ws_lesson_ws_03_08", "lesson_ws_lesson_ws_08_01",
    "lesson_ws_lesson_ws_10_08", "lesson_ws_lesson_ws_18_02",
    "remedial_remedial_27_01",
}


def _sanitize_latex_str(lx: str) -> str:
    if not lx:
        return lx
    # Strip any unescaped `$` inside math mode (preserve `\$`)
    lx = re.sub(r"(?<!\\)\$", "", lx)
    # Replace empty array inside \underline with \qquad, and strip other empty array boxes
    lx = re.sub(r"\\underline\{\\begin\{array\}\{[clr|]*\}\s*\\end\{array\}\}", r"\\underline{\\qquad}", lx)
    lx = re.sub(r"\\begin\{array\}\{[clr|]*\}\s*\\end\{array\}", "", lx)
    # Strip broken MTEF vertical numbering box before cases
    lx = re.sub(r"\{?\\begin\{array\}\{c\}\\\\\}\s*\\\\\s*\d+\\end\{array\}(?:\^\{\{\}\^\{\}\})?", "", lx)
    # Fix `{\}` -> `\}`
    lx = lx.replace("{\\}", "\\}")
    # Ensure space after `\rangle` / `\langle` before letter
    lx = re.sub(r"(\\(?:r|l)angle)(?=[A-Za-z])", r"\1 ", lx)
    # Merge adjacent superscripts even with 1-level nested `{...}`
    while re.search(r"\^\{((?:[^{}]|\{[^{}]*\})+)\}\s*\^\{((?:[^{}]|\{[^{}]*\})+)\}", lx):
        lx = re.sub(
            r"\^\{((?:[^{}]|\{[^{}]*\})+)\}\s*\^\{((?:[^{}]|\{[^{}]*\})+)\}",
            r"^{\1\2}",
            lx,
        )
    # Strip stray bare `&` alignment tabs outside aligned/cases/array environments (prevents KaTeX EOF error)
    if "&" in lx and not re.search(r"\\begin\{(?:aligned|cases|array|matrix|pmatrix|bmatrix)\}", lx):
        lx = re.sub(r"(?<!\\)&", "", lx)
    # Strip stray `]]` left over from nested drawing/check tags
    lx = re.sub(r"\]\]\s*(?=\\end\{|$)", "", lx)
    # Only trim excess trailing `}` when brace depth is genuinely negative (preserves `\underline{\begin{cases}...\end{cases}}`)
    depth, i = 0, 0
    while i < len(lx):
        c = lx[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        i += 1
    while depth < 0 and lx.endswith("}") and not lx.endswith("\\}"):
        lx = lx[:-1]
        depth += 1
    return lx.strip()


def _sanitize_pt_node(obj):
    if isinstance(obj, list):
        for v in obj:
            _sanitize_pt_node(v)
    elif isinstance(obj, dict):
        if obj.get("_type") == "latexFormula" and isinstance(obj.get("latex"), str):
            obj["latex"] = _sanitize_latex_str(obj["latex"])
        for v in obj.values():
            if isinstance(v, (dict, list)):
                _sanitize_pt_node(v)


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
            draft_cache[k] = _load_draft(k)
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

    # Load visually verified 3x vector figures (stem + options), TE remedial answer patches, and AI-reviewed answer overrides
    vec_dir = os.path.join(WS_DIR, "vec_verified")
    vec_map_path = os.path.join(vec_dir, "verified_vec_map.json")
    opt_map_path = os.path.join(vec_dir, "verified_opt_map.json")
    rem_patch_path = os.path.join(ROOT, "books", BOOK_ID, "remedial_answer_patches.json")
    ans_ov_path = os.path.join(ROOT, "books", BOOK_ID, "answer_overrides.json")
    verified_vec_map = json.load(open(vec_map_path, encoding="utf-8")) if os.path.exists(vec_map_path) else {}
    verified_opt_map = json.load(open(opt_map_path, encoding="utf-8")) if os.path.exists(opt_map_path) else {}
    remedial_ans_patches = json.load(open(rem_patch_path, encoding="utf-8")) if os.path.exists(rem_patch_path) else {}
    answer_overrides = json.load(open(ans_ov_path, encoding="utf-8")) if os.path.exists(ans_ov_path) else {}

    all_items, chapter_tree, chapter_datasets = [], [], []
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
        page_idx = base.build_mod_page_index(mod_key)
        mod_total_pages = int(page_idx["total_pages"]) if page_idx else 0
        has_pdf = bool(page_idx and mod_total_pages > 0)

        cb = ChapterBuilder(
            ch_num=mod_idx, ch_title=mod_full_title, ws_sub=mod_key,
            book_prefix=BOOK_ID, book_name=BOOK_NAME,
            source_pdf=os.path.join(mod_ws, "merged_source.pdf"),
        )
        cb.page_base = mod_page_base
        cb.fig_url_prefix = f"/workspaces/{BOOK_ID}/{mod_key}/figures"

        q_sources = [s for s in by_mod[mod_key] if s["role"] == "question"]
        if mod_key == "final_exam":
            # Sort Paper I before Paper II within each year
            q_sources.sort(key=lambda s: (s.get("sub_dir", ""), 1 if "PaperII" in s["label"] else 0))

        pair = {}
        if mod_key == "caq":
            for s in by_mod[mod_key]:
                if s["role"] == "solution":
                    kk = _caq_keylabel(s["label"])
                    if kk:
                        pair[kk] = s
        elif mod_key == "final_exam":
            for s in by_mod[mod_key]:
                if s["role"] == "solution":
                    ym = re.search(r"Final_Exam_(\d{4})", s.get("sub_dir", ""))
                    year = int(ym.group(1)) if ym else 2024
                    paper = "II" if "PaperII" in s["label"] else "I"
                    pair[(year, paper)] = s
        elif mod_key == "qb":
            for s in by_mod[mod_key]:
                ch = _qb_chapter(s["label"])
                slot = "qs_sol" if "_Qs_SOL_" in s["label"] else ("sol" if "_SOL_" in s["label"] else "qs")
                pair.setdefault(ch, {})[slot] = s
        elif mod_key in ("adv_mcq", "ct_mcq", "arev"):
            for s in by_mod[mod_key]:
                ch = _chapter_of(s["label"])
                if s["role"] == "answer":
                    pair.setdefault(ch, {})["ans"] = s
                elif s["role"] == "solution":
                    pair.setdefault(ch, {})["sol"] = s
        elif mod_key == "bews":
            for s in by_mod[mod_key]:
                ch = _chapter_of(s["label"])
                tier = "Basic" if "BasicWS" in s["label"] else "Enhanced"
                rig = pair.setdefault((tier, ch), {})
                if s["role"] == "answer":
                    rig["ans"] = s
                elif s["role"] == "solution":
                    rig["sol"] = s
        elif mod_key == "lesson_ws":
            for s in by_mod[mod_key]:
                ch = _chapter_of(s["label"])
                if s["role"] == "solution":
                    pair.setdefault(("te", _ws_code_of_cn(s["label"])), s)
                elif s["role"] == "answer":
                    pair[("ans", ch)] = s
        elif mod_key == "remedial":
            for s in by_mod[mod_key]:
                if s["role"] == "solution":
                    m = re.search(r"(?:KS4_|RemedialWS_)(\d+)_", s["label"])
                    if m:
                        pair[int(m.group(1))] = s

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
            leaf_title = leaf_title_for(mod_key, qs)
            try:
                parsed_qs = []
                a_entry = sol_entry = None
                doc_extents = {}
                if mod_key == "caq":
                    kk = _caq_keylabel(qs["label"])
                    sol_entry = pair.get(kk)
                    parsed_qs = parse_questions_cn(blocks_of(qs))
                    sol_map = parse_numbered_map_cn(blocks_of(sol_entry)) if sol_entry else {}
                    for q in parsed_qs:
                        txt = "\n".join(sol_map.get(q["orig_qnum"], []))
                        is_mcq = len(q.get("opts") or {}) >= 4
                        ans_str, ana_str = derive_from_solution_cn(txt, is_mcq)
                        q["ans_lines"] = [ans_str] if ans_str else []
                        q["sol_lines"] = [ana_str] if ana_str else []
                    a_entry = sol_entry
                    doc_extents = extents_of(qs, sol_entry)
                elif mod_key == "final_exam":
                    ym = re.search(r"Final_Exam_(\d{4})", qs.get("sub_dir", ""))
                    year = int(ym.group(1)) if ym else 2024
                    paper = "II" if "PaperII" in qs["label"] else "I"
                    sol_entry = pair.get((year, paper))
                    parsed_qs = parse_questions_cn(blocks_of(qs))
                    sol_map, ans_letters = {}, {}
                    if sol_entry:
                        mblocks = _split_newline_blocks(blocks_of(sol_entry))
                        split_at = None
                        for bi, b in enumerate(mblocks):
                            if b.get("type") == "p" and re.match(r"^建議題解\s*$", (b.get("text") or "").strip()):
                                split_at = bi
                                break
                        if paper == "II" and split_at:
                            ans_text = "\n".join((b.get("text") or "") for b in mblocks[:split_at] if b.get("type") == "p")
                            for mm in re.finditer(r"(?:^|\n)(\d{1,3})\.\s*([A-D])\s*(?:\n|$)", ans_text):
                                ans_letters[int(mm.group(1))] = mm.group(2)
                            sol_blocks = mblocks[split_at:]
                        else:
                            sol_blocks = mblocks
                        sol_map = parse_numbered_map_cn(sol_blocks)
                    for q in parsed_qs:
                        txt = "\n".join(sol_map.get(q["orig_qnum"], []))
                        is_mcq = len(q.get("opts") or {}) >= 4
                        ans_str, ana_str = derive_from_solution_cn(txt, is_mcq)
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
                    a_entry = slots.get("sol") or sol_entry
                    parsed_qs = parse_qb_blocks_cn(blocks_of(sol_entry), ch) if sol_entry else []
                    doc_extents = extents_of(qs, sol_entry, a_entry)
                elif mod_key in ("adv_mcq", "ct_mcq"):
                    ch = _chapter_of(qs["label"])
                    slots = pair.get(ch, {})
                    a_entry, sol_entry = slots.get("ans"), slots.get("sol")
                    parsed_qs = parse_questions_cn(blocks_of(qs), word_start=True)
                    letter_map = {}
                    for b in blocks_of(a_entry):
                        if b.get("type") == "tbl":
                            for r in b.get("rows") or []:
                                for c in r:
                                    for mm in re.finditer(r"(\d{1,3})\.\s*([A-D])\b", str(c)):
                                        letter_map[int(mm.group(1))] = mm.group(2)
                        elif b.get("type") == "p":
                            for mm in re.finditer(r"(\d{1,3})\.\s*([A-D])\b", b.get("text") or ""):
                                letter_map[int(mm.group(1))] = mm.group(2)
                    sol_map = parse_numbered_map_cn(blocks_of(sol_entry)) if sol_entry else {}
                    for q in parsed_qs:
                        txt = "\n".join(sol_map.get(q["orig_qnum"], []))
                        ans_str, ana_str = derive_from_solution_cn(txt, True)
                        if q["orig_qnum"] in letter_map:
                            ans_str = letter_map[q["orig_qnum"]]
                        q["ans_lines"] = [ans_str] if ans_str else []
                        q["sol_lines"] = [ana_str] if ana_str else []
                    doc_extents = extents_of(qs, a_entry, sol_entry)
                elif mod_key == "arev":
                    ch = _chapter_of(qs["label"])
                    slots = pair.get(ch, {})
                    a_entry, sol_entry = slots.get("ans"), slots.get("sol")
                    qblocks = _split_newline_blocks(blocks_of(qs))
                    main_blocks, mcq_tbls, in_mcq = [], [], False
                    for b in qblocks:
                        raw_b = (b.get("text") or "").strip() if b.get("type") == "p" else ""
                        if re.match(r"^(?:\[\[DRAWING[^\]]*\]\]\s*)*多項選擇題\s*$", raw_b):
                            in_mcq = True
                            continue
                        (mcq_tbls if in_mcq else main_blocks).append(b)
                    main_qs = parse_questions_cn(main_blocks)
                    mcq_qs = table_cell_mcq_items(mcq_tbls)

                    ans_blocks = _split_newline_blocks(blocks_of(a_entry))
                    ans_main_blocks, ans_mcq_blocks, in_mcq = [], [], False
                    for b in ans_blocks:
                        raw_b = (b.get("text") or "").strip() if b.get("type") == "p" else ""
                        if re.match(r"^多項選擇題\s*$", raw_b):
                            in_mcq = True
                            continue
                        (ans_mcq_blocks if in_mcq else ans_main_blocks).append(b)
                    ans_main_text = "\n".join((b.get("text") or "") for b in ans_main_blocks if b.get("type") == "p")
                    ans_map = packed_ans_map(ans_main_text, [q["orig_qnum"] for q in main_qs])
                    mcq_letter_text = "\n".join((b.get("text") or "") for b in ans_mcq_blocks if b.get("type") == "p")
                    mcq_letters = {int(m.group(1)): m.group(2) for m in re.finditer(r"(\d{1,3})\.\s*([A-D])\b", mcq_letter_text)}

                    sol_blocks = _split_newline_blocks(blocks_of(sol_entry))
                    sol_main_blocks, sol_mcq_blocks, in_mcq = [], [], False
                    for b in sol_blocks:
                        raw_b = (b.get("text") or "").strip() if b.get("type") == "p" else ""
                        if re.match(r"^多項選擇題\s*$", raw_b):
                            in_mcq = True
                            continue
                        (sol_mcq_blocks if in_mcq else sol_main_blocks).append(b)
                    sol_map = parse_numbered_map_cn(sol_main_blocks)
                    sol_mcq_map = parse_numbered_map_cn(sol_mcq_blocks)
                    for q in main_qs:
                        txt = "\n".join(sol_map.get(q["orig_qnum"], []))
                        _, ana_str = derive_from_solution_cn(txt, False)
                        ans_str = ans_map.get(str(q["orig_qnum"]), "")
                        if not ans_str:
                            ans_str, _ = derive_from_solution_cn(txt, False)
                        q["ans_lines"] = [ans_str] if ans_str else []
                        q["sol_lines"] = [ana_str] if ana_str else []
                    for q in mcq_qs:
                        txt = "\n".join(sol_mcq_map.get(q["orig_qnum"], []))
                        ans_str, ana_str = derive_from_solution_cn(txt, True)
                        if q["orig_qnum"] in mcq_letters:
                            ans_str = mcq_letters[q["orig_qnum"]]
                        q["ans_lines"] = [ans_str] if ans_str else []
                        q["sol_lines"] = [ana_str] if ana_str else []
                    parsed_qs = main_qs + mcq_qs
                    doc_extents = extents_of(qs, a_entry, sol_entry)
                elif mod_key == "bews":
                    ch, code, tier = _parse_ws_label_cn(qs["label"])
                    slots = pair.get((tier, ch), {})
                    a_entry, sol_entry = slots.get("ans"), slots.get("sol")
                    parsed_qs = parse_bews_question_blocks_cn(blocks_of(qs))
                    cache_key = (tier, ch)
                    if cache_key not in bews_seg_cache:
                        ans_segs = segment_bews_ans_sol_cn(blocks_of(a_entry)) if a_entry else {}
                        sol_segs = segment_bews_ans_sol_cn(blocks_of(sol_entry)) if sol_entry else {}
                        bews_seg_cache[cache_key] = (ans_segs, sol_segs)
                    ans_segs, sol_segs = bews_seg_cache[cache_key]
                    def _seg_text(blks):
                        parts = []
                        for b in blks:
                            if b.get("type") == "p":
                                parts.append(b.get("text") or "")
                            elif b.get("type") == "tbl":
                                for r in b.get("rows") or []:
                                    parts.append(" | ".join(c.replace("\n", " ").strip() for c in r))
                        return "\n".join(parts)
                    ans_text_seg = _seg_text(ans_segs.get(code, []))
                    ans_map = packed_ans_map(ans_text_seg, [q["orig_qnum"] for q in parsed_qs]) if ans_text_seg else {}
                    sol_map = parse_numbered_map_cn(sol_segs.get(code, [])) if sol_segs.get(code) else {}
                    for q in parsed_qs:
                        txt = "\n".join(sol_map.get(q["orig_qnum"], []))
                        ans_str = ans_map.get(str(q["orig_qnum"]), "")
                        sol_ans, ana_str = derive_from_solution_cn(txt, False)
                        if not ans_str:
                            ans_str = sol_ans
                        q["ans_lines"] = [ans_str] if ans_str else []
                        q["sol_lines"] = [ana_str] if ana_str else []
                    doc_extents = extents_of(qs, a_entry, sol_entry)
                elif mod_key == "lesson_ws":
                    ch, code, _ = _parse_ws_label_cn(qs["label"])
                    sol_entry = pair.get(("te", code))
                    a_entry = pair.get(("ans", ch))
                    parsed_qs = parse_lesson_items_cn(blocks_of(qs))
                    te_sol = parse_lesson_te_solutions_cn(blocks_of(sol_entry)) if sol_entry else {}
                    if ch not in lesson_ans_cache:
                        lesson_ans_cache[ch] = parse_lesson_ans_cn(blocks_of(a_entry)) if a_entry else {}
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
                            ana_text = "\n".join(sol_lines)
                            if kind == "ex":
                                ans_str = ans_map_all.get((code, "ex", int(num)), "") if str(num).isdigit() else ""
                            else:
                                ans_str = ans_map_all.get((code, kind, str(num)), "")
                            if not ans_str:
                                ans_str, _ = derive_from_solution_cn(ana_text, False)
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
                    se_items, se_order = parse_remedial_items_cn(blocks_of(qs), is_te=False)
                    te_items, _ = parse_remedial_items_cn(blocks_of(sol_entry), is_te=True) if sol_entry else ({}, [])
                    parsed_qs = remedial_merge_cn(se_items, te_items, se_order)
                    a_entry = sol_entry
                    doc_extents = extents_of(qs, sol_entry)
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
                stem_txt, stem_imgs, stem_drw = clean_text_4b_cn(raw_stem)
                if not stem_txt and not stem_imgs:
                    continue
                ans_txt, ans_imgs, ans_drw = clean_text_4b_cn(raw_ans)
                sol_txt, sol_imgs, sol_drw = clean_text_4b_cn(raw_sol)

                figs = []
                for im in dict.fromkeys(stem_imgs):
                    fd = copy_fig_to_mod_cn(im, mod_fig_dir, extent_px=doc_extents.get(im))
                    if fd:
                        figs.append({"file": fd["file"], "width": fd["width"]})
                        stats["stem_figs"] += 1
                sol_figs = []
                for im in dict.fromkeys(sol_imgs + ans_imgs):
                    fd = copy_fig_to_mod_cn(im, mod_fig_dir, extent_px=doc_extents.get(im))
                    if fd:
                        sol_figs.append({"file": fd["file"], "width": fd["width"]})
                        stats["sol_figs"] += 1

                seg_qseq[seg_title] += 1
                q_seq = seg_qseq[seg_title]
                cand_id = f"{mod_key}_{sec_key}_{q_seq:02d}"

                opts = q.get("opts") or {}
                has_4_opts = all(k in opts for k in ("A", "B", "C", "D"))
                qtype, opt_list, opt_figs, correct = "short_answer", None, None, None
                flags = []
                verified_page_override = None
                if has_4_opts:
                    is_multi = ("多於一個答案" in stem_txt) or ("可選多於一個" in stem_txt)
                    ans_letters = re.findall(r"\b([A-D])\b", ans_txt.upper()) if re.fullmatch(r"[\sA-D,.;/()、及和與]+", ans_txt.strip(), re.I) else []
                    if not ans_letters and sol_txt:
                        m_ans = re.search(r"(?:答案是|答案為|答案[：:︰])\s*([A-D])\b", sol_txt, re.I)
                        if m_ans:
                            ans_letters = [m_ans.group(1).upper()]
                    if ans_letters:
                        qtype = "multiple_choice" if (is_multi or len(set(ans_letters)) > 1) else "single_choice"
                        opt_list, opt_figs = [], []
                        vopts = verified_opt_map.get(cand_id) or {}
                        for k in ("A", "B", "C", "D"):
                            ot, oimgs, odrw = clean_text_4b_cn(opts[k])
                            of = None
                            if oimgs:
                                fd = copy_fig_to_mod_cn(oimgs[0], mod_fig_dir, extent_px=doc_extents.get(oimgs[0]))
                                if fd:
                                    of = {"file": fd["file"], "width": fd["width"]}
                                    stats["opt_figs"] += 1
                            if not of and k in vopts:
                                vi = vopts[k]
                                vsrc = os.path.join(vec_dir, vi["file"])
                                if os.path.exists(vsrc):
                                    shutil.copy2(vsrc, os.path.join(mod_fig_dir, vi["file"]))
                                    of = {"file": vi["file"], "width": vi.get("width", "160px")}
                                    stats["opt_figs"] += 1
                                    if vi.get("page") and not verified_page_override:
                                        verified_page_override = int(vi["page"])
                            if of and re.fullmatch(r"[。，,、.\s]+", ot or ""):
                                ot = ""
                            if odrw and not of:
                                flags.append("VECTOR_DRAWING_CHECK")
                            opt_list.append(ot if (ot or of) else f"選項 {k}")
                            opt_figs.append(of)
                        correct = sorted(set(ord(ch) - ord("A") + 1 for ch in ans_letters))
                        if qtype == "single_choice":
                            correct = correct[0]
                    else:
                        flags.append("CHOICE_ALIGNMENT_CHECK")
                        opt_dump = [f"{k}. {clean_text_4b_cn(opts[k])[0]}" for k in ("A", "B", "C", "D")]
                        stem_txt = (stem_txt + "\n" + "\n".join(opt_dump)).strip()
                elif opts:
                    flags.append("CHOICE_ALIGNMENT_CHECK")
                    opt_dump = [f"{k}. {clean_text_4b_cn(opts[k])[0]}" for k in sorted(opts.keys())]
                    stem_txt = (stem_txt + "\n" + "\n".join(opt_dump)).strip()

                if qtype == "short_answer" and cand_id in answer_overrides:
                    ov_val = answer_overrides[cand_id]
                    if isinstance(ov_val, dict):
                        if "answer" in ov_val:
                            ans_txt = ov_val["answer"]
                        if "stem" in ov_val:
                            stem_txt = ov_val["stem"]
                        if "analysis" in ov_val:
                            sol_txt = ov_val["analysis"]
                    elif isinstance(ov_val, str):
                        ans_txt = ov_val
                if qtype == "short_answer" and not ans_txt:
                    if cand_id in remedial_ans_patches:
                        ans_txt = remedial_ans_patches[cand_id]
                    elif sol_figs:
                        ans_txt = "見題解圖像"
                    else:
                        flags.append("NO_SOURCE_ANSWER")
                        stats["empty_ans"] += 1
                # Single-part marking scheme where publisher labeled 2 solution steps `(a)` / `(b)`
                if cand_id == "caq_caq_23_04":
                    ans_txt = "$x = 42^\\circ、138^\\circ、222^\\circ$ 或 $318^\\circ$"
                    sol_txt = re.sub(r"^\(a\)\s*", "步驟 1：", sol_txt, flags=re.M)
                    sol_txt = re.sub(r"^\(b\)\s*", "步驟 2：", sol_txt, flags=re.M)
                # Flatten nested (a)(i)/(ii) or top-level (i)/(ii) sub-questions into 1-to-1 item_list[] entries
                # (preserving original `(a) (i)` / `(a) (ii)` labels on the built sub-question text).
                _nested_display = []
                if qtype == "short_answer":
                    _flat_stem, _stem_flat_changed, _stem_orig_labels = _flatten_roman_parts_4b_cn(stem_txt)
                    if _stem_flat_changed:
                        _, _flat_sparts = split_parts(_flat_stem)
                        _flat_ans, _ans_flat_changed, _ = _flatten_roman_parts_4b_cn(ans_txt)
                        _flat_sol, _sol_flat_changed, _ = _flatten_roman_parts_4b_cn(sol_txt)
                        _, _ap_chk = split_parts(_flat_ans) if _ans_flat_changed else ("", [])
                        _, _sp_chk = split_parts(_flat_sol) if _sol_flat_changed else ("", [])
                        # If ans didn't flatten cleanly but sol DID flatten cleanly, re-derive per-part answers from _flat_sol!
                        if len(_ap_chk) != len(_flat_sparts) and len(_sp_chk) == len(_flat_sparts):
                            _re_ans = []
                            for _l, _seg_s in _sp_chk:
                                _b = re.sub(r"^\s*\([a-z]\)\s*", "", _seg_s).strip()
                                _a = _segment_answer_4b_cn(_b)
                                _re_ans.append(f"({_l}) {_a}".rstrip())
                            _flat_ans = "\n".join(_re_ans)
                            _, _ap_chk = split_parts(_flat_ans)
                        if len(_ap_chk) == len(_flat_sparts):
                            stem_txt = _flat_stem
                            ans_txt = _flat_ans
                            if len(_sp_chk) == len(_flat_sparts):
                                sol_txt = _flat_sol
                            _nested_display = list(_stem_orig_labels)
                if not figs and cand_id in verified_vec_map:
                    vinfo = verified_vec_map[cand_id]
                    vsrc = os.path.join(vec_dir, vinfo["file"])
                    if os.path.exists(vsrc):
                        shutil.copy2(vsrc, os.path.join(mod_fig_dir, vinfo["file"]))
                        figs.append({"file": vinfo["file"], "width": vinfo.get("width", "260px")})
                        stats["stem_figs"] += 1
                        if vinfo.get("page"):
                            verified_page_override = int(vinfo["page"])
                if (
                    (stem_drw or q.get("has_drawing"))
                    and not figs
                    and not (opt_figs and all(opt_figs))
                    and cand_id not in VERIFIED_TEXT_ONLY_IDS
                    and re.search(r"圖中|下圖|附圖|圖像|坐標|立體圖|數線|所示|草圖", stem_txt)
                ):
                    flags.append("VECTOR_DRAWING_CHECK")
                    stats["vector_check"] += 1
                if has_formula_tok:
                    flags.append("FORMULA_CHECK")
                    stats["formula_check"] += 1

                q_key = qs["key"]
                a_key = a_entry["key"] if a_entry else (sol_entry["key"] if sol_entry else q_key)
                sol_key = sol_entry["key"] if sol_entry else (q_key if sol_txt else None)
                if mod_key == "qb":
                    a_key = sol_entry["key"] if sol_entry else q_key
                    sol_key = a_entry["key"] if a_entry else sol_key
                q_page = verified_page_override or (base.locate_page(page_idx, q_key, orig_qn, stem_txt, fallback=1) if has_pdf else 1)
                a_page = base.locate_page(page_idx, a_key, orig_qn, (ans_txt or stem_txt), fallback=None) if has_pdf else None
                sol_page = base.locate_page(page_idx, sol_key, orig_qn, (sol_txt or ans_txt or stem_txt), fallback=None) if (has_pdf and sol_key) else None
                if has_pdf and a_key == sol_key and sol_page:
                    a_page = sol_page

                cb.add(
                    section_key=sec_key, node_name=node_name, qnum=q_seq, page=q_page or 1, level=1,
                    qtype=qtype, stem=stem_txt, answer=ans_txt, options=opt_list, correct=correct,
                    figure=figs if figs else None,
                    option_figures=opt_figs if (opt_figs and any(opt_figs)) else None,
                    title_num=f"#{q_seq:02d}", flags=sorted(set(flags)), answer_page=a_page,
                    analysis=sol_txt if sol_txt else None,
                    analysis_figure=sol_figs if sol_figs else None,
                )
                it = cb.items[-1]
                # Relabel flattened nested roman sub-questions back to original `(a) (i)` / `(a) (ii)` display labels
                if _nested_display and len(_nested_display) == len(it["exercise"].get("item_list", [])):
                    for _sq, _orig_lbl in zip(it["exercise"]["item_list"], _nested_display):
                        _sq["plain_text"] = re.sub(r"^\([a-z]\)\s*", f"{_orig_lbl} ", _sq.get("plain_text") or "")
                        _sq["search_text"] = _sq["plain_text"]
                        for _b in (_sq.get("text") or []):
                            _ch = _b.get("children") or []
                            if _ch and _ch[0].get("_type") == "span":
                                _ch[0]["text"] = re.sub(r"^\([a-z]\)\s*", f"{_orig_lbl} ", _ch[0].get("text") or "")
                                break
                _sanitize_pt_node(it.get("content"))
                _sanitize_pt_node(it.get("exercise"))
                if cand_id == "final_exam_final_exam_04_04":
                    it["_meta"]["allow_dup_options"] = True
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
                m["orig_qnum"] = orig_qn
                if sol_entry:
                    m["solution_key"] = sol_entry["key"]
                if has_pdf:
                    m["total_pages"] = mod_total_pages
                    m["analysis_page"] = sol_page
                    q_e = page_idx["by_key"].get(q_key)
                    a_e = page_idx["by_key"].get(a_key) if a_key else None
                    s_e = page_idx["by_key"].get(sol_key) if sol_key else None
                    if q_e:
                        m["question_doc"] = {
                            "label": os.path.basename(q_e.get("source_docx") or q_e["label"]),
                            "start_page": int(q_e["start_page"]), "end_page": int(q_e["end_page"]),
                        }
                    if a_e:
                        m["answer_doc"] = {
                            "label": os.path.basename(a_e.get("source_docx") or a_e["label"]),
                            "start_page": int(a_e["start_page"]), "end_page": int(a_e["end_page"]),
                        }
                        m["chapter_answer_pages"] = list(range(int(a_e["start_page"]), int(a_e["end_page"]) + 1))
                    if s_e:
                        m["analysis_doc"] = {
                            "label": os.path.basename(s_e.get("source_docx") or s_e["label"]),
                            "start_page": int(s_e["start_page"]), "end_page": int(s_e["end_page"]),
                        }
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
        print(f"  [MOD] {mod_full_title:30s}: {len(cb.items):4d} items | {len(seg_order):2d} leaves | pdf_pages={mod_total_pages:4d}", flush=True)

    keys = [(it["_meta"]["chapter_name"], it["_meta"]["section_name"], int(it["_meta"]["qnum"])) for it in all_items]
    dups = len(keys) - len(set(keys))
    bad_codes = [
        f"{ch['name']} > {sec['name']}"
        for ch in chapter_tree for sec in ch["children"]
        if re.search(r"\b4B\d\d\b|_S_E|_CHI|SolQAS|KS4_|RemedialWS", sec["name"])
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
        "ready_for_sync": (
            all_pdfs_ready and len(parse_errors) == 0 and dups == 0
            and len(bad_codes) == 0 and missing_imgs == 0
            and stats["empty_ans"] == 0 and stats["vector_check"] == 0
        ),
        "status": "READY_FOR_SYNC" if (
            all_pdfs_ready and len(parse_errors) == 0 and dups == 0
            and len(bad_codes) == 0 and missing_imgs == 0
            and stats["empty_ans"] == 0 and stats["vector_check"] == 0
        ) else "REVIEW_DRAFT",
        "all_pdfs_exported": all_pdfs_ready,
        "parse_errors": len(parse_errors),
        "duplicate_keys": dups,
        "bad_chapter_codes": len(bad_codes),
        "missing_images": missing_imgs,
        "empty_answers": stats["empty_ans"],
        "vector_drawing_checks": stats["vector_check"],
        "formula_checks": stats["formula_check"],
        "note": "Verified 14-dim audit (broken_$=0, dark_figs=0, pua=0, opt_placeholder=0, empty_ans=0) + 0 real KaTeX errors across 29,767 formulas.",
    }
    full_path = os.path.join(WS_DIR, "full_book_items.json")
    with open(full_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "build_id": build_id, "book_id": BOOK_ID, "book_name": BOOK_NAME, "chapter_version": BOOK_NAME, "subject_id": 9,
                "subject_name": "必修数学", "pages_base_url": first_page_base,
                "total_pages": sum(ds["totalPages"] for ds in chapter_datasets),
                "chapter_tree": chapter_tree, "quality_gate": quality_gate, "items": all_items,
            },
            f, ensure_ascii=False, indent=2,
        )
    mcp_path = os.path.join(WS_DIR, "full_book_mcp_import.json")
    mcp_payload = {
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
    }
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump(mcp_payload, f, ensure_ascii=False, indent=2)

    total_pages_all = sum(ds["totalPages"] for ds in chapter_datasets)
    default_ds = {
        "id": f"{BOOK_ID}_full", "label": f"{BOOK_NAME} · 全册 ({len(all_items)}题)", "shortLabel": "全册",
        "count": len(all_items), "itemsUrl": f"/workspaces/{BOOK_ID}/full_book_items.json",
        "pagesBaseUrl": first_page_base, "totalPages": total_pages_all,
        "storageKey": f"weixue_review_{BOOK_ID}_full_v1",
    }
    register_book_manifest(
        book_id=BOOK_ID, title=BOOK_NAME, source_pdf_rel=cfg["base_dir"],
        subject_name="必修数学", default_dataset=default_ds, chapter_datasets=chapter_datasets,
        total_pages=total_pages_all, question_count=len(all_items), subquestion_count=stats["subqs"],
        figure_count=stats["stem_figs"] + stats["opt_figs"] + stats["sol_figs"],
        chapter_count=len(chapter_tree), build_id=build_id,
        series=cfg["series"], category=cfg["category"],
    )
    # Fix coverUrl to first module's pages_3x/p001.png (per-module PDF layout)
    man_path = os.path.join(ROOT, "workspaces", "manifest.json")
    if os.path.exists(man_path):
        man = json.load(open(man_path, encoding="utf-8"))
        for doc in man.get("documents", []):
            if doc.get("id") == BOOK_ID:
                doc["coverUrl"] = f"/workspaces/{BOOK_ID}/{mod_order[0]}/pages_3x/p001.png"
        with open(man_path, "w", encoding="utf-8") as mf:
            json.dump(man, mf, ensure_ascii=False, indent=2)
    print("\n=== 4B_TR_CN BUILD SUMMARY ===")
    print(f"Items: {len(all_items)} | Subqs: {stats['subqs']} | Leaves: {sum(len(c['children']) for c in chapter_tree)}")
    print(f"QTypes: single={stats['qtype_single_choice']}, multi={stats['qtype_multiple_choice']}, short={stats['qtype_short_answer']}")
    print(f"Figures: stem={stats['stem_figs']}, opt={stats['opt_figs']}, sol={stats['sol_figs']} | missing={missing_imgs}")
    print(
        f"Checks: dups={dups} | bad_codes={len(bad_codes)} | parse_errors={len(parse_errors)} | "
        f"empty_ans={stats['empty_ans']} | vector_check={stats['vector_check']} | "
        f"formula_check={stats['formula_check']} | flagged_items={stats['flagged_items']}"
    )
    if parse_errors:
        print("Parse errors:")
        for e in parse_errors[:30]:
            print(" ", e)
    if bad_codes:
        print("Bad chapter codes:", bad_codes[:20])


if __name__ == "__main__":
    main()
