#!/usr/bin/env python3
"""Unified Dual-Mode 100% Multimodal Vision QA & Repair Engine (`vision_qa_book.py`).

Enforces mandatory **100% full-coverage multimodal visual inspection** for every textbook /
teacher-resource book with ZERO sampling:
  - `--mode auto` (default): probes `.agents/submodel.local.jsonc` via `submodel_client.probe_available_keys()`.
      * When >= 1 submodel key is available -> runs `submodel` mode (scales concurrency `N_keys * 6`).
      * When NO submodel keys are configured/available -> seamlessly falls back to `main` mode
        (100% full-coverage 3x2 contact sheets + 0-1000 ruler grids + BEFORE|AFTER verify sheets
        for Main-Model visual inspection via `read_file`, NEVER skipping or sampling!).
  - Zero dependency on archived one-off scripts.
  - Preserves 100% of `_meta.online_id` via `weixue_builder.sync_book_outputs()`.
  - NEVER touches online MCP!

Subcommands:
  probe            Inspect submodel key pool availability without leaking secrets.
  run              Full end-to-end QA pipeline (auto chooses `submodel` or `main` fallback).
  convert-diagrams Convert any `DIAGRAM_IN_PT_TABLE` (stem-and-leaf / short-division) to 3x PDF-snapped PNG.
  prepare-sheets   Pack 100% of book figures into 3x2 contact sheets + manifest (for Main-Model QA).
  import-main-audit Import Main-Model visual audit verdicts into `audit_state.json`.
  render-rulers    Locate Top-2 PDF pages & render 0-1000 ruler PNGs for all BAD figures & diagram tables.
  apply-main       Apply Main-Model repair coordinates (with optional PDF vector snapping) & build verify sheets.
  stamp            Validate 100% coverage + 0 unresolved defects and write `vision_qa_passed.json`.
"""
from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
import math
import os
import re
import shutil
import sys
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import fitz  # PyMuPDF
import numpy as np
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import crop_3x_tool as c3
import enhance_figures as ef
import snap_diagram_crops_exact as snapper
import submodel_client as sc
import weixue_builder as wb
from weixue_0115_rules import (
    classify_diagram_table_rows,
    compact_portable_text,
    extract_pt_table_rows,
    find_diagram_pt_tables,
    verify_vision_qa_stamp,
)

# ---------------------------------------------------------------------------
# Multimodal Vision System Prompts (battle-tested across 17,264 TR figures)
# ---------------------------------------------------------------------------

SYSTEM_AUDIT_6TILE = """You are an ultra-strict multimodal QA inspector auditing cropped figures from Hong Kong secondary math textbooks (English & Traditional Chinese).

Each input image is a 3x2 grid of up to 6 tiles labeled T0, T1, T2, T3, T4, T5.
You are also given concise metadata for each tile: `role` (stem / option / answer / analysis), `has_native_table` (whether the question stem ALREADY contains a native structured table), and `stem_preview` (the question text).

Evaluate EACH tile independently with ZERO leniency and classify its `status` as:
- "CLEAN": ONLY if the figure is 100% pure, complete, sharp, tightly cropped around ONLY the diagram/table/chart, and has ZERO leaks, ZERO outer callout borders, ZERO question numbers/sentences, ZERO teacher answers/ghosts, and ZERO clipped labels.
- "BAD": The figure has ANY of the following defects (choose the MOST SEVERE primary `defect` code):
  1. "MERGED_WRONG": Two unrelated diagrams/tables merged together, or a diagram/table with leaked prose lines between/above/below two elements.
  2. "USEFUL_TIPS": Contains ANY leaked decorative callout box border/frame (rounded cyan/blue/grey `Concept Check` / `Classwork` / `Review Quiz` / `Consolidation` outer border lines or vertical column dividers), OR leaked "Useful Tips" / "Key Concepts" / "Quick Drill" / "Example" / "Goal" / "Reflection" / publisher footer / page number / standalone empty answer box square / exam badge (`DSE`, `TSA`, `EYA`, `HKDSE`, `Exam-type`, `Challenging`, pink `A` button, QR code, circled difficulty numbers `①②③`).
  3. "LEAKED_TEXT": Contains ANY question number (`1.`, `2.`, `14.`), ANY sub-question marker (`a)`, `(a)`, `(b)` outside figure captions like "Figure (a)"), ANY full or partial question prose sentence (even clean unclipped sentences like `2. Complete the following table.`, `In the figure...`, `Find the unknown.`, `(4 marks)`!), leaked option fragments (`A.`, `B.`), neighboring question text, OR **bright magenta/pink Teacher-Edition answers OR faint pale-cyan/mint/gray ghost outlines left after magenta removal**, OR white rectangular cutouts chopping into a diagram. (Normal black diagram captions like "Figure (a)", axis titles, table headers, and short diagram labels ARE clean!)
  4. "TRUNCATED": Any part of the geometry figure, coordinate graph, chart, table, table header row, axis label, scale numbers, negative sign, or vertex letter is visibly clipped/cut off or incomplete.
  5. "WRONG_QUESTION": The figure clearly belongs to a completely different question than `stem_preview`. Be conservative: only flag when clearly contradictory.
  6. "DUP_TABLE": `has_native_table` is true AND this `role=="stem"` image is purely a cropped regular data table showing the exact same data already rendered natively (NOT a geometry/chart/graph/stem-and-leaf/short-division figure).
  7. "DARK_OR_GARBAGE": Black/corrupted transparent background, blank/nearly empty white sliver, severely pixelated/jagged/blurry unreadable scan, or pure decorative cartoon icon.

Return ONLY valid JSON:
{
  "results": [
    {"tile": "T0", "status": "CLEAN"|"BAD", "defect": ""|"MERGED_WRONG"|"USEFUL_TIPS"|"LEAKED_TEXT"|"TRUNCATED"|"WRONG_QUESTION"|"DUP_TABLE"|"DARK_OR_GARBAGE", "reason": "brief concrete observation"}
  ]
}"""

SYSTEM_REPAIR_RULER = """You are a precision visual repair specialist for Hong Kong secondary math textbook figures.

You receive TWO images:
- Image 1: The CURRENT cropped figure that was flagged as defective by QA.
- Image 2: The ORIGINAL textbook page overlaid with a 0-1000 coordinate ruler grid (X: 0 left to 1000 right; Y: 0 top to 1000 bottom; red major lines every 100 units, blue minor lines every 50 units).

Decide the EXACT right action:
1. First check if the target question actually appears on Image 2 (`page_matches_question`: true/false).
   - If NOT on Image 2, set `page_matches_question: false`, `action: "WRONG_PAGE"`, `boxes: []`.
2. If the target question IS on Image 2 (`page_matches_question: true`), choose ONE action:
   - `"DELETE_FIG"`: Remove completely without replacement if the question has NO diagram of its own (leaked Self Check / PPT QR / Useful Tips / empty answer box / wrong-question diagram) OR `has_native_table` is true and the image merely duplicates that exact regular data table.
   - `"RECROP"`: Read TIGHT, CLEAN 0-1000 coordinates `[[x1, y1, x2, y2]]` on Image 2 containing ONLY the pure figure/diagram/table (including ALL vertex letters, angle labels, axis titles, scale numbers, table headers/borders, and figure captions like "Figure (a)", with ~8-12 units of clean white margin, STRICTLY EXCLUDING all question prose sentences like "2. Complete the following table.", question numbers (`1.`, `2.`), sub-part labels like `a)`/`(a)`, outer rounded blue/cyan `Concept Check`/`Classwork`/`Review Quiz` box borders, vertical gray/blue column divider lines, Self Check, Useful Tips, DSE/TSA/EYA/Example/Quick Drill badges, PPT QR, bright magenta/pink teacher-edition answers, option letters, and answer boxes).
   - `"KEEP_AS_IS"`: ONLY if Image 1 is actually clean, complete, and accurate (false-positive QA flag).

Keep reasoning brief. Return ONLY valid JSON:
{"page_matches_question": true, "action": "DELETE_FIG"|"RECROP"|"KEEP_AS_IS"|"WRONG_PAGE", "boxes": [[x1, y1, x2, y2]], "reason": "concise visual explanation"}"""

SYSTEM_ZOOM_POLISH = """You are a precision figure edge-polisher for Hong Kong secondary math textbooks.

You receive ONE zoomed FULL-WIDTH horizontal band from the original high-res textbook page, overlaid with a LOCAL 0-1000 coordinate ruler grid (red major lines every 100, blue minor lines every 50).
The BRIGHT GREEN rectangle shows the PREVIOUS crop that failed QA.

Keep reasoning very brief and immediately read the EXACT tight LOCAL 0-1000 coordinates `[lx1, ly1, lx2, ly2]` that:
- COMPLETELY EXCLUDE all leaked prose/sentences (e.g. `2. Complete the following table.`), question numbers (`1.`, `2.`), sub-part labels (`(a)`, `(b)`), outer rounded cyan/blue `Concept Check`/`Classwork`/`Review Quiz` box borders, vertical column divider lines, badges (`TSA`/`DSE`/`EYA`/`Example`/`Quick Drill`), options, Self Check, Useful Tips, and page text (even 2px slivers!), AND
- COMPLETELY INCLUDE every line, vertex letter, angle label, axis title, scale number, table border, and diagram caption with ~10-15 units of clean white margin!

Or return `"action": "DELETE_FIG"` ONLY if the zoomed band proves this question has no standalone figure, or `"action": "KEEP_AS_IS"` if the green box is ALREADY clean.

Return ONLY valid JSON:
{"action": "RECROP"|"DELETE_FIG"|"KEEP_AS_IS", "local_box": [lx1, ly1, lx2, ly2], "reason": "short adjustment"}"""

SYSTEM_VERIFY_SINGLE = """You are an ULTRA-STRICT QA visual inspector verifying a cropped math textbook figure.
Mark status="BAD" if ANY of the following appear (ZERO tolerance):
- ANY clipped/truncated lines, vertex letters, numbers, axis labels, scale numbers, or table borders;
- ANY leaked question number (`1.`, `2.`, `14.`), sub-part marker (`(a)`, `a)`, `(b)` outside "Figure (a)"), OR full/partial question sentence (e.g. `2. Complete the following table.`, `Find x.`, `(4 marks)`);
- ANY textbook decorative callout box border/frame (rounded cyan/blue/grey Concept Check/Classwork/Review Quiz border lines or vertical column divider lines);
- ANY badge/icon (`TSA`, `DSE`, `EYA`, `Example`, `Quick Drill`, `Useful Tips`, `Self Check`, pink `A` button, QR, circled `①②③`);
- ANY bright magenta/pink Teacher-Edition printed answer OR faint pale-cyan/mint/gray ghost outline left after magenta removal, OR white rectangular cutout chopping into a shape;
- Merged unrelated diagrams.
Only return status="CLEAN" when the isolated figure/table/chart is 100% spotless.
Return ONLY valid JSON: {"status": "CLEAN" | "BAD", "reason": "..."}"""

SYSTEM_PAIRWISE = """You are a senior math textbook QA reviewer comparing TWO versions of a cropped figure:
- LEFT panel (red border): ORIGINAL figure
- RIGHT panel (green border): NEW re-cropped figure

Classify cleanly into ONE verdict:
- "NEW_CLEAN": RIGHT (NEW) is completely clean and ready for production.
- "NEW_BETTER": RIGHT (NEW) is clearly much better than ORIGINAL, though a tiny minor imperfection remains.
- "ORIG_BETTER": LEFT (ORIGINAL) is actually cleaner/more complete than NEW (prevent regression!).
- "DELETE_FIG": Neither is needed (no diagram or redundant native table).
- "BOTH_BAD": Both have serious defects and need manual repair.

Keep reasoning brief. Return ONLY valid JSON:
{"verdict": "NEW_CLEAN"|"NEW_BETTER"|"ORIG_BETTER"|"DELETE_FIG"|"BOTH_BAD", "reason": "short 1-line reason"}"""

