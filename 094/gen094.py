#!/usr/bin/env python3
"""^report(94): report 92 for Rust (^ticket(1032)). Matthew, 2026-12-12: "let's create report 94 as the analogue of report 92,
but for Rust rather than Fumola"; "let's go farther for Rust, since it's so much faster --- up to 500k?"; "1M would be ideal!";
"we need to tune each system/language". Report 92's program in Rust over adapton_rs (Adapton/adapton-rs, src/bin/report92.rs),
at 50,000 to 1,000,000 elements, K tuned for Rust at each size, measured only against Rust's own plain runs.

Revised 2026-12-15 (Matthew: "moving old data into appendix, and replacing with new data, and re-read to bottom to fit new
data, and integrate the story"; "Place the new numbers into the same figure and table numbers as the old numbers"), after
adapton-rs's engine was rebuilt (Adapton/adapton-rs#6) and reviewed for speed (#7):

  094/run-<NEW_RUN>/      the whole sweep again on adapton-rs main (reports.yml's report94 job; 094/fetch094.py): the main body
  094/first-published/    the data the report was first published with (adapton-rs 0.1.1, c006a6409a): appendix B
  094/data/listtree-<LT_RUN>/   adapton-consensus's bench-listtree run: section 3, the merge sort on the list tree

Each size's data is in <root>/n<N>/data (the sweep at the tuned levels, runs.json) and <root>/n<N>/ksweep (the K sweep). The
per-size figures and tables are report 92's own code (core094.py, made from 092/gen092.py), run once per size and per root;
this file's own figures and tables take the dataset (a Data) they read. The main body's figures and tables keep their first
published numbers (figures 1 to 12, tables 1 to 17) whatever the new run chose; new ones follow, then appendix B's."""
import glob, html, json, math, os, re, statistics as st, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "087")); sys.path.insert(0, os.path.join(ROOT, "096"))
from _panel import panel, key
from ill096 import plot
CORE = open(os.path.join(HERE, "core094.py")).read()
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
TITLE = "Varying Demand for Incremental Sorting Traces, in Rust: adapton_rs from 50,000 to 1,000,000 Elements"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json"))).get("094", "")
REPO = "https://github.com/Adapton/adapton-rs"; CONS = "https://github.com/Adapton/adapton-consensus"
NEW_RUN = "49692690574"; LT_RUN = "49692694630"
PLANNED = [50000, 100000, 500000, 1000000]      # the sizes whose figure and table numbers were first published

def rows_of(paths):
    out = []
    for f in paths:
        for l in open(f):
            if l.startswith("{") and '"n"' in l:
                r = json.loads(l)
                if r.get("ok") and not r.get("wrong"): out.append(r)
    return out
def cr(x): return "never" if x is None else "at once" if x <= 0 else f"{x:.2f}"
def ms(x): return "—" if x is None else (f"{x:,.0f} ms" if x >= 100 else f"{x:.1f} ms" if x >= 1 else f"{x * 1000:.0f} µs")
def andlist(xs):
    xs = list(xs)
    return "no size" if not xs else xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]
def g1(v): return f"{v:,.0f}" if v >= 100 or v == int(v) else f"{v:.1f}"
def table(head, body, label, n):
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {label}</p><div class="wrap"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"]
    for r in body: t.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return "".join(t) + "</table></div>"
def kcell(rows, k, d):
    rs = [r for r in rows if r["K"] == k and r.get("frac") == d]
    if not rs: return None
    c = {"plain": st.median(r["plain"] for r in rs) / 1e3, "build": st.median(r["build"] for r in rs) / 1e3,
         "repair": st.median(st.median(r["stream_us"][1:]) for r in rs) / 1e3, "chunks": rs[0]["chunks"], "rounds": len(rs)}
    c["over"] = c["build"] / c["plain"]; c["cross"] = (c["build"] - c["plain"]) / (c["plain"] - c["repair"]) if c["plain"] > c["repair"] else None
    return c

class Data:
    """one fetch of the sweep: its sizes, report 92's code bound to each size, the K sweeps, and the two levels chosen"""
    def __init__(self, root, bno, first=False):
        self.root, self.bno, self.first = root, bno, first
        self.SIZES = sorted(int(os.path.basename(d)[1:]) for d in glob.glob(os.path.join(root, "n*")) if os.path.exists(os.path.join(d, "data", "runs.json")))
        self.KSIZES = sorted(int(os.path.basename(d)[1:]) for d in glob.glob(os.path.join(root, "n*")) if glob.glob(os.path.join(d, "ksweep", "report92-k*.jsonl")))
        self.NS = {n: self.load(n) for n in self.SIZES}
        self.KROWS = {n: rows_of(sorted(glob.glob(os.path.join(root, f"n{n}", "ksweep", "report92-k*.jsonl")))) for n in self.KSIZES}
        self.KT = {n: {(k, d): kcell(rows, k, d) for k in sorted({r["K"] for r in rows}) for d in ("one", "all")} for n, rows in self.KROWS.items()}
        top = json.load(open(os.path.join(root, "run.json"))) if os.path.exists(os.path.join(root, "run.json")) else {}
        self.fast, self.soon = {}, {}
        for n in self.SIZES:
            g = self.NS[n]; p = (top.get("picked") or {}).get(str(n))
            # (the first published runs took the two levels in order: the lower repaired fastest, the higher paid soonest)
            self.fast[n], self.soon[n] = (p["fastest_repair"], p["soonest_crossover"]) if p else (g["KS"][0], g["KS"][-1])
            g["WHY"] = {self.fast[n]: "the fastest repair", self.soon[n]: "the soonest crossover"} if self.fast[n] != self.soon[n] else {self.fast[n]: "the fastest repair and the soonest crossover"}
        self.sha = self.NS[self.SIZES[0]]["SHA"] if self.SIZES else top.get("sha", "")
        self.build = f"adapton-rs {self.sha[:10]}, build {bno}"
        self.runs = sorted({self.NS[n]["RUN"] for n in self.SIZES})
    def load(self, n):
        """report 92's code, pointed at one size's data"""
        g = {"__name__": f"core{n}", "__file__": os.path.join(HERE, "core094.py"), "DATA_HOME": os.path.join(self.root, f"n{n}"), "REPORTS_ROOT": ROOT}
        exec(compile(CORE, "core094.py", "exec"), g)
        return g
    def fix(self, h):
        """every caption of report 92's code names the build it plots (Matthew, 2026-11-09), and appendix B's say so"""
        h = h.replace("Rust (release build)", f"Rust (release build, {self.build})")
        if self.first: h = re.sub(r"(<figcaption>Figure \d+\. |<b>Table \d+\.</b> )", r"\1As first published (build 1). ", h)
        return h
    def c(self, n, which, d):
        return self.NS[n]["C"].get(((self.fast if which == "a" else self.soon)[n], d))
    def plain(self, n): return st.median(c["plain"] for c in self.NS[n]["C"].values() if c)
    def rss(self, n, which="a", d="all"):
        """resident memory after the first run, MB (each run of the bench is its own process)"""
        k = (self.fast if which == "a" else self.soon)[n]
        rs = [r["rss_kb"] for r in self.NS[n]["rows"] if r["K"] == k and r.get("frac") == d and r.get("rss_kb")]
        return st.median(rs) / 1024 if rs else None

STANDIN = not os.path.exists(os.path.join(HERE, f"run-{NEW_RUN}"))       # (while the run is awaited: never published so)
OLD = Data(os.path.join(HERE, "first-published"), 1, first=True)
NEW = Data(os.path.join(HERE, "first-published") if STANDIN else os.path.join(HERE, f"run-{NEW_RUN}"), 2)

def tab_ktune(D, n, num):
    cells = D.KT[n]; ks = sorted({k for k, _ in cells if cells[(k, "all")]})
    body = []
    for k in ks:
        o, a = cells[(k, "one")], cells[(k, "all")]
        mark = " and ".join(x for x, y in (("fastest repair", k == D.fast.get(n)), ("soonest to pay", k == D.soon.get(n))) if y)
        if o["chunks"] <= 1: mark = "one chunk: left out"
        body.append([f"<b>{k}</b>", f"{o['chunks']:,}", f"{o['over']:.2f}", f"{a['over']:.2f}", ms(o["repair"]), ms(a["repair"]), cr(o["cross"]), cr(a["cross"]), f"<b>{mark}</b>"])
    rounds = max(c["rounds"] for c in cells.values() if c)
    return D.fix(table(["K", "chunks", "overhead, #one", "overhead, #all", "repair, #one", "repair, #all", "crossover, #one", "crossover, #all", "chosen"], body,
                 f"Tuning K at {n:,} elements, Rust (release build): each level at the first chunk and the whole output, {rounds} rounds of 30 removals. Chosen, by report 88’s criteria with the whole output demanded: the fastest repair and the soonest crossover.", num))

# ---- the scaling figure: at each size's fastest-repairing level, a repair (first chunk, whole output) and the plain sort (log-log)
def fig_scaling(D, num):
    ser = []
    for d, col, nm in (("one", "#93c5fd", "#one"), ("all", "#1d4ed8", "#all")):
        pts, notes = [], {}
        for n in D.SIZES:
            k = D.fast[n]; c = D.c(n, "a", d)
            if c: pts.append((n, c["repair"])); notes[n] = f"{n:,} elements, K = {k}: a repair {ms(c['repair'])}, the plain sort {ms(c['plain'])}, crossover {cr(c['cross'])} edits"
        ser.append({"name": f"a repair, demand {nm}, at the size’s fastest-repairing K", "color": col, "pts": pts, "label": nm, "notes": notes})
    pp = [(n, D.plain(n)) for n in D.SIZES]
    ser.append({"name": "the plain sort again, from scratch", "color": "#c2410c", "dash": True, "pts": pp, "label": "plain sort"})
    k_svg, kh = key([(s["color"], s.get("dash", False), s["name"]) for s in ser], x=80, y=14, width=800)
    top = 14 + kh + 40
    svg = panel(80, top, 700, 380, "How the costs grow with the input (log–log)", ser, D.SIZES, lambda y, f=False: ms(y), ylog=True, ylab="time", xlog=True, xlab="elements")
    cap = (f"Figure {num}. A repair (one removal, then the demanded tree forced again) at each size’s fastest-repairing K ({', '.join(f'K = {D.fast[n]} at {n:,}' for n in D.SIZES)}), for the first chunk and for the whole output, against the plain sort from scratch, "
           f"Rust (release build), log–log. Hover a point for its numbers. Data: Adapton/adapton-rs run{'s' if len(D.runs) > 1 else ''} {', '.join(D.runs)}.")
    return D.fix(f'<figure id="figure-{num}"><svg class="viz" viewBox="0 0 960 {top + 440}" width="100%" role="img" aria-label="Repair and plain sort against size">{k_svg}{svg}</svg><figcaption>{E(cap)}</figcaption></figure>')

