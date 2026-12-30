# 标准化教材与教师资源录题运行模式（双分支 SOP · 严格执行 `weixue-question-0.1.15`）

本工程采用 **「上游双分支（PDF / DOCX）→ 0.1.15 统一规范契约（`weixue_0115_rules.py` + `weixue_builder.py`）→ 下游 100% 共享（静态审计 + `checks.json` 状态指纹 / 配图增强 / review-app 三栏审核页 / 线上同步）」** 架构，完整规则底座见 [.agents/skills/textbook-entry/references/weixue-0.1.15-rules.md](.agents/skills/textbook-entry/references/weixue-0.1.15-rules.md)。
当用户提出 **「开始录题 `docs/xxx`」** 时，先判断源文档形态（**批处理全程保持 `docs/` 源目录只读**）：
- **PDF 分支**：扫描版 / 纯 PDF 教材或试卷（沿用现有 3x 页面渲染 + AI 视觉读题 + 3x 切图/超分流程）。
- **DOCX 分支**：教师资源 `.docx` 文档包（如 Workbook、Question Bank、Test paper、ExamPack 等，含原题/简答/SolQAS 详解），走 Word COM 矢量导出合卷 + `docx_extract.py` 结构化与三引擎公式直转 LaTeX（MathType MTEF v5 / MTEF v3 / Word OMML）+ 矢量 3x 精裁 + AI 视觉复核。

---

## 一、目录与 Git 边界约定

- **永不入库大文件**：`docs/` 原文档及附件、`workspaces/` 全部渲染页/切图/拼板/中间 JSON、`_archive/`、`node_modules/` 均由 `.gitignore` 忽略。
- **代码与配方可复现**：通用工具沉淀于 `scripts/`（PDF 支线：`render_pdf_3x.py`、`make_grid_pages.py`、`crop_3x_tool.py`；DOCX 支线：`docx_to_pdf.py`、`docx_extract.py`；0.1.15 共享下游：`weixue_0115_rules.py`、`weixue_builder.py`、`enhance_figures.py`、`vision_qa_book.py`、`snap_diagram_crops_exact.py`、`submodel_client.py`、`audit_dataset.py`、`sync_to_online.py`、`backbind_online_ids.py`），单本资料配方沉淀于 `books/<book_id>/`。
- **关键数据字段契约（两条分支完全一致，严格对齐 0.1.15）**：
  - 每道题的 `_meta` 与 `source` 必须包含：`page`（原题物理 PDF 页码）、`answer_page`（精确答案/详解物理 PDF 页码）、`chapter_answer_pages`（所在章答案/详解页列表）、`page_base`（统一指向 `/workspaces/<book_id>/pages_3x`）、无限深度章节路径 `source.path`（与 `_meta.source_path`）、以及出处定位 `source.loc` / `source.answerLoc`（含 `kind: booklet|appendix|in-slot|derived`，定位不实写 `loc: null` 不猜测）。
  - 公式与格式硬规矩：`latexFormula.displayMode` 一律 `"inline"`（含独立行与多行 `aligned` 块）、题面编号列表逐行分块、语言保真（英文源禁中文解析/译注）、原书无印解析留空禁自编（漏印推导单列 `derived-answers.json`）、`structured` 仅 1 层 `question_stem` 且与 `short_answer` 按三条件严格分工。
  - 交付与同步门禁：`audit_dataset.py` 自动输出 `problems.json` 与 `checks.json` 状态指纹，`sync_to_online.py` 同步前强制校验 `CHECKS_REQUIRED` 指纹新鲜度且 `hardCount == 0`。
  - 已入库同步后的题目，`_meta` 必须反绑线上标识：`online_id`（线上题库主键 ID）、`online_cv_id`（线上章节版本 ID）、`online_chapter_id`（线上叶子章节 ID），并在顶层记录 `online_sync`（同步写入 `full_book_items.json` 及各子模块/子章节 `items.json`）。
  - DOCX 教师资源如含步骤详解（如 `SolQAS`），同步写入 `item_list[*].analysis`（`ChapterBuilder.add(..., analysis=..., analysis_figure=...)`），与 `review-app` 和 `sync_to_online.py` 无缝兼容。
  - 业务标签和序号严格对齐 [08-教材录题与章节标签规范.md](./08-教材录题与章节标签规范.md)。

