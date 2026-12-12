#!/usr/bin/env python3
"""^report(93): Fumola and Rust side by side (^ticket(1031)). Matthew, 2026-12-12: "write 93 as the Fumola vs Rust
comparison"; "it only makes sense to compare within one language exec env, when talking about the benefits of a DCG,
and let's confirm this claim with data." Report 92's program, in Fumola (its data, 092/data) and in Rust over adapton_rs
(Adapton/adapton-rs's report 92 sweep on GitHub's runners, 093/data/rust-gh): the same input, symbols, levels, chunks
and trees. Each language's DCG against its own plain runs; across the languages, the plain runs only. Writes 093/index.html."""
import glob, html, json, math, os, re, statistics as st, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "087"))
from _panel import panel, key
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
TITLE = "Fumola and Rust, Side by Side: A DCG's Benefit Is Measured Within One Language"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json"))).get("093", "")
F_DIR = os.path.join(ROOT, "092", "data")
R_DIR = next(d for d in [os.path.join(HERE, "data", "rust-gh", "report92-rust", "data"), os.path.join(HERE, "data", "rust", "data")] if os.path.exists(d))
F_META = json.load(open(os.path.join(F_DIR, "runs.json"))); R_META = json.load(open(os.path.join(R_DIR, "run.json")))
DORDER = ["one", "frac:0.02", "frac:0.1", "frac:0.25", "frac:0.5", "all"]
DLAB = {"one": "#one", "frac:0.02": "#fraction 0.02", "frac:0.1": "#fraction 0.1", "frac:0.25": "#fraction 0.25", "frac:0.5": "#fraction 0.5", "all": "#all"}
LANGS = ("fumola", "rust")
LNAME = {"fumola": "Fumola", "rust": "Rust"}

def rows_of(path):
    out = []
    for l in open(path):
        if l.startswith("{") and '"n"' in l:
            r = json.loads(l)
            if r.get("ok") and not r.get("wrong"): out.append(r)
    return out
def cell(rows, k, d=None):
    rs = [r for r in rows if r["K"] == k and (d is None or (r.get("frac") or r.get("demand")) == d)]
    if not rs: return None
    rep = st.median(st.median(r["stream_us"][1:]) for r in rs) / 1e3
    c = {"plain": st.median(r["plain"] for r in rs) / 1e3, "build": st.median(r["build"] for r in rs) / 1e3, "repair": rep,
         "ptsort": st.median(r["ptsort"] for r in rs) / 1e3, "pmin": st.median(r["pmin"] for r in rs) / 1e3, "ptmin": st.median(r["ptmin"] for r in rs) / 1e3,
         "elems": st.median(r.get("delems", 0) for r in rs), "chunks": rs[0]["chunks"], "rounds": len(rs)}
    c["over"] = c["build"] / c["plain"]
    c["cross"] = (c["build"] - c["plain"]) / (c["plain"] - c["repair"]) if c["plain"] > c["repair"] else None
    return c
DATA = {}
for lang, d in (("fumola", F_DIR), ("rust", R_DIR)):
    rows = [r for f in sorted(glob.glob(os.path.join(d, "report92-k*.jsonl"))) for r in rows_of(f)]
    mins = rows_of(os.path.join(d, "report92-min.jsonl"))
    DATA[lang] = {"C": {(k, dd): cell(rows, k, dd) for k in (8, 12) for dd in DORDER},
                  "M": {k: cell(mins, k) for k in (4, 6, 8, 10, 12)},
                  "mem": [json.loads(l) for l in open(os.path.join(d, "report92-mem.jsonl")) if '"arm"' in l]}
C = lambda lang, k, d: DATA[lang]["C"].get((k, d))
N = 50000

def cross(build, plain, repair):
    return (build - plain) / (plain - repair) if plain > repair else None
