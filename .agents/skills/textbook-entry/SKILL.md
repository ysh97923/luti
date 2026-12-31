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

> **HARD STOP — NEVER AUTO-SYNC OR AUTO-DELETE ONLINE (`严禁擅自上线/删题`)**
> - **NEVER** run `scripts/sync_to_online.py` (`--execute` or `--ensure-catalog`), `scripts/delete_online_exercises.py --execute`, or call any online MCP write / dashboard delete API automatically on your own!
> - A user request like `"开始录题 docs/xxx"`, `"重建"`, or `"修图"` authorizes **local pipeline + audit + `review-app` preview ONLY**. Always **STOP** after local verification, report the summary + chapter catalog + any issues/pending delete list, and wait.
> - You may run online sync / deletion **ONLY AFTER the user explicitly declares it is cleared to go live / delete** (e.g., 「可以上线」「确认上线」「开始入库」「同步线上」 / explicit delete approval). Even if all local gates pass 100%, NEVER launch online writes or deletes without explicit per-batch user authorization!

## Before You Start

1. Read [references/weixue-0.1.15-rules.md](./references/weixue-0.1.15-rules.md) (**MANDATORY — this repository strictly executes `weixue-question-0.1.15` rules**) and [08-教材录题与章节标签规范.md](../../../08-教材录题与章节标签规范.md) for unlimited-depth `source.path` chapter trees + zero-padded sequence codes (`01`, `01.01`, `01.01.01`, ..., question `seq = "01".."99"`).
2. Choose the right upstream branch before extracting (both branches converge into the exact same 0.1.15-compliant downstream contract: `books/<book_id>/` -> `weixue_builder.py` + `weixue_0115_rules.py` -> `enhance_figures.py` -> `audit_dataset.py` (`problems.json` + `checks.json`) -> `review-app` -> `sync_to_online.py`):
   - **PDF Branch** (scanned / native PDF books or exam papers): follow Step 1–7 below; reference `books/1A/build_book.py`.
   - **DOCX Branch** (teacher resource `.docx` packs such as Workbook, Question Bank, Lesson Worksheets, Further Practice, Test Paper, Exam, Bridging, All-in-one Exam Pack): follow the **DOCX Upstream Branch (Step D1–D6)** below, then merge into Step 5–7; reference `books/2B_TR/` (gold-standard full-QA recipe), `books/1A_TR/sources.json`, `scripts/parse_2b_tr.py`, and `books/1A_WB/`.
   - **Batch Directory Invariant (0.1.15)**: Source folders under `docs/` MUST remain **strictly read-only**; put all manifests, converted/merged intermediates, and summary tables in `workspaces/`. Unambiguous files proceed directly; ambiguous pairings are auto-skipped with explicit reasons; always end with a conserved summary table (`processed + skipped = total_scanned`, excluding answer booklets).
