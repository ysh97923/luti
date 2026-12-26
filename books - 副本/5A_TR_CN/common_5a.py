# -*- coding: utf-8 -*-
"""Shared helpers for the 5A_TR_CN family parsers.

Reuses the 3A/1A/1B cleaners and retargets their path globals to 5A_TR_CN.

Contract for family parsers
- clean() keeps every figure as a placeholder  ⟦IMG:<raw_name>⟧  at its original
  position. The builder turns placeholders into image nodes, so raw names must
  never be dropped from the text.
- clean() removes [[CHECK]] tokens and reports them with the CHECK_REMOVED flag.
- Each leaf written to workspaces/5A_TR_CN/<module>/leaves.json is a dict with
  "leaf_key", "order", "title" (catalog title without numbering) and "items".
"""
import collections
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import parse_1a_tr as base  # noqa: E402
import parse_1b_tr as p1b  # noqa: E402
import helpers as p3a  # noqa: E402
from weixue_builder import split_parts  # noqa: E402,F401

BOOK_ID = "5A_TR_CN"
BOOK_NAME = "培生 高中數學與生活【教师资源 中文版】 5A"
WS_DIR = os.path.join(ROOT, "workspaces", BOOK_ID)
DRAFT_DIR = os.path.join(WS_DIR, "docx_draft")
RAW_MEDIA_DIR = os.path.join(DRAFT_DIR, "raw_media")
MANIFEST_PATH = os.path.join(ROOT, "books", BOOK_ID, "sources.json")

for _m in (base, p1b, p3a):
    _m.BOOK_ID = BOOK_ID
    _m.BOOK_NAME = BOOK_NAME
    _m.WS_DIR = WS_DIR
    _m.DRAFT_DIR = DRAFT_DIR
    _m.RAW_MEDIA_DIR = RAW_MEDIA_DIR
    _m.MANIFEST_PATH = MANIFEST_PATH

