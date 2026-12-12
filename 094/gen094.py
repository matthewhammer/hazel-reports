#!/usr/bin/env python3
"""^report(94): report 92 for Rust (^ticket(1032)). Matthew, 2026-12-12: "let's create report 94 as the analogue of report 92,
but for Rust rather than Fumola"; "let's go farther for Rust, since it's so much faster --- up to 500k?"; "1M would be ideal!";
"we need to tune each system/language". Report 92's program in Rust over adapton_rs (Adapton/adapton-rs, src/bin/report92.rs),
at 50,000 to 1,000,000 elements, K tuned for Rust at each size, measured only against Rust's own plain runs.

Each size's data is in 094/n<N>/data (the sweep at the tuned levels, runs.json) and 094/n<N>/ksweep (the K sweep). The
figures and tables are report 92's own code (core094.py, made from 092/gen092.py), run once per size."""
import glob, html, json, math, os, re, statistics as st, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "087"))
from _panel import panel, key
CORE = open(os.path.join(HERE, "core094.py")).read()
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
TITLE = "Varying Demand for Incremental Sorting Traces, in Rust: adapton_rs from 50,000 to 1,000,000 Elements"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json"))).get("094", "")
REPO = "https://github.com/Adapton/adapton-rs"

def load(n):
    """report 92's code, pointed at one size's data"""
    g = {"__name__": f"core{n}", "__file__": os.path.join(HERE, "core094.py"), "DATA_HOME": os.path.join(HERE, f"n{n}"), "REPORTS_ROOT": ROOT}
    exec(compile(CORE, "core094.py", "exec"), g)
    return g
SIZES = sorted(int(os.path.basename(d)[1:]) for d in glob.glob(os.path.join(HERE, "n*")) if os.path.exists(os.path.join(d, "data", "runs.json")))
NS = {n: load(n) for n in SIZES}

def rows_of(paths):
    out = []
    for f in paths:
        for l in open(f):
            if l.startswith("{") and '"n"' in l:
                r = json.loads(l)
                if r.get("ok") and not r.get("wrong"): out.append(r)
    return out
def kcell(rows, k, d):
    rs = [r for r in rows if r["K"] == k and r.get("frac") == d]
    if not rs: return None
    c = {"plain": st.median(r["plain"] for r in rs) / 1e3, "build": st.median(r["build"] for r in rs) / 1e3,
         "repair": st.median(st.median(r["stream_us"][1:]) for r in rs) / 1e3, "chunks": rs[0]["chunks"]}
    c["over"] = c["build"] / c["plain"]; c["cross"] = (c["build"] - c["plain"]) / (c["plain"] - c["repair"]) if c["plain"] > c["repair"] else None
    return c
def cr(x): return "never" if x is None else "at once" if x <= 0 else f"{x:.2f}"
def ms(x): return "—" if x is None else (f"{x:,.0f} ms" if x >= 100 else f"{x:.1f} ms" if x >= 1 else f"{x * 1000:.0f} µs")
def table(head, body, label, n):
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {label}</p><div class="wrap"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"]
    for r in body: t.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return "".join(t) + "</table></div>"

KT = {}
for n in SIZES:
    rows = rows_of(sorted(glob.glob(os.path.join(HERE, f"n{n}", "ksweep", "report92-k*.jsonl"))))
    KT[n] = {(k, d): kcell(rows, k, d) for k in sorted({r["K"] for r in rows}) for d in ("one", "all")}

def tab_ktune(n, num):
    cells = KT[n]; ks = sorted({k for k, _ in cells if cells[(k, "all")]})
    chosen = NS[n]["KS"]
    body = []
    for k in ks:
        o, a = cells[(k, "one")], cells[(k, "all")]
        mark = "fastest repair" if k == chosen[0] else "soonest to pay" if k == chosen[-1] else ""
        body.append([f"<b>{k}</b>", f"{o['chunks']:,}", f"{o['over']:.2f}", f"{a['over']:.2f}", ms(o["repair"]), ms(a["repair"]), cr(o["cross"]), cr(a["cross"]), f"<b>{mark}</b>"])
    return table(["K", "chunks", "overhead, #one", "overhead, #all", "repair, #one", "repair, #all", "crossover, #one", "crossover, #all", "chosen"], body,
                 f"Tuning K at {n:,} elements, Rust: each level at the first chunk and the whole output, 3 rounds of 30 removals. Chosen, by report 88’s criteria with the whole output demanded: the fastest repair and the soonest crossover.", num)

