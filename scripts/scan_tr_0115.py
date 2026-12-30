#!/usr/bin/env python3
"""
Full-corpus 0.1.15 compliance scanner for all local Teacher Resource (教师资源) datasets.

Read-only with respect to all book datasets. Outputs structured audit artifacts into
`workspaces/tr_0115_audit/` for interactive inspection and submodel semantic verification.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from audit_dataset import validate_structured_exercise  # noqa: E402
from weixue_0115_rules import (  # noqa: E402
    NON_ANSWERABLE_TYPES,
    CJK_RE,
    count_sub_parts,
    count_table_data_rows,
    duplicate_material_groups,
    find_bad_latex_display_modes,
    find_flattened_formula_blocks,
    find_flattened_stem_lists,
    find_language_mismatches,
    find_option_label_prefixes,
    find_question_no_in_stem,
    find_score_annotations,
    has_non_text_payload,
    has_source_question_range,
    pt_to_math_text,
    pt_to_plain,
    _find_content_sub_run,
)

OUT_DIR = ROOT / "workspaces" / "tr_0115_audit"

# Leading subpart label in short_answer Form A item_list[].text (forbidden by 0.1.15 short_answer.md)
SA_LEADING_LABEL_RE = re.compile(
    r"^\s*(?:[（(]\s*(?:[a-h]|[ivxlcdm]{1,5}|\d{1,2})\s*[）)]|[①②③④⑤⑥⑦⑧⑨⑩])\s*(?=\S)",
    re.I,
)

# Hierarchical / multi-level subpart patterns inside a single short_answer item or across stem+items
ROMAN_LABEL_RE = re.compile(r"(?:^|(?<=[\s\n（(]))[（(]\s*(i{1,3}|iv|v|vi{0,3})\s*[）)]", re.I)
LETTER_LABEL_RE = re.compile(r"(?:^|(?<=[\s\n]))[（(]\s*([a-h])\s*[）)]")
DIGIT_SUB_RE = re.compile(r"(?:^|(?<=[\s\n]))[（(]\s*(\d{1,2})\s*[）)]")

# Intermediate material cue inside a subpart (e.g. "For parts (b) and (c)...", "Now suppose...", etc.)
MID_MATERIAL_CUE_RE = re.compile(
    r"(?:for\s+parts?\s*\([a-h]\)\s*(?:and|to|&)\s*\([a-h]\)|"
    r"use\s+the\s+following\s+(?:table|diagram|figure|information)\s+to\s+answer|"
    r"根據以下資料回答|就\s*[（(][a-h][）)]\s*[及和至]\s*[（(][a-h][）)]\s*部)",
    re.I,
)

CUE_FIG_RE = re.compile(
    r"\b(in the figure|as shown|number line below|table below|following table|"
    r"shown on the right|diagram below|solids below|following figures?|"
    r"diagram shows|graph shows|chart shows|the figure shows|"
    r"the figure below|the histogram\b|which of the following figures)\b"
    r"|(?:如圖所示|見右圖|見下圖|圖中所示|附圖所示|參考下表|下列各圖)",
    re.I,
)

# Rule metadata dictionary (0.1.15 contract mapping)
RULE_META: dict[str, dict[str, str]] = {
    # Track 1: Short-answer field adjustments
    "SHORT_ANSWER_EMPTY_CONTENT": {
        "level": "hard",
        "category": "short_answer_field",
        "title": "简答题 content 为空",
        "spec": "short_answer.md: content 必填，任何形态（含单小问无公共素材）均不许传空数组 []",
        "fix": "无公共素材走形态 B（题面移入 content，item_list[].text 传 []）；有公共素材抽入 content 走形态 A",
    },
    "SA_SUBPART_LABEL_IN_TEXT": {
        "level": "warn",
        "category": "short_answer_field",
        "title": "简答题形态 A 小问残留 (a)/(b) 序号",
        "spec": "short_answer.md: 形态 A（有公共素材）时须剥离 item_list[].text 行首 (a)/(b)/(1)/①，后台按题序生成",
        "fix": "剥离各小问 text 首行开头的 (a)/(b) 等顺序标号，保留正文内引用性编号",
    },
    "SA_CONTENT_NOT_LIFTED": {
        "level": "warn",
        "category": "short_answer_field",
        "title": "简答题有公共素材却误用形态 B（小问未上提）",
        "spec": "short_answer.md / short-answer-split.js: 有公共素材时小问正文须拆入 item_list[].text，不许留在 content",
        "fix": "运行 liftShortAnswerContentSubQuestions 将各小问正文挪入 item_list[].text 并剥离标号",
    },
    "SA_SINGLE_TEXT_IN_ITEM": {
        "level": "warn",
        "category": "short_answer_field",
        "title": "单小问简答题公共题干与小问题干切分异常",
        "spec": "short_answer.md: 无公共素材单小问走形态 B（题面在 content、text 为 []）",
        "fix": "将单小问完整题面放入 content，item_list[0].text 置为 []",
    },
    "SA_HAS_OPTIONS": {
        "level": "hard",
        "category": "short_answer_field",
        "title": "简答题携带 options 字段",
        "spec": "structure.js: short_answer 不应带 options 选项",
        "fix": "移除 options 或改判为 single_choice / multiple_choice / structured",
    },
    "SA_HAS_TEXT_IS_RICH": {
        "level": "info",
        "category": "short_answer_field",
        "title": "简答题小问携带多余 text_is_rich",
        "spec": "short_answer.md: 简答题小问不传 text_is_rich 标记",
        "fix": "移除简答题小问上的 text_is_rich 字段",
    },
    "SA_TITLE_NON_EMPTY": {
        "level": "info",
        "category": "short_answer_field",
        "title": "简答题 exercise.title 非空",
        "spec": "short_answer.md: 简答题 exercise.title 规范要求传空字符串（后台按公共题干前 50 字生成）",
        "fix": "交付入库前按需清空 exercise.title（本地核对台业务标题保留在 _meta）",
    },
    # Track 2: Structured retype & grouping
    "RETYPE_TO_STRUCTURED": {
        "level": "warn",
        "category": "structured_group",
        "title": "多级编号/分组层简答题应改判结构题（structured）",
        "spec": "structured.md §3 & short_answer.md: 存在 (a)/(b) 下挂 (i)(ii) 分组层或中途共用素材时须走 structured + question_stem/material",
        "fix": "核实中间字母层是否为共用设定，若是则改判 type=structured，建 question_stem 容器并展开全部叶节点小问",
    },
    "STRUCTURED_CONTRACT_ERR": {
        "level": "hard",
        "category": "structured_group",
        "title": "结构题契约/专属字段违规",
        "spec": "structure.js: 仅 1 层 question_stem，禁带字段不可出现，非 structured 禁止泄露专属字段",
        "fix": "按 structured.md 修复容器层级、item_key/parent_key/material_keys 与禁带字段",
    },
    # Track 3: Subpart splitting & table mismatch
    "SUBPART_UNDER_SPLIT": {
        "level": "warn",
        "category": "subpart_split",
        "title": "小问标记数大于 item_list 条数（疑似漏拆小问）",
        "spec": "short_answer.md 多小问切分 / reconcile.js SUBPART_MISMATCH: 每个叶节点小问须独立成条",
        "fix": "按印刷小问标记拆成独立 item_list 条目并逐一对应答案与解析",
    },
    "TABLE_ITEM_MISMATCH": {
        "level": "warn",
        "category": "subpart_split",
        "title": "简答题表格数据行数与小问数不一致",
        "spec": "structure.js TABLE_ITEM_MISMATCH: 打勾矩阵表须每数据行一个小问（不含表头）",
        "fix": "核对表格是否打勾矩阵表，若是则按数据行补齐/合并 item_list",
    },
    "UNSPLIT_2COL": {
        "level": "hard",
        "category": "subpart_split",
        "title": "双栏排版题目未拆开",
        "spec": "AGENTS.md 铁律 2: 双栏并列题号须拆分为独立题目",
        "fix": "拆分双栏文本为独立题目并重对齐答案",
    },
    "ANS_COLLISION": {
        "level": "hard",
        "category": "subpart_split",
        "title": "单问答案含 (a) 标记疑似跨题/跨问串位",
        "spec": "audit_dataset.py ANS_COLLISION: 题干无 (a) 但答案含 (a)",
        "fix": "回查原卷答案页重新对齐本题答案",
    },
    # Track 4: Formula & Portable Text contract
    "LATEX_DISPLAY_MODE": {
        "level": "hard",
        "category": "formula_pt",
        "title": "latexFormula.displayMode 非 inline",
        "spec": "structure.js LATEX_DISPLAY_MODE: 全部 latexFormula 必须使用 displayMode='inline'（含独立行公式）",
        "fix": "统一将所有 latexFormula.displayMode 改为 'inline'",
    },
    "FORMULA_BLOCK_FLATTENED": {
        "level": "hard",
        "category": "formula_pt",
        "title": "多行公式推导被压扁成连续行内公式",
        "spec": "reconcile.js FORMULA_BLOCK_FLATTENED: 逐行推导须合并为唯一 aligned 块公式",
        "fix": "合并连续等式推导为单一 \\begin{aligned}...\\end{aligned} 节点",
    },
    "KATEX_COMPILE_ERROR": {
        "level": "hard",
        "category": "formula_pt",
        "title": "KaTeX 引擎编译报错",
        "spec": "AGENTS.md 铁律 4: 全部 latexFormula 须通过真实 KaTeX 编译",
        "fix": "修复报错的 LaTeX 语法后重跑 check_katex.js",
    },
    "BROKEN_DOLLAR_MATH": {
        "level": "hard",
        "category": "formula_pt",
        "title": "span 残留未转换的 $ 公式定界符或源码",
        "spec": "portable-text.md: span 中严禁残留 $ / $$ / \\( \\) / \\[ \\]",
        "fix": "转成 latexFormula 节点或正确转义货币符号 $",
    },
    "EM_DOLLAR": {
        "level": "hard",
        "category": "formula_pt",
        "title": "斜体 em 标记吞并 $ 公式",
        "spec": "audit_dataset.py EM_DOLLAR: *...* 与 $...$ 边界冲突",
        "fix": "拆分斜体文本与 latexFormula 节点",
    },
    "BARE_PCT_LATEX": {
        "level": "hard",
        "category": "formula_pt",
        "title": "LaTeX 内含未转义裸百分号 %",
        "spec": "audit_dataset.py BARE_PCT_LATEX: 公式内 % 会注释后续内容",
        "fix": "将公式内裸 % 替换为 \\%",
    },
    "PIPE_IN_LATEX": {
        "level": "hard",
        "category": "formula_pt",
        "title": "LaTeX 内含未转义裸竖线 |",
        "spec": "audit_dataset.py PIPE_IN_LATEX: 裸 | 易破坏表格或绝对值渲染",
        "fix": "改用 \\mid / \\lvert / \\rvert / \\left|",
    },
    "PUA_CHAR": {
        "level": "hard",
        "category": "formula_pt",
        "title": "残留 PUA 私用区乱码字符（U+F000–U+F8FF）",
        "spec": "audit_dataset.py PUA_CHARS: Symbol/Wingdings 未映射字符",
        "fix": "映射为标准 Unicode 或 LaTeX 符号",
    },
    "PT_COMPACT_NEEDED": {
        "level": "info",
        "category": "formula_pt",
        "title": "Portable Text 含空 marks/markDefs 或缺 source='ocr'",
        "spec": "portable-text.js compactPortableText: 去除空 marks=[]/markDefs=[]，latexFormula 补 source='ocr'",
        "fix": "运行 weixue_0115_rules.compact_portable_text() 确定性规范化",
    },
    # Track 5: Choice & Options
    "CHOICE_RIGHT_COUNT": {
        "level": "hard",
        "category": "choice_opt",
        "title": "选择题正确答案数量不合法",
        "spec": "reconcile.js CHOICE_RIGHT_COUNT: 单选须恰好 1 个 is_right，多选须 >=1 个",
        "fix": "核对原卷答案修正选项 is_right 标记",
    },
    "CHOICE_OPTIONS_MISSING": {
        "level": "hard",
        "category": "choice_opt",
        "title": "选择题选项数不足 2 项",
        "spec": "reconcile.js CHOICE_OPTIONS_MISSING: 选择题至少 2 个选项",
        "fix": "补齐缺失选项或修正题型",
    },
    "OPT_PLACEHOLDER": {
        "level": "hard",
        "category": "choice_opt",
        "title": "选项仍为 Option A/B/C/D 占位符",
        "spec": "AGENTS.md 铁律 3: 矢量选项图须 3x 精裁替换占位符",
        "fix": "从原卷 3x 精裁选项图写入 opt.text 与 opt.text_json",
    },
    "OPT_EMPTY_NO_IMG": {
        "level": "hard",
        "category": "choice_opt",
        "title": "选择题存在空白选项（无字无图）",
        "spec": "reconcile.js CHOICE_OPTION_EMPTY: 每个选项须有文字或图片",
        "fix": "回查原页补齐选项内容或裁图",
    },
    "OPT_SAME_TEXT": {
        "level": "warn",
        "category": "choice_opt",
        "title": "选择题存在重复选项文本",
        "spec": "audit_dataset.py OPT_SAME_TEXT: 选项内容完全相同疑似解析错位",
        "fix": "对照原卷确认各选项差异（如纯图片选项差异）",
    },
    "OPTION_LABEL_PREFIX": {
        "level": "warn",
        "category": "choice_opt",
        "title": "选项文本残留 A./(B)/C) 印刷字母前缀",
        "spec": "structure.js OPTION_LABEL_PREFIX: 选项内容不带 ABCD 序号，数组顺序即顺序",
        "fix": "运行 normalize_option_labels() 剥离印刷选项前缀",
    },
    "SUSPECT_MULTI_CHOICE": {
        "level": "warn",
        "category": "choice_opt",
        "title": "疑似误判为多选题（仅 1 个正确项或高多选占比异常）",
        "spec": "audit_dataset.py / multiple_choice.md: 仅 1 个正确选项且非多选题干应为 single_choice",
        "fix": "核对原卷题干与答案，确认是否为单选误标 multiple_choice",
    },
    # Track 6: Stem / Score / Language / Content leaks
    "QUESTION_NO_IN_STEM": {
        "level": "hard",
        "category": "content_lang",
        "title": "题干开头重复印刷大题号",
        "spec": "reconcile.js QUESTION_NO_IN_STEM: 题干首行须去掉与本题一致的印刷大题号",
        "fix": "删除题干首行重复大题号（保留 (a)(b) 及 I./II./III. 陈述编号）",
    },
    "STEM_LIST_FLATTENED": {
        "level": "warn",
        "category": "content_lang",
        "title": "题面编号列表被压进同一 span（丢分行）",
        "spec": "reconcile.js STEM_LIST_FLATTENED: (1)(2)(3) / I. II. III. 须逐行独立 block",
        "fix": "将列表项拆分为各自独立的 Portable Text block",
    },
    "SCORE_ANNOTATION_LEAK": {
        "level": "warn",
        "category": "content_lang",
        "title": "残留标分尾注 (N marks) / (N 分)",
        "spec": "contract/question/types/*.md: 非 structured 须丢弃标分尾注，structured 转存 full_score",
        "fix": "剥离标分尾注，若属 structured 计题小问则转存 full_score",
    },
    "LANGUAGE_MISMATCH": {
        "level": "hard",
        "category": "content_lang",
        "title": "英文原题答案/解析混入中文",
        "spec": "reconcile.js LANGUAGE_MISMATCH: 英文卷 answer/analysis 严禁中文解析或中文译注",
        "fix": "清除中文译注或按原英文资料重写答案/解析",
    },
    "PIPE_TABLE_TEXT": {
        "level": "hard",
        "category": "content_lang",
        "title": "残留 Markdown | ... | 管线表格文本",
        "spec": "AGENTS.md 铁律 3: 任意字段严禁保留 Markdown 管线表格文本",
        "fix": "转为 Portable Text 原生 table 或高清裁图",
    },
    "FLATTENED_STEM_LEAF": {
        "level": "hard",
        "category": "content_lang",
        "title": "茎叶图被拍扁为单行纯文本",
        "spec": "audit_dataset.py FLATTENED_STEM_LEAF: 茎叶图须用高清裁图或规范表格",
        "fix": "3x 精裁茎叶图替换拍扁文本",
    },
    "WAF_LEAK": {
        "level": "hard",
        "category": "content_lang",
        "title": "解析混入 Wrong Answer Feedback 教师备忘",
        "spec": "AGENTS.md 铁律 2: 严禁泄露 Wrong Answer Feedback",
        "fix": "剔除 Wrong Answer Feedback 段落",
    },
    "LEAKED_HEADER": {
        "level": "hard",
        "category": "content_lang",
        "title": "混入 Refer to HKDSE/HKCEE 等页眉横幅",
        "spec": "AGENTS.md 铁律 2: 剔除页眉参照横幅",
        "fix": "调用 strip_leaked_exam_headers() 清除页眉行",
    },
    "BAD_MARKER": {
        "level": "hard",
        "category": "content_lang",
        "title": "残留 [[FIG:]]/[[IMG:]]/[[DRAWING]]/TODO 占位符",
        "spec": "audit_dataset.py BAD_MARKER: 禁止残留未解析内部标记",
        "fix": "补图或清除内部占位符标记",
    },
    "EMPTY_SUBQUESTION": {
        "level": "hard",
        "category": "content_lang",
        "title": "空小问列表或简答题小问缺答案",
        "spec": "audit_dataset.py EMPTY_SUBQUESTION: item_list 不可空，非豁免简答小问须有答案",
        "fix": "回查原卷答案补齐，确无原卷答案须按规范登记",
    },
    "SKIP_NO_SOL": {
        "level": "hard",
        "category": "content_lang",
        "title": "答案为 skipped 且缺少解析图/解析",
        "spec": "AGENTS.md 铁律 3: 作图/统计题须从 _Sol 3x 补裁解析图",
        "fix": "从 _Sol 标尺网格 3x 补裁解析图注入 analysis",
    },
    "SOL_SKIPPED": {
        "level": "hard",
        "category": "content_lang",
        "title": "解析残留 Solution is skipped 占位文本",
        "spec": "audit_dataset.py SOL_SKIPPED: 不可保留跳过占位文本",
        "fix": "补齐解析或清空无效占位文本",
    },
    # Track 7: Figures
    "MISSING_FIGURE_FILE": {
        "level": "hard",
        "category": "figure_asset",
        "title": "引用的本地配图文件不存在",
        "spec": "audit_dataset.py MISSING_FIGURE_FILE: 配图路径须真实存在",
        "fix": "补齐/重裁缺失配图文件",
    },
    "DARK_FIGURE_ALPHA_LOSS": {
        "level": "hard",
        "category": "figure_asset",
        "title": "配图过暗疑似透明底 Alpha 丢失变黑",
        "spec": "AGENTS.md 铁律 3: RGBA PNG 须白底 alpha_composite",
        "fix": "使用白底合成重新导出 PNG",
    },
    "CUE_NO_FIG": {
        "level": "hard",
        "category": "figure_asset",
        "title": "题干含配图提示词但未挂图",
        "spec": "audit_dataset.py CUE_NO_FIG: 如题干提及 'in the figure / 如圖所示' 须配图",
        "fix": "回查原页补裁配图或登记 figure_not_required 视觉证据",
    },
    "IMAGE_NO_SRC": {
        "level": "hard",
        "category": "figure_asset",
        "title": "image 节点缺少 src/url",
        "spec": "reconcile.js IMAGE_NO_SRC: image 节点必须有非空 src",
        "fix": "补齐 image 节点 src 或删除无效空图节点",
    },
    "MARKDOWN_IMAGE_IN_TEXT": {
        "level": "hard",
        "category": "figure_asset",
        "title": "文本残留 Markdown ![...] 图片语法",
        "spec": "reconcile.js MARKDOWN_IMAGE_IN_TEXT: 须转为 Portable Text image 节点",
        "fix": "将 Markdown 图片语法转为标准 image 节点",
    },
    # Track 8: Provenance
    "PROVENANCE_GAP": {
        "level": "info",
        "category": "provenance",
        "title": "缺少 0.1.15 source.path / loc / answerLoc 溯源对象",
        "spec": "weixue-0.1.15-rules.md §2: 交付题目应回填 source.path / source.loc / source.answerLoc",
        "fix": "运行 build_source_provenance() 由 _meta 自动回填 source 溯源对象",
    },
}


def collect_images_full(obj: Any, out: list[dict[str, Any]]) -> None:
    if isinstance(obj, list):
        for v in obj:
            collect_images_full(v, out)
    elif isinstance(obj, dict):
        if obj.get("_type") == "image":
            out.append(obj)
        for v in obj.values():
            if isinstance(v, (dict, list)):
                collect_images_full(v, out)


def collect_latex_nodes(obj: Any, out: list[dict[str, Any]]) -> None:
    if isinstance(obj, list):
        for v in obj:
            collect_latex_nodes(v, out)
    elif isinstance(obj, dict):
        if obj.get("_type") == "latexFormula":
            out.append(obj)
        for v in obj.values():
            if isinstance(v, (dict, list)):
                collect_latex_nodes(v, out)


def has_pt_compact_issues(obj: Any) -> list[str]:
    reasons: set[str] = set()

    def _walk(v: Any) -> None:
        if isinstance(v, list):
            for x in v:
                _walk(x)
        elif isinstance(v, dict):
            nt = v.get("_type")
            if nt == "latexFormula" and isinstance(v.get("latex"), str):
                src = v.get("source")
                if not isinstance(src, str) or not src.strip() or src == "markdown":
                    reasons.add("latexFormula缺source=ocr")
                if "title" in v and (v["title"] is None or not str(v["title"]).strip()):
                    reasons.add("latexFormula空title")
                if isinstance(v.get("styles"), dict) and len(v["styles"]) == 0:
                    reasons.add("latexFormula空styles")
            if nt == "block":
                if not isinstance(v.get("style"), str) or not v["style"].strip():
                    reasons.add("block缺style=normal")
            if isinstance(v.get("marks"), list) and len(v["marks"]) == 0:
                reasons.add("span含空marks=[]")
            if isinstance(v.get("markDefs"), list) and len(v["markDefs"]) == 0:
                reasons.add("block含空markDefs=[]")
            for cv in v.values():
                if isinstance(cv, (dict, list)):
                    _walk(cv)

    _walk(obj)
    return sorted(reasons)


def scan_pt_blocks_item(blocks: Any, loc: str) -> dict[str, list[str]]:
    hits: dict[str, list[str]] = defaultdict(list)
    if not isinstance(blocks, list):
        return hits
    pipe_row_cnt = 0
    has_pipe_sep = False
    first_pipe_sample = ""
    for b in blocks:
        if not isinstance(b, dict):
            continue
        ch = b.get("children") or []
        span_texts = [c.get("text", "") for c in ch if isinstance(c, dict) and c.get("_type") == "span"]
        joined_spans = "".join(span_texts)
        if "![" in joined_spans:
            hits["MARKDOWN_IMAGE_IN_TEXT"].append(f"{loc}: {joined_spans[:80]}")
        if any("$" in t for t in span_texts):
            if any(k in joined_spans for k in ("\\", "^{", "_{")) or re.search(r"[A-Za-z0-9\})\]]\$", joined_spans):
                hits["BROKEN_DOLLAR_MATH"].append(f"{loc}: {joined_spans[:80]}")
        if re.search(r"\\\(|\\\)|\\\[|\\\]", joined_spans):
            hits["BROKEN_DOLLAR_MATH"].append(f"{loc} (\\(\\)定界符): {joined_spans[:80]}")

        bplain = joined_spans.strip()
        if re.match(r"^Refer to HK(?:DSE|CEE)\b", bplain, re.I):
            hits["LEAKED_HEADER"].append(f"{loc}: {bplain[:70]}")

        bfull = "".join(
            c.get("text", "") if c.get("_type") == "span" else (c.get("latex", "") if c.get("_type") == "latexFormula" else "")
            for c in ch
            if isinstance(c, dict)
        ).strip()
        if bfull.startswith("|") and bfull.endswith("|") and bfull.count("|") >= 2:
            pipe_row_cnt += 1
            if not first_pipe_sample:
                first_pipe_sample = bfull[:70]
            if re.search(r"\|\s*:?-{2,}:?\s*\|", bfull):
                has_pipe_sep = True

        for c in ch:
            if not isinstance(c, dict):
                continue
            ct = c.get("_type")
            if ct == "image":
                continue
            t = c.get("latex", "") if ct == "latexFormula" else c.get("text", "")
            if ct == "span" and "em" in (c.get("marks") or []) and "$" in t:
                hits["EM_DOLLAR"].append(f"{loc}: {t[:70]}")
            if ct == "latexFormula" and "|" in t and not re.search(
                r"\\left\||\\right\||\\begin\{array\}|\\begin\{tabular\}|\\lvert|\\rvert|\\mid", t
            ):
                hits["PIPE_IN_LATEX"].append(f"{loc}: {t[:70]}")
            for ch_c in t:
                if 0xF000 <= ord(ch_c) <= 0xF8FF:
                    hits["PUA_CHAR"].append(f"{loc} ({hex(ord(ch_c))}): {t[:50]}")
                    break
    if has_pipe_sep or pipe_row_cnt >= 2:
        hits["PIPE_TABLE_TEXT"].append(f"{loc}: {first_pipe_sample}")
    return hits


def has_rich_content(val: Any) -> bool:
    if not val:
        return False
    if isinstance(val, str):
        return bool(val.strip())
    if isinstance(val, list):
        if pt_to_plain(val).strip():
            return True
        imgs: list[dict[str, Any]] = []
        collect_images_full(val, imgs)
        if imgs:
            return True
        ltx: list[dict[str, Any]] = []
        collect_latex_nodes(val, ltx)
        return bool(ltx)
    return False


def check_sa_content_not_lifted(q: dict[str, Any]) -> str | None:
    """Detect short_answer with shared material in content followed by sub-part run while items have empty text."""
    content = q.get("content")
    ex = q.get("exercise") or {}
    items = ex.get("item_list") or []
    if not isinstance(content, list) or not content or not items:
        return None
    if not all(not pt_to_plain(it.get("text")).strip() and not has_non_text_payload(it.get("text")) for it in items if isinstance(it, dict)):
        return None
    full_lines = []
    block_offsets = []
    cursor = 0
    for b in content:
        bt = pt_to_math_text(b) if isinstance(b, dict) and b.get("_type") == "block" else ""
        block_offsets.append((cursor, cursor + len(bt), b))
        full_lines.append(bt)
        cursor += len(bt) + 1
    full_text = "\n".join(full_lines)
    # Form B valid: content starts directly with first sub-part marker (a)/(i)/(1) with no preceding stimulus/media
    if re.match(r"^\s*[（(](?:a|i|1)[）)]", full_text, re.I):
        first_has_pre_media = bool(block_offsets and block_offsets[0][1] == 0 and has_non_text_payload(block_offsets[0][2]))
        if not first_has_pre_media:
            return None
    run = _find_content_sub_run(full_text)
    if not run:
        return None
    # Do not false-trigger on 1-subquestion stems with numbered condition/equation bullets like (1) ... (2) ...
    # or prep_ws step-by-step concept summaries (①②③) with fill-in-the-blank underscores
    if len(items) == 1 and all(re.match(r"^[（(]\d+[)）]$", mk["key"]) for mk in run):
        return None
    if len(items) == 1 and all(mk["key"] in "①②③④⑤⑥⑦⑧⑨⑩" for mk in run) and "___" in full_text:
        return None
    prefix_text = full_text[: run[0]["from"]].strip()
    prefix_has_media = any(has_non_text_payload(b) for _, e, b in block_offsets if e <= run[0]["from"])
    if not prefix_text and not prefix_has_media:
        return None
    keys = [mk["key"] for mk in run[:6]]
    return f"content 含公共素材且后接小问标号 {' '.join(keys)}，但 item_list[].text 为空（形态 B 误用）"


def detect_hierarchical_short_answer(q: dict[str, Any], top_txt: str, il_list: list[dict[str, Any]]) -> dict[str, Any] | None:
    """
    Detect short_answer questions that violate the 0.1.15 three-condition boundary and
    likely need conversion to `structured` (with question_stem containers / material / leaf split).
    Returns rich diagnostic dict if candidate, else None.
    """
    reasons = []
    # Check 1: across full stem text (top + subparts), count_sub_parts sees multi-level hierarchy
    il_txts = [pt_to_plain(sq.get("text", [])).strip() for sq in il_list]
    # Also check math-masked text so $f(i)$ doesn't trigger false roman (i)
    il_math_txts = [pt_to_math_text(sq.get("text", [])).strip() for sq in il_list]
    top_math = pt_to_math_text(q.get("content", [])).strip()

    def _strip_math(s: str) -> str:
        return re.sub(r"\$\$[\s\S]+?\$\$|\$[^$\n]+?\$", " ", s)

    all_clean_stem = _strip_math(top_math + "\n" + "\n".join(il_math_txts))
    sp_info = count_sub_parts(all_clean_stem)

    per_item_roman = []
    per_item_multi_letter = []
    for idx, mt in enumerate(il_math_txts):
        cm = _strip_math(mt)
        # Check if an individual item contains (i) and (ii) (nested roman subparts inside one letter item!)
        roms = [m.group(1).lower() for m in ROMAN_LABEL_RE.finditer(cm)]
        if "i" in roms and "ii" in roms:
            per_item_roman.append((idx + 1, roms[:6]))
        elif len(roms) >= 1 and re.match(r"^\s*[（(]\s*[a-h]\s*[）)]\s*[（(]\s*i\s*[）)]", cm, re.I):
            per_item_roman.append((idx + 1, roms[:6]))
        # Check if a single item contains both (a) and (b)
        lets = [m.group(1).lower() for m in LETTER_LABEL_RE.finditer(cm)]
        if len(set(lets)) >= 2 and "a" in lets and "b" in lets:
            per_item_multi_letter.append((idx + 1, lets[:6]))

    if per_item_roman:
        desc = ", ".join(f"小问{i}含({','.join(r)})" for i, r in per_item_roman[:4])
        reasons.append(f"小问内嵌套罗马子问: {desc}")

    # Check 2: sp_info hierarchical (e.g. (a)(b) + (i)(ii) or (a)(b) + (1)(2))
    if sp_info["hierarchical"] and sp_info["count"] >= 2:
        # Filter out pure inline mathematical references like "from (1) and (2)"
        has_roman_run = any(lbl.lower() in ("(i)", "（i）") for lbl in sp_info["labels"]) and any(
            lbl.lower() in ("(ii)", "（ii）") for lbl in sp_info["labels"]
        )
        has_digit_run = any(lbl in ("(1)", "（1）") for lbl in sp_info["labels"]) and any(
            lbl in ("(2)", "（2）") for lbl in sp_info["labels"]
        )
        if has_roman_run:
            reasons.append(f"多级编号(字母+罗马): {' '.join(sp_info['labels'][:10])} (叶节点估算={sp_info['count']})")
        elif has_digit_run:
            # Verify (1)(2) aren't just inline refs in prose like "using (1) and (2)"
            if not re.search(r"(?:from|by|using|with|substitute|代入|由|利用|根據)[^.\n]{0,25}[（(]1[）)][^.\n]{0,20}[（(]2[）)]", all_clean_stem, re.I):
                reasons.append(f"多级编号(字母+数字): {' '.join(sp_info['labels'][:10])} (叶节点估算={sp_info['count']})")

    # Check 3: intermediate material cue
    for idx, mt in enumerate(il_math_txts):
        if MID_MATERIAL_CUE_RE.search(mt):
            reasons.append(f"小问{idx + 1}疑似含中途共用素材引导语")

    if not reasons:
        return None
    return {
        "reasons": reasons,
        "labels": sp_info["labels"][:12],
        "estimated_leaves": sp_info["count"],
        "item_count": len(il_list),
        "per_item_roman": per_item_roman,
    }


def run_katex_for_book(full_items_path: Path) -> dict[str, list[dict[str, str]]]:
    """Run scripts/check_katex.js --json and group errors by qid."""
    checker = ROOT / "scripts" / "check_katex.js"
    by_qid: dict[str, list[dict[str, str]]] = defaultdict(list)
    if not checker.exists():
        return by_qid
    proc = subprocess.run(
        ["node", str(checker), str(full_items_path), "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=180,
    )
    out = (proc.stdout or "").strip()
    if not out:
        return by_qid
    try:
        data = json.loads(out.splitlines()[-1])
    except Exception:
        return by_qid
    for err in data.get("errors") or []:
        qid = str(err.get("qid") or "?")
        by_qid[qid].append({
            "loc": str(err.get("loc") or ""),
            "tex": str(err.get("tex") or "")[:120],
            "err": str(err.get("err") or "")[:160],
        })
    return by_qid


def check_dark_images(img_paths: set[str]) -> set[str]:
    """Check unique local image files once for dark alpha-loss (mean luma < 40)."""
    import numpy as np
    from PIL import Image

    dark: set[str] = set()
    for rel in img_paths:
        lp = ROOT / rel.lstrip("/").replace("/", os.sep)
        if not lp.is_file():
            continue
        try:
            im = Image.open(lp).convert("RGB")
            if float(np.asarray(im).mean()) < 40.0:
                dark.add(rel)
        except Exception:
            pass
    return dark


def classify_tracks(codes: set[str], qtype: str) -> list[str]:
    """
    Assign user-facing remediation tracks, explicitly distinguishing:
    - '仅调整简答题字段' (short_answer field issues WITHOUT structured retype/grouping)
    - '简答题字段调整+结构题分组' (needs structured retype/grouping, with or without SA field adjustments)
    plus orthogonal issue tracks.
    """
    tracks: list[str] = []
    has_sa_field = bool(
        codes
        & {
            "SHORT_ANSWER_EMPTY_CONTENT",
            "SA_SUBPART_LABEL_IN_TEXT",
            "SA_CONTENT_NOT_LIFTED",
            "SA_SINGLE_TEXT_IN_ITEM",
            "SA_HAS_OPTIONS",
        }
    )
    has_structured = bool(codes & {"RETYPE_TO_STRUCTURED", "STRUCTURED_CONTRACT_ERR"})

    if has_structured:
        tracks.append("简答题字段调整+结构题分组")
    elif has_sa_field:
        tracks.append("仅调整简答题字段")

    if codes & {"SUBPART_UNDER_SPLIT", "TABLE_ITEM_MISMATCH", "UNSPLIT_2COL", "ANS_COLLISION"}:
        tracks.append("多小问漏拆/切分异常")
    if codes & {
        "LATEX_DISPLAY_MODE",
        "FORMULA_BLOCK_FLATTENED",
        "KATEX_COMPILE_ERROR",
        "BROKEN_DOLLAR_MATH",
        "EM_DOLLAR",
        "BARE_PCT_LATEX",
        "PIPE_IN_LATEX",
        "PUA_CHAR",
    }:
        tracks.append("公式与PT契约")
    if codes & {
        "CHOICE_RIGHT_COUNT",
        "CHOICE_OPTIONS_MISSING",
        "OPT_PLACEHOLDER",
        "OPT_EMPTY_NO_IMG",
        "OPT_SAME_TEXT",
        "OPTION_LABEL_PREFIX",
        "SUSPECT_MULTI_CHOICE",
    }:
        tracks.append("选择题与选项规范")
    if codes & {
        "QUESTION_NO_IN_STEM",
        "STEM_LIST_FLATTENED",
        "SCORE_ANNOTATION_LEAK",
        "LANGUAGE_MISMATCH",
        "PIPE_TABLE_TEXT",
        "FLATTENED_STEM_LEAF",
        "WAF_LEAK",
        "LEAKED_HEADER",
        "BAD_MARKER",
        "EMPTY_SUBQUESTION",
        "SKIP_NO_SOL",
        "SOL_SKIPPED",
    }:
        tracks.append("题面/标分/语言/泄露")
    if codes & {
        "MISSING_FIGURE_FILE",
        "DARK_FIGURE_ALPHA_LOSS",
        "CUE_NO_FIG",
        "IMAGE_NO_SRC",
        "MARKDOWN_IMAGE_IN_TEXT",
    }:
        tracks.append("配图与附件异常")
    if not tracks and (codes & {"PT_COMPACT_NEEDED", "SA_HAS_TEXT_IS_RICH", "SA_TITLE_NON_EMPTY", "PROVENANCE_GAP"}):
        tracks.append("仅格式精简/溯源补全")
    return tracks


def make_stem_preview(q: dict[str, Any]) -> str:
    parts = []
    c = pt_to_plain(q.get("content", [])).strip()
    if c:
        parts.append(c)
    for sq in (q.get("exercise") or {}).get("item_list") or []:
        t = pt_to_plain(sq.get("text", [])).strip()
        if t:
            parts.append(t)
    joined = re.sub(r"\s+", " ", " | ".join(parts)).strip()
    return joined[:240]


def scan_book(book_doc: dict[str, Any], run_katex: bool = True) -> dict[str, Any]:
    t0 = time.time()
    book_id = book_doc["id"]
    full_path = ROOT / "workspaces" / book_id / "full_book_items.json"
    data = json.load(open(full_path, encoding="utf-8"))
    items: list[dict[str, Any]] = data.get("items") or []

    # Step 1: real KaTeX compilation check
    katex_by_qid = run_katex_for_book(full_path) if run_katex else {}

    # Step 2: collect all local figure URLs once for existence & dark-image scan
    all_local_imgs: set[str] = set()
    for q in items:
        imgs: list[dict[str, Any]] = []
        collect_images_full(q.get("content", []), imgs)
        collect_images_full(q.get("instruction_json", []), imgs)
        collect_images_full((q.get("exercise") or {}).get("item_list", []), imgs)
        for im in imgs:
            u = im.get("url") or im.get("src") or ""
            if isinstance(u, str) and u.startswith("/"):
                all_local_imgs.add(u)
    missing_img_set = {
        u for u in all_local_imgs if not (ROOT / u.lstrip("/").replace("/", os.sep)).is_file()
    }
    dark_img_set = check_dark_images(all_local_imgs - missing_img_set)

    # Book-level MC ratio signal
    sc_total = sum(1 for q in items if q.get("type") == "single_choice")
    mc_total = sum(1 for q in items if q.get("type") == "multiple_choice")
    high_mc_book = mc_total > 10 and (mc_total / max(1, sc_total + mc_total)) > 0.10

    book_issues: list[dict[str, Any]] = []
    code_counts: Counter[str] = Counter()
    track_counts: Counter[str] = Counter()
    level_counts: Counter[str] = Counter()
    type_counts: Counter[str] = Counter()
    hard_q_cnt = 0
    warn_q_cnt = 0
    info_only_q_cnt = 0
    clean_strict_cnt = 0
    clean_actionable_cnt = 0

    for idx, q in enumerate(items):
        qid = str(q.get("id") or f"idx_{idx}")
        qtype = str(q.get("type") or "")
        type_counts[qtype] += 1
        meta = q.get("_meta") or {}
        ex = q.get("exercise") or {}
        il_list = ex.get("item_list") or []

        findings: list[dict[str, str]] = []

        def add_f(code: str, detail: str) -> None:
            rm = RULE_META[code]
            findings.append({"code": code, "level": rm["level"], "detail": detail})

        # 1. Structured contract check
        for _, serr in validate_structured_exercise(q):
            add_f("STRUCTURED_CONTRACT_ERR", serr)

        # 2. 0.1.15 core deterministic rules
        bad_modes = find_bad_latex_display_modes(q)
        if bad_modes:
            add_f("LATEX_DISPLAY_MODE", f"{len(bad_modes)} 处非 inline ({', '.join(sorted(set(bad_modes))[:4])})")
        for loc, sample in find_flattened_formula_blocks(q):
            add_f("FORMULA_BLOCK_FLATTENED", f"{loc}: {sample[:100]}")

        # Language mismatch (refined to strip LaTeX commands & exempt explicit Chinese-translation vocab sheets)
        raw_lang_hits = find_language_mismatches(q)
        if raw_lang_hits:
            stem_raw_plain = pt_to_plain(q.get("content", [])) + " " + " ".join(pt_to_plain(s.get("text", [])) for s in il_list if isinstance(s, dict))
            stem_no_tex = re.sub(r"\\[A-Za-z]+", " ", stem_raw_plain)
            en_words = re.findall(r"\b[A-Za-z]{3,}\b", stem_no_tex)
            is_vocab_task = bool(re.search(r"chinese\s+translation|in\s+chinese|中文翻譯|中文意思", stem_no_tex, re.I))
            if len(en_words) >= 4 and not is_vocab_task and not str(book_id).endswith("_CN"):
                for loc, sample in raw_lang_hits:
                    add_f("LANGUAGE_MISMATCH", f"{loc}: {sample[:100]}")
        for sample in find_question_no_in_stem(q):
            add_f("QUESTION_NO_IN_STEM", f"题干首行重复题号: {sample[:80]}")
        opt_label_hits = [h for h in find_option_label_prefixes(q) if h.get("letter") in ("A", "B", "C", "D", "E", "F")]
        if opt_label_hits:
            letters = "".join(sorted({h["letter"] for h in opt_label_hits}))
            add_f("OPTION_LABEL_PREFIX", f"{len(opt_label_hits)} 个选项带印刷前缀 ({letters})")
        for loc, sample in find_flattened_stem_lists(q):
            add_f("STEM_LIST_FLATTENED", f"{loc}: {sample[:100]}")

        # 3. KaTeX errors
        if qid in katex_by_qid:
            for ke in katex_by_qid[qid][:3]:
                add_f("KATEX_COMPILE_ERROR", f"{ke['loc']}: {ke['err']} | {ke['tex'][:60]}")

        # 4. Texts & blocks scan
        top_txt = pt_to_plain(q.get("content", []))
        il_txts = [pt_to_plain(sq.get("text", [])) for sq in il_list]
        all_stem_txt = (top_txt + "\n" + "\n".join(il_txts)).strip()
        all_ans_txt = "\n".join(pt_to_plain(sq.get("answer", [])) for sq in il_list)
        all_ana_txt = "\n".join(pt_to_plain(sq.get("analysis", [])) for sq in il_list)

        score_hits = find_score_annotations(all_stem_txt)
        if score_hits:
            add_f("SCORE_ANNOTATION_LEAK", f"题面残留标分: {', '.join(score_hits[:4])}")

        pt_block_hits = scan_pt_blocks_item(q.get("content", []), "content")
        if q.get("instruction_json"):
            for k, vs in scan_pt_blocks_item(q.get("instruction_json", []), "instruction").items():
                pt_block_hits[k].extend(vs)

        # 5. Short-answer 0.1.15 checks (形态 A / 形态 B / label strip / retype / subpart split)
        if qtype == "short_answer":
            content_has_rich = has_rich_content(q.get("content"))
            if not content_has_rich:
                if len(il_list) == 1 and has_rich_content(il_list[0].get("text")):
                    add_f("SHORT_ANSWER_EMPTY_CONTENT", "单小问简答题 content=[]，题面错放于 item_list[0].text（应移入 content，text 置 []）")
                else:
                    add_f("SHORT_ANSWER_EMPTY_CONTENT", f"简答题 content=[]（共 {len(il_list)} 个小问，0.1.15 要求 content 必填不可空）")
            else:
                # Form A: content is non-empty. Check if item_list[].text keeps leading (a)/(b)/(1)
                lbl_items = []
                for s_idx, sq in enumerate(il_list):
                    st = pt_to_plain(sq.get("text", [])).lstrip()
                    m_lbl = SA_LEADING_LABEL_RE.match(st)
                    if m_lbl and not re.match(r"^[（(][a-z][)）]\s*(?:中的?|的|所|裡|里|內|内|与|與|及|和|in\s+part\b)", st, re.I):
                        lbl_items.append((s_idx + 1, m_lbl.group(0).strip()))
                if lbl_items:
                    sample_lbls = " ".join(f"#{i}:{l}" for i, l in lbl_items[:6])
                    add_f("SA_SUBPART_LABEL_IN_TEXT", f"形态 A 中 {len(lbl_items)}/{len(il_list)} 条小问 text 行首残留标号: {sample_lbls}")

                # Form B misuse: shared material in content + sub-parts still inside content while item texts are empty
                unlifted = check_sa_content_not_lifted(q)
                if unlifted:
                    add_f("SA_CONTENT_NOT_LIFTED", unlifted)

            # Check table row mismatch (0.1.15 applies strictly to checkbox/Yes-No matrix tables, not ordinary statistical/data tables)
            trows = count_table_data_rows(q.get("content", []))
            if trows >= 2 and len(il_list) != trows:
                tbl_txt = " ".join(
                    pt_to_plain(cell)
                    for b in (q.get("content") or [])
                    if isinstance(b, dict) and b.get("_type") == "table"
                    for row in (b.get("rows") or [])
                    for cell in (row.get("cells") or [])
                )
                is_matrix_tbl = bool(re.search(r"✓|✔|☑|☐|Yes\s*/\s*No|True\s*/\s*False|是\s*/\s*否|打勾|剔號|tick|check\s+the\s+box", tbl_txt + " " + top_txt, re.I))
                if is_matrix_tbl:
                    add_f("TABLE_ITEM_MISMATCH", f"content 打勾矩阵表数据行={trows}，item_list={len(il_list)}")

            # Check options / text_is_rich / title
            if any(sq.get("options") for sq in il_list):
                add_f("SA_HAS_OPTIONS", "short_answer 不应携带 options")
            if any("text_is_rich" in sq for sq in il_list):
                add_f("SA_HAS_TEXT_IS_RICH", "short_answer 小问携带多余 text_is_rich 字段")
            if str(ex.get("title") or "").strip():
                add_f("SA_TITLE_NON_EMPTY", f"exercise.title 非空: {str(ex.get('title'))[:40]}")

            # Check hierarchical -> RETYPE_TO_STRUCTURED
            hier = detect_hierarchical_short_answer(q, top_txt, il_list)
            if hier:
                add_f("RETYPE_TO_STRUCTURED", "；".join(hier["reasons"]))

            # Check flat subpart under-split (SUBPART_UNDER_SPLIT)
            def _strip_math_str(s: str) -> str:
                return re.sub(r"\$\$[\s\S]+?\$\$|\$[^$\n]+?\$", " ", s)

            clean_stem_for_cnt = _strip_math_str(
                pt_to_math_text(q.get("content", [])) + "\n" + "\n".join(pt_to_math_text(sq.get("text", [])) for sq in il_list)
            )
            # Strip diagram labels like Figure (a) / Fig. (b) / 圖（c） / 圖 (1) so captions don't count as sub-parts
            clean_stem_for_cnt = re.sub(
                r"(?:Figures?|Figs?\.?|圖)\s*[（(]\s*(?:[a-z]|[1-9]\d?)\s*[）)]",
                " ",
                clean_stem_for_cnt,
                flags=re.I,
            )
            sp_flat = count_sub_parts(clean_stem_for_cnt)
            # Exclude numbered data/expression lists (1)...(8) in content when >=2 real subquestions already exist
            non_empty_sq_cnt = sum(1 for s in il_txts if s.strip())
            is_numbered_data_list = (
                non_empty_sq_cnt >= 2
                and sp_flat["labels"]
                and all(re.match(r"^[（(]\d+[）)]$", lbl) for lbl in sp_flat["labels"])
            )
            # Exclude prep_ws fill-in-the-blank concept/step summaries (①②③ / (i)(ii) / (1)(2) with ____ blanks)
            is_prep_fill_summary = (
                "prep_ws" in qid
                and "___" in clean_stem_for_cnt
                and not (sp_flat["labels"] and any(re.match(r"^[（(][a-hj-z][）)]$", lbl, re.I) for lbl in sp_flat["labels"]))
            )
            if sp_flat["count"] >= 2 and len(il_list) < sp_flat["count"] and not hier and not is_numbered_data_list and not is_prep_fill_summary:
                # Filter out obvious inline reference "(1) and (2)"
                if not re.search(r"(?:from|by|using|substitute|由|利用|代入)[^.\n]{0,20}[（(]1[）)][^.\n]{0,20}[（(]2[）)]", clean_stem_for_cnt, re.I):
                    add_f(
                        "SUBPART_UNDER_SPLIT",
                        f"检出 {sp_flat['count']} 个同级小问标号 ({' '.join(sp_flat['labels'][:8])})，但 item_list 仅 {len(il_list)} 条",
                    )

        # 6. Per-subquestion checks (choice, empty answer, 2col, ans collision, skipped, block scan)
        if not il_list:
            add_f("EMPTY_SUBQUESTION", "exercise.item_list 为空")

        for s_idx, sq in enumerate(il_list):
            st_txt = pt_to_plain(sq.get("text", []))
            an_txt = pt_to_plain(sq.get("answer", []))
            al_txt = pt_to_plain(sq.get("analysis", []))
            for k, vs in scan_pt_blocks_item(sq.get("text", []), f"sq[{s_idx}].text").items():
                pt_block_hits[k].extend(vs)
            if isinstance(sq.get("answer"), list):
                for k, vs in scan_pt_blocks_item(sq.get("answer"), f"sq[{s_idx}].answer").items():
                    pt_block_hits[k].extend(vs)
            for k, vs in scan_pt_blocks_item(sq.get("analysis", []), f"sq[{s_idx}].analysis").items():
                pt_block_hits[k].extend(vs)

            if re.search(r"_{3,}\s+\d{1,2}\.\s+\S", st_txt) or re.search(r"\t\d{1,2}\.\s+\S", st_txt):
                add_f("UNSPLIT_2COL", f"sq[{s_idx}] 疑似双栏未拆: {st_txt[:70]}")

            if (
                qtype == "short_answer"
                and not meta.get("allow_ans_collision")
                and re.search(r"[（(]a[）)]", an_txt)
                and not re.search(r"[（(]a[）)]", st_txt)
                and not re.search(r"[（(]a[）)]", al_txt)
                and not re.search(r"[（(]a[）)]", top_txt)
            ):
                add_f("ANS_COLLISION", f"sq[{s_idx}] 答案含 (a) 但题干无 (a): {an_txt.replace(chr(10), ' ')[:60]}")

            if "solution is skipped" in al_txt.lower():
                add_f("SOL_SKIPPED", f"sq[{s_idx}] 解析残留 Solution is skipped")

            tc = sq.get("type_code") or qtype
            opts = sq.get("options") or []
            if tc in ("single_choice", "multiple_choice") or (qtype in ("single_choice", "multiple_choice") and opts):
                if len(opts) < 2:
                    add_f("CHOICE_OPTIONS_MISSING", f"sq[{s_idx}] 仅有 {len(opts)} 个选项")
                else:
                    right_cnt = sum(1 for o in opts if o.get("is_right") is True)
                    if tc == "single_choice" and right_cnt != 1:
                        add_f("CHOICE_RIGHT_COUNT", f"单选题 sq[{s_idx}] is_right={right_cnt}（应为 1）")
                    elif tc == "multiple_choice":
                        if right_cnt < 1:
                            add_f("CHOICE_RIGHT_COUNT", f"多选题 sq[{s_idx}] is_right=0（应 >=1）")
                        elif right_cnt == 1 and not meta.get("allow_single_right_mc"):
                            add_f("SUSPECT_MULTI_CHOICE", f"多选题 sq[{s_idx}] 仅 1 个正确选项（疑似单选误标 multiple_choice）")
                        elif high_mc_book:
                            add_f("SUSPECT_MULTI_CHOICE", f"本书多选占比异常偏高 ({mc_total}/{sc_total+mc_total})，本题 is_right={right_cnt} 需复核")
                    opt_txts = []
                    for oi, o in enumerate(opts):
                        for k, vs in scan_pt_blocks_item(o.get("text", []), f"sq[{s_idx}].opt[{oi}]").items():
                            pt_block_hits[k].extend(vs)
                        ot = pt_to_plain(o.get("text", [])).strip()
                        oimgs: list[dict[str, Any]] = []
                        collect_images_full(o.get("text", []), oimgs)
                        if not ot and not oimgs:
                            add_f("OPT_EMPTY_NO_IMG", f"sq[{s_idx}].opt[{oi}] 空白选项（无字无图）")
                        if re.match(r"^Option\s+[A-H]$", ot, re.I) and not oimgs:
                            add_f("OPT_PLACEHOLDER", f"sq[{s_idx}].opt[{oi}] 占位符 {ot}")
                        if ot:
                            opt_txts.append(ot)
                    if len(opt_txts) == len(opts) and len(opts) >= 2 and len(set(opt_txts)) < len(opts):
                        if not (meta.get("allow_dup_options") or meta.get("publisher_dup_options")):
                            add_f("OPT_SAME_TEXT", f"sq[{s_idx}] 存在重复选项: {opt_txts[:4]}")
            elif tc == "short_answer":
                ans_imgs: list[dict[str, Any]] = []
                collect_images_full(sq.get("answer", []), ans_imgs)
                ans_has_tbl = any(isinstance(b, dict) and b.get("_type") == "table" for b in (sq.get("answer") or []))
                if not an_txt.strip() and not ans_imgs and not ans_has_tbl:
                    add_f("EMPTY_SUBQUESTION", f"sq[{s_idx}] 简答题小问无答案（无字无图）")
                ana_imgs: list[dict[str, Any]] = []
                collect_images_full(sq.get("analysis", []), ana_imgs)
                ana_has_tbl = any(isinstance(b, dict) and b.get("_type") == "table" for b in (sq.get("analysis") or []))
                if "skipped" in an_txt.lower() and not al_txt.strip() and not ana_imgs and not ana_has_tbl:
                    add_f("SKIP_NO_SOL", f"sq[{s_idx}] 答案为 skipped 且无解析/解析图")

        # Flush PT block scan hits (deduplicated per code)
        for code, samples in pt_block_hits.items():
            add_f(code, f"{len(samples)} 处 — {samples[0]}")

        # 7. Global text markers & leaks
        all_fields_txt = all_stem_txt + "\n" + all_ans_txt + "\n" + all_ana_txt
        if (
            "?(check" in (all_stem_txt + all_ans_txt).replace(" ", "").lower()
            or "check p." in (all_stem_txt + all_ans_txt).lower()
            or "[[fig:" in all_fields_txt.lower()
            or "[[img:" in all_fields_txt.lower()
            or "[[drawing" in all_fields_txt.lower()
        ):
            add_f("BAD_MARKER", "含未解析内部标记 ([[FIG/IMG/DRAWING]] 或 check p.)")
        if "wrong answer feedback" in all_ana_txt.lower():
            add_f("WAF_LEAK", "analysis 泄露 Wrong Answer Feedback")

        # Flattened stem-and-leaf
        if "stem" in all_stem_txt.lower() and "leaf" in all_stem_txt.lower() and "|" in all_stem_txt:
            for ln in all_stem_txt.splitlines():
                if "|" in ln and re.search(r"\b\d+\s+\d+(?:\s+\d+)*\s*\|", ln) and "stem" not in ln.lower():
                    add_f("FLATTENED_STEM_LEAF", f"茎叶图拍扁: {ln[:60]}")
                    break

        # Bare % in latex
        ltx_nodes: list[dict[str, Any]] = []
        collect_latex_nodes(q.get("content", []), ltx_nodes)
        collect_latex_nodes(q.get("instruction_json", []), ltx_nodes)
        collect_latex_nodes(il_list, ltx_nodes)
        bare_pcts = [n.get("latex", "")[:40] for n in ltx_nodes if re.search(r"(?<!\\)%", n.get("latex", ""))]
        if bare_pcts:
            add_f("BARE_PCT_LATEX", f"{len(bare_pcts)} 处裸 %: {bare_pcts[0]}")

        # 8. Images check
        item_imgs: list[dict[str, Any]] = []
        collect_images_full(q.get("content", []), item_imgs)
        collect_images_full(q.get("instruction_json", []), item_imgs)
        collect_images_full(il_list, item_imgs)
        missing_here = []
        dark_here = []
        no_src_cnt = 0
        for im in item_imgs:
            u = im.get("url") or im.get("src") or ""
            if not isinstance(u, str) or not u.strip():
                no_src_cnt += 1
            else:
                if u in missing_img_set:
                    missing_here.append(u)
                elif u in dark_img_set:
                    dark_here.append(u)
        if no_src_cnt:
            add_f("IMAGE_NO_SRC", f"{no_src_cnt} 个 image 节点缺少 src/url")
        if missing_here:
            add_f("MISSING_FIGURE_FILE", f"{len(missing_here)} 张配图文件缺失: {missing_here[0]}")
        if dark_here:
            add_f("DARK_FIGURE_ALPHA_LOSS", f"{len(dark_here)} 张配图过暗(Alpha丢失): {dark_here[0]}")

        def _has_pt_table(blks: Any) -> bool:
            return any(isinstance(b, dict) and b.get("_type") == "table" for b in (blks or []))

        table_present = (
            any("\\begin{array}" in n.get("latex", "") for n in ltx_nodes)
            or _has_pt_table(q.get("content", []))
            or any(_has_pt_table(sq.get("text", [])) for sq in il_list if isinstance(sq, dict))
        )
        exc = meta.get("figure_not_required") or {}
        verified_text_only = bool(
            exc.get("visual_verified") and exc.get("source_md5") and exc.get("reason") and exc.get("evidence")
            and (ROOT / str(exc["evidence"]).lstrip("/").replace("/", os.sep)).is_file()
        )
        if CUE_FIG_RE.search(all_stem_txt) and not item_imgs and not table_present and not verified_text_only:
            m_cue = CUE_FIG_RE.search(all_stem_txt)
            add_f("CUE_NO_FIG", f"含配图提示词「{m_cue.group(0)}」但未挂图")

        # 9. PT compact hygiene (INFO) & 0.1.15 source provenance (INFO)
        pt_reasons = has_pt_compact_issues([q.get("content"), il_list])
        if pt_reasons:
            add_f("PT_COMPACT_NEEDED", "、".join(pt_reasons))

        src_obj = q.get("source")
        if not isinstance(src_obj, dict) or not src_obj.get("path") or "loc" not in src_obj:
            add_f("PROVENANCE_GAP", "顶层缺少 0.1.15 source.{path, loc, answerLoc} 溯源对象（当前仅存于 _meta）")

        # Aggregate per question
        if not findings:
            clean_strict_cnt += 1
            clean_actionable_cnt += 1
            continue

        codes = {f["code"] for f in findings}
        levels = {f["level"] for f in findings}
        has_hard = "hard" in levels
        has_warn = "warn" in levels

        if has_hard:
            hard_q_cnt += 1
        elif has_warn:
            warn_q_cnt += 1
        else:
            info_only_q_cnt += 1
            clean_actionable_cnt += 1

        for c in codes:
            code_counts[c] += 1
            level_counts[RULE_META[c]["level"]] += 1

        tracks = classify_tracks(codes, qtype)
        for tr in tracks:
            track_counts[tr] += 1

        max_level = "hard" if has_hard else ("warn" if has_warn else "info")

        # Store full record for all HARD/WARN questions (and a summary flag for INFO-only)
        if has_hard or has_warn:
            book_issues.append({
                "bookId": book_id,
                "datasetId": f"{book_id}_full",
                "idx": idx,
                "id": qid,
                "onlineId": meta.get("online_id"),
                "type": qtype,
                "chapter": meta.get("chapter_name") or "",
                "section": meta.get("section_name") or meta.get("node_name") or "",
                "qnum": meta.get("qnum"),
                "page": meta.get("page"),
                "answerPage": meta.get("answer_page"),
                "analysisPage": meta.get("analysis_page"),
                "itemCount": len(il_list),
                "hasContent": has_rich_content(q.get("content")),
                "figCount": len(item_imgs),
                "maxLevel": max_level,
                "codes": sorted(codes),
                "actionableCodes": sorted(c for c in codes if RULE_META[c]["level"] in ("hard", "warn")),
                "tracks": tracks,
                "findings": [f for f in findings if f["level"] in ("hard", "warn")],
                "infoFindings": [f for f in findings if f["level"] == "info"],
                "preview": make_stem_preview(q),
            })

    # Write per-book issues file
    book_out = OUT_DIR / "books" / f"{book_id}.json"
    book_out.parent.mkdir(parents=True, exist_ok=True)
    with open(book_out, "w", encoding="utf-8") as f:
        json.dump(
            {
                "bookId": book_id,
                "title": book_doc.get("title", book_id),
                "total": len(items),
                "hardQuestions": hard_q_cnt,
                "warnQuestions": warn_q_cnt,
                "infoOnlyQuestions": info_only_q_cnt,
                "actionableQuestions": hard_q_cnt + warn_q_cnt,
                "cleanActionable": clean_actionable_cnt,
                "cleanStrict": clean_strict_cnt,
                "types": dict(type_counts),
                "codeCounts": dict(code_counts),
                "trackCounts": dict(track_counts),
                "issues": book_issues,
            },
            f,
            ensure_ascii=False,
        )

    dt = round(time.time() - t0, 1)
    print(
        f"[{book_id:9s}] total={len(items):5d} | HARD={hard_q_cnt:4d} | WARN={warn_q_cnt:4d} | "
        f"SA_FIELD={track_counts['仅调整简答题字段']:4d} | STRUCT_GRP={track_counts['简答题字段调整+结构题分组']:4d} | "
        f"KATEX_ERR={code_counts['KATEX_COMPILE_ERROR']:3d} | {dt}s",
        flush=True,
    )
    return {
        "bookId": book_id,
        "datasetId": f"{book_id}_full",
        "title": book_doc.get("title", book_id),
        "onlineCount": book_doc.get("onlineCount"),
        "total": len(items),
        "hardQuestions": hard_q_cnt,
        "warnQuestions": warn_q_cnt,
        "infoOnlyQuestions": info_only_q_cnt,
        "actionableQuestions": hard_q_cnt + warn_q_cnt,
        "cleanActionable": clean_actionable_cnt,
        "cleanStrict": clean_strict_cnt,
        "types": dict(type_counts),
        "codeCounts": dict(code_counts),
        "trackCounts": dict(track_counts),
        "katexErrors": code_counts["KATEX_COMPILE_ERROR"],
        "scanSeconds": dt,
    }


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.load(open(ROOT / "workspaces" / "manifest.json", encoding="utf-8"))
    tr_docs = [d for d in manifest.get("documents", []) if d.get("category") == "教师资源"]
    tr_docs.sort(key=lambda d: d["id"])
    print(f"Scanning {len(tr_docs)} Teacher Resource books against weixue-question-0.1.15...", flush=True)

    t_all = time.time()
    book_summaries = []
    global_codes: Counter[str] = Counter()
    global_tracks: Counter[str] = Counter()
    global_types: Counter[str] = Counter()
    total_q = 0
    total_hard = 0
    total_warn = 0
    total_info_only = 0
    total_actionable = 0

    with ProcessPoolExecutor(max_workers=min(6, len(tr_docs))) as pool:
        fut_map = {pool.submit(scan_book, doc, True): doc["id"] for doc in tr_docs}
        res_by_id = {}
        for fut in as_completed(fut_map):
            bs = fut.result()
            res_by_id[bs["bookId"]] = bs

    for doc in tr_docs:
        bs = res_by_id[doc["id"]]
        book_summaries.append(bs)
        total_q += bs["total"]
        total_hard += bs["hardQuestions"]
        total_warn += bs["warnQuestions"]
        total_info_only += bs["infoOnlyQuestions"]
        total_actionable += bs["actionableQuestions"]
        global_codes.update(bs["codeCounts"])
        global_tracks.update(bs["trackCounts"])
        global_types.update(bs["types"])

    summary = {
        "ruleVersion": "weixue-question-0.1.15",
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%S+08:00"),
        "scope": "本地全部「教师资源」数据集 (12 套)",
        "totalBooks": len(book_summaries),
        "totalQuestions": total_q,
        "hardQuestions": total_hard,
        "warnQuestions": total_warn,
        "actionableQuestions": total_actionable,
        "infoOnlyQuestions": total_info_only,
        "cleanActionable": total_q - total_actionable,
        "totalSeconds": round(time.time() - t_all, 1),
        "types": dict(global_types),
        "codeCounts": dict(global_codes),
        "trackCounts": dict(global_tracks),
        "ruleMeta": RULE_META,
        "books": book_summaries,
    }
    with open(OUT_DIR / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print("\n=== SUMMARY ===")
    print(f"Total books: {len(book_summaries)} | Total questions: {total_q}")
    print(f"HARD questions: {total_hard} | WARN-only questions: {total_warn} | Total actionable: {total_actionable} | Clean(actionable): {total_q - total_actionable}")
    print("\nTracks:")
    for k, v in global_tracks.most_common():
        print(f"  {k}: {v}")
    print("\nRule codes (HARD/WARN):")
    for k, v in global_codes.most_common():
        lvl = RULE_META[k]["level"]
        if lvl in ("hard", "warn"):
            print(f"  [{lvl.upper():4s}] {k:28s}: {v}")
    print("\nRule codes (INFO):")
    for k, v in global_codes.most_common():
        lvl = RULE_META[k]["level"]
        if lvl == "info":
            print(f"  [INFO] {k:28s}: {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
