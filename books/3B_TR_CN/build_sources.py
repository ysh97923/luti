# -*- coding: utf-8 -*-
"""Inventory, deduplicate, and generate books/3B_TR_CN/sources.json and CATALOG.md.

Adapted from books/3B_TR/build_sources.py (English 3B) for the Chinese pack:
  - CN folder layout (2-備課及教學資源 / 3-評估資源 / 6-備試資源（赠送）)
  - Modules: wb, qb, lesson_ws, further_practice, prep_ws, example_ws,
    mcq_practice, section_quiz, chapter_test, exam, tsa_ws, tsa_mock,
    dse_ws (2025 Pack + 2020 WS both, titles distinguished by year),
    bridging_senior, essential_ws, exam_pack (topics 12-16 + DSE2019/2020
    only, per user confirmation 2026-12-25), dse_mock
  - Real section/chapter titles verified directly from .docx headers
    (QB 練習 headers, WB chapter banners, BridgingSenior 課題 headers,
     Essential Skills Ans-doc subtitle headers, ExamPack 第N章 headers)
  - Scope decisions confirmed by user: exam_pack 12-16+DSE only,
    both DSE sets included, TSA Mock + ExampleWS included.
"""
import collections
import hashlib
import json
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_ROOT_REL = "docs/教图 创新数学【教师资源 中文版】/教图 创新数学【教师资源 中文版】3B"
SRC_ROOT = os.path.join(ROOT, SRC_ROOT_REL)
OUT_DIR = os.path.join(ROOT, "books", "3B_TR_CN")
OUT_JSON = os.path.join(OUT_DIR, "sources.json")
OUT_CAT = os.path.join(OUT_DIR, "CATALOG.md")
STAGE_DIR = os.path.join(ROOT, "workspaces", "3B_TR_CN", "_staged_src")


def find_subdir(parent_rel: str, prefix: str) -> str:
    """Return relative path of first child dir of parent_rel starting with prefix."""
    parent_abs = os.path.join(SRC_ROOT, parent_rel) if parent_rel else SRC_ROOT
    for name in sorted(os.listdir(parent_abs)):
        if name.startswith(prefix) and os.path.isdir(os.path.join(parent_abs, name)):
            return f"{parent_rel}/{name}" if parent_rel else name
    raise RuntimeError(f"Folder starting with {prefix!r} not found under {parent_rel}")


TEACH = "2-備課及教學資源"
ASSESS = "3-評估資源"
EXAM_PREP = "6-備試資源（赠送）"
BRIDGE = "1-銜接資源"

MODULES = [
    ("wb", "01 作業", [f"{TEACH}/8-作業"]),
    ("qb", "02 題目庫", [f"{ASSESS}/6-題目庫"]),
    ("lesson_ws", "03 課堂工作紙", [find_subdir(TEACH, "4-"), find_subdir(TEACH, "5-")]),
    ("further_practice", "04 延伸訓練", [find_subdir(TEACH, "11-"), find_subdir(TEACH, "12-")]),
    ("prep_ws", "05 預習工作紙", [find_subdir(TEACH, "3-")]),
    ("example_ws", "06 教師例題工作紙", [find_subdir(TEACH, "10-")]),
    ("mcq_practice", "07 MCQ 強化練習", [find_subdir(TEACH, "13-")]),
    ("section_quiz", "08 本節小測", [find_subdir(ASSESS, "1-")]),
    ("chapter_test", "09 本章測驗", [find_subdir(ASSESS, "4-")]),
    ("exam", "10 考試", [find_subdir(ASSESS, "5-"), find_subdir(ASSESS, "3-")]),
    ("tsa_ws", "11 TSA 備試工作紙", [f"{EXAM_PREP}/1-TSA 備試"]),
    ("tsa_mock", "12 TSA 模擬試卷", [f"{EXAM_PREP}/2-TSA 模擬試卷"]),
    ("dse_ws", "13 DSE 備試", [f"{EXAM_PREP}/4-DSE 備試"]),
    ("bridging_senior", "14 升高中銜接練習", [f"{BRIDGE}/1-銜接練習"]),
    ("essential_ws", "15 必備技巧工作紙", [find_subdir(TEACH, "9-")]),
    ("exam_pack", "16 應試萬用套", [f"{EXAM_PREP}/3-應試萬用套"]),
    ("dse_mock", "17 初中課題 DSE 模擬試卷", [f"{EXAM_PREP}/5-初中課題 DSE 模擬試卷"]),
]

