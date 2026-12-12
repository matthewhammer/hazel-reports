#!/usr/bin/env python3
"""^report(91): why loading our games takes so long, sometimes. Matthew, 2026-12-11: "we had a ticket for profiling why
these slides load so slowly (the turning nut logo during load takes a long, long time) --- please profile that again,
and report back with some ideas to help it", then "let's start a report with the question: 'Why does loading our
Games take so long sometimes?'" and "WIP report." ^ticket(1006). Reads data/runs.json; writes 091/index.html."""
import html, json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
TITLE = "Why Does Loading Our Games Take So Long, Sometimes?"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json")))["091"]
RUNS = json.load(open(os.path.join(HERE, "data", "runs.json")))
PR = "https://github.com/hazelgrove/hazel/pull/3010"
GH = "https://github.com/hazelgrove/hazel"

# ---- Figure 1: time to the first drawing, by slide, on build B1 (horizontal bars, a point at each bar's end) ----
def fig_load():
    rows = RUNS["B1"]["drawn"]
    W, L, R, top, bh, gap = 720, 230, 70, 28, 26, 12
    mx = 20.0
    sx = lambda v: L + (W - L - R) * v / mx
    o = [f'<svg class="viz" viewBox="0 0 {W} {top + len(rows) * (bh + gap) + 40}" role="img" aria-label="Seconds to the first drawing, by slide">']
    for t in range(0, 21, 5):
        o.append(f'<line x1="{sx(t)}" y1="{top - 6}" x2="{sx(t)}" y2="{top + len(rows) * (bh + gap)}" stroke="var(--line)" stroke-width="1"/>'
                 f'<text class="small" x="{sx(t)}" y="{top - 10}" text-anchor="middle">{t} s</text>')
    for i, (name, kind, dom, drawn) in enumerate(rows):
        y = top + i * (bh + gap)
        col = {"plain": "var(--accent, #2563eb)", "foreign": "#c2410c", "page": "#6b7280"}[kind]
        o.append(f'<text class="small" x="{L - 10}" y="{y + bh / 2 + 4}" text-anchor="end">{E(name)}</text>')
        o.append(f'<rect x="{L}" y="{y}" width="{sx(dom) - L}" height="{bh}" rx="3" fill="#9ca3af"/>')
        o.append(f'<rect x="{sx(dom) + 2}" y="{y}" width="{max(sx(drawn) - sx(dom) - 2, 1)}" height="{bh}" rx="3" fill="{col}"/>')
        o.append(f'<text class="small" x="{sx(drawn) + 6}" y="{y + bh / 2 + 4}">{drawn:.1f} s</text>')
        o.append(f'<circle cx="{sx(drawn)}" cy="{y + bh / 2}" r="6" fill="{col}" fill-opacity="0.01" data-s="{E(name)}" data-xl="slide" data-x="{E(name)}" data-yl="seconds to the first drawing (page ready at {dom:.1f} s)" data-y="{drawn:.1f}"/>')
    yl = top + len(rows) * (bh + gap) + 22
    lx = 40
    o.append(f'<rect x="{lx}" y="{yl - 10}" width="12" height="12" fill="#9ca3af"/><text class="small" x="{lx + 18}" y="{yl}">page fetched and parsed</text>'
             f'<rect x="{lx + 210}" y="{yl - 10}" width="12" height="12" fill="var(--accent, #2563eb)"/><text class="small" x="{lx + 228}" y="{yl}">game, model in the text</text>'
             f'<rect x="{lx + 420}" y="{yl - 10}" width="12" height="12" fill="#c2410c"/><text class="small" x="{lx + 438}" y="{yl}">game, model foreign</text>')
    o.append("</svg>")
    return "".join(o)

