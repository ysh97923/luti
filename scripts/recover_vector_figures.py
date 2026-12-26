# -*- coding: utf-8 -*-
"""
Recover missing Word vector figures (w:drawing / v:group / shapes with zero PNG/BMP)
directly from each module's lossless Word-COM vector `merged_source.pdf`.

For every item in `workspaces/<book_id>/full_book_items.json` that has ZERO images
and mentions a figure cue (e.g. 'in the figure', 'following figures', 'diagram shows',
'the solid', 'histogram', 'chart shows', 'number line', etc.):
  1. Locate the exact question anchor (`{orig_qnum}.`) on `item._meta.page` (falling
     back within `item._meta.question_doc` page range).
  2. Bound the question vertically between `y_qstart` and the next question number
     (or `Public Exam Reference` / `A.` options line / `Answer:` / footer).
  3. Collect PDF vector drawings (`page.get_drawings()`) inside that band, filtering
     out page headers/footers, full-width horizontal rules, thin blank answer lines,
     and right-margin empty square checkbox frames.
  4. Also support side-by-side layout (text on left, figure on right inside the same y-band!).
  5. Expand the drawing cluster bbox to absorb adjacent short math labels (`A`, `B`, `C`,
     `5`, `6`, `I.`, `II.`, `30°`, `2x+1`) while excluding long prose sentences.
  6. Rasterize at 3x lossless vector quality into `workspaces/<book_id>/<mod>/figures/vec_<id>.png`,
     inject the image block with logical display width (`w_px / 2.6`, clamped 84–440px, h <= 250px)
     into both `full_book_items.json` and `full_book_mcp_import.json`.

Usage:
  python scripts/recover_vector_figures.py --book 1B_TR [--modules exam_pack,exam] [--dry-run] [--limit 30]
"""
import argparse
import hashlib
import json
import os
import re
import sys
from collections import Counter

import fitz
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CUE_RE = re.compile(
    r"(?:\b("
    r"in the figure|following (?:plane )?figures?|following polygons?|following parallelograms?|"
    r"following statistical|following graphs?|following charts?|following diagrams?|"
    r"following solids?|following tables?|diagram shows|graph shows|chart shows|"
    r"the figure shows|the figure below|shown in the figure|the solid\b|the histogram\b|"
    r"which of the following figures|number line|stem-and-leaf|scatter diagram|"
    r"pie chart|bar chart|broken-line graph|frequency polygon|cumulative frequency"
    r")\b|"
    r"圖中|下圖|附圖|各圖|立體圖|數線|圖案|柱體|角柱|圖\s*\d|圖顯示|所示|多邊形|坐標|折線圖|棒形圖|圓形圖|幹葉圖|散點圖|直方圖|頻數|塗上顏色"
    r")",
    re.I,
)

SHORT_LABEL_RE = re.compile(r"^.{1,22}$")
NEXT_STOP_RE = re.compile(
    r"^(?:Public Exam Reference|Answer:|Solution:|Marking Scheme|\(\d+\s*marks?\)|Multiple-choice Questions|"
    r"Conventional Questions|Short Questions|Long Questions|Section\s+[A-Z]|Level\s+[123]|"
    r"Warm-up Questions|Challenging Questions|End\s*$|©\s*Hong Kong|All-in-one Exam Pack|"
    r"答案\s*[：:]?|題解\s*[：:]?|詳解\s*[：:]?|答錯回饋|參考\s*(?:20\d\d|HKDSE|TSA)|[（(]\s*\d+\s*分\s*[）)]|"
    r"甲部|乙部|丙部|多項選擇題|初階|進階|熱身題|挑戰題|香港教育圖書)",
    re.I,
)


def has_image(it: dict) -> bool:
    def _scan(o):
        if isinstance(o, list):
            return any(_scan(x) for x in o)
        if isinstance(o, dict):
            if o.get("_type") == "image":
                return True
            return any(_scan(v) for v in o.values() if isinstance(v, (list, dict)))
        return False

    ex = it.get("exercise", {})
    return _scan(it.get("content", [])) or _scan(ex.get("stem", [])) or _scan(ex.get("content", [])) or _scan(ex.get("item_list", []))


def item_full_text(it: dict) -> str:
    parts = []
    ex = it.get("exercise", {})
    for arr in (it.get("content", []), ex.get("stem", []), ex.get("content", [])):
        for b in arr:
            for c in b.get("children", []):
                if c.get("text"):
                    parts.append(c["text"])
    for sq in ex.get("item_list", []):
        for b in sq.get("text", []):
            for c in b.get("children", []):
                if c.get("text"):
                    parts.append(c["text"])
    return " ".join(parts)


def _is_answer_checkbox_or_rule(rect: fitz.Rect, page_w: float, page_h: float) -> bool:
    # Header/footer margin chrome
    if rect.y1 < 55 or rect.y0 > page_h - 48:
        return True
    # Giant page frame or full-width decorative separator
    if rect.width > page_w * 0.86 and rect.height < 6:
        return True
    if rect.width > page_w * 0.88 and rect.height > page_h * 0.72:
        return True
    # Ultra-thin horizontal blank write-in lines
    if rect.height <= 1.6 and rect.width > 30:
        return False  # keep lines inside diagrams! We'll filter isolated horizontal rules below
    # Right-margin empty MCQ answer box in Exam Pack (square ~24-40pt near x > 495)
    if rect.x0 > page_w - 95 and 18 <= rect.width <= 46 and 18 <= rect.height <= 46:
        return True
    # Tiny stray dots/ticks
    if rect.width < 1.2 and rect.height < 1.2:
        return True
    # Wide colored header/section banner (e.g. purple `乙部` bar in TSA Pack)
    if rect.width > page_w * 0.55 and rect.height < 28 and rect.height > 4:
        return True
    if rect.width > page_w * 0.75 and rect.height > 18 and rect.y0 < 120:
        return True
    return False


def _is_text_banner(d: dict, r: fitz.Rect, cjk_boxes: list) -> bool:
    """Shaded section bar with CJK text inside (e.g. 綜合題 / 應試訓練 headers)."""
    if d.get("fill") is None or r.height >= 32 or r.width < 60:
        return False
    return any(r.contains(tb) for tb in cjk_boxes)


def _is_thin_rule(d: dict, r: fitz.Rect, is_numline: bool) -> bool:
    if is_numline or r.height > 1.6:
        return False
    if d.get("fill") is None:
        return r.width > 120
    return r.width <= 60


def _is_border_rect(r: fitz.Rect, page_w: float) -> bool:
    """Huge page-region border (boxed worksheet layout) — never part of the figure itself."""
    return r.width > page_w * 0.72 and r.height > 110


def _is_prose_line(t: str) -> bool:
    if NEXT_STOP_RE.match(t) or re.search(r"參考|公開試|考\s*TSA", t):
        return True
    if re.search(r"[\u4e00-\u9fff]", t) or re.search(r"[。？?！!]", t):
        return True
    return len(t) >= 14 and " " in t


def _is_red_ink(d: dict) -> bool:
    """Exclude teacher-edition red ink strokes/fills (answers/annotations in TE PDFs)."""
    for k in ("color", "fill"):
        c = d.get(k)
        if isinstance(c, (tuple, list)) and len(c) >= 3:
            if c[0] > 0.55 and c[1] < 0.35 and c[2] < 0.35:
                return True
    return False


_BADGE_TEXT_RE = re.compile(
    r"(?:\b(?:NF|DSE|EYA|Proof|Non-foundation|New in 3rd edition|Cross-topic|"
    r"Key Points?|Quick Practice|Further Practice|Level\s*\d|HKDSE|HKCEE|"
    r"Exam-type|Challenge|Junior Sec|Bridge|Objectives?|Do you remember|"
    r"Let's try the Further Practice|Condition for|Factorize)\b|~\s*Example)",
    re.I,
)


def _is_badge_box(r: fitz.Rect, lines) -> bool:
    """Exclude Pearson metadata badge frames (NF, DSE, EYA, Proof, Non-foundation, Further Practice, etc.)."""
    if r.height <= 34 and r.width <= 180:
        pad = fitz.Rect(r.x0 - 2, r.y0 - 2, r.x1 + 2, r.y1 + 2)
        for lr, txt in lines:
            if pad.intersects(lr) and _BADGE_TEXT_RE.search(txt):
                return True
    if r.width >= 100 and r.height >= 20:
        for lr, txt in lines:
            if r.intersects(lr) and re.search(
                r"Let's try the Further Practice|Key Points|Objectives?:|Do you remember\?|Condition for|"
                r"Method of factor|Method of tabulation|Solve each inequality separately",
                txt,
                re.I,
            ):
                return True
    return False


