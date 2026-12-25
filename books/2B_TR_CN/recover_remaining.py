# -*- coding: utf-8 -*-
"""
Second-pass figure recovery for 2B_TR_CN items that still have
VECTOR_DRAWING_CHECK and zero images after the main recovery + QA fixes.

For each such item, search the item's question_doc (then solution_doc) page
range in the module merged PDF for the stem anchor line (token-overlap match
on the first stem line), take the window up to the next question anchor /
答案 line, cluster vector drawings AND embedded image rects in the window
(excluding ruled writing lines, margin rules, checkbox frames and headers),
rasterize the cluster bbox at 3x, and inject it as vec_<id>.png.

Usage: python books/2B_TR_CN/recover_remaining.py [--dry-run]
Writes tools/remaining_results.json; unless --dry-run, updates
full_book_items.json + mcp + per-module items.json via fix_vec_figs.sync_all.
"""
import json
import os
import re
import sys

import fitz
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "books/2B_TR_CN"))
import recover_vector_figures as rv
import fix_vec_figs as F

BOOK = "2B_TR_CN"
WS_DIR = F.WS_DIR
DRY = "--dry-run" in sys.argv


def item_images(it):
    out = []
    def walk(o):
        if isinstance(o, dict):
            if o.get("_type") == "image":
                out.append(o.get("src") or "")
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(it.get("content", []))
    walk(it.get("exercise", {}).get("item_list", []))
    return out


def norm(s):
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", (s or "").lower())


def find_anchor(pg, lines, stem_first):
    """Return (rect, idx) of the line best matching the stem's first line."""
    target = norm(stem_first)
    best = None
    for i, (r, txt) in enumerate(lines):
        t = norm(txt)
        if len(t) < 6:
            continue
        # score: longest common prefix-ish / containment
        score = 0
        if target[:18] and target[:18] in t:
            score = 100
        elif t[:18] and t[:18] in target:
            score = 90
        else:
            # token overlap on latin words/numbers
            tw = set(re.findall(r"[a-z0-9]+", txt.lower()))
            tt = set(re.findall(r"[a-z0-9]+", stem_first.lower()))
            if tw and tt:
                score = int(60 * len(tw & tt) / max(1, len(tt)))
        if best is None or score > best[0]:
            best = (score, i, r)
    if best and best[0] >= 40:
        return best[2], best[1], best[0]
    return None, -1, 0


def stem_first_line(it):
    for sq in it["exercise"].get("item_list", []):
        txts = []
        def walk(o):
            if isinstance(o, dict):
                if isinstance(o.get("text"), str):
                    txts.append(o["text"])
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)
        walk(sq.get("text", []))
        joined = "".join(txts).strip()
        if joined:
            return joined.split("\n")[0]
    return ""


