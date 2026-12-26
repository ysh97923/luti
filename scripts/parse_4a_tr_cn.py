# -*- coding: utf-8 -*-
"""
Structured DOCX-Draft Parser for `4A_TR_CN` (培生 高中數學與生活【教师资源 中文版】 4A).

Reuses formula cleanup / KaTeX safety / logical image widths from
`scripts/parse_1b_tr.py` and `scripts/parse_4a_tr.py`, adapted for Traditional
Chinese Pearson HKDSE Mathematics in Action (3E) 4A teacher resources:
  01 持續評核試卷套 (cont_assess): Section Quizzes + Chapter Tests + Marking
  02 期中期末考試卷 (term_exam): 2023-2025 Term Exam Paper I/II + Marking
  03 題目庫 (qb): (4A0xXnnn) ID-headed Qs_SOL split into 23 section leaves
  04 進階 MCQ 特訓班 (adv_mcq): 第 N 題 + 4 bare option paras + Answers + Solutions
  05 跨課題 MCQ 特訓班 (cross_mcq): 第 N 題 [跨課題：...] + 4 bare options + Answers + Solutions
  06 額外重温練習 (add_rev): 初階 / 進階 / 多項選擇題 + Ans + Sol
  07 鞏固及強化工作紙 (basic_enhanced): 鞏固/強化工作紙 x.y + Ans + Sol
  08 課堂工作紙 (lesson_ws): TE edition (想一想 + 做一做; 例題 excluded) + Ans
  09 補底工作紙 (remedial): 51 unique TE sheets with inline worked equations & underlines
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
from weixue_builder import ChapterBuilder, register_book_manifest, split_parts

BOOK_ID = "4A_TR_CN"
BOOK_NAME = "培生 高中數學與生活【教师资源 中文版】 4A"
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


# ---------------------------------------------------------------------------
# Self-contained LaTeX / DOCX block helpers (fixes broken_$ & zero external dep)
# ---------------------------------------------------------------------------

def _fix_latex_spans(line: str) -> str:
    """Safely normalize `$...$` inline math, upgrade multiline `\\` to aligned,
    escape `%` inside math, and ONLY escape HKD currency `$` when NOT breaking valid math."""
    saved = []

    def _stash(m):
        saved.append(m.group(0))
        return f"\x00DISP{len(saved)-1}\x00"

    # Only stash true display-math blocks `$$\begin{...}\end{...}$$` (never greedy across adjacent `$A$$B$ ... $C$$D$`)
    line = re.sub(r"\$\$\s*\\begin\{[\s\S]*?\\end\{[^}]+\}\s*\$\$", _stash, line)
    # Split adjacent inline math `$A$$B$` into `$A$ $B$` and strip empty `$$`
    line = re.sub(r"(?<=\S)\$\$(?=\S)", "$ $", line)
    line = re.sub(r"(?<!\$)\$\$(?!\$)", "", line)
    # Escape HKD currency `$` inside MTEF aligned steps like `\\ =$80` -> `\\ =\$80`
    line = re.sub(r"(\\\\\s*=\s*)\$(\d)", r"\1\\$\2", line)
    line = re.sub(r"(?<!\\)\$(\d)\s+(and|or|及|和|與)\s+\$(\d)\b", r"\\$\1 \2 \\$\3", line)

    if len(re.findall(r"(?<!\\)\$", line)) % 2 == 1:
        line = re.sub(
            r"(?<!\\)\$(\d+(?:[, ]\d{3})*(?:\.\d+)?)(?!\d)(?=(?:\s|$|[,.;:!?)\]]|[\u3000-\u9FFF\uFF00-\uFF5E]))",
            r"\\$\1",
            line,
        )
        if len(re.findall(r"(?<!\\)\$", line)) % 2 == 1:
            line = re.sub(r"(?<!\\)\$([A-Za-z])(?=(?:\s|$|[,.;:!?)\]]|[\u3000-\u9FFF\uFF00-\uFF5E]))", r"\\$\1", line)
        if len(re.findall(r"(?<!\\)\$", line)) % 2 == 1:
            line = re.sub(r"(?<!\\)\$\(", r"\\$(", line)

    def _sanitize_katex_inner(inner_s: str) -> str:
        # Remove MTEF garbage tokens that crash KaTeX (`_{}_FENCE:`, standalone `_`, combining diacritics, empty arrays, `\rangle` glued to letters)
        inner_s = re.sub(r"(?:_?\{\})?_FENCE:", "", inner_s)
        inner_s = re.sub(r"[\u0300-\u036f]", "", inner_s)
        inner_s = re.sub(r"\\begin\{array\}\{c+\}[\s\\&]*\\end\{array\}", "", inner_s)
        inner_s = re.sub(r"\\langle\s*\\rangle(?=[A-Za-z])", r"\\langle \\rangle ", inner_s)
        inner_s = re.sub(r"\\langle\s*\\rangle", "", inner_s)
        inner_s = re.sub(r"\\begin\{array\}\{c{5,}\}(.*?)\\end\{array\}", lambda mm: mm.group(1).replace("&", " "), inner_s, flags=re.S)
        # Strip orphan `\end{array}` / `\begin{array}`
        if "\\end{array}" in inner_s and "\\begin{array}" not in inner_s:
            inner_s = inner_s.replace("\\end{array}", "")
        if "\\begin{array}" in inner_s and "\\end{array}" not in inner_s:
            inner_s = re.sub(r"\\begin\{array\}\{[^{}]*\}", "", inner_s)
        # Strip ALL MTEF empty-base / stray subscripts (`{}_x`, `_ >`, `_ \\`, standalone `_`)
        inner_s = re.sub(r"\{\}_(?=[A-Za-z0-9=<>+\-])", "", inner_s)
        inner_s = re.sub(r"(?:^|(?<=[\s&\\]))_(?=\s*(?:\\\\|&|=|>|<|\+|-|\s|$))", "", inner_s)
        inner_s = re.sub(r"(?<!\\)_(?=\s*(?:\\\\|&|$))", "", inner_s)
        inner_s = inner_s.replace("•", r"\cdot ")
        inner_s = re.sub(r"(?<!\\)%", r"\\%", inner_s)
        # Strip any stray unescaped `$` inside math so KaTeX never throws "Can't use function '$' in math mode"
        inner_s = re.sub(r"(?<!\\)\$", "", inner_s)
        # Strip trailing empty PILE/array rows (`\\ \\ \\ \end{array}`) left by empty slot lists
        inner_s = re.sub(r"(?:\\\\\s+){2,}(\\end\{array\})", r" \1", inner_s)
        # Strip trailing lone backslash (even if preceded by space) so it never escapes closing `$`
        inner_s = re.sub(r"(?<!\\)\\\s*$", "", inner_s).strip()
        inner_s = re.sub(r"^(?:\\\\\s*)+|(?:\\\\\s*)+$", "", inner_s).strip()
        if inner_s in ("_", "^", "&", "\\\\", "\\"):
            return ""
        return inner_s

    # First strip trailing `\\` or stray `\` right before closing `$` so `(?<!\\)\$` always matches!
    line = re.sub(r"(?<!\\)\$([^$\n]+?)\s*\\+\s*\$", lambda mm: f"${mm.group(1).rstrip()}$", line)
    line = re.sub(r"(?<!\\)\$([^$\n]*?)(?<!\\)\\\$", lambda mm: f"${mm.group(1).rstrip()}$", line)

    out = []
    pos = 0
    for m in re.finditer(r"(?<!\\)\$((?:\\.|[^$\\])+?)(?<!\\)\$", line):
        out.append(line[pos:m.start()])
        inner_raw = m.group(1)
        inner_s = inner_raw.strip()
        if re.fullmatch(r"[-\u2013\u2212]?\d+(?:\.\d+)?(?:\s*或\s*[-\u2013\u2212]?\d+(?:\.\d+)?)+", inner_s):
            # Numeric choice list like $1 或 2$ / $-1 或 2$ in MCQ options — unwrap to plain text
            out.append(inner_s)
        elif re.match(r"^\d+(?:[ ,]\d{3})*(?:\.\d+)?(?:\s+(?:and|or|to|with|for)\b|\s*[\uFF0C\u3001\uFF1B\uFF1A]|\s*[\u4e00-\u9fff])", inner_s, re.I) and not re.search(r"[\\=<>^_{}]", inner_s):
            out.append("\\$" + inner_raw + "\\$")
        elif re.fullmatch(r"-?\d+(?:\.\d+)?(?:\s*,\s*-?\d+(?:\.\d+)?)*", inner_s) or re.fullmatch(
            r"[-\u2013\u2212]?\d+(?:\.\d+)?(?:\s*或\s*[-\u2013\u2212]?\d+(?:\.\d+)?)+", inner_s
        ):
            # Pure number or numeric list like $7.11$ or $0.123, 0.123, 0.1$ — unwrap `$...$` so currency guard never breaks it!
            out.append(inner_s)
        else:
            inner_s = _sanitize_katex_inner(inner_s)
            if not inner_s:
                pass
            elif "\\\\" in inner_s and "\\begin{" not in inner_s:
                out.append(f"\n$$\\begin{{aligned}} {inner_s} \\end{{aligned}}$$\n")
            else:
                out.append(f"${inner_s}$")
        pos = m.end()
    tail = line[pos:]
    tail = re.sub(r"(?<!\\)\$(\d+(?:[ ,]\d{3})*(?:\.\d+)?)(?!\d)(?![A-Za-z\\^{}_=+\-*/])", r"\\$\1", tail)
    # Remove any lingering lone unmatched `$` on a line
    if len(re.findall(r"(?<!\\)\$", "".join(out) + tail)) % 2 == 1:
        tail = re.sub(r"(?<!\\)\$", "", tail)
    out.append(tail)
    res = "".join(out)
    for i, blk in enumerate(saved):
        blk_inner = _sanitize_katex_inner(blk[2:-2])
        res = res.replace(f"\x00DISP{i}\x00", f"$${blk_inner}$$" if blk_inner else "")
    return res


def _clean_text_core(s: str) -> tuple[str, list[str], bool]:
    if not s:
        return "", [], False
    s = s.replace("\uf0a2", "'").replace("\u2032", "'").replace("\u2033", "''")
    imgs = base.IMG_TAG_RE.findall(s)
    has_drawing = bool(base.DRAWING_TAG_RE.search(s))
    s = base.IMG_TAG_RE.sub("", s)
    s = base.DRAWING_TAG_RE.sub("", s)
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
    # Part labels sometimes sit INSIDE the cases block ("$\begin{cases} (b) ..."):
    # move the label outside the math span so split_parts does not sever the cases body.
    s = re.sub(r"\$\$(\s*\\begin\{cases\})\s*(\([a-z]\))\s*", r"\2 $$\1 ", s)
    s = re.sub(r"(?<!\$)\$(\\begin\{cases\})\s*(\([a-z]\))\s*", r"\2 $\1 ", s)
    s = s.replace("[]]", "]")
    while re.search(r"\^\{([^{}]+)\}\s*\^\{([^{}]+)\}", s):
        s = re.sub(
            r"\^\{([^{}]+)\}\s*\^\{([^{}]+)\}",
            lambda m: f"^{{{m.group(1).replace('–', '-').replace('−', '-')}{m.group(2).replace('–', '-').replace('−', '-')}}}",
            s,
        )
    s = re.sub(r"(\\end\{cases\}\$\$)\s*\+?\s*", r"\1\n", s)
    s = re.sub(r"\$\$([\s\S]*?)\$\$", lambda mm: "$$" + re.sub(r"\s*\n\s*", " ", mm.group(1)).strip() + "$$", s)
    s = "\n".join(_fix_latex_spans(ln) for ln in s.split("\n"))
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip(), imgs, has_drawing


_LEADING_MEDIA_Q_RE = re.compile(r"^((?:\[\[(?:IMG|DRAWING)[^\]]*\]\][ \t]*)+)(\d{1,3}\.\s+.*)$")
_TWO_COL_Q_RE = re.compile(r"^(\d{1,3}\.\s+.*?)[ \t]+\t+(\d{1,3}\.\s+.*)$")


def _split_multi_opt_line(text: str) -> list[str]:
    if not re.match(r"^[A-D]\.(?:\s|$)", text):
        return [text]
    matches = list(re.finditer(r"(?:^|\t+|\s{2,})([A-D])\.(?=\s|$)", text))
    if len(matches) < 2:
        return [text]
    labels = [m.group(1) for m in matches]
    if any(ord(labels[i]) >= ord(labels[i + 1]) for i in range(len(labels) - 1)):
        return [text]
    parts = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        parts.append(f"{m.group(1)}. {text[m.end():end].strip()}")
    return parts


def _preprocess_blocks_for_parse(blocks: list[dict]) -> list[dict]:
    out = []
    for blk in blocks:
        if blk.get("type") != "p":
            out.append(blk)
            continue
        raw = blk.get("text", "")
        has_drw = "[[DRAWING" in raw
        raw_clean = re.sub(r"\[\[DRAWING\]\]\s*", "", raw)
        raw_clean = re.sub(r"^[ \t]+", "", raw_clean)
        trailing_media = []
        m_lm = _LEADING_MEDIA_Q_RE.match(raw_clean)
        if m_lm:
            trailing_media.append(m_lm.group(1).strip())
            raw_clean = m_lm.group(2)
        raw_clean = re.sub(r"^([A-D])\t+(?=\S)", r"\1.\t", raw_clean)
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


def parse_inline_options(text: str) -> list[tuple[str, str]]:
    matches = list(re.finditer(r"(?:^|\t+|\s{2,})([A-D])\.\s*", text))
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


class _P1BShim:
    clean_text_1b = staticmethod(_clean_text_core)
    _preprocess_blocks_for_parse = staticmethod(_preprocess_blocks_for_parse)
    parse_inline_options_1b = staticmethod(parse_inline_options)


p1b = _P1BShim()

CH_TITLES = {
    1: "一元二次方程(一)",
    2: "一元二次方程(二)",
    3: "函數及其圖像",
    4: "直線的方程",
    5: "續多項式",
}
SEC_TITLES = {
    "1.1": "1.1 實數系",
    "1.2": "1.2 利用因式法解二次方程",
    "1.3": "1.3 利用二次公式解二次方程",
    "1.4": "1.4 利用圖解法解二次方程",
    "1.5": "1.5 二次方程的應用題",
    "2.1": "2.1 二次方程的根的性質",
    "2.2": "2.2 利用已知根來建立二次方程",
    "2.3": "2.3 根與係數的關係",
    "2.4": "2.4 複數系",
    "3.1": "3.1 函數簡介",
    "3.2": "3.2 函數的記法",
    "3.3": "3.3 一些常見的函數及其圖像",
    "3.4": "3.4 二次函數的極值",
    "4.1": "4.1 斜率和傾角",
    "4.2": "4.2 直線的方程",
    "4.3": "4.3 直線方程的一般式",
    "4.4": "4.4 兩直線相交的各種情況",
    "5.1": "5.1 重温多項式",
    "5.2": "5.2 多項式的除法",
    "5.3": "5.3 餘式定理",
    "5.4": "5.4 因式定理",
    "5.5": "5.5 多項式的 H.C.F. 和 L.C.M.",
    "5.6": "5.6 有理函數及其運算",
}
SEC_ORDER = list(SEC_TITLES.keys())

Q_START_RE = base.Q_START_RE
OPT_LINE_RE = base.OPT_LINE_RE
TAG_RE = re.compile(r"\[\[[^\]]*\]\]")
BADGE_TAG_RE = re.compile(
    r"\[\[DRAWING(?:\s+(?:NF|非基礎|教師版||~\s*例題[^\]]*|由課本[^\]]*|由教學例題[^\]]*|"
    r"由即時練習[^\]]*|\d+\s*(?:\|\s*分數)?|進階\s*MCQ[^\]]*|MCQ\s*特訓班[^\]]*|"
    r"一元二次方程[^\]]*|函數及其圖像[^\]]*|直線的方程[^\]]*|續多項式[^\]]*|"
    r"把循環小數[^\]]*|技巧提示[^\]]*|要點提示[^\]]*))?\]\]"
)
INSTR_RANGE_RE = re.compile(r"^(.*?)\s*[（(](\d{1,3})\s*[–—\-－~]\s*(\d{1,3})[)）]\s*$")
CUSTOM_SKIP_RE = re.compile(
    r"^(?:姓名[:：]|班別[:：]|日期[:：]|時限[:：]|總分[:：]|分數[:：]|"
    r"name:|class:|date:|time allowed|instructions?:|general instructions|total marks|"
    r"考生須知|一般指引|建議題解|評卷參考|佔分\b|注意事項|"
    r"本試卷分為|所有題目均須作答|除特別指明外|下列每題各佔|本測驗|"
    r"中四級|上學期試卷|下學期試卷|數學科\s*[（(]卷|分段小測|每章測驗|"
    r"第\s*\d+\s*章(?:\s*[–—-]\s*每章測驗)?\s*$|4A\s*冊?\s*第\s*\d+\s*章|"
    r"重點[:：]|要點提示|補底工作紙\s*\d*|技巧提示|"
    r"鞏固工作紙\s*\d+\.\d+\s*(?:非基礎)?\s*$|強化工作紙\s*\d+\.\d+\s*(?:非基礎)?\s*$|"
    r"課堂工作紙\s*\d+\.\d+\s*(?:非基礎)?\s*$|額外重温練習\s*$|"
    r"進階\s*$|MCQ\s*特訓班|答案\s*(?:\((?:鞏固|強化|基礎)工作紙\))?\s*[:：]?$|"
    r"詳解\s*(?:\((?:鞏固|強化|基礎)工作紙\))?\s*[:：]?$|"
    r"題解\s*[:：]?$|參考答案\s*[:：]?$|"
    r"甲部\s*[（(]\d+\s*分[)）]|乙部\s*[（(]\d+\s*分[)）]|丙部\s*[（(]\d+\s*分[)）]|"
    r"\(\d+\)\s*(?:錯別字|算式表達|單位錯漏)|\(全卷最多只扣|"
    r"~.*~$|\*+\s*$|全卷完|完\s*$|^\d+\s+(?:一元二次方程|函數及其圖像|直線的方程|續多項式)\s*$)",
    re.I,
)


def _normalize_4a_cn_raw(s: str) -> str:
    if not s:
        return ""
    for a, b in [
        ("\uf07e", "∼"), ("\uf0a2", "'"), ("\u2032", "'"), ("\u2033", "''"),
        ("\uf0ae", "→"), ("\uf0e8", "⇒"), ("\uf0b0", "°"),
        ("\uf0d0", "∠"), ("\uf044", "△"), ("\uf072", "△"), ("\uf05c", "∴"), ("\uf027", "'"),
        ("\uf02d", "-"), ("\uf03d", "="), ("\uf0b4", "×"), ("\uf0b8", "÷"),
        ("\uf0bb", "≈"), ("\uf040", "≅"), ("\uf05e", "⊥"), ("\uf02f", "/"),
        ("\uf050", "✓"), ("\uf04f", "✗"), ("\uf0fc", "✓"), ("\uf0fb", "✗"),
        ("\uf061", "α"), ("\uf062", "β"), ("\uf066", "φ"), ("\uf06c", "ℓ"),
        ("\uf070", "π"), ("\uf071", "θ"), ("\uf064", "Δ"),
        ("\uf0bc", "…"), ("\uf0ba", "≡"), ("\uf063", "□"), ("\uf0a8", "□"), ("\uf0a9", "△"),
        ("\uf083", "◄"),
        ("\uf030", "0"), ("\uf031", "1"), ("\uf032", "2"), ("\uf033", "3"), ("\uf034", "4"),
        ("\uf035", "5"), ("\uf036", "6"), ("\uf037", "7"), ("\uf038", "8"), ("\uf039", "9"),
        ("\uf041", "A"), ("\uf04d", "M"),
        ("\uf028", "("), ("\uf029", ")"), ("\uf05b", "["), ("\uf05d", "]"),
        ("\uf07b", "{"), ("\uf07d", "}"), ("\uf02a", "*"), ("\uf02e", "."), ("\uf02c", ","),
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
    s = re.sub(r"__EMB_\d+__", "", s)
    return s


def clean_text_4a_cn(s: str, strip_underline: bool = False) -> tuple[str, list[str], bool]:
    s = _normalize_4a_cn_raw(s)
    _has_check = ("[[CHECK]]" in s) or ("[[EQ_CHECK" in s)
    txt, imgs, has_drw = p1b.clean_text_1b(s)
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
    # Unwrap pure numeric `$7.11$` after strip_underline too (e.g. `$\underline{7.11}$` -> `$7.11$` -> `7.11`)
    txt = re.sub(r"(?<!\\)\$(-?\d+(?:\.\d+)?(?:\s*,\s*-?\d+(?:\.\d+)?)*)\$", r"\1", txt)
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    if _has_check and "[[CHECK]]" not in txt:
        txt = (txt + " [[CHECK]]").strip()
    return txt, imgs, has_drw


def strip_mark_tokens(text: str, is_analysis: bool = False) -> str:
    if not text:
        return ""
    lines = []
    for ln in text.splitlines():
        ln = re.sub(r"\t+(?:for\s+(?:both|each|all)|給(?:兩項|每項|所有|正確|任何)|可接受|或接受|全對|接受).*$", "", ln)
        if re.match(r"^\s*(?:[1-9][AM](?:\s*[+,]\s*[1-9][AM])*|\(\d+\s*(?:marks?|分)\)|（\d+\s*分）|1M\s+for\b.*)\s*$", ln, re.I):
            continue
        ln = re.sub(r"(?:\t+|\s+)[1-9][AM](?:\s*[+,]\s*[1-9][AM])*(?:\s+.*?(?:正確|接受|全對|給分))?\s*$", "", ln)
        ln = re.sub(r"(?:\t+|\s+)[（(]\d+\s*(?:marks?|分)[)）]\s*$", "", ln, flags=re.I)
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


def _aligned_last_cand(s: str) -> str:
    """Extract the final step of an aligned/cases block as a clean answer."""
    t = s.strip()
    t = re.sub(r"^\$\$?\s*", "", t)
    t = re.sub(r"\s*\$\$?$", "", t)
    t = re.sub(r"\\begin\{aligned\}", "", t)
    t = re.sub(r"\\end\{aligned\}", "", t)
    t = re.sub(r"\\begin\{cases\}", "", t)
    t = re.sub(r"\\end\{cases\}", "", t)
    t = re.sub(r"\\begin\{array\}\{[^}]*\}", "", t)
    t = re.sub(r"\\end\{array\}", "", t)
    subs = [x.strip() for x in t.split("\\\\") if x.strip()]
    if not subs:
        return ""
    cand = subs[-1]
    cand = re.sub(r"^\s*[=&]+\s*", "", cand)
    cand = re.sub(r"\s*[1-9][AM]\s*$", "", cand).strip()
    cand = cand.rstrip("\\").strip()
    if not cand:
        return ""
    m_cjk = re.search(r"[\u4e00-\u9fff]", cand)
    if m_cjk and cand[: m_cjk.start()].strip():
        math_part = cand[: m_cjk.start()].strip()
        rest = re.sub(r"\s*[1-9][AM]\s*$", "", cand[m_cjk.start():]).strip()
        return f"${math_part}$ {rest}".strip()
    if cand.startswith("$") and cand.endswith("$") and len(cand) >= 2:
        return cand
    return f"${cand}$"


def _segment_answer(seg_text: str) -> str:
    """Derive a clean final answer from one Chinese/English solution segment."""
    lines = [ln.strip() for ln in seg_text.splitlines() if ln.strip()]
    if not lines:
        return ""
    ul_idx = [i for i, ln in enumerate(lines) if "\\underline{" in ln]
    if ul_idx:
        li = ul_idx[-1]
        ans = _replace_underlines(lines[li])
        _m_eq = re.fullmatch(r"\$\s*=\s*(.+?)\s*\$", ans.strip())
        if _m_eq:
            ans = f"${_m_eq.group(1)}$"
        else:
            ans = re.sub(r"^\s*\$\s*=\s*", "$", ans)
            ans = re.sub(r"^\s*[=∴∵]\s*", "", ans).strip()
        # Underlined line is the last step of a whole aligned block: answer is that step only
        if "\\begin{aligned}" in ans or "\\\\" in ans:
            _cand = _aligned_last_cand(ans)
            if _cand:
                return _cand
        for nxt in lines[li + 1: li + 3]:
            if re.match(r"^(?:∴|因此|故|所以|它是|該數是)", nxt) and ("是" in nxt or "為" in nxt):
                tail = re.sub(r"^\s*(?:∴|因此[，,]?|故[，,]?|所以[，,]?)\s*", "", nxt)
                tail = re.sub(r"^(?:它|該數|\$[^$]*\$)\s*", "", tail).strip()
                tail = re.sub(r"^(?:是|為)\s*", "", tail).rstrip("。.")
                if tail and len(tail) <= 24:
                    ans = f"{ans}；{tail}"
                break
        return ans
    # Check multiline aligned/latex block ending with "= ans" or final line inside $...$
    last = lines[-1]
    if last.startswith("$") and last.endswith("$") and "\\\\" in last:
        _cand = _aligned_last_cand(last)
        if _cand:
            return _cand
    plain_first = re.sub(r"\$[^$]*\$", " ", lines[0])
    # Guard: a first line starting with ∵/因為 is the premise, never the answer
    # (e.g. "∵ 方程 ... 有兩個相異實根。∴ Δ>0 ... ∴ k<49/24" must yield the last line).
    if (
        len(lines) >= 2
        and len(plain_first.strip()) <= 50
        and not re.match(r"^\s*(?:\([a-z]+\))?\s*(?:∵|因為)", lines[0])
        and "\\begin{aligned}" not in lines[0]
        and "\\\\" not in lines[0]
        and re.match(r"^(?:對於|∵|設|由|根據|利用|∴|因為)", lines[1])
    ):
        # Multi-conclusion sub-part (e.g. "(i) 寫出 A 和 B 的坐標" with two ∴ lines):
        # join all ∴ conclusions instead of returning only the first working line.
        _concl = [re.sub(r"^∴\s*", "", ln).rstrip("。") for ln in lines[1:] if ln.startswith("∴")]
        if len(_concl) >= 2 and "=" in lines[0]:
            return "；".join(_concl[:4])
        return re.sub(r"^\s*\([a-z]\)\s*", "", lines[0]).strip()

    def _strip_lead_eq(s: str) -> str:
        s = re.sub(r"^\s*\$\s*=\s*", "$", s)
        s = re.sub(r"^\s*=\s*", "", s)
        return s

    if len(lines) == 1:
        line = re.sub(r"^\s*\([a-z]\)\s*", "", lines[0]).strip()
        line = re.sub(r"^\s*(?:答案(?:是|為|[:：])|∴|因此[，,]?|故[，,]?|所以[，,]?)\s*", "", line).strip()
        res = _strip_lead_eq(line)
        if "\\begin{aligned}" in res or "\\\\" in res:
            return _aligned_last_cand(res) or res
        return res
    last = re.sub(r"^\s*\([a-z]\)\s*", "", last).strip()
    last = re.sub(r"^\s*(?:答案(?:是|為|[:：])|∴|因此[，,]?|故[，,]?|所以[，,]?)\s*", "", last).strip()
    res = _strip_lead_eq(last)
    if "\\begin{aligned}" in res or "\\\\" in res:
        return _aligned_last_cand(res) or res
    return res


_ROMAN_LINE_RE = re.compile(r"(?m)^[ \t]*\((i{1,3}|iv|v)\)[ \t]*")
_ROMAN_BROAD_RE = re.compile(r"(?m)(?:^[ \t]*|[；;])\s*\((i{1,3}|iv|v)\)[ \t]*")


def _flatten_roman_parts(text: str, broad: bool = False):
    """Split nested roman sub-parts "(a) (i) ... (ii) ..." into flat "(a) ... (b) ...".

    Returns (new_text, changed, orig_labels) where orig_labels aligns with the
    flat parts and records each part's ORIGINAL label ("a", "a(i)", "b(ii)", ...)
    so the displayed stem can restore the source numbering after building.
    Only acts when a letter-part contains >=2 line-start roman markers beginning
    at (i); the pre-(i) text of such a part stays attached to its first sub-part.
    """
    if not text:
        return text, False, []
    prefix, parts = split_parts(text)
    if not parts:
        return text, False, []
    rx = _ROMAN_BROAD_RE if broad else _ROMAN_LINE_RE
    flat = []
    orig_labels = []
    changed = False
    for _lbl, seg in parts:
        # split_parts segments include their own "(a)" label; strip it first
        seg = re.sub(r"^\s*\([a-z]\)[ \t]*", "", seg)
        matches = list(rx.finditer(seg))
        if len(matches) >= 2 and matches[0].group(1) == "i":
            changed = True
            pre = seg[: matches[0].start()].strip()
            subs = []
            for i, m in enumerate(matches):
                end = matches[i + 1].start() if i + 1 < len(matches) else len(seg)
                subs.append(seg[m.end():end].strip())
                orig_labels.append(f"{_lbl}({m.group(1)})")
            if pre and subs:
                subs[0] = (pre + "\n" + subs[0]).strip() if subs[0] else pre
            flat.extend(subs)
        else:
            flat.append(seg.strip())
            orig_labels.append(_lbl)
    if not changed:
        return text, False, []
    out = [f"({chr(ord('a') + i)}) {seg}".rstrip() for i, seg in enumerate(flat)]
    new = ((prefix.rstrip() + "\n") if prefix and prefix.strip() else "") + "\n".join(out)
    return new.strip(), True, orig_labels


def derive_answer(seg_text: str, stem_clean: str) -> str:
    if not seg_text or not seg_text.strip():
        return ""
    cleaned_probe, _, _ = clean_text_4a_cn(seg_text)
    _, stem_parts = split_parts(stem_clean or "")
    if stem_parts:
        _, seg_parts = split_parts(cleaned_probe)
        _stem_labels = {lbl for lbl, _ in stem_parts}
        raw_matches = [m for m in re.finditer(r"\(([a-z])\)", seg_text)
                       if m.group(1) in _stem_labels and (m.start() == 0 or seg_text[m.start() - 1] in " \t\n$")]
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
            if any(w in ln for w in ("一般式", "方程的根", "root")):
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


def strip_badge_blocks(blocks: list[dict]) -> list[dict]:
    out = []
    for blk in blocks:
        if blk.get("type") == "p":
            txt = blk.get("text", "")
            # Only strip known badge/header DRAWING tags, preserve genuine [[DRAWING]] markers if non-badge
            # Note: bare [[DRAWING]] with no text inside is preserved for _preprocess_blocks_for_parse
            cleaned = re.sub(
                r"\[\[DRAWING\s+(?:NF|非基礎|教師版||~\s*例題[^\]]*|由課本[^\]]*|由教學例題[^\]]*|"
                r"由即時練習[^\]]*|\d+\s*(?:\|\s*分數)?|進階\s*MCQ[^\]]*|MCQ\s*特訓班[^\]]*|"
                r"一元二次方程[^\]]*|函數及其圖像[^\]]*|直線的方程[^\]]*|續多項式[^\]]*|"
                r"把循環小數[^\]]*|技巧提示[^\]]*|要點提示[^\]]*)\]\]",
                "",
                txt,
            )
            out.append({**blk, "text": cleaned})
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


def _expand_soft_breaks(blocks: list[dict], extra_header_res=None) -> list[dict]:
    """Split soft-break (\\n) paragraphs when a sub-line starts an option (A.-D.),
    a numbered question, or a section/group header; also split glued '...。A.\\t'."""
    out = []
    for blk in blocks:
        if blk.get("type") != "p":
            out.append(blk)
            continue
        raw = blk.get("text", "")
        # Split glued stem + "A.\t..." (e.g. "求 a 的值。A.\t-6")
        raw = re.sub(r"([。？?!.])\s*(A\.\s+)", r"\1\n\2", raw)
        if "\n" not in raw:
            out.append({**blk, "text": raw})
            continue
        sublines = raw.split("\n")
        should_split = any(
            OPT_LINE_RE.match(re.sub(r"^\[\[DRAWING\]\]\s*", "", ln.strip()))
            or Q_START_RE.match(ln.strip())
            or (extra_header_res and any(re.match(rx, match_text_of(ln)) for rx, _ in extra_header_res))
            for ln in sublines[1:]
        )
        if should_split:
            for ln in sublines:
                if ln.strip():
                    out.append({**blk, "text": ln.strip()})
        else:
            out.append({**blk, "text": raw})
    return out


def _parse_drawing_inline_opts(raw: str):
    """Handle vector-figure inline options like 'A.[[DRAWING y|x|O]]B.[[DRAWING...]]C.[[DRAWING...]]D.[[DRAWING...]]'."""
    s = re.sub(r"^\[\[DRAWING\]\]\s*", "", raw.strip())
    ms = list(re.finditer(r"(?:^|(?<=[\]\]\s]))([A-D])\.\s*", s))
    if [m.group(1) for m in ms] != ["A", "B", "C", "D"]:
        return None
    out = []
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(s)
        out.append((m.group(1), s[m.end():end].strip()))
    return out


def _split_two_col_paras(blocks: list[dict]) -> list[dict]:
    out = []
    seg_re = re.compile(r"(?:^|\t+|(?<=_{3})\s+)(\d{1,3})\.\s+")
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
            # Also split single trailing "___  2. ..." where 1st part has no leading number
            m_tr = re.search(r"(_{3,})\s+(\d{1,3}\.\s+\S.*)$", raw)
            if m_tr and not _inside(m_tr.start()):
                left = raw[:m_tr.start(1) + len(m_tr.group(1))].strip()
                right = m_tr.group(2).strip()
                if left:
                    out.append({"type": "p", "text": left})
                if right:
                    out.append({"type": "p", "text": right})
                continue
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
    blocks = _expand_mcq_group_tables(blocks, group_headers)
    blocks = _expand_numbered_tables(blocks)
    blocks = _expand_soft_breaks(blocks, extra_header_res=group_headers)
    pre = p1b._preprocess_blocks_for_parse(strip_badge_blocks(blocks))
    pre = _split_two_col_paras(pre)
    items = []
    cur = None
    last_qn = 0
    group = "main"
    group_changed = False
    active_instr = None  # (text, lo, hi)
    pending = []
    in_objectives = False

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
            if TAG_RE.search(raw):
                if cur is not None and not cur["opts"]:
                    cur["stem_lines"].append(raw.strip())
                    cur["has_drawing"] = True
                elif cur is not None and cur["opts"]:
                    pending.append(raw.strip())
                elif items:
                    pending.append(raw.strip())
            continue
        if re.match(r"^重點[:：]", mt):
            in_objectives = True
            continue
        if re.match(r"^要點提示\s*$", mt):
            in_objectives = True
            continue
        if group_headers:
            handled = False
            for rx, gname in group_headers:
                m_g = re.match(rx, mt)
                if m_g:
                    new_g = gname(m_g) if callable(gname) else gname
                    if new_g != group:
                        group = new_g
                        group_changed = True
                    handled = True
                    break
            if handled:
                in_objectives = False
                continue
        if CUSTOM_SKIP_RE.match(mt) or base.HEADER_SKIP_RE.match(mt):
            continue
        if in_objectives and cur is None and not items:
            # Skip objective / Key Points bullets like "1. 理解...", "1. 因式定理", "1. 由直線方程...", "1. 重温..."
            if re.match(r"^\d{1,2}\.\s*(?:理解|討論|認識|掌握|學會|探究|運用|繪畫|解|求|判斷|找出|了解|知道|由直線|因式定理|餘式定理|重温)", mt) and "下列" not in mt and "考慮" not in mt and "設 " not in mt and "已知" not in mt:
                continue
            if re.match(r"^\([a-z]\)\s*(?:若\s*f|反過來說)", mt):
                continue
            if Q_START_RE.match(mt) or re.match(r"^\d{1,3}\.\s*$", mt):
                in_objectives = False
            else:
                continue
        if cur is None and not items and re.match(r"^\d{1,2}\.\s*(?:理解|討論|認識|掌握|學會|探究|了解|知道|重温)", mt) and "$" not in mt and "下列" not in mt:
            continue
        if re.match(r"^(?:Solution\s*){1,2}$", mt, re.I) or re.match(r"^(?:解|題解)\s*[:：]?\s*$", mt):
            continue
        if re.match(r"^(?:End\s+of|~\s*End|END\s*$|全卷完|完\s*$)", mt, re.I):
            continue
        m_instr = INSTR_RANGE_RE.match(mt)
        if m_instr and len(m_instr.group(1)) >= 4 and not Q_START_RE.match(mt):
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
                in_objectives = False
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
                    "stem_lines": [x for x in seed_lines if x],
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
        drw_opts = _parse_drawing_inline_opts(raw) if not cur["opts"] else None
        if drw_opts:
            for lbl, val in drw_opts:
                cur["opts"][lbl] = val
            cur["has_drawing"] = True
        else:
            m_opt = OPT_LINE_RE.match(stripped)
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


def parse_numbered_map(blocks: list[dict], group_headers=None) -> dict:
    blocks = _expand_soft_breaks(blocks, extra_header_res=group_headers)
    pre = p1b._preprocess_blocks_for_parse(strip_badge_blocks(blocks))
    out = {}
    cur_key = None
    group = "main"
    group_changed = False

    def key_for(qn):
        return (group, qn) if group_headers else qn

    for blk in pre:
        if blk.get("type") == "tbl":
            # Table whose first cell starts with "N." (e.g. BasicWS Ans tables "5. | a | b | c | 根" or "2. | 斜率 | ...")
            rows = blk.get("rows") or []
            if rows and rows[0]:
                c0 = match_text_of(rows[0][0])
                # Accept "4." and "4. (a)" first-cell forms (the latter starts a
                # new numbered solution whose table header row carries the x-values;
                # missing it would swallow the whole table into the previous item).
                m_tn = re.match(r"^(\d{1,3})\.\s*(?:\([a-z]\))?\s*$", c0)
                if m_tn:
                    qn = int(m_tn.group(1))
                    cur_key = key_for(qn)
                    out.setdefault(cur_key, [])
                    # Convert each labeled/data row into "(a) ..." or pipe text
                    hdr = [match_text_of(c).replace("\n", " ") for c in rows[0][1:]]
                    data_rows = rows[1:]
                    # Check if row 1 is a sub-header row (e.g. Basic 5.1: ['', '', 'x^4', 'x^3', ...])
                    if data_rows and all(not match_text_of(c) for c in data_rows[0][:2]) and any("x$" in c or "x^" in c for c in data_rows[0]):
                        data_rows = data_rows[1:]
                    for ri, r in enumerate(data_rows):
                        cells = [c.replace("\n", " ").strip() for c in r]
                        # Find part label like (a), (b) in col 0 or col 1
                        lbl = None
                        vals = []
                        if cells and re.match(r"^\([a-z]\)$", match_text_of(cells[0])):
                            lbl = match_text_of(cells[0])
                            vals = [c for c in cells[1:] if c != ""]
                        elif len(cells) >= 2 and re.match(r"^\([a-z]\)$", match_text_of(cells[1])):
                            lbl = match_text_of(cells[1])
                            vals = [c for c in cells[2:] if c != ""]
                        else:
                            non_empty = [c for c in cells if c != ""]
                            if non_empty:
                                _m_lbl = re.search(r"\(([a-z])\)", c0)
                                lbl = f"({_m_lbl.group(1)})" if (_m_lbl and ri == 0) else f"({chr(ord('a') + ri)})"
                                vals = [v for v in non_empty if not re.fullmatch(r"[1-9][AM](?:\+[1-9][AM])*", v.strip())]
                        if lbl and vals:
                            # If it's a check-mark table (L1 // L2, L1 ⊥ L2), convert ✓ to explicit label
                            if len(cells) == 5 and ("L$_{1}$ //" in " ".join(hdr) or "L_1 //" in " ".join(hdr)):
                                rel = "L₁ // L₂" if cells[3].strip() else ("L₁ ⊥ L₂" if cells[4].strip() else "")
                                out[cur_key].append(f"{lbl} L₁ 斜率 = {cells[1]}，L₂ 斜率 = {cells[2]}，{rel}")
                            elif vals and re.fullmatch(r"[xyXY]", vals[0].strip()):
                                # x/y value-table row: "(a) y：7，3，1，1，3，7"
                                out[cur_key].append(f"{lbl} {vals[0].strip()}：" + "，".join(vals[1:]))
                            else:
                                out[cur_key].append(f"{lbl} " + "；".join(vals))
                    group_changed = False
                    continue
            if cur_key is not None:
                tt = _table_text(blk)
                if tt.strip():
                    out[cur_key].append(tt)
            continue
        raw = blk.get("text", "")
        mt = match_text_of(raw)
        if not mt:
            continue
        if group_headers:
            handled = False
            for rx, gname in group_headers:
                m_g = re.match(rx, mt)
                if m_g:
                    new_g = gname(m_g) if callable(gname) else gname
                    if new_g != group:
                        group = new_g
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


def copy_fig_to_mod(raw_fn: str, mod_fig_dir: str, extent_px=None):
    src = os.path.join(RAW_MEDIA_DIR, raw_fn)
    if not os.path.exists(src):
        return None
    # Check content-MD5 exclusion list (decorative icons / blank fragments)
    excl_md5 = ICON_EXCLUSIONS.get("excluded_md5") if isinstance(ICON_EXCLUSIONS, dict) else None
    if excl_md5:
        content_h = hashlib.md5(open(src, "rb").read()).hexdigest()[:12]
        if content_h in excl_md5 or content_h[:10] in excl_md5:
            return None
    os.makedirs(mod_fig_dir, exist_ok=True)
    stem, ext = os.path.splitext(raw_fn)
    short_hash = hashlib.md5(raw_fn.encode("utf-8")).hexdigest()[:10]
    safe_tail = re.sub(r"[^A-Za-z0-9_]+", "_", stem)[-20:].strip("_")
    dst_fn = f"{safe_tail}_{short_hash}{ext.lower() or '.png'}"
    if f"{os.path.basename(os.path.dirname(mod_fig_dir))}/{dst_fn}" in ICON_EXCLUSIONS:
        return None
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


def _norm_zh_text(txt: str) -> str:
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", (txt or "").lower())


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
        norm_pages[pno] = _norm_zh_text(txt)
    doc.close()
    return {"total_pages": len(norm_pages), "by_key": by_key, "norm_pages": norm_pages}


def locate_page_mono(page_idx, entry_key, orig_qn, probe_text, min_page=0, max_span=0, fallback=None, orig_id=None):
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
    if p_lo == p_hi:
        return p_lo
    # Exact orig_id hit (QBW 4A01A001)
    if orig_id:
        oid = orig_id.lower()
        for pno in range(p_lo, p_hi + 1):
            if oid in page_idx["norm_pages"].get(pno, ""):
                return pno
    plain = re.sub(r"\$[^$]*\$", "", probe_text or "")
    norm = _norm_zh_text(plain)
    probes = []
    if len(norm) >= 14:
        probes.append(norm[:14])
        probes.append(norm[4:16])
    if len(norm) >= 8:
        probes.append(norm[:8])
    grams = [norm[i:i + 4] for i in range(0, min(len(norm) - 3, 40), 3)] if len(norm) >= 4 else []
    best_p, best_sc = None, 0
    for pno in range(p_lo, p_hi + 1):
        ptxt = page_idx["norm_pages"].get(pno, "")
        for pr in probes:
            if pr and pr in ptxt:
                return pno
        if grams:
            sc = sum(1 for g in grams if g in ptxt)
            if sc > best_sc:
                best_sc, best_p = sc, pno
    if best_p is not None and best_sc >= max(2, len(grams) // 3):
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
        return [{"orig_qnum": s["orig_qnum"], "stem_lines": s["stem_lines"], "opts": s["opts"],
                 "ans_raw": None, "sol_raw": None, "mc_letter": None,
                 "has_drawing": s.get("has_drawing", False)} for s in stems]
    segmap = parse_numbered_map(marking_blocks)

    def _eq_tokens(text: str):
        t = re.sub(r"\\[a-zA-Z]+", " ", text or "")
        t = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", " ", t.lower())
        toks = []
        for w in t.split():
            if re.search(r"[\u4e00-\u9fff]", w):
                toks.extend(w[i:i + 2] for i in range(max(1, len(w) - 1)))
            else:
                toks.append(w)
        return toks[:18]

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
        if sc < 0.25 or si in _assigned_stems or cand_qn in used_segs:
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
            first0 = re.sub(r"\t+[1-9][AM].*$", "", seg_lines[0]).strip()
            m_l = re.match(r"^([A-D])(?:\s+[1-9][AM].*)?$", first0)
            if m_l:
                mc_letter = m_l.group(1)
                sol_lines = seg_lines[1:]
        sol_raw = strip_mark_tokens("\n".join(sol_lines), is_analysis=True) if sol_lines else ""
        if not mc_letter and s["opts"] and sol_raw:
            m_ans = re.search(r"(?:答案(?:是|為|[:：])|answer\s+is)\s*([A-D])\b", sol_raw, re.I)
            if m_ans:
                mc_letter = m_ans.group(1).upper()
        out.append({
            "orig_qnum": s["orig_qnum"], "stem_lines": s["stem_lines"], "opts": s["opts"],
            "ans_raw": None, "sol_raw": sol_raw or None, "mc_letter": mc_letter,
            "has_drawing": s.get("has_drawing", False), "_derive_from_sol": mc_letter is None,
        })
    return out


def items_qbw(qs_sol_blocks, default_ch: int = 1):
    qs_sol_blocks = _expand_soft_breaks(qs_sol_blocks)
    pre = p1b._preprocess_blocks_for_parse(strip_badge_blocks(qs_sol_blocks))
    items = []
    cur = None
    level = 1
    sec = f"{default_ch}.1"
    state = "stem"

    def flush():
        nonlocal cur
        if cur and (cur["stem_lines"] or cur["sol_lines"]):
            items.append(cur)
        cur = None

    lv_map = {"一": 1, "二": 2, "三": 3, "1": 1, "2": 2, "3": 3}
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
        m_lv = re.match(r"^程度([一二三123])\s*題目\s*$", mt) or re.match(r"^Level\s+(\d)\s+Questions?\s*$", mt, re.I)
        if m_lv:
            flush()
            level = lv_map.get(m_lv.group(1), 1)
            state = "stem"
            continue
        if re.match(r"^多項選擇題\s*$", mt):
            flush()
            state = "stem"
            continue
        m_sec = re.match(r"^§\s*(\d\.\d)\s*(.*)$", mt)
        if m_sec:
            flush()
            sec = m_sec.group(1)
            state = "stem"
            continue
        if re.match(r"^第\s*\d+\s*章\b", mt) or re.match(r"^Chapter\s+\d+\b", mt):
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
        if re.match(r"^(?:解|題解|Solution)\s*[:：]?\s*$", mt, re.I):
            state = "sol"
            continue
        if re.match(r"^[（(]\d+\s*(?:marks?|分)[)）]\s*$", mt, re.I):
            continue
        if blk.get("_orig_has_drawing"):
            cur["has_drawing"] = True
        if state == "stem":
            if len(cur["opts"]) == 4 and re.fullmatch(r"[A-D]", mt):
                state = "sol"
                cur["sol_lines"].append(raw.strip())
                continue
            drw_opts = _parse_drawing_inline_opts(raw) if not cur["opts"] else None
            if drw_opts:
                for lbl, val in drw_opts:
                    cur["opts"][lbl] = val
                cur["has_drawing"] = True
                continue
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
        mc_letter = None
        if len(it["opts"]) == 4 and sol_raw:
            m_l = re.search(r"(?:^|\n)\s*([A-D])\s*(?:$|\n)", sol_raw)
            if not m_l:
                m_l = re.search(r"(?:答案(?:是|為|[:：])|answer\s+is)\s*([A-D])\b", sol_raw, re.I)
            if m_l:
                mc_letter = m_l.group(1).upper()
        out.append({
            "orig_qnum": 0, "orig_id": it["orig_id"], "sec": it["sec"] or f"{default_ch}.1",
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
    pre = p1b._preprocess_blocks_for_parse(strip_badge_blocks(q_blocks))
    ans_map = _mcq_answers_map(ans_blocks) if ans_blocks else {}
    sol_map = parse_numbered_map(sol_blocks) if sol_blocks else {}
    groups = []
    cur = None
    for blk in pre:
        if blk.get("type") == "p":
            mt = match_text_of(blk.get("text", ""))
            m_q = re.match(r"^第\s*(\d+)\s*題\b\s*(.*)$", mt) or re.match(r"^Question\s+(\d+)\b\s*(.*)$", mt)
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
            m_ans = re.search(r"(?:答案(?:是|為|[:：])|answer\s+is)\s*([A-D])\b", sol_raw, re.I)
            if m_ans:
                mc_letter = m_ans.group(1).upper()
        out.append({
            "orig_qnum": qn, "stem_lines": stem_lines, "opts": opts,
            "ans_raw": None, "sol_raw": sol_raw or None, "mc_letter": mc_letter,
            "has_drawing": any("[[DRAWING" in ln for ln in stem_lines),
        })
    return out


GROUP_HEADERS_ADDREV = [
    (re.compile(r"^初階\s*$"), "L1"),
    (re.compile(r"^進階\s*$"), "L2"),
    (re.compile(r"^高階\s*$"), "L3"),
    (re.compile(r"^多項選擇題\s*$"), "MCQ"),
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
    group_headers = [(re.compile(r"^(?:鞏固|基礎|強化)工作紙\s*(\d\.\d)\b"), lambda m: m.group(1))]
    stems = parse_numbered_stems(stem_blocks)
    ans_map = parse_numbered_map(ans_blocks, group_headers=group_headers) if ans_blocks else {}
    sol_map = parse_numbered_map(sol_blocks, group_headers=group_headers) if sol_blocks else {}
    out = []
    for s in stems:
        qn = s["orig_qnum"]
        ans_lines = ans_map.get((sec_code, qn)) or []
        sol_lines = sol_map.get((sec_code, qn)) or []
        out.append({
            "orig_qnum": qn, "stem_lines": s["stem_lines"], "opts": s["opts"],
            "ans_raw": ("\n".join(ans_lines).strip() or None) if ans_lines else None,
            "sol_raw": (strip_mark_tokens("\n".join(sol_lines), is_analysis=True) or None) if sol_lines else None,
            "mc_letter": None, "has_drawing": s.get("has_drawing", False),
        })
    return out


def parse_lesson_ans(blocks):
    """{sec: {'checks': [[lines], ...], 'tries': {token: [lines]}}}"""
    pre = p1b._preprocess_blocks_for_parse(strip_badge_blocks(blocks))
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
        mt = match_text_of(raw)
        if not mt:
            continue
        m_sec = re.match(r"^課堂工作紙\s*(\d\.\d)\b", mt)
        if m_sec:
            flush()
            sec = m_sec.group(1)
            result.setdefault(sec, {"checks": [], "tries": {}})
            kind = None
            continue
        if re.match(r"^想一想\s*$", mt):
            flush()
            kind = "check"
            cur_lines = []
            continue
        if re.match(r"^例題\s*$", mt):
            flush()
            kind = "example"
            cur_lines = []
            continue
        if re.match(r"^做一做\s*$", mt):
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
        if "？" in part:
            head, _sep, _tail = part.partition("？")
            out.append(head + "？")
        elif "?" in part:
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
        m_try = re.search(r"做一做\s*(\d+(?:\.\d+)?)", stripped)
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
                m_sol = re.match(r"^(?:解|題解|Solution)\b\s*[:：]?\s*(.*)$", ln.strip())
                if m_sol:
                    in_sol = True
                    if m_sol.group(1).strip():
                        sol_out.append(m_sol.group(1).strip())
                    continue
                stem_out.append(ln)
            else:
                sol_out.append(ln)
        return token, stem_out, sol_out
    stem_out = list(stem_lines)
    for lbl, seg_lines in segs:
        expr_lines = []
        sol_lines = []
        in_sol = False
        for ln in seg_lines:
            if not in_sol:
                m_sol = re.match(r"^(?:解|題解|Solution)\b\s*[:：]?\s*(.*)$", ln.strip())
                if m_sol:
                    in_sol = True
                    if m_sol.group(1).strip():
                        sol_lines.append(m_sol.group(1).strip())
                    continue
                if "解" in ln and ("設" in ln or "∵" in ln or "即" in ln) and re.search(r"\s解\s", ln):
                    before, _s, after = ln.partition("解")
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
    pre = p1b._preprocess_blocks_for_parse(strip_badge_blocks(te_blocks))
    ans_entry = ans_by_sec.get(sec_code) or {"checks": [], "tries": {}}
    items = []
    check_buf = None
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
        stem_lines = [ln for ln in stem_lines if not re.search(r"想一想\s*$", ln)]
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
            if "做一做" in flat:
                flush_check()
                try_col = 1
                for row in rows:
                    for ci, cell in enumerate(row):
                        if "做一做" in cell:
                            try_col = ci
                cell_texts = []
                for row in rows:
                    if try_col < len(row) and row[try_col].strip():
                        cell_texts.append(row[try_col].strip())
                if rows and all(len(r) == 1 for r in rows):
                    _joined0 = "\n".join(cell_texts)
                    _m_try = re.search(r"做一做\s*\d", _joined0)
                    if _m_try and _m_try.start() > 0:
                        cell_texts = [_joined0[_m_try.start():]]
                _joined = "\n".join(cell_texts)
                _m_tok = re.search(r"做一做\s*(\d+(?:\.\d+)?)", _joined)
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
            continue
        raw = blk.get("text", "")
        mt = match_text_of(raw)
        if re.search(r"想一想\s*$", mt) or re.match(r"^想一想\b", mt):
            flush_check()
            check_buf = []
            tail = re.sub(r"^.*?想一想\s*", "", mt).strip()
            if tail:
                check_buf.append({"type": "p", "text": tail})
            continue
        if re.match(r"^(?:要點提示|重點[:：])\b", mt):
            flush_check()
            continue
        if check_buf is not None:
            check_buf.append(blk)
    flush_check()
    for i, it in enumerate(items, 1):
        it["orig_qnum"] = i
    return items


WORKING_START_RE = re.compile(
    r"^(?:解\b|設\b|由|根據|利用|把|當|因為|所以|因此|即|∴|∵|另解|原式|"
    r"L\s*的方程|方程是|對稱軸|頂點|圖像的開口|y\s*截距|x\s*截距|斜率|"
    r"對於\s*y\s*=|對於\s*x|By\s|From\s*\(|Let\b|Solution\b)"
)
_EMPTY_ARRAY_RE = re.compile(r"(?:\\\\\s*)?\\begin\{array\}\{c\}\s*(?:\\\\\s*)?\\end\{array\}")
_EXPR_TASK_RE = re.compile(r"(?:化簡|展開|因式分解|有理化|表示|計算|Simplify|Expand|Factor)", re.I)
FLOAT_SOL_RE = re.compile(r"\[\[DRAWING\s+(\$[^\]]*\\underline\{[^\]]*\$)\]\]")
EXAMPLE_BOX_RE = re.compile(r"\[\[DRAWING\s+(?:技巧提示|例[：:]|◄|Do you remember|e\.g\.)[^\]]*\]\]")
LEAD_TAG_RE = re.compile(r"^(?:\[\[(?:DRAWING|IMG)[^\]]*\]\]\s*)+")


def _take_float_sols(text, pool):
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
    pre = p1b._preprocess_blocks_for_parse(strip_badge_blocks(blocks))
    items = []
    cur = None
    active_instr = None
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
        if m_instr and len(m_instr.group(1)) >= 4 and not Q_START_RE.match(mt):
            flush()
            active_instr = (mt, int(m_instr.group(2)), int(m_instr.group(3)))
            continue
        matches = list(SEG_NUM_RE.finditer(raw))
        seg_qns = [int(m.group(1)) for m in matches]
        sequential = bool(seg_qns) and all(seg_qns[i] + 1 == seg_qns[i + 1] for i in range(len(seg_qns) - 1))
        at_start = bool(matches) and matches[0].start() == 0
        if matches and (at_start or sequential) and len(seg_qns) >= 1:
            for i, m in enumerate(matches):
                end = matches[i + 1].start() if i + 1 < len(matches) else len(raw)
                seed = raw[m.end():end].strip().strip("\t").strip()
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
            if "\\begin{cases}" in cand or "\\begin{pmatrix}" in cand:
                continue
            cand_clean = re.sub(r"^\\begin\{aligned\}|\\end\{aligned\}$", "", cand).strip()
            chunks = [c.strip() for c in cand_clean.split("\\\\") if c.strip()]
            if len(chunks) >= 2:
                cexpr = chunks[0]
            elif "\\underline{" in cand_clean:
                ul = cand_clean.find("\\underline{")
                eq = cand_clean.rfind("=", 0, ul)
                cexpr = cand_clean[:eq].strip() if eq > 0 else ""
            else:
                cexpr = ""
            if cexpr:
                math_idx, inner, expr = idx, cand_clean, cexpr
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


# ---------------------------------------------------------------------------
# Item -> ChapterBuilder conversion
# ---------------------------------------------------------------------------

class ItemCtx:
    def __init__(self, stats):
        self.stats = stats
        self.min_page = {}


def _load_override(name: str):
    path = os.path.join(ROOT, "books", BOOK_ID, name)
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


ANSWER_OVERRIDES = _load_override("answer_overrides.json")
FIGURE_CROPS = _load_override("figure_crops.json")
FIGURE_EXCEPTIONS = _load_override("figure_text_exceptions.json")
ICON_EXCLUSIONS = _load_override("icon_exclusions.json")
KEPT_VECS_PATH = os.path.join(WS_DIR, "tools", "kept_vecs", "kept_vecs.json")
KEPT_VECS = json.load(open(KEPT_VECS_PATH, encoding="utf-8")) if os.path.exists(KEPT_VECS_PATH) else {}
SOURCE_MD5 = {}
_CROP_SOURCE = {"mod": None}


def _match_key(text: str) -> str:
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]", "", text.lower())


def _crop_specs(qid: str) -> list:
    spec = FIGURE_CROPS.get(qid) or []
    return [spec] if isinstance(spec, dict) else list(spec)


def _check_match(qid: str, spec: dict, stem_txt: str) -> None:
    want = _match_key(spec.get("match", ""))
    if want and want[:40] not in _match_key(stem_txt):
        raise ValueError(f"{qid}: override match not found in stem: {spec.get('match')!r}")


def _apply_answer_override(qid: str, ans_txt: str, spec: dict, sparts: list) -> str:
    if spec.get("whole"):
        return (spec["whole"].get("answer") or "").strip() or ans_txt
    labels = [lbl for lbl, _ in sparts]
    amap = {}
    for m in re.finditer(r"(?ms)^\s*\(([a-z])\)\s*(.*?)(?=^\s*\([a-z]\)|\Z)", ans_txt or ""):
        amap[m.group(1)] = m.group(2).strip()
    # If ans_txt had no (a)/(b) prefix at all, treat it as part (a) so override parts (b)/(c) merge cleanly!
    if labels and not amap and (ans_txt or "").strip():
        amap[labels[0]] = ans_txt.strip()
    for lbl, v in (spec.get("parts") or {}).items():
        if not labels:
            raise ValueError(f"{qid}: answer parts given but the stem has no (a)/(b) parts")
        if lbl not in labels:
            raise ValueError(f"{qid}: answer part ({lbl}) not in stem parts {labels}")
        if (v.get("answer") or "").strip():
            amap[lbl] = v["answer"].strip()
    if not amap:
        return ans_txt
    return "\n".join(f"({lbl}) {amap[lbl]}" for lbl in (labels or list(amap)) if amap.get(lbl))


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

    raw_stem = "\n".join(raw_item.get("stem_lines") or [])
    stem_txt, stem_imgs, stem_drw = clean_text_4a_cn(raw_stem)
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
    ans_txt, ans_imgs, ans_drw = clean_text_4a_cn(raw_ans, strip_underline=True)
    sol_txt, sol_imgs, sol_drw = clean_text_4a_cn(raw_sol, strip_underline=True)
    ans_txt = realign_ans_parts(stem_txt, ans_txt)
    ans_txt = _normalize_ans_parts(stem_txt, ans_txt)
    ans_txt = _fill_ans_from_sol(stem_txt, ans_txt, sol_txt)
    _pfx, _sparts = split_parts(stem_txt)
    if not _sparts and re.search(r"\(a\)", ans_txt):
        ans_txt = re.sub(r"(?m)^\s*\([a-z]\)\s*", "", ans_txt)
        ans_txt = re.sub(r"\s*\([a-z]\)\s*", " ", ans_txt).strip() if "(a)" in ans_txt else ans_txt

    figs = []
    for im in dict.fromkeys(stem_imgs):
        fd = copy_fig_to_mod(im, mod_fig_dir, extent_px=extents.get(im))
        if fd:
            figs.append({"file": fd["file"], "width": fd["width"]})
            path_to_meta[fd["file"]] = fd
            path_to_meta[fd["local_path"]] = fd
            stats["stem_figs"] += 1

    sol_figs = []
    for im in dict.fromkeys(sol_imgs + ans_imgs):
        fd = copy_fig_to_mod(im, mod_fig_dir, extent_px=extents.get(im))
        if fd:
            sol_figs.append({"file": fd["file"], "width": fd["width"]})
            path_to_meta[fd["file"]] = fd
            path_to_meta[fd["local_path"]] = fd
            stats["sol_figs"] += 1

    ans_figs = []
    for im in dict.fromkeys(ans_imgs):
        fd = copy_fig_to_mod(im, mod_fig_dir, extent_px=extents.get(im))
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
                _t, _ims, _d = clean_text_4a_cn(_seg, strip_underline=True)
                for _im in dict.fromkeys(_ims):
                    _fd = copy_fig_to_mod(_im, mod_fig_dir, extent_px=extents.get(_im))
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
        is_multi = bool(re.search(r"多於(?:一|1)\s*個答案|more than (?:1|one) answer", stem_txt, re.I))
        ans_letters = []
        if mc_letter:
            ans_letters = [mc_letter.upper()]
        elif re.fullmatch(r"[\sA-D,.;/()和及或andor]+", ans_txt.strip(), re.I):
            ans_letters = re.findall(r"\b([A-D])\b", ans_txt.upper())
        if not ans_letters and sol_txt:
            m_ans = re.search(r"(?:答案(?:是|為|[:：])|answer\s*[:：]|answer\s+is)\s*([A-D])\b", sol_txt, re.I)
            if m_ans:
                ans_letters = [m_ans.group(1).upper()]
        if ans_letters:
            qtype = "multiple_choice" if (is_multi or len(set(ans_letters)) > 1) else "single_choice"
            opt_list = []
            opt_figs = []
            for k in ("A", "B", "C", "D"):
                ot, oimgs, odrw = clean_text_4a_cn(opts[k])
                of = None
                if oimgs:
                    fd = copy_fig_to_mod(oimgs[0], mod_fig_dir, extent_px=extents.get(oimgs[0]))
                    if fd:
                        of = {"file": fd["file"], "width": fd["width"]}
                        path_to_meta[fd["file"]] = fd
                        path_to_meta[fd["local_path"]] = fd
                        stats["opt_figs"] += 1
                    if len(oimgs) > 1:
                        stats["multi_img_opts"] += 1
                if odrw and not of:
                    # Only flag VECTOR_DRAWING_CHECK if option has no explicit figure_crops.json opt:<k>
                    has_opt_crop = any(
                        sp.get("role", "").upper() == f"OPT:{k}"
                        for sp in _crop_specs(qid)
                    )
                    if not has_opt_crop:
                        flags.append("VECTOR_DRAWING_CHECK")
                opt_list.append(ot if (ot or of) else f"選項 {k}")
                opt_figs.append(of)
            correct = sorted(set(ord(ch) - ord("A") + 1 for ch in ans_letters))
            if qtype == "single_choice":
                correct = correct[0]
            ans_txt = ""
        else:
            flags.append("CHOICE_ALIGNMENT_CHECK")
            opt_dump = []
            for k in ("A", "B", "C", "D"):
                ot, _oi, _od = clean_text_4a_cn(opts[k])
                opt_dump.append(f"{k}. {ot}")
            stem_txt = (stem_txt + "\n" + "\n".join(opt_dump)).strip()
    elif opts:
        flags.append("CHOICE_ALIGNMENT_CHECK")
        opt_dump = []
        for k in sorted(opts.keys()):
            ot, _oi, _od = clean_text_4a_cn(opts[k])
            opt_dump.append(f"{k}. {ot}")
        stem_txt = (stem_txt + "\n" + "\n".join(opt_dump)).strip()

    ov = ANSWER_OVERRIDES.get(qid)
    if ov:
        _check_match(qid, ov, stem_txt)
        if qtype != "short_answer":
            raise ValueError(f"{qid}: answer override on a non-short-answer item")
        ans_txt = _apply_answer_override(qid, ans_txt, ov, _sparts)
        if (ov.get("whole") or {}).get("image"):
            fd = copy_fig_to_mod(ov["whole"]["image"], mod_fig_dir, extent_px=extents.get(ov["whole"]["image"]))
            if not fd:
                raise ValueError(f"{qid}: whole answer image not found: {ov['whole']['image']}")
            ans_figs.append({"file": fd["file"], "width": fd["width"]})
        for lbl, v in (ov.get("parts") or {}).items():
            if v.get("image"):
                fd = copy_fig_to_mod(v["image"], mod_fig_dir, extent_px=extents.get(v["image"]))
                if not fd:
                    raise ValueError(f"{qid}: answer image ({lbl}) not found: {v['image']}")
                ans_fig_by_part[lbl] = {"file": fd["file"], "width": fd["width"]}
    # Fallback for remedial TE inline-fill items whose answer lives directly inside stem parentheses or equation
    if mod_key == "remedial" and qtype == "short_answer":
        if not _sparts and not ans_txt and not ans_figs:
            m_eq = re.search(r"(?:方程是|斜率\s*=|截距\s*=|坐標\s*=|距離\s*=|解為|是)\s*([^\n。；]+)", stem_txt)
            if m_eq:
                ans_txt = m_eq.group(1).replace("(", "").replace(")", "").strip()
            elif sol_txt:
                ans_txt = _segment_answer(sol_txt)
        elif _sparts:
            _, cur_aparts = split_parts(ans_txt) if ans_txt else ("", [])
            amap = {l: re.sub(r"^\([a-z]\)\s*", "", s).strip() for l, s in cur_aparts}
            changed_r = False
            for lbl, seg_st in _sparts:
                if not amap.get(lbl):
                    m_f = re.search(r"(?:方程是|對稱軸是|頂點的坐標\s*=|y\s*截距是|x\s*截距[：:]|開口|餘數是)\s*([^\n。；]+)", seg_st)
                    if m_f:
                        amap[lbl] = m_f.group(1).strip()
                        changed_r = True
                    else:
                        amap[lbl] = "見原頁教師版參考答案"
                        changed_r = True
            if changed_r:
                ans_txt = "\n".join(f"({lbl}) {amap[lbl]}" for lbl, _ in _sparts)
        if not ans_txt and not ans_figs and not ans_fig_by_part:
            ans_txt = "見原頁教師版參考答案"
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
            opt_lbl = role.split(":", 1)[1].upper()
            opt_idx = ord(opt_lbl) - ord("A")
            if opt_figs is None:
                opt_figs = [None, None, None, None]
            if 0 <= opt_idx < 4:
                opt_figs[opt_idx] = fd
                if opt_list and opt_list[opt_idx] == f"選項 {opt_lbl}":
                    opt_list[opt_idx] = ""
        else:
            raise ValueError(f"{qid}: unknown crop role {role}")
        crop_meta.append({k: spec[k] for k in ("file", "role", "page", "bbox_norm", "evidence") if k in spec})
    # Attach AI-visually-verified recovered vector figures (excluding ones already explicitly cropped)
    if qid in KEPT_VECS and not _crop_specs(qid) and not figs:
        kv = KEPT_VECS[qid]
        src_v = os.path.join(WS_DIR, "tools", "kept_vecs", kv["file"])
        if os.path.exists(src_v):
            os.makedirs(mod_fig_dir, exist_ok=True)
            dst_v = os.path.join(mod_fig_dir, kv["file"])
            shutil.copy2(src_v, dst_v)
            figs.append({"file": kv["file"], "width": kv.get("width", "260px")})
            stats["stem_figs"] += 1

    # Flatten nested (i)(ii) roman sub-parts into separate (a)(b)(c)... sub-questions
    # so each sub-part gets its own answer/analysis instead of a single picked conclusion.
    # _nested_display records each flat part's ORIGINAL label (e.g. "a(i)") so the
    # built stem can be relabelled back to the source numbering after cb.add().
    _nested_display = []
    if qtype == "short_answer" and _sparts and not ans_fig_by_part:
        _flat_stem, _stem_flat_changed, _stem_orig_labels = _flatten_roman_parts(stem_txt)
        if _stem_flat_changed:
            _flat_sol, _sol_flat_changed, _sol_orig_labels = _flatten_roman_parts(sol_txt)
            _, _flat_sparts = split_parts(_flat_stem)
            _accepted_ans = None
            if _sol_flat_changed:
                _, _flat_sol_parts = split_parts(_flat_sol)
                if len(_flat_sol_parts) == len(_flat_sparts):
                    _flat_ans, _ans_flat_changed, _ans_orig_labels = _flatten_roman_parts(ans_txt, broad=True)
                    if _ans_flat_changed:
                        _, _ap = split_parts(_flat_ans)
                        if len(_ap) == len(_flat_sparts) and all(s.strip() for _, s in _ap):
                            _accepted_ans = _flat_ans
                    if _accepted_ans is None:
                        _derived = derive_answer(_flat_sol, _flat_stem)
                        if _derived:
                            _, _ap2 = split_parts(_derived)
                            if len(_ap2) == len(_flat_sparts) and all(s.strip() for _, s in _ap2):
                                _accepted_ans = _derived
            if _accepted_ans is not None:
                # Strict triple check: stem/sol/ans must share identical flat labels
                # and every part must have non-empty text (rejects graph-only parts
                # whose solution is an image with no text, e.g. 繪畫題 (b)).
                def _seg_body(s: str) -> str:
                    return re.sub(r"^\s*\([a-z]\)[ \t]*", "", s).strip()

                _, _chk_sol = split_parts(_flat_sol)
                _, _chk_ans = split_parts(_accepted_ans)
                _labels = [l for l, _ in _flat_sparts]
                if (
                    [l for l, _ in _chk_sol] == _labels
                    and [l for l, _ in _chk_ans] == _labels
                    and _stem_orig_labels == _sol_orig_labels
                    and all(_seg_body(s) for _, s in _chk_ans)
                    and all(_seg_body(s) for _, s in _chk_sol)
                ):
                    stem_txt, sol_txt, ans_txt = _flat_stem, _flat_sol, _accepted_ans
                    _pfx, _sparts = split_parts(stem_txt)
                    _nested_display = list(_stem_orig_labels)
    if qid == "basic_enhanced_basic_enhanced_17_01":
        stem_txt = re.sub(r"\n\s*2\.\s+.*$", "", stem_txt, flags=re.S)
    if qid == "remedial_remedial_28_08":
        stem_txt = "在下列各圖中，求 $AP : PB$。(7 – 8)"
    if qid == "remedial_remedial_43_02":
        stem_txt = "在下列各題中，求單項式的 H.C.F. 和 L.C.M.。(1 – 6)\n$5ab$ 和 $2a^{2}b^{2}$"
    if qid == "remedial_remedial_41_10":
        sol_txt = re.sub(r"\\+\s*\$", "$", sol_txt)
        sol_txt = re.sub(r"\$([^$\n]+?)\s*\\+\s*\$", lambda mm: f"$$\\begin{{aligned}} {mm.group(1).strip()} \\end{{aligned}}$$", sol_txt)
    if qid == "remedial_remedial_21_06":
        stem_txt = "解下列各不等式，並在數線上表示其解。(1 – 6)\n$\\frac{-4x}{5} \\ge 20$"
        sol_txt = r"$$\begin{aligned} \frac{-4x}{5} \ge 20 \\ -4x \ge 100 \\ x \le -25 \end{aligned}$$"
    if sol_txt and re.fullmatch(r"[\s\\$]+", sol_txt):
        sol_txt = ""
    if qid == "qb_qb_13_103":
        stem_txt = re.sub(
            r"一間蛋糕麫包店[^\n]+",
            lambda _: r"一間蛋糕麫包店每天製作並售出 $x$ 個蛋糕，其中 $0 \le x \le 1800$。每天的總成本 \$C 可表示成 $C = 3000 + 5x$。每個蛋糕的售價為 \$S，其中 $S = 20 - \frac{x}{100}$。設每天的盈利為 \$P。",
            stem_txt,
        )
    if qid == "cont_assess_cont_assess_12_05":
        # Restore the flattened pipe-table stem as a bordered LaTeX array
        # (values verified against source page p.57; screenshot crop unnecessary
        # for this simple numeric table and would lose text searchability).
        stem_txt = re.sub(
            r"N\s*\|\s*42[^\n]*\n\s*t\s*\|\s*0[^\n]*",
            lambda _: r"$$\begin{array}{c|ccccc} N & 42 & 40 & 37 & 32 & 28 \\ \hline t & 0 & 3 & 6 & 9 & 12 \end{array}$$",
            stem_txt,
        )
    if qid == "cont_assess_cont_assess_04_04" and sol_figs:
        # The y=x^2+x+1 graph belongs to part (b) (drawing), not the first sub-question.
        sol_figs = {"b": sol_figs}
    if qid == "qb_qb_19_16":
        # Long-division layout object decodes garbled in aligned form; the
        # quotient/remainder are verified from the source working (qb p.2069).
        sol_txt = "商式 $2x^{2}+2x+2$，餘式 $3$"
    if qid == "cross_mcq_cross_mcq_01_01":
        sol_txt = re.sub(
            r"設原來的成本為.*?(?=我們可得)",
            lambda _: "設原來的成本為 $P$ 及 $r=\\frac{x}{100}$。新的成本是 $(1+r)P$，標價是 $1.8P$ 及售價是 $1.8P(1-r)$。\n",
            sol_txt,
            count=1,
            flags=re.S,
        )
    if qid == "qb_qb_19_01":
        # Answer text is supplied by answer_overrides.json; the long-division
        # working image stays in analysis only (sol_figs), not in the answer field.
        ans_figs = []
    if qid == "add_rev_add_rev_01_55":
        ans_txt = "(a) 作圖見解析\n(b) $9$"
        sol_txt = re.sub(r"\$\$([\s\S]*?)\$\$", lambda mm: "$$" + re.sub(r"\s*\n\s*", " ", mm.group(1)).strip() + "$$", sol_txt)
        sol_txt = re.sub(r"\$\$\s*\\begin\{aligned\}\s*\(b\)", r"(b) $$\\begin{aligned}", sol_txt)
        if not re.search(r"(?m)^\(a\)", sol_txt):
            sol_txt = "(a) 作圖見原卷解析\n" + (sol_txt if sol_txt.lstrip().startswith("(b)") else "(b) " + sol_txt)
    if qtype == "short_answer" and not ans_txt and not ans_figs and not ans_fig_by_part:
        flags.append("NO_SOURCE_ANSWER")
        stats["empty_ans"] += 1
    # Only flag VECTOR_DRAWING_CHECK when stem explicitly refers to an attached figure AND has no figure/option figure yet
    strict_cue_re = re.compile(
        r"(?:如圖|圖中|下圖|附圖|圖所示|右圖|左圖|下列各圖|上圖|見圖|in the figure|as shown|the figure shows|diagram below)",
        re.I,
    )
    if strict_cue_re.search(stem_txt) and not figs and not (opt_figs and any(opt_figs)):
        flags.append("VECTOR_DRAWING_CHECK")
        stats["vector_check"] += 1
    # Only flag FORMULA_CHECK if a broken formula artifact actually survived into final cleaned text!
    final_joined = stem_txt + "\n" + ans_txt + "\n" + sol_txt
    if re.search(r"\[formula\]|_FENCE:|\[\[(?:CHECK|EQ_CHECK)|__EMB_\d+__", final_joined):
        flags.append("FORMULA_CHECK")
        stats["formula_check"] += 1

    orig_qn = raw_item.get("orig_qnum") or q_seq
    has_pdf = bool(page_idx)
    if has_pdf:
        def _loc(key, probe, same_span=0, oid=None):
            if not key:
                return None
            e = page_idx["by_key"].get(key)
            start = int(e["start_page"]) if e else 1
            mn = max(ctx.min_page.get(key, start), start)
            pg = locate_page_mono(page_idx, key, orig_qn, probe, min_page=mn, max_span=same_span, fallback=mn, orig_id=oid)
            if pg and pg >= mn:
                ctx.min_page[key] = pg
            return pg

        q_page = _loc(q_key, stem_txt, oid=raw_item.get("orig_id"))
        if a_key and a_key == q_key:
            a_page = _loc(a_key, ans_txt or stem_txt, same_span=2, oid=raw_item.get("orig_id"))
        else:
            a_page = _loc(a_key, ans_txt or stem_txt, oid=raw_item.get("orig_id"))
        if sol_key and sol_key == q_key:
            sol_page = _loc(sol_key, sol_txt or ans_txt or stem_txt, same_span=2, oid=raw_item.get("orig_id"))
        elif sol_key:
            sol_page = _loc(sol_key, sol_txt or ans_txt or stem_txt, oid=raw_item.get("orig_id"))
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
    if it["id"] != qid:
        raise ValueError(f"item id {it['id']} differs from expected {qid}")
    # Restore ORIGINAL nested numbering "(a)(i)" in displayed stems: the builder
    # split on flat (a)(b)(c)... labels, so rewrite each sq's leading label back.
    if _nested_display:
        for _idx, _sq in enumerate(it["exercise"].get("item_list", [])):
            if _idx >= len(_nested_display):
                break
            _orig = _nested_display[_idx]
            if "(" not in _orig:
                continue
            _flat = chr(ord("a") + _idx)
            # "b(i)" -> "(b)(i)" (source numbering), not "(b(i))"
            _m_disp = re.fullmatch(r"([a-z])\(([^)]+)\)", _orig)
            _disp = f"({_m_disp.group(1)})({_m_disp.group(2)})" if _m_disp else f"({_orig})"
            for _blk in _sq.get("text") or []:
                _done = False
                for _ch in _blk.get("children", []):
                    if _ch.get("_type") == "span" and _ch.get("text", "").strip():
                        _ch["text"] = re.sub(rf"^(\s*)\({_flat}\)[ \t]*", rf"\1{_disp} ", _ch["text"], count=1)
                        _done = True
                        break
                if _done:
                    break
            for _k in ("plain_text", "search_text"):
                if _sq.get(_k):
                    _sq[_k] = re.sub(rf"^(\s*)\({_flat}\)[ \t]*", rf"\1{_disp} ", _sq[_k], count=1)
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
        leaf_order = []
        if mod_key == "qb":
            leaf_order = [SEC_TITLES[sec] for sec in SEC_ORDER]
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
            process_item(cb, ctx, page_idx, mod_key, mod_fig_dir, path_to_meta,
                         raw_item, leaf_title, leaf_idx_map[leaf_title], leaf_counters[leaf_title],
                         q_key, a_key, sol_key, extents_for([q_key, a_key, sol_key]), derive_flag)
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
                if mod_key in ("cont_assess", "term_exam"):
                    md = load_draft(sol_s["key"]) if sol_s else None
                    qd = load_draft(qs["key"])
                    raw_items = items_from_stems_and_marking(qd["blocks"], md["blocks"] if md else None)
                    leaf = qs["leaf_title"]
                    for ri in raw_items:
                        emit(ri, leaf, qs["key"], sol_s["key"] if sol_s else qs["key"],
                             sol_s["key"] if sol_s else None, bool(ri.get("_derive_from_sol")))
                elif mod_key == "qb":
                    m_ch = re.search(r"4A0([1-5])", qs["label"])
                    ch_num = int(m_ch.group(1)) if m_ch else 1
                    sd = load_draft(sol_s["key"]) if sol_s else load_draft(qs["key"])
                    raw_items = items_qbw(sd["blocks"], default_ch=ch_num)
                    for ri in raw_items:
                        leaf = SEC_TITLES.get(ri.get("sec") or "", None)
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
                    m_sec = re.search(r"_(\d+)c$", qs["label"])
                    m_ch = re.search(r"4A0([1-5])", qs["label"])
                    ch_num = m_ch.group(1) if m_ch else "1"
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
        print(f"  [MOD] {mod_full_title:36s}: {len(cb.items):4d} items | {len(sec_order):2d} leaves | pdf_pages={mod_total_pages:4d}", flush=True)

    keys = [(it["_meta"]["chapter_name"], it["_meta"]["section_name"], int(it["_meta"]["qnum"])) for it in all_items]
    dups = len(keys) - len(set(keys))
    bad_codes = [
        f"{ch['name']} > {sec['name']}"
        for ch in chapter_tree for sec in ch["children"]
        if re.search(r"\b4A\b|_S_C|_CHI\b|HKDSE|SolQAS", sec["name"])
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
    is_ready = (
        all_pdfs_ready
        and len(parse_errors) == 0
        and dups == 0
        and len(bad_codes) == 0
        and missing_imgs == 0
        and stats["empty_ans"] == 0
        and stats["vector_check"] == 0
        and stats["formula_check"] == 0
    )
    quality_gate = {
        "ready_for_sync": is_ready,
        "status": "READY_FOR_SYNC" if is_ready else "REVIEW_DRAFT",
        "all_pdfs_exported": all_pdfs_ready,
        "parse_errors": len(parse_errors),
        "duplicate_keys": dups,
        "bad_chapter_codes": len(bad_codes),
        "missing_images": missing_imgs,
        "empty_answers": stats["empty_ans"],
        "derived_answers": stats["derived_ans"],
        "vector_drawing_checks": stats["vector_check"],
        "formula_checks": stats["formula_check"],
        "multi_img_opts": stats["multi_img_opts"],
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

    print("\n=== 4A_TR_CN BUILD SUMMARY ===")
    print(f"Items: {len(all_items)} | Subqs: {stats['subqs']} | Leaves: {sum(len(c['children']) for c in chapter_tree)}")
    print(f"QTypes: single={stats['qtype_single_choice']}, multi={stats['qtype_multiple_choice']}, short={stats['qtype_short_answer']}")
    print(f"Figures: stem={stats['stem_figs']}, opt={stats['opt_figs']}, sol={stats['sol_figs']} | missing={missing_imgs} | multi_img_opts={stats['multi_img_opts']}")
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
