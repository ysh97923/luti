import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from weixue_0115_rules import (  # noqa: E402
    MAX_STRUCTURED_STEM_DEPTH,
    STANDARD_TYPE_ID_MAP,
    apply_all_0115_normalizers,
    build_source_provenance,
    classify_diagram_table_rows,
    compact_portable_text,
    normalize_business_titles,
    normalize_fill_blank_questions,
    normalize_option_labels,
    normalize_source_path,
    strip_score_annotations,
)
# Note: italic `*...*` excludes `$` so `*Perpendicular bisector of $AB$*` never swallows inline math!
TOKEN_RE = re.compile(r"(\$\$[\s\S]+?\$\$|\$(?:\\.|[^$\\])+\$|\\\$|\[\[QSEQ:(?:range|single)\]\]|\*[^*$\n]+\*)")
PART_RE = re.compile(r"(?:^|(?<=\s))\(([a-f])\)\s*(?=\S)")
LINE_PART_RE = re.compile(r"^\(([a-f])\)\s+(?=\S)", re.MULTILINE)
FIG_TAG_RE = re.compile(r"\[\[FIG:([^\]]+)\]\]")
IMG_RAW_TAG_RE = re.compile(r"\[\[IMG:([^\]]+)\]\]")
QSEQ_TAG_RE = re.compile(r"\[\[QSEQ:(range|single)\]\]")

NON_ANSWERABLE_ITEM_TYPES = frozenset({"question_stem", "material"})
STRUCTURED_SUB_TYPES = frozenset({"single_choice", "multiple_choice", "fill_blank", "short_answer"})


def is_countable_item(sq: dict) -> bool:
    """Return True if an item_list entry counts as an answerable sub-question."""
    if not isinstance(sq, dict):
        return False
    if sq.get("type_code") in NON_ANSWERABLE_ITEM_TYPES:
        return False
    qc = sq.get("question_count")
    if qc is not None and int(qc) <= 0:
        return False
    return True


def count_countable_items(item_list) -> int:
    """Count answerable sub-questions in item_list (excluding question_stem and material)."""
    return sum(1 for sq in (item_list or []) if is_countable_item(sq))


def _fig_meta(fig):
    """Normalize a figure spec (str or dict) into (fname, width)."""
    if not fig:
        return "", "auto"
    if isinstance(fig, dict):
        fname = fig.get("file") or fig.get("local_file") or fig.get("src") or ""
        img_w = fig.get("width") or "auto"
    else:
        fname = str(fig)
        img_w = "auto"
    return fname, img_w


def replace_img_placeholders(text: str, raw_to_local: dict) -> str:
    """Replace `[[IMG:raw_fn]]` placeholders in `text` with `[[FIG:local_file]]` (or strip if filtered out).

    When a line originally held only stripped `[[IMG:...]]` tag(s), drops that empty
    line completely instead of leaving an artificial blank paragraph.
    """
    if not text or "[[IMG:" not in text:
        return text
    out_lines = []
    for ln in text.split("\n"):
        if "[[IMG:" not in ln:
            out_lines.append(ln)
            continue
        def _sub(m):
            dst = raw_to_local.get(m.group(1))
            return f"[[FIG:{dst}]]" if dst else ""
        new_ln = IMG_RAW_TAG_RE.sub(_sub, ln)
        new_ln = re.sub(r"[ \t]{2,}", " ", new_ln).strip()
        if new_ln:
            out_lines.append(new_ln)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out_lines)).strip()

# Visually verified Symbol / Wingdings Private-Use-Area (U+F000..F8FF) glyphs across HK textbook DOCX packs
PUA_CHAR_MAP = {
    "\uf07e": "∼", "\uf0a2": "'", "\uf0ae": "→", "\uf0e8": "⇒", "\uf0b0": "°",
    "\uf0d0": "∠", "\uf044": "△", "\uf05c": "∴", "\uf027": "'", "\uf02d": "-",
    "\uf03d": "=", "\uf0b4": "×", "\uf0b8": "÷", "\uf0bb": "≈", "\uf040": "≅",
    "\uf05e": "⊥", "\uf02f": "/", "\uf0d7": "×", "\uf066": "φ", "\uf0b7": "•",
    "\uf0fc": "✓", "\uf0ba": "≡", "\uf0fb": "✗", "\uf029": ")", "\uf051": "∵",
    "\uf02e": ".", "\uf05d": "]",
    "\uf08c": "①", "\uf08d": "②", "\uf08e": "③", "\uf08f": "④",
    "\uf090": "⑤", "\uf091": "⑥", "\uf092": "⑦",
    # 3A_TR full-book visual verification (2026-12-25): tick/cards/digits/placeholders
    "\uf063": "✓", "\uf050": "✓", "\uf0fc": "✓",
    "\uf0b6": "★", "\uf0ab": "★", "\uf074": "★",
    "\uf0aa": "♠", "\uf0a9": "♥", "\uf0a8": "♦",
    "\uf083": "◀", "\uf047": "Γ", "\uf09d": "⊙", "\uf073": "σ",
    "\uf028": "(", "\uf030": "0", "\uf031": "1", "\uf032": "2", "\uf033": "3",
    "\uf034": "4", "\uf035": "5", "\uf036": "6", "\uf038": "8", "\uf039": "9",
    "\uf0bc": "…",
}


def clean_pua_chars(s: str) -> str:
    """Decode Symbol/Wingdings PUA characters cleanly and strip PUA `1M` marking-scheme tokens."""
    if not s:
        return s
    if "\uf031\uf04d" in s:
        s = re.sub(r"\s*\uf031\uf04d\s*", " ", s).rstrip()
    if "\uf034\uf035" in s:
        s = s.replace("\uf034\uf035", "45")
    for src, dst in PUA_CHAR_MAP.items():
        if src in s:
            s = s.replace(src, dst)
    return s


def escape_hkd_currency_safe(s: str) -> str:
    """
    Escape HKD currency (`($)`, `$1 000`, `$125.50`, `$2x`) outside balanced LaTeX math spans.
    Never breaks valid inline math starting with digits such as `$9.3\\times 10^{7}$`,
    `$5(2^{k})+\\frac{1}{2}(2^{k})$`, or `$133\\frac{1}{3}\\%$`.
    """
    if not s or "$" not in s:
        return s
    s = re.sub(r"\(\$\)", r"(\\$)", s)

    def _esc(m):
        rest = m.string[m.start() + 1:].split("\n", 1)[0]
        nxt = rest.find("$")
        if nxt != -1:
            inner = rest[:nxt]
            # If the matching `$` on the same line encloses real math syntax, keep it as math!
            if any(tok in inner for tok in ("\\", "^{", "_{", "(", ")", "+", "=", "^", "_")):
                if not re.match(r"^\d[\d ,.]*\s*(?:\(<|to\b|and\b|or\b|in\b)", inner.strip(), re.I):
                    return m.group(0)
        return r"\$" + m.group(1)

    return re.sub(r"(?<!\\)\$(\d+(?:[ ,]\d{3})*(?:\.\d+)?)(?![A-Za-z\\^{}_(0-9.])", _esc, s)


def strip_leaked_exam_headers(text: str) -> str:
    """Remove leaked workbook/worksheet page banners and `Refer to HKDSE/HKCEE ...` reference lines."""
    if not text:
        return text
    lines = []
    for ln in text.split("\n"):
        if re.match(r"^(?:Workbook|Lesson Worksheets|Further Practice|Preparation Worksheet)\s+[1-6][AB]\b", ln, re.I):
            continue
        if re.match(r"^\s*Refer to HK(?:DSE|CEE)\b", ln, re.I):
            continue
        lines.append(ln)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def make_key(seed: str) -> str:
    return hashlib.md5(seed.encode("utf-8")).hexdigest()[:10]


