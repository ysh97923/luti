---
name: textbook-entry
description: >-
  End-to-end textbook & exam paper question-entry pipeline for Weixue Question Bank in this repo.
  Activate whenever the user asks to start recording/importing a document (e.g. "开始录题 docs/xxx"),
  rebuild chapters, refine 3x figure crops, repair bad figure crops via pure-AI visual inspection,
  preview in review-app, or sync questions to online MCP.
  Designed so a fresh agent with zero prior conversation context can execute the entire pipeline independently.
---

# Textbook & Paper Entry Playbook (Zero-Context Agent SOP)

Follow this playbook sequentially whenever the user asks to record or rebuild any document in `docs/`. Do **not** skip visual verification gates or improvise ad-hoc JSON schemas.

## Before You Start

1. Read [08-教材录题与章节标签规范.md](../../../08-教材录题与章节标签规范.md) for the mandatory business-tag & chapter hierarchy rules (two-digit zero-padded sequence codes `01`, `01.01`, question `seq = "01".."99"`).
2. Choose the right upstream branch before extracting (both branches converge into the exact same downstream contract: `books/<book_id>/` -> `weixue_builder.py` -> `enhance_figures.py` -> `review-app` -> `sync_to_online.py`):
   - **PDF Branch** (scanned / native PDF books or exam papers): follow Step 1–7 below; reference `books/1A/build_book.py`.
   - **DOCX Branch** (teacher resource `.docx` packs such as Workbook, Question Bank, Lesson Worksheets, Further Practice, Test Paper, Exam, Bridging, All-in-one Exam Pack): follow the **DOCX Upstream Branch (Step D1–D6)** below, then merge into Step 5–7; reference `books/1A_TR/sources.json`, `scripts/parse_1a_tr.py`, and `books/1A_WB/`.
3. For detailed MCP tool signatures, online IDs (`subject_id=9`, `group_id=60`, `tag_parent_id=2138`), `update-exercise` constraints, and Portable Text node rules, read [references/mcp-and-schema-guide.md](./references/mcp-and-schema-guide.md) BEFORE building online payloads or running `sync_to_online.py`.

---

## DOCX Upstream Branch (For `.docx` Teacher Resource Packs, Step D1–D6)

Use this branch whenever the source under `docs/` consists of `.docx` teacher resource packs. **All rules below are MANDATORY invariants — never skip them or fall back to ad-hoc per-book copy-paste scripts.**

### Step D1: Inventory, Global Cross-Dir Dedup, Business-Key Pairing & Health Report
- Support BOTH legacy flat module folders (`1A`/`1B`) AND 4-umbrella nested folders (`2A`/`2B`/`3A`/`3B`: `Assessment Resources`, `Bridging Resources`, `Exam Preparation Resources`, `Lesson Preparation and Teaching Resources`).
- Apply strict deduplication & non-question filtering rules:
  - **`.zip` archives**: ignore if a same-name extracted directory exists with matching `.docx` count; unzip ONLY unextracted or incomplete archives.
  - **`.pdf` files**: ignore if a same-name `.docx` exists; keep only unique PDFs without a `.docx` counterpart.
  - **Cross-directory global MD5 dedup (CRITICAL)**: NEVER deduplicate by `(sub_dir, md5)` alone! Always deduplicate globally by **`(module, md5, role)`** (preferring shorter paths without duplicate suffixes like `... 2/` and matching parent folder semantics) to eliminate macOS duplicate unzip folders, nested duplicate subfolders (e.g. Boosting containing Basic), and multi-folder copies of shared `Answers` files (e.g. `WB_*_Answers_E.docx` repeated in every chapter dir).
  - **Non-question / redundant files**: skip Word temp locks (`~$*`, `.~*`), bilingual `_S_B.docx` when `_S_E.docx` exists, Table of Contents (`*_Contents_*`), teacher appendices (`*_Appendix*`), teaching plans (`*_tp_E.docx`), and study-tip-only kits (`Supplementary Learning Kit` — `*_SuppKit_E.docx`, which contain only tips + hints without full stems/answers).
  - **New module & gap confirmation gate**: whenever a pack introduces new modules (e.g., `Teacher’s Example` `*_te_E.docx`) or has missing chapters/sections/tiers (e.g., missing Ch10 Boosting or skipped section numbers), list them explicitly and confirm inclusion/exclusion with the user before full build.
