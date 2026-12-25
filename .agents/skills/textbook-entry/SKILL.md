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

Use this branch whenever the source under `docs/` consists of `.docx` teacher resource packs:

### Step D1: Inventory, Deduplicate & Generate `books/<book_id>/sources.json`
- Scan the target folder recursively and apply strict deduplication rules:
  - **`.zip` archives**: ignore if a same-name extracted directory already exists; unzip ONLY archives that have no extracted directory.
  - **`.pdf` files**: ignore if a same-name `.docx` exists; keep only unique PDFs without a `.docx` counterpart.
  - **Bilingual / temp / non-question files**: skip `_S_B.docx` when English `_S_E.docx` exists; skip Word temp locks (`~$*`, `.~*`); skip Table of Contents (`*_Contents_*`) and teacher appendices (`*_Appendix*`); deduplicate byte-identical `Answers` files by MD5.
- Write `books/<book_id>/sources.json` with `role` (`question` | `answer` | `solution`), `module`, `sub_dir`, `label`, and relative `path`.

### Step D2: Per-Module Word COM Export -> Vector PDF -> 3x Pages
- For large packs (multiple modules / 100+ `.docx` files), run `scripts/docx_to_pdf.py` **per module** (into `workspaces/<book_id>/<mod>/merged_source.pdf`, `page_map.json`, and `pages_3x/p001.png ...`) instead of one monolithic multi-thousand-page PDF:
  ```powershell
  python scripts/docx_to_pdf.py --manifest workspaces/<book_id>/<mod>/sources_mod.json
  ```
- Each item records its own `_meta.page_base = "/workspaces/<book_id>/<mod>/pages_3x"`, `_meta.total_pages`, and exact document ranges (`question_doc`, `answer_doc`, `analysis_doc`, each `{label, start_page, end_page}`), powering `review-app`'s **single-page flip viewer + 3-way linkage (`题目文档` / `答案文档` / `解析文档`)** seamlessly.

### Step D3: Structured XML Extraction, 3-Engine Formula Decode & `<wp:extent>` Capture
```powershell
python scripts/docx_extract.py --manifest books/<book_id>/sources.json
```
Automatically handles:
- **3-Engine Formula-to-LaTeX**: MathType 6 (`MTEF v5`) + Equation Editor 3.0 (`MTEF v3`) + Word native OMML (`m:oMath`), plus Symbol-font recovery (`+ - = × ÷ < > ° ∠ △ ∴ ∵`).
- **KaTeX Safety Fixes**: MathType left-brace `PILE` systems auto-convert to `\begin{cases}...\end{cases}` block math; split Word superscript runs (`^{15} ^{–} ^{2}`) merge cleanly into `^{15-2}` to prevent KaTeX double-superscript errors.
- **Original Display Dimensions**: captures `<wp:extent cx cy>` (and VML fallback) into `media_extents` (`[w_css, h_css]`) alongside extracted lossless PNGs in `raw_media/`.

### Step D4: Clean Catalog Hierarchy, 3-Way Page Linkage & Logical Image Widths
- **Catalog Naming Gate (MUST confirm Subject + Chapter Tree with user before online sync)**:
  - Once the top-level `chapter_version` already carries the book code & language (e.g., `教图 创新数学【教师资源 英文版】 1A`), **NEVER repeat `1A`, `1A01`, `_E`, `_S_E`, `_Main_E`, or nested zip folder paths** in Level-1/Level-2 chapter names!
  - Use clean publication-grade English titles (2-level tree: `01 Workbook`, `02 Question Bank`, `03 Lesson Worksheets`, …, `12 All-in-one Exam Pack` -> clean leaf names like `1.1 Divisibility`, `Basic · 1.1`, `Chapter Test 2 (Pre)`, `01 Numbers and Arithmetic Operations`), max leaf length ≤ 60 chars.
  - Guarantee continuous unique `qnum` (`1..N`) and `seq` (`01..N`) inside every `(chapter_name, section_name)` leaf so online `rb_by_key` never collides.
- **Parsing & Formatting Rules** (reference `scripts/parse_1a_tr.py`):
  - Separate `_Sol` documents containing repeated stems + `Answer:` + `Solution:` via `parse_sol_file_maps()` so `answer` gets ONLY the clean final answer (no `=`, no `1A` mark, no stem leak) and `analysis` gets ONLY the solution steps.
  - Escape HKD currency `$` (e.g., `\$1250`, `\$x and \$y`) so inline math `$...$` never breaks.
  - Auto-map exact `page`, `answer_page`, and `analysis_page` by probing each module's `merged_source.pdf` text layer within the doc's `[start_page, end_page]`.
  - Write logical CSS display width (`width` and `styles.width`, scaled ~1.35× from `<wp:extent>`, clamped to width `84px–440px` and height `≤ 250px`; for 3x vector crops, `natural_width / 2.6`) via `weixue_builder.py` so Retina-crisp assets render at natural reading size both in `review-app` and online!
  - For modules with heavy Word vector shapes (`w:drawing`/`w:pict`, like Workbook Ch6), follow the 0–1000 grid + `crop_3x_tool.py` + AI visual verification flow (reference `books/1A_WB/`).
  - Output BOTH `workspaces/<book_id>/full_book_items.json` AND `workspaces/<book_id>/full_book_mcp_import.json`.

