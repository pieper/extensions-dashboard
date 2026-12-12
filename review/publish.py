#!/usr/bin/env python3
"""Validate review results produced by run_review.py, file them under reviews/, and open or update issues.

Runs in a job that has write access to this repository but never sees the extension source or the
OpenRouter key. Everything it reads from the review job is treated as untrusted data: names are checked,
JSON is re-normalized, and report.md is rebuilt here rather than copied.

Usage: publish.py --in OUTDIR [--issues] [--pages-url URL]
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (CRITERIA, OVERALL, PANELS, RATINGS, REVIEW_PANELS, SEVERITIES, is_malformed, load_json,  # noqa: E402
                    normalize_review, write_json)
from compare import apply_positions  # noqa: E402
from report import neutralize, render_issue, render_pr_comment, render_report, suggested_action  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REVIEWS = os.path.join(ROOT, "reviews")
EXT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.+-]{0,99}$")
DIR_RE = re.compile(r"^[0-9a-f]{12}-(" + "|".join(PANELS) + r")$")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,30}$")
LABELS = {"ai-review": "1f6feb", "needs-human": "d93f0b", "disputed": "8250df", "pr": "0e8a16", "catalog": "c5def5",
          "verdict: ok": "2da44e", "verdict: concerns": "fbca04", "verdict: blocking": "b60205"}


def s(v, n=2000):
    return str(v if v is not None else "")[:n]


def clean_meta(m, ext, d):
    reviewers = []
    for r in (m.get("reviewers") or [])[:8]:
        if not isinstance(r, dict) or not ID_RE.match(str(r.get("id", ""))):
            continue
        reviewers.append({"id": r["id"], "model": s(r.get("model"), 100), "label": s(r.get("label"), 60), "ok": bool(r.get("ok")),
                          "error": s(r.get("error"), 400) if r.get("error") else None,
                          "cost": float(r.get("cost") or 0), "turns": int(r.get("turns") or 0),
                          "tool_calls": int(r.get("tool_calls") or 0), "prompt_tokens": int(r.get("prompt_tokens") or 0),
                          "completion_tokens": int(r.get("completion_tokens") or 0),
                          "cross_exam_cost": float(r.get("cross_exam_cost") or 0), "malformed": bool(r.get("malformed")),
                          "role": "code-only" if r.get("role") == "code-only" else None})
    commit = s(m.get("commit"), 40)
    if not re.fullmatch(r"[0-9a-f]{40}", commit) or not d.startswith(commit[:12]):
        raise ValueError("commit does not match the folder name")
    counts = {k: int(v) for k, v in (m.get("counts") or {}).items() if k in
              ("consensus", "disputed", "single", "unverified", "total", "open_disputes") and isinstance(v, int)}
    ids = {r["id"] for r in reviewers}
    return {"extension": ext, "scm_url": s(m.get("scm_url"), 300), "revision": s(m.get("revision"), 200) or None,
            "commit": commit, "panel": d.split("-", 1)[1], "pr": int(m["pr"]) if str(m.get("pr") or "").isdigit() else None,
            "source": "pr" if m.get("source") == "pr" else "catalog", "owner": s(m.get("owner"), 100),
            "started": s(m.get("started"), 25), "finished": s(m.get("finished"), 25), "reviewers": reviewers,
            "cost": round(sum(r["cost"] for r in reviewers), 4), "files": int(m.get("files") or 0),
            "large_files_skipped": [{"path": s(x.get("path"), 300), "bytes": int(x.get("bytes") or 0)}
                                    for x in (m.get("large_files_skipped") or [])[:50] if isinstance(x, dict)],
            "agents_md": s(m.get("agents_md"), 100), "rubric_version": int(m.get("rubric_version") or 1),
            "complete": bool(m.get("complete")), "budget_exhausted": bool(m.get("budget_exhausted")),
            "escalate": bool(m.get("escalate")), "counts": counts,
            "overall": {k: v for k, v in (m.get("overall") or {}).items() if k in ids and v in OVERALL}}


def clean_comparison(c, ids):
    """Rebuild the comparison from known fields only."""
    if not isinstance(c, dict):
        return None
    ratings = set(RATINGS)
    ids = set(ids) | {"checks"}  # automatic checks appear as their own "reviewer"

    def finding(f):
        v = f.get("verification") if isinstance(f.get("verification"), dict) else {}
        return {"reviewer": s(f.get("reviewer"), 30) if f.get("reviewer") in ids else "?",
                "severity": f.get("severity") if f.get("severity") in SEVERITIES else "minor",
                "title": s(f.get("title"), 200), "file": s(f.get("file"), 300), "line_start": _int(f.get("line_start")),
                "line_end": _int(f.get("line_end")), "evidence": s(f.get("evidence"), 1200),
                "explanation": s(f.get("explanation"), 1500), "suggestion": s(f.get("suggestion"), 800),
                "confidence": f.get("confidence") if f.get("confidence") in ("high", "medium", "low") else "medium",
                "suspicious": f.get("suspicious") is True,
                "verification": {"status": s(v.get("status"), 40), "file": s(v.get("file"), 300) or None, "line": _int(v.get("line"))}}

    def item(it):
        out = {"title": s(it.get("title"), 200), "category": it.get("category") if it.get("category") in CRITERIA else "soundness",
               "severity": it.get("severity") if it.get("severity") in SEVERITIES else "minor", "kind": s(it.get("kind"), 30),
               "disputed": bool(it.get("disputed")), "unverified": bool(it.get("unverified")),
               "raised_by": [x for x in (it.get("raised_by") or []) if x in ids],
               "severities": [x for x in (it.get("severities") or []) if x in SEVERITIES],
               "file": s(it.get("file"), 300) or None, "line": _int(it.get("line")),
               "findings": [finding(f) for f in (it.get("findings") or [])[:8] if isinstance(f, dict)],
               "suspicious": it.get("suspicious") is True}
        if it.get("kind") == "automatic check":
            out.update(check=s(it.get("check"), 40), level=it.get("level") if it.get("level") in ("defect", "check", "note") else "check")
        if it.get("id"):
            out["id"] = s(it["id"], 10)
        if isinstance(it.get("rating_dispute"), dict):
            out["rating_dispute"] = {k: v for k, v in it["rating_dispute"].items() if k in ids and v in ratings}
        if it.get("outcome"):
            out["outcome"] = s(it["outcome"], 80)
        if isinstance(it.get("positions"), dict):
            out["positions"] = {k: {"item": s(p.get("item"), 10), "real": p.get("real") if p.get("real") in ("yes", "no", "unsure") else "unsure",
                                    "severity": p.get("severity") if p.get("severity") in SEVERITIES else None,
                                    "rating": p.get("rating") if p.get("rating") in ratings else None, "reason": s(p.get("reason"), 1200)}
                                for k, p in it["positions"].items() if k in ids and isinstance(p, dict)}
        if it.get("settled_severity") in SEVERITIES:
            out["settled_severity"] = it["settled_severity"]
        if it.get("settled_rating") in ratings:
            out["settled_rating"] = it["settled_rating"]
        return out

    items = [item(it) for it in (c.get("items") or [])[:200] if isinstance(it, dict)]
    disputes = [item(it) for it in (c.get("dispute_items") or [])[:60] if isinstance(it, dict)]
    return {"reviewers": [r for r in (c.get("reviewers") or []) if r in ids and r != "checks"], "items": items, "dispute_items": disputes,
            "disputes": [d["id"] for d in disputes if d.get("id")],
            "matrix": {cr: {k: v for k, v in (row or {}).items() if k in ids and v in ratings}
                       for cr, row in (c.get("matrix") or {}).items() if cr in CRITERIA},
            "overall": {k: v for k, v in (c.get("overall") or {}).items() if k in ids and v in OVERALL},
            "counts": {k: int(v) for k, v in (c.get("counts") or {}).items() if isinstance(v, int)}}


def _int(v):
    try:
        return int(v) if v not in (None, "") else None
    except (TypeError, ValueError):
        return None


def gh(*args, input=None):
    r = subprocess.run(["gh", *args], capture_output=True, text=True, input=input)
    if r.returncode:
        raise RuntimeError(f"gh {' '.join(args[:3])} failed: {r.stderr.strip()[:300]}")
    return r.stdout


def file_issue(meta, comparison, index_runs, pages_url):
    """Open an issue for a review (not a first pass), or comment on the extension's open one. Returns the issue number."""
    report_url = review_url(pages_url, meta)
    body = render_issue(meta, comparison, report_url, pages_url + "/")
    open_issue = None
    for r in reversed(index_runs):
        if r.get("issue"):
            state = json.loads(gh("issue", "view", str(r["issue"]), "--json", "state"))["state"]
            if state == "OPEN":
                open_issue = r["issue"]
            break
    disputed = bool(comparison and comparison["dispute_items"])
    if open_issue:
        gh("issue", "comment", str(open_issue), "--body-file", "-",
           input=f"New review of commit `{meta['commit'][:12]}`.\n\n" + body)
        gh("issue", "edit", str(open_issue), "--add-label", "needs-human" + (",disputed" if disputed else ""))
        return open_issue
    labels = ["ai-review", "needs-human", "pr" if meta["source"] == "pr" else "catalog"] + (["disputed"] if disputed else [])
    url = gh("issue", "create", "--title", neutralize(f"AI review: {meta['extension']} ({meta['commit'][:7]})"),
             "--label", ",".join(labels), "--body-file", "-", input=body).strip()
    return int(url.rstrip("/").rsplit("/", 1)[1])


