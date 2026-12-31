"""
Weixue Question Parsing 0.1.15 Deterministic Rules Engine.

Faithful Python implementation of the deterministic normalization, validation,
provenance, derived-answer ledger, and state-fingerprint rules from
`rule/weixue-question-0.1.15` (`weixue-question@0.1.15`).
"""

import hashlib
import json
import os
import re
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Unlimited outline / chapter depth (0.1.15 removes the old 6-level cap)
MAX_OUTLINE_DEPTH = None  # None == unlimited (Infinity)

# Structured exercise constants (0.1.15 contract/question/types/structured.md & lib/structure.js)
MAX_STRUCTURED_STEM_DEPTH = 1  # Only 1 level of question_stem container allowed in 0.1.15
NON_ANSWERABLE_TYPES = frozenset({"question_stem", "material"})
STRUCTURED_GRADED_TYPES = frozenset({"single_choice", "multiple_choice", "fill_blank", "short_answer"})
STRUCTURED_OWN_FIELDS = (
    "label",
    "full_score",
    "marking_points",
    "parent_key",
    "item_key",
    "material_keys",
    "material_item_ids",
)
STRUCTURED_FORBIDDEN = {
    "question_stem": (
        "options", "blanks", "instruction", "answer", "analysis",
        "full_score", "marking_points", "material_item_ids", "parent_id",
        "parent_key", "relationTags",
    ),
    "material": (
        "label", "options", "blanks", "instruction", "answer", "analysis",
        "full_score", "marking_points", "material_item_ids", "material_keys",
        "parent_key", "parent_id", "relationTags",
    ),
    "single_choice": ("blanks", "instruction", "marking_points", "material_item_ids", "parent_id"),
    "multiple_choice": ("blanks", "instruction", "marking_points", "material_item_ids", "parent_id"),
    "fill_blank": ("options", "answer", "marking_points", "material_item_ids", "parent_id"),
    "short_answer": ("options", "blanks", "instruction", "material_item_ids", "parent_id"),
}

GROUP_TYPES = frozenset({"group_listening", "group_reading", "group_writing"})
STIMULUS_GROUP_TYPES = frozenset({"group_listening", "group_reading"})

CJK_RE = re.compile(r"[\u3007\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF]")
LEADING_TITLE_NO_RE = re.compile(r"^(?:\*\*)?\d{1,3}\s*(?:[、．]|\.(?!\d)|\*\*)(?:\*\*)?\s*")


# ---------------------------------------------------------------------------
# 1. Portable Text Normalization (mirrors lib/portable-text.js)
# ---------------------------------------------------------------------------

def compact_portable_text(value, force_inline_latex: bool = True):
    """
    Normalize Portable Text in place (mirrors weixue-question 0.1.15 lib/portable-text.js):
    - latexFormula: enforce displayMode='inline' (when force_inline_latex=True),
      delete empty title/styles, fill source='ocr' when missing/empty or 'markdown'.
    - block: ensure style='normal' when missing/empty; drop empty markDefs=[].
    - span: drop empty marks=[].
    """
    if isinstance(value, list):
        for i in range(len(value)):
            value[i] = compact_portable_text(value[i], force_inline_latex=force_inline_latex)
        return value
    if not isinstance(value, dict):
        return value

    ntype = value.get("_type")
    if ntype == "latexFormula" and isinstance(value.get("latex"), str):
        if force_inline_latex:
            value["displayMode"] = "inline"
        title = value.get("title")
        if title is None or (isinstance(title, str) and not title.strip()):
            value.pop("title", None)
        styles = value.get("styles")
        if isinstance(styles, dict) and len(styles) == 0:
            value.pop("styles", None)
        src = value.get("source")
        if not isinstance(src, str) or not src.strip() or src == "markdown":
            value["source"] = "ocr"

    if ntype == "image":
        if value.get("caption"):
            value["caption"] = ""

    if ntype == "block":
        style = value.get("style")
        if not isinstance(style, str) or not style.strip():
            value["style"] = "normal"

    if isinstance(value.get("marks"), list) and len(value["marks"]) == 0:
        value.pop("marks", None)
    if isinstance(value.get("markDefs"), list) and len(value["markDefs"]) == 0:
        value.pop("markDefs", None)

    for k in list(value.keys()):
        if isinstance(value[k], (dict, list)):
            value[k] = compact_portable_text(value[k], force_inline_latex=force_inline_latex)
    return value


def find_bad_latex_display_modes(question) -> list:
    """Return all non-'inline' displayMode values on latexFormula nodes (LATEX_DISPLAY_MODE)."""
    bad = []

    def _walk(v):
        if isinstance(v, list):
            for x in v:
                _walk(x)
        elif isinstance(v, dict):
            nt = v.get("_type") or v.get("type")
            if nt == "latexFormula":
                mode = v.get("displayMode")
                if not isinstance(mode, str) or mode.strip().lower() != "inline":
                    bad.append(mode.strip() if isinstance(mode, str) and mode.strip() else "缺失")
            for cv in v.values():
                if isinstance(cv, (dict, list)):
                    _walk(cv)

    _walk(question)
    return bad


# ---------------------------------------------------------------------------
# 2. Portable Text Plain-Text & Table Helpers
# ---------------------------------------------------------------------------

def pt_to_plain(value) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "".join(pt_to_plain(x) for x in value)
    if not isinstance(value, dict):
        return ""
    if value.get("_type") == "latexFormula" or isinstance(value.get("latex"), str):
        return value.get("latex", "")
    if value.get("_type") == "questionSequence":
        return "‹题号›"
    if isinstance(value.get("text"), str):
        return value["text"]
    if isinstance(value.get("children"), list):
        return "".join(pt_to_plain(c) for c in value["children"])
    return ""


def pt_to_math_text(value) -> str:
    """Flatten Portable Text to string preserving `$latex$` so regexes can mask math."""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "".join(pt_to_math_text(x) for x in value)
    if not isinstance(value, dict):
        return ""
    if value.get("_type") == "latexFormula" or isinstance(value.get("latex"), str):
        return f"${value.get('latex', '')}$"
    if isinstance(value.get("text"), str):
        return value["text"]
    if isinstance(value.get("children"), list):
        return "".join(pt_to_math_text(c) for c in value["children"])
    return ""


def block_plain_text(block) -> str:
    if not isinstance(block, dict) or not isinstance(block.get("children"), list):
        return ""
    parts = []
    for c in block["children"]:
        if not isinstance(c, dict):
            continue
        if isinstance(c.get("text"), str):
            parts.append(c["text"])
        elif c.get("_type") == "questionSequence":
            parts.append("‹题号›")
        elif isinstance(c.get("latex"), str):
            parts.append(c["latex"])
    return "".join(parts)


def has_non_text_payload(value) -> bool:
    if isinstance(value, list):
        return any(has_non_text_payload(x) for x in value)
    if not isinstance(value, dict):
        return False
    if value.get("_type") in ("image", "table"):
        return True
    asset = value.get("asset")
    if isinstance(asset, dict) and len(asset) > 0:
        return True
    if isinstance(value.get("src"), str) and value["src"]:
        return True
    return has_non_text_payload(value.get("children")) or has_non_text_payload(value.get("content"))


def count_table_data_rows(value) -> int:
    """Count non-header data rows across all Portable Text table nodes."""
    rows = 0

    def _visit(node):
        nonlocal rows
        if isinstance(node, list):
            for x in node:
                _visit(x)
        elif isinstance(node, dict):
            if node.get("_type") == "table" and isinstance(node.get("rows"), list):
                for row in node["rows"]:
                    cells = row.get("cells") if isinstance(row, dict) else []
                    if not isinstance(cells, list):
                        cells = []
                    is_hdr = len(cells) > 0 and all(isinstance(c, dict) and c.get("type") == "header" for c in cells)
                    if not is_hdr:
                        rows += 1
                return
            for cv in node.values():
                if isinstance(cv, (dict, list)):
                    _visit(cv)

    _visit(value)
    return rows


# ---------------------------------------------------------------------------
# 3. Option Label Stripping (mirrors lib/option-label.js)
# ---------------------------------------------------------------------------

_OPT_BRACKETED_RE = re.compile(r"^[\s\uFEFF]*[\(\[（【]([A-Za-z])[\]\)）】][ \t\u00A0]*")
_OPT_BARE_RE = re.compile(
    r"""^[\s\uFEFF]*([A-Za-z])[ \t\u00A0]*(?:[、·]|[.．:：\)）](?=[ \t\u00A0]|$|[0-9"'“”‘’<（(\[【\u3400-\u9FFF\uF900-\uFAFF]))[ \t\u00A0]*"""
)


def _match_opt_label(text: str, expected_letter=None):
    m = _OPT_BRACKETED_RE.match(text) or _OPT_BARE_RE.match(text)
    if not m:
        return None
    found = m.group(1).upper()
    if expected_letter and found != str(expected_letter).upper():
        return None
    return (len(m.group(0)), found)


def _is_option_like(v) -> bool:
    if not isinstance(v, dict):
        return False
    if not any(k in v for k in ("text_json", "text", "search_text")):
        return False
    return any(k in v for k in ("is_right", "search_text", "letter"))


def _collect_option_arrays(value, out=None):
    if out is None:
        out = []
    if isinstance(value, list):
        for x in value:
            _collect_option_arrays(x, out)
        return out
    if not isinstance(value, dict):
        return out
    for k, v in value.items():
        if k in ("options", "shared_options") and isinstance(v, list):
            out.append((k, v))
        elif k == "answer" and isinstance(v, list) and v and all(_is_option_like(x) for x in v):
            out.append(("answer", v))
        elif isinstance(v, (dict, list)):
            _collect_option_arrays(v, out)
    return out