def _is_small_checkbox(d: dict, r: fitz.Rect) -> bool:
    """Exclude small square MCQ/Yes-No answer checkboxes (□) — both white-filled and stroke-only."""
    if 6.0 <= r.width <= 26.0 and 6.0 <= r.height <= 26.0 and abs(r.width - r.height) <= 3.5:
        items = d.get("items") or []
        # Pure rectangle / 4-line square (not a complex multi-stroke diagram)
        if len(items) <= 5:
            fill = d.get("fill")
            if fill is None or (isinstance(fill, (tuple, list)) and len(fill) >= 3 and min(fill[:3]) >= 0.90):
                return True
    return False


def _char_boxes(pg: fitz.Page) -> list[tuple[fitz.Rect, str, bool]]:
    boxes = []
    for blk in pg.get_text("rawdict").get("blocks", []):
        if blk.get("type") != 0:
            continue
        for ln in blk.get("lines", []):
            for sp in ln.get("spans", []):
                col = sp.get("color", 0)
                cr, cg, cb_v = (col >> 16) & 255, (col >> 8) & 255, col & 255
                is_red = (cr > 150 and cg < 80 and cb_v < 80)
                for ch in sp.get("chars", []):
                    boxes.append((fitz.Rect(ch["bbox"]), ch.get("c", ""), is_red))
    return boxes


def _is_text_drawing(r: fitz.Rect, lines) -> bool:
    cjk_lines = [lr for lr, t in lines if re.search(r"[\u4e00-\u9fff]", t)]
    if r.width <= 26 and r.height <= 40:
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        if any(lr.x0 - 30 <= cx <= lr.x1 + 30 and lr.y0 - 8 <= cy <= lr.y1 + 8 for lr in cjk_lines):
            return True
    if r.height <= 4.0:
        if any(lr.y0 - 1 <= r.y0 and r.y1 <= lr.y1 + 1 and lr.x0 - 30 <= r.x0 and r.x1 <= lr.x1 + 30 for lr in cjk_lines):
            return True
    return False


def _line_spans_by_y(pg: fitz.Page):
    """Extract clean text lines with bbox (x0, y0, x1, y1, text)."""
    lines = []
    td = pg.get_text("dict")
    for blk in td.get("blocks", []):
        if blk.get("type") != 0:
            continue
        for ln in blk.get("lines", []):
            txt = "".join(sp.get("text", "") for sp in ln.get("spans", [])).strip()
            if not txt:
                continue
            r = fitz.Rect(ln["bbox"])
            lines.append((r, txt))
    lines.sort(key=lambda x: (round(x[0].y0, 1), round(x[0].x0, 1)))
    # Merge standalone question-number token ('1.') with its immediately adjacent stem line on the same y baseline
    # (Word COM PDFs often split '1.\tIn the figure...' into two separate text lines!)
    merged = []
    i = 0
    while i < len(lines):
        r, txt = lines[i]
        if re.match(r"^\d{1,3}\.$", txt) and i + 1 < len(lines):
            nr, ntxt = lines[i + 1]
            if abs(nr.y0 - r.y0) < 5.0 and nr.x0 >= r.x1 - 2 and nr.x0 - r.x1 < 60:
                merged.append((r | nr, f"{txt} {ntxt}"))
                i += 2
                continue
        if i + 1 < len(lines):
            nr, ntxt = lines[i + 1]
            if re.match(r"^\d{1,3}\.$", ntxt) and abs(nr.y0 - r.y0) < 5.0 and nr.x0 < r.x0 and r.x0 - nr.x1 < 60:
                merged.append((r | nr, f"{ntxt} {txt}"))
                i += 2
                continue
        merged.append((r, txt))
        i += 1
    return merged


def _extract_stem_probe(it: dict) -> list[str]:
    # Build probes strictly from the FIRST meaningful stem block (not sub-question boilerplate)
    # and include DISTINCTIVE later words so 'In the figure, the regular octagon...' != '...decagon...'!
    txt = item_full_text(it)
    words = [w for w in re.sub(r"[^a-z0-9]+", " ", txt.lower()).split() if len(w) >= 3]
    probes = []
    if len(words) >= 8:
        probes.append(" ".join(words[:8]))
        probes.append(" ".join(words[3:10]))
    if len(words) >= 6:
        probes.append(" ".join(words[:6]))
    if len(words) >= 4:
        probes.append(" ".join(words[-4:]))
    if len(words) >= 4:
        probes.append(" ".join(words[:4]))
    return probes


def _tokenize_bilingual(s: str) -> list[str]:
    """Extract ASCII words (len>=3) plus CJK 2-char bigrams for English & Chinese matching."""
    toks = [w for w in re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).split() if len(w) >= 3]
    for run in re.findall(r"[\u4e00-\u9fff]{2,}", s or ""):
        for i in range(len(run) - 1):
            toks.append(run[i : i + 2])
    return toks


def find_question_band_on_page(pg: fitz.Page, lines, q_title_num: str, probes: list[str], item_type: str, full_words: list[str] | None = None, tok_set: set[str] | None = None, used_y_starts: list[float] | None = None, orig_qnum=None):
    """
    Find (q_y0, q_y1, stem_max_y1, opt_y0_or_None, start_r) for the question on `pg`.
    Uses high-precision distinctive token matching across the full stem line + next 2 lines
    so sibling questions with identical openings (e.g. Q4 octagon vs Q9 decagon) never collide!
    """
    pw, ph = pg.rect.width, pg.rect.height
    fw_set = set(full_words or [])
    cands = []
    for i, (r, txt) in enumerate(lines):
        if r.y1 < 55 or r.y0 > ph - 48:
            continue
        if used_y_starts and any(abs(r.y0 - uy) < 10.0 for uy in used_y_starts):
            continue
        is_qstart = bool(re.match(r"^\d{1,3}\.\s*", txt)) and r.x0 < 120
        nxt1 = lines[i + 1][1] if i + 1 < len(lines) else ""
        nxt2 = lines[i + 2][1] if i + 2 < len(lines) else ""
        combo_raw = txt + " " + nxt1 + " " + nxt2
        combo = re.sub(r"[^a-z0-9]+", " ", combo_raw.lower())
        cwords = set(_tokenize_bilingual(combo_raw))
        if not fw_set:
            continue
        # Require strong recall OR exact stem-opening match on a question-start line
        # (fixes stacked layouts like '1. In the figure, AOB is a straight line.' where (a)/(b) sit BELOW the figure!)
        overlap = len(fw_set & cwords)
        recall = overlap / max(1, min(len(fw_set), 14))
        norm_ln = re.sub(r"[^a-z0-9]+", " ", txt.lower())
        opening_hit = is_qstart and any(pr and pr in norm_ln for pr in probes if len(pr.split()) >= 4)
        # Also accept exact first-line match using stem's first 4+ tokens (`probes[-1]`)
        first_line_words = set(_tokenize_bilingual(txt))
        fw_head = set(full_words[:8]) if full_words else set()
        head_recall = (len(fw_head & first_line_words) / max(1, len(fw_head))) if fw_head else 0.0
        if recall < 0.55 and not (probes and probes[0] in combo) and not opening_hit and not (is_qstart and head_recall >= 0.65):
            continue
        score = recall * 100.0
        if opening_hit:
            score += 55.0
        elif is_qstart and head_recall >= 0.65:
            score += 45.0
        if probes and probes[0] in combo:
            score += 60.0
        elif len(probes) > 1 and probes[1] in combo:
            score += 45.0
        if is_qstart:
            score += 30.0
            m_n = re.match(r"^(\d{1,3})\.", txt)
            expected = str(orig_qnum) if orig_qnum else (str(q_title_num) if q_title_num else "")
            if m_n and expected:
                if m_n.group(1) == expected:
                    score += 45.0
                elif orig_qnum:
                    score -= 60.0
                else:
                    score -= 22.0
        # Also match raw alphanumeric tokens (includes A', B', P, Q, numbers like 4, -3, 56)
        raw_combo = (txt + " " + nxt1 + " " + nxt2)
        if tok_set:
            t_hit = sum(1 for tk in tok_set if tk in raw_combo)
            score += (t_hit / max(1, len(tok_set))) * 35.0
        # Penalize lines matching far fewer tokens than exact opening
        norm_ln = re.sub(r"[^a-z0-9]+", " ", txt.lower())
        if len(probes) >= 3 and probes[2] in norm_ln:
            score += 20.0
        cands.append((score, i, r, txt))

    if not cands:
        return None
    cands.sort(key=lambda x: (-x[0], x[2].y0))
    best_score, start_i, start_r, start_txt = cands[0]
    if best_score < 95.0:
        return None

    # Walk back 0-1 line if line didn't start with number
    if not re.match(r"^\d{1,3}\.\s*", start_txt) and start_i > 0:
        pr, ptxt = lines[start_i - 1]
        if re.match(r"^\d{1,3}\.\s*", ptxt) and start_r.y0 - pr.y1 < 22 and pr.x0 < 120:
            start_i -= 1
            start_r = pr
            start_txt = ptxt

    # Determine end y: next numbered question, Public Exam Reference, footer, or page bottom
    q_y0 = max(55.0, start_r.y0 - 4.0)
    q_y1 = ph - 50.0
    opt_y0 = None
    stem_max_y1 = start_r.y1
    m_cur = re.match(r"^(\d{1,3})\.", start_txt)
    cur_qn = int(m_cur.group(1)) if m_cur else None

    for j in range(start_i + 1, len(lines)):
        r, txt = lines[j]
        if r.y0 < start_r.y0 - 2:
            continue
        if r.y0 > ph - 48:
            q_y1 = min(q_y1, ph - 48)
            break
        if NEXT_STOP_RE.match(txt):
            q_y1 = min(q_y1, r.y0 - 2.0)
            break
        m_nxt = re.match(r"^(\d{1,3})\.\s+", txt)
        if m_nxt:
            nq = int(m_nxt.group(1))
            if r.x0 < 120 and r.y0 > start_r.y0 + 18 and (cur_qn is None or nq == cur_qn + 1 or nq == 1 or nq > cur_qn):
                q_y1 = min(q_y1, r.y0 - 4.0)
                break
        if opt_y0 is None and item_type in ("single_choice", "multiple_choice") and re.match(r"^A\.\s*", txt) and r.x0 < 140:
            opt_y0 = r.y0 - 2.0
        # Track the last prose stem line BEFORE the drawing (used to clamp clip.y0 cleanly!)
        if opt_y0 is None and r.x0 < 150 and len(txt) > 16 and not re.match(r"^(?:I{1,3}V?|IV)\.?$", txt):
            if r.y0 - stem_max_y1 < 22:
                stem_max_y1 = max(stem_max_y1, r.y1)

    return (q_y0, q_y1, stem_max_y1, opt_y0, start_r, best_score)