def tab_scaling(D, num):
    body = []
    for n in D.SIZES:
        g = D.NS[n]
        for k in dict.fromkeys((D.fast[n], D.soon[n])):
            o, a = g["C"].get((k, "one")), g["C"].get((k, "all"))
            if not o or not a: continue
            why = " and ".join(x for x, y in (("fastest repair", k == D.fast[n]), ("soonest to pay", k == D.soon[n])) if y)
            body.append([f"{n:,}", f"{k}", why, f"{o['chunks']:,}", ms(o["plain"]), f"{o['over']:.2f}", f"{a['over']:.2f}", ms(o["repair"]), ms(a["repair"]), f"<b>{cr(o['cross'])}</b>", f"<b>{cr(a['cross'])}</b>"])
    return D.fix(table(["elements", "K", "chosen for", "chunks", "plain sort", "overhead, #one", "overhead, #all", "repair, #one", "repair, #all", "crossover, #one", "crossover, #all"], body,
                 "Every size at its tuned levels, Rust (release build): the first run with a DCG ÷ the plain sort (overhead), a repair, and the crossover against the plain sort, for the first chunk and the whole output.", num))

def mem_growth(D, n, name, k=None):
    g = D.NS[n]; k = D.fast[n] if k is None else k
    rs = [r for r in g["MEM"] if r["arm"] == name and r.get("ok")]
    if any(r["K"] == k for r in rs): rs = [r for r in rs if r["K"] == k]
    elif rs: rs = [r for r in rs if r["K"] == rs[0]["K"]]
    if not rs: return None
    m = min(len(r["edits"]) for r in rs)
    return (st.median(r["edits"][m - 1][2] for r in rs) - st.median(r["edits"][0][2] for r in rs)) / 1024 / (m - 1)
MEM_ARMS = ("plain", "sort one chunk", "sort all", "least")
def tab_mem_sizes(D, num):
    body = []
    for n in D.SIZES:
        row = [f"{n:,}", f"{D.fast[n]}"]
        for name in MEM_ARMS:
            x = mem_growth(D, n, name)
            row.append("—" if x is None else f"{max(0.0, x):.3f}")
        r = D.rss(n)
        row.append("—" if r is None else f"{r:,.0f} MB")
        body.append(row)
    return D.fix(table(["elements", "K", "array plain sort", "DCG sort, #one", "DCG sort, #all", "minimum element", "resident memory after the first run, #all"], body,
                 "Resident memory’s growth over 100 kept removals, MB an edit, at each size’s fastest-repairing K, Rust (release build); and, from the demand sweep at that K, the process’s resident memory after the first run with the whole output demanded.", num))

# ---- (^ticket(1034), Astra's 2 x 2) strict or demand-driven, from scratch or incremental, the algorithm and chunks held fixed:
# A the tree plain sort (strict, from scratch), B the lazy plain sort to the demanded prefix (from scratch), C a repair with the
# whole output demanded (incremental, strict), D a repair at the demand (incremental, demand-driven)
def tab_2x2(D, num):
    body = []
    for n in D.SIZES:
        g = D.NS[n]; k = D.fast[n]; a = g["C"].get((k, "all"))
        for d in ("one", "frac:0.1", "all"):
            c = g["C"].get((k, d))
            if not c or not c.get("plazy") or not a: continue
            body.append([f"{n:,}" if d == "one" else "", f"{k}" if d == "one" else "", f"<b>{g['dlabel'](d)}</b>", f"{c['elems']:,.0f}",
                         ms(c["ptsort"]), ms(a["plazy"]), ms(c["plazy"]), ms(a["repair"]), ms(c["repair"]),
                         f"{a['plazy'] / c['plazy']:.1f}×", f"{c['plazy'] / c['repair']:.1f}×", f"{a['repair'] / c['repair']:.1f}×", f"<b>{cr(c['cross_lazy'])}</b>"])
    return D.fix(table(["elements", "K", "demand", "elements held", "tree plain sort (values only)", "A: lazy plain sort, whole output", "B: lazy plain sort, this demand", "C: repair, whole output", "D: repair, this demand",
                  "laziness from scratch (A ÷ B)", "reuse at this demand (B ÷ D)", "laziness in repairs (C ÷ D)", "crossover, the DCG against B (edits)"], body,
                 "Astra’s 2 × 2, Rust (release build), at each size’s fastest-repairing K, the algorithm, chunks and representation held fixed. From scratch: A, the lazy plain sort (the DCG’s algorithm with call-by-need cells and no graph) forced to the whole output, which is the strict corner in the same representation; "
                 "B, the same stopped at the demanded prefix. Incremental: C, a repair with the whole output demanded; D, a repair at this demand. The tree plain sort, the same algorithm eagerly over values alone, is beside them for scale. "
                 "The crossover counts the edits until the DCG’s first run plus its repairs at this demand cost less than B each time.", num))

# ---- (Matthew, 2026-12-15) what the sweep counts in a repair, against the input's size, at one fixed K. The bench prints,
# per repair, two of the engine's six counts (misses and re-evaluations: thunk bodies run) and two counters of the sort's own
# (chunkElements: elements in leaves sorted again; chunkMerged: elements written into merged chunks). From the K sweeps,
# since a size's tuned sweep holds only its own levels.
SW = ("misses", "reevals", "leaf", "merged")
SWNAME = {"misses": "misses (thunk bodies run for want of a result)", "reevals": "re-evaluations (thunk bodies run again: an input changed)",
          "leaf": "elements in leaves sorted again", "merged": "elements written into merged chunks"}
SWSHORT = {"misses": "misses", "reevals": "re-evaluations", "leaf": "sorted in leaves", "merged": "merged"}
SWCOL = {"misses": "#d98b2b", "reevals": "#d0457a", "leaf": "#1aa39a", "merged": "#3d7be0"}
def sweep_counts(rows, k, d):
    """each counter's mean over the repairs of every round (the root removal, each round's first, apart), and the repair's median time"""
    rs = [r for r in rows if r["K"] == k and r.get("frac") == d]
    xs = [x for r in rs for x in r["counts"][1:]]
    if not xs: return None
    c = {nm: st.mean(x[i] for x in xs) for i, nm in enumerate(SW)}
    c["repair"] = st.median(st.median(r["stream_us"][1:]) for r in rs) / 1e3; c["chunks"] = rs[0]["chunks"]; c["edits"] = len(xs)
    return c
def fixed_k(D):
    """the count plot's one K: the level that repairs fastest at the most sizes (the larger, on a tie), if every size's K sweep has it"""
    votes = [D.fast[n] for n in D.SIZES]
    for k in sorted(set(votes), key=lambda k: (-votes.count(k), -k)):
        if all(sweep_counts(D.KROWS[n], k, "all") and D.KT[n][(k, "all")]["chunks"] > 1 for n in D.KSIZES): return k
    return None
def expo(pairs):
    (n0, v0), (n1, v1) = pairs[0], pairs[-1]
    return math.log(v1 / v0) / math.log(n1 / n0) if v0 > 0 and v1 > 0 and n1 > n0 else None
def _svg(f): return f[f.index("<svg"): f.index("</svg>") + 6]
def fig_sweep_counts(D, num, tnum):
    k = fixed_k(D); sizes = D.KSIZES; panels = []
    for d, dn in (("one", "the first chunk (#one)"), ("all", "the whole output (#all)")):
        for group, what, unit in ((("misses", "reevals"), "thunk bodies run", "thunk bodies run in one repair, stacked (log)"), (("leaf", "merged"), "elements handled", "elements handled in one repair, stacked (log)")):
            tot = {n: 0.0 for n in sizes}; ser = []
            for i, nm in enumerate(group):
                pts = []
                for n in sizes:
                    v = sweep_counts(D.KROWS[n], k, d)[nm]; tot[n] += v
                    pts.append((n, max(tot[n], 0.5), f"{SWNAME[nm]}: {v:,.1f} in one repair"))
                ser.append((("+ " if i else "") + SWSHORT[nm], SWCOL[nm], None, pts))
            n0 = sizes[0]; t0 = max(tot[n0], 0.5)
            ser.append(("O(log n)", "var(--muted)", "2 5", [(n, t0 * math.log2(n) / math.log2(n0)) for n in sizes]))
            ser.append(("O(n)", "var(--muted)", "9 5", [(n, t0 * n / n0) for n in sizes]))
            p = plot("x", f"{what} in one repair against size, {dn}, K = {k}", ser, "elements (log scale)", unit, "", xlog=True, ylog=True,
                     xticks=sizes, xfmt=lambda v: f"{v:,}", yfmt=lambda v: f"{v:,.0f}", W=440, H=330, legend_right=150)
            panels.append(f'<div class="xpanel"><div class="xt"><b>{what}, {dn}, K = {k}:</b> from {tot[n0]:,.0f} to {tot[sizes[-1]]:,.0f}, {n0:,} to {sizes[-1]:,} elements</div>{_svg(p)}</div>')
    cap = (f"Figure {num}. What the sweep counts in one repair, against the input’s size, at one fixed level: K = {k}, the level that repairs fastest at {andlist(f'{n:,}' for n in D.SIZES if D.fast[n] == k)} elements "
           f"(of the two choices, the K of the fastest repair). Log scales. Each line adds one counter to the one below it. The panels headed “thunk bodies run” stack the two engine counts the bench prints, misses and re-evaluations. "
           f"The panels headed “elements handled” stack the sort’s own two counters, the elements in leaves sorted again and the elements written into merged chunks. Faint guides: O(log n) (dotted) and O(n) (dashed), both drawn from the smallest size’s total. "
           f"Each counter is its mean over the 30 removals of each round of the K sweep (Table {tnum}). The bench does not print the engine’s puts, gets, forces or reuses, so this is not the whole stack of six (Figure {FIG['lt_cross']}b has all six, for the sort on the list tree). "
           f"Rust (release build, {D.build}), Adapton/adapton-rs run {', '.join(D.runs)}. Hover a point for that counter alone.")
    return f'<div id="figure-{num}"><div class="xgrid">{"".join(panels)}</div><p class="figcap">{cap}</p></div>'
def tab_sweep_counts(D, num, fnum):
    k = fixed_k(D); body = []
    for n in D.KSIZES:
        for d in ("one", "all"):
            c = sweep_counts(D.KROWS[n], k, d)
            body.append([f"{n:,}" if d == "one" else "", "#one" if d == "one" else "#all", f"{c['chunks']:,}", ms(c["repair"])] + [g1(c[nm]) for nm in ("misses", "reevals")] + [f"<b>{g1(c['misses'] + c['reevals'])}</b>"]
                        + [f"{c[nm]:,.0f}" for nm in ("leaf", "merged")] + [f"{100 * c['merged'] / n:.1f}%"])
    return table(["elements", "demand", "chunks", "a repair (median)", "misses", "re-evaluations", "thunk bodies run", "elements in leaves sorted again", "elements written into merged chunks", "merged elements, of the input"], body,
                 f"What a repair does at K = {k}, by size (Figure {fnum}): the counters the bench prints, each its mean over the 30 removals of each round of the K sweep; Rust (release build, {D.build}), Adapton/adapton-rs run {', '.join(D.runs)}. "
                 "The engine’s other four counts (puts, gets, forces, reuses) are not printed by this bench.", num)

