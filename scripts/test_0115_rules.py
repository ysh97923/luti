"""Unit tests verifying strict alignment with weixue-question-0.1.15 rules."""

import json
import os
import sys
import tempfile
import unittest

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import audit_dataset as ad
import sync_to_online as sto
import weixue_0115_rules as r0115
import weixue_builder as wb


class TestWeixue0115Rules(unittest.TestCase):
    def test_latex_display_mode_always_inline(self):
        blocks = wb.text_to_pt("Solve $$x^2 + 1 = 0$$ and $x = 1$.", "t1")
        ltx_nodes = [c for b in blocks for c in b["children"] if c.get("_type") == "latexFormula"]
        self.assertEqual(len(ltx_nodes), 2)
        for node in ltx_nodes:
            self.assertEqual(node["displayMode"], "inline")
            self.assertEqual(node["source"], "ocr")
            self.assertNotIn("title", node)
            self.assertNotIn("styles", node)
        # Span omits empty marks; block omits empty markDefs
        for b in blocks:
            self.assertNotIn("markDefs", b)
            for c in b["children"]:
                if c.get("_type") == "span":
                    self.assertNotIn("marks", c)
        self.assertEqual(r0115.find_bad_latex_display_modes(blocks), [])

        # Catch block displayMode as hard violation
        bad = [{"_type": "block", "children": [{"_type": "latexFormula", "latex": "x=1", "displayMode": "block"}]}]
        self.assertEqual(r0115.find_bad_latex_display_modes(bad), ["block"])
        r0115.compact_portable_text(bad, force_inline_latex=True)
        self.assertEqual(r0115.find_bad_latex_display_modes(bad), [])

    def test_option_label_stripping(self):
        q = {
            "type": "single_choice",
            "exercise": {
                "item_list": [{
                    "type_code": "single_choice",
                    "options": [
                        {"text": [{"_type": "block", "children": [{"_type": "span", "text": "A. 12"}]}], "search_text": "A. 12", "is_right": True},
                        {"text": [{"_type": "block", "children": [{"_type": "span", "text": "(B) 15"}]}], "search_text": "(B) 15", "is_right": False},
                        {"text": [{"_type": "block", "children": [{"_type": "span", "text": "C) 18"}]}], "search_text": "C) 18", "is_right": False},
                        {"text": [{"_type": "block", "children": [{"_type": "span", "text": "D、20"}]}], "search_text": "D、20", "is_right": False},
                    ],
                }],
            },
        }
        self.assertEqual(len(r0115.find_option_label_prefixes(q)), 4)
        res = r0115.normalize_option_labels([q])
        self.assertEqual(res["stripped"], 4)
        self.assertEqual(r0115.find_option_label_prefixes(q), [])
        texts = [o["search_text"] for o in q["exercise"]["item_list"][0]["options"]]
        self.assertEqual(texts, ["12", "15", "18", "20"])

        # Never strip legitimate English starting with 'A'
        q_safe = {
            "type": "single_choice",
            "exercise": {
                "item_list": [{
                    "type_code": "single_choice",
                    "options": [
                        {"text": [{"_type": "block", "children": [{"_type": "span", "text": "An apple"}]}], "search_text": "An apple", "is_right": True},
                        {"text": [{"_type": "block", "children": [{"_type": "span", "text": "A.Apple citation"}]}], "search_text": "A.Apple citation", "is_right": False},
                    ],
                }],
            },
        }
        self.assertEqual(r0115.find_option_label_prefixes(q_safe), [])

    def test_group_stimulus_dedupe_and_lead_lift(self):
        shared_body = {"_type": "block", "style": "normal", "children": [{"_type": "span", "text": "The diagram shows a pulley system."}]}
        lead_blk = {"_type": "block", "style": "normal", "children": [{"_type": "span", "text": "Questions 10-11 refer to the following diagram."}]}
        q = {
            "type": "group_reading",
            "attribute": {"source_question_range": {"section_number": 1, "section_name": "Part", "question_start": 10, "question_end": 11}},
            "content": [lead_blk, shared_body],
            "exercise": {
                "groups": [{
                    "group_type_code": "single_choice_group",
                    "source_start_no": 10,
                    "source_end_no": 11,
                    "material_content_json": [shared_body],
                    "item_list": [],
                }],
            },
        }
        self.assertIsNotNone(r0115.content_lead(q))
        self.assertEqual(r0115.duplicate_material_groups(q), [0])
        st = r0115.normalize_group_stimulus([q])
        self.assertEqual(st["deduped"], 1)
        self.assertEqual(st["movedToTop"], 1)
        self.assertEqual(q["exercise"]["groups"][0]["material_content_json"], [])
        self.assertEqual(len(q["content"]), 1)
        self.assertEqual(q["instruction_text"], "Questions 10-11 refer to the following diagram.")
        self.assertTrue(any(c.get("_type") == "questionSequence" for c in q["instruction_json"][0]["children"]))

    def test_fill_blank_three_hosts(self):
        # 1) Standalone fill_blank with mismatched blank key & stem in item.text
        q_sa = {
            "type": "fill_blank",
            "content": [],
            "exercise": {
                "item_list": [{
                    "type_code": "fill_blank",
                    "text": [{"_type": "block", "children": [{"_type": "span", "text": "2+2="}, {"_type": "normalBlank", "id": "nb-001"}]}],
                    "blanks": [{"key": "blank-1", "answer": "4", "accepted_answers": ["4", "four", "4"]}],
                }],
            },
        }
        # 2) Structured embedded fill_blank
        q_st = {
            "type": "structured",
            "content": [],
            "exercise": {
                "item_list": [{
                    "sort": 1,
                    "type_code": "fill_blank",
                    "text": [{"_type": "block", "children": [{"_type": "normalBlank", "id": "nb-002", "answer": "9.8"}]}],
                    "blanks": [],
                    "instruction_rich": [{"_type": "block", "children": [{"_type": "span", "text": "Round to 1 d.p."}]}],
                }],
            },
        }
        stats = r0115.normalize_fill_blank_questions([q_sa, q_st])
        self.assertEqual(stats["movedStem"], 1)
        self.assertEqual(stats["rebound"], 1)
        self.assertEqual(stats["lifted"], 1)
        self.assertEqual(q_sa["exercise"]["item_list"][0]["blanks"][0]["key"], "nb-001")
        self.assertEqual(q_sa["exercise"]["item_list"][0]["blanks"][0]["accepted_answers"], ["4", "four"])
        self.assertEqual(q_st["exercise"]["item_list"][0]["blanks"][0]["answer"], "9.8")
        self.assertEqual(q_st["exercise"]["item_list"][0]["instruction"], "Round to 1 d.p.")
        self.assertNotIn("correlation", q_st["exercise"]["item_list"][0])

    def test_structured_0115_one_level_only(self):
        with tempfile.TemporaryDirectory() as td:
            cb = wb.ChapterBuilder(1, "Ch1", "ch1", book_prefix="T1")
            cb.ws_dir = td
            # Valid 1-level container + material
            cb.add_structured(
                section_key="ex1",
                node_name="1.1",
                qnum=1,
                page=1,
                level="L1",
                stem="An athlete runs along a track.",
                items=[
                    {"type_code": "short_answer", "label": "(a)", "text": "Draw the force diagram. (4 marks)", "answer": "Arrows", "full_score": 4},
                    {"type_code": "material", "item_key": "mat-1", "text": "Table of experimental data."},
                    {
                        "type_code": "question_stem",
                        "item_key": "stem-1",
                        "label": "(b)",
                        "text": "The mass of the athlete affects acceleration.",
                        "material_keys": ["mat-1"],
                        "children": [
                            {"type_code": "short_answer", "label": "(i)", "text": "Explain why. (2 marks)", "answer": "F=ma", "full_score": 2},
                            {"type_code": "short_answer", "label": "(ii)", "text": "Calculate $a$. (3 marks)", "answer": "$2\\text{ m s}^{-2}$", "full_score": 3},
                        ],
                    },
                ],
                source_path=["Chapter 1", "1.1 Forces", "Exercise 1A", "Level 2"],
            )
            q = cb.items[0]
            self.assertEqual(ad.validate_structured_exercise(q), [])
            self.assertEqual(q["source"]["path"], ["Chapter 1", "1.1 Forces", "Exercise 1A", "Level 2"])
            # Score annotations stripped from text while preserved in full_score
            self.assertNotIn("4 marks", r0115.pt_to_plain(q["exercise"]["item_list"][0]["text"]))
            self.assertEqual(q["exercise"]["item_list"][0]["full_score"], 4)

            # Nested 2-level question_stem MUST be rejected under 0.1.15
            with self.assertRaises(ValueError):
                cb.add_structured(
                    section_key="ex1",
                    node_name="1.1",
                    qnum=2,
                    page=1,
                    level="L1",
                    items=[
                        {
                            "type_code": "question_stem",
                            "label": "(a)",
                            "text": "Outer",
                            "children": [
                                {"type_code": "question_stem", "label": "(i)", "text": "Inner", "children": [
                                    {"type_code": "short_answer", "label": "(1)", "text": "Leaf", "answer": "x"}
                                ]}
                            ],
                        }
                    ],
                )

    def test_short_answer_form_a_and_b_and_table(self):
        with tempfile.TemporaryDirectory() as td:
            cb = wb.ChapterBuilder(1, "Ch1", "ch1", book_prefix="T1")
            cb.ws_dir = td
            # Form A (shared instruction): content non-empty, sub-part strips (a)/(b)
            cb.add("s1", "1.1", 1, 1, "L1", "short_answer", "Evaluate:\n(a) $1+1$\n(b) $2+2$", "(a) 2\n(b) 4")
            qa = cb.items[-1]
            self.assertEqual(r0115.pt_to_plain(qa["content"]).strip(), "Evaluate:")
            self.assertEqual(r0115.pt_to_plain(qa["exercise"]["item_list"][0]["text"]).strip(), "1+1")

            # Form B (no shared instruction): all sub-parts with labels live in content, item text == []
            cb.add("s1", "1.1", 2, 1, "L1", "short_answer", "(a) $1+1$\n(b) $2+2$", "(a) 2\n(b) 4")
            qb = cb.items[-1]
            self.assertIn("(a)", r0115.pt_to_plain(qb["content"]))
            self.assertEqual(qb["exercise"]["item_list"][0]["text"], [])
            self.assertEqual(qb["exercise"]["item_list"][1]["text"], [])

            # Single short_answer: content holds stem, item_list[0].text == []
            cb.add("s1", "1.1", 3, 1, "L1", "short_answer", "Find $x$ if $2x=6$. (2 marks)", "$x=3$")
            qc = cb.items[-1]
            self.assertIn("Find", r0115.pt_to_plain(qc["content"]))
            self.assertNotIn("2 marks", r0115.pt_to_plain(qc["content"]))
            self.assertEqual(qc["exercise"]["item_list"][0]["text"], [])

            # Native PT table
            tbl = wb.make_pt_table(["Category", "2", "3"], [["Prime", "", ""], ["Even", "", ""]], "t_mat")
            self.assertEqual(r0115.count_table_data_rows([tbl]), 2)

    def test_diagnostic_detectors_and_checks_fingerprint(self):
        # STEM_LIST_FLATTENED
        q_flat = {
            "id": "q1",
            "type": "single_choice",
            "content": [{"_type": "block", "children": [{"_type": "span", "text": "Which are true? (1) x>0 (2) y>0 (3) z>0"}]}],
            "exercise": {"item_list": []},
        }
        self.assertTrue(len(r0115.find_flattened_stem_lists(q_flat)) >= 1)

        # LANGUAGE_MISMATCH
        q_lang = {
            "id": "q2",
            "type": "short_answer",
            "content": [{"_type": "block", "children": [{"_type": "span", "text": "Find the area of triangle ABC given AB = 5 cm."}]}],
            "exercise": {
                "item_list": [{
                    "type_code": "short_answer",
                    "text": [],
                    "answer": [{"_type": "block", "children": [{"_type": "span", "text": "10 cm²（十平方厘米）"}]}],
                    "analysis": [{"_type": "block", "children": [{"_type": "span", "text": "根据三角形面积公式计算得到答案。"}]}],
                }],
            },
        }
        self.assertEqual(len(r0115.find_language_mismatches(q_lang)), 2)

        # QUESTION_NO_IN_STEM
        q_no = {
            "id": "q3",
            "type": "short_answer",
            "content": [{"_type": "block", "children": [{"_type": "span", "text": "5. Find the value of x."}]}],
            "exercise": {"item_list": []},
            "_meta": {"qnum": 5},
        }
        self.assertEqual(len(r0115.find_question_no_in_stem(q_no)), 1)

        # Unlimited-depth chapter tree import & index (7 levels deep!)
        deep_tree = [{
            "name": "L1", "id": 1, "children": [{
                "name": "L2", "id": 2, "children": [{
                    "name": "L3", "id": 3, "children": [{
                        "name": "L4", "id": 4, "children": [{
                            "name": "L5", "id": 5, "children": [{
                                "name": "L6", "id": 6, "children": [{
                                    "name": "L7", "id": 7, "children": []
                                }]
                            }]
                        }]
                    }]
                }]
            }]
        }]
        payload = sto._build_tree_payload(deep_tree)
        self.assertEqual(
            payload[0]["children"][0]["children"][0]["children"][0]["children"][0]["children"][0]["children"][0]["mark"],
            "01.01.01.01.01.01.01",
        )
        cmap = sto._index_chapter_tree(deep_tree)
        self.assertEqual(cmap["L1::L2::L3::L4::L5::L6::L7"], 7)

        # Derived answers + checks.json freshness gate (CHECKS_REQUIRED)
        with tempfile.TemporaryDirectory() as td:
            items = [{
                "id": "q_d1",
                "type": "short_answer",
                "content": [{"_type": "block", "children": [{"_type": "span", "text": "Compute."}]}],
                "exercise": {"item_list": [{"type_code": "short_answer", "text": [], "answer": [], "analysis": []}]},
                "_meta": {"qnum": 1, "section_key": "s1"},
            }]
            with open(os.path.join(td, "full_book_items.json"), "w", encoding="utf-8") as f:
                json.dump({"items": items}, f)
            with open(os.path.join(td, "derived-answers.json"), "w", encoding="utf-8") as f:
                json.dump({"version": 1, "entries": [{"slot": "q_d1", "item": 1, "basis": "Derived from symmetry"}]}, f)

            dv = r0115.validate_derived_answers(td, items)
            self.assertEqual(len(dv["not_applied"]), 1)

            # Write clean checks, verify fresh, then mutate file -> CHECKS_REQUIRED
            r0115.write_checks_and_problems(td, [], {"ok": True})
            self.assertTrue(r0115.verify_fresh_checks(td)["ok"])
            with open(os.path.join(td, "full_book_items.json"), "w", encoding="utf-8") as f:
                json.dump({"items": items, "mutated": True}, f)
            chk = r0115.verify_fresh_checks(td)
            self.assertFalse(chk["ok"])
            self.assertEqual(chk["code"], "CHECKS_REQUIRED")


if __name__ == "__main__":
    unittest.main(verbosity=2)
