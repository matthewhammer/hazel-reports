#!/usr/bin/env python3
"""^report(92): Varying Demand for Incremental Sorting Traces. Matthew, 2026-12-12 (^ticket(1017)): repeat the Fumola sort
experiments at about 50k elements, the demand varying; against array plain sort from scratch on the same size, no Rust;
the best two K, each held fixed, one crossover plot per K with a line per demand size. The demand's origin is a level
tree built from the lazy sorted output up to the demand size, and the harness re-demands that tree (a named thunk), never
walking the stream itself. Tech-report structure (his rule, same day): abstract, introduction, experiments (setup, two
result sets, summary), conclusion. Reads data/report92-k*.jsonl (Adapton/fumola demand-sweep.yml); writes 092/index.html."""
import glob, html, json, math, os, statistics as st, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "087"))
from _panel import panel, key
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
TITLE = "Varying Demand for Incremental Sorting Traces"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json"))).get("092", "")
META = json.load(open(os.path.join(HERE, "data", "runs.json")))
FUM = "https://github.com/Adapton/fumola"
RUN = META["run"]; SHA = META["sha"]

# ---- the data: one JSON line per program run (a K, a demand, a round); medians over rounds
# (12-12, Matthew: "what if we use a symbolic encoding of the demand?", "do this level-based stopping approach") a run's
# demand is an M.Demand named by cmp-sweep.py's FRAC (one, frac:F, count:N, all); earlier runs carried an element count d
DORDER = ["one", "frac:0.02", "frac:0.1", "frac:0.25", "frac:0.5", "all"]
def dkey(r): return r.get("frac") or r.get("demand")
def dsort(d): return (DORDER.index(d), 0) if d in DORDER else (len(DORDER), float(d.split(":")[1]) if isinstance(d, str) else d)
rows = []
for f in sorted(glob.glob(os.path.join(HERE, "data", "report92-k*.jsonl"))):
    for l in open(f):
        if l.startswith("{") and '"n"' in l:
            r = json.loads(l)
            if r.get("ok") and not r.get("wrong"): rows.append(r)
bad = []
for f in sorted(glob.glob(os.path.join(HERE, "data", "report92-k*.jsonl"))):
    for l in open(f):
        if l.startswith("{") and '"n"' in l:
            r = json.loads(l)
            if not r.get("ok") or r.get("wrong"): bad.append((r["K"], dkey(r), r.get("round"), r.get("err", "")[-200:]))
KS = sorted({r["K"] for r in rows})
N = rows[0]["n"] if rows else 50000

def cell(k, d, rows_=None):
    rs = [r for r in (rows if rows_ is None else rows_) if r["K"] == k and dkey(r) == d]
    if not rs: return None
    rep = [st.median(r["stream_us"][1:]) for r in rs]
    c = {"rounds": len(rs), "plain": st.median(r["plain"] for r in rs) / 1e3, "build": st.median(r["build"] for r in rs) / 1e3,
         "repair": st.median(rep) / 1e3, "root": st.median(r["stream_us"][0] for r in rs) / 1e3,
         "p90": st.median(sorted(r["stream_us"][1:])[int(0.9 * (len(r["stream_us"]) - 1))] for r in rs) / 1e3,
         "evals": st.median(st.median(x[0] + x[1] for x in r["counts"][1:]) for r in rs),
         "merged": st.median(st.median(x[3] for x in r["counts"][1:]) for r in rs),
         "nodes": st.median(r["nodes"] for r in rs), "chunks": rs[0]["chunks"], "edits": len(rs[0]["stream_us"]) - 1,
         "level": rs[0].get("dlevel"), "elems": st.median(r["delems"] for r in rs) if all("delems" in r for r in rs) else None}
    c["over"] = c["build"] / c["plain"]
    # (Matthew, 2026-12-12) the eager array plain sort over the input's level tree, same chunks, same K, no thunks, where measured
    pt = [r["ptsort"] for r in rs if "ptsort" in r]
    c["ptsort"] = st.median(pt) / 1e3 if pt else None
    c["cross_tree"] = ((c["build"] - c["ptsort"]) / (c["ptsort"] - c["repair"]) if c["ptsort"] > c["repair"] else None) if c["ptsort"] else None
    c["cross"] = (c["build"] - c["plain"]) / (c["plain"] - c["repair"]) if c["plain"] > c["repair"] else None
    # (^ticket(1034)) the lazy plain sort to the same demanded prefix, from scratch, where measured
    pl = [r["plazy"] for r in rs if "plazy" in r]
    c["plazy"] = st.median(pl) / 1e3 if pl else None
    c["cross_lazy"] = ((c["build"] - c["plazy"]) / (c["plazy"] - c["repair"]) if c["plazy"] > c["repair"] else None) if c["plazy"] else None
    return c
DS = sorted({dkey(r) for r in rows if dkey(r) is not None}, key=dsort)
# ---- (Matthew, 2026-12-12: "let's go to 100k instead of 50k"; "let's extend each report (92 and 93) rather than overwrite them";
# "we need to tune each system/language") 100,000 elements: data/n100000/ (the K sweep in ksweep/, then the sweeps at the tuned K)
D100 = os.path.join(HERE, "data", "n100000")
def _rows(paths):
    out = []
    for f in paths:
        for l in open(f):
            if l.startswith("{") and '"n"' in l:
                r = json.loads(l)
                if r.get("ok") and not r.get("wrong"): out.append(r)
    return out
ROWS_K = _rows(sorted(glob.glob(os.path.join(D100, "ksweep", "report92-k*.jsonl"))))
ROWS100 = _rows(sorted(glob.glob(os.path.join(D100, "report92-k*.jsonl"))))
KS100 = sorted({r["K"] for r in ROWS100})
C100 = {(k, d): cell(k, d, ROWS100) for k in KS100 for d in DS}
RUN100 = json.load(open(os.path.join(D100, "runs.json"))).get("run", "") if os.path.exists(os.path.join(D100, "runs.json")) else ""
MROWS100 = _rows([os.path.join(D100, "report92-min.jsonl")]) if os.path.exists(os.path.join(D100, "report92-min.jsonl")) else []
def tab_ktune(num):
    """the K sweep at 100,000: for each K, the first run's overhead, a repair, and the crossover, at #one and #all"""
    body, best = [], {}
    cells = {}
    for k in sorted({r["K"] for r in ROWS_K}):
        for d in ("one", "all"):
            cells[(k, d)] = cell(k, d, ROWS_K)
    ks = sorted({k for k, _ in cells})
    fast = min(ks, key=lambda k: cells[(k, "all")]["repair"]) if ks else None
    soon = min(ks, key=lambda k: cells[(k, "all")]["cross"] if cells[(k, "all")]["cross"] is not None else 1e9) if ks else None
    for k in ks:
        o, a = cells[(k, "one")], cells[(k, "all")]
        mark = " ".join(x for x, y in (("fastest repair", k == fast), ("soonest to pay", k == soon)) if y)
        body.append([f"<b>{k}</b>", f"{o['chunks']:,}", f"{o['over']:.2f}", f"{a['over']:.2f}", ms(o["repair"]), ms(a["repair"]), cr(o["cross"]), cr(a["cross"]), f"<b>{mark}</b>" if mark else ""])
    return table(["K", "chunks", "overhead, #one", "overhead, #all", "repair, #one", "repair, #all", "crossover, #one", "crossover, #all", "chosen"], body,
                 "Tuning K at 100,000 elements, compiled: each level at the first chunk and the whole output, 3 rounds of 30 removals each. "
                 "The two chosen, by report 88’s criteria with the whole output demanded: the fastest repair, and the soonest crossover.", num)

# ---- (^ticket(1034), Astra's 2 x 2) separate runs with the lazy plain sort, in data/lazy/n<N>: strict or demand-driven, from
# scratch or incremental, the algorithm, chunks and representation held fixed
LAZY = {}
for _d in sorted(glob.glob(os.path.join(HERE, "data", "lazy", "n*"))):
    _rs = _rows(sorted(glob.glob(os.path.join(_d, "report92-k*.jsonl"))))
    if _rs and any("plazy" in r for r in _rs):
        _n = _rs[0]["n"]; _ks = sorted({r["K"] for r in _rs})
        LAZY[_n] = {"KS": _ks, "C": {(k, d): cell(k, d, _rs) for k in _ks for d in ("one", "frac:0.1", "all")},
                    "run": json.load(open(os.path.join(_d, "runs.json")))["run"] if os.path.exists(os.path.join(_d, "runs.json")) else ""}
