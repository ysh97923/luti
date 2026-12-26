# -*- coding: utf-8 -*-
"""Per-module Word COM -> vector PDF -> merged_source.pdf -> pages_3x exporter for 4A_TR.
Resumable, per-module logging. Uses sources_mod.json written by build_sources.py
(with workspace_dir=workspaces/4A_TR/<mod>)."""
import json
import os
import subprocess
import sys
import time

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOK = "4A_TR"
DEFAULT_MODS = [
    "cont_assess", "term_exam", "qb", "adv_mcq", "exam_focus",
    "cross_mcq", "add_rev", "basic_enhanced", "lesson_ws", "remedial",
]


def is_mod_exported(mdir: str, mod_sources: list[dict]) -> bool:
    merged = os.path.join(mdir, "merged_source.pdf")
    pmap = os.path.join(mdir, "page_map.json")
    pages = os.path.join(mdir, "pages_3x")
    if not (os.path.exists(merged) and os.path.exists(pmap) and os.path.isdir(pages)):
        return False
    try:
        pm = json.load(open(pmap, encoding="utf-8"))
        entries = pm.get("entries") or []
        total = int(pm.get("total_pages") or 0)
        if total <= 0 or len(entries) < len(mod_sources):
            return False
        pngs = [f for f in os.listdir(pages) if f.lower().endswith(".png")]
        return len(pngs) >= total
    except Exception:
        return False


def export_mod(mod: str, force: bool = False) -> bool:
    t0 = time.time()
    mdir = os.path.join(ROOT, "workspaces", BOOK, mod)
    os.makedirs(mdir, exist_ok=True)
    mod_manifest = os.path.join(mdir, "sources_mod.json")
    if not os.path.exists(mod_manifest):
        print(f"[SKIP] No sources_mod.json for {mod}", flush=True)
        return False
    mod_sources = json.load(open(mod_manifest, encoding="utf-8"))["sources"]
    if not force and is_mod_exported(mdir, mod_sources):
        print(f"[CACHED] {mod} ({len(mod_sources)} docx already exported)", flush=True)
        return True
    print(f"==== [EXPORT {mod}] {len(mod_sources)} docx ====", flush=True)
    log_path = os.path.join(mdir, "export.log")
    # Word COM can die mid-batch (RPC 0x800706BA); already-exported PDFs are cached,
    # so retry the module a few times to resume past transient crashes.
    r = None
    for attempt in range(1, 4):
        r = subprocess.run(
            [sys.executable, "-u", os.path.join(ROOT, "scripts", "docx_to_pdf.py"), "--manifest", mod_manifest],
            capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT,
        )
        out_text = (r.stdout or "") + ("\n" + r.stderr if r.stderr else "")
        with open(log_path, "a", encoding="utf-8") as lf:
            lf.write(f"\n--- attempt {attempt} rc={r.returncode} ---\n" + out_text)
        if r.returncode == 0:
            break
        done_pdfs = len([f for f in os.listdir(os.path.join(mdir, "docx_pdfs")) if f.endswith(".pdf")]) if os.path.isdir(os.path.join(mdir, "docx_pdfs")) else 0
        tail = "\n".join(out_text.strip().splitlines()[-6:])
        print(f"  [attempt {attempt} rc={r.returncode} cached_pdfs={done_pdfs}]\n{tail}", flush=True)
        time.sleep(5)
    tail = "\n".join((r.stdout or "").strip().splitlines()[-10:])
    print(f"  [rc={r.returncode} elapsed={time.time()-t0:.1f}s]\n{tail}", flush=True)
    if r.returncode != 0:
        return False
    ok = is_mod_exported(mdir, mod_sources)
    print(f"  [DONE {mod}] verified={ok}", flush=True)
    return ok


def main():
    args = sys.argv[1:]
    force = "--force" in args
    mods = [a for a in args if not a.startswith("--")] or DEFAULT_MODS
    failed = []
    for m in mods:
        if not export_mod(m, force=force):
            failed.append(m)
    print(f"EXPORT_SUMMARY failed={failed}", flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
