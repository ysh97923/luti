#!/usr/bin/env python3
"""Universal high-speed idempotent textbook sync pipeline (`sync_to_online.py`).

Features (unified from battle-tested 0.1.15 full-TR sync + single-book sync):
- Enforces 0.1.15 `CHECKS_REQUIRED` freshness & zero-hard-problem gate before touching online APIs.
- Dynamically resolves ALL exercise `type_id`s via `question_type_list` (never hardcodes `structured`).
- Unlimited-depth `chapter_import_tree` & recursive chapter tree indexing + live `chapter_list`/`tag_tree` fallback.
- Parallel 6-worker MD5-deduped OSS image upload with per-item `item_has_new_img` anti-skip guard.
- Parallel 8-worker `get-exercise-list` fetch with strict `pagination.total` completeness verification.
- Canonical live equality diff + JSON checkpoint resume (`sync/sync_checkpoint.json`).
- Parallel 12-worker `update-exercise` with automatic 4-worker transient-error retry pass.
- In-place `short_answer -> structured` upgrades AND clean create-replace fallback (`code=100025` / other type changes)
  recording replaced old IDs in `sync/replaced_old_ids.json`.
- Automatic `backbind_online_ids()` into `full_book_items.json`, module `items.json`, and `workspaces/manifest.json`.
- Supports single book (`--book`), multi-book (`--books`), targeted hotfixes (`--only-online-ids`, `--only-online-ids-file`,
  `--only-ids-file`), and pure-local backbind (`--backbind-only`).
- Dry-run by default; requires explicit `--execute` (and user confirmation per IRON RULE 0) to write online.
"""
from __future__ import annotations

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor, as_completed
import copy
import hashlib
import json
import os
import shutil
import sys
import threading
import time
from typing import Any

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SCRIPT_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from mcp_client import call_tool
from weixue_0115_rules import compact_portable_text, verify_fresh_checks
from weixue_builder import backbind_online_ids


def _item_chapter_key(ui: dict) -> str:
    """Resolve unlimited-depth chapter leaf key (`A::B::C...`) with 2-level backward compatibility."""
    m = ui.get("_meta") or {}
    sp = m.get("source_path") or (ui.get("source") or {}).get("path")
    if isinstance(sp, list) and len(sp) >= 2:
        parts = [str(x).strip() for x in sp if str(x).strip()]
        if len(parts) >= 2:
            return "::".join(parts)
    return f"{m['chapter_name']}::{m['section_name']}"


def _build_tree_payload(nodes: list, prefix: str = "") -> list:
    """Recursively build unlimited-depth chapter_import_tree payload with zero-padded marks."""
    out = []
    for idx, node in enumerate(nodes or [], 1):
        mark = f"{prefix}.{idx:02d}" if prefix else f"{idx:02d}"
        entry = {"name": node["name"], "mark": mark}
        children = node.get("children") or []
        if children:
            entry["children"] = _build_tree_payload(children, mark)
        out.append(entry)
    return out


def _index_chapter_tree(nodes: list, path_prefix: tuple = (), chapter_map: dict = None) -> dict:
    """Recursively index all nodes in an arbitrary-depth chapter tree by `::`-joined path."""
    if chapter_map is None:
        chapter_map = {}
    for node in nodes or []:
        cur_path = path_prefix + (str(node["name"]),)
        children = node.get("children") or []
        if not children:
            chapter_map.setdefault("::".join(cur_path), node["id"])
        else:
            _index_chapter_tree(children, cur_path, chapter_map)
    return chapter_map


def blocks_to_plain(blocks) -> str:
    lines = []
    for b in blocks or []:
        if not isinstance(b, dict):
            continue
        parts = []
        for c in b.get("children", []):
            if not isinstance(c, dict):
                continue
            if c.get("_type") == "span":
                parts.append(c.get("text", ""))
            elif c.get("_type") == "latexFormula":
                parts.append(c.get("latex", ""))
        txt = "".join(parts).strip()
        if txt:
            lines.append(txt)
    return "\n".join(lines)


def walk_images(nodes, out_set) -> None:
    if not isinstance(nodes, list):
        return
    for n in nodes:
        if isinstance(n, dict):
            if n.get("_type") == "image":
                src = n.get("src") or n.get("url")
                if src:
                    out_set.add(src)
            for v in n.values():
                if isinstance(v, (list, dict)):
                    walk_images(v if isinstance(v, list) else [v], out_set)


def _item_local_images(mcp: dict) -> set[str]:
    s: set[str] = set()
    walk_images(mcp.get("content", []), s)
    walk_images(mcp.get("instruction_json", []), s)
    for sq in (mcp.get("exercise") or {}).get("item_list") or []:
        walk_images(sq.get("text", []), s)
        walk_images(sq.get("answer", []), s)
        walk_images(sq.get("analysis", []), s)
        for opt in sq.get("options") or []:
            walk_images(opt.get("text", []), s)
    return s


def _collect_image_nodes(blocks: Any, out: list[dict]) -> None:
    if isinstance(blocks, list):
        for b in blocks:
            _collect_image_nodes(b, out)
    elif isinstance(blocks, dict):
        if blocks.get("_type") == "image":
            out.append(blocks)
        for v in blocks.values():
            if isinstance(v, (list, dict)):
                _collect_image_nodes(v, out)


def _try_reuse_live_production_urls(cur: dict, raw_mcp: dict, online_mcp: dict, *, caption_only_match: bool = False) -> int:
    """When an existing exercise has unchanged images (MD5 matched, same slot counts, and either
    caption-only diff or exact filename match against live caption), copy live permanent `/production/`
    OSS URLs directly to avoid re-uploading thousands of expired `/temp/` cache entries.
    Returns count of reused image URLs (>0 if entire item safely reused, else 0 without mutating online_mcp).
    """
    if not isinstance(cur, dict) or cur.get("type") != online_mcp.get("type"):
        return 0
    cur_il = (cur.get("exercise") or {}).get("item_list") or []
    raw_il = (raw_mcp.get("exercise") or {}).get("item_list") or []
    onl_il = (online_mcp.get("exercise") or {}).get("item_list") or []
    if not (len(cur_il) == len(raw_il) == len(onl_il)):
        return 0

    slot_triples = [
        (cur.get("content", []), raw_mcp.get("content", []), online_mcp.get("content", [])),
        (cur.get("instruction_json", []), raw_mcp.get("instruction_json", []), online_mcp.get("instruction_json", [])),
    ]
    for c_sq, r_sq, o_sq in zip(cur_il, raw_il, onl_il):
        if (c_sq.get("type_code") or cur.get("type")) != (o_sq.get("type_code") or online_mcp.get("type")):
            return 0
        for fk in ("text", "answer", "analysis"):
            slot_triples.append((c_sq.get(fk, []), r_sq.get(fk, []), o_sq.get(fk, [])))
        c_opts = c_sq.get("options") or []
        r_opts = r_sq.get("options") or []
        o_opts = o_sq.get("options") or []
        if not (len(c_opts) == len(r_opts) == len(o_opts)):
            return 0
        for co, ro, oo in zip(c_opts, r_opts, o_opts):
            slot_triples.append((co.get("text", []), ro.get("text", []), oo.get("text", [])))

    planned_copies: list[tuple[dict, str]] = []
    for c_blk, r_blk, o_blk in slot_triples:
        c_imgs: list[dict] = []
        r_imgs: list[dict] = []
        o_imgs: list[dict] = []
        _collect_image_nodes(c_blk, c_imgs)
        _collect_image_nodes(r_blk, r_imgs)
        _collect_image_nodes(o_blk, o_imgs)
        if not (len(c_imgs) == len(r_imgs) == len(o_imgs)):
            return 0
        for ci, ri, oi in zip(c_imgs, r_imgs, o_imgs):
            c_url = str(ci.get("src") or ci.get("url") or "")
            if "aliyuncs.com/" not in c_url or "/temp/" in c_url:
                return 0
            if not caption_only_match:
                r_src = str(ri.get("src") or ri.get("url") or "")
                r_bn = os.path.basename(r_src)
                c_cap = str(ci.get("caption") or "").strip()
                if c_cap:
                    if c_cap != r_bn:
                        return 0
                elif "vfix_" in r_bn:
                    return 0
            planned_copies.append((oi, c_url))

    if not planned_copies:
        return 0
    for oi, c_url in planned_copies:
        oi["src"] = c_url
        oi["asset"] = None
        if oi.get("caption"):
            oi["caption"] = ""
        oi.pop("_local_file", None)
    return len(planned_copies)


def replace_images(nodes, uploaded, *, strict: bool = True) -> int:
    if not isinstance(nodes, list):
        return 0
    cnt = 0
    for n in nodes:
        if isinstance(n, dict):
            if n.get("_type") == "image":
                src = n.get("src") or n.get("url")
                if src in uploaded:
                    n["src"] = uploaded[src]["url"]
                    n["asset"] = None
                    cnt += 1
                elif strict and isinstance(src, str) and src.startswith("/"):
                    raise RuntimeError(f"Unmapped local image: {src}")
                if n.get("caption"):
                    n["caption"] = ""
                if strict:
                    n.pop("_local_file", None)
            for v in n.values():
                if isinstance(v, (list, dict)):
                    cnt += replace_images(v if isinstance(v, list) else [v], uploaded, strict=strict)
    return cnt


