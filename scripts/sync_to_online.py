import argparse
import base64
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import copy
import hashlib
import json
import os
import sys
import threading
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, SCRIPT_DIR)
from mcp_client import call_tool
from weixue_0115_rules import compact_portable_text, normalize_source_path, verify_fresh_checks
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
            # First occurrence wins (guards against async chapter_import_tree duplicates)
            chapter_map.setdefault("::".join(cur_path), node["id"])
        else:
            _index_chapter_tree(children, cur_path, chapter_map)
    return chapter_map


def blocks_to_plain(blocks):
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


def walk_images(nodes, out_set):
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


def replace_images(nodes, uploaded):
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
                elif isinstance(src, str) and src.startswith("/"):
                    raise RuntimeError(f"Unmapped local image: {src}")
                n.pop("_local_file", None)
            for v in n.values():
                if isinstance(v, (list, dict)):
                    cnt += replace_images(v if isinstance(v, list) else [v], uploaded)
    return cnt


def strip_local_answer_provenance(mcp_list):
    """Keep review provenance local; the online item schema rejects this field."""
    removed = 0
    for item in mcp_list:
        for part in item.get("exercise", {}).get("item_list", []):
            if "answer_provenance" in part:
                part.pop("answer_provenance")
                removed += 1
    return removed


def ensure_catalog(book_data: dict, subject_id: int, cv_name: str, qnum_group_id: int, qnum_parent_id: int, max_qnum: int, allow_create: bool):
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
        if ck not in chapter_map:
            raise RuntimeError(f"Chapter leaf '{ck}' missing online under cv_id={cv_id} ({cv_name})")

    def read_qnum_map():
        m_out = {}
        tt = call_tool("weixue-question-catalog-线上", "tag_tree", {"subject_id": subject_id})
        for cat in tt.get("data", []):
            for grp in cat.get("children", []):
                if grp["id"] == qnum_group_id:
                    for node in grp.get("children", []):
                        if node["id"] == qnum_parent_id:
                            for c in node.get("children", []):
                                m_out[c["name"]] = c["id"]
        return m_out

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

    return {"chapter_version_id": cv_id, "chapter_map": chapter_map, "qnum_map": qnum_map}


def upload_all_images(book_id: str, mcp_list: list, cache_path: str):
    uploaded = {}
    if os.path.exists(cache_path):
        with open(cache_path, "r", encoding="utf-8") as f:
            uploaded = json.load(f)

    img_urls = set()
    for it in mcp_list:
        walk_images(it.get("content", []), img_urls)
        walk_images(it.get("instruction_json", []), img_urls)
        for sq in it.get("exercise", {}).get("item_list", []):
            walk_images(sq.get("text", []), img_urls)
            walk_images(sq.get("answer", []), img_urls)
            walk_images(sq.get("analysis", []), img_urls)
            for opt in sq.get("options", []):
                walk_images(opt.get("text", []), img_urls)

    to_upload = []
    for u in sorted(img_urls):
        if not u.startswith("/"):
            continue
        lp = os.path.join(ROOT, u.lstrip("/").replace("/", os.sep))
        with open(lp, "rb") as f:
            raw = f.read()
        md5 = hashlib.md5(raw).hexdigest()
        prev = uploaded.get(u)
        if isinstance(prev, dict) and prev.get("md5") == md5 and prev.get("url"):
            continue
        ext = os.path.splitext(lp)[1].lower()
        mime = "image/png" if ext == ".png" else ("image/jpeg" if ext in (".jpg", ".jpeg") else "image/webp")
        b64 = base64.b64encode(raw).decode("ascii")
        to_upload.append((u, md5, mime, b64))

    print(f"[Images] total={len(img_urls)}, cached={len(img_urls)-len(to_upload)}, upload_needed={len(to_upload)}")
    lock = threading.Lock()
    done_cnt = 0
    errors = []

    def one(item):
        u, md5, mime, b64 = item
        for attempt in range(4):
            try:
                suffix = "" if attempt == 0 else f"_r{attempt}"
                res = call_tool("weixue-question-authoring-线上", "question_asset_upload_image", {
                    "mimeType": mime,
                    "data": b64,
                    "idempotencyKey": f"{book_id}_img_{md5[:16]}_ok{suffix}",
                })
                if not res or not isinstance(res.get("data"), dict) or not res["data"].get("url"):
                    raise RuntimeError(f"Invalid upload response: {res}")
                return u, {"url": res["data"]["url"], "md5": md5, "data": res["data"]}
            except Exception as e:
                if attempt == 3:
                    return u, RuntimeError(str(e))
                time.sleep(1.5 * (attempt + 1))

    if to_upload:
        with ThreadPoolExecutor(max_workers=2) as ex:
            for fut in as_completed([ex.submit(one, x) for x in to_upload]):
                u, r = fut.result()
                with lock:
                    if isinstance(r, Exception):
                        errors.append((u, str(r)))
                    else:
                        uploaded[u] = r
                        done_cnt += 1
                        if done_cnt % 25 == 0 or done_cnt == len(to_upload):
                            print(f"  Uploaded {done_cnt}/{len(to_upload)}")
                            with open(cache_path, "w", encoding="utf-8") as f:
                                json.dump(uploaded, f, ensure_ascii=False, indent=2)

    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(uploaded, f, ensure_ascii=False, indent=2)
    if errors:
        raise RuntimeError(f"Image uploads failed ({len(errors)}): {errors[:5]}")
    return uploaded


