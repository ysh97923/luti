# -*- coding: utf-8 -*-
"""Apply comprehensive full-audit repairs (Steps 2 & 3) to 2B_TR dataset cleanly & idempotently."""
import hashlib
import json
import pathlib
import re
import sys
from PIL import Image, ImageEnhance, ImageFilter

sys.path.insert(0, str(pathlib.Path("scripts").resolve()))
from weixue_builder import text_to_pt, to_plain

WS = pathlib.Path("workspaces/2B_TR")
OPT_SPEC_PATH = pathlib.Path("books/2B_TR/precise_option_bboxes.json")
FULL_ITEMS_PATH = WS / "full_book_items.json"
FULL_MCP_PATH = WS / "full_book_mcp_import.json"

# 81 visually-verified items where vec_*.png ALREADY displays the exact table/stem-and-leaf
DEDUP_PIPE_VEC_IDS = {
    # Original 16 (visually verified on tbl_plus_vec_sheet.png)
    "qb_qb_33_09", "qb_qb_33_10", "qb_qb_33_11", "qb_qb_33_12",
    "lesson_ws_lesson_ws_23_04", "lesson_ws_lesson_ws_23_05", "lesson_ws_lesson_ws_23_06",
    "lesson_ws_lesson_ws_45_03",
    "further_practice_further_practice_21_02", "further_practice_further_practice_22_03",
    "further_practice_further_practice_40_01",
    "dse_ws_dse_ws_06_01",
    "bridging_ex_bridging_ex_10_08", "bridging_ex_bridging_ex_10_13",
    "bridging_ex_bridging_ex_10_19", "bridging_ex_bridging_ex_10_21",
    # Extra 65 (visually verified on extra_pipe_vec_p1.png & p2.png; qb_qb_31_09 intentionally EXCLUDED!)
    "wb_wb_06_10", "wb_wb_06_21",
    "qb_qb_31_05", "qb_qb_31_06", "qb_qb_31_10",
    "qb_qb_32_07", "qb_qb_32_08", "qb_qb_32_09", "qb_qb_32_10",
    "qb_qb_32_25", "qb_qb_32_26", "qb_qb_32_27", "qb_qb_32_34",
    "qb_qb_33_01", "qb_qb_33_02", "qb_qb_33_03", "qb_qb_33_04", "qb_qb_33_07", "qb_qb_33_08",
    "qb_qb_34_01", "qb_qb_34_02", "qb_qb_34_03", "qb_qb_34_04", "qb_qb_34_05", "qb_qb_34_06",
    "qb_qb_35_02", "qb_qb_35_11", "qb_qb_35_12", "qb_qb_35_13", "qb_qb_35_33", "qb_qb_35_34",
    "lesson_ws_lesson_ws_07_04", "lesson_ws_lesson_ws_07_08",
    "lesson_ws_lesson_ws_21_01", "lesson_ws_lesson_ws_21_05",
    "lesson_ws_lesson_ws_22_01", "lesson_ws_lesson_ws_22_02",
    "lesson_ws_lesson_ws_23_01", "lesson_ws_lesson_ws_23_02", "lesson_ws_lesson_ws_23_03",
    "lesson_ws_lesson_ws_45_01", "lesson_ws_lesson_ws_45_02",
    "lesson_ws_lesson_ws_46_01", "lesson_ws_lesson_ws_46_02", "lesson_ws_lesson_ws_46_03",
    "further_practice_further_practice_07_07", "further_practice_further_practice_07_08",
    "further_practice_further_practice_07_09", "further_practice_further_practice_07_10",
    "further_practice_further_practice_21_03", "further_practice_further_practice_22_01",
    "further_practice_further_practice_22_02", "further_practice_further_practice_41_09",
    "prep_ws_prep_ws_07_02", "prep_ws_prep_ws_22_01",
    "prep_ws_prep_ws_23_01", "prep_ws_prep_ws_23_02", "prep_ws_prep_ws_23_03", "prep_ws_prep_ws_23_04",
    "test_paper_test_paper_12_01", "test_paper_test_paper_33_01", "test_paper_test_paper_34_01",
    "exam_exam_02_07",
    "bridging_ex_bridging_ex_05_35", "bridging_ex_bridging_ex_08_33",
}

DUP_CHART_TITLES = {
    "qb_qb_33_09": {"Weights of 20 packs of biscuits"},
    "qb_qb_33_10": {"Studying time of 40 students last week"},
    "qb_qb_33_11": {"Lengths of some books"},
    "qb_qb_33_12": {"Weights of some dolls"},
}

