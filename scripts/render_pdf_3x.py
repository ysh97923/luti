import argparse
import concurrent.futures
import os
import fitz
from PIL import Image, ImageEnhance, ImageFilter


def render_worker(args):
    pdf_path, start_idx, end_idx, out_dir, target_width, force = args
    doc = fitz.open(pdf_path)
    done = 0
    for idx in range(start_idx, end_idx):
        out_path = os.path.join(out_dir, f"p{idx+1:03d}.png")
        if not force and os.path.exists(out_path) and os.path.getsize(out_path) > 10000:
            done += 1
            continue
        pg = doc[idx]
        scale = max(3.0, float(target_width) / max(1.0, pg.rect.width))
        pix = pg.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
        im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        im = ImageEnhance.Contrast(im).enhance(1.06)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=135, threshold=3))
        im.save(out_path, "PNG", optimize=True)
        done += 1
    return done


def main():
    parser = argparse.ArgumentParser(description="Render PDF pages to high-res 3x refined PNGs (p001.png ...)")
    parser.add_argument("--pdf", required=True, help="Path to source PDF file")
    parser.add_argument("--out", required=True, help="Output directory (e.g. workspaces/1B/pages_3x)")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--target-width", type=int, default=2800, help="Minimum output pixel width (auto-upscales small-rect PDFs)")
    parser.add_argument("--force", action="store_true", help="Overwrite existing rendered PNGs")
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)
    doc = fitz.open(args.pdf)
    total = len(doc)
    doc.close()

    chunk = (total + args.workers - 1) // args.workers
    tasks = [
        (args.pdf, i * chunk, min((i + 1) * chunk, total), args.out, args.target_width, args.force)
        for i in range(args.workers)
        if i * chunk < total
    ]
    total_done = 0
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as ex:
        for c in ex.map(render_worker, tasks):
            total_done += c
    print(f"Rendered 3x refined pages: {total_done}/{total} -> {args.out}")


if __name__ == "__main__":
    main()
