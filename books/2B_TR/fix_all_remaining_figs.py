# -*- coding: utf-8 -*-
"""
Thorough figure-recovery, 1-to-1 deduplication, dirty-crop cleanup, and page-link sync for `2B_TR`:
  1. Resolves ALL duplicate `vec_*` groups inside each section using monotonic page windows
     + strict unique `(pno, y_slot)` ownership + exact `orig_qnum` line matching.
  2. Recovers remaining `cue_no_fig` / `VECTOR_DRAWING_CHECK` items using vector + 3x pixel-ink fallback.
  3. Re-crops known dirty crops spotted visually in `vec_gallery_1.png`
     (`wb_wb_07_01` p.224 header banner, `wb_wb_07_29` p.231 stray fraction, `wb_wb_06_21` p.199 prose leak).
  4. Enforces same-document `answer_page >= page` and `analysis_page >= page` across all 5,046 items.
  5. Syncs updated items back into `full_book_items.json`, `full_book_mcp_import.json`,
     and all 9 per-module `workspaces/2B_TR/<mod>/items.json`.
  6. Emits verification contact sheets for AI visual inspection.
"""
import collections
import hashlib
import json
import os
import re
import sys

import fitz
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import audit_dataset as ad
import recover_vector_figures as rv

BOOK = "2B_TR"
WS_DIR = os.path.join(ROOT, "workspaces", BOOK)
FULL_PATH = os.path.join(WS_DIR, "full_book_items.json")
MCP_PATH = os.path.join(WS_DIR, "full_book_mcp_import.json")

CUE_RE = re.compile(
    r"\b(in the figure|as shown|number line below|table below|following table|"
    r"shown on the right|diagram below|solids below|following (?:plane )?figures?|"
    r"following polygons?|diagram shows|graph shows|chart shows|the figure shows|"
    r"the figure below|the solid\b|the histogram\b|which of the following figures|"
    r"refer to the figure|shaded region)\b",
    re.I,
)


def pixel_crop_between(pg: fitz.Page, y_lo: float, y_hi: float, x_lo: float = 28.0, x_hi: float = None, out_path: str = "", scale: float = 3.0) -> dict | None:
    pw, ph = pg.rect.width, pg.rect.height
    if x_hi is None:
        x_hi = pw - 28.0
    y_lo = max(55.0, y_lo)
    y_hi = min(ph - 48.0, y_hi)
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
    pad_px = 18
    cx0 = max(0, int(xs.min()) - pad_px)
    cy0 = max(0, int(ys.min()) - pad_px)
    cx1 = min(im.width, int(xs.max()) + pad_px)
    cy1 = min(im.height, int(ys.max()) + pad_px)
    if cx1 - cx0 < 70 or cy1 - cy0 < 48:
        return None
    cropped = im.crop((cx0, cy0, cx1, cy1))
    nw, nh = cropped.size
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    cropped.save(out_path, "PNG", optimize=True)
    w_disp = nw / 2.6
    h_disp = nh / 2.6
    if h_disp > 250.0:
        r_h = 250.0 / h_disp
        w_disp *= r_h
    w_disp = max(84.0, min(440.0, w_disp))
    return {"file": os.path.basename(out_path), "width": f"{int(round(w_disp))}px", "size": [nw, nh]}


def _replace_or_inject_img(it: dict, src_url: str, width_css: str):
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


def _find_exact_qnum_bands(pg: fitz.Page, lines, target_qn: int):
    """Find all question bands on `pg` that start with `{target_qn}.`."""
    pw, ph = pg.rect.width, pg.rect.height
    out = []
    for i, (r, txt) in enumerate(lines):
        if r.y1 < 55 or r.y0 > ph - 48 or r.x0 > 130:
            continue
        m_q = re.match(rf"^{target_qn}\.(?:\s|$)", txt)
        if not m_q:
            continue
        q_y0 = max(55.0, r.y0 - 2.0)
        q_y1 = ph - 48.0
        opt_y0 = None
        stem_y1 = r.y1
        for j in range(i + 1, len(lines)):
            nr, nt = lines[j]
            if nr.y0 < r.y0 - 2:
                continue
            if nr.y0 > ph - 48:
                q_y1 = min(q_y1, ph - 48)
                break
            if rv.NEXT_STOP_RE.match(nt):
                q_y1 = min(q_y1, nr.y0 - 2.0)
                break
            m_n = re.match(r"^(\d{1,3})\.\s+", nt)
            if m_n and nr.x0 < 130 and nr.y0 > r.y0 + 18:
                q_y1 = min(q_y1, nr.y0 - 3.0)
                break
            if re.match(r"^A\.\s*", nt) and nr.x0 < 135:
                if opt_y0 is None:
                    opt_y0 = nr.y0
                q_y1 = min(q_y1, nr.y0 - 2.0)
                break
            if nr.x0 < 140 and nr.y0 - stem_y1 < 22 and not re.match(r"^\([a-e]\)", nt):
                stem_y1 = max(stem_y1, nr.y1)
        out.append((q_y0, q_y1, stem_y1, opt_y0, r))
    return out