3. For detailed MCP tool signatures, online IDs (`subject_id=9`, `group_id=60`, `tag_parent_id=2138`), `update-exercise` constraints, and 0.1.15 Portable Text node rules, read [references/mcp-and-schema-guide.md](./references/mcp-and-schema-guide.md) BEFORE building online payloads or running `sync_to_online.py`.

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
- **Heavy-Vector Crash Fallback (Built-In)**: `scripts/docx_to_pdf.py` automatically detects Word COM crashes/timeouts on massive vector-heavy `.docx` files (e.g. `>1,000 v:shape` like `QB_2B_Ch09_9.1_E.docx`), isolates the failing document, splits `<w:body>` XML elements into clean chunks preserving `<w:sectPr>` and all media/styles/rels (`export_docx_chunked_word_com`), exports each chunk cleanly, and merges them losslessly into the full PDF.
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
- **Parsing & Formatting Rules** (reference `scripts/parse_2b_tr.py` and shared helpers in `scripts/weixue_builder.py`):
  - Separate `_Sol` documents containing repeated stems + `Answer:` + `Solution:` via `parse_sol_file_maps()` so `answer` gets ONLY the clean final answer (no `=`, no `1A`/`1M` mark, no stem leak) and `analysis` gets ONLY the solution steps.
  - Reuse shared cleaners from `scripts/weixue_builder.py`: `clean_pua_chars()` (decodes 30+ Symbol/Wingdings `U+F000..F8FF` glyphs & strips PUA `1M` `\uf031\uf04d`), `escape_hkd_currency_safe()` (escapes `($)`, `$1 000`, `$125.50` strictly outside balanced math spans — NEVER breaks `$9.3\times 10^{7}$` or `$5(2^{k})+...$`), and `strip_leaked_exam_headers()` (strips `Refer to HKDSE/HKCEE...` and leaked worksheet headers).
  - Verify per-document 1-to-1 count parity (`extracted_items == source_answer_blocks`) and `(a)/(b)/(c)` multi-subquestion alignment across all modules; explicitly flag any genuinely source-missing answers (`NO_SOURCE_ANSWER`) for user confirmation (and if user approves AI authoring, inspect figures visually and persist to `books/<book_id>/ai_authored_answers.json`).
  - Auto-map exact `page`, `answer_page`, and `analysis_page` by probing each module's `merged_source.pdf` text layer within the doc's `[start_page, end_page]`.
  - **In-Place Figure Placement (No Trailing-Image Drift / No Blank Gaps)**: NEVER strip `[[IMG:...]]` into empty strings before `ChapterBuilder.add()` (which leaves blank paragraphs in the middle and appends all figures to the end). Pass `keep_img_tags=True` to `clean_text_1b()` / `clean_text()`, map accepted non-decorative figures via `replace_img_placeholders(text, raw_to_local)` (`[[IMG:raw]] -> [[FIG:local_file]]`, automatically dropping lines that only held filtered-out decorative tags or `[[DRAWING]]`), and let `weixue_builder.text_to_pt()` render `[[FIG:...]]` at its exact original paragraph position (including inside individual `(a)/(b)` sub-questions). Unanchored figures (e.g. PDF crops or vector fallback) still append to the end cleanly.
  - Write logical CSS display width (`width` and `styles.width`, scaled ~1.35× from `<wp:extent>`, clamped to width `84px–440px` and height `≤ 250px`; for 3x vector crops, `natural_width / 2.25..2.6`) via `weixue_builder.py` so Retina-crisp assets render at natural reading size both in `review-app` and online! **ALWAYS keep image `caption` empty (`""`)** — NEVER put raw filenames like `*.png` into `caption` (`IMAGE_CAPTION_NONEMPTY = 0`).
  - Always sync any post-parse edit via `sync_book_outputs(ws_dir, raw_full)` from `scripts/weixue_builder.py` so `full_book_items.json`, `full_book_mcp_import.json` (`list` key), and ALL per-module `items.json` + `mcp_import.json` never drift out of sync!

### Step D5: Mandatory 100% Multimodal Vision Full-Coverage QA (Dual-Mode Auto-Fallback), Diagram-Table Interception & Alpha-Safe HD Repair
1. **MANDATORY 100% Multimodal Vision Full-Coverage QA (`scripts/vision_qa_book.py` — ZERO SAMPLING!)**:
   - Every book MUST pass 100% multimodal visual QA across ALL referenced figures (stem, options, answer, analysis) and sign `workspaces/<book_id>/vision_qa/vision_qa_passed.json` before delivery/sync:
     ```powershell
     python scripts/vision_qa_book.py run --book <book_id>
     ```
   - **Auto Dual-Mode Routing (`--mode auto`)**:
     - Probes `.agents/submodel.local.jsonc` via `submodel_client.probe_available_keys()` (supports 1..N keys; auto-scales concurrency `N_keys * 6`).
     - **`submodel` mode (when >= 1 key is available)**: Runs automated diagram-table conversion (`snap_diagram_crops_exact.py`) -> 100% 6-tile audit (7 defect classes) -> 0–1000 ruler 3x recrop -> full-width zoom polish (`wx=0..1000`, `max_tokens=16384`) + Top-3 doc-bounded resolver -> gutter sliver trim + pairwise anti-regression gate (`ORIG` vs `NEW`) -> `verify_sheets/` + signed `vision_qa_passed.json` (any residual `NEEDS_MANUAL` auto-renders rulers for Main Agent `read_file` handoff).
     - **`main` mode (automatic fallback when NO submodel keys are configured — NEVER skips or samples!)**: Automatically runs `prepare-sheets` packing **100% of book figures** into 3×2 contact sheets (`vision_qa/sheets/sheet_*.png`). Main Agent inspects **100%** via `read_file`, writes `main_audit_verdicts.json`, runs `import-main-audit` -> `render-rulers` -> reads 0–1000 ruler PNGs via `read_file` -> writes `main_repairs.json` -> runs `apply-main` (with PDF vector snapping for stem-and-leaf/short-division) -> visually verifies **100%** of `verify_sheets/` via `read_file` -> runs `stamp --mode main`.
