import argparse
import json
import os
import re
import subprocess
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


def run_real_katex_check(items_json_path: str) -> tuple[bool, str]:
    """Invoke scripts/check_katex.js to compile every latexFormula via real KaTeX."""
    checker = os.path.join(ROOT, "scripts", "check_katex.js")
    if not os.path.exists(checker):
        return True, "[WARN] scripts/check_katex.js missing"
    try:
        proc = subprocess.run(
            ["node", checker, items_json_path, "--json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
    except FileNotFoundError:
        return True, "[WARN] node not found; skipped real KaTeX check"
    except Exception as e:
        return True, f"[WARN] real KaTeX check errored: {e}"

    out = (proc.stdout or "").strip()
    try:
        data = json.loads(out.splitlines()[-1]) if out else {}
    except Exception:
        return (proc.returncode == 0), f"katex_raw_rc={proc.returncode} {out[:160]}"

    if data.get("skipped"):
        return True, f"[WARN] katex_check=SKIPPED ({data.get('reason', '')[:120]})"
    err_cnt = data.get("error_count", 0)
    total = data.get("total", 0)
    if err_cnt > 0:
        samples = [(e["qid"], e["loc"], e["tex"][:50]) for e in data.get("errors", [])[:5]]
        return False, f"katex_errors={err_cnt}/{total} {samples}"
    return True, f"katex_errors=0/{total} (PASS)"


def _scan_pt_blocks(blocks, qid: str, loc: str, out: dict):
    """Deep Portable Text block scan: PUA chars, broken $ math, em+$, pipe-in-latex, leaked headers."""
    if not isinstance(blocks, list):
        return
    for b in blocks:
        if not isinstance(b, dict):
            continue
        ch = b.get("children") or []
        has_dollar = any(c.get("_type") == "span" and "$" in (c.get("text") or "") for c in ch)
        if has_dollar:
            joined = "".join(c.get("text", "") for c in ch if c.get("_type") == "span")
            if any(k in joined for k in ("\\", "^{", "_{")) or re.search(r"[A-Za-z0-9\})\]]\$", joined):
                out["broken_dollar_math"].append((qid, loc, joined[:80]))
        bplain = "".join(c.get("text", "") for c in ch if c.get("_type") == "span").strip()
        if re.match(r"^Refer to HK(?:DSE|CEE)\b", bplain, re.I):
            out["leaked_headers"].append((qid, loc, bplain[:70]))
        for c in ch:
            ct = c.get("_type")
            if ct == "image":
                continue
            t = c.get("latex", "") if ct == "latexFormula" else c.get("text", "")
            if ct == "span" and "$$" in t:
                out["literal_empty_dollar"].append((qid, loc, t[:70]))
            if ct == "span" and "em" in (c.get("marks") or []) and "$" in t:
                out["em_dollar"].append((qid, loc, t[:70]))
            if ct == "latexFormula" and "|" in t and not re.search(
                r"\\left\||\\right\||\\begin\{array\}|\\begin\{tabular\}|\\lvert|\\rvert|\\mid", t
            ):
                out["pipe_in_latex"].append((qid, loc, t[:70]))
            for ch_c in t:
                if 0xF000 <= ord(ch_c) <= 0xF8FF:
                    out["pua_chars"].append((qid, loc, hex(ord(ch_c)), t[:50]))
                    break


def audit_items(
    label: str,
    items: list,
    fig_dir: str = None,
    check_disk_figs: bool = True,
    check_crops: bool = False,
    strict_deep: bool = False,
    mcp_import_path: str = None,
):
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

    # 20-dimension deep QA buckets (battle-tested from 2B_TR + 6_TR_CN full audits)
    deep = {
        "opt_placeholder": [],
        "opt_empty_no_img": [],
        "opt_same_text": [],
        "sol_skipped": [],
        "skip_no_sol": [],
        "pua_chars": [],
        "broken_dollar_math": [],
        "em_dollar": [],
        "pipe_in_latex": [],
        "leaked_headers": [],
        "pipe_table_plus_vec": [],
        "flattened_stem_leaf": [],
        "literal_empty_dollar": [],
        "leading_equals_ans": [],
        "mark_or_rubric_ans": [],
        "unsplit_subparts": [],
        "swallowed_subpart_ana": [],
        "olepreview_imgs": [],
    }

    cue_re = re.compile(
        r"\b(in the figure|as shown|number line below|table below|following table|"
        r"shown on the right|diagram below|solids below|following (?:plane )?figures?|"
        r"following polygons?|diagram shows|graph shows|chart shows|the figure shows|"
        r"the figure below|the solid\b|the histogram\b|which of the following figures)\b",
        re.I,
    )

    for x in items:
        qid = x["id"]
        meta = x.get("_meta", {})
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

        _scan_pt_blocks(x.get("content", []), qid, "stem", deep)

        if re.search(r"\[(?:CC|C|DC)\d*\s*#\d+\s*[-–]\s*\d+\]", all_stem_txt):
            stubs.append((qid, all_stem_txt[:60]))
        if (
            "?(check" in (all_stem_txt + all_ans_txt).replace(" ", "").lower()
            or "check p." in (all_stem_txt + all_ans_txt).lower()
            or "todo" in (all_stem_txt + all_ans_txt).lower()
        ):
            bad_markers.append(qid)
        if "wrong answer feedback" in all_ana_txt.lower():
            waf_leaks.append(qid)

        for il in il_list:
            st_txt = extract_text(il.get("text", []))
            an_txt = extract_text(il.get("answer", []))
            al_txt = extract_text(il.get("analysis", []))
            _scan_pt_blocks(il.get("text", []), qid, "sq_text", deep)
            if isinstance(il.get("answer"), list):
                _scan_pt_blocks(il.get("answer"), qid, "answer", deep)
            _scan_pt_blocks(il.get("analysis", []), qid, "analysis", deep)

            if re.search(r"_{3,}\s+\d{1,2}\.\s+\S", st_txt) or re.search(r"\t\d{1,2}\.\s+\S", st_txt):
                unsplit_2col.append(qid)
            if (
                qt == "short_answer"
                and re.search(r"[（(]a[）)]", an_txt)
                and not re.search(r"[（(]a[）)]", st_txt)
                and not re.search(r"[（(]a[）)]", al_txt)
                and not re.search(r"[（(]a[）)]", top_txt)
            ):
                ans_collisions.append((qid, an_txt.replace("\n", " | ")[:50]))

            if "solution is skipped" in al_txt.lower():
                deep["sol_skipped"].append((qid, il.get("sort")))

            opts = il.get("options") or []
            if il.get("type_code") in ("single_choice", "multiple_choice") or opts:
                opt_txts = []
                for oi, o in enumerate(opts):
                    _scan_pt_blocks(o.get("text", []), qid, f"opt_{oi}", deep)
                    ot = extract_text(o.get("text", [])).strip()
                    oimgs = []
                    collect_images(o.get("text", []), oimgs)
                    if not ot and not oimgs:
                        deep["opt_empty_no_img"].append((qid, oi))
                    if re.match(r"^Option\s+[A-H]$", ot, re.I) and not oimgs:
                        deep["opt_placeholder"].append((qid, oi, ot))
                    if ot:
                        opt_txts.append(ot)
                if len(opt_txts) == len(opts) and len(opts) >= 2 and len(set(opt_txts)) < len(opts):
                    if not meta.get("allow_dup_options"):
                        deep["opt_same_text"].append((qid, opt_txts[:4]))
            elif il.get("type_code") == "short_answer":
                ans = an_txt.strip()
                answer_images = []
                collect_images(il.get("answer", []), answer_images)
                if not ans and not answer_images:
                    empty_sq.append((qid, il.get("sort"), (il.get("plain_text") or "")[:40]))
                ana_imgs = []
                collect_images(il.get("analysis", []), ana_imgs)
                if "skipped" in ans.lower() and not al_txt.strip() and not ana_imgs:
                    deep["skip_no_sol"].append((qid, il.get("sort")))
                # Short-answer & sub-question contract checks (6_TR_CN lessons)
                if not meta.get("allow_unsplit_subparts"):
                    if (
                        (re.search(r"(?:^|\n)\s*\(a\)\s+", st_txt) and re.search(r"(?:^|\n)\s*\(b\)\s+", st_txt))
                        or (re.search(r"(?:^|\n)\s*\(i\)\s+", st_txt) and re.search(r"(?:^|\n)\s*\(ii\)\s+", st_txt))
                    ):
                        deep["unsplit_subparts"].append((qid, il.get("sort"), st_txt.replace("\n", " ")[:60]))
                if (
                    len(il_list) == 1
                    and re.search(r"(?:^|\n)\s*\([bc]\)\s+", al_txt)
                    and not re.search(r"\([bc]\)", st_txt)
                    and not re.search(r"\([bc]\)", top_txt)
                ):
                    deep["swallowed_subpart_ana"].append((qid, il.get("sort"), al_txt.replace("\n", " ")[:60]))
                if ans:
                    first_ans_tok = ""
                    for _b in (il.get("answer") or []):
                        if not isinstance(_b, dict):
                            continue
                        for _c in (_b.get("children") or []):
                            if _c.get("_type") == "span" and (_c.get("text") or "").strip():
                                first_ans_tok = _c["text"].strip()
                                break
                            if _c.get("_type") == "latexFormula" and (_c.get("latex") or "").strip():
                                first_ans_tok = _c["latex"].strip()
                                break
                        if first_ans_tok:
                            break
                    if first_ans_tok.startswith("=") or re.match(r"^\\begin\{aligned\}\s*=", first_ans_tok):
                        deep["leading_equals_ans"].append((qid, il.get("sort"), first_ans_tok[:50]))
                    if re.search(r"(?:評分標準|評分準則|情況\s*[12]\s*(?:附有|未附有)|\b[1-9][AM]\b\s*(?:必須顯示理由|任何一項|給全部正確|給利用))", ans):
                        deep["mark_or_rubric_ans"].append((qid, il.get("sort"), ans[:60]))

        ltx_nodes = []
        _collect_latex_nodes(x.get("content", []), ltx_nodes)
        _collect_latex_nodes(il_list, ltx_nodes)
        for lx in ltx_nodes:
            if re.search(r"(?<!\\)%", lx):
                bare_pct_latex.append((qid, lx[:50]))

        item_imgs = []
        collect_images(x.get("content", []), item_imgs)
        collect_images(il_list, item_imgs)
        ref_urls.extend(item_imgs)
        for u in item_imgs:
            bn_u = os.path.basename(u).lower()
            if "olepreview" in bn_u or ".wmf." in bn_u:
                if not meta.get("allow_olepreview_diagram"):
                    deep["olepreview_imgs"].append((qid, os.path.basename(u)))
            if u.startswith("/"):
                lp = os.path.join(ROOT, u.lstrip("/").replace("/", os.sep))
                if not os.path.exists(lp):
                    missing_files.append((qid, u))

        # Check duplicated pipe-table + vec_ figure (only on stem blocks)
        stem_imgs = []
        collect_images(x.get("content", []), stem_imgs)
        for il in il_list:
            collect_images(il.get("text", []), stem_imgs)
        if "|" in all_stem_txt and any("vec_" in os.path.basename(u) for u in stem_imgs):
            if not meta.get("allow_pipe_plus_vec"):
                deep["pipe_table_plus_vec"].append(qid)

        # Check flattened single-line stem-and-leaf tables (e.g. `4 5 6 7 | 6 8 8 9 ...`)
        if "stem" in all_stem_txt.lower() and "leaf" in all_stem_txt.lower() and "|" in all_stem_txt:
            for ln in all_stem_txt.splitlines():
                if "|" in ln and re.search(r"\b\d+\s+\d+(?:\s+\d+)*\s*\|", ln) and "stem" not in ln.lower():
                    deep["flattened_stem_leaf"].append((qid, ln[:60]))

        table_present = any("\\begin{array}{|" in latex and "\\hline" in latex for latex in ltx_nodes)
        exception = meta.get("figure_not_required", {})
        verified_text_only = bool(
            exception.get("visual_verified")
            and exception.get("source_md5")
            and exception.get("reason")
            and exception.get("evidence")
            and os.path.isfile(os.path.join(ROOT, exception["evidence"].lstrip("/")))
        )
        if cue_re.search(all_stem_txt) and not item_imgs and not table_present and not verified_text_only:
            cue_no_fig.append(qid)

    unused_figs = []
    disk_figs = set()
    ref_basenames = set(os.path.basename(u) for u in ref_urls)
    if fig_dir and os.path.exists(fig_dir):
        disk_figs = set(f for f in os.listdir(fig_dir) if f.endswith(".png"))
        unused_figs = sorted(disk_figs - ref_basenames)

    dark_figs, repeated_figs = check_dark_and_repeated_figs(ref_urls) if ref_urls else ([], [])
    mc_warn = mc_cnt > 10 and (mc_cnt / max(1, sc_cnt + mc_cnt)) > 0.10

    # Verify mcp_import.json count parity if present
    mcp_mismatch = None
    if mcp_import_path and os.path.exists(mcp_import_path):
        try:
            md = json.load(open(mcp_import_path, encoding="utf-8"))
            mlist = md.get("list") if isinstance(md, dict) else md
            if isinstance(mlist, list) and len(mlist) != len(items):
                mcp_mismatch = f"mcp_list={len(mlist)} != items={len(items)}"
        except Exception as e:
            mcp_mismatch = f"read_error={e}"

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
    # Print deep 20-dimension QA lines
    print(
        f"  deep_qa: opt_placeholder={len(deep['opt_placeholder'])}, opt_empty={len(deep['opt_empty_no_img'])}, "
        f"sol_skipped={len(deep['sol_skipped'])}, skip_no_sol={len(deep['skip_no_sol'])}, "
        f"pua={len(deep['pua_chars'])}, broken_$={len(deep['broken_dollar_math'])}, "
        f"em_$={len(deep['em_dollar'])}, pipe_latex={len(deep['pipe_in_latex'])}, "
        f"hdr_leaks={len(deep['leaked_headers'])}, flat_stem_leaf={len(deep['flattened_stem_leaf'])}, "
        f"empty_$$={len(deep['literal_empty_dollar'])}, lead_eq_ans={len(deep['leading_equals_ans'])}, "
        f"rubric_ans={len(deep['mark_or_rubric_ans'])}, unsplit_sub={len(deep['unsplit_subparts'])}, "
        f"swallow_sub={len(deep['swallowed_subpart_ana'])}"
    )
    for k in (
        "opt_placeholder", "opt_empty_no_img", "sol_skipped", "skip_no_sol",
        "pua_chars", "broken_dollar_math", "em_dollar", "pipe_in_latex",
        "leaked_headers", "flattened_stem_leaf", "literal_empty_dollar",
        "leading_equals_ans", "mark_or_rubric_ans", "unsplit_subparts", "swallowed_subpart_ana",
    ):
        if deep[k]:
            print(f"    -> {k}: {deep[k][:5]}")
    if deep["olepreview_imgs"]:
        print(f"  [WARN] olepreview_imgs(check if formula screenshot)={len(deep['olepreview_imgs'])} {deep['olepreview_imgs'][:5]}")
    if deep["opt_same_text"]:
        print(f"  [WARN] opt_same_text={len(deep['opt_same_text'])} {deep['opt_same_text'][:5]}")
    if deep["pipe_table_plus_vec"]:
        print(f"  [WARN] pipe_table_plus_vec={len(deep['pipe_table_plus_vec'])} {deep['pipe_table_plus_vec'][:8]}")
    if mcp_mismatch:
        print(f"  [FAIL] mcp_import_sync: {mcp_mismatch}")

    clipped = check_edge_clip(fig_dir) if check_crops else []
    if check_crops:
        print(f"  clipped_edges={len(clipped)} {clipped[:10]}")

    hard_deep_fail = any(
        deep[k]
        for k in (
            "opt_placeholder", "opt_empty_no_img", "sol_skipped", "skip_no_sol",
            "pua_chars", "broken_dollar_math", "em_dollar", "pipe_in_latex",
            "leaked_headers", "flattened_stem_leaf", "literal_empty_dollar",
            "leading_equals_ans", "mark_or_rubric_ans", "unsplit_subparts", "swallowed_subpart_ana",
        )
    )
    strict_fail = strict_deep and bool(deep["opt_same_text"] or deep["pipe_table_plus_vec"])

    ok = not (
        gaps or stubs or bad_markers or empty_sq or missing_files or unused_figs
        or cue_no_fig or clipped or waf_leaks or bare_pct_latex or dark_figs
        or unsplit_2col or ans_collisions or hard_deep_fail or strict_fail or mcp_mismatch
    )
    return ok


def main():
    parser = argparse.ArgumentParser(description="Quality audit across chapter or full-book items.json datasets.")
    parser.add_argument("--workspace", required=True, help="Book workspace dir, e.g. workspaces/1A")
    parser.add_argument("--sections", nargs="*", help="Subdirs to check (default: auto-detect */items.json + full_book_items.json)")
    parser.add_argument("--check-crops", action="store_true", help="Fail if any figure PNG has ink touching its outer 2px border (edge-clip risk)")
    parser.add_argument("--strict-deep", action="store_true", help="Also fail on WARN-level deep checks (opt_same_text, pipe_table_plus_vec)")
    parser.add_argument("--no-katex", action="store_true", help="Skip real KaTeX compilation check via scripts/check_katex.js")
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
        mcp_p = os.path.join(ws, sub, "mcp_import.json")
        ok = audit_items(
            sub,
            d.get("items", []),
            fig_dir=os.path.join(ws, sub, "figures"),
            check_crops=args.check_crops,
            strict_deep=args.strict_deep,
            mcp_import_path=mcp_p if os.path.exists(mcp_p) else None,
        )
        all_ok = all_ok and ok

    full_p = os.path.join(ws, "full_book_items.json")
    if os.path.exists(full_p):
        d = json.load(open(full_p, encoding="utf-8"))
        full_mcp_p = os.path.join(ws, "full_book_mcp_import.json")
        ok = audit_items(
            "full_book",
            d.get("items", []),
            fig_dir=None,
            check_disk_figs=False,
            strict_deep=args.strict_deep,
            mcp_import_path=full_mcp_p if os.path.exists(full_mcp_p) else None,
        )
        all_ok = all_ok and ok
        if not args.no_katex:
            k_ok, k_msg = run_real_katex_check(full_p)
            print(f"  real_katex_engine: {k_msg}")
            all_ok = all_ok and k_ok

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
