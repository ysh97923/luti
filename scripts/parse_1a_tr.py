"""
Structured DOCX-Draft Parser for `1A_TR` (教图 创新数学【教师资源 英文版】 1A).

Consumes the JSON drafts already extracted by `scripts/docx_extract.py` under
`workspaces/1A_TR/docx_draft/*.json`, maps folder hierarchy directly to the
chapter/section tree, pairs question documents with their Answers/Solutions docs,
reuses the already visually verified `1A_WB` as module `12 Workbook`, and writes:
  - `workspaces/1A_TR/<mod>/items.json`
  - `workspaces/1A_TR/full_book_items.json`
  - `workspaces/1A_TR/full_book_mcp_import.json`
  - Updated `workspaces/manifest.json` with a unified `1A_TR` Home Page card.
"""
import fitz
import hashlib
import json
import os
import re
import shutil
import sys
from datetime import datetime
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from weixue_builder import ChapterBuilder, register_book_manifest

BOOK_ID = "1A_TR"
BOOK_NAME = "教图 创新数学【教师资源 英文版】 1A"
WS_DIR = os.path.join(ROOT, "workspaces", BOOK_ID)
DRAFT_DIR = os.path.join(WS_DIR, "docx_draft")
RAW_MEDIA_DIR = os.path.join(DRAFT_DIR, "raw_media")
MANIFEST_PATH = os.path.join(ROOT, "books", BOOK_ID, "sources.json")

# Regex helpers
Q_START_RE = re.compile(r"^(\d{1,3})\.\s+(.*)$")
OPT_LINE_RE = re.compile(r"^([A-D])\.\s*(.*)$")
INLINE_OPTS_RE = re.compile(r"(?:^|\t+|\s{2,})([A-D])\.\s*")
IMG_TAG_RE = re.compile(r"\[\[IMG:([^\]]+)\]\]")
DRAWING_TAG_RE = re.compile(r"\[\[DRAWING[^\]]*\]\]")
EQ_CHK_RE = re.compile(r"\[\[EQ_CHECK:[^\]]+\]\]")
CHECK_TAG_RE = re.compile(r"\[\[CHECK\]\]")
BLANK_PAGE_RE = re.compile(r"^(?:blank page|end|—\s*end\s*—|\*?\s*end\s*of\s+.*\*?)$", re.I)
MARKS_LINE_RE = re.compile(r"^\(\d+\s*marks?\)$", re.I)
HEADER_SKIP_RE = re.compile(
    r"^(?:name:|class:|date:|marks?:|ongoing assessment|bravo teaching|tsa\s*$|preparation worksheets\s+\d|"
    r"questions distribution|note:|public exam questions|hkdse|hkcee|qr zone|watch the following|"
    r"try the following|blank page|refer to book|answers?\s*:?$|solutions?\s*:?$|marking scheme)",
    re.I,
)
SECTION_SKIP_RE = re.compile(
    r"^(?:section\s+[a-z]|multiple-choice questions|conventional questions|short questions|long questions|"
    r"level\s+[123]|challenging questions|modified exam questions|extra eya|key concepts|useful tools|"
    r"calculator programs|required knowledge|part\s+[a-z]|before the lesson|after the lesson)",
    re.I,
)
PURE_CURRENCY_RE = re.compile(r"(?<!\\)\$(\d+(?:,\d{3})*(?:\.\d+)?)(?![A-Za-z0-9\\^{}_])")


def _strip_tag_lines(text: str, pattern: re.Pattern) -> str:
    """Remove `pattern` occurrences and drop lines that become empty solely because of the removal."""
    if not text or not pattern.search(text):
        return text
    out = []
    for ln in text.split("\n"):
        if pattern.search(ln):
            cleaned = pattern.sub("", ln)
            if cleaned.strip():
                out.append(cleaned)
        else:
            out.append(ln)
    return "\n".join(out)


def clean_text(s: str, keep_math: bool = True, keep_img_tags: bool = False) -> tuple[str, list[str], bool]:
    """Strip Word drawing/temp markers, extract bitmap filenames, escape literal currency $.

    When `keep_img_tags=True`, preserves `[[IMG:raw_fn]]` verbatim in the returned text
    so downstream `replace_img_placeholders()` + `text_to_pt()` can render figures in place.
    """
    imgs = IMG_TAG_RE.findall(s)
    has_drawing = bool(DRAWING_TAG_RE.search(s))
    stashed_imgs = []
    if keep_img_tags and imgs:
        def _stash_img(m):
            stashed_imgs.append(m.group(0))
            return f"\x00IMG{len(stashed_imgs) - 1}\x00"
        s = IMG_TAG_RE.sub(_stash_img, s)
    else:
        s = _strip_tag_lines(s, IMG_TAG_RE)
    s = _strip_tag_lines(s, DRAWING_TAG_RE)
    s = CHECK_TAG_RE.sub("", s)
    s = EQ_CHK_RE.sub("[formula]", s)
    s = s.replace("\t", " ")
    s = re.sub(r"[ \u00a0]+", " ", s).strip()
    # Clean stray trailing mark annotations like "(4 marks)"
    s = re.sub(r"\s*\(\d+\s*marks?\)\s*$", "", s, flags=re.I).strip()
    # Clean leading tabs/bullets
    s = s.lstrip("•☑\u2022 ")
    # Fix MathType BRACE/PILE systems of equations like `$x+y=40 \\ 2x-y=47{` or `$\{x+y=10 \\ x=3y\}$`
    def _fix_cases(m):
        inner = m.group(1).strip()
        return rf"$$\begin{{cases}} {inner} \end{{cases}}$$"
    s = re.sub(r"\$\\?\{([^$]*?\\\\[^$]*?)\\?\}\$?", _fix_cases, s)
    s = re.sub(r"\$([^$]*?\\\\[^$]*?)\{\s*\$", _fix_cases, s)
    # Merge split Word superscript runs like `^{15} ^{–} ^{2}` -> `^{15-2}` to avoid KaTeX double-superscript errors
    while re.search(r"\^\{([^{}]+)\}\s*\^\{([^{}]+)\}", s):
        s = re.sub(
            r"\^\{([^{}]+)\}\s*\^\{([^{}]+)\}",
            lambda m: f"^{{{m.group(1).replace('–', '-').replace('−', '-')}{m.group(2).replace('–', '-').replace('−', '-')}}}",
            s,
        )
    # Remove stray trailing ' +' artifact from Word/MathType cases line and put block math on its own line
    s = re.sub(r"(\\end\{cases\}\$\$)\s*\+?\s*", r"\1\n", s)
    # Escape currency $ like $100 or $x (HK dollars!) when not balanced math
    def _escape_currency_in_line(line: str) -> str:
        # First escape unambiguous currency `$123`, `$148 700`, `$x and $y` (HKD amounts!)
        line = re.sub(r"(?<!\\)\$([a-zA-Z])\s+(and|or)\s+\$([a-zA-Z])\b", r"\\$\1 \2 \\$\3", line)
        line = re.sub(r"(?<!\\)\$(\d+(?:[, ]\d{3})*(?:\.\d+)?)(?![A-Za-z\\^{}_])", r"\\$\1", line)
        return line
    s = "\n".join(_escape_currency_in_line(ln) for ln in s.split("\n"))
    if stashed_imgs:
        for i, tok in enumerate(stashed_imgs):
            s = s.replace(f"\x00IMG{i}\x00", tok)
    return s.strip(), imgs, has_drawing


