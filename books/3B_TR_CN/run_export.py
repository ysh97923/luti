# -*- coding: utf-8 -*-
"""Per-module Word COM -> vector PDF -> merged_source.pdf -> pages_3x exporter for 3B_TR_CN.

Supports resumable execution, per-module logging, and avoids touching any existing
WINWORD processes belonging to other jobs.
"""
import json
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOK = "3B_TR_CN"
DEFAULT_MODS = [
    "exam",
    "dse_ws",
    "tsa_ws",
    "tsa_mock",
    "dse_mock",
    "wb",
    "mcq_practice",
    "bridging_senior",
    "prep_ws",
    "section_quiz",
    "chapter_test",
    "example_ws",
    "qb",
    "exam_pack",
    "further_practice",
    "lesson_ws",
    "essential_ws",
]


def is_mod_exported(mdir: str, mod_sources: list[dict]) -> bool:
    merged = os.path.join(mdir, "merged_source.pdf")
    pmap = os.path.join(mdir, "page_map.json")
    pages = os.path.join(mdir, "pages_3x")
    if not (os.path.exists(merged) and os.path.exists(pmap) and os.path.isdir(pages)):
        return False
    try:
        pm = json.load(open(pmap, encoding="utf-8"))
        entries = pm.get("entries") or pm.get("docs") or []
        total = int(pm.get("total_pages") or 0)
        if total <= 0 or len(entries) < len(mod_sources):
            return False
        pngs = [f for f in os.listdir(pages) if f.lower().endswith(".png")]
        return len(pngs) >= total
    except Exception:
        return False


def export_mod(full: dict, mod: str, force: bool = False) -> bool:
    t0 = time.time()
    mdir = os.path.join(ROOT, "workspaces", BOOK, mod)
    os.makedirs(mdir, exist_ok=True)
    mod_sources = [s for s in full["sources"] if s["module"] == mod]
    if not mod_sources:
        print(f"[SKIP] Empty module: {mod}", flush=True)
        return True

    if not force and is_mod_exported(mdir, mod_sources):
        print(f"[CACHED] {mod} ({len(mod_sources)} docx already exported)", flush=True)
        return True

    mod_manifest = os.path.join(mdir, "sources_mod.json")
    sub_doc = {k: v for k, v in full.items() if k not in ("sources", "skipped", "archives")}
    sub_doc["workspace_dir"] = f"workspaces/{BOOK}/{mod}"
    sub_doc["sources"] = mod_sources
    with open(mod_manifest, "w", encoding="utf-8") as f:
        json.dump(sub_doc, f, ensure_ascii=False, indent=2)

    print(f"==== [EXPORT {mod}] {len(mod_sources)} docx ====", flush=True)
    log_path = os.path.join(mdir, "export.log")
    r = subprocess.run(
        [sys.executable, "-u", os.path.join(ROOT, "scripts", "docx_to_pdf.py"), "--manifest", mod_manifest],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=ROOT,
        timeout=6 * 3600,
    )
    out_text = (r.stdout or "") + ("\n" + r.stderr if r.stderr else "")
    with open(log_path, "w", encoding="utf-8") as lf:
        lf.write(out_text)
    tail = "\n".join(out_text.strip().splitlines()[-10:])
    print(f"  [rc={r.returncode} elapsed={time.time() - t0:.1f}s]\n{tail}", flush=True)
    if r.returncode != 0:
        return False

    # Move outputs into workspaces/3B_TR/<mod>/ if docx_to_pdf wrote them to workspaces/3B_TR/
    for name in ("merged_source.pdf", "page_map.json"):
        src = os.path.join(ROOT, "workspaces", BOOK, name)
        dst = os.path.join(mdir, name)
        if os.path.exists(src) and os.path.abspath(src) != os.path.abspath(dst):
            if os.path.exists(dst):
                os.remove(dst)
            shutil.move(src, dst)
    for dname in ("pages_3x", "docx_pdfs"):
        src = os.path.join(ROOT, "workspaces", BOOK, dname)
        dst = os.path.join(mdir, dname)
        if os.path.isdir(src) and os.path.abspath(src) != os.path.abspath(dst):
            if os.path.isdir(dst):
                shutil.rmtree(dst)
            shutil.move(src, dst)

    ok = is_mod_exported(mdir, mod_sources)
    print(f"  [DONE {mod}] verified={ok}", flush=True)
    return ok


def main():
    args = sys.argv[1:]
    force = "--force" in args
    mods = [a for a in args if not a.startswith("--")] or DEFAULT_MODS
    with open(os.path.join(ROOT, "books", BOOK, "sources.json"), encoding="utf-8") as f:
        full = json.load(f)
    failed = []
    for m in mods:
        if not export_mod(full, m, force=force):
            failed.append(m)
    print(f"EXPORT_SUMMARY failed={failed}", flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
