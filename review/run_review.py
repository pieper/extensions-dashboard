#!/usr/bin/env python3
"""Review one extension at one commit with a panel of models, and write the results.

Usage: run_review.py --item item.json --panel full|triage --out OUTDIR

The extension's source is downloaded as an archive and only read. Nothing from it is executed.
"""

import argparse
import concurrent.futures
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agent  # noqa: E402
import tripwires  # noqa: E402
from common import (HERE, UPSTREAM_AGENTS_MD, BudgetExhausted, ModelError, Workspace, http_json, http_text,  # noqa: E402
                    PANELS, REVIEW_PANELS, load_json, write_json)
from compare import apply_positions, code_only_items, compare, needs_escalation  # noqa: E402
from report import render_report  # noqa: E402

MAX_ARCHIVE_BYTES = 400_000_000
MAX_MEMBER_BYTES = 2_000_000


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def github_parts(scm_url):
    m = re.match(r"https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$", (scm_url or "").strip())
    return (m.group(1), m.group(2)) if m else None


def resolve_commit(scm_url, revision):
    if revision and re.fullmatch(r"[0-9a-f]{40}", revision):
        return revision
    gh = github_parts(scm_url)
    if gh:
        headers = {"Accept": "application/vnd.github+json"}
        if os.environ.get("GITHUB_TOKEN"):
            headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
        ref = revision or "HEAD"
        return http_json(f"https://api.github.com/repos/{gh[0]}/{gh[1]}/commits/{urllib.parse.quote(ref, safe='')}",
                         headers=headers, timeout=60)["sha"]
    out = subprocess.run(["git", "ls-remote", scm_url, revision or "HEAD"], capture_output=True, text=True, timeout=120,
                         env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    line = out.stdout.split("\n")[0].split()
    if not line:
        raise RuntimeError(f"cannot resolve {revision!r} in {scm_url}")
    return line[0]


def fetch_source(scm_url, commit, dest):
    """Put the repository's files at `commit` into dest. Returns the list of large files left out."""
    skipped = []
    gh = github_parts(scm_url)
    if gh:
        url = f"https://codeload.github.com/{gh[0]}/{gh[1]}/tar.gz/{commit}"
        with tempfile.NamedTemporaryFile(suffix=".tar.gz", delete=False) as tmp:
            req = urllib.request.Request(url, headers={"User-Agent": "slicer-extensions-dashboard"})
            with urllib.request.urlopen(req, timeout=300) as r:
                total = 0
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > MAX_ARCHIVE_BYTES:
                        raise RuntimeError("source archive is larger than 400 MB")
                    tmp.write(chunk)
        try:
            with tarfile.open(tmp.name, "r:gz") as tf:
                members = []
                for m in tf.getmembers():
                    parts = m.name.split("/", 1)
                    if len(parts) < 2 or not parts[1]:
                        continue
                    if m.isfile() and m.size > MAX_MEMBER_BYTES:
                        skipped.append({"path": parts[1], "bytes": m.size})
                        continue
                    if not (m.isfile() or m.isdir()):
                        continue  # no links or devices
                    m.name = parts[1]
                    members.append(m)
                tf.extractall(dest, members=members, filter="data")
        finally:
            os.unlink(tmp.name)
        return skipped
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_LFS_SKIP_SMUDGE="1")
    git = ["git", "-c", "core.hooksPath=/dev/null", "-c", "protocol.file.allow=never", "-c", "core.symlinks=false"]
    subprocess.run(git + ["init", "-q", dest], check=True, env=env, timeout=60)
    subprocess.run(git + ["-C", dest, "fetch", "-q", "--depth", "1", scm_url, commit], check=True, env=env, timeout=600)
    subprocess.run(git + ["-C", dest, "checkout", "-q", "FETCH_HEAD"], check=True, env=env, timeout=300)
    shutil.rmtree(os.path.join(dest, ".git"), ignore_errors=True)
    for dirpath, _, files in os.walk(dest):
        for fn in files:
            full = os.path.join(dirpath, fn)
            if os.path.getsize(full) > MAX_MEMBER_BYTES:
                skipped.append({"path": os.path.relpath(full, dest), "bytes": os.path.getsize(full)})
                os.unlink(full)
    return skipped