def is_decorative_or_qr(fname: str) -> bool:
    """Filter out tiny icons/QR codes in raw_media if needed."""
    full = os.path.join(RAW_MEDIA_DIR, fname)
    if not os.path.exists(full):
        return True
    sz = os.path.getsize(full)
    if sz < 1200:
        return True
    return False


def compute_logical_width(raw_path: str, extent_px: list | None = None, is_vector_3x: bool = False) -> str:
    """
    Compute clean logical CSS display width (e.g. '120px') while keeping high-DPI
    underlying pixels untouched for sharp Retina rendering.
    - DOCX native bitmap with Word <wp:extent>: scale 1.35x for comfortable screen reading,
      clamped to width [84px, 440px] and height <= 250px.
    - 3x vector/PDF crop: scale pixel width / 2.6, clamped to width [96px, 440px] and height <= 250px.
    """
    w_disp = None
    h_disp = None
    if extent_px and len(extent_px) == 2 and extent_px[0] > 0 and extent_px[1] > 0:
        w_disp = extent_px[0] * 1.35
        h_disp = extent_px[1] * 1.35
    elif raw_path and os.path.exists(raw_path):
        try:
            with Image.open(raw_path) as im:
                nw, nh = im.size
            div = 2.6 if is_vector_3x else 2.8
            w_disp = nw / div
            h_disp = nh / div
        except Exception:
            return "auto"
    if not w_disp or not h_disp:
        return "auto"
    # Cap height first so tall narrow solids never take over the viewport
    max_h = 250.0
    if h_disp > max_h:
        ratio = max_h / h_disp
        w_disp *= ratio
        h_disp = max_h
    w_disp = max(84.0, min(440.0, w_disp))
    return f"{int(round(w_disp))}px"


def copy_fig_to_mod(raw_name: str, mod_fig_dir: str, extent_px: list | None = None, overwrite: bool = True) -> dict | None:
    if is_decorative_or_qr(raw_name):
        return None
    src = os.path.join(RAW_MEDIA_DIR, raw_name)
    os.makedirs(mod_fig_dir, exist_ok=True)
    ext = os.path.splitext(raw_name)[1].lower()
    if ext not in (".png", ".jpg", ".jpeg", ".gif"):
        return None
    short = hashlib.md5(raw_name.encode("utf-8")).hexdigest()[:12] + ext
    dst = os.path.join(mod_fig_dir, short)
    if overwrite or not os.path.exists(dst):
        shutil.copy2(src, dst)
    width_css = compute_logical_width(src, extent_px=extent_px, is_vector_3x=False)
    return {"file": short, "width": width_css}


def parse_inline_options(text: str) -> list[tuple[str, str]]:
    """Split line like 'A. 104   B. 538   C. 716   D. 1244' into [('A', '104'), ...]."""
    matches = list(re.finditer(r"(?:^|\t+|\s{2,}|\s)([A-D])\.\s+", text))
    if len(matches) < 2:
        return []
    labels = [m.group(1) for m in matches]
    if labels[0] != "A":
        return []
    out = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        out.append((m.group(1), text[m.end() : end].strip()))
    return out


def parse_embedded_qb_blocks(blocks: list[dict]) -> list[dict]:
    """Parse QB-style docs where each question is followed by inline Answer: / Solution:."""
    items = []
    cur = None
    state = "stem"  # stem | ans | sol

    def flush():
        nonlocal cur
        if cur and cur["stem_lines"]:
            items.append(cur)
        cur = None

    for blk in blocks:
        if blk["type"] == "tbl":
            if cur is None:
                continue  # skip header classification table
            rows_txt = [" | ".join(c.replace("\n", " ") for c in r) for r in blk["rows"]]
            tbl_line = "\n".join(rows_txt)
            if state == "stem":
                cur["stem_lines"].append(tbl_line)
            elif state == "ans":
                cur["ans_lines"].append(tbl_line)
            else:
                cur["sol_lines"].append(tbl_line)
            continue

        raw = blk["text"].strip()
        if not raw or BLANK_PAGE_RE.match(raw) or MARKS_LINE_RE.match(raw):
            continue
        if re.match(r"^Answer\s*:\s*$", raw, re.I):
            if cur:
                state = "ans"
            continue
        if re.match(r"^Solution\s*:\s*$", raw, re.I):
            if cur:
                state = "sol"
            continue
        if HEADER_SKIP_RE.match(raw) or (state != "sol" and SECTION_SKIP_RE.match(raw) and not Q_START_RE.match(raw)):
            continue

        # Start of a new numbered question?
        m_q = Q_START_RE.match(raw)
        if m_q and (state != "stem" or cur is None or int(m_q.group(1)) == cur["orig_qnum"] + 1 or (int(m_q.group(1)) <= cur["orig_qnum"] + 3 and cur["opts"])):
            # Guard against '(a) 1. ...' inside solution
            if state == "sol" and int(m_q.group(1)) != (cur["orig_qnum"] + 1 if cur else 1):
                if cur:
                    cur["sol_lines"].append(raw)
                continue
            flush()
            cur = {
                "orig_qnum": int(m_q.group(1)),
                "stem_lines": [m_q.group(2).strip()],
                "opts": {},
                "ans_lines": [],
                "sol_lines": [],
                "imgs": [],
                "has_drawing": False,
            }
            state = "stem"
            continue

        if cur is None:
            continue

        if state == "stem":
            # Single-line or multi-line MC options
            m_opt = OPT_LINE_RE.match(raw)
            if m_opt:
                cur["opts"][m_opt.group(1)] = m_opt.group(2).strip()
            else:
                in_opts = parse_inline_options(raw)
                if in_opts:
                    for lbl, val in in_opts:
                        cur["opts"][lbl] = val
                else:
                    cur["stem_lines"].append(raw)
        elif state == "ans":
            cur["ans_lines"].append(raw)
        else:
            cur["sol_lines"].append(raw)

    flush()
    return items


