# Books（单本教材解析配方目录）

本目录用于存放各本教材/试卷的独立解析配方与配置文件（按 `<book_id>/` 分子目录组织），例如：

```text
books/
└── <book_id>/
    ├── sources.json           # DOCX 分支：源文件清单与模块映射
    ├── CATALOG.md             # 章节目录核对表
    ├── run_export.py          # 模块导出入口
    ├── build_book.py          # PDF 分支：全书汇总构建脚本
    ├── build_ch*.py           # PDF 分支：分章节构建脚本
    └── answer_page_index.json # PDF 分支：答案页索引
```

> **Git 策略**：为避免将具体教材的题目文本与一次性修补脚本提交到远程仓库，`.gitignore` 已忽略 `books/*`，仅保留本 `README.md` 作为目录占位说明。本地目录中的文件不会被删除。