- **Business-Coordinate Pairing (NO fragile path/filename matching)**:
  - NEVER pair question/answer/solution docs using raw `sub_dir` + naive stem string equality (fails on `BridgingExerciseS2_01_E` vs `BridgingExercise_S2_01_Sol_E` across separate folders, and `WB_*_RevMC_E` vs `WB_*_SolQAS_RevisionTest_E`).
  - Pair by normalized business coordinates `(module, chapter_or_unit, section, tier)` and output a mandatory **Orphan Question / Orphan Solution / Missing Chapter Gap Report** before extraction.
- Write `books/<book_id>/sources.json` and per-book lightweight `books/<book_id>/book_config.json` (NEVER copy-paste an entire `parse_xx_tr.py` or leave `_tmp_*.py` in `workspaces/`).

### Step D2: Two-Stage Decoupled Execution — Fast XML Extraction FIRST, Per-Module Word COM PDF SECOND
- **Stage 1 (Fast XML-first audit — seconds, NOT hours)**: Run `scripts/docx_extract.py` FIRST on the full pack, run trial structured parsing + static audit, and confirm the catalog tree, item counts, pairing coverage, and figure-repair scope with the user **BEFORE** burning time on bulk Word COM PDF conversion!
- **Stage 2 (Per-module Word COM -> Vector PDF -> 3x Pages)**:
  - Run `scripts/docx_to_pdf.py` **per module** directly into `workspaces/<book_id>/<mod>/` via `--out-dir` (NEVER write to workspace root and `shutil.move`).
  - For batches of 30–50+ `.docx` files, periodically restart `Word.Application` to prevent COM memory leaks/hangs, and wrap per-file exports in isolated `try/catch` + retry so one corrupted file never kills the batch.
  - Each item records `_meta.page_base = "/workspaces/<book_id>/<mod>/pages_3x"`, `_meta.total_pages`, and exact document ranges (`question_doc`, `answer_doc`, `analysis_doc`, each `{label, start_page, end_page}`), powering `review-app`'s virtualized vertical scroll + lazy loading + 3-way linkage.

### Step D3: Zero-Drop XML Extraction, Full Symbol/PUA Recovery, 3-Engine Formula Decode & Drawing Classification
```powershell
python scripts/docx_extract.py --manifest books/<book_id>/sources.json
```
Mandatory extractor invariants:
- **Zero Silent Text Drop (CRITICAL)**: `para_to_text()` MUST recursively traverse wrapper containers (`w:smartTag`, `w:sdt`/`w:sdtContent`, `w:fldSimple`, `w:hyperlink`, `w:ins`). Never iterate only direct `w:r` children — Word frequently wraps quantities/units (e.g., `56.5 kg`, `0.5 kg`) and leading algebraic terms inside `<w:smartTag>`.
- **Full Font-Aware PUA Symbol Mapping (CRITICAL)**: Map `Symbol` and `Wingdings` PUA characters separately by font name — MUST cover `Symbol` `U+F07E` (`~` / `\sim`), `U+F040` (`≅` / `\cong`), `U+F0B7` (`•`), `U+F0D7` (`·`), `U+F0AB` (`↔`), `U+F0BE` (`—`), `U+F066` (`φ`), plus `Wingdings` circled digits (`U+F081–U+F08E`) and checkmarks (`U+F0FE`/`U+F0FC`). Residual PUA characters (`U+E000–U+F8FF`) in final output MUST be `0`.
- **3-Engine Formula-to-LaTeX**: MathType 6 (`MTEF v5`) + Equation Editor 3.0 (`MTEF v3`) + Word native OMML (`m:oMath`), including native handling of open left-brace `PILE` systems (`\begin{cases}...\end{cases}`) and arc templates (`\overset{\frown}{AB}` / `\widehat{AB}`), plus split superscript merging (`^{15} ^{–} ^{2}` -> `^{15-2}`).
- **Original Display Dimensions**: Capture `<wp:extent cx cy>` (and VML fallback) into `media_extents` (`[w_css, h_css]`) alongside extracted lossless PNGs in `raw_media/`.
- **3-Way `w:drawing` Classification (NO silent figure dropping)**:
  - `DECORATIVE`: page banners/headers (`Ongoing Assessment Kit`, `BRAVO Teaching Kit`, etc.) -> strip cleanly so they don't pollute `VECTOR_DRAWING_CHECK`.
  - `HYBRID_FIG`: `w:drawing` containing BOTH `a:blip` (bitmap) AND `w:txbxContent` (floating labels like vertices/angles) -> NEVER silently discard! Flag explicitly for PDF 3x crop + AI visual verification.
  - `VECTOR_FIG`: pure Word vector shapes with geometry/axis/label textboxes -> NEVER leave as empty `VECTOR_DRAWING_CHECK` in final output; MUST be cropped from the module's vector PDF 3x pages and visually verified via Step 4 before sync.

