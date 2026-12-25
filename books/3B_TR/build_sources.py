# -*- coding: utf-8 -*-
"""Inventory, deduplicate, and generate books/3B_TR/sources.json and CATALOG.md.

Adapted from books/2B_TR/build_sources.py for 3B (Ch06-11), extended with:
  - tsa_ws, bridging_senior, essential_ws, exam_pack, dse_mock modules
  - cross-module dedup: Bridging-to-Senior folder embeds byte-identical copies
    of all 24 Bridging-to-S3 files (skipped as duplicate_of_bridging_to_s3)
  - Windows MAX_PATH staging: 10 Essential Skills Coordinate Geometry files
    exceed 260 chars absolute path; staged copies under workspaces/3B_TR/_staged_src/
    are registered by absolute path (orig_path keeps the docs/ relative path)
  - Real section/chapter titles verified directly from .docx headers
    (QB Exercise headers, Workbook chapter banners, PrepWS headers,
     Bridging contents, Essential Skills subtitles)
"""
import collections
import hashlib
import json
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_ROOT_REL = "docs/教图 创新数学【教师资源 英文版】/教图 创新数学【教师资源 英文版】3B"
SRC_ROOT = os.path.join(ROOT, SRC_ROOT_REL)
OUT_DIR = os.path.join(ROOT, "books", "3B_TR")
OUT_JSON = os.path.join(OUT_DIR, "sources.json")
OUT_CAT = os.path.join(OUT_DIR, "CATALOG.md")
STAGE_DIR = os.path.join(ROOT, "workspaces", "3B_TR", "_staged_src")

MODULES = [
    ("wb", "01 Workbook", ["Lesson Preparation and Teaching Resources/Workbook"]),
    ("qb", "02 Question Bank", ["Assessment Resources/Question Bank S3"]),
    ("lesson_ws", "03 Lesson Worksheets", ["Lesson Preparation and Teaching Resources/Lesson Worksheets"]),
    ("further_practice", "04 Further Practice", ["Lesson Preparation and Teaching Resources/Further Practice"]),
    ("prep_ws", "05 Preparation Worksheets", ["Lesson Preparation and Teaching Resources/Preparation Worksheets"]),
    ("test_paper", "06 Test Paper", ["Assessment Resources/Test paper-S3"]),
    ("exam", "07 Exam", ["Assessment Resources/Second Term Exam", "Assessment Resources/Final Exam"]),
    ("dse_ws", "08 DSE Preparation Worksheets", ["Exam Preparation Resources/DSE Preparation Worksheets"]),
    ("tsa_ws", "09 TSA Preparation Worksheets", ["Exam Preparation Resources/TSA Preparation Worksheets"]),
    ("bridging_ex", "10 Exercises for Bridging to S3", ["Bridging Resources/Exercises for Bridging to S3"]),
    ("bridging_senior", "11 Exercises for Bridging to Senior Secondary", ["Bridging Resources/Exercises for Bridging to Senior Secondary"]),
    ("essential_ws", "12 Essential Skills Worksheets", ["Lesson Preparation and Teaching Resources/Essential Skills Worksheets"]),
    ("exam_pack", "13 All-in-one Exam Pack", ["Exam Preparation Resources/All-in-oneExamPack_E"]),
    ("dse_mock", "14 DSE Mock Exam", ["Exam Preparation Resources/DSE Mock Exam (S1 - S6)"]),
]

SKIP_FOLDERS = [
    ("teacher_appendix", "Lesson Preparation and Teaching Resources/Suggested Teaching Plan and Teacher’s Example"),
    ("reference_only_supp_kit", "Lesson Preparation and Teaching Resources/Supplementary Learning Kit"),
]

CH_TITLES = {
    "6": "Chapter 6 More about Factorization",
    "7": "Chapter 7 Irrational Numbers and Surds",
    "8": "Chapter 8 Trigonometry (2)",
    "9": "Chapter 9 Coordinate Geometry (2)",
    "10": "Chapter 10 Centres of a Triangle",
    "11": "Chapter 11 Measures of Central Tendency",
}

