# -*- coding: utf-8 -*-
"""Formula/MD repair pass over full_book_items.json:
1. Merge unsplit $...$ math left in plain spans (pairing across adjacent spans/blocks,
   mathy-content guard so HKD currency $ amounts are untouched) into latexFormula nodes.
2. Fix latex strings: ^\\circ -> ^{\\circ}, \\underline{} -> \\underline{\\phantom{0}},
   trailing-{ brace imbalance strip.
Resyncs mcp + per-module items via apply_crops.save_all."""
import copy
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import apply_crops as AC

WS = "workspaces/2A_TR_CN"

MATHY_RE = re.compile(r"\\(?:frac|sqrt|times|div|cdot|circ|angle|triangle|pi|le|ge|neq|infty|%|underline|begin|text|mathrm|left|right|overline|hat|bar|vec|sim|approx|pm|mp)"
                      r"|\^|_[{0-9a-zA-Z]|[+\-*/=<>]|\\\(|\)")


def key_for(s):
    return hashlib.md5(("fx" + s).encode("utf-8")).hexdigest()[:10]


def is_mathy(content):
    if not content.strip():
        return False
    if MATHY_RE.search(content):
        return True
    # letters/digits with operators but no backslash commands: require operator + letter/digit mix
    return bool(re.search(r"[+\-*/=<>]", content) and re.search(r"[0-9a-zA-Z]", content))


def split_dollars(text):
    """Split span text into tokens: ('t', str) plain, ('d', None) unescaped $ delimiter.
    \\$ stays in plain text."""
    toks = []
    buf = ""
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text) and text[i + 1] == "$":
            buf += "\\$"
            i += 2
            continue
        if ch == "$":
            if buf:
                toks.append(("t", buf))
                buf = ""
            toks.append(("d", None))
            i += 1
            continue
        buf += ch
        i += 1
    if buf:
        toks.append(("t", buf))
    return toks


def fix_latex_string(lx):
    if not lx:
        return lx
    orig = lx
    # ^\circ not followed by { -> ^{\circ}
    lx = re.sub(r"\^(\\circ)(?!\{)", r"^{\\circ}", lx)
    lx = lx.replace("\\underline{}", "\\underline{\\phantom{0}}")
    # brace balance: strip trailing lone '{' fragments
    def bal(s):
        d = 0
        for ch in s:
            if ch == "{":
                d += 1
            elif ch == "}":
                d -= 1
        return d
    guard = 0
    while bal(lx) > 0 and guard < 5:
        guard += 1
        if lx.rstrip().endswith("{"):
            lx = lx.rstrip()[:-1].rstrip()
        elif lx.startswith("{"):
            lx = lx[1:]
        else:
            break
    return lx