2. **Recover & Visually Verify ALL Stem Vector Drawings (`w:drawing` / `v:group`)**:
   - Many Word questions (geometry, symmetry, coordinate planes, histograms, charts) contain **NO bitmap image** in the `.docx` archive—only Word vector drawing objects. **Never leave `VECTOR_DRAWING_CHECK` questions image-less!**
   - Run `scripts/recover_vector_figures.py` against each module's Word-COM vector `merged_source.pdf` (`page.get_drawings()` + inline image-rect fallback + `1.\t` same-baseline merge + stacked `stem_max_y1` clamping + monotonic page-window deduplication), then feed ALL figures into `scripts/vision_qa_book.py run --book <book_id>`!
3. **Recover ALL MCQ Vector Option Figures (`opt_placeholder = 0`)**:
   - Never ship `Option A/B/C/D` text placeholders when choices are Word vector diagrams (e.g. triangles, frequency curves, cumulative graphs).
   - Render 0–1000 grid pages for every `opt_placeholder` MCQ, visually read all 4 option bboxes into `books/<book_id>/precise_option_bboxes.json`, 3x crop into `opt_<qid>_<A..D>.png` (deleting any lumped stem crop that held all 4 options), write identical image blocks into BOTH `opt["text"]` and `opt["text_json"]`, and visually verify a full option contact sheet (`option_figs_verify.png`).
4. **Recover ALL Solution Vector Diagrams (`skip_no_sol = 0`)**:
   - Never leave `(The answer is skipped.)` subquestions with completely empty `analysis` when `_Sol.docx` contains a vector compass construction, 3D sketch, or completed frequency/cumulative polygon!
   - Render 0–1000 grid pages of the `_Sol` pages, visually read exact solution-diagram bboxes into `books/<book_id>/precise_sol_bboxes.json`, 3x crop into `sol_<qid>_sq<sort>.png`, inject into `sq["analysis"]`, update `_meta.analysis_page` to the exact visually verified solution page, and verify all solution crops via contact sheets (`sol_figs_verify_p*.png`). (If the publisher genuinely printed only a text note with no diagram, record the exact publisher text note.)
5. **Zero Markdown Pipe Tables (`pipe_table_text = 0`), Source-Stage `DIAGRAM_IN_PT_TABLE = 0` Interception & Native PT `table`**:
   - **NEVER leave `| ... |` / `| --- |` Markdown pipe-table text in ANY field** (`content`, `sq.text`, `options`, `answer`, `analysis`)! Portable Text does not render Markdown tables and will show raw pipe characters to users.
   - **Source-Stage Interception (`DIAGRAM_IN_PT_TABLE = 0`)**: Stem-and-leaf diagrams (including back-to-back) and short-division L-brackets are non-tabular math layouts. `weixue_builder.make_pt_table()` now **raises `ValueError`** if given stem-and-leaf or short-division rows! Always render them as 3x PDF-vector-snapped screenshots via `scripts/snap_diagram_crops_exact.py` / `scripts/vision_qa_book.py convert-diagrams`.
   - For **tick-matrix tables** (e.g. "put a ✓ in the correct box") and clean regular data tables, follow 0.1.15 and build a native Portable Text `table` via `weixue_builder.make_pt_table()` inside `content` (do not pre-fill ✓, do not duplicate-crop a figure, 1 `short_answer` sub-item per data row verified by `TABLE_ITEM_MISMATCH`).
   - Never leave flattened single-line stem-and-leaf pipe rows (`4 5 6 7 | 6 8 ...`) — crop the source stem-and-leaf diagram as a pure image.
6. **Recover Embedded `.bmp`/`.tif`/`.webp` Bitmaps & Visually Audit `unused_figs`**:
   - Scan every `.docx` zip for `word/media/*.{bmp,tif,tiff,webp}` and extract losslessly to `raw_media/` as `{doc_label}__{stem}.png`.
   - **Never blindly delete `unused_figs`!** Build a contact sheet and inspect them via `read_file` first — unused native PNGs often turn out to be unattached solution charts!
