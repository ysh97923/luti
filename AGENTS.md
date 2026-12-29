---
summary: Project rules, directory layout, and zero-context textbook question-entry invariants for this workspace.
---

# 威学题库录题工程工作区规范

本仓库用于将 `docs/` 下的教材/试卷 PDF（扫描件或电子版）以及教师资源 `.docx` 文档包通过 **PDF / DOCX 双分支标准化流水线** 解析、精修配图、核对台验收并幂等同步至威学线上题库。

## 一、核心目录约定
- **受 Git 追踪**：`AGENTS.md`、`.agents/skills/`、`.agents/rules/`、`.agents/mcp/weixue-textbook-entry.example.json`、`.agents/submodel.example.jsonc`、`08-教材录题与章节标签规范.md`、`README.md`、`WORKFLOW.md`、`scripts/`、`review-app/`，以及目录占位说明 `books/README.md`、`docs/README.md`、`workspaces/README.md`
- **Git 忽略（严禁提交到版本库）**：`books/*`（各本教材专属解析配方/目录/补丁，仅保留 `books/README.md` 占位）、`docs/*`（原文档及附件，仅保留 `docs/README.md` 占位）、`workspaces/*`（`pages_3x/`、`grid_pages/`、`figures/`、`verify_sheets/`、`docx_pdfs/`、`docx_draft/`、生成 JSON、`sync/` 同步缓存，仅保留 `workspaces/README.md` 占位）、`.agents/mcp/weixue-textbook-entry.json`（含本地鉴权 Token）、`.agents/submodel.local.jsonc`（含本地子模型 API Key）、`_archive/`、`node_modules/`

## 二、录题铁律（任何新对话必须遵守）
0. **【最高红线】严禁擅自上线/入库（必须等用户明确声明「可以上线」才允许执行）**：
   - **绝对禁止** Agent 在未收到用户明确上线指令的情况下，自行执行任何线上写入或同步操作（包括但不限于 `scripts/sync_to_online.py` 的 `--execute`、`--ensure-catalog` 创建章节/标签、以及直接调用任何 `weixue-*-线上` MCP 写接口）。
   - 用户发送「开始录题 `docs/...`」「修图」「重建」「核对」等指令时，**默认只做到本地完成并上线前就绪**（本地解析 → 配图修复 → 14 维硬门禁 + KaTeX 校验 → `review-app` 本地核对台可预览 → 向用户汇报结果与章节目录），**在此必须停下来等待用户验收**。
   - **只有在用户明确声明可以上线后**（例如用户明确回复「可以上线」「确认上线」「开始入库」「执行线上同步」等），才允许跑 `scripts/sync_to_online.py`（先干跑核对计划，再 `--execute` 正式写入线上）。
   - 即使所有本地质检 100% 通过、哪怕之前对话曾同意过其他书上线，**每本书/每次同步都必须单独获得用户当次明确声明「可以上线」**，严禁自作主张顺手跑上线！
