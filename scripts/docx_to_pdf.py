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
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
import fitz
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _run_word_com_jobs(todo: list[tuple[str, str]], timeout_sec: int = 360) -> tuple[int, str, str]:
    """Run a single headless Microsoft Word COM PowerShell batch with a timeout guard."""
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
        $doc = $word.Documents.Open($src, $false, $true)
        try {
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
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_path, jobs_json],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_sec,
        )
        return proc.returncode, proc.stdout or "", proc.stderr or ""
    except subprocess.TimeoutExpired as e:
        return -1, (e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")), f"Word COM timed out after {timeout_sec}s"
    finally:
        for p in (jobs_json, ps_path):
            try:
                os.remove(p)
            except OSError:
                pass


def export_docx_chunked_word_com(src_docx: str, dst_pdf: str, chunk_size: int = 80, per_chunk_timeout: int = 180):
    """
    Lossless fallback for massive vector-heavy `.docx` files (e.g. >1000 v:shape elements)
    that crash or hang Word COM when exported in one shot. Splits `<w:body>` top-level
    elements into clean XML chunks preserving `<w:sectPr>` and all media/styles/rels,
    exports each chunk via Word COM, and merges the chunk PDFs losslessly via PyMuPDF.
    """
    print(f"[docx_to_pdf] Falling back to XML chunk-export for heavy DOCX: {os.path.basename(src_docx)}", flush=True)
    with zipfile.ZipFile(src_docx, "r") as zin:
        raw_xml = zin.read("word/document.xml").decode("utf-8")
        other_entries = [(info, zin.read(info.filename)) for info in zin.infolist() if info.filename != "word/document.xml"]

    # Register every original xmlns prefix so ElementTree serializes 100% Word-compatible XML
    for prefix, uri in re.findall(r'xmlns:([A-Za-z0-9_.-]+)="([^"]+)"', raw_xml[:8000]):
        try:
            ET.register_namespace(prefix, uri)
        except Exception:
            pass
    m_def = re.search(r'\sxmlns="([^"]+)"', raw_xml[:4000])
    if m_def:
        ET.register_namespace("", m_def.group(1))

    root = ET.fromstring(raw_xml.encode("utf-8"))
    w_ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    body = root.find(f"{w_ns}body")
    if body is None:
        raise RuntimeError(f"No <w:body> found in {src_docx}")

    children = list(body)
    sect_pr = None
    if children and children[-1].tag == f"{w_ns}sectPr":
        sect_pr = children.pop()

    if not children:
        raise RuntimeError(f"Empty <w:body> in {src_docx}")

    tmp_dir = tempfile.mkdtemp(prefix="docx_chunk_")
    chunk_pdfs = []
    try:
        chunks = [children[i : i + chunk_size] for i in range(0, len(children), chunk_size)]
        print(f"  Splitting {len(children)} body elements into {len(chunks)} chunks (size={chunk_size})...", flush=True)
        for ci, elem_slice in enumerate(chunks, start=1):
            # Rebuild <w:body> with only this slice + original <w:sectPr>
            for child in list(body):
                body.remove(child)
            for el in elem_slice:
                body.append(el)
            if sect_pr is not None:
                body.append(sect_pr)

            chunk_xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
            c_docx = os.path.join(tmp_dir, f"chunk_{ci:03d}.docx")
            c_pdf = os.path.join(tmp_dir, f"chunk_{ci:03d}.pdf")
            with zipfile.ZipFile(c_docx, "w", compression=zipfile.ZIP_DEFLATED) as zout:
                for info, payload in other_entries:
                    zout.writestr(info, payload)
                zout.writestr("word/document.xml", chunk_xml)

            rc, out, err = _run_word_com_jobs([(c_docx, c_pdf)], timeout_sec=per_chunk_timeout)
            if rc != 0 or not (os.path.isfile(c_pdf) and os.path.getsize(c_pdf) > 500):
                # Bisect once more if a single chunk is still too dense
                if len(elem_slice) > 12:
                    sub_pdf = os.path.join(tmp_dir, f"chunk_{ci:03d}_bisect.pdf")
                    export_docx_chunked_word_com(c_docx, sub_pdf, chunk_size=max(10, len(elem_slice) // 2), per_chunk_timeout=per_chunk_timeout)
                    chunk_pdfs.append(sub_pdf)
                else:
                    raise RuntimeError(f"Chunk {ci}/{len(chunks)} failed for {src_docx} (rc={rc}): {err}")
            else:
                chunk_pdfs.append(c_pdf)

        os.makedirs(os.path.dirname(dst_pdf), exist_ok=True)
        merged = fitz.open()
        for cp in chunk_pdfs:
            sd = fitz.open(cp)
            merged.insert_pdf(sd)
            sd.close()
        total_p = len(merged)
        merged.save(dst_pdf, garbage=3, deflate=True)
        merged.close()
        print(f"  [chunk-export OK] {os.path.basename(src_docx)} -> {total_p} pages merged into {os.path.basename(dst_pdf)}", flush=True)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def convert_docx_batch_word_com(pairs: list[tuple[str, str]], force: bool = False, _attempt: int = 0):
    """
    Convert [(docx_abs, pdf_abs), ...] using a single headless Microsoft Word COM
    instance via PowerShell, with automatic single-file isolation and lossless XML
    chunk-export fallback when a vector-heavy `.docx` crashes or hangs Word COM.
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

    print(f"[docx_to_pdf] Exporting {len(todo)} .docx files via Microsoft Word COM...")
    batch_timeout = max(240, len(todo) * 60)
    rc, stdout, stderr = _run_word_com_jobs(todo, timeout_sec=batch_timeout)
    if stdout.strip():
        for line in stdout.strip().splitlines():
            print("  " + line)

    missing = [
        (src, dst)
        for src, dst in todo
        if not (os.path.isfile(dst) and os.path.getsize(dst) > 1000)
    ]

    if rc != 0 or missing:
        if len(missing) > 1 and _attempt < 2:
            print(f"[docx_to_pdf] Batch had {len(missing)} missing/failed outputs (rc={rc}); isolating per file...", flush=True)
            for s, d in missing:
                convert_docx_batch_word_com([(s, d)], force=True, _attempt=_attempt + 1)
            return
        if len(missing) == 1:
            s, d = missing[0]
            if _attempt < 1:
                print(f"[docx_to_pdf] Retrying single file once before chunk-export: {os.path.basename(s)}", flush=True)
                convert_docx_batch_word_com([(s, d)], force=True, _attempt=_attempt + 1)
                return
            export_docx_chunked_word_com(s, d)
            return
        raise RuntimeError(f"Word COM export failed (rc={rc}):\n{stderr}")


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