7. **Non-Bloated HD Figure Repair (Alpha-Safe!)**:
   ```powershell
   python scripts/enhance_figures.py --workspace "workspaces/<book_id>" --target-min-edge 360 --max-scale 2.0 --force
   ```
   - **CRITICAL**: `enhance_figures.py` MUST composite transparent `RGBA`/`LA`/palette-transparency PNGs onto pure `#FFFFFF` (`Image.alpha_composite`) before `.convert("RGB")`; bare `.convert("RGB")` turns transparent black-line geometry diagrams into solid black squares.

### Step D6: 14-Dimension Pre-Sync Invariants, Real KaTeX Engine Check, Proactive Reporting, Review-App QA & Online Sync
- **Proactive Issue-Reporting Gate (MANDATORY — NEVER HIDE OR SILENTLY SKIP)**:
  - Whenever ANY anomaly occurs during extraction, parsing, figure recovery, enhancement, or visual inspection—including missing/vector-only figures (`cue_no_fig`), missing MCQ option figures (`opt_placeholder`), empty vector-solution subquestions (`skip_no_sol`), duplicated pipe-table+`vec_` blocks (`pipe_table_plus_vec`), flattened stem-and-leaf tables, PUA glyphs (`pua_chars`), broken `$` formulas (`broken_dollar_math`, `em_$`, `pipe_latex`), real KaTeX compile errors (`katex_errors`), blackened figures (`dark_figs`), repeated/decorative/QR icons (`repeated_figs`), `Wrong Answer Feedback` leaks (`waf_leaks`), `Refer to HKDSE/HKCEE` header leaks (`leaked_headers`), abnormal `multiple_choice` ratios (`>10%`), `Key Concepts` stubs, source-missing answers (`NO_SOURCE_ANSWER`), or publisher print duplicates—**MUST proactively report the exact count, affected modules/IDs, root cause, and fix/status directly to the user in the main summary** (never bury them or leave them for the user to discover via screenshot!).
- **DOCX Branch Battle-Tested Checklist (Never Repeat These Bugs)**:
  1. **Verify real chapter/section titles** directly from `.docx` headers (`QB`, `LessonWS`, `WB`) — never trust guessed placeholder titles.
  2. **Deduplicate shared Answers by `(module, md5, role)`** (e.g., identical `WB_1B_Answers_E.docx` across 7 chapter folders), while keeping `answer_doc` linked for all chapters.
  3. **Preprocessor order before parsing** (`scripts/parse_1b_tr.py` / `scripts/parse_2b_tr.py`): strip anchor-only `[[DRAWING]]`, move floating `[[IMG:...]]`/`[[DRAWING ...]]` before `1.\t` to the line after it (prevents 0-question docs!), split two-column `1. ...\t\t2. ...` questions, fix `A\t` missing-dot typo, and split multi-column option rows `A.\t\tB.` using **non-consuming lookahead** so `\t+` isn't eaten.
  4. **Section-reset & subcode pairing**: handle `Workbook` `SolQAS` section-header resets (`7.1 -> 7.2 -> 1.`), and pair `All-in-one Exam Pack` (`1A`/`1B`/`14A`) strictly by `(sub_code, orig_qnum)` with `\s+` (not `\t+|\s{2,}`) so answers never collide and inflate `multiple_choice` counts.
  5. **Strip non-question blocks**: filter `Useful Tools` / `Key Concepts` / `Calculator Programs` front matter and trailing leaked `Inputting and Executing Program / 3D Figures for Exam Questions` calculator/video link appendices (along with blank video/QR player frame icons) in `Exam Pack`, strip `Refer to HKDSE/HKCEE` reference banners, and truncate `Wrong Answer Feedback:` inside BOTH `_Sol` and inline `SolQAS`/QB parsers.
  6. **KaTeX-safe currency, PUA & math cleanup**: NEVER run a naive `\b` currency regex over `$9.3\times 10^{7}$`, `$5(2^{k})+...$`, or `$133\frac{1}{3}\%$`; use `escape_hkd_currency_safe()` and `clean_pua_chars()` from `scripts/weixue_builder.py` (which also prevents `*...*` italics from swallowing `$...$`, inserts space after `\circ` before letters, replaces `_______` inside math with `\underline{\qquad}`, escapes bare `% -> \%`, and upgrades multiline `\\` to `\begin{aligned}...\end{aligned}`).
  7. **Decorative/QR icon gallery audit & replaced-figure archiving**: generate a contact sheet of repeated/small images (by content MD5) and visually inspect via `read_file` to blacklist cartoon avatars, exclamation badges, pushpins, and QR player frames before final build. Whenever Vision QA replaces old defective PNGs with `vfix_*.png`, archive superseded PNGs into `workspaces/<book_id>/_archived_vqa_old_figs/` so `unused_figs == 0` without losing originals.