### Step D5: Mandatory Word Vector Figure Recovery & Non-Bloated HD Repair
1. **Recover ALL Word Vector Drawings (`w:drawing` / `v:group` / shapes with zero PNG/BMP)**:
   - Many Word questions (geometry, symmetry, coordinate planes, histograms, charts) contain **NO bitmap image** in the `.docx` archive—only Word vector drawing objects. **Never leave `VECTOR_DRAWING_CHECK` questions image-less!**
   - Run `scripts/recover_vector_figures.py` against each module's Word-COM vector `merged_source.pdf` (`page.get_drawings()` + inline image-rect fallback + `1.\t` same-baseline merge + stacked `stem_max_y1` clamping + monotonic page-window deduplication):
     ```powershell
     python scripts/recover_vector_figures.py --book <book_id> --gallery workspaces/<book_id>/tools/vec_sample.png
     ```
   - **AI Visual Gate**: Open the generated gallery via `read_file` to confirm crisp 3x vector crops, no stray prose edges, and no cross-page duplicates; re-crop any duplicate/outlier item with a monotonic `[prev_anchor, next_anchor]` page window.
2. **Recover Embedded `.bmp`/`.tif`/`.webp` Bitmaps**:
   - `docx_extract.py` may skip non-PNG/JPG/GIF embedded bitmaps (e.g., 144 `.bmp` files in `1B_TR` Workbook/QB). Always scan every `.docx` zip for `word/media/*.{bmp,tif,tiff,webp}` and extract them losslessly to `raw_media/` as `{doc_label}__{stem}.png` (see `extract_missing_bmp_media` in `scripts/parse_1b_tr.py`).
3. **Non-Bloated HD Figure Repair (Alpha-Safe!)**:
   ```powershell
   python scripts/enhance_figures.py --workspace "workspaces/<book_id>" --target-min-edge 360 --max-scale 2.0 --force
   ```
   - **CRITICAL**: `enhance_figures.py` MUST composite transparent `RGBA`/`LA`/palette-transparency PNGs onto pure `#FFFFFF` (`Image.alpha_composite`) before `.convert("RGB")`; bare `.convert("RGB")` turns transparent black-line geometry diagrams into solid black squares (428/1653 in `1B_TR`!).

### Step D6: Pre-Sync Invariants, Proactive Issue Reporting, Review-App QA & Online Sync
- **Proactive Issue-Reporting Gate (MANDATORY — NEVER HIDE OR SILENTLY SKIP)**:
  - Whenever ANY anomaly occurs during extraction, parsing, figure recovery, enhancement, or visual inspection—including missing/vector-only figures (`cue_no_fig`), blackened/transparent-loss figures (`dark_figs`), repeated/decorative/QR icons (`repeated_figs`), KaTeX errors or unescaped `%` (`bare_pct_latex`), raw `$ ... $` formulas, `Wrong Answer Feedback` leaks (`waf_leaks`), abnormal `multiple_choice` ratios (`>10%`), `Key Concepts` stubs, cross-page figure mismatches, or remaining unrecovered items—**MUST proactively report the exact count, affected modules/IDs, root cause, and fix/status directly to the user in the main summary** (never bury them or leave them for the user to discover via screenshot!).
- **DOCX Branch Battle-Tested Checklist (Never Repeat These Bugs)**:
  1. **Verify real chapter/section titles** directly from `.docx` headers (`QB`, `LessonWS`, `WB`) — never trust guessed placeholder titles.
  2. **Deduplicate shared Answers by `(module, md5, role)`** (e.g., identical `WB_1B_Answers_E.docx` across 7 chapter folders), while keeping `answer_doc` linked for all chapters.
  3. **Preprocessor order before parsing** (`scripts/parse_1b_tr.py`): strip anchor-only `[[DRAWING]]`, move floating `[[IMG:...]]`/`[[DRAWING ...]]` before `1.\t` to the line after it (prevents 0-question docs!), split two-column `1. ...\t\t2. ...` questions, fix `A\t` missing-dot typo, and split multi-column option rows `A.\t\tB.` using **non-consuming lookahead** so `\t+` isn't eaten.
  4. **Section-reset & subcode pairing**: handle `Workbook` `SolQAS` section-header resets (`7.1 -> 7.2 -> 1.`), and pair `All-in-one Exam Pack` (`1A`/`1B`/`14A`) strictly by `(sub_code, orig_qnum)` with `\s+` (not `\t+|\s{2,}`) so answers never collide and inflate `multiple_choice` counts.
  5. **Strip non-question blocks**: filter `Useful Tools` / `Key Concepts` / `Calculator Programs` front matter in `Exam Pack`, and truncate `Wrong Answer Feedback:` inside BOTH `_Sol` and inline `SolQAS`/QB parsers.
  6. **KaTeX-safe currency & math cleanup**: NEVER run a naive `$123` currency regex over `$133\frac{1}{3}\%$` or `$30=27+b$`; inside `$...$` trim leading/trailing spaces, escape bare `% -> \%`, upgrade multiline `\\` to `$$\begin{aligned}...\end{aligned}$$`, and outside `$...$` escape HKD amounts (including `$18.5, $32.4 and $43.8`).
  7. **Decorative/QR icon gallery audit**: generate a contact sheet of repeated/small images (by content MD5) and visually inspect via `read_file` to blacklist cartoon avatars, exclamation badges, pushpins, and QR player frames before final build.
- Run `python scripts/audit_dataset.py --workspace "workspaces/<book_id>"` and confirm all invariants: `len(items) == len(mcp_list)`, `dups == 0`, `bad_book_code_in_chapters == []`, `empty_ans == 0`, `missing_imgs == 0`, `dark_figs == 0`, `waf_leaks == 0`, `bare_pct_latex == 0`, plus inspect any `[WARN]` (`repeated_figs`, `HIGH MC RATIO`, `cue_no_fig`).
- Preview in `review-app` (`http://127.0.0.1:5501/?doc=<book_id>_full`): verify left-pane single-page flip viewer, 3-way linkage (`题目文档` / `答案文档` / `解析文档`), sticky `.topic-header`, logical figure widths, zero raw `$ ... $`/red KaTeX errors, and hard-refresh after any rebuild.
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
