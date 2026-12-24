"""
On-demand single-.docx renderer for review-app left Document Pane.

Instead of pre-converting hundreds of .docx files upfront, renders ONLY the single
requested .docx via Microsoft Word COM -> vector PDF -> PNG pages into
`workspaces/_docx_preview_cache/<md5>/p001.png ...`, and caches the result on disk.
Prints a single JSON line: {"pagesBaseUrl", "totalPages", "label", "cached"}.
"""
import argparse
import hashlib
import json
import os
import sys
import fitz
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from docx_to_pdf import convert_docx_batch_word_com


def render_single_docx(rel_or_abs: str, target_width: int = 1800, force: bool = False) -> dict:
    src_abs = rel_or_abs if os.path.isabs(rel_or_abs) else os.path.join(ROOT, rel_or_abs.replace("/", os.sep))
    if not os.path.exists(src_abs):
        raise FileNotFoundError(f"DOCX not found: {src_abs}")
    stat = os.stat(src_abs)
    cache_key = hashlib.md5(f"{os.path.abspath(src_abs)}|{stat.st_mtime_ns}|{stat.st_size}".encode("utf-8")).hexdigest()[:16]
    cache_dir = os.path.join(ROOT, "workspaces", "_docx_preview_cache", cache_key)
    meta_path = os.path.join(cache_dir, "meta.json")

    if not force and os.path.exists(meta_path):
        meta = json.load(open(meta_path, encoding="utf-8"))
        if meta.get("totalPages", 0) > 0:
            meta["cached"] = True
            return meta

    os.makedirs(cache_dir, exist_ok=True)
    pdf_path = os.path.join(cache_dir, "doc.pdf")
    convert_docx_batch_word_com([(src_abs, pdf_path)], force=True)

    doc = fitz.open(pdf_path)
    total = len(doc)
    for idx in range(total):
        pg = doc[idx]
        scale = max(2.2, float(target_width) / max(1.0, pg.rect.width))
        pix = pg.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
        im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        im.save(os.path.join(cache_dir, f"p{idx+1:03d}.png"), "PNG", optimize=True)
    doc.close()

    meta = {
        "label": os.path.basename(src_abs),
        "pagesBaseUrl": f"/workspaces/_docx_preview_cache/{cache_key}",
        "totalPages": total,
        "cached": False,
    }
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    return meta


def main():
    parser = argparse.ArgumentParser(description="On-demand single .docx -> cached preview PNGs")
    parser.add_argument("--docx", required=True, help="Relative (to repo root) or absolute .docx path")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    meta = render_single_docx(args.docx, force=args.force)
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()
