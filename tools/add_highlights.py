#!/usr/bin/env python3
"""Sentence highlights on a report (Matthew, 2026-11-27: "a 'highlight sentence' feature to the latest report, and all reports
going forward"). Each sentence of the report's text takes a click, and cycles through three states:
  not highlighted (as it starts);
  pre discussion, yellow: a bookmark, to discuss with Cyrus or the team;
  post discussion, grey: a secondary emphasis, still to discuss (Matthew, 2026-11-30: "I'm using 'post discussion' as
    'secondary emphasis, pre discussion'");
A shift-click marks it, or unmarks it, as a fourth (Matthew, 2026-11-30: "another color in the system: pink for sections that
need to be revised ... shift-click creates a pink highlight, meaning that I want you to revise, remove or expand that section,
depending on context"):
  to revise, pink: for the agent to revise, remove or expand, as fits.
Each highlighted thing has a visited dot (Matthew, 2026-11-30: "a 'visited' bullet/dot for each highlighted thing that gets reset
with an on-screen button. I'll use that for 'visited' during my meetings with Cyrus, or the team"): open until it is visited,
filled after, on its sentence, its chip and its line in the list; going to it from its chip or its line visits it, a click on
the dot toggles it, and ↺ Reset visited (over the page, and in the list) clears them all; kept in this browser, apart from the
highlights. Each highlighted sentence's first words are also a chip in the nav's outline of the page (nav.js's "on this page"), under the
section it is in, in order (Matthew, 2026-11-30); and a button copies them all as a message for the agent ("copy highlighted
sentences for agent": each with its section, its state and its UUID, and what each state asks).
What is highlighted stays so after a reload: kept in this browser's storage (localStorage), for this report's address. At the
end of the report, one list of every sentence highlighted, in the order they appear, each marked pre or post discussion; a
click on one there goes to it.

Each sentence has a UUID (Matthew, 2026-11-29: "a UUID for each sentence, changed when we edit it, or left the same if the
change is a simple typo"). The UUIDs are kept beside the page, in sentences.json (its text and UUID, sentence by sentence,
in order), and each build matches the page's sentences against it:
  the same words: the same UUID;
  a simple typo's change (at most 2 characters, 3 in a sentence over 80, with the same numbers and the same negations): the
    same UUID, its text updated;
  anything else: a new UUID, so a highlight of the old sentence stays in the list, marked as no longer in the report.
The build prints each kept-as-typo and each new sentence. To give a sentence a new UUID after all, delete its entry from
sentences.json and build again. The page finds a sentence's UUID by a hash of its words; a sentence the build did not see
(one a script adds) is known by that hash, as before, and highlights made when every sentence was known by its hash move to
the UUIDs on the first visit.

The sentences are found in the report's paragraphs, list items, captions and table cells (not headings, code blocks,
figures' drawings or buttons), split after . ! ? or … where the next word starts with a capital, a digit or a quote; a
sentence that runs through a link or a code chip is one sentence, and a link in it still opens on a click. The browser
splits them (the script below), and this build splits them the same way (sentences()) to give them their UUIDs; the page
counts what it matched in window.__hl.

Idempotent (between markers).  python3 tools/add_highlights.py page.html ..."""
import html.parser, json, os, re, struct, sys, unicodedata, uuid

