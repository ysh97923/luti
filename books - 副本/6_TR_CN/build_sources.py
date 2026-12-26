# -*- coding: utf-8 -*-
"""Inventory, deduplicate, and generate books/6_TR_CN/sources.json and CATALOG.md.

Source: Pearson HKDSE Mathematics in Action (3E) teacher resources, folder "...中文版】6".

DOCX modules (entered through official twin PDF / Word COM -> docx_extract -> parse):
  01 持續評核試卷套        (Book 6A section quizzes + chapter tests + marking)
  02 補底工作紙            (TE edition only; includes 8 unique TE sheets from 重复文件)
  03 及格速成班            (15 tutorials + 15 quizzes + 3 sets of Mini DSE Paper 1/2)
  04 文憑試摘星班          (10 lessons + 10 quizzes)
  05 文憑試解說題訓練冊    (示範例題 + 練習 + 題解)
  06 模擬試卷              (2019-2026 DOCX sets, 34 papers)

Pending (recorded under "pending", NOT dropped):
  PDF-only practice modules: 22-額外重温練習 (9 PDF), 23-鞏固及強化工作紙 (44 PDF),
  24-課堂工作紙 (32 PDF); legacy 2012-2018 mock .doc + twin PDFs;
  32-其他资源-数学历年真题(12-24年)中英文版.

Excluded (recorded under "skipped"):
  PDF counterparts of .docx (attached as twin_pdf), extracted .zip archives,
  Remedial student (SE / no-TE) editions, Training_EYA_00c front matter,
  informational Answer Sheet PDFs, 重复文件 byte-identical copies, temp lock files.
"""
import collections
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_ROOT_REL = "docs/培生 高中數學與生活【教师资源 中文版】/培生 高中數學與生活【教师资源 中文版】6"
SRC_ROOT = os.path.join(ROOT, SRC_ROOT_REL)
BOOK_ID = "6_TR_CN"
BOOK_NAME = "培生 高中數學與生活【教师资源 中文版】 6"
OUT_DIR = os.path.join(ROOT, "books", BOOK_ID)
OUT_JSON = os.path.join(OUT_DIR, "sources.json")
OUT_CAT = os.path.join(OUT_DIR, "CATALOG.md")

MODULES = [
    ("cont_assess", "01 持續評核試卷套", "25-"),
    ("remedial", "02 補底工作紙", "21-"),
    ("getting_pass", "03 及格速成班", "11-"),
    ("star_lesson", "04 文憑試摘星班", "16-"),
    ("training_pack", "05 文憑試解說題訓練冊", "14-"),
    ("mock_paper", "06 模擬試卷", "13-"),
]
PENDING_PREFIX = {
    "22-": "add_rev_pdf_only",
    "23-": "basic_enhanced_pdf_only",
    "24-": "lesson_ws_pdf_only",
    "32-": "past_paper_pdf",
}
DUP_FOLDER = "重复文件"
MOD_TITLES = {m: t for m, t, _ in MODULES}
PDF_INDEX = collections.defaultdict(list)
INFO_PDF_STEMS = {
    "Answer Sheet", "Answer_sheet",
    "Changes-starting-from-2026-HKDSE-Examination",
    "HKDSE-2026-Mock-Paper-Set-1-to-10-Question-Distribution_c",
    "HKDSE-2026-Mock-Paper-Set-1-to-10-Question-Distribution_e",
    "HKDSE-2026-Mock-Paper-Set-1-to-10-Question-Distribution",
}

# Verified directly from real 6A Chinese docx headers
CH_TITLES = {
    1: "等差數列和等比數列",
    2: "等差數列和等比數列的求和法",
    3: "續函數圖像",
    4: "統計的應用及誤用",
}
SEC_TITLES = {
    "1.1": "數列重温",
    "1.2": "等差數列",
    "1.3": "等比數列",
    "1.4": "涉及等差數列和等比數列的問題",
    "2.3A": "等比數列首 n 項之和",
    "2.3B": "等比數列的無限項之和",
    "2.4": "涉及等差數列和等比數列求和法的應用",
    "3.1": "一些函數的圖像",
    "3.2": "利用圖解法解方程",
    "3.3": "利用圖解法解不等式",
    "3.4": "函數的變換",
    "4.3": "收集數據的方法和問卷設計",
    "4.4": "統計的誤用和統計調查的評估",
}
COMBINED_TITLES = {
    "2.1&2.2": "數列的求和法及等差數列的求和法",
    "4.1&4.2": "統計的應用及抽樣法",
    "4.3&4.4": "收集數據的方法、問卷設計及統計的誤用",
}