_LATEX_UNI = [
    ("×", r"\times "), ("÷", r"\div "), ("≤", r"\le "), ("≥", r"\ge "),
    ("≠", r"\neq "), ("π", r"\pi "), ("△", r"\triangle "), ("∠", r"\angle "),
    ("∞", r"\infty "), ("·", r"\cdot "), ("−", "-"), ("–", "-"),
    ("≈", r"\approx "), ("≅", r"\cong "), ("⊥", r"\perp "),
    ("∴", r"\therefore "), ("∵", r"\because "), ("→", r"\to "),
]


def _fix_latex_symbols(latex: str) -> str:
    if not latex:
        return latex
    latex = clean_pua_chars(latex)
    latex = latex.replace("\u2012", "-")
    latex = re.sub(r"([A-Za-z]{1,4})\s*⌢", r"\\overset{\\frown}{\1}", latex)
    latex = re.sub(r"√\s*(\([^)]*\)|\{[^}]*\}|[A-Za-z0-9]+)",
                   lambda m: "\\sqrt{" + m.group(1).strip("()") + "}", latex)
    for src, dst in _LATEX_UNI:
        latex = latex.replace(src, dst)
    latex = (latex.replace("σ", r"\sigma ").replace("★", r"\star ")
             .replace("♥", r"\heartsuit ").replace("♠", r"\spadesuit ")
             .replace("♦", r"\diamondsuit ").replace("Γ", r"\Gamma "))
    latex = latex.replace("°", r"^\circ")
    if "|" in latex and not re.search(r"\\left\||\\right\||\\begin\{array\}|\\begin\{tabular\}|\\lvert|\\rvert|\\mid", latex):
        latex = latex.replace("|", r"\mid ")
    # Prevent `\circ` from fusing into following letters (e.g. `\circtan`, `\circn`, `\circC`)
    latex = re.sub(r"\\circ(?=[A-Za-z])", r"\\circ ", latex)
    # Prevent fill-in-the-blank runs of underscores from triggering KaTeX subscript errors
    latex = re.sub(r"_{3,}", r"\\underline{\\qquad}", latex)
    latex = re.sub(r"(?<!\\)%", r"\\%", latex)
    while re.search(r"\^\{([^{}]+)\}\^\{([^{}]+)\}", latex):
        latex = re.sub(r"\^\{([^{}]+)\}\^\{([^{}]+)\}", r"^{\1\2}", latex)
    while re.search(r"_\{([^{}]+)\}_\{([^{}]+)\}", latex):
        latex = re.sub(r"_\{([^{}]+)\}_\{([^{}]+)\}", r"_{\1\2}", latex)
    latex = re.sub(r"(?<![A-Za-z0-9}\]\)])([_^]\{)", r"{}\1", latex)
    latex = re.sub(r"(?<![A-Za-z0-9}\]\)])([_^])(?=[A-Za-z0-9])", r"{}\1", latex)
    _depth = 0
    _min = 0
    _i = 0
    while _i < len(latex):
        _c = latex[_i]
        if _c == "\\":
            _i += 2
            continue
        if _c == "{":
            _depth += 1
        elif _c == "}":
            _depth -= 1
            _min = min(_min, _depth)
        _i += 1
    if _min < 0:
        latex = "{" * (-_min) + latex
        _depth -= _min
    if _depth > 0:
        latex += "}" * _depth
    if "\\\\" in latex and "\\begin{" not in latex:
        latex = f"\\begin{{aligned}} {latex} \\end{{aligned}}"
    return latex


def text_to_pt(text: str, seed_prefix: str, figure=None, fig_url_prefix: str = ""):
    blocks = []
    figs = []
    if figure:
        raw_figs = figure if isinstance(figure, (list, tuple)) else [figure]
        for fig in raw_figs:
            fname, img_w = _fig_meta(fig)
            if fname:
                figs.append((fname, img_w))
    fig_map = {}
    for fname, img_w in figs:
        fig_map.setdefault(fname, img_w)

    def _append_text_block(line_str: str, bkey: str):
        children = []
        pos, ci = 0, 0
        for m in TOKEN_RE.finditer(line_str):
            if m.start() > pos:
                children.append({"_type": "span", "_key": f"{bkey}-{ci}", "text": line_str[pos:m.start()]})
                ci += 1
            tok = m.group(0)
            if tok == r"\$":
                children.append({"_type": "span", "_key": f"{bkey}-{ci}", "text": "$"})
            elif tok.startswith("$$"):
                # 0.1.15 hard contract (LATEX_DISPLAY_MODE): all latexFormula nodes use displayMode="inline"
                children.append({"_type": "latexFormula", "_key": f"{bkey}-{ci}", "latex": _fix_latex_symbols(tok[2:-2].strip()), "displayMode": "inline", "subject": "math", "source": "ocr"})
            elif tok.startswith("$"):
                children.append({"_type": "latexFormula", "_key": f"{bkey}-{ci}", "latex": _fix_latex_symbols(tok[1:-1].strip()), "displayMode": "inline", "subject": "math", "source": "ocr"})
            elif tok.startswith("[[QSEQ:"):
                variant = tok[7:-2]
                children.append({"_type": "questionSequence", "_key": f"{bkey}-{ci}", "variant": variant})
            elif tok.startswith("*"):
                children.append({"_type": "span", "_key": f"{bkey}-{ci}", "text": tok[1:-1], "marks": ["em"]})
            ci += 1
            pos = m.end()
        if pos < len(line_str):
            children.append({"_type": "span", "_key": f"{bkey}-{ci}", "text": line_str[pos:]})
        if not children:
            children.append({"_type": "span", "_key": f"{bkey}-0", "text": ""})
        blocks.append({"_key": bkey, "_type": "block", "style": "normal", "children": children})

    img_occ = {}

    def _append_img_block(fname: str, img_w):
        cnt = img_occ.get(fname, 0)
        img_occ[fname] = cnt + 1
        seed = f"{seed_prefix}_img_{fname}" if cnt == 0 else f"{seed_prefix}_img_{fname}_{cnt}"
        ikey = make_key(seed)
        blocks.append({
            "_key": f"{ikey}-blk",
            "_type": "block",
            "style": "normal",
            "children": [{
                "_type": "image",
                "_key": ikey,
                "src": f"{fig_url_prefix}/{fname}" if fig_url_prefix else fname,
                "asset": None,
                "status": "success",
                "caption": fname,
                "styles": {"display": "block", "alignment": "center", "verticalAlign": "baseline", "width": img_w, "height": "auto"},
                "display": "block",
                "alignment": "center",
                "width": img_w,
                "height": "auto",
                "_local_file": fname,
            }],
        })

    placed = set()
    if text:
        # bare-text arc refs (outside math): AB<arc> -> $\overset{\frown}{AB}$
        if "⌢" in text:
            text = re.sub(r"(?<![A-Za-z\\$])([A-Z]{1,4})⌢", lambda m: rf"$\overset{{\frown}}{{{m.group(1)}}}$", text)
        # Per-line tokenization (proven pairing behavior; whole-text pairing
        # cascades when source lines have odd $ counts across paragraphs).
        text = clean_pua_chars(text)
        for li, line in enumerate(text.split("\n")):
            if "[[FIG:" in line and FIG_TAG_RE.search(line):
                segs = FIG_TAG_RE.split(line)
                for si, seg in enumerate(segs):
                    if si % 2 == 0:
                        seg_s = seg.strip()
                        if seg_s:
                            _append_text_block(seg_s, make_key(f"{seed_prefix}_b{li}_{si}"))
                    else:
                        fname = seg.strip()
                        if fname:
                            _append_img_block(fname, fig_map.get(fname, "auto"))
                            placed.add(fname)
            else:
                _append_text_block(line, make_key(f"{seed_prefix}_b{li}"))
    for fname, img_w in figs:
        if fname not in placed:
            _append_img_block(fname, img_w)
            placed.add(fname)
    return blocks


