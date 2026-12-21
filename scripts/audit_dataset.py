import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def extract_text(pt):
    if isinstance(pt, str):
        return pt
    if isinstance(pt, list):
        return "\n".join(extract_text(b) for b in pt)
    if isinstance(pt, dict):
        if pt.get("_type") == "latexFormula":
            return pt.get("latex", "")
        if "children" in pt:
            return "".join(extract_text(c) for c in pt["children"])
        return pt.get("text", "")
    return ""


def collect_images(obj, out):
    if isinstance(obj, list):
        for v in obj:
            collect_images(v, out)
    elif isinstance(obj, dict):
        if obj.get("_type") == "image":
            u = obj.get("url") or obj.get("src") or ""
            if u:
                out.append(u)
        for v in obj.values():
            if isinstance(v, (dict, list)):
                collect_images(v, out)


def check_edge_clip(fig_dir: str, thresh: int = 40, min_px: int = 8):
    """Detect figures whose outermost 2px border still contains ink (potential clipped stroke/label)."""
    if not fig_dir or not os.path.isdir(fig_dir):
        return []
    import numpy as np
    from PIL import Image
    clipped = []
    for f in sorted(os.listdir(fig_dir)):
        if not f.endswith(".png"):
            continue
        im = np.array(Image.open(os.path.join(fig_dir, f)).convert("RGB"))
        border = np.concatenate([
            im[0:3, :, :].reshape(-1, 3),
            im[-3:, :, :].reshape(-1, 3),
            im[:, 0:3, :].reshape(-1, 3),
            im[:, -3:, :].reshape(-1, 3),
        ])
        bg = np.median(border, axis=0)
        diff = np.max(np.abs(im.astype(np.float32) - bg), axis=2) > thresh
        edges = {
            "L": int(diff[:, :2].sum()),
            "R": int(diff[:, -2:].sum()),
            "T": int(diff[:2, :].sum()),
            "B": int(diff[-2:, :].sum()),
        }
        hit = {k: v for k, v in edges.items() if v > min_px}
        if hit:
            clipped.append((f, hit))
    return clipped


def audit_items(label: str, items: list, fig_dir: str = None, check_disk_figs: bool = True, check_crops: bool = False):
    ils_total = sum(len(x["exercise"].get("item_list", [])) for x in items)

    by_sec = {}
    for x in items:
        m = x["_meta"]
        sec_key = f"{m.get('chapter_name', '')}::{m.get('node_name', '')}"
        by_sec.setdefault(sec_key, []).append(m["qnum"])

    gaps = []
    for sec, nums in by_sec.items():
        if sorted(nums) != list(range(1, len(nums) + 1)):
            gaps.append((sec, nums))

    stubs = []
    bad_markers = []
    empty_sq = []
    cue_no_fig = []
    ref_urls = []
    missing_files = []

    for x in items:
        il_list = x["exercise"].get("item_list", [])
        top_txt = extract_text(x.get("content", []))
        il_txts = [il.get("plain_text") or extract_text(il.get("text", [])) for il in il_list]
        all_stem_txt = (top_txt + "\n" + "\n".join(il_txts)).strip()
        all_ans_txt = "\n".join(extract_text(il.get("answer", [])) for il in il_list)

        if re.search(r"\[(?:CC|C|DC)\d*\s*#\d+\s*[-–]\s*\d+\]", all_stem_txt):
            stubs.append((x["id"], all_stem_txt[:60]))
        if (
            "?(check" in (all_stem_txt + all_ans_txt).replace(" ", "").lower()
            or "check p." in (all_stem_txt + all_ans_txt).lower()
            or "todo" in (all_stem_txt + all_ans_txt).lower()
        ):
            bad_markers.append(x["id"])

        for il in il_list:
            if il.get("type_code") == "short_answer":
                ans = extract_text(il.get("answer", [])).strip()
                if not ans:
                    empty_sq.append((x["id"], il.get("sort"), (il.get("plain_text") or "")[:40]))

        item_imgs = []
        collect_images(x.get("content", []), item_imgs)
        collect_images(il_list, item_imgs)
        ref_urls.extend(item_imgs)
        for u in item_imgs:
            if u.startswith("/"):
                lp = os.path.join(ROOT, u.lstrip("/").replace("/", os.sep))
                if not os.path.exists(lp):
                    missing_files.append((x["id"], u))

        low = all_stem_txt.lower()
        has_cue = any(
            k in low
            for k in [
                "in the figure",
                "as shown",
                "number line below",
                "table below",
                "following table",
                "shown on the right",
                "diagram below",
                "solids below",
            ]
        )
        if has_cue and not item_imgs:
            cue_no_fig.append(x["id"])

    unused_figs = []
    disk_figs = set()
    ref_basenames = set(os.path.basename(u) for u in ref_urls)
    if fig_dir and os.path.exists(fig_dir):
        disk_figs = set(f for f in os.listdir(fig_dir) if f.endswith(".png"))
        unused_figs = sorted(disk_figs - ref_basenames)

    print(f"=== {label}: {len(items)} items, {ils_total} item_list entries, figs ref={len(ref_basenames)} disk={len(disk_figs)} ===")
    print(f"  gaps={gaps}")
    print(f"  stubs={len(stubs)} {stubs[:5]}")
    print(f"  bad_markers={bad_markers}")
    print(f"  empty_sq={len(empty_sq)} {empty_sq[:5]}")
    print(f"  missing_files={len(missing_files)} {missing_files[:5]}, unused_figs={unused_figs}")
    print(f"  cue_no_fig={cue_no_fig}")
    clipped = check_edge_clip(fig_dir) if check_crops else []
    if check_crops:
        print(f"  clipped_edges={len(clipped)} {clipped[:10]}")

    ok = not (gaps or stubs or bad_markers or empty_sq or missing_files or unused_figs or cue_no_fig or clipped)
    return ok


def main():
    parser = argparse.ArgumentParser(description="Quality audit across chapter or full-book items.json datasets.")
    parser.add_argument("--workspace", required=True, help="Book workspace dir, e.g. workspaces/1A")
    parser.add_argument("--sections", nargs="*", help="Subdirs to check (default: auto-detect */items.json + full_book_items.json)")
    parser.add_argument("--check-crops", action="store_true", help="Fail if any figure PNG has ink touching its outer 2px border (edge-clip risk)")
    args = parser.parse_args()

    ws = args.workspace if os.path.isabs(args.workspace) else os.path.join(ROOT, args.workspace)
    all_ok = True

    if args.sections:
        sub_dirs = args.sections
    else:
        sub_dirs = sorted(
            d for d in os.listdir(ws)
            if os.path.isdir(os.path.join(ws, d)) and os.path.exists(os.path.join(ws, d, "items.json"))
        )

    for sub in sub_dirs:
        p = os.path.join(ws, sub, "items.json")
        if not os.path.exists(p):
            print(f"{sub}: MISSING {p}")
            all_ok = False
            continue
        d = json.load(open(p, encoding="utf-8"))
        ok = audit_items(sub, d.get("items", []), fig_dir=os.path.join(ws, sub, "figures"), check_crops=args.check_crops)
        all_ok = all_ok and ok

    full_p = os.path.join(ws, "full_book_items.json")
    if os.path.exists(full_p):
        d = json.load(open(full_p, encoding="utf-8"))
        ok = audit_items("full_book", d.get("items", []), fig_dir=None, check_disk_figs=False)
        all_ok = all_ok and ok

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
