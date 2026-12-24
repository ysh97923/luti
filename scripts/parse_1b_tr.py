# -*- coding: utf-8 -*-
"""
Structured DOCX-Draft Parser for `1B_TR` (教图 创新数学【教师资源 英文版】 1B).

    # Module-level shared answer maps (e.g. WB_1B_Answers_E.docx shared across all Workbook chapters)
    mod_ans_maps = {}
    for s in sources:
        if s["role"] != "answer":
            continue
        jpath = os.path.join(DRAFT_DIR, f"{s['key']}.json")
        if not os.path.exists(jpath):
            continue
        ad = json.load(open(jpath, encoding="utf-8"))
        am = base.parse_numbered_map(ad.get("blocks", []))
        mod_ans_maps.setdefault(s["module"], {}).update(am)

XML-first branch: consumes `workspaces/1B_TR/docx_draft/*.json` extracted by
`scripts/docx_extract.py` (no bulk PDF pre-conversion), pairs question docs with
their external Answers/Solutions siblings, and writes:
  - workspaces/1B_TR/<mod>/items.json
  - workspaces/1B_TR/full_book_items.json
  - workspaces/1B_TR/full_book_mcp_import.json
  - Updated workspaces/manifest.json with a unified 1B_TR Home Page card.
"""
import json
import os
import re
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import parse_1a_tr as base
from weixue_builder import ChapterBuilder, register_book_manifest

BOOK_ID = "1B_TR"
BOOK_NAME = "教图 创新数学【教师资源 英文版】 1B"
WS_DIR = os.path.join(ROOT, "workspaces", BOOK_ID)
DRAFT_DIR = os.path.join(WS_DIR, "docx_draft")
MANIFEST_PATH = os.path.join(ROOT, "books", BOOK_ID, "sources.json")

base.RAW_MEDIA_DIR = os.path.join(DRAFT_DIR, "raw_media")

CH_TITLES = {
    7: "Chapter 7 Numerical Estimation",
    8: "Chapter 8 Coordinate Geometry (1)",
    9: "Chapter 9 Percentages (1)",
    10: "Chapter 10 Identities",
    11: "Chapter 11 Angles and Parallel Lines",
    12: "Chapter 12 Statistical Charts (1)",
}

SEC_TITLES = {
    "7.1": "7.1 Place Values and Approximate Values",
    "7.2": "7.2 Rounding up, Rounding down and Rounding off",
    "7.3": "7.3 Significant Figures",
    "7.4": "7.4 Estimation",
    "8.1": "8.1 Rectangular Coordinate Planes",
    "8.2": "8.2 Points in the Plane",
    "8.3": "8.3 Translation",
    "8.4": "8.4 Reflection",
    "9.0": "9.0 Preparatory",
    "9.1": "9.1 Percentages",
    "9.2": "9.2 Percentage Change",
    "9.3": "9.3 Profit and Loss",
    "9.4": "9.4 Simple and Compound Interest",
    "10.0": "10.0 Preparatory",
    "10.1": "10.1 Expansion",
    "10.2": "10.2 Factorization of Difference of Two Squares",
    "10.3": "10.3 Factorization of Perfect Squares",
    "11.1": "11.1 Angles and Lines",
    "11.2": "11.2 Parallel Lines",
    "11.3": "11.3 Angles of a Triangle",
    "11.4": "11.4 Angles of a Polygon",
    "11.5": "11.5 Angles of a Quadrilateral",
    "12.0": "12.0 Preparatory",
    "12.1": "12.1 Statistical Charts",
    "12.2": "12.2 More About Bar Charts",
    "12.3": "12.3 Pie Charts",
    "12.4": "12.4 Selection of Charts",
}

BRIDGING_UNITS = {
    "01": "01 Numbers and Arithmetic Operations",
    "02": "02 Basic Algebra",
    "03": "03 Approximate Value",
    "04": "04 Simple Percentage",
    "05": "05 Basic Geometry",
    "06": "06 Perimeter, Area, Volume and Speed",
    "07": "07 Simple Statistical Chart",
}