PUA_MAP = {
    "\uf0d7": "×",
    "\uf066": "φ",
    "\uf0b7": "•",
    "\uf0fc": "✓",
    "\uf0ba": "≡",
    "\uf0fb": "✗",
    "\uf029": ")",
    "\uf051": "∵",
    "\uf02e": ".",
    "\uf05d": "]",
    "\uf08c": "①",
    "\uf08d": "②",
    "\uf08e": "③",
    "\uf08f": "④",
    "\uf090": "⑤",
    "\uf091": "⑥",
    "\uf092": "⑦",
}

# English multi-word phrases inside \frac{...} that collapse spaces in KaTeX unless wrapped in \text{...}
PROSE_FRAC_FIXES = [
    ("The volume of P", r"\text{The volume of }P"),
    ("The volume of Q", r"\text{The volume of }Q"),
    ("The total surface area of P", r"\text{The total surface area of }P"),
    ("The total surface area of Q", r"\text{The total surface area of }Q"),
    ("The height of the smaller circular cylinder", r"\text{The height of the smaller circular cylinder}"),
    ("The height of the larger circular cylinder", r"\text{The height of the larger circular cylinder}"),
    ("Perimeter of P", r"\text{Perimeter of }P"),
    ("Perimeter of Q", r"\text{Perimeter of }Q"),
    ("Length of the side", r"\text{Length of the side}"),
    ("50 cm", r"50\text{ cm}"),
    ("Volume of cylinder A", r"\text{Volume of cylinder }A"),
    ("Volume of cylinder B", r"\text{Volume of cylinder }B"),
    ("Total surface area of cylinder A", r"\text{Total surface area of cylinder }A"),
    ("Total surface area of cylinder B", r"\text{Total surface area of cylinder }B"),
    ("Annual profits of company A", r"\text{Annual profits of company }A"),
    ("Annual profits of company B", r"\text{Annual profits of company }B"),
]

STATS = {
    "opt_figs_injected": 0,
    "qb_06_16_fixed": 0,
    "dse_06_01_sol_fixed": 0,
    "pua_replaced": 0,
    "pipe_math_fixed": 0,
    "currency_prose_math_fixed": 0,
    "em_math_fixed": 0,
    "broken_dollar_blocks_fixed": 0,
    "prose_frac_fixed": 0,
    "pipe_vec_dedup_items": 0,
    "pipe_vec_dedup_blocks": 0,
    "stem_leaf_unflattened": 0,
    "refer_to_stripped": 0,
    "space_before_currency_fixed": 0,
}


def make_key(seed: str) -> str:
    return hashlib.md5(seed.encode("utf-8")).hexdigest()[:10]


def make_img_block(src: str, fname: str, width_px: int, seed: str) -> dict:
    k = make_key(seed)
    w_str = f"{width_px}px"
    return {
        "_key": f"{k}-blk",
        "_type": "block",
        "style": "normal",
        "children": [
            {
                "_type": "image",
                "_key": k,
                "src": src,
                "asset": None,
                "status": "success",
                "caption": fname,
                "styles": {
                    "display": "block",
                    "alignment": "center",
                    "verticalAlign": "baseline",
                    "width": w_str,
                    "height": "auto",
                },
                "display": "block",
                "alignment": "center",
                "width": w_str,
                "height": "auto",
                "_local_file": fname,
            }
        ],
        "markDefs": [],
    }


def enhance_option_png(fp: pathlib.Path) -> tuple[int, int]:
    """Return logical display width (based on 3x source pixels before upscaling) and enhance crispness."""
    im = Image.open(fp)
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        rgba = im.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, rgba).convert("RGB")
    else:
        im = im.convert("RGB")
    w0, h0 = im.size
    # Compute logical display width from original 3x pixels:
    # 3x PDF pixels -> divide by 2.2..2.5 for clean reading size, clamped to [110, 260] and height <= 190
    disp_w = int(round(w0 / 2.2))
    disp_w = max(110, min(260, disp_w))
    if w0 > 0 and (disp_w * h0 / w0) > 190:
        disp_w = max(100, int(round(190 * w0 / h0)))

    # Upscale small option figures cleanly for HiDPI crispness (target min long edge 360, max 2.5x)
    long_edge = max(w0, h0)
    if long_edge < 360:
        scale = min(2.5, 360.0 / long_edge)
        nw, nh = int(round(w0 * scale)), int(round(h0 * scale))
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
        im = ImageEnhance.Contrast(im).enhance(1.08)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.0, percent=85, threshold=4))
        im.save(fp, optimize=True)
    return disp_w, h0


