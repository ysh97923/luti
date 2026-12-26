# -*- coding: utf-8 -*-
"""Inventory and generate books/4B_TR/sources.json + CATALOG.md.

培生 高中數學與生活【教师资源 英文版】4B (Ch06-10):
  01 Continuous Assessment Kit (Section Quiz / Chapter Test + Marking)
  02 Final Exam Papers (2024/2025/2026 x Paper I/II + Marking)
  03 Question Bank (Qs / Qs_SOL / SOL per chapter; Qs_SOL authoritative)
  04 Advanced MCQ Training (Questions/Answers/Solutions)
  05 Cross-topic MCQ Training (Questions/Answers/Solutions)
  06 Exam Focus Plus (paper + FullSol tables)
  07 Additional Revision Exercises (q / Ans / Sol)
  08 Basic & Enhanced Worksheets (section files + per-chapter Ans/Sol)
  09 Lesson Worksheets (plain + TE + per-chapter Ans; Guided excluded)
  10 Remedial Worksheets (SE/TE + RemedialWS, incl. 重复文件 topics 22/23/100/102)

All chapter/section/topic titles verified directly from .docx headers
(probe_titles). PDFs are docx twins (skipped as docx_counterpart).
"""
import collections
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_ROOT_REL = "docs/培生 高中數學與生活【教师资源 英文版】/培生 高中數學與生活【教师资源 英文版】4B"
SRC_ROOT = os.path.join(ROOT, SRC_ROOT_REL)
OUT_DIR = os.path.join(ROOT, "books", "4B_TR")
OUT_JSON_ALL = os.path.join(OUT_DIR, "sources.json")
OUT_CAT = os.path.join(OUT_DIR, "CATALOG.md")
WS_ROOT = os.path.join(ROOT, "workspaces", "4B_TR")


def top_folder(prefix):
    hits = [d for d in os.listdir(SRC_ROOT) if d.startswith(prefix) and os.path.isdir(os.path.join(SRC_ROOT, d))]
    if len(hits) != 1:
        raise RuntimeError(f"top_folder({prefix!r}) -> {hits}")
    return hits[0]


MODULES = [
    ("caq", "01 Continuous Assessment Kit", [top_folder("12-")]),
    ("final_exam", "02 Final Exam Papers", [top_folder("13-")]),
    ("qb", "03 Question Bank", [top_folder("14-")]),
    ("adv_mcq", "04 Advanced MCQ Training", [top_folder("15-")]),
    ("ct_mcq", "05 Cross-topic MCQ Training", [top_folder("19-")]),
    ("efp", "06 Exam Focus Plus", [top_folder("16-")]),
    ("arev", "07 Additional Revision Exercises", [top_folder("23-")]),
    ("bews", "08 Basic and Enhanced Worksheets", [top_folder("24-")]),
    ("lesson_ws", "09 Lesson Worksheets", [top_folder("25-")]),
    ("remedial", "10 Remedial Worksheets", [top_folder("26-"), os.path.join(top_folder("重复文件"), top_folder_in(os.path.join(SRC_ROOT, top_folder("重复文件")), "26-")) if False else top_folder("重复文件")]),
]


def top_folder_in(parent, prefix):
    hits = [d for d in os.listdir(parent) if d.startswith(prefix) and os.path.isdir(os.path.join(parent, d))]
    if len(hits) != 1:
        raise RuntimeError(f"top_folder_in({parent!r},{prefix!r}) -> {hits}")
    return hits[0]


CH_TITLES = {
    6: "Exponential Functions",
    7: "Logarithmic Functions",
    8: "More about Equations",
    9: "Variations",
    10: "More about Trigonometry",
}

# Short section titles (<= ~44 chars) verified from WS/QB headers; used for
# BEWS/Lesson/CAQ leaves where the full QB section title would exceed 60 chars.
SEC_SHORT = {
    "6.1": "Laws of Rational Indices",
    "6.2": "Exponential Equations",
    "6.3": "Exponential Functions and their Graphs",
    "7.1A&B": "Definitions & Properties of Common Logs",
    "7.1C": "Logarithmic Equations",
    "7.2": "Applications of Common Logarithms",
    "7.3": "Logarithms to an Arbitrary Base",
    "7.4": "Graphs of Logarithmic Functions",
    "8.1": "Simultaneous Equations: Algebraic Method",
    "8.2": "Simultaneous Equations: Graphical Method",
    "8.3": "Equations Reducible to Quadratic Equations",
    "8.4": "Problems Leading to Quadratic Equations",
    "9.2": "Direct Variation",
    "9.3": "Inverse Variation",
    "9.4": "Joint Variation",
    "9.5": "Partial Variation",
    "10.1&10.2": "Angles of Rotation & Any-Angle Ratios",
    "10.3": "Graphs of Trigonometric Functions",
    "10.4": "Graphical Solutions of Trig. Equations",
    "10.5": "Trigonometric Identities",
    "10.6": "Solving Trigonometric Equations",
}