- Run `python scripts/audit_dataset.py --workspace "workspaces/<book_id>" --require-vision-qa` (add `--strict-deep` for zero-tolerance on WARN-level checks; automatically writes `problems.json` and `checks.json` state fingerprint required by `sync_to_online.py`) and confirm ALL invariants pass:
  - **0.1.15 hard gates**: `latex_display_mode=0` (all formulas `"inline"`), `formula_flattened=0`, `lang_mismatch=0` (English source MUST NOT carry Chinese analysis/glosses), `qnum_in_stem=0`, `derived_not_applied=0`, `sa_empty_content=0` (`short_answer` `content` never empty), `diag_pt_table=0` (`DIAGRAM_IN_PT_TABLE`), `ms_in_table=0` (`MARKING_SCHEME_IN_TABLE`), `swallowed_latex=0` (`SWALLOWED_PROSE_LATEX`), `raw_latex_span=0` (`RAW_LATEX_IN_SPAN`), `wrong_choice_cnt=0` (`WRONG_CHOICE_RIGHT_COUNT`), `choice_stem=0` (`CHOICE_STEM_PLACEMENT`), `dup_img=0` (`DUP_IMAGE_IN_FIELD`, whitelist genuine counting multi-image items via `_meta.allow_dup_images=True`), `img_cap=0` (`IMAGE_CAPTION_NONEMPTY`, every image node MUST have `caption=""`), `stale_type_id=0` (`STALE_LOCAL_TYPE_ID`), `vision_qa_100pct=PASS`, `structured_errors=0`.
  - **0.1.15 warn gates (zero under `--strict-deep`, or documented in `decisions.jsonl`)**: `opt_label_prefix`, `stem_list_flat` (`(1)(2)(3)` numbered lists MUST be separate blocks), `score_leak` (`(2 marks)`/`(2 分)` stripped except saved to `structured.full_score`), `retype_hint` (strict 3-condition split between `short_answer` & `structured`), `table_mismatch`, `group_stim` (group stimulus dedupe + lead lift + `source_question_range`), `fig_dropped` (`FIGURE_PLACEHOLDER_DROPPED`).
  - Standard gates: `gaps=[]`, `stubs=0`, `bad_markers=[]`, `empty_sq=0`, `structured_errors=0`, `waf_leaks=0`, `bare_pct_latex=0`, `unsplit_2col=0`, `ans_collisions=0`, `missing_files=0`, `unused_figs=0`, `dark_figs=0`, `mcp_import_sync` exact parity.
  - Structured exercises (`type="structured"`): strictly follow 0.1.15 via `ChapterBuilder.add_structured()` (**ONLY 1 level of `question_stem` container**, non-empty `text`, top-level `material` + `material_keys`, optional `label`, numeric `full_score`, `marking_points` on `short_answer` only, `source_question_range`, `instruction_json` with `[[QSEQ:range]]`/`[[QSEQ:single]]`). Never hardcode `structured` `type_id` — `sync_to_online.py` resolves it dynamically via `code="structured"`. Never attach `relationTags`/`answer`/`analysis`/`full_score` to `question_stem` or `material`.
  - 15-dim deep gates: `opt_placeholder=0`, `opt_empty=0`, `sol_skipped=0`, `skip_no_sol=0`, `pipe_table_text=0`, `pua=0`, `broken_$=0`, `em_$=0`, `pipe_latex=0`, `hdr_leaks=0`, `flat_stem_leaf=0`.
  - **Real KaTeX engine gate**: `real_katex_engine: katex_errors=0/<total> (PASS)` via `scripts/check_katex.js` (if running inside a sandbox where symlinked `node_modules` causes `SKIPPED`, re-run `node scripts/check_katex.js workspaces/<book_id>/full_book_items.json` directly to confirm `0` real KaTeX errors!).
  - Visually inspect any `[WARN]` (`repeated_figs`, `HIGH MC RATIO`, `cue_no_fig`, `opt_same_text`, `pipe_table_plus_vec`, `retype_hint`, `fig_dropped`).
