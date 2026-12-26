# -*- coding: utf-8 -*-
"""Inventory, deduplicate, and generate books/4A_TR/sources.json and CATALOG.md.

Scope confirmed by user (2026-12-25):
  INCLUDE : all 10 modules (Continuous Assessment Kit / Term Exam Papers /
            Question Bank (QBW) / Advanced MCQ / Exam Focus Plus /
            Cross-topic MCQ / Additional Revision / Basic+Enhanced WS /
            Lesson Worksheets (TE only) / Remedial Worksheets (TE only))
  EXCLUDE : 380 PDF counterparts (docx has priority), LessonWS student +
            Guide variants (46, TE is the superset), Remedial student
            editions (51, TE is the superset), QBW solutions-only SOL
            docs (5, Qs_SOL is the canonical marked source).
"""
import collections
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_ROOT_REL = "docs/培生 高中數學與生活【教师资源 英文版】/培生 高中數學與生活【教师资源 英文版】4A"
SRC_ROOT = os.path.join(ROOT, SRC_ROOT_REL)
OUT_DIR = os.path.join(ROOT, "books", "4A_TR")
OUT_JSON = os.path.join(OUT_DIR, "sources.json")
OUT_CAT = os.path.join(OUT_DIR, "CATALOG.md")

# (module_key, module_title, top_folder_prefix)
MODULES = [
    ("cont_assess", "01 Continuous Assessment Kit", "12-"),
    ("term_exam", "02 Term Exam Papers", "13-"),
    ("qb", "03 Question Bank", "14-"),
    ("adv_mcq", "04 Advanced MCQ Training", "15-"),
    ("exam_focus", "05 Exam Focus Plus", "16-"),
    ("cross_mcq", "06 MCQ Training (Cross-topic)", "19-"),
    ("add_rev", "07 Additional Revision Exercises", "23-"),
    ("basic_enhanced", "08 Basic and Enhanced Worksheets", "24-"),
    ("lesson_ws", "09 Lesson Worksheets", "25-"),
    ("remedial", "10 Remedial Worksheets", "26-"),
]

CH_TITLES = {
    1: "Quadratic Equations in One Unknown (I)",
    2: "Quadratic Equations in One Unknown (II)",
    3: "Functions and Graphs",
    4: "Equations of Straight Lines",
    5: "More about Polynomials",
}

# Verified from QBW section headers (§x.y titles) and BasicWS header tables.
SEC_TITLES = {
    "1.1": "1.1 Real Number System",
    "1.2": "1.2 Solving Quadratic Equations by the Factor Method",
    "1.3": "1.3 Solving Quadratic Equations by the Quadratic Formula",
    "1.4": "1.4 Solving Quadratic Equations by the Graphical Method",
    "1.5": "1.5 Problems Leading to Quadratic Equations",
    "2.1": "2.1 Nature of Roots of a Quadratic Equation",
    "2.2": "2.2 Forming a Quadratic Equation with Given Roots",
    "2.3": "2.3 Relations between Roots and Coefficients",
    "2.4": "2.4 Complex Number System",
    "3.1": "3.1 Introduction to Functions",
    "3.2": "3.2 Notation of a Function",
    "3.3": "3.3 Some Common Functions and their Graphs",
    "3.4": "3.4 Optimum Values of Quadratic Functions",
    "4.1": "4.1 Slope and Inclination",
    "4.2": "4.2 Equations of Straight Lines",
    "4.3": "4.3 General Form of Equations of Straight Lines",
    "4.4": "4.4 Possible Intersection of Straight Lines",
    "5.1": "5.1 More about Polynomials",
    "5.2": "5.2 Division of Polynomials",
    "5.3": "5.3 Remainder Theorem",
    "5.4": "5.4 Factor Theorem",
    "5.5": "5.5 H.C.F. and L.C.M. of Polynomials",
    "5.6": "5.6 Rational Functions and their Manipulations",
}
SEC_ORDER = list(SEC_TITLES.keys())


