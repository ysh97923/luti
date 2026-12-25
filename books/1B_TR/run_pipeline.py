# -*- coding: utf-8 -*-
"""Run DOCX-branch export (Word COM -> vector PDF -> 3x pages) and XML extraction per module for 1B_TR."""
import json
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOK = "1B_TR"
DEFAULT_MODS = [
    "exam",
    "tsa_ws",
    "dse_ws",
    "wb",
    "bridging_course",
    "bridging_ex",
    "prep_ws",
    "qb",
    "exam_pack",
    "further_practice",
    "test_paper",
    "lesson_ws",
]


def run_mod(full: dict, mod: str, skip_pdf: bool = False):
    t0 = time.time()
    mdir = os.path.join(ROOT, "workspaces", BOOK, mod)
    os.makedirs(mdir, exist_ok=True)
    sub_sources = [s for s in full["sources"] if s["module"] == mod]
    if not sub_sources:
        print(f"[SKIP] Empty module: {mod}", flush=True)
        return True

    sub_doc = {k: v for k, v in full.items() if k not in ("sources", "skipped")}
    sub_doc["sources"] = sub_sources
    mod_manifest = os.path.join(mdir, "sources_mod.json")
    with open(mod_manifest, "w", encoding="utf-8") as f:
        json.dump(sub_doc, f, ensure_ascii=False, indent=2)

    print(f"==== [{mod}] {len(sub_sources)} docx ====", flush=True)

    # Step 1: Word COM -> vector PDF -> merged_source.pdf -> pages_3x
    if not skip_pdf:
        merged_dst = os.path.join(mdir, "merged_source.pdf")
        pmap_dst = os.path.join(mdir, "page_map.json")
        pages_dst = os.path.join(mdir, "pages_3x")
        if os.path.exists(merged_dst) and os.path.exists(pmap_dst) and os.path.isdir(pages_dst) and os.listdir(pages_dst):
            print(f"  [docx_to_pdf] cached ({merged_dst})", flush=True)
        else:
            r = subprocess.run(
                [sys.executable, os.path.join(ROOT, "scripts", "docx_to_pdf.py"), "--manifest", mod_manifest],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=ROOT,
            )
            tail = "\n".join((r.stdout + "\n" + r.stderr).strip().splitlines()[-12:])
            print(f"  [docx_to_pdf rc={r.returncode}]\n{tail}", flush=True)
            if r.returncode != 0:
                return False
            for name in ("merged_source.pdf", "page_map.json"):
                src = os.path.join(ROOT, "workspaces", BOOK, name)
                dst = os.path.join(mdir, name)
                if os.path.exists(src):
                    if os.path.exists(dst):
                        os.remove(dst)
                    shutil.move(src, dst)
            for dname in ("pages_3x", "docx_pdfs"):
                src = os.path.join(ROOT, "workspaces", BOOK, dname)
                dst = os.path.join(mdir, dname)
                if os.path.isdir(src):
                    if os.path.isdir(dst):
                        shutil.rmtree(dst)
                    shutil.move(src, dst)

    # Step 2: Structured XML + 3-engine formula extraction -> workspaces/1B_TR/docx_draft/
    r2 = subprocess.run(
        [sys.executable, os.path.join(ROOT, "scripts", "docx_extract.py"), "--manifest", mod_manifest],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=ROOT,
    )
    tail2 = "\n".join((r2.stdout + "\n" + r2.stderr).strip().splitlines()[-8:])
    print(f"  [docx_extract rc={r2.returncode}]\n{tail2}", flush=True)
    print(f"  [DONE {mod}] elapsed={time.time() - t0:.1f}s\n", flush=True)
    return r2.returncode == 0


def main():
    args = sys.argv[1:]
    skip_pdf = "--skip-pdf" in args
    mods = [a for a in args if not a.startswith("--")] or DEFAULT_MODS
    with open(os.path.join(ROOT, "books", BOOK, "sources.json"), encoding="utf-8") as f:
        full = json.load(f)
    failed = []
    for m in mods:
        ok = run_mod(full, m, skip_pdf=skip_pdf)
        if not ok:
            failed.append(m)
    print("SUMMARY failed:", failed, flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