- Preview in `review-app` (`http://127.0.0.1:5501/?doc=<book_id>_full`): verify left-pane single-page flip viewer, 3-way linkage (`题目文档` / `答案文档` / `解析文档`), sticky `.topic-header`, logical figure widths, zero raw `$ ... $`/red KaTeX errors, and hard-refresh after any rebuild.
- **HARD STOP BEFORE ONLINE SYNC**: Do **NOT** run `scripts/sync_to_online.py` yet! Report the full audit results, chapter catalog, and `review-app` preview link to the user, and **wait for the user to explicitly declare 「可以上线」 / go-live authorization**.
- **ONLY AFTER explicit user go-live approval**:
  - Run dry-run first: `python scripts/sync_to_online.py --book <book_id> --subject-id 9 --ensure-catalog` (omit `--ensure-catalog` if catalog already exists).
    - *Note*: On large trees (200+ leaf nodes), `chapter_import_tree` may finish committing ~4–5s asynchronously; if the first `chapter_list` read raises leaf missing right after import, re-run the same dry-run command once to confirm `leaves == expected`, `qnum_tags == max_qnum`, 100% OSS upload, and clean `[Plan]`.
  - Execute live sync (`--execute`), verify final `[Verified] online == local, missing_map == 0`, confirm automatic `[Backbind]` wrote `_meta.online_id` into `full_book_items.json` + all per-module `items.json`, and run `python scripts/backbind_online_ids.py --check --book <book_id>`.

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

## Step 2: Answer-First Cutoff → Reverse Question/Material/Figure Extraction (`先答案定题 → 再反推素材与配图`)

**Battle-Tested Core Textbook Rule (from 6-book 1A–3B overhaul)**: NEVER blindly transcribe pages forward and try to guess which exercises belong in the bank! Always run **Answer-First → Question → Material/Figure**:

1. **Phase A — 100% Official `Answers` Page Index (`answer_pages_index.json`)**:
   - Extract EVERY section (`Quick Drill`, `Test Yourself`, `Classwork`, `Concept Check`, `Discussion Corner`, `Consolidation`, `Exercise X.Y`, `Chapter Quiz`, `Revision Exercise X`, `Investigation Task`, `Stage Test`), EVERY printed question number (`1..N`), sub-question hierarchy (`(a)`, `(b)`, `(i)`, `(ii)`), and printed answer from 100% of official `Answers` pages (use multi-thread `muse-ember-1.1` via `scripts/submodel_client.py` per `.agents/rules/submodel.md`, falling back to Main AI `read_file` when no submodel key is configured).
   - **Strict Answer-Page Cutoff**:
     - Whole questions absent from official `Answers` pages (pure proofs, open discussions, freehand sketching/coloring with no printed answer) are **EXCLUDED** (on rebuilds, pruned and continuously renumbered `1..M` within each section).
     - Multi-part / `structured` exercises keep **ONLY** sub-questions that have official printed answers. Any earlier context, worked methods (e.g. `Basics Method 1/2`), or proven prerequisite steps referenced by answered sub-questions are **demoted into `material` nodes** (NEVER kept as fake answerable sub-questions, and NEVER dropped if referenced!).
