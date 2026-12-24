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
2. **PDF 答案反查 / DOCX 结构化防丢字与防错配铁律**：
   - **PDF 分支**：禁止盲信空白 OCR 或盲猜题干；必须先渲染 3x 页面，人工/视觉逐页核对答案页列出的全部题号，按一题一记录、`(a)/(b)` 小问独立拆入 `item_list`，禁止 `[CC9 #1-3]` 类合并占位或 `? (check ...)` 未决标记。
   - **DOCX 分支（强制执行，违者不得进入入库）**：
     - **两阶段解耦执行**：严禁一上来全册串行跑 Word COM 导出；必须先完成「盘点去重与配对体检 → 全量 XML 快速提取（秒级）→ 试解析与章节/缺陷报告确认」，确认目录与口径后再按模块执行 `docx_to_pdf.py`（使用 `--out-dir` 直写模块目录，禁止先写根目录再搬家；每 30–50 份重启 Word COM 且单文件异常隔离重试）。
     - **跨目录全局去重与业务坐标配对**：自动兼容平铺（1A/1B）与 4 大类嵌套（2A/2B/3A/3B）目录；必须按 **`(module, md5, role)` 跨目录全局去重**（防 `... 2/` 解压副本、套娃子目录、多份相同 `Answers` 重复录入）；跳过锁文件、`*_S_B.docx`、`Contents`、`Appendix`、`*_tp_E.docx`（教学计划）与纯提示资料（`Supplementary Learning Kit`）；题/答/解析必须按**规范化业务坐标**配对并强制输出「孤儿题卷/孤儿解析与章节缺口报告」，禁止静默失配。
     - **XML 零吞字与符号/公式归零门禁**：`docx_extract.py` 必须**递归展开** `w:smartTag`、`w:sdt`/`w:sdtContent`、`w:fldSimple`、`w:hyperlink`、`w:ins`，严禁丢字；`Symbol`/`Wingdings` 按字体分表映射（必含 `U+F07E`→`~`/`\sim`、`U+F040`→`≅`/`\cong`、`U+F0B7`、`U+F0D7`、`U+F0AB` 及圆圈数字/勾选框），最终产物 **PUA 私有区乱码（`U+E000–U+F8FF`）必须为 `0`**，且不得残留 `[[CHECK]]`/`[[EQ_CHECK]]`/`[formula]`。
     - **混排图与矢量图不得静默丢弃**：必须区分页眉装饰框（`DECORATIVE`，直接过滤）与真实题图——含底图+文本框的**混排图（`HYBRID_FIG`）**及几何**矢量图（`VECTOR_FIG`）**严禁仅标 `VECTOR_DRAWING_CHECK` 就算完，必须走 PDF 矢量页 + 3x 精裁 + **AI 目视复核**补齐配图。
     - **多章共享答案作用域拆分**：多章/多单元且题号重启的共享答案文档（如 `WB_*_Answers_E`、`BridgingExercise*_Answers_E`）严禁扁平 `dict[int, str]` 解析，必须按章节标题分作用域并拆分同行 Tab 横排多题；清洗时剥离 `\underline{...}` 与评分点（`1M`/`1A`），严禁大面积退化为 `See solution.`/`Refer to source document.` 兜底。
3. **高清配图、逻辑显示宽度与拼板门禁**：
   - PDF/Word 矢量组合图经 `scripts/make_grid_pages.py` 标尺网格定位、`scripts/crop_3x_tool.py` 3x 精修并人工/AI 目视复验（无 `EDGE_CLIP_RISK`、无邻题文字串入、图文 1-to-1 对应）；
   - 图片节点按原排版 `<wp:extent>` 或 3x 比例写入逻辑 `width`（宽 `84px–440px`、高 `≤ 250px`），兼顾高清像素与正常阅读比例；
   - 解析/合册完毕后**固定执行** `scripts/enhance_figures.py` 高清化修复（PDF 扫描/裁图用默认参数，DOCX 原生位图用 `--target-min-edge 360 --max-scale 2.0 --force` 避免无脑放大膨胀）。
4. **先审目录与核对台，再干跑后入库**：
   - 全新章节版本入库前必须先向用户输出「学科 + 完整章节目录 + 新增/异常模块处置口径（如 `Teacher’s Example` 是否录入）」确认（顶层版本名已含册次时，下级章节严禁再重复 `1A`/`2B`/`_E`/`_S_E` 或套娃目录名）；
   - 必须在 `review-app` 三栏联动核对台（`http://127.0.0.1:5501/`）与静态校验（含 DOCX 专属门禁：PUA=0、公式占位=0、KaTeX 语法错误=0、重复题干=0、真实缺图清零）通过后，先不带 `--execute` 干跑 `scripts/sync_to_online.py` 核对计划，再执行 `--execute` 正式写入线上 MCP 并确认 `online == local, missing_map == 0`。
5. **配置驱动与代码复用（禁止临时脚本堆积）**：复用 `scripts/` 通用工具与配置驱动解析器，每册差异沉淀为 `books/<book_id>/` 配置；严禁每册整份复制粘贴 `parse_xx_tr.py`，严禁将一次性 `_tmp_*.py` 调试脚本留在仓库根目录或 `workspaces/` 根目录，临时产物与同步状态统一写入 `workspaces/<book_id>/`。
