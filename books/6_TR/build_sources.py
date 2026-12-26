# -*- coding: utf-8 -*-
"""Inventory, deduplicate, and generate books/6_TR/sources.json and CATALOG.md.

Source: Pearson HKDSE Mathematics in Action (3E) teacher resources, folder "...英文版】6".

DOCX modules (entered through Word COM -> docx_extract -> parse):
  01 Continuous Assessment Kit      (Book 6A chapter quizzes + tests)
  02 Exam Focus Plus                (Book 6A chapters 1-3)
  03 Additional Revision Exercises  (Book 6A chapters 1, 3, 4)
  04 Basic and Enhanced Worksheets  (Book 6A chapters 1-4)
  05 Lesson Worksheets              (TE edition + Ans only)
  06 Remedial Worksheets            (TE edition only; includes unique TE sheets from 重复文件)
  07 Getting Pass Tutorial for DSE  (tutorials, quizzes, mini papers)
  08 Star Lesson for DSE            (lessons, quizzes)
  09 Training Pack for HKDSE Questions (Explain Your Answer)
  10 Mock Papers                    (2019-2026 DOCX sets)

Pending (recorded under "pending", NOT dropped):
  PDF-only sources (PDF branch), legacy .doc sources (2012-2018 mock papers),
  folder 28 chapter practice PDFs, folder 29 past-paper PDFs, informational PDFs.

Excluded (recorded under "skipped"):
  PDF counterparts of .docx, extracted .zip archives, LessonWS student/Guided
  editions (TE is the superset), Remedial student (SE / no-TE) editions,
  重复文件 copies that are byte-identical to files elsewhere, temp lock files.
"""
import collections
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_ROOT_REL = "docs/培生 高中數學與生活【教师资源 英文版】/培生 高中數學與生活【教师资源 英文版】6"
SRC_ROOT = os.path.join(ROOT, SRC_ROOT_REL)
BOOK_ID = "6_TR"
BOOK_NAME = "培生 高中數學與生活【教师资源 英文版】 6"
OUT_DIR = os.path.join(ROOT, "books", BOOK_ID)
OUT_JSON = os.path.join(OUT_DIR, "sources.json")
OUT_CAT = os.path.join(OUT_DIR, "CATALOG.md")

MODULES = [
    ("cont_assess", "01 Continuous Assessment Kit", "12-"),
    ("exam_focus", "02 Exam Focus Plus", "16-"),
    ("add_rev", "03 Additional Revision Exercises", "23-"),
    ("basic_enhanced", "04 Basic and Enhanced Worksheets", "24-"),
    ("lesson_ws", "05 Lesson Worksheets", "25-"),
    ("remedial", "06 Remedial Worksheets", "26-"),
    ("getting_pass", "07 Getting Pass Tutorial for DSE", "17-"),
    ("star_lesson", "08 Star Lesson for DSE", "21-"),
    ("training_pack", "09 Training Pack for HKDSE Questions", "22-"),
    ("mock_paper", "10 Mock Papers", "20-"),
]
PENDING_PREFIX = {"28-": "chapter_practice_pdf", "29-": "past_paper_pdf"}
DUP_FOLDER = "重复文件"
MOD_TITLES = {m: t for m, t, _ in MODULES}
PDF_INDEX = collections.defaultdict(list)
INFO_PDF_STEMS = {
    "Answer Sheet", "Answer_sheet",
    "Changes-starting-from-2026-HKDSE-Examination",
    "HKDSE-2026-Mock-Paper-Set-1-to-10-Question-Distribution_e",
}

