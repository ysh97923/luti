"""Reusable parsing functions adapted from the 3A teacher parser."""
import collections
import hashlib
import json
import os
import re
import shutil
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import parse_1a_tr as base
import parse_1b_tr as p1b
from weixue_builder import strip_leaked_exam_headers, escape_hkd_currency_safe, ChapterBuilder, register_book_manifest, split_parts

def strip_mark_tokens(text: str, is_analysis: bool = False) -> str:
    """Clean Hong Kong DSE marking scheme tokens (`1A`, `1M`, `1M + 1A`, `(1 mark)`) from answers & analysis."""
    if not text:
        return ""
    lines = []
    for ln in text.splitlines():
        # Remove pure mark lines like `1M`, `1A`, `1M + 1A`, `(2 marks)`
        if re.match(r"^\s*(?:[1-9][AM](?:\s*[+,]\s*[1-9][AM])*|\(\d+\s*marks?\)|1M\s+for\b.*)\s*$", ln, re.I):
            continue
        # Remove trailing mark tokens preceded by tab or whitespace
        ln = re.sub(r"(?:\t+|\s+)[1-9][AM](?:\s*[+,]\s*[1-9][AM])*\s*$", "", ln)
        ln = re.sub(r"(?:\t+|\s+)\(\d+\s*marks?\)\s*$", "", ln, flags=re.I)
        # Also remove inline trailing marks after closing parenthesis or number when separated by spaces
        if is_analysis:
            ln = re.sub(r"\s+[1-9][AM](?:\s*\+\s*[1-9][AM])*(?=\s*$)", "", ln)
        ln = ln.strip()
        if ln:
            lines.append(ln)
    return "\n".join(lines).strip()


def realign_ans_parts(stem_txt: str, ans_txt: str) -> str:
    """Realign answer sub-part labels to stem labels when the source Answer block
    has label typos/duplicates (e.g. `(a) 3.6% (c) 4.60%` for stem (a)/(b), or a
    TSA-style `(b) ... = ____` template line followed by a second `(b) 1/6`).
    Builder split_parts() requires exact a,b,c... sequences, so mislabeled
    answers would otherwise leave later sub-questions empty."""
    if not ans_txt or not stem_txt:
        return ans_txt
    _, stem_parts = split_parts(stem_txt)
    if not stem_parts:
        return ans_txt
    stem_labels = [lbl for lbl, _ in stem_parts]
    _, ans_parts = split_parts(ans_txt)
    if ans_parts and [lbl for lbl, _ in ans_parts] == stem_labels:
        return ans_txt
    matches = list(re.finditer(r"(?m)^[ \t]*\(([a-z])\)[ \t]*", ans_txt))
    if not matches:
        return ans_txt
    segments = []  # (label_or_None, seg_text_without_marker)
    if matches[0].start() > 0 and ans_txt[:matches[0].start()].strip():
        segments.append((None, ans_txt[:matches[0].start()].strip()))
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(ans_txt)
        segments.append((m.group(1), ans_txt[m.end():end].strip()))
    if len(segments) < len(stem_labels):
        return ans_txt
    seg_map = {}
    orphans = []
    for lbl, seg in segments:
        if lbl is not None and lbl in stem_labels and lbl not in seg_map:
            seg_map[lbl] = seg
        elif lbl is not None and lbl in stem_labels and lbl in seg_map:
            # Duplicate label: if the kept segment is a fill-in template ("= ____")
            # and the duplicate is clean, the duplicate carries the real answer.
            kept = seg_map[lbl]
            if ("____" in kept or "___" in kept) and "____" not in seg and "___" not in seg:
                seg_map[lbl] = seg
            else:
                orphans.append(seg)  # overflow to a missing label below
        else:
            orphans.append(seg)
    missing = [lbl for lbl in stem_labels if lbl not in seg_map]
    for seg in orphans:
        if missing:
            seg_map[missing.pop(0)] = seg
    if missing:
        return ans_txt
    return "\n".join(f"({lbl}) {seg_map[lbl]}".rstrip() for lbl in stem_labels)


