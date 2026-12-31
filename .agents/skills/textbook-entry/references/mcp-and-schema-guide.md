# MCP, Catalog, Authoring & Schema Reference (Zero-Context Guide)

Everything discovered and verified against live Weixue MCP servers in this workspace is documented here so future agents never repeat trial-and-error calls.

---

## 1. Active MCP Servers & Python Client

`scripts/mcp_client.py` resolves MCP config in priority order: `WEIXUE_MCP_CONFIG` env -> `.agents/mcp/weixue-textbook-entry.json` (project-local) -> `~/.gemini/config/mcp_config.json` (global), and exposes `call_tool(server_name, tool_name, arguments)`:

| Server Name | Purpose |
| :--- | :--- |
| `weixue-question-catalog-线上` | Read/create subjects, chapter versions, chapter trees (`chapter_import_tree`), business tag trees (`tag_tree`, `tag_node_save`) |
| `weixue-question-authoring-线上` | Upload image binaries to OSS (`question_asset_upload_image`), inspect/edit single items (`question_edit_get`, `question_get`) |
| `weixue-question-bank-线上` | Batch import (`question_import_submit`, `question_import_status`), native HTTP bridge (`question_bank_api_list`, `question_bank_api_request`) |
| `weixue-question-query-线上` | Read-only search (`question_search`, `question_get`) |

---

## 2. Verified Online Catalog IDs (`必修数学`)

Confirmed from live `weixue-question-catalog-线上`:
- **Subject**: `subject_id = 9`, `name = "必修数学"` (displayed as `DSE > 必修数学`)
- **Business Tag Tree** (`tag_tree(subject_id=9)`):
  - `category_id = 17` (`DSE业务标签`)
  - `group_id = 60` (`必修数学`)
  - `tag_parent_id = 2138` (`题目序号`), containing `第1题`..`第62题` (`mark = "01".."62"`). If a future book has a section with >62 questions, `--ensure-catalog` in `sync_to_online.py` automatically creates `第63题..第N题`.
- **Chapter Versions (`chapter_version_list(subject_id=9)`)**:
  - Live synced series (`18` books, `86,586` exercises, 100% `EXACT_MATCH` & backbound):
    - **6 English Textbooks** (`1A` `cv=261`, `1B` `cv=267`, `2A` `cv=268`, `2B` `cv=270`, `3A` `cv=271`, `3B` `cv=294`): `8,336` exercises
    - **6 English Teacher Resources** (`1A_TR` `cv=326`, `1B_TR` `cv=377`, `2A_TR` `cv=405`, `2B_TR` `cv=384`, `3A_TR` `cv=369`, `3B_TR` `cv=368`): `37,234` exercises
    - **6 Chinese Teacher Resources** (`1A_TR_CN` `cv=375`, `1B_TR_CN` `cv=386`, `2A_TR_CN` `cv=383`, `2B_TR_CN` `cv=382`, `3A_TR_CN` `cv=385`, `3B_TR_CN` `cv=410`): `41,016` exercises
- **Question Types** (resolved dynamically via `question_type_list` — never hardcode):
  - `"short_answer"` -> `type_id = 12`
  - `"single_choice"` -> `type_id = 7`
  - `"multiple_choice"` -> `type_id = 8`
  - `"fill_blank"` -> `type_id = 11`
  - `"structured"` -> `type_id = 16`

---

## 3. Strict Authoring & Update API Contracts (Hard-Won Lessons)

