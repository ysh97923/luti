# -*- coding: utf-8 -*-
"""Comprehensive 14-dimension audit for 2B_TR (beyond audit_dataset.py hard gates)."""
import json
import pathlib
import re
from PIL import Image

WS = pathlib.Path("workspaces/2B_TR")
FULL_ITEMS = WS / "full_book_items.json"

INTENTIONAL_PIPE_PLUS_VEC = {"qb_qb_31_09"}  # vec_ is blank grid only; pipe text is raw dataset
PUBLISHER_DUP_OPT = {"qb_qb_11_48"}  # authentic print duplicate A/C in QB_2B_Ch08_mc_E.docx


def block_text(blks):
    parts = []
    for b in blks or []:
        for c in b.get("children") or []:
            t = c.get("_type")
            if t == "image":
                continue
            parts.append(c.get("latex", "") if t == "latexFormula" else c.get("text", ""))
    return "\n".join(parts)


def block_imgs(blks):
    out = []
    for b in blks or []:
        for c in b.get("children") or []:
            if c.get("_type") == "image":
                out.append(c.get("src") or "")
    return out


def main():
    raw = json.loads(FULL_ITEMS.read_text("utf-8"))
    items = raw["items"]

    res = {
        "total_items": len(items),
        "total_subqs": 0,
        "total_mcqs": 0,
        "opt_placeholder": [],
        "opt_empty_no_img": [],
        "opt_same_text_bug": [],
        "opt_count_weird": [],
        "sol_skipped": [],
        "skip_no_sol": [],
        "empty_answer": [],
        "pua_chars": [],
        "broken_dollar_math": [],
        "em_dollar": [],
        "pipe_in_latex": [],
        "leaked_headers": [],
        "pipe_table_plus_vec": [],
        "flattened_stem_leaf": [],
        "missing_img_files": [],
        "all_img_refs": set(),
    }

    def scan_blocks(blks, qid, loc):
        for b in blks or []:
            ch = b.get("children") or []
            has_dollar = any(c.get("_type") == "span" and "$" in (c.get("text") or "") for c in ch)
            if has_dollar:
                joined = "".join(c.get("text", "") for c in ch if c.get("_type") == "span")
                if any(k in joined for k in ("\\", "^{", "_{")) or re.search(r"[A-Za-z0-9\})\]]\$", joined):
                    res["broken_dollar_math"].append((qid, loc, joined[:100]))
            bplain = "".join(c.get("text", "") for c in ch if c.get("_type") == "span").strip()
            if re.match(r"^Refer to HK(?:DSE|CEE)\b", bplain, re.I):
                res["leaked_headers"].append((qid, loc, bplain[:80]))
            for c in ch:
                ct = c.get("_type")
                if ct == "image":
                    src = c.get("src") or ""
                    res["all_img_refs"].add(src)
                    fp = pathlib.Path(src.lstrip("/"))
                    if not fp.exists():
                        res["missing_img_files"].append((qid, loc, src))
                else:
                    t = c.get("latex", "") if ct == "latexFormula" else c.get("text", "")
                    if ct == "span" and "em" in (c.get("marks") or []) and "$" in t:
                        res["em_dollar"].append((qid, loc, t[:80]))
                    if ct == "latexFormula" and "|" in t and not re.search(r"\\left\||\\right\||\\begin\{array\}|\\begin\{tabular\}", t):
                        res["pipe_in_latex"].append((qid, loc, t[:80]))
                    for ch_c in t:
                        if 0xF000 <= ord(ch_c) <= 0xF8FF:
                            res["pua_chars"].append((qid, loc, hex(ord(ch_c)), t[:60]))

    for it in items:
        qid = it["id"]
        scan_blocks(it.get("content"), qid, "stem")
        all_stem_blks = list(it.get("content") or [])
        for sq in it["exercise"]["item_list"]:
            res["total_subqs"] += 1
            all_stem_blks.extend(sq.get("text") or [])
            scan_blocks(sq.get("text"), qid, "sq_text")
            if isinstance(sq.get("answer"), list):
                scan_blocks(sq.get("answer"), qid, "answer")
            scan_blocks(sq.get("analysis"), qid, "analysis")

            opts = sq.get("options") or []
            if sq.get("type_code") in ("single_choice", "multiple_choice") or opts:
                res["total_mcqs"] += 1
                if len(opts) != 4:
                    res["opt_count_weird"].append((qid, len(opts)))
                opt_txts = []
                for oi, o in enumerate(opts):
                    scan_blocks(o.get("text"), qid, f"opt_{oi}")
                    ot = block_text(o.get("text")).strip()
                    oimgs = block_imgs(o.get("text"))
                    if not ot and not oimgs:
                        res["opt_empty_no_img"].append((qid, oi))
                    if re.match(r"^Option\s+[A-D]$", ot, re.I) and not oimgs:
                        res["opt_placeholder"].append((qid, oi, ot))
                    if ot:
                        opt_txts.append(ot)
                if len(opt_txts) == 4 and len(set(opt_txts)) < 4 and qid not in PUBLISHER_DUP_OPT:
                    res["opt_same_text_bug"].append((qid, opt_txts))
            else:
                ans_t = block_text(sq.get("answer")).strip() if isinstance(sq.get("answer"), list) else str(sq.get("answer") or "").strip()
                ans_imgs = block_imgs(sq.get("answer")) if isinstance(sq.get("answer"), list) else []
                if not ans_t and not ans_imgs:
                    res["empty_answer"].append((qid, sq.get("sort")))
                ana_t = block_text(sq.get("analysis")).strip()
                ana_imgs = block_imgs(sq.get("analysis"))
                if "skipped" in ans_t.lower() and not ana_t and not ana_imgs:
                    res["skip_no_sol"].append((qid, sq.get("sort")))

            ana_t2 = block_text(sq.get("analysis")).strip()
            if "solution is skipped" in ana_t2.lower():
                res["sol_skipped"].append((qid, sq.get("sort")))

        st_txt = block_text(all_stem_blks)
        st_imgs = block_imgs(all_stem_blks)
        if "|" in st_txt and any("vec_" in u for u in st_imgs) and qid not in INTENTIONAL_PIPE_PLUS_VEC:
            res["pipe_table_plus_vec"].append(qid)
        if "stem" in st_txt.lower() and "leaf" in st_txt.lower() and "|" in st_txt:
            for ln in st_txt.splitlines():
                if "|" in ln and re.search(r"\b\d+\s+\d+(?:\s+\d+)*\s*\|", ln) and "stem" not in ln.lower():
                    res["flattened_stem_leaf"].append((qid, ln[:80]))

    print("=== COMPREHENSIVE 14-DIMENSION AUDIT REPORT ===")
    print(f"  total_items          : {res['total_items']}")
    print(f"  total_subqs          : {res['total_subqs']}")
    print(f"  total_mcqs           : {res['total_mcqs']}")
    print(f"  unique_img_refs      : {len(res['all_img_refs'])}")
    gates = [
        "opt_placeholder", "opt_empty_no_img", "opt_same_text_bug", "opt_count_weird",
        "sol_skipped", "skip_no_sol", "empty_answer", "pua_chars",
        "broken_dollar_math", "em_dollar", "pipe_in_latex", "leaked_headers",
        "pipe_table_plus_vec", "flattened_stem_leaf", "missing_img_files",
    ]
    all_zero = True
    for g in gates:
        cnt = len(res[g])
        mark = "PASS" if cnt == 0 else "FAIL"
        if cnt > 0:
            all_zero = False
        print(f"  [{mark}] {g:22s}: {cnt}")
        if cnt > 0:
            for sample in res[g][:5]:
                print("       ->", sample)
    print("\nOVERALL 14-DIM AUDIT:", "ALL PASS (0 DEFECTS)" if all_zero else "DEFECTS REMAIN")


if __name__ == "__main__":
    main()