EXAM_PACK_TITLES = {
    "01": "01 Percentages", "02": "02 Rate, Ratio and Variations",
    "03": "03 Estimation, Approximation and Error", "04": "04 Polynomials",
    "05": "05 Formulas and Sequences", "06": "06 Equations",
    "07": "07 Functions and Graphs", "09": "09 Inequalities and Linear Programming",
    "10": "10 Mensuration", "11": "11 Geometry",
    "12": "12 Symmetry and Transformation", "13": "13 Coordinate Geometry",
    "14": "14 Trigonometry", "15": "15 Probability", "16": "16 Statistics",
}

MODULES_ORDER = [
    (1, "wb", "01 Workbook", "Workbook"),
    (2, "qb", "02 Question Bank", "Question Bank"),
    (3, "lesson_ws", "03 Lesson Worksheets", "Lesson Worksheets"),
    (4, "further_practice", "04 Further Practice", "Further Practice"),
    (5, "prep_ws", "05 Preparation Worksheets", "Preparation Worksheets"),
    (6, "test_paper", "06 Test Paper", "Test Paper"),
    (7, "exam", "07 Exam", "Exam"),
    (8, "tsa_ws", "08 TSA Preparation Worksheets", "TSA Preparation Worksheets"),
    (9, "dse_ws", "09 DSE Preparation Worksheets", "DSE Preparation Worksheets"),
    (10, "bridging_ex", "10 Exercises for Bridging to S1", "Exercises for Bridging to S1"),
    (11, "bridging_course", "11 Mathematics Bridging Course (P6 to S1)", "Mathematics Bridging Course (P6 to S1)"),
    (12, "exam_pack", "12 All-in-one Exam Pack", "All-in-one Exam Pack"),
]


def clean_section_label(mod_key: str, s: dict) -> str | None:
    """Map raw file metadata to the approved clean catalog section name (zero 1B / _E / folder junk)."""
    lbl = s["label"]
    if "contents" in lbl.lower() or "appendix" in lbl.lower():
        return None
    if mod_key == "wb":
        if "rev" in lbl.lower():
            return "Revision Test (Multiple-choice Questions)"
        m_ch = re.search(r"Ch0?(\d)", lbl, re.I)
        if m_ch:
            return CH_TITLES.get(int(m_ch.group(1)), f"Chapter {int(m_ch.group(1))}")
    if mod_key == "qb":
        m_sec = re.search(r"Ch0?(\d)_(\d+\.\d+)", lbl, re.I)
        if m_sec:
            return SEC_TITLES.get(m_sec.group(2), m_sec.group(2))
        m_mc = re.search(r"Ch0?(\d)_mc", lbl, re.I)
        if m_mc:
            return f"Chapter {int(m_mc.group(1))} Multiple-choice Questions"
        m_ic = re.search(r"Ch0?(\d)_ic", lbl, re.I)
        if m_ic:
            return f"Chapter {int(m_ic.group(1))} Integrated Questions"
    if mod_key in ("lesson_ws", "further_practice"):
        tier = "Boosting" if "boosting" in lbl.lower() else "Basic"
        m_sec = re.search(r"Ch0?\d_(\d+\.\d+)", lbl, re.I)
        if m_sec:
            return f"{tier} · {m_sec.group(1)}"
    if mod_key == "prep_ws":
        m_sec = re.search(r"Ch0?\d_(\d+\.\d+)", lbl, re.I)
        if m_sec:
            return SEC_TITLES.get(m_sec.group(1), m_sec.group(1))
    if mod_key == "test_paper":
        m_sq = re.search(r"SectionQuiz_1B_Ch0?\d_(\d+\.\d+)", lbl, re.I)
        if m_sq:
            return f"Section Quiz {m_sq.group(1)}"
        m_ct = re.search(r"ChapterTest_1B_Ch0?(\d)(_pre)?", lbl, re.I)
        if m_ct:
            ch_n = int(m_ct.group(1))
            return f"Chapter Test {ch_n} (Pre)" if m_ct.group(2) else f"Chapter Test {ch_n}"
    if mod_key == "exam":
        if "_YA_P1" in lbl:
            return "Final Exam (Paper 1)"
        if "_YA_P2" in lbl:
            return "Final Exam (Paper 2)"
        return "Second Term Exam"
    if mod_key in ("tsa_ws", "dse_ws"):
        m_ch = re.search(r"Ch0?(\d)", lbl, re.I)
        if m_ch:
            return CH_TITLES.get(int(m_ch.group(1)), f"Chapter {int(m_ch.group(1))}")
    if mod_key in ("bridging_ex", "bridging_course"):
        m_u = re.search(r"_(\d{2})_", lbl)
        if m_u:
            return BRIDGING_UNITS.get(m_u.group(1), f"Unit {m_u.group(1)}")
    if mod_key == "exam_pack":
        m_ep = re.match(r"^(\d{2})_", lbl)
        if m_ep:
            return EXAM_PACK_TITLES.get(m_ep.group(1), lbl)
    return lbl