def clean_pua(s: str) -> str:
    if not s:
        return s
    orig = s
    if "\uf031\uf04d" in s:
        s = re.sub(r"\s*\uf031\uf04d\s*", " ", s).rstrip()
    if "\uf034\uf035" in s:
        s = s.replace("\uf034\uf035", "45")
    for k, v in PUA_MAP.items():
        if k in s:
            s = s.replace(k, v)
    if s != orig:
        STATS["pua_replaced"] += 1
    return s


def block_plain_text(b: dict) -> str:
    parts = []
    for ch in b.get("children") or []:
        t = ch.get("_type")
        if t == "image":
            continue
        if t == "latexFormula":
            parts.append(ch.get("latex", ""))
        else:
            parts.append(ch.get("text", ""))
    return "".join(parts)


def blocks_to_plain(blocks: list) -> str:
    out = []
    for b in blocks or []:
        s = block_plain_text(b).strip()
        if s:
            out.append(s)
    return "\n".join(out)


def _fix_latex_str(tex: str) -> str:
    tex = clean_pua(tex)
    # Fix Unicode figure-dash inside math
    tex = tex.replace("\u2012", "-")
    # Fix \circ concatenated with letters: \circn, \circtan, \circsin, \circcos, \circC -> \circ <letter>
    tex = re.sub(r"\\circ(?=[A-Za-z])", r"\\circ ", tex)
    # Fix fill-in-the-blank runs of underscores inside math: `_______` -> `\underline{\qquad}`
    tex = re.sub(r"_{3,}", r"\\underline{\\qquad}", tex)
    # Escape bare % inside latex
    tex = re.sub(r"(?<!\\)%", r"\\%", tex)
    # Upgrade multi-line \\ to aligned if not already in environment
    if "\\\\" in tex and "\\begin{" not in tex:
        tex = f"\\begin{{aligned}} {tex} \\end{{aligned}}"
    # Wrap multi-word English prose inside \frac{...}
    for old, new in PROSE_FRAC_FIXES:
        if old in tex and new not in tex:
            tex = tex.replace(old, new)
            STATS["prose_frac_fixed"] += 1
    return tex


def _reparse_text_with_math(raw_text: str, bkey: str, start_ci: int) -> tuple[list[dict], int]:
    """Parse a text string that may contain genuine currency ($50, ($)) AND broken math ($9.3\\times 10^7$)."""
    out = []
    ci = start_ci
    # Tokenize by finding candidate $...$ spans that look like math (contain \, ^, _, (, ), =, +, -, \frac, \times, etc.)
    pos = 0
    n = len(raw_text)
    while pos < n:
        idx = raw_text.find("$", pos)
        if idx == -1:
            rem = raw_text[pos:]
            if rem:
                out.append({"_type": "span", "_key": f"{bkey}-{ci}", "text": rem, "marks": []})
                ci += 1
            break
        # Check if this $ starts a valid math formula ending at a later $
        nxt = raw_text.find("$", idx + 1)
        is_math = False
        if nxt != -1:
            inner = raw_text[idx + 1 : nxt]
            # Not a pipe table header like ") | Class mark (", not currency prose like "2x and" or "75 to "
            has_math_op = any(tok in inner for tok in ("\\", "^{", "_{", "^", "_"))
            has_math_expr = (
                bool(re.search(r"^[0-9A-Za-z\(\)\[\]\+\-\*/=.,\s°<>≤≥≠±]+$", inner))
                and any(tok in inner for tok in ("(", ")", "=", "+", "-"))
                and not re.search(r"\b(and|to|or|in|of|the|for|is|are|from|than|less|more|at|with|by)\b", inner, re.I)
            )
            is_simple_math = bool(re.match(
                r"^(?:\d+(?:\.\d+)?[a-z]?|[A-Z]{1,3}|\d+(?:\.\d+)?[a-z]?\s*(?:m|cm|mm|km|kg|g|sq\.\s*units))$",
                inner.strip(),
            ))
            if inner.strip() and "|" not in inner and (has_math_op or has_math_expr or is_simple_math):
                # Extra guard: skip currency like "$2200 (< $"
                if not re.match(r"^\d[\d ,.]*\s*(?:\(<|to\b|and\b|or\b|in\b)", inner.strip(), re.I):
                    is_math = True
        if is_math:
            before = raw_text[pos:idx]
            if before:
                out.append({"_type": "span", "_key": f"{bkey}-{ci}", "text": before, "marks": []})
                ci += 1
            raw_inner = raw_text[idx + 1 : nxt].strip()
            # Split trailing prose unit cleanly: e.g. `25 sq. units`, `791 m`, `0.4p kg`
            m_unit = re.match(r"^(\d+(?:\.\d+)?[a-z]?)\s+(m|cm|mm|km|kg|g|sq\.\s*units)$", raw_inner)
            if m_unit:
                inner = _fix_latex_str(m_unit.group(1))
                out.append({
                    "_type": "latexFormula",
                    "_key": f"{bkey}-{ci}",
                    "latex": inner,
                    "displayMode": "inline",
                    "subject": "math",
                    "title": "",
                    "source": "markdown",
                    "styles": {},
                })
                ci += 1
                out.append({"_type": "span", "_key": f"{bkey}-{ci}", "text": " " + m_unit.group(2), "marks": []})
                ci += 1
            else:
                inner = _fix_latex_str(raw_inner)
                out.append({
                    "_type": "latexFormula",
                    "_key": f"{bkey}-{ci}",
                    "latex": inner,
                    "displayMode": "inline",
                    "subject": "math",
                    "title": "",
                    "source": "markdown",
                    "styles": {},
                })
                ci += 1
            pos = nxt + 1
        else:
            # Literal currency $ — consume up to idx+1
            chunk = raw_text[pos : idx + 1]
            if out and out[-1].get("_type") == "span" and not out[-1].get("marks"):
                out[-1]["text"] += chunk
            else:
                out.append({"_type": "span", "_key": f"{bkey}-{ci}", "text": chunk, "marks": []})
                ci += 1
            pos = idx + 1
    # Merge adjacent plain spans
    merged = []
    for node in out:
        if merged and node.get("_type") == "span" and not node.get("marks") and merged[-1].get("_type") == "span" and not merged[-1].get("marks"):
            merged[-1]["text"] += node["text"]
        else:
            merged.append(node)
    return merged, ci