# Verified from 6A docx headers (Exam Focus Plus "6A Chapter N", Test titles,
# Add_Rev "Book 6A Ch 4 ...", Section Quiz / Worksheet title lines).
CH_TITLES = {
    1: "Arithmetic and Geometric Sequences",
    2: "Summation of Arithmetic and Geometric Sequences",
    3: "More about Graphs of Functions",
    4: "Uses and Abuses of Statistics",
}
SEC_TITLES = {
    "1.1": "Review on Sequences",
    "1.2": "Arithmetic Sequences",
    "1.3": "Geometric Sequences",
    "1.4": "Problems Involving Arithmetic and Geometric Sequences",
    "2.3A": "Sum of the First n Terms of a Geometric Sequence",
    "2.3B": "Sum to Infinity of a Geometric Sequence",
    "2.4": "Applications of the Summation of Arithmetic and Geometric Sequences",
    "3.1": "Graphs of Some Functions",
    "3.2": "Solving Equations Using the Graphical Method",
    "3.3": "Solving Inequalities Using the Graphical Method",
    "3.4": "Transformations of Functions",
    "4.3": "Data Collection Methods and Questionnaire Design",
    "4.4": "Abuses of Statistics and Assessment of Statistical Investigations",
}
COMBINED_TITLES = {
    "2.1&2.2": "Summation of a Sequence",
    "4.1&4.2": "Uses of Statistics & Sampling Methods",
}

# Verified from Getting Pass "Tutorial N <title>" and Star Lesson "Lesson N <title>" headers.
REMEDIAL_TITLES = {
    24: "Laws of Integral Indices (I)", 25: "Laws of Integral Indices (II)",
    26: "Laws of Integral Indices (III)", 27: "Zero and Negative Integral Indices",
    62: "Introduction to Coordinates (IV)", 105: "Values of Functions",
    106: "Graphs of Quadratic Functions", 116: "Exponential Equations",
    137: "Arithmetic Sequences", 138: "Geometric Sequences",
    139: "Summation of Arithmetic Sequences", 140: "Summation of Geometric Sequences (I)",
    141: "Summation of Geometric Sequences (II)",
    142: "Solving the Equation f(x)=k Using the Graph of y=f(x)",
    143: "Solving the Inequalities Using the Graph of y=f(x)",
    144: "Transformations of Functions", 149: "Features of Straight Lines",
    198: "Uses and Abuses of Statistics",
}
GP_TITLES = {
    1: "Laws of Integral Indices", 2: "Polynomials, Identities and Factorization",
    3: "Algebraic Fractions and Formulas", 4: "Percentages", 5: "Errors and Estimations",
    6: "Coordinate Geometry", 7: "Linear Equations in Two Unknowns", 8: "Plane Geometry",
    9: "Basic Probability and Statistics", 10: "Mensuration", 11: "Linear Inequalities",
    12: "More about Polynomials", 13: "Rate, Ratio and Variation",
    14: "Quadratic Equations and Quadratic Functions", 15: "Basic Properties of Circles",
}
SL_TITLES = {
    1: "Quadratic Equations and Quadratic Functions", 2: "Exponential and Logarithmic Functions",
    3: "Tangents to Circles", 4: "Linear Programming", 5: "Trigonometry and its Applications",
    6: "Coordinate Geometry", 7: "Measures of Dispersion",
    8: "Permutation, Combination and More about Probability",
    9: "Arithmetic and Geometric Sequences & Summation",
    10: "More about Graphs of Functions",
}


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


def rel_of(full: str) -> str:
    return os.path.relpath(full, SRC_ROOT).replace("\\", "/")


def ch_of(label: str):
    m = re.search(r"6A0([1-4])", label)
    return int(m.group(1)) if m else None


def codes_of(ch: int, token: str) -> str:
    """Map a worksheet/quiz token (e.g. '1&2', '3A', '01_02', '03_04') to section codes."""
    out = []
    for n, letter in re.findall(r"(\d{1,2})([AB]?)", token):
        out.append(f"{ch}.{int(n)}{letter}")
    return "&".join(out)


def title_of(code: str):
    if code in SEC_TITLES:
        return SEC_TITLES[code]
    if code in COMBINED_TITLES:
        return COMBINED_TITLES[code]
    return None


def fit(base: str, title: str | None) -> str:
    if not title:
        return base
    cand = f"{base} {title}"
    return cand if len(cand) <= 60 else base


def strip_suffix_e(token: str) -> str:
    return re.sub(r"_?e$", "", token)


