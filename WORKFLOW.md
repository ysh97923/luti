# 标准化教材与教师资源录题运行模式（双分支 SOP · 严格执行 `weixue-question-0.1.15`）

本工程采用 **「上游双分支（PDF / DOCX）→ 0.1.15 统一规范契约（`weixue_0115_rules.py` + `weixue_builder.py`）→ 下游 100% 共享（静态审计 + `checks.json` 状态指纹 / 配图增强 / review-app 三栏审核页 / 线上同步）」** 架构，完整规则底座见 [.agents/skills/textbook-entry/references/weixue-0.1.15-rules.md](.agents/skills/textbook-entry/references/weixue-0.1.15-rules.md)。
当用户提出 **「开始录题 `docs/xxx`」** 时，先判断源文档形态（**批处理全程保持 `docs/` 源目录只读**）：
- **PDF 分支**：扫描版 / 纯 PDF 教材或试卷（沿用现有 3x 页面渲染 + AI 视觉读题 + 3x 切图/超分流程）。
- **DOCX 分支**：教师资源 `.docx` 文档包（如 Workbook、Question Bank、Test paper、ExamPack 等，含原题/简答/SolQAS 详解），走 Word COM 矢量导出合卷 + `docx_extract.py` 结构化与三引擎公式直转 LaTeX（MathType MTEF v5 / MTEF v3 / Word OMML）+ 矢量 3x 精裁 + AI 视觉复核。

---

## 一、目录与 Git 边界约定

- **永不入库大文件**：`docs/` 原文档及附件、`workspaces/` 全部渲染页/切图/拼板/中间 JSON、`_archive/`、`node_modules/` 均由 `.gitignore` 忽略。
- **代码与配方可复现**：通用工具沉淀于 `scripts/`（PDF 支线：`render_pdf_3x.py`、`make_grid_pages.py`、`crop_3x_tool.py`；DOCX 支线：`docx_to_pdf.py`、`docx_extract.py`；0.1.15 共享下游：`weixue_0115_rules.py`、`weixue_builder.py`、`enhance_figures.py`、`vision_qa_book.py`、`snap_diagram_crops_exact.py`、`submodel_client.py`、`audit_dataset.py`、`sync_to_online.py`、`delete_online_exercises.py`、`backbind_online_ids.py`），单本资料配方沉淀于 `books/<book_id>/`。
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
  - `_Sol` 文档经 `parse_sol_file_maps()` 分离重复题干、`Answer:` 与 `Solution:`，去除 `Public Exam Reference:` 串行、题尾泄露的 `Inputting and Executing Program / 3D Figures for Exam Questions` 计算器/视频目录附录与评分标记；港币 `$` 统一转义为 `\$`；
  - 读取各模块 `merged_source.pdf` 文本层，自动回填每题精确 `page`、`answer_page`、`analysis_page`；
  - 根据 `<wp:extent>`（按 ~1.35× 换算，宽 `84px–440px`、高 `≤ 250px`；3x 矢量精裁图按 `自然宽 / 2.6`）写入图片节点的 `width` 与 `styles.width`，并将图片 `caption` 一律置空 `""`（严禁填入文件名，`IMAGE_CAPTION_NONEMPTY=0`），兼顾 Retina 锐利度与正常阅读尺寸；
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
- **有子模型 Key 时（`submodel` 模式）**：自动按 `N_keys * 6` 并发完成茎叶图/短除法 3x 矢量精确贴边截图（`snap_diagram_crops_exact.py`）→ 全书 100% 6 宫格视觉巡检 → 0–1000 标尺重裁 → 全宽横条放大精修（`wx=0..1000`）→ 白沟修边/新旧双图防退化门禁 → 替换旧 PNG 归档至 `workspaces/<book_id>/_archived_vqa_old_figs/`（保证 `unused_figs=0`）→ 签发 `workspaces/<book_id>/vision_qa/vision_qa_passed.json`。
- **无子模型 Key 时（自动降级 `main` 主模型模式）**：自动打包全书 100% 配图为 3×2 联系表至 `vision_qa/sheets/`，由主模型逐张 `read_file` 100% 目视，依次完成 `import-main-audit` → `render-rulers` → `apply-main` → 目视复验 `verify_sheets/` → `stamp --mode main` 签章。
- **硬门禁验收**：
```powershell
python scripts/audit_dataset.py --workspace "workspaces/<book_id>" --require-vision-qa
```
强制校验 `DIAGRAM_IN_PT_TABLE=0`、`MARKING_SCHEME_IN_TABLE=0`、`SWALLOWED_PROSE_LATEX=0`、`RAW_LATEX_IN_SPAN=0`、`WRONG_CHOICE_RIGHT_COUNT=0`、`CHOICE_STEM_PLACEMENT=0`、`DUP_IMAGE_IN_FIELD=0`、`IMAGE_CAPTION_NONEMPTY=0`、`STALE_LOCAL_TYPE_ID=0`、`SHORT_ANSWER_EMPTY_CONTENT=0`、`VISION_QA_100PCT=PASS` 与真实 KaTeX 零报错。