def tab_2x2(num):
    body = []
    for n, g in sorted(LAZY.items()):
        for k in g["KS"]:
            a = g["C"].get((k, "all"))
            for d in ("one", "frac:0.1", "all"):
                c = g["C"].get((k, d))
                if not c or not c.get("plazy") or not a or not a.get("plazy"): continue
                body.append([f"{n:,}" if d == "one" else "", f"{k}" if d == "one" else "", f"<b>{dlabel(d)}</b>", f"{c['elems']:,.0f}",
                             ms(c["ptsort"]), ms(a["plazy"]), ms(c["plazy"]), ms(a["repair"]), ms(c["repair"]),
                             f"{a['plazy'] / c['plazy']:.1f}×", f"{c['plazy'] / c['repair']:.1f}×", f"{a['repair'] / c['repair']:.1f}×", f"<b>{cr(c['cross_lazy'])}</b>"])
    return table(["elements", "K", "demand", "elements held", "tree plain sort (values only)", "A: lazy plain sort, whole output", "B: lazy plain sort, this demand", "C: repair, whole output", "D: repair, this demand",
                  "laziness from scratch (A ÷ B)", "reuse at this demand (B ÷ D)", "laziness in repairs (C ÷ D)", "crossover, the DCG against B (edits)"], body,
                 "Astra’s 2 × 2, Fumola, compiled, the algorithm, chunks and representation held fixed. From scratch: A, the lazy plain sort (the DCG’s algorithm with closures for each merge’s rest, no thunks, no cells) forced to the whole output, the strict corner in the same representation; "
                 "B, the same stopped at the demanded prefix. Incremental: C, a repair with the whole output demanded; D, a repair at this demand. The tree plain sort, eager over values alone, is beside them for scale. "
                 "The crossover counts the edits until the DCG’s first run plus its repairs at this demand cost less than B each time. Separate runs from sections 2.3 and 2.8: "
                 + ", ".join(f"{n:,} elements, Adapton/fumola run {g['run']}" for n, g in sorted(LAZY.items())) + ".", num)
C = {(k, d): cell(k, d) for k in KS for d in DS}
WHY = {8: "the fastest repair", 12: "the soonest crossover"}
R88 = {8: "86 ms per repair, crossover after 3.10 edits", 12: "298 ms per repair, crossover after 2.57 edits"}

# (Matthew, 2026-12-12: "for each DCG plot point for space or time, please give 'overhead' or 'savings' ratio" in its bubble; "never
# show a number below one for overhead or savings --- just invert the ratio and flip the term")
def versus(dcg, plain, what="plain"):
    if not plain or dcg is None: return None
    r = dcg / plain
    return f"overhead {r:.2f}× {what}" if r >= 1 else f"savings {1 / r:.2f}× {what}"
def over(e): return "the first run alone" if e == 0 else f"in total over the {e} edit" + ("" if e == 1 else "s")
def ms(x): return "—" if x is None else (f"{x:,.0f} ms" if x >= 100 else f"{x:.1f} ms" if x >= 1 else f"{x * 1000:.0f} µs")
def secs(y, full=False): return f"{y / 1000:.1f} s" if y >= 1000 or full else f"{y:,.0f} ms"
def cr(x): return "never" if x is None else "at once" if x <= 0 else f"{x:.2f}"
def dlabel(d):
    if isinstance(d, str):
        return {"one": "#one", "all": "#all"}.get(d) or ("#fraction " + d.split(":")[1] if d.startswith("frac:") else "#count " + d.split(":")[1])
    return "all" if d >= N else f"{d:,}"