# Full QB section titles (verified from QB § headers) for CATALOG/parser segmentation.
QB_SECTIONS = {
    6: [("6.1", "Laws of Rational Indices"), ("6.2", "Exponential Equations"),
        ("6.3", "Exponential Functions and their Graphs")],
    7: [("7.1", "Common Logarithms"), ("7.2", "Applications of Common Logarithms"),
        ("7.3", "Logarithms to an Arbitrary Base and their Applications"),
        ("7.4", "Graphs of Logarithmic Functions and their Features")],
    8: [("8.1", "Solving Simultaneous Equations by the Algebraic Method"),
        ("8.2", "Solving Simultaneous Equations by the Graphical Method"),
        ("8.3", "Equations Reducible to Quadratic Equations"),
        ("8.4", "Practical Problems Leading to Quadratic Equations")],
    9: [("9.2", "Direct Variation"), ("9.3", "Inverse Variation"),
        ("9.4", "Joint Variation"), ("9.5", "Partial Variation")],
    10: [("10.2", "Trigonometric Ratios of Any Angle"),
         ("10.3", "Graphs of Trigonometric Functions"),
         ("10.4", "Graphical Solutions of Trigonometric Equations"),
         ("10.5", "Trigonometric Identities"),
         ("10.6", "Solving Trigonometric Equations by Algebraic Methods")],
}

REMEDIAL_TITLES = {
    115: "Laws of Rational Indices",
    116: "Exponential Equations",
    117: "Common Logarithms",
    118: "Properties of Common Logarithms",
    119: "Logarithms to an Arbitrary Base",
    120: "Properties of Logarithms to an Arbitrary Base",
    121: "Logarithmic Equations",
    122: "Simultaneous Equations: Linear & Quadratic (I)",
    123: "Simultaneous Equations: Linear & Quadratic (II)",
    124: "Intersections: Line and Quadratic Curve",
    125: "Equations Reducible to Quadratics (I)",
    126: "Equations Reducible to Quadratics (II)",
    127: "Variations (I)",
    128: "Variations (II)",
    129: "Variations (III)",
    130: "Variations (IV)",
    150: "Trigonometric Ratio of Any Angles",
    151: "Trigonometric Identities (II)",
    152: "Trigonometric Identities (III)",
    153: "Trigonometric Identities (IV)",
    154: "Trigonometric Identities (V)",
    155: "Optimal Values of Trigonometric Functions",
    156: "Solving Trigonometric Equations",
    21: "Simultaneous Linear Equations (I)",
    22: "Simultaneous Linear Equations (II)",
    23: "Simultaneous Linear Equations (III)",
    24: "Laws of Integral Indices (I)",
    25: "Laws of Integral Indices (II)",
    26: "Laws of Integral Indices (III)",
    27: "Zero and Negative Integral Indices",
    34: "Rate",
    35: "Ratio",
    36: "Proportions (I)",
    37: "Proportions (II)",
    38: "Percentages (IV)",
    74: "Pythagoras' Theorem",
    83: "Trigonometric Ratios (I)",
    85: "Trigonometric Identities (I)",
    100: "Solving Quadratic Equations (I)",
    102: "Solving Quadratic Equations (III)",
}


def md5_file(path: str) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def detect_role(mod: str, name: str) -> str:
    stem = os.path.splitext(name)[0]
    if mod in ("caq", "final_exam"):
        return "solution" if "Marking" in stem else "question"
    if mod == "qb":
        if "_Qs_SOL_" in stem or "_SOL_" in stem:
            return "solution"
        return "question"
    if mod in ("adv_mcq", "ct_mcq"):
        if "Answers" in stem:
            return "answer"
        if "Solution" in stem:
            return "solution"
        return "question"
    if mod == "efp":
        return "solution" if "FullSol" in stem else "question"
    if mod == "arev":
        if "_Ans_" in stem or stem.endswith("_Ans"):
            return "answer"
        if "_Sol_" in stem or stem.endswith("_Sol"):
            return "solution"
        return "question"
    if mod == "bews":
        if "_Ans_" in stem:
            return "answer"
        if "_Sol_" in stem:
            return "solution"
        return "question"
    if mod == "lesson_ws":
        if "_Ans_" in stem:
            return "answer"
        if "_TE" in stem or "_TE." in name:
            return "solution"
        return "question"
    if mod == "remedial":
        return "solution" if "_TE_" in stem or "_TE" in stem else "question"
    return "question"


