"""Mark the two TSA items whose marking schemes genuinely omit the answer.

- tsa_mock_01_48 (2023 Q48): the MS answer cell is blank in the source PDF.
- tsa_mock_02_37 (2024 Q37a, sort 1): the MS cell prints only ``(a)``; the
  frequency table is completed in the answer booklet, not in the MS.

Write the publisher's own omission convention ``（答案略去。）`` (as used in
prep_ws) and flag NO_SOURCE_ANSWER so the gap stays explicit in audits.
Run after parse_3a_tr_cn.py, before refresh_module_items.py.
"""
import importlib.util
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOK = "3A_TR_CN"
TARGETS = [("tsa_mock_tsa_mock_01_48", 1), ("tsa_mock_tsa_mock_02_37", 1)]

spec = importlib.util.spec_from_file_location("rvf", os.path.join(ROOT, "scripts", "recover_vector_figures.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
spec2 = importlib.util.spec_from_file_location("wb", os.path.join(ROOT, "scripts", "weixue_builder.py"))
WB = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(WB)

ws_dir = os.path.join(ROOT, "workspaces", BOOK)
full_path = os.path.join(ws_dir, "full_book_items.json")
mcp_path = os.path.join(ws_dir, "full_book_mcp_import.json")
full = json.load(open(full_path, encoding="utf-8"))
items = full["items"]
for iid, sort_no in TARGETS:
    it = next(x for x in items if x["id"] == iid)
    sq = next(s for s in it["exercise"]["item_list"] if s.get("sort") == sort_no)
    if R._pt_text(sq.get("answer", [])).strip():
        print("[SKIP non-empty]", iid)
        continue
    sq["answer"] = WB.text_to_pt("（答案略去。）", f"{iid}_nosrc")
    m = it["_meta"]
    flags = list(m.get("flags") or [])
    for fl in ("MISSING_ANSWER", "ANS_PART_MISSING"):
        if fl in flags:
            flags.remove(fl)
    if "NO_SOURCE_ANSWER" not in flags:
        flags.append("NO_SOURCE_ANSWER")
    m["flags"] = flags
    print("[MARKED]", iid, "sort", sort_no)
R._save_items(full, items, full_path, mcp_path)
print("saved")