def _detect_opt_label(opt):
    if not isinstance(opt, dict):
        return None
    for f in ("text_json", "text", "search_text"):
        v = opt.get(f)
        if v is None:
            continue
        hit = _match_opt_label(pt_to_plain(v), None)
        if hit:
            return hit[1]
    return None


def _opt_strip_targets(kind: str, options: list):
    detected = [_detect_opt_label(o) for o in options]
    prev_letter = None
    prev_idx = -1
    cnt = 0
    ok = True
    for i, letter in enumerate(detected):
        if not letter:
            continue
        cnt += 1
        if prev_letter is not None and ord(letter) - ord(prev_letter) != i - prev_idx:
            ok = False
        prev_letter = letter
        prev_idx = i
    consecutive = ok and cnt >= 2

    targets = []
    for i, opt in enumerate(options):
        letter = detected[i]
        if not letter:
            targets.append(None)
            continue
        if kind == "answer":
            targets.append(letter)
            continue
        own = opt.get("letter") if isinstance(opt, dict) else None
        own = own.upper() if isinstance(own, str) and re.fullmatch(r"[A-Za-z]", own) else None
        expected = own or (chr(65 + i) if 0 <= i < 26 else None)
        if (expected and letter == expected) or consecutive:
            targets.append(letter)
        else:
            targets.append(None)
    return targets


def find_option_label_prefixes(question) -> list:
    hits = []
    for kind, options in _collect_option_arrays(question):
        for i, letter in enumerate(_opt_strip_targets(kind, options)):
            if letter:
                hits.append({"kind": kind, "index": i, "letter": letter})
    return hits


def _collect_spans_with_parent(value, out=None):
    if out is None:
        out = []
    if isinstance(value, list):
        for x in value:
            if isinstance(x, dict) and x.get("_type") == "span" and isinstance(x.get("text"), str):
                out.append((value, x))
            elif isinstance(x, (dict, list)):
                _collect_spans_with_parent(x, out)
    elif isinstance(value, dict):
        for v in value.values():
            if isinstance(v, (dict, list)):
                _collect_spans_with_parent(v, out)
    return out


def _strip_label_from_pt(value, letter: str) -> bool:
    if isinstance(value, str):
        hit = _match_opt_label(value, letter)
        if not hit or not value[hit[0]:].strip():
            return False
        return True
    spans = _collect_spans_with_parent(value)
    if not spans:
        return False
    head = "".join(node["text"] for _, node in spans)
    hit = _match_opt_label(head, letter)
    if not hit:
        return False
    if not head[hit[0]:].strip() and not pt_to_plain(value)[hit[0]:].strip() and not has_non_text_payload(value):
        return False
    rem = hit[0]
    for arr, node in spans:
        if rem <= 0:
            break
        t = node["text"]
        if len(t) <= rem:
            rem -= len(t)
            node["text"] = ""
        else:
            node["text"] = t[rem:]
            rem = 0
    return True


def normalize_option_labels(questions: list) -> dict:
    """Position-aware stripping of printed option prefixes (A., (B), C), D、) in place."""
    stripped = 0
    for q in questions or []:
        for kind, options in _collect_option_arrays(q):
            for opt, letter in zip(options, _opt_strip_targets(kind, options)):
                if not letter or not isinstance(opt, dict):
                    continue
                did = False
                seen_objs = set()
                for f in ("text", "text_json"):
                    val = opt.get(f)
                    if val is None:
                        continue
                    if isinstance(val, str):
                        hit = _match_opt_label(val, letter)
                        if hit and val[hit[0]:].strip():
                            opt[f] = val[hit[0]:]
                            did = True
                    elif isinstance(val, list):
                        if id(val) in seen_objs:
                            continue
                        seen_objs.add(id(val))
                        if _strip_label_from_pt(val, letter):
                            did = True
                if isinstance(opt.get("search_text"), str):
                    hit = _match_opt_label(opt["search_text"], letter)
                    if hit and opt["search_text"][hit[0]:].strip():
                        opt["search_text"] = opt["search_text"][hit[0]:]
                        did = True
                if did:
                    stripped += 1
    return {"stripped": stripped}


# ---------------------------------------------------------------------------
# 4. Fill-Blank Normalization Across All 3 Hosts (mirrors lib/fill-blank.js)
# ---------------------------------------------------------------------------

def _collect_normal_blanks(node, out: list, seen: set):
    if isinstance(node, list):
        for x in node:
            _collect_normal_blanks(x, out, seen)
        return
    if not isinstance(node, dict):
        return
    if node.get("_type") == "normalBlank":
        bid = str(node.get("id") or "").strip()
        if bid and bid not in seen:
            seen.add(bid)
            out.append({"id": bid, "node": node})
        return
    for v in node.values():
        if isinstance(v, (dict, list)):
            _collect_normal_blanks(v, out, seen)


def _clean_answers(raw_list) -> list:
    out = []
    seen = set()
    for a in raw_list or []:
        s = str(a).strip() if a is not None else ""
        if s and s not in seen:
            seen.add(s)
            out.append(s)
    return out


def _node_mirror_answers(node: dict) -> list:
    vals = []
    if isinstance(node.get("acceptedAnswers"), list):
        vals.extend(node["acceptedAnswers"])
    if isinstance(node.get("accepted_answers"), list):
        vals.extend(node["accepted_answers"])
    if node.get("answer") is not None:
        vals.append(node["answer"])
    return _clean_answers(vals)


def _read_blank_entries(item: dict) -> list:
    out = []
    for raw in item.get("blanks") or []:
        if not isinstance(raw, dict):
            continue
        key = str(raw.get("key") or raw.get("id") or "").strip()
        ans = []
        if isinstance(raw.get("accepted_answers"), list):
            ans.extend(raw["accepted_answers"])
        if raw.get("answer") is not None:
            ans.insert(0, raw["answer"])
        out.append({
            "key": key,
            "answers": _clean_answers(ans),
            "case_sensitive": raw.get("case_sensitive"),
        })
    return out


def _align_and_build_blanks(nodes: list, entries: list, stats: dict) -> list:
    node_ids = [n["id"] for n in nodes]
    node_id_set = set(node_ids)
    drafts = {}
    matched = []
    unmatched = []
    for e in entries:
        if e["key"] and e["key"] in node_id_set and e["key"] not in drafts:
            drafts[e["key"]] = e
            matched.append(e)
        else:
            unmatched.append(e)

    # Full rebind or fill missing keys sequentially
    missing_ids = [nid for nid in node_ids if nid not in drafts]
    for nid, e in zip(missing_ids, unmatched):
        drafts[nid] = {"key": nid, "answers": e["answers"], "case_sensitive": e.get("case_sensitive")}
        stats["rebound"] += 1
    if len(unmatched) > len(missing_ids):
        stats["dropped"] += len(unmatched) - len(missing_ids)

    # Lift mirror answers from normalBlank node when pool empty
    for n in nodes:
        nid = n["id"]
        cur = drafts.get(nid)
        if cur and cur["answers"]:
            continue
        mirror = _node_mirror_answers(n["node"])
        if mirror:
            drafts[nid] = {"key": nid, "answers": mirror, "case_sensitive": cur.get("case_sensitive") if cur else None}
            stats["lifted"] += 1

    result = []
    for idx, n in enumerate(nodes, start=1):
        nid = n["id"]
        d = drafts.get(nid)
        answers = d["answers"] if d else []
        if not answers:
            stats["missing"] += 1
        entry = {
            "key": nid,
            "name": f"填空 {idx}",
            "answer": answers[0] if answers else "",
            "accepted_answers": answers,
        }
        if d and isinstance(d.get("case_sensitive"), bool):
            entry["case_sensitive"] = d["case_sensitive"]
        result.append(entry)
        stats["blanks"] += 1
    return result


def normalize_fill_blank_questions(questions: list) -> dict:
    """Deterministic fill_blank normalization across standalone, reading, and structured hosts."""
    stats = {
        "questions": 0, "readingItems": 0, "structuredItems": 0,
        "blanks": 0, "movedStem": 0, "rebound": 0, "dropped": 0, "lifted": 0, "missing": 0,
    }
    for q in questions or []:
        if not isinstance(q, dict):
            continue
        qt = str(q.get("type") or "")
        ex = q.get("exercise") if isinstance(q.get("exercise"), dict) else {}
        items = [x for x in (ex.get("item_list") or []) if isinstance(x, dict)]

        if qt == "fill_blank" and items:
            item = items[0]
            stats["questions"] += 1
            nodes = []
            _collect_normal_blanks(q.get("content"), nodes, set())
            if not nodes:
                item_nodes = []
                _collect_normal_blanks(item.get("text"), item_nodes, set())
                if item_nodes:
                    q["content"] = item["text"]
                    item["text"] = []
                    nodes = item_nodes
                    stats["movedStem"] += 1
            if nodes:
                item["blanks"] = _align_and_build_blanks(nodes, _read_blank_entries(item), stats)
        elif qt == "reading":
            for item in items:
                if item.get("type_code") != "fill_blank":
                    continue
                stats["readingItems"] += 1
                item.pop("_blankAnswersMap", None)
                item.pop("_blankRecordIdMap", None)
                if isinstance(item.get("instruction"), list):
                    item["instruction"] = pt_to_plain(item["instruction"]).strip()
                elif isinstance(item.get("instruction_rich"), list) and not item.get("instruction"):
                    item["instruction"] = pt_to_plain(item["instruction_rich"]).strip()
                elif not isinstance(item.get("instruction"), str):
                    item["instruction"] = ""
                item.pop("instruction_rich", None)
                item["correlation"] = []
                nodes = []
                _collect_normal_blanks(item.get("text"), nodes, set())
                if nodes:
                    item["blanks"] = _align_and_build_blanks(nodes, _read_blank_entries(item), stats)
        elif qt == "structured":
            for item in items:
                if item.get("type_code") != "fill_blank":
                    continue
                stats["structuredItems"] += 1
                item.pop("_blankAnswersMap", None)
                item.pop("_blankRecordIdMap", None)
                if isinstance(item.get("instruction"), list):
                    val = pt_to_plain(item["instruction"]).strip()
                    if val:
                        item["instruction"] = val
                    else:
                        item.pop("instruction", None)
                elif isinstance(item.get("instruction_rich"), list) and not item.get("instruction"):
                    val = pt_to_plain(item["instruction_rich"]).strip()
                    if val:
                        item["instruction"] = val
                elif "instruction" in item and (not isinstance(item["instruction"], str) or not item["instruction"].strip()):
                    item.pop("instruction", None)
                item.pop("instruction_rich", None)
                nodes = []
                _collect_normal_blanks(item.get("text"), nodes, set())
                if nodes:
                    item["blanks"] = _align_and_build_blanks(nodes, _read_blank_entries(item), stats)
    return stats


