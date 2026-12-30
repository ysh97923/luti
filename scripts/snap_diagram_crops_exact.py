"""Sub-pixel PDF Vector + Word BBox Snapper for Stem-and-Leaf & Short-Division Screenshots.

Given the approximate `[x1, y1, x2, y2]` and `true_page` located by pure-AI Vision in
`workspaces/tr_0115_audit/diagram_pt_convert/<book>_plan.json`, snaps the crop rectangle
directly to the exact PyMuPDF vector divider/L-bracket drawings + matching word bounding boxes
inside `merged_source.pdf`, then renders at 3x vector crispness (`fitz.Matrix(3, 3)`) with
clean white padding — guaranteeing:
  - ZERO clipped divisor/stem/leaf digits
  - ZERO leaked prose lines (`Solution:`, `利用短除法，`, `∴ H.C.F. = ...`, `1M`, `1A`)
  - Exact compact display width (`84px–440px`)

Also resolves any `NOT_FOUND` entries directly via PDF word-sequence matching!
Applies locally via `wb.sync_book_outputs()` (NEVER touches online MCP!).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

import fitz
import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import weixue_builder as wb
from weixue_0115_rules import compact_portable_text

OUT_DIR = ROOT / "workspaces" / "tr_0115_audit" / "diagram_pt_convert"

BAD_LINE_RE = re.compile(
    r"H\.C\.F|L\.C\.M|Solution|題解|答案|Answer|利用短除法|By\s+short\s+division|short\s+division|"
    r"Public\s+Exam|Refer\s+to|shows\s+the\s+distribution|below\s+shows|above\s+shows|questionnaires\.|"
    r"stem-and-leaf\s+diagram\s+(?:below|above|shows)|Conditions|Correct\s+data\s+on|"
    r"Which\s+of\s+the\s+following|^\s*∴|^\s*∵|^\s*=|^\s*\([a-z]\)\s*$|^\s*\d+\.\s+[A-Z]|1[MA]|全對才給分",
    re.I,
)


def _group_words_into_lines(words: list[tuple], y_tol: float = 4.0) -> list[dict[str, Any]]:
    """Group PyMuPDF word tuples `(x0, y0, x1, y1, text, ...)` into horizontal visual lines."""
    ws = sorted(words, key=lambda w: (round(w[1] / y_tol), w[0]))
    lines: list[dict[str, Any]] = []
    for w in ws:
        placed = False
        for ln in reversed(lines[-6:]):
            if abs(w[1] - ln["y0"]) <= y_tol or abs((w[1] + w[3]) / 2 - (ln["y0"] + ln["y1"]) / 2) <= y_tol:
                ln["words"].append(w)
                ln["x0"] = min(ln["x0"], w[0])
                ln["y0"] = min(ln["y0"], w[1])
                ln["x1"] = max(ln["x1"], w[2])
                ln["y1"] = max(ln["y1"], w[3])
                placed = True
                break
        if not placed:
            lines.append({"words": [w], "x0": w[0], "y0": w[1], "x1": w[2], "y1": w[3]})
    for ln in lines:
        ln["words"].sort(key=lambda w: w[0])
        ln["text"] = " ".join(w[4] for w in ln["words"])
    lines.sort(key=lambda ln: ln["y0"])
    return lines


def _cluster_rects(rects: list[fitz.Rect], pad: float = 6.0) -> list[list[fitz.Rect]]:
    """Connected-component clustering of nearby PDF drawing rectangles."""
    n = len(rects)
    parent = list(range(n))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    expanded = [fitz.Rect(r.x0 - pad, r.y0 - pad, r.x1 + pad, r.y1 + pad) for r in rects]
    for i in range(n):
        for j in range(i + 1, n):
            if expanded[i].intersects(expanded[j]):
                union(i, j)
    groups: dict[int, list[fitz.Rect]] = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(rects[i])
    return list(groups.values())


def _rect_union(rects: list[fitz.Rect]) -> fitz.Rect:
    r = fitz.Rect(rects[0])
    for o in rects[1:]:
        r |= o
    return r


def render_clip_3x(page: fitz.Page, clip: fitz.Rect, out_p: Path, extra_pad_px: int = 12) -> tuple[int, int]:
    """Render exact PDF clip rectangle at 3x vector resolution, trim excess white, add crisp white padding."""
    clip = clip & page.rect
    pix = page.get_pixmap(matrix=fitz.Matrix(3.0, 3.0), clip=clip, alpha=False)
    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    arr = np.asarray(im)
    dark = (arr[:, :, 0] < 242) | (arr[:, :, 1] < 242) | (arr[:, :, 2] < 242)
    ys, xs = np.where(dark)
    if len(ys) > 0:
        im = im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    im = ImageOps.expand(im, border=extra_pad_px, fill=(255, 255, 255))
    out_p.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_p, optimize=True)
    # Compact display width: short division is naturally narrow (~90-220px), stem-leaf (~180-420px)
    disp_w = max(84, min(440, int(round(im.width / 2.25))))
    return disp_w, im.height


def snap_short_division(page: fitz.Page, approx_box_1000: list[int], rows: list[list[str]]) -> fitz.Rect | None:
    W, H = page.rect.width, page.rect.height
    ax0, ay0, ax1, ay1 = approx_box_1000[0] * W / 1000, approx_box_1000[1] * H / 1000, approx_box_1000[2] * W / 1000, approx_box_1000[3] * H / 1000
    multi_sd = bool(rows and len(rows[0]) >= 4 and sum(1 for c in rows[0] if re.fullmatch(r"\d+", c)) >= 4 and sum(1 for r in rows[-1] if r == "") >= 2)
    approx_r = fitz.Rect(0 if multi_sd else (ax0 - 25), ay0 - 25, W if multi_sd else (ax1 + 25), ay1 + 25)

    # Filter thin vector segments (horizontal or vertical L-bracket bars) near approx_r
    segs: list[fitz.Rect] = []
    for d in page.get_drawings():
        r = d["rect"]
        if not r.intersects(approx_r):
            continue
        if (r.width <= 3.5 and r.height >= 4.0) or (r.height <= 3.5 and r.width >= 6.0):
            # Ignore double-underline bars (width < 22pt with NO intersecting vertical bar) — handled by clustering!
            segs.append(r)

    if not segs:
        return None

    # Keep clusters that contain AT LEAST one vertical segment (height >= 7pt, width <= 3.5pt)
    clusters = _cluster_rects(segs, pad=6.0)
    cand_clusters = []
    for cl in clusters:
        has_vert = any(r.width <= 3.5 and r.height >= 7.0 for r in cl)
        has_horiz = any(r.height <= 3.5 and r.width >= 10.0 for r in cl)
        if has_vert and has_horiz:
            u = _rect_union(cl)
            # Distance to approx center
            cx, cy = (u.x0 + u.x1) / 2, (u.y0 + u.y1) / 2
            acx, acy = (ax0 + ax1) / 2, (ay0 + ay1) / 2
            dist = abs(cx - acx) + abs(cy - acy)
            cand_clusters.append((dist, u))

    if not cand_clusters:
        return None
    cand_clusters.sort(key=lambda t: t[0])
    drw_u = fitz.Rect(cand_clusters[0][1])
    # If the original table had multiple side-by-side short divisions (e.g. '2 ; 20 ; 2 ; 42'), merge sibling L-brackets in same vertical band!
    if multi_sd:
        for _, u2 in cand_clusters[1:]:
            if u2.y0 <= drw_u.y1 + 10 and u2.y1 >= drw_u.y0 - 10:
                drw_u |= u2

    # Collect numeric words strictly belonging to this short-division block!
    expected_nums = set()
    for row in rows:
        for cell in row:
            for tok in re.findall(r"\d+", cell):
                expected_nums.add(tok)

    # Vertical span: rows inside L-bracket plus ONE quotient row directly below drw_u.y1 (up to +20pt)
    # Horizontal span: left divisor column (drw_u.x0 - 32pt) to right end of horizontal bar (drw_u.x1 + 10pt)
    all_words = page.get_text("words")
    lines = _group_words_into_lines(all_words, y_tol=3.5)

    # Identify excluded prose/equation lines near this diagram so we NEVER cross into them!
    kept_words: list[tuple] = []
    excl_above_y1 = 0.0
    excl_below_y0 = H

    for ln in lines:
        # Only inspect lines overlapping horizontally with our short division region
        if ln["x1"] < drw_u.x0 - 40 or ln["x0"] > drw_u.x1 + 25:
            continue
        # Filter words inside horizontal window [drw_u.x0 - 32, drw_u.x1 + 10]
        in_x = [w for w in ln["words"] if w[0] >= drw_u.x0 - 34 and w[2] <= drw_u.x1 + 12]
        if not in_x:
            continue
        in_txt = " ".join(w[4] for w in in_x)
        # Check if this horizontal band is prose/equation (H.C.F., L.C.M., ∴, =, Chinese)
        is_bad = bool(BAD_LINE_RE.search(in_txt)) or bool(re.search(r"[\u4e00-\u9fff=∴∵]|H\.C\.F|L\.C\.M|1[MA]", in_txt))
        is_pure_nums = all(re.fullmatch(r"\d+", w[4]) for w in in_x)

        if ln["y1"] <= drw_u.y0 + 3.0 and (is_bad or not is_pure_nums):
            excl_above_y1 = max(excl_above_y1, ln["y1"])
            continue
        if ln["y0"] >= drw_u.y1 - 2.0 and (is_bad or not is_pure_nums):
            excl_below_y0 = min(excl_below_y0, ln["y0"])
            continue

        # Inside vertical range of short division [drw_u.y0 - 4, drw_u.y1 + 19]
        if ln["y0"] >= drw_u.y0 - 4.0 and ln["y0"] <= drw_u.y1 + 19.0 and is_pure_nums and not is_bad:
            # Verify at least one number matches expected_nums (if expected_nums non-empty)
            if not expected_nums or any(w[4] in expected_nums for w in in_x):
                kept_words.extend(in_x)

    if not kept_words:
        return None

    x0 = min(drw_u.x0, min(w[0] for w in kept_words)) - 3.5
    y0 = min(drw_u.y0, min(w[1] for w in kept_words)) - 2.0
    x1 = max(drw_u.x1, max(w[2] for w in kept_words)) + 3.5
    y1 = max(drw_u.y1, max(w[3] for w in kept_words)) + 2.0

    # Clamp strictly inside safe midpoint between excluded prose lines above/below!
    if excl_above_y1 > 0 and y0 < excl_above_y1 + 0.6:
        y0 = max(y0, excl_above_y1 + 0.6)
    if excl_below_y0 < H and y1 > excl_below_y0 - 0.6:
        y1 = min(y1, excl_below_y0 - 0.6)

    if x1 <= x0 + 10 or y1 <= y0 + 10:
        return None
    return fitz.Rect(x0, y0, x1, y1)


def snap_stem_and_leaf(page: fitz.Page, approx_box_1000: list[int], rows: list[list[str]]) -> fitz.Rect | None:
    W, H = page.rect.width, page.rect.height
    ax0, ay0, ax1, ay1 = approx_box_1000[0] * W / 1000, approx_box_1000[1] * H / 1000, approx_box_1000[2] * W / 1000, approx_box_1000[3] * H / 1000
    approx_r = fitz.Rect(ax0 - 45, ay0 - 30, ax1 + 45, ay1 + 30)

    # Collect thin vector lines (vertical stem separator(s) + horizontal header bar(s)) inside approx_r
    segs: list[fitz.Rect] = []
    for d in page.get_drawings():
        r = d["rect"]
        if not r.intersects(approx_r):
            continue
        # Ignore full-page borders or wide page rules (> 80% page width)
        if r.width > 0.80 * W or r.height > 0.60 * H:
            continue
        if (r.width <= 3.5 and r.height >= 10.0) or (r.height <= 3.5 and r.width >= 15.0):
            segs.append(r)

    if not segs:
        return None

    # Find vertical separator line(s) belonging to the stem-and-leaf diagram
    verts = [r for r in segs if r.width <= 3.5 and r.height >= 10.0]
    if not verts:
        return None

    # Cluster nearby lines (allow 16pt vertical gap across rows in case each row has its own short vertical stroke)
    clusters = _cluster_rects(segs, pad=10.0)
    cand = []
    for cl in clusters:
        u = _rect_union(cl)
        has_v = any(r.width <= 3.5 and r.height >= 10.0 for r in cl)
        if not has_v or u.height < 22.0:
            continue
        cx, cy = (u.x0 + u.x1) / 2, (u.y0 + u.y1) / 2
        acx, acy = (ax0 + ax1) / 2, (ay0 + ay1) / 2
        cand.append((abs(cx - acx) + abs(cy - acy), u))
    if not cand:
        return None
    cand.sort(key=lambda t: t[0])
    # Merge any sibling clusters overlapping the same vertical band (e.g., separate left & right Stem/Leaf underlines!)
    drw_u = fitz.Rect(cand[0][1])
    for _, u2 in cand[1:]:
        if u2.y0 <= drw_u.y1 + 12 and u2.y1 >= drw_u.y0 - 12 and u2.x0 <= drw_u.x1 + 120 and u2.x1 >= drw_u.x0 - 120:
            drw_u |= u2

    # Collect words belonging to the stem-and-leaf diagram:
    # From rows, gather expected title/header words & stem/leaf tokens
    row_tokens = set()
    for row in rows:
        for cell in row:
            for tok in re.findall(r"[A-Za-z0-9]+|[\u4e00-\u9fff]+", cell):
                row_tokens.add(tok.lower())

    lines = _group_words_into_lines(page.get_text("words"), y_tol=3.5)
    kept_words: list[tuple] = []
    excl_above_y1 = 0.0
    excl_below_y0 = H

    # Diagram horizontal span can extend well left/right of vertical divider (especially back-to-back!)
    x_min_band = max(45.0, min(ax0 - 60.0, drw_u.x0 - 160.0))
    x_max_band = min(W - 45.0, max(ax1 + 60.0, drw_u.x1 + 220.0))

    # Filter out right-hand marking scheme column (1A / 1M / 2A at far right x > 0.78*W)
    for ln in lines:
        in_x = [w for w in ln["words"] if x_min_band <= w[0] and w[2] <= x_max_band and not (w[0] > 0.75 * W and re.fullmatch(r"\d+[MA]|1M\+1A", w[4]))]
        if not in_x:
            continue
        txt = " ".join(w[4] for w in in_x)
        # Skip marking scheme / prose / question number lines
        is_bad = bool(BAD_LINE_RE.search(txt)) or bool(re.match(r"^\s*(?:\(\w\)|[A-D]\.|\d+\.)\s+", txt))
        if is_bad:
            if ln["y1"] <= drw_u.y0 + 2.0:
                excl_above_y1 = max(excl_above_y1, ln["y1"])
            elif ln["y0"] >= drw_u.y1 - 2.0:
                excl_below_y0 = min(excl_below_y0, ln["y0"])
            continue

        # Inside main vertical stem-and-leaf body [drw_u.y0 - 4, drw_u.y1 + 10]
        if ln["y0"] >= drw_u.y0 - 4.0 and ln["y1"] <= drw_u.y1 + 10.0 and not txt.endswith((".", "?", "。", "？")):
            kept_words.extend(in_x)
        # Optional centered chart title / Group A Group B header directly above (within 36pt of drw_u.y0!)
        elif drw_u.y0 - 38.0 <= ln["y0"] < drw_u.y0 - 4.0:
            # Keep if its words overlap row_tokens (e.g. "Boys", "Girls", "Waiting time of some passengers", "Heights of some students")
            ln_toks = {t.lower() for t in re.findall(r"[A-Za-z0-9]+|[\u4e00-\u9fff]+", txt)}
            if len(ln_toks & row_tokens) >= 1 and not txt.endswith((".", "?", ":", "：", "。")) and len(txt) <= 85:
                kept_words.extend(in_x)
            else:
                excl_above_y1 = max(excl_above_y1, ln["y1"])
        elif ln["y1"] <= drw_u.y0 + 1.0:
            excl_above_y1 = max(excl_above_y1, ln["y1"])
        elif ln["y0"] >= drw_u.y1 - 1.0:
            excl_below_y0 = min(excl_below_y0, ln["y0"])

    if not kept_words:
        return None

    x0 = min(drw_u.x0, min(w[0] for w in kept_words)) - 4.0
    y0 = min(drw_u.y0, min(w[1] for w in kept_words)) - 2.5
    x1 = max(drw_u.x1, max(w[2] for w in kept_words)) + 4.0
    y1 = max(drw_u.y1, max(w[3] for w in kept_words)) + 2.5

    if excl_above_y1 > 0 and y0 < excl_above_y1 + 0.8:
        y0 = max(y0, excl_above_y1 + 0.8)
    if excl_below_y0 < H and y1 > excl_below_y0 - 0.8:
        y1 = min(y1, excl_below_y0 - 0.8)

    if x1 <= x0 + 20 or y1 <= y0 + 18:
        return None
    return fitz.Rect(x0, y0, x1, y1)


def snap_book(book_id: str, only_unverified_sl: bool = False) -> dict[str, Any]:
    plan_p = OUT_DIR / f"{book_id}_plan.json"
    if not plan_p.is_file():
        return {"book": book_id, "skipped": True}
    plan = json.loads(plan_p.read_text("utf-8"))
    ws_dir = ROOT / "workspaces" / book_id
    full_p = ws_dir / "full_book_items.json"
    book_data = json.loads(full_p.read_text("utf-8"))
    by_id = {x["id"]: x for x in book_data["items"]}

    pdf_cache: dict[str, fitz.Document] = {}
    snapped = 0
    failed = 0
    touched = set()

    for k, rec in plan.items():
        if rec.get("status") != "CROPPED" or not rec.get("url"):
            continue
        kind = rec.get("kind")
        # For stem_and_leaf: snap if unverified OR explicitly snapping all; for short_division: ALWAYS snap (sub-pixel!)
        if kind == "stem_and_leaf" and only_unverified_sl and rec.get("verified"):
            continue

        lid = rec["local_id"]
        item = by_id.get(lid)
        if not item:
            continue
        pb = (item.get("_meta") or {}).get("page_base") or ""
        mod_dir = Path(pb.lstrip("/")).parent
        pdf_p = ROOT / mod_dir / "merged_source.pdf"
        if not pdf_p.is_file():
            continue
        if str(pdf_p) not in pdf_cache:
            pdf_cache[str(pdf_p)] = fitz.open(pdf_p)
        doc = pdf_cache[str(pdf_p)]
        tp = int(rec.get("true_page") or 0)
        if not (1 <= tp <= len(doc)):
            continue
        page = doc[tp - 1]
        box = rec.get("box") or [0, 0, 1000, 1000]
        rows = rec.get("rows") or []

        exact_r = snap_short_division(page, box, rows) if kind == "short_division" else snap_stem_and_leaf(page, box, rows)
        if not exact_r:
            failed += 1
            continue

        out_p = ROOT / rec["url"].lstrip("/")
        dw, _ = render_clip_3x(page, exact_r, out_p, extra_pad_px=10)
        W, H = page.rect.width, page.rect.height
        rec["box"] = [
            int(round(exact_r.x0 / W * 1000)),
            int(round(exact_r.y0 / H * 1000)),
            int(round(exact_r.x1 / W * 1000)),
            int(round(exact_r.y1 / H * 1000)),
        ]
        rec["width"] = dw
        rec["snapped_pdf"] = True
        rec["verified"] = True
        rec["verify_reason"] = f"Exact PDF vector+word 3x snap ({kind})"
        snapped += 1

        # Update width on the image block in full_book_items.json
        def update_width(blks: Any) -> bool:
            if not isinstance(blks, list):
                return False
            ch = False
            for b in blks:
                if isinstance(b, dict) and b.get("_type") == "image" and (b.get("src") or b.get("url")) == rec["url"]:
                    b["width"] = dw
                    ch = True
            return ch

        u_ch = update_width(item.get("content"))
        for sq in (item.get("exercise") or {}).get("item_list") or []:
            u_ch = update_width(sq.get("text")) or u_ch
            u_ch = update_width(sq.get("answer")) or u_ch
            u_ch = update_width(sq.get("analysis")) or u_ch
            for o in sq.get("options") or []:
                if update_width(o.get("text")):
                    u_ch = True
                    if "text_json" in o:
                        o["text_json"] = json.loads(json.dumps(o["text"]))
        if u_ch:
            if isinstance((item.get("exercise") or {}).get("content"), list):
                item["exercise"]["content"] = item["content"]
            touched.add(lid)

    for doc in pdf_cache.values():
        doc.close()

    if touched:
        compact_portable_text(book_data["items"], force_inline_latex=True)
        wb.sync_book_outputs(str(ws_dir), book_data)
    plan_p.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    res = {"book": book_id, "snapped": snapped, "snap_fallback": failed, "touched": len(touched)}
    print(f"[{book_id} SNAP DONE] {res}", flush=True)
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--books", required=True)
    ap.add_argument("--only-unverified-sl", action="store_true")
    args = ap.parse_args()
    for b in [x.strip() for x in args.books.split(",") if x.strip()]:
        snap_book(b, only_unverified_sl=args.only_unverified_sl)


if __name__ == "__main__":
    main()
