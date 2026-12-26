# -*- coding: utf-8 -*-
"""Inventory, deduplicate, and generate books/5B_TR/sources.json and CATALOG.md.

Source: Pearson HKDSE Mathematics in Action (3E) teacher resources, Book 5B (English).
ALL 10 modules, authoritative single-source selection:
  - QB uses Qs_SOL only (Qs and SOL standalone duplicates excluded).
  - Lesson Worksheets use TE (+Ans) only (Guided and plain student editions excluded).
  - Remedial Worksheets use TE only (SE student editions excluded).
  - PDF counterparts of .docx files and already-extracted .zip archives are skipped.
"""
import collections
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_ROOT_REL = "docs/培生 高中數學與生活【教师资源 英文版】/培生 高中數學與生活【教师资源 英文版】5B"
SRC_ROOT = os.path.join(ROOT, SRC_ROOT_REL)
OUT_DIR = os.path.join(ROOT, "books", "5B_TR")
OUT_JSON = os.path.join(OUT_DIR, "sources.json")
OUT_CAT = os.path.join(OUT_DIR, "CATALOG.md")

MODULES = [
    ("cont_kit", "01 Continuous Assessment Kit"),
    ("term_exam", "02 Final Exam Papers"),
    ("qb", "03 Question Bank"),
    ("adv_mcq", "04 Advanced MCQ Training"),
    ("exam_focus", "05 Exam Focus Plus"),
    ("cross_mcq", "06 Cross-topic MCQ Training"),
    ("add_rev", "07 Additional Revision Exercises"),
    ("worksheets", "08 Basic and Enhanced Worksheets"),
    ("lesson_ws", "09 Lesson Worksheets"),
    ("remedial", "10 Remedial Worksheets"),
]
MOD_TITLES = dict(MODULES)

# Verified directly from real 5B docx headers (QB Qs_SOL § headings,
# Section Quiz titles, BasicWS & LessonWS header tables).
CH_TITLES = {
    "07": "Chapter 7 Equations of Circles",
    "08": "Chapter 8 Locus",
    "09": "Chapter 9 Measures of Dispersion",
    "10": "Chapter 10 Permutation and Combination",
    "11": "Chapter 11 More about Probability",
}

SEC_TITLES = {
    "7.1": "Equations of Circles",
    "7.2": "More about Equations of Circles",
    "7.3": "Intersection between a Straight Line and a Circle",
    "8.2": "Sketch and Description of a Locus",
    "8.3": "Algebraic Equation of a Locus",
    "9.2": "Range and Inter-quartile Range",
    "9.3": "Box-and-Whisker Diagram",
    "9.4": "Standard Deviation",
    "9.5": "Comparing Dispersions Using Appropriate Measures",
    "9.6": "Applications of Standard Deviation",
    "9.7": "Effects of Data Change on Measures of Dispersion",
    "10.1": "Basic Principles of Counting",
    "10.2": "Permutation",
    "10.3": "Combination",
    "11.1": "Set Language",
    "11.2": "Using Set Language in Probability",
    "11.3": "Addition Law of Probability",
    "11.4": "Multiplication Law of Probability for Independent Events",
    "11.5": "Conditional Probability and Multiplication Law of Probability for Dependent Events",
    "11.6": "Using Permutation and Combination to Solve Probability Problems",
}

SEC_SHORT = {
    "7.3": "Intersection of a Straight Line and a Circle",
    "9.5": "Comparing Dispersions Using Appropriate Measures",
    "9.7": "Effects of Data Change on Measures of Dispersion",
    "11.4": "Multiplication Law for Independent Events",
    "11.5": "Conditional Probability & Dependent Events",
    "11.6": "Using Permutation & Combination in Probability",
}


def SEC(code: str) -> str:
    return SEC_SHORT.get(code, SEC_TITLES.get(code, code))


def _long(path: str) -> str:
    ab = os.path.abspath(path)
    return ("\\\\?\\" + ab) if len(ab) > 240 and not ab.startswith("\\\\?\\") else path