def repair_blocks(blocks: list, qid: str) -> list:
    if not isinstance(blocks, list):
        return blocks
    new_blocks = []
    for bi, blk in enumerate(blocks):
        if not isinstance(blk, dict):
            new_blocks.append(blk)
            continue
        children = blk.get("children") or []
        bkey = blk.get("_key") or make_key(f"{qid}_b{bi}")

        # 1. Strip leaked `Refer to HKDSE/HKCEE...` blocks
        plain_b = block_plain_text(blk).strip()
        if re.match(r"^Refer to HK(?:DSE|CEE)\b", plain_b, re.I) and not any(c.get("_type") == "image" for c in children):
            STATS["refer_to_stripped"] += 1
            continue

        # 2. First pass over children: clean PUA, unwrap PIPE_MATH / `2x and` currency-pair latex, unwrap EM$
        # Also detect cross-node broken `$LHS` + latexFormula(`=` or `=\$RHS` or `c ×`) + `RHS$` from old currency regex!
        has_cross_broken = any(
            (c.get("_type") == "span" and re.search(r"(?:^|[^\\])\$[^$]*(?:\\|\^|_|\()|[^$]*(?:\\|\^|_|\)|\}|C)\$", c.get("text", "")))
            for c in children
        ) and any(
            c.get("_type") == "latexFormula" and (c.get("latex", "").strip() in ("=", "c ×") or r"\$" in c.get("latex", ""))
            for c in children
        )
        if has_cross_broken:
            # Reconstruct the full equation cleanly!
            rebuilt_parts = []
            for c in children:
                if c.get("_type") == "latexFormula":
                    lx = c.get("latex", "").replace(r"\$", "").replace("×", r"\times ")
                    rebuilt_parts.append(lx)
                elif c.get("_type") == "span":
                    rebuilt_parts.append(clean_pua(c.get("text", "")))
            raw_eq = "".join(rebuilt_parts).strip()
            # e.g. `$4[3x-...] = \frac{...}{2}$` or `= c \times \frac{5}{3}$`
            m_lead_eq = re.match(r"^=\s*(.+?)\$$", raw_eq)
            if raw_eq.startswith("$") and raw_eq.endswith("$"):
                tex = _fix_latex_str(raw_eq[1:-1].strip())
                blk2 = dict(blk)
                blk2["children"] = [{
                    "_type": "latexFormula", "_key": f"{bkey}-0", "latex": tex,
                    "displayMode": "inline", "subject": "math", "title": "", "source": "markdown", "styles": {},
                }]
                STATS["broken_dollar_blocks_fixed"] += 1
                new_blocks.append(blk2)
                continue
            elif raw_eq.startswith("$") and "$" not in raw_eq[1:]:
                tex = _fix_latex_str(raw_eq[1:].strip())
                blk2 = dict(blk)
                blk2["children"] = [{
                    "_type": "latexFormula", "_key": f"{bkey}-0", "latex": tex,
                    "displayMode": "inline", "subject": "math", "title": "", "source": "markdown", "styles": {},
                }]
                STATS["broken_dollar_blocks_fixed"] += 1
                new_blocks.append(blk2)
                continue
            elif m_lead_eq:
                tex = _fix_latex_str(m_lead_eq.group(1).strip())
                blk2 = dict(blk)
                blk2["children"] = [
                    {"_type": "span", "_key": f"{bkey}-0", "text": "= ", "marks": []},
                    {
                        "_type": "latexFormula", "_key": f"{bkey}-1", "latex": tex,
                        "displayMode": "inline", "subject": "math", "title": "", "source": "markdown", "styles": {},
                    },
                ]
                STATS["broken_dollar_blocks_fixed"] += 1
                new_blocks.append(blk2)
                continue

        # Special single-span broken leading-equal LaTeX: `= \frac{5c}{3}$× ...` or `= \frac{5c}{3}\times \frac{9}{10}$`
        if len(children) == 1 and children[0].get("_type") == "span":
            st = clean_pua(children[0].get("text", ""))
            m_frac_tail = re.match(r"^=\s*(\\[A-Za-z][^$]+)\$\s*(.*)$", st)
            if m_frac_tail:
                tex = _fix_latex_str(m_frac_tail.group(1).strip())
                tail = m_frac_tail.group(2)
                ch_new = [
                    {"_type": "span", "_key": f"{bkey}-0", "text": "= ", "marks": []},
                    {
                        "_type": "latexFormula", "_key": f"{bkey}-1", "latex": tex,
                        "displayMode": "inline", "subject": "math", "title": "", "source": "markdown", "styles": {},
                    },
                ]
                if tail:
                    ch_new.append({"_type": "span", "_key": f"{bkey}-2", "text": " " + tail.lstrip(), "marks": []})
                blk2 = dict(blk)
                blk2["children"] = ch_new
                STATS["broken_dollar_blocks_fixed"] += 1
                new_blocks.append(blk2)
                continue

        step1 = []
        for ch in children:
            ct = ch.get("_type")
            if ct == "image":
                step1.append(ch)
            elif ct == "latexFormula":
                tex = ch.get("latex", "")
                if "|" in tex and not re.search(r"\\left\||\\right\||\\begin\{array\}|\\begin\{tabular\}", tex):
                    STATS["pipe_math_fixed"] += 1
                    step1.append({"_type": "span", "_key": ch.get("_key", ""), "text": f"${clean_pua(tex)}$", "marks": []})
                elif tex.strip() == "2x and":
                    STATS["currency_prose_math_fixed"] += 1
                    step1.append({"_type": "span", "_key": ch.get("_key", ""), "text": " $2x and $", "marks": []})
                else:
                    ch2 = dict(ch)
                    ch2["latex"] = _fix_latex_str(tex)
                    step1.append(ch2)
            elif ct == "span":
                txt = clean_pua(ch.get("text", ""))
                # Fix missing space before currency variable `$x`, `$y`, `$(y + 90)`
                txt = re.sub(r"([A-Za-z])\$([a-zA-Z(])", r"\1 $\2", txt)
                # Strip literal markdown `*...*` asterisks around headings containing `$` or `Construct `
                if "*" in txt and ("$" in txt or "Construct" in txt or "Perpendicular bisector" in txt or "Intersection point" in txt or "starting from" in txt):
                    txt = re.sub(r"\*([^*]+)\*", r"\1", txt)
                    txt = txt.replace("*Construct ", "Construct ").replace("*:", ":")
                marks = list(ch.get("marks") or [])
                if "em" in marks and "$" in txt:
                    STATS["em_math_fixed"] += 1
                    step1.append({"_type": "span", "_key": ch.get("_key", ""), "text": txt, "marks": [m for m in marks if m != "em"]})
                else:
                    ch2 = dict(ch)
                    ch2["text"] = txt
                    step1.append(ch2)
            else:
                step1.append(ch)

        # 3. Merge consecutive plain unmarked spans (fixing missing space before standalone currency `$`)
        #    and re-parse any broken `$math$` sequences!
        final_children = []
        ci = 0
        buf = ""
        had_broken_dollar_pattern = False

        def flush_buf():
            nonlocal buf, ci, had_broken_dollar_pattern
            if not buf:
                return
            # Check if buf contains math-like $...$
            if "$" in buf:
                parsed, ci = _reparse_text_with_math(buf, bkey, ci)
                if any(n.get("_type") == "latexFormula" for n in parsed):
                    had_broken_dollar_pattern = True
                final_children.extend(parsed)
            else:
                final_children.append({"_type": "span", "_key": f"{bkey}-{ci}", "text": buf, "marks": []})
                ci += 1
            buf = ""

        for idx_s, node in enumerate(step1):
            if node.get("_type") == "span" and not node.get("marks"):
                t = node.get("text", "")
                # Restore missing space before currency `$` when split as ('...are', '$', '2150...')
                if t == "$" and buf and re.search(r"[A-Za-z0-9.,:;)=<>]$", buf) and not buf.endswith(" "):
                    # Peek next span: if next starts with digit or `(` and has NO closing math `$`, it's currency!
                    nxt_t = step1[idx_s + 1].get("text", "") if idx_s + 1 < len(step1) and step1[idx_s + 1].get("_type") == "span" else ""
                    if re.match(r"^(?:\d|\(\d)", nxt_t) and not any(tok in nxt_t for tok in ("\\", "^{", "_{")):
                        # Only add space if not inside `($)` or `=$` (actually `= $3200` wants space too!)
                        if not buf.endswith("("):
                            buf += " "
                            STATS["space_before_currency_fixed"] += 1
                buf += t
            else:
                flush_buf()
                node2 = dict(node)
                if node2.get("_type") != "image":
                    node2["_key"] = f"{bkey}-{ci}"
                    ci += 1
                final_children.append(node2)
        flush_buf()

        if had_broken_dollar_pattern:
            STATS["broken_dollar_blocks_fixed"] += 1

        if not final_children:
            final_children = [{"_type": "span", "_key": f"{bkey}-0", "text": "", "marks": []}]

        blk2 = dict(blk)
        blk2["children"] = final_children
        new_blocks.append(blk2)
    return new_blocks