# ---------------------------------------------------------------------------
# 5. Group Stimulus Dedupe & Lead Lift (mirrors lib/group-stimulus.js)
# ---------------------------------------------------------------------------

_GS_NUM = r"\d{1,4}"
_GS_CHUNK = rf"{_GS_NUM}(?:\s*(?:[-–—~～]|\band\b|/)\s*{_GS_NUM}|\s*(?:和|与|、|，|到|至)\s*{_GS_NUM})*"
_GS_RANGE_RES = [
    re.compile(rf"questions?\s*({_GS_CHUNK})", re.I),
    re.compile(rf"第\s*({_GS_CHUNK})\s*题"),
    re.compile(rf"(?:回答|根据|阅读)[^。\n]{{0,40}}?({_GS_CHUNK})\s*题"),
]
_GS_POINTS_RE = re.compile(r"refer|based on|following|below|下图|下文|以下|下列|材料|装置|图|表|passage|diagram|image|figure|table", re.I)
_GS_TASK_LEAD_RE = re.compile(r"^(?:阅读|根据|请看|查看|look at|read the following)", re.I)


def _pos_int(v):
    if isinstance(v, int) and not isinstance(v, bool) and v > 0:
        return v
    if isinstance(v, str) and re.fullmatch(r"\d{1,4}", v.strip()):
        n = int(v.strip())
        return n if n > 0 else None
    return None


def _is_pure_span_block(block) -> bool:
    if not isinstance(block, dict) or block.get("_type") != "block":
        return False
    ch = block.get("children")
    if not isinstance(ch, list) or not ch:
        return False
    return all(isinstance(c, dict) and c.get("_type") in ("span", "questionSequence") for c in ch)


def lead_instruction_of(block):
    if not _is_pure_span_block(block):
        return None
    text = re.sub(r"\s+", " ", block_plain_text(block)).strip()
    if not text or len(text) > 160:
        return None
    chunk = None
    for rx in _GS_RANGE_RES:
        m = rx.search(text)
        if m:
            chunk = m.group(1)
            break
    if not chunk:
        return None
    nums = [int(x) for x in re.findall(r"\d{1,4}", chunk) if int(x) > 0]
    if not nums:
        return None
    if not _GS_POINTS_RE.search(text) and not _GS_TASK_LEAD_RE.search(text):
        return None
    return {"text": text, "numbers": nums, "variant": "range" if len(nums) >= 2 else "single"}


def content_lead(question):
    content = question.get("content") if isinstance(question, dict) else None
    if not isinstance(content, list) or len(content) < 2:
        return None
    return lead_instruction_of(content[0])


def _strip_sig_keys(v):
    if isinstance(v, list):
        return [_strip_sig_keys(x) for x in v]
    if isinstance(v, dict):
        return {k: _strip_sig_keys(val) for k, val in v.items() if k not in ("_key", "styles")}
    return v


def material_signature(val) -> str:
    if isinstance(val, str):
        s = re.sub(r"\s+", " ", val).strip()
        return f"text:{s}" if s else ""
    if not isinstance(val, list) or not val:
        return ""
    parts = []
    for node in val:
        if isinstance(node, dict) and node.get("_type") == "image":
            parts.append(f"image:{node.get('src') or node.get('url') or ''}")
        elif isinstance(node, dict) and node.get("_type") == "block":
            bt = re.sub(r"\s+", " ", block_plain_text(node)).strip()
            parts.append(f"block:{bt}")
        else:
            parts.append(f"node:{json.dumps(_strip_sig_keys(node), ensure_ascii=False, sort_keys=True)}")
    return "§".join(parts)


def duplicate_material_groups(question) -> list:
    if not isinstance(question, dict):
        return []
    ex = question.get("exercise") if isinstance(question.get("exercise"), dict) else {}
    groups = ex.get("groups") if isinstance(ex.get("groups"), list) else []
    content = question.get("content") if isinstance(question.get("content"), list) else []
    if not groups or not content:
        return []
    sig_full = material_signature(content)
    sig_nolead = material_signature(content[1:]) if lead_instruction_of(content[0]) else sig_full
    out = []
    for idx, g in enumerate(groups):
        if not isinstance(g, dict) or g.get("group_type_code") == "labelling_group":
            continue
        items = g.get("item_list") if isinstance(g.get("item_list"), list) else []
        if any(isinstance((it.get("attribute") or {}).get("markers"), dict) and ((it.get("attribute") or {}).get("markers") or {}).get("group_material") for it in items if isinstance(it, dict)):
            continue
        mat = g.get("material_content_json") if isinstance(g.get("material_content_json"), list) and g.get("material_content_json") else (g.get("material_content") if isinstance(g.get("material_content"), str) else [])
        if not mat:
            continue
        sig = material_signature(mat)
        if not sig:
            continue
        mat_nolead = material_signature(mat[1:]) if isinstance(mat, list) and lead_instruction_of(mat[0]) else sig
        if sig in (sig_full, sig_nolead) or mat_nolead in (sig_full, sig_nolead):
            out.append(idx)
    return out


def _to_instruction_block(block: dict, variant: str) -> dict:
    chunk_re = re.compile(rf"({_GS_CHUNK})", re.I)
    zh_re = re.compile(rf"第\s*({_GS_CHUNK})\s*题")
    new_children = []
    for child in block.get("children") or []:
        if not isinstance(child, dict) or not isinstance(child.get("text"), str):
            new_children.append(child)
            continue
        txt = child["text"]
        m = zh_re.search(txt) or chunk_re.search(txt)
        if not m:
            new_children.append(child)
            continue
        chunk_txt = m.group(1)
        cstart = m.start() + m.group(0).index(chunk_txt)
        pre = txt[:cstart]
        post = txt[cstart + len(chunk_txt):]
        if pre:
            new_children.append({**child, "text": pre})
        new_children.append({"_type": "questionSequence", "variant": variant})
        if post:
            new_children.append({**child, "text": post})
    return {**block, "children": new_children}


def normalize_group_stimulus(questions: list) -> dict:
    stats = {"moved": 0, "movedToTop": 0, "movedToGroup": 0, "deduped": 0}
    for q in questions or []:
        if not isinstance(q, dict) or str(q.get("type") or "") not in STIMULUS_GROUP_TYPES:
            continue
        ex = q.get("exercise") if isinstance(q.get("exercise"), dict) else {}
        groups = [g for g in (ex.get("groups") or []) if isinstance(g, dict)]
        for idx in duplicate_material_groups(q):
            g = ex["groups"][idx]
            g["material_content"] = ""
            g["material_content_json"] = []
            stats["deduped"] += 1

        lead = content_lead(q)
        if not lead:
            continue
        lo, hi = min(lead["numbers"]), max(lead["numbers"])

        def _grange(g):
            s, e = _pos_int(g.get("source_start_no")), _pos_int(g.get("source_end_no"))
            return (s, e) if s is not None and e is not None and e >= s else None

        attr = q.get("attribute") if isinstance(q.get("attribute"), dict) else {}
        sqr = attr.get("source_question_range") if isinstance(attr.get("source_question_range"), dict) else {}
        ts, te = _pos_int(sqr.get("question_start")), _pos_int(sqr.get("question_end"))
        if ts is not None and te is not None and te >= ts:
            top_r = (ts, te)
        else:
            grs = [_grange(g) for g in groups if _grange(g)]
            top_r = (min(r[0] for r in grs), max(r[1] for r in grs)) if grs else None

        same = lambda r: r is not None and r[0] == lo and r[1] == hi
        within = lambda r: r is not None and lo >= r[0] and hi <= r[1]

        target = None
        if same(top_r):
            target = "top"
        else:
            gidx = next((i for i, g in enumerate(groups) if same(_grange(g))), -1)
            if gidx >= 0:
                target = gidx
            elif len(groups) == 1 and (within(top_r) or within(_grange(groups[0])) or top_r is None):
                target = "top"
        if target is None:
            continue

        ordered = [target]
        if isinstance(target, int) and len(groups) == 1 and same(top_r):
            ordered.append("top")
        if target == "top" and len(groups) == 1 and same(_grange(groups[0])):
            ordered.append(0)

        for dest in ordered:
            rec = q if dest == "top" else groups[dest]
            instr_txt = rec.get("instruction_text") if isinstance(rec.get("instruction_text"), str) else ""
            instr_js = rec.get("instruction_json") if isinstance(rec.get("instruction_json"), list) else []
            if instr_txt.strip() or instr_js:
                continue
            blk = q["content"].pop(0)
            rec["instruction_text"] = lead["text"]
            rec["instruction_json"] = [_to_instruction_block(blk, lead["variant"])]
            stats["moved"] += 1
            if dest == "top":
                stats["movedToTop"] += 1
            else:
                stats["movedToGroup"] += 1
            break
    return stats