# ---- Figure 2: what runs where during a load (an illustration, the made-up widths roughly to scale for pinball) ----
def fig_threads():
    W = 720
    def lane(y, label, segs):
        t = [f'<text class="small" x="10" y="{y + 20}" font-weight="600">{E(label)}</text>']
        x = 120
        for w, name, col in segs:
            t.append(f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="4" fill="{col}" stroke="var(--line)"/>')
            if w > 44: t.append(f'<text class="small" x="{x + w / 2}" y="{y + 19}" text-anchor="middle">{E(name)}</text>')
            x += w + 2
        return "".join(t)
    g = lambda c: f"color-mix(in srgb, {c} 22%, var(--paper))"
    main = [(40, "fetch", g("#6b7280")), (60, "decks", g("#6b7280")), (60, "parse", g("#2563eb")), (110, "type check", g("#7c3aed")),
            (60, "evaluate", g("#16a34a")), (90, "livelits", g("#c2410c")), (70, "draw", g("#0891b2")), (40, "GC", g("#b91c1c"))]
    work = [(40, "", "transparent"), (60, "", "transparent"), (150, "idle", g("#d1d5db")), (130, "evaluate (results)", g("#16a34a")), (150, "idle", g("#d1d5db"))]
    return (f'<svg viewBox="0 0 {W} 130" role="img" aria-label="The main thread does the load; the worker mostly waits">'
            + lane(14, "main thread", main) + lane(64, "worker", work)
            + f'<text class="small" x="120" y="122">time → (one cold load; the main thread is busy throughout, so the nut does not turn smoothly)</text></svg>')

def table(head, rows, label, n):
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {label}</p><div class="wrap"><table><tr>' + "".join(f"<th>{E(h)}</th>" for h in head) + "</tr>"]
    for r in rows: t.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return "".join(t) + "</table></div>"

B = RUNS["builds"]
builds = table(["build", "what", "commit", "run"], [[f"<b>{k}</b>", E(v["what"]), f'<a href="{GH}/commit/{v["commit"]}"><code>{v["commit"]}</code></a>', f'<a href="{GH}/actions/runs/{v["run"]}">{v["run"]}</a>'] for k, v in B.items()],
               "The builds each figure and table measures, all made and profiled on GitHub’s Ubuntu runners in Chrome, a cold load each (a fresh browser profile, <code>&amp;fresh=1</code>).", 1)
named = table(["where (inclusive, overlapping)", "ms"], [[E(a), f"{b:,}"] for a, b in RUNS["B2"]["pinball_inclusive"]],
              "Plain Pinball on build B2 (9.4 s to its first drawing): time on the main thread inside each part of Hazel. A part’s time includes what it calls, so the rows overlap and do not add up.", 2)
PH = RUNS.get("B3")
if PH:
    phase_rows = [[E(p)] + [f"{PH['phases'][s].get(p, 0):,}" for s in PH["slides"]] for p in PH["order"]]
    phases = table(["phase (innermost)"] + PH["slides"], phase_rows, PH["label"], 3)
    P4 = RUNS["B4"]
    P5 = RUNS["B5"]
    phases5 = table(["phase (innermost)"] + P5["slides"], [[E(p)] + [f"{P5['phases'][x].get(p, 0):,}" for x in P5["slides"]] for p in P5["order"]]
                    + [["<b>drawn at (s)</b>"] + [f"<b>{x:.1f}</b>" for x in P5["drawn"]]], P5["label"], 5)
    phases4 = table(["phase (innermost)"] + P4["slides"], [[E(p)] + [f"{P4['phases'][s].get(p, 0):,}" for s in P4["slides"]] for p in P4["order"]]
                    + [["<b>drawn at (s)</b>"] + [f"<b>{x:.1f}</b>" for x in P4["drawn"]]], P4["label"], 4)
    foreign = PH["text"]
else:
    phases = phases4 = phases5 = ""
    foreign = ("<p><b>Being measured now.</b> The foreign slides’ profiles were lost in the first runs: once the game draws, its frames keep "
               "the main thread so busy that the profiler cannot stop. The next run stops the game’s frames the moment it draws, profiles "
               "plain and foreign side by side twice each, and splits every sample by the innermost phase on its stack (parse, type check, "
               "evaluation, livelit, hazel-jit compile, hazel-jit run, persistence, view, GC).</p>")

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 091 · performance · 2026-12-11, revised {updated} MST · <span class="wip">work in progress</span> · ^ticket(1006), after <a href="../090/">report 090</a></p>
<h1>{TITLE}</h1>
<p class="sub">Pinball and Gnome Dig as livelits on <a href="{PR}">#3010</a>: while a game slide loads, Hazel’s nut turns for a long time, from about 7 s to about 40 s. Where does that time go, and what would shorten it?</p>
<p class="main-idea"><b>Main idea. A game slide’s load is almost all Hazel’s own work on the page’s main thread: parsing, type checking, evaluating and setting up the livelits, with garbage collection throughout, while the worker built to take that work mostly waits. “Sometimes” is mostly which slide: a game whose model is foreign takes 2.3 times as long as the same game with its model in the text, because one step only foreign slides took interpreted the livelit’s whole definition on the main thread; that step now uses the compiled definition, and the gap is gone.</b></p>
<ul class="findings">
<li><b>Not the network:</b> 1 to 1.7 s of a 7 to 17 s load (figure 1).</li>
<li><b>The worker idles</b> about 90% of the load; the main thread does the work (section 2).</li>
<li><b>Foreign costs 2.3×:</b> pinball draws in 6.7 s with its model in the text and in 16.5 s with it foreign (figure 1).</li>
<li><b>Fixed:</b> one step interpreted the whole livelit definition; from the compiled definition, foreign pinball draws in 8.9 s instead of 17.5 to 19.3 s (table 5).</li>
<li><b>Type checking</b> is the largest single phase of plain pinball’s load, about 1.9 s (table 3).</li>
<li><b>Six more ideas</b> for what every slide pays (section 5).</li>
</ul>
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#question">The question, and what “sometimes” means</a></li>
<li>2. <a href="#where">Where the time goes</a></li>
<li>3. <a href="#named">Inside Hazel, by part</a></li>
<li>4. <a href="#foreign">The foreign cost</a></li>
<li>5. <a href="#ideas">Ideas</a></li>
<li>6. <a href="#method">Method</a></li>
<li>7. <a href="#open">Open</a></li>
</ol>

<h2 id="question">1. The question, and what “sometimes” means</h2>
<p><b>The same slide loads in very different times for four reasons: which game, whether its model is foreign, which machine, and whether the tab is shown.</b></p>
<figure>{fig_load()}<figcaption><b>Figure 1.</b> Seconds from navigation to the first drawing of each slide, cold, on build B1 (table 1). Grey: the page fetched and parsed. Coloured: Hazel’s own work until the slide draws. Hover a bar’s end for its number.</figcaption></figure>
<ul>
<li><b>Which game, and whether its model is foreign:</b> on the same machine, the start page draws in 2.9 s, plain Pinball in 6.7 s, and Pinball with its model foreign in 16.5 s (figure 1).</li>
<li><b>Which machine:</b> the GitHub runner is faster than Matthew’s laptop; in the laptop’s browser pane the foreign pinball slide took about 40 s.</li>
<li><b>Which browser:</b> Firefox drew the foreign pinball slide in 19 s on the same runner, against 16.5 s in Chrome.</li>
<li><b>Whether the tab is shown:</b> a hidden tab pauses its animation frames, so a slide opened in the background can seem not to load at all.</li>
</ul>

<h2 id="where">2. Where the time goes</h2>
<p><b>On the page’s main thread, in Hazel’s own code and the garbage collector; the worker, which runs the program’s evaluation off the main thread, idles about 90% of the load.</b></p>
<figure>{fig_threads()}<figcaption><b>Figure 2.</b> What runs where during a game slide’s load, as an illustration: the widths are rough, from the profiles of build B1 and B2. The main thread parses, type checks, evaluates and sets up every livelit before the slide can draw; the worker waits for most of it.</figcaption></figure>
<p>On build B1, the foreign pinball slide’s main thread was busy for 11.2 s in Hazel and 5.0 s in the garbage collector before the slide drew; its worker was idle for 26.9 of 27.8 s. Plain pinball: 5.8 s in Hazel and 0.9 s of garbage collection, the worker idle 7.8 of 8.6 s.</p>
{builds}

<h2 id="named">3. Inside Hazel, by part</h2>
<p><b>Type checking is the largest part, about 2.1 s of plain pinball’s load; then setting up the livelits, evaluating on the main thread, parsing, and garbage collection.</b></p>
<p>Build B2 keeps OCaml’s function names and source lines (<code>--pretty --debuginfo</code>), so each sample can be named by its <code>.re</code> file. It runs about 40% slower than the release build (plain pinball: 9.4 s against 6.7 s), and needs a 4 MB stack in Chrome, so its shares are a guide, not exact.</p>
{named}
<ul>
<li><b>Evaluation on the main thread:</b> 0.8 s of the evaluator ran on the page, not the worker.</li>
<li><b><code>PerfMetrics</code></b> covers 1.25 s; it may only wrap other work, or cost something itself: to check.</li>
<li><b>Other decks’ slides are parsed</b> at every load: the console shows the backpack and parser docs’ slides being parsed while a livelit slide loads.</li>
</ul>

<h2 id="foreign">4. The foreign cost</h2>
<p><b>Foreign pinball took about 9 s more than plain pinball to draw: one step interpreted the livelit’s whole definition on the main thread. Taking that step from the compiled definition removed the gap.</b></p>
{foreign}
{phases4}
<h3 id="fix">The step, and the change</h3>
<p><b>A foreign store filled its first state by interpreting the livelit’s whole definition, on the main thread. It now takes the first state from the compiled definition, and the foreign slides load as fast as the plain ones.</b></p>
<p>V8’s log, with the caller in the editor recorded for every evaluation sample, named one step: <code>LivelitProj.aside_get</code>, the first time a foreign use is drawn, called <code>UpdateCmdRunner.init_model</code>. That evaluates the definition (every member, each closing over the helpers before it) and then <code>init</code>, by substitution. For Gnome Dig, whose <code>init</code> is a plain record, nearly all of it is the definition. The update and the view of the same livelit already ran compiled by hazel-jit; the compiled definition has <code>init</code> too.</p>
<p>The change (<a href="{PR}">#3010</a>, 705ef413ee): take <code>init</code> from the compiled definition when it is <code>Pure(model)</code> and the model holds no splice; otherwise, as for the history table’s <code>init</code>, which makes a splice, use the interpreter as before. In the browser pane, after the change, foreign pinball loaded, played, and 📜 make history filled 18 rows with no livelit errors.</p>
{phases5}
<ul>
<li><b>Foreign pinball:</b> 17.5 to 19.3 s before, 8.9 s after; evaluation 5.4 s → 0.43 s, garbage collection 3.3 s → 0.69 s.</li>
<li><b>Foreign Gnome Dig:</b> 17.9 s before, 8.3 s after.</li>
<li><b>What is left</b> is what every game slide pays: type checking, parsing, the view (section 5’s ideas 2 to 6).</li>
</ul>
{phases}

<h2 id="ideas">5. Ideas</h2>
<p><b>The largest gains would come from the foreign slides’ extra 10 s and from not repeating the same type check at every load.</b></p>
<ol>
<li><b>Done: the foreign cost</b> (section 4). The foreign store’s first state comes from the compiled definition: about 9 s off pinball, 9 s off Gnome Dig.</li>
<li><b>Keep each shipped slide’s parse and type check</b> by a hash of its text: the slides are fixed, so this work is the same every time. About 3 s on a game slide.</li>
<li><b>Type check and evaluate in the worker</b>, so the main thread stays free and the nut keeps turning.</li>
<li><b>Draw the code first and the livelits after</b>, so the slide appears before every livelit is ready.</li>
<li><b>Parse only the slide on screen</b>, not the other decks’ slides.</li>
<li><b>Allocate less</b>: garbage collection is 1.3 s of plain pinball’s load and 5 s of foreign pinball’s, much of it likely converting models between Hazel and JavaScript.</li>
<li><b>Check <code>PerfMetrics</code></b>: does measuring the load cost part of the load?</li>
</ol>

<h2 id="method">6. Method</h2>
<p><b>A GitHub job builds the branch, serves it, and loads each slide cold in Chrome with a CPU profile of the page and of every worker, from navigation until the slide draws.</b></p>
<ul>
<li>The tool is <code>scripts/load_profile.mjs</code> on <code>trial/1006-load-profile</code>, run by <code>.github/workflows/load-profile.yml</code> on every push to that branch.</li>
<li>“Drawn” means Hazel’s loading screen is gone and a livelit on the slide has drawn something (an SVG, a canvas, a table or a button).</li>
<li>Samples every 0.25 ms. Each is named by the innermost OCaml source line that <code>--debuginfo</code> tags near the sampled JavaScript.</li>
<li>Release builds keep no names, and <code>js_of_ocaml</code> ignores <code>--source-map-inline</code> in dune’s release profile, so build B1 gives totals only.</li>
<li>Nothing here ran on the laptop.</li>
</ul>

<h2 id="open">7. Open</h2>
<ol>
<li><b>Gnome Dig in the browser pane:</b> both Dig slides stop with “Stack overflow” during the first calculation there, with this change and without it (<code>&amp;jit_update=off</code>); in Chrome with its own stack, on GitHub, both draw (11.9 and 11.5 s, run 48894569249), so the pane’s stack is smaller than Chrome’s; Dig’s first calculation recurses deep enough to matter.</li>
<li><b>The laptop’s 40 s:</b> how much is the machine, and how much a busy or hidden pane.</li>
<li><b>Warm loads:</b> every load here is cold; what does a second load in the same browser cost?</li>
<li><b>The stuck profiler:</b> why DevTools could not stop profiling a foreign slide.</li>
</ol>
</main></body>'''

EXTRA = """
  .main-idea { border-left: 4px solid var(--accent, #2563eb); padding: 0.4em 0 0.4em 0.9em; margin: 1.2em 0 0.6em; }
  ul.findings { margin-top: 0.3em; } ul.findings li { margin: 0.25em 0; }
  .tcap { margin: 1.2em 0 0.3em; font-size: 0.92em; }
  svg .small { font-size: 12px; fill: var(--ink); }
  .bubble { position: fixed; z-index: 50; pointer-events: none; background: var(--paper); color: var(--ink); border: 1px solid var(--line);
            border-radius: 6px; padding: 8px 12px; font: inherit; font-size: 1rem; line-height: 1.45; box-shadow: 0 2px 10px rgba(0,0,0,0.18); }
  .bubble .sw { display: inline-block; width: 0.75em; height: 0.75em; border-radius: 50%; margin-right: 6px; vertical-align: -1px; }
  .bubble .k { color: var(--muted); }
"""
BUBBLE = """<script>(function () {
  var b = document.createElement("div"); b.className = "bubble"; b.hidden = true; document.body.appendChild(b);
  function near(svg, e) { var best = null, bd = 40 * 40;
    svg.querySelectorAll("circle[data-y]").forEach(function (c) { var r = c.getBoundingClientRect(), dx = r.left + r.width / 2 - e.clientX, dy = r.top + r.height / 2 - e.clientY, d = dx * dx + dy * dy;
      if (d < bd) { bd = d; best = c; } }); return best; }
  document.querySelectorAll("svg.viz").forEach(function (svg) {
    svg.addEventListener("mousemove", function (e) { var c = near(svg, e); if (!c) { b.hidden = true; return; }
      var d = c.dataset, cs = getComputedStyle(c).fill;
      b.innerHTML = '<div><span class="sw" style="background:' + cs + '"></span><b></b></div><div><span class="k"></span>: <span></span></div><div><span class="k"></span>: <span></span></div>';
      var f = b.querySelectorAll("b, span:not(.sw)"); f[0].textContent = d.s; f[1].textContent = d.xl; f[2].textContent = d.x; f[3].textContent = d.yl; f[4].textContent = d.y;
      b.hidden = false; var x = e.clientX + 14, y = e.clientY + 14, w = b.offsetWidth, h = b.offsetHeight;
      b.style.left = Math.min(x, innerWidth - w - 8) + "px"; b.style.top = (y + h > innerHeight ? e.clientY - h - 10 : y) + "px"; });
    svg.addEventListener("mouseleave", function () { b.hidden = true; });
  });
})();</script>"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))
thumb = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200"><style>.bg{fill:#fff}.t{font:700 15px system-ui,sans-serif;fill:#1f2328}.m{font:10px system-ui,sans-serif;fill:#5b6470}.p{fill:#2563eb}.f{fill:#c2410c}.g{fill:#9ca3af}'
         '@media (prefers-color-scheme: dark){.bg{fill:#16181d}.t{fill:#e8e6e3}.m{fill:#a2a9b3}}</style><rect class="bg" width="320" height="200"/>'
         '<text class="t" x="16" y="30">Why do our games load slowly?</text><text class="m" x="16" y="48">seconds to the first drawing, cold</text>'
         '<rect class="g" x="16" y="70" width="14" height="22"/><rect class="p" x="31" y="70" width="70" height="22"/><text class="m" x="106" y="85">Pinball 6.7 s</text>'
         '<rect class="g" x="16" y="104" width="14" height="22"/><rect class="f" x="31" y="104" width="200" height="22"/><text class="m" x="236" y="119">foreign 16.5 s</text>'
         '<text class="m" x="16" y="160">the main thread does it; the worker waits</text></svg>\n')
os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
for _n in ("thumb.svg", "thumb-light.svg", "thumb-dark.svg"): open(os.path.join(HERE, "img", _n), "w").write(thumb)
json.dump({"title": TITLE, "blurb": BLURB, "builds": {k: v["commit"] for k, v in B.items()}, "files": ["gen091.py", "data/runs.json"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 091/index.html;", updated)