def strip_local_answer_provenance(mcp_list) -> int:
    """Keep review provenance local; the online item schema rejects this field."""
    removed = 0
    for item in mcp_list:
        for part in item.get("exercise", {}).get("item_list", []):
            if "answer_provenance" in part:
                part.pop("answer_provenance")
                removed += 1
    return removed


def _norm_blocks(blocks: Any, ignore_oss_url: bool = False, ignore_caption: bool = False) -> list[Any]:
    """Canonical representation of Portable Text blocks for live equality comparison."""
    if not isinstance(blocks, list):
        return []
    out = []
    for b in blocks:
        if not isinstance(b, dict):
            continue
        bt = b.get("_type")
        if bt == "block":
            ch_out = []
            for c in b.get("children") or []:
                if not isinstance(c, dict):
                    continue
                ct = c.get("_type")
                if ct == "span":
                    t = c.get("text") or ""
                    mk = sorted(c.get("marks") or [])
                    if t or mk:
                        ch_out.append(("s", t, mk))
                elif ct == "latexFormula":
                    ch_out.append(("l", (c.get("latex") or "").strip(), c.get("displayMode") or "inline"))
                elif ct == "image":
                    u = c.get("src") or c.get("url") or ""
                    cap = "" if ignore_caption else (c.get("caption") or "").strip()
                    ch_out.append(("i", "OSS" if (ignore_oss_url and "aliyuncs.com/" in u) else u, cap))
                else:
                    ch_out.append((ct, str(c)[:80]))
            if ch_out:
                out.append(("b", ch_out))
        elif bt == "image":
            u = b.get("src") or b.get("url") or ""
            cap = "" if ignore_caption else (b.get("caption") or "").strip()
            out.append(("i", "OSS" if (ignore_oss_url and "aliyuncs.com/" in u) else u, cap))
        elif bt == "table":
            rows = []
            for r in b.get("rows") or []:
                cells = []
                for cell in r.get("cells") or []:
                    if isinstance(cell, dict):
                        cells.append((
                            cell.get("type") or "td",
                            int(cell.get("colspan") or 1),
                            int(cell.get("rowspan") or 1),
                            _norm_blocks(cell.get("content") or [], ignore_oss_url=ignore_oss_url, ignore_caption=ignore_caption),
                        ))
                rows.append(cells)
            out.append(("t", rows))
        else:
            out.append((bt, str(b)[:120]))
    return out


def _norm_exercise_signature(rec: dict[str, Any], is_online: bool = False, ignore_oss_url: bool = False, ignore_caption: bool = False) -> dict[str, Any]:
    """Compare live online exercise `cur` against prepared `new_mcp`."""
    ex = rec.get("exercise") or {}
    il = ex.get("item_list") or []
    id_or_key_to_idx: dict[Any, int] = {}
    for idx, sq in enumerate(il):
        if is_online and sq.get("id"):
            id_or_key_to_idx[int(sq["id"])] = idx
        elif not is_online and sq.get("item_key"):
            id_or_key_to_idx[str(sq["item_key"])] = idx

    items_sig = []
    for sq in il:
        tc = sq.get("type_code") or rec.get("type")
        parent_idx = None
        if is_online and int(sq.get("parent_id") or 0) > 0:
            parent_idx = id_or_key_to_idx.get(int(sq["parent_id"]))
        elif not is_online and sq.get("parent_key"):
            parent_idx = id_or_key_to_idx.get(str(sq["parent_key"]))
        elif not is_online and int(sq.get("parent_id") or 0) > 0:
            parent_idx = id_or_key_to_idx.get(int(sq["parent_id"]))

        opts_sig = [
            (bool(o.get("is_right")), _norm_blocks(o.get("text"), ignore_oss_url=ignore_oss_url, ignore_caption=ignore_caption))
            for o in (sq.get("options") or [])
        ]
        entry: dict[str, Any] = {
            "tc": tc,
            "t": _norm_blocks(sq.get("text"), ignore_oss_url=ignore_oss_url, ignore_caption=ignore_caption),
            "an": _norm_blocks(sq.get("answer"), ignore_oss_url=ignore_oss_url, ignore_caption=ignore_caption),
            "al": _norm_blocks(sq.get("analysis"), ignore_oss_url=ignore_oss_url, ignore_caption=ignore_caption),
        }
        if opts_sig:
            entry["opts"] = opts_sig
        if tc == "fill_blank":
            entry["blanks"] = [
                (str(b.get("name") or ""), str(b.get("answer") or ""))
                for b in (sq.get("blanks") or [])
                if isinstance(b, dict)
            ]
        if rec.get("type") == "structured":
            entry["lbl"] = str(sq.get("label") or "")
            entry["p"] = parent_idx
            entry["fs"] = sq.get("full_score")
            if is_online:
                m_idxs = sorted(
                    id_or_key_to_idx[int(mid)]
                    for mid in (sq.get("material_item_ids") or [])
                    if str(mid).isdigit() and int(mid) in id_or_key_to_idx
                )
            else:
                m_idxs = sorted(
                    id_or_key_to_idx[str(mk)]
                    for mk in (sq.get("material_keys") or [])
                    if str(mk) in id_or_key_to_idx
                )
            if m_idxs:
                entry["mats"] = m_idxs
        items_sig.append(entry)

    bt_list = ex.get("business_title_map") or []
    bt_val = str(bt_list[0].get("title") or "") if bt_list and isinstance(bt_list[0], dict) else ""

    return {
        "type": rec.get("type"),
        "bt": bt_val,
        "content": _norm_blocks(rec.get("content"), ignore_oss_url=ignore_oss_url, ignore_caption=ignore_caption),
        "items": items_sig,
    }


def can_update_inplace(old_type: str, new_type: str) -> bool:
    """Empirically verified: same-type AND `short_answer -> structured` update cleanly in-place."""
    return old_type == new_type or (old_type == "short_answer" and new_type == "structured")


def ensure_catalog(
    book_data: dict,
    subject_id: int,
    cv_name: str,
    qnum_group_id: int,
    qnum_parent_id: int,
    max_qnum: int,
    allow_create: bool,
    sync_dir: str | None = None,
) -> dict:
    # Fast-path fallback: if online_ids.json exists and caller did not request creation, still hydrate missing maps live
    cached_ids = {}
    if sync_dir:
        cid_p = os.path.join(sync_dir, "online_ids.json")
        if os.path.isfile(cid_p):
            try:
                cached_ids = json.load(open(cid_p, encoding="utf-8"))
            except Exception:
                cached_ids = {}

    cv_id = cached_ids.get("chapter_version_id")
    if not cv_id or allow_create:
        cv_list = call_tool("weixue-question-catalog-线上", "chapter_version_list", {"subject_id": subject_id}).get("data", [])
        cv = next((x for x in cv_list if x["name"] == cv_name), None)
        if not cv:
            if not allow_create:
                raise RuntimeError(f"Chapter version '{cv_name}' not found online. Pass --ensure-catalog to create it.")
            h = hashlib.md5(cv_name.encode("utf-8")).hexdigest()[:10]
            call_tool("weixue-question-catalog-线上", "chapter_version_create", {
                "subject_id": subject_id,
                "name": cv_name,
                "idempotencyKey": f"cv_{subject_id}_{h}_v1",
            })
            cv_list = call_tool("weixue-question-catalog-线上", "chapter_version_list", {"subject_id": subject_id}).get("data", [])
            cv = next((x for x in cv_list if x["name"] == cv_name), None)
        cv_id = cv["id"]

    chapter_map = cached_ids.get("chapter_map") or {}
    if not chapter_map or allow_create:
        existing_tree = call_tool("weixue-question-catalog-线上", "chapter_list", {
            "subject_id": subject_id,
            "chapter_version_id": str(cv_id),
        }).get("data", [])

        if not existing_tree:
            if not allow_create:
                raise RuntimeError(f"Chapter tree empty for cv_id={cv_id}. Pass --ensure-catalog to import chapter_tree.")
            tree_payload = _build_tree_payload(book_data["chapter_tree"])
            call_tool("weixue-question-catalog-线上", "chapter_import_tree", {
                "subject_id": subject_id,
                "subject_chapter_version_id": cv_id,
                "target_parent_id": 0,
                "position": "append",
                "tree": tree_payload,
                "idempotencyKey": f"ctree_{cv_id}_v1",
            })
            existing_tree = call_tool("weixue-question-catalog-线上", "chapter_list", {
                "subject_id": subject_id,
                "chapter_version_id": str(cv_id),
            }).get("data", [])
        chapter_map = _index_chapter_tree(existing_tree)

    for ui in book_data["items"]:
        ck = _item_chapter_key(ui)
        if ck not in chapter_map and ui.get("_meta", {}).get("online_chapter_id"):
            chapter_map[ck] = int(ui["_meta"]["online_chapter_id"])
        if ck not in chapter_map:
            raise RuntimeError(f"Chapter leaf '{ck}' missing online under cv_id={cv_id} ({cv_name})")

    def read_qnum_map():
        m_out = {}
        tt = call_tool("weixue-question-catalog-线上", "tag_tree", {"subject_id": subject_id})
        for cat in tt.get("data", []):
            for grp in cat.get("children", []):
                if grp["id"] == qnum_group_id or not m_out:
                    for node in grp.get("children", []):
                        if node["id"] == qnum_parent_id or grp["id"] != qnum_group_id:
                            for c in node.get("children", []):
                                cname = str(c.get("name", ""))
                                if cname.startswith("第") and cname.endswith("题"):
                                    m_out[cname] = c["id"]
        return m_out

    qnum_map = cached_ids.get("qnum_map") or {}
    needed = [n for n in range(1, max_qnum + 1) if f"第{n}题" not in qnum_map]
    if needed:
        qnum_map = read_qnum_map()
        needed = [n for n in range(1, max_qnum + 1) if f"第{n}题" not in qnum_map]
    if needed:
        if not allow_create:
            raise RuntimeError(f"Missing qnum tags online: {[f'第{n}题' for n in needed]}. Pass --ensure-catalog.")
        for n in needed:
            call_tool("weixue-question-catalog-线上", "tag_node_save", {
                "group_id": qnum_group_id,
                "parent_id": qnum_parent_id,
                "name": f"第{n}题",
                "mark": f"{n:02d}",
                "status": 0,
                "idempotencyKey": f"tag_qnum_{subject_id}_{n}_v1",
            })
        qnum_map = read_qnum_map()

    return {"chapter_version_id": int(cv_id), "chapter_map": chapter_map, "qnum_map": qnum_map}