def make_pt_table(headers: list, rows: list, seed_prefix: str, fig_url_prefix: str = "", allow_diagram_table: bool = False) -> dict:
    """
    Build a 0.1.15 Portable Text native `table` node (e.g. for tick-matrix tables).
    `headers`: list of header cell texts (optional, pass [] for headerless table).
    `rows`: list of data rows, each a list of cell texts or dicts `{text, colspan?, rowspan?, type?}`.

    Source-stage guard: rejects stem-and-leaf and short-division diagram layouts unless
    `allow_diagram_table=True` is explicitly passed (those MUST be rendered as 3x PDF-snapped screenshots).
    """
    if not allow_diagram_table:
        plain_matrix = []
        if headers:
            plain_matrix.append([str(h.get("text", "") if isinstance(h, dict) else h).strip() for h in headers])
        for row in rows or []:
            plain_matrix.append([str(c.get("text", "") if isinstance(c, dict) else c).strip() for c in row])
        diag_kind = classify_diagram_table_rows(plain_matrix)
        if diag_kind:
            raise ValueError(
                f"DIAGRAM_IN_PT_TABLE ({diag_kind}): Stem-and-leaf and short-division layouts must be "
                f"3x PDF-snapped screenshots (`snap_diagram_crops_exact.py`), NOT Portable Text tables!"
            )

    table_rows = []
    if headers:
        hdr_cells = []
        for ci, h in enumerate(headers):
            if isinstance(h, dict):
                txt = str(h.get("text", ""))
                cs, rs = int(h.get("colspan", 1)), int(h.get("rowspan", 1))
            else:
                txt, cs, rs = str(h), 1, 1
            hdr_cells.append({
                "_type": "tableCell",
                "type": "header",
                "colspan": cs,
                "rowspan": rs,
                "content": text_to_pt(txt, f"{seed_prefix}_th_{ci}", fig_url_prefix=fig_url_prefix),
            })
        table_rows.append({"_type": "tableRow", "cells": hdr_cells})

    for ri, row in enumerate(rows or []):
        cells = []
        for ci, cell in enumerate(row):
            if isinstance(cell, dict):
                txt = str(cell.get("text", ""))
                ctype = str(cell.get("type", "cell"))
                cs, rs = int(cell.get("colspan", 1)), int(cell.get("rowspan", 1))
            else:
                txt, ctype, cs, rs = str(cell), "cell", 1, 1
            cells.append({
                "_type": "tableCell",
                "type": ctype,
                "colspan": cs,
                "rowspan": rs,
                "content": text_to_pt(txt, f"{seed_prefix}_td_{ri}_{ci}", fig_url_prefix=fig_url_prefix),
            })
        table_rows.append({"_type": "tableRow", "cells": cells})

    return {"_type": "table", "_key": make_key(f"{seed_prefix}_tbl"), "rows": table_rows}


