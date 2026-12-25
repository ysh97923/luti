# -*- coding: utf-8 -*-
"""
Inventory, deduplicate, and generate `books/2B_TR_CN/sources.json` and `CATALOG.md`
for `教图 创新数学【教师资源 中文版】 2B`.
"""
import collections
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOK_ID = "2B_TR_CN"
BOOK_NAME = "教图 创新数学【教师资源 中文版】 2B"
SERIES = "教图 创新数学【教师资源 中文版】"
BASE_REL = "docs/教图 创新数学【教师资源 中文版】/教图 创新数学【教师资源 中文版】2B"
BASE_DIR = os.path.join(ROOT, BASE_REL)

MODULE_ORDER = [
    "wb",
    "qb",
    "lesson_ws",
    "further_practice",
    "prep_ws",
    "mcq_practice",
    "section_quiz",
    "chapter_test",
    "exam",
    "tsa_ws",
    "dse_ws",
    "dse_mock",
    "ks2_ws",
]

MODULE_TITLES = {
    "wb": "01 作業",
    "qb": "02 題目庫",
    "lesson_ws": "03 課堂工作紙",
    "further_practice": "04 延伸訓練",
    "prep_ws": "05 預習工作紙",
    "mcq_practice": "06 MCQ 強化練習",
    "section_quiz": "07 本節小測",
    "chapter_test": "08 本章測驗",
    "exam": "09 考試",
    "tsa_ws": "10 TSA 備試工作紙",
    "dse_ws": "11 DSE 備試工作紙",
    "dse_mock": "12 初中課題 DSE 模擬試卷",
    "ks2_ws": "13 必備技巧工作紙",
}

CH_TITLES = {
    7: "第7章 相似三角形",
    8: "第8章 整數指數律",
    9: "第9章 三角形與多邊形",
    10: "第10章 三角學 (1)",
    11: "第11章 面積和體積 (2)",
    12: "第12章 統計圖 (2)",
}

SEC_TITLES = {
    "7.0": "7.0 概念重温",
    "7.1": "7.1 相似三角形的概念",
    "7.2": "7.2 相似三角形的判別條件",
    "7.3": "7.3 續相似三角形",
    "7.4": "7.4 相似平面圖形",
    "8.0": "8.0 概念重温",
    "8.1": "8.1 零指數及負整數指數",
    "8.2": "8.2 科學記數法",
    "8.3": "8.3 十進制與二進制",
    "9.0": "9.0 概念重温",
    "9.1": "9.1 特殊三角形",
    "9.2": "9.2 涉及特殊三角形的證明",
    "9.3": "9.3 多邊形的內角和",
    "9.4": "9.4 多邊形的外角和",
    "9.6": "9.6 幾何作圖",
    "10.0": "10.0 概念重温",
    "10.1": "10.1 三角比的簡介",
    "10.2": "10.2 正弦",
    "10.3": "10.3 餘弦",
    "10.4": "10.4 正切",
    "10.5": "10.5 三角學的簡易應用",
    "11.1": "11.1 圓周及弧長",
    "11.2": "11.2 圓及扇形的面積",
    "11.3": "11.3 圓柱體的體積及總表面面積",
    "12.0": "12.0 概念重温",
    "12.1": "12.1 頻數多邊形及頻數曲線",
    "12.2": "12.2 累積頻數多邊形及累積頻數曲線",
    "12.3": "12.3 統計圖的應用及誤用",
}

KS2_TITLES = {
    "A01": "A01 整除性判別方法",
    "A02": "A02 因數與倍數",
    "A03": "A03 算術運算",
    "A04": "A04 簡易方程",
    "A05": "A05 百分法",
    "A06": "A06 近似值",
    "A07": "A07 速率",
    "A08": "A08 求積法",
    "A09": "A09 角",
    "A10": "A10 統計圖",
}
KS2_ORDER = ["A01", "A02", "A03", "A04", "A05", "A06", "A07", "A08", "A09", "A10"]


