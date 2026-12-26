# -*- coding: utf-8 -*-
"""
Structured DOCX-Draft Parser for `6_TR` (培生 高中數學與生活【教师资源 英文版】 6).

Reuses the 4A_TR producers (scripts/parse_4a_tr.py) for Continuous Assessment,
Exam Focus Plus, Additional Revision, Lesson Worksheets (TE) and Remedial Worksheets.
Adds 6_TR producers for Basic/Enhanced Worksheets (sub-section codes such as 2.3A and
2.1&2.2), Getting Pass Tutorials / Quizzes / Mini DSE papers, Star Lesson lessons /
quizzes, Training Pack (Illustrative Examples / Exercise) and Mock Papers (2019-2026).
"""
import collections
import json
import os
import re
import sys
import traceback
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import parse_4a_tr as p4a  # noqa: E402
from weixue_builder import ChapterBuilder, clean_pua_chars, register_book_manifest  # noqa: E402

BOOK_ID = "6_TR"
BOOK_NAME = "培生 高中數學與生活【教师资源 英文版】 6"
WS_DIR = os.path.join(ROOT, "workspaces", BOOK_ID)
DRAFT_DIR = os.path.join(WS_DIR, "docx_draft")
RAW_MEDIA_DIR = os.path.join(DRAFT_DIR, "raw_media")
MANIFEST_PATH = os.path.join(ROOT, "books", BOOK_ID, "sources.json")

for _m in (p4a, p4a.base, p4a.p1b):
    _m.BOOK_ID = BOOK_ID
    _m.BOOK_NAME = BOOK_NAME
    _m.WS_DIR = WS_DIR
    _m.DRAFT_DIR = DRAFT_DIR
    _m.RAW_MEDIA_DIR = RAW_MEDIA_DIR
    _m.MANIFEST_PATH = MANIFEST_PATH
p4a.ANSWER_OVERRIDES = {}
p4a.FIGURE_CROPS = {}
p4a.FIGURE_EXCEPTIONS = {}
p4a.ICON_EXCLUSIONS = {}

HEAD_TAG_RE = re.compile(
    r"\[\[DRAWING\s+(Short Questions|Conventional Questions|Multiple Choice Questions"
    r"|Revision Exercise|Level \d|Section [AB](?:\(\d\))?)\s*\]\]"
)
OPT_SPLIT_RE = re.compile(r"\t+(?=[A-D]\.\s)")
MINI_PAPER_RX = re.compile(r"^Mini DSE \(Set \d\)\s*[–-]\s*Paper\s*(\d)\s*$")
GP_HEADERS = [
    (r"^Short Questions\b", "short"),
    (r"^Conventional Questions\b", "conv"),
    (r"^Multiple Choice Questions\b", "mcq"),
    (r"^Revision Exercise\b", "main"),
]
GP_BODY_RX = r"^(?:Revision Exercise|Short Questions|Conventional Questions|Multiple Choice Questions)\b"
SEC_HEADERS = [(r"^(?:SECTION|Section)\s+([AB](?:\(\d\))?)", lambda m: m.group(1).upper())]
SEC_BODY_RX = r"^(?:SECTION|Section)\s+[AB]\b"
BASIC_HEADERS = [(re.compile(r"^(?:Basic|Enhanced) Worksheet\s+(.+?)\s*$", re.I),
                  lambda m: re.sub(r"\s+", "", m.group(1)))]
LESSON_CHECK_RE = re.compile(r"^Let's Check(?:\s+(\d+))?\s*$")
LESSON_TRY_RE = re.compile(r"^Let's Try\b")
LESSON_EX_RE = re.compile(r"^Example\b")
LESSON_SEC_RE = re.compile(r"^Lesson Worksheet\s+(.+?)\s*$")
EG_HEAD_RE = re.compile(r"^Example\s+(\d+)\b")
CHECK_NUM_RX = re.compile(r"(Let[’']s Check)\s*(\d+)")
PUA_EXTRA = {
    "\uf02c": ",", "\uf063": "□", "\uf066": "φ", "\uf06c": "ℓ", "\uf06d": "μ",
    "\uf072": "△", "\uf07c": "|", "\uf080": "∠", "\uf0a5": "∞", "\uf0ab": "□",
    "\uf0b5": "∝", "\uf0ba": "≡", "\uf0fc": "✓", "\uf096": "□", "\uf052": "□",
}


