"""^report(87)'s Experimental results, from one dataset (data/report87-data.jsonl: tools/report87-data.py in one GitHub
job): Matthew, 2026-12-09: "each [subsection] does one (or at most two) comparisons, as questions stated plainly above
the plot or table"; every ratio said in words (which time over which); the graph's overhead; and the crossover, plotted
cumulatively as in the 2017 Adapton talk. `section(fig0, tab_caption)` returns the HTML and the numbers the abstract
and the rest of the report quote."""
import html, json, math, os, statistics
from _panel import panel, fnum

E = lambda s: html.escape(str(s), quote=True)
HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "data", "report87-data.jsonl")
SIZES = [500, 1000, 10000]
SEC = 3   # (the section this is, set by the report)
COL = {500: "var(--s1)", 1000: "var(--s2)", 10000: "var(--s3)", "plain": "var(--s2)", "graph": "var(--s3)", "rust": "var(--s4)", "interp": "var(--s5)"}

def fms(x):
    if x is None: return "…"
    return f"{x:,.0f}" if x >= 100 else f"{x:.1f}" if x >= 10 else f"{x:.2f}"
def fx(r):
    return "…" if r is None else f"{r:,.0f}×" if r >= 100 else f"{r:.1f}×" if r >= 10 else f"{r:.2f}×"

def load():
    meta, runs = {}, {}
    if not os.path.exists(PATH): return meta, runs
    for line in open(PATH):
        line = line.strip()
        if not line.startswith("{"): continue
        j = json.loads(line)
        if "meta" in j: meta = j["meta"]; continue
        runs.setdefault((j["n"], j["K"], j["mode"]), []).append(j)
    return meta, runs
META, RUNS = load()
med = lambda xs: statistics.median(xs) if xs else None

def cfg(n, k, mode):
    """the medians of one configuration: each run's median repair, then the median over rounds; times in ms"""
    rs = [r for r in RUNS.get((n, k, mode), []) if r["ok"]]
    if not rs: return None
    g = lambda f: med([f(r) for r in rs])
    return {"repair": g(lambda r: med(r["repair_us"]) / 1e3), "p90": g(lambda r: sorted(r["repair_us"])[int(0.9 * (len(r["repair_us"]) - 1))] / 1e3),
            "plain": g(lambda r: r["plain"] / 1e3), "rust": g(lambda r: r["native"] / 1e3), "first": g(lambda r: r["build"] / 1e3),
            "rss_mb": g(lambda r: (r["rss_kb"] or 0) / 1024) or None, "chunks": rs[0].get("chunks"), "nodes": rs[0].get("nodes"),
            "rounds": len(rs), "wrong": any(r["wrong"] for r in rs), "counts": rs[0]["counts"]}
def ks(n): return sorted({k for (m, k, _) in RUNS if m == n})
# Rust's sorts as Wasm and native, one job (tools/runtime-wasm.py and rust-sort-probe, runtime-wasm.yml): the runtime's
# arraySort over Fumola values (the bench's "native" field, in the runtime built native and for wasm32-wasip1), and an
# ordinary Rust slice::sort of plain u64 values; tables compare Wasm with Wasm (Matthew, 2026-12-09)
RW_PATH = os.path.join(HERE, "data", "rust-wasm.txt")
def load_rw():
    arr, ordi, run = {}, {}, ""
    if not os.path.exists(RW_PATH): return arr, ordi, run
    import re as _re
    for line in open(RW_PATH):
        m = _re.match(r"# run (\d+)", line)
        if m: run = m[1]
        m = _re.match(r"n=(\d+) K=\d+ .* native repair=\S+ plain=\S+ build=\S+ rust_sort=([\d.]+) wasm repair=\S+ plain=\S+ build=\S+ rust_sort=([\d.]+)", line)
        if m: arr.setdefault(int(m[1]), {"native": [], "wasm": []}); arr[int(m[1])]["native"].append(float(m[2])); arr[int(m[1])]["wasm"].append(float(m[3]))
        m = _re.match(r"rust_sort target=(\w+) n=(\d+) reps=\d+ sort_us=([\d.]+) sort_unstable_us=([\d.]+)", line)
        if m: ordi.setdefault((m[1], int(m[2])), []).append((float(m[3]) / 1e3, float(m[4]) / 1e3))
    return arr, ordi, run