RAMP = ["#bcd4f6", "#8db5ee", "#5f95e3", "#3874d6", "#1f55b8", "#173a80"]   # (sequential: a darker line demands more)
PLAIN = "#c2410c"
def dcolor(d): return RAMP[min(len(RAMP) - 1, DS.index(d) * len(RAMP) // max(1, len(DS)))] if d in DS else RAMP[-1]

def table(head, body, label, n):
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {label}</p><div class="wrap"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"]
    for r in body: t.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return "".join(t) + "</table></div>"

# ---- Figure 1: the algorithm, drawn (made-up sizes): merges below make chunks lazily; the demand's tree takes cells until d
def fig_demand():
    W = 900
    o = [f'<svg class="ill" viewBox="0 0 {W} 300" role="img" aria-label="The prefix tree demands the sorted stream up to the demand’s level">']
    chunks = [(60, "#e0e7ff"), (52, "#e0e7ff"), (66, "#e0e7ff"), (58, "#e0e7ff"), (62, "#f3f4f6"), (55, "#f3f4f6"), (60, "#f3f4f6"), (58, "#f3f4f6")]
    x = 40; y = 200; cut = 3
    for i, (w, _) in enumerate(chunks):
        made = i < cut + 1
        fill = "color-mix(in srgb, #2563eb 20%, var(--paper))" if made else "var(--paper)"
        dash = "" if made else ' stroke-dasharray="4 3"'
        o.append(f'<rect x="{x}" y="{y}" width="{w * 1.4:.0f}" height="34" rx="4" fill="{fill}" stroke="var(--ink)" stroke-opacity="0.5"{dash}/>')
        o.append(f'<text class="small" x="{x + w * 0.7:.0f}" y="{y + 21}" text-anchor="middle">{"chunk " + str(i + 1) if made else "not made"}</text>')
        if i < len(chunks) - 1:
            o.append(f'<text class="small" x="{x + w * 1.4 + 6:.0f}" y="{y + 21}">{"→" if made else "⋯"}</text>')
        x += w * 1.4 + 22
    o.append(f'<text class="small" x="40" y="{y + 56}">the sorted stream: each cell a chunk of about 2^K elements and one thunk for the rest; a cell is made only when something forces the thunk before it</text>')
    # the demand line
    xd = 40 + sum(w * 1.4 + 22 for w, _ in chunks[:cut + 1]) - 30
    o.append(f'<line x1="{xd}" y1="40" x2="{xd}" y2="{y + 40}" stroke="{PLAIN}" stroke-width="2" stroke-dasharray="6 4"/>'
             f'<text class="small" x="{xd + 6}" y="52" fill="{PLAIN}">the demand’s level reached: the tree stops forcing</text>')
    # the prefix tree above chunks 1-4
    xs = []; x = 40
    for w, _ in chunks[:cut + 1]: xs.append(x + w * 0.7); x += w * 1.4 + 22
    a, b = (xs[0] + xs[1]) / 2, (xs[2] + xs[3]) / 2
    root = (a + b) / 2
    for (px, py, cx, cy) in [(a, 130, xs[0], y), (a, 130, xs[1], y), (b, 130, xs[2], y), (b, 130, xs[3], y), (root, 80, a, 130), (root, 80, b, 130)]:
        o.append(f'<line x1="{px:.0f}" y1="{py}" x2="{cx:.0f}" y2="{cy}" stroke="var(--ink)" stroke-opacity="0.45"/>')
    for (px, py, t) in [(a, 130, "node"), (b, 130, "node"), (root, 80, "OutTree")]:
        o.append(f'<circle cx="{px:.0f}" cy="{py}" r="{16 if t == "OutTree" else 9}" fill="color-mix(in srgb, #7c3aed 25%, var(--paper))" stroke="#7c3aed"/>')
    o.append(f'<text class="small" x="{root + 22:.0f}" y="84">the demand’s origin: one named thunk; after each edit the harness forces it again</text>'
             f'<text class="small" x="{root + 22:.0f}" y="102">(each node a named thunk too, so a clean node is reused and only a changed path runs)</text>')
    o.append("</svg>")
    return o and "".join(o)

# ---- Figure 1b (section 2.2): where a demanded prefix stops, counted against by level (made-up levels and sizes)
def fig_stop():
    W, x0, cw, gap = 900, 60, 54, 12
    levels = [8, 8, 9, 8, 10, 8, 9, 8, 8, 11, 8, 9]
    sizes = [5, 4, 6, 5, 4, 6, 5, 5, 4, 6, 5, 4]
    o = [f'<svg class="ill" viewBox="0 0 {W} 470" role="img" aria-label="A demanded prefix stopped by a count of elements, against one stopped at a level boundary">']
    xs = [x0 + i * (cw + gap) for i in range(len(levels))]
    # (a) the count: remaining elements handed to each step, before and after removing one element from chunk 2
    o.append('<text class="lbl" x="20" y="24" font-weight="600">(a) The challenge: a count carried from step to step</text>')
    need = 40; before, after = [], []
    r = need
    for sz in sizes: before.append(r); r = max(0, r - sz)
    r = need
    for i, sz in enumerate(sizes): after.append(r); r = max(0, r - (sz - 1 if i == 1 else sz))
    for i, x in enumerate(xs):
        changed = i == 1
        o.append(f'<rect x="{x}" y="60" width="{cw}" height="30" rx="4" fill="color-mix(in srgb, #2563eb {35 if changed else 14}%, var(--paper))" stroke="var(--ink)" stroke-opacity="0.45"/>')
        o.append(f'<text class="small" x="{x + cw / 2}" y="80" text-anchor="middle">{sizes[i] - (1 if changed else 0)} el.</text>')
        miss = before[i] != after[i]
        o.append(f'<text class="small" x="{x + cw / 2}" y="112" text-anchor="middle">{before[i]}</text>')
        o.append(f'<text class="small" x="{x + cw / 2}" y="130" text-anchor="middle" fill="{"#b91c1c" if miss else "var(--ink)"}" font-weight="{600 if miss else 400}">{after[i]}</text>')
    o.append(f'<text class="small" x="20" y="112" text-anchor="start">before</text><text class="small" x="20" y="130">after</text>')
    o.append(f'<text class="small" x="{x0}" y="50">a demand of 40 elements: each step is handed the elements still needed; one element removed from chunk 2</text>')
    o.append(f'<text class="small" x="{x0}" y="154" fill="#b91c1c">every step after chunk 2 is handed a different number: its memo key changes, it runs again, and so does everything it calls</text>')
    # (b) the level: bars of symbol levels, bounds at L = 9 and L = 10
    top = 200
    o.append(f'<text class="lbl" x="20" y="{top}" font-weight="600">(b) The solution: stop at a level boundary</text>')
    base = top + 210; unit = 34
    def ly(l): return base - (l - 7) * unit
    for L, col, lab in [(9, "#2563eb", "L = 9"), (10, "#7c3aed", "L = 10")]:
        stop = next(i for i, l in enumerate(levels) if i > 0 and l > L)
        xe = xs[stop] - gap / 2
        o.append(f'<rect x="{x0 - 6}" y="{ly(L) - 2}" width="{xe - x0 + 6}" height="{base - ly(L) + 34}" rx="6" fill="{col}" fill-opacity="0.07" stroke="{col}" stroke-opacity="0.6"/>')
        o.append(f'<line x1="{x0 - 6}" y1="{ly(L)}" x2="{xs[-1] + cw}" y2="{ly(L)}" stroke="{col}" stroke-dasharray="5 4"/>')
        o.append(f'<text class="small" x="{xs[-1] + cw + 6}" y="{ly(L) + 4}" fill="{col}">{lab}</text>')
    for i, x in enumerate(xs):
        l = levels[i]
        o.append(f'<rect x="{x + cw / 2 - 7}" y="{ly(l)}" width="14" height="{base - ly(l)}" fill="var(--ink)" fill-opacity="0.28"/>')
        o.append(f'<text class="small" x="{x + cw / 2}" y="{ly(l) - 5}" text-anchor="middle">{l}</text>')
        o.append(f'<rect x="{x}" y="{base}" width="{cw}" height="26" rx="4" fill="var(--paper)" stroke="var(--ink)" stroke-opacity="0.45"/>')
        o.append(f'<text class="small" x="{x + cw / 2}" y="{base + 17}" text-anchor="middle">chunk {i + 1}</text>')
    o.append(f'<text class="small" x="{x0}" y="{base + 50}">each bar a chunk’s symbol level (chunk symbols start at K = 8; each level up is half as likely). A prefix at level L ends before the first chunk above L:</text>')
    o.append(f'<text class="small" x="{x0}" y="{base + 68}">nothing is counted, so removing an element changes only its own chunk’s step; and the prefix at L = 10 holds the one at L = 9, reusing its steps.</text>')
    o.append("</svg>")
    return "".join(o)

# ---- Figures 2 and 3: total time against edits, K fixed, a line per demand size and plain Fumola from scratch
def fig_cross(k, num, cells=None, n=None, run=None, why=None, tnum=None):
    C_ = C if cells is None else cells; N_ = N if n is None else n; RUN_ = RUN if run is None else run
    cs = {d: C_[(k, d)] for d in DS if C_.get((k, d))}
    if not cs: return f"<p><b>K = {k}: no data yet.</b></p>"
    finite = [c["cross"] for c in cs.values() if c["cross"] is not None]
    span = int(min(40, max(8, math.ceil(1.6 * max(finite)) if finite else 20)))
    step = max(1, span // 10); xs = list(range(0, span + 1, step))
    plain = st.median(c["plain"] for c in cs.values())
    ser = [{"name": "array plain sort, again each edit", "color": PLAIN, "dash": True, "pts": [(e, (e + 1) * plain) for e in xs], "label": "array plain sort"}]
    pts_k = [c["ptsort"] for c in cs.values() if c.get("ptsort")]
    tsort = st.median(pts_k) if pts_k else None
    if tsort: ser.append({"name": f"tree plain sort (eager, no thunks), K = {k}, again each edit", "color": "#a16207", "dash": True, "pts": [(e, (e + 1) * tsort) for e in xs], "label": "tree plain sort"})
    for d, c in cs.items():
        ser.append({"name": f"DCG, demand {dlabel(d)}", "color": dcolor(d), "pts": [(e, c["build"] + e * c["repair"]) for e in xs], "label": dlabel(d),
                    "notes": {e: versus(c["build"] + e * c["repair"], (e + 1) * plain, "the array plain sort") + ("; " + versus(c["build"] + e * c["repair"], (e + 1) * tsort, "the tree plain sort") if tsort else "") + ", " + over(e) for e in xs}})
    k_svg, kh = key([(PLAIN, True, "array plain sort, from scratch after each edit")] + [(dcolor(d), False, f"DCG, demand {dlabel(d)}") for d in cs], x=80, y=14, width=800)
    top = 14 + kh + 40
    svg = panel(80, top, 700, 400, f"K = {k}, {N_:,} elements", ser, xs, secs, ylog=False, ylab="total time", xlog=False, xlab="edits (removals)")
    cap = (f"Figure {num}. K = {k} ({why or WHY.get(k, '') + ' in report 88 at this size'}): total time against edits, {N_:,} elements, compiled. "
           f"The dashed line sorts again from scratch after every edit (its whole sort, {secs(plain)}, per edit); each solid line is the DCG "
           "at one demand size: its first run with a DCG, then one repair per edit, each ending at the demanded tree forced again. Where a solid line "
           "crosses the dashed one is that demand's crossover (table " + str(tnum or num) + "). A darker line demands more. Hover a point for its numbers. "
           f"Data: Adapton/fumola run {RUN_}, medians of {cs[next(iter(cs))]['rounds']} rounds.")
    return (f'<figure id="figure-{num}"><svg class="viz" viewBox="0 0 960 {top + 460}" width="100%" role="img" aria-label="Total time against edits at K = {k}, a line per demand">'
            f'{k_svg}{svg}</svg><figcaption>{E(cap)}</figcaption></figure>')

def tab_k(k, num, cells=None, n=None, fnum=None):
    C_ = C if cells is None else cells; N_ = N if n is None else n
    body = []
    for d in DS:
        c = C_.get((k, d))
        if not c: continue
        lvl = "—" if d in ("one", "all") or c.get("level") is None else str(c["level"])
        body.append([f"<b>{dlabel(d)}</b>", lvl, f"{c['elems']:,.0f}" if c.get("elems") is not None else "—", ms(c["build"]), f"{c['over']:.2f}", ms(c["repair"]), ms(c["p90"]), ms(c["root"]),
                     f"{c['evals']:,.0f}", f"<b>{cr(c['cross'])}</b>", f"<b>{cr(c['cross_tree'])}</b>" if c.get("ptsort") else "—"])
    plain = st.median(C_[(k, d)]["plain"] for d in DS if C_.get((k, d))) if body else 0
    return table(["demand", "level L", "elements held", "first run with a DCG", "overhead (÷ plain)", "repair, median", "repair, 90th pct.", "root removal", "thunk runs per repair (new and again)", "crossover (edits)", "crossover vs tree plain sort"], body,
                 f"K = {k}, {N_:,} elements, compiled; the array plain sort from scratch, the same input: {ms(plain)}. Each demand’s level L (section 2.2; #one is the first chunk, #all has no bound) and the elements its tree held. Overhead is the first run with a DCG "
                 "÷ plain; a repair is one removal plus the demanded tree forced again (the root removal, the first edit of each run, apart); "
                 "the crossover is the edits after which the first run with a DCG + repairs costs less than sorting again each time (figure " + str(fnum or num) + ").", num)

# ---- Figure 4: repair time against demand, both K (log-log), with plain's sort for scale
def fig_repair(num):
    ser = []
    cols = {KS[0]: "#2563eb", KS[-1]: "#7c3aed"} if KS else {}
    for k in KS:
        cs = [(d, C[(k, d)]) for d in DS if C.get((k, d)) and C[(k, d)].get("elems")]
        ser.append({"name": f"repair, K = {k}", "color": cols.get(k, "#2563eb"), "pts": [(c["elems"], c["repair"]) for d, c in cs], "label": f"K = {k}",
                    "notes": {c["elems"]: dlabel(d) + ": " + versus(c["repair"], c["plain"], "one array plain sort") for d, c in cs}})
    if KS:
        p = st.median(C[(k, d)]["plain"] for k in KS for d in DS if C.get((k, d)))
        XS = sorted({x for sr in ser for x, _ in sr["pts"]})
        ser.append({"name": "array plain sort, from scratch", "color": PLAIN, "dash": True, "pts": [(x, p) for x in XS], "label": "array plain sort"})
    if not ser: return ""
    XS = sorted({x for sr in ser for x, _ in sr["pts"]})
    svg = panel(80, 40, 700, 300, "Repair time against demand", ser, XS, lambda y, f=False: ms(y), ylog=True, ylab="median repair", xlog=True, xlab="elements the demanded tree held")
    cap = (f"Figure {num}. The median repair (one removal, then the demanded tree forced again) against how many elements the demanded tree held (each point one demand, #one to #all), both K, "
           f"{N:,} elements, compiled, log–log; the array plain sort from scratch for scale. Hover a point for its numbers.")
    return f'<figure id="figure-{num}"><svg class="viz" viewBox="0 0 960 400" width="100%" role="img" aria-label="Repair time against demand">{svg}</svg><figcaption>{E(cap)}</figcaption></figure>'

# ---- appendix B: the elements each demand's tree held, at this report's sticky level K + 8 (the main sweep) and at
# report 88's K + 3 (data/sticky3/report92-k*.jsonl)
def tab_sizes(label):
    S3 = {}
    for f in glob.glob(os.path.join(HERE, "data", "sticky3", "report92-k*.jsonl")):
        for l in open(f):
            if l.startswith("{") and '"n"' in l:
                r = json.loads(l)
                if r.get("ok") and not r.get("wrong"): S3.setdefault((r["K"], dkey(r)), []).append(r)
    body = []
    for k in KS:
        for d in DS:
            c = C.get((k, d))
            if not c: continue
            r3 = S3.get((k, d), [])
            e3 = st.median(r["delems"] for r in r3) if r3 and all("delems" in r for r in r3) else None
            lv = lambda l: "—" if d in ("one", "all") or l is None else str(l)
            body.append([f"{k}", f"<b>{dlabel(d)}</b>", lv(c.get("level")),
                         f"{e3:,.0f}" if e3 is not None else "being measured", f"{e3 / N * 100:.1f}%" if e3 else "—",
                         f"{c['elems']:,.0f}" if c.get("elems") is not None else "—", f"{c['elems'] / N * 100:.1f}%" if c.get("elems") else "—"])
    return table(["K", "demand", "level L", "elements held, sticky K + 3 (report 88)", "of the output", "elements held, sticky K + 8 (this report)", "of the output"], body,
                 "The elements each demand’s tree held after the first run, " + f"{N:,} elements: at report 88’s sticky level (K + 3) and at this report’s (K + 8). "
                 "#one is the first chunk; #all has no bound.", label)

# ---- (Matthew, 2026-12-12) the minimum element by reduceUp over the same level tree, beside the sort at d = 1: data/report92-min.jsonl
MROWS = []
_mf = os.path.join(HERE, "data", "report92-min.jsonl")
if os.path.exists(_mf):
    for l in open(_mf):
        if l.startswith("{") and '"n"' in l:
            r = json.loads(l)
            if r.get("ok") and not r.get("wrong"): MROWS.append(r)
MKS = sorted({r["K"] for r in MROWS})
def mcell(k, rows_=None):
    rs = [r for r in (MROWS if rows_ is None else rows_) if r["K"] == k]
    if not rs: return None
    c = {"rounds": len(rs), "plain": st.median(r["plain"] for r in rs) / 1e3, "pmin": st.median(r["pmin"] for r in rs) / 1e3,
         "build": st.median(r["build"] for r in rs) / 1e3, "repair": st.median(st.median(r["stream_us"][1:]) for r in rs) / 1e3,
         "root": st.median(r["stream_us"][0] for r in rs) / 1e3, "evals": st.median(st.median(x[0] + x[1] for x in r["counts"][1:]) for r in rs),
         "nodes": st.median(r["nodes"] for r in rs), "chunks": rs[0]["chunks"]}
    c["cross_sort"] = (c["build"] - c["plain"]) / (c["plain"] - c["repair"]) if c["plain"] > c["repair"] else None
    c["cross_scan"] = (c["build"] - c["pmin"]) / (c["pmin"] - c["repair"]) if c["pmin"] > c["repair"] else None
    # (Matthew, 2026-12-12) the plain min by direct recursion over halves, no thunks, where measured
    pt = [r["ptmin"] for r in rs if "ptmin" in r]
    c["ptmin"] = st.median(pt) / 1e3 if pt else None
    c["cross_rec"] = ((c["build"] - c["ptmin"]) / (c["ptmin"] - c["repair"]) if c["ptmin"] > c["repair"] else None) if c["ptmin"] else None
    return c
MC = {k: mcell(k) for k in MKS}
def tab_min(num):
    if not MC: return "<p><b>Being measured.</b></p>"
    body = []
    for k in MKS:
        c = MC[k]; s1 = C.get((k, "one")) or C.get((k, 1))
        body.append([f"<b>{k}</b>", f"{c['chunks']}", ms(c["build"]), ms(c["repair"]), ms(c["root"]), f"{c['evals']:,.0f}", f"<b>{cr(c['cross_scan'])}</b>",
                     f"<b>{cr(c['cross_rec'])}</b>" if c.get("ptmin") else "—",
                     ms(s1["build"]) if s1 else "—", ms(s1["repair"]) if s1 else "—", cr(s1["cross"]) if s1 else "—"])
    pl = st.median(c["plain"] for c in MC.values()); pm = st.median(c["pmin"] for c in MC.values())
    prm = [c["ptmin"] for c in MC.values() if c.get("ptmin")]
    prm_txt = f", and the plain tree reduction, reduceUp with no thunks over the same chunks, at each row’s K (about {ms(st.median(prm))} at K = 8 to 12)" if prm else ""
    return table(["K", "chunks", "first run with a DCG", "repair, median", "root removal", "thunk runs per repair (new and again)", "crossover vs plain scan", "crossover vs plain tree reduction, same K",
                  "sort #one: first run with a DCG", "sort #one: repair", "sort #one: crossover"], body,
                 f"The minimum element by reduceUp over the input’s level tree of chunks, {N:,} elements, compiled, against the plain ways to find the minimum element from scratch on the same input: a plain scan ({ms(pm)}){prm_txt}; and beside it the DCG sort demanding the first chunk (#one), the only demand it answers. "
                 "The last three columns repeat the sort’s numbers at #one (tables 2 and 3), where measured. “never”: a repair costs as much as the baseline itself.", num)
def fig_min(num):
    if not MC: return ""
    k = min(MC, key=lambda k: MC[k]["repair"]); c = MC[k]
    xs = list(range(0, 11)); pl = c["plain"]; pm = c["pmin"]
    ser = [{"name": "plain scan for the minimum element, again each edit", "color": "#6b7280", "dash": True, "pts": [(e, (e + 1) * pm) for e in xs], "label": "plain scan"},
           ] + ([{"name": f"plain tree reduction (reduceUp, no thunks), K = {k}, again each edit", "color": "#a16207", "dash": True, "pts": [(e, (e + 1) * c["ptmin"]) for e in xs], "label": f"plain tree, K = {k}"}] if c.get("ptmin") else []) + [
           {"name": f"DCG minimum element by reduceUp, K = {k}", "color": "#16a34a", "pts": [(e, c["build"] + e * c["repair"]) for e in xs], "label": f"reduceUp, K = {k}",
            "notes": {e: "; ".join(x for x in [versus(c["build"] + e * c["repair"], (e + 1) * pm, "the plain scan"), versus(c["build"] + e * c["repair"], (e + 1) * c["ptmin"], "the plain tree reduction") if c.get("ptmin") else None, versus((c["build"] + e * c["repair"]) / c["plain"], (C[(8, "one")]["build"] + e * C[(8, "one")]["repair"]) / C[(8, "one")]["plain"], "the DCG sort at #one, K = 8 (as ratios to each run's array plain sort)") if C.get((8, "one")) else None] if x) + ", " + over(e) for e in xs}}]
    for kk, col in ((8, RAMP[2]), (12, RAMP[5])):
        s1 = C.get((kk, "one"))
        if s1: ser.append({"name": f"DCG sort, #one, K = {kk}", "color": col, "pts": [(e, s1["build"] + e * s1["repair"]) for e in xs], "label": f"sort #one, K = {kk}",
                           "notes": {e: versus(s1["build"] + e * s1["repair"], (e + 1) * s1["plain"], "the array plain sort, " + over(e)) for e in xs}})
    k_svg, kh = key([(s["color"], s.get("dash", False), s["name"]) for s in ser], x=80, y=14, width=800)
    top = 14 + kh + 40
    svg = panel(80, top, 700, 400, f"The minimum of {N:,} elements (time on a log scale)", ser, xs, secs, ylog=True, ylab="total time", xlog=False, xlab="edits (removals)")
    cap = (f"Figure {num}. Total time against edits for the minimum element, {N:,} elements, compiled: the plain ways to find the minimum element, starting again after every edit (dashed), "
           f"the DCG’s minimum element by reduceUp at its fastest-repairing K ({k}), and the DCG sort demanding the first chunk (#one) at K = 8 and 12, the one demand the minimum element answers. Time on a log scale, so the lines near the bottom stay apart. Hover a point for its numbers.")
    # the second panel: reduceUp at each K against the plain scan alone, over more edits, where its crossover is
    xs2 = list(range(0, 25, 2))
    cols = {4: RAMP[0], 6: RAMP[1], 8: RAMP[3], 10: "#16a34a", 12: RAMP[5]}
    ser2 = [{"name": "plain scan for the minimum element, again each edit", "color": "#6b7280", "dash": True, "pts": [(e, (e + 1) * pm) for e in xs2], "label": "plain scan"}]
    if c.get("ptmin"): ser2.append({"name": f"plain tree reduction (reduceUp, no thunks), K = {k}, again each edit", "color": "#a16207", "dash": True, "pts": [(e, (e + 1) * c["ptmin"]) for e in xs2], "label": f"plain tree, K = {k}"})
    for kk in MKS:
        cc = MC[kk]; ser2.append({"name": f"reduceUp, K = {kk}", "color": cols.get(kk, "#16a34a"), "pts": [(e, cc["build"] + e * cc["repair"]) for e in xs2], "label": f"K = {kk}",
                                  "notes": {e: versus(cc["build"] + e * cc["repair"], (e + 1) * cc["pmin"], "the plain scan") + ((("; " + versus(cc["build"] + e * cc["repair"], (e + 1) * cc["ptmin"], "the plain tree reduction")) if cc.get("ptmin") else "") + ", " + over(e)) for e in xs2}})
    k2, kh2 = key([(x["color"], x.get("dash", False), x["name"]) for x in ser2], x=80, y=14, width=800)
    top2 = 14 + kh2 + 40
    svg2 = panel(80, top2, 700, 400, "The minimum element by reduceUp, against a plain scan", ser2, xs2, secs, ylog=False, ylab="total time", xlog=False, xlab="edits (removals)")
    cap2 = ("Below: the same, the DCG’s minimum element by reduceUp at each K against the plain ways to find the minimum element alone (the scan, and the plain tree reduction), over 24 edits.")
    return (f'<figure id="figure-{num}"><svg class="viz" viewBox="0 0 960 {top + 460}" width="100%" role="img" aria-label="The minimum element: reduceUp against the sort at #one">'
            f'{k_svg}{svg}</svg><svg class="viz" viewBox="0 0 960 {top2 + 460}" width="100%" role="img" aria-label="The minimum element by reduceUp against a plain scan">{k2}{svg2}</svg>'
            f'<figcaption>{E(cap)} {E(cap2)}</figcaption></figure>')

# ---- (Matthew, 2026-12-12) memory over a series of kept edits: data/report92-mem.jsonl (tools/mem-sweep.py), each approach its
# own process, each removal kept (no scratch): per edit the time, the graph's nodes and the resident memory
MEM = []
_mm = os.path.join(HERE, "data", "report92-mem.jsonl")
if os.path.exists(_mm):
    for l in open(_mm):
        if '"arm"' in l:
            r = json.loads(l)
            if r.get("ok"): MEM.append(r)
ARMS = []
for r in MEM:
    a = (r["arm"], r["K"])
    if a not in ARMS: ARMS.append(a)
def arm_series(a, f):
    """the arm's per-edit values (edit 0: after the first run), the median over its rounds"""
    rs = [r for r in MEM if (r["arm"], r["K"]) == a]
    if not rs: return []
    n = min(len(r["edits"]) for r in rs)
    out = [(0, st.median(f(r, None) for r in rs))]
    for i in range(n): out.append((i + 1, st.median(f(r, r["edits"][i]) for r in rs)))
    return out
ARM_COL = {("plain", 8): PLAIN, ("sort one chunk", 8): RAMP[1], ("sort fraction 0.25", 8): RAMP[3], ("sort all", 8): RAMP[5], ("sort all", 12): "#7c3aed", ("least", 8): "#16a34a",
           ("sort d=1", 8): RAMP[1], ("sort d=12500", 8): RAMP[3], ("sort d=all", 8): RAMP[5], ("sort d=all", 12): "#7c3aed"}
ARM_DEMAND = {"sort one chunk": "#one", "sort fraction 0.25": "#fraction 0.25", "sort all": "#all"}
def arm_name(a):
    if a[0] == "plain": return "array plain sort, again each edit"
    if a[0] == "least": return f"DCG minimum element by reduceUp, K = {a[1]}"
    return "DCG sort, demand " + (ARM_DEMAND.get(a[0]) or a[0].replace("sort d=", "d = ")) + f", K = {a[1]}"
# ---- (section 2.8) the minimum element and memory at 100,000 elements, beside 50,000
MC100 = {k: mcell(k, MROWS100) for k in sorted({r["K"] for r in MROWS100})}
MEM100 = []
if os.path.exists(os.path.join(D100, "report92-mem.jsonl")):
    for l in open(os.path.join(D100, "report92-mem.jsonl")):
        if '"arm"' in l:
            r = json.loads(l)
            if r.get("ok"): MEM100.append(r)
def mem_grow(mem, a):
    rs = [r for r in mem if (r["arm"], r["K"]) == a]
    if not rs: return None
    m = min(len(r["edits"]) for r in rs)
    return max(0.0, (st.median(r["edits"][m - 1][2] for r in rs) - st.median(r["edits"][0][2] for r in rs)) / 1024 / (m - 1))
def tab_min100(num):
    body = []
    for k, c in MC100.items():
        c5 = MC.get(k)
        body.append([f"<b>{k}</b>", f"{c['chunks']:,}", ms(c["build"]), f"{c['build'] / c['ptmin']:.2f}" if c.get("ptmin") else "—", ms(c["repair"]), f"<b>{cr(c['cross_scan'])}</b>",
                     f"{c5['build'] / c5['ptmin']:.2f}" if c5 and c5.get("ptmin") else "—", ms(c5["repair"]) if c5 else "—", cr(c5["cross_scan"]) if c5 else "—"])
    pm = st.median(c["pmin"] for c in MC100.values()) if MC100 else None
    return table(["K", "chunks", "first run with a DCG", "÷ plain tree reduction", "repair, median", "crossover vs plain scan", "50,000: ÷ plain tree reduction", "50,000: repair", "50,000: crossover vs plain scan"], body,
                 f"The minimum element by reduceUp at 100,000 elements, compiled, beside section 2.5’s 50,000; the plain scan here takes {ms(pm)}.", num)
def tab_mem100(num):
    body = []
    for a in [a for a in ARMS]:
        g5, g10 = mem_grow(MEM, a), mem_grow(MEM100, a)
        if g10 is None: continue
        body.append([E(arm_name(a)), f"{g5:.2f}" if g5 is not None else "—", f"<b>{g10:.2f}</b>"])
    return table(["arm", "50,000: MB an edit", "100,000: MB an edit"], body,
                 "Resident memory’s growth over 100 kept removals, MB an edit (the last edit’s resident memory less the first’s, ÷ 99), medians of 2 rounds, at 50,000 elements (section 2.6) and 100,000.", num)
def fig_mem(num):
    if not MEM: return "<p><b>Being measured.</b></p>"
    mb = lambda r, e: (e[2] if e else r["rss0"]) / 1024
    nodes = lambda r, e: (e[1] if e else r.get("nodes", 0)) if r["arm"] != "plain" else 0
    def cumt(a):
        rs = [r for r in MEM if (r["arm"], r["K"]) == a]; n = min(len(r["edits"]) for r in rs)
        first = st.median((r["plain"] if r["arm"] == "plain" else r["build"]) for r in rs) / 1e3
        out, tot = [(0, first)], first
        for i in range(n): tot += st.median(r["edits"][i][0] for r in rs) / 1e3; out.append((i + 1, tot))
        return out
    plain_mb = dict(arm_series(("plain", 8), mb)); plain_t = dict(cumt(("plain", 8))) if ("plain", 8) in ARMS else {}
    # (Matthew, 2026-12-12) the minimum element compares only with the sort at d = 1, the one demand it answers; the sorts with the array plain sort
    ONE = ("sort one chunk", 8) if ("sort one chunk", 8) in ARMS else ("sort d=1", 8)
    d1_mb = dict(arm_series(ONE, mb)) if ONE in ARMS else {}; d1_t = dict(cumt(ONE)) if ONE in ARMS else {}
    def note(v, base, x, unit, who="the array plain sort"):
        b = base.get(x); return versus(v, b, who + unit + (", after the first run alone" if x == 0 else f", after the {x} edit" + ("" if x == 1 else "s"))) if b else None
    def note_for(a, v, x, kind):
        if a[0] == "least": return note(v, d1_mb if kind == "m" else d1_t, x, "'s memory" if kind == "m" else ", in total", "the DCG sort at #one")
        return note(v, plain_mb if kind == "m" else plain_t, x, "'s memory" if kind == "m" else ", in total")
    parts, y0, keys = [], 14, []
    k_svg, kh = key([(ARM_COL.get(a, "#888"), a[0] == "plain", arm_name(a)) for a in ARMS], x=80, y=14, width=800)
    top = 14 + kh + 40
    every = lambda pts: [p for p in pts if p[0] % 10 == 0 or p[0] == 1]
    ser_m = [{"name": arm_name(a), "color": ARM_COL.get(a, "#888"), "dash": a[0] == "plain", "pts": every(arm_series(a, mb)),
              "notes": {x: note_for(a, v, x, "m") for x, v in every(arm_series(a, mb))} if a[0] != "plain" else {}} for a in ARMS]
    xs = [p[0] for p in ser_m[0]["pts"]]
    p1 = panel(80, top, 700, 360, "Resident memory after each edit", ser_m, xs, lambda y, f=False: f"{y:,.0f} MB", ylog=False, ylab="resident memory", xlog=False, xlab="edits (removals, each kept)")
    ser_t = [{"name": arm_name(a), "color": ARM_COL.get(a, "#888"), "dash": a[0] == "plain", "pts": every(cumt(a)),
              "notes": {x: note_for(a, v, x, "t") for x, v in every(cumt(a))} if a[0] != "plain" else {}} for a in ARMS]
    top2 = top + 460
    p2 = panel(80, top2, 700, 360, "Total time over the edits, each kept", ser_t, xs, secs, ylog=False, ylab="total time", xlog=False, xlab="edits (removals, each kept)")
    rounds = st.median(r["round"] for r in MEM) * 2 + 1
    cap = (f"Figure {num}. Each approach over a series of {len(xs) and max(xs)} removals, each kept (no scratch: each repair starts from the last), {N:,} elements, compiled, each approach its own process "
           "(tools/mem-sweep.py). Top: the process’s resident memory after the first run (0) and after each edit. Bottom: the total time so far, the first run and every edit. "
           "The array plain sort, dashed, sorts the whole input again after each edit and keeps only its latest result. Hover a point for its numbers, and a DCG point for its overhead or savings against the array plain sort at the same edit.")
    return (f'<figure id="figure-{num}"><svg class="viz" viewBox="0 0 960 {top2 + 440}" width="100%" role="img" aria-label="Memory and total time over a series of kept edits">'
            f'{k_svg}{p1}{p2}</svg><figcaption>{E(cap)}</figcaption></figure>')

# ---- section 2.6: the performance mode against the history-on runs (data/history-on/), as ratios to each run's array plain sort
def _cellsof(path, k, d):
    rs = [json.loads(l) for l in open(path) if l.startswith('{"n"')]
    rs = [r for r in rs if r.get("ok") and dkey(r) in (d if isinstance(d, tuple) else (d,))]
    if not rs: return None
    pl = st.median(r["plain"] for r in rs)
    return st.median(r["build"] for r in rs) / pl, st.median(st.median(r["stream_us"][1:]) for r in rs) / pl
def _mem(path, arm, k):
    rows = [json.loads(l) for l in open(path) if '"arm"' in l]
    rs = [r for r in rows if r.get("ok") and r["arm"] == arm and r["K"] == k]
    if not rs: return None
    n = min(len(r["edits"]) for r in rs)
    grow = (st.median(r["edits"][n - 1][2] for r in rs) - st.median(r["edits"][0][2] for r in rs)) / 1024 / (n - 1)
    tot = (st.median((r["plain"] if arm == "plain" else r["build"]) for r in rs) + sum(st.median(r["edits"][i][0] for r in rs) for i in range(n))) / 1e6
    return grow, tot
# (12-12) both columns under the element-count demand, the code at 9ac29a9: the history-on runs, and the performance-mode
# runs kept in data/perf-element/ when the level demand and the edge fixes replaced them, so the table isolates the mode
PE = os.path.join(HERE, "data", "perf-element")
def tab_perf(num):
    H = os.path.join(HERE, "data", "history-on")
    if not os.path.exists(H): return ""
    body = []
    for k in (8, 12):
        for d, nd in ((1, ("one", 1)), (50000, ("all", 50000))):
            o = _cellsof(os.path.join(H, f"report92-k{k}.jsonl"), k, d); n = _cellsof(os.path.join(PE, f"report92-k{k}.jsonl"), k, d)
            if o and n: body.append([f"sort, K = {k}, d = {dlabel(d)}", f"{o[0]:.2f}×", f"{n[0]:.2f}×", f"{o[1] * 100:.1f}%", f"{n[1] * 100:.1f}%", "", "", "", ""])
    for arm, now, k in (("sort d=1", "sort one chunk", 8), ("sort d=12500", "sort fraction 0.25", 8), ("sort d=all", "sort all", 8), ("sort d=all", "sort all", 12), ("least", "least", 8), ("plain", "plain", 8)):
        o = _mem(os.path.join(H, "report92-mem.jsonl"), arm, k); n = _mem(os.path.join(PE, "report92-mem.jsonl"), arm, k)
        if o and n: body.append([E(arm_name((arm, k))), "", "", "", "", f"{o[0]:.2f}", f"{n[0]:.2f}", f"{o[1]:.1f} s", f"{n[1]:.1f} s"])
    return table(["", "first run with a DCG ÷ array plain sort, history", "…, performance mode", "repair ÷ array plain sort, history", "…, performance mode",
                  "memory growth, MB an edit, history", "…, performance mode", "total time, 100 kept edits, history", "…, performance mode"], body,
                 "Fumola’s performance mode against the history-on runs of an earlier revision, both with the demand as an element count d and before the edge fixes of section 2.6 (the performance-mode runs at Adapton/fumola 9ac29a9, run 48990825142): the first run and a repair (sections 2.3 and 2.4, as ratios to each run’s own array plain sort, since the runners differed), and memory growth and total time over 100 kept edits (section 2.6). The array plain sort’s memory is read after freed memory is handed back in the performance-mode runs only.", num)

TEXT = json.load(open(os.path.join(HERE, "data", "text.json")))
# (12-12) the prose's numbers, named and filled from the data at build time ({{name}} in data/text.json), so the text
# moves with the tables when a sweep is rerun
def _numbers():
    n = {}
    f1 = lambda x: f"{x:.1f}"; f2 = lambda x: f"{x:.2f}"
    def msx(x): return f"{x:,.0f} ms" if x >= 100 else f"{x:.1f} ms"
    def sx(x): return f"{x / 1000:.2f} s"
    pl = [c["plain"] for c in C.values() if c]
    if pl: n["plain_lo"], n["plain_hi"] = f"{min(pl) / 1000:.2f}", f"{max(pl) / 1000:.2f}"
    for k in KS:
        for d in DS:
            c = C.get((k, d))
            if not c: continue
            t = f"k{k}_{d.replace('frac:0.', 'f').replace(':', '')}"
            n[t + "_first"] = sx(c["build"]); n[t + "_over"] = f2(c["over"]); n[t + "_rep"] = msx(c["repair"])
            n[t + "_cross"] = cr(c["cross"]); n[t + "_tree"] = f2(c["build"] / c["ptsort"]) if c.get("ptsort") else "—"
            n[t + "_xtree"] = cr(c["cross_tree"]); n[t + "_elems"] = f"{c['elems']:,.0f}" if c.get("elems") else "—"
            n[t + "_pct"] = f"{c['elems'] / N * 100:.0f}%" if c.get("elems") else "—"
            n[f"k{k}_chunks"] = f"{c['chunks']}"
    for k in KS100:   # 100,000 elements, the K tuned there (section 2.8)
        for d in DS:
            c = C100.get((k, d))
            if not c: continue
            t = f"h{k}_{d.replace('frac:0.', 'f').replace(':', '')}"
            n[t + "_first"] = sx(c["build"]); n[t + "_over"] = f2(c["over"]); n[t + "_rep"] = msx(c["repair"]); n[t + "_cross"] = cr(c["cross"])
            n[t + "_tree"] = f2(c["build"] / c["ptsort"]) if c.get("ptsort") else "—"; n[t + "_elems"] = f"{c['elems']:,.0f}" if c.get("elems") else "—"
            n[f"h{k}_chunks"] = f"{c['chunks']}"; n["h_plain"] = sx(st.median(x["plain"] for x in C100.values() if x))
    if ROWS_K:
        kc = {(k, d): cell(k, d, ROWS_K) for k in sorted({r["K"] for r in ROWS_K}) for d in ("one", "all")}
        for (k, d), c in kc.items():
            if c: n[f"t{k}_{d}_rep"] = msx(c["repair"]); n[f"t{k}_{d}_cross"] = cr(c["cross"]); n[f"t{k}_{d}_over"] = f2(c["over"])
        n["h_ka"], n["h_kb"] = (str(KS100[0]), str(KS100[-1])) if KS100 else ("8", "12")
    for n_, g in LAZY.items():   # (^ticket(1034)) the 2 x 2, section 2.9
        for k in g["KS"]:
            a = g["C"].get((k, "all"))
            for d, dn in (("one", "one"), ("frac:0.1", "f1"), ("all", "all")):
                c = g["C"].get((k, d))
                if not c or not a or not c.get("plazy"): continue
                t = f"z{n_ // 1000}k_{k}_{dn}"
                n[t + "_ab"] = f1(a["plazy"] / c["plazy"]); n[t + "_bd"] = f1(c["plazy"] / c["repair"]); n[t + "_cd"] = f1(a["repair"] / c["repair"])
                n[t + "_x"] = cr(c["cross_lazy"]); n[t + "_xa"] = cr(c["cross"]); n[t + "_b"] = msx(c["plazy"]); n[t + "_plain"] = msx(c["plain"]); n[t + "_ol"] = f"{c['build'] / c['plazy']:.2f}"
    for k, c in MC.items():
        t = f"min{k}"
        n[t + "_first"] = msx(c["build"]); n[t + "_rep"] = msx(c["repair"]); n[t + "_tree"] = f2(c["build"] / c["ptmin"]) if c.get("ptmin") else "—"
        n[t + "_xscan"] = cr(c["cross_scan"]); n[t + "_xtree"] = cr(c["cross_rec"]); n[t + "_ratio"] = f2(c["build"] / c["plain"])
        n[t + "_repct"] = f"{c['repair'] / c['plain'] * 100:.2f}%"; n[t + "_chunks"] = f"{c['chunks']:,}"
        n["scan"] = msx(st.median(x["pmin"] for x in MC.values())); n["ptmin"] = msx(st.median(x["ptmin"] for x in MC.values() if x.get("ptmin")))
    for a in ARMS:
        rs = [r for r in MEM if (r["arm"], r["K"]) == a]; m = min(len(r["edits"]) for r in rs)
        first = st.median(r["edits"][0][2] for r in rs) / 1024; last = st.median(r["edits"][m - 1][2] for r in rs) / 1024
        tot = (st.median((r["plain"] if a[0] == "plain" else r["build"]) for r in rs) + sum(st.median(r["edits"][i][0] for r in rs) for i in range(m))) / 1e6
        t = "mem_" + {"plain": "plain", "least": "least", "sort one chunk": "one", "sort fraction 0.25": "f25", "sort all": "all"}.get(a[0], a[0].replace(" ", "_")) + f"_k{a[1]}"
        n[t + "_grow"] = f"{max(0.0, (last - first) / (m - 1)):.2f}"; n[t + "_first"] = f"{first:,.0f}"; n[t + "_last"] = f"{last:,.0f}"; n[t + "_total"] = f"{tot:.1f} s"
    for k in KS:
        c1 = C.get((k, "one"))
        if c1 and MC.get(k): n[f"min{k}_vs_one_first"] = f2((MC[k]["build"] / MC[k]["plain"]) / c1["over"]); n[f"min{k}_vs_one_rep"] = f2((MC[k]["repair"] / MC[k]["plain"]) / (c1["repair"] / c1["plain"]))
    return n
NUM = _numbers()
def T(k):
    import re as _re
    v = TEXT.get(k, "<p><b>Being written.</b></p>")
    missing = [m for m in _re.findall(r"\{\{(\w+)\}\}", v) if m not in NUM]
    if missing: raise SystemExit(f"text {k}: no number for {missing}")
    return _re.sub(r"\{\{(\w+)\}\}", lambda m: NUM[m.group(1)], v)
LISTING = open(os.path.join(HERE, "data", "listing.fumola")).read()

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 092 · Fumola, incremental computation · 2026-12-12, revised {updated} MST · <span class="wip">work in progress</span> · ^ticket(1017), after <a href="../088/">report 088</a></p>
<h1>{TITLE}</h1>
<h2 id="abstract">Abstract</h2>
{T("abstract")}
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#intro">Introduction</a></li>
<li>2. <a href="#experiments">Experiments</a>
<ol style="list-style: none"><li>2.1 <a href="#setup">Setup</a></li><li>2.2 <a href="#demand">Caching demand with various depth</a></li><li>2.3 <a href="#k{KS[0] if KS else 8}">K = {KS[0] if KS else 8}: the fastest repair</a></li>
<li>2.4 <a href="#k{KS[-1] if KS else 12}">K = {KS[-1] if KS else 12}: the soonest crossover</a></li><li>2.5 <a href="#least">The minimum element by reduceUp, against the sort at #one</a></li><li>2.6 <a href="#memory">Memory over a series of kept edits</a></li><li>2.7 <a href="#perfmode">What Fumola’s performance mode changed</a></li><li>2.8 <a href="#n100000">At 100,000 elements, K tuned again</a></li><li>2.9 <a href="#corners">Laziness and reuse, apart: the 2 × 2</a></li><li>2.10 <a href="#summary">Summary: patterns and confounding factors</a></li></ol></li>
<li>3. <a href="#discussion">Discussion: open questions</a></li>
<li>4. <a href="#conclusion">Conclusion and next steps</a></li>
<li>Appendix A. <a href="#appendix-a">Measuring it again, on any machine</a></li>
<li>Appendix B. <a href="#appendix-b">Why a canonical demand comes in few sizes</a></li>
<li>Appendix C. <a href="#appendix-c">Where the memory went: measuring the graph by component</a></li>
</ol>
<h2 id="intro">1. Introduction</h2>
{T("intro")}
<figure id="figure-1">{fig_demand()}<figcaption>Figure 1. The algorithm, drawn (made-up sizes). The merge sort’s output is a lazy stream of sorted chunks. The demand is a level tree built over that stream, which forces cells only up to the demand’s level (section 2.2), so the merges below make only the chunks the prefix needs. The tree is one named thunk, OutTree: the first run with a DCG ends at it forced, and so does every repair.</figcaption></figure>
<h2 id="experiments">2. Experiments</h2>
<h3 id="setup">2.1 Setup</h3>
{T("setup")}
<pre class="code" data-lang="fumola">{E(LISTING)}</pre>
{T("setup2")}
<h3 id="demand">2.2 Caching demand with various depth</h3>
{T("cache")}
<figure id="figure-1b">{fig_stop()}<figcaption>Figure 1b. Where a demanded prefix stops (made-up levels and sizes). (a) What this report first measured: the prefix ended once d elements were in, and each step was handed the count still needed, so removing one element changed the count handed to every later step. (b) What it measures now: the prefix ends before the first chunk whose symbol is above a level L, a test on that chunk’s own symbol. The demand only picks L. The prefixes nest, each level’s inside the next. The code, with margin notes: <a href="code.html#demand">the demand and its level</a>, <a href="code.html#demanded-tree">building the demanded tree</a>, <a href="code.html#whole-tree">the recursion every demand uses</a>, and <a href="code.html#counted-prefix">the counted prefix it replaced</a>.</figcaption></figure>
{T("cache2")}
<h3 id="k{KS[0] if KS else 8}">2.3 K = {KS[0] if KS else 8}: the fastest repair</h3>
{T("k8")}
{fig_cross(KS[0], 2) if KS else ""}
{tab_k(KS[0], 2) if KS else ""}
<h3 id="k{KS[-1] if KS else 12}">2.4 K = {KS[-1] if KS else 12}: the soonest crossover</h3>
{T("k12")}
{fig_cross(KS[-1], 3) if len(KS) > 1 else ""}
{tab_k(KS[-1], 3) if len(KS) > 1 else ""}
<h3 id="least">2.5 The minimum element by reduceUp, against the sort at #one</h3>
{T("least")}
{fig_min(4)}
{tab_min(4)}
{T("least2")}
<h3 id="memory">2.6 Memory over a series of kept edits</h3>
{T("memory")}
{fig_mem(5)}
{T("memory2")}
{T("memory3")}
<h3 id="perfmode">2.7 What Fumola’s performance mode changed</h3>
{T("perfmode")}
{tab_perf(5)}
{T("perfmode2")}
<h3 id="n100000">2.8 At 100,000 elements, K tuned again</h3>
{T("n100k")}
{tab_ktune(6) if ROWS_K else ""}
{T("n100k2")}
{fig_cross(KS100[0], 6, cells=C100, n=100000, run=RUN100, why="the fastest repair at 100,000, table 6", tnum=7) if KS100 else ""}
{tab_k(KS100[0], 7, cells=C100, n=100000, fnum=6) if KS100 else ""}
{fig_cross(KS100[-1], 7, cells=C100, n=100000, run=RUN100, why="the soonest crossover at 100,000, table 6", tnum=8) if len(KS100) > 1 else ""}
{tab_k(KS100[-1], 8, cells=C100, n=100000, fnum=7) if len(KS100) > 1 else ""}
{T("n100k3")}
{tab_min100(9) if MROWS100 else ""}
{tab_mem100(10) if MEM100 else ""}
{T("n100k4")}
<h3 id="corners">2.9 Laziness and reuse, apart: the 2 × 2</h3>
{T("corners")}
{tab_2x2(11) if LAZY else ""}
{T("corners2")}
<h3 id="summary">2.10 Summary: patterns and confounding factors</h3>
{T("summary")}
{fig_repair(8)}
<h2 id="discussion">3. Discussion: open questions</h2>
{T("discussion")}
<h2 id="conclusion">4. Conclusion and next steps</h2>
{T("conclusion")}
<h2 id="appendix-a">Appendix A. Measuring it again, on any machine</h2>
{T("appendix")}
<h2 id="appendix-b">Appendix B. Why a canonical demand comes in few sizes</h2>
{T("appendix_b")}
{tab_sizes("B1")}
<h2 id="appendix-c">Appendix C. Where the memory went: measuring the graph by component</h2>
{T("appendix_c")}
{table(["", ""], [["data", f'<a href="{FUM}/actions/runs/{RUN}">Adapton/fumola run {RUN}</a>, <code>demand-sweep.yml</code>'], ["code", f'<a href="{FUM}/commit/{SHA}"><code>{SHA[:10]}</code></a> on <a href="{FUM}/tree/exp/1048-correctness"><code>exp/1048-correctness</code></a>'], ["runner", E(META.get("runner", "GitHub ubuntu-latest"))], ["runs that failed", str(len(bad))]], "Where the numbers come from.", 1)}
</main></body>'''

EXTRA = """
  ol.discussion > li { margin: 0.9em 0; }
  .response { margin: 0.45em 0 0; padding: 0.35em 0 0.35em 0.8em; border-left: 3px solid var(--line); }
  .response .who { color: var(--muted); }
  .main-idea { border-left: 4px solid var(--accent, #2563eb); padding: 0.4em 0 0.4em 0.9em; margin: 1.2em 0 0.6em; }
  ul.findings { margin-top: 0.3em; } ul.findings li { margin: 0.25em 0; }
  .tcap { margin: 1.2em 0 0.3em; font-size: 0.92em; }
  svg .small, svg text { font-size: 12px; fill: var(--ink); }
  svg .lbl { font-size: 12.5px; }
  svg .grid { stroke: var(--line); stroke-width: 1; }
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

# thumbnail: the crossover at the larger K, small
thumb = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200"><style>.bg{fill:#fff}.t{font:700 15px system-ui,sans-serif;fill:#1f2328}.m{font:10px system-ui,sans-serif;fill:#5b6470}'
         '@media (prefers-color-scheme: dark){.bg{fill:#16181d}.t{fill:#e8e6e3}.m{fill:#a2a9b3}}</style><rect class="bg" width="320" height="200"/>'
         '<text class="t" x="16" y="28">Varying demand, sorting traces</text><text class="m" x="16" y="44">total time against edits, a line per demand size</text>']
if KS:
    k = KS[-1]; cs = {d: C[(k, d)] for d in DS if C.get((k, d))}
    plain = st.median(c["plain"] for c in cs.values()); E_ = 10
    top = max(max(c["build"] + E_ * c["repair"] for c in cs.values()), (E_ + 1) * plain)
    tx = lambda e: 20 + e * 28; ty = lambda v: 185 - v / top * 125
    thumb.append(f'<polyline points="{tx(0)},{ty(plain)} {tx(E_)},{ty((E_ + 1) * plain)}" fill="none" stroke="{PLAIN}" stroke-width="2" stroke-dasharray="5 3"/>')
    for d, c in cs.items():
        thumb.append(f'<polyline points="{tx(0)},{ty(c["build"])} {tx(E_)},{ty(c["build"] + E_ * c["repair"])}" fill="none" stroke="{dcolor(d)}" stroke-width="2"/>')
thumb.append("</svg>\n")
os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
for _n in ("thumb.svg", "thumb-light.svg", "thumb-dark.svg"): open(os.path.join(HERE, "img", _n), "w").write("".join(thumb))
json.dump({"title": TITLE, "blurb": BLURB, "builds": {"fumola": f"Adapton/fumola {SHA[:10]} (exp/1017-demand), release, compiled (FUMOLA_JIT=1), GitHub ubuntu-latest"},
           "measures": {"first run": "the chunked sort with DCG, ending at the demanded tree forced", "repair": "one removal, then the demanded tree forced again",
                        "plain": "Fumola's merge sort from scratch, the whole input", "crossover": "edits until first run + repairs < plain per edit"},
           "runs": f"Adapton/fumola run {RUN}", "files": ["gen092.py", "data/runs.json", "data/text.json", "report92-min.jsonl", "report92-mem.jsonl"] + [os.path.basename(f) for f in glob.glob(os.path.join(HERE, "data", "report92-k*.jsonl"))]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
json.dump({f"{k}/{d}": C[(k, d)] for k in KS for d in DS if C.get((k, d))}, open(os.path.join(HERE, "data", "cells.json"), "w"), indent=1)
print("wrote 092/index.html;", updated, "cells", len([1 for v in C.values() if v]), "bad runs", len(bad))
