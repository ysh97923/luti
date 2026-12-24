# 标准化教材与教师资源录题运行模式（双分支 SOP：PDF 分支 + DOCX 分支）

本工程采用 **「上游双分支（PDF / DOCX）→ 统一中间契约 → 下游 100% 共享（静态审计 / 配图增强 / review-app 三栏审核页 / 线上同步）」** 架构。
当用户提出 **「开始录题 `docs/xxx`」** 时，先判断源文档形态：
- **PDF 分支**：扫描版 / 纯 PDF 教材或试卷（沿用现有 3x 页面渲染 + AI 视觉读题 + 3x 切图/超分流程）。
- **DOCX 分支**：教师资源 `.docx` 文档包（如 Workbook、Question Bank、Test paper、ExamPack 等，含原题/简答/SolQAS 详解），走 Word COM 矢量导出合卷 + `docx_extract.py` 结构化与三引擎公式直转 LaTeX（MathType MTEF v5 / MTEF v3 / Word OMML）+ 矢量 3x 精裁 + AI 视觉复核。

---

## 一、目录与 Git 边界约定

- **永不入库大文件**：`docs/` 原文档及附件、`workspaces/` 全部渲染页/切图/拼板/中间 JSON、`_archive/`、`node_modules/` 均由 `.gitignore` 忽略。
- **代码与配方可复现**：通用工具沉淀于 `scripts/`（PDF 支线：`render_pdf_3x.py`、`make_grid_pages.py`、`crop_3x_tool.py`；DOCX 支线：`docx_to_pdf.py`、`docx_extract.py`；共享下游：`weixue_builder.py`、`enhance_figures.py`、`audit_dataset.py`、`sync_to_online.py`），单本资料配方沉淀于 `books/<book_id>/`。
- **关键数据字段契约（两条分支完全一致）**：
  - 每道题的 `_meta` 必须包含：`page`（原题物理 PDF 页码）、`answer_page`（精确答案/详解物理 PDF 页码）、`chapter_answer_pages`（所在章答案/详解页列表）、`page_base`（统一指向 `/workspaces/<book_id>/pages_3x`）。
  - DOCX 教师资源如含步骤详解（如 `SolQAS`），同步写入 `item_list[*].analysis`（`ChapterBuilder.add(..., analysis=..., analysis_figure=...)`），与 `review-app` 和 `sync_to_online.py` 无缝兼容。
  - 业务标签和序号严格对齐 [08-教材录题与章节标签规范.md](./08-教材录题与章节标签规范.md)。

---

## 二、DOCX 分支完整流水线（Step D1–D6，面向教师资源 `.docx` 文档包，强制执行）

### Step D1：目录盘点、全局去重、业务坐标配对与体检报告（`books/<book_id>/sources.json`）
- 自动兼容 **平铺模块目录（1A/1B）** 与 **4 大类嵌套目录（2A/2B/3A/3B：`Assessment / Bridging / Exam Preparation / Lesson Preparation and Teaching Resources`）**，执行严格去重与过滤：
  - 已有同名完整解压目录的 `.zip` 直接忽略（仅解压尚未解压或文件数缺失的 `.zip`）；已有同名 `.docx` 的 `.pdf` 直接忽略；
  - **跨目录全局 MD5 去重（强制）**：严禁仅按同目录 `(sub_dir, md5)` 去重，必须按 **`(module, md5, role)` 全局去重**（优先保留路径更短、不含 ` 2` 等重名后缀、且目录语义一致的原件），彻底消除 macOS 解压副本、套娃重复子目录（如 Boosting 夹带 Basic）以及多目录重复 `Answers` 文件；
  - 跳过双语重复稿 `_S_B.docx`（当英文 `_S_E.docx` 存在时）、Word 临时锁文件（`~$*` / `.~*`）、目录页（`*_Contents_*`）、教师附录（`*_Appendix*`）、教学计划（`*_tp_E.docx`）及纯知识点提示资料（`Supplementary Learning Kit`）；遇到新形态模块（如 `Teacher’s Example` `*_te_E.docx`）或章节/层级缺口时，必须列出清单并前置确认录入口径。
- **规范化业务坐标配对（禁止脆弱路径匹配）**：按 `(module, chapter/unit, section, tier)` 配对题/答/解析，强制输出**孤儿题卷 / 孤儿解析 / 章节缺口报告**（杜绝 `BridgingExerciseS2_01_E` vs `BridgingExercise_S2_01_Sol_E`、`WB_*_RevMC_E` vs `WB_*_SolQAS_RevisionTest_E` 等跨目录异名失配）。
- 生成 `books/<book_id>/sources.json` 与轻量 `books/<book_id>/book_config.json`（禁止每册复制整份 `parse_xx_tr.py` 或残留 `_tmp_*.py`）。

