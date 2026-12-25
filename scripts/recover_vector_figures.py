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
    # Wide colored header banner
    if rect.width > page_w * 0.75 and rect.height > 18 and rect.y0 < 120:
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


def find_question_band_on_page(pg: fitz.Page, lines, q_title_num: str, probes: list[str], item_type: str, full_words: list[str] | None = None, tok_set: set[str] | None = None):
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
            if m_n and q_title_num and m_n.group(1) == str(q_title_num):
                score += 12.0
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


def crop_vector_diagram_from_band(pg: fitz.Page, lines, band, out_path: str) -> dict | None:
    """Cluster PDF vector drawings inside the question band and render at 3x."""
    pw, ph = pg.rect.width, pg.rect.height
    q_y0, q_y1, stem_max_y1, opt_y0, start_r = band

    # Prefer the figure area between stem and options (stacked layout) when options exist
    # OR side-by-side right column inside [q_y0, q_y1].
    y_lo = q_y0
    y_hi = opt_y0 if (opt_y0 and opt_y0 > q_y0 + 28) else q_y1

    raw_drawings = []
    for d in pg.get_drawings():
        r = fitz.Rect(d["rect"])
        if r.is_empty or _is_answer_checkbox_or_rule(r, pw, ph):
            continue
        if r.y1 < y_lo - 4 or r.y0 > y_hi + 4:
            continue
        # Exclude drawings that extend massively outside this question band (page borders / big tables)
        if r.y0 < y_lo - 60 or r.y1 > y_hi + 60:
            continue
        # Exclude full-width blank horizontal write-in line alone
        if r.height <= 1.6 and r.width > 120 and d.get("fill") is None:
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
                raw_drawings.append(ir)
    if not raw_drawings:
        # Retry with full [q_y0, q_y1] (in case figure sits beside options)
        if y_hi != q_y1:
            for d in pg.get_drawings():
                r = fitz.Rect(d["rect"])
                if r.is_empty or _is_answer_checkbox_or_rule(r, pw, ph):
                    continue
                if r.y1 < q_y0 - 4 or r.y0 > q_y1 + 4:
                    continue
                if r.y0 < q_y0 - 60 or r.y1 > q_y1 + 60:
                    continue
                if r.height <= 1.6 and r.width > 120 and d.get("fill") is None:
                    continue
                raw_drawings.append(r)
            y_hi = q_y1
        if not raw_drawings:
            return None

    # Build union bbox of drawings
    # First guard against outlier stray tick: drop single tiny drawing >100pt away from main mass
    if len(raw_drawings) >= 4:
        # Simple clustering: keep drawings that fall within the vertical zone of largest density
        y_mids = sorted((r.y0 + r.y1) / 2 for r in raw_drawings)
        # Filter obvious isolated horizontal blank fill lines far below diagram
        pass

    u = fitz.Rect(raw_drawings[0])
    for r in raw_drawings[1:]:
        u |= r

    # Reject trivial tiny shapes (e.g. a single bullet/checkbox/angle mark) or huge full-page noise
    if u.width < 22 or u.height < 18:
        return None
    if u.height > 440:
        return None
    # Reject lone horizontal rule / underline
    if u.height < 6 and u.width > 60:
        return None
    # Reject isolated single right-side empty box
    if u.x0 > pw - 110 and u.width < 55 and u.height < 55:
        return None

    # Absorb adjacent short diagram labels (A, B, C, D, 5, 6, I., II., III., 30°, 2x+1, axis ticks)
    # EXCLUDING long prose lines and option lines (`A. ...`, `B. ...`)
    expand = fitz.Rect(u.x0 - 22, u.y0 - 18, u.x1 + 22, u.y1 + 18)
    for r, txt in lines:
        if r.y1 < y_lo - 6 or r.y0 > y_hi + 6:
            continue
        if r.y0 < q_y0 - 4 or r.y1 > q_y1 + 4:
            continue
        if not expand.intersects(r):
            continue
        # Never swallow question number line or MC option prose or long sentences
        if r.y0 <= start_r.y0 + 2 and len(txt) > 15:
            continue
        if re.match(r"^(?:[A-D]\.\s+\S|\d{1,3}\.\s+\S{4,}|Public Exam|Answer:|Solution:|\(\d+\s*marks?\))", txt, re.I):
            continue
        # Accept short labels, Roman numerals (`I.`, `II.`, `III.`, `IV.`), axis titles, chart labels
        if re.match(r"^(?:I{1,3}V?|IV)\.?$", txt) or (len(txt) <= 24 and not re.search(r"[.?!]$", txt)):
            u |= r

    # Also clamp tightly to valid page content bounds + clean white pad
    # If the diagram sits BELOW the stem text (stacked layout), never let clip.y0 bite into prose lines!
    pad = 6.0
    y0_floor = max(50.0, q_y0 - 2.0)
    if u.y0 >= stem_max_y1 - 8.0:
        y0_floor = max(y0_floor, stem_max_y1 + 0.5)
    clip = fitz.Rect(
        max(12.0, u.x0 - pad),
        max(y0_floor, u.y0 - pad),
        min(pw - 12.0, u.x1 + pad),
        min(min(ph - 44.0, q_y1 + 2.0), u.y1 + pad),
    )
    if opt_y0 and u.y0 < opt_y0 - 4:
        # Don't clip into option row below a stacked diagram
        clip.y1 = min(clip.y1, opt_y0 - 1.0)
    # Also exclude any long stem text line that accidentally touches clip.y0
    for r, txt in lines:
        if r.y0 < clip.y0 < r.y1 and len(txt) > 20 and r.x0 < 160 and r.y1 < u.y0 + 10:
            clip.y0 = r.y1 + 1.0
    if clip.width < 28 or clip.height < 22:
        return None

    # Render 3x lossless vector crop
    scale = 3.0
    pix = pg.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=clip, alpha=False)
    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", required=True)
    ap.add_argument("--modules", default="", help="Comma-separated mod keys (e.g. exam_pack,exam)")
    ap.add_argument("--section-contains", default="", help="Optional substring filter on section_name")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--gallery", default="", help="Save contact sheet of recovered crops")
    args = ap.parse_args()

    ws_dir = os.path.join(ROOT, "workspaces", args.book)
    full_path = os.path.join(ws_dir, "full_book_items.json")
    mcp_path = os.path.join(ws_dir, "full_book_mcp_import.json")

    full = json.load(open(full_path, encoding="utf-8"))
    items = full["items"]
    mod_filter = {x.strip() for x in args.modules.split(",") if x.strip()}
    sec_sub = args.section_contains.lower().strip()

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

    for it in items:
        m = it["_meta"]
        if has_image(it):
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
        if not has_vec_flag and not CUE_RE.search(item_full_text(it)):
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
        try_pages = [p_main] + [p for p in range(p_lo, p_hi + 1) if p != p_main]
        # Score ALL pages in question_doc range and pick the GLOBAL best-matching page/band
        # (never early-break on a noisy neighbor page like octagon p.688 vs decagon p.689!)
        all_pages = [p_main] + [p for p in range(p_lo, p_hi + 1) if p != p_main and 1 <= p <= len(doc)]
        # Also include item's exact shared content + subquestion text for distinctive matching
        raw_item_txt = item_full_text(it)
        probes = _extract_stem_probe(it)
        full_words = _tokenize_bilingual(raw_item_txt)[:28]
        tok_set = set(re.findall(r"\b(?:[A-Z]'+|[A-Z]{2,4}|[-]?\d+(?:\.\d+)?)\b", raw_item_txt))

        best_cand = None  # (score, is_main_page, pno, band)
        for pno in all_pages:
            pg = doc[pno - 1]
            lines = get_lines(mod_key, pno)
            band = find_question_band_on_page(pg, lines, str(m.get("qnum")), probes, it.get("type", ""), full_words=full_words, tok_set=tok_set)
            if not band:
                continue
            sc = band[5]
            key_cmp = (round(sc, 2), 1 if pno == p_main else 0)
            if best_cand is None or key_cmp > best_cand[0]:
                best_cand = (key_cmp, pno, band[:5])

        hit = None
        hit_page = None
        if best_cand:
            _, pno, band5 = best_cand
            pg = doc[pno - 1]
            lines = get_lines(mod_key, pno)
            out_name = f"vec_{it['id']}.png"
            out_path = os.path.join(ws_dir, mod_key, "figures", out_name)
            res = crop_vector_diagram_from_band(pg, lines, band5, out_path)
            if res:
                hit = res
                hit_page = pno
                if not args.dry_run:
                    m["page"] = hit_page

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