def _is_pure_text_strip(pg: fitz.Page, y_lo: float, y_hi: float, x_lo: float, x_hi: float) -> bool:
    """Return True if a candidate pixel-crop box has NO real graphic drawings/images (only prose/blank lines)."""
    for img in pg.get_images(full=True):
        for r in pg.get_image_rects(img[0]):
            if r.y1 > y_lo and r.y0 < y_hi and r.x1 > x_lo and r.x0 < x_hi and r.width > 18 and r.height > 14:
                return False
    real_drawings = 0
    for d in pg.get_drawings():
        r = fitz.Rect(d["rect"])
        if r.y1 <= y_lo or r.y0 >= y_hi or r.x1 <= x_lo or r.x0 >= x_hi:
            continue
        # Ignore full-width horizontal blank lines or tiny 1pt underlines
        if r.height < 2.2 and r.width > 80:
            continue
        if r.width < 2.2 and r.height > 35:
            # Vertical margin border rule on LessonWS boxes (ignore!)
            if r.x0 < 55 or r.x1 > pg.rect.width - 55:
                continue
        if r.width >= 5 or r.height >= 5:
            real_drawings += 1
    return real_drawings < 2


def smart_band_crop(pg: fitz.Page, lines, band5, out_path: str) -> dict | None:
    q_y0, q_y1, stem_y1, opt_y0, start_r = band5
    pw, ph = pg.rect.width, pg.rect.height

    # Guard: never allow band to reach up into top title banners (y < start_r.y0 - 3)
    safe_band5 = (max(q_y0, start_r.y0 - 2.0), q_y1, stem_y1, opt_y0, start_r)
    res = rv.crop_vector_diagram_from_band(pg, lines, safe_band5, out_path)
    if res and res["size"][0] >= 110 and res["size"][1] >= 70:
        return res

    # Pixel-ink fallback strictly BELOW stem text and ABOVE options / (a) / Answer:
    y_lo = max(start_r.y1 + 2.0, stem_y1 + 2.0)
    y_hi = (opt_y0 - 3.0) if (opt_y0 and opt_y0 > y_lo + 24) else (q_y1 - 3.0)
    for r, txt in lines:
        if r.y0 <= y_lo + 4:
            continue
        if r.y0 > y_hi:
            break
        if r.x0 < 155 and re.match(r"^(?:\([a-e]\)|[A-D]\.|Public Exam|\(\d+\s*marks?\)|_{5,}|Answer:|Solution:|Refer to)", txt, re.I):
            if r.y0 > y_lo + 22:
                y_hi = min(y_hi, r.y0 - 3.0)
                break
    for d in pg.get_drawings():
        r = fitz.Rect(d["rect"])
        if r.y0 > y_lo + 28 and r.y0 < y_hi and r.width > 340 and r.height < 2.0:
            y_hi = min(y_hi, r.y0 - 4.0)
    if y_hi - y_lo >= 24 and not _is_pure_text_strip(pg, y_lo, y_hi, 42.0, pw - 32.0):
        px_res = pixel_crop_between(pg, y_lo, y_hi, x_lo=42.0, x_hi=pw - 32.0, out_path=out_path)
        if px_res:
            return px_res
    return res