### Step D2：两阶段解耦执行 —— 先秒级 XML 体检，再按模块 Word COM 导出 3x 页图
- **阶段一（秒级 XML 试跑与确认）**：先对全册执行 `docx_extract.py` + 试解析 + 静态体检，向用户确认章节目录、配对率与缺图范围后，再启动耗时的 Word COM 转 PDF，避免目录/口径未定型就白渲染数千页图。
- **阶段二（按模块 Word COM 矢量导出 + 3x 渲染）**：
  - 按模块调用 `scripts/docx_to_pdf.py` 并通过 `--out-dir` 直接输出至 `workspaces/<book_id>/<mod>/`（严禁先写根目录再 `shutil.move`）；
  - 每转换 30–50 份重启一次 `Word.Application` 防内存泄漏/挂死，单文件加异常隔离与重试；
  - 每题记录独立 `_meta.page_base`、`_meta.total_pages` 与三套文档页码区间（`question_doc` / `answer_doc` / `analysis_doc`），驱动 `review-app` 左栏虚拟滚动与三向联动。

### Step D3：零吞字 XML 抽取、全量 PUA 映射、三引擎公式直转与图形三分类
```powershell
python scripts/docx_extract.py --manifest books/<book_id>/sources.json
```
必须满足以下底线不变量：
- **零静默吞字（强制）**：`para_to_text()` 必须**递归展开** `w:smartTag`、`w:sdt`/`w:sdtContent`、`w:fldSimple`、`w:hyperlink`、`w:ins`，杜绝度量单位（如 `56.5 kg`）和答案首项被 `<w:smartTag>` 静默吞掉；
- **Symbol / Wingdings 分表全映射（强制）**：必含 `Symbol` `U+F07E`（`~`/`\sim`）、`U+F040`（`≅`/`\cong`）、`U+F0B7`（`•`）、`U+F0D7`（`·`）、`U+F0AB`（`↔`）、`U+F0BE`、`U+F066` 及 `Wingdings` 圆圈数字/勾选框，最终产物 **`U+E000–U+F8FF` 私有区乱码必须为 `0`**；
- **三引擎公式直转与 KaTeX 清洗**：支持 MathType 6 (`MTEF v5`) + Equation Editor 3.0 (`MTEF v3`) + OMML (`m:oMath`)，原生支持方程组开放左花括号（`\begin{cases}...\end{cases}`）与弧符号模板，合并拆分连续上标；最终严禁残留 `[[CHECK]]` / `[[EQ_CHECK]]` / `[formula]`；
- **原始排版尺寸采集与 `w:drawing` 三分类（禁止静默丢图）**：读取 `<wp:extent>` / VML 尺寸写入 `media_extents`；将 `w:drawing` 明确拆分为 `DECORATIVE`（页眉装饰框，直接过滤）、`HYBRID_FIG`（底图 + 文本框标签混排图）、`VECTOR_FIG`（纯矢量几何图），**严禁把 `HYBRID_FIG` / `VECTOR_FIG` 静默丢弃只留 `VECTOR_DRAWING_CHECK` 标记**。

### Step D4：作用域答案解析、精简章节目录、三向页码映射与矢量图目视精修
- **目录命名规范（入库前必须向用户输出「学科 + 完整章节树 + 特殊模块口径」确认）**：
  - 顶层 `chapter_version` 已包含册次与语言（如 `教图 创新数学【教师资源 英文版】 2B`）时，一级与二级章节名**严禁再重复 `1A`/`2B`/`2B07`、`_E`/`_S_E`/`_Main_E` 或压缩包套娃目录**；
  - 保证每个叶子章节下 `qnum`（`1..N`）与 `seq` 连续唯一。