def fetch_online_all(subject_id: int, cv_id: int):
    out = []
    page = 1
    while True:
        res = call_tool("weixue-question-bank-线上", "question_bank_api_request", {
            "method": "POST",
            "path": "admin/resource/exercise/get-exercise-list",
            "body": {"subject_id": subject_id, "chapter_version_id": cv_id, "page": page, "size": 100},
        })
        body = res["data"]["body"]["data"]
        if not isinstance(body, dict):
            break
        lst = body.get("list", [])
        out.extend(lst)
        pag = body.get("pagination", {})
        if page >= pag.get("total_pages", 1) or not lst:
            break
        page += 1
    return out


def resolve_online_type_map(subject_id: int) -> dict:
    """Query online exercise types and return {code: id} map (never hardcode structured type_id)."""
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

    # Track local item_key -> matched online id for question_stem / material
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
            # Nested stem parent linkage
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
            # Material references on stem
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
            elif not mat_ids and (
                "material_item_ids" in sq or (matched_old and matched_old.get("material_item_ids"))
            ):
                item_obj["material_item_ids"] = []
            new_items.append(item_obj)
            continue

        # Answerable sub-question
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
            elif not mat_ids and (
                "material_item_ids" in sq or (matched_old and matched_old.get("material_item_ids"))
            ):
                item_obj["material_item_ids"] = []

            if "full_score" in sq:
                item_obj["full_score"] = sq["full_score"]
            elif matched_old and matched_old.get("full_score") is not None:
                item_obj["full_score"] = None

            if tc == "short_answer":
                if "marking_points" in sq:
                    item_obj["marking_points"] = sq["marking_points"]
                elif matched_old and matched_old.get("marking_points"):
                    item_obj["marking_points"] = []

            if tc == "fill_blank":
                if "blanks" in sq:
                    item_obj["blanks"] = sq["blanks"]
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


