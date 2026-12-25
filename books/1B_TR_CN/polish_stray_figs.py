# -*- coding: utf-8 -*-
"""
Polish pass for 1B_TR_CN (run AFTER parse_1b_tr_cn.py, BEFORE recover_vector_figures.py):

1. Remove stray template bitmaps misattached by the parser (visually verified
   against merged_source.pdf pages — the bitmaps do not appear on the pages):
   - section_quiz 11.4 Q2 and 11.5 Q2: isosceles-triangle bitmap
     (`1_11_4_Sol_C__image1_*` / `1_11_5_Sol_C__image1_*`, identical MD5).
     Real figures are Word vector drawings -> vector recovery will crop them.
2. prep_ws 11.4 Q5/Q6: image16 (blank triangle) belongs to Q6, not Q5.
   Move it Q5 -> Q6; Q5's real figure is a vector drawing -> recovery.
3. Strip literal `[[DRAWING...]]` / `[[IMG:...]]` tokens leaked into span
   texts (TSA option diagrams etc.) in both JSONs.

Both full_book_items.json and full_book_mcp_import.json (index-aligned) are updated.
"""
import copy
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WS = os.path.join(ROOT, "workspaces", "1B_TR_CN")
FULL_PATH = os.path.join(WS, "full_book_items.json")
MCP_PATH = os.path.join(WS, "full_book_mcp_import.json")

TOKEN_RE = re.compile(r"\[\[(?:IMG:[^\]]+|DRAWING[^\]]*)\]\]")


def img_blocks(obj):
    """Yield (block_list, idx) for blocks containing an image child."""
    hits = []
    if isinstance(obj, list):
        for i, b in enumerate(obj):
            if isinstance(b, dict) and any(
                isinstance(c, dict) and c.get("_type") == "image" for c in b.get("children", [])
            ):
                hits.append((obj, i))
    return hits


def find_item(items, section, qnum):
    for idx, it in enumerate(items):
        m = it.get("_meta", {})
        if m.get("section_name") == section and int(m.get("qnum") or -1) == qnum:
            return idx, it
    return None, None


def remove_images_with_src(exercise_root, substr):
    """Remove image children whose src contains substr; drop emptied blocks. Returns removed nodes."""
    removed = []

    def clean_blocks(blocks):
        if not isinstance(blocks, list):
            return blocks
        out = []
        for b in blocks:
            if isinstance(b, dict) and isinstance(b.get("children"), list):
                keep = []
                for c in b["children"]:
                    if isinstance(c, dict) and c.get("_type") == "image" and substr in (c.get("src") or ""):
                        removed.append(copy.deepcopy(c))
                    else:
                        keep.append(c)
                if keep:
                    b = {**b, "children": keep}
                    out.append(b)
                # else: block becomes empty -> drop entirely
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

    walk(exercise_root)
    return removed


def insert_image_block(item_exercise, img_node):
    block = {"_key": img_node.get("_key", "polish_img"), "_type": "block", "style": "normal",
             "children": [img_node], "markDefs": []}
    content = item_exercise.setdefault("content", [])
    content.append(block)


def strip_tokens(obj):
    n = 0
    if isinstance(obj, dict):
        if isinstance(obj.get("text"), str) and "[[" in obj["text"]:
            new = TOKEN_RE.sub("", obj["text"])
            if new != obj["text"]:
                obj["text"] = new
                n += 1
        for v in obj.values():
            n += strip_tokens(v)
    elif isinstance(obj, list):
        for v in obj:
            n += strip_tokens(v)
    return n


def main():
    full = json.load(open(FULL_PATH, encoding="utf-8"))
    items = full["items"]
    mcp = json.load(open(MCP_PATH, encoding="utf-8"))
    assert len(mcp) == len(items), "mcp/full index misalignment"

    jobs = [
        # (section, qnum, src_substr, move_src_to_qnum or None)
        ("11.4 涉及三角形的角", 2, "11_4_Sol_C__image1", None),   # section_quiz (chapter checked below)
        ("11.5 幾何證明簡介", 2, "11_5_Sol_C__image1", None),   # section_quiz
        ("11.4 涉及三角形的角", 5, "11_4_S_C__image16", 6),    # prep_ws: move to Q6
    ]
    chapter_expect = {
        ("11.4 涉及三角形的角", 2): "08 本節小測",
        ("11.5 幾何證明簡介", 2): "08 本節小測",
        ("11.4 涉及三角形的角", 5): "05 預習工作紙",
    }
    changed_idx = []
    for section, qnum, substr, move_to in jobs:
        # find all matches with expected chapter
        cands = []
        for idx, it in enumerate(items):
            m = it.get("_meta", {})
            if m.get("section_name") == section and int(m.get("qnum") or -1) == qnum:
                if m.get("chapter_name") == chapter_expect[(section, qnum)]:
                    cands.append(idx)
        assert len(cands) == 1, f"{section} Q{qnum}: expected 1 item, got {cands}"
        idx = cands[0]
        # Full items carry stem figures in top-level `content` as well as in
        # exercise/item_list; plain-list MCP entries are bare exercises and may
        # legitimately have 0 matches (prep image16 lives only in full.content;
        # the finalize wrapper later copies full.content into mcp entries).
        removed_full = remove_images_with_src(items[idx], substr)
        removed_mcp = remove_images_with_src(mcp[idx], substr)
        print(f"[STRIP] {items[idx]['id']} removed={len(removed_full)} (mcp={len(removed_mcp)}) src~{substr}")
        assert removed_full, f"no full removal for {section} Q{qnum} ~{substr}"
        changed_idx.append(idx)
        if move_to:
            _, dst_full = find_item([items[i] for i in cands], section, move_to)  # placeholder
            # find target by chapter+section+qnum
            tidx = None
            for j, it in enumerate(items):
                m = it.get("_meta", {})
                if (m.get("chapter_name") == chapter_expect[(section, qnum)]
                        and m.get("section_name") == section and int(m.get("qnum") or -1) == move_to):
                    tidx = j
                    break
            assert tidx is not None
            # Insert into full item top-level content (where stem figures live);
            # finalize wrapper copies full.content into mcp entries for sync.
            items[tidx].setdefault("content", []).append(
                {"_key": removed_full[0].get("_key", "polish_img"), "_type": "block", "style": "normal",
                 "children": [copy.deepcopy(removed_full[0])], "markDefs": []})
            if removed_mcp:
                insert_image_block(mcp[tidx], copy.deepcopy(removed_mcp[0]))
            # target may already have an image block from elsewhere; log it
            print(f"[MOVE] image16 -> {items[tidx]['id']}")
            changed_idx.append(tidx)

    # Strip leaked tokens everywhere (both files)
    n_full = strip_tokens(items)
    n_mcp = strip_tokens(mcp)
    print(f"[TOKENS] stripped spans full={n_full} mcp={n_mcp}")

    # Re-assert invariants for touched items: Q6 prep must now have the image
    _, q6 = find_item(items, "11.4 涉及三角形的角", 6)
    s = json.dumps(q6["exercise"], ensure_ascii=False)
    print("[CHECK] prep 11.4 Q6 has image16:", "image16" in s)

    with open(FULL_PATH, "w", encoding="utf-8") as f:
        json.dump(full, f, ensure_ascii=False, indent=2)
    with open(MCP_PATH, "w", encoding="utf-8") as f:
        json.dump(mcp, f, ensure_ascii=False, indent=2)
    print("[DONE] polish_stray_figs applied; touched idx:", sorted(set(changed_idx)))


if __name__ == "__main__":
    main()
