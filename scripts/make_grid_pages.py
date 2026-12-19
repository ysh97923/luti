import argparse
import os
from PIL import Image, ImageDraw


def parse_pages(spec: str):
    pages = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            for p in range(int(a), int(b) + 1):
                pages.add(p)
        else:
            pages.add(int(part))
    return sorted(pages)


def make_grid(pages_dir: str, out_dir: str, pno: int):
    src = os.path.join(pages_dir, f"p{pno:03d}.png")
    if not os.path.exists(src):
        raise FileNotFoundError(src)
    im = Image.open(src).convert("RGB")
    im = im.resize((1200, int(1200 * im.height / im.width)), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(im)
    W, H = im.size
    for v in range(50, 1000, 50):
        x = int(v / 1000 * W)
        y = int(v / 1000 * H)
        col = (220, 60, 60) if v % 100 == 0 else (160, 190, 240)
        draw.line([(x, 0), (x, H)], fill=col, width=1)
        draw.line([(0, y), (W, y)], fill=col, width=1)
        if v % 100 == 0:
            draw.text((x + 2, 4), str(v), fill=(200, 0, 0))
            draw.text((4, y + 2), str(v), fill=(200, 0, 0))
    out = os.path.join(out_dir, f"grid_p{pno:03d}.png")
    im.save(out)
    return out


def main():
    parser = argparse.ArgumentParser(description="Overlay 0..1000 coordinate grids onto 3x page PNGs for exact figure cropping.")
    parser.add_argument("--pages-dir", required=True, help="Directory with p001.png ...")
    parser.add_argument("--out", required=True, help="Output directory for grid_pXXX.png")
    parser.add_argument("--pages", required=True, help="Comma/range page list, e.g. 12,15-20,38")
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)
    pages = parse_pages(args.pages)
    for p in pages:
        make_grid(args.pages_dir, args.out, p)
    print(f"Generated {len(pages)} grid pages -> {args.out}")


if __name__ == "__main__":
    main()
