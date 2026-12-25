"""
DOCX Branch Step 1: Convert a set of .docx source files into lossless vector PDFs
via native Microsoft Word COM (Windows) or LibreOffice (fallback), merge them into
a single indexed `merged_source.pdf`, write `page_map.json`, and render 3x PNGs
into `workspaces/<book_id>/pages_3x/p001.png ...` so the downstream contract
(review-app 3-column viewer, grid pages, crop_3x_tool) works identically to PDF books.
"""
import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile
import fitz
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def convert_docx_batch_word_com(pairs: list[tuple[str, str]], force: bool = False, _attempt: int = 0):
    """
    Convert [(docx_abs, pdf_abs), ...] using a single headless Microsoft Word COM
    instance via PowerShell (zero extra Python dependencies required).
    """
    todo = [
        (src, dst)
        for src, dst in pairs
        if force or not (os.path.exists(dst) and os.path.getsize(dst) > 1000)
    ]
    if not todo:
        print(f"[docx_to_pdf] All {len(pairs)} PDFs already up-to-date.")
        return

    for _, dst in todo:
        os.makedirs(os.path.dirname(dst), exist_ok=True)

    with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8", delete=False) as tf:
        json.dump([{"src": s, "dst": d} for s, d in todo], tf, ensure_ascii=False)
        jobs_json = tf.name

    ps_script = r"""
param([string]$JobsFile)
$ErrorActionPreference = 'Stop'
$jobs = Get-Content -LiteralPath $JobsFile -Raw -Encoding UTF8 | ConvertFrom-Json
$word = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $word.Options.ConfirmConversions = $false
    foreach ($j in $jobs) {
        $src = $j.src
        $dst = $j.dst
        Write-Output ("CONVERT: " + [System.IO.Path]::GetFileName($src))
        # Open(FileName, ConfirmConversions, ReadOnly)
        $doc = $word.Documents.Open($src, $false, $true)
        try {
            # ExportAsFixedFormat(OutputFileName, ExportFormat=17 wdExportFormatPDF, OpenAfterExport=$false,
            #   OptimizeFor=0 print, Range=0 all, From=1, To=1, Item=0 docContent, IncludeDocProps=$true,
            #   KeepIRM=$true, CreateBookmarks=1 headings, DocStructureTags=$true, BitmapMissingFonts=$true, UseISO19005_1=$false)
            $doc.ExportAsFixedFormat($dst, 17, $false, 0, 0, 1, 1, 0, $true, $true, 1, $true, $true, $false)
            if (-not (Test-Path -LiteralPath $dst)) {
                throw ("Word returned without creating PDF: " + $dst)
            }
        } finally {
            $doc.Close([ref]$false)
        }
    }
} finally {
    if ($word -ne $null) {
        try { $word.Quit([ref]$false) } catch {}
        [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
    }
}
"""
    with tempfile.NamedTemporaryFile("w", suffix=".ps1", encoding="utf-8", delete=False) as pf:
        pf.write(ps_script)
        ps_path = pf.name

    try:
        print(f"[docx_to_pdf] Exporting {len(todo)} .docx files via Microsoft Word COM...")
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_path, jobs_json],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if proc.stdout.strip():
            for line in proc.stdout.strip().splitlines():
                print("  " + line)
        if proc.returncode != 0:
            raise RuntimeError(f"Word COM export failed (rc={proc.returncode}):\n{proc.stderr}")
        missing = [(src, dst) for src, dst in todo
                   if not (os.path.isfile(dst) and os.path.getsize(dst) > 1000)]
        if missing:
            if _attempt >= 2:
                raise RuntimeError(f"Word PDF outputs missing after retries: {[dst for _, dst in missing]}")
            print(f"[docx_to_pdf] Retrying {len(missing)} missing PDF outputs", flush=True)
            convert_docx_batch_word_com(missing, _attempt=_attempt + 1)
    finally:
        for p in (jobs_json, ps_path):
            try:
                os.remove(p)
            except OSError:
                pass


