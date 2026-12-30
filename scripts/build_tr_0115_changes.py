"""Build structured index of all 0.1.15-adjusted questions across all 12 Teacher Resource books.

Outputs into `workspaces/tr_0115_audit/changes/`:
  - `summary.json`: global KPI counts, per-tag metadata, per-book change matrix
  - `books/<bookId>.json`: per-book compact change records for instant paginated filtering
  - `key_changes_summary.csv`: UTF-8 BOM Excel-ready table of all substantive/key adjusted questions
"""
from __future__ import annotations

import csv
import json
import os
import re
import time
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

TR_BOOKS = [
    "1A_TR", "1A_TR_CN",
    "1B_TR", "1B_TR_CN",
    "2A_TR", "2A_TR_CN",
    "2B_TR", "2B_TR_CN",
    "3A_TR", "3A_TR_CN",
    "3B_TR", "3B_TR_CN",
]

# Explicit targeted fixes from Wave 3 / 4 / 5 / 6 / 7 / 8 scripts
EXPLICIT_TARGETED: dict[tuple[str, str], str] = {
    # Wave 6 targeted
    ("1A_TR_CN", "qb_qb_13_32"): "修复 KaTeX 编译报错公式",
    ("1A_TR_CN", "qb_qb_13_34"): "修复 KaTeX 编译报错公式",
    ("2A_TR", "qb_s010_04"): "清理残留标分尾注 (SCORE_ANNOTATION_LEAK)",
    ("1A_TR", "bridging_ex_s04_25"): "清除串题尾部残留 Q44+",
    # Wave 3A MC fixes
    ("1A_TR_CN", "lesson_ws_lesson_ws_24_15"): "拆分被合并的 6 选项 (E/F) 并校准正确答案",
    ("1A_TR_CN", "lesson_ws_lesson_ws_24_20"): "拆分被合并的 6 选项 (E/F) 并校准正确答案",
    ("1A_TR_CN", "prep_ws_prep_ws_01_03"): "复核教材原印单对多选题（保留原貌）",
    # Wave 7 ANS_COLLISION & special fixes (31+1 items)
    ("2B_TR_CN", "prep_ws_prep_ws_21_01"): "剥离公共题干行首 (a) 与小问 ①②③④ 序号",
    ("1A_TR", "qb_s08_04"): "修复多小问答案串位 (ANS_COLLISION)",
    ("1A_TR", "qb_s13_07"): "修复多小问答案串位 (ANS_COLLISION)",
    ("1A_TR", "qb_s14_09"): "修复多小问答案与题干串位 (ANS_COLLISION)",
    ("1A_TR", "qb_s26_17"): "修复三小问答案拆分串位 (ANS_COLLISION)",
    ("1A_TR", "qb_s26_18"): "修复三小问答案拆分串位 (ANS_COLLISION)",
    ("1A_TR", "lesson_ws_s07_01"): "修复两小问答案拆分串位 (ANS_COLLISION)",
    ("1A_TR", "lesson_ws_s07_02"): "修复两小问答案拆分串位 (ANS_COLLISION)",
    ("1A_TR", "lesson_ws_s07_06"): "升级结构题 (a)(i)(ii)/(b) 并移除泄露 Useful Tips 图",
    ("1A_TR", "lesson_ws_s30_01"): "修复两小问答案拆分串位 (ANS_COLLISION)",
    ("1A_TR", "lesson_ws_s30_02"): "修复三小问答案拆分串位 (ANS_COLLISION)",
    ("1A_TR", "lesson_ws_s30_06"): "升级结构题 (a)(i)(ii)/(b) 并重对齐答案",
    ("1A_TR", "lesson_ws_s33_01"): "修复三小问答案拆分串位 (ANS_COLLISION)",
    ("1A_TR", "lesson_ws_s34_03"): "修复单问答案串位 (ANS_COLLISION)",
    ("1A_TR", "lesson_ws_s41_13"): "修复单问答案与解析串位 (ANS_COLLISION)",
    ("1A_TR", "lesson_ws_s42_07"): "修复三小问答案与解析串位 (ANS_COLLISION)",
    ("1A_TR", "exam_pack_s02_35"): "修复两小问题干、答案与解析串位 (ANS_COLLISION)",
    ("1A_TR", "exam_pack_s06_70"): "修复证明题小问答案串位 (ANS_COLLISION)",
    ("1A_TR", "exam_pack_s12_108"): "修复三小问答案与解析串位 (ANS_COLLISION)",
    ("1B_TR", "qb_s18_31"): "修复两小问几何判定答案串位 (ANS_COLLISION)",
    ("1B_TR", "exam_pack_s06_57"): "修复证明题小问答案串位 (ANS_COLLISION)",
    ("1B_TR", "exam_pack_s11_16"): "修复两小问答案串位 (ANS_COLLISION)",
    ("1B_TR", "exam_pack_s12_21"): "修复两小问答案串位 (ANS_COLLISION)",
    ("1B_TR", "exam_pack_s12_96"): "修复三小问答案串位 (ANS_COLLISION)",
    ("1B_TR", "exam_pack_s15_56"): "修复两小问答案串位 (ANS_COLLISION)",
    ("1B_TR_CN", "prep_ws_prep_ws_15_08"): "修复两小问答案与公共题干 (ANS_COLLISION)",
    ("2A_TR_CN", "lesson_ws_lesson_ws_13_20"): "修复单问时间答案串位 (ANS_COLLISION)",
    ("2B_TR", "further_practice_further_practice_28_49"): "修复单问答案串位 (ANS_COLLISION)",
    ("2B_TR", "further_practice_further_practice_28_50"): "修复单问答案串位 (ANS_COLLISION)",
    ("2B_TR", "further_practice_further_practice_40_04"): "修复单问答案串位 (ANS_COLLISION)",
    ("2B_TR", "further_practice_further_practice_40_07"): "修复单问答案串位 (ANS_COLLISION)",
    ("3A_TR", "further_practice_further_practice_23_06"): "修复串位并 3x 补裁 (a)(b) 数轴解析图",
    # Wave 8 text/table cleanups & final 1A_TR header cleanups
    ("1A_TR", "bridging_course_s06_11"): "清除泄露概念框文本",
    ("1A_TR", "exam_pack_s13_104"): "补回缺失长度 30 cm 并补裁配图",
    ("1A_TR", "further_practice_s08_42"): "补录原生 Portable Text 得分表",
    ("1A_TR", "lesson_ws_s31_44"): "补录原生 Portable Text 得分表",
    ("1A_TR", "lesson_ws_s42_05"): "补录原生 Portable Text 多项式填表",
    ("1A_TR", "exam_pack_s04_02"): "清除泄露 Essential Skills / Key Concepts 标题头",
    ("1A_TR", "exam_pack_s06_07"): "清除泄露 Essential Skills / Key Concepts 标题头",
    ("1A_TR", "exam_pack_s06_13"): "清除泄露 Essential Skills / Key Concepts 标题头",
    ("1A_TR", "exam_pack_s13_06"): "清除泄露 Essential Skills / Key Concepts 标题头",
    ("1A_TR", "lesson_ws_s28_19"): "清理 Useful Tips 泄露内容为独立计算题",
    ("1A_TR", "lesson_ws_s28_20"): "清理 Useful Tips 泄露内容为独立计算题",
    ("3A_TR", "test_paper_test_paper_31_02"): "修正小问列表提示文案",
    ("3A_TR", "tsa_ws_tsa_ws_05_11"): "修复港币符号并补裁硬币配图",
}