### Step D6：核对台抽检与人工上线闸门（严禁擅自入库）
- 核对前置不变量（`dups=0`、`bad_book_code=[]`、`empty_ans=0`、`missing_imgs=0`），在 `review-app` 抽检单页翻页对照、三向联动、粘性头部与逻辑图宽；
- **在此强制停止**：向用户汇报质检结果、章节目录与 `review-app` 核对台链接，**严禁 Agent 自行跑上线**；
- **必须等用户明确声明「可以上线」/「确认入库」后**，再按下方 **Step 6** 先干跑（大目录 200+ 叶子节点首次 `chapter_import_tree` 若异步落库延迟，等待数秒重跑一次干跑即可确认 `leaves`、`qnum_tags`、OSS 上传与 `[Plan]`），确认无误后再 `--execute` 批量入库、回查 `online == local, missing_map == 0`，并自动将线上 ID 反绑回本地 `full_book_items.json` 与各模块 `items.json`。

---

## 三、PDF 分支（教材录题）端到端六步执行流水线（Answer-First 反向定题 + `muse` 视觉质检 + `structured` 重构）

> **教材录题核心方法论（6 册 1A–3B 实战沉淀）**：严禁按教材正文从头正向盲录！必须坚持 **「① 先由官方 `Answers` 页全量定题（一刀切剔除无答案整题与无答案小问）→ ② 再由已定题目反推做题必需的前置素材/例题/表格/配图并按 0.1.15 选型（`structured` vs `short_answer` vs `single_choice`）→ ③ 多线程子模型 `muse-ember-1.1` 双图视觉全量巡检与自愈精修」**。

### Step 1：3 倍高清整页渲染与目录 / 答案页全量索引（Answer-First）
1. 将原 PDF 全部物理页以 3 倍清晰度渲染至 `workspaces/<book_id>/pages_3x/`：
   ```powershell
   python scripts/render_pdf_3x.py --pdf "docs/xxx.pdf" --out "workspaces/<book_id>/pages_3x"
   ```
2. 定位目录页（Table of Contents）与全书全部章节 `Answers` 答案页（扫描件直接看 3x PNG，绝不依赖空白文本层），将每章/每节/题号区间精确物理页码写入 `books/<book_id>/answer_page_index.json`。
3. **100% 答案页视觉建库（`answer_pages_index.json`）**：通过多线程 `muse-ember-1.1`（`.agents/rules/submodel.md`，无 Key 时主模型 `read_file` 兜底）逐页提取 100% 官方 `Answers` 页的全部栏目、题号、小问层级 `(a)/(b)/(i)/(ii)` 与官方标准答案，作为全书定题的唯一真源。

### Step 2：严格按答案页定题 → 反推前置素材、结构题选型与坐标网格
1. **严格按答案页截断（Answer-Page Cutoff）**：
   - 官方 `Answers` 页完全未列出的整题（纯证明题、开放讨论题、无答案涂色/作图题）**直接不录入**（重构存量教材时登记删除并在栏目内连续重排 `qnum`/`seq`）；
   - 多问大题 / 探究栏目（`Discussion Corner`、`Investigation Task`、`Concept Check` 等）**只保留答案页有答案的小问**；被后续有答案小问引用的前置背景、方法示例（如 `Basics Method 1/2`）或前问已证结论，**下沉为 `material` 素材节点**，既不丢失解题条件，也不保留无答案假小问。