# ---- the scaling figure: at each size's fastest-repairing level, a repair (first chunk, whole output) and the plain sort (log-log)
def fig_scaling(num):
    ser = []
    for d, col, nm in (("one", "#93c5fd", "#one"), ("all", "#1d4ed8", "#all")):
        pts, notes = [], {}
        for n in SIZES:
            g = NS[n]; k = g["KS"][0]; c = g["C"].get((k, d))
            if c: pts.append((n, c["repair"])); notes[n] = f"{n:,} elements, K = {k}: a repair {ms(c['repair'])}, the plain sort {ms(c['plain'])}, crossover {cr(c['cross'])} edits"
        ser.append({"name": f"a repair, demand {nm}, at the size’s fastest-repairing K", "color": col, "pts": pts, "label": nm, "notes": notes})
    pp = [(n, st.median(c["plain"] for c in NS[n]["C"].values() if c)) for n in SIZES]
    ser.append({"name": "the plain sort again, from scratch", "color": "#c2410c", "dash": True, "pts": pp, "label": "plain sort"})
    k_svg, kh = key([(s["color"], s.get("dash", False), s["name"]) for s in ser], x=80, y=14, width=800)
    top = 14 + kh + 40
    svg = panel(80, top, 700, 380, "How the costs grow with the input (log–log)", ser, SIZES, lambda y, f=False: ms(y), ylog=True, ylab="time", xlog=True, xlab="elements")
    cap = (f"Figure {num}. A repair (one removal, then the demanded tree forced again) at each size’s fastest-repairing K, for the first chunk and for the whole output, against the plain sort from scratch, "
           "Rust, log–log. Hover a point for its numbers.")
    return f'<figure id="figure-{num}"><svg class="viz" viewBox="0 0 960 {top + 440}" width="100%" role="img" aria-label="Repair and plain sort against size">{k_svg}{svg}</svg><figcaption>{E(cap)}</figcaption></figure>'

def tab_scaling(num):
    body = []
    for n in SIZES:
        g = NS[n]
        for k in g["KS"]:
            o, a = g["C"].get((k, "one")), g["C"].get((k, "all"))
            if not o or not a: continue
            body.append([f"{n:,}", f"{k}", f"{o['chunks']:,}", ms(o["plain"]), f"{o['over']:.2f}", f"{a['over']:.2f}", ms(o["repair"]), ms(a["repair"]), f"<b>{cr(o['cross'])}</b>", f"<b>{cr(a['cross'])}</b>"])
    return table(["elements", "K", "chunks", "plain sort", "overhead, #one", "overhead, #all", "repair, #one", "repair, #all", "crossover, #one", "crossover, #all"], body,
                 "Every size at its two tuned levels, Rust: the first run with a DCG ÷ the plain sort (overhead), a repair, and the crossover against the plain sort, for the first chunk and the whole output.", num)

def mem_growth(g, arm):
    rs = [r for r in g["MEM"] if r["arm"] == arm[0] and r["K"] == arm[1] and r.get("ok")]
    if not rs: return None
    m = min(len(r["edits"]) for r in rs)
    return (st.median(r["edits"][m - 1][2] for r in rs) - st.median(r["edits"][0][2] for r in rs)) / 1024 / (m - 1)
def tab_mem_sizes(num):
    body = []
    for n in SIZES:
        g = NS[n]
        row = [f"{n:,}"]
        for name in ("plain", "sort one chunk", "sort all", "least"):
            a = next((a for a in g["ARMS"] if a[0] == name), None)
            x = mem_growth(g, a) if a else None
            row.append("—" if x is None else f"{max(0.0, x):.3f}")
        body.append(row)
    return table(["elements", "array plain sort", "DCG sort, #one", "DCG sort, #all", "minimum element"], body,
                 "Resident memory’s growth over 100 kept removals, MB an edit, at each size’s fastest-repairing K.", num)