def cr(x): return "never" if x is None else "at once" if x <= 0 else f"{x:.2f}"
def ms(x): return "—" if x is None else (f"{x:,.0f} ms" if x >= 100 else f"{x:.1f} ms" if x >= 1 else f"{x * 1000:.0f} µs")
def ratio(x): return f"{x:.2f}×" if x < 10 else f"{x:,.0f}×"

# ---- the numbers the prose names ({{name}} in data/text.json)
NUM = {}
for lang in LANGS:
    for k in (8, 12):
        for d in DORDER:
            c = C(lang, k, d)
            if not c: continue
            t = f"{lang[0]}{k}_{d.replace('frac:0.', 'f').replace(':', '')}"
            NUM[t + "_over"] = f"{c['over']:.2f}"; NUM[t + "_cross"] = cr(c["cross"]); NUM[t + "_rep"] = ms(c["repair"])
            NUM[t + "_tree"] = f"{c['build'] / c['ptsort']:.2f}"; NUM[t + "_elems"] = f"{c['elems']:,.0f}"; NUM[t + "_first"] = ms(c["build"])
    NUM[f"{lang[0]}_plain"] = ms(st.median(c["plain"] for c in DATA[lang]["C"].values() if c))
    NUM[f"{lang[0]}_ptsort"] = ms(st.median(c["ptsort"] for c in DATA[lang]["C"].values() if c))
    for k, c in DATA[lang]["M"].items():
        if c:
            NUM[f"{lang[0]}min{k}_tree"] = f"{c['build'] / c['ptmin']:.2f}" if c["build"] / c["ptmin"] < 10 else f"{c['build'] / c['ptmin']:,.0f}"
            NUM[f"{lang[0]}min{k}_rep"] = ms(c["repair"]); NUM[f"{lang[0]}min{k}_first"] = ms(c["build"]); NUM[f"{lang[0]}min{k}_ptmin"] = ms(c["ptmin"])
f_plain = st.median(c["plain"] for c in DATA["fumola"]["C"].values() if c); r_plain = st.median(c["plain"] for c in DATA["rust"]["C"].values() if c)
NUM["plain_gap"] = f"{f_plain / r_plain:,.0f}"
NUM["rep_gap8"] = f"{C('fumola', 8, 'all')['repair'] / C('rust', 8, 'all')['repair']:,.0f}"
NUM["f8_all_rep_over_rplain"] = f"{C('fumola', 8, 'all')['repair'] / r_plain:.1f}"
NUM["f8_one_rep_over_rplain"] = f"{C('fumola', 8, 'one')['repair'] / r_plain:.1f}"
NUM["r8_all_rep_vs_fplain"] = f"{f_plain / C('rust', 8, 'all')['repair']:,.0f}"
NUM["f_machine"] = "GitHub ubuntu-latest (AMD EPYC 9V74 for its K = 12 job)"; NUM["r_machine"] = E(R_META.get("machine", ""))
def mem_growth(lang, arm, k):
    rs = [r for r in DATA[lang]["mem"] if r["arm"] == arm and r["K"] == k and r.get("ok")]
    if not rs: return None
    n = min(len(r["edits"]) for r in rs)
    return (st.median(r["edits"][n - 1][2] for r in rs) - st.median(r["edits"][0][2] for r in rs)) / 1024 / (n - 1)
for lang in LANGS:
    for arm, k, t in (("sort all", 8, "all8"), ("sort all", 12, "all12"), ("sort one chunk", 8, "one8"), ("least", 8, "least8"), ("plain", 8, "plain8")):
        g = mem_growth(lang, arm, k); NUM[f"{lang[0]}mem_{t}"] = "—" if g is None else f"{max(0.0, g):.2f}"