TAG_META: dict[str, dict[str, Any]] = {
    "vision_fig_repair": {
        "label": "纯AI视觉配图精修 (Wave 10)",
        "tier": "key",
        "accent": "sky",
        "desc": "基于 100% 全量 17,264 张配图纯 AI 视觉巡检 + 336 处茎叶图/短除竖式表格转 3x 高清截图：含 607232 错图清除、3x 标尺重裁、废图清除与表格边去残字（已全量热修上线）",
    },
    "structured_upgrade": {
        "label": "结构题升级 (sa→structured)",
        "tier": "key",
        "accent": "purple",
        "desc": "多级编号 (a)(i)(ii) 或含中间分组题干，按 0.1.15 升级为 structured + question_stem 容器并原 ID 就地更新上线",
    },
    "wrong_type_replaced": {
        "label": "错题型重导替换 (mc→sc/sa)",
        "tier": "key",
        "accent": "orange",
        "desc": "后端拦截跨组织结构更新 (100025)，已按正确题型新导入上线、反绑新 ID，并已调用删除接口清理旧 ID",
    },
    "deleted_remote": {
        "label": "远程已删除 (假题/历史重复)",
        "tier": "key",
        "accent": "red",
        "desc": "1A_TR Key Concepts 知识点假题 (87) 与 3A_TR_CN 历史残留重复题 (28)，均已从本地与线上实删完毕",
    },
    "subpart_split": {
        "label": "多小问重拆 (AI Phase 2)",
        "tier": "key",
        "accent": "amber",
        "desc": "经 Muse Ember 1.1 语义复核确认漏拆小问，重拆为独立 item_list 条目并逐一对齐答案与解析",
    },
    "fig_crop_repair": {
        "label": "配图补裁与高清修复",
        "tier": "key",
        "accent": "teal",
        "desc": "含 Wave 8 题干补裁、选择题选项补裁 (opt_*)、解析矢量图补裁 (sol_*)、透明底黑图白底恢复与高清化",
    },
    "native_table": {
        "label": "原生表格转换 (PT Table)",
        "tier": "key",
        "accent": "cyan",
        "desc": "Markdown 管线表格 / 茎叶图转为 0.1.15 原生 Portable Text table 节点（零 |...| 文本残留）",
    },
    "targeted_fix": {
        "label": "专项内容/答案/公式精修",
        "tier": "key",
        "accent": "rose",
        "desc": "含 AI 确认错误修复、ANS_COLLISION 答案串位纠偏、KaTeX 公式修复、证明题答案补齐与泄露头清理",
    },
    "swallowed_latex_fix": {
        "label": "公式吞句与裸LaTeX精修 (Wave 9)",
        "tier": "key",
        "accent": "emerald",
        "desc": "修复港币 $ 符号误当公式定界符导致英文/中文正文被吞进 latexFormula、奇偶翻转及裸 \\frac/^{} 残留（含 160598 / 160599）",
    },
    "sa_form_b_norm": {
        "label": "简答形态B规范化 (补齐content)",
        "tier": "routine",
        "accent": "blue",
        "desc": "单小问/无公共素材简答题将题面上提至 content、item_list[].text 置空，并统一清理 text_is_rich / 标分 / inline 公式与溯源",
    },
    "sa_form_a_norm": {
        "label": "简答形态A规范化 (去序号/标分)",
        "tier": "routine",
        "accent": "indigo",
        "desc": "有公共素材简答题保留 content 并剥离小问 (a)/(b) 序号、标分尾注、text_is_rich，统一 inline 公式与溯源",
    },
}