# Verified from QB `Exercise X.Y / <title>` headers (long titles lightly shortened to <=60 chars).
SEC_TITLES = {
    "6.0": "6.0 Concept Review",
    "6.1": "6.1 Factorization by Difference of Two Squares",
    "6.2": "6.2 Factorization by Perfect Square Identities",
    "6.3": "6.3 Factorization of x² + bx + c",
    "6.4": "6.4 Factorization of ax² + bx + c and ax² + bxy + cy²",
    "7.1": "7.1 Rational and Irrational Numbers",
    "7.2": "7.2 Properties of Quadratic Surds",
    "7.3": "7.3 Operations of Quadratic Surds",
    "8.0": "8.0 Concept Review",
    "8.1": "8.1 Gradient and Angle of Inclination",
    "8.2": "8.2 Angles of Elevation and Depression",
    "8.3": "8.3 Bearings",
    "8.4": "8.4 Further Applications of Trigonometry",
    "8.5": "8.5 Trigonometric Ratios of Some Special Angles",
    "8.6": "8.6 Finding Trig. Ratios by Right-angled Triangles",
    "8.7": "8.7 Trigonometric Identities (1)",
    "8.8": "8.8 Trigonometric Identities (2)",
    "9.0": "9.0 Concept Review",
    "9.1": "9.1 Distance between Two Points",
    "9.2": "9.2 Slope of a Straight Line",
    "9.3": "9.3 Parallel Lines and Perpendicular Lines",
    "9.4": "9.4 Points of Division",
    "9.5": "9.5 Using Coordinate Geometry for Simple Proofs",
    "10.0": "10.0 Concept Review",
    "10.1": "10.1 Special Lines in a Triangle",
    "10.2": "10.2 Centres of a Triangle",
    "10.3": "10.3 Coordinates of the Centres of a Triangle",
    "11.0": "11.0 Concept Review",
    "11.2": "11.2 Mean",
    "11.3": "11.3 Median",
    "11.4": "11.4 Mode and Modal Class",
    "11.5": "11.5 Uses and Abuses of Measures of Central Tendency",
    "11.6": "11.6 More about Measures of Central Tendency",
    "11.7": "11.7 Weighted Mean",
}