def crop_vector_diagram_from_band(pg: fitz.Page, lines, band, out_path: str, is_numline: bool = False) -> dict | None:
    """Cluster PDF vector drawings inside the question band and render at 3x."""
    pw, ph = pg.rect.width, pg.rect.height
    q_y0, q_y1, stem_max_y1, opt_y0, start_r = band
    cjk_boxes = [r for r, t in lines if re.search(r"[\u4e00-\u9fff]", t)]

    # Prefer the figure area between stem and options (stacked layout) when options exist
    # OR side-by-side right column inside [q_y0, q_y1].
    y_lo = q_y0
    y_hi = opt_y0 if (opt_y0 and opt_y0 > q_y0 + 28) else q_y1

    raw_drawings = []
    for d in pg.get_drawings():
        r = fitz.Rect(d["rect"])
        if r.is_empty or _is_answer_checkbox_or_rule(r, pw, ph) or _is_text_banner(d, r, cjk_boxes) or _is_border_rect(r, pw):
            continue
        if _is_red_ink(d) or _is_badge_box(r, lines) or _is_small_checkbox(d, r):
            continue
        # Exclude running-header horizontal divider lines near top of page (y < 95)
        if r.y1 < 95 and r.height < 6 and r.width > pw * 0.35:
            continue
        if r.y1 < y_lo - 4 or r.y0 > y_hi + 4:
            continue
        # Exclude drawings that extend massively outside this question band (page borders / big tables)
        if r.y0 < y_lo - 60 or r.y1 > y_hi + 60:
            continue
        # Exclude full-width blank horizontal write-in line alone (keep axis lines for number-line questions!)
        if _is_thin_rule(d, r, is_numline) or _is_text_drawing(r, lines):
            continue
        raw_drawings.append(r)

    # Also collect any embedded image rects inside this question band (some QB diagrams are inline images missed by XML!)
    if not raw_drawings:
        for img_info in pg.get_images(full=True):
            for ir in pg.get_image_rects(img_info[0]):
                if ir.is_empty or ir.y1 < q_y0 - 4 or ir.y0 > q_y1 + 4:
                    continue
                if ir.width < 28 or ir.height < 22 or ir.height > 440:
                    continue
                # Reject thin wide section banner images (e.g. purple `乙部` / `丙部` bars in TSA Pack)
                if ir.width > pw * 0.50 and ir.height < 38:
                    continue
                raw_drawings.append(ir)
    if not raw_drawings:
        # Retry with full [q_y0, q_y1] (in case figure sits beside options)
        if y_hi != q_y1:
            for d in pg.get_drawings():
                r = fitz.Rect(d["rect"])
                if r.is_empty or _is_answer_checkbox_or_rule(r, pw, ph) or _is_text_banner(d, r, cjk_boxes) or _is_border_rect(r, pw):
                    continue
                if _is_red_ink(d) or _is_badge_box(r, lines) or _is_small_checkbox(d, r):
                    continue
                if r.y1 < 95 and r.height < 6 and r.width > pw * 0.35:
                    continue
                if r.y1 < q_y0 - 4 or r.y0 > q_y1 + 4:
                    continue
                if r.y0 < q_y0 - 60 or r.y1 > q_y1 + 60:
                    continue
                if _is_thin_rule(d, r, is_numline) or _is_text_drawing(r, lines):
                    continue
                raw_drawings.append(r)
            y_hi = q_y1
        if not raw_drawings:
            return None

    # Connected-component expansion: pull in any adjacent/overlapping PDF drawings AND embedded shaded images
    # on the same page so hybrid shaded-body + vector-arrow 3D prisms & polygons are NEVER sliced in half!
    all_page_drawings = []
    for d in pg.get_drawings():
        r = fitz.Rect(d["rect"])
        if r.is_empty or _is_answer_checkbox_or_rule(r, pw, ph) or _is_text_banner(d, r, cjk_boxes) or _is_border_rect(r, pw):
            continue
        if _is_red_ink(d) or _is_badge_box(r, lines) or _is_small_checkbox(d, r):
            continue
        if r.y1 < 95 and r.height < 6 and r.width > pw * 0.35:
            continue
        if _is_thin_rule(d, r, is_numline) or _is_text_drawing(r, lines):
            continue
        all_page_drawings.append(r)
    for img_info in pg.get_images(full=True):
        for ir in pg.get_image_rects(img_info[0]):
            if ir.is_empty or ir.y1 < 52 or ir.y0 > ph - 46:
                continue
            if ir.width < 20 or ir.height < 18 or ir.height > 420:
                continue
            if ir.width > pw * 0.50 and ir.height < 38:
                continue
            all_page_drawings.append(ir)

    # Cluster raw_drawings into connected components (gap=10pt) so stray badges/checkboxes/rules
    # NEVER bridge across whitespace to swallow stem prose or options!
    comps: list[tuple[fitz.Rect, int]] = []
    for r in raw_drawings:
        comps.append((fitz.Rect(r), 1))
    merged_any = True
    while merged_any:
        merged_any = False
        new_comps: list[tuple[fitz.Rect, int]] = []
        for rect_c, cnt_c in comps:
            hit_idx = None
            grow_c = fitz.Rect(rect_c.x0 - 10.0, rect_c.y0 - 10.0, rect_c.x1 + 10.0, rect_c.y1 + 10.0)
            for idx_n, (nr, ncnt) in enumerate(new_comps):
                if grow_c.intersects(nr):
                    hit_idx = idx_n
                    break
            if hit_idx is None:
                new_comps.append((rect_c, cnt_c))
            else:
                nr, ncnt = new_comps[hit_idx]
                new_comps[hit_idx] = (nr | rect_c, ncnt + cnt_c)
                merged_any = True
        comps = new_comps

    # Score each component: prefer rich multi-stroke diagram components, skip isolated tiny boxes or wide prose frames
    valid_comps = []
    for rc, cnt in comps:
        if rc.width < 22 or rc.height < (4 if is_numline else 18):
            continue
        if rc.height > 440:
            continue
        # Reject single-rectangle empty boxes (e.g. stray answer box or badge frame)
        if cnt == 1 and rc.width < 60 and rc.height < 60:
            continue
        # Reject components whose interior contains long prose banners (Key Points / Solution / Hint)
        box_txt = pg.get_textbox(rc).strip()
        if box_txt and re.search(r"Key Points|Further Practice|Objectives?:|Do you remember|Suggested solutions", box_txt, re.I):
            continue
        valid_comps.append((rc, cnt))
    if not valid_comps:
        return None
    # Pick best component (multi-stroke count + area, preferring genuine diagrams over isolated single rules)
    valid_comps.sort(key=lambda x: (min(x[1], 40) * 150.0 + x[0].width * x[0].height), reverse=True)
    u = fitz.Rect(valid_comps[0][0])

    # Iteratively grow `u` to absorb directly connected strokes & shaded bodies (within 7pt)
    for _ in range(6):
        grow = fitz.Rect(u.x0 - 7.0, u.y0 - 7.0, u.x1 + 7.0, u.y1 + 7.0)
        added = False
        for r in all_page_drawings:
            if u.contains(r):
                continue
            if grow.intersects(r):
                cand = fitz.Rect(u) | r
                # Don't explode vertically past 360pt or invade header/footer
                if cand.height <= 360 and cand.y0 >= 52 and cand.y1 <= ph - 46:
                    u = cand
                    added = True
        if not added:
            break

    # Reject trivial tiny shapes (e.g. a single bullet/checkbox/angle mark) or huge full-page noise
    min_h = 4 if is_numline else 18
    if u.width < 22 or u.height < min_h:
        return None
    if u.height > 440:
        return None
    # Reject lone horizontal rule / underline (except number lines)
    if not is_numline and u.height < 6 and u.width > 60:
        return None
    # Reject isolated single right-side empty box
    if u.x0 > pw - 110 and u.width < 55 and u.height < 55:
        return None

    # Absorb adjacent short diagram labels (A, B, C, D, 5, 6, I., II., III., 30°, 2x+1, axis ticks)
    # STRICTLY EXCLUDING prose sentences, sub-question labels `(a)/(b)` with prose, and option lines
    y_expand = 22 if is_numline else 16
    expand = fitz.Rect(u.x0 - 20, u.y0 - y_expand, u.x1 + 20, u.y1 + y_expand)
    for r, txt in lines:
        if r.y1 < 52 or r.y0 > ph - 46:
            continue
        if not expand.intersects(r):
            continue
        t_strip = txt.strip()
        if re.search(r"[\u4e00-\u9fff]", t_strip) or NEXT_STOP_RE.match(t_strip):
            continue
        # Never swallow question number line, MC options, or Chinese/English prose sentences
        if r.y0 <= start_r.y0 + 2 and len(t_strip) > 12:
            continue
        if re.match(r"^(?:[A-D]\.\s+\S|\d{1,3}\.\s+\S{3,}|\([a-d]\)\s+\S{4,}|\([ivx]+\)\s+\S{4,}|Public Exam|Answer:|Solution:|\(\d+\s*marks?\)|答案|題解|參考|課堂練習|課本練習|小測試|應試訓練)", t_strip, re.I):
            continue
        if re.search(r"[。？?!]|求該|求每|求以下|下列|以下哪|為每|試解釋|答案以|的體積為|面積為|點子所組成", t_strip):
            continue
        # Accept short labels, Roman numerals (`I.`, `II.`, `III.`, `IV.`), dimensions, axis titles
        if re.match(r"^(?:I{1,3}V?|IV)\.?$", t_strip) or (len(t_strip) <= 18 and not re.search(r"[.?!]$", t_strip)):
            u |= r

    if not is_numline and u.height < 8:
        return None

    # Clamp tightly to valid page content bounds + clean white pad
    # Only enforce stem_max_y1 floor when the drawing actually sits BELOW the stem (never slice side-by-side or expanded prisms!)
    pad = 7.0
    y0_floor = 50.0
    if u.y0 >= stem_max_y1 - 2.0:
        y0_floor = max(y0_floor, stem_max_y1 + 0.5)
    clip = fitz.Rect(
        max(12.0, u.x0 - pad),
        max(y0_floor, u.y0 - pad),
        min(pw - 12.0, u.x1 + pad),
        min(ph - 44.0, u.y1 + pad),
    )
    if opt_y0 and u.y1 < opt_y0 + 4:
        clip.y1 = min(clip.y1, opt_y0 - 1.0)
    if q_y1 < ph - 60:
        clip.y1 = min(clip.y1, max(q_y1 - 1.0, u.y1 + 1.0))
    if u.height < 8 and not is_numline:
        for r, txt in lines:
            if r.intersects(u) and _is_prose_line(txt.strip()):
                return None
    for r, txt in lines:
        if not clip.intersects(r) or r.intersects(u) or not _is_prose_line(txt.strip()):
            continue
        if r.y1 <= u.y0 + 1:
            clip.y0 = max(clip.y0, min(r.y1 + 1.0, u.y0 - 1.0))
        elif r.y0 >= u.y1 - 1:
            clip.y1 = min(clip.y1, max(r.y0 - 1.0, u.y1 + 1.0))
        elif r.x1 <= u.x0 + 1:
            clip.x0 = max(clip.x0, min(r.x1 + 1.0, u.x0 - 1.0))
        elif r.x0 >= u.x1 - 1:
            clip.x1 = min(clip.x1, max(r.x0 - 1.0, u.x1 + 1.0))
    if clip.width < 28 or clip.height < (14 if is_numline else 22):
        return None

    keep = fitz.Rect(u.x0 - 2.0, u.y0 - 2.0, u.x1 + 2.0, u.y1 + 2.0)
    erase = []
    for cb, ch, is_red in _char_boxes(pg):
        if cb.is_empty or not clip.intersects(cb):
            continue
        if is_red:
            erase.append(cb)
            continue
        if keep.intersects(cb):
            if re.match(r"[\u4e00-\u9fff]", ch) and not any(r.intersects(cb) for r in all_page_drawings):
                erase.append(cb)
            continue
        erase.append(cb)

    # Render 3x lossless vector crop
    scale = 3.0
    pix = pg.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=clip, alpha=False)
    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    if erase:
        dr = ImageDraw.Draw(im)
        for cb in erase:
            dr.rectangle(
                [
                    (cb.x0 - clip.x0 - 0.6) * scale,
                    (cb.y0 - clip.y0 - 0.6) * scale,
                    (cb.x1 - clip.x0 + 0.6) * scale,
                    (cb.y1 - clip.y0 + 0.6) * scale,
                ],
                fill=(255, 255, 255),
            )

    # Reject blank / near-blank white crops (> 99.6% pure white)
    import numpy as np
    arr = np.asarray(im)
    non_white = float(np.mean(np.min(arr, axis=2) < 230))
    if non_white < 0.004:
        return None

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    im.save(out_path, "PNG", optimize=True)

    # Logical CSS display width (vector 3x: width / 2.6, clamped 84–440px, h <= 250px)
    nw, nh = im.size
    w_disp = nw / 2.6
    h_disp = nh / 2.6
    if h_disp > 250.0:
        r_h = 250.0 / h_disp
        w_disp *= r_h
        h_disp = 250.0
    w_disp = max(84.0, min(440.0, w_disp))
    return {"file": os.path.basename(out_path), "width": f"{int(round(w_disp))}px", "size": [nw, nh], "non_white": round(non_white, 4)}