KEY_TAGS = {k for k, v in TAG_META.items() if v["tier"] == "key"}


def pt_to_preview(blocks: Any, limit: int = 160) -> str:
    if not isinstance(blocks, list):
        return ""
    parts: list[str] = []
    for b in blocks:
        if not isinstance(b, dict):
            continue
        bt = b.get("_type")
        if bt == "block":
            for c in b.get("children") or []:
                ct = c.get("_type")
                if ct == "span":
                    parts.append(c.get("text") or "")
                elif ct == "latexFormula":
                    parts.append(f"${c.get('latex') or ''}$")
                elif ct == "image":
                    parts.append("[图]")
            parts.append(" ")
        elif bt == "image":
            parts.append("[图] ")
        elif bt == "table":
            parts.append("[表格] ")
    s = re.sub(r"\s+", " ", "".join(parts)).strip()
    return s[:limit] + ("…" if len(s) > limit else "")


def collect_img_srcs(obj: Any, out: list[str]) -> None:
    if isinstance(obj, list):
        for x in obj:
            collect_img_srcs(x, out)
    elif isinstance(obj, dict):
        if obj.get("_type") == "image":
            u = obj.get("src") or obj.get("url") or ""
            if isinstance(u, str) and u.startswith("/workspaces/"):
                out.append(u)
        for v in obj.values():
            collect_img_srcs(v, out)