def main():
    parser = argparse.ArgumentParser(description="Universal textbook sync pipeline (upload images -> match/update existing -> import new -> verify online)")
    parser.add_argument("--book", required=True, help="Book workspace id under workspaces/, e.g. 1A, 1B")
    parser.add_argument("--subject-id", type=int, default=9)
    parser.add_argument("--chapter-version", help="Override chapter_version name (default: read from full_book_items.json)")
    parser.add_argument("--qnum-group-id", type=int, default=60)
    parser.add_argument("--qnum-parent-id", type=int, default=2138)
    parser.add_argument("--ensure-catalog", action="store_true", help="Create missing chapter_version, chapter tree, and qnum tags online")
    parser.add_argument("--skip-updates", action="store_true", help="Skip updating already-matched online exercises (fast resume for creates only)")
    parser.add_argument("--only-ids-file", default=None, help="JSON file containing list of local_ids to restrict online updates to")
    parser.add_argument("--only-online-ids", default=None, help="Comma-separated online exercise IDs to restrict online updates to (e.g. 216790,216792)")
    parser.add_argument("--structured-type-id", type=int, default=None, help="Optional override for structured exercise type_id (default: query online by code='structured')")
    parser.add_argument("--backbind-only", action="store_true", help="Pure local operation: back-bind existing sync/online_id_map.json into full_book_items.json & module items.json without calling online MCP")
    parser.add_argument("--allow-stale-checks", action="store_true", help="Bypass 0.1.15 CHECKS_REQUIRED fingerprint gate (emergency override only)")
    parser.add_argument("--execute", action="store_true", help="Actually perform online updates & imports (default is dry-run plan only)")
    args = parser.parse_args()

    ws_dir = os.path.join(ROOT, "workspaces", args.book)
    if args.backbind_only:
        res = backbind_online_ids(ws_dir, sync_modules=True, update_manifest=True)
        if res.get("skipped"):
            raise SystemExit(f"[Backbind] Skipped {args.book}: {res.get('reason')}")
        print(f"[Backbind] {args.book}: cv_id={res['cv_id']}, full={res['bound']}/{res['total']}, modules={len(res['modules'])}")
        return
    sync_dir = os.path.join(ws_dir, "sync")
    os.makedirs(sync_dir, exist_ok=True)

    # 0.1.15 CHECKS_REQUIRED freshness & hard-problem gate before touching online APIs
    if not args.allow_stale_checks:
        chk = verify_fresh_checks(ws_dir)
        if not chk.get("ok"):
            raise SystemExit(f"[{chk.get('code', 'CHECKS_REQUIRED')}] {chk.get('message')}")
        print(f"[Checks] Verified fresh fingerprint={chk['fingerprint']} (hardCount=0)")

    with open(os.path.join(ws_dir, "full_book_items.json"), "r", encoding="utf-8") as f:
        book_data = json.load(f)
    with open(os.path.join(ws_dir, "full_book_mcp_import.json"), "r", encoding="utf-8") as f:
        mcp_data = json.load(f)

    quality_gate = book_data.get("quality_gate", {})
    if quality_gate and not quality_gate.get("ready_for_sync", False):
        raise SystemExit("Quality gate blocked: this dataset is a review draft. Resolve quality_report.json before any online catalog or image writes.")

    cv_name = args.chapter_version or book_data.get("chapter_version")
    max_qnum = max(int(it["_meta"]["qnum"]) for it in book_data["items"])
    online_ids = ensure_catalog(
        book_data, args.subject_id, cv_name, args.qnum_group_id, args.qnum_parent_id, max_qnum, args.ensure_catalog
    )
    with open(os.path.join(sync_dir, "online_ids.json"), "w", encoding="utf-8") as f:
        json.dump(online_ids, f, ensure_ascii=False, indent=2)
    cv_id = online_ids["chapter_version_id"]
    inv_ch = {v: k for k, v in online_ids["chapter_map"].items()}
    print(f"[Catalog] cv_id={cv_id} ({cv_name}), leaves={len(online_ids['chapter_map'])}, qnum_tags={len(online_ids['qnum_map'])}")

    uploaded = upload_all_images(args.book, mcp_data["list"], os.path.join(sync_dir, "uploaded_images.json"))

    mcp_online = copy.deepcopy(mcp_data)
    needs_structured_tid = any(
        it.get("type") == "structured" and not (it.get("exercise") or {}).get("type_id")
        for it in mcp_online["list"]
    )
    structured_tid = args.structured_type_id
    if needs_structured_tid and not structured_tid:
        tmap = resolve_online_type_map(args.subject_id)
        structured_tid = tmap.get("structured")
        if not structured_tid:
            raise RuntimeError(
                "Dataset contains 'structured' exercises with no type_id, and online query by code='structured' returned none. "
                "Verify online DB has migrated structured exercise_type or pass --structured-type-id <id>."
            )
        print(f"[Types] Resolved online type_id for code='structured': {structured_tid}")

    removed_provenance = strip_local_answer_provenance(mcp_online["list"])
    if removed_provenance:
        print(f"[Payload] Kept {removed_provenance} answer_provenance records local (not accepted by online schema)")
    compact_portable_text(mcp_online["list"], force_inline_latex=True)
    for ui, mcp in zip(book_data["items"], mcp_online["list"]):
        mcp.pop("source", None)
        m = ui["_meta"]
        ch_id = online_ids["chapter_map"][_item_chapter_key(ui)]
        tag_id = online_ids["qnum_map"][f"第{int(m['qnum'])}题"]
        seq = str(m.get("seq") or f"{int(m['qnum']):02d}")
        ex = mcp["exercise"]
        if mcp.get("type") == "structured" and not ex.get("type_id") and structured_tid:
            ex["type_id"] = structured_tid
        ex["tag"] = [{"subject_id": args.subject_id, "chapter_id": [ch_id], "knowledge_point_id": [], "tag_node_ids": [tag_id]}]
        ex["business_title_map"] = [{"subject_id": args.subject_id, "title": seq}]
        ex["business_pic_map"] = []
        replace_images(mcp.get("content", []), uploaded)
        replace_images(mcp.get("instruction_json", []), uploaded)
        if mcp.get("content") and not mcp.get("search_text"):
            st = blocks_to_plain(mcp["content"])
            if st:
                mcp["search_text"] = st
        for sq in ex.get("item_list", []):
            replace_images(sq.get("text", []), uploaded)
            replace_images(sq.get("answer", []), uploaded)
            replace_images(sq.get("analysis", []), uploaded)
            for opt in sq.get("options", []):
                replace_images(opt.get("text", []), uploaded)
                if "text_json" in opt:
                    replace_images(opt["text_json"], uploaded)

    online_json_path = os.path.join(ws_dir, "full_book_mcp_import_online.json")
    with open(online_json_path, "w", encoding="utf-8") as f:
        json.dump(mcp_online, f, ensure_ascii=False, indent=2)

    online_items = fetch_online_all(args.subject_id, cv_id)
    cur_by_id = {o["id"]: o for o in online_items}
    rb_by_key = {
        (_item_chapter_key(u), str(u["_meta"]["seq"])): idx
        for idx, u in enumerate(book_data["items"])
    }

    updates = {}
    used_rb = set()
    leftover = []
    for o in online_items:
        ex = o["exercise"]
        sec = inv_ch.get(ex["tag"][0]["chapter_id"][0])
        bt = ex["business_title_map"][0]["title"]
        ridx = rb_by_key.get((sec, bt))
        if ridx is not None and ridx not in used_rb and mcp_online["list"][ridx]["type"] == o["type"]:
            updates[o["id"]] = ridx
            used_rb.add(ridx)
        else:
            leftover.append(o)

    for o in leftover:
        target = next((i for i in range(len(mcp_online["list"])) if i not in used_rb and mcp_online["list"][i]["type"] == o["type"]), None)
        if target is None:
            raise RuntimeError(f"Online item {o['id']} ({o['type']}) exceeds local count for that type!")
        updates[o["id"]] = target
        used_rb.add(target)

    if args.only_ids_file:
        with open(args.only_ids_file, "r", encoding="utf-8") as f:
            only_ids = set(json.load(f))
        updates = {oid_num: ridx for oid_num, ridx in updates.items() if book_data["items"][ridx]["id"] in only_ids}
        print(f"[Filter] --only-ids-file restricted updates to {len(updates)} / {len(only_ids)} target local_ids", flush=True)

    if args.only_online_ids:
        target_oids = {int(x.strip()) for x in args.only_online_ids.split(",") if x.strip()}
        updates = {oid_num: ridx for oid_num, ridx in updates.items() if int(oid_num) in target_oids}
        print(f"[Filter] --only-online-ids restricted updates to {len(updates)} / {len(target_oids)} target online_ids", flush=True)

    creates = [i for i in range(len(mcp_online["list"])) if i not in used_rb]
    print(f"[Plan] online_existing={len(online_items)} -> updates={len(updates)} (reassigned={len(leftover)}), creates={len(creates)}, target_total={len(mcp_online['list'])}")
    if not args.execute:
        print("Dry run complete. Pass --execute to write to online MCP.")
        return

    run_tag = time.strftime("%Y%m%d_%H%M%S")
    # Execute updates
    upd_ok = 0
    upd_fail = []
    lock = threading.Lock()

    def run_upd(oid_num, ridx):
        new_mcp = mcp_online["list"][ridx]
        for attempt in range(4):
            try:
                cur = cur_by_id.get(oid_num)
                if cur is None or attempt > 0:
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
                    "idempotencyKey": f"{args.book}_upd_{oid_num}_{run_tag}_a{attempt}",
                })
                body = (res.get("data") or {}).get("body") or {}
                if res.get("state") != "succeeded" or body.get("code") != 0:
                    raise RuntimeError(f"{res}")
                return oid_num, None
            except Exception as e:
                if attempt == 3:
                    return oid_num, str(e)
                time.sleep(1.5 * (attempt + 1))

    if updates and not args.skip_updates:
        with ThreadPoolExecutor(max_workers=4) as ex:
            for fut in as_completed([ex.submit(run_upd, oid_num, ridx) for oid_num, ridx in sorted(updates.items())]):
                oid_num, err = fut.result()
                with lock:
                    if err:
                        upd_fail.append((oid_num, err))
                    else:
                        upd_ok += 1
                    if (upd_ok + len(upd_fail)) % 50 == 0 or (upd_ok + len(upd_fail)) == len(updates):
                        print(f"  [Updates] {upd_ok}/{len(updates)} ok, {len(upd_fail)} fail")
        if upd_fail:
            raise RuntimeError(f"Updates failed: {upd_fail[:5]}")
    elif args.skip_updates and updates:
        print(f"  [Updates] Skipped {len(updates)} existing items (--skip-updates)")

    # Execute creates in batches of 50 with automatic transient-failure retry
    batches = [creates[k:k + 50] for k in range(0, len(creates), 50)]
    create_ok = 0
    for b_idx, batch in enumerate(batches, 1):
        pending_idxs = list(batch)
        batch_succ = 0
        last_fail = []
        for retry in range(5):
            payload_list = [mcp_online["list"][i] for i in pending_idxs]
            task_id = None
            last_sub = None
            for sub_try in range(4):
                ikey = f"{args.book}_create_{run_tag}_b{b_idx:03d}_r{retry}_s{sub_try}"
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
                raise RuntimeError(f"Batch {b_idx} submit returned no task_id after retries: {last_sub}")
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
            succ = st_data.get("success_list", [])
            fail = st_data.get("fail_list", [])
            batch_succ += len(succ)
            last_fail = fail
            if not fail:
                pending_idxs = []
                break
            # Retry only failed rows inside this batch (index is 0-based into payload_list)
            failed_local = [pending_idxs[f["index"]] for f in fail if isinstance(f.get("index"), int) and 0 <= f["index"] < len(pending_idxs)]
            if not failed_local:
                break
            print(f"  [Creates] Batch {b_idx}/{len(batches)} retry {retry + 1}: retrying {len(failed_local)} transient fail(s): {fail[:2]}", flush=True)
            pending_idxs = failed_local
            time.sleep(2.5)
        create_ok += batch_succ
        print(f"  [Creates] Batch {b_idx}/{len(batches)}: success={batch_succ} fail={len(pending_idxs)} (cum={create_ok}/{len(creates)})", flush=True)
        if last_fail and pending_idxs:
            raise RuntimeError(f"Batch {b_idx} failures after retries: {last_fail[:5]}")

    # Final verification
    final_online = fetch_online_all(args.subject_id, cv_id)
    id_map_by_key = {}
    for o in final_online:
        ex = o["exercise"]
        sec = inv_ch.get(ex["tag"][0]["chapter_id"][0])
        bt = ex["business_title_map"][0]["title"]
        id_map_by_key[(sec, bt)] = o["id"]

    id_map = [
        {
            "local_id": it["id"],
            "online_id": id_map_by_key.get((_item_chapter_key(it), str(it["_meta"]["seq"]))),
            "title": it["exercise"]["title"],
            "type": it["type"],
        }
        for it in book_data["items"]
    ]
    with open(os.path.join(sync_dir, "online_id_map.json"), "w", encoding="utf-8") as f:
        json.dump(id_map, f, ensure_ascii=False, indent=2)

    missing = [x for x in id_map if not x["online_id"]]
    print(f"[Verified] online={len(final_online)} vs local={len(book_data['items'])}, missing_map={len(missing)}")
    # Back-bind online ids into local cache (full_book_items.json + all per-module/per-chapter items.json)
    # so review-app and repair scripts can locate any online question instantly.
    bb = backbind_online_ids(ws_dir, sync_modules=True, update_manifest=True)
    if not bb.get("skipped"):
        print(
            f"[Backbind] _meta.online_id written to full_book_items.json ({bb['bound']}/{bb['total']}) "
            f"and {len(bb.get('modules', {}))} module items.json"
        )
    # Update onlineCount in workspaces/manifest.json if this book is registered
    m_path = os.path.join(ROOT, "workspaces", "manifest.json")
    if os.path.exists(m_path):
        with open(m_path, "r", encoding="utf-8") as f:
            mf = json.load(f)
        for doc in mf.get("documents", []):
            if doc.get("id") == args.book:
                doc["onlineCount"] = len(final_online)
                doc["onlineChapterVersionId"] = cv_id
                doc["onlineBoundCount"] = bb.get("bound", len(final_online))
        with open(m_path, "w", encoding="utf-8") as f:
            json.dump(mf, f, ensure_ascii=False, indent=2)
    if len(final_online) != len(book_data["items"]) or missing:
        sys.exit(1)


if __name__ == "__main__":
    main()