SKIP_FOLDERS = [
    ("teacher_appendix", find_subdir(TEACH, "1-")),
    ("reference_only_supp_kit", find_subdir(TEACH, "6-")),
]

CH_TITLES = {
    "6": "第6章 續因式分解",
    "7": "第7章 無理數與根式",
    "8": "第8章 三角學 (2)",
    "9": "第9章 坐標幾何 (2)",
    "10": "第10章 三角形的心",
    "11": "第11章 集中趨勢的度量",
}
CH_SHORT = {k: v.split(" ", 1)[1] for k, v in CH_TITLES.items()}

# Verified from QB `練習 X.Y <title>` headers (math symbols restored cleanly).
SEC_TITLES = {
    "6.0": "概念重温",
    "6.1": "利用平方差的恆等式作因式分解",
    "6.2": "利用完全平方的恆等式作因式分解",
    "6.3": "因式分解 x² + bx + c",
    "6.4": "因式分解 ax² + bx + c 及 ax² + bxy + cy²",
    "7.1": "有理數及無理數",
    "7.2": "二次根式的性質",
    "7.3": "二次根式的運算",
    "8.0": "概念重温",
    "8.1": "斜率及傾斜角",
    "8.2": "仰角及俯角",
    "8.3": "方位角",
    "8.4": "三角學的進一步應用",
    "8.5": "特殊角的三角比",
    "8.6": "利用直角三角形求三角比",
    "8.7": "三角比的關係 (1)",
    "8.8": "三角比的關係 (2)",
    "9.0": "概念重温",
    "9.1": "兩點之間的距離",
    "9.2": "直線的斜率",
    "9.3": "平行線及垂直線",
    "9.4": "分點",
    "9.5": "利用坐標幾何進行簡單的幾何證明",
    "10.0": "概念重温",
    "10.1": "三角形內的特殊線",
    "10.2": "三角形的心",
    "10.3": "三角形的心的坐標",
    "11.0": "概念重温",
    "11.2": "平均數",
    "11.3": "中位數",
    "11.4": "眾數及眾數組",
    "11.5": "集中趨勢的度量的應用及誤用",
    "11.6": "集中趨勢的度量的進一步認識",
    "11.7": "加權平均數",
}

BRIDGING_SENIOR_TITLES = {
    "01": "整數指數律",
    "02": "多項式",
    "03": "恆等式",
    "04": "一次方程",
    "05": "一次不等式",
    "06": "百分法",
    "07": "基礎幾何",
    "08": "全等三角形及相似三角形",
    "09": "求積法",
    "10": "直角坐標系",
    "11": "三角學",
    "12": "集中趨勢的度量",
    "13": "概率",
}

# Verified from each topic `_Ans_C` doc subtitle headers, e.g. `代數分式 (1)`.
ESSENTIAL_TOPIC_DISPLAY = {
    "AlgebraicFractions": "代數分式",
    "ArithmeticOperations": "算術運算",
    "CoordinateGeometryOfPointsAndLines": "點及線的坐標幾何",
    "CountingAndProbability": "數數與概率",
    "DivisibilityTests": "整除性判別方法",
    "Errors": "誤差",
    "Factorization": "因式分解",
    "FactorsAndMultiples": "因數及倍數",
    "FormulasAndSequences": "公式及數列",
    "Identities": "恆等式",
    "Inequalities": "不等式",
    "LawsOfIntegralIndices": "整數指數律",
    "LinearEquationsInOneUnknown": "一元一次方程",
    "LinearEquationsInTwoUnknowns": "二元一次方程",
    "MeasuresOfCentralTendency": "集中趨勢的度量",
    "Mensuration": "求積法",
    "NumericalEstimation": "數值估算",
    "Percentages": "百分法",
    "PlaneGeometry": "平面幾何",
    "Polynomials": "多項式",
    "RatesRatiosAndProportions": "率、比與比例",
    "SimpleAlgebraicExpressions": "簡單代數式",
    "StatisticalCharts": "統計圖",
    "Surds": "根式",
    "Trigonometry": "三角學",
}
ESSENTIAL_TOPIC_ORDER = {slug: i for i, slug in enumerate(sorted(ESSENTIAL_TOPIC_DISPLAY))}