def split_headings(blocks):
    out = []
    for blk in blocks:
        text = blk.get("text") if blk.get("type") == "p" else None
        if not text or not HEAD_TAG_RE.search(text):
            out.append(blk)
            continue
        for i, part in enumerate(HEAD_TAG_RE.split(text)):
            if i % 2 == 1:
                out.append({"type": "p", "text": part})
            elif part.strip():
                out.append({**blk, "text": part})
    return out


def split_options(blocks):
    out = []
    for blk in blocks:
        text = blk.get("text") if blk.get("type") == "p" else None
        if not text or not OPT_SPLIT_RE.search(text):
            out.append(blk)
            continue
        for part in OPT_SPLIT_RE.split(text):
            if part.strip():
                out.append({**blk, "text": part.strip()})
    return out


def blocks_of(key, split=False):
    d = p4a.load_draft(key)
    blocks = d["blocks"] if d else []
    return split_headings(blocks) if split else blocks


LEAD_NUM_TAG_RX = re.compile(r"^((?:\[\[(?:DRAWING|IMG:).*?\]\]\s*)+)(\d{1,3})\.(?=\s)")
OPT_LEAD_TAG_RX = re.compile(r"^(?:\[\[DRAWING.*?\]\]\s*)+(?=[A-D]\.\s)")


def move_lead_tags(blocks):
    out = []
    for blk in blocks:
        text = blk.get("text") if blk.get("type") == "p" else None
        if text and not HEAD_TAG_RE.search(text):
            m = LEAD_NUM_TAG_RX.match(text)
            if m:
                blk = {**blk, "text": f"{m.group(2)}.\t{m.group(1).strip()}{text[m.end():]}"}
            elif OPT_LEAD_TAG_RX.match(text):
                blk = {**blk, "text": OPT_LEAD_TAG_RX.sub("", text, count=1)}
        out.append(blk)
    return out


def qblocks(key, headings=False):
    blocks = move_lead_tags(split_options(blocks_of(key)))
    return split_headings(blocks) if headings else blocks


def body_from(blocks, rx):
    pat = re.compile(rx)
    for i, blk in enumerate(blocks):
        if pat.match(p4a.match_text_of(blk.get("text", "")) if blk.get("type") == "p" else ""):
            return blocks[i:]
    return blocks


def split_quiz(blocks):
    for i, blk in enumerate(blocks):
        if blk.get("type") == "p" and re.match(r"^Quiz\s+\d+", p4a.match_text_of(blk.get("text", ""))):
            return blocks[:i], blocks[i:]
    return blocks, []


def mini_segment(blocks, paper):
    seg, cur = [], None
    for blk in blocks:
        mt = p4a.match_text_of(blk.get("text", "")) if blk.get("type") == "p" else ""
        m = MINI_PAPER_RX.match(mt)
        if m:
            cur = int(m.group(1))
            continue
        if cur == paper:
            seg.append(blk)
    return seg


def expand_mark_tables(blocks):
    out = []
    for blk in blocks:
        rows = blk.get("rows") or []
        if blk.get("type") == "tbl" and rows and rows[0] and str(rows[0][0]).strip() == "Solution":
            for row in rows[1:]:
                for ln in ((row[0] if row else "") or "").split("\n"):
                    if ln.strip():
                        out.append({"type": "p", "text": ln.strip()})
        else:
            out.append(blk)
    return out


def parse_key_table(blocks):
    out = {}
    for blk in blocks:
        if blk.get("type") != "tbl":
            continue
        for row in blk.get("rows") or []:
            for i in range(len(row) - 1):
                nums = [x.strip().rstrip(".") for x in (row[i] or "").split("\n") if x.strip()]
                if not nums or not all(re.fullmatch(r"\d{1,3}", x) for x in nums):
                    continue
                keys = [x.strip() for x in (row[i + 1] or "").split("\n") if x.strip()]
                for n_, k in zip(nums, keys):
                    out[int(n_)] = [k]
    return out


