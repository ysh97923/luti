# -*- coding: utf-8 -*-
"""Second-pass recovery for audit cue_no_fig items missed by recover_vector_figures.

Main recovery already searches the whole question_doc range; misses come from
(a) anchor score < 95 (latex-heavy stems -> sparse plain-text probes),
(b) figure stacked ABOVE the stem first line (band starts at anchor).
This pass: richer probes (incl. latex text), relaxed anchor fallback,
and an above-anchor band retry. Skips table-cue items whose stem already
contains the table as text, and generic 'the solid' mentions with no figure ref.
Saves crops as vec2_<id>.png, injects like recovery, regenerates MCP list from
full_book (same sync method as recover_vector_figures.main), builds a gallery.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
import fitz
import recover_vector_figures as R
from audit_dataset import extract_text, collect_images

ROOT = R.ROOT
WS = os.path.join(ROOT, "workspaces", "3A_TR")
BOOK = "3A_TR"

CUE_RE = re.compile(
    r"\b(in the figure|as shown|number line below|table below|following table|"
    r"shown on the right|diagram below|solids below|following (?:plane )?figures?|"
    r"following polygons?|diagram shows|graph shows|chart shows|the figure shows|"
    r"the figure below|the solid\b|the histogram\b|which of the following figures)\b", re.I)


def item_text(it):
    parts = [extract_text(it.get("content", []))]
    for il in it["exercise"].get("item_list", []):
        parts.append(extract_text(il.get("text", [])))
    return "\n".join(parts)


def has_image(it):
    imgs = []
    collect_images(it.get("content", []), imgs)
    collect_images(it["exercise"].get("item_list", []), imgs)
    return bool(imgs)


def fallback_band(pg, lines, full_words):
    """Best token-overlap line (any) with recall>=0.45; band below it."""
    fw = set(full_words[:14])
    if not fw:
        return None
    best = None
    for i, (r, txt) in enumerate(lines):
        if r.y1 < 55 or r.y0 > pg.rect.height - 48:
            continue
        combo = set(w for w in re.sub(r"[^a-z0-9]+", " ", txt.lower()).split() if len(w) >= 3)
        nxt = lines[i + 1][1] if i + 1 < len(lines) else ""
        combo |= set(w for w in re.sub(r"[^a-z0-9]+", " ", nxt.lower()).split() if len(w) >= 3)
        recall = len(fw & combo) / max(1, len(fw))
        bonus = 0.2 if re.match(r"^\d{1,3}\.\s*", txt) else 0.0
        sc = recall + bonus
        if best is None or sc > best[0]:
            best = (sc, i, r)
    if best and best[0] >= 0.55:
        _, i, r = best
        # walk back to qstart line if adjacent above
        start_i, start_r = i, r
        if not re.match(r"^\d{1,3}\.\s*", lines[i][1]) and i > 0:
            pr, ptxt = lines[i - 1]
            if re.match(r"^\d{1,3}\.\s*", ptxt) and abs(r.y0 - pr.y1) < 22:
                start_i, start_r = i - 1, pr
        q_y1 = pg.rect.height - 50.0
        for j in range(start_i + 1, len(lines)):
            rj, tj = lines[j]
            if re.match(r"^(\d{1,3})\.\s+", tj) and rj.x0 < 120 and rj.y0 > start_r.y0 + 18:
                q_y1 = min(q_y1, rj.y0 - 4.0)
                break
            if R.NEXT_STOP_RE.match(tj):
                q_y1 = min(q_y1, rj.y0 - 2.0)
                break
        return (max(55.0, start_r.y0 - 4.0), q_y1, start_r.y1, None, start_r)
    return None


def main():
    full = json.load(open(os.path.join(WS, "full_book_items.json"), encoding="utf-8"))
    items = full["items"]
    pdfs = {}

    def get_pdf(mod):
        if mod not in pdfs:
            pp = os.path.join(WS, mod, "merged_source.pdf")
            pdfs[mod] = fitz.open(pp) if os.path.exists(pp) else None
        return pdfs[mod]

    targets, skipped = [], []
    for it in items:
        if has_image(it):
            continue
        stem = item_text(it)
        m = CUE_RE.search(stem)
        if not m:
            continue
        cue = m.group(0).lower()
        if cue in ("table below", "following table") and "|" in stem:
            skipped.append((it["id"], "table_in_stem"))
            continue
        if cue == "the solid" and "figure" not in stem.lower():
            skipped.append((it["id"], "generic_solid"))
            continue
        targets.append(it)
    print(f"cue_no_fig targets={len(targets)} skipped={len(skipped)} {skipped}")

    recovered, missed, gallery = [], [], []
    for it in targets:
        meta = it["_meta"]
        mod = (meta.get("page_base") or "").strip("/").split("/")[2]
        doc = get_pdf(mod)
        if not doc:
            missed.append((it["id"], "no_pdf"))
            continue
        qdoc = meta.get("question_doc") or {}
        p_main = int(meta.get("page") or 0)
        p_lo = int(qdoc.get("start_page") or p_main)
        p_hi = int(qdoc.get("end_page") or p_main)
        pages = [p_main] + [p for p in range(p_lo, p_hi + 1) if p != p_main and 1 <= p <= len(doc)]

        raw = item_text(it)
        probes = R._extract_stem_probe(it)
        # richer probes incl latex
        words = [w for w in re.sub(r"[^a-z0-9]+", " ", raw.lower()).split() if len(w) >= 3]
        if len(words) >= 6:
            probes.append(" ".join(words[:6]))
        full_words = words[:20]
        tok_set = set(re.findall(r"\b(?:[A-Z]'+|[A-Z]{2,4}|[-]?\d+(?:\.\d+)?)\b", raw))

        hit = None
        for pno in pages:
            pg = doc[pno - 1]
            lines = R._line_spans_by_y(pg)
            band = R.find_question_band_on_page(pg, lines, str(meta.get("qnum")), probes, it.get("type", ""), full_words=full_words, tok_set=tok_set)
            if band:
                band5 = band[:5]
            else:
                band5 = fallback_band(pg, lines, full_words)
            if not band5:
                continue
            out_name = f"vec2_{it['id']}.png"
            out_path = os.path.join(WS, mod, "figures", out_name)
            res = R.crop_vector_diagram_from_band(pg, lines, band5, out_path)
            if not res:
                # retry: figure stacked ABOVE stem line
                q_y0, q_y1, stem_max_y1, opt_y0, start_r = band5
                band_up = (max(55.0, start_r.y0 - 270.0), start_r.y0 + 30.0, stem_max_y1, None, start_r)
                res = R.crop_vector_diagram_from_band(pg, lines, band_up, out_path)
                if res:
                    res["mode"] = "above"
            if res:
                hit = (res, pno, out_path)
                break
        if hit:
            res, pno, out_path = hit
            src_url = f"/workspaces/{BOOK}/{mod}/figures/{res['file']}"
            R.inject_figure_block(it, src_url, res["width"])
            if "flags" in meta:
                meta["flags"] = [f for f in meta["flags"] if f != "VECTOR_DRAWING_CHECK"]
            meta["page"] = pno
            recovered.append((it["id"], mod, pno, res.get("mode", "below"), res["size"]))
            gallery.append((f"{meta.get('section_name','')[:22]} Q{meta.get('qnum')} p.{pno}", out_path))
        else:
            missed.append((it["id"], "no_crop"))

    for d in pdfs.values():
        if d:
            d.close()
    print(f"RECOVERED {len(recovered)}")
    for r in recovered:
        print("  OK", r)
    print(f"MISSED {len(missed)}")
    for r in missed:
        print("  MISS", r)

    if recovered:
        with open(os.path.join(WS, "full_book_items.json"), "w", encoding="utf-8") as f:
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
        with open(os.path.join(WS, "full_book_mcp_import.json"), "w", encoding="utf-8") as f:
            json.dump(mcp, f, ensure_ascii=False, indent=2)
        print("saved full_book + mcp (regenerated from full)")
    if gallery:
        R.make_verify_gallery(gallery, os.path.join(WS, "tools", "vec2_gallery.png"))


if __name__ == "__main__":
    main()