# ---- section 3: the merge sort on the list tree, in Rust (adapton-consensus's bench-listtree run, its Rust rows)
LT_DIR = os.path.join(HERE, "data", f"listtree-{LT_RUN}")
LT_STANDIN = not os.path.exists(LT_DIR)
if LT_STANDIN: LT_DIR = os.path.join(ROOT, "096", "data", "listtree-49661060619")
LT = [r for r in json.load(open(os.path.join(LT_DIR, "summary.json"))) if r["impl"] == "rust"]
LT_ROWS = [r for r in (json.loads(l) for l in open(os.path.join(LT_DIR, "bench.jsonl")) if l.startswith("{")) if r["impl"] == "rust"]
LT_SIZES = sorted(set(r["n"] for r in LT)); LT_KS = sorted(set(r["k"] for r in LT_ROWS)); LT_K = LT_KS[0]
assert len(LT_KS) == 1, "the list-tree bench measured more than one K: the count-stack plot must choose one"
LT_ROUNDS = len(set(r["round"] for r in LT_ROWS if r["run"] == "bench"))
LT_EDITS = max(sum(1 for r in LT_ROWS if r["run"] == "counts" and r["mode"] == "sort-tree" and r["n"] == n and r["step"] != "first") for n in LT_SIZES)
CNAMES = ("puts", "gets", "forces", "misses", "reevals", "reuses")
CNAME = {"puts": "puts", "gets": "gets", "forces": "forces", "misses": "misses", "reevals": "re-evaluations", "reuses": "reuses"}
CCOL = {"puts": "#3d7be0", "gets": "#1aa39a", "forces": "#7b5cd6", "misses": "#d98b2b", "reevals": "#d0457a", "reuses": "#8a8f98"}
LMODE = {"tree": "the preparation step, edits on the tree", "list": "the preparation step, edits on the list", "sort-tree": "the merge sort, edits on the tree", "sort-list": "the merge sort, edits on the list"}
LT_COL = {"sort-tree": "#c2410c", "sort-list": "#c2410c", "tree": "#2563eb", "list": "#2563eb"}
def lt(mode, n): return next(r for r in LT if r["mode"] == mode and r["n"] == n)
def lt_first(r): return (r["inputTree_us"] + r["outputTree_us"]) / 1e3      # ms
def lt_step(r): return (r["edit_us"] + r["repair_us"]) / 1e3                # ms: an edit and its repair
def lt_native(r): return None if r.get("native_sort_us") is None else r["native_sort_us"] / 1e3
def lt_counts(mode, n):
    """the mean of each engine count over the counting run's edits (Performance mode)"""
    rs = [r for r in LT_ROWS if r["run"] == "counts" and r["mode"] == mode and r["n"] == n and r["step"] != "first"]
    return {c: st.mean(r[c] for r in rs) for c in CNAMES}
def lt_total(mode, n): return sum(lt_counts(mode, n).values())
def lt_cross(r):
    """the fewest edits after which Adapton's total (its first run, then an edit and a repair per edit) is no more than
    the native sort's (a sort of the input to start, and again after every edit); None if it never is"""
    nat, first, step = lt_native(r), lt_first(r), lt_step(r)
    if first <= nat: return 0
    return math.ceil((first - nat) / (nat - step)) if nat > step else None
# (the run's log: its checkout of impl/adapton-rs at this commit, by adapton-consensus's pins; adapton-consensus itself at CONS_SHA)
LT_SHA = "0f490c59095e6af158b29ab7768b3e3903592280"; CONS_SHA = "51e0b5c5d8d6bf64f2e3d5752f85c06c4edbd13b"
LT_BUILD = f"adapton-rs {LT_SHA[:10]}, build 3"

def fig_lt_spans(num):
    def series(what):
        ser = []
        for mode, dash, lab in (("sort-tree", "", "the merge sort, tree edits"), ("sort-list", "3 3", "the merge sort, list edits"), ("tree", "", "the preparation step, tree edits"), ("list", "3 3", "the preparation step, list edits")):
            pts = []
            for n in LT_SIZES:
                r = lt(mode, n); v = lt_step(r) if what == "step" else lt_first(r); nat = lt_native(lt("sort-tree", n))
                pts.append((n, v, f"Rust’s native sort of the input: {ms(nat)}, " + (f"{nat / v:.1f}× this" if nat >= v else f"this is {v / nat:.1f}× it")))
            ser.append((lab, LT_COL[mode], dash, pts))
        ser.append(("Rust’s native sort", "#707070", "8 4", [(n, lt_native(lt("sort-tree", n)), "the whole edited input sorted again") for n in LT_SIZES]))
        return ser
    a = plot("x", f"An edit and its repair against size, the list-tree program in Rust, K = {LT_K}", series("step"), "elements (log scale)", "an edit and its repair (log)", "",
             xlog=True, ylog=True, xticks=LT_SIZES, xfmt=lambda n: f"{n:,}", H=340, legend_right=230)
    b = plot("x", f"The first run against size, the list-tree program in Rust, K = {LT_K}", series("first"), "elements (log scale)", "the first run (log)", "",
             xlog=True, ylog=True, xticks=LT_SIZES, xfmt=lambda n: f"{n:,}", H=340, legend_right=230)
    cap = (f"Figure {num}. The list-tree program in Rust, K = {LT_K} ({LT_BUILD}), against the input’s size, log scales. (a) An edit and its repair, the spans <code>edit</code> + <code>repair</code>: red, the merge sort; blue, the preparation step alone; "
           f"solid, the edits made on the tree; dotted, on the list; grey dashes, Rust’s native sort of the whole edited input. (b) The first run, the spans <code>inputTree</code> + <code>outputTree</code>, and the same native sort. "
           f"Medians over {LT_EDITS} edits (removals and replacements of one element) in each of {LT_ROUNDS} rounds, Timing mode; adapton-consensus run {LT_RUN}. Hover a point for its numbers.")
    return f'<div id="figure-{num}"><p class="xsub">(a) An edit and its repair.</p>{_svg(a)}<p class="xsub">(b) The first run.</p>{_svg(b)}<p class="figcap">{cap}</p></div>'

def tab_lt_spans(num):
    body = []
    for n in LT_SIZES:
        for mode in ("tree", "list", "sort-tree", "sort-list"):
            r = lt(mode, n); nat = lt_native(r)
            body.append([f"{n:,}", LMODE[mode], ms(r["inputTree_us"] / 1e3), ms(r["outputTree_us"] / 1e3), ms(r["edit_us"] / 1e3), ms(r["repair_us"] / 1e3), ms(lt_step(r)),
                         ms(nat), "—" if nat is None else f"{nat / lt_step(r):.2f}×", f"{r['peak_mb']:,.0f} MB", f"{r['peak_mb'] * 1048576 / n:,.0f}"])
    return table(["elements", "program and edits", "inputTree", "outputTree", "edit", "repair", "an edit and its repair", "Rust’s native sort", "a native sort ÷ an edit and its repair", "peak memory", "peak bytes per element"], body,
                 f"The list-tree program’s timed spans in Rust, K = {LT_K} ({LT_BUILD}). <code>inputTree</code> and <code>outputTree</code> are the first run; <code>edit</code> and <code>repair</code> are medians over {LT_EDITS} edits in each of {LT_ROUNDS} rounds. "
                 f"The native sort is Rust’s own stable <code>sort</code> of the whole edited input (the merge sort’s rows only), timed after each step; below 1×, an edit and its repair cost more than sorting again. Peak memory is the process’s largest resident set. "
                 f"Timing mode; adapton-consensus run {LT_RUN}.", num)