def flat(m):
    return {(k[1] if isinstance(k, tuple) else k): v for k, v in m.items()}


def lookup(m, grp, qn):
    if (grp, qn) in m:
        return m[(grp, qn)]
    return m.get(qn)


def sec_of(leaf):
    m = re.search(r"(\d\.\d+[AB]?(?:&\d\.\d+[AB]?)?)", leaf or "")
    return m.group(1) if m else ""


def finish_items(items, am, sm, ans_key, sol_key):
    out = []
    for ri in items:
        grp, qn = ri.get("group", "main"), ri.get("orig_qnum")
        al = list(lookup(am, grp, qn) or [])
        sl = list(lookup(sm, grp, qn) or [])
        raw = dict(ri)
        if ri.get("opts"):
            if al and re.fullmatch(r"[A-D]", al[0].strip()):
                raw["mc_letter"] = al[0].strip()
            if sl and re.fullmatch(r"[A-D]", sl[0].strip()):
                sl = sl[1:]
        raw["ans_raw"] = "\n".join(al) if al else None
        raw["sol_raw"] = "\n".join(sl) if sl else None
        out.append((raw, ans_key, sol_key, False))
    return out


def lesson_ans_6(blocks):
    pre = p4a.p1b._preprocess_blocks_for_parse(p4a.strip_nf_blocks(blocks))
    result = {}
    sec = None
    kind = None
    cur_lines = None
    cur_token = None
    cur_label = None

    def flush():
        nonlocal cur_lines, cur_token, cur_label
        if sec is None or kind is None or cur_lines is None:
            return
        entry = result.setdefault(sec, {"checks": [], "check_by_label": {}, "tries": {}})
        if kind == "check":
            if any(ln.strip() for ln in cur_lines):
                if cur_label is not None:
                    entry["check_by_label"][cur_label] = list(cur_lines)
                else:
                    entry["checks"].append(list(cur_lines))
        elif kind == "try" and cur_token:
            entry["tries"][cur_token] = list(cur_lines)
        cur_lines = None
        cur_token = None
        cur_label = None

    for blk in pre:
        if blk.get("type") == "tbl":
            if cur_lines is not None:
                tt = p4a._table_text(blk)
                if tt.strip():
                    cur_lines.append(tt)
            continue
        raw = blk.get("text", "")
        mt = p4a.match_text_of(raw).replace("’", "'")
        if not mt:
            continue
        m_sec = LESSON_SEC_RE.match(mt)
        if m_sec:
            flush()
            sec = re.sub(r"\s+", "", m_sec.group(1))
            result.setdefault(sec, {"checks": [], "check_by_label": {}, "tries": {}})
            kind = None
            continue
        m_chk = LESSON_CHECK_RE.match(mt)
        if m_chk:
            flush()
            kind = "check"
            cur_lines = []
            cur_label = int(m_chk.group(1)) if m_chk.group(1) else None
            continue
        if LESSON_EX_RE.match(mt):
            flush()
            kind = "example"
            cur_lines = []
            continue
        if LESSON_TRY_RE.match(mt):
            flush()
            kind = "try"
            cur_lines = []
            cur_token = None
            continue
        if sec is None or kind is None:
            continue
        if kind in ("example", "try"):
            m_entry = re.match(r"^(\d+\.\d+|\d+\.)\s*(.*)$", mt)
            if m_entry:
                flush()
                cur_lines = []
                cur_token = m_entry.group(1).rstrip(".")
                if m_entry.group(2).strip():
                    cur_lines.append(m_entry.group(2).strip())
                continue
            if cur_token is not None:
                cur_lines.append(raw.strip())
        elif kind == "check":
            if cur_lines is not None:
                cur_lines.append(raw.strip())
    flush()
    return result


def lesson_te_prep(blocks):
    labels, out = [], []
    for blk in blocks:
        if blk.get("type") == "p":
            raw = blk.get("text", "")
            m = CHECK_NUM_RX.search(raw)
            if m:
                labels.append(int(m.group(2)))
                blk = {**blk, "text": CHECK_NUM_RX.sub(r"\1", raw, count=1)}
        elif blk.get("type") == "tbl":
            rows = blk.get("rows") or []
            first = next((i for i, row in enumerate(rows)
                          if any("Let's Try" in (c or "").replace("’", "'") for c in row)), None)
            if first:
                blk = {**blk, "rows": rows[first:]}
        out.append(blk)
    return labels, out


