# -*- coding: utf-8 -*-
"""Prepare 0-1000 ruler grid pages for all 52 SKIP_NO_SOL solution vector diagrams."""
import json
import pathlib
import fitz
from PIL import Image, ImageDraw, ImageFont

WS = pathlib.Path("workspaces/2B_TR")
SKIP_PATH = WS / "verify_sheets" / "skip_no_sol.json"
OUT_DIR = WS / "grid_pages" / "sol_grids"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def mod_from_id(qid: str) -> str:
    for p in ("further_practice", "lesson_ws", "prep_ws", "test_paper", "dse_ws", "bridging_ex", "exam", "qb", "wb"):
        if qid.startswith(p + "_"):
            return p
    raise ValueError(qid)


def render_grid_page(pdf_path: pathlib.Path, page_1idx: int, out_path: pathlib.Path):
    doc = fitz.open(str(pdf_path))
    if page_1idx < 1 or page_1idx > len(doc):
        doc.close()
        return False
    pix = doc[page_1idx - 1].get_pixmap(matrix=fitz.Matrix(2.0, 2.0), alpha=False)
    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    doc.close()
    W, H = im.size
    draw = ImageDraw.Draw(im)
    # 0-1000 ruler grid (every 50 major blue, every 10 light cyan)
    for g in range(10, 1000, 10):
        x = int(round(g / 1000.0 * W))
        y = int(round(g / 1000.0 * H))
        if g % 50 == 0:
            draw.line([(x, 0), (x, H)], fill=(50, 130, 230), width=2)
            draw.line([(0, y), (W, y)], fill=(50, 130, 230), width=2)
            draw.text((x + 2, 4), str(g), fill=(210, 20, 20))
            draw.text((x + 2, H - 18), str(g), fill=(210, 20, 20))
            draw.text((4, y + 2), str(g), fill=(210, 20, 20))
            draw.text((W - 32, y + 2), str(g), fill=(210, 20, 20))
        else:
            draw.line([(x, 0), (x, H)], fill=(215, 232, 250), width=1)
            draw.line([(0, y), (W, y)], fill=(215, 232, 250), width=1)
    im.save(out_path, optimize=True)
    return True


def main():
    skips = json.loads(SKIP_PATH.read_text("utf-8"))
    pages_needed = {}
    # Check each skip item's PDF page(s) where Solution actually appears
    doc_cache = {}
    resolved = []
    for x in skips:
        mod = mod_from_id(x["id"])
        pdf_path = WS / mod / "merged_source.pdf"
        if mod not in doc_cache:
            doc_cache[mod] = fitz.open(str(pdf_path))
        doc = doc_cache[mod]
        base_p = x["ana_page"] or x["ans_page"] or x["page"]
        # Determine actual doc end page from ana_doc/ans_doc/q_doc
        dinfo = x.get("ana_doc") or x.get("ans_doc") or x.get("q_doc") or {}
        sp = dinfo.get("start_page") or base_p
        ep = dinfo.get("end_page") or base_p
        # For LessonWS / WB / FP / TestPaper / Bridging, check base_p and base_p+1 (or all pages in range if small)
        cand_pages = [base_p]
        if base_p + 1 <= ep:
            # Check if Solution or drawings continue onto next page (especially QB 9.6 or LessonWS 9.6 where all 6 Qs share a Sol doc!)
            cand_pages.append(base_p + 1)
        # For LessonWS 9.6 (start..end is usually 2-4 pages), include entire sol doc range!
        if dinfo and (ep - sp) <= 5 and ("9.6" in (dinfo.get("label") or "") or "12." in (dinfo.get("label") or "") or "Sol" in (dinfo.get("label") or "")):
            cand_pages = list(range(max(sp, base_p), ep + 1))
        # Deduplicate & check which pages actually have vector drawings or images
        chosen = []
        for p in sorted(set(cand_pages)):
            if 1 <= p <= len(doc):
                pg = doc[p - 1]
                nd = len(pg.get_drawings())
                ni = len(pg.get_images())
                if nd > 0 or ni > 0:
                    chosen.append((p, nd, ni))
                    pages_needed.setdefault((mod, p), []).append(f"{x['id']}_sq{x['sort']}")
        resolved.append({**x, "mod": mod, "cand_pages": chosen})
        print(f"  {x['id']} sq{x['sort']} | base={base_p} ({sp}..{ep}) | cands={chosen}")

    for d in doc_cache.values():
        d.close()

    print(f"\nTotal distinct solution grid pages to render: {len(pages_needed)}")
    manifest = []
    for (mod, p), qids in sorted(pages_needed.items()):
        out_p = OUT_DIR / f"{mod}_p{p:04d}.png"
        render_grid_page(WS / mod / "merged_source.pdf", p, out_p)
        manifest.append({"mod": mod, "page": p, "grid": str(out_p), "qids": sorted(set(qids))})
        print(f"  Rendered {out_p.name} for {sorted(set(qids))}")

    (OUT_DIR / "sol_grid_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), "utf-8")
    (OUT_DIR / "sol_resolved.json").write_text(json.dumps(resolved, indent=2, ensure_ascii=False), "utf-8")


if __name__ == "__main__":
    main()