def md5_file(p: str) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sec_of(stem: str):
    m = re.search(r"_(\d+\.\d+)_S(?:ol)?_C$", stem)
    if m:
        return m.group(1)
    m = re.search(r"Ch0?(\d+)_(\d+\.\d+)", stem, re.I)
    if m:
        return m.group(2)
    return None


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
    if sub == "建議教案及教師例題":
        return None, "teacher_appendix", None, None
    if sub == "附加學習資源套":
        return None, "supplementary_notes_only", None, None

    # 01 Workbook
    if sub == "作業":
        if "Answers" in stem:
            return "wb", "answer", None, (99, 99, 0, fn)
        if "RevisionTest" in stem:
            return "wb", "solution", "綜合測驗（多項選擇題）", (99, 1, 0, fn)
        if "RevMC" in stem:
            return "wb", "question", "綜合測驗（多項選擇題）", (99, 0, 0, fn)
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        if "SolQAS" in stem:
            return "wb", "solution", CH_TITLES.get(ch, stem), (ch, 1, 0, fn)
        return "wb", "question", CH_TITLES.get(ch, stem), (ch, 0, 0, fn)

    # 06 MCQ Practice
    if sub.startswith("MCQ"):
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        role = "solution" if "_QAS" in stem else "question"
        return "mcq_practice", role, CH_TITLES.get(ch, stem), (ch, 1 if role == "solution" else 0, 0, fn)

    # 03 Lesson Worksheets
    if sub == "課堂工作紙":
        tier = "基礎" if "基礎" in rel else "強化"
        tier_ord = 0 if tier == "基礎" else 1
        sec = sec_of(stem) or stem
        role = "solution" if "_Sol_" in stem else "question"
        leaf = f"{tier} · {SEC_TITLES.get(sec, sec)}"
        ch = int(sec.split(".")[0]) if "." in sec else 99
        sec_num = int(sec.split(".")[1]) if "." in sec else 0
        return "lesson_ws", role, leaf, (tier_ord, ch, sec_num, 1 if role == "solution" else 0, fn)

    # 04 Further Practice (dual trees: 延伸訓練（2B）/** and 延伸訓練（基礎）/**)
    if sub.startswith("延伸訓練"):
        tier = "強化" if ("強化" in rel or "Boosting" in stem) else "基礎"
        tier_ord = 0 if tier == "基礎" else 1
        sec = sec_of(stem) or stem
        role = "solution" if "_Sol_" in stem else "question"
        leaf = f"{tier} · {SEC_TITLES.get(sec, sec)}"
        ch = int(sec.split(".")[0]) if "." in sec else 99
        sec_num = int(sec.split(".")[1]) if "." in sec else 0
        return "further_practice", role, leaf, (tier_ord, ch, sec_num, 1 if role == "solution" else 0, fn)

    # 05 Preparation Worksheets
    if sub == "預習工作紙":
        sec = sec_of(stem) or stem
        ch = int(sec.split(".")[0]) if "." in sec else 99
        sec_num = int(sec.split(".")[1]) if "." in sec else 0
        return "prep_ws", "question", SEC_TITLES.get(sec, sec), (ch, sec_num, 0, fn)

    # 13 Essential Skills Worksheets (KS2)
    if sub == "必備技巧工作紙":
        code = None
        for part in parts:
            mm = re.search(r"KS2_(A\d\d)_", part)
            if mm:
                code = mm.group(1)
                break
        ord_idx = KS2_ORDER.index(code) if code in KS2_ORDER else 99
        leaf = KS2_TITLES.get(code, stem)
        if "_Ans_" in stem:
            return "ks2_ws", "answer", leaf, (ord_idx, 90, 0, fn)
        if "_Sol_" in stem:
            return "ks2_ws", "solution", leaf, (ord_idx, 91, 0, fn)
        mnum = re.search(r"(\d+)_C$", stem)
        wnum = int(mnum.group(1)) if mnum else 0
        return "ks2_ws", "question", leaf, (ord_idx, wnum, 0, fn)

    # 07 Section Quiz
    if sub == "本節小測":
        sec = sec_of(stem) or stem
        role = "solution" if "_Sol_" in stem else "question"
        ch = int(sec.split(".")[0]) if "." in sec else 99
        sec_num = int(sec.split(".")[1]) if "." in sec else 0
        return "section_quiz", role, SEC_TITLES.get(sec, sec), (ch, sec_num, 1 if role == "solution" else 0, fn)

    # 08 Chapter Test
    if sub == "本章測驗":
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        is_pre = "_pre_" in stem.lower()
        role = "solution" if "_sol_" in stem.lower() else "question"
        leaf = f"{CH_TITLES.get(ch, stem)} 測驗（前測）" if is_pre else f"{CH_TITLES.get(ch, stem)} 測驗"
        return "chapter_test", role, leaf, (ch, 0 if is_pre else 1, 1 if role == "solution" else 0, fn)

    # 09 Term Exam (下學期考試)
    if sub == "下學期考試":
        is_2023 = "2023" in stem
        role = "solution" if "_Sol_" in stem else "question"
        leaf = "下學期考試 (2023)" if is_2023 else "下學期考試"
        return "exam", role, leaf, (1 if is_2023 else 0, 1 if role == "solution" else 0, 0, fn)

    # 09 Final Exam (全年考試)
    if sub == "全年考試":
        is_p2 = "YA_P2" in stem
        role = "solution" if "_Sol" in stem else "question"
        leaf = "全年考試 卷二" if is_p2 else "全年考試 卷一"
        return "exam", role, leaf, (3 if is_p2 else 2, 1 if role == "solution" else 0, 0, fn)

    # 02 Question Bank
    if sub == "題目庫":
        m = re.search(r"Ch0?(\d+)_(\d+\.\d+)", stem, re.I)
        if m:
            ch = int(m.group(1))
            sec = m.group(2)
            sec_num = int(sec.split(".")[1])
            return "qb", "question", SEC_TITLES.get(sec, sec), (ch, sec_num, 0, fn)
        m = re.search(r"Ch0?(\d+)_(ic|mc)", stem, re.I)
        if m:
            ch = int(m.group(1))
            if m.group(2).lower() == "ic":
                return "qb", "question", f"第{ch}章 綜合專區", (ch, 90, 0, fn)
            return "qb", "question", f"第{ch}章 多項選擇題", (ch, 95, 0, fn)
        return "qb", "question", stem, (99, 0, 0, fn)

    # 10 TSA Worksheets
    if sub == "TSA 備試工作紙":
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        role = "solution" if "_Sol_" in stem else "question"
        return "tsa_ws", role, CH_TITLES.get(ch, stem), (ch, 1 if role == "solution" else 0, 0, fn)

    # 11 DSE Worksheets
    if sub == "DSE 備試工作紙":
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        role = "solution" if "_Sol_" in stem else "question"
        return "dse_ws", role, CH_TITLES.get(ch, stem), (ch, 1 if role == "solution" else 0, 0, fn)

    # 12 DSE Mock Exam
    if sub == "初中課題 DSE 模擬試卷":
        if "Answers" in stem:
            return "dse_mock", "answer", None, (99, 2, 0, fn)
        is_p1 = "paper1" in stem.lower()
        role = "solution" if "_T_" in stem else "question"
        leaf = "模擬試卷一" if is_p1 else "模擬試卷二"
        return "dse_mock", role, leaf, (0 if is_p1 else 1, 1 if role == "solution" else 0, 0, fn)

    return None, f"unclassified:{top}/{sub}", None, None