# ---- (Matthew, 2026-12-12: "let's extend each report (92 and 93) rather than overwrite them"; "we need to tune each system/language")
# 100,000 elements, each language at the two levels its own K sweep picked: Fumola's in 092/data/n100000, Rust's in 094/n100000
D100 = {"fumola": os.path.join(ROOT, "092", "data", "n100000"), "rust": os.path.join(ROOT, "094", "n100000", "data")}
DATA100 = {}
for lang, d in D100.items():
    if not os.path.exists(os.path.join(d, "runs.json")): continue
    rows = [r for f in sorted(glob.glob(os.path.join(d, "report92-k*.jsonl"))) for r in rows_of(f)]
    ks = sorted({r["K"] for r in rows})
    DATA100[lang] = {"KS": ks, "C": {(k, dd): cell(rows, k, dd) for k in ks for dd in DORDER}, "run": json.load(open(os.path.join(d, "runs.json")))["run"]}
def tab_100k(num):
    body = []
    for lang in LANGS:
        g = DATA100.get(lang)
        if not g: continue
        for k in g["KS"]:
            for d in ("one", "frac:0.1", "all"):
                c = g["C"].get((k, d))
                if not c: continue
                body.append([LNAME[lang], f"{k}", f"<b>{DLAB[d]}</b>", f"{c['elems']:,.0f}", f"{c['over']:.2f}", f"{c['plain'] / c['repair']:.1f}", f"<b>{cr(c['cross'])}</b>"])
    return table(["language", "K (its own)", "demand", "elements held", "overhead", "saving per edit", "crossover (edits)"], body,
                 "100,000 elements, each language at the two levels its own sweep of K picked (the fastest repair, the soonest crossover; reports 92 and 94), each against its own plain sort: the first run with a DCG ÷ the plain sort (overhead), the plain sort ÷ a repair (the saving per edit), and the crossover.", num)
for lang, g in DATA100.items():
    t = "f" if lang == "fumola" else "r"
    NUM[f"{t}100_ka"], NUM[f"{t}100_kb"] = str(g["KS"][0]), str(g["KS"][-1])
    NUM[f"{t}100_plain"] = ms(st.median(c["plain"] for c in g["C"].values() if c))
    for w, k in (("a", g["KS"][0]), ("b", g["KS"][-1])):
        for d in ("one", "all"):
            c = g["C"].get((k, d))
            if c: NUM[f"{t}100_{w}_{d}_cross"] = cr(c["cross"]); NUM[f"{t}100_{w}_{d}_over"] = f"{c['over']:.2f}"; NUM[f"{t}100_{w}_{d}_save"] = f"{c['plain'] / c['repair']:.1f}"
if len(DATA100) == 2:
    pf, pr = (st.median(c["plain"] for c in DATA100[l]["C"].values() if c) for l in LANGS); NUM["plain100_ratio"] = f"{pf / pr:,.0f}"
TEXT = json.load(open(os.path.join(HERE, "data", "text.json")))
def T(k):
    v = TEXT.get(k, "<p><b>Being written.</b></p>")
    missing = [m for m in re.findall(r"\{\{(\w+)\}\}", v) if m not in NUM]
    if missing: raise SystemExit(f"text {k}: no number for {missing}")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: NUM[m.group(1)], v)

def table(head, body, label, n):
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {label}</p><div class="wrap"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"]
    for r in body: t.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return "".join(t) + "</table></div>"

COL = {("fumola", 8): "#2563eb", ("fumola", 12): "#93c5fd", ("rust", 8): "#c2410c", ("rust", 12): "#fdba74"}

# ---- Figure 1: the illustration: one yardstick per language (made-up sizes, each language on its own scale)
def fig_yardsticks():
    W = 900
    o = [f'<svg class="ill" viewBox="0 0 {W} 250" role="img" aria-label="Within each language, a DCG is measured against the same program without it, each on its own scale">']
    def bar(x, y, w, fill, txt):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="4" fill="{fill}" fill-opacity="0.85"/><text class="small" x="{x + w + 8}" y="{y + 18}">{txt}</text>')
    o.append('<text class="lbl" x="20" y="24" font-weight="600">Fumola, on its own scale</text>')
    bar(40, 40, 520, "#93c5fd", "the same program, run again after the edit")
    bar(40, 72, 60, "#2563eb", "a repair with the DCG")
    o.append('<text class="lbl" x="20" y="134" font-weight="600">Rust, on its own scale</text>')
    bar(40, 150, 520, "#fdba74", "the same program, run again after the edit")
    bar(40, 182, 100, "#c2410c", "a repair with the DCG")
    o.append('<text class="small" x="40" y="236">What the DCG saves is the ratio of the two bars in each language; the two scales are not compared.</text>')
    o.append("</svg>")
    return "".join(o)

