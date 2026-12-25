# -*- coding: utf-8 -*-
"""
Remove false-positive vec_* crops from 1B_TR_CN after full-gallery visual QA.

Categories (visually verified per sheet, see tools/visual_qa_log.md):
  - Table / stem-and-leaf screenshot duplicates (stem text already carries
    the table as markdown) -> pure revert (clear VECTOR flag).
  - Header bars (小測試 / 延伸訓練 / HKDSE strips), QR panels, pure-prose
    crops -> pure revert.
  - Clipped fragments / wrong-band crops of REAL figures -> revert now,
    re-crop in fix_vec_figs.py (keep VECTOR flag).
  - example_ws: every vec crop is a table duplicate -> revert all.
  - wb: every vec crop except wb_wb_02_34 (real coordinate grid) -> revert.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WS = os.path.join(ROOT, "workspaces", "1B_TR_CN")
FULL_PATH = os.path.join(WS, "full_book_items.json")
MCP_PATH = os.path.join(WS, "full_book_mcp_import.json")

# Pure reverts: legitimately text-only after removal (clear VECTOR flag)
PURE_REVERT = set()
# Manual re-crop targets: real figure missing/clipped (keep VECTOR flag)
MANUAL = set()


def add(s, lst):
    for x in lst:
        s.add(x)


add(PURE_REVERT, [
    # exam (tables/text)
    "exam_exam_01_21", "exam_exam_02_09", "exam_exam_02_12", "exam_exam_02_20",
    "final_exam_final_exam_01_11", "final_exam_final_exam_01_13", "final_exam_final_exam_02_29",
    "prep_ws_prep_ws_04_05", "prep_ws_prep_ws_09_08", "prep_ws_prep_ws_21_02", "prep_ws_prep_ws_22_04",
    "mcq_practice_mcq_practice_06_01", "mcq_practice_mcq_practice_06_02", "mcq_practice_mcq_practice_06_03",
    "mcq_practice_mcq_practice_06_07", "mcq_practice_mcq_practice_06_08", "mcq_practice_mcq_practice_06_09",
    "mcq_practice_mcq_practice_06_10", "mcq_practice_mcq_practice_06_11", "mcq_practice_mcq_practice_06_12",
    "mcq_practice_mcq_practice_06_13", "mcq_practice_mcq_practice_06_18",
    "dse_mock_dse_mock_01_09", "dse_mock_dse_mock_02_43",
    "dse_pack_dse_pack_02_04",
    "chapter_test_chapter_test_02_11", "chapter_test_chapter_test_11_07", "chapter_test_chapter_test_12_02",
    "chapter_test_chapter_test_11_09", "chapter_test_chapter_test_12_09",
    "section_quiz_section_quiz_08_02", "section_quiz_section_quiz_20_03",
    "section_quiz_section_quiz_21_01", "section_quiz_section_quiz_21_02", "section_quiz_section_quiz_21_03",
    "section_quiz_section_quiz_22_01",
    "tsa_pack_tsa_pack_02_13", "tsa_pack_tsa_pack_02_42", "tsa_pack_tsa_pack_02_57",
    "tsa_pack_tsa_pack_05_18", "tsa_pack_tsa_pack_05_27", "tsa_pack_tsa_pack_05_37",
    "tsa_pack_tsa_pack_06_01", "tsa_pack_tsa_pack_06_02", "tsa_pack_tsa_pack_06_03", "tsa_pack_tsa_pack_06_04",
    "tsa_pack_tsa_pack_07_24", "tsa_pack_tsa_pack_07_25", "tsa_pack_tsa_pack_07_27",
    "bridging_s2_bridging_s2_03_54", "bridging_s2_bridging_s2_04_04", "bridging_s2_bridging_s2_04_13",
    "bridging_s2_bridging_s2_06_04", "bridging_s2_bridging_s2_06_05", "bridging_s2_bridging_s2_09_08",
    "bridging_s2_bridging_s2_09_10", "bridging_s2_bridging_s2_10_08", "bridging_s2_bridging_s2_10_11",
    "bridging_s2_bridging_s2_10_12", "bridging_s2_bridging_s2_10_13", "bridging_s2_bridging_s2_10_14",
])
for i in range(1, 19):
    PURE_REVERT.add(f"wb_wb_06_{i:02d}")
PURE_REVERT.discard("wb_wb_02_34")
for suf in [
    "lesson_ws_07_01", "lesson_ws_07_02", "lesson_ws_07_04", "lesson_ws_07_05", "lesson_ws_07_06", "lesson_ws_07_07", "lesson_ws_07_08",
    "lesson_ws_08_12", "lesson_ws_08_13",
    "lesson_ws_21_02", "lesson_ws_21_03", "lesson_ws_21_04", "lesson_ws_21_05", "lesson_ws_21_06",
    "lesson_ws_21_09", "lesson_ws_21_10", "lesson_ws_21_11", "lesson_ws_21_12", "lesson_ws_21_13", "lesson_ws_21_14",
    "lesson_ws_22_04", "lesson_ws_22_05", "lesson_ws_24_01", "lesson_ws_30_12", "lesson_ws_30_14",
    "lesson_ws_31_12", "lesson_ws_32_12",
    "lesson_ws_44_01", "lesson_ws_44_02", "lesson_ws_44_03", "lesson_ws_44_04", "lesson_ws_44_05",
    "lesson_ws_44_06", "lesson_ws_44_07", "lesson_ws_44_08", "lesson_ws_44_09", "lesson_ws_44_10", "lesson_ws_44_12",
    "lesson_ws_45_04", "lesson_ws_45_05",
]:
    PURE_REVERT.add(f"lesson_ws_{suf}")
for suf in [
    "further_practice_09_23", "further_practice_20_03", "further_practice_20_04", "further_practice_20_05",
    "further_practice_20_08", "further_practice_20_09", "further_practice_20_13", "further_practice_20_15",
    "further_practice_21_01", "further_practice_21_02", "further_practice_21_03", "further_practice_21_04",
    "further_practice_21_05", "further_practice_21_06", "further_practice_21_08", "further_practice_21_09",
    "further_practice_21_10", "further_practice_21_11", "further_practice_21_12", "further_practice_21_13",
    "further_practice_21_15", "further_practice_21_16",
    "further_practice_22_03", "further_practice_22_04", "further_practice_22_05", "further_practice_22_06", "further_practice_22_07",
    "further_practice_31_08", "further_practice_32_16", "further_practice_32_18", "further_practice_38_24",
    "further_practice_43_05", "further_practice_43_11", "further_practice_43_12", "further_practice_43_13",
    "further_practice_43_14", "further_practice_43_15", "further_practice_43_17",
    "further_practice_44_01", "further_practice_44_04", "further_practice_44_05", "further_practice_44_06",
    "further_practice_44_07", "further_practice_44_08", "further_practice_44_09", "further_practice_44_10",
    "further_practice_44_11", "further_practice_44_12", "further_practice_44_13", "further_practice_44_14",
    "further_practice_45_01", "further_practice_45_02", "further_practice_45_03", "further_practice_45_04",
    "further_practice_45_05", "further_practice_45_11",
]:
    PURE_REVERT.add(suf)
for suf in [
    "qb_qb_04_18", "qb_qb_05_46", "qb_qb_13_26", "qb_qb_13_77", "qb_qb_13_78", "qb_qb_14_104",
]:
    PURE_REVERT.add(suf)
for sec, nums in [
    (32, [13, 14, 15, 16, 19, 20, 22, 23, 24, 33, 34, 35, 36, 49, 50, 55, 56, 57, 58, 59, 60, 61, 62]),
    (33, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 19, 20, 21, 22, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48]),
    (34, [10, 11, 13, 14, 15, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 36, 46, 51, 52, 59, 60, 61, 62]),
    (36, [8, 9, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 23, 24, 29, 30, 31, 32, 33, 34, 45, 47, 48, 49, 50, 51, 52, 53, 54, 55, 60, 61, 62]),
]:
    for n in nums:
        PURE_REVERT.add(f"qb_qb_{sec:02d}_{n:02d}")

add(MANUAL, [
    "prep_ws_prep_ws_18_05",
    "section_quiz_section_quiz_19_02",
    "tsa_ws_tsa_ws_05_04", "tsa_ws_tsa_ws_06_08",
    "dse_mock_dse_mock_02_23", "dse_mock_dse_mock_02_36",
    "final_exam_final_exam_02_14",
    "exam_exam_02_07",
    "mcq_practice_mcq_practice_05_29", "mcq_practice_mcq_practice_05_31",
    "bridging_s2_bridging_s2_09_04",
    "lesson_ws_lesson_ws_29_01", "lesson_ws_lesson_ws_29_04",
    "further_practice_further_practice_05_15",
    "qb_qb_06_14", "qb_qb_06_50", "qb_qb_08_39", "qb_qb_08_40", "qb_qb_10_04",
    "qb_qb_26_25", "qb_qb_26_26", "qb_qb_28_43", "qb_qb_28_44",
])
for suf in ["02_07", "02_08", "02_09", "02_10", "02_11", "02_12", "02_15", "02_16", "02_33", "02_35", "02_38", "02_39",
            "05_15", "05_16", "05_20", "05_23", "05_24", "05_25", "05_26", "05_31", "05_32", "05_33", "05_40", "05_43", "05_44"]:
    MANUAL.add(f"tsa_pack_tsa_pack_{suf}")

ALL_REVERT = PURE_REVERT | MANUAL


def remove_vec_images(root, item_id):
    """Remove image children whose src contains vec_<item_id>. Returns count."""
    needle = f"vec_{item_id}"
    removed = 0

    def clean_blocks(blocks):
        nonlocal removed
        if not isinstance(blocks, list):
            return blocks
        out = []
        for b in blocks:
            if isinstance(b, dict) and isinstance(b.get("children"), list):
                keep = []
                for c in b["children"]:
                    if isinstance(c, dict) and c.get("_type") == "image" and needle in (c.get("src") or ""):
                        removed += 1
                    else:
                        keep.append(c)
                if keep:
                    out.append({**b, "children": keep})
            else:
                out.append(b)
        return out

    def walk(o):
        if isinstance(o, dict):
            for k, v in list(o.items()):
                if k in ("content", "text") and isinstance(v, list):
                    o[k] = clean_blocks(v)
                else:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(root)
    return removed


def main():
    full = json.load(open(FULL_PATH, encoding="utf-8"))
    items = full["items"]
    mcp = json.load(open(MCP_PATH, encoding="utf-8"))
    # recover_vector_figures rewrites MCP as wrapper {list:[{type,content,exercise}]}
    mcp_entries = mcp["list"] if isinstance(mcp, dict) else mcp
    assert len(mcp_entries) == len(items), "mcp/full index misalignment"

    n_pure = n_manual = 0
    not_found = []
    for idx, it in enumerate(items):
        iid = it.get("id", "")
        is_pure = iid in PURE_REVERT
        is_manual = iid in MANUAL
        is_example = iid.startswith("example_ws_")
        if not (is_pure or is_manual or is_example):
            continue
        r_full = remove_vec_images(it, iid)
        r_mcp = remove_vec_images(mcp_entries[idx], iid)
        if r_full == 0 and r_mcp == 0:
            not_found.append(iid)
            continue
        if is_pure or is_example:
            n_pure += 1
            flags = it.get("_meta", {}).get("flags") or []
            it["_meta"]["flags"] = [f for f in flags if f != "VECTOR_DRAWING_CHECK"]
        else:
            n_manual += 1
            # ensure VECTOR flag present so fix pass targets it
            flags = it.get("_meta", {}).setdefault("flags", [])
            if "VECTOR_DRAWING_CHECK" not in flags:
                flags.append("VECTOR_DRAWING_CHECK")
        print(f"[REVERT] {iid} full={r_full} mcp={r_mcp} {'PURE' if (is_pure or is_example) else 'MANUAL'}")

    print(f"[SUMMARY] pure_reverted={n_pure} manual_reverted={n_manual} not_found={len(not_found)}")
    for x in not_found:
        print("  NOT_FOUND", x)
    with open(FULL_PATH, "w", encoding="utf-8") as f:
        json.dump(full, f, ensure_ascii=False, indent=2)
    with open(MCP_PATH, "w", encoding="utf-8") as f:
        json.dump(mcp, f, ensure_ascii=False, indent=2)
    with open(os.path.join(WS, "tools", "manual_recrop_ids.txt"), "w", encoding="utf-8") as f:
        for x in sorted(MANUAL):
            f.write(x + "\n")
    print("[DONE] revert applied")


if __name__ == "__main__":
    main()
