---
name: textbook-entry
description: >-
  End-to-end textbook & exam paper question-entry pipeline for Weixue Question Bank in this repo.
  Activate whenever the user asks to start recording/importing a document (e.g. "开始录题 docs/xxx"),
  rebuild chapters, refine 3x figure crops, preview in review-app, or sync questions to online MCP.
  Designed so a fresh agent with zero prior conversation context can execute the entire pipeline independently.
---

# Textbook & Paper Entry Playbook (Zero-Context Agent SOP)

Follow this playbook sequentially whenever the user asks to record or rebuild any document in `docs/`. Do **not** skip visual verification gates or improvise ad-hoc JSON schemas.

## Before You Start

1. Read [08-教材录题与章节标签规范.md](../../../08-教材录题与章节标签规范.md) for the mandatory business-tag & chapter hierarchy rules (two-digit zero-padded sequence codes `01`, `01.01`, question `seq = "01".."99"`).
2. Check if [books/1A/build_book.py](../../../books/1A/build_book.py) and `books/1A/build_ch1.py` exist as the canonical reference implementation.
3. For detailed MCP tool signatures, online IDs (`subject_id=9`, `group_id=60`, `tag_parent_id=2138`), `update-exercise` constraints, and Portable Text node rules, read [references/mcp-and-schema-guide.md](./references/mcp-and-schema-guide.md) BEFORE building online payloads or running `sync_to_online.py`.

---

## Step 1: Identify Target Book ID & Render 3x Source Pages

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
- Generate side-by-side verification sheets `workspaces/<book_id>/verify_sheets/verify_chX_*.png` via `make_verification_sheets(...)` and **open every single verification sheet with `read_file`** to verify:
  1. Every figure belongs to the exact right question/subquestion/option (`0` shifted crops).
  2. No cut-off labels, no clipped exponents/minus signs, no stray fragments of neighbor problems.
- Use `ChapterBuilder(..., book_prefix="<book_id>", book_name="<full_book_name>", source_pdf=PDF_PATH, ...)` from `scripts/weixue_builder.py`, passing `update_manifest=False` in individual chapter scripts and setting `answer_page` + `chapter_answer_pages` in `build_book.py`.
- For large books (5+ chapters), you may delegate independent chapter builders to parallel `self` subagents (`invoke_subagent`), reserving final verification and `build_book.py` unification in the main conversation.

---

## Step 4: Unify Full Book & Pass Static Quality Gates

1. Run `python books/<book_id>/build_book.py` to generate:
   - `workspaces/<book_id>/full_book_items.json` (with fresh `build_id`, `total_pages`, `pages_base_url="/workspaces/<book_id>/pages_3x"`, `chapter_tree`, `answer_page_index`, and every item having `_meta.page`, `_meta.answer_page`, `_meta.chapter_answer_pages`, `_meta.page_base`)
   - `workspaces/<book_id>/full_book_mcp_import.json`
   - Updated `workspaces/manifest.json` via `register_book_manifest(...)` from `scripts/weixue_builder.py`, which adds a dedicated document card to `documents[]` (the Home Page entrance at `http://127.0.0.1:5501/`) plus `<book_id>_full` & per-chapter datasets.
2. Run the mandatory static audit:
   ```powershell
   python scripts/audit_dataset.py --workspace "workspaces/<book_id>"
   ```
   **Gate**: Every chapter and `full_book` MUST pass with `gaps=[]`, `stubs=0`, `bad_markers=[]`, `empty_sq=0`, `missing_files=0`, `unused_figs=[]`, `cue_no_fig=[]`.

---

## Step 5: Verify in 3-Column Linked `review-app` UI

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

## Step 6: Sync to Online MCP (`scripts/sync_to_online.py`)

Only after Steps 4–5 pass 100%:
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