def review_url(pages_url, meta):
    return f"{pages_url.rstrip('/')}/review.html?ext={meta['extension']}&dir={meta['commit'][:12]}-{meta['panel']}"


def write_reports(dest, meta, reviews, comparison, pages_url):
    with open(os.path.join(dest, "report.md"), "w") as f:
        f.write(render_report(meta, reviews, comparison))
    if comparison:
        with open(os.path.join(dest, "comment.md"), "w") as f:
            f.write(render_pr_comment(meta, comparison, review_url(pages_url, meta)))


def settle(meta, reviews, comparison):
    """Mark reviewers whose submission was garbled, and summarize the disputes with the current rules."""
    for r in meta["reviewers"]:
        r["malformed"] = bool(r.get("ok") and is_malformed(reviews.get(r["id"])))
    bad = {r["id"] for r in meta["reviewers"] if r["malformed"]}
    meta["overall"] = {k: v for k, v in (meta.get("overall") or {}).items() if k not in bad}
    if comparison:
        apply_positions(comparison, {})
        meta["counts"] = dict(comparison["counts"])


def index_entry(meta, comparison):
    return {"dir": f"{meta['commit'][:12]}-{meta['panel']}", "commit": meta["commit"], "panel": meta["panel"], "pr": meta["pr"],
            "source": meta["source"], "owner": meta["owner"], "finished": meta["finished"], "cost": meta["cost"],
            "counts": meta["counts"], "overall": meta["overall"], "escalate": meta["escalate"], "complete": meta["complete"],
            "models": [r["model"] for r in meta["reviewers"] if r["ok"] and not r.get("malformed")],
            "malformed": [r["id"] for r in meta["reviewers"] if r.get("malformed")],
            "action": suggested_action(comparison) if comparison else None}


