# -*- coding: utf-8 -*-
"""Inventory, deduplicate, and generate books/5A_TR/sources.json and CATALOG.md.

Source: Pearson HKDSE Mathematics in Action (3E) teacher resources, Book 5A (English).
Scope confirmed by user (2026-12-25): ALL 10 modules, authoritative single-source
selection -- QB uses Qs_SOL only; Lesson Worksheets use TE (+Ans) only (Guided and
plain student editions excluded as duplicates); Remedial Worksheets use TE only
(SE student editions excluded). The 'duplicate files' folder contains 7 unique
Remedial topics (MD5-verified non-duplicate) and is included in Remedial.
"""
import collections
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_ROOT_REL = "docs/培生 高中數學與生活【教师资源 英文版】/培生 高中數學與生活【教师资源 英文版】5A"
SRC_ROOT = os.path.join(ROOT, SRC_ROOT_REL)
OUT_DIR = os.path.join(ROOT, "books", "5A_TR")
OUT_JSON = os.path.join(OUT_DIR, "sources.json")
OUT_CAT = os.path.join(OUT_DIR, "CATALOG.md")

MODULES = [
    ("cont_kit", "01 Continuous Assessment Kit"),
    ("term_exam", "02 Midterm and Final Exam Papers"),
    ("qb", "03 Question Bank"),
    ("adv_mcq", "04 Advanced MCQ Training"),
    ("exam_focus", "05 Exam Focus Plus"),
    ("cross_mcq", "06 Cross-topic MCQ Training"),
    ("add_rev", "07 Additional Revision Exercises"),
    ("worksheets", "08 Worksheets"),
    ("lesson_ws", "09 Lesson Worksheets"),
    ("remedial", "10 Remedial Worksheets"),
]
MOD_TITLES = dict(MODULES)

# Chapter / section titles verified from real docx headers (QB Qs headings,
# Section Quiz title lines, LessonWS header tables, BasicWS header tables).
CH_TITLES = {
    "01": "Chapter 1 Basic Properties of Circles",
    "02": "Chapter 2 Tangents to Circles",
    "03": "Chapter 3 Inequalities",
    "04": "Chapter 4 Linear Programming",
    "05": "Chapter 5 Application of Trigonometry in 2-dimensional Problems",
    "06": "Chapter 6 Applications of Trigonometry in 3-dimensional Problems",
}
SEC_TITLES = {
    "1.1": "Basic Terms of a Circle",
    "1.2": "Chords of a Circle",
    "1.3": "Angles in a Circle",
    "1.4": "Relationships among Arcs, Chords and Angles",
    "1.5": "Cyclic Quadrilaterals",
    "1.6": "Concyclic Points",
    "2.1": "Tangents to a Circle and their Properties",
    "2.2": "Tangents from an External Point",
    "2.3": "Angles in the Alternate Segment",
    "3.1A": "Solving Compound Linear Inequalities Connected by 'and'",
    "3.1B": "Solving Compound Linear Inequalities Connected by 'or'",
    "3.1C": "Problems Leading to Compound Linear Inequalities",
    "3.2": "Solving Quadratic Inequalities in One Unknown by the Graphical Method",
    "3.3": "Solving Quadratic Inequalities in One Unknown by the Algebraic Method",
    "3.4": "Problems Leading to Quadratic Inequalities in One Unknown",
    "4.1": "Linear Inequality in Two Unknowns",
    "4.2": "Solving Systems of Linear Inequalities in Two Unknowns Graphically",
    "4.3": "Linear Programming",
    "4.4": "Applications of Linear Programming",
    "5.1A": "Area of a Triangle (1/2 ab sin C)",
    "5.1B": "Area of a Triangle (Heron's Formula)",
    "5.2": "The Sine Formula",
    "5.3": "The Cosine Formula",
    "5.4A": "Angle of Elevation and Angle of Depression",
    "5.4B": "True Bearing and Compass Bearing",
    "6.1": "Basic Terminologies in 3-dimensional Problems",
    "6.2": "More Examples on 3-dimensional Problems",
    "6.3": "Practical 3-dimensional Problems",
}
# leaf-title short section names (keep leaves <= 60 chars)
SEC_SHORT = {
    "3.1A": "Compound Linear Inequalities (and)",
    "3.1B": "Compound Linear Inequalities (or)",
    "3.1C": "Problems on Compound Linear Inequalities",
    "3.2": "Quadratic Inequalities (Graphical)",
    "3.3": "Quadratic Inequalities (Algebraic)",
    "3.4": "Problems on Quadratic Inequalities",
    "4.2": "Systems of Linear Inequalities Graphically",
    "5.1A": "Area of a Triangle (1/2 ab sin C)",
    "5.1B": "Area of a Triangle (Heron's Formula)",
    "5.4A": "Angle of Elevation and Depression",
    "6.1": "Basic Terminologies in 3D Problems",
    "6.2": "More Examples on 3D Problems",
    "6.3": "Practical 3D Problems",
}


