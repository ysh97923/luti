# -*- coding: utf-8 -*-
"""
Step D1 + D2 for `4B_TR_CN` (培生 高中數學與生活【教师资源 中文版】 4B).
1. Scans the 4B CN teacher resource directory, deduplicates Guided editions,
   duplicate folders, and counterpart PDFs, and writes `books/4B_TR_CN/sources.json`.
2. Merges each module's native publisher vector PDFs into
   `workspaces/4B_TR_CN/<mod>/merged_source.pdf` + `page_map.json`,
   and renders 3x PNG pages into `workspaces/4B_TR_CN/<mod>/pages_3x/`.
"""
import argparse
import concurrent.futures
import json
import os
import re
import sys
import fitz
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOK_ID = "4B_TR_CN"
BOOK_NAME = "培生 高中數學與生活【教师资源 中文版】 4B"
SERIES = "培生 高中數學與生活【教师资源 中文版】"
BASE_REL = "docs/培生 高中數學與生活【教师资源 中文版】/培生 高中數學與生活【教师资源 中文版】4B"
BASE_DIR = os.path.join(ROOT, BASE_REL)
MANIFEST_PATH = os.path.join(ROOT, "books", BOOK_ID, "sources.json")
WS_DIR = os.path.join(ROOT, "workspaces", BOOK_ID)

MODULE_SPEC = [
    ("caq", "01 持續評核試卷套", "25-評估資源-持續評核試卷套（最新）"),
    ("final_exam", "02 期終試卷", "26-評估資源-期中期末考试卷（更新至26年）"),
    ("qb", "03 題目庫", "27-評估資源-題目庫"),
    ("adv_mcq", "04 進階 MCQ 特訓班", "12-DSE 資源-進階 MCQ 特訓班"),
    ("ct_mcq", "05 跨課題 MCQ 特訓班", "10-DSE 資源基础MCQ 特訓班"),
    ("arev", "06 額外重溫練習", "22-練習資源-額外重温練習"),
    ("bews", "07 鞏固及強化工作紙", "23-練習資源-鞏固及強化工作紙"),
    ("lesson_ws", "08 課堂工作紙", "24-練習資源-課堂工作紙"),
    ("remedial", "09 補底工作紙", "21-練習資源-補底工作紙"),
]


def infer_role(mod: str, stem: str) -> str:
    low = stem.lower()
    if mod in ("caq", "final_exam"):
        return "solution" if "_marking" in low else "question"
    if mod == "qb":
        if "_sol_" in low or low.endswith("_sol"):
            return "solution"
        return "question"
    if mod in ("adv_mcq", "ct_mcq"):
        if "_answers_" in low or "_answer_" in low:
            return "answer"
        if "_solution" in low:
            return "solution"
        return "question"
    if mod in ("arev", "bews"):
        if "_ans_" in low or low.endswith("_ans"):
            return "answer"
        if "_sol_" in low or low.endswith("_sol"):
            return "solution"
        return "question"
    if mod == "lesson_ws":
        if "_ans_" in low:
            return "answer"
        if "_te" in low:
            return "solution"
        return "question"
    if mod == "remedial":
        if "_te_" in low or low.endswith("_te"):
            return "solution"
        return "question"
    return "question"


def infer_chapter(rel_path: str, stem: str):
    m = re.search(r"4B(0[6-9]|10)", rel_path + " " + stem, re.I)
    if m:
        return int(m.group(1))
    return None


def safe_key_str(mod: str, idx: int, stem: str) -> str:
    clean = re.sub(r"[^A-Za-z0-9_&-]+", "_", stem).strip("_")
    if len(clean) > 48:
        clean = clean[:48].rstrip("_")
    return f"{mod}_{idx:03d}_{clean}"


def build_sources_manifest() -> dict:
    sources = []
    skipped = []
    mod_order = [m for m, _, _ in MODULE_SPEC]
    mod_titles = {m: t for m, t, _ in MODULE_SPEC}

    for mod, mod_title, top_dir in MODULE_SPEC:
        mod_abs = os.path.join(BASE_DIR, top_dir)
        if not os.path.isdir(mod_abs):
            raise FileNotFoundError(f"Module dir not found: {mod_abs}")

        pdf_by_stem = {}
        all_files = []
        for r, ds, fs in os.walk(mod_abs):
            ds.sort()
            for f in sorted(fs):
                if f.startswith("~$") or f.startswith(".~"):
                    skipped.append({
                        "path": os.path.relpath(os.path.join(r, f), BASE_DIR).replace("\\", "/"),
                        "reason": "temp_lock",
                    })
                    continue
                abs_p = os.path.join(r, f)
                rel_p = os.path.relpath(abs_p, BASE_DIR).replace("\\", "/")
                stem, ext = os.path.splitext(f)
                ext = ext.lower()
                if ext == ".pdf":
                    pdf_by_stem.setdefault(stem, []).append(rel_p)
                all_files.append((rel_p, stem, ext))

        idx = 0
        for rel_p, stem, ext in all_files:
            if ext == ".pdf":
                skipped.append({"path": rel_p, "reason": "docx_counterpart"})
                continue
            if ext != ".docx":
                skipped.append({"path": rel_p, "reason": f"unsupported_{ext}"})
                continue
            if mod == "lesson_ws" and ("guidelessonws" in rel_p.lower() or "[guided]" in stem.lower()):
                skipped.append({"path": rel_p, "reason": "guided_duplicate_edition"})
                continue

            idx += 1
            role = infer_role(mod, stem)
            ch = infer_chapter(rel_p, stem)
            pdf_matches = pdf_by_stem.get(stem, [])
            if not pdf_matches:
                raise FileNotFoundError(f"Missing native PDF counterpart for {rel_p}")
            # Pick pdf in same subdir if multiple, else first
            src_dir = os.path.dirname(rel_p)
            pdf_rel = next((p for p in pdf_matches if os.path.dirname(p) == src_dir), pdf_matches[0])
            sources.append({
                "key": safe_key_str(mod, idx, stem),
                "module": mod,
                "role": role,
                "chapter": ch,
                "label": stem,
                "sub_dir": os.path.relpath(os.path.dirname(os.path.join(BASE_DIR, rel_p)), mod_abs).replace("\\", "/"),
                "path": rel_p,
                "pdf_path": pdf_rel,
            })

    # Record skipped duplicate folder explicitly
    dup_dir = os.path.join(BASE_DIR, "重复文件")
    if os.path.isdir(dup_dir):
        for r, ds, fs in os.walk(dup_dir):
            ds.sort()
            for f in sorted(fs):
                rel_p = os.path.relpath(os.path.join(r, f), BASE_DIR).replace("\\", "/")
                skipped.append({"path": rel_p, "reason": "duplicate_folder"})

    manifest = {
        "book_id": BOOK_ID,
        "book_name": BOOK_NAME,
        "series": SERIES,
        "category": "教师资源 中文版",
        "subject_id": 9,
        "subject_name": "必修数学",
        "base_dir": BASE_REL,
        "meta": {
            "module_order": mod_order,
            "module_titles": mod_titles,
        },
        "skipped": skipped,
        "sources": sources,
    }
    os.makedirs(os.path.dirname(MANIFEST_PATH), exist_ok=True)
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print(f"[D1] Wrote {MANIFEST_PATH}: {len(sources)} sources, {len(skipped)} skipped")
    return manifest


