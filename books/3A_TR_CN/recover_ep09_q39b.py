"""Recover the (b) feasible-region answer figure for exam_pack 09_39.

The Answers doc (merged_source.pdf p506, 9E Q3) leaves (b) blank; the
Solution doc (p521, ``所求的區域：``) contains the shaded-region graph
(main image rect x 102.7-301.3, y 158.4-357.1). Crop it and inject as the
(b) sub-question's answer figure. Run after parse_3a_tr_cn.py stem/answer
recovery, before refresh_module_items.py.
"""
import importlib.util
import json
import os

import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOK = "3A_TR_CN"
ITEM_ID = "exam_pack_exam_pack_09_39"
PAGE = 521
CLIP = fitz.Rect(100, 156, 304, 359)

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

doc = fitz.open(os.path.join(ws_dir, "exam_pack", "merged_source.pdf"))
pg = doc[PAGE - 1]
out_path = os.path.join(ws_dir, "exam_pack", "figures", f"ansvec_{ITEM_ID}_b.png")
res = R._render_answer_crop(pg, CLIP, out_path)
doc.close()
if res is None:
    raise SystemExit("BLANK_CROP")

sq = next(s for s in it["exercise"]["item_list"] if s.get("sort") == 2)
src_url = f"/workspaces/{BOOK}/exam_pack/figures/{res['file']}"
R.inject_answer_block(sq, src_url, res["width"], f"{ITEM_ID}_b")
m["flags"] = [fl for fl in m.get("flags", []) if fl != "ANS_PART_MISSING"]
R._save_items(full, items, full_path, mcp_path)
print("[EP09_39B]", src_url, res["size"])