RW_ARR, RW_ORD, RW_RUN = load_rw()
def rust_wasm(n):
    """Rust's sort as Wasm: the runtime's arraySort compiled to wasm32, ms (the tables' Rust); the native one if not measured"""
    x = RW_ARR.get(n)
    return med(x["wasm"]) if x else None
def ord_sort(target, n, unstable=False):
    xs = RW_ORD.get((target, n)); return med([x[1 if unstable else 0] for x in xs]) if xs else None
C = {(n, k, m): cfg(n, k, m) for n in SIZES for k in ks(n) for m in ("interp", "compiled")}
def c(n, k, m="compiled"): return C.get((n, k, m))
def val(n, k, f, m="compiled"):
    x = c(n, k, m); return x[f] if x else None

# ---- checks: every removal's graph counts agree, interpreted and compiled; none wrong
AGREE = all(c(n, k, "interp") is None or c(n, k) is None or c(n, k, "interp")["counts"] == c(n, k)["counts"] for n in SIZES for k in ks(n))
WRONG = sum(1 for x in C.values() if x and x["wrong"])
CONFIGS = sum(1 for n in SIZES for k in ks(n) if c(n, k) and c(n, k, "interp"))
REPAIRS = sum(len(r["repair_us"]) for rs in RUNS.values() for r in rs if r["ok"])

def best(n, m="compiled"):
    """(K, repair ms) with the fastest median repair"""
    xs = [(val(n, k, "repair", m), k) for k in ks(n) if val(n, k, "repair", m) is not None]
    return (min(xs)[1], min(xs)[0]) if xs else (None, None)
def at_size(n, f, m="compiled"):
    """a from-scratch time that does not depend on K (the plain sort, Rust's): the median over every K's runs"""
    return med([val(n, k, f, m) for k in ks(n) if val(n, k, f, m) is not None])
def crossover(first, repair, scratch):
    """edits after which the first run plus that many repairs costs no more than sorting from scratch each time (the first
    output included): the smallest m with first + m * repair <= (m + 1) * scratch; None if a repair is no faster"""
    if first <= scratch: return 0
    if repair >= scratch: return None
    return math.ceil((first - scratch) / (scratch - repair))

def svg(w, h, inner, label):
    return f'<svg class="viz" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="{E(label)}">{inner}</svg>'