### Step D4: Scoped Answer Parsing, Clean Catalog Hierarchy, 3-Way Page Linkage & Logical Image Widths
- **Catalog Naming Gate (MUST confirm Subject + Chapter Tree with user before online sync)**:
  - Once the top-level `chapter_version` carries the book code & language (e.g., `教图 创新数学【教师资源 英文版】 2B`), **NEVER repeat `1A`/`1B`/`2B`, `2B07`, `_E`, `_S_E`, `_Main_E`, or nested zip folder paths** in Level-1/Level-2 chapter names.
  - Use clean publication-grade English titles (2-level tree), max leaf length ≤ 60 chars, and guarantee continuous unique `qnum` (`1..N`) and `seq` (`01..N`) inside every `(chapter_name, section_name)` leaf.
- **Parsing & Formatting Invariants** (use unified config-driven parser, NOT per-book copy-paste):
  - **Scoped Multi-Chapter Answer Parser (CRITICAL)**: Shared answer files covering multiple chapters/units where question numbers restart at `1.` (e.g. `WB_*_Answers_E.docx`, `BridgingExercise*_Answers_E.docx`) MUST be parsed with chapter/section scoping AND horizontal tab-separated multi-question splitting (`1. ... \t 2. ... \t 3. ...`). NEVER dump them into a flat `dict[int, str]`.
  - **Answer & Solution Cleaning**: Separate `_Sol` docs via `parse_sol_file_maps()`, strip `\underline{...}` wrappers and marking-scheme annotations (`1M`, `1A`, `1M + 1A`) from clean answers, handle inline trailing `Answers` (e.g. Further Practice Boosting, Section Quiz, PrepWS), escape HKD currency `$` (`\$1250`, `\$x and \$y`), and support non-numeric headings like `Example X.YT (Basic/Boosting)` when `Teacher’s Example` is included.
  - **No Lazy Fallback Answers**: Never allow real answers to degrade silently into `See solution.` or `Refer to source document.`; audit and report every single fallback item.
  - **3-Way Page Mapping & Logical Image Widths**: Auto-map exact `page`, `answer_page`, and `analysis_page` via module `merged_source.pdf` text layer; write logical CSS display width (`width` & `styles.width`: `<wp:extent> × 1.35` clamped to `84px–440px`, height `≤ 250px`; 3x vector crops `natural_width / 2.6`).
  - **Mandatory Pure-AI Visual Repair for Vector/Hybrid Figures**: Every `HYBRID_FIG` and `VECTOR_FIG` MUST be cropped from vector PDF 3x pages via `make_grid_pages.py` + `crop_3x_tool.py` and visually verified with `read_file` following **Step 4** below.
  - Output BOTH `workspaces/<book_id>/full_book_items.json` AND `workspaces/<book_id>/full_book_mcp_import.json`.

### Step D5: Non-Bloated HD Figure Repair (Mandatory)
- For DOCX native bitmaps, run HD repair WITHOUT blindly upscaling print-DPI diagrams to `1100px`:
  ```powershell
  python scripts/enhance_figures.py --workspace "workspaces/<book_id>" --target-min-edge 360 --max-scale 2.0 --force
  ```
  Performs chroma-aware white-paper cleanup, fine-ink darkening, and crisp unsharp repair across all figures while only gently upscaling genuinely tiny `< 360px` crops (keeping OSS payloads compact and sharp).