IMG_TOKEN_RE = re.compile(r"\[\[IMG:([^\]]+)\]\]")
DRAWING_WRAP_RE = re.compile(r"\[\[DRAWING[^\[\]]*(\[\[IMG:[^\]]+\]\])[^\[\]]*\]\]")
IMG_PH_RE = re.compile(r"⟦IMG:([^⟧]+)⟧")
CHECK_RE = re.compile(r"\[\[CHECK\]\]|\[\[EQ_CHECK:[^\]]*\]\]")
ARC_RE = re.compile(r"([A-Z]{1,5})\s*⌢")
CASES_RE = re.compile(r"\$([^$\n]*?\\\\[^$\n]*?)\{\s*\$\s*\[\[CHECK\]\]")
SPLIT_EXP_RE = re.compile(r"([A-Za-z0-9)\]])[-–−]\$\^\{([^{}]+)\}\$")
SPLIT_EXP_RE2 = re.compile(r"(?<=[A-Za-z0-9)\]])\s*[-–−]\s*\$\^\{([^{}]+)\}\$")
SUP_MERGE_RE = re.compile(r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$")
UNCLOSED_VAR_RE = re.compile(r"\$([A-Za-z])(?=\s+(?:be|is|are|denotes|represents|will|has|can)\b)")
UNCLOSED_CAP_RE = re.compile(r"\$([A-Z])(?=,\s+[a-z])")
DOLLAR_SLASH_RE = re.compile(r"(?<!\\)\$(?=/)")
DOLLAR_RE = re.compile(r"(?<!\\)\$")
STASH_RE = re.compile(r"\x01(\d+)\x01")

# Symbol / Wingdings private-use glyphs seen in the 5A_TR_CN drafts.
# Symbol-font code points are mapped to their Unicode meaning; the rest were
# identified from context (see books/5A_TR_CN/STATUS.md).
PUA_MAP = {
    "\uf029": ")",
    "\uf031": "1",
    "\uf040": "≅",
    "\uf044": "△",
    "\uf050": "□",
    "\uf052": "□",
    "\uf066": "φ",
    "\uf067": "γ",
    "\uf072": "△",
    "\uf074": "τ",
    "\uf07c": "|",
    "\uf07e": "∼",
    "\uf080": "∠",
    "\uf083": "∴",
    "\uf084": "∠",
    "\uf09d": "∠",
    "\uf0a2": "′",
    "\uf0a8": "□",
    "\uf0b7": "•",
    "\uf0fb": "✗",
    "\uf0fc": "✓",
}
PUA_LOG = collections.Counter()

_PAGE_INDEX = {}


def close_open_dollar(line: str) -> str:
    """Close a math span that the source breaks across lines (odd $ count, last $ opens math)."""
    hits = list(DOLLAR_RE.finditer(line))
    if not hits or len(hits) % 2 == 0:
        return line
    nxt = line[hits[-1].start() + 1:hits[-1].start() + 2]
    return line.rstrip() + "$" if nxt and nxt in "[({\\" else line


def fix_structures(s: str) -> str:
    """Arc, left-brace system, split-superscript and source-typo fixes. Run before [[CHECK]] removal."""
    s = ARC_RE.sub(lambda m: "\\overset{\\frown}{" + m.group(1) + "}", s)
    s = CASES_RE.sub(
        lambda m: "$$\\begin{cases} " + re.sub(r"(?<!\\)%", r"\\%", m.group(1).strip()) + " \\end{cases}$$", s)
    s = SPLIT_EXP_RE.sub(r"\1$^{-\2}$", s)
    s = SPLIT_EXP_RE2.sub(r"$^{-\1}$", s)
    s = UNCLOSED_VAR_RE.sub(r"$\1$", s)
    s = UNCLOSED_CAP_RE.sub(r"$\1$", s)
    s = DOLLAR_SLASH_RE.sub(r"\\$", s)
    s = "\n".join(close_open_dollar(ln) for ln in s.split("\n"))
    while SUP_MERGE_RE.search(s):
        s = SUP_MERGE_RE.sub(
            lambda m: "$^{" + m.group(1) + m.group(2).replace("–", "-").replace("−", "-") + m.group(3) + "}$", s)
    return s


def _is_currency(inner: str) -> bool:
    """A span that opens with a digit and reads as prose is HKD currency, not math."""
    if re.fullmatch(r"\d{1,3}(?:[ ,]\d{3})+(?:\.\d+)?", inner.strip()) or re.fullmatch(r"\d[\d.]*\s*[,;]\s*", inner):
        return True
    if "\\" in inner or re.search(r"[\^_=(){}\[\]+*/<>]", inner):
        return False
    return bool(re.search(r"\b[a-z]{3,}\b", inner))


def stash_math(text: str, store: list) -> str:
    """Move $...$ and $$...$$ spans out of the text so the legacy currency rules cannot touch them."""
    out = []
    for line in text.split("\n"):
        parts, last, scan = [], 0, 0
        while True:
            m = DOLLAR_RE.search(line, scan)
            if m is None:
                break
            o = m.start()
            if line.startswith("$$", o):
                c = line.find("$$", o + 2)
                if c < 0:
                    break
                end = c + 2
            else:
                m2 = DOLLAR_RE.search(line, o + 1)
                if m2 is None:
                    break
                if line[o + 1:o + 2].isdigit() and _is_currency(line[o + 1:m2.start()]):
                    scan = o + 1
                    continue
                end = m2.start() + 1
            span = line[o:end]
            if "⟦" in span:
                scan = end
                continue
            parts.append(line[last:o])
            store.append(span)
            parts.append(f"\x01{len(store) - 1}\x01")
            last = scan = end
        parts.append(line[last:])
        out.append("".join(parts))
    return "\n".join(out)


def _strip_underline(body: str) -> str:
    while r"\underline{" in body:
        nxt = re.sub(r"\\underline\{((?:[^{}]|\{[^{}]*\})*)\}", r"\1", body)
        if nxt == body:
            break
        body = nxt
    return body


def restore_math(text: str, store: list, strip_underline: bool = False) -> str:
    def _fmt(m):
        span = store[int(m.group(1))]
        if span.startswith("$$"):
            body = span[2:-2]
            if strip_underline:
                body = _strip_underline(body)
            return "$$" + re.sub(r"(?<!\\)%", r"\\%", body) + "$$"
        body = span[1:-1].strip()
        if strip_underline:
            body = _strip_underline(body)
        body = re.sub(r"(?<!\\)%", r"\\%", body)
        if "\\\\" in body and "\\begin{" not in body:
            return f"\n$$\\begin{{aligned}} {body} \\end{{aligned}}$$\n"
        return f"${body}$"

    return STASH_RE.sub(_fmt, text)


def clean(text: str, strip_underline: bool = False):
    """Return (cleaned_text, flags). Figures stay as ⟦IMG:raw⟧ placeholders."""
    s = text or ""
    s = DRAWING_WRAP_RE.sub(lambda m: m.group(1), s)
    s = IMG_TOKEN_RE.sub(lambda m: f"⟦IMG:{m.group(1).strip()}⟧", s)
    for ch, rep in PUA_MAP.items():
        s = s.replace(ch, rep)

    def _unknown(m):
        PUA_LOG[m.group(0)] += 1
        return ""

    s = re.sub(r"[\uE000-\uF8FF]", _unknown, s)
    s = fix_structures(s)
    flags = []
    if CHECK_RE.search(s):
        s = CHECK_RE.sub("", s)
        flags.append("CHECK_REMOVED")
    store = []
    s = stash_math(s, store)
    txt, _imgs, drw = p3a.clean_text_2b(s, strip_underline=strip_underline)
    txt = restore_math(txt, store, strip_underline)
    if CHECK_RE.search(txt):
        txt = CHECK_RE.sub("", txt)
        if "CHECK_REMOVED" not in flags:
            flags.append("CHECK_REMOVED")
    if drw:
        flags.append("VECTOR_DRAWING_CHECK")
    txt = re.sub(r"[ \t]+\n", "\n", txt)
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    return txt, flags


def strip_marks(text: str, is_analysis: bool = False) -> str:
    return p3a.strip_mark_tokens(text, is_analysis=is_analysis)


def realign(stem_txt: str, ans_txt: str) -> str:
    return p3a.realign_ans_parts(stem_txt, ans_txt)


def figs_in(text: str):
    return IMG_PH_RE.findall(text or "")


def load_draft(key: str) -> dict:
    with open(os.path.join(DRAFT_DIR, f"{key}.json"), encoding="utf-8") as f:
        return json.load(f)


def load_sources() -> list:
    with open(MANIFEST_PATH, encoding="utf-8") as f:
        return json.load(f)["sources"]


def load_page_map(mod: str) -> dict:
    with open(os.path.join(WS_DIR, mod, "page_map.json"), encoding="utf-8") as f:
        pm = json.load(f)
    return {e["key"]: e for e in pm["entries"]}


def page_index(mod: str):
    if mod not in _PAGE_INDEX:
        _PAGE_INDEX[mod] = base.build_mod_page_index(mod)
    return _PAGE_INDEX[mod]


def locate(mod: str, entry_key: str, qn, probe: str, min_page: int = 0, max_span: int = 0, fallback=None):
    """Physical page (1-based, merged_source.pdf) for probe text inside entry_key."""
    return p3a.locate_page_monotonic(page_index(mod), entry_key, qn, probe, min_page, max_span, fallback)


def write_leaves(mod: str, leaves: list) -> str:
    out = os.path.join(WS_DIR, mod, "leaves.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"module": mod, "leaves": leaves}, f, ensure_ascii=False, indent=1)
    return out