2. **由已定题目反推必需素材与配图（Question → Material/Figure）**：
   - 凡题干出现 `Referring to Example X.Y`、`the table above`、`the figure on the right` 或税率/规则表等外部依赖，必须回溯同页/前页补全为 `structured` 的 `material` 节点（挂载 `material_keys`）或 `short_answer` 的顶层 `content`；
   - **版权遮挡留白框红线**：原书 PDF 中出版社因版权遮挡留出的空白框（如 HKDSE 空白绿框）严禁臆造题干，原样保留并在报告中显式披露；
   - **严禁合并占位与单选落位错误**：禁止 `[CC9 #1-3]` 占位符；独立 `single_choice`/`multiple_choice` 的题干与内联图必须写入 `item_list[0].text` 且顶层 `content=[]`（受 `CHOICE_STEM_PLACEMENT=0` 硬门禁保护）；满足 0.1.15 三条件之外的多层级/混排/含中间素材题一律使用 `type="structured"`（`ChapterBuilder.add_structured()`）。
3. **带坐标网格生成**：对所有包含几何图、函数图、数轴、茎叶图、表格、选项图的页面生成 `0..1000` 归一化标尺网格图：
   ```powershell
   python scripts/make_grid_pages.py --pages-dir "workspaces/<book_id>/pages_3x" --out "workspaces/<book_id>/grid_pages" --pages "12,15-20"
   ```
   由 AI 目视读取精确 `bbox_norm = [x1, y1, x2, y2]`（必要时配 `erase_rects` 擦除邻近题号/角标；茎叶图与短除法严禁走表格，一律 3x 精裁纯图）。

### Step 3：3 倍精修切图 + 逻辑图宽限制 + 双图 `muse` 全量视觉巡检与自愈
1. 在 `books/<book_id>/build_chX.py` 中调用 `scripts/crop_3x_tool.py`（`set_source(pdf_path, pages_3x)` + `smart_crop_3x`）与 `scripts/weixue_builder.py`（`ChapterBuilder`），按 3x 比例写入逻辑显示宽度（宽 `84px–440px`、高 `≤ 250px`），并将所有图片节点的 `caption` 一律置空 `""`（严禁填本地文件名导致线上图片下方显示 `*.png` 文件名，`IMAGE_CAPTION_NONEMPTY=0`）。
2. **双图反向视觉全量巡检（原题页 + 答案页）**：对全书已生成的全部题目，使用多线程 `muse-ember-1.1` 将「原题页 3x 图 + 对应答案页 3x 图 + 当前 JSON 摘要」并排比对，100% 扫描 6 类缺陷（无答案整题残留、多余无答案小问、缺失前置素材/例题/表格、缺失几何/统计配图、答案错位/OCR 错键、漏录已印答案题），并经带 KaTeX 静态预校验与 0.1.15 规则校验的自愈循环一次性修清；新补裁配图 100% 生成拼板由主模型 `read_file` 目视验收。

### Step 4：全书汇总 + 配图高清增强 + 100% Vision QA + 静态与 KaTeX 硬门禁
1. 运行 `python books/<book_id>/build_book.py`（内部经 `weixue_builder.sync_book_outputs()` 落盘并 `register_book_manifest(...)` 注册 `workspaces/manifest.json`），确保 `full_book_items.json`、`full_book_mcp_import.json` 与全部每章 `items.json` / `mcp_import.json` 100% 同步且保留既有线上 ID 绑定。
2. **配图高清增强**（透明底先白底 `alpha_composite` 防黑图）：
   ```powershell
   python scripts/enhance_figures.py --workspace "workspaces/<book_id>"
   ```
3. **100% 多模态视觉巡检签章（严禁抽样）**：
   ```powershell
   python scripts/vision_qa_book.py run --book <book_id>
   ```
4. **全量硬门禁与真实 KaTeX 编译校验**：
   ```powershell
   python scripts/audit_dataset.py --workspace "workspaces/<book_id>" --require-vision-qa
   ```
   确认 `gaps=[]`、`stubs=0`、`bad_markers=[]`、`empty_sq=0`、`structured_errors=0`、`choice_stem_placement=0`、`dup_image_in_field=0`、`image_caption_nonempty=0`、`missing_files=0`、`unused_figs=0`、`dark_figs=0`、`VISION_QA_100PCT=PASS`、`katex_errors=0`。

### Step 5：三栏联动核对台预览抽检（浏览器实测 `.katex-error === 0`）
1. 启动前端核对台（`Set-Location review-app; npm run dev`），访问 `http://127.0.0.1:5501/`。
2. 抽检要点：
   - 首页（`/`）卡片题量、配图数与线上状态一致；
   - 左栏支持单页对照翻页与 **题目文档 / 答案文档 / 解析文档** 三向联动；
   - 中栏重点实测：`structured` 素材块与分组层级、`fill_blank` 绿色参考答案条、独立 `single_choice`/`multiple_choice` 题干与内联图可见性、新裁配图 `HTTP 200` 与逻辑图宽、`KaTeX` 零报错。