def _render_chunk(args):
    pdf_path, start_idx, end_idx, out_dir, target_width, force = args
    doc = fitz.open(pdf_path)
    done = 0
    for idx in range(start_idx, end_idx):
        out_path = os.path.join(out_dir, f"p{idx+1:03d}.png")
        if not force and os.path.exists(out_path) and os.path.getsize(out_path) > 3000:
            done += 1
            continue
        pg = doc[idx]
        scale = max(2.6, min(3.2, float(target_width) / max(1.0, pg.rect.width)))
        pix = pg.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
        im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        im.save(out_path, "PNG", optimize=False)
        done += 1
    doc.close()
    return done


def build_module_pdfs(manifest: dict, only_mods=None, render=True, workers=8, force_render=False):
    by_mod = {}
    for s in manifest["sources"]:
        by_mod.setdefault(s["module"], []).append(s)

    total_all_pages = 0
    for mod in manifest["meta"]["module_order"]:
        if only_mods and mod not in only_mods:
            continue
        entries = by_mod.get(mod, [])
        mod_ws = os.path.join(WS_DIR, mod)
        pages_dir = os.path.join(mod_ws, "pages_3x")
        os.makedirs(pages_dir, exist_ok=True)
        merged_pdf_path = os.path.join(mod_ws, "merged_source.pdf")

        merged = fitz.open()
        pm_entries = []
        cursor = 1
        for item in entries:
            pdf_abs = os.path.join(BASE_DIR, item["pdf_path"])
            docx_abs = os.path.join(BASE_DIR, item["path"])
            sub_doc = fitz.open(pdf_abs)
            pc = len(sub_doc)
            merged.insert_pdf(sub_doc)
            sub_doc.close()
            pm_entries.append({
                "key": item["key"],
                "role": item["role"],
                "chapter": item.get("chapter"),
                "label": item["label"],
                "source_docx": os.path.relpath(docx_abs, ROOT).replace("\\", "/"),
                "pdf_file": os.path.relpath(pdf_abs, ROOT).replace("\\", "/"),
                "start_page": cursor,
                "end_page": cursor + pc - 1,
                "page_count": pc,
            })
            cursor += pc

        total_pages = len(merged)
        total_all_pages += total_pages
        merged.save(merged_pdf_path, garbage=3, deflate=True)
        merged.close()

        page_map = {
            "book_id": BOOK_ID,
            "module": mod,
            "book_name": BOOK_NAME,
            "merged_pdf": os.path.relpath(merged_pdf_path, ROOT).replace("\\", "/"),
            "pages_base_url": f"/workspaces/{BOOK_ID}/{mod}/pages_3x",
            "total_pages": total_pages,
            "entries": pm_entries,
        }
        pm_path = os.path.join(mod_ws, "page_map.json")
        with open(pm_path, "w", encoding="utf-8") as f:
            json.dump(page_map, f, ensure_ascii=False, indent=2)
        print(f"[D2] {mod:10s}: merged {len(entries):2d} PDFs -> {total_pages:4d} pages", flush=True)

        if render and total_pages > 0:
            chunk = max(1, (total_pages + workers - 1) // workers)
            tasks = [
                (merged_pdf_path, i * chunk, min((i + 1) * chunk, total_pages), pages_dir, 1800, force_render)
                for i in range(workers)
                if i * chunk < total_pages
            ]
            done = 0
            with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
                for c in ex.map(_render_chunk, tasks):
                    done += c
            print(f"[D2] {mod:10s}: rendered {done}/{total_pages} 3x pages -> {pages_dir}", flush=True)

    print(f"[D2] Done. Total pages across processed modules: {total_all_pages}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest-only", action="store_true")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--mods", default="", help="Comma-separated module filter")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--force-render", action="store_true")
    args = ap.parse_args()
    manifest = build_sources_manifest()
    if not args.manifest_only:
        only = {m.strip() for m in args.mods.split(",") if m.strip()} or None
        build_module_pdfs(manifest, only_mods=only, render=not args.no_render,
                          workers=args.workers, force_render=args.force_render)


if __name__ == "__main__":
    main()