---

## 二、DOCX 分支完整流水线（Step D1–D6，面向教师资源 `.docx` 文档包）

### Step D1：目录盘点、去重与清单生成（`books/<book_id>/sources.json`）
- 递归扫描 `docs/` 目标目录并严格去重：
  - 已有同名解压目录的 `.zip` 直接忽略（仅解压尚未解压的 `.zip`）；
  - 已有同名 `.docx` 的 `.pdf` 直接忽略（仅保留无 `.docx` 对应的独有 PDF）；
  - 跳过双语重复稿 `_S_B.docx`（当英文 `_S_E.docx` 存在时）、Word 临时锁文件（`~$*` / `.~*`）、目录页（`*_Contents_*`）与教师附录（`*_Appendix*`）；同 MD5 重复 `Answers` 文件只保留一份。
- 生成 `books/<book_id>/sources.json`（标明 `module`、`sub_dir`、`role`: `question`/`answer`/`solution`、`label`、`path`）。

### Step D2：按模块 Word COM 无损导出 + 3x 矢量页图渲染
- 大体量教师资源包**按模块分批**调用 `scripts/docx_to_pdf.py`（避免合并数千页单 PDF），每个模块产出 `workspaces/<book_id>/<mod>/merged_source.pdf`、`page_map.json` 和 `pages_3x/p001.png ...`：
  ```powershell
  python scripts/docx_to_pdf.py --manifest workspaces/<book_id>/<mod>/sources_mod.json
  ```
- 每题记录独立 `_meta.page_base`、`_meta.total_pages` 与三套文档页码区间（`question_doc` / `answer_doc` / `analysis_doc`），直接驱动 `review-app` 左栏**单页精准翻页对照 + 题目/答案/解析三向联动**。

### Step D3：结构化抽取、三引擎公式直转与 `<wp:extent>` 排版尺寸采集
```powershell
python scripts/docx_extract.py --manifest books/<book_id>/sources.json
```
自动完成：
- **三引擎公式直转 LaTeX**：MathType 6 (`MTEF v5`) + Equation Editor 3.0 (`MTEF v3`) + Word 原生 OMML (`m:oMath`) + Symbol 字体符号恢复；
- **KaTeX 语法清洗**：MathType 左大括号方程组自动转 `\begin{cases}...\end{cases}` 块级公式；Word 拆分连续上标 run 自动合并（避免双上标报红）；
- **原始排版尺寸采集**：读取 `<wp:extent>` / VML 尺寸写入 `media_extents`，同时将无损位图提取至 `raw_media/`。

### Step D4：精简章节目录规划、三向页码映射与逻辑配图宽度
- **目录命名规范（入库前必须向用户输出「学科 + 完整章节树」确认）**：
  - 顶层 `chapter_version` 已包含册次与语言（如 `教图 创新数学【教师资源 英文版】 1A`）时，一级与二级章节名**严禁再重复出现 `1A`/`1A01`、`_E`/`_S_E`/`_Main_E` 或压缩包套娃目录**；
  - 采用清晰的二级教学目录结构（如 `01 Workbook` → `12 All-in-one Exam Pack`）与正式英文章节/单元标题，保证每个叶子章节下 `qnum`（`1..N`）与 `seq` 连续唯一。
