# -*- coding: utf-8 -*-
"""Inventory, deduplicate, and generate books/1B_TR/sources.json."""
import collections
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_ROOT_REL = r"docs/教图 创新数学【教师资源 英文版】/教图 创新数学【教师资源 英文版】1B"
SRC_ROOT = os.path.join(ROOT, SRC_ROOT_REL)
OUT = os.path.join(ROOT, "books", "1B_TR", "sources.json")

MODULES = [
    ("wb", "01 Workbook", ["Workbook"]),
    ("qb", "02 Question Bank", ["Question Bank-题库（创新数学 Inspiring）"]),
    ("lesson_ws", "03 Lesson Worksheets", ["Lesson Worksheets配套作业纸"]),
    ("further_practice", "04 Further Practice", ["Further Practice额外练习-基础+强化"]),
    ("prep_ws", "05 Preparation Worksheets", ["Preparation Worksheets"]),
    ("test_paper", "06 Test Paper", ["Test paper-S1-达标卷01"]),
    ("exam", "07 Exam", ["Second Term Exam", "Exam"]),
    ("tsa_ws", "08 TSA Preparation Worksheets", ["TSA Preparation Worksheets"]),
    ("dse_ws", "09 DSE Preparation Worksheets", ["DSE Preparation Worksheets"]),
    ("bridging_ex", "10 Exercises for Bridging to S1", ["Exercises for Bridging to S1"]),
    ("bridging_course", "11 Mathematics Bridging Course (P6 to S1)", ["Mathematics Bridging Course for P6 to S1"]),
    ("exam_pack", "12 All-in-one Exam Pack", ["All-in-oneExamPack_E"]),
]

CH_TITLES = {
    "7": "Chapter 7 Numerical Estimation",
    "8": "Chapter 8 Coordinate Geometry (1)",
    "9": "Chapter 9 Percentages (1)",
    "10": "Chapter 10 Identities",
    "11": "Chapter 11 Angles and Parallel Lines",
    "12": "Chapter 12 Statistical Charts (1)",
}

SEC_TITLES = {
    "7.1": "7.1 Place Values and Approximate Values",
    "7.2": "7.2 Significant Figures",
    "7.3": "7.3 Estimation in Daily Life",
    "8.1": "8.1 Rectangular Coordinate System",
    "8.2": "8.2 Distance between Two Points",
    "8.3": "8.3 Areas of Plane Figures",
    "8.4": "8.4 Transformations",
    "9.0": "9.0 Concept Review",
    "9.1": "9.1 Simple Applications of Percentages",
    "9.2": "9.2 Percentage Change",
    "9.3": "9.3 Profit and Loss",
    "9.4": "9.4 Discount",
    "10.0": "10.0 Concept Review",
    "10.1": "10.1 Meaning of Identities",
    "10.2": "10.2 Difference of Two Squares",
    "10.3": "10.3 Perfect Square",
    "11.1": "11.1 Angles Related to Intersecting Lines",
    "11.2": "11.2 Parallel Lines",
    "11.3": "11.3 Angles Related to Parallel Lines",
    "11.4": "11.4 Angles Related to Triangles",
    "11.5": "11.5 Introduction to Geometric Proofs",
    "12.0": "12.0 Concept Review",
    "12.1": "12.1 Organization of Data",
    "12.2": "12.2 Stem-and-leaf Diagrams",
    "12.3": "12.3 Histograms",
    "12.4": "12.4 Combination Charts",
}

EXAM_PACK_TITLES = {
    "01": "01 Percentages",
    "02": "02 Rate, Ratio and Variations",
    "03": "03 Estimation, Approximation and Error",
    "04": "04 Polynomials",
    "05": "05 Formulas and Sequences",
    "06": "06 Equations",
    "07": "07 Functions and Graphs",
    "09": "09 Inequalities and Linear Programming",
    "10": "10 Mensuration",
    "11": "11 Geometry",
    "12": "12 Symmetry and Transformation",
    "13": "13 Coordinate Geometry",
    "14": "14 Trigonometry",
    "15": "15 Probability",
    "16": "16 Statistics",
}