def doc_sort_key(mod_key: str, s: dict):
    """Order Basic before Boosting and Section Quiz before Chapter Test cleanly."""
    lbl = s["label"].lower()
    if mod_key in ("lesson_ws", "further_practice"):
        tier = 1 if "boosting" in lbl else 0
        m = re.search(r"ch0?(\d)_(\d+)\.(\d+)", lbl)
        nums = (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else (99, 99, 99)
        return (tier, nums, lbl)
    if mod_key == "test_paper":
        is_ct = 1 if "chaptertest" in lbl else 0
        m = re.search(r"ch0?(\d)(?:_(\d+)\.(\d+))?", lbl)
        ch_n = int(m.group(1)) if m else 99
        s1 = int(m.group(2)) if (m and m.group(2)) else 0
        s2 = int(m.group(3)) if (m and m.group(3)) else 0
        is_main = 0 if "_pre_" in lbl else 1
        return (is_ct, ch_n, s1, s2, is_main, lbl)
    if mod_key == "wb":
        m = re.search(r"ch0?(\d)", lbl)
        return (1 if "rev" in lbl else 0, int(m.group(1)) if m else 99, lbl)
    return (0, lbl)


def main():
    cfg = json.load(open(MANIFEST_PATH, encoding="utf-8"))
    sources = cfg["sources"]

    ans_docs, sol_docs, q_docs = {}, {}, []
    for s in sources:
        if s["role"] == "answer":
            ans_docs[base.normalize_stem_match_key(s)] = s
        elif s["role"] == "solution":
            sol_docs[base.normalize_stem_match_key(s)] = s
        else:
            q_docs.append(s)

    by_mod = {}
    for s in q_docs:
        by_mod.setdefault(s["module"], []).append(s)

    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    all_items = []
    chapter_tree = []
    chapter_datasets = []
    page_base = f"/workspaces/{BOOK_ID}/pages_3x"

    for ch_num, mod_key, ch_full, ch_short in MODULES_ORDER:
        docs = sorted(by_mod.get(mod_key, []), key=lambda x: doc_sort_key(mod_key, x))
        if not docs:
            continue
        cb = ChapterBuilder(
            ch_num=ch_num,
            ch_title=ch_full,
            ws_sub=mod_key,
            book_prefix=BOOK_ID,
            book_name=BOOK_NAME,
            source_pdf=os.path.join(ROOT, cfg["base_dir"]),
        )
        cb.page_base = page_base
        mod_fig_dir = os.path.join(WS_DIR, mod_key, "figures")
        sec_idx = 0
        sec_counts = {}
        sec_order = []
        shared_ans = mod_ans_maps.get(mod_key, {})

        for s in docs:
            sec_label = clean_section_label(mod_key, s)
            if not sec_label:
                continue
            jpath = os.path.join(DRAFT_DIR, f"{s['key']}.json")
            if not os.path.exists(jpath):
                continue
            draft = json.load(open(jpath, encoding="utf-8"))
            blocks = draft.get("blocks", [])
            doc_extents = dict(draft.get("media_extents") or {})

            sec_idx += 1
            sec_code = f"{ch_num:02d}.{sec_idx:02d}"
            node_name = f"{sec_code} {sec_label}"
            sec_key = f"s{sec_idx:02d}"

            has_inline_ans = any(
                b["type"] == "p" and re.match(r"^Answer\s*:\s*$", b["text"].strip(), re.I)
                for b in blocks
            )
            if has_inline_ans:
                parsed = base.parse_embedded_qb_blocks(blocks)
                ext_ans, ext_sol = {}, {}
            else:
                parsed, ext_ans, ext_sol = base.parse_generic_blocks(blocks)
            else:
                g_items, ext_ans, ext_sol = base.parse_generic_blocks(pblocks)
                parsed = [(0, q) for q in g_items]

            pair_key = base.normalize_stem_match_key(s)
            if pair_key in ans_docs:
                aj = os.path.join(DRAFT_DIR, f"{ans_docs[pair_key]['key']}.json")
                if os.path.exists(aj):
                    ad = json.load(open(aj, encoding="utf-8"))
                    doc_extents.update(ad.get("media_extents") or {})
                    ablocks = preprocess_blocks(ad.get("blocks", []))
                    a_map, _ = parse_segmented_pair_maps(ablocks, is_answer=True)
                    for k, v in a_map.items():
                        ext_ans.setdefault(k, v)
            if pair_key in sol_docs:
                sj = os.path.join(DRAFT_DIR, f"{sol_docs[pair_key]['key']}.json")
                if os.path.exists(sj):
                    sd = json.load(open(sj, encoding="utf-8"))
                    doc_extents.update(sd.get("media_extents") or {})
                    sblocks = preprocess_blocks(sd.get("blocks", []))
                    a_map, s_map = parse_segmented_pair_maps(sblocks)
                    for k, v in a_map.items():
                        ext_ans.setdefault(k, v)
                    for k, v in s_map.items():
                        ext_sol.setdefault(k, v)
                    sol_entries = parse_sol_entries(sblocks)

            if not parsed:
                continue

            q_seq = 0
            for q in parsed:
                q_seq += 1
                orig_qn = q["orig_qnum"]
                akey = (seg, orig_qn)

                raw_stem = "\n".join(q["stem_lines"])
                stem_txt, stem_imgs, stem_drw = base.clean_text(raw_stem)
                if not stem_txt:
                    q_seq -= 1
                    continue

                figs = []
                for im in stem_imgs:
                    copied = base.copy_fig_to_mod(im, mod_fig_dir, extent_px=doc_extents.get(im), overwrite=False)
                    if copied:
                        figs.append(copied)

                raw_ans = "\n".join(q["ans_lines"]) if q["ans_lines"] else (ext_ans.get(akey, "") or flat_ans.get(orig_qn, ""))
                raw_sol = "\n".join(q["sol_lines"]) if q["sol_lines"] else ext_sol.get(akey, "")
                if (not raw_ans or not raw_sol) and sol_entries:
                    f_ans, f_sol = best_entry_ans_sol(stem_txt, sol_entries)
                    if not raw_ans and f_ans:
                        raw_ans = f_ans
                    if not raw_sol and f_sol:
                        raw_sol = f_sol
                ans_txt, ans_imgs, _ = base.clean_text(raw_ans)
                sol_txt, sol_imgs, _ = base.clean_text(raw_sol)

                sol_figs = []
                for im in sol_imgs + ans_imgs:
                    copied = base.copy_fig_to_mod(im, mod_fig_dir, extent_px=doc_extents.get(im), overwrite=False)
                    if copied:
                        sol_figs.append(copied)

                opts = q.get("opts") or {}
                has_4_opts = all(k in opts for k in ("A", "B", "C", "D"))
                qtype = "short_answer"
                opt_list = None
                opt_figs = None
                correct = None
                if has_4_opts:
                    is_multi = "more than 1 answer" in stem_txt.lower() or "more than one answer" in stem_txt.lower()
                    ans_letters = re.findall(r"\b([A-D])\b", ans_txt.upper())
                    if not ans_letters and sol_txt:
                        m_ans = re.search(r"answer\s+is\s+([A-D])\b", sol_txt, re.I)
                        if m_ans:
                            ans_letters = [m_ans.group(1).upper()]
                    if ans_letters:
                        qtype = "multiple_choice" if (is_multi or len(set(ans_letters)) > 1) else "single_choice"
                        opt_list = []
                        opt_figs = []
                        for k in ("A", "B", "C", "D"):
                            ot, oimgs, _ = base.clean_text(opts[k])
                            of = base.copy_fig_to_mod(oimgs[0], mod_fig_dir, extent_px=doc_extents.get(oimgs[0]), overwrite=False) if oimgs else None
                            opt_list.append(ot if (ot or of) else f"Option {k}")
                            opt_figs.append(of)
                        correct = sorted(set(ord(ch) - ord("A") + 1 for ch in ans_letters))
                        if qtype == "single_choice":
                            correct = correct[0]
                    else:
                        opt_list = []
                        opt_figs = []
                        for k in ("A", "B", "C", "D"):
                            ot, oimgs, _ = base.clean_text(opts[k])
                            of = base.copy_fig_to_mod(oimgs[0], mod_fig_dir, extent_px=doc_extents.get(oimgs[0]), overwrite=False) if oimgs else None
                            opt_list.append(ot if (ot or of) else f"Option {k}")
                            opt_figs.append(of)

                if qtype == "short_answer" and not ans_txt:
                    if sol_txt:
                        ans_txt = sol_txt.splitlines()[-1][:200].strip() or "See solution."
                    else:
                        ans_txt = "Refer to source document."

                flags = []
                if stem_drw and not figs:
                    flags.append("VECTOR_DRAWING_CHECK")

                cb.add(
                    section_key=sec_key,
                    node_name=node_name,
                    qnum=q_seq,
                    page=1,
                    level=1,
                    qtype=qtype,
                    stem=stem_txt,
                    answer=ans_txt,
                    options=opt_list,
                    correct=correct,
                    figure=figs if figs else None,
                    option_figures=opt_figs if (opt_figs and any(opt_figs)) else None,
                    title_num=f"#{q_seq:02d}",
                    flags=flags,
                    analysis=sol_txt if sol_txt else None,
                    analysis_figure=sol_figs if sol_figs else None,
                )
                added_it = cb.items[-1]
                added_it["exercise"]["title"] = f"{ch_short} · {sec_label} #{q_seq:02d}"
                added_it["exercise"]["business_title_map"] = [{"subject_id": 9, "title": f"{q_seq:02d}"}]
                for sq in added_it["exercise"].get("item_list", []):
                    if sq.get("type_code") == "short_answer":
                        has_a = any(
                            (c.get("text", "").strip() or c.get("_type") in ("latexFormula", "image"))
                            for b in sq.get("answer", [])
                            for c in b.get("children", [])
                        )
                        if not has_a:
                            sq["answer"] = [{"_key": f"{added_it['id']}_af{sq.get('sort', 1)}", "_type": "block", "style": "normal", "children": [{"_type": "span", "_key": f"{added_it['id']}_af{sq.get('sort', 1)}-0", "text": ans_txt[:200] or "See solution.", "marks": []}], "markDefs": []}]

                meta_ref = added_it["_meta"]
                q_rel = f"{cfg['base_dir']}/{s['path']}".replace("\\", "/")
                a_src_entry = ans_docs.get(pair_key) or sol_docs.get(pair_key) or s
                s_src_entry = sol_docs.get(pair_key) or (s if sol_txt else None)
                a_rel = f"{cfg['base_dir']}/{a_src_entry['path']}".replace("\\", "/") if a_src_entry else None
                s_rel = f"{cfg['base_dir']}/{s_src_entry['path']}".replace("\\", "/") if s_src_entry else None

                meta_ref["question_doc"] = {
                    "label": os.path.basename(q_rel),
                    "source_docx": q_rel,
                    "start_page": 0,
                    "end_page": 0,
                }
                if a_rel:
                    meta_ref["answer_doc"] = {
                        "label": os.path.basename(a_rel),
                        "source_docx": a_rel,
                        "start_page": 0,
                        "end_page": 0,
                    }
                if s_rel:
                    meta_ref["analysis_doc"] = {
                        "label": os.path.basename(s_rel),
                        "source_docx": s_rel,
                        "start_page": 0,
                        "end_page": 0,
                    }

            if q_seq > 0:
                sec_counts[sec_label] = q_seq
                sec_order.append(sec_label)

        if not cb.items:
            continue

        for it in cb.items:
            m = it["_meta"]
            m["chapter_name"] = ch_short
            m["section_name"] = re.sub(r"^\d{2}\.\d{2}\s+", "", m["node_name"])
            m["chapter_path"] = f"{BOOK_NAME} > {ch_short} > {m['section_name']}"
            m["page_base"] = page_base
            for sq in it.get("exercise", {}).get("item_list", []):
                sq["relationTags"] = [
                    {
                        "subject": {"id": 9, "name": "必修数学"},
                        "chapter": [
                            {"name": BOOK_NAME},
                            {"name": ch_short},
                            {"name": m["section_name"]},
                        ],
                        "subject_tag": [
                            {"node_id": 0, "node_name": f"第{int(m['qnum'])}题"}
                        ],
                    }
                ]
            all_items.append(it)

        cb.save(label=f"{BOOK_NAME} · {ch_short}", update_manifest=False)
        chapter_tree.append({
            "name": ch_short,
            "full_name": ch_full,
            "count": len(cb.items),
            "answer_pages": [],
            "children": [{"name": sn, "count": sec_counts[sn]} for sn in sec_order],
        })
        chapter_datasets.append({
            "id": f"{BOOK_ID}_{mod_key}",
            "label": f"{BOOK_NAME} · {ch_short} ({len(cb.items)}题)",
            "shortLabel": ch_short,
            "count": len(cb.items),
            "itemsUrl": f"/workspaces/{BOOK_ID}/{mod_key}/items.json",
            "pagesBaseUrl": page_base,
            "totalPages": 0,
            "storageKey": f"weixue_review_{BOOK_ID}_{mod_key}_v1",
        })
        print(f"  [MOD] {ch_full:44s}: {len(cb.items):5d} items, {len(sec_order):3d} sections", flush=True)

    full_path = os.path.join(WS_DIR, "full_book_items.json")
    with open(full_path, "w", encoding="utf-8") as f:
        json.dump({
            "build_id": build_id,
            "pipeline": "docx",
            "total_pages": 0,
            "pages_base_url": page_base,
            "source_pdf": os.path.join(ROOT, cfg["base_dir"]),
            "source_manifest": f"books/{BOOK_ID}/sources.json",
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": BOOK_NAME,
            "chapter_tree": chapter_tree,
            "items": all_items,
        }, f, ensure_ascii=False, indent=2)

    subq_total = sum(len(x["exercise"]["item_list"]) for x in all_items)
    mcp_path = os.path.join(WS_DIR, "full_book_mcp_import.json")
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump({
            "schema_target": "weixue-question-bank-线上 / question_import_submit",
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": BOOK_NAME,
            "chapter_tree": chapter_tree,
            "summary": {
                "total_items": len(all_items),
                "total_sub_questions": subq_total,
            },
            "list": [
                {
                    "type": it["type"],
                    "content": it["content"],
                    "exercise": {
                        **it["exercise"],
                        "item_list": [{k: v for k, v in sq.items() if k != "relationTags"} for sq in it["exercise"]["item_list"]],
                    },
                }
                for it in all_items
            ],
        }, f, ensure_ascii=False, indent=2)

    fig_urls = set()

    def collect_figs(obj):
        if isinstance(obj, list):
            for x in obj:
                collect_figs(x)
        elif isinstance(obj, dict):
            if obj.get("_type") == "image":
                u = obj.get("src") or obj.get("url")
                if u:
                    fig_urls.add(u)
            for v in obj.values():
                if isinstance(v, (list, dict)):
                    collect_figs(v)

    for it in all_items:
        collect_figs(it.get("content", []))
        collect_figs(it.get("exercise", {}).get("item_list", []))

    default_ds = {
        "id": f"{BOOK_ID}_full",
        "label": f"{BOOK_NAME} · 全套资源 ({len(all_items)}题)",
        "shortLabel": f"全套 ({len(all_items)}题)",
        "count": len(all_items),
        "itemsUrl": f"/workspaces/{BOOK_ID}/full_book_items.json",
        "pagesBaseUrl": page_base,
        "totalPages": 0,
        "storageKey": f"weixue_review_{BOOK_ID}_full_v1",
    }

    register_book_manifest(
        book_id=BOOK_ID,
        title=BOOK_NAME,
        source_pdf_rel=cfg["base_dir"],
        subject_name="必修数学",
        default_dataset=default_ds,
        chapter_datasets=chapter_datasets,
        total_pages=0,
        question_count=len(all_items),
        subquestion_count=subq_total,
        figure_count=len(fig_urls),
        chapter_count=len(chapter_tree),
        build_id=build_id,
        cover_url="/workspaces/1B/pages_3x/p001.png",
        series="教图 创新数学【教师资源 英文版】",
        category="教师资源",
    )

    print(f"\n[DONE] Unified {BOOK_ID}: {len(all_items)} items, {subq_total} sub-questions, {len(fig_urls)} figures across {len(chapter_tree)} modules -> {full_path}")
    print(f"[DONE] MCP import payload -> {mcp_path}")


if __name__ == "__main__":
    main()
