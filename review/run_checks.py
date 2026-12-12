#!/usr/bin/env python3
"""Run the automatic checks (tripwires.py) on open extension PRs and, a batch at a time, on the catalog.

No AI and no key: each extension's source is downloaded as an archive and read as text. Results go to
OUTDIR/<Extension>.json, which publish.py validates and files under reviews/checks/. An extension is checked again
only when its commit changes or the checks themselves change (tripwires.VERSION).

Usage: run_checks.py --out OUTDIR [--dashboard-data URL-or-path] [--catalog-batch N]
"""

import argparse
import concurrent.futures
import datetime as dt
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tripwires  # noqa: E402
from common import HERE, http_json, load_json, write_json  # noqa: E402
from plan import catalog  # noqa: E402
from run_review import fetch_source, resolve_commit  # noqa: E402

ROOT = os.path.dirname(HERE)
CHECKS_DIR = os.path.join(ROOT, "reviews", "checks")


def checked(ext, commit):
    old = load_json(os.path.join(CHECKS_DIR, f"{ext}.json"))
    return bool(old) and old.get("commit") == commit and old.get("version") == tripwires.VERSION


def run_one(item, outdir):
    ext = item["extension"]
    try:
        commit = item.get("commit") or resolve_commit(item["scm_url"], item.get("revision"))
        if checked(ext, commit):
            return ext, "unchanged"
        with tempfile.TemporaryDirectory() as src:
            skipped = fetch_source(item["scm_url"], commit, src)
            hits = tripwires.scan(src, skipped, pypi=True)
    except Exception as e:  # noqa: BLE001 - one unreachable repository must not stop the others
        return ext, f"failed: {str(e)[:150]}"
    write_json(os.path.join(outdir, f"{ext}.json"), {
        "extension": ext, "scm_url": item["scm_url"], "commit": commit, "pr": item.get("pr"), "source": item["source"],
        "checked": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "version": tripwires.VERSION,
        "hits": hits})
    return ext, f"{sum(h['level'] == 'defect' for h in hits)} defects, {sum(h['level'] == 'check' for h in hits)} checks"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--dashboard-data", help="data.json of the dashboard (for open PRs)")
    ap.add_argument("--catalog-batch", type=int, default=40, help="Catalog entries to check per run (0 = none)")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    items, names = [], set()
    if args.dashboard_data:
        try:
            data = http_json(args.dashboard_data) if re.match(r"https?://", args.dashboard_data) else load_json(args.dashboard_data)
        except Exception as e:  # noqa: BLE001
            print(f"no dashboard data ({e})", file=sys.stderr)
            data = None
        for p in sorted((data or {}).get("prs", []), key=lambda p: -p["number"]):
            src, entry = p.get("src") or {}, p.get("entry") or {}
            if entry.get("scm_url") and src.get("head_sha") and p["name"] not in names:
                names.add(p["name"])
                items.append({"extension": p["name"], "scm_url": entry["scm_url"], "commit": src["head_sha"], "pr": p["number"],
                              "source": "pr"})
    if args.catalog_batch:
        todo = []
        for c in catalog():
            if c["extension"] in names:
                continue
            old = load_json(os.path.join(CHECKS_DIR, f"{c['extension']}.json")) or {}
            # never checked first, then the oldest results; unchanged commits are skipped in run_one
            todo.append((bool(old) and old.get("version") == tripwires.VERSION, old.get("checked") or "", c))
        todo.sort(key=lambda t: (t[0], t[1]))
        items += [dict(c, source="catalog") for _, _, c in todo[:args.catalog_batch]]
    with concurrent.futures.ThreadPoolExecutor(6) as ex:
        for ext, status in ex.map(lambda it: run_one(it, args.out), items):
            print(f"  {ext}: {status}", file=sys.stderr)


if __name__ == "__main__":
    main()