BRIDGING_TITLES = {
    "01": "01 Numbers and Arithmetic Operations",
    "02": "02 Basic Algebra",
    "03": "03 Approximate Value",
    "04": "04 Simple Percentage",
    "05": "05 Basic Geometry",
    "06": "06 Perimeter, Area, Volume and Speed",
    "07": "07 Simple Statistical Chart",
}


def md5_10(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()[:10]


def role_of(name: str) -> str:
    if "_Sol" in name or "SolQAS" in name or "Solution" in name:
        return "solution"
    if "Answers" in name or "_Ans" in name:
        return "answer"
    return "question"


def safe_name(name: str) -> str:
    return re.sub(r"[^0-9A-Za-z_]+", "_", os.path.splitext(name)[0]).strip("_")[:70]


def main():
    sources, skipped = [], []
    for key, title, subs in MODULES:
        seen = {}
        for sub in subs:
            mdir = os.path.join(SRC_ROOT, sub)
            if not os.path.isdir(mdir):
                print("MISSING DIR:", mdir)
                continue
            for dp, ds, fs in os.walk(mdir):
                ds.sort()
                for f in sorted(fs):
                    if not f.lower().endswith(".docx"):
                        continue
                    if f.startswith("~$") or f.startswith(".~"):
                        skipped.append({"module": key, "file": f, "reason": "temp_lock"})
                        continue
                    if "_S_B" in f:
                        skipped.append({"module": key, "file": f, "reason": "bilingual_S_B"})
                        continue
                    if "Contents" in f:
                        skipped.append({"module": key, "file": f, "reason": "toc"})
                        continue
                    if "Appendix" in f:
                        skipped.append({"module": key, "file": f, "reason": "appendix"})
                        continue
                    rel_from_mod = os.path.relpath(os.path.join(dp, f), mdir).replace("\\", "/")
                    dname = os.path.dirname(rel_from_mod)
                    sub_dir = f"{sub}/{dname}" if dname and dname != "." else sub
                    rel_from_root = f"{sub}/{rel_from_mod}"
                    fp = os.path.join(SRC_ROOT, rel_from_root)
                    role = role_of(f)
                    h = md5_10(fp)
                    sig = (key, h, role)
                    if sig in seen:
                        skipped.append({"module": key, "file": rel_from_root, "reason": f"dup_md5_of:{seen[sig]}"})
                        continue
                    seen[sig] = rel_from_root
                    sources.append({
                        "key": "",
                        "module": key,
                        "module_title": title,
                        "sub_dir": sub_dir,
                        "role": role,
                        "chapter": key,
                        "label": os.path.splitext(f)[0],
                        "path": rel_from_root,
                        "md5": h,
                        "size": os.path.getsize(fp),
                    })

    mod_counts = collections.Counter()
    for s in sources:
        mod_counts[s["module"]] += 1
        s["key"] = f"{s['module']}_{mod_counts[s['module']]:03d}_{safe_name(s['label'])}"

    doc = {
        "book_id": "1B_TR",
        "book_name": "教图 创新数学【教师资源 英文版】 1B",
        "series": "教图 创新数学【教师资源 英文版】",
        "category": "教师资源",
        "subject_id": 9,
        "subject_name": "必修数学",
        "base_dir": SRC_ROOT_REL,
        "meta": {
            "module_order": [k for k, _, _ in MODULES],
            "module_titles": {k: t for k, t, _ in MODULES},
            "chapter_titles": CH_TITLES,
            "section_titles": SEC_TITLES,
            "exam_pack_titles": EXAM_PACK_TITLES,
            "bridging_titles": BRIDGING_TITLES,
        },
        "skipped": skipped,
        "sources": sources,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)

    print("TOTAL sources:", len(sources))
    for k, _, _ in MODULES:
        cnt = sum(1 for s in sources if s["module"] == k)
        rcnt = dict(collections.Counter(s["role"] for s in sources if s["module"] == k))
        print(f"  {k:16s}: {cnt:3d} {rcnt}")
    print("SKIPPED:", len(skipped), dict(collections.Counter(s["reason"].split(":")[0] for s in skipped)))
    for s in skipped:
        print(f"  SKIP [{s['module']}] {s['reason']}: {s['file']}")


if __name__ == "__main__":
    main()