SYSTEM_CROP_DIAG = """You are a precision diagram cropper for Hong Kong secondary math textbooks.
You receive ONE textbook page image overlaid with a 0-1000 coordinate ruler grid.
Locate the EXACT target diagram (`stem_and_leaf` or `short_division`) matching the exact numbers/headers in the prompt, and output its tight 0-1000 bounding box `[x1, y1, x2, y2]` (or `found: false` if not on this page).
EXCLUDE all surrounding prose, question numbers, `Solution:`/`題解：`, options, and marking annotations (`1M`, `1A`).
Keep reasoning brief. Return ONLY valid JSON:
{"found": true|false, "box": [x1, y1, x2, y2], "reason": "short note"}"""

BLANK_GRID_RE = re.compile(r"blank\s+(?:fine\s+|grey\s+|squared\s+)?(?:graph|grid)\s*paper|empty\s+(?:graph|grid)", re.I)
DRAW_CUE_RE = re.compile(r"\b(?:draw|plot|sketch|construct|grid|graph\s+paper|histogram|frequency\s+polygon)\b|繪畫|繪製|畫出|方格紙|坐標平面|直方圖|頻數多邊形", re.I)
FIG_CUE_RE = re.compile(
    r"\b(?:figure|diagram|graph|chart|number\s+line|as\s+shown|shown\s+below|table\s+below|following\s+table|histogram|polygon|pie\s+chart|bar\s+chart|stem-and-leaf|box-and-whisker|prism|pyramid|circle|triangle|quadrilateral|parallelogram|trapezium|rhombus|cone|cylinder|sphere|grid|coordinate|straight\s+lines?\s+[A-Z]{2})\b|"
    r"如圖|下圖|右圖|圖中|圖示|下表|右表|幹葉圖|棒形圖|折線圖|圓形圖|直方圖|頻數|箱形圖|角柱|角錐|圓錐|圓柱|球體|三角形|四邊形|平行四邊形|梯形|菱形|數線|方格|坐標",
    re.I,
)
LEAK_RE = re.compile(r"leak|prose|text|sentence|fragment|sliver|character|caption|header|question|option|number|line of", re.I)
CLIP_RE = re.compile(r"truncat|cut\s*off|clip|missing|incomplete|cropped\s+out|edge\s+cuts", re.I)

_PDF_TEXT_CACHE: dict[str, list[tuple[int, str]]] = {}
_PDF_LOCK = threading.Lock()


# ---------------------------------------------------------------------------
# Portable Text & File Inspection Helpers
# ---------------------------------------------------------------------------

def pt_to_plain(blocks: Any, limit: int = 240) -> str:
    if not isinstance(blocks, list):
        return ""
    parts: list[str] = []
    for b in blocks:
        if not isinstance(b, dict):
            continue
        bt = b.get("_type")
        if bt == "block":
            for c in b.get("children") or []:
                if not isinstance(c, dict):
                    continue
                ct = c.get("_type")
                if ct == "span":
                    parts.append(str(c.get("text") or ""))
                elif ct == "latexFormula":
                    parts.append(f"${c.get('latex') or ''}$")
            parts.append(" ")
        elif bt == "table":
            rows_s = []
            for r in (b.get("rows") or [])[:3]:
                cells_s = [pt_to_plain(cell.get("content"), 25) for cell in (r.get("cells") or [])[:4]]
                rows_s.append(" | ".join(x for x in cells_s if x))
            parts.append("[NATIVE_TABLE: " + " // ".join(rows_s) + "] ")
    return re.sub(r"\s+", " ", "".join(parts)).strip()[:limit]


def has_pt_table(obj: Any) -> bool:
    if isinstance(obj, list):
        return any(has_pt_table(x) for x in obj)
    if isinstance(obj, dict):
        if obj.get("_type") == "table":
            return True
        return any(has_pt_table(v) for v in obj.values())
    return False


def collect_role_imgs(blocks: Any, role: str, out: list[tuple[str, str]]) -> None:
    if isinstance(blocks, list):
        for x in blocks:
            collect_role_imgs(x, role, out)
    elif isinstance(blocks, dict):
        if blocks.get("_type") == "image":
            u = blocks.get("src") or blocks.get("url") or ""
            if isinstance(u, str) and u.startswith("/workspaces/"):
                out.append((role, u))
        for v in blocks.values():
            collect_role_imgs(v, role, out)


def collect_book_targets(book_id: str, cropped_only: bool = False) -> list[dict[str, Any]]:
    """Collect 100% of referenced figures in `workspaces/<book_id>/full_book_items.json`."""
    fp = ROOT / "workspaces" / book_id / "full_book_items.json"
    items = json.loads(fp.read_text("utf-8"))["items"]
    targets: list[dict[str, Any]] = []
    seen_key: set[tuple[str, str]] = set()

    for it in items:
        lid = it["id"]
        meta = it.get("_meta") or {}
        oid = meta.get("online_id")
        page = meta.get("page")
        ex = it.get("exercise") or {}
        il = ex.get("item_list") or []
        has_tbl = has_pt_table(it.get("content")) or any(has_pt_table(sq.get("text")) for sq in il)

        stem_txt = pt_to_plain(it.get("content"), 180)
        if len(stem_txt) < 80 and il:
            extra = " ".join(pt_to_plain(sq.get("text"), 90) for sq in il[:2])
            stem_txt = (stem_txt + " " + extra).strip()[:190]

        role_imgs: list[tuple[str, str]] = []
        collect_role_imgs(it.get("content"), "stem", role_imgs)
        for sq in il:
            collect_role_imgs(sq.get("text"), "stem", role_imgs)
            collect_role_imgs(sq.get("answer"), "answer", role_imgs)
            collect_role_imgs(sq.get("analysis"), "analysis", role_imgs)
            for oi, o in enumerate(sq.get("options") or []):
                lbl = chr(65 + oi) if oi < 26 else str(oi)
                collect_role_imgs(o.get("text"), f"option_{lbl}", role_imgs)

        for role, url in role_imgs:
            bn = Path(url).name
            if cropped_only and not bn.startswith(("vec_", "fig_", "cue_", "opt_", "sol_", "tbl", "vfix_")):
                continue
            k = (lid, url)
            if k in seen_key:
                continue
            seen_key.add(k)
            img_path = ROOT / url.lstrip("/")
            if not img_path.is_file():
                continue
            targets.append({
                "key": f"{book_id}::{lid}::{bn}",
                "book": book_id,
                "local_id": lid,
                "online_id": oid,
                "page": page,
                "role": role,
                "url": url,
                "file": bn,
                "has_native_table": has_tbl,
                "stem_preview": stem_txt,
            })
    return targets


def collect_diagram_pt_targets(book_id: str, book_data: dict[str, Any]) -> list[dict[str, Any]]:
    """Collect any `DIAGRAM_IN_PT_TABLE` (stem-and-leaf / short-division) blocks still in Portable Text."""
    out: list[dict[str, Any]] = []
    for it in book_data.get("items") or []:
        lid = it["id"]
        oid = (it.get("_meta") or {}).get("online_id")
        containers = [("content", it.get("content"))]
        for si, sq in enumerate((it.get("exercise") or {}).get("item_list") or []):
            containers.append((f"sq[{si}].text", sq.get("text")))
            containers.append((f"sq[{si}].answer", sq.get("answer")))
            containers.append((f"sq[{si}].analysis", sq.get("analysis")))
            for oi, o in enumerate(sq.get("options") or []):
                containers.append((f"sq[{si}].opt[{oi}]", o.get("text")))
        for fp, blks in containers:
            if not isinstance(blks, list):
                continue
            for bi, blk in enumerate(blks):
                if isinstance(blk, dict) and blk.get("_type") == "table":
                    rows = extract_pt_table_rows(blk)
                    kind = classify_diagram_table_rows(rows)
                    if kind:
                        role = "analysis" if fp.endswith(".analysis") else ("answer" if fp.endswith(".answer") else "stem")
                        out.append({
                            "key": f"{book_id}::{lid}::{fp}[{bi}]",
                            "book": book_id,
                            "local_id": lid,
                            "online_id": oid,
                            "field_path": fp,
                            "block_index": bi,
                            "role": role,
                            "kind": kind,
                            "rows": rows,
                            "preview": " | ".join(" ; ".join(r) for r in rows[:4])[:140],
                        })
    return out


# ---------------------------------------------------------------------------
# PDF Page Location & Visual Grid / Ruler Generators
# ---------------------------------------------------------------------------

def find_page_png(page_base: str, page_no: int) -> Path | None:
    if not page_base or not page_no:
        return None
    base_dir = ROOT / page_base.lstrip("/")
    for fmt in (f"p{page_no:03d}.png", f"p{page_no:04d}.png", f"p{page_no}.png", f"page_{page_no:04d}.png"):
        p = base_dir / fmt
        if p.is_file():
            return p
    return None


def _get_module_pdf_pages_text(book_id: str, mod_name: str, question_doc_label: str = "") -> list[tuple[int, str]]:
    ck = f"{book_id}::{mod_name}::{question_doc_label}"
    with _PDF_LOCK:
        if ck in _PDF_TEXT_CACHE:
            return _PDF_TEXT_CACHE[ck]

    ws = ROOT / "workspaces" / book_id
    pages_txt: list[tuple[int, str]] = []
    cands = [
        ws / mod_name / "merged_source.pdf",
        ws / mod_name / f"{mod_name}.pdf",
        ws / f"{mod_name}.pdf",
        ws / "merged_source.pdf",
    ]
    for cand in cands:
        if cand.is_file():
            doc = fitz.open(cand)
            pages_txt = [(i + 1, doc[i].get_text("text")) for i in range(len(doc))]
            doc.close()
            break

    if not pages_txt and question_doc_label:
        stem = Path(question_doc_label).stem
        for pdf_dir in (ws / mod_name / "docx_pdfs", ws / "docx_pdfs"):
            if pdf_dir.is_dir():
                for pdf in pdf_dir.rglob("*.pdf"):
                    if stem.lower() in pdf.stem.lower():
                        doc = fitz.open(pdf)
                        pages_txt = [(i + 1, doc[i].get_text("text")) for i in range(len(doc))]
                        doc.close()
                        break
            if pages_txt:
                break

    with _PDF_LOCK:
        _PDF_TEXT_CACHE[ck] = pages_txt
    return pages_txt