def parse_generic_blocks(blocks: list[dict]) -> tuple[list[dict], dict[int, str], dict[int, str]]:
    """
    Parse a question doc that may have a trailing `Answers` / `Solutions` section
    inside the same file (like PrepWS), OR be paired with external Answer/Solution files.
    """
    q_blocks = []
    tail_ans_blocks = []
    tail_sol_blocks = []
    mode = "q"

    for blk in blocks:
        if blk["type"] == "p":
            txt = blk["text"].strip()
            if re.match(r"^Answers?\s*$", txt, re.I) and len(q_blocks) >= 3:
                mode = "ans"
                continue
            if re.match(r"^Solutions?\s*$", txt, re.I) and len(q_blocks) >= 3:
                mode = "sol"
                continue
        if mode == "q":
            q_blocks.append(blk)
        elif mode == "ans":
            tail_ans_blocks.append(blk)
        else:
            tail_sol_blocks.append(blk)

    # Parse questions from q_blocks
    items = []
    cur = None
    last_q = 0
    for blk in q_blocks:
        if blk["type"] == "tbl":
            if cur is None:
                continue
            tbl_txt = "\n".join(" | ".join(c.replace("\n", " ") for c in r) for r in blk["rows"])
            if "QR Zone" in tbl_txt or "Teaching Video" in tbl_txt or "Skills Drilling" in tbl_txt:
                continue
            cur["stem_lines"].append(tbl_txt)
            continue
        raw = blk["text"].strip()
        if not raw or BLANK_PAGE_RE.match(raw) or MARKS_LINE_RE.match(raw):
            continue
        if HEADER_SKIP_RE.match(raw) or SECTION_SKIP_RE.match(raw):
            continue
        if re.match(r"^(?:Public Exam Reference\s*:|Type\s+\d+\s+)", raw, re.I):
            continue
        m_q = Q_START_RE.match(raw)
        if m_q:
            qn = int(m_q.group(1))
            if (cur is None and qn == 1) or (qn >= last_q + 1 and qn <= last_q + 5) or (cur is not None and qn == 1 and last_q >= 3):
                if cur and cur["stem_lines"]:
                    items.append(cur)
                last_q = qn
                cur = {
                    "orig_qnum": qn,
                    "stem_lines": [m_q.group(2).strip()],
                    "opts": {},
                    "ans_lines": [],
                    "sol_lines": [],
                }
                continue
        if cur is None:
            continue
        m_opt = OPT_LINE_RE.match(raw)
        if m_opt:
            cur["opts"][m_opt.group(1)] = m_opt.group(2).strip()
        else:
            in_opts = parse_inline_options(raw)
            if in_opts:
                for lbl, val in in_opts:
                    cur["opts"][lbl] = val
            else:
                cur["stem_lines"].append(raw)
    if cur and cur["stem_lines"]:
        items.append(cur)

    ans_map = parse_numbered_map(tail_ans_blocks) if tail_ans_blocks else {}
    sol_map = parse_numbered_map(tail_sol_blocks) if tail_sol_blocks else {}
    return items, ans_map, sol_map


def parse_sol_file_maps(blocks: list[dict]) -> tuple[dict[int, str], dict[int, str]]:
    """
    Extract clean (ans_map, sol_map) from a `_Sol` / `_Solution` docx.
    If the document contains explicit `Answer:` / `Solution:` markers under each
    numbered question, strip the repeated question stem and separate Answer from Solution!
    """
    has_markers = any(
        b["type"] == "p" and re.match(r"^(?:Answer|Solution)\s*:?\s*$", b["text"].strip(), re.I)
        for b in blocks
    )
    if not has_markers:
        return {}, parse_numbered_map(blocks)

    ans_out = {}
    sol_out = {}
    cur_q = None
    state = "stem"  # stem | ans | sol
    ans_buf = []
    sol_buf = []

    def flush():
        nonlocal cur_q, ans_buf, sol_buf, state
        if cur_q is not None:
            if ans_buf:
                a_txt = "\n".join(ans_buf).strip()
                if cur_q not in ans_out:
                    ans_out[cur_q] = a_txt
            if sol_buf:
                s_txt = "\n".join(sol_buf).strip()
                if cur_q not in sol_out:
                    sol_out[cur_q] = s_txt
        cur_q = None
        ans_buf = []
        sol_buf = []
        state = "stem"

    for blk in blocks:
        if blk["type"] == "tbl":
            tbl_txt = "\n".join(" | ".join(c.replace("\n", " ") for c in r) for r in blk["rows"])
            if state == "ans":
                ans_buf.append(tbl_txt)
            elif state == "sol":
                sol_buf.append(tbl_txt)
            continue
        raw = blk["text"].strip()
        if not raw or BLANK_PAGE_RE.match(raw) or MARKS_LINE_RE.match(raw):
            continue
        if re.match(r"^Answer\s*:?\s*$", raw, re.I):
            if cur_q is not None:
                state = "ans"
            continue
        if re.match(r"^Solution\s*:?\s*$", raw, re.I):
            if cur_q is not None:
                state = "sol"
            continue
        if re.match(r"^Public Exam Reference\s*:", raw, re.I):
            continue
        if HEADER_SKIP_RE.match(raw):
            continue
        m_q = Q_START_RE.match(raw)
        if m_q:
            qn = int(m_q.group(1))
            if cur_q is None or (state != "stem" and (qn == cur_q + 1 or (1 <= qn <= cur_q + 5))) or (state == "stem" and qn >= 1):
                if state != "sol" or qn == (cur_q + 1 if cur_q is not None else 1):
                    flush()
                    cur_q = qn
                    state = "stem"
                    continue
        if cur_q is not None:
            if state == "ans":
                ans_buf.append(raw)
            elif state == "sol":
                sol_buf.append(raw)
    flush()
    return ans_out, sol_out


def parse_numbered_map(blocks: list[dict]) -> dict[int, str]:
    """Extract {qnum: joined text} from an Answers or Solutions docx."""
    out = {}
    cur_q = None
    buf = []

    def flush():
        nonlocal cur_q, buf
        if cur_q is not None and buf:
            txt = "\n".join(buf).strip()
            if cur_q in out:
                out[cur_q] += "\n" + txt
            else:
                out[cur_q] = txt
        cur_q = None
        buf = []

    for blk in blocks:
        if blk["type"] == "tbl":
            if cur_q is not None:
                buf.append("\n".join(" | ".join(c.replace("\n", " ") for c in r) for r in blk["rows"]))
            continue
        raw = blk["text"].strip()
        if not raw or BLANK_PAGE_RE.match(raw) or HEADER_SKIP_RE.match(raw):
            continue
        m_q = Q_START_RE.match(raw)
        if m_q:
            qn = int(m_q.group(1))
            if cur_q is None or (1 <= qn <= cur_q + 5) or qn == 1:
                flush()
                cur_q = qn
                buf = [m_q.group(2).strip()]
                continue
        if cur_q is not None:
            buf.append(raw)
    flush()
    return out


