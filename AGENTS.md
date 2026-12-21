---
summary: Project rules, directory layout, and zero-context textbook question-entry invariants for this workspace.
---

# 威学题库录题工程工作区规范

本仓库用于将 `docs/` 下的教材/试卷 PDF（扫描件或电子版）通过标准化流水线解析、3 倍精修切图、核对台验收并幂等同步至威学线上题库。

## 一、核心目录约定
- **受 Git 追踪**：`AGENTS.md`、`.agents/skills/`、`.agents/mcp/weixue-textbook-entry.example.json`、`08-教材录题与章节标签规范.md`、`README.md`、`WORKFLOW.md`、`scripts/`、`books/<book_id>/`、`review-app/`
- **Git 忽略（严禁提交到版本库）**：`docs/`（原文档及附件）、`workspaces/`（`pages_3x/`、`grid_pages/`、`figures/`、`verify_sheets/`、生成 JSON、`sync/` 同步缓存）、`.agents/mcp/weixue-textbook-entry.json`（含本地鉴权 Token）、`_archive/`、`node_modules/`

## 二、录题铁律（任何新对话必须遵守）
1. **激活工作流技能**：收到「开始录题 `docs/...`」「重建某书/某章」「精修切图」或「同步线上」等请求时，**必须先读取** [.agents/skills/textbook-entry/SKILL.md](.agents/skills/textbook-entry/SKILL.md) 与 [08-教材录题与章节标签规范.md](08-教材录题与章节标签规范.md)。
2. **答案反查与零占位**：许多香港教材 PDF 无可用文本层，禁止盲信空白 OCR 或盲猜题干；必须先渲染 3x 页面，人工/视觉逐页核对答案页列出的全部题号，按一题一记录、`(a)/(b)` 小问独立拆入 `item_list`，禁止 `[CC9 #1-3]` 类合并占位或 `? (check ...)` 未决标记。
3. **3 倍精修切图、高清化与拼板门禁**：所有配图必须经 `scripts/make_grid_pages.py` 标尺网格定位，调用 `scripts/crop_3x_tool.py` 生成 3x 精修图，并人工逐页检查 `verify_*.png`（无 `EDGE_CLIP_RISK`、无邻题文字串入、图文 1-to-1 对应）；解析/合册完毕后**固定执行** `python scripts/enhance_figures.py --workspace "workspaces/<book_id>"` 对全部配图做幂等高清化增强（自动区分线条/图表与实物照片，保护彩色网格与渐变）。
4. **核对与先审后入库**：必须在 `review-app` 三栏联动核对台（`http://127.0.0.1:5501/`）与 `scripts/audit_dataset.py` 全部通过后，才能使用 `scripts/sync_to_online.py --execute` 写入线上 MCP；运行线上写入前务必先不带 `--execute` 干跑核对计划。
5. **代码复用**：复用 `scripts/` 工具与 `books/1A/` 参考配方；不将一次性调试脚本留在仓库根目录，临时产物与同步状态统一写入 `workspaces/<book_id>/`。