### A. Image Uploads (`question_asset_upload_image`)
- Max base64 length in schema: `5,592,408` chars (`mimeType`: `image/png`, `image/jpeg`, `image/webp`, `image/gif`).
- Returns `{"operationId": "...", "state": "succeeded", "data": {"url": "https://weixue-public.oss-cn-shenzhen.aliyuncs.com/resource_center/temp/....png", "objectKey": "..."}}`.
- **CRITICAL**: If a concurrent burst or transient error leaves `res["data"] == None` (`state="running"` or `"outcome_unknown"`) for an `idempotencyKey`, retrying with the **same** `idempotencyKey` can return the cached `None` response! Always validate `res["data"]["url"]` and vary the attempt suffix with a timestamped nonce (`_r{attempt}_{ts}`) across 7 retries (already implemented in `scripts/sync_to_online.py`).
- Once submitted via `update-exercise` or `question_import_submit`, the backend automatically ingests `temp/...png` into `production/resource/exercise/...png` with `status: "success"`. Clear `"asset": None`, set `"caption": ""`, and remove `_local_file` before submission.
- **Permanent `/production/` OSS URL Reuse (`_try_reuse_live_production_urls`)**: For unchanged-image updates (e.g. `caption` removal or text/metadata edits where local MD5 matches `uploaded_images.json` and live `cur` already holds permanent `/production/` URLs), `sync_to_online.py` copies `cur`'s permanent URLs directly without re-uploading thousands of expired `/temp/` cache entries!
- **Expired `/resource_center/temp/` Protection (`code = 100014`)**: Cached temp URLs in `sync/uploaded_images.json` expire after ~30–60 min. For target write items NOT eligible for permanent URL reuse, `scripts/sync_to_online.py` automatically runs a **surgical temp-URL refresh** ONLY for images whose cached `/temp/` URL is older than `1800s` (zero wasted uploads on untouched items, zero `code=100014` failures!).

### B. Updating Existing Exercises (`POST admin/resource/exercise/update-exercise`)
Via `question_bank_api_request` (requires `"idempotencyKey"` on all `write=True` POSTs!):
- **Supported**:
  - Updating `content`, `title`, `item_list` stems/answers/analysis, image `src` URLs
  - **In-place `short_answer -> structured` upgrade** (empirically verified 100% across 593 exercises in `1A–3B`!)
  - Growing OR shrinking `item_list` subquestion count (`1 -> 2`, `2 -> 1`, `6 -> 8`, etc.)
  - Growing OR shrinking `options` count on `single_choice`/`multiple_choice` (keep existing `option.id` positionally; omit `id` for newly added options)
  - Updating existing `structured` exercises with `fill_blank` / `marking_points` in-place (**MUST carry back existing `blanks[].id` and `marking_points[].id` matched by `key` or index**, otherwise backend returns `code=100025: "blanks[0]：答题点 ... 已存在，编辑时必须带回它的 ID，不能删掉重建"`; handled automatically by `build_update_payload()` in `scripts/sync_to_online.py`!)
  - Moving `tag[0].chapter_id`, `tag[0].tag_node_ids`, and `business_title_map` (including renumbering after pruning unanswered items!)
- **NOT Supported (`code = 100025: "更新题目不允许切换组织结构"`)**:
  - `single_choice` / `multiple_choice` <-> `structured` (or `single_choice` <-> `short_answer`) cannot update in-place; `sync_to_online.py` automatically falls back to creating a replacement exercise via `question_import_submit` and records `{old_online_id, new_online_id}` in `sync/replaced_old_ids.json`.
  - **Concurrency & Idempotency Hygiene**: Keep `fetch_online_all` at `workers=3` (10 retries) with 1-page `pagination.total` verification when `creates == 0` (prevents `UPSTREAM_TIMEOUT` under multi-shard load), rotate `run_tag` before transient retry passes (prevents reusing a timed-out `idempotencyKey` that returns cached `code=None`), and include image `caption` in `_norm_blocks()` so caption-clearing updates are never skipped.

### C. Batch Creation (`question_import_submit`) & Strict `structured` JSON Schema
- `exercise.tag[0]` must carry:
  ```json
  {
    "subject_id": 9,
    "chapter_id": [6777],
    "knowledge_point_id": [],
    "tag_node_ids": [2139]
  }
  ```