- **解析与格式规范**（参考 [scripts/parse_1a_tr.py](./scripts/parse_1a_tr.py) 与 `books/1A_WB/`）：
  - `_Sol` 文档经 `parse_sol_file_maps()` 分离重复题干、`Answer:` 与 `Solution:`，去除 `Public Exam Reference:` 串行与评分标记；港币 `$` 统一转义为 `\$`；
  - 读取各模块 `merged_source.pdf` 文本层，自动回填每题精确 `page`、`answer_page`、`analysis_page`；
  - 根据 `<wp:extent>`（按 ~1.35× 换算，宽 `84px–440px`、高 `≤ 250px`；3x 矢量精裁图按 `自然宽 / 2.6`）写入图片节点的 `width` 与 `styles.width`，兼顾 Retina 锐利度与正常阅读尺寸；
  - 含大量 Word 矢量组合图形的模块（如 `Workbook Ch6`）结合 0–1000 网格 + `crop_3x_tool.py` + AI 目视复核精裁；
  - **严禁保留 Markdown `| ... |` 管线表格文本**：题干、小问、选项、答案、解析任意字段均不得保留 `| ... |` / `| --- |` 表格文本，凡无法用原生表格表达的表格一律转为高清纯图片（优先原卷 3x 截图 `tbl_*.png`，兜底高清表格图），由 `audit_dataset.py` `pipe_table_text=0` 硬门禁强制校验；
  - 同步产出 `full_book_items.json` 与 `full_book_mcp_import.json`。

### Step D5：无膨胀高清配图修复 + 强制 100% 多模态视觉全量巡检（双模式自动降级，严禁抽样）
1. **高清增强**：
```powershell
python scripts/enhance_figures.py --workspace "workspaces/<book_id>" --target-min-edge 360 --max-scale 2.0 --force
```
对全部配图执行去白底杂色 + 细墨迹加深 + 柔和锐化修复，仅对真正 `< 360px` 的小图做轻度补足（不将原生印刷图无脑拉大到 `1100px`），体积紧凑且锐利。
2. **【强制必跑】100% 多模态视觉全量巡检（`scripts/vision_qa_book.py`）**：
```powershell
# 自动探测 .agents/submodel.local.jsonc：有 Key 走多 Key 并发 submodel 模式，无 Key 自动降级主模型 100% 全量联系表模式（绝不抽样）
python scripts/vision_qa_book.py run --book <book_id>
```
- **有子模型 Key 时（`submodel` 模式）**：自动按 `N_keys * 6` 并发完成茎叶图/短除法 3x 矢量精确贴边截图（`snap_diagram_crops_exact.py`）→ 全书 100% 6 宫格视觉巡检 → 0–1000 标尺重裁 → 全宽横条放大精修（`wx=0..1000`）→ 白沟修边/新旧双图防退化门禁 → 签发 `workspaces/<book_id>/vision_qa/vision_qa_passed.json`。
- **无子模型 Key 时（自动降级 `main` 主模型模式）**：自动打包全书 100% 配图为 3×2 联系表至 `vision_qa/sheets/`，由主模型逐张 `read_file` 100% 目视，依次完成 `import-main-audit` → `render-rulers` → `apply-main` → 目视复验 `verify_sheets/` → `stamp --mode main` 签章。
- **硬门禁验收**：
```powershell
python scripts/audit_dataset.py --workspace "workspaces/<book_id>" --require-vision-qa
```
强制校验 `DIAGRAM_IN_PT_TABLE=0`、`MARKING_SCHEME_IN_TABLE=0`、`SWALLOWED_PROSE_LATEX=0`、`RAW_LATEX_IN_SPAN=0`、`WRONG_CHOICE_RIGHT_COUNT=0`、`STALE_LOCAL_TYPE_ID=0`、`SHORT_ANSWER_EMPTY_CONTENT=0`、`VISION_QA_100PCT=PASS` 与真实 KaTeX 零报错。

