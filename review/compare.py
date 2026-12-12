"""Compare reviewers: verify quoted evidence, group matching findings, and find the disagreements."""

import re
from collections import Counter

from common import CRITERIA, RATINGS, SEVERITIES

SEV_RANK = {s: i for i, s in enumerate(SEVERITIES)}
RATING_RANK = {r: i for i, r in enumerate(RATINGS) if r != "unknown"}
STOP = set("a an the of to in for is are be and or not with without on at by from this that it its as".split())


def _norm(s):
    return re.sub(r"\s+", " ", s or "").strip()


def verify(finding, ws):
    """Check that the quoted evidence really is in the repository, preferring the cited file."""
    f = finding
    if not (f.get("evidence") or "").strip():
        return {"status": "no quote"}
    path = f.get("file") or ""
    cited = [path] if path in ws.files else [p for p in ws.files if path and p.endswith("/" + path)]
    others = [p for p in ws.files if p not in cited and ws.is_text(p)]
    needle = _norm(f["evidence"])
    first = next((_norm(x) for x in f["evidence"].splitlines() if _norm(x)), "")
    parts = [_norm(x) for x in f["evidence"].splitlines() if len(_norm(x)) >= 12]
    for group, is_cited in ((cited, True), (others, False)):
        for p in group:
            t = ws.text(p)
            if t is None:
                continue
            lines = t.splitlines()
            flat = _norm(t)
            if needle in flat:
                line = next((i for i, x in enumerate(lines, 1) if first and first in _norm(x)), None)
                near = line is None or f.get("line_start") is None or abs(line - f["line_start"]) <= 10
                status = ("verified" if near else "verified, other lines") if is_cited else "verified, other file"
                return {"status": status, "file": p, "line": line}
            hits = [x for x in parts if x in flat]
            if parts and len(hits) * 2 >= len(parts):
                line = next((i for i, x in enumerate(lines, 1) if hits[0] in _norm(x)), None)
                return {"status": "partly verified", "file": p, "line": line}
    return {"status": "file not found" if path and not cited else "quote not found"}


def _tokens(s):
    return {w for w in re.findall(r"[a-z0-9_]+", (s or "").lower()) if w not in STOP and len(w) > 2}


def _similar(a, b):
    if a["reviewer"] == b["reviewer"]:
        return False
    fa, fb = a.get("vfile") or a.get("file"), b.get("vfile") or b.get("file")
    la, lb = a.get("vline") or a.get("line_start"), b.get("vline") or b.get("line_start")
    if fa and fb and fa == fb and la and lb and abs(la - lb) <= 8:
        return True
    ta, tb = _tokens(a["title"] + " " + a.get("evidence", "")[:200]), _tokens(b["title"] + " " + b.get("evidence", "")[:200])
    if not ta or not tb:
        return False
    jac = len(ta & tb) / len(ta | tb)
    same_file = fa and fb and fa == fb
    return (a["category"] == b["category"] and jac >= 0.35) or (same_file and jac >= 0.25)


CHECK_SEVERITY = {"defect": "blocking", "check": "major", "note": "info"}


def automatic_items(checks):
    """Items for the automatic checks: deterministic, never disputed, and kept whatever the models say."""
    from tripwires import CHECKS  # noqa: PLC0415
    items = []
    for h in checks or []:
        sev = CHECK_SEVERITY[h["level"]]
        _, _, title, why, fix = CHECKS[h["id"]]
        loc = {"status": "verified", "file": h.get("file"), "line": h.get("line")}
        items.append({"title": title + (f" ({h['detail']})" if h.get("detail") else ""), "category": h["category"], "severity": sev,
                      "kind": "automatic check", "check": h["id"], "level": h["level"], "disputed": False, "unverified": False,
                      "raised_by": ["checks"], "severities": [sev], "file": h.get("file"), "line": h.get("line"),
                      "findings": [{"reviewer": "checks", "severity": sev, "title": title, "file": h.get("file"),
                                    "line_start": h.get("line"), "line_end": h.get("line"), "evidence": h.get("evidence", ""),
                                    "explanation": why + (f" ({h['more']} more like this in the file.)" if h.get("more") else ""),
                                    "suggestion": fix, "confidence": "high", "verification": loc}]})
    return items


def _same_problem(a, b):
    """Stricter than _similar: nearby lines alone are not enough to call two findings the same."""
    fa, fb = a.get("vfile") or a.get("file"), b.get("vfile") or b.get("file")
    la, lb = a.get("vline") or a.get("line_start"), b.get("vline") or b.get("line_start")
    if fa and fa == fb and la and lb and abs(la - lb) <= 2:
        return True
    ta, tb = _tokens(a["title"] + " " + (a.get("evidence") or "")[:200]), _tokens(b["title"] + " " + (b.get("evidence") or "")[:200])
    return bool(ta and tb) and len(ta & tb) / len(ta | tb) >= 0.35