def normalize_stem_match_key(entry: dict) -> str:
    """Pair a question docx with its matching _Sol / _Answers sibling."""
    stem = os.path.basename(entry["path"])
    stem = os.path.splitext(stem)[0]
    stem = re.sub(r"_(?:SolQAS|Sol|Solution|Solutions|Answers|Ans|Main|S)(?=_|$)", "", stem, flags=re.I)
    stem = re.sub(r"_E$", "", stem, flags=re.I)
    return (entry["module"] + "::" + entry["sub_dir"].replace("/Solutions", "").replace("\\Solutions", "") + "::" + stem).lower()


def build_mod_page_index(mod_key: str):
    """
    Load `workspaces/1A_TR/<mod>/page_map.json` and `merged_source.pdf` text layer
    for exact physical PDF page mapping (`page` and `answer_page`).
    """
    mod_dir = os.path.join(WS_DIR, mod_key)
    pm_path = os.path.join(mod_dir, "page_map.json")
    pdf_path = os.path.join(mod_dir, "merged_source.pdf")
    if not (os.path.exists(pm_path) and os.path.exists(pdf_path)):
        return None
    pm = json.load(open(pm_path, encoding="utf-8"))
    by_key = {e["key"]: e for e in pm.get("entries", [])}
    doc = fitz.open(pdf_path)
    norm_pages = {}
    for pno in range(1, len(doc) + 1):
        txt = doc[pno - 1].get_text("text")
        norm_pages[pno] = re.sub(r"[^a-z0-9]+", " ", txt.lower())
    doc.close()
    return {
        "total_pages": len(norm_pages),
        "by_key": by_key,
        "norm_pages": norm_pages,
        "page_base": f"/workspaces/{BOOK_ID}/{mod_key}/pages_3x",
    }


