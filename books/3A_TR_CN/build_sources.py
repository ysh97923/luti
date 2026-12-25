# -*- coding: utf-8 -*-
"""
Inventory, deduplicate, and generate `books/3A_TR_CN/sources.json` and `CATALOG.md`
for `教图 创新数学【教师资源 中文版】 3A` (DOCX branch).

Scope (by precedent of 1A/1B/2A/2B_TR_CN + 3A_TR):
  INCLUDE : wb / qb / lesson_ws / further_practice / prep_ws / example_ws /
            mcq_practice / section_quiz / chapter_test / exam (上學期考試) /
            tsa_ws / tsa_mock (QB+MS; AB 答題簿 excluded) / exam_pack
            (應試萬用套 01-16) / dse_pack (2025) / dse_ws (2020) /
            ks3_ws (必備技巧, leaf per numbered worksheet) /
            dse_papers (DSE2019/2020) / dse_mock
  EXCLUDE : 建議教案及教師例題 appendix, 附加學習資源套 (notes only),
            應試萬用套 Contents, TSA AB answer booklets, .db thumbs,
            MD5-identical duplicates per (module, md5, role).

Chapter/section/ExamPack/KS3 titles verified directly from real .docx headers
(QB `練習x.y...`, WB chapter headers, ExamPack Main `第N章...`, KS3 Ans headers).
"""
import collections
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOK_ID = "3A_TR_CN"
BOOK_NAME = "教图 创新数学【教师资源 中文版】 3A"
SERIES = "教图 创新数学【教师资源 中文版】"
BASE_REL = "docs/教图 创新数学【教师资源 中文版】/教图 创新数学【教师资源 中文版】3A"
BASE_DIR = os.path.join(ROOT, BASE_REL)

MODULE_ORDER = [
    "wb",
    "qb",
    "lesson_ws",
    "further_practice",
    "prep_ws",
    "example_ws",
    "mcq_practice",
    "section_quiz",
    "chapter_test",
    "exam",
    "tsa_ws",
    "tsa_mock",
    "exam_pack",
    "dse_pack",
    "dse_ws",
    "ks3_ws",
    "dse_papers",
    "dse_mock",
]

MODULE_TITLES = {
    "wb": "01 作業",
    "qb": "02 題目庫",
    "lesson_ws": "03 課堂工作紙",
    "further_practice": "04 延伸訓練",
    "prep_ws": "05 預習工作紙",
    "example_ws": "06 教師例題工作紙",
    "mcq_practice": "07 MCQ 強化練習",
    "section_quiz": "08 本節小測",
    "chapter_test": "09 本章測驗",
    "exam": "10 上學期考試",
    "tsa_ws": "11 TSA 備試工作紙",
    "tsa_mock": "12 TSA 模擬試卷",
    "exam_pack": "13 應試萬用套",
    "dse_pack": "14 DSE 備試套",
    "dse_ws": "15 DSE 備試工作紙",
    "ks3_ws": "16 必備技巧工作紙",
    "dse_papers": "17 DSE 歷屆試題",
    "dse_mock": "18 初中課題 DSE 模擬試卷",
}

CH_TITLES = {
    1: "第1章 不等式",
    2: "第2章 百分法 (2)",
    3: "第3章 面積和體積 (3)",
    4: "第4章 四邊形",
    5: "第5章 概率",
}

