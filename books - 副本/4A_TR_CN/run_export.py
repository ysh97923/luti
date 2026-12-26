# -*- coding: utf-8 -*-
"""Per-module vector PDF -> merged_source.pdf -> pages_3x exporter for 4A_TR_CN.

Fast-path: when a source entry has a verified publisher `native_pdf`, copies it into
`workspaces/4A_TR_CN/<mod>/docx_pdfs/{key}.pdf` (after validating readable pages > 0)
before delegating merge + page_map.json + 3x rendering to `scripts/docx_to_pdf.py`.
Any missing native PDF automatically falls back to Word COM inside `docx_to_pdf.py`.
"""
import json
import os
import shutil
import subprocess
import sys
import time
import fitz

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOK = "4A_TR_CN"
DEFAULT_MODS = [
    "cont_assess", "term_exam", "qb", "adv_mcq", "cross_mcq",
    "add_rev", "basic_enhanced", "lesson_ws", "remedial",
]


def _long(path: str) -> str:
    ab = os.path.abspath(path)
    return ("\\\\?\\" + ab) if len(ab) > 240 and not ab.startswith("\\\\?\\") else path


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


def stage_native_pdfs(mdir: str, cfg: dict, force: bool = False) -> tuple[int, int]:
    base_dir = cfg.get("base_dir", "")
    if base_dir and not os.path.isabs(base_dir):
        base_dir = os.path.join(ROOT, base_dir)
    pdf_cache = os.path.join(mdir, "docx_pdfs")
    os.makedirs(pdf_cache, exist_ok=True)
    staged = 0
    fallback = 0
    for s in cfg["sources"]:
        dst = os.path.join(pdf_cache, f"{s['key']}.pdf")
        if not force and os.path.exists(dst) and os.path.getsize(dst) > 1000:
            staged += 1
            continue
        npdf = s.get("native_pdf")
        if npdf:
            src = os.path.join(base_dir, npdf)
            src_lp = _long(src)
            if os.path.exists(src_lp):
                try:
                    d = fitz.open(src_lp)
                    pc = len(d)
                    d.close()
                    if pc > 0:
                        shutil.copy2(src_lp, dst)
                        staged += 1
                        continue
                except Exception as e:
                    print(f"  [WARN] Native PDF unreadable ({npdf}): {e}", flush=True)
        fallback += 1
    return staged, fallback


def export_mod(mod: str, force: bool = False) -> bool:
    t0 = time.time()
    mdir = os.path.join(ROOT, "workspaces", BOOK, mod)
    os.makedirs(mdir, exist_ok=True)
    mod_manifest = os.path.join(mdir, "sources_mod.json")
    if not os.path.exists(mod_manifest):
        print(f"[SKIP] No sources_mod.json for {mod}", flush=True)
        return False
    cfg = json.load(open(mod_manifest, encoding="utf-8"))
    mod_sources = cfg["sources"]
    if not force and is_mod_exported(mdir, mod_sources):
        print(f"[CACHED] {mod} ({len(mod_sources)} docx already exported)", flush=True)
        return True
    staged, fallback = stage_native_pdfs(mdir, cfg, force=force)
    print(f"==== [EXPORT {mod}] {len(mod_sources)} docs (native_pdf={staged}, word_com_fallback={fallback}) ====", flush=True)
    log_path = os.path.join(mdir, "export.log")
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
        tail = "\n".join(out_text.strip().splitlines()[-6:])
        print(f"  [attempt {attempt} rc={r.returncode}]\n{tail}", flush=True)
        time.sleep(3)
    tail = "\n".join((r.stdout or "").strip().splitlines()[-8:])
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
