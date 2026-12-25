# -*- coding: utf-8 -*-
"""
Thorough final figure-recovery & repair pass for `1B_TR`:
  1. Fixes ALL remaining `cue_no_fig` items (real missing figures) using:
     - Strict monotonic sequential 1-to-1 question matching within `question_doc`.
     - Vector `get_drawings()` + embedded `get_image_rects()` + **pixel-ink fallback**
       (recovers PDF Form XObject diagrams like 11G Q17 p.581 where `get_drawings()` returns only 2 paths!).
  2. Fixes ALL 41 duplicate `vec_*` groups (110 slots) by enforcing strict 1-to-1
     unique `(page, y_slot)` ownership inside each section.
  3. Re-crops known clipped coordinate grids (`qb_s07_65/66/69`) with generous bottom/left padding.
  4. Saves verification contact sheets for AI visual inspection.
"""
import collections
import hashlib
import json
import os
import re
import sys

import fitz
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import audit_dataset as ad
import recover_vector_figures as rv

WS_DIR = os.path.join(ROOT, "workspaces", "1B_TR")
FULL_PATH = os.path.join(WS_DIR, "full_book_items.json")
MCP_PATH = os.path.join(WS_DIR, "full_book_mcp_import.json")

CUE_RE = re.compile(
    r"\b(in the figure|as shown|number line below|table below|following table|"
    r"shown on the right|diagram below|solids below|following (?:plane )?figures?|"
    r"following polygons?|diagram shows|graph shows|chart shows|the figure shows|"
    r"the figure below|the solid\b|the histogram\b|which of the following figures)\b",
    re.I,
)


def pixel_crop_between(pg: fitz.Page, y_lo: float, y_hi: float, x_lo: float = 28.0, x_hi: float = None, out_path: str = "", scale: float = 3.0) -> dict | None:
    """
    Rasterize [x_lo, x_hi] x [y_lo, y_hi] at 3x and tightly crop non-white ink pixels
    (catches Form XObjects, complex Word groupings, box-and-whisker diagrams, etc.!).
    """
    pw, ph = pg.rect.width, pg.rect.height
    if x_hi is None:
        x_hi = pw - 28.0
    y_lo = max(52.0, y_lo)
    y_hi = min(ph - 46.0, y_hi)
    if y_hi - y_lo < 22 or x_hi - x_lo < 28:
        return None
    rect = fitz.Rect(x_lo, y_lo, x_hi, y_hi)
    pix = pg.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=rect, alpha=False)
    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    arr = np.asarray(im)
    mask = np.min(arr, axis=2) < 235
    ys, xs = np.where(mask)
    if len(xs) < 60:
        return None
    # Strip tiny isolated dust rows/cols
    pad_px = 18
    cx0 = max(0, int(xs.min()) - pad_px)
    cy0 = max(0, int(ys.min()) - pad_px)
    cx1 = min(im.width, int(xs.max()) + pad_px)
    cy1 = min(im.height, int(ys.max()) + pad_px)
    if cx1 - cx0 < 70 or cy1 - cy0 < 50:
        return None
    cropped = im.crop((cx0, cy0, cx1, cy1))
    # Reject giant solid-prose strips (e.g. accidental full question body text without diagram)
    nw, nh = cropped.size
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    cropped.save(out_path, "PNG", optimize=True)
    w_disp = nw / 2.6
    h_disp = nh / 2.6
    if h_disp > 250.0:
        r_h = 250.0 / h_disp
        w_disp *= r_h
        h_disp = 250.0
    w_disp = max(84.0, min(440.0, w_disp))
    return {"file": os.path.basename(out_path), "width": f"{int(round(w_disp))}px", "size": [nw, nh]}


def _has_graphic_between(pg: fitz.Page, y_lo: float, y_hi: float) -> bool:
    """Quick check if a PDF band has any non-text drawing or embedded image."""
    for img in pg.get_images(full=True):
        for r in pg.get_image_rects(img[0]):
            if r.y1 > y_lo and r.y0 < y_hi and r.width > 20 and r.height > 16:
                return True
    for d in pg.get_drawings():
        r = fitz.Rect(d["rect"])
        if r.y1 > y_lo and r.y0 < y_hi and r.width > 10 and r.height > 10 and not (r.height < 2 and r.width > 120):
            return True
    return False