B, E = "<!-- highlights: begin -->", "<!-- highlights: end -->"
BLOCK = B + r'''
<style>
  .hl-s { border-radius: 3px; -webkit-box-decoration-break: clone; box-decoration-break: clone; transition: background-color .15s, color .15s; }
  @media (hover: hover) { .hl-s:not([data-hl]):hover { background: color-mix(in srgb, #facc15 22%, transparent); cursor: pointer; } .hl-s[data-hl]:hover { cursor: pointer; } }
  .hl-s[data-hl="1"], .hl-chip[data-hl="1"] { background: #fde047; color: #111827; }
  .hl-s[data-hl="2"], .hl-chip[data-hl="2"] { background: #475569; color: #f1f5f9; }
  .hl-s[data-hl="3"], .hl-chip[data-hl="3"] { background: #f9a8d4; color: #3b0a1f; }
  #cnav .hl-nav { display: flex; flex-wrap: wrap; gap: 3px; margin: 3px 0 5px; }
  #cnav li.hl-nav-top { list-style: none; }
  #cnav a.hl-navchip { display: inline-block; flex: 0 1 auto; min-width: 0; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; box-sizing: border-box;
    font: 600 11px/1.6 system-ui, sans-serif; padding: 0 7px; border-radius: 999px; text-decoration: none !important; }
  #cnav a.hl-navchip[data-hl="1"] { background: #fde047 !important; color: #111827 !important; }
  #cnav a.hl-navchip[data-hl="2"] { background: #475569 !important; color: #f1f5f9 !important; }
  #cnav a.hl-navchip[data-hl="3"] { background: #f9a8d4 !important; color: #3b0a1f !important; }
  .hl-vdot { font: inherit; background: none; border: none; padding: 0 2px 0 0; margin: 0; cursor: pointer; color: #16a34a; font-size: 0.85em; line-height: 1; vertical-align: 1px; }
  .hl-vdot[aria-pressed="false"] { color: var(--muted, GrayText); }
  /* (Matthew, 2026-12-10) in a table of numbers, a highlighted cell keeps its dot and its value on one line */
  table.nums td:has(.hl-vdot) { white-space: nowrap; }
  .hl-vdot:focus-visible { outline: 2px solid #f59e0b; outline-offset: 1px; border-radius: 3px; }
  #cnav a.hl-navchip .hl-vdot { color: inherit; padding-right: 4px; }
  #cnav a.hl-navchip.hl-visited { opacity: 0.8; }
  @media print { .hl-vdot { display: none; } }
  #cnav a.hl-navchip.hl-seen { outline: 2.5px solid #f59e0b; outline-offset: 1px; font-weight: 800; }
  .hl-s[data-hl] code { background: transparent; color: inherit; }
  .hl-s.hl-flash { outline: 3px solid var(--accent, #6d28d9); outline-offset: 2px; }
  #highlights h2 { margin-top: 56px; }
  #highlights .hl-help { color: var(--muted, GrayText); }
  #highlights ol { padding-left: 1.6em; }
  #highlights li { margin: .5em 0; cursor: pointer; }
  #highlights li:hover .hl-text { text-decoration: underline; text-decoration-color: var(--line, #ccc); }
  .hl-chip { display: inline-block; font: 600 0.78em system-ui, sans-serif; padding: 1px 8px; border-radius: 999px; margin-right: 6px; white-space: nowrap; vertical-align: 1px; }
  .hl-gone { color: var(--muted, GrayText); font-style: italic; }
  .hl-tools button { font: inherit; font-size: 0.9em; padding: 4px 12px; border-radius: 8px; border: 1px solid var(--line, #ccc); background: var(--paper, Canvas); color: var(--ink, CanvasText); cursor: pointer; margin-right: 6px; }
  .hl-dock { position: fixed; right: 14px; bottom: 14px; z-index: 40; display: flex; gap: 6px; align-items: center; }
  .hl-dock[hidden] { display: none; }
  .hl-badge, .hl-dock .hl-agent { padding: 6px 12px; border-radius: 999px; font: 600 13px system-ui, sans-serif; cursor: pointer;
    text-decoration: none; background: var(--paper, Canvas); color: var(--ink, CanvasText); border: 1px solid var(--line, #ccc); box-shadow: 0 2px 10px rgba(0,0,0,.18); }
  @media print { .hl-dock, .hl-tools { display: none; } .hl-s:not([data-hl]) { background: none; } }
</style>
<script>
/* Sentence highlights (tools/add_highlights.py): a click on a sentence cycles it through not highlighted, pre discussion and
   post discussion; kept in this browser for this report; one list of them at the end, in the order they appear. */
(() => {
  "use strict";
  const KEY = "hazel-reports/highlights:" + location.pathname.replace(/index\.html$/, "");
  const main = document.querySelector("main") || document.body;
  const SKIP = "script,style,pre,svg,math,button,input,textarea,select,nav,h1,h2,h3,h4,h5,h6,.series,.hl-skip,#highlights,.hl-badge,.hl-dock,.theme-toggle";
  const BLOCKS = "p,li,figcaption,td,th,dd,dt,blockquote";
  const NAMES = { 1: "pre discussion", 2: "post discussion", 3: "to revise" };
  const load = () => { try { const m = JSON.parse(localStorage.getItem(KEY)); return m && typeof m === "object" ? m : {}; } catch (e) { return {}; } };
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(marks)); } catch (e) { /* this visit only */ } };
  const hash = t => { let x = 0x811c9dc5; for (let i = 0; i < t.length; i++) { x ^= t.charCodeAt(i); x = Math.imul(x, 0x01000193); } return (x >>> 0).toString(36); };
  const norm = t => t.replace(/\s+/g, " ").trim();
  // 1. the text, block by block: each paragraph, item, caption or cell's own text nodes, in order
  const groups = new Map(), walker = document.createTreeWalker(main, NodeFilter.SHOW_TEXT);
  for (let n; (n = walker.nextNode()); ) {
    const el = n.parentElement; if (!el || !n.data.trim() || el.closest(SKIP)) continue;
    const b = el.closest(BLOCKS); if (!b || !main.contains(b)) continue;
    if (!groups.has(b)) groups.set(b, []); groups.get(b).push(n);
  }
  // 2. each block's sentences: a cut after . ! ? or …, and closing quotes or brackets, where the next word starts with a capital,
  // a digit, a quote or an opening bracket; each sentence known by its words, a second of the same words numbered
  // (Matthew, 2026-12-01: "as a rule, each Figure is its own sentence, and can be highlighted independently of the description
  // that follows") a figure's or a table's label, "Figure 1." or "Table 2.", is a sentence whatever word follows it
  const END = /\bFigure\s+\d+[a-z]?\.(?=\s)|\bTable\s+\d+[a-z]?\.(?=\s)|[.!?…]+["”’)\]]*(?=\s+["“‘(\[]*[\p{Lu}\d^¹²³\p{Extended_Pictographic}])/gu;
  // each sentence's UUID, by the hash of its words (a second of the same words, the second in the list); from the build
  const IDS = /*IDS*/{};
  const TEXT = new Map(), ORDER = [], seen = new Map(), OLD = new Map();
  for (const [b, nodes] of groups) {
    const full = nodes.map(n => n.data).join(""), cuts = [0];
    END.lastIndex = 0; for (let m; (m = END.exec(full)); ) cuts.push(m.index + m[0].length);
    cuts.push(full.length);
    const sents = [];
    for (let i = 0; i + 1 < cuts.length; i++) {
      let a = cuts[i], z = cuts[i + 1]; while (a < z && /\s/.test(full[a])) a++; while (z > a && /\s/.test(full[z - 1])) z--;
      const t = norm(full.slice(a, z)); if (!/[\p{L}\d]/u.test(t)) continue;
      const h = hash(t), k = seen.get(h) || 0; seen.set(h, k + 1);
      const old = h + (k ? "-" + k : ""), id = (IDS[h] && IDS[h][k]) || old;
      if (id !== old) OLD.set(id, old);
      sents.push({ a, z, id }); TEXT.set(id, t); ORDER.push(id);
    }
    // 3. each text node's parts that lie in a sentence, wrapped: a sentence through a link or a chip is several spans, one id
    let off = 0;
    for (const n of nodes) {
      const s0 = off, s1 = off + n.data.length; off = s1;
      const parts = sents.filter(S => S.a < s1 && S.z > s0); if (!parts.length) continue;
      const frag = document.createDocumentFragment(); let p = s0;
      for (const S of parts) {
        const a = Math.max(S.a, s0), z = Math.min(S.z, s1);
        if (a > p) frag.append(n.data.slice(p - s0, a - s0));
        const sp = document.createElement("span"); sp.className = "hl-s"; sp.dataset.s = S.id; sp.textContent = n.data.slice(a - s0, z - s0);
        frag.append(sp); p = z;
      }
      if (p < s1) frag.append(n.data.slice(p - s0));
      n.replaceWith(frag);
    }
  }
  const rank = new Map(ORDER.map((id, i) => [id, i]));
  let marks = load();
  // a highlight made when sentences were known by their hash moves to the sentence's UUID
  let moved = 0;
  for (const [id, old] of OLD) if (marks[old] && !marks[id]) { marks[id] = marks[old]; delete marks[old]; moved++; }
  if (moved) save();
  window.__hl = { sentences: ORDER.length, byUuid: OLD.size, byHash: ORDER.length - OLD.size, uuids: Object.values(IDS).flat().length, moved };
  // 4. the list at the end, and a badge that goes to it
  const sec = document.createElement("section"); sec.id = "highlights";
  sec.innerHTML = '<h2>Highlighted sentences</h2><p class="hl-help">Click any sentence above to mark it <span class="hl-chip" data-hl="1">pre discussion</span> ' +
    '(a bookmark, to discuss with Cyrus or the team); again, <span class="hl-chip" data-hl="2">post discussion</span> (a secondary emphasis, still to discuss); again, not highlighted. ' +
    'Shift-click marks it <span class="hl-chip" data-hl="3">to revise</span> (for the agent to revise, remove or expand, as fits), and again unmarks it. ' +
    'Each is also a chip in the outline at the left. Kept in this browser, for this report.</p>' +
    '<div class="hl-list"></div><p class="hl-tools"><button type="button" class="hl-agent">🤖 Copy highlighted sentences for agent</button><button type="button" class="hl-copy">📋 Copy the list</button><button type="button" class="hl-vreset">↺ Reset visited</button><button type="button" class="hl-clear">Clear all</button></p>';
  const dataEl = main.querySelector('script[type="application/json"]');
  if (dataEl && dataEl.parentElement === main) main.insertBefore(sec, dataEl); else main.append(sec);
  const dock = document.createElement("div"); dock.className = "hl-dock"; dock.hidden = true;
  const badge = document.createElement("a"); badge.className = "hl-badge"; badge.href = "#highlights";
  const dockAgent = document.createElement("button"); dockAgent.type = "button"; dockAgent.className = "hl-agent"; dockAgent.textContent = "🤖 Copy for agent"; dockAgent.title = "Copy highlighted sentences for agent";
  const dockReset = document.createElement("button"); dockReset.type = "button"; dockReset.className = "hl-agent hl-vreset"; dockReset.textContent = "↺ Reset visited"; dockReset.title = "Every highlighted thing not visited again";
  dock.append(dockReset, dockAgent, badge); document.body.append(dock);
  // (visited: each highlighted thing's dot, kept in this browser apart from the highlights)
  const VKEY = "hazel-reports/visited:" + location.pathname.replace(/index\.html$/, "");
  let visited = (() => { try { const v = JSON.parse(localStorage.getItem(VKEY)); return v && typeof v === "object" ? v : {}; } catch (e) { return {}; } })();
  const vsave = () => { try { localStorage.setItem(VKEY, JSON.stringify(visited)); } catch (e) { /* this visit only */ } };
  const vdot = (id, tag) => `<${tag} class="hl-vdot" ${tag === "button" ? 'type="button"' : 'role="button" tabindex="0"'} data-id="${esc(id)}" aria-pressed="${!!visited[id]}" title="${visited[id] ? "Visited (click: not yet)" : "Not visited yet (click: visited)"}">${visited[id] ? "●" : "○"}</${tag}>`;
  function visit(id, on) { if (on) visited[id] = new Date().toISOString(); else delete visited[id]; vsave(); paint(); }
  const esc = t => t.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const listed = () => Object.keys(marks).filter(id => marks[id] && (marks[id].s === 1 || marks[id].s === 2 || marks[id].s === 3))
    .sort((a, b) => (rank.has(a) ? rank.get(a) : 1e9) - (rank.has(b) ? rank.get(b) : 1e9) || String(marks[a].at).localeCompare(String(marks[b].at)));
  function paint() {
    for (const el of main.querySelectorAll(".hl-s")) { const m = marks[el.dataset.s]; if (m && m.s) el.dataset.hl = m.s; else delete el.dataset.hl; }
    const ids = listed(), box = sec.querySelector(".hl-list");
    box.innerHTML = ids.length ? "<ol>" + ids.map(id => { const m = marks[id], gone = !rank.has(id);
      return `<li data-id="${esc(id)}">${vdot(id, "button")}<span class="hl-chip" data-hl="${m.s}">${NAMES[m.s]}</span><span class="hl-text">${esc(TEXT.get(id) || m.t || "")}</span>${gone ? ' <span class="hl-gone">(no longer in this report)</span>' : ""}</li>`; }).join("") + "</ol>"
      : '<p class="hl-gone">None yet.</p>';
    const pre = ids.filter(id => marks[id].s === 1).length, post = ids.filter(id => marks[id].s === 2).length, rev = ids.filter(id => marks[id].s === 3).length;
    const nv = ids.filter(id => visited[id]).length;
    dock.hidden = !ids.length; badge.textContent = `🖍 ${pre} pre · ${post} post discussion` + (rev ? ` · ${rev} to revise` : "") + (nv ? ` · ${nv} of ${ids.length} visited` : "");
    for (const d of main.querySelectorAll("button.hl-vdot")) if (!d.closest("#highlights")) d.remove();
    for (const id of ids) { const f = first(id); if (f) f.insertAdjacentHTML("beforebegin", vdot(id, "button")); }
    navChips();
  }
  // 6. (Matthew, 2026-11-30: "for highlighted sentences -- please add the first few words, as a yellow chip, into the outline on
  // the LHS when that one is selected. Place in order, within the existing outline structure") each highlighted sentence's first
  // words as a chip in the nav's outline of this page (nav.js's "on this page", built when the page has loaded), under the
  // heading of the section it is in, in the order they appear; a click on one goes to the sentence
  const first = id => main.querySelector(`.hl-s[data-s="${CSS.escape(id)}"]`);
  const FOLLOWS = Node.DOCUMENT_POSITION_FOLLOWING;
  const sectionOf = (el, heads) => { let at = null; for (const h of heads) { if (h.compareDocumentPosition(el) & FOLLOWS) at = h; else break; } return at; };
  const firstWords = t => { let w = ""; for (const x of t.split(" ")) { if (w && (w + " " + x).length > 32) break; w = w ? w + " " + x : x; } return w.length < t.length ? w + "…" : w; };
  let navWait = null;
  // (Matthew, 2026-11-30: "the highlighted terms get extra emphasis on the LHS nav bar when they are visible on RHS") each
  // sentence's parts in sight, counted (a sentence through a link is several parts); its chip ringed while any is in the window
  const seenN = new Map();
  const markSeen = id => { const on = (seenN.get(id) || 0) > 0; for (const c of document.querySelectorAll(`#cnav a.hl-navchip[data-id="${CSS.escape(id)}"]`)) c.classList.toggle("hl-seen", on); };
  if (window.IntersectionObserver) {
    const io = new IntersectionObserver(es => { const ch = new Set();
      for (const e of es) { const id = e.target.dataset.s; seenN.set(id, Math.max(0, (seenN.get(id) || 0) + (e.isIntersecting ? 1 : -1))); ch.add(id); }
      for (const id of ch) markSeen(id); });
    main.querySelectorAll(".hl-s").forEach(x => io.observe(x));
  }
  function navChips() {
    const on = document.querySelector("#cnav .cn-on");
    if (!on) { if (!navWait && window.MutationObserver) { navWait = new MutationObserver(() => { if (document.querySelector("#cnav .cn-on")) { navWait.disconnect(); navChips(); } });
        navWait.observe(document.body, { childList: true, subtree: true }); setTimeout(() => navWait.disconnect(), 15000); } return; }
    on.querySelectorAll(".hl-nav, .hl-nav-top").forEach(x => x.remove());
    const rows = [...on.children].map(li => { const a = li.querySelector(":scope > a[href^='#']"), h = a && document.getElementById(decodeURIComponent(a.getAttribute("href").slice(1)));
      return h ? { li, a, h } : null; }).filter(Boolean);
    const byLi = new Map(), heads = rows.map(r => r.h);
    for (const id of listed()) { const sp = first(id); if (!sp) continue; const h = sectionOf(sp, heads), r = h ? rows[heads.indexOf(h)] : null;
      if (!byLi.has(r)) byLi.set(r, []); byLi.get(r).push(id); }
    for (const [r, ids] of byLi) {
      const box = document.createElement("div"); box.className = "hl-nav";
      for (const id of ids) { const a = document.createElement("a"), t = TEXT.get(id) || marks[id].t || "";
        a.className = "hl-navchip" + ((seenN.get(id) || 0) > 0 ? " hl-seen" : "") + (visited[id] ? " hl-visited" : ""); a.href = "#highlights"; a.dataset.hl = marks[id].s; a.dataset.id = id; a.innerHTML = vdot(id, "span") + esc(firstWords(t)); a.title = `${NAMES[marks[id].s]}${visited[id] ? ", visited" : ""}: ${t}`; box.append(a); }
      if (r) r.a.after(box); else { const li = document.createElement("li"); li.className = "hl-nav-top"; li.append(box); on.prepend(li); }
    }
  }
  document.addEventListener("click", e => { const d = e.target.closest(".hl-vdot"); if (d) { e.preventDefault(); e.stopPropagation(); visit(d.dataset.id, !visited[d.dataset.id]); return; }
    if (e.target.closest(".hl-vreset")) { e.preventDefault(); e.stopPropagation(); visited = {}; vsave(); paint(); return; }
    const c = e.target.closest("#cnav a.hl-navchip"); if (!c) return; e.preventDefault(); goTo(c.dataset.id); }, true);
  document.addEventListener("keydown", e => { const d = e.target.closest && e.target.closest("span.hl-vdot"); if (d && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); visit(d.dataset.id, !visited[d.dataset.id]); } });
  function goTo(id) {
    const f = first(id); if (!f) return;
    if (!visited[id]) visit(id, true);   // (going to it is visiting it)
    f.scrollIntoView({ behavior: "smooth", block: "center" });
    const all = main.querySelectorAll(`.hl-s[data-s="${CSS.escape(id)}"]`); all.forEach(el => el.classList.add("hl-flash"));
    setTimeout(() => all.forEach(el => el.classList.remove("hl-flash")), 1400);
  }
  // 7. (Matthew, 2026-11-30: "also give me a way to copy all of those selections to you, as a message. 'copy highlighted
  // sentences for agent'") the highlighted sentences as a message for the agent: the report, what each state asks, then each
  // sentence under its section's heading, in order, with its state and its UUID (the report's sentences.json)
  const headText = h => { const c = h.cloneNode(true); c.querySelectorAll("a.anchor, .copyanchor, button").forEach(x => x.remove()); return norm(c.textContent || "").replace(/#\s*$/, "").trim(); };
  function agentText() {
    const ids = listed(), heads = [...main.querySelectorAll("h2, h3")].filter(h => !h.closest("#highlights"));
    const num = (location.pathname.match(/\/reports\/0*(\d+)(?:-draft)?\/?/) || [])[1], count = s => ids.filter(id => marks[id].s === s).length;
    const out = [`Highlighted sentences${num ? ` in ^report(${num})` : ""}, “${document.title}”`, location.href.split("#")[0],
      `${count(3)} to revise (pink: revise, remove or expand that part of the report, as fits its context), ${count(1)} pre discussion (yellow: bookmarks, to discuss with Cyrus or the team), ${count(2)} post discussion (grey: a secondary emphasis, also still to discuss).`,
      "In the order they appear, under their sections; each with its id in the report's sentences.json."];
    let cur, n = 0; const gone = [];
    for (const id of ids) {
      const sp = first(id); if (!sp) { gone.push(id); continue; }
      const h = sectionOf(sp, heads);
      if (h !== cur || n === 0) { cur = h; out.push("", h ? `§ ${headText(h)}${h.id ? ` (#${h.id})` : ""}` : "§ (before the first section)"); }
      out.push(`${++n}. [${NAMES[marks[id].s]}${visited[id] ? ", visited" : ""}] ${TEXT.get(id) || marks[id].t || ""} (id ${id})`);
    }
    if (gone.length) { out.push("", "§ no longer in this report (revised since it was highlighted)"); for (const id of gone) out.push(`${++n}. [${NAMES[marks[id].s]}] ${marks[id].t || ""} (id ${id})`); }
    return out.join("\n");
  }
  function copyText(text, b, label, done) {
    const ok = () => { b.textContent = done; setTimeout(() => { b.textContent = label; }, 1600); };
    const fallback = () => { const ta = document.createElement("textarea"); ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0"; document.body.append(ta); ta.select();
      try { if (document.execCommand("copy")) ok(); } catch (err) { /* no clipboard here */ } ta.remove(); };
    try { navigator.clipboard.writeText(text).then(ok, fallback); } catch (err) { fallback(); }
  }
  dockAgent.addEventListener("click", () => copyText(agentText(), dockAgent, "🤖 Copy for agent", "🤖 Copied for the agent"));
  // 5. a click on a sentence cycles it; a link, a button or a selection of text is left alone
  // (a shift-click marks it to revise, or unmarks it: the text's own shift-click, extending a selection, kept from it)
  main.addEventListener("mousedown", e => { if (e.shiftKey && e.target.closest(".hl-s") && !e.target.closest("a,button,input,select,textarea,summary,label,svg,#highlights")) e.preventDefault(); });
  main.addEventListener("click", e => {
    if (e.target.closest("a,button,input,select,textarea,summary,label,svg,#highlights")) return;
    const sel = window.getSelection ? String(window.getSelection()) : ""; if (sel.trim() && !e.shiftKey) return;
    const sp = e.target.closest(".hl-s"); if (!sp) return;
    const id = sp.dataset.s, cur = (marks[id] && marks[id].s) | 0, nx = e.shiftKey ? (cur === 3 ? 0 : 3) : cur === 3 ? 0 : (cur + 1) % 3;
    if (e.shiftKey && window.getSelection) window.getSelection().removeAllRanges();
    if (nx) marks[id] = { s: nx, t: TEXT.get(id) || sp.textContent, at: (marks[id] && marks[id].at) || new Date().toISOString() }; else delete marks[id];
    save(); paint();
  });
  sec.addEventListener("click", e => {
    if (e.target.closest(".hl-agent")) { const b = e.target.closest(".hl-agent"); copyText(agentText(), b, "🤖 Copy highlighted sentences for agent", "🤖 Copied for the agent"); return; }
    if (e.target.closest(".hl-copy")) {
      const lines = listed().map(id => `- [${NAMES[marks[id].s]}] ${TEXT.get(id) || marks[id].t}`), text = (document.title + "\n" + location.href.split("#")[0] + "\n\n" + lines.join("\n")).trim();
      copyText(text, e.target.closest(".hl-copy"), "📋 Copy the list", "📋 Copied");
      return;
    }
    if (e.target.closest(".hl-clear")) { const n = listed().length; if (n && confirm(`Clear all ${n} highlighted sentences in this report?`)) { marks = {}; save(); paint(); } return; }
    const li = e.target.closest("li[data-id]"); if (!li) return;
    goTo(li.dataset.id);
  });
  addEventListener("storage", e => { if (e.key === KEY) { marks = load(); paint(); } });   // (another tab of this report)
  paint();
})();
</script>
''' + E


