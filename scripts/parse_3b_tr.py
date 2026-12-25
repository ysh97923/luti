# -*- coding: utf-8 -*-
"""
Structured DOCX-Draft Parser for `3B_TR` (教图 创新数学【教师资源 英文版】 3B).

Reuses formula cleanup, KaTeX safety, logical image width, and 3-way page-linkage
helpers from `scripts/parse_1a_tr.py`, `scripts/parse_1b_tr.py`, and the battle-tested
`scripts/parse_2b_tr.py`, while adding 3B-specific handling:
  - Exact 14-module, 471-leaf catalog matching `books/3B_TR/CATALOG.md`
    (incl. TSA WS, Bridging to Senior Secondary, Essential Skills Worksheets,
     All-in-one Exam Pack topics 12-16 + DSE2019/2020, DSE Mock 11/12).
  - Essential Skills: topic-level Ans/Sol docs segmented by worksheet subtitle
    headers (`Algebraic Fractions (1)` ...), paired by (topic, worksheet, qnum).
  - Exam Pack: (sub_code, qnum) pairing via `parse_ep_by_subcode` for topics;
    DSE papers use marked-block parsing on their Sol docs.
  - DSE Mock `_T_` teacher docs are inline marked Sol docs (pairing strips `_t`).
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
from weixue_builder import ChapterBuilder, register_book_manifest

BOOK_ID = "3B_TR"
BOOK_NAME = "教图 创新数学【教师资源 英文版】 3B"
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


# No 3B-specific manually verified OLE fixes yet; any [[EQ_CHECK]] survivors are
# flagged FORMULA_CHECK in item flags / quality_gate for visual sign-off.
EQ_CHECK_MANUAL_NOTES = {}


def _normalize_3b_raw(s: str) -> str:
    """Fix 3B-specific Symbol glyphs, arc [[CHECK]] tokens, and left-brace systems."""
    if not s:
        return ""
    # Private-use / Symbol glyphs
    s = s.replace("\uf07e", "∼").replace("\uf0a2", "'").replace("\u2032", "'").replace("\u2033", "''")
    s = s.replace("\uf0ae", "→").replace("\uf0e8", "⇒").replace("\uf0b0", "°")
    s = s.replace("\uf0d0", "∠").replace("\uf044", "△").replace("\uf05c", "∴").replace("\uf027", "'")
    s = s.replace("\uf02d", "-").replace("\uf03d", "=").replace("\uf0b4", "×").replace("\uf0b8", "÷")
    s = s.replace("\uf0bb", "≈").replace("\uf040", "≅").replace("\uf05e", "⊥").replace("\uf02f", "/")
    # Arc notation produced by MathType MTEF: `$AB ⌢$[[CHECK]]` -> `$\overset{\frown}{AB}$`
    s = re.sub(
        r"\$\s*([A-Za-z0-9'’ ]{1,8}?)\s*⌢\s*\$\s*\[\[CHECK\]\]",
        lambda m: rf"$\overset{{\frown}}{{{m.group(1).strip()}}}$",
        s,
    )
    # Left-brace system produced by MathType: `$eq1 \\ eq2{$[[CHECK]]` -> `$$\begin{cases} ... \end{cases}$$`
    def _sys_fix(m):
        inner = re.sub(r"(?<!\\)%", r"\\%", m.group(1).strip())
        # Collapse dotted equation numbering cleanly
        return rf"$$\begin{{cases}} {inner} \end{{cases}}$$"

    s = re.sub(r"\$([^$\n]*?\\\\[^$\n]*?)\{\s*\$\s*\[\[CHECK\]\]", _sys_fix, s)
    # Trailing stray [[CHECK]] after balanced area expressions (Bridging 06)
    s = re.sub(r"\$\s*\[\[CHECK\]\]", "$", s)
    # Fix Word split negative exponents like `y-$^{2}$`, `)-$^{3}$`, `x-$^{n}$` -> `y$^{-2}$`
    s = re.sub(r"([A-Za-z0-9)\]])[-–−]\$\^\{([^{}]+)\}\$", r"\1$^{-\2}$", s)
    # Also fix `y^{6}x-$^{9}` when minus sits right before `$^{`
    s = re.sub(r"(?<=[A-Za-z0-9)\]])\s*[-–−]\s*\$\^\{([^{}]+)\}\$", r"$^{-\1}$", s)
    # HKD currency outside inline math: e.g. `$1 000`, `$125.50`
    s = re.sub(r"(?<!\\)\$(\d+(?:[ ,]\d{3})*(?:\.\d+)?)(?!\d)(?!\.\d)(?=(?:\s|$|[,.;:!?)\]]|[×÷]))", r"\\$\1", s)
    return s


def clean_text_3b(s: str) -> tuple[str, list[str], bool]:
    s = _normalize_3b_raw(s)
    txt, imgs, has_drw = p1b.clean_text_1b(s)
    # Merge split MathType/Word superscripts like `y$^{1}$+$^{1}$+$^{1}$` -> `y$^{1+1+1}$`
    while re.search(r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$", txt):
        txt = re.sub(
            r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$",
            lambda m: f"$^{{{m.group(1)}{m.group(2).replace('–','-').replace('−','-')}{m.group(3)}}}$",
            txt,
        )
    # Wrap multi-word phrases inside \frac{...} cleanly so KaTeX keeps spaces
    txt = txt.replace("Area of \\Delta", "\\text{Area of }\\triangle ")
    txt = txt.replace("Area of ", "\\text{Area of }") if "\\frac{Area of " in txt else txt
    # Remove any leaked trailing workbook/lesson headers
    lines = []
    for ln in txt.split("\n"):
        if re.match(r"^(?:Workbook|Lesson Worksheets|Further Practice|Preparation Worksheet)\s+3B\b", ln, re.I):
            continue
        lines.append(ln)
    txt = "\n".join(lines)
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    return txt, imgs, has_drw


# Visually verified decorative/avatar/QR icons (from 1B_TR blacklist, content MD5 prefixes)
DECORATIVE_MD5_BLACKLIST = {
    "31829632bc1b", "101e0f9501f6",  # cartoon girl avatar (alpha hairclip)
    "f0a6ae218fb6", "22ff550d8f75",  # cartoon dad avatar
    "bcfedc93049c", "b486c1b8b1e6",  # cartoon glasses girl avatar (pi hairclip)
    "ac7d6d53bf71", "76cceb29d661",  # orange exclamation badge icon
    "750dd028b06c", "4fb2244dce81",  # black pushpin icon
    "7c3d7a383646", "1f4b7618e757",  # QR video player frame
}


def copy_fig_to_mod_3b(raw_fn: str, mod_fig_dir: str, extent_px=None, overwrite=False):
    src = os.path.join(RAW_MEDIA_DIR, raw_fn)
    if not os.path.exists(src) or os.path.getsize(src) < 600:
        return None
    try:
        if hashlib.md5(open(src, "rb").read()).hexdigest()[:12] in DECORATIVE_MD5_BLACKLIST:
            return None
    except OSError:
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
    """Pair Q/Ans/Sol siblings across 3B naming variants.

    Handles: WB SolQAS, ExamPack _Main/_Answers/_Solution, DSE Mock _S_/_T_,
    BridgingExerciseS3 vs BridgingExercise_S3 Sol naming, RevMC vs RevisionTest.
    """
    x = label.lower()
    x = re.sub(r"bridgingexercise_s(\d)", r"bridgingexercises\1", x)
    x = x.replace("revmc", "revisiontest")
    x = re.sub(r"solqas_?", "", x)
    for _ in range(3):
        x = re.sub(r"_(?:sol|solutions?|answers?|ans|main|t|s|e)(?=_|$)", "", x)
    return f"{mod}::{x}"


def _split_newline_blocks(blocks: list[dict]) -> list[dict]:
    """Split multi-line paragraph blocks so `^(\\d+)\\.\\s+(.*)$` Q_START can match.

    Word `<w:br>` newlines inside a numbered block (e.g. ExamPack Answers
    `1.\\t(a)...\\n\\tcoordinates...`) otherwise defeat the `$`-anchored regex.
    """
    out = []
    for blk in blocks:
        if blk.get("type") == "p" and "\n" in (blk.get("text") or ""):
            for j, part in enumerate(blk["text"].split("\n")):
                # `7.[[IMG:x.png]] stem...` -> `7. [[IMG:x.png]] stem...` so Q_START matches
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


def _merge_lone_qnum_blocks(blocks: list[dict]) -> list[dict]:
    """Merge lone `6.` number-only blocks with the following paragraph (ExamPack MC stems)."""
    out = []
    i = 0
    while i < len(blocks):
        blk = blocks[i]
        if blk.get("type") == "p" and re.fullmatch(r"\d{1,3}\.", (blk.get("text") or "").strip()):
            if i + 1 < len(blocks) and blocks[i + 1].get("type") == "p":
                merged = {"type": "p", "text": f"{blk['text'].strip()} {(blocks[i + 1].get('text') or '').strip()}"}
                if blk.get("_orig_has_drawing") or blocks[i + 1].get("_orig_has_drawing"):
                    merged["_orig_has_drawing"] = True
                out.append(merged)
                i += 2
                continue
        out.append(blk)
        i += 1
    return out


def parse_ep_blocks_3b(blocks: list[dict], is_question_doc: bool = False):
    """parse_ep_by_subcode with newline-split + lone-qnum merge preprocessing."""
    pre = _merge_lone_qnum_blocks(_split_newline_blocks(blocks))
    return p1b.parse_ep_by_subcode(pre, is_question_doc=is_question_doc)


def parse_marked_blocks_3b(blocks: list[dict]) -> list[dict]:
    """Parse docs where each question is followed by `Answer:` and `Solution:` blocks."""
    cleaned = []
    for blk in _split_newline_blocks(p1b._preprocess_blocks_for_parse(blocks)):
        if blk.get("type") == "p":
            raw = blk.get("text", "").strip()
            # Stop WB chapter header from being absorbed into previous question
            if re.match(r"^Workbook\s+3B\b", raw, re.I):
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
        if cur is not None and state in ("ans", "sol", "waf") and re.match(
            r"^(?:Self\s+Check|Instant\s+Practice|Skill\s+\d+|Check\s*Point|Classwork|Assignment)\b", raw, re.I
        ):
            # Section-reset boundary in LessonWS/FurtherPractice Sol docs
            # (e.g. `Self Check` Q1 -> `Instant Practice` Q1): flush so the next
            # section's Q1 starts fresh instead of concatenating answers.
            flush()
            state = "stem"
            continue
        if re.match(r"^(?:END OF PAPER|END)\s*$", raw, re.I):
            # Doc/paper finished. Anything after (e.g. Mock T trailing `Answers` summary
            # list numbered 1..N) must NOT be re-parsed as new questions. Checked before
            # the WAF skip so a trailing Wrong Answer Feedback cannot swallow this.
            flush()
            break
        if re.match(r"^Answers?\s*:?$", raw, re.I) and state in ("sol", "waf") and len(items) >= 2:
            # Trailing answers-summary list in Sol docs (Mock T etc.): stop, do not re-parse as questions
            flush()
            break
        if re.match(r"^Wrong\s+Answer\s+Feedback\s*:?\s*$", raw, re.I):
            if cur:
                state = "waf"
            continue
        if re.match(r"^Answer\s*:\s*_+\s*$", raw, re.I):
            # TSA question blank line (`Answer: ____`); the real answer followed by `Answer:` in Sol docs
            continue
        if re.match(r"^Level\s+\d+\s*$", raw, re.I):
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
        if re.match(r"^Answers?\s*:?$", raw, re.I) and state == "sol" and len(items) >= 2:
            # Trailing answers-summary list in Sol docs (Mock T etc.): stop, do not re-parse as questions
            flush()
            break
        if base.HEADER_SKIP_RE.match(raw) or (state != "sol" and base.SECTION_SKIP_RE.match(raw) and not base.Q_START_RE.match(raw)):
            continue
        if re.match(r"^(?:END OF PAPER|END)\s*$", raw, re.I):
            # Doc/paper finished. Anything after (e.g. Mock T trailing `Answers` summary
            # list numbered 1..N) must NOT be re-parsed as new questions.
            flush()
            break
        if re.match(r"^(?:Refer\s+to\s+(?:Book|HK|TSA)|Public\s+Exam\s+Reference:)", raw, re.I):
            continue

        m_q = base.Q_START_RE.match(raw)
        if m_q:
            qn = int(m_q.group(1))
            can_start = (
                cur is None
                or (state != "stem" and (qn == cur["orig_qnum"] + 1 or (qn == 1 and cur["orig_qnum"] >= 2) or (cur["orig_qnum"] < qn <= cur["orig_qnum"] + 5)))
                or (state == "stem" and qn == cur["orig_qnum"] + 1)
            )
            if can_start:
                flush()
                cur = {
                    "orig_qnum": qn,
                    "stem_lines": [m_q.group(2).strip()],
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


def parse_trailing_ans_doc_3b(blocks: list[dict]) -> list[dict]:
    """Parse docs with trailing `Answers` section (PrepWS, Further Practice Boosting).
    Also handles:
      - Skipping `Reflection` teacher/student feedback footer before `END` / `Answers`.
      - Reading table-based answer entries whose first cell holds the question number (e.g. Ch12 freq tables).
    """
    pre = _split_newline_blocks(p1b._preprocess_blocks_for_parse(blocks))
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
            # Lone `1.` heading block before a table answer (PrepWS 8.5/11.5 Q1)
            m_lone = re.fullmatch(r"(\d{1,3})\.", txt)
            if m_lone:
                cur_qn = int(m_lone.group(1))
                amap.setdefault(cur_qn, "")
                continue
            # Support multi-question single lines like `1. foo\t2. bar`
            m_q = re.match(r"^(\d{1,3})\.\s+(.*)$", txt)
            if m_q:
                parts = re.split(r"(?:\t+|\s{2,})(?=\d{1,3}\.\s+)", txt)
                for pt in parts:
                    mp = re.match(r"^(\d{1,3})\.\s+(.*)$", pt.strip())
                    if mp:
                        cur_qn = int(mp.group(1))
                        amap[cur_qn] = (amap.get(cur_qn, "") + "\n" + mp.group(2).strip()).strip()
                    elif cur_qn is not None:
                        amap[cur_qn] = (amap.get(cur_qn, "") + "\n" + pt.strip()).strip()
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


def strip_mark_tokens(ans: str) -> str:
    """Clean trailing marking scheme tokens like `1A`, `2M`, `(1 mark)` from final answers."""
    if not ans:
        return ""
    lines = []
    for ln in ans.splitlines():
        ln = re.sub(r"\s+\d+[AM](?:\s*\+\s*\d+[AM])*\s*$", "", ln).strip()
        ln = re.sub(r"\s*\(\d+\s*marks?\)\s*$", "", ln, flags=re.I).strip()
        if ln:
            lines.append(ln)
    return "\n".join(lines).strip()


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


ESSENTIAL_HEADER_RE = re.compile(r"\((\d+)\)\s*$")


def _load_draft_blocks(key: str):
    path = os.path.join(DRAFT_DIR, f"{key}.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _segment_essential_blocks(blocks: list[dict]) -> dict[int, list[dict]]:
    """Segment an Essential Skills Ans/Sol doc by worksheet subtitle headers.

    Sol headers look like `KS3-J13-01(a)-1\\t\\tAlgebraic Fractions (1)`;
    Ans headers look like `Algebraic Fractions (1)`.
    """
    segments: dict[int, list[dict]] = {}
    cur_ws = None
    for blk in blocks:
        if blk.get("type") == "p":
            t = (blk.get("text") or "").strip()
            m = ESSENTIAL_HEADER_RE.search(t)
            # True Sol headers carry a KS3 code prefix (`KS3-J07-01\t\t<Title> (n)`);
            # Ans headers are bare titles (`<Title> (n)`). Arithmetic solution lines
            # ending in `(10)` etc. must NOT become bogus segments.
            is_header = bool(
                m and len(t) < 90 and (re.match(r"^KS3-", t) or re.fullmatch(r"[A-Za-z][A-Za-z ,&]*\(\d+\)", t))
            )
            if is_header:
                cur_ws = int(m.group(1))
                segments.setdefault(cur_ws, [])
                continue
        if cur_ws is not None:
            segments[cur_ws].append(blk)
    return segments


def _parse_essential_ans_segment(blocks: list[dict]) -> dict[int, str]:
    """Parse one Ans segment; answers may pack several `1. .. 2. ..` per block."""
    out: dict[int, str] = {}
    cur_q = None
    for blk in blocks:
        if blk.get("type") == "tbl":
            if cur_q is not None:
                tbl_s = "\n".join(" | ".join(c.replace("\n", " ").strip() for c in r) for r in blk["rows"])
                out[cur_q] = (out.get(cur_q, "") + "\n" + tbl_s).strip()
            continue
        txt = (blk.get("text") or "").strip()
        if not txt:
            continue
        parts = re.split(r"(?=(?:^|\t+|\s{2,})\d{1,3}\.\s+)", txt)
        for pt in parts:
            pt = pt.strip()
            if not pt:
                continue
            mp = re.match(r"^(\d{1,3})\.\s+(.*)$", pt, re.S)
            if mp and (cur_q is None or int(mp.group(1)) == cur_q + 1 or int(mp.group(1)) == 1):
                cur_q = int(mp.group(1))
                out[cur_q] = (out.get(cur_q, "") + "\n" + mp.group(2).strip()).strip()
            elif cur_q is not None:
                out[cur_q] = (out.get(cur_q, "") + "\n" + pt).strip()
    return out


def build_essential_maps(sol_entry, ans_entry):
    """Return ({ws: {qnum: (ans_lines, sol_lines)}}, {ws: {qnum: ans_str}})."""
    sol_by_ws: dict[int, dict[int, tuple[list[str], list[str]]]] = {}
    ans_by_ws: dict[int, dict[int, str]] = {}
    if sol_entry:
        doc = _load_draft_blocks(sol_entry["key"])
        if doc:
            for ws_no, seg_blocks in _segment_essential_blocks(doc.get("blocks") or []).items():
                parsed = parse_marked_blocks_3b(seg_blocks)
                sol_by_ws[ws_no] = {
                    q["orig_qnum"]: (q.get("ans_lines") or [], q.get("sol_lines") or []) for q in parsed
                }
    if ans_entry:
        doc = _load_draft_blocks(ans_entry["key"])
        if doc:
            for ws_no, seg_blocks in _segment_essential_blocks(doc.get("blocks") or []).items():
                ans_by_ws[ws_no] = _parse_essential_ans_segment(seg_blocks)
    return sol_by_ws, ans_by_ws


def essential_topic_of(label: str):
    m = re.match(r"^KS3_ESWS_(.+?)(?:(\d+)|_Ans|_Sol)_E$", label)
    if not m:
        return None, None
    return m.group(1), (int(m.group(2)) if m.group(2) else None)


def _clean_ep_sol_text(txt: str) -> str:
    """Drop ExamPack skipped-solution / skipped-feedback boilerplate from analysis."""
    lines = []
    for ln in (txt or "").splitlines():
        if re.match(r"^Wrong\s+Answer\s+Feedback\s*:?\s*$", ln.strip(), re.I):
            break
        if "feedback is skipped" in ln.lower():
            continue
        lines.append(ln)
    out = "\n".join(lines).strip()
    if "solution is skipped" in out.lower():
        rest = [ln for ln in out.splitlines() if "solution is skipped" not in ln.lower()
                and not re.match(r"^Public Exam Reference\s*:", ln.strip(), re.I)]
        out = "\n".join(rest).strip()
    return out


def main():
    with open(MANIFEST_PATH, encoding="utf-8") as f:
        cfg = json.load(f)

    sources = cfg["sources"]
    mod_order = cfg["meta"]["module_order"]
    mod_titles = cfg["meta"]["module_titles"]
    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Index solutions and shared answers per module
    sol_by_pair = {}
    ans_by_pair = {}
    ans_by_mod = collections.defaultdict(list)
    for s in sources:
        if s["role"] == "solution":
            sol_by_pair[norm_pair_key(s["module"], s["label"])] = s
        elif s["role"] == "answer":
            ans_by_pair[norm_pair_key(s["module"], s["label"])] = s
            ans_by_mod[s["module"]].append(s)

    # Essential Skills topic-level Ans/Sol indexes (slug -> entry)
    essential_sol_by_slug = {}
    essential_ans_by_slug = {}
    for s in sources:
        if s["module"] != "essential_ws":
            continue
        slug, _num = essential_topic_of(s["label"])
        if s["role"] == "solution" and slug:
            essential_sol_by_slug[slug] = s
        elif s["role"] == "answer" and slug:
            essential_ans_by_slug[slug] = s
    essential_maps_cache: dict[str, tuple] = {}

    def essential_maps(slug: str):
        if slug not in essential_maps_cache:
            essential_maps_cache[slug] = build_essential_maps(
                essential_sol_by_slug.get(slug), essential_ans_by_slug.get(slug)
            )
        return essential_maps_cache[slug]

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
            pair_key = norm_pair_key(mod_key, qs["label"])
            sol_s = sol_by_pair.get(pair_key)
            ans_s = ans_by_pair.get(pair_key)
            if ans_s is None and mod_key in ("wb", "bridging_ex", "bridging_senior") and ans_by_mod.get(mod_key):
                # Shared whole-book/topic Answers doc (linkage only; answers come from Sol docs)
                ans_s = ans_by_mod[mod_key][0]

            is_essential = mod_key == "essential_ws"
            ess_slug, ess_ws_no = essential_topic_of(qs["label"]) if is_essential else (None, None)
            if is_essential:
                sol_s = essential_sol_by_slug.get(ess_slug, sol_s)
                ans_s = essential_ans_by_slug.get(ess_slug, ans_s)
            is_ep_topic = mod_key == "exam_pack" and not re.match(r"^DSE\d{4}_", qs["label"], re.I)

            canonical_s = qs if (is_essential or is_ep_topic) else (sol_s or qs)
            draft_path = os.path.join(DRAFT_DIR, f"{canonical_s['key']}.json")
            if not os.path.exists(draft_path):
                parse_errors.append({"source": qs["key"], "error": f"Missing draft: {draft_path}"})
                continue
            with open(draft_path, encoding="utf-8") as df:
                doc_data = json.load(df)
            doc_extents = dict(doc_data.get("media_extents") or {})
            # Merge extents from sibling Q/Ans/Sol drafts (figures may live in any of them)
            for sib in (qs, sol_s, ans_s):
                if sib and sib["key"] != canonical_s["key"]:
                    sib_doc = _load_draft_blocks(sib["key"])
                    if sib_doc:
                        for k, v in (sib_doc.get("media_extents") or {}).items():
                            doc_extents.setdefault(k, v)

            try:
                if is_essential:
                    # Essential worksheets: real questions start at `Instant Practice`.
                    # Earlier sections (Objective / Problem Solving Key / Typical Question)
                    # may contain numbered statements (e.g. Surds (2) key items 1./2.)
                    # that would hijack numbering and misalign Sol/Ans pairing.
                    _eblocks = doc_data["blocks"]
                    for _bi, _bb in enumerate(_eblocks):
                        if re.match(r"^\s*(?:\[\[DRAWING[^\]]*\]\]\s*)?Instant Practice", _bb.get("text") or ""):
                            _eblocks = _eblocks[_bi:]
                            break
                    parsed_qs, _tail_ans, _tail_sol = p1b.parse_questions_1b(_split_newline_blocks(_eblocks), embedded_qb=False)
                    sol_by_ws, ans_by_ws = essential_maps(ess_slug)
                    seg_sol = sol_by_ws.get(ess_ws_no or -1, {})
                    seg_ans = ans_by_ws.get(ess_ws_no or -1, {})
                    for q in parsed_qs:
                        qn0 = q["orig_qnum"]
                        a_lines, s_lines = seg_sol.get(qn0, ([], []))
                        q["ans_lines"] = list(a_lines) if a_lines else ([seg_ans[qn0]] if qn0 in seg_ans else [])
                        q["sol_lines"] = list(s_lines)
                        q["has_drawing"] = any("[[DRAWING" in ln for ln in (q.get("stem_lines") or []))
                elif is_ep_topic:
                    parsed_qs = parse_ep_blocks_3b(doc_data["blocks"], is_question_doc=True)
                    ep_ans_map: dict = {}
                    ep_sol_map: dict = {}
                    if ans_s:
                        adoc = _load_draft_blocks(ans_s["key"])
                        if adoc:
                            ep_ans_map = parse_ep_blocks_3b(adoc.get("blocks") or [], is_question_doc=False)
                    if sol_s:
                        sdoc = _load_draft_blocks(sol_s["key"])
                        if sdoc:
                            ep_sol_map = parse_ep_blocks_3b(sdoc.get("blocks") or [], is_question_doc=False)
                    for q in parsed_qs:
                        ek = (q.get("sub_code", "ROOT"), q["orig_qnum"])
                        q["ans_lines"] = [ep_ans_map[ek]] if ep_ans_map.get(ek) else []
                        sol_txt0 = _clean_ep_sol_text(ep_sol_map.get(ek, ""))
                        q["sol_lines"] = [sol_txt0] if sol_txt0 else []
                        if not q["ans_lines"] and sol_txt0 and len(q.get("opts") or {}) >= 4:
                            # Answers doc occasionally skips an MC entry (e.g. 14E Q39);
                            # the Solution entry then starts with the answer letter line.
                            _lines = [ln.strip() for ln in sol_txt0.splitlines() if ln.strip()]
                            _cand = [ln for ln in _lines if not re.match(r"^Public Exam Reference\s*:", ln, re.I)]
                            if _cand and re.fullmatch(r"[A-D]", _cand[0]):
                                q["ans_lines"] = [_cand[0]]
                        q["has_drawing"] = any("[[DRAWING" in ln for ln in (q.get("stem_lines") or []))
                elif sol_s or mod_key == "qb":
                    # Authoritative single-column Sol doc (inline Answer:/Solution:) per iron law
                    parsed_qs = parse_marked_blocks_3b(doc_data["blocks"])
                else:
                    parsed_qs = parse_trailing_ans_doc_3b(doc_data["blocks"])
            except Exception as exc:
                parse_errors.append({"source": qs["key"], "error": str(exc)})
                continue

            if not parsed_qs:
                parse_errors.append({"source": qs["key"], "error": "Zero questions extracted"})
                continue

            q_seq = 0
            for q in parsed_qs:
                orig_qn = q["orig_qnum"]
                raw_stem = "\n".join(q["stem_lines"])
                stem_txt, stem_imgs, stem_drw = clean_text_3b(raw_stem)
                if not stem_txt and not stem_imgs:
                    continue

                raw_ans = strip_mark_tokens("\n".join(q["ans_lines"]))
                raw_sol = "\n".join(q["sol_lines"])
                ans_txt, ans_imgs, ans_drw = clean_text_3b(raw_ans)
                sol_txt, sol_imgs, sol_drw = clean_text_3b(raw_sol)

                figs = []
                for im in dict.fromkeys(stem_imgs):
                    fd = copy_fig_to_mod_3b(im, mod_fig_dir, extent_px=doc_extents.get(im))
                    if fd:
                        figs.append({"file": fd["file"], "width": fd["width"]})
                        path_to_meta[fd["file"]] = fd
                        stats["stem_figs"] += 1

                sol_figs = []
                for im in dict.fromkeys(sol_imgs + ans_imgs):
                    fd = copy_fig_to_mod_3b(im, mod_fig_dir, extent_px=doc_extents.get(im))
                    if fd:
                        sol_figs.append({"file": fd["file"], "width": fd["width"]})
                        path_to_meta[fd["file"]] = fd
                        stats["sol_figs"] += 1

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
                            ot, oimgs, odrw = clean_text_3b(opts[k])
                            of = None
                            if oimgs:
                                fd = copy_fig_to_mod_3b(oimgs[0], mod_fig_dir, extent_px=doc_extents.get(oimgs[0]))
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
                            ot, oimgs, _ = clean_text_3b(opts[k])
                            opt_dump.append(f"{k}. {ot}")
                        stem_txt = (stem_txt + "\n" + "\n".join(opt_dump)).strip()
                elif opts:
                    flags.append("CHOICE_ALIGNMENT_CHECK")
                    opt_dump = []
                    for k in sorted(opts.keys()):
                        ot, _, _ = clean_text_3b(opts[k])
                        opt_dump.append(f"{k}. {ot}")
                    stem_txt = (stem_txt + "\n" + "\n".join(opt_dump)).strip()

                if qtype == "short_answer" and not ans_txt:
                    flags.append("NO_SOURCE_ANSWER")
                    stats["empty_ans"] += 1
                if (stem_drw or q.get("has_drawing")) and not figs:
                    flags.append("VECTOR_DRAWING_CHECK")
                    stats["vector_check"] += 1
                if re.search(r"\[\[(?:CHECK|EQ_CHECK)", stem_txt + ans_txt + sol_txt):
                    flags.append("FORMULA_CHECK")
                    stats["formula_check"] += 1

                # Locate 3-way pages if vector PDF export is available for this module
                q_key = qs["key"]
                a_key = ans_s["key"] if ans_s else (sol_s["key"] if sol_s else q_key)
                sol_key = sol_s["key"] if sol_s else (q_key if sol_txt else None)
                q_page = base.locate_page(page_idx, q_key, orig_qn, stem_txt, fallback=1) if has_pdf else 1
                a_page = base.locate_page(page_idx, a_key, orig_qn, (ans_txt or stem_txt), fallback=None) if has_pdf else None
                sol_page = base.locate_page(page_idx, sol_key, orig_qn, (sol_txt or ans_txt or stem_txt), fallback=None) if (has_pdf and sol_key) else None
                if has_pdf and a_key == sol_key and sol_page:
                    a_page = sol_page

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
        if re.search(r"\b3B\b|_S_E|_E\b|SolQAS", sec["name"])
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
    mcp_list = [it["exercise"] for it in all_items]
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump(mcp_list, f, ensure_ascii=False, indent=2)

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

    print("\n=== 3B_TR BUILD SUMMARY ===")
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