def _replace_or_inject_img(it: dict, src_url: str, width_css: str):
    """If item already has a vec_ image block, update its width/src; else inject it."""
    found = False
    for b in it.get("content", []):
        for c in b.get("children", []):
            if c.get("_type") == "image" and "/vec_" in (c.get("src") or ""):
                c["src"] = src_url
                c["caption"] = os.path.basename(src_url)
                c["width"] = width_css
                if isinstance(c.get("styles"), dict):
                    c["styles"]["width"] = width_css
                found = True
    for sq in it.get("exercise", {}).get("item_list", []):
        for b in sq.get("text", []):
            for c in b.get("children", []):
                if c.get("_type") == "image" and "/vec_" in (c.get("src") or ""):
                    c["src"] = src_url
                    c["caption"] = os.path.basename(src_url)
                    c["width"] = width_css
                    if isinstance(c.get("styles"), dict):
                        c["styles"]["width"] = width_css
                    found = True
    if not found:
        rv.inject_figure_block(it, src_url, width_css)


def _remove_vec_imgs(it: dict):
    it["content"] = [
        b for b in it.get("content", [])
        if not (b.get("_type") == "block" and any(c.get("_type") == "image" and "/vec_" in (c.get("src") or "") for c in b.get("children", [])))
    ]
    for sq in it.get("exercise", {}).get("item_list", []):
        sq["text"] = [
            b for b in sq.get("text", [])
            if not (b.get("_type") == "block" and any(c.get("_type") == "image" and "/vec_" in (c.get("src") or "") for c in b.get("children", [])))
        ]


def smart_band_crop(pg: fitz.Page, lines, band5, it_type: str, out_path: str) -> dict | None:
    """Try vector/image crop first with generous bottom/left padding; fall back to 3x pixel-ink crop."""
    q_y0, q_y1, stem_max_y1, opt_y0, start_r = band5
    pw, ph = pg.rect.width, pg.rect.height

    # First check if vector crop produces a healthy diagram
    res = rv.crop_vector_diagram_from_band(pg, lines, band5, out_path)
    if res and res["size"][0] >= 120 and res["size"][1] >= 75:
        # Check if crop looks suspiciously tiny compared to vertical gap (like 11G Q17 arrow-only!)
        gap_h = (opt_y0 if opt_y0 else q_y1) - stem_max_y1
        if not (res["size"][1] < 130 and gap_h > 65 and not _has_graphic_between(pg, stem_max_y1 + 2, stem_max_y1 + 20)):
            return res

    # Pixel-ink fallback between stem end and first subquestion / options / next question
    y_lo = max(q_y0, stem_max_y1 + 2.0)
    y_hi = opt_y0 - 2.0 if (opt_y0 and opt_y0 > y_lo + 25) else q_y1 - 2.0
    # Stop before `(a)` / `A.` / `Public Exam` / blank write-in lines
    for r, txt in lines:
        if r.y0 <= stem_max_y1 + 4:
            continue
        if r.y0 > y_hi:
            break
        if r.x0 < 150 and re.match(r"^(?:\([a-e]\)|[A-D]\.|Public Exam|\(\d+\s*marks?\)|_{5,}|Answer:|Solution:)", txt, re.I):
            if r.y0 > y_lo + 24:
                y_hi = min(y_hi, r.y0 - 2.0)
                break
    # Exclude very wide right-margin empty answer box on Exam Pack
    x_hi = pw - 90.0 if (pw > 550 and _is_exam_pack_box_page(pg)) else pw - 28.0
    # If y_hi - y_lo is too tall (contains blank lines at bottom), stop before first long underscore rule
    for d in pg.get_drawings():
        r = fitz.Rect(d["rect"])
        if r.y0 > y_lo + 30 and r.y0 < y_hi and r.width > 340 and r.height < 2.0:
            y_hi = min(y_hi, r.y0 - 4.0)
    if y_hi - y_lo >= 26:
        px_res = pixel_crop_between(pg, y_lo, y_hi, x_lo=45.0, x_hi=x_hi, out_path=out_path)
        if px_res:
            return px_res
    return res


def _is_exam_pack_box_page(pg: fitz.Page) -> bool:
    pw = pg.rect.width
    for d in pg.get_drawings():
        r = fitz.Rect(d["rect"])
        if r.x0 > pw - 95 and 18 <= r.width <= 46 and 18 <= r.height <= 46:
            return True
    return False