### Step D6：核对台抽检与人工上线闸门（严禁擅自入库）
- 核对前置不变量（`dups=0`、`bad_book_code=[]`、`empty_ans=0`、`missing_imgs=0`），在 `review-app` 抽检单页翻页对照、三向联动、粘性头部与逻辑图宽；
- **在此强制停止**：向用户汇报质检结果、章节目录与 `review-app` 核对台链接，**严禁 Agent 自行跑上线**；
- **必须等用户明确声明「可以上线」/「确认入库」后**，再按下方 **Step 6** 先干跑（大目录 200+ 叶子节点首次 `chapter_import_tree` 若异步落库延迟，等待数秒重跑一次干跑即可确认 `leaves`、`qnum_tags`、OSS 上传与 `[Plan]`），确认无误后再 `--execute` 批量入库、回查 `online == local, missing_map == 0`，并自动将线上 ID 反绑回本地 `full_book_items.json` 与各模块 `items.json`。

---

## 三、PDF 分支端到端六步执行流水线（Step 4–6 与 DOCX 分支完全共享）

### Step 1：3 倍高清整页渲染与目录 / 答案页测绘
1. 将原 PDF 全部物理页以 3 倍清晰度渲染至 `workspaces/<book_id>/pages_3x/`：
   ```powershell
   python scripts/render_pdf_3x.py --pdf "docs/xxx.pdf" --out "workspaces/<book_id>/pages_3x"
   ```
2. 定位目录页（Table of Contents）与各章 `Answers` 答案页（对扫描件必须用图像直接查看原页，不依赖空白 PDF 文本层）。
3. 将每章/每节/题号区间的精确物理页码记录到 `books/<book_id>/answer_page_index.json`。

### Step 2：基于答案反查全量盘点 + 坐标网格叠加
1. **答案反查原则**：先逐页核对答案页列出的所有栏目与题号（`Quick Drill` / `Test Yourself` / `Classwork` / `Concept Check` / `Discussion Corner` / `Consolidation` / `Exercise X.Y` / `Chapter Quiz` / `Revision Exercise` / `Investigation Task`），再反查教材正文逐题对齐题干、选项、图表与公式。
2. **严禁合并占位符**：如 `[CC9 #1-3]`、`[C2 #1-4]`、`solid 25` 等必须按答案页与正文一一拆分成独立题目，小问 `(a)/(b)/(c)...` 按独立 `item_list` 拆分并保证每个 `short_answer` 小问都有对应答案。
3. **带坐标网格生成**：对所有包含几何图、函数图、数轴、表格、列竖式的页面生成 `0..1000` 归一化标尺网格图：
   ```powershell
   python scripts/make_grid_pages.py --pages-dir "workspaces/<book_id>/pages_3x" --out "workspaces/<book_id>/grid_pages" --pages "12,15-20"
   ```
   根据网格图人工读取精确 `bbox_norm = [x1, y1, x2, y2]`（必要时配 `erase_rects` 擦除邻近题号、括号或角标）。

### Step 3：3 倍精修切图 + 严格 Portable Text 生成 + 拼板复核
1. 在 `books/<book_id>/build_chX.py` 中调用 `scripts/crop_3x_tool.py`（`set_source(pdf_path, pages_3x)` + `smart_crop_3x`）与 `scripts/weixue_builder.py`（`ChapterBuilder`）。
2. 每章生成后自动输出前后对照拼板 `workspaces/<book_id>/verify_sheets/verify_chX_*.png`，逐张核对：
   - 控制台 `EDGE_CLIP_RISK` 必须微调边距至清零（或确认无任何字符/图元裁切）；
   - 图文映射 1-to-1 正确，不串行、不漏切、不误切题干文字。

### Step 4：全书汇总 + 配图固定高清化 + 静态质检门禁
1. 运行 `python books/<book_id>/build_book.py`，输出：
   - `workspaces/<book_id>/full_book_items.json`（含 `build_id`、树形 `chapter_tree`、每题 `answer_page`）
   - `workspaces/<book_id>/full_book_mcp_import.json`
   - 调用 `scripts/weixue_builder.py` 的 `register_book_manifest(...)` 自动向 `workspaces/manifest.json` 注册文档卡片（`documents[]`，使 `http://127.0.0.1:5501/` 首页自动多出一个文档入口）与数据集列表。
