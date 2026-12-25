# -*- coding: utf-8 -*-
"""
Hot-rebuild ONLY `lesson_ws` inside `workspaces/1B_TR/` using `_Sol.docx` as the
authoritative single-column source (fixing all 55 unsplit 2-col stems and 78
cross-section answer collisions), while keeping all other 11 modules and their
verified vector figures 100% untouched!
"""
import json
import os
import re
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import parse_1a_tr as base
import parse_1b_tr as p1b
from weixue_builder import ChapterBuilder, register_book_manifest

BOOK_ID = "1B_TR"
BOOK_NAME = "教图 创新数学【教师资源 英文版】 1B"
WS_DIR = os.path.join(ROOT, "workspaces", BOOK_ID)
DRAFT_DIR = os.path.join(WS_DIR, "docx_draft")
FULL_PATH = os.path.join(WS_DIR, "full_book_items.json")
MCP_PATH = os.path.join(WS_DIR, "full_book_mcp_import.json")


def main():
    cfg, ch_titles, sec_titles, ep_titles, br_titles = p1b.load_meta()
    sources = cfg["sources"]

    sol_docs = {
        p1b.match_key_1b(s): s
        for s in sources
        if s["module"] == "lesson_ws" and s["role"] == "solution"
    }
    q_docs = sorted(
        [s for s in sources if s["module"] == "lesson_ws" and s["role"] == "question"],
        key=lambda x: p1b.doc_sort_key_1b("lesson_ws", x),
    )

    ch_num, mod_key, ch_full, ch_short = 3, "lesson_ws", "03 Lesson Worksheets", "Lesson Worksheets"
    cb = ChapterBuilder(
        ch_num=ch_num,
        ch_title=ch_full,
        ws_sub=mod_key,
        book_prefix=BOOK_ID,
        book_name=BOOK_NAME,
        source_pdf=os.path.join(ROOT, cfg["base_dir"]),
    )
    mod_fig_dir = os.path.join(WS_DIR, mod_key, "figures")
    page_idx = base.build_mod_page_index(mod_key)
    mod_page_base = page_idx["page_base"]
    mod_total_pages = page_idx["total_pages"]
    cb.page_base = mod_page_base

    sec_idx = 0
    sec_counts = {}
    sec_order = []

    for s in q_docs:
        sec_label = p1b.clean_section_label_1b(mod_key, s, ch_titles, sec_titles, ep_titles, br_titles)
        if not sec_label:
            continue
        pair_key = p1b.match_key_1b(s)
        sol_entry_obj = sol_docs.get(pair_key)
        parse_entry = sol_entry_obj if sol_entry_obj else s
        jpath = os.path.join(DRAFT_DIR, f"{parse_entry['key']}.json")
        if not os.path.exists(jpath):
            print("MISSING:", jpath)
            continue
        draft = json.load(open(jpath, encoding="utf-8"))
        doc_extents = dict(draft.get("media_extents") or {})
        blocks = draft.get("blocks", [])

        has_inline_ans = any(
            b["type"] == "p" and re.match(r"^Answer\s*:\s*$", b["text"].strip(), re.I)
            for b in blocks
        )
        parsed, ext_ans, ext_sol = p1b.parse_questions_1b(blocks, embedded_qb=has_inline_ans)

        if not parsed:
            print("ZERO:", parse_entry["key"])
            continue

        sec_idx += 1
        sec_code = f"{ch_num:02d}.{sec_idx:02d}"
        node_name = f"{sec_code} {sec_label}"
        sec_key = f"s{sec_idx:02d}"

        q_seq = 0
        for q in parsed:
            q_seq += 1
            orig_qn = q["orig_qnum"]

            raw_stem = "\n".join(q["stem_lines"])
            stem_txt, stem_imgs, stem_drw = p1b.clean_text_1b(raw_stem)
            if not stem_txt:
                q_seq -= 1
                continue

            figs = []
            for im in stem_imgs:
                copied = p1b.copy_fig_to_mod_1b(im, mod_fig_dir, extent_px=doc_extents.get(im), doc_label=parse_entry["label"], overwrite=False)
                if copied:
                    figs.append(copied)

            raw_ans = "\n".join(q["ans_lines"]) if q["ans_lines"] else ext_ans.get(orig_qn, "")
            ans_txt, ans_imgs, _ = p1b.clean_text_1b(raw_ans)
            raw_sol = "\n".join(q["sol_lines"]) if q["sol_lines"] else ext_sol.get(orig_qn, "")
            sol_txt, sol_imgs, _ = p1b.clean_text_1b(raw_sol)

            sol_figs = []
            for im in sol_imgs + ans_imgs:
                copied = p1b.copy_fig_to_mod_1b(im, mod_fig_dir, extent_px=doc_extents.get(im), doc_label=parse_entry["label"], overwrite=False)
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
                        ot, oimgs, _ = p1b.clean_text_1b(opts[k])
                        of = p1b.copy_fig_to_mod_1b(oimgs[0], mod_fig_dir, extent_px=doc_extents.get(oimgs[0]), doc_label=parse_entry["label"], overwrite=False) if oimgs else None
                        opt_list.append(ot if (ot or of) else f"Option {k}")
                        opt_figs.append(of)
                    correct = sorted(set(ord(ch) - ord("A") + 1 for ch in ans_letters))
                    if qtype == "single_choice":
                        correct = correct[0]

            if qtype == "short_answer" and not ans_txt:
                ans_txt = sol_txt.splitlines()[-1][:200].strip() if sol_txt else "Refer to source document."

            flags = ["VECTOR_DRAWING_CHECK"] if (stem_drw and not figs) else []

            q_entry_key = s["key"]
            sol_entry_key = sol_entry_obj["key"] if sol_entry_obj else q_entry_key
            q_page = base.locate_page(page_idx, q_entry_key, orig_qn, stem_txt, fallback=1) or 1
            sol_page = base.locate_page(page_idx, sol_entry_key, orig_qn, (sol_txt or ans_txt or stem_txt), fallback=None)

            cb.add(
                section_key=sec_key,
                node_name=node_name,
                qnum=q_seq,
                page=q_page,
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
                answer_page=sol_page,
                analysis=sol_txt if sol_txt else None,
                analysis_figure=sol_figs if sol_figs else None,
            )
            added_it = cb.items[-1]
            added_it["exercise"]["title"] = f"{ch_short} · {sec_label} #{q_seq:02d}"
            for sq in added_it["exercise"].get("item_list", []):
                if sq.get("type_code") == "short_answer":
                    has_a = any(
                        (c.get("text", "").strip() or c.get("_type") in ("latexFormula", "image"))
                        for b in sq.get("answer", [])
                        for c in b.get("children", [])
                    )
                    if not has_a:
                        sq["answer"] = [{
                            "_key": f"{added_it['id']}_af{sq.get('sort',1)}",
                            "_type": "block",
                            "style": "normal",
                            "children": [{"_type": "span", "_key": f"{added_it['id']}_af{sq.get('sort',1)}-0", "text": "See solution.", "marks": []}],
                            "markDefs": [],
                        }]
            meta_ref = added_it["_meta"]
            meta_ref["total_pages"] = mod_total_pages
            meta_ref["analysis_page"] = sol_page
            meta_ref["chapter_name"] = ch_short
            meta_ref["section_name"] = re.sub(r"^\d{2}\.\d{2}\s+", "", meta_ref["node_name"])
            meta_ref["chapter_path"] = f"{BOOK_NAME} > {ch_short} > {meta_ref['section_name']}"
            meta_ref["page_base"] = mod_page_base
            q_e = page_idx["by_key"].get(q_entry_key)
            s_e = page_idx["by_key"].get(sol_entry_key)
            if q_e:
                meta_ref["question_doc"] = {
                    "label": os.path.basename(q_e.get("source_docx") or q_e["label"]),
                    "start_page": int(q_e["start_page"]),
                    "end_page": int(q_e["end_page"]),
                }
            if s_e:
                doc_info = {
                    "label": os.path.basename(s_e.get("source_docx") or s_e["label"]),
                    "start_page": int(s_e["start_page"]),
                    "end_page": int(s_e["end_page"]),
                }
                meta_ref["answer_doc"] = doc_info
                meta_ref["analysis_doc"] = doc_info
                meta_ref["chapter_answer_pages"] = list(range(int(s_e["start_page"]), int(s_e["end_page"]) + 1))
            for sq in added_it["exercise"]["item_list"]:
                sq["relationTags"] = [{
                    "subject": {"id": 9, "name": "必修数学"},
                    "chapter": [{"name": BOOK_NAME}, {"name": ch_short}, {"name": meta_ref["section_name"]}],
                    "subject_tag": [{"node_id": 0, "node_name": f"第{q_seq}题"}],
                }]

        if q_seq > 0:
            sec_counts[sec_label] = q_seq
            sec_order.append(sec_label)

    cb.save(label=f"{BOOK_NAME} · {ch_short}", update_manifest=False)
    print(f"[REBUILT lesson_ws] {len(cb.items)} items across {len(sec_order)} sections")

    # Splice updated lesson_ws into full_book_items.json preserving all other 11 modules verbatim!
    full = json.load(open(FULL_PATH, encoding="utf-8"))
    new_items = []
    inserted = False
    for it in full["items"]:
        if it["_meta"].get("chapter_name") == "Lesson Worksheets":
            if not inserted:
                new_items.extend(cb.items)
                inserted = True
            continue
        new_items.append(it)
    if not inserted:
        new_items.extend(cb.items)

    full["items"] = new_items
    full["build_id"] = datetime.now().strftime("%Y%m%d_%H%M%S")
    for ch in full["chapter_tree"]:
        if ch["name"] == "Lesson Worksheets":
            ch["count"] = len(cb.items)
            ch["children"] = [{"name": sn, "count": sec_counts[sn]} for sn in sec_order]

    with open(FULL_PATH, "w", encoding="utf-8") as f:
        json.dump(full, f, ensure_ascii=False, indent=2)

    subq_total = sum(len(x["exercise"]["item_list"]) for x in new_items)
    mcp = {
        "schema_target": "weixue-question-bank-线上 / question_import_submit",
        "subject": full.get("subject", {"id": 9, "name": "必修数学"}),
        "chapter_version": full.get("chapter_version"),
        "chapter_tree": full.get("chapter_tree"),
        "summary": {"total_items": len(new_items), "total_sub_questions": subq_total},
        "list": [
            {
                "type": it["type"],
                "content": it["content"],
                "exercise": {**it["exercise"], "item_list": [{k: v for k, v in sq.items() if k != "relationTags"} for sq in it["exercise"]["item_list"]]},
            }
            for it in new_items
        ],
    }
    with open(MCP_PATH, "w", encoding="utf-8") as f:
        json.dump(mcp, f, ensure_ascii=False, indent=2)

    # Refresh manifest totals
    mf_p = os.path.join(ROOT, "workspaces", "manifest.json")
    mf = json.load(open(mf_p, encoding="utf-8"))
    for d in mf.get("documents", []):
        if d.get("id") == BOOK_ID:
            d["questionCount"] = len(new_items)
            d["subquestionCount"] = subq_total
            d["buildId"] = full["build_id"]
    for ds in mf.get("datasets", []):
        if ds.get("id") == f"{BOOK_ID}_full":
            ds["count"] = len(new_items)
            ds["label"] = f"{BOOK_NAME} · 全套资源 ({len(new_items)}题)"
            ds["shortLabel"] = f"全套 ({len(new_items)}题)"
        if ds.get("id") == f"{BOOK_ID}_lesson_ws":
            ds["count"] = len(cb.items)
            ds["label"] = f"{BOOK_NAME} · Lesson Worksheets ({len(cb.items)}题)"
    with open(mf_p, "w", encoding="utf-8") as f:
        json.dump(mf, f, ensure_ascii=False, indent=2)

    print(f"[SPLICED] full_book now has {len(new_items)} items, {subq_total} sub-questions (other 11 modules untouched!)")


if __name__ == "__main__":
    main()
