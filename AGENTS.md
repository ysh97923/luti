---
summary: Project rules, directory layout, and zero-context textbook question-entry invariants for this workspace.
---

# 威学题库录题工程工作区规范

本仓库用于将 `docs/` 下的教材/试卷 PDF（扫描件或电子版）以及教师资源 `.docx` 文档包通过 **PDF / DOCX 双分支标准化流水线** 解析、精修配图、核对台验收并幂等同步至威学线上题库。

## 一、核心目录约定
- **受 Git 追踪**：`AGENTS.md`、`.agents/skills/`、`.agents/mcp/weixue-textbook-entry.example.json`、`08-教材录题与章节标签规范.md`、`README.md`、`WORKFLOW.md`、`scripts/`、`books/<book_id>/`、`review-app/`
- **Git 忽略（严禁提交到版本库）**：`docs/`（原文档及附件）、`workspaces/`（`pages_3x/`、`grid_pages/`、`figures/`、`verify_sheets/`、`docx_pdfs/`、`docx_draft/`、生成 JSON、`sync/` 同步缓存）、`.agents/mcp/weixue-textbook-entry.json`（含本地鉴权 Token）、`_archive/`、`node_modules/`

## 二、录题铁律（任何新对话必须遵守）
1. **激活工作流技能与分支选择**：收到「开始录题 `docs/...`」「重建某书/某章」「精修切图」或「同步线上」等请求时，**必须先读取** [.agents/skills/textbook-entry/SKILL.md](.agents/skills/textbook-entry/SKILL.md) 与 [08-教材录题与章节标签规范.md](08-教材录题与章节标签规范.md)，再按源文档类型选择 **PDF 分支**（参考 `books/1A/`）或 **DOCX 分支**（参考 `books/1A_TR/`、`books/1A_WB/`、`scripts/parse_1a_tr.py`）。
2. **PDF 答案反查 / DOCX 结构化去重**：
   - **PDF 分支**：禁止盲信空白 OCR 或盲猜题干；必须先渲染 3x 页面，人工/视觉逐页核对答案页列出的全部题号，按一题一记录、`(a)/(b)` 小问独立拆入 `item_list`，禁止 `[CC9 #1-3]` 类合并占位或 `? (check ...)` 未决标记。
   - **DOCX 分支**：自动跳过已有解压目录的 `.zip`、已有同名 `.docx` 的 `.pdf`、双语重复稿 `_S_B.docx`、临时锁文件与 `Contents`/`Appendix` 非习题文件；按 `(module, md5, role)` 对共用 `Answers` 去重；章节/小节标题必须直接从真实 `.docx` 提取核实；**凡存在内联 `Answer:/Solution:` 且会按小节重置题号的 `_Sol.docx` 模块（如 `Workbook`、`Lesson Worksheets`），必须以 `_Sol.docx` 作为权威单列解析源（杜绝双栏漏拆、漏共用导语与跨节答案拼接错乱）**；通过 `docx_to_pdf.py`（按模块 Word COM 矢量导出）+ `docx_extract.py`（MTEF v5/v3 + OMML 三引擎公式解码 + `<wp:extent>` 排版尺寸采集）产出结构化草稿，并额外无损提取 Word 内嵌 `.bmp/.tif/.webp` 位图（转 PNG 存入 `raw_media/`）；解析前必须先做排版预处理（移除行首空 `[[DRAWING]]`、前置浮动图后置防 0 题文档、双栏题拆分、`A\t` 漏点补全、非吞噬多列选项拆分），处理小节重置题号与 `Exam Pack` `(sub_code, qnum)` 1-to-1 配对，剔除 `Useful Tools / Key Concepts / Calculator Programs` 假题与 `Wrong Answer Feedback` 泄露；KaTeX 清理严禁误伤 `$133\frac{1}{3}\%$` 等公式开头，公式内 `%` 自动转 `\%`、多行 `\\` 升为 `aligned`；自动回填 `question_doc`/`answer_doc`/`analysis_doc` 实现核对台单页对照与三向联动。
3. **高清配图、矢量补裁、逻辑显示宽度与拼板门禁**：
   - Word 纯矢量图形（`w:drawing` / `v:group`，无 PNG/BMP 位图）**严禁留空**：必须通过 `scripts/recover_vector_figures.py` 从 Word COM 导出的矢量 `merged_source.pdf` 中按 `page.get_drawings()` + 单调页码窗口 3x 无损补裁，并由 AI 目视画廊验收；
   - PDF/Word 矢量组合图经 `scripts/make_grid_pages.py` 标尺网格定位、`scripts/crop_3x_tool.py` 3x 精修并人工目视复验（无 `EDGE_CLIP_RISK`、无邻题文字串入、图文 1-to-1 对应）；
   - 图片节点按原排版 `<wp:extent>` 或 3x 比例写入逻辑 `width`（宽 `84px–440px`、高 `≤ 250px`），兼顾高清像素与正常阅读比例；
   - 解析/合册完毕后**固定执行** `scripts/enhance_figures.py` 高清化修复（**透明底 `RGBA`/`LA`/Palette PNG 必须先白底 `alpha_composite`，严禁直接 `.convert("RGB")` 变黑方块！** PDF 扫描/裁图用默认参数，DOCX 原生位图用 `--target-min-edge 360 --max-scale 2.0 --force`）；并生成高频重复图联系表由 AI 目视剔除卡通头像/感叹号/图钉/QR 框等装饰图标。
4. **先审目录与核对台、问题必须主动显式提示，再干跑后入库**：
   - **主动提示与全模块自行校对铁律（严禁静默遗留）**：每次生成结束后，**必须自行对全部模块做逐模块校对**（脚本硬门禁 + 核对台/浏览器跨模块真实抽检题干、导语、选项、参考答案、解析、配图 6 要素对齐原页），遇到的**任何异常或未决问题**（`unsplit_2col`、`ans_collisions`、缺图/`cue_no_fig`、`VECTOR_DRAWING_CHECK`、黑图/`dark_figs`、装饰图标、跨页重复裁图、KaTeX 报错或未转义 `%`、裸 `$ ... $`、`Wrong Answer Feedback` 泄露、多选比例异常、剩余未补齐题目等），**必须在当次汇报中主动显式列出数量、受影响 ID/模块、根因与处理状态**，坚决反对藏着掖着等用户截图发现！
   - 全新章节版本入库前必须先向用户输出「学科 + 完整章节目录」确认（顶层版本名已含册次时，下级章节严禁再重复 `1A`/`1B`/`_E`/`_S_E` 或套娃目录名）；
   - 必须在 `review-app` 三栏联动核对台（`http://127.0.0.1:5501/`）与 `scripts/audit_dataset.py` 全量硬门禁（`gaps=0`、`stubs=0`、`bad_markers=0`、`empty_sq=0`、`missing_files=0`、`dark_figs=0`、`waf_leaks=0`、`bare_pct_latex=0`、`unsplit_2col=0`、`ans_collisions=0`）通过后，先不带 `--execute` 干跑 `scripts/sync_to_online.py` 核对计划，再执行 `--execute` 正式写入线上 MCP 并确认 `online == local, missing_map == 0`。
5. **代码复用**：复用 `scripts/` 工具与 `books/1A/`、`books/1A_TR/` 参考配方；不将一次性调试脚本留在仓库根目录，临时产物与同步状态统一写入 `workspaces/<book_id>/`。