2. **解析完毕后固定执行配图高清化**（幂等脚本，重复运行自动跳过已带 `weixue_enhanced=v1` 元数据的图片，可内嵌于 `build_book.py` 末尾）：
   ```powershell
   python scripts/enhance_figures.py --workspace "workspaces/<book_id>"
   ```
   脚本自动区分 `diagram`（几何/图表/表格）与 `photo`（连续色调照片），对小图做柔和 Lanczos 超分、对中性白底去光晕（保留彩色网格线/浅色填充）、加深细墨迹并保护 OSS 体积上限。
3. 运行静态质检脚本：
   ```powershell
   python scripts/audit_dataset.py --workspace "workspaces/<book_id>"
   ```
   必须确认所有章节与 `full_book` 全部满足：`gaps=[]`、`stubs=0`、`bad_markers=[]`、`empty_sq=0`、`missing_files=0`、`unused_figs=[]`、`cue_no_fig=[]`。

### Step 5：三栏联动核对台预览抽检
1. 启动前端核对台（`Set-Location review-app; npm run dev`），访问 `http://127.0.0.1:5501/`。
2. 抽检要点：
   - 首页（`/`）已新增该文档入口卡片（封面缩略图、题量、配图数、线上状态）；`docs/` 待录队列默认按目录聚合收起，已录目录自动排除；
   - 左栏支持**单页精准对照与上/下翻页**，并支持 **题目文档 / 答案文档 / 解析文档** 三向联动（点击题干切原题、点击绿色参考答案切答案、点击紫色题目解析切解析）；
   - 中栏题卡头部支持**粘性吸顶**（`0px` 缝隙），图片按逻辑 `width` 正常比例高清渲染，LaTeX 公式、选择题选项及「正式录题效果」「全屏编辑」均显示正常且控制台零报错。

### Step 6：线上 MCP 幂等同步与全量回查（必须用户明确声明「可以上线」后才可执行）
> **硬性红线**：本步骤严禁由 Agent 自动触发！仅当用户在对话中**明确声明可以上线**（如「可以上线」「确认上线」「开始入库」）时，方可运行 `scripts/sync_to_online.py`。

1. 先执行干跑（Dry-run），检查线上章节树/标签状态与更新/新增数量：
   - 若为全新教材版本（需在线建章节版本、导入章节树、补齐题号标签），加 `--ensure-catalog`；
   - 若学科、章节版本、章节树与业务标签**已入库**（无需改动目录），不传 `--ensure-catalog`：
   ```powershell
   python scripts/sync_to_online.py --book <book_id> --subject-id 9
   ```
2. 确认无误后追加 `--execute` 正式写入线上：
   ```powershell
   python scripts/sync_to_online.py --book <book_id> --subject-id 9 --execute
   ```
   脚本自动完成五阶段闭环（统一高速并发引擎，支持 `--book` / `--books` 多册、`--workers 12`、差异跳过与断点续传）：
   1. 动态查询 `question_type_list` 解析线上全题型 `type_id`（绝不写死 `structured`），校验 `CHECKS_REQUIRED` 指纹新鲜度与目录/标签完整性（`online_ids.json` 缺映射时自动实时拉取 `chapter_list`/`tag_tree` 兜底）；
   2. 6 线程并发按文件 MD5 去重上传新/改动本地切图到 OSS，并记录 `item_has_new_img` 防止就地改图被跳过；
   3. 8 线程并发拉取线上已有题目并严格核验 `pagination.total` 完整性，经规范化签名比对自动跳过未变更题目；12 线程并发执行 `update-exercise`（原生支持同题型与 `short_answer -> structured` 原 ID 就地升级，自动 4 线程重试瞬态失败并实时落盘 `sync/sync_checkpoint.json`）；遇到后端 `100025` 跨题型限制时自动转为新导并记录旧 ID 至 `sync/replaced_old_ids.json`；
   4. 其余未入库新题按每批 50 题调用 `question_import_submit` 异步批量导入并轮询结果；
   5. 全量回查线上该版本下题数与映射完整性，输出 `workspaces/<book_id>/sync/online_id_map.json` 并**自动反绑本地缓存**（`weixue_builder.backbind_online_ids()` 写回 `full_book_items.json`、全部子模块/子章节 `items.json` 及 `workspaces/manifest.json`）。

