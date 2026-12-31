import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from weixue_0115_rules import (  # noqa: E402
    MAX_STRUCTURED_STEM_DEPTH,
    NON_ANSWERABLE_TYPES,
    STRUCTURED_FORBIDDEN,
    STRUCTURED_GRADED_TYPES as STRUCTURED_SUB_TYPES,
    STRUCTURED_OWN_FIELDS as STRUCTURED_ONLY_FIELDS,
    content_lead,
    count_sub_parts,
    count_table_data_rows,
    duplicate_material_groups,
    find_bad_latex_display_modes,
    find_diagram_pt_tables,
    find_flattened_formula_blocks,
    find_flattened_stem_lists,
    find_language_mismatches,
    find_marking_scheme_in_tables,
    find_option_label_prefixes,
    find_question_no_in_stem,
    find_score_annotations,
    find_stale_local_type_id,
    find_swallowed_prose_and_raw_latex,
    find_wrong_choice_right_count,
    has_source_question_range,
    normalize_source_path,
    validate_derived_answers,
    verify_vision_qa_stamp,
    write_checks_and_problems,
)

MAX_STEM_DEPTH = MAX_STRUCTURED_STEM_DEPTH  # 1 (strictly aligned with weixue-question 0.1.15)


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

        if il.get("sort") is not None and il.get("sort") != idx + 1:
            errs.append((qid, f"{loc}: sort must be sequential {idx + 1}, got {il.get('sort')!r}"))

        if tc == "material":
            active_stem_stack.clear()
            if _ref_parent(il) is not None:
                errs.append((qid, f"{loc}: material must be top-level (no parent_id/parent_key)"))
            if not _has_rich_content(il.get("text")):
                errs.append((qid, f"{loc}: material content cannot be empty"))
            for bad in STRUCTURED_FORBIDDEN["material"]:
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
                errs.append((qid, f"{loc}: question_stem nesting depth {depth} exceeds 0.1.15 max {MAX_STEM_DEPTH} (only 1 level allowed)"))
            lbl = _check_label(il.get("label", ""), parent_tok, loc)
            if not _has_rich_content(il.get("text")):
                errs.append((qid, f"{loc}: question_stem text cannot be empty (0.1.15 contract)"))
            for bad in STRUCTURED_FORBIDDEN["question_stem"]:
                if bad in ("parent_id", "parent_key", "material_item_ids") and bad == "material_item_ids" and il.get("id"):
                    continue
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

        # Cross-type forbidden fields on graded sub-items
        for bad in STRUCTURED_FORBIDDEN.get(tc, ()):
            if bad in ("parent_id", "material_item_ids") and il.get("id"):
                continue
            if il.get(bad) not in (None, "", []):
                errs.append((qid, f"{loc}: {tc} sub-item cannot carry '{bad}'"))
        if tc == "fill_blank" and not (isinstance(il.get("blanks"), list) and len(il["blanks"]) > 0):
            errs.append((qid, f"{loc}: fill_blank sub-item missing blanks"))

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
    ws_dir: str = None,
    problems_out: list = None,
    require_vision_qa: bool = False,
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
        spath = normalize_source_path(m)
        sec_key = " / ".join(spath) if len(spath) >= 2 else f"{m.get('chapter_name', '')}::{m.get('node_name', '')}"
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

    # 0.1.15 rule-engine QA buckets
    r0115 = {
        "latex_display_mode": [],          # HARD: non-inline displayMode
        "formula_block_flattened": [],     # HARD: flattened multi-line derivation
        "language_mismatch": [],           # HARD: English stem with Chinese analysis/answer note
        "question_no_in_stem": [],         # HARD: printed qnum repeated in stem head
        "derived_not_applied": [],         # HARD: derived-answers.json entry still blank
        "short_answer_empty_content": [],  # HARD: short_answer content=[] (0.1.15 contract)
        "diagram_in_pt_table": [],         # HARD: stem-and-leaf / short-division stored as PT table
        "marking_scheme_in_table": [],     # HARD: HKDSE 1A/1M marking scheme leaked in PT table
        "swallowed_prose_latex": [],       # HARD: EN/CJK prose swallowed into latexFormula
        "raw_latex_in_span": [],           # HARD: raw TeX (\frac, ^{2}, \times) leaked into plain span
        "wrong_choice_right_count": [],    # HARD: single_choice != 1 right OR multiple_choice < 2 right
        "choice_stem_placement": [],       # HARD: standalone choice has empty item_list[0].text OR non-empty content
        "dup_image_in_field": [],          # HARD: accidental duplicated cropped/diagram image URL in same field
        "image_caption_nonempty": [],      # HARD: image node carries visible filename/caption under image
        "stale_local_type_id": [],         # HARD: local exercise.type / type_id out of sync
        "derived_warn": [],                # WARN: invalid/orphan derived-answers.json entry
        "option_label_prefix": [],         # WARN (strict_deep -> HARD): A./(B) left in option text
        "stem_list_flattened": [],         # WARN (strict_deep -> HARD): numbered list squashed in span
        "score_annotation_leak": [],       # WARN (strict_deep -> HARD): (2 marks)/(2 分) left in text
        "retype_hint": [],                 # WARN: short_answer w/ hierarchical subparts or flat structured
        "table_item_mismatch": [],         # WARN: short_answer PT table data rows != item_list count
        "group_stimulus_warn": [],         # WARN: duplicate group material / unlifted lead / missing range
        "figure_placeholder_dropped": [],  # WARN: unit weixue-fig placeholders unreferenced
    }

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

        # --- 0.1.15 deterministic checks ---
        bad_modes = find_bad_latex_display_modes(x)
        if bad_modes:
            r0115["latex_display_mode"].append((qid, bad_modes[:3]))
        for loc, sample in find_flattened_formula_blocks(x):
            r0115["formula_block_flattened"].append((qid, loc, sample))
        for loc, sample in find_language_mismatches(x):
            r0115["language_mismatch"].append((qid, loc, sample))
        for sample in find_question_no_in_stem(x):
            r0115["question_no_in_stem"].append((qid, sample))
        opt_hits = find_option_label_prefixes(x)
        if opt_hits:
            r0115["option_label_prefix"].append((qid, [h["letter"] for h in opt_hits[:4]]))
        for loc, sample in find_flattened_stem_lists(x):
            r0115["stem_list_flattened"].append((qid, loc, sample))
        for loc, kind, preview in find_diagram_pt_tables(x):
            r0115["diagram_in_pt_table"].append((qid, loc, kind, preview))
        for loc, cell in find_marking_scheme_in_tables(x):
            r0115["marking_scheme_in_table"].append((qid, loc, cell))
        sw_hits, raw_hits = find_swallowed_prose_and_raw_latex(x)
        for loc, tag, sample in sw_hits:
            r0115["swallowed_prose_latex"].append((qid, loc, tag, sample))
        for loc, sample in raw_hits:
            r0115["raw_latex_in_span"].append((qid, loc, sample))
        for si, tc, rcnt in find_wrong_choice_right_count(x):
            r0115["wrong_choice_right_count"].append((qid, si, tc, f"right={rcnt}"))
        for err_s in find_stale_local_type_id(x):
            r0115["stale_local_type_id"].append((qid, err_s))

        il_list = x["exercise"].get("item_list", [])
        if not il_list:
            empty_sq.append((qid, 0, "EMPTY_ITEM_LIST"))
        top_txt = extract_text(x.get("content", []))
        il_txts = [il.get("plain_text") or extract_text(il.get("text", [])) for il in il_list]
        all_stem_txt = (top_txt + "\n" + "\n".join(il_txts)).strip()
        all_ans_txt = "\n".join(extract_text(il.get("answer", [])) for il in il_list)
        all_ana_txt = "\n".join(extract_text(il.get("analysis", [])) for il in il_list)

        # Score annotation leak check on stem/options
        score_hits = find_score_annotations(all_stem_txt)
        if score_hits:
            r0115["score_annotation_leak"].append((qid, score_hits[:3]))

        # short_answer 0.1.15 checks: non-empty content, RETYPE_HINT, TABLE_ITEM_MISMATCH
        if qt in ("single_choice", "multiple_choice"):
            if _has_rich_content(x.get("content")):
                r0115["choice_stem_placement"].append((qid, "NONEMPTY_TOP_CONTENT"))
            if il_list and not _has_rich_content(il_list[0].get("text")):
                r0115["choice_stem_placement"].append((qid, "EMPTY_ITEM0_TEXT"))
        elif qt == "short_answer":
            if not _has_rich_content(x.get("content")):
                r0115["short_answer_empty_content"].append(qid)
            sp_info = count_sub_parts(all_stem_txt)
            if sp_info["hierarchical"]:
                r0115["retype_hint"].append((qid, f"short_answer has hierarchical subparts {sp_info['labels'][:6]} -> consider structured"))
            trows = count_table_data_rows(x.get("content", []))
            if trows >= 2 and len(il_list) != trows:
                r0115["table_item_mismatch"].append((qid, f"table_rows={trows} vs items={len(il_list)}"))
        elif qt == "structured":
            has_container = any(sq.get("type_code") in NON_ANSWERABLE_TYPES for sq in il_list)
            all_flat_sa = bool(il_list) and all(sq.get("type_code") == "short_answer" and not sq.get("parent_key") and not sq.get("parent_id") for sq in il_list)
            if not has_container and all_flat_sa:
                r0115["retype_hint"].append((qid, "structured has only flat short_answer items & no containers/materials -> consider short_answer"))
        elif qt in ("group_reading", "group_listening"):
            if content_lead(x):
                r0115["group_stimulus_warn"].append((qid, "content[0] looks like question-number lead instruction"))
            dups = duplicate_material_groups(x)
            if dups:
                r0115["group_stimulus_warn"].append((qid, f"groups{dups} duplicate top-level content"))
            if not has_source_question_range(x):
                r0115["group_stimulus_warn"].append((qid, "missing attribute.source_question_range"))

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
        # Check non-empty image captions (never show filenames below images online)
        def _check_img_captions(node):
            if isinstance(node, list):
                for _c in node:
                    _check_img_captions(_c)
            elif isinstance(node, dict):
                if node.get("_type") == "image":
                    _cap = str(node.get("caption") or "").strip()
                    if _cap:
                        r0115["image_caption_nonempty"].append((qid, _cap[:60]))
                for _v in node.values():
                    if isinstance(_v, (list, dict)):
                        _check_img_captions(_v)
        _check_img_captions(x.get("content", []))
        _check_img_captions(x.get("instruction_json", []))
        _check_img_captions(il_list)
        # Check accidental duplicated cropped/diagram image URLs within the same field
        if not meta.get("allow_dup_images"):
            for _floc, _fblks in [("content", x.get("content", []))] + [
                (f"sq[{_si}].{_fk}", _sq.get(_fk, []))
                for _si, _sq in enumerate(il_list)
                for _fk in ("text", "answer", "analysis")
            ]:
                _furls = []
                collect_images(_fblks, _furls)
                if len(_furls) > len(set(_furls)):
                    _seen_fu = set()
                    for _u in _furls:
                        if _u in _seen_fu:
                            _bn = os.path.basename(_u)
                            if _bn.startswith(("vec_", "vfix_", "tbl_", "sol_", "opt_", "diag_", "rec_", "af_")):
                                r0115["dup_image_in_field"].append((qid, _floc, _bn))
                                break
                        _seen_fu.add(_u)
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

    # Derived-answers ledger & dropped unit figure-placeholder audit (when ws_dir supplied on full_book)
    if ws_dir and os.path.isdir(ws_dir):
        dv = validate_derived_answers(ws_dir, items)
        r0115["derived_not_applied"].extend(dv["not_applied"])
        r0115["derived_warn"].extend([("DERIVED_INVALID", x) for x in dv["invalid"]])
        r0115["derived_warn"].extend([("DERIVED_ORPHAN", x) for x in dv["orphan"]])
        units_dir = os.path.join(ws_dir, "units")
        if os.path.isdir(units_dir):
            ph_re = re.compile(r"weixue-fig:p\d+-f\d+")
            unit_phs = set()
            for fn in sorted(os.listdir(units_dir)):
                if re.fullmatch(r"u\d+\.md", fn, re.I):
                    with open(os.path.join(units_dir, fn), encoding="utf-8", errors="ignore") as f:
                        unit_phs.update(ph_re.findall(f.read()))
            if unit_phs:
                blob = json.dumps(items, ensure_ascii=False)
                dec_path = os.path.join(ws_dir, "decisions.jsonl")
                dec_txt = open(dec_path, encoding="utf-8", errors="ignore").read() if os.path.isfile(dec_path) else ""
                for ph in sorted(unit_phs):
                    if ph not in blob and ph not in dec_txt:
                        r0115["figure_placeholder_dropped"].append(ph)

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
    # Print 0.1.15 rule checks
    print(
        f"  rules_0115(hard): latex_display_mode={len(r0115['latex_display_mode'])}, "
        f"formula_flattened={len(r0115['formula_block_flattened'])}, "
        f"lang_mismatch={len(r0115['language_mismatch'])}, "
        f"qnum_in_stem={len(r0115['question_no_in_stem'])}, "
        f"derived_not_applied={len(r0115['derived_not_applied'])}, "
        f"sa_empty_content={len(r0115['short_answer_empty_content'])}, "
        f"diag_pt_table={len(r0115['diagram_in_pt_table'])}, "
        f"ms_in_table={len(r0115['marking_scheme_in_table'])}, "
        f"swallowed_latex={len(r0115['swallowed_prose_latex'])}, "
        f"raw_latex_span={len(r0115['raw_latex_in_span'])}, "
        f"wrong_choice_cnt={len(r0115['wrong_choice_right_count'])}, "
        f"choice_stem={len(r0115['choice_stem_placement'])}, "
        f"dup_img={len(r0115['dup_image_in_field'])}, "
        f"img_cap={len(r0115['image_caption_nonempty'])}, "
        f"stale_type_id={len(r0115['stale_local_type_id'])}"
    )
    print(
        f"  rules_0115(warn): opt_label_prefix={len(r0115['option_label_prefix'])}, "
        f"stem_list_flat={len(r0115['stem_list_flattened'])}, "
        f"score_leak={len(r0115['score_annotation_leak'])}, "
        f"retype_hint={len(r0115['retype_hint'])}, "
        f"table_mismatch={len(r0115['table_item_mismatch'])}, "
        f"group_stim={len(r0115['group_stimulus_warn'])}, "
        f"fig_dropped={len(r0115['figure_placeholder_dropped'])}, "
        f"derived_warn={len(r0115['derived_warn'])}"
    )
    for rk in (
        "latex_display_mode", "formula_block_flattened", "language_mismatch",
        "question_no_in_stem", "derived_not_applied", "short_answer_empty_content",
        "diagram_in_pt_table", "marking_scheme_in_table", "swallowed_prose_latex",
        "raw_latex_in_span", "wrong_choice_right_count", "choice_stem_placement", "dup_image_in_field", "image_caption_nonempty", "stale_local_type_id",
        "option_label_prefix", "stem_list_flattened", "score_annotation_leak",
        "retype_hint", "table_item_mismatch", "group_stimulus_warn",
        "figure_placeholder_dropped", "derived_warn",
    ):
        if r0115[rk]:
            print(f"    -> {rk}: {r0115[rk][:5]}")

    vqa_res = None
    if ws_dir and os.path.isdir(ws_dir):
        vqa_res = verify_vision_qa_stamp(ws_dir, items)
        vqa_tag = "PASS" if vqa_res["ok"] else ("FAIL" if require_vision_qa else "PENDING")
        print(f"  vision_qa_100pct: [{vqa_tag}] {vqa_res.get('message', '')}")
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
    hard_0115_fail = any(
        r0115[k]
        for k in (
            "latex_display_mode", "formula_block_flattened", "language_mismatch",
            "question_no_in_stem", "derived_not_applied", "short_answer_empty_content",
            "diagram_in_pt_table", "marking_scheme_in_table", "swallowed_prose_latex",
            "raw_latex_in_span", "wrong_choice_right_count", "choice_stem_placement", "dup_image_in_field", "image_caption_nonempty", "stale_local_type_id",
        )
    )
    vision_qa_fail = bool(require_vision_qa and vqa_res is not None and not vqa_res["ok"])
    strict_fail = strict_deep and bool(
        deep["opt_same_text"]
        or deep["pipe_table_plus_vec"]
        or r0115["option_label_prefix"]
        or r0115["stem_list_flattened"]
        or r0115["score_annotation_leak"]
    )

    # Record structured problems list for problems.json / checks.json
    if isinstance(problems_out, list):
        def _push(code, level, entries):
            for ent in entries:
                problems_out.append({"dataset": label, "code": code, "level": level, "detail": ent})

        _push("SECTION_GAPS", "hard", gaps)
        _push("STUB_BLOCK", "hard", stubs)
        _push("BAD_MARKER", "hard", bad_markers)
        _push("EMPTY_SUBQUESTION", "hard", empty_sq)
        _push("TYPE_STRUCTURE_MISMATCH", "hard", structured_errors)
        _push("WAF_LEAK", "hard", waf_leaks)
        _push("BARE_PCT_LATEX", "hard", bare_pct_latex)
        _push("UNSPLIT_2COL", "hard", unsplit_2col)
        _push("ANS_COLLISION", "hard", ans_collisions)
        _push("MISSING_FIGURE_FILE", "hard", missing_files)
        _push("UNUSED_FIGURE_FILE", "hard", unused_figs)
        _push("DARK_FIGURE_ALPHA_LOSS", "hard", dark_figs)
        _push("CUE_NO_FIG", "hard", cue_no_fig)
        _push("LATEX_DISPLAY_MODE", "hard", r0115["latex_display_mode"])
        _push("FORMULA_BLOCK_FLATTENED", "hard", r0115["formula_block_flattened"])
        _push("LANGUAGE_MISMATCH", "hard", r0115["language_mismatch"])
        _push("QUESTION_NO_IN_STEM", "hard", r0115["question_no_in_stem"])
        _push("DERIVED_NOT_APPLIED", "hard", r0115["derived_not_applied"])
        _push("SHORT_ANSWER_EMPTY_CONTENT", "hard", r0115["short_answer_empty_content"])
        _push("DIAGRAM_IN_PT_TABLE", "hard", r0115["diagram_in_pt_table"])
        _push("MARKING_SCHEME_IN_TABLE", "hard", r0115["marking_scheme_in_table"])
        _push("SWALLOWED_PROSE_LATEX", "hard", r0115["swallowed_prose_latex"])
        _push("RAW_LATEX_IN_SPAN", "hard", r0115["raw_latex_in_span"])
        _push("WRONG_CHOICE_RIGHT_COUNT", "hard", r0115["wrong_choice_right_count"])
        _push("CHOICE_STEM_PLACEMENT", "hard", r0115["choice_stem_placement"])
        _push("DUP_IMAGE_IN_FIELD", "hard", r0115["dup_image_in_field"])
        _push("IMAGE_CAPTION_NONEMPTY", "hard", r0115["image_caption_nonempty"])
        _push("STALE_LOCAL_TYPE_ID", "hard", r0115["stale_local_type_id"])
        if vqa_res is not None and not vqa_res["ok"]:
            _push("VISION_QA_100PCT", "hard" if require_vision_qa else "warn", [vqa_res.get("message", "")])
        for dk in (
            "opt_placeholder", "opt_empty_no_img", "sol_skipped", "skip_no_sol",
            "pipe_table_text", "pua_chars", "broken_dollar_math", "em_dollar", "pipe_in_latex",
            "leaked_headers", "flattened_stem_leaf",
        ):
            _push(dk.upper(), "hard", deep[dk])
        if mcp_mismatch:
            _push("MCP_IMPORT_MISMATCH", "hard", [mcp_mismatch])
        _push("OPTION_LABEL_PREFIX", "hard" if strict_deep else "warn", r0115["option_label_prefix"])
        _push("STEM_LIST_FLATTENED", "hard" if strict_deep else "warn", r0115["stem_list_flattened"])
        _push("SCORE_ANNOTATION_LEAK", "hard" if strict_deep else "warn", r0115["score_annotation_leak"])
        _push("RETYPE_HINT", "warn", r0115["retype_hint"])
        _push("TABLE_ITEM_MISMATCH", "warn", r0115["table_item_mismatch"])
        _push("GROUP_STIMULUS_WARN", "warn", r0115["group_stimulus_warn"])
        _push("FIGURE_PLACEHOLDER_DROPPED", "warn", r0115["figure_placeholder_dropped"])
        _push("DERIVED_WARN", "warn", r0115["derived_warn"])

    ok = not (
        gaps or stubs or bad_markers or empty_sq or structured_errors or missing_files or unused_figs
        or cue_no_fig or clipped or waf_leaks or bare_pct_latex or dark_figs
        or unsplit_2col or ans_collisions or hard_deep_fail or hard_0115_fail or strict_fail or mcp_mismatch
        or vision_qa_fail
    )
    return ok