# ---------------------------------------------------------------------------
# 6. Bilingual Title Split (mirrors lib/business-title.js) & IELTS Range
# ---------------------------------------------------------------------------

def split_bilingual_title(raw: str) -> tuple:
    stripped = LEADING_TITLE_NO_RE.sub("", str(raw or "").strip()).strip()
    if not stripped:
        return ("", "")
    if not CJK_RE.search(stripped):
        return ("", stripped)
    last_cjk = -1
    for i in range(len(stripped) - 1, -1, -1):
        if CJK_RE.match(stripped[i]):
            last_cjk = i
            break
    cut = len(stripped)
    m = re.search(r"[A-Za-z]", stripped[last_cjk + 1:])
    if m:
        cut = last_cjk + 1 + m.start()
    biz = stripped[:cut].strip()
    rest = stripped[cut:].strip()
    if rest:
        return (biz, rest)
    return (biz or stripped, stripped)


def normalize_business_titles(questions: list) -> dict:
    stats = {"split": 0, "trusted": 0, "omitted": 0}
    for q in questions or []:
        if not isinstance(q, dict) or not isinstance(q.get("material_title"), str):
            continue
        mat = q["material_title"]
        existing = str(q.get("businessTitle") or "").strip()
        if existing and not CJK_RE.search(mat):
            q["businessTitle"] = existing
            stats["trusted"] += 1
            continue
        ex = q.get("exercise") if isinstance(q.get("exercise"), dict) else {}
        full = mat.strip() or str(ex.get("title") or "").strip() or existing
        if not CJK_RE.search(full):
            q.pop("businessTitle", None)
            stats["omitted"] += 1
            continue
        biz, eng = split_bilingual_title(full)
        q["businessTitle"] = biz
        q["material_title"] = eng
        if isinstance(ex, dict) and not str(ex.get("title") or "").strip():
            ex["title"] = full
        stats["split"] += 1
    return stats


def has_source_question_range(question: dict) -> bool:
    attr = question.get("attribute") if isinstance(question, dict) else None
    if not isinstance(attr, dict):
        return False
    r = attr.get("source_question_range")
    if not isinstance(r, dict):
        return False
    s = _pos_int(r.get("question_start"))
    e = _pos_int(r.get("question_end"))
    sn = _pos_int(r.get("section_number"))
    sname = str(r.get("section_name") or "").strip().lower()
    return s is not None and e is not None and sn is not None and sname in ("task", "part") and e >= s


# ---------------------------------------------------------------------------
# 7. Short-Answer Content Sub-Question Lift (mirrors lib/short-answer-split.js)
# ---------------------------------------------------------------------------

_MASK_MATH_RE = re.compile(r"\$\$[\s\S]+?\$\$|\$[^$\n]+?\$")
_SA_MARK_STRICT_RE = re.compile(
    r"(?:^|(?<=[\s\u3000]))(?:[（(]\s*(?P<inner>[a-zA-Z]|\d{1,2}|[ivxlcdmIVXLCDM]{1,6}|[一二三四五六七八九十]{1,3})\s*[）)]|(?P<circled>[①-⑳]))"
)
_SA_MARK_LOOSE_RE = re.compile(
    r"(?<![\w$])(?:[（(]\s*(?P<inner>[a-zA-Z]|\d{1,2}|[ivxlcdmIVXLCDM]{1,6}|[一二三四五六七八九十]{1,3})\s*[）)]|(?P<circled>[①-⑳]))"
)
_ROMAN_VAL = {
    "i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6, "vii": 7, "viii": 8,
    "ix": 9, "x": 10, "xi": 11, "xii": 12, "xiii": 13, "xiv": 14, "xv": 15,
}
_CN_DIGITS = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}


def _label_index(raw: str):
    v = raw.strip()
    if re.fullmatch(r"\d{1,2}", v):
        return (int(v), "digit")
    if re.fullmatch(r"[a-zA-Z]", v):
        return (ord(v.lower()) - 96, "alpha")
    if v.lower() in _ROMAN_VAL:
        return (_ROMAN_VAL[v.lower()], "roman")
    if v == "十":
        return (10, "cn")
    m = re.fullmatch(r"([一二三四五六七八九])?十([一二三四五六七八九])?", v)
    if m:
        return ((_CN_DIGITS[m.group(1)] if m.group(1) else 1) * 10 + (_CN_DIGITS[m.group(2)] if m.group(2) else 0), "cn")
    if len(v) == 1 and v in _CN_DIGITS:
        return (_CN_DIGITS[v], "cn")
    return None


def _mask_math(text: str) -> str:
    return _MASK_MATH_RE.sub(lambda m: "\x00" * len(m.group(0)), text)


def _scan_sa_marks(text: str, strict: bool = True) -> list:
    masked = _mask_math(text)
    rx = _SA_MARK_STRICT_RE if strict else _SA_MARK_LOOSE_RE
    marks = []
    for m in rx.finditer(masked):
        c = m.group("circled")
        if c:
            idx = ord(c) - ord("①") + 1
            if 1 <= idx <= 20:
                marks.append({"key": c, "index": idx, "family": "circled", "from": m.start(), "to": m.end()})
        else:
            info = _label_index(m.group("inner") or "")
            if info:
                marks.append({"key": f"({m.group('inner')})", "index": info[0], "family": info[1], "from": m.start(), "to": m.end()})
    return marks


def _find_content_sub_run(text: str) -> list:
    def _runs(marks):
        runs = []
        for mk in marks:
            if runs and runs[-1][-1]["family"] == mk["family"] and mk["index"] == runs[-1][-1]["index"] + 1:
                runs[-1].append(mk)
            else:
                runs.append([mk])
        return runs

    for strict in (True, False):
        runs = [r for r in _runs(_scan_sa_marks(text, strict=strict)) if len(r) >= 2]
        if runs:
            with_pieces = [
                r for r in runs
                if all(text[r[i]["to"]: (r[i + 1]["from"] if i + 1 < len(r) else len(text))].strip() for i in range(len(r)))
            ]
            pool = with_pieces or runs
            return pool[-1]
    return []


def lift_short_answer_content_sub_questions(question: dict, text_to_pt_fn=None) -> bool:
    """
    If a short_answer question has shared material in content followed by an increasing
    sub-question run ((a)(b)...) while item_list texts are empty, lift each sub-question
    body into its corresponding item_list[i].text (stripping the label) and leave only
    the shared material in content.
    """
    if not isinstance(question, dict) or question.get("type") != "short_answer":
        return False
    content = question.get("content")
    ex = question.get("exercise")
    if not isinstance(content, list) or not content or not isinstance(ex, dict):
        return False
    items = ex.get("item_list")
    if not isinstance(items, list) or not items:
        return False
    # Only fire when all items currently have empty text
    if not all(not pt_to_plain(it.get("text")).strip() and not has_non_text_payload(it.get("text")) for it in items if isinstance(it, dict)):
        return False

    # Flatten block texts with newlines to locate the sub-part run
    full_lines = []
    block_offsets = []
    cursor = 0
    for b in content:
        bt = pt_to_math_text(b) if isinstance(b, dict) and b.get("_type") == "block" else ""
        block_offsets.append((cursor, cursor + len(bt), b))
        full_lines.append(bt)
        cursor += len(bt) + 1
    full_text = "\n".join(full_lines)
    run = _find_content_sub_run(full_text)
    if not run or len(run) != len(items):
        return False
    # Must have shared material (text or image/table) BEFORE the first sub-part label
    prefix_text = full_text[:run[0]["from"]].strip()
    prefix_has_media = any(has_non_text_payload(b) for s, e, b in block_offsets if e <= run[0]["from"])
    if not prefix_text and not prefix_has_media:
        return False  # Genuine 形态 B (labels at very start of content) — keep intact

    if text_to_pt_fn is None:
        return False

    # Keep shared blocks before first mark (plus trimmed prefix of split block)
    new_content = []
    for s, e, b in block_offsets:
        if e <= run[0]["from"]:
            new_content.append(b)
        elif s < run[0]["from"] < e:
            pre = full_text[s:run[0]["from"]].strip()
            if pre:
                new_content.extend(text_to_pt_fn(pre, f"{question.get('id', 'sa')}_shared"))
            break

    for i, mk in enumerate(run):
        end = run[i + 1]["from"] if i + 1 < len(run) else len(full_text)
        body = full_text[mk["to"]:end].strip()
        items[i]["text"] = text_to_pt_fn(body, f"{question.get('id', 'sa')}_lift{i + 1}")
        items[i]["plain_text"] = pt_to_plain(items[i]["text"]).strip()
        items[i]["search_text"] = items[i]["plain_text"]
    question["content"] = new_content
    return True


# ---------------------------------------------------------------------------
# 8. Audit & Diagnostic Helpers (mirrors lib/structure.js & lib/reconcile.js)
# ---------------------------------------------------------------------------