def level_of(check):
    level, category, title, _, _ = tripwires.CHECKS[check]
    return {"level": level, "category": category, "title": title}


def failure_hit(r):
    return dict(id="reviewer-failed", file="", line=None, evidence="", detail=f"{r.get('label') or r['id']}: {(r.get('error') or '')[:200]}",
                **level_of("reviewer-failed"))


def strip_prose(src, dest):
    """Copy the extension without documentation and with Python comments and docstrings blanked (line numbers kept)."""
    for dirpath, _, filenames in os.walk(src):
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, src)
            if os.path.islink(full) or (re.search(r"\.(md|rst|txt|html?|pdf|docx?)$", fn, re.I)
                                        and fn != "CMakeLists.txt" and not fn.lower().startswith("requirements")):
                continue
            os.makedirs(os.path.join(dest, os.path.dirname(rel)), exist_ok=True)
            with open(full, "rb") as f:
                data = f.read()
            if fn.endswith(".py"):
                data = blank_python_prose(data.decode("utf-8", "replace")).encode()
            with open(os.path.join(dest, rel), "wb") as f:
                f.write(data)


def blank_python_prose(text):
    import ast  # noqa: PLC0415
    import io  # noqa: PLC0415
    import tokenize  # noqa: PLC0415
    lines = text.splitlines(keepends=True)
    try:
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type == tokenize.COMMENT:
                r, c = tok.start
                lines[r - 1] = lines[r - 1][:c].rstrip() + "\n"
        tree = ast.parse(text)
    except (tokenize.TokenError, IndentationError, SyntaxError, ValueError):
        return text
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                and isinstance(body[0].value.value, str):
            d = body[0]
            indent = lines[d.lineno - 1][:len(lines[d.lineno - 1]) - len(lines[d.lineno - 1].lstrip())]
            lines[d.lineno - 1] = indent + "pass\n"
            for i in range(d.lineno, d.end_lineno or d.lineno):
                lines[i] = "\n"
    return "".join(lines)