def locate_page(page_idx: dict, entry_key: str, qnum: int, text_hint: str, fallback: int = None) -> int | None:
    if not page_idx:
        return fallback
    e = page_idx["by_key"].get(entry_key)
    if not e:
        return fallback
    start_p, end_p = int(e["start_page"]), int(e["end_page"])
    if start_p == end_p:
        return start_p
    # Build clean alphanumeric search probes from text_hint
    clean_hint = re.sub(r"\[\[(?:FIG|IMG|DRAWING)[^\]]*\]\]", " ", text_hint or "")
    clean_hint = re.sub(r"\$[^$]*\$", " ", clean_hint)
    words = [w for w in re.sub(r"[^a-z0-9]+", " ", clean_hint.lower()).split() if len(w) >= 3]
    probes = []
    if len(words) >= 6:
        probes.append(" ".join(words[:7]))
        probes.append(" ".join(words[2:8]))
    if len(words) >= 4:
        probes.append(" ".join(words[:4]))
    best_p = None
    best_score = 0
    for pno in range(start_p, end_p + 1):
        ptxt = page_idx["norm_pages"].get(pno, "")
        for idx, pr in enumerate(probes):
            if pr and pr in ptxt:
                return pno
        # Token overlap fallback
        if words:
            score = sum(1 for w in words[:12] if w in ptxt)
            if score > best_score:
                best_score = score
                best_p = pno
    if best_p is not None and best_score >= min(3, max(1, len(words) // 2)):
        return best_p
    return fallback if fallback is not None else start_p


CH_TITLES = {
    1: "Chapter 1 Basic Computation",
    2: "Chapter 2 Directed Numbers",
    3: "Chapter 3 Algebraic Expressions",
    4: "Chapter 4 Linear Equations in One Unknown",
    5: "Chapter 5 Polynomials",
    6: "Chapter 6 Area and Volume (1)",
}

SEC_TITLES = {
    "1.1": "1.1 Divisibility",
    "1.2": "1.2 Prime Factorization",
    "1.3": "1.3 H.C.F. and L.C.M.",
    "1.4": "1.4 Arithmetic Operations of Whole Numbers",
    "1.5": "1.5 Fractions",
    "1.6": "1.6 Decimals",
    "2.1": "2.1 Introduction to Directed Numbers",
    "2.2": "2.2 Addition and Subtraction",
    "2.3": "2.3 Multiplication and Division",
    "3.1": "3.1 Introduction to Algebra",
    "3.2": "3.2 Simplification of Algebraic Expressions",
    "3.3": "3.3 Formulas and Method of Substitution",
    "3.4": "3.4 Sequences",
    "4.1": "4.1 Basic Methods for Solving Equations",
    "4.2": "4.2 Equations with Terms of the Same Unknown and Brackets",
    "4.3": "4.3 Equations with Fractions",
    "4.4": "4.4 Applications of Equations",
    "5.1": "5.1 Simplification of Expressions in Index Notation",
    "5.2": "5.2 Concept of Polynomials",
    "5.3": "5.3 Addition and Subtraction of Polynomials",
    "5.4": "5.4 Multiplication of Polynomials",
    "6.0": "6.0 Review on Areas and Volumes",
    "6.1": "6.1 Solids",
    "6.2": "6.2 Volumes and Total Surface Areas of Prisms",
}

BRIDGING_UNITS = {
    "01": "01 Numbers and Arithmetic Operations",
    "02": "02 Basic Algebra",
    "03": "03 Approximate Value",
    "04": "04 Simple Percentage",
    "05": "05 Basic Geometry",
    "06": "06 Perimeter, Area, Volume and Speed",
    "07": "07 Simple Statistical Chart",
}

EXAM_PACK_TITLES = {
    "01": "01 Percentages",
    "02": "02 Rate, Ratio and Variations",
    "03": "03 Estimation, Approximation and Error",
    "04": "04 Polynomials",
    "05": "05 Formulas and Sequences",
    "06": "06 Equations",
    "07": "07 Functions and Graphs",
    "09": "09 Inequalities and Linear Programming",
    "10": "10 Mensuration",
    "11": "11 Geometry",
    "12": "12 Symmetry and Transformation",
    "13": "13 Coordinate Geometry",
    "14": "14 Trigonometry",
    "15": "15 Probability",
    "16": "16 Statistics",
}


def clean_section_label(mod_key: str, s: dict) -> str | None:
    """Map raw file metadata to the approved clean catalog section name (zero 1A / _E / folder junk)."""
    lbl = s["label"]
    if "contents" in lbl.lower() or "appendix" in lbl.lower():
        return None
    if mod_key == "qb":
        m_sec = re.search(r"Ch0?(\d)_(\d+\.\d+)", lbl, re.I)
        if m_sec:
            return SEC_TITLES.get(m_sec.group(2), m_sec.group(2))
        m_mc = re.search(r"Ch0?(\d)_mc", lbl, re.I)
        if m_mc:
            return f"Chapter {int(m_mc.group(1))} Multiple-choice Questions"
        m_ic = re.search(r"Ch0?(\d)_ic", lbl, re.I)
        if m_ic:
            return f"Chapter {int(m_ic.group(1))} Integrated Questions"
    if mod_key in ("lesson_ws", "further_practice"):
        tier = "Boosting" if "boosting" in lbl.lower() else "Basic"
        m_sec = re.search(r"Ch0?\d_(\d+\.\d+)", lbl, re.I)
        if m_sec:
            return f"{tier} · {m_sec.group(1)}"
    if mod_key == "prep_ws":
        m_sec = re.search(r"Ch0?\d_(\d+\.\d+)", lbl, re.I)
        if m_sec:
            return SEC_TITLES.get(m_sec.group(1), m_sec.group(1))
    if mod_key == "test_paper":
        m_sq = re.search(r"SectionQuiz_1A_Ch0?\d_(\d+\.\d+)", lbl, re.I)
        if m_sq:
            return f"Section Quiz {m_sq.group(1)}"
        m_ct = re.search(r"ChapterTest_1A_Ch0?(\d)(_pre)?", lbl, re.I)
        if m_ct:
            ch_n = int(m_ct.group(1))
            return f"Chapter Test {ch_n} (Pre)" if m_ct.group(2) else f"Chapter Test {ch_n}"
    if mod_key == "exam":
        return "First Term Exam"
    if mod_key in ("tsa_ws", "dse_ws"):
        m_ch = re.search(r"Ch0?(\d)", lbl, re.I)
        if m_ch:
            return CH_TITLES.get(int(m_ch.group(1)), f"Chapter {int(m_ch.group(1))}")
    if mod_key in ("bridging_ex", "bridging_course"):
        m_u = re.search(r"_(\d{2})_", lbl)
        if m_u:
            return BRIDGING_UNITS.get(m_u.group(1), f"Unit {m_u.group(1)}")
    if mod_key == "exam_pack":
        m_ep = re.match(r"^(\d{2})_", lbl)
        if m_ep:
            return EXAM_PACK_TITLES.get(m_ep.group(1), lbl)
    return lbl


def doc_sort_key(mod_key: str, s: dict):
    """Order Basic before Boosting and Section Quiz before Chapter Test cleanly."""
    lbl = s["label"].lower()
    if mod_key in ("lesson_ws", "further_practice"):
        tier = 1 if "boosting" in lbl else 0
        m = re.search(r"ch0?(\d)_(\d+)\.(\d+)", lbl)
        nums = (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else (99, 99, 99)
        return (tier, nums, lbl)
    if mod_key == "test_paper":
        is_ct = 1 if "chaptertest" in lbl else 0
        m = re.search(r"ch0?(\d)(?:_(\d+)\.(\d+))?", lbl)
        ch_n = int(m.group(1)) if m else 99
        s1 = int(m.group(2)) if (m and m.group(2)) else 0
        s2 = int(m.group(3)) if (m and m.group(3)) else 0
        is_main = 0 if "_pre_" in lbl else 1
        return (is_ct, ch_n, s1, s2, is_main, lbl)
    return (0, lbl)


def main():
    cfg = json.load(open(MANIFEST_PATH, encoding="utf-8"))
    sources = cfg["sources"]

    # Index external answers & solutions by normalized sibling key
    ans_docs = {}
    sol_docs = {}
    q_docs = []
    for s in sources:
        if s["role"] == "answer":
            ans_docs[normalize_stem_match_key(s)] = s
        elif s["role"] == "solution":
            sol_docs[normalize_stem_match_key(s)] = s
        else:
            q_docs.append(s)

    # Group question docs by module
    by_mod = {}
    for s in q_docs:
        by_mod.setdefault(s["module"], []).append(s)

    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    all_items = []
    chapter_tree = []
    chapter_datasets = []

    # Module 01: Workbook (reusing 100% visually verified 1A_WB, renumbered cleanly per leaf chapter)
    WB_CHAPTER_MAP = {
        "Chapter 1": ("Chapter 1 Basic Computation", "ch1", 62),
        "Chapter 2": ("Chapter 2 Directed Numbers", "ch2", 63),
        "Chapter 3": ("Chapter 3 Algebraic Expressions", "ch3", 63),
        "Chapter 4": ("Chapter 4 Linear Equations in One Unknown", "ch4", 64),
        "Chapter 5": ("Chapter 5 Polynomials", "ch5", 64),
        "Chapter 6": ("Chapter 6 Area and Volume (1)", "ch6", 65),
        "Revision Test (MC)": ("Revision Test (Multiple-choice Questions)", "rev", 65),
    }
    wb_full_path = os.path.join(ROOT, "workspaces", "1A_WB", "full_book_items.json")
    wb_pm_path = os.path.join(ROOT, "workspaces", "1A_WB", "page_map.json")
    wb_pm = json.load(open(wb_pm_path, encoding="utf-8")) if os.path.exists(wb_pm_path) else {}
    wb_entries = {e["key"]: e for e in wb_pm.get("entries", [])}
    wb_ans_e = wb_entries.get("answers")
    if os.path.exists(wb_full_path):
        wb_data = json.load(open(wb_full_path, encoding="utf-8"))
        wb_items = wb_data.get("items", [])
        wb_total_pages = int(wb_data.get("total_pages", 204))
        wb_children = []
        wb_sec_seq = {}
        for ch_entry in wb_data.get("chapter_tree", []):
            ch_clean = WB_CHAPTER_MAP.get(ch_entry["name"], (ch_entry["name"], "", 62))[0]
            wb_children.append({"name": ch_clean, "count": ch_entry["count"]})
        for it in wb_items:
            m = it["_meta"]
            orig_ch = m.get("chapter_name", "")
            sec_clean, wb_ch_key, short_ans_p = WB_CHAPTER_MAP.get(orig_ch, (orig_ch, "", 62))
            wb_sec_seq[sec_clean] = wb_sec_seq.get(sec_clean, 0) + 1
            new_qn = wb_sec_seq[sec_clean]
            new_seq = f"{new_qn:02d}"
            sol_p = m.get("answer_page")  # In 1A_WB, answer_page stores the exact SolQAS page
            m["chapter_name"] = "Workbook"
            m["section_name"] = sec_clean
            m["qnum"] = new_qn
            m["seq"] = new_seq
            m["chapter_path"] = f"{BOOK_NAME} > Workbook > {sec_clean}"
            m["total_pages"] = wb_total_pages
            m["answer_page"] = short_ans_p
            m["analysis_page"] = sol_p
            q_e = wb_entries.get(f"{wb_ch_key}_q")
            s_e = wb_entries.get(f"{wb_ch_key}_sol")
            if q_e:
                m["question_doc"] = {
                    "label": os.path.basename(q_e.get("source_docx") or q_e["label"]),
                    "start_page": int(q_e["start_page"]),
                    "end_page": int(q_e["end_page"]),
                }
            if wb_ans_e:
                m["answer_doc"] = {
                    "label": os.path.basename(wb_ans_e.get("source_docx") or wb_ans_e["label"]),
                    "start_page": int(wb_ans_e["start_page"]),
                    "end_page": int(wb_ans_e["end_page"]),
                }
            if s_e:
                m["analysis_doc"] = {
                    "label": os.path.basename(s_e.get("source_docx") or s_e["label"]),
                    "start_page": int(s_e["start_page"]),
                    "end_page": int(s_e["end_page"]),
                }
            it["exercise"]["title"] = f"Workbook · {sec_clean} #{new_seq}"
            it["exercise"]["business_title_map"] = [{"subject_id": 9, "title": new_seq}]
            for sq in it.get("exercise", {}).get("item_list", []):
                sq["relationTags"] = [
                    {
                        "subject": {"id": 9, "name": "必修数学"},
                        "chapter": [
                            {"name": BOOK_NAME},
                            {"name": "Workbook"},
                            {"name": sec_clean},
                        ],
                        "subject_tag": [
                            {"node_id": 0, "node_name": f"第{new_qn}题"}
                        ],
                    }
                ]
            def _apply_wb_widths(obj):
                if isinstance(obj, list):
                    for x in obj:
                        _apply_wb_widths(x)
                elif isinstance(obj, dict):
                    if obj.get("_type") == "image":
                        u = obj.get("src") or ""
                        if u.startswith("/"):
                            lp = os.path.join(ROOT, u.lstrip("/").replace("/", os.sep))
                            w_css = compute_logical_width(lp, extent_px=None, is_vector_3x=True)
                            obj["width"] = w_css
                            if isinstance(obj.get("styles"), dict):
                                obj["styles"]["width"] = w_css
                    for v in obj.values():
                        if isinstance(v, (list, dict)):
                            _apply_wb_widths(v)
            _apply_wb_widths(it.get("content", []))
            _apply_wb_widths(it.get("exercise", {}).get("item_list", []))
            all_items.append(it)
        chapter_tree.append({
            "name": "Workbook",
            "full_name": "01 Workbook",
            "count": len(wb_items),
            "answer_pages": [62, 63, 64, 65],
            "children": wb_children,
        })
        chapter_datasets.append({
            "id": f"{BOOK_ID}_workbook",
            "label": f"{BOOK_NAME} · Workbook ({len(wb_items)}题)",
            "shortLabel": "Workbook",
            "count": len(wb_items),
            "itemsUrl": "/workspaces/1A_WB/full_book_items.json",
            "pagesBaseUrl": "/workspaces/1A_WB/pages_3x",
            "totalPages": wb_data.get("total_pages", 204),
            "storageKey": "weixue_review_1A_TR_workbook_v1",
        })
        print(f"  [MOD] {'01 Workbook':40s}: {len(wb_items):4d} items, {len(wb_children):2d} sections")

    MODULES_ORDER = [
        (2, "qb", "02 Question Bank", "Question Bank"),
        (3, "lesson_ws", "03 Lesson Worksheets", "Lesson Worksheets"),
        (4, "further_practice", "04 Further Practice", "Further Practice"),
        (5, "prep_ws", "05 Preparation Worksheets", "Preparation Worksheets"),
        (6, "test_paper", "06 Test Paper", "Test Paper"),
        (7, "exam", "07 Exam", "Exam"),
        (8, "tsa_ws", "08 TSA Preparation Worksheets", "TSA Preparation Worksheets"),
        (9, "dse_ws", "09 DSE Preparation Worksheets", "DSE Preparation Worksheets"),
        (10, "bridging_ex", "10 Exercises for Bridging to S1", "Exercises for Bridging to S1"),
        (11, "bridging_course", "11 Mathematics Bridging Course (P6 to S1)", "Mathematics Bridging Course (P6 to S1)"),
        (12, "exam_pack", "12 All-in-one Exam Pack", "All-in-one Exam Pack"),
    ]

    for ch_num, mod_key, ch_full, ch_short in MODULES_ORDER:
        docs = sorted(by_mod.get(mod_key, []), key=lambda x: doc_sort_key(mod_key, x))
        if not docs:
            continue
        cb = ChapterBuilder(
            ch_num=ch_num,
            ch_title=ch_full,
            ws_sub=mod_key,
            book_prefix=BOOK_ID,
            book_name=BOOK_NAME,
            source_pdf=os.path.join(ROOT, cfg["base_dir"]),
        )
        mod_fig_dir = os.path.join(WS_DIR, mod_key, "figures")
        page_idx = build_mod_page_index(mod_key)
        mod_page_base = page_idx["page_base"] if page_idx else f"/workspaces/{BOOK_ID}/pages_3x"
        mod_total_pages = page_idx["total_pages"] if page_idx else 0
        cb.page_base = mod_page_base
        sec_idx = 0
        sec_counts = {}
        sec_order = []

        for s in docs:
            sec_label = clean_section_label(mod_key, s)
            if not sec_label:
                continue  # skip Contents / Appendix docs
            jpath = os.path.join(DRAFT_DIR, f"{s['key']}.json")
            if not os.path.exists(jpath):
                continue
            draft = json.load(open(jpath, encoding="utf-8"))
            blocks = draft.get("blocks", [])
            doc_extents = dict(draft.get("media_extents") or {})

            sec_idx += 1
            sec_code = f"{ch_num:02d}.{sec_idx:02d}"
            node_name = f"{sec_code} {sec_label}"
            sec_key = f"s{sec_idx:02d}"

            # Check if QB-style inline Answer:/Solution: exists
            has_inline_ans = any(
                b["type"] == "p" and re.match(r"^Answer\s*:\s*$", b["text"].strip(), re.I)
                for b in blocks
            )
            if has_inline_ans:
                parsed = parse_embedded_qb_blocks(blocks)
                ext_ans, ext_sol = {}, {}
            else:
                parsed, ext_ans, ext_sol = parse_generic_blocks(blocks)

            # Merge external Answers/Solutions sibling docs if present
            pair_key = normalize_stem_match_key(s)
            if pair_key in ans_docs:
                aj = os.path.join(DRAFT_DIR, f"{ans_docs[pair_key]['key']}.json")
                if os.path.exists(aj):
                    ad = json.load(open(aj, encoding="utf-8"))
                    doc_extents.update(ad.get("media_extents") or {})
                    a_map = parse_numbered_map(ad.get("blocks", []))
                    for k, v in a_map.items():
                        ext_ans.setdefault(k, v)
            if pair_key in sol_docs:
                sj = os.path.join(DRAFT_DIR, f"{sol_docs[pair_key]['key']}.json")
                if os.path.exists(sj):
                    sd = json.load(open(sj, encoding="utf-8"))
                    doc_extents.update(sd.get("media_extents") or {})
                    a_map, s_map = parse_sol_file_maps(sd.get("blocks", []))
                    for k, v in a_map.items():
                        ext_ans.setdefault(k, v)
                    for k, v in s_map.items():
                        ext_sol.setdefault(k, v)

            if not parsed:
                continue

            q_seq = 0
            for q in parsed:
                q_seq += 1
                orig_qn = q["orig_qnum"]

                raw_stem = "\n".join(q["stem_lines"])
                stem_txt, stem_imgs, stem_drw = clean_text(raw_stem)
                if not stem_txt:
                    q_seq -= 1
                    continue

                figs = []
                for im in stem_imgs:
                    copied = copy_fig_to_mod(im, mod_fig_dir, extent_px=doc_extents.get(im), overwrite=False)
                    if copied:
                        figs.append(copied)

                raw_ans = "\n".join(q["ans_lines"]) if q["ans_lines"] else ext_ans.get(orig_qn, "")
                ans_txt, ans_imgs, _ = clean_text(raw_ans)
                raw_sol = "\n".join(q["sol_lines"]) if q["sol_lines"] else ext_sol.get(orig_qn, "")
                sol_txt, sol_imgs, _ = clean_text(raw_sol)

                sol_figs = []
                for im in sol_imgs + ans_imgs:
                    copied = copy_fig_to_mod(im, mod_fig_dir, extent_px=doc_extents.get(im), overwrite=False)
                    if copied:
                        sol_figs.append(copied)

                # Determine MC vs short_answer
                opts = q.get("opts") or {}
                has_4_opts = all(k in opts for k in ("A", "B", "C", "D"))
                qtype = "short_answer"
                opt_list = None
                opt_figs = None
                correct = None
                if has_4_opts:
                    is_multi = "more than 1 answer" in stem_txt.lower() or "more than one answer" in stem_txt.lower()
                    ans_letters = re.findall(r"\b([A-D])\b", ans_txt.upper())
                    if not ans_letters and sol_txt:
                        m_ans = re.search(r"answer\s+is\s+([A-D])\b", sol_txt, re.I)
                        if m_ans:
                            ans_letters = [m_ans.group(1).upper()]
                    if ans_letters:
                        qtype = "multiple_choice" if (is_multi or len(set(ans_letters)) > 1) else "single_choice"
                        opt_list = []
                        opt_figs = []
                        for k in ("A", "B", "C", "D"):
                            ot, oimgs, _ = clean_text(opts[k])
                            of = copy_fig_to_mod(oimgs[0], mod_fig_dir, extent_px=doc_extents.get(oimgs[0]), overwrite=False) if oimgs else None
                            opt_list.append(ot if (ot or of) else f"Option {k}")
                            opt_figs.append(of)
                        correct = sorted(set(ord(ch) - ord("A") + 1 for ch in ans_letters))
                        if qtype == "single_choice":
                            correct = correct[0]

                # Fallback: ensure short_answer always has non-empty answer for online MCP validation
                if qtype == "short_answer" and not ans_txt:
                    if sol_txt:
                        ans_txt = sol_txt.splitlines()[-1][:200].strip() or "See solution."
                    else:
                        ans_txt = "Refer to source document."

                flags = []
                if stem_drw and not figs:
                    flags.append("VECTOR_DRAWING_CHECK")

                q_entry_key = s["key"]
                ans_entry_key = (
                    ans_docs[pair_key]["key"]
                    if pair_key in ans_docs
                    else (sol_docs[pair_key]["key"] if pair_key in sol_docs else q_entry_key)
                )
                sol_entry_key = (
                    sol_docs[pair_key]["key"]
                    if pair_key in sol_docs
                    else (q_entry_key if sol_txt else None)
                )
                q_page = locate_page(page_idx, q_entry_key, orig_qn, stem_txt, fallback=1) or 1
                a_page = (
                    locate_page(page_idx, ans_entry_key, orig_qn, (ans_txt or stem_txt), fallback=None)
                    if (page_idx and ans_entry_key)
                    else None
                )
                sol_page = (
                    locate_page(page_idx, sol_entry_key, orig_qn, (sol_txt or ans_txt or stem_txt), fallback=None)
                    if (page_idx and sol_entry_key)
                    else None
                )
                if ans_entry_key == sol_entry_key and sol_page:
                    a_page = sol_page

                cb.add(
                    section_key=sec_key,
                    node_name=node_name,
                    qnum=q_seq,
                    page=q_page,
                    level=1,
                    qtype=qtype,
                    stem=stem_txt,
                    answer=ans_txt,
                    options=opt_list,
                    correct=correct,
                    figure=figs if figs else None,
                    option_figures=opt_figs if (opt_figs and any(opt_figs)) else None,
                    title_num=f"#{q_seq:02d}",
                    flags=flags,
                    answer_page=a_page,
                    analysis=sol_txt if sol_txt else None,
                    analysis_figure=sol_figs if sol_figs else None,
                )
                # Clean title without `1A_TR` prefix + guarantee non-empty subquestion answer
                added_it = cb.items[-1]
                added_it["exercise"]["title"] = f"{ch_short} · {sec_label} #{q_seq:02d}"
                for sq in added_it["exercise"].get("item_list", []):
                    if sq.get("type_code") == "short_answer":
                        has_a = any(
                            (c.get("text", "").strip() or c.get("_type") in ("latexFormula", "image"))
                            for b in sq.get("answer", [])
                            for c in b.get("children", [])
                        )
                        if not has_a:
                            sq["answer"] = [{"_key": f"{added_it['id']}_af{sq.get('sort',1)}", "_type": "block", "style": "normal", "children": [{"_type": "span", "_key": f"{added_it['id']}_af{sq.get('sort',1)}-0", "text": "See solution.", "marks": []}], "markDefs": []}]
                if page_idx:
                    meta_ref = added_it["_meta"]
                    meta_ref["total_pages"] = mod_total_pages
                    meta_ref["analysis_page"] = sol_page
                    q_e = page_idx["by_key"].get(q_entry_key)
                    a_e = page_idx["by_key"].get(ans_entry_key) if ans_entry_key else None
                    s_e = page_idx["by_key"].get(sol_entry_key) if sol_entry_key else None
                    if q_e:
                        meta_ref["question_doc"] = {
                            "label": os.path.basename(q_e.get("source_docx") or q_e["label"]),
                            "start_page": int(q_e["start_page"]),
                            "end_page": int(q_e["end_page"]),
                        }
                    if a_e:
                        meta_ref["answer_doc"] = {
                            "label": os.path.basename(a_e.get("source_docx") or a_e["label"]),
                            "start_page": int(a_e["start_page"]),
                            "end_page": int(a_e["end_page"]),
                        }
                        meta_ref["chapter_answer_pages"] = list(range(int(a_e["start_page"]), int(a_e["end_page"]) + 1))
                    if s_e:
                        meta_ref["analysis_doc"] = {
                            "label": os.path.basename(s_e.get("source_docx") or s_e["label"]),
                            "start_page": int(s_e["start_page"]),
                            "end_page": int(s_e["end_page"]),
                        }

            if q_seq > 0:
                sec_counts[sec_label] = q_seq
                sec_order.append(sec_label)

        if not cb.items:
            continue

        # Attach chapter metadata & real per-module page_base when rendered
        mod_pages_dir = os.path.join(WS_DIR, mod_key, "pages_3x")
        has_mod_pages = os.path.isdir(mod_pages_dir) and any(f.endswith(".png") for f in os.listdir(mod_pages_dir))
        mod_page_base = f"/workspaces/{BOOK_ID}/{mod_key}/pages_3x" if has_mod_pages else f"/workspaces/{BOOK_ID}/pages_3x"
        cb.page_base = mod_page_base
        for it in cb.items:
            m = it["_meta"]
            m["chapter_name"] = ch_short
            m["section_name"] = re.sub(r"^\d{2}\.\d{2}\s+", "", m["node_name"])
            m["chapter_path"] = f"{BOOK_NAME} > {ch_short} > {m['section_name']}"
            m["page_base"] = mod_page_base
            for sq in it.get("exercise", {}).get("item_list", []):
                sq["relationTags"] = [
                    {
                        "subject": {"id": 9, "name": "必修数学"},
                        "chapter": [
                            {"name": BOOK_NAME},
                            {"name": ch_short},
                            {"name": m["section_name"]},
                        ],
                        "subject_tag": [
                            {"node_id": 0, "node_name": f"第{int(m['qnum'])}题"}
                        ],
                    }
                ]
            all_items.append(it)

        cb.save(label=f"{BOOK_NAME} · {ch_short}", update_manifest=False)
        chapter_tree.append({
            "name": ch_short,
            "full_name": ch_full,
            "count": len(cb.items),
            "answer_pages": [],
            "children": [{"name": sn, "count": sec_counts[sn]} for sn in sec_order],
        })
        chapter_datasets.append({
            "id": f"{BOOK_ID}_{mod_key}",
            "label": f"{BOOK_NAME} · {ch_short} ({len(cb.items)}题)",
            "shortLabel": ch_short,
            "count": len(cb.items),
            "itemsUrl": f"/workspaces/{BOOK_ID}/{mod_key}/items.json",
            "pagesBaseUrl": mod_page_base,
            "totalPages": mod_total_pages,
            "storageKey": f"weixue_review_{BOOK_ID}_{mod_key}_v1",
        })
        print(f"  [MOD] {ch_full:40s}: {len(cb.items):4d} items, {len(sec_order):2d} sections")

    # Save unified full_book_items.json
    full_path = os.path.join(WS_DIR, "full_book_items.json")
    with open(full_path, "w", encoding="utf-8") as f:
        json.dump({
            "build_id": build_id,
            "pipeline": "docx",
            "total_pages": 204,
            "pages_base_url": "/workspaces/1A_WB/pages_3x",
            "source_pdf": os.path.join(ROOT, cfg["base_dir"]),
            "source_manifest": f"books/{BOOK_ID}/sources.json",
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": BOOK_NAME,
            "chapter_tree": chapter_tree,
            "items": all_items,
        }, f, ensure_ascii=False, indent=2)

    # Save full_book_mcp_import.json (required by scripts/sync_to_online.py)
    subq_total = sum(len(x["exercise"]["item_list"]) for x in all_items)
    mcp_path = os.path.join(WS_DIR, "full_book_mcp_import.json")
    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump({
            "schema_target": "weixue-question-bank-线上 / question_import_submit",
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": BOOK_NAME,
            "chapter_tree": chapter_tree,
            "summary": {
                "total_items": len(all_items),
                "total_sub_questions": subq_total,
            },
            "list": [
                {
                    "type": it["type"],
                    "content": it["content"],
                    "exercise": {
                        **it["exercise"],
                        "item_list": [{k: v for k, v in sq.items() if k != "relationTags"} for sq in it["exercise"]["item_list"]],
                    },
                }
                for it in all_items
            ],
        }, f, ensure_ascii=False, indent=2)

    fig_urls = set()

    def collect_figs(obj):
        if isinstance(obj, list):
            for x in obj:
                collect_figs(x)
        elif isinstance(obj, dict):
            if obj.get("_type") == "image":
                u = obj.get("src") or obj.get("url")
                if u:
                    fig_urls.add(u)
            for v in obj.values():
                if isinstance(v, (list, dict)):
                    collect_figs(v)

    for it in all_items:
        collect_figs(it.get("content", []))
        collect_figs(it.get("exercise", {}).get("item_list", []))

    default_ds = {
        "id": f"{BOOK_ID}_full",
        "label": f"{BOOK_NAME} · 全套资源 ({len(all_items)}题)",
        "shortLabel": f"全套 ({len(all_items)}题)",
        "count": len(all_items),
        "itemsUrl": f"/workspaces/{BOOK_ID}/full_book_items.json",
        "pagesBaseUrl": "/workspaces/1A_WB/pages_3x",
        "totalPages": 204,
        "storageKey": f"weixue_review_{BOOK_ID}_full_v1",
    }

    register_book_manifest(
        book_id=BOOK_ID,
        title=BOOK_NAME,
        source_pdf_rel=cfg["base_dir"],
        subject_name="必修数学",
        default_dataset=default_ds,
        chapter_datasets=chapter_datasets,
        total_pages=204,
        question_count=len(all_items),
        subquestion_count=subq_total,
        figure_count=len(fig_urls),
        chapter_count=len(chapter_tree),
        build_id=build_id,
        cover_url="/workspaces/1A_WB/pages_3x/p001.png",
        series="教图 创新数学【教师资源 英文版】",
        category="教师资源",
    )

    print(f"\n[DONE] Unified {BOOK_ID}: {len(all_items)} items, {subq_total} sub-questions, {len(fig_urls)} figures across {len(chapter_tree)} modules -> {full_path}")
    print(f"[DONE] MCP import payload -> {mcp_path}")


if __name__ == "__main__":
    main()