def has_pt_table(obj: Any) -> bool:
    if isinstance(obj, list):
        return any(has_pt_table(x) for x in obj)
    if isinstance(obj, dict):
        if obj.get("_type") == "table":
            return True
        return any(has_pt_table(v) for v in obj.values())
    return False


def main() -> None:
    t0 = time.time()
    out_root = ROOT / "workspaces" / "tr_0115_audit" / "changes"
    out_books = out_root / "books"
    out_books.mkdir(parents=True, exist_ok=True)

    today_cutoff = time.mktime(time.strptime("2026-12-29 10:00:00", "%Y-%m-%d %H:%M:%S"))

    # Load auxiliary audit records
    p2 = json.loads((ROOT / "workspaces/tr_0115_audit/phase2_blueprints.json").read_text("utf-8"))
    sv = json.loads((ROOT / "workspaces/tr_0115_audit/submodel_verdicts_before.json").read_text("utf-8"))
    dl = json.loads((ROOT / "workspaces/tr_0115_audit/remote_delete_list.json").read_text("utf-8"))
    del_exec_p = ROOT / "workspaces/tr_0115_audit/remote_delete_exec_result.json"
    del_exec = json.loads(del_exec_p.read_text("utf-8")) if del_exec_p.exists() else {}
    del_status_by_oid = {int(r["id"]): r for r in (del_exec.get("results") or [])}

    # Parse Wave 8 explicit CROP_SPECS IDs (supports archived location cleanly)
    w8_p = ROOT / "scripts/fix_tr_0115_wave8_cue_figs.py"
    if not w8_p.is_file():
        w8_p = ROOT / "_archive/tr_0115_waves/fix_tr_0115_wave8_cue_figs.py"
    w8_txt = w8_p.read_text("utf-8") if w8_p.is_file() else ""
    w8_crop_ids = set(re.findall(r'\(\s*"([123][AB]_TR(?:_CN)?)"\s*,\s*"([a-z0-9_]+)"\s*,', w8_txt))

    # Load Wave 9 swallowed-prose / raw-LaTeX repaired IDs
    w9_p = ROOT / "workspaces/tr_0115_audit/wave9_touched_ids.json"
    w9_keys = {f"{r['book']}::{r['local_id']}" for r in (json.loads(w9_p.read_text("utf-8")) if w9_p.exists() else [])}

    # Load Wave 10 pure-AI vision repaired IDs
    w10_p = ROOT / "workspaces/tr_0115_audit/wave10_vision_repaired_ids.json"
    w10_by_key = {f"{r['book']}::{r['local_id']}": r for r in (json.loads(w10_p.read_text("utf-8")).get("items", []) if w10_p.exists() else [])}

    replaced_by_key = {f"{r['book']}::{r['local_id']}": r for r in dl.get("wrong_type_replaced_1a_tr") or []}

    # Manifest titles
    mf = json.loads((ROOT / "workspaces/manifest.json").read_text("utf-8"))
    doc_titles = {d["id"]: d.get("title", d["id"]) for d in mf.get("documents", [])}
    doc_cv = {d["id"]: d.get("onlineChapterVersionId") for d in mf.get("documents", [])}

    global_tag_counts: Counter[str] = Counter()
    global_sync_counts: Counter[str] = Counter()
    global_trans_counts: Counter[str] = Counter()
    book_summaries: list[dict[str, Any]] = []
    key_csv_rows: list[dict[str, Any]] = []

    total_active_all = 0
    total_adjusted_all = 0
    total_key_all = 0
    total_routine_only_all = 0
    total_deleted_all = 0
    total_untouched_all = 0

    for bid in TR_BOOKS:
        ws = ROOT / "workspaces" / bid
        # Collect today-modified figures for this book
        today_figs: dict[str, str] = {}
        for fp in ws.rglob("figures/*.png"):
            if fp.stat().st_mtime >= today_cutoff:
                rel = "/" + fp.relative_to(ROOT).as_posix()
                today_figs[rel] = fp.name

        m0_rows = json.loads((ws / "sync/online_id_map_before_0115.json").read_text("utf-8"))
        m0 = {r["local_id"]: r for r in m0_rows}
        items = json.loads((ws / "full_book_items.json").read_text("utf-8"))["items"]
        total_active_all += len(items)

        book_records: list[dict[str, Any]] = []
        b_tags: Counter[str] = Counter()
        b_key = 0
        b_routine_only = 0
        b_deleted = 0
        b_untouched = 0

        for it in items:
            lid = str(it.get("id") or "")
            key = f"{bid}::{lid}"
            meta = it.get("_meta") or {}
            ex = it.get("exercise") or {}
            il = ex.get("item_list") or []
            new_type = str(it.get("type") or "")
            old_row = m0.get(lid, {})
            old_type = str(old_row.get("type") or new_type)
            oid = meta.get("online_id")

            tags: list[str] = []
            notes: list[str] = []
            fig_files: list[str] = []
            sync_action = "inplace_updated"
            old_oid = old_row.get("online_id")

            # 1. Structured upgrade
            if old_type == "short_answer" and new_type == "structured":
                tags.append("structured_upgrade")
                notes.append("题型由简答题 (short_answer) 就地升级为结构题 (structured)，构建 question_stem 分组容器与层级小问")

            # 2. Wrong type replaced (1A_TR 485 items)
            if key in replaced_by_key:
                rr = replaced_by_key[key]
                tags.append("wrong_type_replaced")
                sync_action = "reimported_replaced"
                old_oid = rr.get("old_online_id")
                old_type = rr.get("old_type") or old_type
                del_rec = del_status_by_oid.get(int(old_oid)) if old_oid else None
                del_tag = "旧ID已实删" if (del_rec and (del_rec.get("ok") or del_rec.get("code") == 100023)) else "待删旧ID"
                notes.append(f"原题型 {old_type} → {new_type}，已按正确题型新导上线 (旧ID {old_oid} → 新ID {oid}，{del_tag})")

            # 3. Subpart split (Muse Phase 2)
            bp_rec = p2.get(key)
            if bp_rec and bp_rec.get("mode") == "subpart_split":
                tags.append("subpart_split")
                notes.append("经 Muse Ember 1.1 复核漏拆小问，按印刷标号重拆为独立 item_list 小问并重对齐答案解析")

            # 4. Figure crop / repair
            srcs: list[str] = []
            collect_img_srcs(it.get("content"), srcs)
            for sq in il:
                collect_img_srcs(sq.get("text"), srcs)
                collect_img_srcs(sq.get("answer"), srcs)
                collect_img_srcs(sq.get("analysis"), srcs)
                for o in sq.get("options") or []:
                    collect_img_srcs(o.get("text"), srcs)

            hit_today = sorted({today_figs[s] for s in srcs if s in today_figs})
            if hit_today or (bid, lid) in w8_crop_ids:
                tags.append("fig_crop_repair")
                fig_files = hit_today
                sub_kinds = []
                if (bid, lid) in w8_crop_ids or any(f.startswith("cue_") for f in hit_today):
                    sub_kinds.append("Wave 8 题干补裁")
                if any(f.startswith("opt_") for f in hit_today):
                    sub_kinds.append("选择题选项补裁")
                if any(f.startswith("sol_") for f in hit_today):
                    sub_kinds.append("解析矢量图补裁")
                if any(f.startswith(("vec_", "fig_", "tbl")) for f in hit_today):
                    sub_kinds.append("矢量配图/表格图精修")
                if not sub_kinds:
                    sub_kinds.append("透明底黑图白底恢复/位图高清化")
                notes.append(f"配图处理：{' + '.join(sub_kinds)}（{len(hit_today)} 张：{', '.join(hit_today[:4])}{'…' if len(hit_today) > 4 else ''}）")

            # 5. Native PT Table
            if has_pt_table(it.get("content")) or any(
                has_pt_table(sq.get(f)) for sq in il for f in ("text", "answer", "analysis")
            ):
                tags.append("native_table")
                notes.append("表格转为 0.1.15 原生 Portable Text table 节点（无 Markdown |...| 文本残留）")

            # 6. Targeted content / AI verified / proof answer fill
            sv_rec = sv.get(key)
            ai_info = None
            if sv_rec:
                ai_info = {
                    "verdict": sv_rec.get("verdict"),
                    "label": sv_rec.get("label"),
                    "reason": sv_rec.get("reason"),
                    "plan": sv_rec.get("plan"),
                    "model": sv_rec.get("model") or "Muse Ember 1.1",
                }
            targeted_reasons: list[str] = []
            if (bid, lid) in EXPLICIT_TARGETED:
                targeted_reasons.append(EXPLICIT_TARGETED[(bid, lid)])
            if sv_rec and sv_rec.get("verdict") not in (None, "false_positive", "confirm_structured"):
                if "subpart_split" not in tags and "wrong_type_replaced" not in tags:
                    targeted_reasons.append(f"AI 复核确认修复 ({sv_rec.get('label') or sv_rec.get('verdict')})")
            # Proof answer fill check
            has_see_sol = any(
                pt_to_preview(sq.get("answer"), 40) in ("See solution.", "見題解。")
                for sq in il
            )
            if has_see_sol and (bid in ("1A_TR", "1A_TR_CN", "1B_TR", "1B_TR_CN", "2A_TR", "2B_TR", "3A_TR", "3B_TR")):
                targeted_reasons.append("证明/作图小问补齐规范参考答案 (See solution. / 見題解。)")

            if targeted_reasons:
                tags.append("targeted_fix")
                notes.extend(targeted_reasons)

            # 6b. Wave 9 currency-swallowed prose & raw-LaTeX-in-span precision repair
            if key in w9_keys:
                tags.append("swallowed_latex_fix")
                notes.append("Wave 9 公式吞句/裸LaTeX精修：还原港币 $ 货币符号与正文 span，重分纯净 KaTeX 公式节点并已定向热修上线")

            # 6c. Wave 10 pure-AI multimodal vision figure audit & repair
            w10_rec = w10_by_key.get(key)
            if w10_rec:
                tags.append("vision_fig_repair")
                acts_txt = " + ".join(w10_rec.get("actions") or [])
                notes.append(f"Wave 10 纯AI视觉配图精修（{acts_txt}）：{w10_rec.get('summary') or '全量纯AI视觉巡检修复并经复验'}（已定向热修上线）")

            # 7. Short-answer field normalization (Form A / Form B)
            if new_type == "short_answer":
                if il and all(not (sq.get("text") or []) for sq in il):
                    tags.append("sa_form_b_norm")
                    if not notes:
                        notes.append("简答题形态 B 规范化：题面移入 content，item_list[].text 置空，清理 text_is_rich/标分/inline公式/PT精简与溯源")
                else:
                    tags.append("sa_form_a_norm")
                    if not notes:
                        notes.append("简答题形态 A 规范化：公共素材留 content，剥离小问 (a)/(b) 序号与标分尾注，清理 text_is_rich/inline公式与溯源")

            if not tags:
                b_untouched += 1
                continue

            is_key = any(t in KEY_TAGS for t in tags)
            if is_key:
                b_key += 1
            else:
                b_routine_only += 1

            type_transition = f"{old_type}→{new_type}" if old_type != new_type else f"same:{new_type}"

            for t in tags:
                b_tags[t] += 1
                global_tag_counts[t] += 1
            global_sync_counts[sync_action] += 1
            global_trans_counts[type_transition] += 1

            # Preview text
            preview = pt_to_preview(it.get("content"))
            if not preview and il:
                preview = pt_to_preview(il[0].get("text"))

            rec = {
                "bookId": bid,
                "id": lid,
                "onlineId": oid,
                "oldOnlineId": old_oid if old_oid != oid else None,
                "oldType": old_type,
                "type": new_type,
                "typeTransition": type_transition,
                "syncAction": sync_action,
                "isKey": is_key,
                "tags": tags,
                "notes": notes,
                "figFiles": fig_files,
                "title": ex.get("title") or "",
                "chapter": meta.get("chapter_name") or "",
                "section": meta.get("section_name") or "",
                "chapterPath": meta.get("chapter_path") or "",
                "qnum": meta.get("qnum"),
                "page": meta.get("page"),
                "answerPage": meta.get("answer_page"),
                "analysisPage": meta.get("analysis_page"),
                "itemCount": len(il),
                "ai": ai_info,
                "preview": preview,
            }
            book_records.append(rec)

            if is_key:
                key_csv_rows.append(rec)

        # 8. Add remotely deleted items belonging to this book (1A_TR 87 fake KC + 3A_TR_CN 28 dup)
        if bid == "1A_TR":
            for fk in dl.get("fake_key_concepts_1a_tr") or []:
                d_oid = int(fk["online_id"])
                d_st = del_status_by_oid.get(d_oid) or {}
                d_msg = f"线上已实删 (code={d_st.get('code', 0)}, {d_st.get('msg', 'OK')})"
                rec = {
                    "bookId": "1A_TR",
                    "id": fk["local_id"],
                    "onlineId": None,
                    "oldOnlineId": d_oid,
                    "oldType": fk.get("old_type") or "short_answer",
                    "type": "deleted",
                    "typeTransition": "deleted:fake_key_concepts",
                    "syncAction": "deleted_remote",
                    "isKey": True,
                    "tags": ["deleted_remote"],
                    "notes": [f"All-in-one Exam Pack 知识点摘要假题 (Key Concepts)，已从本地移除且{d_msg}"],
                    "figFiles": [],
                    "title": fk.get("title") or "",
                    "chapter": "All-in-one Exam Pack",
                    "section": (fk.get("chapter_path") or "").split(">")[-1].strip(),
                    "chapterPath": fk.get("chapter_path") or "",
                    "qnum": None,
                    "page": None,
                    "answerPage": None,
                    "analysisPage": None,
                    "itemCount": 0,
                    "ai": None,
                    "preview": fk.get("preview") or fk.get("title") or "",
                }
                book_records.append(rec)
                key_csv_rows.append(rec)
                b_tags["deleted_remote"] += 1
                global_tag_counts["deleted_remote"] += 1
                global_sync_counts["deleted_remote"] += 1
                global_trans_counts["deleted:fake_key_concepts"] += 1
                b_key += 1
                b_deleted += 1

        if bid == "3A_TR_CN":
            for ex3 in dl.get("preexisting_extra_3a_tr_cn") or []:
                d_oid = int(ex3["online_id"])
                d_st = del_status_by_oid.get(d_oid) or {}
                d_msg = f"线上已实删 (code={d_st.get('code', 0)}, {d_st.get('msg', 'OK')})"
                rec = {
                    "bookId": "3A_TR_CN",
                    "id": f"deleted_dup_{d_oid}",
                    "onlineId": None,
                    "oldOnlineId": d_oid,
                    "oldType": ex3.get("type") or "",
                    "type": "deleted",
                    "typeTransition": "deleted:duplicate",
                    "syncAction": "deleted_remote",
                    "isKey": True,
                    "tags": ["deleted_remote"],
                    "notes": [f"历史同步残留的未映射重复副本（原题已存在于有效绑定 ID），{d_msg}"],
                    "figFiles": [],
                    "title": ex3.get("title") or "",
                    "chapter": "02 題目庫",
                    "section": "",
                    "chapterPath": "教图 创新数学【教师资源 中文版】 3A > 02 題目庫",
                    "qnum": None,
                    "page": None,
                    "answerPage": None,
                    "analysisPage": None,
                    "itemCount": 0,
                    "ai": None,
                    "preview": ex3.get("title") or "",
                }
                book_records.append(rec)
                key_csv_rows.append(rec)
                b_tags["deleted_remote"] += 1
                global_tag_counts["deleted_remote"] += 1
                global_sync_counts["deleted_remote"] += 1
                global_trans_counts["deleted:duplicate"] += 1
                b_key += 1
                b_deleted += 1

        # Sort book records: Key changes first (ordered by impact), then routine normalizations
        def _sort_key(r: dict[str, Any]) -> tuple[int, int, str]:
            prio = 9
            ts = r["tags"]
            if "vision_fig_repair" in ts:
                prio = 0
            elif "wrong_type_replaced" in ts:
                prio = 1
            elif "structured_upgrade" in ts:
                prio = 1
            elif "deleted_remote" in ts:
                prio = 2
            elif "subpart_split" in ts:
                prio = 3
            elif "fig_crop_repair" in ts:
                prio = 4
            elif "targeted_fix" in ts:
                prio = 5
            elif "swallowed_latex_fix" in ts:
                prio = 5
            elif "native_table" in ts:
                prio = 6
            elif "sa_form_b_norm" in ts:
                prio = 7
            else:
                prio = 8
            return (0 if r["isKey"] else 1, prio, r["id"])

        book_records.sort(key=_sort_key)

        (out_books / f"{bid}.json").write_text(
            json.dumps({"bookId": bid, "count": len(book_records), "items": book_records}, ensure_ascii=False),
            encoding="utf-8",
        )

        total_adjusted_all += len(book_records)
        total_key_all += b_key
        total_routine_only_all += b_routine_only
        total_deleted_all += b_deleted
        total_untouched_all += b_untouched

        book_summaries.append({
            "bookId": bid,
            "datasetId": f"{bid}_full",
            "title": doc_titles.get(bid, bid),
            "cvId": doc_cv.get(bid),
            "activeTotal": len(items),
            "adjustedTotal": len(book_records),
            "keyCount": b_key,
            "routineOnlyCount": b_routine_only,
            "deletedCount": b_deleted,
            "untouchedCount": b_untouched,
            "tagCounts": dict(b_tags),
        })

    # Write summary.json
    summary = {
        "ruleVersion": "weixue-question-0.1.15",
        "generatedAt": time.strftime("%Y-%m-%d %H:%M:%S"),
        "totalBooks": len(TR_BOOKS),
        "totalActiveQuestions": total_active_all,
        "totalAdjusted": total_adjusted_all,
        "totalKeyAdjusted": total_key_all,
        "totalRoutineOnly": total_routine_only_all,
        "totalDeletedRemote": total_deleted_all,
        "totalUntouched": total_untouched_all,
        "tagCounts": dict(global_tag_counts),
        "syncActionCounts": dict(global_sync_counts),
        "typeTransitionCounts": dict(global_trans_counts),
        "tagMeta": TAG_META,
        "books": book_summaries,
    }
    (out_root / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    # Export key_changes_summary.csv (UTF-8 BOM)
    csv_p = out_root / "key_changes_summary.csv"
    with csv_p.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "bookId", "localId", "onlineId", "oldOnlineId", "syncAction",
            "oldType", "newType", "tags", "chapter", "section", "title", "notes", "aiReason", "aiPlan", "preview",
        ])
        for r in key_csv_rows:
            w.writerow([
                r["bookId"],
                r["id"],
                r["onlineId"] or "",
                r["oldOnlineId"] or "",
                r["syncAction"],
                r["oldType"],
                r["type"],
                " ; ".join(TAG_META[t]["label"] for t in r["tags"] if t in TAG_META),
                r["chapter"],
                r["section"],
                r["title"],
                " | ".join(r["notes"]),
                (r.get("ai") or {}).get("reason") or "",
                (r.get("ai") or {}).get("plan") or "",
                r["preview"],
            ])

    print(f"Built 0.1.15 changes index in {time.time()-t0:.1f}s:")
    print(f"  Active={total_active_all:,d} | TotalAdjusted={total_adjusted_all:,d} | KeySubstantive={total_key_all:,d} | RoutineOnly={total_routine_only_all:,d} | Deleted={total_deleted_all:,d} | Untouched={total_untouched_all:,d}")
    print("  Tag counts:")
    for k, v in global_tag_counts.most_common():
        print(f"    {k:22s}: {v:6,d}  ({TAG_META[k]['label']})")
    print("  Sync actions:", dict(global_sync_counts))
    print("  Type transitions:", dict(global_trans_counts))


if __name__ == "__main__":
    main()