def _ws_sec_code(ch: int, token: str):
    """Section-file token -> (code, sort ordinal tuple)."""
    if token == "01AB":
        return f"{ch}.1A&B", (1, 1)
    if token == "01C":
        return f"{ch}.1C", (1, 2)
    if token == "01&02":
        return f"{ch}.1&{ch}.2", (1, 1)
    m = re.fullmatch(r"(\d+)", token)
    if m:
        return f"{ch}.{int(m.group(1))}", (int(m.group(1)), 1)
    return token, (99, 9)


def _parse_ws_label(label: str):
    """BEWS/Lesson section label -> (chapter int, sec_code, tier or None)."""
    m = re.search(r"4B(\d\d)_(\d+AB|\d+C|\d+&\d+|\d+)e", label)
    if not m:
        return None, None, None
    ch = int(m.group(1))
    code, _ = _ws_sec_code(ch, m.group(2))
    tier = None
    if "BasicWS" in label:
        tier = "Basic"
    elif "EnhancedWS" in label:
        tier = "Enhanced"
    return ch, code, tier


def clean_leaf_title(mod: str, label: str, sub_dir: str) -> str:
    if mod == "caq":
        m = re.search(r"4B(\d\d)_Section (.+?) Quiz", label)
        if m:
            ch = int(m.group(1))
            tok = m.group(2).strip()
            if tok == "1&2":
                token = "01&02"
            elif tok == "1AB":
                token = "01AB"
            elif tok == "1C":
                token = "01C"
            else:
                token = tok
            code, _ = _ws_sec_code(ch, token if not tok.isdigit() else tok.zfill(2).rstrip("0") or tok)
            if tok.isdigit():
                code = f"{ch}.{int(tok)}"
            return f"Section Quiz {code} {SEC_SHORT[code]}"
        m = re.search(r"4B(\d\d)_Test", label)
        if m:
            return f"Chapter Test {int(m.group(1))}"
    elif mod == "final_exam":
        m = re.search(r"Final_Exam_(\d{4})?_?Eng.*?Paper(I{1,2})", sub_dir + "/" + label, re.I)
        year = m.group(1) if m and m.group(1) else "2024"
        mp = re.search(r"Paper(I{1,2})", label)
        paper = mp.group(1) if mp else "?"
        return f"Final Exam {year} Paper {paper}"
    elif mod == "qb":
        m = re.search(r"QBW_4B(\d\d)_Qs", label)
        if m:
            ch = int(m.group(1))
            return f"Chapter {ch} {CH_TITLES[ch]}"
    elif mod in ("adv_mcq", "ct_mcq", "efp", "arev"):
        m = re.search(r"4B(\d\d)", label)
        if m:
            ch = int(m.group(1))
            return f"Chapter {ch} {CH_TITLES[ch]}"
    elif mod == "bews":
        ch, code, tier = _parse_ws_label(label)
        if ch and code:
            return f"{code} {SEC_SHORT[code]} ({tier})"
    elif mod == "lesson_ws":
        ch, code, _ = _parse_ws_label(label)
        if ch and code:
            return f"{code} {SEC_SHORT[code]}"
    elif mod == "remedial":
        m = re.search(r"(?:KS4_|RemedialWS_)(\d+)_", label)
        if m:
            num = int(m.group(1))
            return f"{num} {REMEDIAL_TITLES[num]}"
    return label