2. **Phase B — Reverse Question, Prerequisite Material & Structure Extraction (Dual-Image Visual Audit)**:
   - Compare each question page 3x PNG side-by-side with its official `Answers` page 3x PNG (multi-thread `muse-ember-1.1` with self-healing KaTeX + 0.1.15 schema compilation):
     - Pull in ALL referenced prerequisite materials (`Referring to Example X.Y`, tax/allowance tables, formula boxes, shared diagrams) into `structured` `material` nodes (linked via `material_keys`) or `short_answer` top-level `content`.
     - Group cohesive multi-step pedagogy blocks (`Discussion Corner`, `Investigation Task`, linked `Concept Check` chains) into single `type="structured"` exercises via `ChapterBuilder.add_structured()` (strictly following the 0.1.15 3-condition split between `structured` and `short_answer`).
     - **Copyright-Redacted Blank Boxes**: NEVER hallucinate stems for publisher-redacted blank boxes (e.g. blank green HKDSE boxes) — keep untouched and explicitly disclose in the delivery summary.
     - **Standalone Choice Stem Placement (`CHOICE_STEM_PLACEMENT = 0`)**: For `single_choice` and `multiple_choice`, stem text AND inline figures MUST go in `item_list[0].text` with top-level `content = []` (`TopicCard.vue` and online `ChoiceTopic` ignore top-level `content`!).
     - **Strictly forbidden**: Do NOT create group stubs (`[CC9 #1-3]`), `? (check p.XX)`/`TODO` markers, or unverified answer shifts (watch out for off-by-one shifts across long exercises!).
3. **Generate 0–1000 Coordinate Grids for All Figure/Table Pages**:
   - List every physical page that contains geometry diagrams, number lines, stem-and-leaf diagrams (NEVER PT tables!), charts, or figure options.
   - Run:
     ```powershell
     python scripts/make_grid_pages.py --pages-dir "workspaces/<book_id>/pages_3x" --out "workspaces/<book_id>/grid_pages" --pages "12,15-20,..."
     ```
   - Visually open each `grid_pXXX.png` to read exact normalized `[x1, y1, x2, y2]` (`0..1000`) coordinates (plus optional `erase_rects` to wipe adjacent question labels like `(a)`/`(b)` or `TSA` badges inside the crop box), and write logical CSS `width` (`84px–440px`, height `≤ 250px`) on image nodes so 3x crops display at clean reading size.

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
3. Run the mandatory 100% Vision QA (`scripts/vision_qa_book.py run --book <book_id>`) and static/0.1.15/KaTeX audit:
   ```powershell
   python scripts/vision_qa_book.py run --book <book_id>
   python scripts/audit_dataset.py --workspace "workspaces/<book_id>" --require-vision-qa
   ```
   **Gate**: Every chapter and `full_book` MUST pass with `gaps=[]`, `stubs=0`, `bad_markers=[]`, `empty_sq=0`, `structured_errors=0`, `choice_stem_placement=0`, `dup_image_in_field=0`, `image_caption_nonempty=0`, `missing_files=0`, `unused_figs=0`, `dark_figs=0`, `VISION_QA_100PCT=PASS`, `katex_errors=0`.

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
3. **HARD STOP — DO NOT AUTO-SYNC**: Present the audit report, chapter tree, and `review-app` URL to the user, and **STOP**. Do **NOT** execute `scripts/sync_to_online.py` (`--ensure-catalog` or `--execute`) until the user explicitly declares it can go live (e.g., 「可以上线」「确认上线」「开始入库」).

---

## Step 7: Sync to Online MCP (`scripts/sync_to_online.py`) — **REQUIRES EXPLICIT USER GO-LIVE APPROVAL**

**PRECONDITION (NON-NEGOTIABLE)**: Steps 4–6 pass 100% **AND** the user has explicitly declared in this conversation that this book/dataset is cleared to go live (「可以上线」/「开始入库」). Never run this step proactively!
1. **Dry-run first** (check online catalog, OSS image upload, and diff plan):
   - If the book's chapter version / chapter tree / question-number tags are **new** and need creation online, pass `--ensure-catalog`.
   - If the user stated **"学科/章节已入库，不需要处理"**, omit `--ensure-catalog` (read-only catalog check only):
   ```powershell
   python scripts/sync_to_online.py --book <book_id> --subject-id 9 [--ensure-catalog]
   ```
2. **Execute live sync** once the plan (`updates` + `creates`, `sa->struct` count) is confirmed:
   ```powershell
   python scripts/sync_to_online.py --book <book_id> --subject-id 9 [--ensure-catalog] [--allow-extra-online] --execute
   ```
   - Automatically reuses live permanent `/production/` OSS URLs for unchanged-image updates (e.g., caption/text/metadata edits, zero wasted uploads), performs surgical expired `/temp/` OSS URL refresh ONLY on truly modified-image write targets (prevents `code=100014`), strips any remaining image `caption` to `""`, carries back existing `options[].id` / `blanks[].id` / `marking_points[].id` so existing `structured` items update 100% in-place (`fb100025 = 0`), rotates `run_tag` on transient retries, uses calm 3-worker reads + 1-page total verify on zero-create runs, sanitizes `structured` payloads for `question_import_submit`'s strict JSON Schema (`additionalProperties: false`), updates `short_answer -> structured` in-place, records any `100025` create-replace old IDs to `sync/replaced_old_ids.json`, and back-binds all IDs.