def SEC(code):
    return SEC_SHORT.get(code, SEC_TITLES.get(code, code))


def _long(path):
    ab = os.path.abspath(path)
    return ("\\\\?\\" + ab) if len(ab) > 240 and not ab.startswith("\\\\?\\") else path


def md5_file(path):
    h = hashlib.md5()
    with open(_long(path), "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def mod_folder_prefix(name):
    """Top-level folder basename under SRC_ROOT for a given module (by number prefix)."""
    return name


def find_module_folders():
    """Map module key -> absolute folder path, resolved by numeric prefix (unicode-safe)."""
    want = {
        "cont_kit": "12-", "term_exam": "13-", "qb": "14-", "adv_mcq": "15-",
        "exam_focus": "16-", "cross_mcq": "19-", "add_rev": "23-",
        "worksheets": "24-", "lesson_ws": "25-", "remedial": "26-",
    }
    out = {}
    for name in os.listdir(SRC_ROOT):
        full = os.path.join(SRC_ROOT, name)
        if not os.path.isdir(full):
            continue
        for key, pref in want.items():
            if name.startswith(pref):
                out[key] = full
    # remedial duplicate folder: the only remaining top folder (contains a nested 26- folder)
    for name in os.listdir(SRC_ROOT):
        full = os.path.join(SRC_ROOT, name)
        if os.path.isdir(full) and name not in [os.path.basename(v) for v in out.values()]:
            # check if it contains remedial docx
            for dp, _, fns in os.walk(full):
                if any(f.endswith(".docx") for f in fns):
                    out.setdefault("remedial_dup", []).append(full)
                    break
    return out


def list_docx(folder):
    res = []
    for dp, _, fns in os.walk(folder):
        for fn in sorted(fns):
            if fn.lower().endswith(".docx"):
                res.append(os.path.join(dp, fn))
    return res


def rel_of(full):
    return os.path.relpath(full, SRC_ROOT).replace("\\", "/")


def sec_code_from_ws_file(label):
    """BasicWS/EnhancedWS/LessonWS filename -> section code like 1.2 / 3.1A / 3.1BC / 1.1&1.2."""
    m = re.search(r"WS_5A\d{2}_([0-9&]+(?:\.[0-9]+)?[A-Z]{0,2})", label)
    if m:
        return m.group(1)
    m = re.search(r"WS_5A\d{2}_(.+?)e(?:_TE)?$", label)
    return m.group(1) if m else label


def ws_leaf(tier, code):
    # combined codes
    if "&" in code:
        parts = code.split("&")
        titles = " & ".join(SEC(p) for p in parts)
        base = f"{tier} · {code}"
        return f"{base} {titles}" if len(f"{base} {titles}") <= 60 else base
    if code.endswith("BC") and len(code) > 3:  # 3.1BC
        base_code = code[:-2]
        title = "Compound Linear Inequalities (and/or)"
        base = f"{tier} · {code}"
        cand = f"{base} {title}"
        return cand if len(cand) <= 60 else base
    title = SEC(code)
    base = f"{tier} · {code}"
    cand = f"{base} {title}"
    return cand if len(cand) <= 60 else base


def full_sec_code(ch_int, suffix):
    """Chapter int + filename suffix (02 / 01A / 01BC) -> full code (1.2 / 3.1A / 3.1BC)."""
    m = re.match(r"^0*(\d+)([A-Z]{0,2})$", suffix)
    if not m:
        return suffix
    return f"{ch_int}.{m.group(1)}{m.group(2)}"


def quiz_leaf(label):
    chm = re.search(r"5A(\d\d)", label)
    ch_int = int(chm.group(1)) if chm else 0
    m = re.search(r"Section (.+?) Quiz", label)
    if m:
        code = m.group(1)
        sec = full_sec_code(ch_int, code)
        if sec.endswith("BC"):
            base = f"Section Quiz {sec}"
            cand = f"{base} Compound Linear Inequalities (and/or)"
            return cand if len(cand) <= 60 else base
        if sec in SEC_TITLES:
            base = f"Section Quiz {sec}"
            cand = f"{base} {SEC(sec)}"
            return cand if len(cand) <= 60 else base
        return f"Section Quiz {sec}"
    if "_Test" in label:
        return f"Chapter Test {ch_int}"
    return label


def humanize_topic(s):
    s = re.sub(r"^(KS4|RemedialWS)_\d+_", "", s)
    s = re.sub(r"_SE_e$|_TE_e$|_e-1$|_TE_e-1$", "", s)
    s = s.replace("-", " ")
    s = re.sub(r"\s+NF$", "", s)
    s = s.replace("3 dimensional", "3-dimensional").replace("2 dimensional", "2-dimensional")
    return s.strip()


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    folders = find_module_folders()
    print("Module folders:")
    for k, v in folders.items():
        print(" ", k, os.path.basename(v) if isinstance(v, str) else [os.path.basename(x) for x in v])

    sources = []
    skipped = []
    archives = []

    # record all zips (none expected) and pdfs needing counterpart check
    all_pdfs = []
    for dp, _, fns in os.walk(SRC_ROOT):
        for fn in sorted(fns):
            full = os.path.join(dp, fn)
            if fn.lower().endswith(".zip"):
                archives.append({"path": rel_of(full), "reason": "no_extracted_dir_check"})
            elif fn.lower().endswith(".pdf"):
                all_pdfs.append(full)
            elif fn.startswith(("~$", ".~")):
                skipped.append({"path": rel_of(full), "reason": "temp_lock"})

    docx_basenames = set()
    for dp, _, fns in os.walk(SRC_ROOT):
        for fn in fns:
            if fn.lower().endswith(".docx"):
                docx_basenames.add(os.path.splitext(fn)[0])

    def add_source(mod, role, full, leaf_title=None, sort_key=""):
        label = os.path.splitext(os.path.basename(full))[0]
        sub_dir = os.path.relpath(os.path.dirname(full), folders[mod] if isinstance(folders.get(mod), str) else SRC_ROOT).replace("\\", "/")
        sources.append({
            "key": "",  # filled below per module ordering
            "module": mod,
            "module_title": MOD_TITLES[mod],
            "sub_dir": sub_dir,
            "role": role,
            "chapter": mod,
            "label": label,
            "leaf_title": leaf_title,
            "path": rel_of(full),
            "md5": md5_file(full),
            "_sort": sort_key,
        })

    # ---------- 01 Continuous Assessment Kit ----------
    mod = "cont_kit"
    items = []
    for full in list_docx(folders[mod]):
        fn = os.path.basename(full)
        role = "solution" if "_Marking" in fn else "question"
        mch = re.search(r"5A(\d\d)_", fn)
        ch = int(mch.group(1)) if mch else 99
        is_test = "_Test" in fn
        msec = re.search(r"Section (.+?) Quiz", fn)
        sec = msec.group(1) if msec else "9"
        sk = (ch, 1 if is_test else 0, sec, 0 if role == "question" else 1, fn)
        items.append((sk, role, full))
    for sk, role, full in sorted(items):
        leaf = quiz_leaf(os.path.splitext(os.path.basename(full))[0]) if role == "question" else None
        add_source(mod, role, full, leaf, str(sk))

    # ---------- 02 Term Exam ----------
    mod = "term_exam"
    items = []
    for full in list_docx(folders[mod]):
        fn = os.path.basename(full)
        role = "solution" if "_Marking" in fn else "question"
        yr = 2025 if "2025" in fn else 2024
        paper = 2 if "PaperII" in fn else 1
        sk = (yr, paper, 0 if role == "question" else 1, fn)
        items.append((sk, role, full, yr, paper))
    for sk, role, full, yr, paper in sorted(items):
        leaf = None
        if role == "question":
            leaf = f"First Term Exam Paper {paper}" if yr == 2024 else f"First Term Exam (2025) Paper {paper}"
        add_source(mod, role, full, leaf, str(sk))

    # ---------- 03 Question Bank (Qs_SOL only) ----------
    mod = "qb"
    for full in sorted(list_docx(folders[mod])):
        fn = os.path.basename(full)
        if "_Qs_SOL_" in fn:
            ch = re.search(r"QBW_5A(\d\d)", fn).group(1)
            add_source(mod, "question", full, CH_TITLES[ch], ch)
        elif "_Qs_" in fn:
            skipped.append({"path": rel_of(full), "reason": "qb_qs_duplicate_of_qs_sol"})
        elif "_SOL_" in fn:
            skipped.append({"path": rel_of(full), "reason": "qb_sol_duplicate_of_qs_sol"})
        else:
            skipped.append({"path": rel_of(full), "reason": "qb_unknown"})

    # ---------- 04/06 Advanced & Cross-topic MCQ ----------
    for mod, qa, aa, sa in [
        ("adv_mcq", "Questions", "Answers", "Solutions"),
        ("cross_mcq", "Questions", "Answers", "Solutions"),
    ]:
        items = []
        for full in list_docx(folders[mod]):
            fn = os.path.basename(full)
            if "_02_Advanced_MCQ_Qs_" in fn or "_Questions_" in fn or "MCQ_Qs_" in fn:
                role = "question"
            elif "Answers" in fn or "_Ans_" in fn:
                role = "answer"
            elif "Solutions" in fn or "_Sol_" in fn:
                role = "solution"
            else:
                role = "question"
            mch = re.search(r"5A(\d\d)", fn)
            mch2 = re.search(r"5A(\d\d)_(\d\d)", fn)
            if mch2 and "05_06" in fn:
                chkey = "0506"; chn = 5
            elif mch:
                chkey = mch.group(1); chn = int(mch.group(1))
            else:
                chkey = "99"; chn = 99
            sk = (chn, {"question": 0, "answer": 1, "solution": 2}[role], fn)
            items.append((sk, role, full, chkey))
        for sk, role, full, chkey in sorted(items):
            leaf = None
            if role == "question":
                leaf = ("Chapters 5 & 6 Applications of Trigonometry" if chkey == "0506" else CH_TITLES.get(chkey, chkey))
            add_source(mod, role, full, leaf, str(sk))

    # ---------- 05 Exam Focus Plus ----------
    mod = "exam_focus"
    items = []
    for full in list_docx(folders[mod]):
        fn = os.path.basename(full)
        role = "solution" if "FullSol" in fn else "question"
        if "5A05_5A06" in fn:
            chkey = "0506"; chn = 5
        else:
            mch = re.search(r"5A(\d\d)", fn)
            chkey = mch.group(1) if mch else "99"; chn = int(chkey) if chkey.isdigit() else 99
        sk = (chn, 0 if role == "question" else 1, fn)
        items.append((sk, role, full, chkey))
    for sk, role, full, chkey in sorted(items):
        leaf = ("Chapters 5 & 6 Applications of Trigonometry" if chkey == "0506" else CH_TITLES.get(chkey, chkey)) if role == "question" else None
        add_source(mod, role, full, leaf, str(sk))

    # ---------- 07 Additional Revision ----------
    mod = "add_rev"
    items = []
    for full in list_docx(folders[mod]):
        fn = os.path.basename(full)
        if "_Ans_" in fn:
            role = "answer"
        elif "_Sol_" in fn:
            role = "solution"
        else:
            role = "question"
        ch = re.search(r"5A(\d\d)", fn).group(1)
        sk = (int(ch), {"question": 0, "answer": 1, "solution": 2}[role], fn)
        items.append((sk, role, full, ch))
    for sk, role, full, ch in sorted(items):
        leaf = CH_TITLES[ch] if role == "question" else None
        add_source(mod, role, full, leaf, str(sk))

    # ---------- 08 Basic & Enhanced Worksheets ----------
    mod = "worksheets"
    items = []
    for full in list_docx(folders[mod]):
        fn = os.path.basename(full)
        tier = "Basic" if "BasicWS" in fn else "Enhanced"
        if "_Ans_" in fn:
            role = "answer"
        elif "_Sol_" in fn:
            role = "solution"
        else:
            role = "question"
        ch = re.search(r"5A(\d\d)", fn).group(1)
        # section order key from filename suffix
        m = re.search(r"WS_5A\d\d_(.+?)e(?:\.docx)?$", fn)
        seccode = m.group(1) if m else fn
        sk = (0 if tier == "Basic" else 1, int(ch), seccode, {"question": 0, "answer": 1, "solution": 2}[role], fn)
        items.append((sk, role, full, tier, seccode))
    for sk, role, full, tier, seccode in sorted(items):
        ch_int = int(re.search(r"5A(\d\d)", os.path.basename(full)).group(1))
        leaf = ws_leaf(tier, full_sec_code(ch_int, seccode)) if role == "question" else None
        add_source(mod, role, full, leaf, str(sk))

    # ---------- 09 Lesson Worksheets (TE + Ans only) ----------
    mod = "lesson_ws"
    items = []
    for full in list_docx(folders[mod]):
        fn = os.path.basename(full)
        rel = rel_of(full)
        if "[Guided]" in fn:
            skipped.append({"path": rel, "reason": "lessonws_guided_duplicate_of_te"})
            continue
        if (fn.endswith("_TE.docx") or "_TE_" in fn) and "LessonWS" in fn and not fn.endswith("_Ans_e.docx"):
            # TE teacher edition (but Ans files live in TE_ENG folders without _TE_ in name? check)
            role = "question"
            ch = re.search(r"5A(\d\d)", fn).group(1)
            code = sec_code_from_ws_file(os.path.splitext(fn)[0])
            # code may include _TE suffix remnants; strip
            code = code.replace("&", "&")
            sk = (int(ch), code, 0, fn)
            items.append((sk, role, full, ch, code))
        elif fn.endswith("_Ans_e.docx"):
            role = "answer"
            ch = re.search(r"5A(\d\d)", fn).group(1)
            sk = (int(ch), "zzzz", 1, fn)
            items.append((sk, role, full, ch, None))
        else:
            skipped.append({"path": rel, "reason": "lessonws_plain_duplicate_of_te"})
    for sk, role, full, ch, code in sorted(items):
        leaf = None
        if role == "question":
            ch_int = int(ch)
            if "&" in code:
                full_code = " & ".join(full_sec_code(ch_int, p) for p in code.split("&"))
            else:
                full_code = full_sec_code(ch_int, code)
            leaf = f"Worksheet {full_code}"
        add_source(mod, role, full, leaf, str(sk))

    # ---------- 10 Remedial (TE only, incl. duplicate folder) ----------
    mod = "remedial"
    remedial_folders = [folders[mod]] + list(folders.get("remedial_dup", []))
    items = []
    seen_topics = {}
    for fld in remedial_folders:
        for full in list_docx(fld):
            fn = os.path.basename(full)
            is_te = "_TE_" in fn
            if not is_te and "_SE_" in fn:
                skipped.append({"path": rel_of(full), "reason": "remedial_se_duplicate_of_te"})
                continue
            if "_TE_" not in fn:
                # RemedialWS student files end _e-1.docx (no _SE_); TE has _TE_
                skipped.append({"path": rel_of(full), "reason": "remedial_se_duplicate_of_te"})
                continue
            m = re.search(r"(?:KS4|RemedialWS)_(\d+)_", fn)
            num = int(m.group(1)) if m else 9999
            prefix = "KS4" if fn.startswith("KS4") else "RemedialWS"
            tkey = (prefix, num)
            if tkey in seen_topics:
                skipped.append({"path": rel_of(full), "reason": "remedial_te_duplicate", "duplicate_of": seen_topics[tkey]})
                continue
            seen_topics[tkey] = rel_of(full)
            topic = humanize_topic(os.path.splitext(fn)[0])
            approx = {
                "Converse of Pyth Theorem": "Converse of Pythagoras' Theorem",
                "Pyth Theorem": "Pythagoras' Theorem",
            }
            topic = approx.get(topic, topic)
            sk = (0 if prefix == "KS4" else 1, num, fn)
            items.append((sk, full, topic))
    for sk, full, topic in sorted(items):
        add_source(mod, "question", full, topic, str(sk))

    # PDFs: skip those with docx counterpart (by stem anywhere in module); flag unique PDFs
    for full in all_pdfs:
        stem = os.path.splitext(os.path.basename(full))[0]
        if stem in docx_basenames:
            skipped.append({"path": rel_of(full), "reason": "docx_counterpart"})
        else:
            raise RuntimeError(f"Unique PDF without docx counterpart (needs PDF branch): {rel_of(full)}")

    # MD5 dedup within (module, role) -- safety net (should be none; report)
    seen = {}
    kept = []
    for s in sources:
        sig = (s["module"], s["role"], s["md5"])
        if sig in seen:
            skipped.append({"path": s["path"], "reason": "identical_content", "duplicate_of": seen[sig]})
            continue
        seen[sig] = s["path"]
        kept.append(s)
    sources = kept

    # assign keys per module in current order
    counters = collections.Counter()
    for s in sources:
        counters[s["module"]] += 1
        safe = re.sub(r"[^A-Za-z0-9_]+", "_", s["label"])[:60].strip("_")
        s["key"] = f"{s['module']}_{counters[s['module']]:03d}_{safe}"
        s.pop("_sort", None)

    cfg = {
        "book_id": "5A_TR",
        "book_name": "培生 高中數學與生活【教师资源 英文版】 5A",
        "series": "培生 高中數學與生活【教师资源 英文版】",
        "category": "教师资源 英文版",
        "subject_id": 9,
        "subject_name": "必修数学",
        "base_dir": SRC_ROOT_REL,
        "meta": {
            "module_order": [m for m, _ in MODULES],
            "module_titles": MOD_TITLES,
            "ch_titles": CH_TITLES,
            "sec_titles": SEC_TITLES,
        },
        "archives": archives,
        "skipped": skipped,
        "sources": sources,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

    # per-module manifests for docx_to_pdf
    for mod in [m for m, _ in MODULES]:
        mod_sources = [s for s in sources if s["module"] == mod]
        ws_mod = os.path.join(ROOT, "workspaces", "5A_TR", mod)
        os.makedirs(ws_mod, exist_ok=True)
        sub_cfg = {k: v for k, v in cfg.items() if k not in ("sources", "skipped", "archives")}
        sub_cfg["workspace_dir"] = f"workspaces/5A_TR/{mod}"
        sub_cfg["sources"] = [{k: v for k, v in s.items()} for s in mod_sources]
        with open(os.path.join(ws_mod, "sources_mod.json"), "w", encoding="utf-8") as f:
            json.dump(sub_cfg, f, ensure_ascii=False, indent=2)

    # CATALOG.md -- leaves are parser-defined for QB/LessonWS; here list per
    # question-source doc / per Ans-Sol group approximating final leaves.
    # Final authoritative tree is rewritten by parse_5a_tr.py into CATALOG.md.
    # For now generate module-level summary + per-doc leaf hints.
    skip_cnt = collections.Counter(s["reason"] for s in skipped)
    lines = [
        "# 培生 高中數學與生活【教师资源 英文版】 5A",
        "",
        "学科：DSE > 必修数学（`subject_id=9`）",
        "",
        "顶层版本含册次与语言，下级章节不重复 `5A`/`_E`/`_ENG` 或文件夹套娃名；章节与小节标题均直接从真实 docx 题头核实（Question Bank §标题、Section Quiz 标题行、LessonWS/BasicWS 抬头表）。",
        f"已排除（skipped={len(skipped)}）：PDF 同名 docx 对 {skip_cnt.get('docx_counterpart',0)} 份、QB Qs 拆分本 {skip_cnt.get('qb_qs_duplicate_of_qs_sol',0)} 份、QB SOL 拆分本 {skip_cnt.get('qb_sol_duplicate_of_qs_sol',0)} 份、LessonWS 普通学生版 {skip_cnt.get('lessonws_plain_duplicate_of_te',0)} 份、LessonWS Guided 版 {skip_cnt.get('lessonws_guided_duplicate_of_te',0)} 份、Remedial SE 学生版 {skip_cnt.get('remedial_se_duplicate_of_te',0)} 份、临时锁 {skip_cnt.get('temp_lock',0)} 份。（最终末级目录以 parse_5a_tr.py 生成的 full_book chapter_tree 为准。）",
        "",
    ]
    total_q = 0
    for m_idx, (mod, mod_title) in enumerate(MODULES, 1):
        mod_sources = [s for s in sources if s["module"] == mod]
        q_sources = [s for s in mod_sources if s["role"] == "question"]
        lines.append(f"- {mod_title}")
        for q_idx, qs in enumerate(q_sources, 1):
            total_q += 1
            lines.append(f"  - {m_idx:02d}.{q_idx:02d} {qs['leaf_title'] or qs['label']}")
    lines.append("")
    lines.append(f"合计：**{len(MODULES)} 个一级模块，{total_q} 个 question 源文档**（末级叶子以解析后 chapter_tree 为准）。")
    with open(OUT_CAT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    role_cnt = collections.Counter(s["role"] for s in sources)
    mod_cnt = collections.Counter(s["module"] for s in sources)
    print(f"Wrote {OUT_JSON} and {OUT_CAT}")
    print(f"Sources: {len(sources)} | Roles: {dict(role_cnt)}")
    print(f"Modules: {dict(mod_cnt)}")
    print(f"Skipped: {dict(skip_cnt)} total={len(skipped)}")
    print(f"Archives: {len(archives)}")


if __name__ == "__main__":
    main()