def rebuild(pages_url):
    """Re-derive every stored review with the current rules and templates (no model calls)."""
    index = load_json(os.path.join(REVIEWS, "index.json"), {}) or {}
    for ext, runs in index.items():
        for i, r in enumerate(runs):
            dest = os.path.join(REVIEWS, ext, r["dir"])
            meta = load_json(os.path.join(dest, "meta.json"))
            if not meta:
                continue
            reviews = {x["id"]: load_json(os.path.join(dest, f"{x['id']}.json")) for x in meta["reviewers"]
                       if os.path.exists(os.path.join(dest, f"{x['id']}.json"))}
            comparison = load_json(os.path.join(dest, "comparison.json"))
            settle(meta, reviews, comparison)
            write_json(os.path.join(dest, "meta.json"), meta)
            if comparison:
                write_json(os.path.join(dest, "comparison.json"), comparison)
            write_reports(dest, meta, reviews, comparison, pages_url)
            runs[i] = dict(index_entry(meta, comparison), **{k: r[k] for k in ("issue",) if k in r})
    write_json(os.path.join(REVIEWS, "index.json"), dict(sorted(index.items())))


def clean_hit(h):
    from tripwires import CHECKS  # noqa: PLC0415
    if not isinstance(h, dict) or h.get("id") not in CHECKS:
        return None
    level, category, title, _, _ = CHECKS[h["id"]]
    return {"id": h["id"], "level": level, "category": category, "title": title, "file": s(h.get("file"), 300),
            "line": _int(h.get("line")), "evidence": s(h.get("evidence"), 300), "detail": s(h.get("detail"), 300),
            "more": _int(h.get("more"))}