- `exercise.business_title_map[0]` must carry `{"subject_id": 9, "title": "01"}` (two-digit zero-padded string matching `seq`).
- **CRITICAL (`structured` `additionalProperties: false`)**: For `type == "structured"`, `question_import_submit` enforces strict JSON Schema validation (handled automatically by `_sanitize_import_item()` in `scripts/sync_to_online.py`):
  - Forbids `plain_text`, `id`, `question_count`, and `relationTags` on all `item_list` entries.
  - `single_choice` / `multiple_choice` sub-items MUST include `options` (keys ONLY `text`, `text_is_rich`, `search_text`, `is_right`, `sort` — NO `id`/`text_json`) AND a required `answer` array containing the right option object(s).
  - `fill_blank` sub-items MUST have `blanks[]` with ONLY `key`, `name`, `answer`, `accepted_answers` (non-empty unique list).
- Submit at most `50` items per batch and poll `question_import_status` until `status not in (None, "pending", "processing")`.

### D. Deleting Replaced / Merged / Unanswered Online Exercises (`scripts/delete_online_exercises.py`)
`delete-exercise` is NOT in `question_bank_api_list`'s MCP whitelist; instead, use the sanctioned dashboard HTTP API via `scripts/delete_online_exercises.py` (**REQUIRES EXPLICIT USER AUTHORIZATION** per IRON RULE 0!):
- **Endpoint**: `POST http://dashboard.weixue100.cn/tiku/admin/resource/exercise/delete-exercise`
- **Auth Header**: `Authorization: Bearer <X-Question-Bank-Tiku-Token>` (read from `MCP_SERVERS["weixue-question-bank-线上"]["headers"]["X-Question-Bank-Tiku-Token"]` — **NEVER** use `X-Weixue-Editor-Token`, and NEVER print raw tokens!)
- **JSON Body**: `{"id": <online_exercise_id>}` -> returns `{"code": 0, "msg": "OK", "data": []}`.
- **Mandatory Safety Guard**: Always run dry-run first (`scripts/delete_online_exercises.py --ids-file ... --verify-books 1A,1B,...`) which enforces **0 overlap** against ALL active bound IDs across `workspaces/*`, then pass `--execute` ONLY after user approval and verify `live == local, missing=0, extra=0`!

---

## 4. Strict `@weixue/weixue-editor` & `weixue-question-0.1.15` Portable Text Format

`scripts/weixue_builder.py` + `scripts/weixue_0115_rules.py` produce valid 0.1.15-compliant Portable Text automatically from Markdown + `$...$` + `$$...$$` + `*...*` + `\$` (literal `$`) + `make_pt_table(...)`:
- **Text blocks**: `_type: "block"`, `style: "normal"` (omit empty `markDefs`!), `children`:
  - Plain text -> `{"_type": "span", "_key": "...", "text": "..."}` (omit empty `marks`! Only include `"marks": ["strong" | "em" | ...]` when non-empty)
  - LaTeX formula (**0.1.15 hard contract `LATEX_DISPLAY_MODE`**: ALL formulas—including standalone `$$...$$` and multiline `aligned` blocks—MUST use `"displayMode": "inline"`, omit empty `title`/`styles`, and set `"source": "ocr"`):
    `{"_type": "latexFormula", "_key": "...", "latex": "...", "displayMode": "inline", "subject": "math", "source": "ocr"}`
  - Numbered list lines (`(1)(2)(3)`, `(a)(b)(c)`, `I. II. III.`, `①②③`) MUST each be their own separate `block` (never squashed into one `span`).
- **Table blocks (0.1.15)**: Use `make_pt_table(headers, rows, seed_prefix)` (`_type: "table"` -> `tableRow` -> `tableCell(type: "header"|"cell", colspan: 1, rowspan: 1, content: [...])`) for tick-matrix tables and clean regular tables; never leave raw Markdown `| ... |` pipe text.
- **Image blocks** (**ALWAYS `"caption": ""`** — NEVER put raw filenames like `<file>.png` in `caption`, enforced by `compact_portable_text()`, `sync_to_online.py`, and `IMAGE_CAPTION_NONEMPTY = 0` hard gate!):
  ```json
  {
    "_key": "<ikey>-blk",
    "_type": "block",
    "style": "normal",
    "children": [
      {
        "_type": "image",
        "_key": "<ikey>",
        "src": "/workspaces/<book>/<ch>/figures/<file>.png",
        "asset": null,
        "status": "success",
        "caption": "",
        "styles": {
          "display": "block",
          "alignment": "center",
          "verticalAlign": "baseline",
          "width": "auto",
          "height": "auto"
        },
        "display": "block",
        "alignment": "center",
        "width": "auto",
        "height": "auto"
      }
    ]
  }
  ```