1. **激活工作流技能与分支选择**：收到「开始录题 `docs/...`」「重建某书/某章」「精修切图」或「同步线上」等请求时，**必须先读取** [.agents/skills/textbook-entry/SKILL.md](.agents/skills/textbook-entry/SKILL.md) 与 [08-教材录题与章节标签规范.md](08-教材录题与章节标签规范.md)，再按源文档类型选择 **PDF 分支**（参考 `books/1A/`）或 **DOCX 分支**（参考 `books/1A_TR/`、`books/1A_WB/`、`scripts/parse_1a_tr.py`）。
2. **PDF 答案反查 / DOCX 结构化去重**：
   - **PDF 分支**：禁止盲信空白 OCR 或盲猜题干；必须先渲染 3x 页面，人工/视觉逐页核对答案页列出的全部题号，按一题一记录、`(a)/(b)` 小问独立拆入 `item_list`，禁止 `[CC9 #1-3]` 类合并占位或 `? (check ...)` 未决标记。
   - **DOCX 分支**：自动跳过已有解压目录的 `.zip`、已有同名 `.docx` 的 `.pdf`、双语重复稿 `_S_B.docx`、临时锁文件与 `Contents`/`Appendix` 非习题文件；按 `(module, md5, role)` 对共用 `Answers` 去重；章节/小节标题必须直接从真实 `.docx` 提取核实；**凡存在内联 `Answer:/Solution:` 且会按小节重置题号的 `_Sol.docx` 模块（如 `Workbook`、`Lesson Worksheets`），必须以 `_Sol.docx` 作为权威单列解析源（杜绝双栏漏拆、漏共用导语与跨节答案拼接错乱）**；通过 `docx_to_pdf.py`（按模块 Word COM 矢量导出，内置超重矢量文档 `<w:body>` XML 分块导出兜底 `export_docx_chunked_word_com`）+ `docx_extract.py`（MTEF v5/v3 + OMML 三引擎公式解码 + `<wp:extent>` 排版尺寸采集）产出结构化草稿，并额外无损提取 Word 内嵌 `.bmp/.tif/.webp` 位图（转 PNG 存入 `raw_media/`）；解析前必须先做排版预处理（移除行首空 `[[DRAWING]]`、前置浮动图后置防 0 题文档、双栏题拆分、`A\t` 漏点补全、非吞噬多列选项拆分），处理小节重置题号与 `Exam Pack` `(sub_code, qnum)` 1-to-1 配对，剔除 `Useful Tools / Key Concepts / Calculator Programs` 假题、`Refer to HKDSE/HKCEE` 页眉横幅与 `Wrong Answer Feedback` 泄露；复用 `scripts/weixue_builder.py` 的 `clean_pua_chars()`、`escape_hkd_currency_safe()`、`strip_leaked_exam_headers()` 与 `sync_book_outputs()`（严禁用朴素 `\b` 货币正则破坏 `$9.3\times 10^{7}$`/`$5(2^{k})+...$`/`$133\frac{1}{3}\%$`，防止 `*...*` 吞并 `$...$`，自动补齐 `\circ ` 空格、公式内下划线 `\underline{\qquad}`、`% -> \%` 与多行 `aligned`）；自动回填 `question_doc`/`answer_doc`/`analysis_doc` 实现核对台单页对照与三向联动。
3. **高清配图、全量矢量目视（题干/选项/解析三类图）、表格去重与拼板门禁**：
   - **全量 AI 目视覆盖（禁止仅看单张抽样图）**：Word 纯矢量题干图（`w:drawing` / `v:group`）经 `scripts/recover_vector_figures.py` 3x 补裁后，**必须拼成全覆盖画廊逐张目视**，对任何截断/串题/混裁坏图走「0–1000 标尺网格纯 AI 读坐标 + 3x 精裁 + 复验画廊」闭环；
   - **选择题矢量选项图（`opt_placeholder=0`）**：严禁保留 `Option A/B/C/D` 占位文本，必须从原卷标尺网格 3x 精裁 `opt_<qid>_<A..D>.png` 同时写入 `opt["text"]` 与 `opt["text_json"]` 并目视复验画廊；
   - **解析矢量图补裁（`skip_no_sol=0`）**：凡答案为 `(The answer is skipped.)` 且 `_Sol.docx` 为纯矢量作图/统计图的题目，必须从 `_Sol` 标尺网格 3x 补裁 `sol_<qid>_sq<sort>.png` 注入 `analysis` 并校准 `_meta.analysis_page`；
   - **严禁 Markdown `| ... |` 管线表格文本（`pipe_table_text=0`） & `unused_figs` 先看后删**：**题干、小问、选项、答案、解析（`content`/`text`/`options`/`answer`/`analysis`）任意字段严禁保留 `| ... |` / `| --- |` 形式的 Markdown 管线表格文本**（Portable Text 无法渲染 Markdown 表格）；凡无法用原生表格表达的表格，**一律使用高清纯图片**（优先原卷 3x 精裁 `tbl_*.png` 或高清表格渲染图）；删除 `unused_figs` 前必须目视确认，防止误删漏挂的原生解析统计图；
   - **图片原位排布（禁止剥离图标记留空行并统一甩尾）**：DOCX 解析清洗必须使用 `keep_img_tags=True` 保留 `[[IMG:...]]`，过滤装饰图后经 `weixue_builder.replace_img_placeholders()` 转为 `[[FIG:local_file]]`（被过滤的装饰图与 `[[DRAWING]]` 独占行自动整行消除、不留空段落），由 `weixue_builder.text_to_pt()` 在原段落/小问位置精确插图；无占位符的兜底图/PDF 图仍按原逻辑追加末尾；
   - 图片节点按原排版 `<wp:extent>` 或 3x 比例写入逻辑 `width`（宽 `84px–440px`、高 `≤ 250px`），兼顾高清像素与正常阅读比例；
   - 解析/合册完毕后**固定执行** `scripts/enhance_figures.py` 高清化修复（**透明底 `RGBA`/`LA`/Palette PNG 必须先白底 `alpha_composite`，严禁直接 `.convert("RGB")` 变黑方块！** PDF 扫描/裁图用默认参数，DOCX 原生位图用 `--target-min-edge 360 --max-scale 2.0 --force`）；并生成高频重复图联系表由 AI 目视剔除卡通头像/感叹号/图钉/QR 框等装饰图标。