def prior_review(ext, commit):
    """The latest complete review of this extension (same commit preferred), for a panel that reviews the reviews."""
    root = os.path.join(os.path.dirname(HERE), "reviews")
    runs = [r for r in (load_json(os.path.join(root, "index.json"), {}) or {}).get(ext, []) if r.get("complete")]
    if not runs:
        return None
    r = max(runs, key=lambda r: (r.get("commit") == commit, r.get("panel") in REVIEW_PANELS, r.get("finished") or ""))
    comp = load_json(os.path.join(root, ext, r["dir"], "comparison.json"))
    meta = load_json(os.path.join(root, ext, r["dir"], "meta.json")) or {}
    if not comp:
        return None
    items = []
    for it in comp["items"][:40]:
        f = (it.get("findings") or [{}])[0]
        d = next((d for d in comp["dispute_items"] if d.get("id") and d["id"] == it.get("id")), None)
        items.append({"title": it["title"], "severity": it["severity"], "category": it["category"], "raised_by": it["raised_by"],
                      "where": f"{it.get('file')}:{it.get('line')}" if it.get("file") else "", "outcome": (d or {}).get("outcome"),
                      "unverified": it.get("unverified"), "explanation": (f.get("explanation") or "")[:300]})
    return {"panel": r["panel"], "commit": r["commit"], "same_commit": r["commit"] == commit,
            "models": [x.get("label") or x["id"] for x in meta.get("reviewers", []) if x.get("ok") and not x.get("malformed")],
            "overall": comp.get("overall", {}), "items": items}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--item", required=True, help="JSON file describing the extension (see plan.py)")
    ap.add_argument("--panel", required=True, choices=PANELS)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    item = load_json(args.item)
    panels = load_json(os.path.join(HERE, "panels.json"))
    panel = panels["panels"][args.panel]
    settings = dict(panels.get("settings", {}), **panel.get("settings", {}))

    started = now()
    commit = item.get("commit") or resolve_commit(item["scm_url"], item.get("revision"))
    ctx = dict(item, commit=commit)
    if settings.get("meta"):
        ctx["prior"] = prior_review(item["extension"], commit)
        log(f"   reviewing the earlier {ctx['prior']['panel']} review" if ctx["prior"] else "   no earlier review to check")
    outdir = os.path.join(args.out, item["extension"], f"{commit[:12]}-{args.panel}")
    os.makedirs(outdir, exist_ok=True)
    log(f"== {item['extension']} @ {commit[:12]} ({args.panel} panel)")

    agents_md = http_text(UPSTREAM_AGENTS_MD)
    with tempfile.TemporaryDirectory() as src:
        skipped = fetch_source(item["scm_url"], commit, src)
        ws = Workspace(src)
        if skipped:
            ctx["hints"] = (ctx.get("hints") or []) + [{"level": "info", "text": "Large files not available to read: " +
                                                       ", ".join(f"{s['path']} ({s['bytes'] // 1_000_000} MB)" for s in skipped[:10])}]
        log(f"   {len(ws.files)} files")
        checks = tripwires.scan(src, skipped, pypi=True)
        ctx["checks"] = checks
        log(f"   automatic checks: {sum(h['level'] == 'defect' for h in checks)} defects, {sum(h['level'] == 'check' for h in checks)} to look at")

        reviews, meta_reviewers, budget_hit = {}, [], None

        def one(reviewer):
            log(f"   reviewer {reviewer['id']} ({reviewer['model']})")
            return reviewer, agent.review(reviewer, ctx, ws, agents_md, settings, log=log)

        with concurrent.futures.ThreadPoolExecutor(len(panel["reviewers"])) as ex:
            futures = [ex.submit(one, r) for r in panel["reviewers"]]
            for fut, reviewer in zip(futures, panel["reviewers"]):
                entry = {"id": reviewer["id"], "model": reviewer["model"], "label": reviewer.get("label", reviewer["id"])}
                try:
                    _, (rev, usage, raw) = fut.result()
                    reviews[reviewer["id"]] = rev
                    write_json(os.path.join(outdir, "raw", f"{reviewer['id']}.json"), raw)
                    entry.update(ok=True, **usage)
                    write_json(os.path.join(outdir, f"{reviewer['id']}.json"), dict(rev, reviewer=entry))
                except BudgetExhausted as e:
                    budget_hit = str(e)
                    entry.update(ok=False, error="OpenRouter credit or limit reached")
                except (ModelError, Exception) as e:  # noqa: BLE001 - one reviewer failing must not lose the others
                    entry.update(ok=False, error=str(e)[:400])
                meta_reviewers.append(entry)

        # Code-only pass: one reviewer sees the code without comments, docstrings, documentation or PR text, so prose
        # that misdescribes the code cannot steer it. What only it finds is kept whatever the others say.
        blind_cfg, blind = settings.get("code_only"), None
        if blind_cfg and reviews and not budget_hit:
            with tempfile.TemporaryDirectory() as bare:
                strip_prose(src, bare)
                bctx = {"extension": item["extension"], "scm_url": item["scm_url"], "commit": commit}
                entry = {"id": blind_cfg["id"], "model": blind_cfg["model"], "label": blind_cfg.get("label", blind_cfg["id"]), "role": "code-only"}
                try:
                    log(f"   code-only reviewer {blind_cfg['id']} ({blind_cfg['model']})")
                    rev, usage, raw = agent.review(blind_cfg, bctx, Workspace(bare), agents_md, settings, log=log)
                    blind = rev
                    write_json(os.path.join(outdir, "raw", f"{blind_cfg['id']}.json"), raw)
                    entry.update(ok=True, **usage)
                    write_json(os.path.join(outdir, f"{blind_cfg['id']}.json"), dict(rev, reviewer=entry))
                except BudgetExhausted as e:
                    budget_hit = str(e)
                    entry.update(ok=False, error="OpenRouter credit or limit reached")
                except Exception as e:  # noqa: BLE001
                    entry.update(ok=False, error=str(e)[:400])
                meta_reviewers.append(entry)

        # A refusal or failure never counts as a pass, and code no model opened is recorded.
        for r in meta_reviewers:
            if not r.get("ok") and "credit or limit" not in (r.get("error") or ""):
                checks.append(failure_hit(r))
        code = [f for f in ws.files if re.search(r"\.(py|cmake|sh|bat|ps1)$|(^|/)CMakeLists\.txt$", f) and ws.text(f) is not None]
        unread = [f for f in code if f not in ws.seen]
        if unread and reviews:
            checks.append(dict(id="unread-files", file=unread[0], line=None, evidence=", ".join(unread[:8])[:300],
                               detail=f"{len(unread)} of {len(code)} code files", **level_of("unread-files")))
        write_json(os.path.join(outdir, "checks.json"), checks)

        comparison = compare(reviews, ws, checks=checks) if reviews else None
        if comparison and blind:
            comparison["items"] += code_only_items(comparison, blind, blind_cfg["id"], ws)
        if comparison and len(reviews) >= 2 and settings.get("cross_exam") and comparison["dispute_items"] and not budget_hit:
            positions = {}

            def examine(reviewer):
                return reviewer, agent.cross_examine(reviewer, ctx, ws, agents_md, comparison["dispute_items"], settings, log=log)

            ok = [r for r in panel["reviewers"] if r["id"] in reviews]
            with concurrent.futures.ThreadPoolExecutor(len(ok)) as ex:
                for fut in [ex.submit(examine, r) for r in ok]:
                    try:
                        reviewer, (plist, usage, raw) = fut.result()
                        positions[reviewer["id"]] = plist
                        write_json(os.path.join(outdir, "raw", f"{reviewer['id']}-positions.json"), raw)
                        m = next(x for x in meta_reviewers if x["id"] == reviewer["id"])
                        m["cross_exam_cost"] = usage["cost"]
                        m["cost"] = m.get("cost", 0) + usage["cost"]
                    except BudgetExhausted as e:
                        budget_hit = str(e)
                    except Exception as e:  # noqa: BLE001
                        log(f"   cross-examination failed: {e}")
            apply_positions(comparison, positions)

    if len(reviews) < 2:
        shutil.rmtree(outdir, ignore_errors=True)  # nothing worth publishing; the planner will queue it again
        errors = "; ".join(f"{r['id']}: {r.get('error', '')[:120]}" for r in meta_reviewers if not r.get("ok"))
        log(f"   fewer than two reviewers finished ({errors})")
        sys.exit(3 if budget_hit else 4)

    meta = {"extension": item["extension"], "scm_url": item["scm_url"], "revision": item.get("revision"), "commit": commit,
            "panel": args.panel, "pr": item.get("pr"), "source": item.get("source", "catalog"), "owner": item.get("owner"),
            "started": started, "finished": now(), "reviewers": meta_reviewers,
            "cost": round(sum(r.get("cost", 0) for r in meta_reviewers), 4),
            "files": len(ws.files), "large_files_skipped": skipped[:50],
            "agents_md": "Slicer/ExtensionsIndex main AGENTS.md", "rubric_version": panels.get("rubric_version", 1),
            "complete": len(reviews) >= 2, "budget_exhausted": bool(budget_hit)}
    if comparison:
        meta["escalate"] = args.panel == "triage" and needs_escalation(reviews, comparison)
        meta["counts"] = comparison["counts"]
        meta["overall"] = comparison["overall"]
        write_json(os.path.join(outdir, "comparison.json"), comparison)
    write_json(os.path.join(outdir, "meta.json"), meta)
    with open(os.path.join(outdir, "report.md"), "w") as f:
        f.write(render_report(meta, reviews, comparison))
    log(f"   done: cost ${meta['cost']:.3f}, {meta.get('counts')}")
    if budget_hit:
        log("   OpenRouter credit or limit reached; stopping")
        sys.exit(3)


if __name__ == "__main__":
    main()
