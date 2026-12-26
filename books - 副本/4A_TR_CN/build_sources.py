# -*- coding: utf-8 -*-
"""Inventory, deduplicate, and generate books/4A_TR_CN/sources.json and CATALOG.md.

Book: 培生 高中數學與生活【教师资源 中文版】 4A (book_id = 4A_TR_CN)
Includes all 9 modules:
  01 持續評核試卷套 (cont_assess)
  02 期中期末考試卷 (term_exam)
  03 題目庫 (qb)
  04 進階 MCQ 特訓班 (adv_mcq)
  05 跨課題 MCQ 特訓班 (cross_mcq)
  06 額外重温練習 (add_rev)
  07 鞏固及強化工作紙 (basic_enhanced)
  08 課堂工作紙 (lesson_ws)
  09 補底工作紙 (remedial)

Excludes:
  - PDF counterparts (all 396 PDFs have docx counterparts; native PDFs are reused for crisp page rendering)
  - LessonWS student & Guide variants (TE teacher edition is the superset)
  - Remedial student editions & cross-chapter MD5-identical TE duplicates (51 unique TE sheets kept)
  - Question Bank solutions-only SOL docs (Qs_SOL is the canonical marked source)
"""
import collections
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOK_ID = "4A_TR_CN"
BOOK_NAME = "培生 高中數學與生活【教师资源 中文版】 4A"
SERIES = "培生 高中數學與生活【教师资源 中文版】"
SRC_ROOT_REL = "docs/培生 高中數學與生活【教师资源 中文版】/培生 高中數學與生活【教师资源 中文版】4A"
SRC_ROOT = os.path.join(ROOT, SRC_ROOT_REL)
OUT_DIR = os.path.join(ROOT, "books", BOOK_ID)
OUT_JSON = os.path.join(OUT_DIR, "sources.json")
OUT_CAT = os.path.join(OUT_DIR, "CATALOG.md")

# (module_key, module_title, top_folder_prefix)
MODULES = [
    ("cont_assess", "01 持續評核試卷套", "25-"),
    ("term_exam", "02 期中期末考試卷", "26-"),
    ("qb", "03 題目庫", "27-"),
    ("adv_mcq", "04 進階 MCQ 特訓班", "12-"),
    ("cross_mcq", "05 跨課題 MCQ 特訓班", "10-"),
    ("add_rev", "06 額外重温練習", "22-"),
    ("basic_enhanced", "07 鞏固及強化工作紙", "23-"),
    ("lesson_ws", "08 課堂工作紙", "24-"),
    ("remedial", "09 補底工作紙", "21-"),
]

CH_TITLES = {
    1: "一元二次方程(一)",
    2: "一元二次方程(二)",
    3: "函數及其圖像",
    4: "直線的方程",
    5: "續多項式",
}

SEC_TITLES = {
    "1.1": "1.1 實數系",
    "1.2": "1.2 利用因式法解二次方程",
    "1.3": "1.3 利用二次公式解二次方程",
    "1.4": "1.4 利用圖解法解二次方程",
    "1.5": "1.5 二次方程的應用題",
    "2.1": "2.1 二次方程的根的性質",
    "2.2": "2.2 利用已知根來建立二次方程",
    "2.3": "2.3 根與係數的關係",
    "2.4": "2.4 複數系",
    "3.1": "3.1 函數簡介",
    "3.2": "3.2 函數的記法",
    "3.3": "3.3 一些常見的函數及其圖像",
    "3.4": "3.4 二次函數的極值",
    "4.1": "4.1 斜率和傾角",
    "4.2": "4.2 直線的方程",
    "4.3": "4.3 直線方程的一般式",
    "4.4": "4.4 兩直線相交的各種情況",
    "5.1": "5.1 重温多項式",
    "5.2": "5.2 多項式的除法",
    "5.3": "5.3 餘式定理",
    "5.4": "5.4 因式定理",
    "5.5": "5.5 多項式的 H.C.F. 和 L.C.M.",
    "5.6": "5.6 有理函數及其運算",
}
SEC_ORDER = list(SEC_TITLES.keys())

