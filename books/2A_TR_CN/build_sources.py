# -*- coding: utf-8 -*-
"""
Inventory, deduplicate, and generate `books/2A_TR_CN/sources.json` and `CATALOG.md`
for `教图 创新数学【教师资源 中文版】 2A`.
"""
import collections
import hashlib
import json
import os
import re
import zipfile
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOK_ID = "2A_TR_CN"
BOOK_NAME = "教图 创新数学【教师资源 中文版】 2A"
SERIES = "教图 创新数学【教师资源 中文版】"
BASE_REL = "docs/教图 创新数学【教师资源 中文版】/教图 创新数学【教师资源 中文版】2A"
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
    "essential_ws",
    "dse_mock",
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
    "exam": "09 上學期考試",
    "tsa_ws": "10 TSA 備試工作紙",
    "dse_ws": "11 DSE 備試工作紙",
    "essential_ws": "12 必備技巧工作紙",
    "dse_mock": "13 初中課題 DSE 模擬試卷",
}

CH_TITLES = {
    1: "第1章 因式分解、代數分式及主項變換",
    2: "第2章 聯立方程",
    3: "第3章 量度與誤差",
    4: "第4章 率、比及比例",
    5: "第5章 畢氏定理",
    6: "第6章 全等三角形",
}

SEC_TITLES = {
    "1.1": "1.1 利用提取公因式作因式分解",
    "1.2": "1.2 利用併項法作因式分解",
    "1.3": "1.3 代數分式的乘法及除法",
    "1.4": "1.4 代數分式的加法及減法",
    "1.5": "1.5 公式的主項變換",
    "2.0": "2.0 概念重溫",
    "2.1": "2.1 二元一次方程",
    "2.2": "2.2 解聯立方程：圖解法",
    "2.3": "2.3 解聯立方程：代入消元法",
    "2.4": "2.4 解聯立方程：加減消元法",
    "2.5": "2.5 聯立方程的應用",
    "3.0": "3.0 概念重溫",
    "3.1": "3.1 量度中的誤差",
    "3.2": "3.2 相對誤差及百分誤差",
    "4.1": "4.1 率",
    "4.2": "4.2 比",
    "4.3": "4.3 比例",
    "4.4": "4.4 聯比",
    "4.5": "4.5 正比例與反比例",
    "5.1": "5.1 n次方根",
    "5.2": "5.2 畢氏定理及其證明",
    "5.3": "5.3 畢氏定理的逆定理",
    "5.4": "5.4 畢氏定理及其逆定理的應用",
    "6.0": "6.0 概念重溫",
    "6.1": "6.1 全等三角形的概念",
    "6.2": "6.2 全等三角形的判別條件",
    "6.3": "6.3 續全等三角形",
    "6.4": "6.4 全等平面圖形",
}

KS2_TOPIC_ORD = {f"A{i:02d}": i for i in range(1, 11)}


def md5_file(p: str) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def worksheet_title(full_path: str) -> str:
    """Read KS2 worksheet title (3rd paragraph) from a .docx question file."""
    try:
        z = zipfile.ZipFile(full_path)
        root = ET.fromstring(z.read("word/document.xml"))
        paras = []
        for p in root.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"):
            txt = "".join((n.text or "") for n in p.iter() if n.tag.endswith("}t"))
            if txt.strip():
                paras.append(txt.strip())
            if len(paras) >= 6:
                break
        cand = paras[2] if len(paras) > 2 else ""
        cand = re.sub(r"（KS3參考.*$", "", cand).strip()
        cand = re.sub(r"\(KS3參考.*$", "", cand).strip()
        if cand and "(" not in cand[:2]:
            return cand
        for t in paras:
            t2 = re.sub(r"（KS3參考.*$", "", t).strip()
            if re.search(r"\(\d+\)\s*$", t2):
                return t2
        return cand
    except Exception:
        return ""


