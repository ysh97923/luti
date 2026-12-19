import os
import fitz
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF_PATH = os.path.join(ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 1A.pdf")
PAGES_3X = os.path.join(ROOT, "workspaces", "1A", "pages_3x")

_DOC_CACHE = {}


def set_source(pdf_path: str, pages_3x_dir: str = None):
    """Switch active PDF / rendered 3x pages directory for multi-book pipelines."""
    global PDF_PATH, PAGES_3X
    PDF_PATH = pdf_path
    if pages_3x_dir:
        PAGES_3X = pages_3x_dir


def _get_doc():
    if PDF_PATH not in _DOC_CACHE:
        _DOC_CACHE[PDF_PATH] = fitz.open(PDF_PATH)
    return _DOC_CACHE[PDF_PATH]


def render_3x_lanczos_refined(page_num: int, rect_pt: tuple = None) -> Image.Image:
    """
    True 3x refinement from source PDF:
    1) Extract native 1x region;
    2) Upscale 3.0x with LANCZOS;
    3) Edge-preserving JPEG deblocking in smooth fills while leaving crisp ink/lines untouched;
    4) Near-white paper halo cleanup (removes faint >240 gray JPEG ringing around text on white paper
       while preserving colored/shaded fills);
    5) Ink-selective unsharp enhancement + gentle contrast.
    """
    doc = _get_doc()
    pg = doc[page_num - 1]
    clip = fitz.Rect(*rect_pt) if rect_pt else None
    pix1 = pg.get_pixmap(matrix=fitz.Matrix(1.0, 1.0), clip=clip, alpha=False)
    im1 = Image.frombytes("RGB", [pix1.width, pix1.height], pix1.samples)

    w3, h3 = im1.width * 3, im1.height * 3
    im3 = im1.resize((w3, h3), Image.Resampling.LANCZOS)
    arr = np.array(im3, dtype=np.float32)

    smooth = np.array(im3.filter(ImageFilter.BoxBlur(radius=1.6)), dtype=np.float32)
    grad = np.max(np.abs(arr - smooth), axis=2, keepdims=True)
    flat_w = np.clip((24.0 - grad) / 16.0, 0.0, 1.0)
    deblocked = arr * (1.0 - 0.75 * flat_w) + smooth * (0.75 * flat_w)

    luma = np.mean(deblocked, axis=2, keepdims=True)
    chroma = np.max(deblocked, axis=2, keepdims=True) - np.min(deblocked, axis=2, keepdims=True)
    white_w = np.clip((luma - 238.0) / 12.0, 0.0, 1.0) * np.clip((10.0 - chroma) / 6.0, 0.0, 1.0)
    deblocked = deblocked * (1.0 - white_w) + 255.0 * white_w

    clean_im = Image.fromarray(np.clip(deblocked, 0, 255).astype(np.uint8), "RGB")
    clean_im = clean_im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=160, threshold=10))
    clean_im = ImageEnhance.Contrast(clean_im).enhance(1.05)
    return clean_im


def _remove_tiny_edge_specks(roi: np.ndarray, bg: np.ndarray, color_thresh: int, border_band: int = 18):
    """Remove tiny isolated specks strictly inside the outer border_band."""
    diff = np.max(np.abs(roi.astype(np.int16) - bg.astype(np.int16)), axis=2)
    rh, rw = diff.shape
    if rh < border_band * 3 or rw < border_band * 3:
        return roi
    out = roi.copy()
    fg = diff > color_thresh
    for y_sl, x_sl in [
        (slice(0, 4), slice(None)),
        (slice(rh - 4, rh), slice(None)),
        (slice(None), slice(0, 4)),
        (slice(None), slice(rw - 4, rw)),
    ]:
        if np.sum(fg[y_sl, x_sl]) <= 6:
            out[y_sl, x_sl] = bg
    return out


