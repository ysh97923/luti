# -*- coding: utf-8 -*-
"""Refresh per-module workspaces/3A_TR/<mod>/items.json from full_book_items.json.

recover_vector_figures.py and fix_remaining_figs.py update only the full-book
JSONs; per-module datasets saved by ChapterBuilder would otherwise stay stale
(missing recovered figures) and fail audit. This rewrites each module's items
(decision: full_book is authoritative), preserving source_pdf/chapter/tag_tree.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WS = os.path.join(ROOT, "workspaces", "3A_TR")

full = json.load(open(os.path.join(WS, "full_book_items.json"), encoding="utf-8"))
mods = {}
for it in full["items"]:
    pb = (it.get("_meta") or {}).get("page_base") or ""
    mod = pb.split("/")[-2] if "/pages_3x" in pb else None
    if mod:
        mods.setdefault(mod, []).append(it)

for mod, items in mods.items():
    path = os.path.join(WS, mod, "items.json")
    old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    new = {
        "source_pdf": old.get("source_pdf", os.path.join(WS, mod, "merged_source.pdf")),
        "chapter": old.get("chapter", ""),
        "tag_tree": old.get("tag_tree", {}),
        "items": items,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(new, f, ensure_ascii=False, indent=2)
    print(f"{mod}: {len(items)} items (was {len(old.get('items', []))})")