def convert_docx_batch_libreoffice(pairs: list[tuple[str, str]], soffice: str, force: bool = False):
    todo = [
        (src, dst)
        for src, dst in pairs
        if force or not (os.path.exists(dst) and os.path.getsize(dst) > 1000)
    ]
    if not todo:
        return
    for src, dst in todo:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        out_dir = os.path.dirname(dst)
        subprocess.run(
            [soffice, "--headless", "--convert-to", "pdf", "--outdir", out_dir, src],
            check=True,
        )
        produced = os.path.join(out_dir, os.path.splitext(os.path.basename(src))[0] + ".pdf")
        if os.path.abspath(produced) != os.path.abspath(dst):
            shutil.move(produced, dst)


def _render_vector_worker(args):
    pdf_path, start_idx, end_idx, out_dir, target_width, force = args
    doc = fitz.open(pdf_path)
    done = 0
    for idx in range(start_idx, end_idx):
        out_path = os.path.join(out_dir, f"p{idx+1:03d}.png")
        if not force and os.path.exists(out_path) and os.path.getsize(out_path) > 5000:
            done += 1
            continue
        pg = doc[idx]
        # Vector PDF from Word: crisp 3x rasterization without aggressive scanner unsharp haloing
        scale = max(3.0, float(target_width) / max(1.0, pg.rect.width))
        pix = pg.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
        im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        im.save(out_path, "PNG", optimize=True)
        done += 1
    doc.close()
    return done