def basic_items(stem_blocks, ans_blocks, sol_blocks, sec_code):
    stems = p4a.parse_numbered_stems(stem_blocks)
    ans_map = p4a.parse_numbered_map(ans_blocks, group_headers=BASIC_HEADERS) if ans_blocks else {}
    sol_map = p4a.parse_numbered_map(sol_blocks, group_headers=BASIC_HEADERS) if sol_blocks else {}
    want = re.sub(r"\s+", "", sec_code)
    out = []
    for s in stems:
        qn = s["orig_qnum"]
        ans_lines = ans_map.get((want, qn)) or []
        sol_lines = sol_map.get((want, qn)) or []
        out.append({
            "orig_qnum": qn, "stem_lines": s["stem_lines"], "opts": s["opts"],
            "ans_raw": ("\n".join(ans_lines).strip() or None) if ans_lines else None,
            "sol_raw": (p4a.strip_mark_tokens("\n".join(sol_lines), is_analysis=True) or None) if sol_lines else None,
            "mc_letter": None, "has_drawing": s.get("has_drawing", False),
        })
    return out


def gp_star_items(mod_key, qs, roles, by_pair):
    pair = qs.get("pair_key", "")
    sol_s = roles.get("solution")
    if pair.startswith("MINI"):
        sset, paper = int(pair[4]), int(pair[-1])
        ans_s = by_pair.get((mod_key, f"MINI{sset}_ANS"), {}).get("answer")
        am = {}
        if ans_s:
            am = flat(p4a.parse_numbered_map(mini_segment(blocks_of(ans_s["key"], split=True), paper),
                                             group_headers=SEC_HEADERS))
        sm = flat(p4a.parse_numbered_map(blocks_of(sol_s["key"], split=True), group_headers=SEC_HEADERS)) if sol_s else {}
        items = p4a.parse_numbered_stems(body_from(qblocks(qs["key"], headings=True), SEC_BODY_RX), group_headers=SEC_HEADERS)
        return finish_items(items, am, sm, ans_s["key"] if ans_s else qs["key"], sol_s["key"] if sol_s else None)
    base, part = pair[:-2], pair[-1:]
    ans_pair = f"{base}_T" if mod_key == "getting_pass" else f"{base}_L"
    ans_s = roles.get("answer") or by_pair.get((mod_key, ans_pair), {}).get("answer")
    a_key = ans_s["key"] if ans_s else qs["key"]
    am = {}
    if ans_s:
        tut, quiz = split_quiz(blocks_of(ans_s["key"], split=True))
        am = p4a.parse_numbered_map(quiz if part == "Q" else tut, group_headers=GP_HEADERS)
    sm = p4a.parse_numbered_map(blocks_of(sol_s["key"], split=True), group_headers=GP_HEADERS) if sol_s else {}
    items = p4a.parse_numbered_stems(body_from(qblocks(qs["key"], headings=True), GP_BODY_RX), group_headers=GP_HEADERS)
    return finish_items(items, am, sm, a_key, sol_s["key"] if sol_s else None)


def mock_items(qs, roles):
    sol_s, ans_s = roles.get("solution"), roles.get("answer")
    ans_blocks = blocks_of(ans_s["key"], split=True) if ans_s else []
    am = {**flat(p4a.parse_numbered_map(ans_blocks, group_headers=SEC_HEADERS)), **parse_key_table(ans_blocks)}
    sm = {}
    if sol_s:
        sm = flat(p4a.parse_numbered_map(expand_mark_tables(blocks_of(sol_s["key"], split=True)), group_headers=SEC_HEADERS))
    items = p4a.parse_numbered_stems(body_from(qblocks(qs["key"], headings=True), SEC_BODY_RX), group_headers=SEC_HEADERS)
    return finish_items(items, am, sm, ans_s["key"] if ans_s else qs["key"], sol_s["key"] if sol_s else None)


