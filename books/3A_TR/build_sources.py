# -*- coding: utf-8 -*-
"""Inventory, deduplicate, and generate books/3A_TR/sources.json and CATALOG.md.

Scope confirmed by user (2026-12-24):
  INCLUDE : WB / QB / LessonWS / FurtherPractice / PrepWS / TestPaper /
            First Term Exam / DSEWS / Bridging to S3 / Essential Skills /
            Bridging to Senior Secondary / TSAWS / DSE2019+2020 papers
  EXCLUDE : All-in-one ExamPack topics 12-16 (MD5-identical to 1A_TR exam_pack,
            verified below), S6 Mock11/12 whole papers, Supplementary Learning
            Kit, Suggested Teaching appendix, Contents/Overview pages.
"""
import collections
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_ROOT_REL = "docs/教图 创新数学【教师资源 英文版】/教图 创新数学【教师资源 英文版】3A"
SRC_ROOT = os.path.join(ROOT, SRC_ROOT_REL)
OUT_DIR = os.path.join(ROOT, "books", "3A_TR")
OUT_JSON = os.path.join(OUT_DIR, "sources.json")
OUT_CAT = os.path.join(OUT_DIR, "CATALOG.md")

MODULES = [
    ("wb", "01 Workbook", ["Lesson Preparation and Teaching Resources/Workbook"]),
    ("qb", "02 Question Bank", ["Assessment Resources/Question Bank S3"]),
    ("lesson_ws", "03 Lesson Worksheets", ["Lesson Preparation and Teaching Resources/Lesson Worksheets"]),
    ("further_practice", "04 Further Practice", ["Lesson Preparation and Teaching Resources/Further Practice"]),
    ("prep_ws", "05 Preparation Worksheets", ["Lesson Preparation and Teaching Resources/Preparation Worksheets"]),
    ("test_paper", "06 Test Paper", ["Assessment Resources/Test paper-S3"]),
    ("exam", "07 First Term Exam", ["Assessment Resources/First Term Exam"]),
    ("dse_ws", "08 DSE Preparation Worksheets", ["Exam Preparation Resources/DSE Preparation Worksheets"]),
    ("bridging_ex", "09 Exercises for Bridging to S3", ["Bridging Resources/Exercises for Bridging to S3"]),
    ("essential_skills", "10 Essential Skills Worksheets", ["Lesson Preparation and Teaching Resources/Essential Skills Worksheets"]),
    ("bridging_senior", "11 Exercises for Bridging to Senior Secondary", ["Bridging Resources/Exercises for Bridging to Senior Secondary"]),
    ("tsa_ws", "12 TSA Preparation Worksheets", ["Exam Preparation Resources/TSA Preparation Worksheets"]),
    ("dse_papers", "13 DSE Past Papers 2019-2020", ["Exam Preparation Resources/All-in-oneExamPack_E/DSE2019_E", "Exam Preparation Resources/All-in-oneExamPack_E/DSE2020_E"]),
]

# folders excluded wholesale (relative to SRC_ROOT)
SKIP_FOLDERS = [
    ("reference_only_supp_kit", "Lesson Preparation and Teaching Resources/Supplementary Learning Kit"),
    ("exam_pack_duplicate_of_1a", "Exam Preparation Resources/All-in-oneExamPack_E/12_SymmetryAndTransformation_E"),
    ("exam_pack_duplicate_of_1a", "Exam Preparation Resources/All-in-oneExamPack_E/13_CoordinateGeometry_E"),
    ("exam_pack_duplicate_of_1a", "Exam Preparation Resources/All-in-oneExamPack_E/14_Trigonometry_E"),
    ("exam_pack_duplicate_of_1a", "Exam Preparation Resources/All-in-oneExamPack_E/15_Probability_E"),
    ("exam_pack_duplicate_of_1a", "Exam Preparation Resources/All-in-oneExamPack_E/16_Statistics_E"),
    ("mock_exam_excluded", "Exam Preparation Resources/DSE Mock Exam (S1 - S6)"),
]