3. **在此强制停止**：向用户汇报全书质检汇总、显式披露的未决/保留项（如原书版权遮挡空白框）、待删旧 ID 清单（若为存量重建）与 `review-app` 直达抽检链接，**等待用户明确回复「可以上线」**。

### Step 6：线上 MCP 幂等同步、安全清理旧 ID 与 100% 线上守恒回查（必须用户明确授权后执行）
> **硬性红线**：本步骤严禁由 Agent 自动触发！仅当用户在对话中**明确声明可以上线**（如「可以上线」「确认上线」「开始入库」）时，方可运行 `scripts/sync_to_online.py`；如需调用接口删除淘汰旧 ID，须同样获得用户明确授权后再执行 `scripts/delete_online_exercises.py`。

1. **先干跑（Dry-run）核对计划**：
   - 全新教材版本加 `--ensure-catalog`；已有目录不传 `--ensure-catalog`：
   ```powershell
   python scripts/sync_to_online.py --book <book_id> --subject-id 9
   ```
2. **正式执行同步（`--execute`）**：
   ```powershell
   # 存量教材剪枝重建时追加 --allow-extra-online（在删旧 ID 前仍强制 missing_map == 0）
   python scripts/sync_to_online.py --book <book_id> --subject-id 9 --execute [--allow-extra-online]
   ```
   引擎自动完成：
   1. 动态查询 `question_type_list`（`structured` 等全题型绝不写死），校验 `CHECKS_REQUIRED` 新鲜度与目录/标签；
   2. 6 线程并发按 MD5 去重上传新图（7 次退避重试并轮换后缀防 `outcome_unknown`），并在写入前对未改图更新自动复用线上永久 `/production/` OSS 链接（免冗余传图），仅针对真正涉及改图的目标题刷新过期 `/resource_center/temp/` 链接（彻底杜绝 `code=100014`）；所有图片 `caption` 在上传替换阶段强制置空 `""`；
   3. 3 线程温和并发拉取线上全量题目（10 次退避防 `UPSTREAM_TIMEOUT`），按规范化签名（含 `type`/`bt` 业务标题序号/`caption`/`content`/`items`/`blanks`/`mats`）精准跳过未变更题；并发 `update-exercise` 原地编辑自动回传既有 `options[].id`、`blanks[].id` 与 `marking_points[].id`（存量 `structured` 100% 原地更新零 `100025`，原生支持 `short_answer -> structured` 原 ID 就地升级；瞬态失败重试自动轮换 `run_tag`；真正不支持原地切换的题型变化才转新导并登记至 `sync/replaced_old_ids.json`）；
   4. `question_import_submit` 自动经 `_sanitize_import_item()` 清洗满足 `structured` 严格 `additionalProperties: false` 契约（剥离 `plain_text`/`id`/`relationTags`，为单/多选子问补齐 `answer` 选项对象数组与 `blanks[].accepted_answers`）后按批 50 题异步入库；
   5. 零新建时自动走单页 `pagination.total` 极速复核，落盘 `sync/online_id_map.json` 并自动调用 `weixue_builder.backbind_online_ids()` 反绑 `full_book_items.json`、全部子章节 `items.json` 与 `workspaces/manifest.json`（`python scripts/backbind_online_ids.py --check --book <book_id>` 验 `100%`）。
3. **（存量教材剪枝/替换后可选）安全批量删除淘汰旧线上 ID 并核验线上 1-to-1 守恒**：
   - 使用官方后台删除接口 `POST http://dashboard.weixue100.cn/tiku/admin/resource/exercise/delete-exercise`（`Authorization: Bearer <X-Question-Bank-Tiku-Token>`，由 `scripts/delete_online_exercises.py` 自动从 MCP 配置读取，绝不打印 Token）；
   - 先干跑确认与全部有效绑定 ID **零交集**，经用户授权后 `--execute --verify-books` 执行并立即实时回查确认每册 `live == local, missing=0, extra=0`：
   ```powershell
   python scripts/delete_online_exercises.py --ids-file <delete_ids.json> --verify-books 1A,1B,...
   python scripts/delete_online_exercises.py --ids-file <delete_ids.json> --verify-books 1A,1B,... --execute
   ```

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