BRIDGING_S3_TITLES = {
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

BRIDGING_SENIOR_TITLES = {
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

ESSENTIAL_TOPIC_DISPLAY = {
    "AlgebraicFractions": "Algebraic Fractions",
    "ArithmeticOperations": "Arithmetic Operations",
    "CoordinateGeometryOfPointsAndLines": "Coordinate Geometry of Points and Lines",
    "DivisibilityTests": "Divisibility Tests",
    "Errors": "Errors",
    "FactorsAndMultiples": "Factors and Multiples",
    "FormulasAndSequences": "Formulas and Sequences",
    "Identities": "Identities",
    "LawsOfIntegralIndices": "Laws of Integral Indices",
    "LinearEquationsInOneUnknown": "Linear Equations in One Unknown",
    "LinearEquationsInTwoUnknowns": "Linear Equations in Two Unknowns",
    "Mensuration": "Mensuration",
    "NumericalEstimation": "Numerical Estimation",
    "Percentages": "Percentages",
    "PlaneGeometry": "Plane Geometry",
    "Polynomials": "Polynomials",
    "RatesRatiosAndProportions": "Rates, Ratios and Proportions",
    "SimpleAlgebraicExpressions": "Simple Algebraic Expressions",
    "StatisticalCharts": "Statistical Charts",
    "Surds": "Surds",
    "Trigonometry": "Trigonometry",
}
ESSENTIAL_TOPIC_ORDER = {slug: i for i, slug in enumerate(sorted(ESSENTIAL_TOPIC_DISPLAY))}

EP_TITLES = {
    "12": "12 Symmetry and Transformation",
    "13": "13 Coordinate Geometry",
    "14": "14 Trigonometry",
    "15": "15 Probability",
    "16": "16 Statistics",
}


def _long_path(p: str) -> str:
    ap = os.path.abspath(p)
    return ("\\\\?\\" + ap) if len(ap) > 250 else p


def md5_file(path: str) -> str:
    h = hashlib.md5()
    with open(_long_path(path), "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def detect_role(name: str) -> str:
    stem = os.path.splitext(name)[0]
    if re.search(r"(?:SolQAS|_Sol(?=_|$)|Solution|_T_E$)", stem, re.I):
        return "solution"
    if re.search(r"(?:_Answers?(?=_|$)|_Ans(?=_|$))", stem, re.I):
        return "answer"
    return "question"


def essential_parse(label: str):
    m = re.match(r"^KS3_ESWS_(.+?)(?:(\d+)|_Ans|_Sol)_E$", label)
    if not m:
        return None, None
    return m.group(1), (int(m.group(2)) if m.group(2) else None)


def clean_leaf_title(mod: str, label: str, sub_dir: str) -> str:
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
            return f"Chapter {int(m.group(1))} Integrated Corner"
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
        m = re.search(r"ChapterTest_3B_Ch0?(\d+)(_pre)?_", label, re.I)
        if m:
            suffix = " (Pre)" if m.group(2) else ""
            return f"Chapter Test {int(m.group(1))}{suffix}"
        m = re.search(r"SectionQuiz_3B_Ch0?(\d+)_(\d+\.\d+)_", label, re.I)
        if m:
            return f"Section Quiz {m.group(2)}"
    elif mod == "exam":
        if "On_SA" in label and "2023" in label:
            return "Second Term Exam (2023)"
        if "On_SA" in label:
            return "Second Term Exam"
        if "On_YA_P1" in label:
            return "Final Exam Paper 1"
        if "On_YA_P2" in label:
            return "Final Exam Paper 2"
    elif mod == "dse_ws":
        m = re.search(r"Ch0?(\d+)", label, re.I)
        if m:
            return f"Chapter {int(m.group(1))} DSE Preparation"
    elif mod == "tsa_ws":
        m = re.search(r"Ch0?(\d+)", label, re.I)
        if m:
            return CH_TITLES[m.group(1)]
    elif mod == "bridging_ex":
        m = re.search(r"_(\d{2})_", label)
        if m:
            return BRIDGING_S3_TITLES[m.group(1)]
    elif mod == "bridging_senior":
        m = re.search(r"_(\d{2})_", label)
        if m:
            return BRIDGING_SENIOR_TITLES[m.group(1)]
    elif mod == "essential_ws":
        slug, num = essential_parse(label)
        if slug and num:
            return f"{ESSENTIAL_TOPIC_DISPLAY[slug]} ({num})"
    elif mod == "exam_pack":
        m = re.match(r"^(\d{2})_", label)
        if m:
            return EP_TITLES[m.group(1)]
        m = re.match(r"^DSE(\d{4})_Paper(\d)_", label, re.I)
        if m:
            return f"DSE {m.group(1)} Paper {m.group(2)}"
    elif mod == "dse_mock":
        m = re.match(r"^S6_Mock(\d+)_Paper(\d)_", label, re.I)
        if m:
            year = {"11": " (2021)", "12": " (2022)"}.get(m.group(1), "")
            return f"Mock {m.group(1)} Paper {m.group(2)}{year}"
    return label


def sort_key_for_source(mod: str, label: str) -> tuple:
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
        m = re.search(r"ChapterTest_3B_Ch0?(\d+)(_pre)?_", label, re.I)
        if m:
            return (0, int(m.group(1)), 0 if m.group(2) else 1, 0, label)
        m = re.search(r"SectionQuiz_3B_Ch0?(\d+)_(\d+)\.(\d+)_", label, re.I)
        if m:
            return (1, int(m.group(1)), int(m.group(2)), int(m.group(3)), label)
    if mod == "exam":
        if "On_SA" in label and "2023" in label:
            return (0, 1, label)
        if "On_SA" in label:
            return (0, 0, label)
        if "On_YA_P1" in label:
            return (1, 0, label)
        return (2, 0, label)
    if mod in ("dse_ws", "tsa_ws"):
        m = re.search(r"Ch0?(\d+)", label, re.I)
        return (int(m.group(1)) if m else 99, label)
    if mod in ("bridging_ex", "bridging_senior"):
        m = re.search(r"_(\d{2})_", label)
        return (int(m.group(1)) if m else 99, label)
    if mod == "essential_ws":
        slug, num = essential_parse(label)
        return (ESSENTIAL_TOPIC_ORDER.get(slug, 99), num if num else 99, label)
    if mod == "exam_pack":
        m = re.match(r"^(\d{2})_", label)
        if m:
            return (0, int(m.group(1)), 0, label)
        m = re.match(r"^DSE(\d{4})_Paper(\d)_", label, re.I)
        if m:
            return (1, int(m.group(1)), int(m.group(2)), label)
    if mod == "dse_mock":
        m = re.match(r"^S6_Mock(\d+)_Paper(\d)_", label, re.I)
        if m:
            return (int(m.group(1)), int(m.group(2)), label)
    return (99, label)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    archives = []
    skipped = []
    sources = []

    for dirpath, _, filenames in os.walk(SRC_ROOT):
        for fn in sorted(filenames):
            if fn.lower().endswith(".zip"):
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, SRC_ROOT).replace("\\", "/")
                extracted = os.path.splitext(full)[0]
                if not os.path.isdir(extracted):
                    raise RuntimeError(f"ZIP archive lacks extracted directory: {rel}")
                archives.append({"path": rel, "reason": "already_extracted"})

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

    mod_meta = {}
    bridging_ex_digests = {}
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
                    label0 = os.path.splitext(fn)[0]
                    if re.search(r"(?:Contents|Appendix|Overview)", label0, re.I):
                        skipped.append({"path": rel, "reason": "non_exercise"})
                        continue
                    if ext == ".pdf":
                        if os.path.exists(os.path.splitext(full)[0] + ".docx"):
                            skipped.append({"path": rel, "reason": "docx_counterpart"})
                            continue
                        raise RuntimeError(f"Unique PDF found (needs PDF branch): {rel}")
                    role = detect_role(fn)
                    digest = md5_file(full)
                    if mod == "bridging_senior" and digest in bridging_ex_digests:
                        skipped.append({"path": rel, "reason": "duplicate_of_bridging_to_s3",
                                        "duplicate_of": bridging_ex_digests[digest]})
                        continue
                    sig = (role, digest)
                    if sig in seen_md5:
                        skipped.append({"path": rel, "reason": "identical_content", "duplicate_of": seen_md5[sig]})
                        continue
                    seen_md5[sig] = rel
                    if mod == "bridging_ex":
                        bridging_ex_digests[digest] = rel
                    sub_dir = os.path.relpath(dirpath, abs_dir).replace("\\", "/")
                    label = label0
                    candidates.append((sort_key_for_source(mod, label), role, label, sub_dir, rel, digest, full))

        candidates.sort(key=lambda x: (x[0], {"question": 0, "answer": 1, "solution": 2}[x[1]], x[2]))
        for idx, (_, role, label, sub_dir, rel, digest, full) in enumerate(candidates, 1):
            safe = re.sub(r"[^A-Za-z0-9_]+", "_", label)
            key = f"{mod}_{idx:03d}_{safe}"
            entry_path = rel
            entry = {
                "key": key,
                "module": mod,
                "module_title": mod_title,
                "sub_dir": sub_dir,
                "role": role,
                "chapter": mod,
                "label": label,
                "leaf_title": clean_leaf_title(mod, label, sub_dir) if role == "question" else None,
                "path": entry_path,
                "md5": digest,
            }
            if len(os.path.abspath(full)) > 250:
                os.makedirs(STAGE_DIR, exist_ok=True)
                staged = os.path.join(STAGE_DIR, f"{key}.docx")
                if not os.path.exists(staged):
                    shutil.copy2(_long_path(full), staged)
                if md5_file(staged) != digest:
                    raise RuntimeError(f"Staged copy MD5 mismatch: {key}")
                entry["path"] = staged.replace("\\", "/")
                entry["orig_path"] = rel
                entry["staged_long_path"] = True
            sources.append(entry)

    # Sanity: leaf titles must be clean and <= 60 chars (node prefix added later by builder)
    long_leaves = [(s["key"], s["leaf_title"]) for s in sources if s["leaf_title"] and len(s["leaf_title"]) > 60]
    dirty_leaves = [(s["key"], s["leaf_title"]) for s in sources if s["leaf_title"] and re.search(r"\b3B\b|_S_E|_E\b|SolQAS", s["leaf_title"])]
    if long_leaves:
        print("WARNING long leaves (>60):", long_leaves)
    if dirty_leaves:
        print("WARNING dirty leaves:", dirty_leaves)

    cfg = {
        "book_id": "3B_TR",
        "book_name": "教图 创新数学【教师资源 英文版】 3B",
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

    cat_lines = [
        "# 教图 创新数学【教师资源 英文版】 3B",
        "",
        "学科：DSE > 必修数学（`subject_id=9`）",
        "",
        "以下为拟录题完整两级章节目录（顶层版本已含册次与语言，下级章节不含 `3B` / `_E` / `_S_E` / 压缩包套娃名）。",
        "已排除：`Suggested Teaching Plan and Teacher’s Example`（教师教案附录 12 份）、`Supplementary Learning Kit`（知识提示资料 35 份，无独立题目）、`Contents`/`Overview` 目录页、Bridging to Senior Secondary 文件夹内与 Bridging to S3 字节完全相同的重复副本（23 份，另有 Contents 重复 1 份）、MD5 完全重复副本（Workbook Answers 6 份）及 Word 临时锁文件（`~$*` 8 份）。",
        "注：Essential Skills Worksheet 中 Coordinate Geometry of Points and Lines 的 10 份原文件绝对路径超过 Windows 260 字符上限，已暂存 MD5 一致的副本至 `workspaces/3B_TR/_staged_src/`（`orig_path` 保留原始 `docs/` 相对路径）。",
        "",
    ]
    total_leaves = 0
    for m_idx, (mod, mod_title, _) in enumerate(MODULES, 1):
        mod_sources = [s for s in sources if s["module"] == mod]
        ws_mod = os.path.join(ROOT, "workspaces", "3B_TR", mod)
        os.makedirs(ws_mod, exist_ok=True)
        sub_cfg = {k: v for k, v in cfg.items() if k not in ("sources", "skipped", "archives")}
        sub_cfg["workspace_dir"] = f"workspaces/3B_TR/{mod}"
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
    skip_cnt = collections.Counter(s["reason"] for s in skipped)
    print(f"Wrote {OUT_JSON} and {OUT_CAT}")
    print(f"Sources: {len(sources)} | Roles: {dict(role_cnt)} | Leaves: {total_leaves}")
    print(f"Modules: {dict(mod_cnt)}")
    print(f"Archives skipped (already extracted): {len(archives)}")
    print(f"Skipped files: {dict(skip_cnt)}")
    staged = [s["key"] for s in sources if s.get("staged_long_path")]
    print(f"Staged long-path copies: {len(staged)} {staged[:3]}")


if __name__ == "__main__":
    main()