4. **先审目录与核对台、14 维硬门禁 + 真实 KaTeX 引擎校验、问题必须主动显式提示，再干跑后入库**：
   - **主动提示与全模块自行校对铁律（严禁静默遗留）**：每次生成结束后，**必须自行对全部模块做逐模块校对**（`scripts/audit_dataset.py` 14 维门禁 + `scripts/check_katex.js` 真实 KaTeX 引擎全量编译 + 核对台/浏览器跨模块真实抽检题干、导语、选项、参考答案、解析、配图 6 要素对齐原页），遇到的**任何异常或未决问题**（`unsplit_2col`、`ans_collisions`、缺图/`cue_no_fig`、`opt_placeholder`、`skip_no_sol`、`pipe_table_plus_vec`、`pua`、`broken_$`、`katex_errors`、原卷缺答案 `NO_SOURCE_ANSWER`、`VECTOR_DRAWING_CHECK`、黑图/`dark_figs`、装饰图标、跨页重复裁图、`Wrong Answer Feedback` 泄露、多选比例异常等），**必须在当次汇报中主动显式列出数量、受影响 ID/模块、根因与处理状态**，坚决反对藏着掖着等用户截图发现！
   - 全新章节版本入库前必须先向用户输出「学科 + 完整章节目录」确认（顶层版本名已含册次时，下级章节严禁再重复 `1A`/`1B`/`2B`/`_E`/`_S_E` 或套娃目录名）；
   - 必须在 `review-app` 三栏联动核对台（`http://127.0.0.1:5501/`）与 `scripts/audit_dataset.py` 全量硬门禁（`gaps=0`、`stubs=0`、`bad_markers=0`、`empty_sq=0`、`missing_files=0`、`unused_figs=0`、`dark_figs=0`、`waf_leaks=0`、`bare_pct_latex=0`、`unsplit_2col=0`、`ans_collisions=0`、`opt_placeholder=0`、`skip_no_sol=0`、`pipe_table_text=0`、`pua=0`、`broken_$=0`、`em_$=0`、`pipe_latex=0`、`hdr_leaks=0`、`flat_stem_leaf=0`、`katex_errors=0`、`mcp_import` 数量一致）通过后，**停止并向用户汇报等待确认**；**严禁自行跑上线**，必须等用户明确声明「可以上线」后，才先不带 `--execute` 干跑 `scripts/sync_to_online.py` 核对计划，再执行 `--execute` 正式写入线上 MCP 并确认 `online == local, missing_map == 0`。