def process_field(blocks, stats):
    """Merge unsplit $...$ pairs in a field (list of blocks). Returns new blocks."""
    if not blocks:
        return blocks
    # Flatten to items: (block_idx, kind, payload) kind in span/latex/image/other
    flat = []
    for bi, blk in enumerate(blocks):
        if not isinstance(blk, dict) or blk.get("_type") != "block":
            flat.append((bi, "raw", blk))
            continue
        for child in blk.get("children", []):
            if isinstance(child, dict) and child.get("_type") == "span":
                flat.append((bi, "span", child))
            elif isinstance(child, dict) and child.get("_type") == "latexFormula":
                flat.append((bi, "latex", child))
            else:
                flat.append((bi, "other", child))
    # Tokenize span texts into $ delimiters with positions in flat sequence.
    # Events: (flat_idx, char_pos, is_explicit). Implicit openers: span text starting a
    # LaTeX command sequence whose opening $ was dropped by the builder (closer $ remains).
    MATHCMD_RE = re.compile(r"\\(?:frac|sqrt|times|div|cdot|underline|begin|text|mathrm|left|right|overline|angle|triangle|circ|infty|approx|pm|mp|le|ge|neq|sim)")
    events = []
    for fi, (bi, kind, payload) in enumerate(flat):
        if kind != "span":
            continue
        txt = payload.get("text") or ""
        ex_pos = []
        i = 0
        while i < len(txt):
            if txt[i] == "\\" and i + 1 < len(txt) and txt[i + 1] == "$":
                i += 2
                continue
            if txt[i] == "$":
                ex_pos.append(i)
                events.append((fi, i, True))
            i += 1
        m_cmd = MATHCMD_RE.search(txt)
        if m_cmd:
            cpos = m_cmd.start()
            # implicit opener only if no explicit $ before the command in this span
            if not any(p < cpos for p in ex_pos):
                events.append((fi, cpos, False))
    events.sort(key=lambda e: (e[0], e[1]))
    if len([e for e in events if e[2]]) < 1:
        return blocks

    # Pair openers (explicit or implicit) with the next explicit $ yielding mathy content.
    pairs = []
    used = [False] * len(events)
    idx = 0
    while idx < len(events):
        if used[idx]:
            idx += 1
            continue
        found = None
        for j in range(idx + 1, len(events)):
            if used[j] or not events[j][2]:
                continue
            content, _blocked = collect_between(flat, events[idx], events[j])
            if is_mathy(content):
                found = j
                break
            break
        if found is None:
            idx += 1
            continue
        used[idx] = used[found] = True
        pairs.append((events[idx], events[found]))
        idx = found + 1

    if not pairs:
        return blocks

    # Apply pairs from last to first to keep flat indices stable is unnecessary since we rebuild;
    # Instead: mark consumed spans' text ranges, build latex nodes, then rebuild blocks.
    pair_by_open = {}
    consumed = {}  # flat_idx -> list of (start,end) char ranges to remove/replace
    latex_nodes = {}  # flat_idx of opener -> node to insert after opener span remainder
    for _oev, _cev in pairs:
        (ofi, opos, _oe), (cfi, cpos, _ce) = _oev, _cev
        content, _blocked = collect_between(flat, _oev, _cev)
        content = fix_latex_string(content.strip())
        if not content:
            continue
        disp = "block" if content.startswith("\\begin{") or "$$" in content else "inline"
        node = {
            "_type": "latexFormula", "_key": key_for(content + str(ofi)), "latex": content,
            "displayMode": disp, "subject": "math", "title": "", "source": "markdown", "styles": {},
        }
        latex_nodes[ofi] = (opos, node)
        # opener span: keep text before $
        consumed.setdefault(ofi, []).append((opos, len(flat[ofi][2].get("text") or "")))
        # closer span: keep text after $ (include delimiter in consumed range)
        consumed.setdefault(cfi, []).append((0, cpos + 1))
        # middle spans fully consumed
        for fi in range(ofi + 1, cfi):
            if flat[fi][1] == "span":
                consumed.setdefault(fi, []).append((0, len(flat[fi][2].get("text") or "")))
        stats["merged_pairs"] += 1

    if not latex_nodes:
        return blocks

    # Rebuild blocks
    new_blocks = []
    cur_bi = None
    cur_children = None

    def flush_block():
        nonlocal cur_children
        if cur_children is not None:
            # assign back to original block template (first block of group) - handled below
            pass

    # Group flat items by original block, applying consumed ranges
    out_blocks = []
    block_map = {}
    order = []
    for blk in blocks:
        order.append(blk)
    # Build children per original block index
    per_block = {bi: [] for bi in range(len(blocks))}
    for fi, (bi, kind, payload) in enumerate(flat):
        if kind == "span":
            txt = payload.get("text") or ""
            ranges = consumed.get(fi)
            if ranges:
                # ranges are deletions; opener keeps prefix, closer keeps suffix, middle removed entirely
                # reconstruct remaining text: remove all consumed ranges
                keep = []
                pos = 0
                for (s0, e0) in sorted(ranges):
                    if s0 > pos:
                        keep.append(txt[pos:s0])
                    pos = max(pos, e0)
                if pos < len(txt):
                    keep.append(txt[pos:])
                newtxt = "".join(keep)
                if fi in latex_nodes:
                    # opener span remainder (before $) stays, then latex node appended after it in same block
                    if newtxt:
                        np_ = copy.deepcopy(payload)
                        np_["text"] = newtxt
                        per_block[bi].append(np_)
                    per_block[bi].append(latex_nodes[fi][1])
                elif newtxt:
                    np_ = copy.deepcopy(payload)
                    np_["text"] = newtxt
                    per_block[bi].append(np_)
                # else span fully consumed -> drop
            else:
                per_block[bi].append(payload)
        elif kind == "latex":
            np_ = copy.deepcopy(payload)
            np_["latex"] = fix_latex_string(np_.get("latex") or "")
            per_block[bi].append(np_)
        else:
            per_block[bi].append(payload)

    result = []
    for bi, blk in enumerate(blocks):
        children = per_block.get(bi, [])
        if not isinstance(blk, dict) or blk.get("_type") != "block":
            result.append(blk)
            continue
        if not children and blk.get("children"):
            # block fully consumed by math merge -> drop block (its content moved into latex node of opener block)
            continue
        nb = copy.deepcopy(blk)
        nb["children"] = children
        result.append(nb)
    return result