3. Confirm the final `[Verified]` line reports `missing_map == 0` and `[Backbind]` wrote `_meta.online_id` / `_meta.online_cv_id` / `_meta.online_chapter_id` into `full_book_items.json` and all per-module/per-chapter `items.json` (verify with `python scripts/backbind_online_ids.py --check --book <book_id>`).
4. **Safe Online Deletion of Replaced / Merged / Pruned Old IDs (ONLY with explicit user authorization!)**:
   - Dry-run first (enforces **0 overlap** against ALL active bound IDs across `workspaces/*`), then `--execute --verify-books` to delete via `POST http://dashboard.weixue100.cn/tiku/admin/resource/exercise/delete-exercise` (`Authorization: Bearer <X-Question-Bank-Tiku-Token>`) and prove `live == local, missing=0, extra=0`:
   ```powershell
   python scripts/delete_online_exercises.py --ids-file <delete_ids.json> --verify-books <book_id>
   python scripts/delete_online_exercises.py --ids-file <delete_ids.json> --verify-books <book_id> --execute
   ```

---

## Step 8: Post-Sync Online ID Back-Binding & Fast Locate-and-Fix Loop (已入库 ID 反绑与审查快速定位修正)

Whenever questions are already synced online and the user reports issues by `online_id` (or when backfilling older synced books):

1. **Pure-Local Back-Bind & Audit (Zero Online Writes)**:
   - `scripts/sync_to_online.py --execute` automatically calls `weixue_builder.backbind_online_ids(ws_dir, sync_modules=True, update_manifest=True)` at the end of every sync.
   - To backfill existing synced workspaces or verify 100% binding coverage locally:
     ```powershell
     python scripts/backbind_online_ids.py --all
     python scripts/backbind_online_ids.py --check
     ```
   - **Rebuild Preservation**: Always write post-fix outputs via `weixue_builder.sync_book_outputs(ws_dir, raw_full)`, which automatically re-hydrates `_meta.online_id` / `_meta.online_cv_id` / `_meta.online_chapter_id` and `online_sync` from `sync/online_id_map.json` so local rebuilds NEVER erase online IDs.
2. **Instant Cross-Book Locate by `online_id`**:
   - **CLI / Agent lookup**:
     ```powershell
     python scripts/backbind_online_ids.py --find <online_id_1> [online_id_2 ...]
     ```
     Returns exact `book_id`, `local_id`, `chapter_name :: section_name`, `seq`, original PDF `page`/`answer_page`/`analysis_page`, and direct `review-app` URL (`http://127.0.0.1:5501/?doc=<book_id>_full&q=<online_id>`).
   - **`review-app` UI lookup**: Users can either paste an `online_id` into the Home Page **"输入线上ID快速定位"** box (auto-jumps across all books via `/api/find-online-id`), search `online_id` inside any book's search box, or open `/?doc=<book_id>_full&q=<online_id>` directly.
3. **Fix Locally -> Preview -> Targeted Online Hotfix (STILL REQUIRES EXPLICIT USER GO-LIVE APPROVAL)**:
   - Inspect the original 3x source page, fix the local recipe/figure/formula, persist via `sync_book_outputs()`, and pass `audit_dataset.py` + `check_katex.js`.
   - Share the `review-app` deep link (`http://127.0.0.1:5501/?doc=<book_id>_full&q=<online_id>`) and **STOP for user verification & explicit go-live approval**.
   - **ONLY AFTER explicit user approval**, push ONLY the fixed online ID(s) (dry-run first, then `--execute`):
     ```powershell
     python scripts/sync_to_online.py --book <book_id> --subject-id 9 --only-online-ids <id1,id2>
     python scripts/sync_to_online.py --book <book_id> --subject-id 9 --only-online-ids <id1,id2> --execute
     ```