# Verified directly from all 18 Remedial TE Chinese docx headers
REMEDIAL_TITLES = {
    24: "整數指數律 (一)",
    25: "整數指數律 (二)",
    26: "整數指數律 (三)",
    27: "零指數和負整數指數",
    62: "坐標簡介 (四)",
    105: "函數的值",
    106: "二次函數的圖像",
    116: "指數方程",
    137: "等差數列",
    138: "等比數列",
    139: "等差數列的求和法",
    140: "等比數列的求和法 (一)",
    141: "等比數列的求和法 (二)",
    142: "利用 y = f(x) 的圖像解方程 f(x) = k",
    143: "利用 y = f(x) 的圖像解不等式",
    144: "函數的變換",
    149: "直線的特徵",
    198: "統計的應用及誤用",
}

# Verified directly from all 15 Getting Pass Chinese docx headers
GP_TITLES = {
    1: "整數指數律",
    2: "多項式、恆等式及因式分解",
    3: "代數分式及公式",
    4: "百分法",
    5: "誤差與估算",
    6: "坐標幾何",
    7: "二元一次方程",
    8: "平面幾何",
    9: "基礎概率及統計",
    10: "求積法",
    11: "一次不等式",
    12: "續多項式",
    13: "率、比及變分",
    14: "二次方程及二次函數",
    15: "圓的基本性質",
}

# Verified directly from all 10 Star Lesson Chinese docx headers
SL_TITLES = {
    1: "二次方程及二次函數",
    2: "指數函數及對數函數",
    3: "圓的切線",
    4: "線性規畫",
    5: "三角學及其應用",
    6: "坐標幾何",
    7: "離差的量度",
    8: "排列、組合及續概率",
    9: "等差數列、等比數列及其求和法",
    10: "續函數圖像",
}