5. **已入库线上 ID 反绑本地缓存与审查快速定位修正闭环**：
   - **入库即反绑**：每次 `scripts/sync_to_online.py --execute` 写入线上并校验 `online == local, missing_map == 0` 后，必须自动执行 `weixue_builder.backbind_online_ids()`，将 `sync/online_id_map.json` 与 `sync/online_ids.json` 反绑回本地缓存——向 `full_book_items.json` 及全部子模块/子章节 `items.json` 写入 `_meta.online_id`、`_meta.online_cv_id`、`_meta.online_chapter_id` 与顶层 `online_sync`，并同步更新 `workspaces/manifest.json`（`onlineCount`、`onlineChapterVersionId`、`onlineBoundCount`）；历史已入库目录随时可通过 `python scripts/backbind_online_ids.py --all` 纯本地补绑并经 `--check` 校验 100% 覆盖。
   - **重建防丢绑定**：后续对已入库教材做任何本地修图、改公式或数据重建时，必须通过 `weixue_builder.sync_book_outputs()` 落盘（内置从 `sync/online_id_map.json` 自动回填 `_meta.online_id`），严禁重建覆盖导致本地缓存丢失线上 ID。
   - **按线上 ID 快速定位与定向热修**：用户审查线上题目反馈某 `online_id` 问题时，先用 `python scripts/backbind_online_ids.py --find <online_id>`（或在 `review-app` 首页「输入线上ID快速定位」/书内搜索框/直达链接 `/?doc=<book_id>_full&q=<online_id>`）秒定位对应教材、`local_id` 与原书页码；本地修复验收后，**仍须遵守铁律 0 等用户明确确认上线**，再执行 `python scripts/sync_to_online.py --book <book_id> --subject-id 9 --only-online-ids <id1,id2>` 先干跑后 `--execute` 定向热修单题/指定题。
6. **代码复用与统一步落盘**：复用 `scripts/` 公共工具（`weixue_builder.sync_book_outputs`、`weixue_builder.backbind_online_ids`、`backbind_online_ids.py`、`audit_dataset.py`、`check_katex.js`）与 `books/1A/`、`books/2B_TR/` 参考配方；不将一次性调试脚本留在仓库根目录，临时产物与同步状态统一写入 `workspaces/<book_id>/`。
7. **理科结构题（`structured`）协议规范**：
   - 独立选择题继续用 `single_choice`/`multiple_choice`；凡 DSE/IGCSE 等带 `(a)(b)(i)(ii)` 层级小问或中间共用素材的大题，使用 `type="structured"` 并通过 `ChapterBuilder.add_structured()` 构建（`type_id` 严禁写死，由 `scripts/sync_to_online.py` 按 `code="structured"` 动态查询线上回填）。
   - 支持不计题容器 `question_stem`（最多 2 层嵌套 `(a)(ii)(1)`，`item_key`+`parent_key`/`parent_id`，有标号时 `text` 可空，无标号分组不占层级）与顶层不计题素材 `material`（`item_key`+`material_keys`/`material_item_ids`，须排在引用题前）；两者均**严禁**携带 `relationTags`、`options`、`blanks`、`answer`、`analysis`、`full_score`、`marking_points`（`material` 亦不可带 `label`）。
   - 小问支持 `single_choice`/`multiple_choice`/`fill_blank`/`short_answer`，独立字段传 `label`（≤10 字符、同级不重，不写进题干）、`full_score`（正数，非字符串）、`marking_points`（仅 `short_answer`）；大题级支持 `exercise.attribute.source_question_range`（原卷题号，跨度须与标号一致）与 `instruction_json`/`instruction_text`（可用 `[[QSEQ:range]]`/`[[QSEQ:single]]` 生成 `questionSequence` 占位）。
   - 计题口径统一按 `weixue_builder.count_countable_items()` 排除 `question_stem`/`material`，并经 `audit_dataset.py` 的 `structured_errors=0` 门禁验收。