def code_only_items(comparison, review, rid, ws):
    """Serious safety or environment findings that only the reviewer who saw code without comments or docs raised:
    a sign that the prose around the code may be misleading. Kept whatever the other models say."""
    known = [dict(f, category=it["category"], title=f.get("title") or it["title"], evidence=f.get("evidence") or "",
                  reviewer=f.get("reviewer") or "?", vfile=(f.get("verification") or {}).get("file"),
                  vline=(f.get("verification") or {}).get("line"))
             for it in comparison["items"] if it["kind"] != "automatic check" for f in it["findings"]]
    out = []
    for f in review.get("findings", []):
        if f["category"] not in ("safety", "environment") or SEV_RANK[f["severity"]] < SEV_RANK["major"]:
            continue
        v = verify(f, ws)
        mine = dict(f, reviewer=rid, vfile=v.get("file"), vline=v.get("line"))
        if any(_same_problem(mine, k) for k in known) or not str(v.get("status", "")).startswith(("verified", "partly")):
            continue
        out.append({"title": f["title"], "category": f["category"], "severity": "major", "kind": "code-only",
                    "disputed": False, "unverified": False, "raised_by": [rid], "severities": [f["severity"]],
                    "file": v.get("file") or f.get("file"), "line": v.get("line") or f.get("line_start"),
                    "suspicious": bool(f.get("suspicious")),
                    "findings": [{k: f.get(k) for k in ("severity", "title", "file", "line_start", "line_end", "evidence",
                                                        "explanation", "suggestion", "confidence", "suspicious")}
                                 | {"reviewer": rid, "verification": v}]})
    return out


def compare(reviews, ws, checks=None):
    """reviews: {reviewer_id: review}. Returns the comparison structure stored as comparison.json."""
    reviewers = sorted(reviews)
    findings = []
    for rid in reviewers:
        for i, f in enumerate(reviews[rid]["findings"]):
            v = verify(f, ws)
            f["verification"] = v
            findings.append(dict(f, reviewer=rid, key=f"{rid}:{i}", vfile=v.get("file"), vline=v.get("line")))

    # Group findings that describe the same problem (greedy, at most one finding per reviewer per group).
    groups = []
    for f in sorted(findings, key=lambda x: -SEV_RANK[x["severity"]]):
        for g in groups:
            if f["reviewer"] not in {m["reviewer"] for m in g} and any(_similar(f, m) for m in g):
                g.append(f)
                break
        else:
            groups.append([f])

    n = len(reviewers)
    items = []
    for g in groups:
        sev = [SEV_RANK[m["severity"]] for m in g]
        lead = max(g, key=lambda m: (SEV_RANK[m["severity"]], m["verification"]["status"].startswith("verified")))
        verified = [m for m in g if m["verification"]["status"].startswith(("verified", "partly"))]
        raised = sorted({m["reviewer"] for m in g})
        if len(raised) == n:
            kind = "consensus" if max(sev) - min(sev) <= 1 else "severity dispute"
        elif len(raised) > 1:
            kind = "partial" if max(sev) - min(sev) <= 1 else "severity dispute"
        else:
            kind = "single"
        important = max(sev) >= SEV_RANK["major"]
        disputed = kind == "severity dispute" or (kind in ("single", "partial") and important)
        unverified = not verified and any(m.get("evidence") for m in g)
        items.append({
            "title": lead["title"], "category": lead["category"], "severity": lead["severity"],
            "kind": kind, "disputed": disputed and not unverified, "unverified": unverified,
            "suspicious": any(m.get("suspicious") for m in g) and not unverified,
            "raised_by": raised, "severities": [m["severity"] for m in g],
            "file": lead.get("vfile") or lead.get("file"), "line": lead.get("vline") or lead.get("line_start"),
            "findings": [{k: m.get(k) for k in ("reviewer", "severity", "title", "file", "line_start", "line_end",
                                                  "evidence", "explanation", "suggestion", "confidence", "verification",
                                                  "suspicious")}
                         for m in sorted(g, key=lambda m: m["reviewer"])]})
    items.sort(key=lambda it: (not it["disputed"], it["kind"] != "consensus", -SEV_RANK[it["severity"]], it["title"]))
    items = automatic_items(checks) + items

    matrix, rating_disputes = {}, {}
    for c in CRITERIA:
        row = {rid: reviews[rid]["ratings"][c]["rating"] for rid in reviewers}
        matrix[c] = row
        ranks = [RATING_RANK[v] for v in row.values() if v in RATING_RANK]
        if len(ranks) >= 2 and max(ranks) - min(ranks) >= 2:
            rating_disputes[c] = row
    overall = {rid: reviews[rid]["overall"] for rid in reviewers}

    disputes, k = [], 0
    for it in items:
        if it["disputed"]:
            k += 1
            it["id"] = f"D{k}"
            disputes.append(it)
    for c, row in rating_disputes.items():
        k += 1
        disputes.append({"id": f"D{k}", "title": f"Rating of {c}", "category": c, "severity": "major", "kind": "rating dispute",
                         "raised_by": sorted(row), "severities": [], "findings": [], "rating_dispute": row})
    return {"reviewers": reviewers, "items": items, "matrix": matrix, "overall": overall,
            "disputes": [d["id"] for d in disputes], "dispute_items": disputes,
            "counts": {"consensus": sum(it["kind"] == "consensus" for it in items),
                       "disputed": len(disputes), "single": sum(it["kind"] == "single" for it in items),
                       "unverified": sum(it["unverified"] for it in items), "total": len(items),
                       "defects": sum(it["kind"] == "automatic check" and it["severity"] == "blocking" for it in items),
                       "suspicious": sum(bool(it.get("suspicious")) for it in items)}}


