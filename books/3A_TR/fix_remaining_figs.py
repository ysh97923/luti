# -*- coding: utf-8 -*-
"""Manual figure repairs verified visually against 0-1000 grid pages (2026-12-24):

1. Further Practice 1.1 graphical answers are Word vector number-line drawings
   inside Answer:/Solution: blocks ([[DRAWING ...]] tokens with no bitmap), so the
   parser left those sub-answers empty (audit2 empty_sq). Crops below were read
   from grid pages workspaces/3A_TR/tools/grid_fp/grid_p{012,440,441,442,443}.png:
     FP Basic    1.1 Q14(a)  p012 Answer (a)   bbox [104, 82, 328, 165]
     FP Boosting 1.1 Q6(a)   p440 Answer (a)   bbox [104, 448, 330, 500]
     FP Boosting 1.1 Q8(a)   p441 Answer (a)   bbox [104, 560, 335, 632]
     FP Boosting 1.1 Q9(a)   p442 Answer (a)   bbox [104, 86, 332, 170]
     FP Boosting 1.1 Q13(a)  p443 Answer (a)   bbox [104, 208, 328, 280]
     FP Boosting 1.1 Q13(b)  p443 Answer (b)   bbox [104, 285, 328, 358]
   FP Boosting Q6(b)'s bitmap (image2) was attached to sort 1 by the parser;
   it is moved to sort 2 here.
2. LessonWS Basic 3.3 Q12's only figure is a blank OLE preview
   (E__olepreview_rId68_5d888a404f.png); the source page (lesson_ws merged p196,
   Instant Practice Q12) has NO figure -- text only. The blank node is removed.

Applies identical edits to full_book_items.json and full_book_mcp_import.json.
Run refresh_module_items.py afterwards, then re-run audit_dataset.py.
"""
import hashlib
import json
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WS = os.path.join(ROOT, "workspaces", "3A_TR")
FP_PAGES = os.path.join(WS, "further_practice", "pages_3x")
FP_FIGS = os.path.join(WS, "further_practice", "figures")

# (page_png, bbox_norm_0_1000, out_fn, item_id, sort)
# Bboxes tightened after first-crop visual QA (exclude "(a)"/"Answer:" labels
# and neighbouring sub-question lines; keep arrow tips and fraction labels).
CROPS = [
    ("p012.png", [158, 94, 330, 154], "ans_fp_basic_1_1_q14a.png",
     "further_practice_further_practice_01_14", 1),
    ("p440.png", [145, 452, 338, 496], "ans_fp_boost_1_1_q06a.png",
     "further_practice_further_practice_23_06", 1),
    ("p441.png", [155, 562, 348, 632], "ans_fp_boost_1_1_q08a.png",
     "further_practice_further_practice_23_08", 1),
    ("p442.png", [150, 92, 385, 168], "ans_fp_boost_1_1_q09a.png",
     "further_practice_further_practice_23_09", 1),
    ("p443.png", [150, 212, 330, 290], "ans_fp_boost_1_1_q13a.png",
     "further_practice_further_practice_23_13", 1),
    ("p443.png", [150, 288, 330, 358], "ans_fp_boost_1_1_q13b.png",
     "further_practice_further_practice_23_13", 2),
]
MOVE_IMG_ITEM = "further_practice_further_practice_23_06"  # sort1 -> sort2 existing bitmap
OLE_ITEM = "lesson_ws_lesson_ws_11_12"
OLE_MARK = "olepreview_rId68"


def crop_page(page_png, bbox, out_fn):
    src = os.path.join(FP_PAGES, page_png)
    im = Image.open(src).convert("RGB")
    W, H = im.size
    x1, y1, x2, y2 = bbox
    box = (int(x1 / 1000 * W), int(y1 / 1000 * H), int(x2 / 1000 * W), int(y2 / 1000 * H))
    crop = im.crop(box)
    os.makedirs(FP_FIGS, exist_ok=True)
    dst = os.path.join(FP_FIGS, out_fn)
    crop.save(dst)
    # logical CSS width for 3x renders: w/2.6 clamped 84..440
    w_css = max(84, min(440, int(round(crop.size[0] / 2.6))))
    print(f"crop {page_png} {bbox} -> {out_fn} {crop.size} logical_w={w_css}px")
    return w_css


def image_block(fn, w_css):
    key = hashlib.md5(fn.encode("utf-8")).hexdigest()[:10]
    url = f"/workspaces/3A_TR/further_practice/figures/{fn}"
    node = {
        "_type": "image", "_key": key, "src": url, "asset": None, "status": "success",
        "caption": fn,
        "styles": {"display": "block", "alignment": "center", "verticalAlign": "baseline",
                   "width": f"{w_css}px", "height": "auto"},
        "display": "block", "alignment": "center", "width": f"{w_css}px", "height": "auto",
    }
    return {"_key": f"{key}-blk", "_type": "block", "style": "normal", "children": [node], "markDefs": []}