def count_uncached_images(
    mcp_list: list,
    cache_path: str,
    fresh_temp_ttl: int | None = None,
    force_fresh: bool = False,
) -> tuple[int, set[str], dict]:
    uploaded = json.load(open(cache_path, "r", encoding="utf-8")) if os.path.exists(cache_path) else {}
    img_urls: set[str] = set()
    for it in mcp_list:
        walk_images(it.get("content", []), img_urls)
        walk_images(it.get("instruction_json", []), img_urls)
        for sq in it.get("exercise", {}).get("item_list", []):
            walk_images(sq.get("text", []), img_urls)
            walk_images(sq.get("answer", []), img_urls)
            walk_images(sq.get("analysis", []), img_urls)
            for opt in sq.get("options", []):
                walk_images(opt.get("text", []), img_urls)
    now = time.time()
    need_set: set[str] = set()
    for u in img_urls:
        if not u.startswith("/"):
            continue
        lp = os.path.join(ROOT, u.lstrip("/").replace("/", os.sep))
        if not os.path.isfile(lp):
            raise FileNotFoundError(f"Missing local image: {lp}")
        with open(lp, "rb") as f:
            md5 = hashlib.md5(f.read()).hexdigest()
        prev = uploaded.get(u)
        if force_fresh:
            need_set.add(u)
            continue
        if not (isinstance(prev, dict) and prev.get("md5") == md5 and prev.get("url")):
            need_set.add(u)
            continue
        if fresh_temp_ttl is not None and "/temp/" in str(prev.get("url") or ""):
            ts = float(prev.get("uploaded_at") or 0)
            if (now - ts) > fresh_temp_ttl:
                need_set.add(u)
    return len(img_urls), need_set, uploaded


def upload_all_images(
    book_id: str,
    mcp_list: list,
    cache_path: str,
    workers: int = 6,
    fresh_temp_ttl: int | None = None,
    force_fresh: bool = False,
) -> tuple[dict, set[str]]:
    """Parallel MD5-deduped OSS image upload; returns `(uploaded_map, newly_uploaded_url_set)`."""
    tot_imgs, need_set, uploaded = count_uncached_images(
        mcp_list, cache_path, fresh_temp_ttl=fresh_temp_ttl, force_fresh=force_fresh
    )
    upload_nonce = f"f{int(time.time()) % 1000000:06d}" if (force_fresh or fresh_temp_ttl is not None) else "ok"
    to_upload = []
    for u in sorted(need_set):
        lp = os.path.join(ROOT, u.lstrip("/").replace("/", os.sep))
        with open(lp, "rb") as f:
            raw = f.read()
        md5 = hashlib.md5(raw).hexdigest()
        ext = os.path.splitext(lp)[1].lower()
        mime = "image/png" if ext == ".png" else ("image/jpeg" if ext in (".jpg", ".jpeg") else "image/webp")
        b64 = base64.b64encode(raw).decode("ascii")
        to_upload.append((u, md5, mime, b64))

    print(f"[{book_id} Images] total={tot_imgs}, cached={tot_imgs - len(to_upload)}, upload_needed={len(to_upload)} (workers={workers})", flush=True)
    lock = threading.Lock()
    done_cnt = 0
    errors = []

    def one(item):
        u, md5, mime, b64 = item
        for attempt in range(7):
            try:
                suffix = "" if attempt == 0 else f"_r{attempt}_{int(time.time()) % 10000}"
                res = call_tool("weixue-question-authoring-线上", "question_asset_upload_image", {
                    "mimeType": mime,
                    "data": b64,
                    "idempotencyKey": f"{book_id}_img_{md5[:16]}_{upload_nonce}{suffix}",
                })
                if not res or not isinstance(res.get("data"), dict) or not res["data"].get("url"):
                    raise RuntimeError(f"Invalid upload response: {res}")
                return u, {"url": res["data"]["url"], "md5": md5, "uploaded_at": int(time.time()), "data": res["data"]}
            except Exception as e:
                if attempt == 6:
                    return u, RuntimeError(str(e))
                time.sleep(2.0 * (attempt + 1))

    if to_upload:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            for fut in as_completed([ex.submit(one, x) for x in to_upload]):
                u, r = fut.result()
                with lock:
                    if isinstance(r, Exception):
                        errors.append((u, str(r)))
                    else:
                        uploaded[u] = r
                        done_cnt += 1
                        if done_cnt % 50 == 0 or done_cnt == len(to_upload):
                            print(f"  [{book_id} Images] Uploaded {done_cnt}/{len(to_upload)}", flush=True)
                            with open(cache_path, "w", encoding="utf-8") as f:
                                json.dump(uploaded, f, ensure_ascii=False, indent=2)

    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(uploaded, f, ensure_ascii=False, indent=2)
    if errors:
        raise RuntimeError(f"[{book_id}] Image uploads failed ({len(errors)}): {errors[:5]}")
    return uploaded, need_set


def fetch_online_all(subject_id: int, cv_id: int, workers: int = 3) -> list:
    """Parallel fetch of all pages of get-exercise-list with strict `pagination.total` verification."""
    def fetch_page(page: int, min_expected: int = 1) -> dict:
        for attempt in range(10):
            try:
                res = call_tool("weixue-question-bank-线上", "question_bank_api_request", {
                    "method": "POST",
                    "path": "admin/resource/exercise/get-exercise-list",
                    "body": {"subject_id": subject_id, "chapter_version_id": cv_id, "page": page, "size": 100},
                })
                body = (res.get("data") or {}).get("body") or {}
                d = body.get("data")
                if isinstance(d, dict) and isinstance(d.get("list"), list) and len(d["list"]) >= min_expected:
                    return d
            except Exception:
                if attempt == 9:
                    raise
            time.sleep(2.5 * (attempt + 1))
        raise RuntimeError(f"Failed to fetch complete page {page} for cv_id={cv_id}")

    p1 = fetch_page(1, min_expected=0)
    if not isinstance(p1, dict):
        return []
    pag = p1.get("pagination") or {}
    total_pages = int(pag.get("total_pages") or 1)
    expected_total = int(pag.get("total") or len(p1.get("list") or []))
    by_page: dict[int, list] = {1: p1.get("list") or []}
    if total_pages > 1:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = {
                ex.submit(fetch_page, p, 100 if p < total_pages else 1): p
                for p in range(2, total_pages + 1)
            }
            for fut in as_completed(futs):
                p = futs[fut]
                by_page[p] = fut.result().get("list") or []

    seen: dict[int, dict] = {}
    for p in range(1, total_pages + 1):
        for o in by_page.get(p) or []:
            seen[int(o["id"])] = o
    if len(seen) < expected_total:
        for p in range(1, total_pages + 1):
            exp_p = 100 if p < total_pages else max(1, expected_total - 100 * (total_pages - 1))
            if len(by_page.get(p) or []) < exp_p:
                d = fetch_page(p, min_expected=exp_p)
                for o in d.get("list") or []:
                    seen[int(o["id"])] = o
    if len(seen) < expected_total:
        raise RuntimeError(f"Incomplete fetch for cv_id={cv_id}: got {len(seen)} unique items < pagination.total={expected_total}")
    return list(seen.values())