def eg_items(blocks):
    items = []
    cur = None
    in_sol = False

    def close():
        nonlocal cur
        if cur is not None:
            items.append(cur)
        cur = None

    for blk in blocks:
        if blk.get("type") == "tbl":
            if cur is not None:
                (cur["sol"] if in_sol else cur["stem"]).append(p4a._table_text(blk))
            continue
        raw = blk.get("text", "")
        mt = p4a.match_text_of(raw)
        m_ex = EG_HEAD_RE.match(mt)
        if m_ex:
            close()
            cur = {"qn": int(m_ex.group(1)), "stem": [], "sol": []}
            in_sol = False
            continue
        if re.match(r"^Section\s+[AB]", mt):
            close()
            continue
        if cur is None:
            continue
        if mt == "Solution":
            in_sol = True
            continue
        (cur["sol"] if in_sol else cur["stem"]).append(raw.strip())
    close()
    return items


def training_items(qs, roles, by_pair):
    q_key = qs["key"]
    if qs.get("pair_key") == "TRAIN_EG":
        out = []
        for it in eg_items(blocks_of(q_key)):
            raw = {
                "orig_qnum": it["qn"], "stem_lines": it["stem"], "opts": {},
                "ans_raw": None, "sol_raw": "\n".join(x for x in it["sol"] if x.strip()) or None,
                "mc_letter": None, "has_drawing": any("[[DRAWING" in s or "[[IMG:" in s for s in it["stem"]),
            }
            out.append((raw, q_key, q_key, True))
        return out
    sol_s = roles.get("solution")
    sol_key = sol_s["key"] if sol_s else None
    sm = flat(p4a.parse_numbered_map(blocks_of(sol_key, split=True), group_headers=SEC_HEADERS)) if sol_key else {}
    items = p4a.parse_numbered_stems(body_from(qblocks(q_key, headings=True), SEC_BODY_RX), group_headers=SEC_HEADERS)
    return [(r, a, s, True) for r, a, s, _ in finish_items(items, {}, sm, q_key, sol_key)]


def items_for(mod_key, qs, by_pair):
    pair = qs.get("pair_key", "")
    roles = by_pair.get((mod_key, pair), {})
    sol_s, ans_s = roles.get("solution"), roles.get("answer")
    q_key = qs["key"]
    sol_key = sol_s["key"] if sol_s else None
    if mod_key == "cont_assess":
        raws = p4a.items_from_stems_and_marking(qblocks(q_key), blocks_of(sol_key) if sol_key else None)
        return [(r, sol_key or q_key, sol_key, bool(r.get("_derive_from_sol"))) for r in raws]
    if mod_key == "exam_focus":
        raws = p4a.items_exam_focus(qblocks(q_key), blocks_of(sol_key) if sol_key else [])
        return [(r, sol_key or q_key, sol_key, bool(r.get("_derive_from_sol"))) for r in raws]
    if mod_key == "add_rev":
        raws = p4a.items_grouped(qblocks(q_key, headings=True),
                                 blocks_of(ans_s["key"], split=True) if ans_s else [],
                                 blocks_of(sol_key, split=True) if sol_key else [],
                                 p4a.GROUP_HEADERS_ADDREV)
        return [(r, ans_s["key"] if ans_s else q_key, sol_key, False) for r in raws]
    if mod_key == "basic_enhanced":
        raws = basic_items(qblocks(q_key), blocks_of(ans_s["key"]) if ans_s else [],
                           blocks_of(sol_key) if sol_key else [], sec_of(qs["leaf_title"]))
        return [(r, ans_s["key"] if ans_s else q_key, sol_key, False) for r in raws]
    if mod_key == "lesson_ws":
        ch_pair = re.match(r"(6A0\d)", pair).group(1)
        ans_src = by_pair.get((mod_key, ch_pair), {}).get("answer")
        sec = sec_of(qs["leaf_title"])
        ans_all = lesson_ans_6(blocks_of(ans_src["key"])) if ans_src else {}
        ans_entry = ans_all.get(sec, {"checks": [], "check_by_label": {}, "tries": {}})
        labels, te_blocks = lesson_te_prep(qblocks(q_key))
        checks = [ans_entry["check_by_label"].get(n, []) for n in labels] if labels else ans_entry["checks"]
        ans_by_sec = {sec: {"checks": checks, "tries": ans_entry["tries"]}}
        raws = p4a.items_lesson_te(te_blocks, ans_by_sec, sec)
        return [(r, ans_src["key"] if ans_src else q_key, q_key, bool(r.get("_derive_from_sol"))) for r in raws]
    if mod_key == "remedial":
        raws = p4a.items_remedial(qblocks(q_key))
        return [(r, q_key, q_key, True) for r in raws]
    if mod_key in ("getting_pass", "star_lesson"):
        return gp_star_items(mod_key, qs, roles, by_pair)
    if mod_key == "mock_paper":
        return mock_items(qs, roles)
    if mod_key == "training_pack":
        return training_items(qs, roles, by_pair)
    raise ValueError(f"Unknown module {mod_key}")