def clean_text_2b(s: str, strip_underline: bool = False) -> tuple[str, list[str], bool]:
    s = escape_hkd_currency_safe(strip_leaked_exam_headers(s))
    # [[CHECK]] tokens are stripped silently by clean_text_1b (CHECK_TAG_RE).
    # Re-inject a visible marker iff a CHECK survives _normalize_2b_raw
    # (left-brace systems already converted to \begin{cases} must NOT flag).
    _has_check = ("[[CHECK]]" in s) or ("[[EQ_CHECK" in s)
    txt, imgs, has_drw = p1b.clean_text_1b(s)
    # Merge split MathType/Word superscripts like `y$^{1}$+$^{1}$+$^{1}$` -> `y$^{1+1+1}$`
    while re.search(r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$", txt):
        txt = re.sub(
            r"\$\^\{([^{}]+)\}\$\s*([+\-–−])\s*\$\^\{([^{}]+)\}\$",
            lambda m: f"$^{{{m.group(1)}{m.group(2).replace('–','-').replace('−','-')}{m.group(3)}}}$",
            txt,
        )
    # Remove stray space before degree symbol: `78 °` -> `78°`
    txt = re.sub(r"(\d)\s+°", r"\1°", txt)
    # Strip double-underline answer emphasis `\underline{...}` cleanly in answers/analysis
    if strip_underline:
        while r"\underline{" in txt:
            nxt = re.sub(r"\\underline\{([^{}]*)\}", r"\1", txt)
            if nxt == txt:
                break
            txt = nxt
    # Wrap multi-word phrases inside \frac{...} cleanly so KaTeX keeps spaces
    txt = txt.replace("Area of \\Delta", "\\text{Area of }\\triangle ")
    txt = txt.replace("Area of ", "\\text{Area of }") if "\\frac{Area of " in txt else txt
    # Remove any leaked trailing workbook/lesson headers
    lines = []
    for ln in txt.split("\n"):
        if re.match(r"^(?:Workbook|Lesson Worksheets|Further Practice|Preparation Worksheet)\s+3A\b", ln, re.I):
            continue
        lines.append(ln)
    txt = "\n".join(lines)
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    if _has_check and "[[CHECK]]" not in txt:
        txt = (txt + " [[CHECK]]").strip()
    return txt, imgs, has_drw


def copy_fig_to_mod_2b(raw_fn: str, mod_fig_dir: str, extent_px=None, overwrite=False):
    src = os.path.join(RAW_MEDIA_DIR, raw_fn)
    if not os.path.exists(src):
        return None
    os.makedirs(mod_fig_dir, exist_ok=True)
    # Use short deterministic filename to stay well under Windows MAX_PATH
    stem, ext = os.path.splitext(raw_fn)
    short_hash = hashlib.md5(raw_fn.encode("utf-8")).hexdigest()[:10]
    safe_tail = re.sub(r"[^A-Za-z0-9_]+", "_", stem)[-20:].strip("_")
    dst_fn = f"{safe_tail}_{short_hash}{ext.lower() or '.png'}"
    dst = os.path.join(mod_fig_dir, dst_fn)
    if overwrite or not os.path.exists(dst):
        shutil.copy2(src, dst)
    mod_name = os.path.basename(os.path.dirname(mod_fig_dir))
    url = f"/workspaces/{BOOK_ID}/{mod_name}/figures/{dst_fn}"
    # Compute natural/logical CSS display width
    w_css = None
    h_css = None
    if extent_px and isinstance(extent_px, (list, tuple)) and len(extent_px) == 2:
        try:
            ew, eh = float(extent_px[0]), float(extent_px[1])
            if ew > 0 and eh > 0:
                scale = 1.35
                lw = ew * scale
                lh = eh * scale
                if lw > 440:
                    ratio = 440.0 / lw
                    lw, lh = lw * ratio, lh * ratio
                if lh > 250:
                    ratio = 250.0 / lh
                    lw, lh = lw * ratio, lh * ratio
                if lw < 84 and ew >= 40:
                    ratio = 84.0 / lw
                    lw, lh = lw * ratio, lh * ratio
                w_css = int(round(lw))
                h_css = int(round(lh))
        except Exception:
            pass
    if w_css is None:
        w_css = 220
    return {
        "file": dst_fn,
        "url": url,
        "local_path": dst,
        "width": f"{w_css}px",
        "width_int": w_css,
        "height_int": h_css,
    }


def locate_page_monotonic(page_idx, entry_key: str, orig_qn: int, probe_text: str, min_page: int = 0, max_span: int = 0, fallback=None):
    """Locate question/answer/solution page inside `entry_key` enforcing monotonic progress
    so inline Answer/Solution in the same doc (e.g. QB) NEVER jumps backwards to page 1 cover!"""
    if not page_idx or not entry_key:
        return fallback
    e = page_idx["by_key"].get(entry_key)
    if not e:
        return fallback
    p_lo = max(int(e["start_page"]), min_page or int(e["start_page"]))
    p_hi = int(e["end_page"])
    if max_span and p_lo + max_span < p_hi:
        p_hi_search = p_lo + max_span
    else:
        p_hi_search = p_hi
    if p_lo > p_hi:
        p_lo = int(e["start_page"])
        p_hi_search = p_hi

    pages_txt = page_idx.get("pages_text") or {}
    q_pat = re.compile(rf"(?:^|\n)\s*{orig_qn}\.(?:\s|$)")
    # Build distinctive words from probe_text
    plain = re.sub(r"\$[^$]*\$", " ", probe_text or "")
    words = [w.lower() for w in re.findall(r"[A-Za-z0-9]{3,}", plain) if w.lower() not in ("the", "and", "find", "figure", "that", "for", "with", "are", "from", "each", "following")]
    probe_words = words[:6]

    best = None  # (score, -pno, pno)
    for pno in range(p_lo, p_hi_search + 1):
        pt = pages_txt.get(pno, "")
        if not pt:
            continue
        sc = 0
        if q_pat.search(pt):
            sc += 50
        pt_low = pt.lower()
        hits = sum(1 for w in probe_words if w in pt_low)
        sc += hits * 15
        if sc > 0:
            cand = (sc, -pno, pno)
            if best is None or cand > best:
                best = cand
    if best and best[0] >= 30:
        return best[2]
    # Fallback to base.locate_page ONLY if result is >= min_page
    res = base.locate_page(page_idx, entry_key, orig_qn, probe_text, fallback=None)
    if res and res >= p_lo:
        return res
    return fallback if fallback is not None else p_lo