def resolve_online_type_map(subject_id: int) -> dict:
    """Dynamically query online exercise types and return `{code: id}` map (never hardcode structured type_id)."""
    try:
        res = call_tool("weixue-question-bank-线上", "question_type_list", {})
        out = {}
        for item in (res or {}).get("items") or []:
            if item.get("typeCode") and item.get("id"):
                out[str(item["typeCode"])] = int(item["id"])
        if out:
            return out
    except Exception:
        pass

    candidates = [
        ("POST", "admin/resource/exercise-type/list", {"subject_id": subject_id, "page": 1, "size": 200}),
        ("GET", "admin/resource/exercise-type/list", None),
        ("POST", "admin/resource/exercise/get-type-list", {"subject_id": subject_id}),
    ]
    for method, path, body in candidates:
        try:
            req = {"method": method, "path": path}
            if body is not None:
                req["body"] = body
            res = call_tool("weixue-question-bank-线上", "question_bank_api_request", req)
            data = (((res or {}).get("data") or {}).get("body") or {}).get("data")
            rows = data.get("list", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
            out = {}
            for r in rows:
                if isinstance(r, dict) and r.get("code") and r.get("id"):
                    out[str(r["code"])] = int(r["id"])
            if out:
                return out
        except Exception:
            continue
    return {}


def build_update_payload(oid: int, cur: dict, new_mcp: dict, subject_id: int) -> dict:
    cur_ex = cur["exercise"]
    old_items = cur_ex.get("item_list", [])
    new_ex = copy.deepcopy(new_mcp["exercise"])
    content = copy.deepcopy(new_mcp.get("content", []))
    is_structured = new_mcp.get("type") == "structured"

    key_to_online_id = {}
    old_by_id = {int(o["id"]): o for o in old_items if isinstance(o, dict) and o.get("id")}

    new_items = []
    for idx, sq in enumerate(new_ex["item_list"]):
        tc = sq["type_code"]
        matched_old = None
        if sq.get("id") and int(sq["id"]) in old_by_id and old_by_id[int(sq["id"])].get("type_code") == tc:
            matched_old = old_by_id[int(sq["id"])]
        elif idx < len(old_items) and old_items[idx].get("type_code") == tc:
            matched_old = old_items[idx]

        search_txt = sq.get("search_text") or sq.get("plain_text") or blocks_to_plain(sq.get("text", []))
        plain_txt = sq.get("plain_text") or blocks_to_plain(sq.get("text", []))

        if tc == "material":
            item_obj = {
                "sort": idx + 1,
                "type_code": "material",
                "text": sq.get("text", []),
                "text_is_rich": True,
                "search_text": search_txt,
            }
            if matched_old and matched_old.get("id"):
                item_obj["id"] = matched_old["id"]
                if sq.get("item_key"):
                    key_to_online_id[str(sq["item_key"])] = matched_old["id"]
            elif sq.get("item_key"):
                item_obj["item_key"] = str(sq["item_key"])
            new_items.append(item_obj)
            continue

        if tc == "question_stem":
            item_obj = {
                "sort": idx + 1,
                "type_code": "question_stem",
                "label": str(sq.get("label", "")),
                "text": sq.get("text", []),
                "text_is_rich": True,
                "search_text": search_txt,
            }
            if matched_old and matched_old.get("id"):
                item_obj["id"] = matched_old["id"]
                if sq.get("item_key"):
                    key_to_online_id[str(sq["item_key"])] = matched_old["id"]
            elif sq.get("item_key"):
                item_obj["item_key"] = str(sq["item_key"])
            if sq.get("parent_id") is not None:
                item_obj["parent_id"] = int(sq["parent_id"])
            elif sq.get("parent_key"):
                pk = str(sq["parent_key"])
                if pk in key_to_online_id:
                    item_obj["parent_id"] = key_to_online_id[pk]
                else:
                    item_obj["parent_key"] = pk
            elif matched_old and int(matched_old.get("parent_id") or 0) > 0:
                item_obj["parent_id"] = 0
            mat_ids = [int(x) for x in (sq.get("material_item_ids") or [])]
            mat_keys = []
            for mk in sq.get("material_keys") or []:
                mk_s = str(mk)
                if mk_s in key_to_online_id:
                    if key_to_online_id[mk_s] not in mat_ids:
                        mat_ids.append(key_to_online_id[mk_s])
                else:
                    mat_keys.append(mk_s)
            if mat_ids:
                item_obj["material_item_ids"] = mat_ids
            if mat_keys:
                item_obj["material_keys"] = mat_keys
            elif not mat_ids and ("material_item_ids" in sq or (matched_old and matched_old.get("material_item_ids"))):
                item_obj["material_item_ids"] = []
            new_items.append(item_obj)
            continue

        item_obj = {
            "sort": idx + 1,
            "type_code": tc,
            "text": sq.get("text", []),
            "answer": sq.get("answer", []),
            "analysis": sq.get("analysis", []),
            "search_text": search_txt,
            "plain_text": plain_txt,
        }
        if matched_old and matched_old.get("id"):
            item_obj["id"] = matched_old["id"]
            old_opts = matched_old.get("options", [])
        else:
            old_opts = []

        if is_structured:
            item_obj["text_is_rich"] = True
            if "label" in sq:
                item_obj["label"] = str(sq.get("label") or "")
            if sq.get("parent_id") is not None:
                item_obj["parent_id"] = int(sq["parent_id"])
            elif sq.get("parent_key"):
                pk = str(sq["parent_key"])
                if pk in key_to_online_id:
                    item_obj["parent_id"] = key_to_online_id[pk]
                else:
                    item_obj["parent_key"] = pk
            elif matched_old and int(matched_old.get("parent_id") or 0) > 0:
                item_obj["parent_id"] = 0

            mat_ids = [int(x) for x in (sq.get("material_item_ids") or [])]
            mat_keys = []
            for mk in sq.get("material_keys") or []:
                mk_s = str(mk)
                if mk_s in key_to_online_id:
                    if key_to_online_id[mk_s] not in mat_ids:
                        mat_ids.append(key_to_online_id[mk_s])
                else:
                    mat_keys.append(mk_s)
            if mat_ids:
                item_obj["material_item_ids"] = mat_ids
            if mat_keys:
                item_obj["material_keys"] = mat_keys
            elif not mat_ids and ("material_item_ids" in sq or (matched_old and matched_old.get("material_item_ids"))):
                item_obj["material_item_ids"] = []

            if "full_score" in sq:
                item_obj["full_score"] = sq["full_score"]
            elif matched_old and matched_old.get("full_score") is not None:
                item_obj["full_score"] = None

            if tc == "short_answer":
                if "marking_points" in sq:
                    old_mps = (matched_old.get("marking_points") or []) if matched_old else []
                    old_mp_by_key = {str(om.get("key") or ""): om for om in old_mps if isinstance(om, dict) and om.get("id")}
                    new_mps = []
                    for midx, mp in enumerate(sq["marking_points"]):
                        mp_c = copy.deepcopy(mp)
                        om = old_mp_by_key.get(str(mp_c.get("key") or ""))
                        if om is None and midx < len(old_mps) and isinstance(old_mps[midx], dict) and old_mps[midx].get("id"):
                            om = old_mps[midx]
                        if om and om.get("id"):
                            mp_c["id"] = om["id"]
                        new_mps.append(mp_c)
                    item_obj["marking_points"] = new_mps
                elif matched_old and matched_old.get("marking_points"):
                    item_obj["marking_points"] = []

            if tc == "fill_blank":
                if "blanks" in sq:
                    old_blanks = (matched_old.get("blanks") or []) if matched_old else []
                    old_blank_by_key = {str(ob.get("key") or ""): ob for ob in old_blanks if isinstance(ob, dict) and ob.get("id")}
                    new_blanks = []
                    for bidx, nb in enumerate(sq["blanks"]):
                        nb_c = copy.deepcopy(nb)
                        ob = old_blank_by_key.get(str(nb_c.get("key") or ""))
                        if ob is None and bidx < len(old_blanks) and isinstance(old_blanks[bidx], dict) and old_blanks[bidx].get("id"):
                            ob = old_blanks[bidx]
                        if ob and ob.get("id"):
                            nb_c["id"] = ob["id"]
                        new_blanks.append(nb_c)
                    item_obj["blanks"] = new_blanks
                if "instruction" in sq:
                    item_obj["instruction"] = sq["instruction"]

        if "options" in sq:
            new_opts = []
            for oidx, opt in enumerate(sq["options"]):
                o = {
                    "text": opt["text"],
                    "text_is_rich": True,
                    "search_text": opt.get("search_text", "") or blocks_to_plain(opt["text"]),
                    "type": opt.get("type", 0),
                    "is_right": bool(opt.get("is_right")),
                }
                if oidx < len(old_opts) and old_opts[oidx].get("id"):
                    o["id"] = old_opts[oidx]["id"]
                new_opts.append(o)
            item_obj["options"] = new_opts
        new_items.append(item_obj)

    ex_attr = copy.deepcopy(cur_ex.get("attribute") or {}) if isinstance(cur_ex.get("attribute"), dict) else {}
    if isinstance(new_ex.get("attribute"), dict):
        ex_attr.update(new_ex["attribute"])

    instr_json = new_mcp["instruction_json"] if "instruction_json" in new_mcp else cur.get("instruction_json", [])
    instr_text = (
        new_mcp["instruction_text"]
        if "instruction_text" in new_mcp
        else (blocks_to_plain(instr_json) if "instruction_json" in new_mcp else cur.get("instruction_text", ""))
    )

    return {
        "material_title": new_mcp.get("material_title", cur.get("material_title", "")),
        "attachment_title": cur.get("attachment_title", []),
        "type": new_mcp["type"],
        "origin_content": cur.get("origin_content", ""),
        "content": content,
        "search_text": blocks_to_plain(content),
        "instruction_text": instr_text,
        "instruction_json": instr_json,
        "attribute": {},
        "exercise": {
            "id": oid,
            "type_id": new_ex["type_id"],
            "type": new_ex["type"],
            "title": new_ex["title"],
            "mark": cur_ex.get("mark", ""),
            "business_title_map": new_ex["business_title_map"],
            "business_pic_map": [],
            "subject_id": [subject_id],
            "tag": new_ex["tag"],
            "attribute": ex_attr,
            "item_list": new_items,
        },
    }


def _sanitize_import_item(item_p: dict) -> dict:
    """Strictly conform payload to MCP `question_import_submit` JSON Schema (especially `structured` additionalProperties=false)."""
    item_p = copy.deepcopy(item_p)
    ex = item_p.get("exercise") or {}
    ex.pop("content", None)
    if item_p.get("type") != "structured":
        for sq_p in ex.get("item_list") or []:
            sq_p.pop("id", None)
        return item_p

    top_allow = {
        "attachment_title", "attribute", "content", "exercise",
        "instruction_json", "instruction_text", "material_attachment",
        "material_title", "origin_content", "search_text", "type",
    }
    item_p = {k: v for k, v in item_p.items() if k in top_allow}
    ex_allow = {
        "business_pic_map", "business_title_map", "item_list",
        "subject_id", "summary_title", "tag", "title", "type", "type_id",
    }
    ex = {k: v for k, v in ex.items() if k in ex_allow}

    def _clean_opt(o: dict, oidx: int) -> dict:
        out_o = {
            "text": o.get("text", []),
            "text_is_rich": bool(o.get("text_is_rich", True)),
            "search_text": str(o.get("search_text") or blocks_to_plain(o.get("text", []))),
            "is_right": bool(o.get("is_right", False)),
            "sort": int(o.get("sort") if o.get("sort") is not None else oidx),
        }
        return out_o

    clean_il = []
    for idx, sq in enumerate(ex.get("item_list") or [], 1):
        tc = str(sq.get("type_code") or "")
        stxt = str(sq.get("search_text") or sq.get("plain_text") or blocks_to_plain(sq.get("text", [])))
        base = {
            "sort": int(sq.get("sort") or idx),
            "type_code": tc,
            "text": sq.get("text", []),
            "text_is_rich": True,
            "search_text": stxt,
        }
        if tc == "material":
            base["item_key"] = str(sq["item_key"])
        elif tc == "question_stem":
            base["item_key"] = str(sq["item_key"])
            if sq.get("label"):
                base["label"] = str(sq["label"])
            if sq.get("material_keys"):
                base["material_keys"] = [str(x) for x in sq["material_keys"]]
        elif tc in ("single_choice", "multiple_choice"):
            if sq.get("label"):
                base["label"] = str(sq["label"])
            if sq.get("parent_key"):
                base["parent_key"] = str(sq["parent_key"])
            if sq.get("material_keys"):
                base["material_keys"] = [str(x) for x in sq["material_keys"]]
            if sq.get("full_score") is not None:
                base["full_score"] = sq["full_score"]
            if sq.get("analysis"):
                base["analysis"] = sq["analysis"]
            clean_opts = [_clean_opt(o, oi) for oi, o in enumerate(sq.get("options") or [], 1)]
            base["options"] = clean_opts
            base["answer"] = [copy.deepcopy(o) for o in clean_opts if o["is_right"]]
        elif tc == "fill_blank":
            if sq.get("label"):
                base["label"] = str(sq["label"])
            if sq.get("parent_key"):
                base["parent_key"] = str(sq["parent_key"])
            if sq.get("material_keys"):
                base["material_keys"] = [str(x) for x in sq["material_keys"]]
            if sq.get("full_score") is not None:
                base["full_score"] = sq["full_score"]
            if sq.get("instruction"):
                base["instruction"] = str(sq["instruction"])
            if sq.get("analysis"):
                base["analysis"] = sq["analysis"]
            clean_blanks = []
            for bi, b in enumerate(sq.get("blanks") or [], 1):
                ans_s = str(b.get("answer") or "").strip()
                acc = [str(x).strip() for x in (b.get("accepted_answers") or []) if str(x).strip()]
                if not acc and ans_s:
                    acc = [ans_s]
                acc = list(dict.fromkeys(acc))
                clean_blanks.append({
                    "key": str(b.get("key") or f"b{bi}"),
                    "name": str(b.get("name") or f"填空 {bi}"),
                    "answer": ans_s,
                    "accepted_answers": acc,
                })
            base["blanks"] = clean_blanks
        elif tc == "short_answer":
            if sq.get("label"):
                base["label"] = str(sq["label"])
            if sq.get("parent_key"):
                base["parent_key"] = str(sq["parent_key"])
            if sq.get("material_keys"):
                base["material_keys"] = [str(x) for x in sq["material_keys"]]
            if sq.get("full_score") is not None:
                base["full_score"] = sq["full_score"]
            if sq.get("answer") is not None:
                base["answer"] = sq["answer"]
            if sq.get("analysis"):
                base["analysis"] = sq["analysis"]
            if sq.get("marking_points"):
                base["marking_points"] = [
                    {"key": str(mp["key"]), "text": str(mp["text"]), "score": mp["score"]}
                    for mp in sq["marking_points"]
                ]
        clean_il.append(base)
    ex["item_list"] = clean_il
    item_p["exercise"] = ex
    return item_p


def sync_single_book(book_id: str, args: argparse.Namespace, type_map: dict) -> dict:
    t0 = time.time()
    ws_dir = os.path.join(ROOT, "workspaces", book_id)
    if args.backbind_only:
        res = backbind_online_ids(ws_dir, sync_modules=True, update_manifest=not args.skip_manifest)
        if res.get("skipped"):
            raise SystemExit(f"[Backbind] Skipped {book_id}: {res.get('reason')}")
        print(f"[Backbind] {book_id}: cv_id={res['cv_id']}, full={res['bound']}/{res['total']}, modules={len(res['modules'])}")
        return res

    sync_dir = os.path.join(ws_dir, "sync")
    os.makedirs(sync_dir, exist_ok=True)

    if not args.allow_stale_checks:
        chk = verify_fresh_checks(ws_dir)
        if not chk.get("ok"):
            raise SystemExit(f"[{book_id} {chk.get('code', 'CHECKS_REQUIRED')}] {chk.get('message')}")
        print(f"[{book_id} Checks] Verified fresh fingerprint={chk['fingerprint']} (hardCount=0)", flush=True)

    with open(os.path.join(ws_dir, "full_book_items.json"), "r", encoding="utf-8") as f:
        book_data = json.load(f)
    with open(os.path.join(ws_dir, "full_book_mcp_import.json"), "r", encoding="utf-8") as f:
        mcp_data = json.load(f)

    quality_gate = book_data.get("quality_gate", {})
    if quality_gate and not quality_gate.get("ready_for_sync", False):
        raise SystemExit(f"[{book_id}] Quality gate blocked: resolve quality_report.json before online sync.")

    cv_name = args.chapter_version or book_data.get("chapter_version")
    max_qnum = max(int(it["_meta"]["qnum"]) for it in book_data["items"])
    online_ids = ensure_catalog(
        book_data, args.subject_id, cv_name, args.qnum_group_id, args.qnum_parent_id, max_qnum,
        args.ensure_catalog, sync_dir=sync_dir,
    )
    with open(os.path.join(sync_dir, "online_ids.json"), "w", encoding="utf-8") as f:
        json.dump(online_ids, f, ensure_ascii=False, indent=2)
    cv_id = online_ids["chapter_version_id"]
    inv_ch = {v: k for k, v in online_ids["chapter_map"].items()}
    print(f"[{book_id} Catalog] cv_id={cv_id} ({cv_name}), leaves={len(online_ids['chapter_map'])}, qnum_tags={len(online_ids['qnum_map'])}", flush=True)

    # Check / upload images (dry-run never uploads; --execute uploads in parallel and marks item_has_new_img)
    # When targeted filters are given, restrict image uploads to targeted items only.
    img_mcp_subset = mcp_data["list"]
    pre_only_lids = set(json.load(open(args.only_ids_file, encoding="utf-8"))) if args.only_ids_file else None
    pre_only_oids: set[int] | None = None
    if args.only_online_ids:
        pre_only_oids = {int(x.strip()) for x in args.only_online_ids.split(",") if x.strip()}
    if args.only_online_ids_file:
        pre_only_oids = (pre_only_oids or set()) | {int(x) for x in json.load(open(args.only_online_ids_file, encoding="utf-8"))}
    if pre_only_lids is not None or pre_only_oids is not None:
        img_mcp_subset = [
            mcp for ui, mcp in zip(book_data["items"], mcp_data["list"])
            if (pre_only_lids is None or ui["id"] in pre_only_lids)
            and (pre_only_oids is None or (ui.get("_meta", {}).get("online_id") and int(ui["_meta"]["online_id"]) in pre_only_oids))
        ] or mcp_data["list"]

    img_cache_p = os.path.join(sync_dir, "uploaded_images.json")
    fresh_ttl = 1800 if getattr(args, "fresh_images", False) else None
    tot_imgs, need_img_set, cached_uploaded = count_uncached_images(
        img_mcp_subset, img_cache_p, fresh_temp_ttl=fresh_ttl, force_fresh=bool(getattr(args, "fresh_images", False))
    )
    if args.execute and need_img_set:
        uploaded, newly_uploaded = upload_all_images(
            book_id, img_mcp_subset, img_cache_p, workers=6,
            fresh_temp_ttl=fresh_ttl, force_fresh=bool(getattr(args, "fresh_images", False)),
        )
    else:
        uploaded, newly_uploaded = cached_uploaded, set(need_img_set)
        if need_img_set:
            print(f"[{book_id} Images] (dry-run) total={tot_imgs}, cached={tot_imgs - len(need_img_set)}, upload_needed={len(need_img_set)}", flush=True)

    item_has_new_img: list[bool] = [
        bool(_item_local_images(m) & newly_uploaded) for m in mcp_data["list"]
    ]

    # Prepare mcp_online payload
    mcp_online = copy.deepcopy(mcp_data)
    if args.structured_type_id:
        type_map = {**type_map, "structured": args.structured_type_id}
    if any(it.get("type") == "structured" for it in mcp_online["list"]) and "structured" not in type_map:
        raise RuntimeError(
            "Dataset contains 'structured' exercises, and online query by code='structured' returned none. "
            "Pass --structured-type-id <id> or verify online exercise_type migration."
        )

    removed_prov = strip_local_answer_provenance(mcp_online["list"])
    if removed_prov:
        print(f"[{book_id} Payload] Kept {removed_prov} answer_provenance records local", flush=True)
    compact_portable_text(mcp_online["list"], force_inline_latex=True)

    for ui, mcp in zip(book_data["items"], mcp_online["list"]):
        mcp.pop("source", None)
        m = ui["_meta"]
        ch_id = online_ids["chapter_map"][_item_chapter_key(ui)]
        tag_id = online_ids["qnum_map"][f"第{int(m['qnum'])}题"]
        seq = str(m.get("seq") or f"{int(m['qnum']):02d}")
        ex = mcp["exercise"]
        ex.pop("content", None)
        if mcp["type"] in type_map:
            ex["type_id"] = type_map[mcp["type"]]
        ex["type"] = mcp["type"]
        ex["tag"] = [{"subject_id": args.subject_id, "chapter_id": [ch_id], "knowledge_point_id": [], "tag_node_ids": [tag_id]}]
        ex["business_title_map"] = [{"subject_id": args.subject_id, "title": seq}]
        ex["business_pic_map"] = []
        strict_img = bool(args.execute)
        replace_images(mcp.get("content", []), uploaded, strict=strict_img)
        replace_images(mcp.get("instruction_json", []), uploaded, strict=strict_img)
        if mcp.get("content") and not mcp.get("search_text"):
            st = blocks_to_plain(mcp["content"])
            if st:
                mcp["search_text"] = st
        for sq in ex.get("item_list", []):
            if sq.get("type_code") not in ("question_stem", "material"):
                ptxt = sq.get("plain_text") or blocks_to_plain(sq.get("text", []))
                sq.setdefault("plain_text", ptxt)
                sq.setdefault("search_text", sq.get("search_text") or ptxt)
            replace_images(sq.get("text", []), uploaded, strict=strict_img)
            replace_images(sq.get("answer", []), uploaded, strict=strict_img)
            replace_images(sq.get("analysis", []), uploaded, strict=strict_img)
            for opt in sq.get("options", []):
                replace_images(opt.get("text", []), uploaded, strict=strict_img)
                if "text_json" in opt:
                    replace_images(opt["text_json"], uploaded, strict=strict_img)

    if args.execute:
        with open(os.path.join(ws_dir, "full_book_mcp_import_online.json"), "w", encoding="utf-8") as f:
            json.dump(mcp_online, f, ensure_ascii=False, indent=2)

    # Parallel live fetch with completeness check
    online_items = fetch_online_all(args.subject_id, cv_id, workers=3)
    cur_by_id = {int(o["id"]): o for o in online_items}

    # Load existing online_id_map & checkpoint
    omap_p = os.path.join(sync_dir, "online_id_map.json")
    omap_by_lid = {}
    if os.path.isfile(omap_p):
        for row in json.load(open(omap_p, encoding="utf-8")):
            if isinstance(row, dict) and row.get("local_id") and row.get("online_id"):
                omap_by_lid[row["local_id"]] = int(row["online_id"])

    ckpt_p = os.path.join(sync_dir, "sync_checkpoint.json")
    if args.reset_checkpoint and os.path.isfile(ckpt_p):
        os.remove(ckpt_p)
    ckpt = json.load(open(ckpt_p, encoding="utf-8")) if os.path.isfile(ckpt_p) else {"done": {}, "replaced": {}}
    done_map: dict[str, str] = ckpt.setdefault("done", {})
    replaced_map: dict[str, dict] = ckpt.setdefault("replaced", {})

    # Optional target filters
    only_lids = set(json.load(open(args.only_ids_file, encoding="utf-8"))) if args.only_ids_file else None
    only_oids: set[int] | None = None
    if args.only_online_ids:
        only_oids = {int(x.strip()) for x in args.only_online_ids.split(",") if x.strip()}
    if args.only_online_ids_file:
        raw_oids = json.load(open(args.only_online_ids_file, encoding="utf-8"))
        only_oids = (only_oids or set()) | {int(x) for x in raw_oids}
    has_explicit_filter = bool(only_lids or only_oids)

    # Match local items -> existing online IDs (prefer bound online_id / map, fallback to chapter+seq)
    online_by_key = {}
    for o in online_items:
        ex = o["exercise"]
        sec = inv_ch.get(ex["tag"][0]["chapter_id"][0])
        bt = ex["business_title_map"][0]["title"]
        online_by_key.setdefault((sec, bt), []).append(int(o["id"]))

    used_oids: set[int] = set()
    inplace_jobs: list[tuple[int, int, str, str]] = []
    create_jobs: list[tuple[int, int | None, str, str, str]] = []
    skip_ckpt = 0
    skip_identical = 0

    for ridx, (ui, mcp) in enumerate(zip(book_data["items"], mcp_online["list"])):
        lid = ui["id"]
        sig_hash = _norm_exercise_signature(mcp, is_online=False, ignore_oss_url=True)
        ph = hashlib.sha256(json.dumps(sig_hash, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:20]

        oid = None
        if lid in replaced_map:
            oid = int(replaced_map[lid]["new_online_id"])
        elif lid in omap_by_lid:
            oid = omap_by_lid[lid]
        elif ui.get("_meta", {}).get("online_id"):
            oid = int(ui["_meta"]["online_id"])
        else:
            cands = [x for x in online_by_key.get((_item_chapter_key(ui), str(ui["_meta"]["seq"])), []) if x not in used_oids]
            if cands:
                # Prefer same-type match first
                same_t = [x for x in cands if cur_by_id.get(x, {}).get("type") == mcp["type"]]
                oid = same_t[0] if same_t else cands[0]

        if oid is not None:
            used_oids.add(oid)

        if only_lids is not None and lid not in only_lids:
            continue
        if only_oids is not None and (oid is None or oid not in only_oids):
            continue

        if (
            not args.no_diff_skip
            and not has_explicit_filter
            and not item_has_new_img[ridx]
            and done_map.get(lid) == ph
            and oid is not None
            and oid in cur_by_id
            and cur_by_id[oid].get("type") == mcp["type"]
        ):
            skip_ckpt += 1
            continue

        if oid is None or oid not in cur_by_id:
            if oid is not None:
                try:
                    g = call_tool("weixue-question-bank-线上", "question_bank_api_request", {
                        "method": "GET",
                        "path": "admin/resource/exercise/get-exercise",
                        "query": {"id": oid},
                    })
                    gdata = ((g.get("data") or {}).get("body") or {}).get("data")
                    if isinstance(gdata, dict) and int(gdata.get("id") or 0) == oid:
                        cur_by_id[oid] = gdata
                except Exception:
                    pass
            if oid is None or oid not in cur_by_id:
                if not has_explicit_filter:
                    create_jobs.append((ridx, oid, lid, "missing", ph))
                continue

        cur = cur_by_id[oid]
        old_type = str(cur.get("type") or "")
        new_type = str(mcp.get("type") or "")

        if not can_update_inplace(old_type, new_type):
            create_jobs.append((ridx, oid, lid, old_type, ph))
            continue

        if (
            not args.no_diff_skip
            and not has_explicit_filter
            and old_type == new_type
            and not item_has_new_img[ridx]
            and _norm_exercise_signature(cur, is_online=True, ignore_oss_url=True) == _norm_exercise_signature(mcp, is_online=False, ignore_oss_url=True)
        ):
            skip_identical += 1
            if args.execute:
                done_map[lid] = ph
            continue

        inplace_jobs.append((ridx, oid, lid, ph))

    sa_to_st = sum(1 for ridx, oid, _, _ in inplace_jobs if cur_by_id[oid].get("type") != mcp_online["list"][ridx]["type"])
    print(
        f"[{book_id} Plan] online_existing={len(online_items)} local={len(book_data['items'])} "
        f"| skip_ckpt={skip_ckpt} skip_ident={skip_identical} "
        f"| updates={len(inplace_jobs)} (sa->struct={sa_to_st}) | creates={len(create_jobs)}",
        flush=True,
    )
    if not args.execute:
        print(f"[{book_id}] Dry run complete. Pass --execute to write to online MCP.", flush=True)
        return {"book": book_id, "dry_run": True, "updates": len(inplace_jobs), "creates": len(create_jobs)}

    # Fast-path permanent URL reuse: for unchanged-image updates (e.g. caption/text/metadata edits),
    # copy live permanent `/production/` OSS URLs directly from `cur` so we don't needlessly re-upload
    # thousands of expired `/temp/` cache entries.
    reused_ridxs: set[int] = set()
    reused_imgs_total = 0
    for ridx, oid, lid, ph in inplace_jobs:
        if not item_has_new_img[ridx] and oid in cur_by_id:
            cur_obj = cur_by_id[oid]
            onl_obj = mcp_online["list"][ridx]
            cap_only = (
                _norm_exercise_signature(cur_obj, is_online=True, ignore_oss_url=True, ignore_caption=True)
                == _norm_exercise_signature(onl_obj, is_online=False, ignore_oss_url=True, ignore_caption=True)
            )
            rc = _try_reuse_live_production_urls(cur_obj, mcp_data["list"][ridx], onl_obj, caption_only_match=cap_only)
            if rc > 0:
                reused_ridxs.add(ridx)
                reused_imgs_total += rc
    if reused_ridxs:
        print(f"[{book_id} Images] Reused {reused_imgs_total} permanent /production/ OSS URL(s) across {len(reused_ridxs)} unchanged-image item(s)", flush=True)

    # Surgical refresh: re-upload ONLY expired `/temp/` OSS images referenced by actual write targets
    # whose images were NOT safely reused from live `/production/` URLs.
    target_ridxs = sorted(({j[0] for j in inplace_jobs} - reused_ridxs) | {j[0] for j in create_jobs})
    if target_ridxs:
        target_raw_mcps = [mcp_data["list"][ri] for ri in target_ridxs]
        _, expired_need, _ = count_uncached_images(
            target_raw_mcps, img_cache_p, fresh_temp_ttl=1800, force_fresh=False
        )
        if expired_need:
            old_url_by_local = {u: (uploaded.get(u) or {}).get("url") for u in expired_need}
            print(f"[{book_id} Images] Refreshing {len(expired_need)} expired /temp/ image(s) for {len(target_ridxs)} target item(s)...", flush=True)
            uploaded, refreshed_set = upload_all_images(
                book_id, target_raw_mcps, img_cache_p, workers=6,
                fresh_temp_ttl=1800, force_fresh=False,
            )
            url_remap = {
                old_url_by_local[u]: {"url": uploaded[u]["url"]}
                for u in refreshed_set
                if old_url_by_local.get(u) and u in uploaded and uploaded[u].get("url")
            }
            if url_remap:
                for ri in target_ridxs:
                    tm = mcp_online["list"][ri]
                    replace_images(tm.get("content", []), url_remap, strict=False)
                    replace_images(tm.get("instruction_json", []), url_remap, strict=False)
                    for sq in (tm.get("exercise") or {}).get("item_list") or []:
                        replace_images(sq.get("text", []), url_remap, strict=False)
                        replace_images(sq.get("answer", []), url_remap, strict=False)
                        replace_images(sq.get("analysis", []), url_remap, strict=False)
                        for opt in sq.get("options") or []:
                            replace_images(opt.get("text", []), url_remap, strict=False)
                            if "text_json" in opt:
                                replace_images(opt["text_json"], url_remap, strict=False)
                with open(os.path.join(ws_dir, "full_book_mcp_import_online.json"), "w", encoding="utf-8") as f:
                    json.dump(mcp_online, f, ensure_ascii=False, indent=2)

    run_tag = time.strftime("%Y%m%d_%H%M%S")
    upd_ok = 0
    upd_fail = []
    fallback_creates = []
    lock = threading.Lock()
    t_upd = time.time()

    def run_upd(job):
        ridx, oid_num, lid, ph = job
        new_mcp = mcp_online["list"][ridx]
        for attempt in range(4):
            try:
                cur = cur_by_id.get(oid_num) if attempt == 0 else None
                if cur is None:
                    cur = call_tool("weixue-question-bank-线上", "question_bank_api_request", {
                        "method": "GET",
                        "path": "admin/resource/exercise/get-exercise",
                        "query": {"id": oid_num},
                    })["data"]["body"]["data"]
                payload = build_update_payload(oid_num, cur, new_mcp, args.subject_id)
                res = call_tool("weixue-question-bank-线上", "question_bank_api_request", {
                    "method": "POST",
                    "path": "admin/resource/exercise/update-exercise",
                    "body": {"data": payload},
                    "idempotencyKey": f"{book_id}_upd_{oid_num}_{ph[:8]}_{run_tag}_a{attempt}",
                })
                body = (res.get("data") or {}).get("body") or {}
                code = body.get("code")
                if res.get("state") == "succeeded" and code == 0:
                    return ridx, oid_num, lid, ph, None, 0
                if code == 100025:
                    return ridx, oid_num, lid, ph, f"100025:{body.get('msg') or body.get('message')}", 100025
                raise RuntimeError(f"code={code} msg={body.get('msg') or body.get('message')}")
            except Exception as e:
                if attempt == 3:
                    return ridx, oid_num, lid, ph, str(e)[:200], -1
                time.sleep(1.5 * (attempt + 1))
        return ridx, oid_num, lid, ph, "unreachable", -1

    if inplace_jobs and not args.skip_updates:
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            for fut in as_completed([ex.submit(run_upd, j) for j in inplace_jobs]):
                ridx, oid_num, lid, ph, err, code = fut.result()
                with lock:
                    if err is None:
                        upd_ok += 1
                        done_map[lid] = ph
                    elif code == 100025:
                        fallback_creates.append((ridx, oid_num, lid, str(cur_by_id.get(oid_num, {}).get("type") or ""), ph))
                    else:
                        upd_fail.append((oid_num, lid, err))
                    done_n = upd_ok + len(upd_fail) + len(fallback_creates)
                    if done_n % 100 == 0 or done_n == len(inplace_jobs):
                        rate = done_n / max(0.1, time.time() - t_upd)
                        print(f"  [{book_id} Updates] {done_n}/{len(inplace_jobs)} (ok={upd_ok}, fail={len(upd_fail)}, fb100025={len(fallback_creates)}) | {rate:.1f}/s", flush=True)
                        with open(ckpt_p, "w", encoding="utf-8") as f:
                            json.dump(ckpt, f, ensure_ascii=False)
        if upd_fail:
            print(f"[{book_id}] Retrying {len(upd_fail)} transient failure(s) at workers=4...", flush=True)
            run_tag = f"{run_tag}_rt"
            retry_oids = {x[0] for x in upd_fail}
            retry_jobs = [j for j in inplace_jobs if j[1] in retry_oids]
            upd_fail = []
            with ThreadPoolExecutor(max_workers=4) as ex:
                for fut in as_completed([ex.submit(run_upd, j) for j in retry_jobs]):
                    ridx, oid_num, lid, ph, err, code = fut.result()
                    if err is None:
                        upd_ok += 1
                        done_map[lid] = ph
                    elif code == 100025:
                        fallback_creates.append((ridx, oid_num, lid, str(cur_by_id.get(oid_num, {}).get("type") or ""), ph))
                    else:
                        upd_fail.append((oid_num, lid, err))
            with open(ckpt_p, "w", encoding="utf-8") as f:
                json.dump(ckpt, f, ensure_ascii=False)
        if upd_fail:
            raise RuntimeError(f"[{book_id}] Updates failed ({len(upd_fail)}): {upd_fail[:5]}")
    elif args.skip_updates and inplace_jobs:
        print(f"  [{book_id} Updates] Skipped {len(inplace_jobs)} existing items (--skip-updates)", flush=True)

    # Execute creates in batches of 50 with automatic transient-failure retry
    all_creates = list(create_jobs) + list(fallback_creates)
    create_ok = 0
    if all_creates:
        batches = [all_creates[k : k + 50] for k in range(0, len(all_creates), 50)]
        for b_idx, batch in enumerate(batches, 1):
            pending = list(batch)
            last_fail = []
            for retry in range(5):
                payload_list = [_sanitize_import_item(mcp_online["list"][j[0]]) for j in pending]
                task_id = None
                last_sub = None
                for sub_try in range(4):
                    ikey = f"{book_id}_create_{run_tag}_b{b_idx:03d}_r{retry}_s{sub_try}"
                    try:
                        last_sub = call_tool("weixue-question-bank-线上", "question_import_submit", {
                            "list": payload_list,
                            "idempotencyKey": ikey,
                        })
                        task_id = (last_sub.get("data") or {}).get("task_id") if isinstance(last_sub, dict) else None
                        if task_id:
                            break
                    except Exception as e:
                        last_sub = str(e)
                    time.sleep(2.5 * (sub_try + 1))
                if not task_id:
                    raise RuntimeError(f"[{book_id}] Batch {b_idx} submit returned no task_id: {last_sub}")
                st_data = {}
                for _ in range(150):
                    time.sleep(2)
                    try:
                        st = call_tool("weixue-question-bank-线上", "question_import_status", {"task_id": task_id})
                        st_data = st.get("data") or {}
                        if st_data.get("status") not in (None, "pending", "processing"):
                            break
                    except Exception:
                        continue
                succ = st_data.get("success_list") or []
                fail = st_data.get("fail_list") or []
                for srow in succ:
                    i_p = srow.get("index")
                    new_oid = srow.get("exercise_id") or srow.get("id") or srow.get("question_id")
                    if isinstance(i_p, int) and 0 <= i_p < len(pending) and new_oid:
                        ridx, old_oid, lid, old_t, ph = pending[i_p]
                        if old_oid:
                            replaced_map[lid] = {
                                "book": book_id,
                                "local_id": lid,
                                "old_online_id": old_oid,
                                "new_online_id": int(new_oid),
                                "old_type": old_t,
                                "new_type": mcp_online["list"][ridx]["type"],
                            }
                        done_map[lid] = ph
                create_ok += len(succ)
                last_fail = fail
                with open(ckpt_p, "w", encoding="utf-8") as f:
                    json.dump(ckpt, f, ensure_ascii=False)
                if not fail:
                    pending = []
                    break
                failed_local = [pending[f["index"]] for f in fail if isinstance(f.get("index"), int) and 0 <= f["index"] < len(pending)]
                if not failed_local:
                    break
                print(f"  [{book_id} Creates] Batch {b_idx}/{len(batches)} retry {retry + 1}: {len(failed_local)} fail(s)", flush=True)
                pending = failed_local
                time.sleep(2.5)
            print(f"  [{book_id} Creates] Batch {b_idx}/{len(batches)} done (cum={create_ok}/{len(all_creates)})", flush=True)
            if last_fail and pending:
                raise RuntimeError(f"[{book_id}] Batch {b_idx} failures after retries: {last_fail[:5]}")

    # Final verification & backbind (skip full map rewrite if this was a targeted partial hotfix with no creates)
    if has_explicit_filter and not all_creates:
        print(f"[{book_id} Hotfix Verified] elapsed={time.time()-t0:.1f}s | updated={upd_ok}", flush=True)
        return {"book": book_id, "upd_ok": upd_ok, "created_ok": 0}

    if not all_creates and len(online_items) == len(book_data["items"]) and all(
        (it["id"] in omap_by_lid and omap_by_lid[it["id"]] in cur_by_id) for it in book_data["items"]
    ):
        # Fast-path verification for pure in-place updates (creates == 0): verify live total via 1-page query
        live_total = len(online_items)
        for _att in range(5):
            try:
                _p1 = call_tool("weixue-question-bank-线上", "question_bank_api_request", {
                    "method": "POST",
                    "path": "admin/resource/exercise/get-exercise-list",
                    "body": {"subject_id": args.subject_id, "chapter_version_id": cv_id, "page": 1, "size": 10},
                })
                _tot = (((_p1.get("data") or {}).get("body") or {}).get("data") or {}).get("pagination", {}).get("total")
                if _tot is not None:
                    live_total = int(_tot)
                    break
            except Exception:
                time.sleep(2.0 * (_att + 1))
        if live_total == len(book_data["items"]):
            final_online = online_items
        else:
            final_online = fetch_online_all(args.subject_id, cv_id, workers=3)
    else:
        final_online = fetch_online_all(args.subject_id, cv_id, workers=3)
    final_by_id = {int(o["id"]): o for o in final_online}
    old_replaced_oids = {int(v["old_online_id"]) for v in replaced_map.values() if v.get("old_online_id")}

    id_map_by_key = {}
    for o in final_online:
        oid_n = int(o["id"])
        if oid_n in old_replaced_oids:
            continue
        ex = o["exercise"]
        sec = inv_ch.get(ex["tag"][0]["chapter_id"][0])
        bt = ex["business_title_map"][0]["title"]
        id_map_by_key[(sec, bt, o["type"])] = oid_n
        id_map_by_key.setdefault((sec, bt), oid_n)

    id_map = []
    for it in book_data["items"]:
        lid = it["id"]
        if lid in replaced_map:
            oid_f = int(replaced_map[lid]["new_online_id"])
        elif lid in omap_by_lid and omap_by_lid[lid] in final_by_id and omap_by_lid[lid] not in old_replaced_oids:
            oid_f = omap_by_lid[lid]
        else:
            oid_f = id_map_by_key.get((_item_chapter_key(it), str(it["_meta"]["seq"]), it["type"])) or id_map_by_key.get((_item_chapter_key(it), str(it["_meta"]["seq"])))
        id_map.append({
            "local_id": lid,
            "online_id": oid_f,
            "title": it["exercise"]["title"],
            "type": it["type"],
        })

    with open(omap_p, "w", encoding="utf-8") as f:
        json.dump(id_map, f, ensure_ascii=False, indent=2)
    if replaced_map:
        with open(os.path.join(sync_dir, "replaced_old_ids.json"), "w", encoding="utf-8") as f:
            json.dump(list(replaced_map.values()), f, ensure_ascii=False, indent=2)

    missing = [x for x in id_map if not x["online_id"] or int(x["online_id"]) not in final_by_id]
    bb = backbind_online_ids(ws_dir, sync_modules=True, update_manifest=not args.skip_manifest)
    print(
        f"[{book_id} Verified] elapsed={time.time()-t0:.1f}s | online={len(final_online)} vs local={len(book_data['items'])} "
        f"| upd_ok={upd_ok} created_ok={create_ok} | missing_map={len(missing)} | backbound={bb.get('bound')}/{bb.get('total')}",
        flush=True,
    )
    if missing or (not replaced_map and not args.allow_extra_online and len(final_online) != len(book_data["items"])) or (args.allow_extra_online and len(final_online) < len(book_data["items"])):
        sys.exit(1)
    return {"book": book_id, "online": len(final_online), "local": len(book_data["items"]), "upd_ok": upd_ok, "created_ok": create_ok, "replaced_old": len(replaced_map)}


def main():
    parser = argparse.ArgumentParser(description="Universal high-speed textbook sync pipeline (parallel upload/fetch/update + live diff + resume + backbind)")
    grp = parser.add_mutually_exclusive_group(required=True)
    grp.add_argument("--book", help="Single book workspace id under workspaces/, e.g. 1A, 1A_TR")
    grp.add_argument("--books", help="Comma-separated book workspace ids, e.g. 1A_TR,1B_TR")
    parser.add_argument("--subject-id", type=int, default=9)
    parser.add_argument("--chapter-version", help="Override chapter_version name (default: read from full_book_items.json)")
    parser.add_argument("--qnum-group-id", type=int, default=60)
    parser.add_argument("--qnum-parent-id", type=int, default=2138)
    parser.add_argument("--workers", type=int, default=12, help="Parallel worker threads for update-exercise (default: 12)")
    parser.add_argument("--ensure-catalog", action="store_true", help="Create missing chapter_version, chapter tree, and qnum tags online")
    parser.add_argument("--skip-updates", action="store_true", help="Skip updating already-matched online exercises (fast resume for creates only)")
    parser.add_argument("--no-diff-skip", action="store_true", help="Disable live equality/checkpoint skipping and force-update all matched items")
    parser.add_argument("--reset-checkpoint", action="store_true", help="Clear sync/sync_checkpoint.json before running")
    parser.add_argument("--only-ids-file", default=None, help="JSON file containing list of local_ids to restrict online updates to")
    parser.add_argument("--only-online-ids", default=None, help="Comma-separated online exercise IDs to restrict online updates to (e.g. 216790,216792)")
    parser.add_argument("--only-online-ids-file", default=None, help="JSON file containing list of online exercise IDs to restrict online updates to")
    parser.add_argument("--structured-type-id", type=int, default=None, help="Optional override for structured exercise type_id (default: query online)")
    parser.add_argument("--backbind-only", action="store_true", help="Pure local operation: back-bind existing sync/online_id_map.json without calling online MCP")
    parser.add_argument("--skip-manifest", action="store_true", help="Skip updating shared workspaces/manifest.json (safe for parallel shards)")
    parser.add_argument("--allow-stale-checks", action="store_true", help="Bypass 0.1.15 CHECKS_REQUIRED fingerprint gate (emergency override only)")
    parser.add_argument("--fresh-images", action="store_true", help="Re-upload targeted images with a fresh idempotency nonce (prevents expired /resource_center/temp/ code=100014)")
    parser.add_argument("--allow-extra-online", action="store_true", help="Allow len(final_online) > len(local) when old deleted/merged IDs are still pending manual deletion (still requires missing_map == 0)")
    parser.add_argument("--execute", action="store_true", help="Actually perform online updates & imports (default is dry-run plan only)")
    args = parser.parse_args()

    book_ids = [args.book] if args.book else [b.strip() for b in args.books.split(",") if b.strip()]
    type_map = {} if args.backbind_only else resolve_online_type_map(args.subject_id)
    if type_map:
        print(f"[Types] Online type_map: {type_map}", flush=True)

    for bid in book_ids:
        sync_single_book(bid, args, type_map)


if __name__ == "__main__":
    main()
