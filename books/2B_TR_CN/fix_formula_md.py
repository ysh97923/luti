# -*- coding: utf-8 -*-
"""
Full-corpus formula / markdown-format repair for 2B_TR_CN full_book_items.json:

1. Markdown pipe tables (each row = one block, from the CN draft loader) are
   converted to the synced-book precedent format (cf. 1A_TR): plain
   `cell | cell | cell` lines, separator rows dropped. CJK cells stay in text
   spans (never KaTeX arrays, which cannot render CJK).
2. Partial-math spans (a lone `$` span followed by a span holding raw LaTeX
   commands and a trailing `$`, produced when an earlier currency `$` stole
   the pairing) are re-tokenized per span-run with a currency guard:
   `$...$` pairs whose content is purely numeric/punctuation (prices like
   `$0.3/m$`) stay literal text; pairs containing LaTeX commands become
   latexFormula nodes. Span runs holding raw LaTeX commands with no `$`
   at all get the maximal math-charset run wrapped in `$...$` first.
3. Rebuilds affected blocks with weixue_builder.text_to_pt, then syncs
   per-module items.json + full_book_mcp_import.json via fix_vec_figs.sync_all.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "books/2B_TR_CN"))
import fix_vec_figs as F
from weixue_builder import text_to_pt

FULL_PATH = F.FULL_PATH

LATEX_CMD_RE = re.compile(r"\\(frac|times|sqrt|cdot|div|theta|pi|sin|cos|tan|log|ln|angle|triangle|le|ge|neq|infty|circ|alpha|beta)\b|\^\{")
MATH_RUN_RE = re.compile(r"[A-Za-z0-9\\{}^_.,+\-*/=<>()\s°]*\\(?:frac|times|sqrt|cdot|div|theta|pi|sin|cos|tan|log|ln|angle|triangle|le|ge|neq|infty|circ|alpha|beta)[A-Za-z0-9\\{}^_.,+\-*/=<>()\s°]*")
CURRENCY_RE = re.compile(r"^[\d\s.,:;()/+\-]+$")

stats = {"tables_converted": 0, "table_rows": 0, "blocks_retokenized": 0, "bare_latex_wrapped": 0}


def block_plain(b):
    out = []
    for c in b.get("children", []):
        if c.get("_type") == "span":
            out.append(c.get("text") or "")
        elif c.get("_type") == "latexFormula":
            out.append("$" + (c.get("latex") or "") + "$")
    return "".join(out)


def is_table_row_text(t):
    return t.lstrip().startswith("|")


def parse_row_cells(row_text):
    s = row_text.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def is_separator_row(cells):
    return all(re.match(r"^:?-{2,}:?$", c) for c in cells if c != "") and any(cells)


def retokenize_run(text):
    """Currency-guarded re-tokenization of a plain-text run (may contain $...$)."""
    # 1) protect currency pairs by escaping their delimiters (\$ -> literal $ span)
    def _pair_repl(m):
        inner = m.group(1)
        # Currency pairs (prices like $0.3/m$, $5.77$, $1,250$) stay literal;
        # pure-integer pairs ($5$) were already math in the source - keep them.
        if CURRENCY_RE.match(inner.strip()) and any(ch in inner for ch in ".,/"):
            return "\\$" + inner + "\\$"
        return m.group(0)
    text2 = re.sub(r"\$([^$\n]+)\$", _pair_repl, text)
    # 2) wrap bare latex runs (outside any $...$) in $...$
    parts = re.split(r"(\$[^$]+\$)", text2)
    out = []
    for part in parts:
        if part.startswith("$") and part.endswith("$") and len(part) > 2:
            out.append(part)
            continue
        wrapped = MATH_RUN_RE.sub(lambda m: "$" + m.group(0).strip() + "$" if LATEX_CMD_RE.search(m.group(0)) else m.group(0), part)
        if wrapped != part:
            stats["bare_latex_wrapped"] += 1
        out.append(wrapped)
    return "".join(out)


def rebuild_block(b, seed):
    """Re-tokenize one block's span-runs; latexFormula children preserved as-is."""
    children = b.get("children", [])
    new_children = []
    run = []

    def flush_run():
        nonlocal run
        if not run:
            return
        joined = "".join(c.get("text") or "" for c in run)
        fixed = retokenize_run(joined)
        if fixed != joined:
            stats["blocks_retokenized"] += 1
        # split fixed text by $...$ / $$...$$ manually (text_to_pt works on whole text->blocks;
        # here we only need children for a single line, reuse its tokenizer via a temp call)
        tmp_blocks = text_to_pt(fixed, seed_prefix=seed)
        for tb in tmp_blocks:
            # flatten: take children of each produced block (newlines shouldn't occur in a run)
            new_children.extend(tb.get("children", []))
        run = []

    for c in children:
        if c.get("_type") == "span":
            run.append(c)
        else:
            flush_run()
            new_children.append(c)
    flush_run()
    b["children"] = new_children
    return b