_SUBPART_LABEL_RE = re.compile(r"[（(]\s*([a-h]|[ivx]{1,4}|\d{1,2})\s*[)）]")
_CIRCLED_RE = re.compile(r"[①②③④⑤⑥⑦⑧⑨⑩]")
_LABEL_GLUED_RE = re.compile(r"[A-Za-z0-9_}\]\\$]")


def count_sub_parts(text: str) -> dict:
    """Nesting-aware leaf counter for printed sub-question markers (a)(i)(1), ①②."""
    raw = str(text or "")
    candidates = []
    for m in _SUBPART_LABEL_RE.finditer(raw):
        prev = raw[m.start() - 1] if m.start() > 0 else ""
        if prev and _LABEL_GLUED_RE.match(prev):
            continue
        tok = m.group(1)
        if re.fullmatch(r"[a-h]", tok):
            kind, val = "letter", ord(tok) - 96
        elif re.fullmatch(r"\d{1,2}", tok):
            kind, val = "digit", int(tok)
        elif tok in _ROMAN_VAL:
            kind, val = "roman", _ROMAN_VAL[tok]
        else:
            continue
        candidates.append({"raw": re.sub(r"\s+", "", m.group(0)), "kind": kind, "value": val, "index": m.start()})

    circled = list(dict.fromkeys(m.group(0) for m in _CIRCLED_RE.finditer(raw)))
    kinds = {c["kind"] for c in candidates}
    levels = {}
    if "letter" in kinds:
        levels["letter"] = 1
        if "roman" in kinds:
            levels["roman"] = 2
        if "digit" in kinds:
            levels["digit"] = 3 if "roman" in kinds else 2
    elif "roman" in kinds:
        levels["roman"] = 1
        if "digit" in kinds:
            levels["digit"] = 2
    elif "digit" in kinds:
        levels["digit"] = 1

    hierarchical = len(levels) > 1 and max(levels.values()) > 1
    root = {"level": 0, "seen": {}, "next": {}}
    stack = [root]
    labels = []
    leaf_count = 0
    for c in candidates:
        lvl = levels.get(c["kind"])
        if not lvl or lvl - 1 >= len(stack):
            continue
        parent = stack[lvl - 1]
        seen = parent["seen"].setdefault(lvl, set())
        if c["raw"] in seen:
            continue
        expected = parent["next"].get(lvl, 1)
        if c["value"] != expected:
            continue
        seen.add(c["raw"])
        parent["next"][lvl] = c["value"] + 1
        if len(seen) == 1 and parent is not root:
            leaf_count -= 1
        node = {"level": lvl, "seen": {}, "next": {}}
        del stack[lvl:]
        stack.append(node)
        leaf_count += 1
        labels.append(c["raw"])

    return {
        "labels": labels,
        "circled": circled,
        "count": leaf_count + len(circled),
        "hierarchical": hierarchical,
    }


# Score annotation patterns (contract/question/types/*.md)
_SCORE_TAIL_RE = re.compile(
    r"(?:[\(\[（【]\s*(?:Total(?:\s+for\s+Question\s+\d+)?\s*[:=]\s*)?\d+(?:\.\d+)?\s*(?:marks?|分)\s*[\)\]）】]"
    r"|[（(]\s*本题\s*\d+(?:\.\d+)?\s*分\s*[)）]"
    r"|(?<=[\.\?\!。？！\s])\d+(?:\.\d+)?\s*marks?\s*$)",
    re.I,
)
_SCORE_PROSE_PROTECT_RE = re.compile(r"(?:scores?|worth|earns?|deducts?|loses?|awarded|gets?|receives?)\s+\d+(?:\.\d+)?\s*marks?", re.I)


def strip_score_annotations(text: str) -> str:
    """Strip printed trailing score annotations like `(2 marks)`, `[3 marks]`, `(Total: 6 marks)`, `(2 分)`."""
    if not text:
        return text
    out_lines = []
    for ln in text.split("\n"):
        if _SCORE_PROSE_PROTECT_RE.search(ln):
            out_lines.append(ln)
            continue
        cleaned = _SCORE_TAIL_RE.sub("", ln)
        cleaned = re.sub(r"[ \t]{2,}", " ", cleaned).strip()
        if cleaned or not ln.strip():
            out_lines.append(cleaned)
    return "\n".join(out_lines).strip()


def find_score_annotations(text: str) -> list:
    hits = []
    for ln in (text or "").split("\n"):
        if _SCORE_PROSE_PROTECT_RE.search(ln):
            continue
        for m in _SCORE_TAIL_RE.finditer(ln):
            hits.append(m.group(0))
    return hits


# Flattened stem numbered-list detector (STEM_LIST_FLATTENED)
_STEM_SEQ_PATTERNS = [
    ("paren_num", re.compile(r"(?:^|(?<=[\s。；;:：]))[（(](\d{1,2})[)）]\s*\S")),
    ("roman_dot", re.compile(r"(?:^|(?<=[\s。；;:：]))(I{1,3}|IV|V)\.\s+\S")),
    ("circled", re.compile(r"([①②③④⑤⑥⑦⑧⑨⑩])\s*\S")),
]
_INLINE_REF_RE = re.compile(r"(?:[（(]\d[)）]\s*(?:and|or|&|及|和|与|、|,)\s*[（(]\d[)）]|I{1,3}\s*(?:and|or|&|及|和|与|、|,)\s*I{1,3})", re.I)


