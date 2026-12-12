// Helpers shared by the review pages. All text from GitHub or from AI reviewers is untrusted: it is inserted
// as text, never as HTML, and links are made only from http(s) URLs.
(function () {
  "use strict";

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
  // replaceChildren() would print null as text; this skips empty pieces like h() does.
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
  function local(url, text, cls) { return h("a", { href: url, class: cls }, text); }
  function daysSince(t) { return t ? (Date.now() - Date.parse(t)) / 86400000 : 0; }
  function fmtDays(d) {
    if (d < 1) return "today";
    if (d < 60) return Math.round(d) + "d ago";
    if (d < 730) return Math.round(d / 30.4) + "mo ago";
    return (d / 365).toFixed(1) + "y ago";
  }
  function fmtDate(t) { return t ? new Date(t).toLocaleDateString(undefined, { month: "short", day: "numeric", year: "numeric" }) : ""; }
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
  function sourceUrl(scmUrl, commit, path, line) {
    var base = (scmUrl || "").replace(/\.git$/, "").replace(/\/$/, "");
    if (!/^https:\/\/github\.com\//.test(base) || !path) return null;
    return base + "/blob/" + commit + "/" + path.split("/").map(encodeURIComponent).join("/") + (line ? "#L" + line : "");
  }
  var OVERALL_CLASS = { "no concerns": "ok", "minor issues": "ok", "needs fixes": "warn", "do not accept": "bad", "incomplete": "muted" };
  var RATING_CLASS = { ok: "ok", minor: "ok", concern: "warn", blocking: "bad", unknown: "muted" };
  var VERDICT = { ok: ["Maintainer verdict: OK", "ok"], concerns: ["Maintainer verdict: concerns", "warn"], blocking: ["Maintainer verdict: blocking", "bad"] };

  // "2 say needs fixes, 1 says minor issues"
  function overallText(overall) {
    var counts = {};
    Object.keys(overall || {}).forEach(function (k) { counts[overall[k]] = (counts[overall[k]] || 0) + 1; });
    return Object.keys(counts).sort(function (x, y) { return counts[y] - counts[x]; })
      .map(function (k) { return counts[k] + (counts[k] === 1 ? " says " : " say ") + k; }).join(", ");
  }
  function worstOverall(overall) {
    var order = ["do not accept", "needs fixes", "incomplete", "minor issues", "no concerns"];
    var vals = Object.keys(overall || {}).map(function (k) { return overall[k]; });
    for (var i = 0; i < order.length; i++) if (vals.indexOf(order[i]) >= 0) return order[i];
    return "incomplete";
  }

  // A small Markdown renderer for previewing drafts the way GitHub shows them: headings, paragraphs, block quotes,
  // lists, fenced code, inline code, bold, italics and http(s) links. It builds DOM nodes from text only (no HTML).
  function inline(text) {
    var out = [], re = /(`[^`]+`)|(\*\*[^*]+\*\*|__[^_]+__)|(\*[^*\s][^*]*\*|_[^_\s][^_]*_)|(\[([^\]]+)\]\((https?:\/\/[^\s)]+)\))/g, last = 0, m;
    while ((m = re.exec(text))) {
      if (m.index > last) out.push(text.slice(last, m.index));
      if (m[1]) out.push(h("code", { text: m[1].slice(1, -1) }));
      else if (m[2]) out.push(h("strong", null, inline(m[2].slice(2, -2))));
      else if (m[3]) out.push(h("em", null, inline(m[3].slice(1, -1))));
      else out.push(a(m[6], inline(m[5])));
      last = re.lastIndex;
    }
    if (last < text.length) out.push(text.slice(last));
    return out;
  }
  function markdown(src) {
    var lines = String(src || "").replace(/\r\n?/g, "\n").split("\n"), out = [], i = 0;
    function para(buf) { if (buf.length) out.push(h("p", null, inline(buf.join(" ")))); }
    while (i < lines.length) {
      var line = lines[i], m;
      if ((m = line.match(/^\s*(```+|~~~+)/))) {
        var fence = m[1], code = [];
        for (i++; i < lines.length && lines[i].trim().indexOf(fence) !== 0; i++) code.push(lines[i]);
        out.push(h("pre", null, h("code", { text: code.join("\n") })));
        i++;
      } else if ((m = line.match(/^(#{1,6})\s+(.*)$/))) {
        out.push(h("h" + Math.min(6, m[1].length + 2), { class: "mdh" }, inline(m[2])));
        i++;
      } else if (/^\s*>/.test(line)) {
        var q = [];
        for (; i < lines.length && /^\s*>/.test(lines[i]); i++) q.push(lines[i].replace(/^\s*>\s?/, ""));
        out.push(h("blockquote", null, markdown(q.join("\n"))));
      } else if (/^\s*([-*+]|\d+[.)])\s+/.test(line)) {
        var ordered = /^\s*\d+[.)]/.test(line), items = [];
        for (; i < lines.length && (/^\s*([-*+]|\d+[.)])\s+/.test(lines[i]) || (/^\s{2,}\S/.test(lines[i]) && items.length)); i++) {
          var lm = lines[i].match(/^\s*(?:[-*+]|\d+[.)])\s+(.*)$/);
          if (lm) items.push(lm[1].replace(/^\[[ xX]\]\s+/, function (c) { return /x/i.test(c) ? "☑ " : "☐ "; }));
          else items[items.length - 1] += " " + lines[i].trim();
        }
        out.push(h(ordered ? "ol" : "ul", null, items.map(function (t) { return h("li", null, inline(t)); })));
      } else if (!line.trim()) {
        i++;
      } else {
        var buf = [];
        for (; i < lines.length && lines[i].trim() && !/^\s*(```|~~~|#{1,6}\s|>|[-*+]\s|\d+[.)]\s)/.test(lines[i]); i++) buf.push(lines[i].trim());
        para(buf);
        if (!buf.length) i++;
      }
    }
    return out;
  }

  // An editable draft with Write and Preview tabs, as on GitHub.
  function draftEditor(text, rows) {
    var box = h("textarea", { class: "draft", rows: String(rows || 10), spellcheck: "true", "aria-label": "Draft comment" });
    box.value = text || "";
    var preview = h("div", { class: "mdpreview", hidden: true });
    var write = h("button", { class: "tab on", type: "button", text: "Write" });
    var show = h("button", { class: "tab", type: "button", text: "Preview" });
    write.addEventListener("click", function () { box.hidden = false; preview.hidden = true; write.classList.add("on"); show.classList.remove("on"); });
    show.addEventListener("click", function () {
      fill(preview, markdown(box.value));
      box.hidden = true; preview.hidden = false; show.classList.add("on"); write.classList.remove("on");
    });
    return { box: box, el: h("div", { class: "editor" }, h("div", { class: "tabs", role: "tablist" }, write, show), box, preview) };
  }

  window.TriageUtil = { h: h, fill: fill, a: a, local: local, safeUrl: safeUrl, daysSince: daysSince, fmtDays: fmtDays, fmtDate: fmtDate,
    getJSON: getJSON, getText: getText, sourceUrl: sourceUrl, OVERALL_CLASS: OVERALL_CLASS, RATING_CLASS: RATING_CLASS, VERDICT: VERDICT,
    overallText: overallText, worstOverall: worstOverall, markdown: markdown, draftEditor: draftEditor };
})();