def classify_file(rel: str, full_path: str):
    """Return (module, role_or_reason, leaf_title, sort_key) or (None, reason, None, None)."""
    parts = rel.replace("\\", "/").split("/")
    fn = parts[-1]
    stem = os.path.splitext(fn)[0]
    if fn.startswith("~$") or fn.startswith(".~"):
        return None, "temp_lock", None, None
    if not fn.lower().endswith(".docx"):
        return None, "non_docx", None, None

    # Excluded non-exercise folders
    if any("建議教案及教師例題" in p for p in parts):
        return None, "teaching_plan_appendix", None, None
    if any("附加學習資源套" in p for p in parts):
        return None, "supplementary_notes_only", None, None

    # 01 Workbook
    if any("作業" == p for p in parts) and any("Workbook" in p for p in parts):
        if "Answers" in stem:
            return "wb", "answer", None, (0, 99, 0, fn)
        if "RevMC" in stem:
            role = "solution" if "SolQAS" in stem else "question"
            return "wb", role, "綜合測驗（多項選擇題）" if role == "question" else None, (7, 1 if role == "solution" else 0, 0, fn)
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        role = "solution" if "SolQAS" in stem else "question"
        return "wb", role, CH_TITLES.get(ch, f"第{ch}章") if role == "question" else None, (ch, 1 if role == "solution" else 0, 0, fn)

    # 02 Question Bank
    if any("題目庫" in p for p in parts):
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
    if any("課堂工作紙" in p for p in parts):
        tier = "基礎" if any("課堂工作紙（基礎）" in p for p in parts) else "強化"
        tier_ord = 0 if tier == "基礎" else 1
        m = re.search(r"Ch0?(\d+)_(\d+\.\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        sec = m.group(2) if m else stem
        sec_num = int(sec.split(".")[1]) if "." in sec else 0
        role = "solution" if "_Sol" in stem else "question"
        leaf = f"{tier} · {SEC_TITLES.get(sec, sec)}"
        return "lesson_ws", role, leaf if role == "question" else None, (tier_ord, ch, sec_num, 1 if role == "solution" else 0, fn)

    # 04 Further Practice
    if any("延伸訓練" in p for p in parts):
        tier = "基礎" if any("延伸訓練（基礎）" in p for p in parts) else "強化"
        tier_ord = 0 if tier == "基礎" else 1
        m = re.search(r"Ch0?(\d+)_(\d+\.\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        sec = m.group(2) if m else stem
        sec_num = int(sec.split(".")[1]) if "." in sec else 0
        role = "solution" if "_Sol" in stem else "question"
        leaf = f"{tier} · {SEC_TITLES.get(sec, sec)}"
        return "further_practice", role, leaf if role == "question" else None, (tier_ord, ch, sec_num, 1 if role == "solution" else 0, fn)

    # 05 Preparation Worksheets
    if any("預習工作紙" in p for p in parts):
        m = re.search(r"Ch0?(\d+)_(\d+\.\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        sec = m.group(2) if m else stem
        sec_num = int(sec.split(".")[1]) if "." in sec else 0
        return "prep_ws", "question", SEC_TITLES.get(sec, sec), (ch, sec_num, 0, fn)

    # 06 MCQ Practice
    if any("MCQ" in p and "強化練習" in p for p in parts):
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        role = "solution" if "_QAS" in stem else "question"
        return "mcq_practice", role, CH_TITLES.get(ch, f"第{ch}章") if role == "question" else None, (ch, 1 if role == "solution" else 0, 0, fn)

    # 07 Section Quiz
    if any("本節小測" in p for p in parts):
        m = re.search(r"Ch0?(\d+)_(\d+\.\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        sec = m.group(2) if m else stem
        sec_num = int(sec.split(".")[1]) if "." in sec else 0
        role = "solution" if "_Sol" in stem else "question"
        return "section_quiz", role, SEC_TITLES.get(sec, sec) if role == "question" else None, (ch, sec_num, 1 if role == "solution" else 0, fn)

    # 08 Chapter Test
    if any("本章測驗" in p for p in parts):
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        is_pre = "_pre_" in stem.lower()
        role = "solution" if "_sol" in stem.lower() else "question"
        leaf = f"{CH_TITLES.get(ch, f'第{ch}章')} 測驗（前測）" if is_pre else f"{CH_TITLES.get(ch, f'第{ch}章')} 測驗"
        return "chapter_test", role, leaf if role == "question" else None, (ch, 0 if is_pre else 1, 1 if role == "solution" else 0, fn)

    # 09 Term Exam
    if any("上學期考試" in p for p in parts):
        is_2023 = "2023" in stem
        role = "solution" if "_Sol" in stem else "question"
        leaf = "上學期考試 (2023)" if is_2023 else "上學期考試"
        return "exam", role, leaf if role == "question" else None, (1 if is_2023 else 0, 1 if role == "solution" else 0, 0, fn)

    # 10 TSA Worksheets
    if any("TSA 備試工作紙" in p for p in parts):
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        role = "solution" if "_Sol" in stem else "question"
        return "tsa_ws", role, CH_TITLES.get(ch, f"第{ch}章") if role == "question" else None, (ch, 1 if role == "solution" else 0, 0, fn)

    # 11 DSE Worksheets
    if any("DSE 備試工作紙" in p for p in parts):
        m = re.search(r"Ch0?(\d+)", stem, re.I)
        ch = int(m.group(1)) if m else 99
        role = "solution" if "_Sol" in stem else "question"
        return "dse_ws", role, CH_TITLES.get(ch, f"第{ch}章") if role == "question" else None, (ch, 1 if role == "solution" else 0, 0, fn)

    # 12 Essential Skills Worksheets (KS2)
    if any("必備技巧工作紙" in p for p in parts):
        mt = re.search(r"KS2_(A\d+)", rel)
        topic = mt.group(1) if mt else "A00"
        t_ord = KS2_TOPIC_ORD.get(topic, 99)
        if "_Ans_" in stem or stem.endswith("_Ans_C"):
            return "essential_ws", "answer", None, (t_ord, 2, 0, fn)
        if "_Sol_" in stem:
            return "essential_ws", "solution", None, (t_ord, 1, 0, fn)
        mw = re.search(r"(\d+)_C$", stem)
        ws_num = int(mw.group(1)) if mw else 0
        leaf = worksheet_title(full_path) or stem
        return "essential_ws", "question", leaf, (t_ord, 0, ws_num, fn)

    # 13 DSE Mock Exam
    if any("初中課題 DSE 模擬試卷" in p for p in parts):
        if "Answers" in stem:
            return "dse_mock", "answer", None, (99, 2, 0, fn)
        pno = 1 if "paper1" in stem.lower() else 2
        role = "solution" if "_T_" in stem else "question"
        leaf = "模擬試卷一" if pno == 1 else "模擬試卷二"
        return "dse_mock", role, leaf if role == "question" else None, (pno, 1 if role == "solution" else 0, 0, fn)

    return None, f"unclassified:{parts[0] if parts else ''}", None, None


def main():
    raw_items = []
    skipped = []
    for dp, dn, fn in os.walk(BASE_DIR):
        for f in sorted(fn):
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, BASE_DIR).replace("\\", "/")
            mod, role_or_reason, leaf, skey = classify_file(rel, full)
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

    # Deduplicate by (module, md5, role) for ALL roles (WB Answers x7, FurtherPractice Basic twin trees)
    seen_md5 = set()
    sources = []
    per_mod_idx = collections.Counter()
    for it in raw_items:
        dedup_key = (it["module"], it["md5"], it["role"])
        if dedup_key in seen_md5:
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
    with open(os.path.join(out_dir, "sources.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    lines = [
        f"# {BOOK_NAME}",
        "",
        "学科：DSE > 必修数学（`subject_id=9`）",
        "",
        "以下为拟录题完整两级章节目录（顶层版本已含册次与语言，下级章节不含 `2A` / `_C` / `_S_C` / 压缩包套娃名）。",
        "已排除：`建議教案及教師例題`（12 份教案附录）、`附加學習資源套`（31 份重要提示资料，无独立习题）及 MD5 完全重复副本（`WB_2A_Answers_C.docx` 6 份 + 延伸訓練（基礎）双树重复 46 份）。",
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
    with open(os.path.join(out_dir, "CATALOG.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"[DONE] sources={len(sources)}, skipped={len(skipped)}, modules={len(MODULE_ORDER)}, leaves={total_leaves}")
    for mod in MODULE_ORDER:
        cnt = sum(1 for s in sources if s["module"] == mod)
        qcnt = len(by_mod[mod])
        print(f"  {MODULE_TITLES[mod]:24s} ({mod:16s}): {cnt:3d} files, {qcnt:2d} leaves")
    skip_reasons = collections.Counter(x["reason"].split(":")[0] for x in skipped)
    print("  Skipped breakdown:", dict(skip_reasons))
    # KS2 leaf validation
    ks2_leaves = [s["leaf_title"] for s in sources if s["module"] == "essential_ws" and s["role"] == "question"]
    print(f"  KS2 question leaves: {len(ks2_leaves)}, unique: {len(set(ks2_leaves))}")
    for t in ks2_leaves:
        if not t or len(t) > 60:
            print("  [WARN KS2 leaf]", repr(t))


if __name__ == "__main__":
    main()