---

## 四、已入库题目 ID 反绑、审查快速定位与定向热修闭环

本闭环用于保障所有已入库题目在用户后续线上审查中，能**秒级定位到对应本地教材、题目缓存与原书页码**，并在修改验收后**精准定向热修**，不污染其他已审题目。

### 1. 纯本地反绑与全量绑定巡检（零线上写入）
- 对新入库教材，`sync_to_online.py --execute` 会在收尾自动完成反绑；
- 对历史已入库教材或重建后需补绑的目录，随时可执行纯本地反绑与巡检（不触发任何线上 MCP 调用）：
  ```powershell
  # 批量反绑所有已同步目录（full_book_items.json + 全部子模块/子章节 items.json + manifest.json）
  python scripts/backbind_online_ids.py --all
  # 或单本补绑
  python scripts/sync_to_online.py --book <book_id> --backbind-only
  # 巡检全部已同步目录是否 100% 反绑
  python scripts/backbind_online_ids.py --check
  ```
- **重建防丢绑定**：后续对已入库教材执行修图、修公式等本地修改时，必须调用 `weixue_builder.sync_book_outputs(ws_dir, raw_full)` 落盘——该方法会自动读取 `sync/online_id_map.json` 回填 `_meta.online_id` / `_meta.online_cv_id` / `_meta.online_chapter_id` 与 `online_sync`，防止重建覆盖导致线上 ID 丢失。

### 2. 用户审查快速定位（两种入口）
- **核对台 UI 定位（`http://127.0.0.1:5501/`）**：
  - **首页全局直达**：在首页顶部「输入线上ID快速定位…」框输入线上 ID 回车，自动跨全部教材匹配并直接跳入该书三栏核对台且定位到该题及原书页码（URL 形态：`/?doc=<book_id>_full&q=<online_id>`）；
  - **书内检索**：在三栏核对台搜索框直接输入 `online_id` 过滤，题卡吸顶头部与底部同步展示 `线上ID: <id>`（浏览器本地缓存即使旧于反绑也会自动合并服务端最新 `online_id`）。
- **命令行 / Agent 秒定位**：
  ```powershell
  python scripts/backbind_online_ids.py --find <online_id_1> [online_id_2 ...]
  ```
  即时输出对应 `book_id`、`local_id`、章节路径、`seq`、原题/答案/解析页码与 `review-app` 直达链接（支持 `--json` 输出）。

### 3. 本地修正与定向线上热修（仍须用户明确确认上线）
1. 按上述定位结果对照原书 3x 页面修改本地配方/配图/公式，经 `sync_book_outputs()` 落盘（自动保留线上 ID 绑定），跑 `audit_dataset.py` + `check_katex.js` 验收；
2. 通知用户在 `http://127.0.0.1:5501/?doc=<book_id>_full&q=<online_id>` 复核修改结果，**停下来等待用户明确确认上线**；
3. 获得用户明确上线指令后，用 `--only-online-ids` 仅定向更新受影响题目（先干跑核对计划，再 `--execute`）：
   ```powershell
   python scripts/sync_to_online.py --book <book_id> --subject-id 9 --only-online-ids <id1,id2>
   python scripts/sync_to_online.py --book <book_id> --subject-id 9 --only-online-ids <id1,id2> --execute
   ```
