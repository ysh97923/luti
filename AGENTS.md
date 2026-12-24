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
   - **DOCX 分支（XML 优先 · 仅必要文件做 PDF 转码）**：自动跳过已有解压目录的 `.zip`、已有同名 `.docx` 的 `.pdf`、双语重复稿 `_S_B.docx`、临时锁文件与 `Contents`/`Appendix` 非习题文件；默认走 `docx_extract.py`（直接读 XML + MTEF v5/v3 + OMML 三引擎公式解码 + `word/media/` 原图 + `<wp:extent>` 排版尺寸，**不预先批量转 PDF**）；**仅对含 Word 矢量组合图形需 3x 精裁的必要文件**运行 `docx_to_pdf.py --only-drawings / --only-keys`，其余文件由 `review-app` 通过 `/api/docx-preview`（`render_single_docx.py`）按需单份懒渲染缓存并支持三向联动与虚拟滚动。
3. **高清配图、逻辑显示宽度与拼板门禁**：
   - PDF/Word 矢量组合图经 `scripts/make_grid_pages.py` 标尺网格定位、`scripts/crop_3x_tool.py` 3x 精修并人工目视复验（无 `EDGE_CLIP_RISK`、无邻题文字串入、图文 1-to-1 对应）；
   - 图片节点按原排版 `<wp:extent>` 或 3x 比例写入逻辑 `width`（宽 `84px–440px`、高 `≤ 250px`），兼顾高清像素与正常阅读比例；
   - 解析/合册完毕后**固定执行** `scripts/enhance_figures.py` 高清化修复（PDF 扫描/裁图用默认参数，DOCX 原生位图用 `--target-min-edge 360 --max-scale 2.0 --force` 避免无脑放大膨胀）。
4. **先审目录与核对台，再干跑后入库**：
   - 全新章节版本入库前必须先向用户输出「学科 + 完整章节目录」确认（顶层版本名已含册次时，下级章节严禁再重复 `1A`/`_E`/`_S_E` 或套娃目录名）；
   - 必须在 `review-app` 三栏联动核对台（`http://127.0.0.1:5501/`）与静态校验通过后，先不带 `--execute` 干跑 `scripts/sync_to_online.py` 核对计划，再执行 `--execute` 正式写入线上 MCP 并确认 `online == local, missing_map == 0`。
5. **代码复用**：复用 `scripts/` 工具与 `books/1A/`、`books/1A_TR/` 参考配方；不将一次性调试脚本留在仓库根目录，临时产物与同步状态统一写入 `workspaces/<book_id>/`。