def fig_lt_cross(num, tab):
    panels = []
    for n in LT_SIZES:
        r = lt("sort-tree", n); nat, first, step = lt_native(r), lt_first(r), lt_step(r)
        x = lt_cross(r)
        span = (2 * x if x else 200); stepx = max(1, span // 10); xs = list(range(0, span + 1, stepx))
        def note(e, nat=nat, first=first, step=step):
            d = (e + 1) * nat - (first + e * step)
            return f"{d:,.0f} ms ahead of the native sort" if d >= 0 else f"{-d:,.0f} ms behind the native sort"
        ser = [("native sort", "#707070", "8 4", [(e, (e + 1) * nat, "a whole sort to start, and one more per edit") for e in xs]),
               ("Adapton", LT_COL["sort-tree"], "", [(e, first + e * step, note(e)) for e in xs])]
        p = plot("x", f"Total time against edits, Rust, {n:,} elements, K = {LT_K}", ser, "edits", "total time", "", xticks=xs[::2], xfmt=lambda v: f"{v:,}", W=440, H=280, legend_right=96)
        head = (f"never ahead: an edit and its repair ({ms(step)}) cost more than a sort ({ms(nat)})" if x is None else "ahead from the start" if x == 0 else f"ahead after {x:,} edits")
        panels.append(f'<div class="xpanel"><div class="xt"><b>{n:,} elements:</b> {head}</div>{_svg(p)}</div>')
    stacks = []
    for mode in ("sort-tree", "sort-list"):
        run_tot = {n: 0.0 for n in LT_SIZES}; ser = []
        for c in CNAMES:
            pts = []
            for n in LT_SIZES:
                v = lt_counts(mode, n)[c]; run_tot[n] += v
                pts.append((n, run_tot[n], f"{CNAME[c]}: {v:,.1f} in one edit and its repair"))
            ser.append((("+ " if c != "puts" else "") + CNAME[c], CCOL[c], None, pts))
        n0 = LT_SIZES[0]; t0 = run_tot[n0]
        ser.append(("O(log n)", "var(--muted)", "2 5", [(n, t0 * math.log2(n) / math.log2(n0)) for n in LT_SIZES]))
        ser.append(("O(n)", "var(--muted)", "9 5", [(n, t0 * n / n0) for n in LT_SIZES]))
        p = plot("x", f"The engine's counts in one repair against size, {LMODE[mode]}, K = {LT_K}", ser, "elements (log scale)", "counts in one edit and its repair, stacked (log)", "", xlog=True, ylog=True,
                 xticks=LT_SIZES, xfmt=lambda v: f"{v:,}", yfmt=lambda v: f"{v:,.0f}", W=440, H=330, legend_right=118)
        stacks.append(f'<div class="xpanel"><div class="xt"><b>{LMODE[mode]}, K = {LT_K}:</b> from {t0:,.0f} to {run_tot[LT_SIZES[-1]]:,.0f} counts, {n0:,} to {LT_SIZES[-1]:,} elements</div>{_svg(p)}</div>')
    cap = (f"Figure {num}. The merge sort on the list tree in Rust, K = {LT_K} (the only K this run measured, so neither the K that pays soonest nor the K that repairs fastest by any test here), {LT_BUILD}, adapton-consensus run {LT_RUN}. "
           f"(a) The crossover, one panel per size, edits on the tree: total time against the number of edits, linear scales. Rust’s native sort (dashed) sorts the input once to start and again after every edit, so its line rises by a whole sort per edit. "
           f"Adapton’s line starts at its first run (<code>inputTree</code> + <code>outputTree</code>) and rises by one <code>edit</code> + <code>repair</code> per edit. Where Adapton’s line passes under the native sort’s, its first run has paid for itself; each panel’s heading says after how many edits (Table {tab}). "
           f"(b) The count-stack plot: the engine’s six counts in one edit and its repair, against the input’s size, log scales. Each line adds one counter to those below it, so the top line is the total. "
           f"Faint guides: O(log n) (dotted) and O(n) (dashed), both drawn from the smallest size’s total. Each counter is its mean over the {LT_EDITS} edits of the counting run, Performance mode. Hover a point for that counter alone.")
    return (f'<div id="figure-{num}"><p class="xsub">(a) The crossover: total time against edits.</p><div class="xgrid">{"".join(panels)}</div>'
            f'<p class="xsub">(b) The engine’s counts in one edit and its repair, stacked, against size (K = {LT_K}).</p><div class="xgrid">{"".join(stacks)}</div><p class="figcap">{cap}</p></div>')

def tab_lt_cross(num, fig):
    body = []
    for n in LT_SIZES:
        for mode in ("sort-tree", "sort-list"):
            r = lt(mode, n); x = lt_cross(r); nat, first, step = lt_native(r), lt_first(r), lt_step(r); cs = lt_counts(mode, n)
            body.append([f"{n:,}", "tree" if mode == "sort-tree" else "list", ms(first), ms(step), ms(nat), f"{nat / step:.2f}×", "<b>never</b>" if x is None else f"<b>{x:,}</b>"]
                        + [g1(cs[c]) for c in CNAMES] + [f"<b>{g1(sum(cs.values()))}</b>"])
    return table(["elements", "edits on", "first run", "an edit and its repair", "Rust’s native sort", "a sort ÷ an edit and its repair", "edits to break even"] + [CNAME[c] for c in CNAMES] + ["all six"], body,
                 f"The crossover of the merge sort on the list tree in Rust against Rust’s native sort (Figure {fig}a), K = {LT_K}, {LT_BUILD}: the fewest edits after which Adapton’s total, its first run and then an edit and a repair per edit, is no more than the native sort’s, "
                 f"a sort to start and again after every edit. “never”: an edit and its repair cost more than a sort. The last seven columns are the engine’s counts in one edit and its repair (Figure {fig}b): cells and thunks put, cell reads, thunk forces, "
                 f"thunk bodies run for want of a result, thunk bodies run again because an input changed, and forces answered from a cached result; each its mean over the {LT_EDITS} edits of the counting run (Performance mode). Times as in Table {num - 1}; adapton-consensus run {LT_RUN}.", num)

def side_rows(D):
    """the two sorts where their sizes overlap: (n, label, first, repair, thunk bodies, six counts or None, elements handled or None, baseline name, baseline, cross vs own, cross vs native)"""
    out = []
    for n in [n for n in D.SIZES if n in LT_SIZES]:
        nat = lt_native(lt("sort-tree", n))
        for which, d in (("a", "all"), ("a", "one"), ("b", "all")):
            k = (D.fast if which == "a" else D.soon)[n]
            if which == "b" and k == D.fast[n]: continue
            c = D.c(n, which, d)
            if not c: continue
            xs = [x for r in D.NS[n]["rows"] if r["K"] == k and r.get("frac") == d for x in r["counts"][1:]]
            runs = st.mean(x[0] + x[1] for x in xs); elems = st.mean(x[2] + x[3] for x in xs)
            xn = (0 if c["build"] <= nat else math.ceil((c["build"] - nat) / (nat - c["repair"]))) if nat > c["repair"] else None
            out.append({"n": n, "label": f"this report’s sort (report 92’s), K = {k}, demand {'#all' if d == 'all' else '#one'}", "tag": f"{which}_{d}", "first": c["build"], "repair": c["repair"], "runs": runs, "six": None, "elems": elems,
                        "base": "the plain sort (a merge sort written out in the bench)", "basev": c["plain"], "cross": cr(c["cross"]), "xnat": xn, "nat": nat})
        for mode in ("sort-tree", "sort-list"):
            r = lt(mode, n); cs = lt_counts(mode, n); x = lt_cross(r)
            out.append({"n": n, "label": f"the sort on the list tree, K = {LT_K}, edits on the {'tree' if mode == 'sort-tree' else 'list'}, whole output", "tag": mode, "first": lt_first(r), "repair": lt_step(r), "runs": cs["misses"] + cs["reevals"],
                        "six": sum(cs.values()), "elems": None, "base": "Rust’s native sort", "basev": lt_native(r), "cross": "never" if x is None else f"{x:,}", "xnat": x, "nat": lt_native(r)})
    return out
def tab_side(D, num):
    body = [[f"{s['n']:,}", s["label"], ms(s["first"]), f"<b>{ms(s['repair'])}</b>", g1(s["runs"]), "not printed" if s["six"] is None else g1(s["six"]), "not counted" if s["elems"] is None else f"{s['elems']:,.0f}",
             s["base"], ms(s["basev"]), f"{s['basev'] / s['repair']:.1f}×", s["cross"], "never" if s["xnat"] is None else f"{s['xnat']:,}"] for s in side_rows(D)]
    return table(["elements", "the sort", "first run", "a repair", "thunk bodies run in a repair (misses + re-evaluations)", "all six engine counts in a repair", "elements sorted again or merged in a repair",
                  "its from-scratch baseline", "the baseline’s time", "baseline ÷ a repair", "edits to break even against its baseline", "edits to break even against Rust’s native sort"], body,
                 f"The two merge sorts side by side where their sizes overlap, Rust. This report’s sort: {D.build}, Adapton/adapton-rs run {', '.join(D.runs)}, a repair is one removal and the demanded tree forced again (median), counts are means over the sweep’s removals. "
                 f"The sort on the list tree: {LT_BUILD}, adapton-consensus run {LT_RUN}, a repair is <code>edit</code> + <code>repair</code>. The two ran in different jobs, on different runners, with different edits (removals alone; removals and replacements) and different baselines, "
                 f"so read the times as orders of magnitude. The last column sets each against the same thing, Rust’s native sort as the list-tree run timed it ({ms(lt_native(lt('sort-tree', [n for n in D.SIZES if n in LT_SIZES][0])))}): for this report’s sort that is a figure from two jobs.", num) if body else ""

# ---- the prose's numbers: every figure in the text comes from here
def numbers(D, p=""):
    N, RAW = {}, {}
    for n in D.SIZES:
        g = D.NS[n]; t = f"{p}n{n // 1000}k"
        N[f"{t}_ka"], N[f"{t}_kb"] = str(D.fast[n]), str(D.soon[n])
        for which in ("a", "b"):
            for d, dn in (("one", "one"), ("frac:0.02", "f02"), ("frac:0.1", "f1"), ("frac:0.25", "f25"), ("frac:0.5", "f5"), ("all", "all")):
                c = D.c(n, which, d)
                if not c: continue
                q = f"{t}_{which}_{dn}"
                N[q + "_over"] = f"{c['over']:.2f}"; N[q + "_rep"] = ms(c["repair"]); N[q + "_cross"] = cr(c["cross"]); N[q + "_first"] = ms(c["build"])
                N[q + "_speed"] = f"{c['plain'] / c['repair']:.1f}"; N[q + "_chunks"] = f"{c['chunks']:,}"; N[q + "_elems"] = f"{c['elems']:,.0f}" if c.get("elems") is not None else "—"
                N[q + "_evals"] = f"{c['evals']:,.0f}"
                RAW[(n, which, dn)] = c
        N[f"{t}_plain"] = ms(D.plain(n))
        for which, k in (("a", D.fast[n]), ("b", D.soon[n])):
            c = (g.get("MC") or {}).get(k)
            if c:
                q = f"{t}_min_{which}"
                N[q + "_tree"] = f"{c['build'] / c['ptmin']:.1f}"; N[q + "_xscan"] = cr(c["cross_scan"]); N[q + "_xtree"] = cr(c["cross_rec"]); N[q + "_rep"] = ms(c["repair"]); N[q + "_first"] = ms(c["build"])
                N[q + "_scan"] = ms(c["pmin"]); N[q + "_ptmin"] = ms(c["ptmin"]); N[q + "_rep_scan"] = f"{c['repair'] / c['pmin']:.1f}"; N[q + "_evals"] = f"{c['evals']:,.0f}"
                RAW[(n, "min", which)] = c
        k = D.fast[n]; a = g["C"].get((k, "all"))
        for d, dn in (("one", "one"), ("frac:0.1", "f1"), ("all", "all")):
            c = g["C"].get((k, d))
            if c and c.get("plazy") and a:
                N[f"{t}_z_{dn}_lazy"] = ms(c["plazy"]); N[f"{t}_z_{dn}_ab"] = f"{a['plazy'] / c['plazy']:.1f}"; N[f"{t}_z_{dn}_bd"] = f"{c['plazy'] / c['repair']:.1f}"
                N[f"{t}_z_{dn}_cd"] = f"{a['repair'] / c['repair']:.1f}"; N[f"{t}_z_{dn}_x"] = cr(c["cross_lazy"]); N[f"{t}_z_{dn}_a"] = ms(c["ptsort"])
                N[f"{t}_z_{dn}_named"] = f"{c['plazy'] / c['ptsort']:.1f}"
                RAW[(n, "z", dn)] = (a, c)
        for name, mn in zip(MEM_ARMS, ("plain", "one", "all", "least")):
            x = mem_growth(D, n, name)
            if x is not None: N[f"{t}_mem_{mn}"] = f"{max(0.0, x):.3f}"; RAW[(n, "mem", mn)] = max(0.0, x)
        r = D.rss(n)
        if r: N[f"{t}_rss"] = f"{r:,.0f} MB"; N[f"{t}_rss_per"] = f"{r * 1048576 / n:,.0f}"; RAW[(n, "rss")] = r
    S = D.SIZES
    def rng(key, vals, fmt):
        vals = [v for v in vals]
        if not vals: return
        if any(v is None for v in vals): N[p + key + "_hi"] = "never"; vals = [v for v in vals if v is not None]
        else: N[p + key + "_hi"] = fmt(max(vals))
        if vals: N[p + key + "_lo"] = fmt(min(vals)); N.setdefault(p + key + "_hi_finite", fmt(max(vals)))
    for which in ("a", "b"):
        for dn in ("one", "all"):
            cs = [RAW[(n, which, dn)] for n in S if (n, which, dn) in RAW]
            rng(f"{which}_{dn}_cross", [c["cross"] for c in cs], cr); rng(f"{which}_{dn}_over", [c["over"] for c in cs], lambda v: f"{v:.2f}")
            rng(f"{which}_{dn}_speed", [c["plain"] / c["repair"] for c in cs], lambda v: f"{v:.1f}"); rng(f"{which}_{dn}_rep", [c["repair"] for c in cs], ms)
            pairs = [(n, RAW[(n, which, dn)]["repair"]) for n in S if (n, which, dn) in RAW]
            if len(pairs) > 1 and expo(pairs) is not None: N[f"{p}{which}_{dn}_rep_exp"] = f"{expo(pairs):.2f}"; N[f"{p}{which}_{dn}_rep_x"] = f"{pairs[-1][1] / pairs[0][1]:.1f}"
    if len(S) > 1:
        N[p + "plain_exp"] = f"{expo([(n, D.plain(n)) for n in S]):.2f}"; N[p + "plain_x"] = f"{D.plain(S[-1]) / D.plain(S[0]):.1f}"; N[p + "size_x"] = f"{S[-1] / S[0]:.0f}"
        N[p + "n_lo"] = f"{S[0]:,}"; N[p + "n_hi"] = f"{S[-1]:,}"
        rs = [(n, RAW[(n, "rss")]) for n in S if (n, "rss") in RAW]
        if len(rs) > 1: N[p + "rss_exp"] = f"{expo(rs):.2f}"; N[p + "rss_x"] = f"{rs[-1][1] / rs[0][1]:.1f}"
        rng("rss_per", [RAW[(n, "rss")] * 1048576 / n for n in S if (n, "rss") in RAW], lambda v: f"{v:,.0f}")
        for mn in ("plain", "one", "all", "least"):
            rng(f"mem_{mn}", [RAW[(n, "mem", mn)] for n in S if (n, "mem", mn) in RAW], lambda v: f"{v:.3f}")
        m = [(n, RAW[(n, "mem", "all")]) for n in S if (n, "mem", "all") in RAW and RAW[(n, "mem", "all")] > 0]
        if len(m) > 1: N[p + "mem_all_x"] = f"{m[-1][1] / m[0][1]:.1f}"; N[p + "mem_all_exp"] = f"{expo(m):.2f}"
    for dn in ("one", "f1", "all"):
        zs = [RAW[(n, "z", dn)] for n in S if (n, "z", dn) in RAW]
        rng(f"z_{dn}_ab", [a["plazy"] / c["plazy"] for a, c in zs], lambda v: f"{v:.1f}"); rng(f"z_{dn}_bd", [c["plazy"] / c["repair"] for a, c in zs], lambda v: f"{v:.1f}")
        rng(f"z_{dn}_cd", [a["repair"] / c["repair"] for a, c in zs], lambda v: f"{v:.1f}"); rng(f"z_{dn}_x", [c["cross_lazy"] for a, c in zs], cr)
        rng(f"z_{dn}_named", [c["plazy"] / c["ptsort"] for a, c in zs], lambda v: f"{v:.1f}")
    ms_ = [RAW[(n, "min", "a")] for n in S if (n, "min", "a") in RAW]
    rng("min_a_tree", [c["build"] / c["ptmin"] for c in ms_], lambda v: f"{v:.1f}"); rng("min_a_rep_scan", [c["repair"] / c["pmin"] for c in ms_], lambda v: f"{v:.1f}")
    rng("min_a_xscan", [c["cross_scan"] for c in ms_], cr); rng("min_a_xtree", [c["cross_rec"] for c in ms_], cr)
    N[p + "ka_list"] = ", ".join(f"K = {D.fast[n]} at {n:,}" for n in S); N[p + "kb_list"] = ", ".join(f"K = {D.soon[n]} at {n:,}" for n in S)
    N[p + "k_same"] = andlist(f"{n:,}" for n in S if D.fast[n] == D.soon[n]); N[p + "k_differ"] = andlist(f"{n:,}" for n in S if D.fast[n] != D.soon[n])
    N[p + "sizes"] = andlist(f"{n:,}" for n in S); N[p + "sha"] = D.sha[:10]; N[p + "runs"] = ", ".join(D.runs)
    return N, RAW

NUM, RAWN = numbers(NEW)
_o, RAWO = numbers(OLD, "old_"); NUM.update(_o)
for _D, _p in ((NEW, ""), (OLD, "old_")):
    NUM[_p + "ka_lo"], NUM[_p + "ka_hi"] = str(min(_D.fast.values())), str(max(_D.fast.values())); NUM[_p + "kb_lo"], NUM[_p + "kb_hi"] = str(min(_D.soon.values())), str(max(_D.soon.values()))
    NUM[_p + "k_swept"] = ", ".join(str(k) for k in sorted({k for n in _D.KSIZES for k, _ in _D.KT[n]}))
    NUM[_p + "k_swept_lo"] = str(min(k for n in _D.KSIZES for k, _ in _D.KT[n]))
    NUM[_p + "ka_edge"] = andlist(f"{n:,}" for n in _D.SIZES if _D.fast[n] == min(k for k, _ in _D.KT[n]))
    for n in _D.KSIZES:
        for (k, d), c in _D.KT[n].items():
            if not c: continue
            q = f"{_p}kt_n{n // 1000}k_k{k}_{d}"
            NUM[q + "_rep"] = ms(c["repair"]); NUM[q + "_over"] = f"{c['over']:.2f}"; NUM[q + "_cross"] = cr(c["cross"]); NUM[q + "_chunks"] = f"{c['chunks']:,}"; NUM[q + "_first"] = ms(c["build"])
# how far a cell measured twice in the new run (its K sweep, and its sweep at the tuned levels) differs
_tn = [abs(NEW.KT[n][(k, d)]["repair"] / NEW.NS[n]["C"][(k, d)]["repair"] - 1) for n in NEW.SIZES for k in (NEW.fast[n], NEW.soon[n]) for d in ("one", "all") if NEW.KT[n].get((k, d)) and NEW.NS[n]["C"].get((k, d))]
if _tn: NUM["tune_noise_max"] = f"{100 * max(_tn):.0f}%"; NUM["tune_noise_med"] = f"{100 * st.median(_tn):.0f}%"
NUM["machine_new"] = NEW.NS[NEW.SIZES[0]]["META"].get("machine", "").split(",")[0]; NUM["machine_old"] = OLD.NS[OLD.SIZES[0]]["META"].get("machine", "").split(",")[0]
NUM["missing"] = ", ".join(f"{n:,}" for n in PLANNED if n not in NEW.SIZES) or "none"
# the new run against the first published one, size by size, each at its own fastest-repairing K
BOTH = [n for n in NEW.SIZES if n in OLD.SIZES]
def _cmp():
    N = {}; f2 = lambda v: f"{v:.2f}"
    acc = {}
    for n in BOTH:
        t = f"n{n // 1000}k"
        for dn in ("one", "all"):
            a, b = RAWN.get((n, "a", dn)), RAWO.get((n, "a", dn))
            if not a or not b: continue
            for nm, v in (("rep", a["repair"] / b["repair"]), ("first", a["build"] / b["build"]), ("over", a["over"] / b["over"]), ("plain", a["plain"] / b["plain"]),
                          ("repn", (a["repair"] / a["plain"]) / (b["repair"] / b["plain"]))):
                N[f"cmp_{t}_{dn}_{nm}"] = f2(v); acc.setdefault((dn, nm), []).append(v)
        for nm, kk in (("rss", (n, "rss")), ("mem_all", (n, "mem", "all")), ("mem_one", (n, "mem", "one"))):
            if RAWN.get(kk) and RAWO.get(kk): N[f"cmp_{t}_{nm}"] = f2(RAWN[kk] / RAWO[kk]); acc.setdefault(("", nm), []).append(RAWN[kk] / RAWO[kk])
    for (dn, nm), vs in acc.items():
        q = f"cmp_{dn + '_' if dn else ''}{nm}"; N[q + "_lo"] = f2(min(vs)); N[q + "_hi"] = f2(max(vs))
    return N
NUM.update(_cmp())

# ... and at one level both runs swept (their K sweeps), so the engine alone differs
def common_k():
    ks = None
    for n in BOTH:
        s = {k for (k, d), c in NEW.KT[n].items() if c and c["chunks"] > 1} & {k for (k, d), c in OLD.KT[n].items() if c and c["chunks"] > 1}
        ks = s if ks is None else ks & s
    return sorted(ks or [])
CK = 12 if 12 in common_k() else (common_k() or [None])[0]
def krss(D, n, k):
    rs = [r["rss_kb"] for r in D.KROWS[n] if r["K"] == k and r.get("frac") == "all" and r.get("rss_kb")]
    return st.median(rs) / 1024 if rs else None
def has_k(n, k): return all(D.KT[n].get((k, d)) and D.KT[n][(k, d)]["chunks"] > 1 for D in (NEW, OLD) for d in ("one", "all"))
LOWK = min((k for k in {k for n in BOTH for k, _ in NEW.KT[n]} if any(has_k(n, k) for n in BOTH)), default=None)   # the lowest level both runs swept anywhere
def _cmpk(K, pfx):
    sizes = [n for n in BOTH if has_k(n, K)]
    N = {pfx + "k": str(K), pfx + "sizes": andlist(f"{n:,}" for n in sizes), pfx + "n_lo": f"{sizes[0]:,}", pfx + "n_hi": f"{sizes[-1]:,}"}; acc = {}
    for n in sizes:
        t = f"{pfx}n{n // 1000}k"
        for d in ("one", "all"):
            a, b = NEW.KT[n][(K, d)], OLD.KT[n][(K, d)]
            for nm, v in (("rep", a["repair"] / b["repair"]), ("first", a["build"] / b["build"]), ("over", a["over"] / b["over"]), ("plain", a["plain"] / b["plain"])):
                N[f"{t}_{d}_{nm}"] = f"{v:.2f}"; acc.setdefault((d, nm), []).append(v)
            N[f"{t}_{d}_rep_new"] = ms(a["repair"]); N[f"{t}_{d}_rep_old"] = ms(b["repair"]); N[f"{t}_{d}_cross_new"] = cr(a["cross"]); N[f"{t}_{d}_cross_old"] = cr(b["cross"])
            acc.setdefault((d, "cross_new"), []).append(a["cross"]); acc.setdefault((d, "cross_old"), []).append(b["cross"])
        ra, rb = krss(NEW, n, K), krss(OLD, n, K)
        if ra and rb: N[f"{t}_rss"] = f"{ra / rb:.2f}"; acc.setdefault(("all", "rss"), []).append(ra / rb)
    for (d, nm), vs in acc.items():
        if nm.startswith("cross"):
            fin = [v for v in vs if v is not None]
            N[f"{pfx}{d}_{nm}_lo"] = cr(min(fin)) if fin else "never"; N[f"{pfx}{d}_{nm}_hi"] = "never" if len(fin) < len(vs) else cr(max(fin))
        else: N[f"{pfx}{d}_{nm}_lo"] = f"{min(vs):.2f}"; N[f"{pfx}{d}_{nm}_hi"] = f"{max(vs):.2f}"; N[f"{pfx}{d}_{nm}_inv_lo"] = f"{1 / max(vs):.1f}"; N[f"{pfx}{d}_{nm}_inv_hi"] = f"{1 / min(vs):.1f}"
    return N
CMPKS = [(k, p) for k, p in ((LOWK, "cmpl_"), (CK, "cmpk_")) if k is not None]
for _k, _p in CMPKS: NUM.update(_cmpk(_k, _p))
def tab_cmp_k(num):
    body = []
    for K, pfx in CMPKS:
        for n in [n for n in BOTH if has_k(n, K)]:
            for D, lab in ((OLD, "first published (build 1)"), (NEW, "now (build 2)")):
                o, a = D.KT[n][(K, "one")], D.KT[n][(K, "all")]; r = krss(D, n, K)
                body.append([f"<b>{K}</b>" if D is OLD else "", f"{n:,}" if D is OLD else "", lab, f"{a['chunks']:,}", ms(a["plain"]), ms(o["build"]), ms(a["build"]), f"{o['over']:.2f}", f"{a['over']:.2f}", ms(o["repair"]), ms(a["repair"]), f"{a['plain'] / a['repair']:.1f}×", cr(o["cross"]), cr(a["cross"]), "—" if r is None else f"{r:,.0f} MB"])
            t = f"{pfx}n{n // 1000}k"
            body.append(["", "", "<b>now ÷ first published</b>", "", NUM[t + "_all_plain"], NUM[t + "_one_first"], f"<b>{NUM[t + '_all_first']}</b>", NUM[t + "_one_over"], NUM[t + "_all_over"], f"<b>{NUM[t + '_one_rep']}</b>", f"<b>{NUM[t + '_all_rep']}</b>", "", "", "", NUM.get(t + "_rss", "—")])
    return table(["K", "elements", "", "chunks", "plain sort", "first run, #one", "first run, #all", "overhead, #one", "overhead, #all", "repair, #one", "repair, #all", "plain sort ÷ repair, #all", "crossover, #one", "crossover, #all", "resident memory after the first run, #all"], body,
                 f"The same level in both builds, from each run’s K sweep (two demands, 3 rounds of 30 removals), at {' and '.join(f'K = {k}' for k, _ in CMPKS)}, wherever both runs swept the level: build 1 (adapton-rs <code>{OLD.sha[:10]}</code>, {NUM['machine_old']}) and build 2 (adapton-rs <code>{NEW.sha[:10]}</code>, {NUM['machine_new']}). "
                 "The program, the input and the chunks are the same, so the ratio rows are the engine’s change, less what the runners differ by (the plain sort’s column). One run of each build.", num)
# the sweep's counts at the fixed K
FIXK = fixed_k(NEW)
if FIXK is not None and len(NEW.KSIZES) > 1:
    NUM["fixk"] = str(FIXK); NUM["fixk_sizes"] = andlist(f"{n:,}" for n in NEW.SIZES if NEW.fast[n] == FIXK)
    NUM["kn_lo"] = f"{NEW.KSIZES[0]:,}"; NUM["kn_hi"] = f"{NEW.KSIZES[-1]:,}"; NUM["kn_x"] = f"{NEW.KSIZES[-1] / NEW.KSIZES[0]:.0f}"
    NUM["kn_log_x"] = f"{math.log2(NEW.KSIZES[-1]) / math.log2(NEW.KSIZES[0]):.2f}"
    for d in ("one", "all"):
        cs = [(n, sweep_counts(NEW.KROWS[n], FIXK, d)) for n in NEW.KSIZES]
        for nm, f in (("runs", lambda c: c["misses"] + c["reevals"]), ("elems", lambda c: c["leaf"] + c["merged"]), ("merged", lambda c: c["merged"]), ("leaf", lambda c: c["leaf"]), ("time", lambda c: c["repair"])):
            v = [(n, f(c)) for n, c in cs]
            NUM[f"fx_{d}_{nm}_lo"] = ms(v[0][1]) if nm == "time" else f"{v[0][1]:,.0f}"; NUM[f"fx_{d}_{nm}_hi"] = ms(v[-1][1]) if nm == "time" else f"{v[-1][1]:,.0f}"
            e = expo(v)
            if e is not None: NUM[f"fx_{d}_{nm}_exp"] = f"{e:.2f}"; NUM[f"fx_{d}_{nm}_x"] = f"{v[-1][1] / v[0][1]:.1f}"
        NUM[f"fx_{d}_merged_share_lo"] = f"{100 * cs[0][1]['merged'] / cs[0][0]:.1f}%"; NUM[f"fx_{d}_merged_share_hi"] = f"{100 * cs[-1][1]['merged'] / cs[-1][0]:.1f}%"
        NUM[f"fx_{d}_chunks_lo"] = f"{cs[0][1]['chunks']:,}"; NUM[f"fx_{d}_chunks_hi"] = f"{cs[-1][1]['chunks']:,}"
# the list tree's numbers
def lt_numbers():
    N = {"lt_run": LT_RUN, "lt_k": str(LT_K), "lt_chunk": str(2 ** LT_K), "lt_edits": str(LT_EDITS), "lt_rounds": str(LT_ROUNDS), "lt_n_lo": f"{LT_SIZES[0]:,}", "lt_n_hi": f"{LT_SIZES[-1]:,}",
         "lt_n_x": f"{LT_SIZES[-1] / LT_SIZES[0]:.0f}", "lt_log_x": f"{math.log2(LT_SIZES[-1]) / math.log2(LT_SIZES[0]):.2f}", "lt_sizes": ", ".join(f"{n:,}" for n in LT_SIZES)}
    for mode, tag in (("sort-tree", "st"), ("sort-list", "sl"), ("tree", "t"), ("list", "l")):
        rs = [lt(mode, n) for n in LT_SIZES]
        N[f"lt_{tag}_rep_lo"] = ms(lt_step(rs[0])); N[f"lt_{tag}_rep_hi"] = ms(lt_step(rs[-1])); N[f"lt_{tag}_rep_x"] = f"{lt_step(rs[-1]) / lt_step(rs[0]):.1f}"
        N[f"lt_{tag}_rep_exp"] = f"{expo([(r['n'], lt_step(r)) for r in rs]):.2f}"
        N[f"lt_{tag}_first_lo"] = ms(lt_first(rs[0])); N[f"lt_{tag}_first_hi"] = ms(lt_first(rs[-1])); N[f"lt_{tag}_first_exp"] = f"{expo([(r['n'], lt_first(r)) for r in rs]):.2f}"
        N[f"lt_{tag}_peak_lo"] = f"{rs[0]['peak_mb']:,.0f} MB"; N[f"lt_{tag}_peak_hi"] = f"{rs[-1]['peak_mb']:,.0f} MB"
        per = [r["peak_mb"] * 1048576 / r["n"] for r in rs]; N[f"lt_{tag}_per_lo"] = f"{min(per):,.0f}"; N[f"lt_{tag}_per_hi"] = f"{max(per):,.0f}"
        tot = [(n, lt_total(mode, n)) for n in LT_SIZES]
        N[f"lt_{tag}_tot_lo"] = f"{tot[0][1]:,.0f}"; N[f"lt_{tag}_tot_hi"] = f"{tot[-1][1]:,.0f}"; N[f"lt_{tag}_tot_x"] = f"{tot[-1][1] / tot[0][1]:.1f}"; N[f"lt_{tag}_tot_exp"] = f"{expo(tot):.2f}"
        N[f"lt_{tag}_log_guide"] = f"{tot[0][1] * math.log2(LT_SIZES[-1]) / math.log2(LT_SIZES[0]):,.0f}"; N[f"lt_{tag}_lin_guide"] = f"{tot[0][1] * LT_SIZES[-1] / LT_SIZES[0]:,.0f}"
        first = [sum(lt(mode, n)["first_counts"][c] for c in CNAMES) / n for n in LT_SIZES]; N[f"lt_{tag}_first_per_lo"] = f"{min(first):.1f}"; N[f"lt_{tag}_first_per_hi"] = f"{max(first):.1f}"
        for c in CNAMES:
            v = [lt_counts(mode, n)[c] for n in LT_SIZES]
            N[f"lt_{tag}_{c}_lo"] = g1(v[0]); N[f"lt_{tag}_{c}_hi"] = g1(v[-1]); N[f"lt_{tag}_{c}_x"] = f"{v[-1] / v[0]:.1f}"
            for n, x in zip(LT_SIZES, v): N[f"lt_{tag}_{c}_n{n // 1000}k"] = g1(x)
        rest = [lt_total(mode, n) - lt_counts(mode, n)["reuses"] for n in LT_SIZES]
        N[f"lt_{tag}_rest_lo"] = f"{rest[0]:,.0f}"; N[f"lt_{tag}_rest_hi"] = f"{rest[-1]:,.0f}"; N[f"lt_{tag}_rest_x"] = f"{rest[-1] / rest[0]:.1f}"
        N[f"lt_{tag}_reuse_share_lo"] = f"{100 * lt_counts(mode, LT_SIZES[0])['reuses'] / tot[0][1]:.0f}%"; N[f"lt_{tag}_reuse_share_hi"] = f"{100 * lt_counts(mode, LT_SIZES[-1])['reuses'] / tot[-1][1]:.0f}%"
        if rs[0].get("native_sort_us") is not None:
            sp = [lt_native(r) / lt_step(r) for r in rs]; N[f"lt_{tag}_speed_lo"] = f"{min(sp):.2f}"; N[f"lt_{tag}_speed_hi"] = f"{max(sp):.2f}"
            N[f"lt_{tag}_nat_lo"] = ms(lt_native(rs[0])); N[f"lt_{tag}_nat_hi"] = ms(lt_native(rs[-1])); N[f"lt_{tag}_nat_exp"] = f"{expo([(r['n'], lt_native(r)) for r in rs]):.2f}"
            cx = [(lt_cross(r), r["n"]) for r in rs]; have = [c for c, _ in cx if c is not None]
            N[f"lt_{tag}_cross_lo"] = f"{min(have):,}" if have else "never"; N[f"lt_{tag}_cross_hi"] = f"{max(have):,}" if have else "never"
            N[f"lt_{tag}_never"] = andlist(f"{n:,}" for c, n in cx if c is None); N[f"lt_{tag}_pays"] = andlist(f"{n:,}" for c, n in cx if c is not None)
            for r in rs:
                q = f"lt_{tag}_n{r['n'] // 1000}k"; x = lt_cross(r)
                N[q + "_cross"] = "never" if x is None else f"{x:,}"; N[q + "_rep"] = ms(lt_step(r)); N[q + "_nat"] = ms(lt_native(r)); N[q + "_first"] = ms(lt_first(r)); N[q + "_speed"] = f"{lt_native(r) / lt_step(r):.2f}"
                N[q + "_first_nat"] = f"{lt_first(r) / lt_native(r):,.0f}"; N[q + "_tot"] = f"{lt_total(mode, r['n']):,.0f}"; N[q + "_peak"] = f"{r['peak_mb']:,.0f} MB"
    return N
NUM.update(lt_numbers())
SIDE = side_rows(NEW)
for s in SIDE:
    q = f"side_n{s['n'] // 1000}k_{s['tag'].replace('-', '_')}"
    NUM[q + "_rep"] = ms(s["repair"]); NUM[q + "_first"] = ms(s["first"]); NUM[q + "_runs"] = g1(s["runs"]); NUM[q + "_base"] = ms(s["basev"]); NUM[q + "_speed"] = f"{s['basev'] / s['repair']:.1f}"
    NUM[q + "_cross"] = s["cross"]; NUM[q + "_xnat"] = "never" if s["xnat"] is None else f"{s['xnat']:,}"; NUM[q + "_nat"] = ms(s["nat"])
    if s["elems"] is not None: NUM[q + "_elems"] = f"{s['elems']:,.0f}"
    if s["six"] is not None: NUM[q + "_six"] = g1(s["six"])
if SIDE:
    NUM["side_lt_chunks"] = f"{SIDE[0]['n'] // 2 ** LT_K:,}"
    by = {s["tag"]: s for s in SIDE if s["n"] == SIDE[0]["n"]}; NUM["side_n"] = f"{SIDE[0]['n']:,}"
    if "a_all" in by and "sort-tree" in by:
        NUM["side_rep_x"] = f"{by['a_all']['repair'] / by['sort-tree']['repair']:.1f}"; NUM["side_first_x"] = f"{by['sort-tree']['first'] / by['a_all']['first']:.1f}"
        NUM["side_runs_x"] = f"{by['sort-tree']['runs'] / by['a_all']['runs']:.1f}"; NUM["side_plain_nat"] = f"{by['a_all']['basev'] / by['a_all']['nat']:.1f}"
        NUM["side_one_rep_x"] = f"{by['sort-tree']['repair'] / by['a_one']['repair']:.1f}" if "a_one" in by else "—"

# ---- figure and table numbers: the first published ones are fixed; new ones follow; appendix B's come last
FIG = {"demand": 1, "scaling": 10, "min": 11, "mem": 12, "counts": 13, "lt_spans": 14, "lt_cross": 15, "old_scaling": 16}
TAB = {"scaling": 13, "2x2": 14, "min": 15, "mem": 16, "sources": 17, "builds": 18, "counts": 19, "lt_spans": 20, "lt_cross": 21, "side": 22,
       "moved": 23, "cmp": 24, "cmp_k": 25, "old_scaling": 30, "old_2x2": 31, "old_min": 32, "old_mem": 33, "old_sources": 34}
for i, n in enumerate(PLANNED):
    FIG[f"n{n}_a"], FIG[f"n{n}_b"] = 2 + 2 * i, 3 + 2 * i
    TAB[f"n{n}_tune"], TAB[f"n{n}_a"], TAB[f"n{n}_b"] = 1 + 3 * i, 2 + 3 * i, 3 + 3 * i
    TAB[f"old_n{n}_tune"] = 26 + i
NUM.update({"F_" + k: str(v) for k, v in FIG.items()}); NUM.update({"T_" + k: str(v) for k, v in TAB.items()})
NUM["new_run"] = NEW_RUN; NUM["old_dir"] = "094/first-published/"; NUM["new_dir"] = f"094/run-{NEW_RUN}/"

TEXT = json.load(open(os.path.join(HERE, "data", "text.json")))
MISSING = []
def T(k):
    v = TEXT.get(k)
    if v is None: MISSING.append((k, "no text")); return "<p><b>Being written.</b></p>"
    missing = [m for m in re.findall(r"\{\{(\w+)\}\}", v) if m not in NUM]
    if missing: MISSING.append((k, missing)); return f"<p><b>Being measured</b> ({', '.join(missing[:6])}).</p>"
    return re.sub(r"\{\{(\w+)\}\}", lambda m: NUM[m.group(1)], v)

def size_section(D, i, n, sec):
    """a size's section: its tuning table, then a crossover figure and a table for each of its two levels, under the numbers
    first published. Where both criteria chose one level, the second figure and table show the next-soonest level of the K
    sweep (two demands), so the numbers stay put."""
    if n not in D.SIZES:
        return (f'<h3 id="n{n}">{sec} {n:,} elements</h3><p><b>Not measured in this run:</b> the {n:,}-element sweep did not finish in Adapton/adapton-rs run {NEW_RUN}. '
                f'Tables {TAB[f"n{n}_tune"]} to {TAB[f"n{n}_b"]} and Figures {FIG[f"n{n}_a"]} and {FIG[f"n{n}_b"]} are left empty; the first published ones are in {NUM["old_dir"]} (appendix B).</p>')
    g = D.NS[n]; ka, kb = D.fast[n], D.soon[n]
    part = [f'<h3 id="n{n}">{sec} {n:,} elements: K = {ka}' + (f' and K = {kb}' if kb != ka else '') + '</h3>', T(f"n{n // 1000}k"), tab_ktune(D, n, TAB[f"n{n}_tune"])]
    part += [D.fix(g["fig_cross"](ka, FIG[f"n{n}_a"], tnum=TAB[f"n{n}_a"])), D.fix(g["tab_k"](ka, TAB[f"n{n}_a"], fnum=FIG[f"n{n}_a"]))]
    if kb != ka:
        part += [D.fix(g["fig_cross"](kb, FIG[f"n{n}_b"], tnum=TAB[f"n{n}_b"])), D.fix(g["tab_k"](kb, TAB[f"n{n}_b"], fnum=FIG[f"n{n}_b"]))]
    else:
        cells = D.KT[n]; others = [k for k in sorted({k for k, _ in cells}) if k != ka and cells[(k, "all")] and cells[(k, "all")]["chunks"] > 1]
        k2 = min(others, key=lambda k: cells[(k, "all")]["cross"] if cells[(k, "all")]["cross"] is not None else 1e18)
        C2 = {(k2, d): g["cell"](k2, d, D.KROWS[n]) for d in ("one", "all")}
        why = f"the next-soonest crossover in the K sweep, shown since both criteria chose K = {ka}; the K sweep’s two demands"
        part += [D.fix(g["fig_cross"](k2, FIG[f"n{n}_b"], cells=C2, why=why, tnum=TAB[f"n{n}_b"])), D.fix(g["tab_k"](k2, TAB[f"n{n}_b"], cells=C2, fnum=FIG[f"n{n}_b"]))]
    return "\n".join(part)

def tab_builds(num):
    oruns = ", ".join(f'<a href="{REPO}/actions/runs/{r}">{r}</a>' for r in OLD.runs)
    lt_what = f'<a href="{REPO}/commit/{LT_SHA}"><code>{LT_SHA[:10]}</code></a>, the same commit as build 2, built by adapton-consensus’s driver (<a href="{CONS}/commit/{CONS_SHA}"><code>{CONS_SHA[:10]}</code></a>)'
    return table(["build", "adapton-rs", "the engine", "measured by", "where it is read"], [
        ["<b>1</b>", f'<a href="{REPO}/commit/{OLD.sha}"><code>{OLD.sha[:10]}</code></a> (0.1.1)', "the graph in persistent maps, a path of them copied for every edge", f"Adapton/adapton-rs runs {oruns} (report92.yml, one per size), 2026-12-12", "appendix B: the report as first published"],
        ["<b>2</b>", f'<a href="{REPO}/commit/{NEW.sha}"><code>{NEW.sha[:10]}</code></a> (main, after Adapton/adapton-rs#6 and Adapton/adapton-rs#7)', "arenas read by index, a slot per name in one table, edges reused when a thunk runs again, a symbol remembering its slot",
         f'Adapton/adapton-rs run <a href="{REPO}/actions/runs/{NEW_RUN}">{NEW_RUN}</a> (reports.yml, its report 94 job: every size in one job), 2026-12-15', "sections 2.2 to 2.11: every figure and table of the main body up to section 3"],
        ["<b>3</b>", lt_what, "as build 2", f'Adapton/adapton-consensus run <a href="{CONS}/actions/runs/{LT_RUN}">{LT_RUN}</a> (bench-listtree.yml), 2026-12-15', "section 3: the merge sort on the list tree"],
    ], "The builds. Every figure and table names the build it plots. All are release builds on GitHub’s ubuntu-latest runners.", num)

def tab_cmp(num):
    body = []
    for n in BOTH:
        for D, lab in ((OLD, "first published (build 1)"), (NEW, "now (build 2)")):
            R = RAWO if D is OLD else RAWN; o, a = R.get((n, "a", "one")), R.get((n, "a", "all")); b = R.get((n, "b", "all"))
            m = R.get((n, "mem", "all")); r = R.get((n, "rss"))
            body.append([f"{n:,}" if D is OLD else "", lab, f"{D.fast[n]}", ms(a["plain"]), ms(a["build"]), f"{a['over']:.2f}", ms(o["repair"]), ms(a["repair"]), f"{a['plain'] / a['repair']:.1f}×", cr(o["cross"]), cr(a["cross"]),
                         f"{D.soon[n]}", cr(b["cross"]) if b else "—", "—" if m is None else f"{m:.3f}", "—" if r is None else f"{r:,.0f} MB"])
        o, a = RAWN[(n, "a", "one")], RAWN[(n, "a", "all")]; o0, a0 = RAWO[(n, "a", "one")], RAWO[(n, "a", "all")]; t = f"cmp_n{n // 1000}k"
        body.append(["", "<b>now ÷ first published</b>", "", f"{a['plain'] / a0['plain']:.2f}", f"<b>{a['build'] / a0['build']:.2f}</b>", f"{a['over'] / a0['over']:.2f}", f"<b>{o['repair'] / o0['repair']:.2f}</b>", f"<b>{a['repair'] / a0['repair']:.2f}</b>", "", "", "", "", "",
                     NUM.get(t + "_mem_all", "—"), f"<b>{NUM.get(t + '_rss', '—')}</b>"])
    return table(["elements", "", "K, fastest repair", "plain sort", "first run, #all", "overhead, #all", "repair, #one", "repair, #all", "plain sort ÷ repair, #all", "crossover, #one", "crossover, #all",
                  "K, soonest to pay", "its crossover, #all", "memory growth, #all, MB an edit", "resident memory after the first run, #all"], body,
                 f"The report’s headline numbers as first published (build 1, adapton-rs <code>{OLD.sha[:10]}</code>) and now (build 2, adapton-rs <code>{NEW.sha[:10]}</code>), each size at the level that repaired fastest in its own run. "
                 "The two were measured three days apart on GitHub’s shared runners, one run each, so the plain sort’s own ratio (it has no graph and did not change) shows how far the runners differ.", num)

def tab_moved(num):
    rows = []
    for i, n in enumerate(PLANNED):
        rows.append([f"Table {TAB[f'n{n}_tune']}", f"Table {TAB[f'old_n{n}_tune']}", f"tuning K at {n:,} elements", "the same, from the new run"])
    for k, w in (("scaling", "every size at its tuned levels"), ("2x2", "Astra’s 2 × 2"), ("min", "the minimum element"), ("mem", "memory growth over kept removals"), ("sources", "where the numbers came from")):
        rows.append([f"Table {TAB[k]}", f"Table {TAB['old_' + k]}", w, "the same, from the new run"])
    rows.append([f"Figure {FIG['scaling']}", f"Figure {FIG['old_scaling']}", "a repair and the plain sort against size", "the same, from the new run"])
    pt = ", ".join(str(TAB[f"n{n}_{w}"]) for n in PLANNED for w in ("a", "b"))
    rows.append([f"Tables {pt}", "kept as data only", "each size’s demand sweep at each of its two levels", "the same, from the new run"])
    rows.append([f"Figures {FIG[f'n{PLANNED[0]}_a']} to {FIG[f'n{PLANNED[-1]}_b']}, {FIG['min']} and {FIG['mem']}", "kept as data only", "each size’s two crossover plots; the minimum element’s plot; memory over kept edits at 50,000", "the same, from the new run"])
    return table(["as first published", "now, in this appendix", "what", "its place in the main body now holds"], rows,
                 f"Where the first published tables and figures went. Those kept as data only are not redrawn here: their data is in <code>{NUM['old_dir']}</code> of the reports repository, and <code>gen094.py</code> draws any of them from it with the main body’s own functions.", num)

def tab_sources(D, num):
    return D.fix(table(["elements", "data", "code"], [[f"{n:,}", f'<a href="{REPO}/actions/runs/{D.NS[n]["RUN"]}">Adapton/adapton-rs run {D.NS[n]["RUN"]}</a>', f'<a href="{REPO}/commit/{D.NS[n]["SHA"]}"><code>{D.NS[n]["SHA"][:10]}</code></a>'] for n in D.SIZES],
                 f"Where the numbers come from (build {D.bno}): each size’s K sweep and its sweep at its tuned levels, on GitHub’s ubuntu-latest runners.", num))

# ---- the page
first = NEW.NS[NEW.SIZES[0]] if NEW.SIZES else None
ofirst = OLD.NS[OLD.SIZES[0]]
sections = [size_section(NEW, i, n, f"2.{3 + i}") for i, n in enumerate(PLANNED)]
S_SCALE = 3 + len(PLANNED)
_lst = os.path.join(NEW.root, "listing.rs")
LISTING = open(_lst if os.path.exists(_lst) else os.path.join(HERE, "data", "listing.rs")).read()
STAND = '<p class="aside"><b>STAND-IN DATA: the new runs have not been fetched. Not for publishing.</b></p>' if (STANDIN or LT_STANDIN) else ""
body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 094 · Rust, incremental computation · 2026-12-12, revised {updated} MST · <span class="wip">work in progress</span> · ^ticket(1032), after <a href="../092/">report 092</a> and <a href="../093/">report 093</a></p>
<h1>{TITLE}</h1>
{STAND}
<h2 id="abstract">Abstract</h2>
{T("abstract")}
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#intro">Introduction</a>: the question, the rule, and what changed in adapton-rs.</li>
<li>2. <a href="#experiments">Experiments</a>: report 92’s sort, measured again.<ol style="list-style: none"><li>2.1 <a href="#setup">Setup</a></li><li>2.2 <a href="#tuning">Tuning K for Rust, at each size</a></li>
{"".join(f'<li>2.{3 + i} <a href="#n{n}">{n:,} elements</a></li>' for i, n in enumerate(PLANNED))}
<li>2.{S_SCALE} <a href="#scaling">How it scales</a>, and what a repair counts</li><li>2.{S_SCALE + 1} <a href="#corners">Laziness and reuse, apart: the 2 × 2</a></li><li>2.{S_SCALE + 2} <a href="#least">The minimum element</a></li><li>2.{S_SCALE + 3} <a href="#memory">Memory</a></li><li>2.{S_SCALE + 4} <a href="#summary">Summary</a></li></ol></li>
<li>3. <a href="#listtree">The merge sort on the list tree</a>: the standard’s new sort in adapton-rs, beside this one.<ol style="list-style: none"><li>3.1 <a href="#lt-program">The program</a></li><li>3.2 <a href="#lt-spans">Times per span</a></li><li>3.3 <a href="#lt-cross">Crossover and counts</a></li><li>3.4 <a href="#lt-side">The two sorts side by side</a></li></ol></li>
<li>4. <a href="#conclusion">Conclusion and next steps</a></li>
<li>Appendix A. <a href="#appendix-a">Measuring it again</a></li>
<li>Appendix B. <a href="#appendix-b">As first published, before adapton-rs#6 and #7</a>: the first tables and figures, under new numbers.</li>
</ol>
{T("update")}
<h2 id="intro">1. Introduction</h2>
{T("intro")}
<h2 id="experiments">2. Experiments</h2>
<h3 id="setup">2.1 Setup</h3>
{T("setup")}
{tab_builds(TAB["builds"])}
<figure id="figure-1">{first["fig_demand"]() if first else ""}<figcaption>Figure 1. The algorithm, drawn (made-up sizes), as in report 92: the merge sort’s output is a lazy stream of sorted chunks; the demand is a level tree built over that stream, up to the demand’s level, so the merges below make only the chunks the prefix needs. The tree is one named thunk: the first run with a DCG ends at it forced, and so does every repair.</figcaption></figure>
<pre class="code" data-lang="rust">{E(LISTING)}</pre>
<h3 id="tuning">2.2 Tuning K for Rust, at each size</h3>
{T("tuning")}
{"".join(sections)}
<h3 id="scaling">2.{S_SCALE} How it scales, and what a repair counts</h3>
{T("scaling")}
{fig_scaling(NEW, FIG["scaling"])}
{tab_scaling(NEW, TAB["scaling"])}
{T("counts")}
{fig_sweep_counts(NEW, FIG["counts"], TAB["counts"]) if FIXK is not None else ""}
{tab_sweep_counts(NEW, TAB["counts"], FIG["counts"]) if FIXK is not None else ""}
<h3 id="corners">2.{S_SCALE + 1} Laziness and reuse, apart: the 2 × 2</h3>
{T("corners")}
{tab_2x2(NEW, TAB["2x2"])}
<h3 id="least">2.{S_SCALE + 2} The minimum element, at {NEW.SIZES[0] if NEW.SIZES else 0:,} elements</h3>
{T("least")}
{NEW.fix(first["fig_min"](FIG["min"])) if first else ""}
{NEW.fix(first["tab_min"](TAB["min"])).replace("(tables 2 and 3)", f"(Tables {TAB[f'n{PLANNED[0]}_a']} and {TAB[f'n{PLANNED[0]}_b']})") if first else ""}
<h3 id="memory">2.{S_SCALE + 3} Memory over a series of kept edits</h3>
{T("memory")}
{NEW.fix(first["fig_mem"](FIG["mem"])) if first else ""}
{tab_mem_sizes(NEW, TAB["mem"])}
<h3 id="summary">2.{S_SCALE + 4} Summary</h3>
{T("summary")}
<h2 id="listtree">3. The merge sort on the list tree</h2>
{T("lt_intro")}
<h3 id="lt-program">3.1 The program</h3>
{T("lt_program")}
<h3 id="lt-spans">3.2 Times per span</h3>
{T("lt_spans")}
{fig_lt_spans(FIG["lt_spans"])}
{tab_lt_spans(TAB["lt_spans"])}
<h3 id="lt-cross">3.3 Crossover and counts</h3>
{T("lt_cross")}
{fig_lt_cross(FIG["lt_cross"], TAB["lt_cross"])}
{tab_lt_cross(TAB["lt_cross"], FIG["lt_cross"])}
{T("lt_counts")}
<h3 id="lt-side">3.4 The two sorts side by side</h3>
{T("lt_side")}
{tab_side(NEW, TAB["side"])}
<h2 id="conclusion">4. Conclusion and next steps</h2>
{T("conclusion")}
<h2 id="appendix-a">Appendix A. Measuring it again</h2>
{T("appendix")}
{tab_sources(NEW, TAB["sources"])}
<h2 id="appendix-b">Appendix B. As first published, before adapton-rs#6 and #7</h2>
{T("old_note")}
{tab_moved(TAB["moved"])}
{tab_cmp(TAB["cmp"])}
{tab_cmp_k(TAB["cmp_k"])}
{T("old_tuning")}
{"".join(tab_ktune(OLD, n, TAB[f"old_n{n}_tune"]) for n in OLD.SIZES)}
{T("old_scaling")}
{fig_scaling(OLD, FIG["old_scaling"])}
{tab_scaling(OLD, TAB["old_scaling"])}
{T("old_corners")}
{tab_2x2(OLD, TAB["old_2x2"])}
{T("old_least")}
{OLD.fix(ofirst["tab_min"](TAB["old_min"])).replace("(tables 2 and 3)", "(the first published Tables 2 and 3, kept as data)")}
{T("old_memory")}
{tab_mem_sizes(OLD, TAB["old_mem"])}
{tab_sources(OLD, TAB["old_sources"])}
</main></body>'''
# tables in the order of their numbers: the old tuning tables come after the other appendix tables in number, so say so
_f = re.findall(r'id="figure-(\d+)"', body); _t = re.findall(r'id="table-(\d+)"', body)
assert len(set(_f)) == len(_f) and len(set(_t)) == len(_t), (_f, _t)
if set(PLANNED) <= set(NEW.SIZES):
    assert sorted(_f, key=int) == [str(i) for i in range(1, max(FIG.values()) + 1)], sorted(_f, key=int)
    assert sorted(_t, key=int) == [str(i) for i in range(1, max(TAB.values()) + 1)], sorted(_t, key=int)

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
MORE = """
.wrap { overflow-x: auto; max-width: 100%; }
.xgrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 0.6rem 1rem; }
.xpanel .xt { font-size: 0.9rem; color: var(--muted); }
.xpanel .xt b { color: var(--ink); font-weight: 600; }
.xsub { margin: 1rem 0 0.3rem; color: var(--muted); }
.figcap { color: var(--muted); font-size: 0.9em; margin: 6px 0 1.2rem; max-width: 80ch; }
.moved { border: 1px solid var(--line); border-left: 4px solid var(--accent, #2563eb); padding: 0.5rem 0.9rem; margin: 1rem 0; }
"""
BUBBLE = open(os.path.join(ROOT, "091", "gen091.py")).read()
BUBBLE = BUBBLE[BUBBLE.index('BUBBLE = """') + 12: BUBBLE.index('</script>"""') + 9]
BUBBLE = BUBBLE.replace('b.hidden = false;', 'if (d.n) { var q = document.createElement("div"); q.textContent = d.n; q.style.fontWeight = "600"; b.appendChild(q); } b.hidden = false;', 1)
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + MORE + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))
# the code page that goes with the build measured
_code = os.path.join(NEW.root, "code.html")
if os.path.exists(_code) and not STANDIN: open(os.path.join(HERE, "code.html"), "w", encoding="utf-8").write(open(_code, encoding="utf-8").read())

th = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200"><style>.bg{fill:#fff}.t{font:700 15px system-ui,sans-serif;fill:#1f2328}.m{font:10px system-ui,sans-serif;fill:#5b6470}'
      '@media (prefers-color-scheme: dark){.bg{fill:#16181d}.t{fill:#e8e6e3}.m{fill:#a2a9b3}}</style><rect class="bg" width="320" height="200"/>'
      '<text class="t" x="16" y="28">Varying demand, in Rust</text><text class="m" x="16" y="44">a repair against a sort, 50,000 to 1,000,000 elements</text>']
SZ = NEW.SIZES
if len(SZ) > 1:
    allv = [v for n in SZ for v in (NEW.c(n, "a", "all")["repair"], NEW.plain(n))]
    lo, hi = math.log10(min(allv)), math.log10(max(allv))
    tx = lambda n: 30 + (math.log10(n) - math.log10(SZ[0])) / (math.log10(SZ[-1]) - math.log10(SZ[0])) * 270
    ty = lambda v: 185 - (math.log10(v) - lo) / max(1e-9, hi - lo) * 125
    rp = " ".join(f"{tx(n):.0f},{ty(NEW.c(n, 'a', 'all')['repair']):.0f}" for n in SZ)
    pp = " ".join(f"{tx(n):.0f},{ty(NEW.plain(n)):.0f}" for n in SZ)
    th.append(f'<polyline points="{pp}" fill="none" stroke="#c2410c" stroke-width="2.5" stroke-dasharray="5 3"/><polyline points="{rp}" fill="none" stroke="#1d4ed8" stroke-width="2.5"/>')
th.append("</svg>\n")
os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
for n_ in ("thumb.svg", "thumb-light.svg", "thumb-dark.svg"): open(os.path.join(HERE, "img", n_), "w").write("".join(th))
json.dump({"title": TITLE, "blurb": BLURB,
           "builds": {"1 (first published, appendix B)": f"Adapton/adapton-rs {OLD.sha} (0.1.1), release build, GitHub ubuntu-latest",
                      "2 (the main body)": f"Adapton/adapton-rs {NEW.sha} (main, after #6 and #7), release build, GitHub ubuntu-latest",
                      "3 (section 3)": f"Adapton/adapton-rs {LT_SHA}, built by Adapton/adapton-consensus {CONS_SHA}'s bench-listtree driver, release build, GitHub ubuntu-latest"},
           "measures": {"first run": "the chunked sort with a DCG, ending at the demanded tree forced", "repair": "one removal, then the demanded tree forced again",
                        "plain": "the same merge sort in Rust from scratch", "crossover": "edits until first run + repairs < plain per edit",
                        "counts (sweep)": "per repair: misses, re-evaluations, elements in leaves sorted again, elements written into merged chunks",
                        "list tree": "spans inputTree, outputTree, edit, repair (µs); Rust's native sort of the edited input; peak resident memory; six engine counts per edit and its repair"},
           "runs": f"main body: Adapton/adapton-rs run {', '.join(NEW.runs)} (sizes {', '.join(map(str, NEW.SIZES))}); section 3: Adapton/adapton-consensus run {LT_RUN}; first published: " + "; ".join(f"{n}: Adapton/adapton-rs run {OLD.NS[n]['RUN']}" for n in OLD.SIZES),
           "files": ["gen094.py", "core094.py", "fetch094.py", "data/text.json", f"run-{NEW_RUN}/", "first-published/", f"data/listtree-{LT_RUN}/"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 094/index.html;", updated, "sizes", NEW.SIZES, "fixed K", FIXK, "| STAND-IN" if (STANDIN or LT_STANDIN) else "")
for k, m in MISSING: print("  TEXT", k, "->", m)