def classify(mod: str, label: str, sub_dir: str):
    """Return (role, pair_key, leaf_title) or ('exclude:<reason>', '', None)."""
    if mod == "cont_assess":
        ch = ch_of(label)
        pair = re.sub(r"_Marking$", "", label)
        if label.endswith("_Marking"):
            return "solution", pair, None
        m = re.search(r"Section (.+?) Quiz", label)
        if m:
            code = codes_of(ch, m.group(1).strip())
            return "question", pair, fit(f"Section Quiz {code}", title_of(code))
        if "_Test" in label:
            return "question", pair, f"Chapter {ch} Test"
        return "exclude:cont_unknown", "", None

    if mod == "exam_focus":
        ch = ch_of(label)
        pair = f"6A0{ch}"
        if "_FullSol_" in label:
            return "solution", pair, None
        return "question", pair, f"Chapter {ch} {CH_TITLES[ch]}"

    if mod == "add_rev":
        ch = ch_of(label)
        pair = f"6A0{ch}"
        if label.endswith("_Ans_e"):
            return "answer", pair, None
        if label.endswith("_Sol_e"):
            return "solution", pair, None
        return "question", pair, f"Chapter {ch} {CH_TITLES[ch]}"

    if mod == "basic_enhanced":
        tier = "Enhanced" if "EnhancedWS" in label else "Basic"
        ch = ch_of(label)
        pair = f"{tier}_6A0{ch}"
        if label.endswith("_Ans_e"):
            return "answer", pair, None
        if label.endswith("_Sol_e"):
            return "solution", pair, None
        token = strip_suffix_e(label.split(f"6A0{ch}_", 1)[1])
        code = codes_of(ch, token)
        return "question", pair, fit(f"{tier} · {code}", title_of(code))

    if mod == "lesson_ws":
        ch = ch_of(label)
        if "[Guided]" in label or "[Guide]" in label:
            return "exclude:lesson_guided_duplicate", "", None
        if label.endswith("_Ans_e"):
            return "answer", f"6A0{ch}", None
        if label.endswith("_TE"):
            token = strip_suffix_e(label.split(f"6A0{ch}_", 1)[1][: -len("_TE")])
            code = codes_of(ch, token)
            return "question", f"6A0{ch}_{code}", fit(f"Worksheet {code}", title_of(code))
        return "exclude:lesson_student_duplicate", "", None

    if mod == "remedial":
        m = re.match(r"(?:KS4|RemedialWS)_(\d+)_(.+?)(?:_TE|_SE)?_e", label)
        if not m:
            return "exclude:remedial_unknown", "", None
        num = int(m.group(1))
        if "_TE" not in label:
            return "exclude:remedial_student_duplicate", "", None
        topic = REMEDIAL_TITLES.get(num) or re.sub(r"\s+NF$", "", m.group(2).replace("-", " "))
        return "question", f"R{num:03d}", f"{num} {topic}"

    if mod == "getting_pass":
        if label.startswith("MiniDSE"):
            m = re.match(r"MiniDSE-Paper-(\d)-Set-(\d)(-Full-Solutions)?$", label)
            if m:
                paper, sset = int(m.group(1)), int(m.group(2))
                if m.group(3):
                    return "solution", f"MINI{sset}_P{paper}", None
                return "question", f"MINI{sset}_P{paper}", f"Mini DSE Set {sset} Paper {paper}"
            m2 = re.match(r"MiniDSE-Set-(\d)-Answers$", label)
            if m2:
                return "answer", f"MINI{int(m2.group(1))}_ANS", None
            return "exclude:minidse_unknown", "", None
        m = re.match(r"Getting_Pass_Tutorial_(?:(Quiz|Answers)_)?(\d+)(?:-\d+)?(?:_(Full[-_]Solutions))?$", label)
        if not m:
            return "exclude:getting_pass_unknown", "", None
        kind, n, full = m.group(1), int(m.group(2)), m.group(3)
        title = GP_TITLES.get(n)
        if kind == "Answers":
            return "answer", f"GP{n:02d}_T", None
        if kind == "Quiz":
            if full:
                return "solution", f"GP{n:02d}_Q", None
            return "question", f"GP{n:02d}_Q", f"Quiz {n} {title}"
        if full:
            return "solution", f"GP{n:02d}_T", None
        return "question", f"GP{n:02d}_T", f"Tutorial {n} {title}"

    if mod == "star_lesson":
        m = re.match(r"Star_Lesson_(\d+)(_Quiz)?(_solutions|_Solution|_Answers|_Quiz_solutions)?$", label)
        if not m:
            return "exclude:star_unknown", "", None
        n = int(m.group(1))
        quiz = bool(m.group(2))
        suffix = m.group(3) or ""
        key = f"SL{n:02d}_{'Q' if quiz else 'L'}"
        if suffix == "_Answers":
            return "answer", f"SL{n:02d}_L", None
        if suffix in ("_solutions", "_Solution", "_Quiz_solutions"):
            return "solution", key, None
        base = f"Quiz {n} {SL_TITLES[n]}" if quiz else f"Lesson {n} {SL_TITLES[n]}"
        return "question", key, base if len(base) <= 60 else f"{'Quiz' if quiz else 'Lesson'} {n}"

    if mod == "training_pack":
        if label.endswith("00e"):
            return "exclude:training_front_matter", "", None
        if label.endswith("01e"):
            return "question", "TRAIN_EG", "Illustrative Examples"
        if label.endswith("02e"):
            return "question", "TRAIN_EX", "Exercise"
        if label.endswith("03e"):
            return "solution", "TRAIN_EX", None
        return "exclude:training_unknown", "", None

    if mod == "mock_paper":
        paper_m = re.search(r"Paper\s*([12])", label)
        if not paper_m:
            return "exclude:mock_no_paper", "", None
        paper = int(paper_m.group(1))
        low = label.lower()
        if "answer" in low:
            role = "answer"
        elif "solution" in low or "marking" in low:
            role = "solution"
        elif "question" in low:
            role = "question"
        else:
            return "exclude:mock_role_unknown", "", None
        yr_m = re.search(r"(20\d\d)_Mock", sub_dir + "/" + label) or re.search(r"(20\d\d)", label)
        year = int(yr_m.group(1))
        set_m = re.search(r"Mock\s+(\d+)\s+Compulsory", label)
        if year == 2026 and set_m:
            n = int(set_m.group(1))
            pair = f"2026_M{n:02d}_P{paper}"
            leaf = f"2026 Mock {n} Paper {paper}"
        else:
            pair = f"{year}_P{paper}"
            leaf = f"{year} Mock Paper {paper}"
        return role, pair, (leaf if role == "question" else None)

    return "question", label, label