def find_flattened_stem_lists(question: dict) -> list:
    """Detect sequential list items squashed into a single span inside stem fields (STEM_LIST_FLATTENED)."""
    hits = []

    def _check_blocks(blocks, loc):
        if not isinstance(blocks, list):
            return
        for b in blocks:
            if not isinstance(b, dict) or b.get("_type") != "block":
                continue
            for c in b.get("children") or []:
                if not isinstance(c, dict) or c.get("_type") != "span":
                    continue
                t = c.get("text") or ""
                if len(t) < 12 or _INLINE_REF_RE.search(t):
                    continue
                for kind, rx in _STEM_SEQ_PATTERNS:
                    ms = list(rx.finditer(t))
                    if len(ms) >= 2 and ms[1].start() > 0:
                        # Confirm strictly increasing sequence starting at 1 or consecutive
                        vals = []
                        for m in ms:
                            g = m.group(1)
                            if kind == "paren_num":
                                vals.append(int(g))
                            elif kind == "circled":
                                vals.append(ord(g) - ord("①") + 1)
                            else:
                                vals.append({"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5}.get(g, -1))
                        if any(vals[i + 1] == vals[i] + 1 for i in range(len(vals) - 1)):
                            hits.append((loc, t[:80]))
                            break

    _check_blocks(question.get("content"), "content")
    _check_blocks(question.get("instruction_json"), "instruction")
    ex = question.get("exercise") or {}
    for idx, sq in enumerate(ex.get("item_list") or []):
        if isinstance(sq, dict):
            _check_blocks(sq.get("text"), f"sq[{idx}].text")
    return hits


def find_flattened_formula_blocks(question: dict) -> list:
    """Detect suspicious multi-line derivations flattened into inline latexFormula chains in analysis."""
    hits = []
    ex = question.get("exercise") or {}
    for idx, sq in enumerate(ex.get("item_list") or []):
        if not isinstance(sq, dict):
            continue
        for b in sq.get("analysis") or []:
            if not isinstance(b, dict) or b.get("_type") != "block":
                continue
            ch = b.get("children") or []
            # Pattern: 3+ latexFormula nodes in one block with '=' and only whitespace/punctuation between them
            ltx_eq = [
                c for c in ch
                if isinstance(c, dict) and c.get("_type") == "latexFormula"
                and "=" in (c.get("latex") or "") and "\\begin{" not in (c.get("latex") or "")
            ]
            if len(ltx_eq) >= 3:
                non_ws_spans = [
                    c.get("text", "").strip()
                    for c in ch
                    if isinstance(c, dict) and c.get("_type") == "span" and c.get("text", "").strip()
                ]
                if not non_ws_spans:
                    hits.append((f"sq[{idx}].analysis", " | ".join(c.get("latex", "")[:25] for c in ltx_eq[:3])))
    return hits


def find_language_mismatches(question: dict) -> list:
    """
    Detect Chinese analysis or Chinese parenthetical translations inside an English-source question
    (LANGUAGE_MISMATCH). Skips bilingual/Chinese-source items and `【分: 1M】` tokens.
    """
    meta = question.get("_meta") or {}
    if meta.get("allow_bilingual") or meta.get("lang") in ("zh", "cn", "bilingual"):
        return []
    ex = question.get("exercise") or {}
    il = ex.get("item_list") or []
    stem_txt = pt_to_plain(question.get("content")) + " " + " ".join(pt_to_plain(s.get("text")) for s in il if isinstance(s, dict))
    # Only enforce on predominantly English stems (enough Latin letters, zero CJK in stem)
    latin_cnt = len(re.findall(r"[A-Za-z]", stem_txt))
    cjk_stem = len(CJK_RE.findall(stem_txt))
    if latin_cnt < 15 or cjk_stem > 0:
        return []

    hits = []
    for idx, sq in enumerate(il):
        if not isinstance(sq, dict):
            continue
        for field in ("answer", "analysis"):
            val = sq.get(field)
            if not isinstance(val, list):
                continue
            txt = pt_to_plain(val)
            # Strip allowed marking scheme tokens 【分: ...】
            cleaned = re.sub(r"【分\s*[:：][^】]*】", "", txt)
            cjk = CJK_RE.findall(cleaned)
            if len(cjk) >= 2:
                hits.append((f"sq[{idx}].{field}", cleaned.strip()[:70]))
    return hits


def find_question_no_in_stem(question: dict) -> list:
    """Detect printed question number repeated at the start of stem when matching _meta.qnum (QUESTION_NO_IN_STEM)."""
    meta = question.get("_meta") or {}
    qnum = meta.get("qnum")
    if not isinstance(qnum, int) or qnum <= 0 or meta.get("allow_qnum_in_stem"):
        return []
    ex = question.get("exercise") or {}
    il = ex.get("item_list") or []
    first_blocks = question.get("content") if question.get("content") else (il[0].get("text") if il and isinstance(il[0], dict) else [])
    if not isinstance(first_blocks, list) or not first_blocks:
        return []
    first_txt = block_plain_text(first_blocks[0]).strip()
    if not first_txt:
        return []
    # Match `1. `, `Q1 `, `Q1. `, `(1) ` only when number equals qnum (never match `(a)` or internal list `(1)...(2)`)
    m = re.match(rf"^(?:Q\s*{qnum}\s*[\.．:：]?\s+|{qnum}\s*[\.．、]\s+)", first_txt)
    if m:
        return [first_txt[:60]]
    return []


# ---------------------------------------------------------------------------
# 9. Unlimited-Depth Source Path & Provenance (source.path / loc / answerLoc)
# ---------------------------------------------------------------------------

def normalize_source_path(meta: dict, fallback_chapter: str = "") -> list:
    """Return unlimited-depth chapter path array (single source of truth in 0.1.15)."""
    if not isinstance(meta, dict):
        return []
    sp = meta.get("source_path")
    if isinstance(sp, list) and sp:
        return [str(x).strip() for x in sp if str(x).strip()]
    path = []
    ch = str(meta.get("chapter_name") or fallback_chapter or "").strip()
    sec = str(meta.get("section_name") or meta.get("node_name") or "").strip()
    if ch:
        path.append(ch)
    if sec and (not path or sec != path[-1]):
        path.append(sec)
    return path


def build_source_provenance(meta: dict, doc_id: str = "", answer_doc_id: str = "") -> dict:
    """Build 0.1.15 `source` object (`path`, `bookPage`, `questionNo`, `loc`, `answerLoc`)."""
    path = normalize_source_path(meta)
    page = meta.get("page")
    qnum = meta.get("qnum")
    src = {
        "path": path,
        "bookPage": str(meta.get("book_page") or page or ""),
        "questionNo": str(meta.get("question_no") or qnum or ""),
    }
    if page:
        loc = {
            "docId": meta.get("doc_id") or doc_id or "paper-local",
            "pages": meta.get("pages") if isinstance(meta.get("pages"), list) and meta.get("pages") else [int(page)],
        }
        if meta.get("line_range"):
            loc["lineRange"] = str(meta["line_range"])
        if meta.get("lead_range"):
            loc["lead"] = str(meta["lead_range"])
        src["loc"] = loc
    else:
        src["loc"] = None

    ans_page = meta.get("answer_page") or meta.get("analysis_page")
    ans_kind = meta.get("answer_kind")
    if ans_page or ans_kind == "derived":
        kind = ans_kind or ("booklet" if answer_doc_id else "appendix")
        aloc = {
            "docId": meta.get("answer_doc_id") or answer_doc_id or src.get("loc", {}).get("docId") if isinstance(src.get("loc"), dict) else "answer-local",
            "pages": [int(ans_page)] if ans_page else [],
            "kind": kind,
        }
        if meta.get("answer_line_range"):
            aloc["lineRange"] = str(meta["answer_line_range"])
        if qnum is not None:
            aloc["number"] = str(qnum)
        src["answerLoc"] = aloc
    return src


# ---------------------------------------------------------------------------
# 10. Derived-Answers Ledger & Workspace State Fingerprint (CHECKS_REQUIRED)
# ---------------------------------------------------------------------------

def load_derived_answers(ws_dir: str) -> list:
    p = os.path.join(ws_dir, "derived-answers.json")
    if not os.path.exists(p):
        return []
    try:
        with open(p, "r", encoding="utf-8") as f:
            raw = json.load(f)
        entries = raw.get("entries", []) if isinstance(raw, dict) else (raw if isinstance(raw, list) else [])
        return [e for e in entries if isinstance(e, dict)]
    except Exception:
        return []


def validate_derived_answers(ws_dir: str, items: list) -> dict:
    """
    Validate `derived-answers.json` (0.1.15 SKILL §3):
    - DERIVED_INVALID (warn): missing locator/item/basis or duplicate entry
    - DERIVED_ORPHAN (warn): points to non-existent question or sub-question index
    - DERIVED_NOT_APPLIED (hard): registered as derived, but sub-question answer is still empty
    """
    entries = load_derived_answers(ws_dir)
    out = {"invalid": [], "orphan": [], "not_applied": [], "count": len(entries)}
    if not entries:
        return out
    by_id = {str(it.get("id")): it for it in items}
    by_sec_num = {}
    for it in items:
        m = it.get("_meta") or {}
        for sk in (m.get("section_key"), m.get("section_name"), m.get("node_name")):
            if sk and m.get("qnum") is not None:
                by_sec_num.setdefault((str(sk), str(m["qnum"])), it)

    seen_keys = set()
    for idx, e in enumerate(entries):
        slot = str(e.get("slot") or e.get("local_id") or "").strip()
        sec = str(e.get("section") or "").strip()
        num = str(e.get("number") or "").strip()
        item_no = e.get("item")
        basis = str(e.get("basis") or "").strip()
        if (not slot and not (sec and num)) or not isinstance(item_no, int) or item_no < 1 or not basis:
            out["invalid"].append((idx, f"missing slot/(section+number), item>=1, or basis: {e}"))
            continue
        k = (slot or f"{sec}|{num}", item_no)
        if k in seen_keys:
            out["invalid"].append((idx, f"duplicate derived-answer entry {k}"))
            continue
        seen_keys.add(k)

        q = by_id.get(slot) if slot else by_sec_num.get((sec, num))
        if not q:
            out["orphan"].append((idx, f"target question not found: {k}"))
            continue
        il = (q.get("exercise") or {}).get("item_list") or []
        if item_no > len(il):
            out["orphan"].append((idx, f"item={item_no} out of range (len={len(il)}) on {q.get('id')}"))
            continue
        sq = il[item_no - 1]
        tc = sq.get("type_code", "")
        has_ans = False
        if tc in ("single_choice", "multiple_choice"):
            has_ans = any(o.get("is_right") for o in (sq.get("options") or []) if isinstance(o, dict))
        elif tc == "fill_blank":
            has_ans = any(str(b.get("answer") or "").strip() for b in (sq.get("blanks") or []) if isinstance(b, dict))
        else:
            has_ans = bool(pt_to_plain(sq.get("answer")).strip() or has_non_text_payload(sq.get("answer")))
        if not has_ans:
            out["not_applied"].append((q.get("id"), item_no, basis))
    return out


def compute_workspace_fingerprint(ws_dir: str) -> str:
    """Compute 16-char SHA-256 fingerprint of deliverable & ledger files (mirrors checks.json)."""
    ws_abs = ws_dir if os.path.isabs(ws_dir) else os.path.join(ROOT, ws_dir)
    h = hashlib.sha256()
    tracked = [
        "full_book_items.json",
        "full_book_mcp_import.json",
        "derived-answers.json",
        "decisions.jsonl",
    ]
    for name in tracked:
        p = os.path.join(ws_abs, name)
        if os.path.isfile(p):
            h.update(name.encode("utf-8"))
            h.update(b"\0")
            with open(p, "rb") as f:
                h.update(f.read())
            h.update(b"\0")
    return h.hexdigest()[:16]


def write_checks_and_problems(ws_dir: str, problems: list, summary: dict) -> tuple:
    """Atomically write `problems.json` and `checks.json` into workspace root."""
    ws_abs = ws_dir if os.path.isabs(ws_dir) else os.path.join(ROOT, ws_dir)
    fp = compute_workspace_fingerprint(ws_abs)
    now = datetime.now(timezone.utc).isoformat()
    hard_cnt = sum(1 for p in problems if p.get("level") == "hard")
    warn_cnt = sum(1 for p in problems if p.get("level") != "hard")

    problems_path = os.path.join(ws_abs, "problems.json")
    checks_path = os.path.join(ws_abs, "checks.json")

    with open(problems_path, "w", encoding="utf-8") as f:
        json.dump(
            {"version": 1, "generatedAt": now, "fingerprint": fp, "hardCount": hard_cnt, "warnCount": warn_cnt, "problems": problems},
            f, ensure_ascii=False, indent=2,
        )
    with open(checks_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "version": 1,
                "generatedAt": now,
                "fingerprint": fp,
                "hardCount": hard_cnt,
                "warnCount": warn_cnt,
                "passed": hard_cnt == 0,
                "summary": summary,
            },
            f, ensure_ascii=False, indent=2,
        )
    return checks_path, problems_path


def verify_fresh_checks(ws_dir: str) -> dict:
    """Verify checks.json matches current workspace fingerprint and has zero hard problems."""
    ws_abs = ws_dir if os.path.isabs(ws_dir) else os.path.join(ROOT, ws_dir)
    checks_path = os.path.join(ws_abs, "checks.json")
    current_fp = compute_workspace_fingerprint(ws_abs)
    if not os.path.isfile(checks_path):
        return {"ok": False, "code": "CHECKS_REQUIRED", "message": f"缺少 checks.json (当前指纹 {current_fp}); 请先运行 scripts/audit_dataset.py"}
    with open(checks_path, "r", encoding="utf-8") as f:
        checks = json.load(f)
    stored_fp = checks.get("fingerprint")
    if stored_fp != current_fp:
        return {
            "ok": False,
            "code": "CHECKS_REQUIRED",
            "message": f"自上次审计 (checks.json 指纹 {stored_fp}) 后输入已变化 (当前指纹 {current_fp}); 请先重跑 scripts/audit_dataset.py",
        }
    hard_cnt = int(checks.get("hardCount") or 0)
    if hard_cnt > 0 or not checks.get("passed", False):
        return {
            "ok": False,
            "code": "HARD_PROBLEMS",
            "message": f"存在 {hard_cnt} 条硬问题未清零 (见 problems.json); 修复并重跑 audit_dataset.py 后才可同步",
        }
    return {"ok": True, "fingerprint": current_fp, "checks": checks}


def apply_all_0115_normalizers(questions: list, q_type: str = "common", text_to_pt_fn=None) -> dict:
    """Run all deterministic 0.1.15 normalizers in canonical order on a question list."""
    res = {}
    res["business_titles"] = normalize_business_titles(questions)
    res["option_labels"] = normalize_option_labels(questions)
    res["fill_blank"] = normalize_fill_blank_questions(questions)
    res["group_stimulus"] = normalize_group_stimulus(questions)
    lifted = 0
    for q in questions or []:
        if lift_short_answer_content_sub_questions(q, text_to_pt_fn=text_to_pt_fn):
            lifted += 1
    res["short_answer_lifted"] = lifted
    compact_portable_text(questions, force_inline_latex=True)
    return res


# ---------------------------------------------------------------------------
# Wave 1-10 Battle-Tested Hard Rules (Single Source of Truth)
# ---------------------------------------------------------------------------

STANDARD_TYPE_ID_MAP = {
    "fill_blank": 6,
    "single_choice": 7,
    "multiple_choice": 8,
    "short_answer": 12,
}

_STEM_LEAF_RE = re.compile(
    r"\bstem\b|\bleaf\b|\bleaves\b|幹\s*[\(（]|葉\s*[\(（]|幹葉|莖葉|stem-and-leaf",
    re.I,
)
_MARKING_SCHEME_TBL_RE = re.compile(
    r"^\s*\d+[MA](?:\s*\+\s*\d+[MA])?\s*(?:$|[（(])|全對才給分|給分|for\s+(?:each\s+)?correct|mark\s+for\s+correct",
    re.I,
)
_SWALLOW_CMD_ARG_RE = re.compile(
    r"\\(?:text|mathrm|textbf|textit|mbox|operatorname|displaystyle|color|underline|overline)\s*\{[^{}]*\}"
)
_SWALLOW_CMD_RE = re.compile(r"\\[A-Za-z]+")
_RAW_LATEX_IN_SPAN_RE = re.compile(
    r"(?:\\(?:frac|sqrt|times|div|pm|le|ge|ne|angle|triangle|circ|pi|theta|alpha|beta|sin|cos|tan|"
    r"underline|overline|sum|cdot|approx|equiv|sim|cong|perp|parallel|therefore|because)\b|"
    r"\^\{\d+|\^\{[a-zA-Z0-9+\-]+\})"
)
_SWALLOW_STOP_PROSE = frozenset({
    "the", "be", "is", "are", "was", "were", "of", "for", "and", "to", "in", "on", "at", "by", "from", "with",
    "cost", "price", "making", "selling", "bought", "paid", "total", "each", "profit", "loss", "discount",
    "interest", "amount", "value", "salary", "income", "spent", "saved", "given", "where", "when", "that",
    "which", "find", "express", "terms", "per", "dollar", "dollars", "month", "year", "years", "rate",
    "while", "also", "needs", "her", "his", "she", "he", "they", "buys", "spends", "loses", "gets", "has",
    "have", "will", "can", "then", "using", "method", "subsequent", "originally", "gives", "pays", "represent",
    "answer", "clerks", "books", "apples", "pears", "orange", "petrol", "stock", "yesterday", "today",
    "garden", "banner", "ball", "box", "souvenir", "diamond", "necklace", "gains", "gaining", "drawing",
    "hourly", "wages", "mode", "median", "mean", "distribution", "shows", "diagram", "increases", "increased",
})


def extract_pt_table_rows(tbl: dict) -> list[list[str]]:
    """Extract plain cell matrix `list[list[str]]` from a Portable Text `table` block."""
    if not isinstance(tbl, dict) or tbl.get("_type") != "table":
        return []
    rows = []
    for r in tbl.get("rows") or []:
        if not isinstance(r, dict):
            continue
        rc = []
        for c in r.get("cells") or []:
            if not isinstance(c, dict):
                continue
            parts = []
            for blk in c.get("content") or []:
                if not isinstance(blk, dict):
                    continue
                for ch in blk.get("children") or []:
                    if isinstance(ch, dict):
                        parts.append(str(ch.get("text") or ch.get("latex") or ""))
            rc.append("".join(parts).strip())
        rows.append(rc)
    return rows


def is_stem_and_leaf_rows(rows: list[list[str]]) -> bool:
    """Return True if a cell matrix represents a stem-and-leaf (or back-to-back stem-and-leaf) diagram."""
    if not rows or len(rows) < 2:
        return False
    hdr_flat = " ".join(c for r in rows[:3] for c in r)
    if "Conditions" in hdr_flat and "Correct data" in " | ".join(" ; ".join(r) for r in rows[:6]):
        return False
    if not _STEM_LEAF_RE.search(hdr_flat):
        return False
    # Verify data rows look like stem/leaf values (at least one row with digits in leaf/stem columns)
    data_rows = rows[1:]
    digit_rows = sum(1 for r in data_rows if any(re.search(r"\d", c) for c in r))
    return digit_rows >= 1


def is_short_division_rows(rows: list[list[str]]) -> bool:
    """Return True if a cell matrix represents an L-bracket short-division calculation layout."""
    if not rows or len(rows) < 2:
        return False
    work = [r[1:] for r in rows] if (len(rows) >= 3 and all(len(r) >= 3 and r[0] == "" for r in rows)) else rows
    if work and any(re.search(r"1[MA]|給分|marks?", c, re.I) for c in [r[-1] for r in work if r]):
        work = [r[:-1] for r in work if len(r) >= 3]
    if len(work) < 2:
        return False
    ncols = max(len(r) for r in work)
    if ncols < 2 or ncols > 6:
        return False
    if not work[-1] or (work[-1][0] != "" and work[-1][-1] != ""):
        return False
    ne = [c for r in work for c in r if c != ""]
    if len(ne) < 4:
        return False
    if not all(re.fullmatch(r"[\d,\.\s\+\-\(\)a-zA-Z×]+", c) and len(c) <= 10 for c in ne):
        return False
    if not all(r and re.fullmatch(r"\d{1,3}", r[0]) for r in work[:-1]):
        return False
    try:
        vals_col1 = [int(r[1].replace(" ", "")) for r in work[:-1] if len(r) > 1 and re.fullmatch(r"\d+", r[1].replace(" ", ""))]
        last_nums = [int(c.replace(" ", "")) for c in work[-1] if re.fullmatch(r"\d+", c.replace(" ", ""))]
        if len(vals_col1) >= 2 and vals_col1[0] > vals_col1[-1]:
            return True
        if len(vals_col1) == 1 and last_nums and vals_col1[0] > last_nums[0]:
            return True
    except Exception:
        pass
    return False


def classify_diagram_table_rows(rows: list[list[str]]) -> str | None:
    """Classify non-tabular math diagram layouts mistakenly represented as tables.
    Returns `'stem_and_leaf'`, `'short_division'`, or `None` (ordinary tabular data).
    """
    if is_stem_and_leaf_rows(rows):
        return "stem_and_leaf"
    if is_short_division_rows(rows):
        return "short_division"
    return None


def _iter_question_pt_containers(question: dict):
    """Yield `(loc, blocks)` across content, instruction_json, item_list text/answer/analysis & options."""
    yield "content", question.get("content")
    if question.get("instruction_json"):
        yield "instruction", question.get("instruction_json")
    for si, sq in enumerate((question.get("exercise") or {}).get("item_list") or []):
        yield f"sq[{si}].text", sq.get("text")
        yield f"sq[{si}].answer", sq.get("answer")
        yield f"sq[{si}].analysis", sq.get("analysis")
        for oi, opt in enumerate(sq.get("options") or []):
            yield f"sq[{si}].opt[{oi}]", opt.get("text")


def find_diagram_pt_tables(question: dict) -> list[tuple[str, str, str]]:
    """Detect stem-and-leaf or short-division diagrams stored as PT `table` (must be 3x screenshots)."""
    hits = []
    for loc, blks in _iter_question_pt_containers(question):
        if not isinstance(blks, list):
            continue
        for bi, blk in enumerate(blks):
            if isinstance(blk, dict) and blk.get("_type") == "table":
                rows = extract_pt_table_rows(blk)
                kind = classify_diagram_table_rows(rows)
                if kind:
                    preview = " | ".join(" ; ".join(r) for r in rows[:3])[:80]
                    hits.append((f"{loc}[{bi}]", kind, preview))
    return hits


def find_marking_scheme_in_tables(question: dict, include_analysis: bool = False) -> list[tuple[str, str]]:
    """Detect HKDSE/HKCEE marking-scheme leakage (`1A`, `1M`, `全對才給分`, `for correct`) inside PT tables.
    By default scans stem/options/answers (excludes official marking-scheme tables inside `analysis`).
    """
    hits = []
    for loc, blks in _iter_question_pt_containers(question):
        if not include_analysis and loc.endswith(".analysis"):
            continue
        if not isinstance(blks, list):
            continue
        for bi, blk in enumerate(blks):
            if isinstance(blk, dict) and blk.get("_type") == "table":
                rows = extract_pt_table_rows(blk)
                for ri, row in enumerate(rows):
                    for ci, cell in enumerate(row):
                        if cell and _MARKING_SCHEME_TBL_RE.search(cell):
                            hits.append((f"{loc}[{bi}].r{ri}c{ci}", cell[:60]))
                            break
    return hits


def is_swallowed_latex(lx: str) -> str | None:
    """Return short diagnostic tag if `latexFormula.latex` swallowed ordinary EN/CJK prose (e.g. via HKD `$`)."""
    if not lx or len(lx) < 6:
        return None
    s = lx.strip()
    if s.startswith(r"\begin{") and s.endswith("}") and ". " not in s and "。" not in s:
        return None
    if re.fullmatch(r"\\frac\{[^{}]+\}\{[^{}]+\}(?:\s*=.*)?", s):
        return None
    s2 = s
    for _ in range(3):
        ns = _SWALLOW_CMD_ARG_RE.sub(" ", s2)
        if ns == s2:
            break
        s2 = ns
    s_nc = re.sub(r"\\(?:begin|end)\{[a-zA-Z*]+\}", " ", s2)
    s_nc = _SWALLOW_CMD_RE.sub(" ", s_nc)
    s_nc_notrig = re.sub(
        r"\b(?:sin|cos|tan|cot|sec|csc|log|ln|lim|max|min|mod|gcd|lcm|det|deg|exp|arg|adj|opp|hyp|alt|"
        r"corr|int|ext|vert|supp|comp|prop|base|isos|equil|cong|sim|mid|pt|pts|area|vol|perim|cm|mm|km|"
        r"kg|ml|hr|hrs|min|sec|sig|fig|cor|dp|sf|lhs|rhs|or|and|rejected)\b",
        " ",
        s_nc,
        flags=re.I,
    )
    s_nc_notrig = re.sub(r"\b[A-Z]{2,5}\b", " ", s_nc_notrig)
    cjk = re.findall(r"[\u4e00-\u9fff]", s_nc_notrig)
    if len(cjk) >= 4 or (len(cjk) >= 2 and any(p in s_nc_notrig for p in ("。", "，", "？", "：", "；", "$"))):
        return f"CJK({len(cjk)})"
    m = re.search(r"\b[A-Za-z]{2,}\s+[A-Za-z]{2,}\s+[A-Za-z]{2,}\b", s_nc_notrig)
    if m:
        return f"EN_RUN:{m.group(0)}"
    words = [w.lower() for w in re.findall(r"\b[A-Za-z]{2,}\b", s_nc_notrig)]
    hits = [w for w in words if w in _SWALLOW_STOP_PROSE]
    if len(hits) >= 2:
        return f"EN_W:{hits[:3]}"
    return None


def find_swallowed_prose_and_raw_latex(question: dict) -> tuple[list[tuple[str, str, str]], list[tuple[str, str]]]:
    """Scan all Portable Text blocks (including inside PT table cells) for:
    1) `swallowed_prose`: ordinary prose swallowed inside `latexFormula` (e.g. HKD `$` delimiter clash)
    2) `raw_latex`: raw TeX commands (`\\frac`, `^{2}`, `\\times`, etc.) leaked into plain `span.text`
    """
    swallowed: list[tuple[str, str, str]] = []
    raw_ltx: list[tuple[str, str]] = []

    def _scan(blks, loc: str):
        if not isinstance(blks, list):
            return
        for blk in blks:
            if not isinstance(blk, dict):
                continue
            bt = blk.get("_type")
            if bt == "table":
                for ri, r in enumerate(blk.get("rows") or []):
                    for ci, c in enumerate((r.get("cells") or []) if isinstance(r, dict) else []):
                        if isinstance(c, dict):
                            _scan(c.get("content"), f"{loc}.tbl_r{ri}c{ci}")
                continue
            for ch in blk.get("children") or []:
                if not isinstance(ch, dict):
                    continue
                ct = ch.get("_type")
                if ct == "latexFormula":
                    lx = str(ch.get("latex") or "")
                    tag = is_swallowed_latex(lx)
                    if tag:
                        swallowed.append((loc, tag, lx[:70]))
                elif ct == "span":
                    txt = str(ch.get("text") or "")
                    if txt and ("\\" in txt or "^{" in txt) and _RAW_LATEX_IN_SPAN_RE.search(txt):
                        raw_ltx.append((loc, txt[:70]))

    for loc, blks in _iter_question_pt_containers(question):
        _scan(blks, loc)
    return swallowed, raw_ltx


def find_wrong_choice_right_count(question: dict) -> list[tuple[int, str, int]]:
    """Detect choice sub-questions with invalid `is_right` counts:
    - `single_choice`: must have exactly 1 `is_right=True` option
    - `multiple_choice`: must have >= 2 `is_right=True` options (1-right MC should be `single_choice`!)
    """
    hits = []
    for si, sq in enumerate((question.get("exercise") or {}).get("item_list") or []):
        tc = sq.get("type_code") or question.get("type")
        opts = sq.get("options") or []
        if tc not in ("single_choice", "multiple_choice") or not opts:
            continue
        right_cnt = sum(1 for o in opts if isinstance(o, dict) and o.get("is_right"))
        if tc == "single_choice" and right_cnt != 1:
            hits.append((si, tc, right_cnt))
        elif tc == "multiple_choice" and right_cnt < 2:
            hits.append((si, tc, right_cnt))
    return hits


def find_stale_local_type_id(question: dict, type_id_map: dict | None = None) -> list[str]:
    """Detect local `exercise.type` or `exercise.type_id` out of sync with top-level `question['type']`."""
    tmap = type_id_map or STANDARD_TYPE_ID_MAP
    qt = str(question.get("type") or "")
    ex = question.get("exercise") or {}
    errs = []
    ex_type = str(ex.get("type") or "")
    if ex_type and ex_type != qt:
        errs.append(f"exercise.type={ex_type!r} != type={qt!r}")
    if qt in tmap:
        exp_tid = tmap[qt]
        got_tid = ex.get("type_id")
        if got_tid is not None and int(got_tid) != exp_tid:
            errs.append(f"exercise.type_id={got_tid} != expected {exp_tid} for {qt}")
    return errs


def verify_vision_qa_stamp(ws_dir: str, items: list) -> dict:
    """Verify mandatory 100% multimodal vision QA coverage stamp (`workspaces/<book>/vision_qa/vision_qa_passed.json`)."""
    ws_abs = ws_dir if os.path.isabs(ws_dir) else os.path.join(ROOT, ws_dir)
    # Collect all local figure paths currently referenced by items
    ref_figs: set[str] = set()

    def _walk(obj):
        if isinstance(obj, list):
            for v in obj:
                _walk(v)
        elif isinstance(obj, dict):
            if obj.get("_type") == "image":
                u = obj.get("src") or obj.get("url") or ""
                if isinstance(u, str) and u.startswith("/"):
                    ref_figs.add(u)
            for v in obj.values():
                if isinstance(v, (dict, list)):
                    _walk(v)

    for it in items or []:
        _walk(it.get("content"))
        _walk(it.get("instruction_json"))
        _walk((it.get("exercise") or {}).get("item_list"))

    if not ref_figs:
        return {"ok": True, "mode": "none_needed", "total_figs": 0, "audited_figs": 0, "missing_figs": 0, "unresolved_manual": 0}

    stamp_path = os.path.join(ws_abs, "vision_qa", "vision_qa_passed.json")
    if not os.path.isfile(stamp_path):
        return {
            "ok": False,
            "code": "VISION_QA_REQUIRED",
            "total_figs": len(ref_figs),
            "audited_figs": 0,
            "missing_figs": len(ref_figs),
            "unresolved_manual": 0,
            "message": f"缺少多模态视觉全量巡检签章 ({os.path.relpath(stamp_path, ROOT)}); 须执行 scripts/vision_qa_book.py 完成 100% 全量巡检",
        }
    try:
        with open(stamp_path, "r", encoding="utf-8") as f:
            stamp = json.load(f)
    except Exception as exc:
        return {"ok": False, "code": "VISION_QA_INVALID", "total_figs": len(ref_figs), "message": f"签章读取失败: {exc}"}

    audited_set = set(stamp.get("audited_urls") or [])
    missing = sorted(ref_figs - audited_set)
    unresolved = int(stamp.get("unresolved_manual") or 0)
    passed_flag = bool(stamp.get("passed"))
    ok = passed_flag and len(missing) == 0 and unresolved == 0
    return {
        "ok": ok,
        "code": "OK" if ok else "VISION_QA_INCOMPLETE",
        "mode": stamp.get("mode", "unknown"),
        "generatedAt": stamp.get("generatedAt"),
        "total_figs": len(ref_figs),
        "audited_figs": len(ref_figs) - len(missing),
        "missing_figs": len(missing),
        "missing_samples": missing[:8],
        "unresolved_manual": unresolved,
        "message": (
            f"Vision QA 100% PASS (mode={stamp.get('mode')}, {len(ref_figs)}/{len(ref_figs)} figs)"
            if ok
            else f"Vision QA 未达标: missing={len(missing)}/{len(ref_figs)}, unresolved_manual={unresolved}, passed={passed_flag}"
        ),
    }
