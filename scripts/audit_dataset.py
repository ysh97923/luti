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


def _collect_latex_nodes(obj, out):
    if isinstance(obj, list):
        for v in obj:
            _collect_latex_nodes(v, out)
    elif isinstance(obj, dict):
        if obj.get("_type") == "latexFormula":
            out.append(obj.get("latex", ""))
        for v in obj.values():
            if isinstance(v, (dict, list)):
                _collect_latex_nodes(v, out)


def check_dark_and_repeated_figs(ref_urls: list[str], dark_luma_thresh: float = 40.0, repeat_thresh: int = 4):
    """Detect blackened RGBA figures (alpha loss) and suspicious repeated icons/cross-page crops."""
    import hashlib
    import numpy as np
    from PIL import Image
    from collections import Counter

    dark = []
    by_md5 = Counter()
    md5_sample = {}
    seen_paths = set()
    for u in ref_urls:
        if not u.startswith("/"):
            continue
        lp = os.path.join(ROOT, u.lstrip("/").replace("/", os.sep))
        if not os.path.exists(lp):
            continue
        if lp not in seen_paths:
            seen_paths.add(lp)
            try:
                im = Image.open(lp).convert("RGB")
                mean_luma = float(np.asarray(im).mean())
                if mean_luma < dark_luma_thresh:
                    dark.append((round(mean_luma, 1), u))
            except Exception:
                pass
        try:
            h = hashlib.md5(open(lp, "rb").read()).hexdigest()[:12]
            by_md5[h] += 1
            md5_sample.setdefault(h, u)
        except Exception:
            pass
    repeated = [(cnt, h, md5_sample[h]) for h, cnt in by_md5.most_common() if cnt >= repeat_thresh]
    return dark, repeated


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
    waf_leaks = []
    bare_pct_latex = []
    unsplit_2col = []
    ans_collisions = []
    ref_urls = []
    missing_files = []
    sc_cnt = 0
    mc_cnt = 0

    cue_re = re.compile(
        r"\b(in the figure|as shown|number line below|table below|following table|"
        r"shown on the right|diagram below|solids below|following (?:plane )?figures?|"
        r"following polygons?|diagram shows|graph shows|chart shows|the figure shows|"
        r"the figure below|the solid\b|the histogram\b|which of the following figures)\b",
        re.I,
    )

    for x in items:
        qt = x.get("type", "")
        if qt == "single_choice":
            sc_cnt += 1
        elif qt == "multiple_choice":
            mc_cnt += 1

        il_list = x["exercise"].get("item_list", [])
        top_txt = extract_text(x.get("content", []))
        il_txts = [il.get("plain_text") or extract_text(il.get("text", [])) for il in il_list]
        all_stem_txt = (top_txt + "\n" + "\n".join(il_txts)).strip()
        all_ans_txt = "\n".join(extract_text(il.get("answer", [])) for il in il_list)
        all_ana_txt = "\n".join(extract_text(il.get("analysis", [])) for il in il_list)

        if re.search(r"\[(?:CC|C|DC)\d*\s*#\d+\s*[-–]\s*\d+\]", all_stem_txt):
            stubs.append((x["id"], all_stem_txt[:60]))
        if (
            "?(check" in (all_stem_txt + all_ans_txt).replace(" ", "").lower()
            or "check p." in (all_stem_txt + all_ans_txt).lower()
            or "todo" in (all_stem_txt + all_ans_txt).lower()
        ):
            bad_markers.append(x["id"])
        if "wrong answer feedback" in all_ana_txt.lower():
            waf_leaks.append(x["id"])

        for il in il_list:
            st_txt = extract_text(il.get("text", []))
            an_txt = extract_text(il.get("answer", []))
            al_txt = extract_text(il.get("analysis", []))
            if re.search(r"_{3,}\s+\d{1,2}\.\s+\S", st_txt) or re.search(r"\t\d{1,2}\.\s+\S", st_txt):
                unsplit_2col.append(x["id"])
            if (
                x.get("type") == "short_answer"
                and re.search(r"\(a\)", an_txt)
                and not re.search(r"\(a\)", st_txt)
                and not re.search(r"\(a\)", al_txt)
                and not re.search(r"\(a\)", top_txt)
            ):
                ans_collisions.append((x["id"], an_txt.replace("\n", " | ")[:50]))

        ltx_nodes = []
        _collect_latex_nodes(x.get("content", []), ltx_nodes)
        _collect_latex_nodes(il_list, ltx_nodes)
        for lx in ltx_nodes:
            if re.search(r"(?<!\\)%", lx):
                bare_pct_latex.append((x["id"], lx[:50]))

        for il in il_list:
            if il.get("type_code") == "short_answer":
                ans = extract_text(il.get("answer", [])).strip()
                answer_images = []
                collect_images(il.get("answer", []), answer_images)
                if not ans and not answer_images:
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

        # A real bordered table is already present in Portable Text; it does not
        # need a second screenshot just because the stem says 'following table'.
        table_present=any('\\begin{array}{|' in latex and '\\hline' in latex for latex in ltx_nodes)
        exception=x.get('_meta',{}).get('figure_not_required',{})
        verified_text_only=bool(exception.get('visual_verified') and exception.get('source_md5') and exception.get('reason') and exception.get('evidence') and os.path.isfile(os.path.join(ROOT,exception['evidence'].lstrip('/'))))
        if cue_re.search(all_stem_txt) and not item_imgs and not table_present and not verified_text_only:
            cue_no_fig.append(x["id"])

    unused_figs = []
    disk_figs = set()
    ref_basenames = set(os.path.basename(u) for u in ref_urls)
    if fig_dir and os.path.exists(fig_dir):
        disk_figs = set(f for f in os.listdir(fig_dir) if f.endswith(".png"))
        unused_figs = sorted(disk_figs - ref_basenames)

    dark_figs, repeated_figs = check_dark_and_repeated_figs(ref_urls) if ref_urls else ([], [])
    mc_warn = mc_cnt > 10 and (mc_cnt / max(1, sc_cnt + mc_cnt)) > 0.10

    print(f"=== {label}: {len(items)} items, {ils_total} item_list entries, figs ref={len(ref_basenames)} disk={len(disk_figs)} ===")
    print(f"  types: single_choice={sc_cnt}, multiple_choice={mc_cnt}" + (" [WARN: HIGH MC RATIO — CHECK ANSWER COLLISION!]" if mc_warn else ""))
    print(f"  gaps={gaps}")
    print(f"  stubs={len(stubs)} {stubs[:5]}")
    print(f"  bad_markers={bad_markers[:10]}")
    print(f"  empty_sq={len(empty_sq)} {empty_sq[:5]}")
    print(f"  waf_leaks={len(waf_leaks)} {waf_leaks[:5]}")
    print(f"  bare_pct_latex={len(bare_pct_latex)} {bare_pct_latex[:5]}")
    print(f"  unsplit_2col={len(unsplit_2col)} {unsplit_2col[:5]}")
    print(f"  ans_collisions={len(ans_collisions)} {ans_collisions[:5]}")
    print(f"  missing_files={len(missing_files)} {missing_files[:5]}, unused_figs={len(unused_figs)} {unused_figs[:5]}")
    print(f"  dark_figs(alpha_loss)={len(dark_figs)} {dark_figs[:5]}")
    if repeated_figs:
        print(f"  [WARN] repeated_figs(>=4x, inspect for icons/cross-page crops)={len(repeated_figs)} {repeated_figs[:8]}")
    print(f"  cue_no_fig={len(cue_no_fig)} {cue_no_fig[:10]}")
    clipped = check_edge_clip(fig_dir) if check_crops else []
    if check_crops:
        print(f"  clipped_edges={len(clipped)} {clipped[:10]}")

    ok = not (gaps or stubs or bad_markers or empty_sq or missing_files or unused_figs or cue_no_fig or clipped or waf_leaks or bare_pct_latex or dark_figs or unsplit_2col or ans_collisions)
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