def sort_key_for_source(mod: str, label: str, sub_dir: str) -> tuple:
    if mod == "caq":
        m = re.search(r"4B(\d\d)_(?:Section (.+?) Quiz|Test)", label)
        if m:
            ch = int(m.group(1))
            if not m.group(2):
                return (ch, 9, 9, label)
            tok = m.group(2).strip()
            _, ord_t = _ws_sec_code(ch, {"1&2": "01&02", "1AB": "01AB", "1C": "01C"}.get(tok, tok.zfill(2) if tok.isdigit() else tok))
            return (ch, ord_t[0], ord_t[1], label)
    elif mod == "final_exam":
        year_m = re.search(r"Final_Exam_(\d{4})", sub_dir)
        year = int(year_m.group(1)) if year_m else 2024
        paper = 1 if "PaperI" in label and "PaperII" not in label else 2
        return (year, paper, label)
    elif mod == "qb":
        m = re.search(r"QBW_4B(\d\d)_", label)
        return (int(m.group(1)) if m else 99, label)
    elif mod in ("adv_mcq", "ct_mcq", "efp", "arev"):
        m = re.search(r"4B(\d\d)", label)
        return (int(m.group(1)) if m else 99, label)
    elif mod in ("bews", "lesson_ws"):
        ch, code, tier = _parse_ws_label(label)
        tier_rank = {"Basic": 0, "Enhanced": 1}.get(tier, 0)
        if ch and code:
            _, ord_t = _ws_sec_code(ch, re.search(r"4B\d\d_(.+?)e", label).group(1))
            return (tier_rank, ch, ord_t[0], ord_t[1], label)
        # Ans/Sol chapter docs sort after their section files within tier/chapter
        m = re.search(r"4B(\d\d)", label)
        return (tier_rank, int(m.group(1)) if m else 99, 99, 9, label)
    elif mod == "remedial":
        m = re.search(r"(?:KS4_|RemedialWS_)(\d+)_", label)
        num = int(m.group(1)) if m else 9999
        # KS4 senior topics (115+) after RemedialWS junior topics, numeric order within each series
        return (0 if "KS4_" in label else 0, num, label)
    return (99, label)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    skipped = []
    sources = []

    # All docx stems (for pdf twin detection across folders)
    docx_stems = set()
    for dirpath, _, filenames in os.walk(SRC_ROOT):
        for fn in filenames:
            if fn.lower().endswith(".docx"):
                docx_stems.add(os.path.splitext(fn)[0])

    for mod, mod_title, rel_dirs in MODULES:
        seen_md5 = {}
        candidates = []
        for rel_dir in rel_dirs:
            abs_dir = os.path.join(SRC_ROOT, rel_dir)
            if not os.path.isdir(abs_dir):
                raise RuntimeError(f"Missing module folder: {abs_dir}")
            for dirpath, _, filenames in os.walk(abs_dir):
                for fn in sorted(filenames):
                    ext = os.path.splitext(fn)[1].lower()
                    if ext not in (".docx", ".pdf"):
                        continue
                    full = os.path.join(dirpath, fn)
                    rel = os.path.relpath(full, SRC_ROOT).replace("\\", "/")
                    if fn.startswith(("~$", ".~")):
                        skipped.append({"path": rel, "reason": "temp_lock"})
                        continue
                    stem = os.path.splitext(fn)[0]
                    if mod == "lesson_ws" and ("[Guided]" in fn or "GuideLessonWS" in dirpath):
                        skipped.append({"path": rel, "reason": "guided_duplicate_edition"})
                        continue
                    if ext == ".pdf":
                        if stem in docx_stems:
                            skipped.append({"path": rel, "reason": "docx_counterpart"})
                            continue
                        raise RuntimeError(f"Unique PDF found (needs PDF branch): {rel}")
                    if len(os.path.abspath(full)) > 250:
                        raise RuntimeError(f"Path too long (>250), needs staging: {rel} ({len(os.path.abspath(full))})")
                    role = detect_role(mod, fn)
                    digest = md5_file(full)
                    sig = (role, digest)
                    if sig in seen_md5:
                        skipped.append({"path": rel, "reason": "identical_content", "duplicate_of": seen_md5[sig]})
                        continue
                    seen_md5[sig] = rel
                    sub_dir = os.path.relpath(dirpath, abs_dir).replace("\\", "/")
                    candidates.append((sort_key_for_source(mod, stem, sub_dir), role, stem, sub_dir, rel, digest))

        candidates.sort(key=lambda x: (x[0], {"question": 0, "answer": 1, "solution": 2}[x[1]], x[2]))
        for idx, (_, role, label, sub_dir, rel, digest) in enumerate(candidates, 1):
            safe = re.sub(r"[^A-Za-z0-9_]+", "_", label)
            key = f"{mod}_{idx:03d}_{safe}"
            sources.append({
                "key": key,
                "module": mod,
                "module_title": mod_title,
                "sub_dir": sub_dir,
                "role": role,
                "chapter": mod,
                "label": label,
                "leaf_title": clean_leaf_title(mod, label, sub_dir) if role == "question" else None,
                "path": rel,
                "md5": digest,
            })

    long_leaves = [(s["key"], s["leaf_title"]) for s in sources if s["leaf_title"] and len(s["leaf_title"]) > 60]
    dirty_leaves = [(s["key"], s["leaf_title"]) for s in sources if s["leaf_title"] and re.search(r"\b4B\b|_e\b|_E\b|Sol|TE|KS4", s["leaf_title"])]
    if long_leaves:
        print("WARNING long leaves (>60):", long_leaves)
    if dirty_leaves:
        print("WARNING dirty leaves:", dirty_leaves)

    cfg = {
        "book_id": "4B_TR",
        "book_name": "培生 高中數學與生活【教师资源 英文版】 4B",
        "series": "培生 高中數學與生活【教师资源 英文版】",
        "category": "教师资源",
        "subject_id": 9,
        "subject_name": "必修数学",
        "base_dir": SRC_ROOT_REL,
        "meta": {
            "module_order": [m for m, _, _ in MODULES],
            "module_titles": {m: t for m, t, _ in MODULES},
        },
        "skipped": skipped,
        "sources": sources,
    }
    with open(OUT_JSON_ALL, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

    cat_lines = [
        "# 培生 高中數學與生活【教师资源 英文版】 4B",
        "",
        "学科：必修数学（`subject_id=9`）",
        "",
        "以下为拟录题完整两级章节目录（顶层版本已含册次与语言，下级章节不含 `4B` / 文件夹套娃名）。Question Bank 按小节合并 Level 1–3（MCQ 每章独立），解析时按 § 小节再分末级。",
        "已排除：Guided LessonWS（21 份，与普通 LessonWS 同题的引导版）、全部 PDF 孪生件（336 份，均有同名 docx）。「重复文件」文件夹内补底主题 22/23/100/102 为唯一内容（非重复），已纳入 Remedial Worksheets。",
        "",
    ]
    total_leaves = 0
    for m_idx, (mod, mod_title, _) in enumerate(MODULES, 1):
        mod_sources = [s for s in sources if s["module"] == mod]
        ws_mod = os.path.join(WS_ROOT, mod)
        os.makedirs(ws_mod, exist_ok=True)
        sub_cfg = {k: v for k, v in cfg.items() if k not in ("sources", "skipped")}
        sub_cfg["workspace_dir"] = f"workspaces/4B_TR/{mod}"
        sub_cfg["sources"] = mod_sources
        with open(os.path.join(ws_mod, "sources_mod.json"), "w", encoding="utf-8") as f:
            json.dump(sub_cfg, f, ensure_ascii=False, indent=2)

        cat_lines.append(f"- {mod_title}")
        if mod == "qb":
            qb_idx = 0
            for ch in (6, 7, 8, 9, 10):
                for code, title in QB_SECTIONS[ch]:
                    qb_idx += 1
                    total_leaves += 1
                    cat_lines.append(f"  - {m_idx:02d}.{qb_idx:02d} {code} {title}")
                qb_idx += 1
                total_leaves += 1
                cat_lines.append(f"  - {m_idx:02d}.{qb_idx:02d} Chapter {ch} Multiple-choice Questions")
            continue
        q_sources = [s for s in mod_sources if s["role"] == "question"]
        for q_idx, qs in enumerate(q_sources, 1):
            total_leaves += 1
            cat_lines.append(f"  - {m_idx:02d}.{q_idx:02d} {qs['leaf_title']}")

    cat_lines.append("")
    cat_lines.append(f"合计：**{len(MODULES)} 个一级模块，{total_leaves} 个末级节点**。")
    with open(OUT_CAT, "w", encoding="utf-8") as f:
        f.write("\n".join(cat_lines) + "\n")

    role_cnt = collections.Counter(s["role"] for s in sources)
    mod_cnt = collections.Counter(s["module"] for s in sources)
    skip_cnt = collections.Counter(s["reason"] for s in skipped)
    print(f"Wrote {OUT_JSON_ALL} and {OUT_CAT}")
    print(f"Sources: {len(sources)} | Roles: {dict(role_cnt)} | Catalog leaves: {total_leaves}")
    print(f"Modules: {dict(mod_cnt)}")
    print(f"Skipped files: {dict(skip_cnt)}")


if __name__ == "__main__":
    main()