def dedup_pipe_blocks(blocks: list, extra_titles: set[str] | None = None) -> tuple[list, int]:
    """Remove redundant pipe-table text blocks when vec_*.png already renders the table."""
    out = []
    removed = 0
    for b in blocks or []:
        if any(c.get("_type") == "image" for c in (b.get("children") or [])):
            out.append(b)
            continue
        t = block_plain_text(b).strip()
        if "|" in t:
            removed += 1
            continue
        if extra_titles and t in extra_titles:
            removed += 1
            continue
        out.append(b)
    return out, removed


def unflatten_stem_leaf(blocks: list, old_line: str, new_lines: list[str], seed: str) -> tuple[list, bool]:
    out = []
    changed = False
    for bi, b in enumerate(blocks or []):
        t = block_plain_text(b).strip()
        if t == old_line:
            changed = True
            for li, nl in enumerate(new_lines):
                out.extend(text_to_pt(nl, f"{seed}_sl{li}"))
        else:
            out.append(b)
    return out, changed


def sync_all_outputs(raw_full: dict):
    """Write full_book_items.json, full_book_mcp_import.json, and all 9 module items.json."""
    items = raw_full["items"]
    FULL_ITEMS_PATH.write_text(json.dumps(raw_full, ensure_ascii=False, indent=2), "utf-8")

    # Rebuild full_book_mcp_import.json cleanly from full_book_items.json
    if FULL_MCP_PATH.exists():
        mcp_raw = json.loads(FULL_MCP_PATH.read_text("utf-8"))
        # Preserve top-level metadata while updating items/questions list
        mcp_items = []
        for it in items:
            mcp_items.append({
                "id": it["id"],
                "type": it["type"],
                "content": it["content"],
                "exercise": {
                    **it["exercise"],
                    "item_list": [
                        {k: v for k, v in sq.items() if k != "relationTags"}
                        for sq in it["exercise"]["item_list"]
                    ],
                },
            })
        if isinstance(mcp_raw, dict) and "items" in mcp_raw:
            mcp_raw["items"] = mcp_items
            FULL_MCP_PATH.write_text(json.dumps(mcp_raw, ensure_ascii=False, indent=2), "utf-8")
        elif isinstance(mcp_raw, dict) and "questions" in mcp_raw:
            mcp_raw["questions"] = mcp_items
            FULL_MCP_PATH.write_text(json.dumps(mcp_raw, ensure_ascii=False, indent=2), "utf-8")
        elif isinstance(mcp_raw, list):
            FULL_MCP_PATH.write_text(json.dumps(mcp_items, ensure_ascii=False, indent=2), "utf-8")

    # Sync all 9 per-module items.json
    by_id = {it["id"]: it for it in items}
    for mod_dir in sorted(WS.iterdir()):
        if not mod_dir.is_dir():
            continue
        mod_items_p = mod_dir / "items.json"
        if not mod_items_p.exists():
            continue
        mod_raw = json.loads(mod_items_p.read_text("utf-8"))
        mod_list = mod_raw["items"] if isinstance(mod_raw, dict) else mod_raw
        updated = 0
        for idx, mit in enumerate(mod_list):
            if mit["id"] in by_id:
                mod_list[idx] = by_id[mit["id"]]
                updated += 1
            else:
                # Per-module items may use short id without `<mod>_` prefix
                pref = f"{mod_dir.name}_{mit['id']}"
                if pref in by_id:
                    copied = json.loads(json.dumps(by_id[pref]))
                    copied["id"] = mit["id"]
                    mod_list[idx] = copied
                    updated += 1
        if isinstance(mod_raw, dict):
            mod_raw["items"] = mod_list
            mod_items_p.write_text(json.dumps(mod_raw, ensure_ascii=False, indent=2), "utf-8")
        else:
            mod_items_p.write_text(json.dumps(mod_list, ensure_ascii=False, indent=2), "utf-8")
        print(f"  Synced {mod_items_p} ({updated}/{len(mod_list)} items)")