def collect_between(flat, open_ev, close_ev):
    """Collect math content text between two $ events. Returns (content, blocked_by_image)."""
    ofi, opos, oexp = open_ev
    cfi, cpos, _cexp = close_ev
    ostart = opos + 1 if oexp else opos
    parts = []
    blocked = False
    for fi in range(ofi, cfi + 1):
        bi, kind, payload = flat[fi]
        if kind == "other":
            blocked = True
            continue
        if kind == "latex":
            parts.append(payload.get("latex") or "")
            continue
        txt = payload.get("text") or ""
        if fi == ofi and fi == cfi:
            parts.append(txt[ostart:cpos])
        elif fi == ofi:
            parts.append(txt[ostart:])
        elif fi == cfi:
            parts.append(txt[:cpos])
        else:
            parts.append(txt)
    return "".join(parts), blocked


def walk_fix_latex(node, stats):
    if isinstance(node, dict):
        if node.get("_type") == "latexFormula":
            old = node.get("latex") or ""
            new = fix_latex_string(old)
            if new != old:
                node["latex"] = new
                stats["latex_fixed"] += 1
        for v in node.values():
            walk_fix_latex(v, stats)
    elif isinstance(node, list):
        for v in node:
            walk_fix_latex(v, stats)


def main():
    full = json.load(open(f"{WS}/full_book_items.json", encoding="utf-8"))
    stats = {"merged_pairs": 0, "latex_fixed": 0}
    for it in full["items"]:
        ex = it["exercise"]
        for sq in ex.get("item_list", []):
            for field in ("text", "answer", "analysis"):
                if isinstance(sq.get(field), list):
                    sq[field] = process_field(sq[field], stats)
        # options text fields also contain spans (option texts with math)
        for sq in ex.get("item_list", []):
            for opt in sq.get("options") or []:
                for f2 in ("text", "text_json"):
                    if isinstance(opt.get(f2), list):
                        # options may duplicate text/text_json identical objects; process text only then mirror
                        pass
                if isinstance(opt.get("text"), list):
                    opt["text"] = process_field(opt["text"], stats)
                    if isinstance(opt.get("text_json"), list):
                        opt["text_json"] = copy.deepcopy(opt["text"])
        walk_fix_latex(ex, stats)
        # also fix latex in item-level content (outside exercise? content lives in exercise per builder)
        if isinstance(it.get("content"), list):
            it["content"] = process_field(it["content"], stats)
            walk_fix_latex(it["content"], stats)
    print("stats:", stats)
    AC.save_all(full)
    print("saved full+mcp+mods")


if __name__ == "__main__":
    main()