def file_checks(indir):
    """Validate the automatic-check results of run_checks.py and store them under reviews/checks/."""
    done = []
    for fn in sorted(os.listdir(indir)) if os.path.isdir(indir) else []:
        ext = fn[:-5] if fn.endswith(".json") else ""
        r = load_json(os.path.join(indir, fn))
        if not EXT_RE.match(ext) or not isinstance(r, dict) or r.get("extension") != ext \
                or not re.fullmatch(r"[0-9a-f]{40}", str(r.get("commit", ""))):
            print(f"skipping unexpected checks file {fn!r}", file=sys.stderr)
            continue
        hits = [x for x in (clean_hit(h) for h in (r.get("hits") or [])[:300]) if x]
        write_json(os.path.join(REVIEWS, "checks", f"{ext}.json"), {
            "extension": ext, "scm_url": s(r.get("scm_url"), 300), "commit": r["commit"], "pr": _int(r.get("pr")),
            "source": "pr" if r.get("source") == "pr" else "catalog", "checked": s(r.get("checked"), 25),
            "version": _int(r.get("version")), "hits": hits})
        done.append(f"{ext} ({sum(h['level'] == 'defect' for h in hits)} defects)")
    return done


def answer_request(number, extension, published, pages_url, run_url):
    """Report a requested review on the issue that asked for it, then close that issue."""
    done = [(m, e) for ext, m, e in published if ext.lower() == extension.lower()]
    if done:
        meta, entry = done[-1]
        body = (f"Done: [{meta['panel']} review of {meta['extension']}]({review_url(pages_url, meta)}) at commit "
                f"`{meta['commit'][:12]}`, ${meta['cost']:.2f}. Suggested action: **{entry.get('action') or 'none'}**."
                + (f" Discussion: #{entry['issue']}." if entry.get("issue") else ""))
    else:
        body = "The review did not finish (see the workflow run" + (f": {run_url}" if run_url else "") + ")."
    try:
        gh("issue", "comment", str(number), "--body", body)
        gh("issue", "close", str(number))
    except RuntimeError as e:
        print(f"could not answer request #{number}: {e}", file=sys.stderr)