def smart_crop_3x(
    page_num: int,
    bbox_norm: list,
    out_path: str,
    pad: int = 30,
    color_thresh: int = 18,
    erase_rects: list = None,
    use_lanczos_refine: bool = True,
):
    """Crop a diagram at true 3x Lanczos + deblock + white-halo refinement with ink-margin check."""
    doc = _get_doc()
    pg = doc[page_num - 1]
    pw, ph = pg.rect.width, pg.rect.height

    x1_n, y1_n, x2_n, y2_n = bbox_norm
    mx, my = 18.0, 18.0
    rx1_n = max(0.0, x1_n - mx)
    ry1_n = max(0.0, y1_n - my)
    rx2_n = min(1000.0, x2_n + mx)
    ry2_n = min(1000.0, y2_n + my)

    if use_lanczos_refine:
        rect_pt = (rx1_n / 1000.0 * pw, ry1_n / 1000.0 * ph, rx2_n / 1000.0 * pw, ry2_n / 1000.0 * ph)
        patch = render_3x_lanczos_refined(page_num, rect_pt=rect_pt)
        W_full, H_full = int(round(pw * 3)), int(round(ph * 3))
        off_x = int(round(rect_pt[0] * 3))
        off_y = int(round(rect_pt[1] * 3))
        sx1 = max(0, int(round(x1_n / 1000.0 * W_full)) - off_x)
        sy1 = max(0, int(round(y1_n / 1000.0 * H_full)) - off_y)
        sx2 = min(patch.width, int(round(x2_n / 1000.0 * W_full)) - off_x)
        sy2 = min(patch.height, int(round(y2_n / 1000.0 * H_full)) - off_y)
    else:
        p_path = os.path.join(PAGES_3X, f"p{page_num:03d}.png")
        patch = Image.open(p_path).convert("RGB")
        W_full, H_full = patch.size
        off_x, off_y = 0, 0
        sx1 = max(0, int(x1_n / 1000.0 * W_full))
        sy1 = max(0, int(y1_n / 1000.0 * H_full))
        sx2 = min(W_full, int(x2_n / 1000.0 * W_full))
        sy2 = min(H_full, int(y2_n / 1000.0 * H_full))

    roi = np.array(patch.crop((sx1, sy1, sx2, sy2)), dtype=np.int16)
    rh, rw, _ = roi.shape

    border = np.concatenate([
        roi[0:3, :, :].reshape(-1, 3),
        roi[-3:, :, :].reshape(-1, 3),
        roi[:, 0:3, :].reshape(-1, 3),
        roi[:, -3:, :].reshape(-1, 3),
    ], axis=0)
    bg = np.median(border, axis=0).astype(np.uint8)

    if erase_rects:
        for ex1_n, ey1_n, ex2_n, ey2_n in erase_rects:
            ex1 = max(0, int(round(ex1_n / 1000.0 * W_full)) - off_x - sx1)
            ey1 = max(0, int(round(ey1_n / 1000.0 * H_full)) - off_y - sy1)
            ex2 = min(rw, int(round(ex2_n / 1000.0 * W_full)) - off_x - sx1)
            ey2 = min(rh, int(round(ey2_n / 1000.0 * H_full)) - off_y - sy1)
            if ex2 > ex1 and ey2 > ey1:
                roi[ey1:ey2, ex1:ex2, :] = bg

    roi_u8 = _remove_tiny_edge_specks(roi.astype(np.uint8), bg, color_thresh)
    diff = np.max(np.abs(roi_u8.astype(np.int16) - bg.astype(np.int16)), axis=2)
    mask = diff > color_thresh
    ys, xs = np.where(mask)

    margins = (int(xs.min()), int(ys.min()), int(rw - 1 - xs.max()), int(rh - 1 - ys.max())) if len(xs) > 20 else (0, 0, 0, 0)

    if len(xs) > 20 and len(ys) > 20:
        rx1 = max(0, int(xs.min()) - pad)
        ry1 = max(0, int(ys.min()) - pad)
        rx2 = min(rw, int(xs.max()) + 1 + pad)
        ry2 = min(rh, int(ys.max()) + 1 + pad)
    else:
        rx1, ry1, rx2, ry2 = 0, 0, rw, rh

    cropped = Image.fromarray(roi_u8[ry1:ry2, rx1:rx2], "RGB")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    cropped.save(out_path, "PNG", optimize=True)

    bx1 = off_x + sx1 + rx1
    by1 = off_y + sy1 + ry1
    bx2 = off_x + sx1 + rx2
    by2 = off_y + sy1 + ry2
    return {
        "page": page_num,
        "page_size": (W_full, H_full),
        "search_box": (off_x + sx1, off_y + sy1, off_x + sx2, off_y + sy2),
        "crop_box": (bx1, by1, bx2, by2),
        "crop_size": cropped.size,
        "ink_margins": margins,
        "out_path": out_path,
    }