def block_needs_math_fix(b):
    for c in b.get("children", []):
        if c.get("_type") == "span":
            s = c.get("text") or ""
            if LATEX_CMD_RE.search(s):
                return True
    return False


def convert_tables(blocks, seed):
    """Convert contiguous markdown-table block groups to `cell | cell` lines."""
    # First expand any single block whose text contains newline-separated | rows
    expanded = []
    for b in blocks:
        t = block_plain(b)
        if "\n" in t and any(is_table_row_text(ln) for ln in t.split("\n")):
            for ln in t.split("\n"):
                if ln.strip() == "":
                    continue
                expanded.append({"_type": "block", "style": "normal",
                                 "_key": F.__dict__.get("_k", "tmp"),
                                 "children": [{"_type": "span", "text": ln, "marks": []}],
                                 "markDefs": []})
        else:
            expanded.append(b)
    out = []
    i = 0
    while i < len(expanded):
        b = expanded[i]
        t = block_plain(b)
        if is_table_row_text(t):
            j = i
            group = []
            while j < len(expanded) and is_table_row_text(block_plain(expanded[j])):
                group.append(expanded[j])
                j += 1
            # parse + drop separators
            rows = []
            for gb in group:
                cells = parse_row_cells(block_plain(gb))
                if is_separator_row(cells):
                    continue
                rows.append(cells)
            if len(group) >= 2 or len(rows) >= 1:
                stats["tables_converted"] += 1
                for cells in rows:
                    stats["table_rows"] += 1
                    line = " | ".join(cells)
                    fixed = retokenize_run(line)
                    for nb in text_to_pt(fixed, seed_prefix=seed):
                        out.append(nb)
            else:
                out.append(b)
            i = j
        else:
            out.append(b)
            i += 1
    return out


def process_blocks(blocks, seed):
    if not blocks:
        return blocks
    blocks = convert_tables(blocks, seed)
    result = []
    for b in blocks:
        if isinstance(b, dict) and b.get("_type") == "block" and block_needs_math_fix(b):
            rebuilt = text_to_pt(retokenize_run(block_plain(b)), seed_prefix=seed)
            result.extend(rebuilt)
            stats["blocks_retokenized"] += 0  # counted in rebuild paths below if via run
        else:
            if isinstance(b, dict) and b.get("_type") == "block":
                # also fix span-runs inside blocks whose spans hold $ fragments + cmds in neighbours
                has_frag = any(c.get("_type") == "span" and ("$" in (c.get("text") or "") or LATEX_CMD_RE.search(c.get("text") or ""))
                               for c in b.get("children", []))
                has_cmd_span = block_needs_math_fix(b)
                if has_frag and has_cmd_span:
                    rebuilt = text_to_pt(retokenize_run(block_plain(b)), seed_prefix=seed)
                    result.extend(rebuilt)
                else:
                    result.append(b)
            else:
                result.append(b)
    return result


def main():
    full = json.load(open(FULL_PATH, encoding="utf-8"))
    for it in full["items"]:
        seed = it["id"]
        if isinstance(it.get("content"), list):
            it["content"] = process_blocks(it["content"], seed + "_c")
        for sq in it["exercise"].get("item_list", []):
            for field in ("text", "answer", "analysis"):
                if isinstance(sq.get(field), list):
                    sq[field] = process_blocks(sq[field], seed + "_" + field)
    json.dump(full, open(FULL_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    F.sync_all(full)
    print("stats:", stats)
    print("[DONE] formula/md fix saved + synced")


if __name__ == "__main__":
    main()