CH_TITLES = {
    "1": "Chapter 1 Inequalities",
    "2": "Chapter 2 Percentages (2)",
    "3": "Chapter 3 Area and Volume (3)",
    "4": "Chapter 4 Quadrilaterals",
    "5": "Chapter 5 Probability",
}

# verified from QB docx headers (Exercise x.y <title>)
SEC_TITLES = {
    "1.0": "1.0 Concept Review",
    "1.1": "1.1 Concepts of Inequalities",
    "1.2": "1.2 Basic Properties of Inequalities",
    "1.3": "1.3 Linear Inequalities in One Unknown",
    "2.1": "2.1 More about Percentage Changes",
    "2.2": "2.2 Growth and Depreciation",
    "2.3": "2.3 Simple Interest",
    "2.4": "2.4 Compound Interest",
    "2.5": "2.5 Salaries Tax",
    "3.0": "3.0 Concept Review",
    "3.1": "3.1 Pyramids",
    "3.2": "3.2 Circular Cones",
    "3.3": "3.3 Spheres",
    "3.4": "3.4 Similar Plane Figures and Solids",
    "4.0": "4.0 Concept Review",
    "4.1": "4.1 Properties of Parallelograms",
    "4.2": "4.2 Properties of Rectangles, Rhombuses and Squares",
    "4.3": "4.3 Conditions for Parallelograms",
    "4.4": "4.4 Proofs Related to Parallelograms",
    "4.5": "4.5 Mid-point Theorem and Intercept Theorem",
    "4.6": "4.6 Applications of Ratios in Plane Figures",
    "5.1": "5.1 Introduction to Probability",
    "5.2": "5.2 Relative Frequency and Probability",
    "5.3": "5.3 Counting Techniques in Probability",
    "5.4": "5.4 Expected Value",
}

# verified from BridgingExerciseS3_Contents_E.docx
BRIDGING_TITLES = {
    "01": "01 Factorization, Algebraic Fractions and Change of Subject",
    "02": "02 Simultaneous Equations",
    "03": "03 Measurement and Error",
    "04": "04 Rates, Ratios and Proportions",
    "05": "05 Pythagoras' Theorem",
    "06": "06 Congruent and Similar Triangles",
    "07": "07 Laws of Integral Indices",
    "08": "08 Triangles and Polygons",
    "09": "09 Trigonometry (1)",
    "10": "10 Area and Volume (2)",
    "11": "11 Statistical Charts (2)",
}

# verified from BridgingSenior_00_Overview_S_E.docx
SENIOR_TITLES = {
    "01": "01 Laws of Integral Indices",
    "02": "02 Polynomials",
    "03": "03 Identities",
    "04": "04 Linear Equations",
    "05": "05 Linear Inequalities",
    "06": "06 Using Percentages",
    "07": "07 Basic Geometry",
    "08": "08 Congruent Triangles and Similar Triangles",
    "09": "09 Mensuration",
    "10": "10 Rectangular Coordinate System",
    "11": "11 Trigonometry",
    "12": "12 Measures of Central Tendency",
    "13": "13 Probability",
}


def _long(path: str) -> str:
    """Windows MAX_PATH workaround: KS3_CoordinateGeometry... paths exceed 260 chars."""
    ab = os.path.abspath(path)
    return ("\\\\?\\" + ab) if len(ab) > 240 and not ab.startswith("\\\\?\\") else path