def inject_figure_block(it: dict, src_url: str, width_css: str):
    """Attach recovered vector figure block to item's content (multi-part) or item_list[0].text."""
    ikey = hashlib.md5(f"{it['id']}_{src_url}".encode("utf-8")).hexdigest()[:10]
    caption = os.path.basename(src_url)
    blk = {
        "_key": f"{ikey}-blk",
        "_type": "block",
        "style": "normal",
        "children": [
            {
                "_type": "image",
                "_key": ikey,
                "src": src_url,
                "asset": None,
                "status": "success",
                "caption": caption,
                "styles": {
                    "display": "block",
                    "alignment": "center",
                    "verticalAlign": "baseline",
                    "width": width_css,
                    "height": "auto",
                },
                "display": "block",
                "alignment": "center",
                "width": width_css,
                "height": "auto",
            }
        ],
        "markDefs": [],
    }
    sq_list = it.get("exercise", {}).get("item_list", [])
    if it.get("type") in ("single_choice", "multiple_choice") and sq_list:
        sq_list[0].setdefault("text", []).append(blk)
    else:
        # Place on shared background content so multi-part (a)/(b) questions display it once on top
        it.setdefault("content", []).append(blk)


def make_verify_gallery(samples: list[tuple[str, str]], out_path: str):
    if not samples:
        return
    cols = 4
    cw, ch = 360, 220
    rows = (len(samples) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * cw, rows * ch), (242, 245, 250))
    draw = ImageDraw.Draw(canvas)
    for i, (label, fp) in enumerate(samples):
        r, c = divmod(i, cols)
        x0, y0 = c * cw, r * ch
        draw.rectangle([x0, y0, x0 + cw - 2, y0 + ch - 2], fill=(255, 255, 255), outline=(190, 200, 215))
        im = Image.open(fp).convert("RGB")
        im.thumbnail((cw - 20, ch - 38))
        canvas.paste(im, (x0 + (cw - im.width) // 2, y0 + 8 + (ch - 38 - im.height) // 2))
        draw.text((x0 + 8, y0 + ch - 24), label[:46], fill=(30, 41, 59))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    canvas.save(out_path)
    print(f"[GALLERY] Saved {len(samples)} previews -> {out_path}", flush=True)


ANS_VEC_FLAG = "ANS_VECTOR_CHECK"
NUMLINE_LABEL = "解的圖示"
_ANS_SKIP_RE = re.compile(r"[<>≤≥=∴]|解的圖示|題解|答案|[\u4e00-\u9fff]{2,}|[。？?!]|^\s*[（(][a-zA-Z0-9]{1,4}[）)]")


def _sol_pages(m: dict, n_pages: int) -> list[int]:
    for key in ("analysis_doc", "answer_doc"):
        d = m.get(key) or {}
        if d.get("start_page"):
            lo = int(d["start_page"])
            hi = int(d.get("end_page") or lo)
            return [p for p in range(lo, hi + 1) if 1 <= p <= n_pages]
    p = int(m.get("answer_page") or 0)
    return [p] if 1 <= p <= n_pages else []


def _sol_drawings(pg: fitz.Page) -> list[fitz.Rect]:
    pw, ph = pg.rect.width, pg.rect.height
    out = []
    for d in pg.get_drawings():
        r = fitz.Rect(d["rect"])
        r = fitz.Rect(r.x0 - 0.2, r.y0 - 0.2, r.x1 + 0.2, r.y1 + 0.2)
        if r.y1 < 52 or r.y0 > ph - 46:
            continue
        if r.width > pw * 0.86 and r.height < 6:
            continue
        if r.width > pw * 0.88 and r.height > ph * 0.72:
            continue
        out.append(r)
    for info in pg.get_images(full=True):
        for ir in pg.get_image_rects(info[0]):
            if ir.is_empty or ir.width < 12 or ir.height < 8:
                continue
            if ir.y1 < 52 or ir.y0 > ph - 46:
                continue
            if ir.width > pw * 0.88 and ir.height > ph * 0.72:
                continue
            out.append(fitz.Rect(ir.x0 - 0.2, ir.y0 - 0.2, ir.x1 + 0.2, ir.y1 + 0.2))
    return out


def _union(a: fitz.Rect, b: fitz.Rect) -> fitz.Rect:
    return fitz.Rect(min(a.x0, b.x0), min(a.y0, b.y0), max(a.x1, b.x1), max(a.y1, b.y1))


def _near(a: fitz.Rect, b: fitz.Rect, gap: float) -> bool:
    return a.x0 - gap <= b.x1 and b.x0 <= a.x1 + gap and a.y0 - gap <= b.y1 and b.y0 <= a.y1 + gap


def _merge_rects(rects: list[fitz.Rect], gap: float = 8.0) -> list[fitz.Rect]:
    groups: list[fitz.Rect] = []
    for r in sorted(rects, key=lambda x: (x.y0, x.x0)):
        hit = next((i for i, g in enumerate(groups) if _near(g, r, gap)), None)
        if hit is None:
            groups.append(fitz.Rect(r))
        else:
            groups[hit] = _union(groups[hit], r)
    merged = True
    while merged:
        merged = False
        out: list[fitz.Rect] = []
        for g in groups:
            hit = next((i for i, o in enumerate(out) if _near(o, g, gap)), None)
            if hit is None:
                out.append(fitz.Rect(g))
            else:
                out[hit] = _union(out[hit], g)
                merged = True
        groups = out
    return groups


def _absorb_labels(u: fitz.Rect, lines, dx: float = 40.0, dy: float = 4.0, span: tuple[float, float] | None = None) -> fitz.Rect:
    v = fitz.Rect(u)
    zone = fitz.Rect(u.x0 - dx, u.y0 - dy, u.x1 + dx, u.y1 + dy)
    for r, txt in lines:
        t = txt.strip()
        if not t or len(t) > 12 or _ANS_SKIP_RE.search(t):
            continue
        if span is not None and (r.y0 < span[0] or r.y1 > span[1]):
            continue
        if zone.intersects(r):
            v = _union(v, r)
    return v


def _render_answer_crop(pg: fitz.Page, clip: fitz.Rect, out_path: str) -> dict | None:
    import numpy as np
    clip = fitz.Rect(
        max(0.0, clip.x0 - 4.0),
        max(0.0, clip.y0 - 4.0),
        min(pg.rect.width, clip.x1 + 4.0),
        min(pg.rect.height, clip.y1 + 4.0),
    )
    if clip.width < 24 or clip.height < 10:
        return None
    pix = pg.get_pixmap(matrix=fitz.Matrix(3.0, 3.0), clip=clip, alpha=False)
    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    arr = np.asarray(im)
    non_white = float(np.mean(np.min(arr, axis=2) < 230))
    if non_white < 0.004:
        return None
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    im.save(out_path, "PNG", optimize=True)
    nw, nh = im.size
    w_disp = nw / 2.6
    h_disp = nh / 2.6
    if h_disp > 250.0:
        w_disp *= 250.0 / h_disp
        h_disp = 250.0
    w_disp = max(84.0, min(440.0, w_disp))
    return {"file": os.path.basename(out_path), "width": f"{int(round(w_disp))}px", "size": [nw, nh], "non_white": round(non_white, 4)}


def _sol_start(doc, pages: list[int], qn: str, full_words: list[str]):
    fw = set(full_words)
    head = set(full_words[:6])
    hdr = None
    cands = []
    for pno in pages:
        pg = doc[pno - 1]
        lines = _line_spans_by_y(pg)
        for r, t in lines:
            if hdr is None and r.x0 < 120 and re.match(r"^答案\s*[：:]?$", t.strip()):
                hdr = (pno, r.y0)
            if r.x0 >= 120 or not re.match(rf"^{re.escape(str(qn))}\.(\s|$)", t):
                continue
            near = set(_tokenize_bilingual(" ".join(tt for rr, tt in lines if r.y0 - 4 <= rr.y0 <= r.y0 + 24)))
            s_head = len(head & near) / max(1, len(head))
            body = " ".join(tt for rr, tt in lines if r.y0 - 14 <= rr.y0 <= r.y0 + 60)
            s_body = len(fw & set(_tokenize_bilingual(body))) / max(1, min(len(fw), 14))
            cands.append((2.0 * s_head + s_body, pno, r.y0))
    if hdr is not None:
        after = [c for c in cands if (c[1], c[2]) > hdr]
        if after:
            best = max(after, key=lambda c: c[0])
            if best[0] >= 0.25:
                return best[1], best[2] - 2.0
            return after[0][1], after[0][2] - 2.0
    best = max(cands, key=lambda c: c[0], default=None)
    if best is None or best[0] < 0.25:
        return None
    return best[1], best[2] - 2.0


def _sol_segments(doc, pages: list[int], qn: str, it: dict, probes, full_words, tok_set):
    start = _sol_start(doc, pages, qn, list(full_words or []))
    if start is None:
        return []
    segs = []
    pno, y_top = start
    for _ in range(3):
        if pno > len(doc):
            break
        pg = doc[pno - 1]
        lines = _line_spans_by_y(pg)
        y_end = pg.rect.height - 46.0
        ended = False
        for r, txt in lines:
            if r.y0 <= y_top + 2:
                continue
            mq = re.match(r"^(\d{1,3})\.(\s|$)", txt)
            if mq and r.x0 < 120 and int(mq.group(1)) != int(qn):
                y_end = r.y0 - 2.0
                ended = True
                break
        segs.append((pg, lines, y_top, y_end))
        if ended:
            break
        pno += 1
        y_top = 50.0
    return segs


def _answer_region(segs):
    for pg, lines, y_top, y_end in segs:
        for r, txt in lines:
            if y_top <= r.y0 <= y_end and re.match(r"^答案", txt.strip()):
                ry1 = y_end
                for r2, t2 in lines:
                    if r.y1 < r2.y0 <= y_end and re.match(r"^題解", t2.strip()):
                        ry1 = r2.y0
                        break
                return pg, lines, r.y1, ry1
    return None


def _answer_crops(doc, it: dict, qn: str, parts: list[str], pages: list[int], probes, full_words, tok_set):
    segs = _sol_segments(doc, pages, qn, it, probes, full_words, tok_set)
    if not segs:
        return [], "NO_SOL_BAND"
    numline = NUMLINE_LABEL in json.dumps(it.get("exercise", {}), ensure_ascii=False)
    pg, lines, ry0, ry1 = _answer_region(segs) or segs[0]
    rects = [r for r in _sol_drawings(pg) if r.y0 >= ry0 - 4 and r.y1 <= ry1 + 4]
    marks = []
    for r2, t2 in lines:
        mm = re.match(r"^[（(]([a-z])[）)]", t2.strip())
        if mm and r2.x0 < 120 and ry0 - 2 <= r2.y0 <= ry1:
            marks.append((mm.group(1), r2.y0))
    marks.sort(key=lambda x: x[1])
    if parts != [""] and all(any(lb == p for lb, _ in marks) for p in parts):
        out = []
        for p in parts:
            y_a = next(y for lb, y in marks if lb == p)
            later = [y for _, y in marks if y > y_a + 1]
            y_b = min(later) if later else ry1
            sub = [r for r in rects if y_a - 2 <= (r.y0 + r.y1) / 2 < y_b - 2]
            cl = _merge_rects(sub, gap=8.0)
            cl = [c for c in cl if c.width >= 12]
            if not cl:
                out.append((p, None, None, "NO_PART_DRAWING"))
                continue
            u = cl[0]
            for c in cl[1:]:
                u = _union(u, c)
            span = (y_a - 2, y_b - 2)
            if u.height > 300.0:
                out.append((p, None, None, "TOO_TALL"))
            elif numline:
                out.append((p, pg, _absorb_labels(u, lines, 0.0, 0.0, span), ""))
            else:
                out.append((p, pg, _absorb_labels(u, lines, span=span), ""))
        return out, ""
    cls = sorted(
        [c for c in _merge_rects(rects, gap=8.0) if c.width >= 12],
        key=lambda r: r.y0,
    )
    groups = cls
    if parts == [""]:
        if cls:
            u = fitz.Rect(cls[0])
            for c in cls[1:]:
                u = _union(u, c)
            groups = [u]
    elif not numline:
        for gap in (8.0, 12.0, 20.0, 30.0, 40.0, 60.0):
            groups = []
            for c in cls:
                if groups and c.y0 - groups[-1].y1 <= gap:
                    groups[-1] = _union(groups[-1], c)
                else:
                    groups.append(fitz.Rect(c))
            if len(groups) == len(parts):
                break
    if not groups:
        return [], "NO_ANSWER_DRAWING"
    if len(groups) < len(parts):
        return [], f"GROUPS={len(groups)}_PARTS={len(parts)}"
    out = []
    for k, part in enumerate(parts):
        g = groups[k]
        if g.height > 260.0:
            out.append((part, None, None, "TOO_TALL"))
        elif numline:
            out.append((part, pg, _absorb_labels(g, lines, 0.0, 0.0), ""))
        else:
            out.append((part, pg, _absorb_labels(g, lines), ""))
    return out, ""


def _image_block(ikey: str, src_url: str, width_css: str) -> dict:
    return {
        "_key": f"{ikey}-blk",
        "_type": "block",
        "style": "normal",
        "children": [
            {
                "_type": "image",
                "_key": ikey,
                "src": src_url,
                "asset": None,
                "status": "success",
                "caption": os.path.basename(src_url),
                "styles": {
                    "display": "block",
                    "alignment": "center",
                    "verticalAlign": "baseline",
                    "width": width_css,
                    "height": "auto",
                },
                "display": "block",
                "alignment": "center",
                "width": width_css,
                "height": "auto",
            }
        ],
        "markDefs": [],
    }


def inject_answer_block(sq: dict, src_url: str, width_css: str, key: str):
    ikey = hashlib.md5(f"{key}_{src_url}".encode("utf-8")).hexdigest()[:10]
    sq.setdefault("answer", []).append(_image_block(ikey, src_url, width_css))


def _save_items(full: dict, items: list, full_path: str, mcp_path: str):
    with open(full_path, "w", encoding="utf-8") as f:
        json.dump(full, f, ensure_ascii=False, indent=2)
    mcp = {
        "schema_target": "weixue-question-bank-线上 / question_import_submit",
        "subject": full.get("subject", {"id": 9, "name": "必修数学"}),
        "chapter_version": full.get("chapter_version"),
        "chapter_tree": full.get("chapter_tree"),
        "summary": {
            "total_items": len(items),
            "total_sub_questions": sum(len(x["exercise"]["item_list"]) for x in items),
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
            for it in items
        ],
    }
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump(mcp, f, ensure_ascii=False, indent=2)
    print(f"[SAVED] Updated {full_path} & {mcp_path}", flush=True)


def _pt_text(pt) -> str:
    if isinstance(pt, str):
        return pt
    if isinstance(pt, list):
        return "".join(_pt_text(b) for b in pt)
    if isinstance(pt, dict):
        if pt.get("_type") == "latexFormula":
            return pt.get("latex", "")
        if "children" in pt:
            return "".join(_pt_text(c) for c in pt["children"])
        return pt.get("text", "")
    return ""


def _pt_has_image(pt) -> bool:
    if isinstance(pt, list):
        return any(_pt_has_image(x) for x in pt)
    if isinstance(pt, dict):
        if pt.get("_type") == "image":
            return True
        return any(_pt_has_image(v) for v in pt.values() if isinstance(v, (dict, list)))
    return False


_OPT_LETTER_RE = re.compile(r"^([A-D])\s*[.．]\s*$")


def _option_letter_rects(lines, y_lo: float, y_hi: float) -> dict:
    out = {}
    for r, txt in lines:
        if r.y0 < y_lo or r.y0 > y_hi:
            continue
        mm = _OPT_LETTER_RE.match(txt.strip())
        if mm and mm.group(1) not in out:
            out[mm.group(1)] = fitz.Rect(r)
    return out


def _option_regions(pg, letters: dict, band) -> dict:
    q_y1 = band[1]
    items_sorted = sorted(letters.items(), key=lambda kv: (kv[1].y0, kv[1].x0))
    rows = []
    for lbl, r in items_sorted:
        if rows and abs(r.y0 - rows[-1][0][1].y0) <= 14:
            rows[-1].append((lbl, r))
        else:
            rows.append([(lbl, r)])
    regions = {}
    for ri, row in enumerate(rows):
        row_y1 = rows[ri + 1][0][1].y0 - 4 if ri + 1 < len(rows) else q_y1 + 4
        row_sorted = sorted(row, key=lambda kv: kv[1].x0)
        for ci, (lbl, r) in enumerate(row_sorted):
            x0 = r.x1 + 2
            x1 = row_sorted[ci + 1][1].x0 - 4 if ci + 1 < len(row_sorted) else pg.rect.width - 36
            y0 = r.y0 - 4
            y1 = row_y1
            if x1 - x0 >= 24 and y1 - y0 >= 16:
                regions[lbl] = fitz.Rect(x0, y0, x1, y1)
    return regions


def _crop_option_region(pg, region: fitz.Rect, out_path: str, lines=None):
    pw, ph = pg.rect.width, pg.rect.height
    rects = []
    for d in pg.get_drawings():
        r = fitz.Rect(d["rect"])
        if r.is_empty or _is_answer_checkbox_or_rule(r, pw, ph) or _is_border_rect(r, pw):
            continue
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        if region.x0 - 6 <= cx <= region.x1 + 6 and region.y0 - 6 <= cy <= region.y1 + 6:
            rects.append(r)
    for info in pg.get_images(full=True):
        for ir in pg.get_image_rects(info[0]):
            if ir.is_empty or ir.width < 16 or ir.height < 12:
                continue
            cx, cy = (ir.x0 + ir.x1) / 2, (ir.y0 + ir.y1) / 2
            if region.x0 - 6 <= cx <= region.x1 + 6 and region.y0 - 6 <= cy <= region.y1 + 6:
                rects.append(fitz.Rect(ir))
    if not rects:
        return None
    u = fitz.Rect(rects[0])
    for r in rects[1:]:
        u = _union(u, r)
    clip = fitz.Rect(
        max(region.x0 - 2, u.x0 - 8),
        max(region.y0 - 2, u.y0 - 8),
        min(region.x1 + 2, u.x1 + 8),
        min(region.y1 + 2, u.y1 + 8),
    )
    if lines:
        for r, txt in lines:
            if not clip.intersects(r) or u.intersects(r):
                continue
            t = txt.strip()
            if not t or not (re.search(r"[\u4e00-\u9fff]", t) or len(t) > 16):
                continue
            if r.y1 <= u.y0 + 1:
                clip.y0 = max(clip.y0, min(r.y1 + 1.0, u.y0 - 1.0))
            elif r.y0 >= u.y1 - 1:
                clip.y1 = min(clip.y1, max(r.y0 - 1.0, u.y1 + 1.0))
    if clip.width < 24 or clip.height < 12 or not u.intersects(clip):
        return None
    return _render_answer_crop(pg, clip, out_path)


def run_option_mode(args, ws_dir: str, full: dict, items: list, full_path: str, mcp_path: str):
    mod_filter = {x.strip() for x in args.modules.split(",") if x.strip()}
    pdfs = {}

    def get_pdf(mod_key: str):
        if mod_key not in pdfs:
            pp = os.path.join(ws_dir, mod_key, "merged_source.pdf")
            pdfs[mod_key] = fitz.open(pp) if os.path.exists(pp) else None
        return pdfs[mod_key]

    lines_cache = {}

    def get_lines(mod_key: str, pno: int):
        k = (mod_key, pno)
        if k not in lines_cache:
            doc = get_pdf(mod_key)
            lines_cache[k] = _line_spans_by_y(doc[pno - 1]) if doc and 1 <= pno <= len(doc) else []
        return lines_cache[k]

    recovered = Counter()
    missed = Counter()
    report = []
    gallery = []
    processed = 0
    for it in items:
        m = it["_meta"]
        pb_parts = m.get("page_base", "").strip("/").split("/")
        mod_key = pb_parts[2] if len(pb_parts) >= 4 else ""
        if mod_filter and mod_key not in mod_filter:
            continue
        targets = []  # (sq, oi, letter)
        for sq in it["exercise"].get("item_list", []):
            for oi, opt in enumerate(sq.get("options") or []):
                if oi >= 4:
                    continue
                if (
                    not _pt_text(opt.get("text", [])).strip()
                    and not _pt_text(opt.get("text_json", [])).strip()
                    and not _pt_has_image(opt.get("text", []))
                    and not _pt_has_image(opt.get("text_json", []))
                ):
                    targets.append((sq, oi, "ABCD"[oi]))
        if not targets:
            continue
        if args.limit and processed >= args.limit:
            break
        processed += 1
        doc = get_pdf(mod_key)
        if not doc:
            missed[mod_key] += len(targets)
            report.append(f"{it['id']}\t{mod_key}\t-\tNO_PDF")
            continue
        raw_txt = item_full_text(it)
        probes = _extract_stem_probe(it)
        full_words = _tokenize_bilingual(raw_txt)[:28]
        tok_set = set(re.findall(r"\b(?:[A-Z]'+|[A-Z]{2,4}|[-]?\d+(?:\.\d+)?)\b", raw_txt))
        qdoc = m.get("question_doc") or {}
        p_main = int(m.get("page") or 0)
        p_lo = int(qdoc.get("start_page") or p_main)
        p_hi = int(qdoc.get("end_page") or p_main)
        all_pages = [p_main] + [p for p in range(p_lo, p_hi + 1) if p != p_main and 1 <= p <= len(doc)]
        cands = []
        for pno in all_pages:
            pg = doc[pno - 1]
            band = find_question_band_on_page(
                pg, get_lines(mod_key, pno), str(m.get("qnum")), probes, it.get("type", ""),
                full_words=full_words, tok_set=tok_set, orig_qnum=m.get("orig_qnum"),
            )
            if band:
                cands.append(((round(band[5], 2), 1 if pno == p_main else 0), pno, band[:5]))
        cands.sort(key=lambda c: c[0], reverse=True)
        need = {t[2] for t in targets}
        done_item = False
        last_why = "NO_BAND"
        for _kc, pno, band5 in cands:
            pg = doc[pno - 1]
            lines = get_lines(mod_key, pno)
            letters = _option_letter_rects(lines, band5[4].y0 + 8, band5[1] + 20)
            if not need.issubset(set(letters)):
                last_why = "NO_LETTER_LINES"
                continue
            regions = _option_regions(pg, letters, band5)
            if not need.issubset(set(regions)):
                last_why = "NO_REGIONS"
                continue
            results = {}
            fail_letter = None
            for _sq, oi, letter in targets:
                out_path = os.path.join(ws_dir, mod_key, "figures", f"opt_{it['id']}_{letter}.png")
                res = _crop_option_region(pg, regions[letter], out_path, lines)
                if res is None:
                    fail_letter = letter
                    break
                results[oi] = (letter, res, out_path)
            if fail_letter:
                last_why = f"CROP_FAIL:{fail_letter}"
                continue
            for sq, oi, letter in targets:
                _letter, res, out_path = results[oi]
                src_url = f"/workspaces/{args.book}/{mod_key}/figures/{res['file']}"
                if not args.dry_run:
                    opt = sq["options"][oi]
                    ikey = hashlib.md5(f"{it['id']}_{letter}_{src_url}".encode("utf-8")).hexdigest()[:10]
                    blk = _image_block(ikey, src_url, res["width"])
                    opt.setdefault("text", []).append(blk)
                    opt.setdefault("text_json", []).append(json.loads(json.dumps(blk)))
                recovered[mod_key] += 1
                if args.gallery and len(gallery) < 80:
                    gallery.append((f"{it['id'][-14:]} opt{letter}", out_path))
            if not args.dry_run:
                m["page"] = pno
            done_item = True
            break
        if not done_item:
            missed[mod_key] += len(targets)
            report.append(f"{it['id']}\t{mod_key}\t-\t{last_why}")

    for d in pdfs.values():
        if d:
            d.close()
    print(f"[RESULT] options processed_items={processed} recovered={sum(recovered.values())} missed={sum(missed.values())}", flush=True)
    for mod in sorted(set(recovered) | set(missed)):
        print(f"  {mod:18s}: recovered={recovered[mod]:4d} | missed={missed[mod]:4d}", flush=True)
    rep_path = os.path.join(ws_dir, "option_recovery_report.txt")
    with open(rep_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report) + ("\n" if report else ""))
    print(f"[REPORT] {len(report)} unresolved lines -> {rep_path}", flush=True)
    if args.gallery:
        make_verify_gallery(gallery, args.gallery)
    if not args.dry_run and sum(recovered.values()) > 0:
        _save_items(full, items, full_path, mcp_path)


def run_answer_mode(args, ws_dir: str, full: dict, items: list, full_path: str, mcp_path: str):
    mod_filter = {x.strip() for x in args.modules.split(",") if x.strip()}
    pdfs = {}

    def get_pdf(mod_key: str):
        if mod_key not in pdfs:
            pp = os.path.join(ws_dir, mod_key, "merged_source.pdf")
            pdfs[mod_key] = fitz.open(pp) if os.path.exists(pp) else None
        return pdfs[mod_key]

    recovered = Counter()
    missed = Counter()
    report = []
    gallery = []
    processed = 0
    for it in items:
        m = it["_meta"]
        if ANS_VEC_FLAG not in (m.get("flags") or []):
            continue
        pb_parts = m.get("page_base", "").strip("/").split("/")
        mod_key = pb_parts[2] if len(pb_parts) >= 4 else ""
        if mod_filter and mod_key not in mod_filter:
            continue
        if args.limit and processed >= args.limit:
            break
        processed += 1
        parts_needed = m.get("ans_vec_parts") or [""]
        doc = get_pdf(mod_key)
        if not doc:
            missed[mod_key] += len(parts_needed)
            report.append(f"{it['id']}\t{mod_key}\t-\tNO_PDF")
            continue
        qn = str(m.get("orig_qnum") or m.get("qnum"))
        raw_txt = item_full_text(it)
        probes = _extract_stem_probe(it)
        full_words = _tokenize_bilingual(raw_txt)[:28]
        tok_set = set(re.findall(r"\b(?:[A-Z]'+|[A-Z]{2,4}|[-]?\d+(?:\.\d+)?)\b", raw_txt))
        crops, why = _answer_crops(doc, it, qn, parts_needed, _sol_pages(m, len(doc)), probes, full_words, tok_set)
        if not crops:
            missed[mod_key] += len(parts_needed)
            report.append(f"{it['id']}\t{mod_key}\t-\t{why}")
            continue
        done = []
        stem_labels = m.get("stem_labels") or []
        sq_list = it["exercise"]["item_list"]
        for part, pg, clip, err in crops:
            if pg is None:
                missed[mod_key] += 1
                report.append(f"{it['id']}\t{mod_key}\t{part or '-'}\t{err}")
                continue
            out_path = os.path.join(ws_dir, mod_key, "figures", f"ansvec_{it['id']}_{part or 'x'}.png")
            res = _render_answer_crop(pg, clip, out_path)
            if res is None:
                missed[mod_key] += 1
                report.append(f"{it['id']}\t{mod_key}\t{part or '-'}\tBLANK_CROP")
                continue
            src_url = f"/workspaces/{args.book}/{mod_key}/figures/{res['file']}"
            k = stem_labels.index(part) if part and part in stem_labels else 0
            if not args.dry_run and k < len(sq_list):
                inject_answer_block(sq_list[k], src_url, res["width"], f"{it['id']}_{part}")
            done.append(part)
            recovered[mod_key] += 1
            if args.gallery and len(gallery) < 60:
                gallery.append((f"{m.get('section_name', '')[:14]} Q{m.get('qnum')} {part or ''} {it['id'][:24]}", out_path))
        if len(done) == len(parts_needed) and not args.dry_run:
            m["flags"] = [fl for fl in m["flags"] if fl != ANS_VEC_FLAG]

    for d in pdfs.values():
        if d:
            d.close()

    print(f"[RESULT] answers processed={processed} recovered={sum(recovered.values())} missed={sum(missed.values())}", flush=True)
    for mod in sorted(set(recovered) | set(missed)):
        print(f"  {mod:18s}: recovered={recovered[mod]:4d} | missed={missed[mod]:4d}", flush=True)
    rep_path = os.path.join(ws_dir, "answer_vector_report.txt")
    with open(rep_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report) + ("\n" if report else ""))
    print(f"[REPORT] {len(report)} unresolved lines -> {rep_path}", flush=True)
    if args.gallery:
        make_verify_gallery(gallery, args.gallery)
    if not args.dry_run and sum(recovered.values()) > 0:
        _save_items(full, items, full_path, mcp_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", required=True)
    ap.add_argument("--modules", default="", help="Comma-separated mod keys (e.g. exam_pack,exam)")
    ap.add_argument("--section-contains", default="", help="Optional substring filter on section_name")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--gallery", default="", help="Save contact sheet of recovered crops")
    ap.add_argument("--answers", action="store_true", help="Recover ANS_VECTOR_CHECK answer drawings from solution pages")
    ap.add_argument("--options", action="store_true", help="Recover empty MC option figures (graphs) from question pages")
    ap.add_argument("--exclude", default="", help="JSON list or dict of item ids to skip (rejected by review)")
    args = ap.parse_args()

    ws_dir = os.path.join(ROOT, "workspaces", args.book)
    full_path = os.path.join(ws_dir, "full_book_items.json")
    mcp_path = os.path.join(ws_dir, "full_book_mcp_import.json")

    full = json.load(open(full_path, encoding="utf-8"))
    items = full["items"]
    mod_filter = {x.strip() for x in args.modules.split(",") if x.strip()}
    sec_sub = args.section_contains.lower().strip()
    exclude_ids = set(json.load(open(args.exclude, encoding="utf-8"))) if args.exclude else set()

    if args.answers:
        run_answer_mode(args, ws_dir, full, items, full_path, mcp_path)
        return
    if args.options:
        run_option_mode(args, ws_dir, full, items, full_path, mcp_path)
        return

    # Open each module's merged_source.pdf lazily
    pdfs = {}
    def get_pdf(mod_key: str):
        if mod_key not in pdfs:
            pp = os.path.join(ws_dir, mod_key, "merged_source.pdf")
            pdfs[mod_key] = fitz.open(pp) if os.path.exists(pp) else None
        return pdfs[mod_key]

    lines_cache = {}
    def get_lines(mod_key: str, pno: int):
        k = (mod_key, pno)
        if k not in lines_cache:
            doc = get_pdf(mod_key)
            lines_cache[k] = _line_spans_by_y(doc[pno - 1]) if doc and 1 <= pno <= len(doc) else []
        return lines_cache[k]

    recovered = Counter()
    missed = Counter()
    gallery_samples = []
    processed = 0
    used_y_by_page = {}  # (mod_key, source_key, pno) -> list[float]

    for it in items:
        m = it["_meta"]
        if has_image(it):
            continue
        if it["id"] in exclude_ids or m.get("figure_not_required"):
            continue
        # Derive module key from page_base `/workspaces/<book>/<mod>/pages_3x`
        pb = m.get("page_base", "")
        parts = pb.strip("/").split("/")
        mod_key = parts[2] if len(parts) >= 4 else ""
        if mod_filter and mod_key not in mod_filter:
            continue
        if sec_sub and sec_sub not in m.get("section_name", "").lower():
            continue
        has_vec_flag = "VECTOR_DRAWING_CHECK" in (m.get("flags") or [])
        raw_item_txt = item_full_text(it)
        if not has_vec_flag and not CUE_RE.search(raw_item_txt):
            continue
        # Skip pure pipe-table questions (already rendered as text tables, no diagram cue)
        if "|" in raw_item_txt and not re.search(
            r"in the figure|the figure|following (?:plane )?figures?|diagram|graph|chart|number line|solid\b|histogram|stem-and-leaf|圖中|下圖|附圖",
            raw_item_txt,
            re.I,
        ):
            continue
        if args.limit and processed >= args.limit:
            break
        processed += 1

        doc = get_pdf(mod_key)
        if not doc:
            missed[mod_key] += 1
            continue

        qdoc = m.get("question_doc") or {}
        p_main = int(m.get("page") or 0)
        p_lo = int(qdoc.get("start_page") or p_main)
        p_hi = int(qdoc.get("end_page") or p_main)
        all_pages = [p_main] + [p for p in range(p_lo, p_hi + 1) if p != p_main and 1 <= p <= len(doc)]
        probes = _extract_stem_probe(it)
        full_words = _tokenize_bilingual(raw_item_txt)[:28]
        tok_set = set(re.findall(r"\b(?:[A-Z]'+|[A-Z]{2,4}|[-]?\d+(?:\.\d+)?)\b", raw_item_txt))
        is_numline = bool(re.search(r"數線|number line", raw_item_txt, re.I))
        src_key = m.get("source_key") or m.get("section_name") or ""

        cands = []  # (key_cmp, pno, band5) across all searched pages
        for pno in all_pages:
            pg = doc[pno - 1]
            lines = get_lines(mod_key, pno)
            used_ys = used_y_by_page.get((mod_key, src_key, pno))
            band = find_question_band_on_page(pg, lines, str(m.get("qnum")), probes, it.get("type", ""), full_words=full_words, tok_set=tok_set, used_y_starts=used_ys, orig_qnum=m.get("orig_qnum"))
            if not band:
                continue
            sc = band[5]
            key_cmp = (round(sc, 2), 1 if pno == p_main else 0)
            cands.append((key_cmp, pno, band[:5]))
        cands.sort(key=lambda c: c[0], reverse=True)

        hit = None
        hit_page = None
        for _key_cmp, pno, band5 in cands:
            pg = doc[pno - 1]
            lines = get_lines(mod_key, pno)
            out_name = f"vec_{it['id']}.png"
            out_path = os.path.join(ws_dir, mod_key, "figures", out_name)
            res = crop_vector_diagram_from_band(pg, lines, band5, out_path, is_numline=is_numline)
            if res:
                hit = res
                hit_page = pno
                used_y_by_page.setdefault((mod_key, src_key, pno), []).append(band5[4].y0)
                if not args.dry_run:
                    m["page"] = hit_page
                break

        if hit:
            src_url = f"/workspaces/{args.book}/{mod_key}/figures/{hit['file']}"
            if not args.dry_run:
                inject_figure_block(it, src_url, hit["width"])
                # Clear VECTOR_DRAWING_CHECK flag once recovered
                if "flags" in m:
                    m["flags"] = [fl for fl in m["flags"] if fl != "VECTOR_DRAWING_CHECK"]
            recovered[mod_key] += 1
            if args.gallery and len(gallery_samples) < 40:
                gallery_samples.append((f"{m['section_name'][:20]} Q{m['qnum']} p.{hit_page}", os.path.join(ws_dir, mod_key, "figures", hit["file"])))
        else:
            missed[mod_key] += 1

    for d in pdfs.values():
        if d:
            d.close()

    print(f"[RESULT] processed={processed} recovered={sum(recovered.values())} missed={sum(missed.values())}", flush=True)
    for mod in sorted(set(recovered) | set(missed)):
        print(f"  {mod:18s}: recovered={recovered[mod]:4d} | missed={missed[mod]:4d}", flush=True)

    if args.gallery:
        make_verify_gallery(gallery_samples, args.gallery)

    if not args.dry_run and sum(recovered.values()) > 0:
        with open(full_path, "w", encoding="utf-8") as f:
            json.dump(full, f, ensure_ascii=False, indent=2)
        # Keep full_book_mcp_import.json strictly synced!
        mcp = {
            "schema_target": "weixue-question-bank-线上 / question_import_submit",
            "subject": full.get("subject", {"id": 9, "name": "必修数学"}),
            "chapter_version": full.get("chapter_version"),
            "chapter_tree": full.get("chapter_tree"),
            "summary": {
                "total_items": len(items),
                "total_sub_questions": sum(len(x["exercise"]["item_list"]) for x in items),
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
                for it in items
            ],
        }
        with open(mcp_path, "w", encoding="utf-8") as f:
            json.dump(mcp, f, ensure_ascii=False, indent=2)
        print(f"[SAVED] Updated {full_path} & {mcp_path}", flush=True)


if __name__ == "__main__":
    main()
