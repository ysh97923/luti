# Workspaces（录题运行工作区）

本目录用于存放各本教材在解析与校对过程中生成的中间产物与输出文件（按 `<book_id>/` 分子目录组织），包括：

- `pages_3x/`：PDF 3 倍高清渲染页
- `grid_pages/`：0–1000 标尺网格参考图
- `figures/`：精修配图与高清化图像
- `verify_sheets/`：AI 目视复验拼板画廊
- `docx_pdfs/`、`docx_draft/`：DOCX 导出 PDF 与结构化草稿
- `full_book_items.json`、`mcp_import_*.json`、`sync/`：最终题库 JSON 与线上同步状态缓存

> **Git 策略**：工作区产物均可由脚本重新生成且包含大量图片与题库数据，`.gitignore` 已忽略 `workspaces/*`，仅保留本 `README.md` 作为目录占位说明。