# ---- Figure 2: the crossover against elements held, both languages, both K
def fig_cross_shape(num):
    ser = []
    for lang in LANGS:
        for k in (8, 12):
            pts, notes = [], {}
            for d in DORDER:
                c = C(lang, k, d)
                if not c or c["cross"] is None or not c["elems"]: continue
                x = c["elems"]; y = max(c["cross"], 0.02)
                if any(p[0] == x for p in pts): continue
                pts.append((x, y)); notes[x] = f"{DLAB[d]}: crossover {cr(c['cross'])} edits; first run with a DCG {c['over']:.2f}× its own plain sort"
            ser.append({"name": f"{LNAME[lang]}, K = {k}", "color": COL[(lang, k)], "dash": lang == "rust", "pts": pts, "label": f"{LNAME[lang]} K={k}", "notes": notes})
    xs = sorted({x for s in ser for x, _ in s["pts"]})
    k_svg, kh = key([(s["color"], s["dash"], s["name"]) for s in ser], x=80, y=14, width=800)
    top = 14 + kh + 40
    svg = panel(80, top, 700, 380, "Edits until the DCG pays, against its own language’s plain sort", ser, xs, lambda y, f=False: f"{y:.2f}", ylog=False, ylab="crossover (edits)", xlog=True, xlab="elements the demanded tree held")
    cap = (f"Figure {num}. The crossover (the edits after which the first run with a DCG plus a repair per edit costs less than sorting again from scratch after every edit, in the same language) against how many elements the demanded tree held, "
           f"{N:,} elements, each language on GitHub’s runners. Solid: Fumola (report 92’s data); dashed: Rust over adapton_rs. Hover a point for its numbers.")
    return f'<figure id="figure-{num}"><svg class="viz" viewBox="0 0 960 {top + 440}" width="100%" role="img" aria-label="Crossover against elements held, both languages">{k_svg}{svg}</svg><figcaption>{E(cap)}</figcaption></figure>'

# ---- Figure 4: the graph's cost over the same program without it, against the work per node (the minimum element)
def fig_min(num):
    ser = []
    for lang in LANGS:
        pts, notes = [], {}
        for k in (4, 6, 8, 10, 12):
            c = DATA[lang]["M"].get(k)
            if not c: continue
            y = c["build"] / c["ptmin"]
            pts.append((k, y)); notes[k] = f"K = {k}, {c['chunks']:,} leaves: first run with a DCG {ms(c['build'])} against {ms(c['ptmin'])} without, {ratio(y)}"
        ser.append({"name": f"{LNAME[lang]}: the minimum element’s first run with a DCG ÷ the plain tree reduction", "color": COL[(lang, 8)], "dash": lang == "rust", "pts": pts, "label": LNAME[lang], "notes": notes})
    k_svg, kh = key([(s["color"], s["dash"], s["name"]) for s in ser], x=80, y=14, width=800)
    top = 14 + kh + 40
    svg = panel(80, top, 700, 360, "The graph’s cost over the same program, by chunk level (log)", ser, [4, 6, 8, 10, 12], lambda y, f=False: ratio(y), ylog=True, ylab="first run ÷ plain", xlog=False, xlab="chunk level K")
    cap = (f"Figure {num}. The minimum element by reduceUp: the first run with a DCG over the same program without a graph (report 92’s plain tree reduction), by chunk level, in each language. "
           "Here the shapes part: a node’s work is a scan of its chunk, and the graph’s fixed cost per node weighs more where that work is a few compiled instructions.")
    return f'<figure id="figure-{num}"><svg class="viz" viewBox="0 0 960 {top + 420}" width="100%" role="img" aria-label="The graph’s cost over the same program, by K">{k_svg}{svg}</svg><figcaption>{E(cap)}</figcaption></figure>'