# ---- (^ticket(1034), Astra's 2 x 2) strict or demand-driven, from scratch or incremental, the algorithm and chunks held fixed:
# A the tree plain sort (strict, from scratch), B the lazy plain sort to the demanded prefix (from scratch), C a repair with the
# whole output demanded (incremental, strict), D a repair at the demand (incremental, demand-driven)
def tab_2x2(num):
    body = []
    for n in SIZES:
        g = NS[n]; k = g["KS"][0]; a = g["C"].get((k, "all"))
        for d in ("one", "frac:0.1", "all"):
            c = g["C"].get((k, d))
            if not c or not c.get("plazy") or not a: continue
            body.append([f"{n:,}" if d == "one" else "", f"{k}" if d == "one" else "", f"<b>{g['dlabel'](d)}</b>", f"{c['elems']:,.0f}",
                         ms(c["ptsort"]), ms(a["plazy"]), ms(c["plazy"]), ms(a["repair"]), ms(c["repair"]),
                         f"{a['plazy'] / c['plazy']:.1f}×", f"{c['plazy'] / c['repair']:.1f}×", f"{a['repair'] / c['repair']:.1f}×", f"<b>{cr(c['cross_lazy'])}</b>"])
    return table(["elements", "K", "demand", "elements held", "tree plain sort (values only)", "A: lazy plain sort, whole output", "B: lazy plain sort, this demand", "C: repair, whole output", "D: repair, this demand",
                  "laziness from scratch (A ÷ B)", "reuse at this demand (B ÷ D)", "laziness in repairs (C ÷ D)", "crossover, the DCG against B (edits)"], body,
                 "Astra’s 2 × 2, Rust, at each size’s fastest-repairing K, the algorithm, chunks and representation held fixed. From scratch: A, the lazy plain sort (the DCG’s algorithm with call-by-need cells and no graph) forced to the whole output, which is the strict corner in the same representation; "
                 "B, the same stopped at the demanded prefix. Incremental: C, a repair with the whole output demanded; D, a repair at this demand. The tree plain sort, the same algorithm eagerly over values alone, is beside them for scale: carrying each element’s name, which chunk boundaries need, costs the lazy sort up to twice as much at the whole output. "
                 "The crossover counts the edits until the DCG’s first run plus its repairs at this demand cost less than B each time.", num)
# ---- the prose's numbers
NUM = {}
for n in SIZES:
    g = NS[n]; t = f"n{n // 1000}k"
    NUM[f"{t}_ka"], NUM[f"{t}_kb"] = str(g["KS"][0]), str(g["KS"][-1])
    for which, k in (("a", g["KS"][0]), ("b", g["KS"][-1])):
        for d in ("one", "all"):
            c = g["C"].get((k, d))
            if c:
                p = f"{t}_{which}_{d}"
                NUM[p + "_over"] = f"{c['over']:.2f}"; NUM[p + "_rep"] = ms(c["repair"]); NUM[p + "_cross"] = cr(c["cross"])
    NUM[f"{t}_plain"] = ms(st.median(c["plain"] for c in g["C"].values() if c))
    for k, c in (g.get("MC") or {}).items():
        if c: NUM[f"{t}_min{k}_tree"] = f"{c['build'] / c['ptmin']:.1f}"; NUM[f"{t}_min{k}_xscan"] = cr(c["cross_scan"]); NUM[f"{t}_min{k}_rep"] = ms(c["repair"])
for n in SIZES:
    g = NS[n]; k = g["KS"][0]; t = f"n{n // 1000}k"; a = g["C"].get((k, "all"))
    for d, dn in (("one", "one"), ("frac:0.1", "f1"), ("all", "all")):
        c = g["C"].get((k, d))
        if c and c.get("plazy") and a:
            NUM[f"{t}_z_{dn}_lazy"] = ms(c["plazy"]); NUM[f"{t}_z_{dn}_ab"] = f"{a['plazy'] / c['plazy']:.1f}"; NUM[f"{t}_z_{dn}_bd"] = f"{c['plazy'] / c['repair']:.1f}"
            NUM[f"{t}_z_{dn}_cd"] = f"{a['repair'] / c['repair']:.1f}"; NUM[f"{t}_z_{dn}_x"] = cr(c["cross_lazy"]); NUM[f"{t}_z_{dn}_a"] = ms(c["ptsort"])
TEXT = json.load(open(os.path.join(HERE, "data", "text.json"))) if os.path.exists(os.path.join(HERE, "data", "text.json")) else {}
def T(k):
    v = TEXT.get(k, "<p><b>Being written.</b></p>")
    missing = [m for m in re.findall(r"\{\{(\w+)\}\}", v) if m not in NUM]
    if missing: return f"<p><b>Being measured</b> ({', '.join(missing[:3])}).</p>"
    return re.sub(r"\{\{(\w+)\}\}", lambda m: NUM[m.group(1)], v)

# ---- the page
fig, tab = [2], [1]
def nf():
    fig[0] += 1; return fig[0] - 1
def nt():
    tab[0] += 1; return tab[0] - 1