CN_NUM = {1: "一", 2: "二", 3: "三"}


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
            return "question", pair, fit(f"分段小測 {code}", title_of(code))
        if "_Test" in label:
            return "question", pair, f"第{ch}章 測驗 {CH_TITLES[ch]}"
        return "exclude:cont_unknown", "", None

    if mod == "remedial":
        m = re.match(r"(?:KS4|RemedialWS)_(\d+)_(.+?)(?:_TE|_SE)?_[cC]", label)
        if not m:
            return "exclude:remedial_unknown", "", None
        num = int(m.group(1))
        if "_TE" not in label:
            return "exclude:remedial_student_duplicate", "", None
        topic = REMEDIAL_TITLES.get(num) or m.group(2).replace("-", " ")
        return "question", f"R{num:03d}", f"{num} {topic}"

    if mod == "getting_pass":
        if label.startswith("MiniDSE"):
            m = re.match(r"MiniDSE-Paper-(\d)-Set-(\d)(-Full-Solutions)?_[Cc](?:-\d+)?$", label)
            if m:
                paper, sset = int(m.group(1)), int(m.group(2))
                if m.group(3):
                    return "solution", f"MINI{sset}_P{paper}", None
                return "question", f"MINI{sset}_P{paper}", f"迷你試卷 (第{CN_NUM[sset]}套) 卷{CN_NUM[paper]}"
            m2 = re.match(r"MiniDSE-Set-(\d)-Answers_[Cc](?:-\d+)?$", label)
            if m2:
                return "answer", f"MINI{int(m2.group(1))}_ANS", None
            return "exclude:minidse_unknown", "", None
        m = re.match(
            r"Getting_Pass_Tutorial_(?:(Quiz|Answers)_)?(\d+)(?:_(Full[-_]Solutions))?_[Cc](?:-\d+)?$",
            label,
        )
        if not m:
            return "exclude:getting_pass_unknown", "", None
        kind, n, full = m.group(1), int(m.group(2)), m.group(3)
        title = GP_TITLES.get(n)
        if kind == "Answers":
            return "answer", f"GP{n:02d}_T", None
        if kind == "Quiz":
            if full:
                return "solution", f"GP{n:02d}_Q", None
            return "question", f"GP{n:02d}_Q", f"小測 {n} {title}"
        if full:
            return "solution", f"GP{n:02d}_T", None
        return "question", f"GP{n:02d}_T", f"課題 {n} {title}"

    if mod == "star_lesson":
        m = re.match(
            r"Star_Lesson_(\d+)(_Quiz)?(_solutions|_Solution|_Answers)?_[Cc](?:-\d+)?$",
            label,
        )
        if not m:
            return "exclude:star_unknown", "", None
        n = int(m.group(1))
        quiz = bool(m.group(2))
        suffix = m.group(3) or ""
        key = f"SL{n:02d}_{'Q' if quiz else 'L'}"
        if suffix == "_Answers":
            return "answer", f"SL{n:02d}_L", None
        if suffix in ("_solutions", "_Solution"):
            return "solution", key, None
        base = f"小測 {n} {SL_TITLES[n]}" if quiz else f"課堂 {n} {SL_TITLES[n]}"
        return "question", key, base if len(base) <= 60 else f"{'小測' if quiz else '課堂'} {n}"

    if mod == "training_pack":
        if label.lower().endswith("00c"):
            return "exclude:training_front_matter", "", None
        if label.lower().endswith("01c"):
            return "question", "TRAIN_EG", "示範例題"
        if label.lower().endswith("02c"):
            return "question", "TRAIN_EX", "練習"
        if label.lower().endswith("03c"):
            return "solution", "TRAIN_EX", None
        return "exclude:training_unknown", "", None

    if mod == "mock_paper":
        paper_m = re.search(r"Paper\s*([12])", label, re.I)
        if not paper_m:
            return "exclude:mock_no_paper", "", None
        paper = int(paper_m.group(1))
        low = label.lower()
        if "answer" in low:
            role = "answer"
        elif "solution" in low or "marking" in low or "full sol" in low:
            role = "solution"
        elif "question" in low:
            role = "question"
        else:
            return "exclude:mock_role_unknown", "", None
        yr_m = re.search(r"(20\d\d)_Mock", sub_dir + "/" + label) or re.search(r"(20\d\d)", label)
        year = int(yr_m.group(1))
        set_m = re.search(r"Mock\s+(\d+)\s+Compulsory", label, re.I)
        p_cn = "卷一" if paper == 1 else "卷二"
        if year == 2026 and set_m:
            n = int(set_m.group(1))
            pair = f"2026_M{n:02d}_P{paper}"
            leaf = f"2026 模擬試卷 {n} {p_cn}"
        else:
            pair = f"{year}_P{paper}"
            leaf = f"{year} 模擬試卷 {p_cn}"
        return role, pair, (leaf if role == "question" else None)

    return "question", label, label