# --- the sentences, split as the script above splits them in the browser ---
JS_SPACE = "\t\n\v\f\r                  　﻿"
SKIP_TAGS = {"script", "style", "pre", "svg", "math", "button", "input", "textarea", "select", "nav", "h1", "h2", "h3", "h4", "h5", "h6"}
SKIP_CLASSES = {"series", "hl-skip", "hl-badge", "theme-toggle"}
SKIP_IDS = {"highlights"}
BLOCK_TAGS = {"p", "li", "figcaption", "td", "th", "dd", "dt", "blockquote"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
# a start tag that ends an open <p> in a browser's parse
CLOSES_P = {"address", "article", "aside", "blockquote", "details", "div", "dl", "fieldset", "figcaption", "figure", "footer", "form",
            "h1", "h2", "h3", "h4", "h5", "h6", "header", "hr", "main", "nav", "ol", "p", "pre", "section", "table", "ul"}
PUNCT, CLOSERS, OPENERS = ".!?…", "\"”’)]", "\"“‘(["


def norm(t):
    return " ".join(x for x in re.split("[" + re.escape(JS_SPACE) + "]+", t) if x)


def pictographic(c):
    o = ord(c)
    return (0x1F000 <= o <= 0x1FAFF or 0x2600 <= o <= 0x27BF or 0x2300 <= o <= 0x23FF or 0x2B00 <= o <= 0x2BFF
            or 0x2190 <= o <= 0x21FF or 0x25A0 <= o <= 0x25FF or o in (0xA9, 0xAE, 0x203C, 0x2049, 0x2122, 0x2139, 0x2934, 0x2935, 0x3030, 0x303D, 0x3297, 0x3299))


def starts(c):   # the script's [\p{Lu}\d^¹²³\p{Extended_Pictographic}] (\d is ASCII in JavaScript)
    return unicodedata.category(c) == "Lu" or c in "0123456789^¹²³" or pictographic(c)


LABEL = re.compile(r"(?:Figure|Table)[" + re.escape(JS_SPACE) + r"]+[0-9]+[a-z]?\.(?=[" + re.escape(JS_SPACE) + r"])")


def word(c):   # JavaScript's \b word characters (ASCII)
    return c.isascii() and (c.isalnum() or c == "_")


def cuts(full):   # the script's END regex, matched left to right as RegExp.exec does
    out, p, n = [0], 0, len(full)
    while p < n:
        if full[p] in "FT" and (p == 0 or not word(full[p - 1])):   # a figure's or a table's label: its own sentence
            m = LABEL.match(full, p)
            if m: out.append(m.end()); p = m.end(); continue
        if full[p] in PUNCT:
            j = p
            while j < n and full[j] in PUNCT: j += 1
            while j < n and full[j] in CLOSERS: j += 1
            k = j
            if k < n and full[k] in JS_SPACE:
                while k < n and full[k] in JS_SPACE: k += 1
                while k < n and full[k] in OPENERS: k += 1
                if k < n and starts(full[k]):
                    out.append(j); p = j; continue
        p += 1
    out.append(n)
    return out


class Blocks(html.parser.HTMLParser):
    """Each block's text nodes (not whitespace only), in the order the browser walks them, inside <main> (or <body>)."""
    def __init__(self, has_main):
        super().__init__(convert_charrefs=True)
        self.stack, self.buf, self.blocks, self.order, self.root = [], [], {}, [], "main" if has_main else "body"

    def flush(self):
        t = "".join(self.buf); self.buf = []
        if not t.strip(JS_SPACE): return
        roots = [i for i, e in enumerate(self.stack) if e[0] == self.root]
        if not roots: return
        if any(e[0] in SKIP_TAGS or e[1] & SKIP_CLASSES or e[2] in SKIP_IDS for e in self.stack): return
        for i in range(len(self.stack) - 1, roots[0], -1):
            if self.stack[i][0] in BLOCK_TAGS:
                key = self.stack[i][3]
                if key not in self.blocks: self.blocks[key] = []; self.order.append(key)
                self.blocks[key].append(t); return

    def close(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag: del self.stack[i:]; return

    def handle_starttag(self, tag, attrs):
        self.flush()
        if self.stack and self.stack[-1][0] in ("script", "style"): return
        open_tags = [e[0] for e in self.stack]
        if tag in CLOSES_P and "p" in open_tags: self.close("p")
        if tag == "li" and "li" in open_tags:
            last = max(i for i, t in enumerate(open_tags) if t == "li")
            if not any(t in ("ul", "ol") for t in open_tags[last + 1:]): self.close("li")
        if tag in ("td", "th"):
            for t in ("td", "th"):
                if t in open_tags and "tr" not in open_tags[max(i for i, x in enumerate(open_tags) if x == t):]: self.close(t)
        if tag == "tr" and "tr" in open_tags: self.close("tr")
        if tag in ("dd", "dt"):
            for t in ("dd", "dt"):
                if t in open_tags and "dl" not in open_tags[max(i for i, x in enumerate(open_tags) if x == t):]: self.close(t)
        if tag in VOID: return
        a = dict(attrs)
        self.stack.append((tag, set((a.get("class") or "").split()), a.get("id"), self.getpos()))

    def handle_startendtag(self, tag, attrs):
        self.flush()

    def handle_endtag(self, tag):
        self.flush()
        if self.stack and self.stack[-1][0] in ("script", "style") and tag != self.stack[-1][0]: return
        self.close(tag)

    def handle_data(self, d):
        self.buf.append(d)

    def handle_comment(self, d):
        self.flush()


def sentences(page):
    """The page's sentences, in order, as the script finds them: [(hash, k, text)], k numbering a second of the same words."""
    p = Blocks(re.search(r"<main[\s>]", page) is not None); p.feed(page); p.flush()
    out, seen = [], {}
    for key in p.order:
        full = "".join(p.blocks[key]); c = cuts(full)
        for i in range(len(c) - 1):
            t = norm(full[c[i]:c[i + 1]])
            if not any(ch.isalpha() or ch in "0123456789" for ch in t): continue
            h = fnv(t); k = seen.get(h, 0); seen[h] = k + 1
            out.append((h, k, t))
    return out


def fnv(t):   # the script's hash: FNV-1a over UTF-16 code units, base 36
    b = t.encode("utf-16-le"); x = 0x811c9dc5
    for u in struct.unpack("<%dH" % (len(b) // 2), b):
        x = ((x ^ u) * 0x01000193) & 0xFFFFFFFF
    if not x: return "0"
    d = "0123456789abcdefghijklmnopqrstuvwxyz"; s = ""
    while x: x, r = divmod(x, 36); s = d[r] + s
    return s


# --- each sentence's UUID ---
NUM = re.compile(r"\d+(?:[.,]\d+)*")
NEG = re.compile(r"\b(?:not|no|never|none|nothing|neither|nor|without|cannot)\b|n[’']t\b", re.I)


def lev(a, b, cap):
    """Edit distance of a and b, or cap + 1 once it is past cap."""
    if abs(len(a) - len(b)) > cap: return cap + 1
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i] + [0] * len(b); lo = cur[0]
        for j, cb in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)); lo = min(lo, cur[j])
        if lo > cap: return cap + 1
        prev = cur
    return prev[-1]


def typo(old, new):
    """A simple typo's change: a few characters, the same numbers, the same negations."""
    cap = 3 if max(len(old), len(new)) > 80 else 2
    if NUM.findall(old) != NUM.findall(new): return False
    if sorted(m.lower() for m in NEG.findall(old)) != sorted(m.lower() for m in NEG.findall(new)): return False
    return lev(old, new, cap) <= cap


def assign(found, registry):
    """found: [(hash, k, text)]; registry: [{"id", "t"}] from the last build. Returns ([uuid per sentence], new registry, notes)."""
    ids, free, notes = [None] * len(found), {}, []
    for e in registry: free.setdefault(e["t"], []).append(e["id"])
    for i, (_, _, t) in enumerate(found):   # the same words
        if free.get(t): ids[i] = free[t].pop(0)
    left = [(t, u) for t, us in free.items() for u in us]
    for i, (_, _, t) in enumerate(found):   # a typo's change
        if ids[i]: continue
        for j, (ot, u) in enumerate(left):
            if typo(ot, t):
                ids[i] = u; del left[j]; notes.append(f"  kept (typo) {u[:8]}: {ot!r} -> {t!r}"); break
    for i, (_, _, t) in enumerate(found):
        if not ids[i]: ids[i] = str(uuid.uuid4()); notes.append(f"  new {ids[i][:8]}: {t!r}")
    return ids, [{"id": u, "t": t} for u, (_, _, t) in zip(ids, found)], notes


def add(path):
    s = open(path, encoding="utf-8").read()
    if B in s:
        s = s[:s.index(B)] + s[s.index(E) + len(E):]
    found = sentences(s)
    reg_path = os.path.join(os.path.dirname(os.path.abspath(path)), "sentences.json")
    registry = json.load(open(reg_path, encoding="utf-8")) if os.path.exists(reg_path) else []
    ids, registry, notes = assign(found, registry)
    with open(reg_path, "w", encoding="utf-8") as f:
        json.dump(registry, f, ensure_ascii=False, indent=0); f.write("\n")
    by_hash = {}
    for (h, k, _), u in zip(found, ids): by_hash.setdefault(h, []).append(u)
    block = BLOCK.replace("/*IDS*/{}", json.dumps(by_hash, separators=(",", ":")))
    i = s.rindex("</body>")
    s = s[:i] + block + "\n" + s[i:]
    open(path, "w", encoding="utf-8").write(s)
    print(f"highlights: {path}: {len(found)} sentences, " + (f"{len(notes)} new or kept as typos:" if notes else "every UUID kept"))
    if registry and len(notes) < len(found):
        for n in notes: print(n)


if __name__ == "__main__":
    for p in sys.argv[1:]:
        add(p)