def main():
    raw_full = json.loads(FULL_ITEMS_PATH.read_text("utf-8"))
    items = raw_full["items"]
    by_id = {it["id"]: it for it in items}
    opt_spec = json.loads(OPT_SPEC_PATH.read_text("utf-8"))

    # 1. Inject 36 visually-verified MCQ option figures (+ remove qb_06_09 lumped stem img, fix qb_35_45 page)
    for qid, cfg in opt_spec.items():
        it = by_id[qid]
        mod = cfg["mod"]
        if cfg.get("fix_meta_page"):
            it["_meta"]["page"] = cfg["fix_meta_page"]
        sq = it["exercise"]["item_list"][0]
        if cfg.get("remove_stem_img"):
            rm_fn = cfg["remove_stem_img"]
            sq["text"] = [
                b for b in sq.get("text", [])
                if not any(c.get("_type") == "image" and rm_fn in (c.get("src") or "") for c in (b.get("children") or []))
            ]
            # Also delete the lumped figure from disk so unused_figs stays 0
            rm_path = WS / mod / "figures" / rm_fn
            if rm_path.exists():
                rm_path.unlink()
                print(f"  Deleted lumped stem figure: {rm_path}")

        opts = sq.get("options", [])
        letters = ["A", "B", "C", "D"]
        for i, letter in enumerate(letters):
            fname = f"opt_{qid}_{letter}.png"
            fpath = WS / mod / "figures" / fname
            assert fpath.exists(), f"Missing option figure: {fpath}"
            disp_w, _ = enhance_option_png(fpath)
            src_url = f"/workspaces/2B_TR/{mod}/figures/{fname}"
            img_blk = make_img_block(src_url, fname, disp_w, f"{qid}_opt_{letter}")
            opts[i]["text"] = [img_blk]
            opts[i]["text_json"] = [img_blk]
            opts[i]["text_is_rich"] = True
            opts[i]["search_text"] = ""
            STATS["opt_figs_injected"] += 1

    # 2. Fix qb_qb_06_16 multi-line proof MCQ (verified verbatim on qb_p0189.png)
    it16 = by_id["qb_qb_06_16"]
    sq16 = it16["exercise"]["item_list"][0]
    existing_imgs = [
        b for b in sq16.get("text", [])
        if any(c.get("_type") == "image" for c in (b.get("children") or []))
    ]
    stem16_txt = "In the figure, ADB and AEC are straight lines. AD = DB = 5 and AE = EC = 4. Which of the following proofs is correct?"
    sq16["text"] = text_to_pt(stem16_txt, "qb_qb_06_16_stem") + existing_imgs
    sq16["plain_text"] = stem16_txt
    sq16["search_text"] = stem16_txt
    proof_opts = [
        "AD = DB (given)\nAE = EC (given)\nDE = BC (given)\n∴ △ABC ≅ △ADE (SSS)",
        r"$\frac{AB}{AD} = \frac{10}{5} = 2$ (given)" + "\n" + r"$\frac{AC}{AE} = \frac{8}{4} = 2$ (given)" + "\n" + r"$\frac{BC}{DE} = 2$ (corr. sides, ∼ △s)" + "\n∴ △ABC ∼ △ADE (3 sides proportional)",
        "AD = DB (given)\n∠BAC = ∠DAE (common ∠)\nAE = EC (given)\n∴ △ABC ≅ △ADE (SAS)",
        r"$\frac{AB}{AD} = \frac{10}{5} = 2$ (given)" + "\n" + r"$\frac{AC}{AE} = \frac{8}{4} = 2$ (given)" + "\n∠BAC = ∠DAE (common ∠)\n∴ △ABC ∼ △ADE (ratio of 2 sides, inc. ∠)",
    ]
    for i, ptxt in enumerate(proof_opts):
        pt = text_to_pt(ptxt, f"qb_qb_06_16_opt{i+1}")
        sq16["options"][i]["text"] = pt
        sq16["options"][i]["text_json"] = pt
        sq16["options"][i]["text_is_rich"] = True
        sq16["options"][i]["search_text"] = to_plain(ptxt)
    STATS["qb_06_16_fixed"] = 1

    # 3. Fix dse_ws_dse_ws_06_01 `(The solution is skipped.)`
    it_dse = by_id["dse_ws_dse_ws_06_01"]
    sq_dse = it_dse["exercise"]["item_list"][0]
    dse_sol = (
        "From the stem-and-leaf diagram, the frequencies for the intervals "
        "120–129, 130–139, 140–149, 150–159, 160–169, 170–179 and 180–189 (in cm) "
        "are 1, 2, 3, 4, 8, 3 and 1 respectively.\n"
        "The frequency increases gradually to a single peak at 160–169 cm and then drops sharply on the right (negatively skewed).\n"
        "∴ The answer is C."
    )
    sq_dse["analysis"] = text_to_pt(dse_sol, "dse_ws_dse_ws_06_01_sol")
    STATS["dse_06_01_sol_fixed"] = 1

    # 4. Global block repairs across ALL 5,052 items: PUA, broken $ math, EM$, PIPE_MATH, PROSE_MATH, Refer to leaks, dedup pipe+vec, stem-leaf unflatten
    for it in items:
        qid = it["id"]
        if it.get("content"):
            it["content"] = repair_blocks(it["content"], qid + "_stem")
            if qid in DEDUP_PIPE_VEC_IDS:
                it["content"], rm = dedup_pipe_blocks(it["content"], DUP_CHART_TITLES.get(qid))
                if rm:
                    STATS["pipe_vec_dedup_blocks"] += rm

        item_deduped = False
        for si, sq in enumerate(it["exercise"]["item_list"]):
            if sq.get("text"):
                sq["text"] = repair_blocks(sq["text"], f"{qid}_sq{si}_t")
                if qid in DEDUP_PIPE_VEC_IDS:
                    sq["text"], rm = dedup_pipe_blocks(sq["text"], DUP_CHART_TITLES.get(qid))
                    if rm:
                        STATS["pipe_vec_dedup_blocks"] += rm
                        item_deduped = True
                if qid == "wb_wb_06_03":
                    sq["text"], chg = unflatten_stem_leaf(
                        sq["text"],
                        "4 5 6 7 | 6 8 8 9 0 3 4 5 5 6 2 5 9 2",
                        ["4 | 6 8 8 9", "5 | 0 3 4 5 5 6", "6 | 2 5 9", "7 | 2"],
                        "wb_06_03",
                    )
                    if chg:
                        STATS["stem_leaf_unflattened"] += 1
                elif qid == "wb_wb_06_12":
                    sq["text"], chg = unflatten_stem_leaf(
                        sq["text"],
                        "7 8 9 10 11 | 4 8 1 2 5 7 0 5 6 6 8 9 2 7 6",
                        ["7 | 4 8", "8 | 1 2 5 7", "9 | 0 5 6 6 8 9", "10 | 2 7", "11 | 6"],
                        "wb_06_12",
                    )
                    if chg:
                        STATS["stem_leaf_unflattened"] += 1
                # Refresh plain_text & search_text
                pt_txt = blocks_to_plain(sq["text"])
                sq["plain_text"] = pt_txt
                sq["search_text"] = pt_txt

            if isinstance(sq.get("answer"), list):
                sq["answer"] = repair_blocks(sq["answer"], f"{qid}_sq{si}_ans")
            if isinstance(sq.get("analysis"), list):
                sq["analysis"] = repair_blocks(sq["analysis"], f"{qid}_sq{si}_ana")
            for oi, o in enumerate(sq.get("options") or []):
                if o.get("text"):
                    o["text"] = repair_blocks(o["text"], f"{qid}_sq{si}_o{oi}")
                    o["text_json"] = o["text"]
                    if not any(c.get("_type") == "image" for b in o["text"] for c in (b.get("children") or [])):
                        o["search_text"] = blocks_to_plain(o["text"])

        if qid in DEDUP_PIPE_VEC_IDS and (item_deduped or it.get("content") is not None):
            STATS["pipe_vec_dedup_items"] += 1

    print("=== FULL AUDIT FIX STATS ===")
    for k, v in STATS.items():
        print(f"  {k}: {v}")

    print("\nSyncing all JSON outputs...")
    sync_all_outputs(raw_full)
    print("DONE!")


if __name__ == "__main__":
    main()