def order_key(mod: str, c: dict):
    label = c["label"]
    role_o = {"question": 0, "answer": 1, "solution": 2}[c["role"]]
    if mod == "cont_assess":
        m = re.search(r"Section (\d+)", label)
        return (ch_of(label), 1 if "_Test" in label else 0, int(m.group(1)) if m else 0, role_o)
    if mod in ("exam_focus", "add_rev"):
        return (ch_of(label), role_o)
    if mod in ("basic_enhanced", "lesson_ws"):
        tail = label.split(f"6A0{ch_of(label)}_", 1)[-1]
        nums = [int(x) for x in re.findall(r"\d{1,2}", tail)]
        tier = 1 if "EnhancedWS" in label else 0
        return (ch_of(label), tier, nums, role_o)
    if mod == "remedial":
        return (int(re.search(r"_(\d+)_", label).group(1)), role_o)
    if mod == "getting_pass":
        if label.startswith("MiniDSE"):
            nums = [int(x) for x in re.findall(r"\d", label)]
            return (1, nums[1] if len(nums) > 1 else 0, nums[0] if nums else 0, role_o)
        n = int(re.search(r"(\d+)", label.split("Tutorial_", 1)[-1]).group(1))
        return (0, n, 1 if "_Quiz_" in label else 0, role_o)
    if mod == "star_lesson":
        n = int(re.search(r"Star_Lesson_(\d+)", label).group(1))
        return (n, 1 if "_Quiz" in label else 0, role_o)
    if mod == "mock_paper":
        m = re.match(r"(\d{4})(?:_M(\d+))?_P(\d)", c["pair"])
        return (int(m.group(1)), int(m.group(2) or 0), int(m.group(3)), role_o)
    return (label, role_o)


