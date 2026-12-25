import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN_RE = re.compile(r"(\$\$[\s\S]+?\$\$|\$(?:\\.|[^$\\])+\$|\\\$|\*[^*\n]+\*)")
PART_RE = re.compile(r"(?:^|(?<=\s))\(([a-f])\)\s*(?=\S)")
LINE_PART_RE = re.compile(r"^\(([a-f])\)\s+(?=\S)", re.MULTILINE)


def make_key(seed: str) -> str:
    return hashlib.md5(seed.encode("utf-8")).hexdigest()[:10]


def text_to_pt(text: str, seed_prefix: str, figure=None, fig_url_prefix: str = ""):
    blocks = []
    if text:
        for li, line in enumerate(text.split("\n")):
            bkey = make_key(f"{seed_prefix}_b{li}")
            children = []
            pos, ci = 0, 0
            for m in TOKEN_RE.finditer(line):
                if m.start() > pos:
                    children.append({"_type": "span", "_key": f"{bkey}-{ci}", "text": line[pos:m.start()], "marks": []})
                    ci += 1
                tok = m.group(0)
                if tok == r"\$":
                    children.append({"_type": "span", "_key": f"{bkey}-{ci}", "text": "$", "marks": []})
                elif tok.startswith("$$"):
                    children.append({"_type": "latexFormula", "_key": f"{bkey}-{ci}", "latex": tok[2:-2].strip(), "displayMode": "block", "subject": "math", "title": "", "source": "markdown", "styles": {}})
                elif tok.startswith("$"):
                    children.append({"_type": "latexFormula", "_key": f"{bkey}-{ci}", "latex": tok[1:-1].strip(), "displayMode": "inline", "subject": "math", "title": "", "source": "markdown", "styles": {}})
                elif tok.startswith("*"):
                    children.append({"_type": "span", "_key": f"{bkey}-{ci}", "text": tok[1:-1], "marks": ["em"]})
                ci += 1
                pos = m.end()
            if pos < len(line):
                children.append({"_type": "span", "_key": f"{bkey}-{ci}", "text": line[pos:], "marks": []})
            if not children:
                children.append({"_type": "span", "_key": f"{bkey}-0", "text": "", "marks": []})
            blocks.append({"_key": bkey, "_type": "block", "style": "normal", "children": children, "markDefs": []})
    if figure:
        figs = figure if isinstance(figure, (list, tuple)) else [figure]
        for fig in figs:
            if not fig:
                continue
            if isinstance(fig, dict):
                fname = fig.get("file") or fig.get("src") or ""
                img_w = fig.get("width") or "auto"
            else:
                fname = str(fig)
                img_w = "auto"
            if not fname:
                continue
            ikey = make_key(f"{seed_prefix}_img_{fname}")
            blocks.append({
                "_key": f"{ikey}-blk",
                "_type": "block",
                "style": "normal",
                "children": [{
                    "_type": "image",
                    "_key": ikey,
                    "src": f"{fig_url_prefix}/{fname}" if fig_url_prefix else fname,
                    "asset": None,
                    "status": "success",
                    "caption": fname,
                    "styles": {"display": "block", "alignment": "center", "verticalAlign": "baseline", "width": img_w, "height": "auto"},
                    "display": "block",
                    "alignment": "center",
                    "width": img_w,
                    "height": "auto",
                    "_local_file": fname,
                }],
                "markDefs": [],
            })
    return blocks


def to_plain(text: str) -> str:
    return text.replace(r"\$", "$").replace("$", "").strip()


def split_parts(text: str):
    line_matches = list(LINE_PART_RE.finditer(text))
    line_labels = [m.group(1) for m in line_matches]
    if len(line_labels) >= 2 and line_labels == [chr(ord("a") + i) for i in range(len(line_labels))]:
        matches = line_matches
    else:
        matches = [
            m for m in PART_RE.finditer(text)
            if not text[max(0, m.start() - 10):m.start()].lower().endswith(("figure ", "in "))
        ]
        labels = [m.group(1) for m in matches]
        if len(labels) < 2 or labels != [chr(ord("a") + i) for i in range(len(labels))]:
            return text, []
    prefix = text[:matches[0].start()].strip()
    parts = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        parts.append((m.group(1), text[m.start():end].strip()))
    return prefix, parts