def sanitize_text(s):
    for src, dst in PUA_EXTRA.items():
        s = s.replace(src, dst)
    s = clean_pua_chars(s)
    if "[[DRAWING" in s:
        s = re.sub(r"\[\[DRAWING\s+", "", s).replace("]]", "")
    return s


def sanitize_tree(node):
    if isinstance(node, dict):
        for k, v in node.items():
            if isinstance(v, str):
                node[k] = sanitize_text(v)
            else:
                sanitize_tree(v)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            if isinstance(v, str):
                node[i] = sanitize_text(v)
            else:
                sanitize_tree(v)


def main():
    with open(MANIFEST_PATH, encoding="utf-8") as f:
        cfg = json.load(f)
    sources = cfg["sources"]
    p4a.SOURCE_MD5.update({s["key"]: s.get("md5") for s in sources})
    mod_order = cfg["meta"]["module_order"]
    mod_titles = cfg["meta"]["module_titles"]
    build_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    by_pair = collections.defaultdict(dict)
    for s in sources:
        by_pair[(s["module"], s.get("pair_key", ""))][s["role"]] = s

    all_items = []
    chapter_tree = []
    chapter_datasets = []
    parse_errors = []
    stats = collections.Counter()
    first_page_base = None

    for mod_idx, mod_key in enumerate(mod_order, 1):
        mod_full_title = mod_titles[mod_key]
        mod_ws = os.path.join(WS_DIR, mod_key)
        mod_fig_dir = os.path.join(mod_ws, "figures")
        os.makedirs(mod_fig_dir, exist_ok=True)
        for _fn in os.listdir(mod_fig_dir):
            if os.path.splitext(_fn)[1].lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"):
                os.remove(os.path.join(mod_fig_dir, _fn))
        mod_page_base = f"/workspaces/{BOOK_ID}/{mod_key}/pages_3x"
        if first_page_base is None:
            first_page_base = mod_page_base
        page_idx = p4a.build_page_index(mod_key)
        mod_total_pages = int(page_idx["total_pages"]) if page_idx else 0

        cb = ChapterBuilder(
            ch_num=mod_idx, ch_title=mod_full_title, ws_sub=mod_key,
            book_prefix=BOOK_ID, book_name=BOOK_NAME,
            source_pdf=os.path.join(mod_ws, "merged_source.pdf"),
        )
        cb.page_base = mod_page_base
        cb.fig_url_prefix = f"/workspaces/{BOOK_ID}/{mod_key}/figures"
        ctx = p4a.ItemCtx(stats)
        path_to_meta = {}

        q_sources = [s for s in sources if s["module"] == mod_key and s["role"] == "question"]
        leaf_order = []
        for s in q_sources:
            if s["leaf_title"] not in leaf_order:
                leaf_order.append(s["leaf_title"])
        leaf_idx_map = {t: i + 1 for i, t in enumerate(leaf_order)}
        leaf_counters = collections.Counter()
        sec_order = []
        sec_counts = {}
        extents_cache = {}

        def extents_for(keys):
            cache_key = tuple(k for k in keys if k)
            if cache_key not in extents_cache:
                merged = {}
                for k in cache_key:
                    d = p4a.load_draft(k)
                    if d:
                        for ek, ev in (d.get("media_extents") or {}).items():
                            merged.setdefault(ek, ev)
                extents_cache[cache_key] = merged
            return extents_cache[cache_key]

        def emit(raw_item, leaf_title, q_key, a_key, sol_key, derive_flag):
            leaf_counters[leaf_title] += 1
            before = len(cb.items)
            p4a.process_item(cb, ctx, page_idx, mod_key, mod_fig_dir, path_to_meta,
                             raw_item, leaf_title, leaf_idx_map[leaf_title], leaf_counters[leaf_title],
                             q_key, a_key, sol_key, extents_for([q_key, a_key, sol_key]), derive_flag)
            if len(cb.items) == before:
                leaf_counters[leaf_title] -= 1
                return False
            if leaf_title not in sec_order:
                sec_order.append(leaf_title)
            sec_counts[leaf_title] = leaf_counters[leaf_title]
            return True

        for qs in q_sources:
            try:
                for raw_item, a_key, s_key, derive in items_for(mod_key, qs, by_pair):
                    emit(raw_item, qs["leaf_title"], qs["key"], a_key, s_key, derive)
            except Exception as exc:
                parse_errors.append({"source": qs["key"], "error": f"{exc}\n{traceback.format_exc()[-600:]}"})
                continue

        for _it in cb.items:
            sanitize_tree(_it)
        if not cb.items:
            print(f"  [MOD EMPTY] {mod_full_title}", flush=True)
            continue
        cb.save(label=f"{BOOK_NAME} · {mod_full_title}", update_manifest=False)
        all_items.extend(cb.items)
        chapter_tree.append({
            "name": mod_full_title, "full_name": mod_full_title, "count": len(cb.items),
            "answer_pages": [],
            "children": [{"name": sn, "count": sec_counts.get(sn, 0)} for sn in sec_order],
        })
        chapter_datasets.append({
            "id": f"{BOOK_ID}_{mod_key}",
            "label": f"{BOOK_NAME} · {mod_full_title} ({len(cb.items)}题)",
            "shortLabel": mod_full_title, "count": len(cb.items),
            "itemsUrl": f"/workspaces/{BOOK_ID}/{mod_key}/items.json",
            "pagesBaseUrl": mod_page_base, "totalPages": mod_total_pages,
            "storageKey": f"weixue_review_{BOOK_ID}_{mod_key}_v1",
        })
        print(f"  [MOD] {mod_full_title:42s}: {len(cb.items):4d} items | {len(sec_order):2d} leaves | pdf_pages={mod_total_pages:4d}", flush=True)

    keys = [(it["_meta"]["chapter_name"], it["_meta"]["section_name"], int(it["_meta"]["qnum"])) for it in all_items]
    dups = len(keys) - len(set(keys))
    bad_codes = [
        f"{ch['name']} > {sec['name']}"
        for ch in chapter_tree for sec in ch["children"]
        if re.search(r"\b6A\b|_S_E|_ENG\b|HKDSE|SolQAS", sec["name"])
    ]
    missing_imgs = 0
    for it in all_items:
        stack = [it["exercise"]]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                if cur.get("_type") == "image":
                    src = cur.get("src") or ""
                    disk_path = None
                    if src.startswith("/workspaces/"):
                        disk_path = os.path.join(ROOT, src.lstrip("/").replace("/", os.sep))
                    if not disk_path or not os.path.exists(disk_path):
                        missing_imgs += 1
                for v in cur.values():
                    if isinstance(v, (list, dict)):
                        stack.append(v)
            elif isinstance(cur, list):
                stack.extend(cur)

    all_pdfs_ready = all(ds["totalPages"] > 0 for ds in chapter_datasets)
    quality_gate = {
        "ready_for_sync": False,
        "status": "REVIEW_DRAFT",
        "all_pdfs_exported": all_pdfs_ready,
        "parse_errors": len(parse_errors),
        "duplicate_keys": dups,
        "bad_chapter_codes": len(bad_codes),
        "missing_images": missing_imgs,
        "empty_answers": stats["empty_ans"],
        "derived_answers": stats["derived_ans"],
        "vector_drawing_checks": stats["vector_check"],
        "formula_checks": stats["formula_check"],
        "note": "Requires full PDF export completion, vector figure recovery + visual QA, user catalog confirmation, and review-app sign-off before ready_for_sync=True.",
    }

    full_payload = {
        "build_id": build_id, "pipeline": "docx", "book_id": BOOK_ID, "book_name": BOOK_NAME,
        "chapter_version": BOOK_NAME,
        "subject": {"id": 9, "name": "必修数学"}, "subject_id": 9, "subject_name": "必修数学",
        "source_pdf": os.path.join(ROOT, cfg["base_dir"]),
        "source_manifest": f"books/{BOOK_ID}/sources.json",
        "pages_base_url": first_page_base,
        "total_pages": sum(ds["totalPages"] for ds in chapter_datasets),
        "chapter_tree": chapter_tree, "quality_gate": quality_gate, "items": all_items,
    }
    with open(os.path.join(WS_DIR, "full_book_items.json"), "w", encoding="utf-8") as f:
        json.dump(full_payload, f, ensure_ascii=False, indent=2)

    with open(os.path.join(WS_DIR, "full_book_mcp_import.json"), "w", encoding="utf-8") as f:
        json.dump({
            "schema_target": "weixue-question-bank-线上 / question_import_submit",
            "subject": {"id": 9, "name": "必修数学"},
            "chapter_version": BOOK_NAME, "chapter_tree": chapter_tree,
            "summary": {"total_items": len(all_items), "total_sub_questions": stats["subqs"]},
            "list": [
                {
                    "type": it["type"], "content": it["content"],
                    "exercise": {**it["exercise"], "item_list": [{k: v for k, v in sq.items() if k != "relationTags"} for sq in it["exercise"]["item_list"]]},
                }
                for it in all_items
            ],
        }, f, ensure_ascii=False, indent=2)

    total_pages_all = sum(ds["totalPages"] for ds in chapter_datasets)
    default_ds = {
        "id": f"{BOOK_ID}_full",
        "label": f"{BOOK_NAME} · 全册 ({len(all_items)}题)",
        "shortLabel": "全册", "count": len(all_items),
        "itemsUrl": f"/workspaces/{BOOK_ID}/full_book_items.json",
        "pagesBaseUrl": first_page_base, "totalPages": total_pages_all,
        "storageKey": f"weixue_review_{BOOK_ID}_full_v1",
    }
    register_book_manifest(
        book_id=BOOK_ID, title=BOOK_NAME, source_pdf_rel=cfg["base_dir"],
        subject_name="必修数学", default_dataset=default_ds,
        chapter_datasets=chapter_datasets, total_pages=total_pages_all,
        question_count=len(all_items), subquestion_count=stats["subqs"],
        figure_count=stats["stem_figs"] + stats["opt_figs"] + stats["sol_figs"],
        chapter_count=len(chapter_tree), build_id=build_id,
        series=cfg["series"], category=cfg["category"],
    )

    print("\n=== 6_TR BUILD SUMMARY ===")
    print(f"Items: {len(all_items)} | Subqs: {stats['subqs']} | Leaves: {sum(len(c['children']) for c in chapter_tree)}")
    print(f"QTypes: single={stats['qtype_single_choice']}, multi={stats['qtype_multiple_choice']}, short={stats['qtype_short_answer']}")
    print(f"Figures: stem={stats['stem_figs']}, opt={stats['opt_figs']}, sol={stats['sol_figs']} | missing={missing_imgs}")
    print(f"Checks: dups={dups} | bad_codes={len(bad_codes)} | parse_errors={len(parse_errors)} | empty_ans={stats['empty_ans']} | derived_ans={stats['derived_ans']} | vector_check={stats['vector_check']} | formula_check={stats['formula_check']}")
    print(f"All PDFs exported: {all_pdfs_ready}")
    if parse_errors:
        print("Parse errors (first 20):")
        for e in parse_errors[:20]:
            print(" ", e.get("source"), (e.get("error") or "")[:300])
    if bad_codes:
        print("Bad chapter codes:", bad_codes)


if __name__ == "__main__":
    main()
