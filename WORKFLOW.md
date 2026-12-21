# 标准化教材录题运行模式（SOP）

当用户提出 **「开始录题 `docs/xxx`」**（支持首次入库或重构全量覆盖）时，严格按以下 6 个阶段执行。

---

## 一、目录与 Git 边界约定

- **永不入库大文件**：`docs/` 原文档及附件、`workspaces/` 全部渲染页/切图/拼板/中间 JSON、`_archive/`、`node_modules/` 均由 `.gitignore` 忽略。
- **代码与配方可复现**：通用工具沉淀于 `scripts/`，单本教材的章节定义与精修裁切坐标沉淀于 `books/<book_id>/`。
- **关键数据字段契约**：
  - 每道题的 `_meta` 必须包含：`page`（原题物理 PDF 页码）、`answer_page`（精确答案物理 PDF 页码）、`chapter_answer_pages`（所在章答案页列表）、`page_base`（统一指向 `/workspaces/<book_id>/pages_3x`）。
  - 业务标签和序号严格对齐 [08-教材录题与章节标签规范.md](./08-教材录题与章节标签规范.md)。

---

## 二、端到端六步执行流水线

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
   - 首页（`/`）已新增该文档入口卡片（封面缩略图、题量、配图数、线上状态）；点击「进入三栏核对台」跳转至 `/?doc=<book_id>_full`。
   - 右栏「章节」切换正常，左栏「文档」实时同步原题页；
   - 点击中间题干切回原题页，点击绿色「参考答案」切到对应 `answer_page` 答案页；
   - 图片、LaTeX 公式、选择题选项及「正式录题效果」「全屏编辑」均显示正常且控制台零报错。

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
