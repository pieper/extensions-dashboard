// One AI review: ratings side by side, disagreements first, then agreed and single-reviewer findings.
(function () {
  "use strict";
  var U = window.TriageUtil, h = U.h, a = U.a;
  var NAME_RE = /^[A-Za-z0-9][A-Za-z0-9_.+-]{0,99}$/, DIR_RE = /^[0-9a-f]{12}-(triage|standard|full|deep)$/;
  var PANEL_NAME = { triage: "first-pass panel", standard: "quick panel (small models)", full: "full panel", deep: "deep review (larger models checking the earlier review)" };
  var meta, data, labels = {};

  function verification(v) {
    var st = (v && v.status) || "n/a";
    var cls = /^verified/.test(st) ? "good" : st === "partly verified" ? "warn" : st === "no quote" || st === "n/a" ? "info" : "bad";
    return h("span", { class: "hint " + cls, text: "quote " + st });
  }

  function where(f) {
    var v = f.verification || {}, path = v.file || f.file, line = v.line || f.line_start;
    if (!path) return h("span", { class: "by", text: "no file cited" });
    return a(U.sourceUrl(meta.scm_url, meta.commit, path, line), path + (line ? ":" + line : ""), "code");
  }

  function finding(f) {
    return h("div", { class: "finding" },
      h("div", { class: "head" }, h("span", { class: "who", text: labels[f.reviewer] || f.reviewer }),
        h("span", { class: "pill " + sevClass(f.severity), text: f.severity }), h("span", { class: "by", text: f.confidence + " confidence" }),
        where(f), verification(f.verification)),
      f.title ? h("div", { class: "step", text: f.title }) : null,
      h("div", { class: "ctx", text: f.explanation }),
      f.evidence ? h("pre", { class: "entry", text: f.evidence }) : null,
      f.suggestion ? h("div", { class: "by", text: "Suggestion: " + f.suggestion }) : null);
  }

  function sevClass(s) { return s === "blocking" ? "bad" : s === "major" ? "warn" : s === "minor" ? "muted" : "muted"; }

  function item(it, open) {
    var det = h("details", { class: "pr", open: open || null });
    det.appendChild(h("summary", null,
      h("span", { class: "stripe " + sevClass(it.severity) }),
      h("span", { class: "prnum", text: it.id || "" }),
      h("span", { class: "s-name" }, it.title, h("span", { class: "by", text: it.category + " · raised by " + it.raised_by.map(function (r) { return labels[r] || r; }).join(", ") })),
      h("span", { class: "pill " + sevClass(it.severity), text: it.kind === "rating dispute" ? "ratings differ" : it.severities.join(" / ") || it.severity }),
      it.suspicious ? h("span", { class: "pill bad", text: "possibly deliberate" }) : null,
      it.outcome ? h("span", { class: "pill " + (/^real, (blocking|major)/.test(it.outcome) ? "bad" : /^real/.test(it.outcome) ? "warn" : /^(not a problem|settled)/.test(it.outcome) ? "ok" : "new"), text: it.outcome }) :
        it.unverified ? h("span", { class: "pill bad", text: "quote not found" }) : h("span"),
      h("span")));
    var body = h("div", { class: "body" });
    if (it.rating_dispute) {
      body.appendChild(h("p", { class: "ctx", text: "Ratings of " + it.category + ": " + Object.keys(it.rating_dispute).map(function (k) { return (labels[k] || k) + " " + it.rating_dispute[k]; }).join(", ") }));
    }
    (it.findings || []).forEach(function (f) { body.appendChild(finding(f)); });
    var pos = it.positions || {};
    if (Object.keys(pos).length) {
      body.appendChild(h("h4", { text: "Second round: each model re-checked the code" }));
      body.appendChild(h("ul", { class: "hintlist" }, Object.keys(pos).map(function (k) {
        var p = pos[k];
        var said = p.rating ? "rates it " + p.rating : p.real === "yes" ? "real" + (p.severity ? ", " + p.severity : "") : p.real === "no" ? "not real" : "unsure";
        return h("li", { class: p.real === "yes" ? "warn" : p.real === "no" ? "" : "info" },
          h("b", { text: (labels[k] || k) + ": " + said }), " " + p.reason);
      })));
    }
    det.appendChild(body);
    return det;
  }

  var ACTION_CLASS = { "merge": "ok", "merge with suggestions": "ok", "raise major issues": "warn", "decide disputes first": "new",
    "changes needed": "bad", "check possible malice": "bad" };

  // The draft comment: editable, copied with one click, then pasted on the PR (or an issue on the extension's repository).
  // Larger models re-check this review; started by opening an issue (see the dashboard's request workflow).
  function deepLink() {
    var info = (data || {}).deep_review || {};
    if (meta.panel === "deep" || !/^[\w.-]+\/[\w.-]+$/.test((data || {}).self_repo || "")) return null;
    var cost = info.estimate_usd ? "about $" + Math.round(info.estimate_usd) : "a few dollars";
    var body = "Please run a deep review of " + meta.extension + (meta.pr ? " (Slicer/ExtensionsIndex#" + meta.pr + ")" : "") + ": " +
      ((info.models || []).join(", ") || "larger models") + " check the earlier AI review against the code and look for anything it missed.\n\n" +
      "Submitting this issue starts the review (" + cost + " from the OpenRouter key); the result is posted here and on the dashboard. " +
      "Only this repository's owner and collaborators can start one.";
    return a("https://github.com/" + data.self_repo + "/issues/new?title=" + encodeURIComponent("Deep review: " + meta.extension) +
      "&body=" + encodeURIComponent(body), "Ask for a deep review (" + cost + ")", "fbtn");
  }

  function renderDraft(text, action, summary) {
    var sec = document.getElementById("draft-section");
    if (!text) { U.fill(sec); return; }
    var editor = U.draftEditor(text, Math.min(24, text.split("\n").length + 2)), box = editor.box;
    var status = h("span", { class: "by", role: "status" });
    var copy = h("button", { class: "fbtn on", type: "button", text: "Copy comment", onclick: function () {
      var done = function () { status.textContent = "Copied. Paste it on GitHub."; };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(box.value).then(done, function () { box.select(); status.textContent = "Select-all is done; copy with Ctrl/Cmd+C."; });
      } else { box.select(); status.textContent = "Copy with Ctrl/Cmd+C."; }
    } });
    var repo = (meta.scm_url || "").replace(/\.git$/, "").replace(/\/$/, "");
    var target = meta.pr ? a("https://github.com/Slicer/ExtensionsIndex/pull/" + meta.pr, "Open PR #" + meta.pr, "fbtn") :
      /^https:\/\/github\.com\//.test(repo) ? a(repo + "/issues/new?title=" + encodeURIComponent("Suggestions from a Slicer extension review") +
        (text.length < 6000 ? "&body=" + encodeURIComponent(text) : ""), "Open an issue on " + repo.replace("https://github.com/", ""), "fbtn") : null;
    U.fill(sec,
      h("h2", null, "Draft comment ", action ? h("span", { class: "pill " + (ACTION_CLASS[action] || "muted"), text: "suggested: " + action }) : null),
      h("p", { class: "by", text: "Built from the findings most models judged real; unsettled disagreements are left out for you to decide. Edit here, copy, and paste it on GitHub. Nothing is posted automatically." }),
      editor.el,
      h("div", { class: "fbtns" }, copy, target, summary && summary.issue ? a(summary.issue.url, "Review issue (set the verdict label)", "fbtn") : null,
        deepLink(), status));
  }

  function render(comparison, reviews, summary) {
    var rids = comparison ? comparison.reviewers : Object.keys(reviews);
    meta.reviewers.forEach(function (r) { labels[r.id] = r.label || r.id; });
    document.getElementById("title").textContent = "AI review: " + meta.extension;
    document.title = "AI review: " + meta.extension;
    U.fill(document.getElementById("sub"), 
      a(meta.scm_url.replace(/\.git$/, ""), meta.scm_url.replace(/^https?:\/\//, "").replace(/\.git$/, "")), " at ",
      a(meta.scm_url.replace(/\.git$/, "") + "/tree/" + meta.commit, meta.commit.slice(0, 12)),
      " · " + (meta.pr ? "PR " : "catalog entry"), meta.pr ? a("https://github.com/Slicer/ExtensionsIndex/pull/" + meta.pr, "#" + meta.pr) : null,
      " · " + (PANEL_NAME[meta.panel] || meta.panel) + " · " + U.fmtDate(meta.finished) + " · $" + meta.cost.toFixed(2));
    var v = summary && summary.verdict;
    U.fill(document.getElementById("verdict"), v ? h("p", null, h("span", { class: "pill " + U.VERDICT[v][1], text: U.VERDICT[v][0] }), " ", summary.issue ? a(summary.issue.url, "discussion") : null) :
      h("p", { class: "by" }, "No maintainer verdict yet.", summary && summary.issue ? [" ", a(summary.issue.url, "Review issue")] : meta.panel === "triage" ? " First-pass reviews get a maintainer issue only if they are escalated to the full panel." : null));

    // Ratings matrix
    var crit = comparison ? Object.keys(comparison.matrix) : [];
    var disputedCrit = {};
    (comparison ? comparison.dispute_items : []).forEach(function (d) { if (d.rating_dispute) disputedCrit[d.category] = true; });
    var rows = crit.map(function (c) {
      return h("tr", { class: disputedCrit[c] ? "disputed" : "" }, h("th", { text: c + (disputedCrit[c] ? " ⚠" : "") }),
        rids.map(function (r) { var val = comparison.matrix[c][r] || "unknown"; return h("td", null, h("span", { class: "pill " + (U.RATING_CLASS[val] || "muted"), text: val })); }));
    });
    if (comparison) rows.push(h("tr", { class: "overall" }, h("th", { text: "overall" }), rids.map(function (r) {
      var val = comparison.overall[r]; return h("td", null, h("span", { class: "pill " + (U.OVERALL_CLASS[val] || "muted"), text: val }));
    })));
    var failed = meta.reviewers.filter(function (r) { return !r.ok; });
    var garbled = meta.reviewers.filter(function (r) { return r.malformed; });
    U.fill(document.getElementById("matrix-section"), h("h2", { text: "Ratings" }),
      h("div", { class: "tablewrap" }, h("table", { class: "rtable matrix" },
        h("thead", null, h("tr", null, h("th"), rids.map(function (r) {
          var m = meta.reviewers.find(function (x) { return x.id === r; }) || {};
          return h("th", null, labels[r] || r, h("span", { class: "by block", text: m.model || "" }));
        }))), h("tbody", null, rows))),
      failed.length ? h("p", { class: "by", text: "Did not finish: " + failed.map(function (r) { return (r.label || r.id) + " (" + (r.error || "error") + ")"; }).join("; ") }) : null,
      garbled.length ? h("p", { class: "by", text: "Could not read the submission of " + garbled.map(function (r) { return r.label || r.id; }).join(", ") +
        " (a garbled tool call), so its ratings and findings are missing; its answers when re-checking disagreements are still used." }) : null);

    var all = comparison ? comparison.items : [];
    var auto = all.filter(function (it) { return it.kind === "automatic check"; });
    var blind = all.filter(function (it) { return it.kind === "code-only"; });
    var items = all.filter(function (it) { return it.kind !== "automatic check" && it.kind !== "code-only"; });
    var LEVEL = { defect: ["defect: fix before merge", "bad"], check: ["look at", "warn"], note: ["note", "muted"] };
    U.fill(document.getElementById("checks-section"),
      auto.length || blind.length ? [h("h2", null, "Automatic checks ", h("span", { class: "count", text: String(auto.length) })),
        h("p", { class: "by" }, "Found mechanically, without AI; no vote between the models removes them. ",
          a("https://github.com/" + ((data || {}).self_repo || "pieper/extensions-dashboard") + "/blob/main/review/CHECKS.md", "What each check means")),
        h("ul", { class: "hintlist" }, auto.map(function (it) {
          var f = it.findings[0] || {}, lv = LEVEL[it.level] || LEVEL.check;
          return h("li", { class: lv[1] }, h("span", { class: "pill " + lv[1], text: lv[0] }), " ", it.title, " ",
            it.file ? a(U.sourceUrl(meta.scm_url, meta.commit, it.file, it.line), it.file + (it.line ? ":" + it.line : ""), "code") : null,
            f.evidence ? h("div", { class: "by", text: f.evidence }) : null);
        })),
        blind.length ? [h("h2", { text: "Found only when comments and documentation were hidden" }),
          h("p", { class: "by", text: "A reviewer that saw the code without comments, docstrings or documentation raised these; the others did not. Prose that contradicts the code is a warning sign." }),
          h("div", { class: "list" }, blind.map(function (it) { return item(it, true); }))] : null] : null);
    var disputes = comparison ? comparison.dispute_items : [];
    U.fill(document.getElementById("disputes-section"), 
      h("h2", null, "Where the models disagree ", h("span", { class: "count", text: String(disputes.length) })),
      disputes.length ? h("div", { class: "list" }, disputes.map(function (d) { return item(d, true); })) : h("p", { class: "empty", text: "No disagreements on serious findings or ratings." }));
    var agreed = items.filter(function (it) { return it.kind === "consensus" && !it.id; });
    U.fill(document.getElementById("agreed-section"), 
      h("h2", null, "All models agree ", h("span", { class: "count", text: String(agreed.length) })),
      agreed.length ? h("div", { class: "list" }, agreed.map(function (it) { return item(it, it.severity === "blocking" || it.severity === "major"); })) : h("p", { class: "empty", text: "No finding was raised by every model." }));
    var other = items.filter(function (it) { return it.kind !== "consensus" && !it.id; });
    U.fill(document.getElementById("other-section"), 
      h("h2", null, "Raised by some models ", h("span", { class: "count", text: String(other.length) })),
      other.length ? h("div", { class: "list" }, other.map(function (it) { return item(it, false); })) : h("p", { class: "empty", text: "None." }));

    U.fill(document.getElementById("summaries-section"), h("h2", { text: "What each model wrote" }),
      h("div", { class: "cardgrid" }, rids.map(function (r) {
        var rv = reviews[r] || {};
        return h("li", null, h("div", { class: "head" }, h("span", { class: "name", text: labels[r] || r }),
          h("span", { class: "pill " + (U.OVERALL_CLASS[rv.overall] || "muted"), text: rv.overall || "" })),
          h("div", { class: "what", text: rv.purpose || "" }), h("div", { class: "ctx", text: rv.summary || "" }),
          (rv.not_checked || []).length ? h("div", { class: "by", text: "Not checked: " + rv.not_checked.join("; ") }) : null,
          (rv.questions_for_author || []).length ? h("div", { class: "by", text: "Questions for the author: " + rv.questions_for_author.join("; ") }) : null,
          h("div", { class: "links" }, U.local("reviews/" + encodeURIComponent(meta.extension) + "/" + meta.commit.slice(0, 12) + "-" + meta.panel + "/" + encodeURIComponent(r) + ".json", "raw JSON")));
      })));
    var tokens = meta.reviewers.map(function (r) { return (r.label || r.id) + ": " + r.turns + " turns, " + r.tool_calls + " file reads/searches, $" + (r.cost || 0).toFixed(3); }).join(" · ");
    U.fill(document.getElementById("foot"), h("p", { text: meta.files + " files in the repository. " + tokens }),
      h("p", { text: "Review policy: the Slicer Extensions Index AGENTS.md plus this dashboard's rubric. Made with Claude (Anthropic's AI assistant) under @pieper's direction." }));
  }

  function init() {
    var p = new URLSearchParams(location.search);
    var ext = p.get("ext") || "", dir = p.get("dir") || "";
    if (!NAME_RE.test(ext) || !DIR_RE.test(dir)) { document.getElementById("sub").textContent = "No review selected."; return; }
    var base = "reviews/" + encodeURIComponent(ext) + "/" + dir + "/";
    U.getJSON(base + "meta.json").then(function (m) {
      meta = m;
      var ids = m.reviewers.filter(function (r) { return r.ok; }).map(function (r) { return r.id; });
      return Promise.all([U.getJSON(base + "comparison.json").catch(function () { return null; }),
        Promise.all(ids.map(function (id) { return U.getJSON(base + encodeURIComponent(id) + ".json").catch(function () { return {}; }); })),
        U.getJSON("data.json").catch(function () { return {}; }),
        U.getText(base + "comment.md").catch(function () { return ""; }),
        U.getJSON("reviews/index.json").catch(function () { return {}; })]).then(function (res) {
        var reviews = {};
        ids.forEach(function (id, i) { reviews[id] = res[1][i]; });
        data = res[2] || {};
        var summary = (data.reviews || {})[ext];
        var run = ((res[4] || {})[ext] || []).filter(function (r) { return r.dir === dir; })[0] || {};
        render(res[0], reviews, summary);
        renderDraft(res[3], run.action, summary);
      });
    }).catch(function (e) { document.getElementById("sub").textContent = "Could not load this review (" + e.message + ")."; });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
