# -*- coding: utf-8 -*-
"""
Inventory, deduplicate, and generate `books/1B_TR_CN/sources.json` and `CATALOG.md`
for `教图 创新数学【教师资源 中文版】 1B`.

Adapted from `books/1A_TR_CN/build_sources.py` (same folder conventions).
1B-specific additions vs 1A:
  - `final_exam` 全年考試 (卷一/卷二, inline _Sol docs)
  - `bridging_s2` 升中二銜接練習 (10 units from Contents; Q + inline _Sol + shared Answers)
  - `exam` is 下學期考試 (2023 + current), not 上學期
  - Workbook includes RevMC 綜合測驗（多項選擇題）leaf
  - QB includes 9.0 / 10.0 / 12.0 概念重温 leaves; ic only for Ch07-10
Chapter/section Chinese titles verified directly from QB/WB/LessonWS docx headers.
"""
import collections
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOK_ID = "1B_TR_CN"
BOOK_NAME = "教图 创新数学【教师资源 中文版】 1B"
SERIES = "教图 创新数学【教师资源 中文版】"
BASE_REL = "docs/教图 创新数学【教师资源 中文版】/教图 创新数学【教师资源 中文版】1B"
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
    "final_exam",
    "tsa_ws",
    "tsa_pack",
    "dse_pack",
    "dse_mock",
    "bridging_s2",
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
    "exam": "10 下學期考試",
    "final_exam": "11 全年考試",
    "tsa_ws": "12 TSA 備試工作紙",
    "tsa_pack": "13 TSA 備試套",
    "dse_pack": "14 DSE 備試套",
    "dse_mock": "15 初中課題 DSE 模擬試卷",
    "bridging_s2": "16 升中二銜接練習",
}

CH_TITLES = {
    7: "第7章 數值估算",
    8: "第8章 坐標幾何 (1)",
    9: "第9章 百分法 (1)",
    10: "第10章 恆等式",
    11: "第11章 角與平行線",
    12: "第12章 統計圖 (1)",
}

SEC_TITLES = {
    "7.1": "7.1 位值與近似值",
    "7.2": "7.2 有效數字",
    "7.3": "7.3 日常生活中的估算",
    "8.1": "8.1 直角坐標系",
    "8.2": "8.2 兩點之間的距離",
    "8.3": "8.3 平面圖形的面積",
    "8.4": "8.4 變換",
    "9.0": "9.0 概念重温",
    "9.1": "9.1 百分法的簡易應用",
    "9.2": "9.2 百分變化",
    "9.3": "9.3 盈利與虧蝕",
    "9.4": "9.4 折扣",
    "10.0": "10.0 概念重温",
    "10.1": "10.1 恆等式的意義",
    "10.2": "10.2 平方差",
    "10.3": "10.3 完全平方",
    "11.1": "11.1 涉及相交線的角",
    "11.2": "11.2 平行線",
    "11.3": "11.3 涉及平行線的角",
    "11.4": "11.4 涉及三角形的角",
    "11.5": "11.5 幾何證明簡介",
    "12.0": "12.0 概念重温",
    "12.1": "12.1 數據的組織",
    "12.2": "12.2 幹葉圖",
    "12.3": "12.3 直方圖",
    "12.4": "12.4 組合圖",
}

TSA_PACK_TITLES = {
    "NA03": "NA03 捨入至小數位及有效數字",
    "MSS26": "MSS26 坐標表示點的位置",
    "NA05": "NA05 百分增加、減少和變化",
    "NA12": "NA12 判別方程是否恆等式",
    "MSS19": "MSS19 相交線的角求未知量",
    "DH28": "DH28 以不同分組方法組織數據",
    "DH29": "DH29 製作幹葉圖和直方圖",
}

TSA_PACK_ORDER = ["NA03", "MSS26", "NA05", "NA12", "MSS19", "DH28", "DH29"]

