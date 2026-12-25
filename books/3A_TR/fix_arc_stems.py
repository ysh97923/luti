# -*- coding: utf-8 -*-
"""Restore arc overlines lost at extraction for sector arc-length stems.

Bridging S3_10 Q6 stem (`$AB=6\\pi cm$`, `$CD=10\\pi cm$`) lost the MathType
arc accent during docx_extract (no glyph remains in drafts), while the Sol
perimeter line retained `$AB ⌢$[[CHECK]]` proving AB/CD are arcs.
Scoped rule (full-book scan found exactly these 2 nodes): in items whose stem
plain text mentions 'sector', a latexFormula fully matching
`XX=<num>\\pi cm` gets `\overset{\frown}{XX}=...`.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
from audit_dataset import extract_text

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WS = os.path.join(ROOT, "workspaces", "3A_TR")
PAT = re.compile(r"^([A-Z]{2})=(\d+(?:\.\d+)?)\\pi\s*cm$")


def fix_latex(obj, stem_plain):
    n = 0
    if isinstance(obj, dict):
        if obj.get("_type") == "latexFormula":
            lx = (obj.get("latex") or "").strip()
            m = PAT.match(lx)
            if m and "sector" in stem_plain.lower():
                obj["latex"] = rf"\overset{{\frown}}{{{m.group(1)}}}={m.group(2)}\pi cm"
                n += 1
            return n
        for v in obj.values():
            n += fix_latex(v, stem_plain)
    elif isinstance(obj, list):
        for v in obj:
            n += fix_latex(v, stem_plain)
    return n


def main():
    full = json.load(open(os.path.join(WS, "full_book_items.json"), encoding="utf-8"))
    total = 0
    for it in full["items"]:
        stem_plain = extract_text(it.get("content", [])) + " " + " ".join(
            extract_text(il.get("text", [])) for il in it["exercise"].get("item_list", []))
        if "sector" not in stem_plain.lower():
            continue
        n = fix_latex(it["exercise"], stem_plain)
        if n:
            print(it["id"], "arc nodes fixed:", n)
            total += n
    print("total arc fixes:", total)
    if total:
        with open(os.path.join(WS, "full_book_items.json"), "w", encoding="utf-8") as f:
            json.dump(full, f, ensure_ascii=False, indent=2)
        items = full["items"]
        mcp = {
            "schema_target": "weixue-question-bank-线上 / question_import_submit",
            "subject": full.get("subject", {"id": 9, "name": "必修数学"}),
            "chapter_version": full.get("chapter_version"),
            "chapter_tree": full.get("chapter_tree"),
            "summary": {
                "total_items": len(items),
                "total_sub_questions": sum(len(x["exercise"]["item_list"]) for x in items),
            },
            "list": [
                {
                    "type": it["type"],
                    "content": it["content"],
                    "exercise": {
                        **it["exercise"],
                        "item_list": [{k: v for k, v in sq.items() if k != "relationTags"} for sq in it["exercise"]["item_list"]],
                    },
                }
                for it in items
            ],
        }
        with open(os.path.join(WS, "full_book_mcp_import.json"), "w", encoding="utf-8") as f:
            json.dump(mcp, f, ensure_ascii=False, indent=2)
        print("saved full_book + regenerated mcp")


if __name__ == "__main__":
    main()