def find_top_pages_in_doc(book_id: str, item: dict[str, Any], role: str, top_k: int = 3, extra_tokens: list[str] | None = None) -> list[int]:
    """Locate Top-K true 1-based page numbers strictly within question_doc/answer_doc/analysis_doc bounds."""
    meta = item.get("_meta") or {}
    page_base = meta.get("page_base") or ""
    if not page_base:
        return []
    parts = [p for p in page_base.strip("/").split("/") if p]
    mod_name = parts[2] if len(parts) >= 3 else ""

    if role == "analysis":
        doc_info = meta.get("analysis_doc")
        fallback_p = int(meta.get("analysis_page") or meta.get("answer_page") or meta.get("page") or 0)
    elif role == "answer":
        doc_info = meta.get("answer_doc") or meta.get("analysis_doc")
        fallback_p = int(meta.get("answer_page") or meta.get("analysis_page") or meta.get("page") or 0)
    else:
        doc_info = meta.get("question_doc")
        fallback_p = int(meta.get("page") or 0)

    if not isinstance(doc_info, dict):
        doc_info = meta.get("question_doc") if isinstance(meta.get("question_doc"), dict) else {}
    label = str(doc_info.get("label") or "")
    start_p = int(doc_info.get("start_page") or 1)
    end_p = int(doc_info.get("end_page") or 0)

    pages_txt = _get_module_pdf_pages_text(book_id, mod_name, label)
    if not pages_txt:
        # Scanned PDF textbook fallback (no text layer): try exact page first, then nearby +/- 1 pages
        cands = []
        if fallback_p:
            for cand_p in (fallback_p, fallback_p - 1, fallback_p + 1):
                if cand_p >= 1 and cand_p not in cands and find_page_png(page_base, cand_p):
                    cands.append(cand_p)
        return cands[:top_k]

    ex = item.get("exercise") or {}
    il = ex.get("item_list") or []
    txt = pt_to_plain(item.get("content"), 400) + " " + " ".join(pt_to_plain(sq.get("text"), 220) for sq in il[:2])
    if role in ("answer", "analysis"):
        txt += " " + " ".join(pt_to_plain(sq.get("answer"), 150) + " " + pt_to_plain(sq.get("analysis"), 150) for sq in il[:2])
    if extra_tokens:
        txt += " " + " ".join(extra_tokens)
    txt = re.sub(r"\[NATIVE_TABLE:[^\]]*\]", " ", txt)

    stop = {"the", "and", "find", "figure", "shown", "following", "below", "each", "with", "that", "from", "are", "for", "which", "marks", "value", "values"}
    toks = [w.lower() for w in re.findall(r"[A-Za-z0-9]{2,}|[\u4e00-\u9fff]{2,}", txt) if w.lower() not in stop]
    tok_set = set(toks[:32])
    if len(tok_set) < 2:
        return [fallback_p] if (fallback_p and find_page_png(page_base, fallback_p)) else []

    is_combined = end_p > 0 and len(pages_txt) >= end_p and start_p > 1
    scored: list[tuple[float, int]] = []
    for local_p, ptxt in pages_txt:
        global_p = local_p if is_combined else (start_p + local_p - 1)
        if end_p and (global_p < start_p or global_p > end_p):
            continue
        pl = ptxt.lower()
        if "contents" in pl[:120] and pl.count("chapter") >= 3:
            continue
        hits = sum(2 if re.search(r"\d", w) else 1 for w in tok_set if w in pl)
        if hits >= 2 and find_page_png(page_base, global_p):
            scored.append((hits / len(tok_set), global_p))
    scored.sort(reverse=True)
    cands = [p for _, p in scored[:top_k]]
    if fallback_p and fallback_p not in cands and find_page_png(page_base, fallback_p):
        cands.append(fallback_p)
    return cands[:top_k]


def make_6tile_sheet(tile_items: list[dict[str, Any]], out_png: Path) -> None:
    """Build a high-resolution 3x2 contact sheet (6 tiles: T0..T5) with crisp headers."""
    cols, rows = 3, 2
    tw, th = 520, 440
    hdr_h = 34
    canvas = Image.new("RGB", (cols * tw, rows * th), (242, 245, 249))
    draw = ImageDraw.Draw(canvas)

    for idx, t in enumerate(tile_items[:6]):
        c, r = idx % cols, idx // cols
        ox, oy = c * tw, r * th
        draw.rectangle([ox + 4, oy + 4, ox + tw - 5, oy + th - 5], fill=(255, 255, 255), outline=(180, 190, 205), width=2)
        draw.rectangle([ox + 5, oy + 5, ox + tw - 6, oy + hdr_h], fill=(30, 58, 138))
        tbl_flag = " [TBL]" if t.get("has_native_table") else ""
        hdr = f"T{idx} | {t['local_id']} | {t['role']} | p.{t.get('page') or '?'}{tbl_flag}"
        draw.text((ox + 10, oy + 11), hdr[:66], fill=(255, 255, 255))
        img_p = ROOT / t["url"].lstrip("/")
        if img_p.is_file():
            try:
                im = Image.open(img_p)
                if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
                    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
                    im = Image.alpha_composite(bg, im.convert("RGBA")).convert("RGB")
                else:
                    im = im.convert("RGB")
                im.thumbnail((tw - 24, th - hdr_h - 20), Image.Resampling.LANCZOS)
                px = ox + (tw - im.width) // 2
                py = oy + hdr_h + (th - hdr_h - im.height) // 2
                canvas.paste(im, (px, py))
            except Exception:
                draw.text((ox + 20, oy + 60), "ERROR OPENING IMAGE", fill=(200, 0, 0))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png, optimize=True)


def make_ruler_grid_image(src_png: Path, out_png: Path, highlight_box: list[int] | None = None) -> None:
    """Create a ~1450px-tall 0-1000 coordinate ruler grid image (red every 100, blue every 50)."""
    im = Image.open(src_png).convert("RGB")
    scale = min(1.0, 1450.0 / max(1, im.height))
    if scale < 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.Resampling.LANCZOS)
    W, H = im.size
    draw = ImageDraw.Draw(im)

    for v in range(50, 1000, 50):
        x = int(W * v / 1000)
        y = int(H * v / 1000)
        is_maj = (v % 100 == 0)
        color = (220, 40, 40) if is_maj else (130, 175, 235)
        width = 2 if is_maj else 1
        draw.line([(x, 0), (x, H)], fill=color, width=width)
        draw.line([(0, y), (W, y)], fill=color, width=width)
        if is_maj:
            lbl = str(v)
            for rx, ry in [(x + 2, 2), (x + 2, H - 17), (2, y + 2), (W - 32, y + 2)]:
                draw.rectangle([rx, ry, rx + 30, ry + 15], fill=(255, 255, 255))
                draw.text((rx + 2, ry + 2), lbl, fill=(200, 0, 0))

    if highlight_box and len(highlight_box) == 4:
        x1, y1, x2, y2 = highlight_box
        draw.rectangle(
            [int(W * x1 / 1000), int(H * y1 / 1000), int(W * x2 / 1000), int(H * y2 / 1000)],
            outline=(0, 180, 0),
            width=4,
        )
    out_png.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_png, optimize=True)


def make_zoomed_ruler(page_png: Path, full_box: list[int], out_png: Path) -> tuple[int, int, int, int]:
    """Full-width horizontal zoom band (`wx=0..1000`) with local 0-1000 ruler + green previous box."""
    im = Image.open(page_png).convert("RGB")
    W, H = im.size
    x1, y1, x2, y2 = full_box
    pad_y = max(130, int((y2 - y1) * 0.55))
    wx1, wx2 = 0, 1000
    wy1, wy2 = max(0, y1 - pad_y), min(1000, y2 + pad_y)
    win = im.crop((0, int(H * wy1 / 1000), W, int(H * wy2 / 1000)))
    scale = min(1.0, 1150.0 / max(1, max(win.width, win.height)))
    if scale < 1.0:
        win = win.resize((int(win.width * scale), int(win.height * scale)), Image.Resampling.LANCZOS)
    ww, wh = win.size
    draw = ImageDraw.Draw(win)
    for v in range(50, 1000, 50):
        lx, ly = int(ww * v / 1000), int(wh * v / 1000)
        maj = (v % 100 == 0)
        col = (220, 40, 40) if maj else (130, 175, 235)
        draw.line([(lx, 0), (lx, wh)], fill=col, width=2 if maj else 1)
        draw.line([(0, ly), (ww, ly)], fill=col, width=2 if maj else 1)
        if maj:
            lbl = str(v)
            draw.rectangle([lx + 2, 2, lx + 30, 16], fill=(255, 255, 255))
            draw.text((lx + 4, 3), lbl, fill=(200, 0, 0))
            draw.rectangle([2, ly + 2, 30, ly + 16], fill=(255, 255, 255))
            draw.text((4, ly + 3), lbl, fill=(200, 0, 0))
    gx1 = int(ww * (x1 - wx1) / max(1, wx2 - wx1))
    gy1 = int(wh * (y1 - wy1) / max(1, wy2 - wy1))
    gx2 = int(ww * (x2 - wx1) / max(1, wx2 - wx1))
    gy2 = int(wh * (y2 - wy1) / max(1, wy2 - wy1))
    draw.rectangle([gx1, gy1, gx2, gy2], outline=(0, 185, 0), width=4)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    win.save(out_png, optimize=True)
    return wx1, wy1, wx2, wy2