class ChapterBuilder:
    def __init__(
        self,
        ch_num: int,
        ch_title: str,
        ws_sub: str,
        book_prefix: str = "1A",
        book_name: str = "教图 创新数学【教材 英文版】 1A",
        source_pdf: str = None,
        subject_id: int = 9,
        subject_name: str = "必修数学",
        tag_category_id: int = 17,
        tag_category_name: str = "DSE业务标签",
        tag_group_id: int = 60,
    ):
        self.ch_num = ch_num
        self.ch_title = ch_title
        self.ws_sub = ws_sub
        self.book_prefix = book_prefix
        self.book_name = book_name
        self.source_pdf = source_pdf or os.path.join(
            ROOT, "docs", "教图 创新数学【教材 英文版】", "教图 创新数学【教材 英文版】 1A.pdf"
        )
        self.subject_id = subject_id
        self.subject_name = subject_name
        self.tag_category_id = tag_category_id
        self.tag_category_name = tag_category_name
        self.tag_group_id = tag_group_id
        self.ws_dir = os.path.join(ROOT, "workspaces", book_prefix, ws_sub)
        self.fig_url_prefix = f"/workspaces/{book_prefix}/{ws_sub}/figures"
        self.page_base = f"/workspaces/{book_prefix}/pages_3x"
        self.items = []
        os.makedirs(os.path.join(self.ws_dir, "figures"), exist_ok=True)
        os.makedirs(os.path.join(self.ws_dir, "pages"), exist_ok=True)

    def add(
        self,
        section_key,
        node_name,
        qnum,
        page,
        level,
        qtype,
        stem,
        answer,
        options=None,
        correct=None,
        figure=None,
        option_figures=None,
        title_num=None,
        flags=None,
        answer_page=None,
        analysis=None,
        analysis_figure=None,
        answer_figure=None,
    ):
        seq = f"{qnum:02d}"
        qid = f"{self.ws_sub}_{section_key}_{seq}"
        t_suffix = title_num if title_num is not None else f"#{seq}"
        title = f"{self.book_prefix} {node_name} {t_suffix}"
        type_id = {"single_choice": 7, "multiple_choice": 8, "short_answer": 12}[qtype]
        fl = list(flags or [])
        if figure:
            fl.append("HAS_FIGURE")
        if any(s in stem for s in ["♠", "♣", "♥", "♦", "△", "☆", "▽", "●", "◇"]):
            fl.append("SPECIAL_SYMBOL_CHECK")
        if not answer and qtype == "short_answer":
            fl.append("MISSING_ANSWER")

        content = []
        item_list = []

        if qtype in ("single_choice", "multiple_choice"):
            if correct is None and isinstance(answer, str):
                _letters = [s.strip().upper() for s in answer.replace(",", " ").split() if s.strip().upper() in "ABCDEFGH"]
                if _letters:
                    correct = [ord(ch) - ord("A") + 1 for ch in _letters]
            cset = set(correct) if isinstance(correct, list) else {correct}
            opts = []
            opt_figs = option_figures or [None] * len(options or [])
            for idx, ot in enumerate(options or [], start=1):
                ofig = opt_figs[idx - 1] if idx - 1 < len(opt_figs) else None
                opt_pt = text_to_pt(ot, f"{qid}_opt{idx}", figure=ofig, fig_url_prefix=self.fig_url_prefix)
                opts.append({
                    "id": 0,
                    "text": opt_pt,
                    "text_json": opt_pt,
                    "text_is_rich": True,
                    "search_text": to_plain(ot),
                    "is_right": idx in cset,
                })
            plain = to_plain(stem)
            ana_pt = (
                text_to_pt(analysis, f"{qid}_ana", figure=analysis_figure, fig_url_prefix=self.fig_url_prefix)
                if (analysis or analysis_figure)
                else []
            )
            item_list.append({
                "id": 0,
                "type_code": qtype,
                "sort": 1,
                "text": text_to_pt(stem, f"{qid}_stem", figure=figure, fig_url_prefix=self.fig_url_prefix),
                "options": opts,
                "analysis": ana_pt,
                "plain_text": plain,
                "search_text": plain,
                "text_is_rich": True,
                "relationTags": [{"subject": {"id": self.subject_id, "name": self.subject_name}, "subject_tag": [{"node_id": 0, "node_name": node_name}]}],
            })
        else:
            prefix, stem_parts = split_parts(stem)
            if stem_parts:
                _, ans_parts = split_parts(answer)
                ans_map = {lbl: seg for lbl, seg in ans_parts}
                ana_map = {}
                if isinstance(analysis, dict):
                    ana_map = {k.strip("() "): v for k, v in analysis.items()}
                elif isinstance(analysis, str) and analysis.strip():
                    _, ana_parts = split_parts(analysis)
                    if ana_parts:
                        ana_map = {lbl: seg for lbl, seg in ana_parts}
                    else:
                        ana_map = {"a": analysis}
                ana_fig_map = analysis_figure if isinstance(analysis_figure, dict) else {}
                if prefix or figure:
                    content = text_to_pt(prefix, f"{qid}_content", figure=figure, fig_url_prefix=self.fig_url_prefix)
                for idx, (lbl, seg) in enumerate(stem_parts, start=1):
                    a_text = ans_map.get(lbl, "")
                    if a_text.startswith(f"({lbl})"):
                        a_text = a_text[len(f"({lbl})"):].strip()
                    elif not a_text and idx == 1 and answer:
                        a_text = answer
                    ana_text = ana_map.get(lbl, "")
                    if ana_text.startswith(f"({lbl})"):
                        ana_text = ana_text[len(f"({lbl})"):].strip()
                    ana_fig = ana_fig_map.get(lbl) if isinstance(analysis_figure, dict) else (analysis_figure if idx == 1 else None)
                    ana_pt = (
                        text_to_pt(ana_text, f"{qid}_ana{idx}", figure=ana_fig, fig_url_prefix=self.fig_url_prefix)
                        if (ana_text or ana_fig)
                        else []
                    )
                    plain = to_plain(seg)
                    # Distribute a multi-image answer_figure across sub-questions when
                    # counts match (e.g. graphical (a)-(d) answers, one image per part);
                    # otherwise attach all answer figures to the first sub-question.
                    if isinstance(answer_figure, list) and len(answer_figure) == len(stem_parts):
                        _ans_fig = [answer_figure[idx - 1]]
                    elif idx == 1:
                        _ans_fig = answer_figure
                    else:
                        _ans_fig = None
                    item_list.append({
                        "id": 0,
                        "type_code": "short_answer",
                        "sort": idx,
                        "text": text_to_pt(seg, f"{qid}_sq{idx}"),
                        "answer": text_to_pt(a_text, f"{qid}_ans{idx}", figure=_ans_fig, fig_url_prefix=self.fig_url_prefix),
                        "analysis": ana_pt,
                        "plain_text": plain,
                        "search_text": plain,
                        "text_is_rich": True,
                        "relationTags": [{"subject": {"id": self.subject_id, "name": self.subject_name}, "subject_tag": [{"node_id": 0, "node_name": node_name}]}],
                    })
            else:
                plain = to_plain(stem)
                ana_str = analysis if isinstance(analysis, str) else ""
                ana_pt = (
                    text_to_pt(ana_str, f"{qid}_ana", figure=analysis_figure, fig_url_prefix=self.fig_url_prefix)
                    if (ana_str or analysis_figure)
                    else []
                )
                item_list.append({
                    "id": 0,
                    "type_code": "short_answer",
                    "sort": 1,
                    "text": text_to_pt(stem, f"{qid}_stem", figure=figure, fig_url_prefix=self.fig_url_prefix),
                    "answer": text_to_pt(answer, f"{qid}_ans", figure=answer_figure, fig_url_prefix=self.fig_url_prefix),
                    "analysis": ana_pt,
                    "plain_text": plain,
                    "search_text": plain,
                    "text_is_rich": True,
                    "relationTags": [{"subject": {"id": self.subject_id, "name": self.subject_name}, "subject_tag": [{"node_id": 0, "node_name": node_name}]}],
                })

        self.items.append({
            "id": qid,
            "type": qtype,
            "content": content,
            "exercise": {
                "title": title,
                "subject_id": [self.subject_id],
                "type_id": type_id,
                "type": qtype,
                "item_list": item_list,
                "tag": [{"subject_id": self.subject_id, "tag_node_ids": []}],
                "business_title_map": [{"subject_id": self.subject_id, "title": seq}],
            },
            "_meta": {
                "id": qid,
                "section_key": section_key,
                "node_name": node_name,
                "seq": seq,
                "qnum": qnum,
                "page": page,
                "answer_page": answer_page,
                "level": level,
                "flags": fl,
                "dedup": None,
                "status": "pending",
                "note": "",
                "figure": figure,
                "page_base": self.page_base,
            },
        })

    def save(self, label: str, update_manifest: bool = True):
        items_path = os.path.join(self.ws_dir, "items.json")
        mcp_path = os.path.join(self.ws_dir, "mcp_import.json")

        nodes = []
        seen = set()
        for it in self.items:
            n = it["_meta"]["node_name"]
            if n not in seen:
                seen.add(n)
                nodes.append({"name": n})

        tag_tree = {
            "category_id": self.tag_category_id,
            "category_name": self.tag_category_name,
            "group_id": self.tag_group_id,
            "group_name": self.subject_name,
            "subject_id": self.subject_id,
            "subject_name": self.subject_name,
            "book_node": {
                "name": self.book_name,
                "children": [{"name": self.ch_title, "children": nodes}],
            },
        }

        with open(items_path, "w", encoding="utf-8") as f:
            json.dump({
                "source_pdf": self.source_pdf,
                "chapter": self.ch_title,
                "tag_tree": tag_tree,
                "items": self.items,
            }, f, ensure_ascii=False, indent=2)

        with open(mcp_path, "w", encoding="utf-8") as f:
            json.dump({
                "schema_target": "weixue-question-bank-线上 / question_import_submit",
                "tag_tree": tag_tree,
                "list": [
                    {
                        "type": it["type"],
                        "content": it["content"],
                        "exercise": {
                            **it["exercise"],
                            "item_list": [{k: v for k, v in sq.items() if k != "relationTags"} for sq in it["exercise"]["item_list"]],
                        },
                    }
                    for it in self.items
                ],
            }, f, ensure_ascii=False, indent=2)

        ds_id = f"{self.book_prefix}_{self.ws_sub}"
        if update_manifest:
            m_path = os.path.join(ROOT, "workspaces", "manifest.json")
            os.makedirs(os.path.dirname(m_path), exist_ok=True)
            manifest = {"datasets": []}
            if os.path.exists(m_path):
                with open(m_path, "r", encoding="utf-8") as f:
                    manifest = json.load(f)
            entry = {
                "id": ds_id,
                "label": label,
                "itemsUrl": f"/workspaces/{self.book_prefix}/{self.ws_sub}/items.json",
                "pagesBaseUrl": self.page_base,
                "storageKey": f"weixue_review_{ds_id}_v1",
            }
            datasets = [d for d in manifest.get("datasets", []) if d["id"] != ds_id]
            datasets.append(entry)
            manifest["datasets"] = datasets
            with open(m_path, "w", encoding="utf-8") as f:
                json.dump(manifest, f, ensure_ascii=False, indent=2)

        subq_total = sum(len(it["exercise"]["item_list"]) for it in self.items)
        print(f"[{ds_id}] Saved {len(self.items)} items ({subq_total} sub-questions) -> {items_path}")