first = NS[SIZES[0]] if SIZES else None
sections = []
for i, n in enumerate(SIZES):
    g = NS[n]
    part = [f'<h3 id="n{n}">2.{3 + i} {n:,} elements: K = {g["KS"][0]} and K = {g["KS"][-1]}</h3>', T(f"n{n // 1000}k"), tab_ktune(n, nt())]
    for k in g["KS"]:
        f_ = nf(); t_ = nt(); part.append(g["fig_cross"](k, f_, tnum=t_)); part.append(g["tab_k"](k, t_, fnum=f_))
    sections.append("\n".join(part))
S_SCALE = 3 + len(SIZES)
LISTING = open(os.path.join(HERE, "data", "listing.rs")).read() if os.path.exists(os.path.join(HERE, "data", "listing.rs")) else ""
body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 094 · Rust, incremental computation · 2026-12-12, revised {updated} MST · <span class="wip">work in progress</span> · ^ticket(1032), after <a href="../092/">report 092</a> and <a href="../093/">report 093</a></p>
<h1>{TITLE}</h1>
<h2 id="abstract">Abstract</h2>
{T("abstract")}
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#intro">Introduction</a></li>
<li>2. <a href="#experiments">Experiments</a><ol style="list-style: none"><li>2.1 <a href="#setup">Setup</a></li><li>2.2 <a href="#tuning">Tuning K for Rust, at each size</a></li>
{"".join(f'<li>2.{3 + i} <a href="#n{n}">{n:,} elements</a></li>' for i, n in enumerate(SIZES))}
<li>2.{S_SCALE} <a href="#scaling">How it scales</a></li><li>2.{S_SCALE + 1} <a href="#corners">Laziness and reuse, apart: the 2 × 2</a></li><li>2.{S_SCALE + 2} <a href="#least">The minimum element</a></li><li>2.{S_SCALE + 3} <a href="#memory">Memory</a></li><li>2.{S_SCALE + 4} <a href="#summary">Summary</a></li></ol></li>
<li>3. <a href="#conclusion">Conclusion and next steps</a></li>
<li>Appendix A. <a href="#appendix-a">Measuring it again</a></li>
</ol>
<h2 id="intro">1. Introduction</h2>
{T("intro")}
<h2 id="experiments">2. Experiments</h2>
<h3 id="setup">2.1 Setup</h3>
{T("setup")}
<figure id="figure-1">{first["fig_demand"]() if first else ""}<figcaption>Figure 1. The algorithm, drawn (made-up sizes), as in report 92: the merge sort’s output is a lazy stream of sorted chunks; the demand is a level tree built over that stream, up to the demand’s level, so the merges below make only the chunks the prefix needs. The tree is one named thunk: the first run with a DCG ends at it forced, and so does every repair.</figcaption></figure>
<pre class="code" data-lang="rust">{E(LISTING)}</pre>
<h3 id="tuning">2.2 Tuning K for Rust, at each size</h3>
{T("tuning")}
{"".join(sections)}
<h3 id="scaling">2.{S_SCALE} How it scales</h3>
{T("scaling")}
{fig_scaling(nf()) if SIZES else ""}
{tab_scaling(nt()) if SIZES else ""}
<h3 id="corners">2.{S_SCALE + 1} Laziness and reuse, apart: the 2 × 2</h3>
{T("corners")}
{tab_2x2(nt()) if SIZES else ""}
<h3 id="least">2.{S_SCALE + 2} The minimum element, at {SIZES[0] if SIZES else 0:,} elements</h3>
{T("least")}
{first["fig_min"](nf()) if first else ""}
{first["tab_min"](nt()) if first else ""}
<h3 id="memory">2.{S_SCALE + 3} Memory over a series of kept edits</h3>
{T("memory")}
{first["fig_mem"](nf()) if first else ""}
{tab_mem_sizes(nt()) if SIZES else ""}
<h3 id="summary">2.{S_SCALE + 4} Summary</h3>
{T("summary")}
<h2 id="conclusion">3. Conclusion and next steps</h2>
{T("conclusion")}
<h2 id="appendix-a">Appendix A. Measuring it again</h2>
{T("appendix")}
{table(["elements", "data", "code"], [[f"{n:,}", f'<a href="{REPO}/actions/runs/{NS[n]["RUN"]}">Adapton/adapton-rs run {NS[n]["RUN"]}</a>', f'<a href="{REPO}/commit/{NS[n]["SHA"]}"><code>{NS[n]["SHA"][:10]}</code></a>'] for n in SIZES], "Where the numbers come from: each size’s sweep at its tuned levels, on GitHub’s ubuntu-latest runners.", nt())}
</main></body>'''


# (Matthew, 2026-12-12: "https://matthewhammer.org/hazel/reports/094/code.html#sort doesn't show the plain array sort ... make
# that link easy to find in report 94 each time it's mentioned") every mention of a baseline in the prose, captions and tables
# links to its code; not inside figures, code, links or the head
BASES = [(r"lazy plain sort", "lazy-plain-sort"), (r"tree plain sort", "tree-plain-sort"), (r"array plain sort", "plain-sort"),
         (r"plain tree reduction", "plain-min"), (r"plain scan", "plain-min"), (r"plain sort", "plain-sort")]
BASE_RE = re.compile("|".join(f"(?P<b{i}>{p})" for i, (p, _) in enumerate(BASES)))
def link_bases(h):
    out, depth_a = [], 0
    for part in re.split(r"(<svg.*?</svg>|<script.*?</script>|<pre.*?</pre>|<[^>]+>)", h, flags=re.S):
        if part.startswith("<"):
            if re.match(r"<a[\s>]", part): depth_a += 1
            elif part.startswith("</a"): depth_a -= 1
            out.append(part); continue
        if depth_a: out.append(part); continue
        out.append(BASE_RE.sub(lambda m: f'<a class="base" href="code.html#{BASES[int(m.lastgroup[1:])][1]}">{m.group(0)}</a>', part))
    return "".join(out)
body = link_bases(body)
G92 = open(os.path.join(ROOT, "092", "gen092.py")).read()
EXTRA = G92[G92.index('EXTRA = """') + 11: G92.index('"""', G92.index('EXTRA = """') + 11)]
BUBBLE = open(os.path.join(ROOT, "091", "gen091.py")).read()
BUBBLE = BUBBLE[BUBBLE.index('BUBBLE = """') + 12: BUBBLE.index('</script>"""') + 9]
BUBBLE = BUBBLE.replace('b.hidden = false;', 'if (d.n) { var q = document.createElement("div"); q.textContent = d.n; q.style.fontWeight = "600"; b.appendChild(q); } b.hidden = false;', 1)
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))

th = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200"><style>.bg{fill:#fff}.t{font:700 15px system-ui,sans-serif;fill:#1f2328}.m{font:10px system-ui,sans-serif;fill:#5b6470}'
      '@media (prefers-color-scheme: dark){.bg{fill:#16181d}.t{fill:#e8e6e3}.m{fill:#a2a9b3}}</style><rect class="bg" width="320" height="200"/>'
      '<text class="t" x="16" y="28">Varying demand, in Rust</text><text class="m" x="16" y="44">a repair against a sort, 50,000 to 1,000,000 elements</text>']
if len(SIZES) > 1:
    allv = [v for n in SIZES for v in (NS[n]["C"][(NS[n]["KS"][0], "all")]["repair"], st.median(c["plain"] for c in NS[n]["C"].values() if c))]
    lo, hi = math.log10(min(allv)), math.log10(max(allv))
    tx = lambda n: 30 + (math.log10(n) - math.log10(SIZES[0])) / (math.log10(SIZES[-1]) - math.log10(SIZES[0])) * 270
    ty = lambda v: 185 - (math.log10(v) - lo) / max(1e-9, hi - lo) * 125
    rp = " ".join(f"{tx(n):.0f},{ty(NS[n]['C'][(NS[n]['KS'][0], 'all')]['repair']):.0f}" for n in SIZES)
    pp = " ".join(f"{tx(n):.0f},{ty(st.median(c['plain'] for c in NS[n]['C'].values() if c)):.0f}" for n in SIZES)
    th.append(f'<polyline points="{pp}" fill="none" stroke="#c2410c" stroke-width="2.5" stroke-dasharray="5 3"/><polyline points="{rp}" fill="none" stroke="#1d4ed8" stroke-width="2.5"/>')
th.append("</svg>\n")
os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
for n_ in ("thumb.svg", "thumb-light.svg", "thumb-dark.svg"): open(os.path.join(HERE, "img", n_), "w").write("".join(th))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
json.dump({"title": TITLE, "blurb": BLURB, "builds": {"rust": "Adapton/adapton-rs, release build, GitHub ubuntu-latest"},
           "measures": {"first run": "the chunked sort with a DCG, ending at the demanded tree forced", "repair": "one removal, then the demanded tree forced again",
                        "plain": "the same merge sort in Rust from scratch", "crossover": "edits until first run + repairs < plain per edit"},
           "runs": "; ".join(f"{n}: Adapton/adapton-rs run {NS[n]['RUN']}" for n in SIZES), "files": ["gen094.py", "core094.py", "data/text.json"] + [f"n{n}/data" for n in SIZES]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 094/index.html;", updated, "sizes", SIZES)