def render_merged_pdf_3x(pdf_path: str, out_dir: str, workers: int = 6, target_width: int = 2400, force: bool = False):
    os.makedirs(out_dir, exist_ok=True)
    doc = fitz.open(pdf_path)
    total = len(doc)
    doc.close()

    chunk = max(1, (total + workers - 1) // workers)
    tasks = [
        (pdf_path, i * chunk, min((i + 1) * chunk, total), out_dir, target_width, force)
        for i in range(workers)
        if i * chunk < total
    ]
    done = 0
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        for c in ex.map(_render_vector_worker, tasks):
            done += c
    print(f"[docx_to_pdf] Rendered vector 3x pages: {done}/{total} -> {out_dir}")
    return total


def build_from_manifest(manifest_path: str, force_pdf: bool = False, force_render: bool = False, workers: int = 6):
    with open(manifest_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    book_id = cfg["book_id"]
    base_dir = cfg.get("base_dir", "")
    if base_dir and not os.path.isabs(base_dir):
        base_dir = os.path.join(ROOT, base_dir)

    ws_dir = os.path.join(ROOT, cfg.get("workspace_dir", os.path.join("workspaces", book_id)))
    pdf_cache_dir = os.path.join(ws_dir, "docx_pdfs")
    pages_dir = os.path.join(ws_dir, "pages_3x")
    os.makedirs(pdf_cache_dir, exist_ok=True)
    os.makedirs(pages_dir, exist_ok=True)

    entries = cfg["sources"]
    pairs = []
    resolved = []
    for idx, entry in enumerate(entries, start=1):
        rel = entry["path"]
        src_abs = rel if os.path.isabs(rel) else os.path.join(base_dir or ROOT, rel)
        safe_key = entry.get("key") or f"{idx:02d}_{os.path.splitext(os.path.basename(src_abs))[0]}"
        src_abs_orig = src_abs
        if not os.path.exists(src_abs):
            # Windows MAX_PATH: Word COM rejects both plain >260 paths and \\?\ prefixes.
            # Copy via long-path prefix to a short staging path for Word, keep original
            # path in page_map (src_abs_orig) so downstream provenance is unchanged.
            _lp = "\\\\?\\" + os.path.abspath(src_abs)
            if os.path.exists(_lp):
                staging_dir = os.path.join(ws_dir, "docx_staging")
                os.makedirs(staging_dir, exist_ok=True)
                staged = os.path.join(staging_dir, f"{safe_key}.docx")
                shutil.copy2(_lp, staged)
                print(f"[docx_to_pdf] MAX_PATH staging: {entry['key']} -> {os.path.basename(staged)}")
                src_abs = staged
            else:
                raise FileNotFoundError(f"Source DOCX not found: {src_abs}")
        dst_pdf = os.path.join(pdf_cache_dir, f"{safe_key}.pdf")
        pairs.append((src_abs, dst_pdf))
        resolved.append({**entry, "key": safe_key, "src_abs": src_abs_orig, "pdf_abs": dst_pdf})

    # Convert DOCX -> vector PDF
    if sys.platform == "win32":
        convert_docx_batch_word_com(pairs, force=force_pdf)
    else:
        soffice = shutil.which("soffice") or shutil.which("libreoffice")
        if not soffice:
            raise RuntimeError("Neither Word COM (Windows) nor LibreOffice (soffice) is available.")
        convert_docx_batch_libreoffice(pairs, soffice, force=force_pdf)

    # Merge into unified merged_source.pdf & build page_map.json
    merged_pdf_path = os.path.join(ws_dir, "merged_source.pdf")
    merged = fitz.open()
    page_map_entries = []
    cursor = 1
    for item in resolved:
        sub_doc = fitz.open(item["pdf_abs"])
        pc = len(sub_doc)
        merged.insert_pdf(sub_doc)
        sub_doc.close()
        page_map_entries.append({
            "key": item["key"],
            "role": item.get("role", "question"),
            "chapter": item.get("chapter"),
            "label": item.get("label", item["key"]),
            "source_docx": os.path.relpath(item["src_abs"], ROOT).replace("\\", "/"),
            "pdf_file": os.path.relpath(item["pdf_abs"], ROOT).replace("\\", "/"),
            "start_page": cursor,
            "end_page": cursor + pc - 1,
            "page_count": pc,
        })
        cursor += pc

    total_pages = len(merged)
    merged.save(merged_pdf_path, garbage=3, deflate=True)
    merged.close()

    page_map = {
        "book_id": book_id,
        "book_name": cfg.get("book_name", book_id),
        "merged_pdf": os.path.relpath(merged_pdf_path, ROOT).replace("\\", "/"),
        "pages_base_url": "/" + os.path.relpath(pages_dir, ROOT).replace("\\", "/"),
        "total_pages": total_pages,
        "entries": page_map_entries,
    }
    page_map_path = os.path.join(ws_dir, "page_map.json")
    with open(page_map_path, "w", encoding="utf-8") as f:
        json.dump(page_map, f, ensure_ascii=False, indent=2)

    print(f"[docx_to_pdf] Merged {len(resolved)} PDFs -> {merged_pdf_path} ({total_pages} pages)")
    for e in page_map_entries:
        print(f"  p.{e['start_page']:03d}-p.{e['end_page']:03d} ({e['page_count']:2d}p) [{e['role']:8s}] {e['key']} | {e['label']}")

    render_merged_pdf_3x(merged_pdf_path, pages_dir, workers=workers, force=force_render or force_pdf)
    return page_map


def main():
    parser = argparse.ArgumentParser(description="DOCX Branch Step 1: Word COM -> vector PDF -> merged_source.pdf -> 3x pages")
    parser.add_argument("--manifest", required=True, help="Path to books/<book_id>/sources.json")
    parser.add_argument("--force-pdf", action="store_true", help="Re-export all .docx files via Word COM")
    parser.add_argument("--force-render", action="store_true", help="Re-render all 3x page PNGs")
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    m_path = args.manifest if os.path.isabs(args.manifest) else os.path.join(ROOT, args.manifest)
    build_from_manifest(m_path, force_pdf=args.force_pdf, force_render=args.force_render, workers=args.workers)


if __name__ == "__main__":
    main()