def find_in_full(items, iid):
    for it in items:
        if it.get("id") == iid:
            return it
    raise KeyError(iid)


def find_in_mcp(lst, title):
    for it in lst:
        if (it.get("exercise") or {}).get("title") == title:
            return it
    raise KeyError(title)


def get_sub(exercise, sort):
    for il in exercise.get("item_list", []):
        if il.get("sort") == sort:
            return il
    raise KeyError(f"sort {sort}")


def strip_images_recursive(obj, mark):
    """Remove image nodes whose src contains mark from any block's children.
    Generic recursive walk (blocks nest inside item_list dicts). Returns count."""
    removed = 0
    if isinstance(obj, dict):
        if obj.get("_type") == "block" and isinstance(obj.get("children"), list):
            before = len(obj["children"])
            obj["children"] = [c for c in obj["children"]
                               if not (isinstance(c, dict) and c.get("_type") == "image" and mark in (c.get("src") or ""))]
            removed += before - len(obj["children"])
            return removed
        for v in obj.values():
            removed += strip_images_recursive(v, mark)
    elif isinstance(obj, list):
        for v in obj:
            removed += strip_images_recursive(v, mark)
    return removed


def move_image_between_subs(exercise, from_sort, to_sort, mark_substr):
    src_il = get_sub(exercise, from_sort)
    dst_il = get_sub(exercise, to_sort)
    moved = []
    for blk in list(src_il.get("answer", [])):
        keep = []
        for c in blk.get("children", []) if isinstance(blk, dict) else []:
            if isinstance(c, dict) and c.get("_type") == "image" and mark_substr in (c.get("src") or ""):
                moved.append(c)
            else:
                keep.append(c)
        if isinstance(blk, dict):
            blk["children"] = keep
    for node in moved:
        dst_il.setdefault("answer", []).append(
            {"_key": node.get("_key", "moved") + "-blk", "_type": "block", "style": "normal",
             "children": [node], "markDefs": []})
    return len(moved)


def main():
    widths = {}
    for page_png, bbox, out_fn, iid, sort in CROPS:
        widths[out_fn] = crop_page(page_png, bbox, out_fn)

    full = json.load(open(os.path.join(WS, "full_book_items.json"), encoding="utf-8"))
    mcp = json.load(open(os.path.join(WS, "full_book_mcp_import.json"), encoding="utf-8"))
    titles = {}
    for _, _, _, iid, _ in CROPS:
        titles[iid] = find_in_full(full["items"], iid)["exercise"]["title"]
    titles[MOVE_IMG_ITEM] = find_in_full(full["items"], MOVE_IMG_ITEM)["exercise"]["title"]
    titles[OLE_ITEM] = find_in_full(full["items"], OLE_ITEM)["exercise"]["title"]

    # 1) inject answer crops (strip prior injection of same file first: idempotent)
    for _, _, out_fn, iid, sort in CROPS:
        blk = image_block(out_fn, widths[out_fn])
        for container in (find_in_full(full["items"], iid), find_in_mcp(mcp["list"], titles[iid])):
            strip_images_recursive(container["exercise"], out_fn)
            il = get_sub(container["exercise"], sort)
            il.setdefault("answer", []).append(json.loads(json.dumps(blk)))
        print(f"injected {out_fn} -> {iid} sort{sort}")

    # 2) move Q6(b) bitmap sort1 -> sort2
    for container in (find_in_full(full["items"], MOVE_IMG_ITEM), find_in_mcp(mcp["list"], titles[MOVE_IMG_ITEM])):
        n = move_image_between_subs(container["exercise"], 1, 2, "image2_")
        print(f"moved Q6b bitmap in {titles[MOVE_IMG_ITEM]}: {n}")

    # 3) remove blank olepreview nodes from lesson item
    for container in (find_in_full(full["items"], OLE_ITEM), find_in_mcp(mcp["list"], titles[OLE_ITEM])):
        n = strip_images_recursive(container["exercise"], OLE_MARK)
        # also strip content-level occurrences if any
        n += strip_images_recursive({"content": container.get("content", [])}, OLE_MARK)
        print(f"removed olepreview nodes in {titles[OLE_ITEM]}: {n}")

    with open(os.path.join(WS, "full_book_items.json"), "w", encoding="utf-8") as f:
        json.dump(full, f, ensure_ascii=False, indent=2)
    with open(os.path.join(WS, "full_book_mcp_import.json"), "w", encoding="utf-8") as f:
        json.dump(mcp, f, ensure_ascii=False, indent=2)
    print("saved full_book_items.json & full_book_mcp_import.json")


if __name__ == "__main__":
    main()