# Verified from QB docx headers (`練習x.y <title>`).
SEC_TITLES = {
    "1.0": "1.0 概念重温",
    "1.1": "1.1 不等式的概念",
    "1.2": "1.2 不等式的基本性質",
    "1.3": "1.3 一元一次不等式",
    "2.1": "2.1 續百分變化",
    "2.2": "2.2 增長及折舊",
    "2.3": "2.3 單利息",
    "2.4": "2.4 複利息",
    "2.5": "2.5 薪俸稅",
    "3.0": "3.0 概念重温",
    "3.1": "3.1 角錐體",
    "3.2": "3.2 圓錐體",
    "3.3": "3.3 球形",
    "3.4": "3.4 相似平面圖形及立體",
    "4.0": "4.0 概念重温",
    "4.1": "4.1 平行四邊形的性質",
    "4.2": "4.2 長方形、菱形及正方形的性質",
    "4.3": "4.3 平行四邊形的判別條件",
    "4.4": "4.4 涉及平行四邊形的證明",
    "4.5": "4.5 中點定理及截線定理",
    "4.6": "4.6 比在平面圖形上的應用",
    "5.1": "5.1 概率簡介",
    "5.2": "5.2 相對頻數及概率",
    "5.3": "5.3 概率中的數數技巧",
    "5.4": "5.4 期望值",
}

# Verified from ExamPack Main doc headers (`第N章...`).
EXAM_PACK_TITLES = {
    "01": "01 百分法",
    "02": "02 率、比及變分",
    "03": "03 估算、近似及誤差",
    "04": "04 多項式",
    "05": "05 公式及數列",
    "06": "06 方程",
    "07": "07 函數及其圖像",
    "08": "08 指數律、指數及對數函數",
    "09": "09 不等式及線性規劃",
    "10": "10 求積法",
    "11": "11 幾何學",
    "12": "12 對稱及變換",
    "13": "13 坐標幾何",
    "14": "14 三角學",
    "15": "15 概率",
    "16": "16 統計",
}

# Verified from each topic `_Ans_C` doc header (`<主題> (1)`).
KS3_TITLES = {
    "KS3_AlgebraicFractions_C": "代數分式",
    "KS3_ArithmeticOperations": "算術運算",
    "KS3_CoordinateGeometryOfPointsAndLines_C": "點及線的坐標幾何",
    "KS3_CountingAndProbability_C": "數數與概率",
    "KS3_DivisibilityTests": "整除性判別方法",
    "KS3_Errors_C": "誤差",
    "KS3_Factorization_C": "因式分解",
    "KS3_FactorsAndMultiples": "因數及倍數",
    "KS3_FormulasAndSequences_C": "公式及數列",
    "KS3_Identities": "恆等式",
    "KS3_Inequalities_C": "不等式",
    "KS3_LawsOfIntegralIndices": "整數指數律",
    "KS3_LinearEquationsInOneUnknown": "一元一次方程",
    "KS3_LinearEquationsInTwoUnknowns_C": "二元一次方程",
    "KS3_MeasuresOfCentralTendency_C": "集中趨勢的度量",
    "KS3_Mensuration_C": "求積法",
    "KS3_NumericalEstimation": "數值估算",
    "KS3_Percentages_C": "百分法",
    "KS3_PlaneGeometry_C": "平面幾何",
    "KS3_Polynomials": "多項式",
    "KS3_RatesRatiosAndProportions_C": "率、比與比例",
    "KS3_SimpleAlgebraicExpressions": "簡單代數式",
    "KS3_StatisticalCharts": "統計圖",
    "KS3_Surds_C": "根式",
    "KS3_Trigonometry_C": "三角學",
}
KS3_ORDER = sorted(KS3_TITLES.keys())


def _long(path: str) -> str:
    ab = os.path.abspath(path)
    return ("\\\\?\\" + ab) if len(ab) > 240 and not ab.startswith("\\\\?\\") else path


