// ExtensionsIndex triage dashboard: renders data.json and keeps it current.
//
// Sections, top to bottom: your turn (you posted and someone replied), ready to merge, new submissions that need a
// first look, then everything that waits on someone else. Every string from GitHub (titles, comments, entry fields)
// and from AI models is untrusted and is inserted as text, never as HTML. Links are only made from http(s) URLs or
// from this site's own relative paths. Nothing is ever posted from this page: drafts are copied and pasted by hand.
(function () {
  "use strict";

  var POLL_MS = 30000;
  var STALE_MIN = 13 * 60; // GitHub runs the scheduled rebuild every few hours at best

  var state = { data: null, me: "", filter: "all", term: "", changed: new Set(), pollError: null, texts: {} };

  // --------------------------------------------------------------------------- small helpers

  function h(tag, props) {
    var el = document.createElement(tag);
    if (props) {
      Object.keys(props).forEach(function (k) {
        var v = props[k];
        if (v === undefined || v === null || v === false) return;
        if (k === "class") el.className = v;
        else if (k === "text") el.textContent = v;
        else if (k.slice(0, 2) === "on") el.addEventListener(k.slice(2), v);
        else el.setAttribute(k, v === true ? "" : v);
      });
    }
    for (var i = 2; i < arguments.length; i++) add(el, arguments[i]);
    return el;
  }
  function add(el, kid) {
    if (kid === undefined || kid === null || kid === false) return;
    if (Array.isArray(kid)) { kid.forEach(function (k) { add(el, k); }); return; }
    el.appendChild(typeof kid === "string" || typeof kid === "number" ? document.createTextNode(String(kid)) : kid);
  }
  function fill(el) {
    el.replaceChildren();
    for (var i = 1; i < arguments.length; i++) add(el, arguments[i]);
    return el;
  }
  function safeUrl(u) { return typeof u === "string" && /^https?:\/\//i.test(u) ? u : null; }
  function a(url, text, cls) {
    var u = safeUrl(url);
    if (!u) return h("span", { class: cls }, text);
    return h("a", { href: u, target: "_blank", rel: "noopener noreferrer", class: cls }, text);
  }
  // A page of this site (the AI review pages); only plain relative paths are accepted.
  function local(path, text, cls) {
    return typeof path === "string" && /^[A-Za-z0-9_.\/-]+\.html(\?[A-Za-z0-9_.%=&+-]*)?$/.test(path) ? h("a", { href: path, class: cls }, text) : null;
  }
  function sep(list, s) {
    var out = [];
    list.filter(Boolean).forEach(function (x, i) { if (i) out.push(s === undefined ? " · " : s); out.push(x); });
    return out;
  }
  function daysSince(t) { return t ? (Date.now() - Date.parse(t)) / 86400000 : 0; }
  function fmtDays(d) {
    if (d < 1) return "today";
    if (d < 60) return Math.round(d) + "d";
    if (d < 730) return Math.round(d / 30.4) + "mo";
    return (d / 365).toFixed(1) + "y";
  }
  function ago(t) { var d = fmtDays(daysSince(t)); return d === "today" ? "today" : d + " ago"; }
  function minutesAgo(t) {
    var m = (Date.now() - Date.parse(t)) / 60000;
    if (m < 1) return "just now";
    if (m < 60) return Math.round(m) + " min ago";
    if (m < 48 * 60) return Math.round(m / 60) + " h ago";
    return Math.round(m / 1440) + " days ago";
  }
  function fmtDate(t) {
    return t ? new Date(t).toLocaleDateString(undefined, { month: "short", day: "numeric", year: "numeric" }) : "";
  }
  function cap(s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; }
  function lowerFirst(s) { return s ? s.charAt(0).toLowerCase() + s.slice(1) : s; }
  function plural(n, word) { return n + " " + word + (n === 1 ? "" : "s"); }
  function store(k, v) { try { if (v) localStorage.setItem(k, v); else localStorage.removeItem(k); } catch (e) { /* storage unavailable */ } }
  function load(k) { try { return localStorage.getItem(k) || ""; } catch (e) { return ""; } }
  function same(x, y) { return (x || "").toLowerCase() === (y || "").toLowerCase(); }
  function getJSON(url) {
    return fetch(url, { cache: "no-cache" }).then(function (r) {
      if (!r.ok) throw new Error(url + ": HTTP " + r.status);
      return r.json();
    });
  }
  function getText(url) {
    return fetch(url, { cache: "no-cache" }).then(function (r) {
      if (!r.ok) throw new Error(url + ": HTTP " + r.status);
      return r.text();
    });
  }

  // --------------------------------------------------------------------------- who acts next

  function waitingOn(p) { return (p.thread && p.thread.waiting_on) || { kind: "contributor" }; }
  function nextOf(p) { return p.next || { kind: "review-pending", label: "", gates: [], before: [] }; }
  function bySince(x, y) { return Date.parse(x.since) - Date.parse(y.since); }
  function byNewest(x, y) { return y.number - x.number; }

  // A PR is yours when you posted on it and someone replied after you (unless another maintainer claimed it by
  // assignment). New commits without a reply do not make it your turn.
  function groups(data, me) {
    var g = { yours: [], ready: [], first: [], contributor: [], others: [], hold: [] };
    data.prs.forEach(function (p) {
      var w = waitingOn(p), n = nextOf(p);
      if (w.kind === "maintainer") (me && same(w.login, me) ? g.yours : g.others).push(p);
      else if (w.kind === "maintainers") (n.kind === "merge" ? g.ready : g.first).push(p);
      else if (w.kind === "hold") g.hold.push(p);
      else g.contributor.push(p);
    });
    g.yours.sort(bySince); g.others.sort(bySince); g.contributor.sort(bySince); g.hold.sort(bySince);
    g.ready.sort(byNewest); g.first.sort(byNewest);
    g.waiting = g.contributor.concat(g.others, g.hold);
    return g;
  }

  // Open PRs for the same extension (usually one per Slicer release branch) share a card.
  function bundle(list) {
    var out = [], at = {};
    list.forEach(function (p) {
      if (at[p.name] === undefined) { at[p.name] = out.length; out.push([p]); } else out[at[p.name]].push(p);
    });
    return out;
  }

  var NEXT_PILL = { merge: ["Ready to merge", "ok"], check: ["Check CI first", "warn"], changes: ["Changes needed", "bad"],
    suspicious: ["Possibly deliberate", "bad"],
    majors: ["Major issues", "warn"], decide: ["Decide", "new"], "review-pending": ["AI review pending", "muted"] };

  function status(p) {
    var w = waitingOn(p);
    if (w.kind === "draft") return ["Draft", "muted"];
    if (w.kind === "hold") return ["On hold", "bad"];
    if (w.kind === "contributor") return ["Waiting on contributor", "muted"];
    if (w.kind === "maintainer") return [state.me && same(w.login, state.me) ? "Your turn" : "@" + w.login + "'s turn", "turn"];
    return NEXT_PILL[nextOf(p).kind] || ["New", "new"];
  }

  // --------------------------------------------------------------------------- pieces

  function branchName(b) { return !b || b === "main" ? "Preview" : b; }

  function prHead(ps, extra) {
    var p = ps[0], st = status(p);
    var nums = ps.map(function (x) {
      return [a(x.url, "#" + x.number, "prnum"), ps.length > 1 || (x.base && x.base !== "main") ? h("span", { class: "by", text: " " + branchName(x.base) }) : null];
    });
    return h("div", { class: "head" }, sep(nums, " "), h("span", { class: "name", text: p.name }),
      h("span", { class: "pill " + st[1], text: st[0] }),
      ps.some(function (x) { return state.changed.has(x.number); }) ? h("span", { class: "changed", text: "updated" }) : null,
      extra);
  }

  function byline(p) {
    return h("div", { class: "by" }, "by ", a("https://github.com/" + encodeURIComponent(p.author), "@" + p.author),
      " · opened " + ago(p.created), p.assignees.length ? " · claimed by @" + p.assignees.join(", @") : null);
  }

  function description(p) {
    var d = (p.scan && p.scan.cmake && p.scan.cmake.description) || "";
    return h("div", { class: "what clamp", text: d || p.title });
  }

  function hintChips(p, max) {
    var hs = (p.hints || []).filter(function (x) { return x.level !== "info"; });
    var chips = hs.slice(0, max).map(function (x) { return h("span", { class: "hint " + x.level, text: x.text }); });
    if (hs.length > max) chips.push(h("span", { class: "hint info", text: "+" + (hs.length - max) + " more in the full list" }));
    if (!hs.length && p.scan) chips.push(h("span", { class: "hint good", text: "No problems found by the source checks" }));
    return chips.length ? h("div", { class: "hints" }, chips) : null;
  }

  function quickLinks(p) {
    return h("div", { class: "links" }, sep([
      a(p.url, "PR discussion"), a(p.url + "/files", "entry diff"),
      a(p.src && (p.src.html || p.src.url), "extension source"),
      p.pending_run ? a(p.pending_run, "CI waiting for approval") : null,
      h("a", { href: "#pr-" + p.number, text: "details", onclick: function (e) { e.preventDefault(); openRow(p.number); } }),
    ], ""));
  }

  var ACTION_CLASS = { "merge": "good", "merge with suggestions": "good", "raise major issues": "warn", "check possible malice": "bad",
    "decide disputes first": "warn", "changes needed": "bad" };
  var PANEL_NAME = { standard: "Quick AI review", full: "Full AI review", deep: "Deep AI review" };
  var VERDICT = { ok: ["Maintainer verdict: OK", "ok"], concerns: ["Maintainer verdict: concerns", "warn"], blocking: ["Maintainer verdict: blocking", "bad"] };

  // One line about the extension's AI review.
  function aiLine(p) {
    var ai = p.ai, r = p.review || {};
    if (!ai) return h("div", { class: "by", text: r.latest ? "AI review: only a first pass so far; the full review is queued." : "AI review: not done yet; it is queued." });
    var counts = [ai.blockers.length ? ai.blockers.length + " blocking" : null, ai.majors.length ? ai.majors.length + " major" : null,
      ai.minors.length ? ai.minors.length + " minor" : null, ai.disputes.length ? ai.disputes.length + " undecided" : null,
      ai.suspicious && ai.suspicious.length ? ai.suspicious.length + " possibly deliberate" : null].filter(Boolean);
    return h("div", { class: "by" }, local(ai.page, (PANEL_NAME[ai.panel_name] || "AI review")),
      " (" + ai.readable + " of " + ai.panel + " models readable, " + ago(ai.finished) + "): ",
      h("span", { class: "hint " + (ACTION_CLASS[ai.action] || "info"), text: ai.action || "no suggestion" }),
      counts.length ? " " + counts.join(", ") : " nothing to fix",
      ai.current ? null : [" ", h("span", { class: "hint info", text: "reviewed an earlier commit" })],
      r.verdict ? [" ", h("span", { class: "pill " + VERDICT[r.verdict][1], text: VERDICT[r.verdict][0] })] : null,
      r.issue ? [" · ", a(r.issue.url, "review issue")] : null);
  }

  function findingLi(f, cls, label) {
    return h("li", { class: cls }, h("b", { text: label + ": " }), f.title, " ",
      f.url ? a(f.url, f.where || "source", "code") : f.where ? h("code", { text: f.where }) : null);
  }

  function positionsText(pos) {
    return Object.keys(pos || {}).map(function (k) { return k + " says " + pos[k]; }).join("; ");
  }

  // What a maintainer should weigh: CI and review gates, blocking and major findings, and undecided disagreements.
  function checkUrl(p, hit) {
    var base = p.src && p.src.html, c = p.checks || {};
    return base && hit.file ? base + "/blob/" + (c.commit || p.src.head_sha) + "/" + hit.file.split("/").map(encodeURIComponent).join("/") + (hit.line ? "#L" + hit.line : "") : null;
  }

  function checkLi(p, hit, cls, label) {
    var where = hit.file ? hit.file + (hit.line ? ":" + hit.line : "") : "";
    return h("li", { class: cls }, h("b", { text: label + ": " }), hit.title + (hit.detail ? " (" + hit.detail + ")" : ""), " ",
      where ? a(checkUrl(p, hit), where, "code") : null,
      hit.evidence ? h("div", { class: "by", text: hit.evidence.slice(0, 160) }) : null);
  }

  function considerList(p, withMinors) {
    var ai = p.ai, n = nextOf(p), items = [], c = p.checks || {};
    if (ai && ai.suspicious) ai.suspicious.forEach(function (f) {
      items.push(h("li", { class: "bad" }, h("b", { text: "Possibly deliberate (only a maintainer can clear this): " }), f.title, " ",
        f.url ? a(f.url, f.where || "source", "code") : null, h("span", { class: "by", text: " raised by " + (f.raised_by || []).join(", ") })));
    });
    (c.defects || []).forEach(function (hit) { items.push(checkLi(p, hit, "bad", "Automatic check")); });
    (c.looks || []).forEach(function (hit) { items.push(checkLi(p, hit, "warn", "Look at")); });
    if (((c.defects || []).length || (c.looks || []).length) && c.current === false) items.push(h("li", { class: "info", text: "These checks are of an earlier commit; the newest one is queued." }));
    (n.gates || []).forEach(function (g) { items.push(h("li", { class: "warn", text: cap(g) })); });
    if (ai) {
      ai.blockers.forEach(function (f) { items.push(findingLi(f, "bad", "Blocking")); });
      ai.majors.forEach(function (f) { items.push(findingLi(f, "warn", "Major")); });
      ai.disputes.forEach(function (d) {
        items.push(h("li", { class: "new" }, h("b", { text: "The models disagree: " }), d.title, " ",
          h("span", { class: "by", text: "(" + d.category + ": " + (positionsText(d.positions) || d.outcome) + ")" })));
      });
      if (withMinors) ai.minors.forEach(function (f) { items.push(findingLi(f, "", "Minor")); });
    }
    return items.length ? h("ul", { class: "hintlist consider" }, items) : null;
  }

  // --------------------------------------------------------------------------- drafts and actions

  function fetchText(url) {
    if (!state.texts[url]) state.texts[url] = getText(url).catch(function () { return ""; });
    return state.texts[url];
  }

  function copyText(text, status) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { status.textContent = "Copied. Paste it as a comment on the PR."; },
        function () { status.textContent = "Could not copy automatically; open the draft and copy it by hand."; });
    } else {
      status.textContent = "Open the draft and copy it by hand.";
    }
  }

  // An editable draft with a button that copies it and opens the PR. getDraft returns a promise of the text.
  function draftBlock(p, getDraft, label) {
    var editor = window.TriageUtil.draftEditor("", 10), box = editor.box;
    var status = h("span", { class: "by", role: "status" });
    box.addEventListener("input", function () { box.dataset.edited = "1"; });
    getDraft().then(function (t) {
      if (!box.dataset.edited) box.value = t || "";
      box.rows = Math.min(22, (t || "").split("\n").length + 2);
    });
    var button = h("button", { class: "fbtn primary", type: "button", text: label + " and open the PR", onclick: function () {
      if (!box.value) { status.textContent = "The draft is still loading; try again in a moment."; return; }
      copyText(box.value, status);
      window.open(p.url, "_blank", "noopener");
    } });
    return { button: button, details: h("details", { class: "draftbox" }, h("summary", { class: "by", text: "See or edit the draft first" }), editor.el), status: status };
  }

  // A deep review (larger models checking the earlier review) costs real money, so it is requested by opening an
  // issue in the dashboard's repository; a workflow there starts it for the repository's owner and collaborators.
  function deepLink(p) {
    var d = state.data || {}, info = d.deep_review || {};
    if (!/^[\w.-]+\/[\w.-]+$/.test(d.self_repo || "") || !/^[A-Za-z0-9][A-Za-z0-9_.+-]{0,99}$/.test(p.name)) return null;
    if (p.ai && p.ai.panel_name === "deep" && p.ai.current) return null;
    var cost = info.estimate_usd ? "about $" + Math.round(info.estimate_usd) : "a few dollars";
    var body = "Please run a deep review of " + p.name + " (Slicer/ExtensionsIndex#" + p.number + "): " +
      ((info.models || []).join(", ") || "larger models") + " check the earlier AI review against the code and look for anything it missed.\n\n" +
      "Submitting this issue starts the review (" + cost + " from the OpenRouter key); the result is posted here and on the dashboard. " +
      "Only this repository's owner and collaborators can start one.";
    return a("https://github.com/" + d.self_repo + "/issues/new?title=" + encodeURIComponent("Deep review: " + p.name) +
      "&body=" + encodeURIComponent(body), "Ask for a deep review (" + cost + ") ↗", "fbtn");
  }

  function mergeLinks(ps) {
    return ps.map(function (p) {
      return a(p.url + "#partial-pull-merging", "Merge #" + p.number + (ps.length > 1 ? " (" + branchName(p.base) + ")" : "") + " on GitHub ↗", "fbtn primary");
    });
  }

  // The AI review's draft, with the automatic-check defects added when the review predates them.
  function requestDraft(p) {
    var ai = p.ai, extra = p.checks_comment;
    if (!ai) {
      return Promise.resolve("> *Drafted from the automatic checks of the Slicer extensions dashboard (no AI involved), and checked by " +
        "the maintainer posting it.*\n\nThanks for " + p.name + "!\n\n" + (extra || ""));
    }
    return fetchText(ai.comment).then(function (t) {
      if (!extra || t.indexOf("Automatic checks found") >= 0) return t;
      t = t.replace("\nThe review found nothing that needs changing.\n", "\n");
      return /Thanks for [^\n]*\n/.test(t) ? t.replace(/(Thanks for [^\n]*\n)/, "$1\n" + extra + "\n") : t + "\n\n" + extra + "\n";
    });
  }

  function withDisclaimer(reply) {
    return "> *Drafted with AI help (a summary of this conversation and an AI review of the extension's source) through the " +
      "Slicer extensions dashboard, and checked by the maintainer posting it.*\n\n" + reply;
  }

  // The suggested next step and the buttons that carry it out (on GitHub, by hand).
  function nextBox(ps, ctx) {
    var p = ps[0], n = nextOf(p), ai = p.ai, d = p.digest;
    var questions = d && d.questions && d.questions.length;
    var open = d && d.asks.some(function (x) { return x.status === "not addressed" || x.status === "disagrees"; });
    var title, notes = [], actions = [], extra = null, draft;
    (n.before || []).forEach(function (b) { notes.push(h("li", null, a(b.url, b.text))); });
    if (n.kind === "suspicious" && ctx !== "first") {
      title = "Look at what was flagged as possibly deliberate before replying or merging";
      if (p.review && p.review.issue) actions.push(a(p.review.issue.url, "Review issue (clear with verdict: ok) ↗", "fbtn primary"));
    } else if (n.kind === "merge" && !questions && !open) {
      title = (n.before && n.before.length ? "Approve the CI run, then merge when it passes" : "Merge") +
        (ai.minors.length ? ", and post the minor suggestions for a later update" : "");
      if (ai.minors.length) {
        draft = draftBlock(p, function () { return fetchText(ai.comment); }, "Copy the suggestions");
        actions.push(draft.button);
      }
      actions = actions.concat(mergeLinks(ps));
    } else if (ctx === "yours") {
      title = questions ? "Answer their question" + (d.questions.length > 1 ? "s" : "") :
        n.stale ? "Reply now, or wait for the AI re-review of their update" :
        n.kind === "merge" ? "Reply about what is still open, then merge" : "Reply with what is still open";
      if (n.label) notes.push(h("li", { text: "AI review and CI: " + lowerFirst(n.label) + "." }));
      if (d && d.reply) {
        draft = draftBlock(p, function () { return Promise.resolve(withDisclaimer(d.reply)); }, "Copy the draft reply");
        actions.push(draft.button);
      } else {
        actions.push(a(p.url, "Open the PR ↗", "fbtn primary"));
      }
      if (n.kind === "merge") actions = actions.concat(mergeLinks(ps));
    } else {
      title = { changes: "Ask for these fixes before merging", majors: "Ask about these issues before merging",
        suspicious: "Look at what was flagged as possibly deliberate before anything else",
        decide: "Decide where the AI models disagree, then reply", check: "No objections from the AI review; sort out CI first",
        "review-pending": n.stale ? "Wait for the AI re-review of the newest source" : "Wait for the AI review, or review it yourself" }[n.kind] || n.label;
      if ((ai || p.checks_comment) && n.kind !== "review-pending" && n.kind !== "suspicious") {
        draft = draftBlock(p, function () { return requestDraft(p); }, n.kind === "check" ? "Copy the review comment" : "Copy the request");
        actions.push(draft.button);
      }
      if (n.kind === "suspicious" && p.review && p.review.issue) actions.push(a(p.review.issue.url, "Review issue (clear with verdict: ok) ↗", "fbtn"));
    }
    if (ai) actions.push(local(ai.page, "Read the AI review", "fbtn"));
    actions.push(deepLink(p));
    if (draft) extra = [draft.details, draft.status];
    return h("div", { class: "nextbox " + n.kind },
      h("div", { class: "nexttitle" }, h("span", { class: "label", text: "Suggested next step" }), " ", title),
      notes.length ? h("ul", { class: "hintlist" }, notes) : null,
      h("div", { class: "fbtns" }, actions), extra);
  }

  // --------------------------------------------------------------------------- cards

  function said(label, e, summary, wordsLabel) {
    if (!e) return null;
    return h("div", { class: "said" },
      h("div", null, h("b", { text: label }), " ", h("span", { class: "by" }, "@" + e.who + (e.ai ? " (AI-assisted)" : "") + ", ", a(e.url, ago(e.t)))),
      summary ? h("div", { class: "ctx" }, summary) : h("div", { class: "ctx clamp", text: e.text || "(no text)" }),
      summary && e.text ? h("details", { class: "words" }, h("summary", { class: "by", text: wordsLabel }), h("div", { class: "ctx", text: e.text })) : null);
  }

  var ASK_CLASS = { "done": "ok", "says done": "turn", "not addressed": "bad", "disagrees": "warn", "unclear": "muted" };

  function asksList(d) {
    if (!d || !d.asks || !d.asks.length) return null;
    return h("ul", { class: "asks" }, d.asks.map(function (x) {
      return h("li", null, h("span", { class: "pill " + (ASK_CLASS[x.status] || "muted"), text: x.status }), " ", x.ask,
        x.how ? h("span", { class: "by", text: " · " + x.how }) : null);
    }));
  }

  function updatesLine(t) {
    var bits = [];
    if (t.pushed_after_ask) bits.push(plural(t.pushed_after_ask, "commit") + " pushed to the PR");
    if (t.source_after_ask) bits.push("new commits in the extension's source (" + ago(t.source_after_ask) + ")");
    return bits.length ? h("div", { class: "by", text: "Since then: " + bits.join("; ") + "." }) : null;
  }

  function yourCard(p) {
    var t = p.thread, d = p.digest, last = t.replies[t.replies.length - 1];
    var mine = t.ask && state.me && same(t.ask.who, state.me);
    return h("li", { class: "card" },
      prHead([p], h("span", { class: "age", text: "waiting on you " + fmtDays(daysSince(p.since)) })),
      description(p),
      h("div", { class: "convo" },
        said(mine ? "You wrote" : "@" + t.ask.who + " wrote", t.ask, d && d.we_said, mine ? "Your words" : "Their words"),
        said(t.replies.length > 1 ? "They replied (" + t.replies.length + " posts)" : "They replied", last, d && d.they_said,
          t.replies.length > 1 ? "Their latest post" : "Their words"),
        asksList(d),
        d && d.questions.length ? h("div", { class: "questions" }, h("b", { text: "They asked you:" }),
          h("ul", null, d.questions.map(function (q) { return h("li", { text: q }); }))) : null,
        updatesLine(t),
        d ? h("div", { class: "by", text: "Summary and draft reply by " + d.model + (d.outdated ? ", written before the latest activity" : "") +
          ". Check them against the PR." }) : null),
      aiLine(p),
      considerList(p, false),
      nextBox([p], "yours"),
      quickLinks(p));
  }

  // Safety and environment notes stay visible even when the models judged them minor; other suggestions fold away.
  function readyCard(ps) {
    var p = ps[0], ai = p.ai;
    var notes = ai.minors.filter(function (f) { return f.category === "safety" || f.category === "environment"; });
    var rest = ai.minors.filter(function (f) { return notes.indexOf(f) < 0; });
    return h("li", { class: "card" }, prHead(ps), byline(p), description(p), aiLine(p),
      notes.length ? [h("div", { class: "label", text: "Worth a glance: safety and environment points the models judged minor" }),
        h("ul", { class: "hintlist consider" }, notes.map(function (f) { return findingLi(f, "warn", f.category); }))] : null,
      p.checks && p.checks.looks && p.checks.looks.length ? [h("div", { class: "label", text: "Automatic checks to look at" }),
        h("ul", { class: "hintlist consider" }, p.checks.looks.map(function (x) { return checkLi(p, x, "warn", "Look at"); }))] : null,
      rest.length ? h("details", null, h("summary", { class: "by", text: plural(rest.length, "other minor suggestion") }),
        h("ul", { class: "hintlist consider" }, rest.map(function (f) { return findingLi(f, "", "Minor"); }))) : null,
      nextBox(ps, "ready"), quickLinks(p));
  }

  function firstCard(ps) {
    var p = ps[0], n = nextOf(p), consider = considerList(p, false);
    return h("li", { class: "card" }, prHead(ps), byline(p), description(p), aiLine(p),
      consider ? [h("div", { class: "label", text: "What to consider" }), consider] : n.kind === "review-pending" ? hintChips(p, 4) : null,
      nextBox(ps, "first"), quickLinks(p));
  }

  // --------------------------------------------------------------------------- sections

  function heading(text, n) { return h("h2", null, text, " ", h("span", { class: "count", text: String(n) })); }

  function renderTiles(G, data) {
    var tiles = [
      ["Your turn", G.yours.length, "yours-section", "mine"],
      ["Ready to merge", bundle(G.ready).length, "ready-section", "ok"],
      ["Need a first look", bundle(G.first).length, "first-section", "new"],
      ["Waiting on someone else", G.waiting.length, "waiting-section", ""],
      ["Open extension PRs", data.prs.length, "all-section", ""],
    ];
    fill(document.getElementById("tiles"), tiles.map(function (t) {
      return h("button", { class: "tile " + t[3], type: "button", onclick: function () { document.getElementById(t[2]).scrollIntoView({ block: "start" }); } },
        h("span", { class: "tv", text: String(t[1]) }), h("span", { class: "tl", text: t[0] }));
    }));
  }

  function renderYours(G) {
    var sec = document.getElementById("yours-section");
    var title = heading(state.me ? "Your turn (@" + state.me + ")" : "Your turn", G.yours.length);
    var note = h("p", { class: "empty", text: "Pull requests where you posted and someone replied after you: what you asked, what they said, and a suggested next step." });
    if (!state.me) {
      fill(sec, title, h("div", { class: "panel mine" }, h("p", { class: "empty", text: "Enter your GitHub login above to see the pull requests waiting on your reply." })));
    } else if (!G.yours.length) {
      fill(sec, title, h("div", { class: "panel mine" }, h("p", { class: "empty", text: "Nobody is waiting on a reply from you." })));
    } else {
      fill(sec, title, note, h("div", { class: "panel mine" }, h("ul", { class: "cards" }, G.yours.map(yourCard))));
    }
  }

  function renderReady(G) {
    var cards = bundle(G.ready);
    fill(document.getElementById("ready-section"), heading("Ready to merge", cards.length),
      h("p", { class: "empty", text: "No open request from a maintainer, nothing blocking or major in the AI review, safety and environment rated ok or minor, and CI passes (or only needs approving). Any maintainer can merge these." }),
      cards.length ? h("div", { class: "panel" }, h("ul", { class: "cards" }, cards.map(readyCard))) : h("p", { class: "empty", text: "Nothing is ready right now." }));
  }

  function renderFirst(G) {
    var cards = bundle(G.first);
    fill(document.getElementById("first-section"), heading("Need a first look", cards.length),
      h("p", { class: "empty", text: "No maintainer has commented yet, and there is something to weigh first. Newest first. Any maintainer can take one; assign yourself to claim it." }),
      cards.length ? h("div", { class: "panel" }, h("ul", { class: "cards" }, cards.map(firstCard))) : h("p", { class: "empty", text: "None." }));
  }

  function renderWaiting(G) {
    function group(name, rows, empty) {
      return h("div", { class: "igroup" }, h("h3", null, name, " ", h("span", { class: "count", text: String(rows.length) })),
        rows.length ? h("ul", null, rows) : h("p", { class: "empty", text: empty }));
    }
    function row(p, right, body) {
      return h("li", null, h("div", { class: "head" }, a(p.url, "#" + p.number, "prnum"), h("span", { class: "name", text: p.name }), right), body);
    }
    var contributor = G.contributor.map(function (p) {
      var t = p.thread || {}, ask = t.ask, n = nextOf(p), updated = t.pushed_after_ask || t.source_after_ask;
      return row(p, [h("span", { class: "by", text: "@" + p.author }),
        waitingOn(p).kind === "draft" ? h("span", { class: "pill muted", text: "draft" }) : null,
        updated ? h("span", { class: "hint info", text: "updated since, no reply" }) : null,
        updated && n.kind === "merge" ? h("span", { class: "hint good", text: "AI re-review: no objections" }) : null],
        ask ? h("div", { class: "ctx clamp" }, a(ask.url, "@" + ask.who + " " + ago(ask.t)), ": " + ask.text) : h("div", { class: "ctx", text: p.reason }));
    });
    var others = G.others.map(function (p) {
      var w = waitingOn(p), r = (p.thread.replies || [])[0];
      return row(p, h("span", { class: "owner", text: "@" + w.login + "'s turn" }),
        r ? h("div", { class: "ctx clamp" }, a(r.url, "@" + r.who + " replied " + ago(r.t)), ": " + r.text) : null);
    });
    var hold = G.hold.map(function (p) {
      var ask = (p.thread || {}).ask;
      return row(p, null, ask ? h("div", { class: "ctx clamp" }, a(ask.url, "@" + ask.who), ": " + ask.text) : null);
    });
    fill(document.getElementById("waiting-section"), heading("Waiting on someone else", G.waiting.length),
      h("p", { class: "empty", text: "Nothing to do here until they respond. Pushes without a reply are flagged, with the AI re-review's result." }),
      h("div", { class: "igroups" },
        group("Waiting on the contributor", contributor, "None."),
        group("Another maintainer's turn", others, "None."),
        hold.length ? group("On hold", hold, "") : null));
  }

  function renderChart(data) {
    var sec = document.getElementById("chart-section");
    var rows = data.prs.slice().sort(function (x, y) { return daysSince(y.since) - daysSince(x.since); });
    var NS = "http://www.w3.org/2000/svg";
    function s(tag, attrs, text) {
      var el = document.createElementNS(NS, tag);
      Object.keys(attrs || {}).forEach(function (k) { el.setAttribute(k, attrs[k]); });
      if (text !== undefined) el.textContent = text;
      return el;
    }
    var W = 760, left = 210, right = 24, rowh = 18, top = 30, H = top + rowh * rows.length + 30;
    var lo = 0, hi = Math.log10(2000);
    function x(d) { return left + (Math.log10(Math.max(d, 1)) - lo) / (hi - lo) * (W - left - right); }
    var svg = s("svg", { viewBox: "0 0 " + W + " " + H, class: "chart", role: "img", "aria-label": "Days each PR has been waiting, log scale" });
    [[1, "1d"], [7, "1w"], [30, "1mo"], [90, "3mo"], [365, "1y"], [1000, "~3y"]].forEach(function (g) {
      svg.appendChild(s("line", { x1: x(g[0]), x2: x(g[0]), y1: top - 6, y2: H - 24, class: "grid" }));
      svg.appendChild(s("text", { x: x(g[0]), y: H - 8, class: "axis", "text-anchor": "middle" }, g[1]));
    });
    var b = data.baseline || {};
    [["p50", "median"], ["p75", "75%"], ["p90", "90%"]].forEach(function (r, i) {
      if (!b[r[0]]) return;
      var xv = x(b[r[0]]);
      svg.appendChild(s("line", { x1: xv, x2: xv, y1: top - 12, y2: H - 24, class: "ref " + r[0] }));
      svg.appendChild(s("text", { x: xv + 3, y: i === 1 ? top - 2 : top - 16, class: "reflbl" }, r[1] + " merge " + fmtDays(b[r[0]])));
    });
    rows.forEach(function (p, i) {
      var y = top + i * rowh, d = daysSince(p.since);
      var cls = p.turn === "hold" ? "barh" : !p.first_response && !p.draft ? "barn" : p.turn === "maintainers" ? "barm" : "barc";
      var lbl = s("text", { x: left - 8, y: y + 12, class: "rowlbl", "text-anchor": "end" }, "#" + p.number + " " + (p.name.length > 22 ? p.name.slice(0, 21) + "…" : p.name));
      lbl.addEventListener("click", function () { openRow(p.number); });
      svg.appendChild(lbl);
      var bar = s("rect", { x: left, y: y + 3, width: Math.max(x(d) - left, 2), height: rowh - 7, rx: 2, class: cls });
      bar.appendChild(s("title", {}, "#" + p.number + " " + p.name + ": waiting " + Math.round(d) + " days on " + p.turn));
      svg.appendChild(bar);
    });
    fill(sec, h("h2", { text: "How long each PR has been waiting" }),
      h("div", { class: "chartbox" }, svg,
        h("div", { class: "legend" },
          h("span", null, h("span", { class: "sw n" }), "new, no maintainer comment"),
          h("span", null, h("span", { class: "sw m" }), "maintainers' turn"),
          h("span", null, h("span", { class: "sw c" }), "contributor's turn"),
          h("span", null, h("span", { class: "sw h" }), "on hold"),
          b.n ? h("span", { text: "Dashed lines: time to merge for " + b.n + " new-extension PRs merged since " + (b.since || "2024").slice(0, 4) + " (median " + fmtDays(b.p50) + ", 75% " + fmtDays(b.p75) + ", 90% " + fmtDays(b.p90) + ")." }) : null)));
  }

  function ciBadges(p) {
    if (!p.checks.length) return [h("span", { class: "ci skip", text: "no checks" })];
    var out = p.checks.map(function (c) {
      var st = c.state;
      var cls = st === "SUCCESS" ? "pass" : /FAILURE|ERROR|TIMED_OUT/.test(st) ? "fail" : /SKIPPED|NEUTRAL|CANCELLED/.test(st) ? "skip" : "run";
      var short = c.name.replace(/^Package (.+) on (\w+)$/, "pkg $2").replace("validate-extensions", "validate")
        .replace("ai-analysis", "ai").replace("find-extensions", "find").replace("pre-commit", "lint");
      return a(c.url, short, "ci " + cls);
    });
    if (!p.validation_ran) out.push(h("span", { class: "ci warnci", text: "validation has not run" }));
    return out;
  }

  function prRow(p) {
    var st = status(p), src = p.src || {}, scan = p.scan || {};
    var det = h("details", { class: "pr", id: "pr-" + p.number });
    var sum = h("summary", null,
      h("span", { class: "stripe " + st[1] }),
      a(p.url, "#" + p.number, "prnum"),
      h("span", { class: "s-name" }, p.name, state.changed.has(p.number) ? h("span", { class: "changed", text: " updated" }) : null,
        h("span", { class: "by", text: p.author + (p.base && p.base !== "main" ? " · " + p.base : "") })),
      h("span", { class: "pill " + st[1], text: st[0] }),
      h("span", { class: "s-age", title: "Open since " + fmtDate(p.created), text: fmtDays(daysSince(p.created)) + " open" }),
      h("span", { class: "s-src" }, a(src.html || src.url, "source")));
    det.appendChild(sum);
    det.addEventListener("toggle", function () { if (det.open && !det.dataset.filled) { fillRow(); } });
    function fillRow() {
      det.dataset.filled = "1";
      var n = nextOf(p);
      var steps = [h("li", { class: n.kind }, h("b", { text: p.reason + ". " }), n.label)]
        .concat((n.before || []).map(function (b) { return h("li", null, a(b.url, b.text)); }));
      var chips = ["category", "tier", "scm_revision"].filter(function (k) { return p.entry[k] !== undefined && p.entry[k] !== ""; })
        .map(function (k) { return h("span", { class: "chip" }, h("b", { text: k }), String(p.entry[k])); })
        .concat((p.entry.build_dependencies || []).map(function (d) { return h("span", { class: "chip" }, h("b", { text: "depends" }), d); }));
      var srcItems = [];
      if (src.html || src.url) srcItems.push(h("li", null, "Repository: ", a(src.html || src.url, src.full_name || src.url), src.archived ? " (archived)" : ""));
      if (src.head_sha) srcItems.push(h("li", null, "Tracked revision ", h("code", { text: src.rev || "" }), " is at ", a(src.head_url, src.head_sha.slice(0, 7)),
        " (" + fmtDate(src.head_date) + "): " + (src.head_msg || ""), src.commits_url ? [" · ", a(src.commits_url, "history")] : null));
      if (src.host === "github") srcItems.push(h("li", { text: "License: " + (src.license || "none detected by GitHub") + " · size " + src.size_mb + " MB · last push " + fmtDate(src.pushed_at) }));
      var cm = scan.cmake || {};
      if (cm.contributors) srcItems.push(h("li", { text: "Contributors: " + cm.contributors }));
      if (cm.homepage) srcItems.push(h("li", null, "Homepage: ", a(cm.homepage, cm.homepage)));
      (scan.modules || []).forEach(function (m) {
        srcItems.push(h("li", { text: "Module " + m.name + " (" + m.dir + "/): " + (m.glob ? "Python files picked up by a glob or variable" : m.listed + " Python file(s) listed" + (m.unlisted ? ", " + m.unlisted.length + " not listed" : "") + (m.missing ? ", " + m.missing.length + " missing" : "")) }));
      });
      if (scan.pip && scan.pip.length) srcItems.push(h("li", null, "Install specs: ", sep(scan.pip.map(function (x) {
        return a(src.html ? src.html + "/blob/" + scan.sha + "/" + x.path : null, x.spec);
      }), ", ")));
      var hints = (p.hints || []).map(function (x) {
        var link = x.path && src.html ? a(src.html + "/blob/" + (scan.sha || src.head_sha) + "/" + x.path, " (file)") : null;
        return h("li", { class: x.level }, x.text, link);
      });
      var timeline = (p.events || []).slice().reverse().map(function (e) {
        return h("li", null, h("span", { class: "tl-date", text: fmtDate(e.t) }), h("span", { class: "tl-who " + e.role, text: e.who }), " ",
          a(e.url, e.kind), " ", h("span", { class: "tl-text", text: (e.ai ? "[AI-assisted] " : "") + (e.text || "").replace(/\s+/g, " ").slice(0, 240) }));
      });
      var consider = considerList(p, true);
      det.appendChild(h("div", { class: "body" },
        description(p),
        aiLine(p),
        h("div", { class: "cols" },
          h("div", { class: "col" },
            h("h4", { text: "Next step" }), h("ul", { class: "steps" }, steps),
            consider ? [h("h4", { text: "What to consider" }), consider] : null,
            p.ask ? [h("h4", { text: "Latest maintainer comment" }), quote(p.ask)] : null,
            p.reply ? [h("h4", { text: "Latest from the contributor" }), quote(p.reply)] : null,
            h("h4", { text: "Catalog entry" }), h("div", { class: "chips" }, chips.length ? chips : h("span", { class: "chip", text: "no fields parsed" })),
            p.entry_text ? h("details", null, h("summary", { class: "by", text: "Entry JSON" }), h("pre", { class: "entry", text: p.entry_text })) : null,
            h("h4", { text: "CI" }), h("div", { class: "cirow" }, ciBadges(p))),
          h("div", { class: "col" },
            h("h4", { text: "Source checks" }), hints.length ? h("ul", { class: "hintlist" }, hints) : h("p", { class: "by", text: p.scan ? "No problems found." : "Not scanned (only GitHub sources are scanned)." }),
            h("h4", { text: "Extension source" }), h("ul", null, srcItems),
            h("h4", { text: "Recent activity" }), h("ul", { class: "timeline" }, timeline.length ? timeline : h("li", { text: "No activity yet." })))),
        h("p", { class: "meta", text: "Opened " + fmtDate(p.created) + " · labels: " + (p.labels.join(", ") || "none") +
          (p.assignees.length ? " · assigned: " + p.assignees.join(", ") : "") + (p.draft ? " · draft" : "") })));
    }
    sum.querySelectorAll("a").forEach(function (x) { x.addEventListener("click", function (e) { e.stopPropagation(); }); });
    det.dataset.search = (p.name + " " + p.title + " " + p.author + " " + p.number).toLowerCase();
    det.dataset.number = p.number;
    return det;
  }

  function quote(e) {
    var body = h("div", { class: "ctx quote clamp" },
      h("span", { class: "who", text: "@" + e.who + (e.ai ? " (AI-assisted)" : "") }), " ", a(e.url, ago(e.t)), ": ", e.text);
    var more = h("button", { class: "more", type: "button", text: "Show all", onclick: function () {
      body.classList.toggle("clamp"); more.textContent = body.classList.contains("clamp") ? "Show all" : "Show less"; } });
    return [body, more];
  }

  var FILTERS = [["all", "All"], ["yours", "Your turn"], ["ready", "Ready to merge"], ["first", "Need a first look"],
    ["waiting", "Waiting on someone else"], ["expand", "Expand all"]];

  function matches(p, f, G) {
    return f === "all" || (G[f] || []).indexOf(p) >= 0;
  }

  function renderList(data, G) {
    var list = document.getElementById("list");
    var open = new Set(Array.prototype.map.call(list.querySelectorAll("details.pr[open]"), function (d) { return d.id; }));
    var rows = data.prs.slice().sort(byNewest).map(prRow);
    fill(list, rows);
    rows.forEach(function (r) { if (open.has(r.id)) r.open = true; });
    fill(document.getElementById("filters"), FILTERS.map(function (f) {
      return h("button", { class: "fbtn" + (state.filter === f[0] ? " on" : ""), type: "button", text: f[1], onclick: function () {
        if (f[0] === "expand") {
          var vis = rows.filter(function (r) { return !r.hidden; });
          var openAll = !vis.every(function (r) { return r.open; });
          vis.forEach(function (r) { r.open = openAll; });
          return;
        }
        state.filter = state.filter === f[0] ? "all" : f[0];
        render();
      } });
    }));
    applyFilter(G);
  }

  function applyFilter(G) {
    var term = state.term.toLowerCase().trim();
    var byNum = {};
    state.data.prs.forEach(function (p) { byNum[p.number] = p; });
    document.querySelectorAll("#list details.pr").forEach(function (r) {
      r.hidden = !(matches(byNum[r.dataset.number], state.filter, G) && (!term || r.dataset.search.indexOf(term) >= 0));
    });
  }

  function openRow(n) {
    var r = document.getElementById("pr-" + n);
    if (!r) return;
    r.hidden = false; r.open = true; r.scrollIntoView({ block: "center" });
  }

  function renderInfra(data) {
    fill(document.getElementById("infra-section"), h("h2", { text: "Other open PRs (index infrastructure)" }),
      data.infra.length ? h("ul", null, data.infra.map(function (p) {
        return h("li", null, a(p.url, "#" + p.number, "prnum"), " " + p.title + " ", h("span", { class: "by", text: p.author + " · " + fmtDays(daysSince(p.created)) + " open" }));
      })) : h("p", { class: "empty", text: "None." }));
  }

  function renderFoot(data) {
    fill(document.getElementById("foot"),
      h("p", null, "Built from the GitHub API for ", a("https://github.com/" + data.repo + "/pulls", data.repo),
        data.run_url ? [" by ", a(data.run_url, "this workflow run")] : null,
        ". Your turn: you commented or reviewed, and someone replied after you, unless another maintainer claimed the PR by assignment. " +
        "Pushes alone do not make it your turn. Ready to merge: nothing blocking or major in the AI review, safety and environment ok or minor, " +
        "and CI passing or waiting for approval. Merging and commenting happen on GitHub; this page only drafts the text."),
      h("p", { text: "Conversation summaries and draft replies are written by an AI model from the PR discussion; the code review by several AI models that read the source as text and never run it. Check both against the PR. Made with Claude (Anthropic's AI assistant) under @pieper's direction." }));
  }

  // --------------------------------------------------------------------------- live status

  function renderLive() {
    var el = document.getElementById("live");
    var d = state.data;
    if (!d) return;
    var gen = Date.parse(d.generated_at), mins = (Date.now() - gen) / 60000;
    var cls = state.pollError ? "down" : mins > STALE_MIN ? "stale" : "ok";
    el.className = "live " + cls;
    el.textContent = (state.pollError ? "Cannot reach the server · " : mins > STALE_MIN ? "Updates may be paused · " : "") +
      "checked GitHub " + minutesAgo(d.generated_at) + " · last change " + minutesAgo(d.data_changed_at || d.generated_at);
    el.title = "Generated " + new Date(gen).toLocaleString() + ". This page checks for a new snapshot every " + (POLL_MS / 1000) + " seconds.";
  }

  function render() {
    var d = state.data;
    if (!d) return;
    var G = groups(d, state.me);
    fill(document.getElementById("repo-link"), a("https://github.com/" + d.repo + "/pulls", d.repo));
    renderTiles(G, d);
    renderYours(G);
    renderReady(G);
    renderFirst(G);
    renderWaiting(G);
    renderChart(d);
    renderList(d, G);
    renderInfra(d);
    renderFoot(d);
    renderLive();
  }

  // --------------------------------------------------------------------------- data loading

  function fingerprint(p) { return [p.updated, p.turn, (p.next || {}).kind, p.src && p.src.head_sha, p.ai && p.ai.dir].join("|"); }

  function loadData() {
    return getJSON("data.json").then(function (d) {
      var old = state.data;
      state.changed = new Set();
      if (old) {
        var before = {};
        old.prs.forEach(function (p) { before[p.number] = fingerprint(p); });
        d.prs.forEach(function (p) { if (before[p.number] !== fingerprint(p)) state.changed.add(p.number); });
      }
      state.data = d;
      if (!state.me && d.default_me) setMe(d.default_me, false);
      fill(document.getElementById("maintainer-list"), (d.maintainers || []).map(function (m) { return h("option", { value: m }); }));
      render();
      state.changed.forEach(function (n) {
        var row = document.getElementById("pr-" + n);
        if (row) row.classList.add("flash");
      });
    });
  }

  function poll() {
    getJSON("version.json").then(function (v) {
      state.pollError = null;
      if (!state.data || v.data_hash !== state.data.data_hash) return loadData();
      state.data.generated_at = v.generated_at;
      renderLive();
    }).catch(function (e) {
      state.pollError = e;
      renderLive();
    }).then(function () {
      clearTimeout(state.timer);
      state.timer = setTimeout(poll, POLL_MS);
    });
  }

  function setMe(login, save) {
    state.me = (login || "").replace(/^@/, "").trim();
    var input = document.getElementById("me");
    if (input.value !== state.me) input.value = state.me;
    input.classList.toggle("unset", !state.me);
    if (save) store("triage.me", state.me);
  }

  function init() {
    var params = new URLSearchParams(location.search);
    setMe(params.get("me") || load("triage.me"), !!params.get("me"));
    var input = document.getElementById("me");
    input.addEventListener("change", function () { setMe(input.value, true); render(); });
    document.getElementById("q").addEventListener("input", function (e) {
      state.term = e.target.value;
      if (state.data) applyFilter(groups(state.data, state.me));
    });
    document.addEventListener("visibilitychange", function () { if (document.visibilityState === "visible") poll(); });
    setInterval(renderLive, 60000);
    loadData().catch(function (e) {
      document.getElementById("live").textContent = "Could not load data.json (" + e.message + ").";
      document.getElementById("live").className = "live down";
    }).then(function () {
      var m = location.hash.match(/^#pr-(\d+)$/);
      var target = params.get("pr") || (m && m[1]);
      if (target) openRow(target);
      state.timer = setTimeout(poll, POLL_MS);
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