def try_item(it, pdfs, lines_cache):
    m = it["_meta"]
    mk = F.mod_of(it)
    doc = pdfs.get(mk)
    if not doc:
        return None, "no pdf"
    stem0 = stem_first_line(it)
    if not stem0:
        return None, "no stem"
    ranges = []
    for key in ("question_doc", "solution_doc", "answer_doc"):
        dd = m.get(key)
        if dd:
            ranges.append((int(dd["start_page"]), int(dd["end_page"])))
    if not ranges:
        ranges = [(1, len(doc))]
    seen = set()
    for (p0, p1) in ranges:
        for pno in range(p0, p1 + 1):
            if pno in seen or not (1 <= pno <= len(doc)):
                continue
            seen.add(pno)
            ck = (mk, pno)
            if ck not in lines_cache:
                lines_cache[ck] = rv._line_spans_by_y(doc[pno - 1])
            lines = lines_cache[ck]
            anchor_r, anchor_i, score = find_anchor(doc[pno - 1], lines, stem0)
            if anchor_r is None:
                continue
            pg = doc[pno - 1]
            pw, ph = pg.rect.width, pg.rect.height
            y_lo = max(55.0, anchor_r.y0 - 4.0)
            y_hi = ph - 48.0
            for r, txt in lines[anchor_i + 1:]:
                if r.y0 <= anchor_r.y0 + 14:
                    continue
                if r.x0 < 140 and re.match(r"^\d{1,3}\.\s+", txt):
                    y_hi = min(y_hi, r.y0 - 3.0)
                    break
                if re.match(r"^答案\s*[：:]", txt) and r.y0 > y_lo + 50:
                    y_hi = min(y_hi, r.y0 - 3.0)
                    break
            rects = []
            for d in pg.get_drawings():
                r = fitz.Rect(d["rect"])
                if r.y1 <= y_lo or r.y0 >= y_hi or r.x1 <= 28 or r.x0 >= pw - 28:
                    continue
                if rv._is_answer_checkbox_or_rule(r, pw, ph):
                    continue
                if r.height < 2.2 and r.width > 80:
                    continue
                if r.width < 2.2 and r.height > 35 and (r.x0 < 55 or r.x1 > pw - 55):
                    continue
                if r.width < 3 and r.height < 3:
                    continue
                rects.append(r)
            for img in pg.get_images(full=True):
                for r in pg.get_image_rects(img[0]):
                    r = fitz.Rect(r)
                    if r.y1 <= y_lo or r.y0 >= y_hi:
                        continue
                    if r.y0 < 55 or r.y1 > ph - 48:
                        continue
                    if r.width < 18 or r.height < 14:
                        continue
                    rects.append(r)
            if len(rects) < 1:
                continue
            bbox = fitz.Rect(rects[0])
            for r in rects[1:]:
                bbox |= r
            for _ in range(2):
                grown = fitz.Rect(bbox.x0 - 14, bbox.y0 - 18, bbox.x1 + 14, bbox.y1 + 18)
                merged = fitz.Rect(bbox)
                for r, txt in lines:
                    if len(txt.strip()) > 24:
                        continue
                    if r.intersects(grown) and not rv._is_answer_checkbox_or_rule(r, pw, ph):
                        merged |= fitz.Rect(r)
                if merged == bbox:
                    break
                bbox = merged
            bbox.x0 = max(20.0, bbox.x0 - 8)
            bbox.y0 = max(55.0, bbox.y0 - 8)
            bbox.x1 = min(pw - 20.0, bbox.x1 + 8)
            bbox.y1 = min(ph - 48.0, bbox.y1 + 8)
            if bbox.width < 28 or bbox.height < 22:
                continue
            out_path = os.path.join(WS_DIR, mk, "figures", f"vec_{it['id']}.png")
            pix = pg.get_pixmap(matrix=fitz.Matrix(3, 3), clip=bbox, alpha=False)
            im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            im.save(out_path, "PNG", optimize=True)
            nw, nh = im.size
            w_disp = nw / 2.6
            if nh / 2.6 > 250:
                w_disp *= 250.0 / (nh / 2.6)
            w = f"{int(round(max(84.0, min(440.0, w_disp))))}px"
            return {"file": os.path.basename(out_path), "width": w, "size": [nw, nh], "page": pno}, f"anchor_score={score}"
    return None, "anchor/cluster not found in doc ranges"


def main():
    full = json.load(open(F.FULL_PATH, encoding="utf-8"))
    items = full["items"]
    targets = []
    for it in items:
        m = it["_meta"]
        if "VECTOR_DRAWING_CHECK" in (m.get("flags") or []) and not item_images(it):
            targets.append(it)
    print(f"targets: {len(targets)} dry={DRY}", flush=True)
    pdfs = {}
    lines_cache = {}
    results = {}
    for it in targets:
        mk = F.mod_of(it)
        if mk not in pdfs:
            pp = os.path.join(WS_DIR, mk, "merged_source.pdf")
            pdfs[mk] = fitz.open(pp) if os.path.exists(pp) else None
        res, why = try_item(it, pdfs, lines_cache)
        if res:
            results[it["id"]] = res
            print(f"[OK] {it['id']} p.{res['page']} size={res['size']} ({why})", flush=True)
            if not DRY:
                rv.inject_figure_block(it, f"/workspaces/{BOOK}/{mk}/figures/{res['file']}", res["width"])
                it["_meta"]["page"] = res["page"]
                it["_meta"]["flags"] = [f for f in (it["_meta"].get("flags") or []) if f != "VECTOR_DRAWING_CHECK"]
        else:
            print(f"[MISS] {it['id']}: {why}", flush=True)
    for d in pdfs.values():
        if d:
            d.close()
    json.dump(results, open(os.path.join(WS_DIR, "tools", "remaining_results.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(f"recovered={len(results)}/{len(targets)}")
    if not DRY and results:
        json.dump(full, open(F.FULL_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        F.sync_all(full)
        print("[DONE] saved + synced")


if __name__ == "__main__":
    main()