def md5_file(path: str) -> str:
    h = hashlib.md5()
    with open(_long(path), "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def find_module_folders() -> dict:
    want = {
        "cont_kit": "12-",
        "term_exam": "13-",
        "qb": "14-",
        "adv_mcq": "15-",
        "exam_focus": "16-",
        "cross_mcq": "19-",
        "add_rev": "23-",
        "worksheets": "24-",
        "lesson_ws": "25-",
        "remedial": "26-",
    }
    out = {}
    for name in os.listdir(SRC_ROOT):
        full = os.path.join(SRC_ROOT, name)
        if not os.path.isdir(full):
            continue
        for key, pref in want.items():
            if name.startswith(pref):
                out[key] = full
    return out


def list_docx(folder: str) -> list[str]:
    res = []
    for dp, _, fns in os.walk(folder):
        for fn in sorted(fns):
            if fn.startswith(("~$", ".~")):
                continue
            if fn.lower().endswith(".docx"):
                res.append(os.path.join(dp, fn))
    return res


def rel_of(full: str) -> str:
    return os.path.relpath(full, SRC_ROOT).replace("\\", "/")


def full_sec_code(ch_int: int, suffix: str) -> str:
    if "_" in suffix:
        parts = [f"{ch_int}.{int(p)}" for p in suffix.split("_") if p.isdigit()]
        return "&".join(parts)
    if "&" in suffix:
        parts = [f"{ch_int}.{int(p)}" for p in suffix.split("&") if p.isdigit()]
        return "&".join(parts)
    m = re.match(r"^0*(\d+)([A-Z]{0,2})$", suffix)
    if not m:
        return suffix
    return f"{ch_int}.{m.group(1)}{m.group(2)}"


def ws_leaf(tier: str, code: str) -> str:
    if "&" in code:
        parts = code.split("&")
        titles = " & ".join(SEC(p) for p in parts)
        base = f"{tier} · {code}"
        cand = f"{base} {titles}"
        return cand if len(cand) <= 60 else base
    title = SEC(code)
    base = f"{tier} · {code}"
    cand = f"{base} {title}"
    return cand if len(cand) <= 60 else base


def quiz_leaf(label: str) -> str:
    chm = re.search(r"5B(\d\d)", label)
    ch_int = int(chm.group(1)) if chm else 0
    m = re.search(r"Section (.+?) Quiz", label)
    if m:
        raw_code = m.group(1).strip()
        sec = full_sec_code(ch_int, raw_code)
        if "&" in sec:
            base = f"Section Quiz {sec}"
            cand = f"{base} Standard Deviation & Comparing Dispersions"
            return cand if len(cand) <= 60 else base
        if sec in SEC_TITLES:
            base = f"Section Quiz {sec}"
            cand = f"{base} {SEC(sec)}"
            return cand if len(cand) <= 60 else base
        return f"Section Quiz {sec}"
    if "_Test" in label:
        return f"Chapter Test {ch_int}"
    return label


def humanize_topic(s: str) -> str:
    s = re.sub(r"^(KS4|RemedialWS)_\d+_", "", s)
    s = re.sub(r"_SE_e$|_TE_e$|_e-1$|_TE_e-1$", "", s)
    s = s.replace("-", " ")
    s = re.sub(r"\s+NF$", "", s)
    s = s.replace("Non mutually", "Non-mutually")
    return s.strip()


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    folders = find_module_folders()
    print("Module folders:")
    for k, v in folders.items():
        print(" ", k, os.path.basename(v))

    sources = []
    skipped = []
    archives = []
    all_pdfs = []

    for dp, _, fns in os.walk(SRC_ROOT):
        for fn in sorted(fns):
            full = os.path.join(dp, fn)
            if fn.lower().endswith(".zip"):
                stem = os.path.splitext(fn)[0]
                if os.path.isdir(os.path.join(dp, stem)):
                    skipped.append({"path": rel_of(full), "reason": "zip_already_extracted"})
                else:
                    archives.append({"path": rel_of(full), "reason": "needs_extract"})
            elif fn.lower().endswith(".pdf"):
                all_pdfs.append(full)
            elif fn.startswith(("~$", ".~")):
                skipped.append({"path": rel_of(full), "reason": "temp_lock"})

    if archives:
        raise RuntimeError(f"Unextracted zip archives found: {archives}")

    docx_basenames = set()
    for dp, _, fns in os.walk(SRC_ROOT):
        for fn in fns:
            if fn.lower().endswith(".docx") and not fn.startswith(("~$", ".~")):
                docx_basenames.add(os.path.splitext(fn)[0])

    pdf_by_stem = {}
    for dp, _, fns in os.walk(SRC_ROOT):
        for fn in fns:
            if fn.lower().endswith(".pdf"):
                pdf_by_stem.setdefault(os.path.splitext(fn)[0], []).append(os.path.join(dp, fn))

    def add_source(mod, role, full, leaf_title=None, sort_key="", pair_key=""):
        label = os.path.splitext(os.path.basename(full))[0]
        sub_dir = os.path.relpath(os.path.dirname(full), folders[mod]).replace("\\", "/")
        cands = pdf_by_stem.get(label, [])
        twin = next((c for c in cands if os.path.dirname(c) == os.path.dirname(full)), cands[0] if cands else None)
        sources.append({
            "key": "",
            "module": mod,
            "module_title": MOD_TITLES[mod],
            "sub_dir": sub_dir,
            "role": role,
            "chapter": mod,
            "label": label,
            "leaf_title": leaf_title,
            "pair_key": pair_key,
            "path": rel_of(full),
            "twin_pdf": rel_of(twin) if twin else None,
            "md5": md5_file(full),
            "_sort": sort_key,
        })

    # ---------- 01 Continuous Assessment Kit ----------
    mod = "cont_kit"
    items = []
    for full in list_docx(folders[mod]):
        fn = os.path.basename(full)
        role = "solution" if "_Marking" in fn else "question"
        mch = re.search(r"5B(\d\d)_", fn)
        ch = int(mch.group(1)) if mch else 99
        is_test = "_Test" in fn
        msec = re.search(r"Section (.+?) Quiz", fn)
        sec = msec.group(1) if msec else "99"
        sec_num = int(re.match(r"(\d+)", sec).group(1)) if re.match(r"(\d+)", sec) else 99
        sk = (ch, 1 if is_test else 0, sec_num, sec, 0 if role == "question" else 1, fn)
        items.append((sk, role, full))
    for sk, role, full in sorted(items):
        stem = os.path.splitext(os.path.basename(full))[0]
        leaf = quiz_leaf(stem) if role == "question" else None
        pk = re.sub(r"_Marking$", "", stem)
        add_source(mod, role, full, leaf, str(sk), pair_key=pk)

    # ---------- 02 Final Exam Papers ----------
    mod = "term_exam"
    items = []
    for full in list_docx(folders[mod]):
        fn = os.path.basename(full)
        role = "solution" if "_Marking" in fn else "question"
        yr = 2026 if "2026" in full else 2025
        paper = 2 if "PaperII" in fn else 1
        sk = (yr, paper, 0 if role == "question" else 1, fn)
        items.append((sk, role, full, yr, paper))
    for sk, role, full, yr, paper in sorted(items):
        leaf = f"Final Exam {yr} Paper {'II' if paper == 2 else 'I'}" if role == "question" else None
        add_source(mod, role, full, leaf, str(sk), pair_key=f"{yr}_P{paper}")

    # ---------- 03 Question Bank (Qs_SOL only) ----------
    mod = "qb"
    for full in sorted(list_docx(folders[mod])):
        fn = os.path.basename(full)
        if "_Qs_SOL_" in fn:
            ch = re.search(r"QBW_5B(\d\d)", fn).group(1)
            add_source(mod, "question", full, CH_TITLES[ch], ch, pair_key=f"5B{ch}")
        elif "_Qs_" in fn:
            skipped.append({"path": rel_of(full), "reason": "qb_qs_duplicate_of_qs_sol"})
        elif "_SOL_" in fn:
            skipped.append({"path": rel_of(full), "reason": "qb_sol_duplicate_of_qs_sol"})
        else:
            skipped.append({"path": rel_of(full), "reason": "qb_unknown"})

    # ---------- 04 Advanced MCQ & 06 Cross-topic MCQ ----------
    for mod in ("adv_mcq", "cross_mcq"):
        items = []
        for full in list_docx(folders[mod]):
            fn = os.path.basename(full)
            if "_Qs_" in fn:
                role = "question"
            elif "Answers" in fn or "_Ans_" in fn:
                role = "answer"
            elif "_Sol_" in fn or "Solutions" in fn:
                role = "solution"
            else:
                role = "question"
            if "5B07_08" in fn:
                chkey = "0708"; chn = 7
            else:
                mch = re.search(r"5B(\d\d)", fn)
                chkey = mch.group(1) if mch else "99"
                chn = int(chkey) if chkey.isdigit() else 99
            sk = (chn, {"question": 0, "answer": 1, "solution": 2}[role], fn)
            items.append((sk, role, full, chkey))
        for sk, role, full, chkey in sorted(items):
            leaf = None
            if role == "question":
                leaf = (
                    "Chapters 7 & 8 Equations of Circles and Locus"
                    if chkey == "0708"
                    else CH_TITLES.get(chkey, chkey)
                )
            add_source(mod, role, full, leaf, str(sk), pair_key=f"5B{chkey}")

    # ---------- 05 Exam Focus Plus ----------
    mod = "exam_focus"
    items = []
    for full in list_docx(folders[mod]):
        fn = os.path.basename(full)
        role = "solution" if "FullSol" in fn else "question"
        if "5B07_5B08" in fn:
            chkey = "0708"; chn = 7
        else:
            mch = re.search(r"5B(\d\d)", fn)
            chkey = mch.group(1) if mch else "99"
            chn = int(chkey) if chkey.isdigit() else 99
        sk = (chn, 0 if role == "question" else 1, fn)
        items.append((sk, role, full, chkey))
    for sk, role, full, chkey in sorted(items):
        leaf = (
            "Chapters 7 & 8 Equations of Circles and Locus"
            if chkey == "0708"
            else CH_TITLES.get(chkey, chkey)
        ) if role == "question" else None
        add_source(mod, role, full, leaf, str(sk), pair_key=f"5B{chkey}")

    # ---------- 07 Additional Revision Exercises ----------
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
        ch = re.search(r"5B(\d\d)", fn).group(1)
        sk = (int(ch), {"question": 0, "answer": 1, "solution": 2}[role], fn)
        items.append((sk, role, full, ch))
    for sk, role, full, ch in sorted(items):
        leaf = CH_TITLES[ch] if role == "question" else None
        add_source(mod, role, full, leaf, str(sk), pair_key=f"5B{ch}")

    # ---------- 08 Basic and Enhanced Worksheets ----------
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
        ch = re.search(r"5B(\d\d)", fn).group(1)
        m = re.search(r"WS_5B\d\d_(.+?)e(?:\.docx)?$", fn)
        seccode = m.group(1) if m else fn
        sk = (0 if tier == "Basic" else 1, int(ch), seccode, {"question": 0, "answer": 1, "solution": 2}[role], fn)
        items.append((sk, role, full, tier, seccode))
    for sk, role, full, tier, seccode in sorted(items):
        ch_str = re.search(r"5B(\d\d)", os.path.basename(full)).group(1)
        ch_int = int(ch_str)
        leaf = ws_leaf(tier, full_sec_code(ch_int, seccode)) if role == "question" else None
        add_source(mod, role, full, leaf, str(sk), pair_key=f"{tier}_5B{ch_str}")

    # ---------- 09 Lesson Worksheets (TE + Ans only) ----------
    mod = "lesson_ws"
    items = []
    for full in list_docx(folders[mod]):
        fn = os.path.basename(full)
        rel = rel_of(full)
        if "[Guided]" in fn:
            skipped.append({"path": rel, "reason": "lessonws_guided_duplicate_of_te"})
            continue
        if fn.endswith("_TE.docx"):
            role = "question"
            ch = re.search(r"5B(\d\d)", fn).group(1)
            m = re.search(r"LessonWS_5B\d\d_(.+?)e_TE\.docx$", fn)
            code = m.group(1) if m else fn
            sk = (int(ch), code, 0, fn)
            items.append((sk, role, full, ch, code))
        elif fn.endswith("_Ans_e.docx"):
            role = "answer"
            ch = re.search(r"5B(\d\d)", fn).group(1)
            sk = (int(ch), "zzzz", 1, fn)
            items.append((sk, role, full, ch, None))
        else:
            skipped.append({"path": rel, "reason": "lessonws_plain_duplicate_of_te"})
    for sk, role, full, ch, code in sorted(items):
        leaf = None
        pk = f"5B{ch}"
        if role == "question":
            ch_int = int(ch)
            fc = full_sec_code(ch_int, code)
            title = SEC(fc)
            cand = f"Worksheet {fc} {title}"
            leaf = cand if len(cand) <= 60 else f"Worksheet {fc}"
            pk = f"5B{ch}_{fc}"
        add_source(mod, role, full, leaf, str(sk), pair_key=pk)

    # ---------- 10 Remedial Worksheets (TE only) ----------
    mod = "remedial"
    items = []
    for full in list_docx(folders[mod]):
        fn = os.path.basename(full)
        if "_TE_" not in fn:
            skipped.append({"path": rel_of(full), "reason": "remedial_se_duplicate_of_te"})
            continue
        m = re.search(r"(?:KS4|RemedialWS)_(\d+)_", fn)
        num = int(m.group(1)) if m else 9999
        topic = humanize_topic(os.path.splitext(fn)[0])
        if len(topic) > 58:
            topic = (
                topic.replace("Conditional Probability and Multiplication Law of Probability for Dependent Events",
                              "Conditional Probability & Dependent Events")
                     .replace("Mutually Exclusive Events and Non-mutually Exclusive Events",
                              "Mutually Exclusive & Non-mutually Exclusive Events")
                     .replace("Determine whether a Point Lies Outside Inside or On a Circle",
                              "Position of a Point Relative to a Circle")
            )
        sk = (num, fn)
        items.append((sk, full, topic))
    for sk, full, topic in sorted(items):
        add_source(mod, "question", full, topic, str(sk), pair_key=os.path.splitext(os.path.basename(full))[0])

    # PDFs: skip those with docx counterpart
    for full in all_pdfs:
        stem = os.path.splitext(os.path.basename(full))[0]
        if stem in docx_basenames:
            skipped.append({"path": rel_of(full), "reason": "docx_counterpart"})
        else:
            raise RuntimeError(f"Unique PDF without docx counterpart: {rel_of(full)}")

    # MD5 dedup within (module, role)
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

    counters = collections.Counter()
    for s in sources:
        counters[s["module"]] += 1
        safe = re.sub(r"[^A-Za-z0-9_]+", "_", s["label"])[:60].strip("_")
        s["key"] = f"{s['module']}_{counters[s['module']]:03d}_{safe}"
        s.pop("_sort", None)

    cfg = {
        "book_id": "5B_TR",
        "book_name": "培生 高中數學與生活【教师资源 英文版】 5B",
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

    for mod in [m for m, _ in MODULES]:
        mod_sources = [s for s in sources if s["module"] == mod]
        ws_mod = os.path.join(ROOT, "workspaces", "5B_TR", mod)
        os.makedirs(ws_mod, exist_ok=True)
        sub_cfg = {k: v for k, v in cfg.items() if k not in ("sources", "skipped", "archives")}
        sub_cfg["workspace_dir"] = f"workspaces/5B_TR/{mod}"
        sub_cfg["sources"] = [{k: v for k, v in s.items()} for s in mod_sources]
        with open(os.path.join(ws_mod, "sources_mod.json"), "w", encoding="utf-8") as f:
            json.dump(sub_cfg, f, ensure_ascii=False, indent=2)

    skip_cnt = collections.Counter(s["reason"] for s in skipped)
    lines = [
        "# 培生 高中數學與生活【教师资源 英文版】 5B",
        "",
        "学科：DSE > 必修数学（`subject_id=9`）",
        "",
        "顶层版本含册次与语言，下级章节不重复 `5B`/`_E`/`_ENG` 或文件夹套娃名；章节与小节标题均直接从真实 docx 题头核实（Question Bank §标题、Section Quiz 标题行、LessonWS/BasicWS 抬头表）。",
        f"已排除（skipped={len(skipped)}）：PDF 同名 docx 对 {skip_cnt.get('docx_counterpart',0)} 份、已解压 zip {skip_cnt.get('zip_already_extracted',0)} 份、QB Qs 拆分本 {skip_cnt.get('qb_qs_duplicate_of_qs_sol',0)} 份、QB SOL 拆分本 {skip_cnt.get('qb_sol_duplicate_of_qs_sol',0)} 份、LessonWS 普通学生版 {skip_cnt.get('lessonws_plain_duplicate_of_te',0)} 份、LessonWS Guided 版 {skip_cnt.get('lessonws_guided_duplicate_of_te',0)} 份、Remedial SE 学生版 {skip_cnt.get('remedial_se_duplicate_of_te',0)} 份、临时锁 {skip_cnt.get('temp_lock',0)} 份。（最终末级目录以 parse_5b_tr.py 生成的 full_book chapter_tree 为准。）",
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
    lines.append(f"合计：**{len(MODULES)} 个一级模块，{total_q} 个 question 源文档**（Question Bank 解析后按 § 小节拆分为 20 个末级节点）。")
    with open(OUT_CAT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    role_cnt = collections.Counter(s["role"] for s in sources)
    mod_cnt = collections.Counter(s["module"] for s in sources)
    print(f"Wrote {OUT_JSON} and {OUT_CAT}")
    print(f"Sources: {len(sources)} | Roles: {dict(role_cnt)}")
    print(f"Modules: {dict(mod_cnt)}")
    print(f"Skipped: {dict(skip_cnt)} total={len(skipped)}")


if __name__ == "__main__":
    main()
