# -*- coding: utf-8 -*-
"""Formula repair pass 2:
1. Merge short plain-math $...$ leftovers (numbers/letters, no CJK) into latex nodes
   (currency $ amounts have no closing $ / contain CJK -> untouched).
2. Split latex nodes contaminated with CJK text / bare % / trailing mark tokens
   into alternating span/latex children; escape bare % inside math segments."""
import copy
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "scripts"))
import apply_crops as AC
import repair_formulas as R

WS = "workspaces/2A_TR_CN"
CJK_RE = re.compile(r"[一-鿿，。、；：？！（）「」『』《》〈〉∴∵△∠]")


_ORIG_MATHY = R.is_mathy


def is_mathy2(content):
    if _ORIG_MATHY(content):
        return True
    c = content.strip()
    if not c or len(c) > 40:
        return False
    if CJK_RE.search(c):
        return False
    if "\\" in c.replace("\\$", ""):
        return False
    # plain short math: digits/letters/operators/spaces/dots/parens only, with digit or letter
    return bool(re.fullmatch(r"[0-9A-Za-z+\-*/=().,% ]+", c) and re.search(r"[0-9A-Za-z]", c))


def key_for(s):
    return hashlib.md5(("fx2" + s).encode("utf-8")).hexdigest()[:10]


def escape_pct(lx):
    return re.sub(r"(?<!\\)%", r"\\%", lx)


SEG_RE = re.compile(r"\s1[MA](?=$|[\s，。）=])|[一-鿿，。、；：？！（）「」『』《》〈〉∴∵]+|[^一-鿿，。、；：？！（）「」『』《》〈〉∴∵]+")


def split_mixed(lx):
    """Split a latex string contaminated with CJK text / mark tokens into (is_math, str) segments."""
    raw = SEG_RE.findall(lx or "")
    segs = []
    for tok in raw:
        is_mark = bool(re.fullmatch(r"\s1[MA]", tok))
        is_cjk = bool(CJK_RE.match(tok))
        is_math = not (is_mark or is_cjk)
        if segs and segs[-1][0] == is_math:
            segs[-1] = (is_math, segs[-1][1] + tok)
        else:
            segs.append((is_math, tok))
    return segs


def needs_split(lx):
    return bool(re.search(r"(?<!\\)%", lx) or CJK_RE.search(lx or ""))


def split_node_children(node):
    lx = node.get("latex") or ""
    segs = split_mixed(lx)
    if len(segs) <= 1 and not re.search(r"(?<!\\)%", lx):
        return [node]
    out = []
    for is_math, txt in segs:
        if not txt:
            continue
        if is_math:
            nn = copy.deepcopy(node)
            nn["latex"] = escape_pct(R.fix_latex_string(txt.strip()))
            if nn["latex"]:
                out.append(nn)
        else:
            k = key_for(txt + node.get("_key", ""))
            out.append({
                "_type": "span", "_key": k, "text": txt, "marks": [],
            })
    return out


def process_blocks(blocks, stats):
    new_blocks = []
    for blk in blocks or []:
        if not isinstance(blk, dict) or blk.get("_type") != "block":
            new_blocks.append(blk)
            continue
        new_children = []
        for ch in blk.get("children", []):
            if isinstance(ch, dict) and ch.get("_type") == "latexFormula" and needs_split(ch.get("latex") or ""):
                parts = split_node_children(ch)
                if len(parts) > 1 or (parts and parts[0] is not ch):
                    stats["split_nodes"] += 1
                new_children.extend(parts)
            else:
                new_children.append(ch)
        nb = copy.deepcopy(blk)
        nb["children"] = new_children
        new_blocks.append(nb)
    return new_blocks


def main():
    R.is_mathy = is_mathy2
    full = json.load(open(f"{WS}/full_book_items.json", encoding="utf-8"))
    stats = {"merged_pairs": 0, "latex_fixed": 0, "split_nodes": 0}
    for it in full["items"]:
        ex = it["exercise"]
        for sq in ex.get("item_list", []):
            for field in ("text", "answer", "analysis"):
                if isinstance(sq.get(field), list):
                    sq[field] = R.process_field(sq[field], stats)
                    sq[field] = process_blocks(sq[field], stats)
            for opt in sq.get("options") or []:
                if isinstance(opt.get("text"), list):
                    opt["text"] = R.process_field(opt["text"], stats)
                    opt["text"] = process_blocks(opt["text"], stats)
                    if isinstance(opt.get("text_json"), list):
                        opt["text_json"] = copy.deepcopy(opt["text"])
        R.walk_fix_latex(ex, stats)
        # split mixed nodes anywhere else (content etc.)
        for key in ("content",):
            if isinstance(ex.get(key), list):
                ex[key] = process_blocks(ex[key], stats)
    print("stats:", stats)
    AC.save_all(full)
    print("saved")


if __name__ == "__main__":
    main()