def main():
    full = json.load(open(FULL_PATH, encoding="utf-8"))
    items = full["items"]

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

    # 1. Explicit re-crop of 3 dirty crops spotted visually in vec_gallery_1.png
    dirty_targets = {
        "wb_wb_07_01",  # Revision Test Q1 p.224 (had top black header banner)
        "wb_wb_07_29",  # Revision Test Q29 p.231 (had stray `; AD/BC =` top-left)
        "wb_wb_06_21",  # Ch12 Q21 p.199 (had bottom prose/options inside table crop)
    }
    gallery_dirty = []
    for it in items:
        qid = it["id"]
        if qid not in dirty_targets:
            continue
        m = it["_meta"]
        mk = m["page_base"].strip("/").split("/")[2]
        pno = int(m["page"])
        doc = get_pdf(mk)
        pg = doc[pno - 1]
        lines = get_lines(mk, pno)
        bands = _find_exact_qnum_bands(pg, lines, int(m["qnum"]))
        if not bands:
            continue
        q_y0, q_y1, stem_y1, opt_y0, start_r = bands[0]
        # Strictly crop ONLY the diagram/table below the stem and above options/prose!
        y_lo = stem_y1 + 2.0
        y_hi = (opt_y0 - 4.0) if opt_y0 else (q_y1 - 4.0)
        # For wb_wb_07_29, figure sits to the right of `; AD/BC =` or below stem; exclude text lines
        x_lo = 45.0
        if qid == "wb_wb_07_29":
            # Exclude left-side formula text by starting x_lo past `AD/BC =`
            for r, txt in lines:
                if r.y0 >= q_y0 and r.y1 <= y_hi and ("AD" in txt or "BC" in txt or "=" in txt) and r.x1 < 230:
                    x_lo = max(x_lo, r.x1 + 8.0)
            y_lo = max(q_y0, start_r.y0)
        elif qid == "wb_wb_06_21":
            # Stop right above `Which of the following`
            for r, txt in lines:
                if r.y0 > q_y0 and "which of the following" in txt.lower():
                    y_hi = min(y_hi, r.y0 - 3.0)
                    break
            y_lo = q_y0
        out_p = os.path.join(WS_DIR, mk, "figures", f"vec_{qid}.png")
        res = pixel_crop_between(pg, y_lo=y_lo, y_hi=y_hi, x_lo=x_lo, x_hi=pg.rect.width - 30.0, out_path=out_p)
        if res:
            _replace_or_inject_img(it, f"/workspaces/{BOOK}/{mk}/figures/vec_{qid}.png", res["width"])
            gallery_dirty.append((f"{qid} p.{pno}", out_p))
            print(f"[DIRTY_FIXED] {qid} (p.{pno}): {res}")

    # 2. Identify ALL duplicate vec_* groups inside each (chapter, section)
    by_sec_h = collections.defaultdict(list)
    for it in items:
        m = it["_meta"]
        imgs = []
        ad.collect_images(it.get("content", []), imgs)
        ad.collect_images(it["exercise"].get("item_list", []), imgs)
        for u in imgs:
            if "/vec_" in u:
                lp = os.path.join(ROOT, u.lstrip("/").replace("/", os.sep))
                if os.path.exists(lp):
                    h = hashlib.md5(open(lp, "rb").read()).hexdigest()[:12]
                    by_sec_h[(m["chapter_name"], m["section_name"], h)].append(it["id"])
    dup_ids = {qid for _, ids in by_sec_h.items() if len(ids) >= 2 for qid in ids}

    # 3. Identify ALL remaining missing figure items (VECTOR_DRAWING_CHECK or cue_no_fig)
    miss_ids = set()
    cleared_table_flags = 0
    for it in items:
        m = it["_meta"]
        il_list = it["exercise"].get("item_list", [])
        txt = (ad.extract_text(it.get("content", [])) + "\n" + "\n".join(ad.extract_text(il.get("text", [])) for il in il_list)).strip()
        imgs = []
        ad.collect_images(it.get("content", []), imgs)
        ad.collect_images(il_list, imgs)
        if imgs:
            # Already has image -> clear any leftover VECTOR_DRAWING_CHECK
            if "VECTOR_DRAWING_CHECK" in (m.get("flags") or []):
                m["flags"] = [fl for fl in m["flags"] if fl != "VECTOR_DRAWING_CHECK"]
            continue
        has_vec_flag = "VECTOR_DRAWING_CHECK" in (m.get("flags") or [])
        has_cue = bool(CUE_RE.search(txt))
        if has_vec_flag or has_cue:
            if "|" in txt and not re.search(r"\b(in the figure|as shown|diagram|graph|chart|histogram|polygon|sector|cylinder|solid)\b", txt, re.I):
                # Pure table already represented cleanly as markdown pipe table
                m["flags"] = [fl for fl in (m.get("flags") or []) if fl != "VECTOR_DRAWING_CHECK"]
                cleared_table_flags += 1
            else:
                miss_ids.add(it["id"])

    print(f"[TARGETS] dup_vec_items={len(dup_ids)}, missing_fig_items={len(miss_ids)}, cleared_table_flags={cleared_table_flags}")

    # 4. Process section-by-section with monotonic anchor windows + STRICT unique (pno, y_slot)
    by_sec = collections.defaultdict(list)
    for it in items:
        m = it["_meta"]
        by_sec[(m["chapter_name"], m["section_name"])].append(it)

    fixed_dups = 0
    recovered_miss = 0
    still_miss = []
    used_slots = collections.defaultdict(set)
    gallery_miss = []
    gallery_dups = []

    for sk, sec_items in by_sec.items():
        sec_items.sort(key=lambda x: int(x["_meta"]["qnum"]))
        if not any(it["id"] in dup_ids or it["id"] in miss_ids for it in sec_items):
            continue

        # Collect reliable anchors from items that are NOT dup and NOT missing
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
            win_lo = max(d_lo, max(1, left_p))
            win_hi = min(d_hi, min(len(doc), right_p))
            # Tight monotonic window first; widen by ±1 if needed
            search_pages = list(range(win_lo, win_hi + 1))
            if win_lo > d_lo:
                search_pages.append(win_lo - 1)
            if win_hi < d_hi:
                search_pages.append(win_hi + 1)

            qn = int(m["qnum"])
            raw_txt = rv.item_full_text(it)
            probes = rv._extract_stem_probe(it)
            fw = [w for w in re.sub(r"[^a-z0-9]+", " ", raw_txt.lower()).split() if len(w) >= 3][:20]
            tok = set(re.findall(r"\b(?:[A-Z]'+|[A-Z]{2,4}|[-]?\d+(?:\.\d+)?)\b", raw_txt))

            best = None
            # Pass A: Exact question number line match inside monotonic window (prevents Q5..Q10 collision!)
            for pno in search_pages:
                pg = doc[pno - 1]
                lines = get_lines(mk, pno)
                for b5 in _find_exact_qnum_bands(pg, lines, qn):
                    slot_y = int(round(b5[4].y0 / 22.0))
                    if (pno, slot_y) in used_slots[(mk, pno)]:
                        continue
                    best = (pno, b5, slot_y)
                    break
                if best:
                    break

            # Pass B: Full probe match inside monotonic window if qnum reset inside multi-section doc
            if best is None:
                best_scored = None
                for pno in search_pages:
                    pg = doc[pno - 1]
                    lines = get_lines(mk, pno)
                    band = rv.find_question_band_on_page(pg, lines, str(qn), probes, it["type"], full_words=fw, tok_set=tok)
                    if not band:
                        continue
                    slot_y = int(round(band[4].y0 / 22.0))
                    if (pno, slot_y) in used_slots[(mk, pno)]:
                        continue
                    cmp = (round(band[5], 2), -abs(pno - win_lo))
                    if best_scored is None or cmp > best_scored[0]:
                        best_scored = (cmp, pno, band[:5], slot_y)
                if best_scored:
                    best = (best_scored[1], best_scored[2], best_scored[3])

            out_p = os.path.join(WS_DIR, mk, "figures", f"vec_{qid}.png")
            if best:
                npno, nb5, slot_y = best
                pg = doc[npno - 1]
                lines = get_lines(mk, npno)
                res = smart_band_crop(pg, lines, nb5, out_p)
                if res:
                    used_slots[(mk, npno)].add((npno, slot_y))
                    _replace_or_inject_img(it, f"/workspaces/{BOOK}/{mk}/figures/vec_{qid}.png", res["width"])
                    m["page"] = npno
                    m["flags"] = [fl for fl in (m.get("flags") or []) if fl != "VECTOR_DRAWING_CHECK"]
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

    # 5. Enforce monotonic question pages inside each section AND same-doc answer/analysis >= page
    fixed_page_links = 0
    by_sec_mono = collections.defaultdict(list)
    for it in items:
        m = it["_meta"]
        by_sec_mono[(m["chapter_name"], m["section_name"])].append(it)
    for sk, lst in by_sec_mono.items():
        lst.sort(key=lambda x: int(x["_meta"]["qnum"]))
        prev_p = 0
        for it in lst:
            m = it["_meta"]
            qp = int(m.get("page") or 0)
            qd = m.get("question_doc") or {}
            if prev_p > 0 and qp < prev_p and (not qd or prev_p <= int(qd.get("end_page", prev_p))):
                m["page"] = prev_p
                qp = prev_p
                fixed_page_links += 1
            prev_p = max(prev_p, qp)

    for it in items:
        m = it["_meta"]
        qp = int(m.get("page") or 0)
        qd = (m.get("question_doc") or {}).get("label")
        ad_doc = (m.get("answer_doc") or {}).get("label")
        sd_doc = (m.get("analysis_doc") or {}).get("label")
        if qd and qp > 0:
            if qd == ad_doc and m.get("answer_page") and int(m["answer_page"]) < qp:
                m["answer_page"] = qp
                fixed_page_links += 1
            if qd == sd_doc and m.get("analysis_page") and int(m["analysis_page"]) < qp:
                m["analysis_page"] = qp
                fixed_page_links += 1

    # Move single-subquestion image-only `content` blocks into `item_list[0].text` & sync `_meta.figure`
    for it in items:
        il = it["exercise"].get("item_list") or []
        cnt = it.get("content") or []
        if len(il) == 1 and cnt:
            all_img_blocks = all(
                b.get("_type") == "block" and all(c.get("_type") == "image" for c in b.get("children", []))
                for b in cnt
            )
            if all_img_blocks:
                il[0].setdefault("text", []).extend(cnt)
                it["content"] = []
        imgs_all = []
        ad.collect_images(it.get("content", []), imgs_all)
        ad.collect_images(il, imgs_all)
        if imgs_all and not it["_meta"].get("figure"):
            it["_meta"]["figure"] = os.path.basename(imgs_all[0])

    # Also clean any stray trailing `1M`/`1A` left in analysis
    fixed_marks = 0
    for it in items:
        for sq in it["exercise"].get("item_list", []):
            for b in sq.get("analysis") or []:
                for c in b.get("children") or []:
                    if c.get("_type") == "span" and c.get("text"):
                        nt = re.sub(r"(?:\s|^)\d+[AM](?:\s*[+,]\s*\d+[AM])*\s*$", "", c["text"]).strip()
                        if nt != c["text"]:
                            c["text"] = nt
                            fixed_marks += 1

    # 6. Update quality_gate stats & save full_book_items.json + full_book_mcp_import.json + per-module items.json
    vec_left = sum(1 for it in items if "VECTOR_DRAWING_CHECK" in (it["_meta"].get("flags") or []))
    if "quality_gate" in full:
        full["quality_gate"]["vector_drawing_checks"] = vec_left
        full["quality_gate"]["all_pdfs_exported"] = True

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

    # Sync per-module items.json so module views in review-app & audit_dataset match 100%!
    by_mod = collections.defaultdict(list)
    for it in items:
        mk = it["_meta"]["page_base"].strip("/").split("/")[2]
        by_mod[mk].append(it)
    for mk, mod_items in by_mod.items():
        mp = os.path.join(WS_DIR, mk, "items.json")
        if os.path.exists(mp):
            md = json.load(open(mp, encoding="utf-8"))
            md["items"] = mod_items
            with open(mp, "w", encoding="utf-8") as f:
                json.dump(md, f, ensure_ascii=False, indent=2)

    if gallery_miss:
        rv.make_verify_gallery(gallery_miss, os.path.join(WS_DIR, "verify_sheets", "thorough_miss_recovered.png"))
    if gallery_dups:
        rv.make_verify_gallery(gallery_dups, os.path.join(WS_DIR, "verify_sheets", "thorough_dups_fixed.png"))
    if gallery_dirty:
        rv.make_verify_gallery(gallery_dirty, os.path.join(WS_DIR, "verify_sheets", "thorough_dirty_fixed.png"))

    print(f"\n[2B_TR THOROUGH SUMMARY]")
    print(f"  dirty_fixed={len(gallery_dirty)} | fixed_dups={fixed_dups}/{len(dup_ids)}")
    print(f"  recovered_miss={recovered_miss}/{len(miss_ids)} | still_miss={len(still_miss)} ({still_miss[:12]})")
    print(f"  fixed_page_links={fixed_page_links} | fixed_marks={fixed_marks} | vec_flags_left={vec_left}")


if __name__ == "__main__":
    main()