def _long(path: str) -> str:
    ab = os.path.abspath(path)
    return ("\\\\?\\" + ab) if len(ab) > 240 and not ab.startswith("\\\\?\\") else path


def md5_file(path: str) -> str:
    h = hashlib.md5()
    with open(_long(path), "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def top_folder(prefix: str) -> str:
    for name in os.listdir(SRC_ROOT):
        if name.startswith(prefix):
            return name
    raise RuntimeError(f"Top folder with prefix {prefix!r} not found under {SRC_ROOT}")


def chapter_of(label: str):
    m = re.search(r"4A0([1-5])", label)
    return int(m.group(1)) if m else None


def classify(mod: str, label: str, rel_path: str):
    """Return (role, pair_key) or ('exclude:<reason>', '') for one docx."""
    low = label.lower()
    if mod == "cont_assess":
        ch = chapter_of(label)
        pair = re.sub(r"_Marking$", "", label)
        if label.endswith("_Marking"):
            return "solution", pair
        return "question", pair
    if mod == "term_exam":
        m_year = re.search(r"Term-Exam_(20\d\d)", rel_path) or re.search(r"_(20\d\d)_E$", label)
        year = m_year.group(1) if m_year else "?"
        m_paper = re.search(r"Paper(I{1,3}|II)", label)
        paper = m_paper.group(1) if m_paper else "?"
        pair = f"{year}_{paper}"
        if label.endswith("_Marking"):
            return "solution", pair
        return "question", pair
    if mod == "qb":
        ch = chapter_of(label)
        pair = f"4A0{ch}" if ch else label
        if re.search(r"_QS_SOL_", label, re.I) or re.search(r"_Qs_SOL_", label, re.I):
            return "solution", pair  # canonical marked doc (stems + Solution blocks)
        if re.search(r"_SOL_", label, re.I):
            return "exclude:qb_sol_only_duplicate", ""
        return "question", pair
    if mod in ("adv_mcq", "cross_mcq"):
        ch = chapter_of(label)
        pair = f"4A0{ch}" if ch else label
        if "_Answers_" in label or "_Answers" in label:
            return "answer", pair
        if "_Solutions_" in label or "_Solutions" in label:
            return "solution", pair
        return "question", pair
    if mod == "exam_focus":
        ch = chapter_of(label)
        pair = f"4A0{ch}" if ch else label
        if "_FullSol_" in label:
            return "solution", pair
        return "question", pair
    if mod == "add_rev":
        m = re.search(r"Add_Rev_4A0([1-5])", label)
        ch = int(m.group(1)) if m else None
        pair = f"4A0{ch}" if ch else label
        if label.endswith("_Ans_e"):
            return "answer", pair
        if label.endswith("_Sol_e"):
            return "solution", pair
        return "question", pair
    if mod == "basic_enhanced":
        tier = "Enhanced" if "EnhancedWS" in label else "Basic"
        ch = chapter_of(label)
        pair = f"{tier}_4A0{ch}" if ch else label
        if label.endswith("_Ans_e"):
            return "answer", pair
        if label.endswith("_Sol_e"):
            return "solution", pair
        return "question", pair
    if mod == "lesson_ws":
        ch = chapter_of(label)
        if label.endswith("_Ans_e"):
            return "answer", f"4A0{ch}" if ch else label
        if "[Guide]" in label:
            return "exclude:lesson_guide_duplicate", ""
        if label.endswith("_TE"):
            m = re.search(r"_(\d+)e_TE$", label)
            secnum = int(m.group(1)) if m else 0
            return "question", f"4A0{ch}_{ch}.{secnum}" if ch else label
        return "exclude:lesson_student_duplicate", ""
    if mod == "remedial":
        m = re.match(r"RemedialWS_(\d+)_", label)
        num = int(m.group(1)) if m else 0
        if "_TE_" in label:
            return "question", f"R{num:03d}"
        return "exclude:remedial_student_duplicate", ""
    return "question", label


def leaf_title_for(mod: str, label: str, sub_dir: str, pair: str):
    ch = chapter_of(label)
    if mod == "cont_assess":
        m = re.search(r"Section\s+(\d+)\s+Quiz", label)
        if m:
            return f"Section Quiz {ch}.{m.group(1)}"
        if "_Test" in label:
            return f"Chapter {ch} Test"
    elif mod == "term_exam":
        m_year = re.search(r"Term-Exam_(20\d\d)", sub_dir) or re.search(r"_(20\d\d)_E$", label)
        year = m_year.group(1) if m_year else "?"
        m_paper = re.search(r"Paper(I{1,3}|II)", label)
        paper = m_paper.group(1) if m_paper else "?"
        roman = {"I": "Paper I", "II": "Paper II", "III": "Paper III"}.get(paper, f"Paper {paper}")
        return f"Term Exam {year} {roman}"
    elif mod == "qb":
        return None  # leaves are per-section (23), generated by parser; catalog handled below
    elif mod in ("adv_mcq", "cross_mcq", "exam_focus", "add_rev"):
        return f"Chapter {ch} {CH_TITLES.get(ch, '')}".strip()
    elif mod == "basic_enhanced":
        tier = "Enhanced" if "EnhancedWS" in label else "Basic"
        m = re.search(r"_(\d+)e$", label)
        secnum = int(m.group(1)) if m else 0
        return f"{tier} · {ch}.{secnum}"
    elif mod == "lesson_ws":
        m = re.search(r"_(\d+)e_TE$", label)
        secnum = int(m.group(1)) if m else 0
        return SEC_TITLES.get(f"{ch}.{secnum}", f"{ch}.{secnum}")
    elif mod == "remedial":
        m = re.match(r"RemedialWS_(\d+)_(.+?)_(?:TE_)", label)
        if m:
            num = int(m.group(1))
            topic = m.group(2).replace("-", " ").replace("Theroem", "Theorem")
            return f"{num} {topic}"
    return label


def sort_key_for(mod: str, label: str, sub_dir: str, role: str):
    ch = chapter_of(label) or 99
    if mod == "cont_assess":
        m = re.search(r"Section\s+(\d+)\s+Quiz", label)
        if m:
            return (ch, 0, int(m.group(1)), label)
        return (ch, 1, 0, label)
    if mod == "term_exam":
        m_year = re.search(r"(20\d\d)", sub_dir + label)
        year = int(m_year.group(1)) if m_year else 9999
        m_paper = re.search(r"Paper(I{1,3}|II)", label)
        roman = {"I": 1, "II": 2, "III": 3}.get(m_paper.group(1), 9) if m_paper else 9
        return (year, roman, label)
    if mod == "basic_enhanced":
        tier = 1 if "EnhancedWS" in label else 0
        m = re.search(r"_(\d+)e$", label)
        secnum = int(m.group(1)) if m else 0
        if role in ("answer", "solution"):
            secnum = 90  # Ans/Sol sort after numbered worksheets within the chapter+tier group
        return (tier, ch, secnum, label)
    if mod == "lesson_ws":
        m = re.search(r"_(\d+)e", label)
        secnum = int(m.group(1)) if m else 0
        return (ch, secnum, label)
    if mod == "remedial":
        m = re.match(r"RemedialWS_(\d+)_", label)
        return (int(m.group(1)) if m else 9999, label)
    return (ch, label)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    skipped = []
    sources = []

    # Scan module folders; PDFs are skipped when a same-stem .docx exists in the same dir.
    layout = {}
    for mod, mod_title, prefix in MODULES:
        layout[mod] = top_folder(prefix)

    for order, (mod, mod_title, prefix) in enumerate(MODULES, 1):
        root_dir = os.path.join(SRC_ROOT, layout[mod])
        candidates = []
        seen_md5 = {}
        for dirpath, _, filenames in os.walk(root_dir):
            dir_stems = {os.path.splitext(f)[0] for f in filenames}
            for fn in sorted(filenames):
                ext = os.path.splitext(fn)[1].lower()
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, SRC_ROOT).replace("\\", "/")
                if fn.startswith(("~$", ".~")):
                    skipped.append({"path": rel, "reason": "temp_lock"})
                    continue
                if ext == ".pdf":
                    if os.path.splitext(fn)[0] in dir_stems:
                        skipped.append({"path": rel, "reason": "pdf_docx_counterpart"})
                    else:
                        raise RuntimeError(f"Unique PDF without docx counterpart (needs PDF branch): {rel}")
                    continue
                if ext not in (".docx", ".zip"):
                    skipped.append({"path": rel, "reason": f"other_ext{ext}"})
                    continue
                if ext == ".zip":
                    raise RuntimeError(f"Unexpected zip in Pearson pack: {rel}")
                label = os.path.splitext(fn)[0]
                role, pair = classify(mod, label, rel)
                if role.startswith("exclude:"):
                    skipped.append({"path": rel, "reason": role.split(":", 1)[1]})
                    continue
                digest = md5_file(full)
                sig = (role, digest)
                if sig in seen_md5:
                    skipped.append({"path": rel, "reason": "identical_content", "duplicate_of": seen_md5[sig]})
                    continue
                seen_md5[sig] = rel
                sub_dir = os.path.relpath(dirpath, root_dir).replace("\\", "/")
                if sub_dir == ".":
                    sub_dir = ""
                candidates.append((sort_key_for(mod, label, sub_dir, role), role, pair, label, sub_dir, rel, digest))

        candidates.sort(key=lambda x: (x[0], {"question": 0, "answer": 1, "solution": 2}[x[1]], x[3]))
        for idx, (_, role, pair, label, sub_dir, rel, digest) in enumerate(candidates, 1):
            safe = re.sub(r"[^A-Za-z0-9_]+", "_", label).strip("_")[:64]
            key = f"{mod}_{idx:03d}_{safe}"
            sources.append({
                "key": key,
                "module": mod,
                "module_title": mod_title,
                "sub_dir": sub_dir,
                "role": role,
                "chapter": mod,
                "pair_key": pair,
                "label": label,
                "leaf_title": leaf_title_for(mod, label, sub_dir, pair) if role == "question" else None,
                "path": rel,
                "md5": digest,
            })

    mod_meta = {m: t for m, t, _ in MODULES}
    cfg = {
        "book_id": "4A_TR",
        "book_name": "培生 高中數學與生活【教师资源 英文版】 4A",
        "series": "培生 高中數學與生活【教师资源 英文版】",
        "category": "教师资源",
        "subject_id": 9,
        "subject_name": "必修数学",
        "base_dir": SRC_ROOT_REL,
        "meta": {
            "module_order": [m for m, _, _ in MODULES],
            "module_titles": mod_meta,
            "chapter_titles": CH_TITLES,
            "section_titles": SEC_TITLES,
        },
        "skipped": skipped,
        "sources": sources,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

    skip_cnt = collections.Counter(s["reason"] for s in skipped)
    excl = (
        f"已排除：PDF 同名对应件 {skip_cnt.get('pdf_docx_counterpart', 0)} 份（docx 优先）、"
        f"Lesson Worksheets 学生版 {skip_cnt.get('lesson_student_duplicate', 0)} 份与 Guide 版 {skip_cnt.get('lesson_guide_duplicate', 0)} 份（TE 教师版为超集，作权威源）、"
        f"Remedial 学生版 {skip_cnt.get('remedial_student_duplicate', 0)} 份（TE 教师版作权威源）、"
        f"Question Bank 纯解析版 SOL {skip_cnt.get('qb_sol_only_duplicate', 0)} 份（Qs_SOL 标记版作权威源）、"
        f"MD5 完全重复 {skip_cnt.get('identical_content', 0)} 份、临时锁文件 {skip_cnt.get('temp_lock', 0)} 份。"
    )
    cat_lines = [
        "# 培生 高中數學與生活【教师资源 英文版】 4A",
        "",
        "学科：DSE > 必修数学（`subject_id=9`）",
        "",
        "以下为拟录题完整两级章节目录（顶层版本已含册次与语言，下级章节不含 `4A` / `_E` / `HKDSE_MIA` 文件名前缀套娃名）。章节与小节标题均直接从真实 docx 核实（QBW 的 §x.y 题头、Basic Worksheet 页眉表、Lesson Worksheet 页眉）。",
        excl,
        "",
    ]
    total_leaves = 0
    for m_idx, (mod, mod_title, _) in enumerate(MODULES, 1):
        cat_lines.append(f"- {mod_title}")
        if mod == "qb":
            for s_idx, sec in enumerate(SEC_ORDER, 1):
                total_leaves += 1
                cat_lines.append(f"  - {m_idx:02d}.{s_idx:02d} {SEC_TITLES[sec]}")
            continue
        q_sources = [s for s in sources if s["module"] == mod and s["role"] == "question"]
        for q_idx, qs in enumerate(q_sources, 1):
            total_leaves += 1
            cat_lines.append(f"  - {m_idx:02d}.{q_idx:02d} {qs['leaf_title']}")
        # per-module manifest for docx_to_pdf
        ws_mod = os.path.join(ROOT, "workspaces", "4A_TR", mod)
        os.makedirs(ws_mod, exist_ok=True)
        sub_cfg = {k: v for k, v in cfg.items() if k not in ("sources", "skipped")}
        sub_cfg["workspace_dir"] = f"workspaces/4A_TR/{mod}"
        sub_cfg["sources"] = [s for s in sources if s["module"] == mod]
        with open(os.path.join(ws_mod, "sources_mod.json"), "w", encoding="utf-8") as f:
            json.dump(sub_cfg, f, ensure_ascii=False, indent=2)
    # qb module manifest (written above loop skipped it)
    ws_mod = os.path.join(ROOT, "workspaces", "4A_TR", "qb")
    os.makedirs(ws_mod, exist_ok=True)
    sub_cfg = {k: v for k, v in cfg.items() if k not in ("sources", "skipped")}
    sub_cfg["workspace_dir"] = "workspaces/4A_TR/qb"
    sub_cfg["sources"] = [s for s in sources if s["module"] == "qb"]
    with open(os.path.join(ws_mod, "sources_mod.json"), "w", encoding="utf-8") as f:
        json.dump(sub_cfg, f, ensure_ascii=False, indent=2)

    cat_lines.append("")
    cat_lines.append(f"合计：**{len(MODULES)} 个一级模块，{total_leaves} 个末级节点**。")
    with open(OUT_CAT, "w", encoding="utf-8") as f:
        f.write("\n".join(cat_lines) + "\n")

    role_cnt = collections.Counter(s["role"] for s in sources)
    mod_cnt = collections.Counter(s["module"] for s in sources)
    print(f"Wrote {OUT_JSON} and {OUT_CAT}")
    print(f"Sources: {len(sources)} | Roles: {dict(role_cnt)} | Leaves(catalog): {total_leaves}")
    print(f"Modules: {dict(mod_cnt)}")
    print(f"Skipped files: {dict(skip_cnt)}")
    qcnt = collections.Counter(s["module"] for s in sources if s["role"] == "question")
    print(f"Question docs per module: {dict(qcnt)}")
    bad = [s["label"] for s in sources if s["role"] == "question" and s["module"] != "qb" and not s["leaf_title"]]
    print(f"Question docs missing leaf_title: {bad[:10]} (n={len(bad)})")
    dup_leaf = [t for t, c in collections.Counter((s['module'], s['leaf_title']) for s in sources if s['role'] == 'question' and s['leaf_title']).items() if c > 1]
    print(f"Duplicate (module, leaf_title): {dup_leaf}")


if __name__ == "__main__":
    main()