def record_failures(indir):
    """Remember reviews that failed, so the planner can skip them for a while instead of retrying every batch."""
    raw = load_json(os.path.join(indir, "_failures.json"), []) or []
    path = os.path.join(REVIEWS, "failures.json")
    known = load_json(path, []) or []
    for f in raw[:100]:
        if isinstance(f, dict) and EXT_RE.match(str(f.get("extension", ""))):
            known.append({"extension": f["extension"], "panel": f.get("panel") if f.get("panel") in PANELS else None,
                          "when": s(f.get("when"), 25), "error": s(f.get("error"), 300)})
    if raw:
        write_json(path, known[-500:])


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--in", dest="indir", required=True)
    ap.add_argument("--issues", action="store_true", help="Open or update GitHub issues for full-panel reviews")
    ap.add_argument("--pages-url", default="")
    ap.add_argument("--rebuild", action="store_true", help="Regenerate report.md and comment.md of all stored reviews")
    ap.add_argument("--request-issue", type=int, help="Issue that asked for this run: report the result there and close it")
    ap.add_argument("--request-extension", default="", help="The extension that issue asked about")
    ap.add_argument("--run-url", default="")
    ap.add_argument("--checks-in", help="Output folder of run_checks.py")
    args = ap.parse_args()
    if args.rebuild:
        rebuild(args.pages_url)
        return
    if os.path.isdir(args.indir):
        record_failures(args.indir)
    checked = file_checks(args.checks_in) if args.checks_in else []
    index_path = os.path.join(REVIEWS, "index.json")
    index = load_json(index_path, {}) or {}
    if args.issues:
        for name, color in LABELS.items():
            subprocess.run(["gh", "label", "create", name, "--color", color, "--force"], capture_output=True)
    added, published = [], []
    for ext in sorted(os.listdir(args.indir)) if os.path.isdir(args.indir) else []:
        if not os.path.isdir(os.path.join(args.indir, ext)):
            continue
        if not EXT_RE.match(ext):
            print(f"skipping unexpected entry {ext!r}", file=sys.stderr)
            continue
        for d in sorted(os.listdir(os.path.join(args.indir, ext))):
            src = os.path.join(args.indir, ext, d)
            if not DIR_RE.match(d) or not os.path.isdir(src):
                print(f"skipping unexpected folder {ext}/{d!r}", file=sys.stderr)
                continue
            try:
                meta = clean_meta(load_json(os.path.join(src, "meta.json"), {}), ext, d)
            except (ValueError, TypeError, KeyError) as e:
                print(f"skipping {ext}/{d}: bad meta.json ({e})", file=sys.stderr)
                continue
            if sum(r["ok"] for r in meta["reviewers"]) < 2:
                print(f"skipping {ext}/{d}: fewer than two reviewers finished", file=sys.stderr)
                continue
            ids = {r["id"] for r in meta["reviewers"]}
            reviews = {}
            for rid in ids:
                raw = load_json(os.path.join(src, f"{rid}.json"))
                if isinstance(raw, dict) and os.path.getsize(os.path.join(src, f"{rid}.json")) < 3_000_000:
                    reviews[rid] = normalize_review(raw)
            comparison = clean_comparison(load_json(os.path.join(src, "comparison.json")), set(reviews))
            settle(meta, reviews, comparison)
            dest = os.path.join(REVIEWS, ext, d)
            shutil.rmtree(dest, ignore_errors=True)
            os.makedirs(dest)
            write_json(os.path.join(dest, "meta.json"), meta)
            for rid, rev in reviews.items():
                write_json(os.path.join(dest, f"{rid}.json"), rev)
            if comparison:
                write_json(os.path.join(dest, "comparison.json"), comparison)
            write_reports(dest, meta, reviews, comparison, args.pages_url)
            runs = [r for r in index.get(ext, []) if r.get("dir") != d]
            entry = index_entry(meta, comparison)
            if args.issues and meta["panel"] in REVIEW_PANELS and meta["complete"]:
                try:
                    # Look through every earlier run, including one of this same commit, so a re-run reuses its issue.
                    entry["issue"] = file_issue(meta, comparison, index.get(ext, []), args.pages_url.rstrip("/"))
                except RuntimeError as e:
                    print(f"issue for {ext}: {e}", file=sys.stderr)
            index[ext] = runs + [entry]
            added.append(f"{ext} ({meta['panel']}, ${meta['cost']:.2f})")
            published.append((ext, meta, entry))
    write_json(index_path, dict(sorted(index.items())))
    if args.issues and args.request_issue:
        answer_request(args.request_issue, args.request_extension, published, args.pages_url, args.run_url)
    print("published: " + (", ".join(added) or "nothing") + (f"; checks: {', '.join(checked)}" if checked else ""), file=sys.stderr)
    if os.environ.get("GITHUB_OUTPUT"):
        summary = "; ".join(added + ([f"automatic checks of {len(checked)} extensions"] if checked else []))
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"summary={summary[:900]}\n")


if __name__ == "__main__":
    main()