### Step D6: DOCX Strict Static Quality Gates, Review-App QA & Online Sync
- **Mandatory DOCX Static Gates (ALL must pass before review-app & dry-run)**:
  - Structural: `len(items) == len(mcp_list)`, `dups == 0`, `bad_book_code_in_chapters == []`, `empty_ans == 0`, `missing_imgs == 0`, cross-file/same-leaf duplicate stems `== 0`.
  - Text & Math Integrity: PUA residual characters (`U+E000–U+F8FF`) `== 0`; `[[CHECK]]` / `[[EQ_CHECK]]` / `[formula]` `== 0`; unbalanced `$`, unescaped currency `$`, or KaTeX double-superscript errors `== 0`.
  - Figure & Answer Integrity: unresolved real `HYBRID_FIG` / `VECTOR_FIG` missing-figure items `== 0`; orphan question/solution pairing mismatches `== 0`; fallback answers (`See solution.` / `Refer to source document.`) explicitly audited and minimized.
- Preview in `review-app` (`http://127.0.0.1:5501/?doc=<book_id>_full`): verify virtualized left-pane vertical scroll, 3-way linkage (`题目文档` / `答案文档` / `解析文档`), sticky `.topic-header`, logical figure widths, and KaTeX rendering.
- Run dry-run first: `python scripts/sync_to_online.py --book <book_id> --subject-id 9 --ensure-catalog`.
  - *Note*: On large trees (200+ leaf nodes), `chapter_import_tree` may finish committing ~4–5s asynchronously; if the first `chapter_list` read raises leaf missing right after import, re-run the same dry-run command once to confirm `leaves == expected`, `qnum_tags == max_qnum`, 100% OSS upload, and clean `[Plan]`.
- Execute live sync (`--execute`) and verify final `[Verified] online == local, missing_map == 0` plus `onlineCount` updated in `workspaces/manifest.json`.

---

## Step 1 (PDF Branch): Identify Target Book ID & Render 3x Source Pages

Choose a short `<book_id>` (e.g., `1B`, `2A`, `2B`, `exam_2025`) matching the target file under `docs/`.

1. Render **every physical page** of the PDF at 3x contrast/unsharp refinement into `workspaces/<book_id>/pages_3x/p001.png ...`:
   ```powershell
   python scripts/render_pdf_3x.py --pdf "docs/教图 创新数学【教材 英文版】/教图 创新数学【教材 英文版】 <book_id>.pdf" --out "workspaces/<book_id>/pages_3x"
   ```
2. **Inspect Table of Contents & Answer Pages Visually**:
   - Note: Scanned textbooks in `docs/` often have empty PyMuPDF text layers (`page.get_text()` returns `""`). **Never conclude a page is blank from `get_text()`** — open rendered PNGs with `read_file`!
   - Inspect TOC pages (`p004..p007` typically) to list every chapter and section order.
   - Locate all chapter `Answers` pages at the end of each chapter (and any Stage Tests / Bonus Tests at the end of the book). Record them in `books/<book_id>/answer_page_index.json` and save exact per-(chapter, section, qnum) rules for `_meta.answer_page` and `_meta.chapter_answer_pages`.

---

## Step 2: Answer-First Audit & Coordinate Grid Overlay

1. **Answer-First Inventory**:
   - Visually read every answer page PNG first and enumerate EVERY section (`Quick Drill`, `Test Yourself`, `Classwork`, `Concept Check`, `Discussion Corner`, `Consolidation`, `Exercise X.Y`, `Chapter Quiz`, `Revision Exercise X`, `Investigation Task`) and EVERY question number (`1..N`) and subquestion (`(a)`, `(b)`, ...).
   - Then inspect the textbook question pages visually (using `read_file` on `pages_3x/pXXX.png`, reading small batches of pages in parallel) to extract exact stems, choices, LaTeX (`$...$`), units, and page numbers (`page`).
   - **Strictly forbidden**:
     - Do NOT collapse numbered Concept Check / Consolidation blocks into group stubs like `[CC9 #1-3]`; create 1 item per question.
     - Do NOT leave any `? (check p.XX)` or `TODO` markers.
     - Do NOT merge unrelated parts; when a stem has `(a)/(b)/...`, make sure each part aligns 1-to-1 with `(a)/(b)/...` answers in `ChapterBuilder.add(...)`.
     - Check choice questions carefully for multiple right answers (`(You may select more than 1 answer)` -> `"multiple_choice"`, `correct=[1, 3]`) vs single answer (`"single_choice"`, `correct=1`).
