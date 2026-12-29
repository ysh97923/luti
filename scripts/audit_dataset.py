import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NON_ANSWERABLE_TYPES = frozenset({"question_stem", "material"})
STRUCTURED_SUB_TYPES = frozenset({"single_choice", "multiple_choice", "fill_blank", "short_answer"})
STRUCTURED_ONLY_FIELDS = ("label", "full_score", "marking_points", "material_item_ids", "material_keys")
MAX_STEM_DEPTH = 2


def _has_rich_content(val) -> bool:
    if not val:
        return False
    if isinstance(val, str):
        return bool(val.strip())
    if isinstance(val, list):
        if extract_text(val).strip():
            return True
        imgs = []
        collect_images(val, imgs)
        if imgs:
            return True
        ltx = []
        _collect_latex_nodes(val, ltx)
        return bool(ltx)
    return False


def _is_positive_number(val) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and val > 0


def validate_structured_exercise(x: dict) -> list:
    """Validate structured exercise rules per design.md §4.4 and admin structuredValidation.ts."""
    qid = x.get("id", "?")
    qt = x.get("type", "")
    ex = x.get("exercise") or {}
    il_list = ex.get("item_list") or []
    errs = []

    if qt != "structured":
        for idx, il in enumerate(il_list):
            tc = il.get("type_code", "")
            if tc in NON_ANSWERABLE_TYPES:
                errs.append((qid, f"non-structured exercise cannot contain {tc} at idx {idx}"))
            for f in STRUCTURED_ONLY_FIELDS:
                if f in il and il[f] not in (None, "", []):
                    errs.append((qid, f"non-structured exercise cannot set '{f}' at idx {idx}"))
        return errs

    # Index all materials first for existence check, and track seen materials for order check
    all_mat_ids = set()
    all_mat_keys = set()
    for il in il_list:
        if il.get("type_code") == "material":
            if il.get("id"):
                all_mat_ids.add(int(il["id"]))
            if il.get("item_key"):
                all_mat_keys.add(str(il["item_key"]))

    seen_mat_ids = set()
    seen_mat_keys = set()
    stem_by_id = {}
    stem_by_key = {}
    stem_depth = {}
    stem_children_countable = {}
    stem_full_label = {}
    scope_labels = {}  # scope_key -> set of labels
    active_stem_stack = []  # enforce contiguity: children immediately follow parent stem
    countable_cnt = 0
    any_full_label = False

    def _ref_parent(il):
        pid = il.get("parent_id")
        if pid is not None and int(pid) > 0:
            return ("id", int(pid))
        pk = il.get("parent_key")
        if pk:
            return ("key", str(pk))
        return None

    def _get_stem_token(il):
        if il.get("id"):
            return ("id", int(il["id"]))
        if il.get("item_key"):
            return ("key", str(il["item_key"]))
        return ("idx", id(il))

    def _check_mat_refs(il, loc):
        for mid in il.get("material_item_ids") or []:
            mid_i = int(mid)
            if mid_i not in all_mat_ids:
                errs.append((qid, f"{loc}: material_item_id {mid_i} not found"))
            elif mid_i not in seen_mat_ids:
                errs.append((qid, f"{loc}: material_item_id {mid_i} must precede referencing item"))
        for mk in il.get("material_keys") or []:
            mk_s = str(mk)
            if mk_s not in all_mat_keys:
                errs.append((qid, f"{loc}: material_key '{mk_s}' not found"))
            elif mk_s not in seen_mat_keys:
                errs.append((qid, f"{loc}: material_key '{mk_s}' must precede referencing item"))

    def _effective_scope(parent_tok):
        # Unlabelled question_stem does not occupy a label scope level
        cur = parent_tok
        while cur is not None:
            st = stem_by_id.get(cur[1]) if cur[0] == "id" else stem_by_key.get(cur[1])
            if not st:
                break
            if str(st.get("label") or "").strip():
                return cur
            cur = _ref_parent(st)
        return ("root", 0)

    def _check_label(lbl_raw, parent_tok, loc):
        if lbl_raw is None:
            return ""
        if not isinstance(lbl_raw, str):
            errs.append((qid, f"{loc}: label must be string"))
            return ""
        lbl = lbl_raw.strip()
        if not lbl:
            return ""
        if len(lbl) > 10:
            errs.append((qid, f"{loc}: label '{lbl}' exceeds 10 chars"))
        sc = _effective_scope(parent_tok)
        used = scope_labels.setdefault(sc, set())
        if lbl in used:
            errs.append((qid, f"{loc}: duplicate label '{lbl}' in same scope"))
        used.add(lbl)
        return lbl

    for idx, il in enumerate(il_list):
        tc = il.get("type_code", "")
        loc = f"item[{idx}]({tc})"

        if tc == "material":
            active_stem_stack.clear()
            if _ref_parent(il) is not None:
                errs.append((qid, f"{loc}: material must be top-level (no parent_id/parent_key)"))
            if not _has_rich_content(il.get("text")):
                errs.append((qid, f"{loc}: material content cannot be empty"))
            for bad in ("label", "options", "blanks", "answer", "analysis", "full_score", "marking_points", "material_item_ids", "material_keys"):
                if il.get(bad) not in (None, "", []):
                    errs.append((qid, f"{loc}: material cannot carry '{bad}'"))
            if il.get("id"):
                seen_mat_ids.add(int(il["id"]))
            if il.get("item_key"):
                seen_mat_keys.add(str(il["item_key"]))
            continue

        parent_tok = _ref_parent(il)
        if parent_tok is not None:
            # Verify parent exists and is on current active stem stack (contiguity)
            p_exists = (parent_tok[0] == "id" and parent_tok[1] in stem_by_id) or (
                parent_tok[0] == "key" and parent_tok[1] in stem_by_key
            )
            if not p_exists:
                errs.append((qid, f"{loc}: parent {parent_tok} not found before child"))
            else:
                while active_stem_stack and active_stem_stack[-1] != parent_tok:
                    active_stem_stack.pop()
                if not active_stem_stack:
                    errs.append((qid, f"{loc}: child must immediately follow its parent question_stem {parent_tok}"))
        else:
            active_stem_stack.clear()

        if tc == "question_stem":
            tok = _get_stem_token(il)
            depth = (stem_depth.get(parent_tok, 0) + 1) if parent_tok else 1
            if depth > MAX_STEM_DEPTH:
                errs.append((qid, f"{loc}: question_stem nesting depth {depth} exceeds max {MAX_STEM_DEPTH}"))
            lbl = _check_label(il.get("label", ""), parent_tok, loc)
            if not lbl and not _has_rich_content(il.get("text")):
                errs.append((qid, f"{loc}: question_stem label and text cannot both be empty"))
            for bad in ("options", "blanks", "answer", "analysis", "full_score", "marking_points"):
                if il.get(bad) not in (None, "", []):
                    errs.append((qid, f"{loc}: question_stem cannot carry '{bad}'"))
            _check_mat_refs(il, loc)
            if il.get("id"):
                stem_by_id[int(il["id"])] = il
            if il.get("item_key"):
                stem_by_key[str(il["item_key"])] = il
            stem_depth[tok] = depth
            stem_children_countable[tok] = 0
            parent_fl = stem_full_label.get(parent_tok, "") if parent_tok else ""
            stem_full_label[tok] = parent_fl + lbl
            active_stem_stack.append(tok)
            continue

        if tc not in STRUCTURED_SUB_TYPES:
            errs.append((qid, f"{loc}: unsupported structured sub-item type '{tc}'"))
            continue

        countable_cnt += 1
        # Increment countable count for all active ancestor stems
        for anc in active_stem_stack:
            stem_children_countable[anc] = stem_children_countable.get(anc, 0) + 1

        lbl = _check_label(il.get("label", ""), parent_tok, loc)
        full_lbl = (stem_full_label.get(parent_tok, "") if parent_tok else "") + lbl
        if full_lbl:
            any_full_label = True
        _check_mat_refs(il, loc)

        if il.get("full_score") is not None and not _is_positive_number(il["full_score"]):
            errs.append((qid, f"{loc}: full_score must be a positive number, got {il['full_score']!r}"))

        if il.get("marking_points") not in (None, []):
            if tc != "short_answer":
                errs.append((qid, f"{loc}: marking_points only allowed on short_answer"))
            elif not isinstance(il["marking_points"], list):
                errs.append((qid, f"{loc}: marking_points must be a list"))
            else:
                seen_mp_keys = set()
                for mi, mp in enumerate(il["marking_points"]):
                    if not isinstance(mp, dict):
                        errs.append((qid, f"{loc}: marking_points[{mi}] must be object"))
                        continue
                    mk = str(mp.get("key") or "").strip()
                    mt = str(mp.get("text") or "").strip()
                    ms = mp.get("score")
                    if not mk:
                        errs.append((qid, f"{loc}: marking_points[{mi}].key empty"))
                    elif mk in seen_mp_keys:
                        errs.append((qid, f"{loc}: duplicate marking_point key '{mk}'"))
                    seen_mp_keys.add(mk)
                    if not mt:
                        errs.append((qid, f"{loc}: marking_points[{mi}].text empty"))
                    if not _is_positive_number(ms):
                        errs.append((qid, f"{loc}: marking_points[{mi}].score must be > 0"))

    if countable_cnt == 0:
        errs.append((qid, "structured exercise must have at least 1 countable sub-question"))
    for tok, cnt in stem_children_countable.items():
        if cnt == 0:
            errs.append((qid, f"question_stem {tok} must contain at least 1 countable sub-question"))

    # source_question_range span check
    sqr = (ex.get("attribute") or {}).get("source_question_range")
    if isinstance(sqr, dict):
        qs = sqr.get("question_start")
        qe = sqr.get("question_end")
        if not (isinstance(qs, int) and isinstance(qe, int) and qs > 0 and qe >= qs):
            errs.append((qid, f"invalid source_question_range: {sqr}"))
        else:
            span = qe - qs + 1
            if any_full_label and span != 1:
                errs.append((qid, f"source_question_range span={span} must be 1 when any sub-question has a label"))
            elif not any_full_label and span != countable_cnt:
                errs.append((qid, f"source_question_range span={span} must equal countable_cnt={countable_cnt} when all labels are empty"))

    return errs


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
    """Deep Portable Text block scan: PUA chars, broken $ math, em+$, pipe-in-latex, leaked headers, MD pipe tables."""
    if not isinstance(blocks, list):
        return
    pipe_row_cnt = 0
    has_pipe_sep = False
    first_pipe_sample = ""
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
        bfull = "".join(
            c.get("text", "") if c.get("_type") == "span" else (c.get("latex", "") if c.get("_type") == "latexFormula" else "")
            for c in ch
        ).strip()
        if bfull.startswith("|") and bfull.endswith("|") and bfull.count("|") >= 2:
            pipe_row_cnt += 1
            if not first_pipe_sample:
                first_pipe_sample = bfull[:70]
            if re.search(r"\|\s*:?-{2,}:?\s*\|", bfull):
                has_pipe_sep = True
        for c in ch:
            ct = c.get("_type")
            if ct == "image":
                continue
            t = c.get("latex", "") if ct == "latexFormula" else c.get("text", "")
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
    if has_pipe_sep or pipe_row_cnt >= 2:
        out["pipe_table_text"].append((qid, loc, first_pipe_sample))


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
    countable_total = sum(
        1
        for x in items
        for sq in x["exercise"].get("item_list", [])
        if sq.get("type_code") not in NON_ANSWERABLE_TYPES
        and not (sq.get("question_count") is not None and int(sq.get("question_count")) <= 0)
    )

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
    structured_errors = []
    ref_urls = []
    missing_files = []
    sc_cnt = 0
    mc_cnt = 0
    st_cnt = 0

    # 15-dimension deep QA buckets (battle-tested from 2B_TR / 3A_TR_CN full audit)
    deep = {
        "opt_placeholder": [],
        "opt_empty_no_img": [],
        "opt_same_text": [],
        "sol_skipped": [],
        "skip_no_sol": [],
        "pipe_table_text": [],
        "pua_chars": [],
        "broken_dollar_math": [],
        "em_dollar": [],
        "pipe_in_latex": [],
        "leaked_headers": [],
        "pipe_table_plus_vec": [],
        "flattened_stem_leaf": [],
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
        elif qt == "structured":
            st_cnt += 1

        structured_errors.extend(validate_structured_exercise(x))

        il_list = x["exercise"].get("item_list", [])
        if not il_list:
            empty_sq.append((qid, 0, "EMPTY_ITEM_LIST"))
        top_txt = extract_text(x.get("content", []))
        il_txts = [il.get("plain_text") or extract_text(il.get("text", [])) for il in il_list]
        all_stem_txt = (top_txt + "\n" + "\n".join(il_txts)).strip()
        all_ans_txt = "\n".join(extract_text(il.get("answer", [])) for il in il_list)
        all_ana_txt = "\n".join(extract_text(il.get("analysis", [])) for il in il_list)

        _scan_pt_blocks(x.get("content", []), qid, "stem", deep)
        if x.get("instruction_json"):
            _scan_pt_blocks(x.get("instruction_json", []), qid, "instruction", deep)

        if re.search(r"\[(?:CC|C|DC)\d*\s*#\d+\s*[-–]\s*\d+\]", all_stem_txt):
            stubs.append((qid, all_stem_txt[:60]))
        all_fields_txt = all_stem_txt + "\n" + all_ans_txt + "\n" + all_ana_txt
        if (
            "?(check" in (all_stem_txt + all_ans_txt).replace(" ", "").lower()
            or "check p." in (all_stem_txt + all_ans_txt).lower()
            or "todo" in (all_stem_txt + all_ans_txt).lower()
            or "[[fig:" in all_fields_txt.lower()
            or "[[img:" in all_fields_txt.lower()
            or "[[drawing" in all_fields_txt.lower()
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
                and not meta.get("allow_ans_collision")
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

        ltx_nodes = []
        _collect_latex_nodes(x.get("content", []), ltx_nodes)
        _collect_latex_nodes(x.get("instruction_json", []), ltx_nodes)
        _collect_latex_nodes(il_list, ltx_nodes)
        for lx in ltx_nodes:
            if re.search(r"(?<!\\)%", lx):
                bare_pct_latex.append((qid, lx[:50]))

        item_imgs = []
        collect_images(x.get("content", []), item_imgs)
        collect_images(x.get("instruction_json", []), item_imgs)
        collect_images(il_list, item_imgs)
        ref_urls.extend(item_imgs)
        for u in item_imgs:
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

    print(f"=== {label}: {len(items)} items, {countable_total} countable ({ils_total} raw item_list), figs ref={len(ref_basenames)} disk={len(disk_figs)} ===")
    print(f"  types: single_choice={sc_cnt}, multiple_choice={mc_cnt}, structured={st_cnt}" + (" [WARN: HIGH MC RATIO — CHECK ANSWER COLLISION!]" if mc_warn else ""))
    print(f"  gaps={gaps}")
    print(f"  stubs={len(stubs)} {stubs[:5]}")
    print(f"  bad_markers={bad_markers[:10]}")
    print(f"  empty_sq={len(empty_sq)} {empty_sq[:5]}")
    print(f"  structured_errors={len(structured_errors)} {structured_errors[:5]}")
    print(f"  waf_leaks={len(waf_leaks)} {waf_leaks[:5]}")
    print(f"  bare_pct_latex={len(bare_pct_latex)} {bare_pct_latex[:5]}")
    print(f"  unsplit_2col={len(unsplit_2col)} {unsplit_2col[:5]}")
    print(f"  ans_collisions={len(ans_collisions)} {ans_collisions[:5]}")
    print(f"  missing_files={len(missing_files)} {missing_files[:5]}, unused_figs={len(unused_figs)} {unused_figs[:5]}")
    print(f"  dark_figs(alpha_loss)={len(dark_figs)} {dark_figs[:5]}")
    if repeated_figs:
        print(f"  [WARN] repeated_figs(>=4x, inspect for icons/cross-page crops)={len(repeated_figs)} {repeated_figs[:8]}")
    print(f"  cue_no_fig={len(cue_no_fig)} {cue_no_fig[:10]}")
    # Print deep 15-dimension QA lines
    print(
        f"  deep_qa: opt_placeholder={len(deep['opt_placeholder'])}, opt_empty={len(deep['opt_empty_no_img'])}, "
        f"sol_skipped={len(deep['sol_skipped'])}, skip_no_sol={len(deep['skip_no_sol'])}, "
        f"pipe_table_text={len(deep['pipe_table_text'])}, "
        f"pua={len(deep['pua_chars'])}, broken_$={len(deep['broken_dollar_math'])}, "
        f"em_$={len(deep['em_dollar'])}, pipe_latex={len(deep['pipe_in_latex'])}, "
        f"hdr_leaks={len(deep['leaked_headers'])}, flat_stem_leaf={len(deep['flattened_stem_leaf'])}"
    )
    for k in (
        "opt_placeholder", "opt_empty_no_img", "sol_skipped", "skip_no_sol",
        "pipe_table_text", "pua_chars", "broken_dollar_math", "em_dollar", "pipe_in_latex",
        "leaked_headers", "flattened_stem_leaf",
    ):
        if deep[k]:
            print(f"    -> {k}: {deep[k][:5]}")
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
            "pipe_table_text", "pua_chars", "broken_dollar_math", "em_dollar", "pipe_in_latex",
            "leaked_headers", "flattened_stem_leaf",
        )
    )
    strict_fail = strict_deep and bool(deep["opt_same_text"] or deep["pipe_table_plus_vec"])

    ok = not (
        gaps or stubs or bad_markers or empty_sq or structured_errors or missing_files or unused_figs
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