def order_key(mod: str, c: dict):
    label = c["label"]
    role_o = {"question": 0, "answer": 1, "solution": 2}[c["role"]]
    if mod == "cont_assess":
        m = re.search(r"Section (\d+)", label)
        return (ch_of(label), 1 if "_Test" in label else 0, int(m.group(1)) if m else 0, role_o)
    if mod == "remedial":
        return (int(re.search(r"_(\d+)_", label).group(1)), role_o)
    if mod == "getting_pass":
        if label.startswith("MiniDSE"):
            nums = [int(x) for x in re.findall(r"\d", label)]
            # MiniDSE-Paper-{p}-Set-{s} or MiniDSE-Set-{s}-Answers
            if "Paper" in label:
                return (1, nums[1], nums[0], role_o)
            return (1, nums[0], 0, role_o)
        n = int(re.search(r"(\d+)", label.split("Tutorial_", 1)[-1]).group(1))
        return (0, n, 1 if "_Quiz_" in label else 0, role_o)
    if mod == "star_lesson":
        n = int(re.search(r"Star_Lesson_(\d+)", label).group(1))
        return (n, 1 if "_Quiz" in label else 0, role_o)
    if mod == "training_pack":
        return (label, role_o)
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
                    if stem in INFO_PDF_STEMS or "Answer Sheet" in stem or "Answer_sheet" in stem:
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
    # Fallback: check sibling books in the same Chinese series (e.g. 4A/4B RemedialWS TE twin PDFs)
    series_root = os.path.dirname(SRC_ROOT)
    for sib in sorted(os.listdir(series_root)):
        sib_dir = os.path.join(series_root, sib)
        if os.path.abspath(sib_dir) == os.path.abspath(SRC_ROOT) or not os.path.isdir(sib_dir):
            continue
        for dp, _, fns in os.walk(sib_dir):
            for fn in fns:
                if fn.lower().endswith(".pdf"):
                    stem = os.path.splitext(fn)[0]
                    if stem not in PDF_INDEX:
                        PDF_INDEX[stem].append(os.path.join(dp, fn))

    dup_sizes = set()
    if os.path.isdir(dup_root):
        for dp, _, fns in os.walk(dup_root):
            for fn in fns:
                dup_sizes.add(os.path.getsize(_long(os.path.join(dp, fn))))
    outside_index = collections.defaultdict(list)
    for name in os.listdir(SRC_ROOT):
        if name == DUP_FOLDER:
            continue
        for dp, _, fns in os.walk(os.path.join(SRC_ROOT, name)):
            for fn in fns:
                full = os.path.join(dp, fn)
                if os.path.getsize(_long(full)) in dup_sizes:
                    outside_index[md5_file(full)].append(rel_of(full))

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

    # Folders 22/23/24 (PDF-only practice modules) & 32 (past papers): listed in pending
    for name in sorted(os.listdir(SRC_ROOT)):
        for pref, reason in PENDING_PREFIX.items():
            if name.startswith(pref):
                for dp, _, fns in os.walk(os.path.join(SRC_ROOT, name)):
                    for fn in sorted(fns):
                        full = os.path.join(dp, fn)
                        if fn.lower().endswith((".pdf", ".docx", ".doc")):
                            pending.append({"path": rel_of(full), "module": reason, "reason": reason})

    mod_order = [m for m, _, _ in MODULES]
    cfg = {
        "book_id": BOOK_ID,
        "book_name": BOOK_NAME,
        "series": "培生 高中數學與生活【教师资源 中文版】",
        "category": "教师资源 中文版",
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
        "顶层版本含册次与语言，下级章节不重复 `6`/`6A`/`_C`/`_c` 或文件夹套娃名；章节、小节、课题及补底标题均直接从真实 `.docx` 题头核实。",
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
    lines.append("待 PDF / 转换分支（不在本次 DOCX 清单内）：")
    lines.append("- `22-練習資源-額外重温練習`（纯 PDF 9 份，无 `.docx`）")
    lines.append("- `23-練習資源-鞏固及強化工作紙`（纯 PDF 44 份，无 `.docx`）")
    lines.append("- `24-練習資源-課堂工作紙`（纯 PDF 32 份，无 `.docx`）")
    lines.append("- `13-模擬試卷` 2012–2018 旧版 `.doc`（42 份）及其配套 PDF")
    lines.append("- `32-其他资源-数学历年真题(12-24年)中英文版`（90 份 PDF + 1 份答案 docx）")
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
    orphan = [
        s["key"] for s in sources
        if s["role"] == "question"
        and s["module"] != "remedial"
        and s["pair_key"] != "TRAIN_EG"
        and not any(
            (o["pair_key"] == s["pair_key"] or (s["pair_key"].startswith("MINI") and o["pair_key"] == s["pair_key"][:5] + "_ANS"))
            and o["module"] == s["module"] and o["role"] != "question"
            for o in sources
        )
    ]
    print(f"Question docs without answer/solution sibling (excl remedial/TRAIN_EG): n={len(orphan)} {orphan[:8]}")
    no_twin = [s["key"] for s in sources if not s.get("twin_pdf")]
    print(f"Sources without twin_pdf (need Word COM): n={len(no_twin)} {no_twin}")


if __name__ == "__main__":
    main()