2. **Generate 0–1000 Coordinate Grids for All Figure/Table Pages**:
   - List every physical page that contains geometry diagrams, number lines, tables, bar/column arithmetic graphics, or figure options.
   - Run:
     ```powershell
     python scripts/make_grid_pages.py --pages-dir "workspaces/<book_id>/pages_3x" --out "workspaces/<book_id>/grid_pages" --pages "12,15-20,..."
     ```
   - Visually open each `grid_pXXX.png` to read exact normalized `[x1, y1, x2, y2]` (`0..1000`) coordinates (plus optional `erase_rects` to wipe adjacent question labels like `(a)`/`(b)` or `TSA` badges inside the crop box).

---

## Step 3: Build Chapters, 3x Crop Figures & Visually Verify Sheets

Write modular builders `books/<book_id>/build_ch1.py`, ..., and `books/<book_id>/build_book.py` importing from `scripts/`:

- Call `set_source(PDF_PATH, PAGES_3X)` from `scripts/crop_3x_tool.py` at the top of each builder so `smart_crop_3x` reads the right PDF/pages directory!
- Use `smart_crop_3x(page_num, bbox_norm, out_path, pad=24, erase_rects=...)` -> inspect printed `EDGE_CLIP_RISK` warnings (if `min(ink_margins) < 4`, expand `bbox_norm` slightly and re-run until text/diagram strokes have clean white margin).
  - **CRITICAL Raster-Scan Native Extraction + ONNX Super-Resolution Rule**: PyMuPDF's `page.get_pixmap(matrix=high_scale)` uses **nearest-neighbor** pixel replication when upscaling embedded raster images (producing severe Minecraft stair-stepping). `crop_3x_tool.py` automatically extracts the lossless native embedded image (`doc.extract_image(xref)`), and when `workspaces/_models/realesr-animevideov3_fp32.onnx` (or `scripts/models/...`) + `onnxruntime` are present, runs **4× ONNX Real-ESRGAN** directly on the raw native pixels before sub-pixel Lanczos cropping to target size — producing razor-sharp, vector-like lines and math labels with zero halos/staircases (tagged `weixue_sr=realesr-animevideov3`). Falls back cleanly to pure `Image.Resampling.LANCZOS` if the model file is absent.
- Generate side-by-side verification sheets `workspaces/<book_id>/verify_sheets/verify_chX_*.png` via `make_verification_sheets(...)` and **open every single verification sheet with `read_file`** to verify:
  1. Every figure belongs to the exact right question/subquestion/option (`0` shifted crops).
  2. No cut-off labels, no clipped exponents/minus signs, no stray fragments of neighbor problems.
- Use `ChapterBuilder(..., book_prefix="<book_id>", book_name="<full_book_name>", source_pdf=PDF_PATH, ...)` from `scripts/weixue_builder.py`, passing `update_manifest=False` in individual chapter scripts and setting `answer_page` + `chapter_answer_pages` in `build_book.py`.
- For large books (5+ chapters), you may delegate independent chapter builders to parallel `self` subagents (`invoke_subagent`), reserving final verification and `build_book.py` unification in the main conversation.

---

## Step 4: Figure Visual QA & Pure-AI Visual Repair (配图视觉核对与纯 AI 视觉修复)

**This is a MANDATORY gate. A figure that is visually wrong MUST be found and fixed HERE, before unification/sync — never left for the user to discover via screenshot.**

### 铁律：修复配图只能靠「AI 目视」，不允许脚本判定好坏