# Verified directly from each RemedialWS_*_TE_c.pdf header
REMEDIAL_TITLES = {
    6: "多項式(一)",
    7: "多項式(二)",
    8: "多項式(三)",
    9: "因式分解(一)",
    10: "因式分解(二)",
    11: "因式分解(三)",
    12: "因式分解(四)",
    13: "因式分解(五)",
    14: "因式分解(六)",
    15: "代數分式(一)",
    16: "代數分式(二)",
    17: "代入法",
    18: "公式",
    20: "二元一次方程的圖像",
    22: "解聯立二元一次方程(二)",
    23: "解聯立二元一次方程(三)",
    29: "分母有理化",
    30: "二次不盡根的最簡形式",
    31: "二次不盡根的加法和減法",
    32: "二次不盡根的乘法和除法",
    33: "一元一次不等式",
    60: "坐標簡介(二)",
    63: "直線的坐標幾何(一)",
    64: "直線的坐標幾何(二)",
    65: "直線的坐標幾何(三)",
    66: "直線的坐標幾何(四)",
    67: "直線的坐標幾何(五)",
    68: "直線的坐標幾何(六)",
    97: "數系",
    98: "複數(一)",
    99: "複數(二)",
    100: "解一元二次方程(一)",
    101: "解一元二次方程(二)",
    102: "解一元二次方程(三)",
    103: "二次方程的根的性質",
    104: "二次方程兩根的和及積",
    105: "函數的值",
    106: "二次函數的圖像",
    107: "配方法",
    108: "求二次函數的極值",
    109: "多項式(四)",
    110: "多項式(五)",
    111: "多項式(六)",
    112: "餘式定理",
    113: "因式定理",
    114: "有理函數的運算",
    145: "直線的坐標幾何(七)",
    146: "求直線的方程(一)",
    147: "求直線的方程(二)",
    148: "求直線的方程(三)",
    149: "直線的特徵",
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


def chapter_of(label: str):
    m = re.search(r"4A0([1-5])", label)
    return int(m.group(1)) if m else None


def classify(mod: str, label: str, rel_path: str):
    if mod == "cont_assess":
        pair = re.sub(r"_Marking$", "", label)
        if label.endswith("_Marking"):
            return "solution", pair
        return "question", pair
    if mod == "term_exam":
        m_year = re.search(r"Term-Exam_(20\d\d)", rel_path) or re.search(r"_(20\d\d)_C$", label)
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
        if re.search(r"_Qs_SOL_|_QS_SOL_", label):
            return "solution", pair
        if re.search(r"_SOL_", label):
            return "exclude:qb_sol_only_duplicate", ""
        return "question", pair
    if mod in ("adv_mcq", "cross_mcq"):
        ch = chapter_of(label)
        pair = f"4A0{ch}" if ch else label
        if "_Answers_" in label or label.endswith("_Answers"):
            return "answer", pair
        if "_Solutions_" in label or label.endswith("_Solutions"):
            return "solution", pair
        return "question", pair
    if mod == "add_rev":
        m = re.search(r"Add_Rev_4A0([1-5])", label)
        ch = int(m.group(1)) if m else None
        pair = f"4A0{ch}" if ch else label
        if label.endswith("_Ans_c"):
            return "answer", pair
        if label.endswith("_Sol_c"):
            return "solution", pair
        return "question", pair
    if mod == "basic_enhanced":
        tier = "Enhanced" if "EnhancedWS" in label else "Basic"
        ch = chapter_of(label)
        pair = f"{tier}_4A0{ch}" if ch else label
        if label.endswith("_Ans_c"):
            return "answer", pair
        if label.endswith("_Sol_c"):
            return "solution", pair
        return "question", pair
    if mod == "lesson_ws":
        ch = chapter_of(label)
        if label.endswith("_Ans_c"):
            return "answer", f"4A0{ch}" if ch else label
        if "[Guide]" in label:
            return "exclude:lesson_guide_duplicate", ""
        if label.endswith("_TE"):
            m = re.search(r"_(\d+)c_TE$", label)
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
            return f"分段小測 {ch}.{m.group(1)}"
        if "_Test" in label:
            return f"第{ch}章 每章測驗"
    elif mod == "term_exam":
        m_year = re.search(r"Term-Exam_(20\d\d)", sub_dir) or re.search(r"_(20\d\d)_C$", label)
        year = m_year.group(1) if m_year else "?"
        m_paper = re.search(r"Paper(I{1,3}|II)", label)
        paper = m_paper.group(1) if m_paper else "?"
        zh_paper = {"I": "卷一", "II": "卷二", "III": "卷三"}.get(paper, f"卷{paper}")
        return f"{year} 年度上學期試卷 {zh_paper}"
    elif mod == "qb":
        return None  # per-section leaves (23), generated by parser
    elif mod in ("adv_mcq", "cross_mcq", "add_rev"):
        return f"第{ch}章 {CH_TITLES.get(ch, '')}".strip()
    elif mod == "basic_enhanced":
        tier_zh = "強化" if "EnhancedWS" in label else "鞏固"
        m = re.search(r"_(\d+)c$", label)
        secnum = int(m.group(1)) if m else 0
        return f"{tier_zh} · {ch}.{secnum}"
    elif mod == "lesson_ws":
        m = re.search(r"_(\d+)c_TE$", label)
        secnum = int(m.group(1)) if m else 0
        return SEC_TITLES.get(f"{ch}.{secnum}", f"{ch}.{secnum}")
    elif mod == "remedial":
        m = re.match(r"RemedialWS_(\d+)_", label)
        if m:
            num = int(m.group(1))
            return f"{num} {REMEDIAL_TITLES.get(num, label)}"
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
        m = re.search(r"_(\d+)c$", label)
        secnum = int(m.group(1)) if m else 0
        if role in ("answer", "solution"):
            secnum = 90
        return (tier, ch, secnum, label)
    if mod == "lesson_ws":
        m = re.search(r"_(\d+)c", label)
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

    layout = {mod: top_folder(prefix) for mod, _, prefix in MODULES}

    for mod, mod_title, _ in MODULES:
        root_dir = os.path.join(SRC_ROOT, layout[mod])
        # Collect all docx stems across the module (some modules put PDFs in root and docx in subdirs)
        all_docx_stems = set()
        pdf_by_stem = {}
        for dirpath, _, filenames in os.walk(root_dir):
            for fn in filenames:
                ext = os.path.splitext(fn)[1].lower()
                st = os.path.splitext(fn)[0]
                if ext == ".docx" and not fn.startswith(("~$", ".~")):
                    all_docx_stems.add(st)
                elif ext == ".pdf":
                    pdf_by_stem.setdefault(st, os.path.relpath(os.path.join(dirpath, fn), SRC_ROOT).replace("\\", "/"))

        candidates = []
        seen_md5 = {}
        seen_rem_num = {}
        for dirpath, _, filenames in os.walk(root_dir):
            for fn in sorted(filenames):
                ext = os.path.splitext(fn)[1].lower()
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, SRC_ROOT).replace("\\", "/")
                if fn.startswith(("~$", ".~")):
                    skipped.append({"path": rel, "reason": "temp_lock"})
                    continue
                if ext == ".pdf":
                    st = os.path.splitext(fn)[0]
                    if st in all_docx_stems or any(st.endswith("_" + d) for d in all_docx_stems):
                        skipped.append({"path": rel, "reason": "pdf_docx_counterpart"})
                    else:
                        raise RuntimeError(f"Unique PDF without docx counterpart: {rel}")
                    continue
                if ext != ".docx":
                    skipped.append({"path": rel, "reason": f"other_ext{ext}"})
                    continue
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
                if mod == "remedial":
                    if pair in seen_rem_num:
                        skipped.append({"path": rel, "reason": "remedial_pair_duplicate", "duplicate_of": seen_rem_num[pair]})
                        continue
                    seen_rem_num[pair] = rel
                sub_dir = os.path.relpath(dirpath, root_dir).replace("\\", "/")
                if sub_dir == ".":
                    sub_dir = ""
                # Record matching publisher native PDF if present (for ultra-fast crisp rendering)
                native_pdf = pdf_by_stem.get(label)
                if not native_pdf:
                    for pst, prel in pdf_by_stem.items():
                        if pst.endswith("_" + label):
                            native_pdf = prel
                            break
                candidates.append((sort_key_for(mod, label, sub_dir, role), role, pair, label, sub_dir, rel, digest, native_pdf))

        candidates.sort(key=lambda x: (x[0], {"question": 0, "answer": 1, "solution": 2}[x[1]], x[3]))
        for idx, (_, role, pair, label, sub_dir, rel, digest, native_pdf) in enumerate(candidates, 1):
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
                "native_pdf": native_pdf,
                "md5": digest,
            })

    mod_meta = {m: t for m, t, _ in MODULES}
    cfg = {
        "book_id": BOOK_ID,
        "book_name": BOOK_NAME,
        "series": SERIES,
        "category": "教师资源 中文版",
        "subject_id": 9,
        "subject_name": "必修数学",
        "base_dir": SRC_ROOT_REL,
        "meta": {
            "module_order": [m for m, _, _ in MODULES],
            "module_titles": mod_meta,
            "chapter_titles": CH_TITLES,
            "section_titles": SEC_TITLES,
            "remedial_titles": REMEDIAL_TITLES,
        },
        "skipped": skipped,
        "sources": sources,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

    skip_cnt = collections.Counter(s["reason"] for s in skipped)
    excl = (
        f"已排除：PDF 同名對應件 {skip_cnt.get('pdf_docx_counterpart', 0)} 份（docx 優先，原廠 PDF 復用於 3x 頁面渲染）、"
        f"課堂工作紙學生版 {skip_cnt.get('lesson_student_duplicate', 0)} 份與 Guide 版 {skip_cnt.get('lesson_guide_duplicate', 0)} 份（TE 教師版作權威源）、"
        f"補底工作紙學生版 {skip_cnt.get('remedial_student_duplicate', 0)} 份（TE 教師版作權威源）、"
        f"題目庫純解析版 SOL {skip_cnt.get('qb_sol_only_duplicate', 0)} 份（Qs_SOL 標記版作權威源）、"
        f"跨章節 MD5 完全重複 {skip_cnt.get('identical_content', 0)} 份、臨時鎖文件 {skip_cnt.get('temp_lock', 0)} 份。"
    )
    cat_lines = [
        f"# {BOOK_NAME}",
        "",
        "学科：DSE > 必修数学（`subject_id=9`）",
        "",
        "以下为拟录题完整两级章节目录（顶层版本已含册次与语言，下级章节不含 `4A` / `_C` / `_CHI` / `HKDSE_MIA` 文件名前缀套娃名）。章节、小节及補底工作紙标题均直接从真实文档提取核实。",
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
        else:
            q_sources = [s for s in sources if s["module"] == mod and s["role"] == "question"]
            for q_idx, qs in enumerate(q_sources, 1):
                total_leaves += 1
                cat_lines.append(f"  - {m_idx:02d}.{q_idx:02d} {qs['leaf_title']}")
        ws_mod = os.path.join(ROOT, "workspaces", BOOK_ID, mod)
        os.makedirs(ws_mod, exist_ok=True)
        sub_cfg = {k: v for k, v in cfg.items() if k not in ("sources", "skipped")}
        sub_cfg["workspace_dir"] = f"workspaces/{BOOK_ID}/{mod}"
        sub_cfg["sources"] = [s for s in sources if s["module"] == mod]
        with open(os.path.join(ws_mod, "sources_mod.json"), "w", encoding="utf-8") as f:
            json.dump(sub_cfg, f, ensure_ascii=False, indent=2)

    cat_lines.append("")
    cat_lines.append(f"合计：**{len(MODULES)} 个一级模块，{total_leaves} 个末级节点**。")
    with open(OUT_CAT, "w", encoding="utf-8") as f:
        f.write("\n".join(cat_lines) + "\n")

    role_cnt = collections.Counter(s["role"] for s in sources)
    mod_cnt = collections.Counter(s["module"] for s in sources)
    native_ok = sum(1 for s in sources if s.get("native_pdf"))
    print(f"Wrote {OUT_JSON} and {OUT_CAT}")
    print(f"Sources: {len(sources)} (native_pdf matched: {native_ok}/{len(sources)}) | Roles: {dict(role_cnt)} | Leaves: {total_leaves}")
    print(f"Modules: {dict(mod_cnt)}")
    print(f"Skipped: {dict(skip_cnt)}")
    qcnt = collections.Counter(s["module"] for s in sources if s["role"] == "question")
    print(f"Question docs per module: {dict(qcnt)}")
    dup_leaf = [t for t, c in collections.Counter((s["module"], s["leaf_title"]) for s in sources if s["role"] == "question" and s["leaf_title"]).items() if c > 1]
    print(f"Duplicate (module, leaf_title): {dup_leaf}")


if __name__ == "__main__":
    main()