def main():
    raw_items = []
    skipped = []
    archives = []
    not_extracted = []
    for dp, dn, fn in os.walk(BASE_DIR):
        for f in sorted(fn):
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, BASE_DIR).replace("\\", "/")
            if f.lower().endswith(".zip"):
                extracted = os.path.splitext(full)[0]
                if os.path.isdir(extracted):
                    archives.append({"path": rel, "reason": "already_extracted"})
                else:
                    not_extracted.append(rel)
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

    raw_items.sort(key=lambda x: (MODULE_ORDER.index(x["module"]), x["sort_key"]))

    # Deduplicate identical content per (module, role, md5) — covers the duplicated
    # Further Practice dual trees and the shared Workbook Answers copies.
    seen_md5 = set()
    sources = []
    per_mod_idx = collections.Counter()
    for it in raw_items:
        dedup_key = (it["module"], it["md5"], it["role"])
        if dedup_key in seen_md5:
            skipped.append({"path": it["rel"], "reason": f"identical_content:{it['md5'][:10]}"})
            continue
        seen_md5.add(dedup_key)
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
        f"及 MD5 完全重复副本（{skip_reasons.get('identical_content', 0)} 份：作業共用答案與延伸訓練雙樹重複）。已解压归档 {len(archives)} 个 zip（均有同名目录）。"
    )
    lines = [
        f"# {BOOK_NAME}",
        "",
        "学科：DSE > 必修数学（`subject_id=9`）",
        "",
        "以下为拟录题完整两级章节目录（顶层版本已含册次与语言，下级章节不含 `2B` / `_C` / `_S_C` / 压缩包套娃名）。",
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
    if not_extracted:
        print("  !! ZIPs without extracted dir:", not_extracted)
    for mod in MODULE_ORDER:
        cnt = sum(1 for s in sources if s["module"] == mod)
        qcnt = len(by_mod[mod])
        print(f"  {MODULE_TITLES[mod]:24s} ({mod:16s}): {cnt:3d} files, {qcnt:2d} leaves")
    print("  Skipped breakdown:", dict(collections.Counter(x['reason'] for x in skipped)))


if __name__ == "__main__":
    main()