def table(cap, head, rows, cls="nums"):
    return (f'<div class="wrap" data-cap="{E(cap)}"><table class="{cls}"><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) +
            "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rows) + "</tbody></table></div>")

def section(fig0):
    """the section's HTML; its figures numbered from fig0"""
    if not RUNS:
        return '<p><b>The dataset is being collected (one GitHub job); this section fills in when it lands.</b></p>', {}
    F = [fig0]
    def fig(inner, cap):
        n = F[0]; F[0] += 1
        return f'<figure id="figure-{n}">{inner}<figcaption>Figure {n}. {cap}</figcaption></figure>'
    out, N = [], {}
    run = META.get("run", ""); sha = META.get("sha", "")[:10]
    BUILD = f'GitHub run {run}, Adapton/fumola {sha}' if run else "one GitHub job"

    # ---- the setup's one comparison of Wasm with native: Rust's sorts
    rr = []
    for n in SIZES:
        an, aw = (med(RW_ARR[n]["native"]), med(RW_ARR[n]["wasm"])) if n in RW_ARR else (None, None)
        on, ow = ord_sort("native", n), ord_sort("wasm", n)
        us = lambda x: fms(x * 1000) if x else "…"
        rr.append([f"{n:,}", us(on), us(ow), fx(ow / on) if on and ow else "…", fms(an), fms(aw), fx(aw / an) if an and aw else "…"])
    RUSTTAB = (table(f"Rust's sorts, native against Wasm (the one place this report compares them), one GitHub job{' (run ' + RW_RUN + ')' if RW_RUN else ''}: an ordinary Rust sort (slice::sort) of n plain integers, median of 201 sorts a round, three rounds; and the runtime's arraySort over Fumola's values, as the bench times it, five rounds. The ratio is Wasm time ÷ native time; the ordinary sort in microseconds, the runtime's in milliseconds.",
                   ["elements", "ordinary Rust sort, native, µs", "as Wasm, µs", "Wasm ÷ native", "the runtime's arraySort, native, ms", "as Wasm, ms", "Wasm ÷ native"], rr) if RW_ARR or RW_ORD else "")
    N["rust_slow"] = {n: (med(RW_ARR[n]["wasm"]) / med(RW_ARR[n]["native"])) for n in SIZES if n in RW_ARR}
    N["ord_slow"] = {n: ord_sort("wasm", n) / ord_sort("native", n) for n in SIZES if ord_sort("native", n) and ord_sort("wasm", n)}
    # ---- 3.1 setup
    out.append(f'''<h3 id="setup">{SEC}.1 The setup</h3>
<p><b>Three sorts of the same input, timed in one Fumola process: Rust's sort, a plain merge sort written in Fumola, and the same merge sort written with Adapton's graph, whose first run builds the graph and whose repairs follow single removals. Every configuration ran interpreted and compiled to Wasm, in one job on one machine.</b></p>
<ul>
<li><b>The code.</b> All three sorts, at the commit measured, with notes in the margin on how the version with the graph differs from the plain one: <a href="code.html">the code measured</a>.</li>
<li><b>The input.</b> n pairs (symbol, number), seed 10, at n = 500, 1,000 and 10,000. The chunk level K sets the grain: a chunk ends where a symbol's level reaches K, so a chunk holds about 2<sup>K</sup> elements; the largest K measured at each size is a single chunk. Sticky ancestors at level K + 3.</li>
<li><b>What “Rust's sort” is, and where everything runs.</b> Compiled Fumola runs as Wasm (wasmtime 25, Cranelift), so every table and plot compares it with Rust's sort running as Wasm too: Fumola's <code>arraySort</code> primitive, the runtime's stable merge sort over Fumola's values (reference-counted, numbers as big integers), compiled to wasm32-wasip1 and run by the same wasmtime, timed inside the program around one call. Only the comparison below is Wasm against native. One asymmetry remains, in the version with DCG's favor: in the compiled runs only Fumola's code is Wasm, while the DCG's operations and Rust's sort of each chunk run as native code in the runtime; the runtime as Wasm runs 1.46 to 1.63× slower (section 3.6).</li>
<li><b>The edits.</b> {META.get("count", 30)} removals, at the same randomly chosen positions in every run. Each runs inside a scratch branch of the graph, which is put back afterwards, so every repair starts from the same first run.</li>
<li><b>What a time is.</b> A run's repair time is the median over its removals; each number in this section is the median over {META.get("rounds", 3)} rounds, interpreted and compiled interleaved, so drift in the machine falls on both alike. All of it is from {E(BUILD)}; Appendix A says how to run it again.</li>
<li><b>Checked.</b> {CONFIGS} configurations, {REPAIRS:,} repairs: every removal's graph counts (cache misses, re-evaluations, elements re-sorted, elements merged) are {"the same" if AGREE else "NOT the same"} interpreted and compiled, and {"none" if not WRONG else WRONG} of the outputs {"is" if not WRONG else "are"} wrong.</li>
</ul>
{RUSTTAB}
<p class="defs"><b>How the numbers are said.</b> A <b>speedup</b> is one time divided by another, and the text names both: “compiled is 5× faster (interpreted time ÷ compiled time)”. The graph's <b>overhead</b> is its first run, which builds the graph, divided by the plain sort's one run: the price of the first output. The <b>crossover</b> is the number of edits after which the first run plus a repair per edit has cost less in total than sorting from scratch once at the start and again after every edit.</p>''')

    # ---- 3.2 interpreted against compiled
    sp = lambda n, k, f: (val(n, k, f, "interp") / val(n, k, f)) if val(n, k, f) and val(n, k, f, "interp") else None
    pts_r = {n: [(k, sp(n, k, "repair")) for k in ks(n)] for n in SIZES}
    pts_f = {n: [(k, sp(n, k, "first")) for k in ks(n)] for n in SIZES}
    allr = [y for n in SIZES for (_, y) in pts_r[n] if y]; allf = [y for n in SIZES for (_, y) in pts_f[n] if y]
    worst = min((y, n, k) for n in SIZES for (k, y) in pts_r[n] if y)
    N.update(rep_lo=min(allr), rep_hi=max(allr), first_lo=min(allf), first_hi=max(allf), worst=worst)
    plain_sp = {n: at_size(n, "plain", "interp") / at_size(n, "plain") for n in SIZES}
    rising = all(pts_r[n][0][1] and pts_r[n][-1][1] and pts_r[n][0][1] < pts_r[n][-1][1] for n in SIZES)
    TREND = ("The gain is smallest with the finest chunks, whose time is mostly the graph's own bookkeeping, already in Rust, and largest with coarse chunks, which are mostly Fumola code."
             if rising else "The gain does not simply grow with the chunks at every size (Figure " + str(F[0]) + ").")
    N["plain_sp"] = plain_sp
    kmax = max(max(ks(n)) for n in SIZES)
    inner = (panel(70, 40, 310, 220, "A repair with DCG: interpreted ÷ compiled", [{"name": f"{n:,} elements", "color": COL[n], "pts": pts_r[n], "label": f"{n:,}"} for n in SIZES],
                   list(range(0, kmax + 1, 2)), lambda y, full=False: f"{y:.1f}×" if y < 10 else f"{y:.0f}×", ylog=True, ylab="speedup", xlog=False, xlab="chunk level K")
             + panel(480, 40, 310, 220, "The first run with DCG: interpreted ÷ compiled", [{"name": f"{n:,} elements", "color": COL[n], "pts": pts_f[n], "label": f"{n:,}"} for n in SIZES],
                     list(range(0, kmax + 1, 2)), lambda y, full=False: f"{y:.1f}×" if y < 10 else f"{y:.0f}×", ylog=True, ylab="speedup", xlog=False, xlab="chunk level K"))
    rows = [[f"{n:,}", fx(min(y for _, y in pts_r[n] if y)) + " to " + fx(max(y for _, y in pts_r[n] if y)), fx(min(y for _, y in pts_f[n] if y)) + " to " + fx(max(y for _, y in pts_f[n] if y)),
             fx(plain_sp[n])] for n in SIZES]
    out.append(f'''<h3 id="q-compiled">{SEC}.2 Is compiled Fumola faster than interpreted, and is it ever slower?</h3>
<p><b>{"Faster everywhere we measured, and never slower" if worst[0] >= 1.0 else "Faster almost everywhere"}: a repair is {fx(min(allr))} to {fx(max(allr))} faster compiled (interpreted time ÷ compiled time), the first run {fx(min(allf))} to {fx(max(allf))}, and the plain sort {fx(min(plain_sp.values()))} to {fx(max(plain_sp.values()))}. {TREND} {"So every section after this one uses compiled code." if worst[0] >= 1.0 else ""}</b></p>
{fig(svg(860, 320, inner, "Speedup of compiling, by chunk level"), f"How much faster compiled code is, interpreted time ÷ compiled time, by chunk level K, for a repair (left) and the first run (right). Above 1×, compiled is faster. Log scale. From {E(BUILD)}.")}
{table("Compiled against interpreted: interpreted time ÷ compiled time, over every chunk level K", ["elements", "a repair with DCG", "the first run with DCG", "the plain sort (without DCG)"], rows)}
{"" if worst[0] >= 1.0 else f'<p>The one place compiled is not faster: {worst[1]:,} elements, K = {worst[2]}, at {fx(worst[0])}.</p>'}''')

    # ---- 3.3 the best K
    rows = []
    for n in SIZES:
        k, t = best(n)
        near = [kk for kk in ks(n) if val(n, kk, "repair") and val(n, kk, "repair") <= 1.1 * t]
        rows.append([f"{n:,}", f"K = {k}", fms(t), f"{c(n, k)['chunks']:,}" if c(n, k) and c(n, k).get("chunks") else "…", ", ".join(map(str, near)), fms(val(n, max(ks(n)), "repair"))])
    N["best"] = {n: best(n) for n in SIZES}
    one = lambda n, k: c(n, k) and c(n, k).get("chunks") == 1
    single = [n for n in SIZES if one(n, N["best"][n][0])]
    N["single"] = single
    grows = N["best"][500][0] <= N["best"][1000][0] <= N["best"][10000][0]
    mid = [n for n in SIZES if n not in single]
    KWORDS = ("A middle level, which grows with the input" if not single and grows else
              ("A single chunk at " + " and ".join(f"{n:,}" for n in single) + " elements, " + ("a middle level at " + " and ".join(f"{n:,}" for n in mid) + " elements" if mid else "") ) if single else
              "It depends on the size")
    inner = panel(70, 40, 720, 260, "A repair with DCG, compiled, by chunk level", [{"name": f"{n:,} elements", "color": COL[n], "pts": [(k, val(n, k, "repair")) for k in ks(n)], "label": f"{n:,}"} for n in SIZES],
                  list(range(0, kmax + 1)), lambda y, full=False: fnum(y, full) + (" ms" if full else ""), ylog=True, ylab="ms", xlog=False, xlab="chunk level K (larger: fewer, bigger chunks)")
    out.append(f'''<h3 id="q-k">{SEC}.3 Which chunk level K makes a repair fastest, at each size?</h3>
<p><b>{KWORDS}: K = {N["best"][500][0]} at 500 elements, {N["best"][1000][0]} at 1,000 and {N["best"][10000][0]} at 10,000{(" (at " + ", ".join(f"{n:,}" for n in single) + " elements that level, and every level above it, is a single chunk)") if single else ""}. {"The finest chunks pay the graph's overhead on every element; the coarsest re-sort, and pass along, nearly everything." if not single else "The finest chunks pay the graph's overhead on every element. Compiled, Fumola passes elements along cheaply enough that one chunk, re-sorted whole by Rust, is fastest at the smaller sizes" + (f"; at {mid[-1]:,} elements one chunk is close behind the best ({fms(val(mid[-1], max(ks(mid[-1])), 'repair'))} ms against {fms(N['best'][mid[-1]][1])})." if mid else ".")}</b></p>
{fig(svg(860, 340, inner, "Repair time by chunk level"), f"One removal repaired, compiled, by chunk level K: the median over {META.get('count', 30)} removals, then over rounds. Log scale. From {E(BUILD)}.")}
{table("The fastest chunk level for a repair, compiled", ["elements", "fastest", "a repair with DCG, ms", "chunks", "levels within 10% of it", "a single chunk, ms"], rows)}''')

    # ---- 3.4 compiled plain sort against Rust
    rows = []
    for n in SIZES:
        r, p = rust_wasm(n), at_size(n, "plain")
        rows.append([f"{n:,}", fms(r), fms(p), fx(p / r)])
    N["rust_ratio"] = {n: at_size(n, "plain") / rust_wasm(n) for n in SIZES}
    out.append(f'''<h3 id="q-rust">{SEC}.4 How does compiled Fumola's plain sort compare with Rust's sort, both as Wasm?</h3>
<p><b>Fumola's plain merge sort, compiled, takes {fx(min(N["rust_ratio"].values()))} to {fx(max(N["rust_ratio"].values()))} as long as Rust's sort of the same values, both running as Wasm (Fumola's time ÷ Rust's time). Both are from scratch, without DCG.</b></p>
{table("From scratch, without DCG, both as Wasm: Rust's sort (the runtime's arraySort, compiled to Wasm) against Fumola's plain sort (compiled to Wasm).", ["elements", "Rust's sort, Wasm, ms", "Fumola's plain sort, Wasm, ms", "Fumola's time ÷ Rust's"], rows)}
<p>Rust's sort here is the runtime's own (<code>arraySort</code>), the primitive the version with DCG calls on each chunk (<a href="code.html">the code</a>); section {SEC}.1 compares it, and an ordinary Rust sort of plain integers, native against Wasm.</p>''')

    # ---- 3.5 overhead
    ov = {n: [(k, val(n, k, "first") / at_size(n, "plain")) for k in ks(n) if val(n, k, "first")] for n in SIZES}
    rows = []
    for n in SIZES:
        k = N["best"][n][0]
        rows.append([f"{n:,}", f"K = {k}", fms(at_size(n, "plain")), fms(val(n, k, "first")), fx(val(n, k, "first") / at_size(n, "plain"))])
    N["overhead"] = {n: val(n, N["best"][n][0], "first") / at_size(n, "plain") for n in SIZES}
    inner = panel(70, 40, 720, 240, "The first run with DCG ÷ the plain sort, compiled", [{"name": f"{n:,} elements", "color": COL[n], "pts": ov[n], "label": f"{n:,}"} for n in SIZES],
                  list(range(0, kmax + 1)), lambda y, full=False: f"{y:.1f}×" if y < 10 else f"{y:.0f}×", ylog=True, ylab="first run with DCG ÷ plain sort", xlog=False, xlab="chunk level K")
    out.append(f'''<h3 id="q-overhead">{SEC}.5 What does building the graph cost, before the first output?</h3>
<p><b>At the chunk level that repairs fastest, the first run takes {fx(min(N["overhead"].values()))} to {fx(max(N["overhead"].values()))} as long as the plain sort (first run with the graph ÷ one plain sort, both compiled). That is the investment a repair must earn back.{" It falls as chunks grow, since a coarser graph has fewer nodes to build." if all(ov[n][0][1] > ov[n][-1][1] for n in SIZES) else ""}</b></p>
{fig(svg(860, 320, inner, "First run over plain sort by chunk level"), f"The graph's overhead: the first run, which builds the graph, ÷ one plain sort from scratch, both compiled, by chunk level K. Log scale. From {E(BUILD)}.")}
{table("The overhead at the fastest chunk level for a repair, compiled", ["elements", "level", "plain sort, ms", "first run with DCG, ms", "first run with DCG ÷ plain sort"], rows)}''')

    # ---- 3.6 crossover, cumulative: the level that repairs fastest, and the level that pays off soonest
    panels, rows, N["cross"], N["cross_rust"], N["soon"] = [], [], {}, {}, {}
    def cr(n, k):
        return crossover(val(n, k, "first"), val(n, k, "repair"), at_size(n, "plain"))
    for i, n in enumerate(SIZES):
        kf, _ = N["best"][n]
        cands = [(cr(n, k), val(n, k, "repair"), k) for k in ks(n) if cr(n, k) is not None]
        ks_ = min(cands)[2] if cands else kf
        N["soon"][n] = ks_; N["cross"][n] = cr(n, ks_)
        plain = at_size(n, "plain"); rust = rust_wasm(n)
        N["cross_rust"][n] = crossover(val(n, ks_, "first"), val(n, ks_, "repair"), rust)
        span = max(10, 2 * max(cr(n, ks_) or 5, cr(n, kf) or 5))
        xs = list(range(0, span + 1, max(1, span // 10)))
        ser = [{"name": "plain sort, again each edit", "color": COL["plain"], "pts": [(e, (e + 1) * plain) for e in xs], "label": "plain sort"},
               {"name": f"with DCG, K = {ks_}: first run + repairs", "color": COL["graph"], "pts": [(e, val(n, ks_, "first") + e * val(n, ks_, "repair")) for e in xs], "label": f"with DCG, K = {ks_}"}]
        if kf != ks_:
            ser.append({"name": f"with DCG, K = {kf} (fastest repair)", "color": COL["interp"], "dash": True, "pts": [(e, val(n, kf, "first") + e * val(n, kf, "repair")) for e in xs], "label": f"with DCG, K = {kf}"})
        ser.append({"name": "Rust's sort as Wasm, again each edit", "color": COL["rust"], "dash": True, "pts": [(e, (e + 1) * rust) for e in xs], "label": "Rust"})
        panels.append(panel(70 + i * 310, 40, 200, 220, f"{n:,} elements", ser, xs[::2] if len(xs) > 6 else xs, lambda y, full=False: fnum(y, full) + (" ms" if full else ""),
                            ylog=False, ylab="total ms", xlog=False, xlab="edits"))
        for (k, why) in ([(ks_, "pays off soonest")] + ([(kf, "repairs fastest")] if kf != ks_ else [])) if kf != ks_ else [(kf, "both")]:
            m, mr = cr(n, k), crossover(val(n, k, "first"), val(n, k, "repair"), rust)
            rp = val(n, k, "repair")
            nev = lambda beat, who: f"never (to beat: {fms(beat)} ms; {who} ÷ repair {fx(beat / rp)})"
            rows.append([f"{n:,}", f"K = {k}", why, fms(val(n, k, "first")), fms(rp), fms(plain), (f"{m}" if m is not None else nev(plain, "plain sort")), (f"{mr}" if mr is not None else nev(rust, "Rust from scratch"))])
    RUSTLINE = ("Against Rust's sort, both as Wasm, it never pays off yet: one repair costs more than Rust sorting everything." if all(v is None for v in N["cross_rust"].values())
                else "Against Rust's sort it pays off at " + ", ".join(f"{n:,} elements ({N['cross_rust'][n]} edits)" for n in SIZES if N["cross_rust"][n] is not None) + ".")
    diff = [n for n in SIZES if N["soon"][n] != N["best"][n][0]]
    out.append(f'''<h3 id="q-crossover">{SEC}.6 With the best settings, after how many edits has the graph paid for itself?</h3>
<p><b>Compiled, at the chunk level that pays off soonest: after {", ".join((f"{N['cross'][n]} edit{'' if N['cross'][n] == 1 else 's'} at {n:,} elements (K = {N['soon'][n]})") if N['cross'][n] is not None else f"never at {n:,} elements" for n in SIZES)}, the first run plus the repairs has cost less in total than sorting from scratch after every edit. {("The level that repairs fastest is not always the one that pays off soonest: at " + ", ".join(f"{n:,} elements, K = {N['best'][n][0]} repairs fastest but its first run costs more, so it pays off only after " + (str(cr(n, N['best'][n][0])) if cr(n, N['best'][n][0]) is not None else "no number of") + " edits" for n in diff) + ".") if diff else ""} {RUSTLINE}</b></p>
{fig(svg(990, 320, "".join(panels), "Cumulative time against edits"), f"Total time in ms against the number of edits, compiled. Sorting from scratch costs one plain sort at the start and one after each edit; the graph costs its first run, then one repair per edit. Where the lines cross, the graph has paid for itself. The level that pays off soonest, solid; the level that repairs fastest, dashed, where it differs; Rust's sort as Wasm, dashed, for reference. After the 2017 Adapton talk's plots. From {E(BUILD)}.")}
{table("The crossover, compiled: the chunk level that pays off soonest, and the one that repairs fastest where it differs. Each edit column counts the edits after which the total with DCG (its first run, then a repair per edit) is less than sorting from scratch at the start and after every edit. “Never” means one repair with DCG already costs more than one sort from scratch; in parentheses, the time a repair would have to beat (that sort's time from scratch) and the ratio of that sort from scratch ÷ one repair with DCG (for Rust: Rust from scratch ÷ repair with DCG), under 1× when the repair is slower. Rust's sort is the runtime's arraySort compiled to Wasm, as compiled Fumola is (section {SEC}.1).", ["elements", "level", "chosen as", "first run with DCG, ms", "a repair with DCG, ms", "plain sort, ms", "edits until with DCG costs less than the plain sort", "… than Rust's sort, as Wasm"], rows)}
<p>The crossover is the smallest number of edits m for which first run + m × repair ≤ (m + 1) × plain sort; “never” where a repair is no faster than the sort it replaces.</p>''')

    # ---- 3.7 memory
    if any(val(n, k, "rss_mb") for n in SIZES for k in ks(n)):
        inner = panel(70, 40, 720, 240, "Peak memory, compiled", [{"name": f"{n:,} elements", "color": COL[n], "pts": [(k, val(n, k, "rss_mb")) for k in ks(n)], "label": f"{n:,}"} for n in SIZES],
                      list(range(0, kmax + 1)), lambda y, full=False: fnum(y, full) + (" MB" if full else ""), ylog=True, ylab="MB", xlog=False, xlab="chunk level K")
        hi = val(10000, min(ks(10000)), "rss_mb"); lo = val(10000, max(ks(10000)), "rss_mb")
        out.append(f'''<h3 id="q-memory">{SEC}.7 How much memory does the graph take?</h3>
<p><b>{"Less with each level of K, down to the process's own floor" if hi and lo and hi > 1.5 * lo else "About the same at every level"}: at 10,000 elements, {fms(hi)} MB at K = {min(ks(10000))} and {fms(lo)} MB with a single chunk (peak resident memory of the whole process, compiled).</b></p>
{fig(svg(860, 320, inner, "Peak memory by chunk level"), f"Peak resident memory of the process, compiled, by chunk level K. Log scale. From {E(BUILD)}.")}''')
    N["fig_next"] = F[0]; N["build"] = BUILD
    return "\n".join(out), N
