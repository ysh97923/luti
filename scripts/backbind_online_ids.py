import argparse
import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, SCRIPT_DIR)

from weixue_builder import backbind_online_ids


def list_synced_books() -> list[str]:
    ws_root = os.path.join(ROOT, "workspaces")
    books = []
    for name in sorted(os.listdir(ws_root)):
        ws_dir = os.path.join(ws_root, name)
        if not os.path.isdir(ws_dir):
            continue
        if os.path.exists(os.path.join(ws_dir, "full_book_items.json")) and os.path.exists(
            os.path.join(ws_dir, "sync", "online_id_map.json")
        ):
            books.append(name)
    return books


def find_online_ids(target_ids: list[str], as_json: bool = False) -> int:
    targets = {str(x).strip() for x in target_ids if str(x).strip()}
    ws_root = os.path.join(ROOT, "workspaces")
    results = []

    for book_id in list_synced_books():
        ws_dir = os.path.join(ws_root, book_id)
        map_path = os.path.join(ws_dir, "sync", "online_id_map.json")
        with open(map_path, "r", encoding="utf-8") as f:
            id_map = json.load(f)
        hits = [row for row in id_map if str(row.get("online_id", "")) in targets]
        if not hits:
            continue

        ids_path = os.path.join(ws_dir, "sync", "online_ids.json")
        cv_id = None
        if os.path.exists(ids_path):
            with open(ids_path, "r", encoding="utf-8") as f:
                cv_id = json.load(f).get("chapter_version_id")

        full_path = os.path.join(ws_dir, "full_book_items.json")
        with open(full_path, "r", encoding="utf-8") as f:
            full_data = json.load(f)
        by_local = {it["id"]: it for it in full_data.get("items", [])}

        for row in hits:
            lid = row["local_id"]
            oid = row["online_id"]
            it = by_local.get(lid, {})
            meta = it.get("_meta", {})
            results.append({
                "online_id": oid,
                "book_id": book_id,
                "dataset_id": f"{book_id}_full",
                "local_id": lid,
                "online_cv_id": meta.get("online_cv_id") or cv_id,
                "online_chapter_id": meta.get("online_chapter_id"),
                "chapter_name": meta.get("chapter_name"),
                "section_name": meta.get("section_name") or meta.get("node_name"),
                "seq": meta.get("seq"),
                "title": row.get("title") or it.get("exercise", {}).get("title"),
                "type": row.get("type") or it.get("type"),
                "page": meta.get("page"),
                "answer_page": meta.get("answer_page"),
                "analysis_page": meta.get("analysis_page"),
                "page_base": meta.get("page_base"),
                "review_url": f"http://127.0.0.1:5501/?doc={book_id}_full&q={oid}",
            })

    if as_json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        if not results:
            print(f"[NotFound] No local cached question matched online_id(s): {', '.join(sorted(targets))}")
        for r in results:
            print(
                f"online_id={r['online_id']} -> book={r['book_id']} local_id={r['local_id']} "
                f"type={r['type']} cv={r['online_cv_id']} ch_id={r['online_chapter_id']}\n"
                f"  chapter: {r['chapter_name']} :: {r['section_name']} (seq={r['seq']})\n"
                f"  title:   {r['title']}\n"
                f"  pages:   q=p.{r['page']} ans=p.{r['answer_page']} ana=p.{r['analysis_page']} ({r['page_base']})\n"
                f"  review:  {r['review_url']}"
            )
    found_oids = {str(r["online_id"]) for r in results}
    missing = sorted(targets - found_oids)
    if missing and not as_json:
        print(f"[Missing] Not found in any local workspace: {', '.join(missing)}")
    return 0 if not missing else 1


def check_all_books(books: list[str]) -> int:
    ws_root = os.path.join(ROOT, "workspaces")
    unbound_any = False
    for book_id in books:
        ws_dir = os.path.join(ws_root, book_id)
        with open(os.path.join(ws_dir, "full_book_items.json"), "r", encoding="utf-8") as f:
            full_data = json.load(f)
        items = full_data.get("items", [])
        bound = sum(1 for it in items if it.get("_meta", {}).get("online_id"))
        mod_bad = []
        mod_total = 0
        for sub in sorted(os.listdir(ws_dir)):
            mp = os.path.join(ws_dir, sub, "items.json")
            if not os.path.exists(mp):
                continue
            mod_total += 1
            with open(mp, "r", encoding="utf-8") as f:
                md = json.load(f)
            ml = md.get("items", []) if isinstance(md, dict) else md
            mb = sum(1 for it in ml if it.get("_meta", {}).get("online_id"))
            if mb != len(ml):
                mod_bad.append(f"{sub}({mb}/{len(ml)})")
        ok = (bound == len(items)) and (not mod_bad) and bool(full_data.get("online_sync"))
        status = "OK" if ok else "UNBOUND"
        if not ok:
            unbound_any = True
        extra = f" bad_mods={mod_bad}" if mod_bad else ""
        print(f"[{status:7s}] {book_id:10s} full={bound:4d}/{len(items):4d} mods={mod_total:2d}{extra}")
    return 1 if unbound_any else 0


def main():
    parser = argparse.ArgumentParser(
        description="Back-bind online question IDs to local cache and locate questions by online_id"
    )
    parser.add_argument("--book", help="Back-bind a single book workspace (e.g. 1A, 3A_TR)")
    parser.add_argument("--all", action="store_true", help="Back-bind all workspaces that have sync/online_id_map.json")
    parser.add_argument("--check", action="store_true", help="Verify all synced workspaces have 100% bound online_id in full_book_items.json & module items.json")
    parser.add_argument("--find", nargs="+", help="Locate one or more online_id(s) across all synced workspaces")
    parser.add_argument("--json", action="store_true", help="Output --find results as JSON")
    args = parser.parse_args()

    if args.find:
        sys.exit(find_online_ids(args.find, as_json=args.json))

    if args.check:
        books = [args.book] if args.book else list_synced_books()
        sys.exit(check_all_books(books))

    if args.book:
        books = [args.book]
    elif args.all:
        books = list_synced_books()
    else:
        parser.print_help()
        sys.exit(1)

    total_bound = 0
    total_items = 0
    for book_id in books:
        ws_dir = os.path.join(ROOT, "workspaces", book_id)
        res = backbind_online_ids(ws_dir, sync_modules=True, update_manifest=True)
        if res.get("skipped"):
            print(f"[Skip] {book_id}: {res.get('reason')}")
            continue
        total_bound += res["bound"]
        total_items += res["total"]
        mod_ok = sum(1 for b, t in res["modules"].values() if b == t)
        print(
            f"[Bound] {book_id:10s} cv={str(res['cv_id']):5s} "
            f"full={res['bound']:4d}/{res['total']:4d} modules={mod_ok}/{len(res['modules'])}",
            flush=True,
        )
    print(f"[Summary] books={len(books)}, total_bound={total_bound}/{total_items}", flush=True)


if __name__ == "__main__":
    main()