def make_verification_sheets(specs_with_info: list, out_prefix: str, per_sheet: int = 8):
    sheets = []
    page_cache = {}
    for s_idx in range(0, len(specs_with_info), per_sheet):
        chunk = specs_with_info[s_idx:s_idx + per_sheet]
        row_h = 260
        W_sheet = 1600
        sheet = Image.new("RGB", (W_sheet, row_h * len(chunk)), (250, 250, 252))
        draw = ImageDraw.Draw(sheet)

        for r_i, item in enumerate(chunk):
            y_off = r_i * row_h
            info = item["info"]
            pno = info["page"]
            if pno not in page_cache:
                p_path = os.path.join(PAGES_3X, f"p{pno:03d}.png")
                page_cache[pno] = Image.open(p_path).convert("RGB")
            p_im = page_cache[pno]

            bx1, by1, bx2, by2 = info["crop_box"]
            sx1, sy1, sx2, sy2 = info["search_box"]
            cx1 = max(0, min(sx1, bx1) - 140)
            cy1 = max(0, min(sy1, by1) - 140)
            cx2 = min(p_im.width, max(sx2, bx2) + 140)
            cy2 = min(p_im.height, max(sy2, by2) + 140)
            ctx = p_im.crop((cx1, cy1, cx2, cy2))
            ctx_draw = ImageDraw.Draw(ctx)
            ctx_draw.rectangle([bx1 - cx1, by1 - cy1, bx2 - cx1, by2 - cy1], outline=(230, 30, 30), width=6)

            ctx.thumbnail((540, row_h - 20), Image.Resampling.LANCZOS)
            crop_im = Image.open(info["out_path"]).convert("RGB")
            crop_im.thumbnail((540, row_h - 20), Image.Resampling.LANCZOS)

            sheet.paste(ctx, (16, y_off + 10))
            sheet.paste(crop_im, (580, y_off + 10))

            m = info.get("ink_margins", (0, 0, 0, 0))
            flag = " [EDGE_CLIP_RISK]" if min(m) < 4 else ""
            txt = (
                f"ID: {item['id']} | p.{pno}{flag}\n"
                f"File: {os.path.basename(info['out_path'])} ({info['crop_size'][0]}x{info['crop_size'][1]})\n"
                f"Margins(L,T,R,B): {m}\n"
                f"Stem: {item['stem'][:140]}"
            )
            draw.text((1140, y_off + 20), txt, fill=(200, 20, 20) if flag else (20, 20, 30))
            draw.line([(0, y_off + row_h - 1), (W_sheet, y_off + row_h - 1)], fill=(210, 214, 220), width=2)

        out_sheet = f"{out_prefix}_{s_idx // per_sheet + 1:02d}.png"
        os.makedirs(os.path.dirname(out_sheet), exist_ok=True)
        sheet.save(out_sheet)
        sheets.append(out_sheet)
    return sheets
