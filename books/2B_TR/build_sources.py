# -*- coding: utf-8 -*-
"""Inventory, deduplicate, and generate books/2B_TR/sources.json and CATALOG.md."""
import collections
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_ROOT_REL = "docs/教图 创新数学【教师资源 英文版】/教图 创新数学【教师资源 英文版】2B"
SRC_ROOT = os.path.join(ROOT, SRC_ROOT_REL)
OUT_DIR = os.path.join(ROOT, "books", "2B_TR")
OUT_JSON = os.path.join(OUT_DIR, "sources.json")
OUT_CAT = os.path.join(OUT_DIR, "CATALOG.md")

MODULES = [
    ("wb", "01 Workbook", ["Lesson Preparation and Teaching Resources/Workbook"]),
    ("qb", "02 Question Bank", ["Assessment Resources/Question Bank S2"]),
    ("lesson_ws", "03 Lesson Worksheets", ["Lesson Preparation and Teaching Resources/Lesson Worksheets"]),
    ("further_practice", "04 Further Practice", ["Lesson Preparation and Teaching Resources/Further Practice"]),
    ("prep_ws", "05 Preparation Worksheets", ["Lesson Preparation and Teaching Resources/Preparation Worksheets"]),
    ("test_paper", "06 Test Paper", ["Assessment Resources/Test paper-S2"]),
    ("exam", "07 Exam", ["Assessment Resources/Second Term Exam", "Assessment Resources/Final Exam"]),
    ("dse_ws", "08 DSE Preparation Worksheets", ["Exam Preparation Resources/DSE Preparation Worksheets"]),
    ("bridging_ex", "09 Exercises for Bridging to S2", ["Bridging Resources/Exercises for Bridging to S2"]),
]

SKIP_FOLDERS = [
    ("teacher_appendix", "Lesson Preparation and Teaching Resources/Suggested Teaching Plan and Teacher’s Example"),
    ("reference_only_supp_kit", "Lesson Preparation and Teaching Resources/Supplementary Learning Kit"),
]

CH_TITLES = {
    "7": "Chapter 7 Similar Triangles",
    "8": "Chapter 8 Laws of Integral Indices",
    "9": "Chapter 9 Triangles and Polygons",
    "10": "Chapter 10 Trigonometry (1)",
    "11": "Chapter 11 Area and Volume (2)",
    "12": "Chapter 12 Statistical Charts (2)",
}

SEC_TITLES = {
    "7.0": "7.0 Concept Review",
    "7.1": "7.1 Concept of Similar Triangles",
    "7.2": "7.2 Conditions for Similar Triangles",
    "7.3": "7.3 More about Similar Triangles",
    "7.4": "7.4 Similar Plane Figures",
    "8.0": "8.0 Concept Review",
    "8.1": "8.1 Zero Index and Negative Integral Indices",
    "8.2": "8.2 Scientific Notation",
    "8.3": "8.3 Denary System and Binary System",
    "9.0": "9.0 Concept Review",
    "9.1": "9.1 Special Triangles",
    "9.2": "9.2 Proofs Related to Special Triangles",
    "9.3": "9.3 Sum of Interior Angles of a Polygon",
    "9.4": "9.4 Sum of Exterior Angles of a Polygon",
    "9.6": "9.6 Geometric Constructions",
    "10.0": "10.0 Concept Review",
    "10.1": "10.1 Introduction to Trigonometric Ratios",
    "10.2": "10.2 Sine Ratio",
    "10.3": "10.3 Cosine Ratio",
    "10.4": "10.4 Tangent Ratio",
    "10.5": "10.5 Simple Applications of Trigonometry",
    "11.1": "11.1 Circumferences and Arc Lengths",
    "11.2": "11.2 Areas of Circles and Sectors",
    "11.3": "11.3 Volumes and Total Surface Areas of Cylinders",
    "12.0": "12.0 Concept Review",
    "12.1": "12.1 Frequency Polygons and Frequency Curves",
    "12.2": "12.2 Cumulative Frequency Polygons and Curves",
    "12.3": "12.3 Uses and Abuses of Statistical Charts",
}