- **解析与格式铁律**（统一走配置驱动通用解析器）：
  - **多章共享答案作用域拆分（强制）**：单文件覆盖多章/多单元且题号重启的答案文件（如 `WB_*_Answers_E`、`BridgingExercise*_Answers_E`）严禁使用扁平 `dict[int, str]`，必须按章/节标题切分作用域并拆分同行 Tab 横排多题；
  - **答案与解析清洗**：`_Sol` 文档经 `parse_sol_file_maps()` 分离题干、`Answer:` 与 `Solution:`，剥离答案中的 `\underline{...}` 与行尾评分标记（`1M`、`1A`、`1M+1A`），兼容文末自带 `Answers` 的文档（如 Further Practice Boosting / Section Quiz / PrepWS）以及非数字题头（如 `Example X.YT`），港币 `$` 统一转义为 `\$`，严禁大面积退化为 `See solution.` / `Refer to source document.` 兜底；
  - **三向页码与逻辑图宽**：读取模块 `merged_source.pdf` 文本层自动回填精确 `page`/`answer_page`/`analysis_page`；按 `<wp:extent>`（×1.35，宽 `84px–440px`、高 `≤ 250px`；3x 矢量精裁图 `自然宽 / 2.6`）写入 `width` 与 `styles.width`；
  - **混排图 / 矢量图必须走 PDF 3x 精裁 + AI 目视复核**：所有真实 `HYBRID_FIG` / `VECTOR_FIG` 必须经 0–1000 网格 + `crop_3x_tool.py` + `read_file` 纯 AI 目视复验补齐后方可入库；
  - 同步产出 `full_book_items.json` 与 `full_book_mcp_import.json`。

### Step D5：无膨胀高清配图修复
```powershell
python scripts/enhance_figures.py --workspace "workspaces/<book_id>" --target-min-edge 360 --max-scale 2.0 --force
```
对全部配图执行去白底杂色 + 细墨迹加深 + 柔和锐化修复，仅对真正 `< 360px` 的小图做轻度补足（不将原生印刷图无脑拉大到 `1100px`），体积紧凑且锐利。

### Step D6：DOCX 强制质检门禁、核对台抽检与线上幂等入库
- **入库前置门禁（全部达标才允许预览与同步）**：
  - `len(items) == len(mcp_list)`、`dups == 0`、`bad_book_code == []`、`empty_ans == 0`、`missing_imgs == 0`、跨文件重复题干 `== 0`；
  - PUA 私有区乱码 `== 0`、`[[CHECK]]`/`[[EQ_CHECK]]`/`[formula]` `== 0`、未闭合/未转义货币 `$` 与双上标错误 `== 0`；
  - 未修复真实 `HYBRID_FIG`/`VECTOR_FIG` 缺图 `== 0`、孤儿配对失配 `== 0`、兜底答案逐项核实并报告占比。
- 在 `review-app` 抽检虚拟列表滚动、三向联动、粘性头部与逻辑图宽；
- 按下方 **Step 6** 先执行 `--ensure-catalog` 干跑（大目录 200+ 叶子节点首次 `chapter_import_tree` 若异步落库延迟，等待数秒重跑一次干跑即可确认 `leaves`、`qnum_tags`、OSS 上传与 `[Plan]`），确认无误后再 `--execute` 批量入库并回查 `online == local, missing_map == 0`。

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
   - 左栏支持**虚拟列表连续上下滚动 + 按需懒加载**（视口仅挂载 3–5 页），并支持 **题目文档 / 答案文档 / 解析文档** 三向联动（点击题干切原题、点击绿色参考答案切答案、点击紫色题目解析切解析）；
   - 中栏题卡头部支持**粘性吸顶**（`0px` 缝隙），图片按逻辑 `width` 正常比例高清渲染，LaTeX 公式、选择题选项及「正式录题效果」「全屏编辑」均显示正常且控制台零报错。

### Step 6：线上 MCP 幂等同步与全量回查
1. 先执行只读试跑（Dry-run），检查线上章节树/标签状态与更新/新增数量：
   - 若为全新教材版本（需在线建章节版本、导入章节树、补齐题号标签），加 `--ensure-catalog`；
   - 若学科、章节版本、章节树与业务标签**已入库**（无需改动目录），不传 `--ensure-catalog`：
   ```powershell
   python scripts/sync_to_online.py --book <book_id> --subject-id 9
   ```
2. 确认无误后追加 `--execute` 正式写入线上：
   ```powershell
   python scripts/sync_to_online.py --book <book_id> --subject-id 9 --execute
   ```
   脚本自动完成四阶段闭环：
   1. 按文件 MD5 去重上传全部本地切图到 OSS；
   2. 拉取线上已有同版本题目，按同章节+序号**同题型 1-to-1 更新**（调用 `admin/resource/exercise/update-exercise`；若遇重构跨题型变化，自动同题型重映射到新增槽位避免 `100025` 错误）；
   3. 其余未入库新题按每批 50 题调用 `question_import_submit` 异步批量导入并轮询结果；
   4. 全量回查线上该版本下题数、76+ 叶子章节数量、查重与图片 `https://` 状态，输出映射至 `workspaces/<book_id>/sync/online_id_map.json`。