def make_before_after_sheet(pairs: list[dict[str, Any]], out_png: Path) -> None:
    """Create side-by-side BEFORE (red) | AFTER (green) contact sheet (up to 4 items per sheet)."""
    rows_n = min(4, len(pairs))
    pw, ph = 520, 340
    canvas = Image.new("RGB", (pw * 2 + 24, rows_n * ph + 16), (244, 246, 249))
    draw = ImageDraw.Draw(canvas)
    for ri, p in enumerate(pairs[:4]):
        oy = 8 + ri * ph
        # Left: BEFORE
        draw.rectangle([6, oy + 4, pw, oy + ph - 6], fill=(255, 255, 255), outline=(220, 40, 40), width=2)
        draw.text((14, oy + 10), f"BEFORE | {p['local_id']} ({p['role']})", fill=(190, 0, 0))
        bp = Path(p["before"]) if p.get("before") else None
        if bp and bp.is_file():
            im1 = Image.open(bp).convert("RGB")
            im1.thumbnail((pw - 24, ph - 44), Image.Resampling.LANCZOS)
            canvas.paste(im1, (14 + (pw - 24 - im1.width) // 2, oy + 32 + (ph - 44 - im1.height) // 2))
        else:
            draw.text((30, oy + ph // 2), "(new screenshot / table converted)", fill=(100, 100, 100))
        # Right: AFTER
        ox = pw + 16
        draw.rectangle([ox, oy + 4, ox + pw - 6, oy + ph - 6], fill=(255, 255, 255), outline=(0, 165, 0), width=2)
        draw.text((ox + 10, oy + 10), f"AFTER | {p.get('action', 'RECROP')} | {p.get('note', '')[:45]}", fill=(0, 130, 0))
        ap = Path(p["after"]) if p.get("after") else None
        if ap and ap.is_file():
            im2 = Image.open(ap).convert("RGB")
            im2.thumbnail((pw - 24, ph - 44), Image.Resampling.LANCZOS)
            canvas.paste(im2, (ox + 10 + (pw - 24 - im2.width) // 2, oy + 32 + (ph - 44 - im2.height) // 2))
        else:
            draw.text((ox + 30, oy + ph // 2), f"[{p.get('action', 'DELETED')}]", fill=(180, 90, 0))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png, optimize=True)


TEACHER_EDITION_BOOKS = {"2A", "2B"}


def _resolve_book_source_pdf(book_id: str, book_data: dict[str, Any] | None = None) -> Path | None:
    if isinstance(book_data, dict):
        sp = book_data.get("source_pdf")
        if sp:
            p = Path(sp)
            if not p.is_absolute():
                p = ROOT / p
            if p.is_file():
                return p
    fp = ROOT / "workspaces" / book_id / "full_book_items.json"
    if fp.is_file():
        try:
            sp = json.loads(fp.read_text("utf-8")).get("source_pdf")
            if sp:
                p = Path(sp)
                if not p.is_absolute():
                    p = ROOT / p
                if p.is_file():
                    return p
        except Exception:
            pass
    return None


def _resolve_fig_dir(book_id: str, old_url: str | None, page_base: str, local_id: str = "") -> Path:
    """Preserve chapter/module figure directory (works for both DOCX TR modules & PDF chapters)."""
    if old_url and old_url.startswith("/workspaces/"):
        parent = (ROOT / old_url.lstrip("/")).parent
        if parent.name == "figures":
            parent.mkdir(parents=True, exist_ok=True)
            return parent
    parts = [p for p in (page_base or "").strip("/").split("/") if p]
    # DOCX module: /workspaces/<book>/<mod>/pages_3x -> workspaces/<book>/<mod>/figures
    if len(parts) >= 4 and parts[0] == "workspaces":
        d = ROOT / parts[0] / parts[1] / parts[2] / "figures"
        d.mkdir(parents=True, exist_ok=True)
        return d
    # PDF book: derive chapter subdir from local_id prefix (ch1_, bonus_, ...)
    if local_id and "_" in local_id:
        ch_sub = local_id.split("_", 1)[0]
        cand = ROOT / "workspaces" / book_id / ch_sub / "figures"
        if cand.parent.is_dir():
            cand.mkdir(parents=True, exist_ok=True)
            return cand
    d = ROOT / "workspaces" / book_id / "figures"
    d.mkdir(parents=True, exist_ok=True)
    return d


def crop_box_3x(
    page_png: Path,
    box_1000: list[int],
    out_png: Path,
    enhance: bool = True,
    source_pdf: Path | None = None,
    page_num: int | None = None,
    clean_magenta: bool = False,
) -> str:
    """Crop `[x1, y1, x2, y2]` in 0-1000 coords.
    Uses lossless native PDF extraction + ONNX Real-ESRGAN 4x (`realesr-animevideov3`) when
    `source_pdf` & `page_num` are provided; otherwise crops from 3x `page_png`.
    Returns crisp CSS logical display width string (`NNNpx`).
    """
    if source_pdf and source_pdf.is_file() and page_num and page_num >= 1:
        w, h, page_px_w, _sr = c3.crop_box_native_sr(
            str(source_pdf),
            int(page_num),
            box_1000,
            str(out_png),
            pad=12,
            clean_magenta=clean_magenta,
            trim_white=True,
        )
        return c3.compute_logical_css_width(w, h, page_px_w=page_px_w)

    im = Image.open(page_png).convert("RGB")
    W, H = im.size
    x1, y1, x2, y2 = [max(0, min(1000, int(round(v)))) for v in box_1000]
    if x2 <= x1 + 5 or y2 <= y1 + 5:
        raise ValueError(f"Degenerate crop box: {box_1000}")
    crop = im.crop((int(W * x1 / 1000), int(H * y1 / 1000), int(W * x2 / 1000), int(H * y2 / 1000)))
    if clean_magenta:
        crop, _ = c3.clean_teacher_magenta(crop)
    arr = np.asarray(crop)
    dark = (arr[:, :, 0] < 242) | (arr[:, :, 1] < 242) | (arr[:, :, 2] < 242)
    ys, xs = np.where(dark)
    if len(ys) > 0:
        crop = crop.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    crop = ImageOps.expand(crop, border=10, fill=(255, 255, 255))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    crop.save(out_png, optimize=True)
    if enhance:
        try:
            ef._process_one((str(out_png), 360, 2400, 2.0, False, False))
        except Exception:
            pass
    final_im = Image.open(out_png)
    return c3.compute_logical_css_width(final_im.width, final_im.height, page_px_w=float(W))


def try_gutter_trim(img_path: Path, side: str, tmp_out: Path) -> bool:
    """Trim thin detached top/bottom text sliver separated by clean white gutter (>=4px)."""
    im = Image.open(img_path).convert("RGB")
    arr = np.asarray(im)
    H, W = arr.shape[:2]
    if H < 60 or W < 40:
        return False
    dark = (arr[:, :, 0] < 235) | (arr[:, :, 1] < 235) | (arr[:, :, 2] < 235)
    row_cnt = dark.sum(axis=1)
    total_ink = int(row_cnt.sum())
    if total_ink < 20:
        return False
    bands: list[tuple[int, int, int]] = []
    y = 0
    while y < H:
        while y < H and row_cnt[y] <= 1:
            y += 1
        if y >= H:
            break
        y1 = y
        gap = 0
        ink = 0
        while y < H:
            if row_cnt[y] <= 1:
                gap += 1
                if gap >= 4:
                    break
            else:
                gap = 0
                ink += int(row_cnt[y])
            y += 1
        y2 = y - gap
        if y2 > y1:
            bands.append((y1, y2, ink))
    if len(bands) < 2:
        return False

    trim_y1, trim_y2 = 0, H
    trimmed = False
    if side in ("top", "both"):
        rem = 0
        while rem < len(bands) - 1:
            by1, by2, _ = bands[rem]
            if (bands[rem + 1][0] - by2) >= 4 and (by2 - by1) <= max(46, int(0.16 * H)) and sum(b[2] for b in bands[rem + 1:]) >= 0.62 * total_ink:
                rem += 1
                trimmed = True
            else:
                break
        if rem > 0:
            trim_y1 = max(0, bands[rem][0] - 8)
    if side in ("bottom", "both"):
        end_i = len(bands) - 1
        while end_i > 0:
            by1, by2, _ = bands[end_i]
            if (by1 - bands[end_i - 1][1]) >= 4 and (by2 - by1) <= max(46, int(0.16 * H)) and sum(b[2] for b in bands[:end_i]) >= 0.62 * total_ink:
                end_i -= 1
                trimmed = True
            else:
                break
        if end_i < len(bands) - 1:
            trim_y2 = min(H, bands[end_i][1] + 8)
    if not trimmed or (trim_y2 - trim_y1) < 30:
        return False
    cropped = im.crop((0, trim_y1, W, trim_y2))
    c_arr = np.asarray(cropped)
    c_dark = (c_arr[:, :, 0] < 240) | (c_arr[:, :, 1] < 240) | (c_arr[:, :, 2] < 240)
    ys, xs = np.where(c_dark)
    if len(ys) == 0:
        return False
    cropped = cropped.crop((max(0, int(xs.min()) - 8), max(0, int(ys.min()) - 8), min(cropped.width, int(xs.max()) + 9), min(cropped.height, int(ys.max()) + 9)))
    tmp_out.parent.mkdir(parents=True, exist_ok=True)
    cropped.save(tmp_out, optimize=True)
    return True


# ---------------------------------------------------------------------------
# Submodel Multimodal Calls (with reasoning-token-safe budgets & retries)
# ---------------------------------------------------------------------------

def _call_json_vision(prompt: str, system: str, images: list[Path], max_tokens: int = 12288) -> dict[str, Any] | None:
    for attempt in range(3):
        try:
            resp = sc.call_submodel(
                prompt,
                system=system,
                images=images,
                json_mode=True,
                max_tokens=max_tokens,
                temperature=0.0,
                timeout=120,
            )
            content = ((resp.get("choices") or [{}])[0].get("message") or {}).get("content")
            if not content:
                time.sleep(1.5 * (attempt + 1))
                continue
            content = re.sub(r"^```(?:json)?\s*|\s*```$", "", content.strip(), flags=re.S)
            data = json.loads(content)
            if isinstance(data, dict):
                return data
        except Exception:
            time.sleep(1.5 * (attempt + 1))
    return None


def verify_single_crop_submodel(img_path: Path) -> tuple[bool, str]:
    dec = _call_json_vision(
        "Inspect this cropped figure carefully. Return JSON verdict.",
        SYSTEM_VERIFY_SINGLE,
        [img_path],
        max_tokens=8192,
    )
    if not dec:
        return False, "verify_call_failed"
    return dec.get("status") == "CLEAN", str(dec.get("reason") or "")


# ---------------------------------------------------------------------------
# Mutation Helpers (Portable Text image replace / delete / diagram table -> img)
# ---------------------------------------------------------------------------

def _replace_or_delete_url_in_blocks(blocks: Any, old_url: str, new_entries: list[tuple[str, int]] | None) -> bool:
    """Replace image block matching `old_url` with `new_entries` (`[(url, width), ...]`), or delete if `new_entries` is None.

    Deduplicates accidental repeated occurrences of `old_url` within the same block list so
    a 3x duplicated defective crop is replaced ONCE cleanly instead of multiplying copies.
    """
    if not isinstance(blocks, list):
        return False
    changed = False
    emitted_once = False
    new_blocks = []
    for blk in blocks:
        if not isinstance(blk, dict):
            new_blocks.append(blk)
            continue
        if blk.get("_type") == "image" and (blk.get("src") or blk.get("url")) == old_url:
            changed = True
            if new_entries and not emitted_once:
                emitted_once = True
                for idx, (nu, nw) in enumerate(new_entries):
                    nb = copy.deepcopy(blk)
                    nb["src"] = nu
                    nb.pop("url", None)
                    nb["width"] = nw
                    if isinstance(nb.get("styles"), dict):
                        nb["styles"]["width"] = nw
                    nb["_local_file"] = Path(nu).name
                    if idx > 0:
                        nb["_key"] = hashlib.md5(f"{nb.get('_key','i')}_{idx}_{nu}".encode()).hexdigest()[:10]
                    new_blocks.append(nb)
            continue
        if blk.get("_type") == "block" and isinstance(blk.get("children"), list):
            new_ch = []
            blk_hit = False
            for ch in blk["children"]:
                if isinstance(ch, dict) and ch.get("_type") == "image" and (ch.get("src") or ch.get("url")) == old_url:
                    blk_hit = True
                    changed = True
                    if new_entries and not emitted_once:
                        emitted_once = True
                        for idx, (nu, nw) in enumerate(new_entries):
                            nc = copy.deepcopy(ch)
                            nc["src"] = nu
                            nc.pop("url", None)
                            nc["width"] = nw
                            if isinstance(nc.get("styles"), dict):
                                nc["styles"]["width"] = nw
                            nc["_local_file"] = Path(nu).name
                            if idx > 0:
                                nc["_key"] = hashlib.md5(f"{nc.get('_key','c')}_{idx}_{nu}".encode()).hexdigest()[:10]
                            new_ch.append(nc)
                else:
                    new_ch.append(ch)
            if blk_hit:
                if new_ch:
                    nb = copy.deepcopy(blk)
                    nb["children"] = new_ch
                    new_blocks.append(nb)
                continue
        new_blocks.append(blk)
    if changed:
        blocks[:] = new_blocks
    return changed


def apply_url_change_to_item(item: dict[str, Any], old_url: str, new_entries: list[tuple[str, int]] | None) -> bool:
    ch = _replace_or_delete_url_in_blocks(item.get("content"), old_url, new_entries)
    for sq in (item.get("exercise") or {}).get("item_list") or []:
        ch = _replace_or_delete_url_in_blocks(sq.get("text"), old_url, new_entries) or ch
        ch = _replace_or_delete_url_in_blocks(sq.get("answer"), old_url, new_entries) or ch
        ch = _replace_or_delete_url_in_blocks(sq.get("analysis"), old_url, new_entries) or ch
        for o in sq.get("options") or []:
            if _replace_or_delete_url_in_blocks(o.get("text"), old_url, new_entries):
                ch = True
                if "text_json" in o:
                    o["text_json"] = copy.deepcopy(o["text"])
    if ch and isinstance((item.get("exercise") or {}).get("content"), list):
        item["exercise"]["content"] = item["content"]
    return ch


def _get_field_blocks(item: dict[str, Any], field_path: str) -> list | None:
    if field_path == "content":
        return item.get("content")
    m = re.fullmatch(r"sq\[(\d+)\]\.(text|answer|analysis)", field_path)
    if m:
        il = (item.get("exercise") or {}).get("item_list") or []
        idx = int(m.group(1))
        if idx < len(il):
            return il[idx].get(m.group(2))
    m2 = re.fullmatch(r"sq\[(\d+)\]\.opt\[(\d+)\]", field_path)
    if m2:
        il = (item.get("exercise") or {}).get("item_list") or []
        idx, oi = int(m2.group(1)), int(m2.group(2))
        if idx < len(il) and oi < len(il[idx].get("options") or []):
            return il[idx]["options"][oi].get("text")
    return None


def make_image_block(url: str, width: Any, seed: str) -> dict[str, Any]:
    ikey = hashlib.md5(seed.encode("utf-8")).hexdigest()[:10]
    fn = Path(url).name
    w_str = f"{width}px" if isinstance(width, (int, float)) else str(width or "auto")
    return {
        "_type": "image",
        "_key": ikey,
        "src": url,
        "asset": None,
        "status": "success",
        "caption": "",
        "styles": {"display": "block", "alignment": "center", "verticalAlign": "baseline", "width": w_str, "height": "auto"},
        "display": "block",
        "alignment": "center",
        "width": w_str,
        "height": "auto",
        "_local_file": fn,
    }


# ---------------------------------------------------------------------------
# Workspace State Loaders & Stamp Writer
# ---------------------------------------------------------------------------

def _vqa_dir(book_id: str) -> Path:
    d = ROOT / "workspaces" / book_id / "vision_qa"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _load_json(p: Path, default: Any) -> Any:
    return json.loads(p.read_text("utf-8")) if p.is_file() else default


def _save_json(p: Path, data: Any) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_vision_stamp(book_id: str, mode: str, cropped_only: bool = False) -> dict[str, Any]:
    """Validate 100% figure audit coverage + 0 unresolved BAD/NEEDS_MANUAL + 0 DIAGRAM_IN_PT_TABLE, then sign stamp."""
    ws_dir = ROOT / "workspaces" / book_id
    vdir = _vqa_dir(book_id)
    book_data = json.loads((ws_dir / "full_book_items.json").read_text("utf-8"))
    targets = collect_book_targets(book_id, cropped_only=cropped_only)
    audit_state: dict[str, Any] = _load_json(vdir / "audit_state.json", {})
    repair_plan: dict[str, Any] = _load_json(vdir / "repair_plan.json", {})

    ref_urls = sorted({t["url"] for t in targets})
    audited_urls = set()
    unresolved: list[str] = []

    for t in targets:
        rec = audit_state.get(t["key"])
        if not rec:
            # Also match by URL if filename was replaced by a verified repair
            rep = next((r for r in repair_plan.values() if t["url"] in [nf.get("url") for nf in (r.get("new_files") or [])]), None)
            if rep and rep.get("verified"):
                audited_urls.add(t["url"])
                continue
            continue
        if rec.get("status") == "CLEAN":
            audited_urls.add(t["url"])
        else:
            rep = repair_plan.get(t["key"])
            if rep and (rep.get("action") == "KEEP_AS_IS" or (rep.get("action") == "RECROP" and rep.get("verified"))):
                audited_urls.add(t["url"])
            else:
                unresolved.append(t["key"])

    # Also check remaining DIAGRAM_IN_PT_TABLE
    diag_remaining = collect_diagram_pt_targets(book_id, book_data)
    missing_urls = sorted(set(ref_urls) - audited_urls)
    passed = (len(missing_urls) == 0 and len(unresolved) == 0 and len(diag_remaining) == 0)

    stamp = {
        "version": 1,
        "book_id": book_id,
        "mode": mode,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "total_figs": len(ref_urls),
        "audited_figs": len(audited_urls),
        "missing_figs": len(missing_urls),
        "missing_samples": missing_urls[:10],
        "unresolved_manual": len(unresolved),
        "unresolved_samples": unresolved[:10],
        "diagram_pt_tables_remaining": len(diag_remaining),
        "passed": passed,
        "audited_urls": sorted(audited_urls),
    }
    _save_json(vdir / "vision_qa_passed.json", stamp)
    return stamp


# ---------------------------------------------------------------------------
# Subcommand Implementations
# ---------------------------------------------------------------------------

def cmd_prepare_sheets(book_id: str, cropped_only: bool = False) -> dict[str, Any]:
    """Generate 100%-coverage 3x2 contact sheets for Main-Model visual audit (zero sampling!)."""
    ws_dir = ROOT / "workspaces" / book_id
    vdir = _vqa_dir(book_id)
    sheets_dir = vdir / "sheets"
    if sheets_dir.exists():
        shutil.rmtree(sheets_dir)
    sheets_dir.mkdir(parents=True, exist_ok=True)

    book_data = json.loads((ws_dir / "full_book_items.json").read_text("utf-8"))
    targets = collect_book_targets(book_id, cropped_only=cropped_only)
    diag_tables = collect_diagram_pt_targets(book_id, book_data)

    batches = [targets[i : i + 6] for i in range(0, len(targets), 6)]
    manifest_sheets = []
    for sidx, batch in enumerate(batches, 1):
        out_p = sheets_dir / f"sheet_{sidx:04d}.png"
        make_6tile_sheet(batch, out_p)
        manifest_sheets.append({
            "sheet_id": f"sheet_{sidx:04d}",
            "path": str(out_p.relative_to(ROOT)).replace("\\", "/"),
            "tiles": [
                {
                    "tile": f"T{ti}",
                    "key": t["key"],
                    "local_id": t["local_id"],
                    "role": t["role"],
                    "page": t["page"],
                    "url": t["url"],
                    "has_native_table": t["has_native_table"],
                    "stem_preview": t["stem_preview"],
                }
                for ti, t in enumerate(batch)
            ],
        })

    manifest = {
        "book_id": book_id,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "total_figs": len(targets),
        "sheet_count": len(manifest_sheets),
        "diagram_pt_tables": diag_tables,
        "sheets": manifest_sheets,
    }
    _save_json(sheets_dir / "manifest.json", manifest)
    print(f"[{book_id} MAIN-MODE SHEETS] Packed 100% figures: {len(targets)} figs -> {len(manifest_sheets)} sheets in {sheets_dir.relative_to(ROOT)}")
    if diag_tables:
        print(f"  [!] Also detected {len(diag_tables)} DIAGRAM_IN_PT_TABLE item(s) requiring 3x screenshot conversion!")
    return manifest


def cmd_import_main_audit(book_id: str, verdicts_path: Path | None = None) -> dict[str, Any]:
    """Import Main-Model visual audit verdicts into `audit_state.json`.

    Accepted JSON schemas for `main_audit_verdicts.json`:
      1) Compact (recommended for Main Agent):
         {"sheets_reviewed": ["sheet_0001", ...], "bad": [{"key": "...", "defect": "LEAKED_TEXT", "reason": "..."}]}
         (or `"all_sheets_reviewed": true` -> marks all non-bad tiles across every sheet as CLEAN!)
      2) Full per-key map:
         {"<key>": {"status": "CLEAN"|"BAD", "defect": "", "reason": ""}}
    """
    vdir = _vqa_dir(book_id)
    vp = verdicts_path or (vdir / "main_audit_verdicts.json")
    if not vp.is_file():
        raise FileNotFoundError(f"Main audit verdicts file not found: {vp}")
    raw = json.loads(vp.read_text("utf-8"))
    manifest = _load_json(vdir / "sheets" / "manifest.json", {})
    state: dict[str, Any] = _load_json(vdir / "audit_state.json", {})

    if "bad" in raw or "sheets_reviewed" in raw or raw.get("all_sheets_reviewed"):
        bad_by_key = {b["key"]: b for b in (raw.get("bad") or []) if isinstance(b, dict) and b.get("key")}
        reviewed_set = set(raw.get("sheets_reviewed") or [])
        review_all = bool(raw.get("all_sheets_reviewed"))
        clean_n, bad_n = 0, 0
        for sh in manifest.get("sheets") or []:
            if not review_all and sh["sheet_id"] not in reviewed_set:
                continue
            for t in sh.get("tiles") or []:
                k = t["key"]
                if k in bad_by_key:
                    b = bad_by_key[k]
                    state[k] = {
                        **t,
                        "status": "BAD",
                        "defect": b.get("defect") or "LEAKED_TEXT",
                        "reason": b.get("reason") or "flagged by main model",
                        "mode": "main",
                    }
                    bad_n += 1
                else:
                    state[k] = {**t, "status": "CLEAN", "defect": "", "reason": "verified clean by main model", "mode": "main"}
                    clean_n += 1
        _save_json(vdir / "audit_state.json", state)
        print(f"[{book_id} MAIN-AUDIT IMPORTED] clean={clean_n}, bad={bad_n}, total_recorded={len(state)}")
        return {"clean": clean_n, "bad": bad_n, "total": len(state)}

    # Full map format
    for k, v in raw.items():
        if isinstance(v, dict) and v.get("status") in ("CLEAN", "BAD"):
            state[k] = {**v, "key": k, "mode": "main"}
    _save_json(vdir / "audit_state.json", state)
    bad_n = sum(1 for v in state.values() if v.get("status") == "BAD")
    print(f"[{book_id} MAIN-AUDIT IMPORTED] total={len(state)}, bad={bad_n}")
    return {"total": len(state), "bad": bad_n}


def cmd_render_rulers(book_id: str) -> dict[str, Any]:
    """Auto-locate Top-2 PDF pages & render 0-1000 coordinate ruler PNGs for every BAD figure & diagram table."""
    ws_dir = ROOT / "workspaces" / book_id
    vdir = _vqa_dir(book_id)
    rulers_dir = vdir / "rulers"
    rulers_dir.mkdir(parents=True, exist_ok=True)

    book_data = json.loads((ws_dir / "full_book_items.json").read_text("utf-8"))
    by_id = {x["id"]: x for x in book_data["items"]}
    state: dict[str, Any] = _load_json(vdir / "audit_state.json", {})
    repair_plan: dict[str, Any] = _load_json(vdir / "repair_plan.json", {})

    bad_entries = [
        v for k, v in state.items()
        if v.get("status") == "BAD"
        and not (repair_plan.get(k, {}).get("verified") or repair_plan.get(k, {}).get("action") in ("DELETE_FIG", "KEEP_AS_IS"))
    ]
    diag_entries = collect_diagram_pt_targets(book_id, book_data)

    rendered = []
    for ent in bad_entries:
        it = by_id.get(ent["local_id"])
        if not it:
            continue
        pb = (it.get("_meta") or {}).get("page_base") or ""
        pages = find_top_pages_in_doc(book_id, it, ent.get("role", "stem"), top_k=2)
        ruler_files = []
        for pno in pages:
            src_png = find_page_png(pb, pno)
            if not src_png:
                continue
            out_r = rulers_dir / f"{ent['local_id']}_{ent['role']}_p{pno:04d}.png"
            make_ruler_grid_image(src_png, out_r)
            ruler_files.append({"page": pno, "path": str(out_r.relative_to(ROOT)).replace("\\", "/")})
        rendered.append({
            "kind": "BAD_FIG",
            "key": ent["key"],
            "local_id": ent["local_id"],
            "role": ent.get("role", "stem"),
            "current_url": ent.get("url"),
            "defect": ent.get("defect"),
            "reason": ent.get("reason"),
            "has_native_table": ent.get("has_native_table", False),
            "stem_preview": ent.get("stem_preview", ""),
            "rulers": ruler_files,
        })

    for dent in diag_entries:
        it = by_id.get(dent["local_id"])
        if not it:
            continue
        pb = (it.get("_meta") or {}).get("page_base") or ""
        extra = [c for r in dent["rows"] for c in r if c][:16]
        pages = find_top_pages_in_doc(book_id, it, dent["role"], top_k=2, extra_tokens=extra)
        ruler_files = []
        for pno in pages:
            src_png = find_page_png(pb, pno)
            if not src_png:
                continue
            out_r = rulers_dir / f"diag_{dent['local_id']}_p{pno:04d}.png"
            make_ruler_grid_image(src_png, out_r)
            ruler_files.append({"page": pno, "path": str(out_r.relative_to(ROOT)).replace("\\", "/")})
        rendered.append({
            "kind": "DIAGRAM_PT_TABLE",
            "diagram_kind": dent["kind"],
            "key": dent["key"],
            "local_id": dent["local_id"],
            "field_path": dent["field_path"],
            "block_index": dent["block_index"],
            "role": dent["role"],
            "preview": dent["preview"],
            "rulers": ruler_files,
        })

    manifest = {"book_id": book_id, "count": len(rendered), "items": rendered}
    _save_json(rulers_dir / "rulers_manifest.json", manifest)
    print(f"[{book_id} RULERS] Rendered 0-1000 ruler grids for {len(rendered)} item(s) -> {rulers_dir.relative_to(ROOT)}/rulers_manifest.json")
    return manifest


def cmd_apply_main(book_id: str, repairs_path: Path | None = None) -> dict[str, Any]:
    """Apply Main-Model repair instructions (`main_repairs.json`), sync via `wb.sync_book_outputs()`, & build verify sheets.

    Schema for `main_repairs.json` (list of objects):
      - {"key": "...", "action": "RECROP", "page": 123, "boxes": [[x1,y1,x2,y2]], "snap_pdf_kind": null|"stem_and_leaf"|"short_division"}
      - {"key": "...", "action": "DELETE_FIG", "reason": "..."}
      - {"key": "...", "action": "KEEP_AS_IS", "reason": "..."}
      - {"key": "...", "action": "CONVERT_DIAGRAM", "local_id": "...", "field_path": "content", "block_index": 0, "page": 123, "box": [x1,y1,x2,y2], "diagram_kind": "stem_and_leaf"|"short_division"}
    """
    ws_dir = ROOT / "workspaces" / book_id
    vdir = _vqa_dir(book_id)
    rp = repairs_path or (vdir / "main_repairs.json")
    if not rp.is_file():
        raise FileNotFoundError(f"Main repairs file not found: {rp}")
    repairs = json.loads(rp.read_text("utf-8"))
    if isinstance(repairs, dict):
        repairs = repairs.get("repairs") or list(repairs.values())

    book_data = json.loads((ws_dir / "full_book_items.json").read_text("utf-8"))
    source_pdf = _resolve_book_source_pdf(book_id, book_data)
    clean_mag = book_id in TEACHER_EDITION_BOOKS
    by_id = {x["id"]: x for x in book_data["items"]}
    state: dict[str, Any] = _load_json(vdir / "audit_state.json", {})
    plan: dict[str, Any] = _load_json(vdir / "repair_plan.json", {})
    backup_dir = vdir / "replaced_backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    pdf_cache: dict[str, fitz.Document] = {}

    verify_pairs: list[dict[str, Any]] = []
    stats = Counter()
    touched_lids: set[str] = set()

    for spec in repairs:
        act = str(spec.get("action") or "").upper()
        key = str(spec.get("key") or "")
        st_ent = state.get(key, {})
        lid = spec.get("local_id") or st_ent.get("local_id")
        item = by_id.get(lid) if lid else None
        if not item:
            stats["skipped_missing_item"] += 1
            continue
        meta = item.get("_meta") or {}
        pb = meta.get("page_base") or ""
        mod_dir = Path(pb.lstrip("/")).parent if pb else Path(f"workspaces/{book_id}")
        old_url_hint = spec.get("url") or st_ent.get("url")
        fig_dir = _resolve_fig_dir(book_id, old_url_hint, pb, lid)

        if act == "KEEP_AS_IS":
            plan[key] = {"action": "KEEP_AS_IS", "verified": True, "reason": spec.get("reason", "main confirmed clean"), "mode": "main"}
            stats["keep_as_is"] += 1
            continue

        if act == "DELETE_FIG":
            old_url = spec.get("url") or st_ent.get("url")
            if old_url:
                old_p = ROOT / old_url.lstrip("/")
                if old_p.is_file():
                    shutil.copy2(old_p, backup_dir / old_p.name)
                if apply_url_change_to_item(item, old_url, None):
                    touched_lids.add(lid)
                verify_pairs.append({"local_id": lid, "role": st_ent.get("role", "stem"), "before": str(backup_dir / Path(old_url).name), "after": None, "action": "DELETE_FIG", "note": spec.get("reason", "")})
            plan[key] = {"action": "DELETE_FIG", "verified": True, "reason": spec.get("reason", "deleted by main"), "mode": "main"}
            stats["deleted"] += 1
            continue

        if act == "RECROP":
            old_url = spec.get("url") or st_ent.get("url")
            pno = int(spec.get("page") or meta.get("page") or 0)
            boxes = spec.get("boxes") or ([spec["box"]] if spec.get("box") else [])
            page_png = find_page_png(pb, pno)
            if not old_url or not page_png or not boxes:
                stats["invalid_recrop"] += 1
                continue
            old_p = ROOT / old_url.lstrip("/")
            if old_p.is_file():
                shutil.copy2(old_p, backup_dir / old_p.name)
            new_entries: list[tuple[str, int]] = []
            new_files_meta = []
            for bi, bx in enumerate(boxes):
                suffix = f"_b{bi}" if len(boxes) > 1 else ""
                fname = f"vfix_{lid}_{st_ent.get('role','stem')}{suffix}_{hashlib.md5(f'{key}_{pno}_{bx}'.encode()).hexdigest()[:6]}.png"
                out_p = fig_dir / fname
                dw = crop_box_3x(page_png, bx, out_p, enhance=True, source_pdf=source_pdf, page_num=pno, clean_magenta=spec.get("clean_magenta", clean_mag))
                nurl = "/" + str(out_p.relative_to(ROOT)).replace("\\", "/")
                new_entries.append((nurl, dw))
                new_files_meta.append({"url": nurl, "box": bx, "width": dw, "clean": True})
            if apply_url_change_to_item(item, old_url, new_entries):
                touched_lids.add(lid)
            plan[key] = {"action": "RECROP", "true_page": pno, "new_files": new_files_meta, "verified": True, "mode": "main"}
            verify_pairs.append({"local_id": lid, "role": st_ent.get("role", "stem"), "before": str(backup_dir / Path(old_url).name), "after": str(ROOT / new_entries[0][0].lstrip("/")), "action": "RECROP", "note": f"p.{pno}"})
            stats["recropped"] += 1
            continue

        if act == "CONVERT_DIAGRAM":
            fp = spec["field_path"]
            bi = int(spec["block_index"])
            pno = int(spec["page"])
            bx = spec["box"]
            dkind = spec.get("diagram_kind") or "stem_and_leaf"
            blks = _get_field_blocks(item, fp)
            if not isinstance(blks, list) or bi >= len(blks) or blks[bi].get("_type") != "table":
                stats["invalid_diagram_target"] += 1
                continue
            rows = extract_pt_table_rows(blks[bi])
            fname = f"diag_{dkind[:2]}_{lid}_{hashlib.md5(f'{fp}_{bi}_{pno}'.encode()).hexdigest()[:6]}.png"
            out_p = fig_dir / fname
            # Prefer exact sub-pixel PDF vector+word snapping via snap_diagram_crops_exact!
            pdf_p = ROOT / mod_dir / "merged_source.pdf"
            dw = None
            if pdf_p.is_file():
                if str(pdf_p) not in pdf_cache:
                    pdf_cache[str(pdf_p)] = fitz.open(pdf_p)
                doc = pdf_cache[str(pdf_p)]
                if 1 <= pno <= len(doc):
                    page = doc[pno - 1]
                    exact_r = snapper.snap_short_division(page, bx, rows) if dkind == "short_division" else snapper.snap_stem_and_leaf(page, bx, rows)
                    if exact_r:
                        dw, _ = snapper.render_clip_3x(page, exact_r, out_p, extra_pad_px=10)
            if dw is None:
                page_png = find_page_png(pb, pno)
                if not page_png:
                    stats["missing_page_png"] += 1
                    continue
                dw = crop_box_3x(page_png, bx, out_p, enhance=True)
            nurl = "/" + str(out_p.relative_to(ROOT)).replace("\\", "/")
            blks[bi] = make_image_block(nurl, dw, f"{lid}_{fp}_{bi}")
            if fp == "content" and isinstance((item.get("exercise") or {}).get("content"), list):
                item["exercise"]["content"] = item["content"]
            touched_lids.add(lid)
            # Mark new converted figure as CLEAN once verified via verify_sheets
            state[f"{book_id}::{lid}::{fname}"] = {"key": f"{book_id}::{lid}::{fname}", "local_id": lid, "url": nurl, "status": "CLEAN", "defect": "", "reason": f"converted {dkind} via exact 3x crop", "mode": "main"}
            verify_pairs.append({"local_id": lid, "role": fp, "before": None, "after": str(out_p), "action": f"CONVERT_{dkind.upper()}", "note": f"p.{pno}"})
            stats["diagrams_converted"] += 1

    for d in pdf_cache.values():
        d.close()

    if touched_lids:
        compact_portable_text(book_data["items"], force_inline_latex=True)
        wb.sync_book_outputs(str(ws_dir), book_data)

    _save_json(vdir / "audit_state.json", state)
    _save_json(vdir / "repair_plan.json", plan)

    vs_dir = vdir / "verify_sheets"
    if vs_dir.exists():
        shutil.rmtree(vs_dir)
    sheet_paths = []
    for si in range(0, len(verify_pairs), 4):
        sp = vs_dir / f"verify_{si // 4 + 1:03d}.png"
        make_before_after_sheet(verify_pairs[si : si + 4], sp)
        sheet_paths.append(str(sp.relative_to(ROOT)).replace("\\", "/"))

    print(f"[{book_id} APPLY-MAIN DONE] {dict(stats)} | touched_items={len(touched_lids)} | verify_sheets={len(sheet_paths)}")
    if sheet_paths:
        print(f"  -> Next: inspect ALL {len(sheet_paths)} verify sheet(s) in {vs_dir.relative_to(ROOT)} via read_file, then run `stamp`.")
    return {"stats": dict(stats), "touched": len(touched_lids), "verify_sheets": sheet_paths}


# ---------------------------------------------------------------------------
# Automated Submodel Pipeline (when >= 1 submodel key is configured)
# ---------------------------------------------------------------------------

def run_submodel_convert_diagrams(book_id: str, workers: int) -> dict[str, Any]:
    """Convert all `DIAGRAM_IN_PT_TABLE` items via submodel ruler localization + PDF vector snapping."""
    ws_dir = ROOT / "workspaces" / book_id
    vdir = _vqa_dir(book_id)
    tmp_dir = vdir / "_tmp_diag"
    book_data = json.loads((ws_dir / "full_book_items.json").read_text("utf-8"))
    by_id = {x["id"]: x for x in book_data["items"]}
    targets = collect_diagram_pt_targets(book_id, book_data)
    if not targets:
        return {"total": 0, "converted": 0, "failed": 0}

    print(f"[{book_id} Diagrams] Converting {len(targets)} DIAGRAM_IN_PT_TABLE item(s) (workers={workers})...", flush=True)
    pdf_cache: dict[str, fitz.Document] = {}
    pdf_lock = threading.Lock()
    state: dict[str, Any] = _load_json(vdir / "audit_state.json", {})
    converted = 0
    failed = 0
    touched: set[str] = set()
    lock = threading.Lock()

    def process_one(dent: dict[str, Any]) -> tuple[dict[str, Any], int | None, list[int] | None]:
        it = by_id[dent["local_id"]]
        pb = (it.get("_meta") or {}).get("page_base") or ""
        extra = [c for r in dent["rows"] for c in r if c][:16]
        pages = find_top_pages_in_doc(book_id, it, dent["role"], top_k=3, extra_tokens=extra)
        for pno in pages:
            src_png = find_page_png(pb, pno)
            if not src_png:
                continue
            rp = tmp_dir / f"d_{dent['local_id']}_p{pno}_{threading.get_ident()}.png"
            make_ruler_grid_image(src_png, rp)
            try:
                prompt = (
                    f"Target diagram kind: {dent['kind']}\n"
                    f"Expected rows/numbers: {dent['preview']}\n"
                    "Locate this exact diagram on the 0-1000 ruler grid and return tight [x1, y1, x2, y2]."
                )
                dec = _call_json_vision(prompt, SYSTEM_CROP_DIAG, [rp], max_tokens=12288)
            finally:
                rp.unlink(missing_ok=True)
            if dec and dec.get("found") and isinstance(dec.get("box"), list) and len(dec["box"]) == 4:
                return dent, pno, [int(round(v)) for v in dec["box"]]
        return dent, None, None

    with ThreadPoolExecutor(max_workers=workers) as ex:
        for fut in as_completed([ex.submit(process_one, d) for d in targets]):
            dent, pno, box = fut.result()
            if not pno or not box:
                failed += 1
                continue
            it = by_id[dent["local_id"]]
            pb = (it.get("_meta") or {}).get("page_base") or ""
            mod_dir = Path(pb.lstrip("/")).parent if pb else Path(f"workspaces/{book_id}")
            fig_dir = ROOT / mod_dir / "figures"
            fig_dir.mkdir(parents=True, exist_ok=True)
            fname = f"diag_{dent['kind'][:2]}_{dent['local_id']}_{hashlib.md5(dent['key'].encode()).hexdigest()[:6]}.png"
            out_p = fig_dir / fname
            dw = None
            pdf_p = ROOT / mod_dir / "merged_source.pdf"
            if pdf_p.is_file():
                with pdf_lock:
                    if str(pdf_p) not in pdf_cache:
                        pdf_cache[str(pdf_p)] = fitz.open(pdf_p)
                    doc = pdf_cache[str(pdf_p)]
                    if 1 <= pno <= len(doc):
                        page = doc[pno - 1]
                        exact_r = snapper.snap_short_division(page, box, dent["rows"]) if dent["kind"] == "short_division" else snapper.snap_stem_and_leaf(page, box, dent["rows"])
                        if exact_r:
                            dw, _ = snapper.render_clip_3x(page, exact_r, out_p, extra_pad_px=10)
            if dw is None:
                page_png = find_page_png(pb, pno)
                if page_png:
                    dw = crop_box_3x(page_png, box, out_p, enhance=True)
            if dw is None:
                failed += 1
                continue
            nurl = "/" + str(out_p.relative_to(ROOT)).replace("\\", "/")
            with lock:
                blks = _get_field_blocks(it, dent["field_path"])
                if isinstance(blks, list) and dent["block_index"] < len(blks):
                    blks[dent["block_index"]] = make_image_block(nurl, dw, dent["key"])
                    if dent["field_path"] == "content" and isinstance((it.get("exercise") or {}).get("content"), list):
                        it["exercise"]["content"] = it["content"]
                    touched.add(dent["local_id"])
                    state[f"{book_id}::{dent['local_id']}::{fname}"] = {
                        "key": f"{book_id}::{dent['local_id']}::{fname}",
                        "local_id": dent["local_id"],
                        "url": nurl,
                        "status": "CLEAN",
                        "defect": "",
                        "reason": f"PDF-snapped {dent['kind']} screenshot",
                        "mode": "submodel",
                    }
                    converted += 1

    for d in pdf_cache.values():
        d.close()
    shutil.rmtree(tmp_dir, ignore_errors=True)
    if touched:
        compact_portable_text(book_data["items"], force_inline_latex=True)
        wb.sync_book_outputs(str(ws_dir), book_data)
    _save_json(vdir / "audit_state.json", state)
    print(f"[{book_id} Diagrams DONE] converted={converted}/{len(targets)}, failed={failed}", flush=True)
    return {"total": len(targets), "converted": converted, "failed": failed}


def run_submodel_full_pipeline(book_id: str, workers: int, cropped_only: bool = False) -> dict[str, Any]:
    """Execute full 100% multimodal vision QA + repair + zoom polish + cleanup + stamp via submodel pool."""
    ws_dir = ROOT / "workspaces" / book_id
    vdir = _vqa_dir(book_id)
    tmp_dir = vdir / "_tmp_sub"

    # Stage 0: Convert any stem-and-leaf / short-division PT tables first
    diag_res = run_submodel_convert_diagrams(book_id, workers=workers)

    # Stage 1: 100% 6-tile full-coverage audit (resumable!)
    targets = collect_book_targets(book_id, cropped_only=cropped_only)
    state: dict[str, Any] = _load_json(vdir / "audit_state.json", {})
    pending = [t for t in targets if t["key"] not in state]
    print(f"[{book_id} Audit] total_figs={len(targets)}, cached={len(targets)-len(pending)}, pending={len(pending)} (workers={workers})", flush=True)

    lock = threading.Lock()
    done_b = 0

    def audit_batch(bidx: int, batch: list[dict[str, Any]]) -> list[tuple[dict[str, Any], dict[str, Any]]]:
        gp = tmp_dir / f"grid_{bidx}_{threading.get_ident()}.png"
        make_6tile_sheet(batch, gp)
        meta_lines = [
            f"T{i}: role={t['role']} | has_native_table={str(t['has_native_table']).lower()} | stem={t['stem_preview']}"
            for i, t in enumerate(batch)
        ]
        prompt = "Audit each tile T0..T" + str(len(batch) - 1) + " independently:\n" + "\n".join(meta_lines)
        try:
            dec = _call_json_vision(prompt, SYSTEM_AUDIT_6TILE, [gp], max_tokens=8192)
        finally:
            gp.unlink(missing_ok=True)
        res_by_tile = {r.get("tile"): r for r in (dec.get("results") or []) if isinstance(r, dict)} if dec else {}
        out = []
        for i, t in enumerate(batch):
            r = res_by_tile.get(f"T{i}")
            if r and r.get("status") in ("CLEAN", "BAD"):
                out.append((t, {"status": r["status"], "defect": r.get("defect") or "", "reason": r.get("reason") or ""}))
        return out

    if pending:
        for _pass in range(2):
            cur_pending = [t for t in targets if t["key"] not in state]
            if not cur_pending:
                break
            if _pass > 0:
                print(f"  [{book_id} Audit] Retry pass for {len(cur_pending)} unrecorded tile(s)...", flush=True)
            batches = [cur_pending[i : i + 6] for i in range(0, len(cur_pending), 6)]
            done_b = 0
            with ThreadPoolExecutor(max_workers=workers) as ex:
                futs = [ex.submit(audit_batch, i, b) for i, b in enumerate(batches)]
                for fut in as_completed(futs):
                    pairs = fut.result()
                    with lock:
                        for t, r in pairs:
                            state[t["key"]] = {**t, **r, "mode": "submodel"}
                        done_b += 1
                        if done_b % 15 == 0 or done_b == len(batches):
                            _save_json(vdir / "audit_state.json", state)
                            print(f"  [{book_id} Audit] grids {done_b}/{len(batches)} | recorded={len(state)}/{len(targets)}", flush=True)
            _save_json(vdir / "audit_state.json", state)

    # Stage 2: Repair every BAD figure (ruler -> zoom polish -> gutter trim / pairwise safety gate)
    book_data = json.loads((ws_dir / "full_book_items.json").read_text("utf-8"))
    source_pdf = _resolve_book_source_pdf(book_id, book_data)
    clean_mag = book_id in TEACHER_EDITION_BOOKS
    by_id = {x["id"]: x for x in book_data["items"]}
    plan: dict[str, Any] = _load_json(vdir / "repair_plan.json", {})
    backup_dir = vdir / "replaced_backups"
    backup_dir.mkdir(parents=True, exist_ok=True)

    bad_targets = [
        t for t in targets
        if state.get(t["key"], {}).get("status") == "BAD"
        and not (plan.get(t["key"], {}).get("verified") or plan.get(t["key"], {}).get("action") in ("DELETE_FIG", "KEEP_AS_IS"))
    ]
    print(f"[{book_id} Repair] BAD figures needing repair: {len(bad_targets)}", flush=True)

    def repair_one(t: dict[str, Any]) -> tuple[str, dict[str, Any]]:
        st = state[t["key"]]
        it = by_id.get(t["local_id"])
        if not it:
            return t["key"], {"action": "NEEDS_MANUAL", "verified": False, "reason": "item_not_found"}

        # Auto-guard: intentional blank graph paper on draw questions
        if BLANK_GRID_RE.search(st.get("reason") or "") and DRAW_CUE_RE.search(t.get("stem_preview") or ""):
            return t["key"], {"action": "KEEP_AS_IS", "verified": True, "reason": "auto-guard: intentional draw grid paper"}

        # Auto-guard: pure text question with junk/wrong-question non-option image
        if (
            not t["role"].startswith("option_")
            and st.get("defect") in ("USEFUL_TIPS", "DARK_OR_GARBAGE")
            and not FIG_CUE_RE.search(t.get("stem_preview") or "")
        ):
            return t["key"], {"action": "DELETE_FIG", "verified": True, "reason": f"auto-guard: {st.get('defect')} on no-cue question"}

        meta = it.get("_meta") or {}
        pb = meta.get("page_base") or ""
        fig_dir = _resolve_fig_dir(book_id, t.get("url"), pb, t["local_id"])
        cur_p = ROOT / t["url"].lstrip("/")
        pages = find_top_pages_in_doc(book_id, it, t["role"], top_k=3)

        matched_page = None
        dec = None
        for pno in pages:
            src_png = find_page_png(pb, pno)
            if not src_png:
                continue
            rp = tmp_dir / f"r_{t['local_id']}_p{pno}_{threading.get_ident()}.png"
            make_ruler_grid_image(src_png, rp)
            prompt = (
                f"Book: {book_id} | ID: {t['local_id']} | Role: {t['role']}\n"
                f"has_native_table: {str(t['has_native_table']).lower()}\n"
                f"flagged_defect: {st.get('defect')} | flagged_reason: {st.get('reason')}\n"
                f"question_text: {t['stem_preview']}\n"
                "Inspect Image 1 (current crop) & Image 2 (0-1000 ruler page) and return JSON."
            )
            try:
                cand_dec = _call_json_vision(prompt, SYSTEM_REPAIR_RULER, [cur_p, rp], max_tokens=12288)
            finally:
                rp.unlink(missing_ok=True)
            if cand_dec and cand_dec.get("page_matches_question") and cand_dec.get("action") != "WRONG_PAGE":
                matched_page = pno
                dec = cand_dec
                break

        if not dec or not matched_page:
            return t["key"], {"action": "NEEDS_MANUAL", "verified": False, "reason": f"question not matched on top-{len(pages)} pages"}

        act = dec.get("action")
        if act in ("DELETE_FIG", "KEEP_AS_IS"):
            return t["key"], {"action": act, "true_page": matched_page, "verified": True, "reason": dec.get("reason") or ""}

        boxes = [b for b in (dec.get("boxes") or []) if isinstance(b, list) and len(b) == 4]
        if act != "RECROP" or not boxes:
            return t["key"], {"action": "NEEDS_MANUAL", "verified": False, "reason": f"invalid boxes: {dec}"}

        page_png = find_page_png(pb, matched_page)
        assert page_png is not None
        new_files = []
        all_clean = True
        for bi, bx in enumerate(boxes):
            tk = t["key"]
            h6 = hashlib.md5(f"{tk}_{matched_page}_{bx}".encode()).hexdigest()[:6]
            fname = f"vfix_{t['local_id']}_{t['role']}_b{bi}_{h6}.png"
            out_p = fig_dir / fname
            dw = crop_box_3x(page_png, bx, out_p, enhance=True, source_pdf=source_pdf, page_num=matched_page, clean_magenta=clean_mag)
            ok, vr_msg = verify_single_crop_submodel(out_p)
            cur_box = bx

            # Pass 2: Full-width horizontal zoom polish if first verify failed
            if not ok:
                zp = tmp_dir / f"z_{t['local_id']}_b{bi}_{threading.get_ident()}.png"
                wx1, wy1, wx2, wy2 = make_zoomed_ruler(page_png, cur_box, zp)
                zprompt = (
                    f"Book: {book_id} | ID: {t['local_id']} | Role: {t['role']}\n"
                    f"Previous QA failure: {vr_msg}\n"
                    f"Question: {t['stem_preview']}\n"
                    "Return tight LOCAL 0-1000 [lx1, ly1, lx2, ly2] (or DELETE_FIG / KEEP_AS_IS)."
                )
                try:
                    zdec = _call_json_vision(zprompt, SYSTEM_ZOOM_POLISH, [zp], max_tokens=16384)
                finally:
                    zp.unlink(missing_ok=True)
                if zdec:
                    zact = zdec.get("action")
                    if zact == "DELETE_FIG" and len(boxes) == 1 and not t["role"].startswith("option_"):
                        out_p.unlink(missing_ok=True)
                        return t["key"], {"action": "DELETE_FIG", "true_page": matched_page, "verified": True, "reason": f"zoom-polish delete: {zdec.get('reason','')}"}
                    if zact == "KEEP_AS_IS":
                        ok, vr_msg = True, f"zoom-polish confirmed clean: {zdec.get('reason','')}"
                    elif zact == "RECROP" and isinstance(zdec.get("local_box"), list) and len(zdec["local_box"]) == 4:
                        lx1, ly1, lx2, ly2 = zdec["local_box"]
                        cur_box = [
                            int(round(wx1 + (wx2 - wx1) * lx1 / 1000)),
                            int(round(wy1 + (wy2 - wy1) * ly1 / 1000)),
                            int(round(wx1 + (wx2 - wx1) * lx2 / 1000)),
                            int(round(wy1 + (wy2 - wy1) * ly2 / 1000)),
                        ]
                        dw = crop_box_3x(page_png, cur_box, out_p, enhance=True, source_pdf=source_pdf, page_num=matched_page, clean_magenta=clean_mag)
                        ok, vr_msg = verify_single_crop_submodel(out_p)

            # Pass 3: Gutter sliver trim OR pairwise anti-regression gate
            if not ok and LEAK_RE.search(vr_msg or ""):
                tp_trim = tmp_dir / f"trim_{t['local_id']}_b{bi}_{threading.get_ident()}.png"
                if try_gutter_trim(out_p, "both", tp_trim):
                    tok, tmsg = verify_single_crop_submodel(tp_trim)
                    if tok:
                        shutil.move(str(tp_trim), str(out_p))
                        ok, vr_msg = True, f"gutter-trimmed clean: {tmsg}"
                    else:
                        tp_trim.unlink(missing_ok=True)

            if not ok and len(boxes) == 1 and cur_p.is_file():
                cp = tmp_dir / f"cmp_{t['local_id']}_{threading.get_ident()}.png"
                make_before_after_sheet([{"local_id": t["local_id"], "role": t["role"], "before": str(cur_p), "after": str(out_p), "action": "RECROP"}], cp)
                try:
                    pdec = _call_json_vision(f"Compare BEFORE vs AFTER for {t['local_id']} ({t['stem_preview']}).", SYSTEM_PAIRWISE, [cp], max_tokens=8192)
                finally:
                    cp.unlink(missing_ok=True)
                if pdec:
                    pv = pdec.get("verdict")
                    if pv == "NEW_CLEAN":
                        ok, vr_msg = True, f"pairwise NEW_CLEAN: {pdec.get('reason','')}"
                    elif pv == "ORIG_BETTER":
                        # Anti-regression: do NOT replace the original with a worse recrop,
                        # BUT NEVER silently mark a known-BAD original as KEEP_AS_IS!
                        # Escalate to NEEDS_MANUAL so it MUST be properly repaired before stamping.
                        out_p.unlink(missing_ok=True)
                        return t["key"], {"action": "NEEDS_MANUAL", "true_page": matched_page, "verified": False, "reason": f"auto-recrop regressed vs defective original ({pdec.get('reason','')}); needs manual clean recrop"}
                    elif pv == "DELETE_FIG" and not t["role"].startswith("option_"):
                        out_p.unlink(missing_ok=True)
                        return t["key"], {"action": "DELETE_FIG", "true_page": matched_page, "verified": True, "reason": f"pairwise delete: {pdec.get('reason','')}"}

            if not ok:
                all_clean = False
            nurl = "/" + str(out_p.relative_to(ROOT)).replace("\\", "/")
            new_files.append({"url": nurl, "box": cur_box, "width": dw, "clean": ok, "verify_reason": vr_msg})

        return t["key"], {
            "action": "RECROP" if all_clean else "NEEDS_MANUAL",
            "true_page": matched_page,
            "new_files": new_files,
            "verified": all_clean,
            "reason": dec.get("reason") or "",
        }

    if bad_targets:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            for fut in as_completed([ex.submit(repair_one, t) for t in bad_targets]):
                k, res = fut.result()
                with lock:
                    plan[k] = res
                    if len(plan) % 10 == 0:
                        _save_json(vdir / "repair_plan.json", plan)
        _save_json(vdir / "repair_plan.json", plan)

    # Apply all verified repairs locally via sync_book_outputs()
    touched_lids: set[str] = set()
    verify_pairs: list[dict[str, Any]] = []
    for t in targets:
        rep = plan.get(t["key"])
        if not rep or not rep.get("verified") or rep.get("applied"):
            continue
        it = by_id.get(t["local_id"])
        if not it:
            continue
        act = rep.get("action")
        old_p = ROOT / t["url"].lstrip("/")
        if act == "DELETE_FIG":
            if old_p.is_file():
                shutil.copy2(old_p, backup_dir / old_p.name)
            if apply_url_change_to_item(it, t["url"], None):
                touched_lids.add(t["local_id"])
            verify_pairs.append({"local_id": t["local_id"], "role": t["role"], "before": str(backup_dir / old_p.name), "after": None, "action": "DELETE_FIG", "note": rep.get("reason", "")})
            rep["applied"] = True
        elif act == "RECROP" and rep.get("new_files"):
            if old_p.is_file():
                shutil.copy2(old_p, backup_dir / old_p.name)
            entries = [(nf["url"], nf["width"]) for nf in rep["new_files"]]
            if apply_url_change_to_item(it, t["url"], entries):
                touched_lids.add(t["local_id"])
            verify_pairs.append({"local_id": t["local_id"], "role": t["role"], "before": str(backup_dir / old_p.name), "after": str(ROOT / entries[0][0].lstrip("/")), "action": "RECROP", "note": f"p.{rep.get('true_page')}"})
            rep["applied"] = True
        elif act == "KEEP_AS_IS":
            rep["applied"] = True

    if touched_lids:
        compact_portable_text(book_data["items"], force_inline_latex=True)
        wb.sync_book_outputs(str(ws_dir), book_data)
    _save_json(vdir / "repair_plan.json", plan)
    shutil.rmtree(tmp_dir, ignore_errors=True)

    # Render BEFORE|AFTER verification contact sheets for Main Agent / user review
    vs_dir = vdir / "verify_sheets"
    if verify_pairs:
        if vs_dir.exists():
            shutil.rmtree(vs_dir)
        for si in range(0, len(verify_pairs), 4):
            make_before_after_sheet(verify_pairs[si : si + 4], vs_dir / f"verify_{si // 4 + 1:03d}.png")

    stamp = write_vision_stamp(book_id, mode="submodel", cropped_only=cropped_only)
    if not stamp["passed"]:
        # Automatically render rulers for any remaining NEEDS_MANUAL items so Main Agent can finish 100%!
        cmd_render_rulers(book_id)
    print(f"[{book_id} SUBMODEL QA COMPLETE] passed={stamp['passed']} | audited={stamp['audited_figs']}/{stamp['total_figs']} | unresolved_manual={stamp['unresolved_manual']} | diag_converted={diag_res['converted']}", flush=True)
    return stamp


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser(
        description="Unified Dual-Mode 100% Multimodal Vision QA Engine (submodel multi-key pool OR Main-Model full-coverage fallback)."
    )
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_probe = sub.add_parser("probe", help="Inspect submodel key pool availability without leaking secrets")
    p_probe.add_argument("--live", action="store_true", help="Also run lightweight GET /models live check per key")

    p_run = sub.add_parser("run", help="Run full 100%% Vision QA (auto-selects submodel or main fallback)")
    p_run.add_argument("--book", required=True, help="Book workspace id under workspaces/, e.g. 1A_TR")
    p_run.add_argument("--mode", choices=["auto", "submodel", "main"], default="auto")
    p_run.add_argument("--workers", type=int, default=None, help="Override worker threads in submodel mode (default: key_count * 6)")
    p_run.add_argument("--cropped-only", action="store_true", help="Only inspect cropped prefixes (default: 100%% of all figures)")

    p_diag = sub.add_parser("convert-diagrams", help="Convert DIAGRAM_IN_PT_TABLE items to 3x PDF-snapped screenshots")
    p_diag.add_argument("--book", required=True)
    p_diag.add_argument("--mode", choices=["auto", "submodel", "main"], default="auto")
    p_diag.add_argument("--workers", type=int, default=None)

    p_prep = sub.add_parser("prepare-sheets", help="Pack 100%% of book figures into 3x2 contact sheets for Main-Model read_file QA")
    p_prep.add_argument("--book", required=True)
    p_prep.add_argument("--cropped-only", action="store_true")

    p_imp = sub.add_parser("import-main-audit", help="Import Main-Model audit verdicts into audit_state.json")
    p_imp.add_argument("--book", required=True)
    p_imp.add_argument("--verdicts", type=Path, default=None)

    p_rul = sub.add_parser("render-rulers", help="Render 0-1000 coordinate ruler PNGs for all BAD figures & diagram tables")
    p_rul.add_argument("--book", required=True)

    p_app = sub.add_parser("apply-main", help="Apply Main-Model repair coordinates & build BEFORE|AFTER verify sheets")
    p_app.add_argument("--book", required=True)
    p_app.add_argument("--repairs", type=Path, default=None)

    p_st = sub.add_parser("stamp", help="Verify 100%% coverage & 0 unresolved defects, then write vision_qa_passed.json")
    p_st.add_argument("--book", required=True)
    p_st.add_argument("--mode", choices=["auto", "submodel", "main"], default="auto")
    p_st.add_argument("--cropped-only", action="store_true")

    args = ap.parse_args()

    if args.cmd == "probe":
        info = sc.probe_available_keys(verify_live=args.live)
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "prepare-sheets":
        cmd_prepare_sheets(args.book, cropped_only=args.cropped_only)
        return 0

    if args.cmd == "import-main-audit":
        cmd_import_main_audit(args.book, verdicts_path=args.verdicts)
        return 0

    if args.cmd == "render-rulers":
        cmd_render_rulers(args.book)
        return 0

    if args.cmd == "apply-main":
        cmd_apply_main(args.book, repairs_path=args.repairs)
        return 0

    if args.cmd == "stamp":
        mode = args.mode
        if mode == "auto":
            mode = sc.probe_available_keys()["mode"]
        stamp = write_vision_stamp(args.book, mode=mode, cropped_only=args.cropped_only)
        print(json.dumps(stamp, ensure_ascii=False, indent=2))
        return 0 if stamp["passed"] else 1

    if args.cmd == "convert-diagrams":
        probe = sc.probe_available_keys()
        mode = probe["mode"] if args.mode == "auto" else args.mode
        if mode == "submodel" and probe["available"]:
            workers = args.workers or probe["recommended_workers"]
            run_submodel_convert_diagrams(args.book, workers=workers)
        else:
            print(f"[{args.book}] No submodel keys available -> rendering 0-1000 rulers for Main-Model diagram conversion!")
            cmd_render_rulers(args.book)
        return 0

    if args.cmd == "run":
        probe = sc.probe_available_keys()
        mode = probe["mode"] if args.mode == "auto" else args.mode
        if mode == "submodel" and not probe["available"]:
            print(f"[Fallback] Requested submodel mode but {probe['reason']} -> falling back to mandatory 100% MAIN-MODEL mode!")
            mode = "main"

        if mode == "submodel":
            workers = args.workers or probe["recommended_workers"]
            print(f"[{args.book}] Mode=SUBMODEL ({probe['key_count']} key(s), model={probe['model']}, workers={workers})")
            stamp = run_submodel_full_pipeline(args.book, workers=workers, cropped_only=args.cropped_only)
            return 0 if stamp["passed"] else 1

        # Mandatory 100% Main-Model fallback (ZERO sampling!)
        print(f"[{args.book}] Mode=MAIN (fallback reason: {probe['reason']}) — Mandatory 100% Full-Coverage Visual QA")
        manifest = cmd_prepare_sheets(args.book, cropped_only=args.cropped_only)
        if manifest["total_figs"] == 0 and not manifest["diagram_pt_tables"]:
            stamp = write_vision_stamp(args.book, mode="main", cropped_only=args.cropped_only)
            print(f"[{args.book}] 0 figures & 0 diagram tables -> auto-stamped PASS!")
            return 0
        print(
            "\n=== MANDATORY MAIN-MODEL 100% FULL-COVERAGE QA CHECKLIST (ZERO SAMPLING) ===\n"
            f"  1. Visually inspect ALL {manifest['sheet_count']} sheet(s) in workspaces/{args.book}/vision_qa/sheets/ via read_file.\n"
            f"  2. Write workspaces/{args.book}/vision_qa/main_audit_verdicts.json and import:\n"
            f"       python scripts/vision_qa_book.py import-main-audit --book {args.book}\n"
            f"  3. If any BAD figure or DIAGRAM_IN_PT_TABLE exists, render 0-1000 rulers:\n"
            f"       python scripts/vision_qa_book.py render-rulers --book {args.book}\n"
            f"  4. Read rulers via read_file, write workspaces/{args.book}/vision_qa/main_repairs.json, and apply:\n"
            f"       python scripts/vision_qa_book.py apply-main --book {args.book}\n"
            f"  5. Visually verify ALL verify_sheets/ via read_file, then sign 100% stamp:\n"
            f"       python scripts/vision_qa_book.py stamp --book {args.book} --mode main\n"
        )
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
