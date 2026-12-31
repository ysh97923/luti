#!/usr/bin/env python3
"""Safe, dry-run-by-default online exercise deletion utility (`delete_online_exercises.py`).

Uses the sanctioned dashboard API:
  POST http://dashboard.weixue100.cn/tiku/admin/resource/exercise/delete-exercise
  Authorization: Bearer <X-Question-Bank-Tiku-Token>   (from configured MCP server `weixue-question-bank-线上`)
  Body: {"id": <online_exercise_id>}

Safety invariants (IRON RULE 0):
- Dry-run by default; requires explicit `--execute` (ONLY after explicit user authorization).
- Hard zero-overlap guard: scans active bound `online_id`s across `workspaces/*/full_book_items.json`
  and `workspaces/*/sync/online_id_map.json` and REFUSES to delete any active ID.
- Optional `--verify-books 1A,1B,...` runs live `fetch_online_all()` parity verification
  (`live == local`, `missing == 0`, `extra == 0`) immediately after deletion.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
import pathlib
import re
import sys
import time
import urllib.request

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = pathlib.Path(os.path.dirname(SCRIPT_DIR))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import mcp_client as mc
import sync_to_online as sto

DELETE_URL = "http://dashboard.weixue100.cn/tiku/admin/resource/exercise/delete-exercise"


def load_tiku_bearer_header() -> str:
    """Load `X-Question-Bank-Tiku-Token` from MCP config (never prints secret)."""
    srv = mc.MCP_SERVERS.get("weixue-question-bank-线上") or {}
    hdrs = srv.get("headers") or {}
    tok = str(hdrs.get("X-Question-Bank-Tiku-Token") or "").strip()
    if not tok:
        raise RuntimeError("Missing `X-Question-Bank-Tiku-Token` in MCP config for `weixue-question-bank-线上`.")
    return tok if tok.lower().startswith("bearer ") else f"Bearer {tok}"


def collect_active_online_ids(protect_books: list[str] | None = None) -> tuple[set[int], dict[str, set[int]]]:
    """Collect all currently active local-bound online IDs across workspaces."""
    ws_root = ROOT / "workspaces"
    active_all: set[int] = set()
    active_by_book: dict[str, set[int]] = {}
    if not ws_root.is_dir():
        return active_all, active_by_book

    book_dirs = (
        [ws_root / b for b in protect_books]
        if protect_books
        else sorted(p for p in ws_root.iterdir() if p.is_dir() and not p.name.startswith("_"))
    )
    for bdir in book_dirs:
        if not bdir.is_dir():
            continue
        b_ids: set[int] = set()
        fb_p = bdir / "full_book_items.json"
        if fb_p.is_file():
            try:
                fb = json.loads(fb_p.read_text(encoding="utf-8"))
                for it in fb.get("items") or []:
                    oid = (it.get("_meta") or {}).get("online_id")
                    if oid:
                        b_ids.add(int(oid))
            except Exception:
                pass
        omap_p = bdir / "sync" / "online_id_map.json"
        if omap_p.is_file():
            try:
                for row in json.loads(omap_p.read_text(encoding="utf-8")):
                    if isinstance(row, dict) and row.get("online_id"):
                        b_ids.add(int(row["online_id"]))
            except Exception:
                pass
        if b_ids:
            active_by_book[bdir.name] = b_ids
            active_all.update(b_ids)
    return active_all, active_by_book


def parse_target_ids(args: argparse.Namespace) -> list[int]:
    ids: list[int] = []
    seen: set[int] = set()

    def _add(val: int):
        if val > 0 and val not in seen:
            seen.add(val)
            ids.append(val)

    if args.ids:
        for tok in re.findall(r"\d+", args.ids):
            _add(int(tok))

    if args.ids_file:
        raw = pathlib.Path(args.ids_file).read_text(encoding="utf-8").strip()
        try:
            obj = json.loads(raw)
            if isinstance(obj, list):
                for x in obj:
                    if isinstance(x, dict):
                        v = x.get("old_online_id") or x.get("online_id") or x.get("id")
                        if v:
                            _add(int(v))
                    elif str(x).isdigit():
                        _add(int(x))
            elif isinstance(obj, dict):
                for v in obj.values():
                    if isinstance(v, dict) and v.get("old_online_id"):
                        _add(int(v["old_online_id"]))
        except json.JSONDecodeError:
            for tok in re.findall(r"\d+", raw):
                _add(int(tok))

    if args.replaced_books:
        for b in [x.strip() for x in args.replaced_books.split(",") if x.strip()]:
            rp = ROOT / "workspaces" / b / "sync" / "replaced_old_ids.json"
            if rp.is_file():
                for row in json.loads(rp.read_text(encoding="utf-8")):
                    if isinstance(row, dict) and row.get("old_online_id"):
                        _add(int(row["old_online_id"]))

    return ids


def delete_one(oid: int, auth_header: str) -> dict:
    body = json.dumps({"id": oid}).encode("utf-8")
    last_err = None
    for attempt in range(4):
        req = urllib.request.Request(
            DELETE_URL,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "Authorization": auth_header,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
                code = data.get("code")
                msg = str(data.get("msg") or data.get("message") or "")
                if code == 0 or "不存在" in msg or "已删除" in msg:
                    return {"id": oid, "ok": True, "code": code, "msg": msg}
                last_err = f"code={code} msg={msg}"
        except Exception as e:
            last_err = str(e)[:200]
        time.sleep(1.0 * (attempt + 1))
    return {"id": oid, "ok": False, "code": -1, "msg": last_err}


def main():
    parser = argparse.ArgumentParser(description="Safe online exercise deletion with zero-overlap protection & live parity verification")
    parser.add_argument("--ids", help="Comma/space-separated online exercise IDs to delete")
    parser.add_argument("--ids-file", help="Path to JSON or plain-text file of online exercise IDs")
    parser.add_argument("--replaced-books", help="Comma-separated book IDs to load old_online_id from sync/replaced_old_ids.json")
    parser.add_argument("--protect-books", help="Optional comma-separated book IDs for zero-overlap guard (default: ALL workspaces/*)")
    parser.add_argument("--verify-books", help="Comma-separated book IDs to verify live online == local parity after deletion")
    parser.add_argument("--subject-id", type=int, default=9)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--log-out", help="Optional path to write JSON deletion receipt log")
    parser.add_argument("--execute", action="store_true", help="Actually delete online exercises (default is dry-run only)")
    args = parser.parse_args()

    target_ids = parse_target_ids(args)
    if not target_ids:
        raise SystemExit("[Abort] No target online IDs supplied (--ids, --ids-file, or --replaced-books).")

    protect_list = [x.strip() for x in args.protect_books.split(",") if x.strip()] if args.protect_books else None
    active_all, active_by_book = collect_active_online_ids(protect_list)
    overlap = sorted(set(target_ids) & active_all)
    if overlap:
        raise SystemExit(
            f"[SAFETY BLOCK] {len(overlap)} target ID(s) overlap currently active bound IDs! "
            f"Refusing to delete: {overlap[:15]}"
        )
    print(f"[Safety Pass] target_delete={len(target_ids)}, protected_active={len(active_all)}, overlap=0", flush=True)

    if not args.execute:
        print(f"[Dry Run] Sample target IDs: {target_ids[:15]} ... Pass --execute ONLY after explicit user approval.", flush=True)
        return

    auth_header = load_tiku_bearer_header()
    t0 = time.time()
    results = []
    ok_cnt = 0
    fails = []

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(delete_one, oid, auth_header) for oid in target_ids]
        for fut in as_completed(futs):
            r = fut.result()
            results.append(r)
            if r["ok"]:
                ok_cnt += 1
            else:
                fails.append(r)
            done = len(results)
            if done % 100 == 0 or done == len(target_ids):
                rate = done / max(0.1, time.time() - t0)
                print(f"  [Delete] {done}/{len(target_ids)} (ok={ok_cnt}, fail={len(fails)}) | {rate:.1f}/s", flush=True)

    print(f"[Delete Done] ok={ok_cnt}/{len(target_ids)}, fail={len(fails)}, elapsed={time.time()-t0:.1f}s", flush=True)
    if args.log_out:
        pathlib.Path(args.log_out).write_text(
            json.dumps({"total": len(results), "ok": ok_cnt, "fail": fails, "results": results}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    if fails:
        print(f"[Fail Samples] {fails[:10]}", flush=True)
        sys.exit(1)

    if args.verify_books:
        print("\n=== LIVE ONLINE EXACT PARITY VERIFICATION ===", flush=True)
        all_ok = True
        for b in [x.strip() for x in args.verify_books.split(",") if x.strip()]:
            ws = ROOT / "workspaces" / b
            oids = json.loads((ws / "sync" / "online_ids.json").read_text(encoding="utf-8"))
            cv_id = int(oids["chapter_version_id"])
            live = sto.fetch_online_all(args.subject_id, cv_id, workers=8)
            live_ids = {int(o["id"]) for o in live}
            local_ids = active_by_book.get(b) or set()
            miss = sorted(local_ids - live_ids)
            extra = sorted(live_ids - local_ids)
            ok_b = not miss and not extra
            all_ok = all_ok and ok_b
            print(
                f"  [{b}] cv_id={cv_id} | live={len(live_ids)} vs local={len(local_ids)} "
                f"| missing={len(miss)} extra={len(extra)} -> {'EXACT_MATCH' if ok_b else 'MISMATCH'}",
                flush=True,
            )
        if not all_ok:
            sys.exit(1)


if __name__ == "__main__":
    main()