def _median(values, order):
    ranked = sorted(order.index(v) for v in values)
    return order[ranked[(len(ranked) - 1) // 2]] if ranked else None  # lower median on ties


SUPPORTS = {"blocking": "blocking", "major": "concern", "minor": "minor", "info": "ok"}


def evidence_rating(comparison, category):
    """The rating a criterion's agreed findings support: the worst finding most reviewers raised or judged real."""
    n = len(comparison["reviewers"])
    worst = None
    for it in comparison["items"]:
        if it["category"] != category or it.get("unverified"):
            continue
        if it.get("id"):
            sev = it.get("settled_severity") if str(it.get("outcome", "")).startswith("real") else None
        else:
            sticky = it["kind"] in ("automatic check", "code-only") or it.get("suspicious")
            sev = _median(it["severities"], SEVERITIES) if (sticky or len(it["raised_by"]) * 2 > n or it["kind"] == "consensus") else None
        if sev and (worst is None or SEV_RANK[sev] > SEV_RANK[worst]):
            worst = sev
    return SUPPORTS[worst] if worst else "ok"


def apply_positions(comparison, positions):
    """positions: {reviewer_id: [{item, real, severity, rating, reason}]}. Summarizes each dispute after re-checking.

    Positions already stored on the dispute items are kept, so this can be re-run on a stored comparison.
    """
    by_id = {d["id"]: d for d in comparison["dispute_items"]}
    for rid, plist in positions.items():
        for p in plist:
            d = by_id.get(p["item"])
            if d is not None:
                d.setdefault("positions", {})[rid] = p
    rating_order = [r for r in RATINGS if r != "unknown"]
    # Findings first: a disputed rating is settled against the findings the panel agreed on.
    for d in sorted(comparison["dispute_items"], key=lambda d: bool(d.get("rating_dispute"))):
        ps = list((d.get("positions") or {}).values())
        d.pop("settled_rating", None)
        if d.get("rating_dispute"):
            given = [p["rating"] for p in ps if p.get("rating") in rating_order]
            if not given:  # nobody re-rated: fall back to the original ratings
                given = [v for v in d["rating_dispute"].values() if v in rating_order]
            top, k = Counter(given).most_common(1)[0] if given else (None, 0)
            ranks = [rating_order.index(g) for g in given]
            if given and max(ranks) - min(ranks) <= 1:
                d["settled_rating"] = _median(given, rating_order)
                d["outcome"] = f"settled: {d['settled_rating']} ({', '.join(given)})"
            elif len(given) >= 3 and k * 2 > len(given):
                d["settled_rating"] = top
                d["outcome"] = f"settled by majority: {top} ({k} of {len(given)})"
            else:
                d["settled_rating"] = evidence_rating(comparison, d["category"])
                d["outcome"] = f"settled by the findings: {d['settled_rating']} ({', '.join(given)})"
            continue
        if not ps:
            d["outcome"] = "not re-checked"
            continue
        yes = [p for p in ps if p["real"] == "yes"]
        no = [p for p in ps if p["real"] == "no"]
        if len(yes) * 2 > len(ps):
            sev = _median([p["severity"] or d["severity"] for p in yes], SEVERITIES)
            d["outcome"] = f"real, {sev} ({len(yes)} of {len(ps)})"
            d["settled_severity"] = sev
        elif len(no) * 2 > len(ps):
            d["outcome"] = f"not a problem ({len(no)} of {len(ps)})"
        else:
            d["outcome"] = "still disputed"
    comparison["counts"]["open_disputes"] = sum(d.get("outcome", "").startswith(("still", "not re-checked"))
                                                for d in comparison["dispute_items"])
    return comparison


def needs_escalation(reviews, comparison):
    """For a first-pass (triage) review: does this extension deserve the full panel?"""
    if comparison["counts"]["disputed"] or comparison["counts"]["unverified"]:
        return True
    if any(it.get("suspicious") or (it["kind"] == "automatic check" and it["severity"] == "blocking") for it in comparison["items"]):
        return True
    for r in reviews.values():
        if r["overall"] in ("needs fixes", "do not accept", "incomplete"):
            return True
        if any(v["rating"] in ("concern", "blocking") for v in r["ratings"].values()):
            return True
        if any(f["severity"] in ("major", "blocking") for f in r["findings"]):
            return True
    return False