def md5_file(p: str) -> str:
    h = hashlib.md5()
    with open(_long(p), "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sec_of(stem: str):
    m = re.search(r"Ch0?(\d+)_(\d+\.\d+)", stem, re.I)
    if m:
        return int(m.group(1)), m.group(2)
    return None, None


def classify_file(rel: str):
    """Return (module, role, leaf_title, sort_key) or (None, skip_reason, None, None)."""
    parts = rel.replace("\\", "/").split("/")
    fn = parts[-1]
    stem = os.path.splitext(fn)[0]
    if fn.startswith("~$") or fn.startswith(".~"):
        return None, "temp_lock", None, None
    if not fn.lower().endswith(".docx"):
        return None, "non_docx", None, None

    top = parts[0]
    sub = parts[1] if len(parts) > 1 else ""

    # Excluded non-exercise folders
    if "建議教案及教師例題" in sub:
        return None, "teacher_appendix", None, None
    if "附加學習資源套" in sub:
        return None, "supplementary_notes_only", None, None

    is_sol = "_Sol" in stem or "_Solution" in stem

    # 01 Workbook
    if "8-作業" in sub:
        if "Answers" in stem:
            return "wb", "answer", None, (99, 99, 0, fn)
        if "RevisionTest" in stem:
            return "wb", "solution", "綜合測驗（多項選擇題）", (99, 1, 0, fn)
        if "RevMC" in stem:
            return "wb", "question", "綜合測驗（多項選擇題）", (99, 0, 0, fn)
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        role = "solution" if "SolQAS" in stem else "question"
        return "wb", role, CH_TITLES.get(ch, stem), (ch, 1 if role == "solution" else 0, 0, fn)

    # 02 Question Bank
    if "6-題目庫" in sub:
        m = re.search(r"Ch0?(\d+)_(\d+\.\d+)", stem, re.I)
        if m:
            ch = int(m.group(1))
            sec = m.group(2)
            return "qb", "question", SEC_TITLES.get(sec, sec), (ch, int(sec.split(".")[1]), fn)
        m = re.search(r"Ch0?(\d+)_(ic|mc)", stem, re.I)
        if m:
            ch = int(m.group(1))
            if m.group(2).lower() == "ic":
                return "qb", "question", f"第{ch}章 綜合專區", (ch, 90, fn)
            return "qb", "question", f"第{ch}章 多項選擇題", (ch, 95, fn)
        return "qb", "question", stem, (99, 0, fn)

    # 03 Lesson Worksheets / 04 Further Practice (tiered _S_C/_Sol_C pairs)
    if "課堂工作紙" in sub or "延伸訓練" in sub:
        mod = "lesson_ws" if "課堂工作紙" in sub else "further_practice"
        tier = "基礎" if "基礎" in sub else "強化"
        tier_ord = 0 if tier == "基礎" else 1
        ch, sec = sec_of(stem)
        if sec is None:
            return None, f"unclassified_sec:{stem}", None, None
        role = "solution" if is_sol else "question"
        leaf = f"{tier} · {SEC_TITLES.get(sec, sec)}"
        return mod, role, leaf, (tier_ord, ch, int(sec.split(".")[1]), 1 if role == "solution" else 0, fn)

    # 05 Preparation Worksheets (answers inline trailing)
    if "預習工作紙" in sub:
        ch, sec = sec_of(stem)
        if sec is None:
            return None, f"unclassified_sec:{stem}", None, None
        return "prep_ws", "question", SEC_TITLES.get(sec, sec), (ch, int(sec.split(".")[1]), fn)

    # 06 Example Worksheets (2025): numbered Q docs + per-chapter Ans doc
    if "教師例題工作紙" in sub:
        m_ans = re.search(r"Ch0?(\d+)_ExampleWS_Ans", stem, re.I)
        if m_ans:
            return "example_ws", "answer", None, (int(m_ans.group(1)), 99, fn)
        m = re.search(r"Ch0?(\d+)_(\d+)_ExampleWS", stem, re.I)
        if m:
            ch = int(m.group(1))
            sec_i = int(m.group(2))
            sec = f"{ch}.{sec_i}"
            return "example_ws", "question", SEC_TITLES.get(sec, sec), (ch, sec_i, fn)
        return None, f"unclassified_example:{stem}", None, None

    # 07 MCQ Practice
    if "13-MCQ" in sub:
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        role = "solution" if "_QAS" in stem else "question"
        return "mcq_practice", role, CH_TITLES.get(ch, stem), (ch, 1 if role == "solution" else 0, fn)

    # 08 Section Quiz
    if "1-本節小測" in sub:
        ch, sec = sec_of(stem)
        if sec is None:
            return None, f"unclassified_sec:{stem}", None, None
        role = "solution" if is_sol else "question"
        return "section_quiz", role, SEC_TITLES.get(sec, sec), (ch, int(sec.split(".")[1]), 1 if role == "solution" else 0, fn)

    # 09 Chapter Test
    if "4-本章測驗" in sub:
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        is_pre = "_pre_" in stem.lower()
        role = "solution" if is_sol else "question"
        base = CH_TITLES.get(ch, stem)
        leaf = f"{base} 測驗（前測）" if is_pre else f"{base} 測驗"
        return "chapter_test", role, leaf, (ch, 0 if is_pre else 1, 1 if role == "solution" else 0, fn)

    # 10 Term Exam
    if "2-上學期考試" in sub:
        is_2023 = "2023" in stem
        role = "solution" if is_sol else "question"
        leaf = "上學期考試 (2023)" if is_2023 else "上學期考試"
        return "exam", role, leaf, (1 if is_2023 else 0, 1 if role == "solution" else 0, fn)

    # 16 KS3 Essential Skills (check before generic TSA/DSE folders)
    if "9-必備技巧工作紙" in sub:
        topic_folder = parts[3] if len(parts) > 3 else ""
        topic_title = KS3_TITLES.get(topic_folder)
        if topic_title is None:
            return None, f"unknown_ks3_topic:{topic_folder}", None, None
        ord_idx = KS3_ORDER.index(topic_folder)
        if "_Ans_" in stem:
            return "ks3_ws", "answer", topic_title, (ord_idx, 9998, fn)
        if "_Sol_" in stem:
            return "ks3_ws", "solution", topic_title, (ord_idx, 9999, fn)
        mnum = re.search(r"(\d+)_C$", stem)
        wnum = int(mnum.group(1)) if mnum else 0
        leaf = f"{topic_title} ({wnum})" if wnum else topic_title
        return "ks3_ws", "question", leaf, (ord_idx, wnum, fn)

    # 11 TSA Worksheets
    if sub.startswith("1-TSA 備試"):
        sub2 = parts[2] if len(parts) > 2 else ""
        if "工作紙" in sub2:
            m = re.search(r"Ch0?(\d+)", stem, re.I)
            ch = int(m.group(1)) if m else 99
            role = "solution" if is_sol else "question"
            return "tsa_ws", role, CH_TITLES.get(ch, stem), (ch, 1 if role == "solution" else 0, fn)
        return None, f"unclassified_tsa:{rel}", None, None

    # 12 TSA Mock Exam (QB question booklet + MS marking scheme; AB answer booklet excluded)
    if "2-TSA 模擬試卷" in sub:
        m_year = re.search(r"(20\d\d)", stem)
        year = m_year.group(1) if m_year else "9999"
        if "_AB_" in stem:
            return None, "tsa_answer_booklet", None, None
        if "_MS_" in stem:
            return "tsa_mock", "solution", f"模擬試卷 ({year})", (int(year), 1, fn)
        if "_QB_" in stem:
            return "tsa_mock", "question", f"模擬試卷 ({year})", (int(year), 0, fn)
        return None, f"unclassified_tsa_mock:{stem}", None, None

    # 13 Exam Pack (應試萬用套) / 17 DSE Past Papers
    if "3-應試萬用套" in sub:
        if "Contents" in stem:
            return None, "exam_pack_contents", None, None
        folder = parts[2] if len(parts) > 2 else ""
        m_dse = re.match(r"DSE(20\d\d)_", folder)
        if m_dse:
            m_p = re.search(r"Paper(\d)", stem, re.I)
            pno = int(m_p.group(1)) if m_p else 9
            role = "solution" if is_sol else "question"
            cn = "一" if pno == 1 else "二"
            leaf = f"DSE {m_dse.group(1)} 試卷{cn}"
            return "dse_papers", role, leaf, (int(m_dse.group(1)), pno, fn)
        m_code = re.match(r"(\d{2})_", folder)
        if not m_code:
            return None, f"unclassified_exam_pack:{rel}", None, None
        code = m_code.group(1)
        if "_Answers_" in stem or "_Answers" in stem:
            role = "answer"
        elif "_Solution" in stem:
            role = "solution"
        elif "_Main_" in stem:
            role = "question"
        else:
            return None, f"unclassified_exam_pack_role:{stem}", None, None
        leaf = EXAM_PACK_TITLES.get(code, stem)
        r_ord = {"question": 0, "answer": 1, "solution": 2}[role]
        return "exam_pack", role, leaf, (int(code), r_ord, fn)

    # 14 DSE Pack (2025) / 15 DSE Worksheets (2020)
    if "4-DSE 備試" in sub:
        sub2 = parts[2] if len(parts) > 2 else ""
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        role = "solution" if is_sol else "question"
        if "備試套" in sub2:
            return "dse_pack", role, CH_TITLES.get(ch, stem), (ch, 1 if role == "solution" else 0, fn)
        return "dse_ws", role, CH_TITLES.get(ch, stem), (ch, 1 if role == "solution" else 0, fn)

    # 18 DSE Mock Exam (初中課題)
    if "5-初中課題 DSE 模擬試卷" in sub:
        if "Answers" in stem:
            return "dse_mock", "answer", None, (99, 2, fn)
        m = re.search(r"Paper(\d+)", stem, re.I)
        pno = int(m.group(1)) if m else 99
        role = "solution" if "_T_" in stem else "question"
        leaf = "模擬試卷一" if pno == 1 else "模擬試卷二"
        return "dse_mock", role, leaf, (pno, 1 if role == "solution" else 0, fn)

    return None, f"unclassified:{top}/{sub}", None, None


def main():
    if not os.path.isdir(BASE_DIR):
        raise RuntimeError(f"Source dir missing: {BASE_DIR}")
    raw_items = []
    skipped = []
    archives = []
    for dp, dn, fn_list in os.walk(BASE_DIR):
        for f in sorted(fn_list):
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, BASE_DIR).replace("\\", "/")
            if f.lower().endswith(".zip"):
                extracted = os.path.splitext(full)[0]
                if os.path.isdir(extracted):
                    archives.append({"path": rel, "reason": "already_extracted"})
                else:
                    skipped.append({"path": rel, "reason": "zip_not_extracted"})
                continue
            mod, role_or_reason, leaf, skey = classify_file(rel)
            if mod is None:
                skipped.append({"path": rel, "reason": role_or_reason})
                continue
            raw_items.append({
                "module": mod,
                "role": role_or_reason,
                "leaf_title": leaf,
                "sort_key": skey,
                "rel": rel,
                "sub_dir": os.path.basename(dp),
                "label": os.path.splitext(f)[0],
                "md5": md5_file(full),
            })

    raw_items.sort(key=lambda x: (MODULE_ORDER.index(x["module"]), x["sort_key"], x["rel"]))

    # Deduplicate identical content per (module, md5, role)
    seen_md5 = {}
    sources = []
    per_mod_idx = collections.Counter()
    for it in raw_items:
        dedup_key = (it["module"], it["md5"], it["role"])
        if dedup_key in seen_md5:
            skipped.append({"path": it["rel"], "reason": f"identical_content:{it['md5'][:10]}"})
            continue
        seen_md5[dedup_key] = it["rel"]
        per_mod_idx[it["module"]] += 1
        idx = per_mod_idx[it["module"]]
        safe_label = re.sub(r"[^A-Za-z0-9_]+", "_", it["label"])
        sources.append({
            "key": f"{it['module']}_{idx:03d}_{safe_label}",
            "module": it["module"],
            "module_title": MODULE_TITLES[it["module"]],
            "sub_dir": it["sub_dir"],
            "role": it["role"],
            "chapter": it["module"],
            "label": it["label"],
            "leaf_title": it["leaf_title"],
            "path": it["rel"],
            "md5": it["md5"],
        })

    out_dir = os.path.join(ROOT, "books", BOOK_ID)
    os.makedirs(out_dir, exist_ok=True)
    manifest = {
        "book_id": BOOK_ID,
        "book_name": BOOK_NAME,
        "series": SERIES,
        "category": "教师资源",
        "subject_id": 9,
        "subject_name": "必修数学",
        "base_dir": BASE_REL,
        "meta": {
            "module_order": MODULE_ORDER,
            "module_titles": MODULE_TITLES,
        },
        "archives": archives,
        "sources": sources,
        "skipped": skipped,
    }
    src_path = os.path.join(out_dir, "sources.json")
    with open(src_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    skip_reasons = collections.Counter(x["reason"].split(":")[0] for x in skipped)
    excl = (
        f"已排除：`建議教案及教師例題`（{skip_reasons.get('teacher_appendix', 0)} 份教案／教師例題附錄）、"
        f"`附加學習資源套`（{skip_reasons.get('supplementary_notes_only', 0)} 份知識提示資料，无独立习题）、"
        f"TSA 模擬試卷答題簿（{skip_reasons.get('tsa_answer_booklet', 0)} 份）、應試萬用套 Contents（{skip_reasons.get('exam_pack_contents', 0)} 份）、"
        f"及 MD5 完全重复副本（{skip_reasons.get('identical_content', 0)} 份：作業共用答案），另非 docx 檔 {skip_reasons.get('non_docx', 0)} 份。"
    )
    uncl = {k: v for k, v in skip_reasons.items() if k.startswith("unclassified") or k.startswith("unknown")}
    lines = [
        f"# {BOOK_NAME}",
        "",
        "学科：DSE > 必修数学（`subject_id=9`）",
        "",
        "以下为拟录题完整两级章节目录（顶层版本已含册次与语言，下级章节不含 `3A` / `_C` / `_S_C` / 压缩包套娃名）。章节与小节标题均直接从真实 docx 题头核实（Workbook 章题、Question Bank 練習題頭、應試萬用套 Main 章題、必備技巧 Ans 題頭）。",
        excl,
        "",
    ]
    by_mod = collections.defaultdict(list)
    for s in sources:
        if s["role"] == "question" and s["leaf_title"]:
            if s["leaf_title"] not in by_mod[s["module"]]:
                by_mod[s["module"]].append(s["leaf_title"])
    total_leaves = 0
    for m_idx, mod in enumerate(MODULE_ORDER, 1):
        lines.append(f"- {MODULE_TITLES[mod]}")
        for l_idx, leaf in enumerate(by_mod[mod], 1):
            lines.append(f"  - {m_idx:02d}.{l_idx:02d} {leaf}")
            total_leaves += 1
    lines.append("")
    lines.append(f"合计：**{len(MODULE_ORDER)} 个一级模块，{total_leaves} 个末级文档节点**。")
    cat_path = os.path.join(out_dir, "CATALOG.md")
    with open(cat_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"[DONE] sources={len(sources)}, skipped={len(skipped)}, archives={len(archives)}, modules={len(MODULE_ORDER)}, leaves={total_leaves}")
    if uncl:
        print("  !! UNCLASSIFIED:", uncl)
    role_cnt = collections.Counter(s["role"] for s in sources)
    print("  Roles:", dict(role_cnt))
    for mod in MODULE_ORDER:
        cnt = sum(1 for s in sources if s["module"] == mod)
        qcnt = len(by_mod[mod])
        print(f"  {MODULE_TITLES[mod]:24s} ({mod:16s}): {cnt:3d} files, {qcnt:3d} leaves")
    print("  Skipped breakdown:", dict(collections.Counter(x['reason'] for x in skipped)))


if __name__ == "__main__":
    main()