def pick_twin(stem: str, dirpath: str):
    cands = PDF_INDEX.get(stem, [])
    if not cands:
        return None
    pool = [c for c in cands if os.path.dirname(c) == dirpath] or cands
    dup_abs = os.path.abspath(os.path.join(SRC_ROOT, DUP_FOLDER)) + os.sep
    pool = sorted(pool, key=lambda c: (os.path.abspath(c).startswith(dup_abs), c))
    return rel_of(pool[0])


def scan_module(mod: str, folder_name: str, extra_roots: list, outside_index: dict, dup_root: str, skipped: list, pending: list):
    root_dir = os.path.join(SRC_ROOT, folder_name)
    walk_roots = [root_dir] + extra_roots
    docx_stems, doc_stems = set(), set()
    for wr in walk_roots:
        for dp, _, fns in os.walk(wr):
            for f in fns:
                if f.startswith(("~$", ".~")):
                    continue
                stem, ext = os.path.splitext(f)
                if ext.lower() == ".docx":
                    docx_stems.add(stem)
                elif ext.lower() == ".doc":
                    doc_stems.add(stem)

    candidates = []
    seen_sig = {}
    for wr in walk_roots:
        for dirpath, _, filenames in os.walk(wr):
            for fn in sorted(filenames):
                ext = os.path.splitext(fn)[1].lower()
                stem = os.path.splitext(fn)[0]
                full = os.path.join(dirpath, fn)
                rel = rel_of(full)
                in_dup = os.path.abspath(full).startswith(os.path.abspath(dup_root) + os.sep)
                if fn.startswith(("~$", ".~")):
                    skipped.append({"path": rel, "reason": "temp_lock"})
                    continue
                if in_dup and ext in (".docx", ".doc", ".pdf"):
                    digest = md5_file(full)
                    if any(o != rel for o in outside_index.get(digest, [])):
                        skipped.append({"path": rel, "reason": "dup_folder_identical", "duplicate_of": outside_index[digest][0]})
                        continue
                if ext == ".pdf":
                    if stem in INFO_PDF_STEMS:
                        skipped.append({"path": rel, "reason": "info_pdf_not_question"})
                    elif stem in docx_stems:
                        skipped.append({"path": rel, "reason": "pdf_twin_attached"})
                    elif stem in doc_stems:
                        pending.append({"path": rel, "module": mod, "reason": "pdf_counterpart_of_pending_doc"})
                    else:
                        pending.append({"path": rel, "module": mod, "reason": "pdf_only_needs_pdf_branch"})
                    continue
                if ext == ".doc":
                    if stem in docx_stems:
                        skipped.append({"path": rel, "reason": "doc_counterpart_of_docx"})
                    else:
                        pending.append({"path": rel, "module": mod, "reason": "legacy_doc_needs_word_conversion"})
                    continue
                if ext == ".zip":
                    if os.path.isdir(os.path.join(dirpath, stem)):
                        skipped.append({"path": rel, "reason": "zip_already_extracted"})
                        continue
                    raise RuntimeError(f"Unextracted archive needs extraction first: {rel}")
                if ext != ".docx":
                    skipped.append({"path": rel, "reason": f"other_ext{ext}"})
                    continue
                sub_dir = os.path.relpath(dirpath, root_dir).replace("\\", "/")
                sub_dir = "" if sub_dir == "." else sub_dir
                role, pair, leaf = classify(mod, stem, sub_dir)
                if role.startswith("exclude:"):
                    skipped.append({"path": rel, "reason": role.split(":", 1)[1]})
                    continue
                digest = md5_file(full)
                sig = (role, digest)
                if sig in seen_sig:
                    skipped.append({"path": rel, "reason": "identical_content", "duplicate_of": seen_sig[sig]})
                    continue
                seen_sig[sig] = rel
                candidates.append({
                    "label": stem, "role": role, "pair": pair, "leaf": leaf,
                    "sub_dir": sub_dir, "path": rel, "md5": digest,
                    "twin": pick_twin(stem, dirpath),
                })
    return candidates


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    skipped, pending, sources = [], [], []
    folders = {m: top_folder(p) for m, _, p in MODULES}
    dup_root = os.path.join(SRC_ROOT, DUP_FOLDER)
    for dp, _, fns in os.walk(SRC_ROOT):
        for fn in fns:
            if fn.lower().endswith(".pdf"):
                PDF_INDEX[os.path.splitext(fn)[0]].append(os.path.join(dp, fn))

    # Index every file outside the duplicate folder by MD5 (size-prefiltered).
    dup_sizes = set()
    for dp, _, fns in os.walk(dup_root):
        for fn in fns:
            dup_sizes.add(os.path.getsize(os.path.join(dp, fn)))
    outside_index = collections.defaultdict(list)
    for name in os.listdir(SRC_ROOT):
        if name == DUP_FOLDER:
            continue
        for dp, _, fns in os.walk(os.path.join(SRC_ROOT, name)):
            for fn in fns:
                full = os.path.join(dp, fn)
                if os.path.getsize(full) in dup_sizes:
                    outside_index[md5_file(full)].append(rel_of(full))

    # Route duplicate-folder subtrees to the module with the same top-level prefix.
    dup_children = {}
    if os.path.isdir(dup_root):
        for child in os.listdir(dup_root):
            for mod, _, pref in MODULES:
                if child.startswith(pref):
                    dup_children.setdefault(mod, []).append(os.path.join(dup_root, child))
    for dp, _, fns in os.walk(dup_root):
        for fn in sorted(fns):
            full = os.path.join(dp, fn)
            child = os.path.relpath(full, dup_root).split(os.sep)[0]
            if any(child.startswith(p) for _, _, p in MODULES):
                continue
            digest = md5_file(full)
            if outside_index.get(digest):
                skipped.append({"path": rel_of(full), "reason": "dup_folder_identical", "duplicate_of": outside_index[digest][0]})
            else:
                pending.append({"path": rel_of(full), "module": "dup_folder", "reason": "dup_folder_unrouted_review"})

    for mod, mod_title, _ in MODULES:
        cands = scan_module(mod, folders[mod], dup_children.get(mod, []), outside_index, dup_root, skipped, pending)
        cands.sort(key=lambda c: order_key(mod, c))
        for idx, c in enumerate(cands, 1):
            safe = re.sub(r"[^A-Za-z0-9_]+", "_", c["label"]).strip("_")[:64]
            sources.append({
                "key": f"{mod}_{idx:03d}_{safe}",
                "module": mod,
                "module_title": mod_title,
                "sub_dir": c["sub_dir"],
                "role": c["role"],
                "chapter": mod,
                "pair_key": c["pair"],
                "label": c["label"],
                "leaf_title": c["leaf"] if c["role"] == "question" else None,
                "path": c["path"],
                "md5": c["md5"],
                "twin_pdf": c["twin"],
            })

    # Folders 28/29: not in the DOCX manifest; listed for the PDF branch.
    for name in os.listdir(SRC_ROOT):
        for pref, reason in PENDING_PREFIX.items():
            if name.startswith(pref):
                for dp, _, fns in os.walk(os.path.join(SRC_ROOT, name)):
                    for fn in fns:
                        full = os.path.join(dp, fn)
                        if fn.lower().endswith((".pdf", ".docx", ".doc")):
                            pending.append({"path": rel_of(full), "module": reason, "reason": reason})

    mod_order = [m for m, _, _ in MODULES]
    cfg = {
        "book_id": BOOK_ID,
        "book_name": BOOK_NAME,
        "series": "培生 高中數學與生活【教师资源 英文版】",
        "category": "教师资源 英文版",
        "subject_id": 9,
        "subject_name": "必修数学",
        "base_dir": SRC_ROOT_REL,
        "workspace_dir": f"workspaces/{BOOK_ID}",
        "meta": {
            "module_order": mod_order,
            "module_titles": MOD_TITLES,
            "chapter_titles": CH_TITLES,
            "section_titles": SEC_TITLES,
            "combined_section_titles": COMBINED_TITLES,
        },
        "skipped": skipped,
        "pending": pending,
        "sources": sources,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

    for mod in mod_order:
        mod_sources = [s for s in sources if s["module"] == mod]
        ws_mod = os.path.join(ROOT, "workspaces", BOOK_ID, mod)
        os.makedirs(ws_mod, exist_ok=True)
        sub_cfg = {k: v for k, v in cfg.items() if k not in ("sources", "skipped", "pending")}
        sub_cfg["workspace_dir"] = f"workspaces/{BOOK_ID}/{mod}"
        sub_cfg["sources"] = mod_sources
        with open(os.path.join(ws_mod, "sources_mod.json"), "w", encoding="utf-8") as f:
            json.dump(sub_cfg, f, ensure_ascii=False, indent=2)

    skip_cnt = collections.Counter(s["reason"] for s in skipped)
    pend_cnt = collections.Counter(p["reason"] for p in pending)
    lines = [
        f"# {BOOK_NAME}",
        "",
        "学科：DSE > 必修数学（`subject_id=9`）",
        "",
        "顶层版本含册次与语言，下级章节不重复 `6`/`_E`/`_ENG` 或文件夹套娃名；章节与小节标题均直接从真实 docx 题头核实。",
        "",
        f"已排除（skipped={len(skipped)}）：" + "、".join(f"{k} {v}" for k, v in sorted(skip_cnt.items())),
        f"待处理（pending={len(pending)}）：" + "、".join(f"{k} {v}" for k, v in sorted(pend_cnt.items())),
        "",
    ]
    total_q = 0
    for m_idx, (mod, mod_title, _) in enumerate(MODULES, 1):
        lines.append(f"- {mod_title}")
        q_sources = [s for s in sources if s["module"] == mod and s["role"] == "question"]
        for q_idx, qs in enumerate(q_sources, 1):
            total_q += 1
            lines.append(f"  - {m_idx:02d}.{q_idx:02d} {qs['leaf_title']}")
    lines.append("")
    lines.append(f"合计：**{len(MODULES)} 个一级模块，{total_q} 个 question 源文档**（末级节点以 parse 输出的 chapter_tree 为准）。")
    lines.append("")
    lines.append("待 PDF 分支（不在本次 DOCX 清单内）：分章练习 `28-`（PDF）、历年真题 `29-`（PDF 与 1 份中文答案 docx）、2012–2018 模拟卷 `.doc`（需 Word 转换）、模拟卷中仅有 PDF 的文件。")
    with open(OUT_CAT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    role_cnt = collections.Counter(s["role"] for s in sources)
    mod_cnt = collections.Counter(s["module"] for s in sources)
    print(f"Wrote {OUT_JSON} and {OUT_CAT}")
    print(f"Sources: {len(sources)} | Roles: {dict(role_cnt)}")
    print(f"Modules: {dict(mod_cnt)}")
    print(f"Skipped: {len(skipped)} {dict(skip_cnt)}")
    print(f"Pending: {len(pending)} {dict(pend_cnt)}")
    qcnt = collections.Counter(s["module"] for s in sources if s["role"] == "question")
    print(f"Question docs per module: {dict(qcnt)}")
    no_leaf = [s["label"] for s in sources if s["role"] == "question" and not s["leaf_title"]]
    print(f"Question docs missing leaf_title: n={len(no_leaf)} {no_leaf[:8]}")
    dup_leaf = [k for k, c in collections.Counter((s["module"], s["leaf_title"]) for s in sources if s["role"] == "question").items() if c > 1]
    print(f"Duplicate (module, leaf_title): {dup_leaf}")
    orphan = [s["key"] for s in sources if s["role"] == "question" and not any(o["pair_key"] == s["pair_key"] and o["module"] == s["module"] and o["role"] != "question" for o in sources)]
    print(f"Question docs without any answer/solution sibling: n={len(orphan)} {orphan[:8]}")


if __name__ == "__main__":
    main()