def tab_within(num):
    body = []
    for k in (8, 12):
        for d in DORDER:
            f, r = C("fumola", k, d), C("rust", k, d)
            if not f or not r: continue
            body.append([f"{k}", f"<b>{DLAB[d]}</b>", f"{f['elems']:,.0f}", f"{f['over']:.2f}", f"{r['over']:.2f}",
                         f"{f['plain'] / f['repair']:.1f}", f"{r['plain'] / r['repair']:.1f}", f"<b>{cr(f['cross'])}</b>", f"<b>{cr(r['cross'])}</b>"])
    return table(["K", "demand", "elements held (both)", "overhead, Fumola", "overhead, Rust", "saving per edit, Fumola", "saving per edit, Rust", "crossover, Fumola", "crossover, Rust"], body,
                 f"Within each language, each against its own plain sort: the first run with a DCG ÷ the plain sort (overhead), the plain sort ÷ a repair (the saving per edit), and the crossover (edits). {N:,} elements, the same input, chunks and trees in both.", num)

def tab_plain(num):
    rows = []
    for name, key_, src in (("the array plain sort", "plain", "C"), ("the tree plain sort (the DCG’s algorithm, no graph), K = 8", "ptsort", "C8"),
                            ("the plain scan for the minimum", "pmin", "C"), ("the plain tree reduction for the minimum, K = 8", "ptmin", "M8")):
        vals = []
        for lang in LANGS:
            if src == "C": xs = [c[key_] for c in DATA[lang]["C"].values() if c]
            elif src == "C8": xs = [c[key_] for (k, _), c in DATA[lang]["C"].items() if c and k == 8]
            else: xs = [DATA[lang]["M"][8][key_]]
            vals.append(st.median(xs))
        rows.append([name, ms(vals[0]), ms(vals[1]), f"<b>{vals[0] / vals[1]:,.0f}×</b>"])
    return table(["the same plain program, from scratch", "Fumola", "Rust", "Fumola ÷ Rust"], rows,
                 f"The plain runs, no graph in either: what running report 92’s programs costs in each language, {N:,} elements, medians over every run of the sweeps. This is the only comparison across the two languages in this report: it measures Fumola’s overall expense as a language, compiled to Wasm beside its interpreter, against native Rust.", num)

def tab_min(num):
    body = []
    for k in (4, 6, 8, 10, 12):
        f, r = DATA["fumola"]["M"].get(k), DATA["rust"]["M"].get(k)
        if not f or not r: continue
        body.append([f"{k}", f"{f['chunks']:,}", ratio(f["build"] / f["ptmin"]), cr(cross(f["build"], f["ptmin"], f["repair"])), ratio(r["build"] / r["ptmin"]), cr(cross(r["build"], r["ptmin"], r["repair"]))])
    return table(["K", "leaves", "Fumola: first run with a DCG ÷ the plain tree reduction", "Fumola: crossover", "Rust: first run with a DCG ÷ the plain tree reduction", "Rust: crossover"], body,
                 "The minimum element by reduceUp, by chunk level, each language against its own plain tree reduction: the first run’s ratio, and the edits until the DCG pays.", num)