- **`short_answer` Form A / Form B (0.1.15 `content` never empty)**:
  - **Form A (with shared background text/figure/table)**: put shared material in top-level `content`, split `(a)`, `(b)`, ... into `exercise.item_list[idx].text` **stripping leading `(a)`/`(b)` labels**.
  - **Form B (no shared material, including single-part `short_answer`)**: put full stem/sub-parts (keeping `(a)`/`(b)` labels) in top-level `content`, and set `item_list[idx].text = []`.
- **`structured` (0.1.15)**: ONLY 1 level of `question_stem` container (`parent_key` forbidden on `question_stem`; non-empty `text`), top-level `material` (`item_key` + `material_keys`), optional `label`, numeric `full_score`, `marking_points` on `short_answer` only.
- **Choice questions (`single_choice` / `multiple_choice`)**: Keep top-level `content: []`, put stem + optional diagram in `item_list[0].text`, and populate each option with `text`, `text_json`, `text_is_rich: true`, `search_text`, and `is_right: true/false` — **never copy leading `A.`/`(B)` letters into option text** (`normalize_option_labels` strips them deterministically).
- **Provenance & State Fingerprint (0.1.15)**: Every item carries local `source` (`path` unlimited-depth array, `bookPage`, `questionNo`, `loc`, `answerLoc` with `kind: booklet|appendix|in-slot|derived`; stripped before online MCP submission). `audit_dataset.py` writes `problems.json` and `checks.json` (`fingerprint`), which `sync_to_online.py` enforces (`CHECKS_REQUIRED`) before any online write.

---

## 5. Local Cache Back-Binding & Targeted Hotfix Contract

After every `scripts/sync_to_online.py --execute` run (or via pure-local `python scripts/backbind_online_ids.py --all` / `sync_to_online.py --book <book_id> --backbind-only`), `weixue_builder.backbind_online_ids()` binds online primary keys back into local caches:

- **Per-question `_meta` fields** (in both `full_book_items.json` and every per-module/per-chapter `items.json`):
  - `_meta.online_id`: integer online exercise ID (`sync/online_id_map.json`)
  - `_meta.online_cv_id`: integer online `chapter_version_id` (`sync/online_ids.json`)
  - `_meta.online_chapter_id`: integer online leaf `chapter_id` (`sync/online_ids.json["chapter_map"]`)
- **Top-level dataset field**:
  - `online_sync`: `{"chapter_version_id": <int>, "question_count": <int>, "total_local": <int>, "id_map_file": "sync/online_id_map.json"}`
- **Manifest fields (`workspaces/manifest.json` -> `documents[]`)**:
  - `onlineCount`, `onlineChapterVersionId`, `onlineBoundCount`
- **Rebuild preservation**: `weixue_builder.sync_book_outputs()` automatically re-hydrates `_meta.online_id` / `_meta.online_cv_id` / `_meta.online_chapter_id` and `online_sync` from `sync/online_id_map.json` whenever present.
- **Cross-book lookup & targeted update**:
  - Locate: `python scripts/backbind_online_ids.py --find <online_id> [...] [--json]` (or `review-app` `/api/find-online-id?id=<online_id>` and URL `/?doc=<book_id>_full&q=<online_id>`)
  - Targeted update (ONLY after explicit user go-live approval): `python scripts/sync_to_online.py --book <book_id> --subject-id 9 --only-online-ids <id1,id2> [--execute]` (also supports `--only-ids-file <json_path>` for local IDs)