def register_book_manifest(
    book_id: str,
    title: str,
    source_pdf_rel: str,
    subject_name: str,
    default_dataset: dict,
    chapter_datasets: list,
    total_pages: int,
    question_count: int,
    subquestion_count: int,
    figure_count: int,
    chapter_count: int,
    build_id: str,
    cover_url: str = None,
    series: str = "",
    category: str = "教材",
    online_count: int = None,
):
    """Register or update a document card entry + datasets in workspaces/manifest.json for the Home Page."""
    m_path = os.path.join(ROOT, "workspaces", "manifest.json")
    os.makedirs(os.path.dirname(m_path), exist_ok=True)
    manifest = {"documents": [], "datasets": []}
    if os.path.exists(m_path):
        with open(m_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)

    # Preserve existing onlineCount if caller didn't override it
    prev_doc = next((d for d in manifest.get("documents", []) if d.get("id") == book_id), None)
    if online_count is None and prev_doc:
        online_count = prev_doc.get("onlineCount")

    doc_entry = {
        "id": book_id,
        "title": title,
        "category": category,
        "series": series or os.path.dirname(source_pdf_rel.replace("\\", "/")).split("/")[-1] or title,
        "subject": subject_name,
        "sourcePdf": source_pdf_rel.replace("\\", "/"),
        "coverUrl": cover_url or f"/workspaces/{book_id}/pages_3x/p001.png",
        "defaultDatasetId": default_dataset["id"],
        "questionCount": question_count,
        "subQuestionCount": subquestion_count,
        "figureCount": figure_count,
        "chapterCount": chapter_count,
        "totalPages": total_pages,
        "onlineCount": online_count,
        "buildId": build_id,
        "chapters": [
            {"label": default_dataset.get("shortLabel", f"全书汇总 ({question_count}题)"), "datasetId": default_dataset["id"], "count": question_count},
            *[
                {"label": cd.get("shortLabel", cd["label"]), "datasetId": cd["id"], "count": cd.get("count", 0)}
                for cd in chapter_datasets
            ],
        ],
    }

    docs = [d for d in manifest.get("documents", []) if d.get("id") != book_id]
    docs.append(doc_entry)
    manifest["documents"] = docs

    # Update datasets list cleanly while keeping datasets from all other books
    incoming_ds = [
        {k: v for k, v in d.items() if k not in ("shortLabel", "count")}
        for d in [default_dataset, *chapter_datasets]
    ]
    incoming_ids = {d["id"] for d in incoming_ds}
    other_ds = [d for d in manifest.get("datasets", []) if d.get("id") not in incoming_ids]
    manifest["datasets"] = incoming_ds + other_ds

    with open(m_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    return m_path