def to_plain(text: str) -> str:
    if not text:
        return ""
    s = FIG_TAG_RE.sub("", text)
    s = IMG_RAW_TAG_RE.sub("", s)
    s = QSEQ_TAG_RE.sub("", s)
    s = re.sub(r"[ \t]+\n", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.replace(r"\$", "$").replace("$", "").strip()


def _flatten_figs(figs):
    if isinstance(figs, dict):
        out = []
        for v in figs.values():
            out.extend(v if isinstance(v, (list, tuple)) else [v])
        return [f for f in out if f] or None
    return figs


def split_parts(text: str):
    line_matches = list(LINE_PART_RE.finditer(text))
    line_labels = [m.group(1) for m in line_matches]
    if len(line_labels) >= 2 and line_labels == [chr(ord("a") + i) for i in range(len(line_labels))]:
        matches = line_matches
    else:
        matches = [
            m for m in PART_RE.finditer(text)
            if not text[max(0, m.start() - 10):m.start()].lower().endswith(("figure ", "in "))
        ]
        labels = [m.group(1) for m in matches]
        if len(labels) < 2 or labels != [chr(ord("a") + i) for i in range(len(labels))]:
            return text, []
    prefix = text[:matches[0].start()].strip()
    parts = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        parts.append((m.group(1), text[m.start():end].strip()))
    return prefix, parts


class ChapterBuilder:
    def __init__(
        self,
        ch_num: int,
        ch_title: str,
        ws_sub: str,
        book_prefix: str = "1A",
        book_name: str = "教图 创新数学【教材 英文版】 1A",
        source_pdf: str = None,
        subject_id: int = 9,
        subject_name: str = "必修数学",
        tag_category_id: int = 17,
        tag_category_name: str = "DSE业务标签",
        tag_group_id: int = 60,
    ):
        self.ch_num = ch_num
        self.ch_title = ch_title
        self.ws_sub = ws_sub
        self.book_prefix = book_prefix
        self.book_name = book_name
        self.source_pdf = source_pdf or os.path.join(
            ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 1A.pdf"
        )
        self.subject_id = subject_id
        self.subject_name = subject_name
        self.tag_category_id = tag_category_id
        self.tag_category_name = tag_category_name
        self.tag_group_id = tag_group_id
        self.ws_dir = os.path.join(ROOT, "workspaces", book_prefix, ws_sub)
        self.fig_url_prefix = f"/workspaces/{book_prefix}/{ws_sub}/figures"
        self.page_base = f"/workspaces/{book_prefix}/pages_3x"
        self.items = []
        os.makedirs(os.path.join(self.ws_dir, "figures"), exist_ok=True)
        os.makedirs(os.path.join(self.ws_dir, "pages"), exist_ok=True)

    def add(
        self,
        section_key,
        node_name,
        qnum,
        page,
        level,
        qtype,
        stem,
        answer,
        options=None,
        correct=None,
        figure=None,
        option_figures=None,
        title_num=None,
        flags=None,
        answer_page=None,
        analysis=None,
        analysis_figure=None,
        answer_figure=None,
        source_path=None,
        answer_kind=None,
        strip_scores=True,
    ):
        ans_parts_in = None
        if isinstance(answer, dict):
            ans_parts_in = {str(k).strip("() "): v for k, v in answer.items() if v}
            answer = "\n".join(f"({k}) {v}" for k, v in ans_parts_in.items())
        if strip_scores and isinstance(stem, str):
            stem = strip_score_annotations(stem)
        seq = f"{qnum:02d}"
        qid = f"{self.ws_sub}_{section_key}_{seq}"
        t_suffix = title_num if title_num is not None else f"#{seq}"
        title = f"{self.book_prefix} {node_name} {t_suffix}"
        type_id = {"single_choice": 7, "multiple_choice": 8, "short_answer": 12}[qtype]
        fl = list(flags or [])
        if figure:
            fl.append("HAS_FIGURE")
        if isinstance(stem, str) and any(s in stem for s in ["♠", "♣", "♥", "♦", "△", "☆", "▽", "●", "◇"]):
            fl.append("SPECIAL_SYMBOL_CHECK")
        if not answer and not answer_figure and qtype == "short_answer":
            fl.append("MISSING_ANSWER")

        content = []
        item_list = []

        if qtype in ("single_choice", "multiple_choice"):
            if correct is None and isinstance(answer, str):
                _letters = [s.strip().upper() for s in answer.replace(",", " ").split() if s.strip().upper() in "ABCDEFGH"]
                if _letters:
                    correct = [ord(ch) - ord("A") + 1 for ch in _letters]
            cset = set(correct) if isinstance(correct, list) else {correct}
            opts = []
            opt_figs = option_figures or [None] * len(options or [])
            for idx, ot in enumerate(options or [], start=1):
                ot_clean = strip_score_annotations(ot) if (strip_scores and isinstance(ot, str)) else ot
                ofig = opt_figs[idx - 1] if idx - 1 < len(opt_figs) else None
                opt_pt = text_to_pt(ot_clean, f"{qid}_opt{idx}", figure=ofig, fig_url_prefix=self.fig_url_prefix) if not isinstance(ot_clean, list) else ot_clean
                opts.append({
                    "id": 0,
                    "text": opt_pt,
                    "text_json": opt_pt,
                    "text_is_rich": True,
                    "search_text": to_plain(ot_clean) if isinstance(ot_clean, str) else "",
                    "is_right": idx in cset,
                })
            plain = to_plain(stem) if isinstance(stem, str) else ""
            ana_pt = (
                text_to_pt(analysis, f"{qid}_ana", figure=analysis_figure, fig_url_prefix=self.fig_url_prefix)
                if (analysis or analysis_figure)
                else []
            )
            stem_pt = stem if isinstance(stem, list) else text_to_pt(stem, f"{qid}_stem", figure=figure, fig_url_prefix=self.fig_url_prefix)
            item_list.append({
                "id": 0,
                "type_code": qtype,
                "sort": 1,
                "text": stem_pt,
                "options": opts,
                "analysis": ana_pt,
                "plain_text": plain,
                "search_text": plain,
                "text_is_rich": True,
                "relationTags": [{"subject": {"id": self.subject_id, "name": self.subject_name}, "subject_tag": [{"node_id": 0, "node_name": node_name}]}],
            })
        else:
            prefix, stem_parts = split_parts(stem) if isinstance(stem, str) else ("", [])
            if stem_parts:
                _, ans_parts = split_parts(answer)
                ans_map = {lbl: seg for lbl, seg in ans_parts}
                if ans_parts_in is not None:
                    ans_map = ans_parts_in
                ana_map = {}
                if isinstance(analysis, dict):
                    ana_map = {k.strip("() "): v for k, v in analysis.items()}
                elif isinstance(analysis, str) and analysis.strip():
                    _, ana_parts = split_parts(analysis)
                    if ana_parts:
                        ana_map = {lbl: seg for lbl, seg in ana_parts}
                    else:
                        ana_map = {"a": analysis}
                ana_fig_map = analysis_figure if isinstance(analysis_figure, dict) else {}
                all_stem_figs = list(figure) if isinstance(figure, (list, tuple)) else ([figure] if figure else [])
                part_fig_names = {fn for _, seg in stem_parts for fn in FIG_TAG_RE.findall(seg)}
                prefix_fig_names = set(FIG_TAG_RE.findall(prefix))
                content_figs = [
                    f for f in all_stem_figs
                    if (_fig_meta(f)[0] not in part_fig_names) or (_fig_meta(f)[0] in prefix_fig_names)
                ] or None
                has_shared_material = bool(prefix or content_figs)
                if has_shared_material:
                    # 0.1.15 形态 A: shared material in content; sub-part text strips leading (a)/(b)
                    content = text_to_pt(prefix, f"{qid}_content", figure=content_figs, fig_url_prefix=self.fig_url_prefix)
                else:
                    # 0.1.15 形态 B: no shared material -> all sub-parts (with labels) live in content; item text is []
                    full_b_lines = "\n".join(seg for _, seg in stem_parts)
                    content = text_to_pt(full_b_lines, f"{qid}_content", figure=all_stem_figs or None, fig_url_prefix=self.fig_url_prefix)
                for idx, (lbl, seg) in enumerate(stem_parts, start=1):
                    a_text = ans_map.get(lbl, "")
                    if a_text.startswith(f"({lbl})"):
                        a_text = a_text[len(f"({lbl})"):].strip()
                    elif not a_text and idx == 1 and answer and ans_parts_in is None:
                        a_text = answer
                    ana_text = ana_map.get(lbl, "")
                    if ana_text.startswith(f"({lbl})"):
                        ana_text = ana_text[len(f"({lbl})"):].strip()
                    ana_fig = ana_fig_map.get(lbl) if isinstance(analysis_figure, dict) else (analysis_figure if idx == 1 else None)
                    ana_pt = (
                        text_to_pt(ana_text, f"{qid}_ana{idx}", figure=ana_fig, fig_url_prefix=self.fig_url_prefix)
                        if (ana_text or ana_fig)
                        else []
                    )
                    if has_shared_material:
                        # Strip leading `(a)` / `(b)` order marker per 0.1.15 形态 A
                        body_seg = re.sub(rf"^\({re.escape(lbl)}\)\s*", "", seg).strip()
                        plain = to_plain(body_seg)
                        seg_fig_names = set(FIG_TAG_RE.findall(body_seg))
                        seg_figs = [f for f in all_stem_figs if _fig_meta(f)[0] in seg_fig_names] or None
                        sq_text_pt = text_to_pt(body_seg, f"{qid}_sq{idx}", figure=seg_figs, fig_url_prefix=self.fig_url_prefix)
                    else:
                        plain = ""
                        sq_text_pt = []
                    if isinstance(answer_figure, dict):
                        _ans_fig = answer_figure.get(lbl)
                    elif isinstance(answer_figure, list) and len(answer_figure) == len(stem_parts):
                        _ans_fig = [answer_figure[idx - 1]]
                    elif idx == 1:
                        _ans_fig = answer_figure
                    else:
                        _ans_fig = None
                    item_list.append({
                        "id": 0,
                        "type_code": "short_answer",
                        "sort": idx,
                        "text": sq_text_pt,
                        "answer": text_to_pt(a_text, f"{qid}_ans{idx}", figure=_ans_fig, fig_url_prefix=self.fig_url_prefix),
                        "analysis": ana_pt,
                        "plain_text": plain,
                        "search_text": plain,
                        "text_is_rich": True,
                        "relationTags": [{"subject": {"id": self.subject_id, "name": self.subject_name}, "subject_tag": [{"node_id": 0, "node_name": node_name}]}],
                    })
            else:
                # 0.1.15 single short_answer without separate shared material:
                # stem goes into required top-level `content`; item_list[0].text is []
                plain = to_plain(stem) if isinstance(stem, str) else ""
                ana_str = analysis if isinstance(analysis, str) else ""
                if isinstance(analysis, dict):
                    ana_str = "\n".join(f"({k}) {v}" for k, v in analysis.items() if v)
                ana_fig_flat = _flatten_figs(analysis_figure)
                ana_pt = (
                    text_to_pt(ana_str, f"{qid}_ana", figure=ana_fig_flat, fig_url_prefix=self.fig_url_prefix)
                    if (ana_str or ana_fig_flat)
                    else []
                )
                content = stem if isinstance(stem, list) else text_to_pt(stem, f"{qid}_content", figure=figure, fig_url_prefix=self.fig_url_prefix)
                item_list.append({
                    "id": 0,
                    "type_code": "short_answer",
                    "sort": 1,
                    "text": [],
                    "answer": text_to_pt(answer, f"{qid}_ans", figure=_flatten_figs(answer_figure), fig_url_prefix=self.fig_url_prefix),
                    "analysis": ana_pt,
                    "plain_text": plain,
                    "search_text": plain,
                    "text_is_rich": True,
                    "relationTags": [{"subject": {"id": self.subject_id, "name": self.subject_name}, "subject_tag": [{"node_id": 0, "node_name": node_name}]}],
                })

        meta_obj = {
            "id": qid,
            "section_key": section_key,
            "node_name": node_name,
            "seq": seq,
            "qnum": qnum,
            "page": page,
            "answer_page": answer_page,
            "level": level,
            "flags": fl,
            "dedup": None,
            "status": "pending",
            "note": "",
            "figure": figure,
            "page_base": self.page_base,
        }
        if source_path:
            meta_obj["source_path"] = list(source_path)
        if answer_kind:
            meta_obj["answer_kind"] = str(answer_kind)

        rec = {
            "id": qid,
            "type": qtype,
            "content": content,
            "exercise": {
                "title": title,
                "subject_id": [self.subject_id],
                "type_id": type_id,
                "type": qtype,
                "item_list": item_list,
                "tag": [{"subject_id": self.subject_id, "tag_node_ids": []}],
                "business_title_map": [{"subject_id": self.subject_id, "title": seq}],
            },
            "source": build_source_provenance(meta_obj),
            "_meta": meta_obj,
        }
        if qtype in ("single_choice", "multiple_choice"):
            normalize_option_labels([rec])
        self.items.append(rec)

    def add_structured(
        self,
        section_key,
        node_name,
        qnum,
        page,
        level,
        items,
        stem="",
        figure=None,
        instruction="",
        title="",
        source_question_range=None,
        type_id=None,
        flags=None,
        answer_page=None,
        source_path=None,
        answer_kind=None,
        material_title=None,
        strip_scores=True,
    ):
        """
        Add a `structured` (理科结构题) exercise strictly aligned with weixue-question 0.1.15.

        `items` can be a flat list (with `item_key`/`parent_key`) OR a 1-level nested list where
        `question_stem` dicts carry a `children` list of graded sub-questions (0.1.15 permits
        ONLY 1 level of question_stem container; merge 3rd-level `(a)(i)(1)` into graded sub-item text).
        Each node dict supports:
          - type_code: 'material' | 'question_stem' | 'single_choice' | 'multiple_choice' | 'fill_blank' | 'short_answer'
          - item_key (stem-N / mat-N), parent_key
          - material_keys
          - label (str, optional, omitted on material), full_score (positive number, optional)
          - text (str or Portable Text list, required non-empty on question_stem & material), figure (str/dict/list)
          - options (list of str or dict), correct (1-based int or list of ints), option_figures
          - answer (str or Portable Text list), answer_figure
          - analysis (str or Portable Text list), analysis_figure
          - marking_points (list of {'key', 'text', 'score'} for short_answer)
          - blanks, instruction (for fill_blank)
        """
        seq = f"{qnum:02d}"
        qid = f"{self.ws_sub}_{section_key}_{seq}"
        fl = list(flags or [])
        if figure:
            fl.append("HAS_FIGURE")

        def _ensure_pt(val, seed, fig=None):
            if isinstance(val, list):
                return val
            if isinstance(val, str) and strip_scores:
                val = strip_score_annotations(val)
            if val or fig:
                return text_to_pt(str(val or ""), seed, figure=fig, fig_url_prefix=self.fig_url_prefix)
            return []

        content = _ensure_pt(stem, f"{qid}_content", fig=figure)
        instruction_json = _ensure_pt(instruction, f"{qid}_instr")
        instruction_text = to_plain(instruction) if isinstance(instruction, str) else ""

        flat_nodes = []
        auto_stem_idx = 0
        auto_mat_idx = 0

        def _flatten(node_list, inherited_parent_key=None, inherited_parent_id=None, depth=0):
            nonlocal auto_stem_idx, auto_mat_idx
            for raw in node_list or []:
                node = dict(raw)
                children = node.pop("children", None)
                tc = node.get("type_code", "short_answer")
                if tc == "question_stem":
                    if depth >= MAX_STRUCTURED_STEM_DEPTH or node.get("parent_key") or node.get("parent_id") or inherited_parent_key or inherited_parent_id:
                        raise ValueError(
                            f"[{qid}] 0.1.15 规则只允许 1 层 question_stem 容器（禁止嵌套 parent_key/parent_id）；"
                            "三级编号 (a)(i)(1) 的末级请并入对应计题小问的 text。"
                        )
                    if not node.get("id") and not node.get("item_key"):
                        auto_stem_idx += 1
                        node["item_key"] = f"stem-{auto_stem_idx}"
                elif tc == "material":
                    if depth > 0 or node.get("parent_key") or node.get("parent_id") or inherited_parent_key or inherited_parent_id:
                        raise ValueError(f"[{qid}] material 必须是顶层条目，不得嵌套在 question_stem 下。")
                    if not node.get("id") and not node.get("item_key"):
                        auto_mat_idx += 1
                        node["item_key"] = f"mat-{auto_mat_idx}"
                else:
                    if inherited_parent_id and not node.get("parent_id") and not node.get("parent_key"):
                        node["parent_id"] = inherited_parent_id
                    elif inherited_parent_key and not node.get("parent_key") and not node.get("parent_id"):
                        node["parent_key"] = inherited_parent_key
                flat_nodes.append(node)
                if tc == "question_stem" and children:
                    _flatten(
                        children,
                        inherited_parent_key=None if node.get("id") else node.get("item_key"),
                        inherited_parent_id=node.get("id"),
                        depth=depth + 1,
                    )

        _flatten(items)

        item_list = []
        for idx, node in enumerate(flat_nodes, start=1):
            tc = node.get("type_code", "short_answer")
            raw_text = node.get("text", "")
            node_fig = node.get("figure")
            pt_text = _ensure_pt(raw_text, f"{qid}_sq{idx}", fig=node_fig)
            plain = to_plain(raw_text) if isinstance(raw_text, str) else (node.get("plain_text") or "")

            if tc == "material":
                mat_key = node.get("item_key") or f"mat-{idx}"
                entry = {
                    "sort": idx,
                    "type_code": "material",
                    "question_count": 0,
                    "text": pt_text,
                    "text_is_rich": True,
                    "search_text": node.get("search_text") or plain,
                    "plain_text": plain,
                }
                if node.get("id"):
                    entry["id"] = int(node["id"])
                else:
                    entry["item_key"] = str(mat_key)
                item_list.append(entry)
                continue

            if tc == "question_stem":
                stem_key = node.get("item_key") or f"stem-{idx}"
                entry = {
                    "sort": idx,
                    "type_code": "question_stem",
                    "question_count": 0,
                    "label": str(node.get("label") or "").strip(),
                    "text": pt_text,
                    "text_is_rich": True,
                    "search_text": node.get("search_text") or plain,
                    "plain_text": plain,
                }
                if node.get("id"):
                    entry["id"] = int(node["id"])
                else:
                    entry["item_key"] = str(stem_key)
                if node.get("material_item_ids"):
                    entry["material_item_ids"] = [int(x) for x in node["material_item_ids"]]
                if node.get("material_keys"):
                    entry["material_keys"] = [str(x) for x in node["material_keys"]]
                item_list.append(entry)
                continue

            # Answerable sub-question: single_choice | multiple_choice | fill_blank | short_answer
            entry = {
                "id": int(node["id"]) if node.get("id") else 0,
                "sort": idx,
                "type_code": tc,
                "question_count": 1,
                "label": str(node.get("label") or "").strip(),
                "text": pt_text,
                "plain_text": plain,
                "search_text": node.get("search_text") or plain,
                "text_is_rich": True,
                "analysis": _ensure_pt(node.get("analysis", ""), f"{qid}_ana{idx}", fig=node.get("analysis_figure")),
                "relationTags": [{"subject": {"id": self.subject_id, "name": self.subject_name}, "subject_tag": [{"node_id": 0, "node_name": node_name}]}],
            }
            if node.get("parent_id"):
                entry["parent_id"] = int(node["parent_id"])
            elif node.get("parent_key"):
                entry["parent_key"] = str(node["parent_key"])
            if node.get("material_item_ids"):
                entry["material_item_ids"] = [int(x) for x in node["material_item_ids"]]
            if node.get("material_keys"):
                entry["material_keys"] = [str(x) for x in node["material_keys"]]
            if node.get("full_score") is not None:
                fs = float(node["full_score"])
                entry["full_score"] = int(fs) if fs.is_integer() else fs

            if tc in ("single_choice", "multiple_choice"):
                raw_opts = node.get("options") or []
                correct = node.get("correct")
                if correct is None and isinstance(node.get("answer"), str):
                    _letters = [s.strip().upper() for s in node["answer"].replace(",", " ").split() if s.strip().upper() in "ABCDEFGH"]
                    if _letters:
                        correct = [ord(ch) - ord("A") + 1 for ch in _letters]
                cset = set(correct) if isinstance(correct, (list, set, tuple)) else ({correct} if correct is not None else set())
                opt_figs = node.get("option_figures") or [None] * len(raw_opts)
                opts = []
                for oidx, opt in enumerate(raw_opts, start=1):
                    if isinstance(opt, dict):
                        ot = opt.get("text", "")
                        ofig = opt.get("figure") or (opt_figs[oidx - 1] if oidx - 1 < len(opt_figs) else None)
                        opt_pt = _ensure_pt(ot, f"{qid}_sq{idx}_opt{oidx}", fig=ofig)
                        is_r = bool(opt.get("is_right")) if "is_right" in opt else (oidx in cset)
                        stxt = opt.get("search_text") or (to_plain(ot) if isinstance(ot, str) else "")
                        opt_obj = {
                            "id": int(opt["id"]) if opt.get("id") else 0,
                            "text": opt_pt,
                            "text_json": opt_pt,
                            "text_is_rich": True,
                            "search_text": stxt,
                            "is_right": is_r,
                        }
                    else:
                        ofig = opt_figs[oidx - 1] if oidx - 1 < len(opt_figs) else None
                        opt_pt = _ensure_pt(opt, f"{qid}_sq{idx}_opt{oidx}", fig=ofig)
                        opt_obj = {
                            "id": 0,
                            "text": opt_pt,
                            "text_json": opt_pt,
                            "text_is_rich": True,
                            "search_text": to_plain(str(opt)),
                            "is_right": oidx in cset,
                        }
                    opts.append(opt_obj)
                entry["options"] = opts
            elif tc == "fill_blank":
                if node.get("blanks") is not None:
                    entry["blanks"] = node["blanks"]
                if node.get("instruction"):
                    entry["instruction"] = node["instruction"]
                if node.get("answer") is not None:
                    entry["answer"] = _ensure_pt(node.get("answer", ""), f"{qid}_ans{idx}", fig=node.get("answer_figure"))
            else:
                # short_answer
                entry["answer"] = _ensure_pt(node.get("answer", ""), f"{qid}_ans{idx}", fig=node.get("answer_figure"))
                if node.get("marking_points"):
                    entry["marking_points"] = [
                        {
                            "key": str(mp.get("key") or f"mp-{mi}"),
                            "text": str(mp.get("text") or "").strip(),
                            "score": int(float(mp["score"])) if float(mp["score"]).is_integer() else float(mp["score"]),
                        }
                        for mi, mp in enumerate(node["marking_points"], start=1)
                    ]
            item_list.append(entry)

        exercise_obj = {
            "title": str(title or ""),
            "subject_id": [self.subject_id],
            "type_id": type_id,
            "type": "structured",
            "item_list": item_list,
            "tag": [{"subject_id": self.subject_id, "tag_node_ids": []}],
            "business_title_map": [{"subject_id": self.subject_id, "title": seq}],
        }
        if source_question_range is not None:
            exercise_obj["attribute"] = {"source_question_range": source_question_range}

        meta_obj = {
            "id": qid,
            "section_key": section_key,
            "node_name": node_name,
            "seq": seq,
            "qnum": qnum,
            "page": page,
            "answer_page": answer_page,
            "level": level,
            "flags": fl,
            "dedup": None,
            "status": "pending",
            "note": "",
            "figure": figure,
            "page_base": self.page_base,
        }
        if source_path:
            meta_obj["source_path"] = list(source_path)
        if answer_kind:
            meta_obj["answer_kind"] = str(answer_kind)

        rec = {
            "id": qid,
            "type": "structured",
            "material_title": str(material_title if material_title is not None else (title or "")),
            "content": content,
            "exercise": exercise_obj,
            "source": build_source_provenance(meta_obj),
            "_meta": meta_obj,
        }
        if instruction_json or instruction_text:
            rec["instruction_json"] = instruction_json
            rec["instruction_text"] = instruction_text
        normalize_business_titles([rec])
        normalize_option_labels([rec])
        normalize_fill_blank_questions([rec])
        compact_portable_text(rec, force_inline_latex=True)
        self.items.append(rec)

    def save(self, label: str, update_manifest: bool = True):
        items_path = os.path.join(self.ws_dir, "items.json")
        mcp_path = os.path.join(self.ws_dir, "mcp_import.json")

        nodes = []
        seen = set()
        for it in self.items:
            n = it["_meta"]["node_name"]
            if n not in seen:
                seen.add(n)
                nodes.append({"name": n})

        tag_tree = {
            "category_id": self.tag_category_id,
            "category_name": self.tag_category_name,
            "group_id": self.tag_group_id,
            "group_name": self.subject_name,
            "subject_id": self.subject_id,
            "subject_name": self.subject_name,
            "book_node": {
                "name": self.book_name,
                "children": [{"name": self.ch_title, "children": nodes}],
            },
        }

        with open(items_path, "w", encoding="utf-8") as f:
            json.dump({
                "source_pdf": self.source_pdf,
                "chapter": self.ch_title,
                "tag_tree": tag_tree,
                "items": self.items,
            }, f, ensure_ascii=False, indent=2)

        with open(mcp_path, "w", encoding="utf-8") as f:
            json.dump({
                "schema_target": "weixue-question-bank-线上 / question_import_submit",
                "tag_tree": tag_tree,
                "list": [_to_mcp_record(it) for it in self.items],
            }, f, ensure_ascii=False, indent=2)

        ds_id = f"{self.book_prefix}_{self.ws_sub}"
        if update_manifest:
            m_path = os.path.join(ROOT, "workspaces", "manifest.json")
            os.makedirs(os.path.dirname(m_path), exist_ok=True)
            manifest = {"datasets": []}
            if os.path.exists(m_path):
                with open(m_path, "r", encoding="utf-8") as f:
                    manifest = json.load(f)
            entry = {
                "id": ds_id,
                "label": label,
                "itemsUrl": f"/workspaces/{self.book_prefix}/{self.ws_sub}/items.json",
                "pagesBaseUrl": self.page_base,
                "storageKey": f"weixue_review_{ds_id}_v1",
            }
            datasets = [d for d in manifest.get("datasets", []) if d["id"] != ds_id]
            datasets.append(entry)
            manifest["datasets"] = datasets
            with open(m_path, "w", encoding="utf-8") as f:
                json.dump(manifest, f, ensure_ascii=False, indent=2)

        subq_total = sum(count_countable_items(it["exercise"]["item_list"]) for it in self.items)
        print(f"[{ds_id}] Saved {len(self.items)} items ({subq_total} sub-questions) -> {items_path}")


def register_book_manifest(
    book_id: str,
    title: str,
    source_pdf_rel: str,
    subject_name: str,
    default_dataset: dict,
    chapter_datasets: list,
    total_pages: int,
    question_count: int,
    subquestion_count: int,
    figure_count: int,
    chapter_count: int,
    build_id: str,
    cover_url: str = None,
    series: str = "",
    category: str = "教材",
    online_count: int = None,
):
    """Register or update a document card entry + datasets in workspaces/manifest.json for the Home Page."""
    m_path = os.path.join(ROOT, "workspaces", "manifest.json")
    os.makedirs(os.path.dirname(m_path), exist_ok=True)
    manifest = {"documents": [], "datasets": []}
    if os.path.exists(m_path):
        with open(m_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

    # Preserve existing onlineCount / onlineChapterVersionId / onlineBoundCount if caller didn't override
    prev_doc = next((d for d in manifest.get("documents", []) if d.get("id") == book_id), None)
    if online_count is None and prev_doc:
        online_count = prev_doc.get("onlineCount")
    online_cv_id = prev_doc.get("onlineChapterVersionId") if prev_doc else None
    online_bound_count = prev_doc.get("onlineBoundCount") if prev_doc else None

    doc_entry = {
        "id": book_id,
        "title": title,
        "category": category,
        "series": series or os.path.dirname(source_pdf_rel.replace("\\", "/")).split("/")[-1] or title,
        "subject": subject_name,
        "sourcePdf": source_pdf_rel.replace("\\", "/"),
        "coverUrl": cover_url or f"/workspaces/{book_id}/pages_3x/p001.png",
        "defaultDatasetId": default_dataset["id"],
        "questionCount": question_count,
        "subQuestionCount": subquestion_count,
        "figureCount": figure_count,
        "chapterCount": chapter_count,
        "totalPages": total_pages,
        "onlineCount": online_count,
        **({"onlineChapterVersionId": online_cv_id} if online_cv_id is not None else {}),
        **({"onlineBoundCount": online_bound_count} if online_bound_count is not None else {}),
        "buildId": build_id,
        "chapters": [
            {"label": default_dataset.get("shortLabel", f"全书汇总 ({question_count}题)"), "datasetId": default_dataset["id"], "count": question_count},
            *[
                {"label": cd.get("shortLabel", cd["label"]), "datasetId": cd["id"], "count": cd.get("count", 0)}
                for cd in chapter_datasets
            ],
        ],
    }

    docs = [d for d in manifest.get("documents", []) if d.get("id") != book_id]
    docs.append(doc_entry)
    manifest["documents"] = docs

    # Update datasets list cleanly while keeping datasets from all other books
    incoming_ds = [
        {k: v for k, v in d.items() if k not in ("shortLabel", "count")}
        for d in [default_dataset, *chapter_datasets]
    ]
    incoming_ids = {d["id"] for d in incoming_ds}
    other_ds = [d for d in manifest.get("datasets", []) if d.get("id") not in incoming_ids]
    manifest["datasets"] = incoming_ds + other_ds

    with open(m_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    return m_path


def _clean_mcp_sub_item(sq: dict) -> dict:
    """Strip local-only fields and forbidden fields on non-answerable structured items."""
    tc = sq.get("type_code")
    if tc == "material":
        forbidden = {
            "relationTags", "label", "options", "blanks", "answer", "analysis",
            "full_score", "marking_points", "material_item_ids", "material_keys",
            "parent_id", "parent_key", "question_count", "answer_provenance",
        }
        out = {k: v for k, v in sq.items() if k not in forbidden}
        if not out.get("id"):
            out.pop("id", None)
        return out
    if tc == "question_stem":
        forbidden = {
            "relationTags", "options", "blanks", "answer", "analysis",
            "full_score", "marking_points", "question_count", "answer_provenance",
            "parent_key", "parent_id",
        }
        out = {k: v for k, v in sq.items() if k not in forbidden}
        if not out.get("id"):
            out.pop("id", None)
        return out
    return {k: v for k, v in sq.items() if k not in ("relationTags", "question_count", "answer_provenance")}


def _to_mcp_record(it: dict) -> dict:
    rec = {
        "type": it["type"],
        "content": json.loads(json.dumps(it["content"])),
        "exercise": {
            **it["exercise"],
            "item_list": [_clean_mcp_sub_item(json.loads(json.dumps(sq))) for sq in it["exercise"]["item_list"]],
        },
    }
    if it.get("instruction_json"):
        rec["instruction_json"] = json.loads(json.dumps(it["instruction_json"]))
    if it.get("instruction_text"):
        rec["instruction_text"] = it["instruction_text"]
    if "material_title" in it:
        rec["material_title"] = it["material_title"]
    if it.get("businessTitle"):
        rec["businessTitle"] = it["businessTitle"]
    compact_portable_text(rec, force_inline_latex=True)
    return rec


def _load_sync_maps(ws_abs: str):
    """Load local sync/online_id_map.json and sync/online_ids.json if present."""
    sync_dir = os.path.join(ws_abs, "sync")
    map_path = os.path.join(sync_dir, "online_id_map.json")
    if not os.path.exists(map_path):
        return None
    with open(map_path, "r", encoding="utf-8") as f:
        id_map = json.load(f)
    by_local = {
        str(x["local_id"]): x["online_id"]
        for x in (id_map if isinstance(id_map, list) else [])
        if isinstance(x, dict) and x.get("local_id") and x.get("online_id")
    }
    if not by_local:
        return None
    ids_path = os.path.join(sync_dir, "online_ids.json")
    online_ids = {}
    if os.path.exists(ids_path):
        with open(ids_path, "r", encoding="utf-8") as f:
            online_ids = json.load(f)
    return {
        "by_local": by_local,
        "cv_id": online_ids.get("chapter_version_id"),
        "chapter_map": online_ids.get("chapter_map") or {},
        "map_count": len(id_map) if isinstance(id_map, list) else len(by_local),
    }


def _apply_online_meta_to_items(items: list, sync_info: dict, sub_prefix: str = "") -> int:
    """Attach _meta.online_id / online_cv_id / online_chapter_id onto items in-place."""
    by_local = sync_info["by_local"]
    cv_id = sync_info.get("cv_id")
    chapter_map = sync_info.get("chapter_map") or {}
    bound = 0
    for it in items:
        lid = str(it.get("id", ""))
        oid = by_local.get(lid)
        if oid is None and sub_prefix:
            oid = by_local.get(f"{sub_prefix}_{lid}")
        if oid is None:
            continue
        m = it.setdefault("_meta", {})
        m["online_id"] = oid
        if cv_id is not None:
            m["online_cv_id"] = cv_id
        sp = m.get("source_path") or (it.get("source") or {}).get("path")
        ch_key = "::".join(str(x).strip() for x in sp if str(x).strip()) if isinstance(sp, list) and len(sp) >= 2 else f"{m.get('chapter_name')}::{m.get('section_name')}"
        if ch_key in chapter_map:
            m["online_chapter_id"] = chapter_map[ch_key]
        elif f"{m.get('chapter_name')}::{m.get('section_name')}" in chapter_map:
            m["online_chapter_id"] = chapter_map[f"{m.get('chapter_name')}::{m.get('section_name')}"]
        bound += 1
    return bound


def backbind_online_ids(ws_dir: str, sync_modules: bool = True, update_manifest: bool = True) -> dict:
    """
    Back-bind online question IDs from `sync/online_id_map.json` + `sync/online_ids.json`
    into local cache (`full_book_items.json` and per-module/per-chapter `items.json`)
    so review-app and repair scripts can locate any online question instantly.
    """
    ws_abs = ws_dir if os.path.isabs(ws_dir) else os.path.join(ROOT, ws_dir)
    book_id = os.path.basename(os.path.normpath(ws_abs))
    sync_info = _load_sync_maps(ws_abs)
    if not sync_info:
        return {"book_id": book_id, "skipped": True, "reason": "no sync/online_id_map.json"}

    full_items_path = os.path.join(ws_abs, "full_book_items.json")
    if not os.path.exists(full_items_path):
        return {"book_id": book_id, "skipped": True, "reason": "no full_book_items.json"}

    with open(full_items_path, "r", encoding="utf-8") as f:
        raw_full = json.load(f)
    items = raw_full["items"] if isinstance(raw_full, dict) else raw_full
    bound = _apply_online_meta_to_items(items, sync_info)

    if isinstance(raw_full, dict):
        raw_full["online_sync"] = {
            "chapter_version_id": sync_info.get("cv_id"),
            "question_count": bound,
            "total_local": len(items),
            "id_map_file": "sync/online_id_map.json",
        }
    with open(full_items_path, "w", encoding="utf-8") as f:
        json.dump(raw_full, f, ensure_ascii=False, indent=2)

    mod_stats = {}
    if sync_modules:
        for sub in sorted(os.listdir(ws_abs)):
            sub_dir = os.path.join(ws_abs, sub)
            mod_items_p = os.path.join(sub_dir, "items.json")
            if not (os.path.isdir(sub_dir) and os.path.exists(mod_items_p)):
                continue
            with open(mod_items_p, "r", encoding="utf-8") as f:
                mod_raw = json.load(f)
            mod_list = mod_raw["items"] if isinstance(mod_raw, dict) else mod_raw
            m_bound = _apply_online_meta_to_items(mod_list, sync_info, sub_prefix=sub)
            if isinstance(mod_raw, dict):
                mod_raw["items"] = mod_list
                if sync_info.get("cv_id") is not None:
                    mod_raw["online_sync"] = {
                        "chapter_version_id": sync_info.get("cv_id"),
                        "question_count": m_bound,
                        "total_local": len(mod_list),
                        "id_map_file": "../sync/online_id_map.json",
                    }
                with open(mod_items_p, "w", encoding="utf-8") as f:
                    json.dump(mod_raw, f, ensure_ascii=False, indent=2)
            else:
                with open(mod_items_p, "w", encoding="utf-8") as f:
                    json.dump(mod_list, f, ensure_ascii=False, indent=2)
            mod_stats[sub] = (m_bound, len(mod_list))

    if update_manifest:
        m_path = os.path.join(ROOT, "workspaces", "manifest.json")
        if os.path.exists(m_path):
            with open(m_path, "r", encoding="utf-8") as f:
                mf = json.load(f)
            changed = False
            for doc in mf.get("documents", []):
                if doc.get("id") == book_id:
                    if doc.get("onlineCount") is None and bound > 0:
                        doc["onlineCount"] = bound
                    if sync_info.get("cv_id") is not None:
                        doc["onlineChapterVersionId"] = sync_info.get("cv_id")
                    doc["onlineBoundCount"] = bound
                    changed = True
            if changed:
                with open(m_path, "w", encoding="utf-8") as f:
                    json.dump(mf, f, ensure_ascii=False, indent=2)

    return {
        "book_id": book_id,
        "skipped": False,
        "cv_id": sync_info.get("cv_id"),
        "bound": bound,
        "total": len(items),
        "modules": mod_stats,
    }


def sync_book_outputs(ws_dir: str, raw_full: dict) -> dict:
    """
    Atomically sync `full_book_items.json`, `full_book_mcp_import.json` (`list` key),
    and every per-module `items.json` + `mcp_import.json` so review-app and online MCP
    imports never drift out of sync after post-processing or visual repairs.
    Runs all 0.1.15 deterministic normalizers (displayMode='inline', option labels,
    fill_blank alignment, group stimulus dedupe/lead-lift, short_answer split,
    bilingual title split, source.path/loc provenance) and preserves back-bound `_meta.online_id`.
    """
    ws_abs = ws_dir if os.path.isabs(ws_dir) else os.path.join(ROOT, ws_dir)
    items = raw_full["items"] if isinstance(raw_full, dict) else raw_full

    norm_stats = apply_all_0115_normalizers(items, text_to_pt_fn=text_to_pt)
    type_id_synced = 0
    for it in items:
        # Auto-sync local exercise.type & exercise.type_id so type transitions never leave stale IDs
        qt = str(it.get("type") or "")
        ex = it.get("exercise")
        if isinstance(ex, dict) and qt:
            if ex.get("type") != qt:
                ex["type"] = qt
                type_id_synced += 1
            if qt in STANDARD_TYPE_ID_MAP and ex.get("type_id") != STANDARD_TYPE_ID_MAP[qt]:
                ex["type_id"] = STANDARD_TYPE_ID_MAP[qt]
                type_id_synced += 1
            if isinstance(ex.get("content"), list):
                ex["content"] = it.get("content", [])
        m = it.get("_meta")
        if isinstance(m, dict):
            path = normalize_source_path(m)
            if path and not m.get("source_path"):
                m["source_path"] = path
            if "source" not in it or not isinstance(it.get("source"), dict):
                it["source"] = build_source_provenance(m)
            elif path and not it["source"].get("path"):
                it["source"]["path"] = path
    norm_stats["type_id_synced"] = type_id_synced

    sync_info = _load_sync_maps(ws_abs)
    if sync_info:
        bound = _apply_online_meta_to_items(items, sync_info)
        if isinstance(raw_full, dict) and bound > 0:
            raw_full["online_sync"] = {
                "chapter_version_id": sync_info.get("cv_id"),
                "question_count": bound,
                "total_local": len(items),
                "id_map_file": "sync/online_id_map.json",
            }

    full_items_path = os.path.join(ws_abs, "full_book_items.json")
    with open(full_items_path, "w", encoding="utf-8") as f:
        json.dump(raw_full, f, ensure_ascii=False, indent=2)

    stats = {"full_items": len(items), "full_mcp": 0, "modules": {}, "normalized_0115": norm_stats}

    full_mcp_path = os.path.join(ws_abs, "full_book_mcp_import.json")
    if os.path.exists(full_mcp_path):
        with open(full_mcp_path, "r", encoding="utf-8") as f:
            mcp_raw = json.load(f)
        mcp_list = [_to_mcp_record(it) for it in items]
        if isinstance(mcp_raw, dict) and "list" in mcp_raw:
            mcp_raw["list"] = mcp_list
            with open(full_mcp_path, "w", encoding="utf-8") as f:
                json.dump(mcp_raw, f, ensure_ascii=False, indent=2)
            stats["full_mcp"] = len(mcp_list)
        elif isinstance(mcp_raw, list):
            with open(full_mcp_path, "w", encoding="utf-8") as f:
                json.dump(mcp_list, f, ensure_ascii=False, indent=2)
            stats["full_mcp"] = len(mcp_list)

    by_id = {it["id"]: it for it in items}
    for sub in sorted(os.listdir(ws_abs)):
        sub_dir = os.path.join(ws_abs, sub)
        mod_items_p = os.path.join(sub_dir, "items.json")
        if not (os.path.isdir(sub_dir) and os.path.exists(mod_items_p)):
            continue
        with open(mod_items_p, "r", encoding="utf-8") as f:
            mod_raw = json.load(f)
        mod_list = mod_raw["items"] if isinstance(mod_raw, dict) else mod_raw
        updated = 0
        for idx, mit in enumerate(mod_list):
            if mit["id"] in by_id:
                mod_list[idx] = by_id[mit["id"]]
                updated += 1
            else:
                pref = f"{sub}_{mit['id']}"
                if pref in by_id:
                    copied = json.loads(json.dumps(by_id[pref]))
                    copied["id"] = mit["id"]
                    mod_list[idx] = copied
                    updated += 1
        if isinstance(mod_raw, dict):
            mod_raw["items"] = mod_list
            with open(mod_items_p, "w", encoding="utf-8") as f:
                json.dump(mod_raw, f, ensure_ascii=False, indent=2)
        else:
            with open(mod_items_p, "w", encoding="utf-8") as f:
                json.dump(mod_list, f, ensure_ascii=False, indent=2)

        mod_mcp_p = os.path.join(sub_dir, "mcp_import.json")
        if os.path.exists(mod_mcp_p):
            with open(mod_mcp_p, "r", encoding="utf-8") as f:
                mm_raw = json.load(f)
            if isinstance(mm_raw, dict) and "list" in mm_raw:
                mm_raw["list"] = [_to_mcp_record(mit) for mit in mod_list]
                with open(mod_mcp_p, "w", encoding="utf-8") as f:
                    json.dump(mm_raw, f, ensure_ascii=False, indent=2)
        stats["modules"][sub] = (updated, len(mod_list))
    return stats
