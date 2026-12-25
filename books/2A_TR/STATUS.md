# 2A teacher resource recording status

## Source-link repair after user screenshot

The missing Further Practice original pages are now exported (528/528). Fake page-one fallback has been removed. Unlocated pages remain null; the UI can open the correctly bounded document with an explicit unlocated notice, or shows "原页未就绪" while source export is incomplete. An unavailable module no longer inherits Workbook's 263-page total. Approval is blocked for unavailable originals, including batch approval. Draft exports retain the quality gate and are named as drafts.

All 30 questions in Further Practice Basic 1.2 were visually compared against question pages10–17, short answers19, and solution pages54–62 using the five saved verification sheets. Exact page checks are recorded in visual_checks.json against the two source MD5s. Q8 answer begins56 although its repeated stem is on55; Q12 analysis begins57 although its answer is on56; Q24 answer starts60 although its repeated stem is on59. Browser clicks and actual rendered screenshots confirmed these three cases. The browser is left at 04.02 Basic · 1.2 with question1 on10 and its answer/analysis on54.

Four real-source regression tests pass. Three modified Vue components compile. Referenced page PNGs have been mechanically checked for existence and PNG signatures (page_link_validation.json); this does not constitute full-book visual acceptance. Full-book sync remains blocked. Do not describe the remaining modules or all 5604 questions as verified.

The user approved DSE > 必修数学 and books/2A_TR/CATALOG.md (9 modules, 197 leaves) in chat.

Reproduce: inventory.py -> docx_extract.py -> prepare.py -> build_book.py -> enhance_figures.py -> audit_dataset.py.

Current result is a REVIEW DRAFT: 5604 questions / 7391 subquestions, 197 source question documents, duplicate leaf/sequence keys=0, parse errors=0. 907 PNG figures enhanced. No online catalog creation, image upload or exercise writes have been performed.

Quality gates remain open: all exact question/answer page mappings require verification; 692 records contain Word vector drawings; 140 contain uncertain formulas; 8 choice alignments and 14 empty item_list answers reported by static audit. Some source prep worksheets contain no answers for proof exercises. Do not insert answer placeholders or mark these passed. All 907 figures still need individual AI visual verification. Static audit currently FAILS (see workspaces/2A_TR/audit.log).

The detached export was resumed with prepare.py (pid 24508 at launch); logs: prepare.resumed.log / prepare.resumed.err.log and each module/export.log. Finish worker waits for every module page_map and complete 3x page set, then rebuilds, enhances, and audits; it never syncs or clears visual-review gates. Do not launch duplicate exporters. A separate 1B export process exists and must not be interrupted.

Known parsing hazards to resolve visually: floating formulas preceding a numbered question in SolQAS; source answer typo Workbook Ch1 section1.2 Q1(a) says 5ab+2a rather than the factorized result shown in its solution; short formula-only stems cause weak text-layer page matches. Do not accept heuristic page locations without visual checking.

Current browser review: http://127.0.0.1:5501/?doc=2A_TR_full. Basic Workbook text, LaTeX and 3-way document controls render; full acceptance has NOT passed.

scripts/sync_to_online.py now rejects datasets carrying quality_gate.ready_for_sync=false before catalog or asset writes. Only mark ready after all mandatory visual, coverage, answer, static and review-app gates pass, then obtain final upload approval, dry-run, execute, and verify online==local and missing_map==0.