- **完全禁止**用脚本（例如自动墨迹检测、文字带识别、`audit_crops.py` 的自动判分）去判定一张配图是否合格、或去自动决定 bbox。历史教训：这类脚本在干净坐标网格上大量误报（把网格线当文字带）、同时漏报严重错位图，结果既浪费时间又漏掉坏图（如整张图裁到页面装饰区）。
- **脚本只做机械劳动**：
  - 渲染 3x 页面 / 生成 0–1000 网格 / 按给定 bbox 裁剪 / 把图拼成总览画廊 —— 这些可以脚本化；
  - **「这张图对不对」和「正确 bbox 是多少」只能由 AI 打开文件用眼睛看**。
- 判定工具只有一个：`read_file` 打开 PNG，AI 直接看。

### 4.1 全量目视核对（逐张，不抽样）

1. 生成每个章节的配图总览画廊（把该章所有 `figures/*.png` 拼成一张大图，每格带文件名），例如 `workspaces/<book_id>/tools/gallery_<part>_*.png`（脚本只负责拼图）。
2. **用 `read_file` 逐张打开原始配图**（`workspaces/<book_id>/<part>/figures/*.png`），对每一张做目视判定。画廊用于快速定位，最终判定必须看原图。
3. 对每张图检查以下 5 类问题（任一类命中即判为坏图）：
   | 问题类型 | 表现 |
   |---|---|
   | 题干文字混入 | 图中出现 `(a) Complete...` / `Find x in the figure` / 选项 `A. 15 sq. units` 等文字 |
   | 图形截断 | 顶点字母、角度数字、坐标轴箭头/标签、负号/指数被切在边缘 |
   | 完全错位 | 裁到页面装饰区、空白处或邻题（典型：bbox 的 y 写错，如把 y≈115 的图写成 y≈640） |
   | 子元素混入 | 混入相邻小题的 `(b)`、栏目名、页码 |
   | 空/残片 | 只剩一条线、一个色块、蓝/红装饰边 |

### 4.2 纯 AI 视觉定位正确 bbox（禁止脚本代劳）

1. 对每张坏图，用 `make_zoom_grid`（或等价网格工具）生成该图所在页的**放大网格**，网格标签必须是页面级 `0..1000` 坐标、步长 10。
2. **AI 目视网格**，从放大图中读出图形的真实外接框 `[x1,y1,x2,y2]`：
   - 包含全部顶点字母、角度数字、坐标轴、标签；
   - 排除题干文字与相邻小题；
   - 边界外留 3–8 个归一化单位余量（禁用文字带修剪时更要留足，否则墨迹贴边被裁）。
3. 若 builder 使用 `PRECISE_BBOX` 之类的覆盖字典，**必须改覆盖字典里的条目**（`C(...)` 里传入的 bbox 会被覆盖，改了不生效）——这是一个高频踩坑点。

### 4.3 修复与复验（循环到干净）

1. 把读到的精确 bbox 写回 builder（改覆盖字典 / CROP_SPECS）。
2. **重跑该章节 builder** 重新生成配图（脚本只执行裁剪，不做判定）。
3. **AI 再次用 `read_file` 目视打开修复后的图**，确认：图形完整、无题干污染、无贴边截断、图文 1-to-1 对应。
4. 不合格则回到 4.2 继续微调，直到该图通过。
5. 全部修完后重跑 `build_book.py` 与 `audit_dataset.py` 静态门禁。

### 4.4 必须交付：修复对比列表

每次配图修复完成后，在回复中给出**修复对比列表**（表格），逐项列出：
`图片文件名 | 修复前问题 | 修复后 bbox | 修复后状态`，并如实区分「完全修复」与「仍有可接受的小瑕疵（如子题号 (a) 紧贴边缘）」。

### 4.5 关键教训（真实踩坑记录）

- **坐标完全错位不是边缘偏差**：曾有图 bbox 写成 `[667,640,765,720]`，而真实图形在 `[750,112,910,192]`，裁出来只有一条蓝色装饰边。目视网格才能发现，脚本判分发现不了。
- **不要迷信「文字带修剪」**：为清理题干而做的自动修剪会误删图形内的角度表达式（如 `2x+39°`）、数轴数字标签（`0 1 2 3 4`）和图顶点字母。几何图应禁用修剪（`NO_TRIM`），靠精确 bbox 解决污染。
- **`PRECISE_BBOX` 覆盖优先级**：改 `C(...)` 的参数无效，必须改覆盖字典。
- **禁用修剪后 bbox 要留余量**：否则墨迹贴到裁剪边缘被切。