def main():
    parser = argparse.ArgumentParser(description="Quality audit across chapter or full-book items.json datasets (strictly aligned with weixue-question 0.1.15).")
    parser.add_argument("--workspace", required=True, help="Book workspace dir, e.g. workspaces/1A")
    parser.add_argument("--sections", nargs="*", help="Subdirs to check (default: auto-detect */items.json + full_book_items.json)")
    parser.add_argument("--check-crops", action="store_true", help="Fail if any figure PNG has ink touching its outer 2px border (edge-clip risk)")
    parser.add_argument("--strict-deep", action="store_true", help="Also fail on WARN-level deep & 0.1.15 checks (opt_same_text, pipe_table_plus_vec, option_label_prefix, stem_list_flattened, score_annotation_leak, short_answer_empty_content)")
    parser.add_argument("--no-katex", action="store_true", help="Skip real KaTeX compilation check via scripts/check_katex.js")
    parser.add_argument("--require-vision-qa", action="store_true", help="Fail if mandatory 100%% multimodal vision QA stamp (`vision_qa/vision_qa_passed.json`) is missing or incomplete")
    parser.add_argument("--no-write-checks", action="store_true", help="Do not write problems.json / checks.json state fingerprint")
    args = parser.parse_args()

    ws = args.workspace if os.path.isabs(args.workspace) else os.path.join(ROOT, args.workspace)
    all_ok = True
    all_problems = []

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
            all_problems.append({"dataset": sub, "code": "MISSING_ITEMS_JSON", "level": "hard", "detail": p})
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
            problems_out=all_problems,
        )
        all_ok = all_ok and ok

    full_p = os.path.join(ws, "full_book_items.json")
    full_count = 0
    if os.path.exists(full_p):
        d = json.load(open(full_p, encoding="utf-8"))
        full_count = len(d.get("items", []))
        full_mcp_p = os.path.join(ws, "full_book_mcp_import.json")
        ok = audit_items(
            "full_book",
            d.get("items", []),
            fig_dir=None,
            check_disk_figs=False,
            strict_deep=args.strict_deep,
            mcp_import_path=full_mcp_p if os.path.exists(full_mcp_p) else None,
            ws_dir=ws,
            problems_out=all_problems,
            require_vision_qa=args.require_vision_qa,
        )
        all_ok = all_ok and ok
        if not args.no_katex:
            k_ok, k_msg = run_real_katex_check(full_p)
            print(f"  real_katex_engine: {k_msg}")
            if not k_ok:
                all_problems.append({"dataset": "full_book", "code": "KATEX_COMPILE_ERROR", "level": "hard", "detail": k_msg})
            all_ok = all_ok and k_ok

    if not args.no_write_checks and os.path.isdir(ws):
        c_path, p_path = write_checks_and_problems(
            ws,
            all_problems,
            summary={"workspace": os.path.basename(os.path.normpath(ws)), "full_items": full_count, "sections": len(sub_dirs), "strict_deep": args.strict_deep},
        )
        print(f"[Checks] Wrote fingerprint -> {os.path.relpath(c_path, ROOT)} & {os.path.relpath(p_path, ROOT)}")

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
