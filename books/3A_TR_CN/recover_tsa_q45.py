"""Recover the answer cell (x/y value table + graph) for TSA 2023 MS Q45.

The 2023 marking scheme (`tsa_mock/merged_source.pdf` page 23) has no repeated
stem, so the generic solution-band finder cannot anchor `45.`. The answer cell
sits in the 答案 column of that single table row (x 137-341, y 130-396 pt).
Run after parse_3a_tr_cn.py, before refresh_module_items.py.
"""
import importlib.util
import json
import os

import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOK = "3A_TR_CN"
ITEM_ID = "tsa_mock_tsa_mock_01_45"
PAGE = 23
CLIP = fitz.Rect(137, 136, 342, 396)

spec = importlib.util.spec_from_file_location("rvf", os.path.join(ROOT, "scripts", "recover_vector_figures.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

ws_dir = os.path.join(ROOT, "workspaces", BOOK)
full_path = os.path.join(ws_dir, "full_book_items.json")
mcp_path = os.path.join(ws_dir, "full_book_mcp_import.json")
full = json.load(open(full_path, encoding="utf-8"))
items = full["items"]
it = next(x for x in items if x["id"] == ITEM_ID)
m = it["_meta"]

doc = fitz.open(os.path.join(ws_dir, "tsa_mock", "merged_source.pdf"))
pg = doc[PAGE - 1]
out_path = os.path.join(ws_dir, "tsa_mock", "figures", f"ansvec_{ITEM_ID}_x.png")
res = R._render_answer_crop(pg, CLIP, out_path)
doc.close()
if res is None:
    raise SystemExit("BLANK_CROP")

src_url = f"/workspaces/{BOOK}/tsa_mock/figures/{res['file']}"
R.inject_answer_block(it["exercise"]["item_list"][0], src_url, res["width"], f"{ITEM_ID}_x")
m["flags"] = [fl for fl in m.get("flags", []) if fl not in (R.ANS_VEC_FLAG, "MISSING_ANSWER")]
R._save_items(full, items, full_path, mcp_path)
print("[TSA45]", src_url, res["size"])