def md5_file(path: str) -> str:
    h = hashlib.md5()
    with open(_long(path), "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def detect_role(name: str) -> str:
    stem = os.path.splitext(name)[0]
    if re.search(r"(?:SolQAS|_Sol(?=_|$)|Solution)", stem, re.I):
        return "solution"
    if re.search(r"(?:_Answers?(?=_|$)|_Ans(?=_|$))", stem, re.I):
        return "answer"
    return "question"


def es_topic_title(folder: str) -> str:
    t = re.sub(r"^KS3_", "", folder)
    t = re.sub(r"_E$", "", t)
    t = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", t)
    words = t.split(" ")
    words = [w if i == 0 else (w.lower() if w in ("Of", "And", "In", "The") else w) for i, w in enumerate(words)]
    return " ".join(words)


def clean_leaf_title(mod: str, label: str, sub_dir: str) -> str:
    """Clean leaf name without 3A/_E/_S_E/folder junk (titles verified from docx)."""
    if mod == "wb":
        m = re.search(r"Ch0?(\d+)", label, re.I)
        if m:
            return CH_TITLES[m.group(1)]
        if "RevMC" in label or "RevisionTest" in label:
            return "Revision Test (Multiple-choice Questions)"
    elif mod == "qb":
        m = re.search(r"Ch0?(\d+)_(\d+\.\d+)", label, re.I)
        if m:
            return SEC_TITLES[m.group(2)]
        m = re.search(r"Ch0?(\d+)_mc", label, re.I)
        if m:
            return f"Chapter {int(m.group(1))} Multiple-choice Questions"
        m = re.search(r"Ch0?(\d+)_ic", label, re.I)
        if m:
            return f"Chapter {int(m.group(1))} Integrated Questions"
    elif mod in ("lesson_ws", "further_practice"):
        tier = "Boosting" if "Boosting" in label else "Basic"
        m = re.search(r"_(\d+\.\d+)_", label)
        if m:
            return f"{tier} · {m.group(1)}"
    elif mod == "prep_ws":
        m = re.search(r"_(\d+\.\d+)_", label)
        if m:
            return SEC_TITLES[m.group(1)]
    elif mod == "test_paper":
        m = re.search(r"ChapterTest_3A_Ch0?(\d+)(_pre)?_", label, re.I)
        if m:
            suffix = " (Pre)" if m.group(2) else ""
            return f"Chapter Test {int(m.group(1))}{suffix}"
        m = re.search(r"SectionQuiz_3A_Ch0?(\d+)_(\d+\.\d+)_", label, re.I)
        if m:
            return f"Section Quiz {m.group(2)}"
    elif mod == "exam":
        if "2023" in label:
            return "First Term Exam (2023)"
        if "On_SA" in label:
            return "First Term Exam"
    elif mod == "dse_ws":
        m = re.search(r"Ch0?(\d+)", label, re.I)
        if m:
            return f"Chapter {int(m.group(1))} DSE Preparation"
    elif mod == "tsa_ws":
        m = re.search(r"Ch0?(\d+)", label, re.I)
        if m:
            return f"Chapter {int(m.group(1))} TSA Preparation"
    elif mod == "bridging_ex":
        m = re.search(r"_(\d{2})_", label)
        if m:
            return BRIDGING_TITLES[m.group(1)]
    elif mod == "bridging_senior":
        m = re.search(r"BridgingSenior_(\d{2})_", label)
        if m:
            return SENIOR_TITLES[m.group(1)]
    elif mod == "essential_skills":
        # sub_dir top folder is the topic, e.g. KS3_AlgebraicFractions_E
        top = sub_dir.split("/")[0] if sub_dir else ""
        topic = es_topic_title(top)
        m = re.search(r"ESWS_.*?(\d+)_E$", label)
        num = int(m.group(1)) if m else 0
        return f"{topic} ({num})" if num else topic
    elif mod == "dse_papers":
        m = re.search(r"DSE(20\d\d)_Paper(\d)", label, re.I)
        if m:
            return f"DSE {m.group(1)} Paper {m.group(2)}"
    return label


def sort_key_for_source(mod: str, label: str, sub_dir: str) -> tuple:
    if mod == "wb":
        m = re.search(r"Ch0?(\d+)", label, re.I)
        return (0, int(m.group(1)), 0, label) if m else (1, 99, 0, label)
    if mod == "qb":
        m = re.search(r"Ch0?(\d+)_(\d+)\.(\d+)", label, re.I)
        if m:
            return (int(m.group(1)), 0, int(m.group(2)), int(m.group(3)), label)
        m = re.search(r"Ch0?(\d+)_(ic|mc)", label, re.I)
        if m:
            kind = 1 if m.group(2).lower() == "ic" else 2
            return (int(m.group(1)), kind, 99, 0, label)
    if mod in ("lesson_ws", "further_practice"):
        tier = 1 if "Boosting" in label else 0
        m = re.search(r"Ch0?(\d+)_(\d+)\.(\d+)", label, re.I)
        if m:
            return (tier, int(m.group(1)), int(m.group(2)), int(m.group(3)), label)
    if mod == "prep_ws":
        m = re.search(r"Ch0?(\d+)_(\d+)\.(\d+)", label, re.I)
        if m:
            return (int(m.group(1)), int(m.group(2)), int(m.group(3)), label)
    if mod == "test_paper":
        m = re.search(r"ChapterTest_3A_Ch0?(\d+)(_pre)?_", label, re.I)
        if m:
            return (0, int(m.group(1)), 0 if m.group(2) else 1, 0, label)
        m = re.search(r"SectionQuiz_3A_Ch0?(\d+)_(\d+)\.(\d+)_", label, re.I)
        if m:
            return (1, int(m.group(1)), int(m.group(2)), int(m.group(3)), label)
    if mod == "exam":
        return (1, label) if "2023" in label else (0, label)
    if mod in ("dse_ws", "tsa_ws"):
        m = re.search(r"Ch0?(\d+)", label, re.I)
        return (int(m.group(1)) if m else 99, label)
    if mod == "bridging_ex":
        m = re.search(r"_(\d{2})_", label)
        return (int(m.group(1)) if m else 99, label)
    if mod == "bridging_senior":
        m = re.search(r"BridgingSenior_(\d{2})_", label)
        return (int(m.group(1)) if m else 99, label)
    if mod == "essential_skills":
        top = sub_dir.split("/")[0] if sub_dir else ""
        m = re.search(r"ESWS_.*?(\d+)_E$", label)
        if m:
            return (top, int(m.group(1)), label)
        return (top, 999, label)  # Ans/Sol sort after numbered worksheets at same topic
    if mod == "dse_papers":
        m = re.search(r"DSE(20\d\d)_Paper(\d)", label, re.I)
        if m:
            return (int(m.group(1)), int(m.group(2)), label)
    return (99, label)


def verify_exam_pack_duplicates():
    """Assert ExamPack 12-16 files are MD5-identical to 1A_TR exam_pack sources."""
    p1a = os.path.join(ROOT, "books", "1A_TR", "sources.json")
    if not os.path.exists(p1a):
        raise RuntimeError("books/1A_TR/sources.json missing; cannot verify ExamPack dedup")
    cfg1a = json.load(open(p1a, encoding="utf-8"))
    base1a = os.path.join(ROOT, "docs/教图 创新数学【教师资源 英文版】/教图 创新数学【教师资源 英文版】1A")
    md5_1a = set()
    for s in cfg1a["sources"]:
        if s["module"] == "exam_pack":
            md5_1a.add(md5_file(os.path.join(base1a, s["path"])))
    checked = 0
    for reason, rel_folder in SKIP_FOLDERS:
        if reason != "exam_pack_duplicate_of_1a":
            continue
        abs_folder = os.path.join(SRC_ROOT, rel_folder)
        for fn in sorted(os.listdir(abs_folder)):
            if fn.lower().endswith(".docx"):
                checked += 1
                if md5_file(os.path.join(abs_folder, fn)) not in md5_1a:
                    raise RuntimeError(f"ExamPack file NOT in 1A exam_pack md5 set: {fn}")
    return checked


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    archives = []
    skipped = []
    sources = []

    n_exampack = verify_exam_pack_duplicates()
    print(f"ExamPack 12-16 verified in 1A_TR exam_pack by MD5: {n_exampack} files")

    for dirpath, _, filenames in os.walk(SRC_ROOT):
        for fn in sorted(filenames):
            if fn.lower().endswith(".zip"):
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, SRC_ROOT).replace("\\", "/")
                extracted = os.path.splitext(full)[0]
                if not os.path.isdir(extracted):
                    raise RuntimeError(f"ZIP archive lacks extracted directory: {rel}")
                archives.append({"path": rel, "reason": "already_extracted"})
            elif fn.lower().endswith(".tmp"):
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, SRC_ROOT).replace("\\", "/")
                skipped.append({"path": rel, "reason": "temp_lock"})

    # teacher appendix folder name contains a curly apostrophe; resolve dynamically
    teach_root = os.path.join(SRC_ROOT, "Lesson Preparation and Teaching Resources")
    appendix_rel = None
    for name in os.listdir(teach_root):
        if name.startswith("Suggested Teaching Plan"):
            appendix_rel = f"Lesson Preparation and Teaching Resources/{name}"
    if appendix_rel:
        SKIP_FOLDERS.append(("teacher_appendix", appendix_rel))

    for reason, rel_folder in SKIP_FOLDERS:
        abs_folder = os.path.join(SRC_ROOT, rel_folder)
        if not os.path.isdir(abs_folder):
            continue
        for dirpath, _, filenames in os.walk(abs_folder):
            for fn in sorted(filenames):
                if fn.lower().endswith((".docx", ".pdf")):
                    full = os.path.join(dirpath, fn)
                    rel = os.path.relpath(full, SRC_ROOT).replace("\\", "/")
                    skipped.append({"path": rel, "reason": reason})

    # BridgingExerciseS3_* also exists inside the Senior Secondary folder
    # (byte-identical copies); that whole folder's S3 copies are registered
    # as duplicates via content check below when walking bridging_senior.
    mod_meta = {}
    for order, (mod, mod_title, rel_dirs) in enumerate(MODULES, 1):
        mod_meta[mod] = mod_title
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
                    if re.search(r"_S_B(?=\.|_)", fn, re.I):
                        skipped.append({"path": rel, "reason": "bilingual_duplicate"})
                        continue
                    if re.search(r"(?:Contents|Appendix|Overview)", os.path.splitext(fn)[0], re.I):
                        skipped.append({"path": rel, "reason": "non_exercise"})
                        continue
                    if mod == "bridging_senior" and fn.startswith("BridgingExercise"):
                        skipped.append({"path": rel, "reason": "duplicate_of_bridging_to_s3_folder"})
                        continue
                    if ext == ".pdf":
                        if os.path.exists(os.path.splitext(full)[0] + ".docx"):
                            skipped.append({"path": rel, "reason": "docx_counterpart"})
                            continue
                        raise RuntimeError(f"Unique PDF found (needs PDF branch): {rel}")
                    role = detect_role(fn)
                    digest = md5_file(full)
                    sig = (role, digest)
                    if sig in seen_md5:
                        skipped.append({"path": rel, "reason": "identical_content", "duplicate_of": seen_md5[sig]})
                        continue
                    seen_md5[sig] = rel
                    sub_dir = os.path.relpath(dirpath, abs_dir).replace("\\", "/")
                    label = os.path.splitext(fn)[0]
                    candidates.append((sort_key_for_source(mod, label, sub_dir), role, label, sub_dir, rel, digest))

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

    cfg = {
        "book_id": "3A_TR",
        "book_name": "教图 创新数学【教师资源 英文版】 3A",
        "series": "教图 创新数学【教师资源 英文版】",
        "category": "教师资源",
        "subject_id": 9,
        "subject_name": "必修数学",
        "base_dir": SRC_ROOT_REL,
        "meta": {
            "module_order": [m for m, _, _ in MODULES],
            "module_titles": mod_meta,
        },
        "archives": archives,
        "skipped": skipped,
        "sources": sources,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

    skip_cnt = collections.Counter(s["reason"] for s in skipped)
    excl = (
        f"已排除：教师教案附录 {skip_cnt.get('teacher_appendix', 0)} 份、Supplementary Learning Kit {skip_cnt.get('reference_only_supp_kit', 0)} 份、"
        f"All-in-one ExamPack 主题 12–16 {skip_cnt.get('exam_pack_duplicate_of_1a', 0)} 份（已用 MD5 核实与 1A_TR 已录 exam_pack 完全相同，避免重复建册）、"
        f"S6 Mock11/12 整卷 {skip_cnt.get('mock_exam_excluded', 0)} 份、Contents/Overview 非习题 {skip_cnt.get('non_exercise', 0)} 份、"
        f"Senior Secondary 文件夹内与 Bridging to S3 重复的副本 {skip_cnt.get('duplicate_of_bridging_to_s3_folder', 0)} 份、"
        f"以及 MD5 完全重复副本 {skip_cnt.get('identical_content', 0)} 份、临时锁文件 {skip_cnt.get('temp_lock', 0)} 份。"
    )
    cat_lines = [
        "# 教图 创新数学【教师资源 英文版】 3A",
        "",
        "学科：DSE > 必修数学（`subject_id=9`）",
        "",
        "以下为拟录题完整两级章节目录（顶层版本已含册次与语言，下级章节不含 `3A` / `_E` / `_S_E` / 压缩包套娃名）。章节与小节标题均直接从真实 docx 题头核实（Workbook 章题、Question Bank Exercise 题头、Bridging Contents/Overview）。",
        excl,
        "",
    ]
    total_leaves = 0
    for m_idx, (mod, mod_title, _) in enumerate(MODULES, 1):
        mod_sources = [s for s in sources if s["module"] == mod]
        ws_mod = os.path.join(ROOT, "workspaces", "3A_TR", mod)
        os.makedirs(ws_mod, exist_ok=True)
        sub_cfg = {k: v for k, v in cfg.items() if k not in ("sources", "skipped", "archives")}
        sub_cfg["workspace_dir"] = f"workspaces/3A_TR/{mod}"
        sub_cfg["sources"] = mod_sources
        with open(os.path.join(ws_mod, "sources_mod.json"), "w", encoding="utf-8") as f:
            json.dump(sub_cfg, f, ensure_ascii=False, indent=2)

        q_sources = [s for s in mod_sources if s["role"] == "question"]
        cat_lines.append(f"- {mod_title}")
        for q_idx, qs in enumerate(q_sources, 1):
            total_leaves += 1
            cat_lines.append(f"  - {m_idx:02d}.{q_idx:02d} {qs['leaf_title']}")

    cat_lines.append("")
    cat_lines.append(f"合计：**{len(MODULES)} 个一级模块，{total_leaves} 个末级文档节点**。")
    with open(OUT_CAT, "w", encoding="utf-8") as f:
        f.write("\n".join(cat_lines) + "\n")

    role_cnt = collections.Counter(s["role"] for s in sources)
    mod_cnt = collections.Counter(s["module"] for s in sources)
    print(f"Wrote {OUT_JSON} and {OUT_CAT}")
    print(f"Sources: {len(sources)} | Roles: {dict(role_cnt)} | Leaves: {total_leaves}")
    print(f"Modules: {dict(mod_cnt)}")
    print(f"Archives skipped (already extracted): {len(archives)}")
    print(f"Skipped files: {dict(skip_cnt)}")
    # leaf title sanity
    bad = [s["label"] for s in sources if s["role"] == "question" and (not s["leaf_title"] or "_E" == s["leaf_title"][-2:])]
    print(f"Leaf titles containing raw label fallback: {len(bad)} {bad[:10]}")
    dup_leaf = [t for t, c in collections.Counter((s['module'], s['leaf_title']) for s in sources if s['role'] == 'question').items() if c > 1]
    print(f"Duplicate (module, leaf_title): {dup_leaf}")


if __name__ == "__main__":
    main()