---

## Step 5: Unify Full Book & Pass Static Quality Gates

1. Run `python books/<book_id>/build_book.py` to generate:
   - `workspaces/<book_id>/full_book_items.json` (with fresh `build_id`, `total_pages`, `pages_base_url="/workspaces/<book_id>/pages_3x"`, `chapter_tree`, `answer_page_index`, and every item having `_meta.page`, `_meta.answer_page`, `_meta.chapter_answer_pages`, `_meta.page_base`)
   - `workspaces/<book_id>/full_book_mcp_import.json`
   - Updated `workspaces/manifest.json` via `register_book_manifest(...)` from `scripts/weixue_builder.py`, which adds a dedicated document card to `documents[]` (the Home Page entrance at `http://127.0.0.1:5501/`) plus `<book_id>_full` & per-chapter datasets.
2. **Mandatory Post-Parse Figure HD Enhancement** (idempotent — safe to embed at the end of `build_book.py` and re-run anytime):
   ```powershell
   python scripts/enhance_figures.py --workspace "workspaces/<book_id>"
   ```
   Skips images already tagged `weixue_sr=realesr-animevideov3` (preserving pure vector-like ONNX Real-ESRGAN output), otherwise classifies `diagram` vs `photo`, gently Lanczos-upscales sub-1100px crops (up to `2x`, max edge `2400px`), removes neutral white halos while preserving colored grids/fills, and tags PNG metadata (`weixue_enhanced=v4`) so subsequent runs skip already-enhanced files.
3. Run the mandatory static audit:
   ```powershell
   python scripts/audit_dataset.py --workspace "workspaces/<book_id>"
   ```
   **Gate**: Every chapter and `full_book` MUST pass with `gaps=[]`, `stubs=0`, `bad_markers=[]`, `empty_sq=0`, `missing_files=0`, `unused_figs=[]`, `cue_no_fig=[]`.

---

## Step 6: Verify in 3-Column Linked `review-app` UI

Before touching online MCP:
1. Start the local review server as a background daemon:
   ```powershell
   Set-Location "D:\work\agent\录题\review-app"; npm run dev
   ```
2. Open `http://127.0.0.1:5501/` via the `browser` subagent (wait for completion; inspect the final screenshot):
   - Confirm `<book_id>` appears as its own document card on the Home Page (`/`), then click **"进入三栏核对台 →"** (or open `/?doc=<book_id>_full`).
   - Verify 3-column linkage works: clicking a question stem updates Left Document Pane to `原题页 (p.XX)`; clicking green `参考答案` updates Left Document Pane to exact `答案页 (p.YY)` with no stale page flash.
   - Spot-check LaTeX math, multi-subquestion alignment, cropped PNG visuals (HTTP 200), 「正式录题效果」, and Right Chapter Tree filtering.
3. Ask for or confirm user sign-off before executing online import if user didn't already instruct immediate online upload.

---

## Step 7: Sync to Online MCP (`scripts/sync_to_online.py`)

Only after Steps 4–6 pass 100%:
1. **Dry-run first** (read-only check of online catalog, OSS image upload, and diff plan):
   - If the book's chapter version / chapter tree / question-number tags are **new** and need creation online, pass `--ensure-catalog`.
   - If the user stated **"学科/章节已入库，不需要处理"**, omit `--ensure-catalog` (read-only catalog check only):
   ```powershell
   python scripts/sync_to_online.py --book <book_id> --subject-id 9 [--ensure-catalog]
   ```
2. **Execute live sync** once the plan (`updates` + `creates`, `reassigned` count, zero type conflicts) is confirmed:
   ```powershell
   python scripts/sync_to_online.py --book <book_id> --subject-id 9 [--ensure-catalog] --execute
   ```
3. Confirm the final `[Verified]` line reports `online == local`, `missing_map == 0`, and share `workspaces/<book_id>/sync/online_id_map.json` summary with the user.