BRIDGING_TITLES = {
    "01": "01 Algebraic Expressions",
    "02": "02 Linear Equations in One Unknown",
    "03": "03 Polynomials",
    "04": "04 Area and Volume (1)",
    "05": "05 Numerical Estimation",
    "06": "06 Coordinate Geometry (1)",
    "07": "07 Percentages (1)",
    "08": "08 Identities",
    "09": "09 Angles and Parallel Lines",
    "10": "10 Statistical Charts (1)",
}


def md5_file(path: str) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def detect_role(name: str) -> str:
    stem = os.path.splitext(name)[0]
    if re.search(r"(?:SolQAS|_Sol(?=_|$)|Solution)", stem, re.I):
        return "solution"
    if re.search(r"(?:_Answers(?=_|$)|_Ans(?=_|$))", stem, re.I):
        return "answer"
    return "question"


def clean_leaf_title(mod: str, label: str, sub_dir: str) -> str:
    """Return a clean, publication-grade leaf name without 2B/_E/_S_E/folder junk."""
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
        m = re.search(r"ChapterTest_2B_Ch0?(\d+)(_pre)?_", label, re.I)
        if m:
            suffix = " (Pre)" if m.group(2) else ""
            return f"Chapter Test {int(m.group(1))}{suffix}"
        m = re.search(r"SectionQuiz_2B_Ch0?(\d+)_(\d+\.\d+)_", label, re.I)
        if m:
            return f"Section Quiz {m.group(2)}"
    elif mod == "exam":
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
    elif mod == "bridging_ex":
        m = re.search(r"_(\d{2})_", label)
        if m:
            return BRIDGING_TITLES[m.group(1)]
    return label


def sort_key_for_source(mod: str, label: str) -> tuple:
    """Stable publication sort order inside each module."""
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
        m = re.search(r"ChapterTest_2B_Ch0?(\d+)(_pre)?_", label, re.I)
        if m:
            return (0, int(m.group(1)), 0 if m.group(2) else 1, 0, label)
        m = re.search(r"SectionQuiz_2B_Ch0?(\d+)_(\d+)\.(\d+)_", label, re.I)
        if m:
            return (1, int(m.group(1)), int(m.group(2)), int(m.group(3)), label)
    if mod == "exam":
        if "On_SA" in label:
            return (0, label)
        if "On_YA_P1" in label:
            return (1, label)
        return (2, label)
    if mod == "dse_ws":
        m = re.search(r"Ch0?(\d+)", label, re.I)
        return (int(m.group(1)) if m else 99, label)
    if mod == "bridging_ex":
        m = re.search(r"_(\d{2})_", label)
        return (int(m.group(1)) if m else 99, label)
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
                    if re.search(r"(?:Contents|Appendix)", os.path.splitext(fn)[0], re.I):
                        skipped.append({"path": rel, "reason": "non_exercise"})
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
                    candidates.append((sort_key_for_source(mod, label), role, label, sub_dir, rel, digest))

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
        "book_id": "2B_TR",
        "book_name": "教图 创新数学【教师资源 英文版】 2B",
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

    # Also emit per-module manifests under workspaces/2B_TR/<mod>/sources_mod.json
    # and build CATALOG.md for explicit user review.
    cat_lines = [
        "# 教图 创新数学【教师资源 英文版】 2B",
        "",
        "学科：DSE > 必修数学（`subject_id=9`）",
        "",
        "以下为拟录题完整两级章节目录（顶层版本已含册次与语言，下级章节不含 `2B` / `_E` / `_S_E` / 压缩包套娃名）。",
        "已排除：`Suggested Teaching Plan and Teacher’s Example`（教师教案附录 12 份）、`Supplementary Learning Kit`（知识提示资料 30 份）、`BridgingExerciseS2_Contents_E.docx`（目录页 1 份）、以及 MD5 完全重复副本（Workbook 答案重复 6 份、Further Practice Ch8 重复 3 份、Lesson Worksheets Ch8 Basic 重复 6 份）。",
        "",
    ]
    total_leaves = 0
    for m_idx, (mod, mod_title, _) in enumerate(MODULES, 1):
        mod_sources = [s for s in sources if s["module"] == mod]
        ws_mod = os.path.join(ROOT, "workspaces", "2B_TR", mod)
        os.makedirs(ws_mod, exist_ok=True)
        sub_cfg = {k: v for k, v in cfg.items() if k not in ("sources", "skipped", "archives")}
        sub_cfg["workspace_dir"] = f"workspaces/2B_TR/{mod}"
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


if __name__ == "__main__":
    main()