def tab_mem(num):
    body = []
    for arm, k, label in (("plain", 8, "array plain sort, again each edit"), ("sort one chunk", 8, "DCG sort, #one, K = 8"), ("sort all", 8, "DCG sort, #all, K = 8"), ("sort all", 12, "DCG sort, #all, K = 12"), ("least", 8, "minimum element by reduceUp, K = 8")):
        g = [mem_growth(lang, arm, k) for lang in LANGS]
        body.append([label] + ["—" if x is None else f"{max(0.0, x):.2f}" for x in g])
    return table(["", "MB an edit, Fumola", "MB an edit, Rust"], body, "Resident memory’s growth over 100 kept removals (after the first run and the first edit), each approach in its own process.", num)

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 093 · Fumola and Rust, incremental computation · 2026-12-12, revised {updated} MST · <span class="wip">work in progress</span> · ^ticket(1031), after <a href="../092/">report 092</a></p>
<h1>{TITLE}</h1>
<h2 id="abstract">Abstract</h2>
{T("abstract")}
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#intro">Introduction</a></li>
<li>2. <a href="#experiments">Experiments</a>
<ol style="list-style: none"><li>2.1 <a href="#setup">Setup: one program, two languages</a></li><li>2.2 <a href="#within">Within each language: the same shape</a></li><li>2.3 <a href="#plain">The plain runs: Fumola’s overall expense</a></li><li>2.4 <a href="#parts">Where the shapes part: the work per node</a></li><li>2.5 <a href="#memory">Memory</a></li><li>2.6 <a href="#n100000">At 100,000 elements, each language tuned</a></li><li>2.7 <a href="#summary">Summary</a></li></ol></li>
<li>3. <a href="#conclusion">Conclusion and next steps</a></li>
<li>Appendix A. <a href="#appendix-a">Measuring both again</a></li>
</ol>
<h2 id="intro">1. Introduction</h2>
{T("intro")}
<figure id="figure-1">{fig_yardsticks()}<figcaption>Figure 1. The yardstick (made-up sizes): within each language, a DCG is measured against the same program run again without it, each language on its own scale.</figcaption></figure>
<h2 id="experiments">2. Experiments</h2>
<h3 id="setup">2.1 Setup: one program, two languages</h3>
{T("setup")}
<h3 id="within">2.2 Within each language: the same shape</h3>
{T("within")}
{fig_cross_shape(2)}
{tab_within(1)}
<h3 id="plain">2.3 The plain runs: Fumola’s overall expense</h3>
{T("plain")}
{tab_plain(2)}
<h3 id="parts">2.4 Where the shapes part: the work per node</h3>
{T("parts")}
{fig_min(3)}
{tab_min(3)}
<h3 id="memory">2.5 Memory</h3>
{T("memory")}
{tab_mem(4)}
<h3 id="n100000">2.6 At 100,000 elements, each language tuned</h3>
{T("n100k")}
{tab_100k(5) if DATA100 else ""}
<h3 id="summary">2.7 Summary</h3>
{T("summary")}
<h2 id="conclusion">3. Conclusion and next steps</h2>
{T("conclusion")}
<h2 id="appendix-a">Appendix A. Measuring both again</h2>
{T("appendix")}
{table(["", "Fumola", "Rust"], [["data", f'<a href="https://github.com/Adapton/fumola/actions/runs/{F_META["run"]}">Adapton/fumola run {F_META["run"]}</a> (report 92)', f'<a href="https://github.com/Adapton/adapton-rs/actions/runs/49025834766">Adapton/adapton-rs run 49025834766</a>'], ["code", f'<a href="https://github.com/Adapton/fumola/commit/{F_META["sha"]}"><code>{F_META["sha"][:10]}</code></a>', f'<a href="https://github.com/Adapton/adapton-rs/commit/{R_META["sha"]}"><code>{R_META["sha"][:10]}</code></a>'], ["machine", "GitHub ubuntu-latest", E(R_META.get("machine", ""))]], "Where the numbers come from.", 6)}
</main></body>'''

EXTRA = """
  .main-idea { border-left: 4px solid var(--accent, #2563eb); padding: 0.4em 0 0.4em 0.9em; margin: 1.2em 0 0.6em; }
  ul.findings { margin-top: 0.3em; } ul.findings li { margin: 0.25em 0; }
  .tcap { margin: 1.2em 0 0.3em; font-size: 0.92em; }
  svg .small, svg text { font-size: 12px; fill: var(--ink); }
  svg .lbl { font-size: 12.5px; }
  svg .grid { stroke: var(--line); stroke-width: 1; }
  .wrap { overflow-x: auto; max-width: 100%; }
  .bubble { position: fixed; z-index: 50; pointer-events: none; background: var(--paper); color: var(--ink); border: 1px solid var(--line);
            border-radius: 6px; padding: 8px 12px; font: inherit; font-size: 1rem; line-height: 1.45; box-shadow: 0 2px 10px rgba(0,0,0,0.18); }
  .bubble .sw { display: inline-block; width: 0.75em; height: 0.75em; border-radius: 50%; margin-right: 6px; vertical-align: -1px; }
  .bubble .k { color: var(--muted); }
"""
BUBBLE = open(os.path.join(ROOT, "091", "gen091.py")).read()
BUBBLE = BUBBLE[BUBBLE.index('BUBBLE = """') + 12: BUBBLE.index('</script>"""') + 9]
BUBBLE = BUBBLE.replace('b.hidden = false;', 'if (d.n) { var q = document.createElement("div"); q.textContent = d.n; q.style.fontWeight = "600"; b.appendChild(q); } b.hidden = false;', 1)
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))

# the thumbnail: the crossover against elements held, both languages, K = 8
th = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200"><style>.bg{fill:#fff}.t{font:700 15px system-ui,sans-serif;fill:#1f2328}.m{font:10px system-ui,sans-serif;fill:#5b6470}'
      '@media (prefers-color-scheme: dark){.bg{fill:#16181d}.t{fill:#e8e6e3}.m{fill:#a2a9b3}}</style><rect class="bg" width="320" height="200"/>'
      '<text class="t" x="16" y="28">Fumola and Rust, side by side</text><text class="m" x="16" y="44">crossover against demand, each against its own plain sort</text>']
for lang in LANGS:
    pts = [(C(lang, 8, d)["elems"], C(lang, 8, d)["cross"]) for d in DORDER if C(lang, 8, d) and C(lang, 8, d)["cross"] is not None]
    tx = lambda x: 20 + (math.log10(x) - math.log10(200)) / (math.log10(50000) - math.log10(200)) * 280; ty = lambda y: 185 - y / 4 * 125
    th.append(f'<polyline points="{" ".join(f"{tx(x):.0f},{ty(y):.0f}" for x, y in pts)}" fill="none" stroke="{COL[(lang, 8)]}" stroke-width="2.5"{" stroke-dasharray=\"5 3\"" if lang == "rust" else ""}/>')
th.append("</svg>\n")
os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
for n_ in ("thumb.svg", "thumb-light.svg", "thumb-dark.svg"): open(os.path.join(HERE, "img", n_), "w").write("".join(th))
json.dump({"title": TITLE, "blurb": BLURB, "builds": {"fumola": f"Adapton/fumola {F_META['sha'][:10]}, compiled to Wasm (FUMOLA_JIT=1), performance mode, GitHub ubuntu-latest",
                                                       "rust": f"Adapton/adapton-rs {R_META['sha'][:10]}, release build, GitHub ubuntu-latest ({R_META.get('machine', '')})"},
           "measures": {"within": "a language's DCG against its own plain sort", "plain": "the plain runs, the only comparison across languages",
                        "crossover": "edits until first run + repairs < plain per edit"},
           "runs": f"Adapton/fumola run {F_META['run']}; Adapton/adapton-rs run 49025834766",
           "files": ["gen093.py", "data/text.json", "../092/data/report92-k8.jsonl", "../092/data/report92-k12.jsonl", "data/rust-gh/report92-rust/data/report92-k8.jsonl", "data/rust-gh/report92-rust/data/report92-k12.jsonl"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 093/index.html;", updated)