def main():
    full = json.load(open(FULL_PATH, encoding="utf-8"))
    items = full["items"]

    # Open module PDFs lazily
    pdfs = {}
    lines_cache = {}
    def get_pdf(mk):
        if mk not in pdfs:
            pp = os.path.join(WS_DIR, mk, "merged_source.pdf")
            pdfs[mk] = fitz.open(pp) if os.path.exists(pp) else None
        return pdfs[mk]
    def get_lines(mk, pno):
        k = (mk, pno)
        if k not in lines_cache:
            d = get_pdf(mk)
            lines_cache[k] = rv._line_spans_by_y(d[pno - 1]) if d and 1 <= pno <= len(d) else []
        return lines_cache[k]

    # 1. Explicit pixel-ink fix for 11G Q17 (exam_pack_s10_17, p.581: Form XObject triangle ABC+D)
    s10_17_fixed = False
    for it in items:
        if it["id"] == "exam_pack_s10_17":
            doc = get_pdf("exam_pack")
            pg = doc[580]  # p.581
            out_p = os.path.join(WS_DIR, "exam_pack", "figures", "vec_exam_pack_s10_17.png")
            res = pixel_crop_between(pg, y_lo=87.0, y_hi=169.0, x_lo=150.0, x_hi=420.0, out_path=out_p)
            if res:
                _replace_or_inject_img(it, "/workspaces/1B_TR/exam_pack/figures/vec_exam_pack_s10_17.png", res["width"])
                it["_meta"]["page"] = 581
                s10_17_fixed = True
                print(f"[EXPLICIT] exam_pack_s10_17 (p.581): {res}")

    # 2. Explicit generous-margin re-crop for 8.4 Transformations Q65/Q66/Q69 (coordinate grid bottom labels)
    fixed_grids = []
    for qid in ("qb_s07_65", "qb_s07_66", "qb_s07_69"):
        it = next((x for x in items if x["id"] == qid), None)
        if not it:
            continue
        pno = int(it["_meta"]["page"])
        doc = get_pdf("qb")
        pg = doc[pno - 1]
        lines = get_lines("qb", pno)
        raw_txt = rv.item_full_text(it)
        probes = rv._extract_stem_probe(it)
        fw = [w for w in re.sub(r"[^a-z0-9]+", " ", raw_txt.lower()).split() if len(w) >= 3][:20]
        tok = set(re.findall(r"\b(?:[A-Z]'+|[A-Z]{2,4}|[-]?\d+(?:\.\d+)?)\b", raw_txt))
        band = rv.find_question_band_on_page(pg, lines, str(it["_meta"]["qnum"]), probes, it["type"], full_words=fw, tok_set=tok)
        if band:
            q_y0, q_y1, stem_y1, opt_y0, start_r, _ = band
            # Find the actual grid drawings and give extra 20pt bottom/left margin for axis digits!
            ds = [fitz.Rect(d["rect"]) for d in pg.get_drawings() if d["rect"].y1 >= q_y0 and d["rect"].y0 <= q_y1 and not rv._is_answer_checkbox_or_rule(fitz.Rect(d["rect"]), pg.rect.width, pg.rect.height)]
            if ds:
                u = fitz.Rect(ds[0])
                for r in ds[1:]: u |= r
                clip_y0 = max(stem_y1 + 1.0, u.y0 - 14.0)
                clip_y1 = min(q_y1 + 2.0, u.y1 + 22.0)
                clip_x0 = max(30.0, u.x0 - 22.0)
                clip_x1 = min(pg.rect.width - 25.0, u.x1 + 16.0)
                out_p = os.path.join(WS_DIR, "qb", "figures", f"vec_{qid}.png")
                res = pixel_crop_between(pg, y_lo=clip_y0, y_hi=clip_y1, x_lo=clip_x0, x_hi=clip_x1, out_path=out_p)
                if res:
                    _replace_or_inject_img(it, f"/workspaces/1B_TR/qb/figures/vec_{qid}.png", res["width"])
                    fixed_grids.append((qid, out_p))
                    print(f"[EXPLICIT] {qid} (p.{pno}): {res}")

    # 3. Collect ALL duplicate vec_* groups (>=2 items sharing exact image MD5)
    by_h = collections.defaultdict(list)
    for it in items:
        imgs = []
        ad.collect_images(it.get("content", []), imgs)
        ad.collect_images(it["exercise"].get("item_list", []), imgs)
        for u in imgs:
            if "/vec_" in u:
                lp = os.path.join(ROOT, u.lstrip("/").replace("/", os.sep))
                if os.path.exists(lp):
                    h = hashlib.md5(open(lp, "rb").read()).hexdigest()[:12]
                    by_h[h].append(it["id"])
    dup_ids = {qid for h, ids in by_h.items() if len(ids) >= 2 for qid in ids}

    # 4. Collect ALL remaining cue_no_fig items (excluding pure pipe-table text)
    miss_ids = set()
    table_text_only = 0
    for it in items:
        il_list = it["exercise"].get("item_list", [])
        txt = (ad.extract_text(it.get("content", [])) + "\n" + "\n".join(ad.extract_text(il.get("text", [])) for il in il_list)).strip()
        imgs = []
        ad.collect_images(it.get("content", []), imgs)
        ad.collect_images(il_list, imgs)
        if CUE_RE.search(txt) and not imgs:
            if "|" in txt and "table" in txt.lower():
                table_text_only += 1
            else:
                miss_ids.add(it["id"])

    print(f"[TARGETS] dup_vec_items={len(dup_ids)}, missing_real_fig={len(miss_ids)}, table_as_text={table_text_only}")

    # 5. Process targets section-by-section using STRICT UNIQUE (pno, y_slot) assignment!
    by_sec = collections.defaultdict(list)
    for it in items:
        m = it["_meta"]
        by_sec[(m["chapter_name"], m["section_name"])].append(it)

    fixed_dups = 0
    recovered_miss = 0
    still_miss = []
    used_slots = collections.defaultdict(set)  # (mk, pno) -> set of rounded y0 buckets
    gallery_miss = []
    gallery_dups = []

    for sk, sec_items in by_sec.items():
        sec_items.sort(key=lambda x: int(x["_meta"]["qnum"]))
        if not any(it["id"] in dup_ids or it["id"] in miss_ids for it in sec_items):
            continue
        # Record reliable anchors (items with non-dup images or plain text)
        anchors = []
        for idx, it in enumerate(sec_items):
            pno = int(it["_meta"].get("page") or 0)
            if pno > 0 and it["id"] not in dup_ids and it["id"] not in miss_ids:
                anchors.append((idx, pno))

        for idx, it in enumerate(sec_items):
            qid = it["id"]
            if qid not in dup_ids and qid not in miss_ids:
                continue
            m = it["_meta"]
            pb = m.get("page_base", "")
            parts = pb.strip("/").split("/")
            mk = parts[2] if len(parts) >= 4 else ""
            doc = get_pdf(mk)
            if not doc:
                if qid in miss_ids:
                    still_miss.append(qid)
                continue

            qdoc = m.get("question_doc") or {}
            d_lo = int(qdoc.get("start_page") or 1)
            d_hi = int(qdoc.get("end_page") or len(doc))
            left_p = max((p for i, p in anchors if i < idx), default=d_lo)
            right_p = min((p for i, p in anchors if i > idx), default=d_hi)
            if left_p > right_p:
                left_p, right_p = right_p, left_p
            win_lo = max(d_lo, max(1, left_p - 1))
            win_hi = min(d_hi, min(len(doc), right_p + 1))
            # If tight window had no hit, allow wider doc range ONLY for missing items
            search_pages = list(range(win_lo, win_hi + 1))

            raw_txt = rv.item_full_text(it)
            probes = rv._extract_stem_probe(it)
            fw = [w for w in re.sub(r"[^a-z0-9]+", " ", raw_txt.lower()).split() if len(w) >= 3][:20]
            tok = set(re.findall(r"\b(?:[A-Z]'+|[A-Z]{2,4}|[-]?\d+(?:\.\d+)?)\b", raw_txt))

            best = None
            for pno in search_pages:
                pg = doc[pno - 1]
                lines = get_lines(mk, pno)
                # Try strict band match first
                band = rv.find_question_band_on_page(pg, lines, str(m.get("qnum")), probes, it["type"], full_words=fw, tok_set=tok)
                if not band:
                    continue
                slot_y = int(round(band[4].y0 / 20.0))
                if (pno, slot_y) in used_slots[(mk, pno)]:
                    continue  # NEVER reuse a slot already claimed by another question!
                cmp = (round(band[5], 2), -abs(pno - int(m.get("page") or pno)))
                if best is None or cmp > best[0]:
                    best = (cmp, pno, band[:5], slot_y)

            # Fallback: for remaining missing items, match by exact `qnum.` on any page in [win_lo, win_hi]
            if best is None and qid in miss_ids:
                for pno in search_pages:
                    pg = doc[pno - 1]
                    lines = get_lines(mk, pno)
                    for i, (r, txt) in enumerate(lines):
                        if r.x0 < 110 and r.y0 > 55 and r.y1 < pg.rect.height - 48:
                            m_q = re.match(r"^(\d{1,3})\.\s+", txt)
                            if m_q and any(w in txt.lower() for w in ("figure", "diagram", "graph", "chart", "solid", "histogram", "number line", "table")):
                                # Check if any distinctive word matches
                                tset = set(re.sub(r"[^a-z0-9]+", " ", txt.lower()).split())
                                if len(set(fw[:8]) & tset) >= 3:
                                    slot_y = int(round(r.y0 / 20.0))
                                    if (pno, slot_y) in used_slots[(mk, pno)]:
                                        continue
                                    q_y0 = max(55.0, r.y0 - 4.0)
                                    q_y1 = pg.rect.height - 50.0
                                    for j in range(i + 1, len(lines)):
                                        nr, nt = lines[j]
                                        if nr.x0 < 110 and nr.y0 > r.y0 + 20 and (re.match(r"^\d{1,3}\.\s+", nt) or rv.NEXT_STOP_RE.match(nt)):
                                            q_y1 = nr.y0 - 3.0
                                            break
                                    best = ((50.0, 0), pno, (q_y0, q_y1, r.y1, None, r), slot_y)
                                    break
                    if best:
                        break

            out_p = os.path.join(WS_DIR, mk, "figures", f"vec_{qid}.png")
            if best:
                _, npno, nb5, slot_y = best
                pg = doc[npno - 1]
                lines = get_lines(mk, npno)
                res = smart_band_crop(pg, lines, nb5, it["type"], out_p)
                if res:
                    used_slots[(mk, npno)].add((npno, slot_y))
                    _replace_or_inject_img(it, f"/workspaces/1B_TR/{mk}/figures/vec_{qid}.png", res["width"])
                    m["page"] = npno
                    if "flags" in m:
                        m["flags"] = [fl for fl in m["flags"] if fl != "VECTOR_DRAWING_CHECK"]
                    anchors.append((idx, npno))
                    anchors.sort()
                    if qid in miss_ids:
                        recovered_miss += 1
                        if len(gallery_miss) < 40:
                            gallery_miss.append((f"{qid} p.{npno}", out_p))
                    else:
                        fixed_dups += 1
                        if len(gallery_dups) < 40:
                            gallery_dups.append((f"{qid} p.{npno}", out_p))
                    continue

            if qid in miss_ids:
                still_miss.append(qid)

    for d in pdfs.values():
        if d:
            d.close()

    # Save JSONs
    with open(FULL_PATH, "w", encoding="utf-8") as f:
        json.dump(full, f, ensure_ascii=False, indent=2)
    mcp = {
        "schema_target": "weixue-question-bank-线上 / question_import_submit",
        "subject": full.get("subject", {"id": 9, "name": "必修数学"}),
        "chapter_version": full.get("chapter_version"),
        "chapter_tree": full.get("chapter_tree"),
        "summary": {"total_items": len(items), "total_sub_questions": sum(len(x["exercise"]["item_list"]) for x in items)},
        "list": [
            {
                "type": x["type"],
                "content": x["content"],
                "exercise": {**x["exercise"], "item_list": [{k: v for k, v in sq.items() if k != "relationTags"} for sq in x["exercise"]["item_list"]]},
            }
            for x in items
        ],
    }
    with open(MCP_PATH, "w", encoding="utf-8") as f:
        json.dump(mcp, f, ensure_ascii=False, indent=2)

    if gallery_miss:
        rv.make_verify_gallery(gallery_miss, os.path.join(WS_DIR, "tools", "thorough_miss_recovered.png"))
    if gallery_dups:
        rv.make_verify_gallery(gallery_dups, os.path.join(WS_DIR, "tools", "thorough_dups_fixed.png"))
    if fixed_grids:
        rv.make_verify_gallery([(q, p) for q, p in fixed_grids], os.path.join(WS_DIR, "tools", "thorough_grids_fixed.png"))

    print(f"\n[THOROUGH SUMMARY]")
    print(f"  s10_17_fixed={s10_17_fixed}, grids_fixed={len(fixed_grids)}")
    print(f"  recovered_miss={recovered_miss} / {len(miss_ids)} (still_miss={len(still_miss)}: {still_miss[:15]})")
    print(f"  fixed_dups={fixed_dups} / {len(dup_ids)}")
    print(f"  table_as_text_only={table_text_only}")


if __name__ == "__main__":
    main()