EP_TITLES = {
    "12": "12 對稱及變換",
    "13": "13 坐標幾何",
    "14": "14 三角學",
    "15": "15 概率",
    "16": "16 統計",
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


def detect_role(mod: str, name: str) -> str:
    stem = os.path.splitext(name)[0]
    if mod == "tsa_mock":
        if re.search(r"_MS_", stem):
            return "solution"
        if re.search(r"_QB_", stem):
            return "question"
        if re.search(r"_AB_", stem):
            return "answer"  # answer booklet (linkage only; content from MS)
    if re.search(r"(?:SolQAS|_QAS(?=_|$)|_Sol(?:_|$)|_Solution|_T_C$|_Pack_Sol$)", stem, re.I):
        return "solution"
    if re.search(r"(?:_Answers?(?=_|$)|_Ans(?=_|$))", stem, re.I):
        return "answer"
    return "question"


def essential_parse(label: str):
    m = re.match(r"^KS3_ESWS_(.+?)(?:(\d+)|_Ans|_Sol)_C$", label)
    if not m:
        return None, None
    return m.group(1), (int(m.group(2)) if m.group(2) else None)


def _sec_of(label: str):
    m = re.search(r"_(\d+\.\d+)_", label)
    return m.group(1) if m else None


def _tier_of(label: str, sub_dir: str) -> str:
    s = label + "/" + sub_dir
    if "Boosting" in s:
        return "強化"
    return "基礎"


def clean_leaf_title(mod: str, label: str, sub_dir: str) -> str:
    if mod == "wb":
        m = re.search(r"Ch0?(\d+)", label, re.I)
        if m:
            return CH_TITLES[m.group(1)]
        if "RevMC" in label or "RevisionTest" in label:
            return "綜合測驗（多項選擇題）"
    elif mod == "qb":
        m = re.search(r"Ch0?(\d+)_(\d+\.\d+)", label, re.I)
        if m:
            sec = m.group(2)
            return f"{sec} {SEC_TITLES[sec]}"
        m = re.search(r"Ch0?(\d+)_mc", label, re.I)
        if m:
            return f"第{int(m.group(1))}章 多項選擇題"
        m = re.search(r"Ch0?(\d+)_ic", label, re.I)
        if m:
            return f"第{int(m.group(1))}章 綜合專區"
    elif mod in ("lesson_ws", "further_practice"):
        sec = _sec_of(label)
        if sec:
            return f"{_tier_of(label, sub_dir)} · {sec} {SEC_TITLES[sec]}"
    elif mod == "section_quiz":
        sec = _sec_of(label)
        if sec:
            return f"{sec} {SEC_TITLES[sec]}"
    elif mod == "prep_ws":
        sec = _sec_of(label)
        if sec:
            return f"{sec} {SEC_TITLES[sec]}"
    elif mod == "example_ws":
        m = re.search(r"Ch0?(\d+)_(\d+)_ExampleWS", label, re.I)
        if m:
            sec = f"{int(m.group(1))}.{int(m.group(2))}"
            if sec in SEC_TITLES:
                return f"{sec} {SEC_TITLES[sec]}"
    elif mod == "mcq_practice":
        m = re.search(r"Ch0?(\d+)", label, re.I)
        if m:
            return CH_TITLES[m.group(1)]
    elif mod == "chapter_test":
        m = re.search(r"Ch0?(\d+)(_pre)?_", label, re.I)
        if m:
            suffix = "（前測）" if m.group(2) else ""
            return f"{CH_TITLES[m.group(1)]} 測驗{suffix}"
    elif mod == "exam":
        if "2023" in label:
            return "下學期考試 (2023)"
        if "YA_P1" in label:
            return "全年考試 卷一"
        if "YA_P2" in label:
            return "全年考試 卷二"
        if "On_SA" in label:
            return "下學期考試"
    elif mod == "tsa_ws":
        m = re.search(r"Ch0?(\d+)", label, re.I)
        if m:
            return CH_TITLES[m.group(1)]
    elif mod == "tsa_mock":
        m = re.search(r"TSAMock_QB_(\d{4})", label, re.I)
        if m:
            return f"模擬試卷 ({m.group(1)})"
    elif mod == "dse_ws":
        m = re.search(r"Ch0?(\d+)", label, re.I)
        if m:
            ch = CH_TITLES[m.group(1)]
            if "_DSE_Pack" in label:
                return f"{ch} DSE 備試套 (2025年版)"
            return f"{ch} DSE 備試工作紙 (2020年版)"
    elif mod == "bridging_senior":
        m = re.search(r"_(\d{2})_", label)
        if m and m.group(1) in BRIDGING_SENIOR_TITLES:
            return f"{m.group(1)} {BRIDGING_SENIOR_TITLES[m.group(1)]}"
    elif mod == "essential_ws":
        slug, num = essential_parse(label)
        if slug and num and slug in ESSENTIAL_TOPIC_DISPLAY:
            return f"{ESSENTIAL_TOPIC_DISPLAY[slug]} ({num})"
    elif mod == "exam_pack":
        m = re.match(r"^(\d{2})_", label)
        if m:
            return EP_TITLES[m.group(1)]
        m = re.match(r"^DSE(\d{4})_Paper(\d)_", label, re.I)
        if m:
            paper = "卷一" if m.group(2) == "1" else "卷二"
            return f"DSE {m.group(1)} {paper}"
    elif mod == "dse_mock":
        if re.search(r"paper1", label, re.I):
            return "模擬試卷一"
        if re.search(r"paper2", label, re.I):
            return "模擬試卷二"
    return label


def sort_key_for_source(mod: str, label: str, sub_dir: str) -> tuple:
    if mod == "wb":
        m = re.search(r"Ch0?(\d+)", label, re.I)
        if m:
            return (0, int(m.group(1)), 0, label)
        return (1, 99, 0, label)
    if mod == "qb":
        m = re.search(r"Ch0?(\d+)_(\d+)\.(\d+)", label, re.I)
        if m:
            return (int(m.group(1)), 0, int(m.group(2)), int(m.group(3)), label)
        m = re.search(r"Ch0?(\d+)_(ic|mc)", label, re.I)
        if m:
            kind = 1 if m.group(2).lower() == "ic" else 2
            return (int(m.group(1)), kind, 99, 0, label)
    if mod in ("lesson_ws", "further_practice"):
        tier = 1 if _tier_of(label, sub_dir) == "強化" else 0
        m = re.search(r"Ch0?(\d+)_(\d+)\.(\d+)", label, re.I)
        if m:
            return (tier, int(m.group(1)), int(m.group(2)), int(m.group(3)), label)
    if mod in ("prep_ws", "section_quiz"):
        m = re.search(r"Ch0?(\d+)_(\d+)\.(\d+)", label, re.I)
        if m:
            return (int(m.group(1)), int(m.group(2)), int(m.group(3)), label)
    if mod == "example_ws":
        m = re.search(r"Ch0?(\d+)_(\d+)_ExampleWS", label, re.I)
        if m:
            return (int(m.group(1)), int(m.group(2)), label)
    if mod in ("mcq_practice", "tsa_ws"):
        m = re.search(r"Ch0?(\d+)", label, re.I)
        return (int(m.group(1)) if m else 99, label)
    if mod == "chapter_test":
        m = re.search(r"Ch0?(\d+)(_pre)?_", label, re.I)
        if m:
            return (int(m.group(1)), 0 if m.group(2) else 1, label)
    if mod == "exam":
        if "2023" in label:
            return (0, 1, label)
        if "On_SA" in label:
            return (0, 0, label)
        if "YA_P1" in label:
            return (1, 0, label)
        return (2, 0, label)
    if mod == "tsa_mock":
        m = re.search(r"_(\d{4})_", label)
        return (int(m.group(1)) if m else 9999, label)
    if mod == "dse_ws":
        pack = 1 if "_DSE_Pack" in label else 0
        m = re.search(r"Ch0?(\d+)", label, re.I)
        return (int(m.group(1)) if m else 99, pack, label)
    if mod == "bridging_senior":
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
        if re.search(r"paper1", label, re.I):
            return (1, label)
        if re.search(r"paper2", label, re.I):
            return (2, label)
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
                    label0 = os.path.splitext(fn)[0]
                    if re.search(r"(?:Contents|Appendix|Overview)", label0, re.I):
                        skipped.append({"path": rel, "reason": "non_exercise"})
                        continue
                    if mod == "exam_pack":
                        m_topic = re.match(r"^(\d{2})_", label0)
                        is_dse = bool(re.match(r"^DSE\d{4}_", label0, re.I))
                        if m_topic and int(m_topic.group(1)) < 12 and not is_dse:
                            skipped.append({"path": rel, "reason": "exam_pack_out_of_scope_3b"})
                            continue
                    if ext == ".pdf":
                        if os.path.exists(os.path.splitext(full)[0] + ".docx"):
                            skipped.append({"path": rel, "reason": "docx_counterpart"})
                            continue
                        raise RuntimeError(f"Unique PDF found (needs PDF branch): {rel}")
                    role = detect_role(mod, fn)
                    digest = md5_file(full)
                    sig = (role, digest)
                    if sig in seen_md5:
                        skipped.append({"path": rel, "reason": "identical_content", "duplicate_of": seen_md5[sig]})
                        continue
                    seen_md5[sig] = rel
                    sub_dir = os.path.relpath(dirpath, abs_dir).replace("\\", "/")
                    if sub_dir == ".":
                        sub_dir = ""
                    label = label0
                    candidates.append((sort_key_for_source(mod, label, sub_dir), role, label, sub_dir, rel, digest, full))

        candidates.sort(key=lambda x: (x[0], {"question": 0, "answer": 1, "solution": 2}[x[1]], x[2]))
        for idx, (_, role, label, sub_dir, rel, digest, full) in enumerate(candidates, 1):
            safe = re.sub(r"[^A-Za-z0-9_]+", "_", label)
            key = f"{mod}_{idx:03d}_{safe}"
            entry = {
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

    # Sanity: leaf titles clean and <= 60 chars (node prefix added later by builder)
    long_leaves = [(s["key"], s["leaf_title"]) for s in sources if s["leaf_title"] and len(s["leaf_title"]) > 60]
    dirty_leaves = [(s["key"], s["leaf_title"]) for s in sources if s["leaf_title"] and re.search(r"\b3B\b|_S_C|_C\b", s["leaf_title"])]
    if long_leaves:
        print("WARNING long leaves (>60):", long_leaves)
    if dirty_leaves:
        print("WARNING dirty leaves:", dirty_leaves)
    unmapped = [(s["key"], s["label"]) for s in sources if s["role"] == "question" and s["leaf_title"] == s["label"]]
    if unmapped:
        print("WARNING unmapped leaf titles:", unmapped[:20], f"total={len(unmapped)}")

    cfg = {
        "book_id": "3B_TR_CN",
        "book_name": "教图 创新数学【教师资源 中文版】 3B",
        "series": "教图 创新数学【教师资源 中文版】",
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
        "# 教图 创新数学【教师资源 中文版】 3B",
        "",
        "学科：DSE > 必修数学（`subject_id=9`）",
        "",
        "以下为拟录题完整两级章节目录（顶层版本已含册次与语言，下级章节不含 `3B` / `_C` / `_S_C` / 压缩包套娃名）。",
        "已排除：`建議教案及教師例題`（12 份教案／教師例題附錄）、`附加學習資源套`（35 份知識提示資料，无独立习题）、`Contents`/`Overview` 目录页、應試萬用套 01–11 專題（屬中一/中二課題，依用戶確認只錄 12–16 + DSE2019/2020）、MD5 完全重复副本（作業共用答案等）及 Word 临时锁文件。",
        "注：DSE 備試同時錄入 2025年版「備試套」（第6/8/9/10/11章）與 2020年版「備試工作紙」（第6–11章），標題以年份區分；升高中銜接練習第08課題欠缺 `_Sol` 文件（僅有試題與全冊答案檔），解析階段以答案檔補齊並在匯報中主動標示。",
        "",
    ]
    total_leaves = 0
    for m_idx, (mod, mod_title, _) in enumerate(MODULES, 1):
        mod_sources = [s for s in sources if s["module"] == mod]
        ws_mod = os.path.join(ROOT, "workspaces", "3B_TR_CN", mod)
        os.makedirs(ws_mod, exist_ok=True)
        sub_cfg = {k: v for k, v in cfg.items() if k not in ("sources", "skipped", "archives")}
        sub_cfg["workspace_dir"] = f"workspaces/3B_TR_CN/{mod}"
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