BRIDGING_TITLES = {
    1: "01 代數式",
    2: "02 一元一次方程",
    3: "03 多項式",
    4: "04 面積和體積 (1)",
    5: "05 數值估算",
    6: "06 坐標幾何 (1)",
    7: "07 百分法 (1)",
    8: "08 恆等式",
    9: "09 角與平行線",
    10: "10 統計圖 (1)",
}


def md5_file(p: str) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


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
    if sub.startswith("1-建議教案及教師例題"):
        return None, "teaching_plan_appendix", None, None
    if sub.startswith("6-附加學習資源套"):
        return None, "supplementary_notes_only", None, None

    # 16 Bridging to S2 (top folder 1-銜接資源)
    if top.startswith("1-銜接資源"):
        if "Contents" in stem:
            return None, "contents", None, None
        if "Answers" in stem:
            return "bridging_s2", "answer", None, (99, 2, 0, fn)
        m = re.search(r"S2_?0?(\d+)", stem)
        unit = int(m.group(1)) if m else 99
        role = "solution" if "_Sol" in stem else "question"
        leaf = BRIDGING_TITLES.get(unit, stem)
        return "bridging_s2", role, leaf if role == "question" else None, (unit, 1 if role == "solution" else 0, 0, fn)

    # 01 Workbook
    if sub.startswith("8-作業"):
        if "Answers" in stem:
            return "wb", "answer", None, (0, 99, 0, fn)
        if "RevMC" in stem:
            role = "solution" if "SolQAS" in stem else "question"
            return "wb", role, "綜合測驗（多項選擇題）", (13, 1 if role == "solution" else 0, 0, fn)
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        if "SolQAS" in stem:
            return "wb", "solution", CH_TITLES[ch], (ch, 1, 0, fn)
        return "wb", "question", CH_TITLES[ch], (ch, 0, 0, fn)

    # 02 Question Bank
    if sub.startswith("6-題目庫"):
        m = re.search(r"Ch0?(\d+)_(\d+\.\d+|ic|mc)", stem, re.I)
        if m:
            ch = int(m.group(1))
            tag = m.group(2).lower()
            if tag == "ic":
                return "qb", "question", f"第{ch}章 綜合專區", (ch, 90, 0, fn)
            if tag == "mc":
                return "qb", "question", f"第{ch}章 多項選擇題", (ch, 95, 0, fn)
            sec_num = int(tag.split(".")[1])
            return "qb", "question", SEC_TITLES.get(tag, tag), (ch, sec_num, 0, fn)
        return "qb", "question", stem, (99, 0, 0, fn)

    # 03 Lesson Worksheets
    if sub.startswith("4-課堂工作紙") or sub.startswith("5-課堂工作紙"):
        tier = "基礎" if "基礎" in sub else "強化"
        tier_ord = 0 if tier == "基礎" else 1
        m = re.search(r"Ch0?(\d+)_(\d+\.\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        sec = m.group(2) if m else stem
        sec_num = int(sec.split(".")[1]) if "." in sec else 0
        role = "solution" if "_Sol" in stem else "question"
        leaf = f"{tier} · {SEC_TITLES.get(sec, sec)}"
        return "lesson_ws", role, leaf if role == "question" else None, (tier_ord, ch, sec_num, 1 if role == "solution" else 0, fn)

    # 04 Further Practice
    if sub.startswith("10-延伸訓練") or sub.startswith("11-延伸訓練"):
        tier = "基礎" if "基礎" in sub else "強化"
        tier_ord = 0 if tier == "基礎" else 1
        m = re.search(r"Ch0?(\d+)_(\d+\.\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        sec = m.group(2) if m else stem
        sec_num = int(sec.split(".")[1]) if "." in sec else 0
        role = "solution" if "_Sol" in stem else "question"
        leaf = f"{tier} · {SEC_TITLES.get(sec, sec)}"
        return "further_practice", role, leaf if role == "question" else None, (tier_ord, ch, sec_num, 1 if role == "solution" else 0, fn)

    # 05 Preparation Worksheets
    if sub.startswith("3-預習工作紙"):
        m = re.search(r"Ch0?(\d+)_(\d+\.\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        sec = m.group(2) if m else stem
        sec_num = int(sec.split(".")[1]) if "." in sec else 0
        return "prep_ws", "question", SEC_TITLES.get(sec, sec), (ch, sec_num, 0, fn)

    # 06 Example Worksheets (2025)
    if sub.startswith("9-教師例題工作紙"):
        m_ans = re.search(r"Ch0?(\d+)_ExampleWS_Ans", stem, re.I)
        if m_ans:
            ch = int(m_ans.group(1))
            return "example_ws", "answer", None, (ch, 99, 1, fn)
        m = re.search(r"Ch0?(\d+)_(\d+)_ExampleWS", stem, re.I)
        if m:
            ch = int(m.group(1))
            sec_i = int(m.group(2))
            sec = f"{ch}.{sec_i}"
            return "example_ws", "question", SEC_TITLES.get(sec, sec), (ch, sec_i, 0, fn)
        return "example_ws", "question", stem, (99, 0, 0, fn)

    # 07 MCQ Practice
    if sub.startswith("12-MCQ"):
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        role = "solution" if "_QAS" in stem else "question"
        return "mcq_practice", role, CH_TITLES[ch] if role == "question" else None, (ch, 1 if role == "solution" else 0, 0, fn)

    # 08 Section Quiz
    if sub.startswith("1-本節小測"):
        m = re.search(r"Ch0?(\d+)_(\d+\.\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        sec = m.group(2) if m else stem
        sec_num = int(sec.split(".")[1]) if "." in sec else 0
        role = "solution" if "_Sol" in stem else "question"
        return "section_quiz", role, SEC_TITLES.get(sec, sec) if role == "question" else None, (ch, sec_num, 1 if role == "solution" else 0, fn)

    # 09 Chapter Test
    if sub.startswith("4-本章測驗"):
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        is_pre = "_pre_" in stem.lower()
        role = "solution" if "_sol" in stem.lower() else "question"
        leaf = f"{CH_TITLES[ch]} 測驗（前測）" if is_pre else f"{CH_TITLES[ch]} 測驗"
        return "chapter_test", role, leaf if role == "question" else None, (ch, 0 if is_pre else 1, 1 if role == "solution" else 0, fn)

    # 10 Term Exam (下學期考試)
    if sub.startswith("5-下學期考試"):
        is_2023 = "2023" in stem
        role = "solution" if "_sol" in stem.lower() else "question"
        leaf = "下學期考試 (2023)" if is_2023 else "下學期考試"
        return "exam", role, leaf if role == "question" else None, (1 if is_2023 else 0, 1 if role == "solution" else 0, 0, fn)

    # 11 Final Exam (全年考試 卷一/卷二)
    if sub.startswith("3-全年考試"):
        m = re.search(r"_YA_P(\d+)", stem, re.I)
        pno = int(m.group(1)) if m else 99
        role = "solution" if "_sol" in stem.lower() else "question"
        leaf = f"全年考試 卷{'一' if pno == 1 else '二'}"
        return "final_exam", role, leaf if role == "question" else None, (pno, 1 if role == "solution" else 0, 0, fn)

    # 12 TSA Worksheets & 13 TSA Pack
    if sub.startswith("1-TSA 備試"):
        sub2 = parts[2] if len(parts) > 2 else ""
        if "備試工作紙" in sub2:
            m = re.search(r"Ch0?(\d+)", stem, re.I)
            ch = int(m.group(1)) if m else 99
            role = "solution" if "_Sol" in stem else "question"
            return "tsa_ws", role, CH_TITLES[ch] if role == "question" else None, (ch, 1 if role == "solution" else 0, 0, fn)
        else:
            m = re.search(r"C_([A-Z]+\d+)_SET\d+_([QAS])", stem)
            code = m.group(1) if m else stem
            qas = m.group(2) if m else "Q"
            role = {"Q": "question", "A": "answer", "S": "solution"}[qas]
            ord_idx = TSA_PACK_ORDER.index(code) if code in TSA_PACK_ORDER else 99
            r_ord = {"Q": 0, "A": 1, "S": 2}[qas]
            return "tsa_pack", role, TSA_PACK_TITLES.get(code, code) if role == "question" else None, (ord_idx, r_ord, 0, fn)

    # 14 DSE Pack
    if sub.startswith("2-DSE 備試"):
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        role = "solution" if "_Sol" in stem else "question"
        return "dse_pack", role, CH_TITLES[ch] if role == "question" else None, (ch, 1 if role == "solution" else 0, 0, fn)

    # 15 DSE Mock Exam
    if sub.startswith("3-初中課題 DSE 模擬試卷"):
        if "Answers" in stem:
            return "dse_mock", "answer", None, (99, 2, 0, fn)
        m = re.search(r"Paper(\d+)", stem, re.I)
        pno = int(m.group(1)) if m else 99
        role = "solution" if "_T_" in stem else "question"
        leaf = f"模擬試卷{('一' if pno == 1 else '二')}"
        return "dse_mock", role, leaf if role == "question" else None, (pno, 1 if role == "solution" else 0, 0, fn)

    return None, f"unclassified:{sub}", None, None


def main():
    raw_items = []
    skipped = []
    for dp, dn, fn in os.walk(BASE_DIR):
        for f in sorted(fn):
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, BASE_DIR).replace("\\", "/")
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

    raw_items.sort(key=lambda x: (MODULE_ORDER.index(x["module"]), x["sort_key"]))

    seen_md5 = set()
    sources = []
    per_mod_idx = collections.Counter()
    for it in raw_items:
        dedup_key = (it["module"], it["md5"], it["role"])
        if it["role"] == "answer" and dedup_key in seen_md5:
            skipped.append({"path": it["rel"], "reason": f"duplicate_md5:{it['md5'][:10]}"})
            continue
        seen_md5.add(dedup_key)
        per_mod_idx[it["module"]] += 1
        idx = per_mod_idx[it["module"]]
        sources.append({
            "key": f"{it['module']}_{idx:03d}_{it['label']}",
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
        "archives": [],
        "sources": sources,
        "skipped": skipped,
    }
    src_path = os.path.join(out_dir, "sources.json")
    with open(src_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    lines = [
        f"# {BOOK_NAME}",
        "",
        "学科：DSE > 必修数学（`subject_id=9`）",
        "",
        "以下为拟录题完整两级章节目录（顶层版本已含册次与语言，下级章节不含 `1B` / `_C` / `_S_C` / 压缩包套娃名）。",
        "已排除：`1-建議教案及教師例題`（12 份教案附录）、`6-附加學習資源套`（29 份重要提示资料，无独立习题）、銜接練習 `Contents`（1 份）及 MD5 完全重复的 `WB_1B_Answers_C.docx` 副本（6 份）。",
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
    cat_path = os.path.join(out_dir, "CATALOG.md")
    with open(cat_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"[DONE] sources={len(sources)}, skipped={len(skipped)}, modules={len(MODULE_ORDER)}, leaves={total_leaves}")
    for mod in MODULE_ORDER:
        cnt = sum(1 for s in sources if s["module"] == mod)
        qcnt = len(by_mod[mod])
        print(f"  {MODULE_TITLES[mod]:24s} ({mod:16s}): {cnt:3d} files, {qcnt:2d} leaves")
    skip_reasons = collections.Counter(x["reason"].split(":")[0] for x in skipped)
    print("  Skipped breakdown:", dict(skip_reasons))
    for x in skipped:
        if not x["reason"].startswith("duplicate_md5"):
            print("  SKIP", x["reason"], x["path"])


if __name__ == "__main__":
    main()
