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
SIZES = [500, 1000, 10000]   # (replaced below by the sizes the data has)
SEC = 3   # (the section this is, set by the report)
COL = {"plain": "var(--s2)", "graph": "var(--s3)", "rust": "var(--s4)", "interp": "var(--s5)"}

def fms(x):
    if x is None: return "…"
    return f"{x:,.0f}" if x >= 100 else f"{x:.1f}" if x >= 10 else f"{x:.2f}"
def fx(r):
    return "…" if r is None else f"{r:,.0f}×" if r >= 100 else f"{r:.1f}×" if r >= 10 else f"{r:.2f}×"

RUST_J = []
def load():
    meta, runs = {}, {}
    if not os.path.exists(PATH): return meta, runs
    for line in open(PATH):
        line = line.strip()
        if not line.startswith("{"): continue
        j = json.loads(line)
        if "meta" in j: meta = j["meta"]; continue
        if "rust" in j: RUST_J.append(j); continue
        runs.setdefault((j["n"], j["K"], j["mode"]), []).append(j)
    return meta, runs
META, RUNS = load()
med = lambda xs: statistics.median(xs) if xs else None
SIZES = sorted({n for (n, _, _) in RUNS}) or SIZES
SIZES_I = [n for n in SIZES if any(m == "interp" and nn == n for (nn, _, m) in RUNS)]   # sizes also run interpreted
_PAL = ["var(--s1)", "var(--s2)", "var(--s3)", "var(--s4)", "var(--s5)", "var(--s6)", "var(--s7)", "var(--s8)"]
for i, n in enumerate(SIZES): COL[n] = _PAL[i % len(_PAL)]

def cfg(n, k, mode):
    """the medians of one configuration: each run's median repair, then the median over rounds; times in ms"""
    rs = [r for r in RUNS.get((n, k, mode), []) if r["ok"]]
    if not rs: return None
    g = lambda f: med([f(r) for r in rs])
    rk = "stream_us" if all("stream_us" in r for r in rs) else "repair_us"
    return {"repair": g(lambda r: med(r[rk]) / 1e3), "p90": g(lambda r: sorted(r[rk])[int(0.9 * (len(r[rk]) - 1))] / 1e3),
            "whole": g(lambda r: med(r["repair_us"]) / 1e3), "tree": rk == "stream_us",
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
def _rj(kind, target, n, f="ms"):
    xs = [j[f] for j in RUST_J if j["rust"] == kind and j["target"] == target and j["n"] == n and j.get(f) is not None]
    return med(xs)
def arr_sort(target, n):
    """the runtime's arraySort, ms: from this dataset's own job if it timed it, else data/rust-wasm.txt"""
    v = _rj("arraySort", target, n)
    if v is None and n in RW_ARR: v = med(RW_ARR[n][target])
    return v
def rust_wasm(n):
    """Rust's sort as Wasm: the runtime's arraySort compiled to wasm32, ms (the tables' Rust)"""
    return arr_sort("wasm", n)
def ord_sort(target, n, unstable=False):
    v = _rj("ordinary", target, n, "unstable_ms" if unstable else "ms")
    if v is None:
        xs = RW_ORD.get((target, n)); v = med([x[1 if unstable else 0] for x in xs]) if xs else None
    return v
RUST_IN_JOB = bool(RUST_J)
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
        if arr_sort("native", n) is None and ord_sort("native", n) is None: continue
        an, aw = arr_sort("native", n), arr_sort("wasm", n)
        on, ow = ord_sort("native", n), ord_sort("wasm", n)
        us = lambda x: fms(x * 1000) if x else "…"
        rr.append([f"{n:,}", us(on), us(ow), fx(ow / on) if on and ow else "…", fms(an), fms(aw), fx(aw / an) if an and aw else "…"])
    RUSTTAB = (table(f"Rust's sorts, native against Wasm (the one place this report compares them), {'in the same job as everything else' if RUST_IN_JOB else 'one GitHub job' + (' (run ' + RW_RUN + ')' if RW_RUN else '')}: an ordinary Rust sort (slice::sort) of n plain integers, median of 201 sorts a round, three rounds; and the runtime's arraySort over Fumola's values, as the bench times it, five rounds. The ratio is Wasm time ÷ native time; the ordinary sort in microseconds, the runtime's in milliseconds.",
                   ["elements", "ordinary Rust sort, native, µs", "as Wasm, µs", "Wasm ÷ native", "the runtime's arraySort, native, ms", "as Wasm, ms", "Wasm ÷ native"], rr) if rr else "")
    N["rust_slow"] = {n: arr_sort("wasm", n) / arr_sort("native", n) for n in SIZES if arr_sort("wasm", n) and arr_sort("native", n)}
    N["ord_slow"] = {n: ord_sort("wasm", n) / ord_sort("native", n) for n in SIZES if ord_sort("native", n) and ord_sort("wasm", n)}
    # ---- 3.1 setup
    out.append(f'''<h3 id="setup">{SEC}.1 The setup</h3>
<p><b>Three sorts of the same input, timed in one Fumola process: Rust's sort, a plain merge sort written in Fumola, and the same merge sort written with Adapton's DCG, whose first run builds the DCG and whose repairs follow single removals. Every configuration ran compiled to Wasm{(', and, up to ' + f'{max(SIZES_I):,}' + ' elements, interpreted too') if SIZES_I else ''}, in one job on one machine.</b></p>
<ul>
<li><b>The code.</b> All three sorts, at the commit measured, with notes in the margin on how the version with DCG differs from the plain one: <a href="code.html">the code measured</a>.</li>
<li><b>The input.</b> n pairs (symbol, number), seed 10, at n = {', '.join(f'{n:,}' for n in SIZES)}{(' (from ' + f'{min(n for n in SIZES if n not in SIZES_I):,}' + ' up, compiled only, at the chunk levels near the good ones: interpreted, those sizes take hours)') if [n for n in SIZES if n not in SIZES_I] else ''}. The chunk level K sets the grain: a chunk ends where a symbol's level reaches K, so a chunk holds about 2<sup>K</sup> elements; the largest K measured at each size is a single chunk. Sticky ancestors at level K + 3.</li>
<li><b>What “Rust's sort” is, and where everything runs.</b> Compiled Fumola runs as Wasm (wasmtime 25, Cranelift), so every table and plot compares it with Rust's sort running as Wasm too: Fumola's <code>arraySort</code> primitive, the runtime's stable merge sort over Fumola's values (reference-counted, numbers as big integers), compiled to wasm32-wasip1 and run by the same wasmtime, timed inside the program around one call. Only the comparison below is Wasm against native. One asymmetry remains, in the version with DCG's favor: in the compiled runs only Fumola's code is Wasm, while the DCG's operations and Rust's sort of each chunk run as native code in the runtime; the runtime as Wasm runs 1.46 to 1.63× slower (section 3.6).</li>
<li><b>The edits.</b> {META.get("count", 30)} removals, at the same randomly chosen positions in every run. Each runs inside a scratch branch of the DCG, which is put back afterwards, so every repair starts from the same first run.</li>
<li><b>The output, demanded incrementally.</b> {"The sorted output is a level tree over the merge sort's sorted chunk stream, built as the input's tree is, each node a named thunk (Matthew's design): the first run ends when its root is forced, and a repair when its root is forced again, so demanding the output costs the edit's path, not a walk of every chunk. Reading the whole output into one array, as a sort from scratch gives it, is timed apart (section " + str(SEC) + ".6)." if any(x and x.get("tree") for x in C.values()) else "A repair ends when the sorted output is forced, every chunk; reading the whole output into one array is included."}</li>
<li><b>What a time is.</b> A run's repair time is the median over its removals; each number in this section is the median over {META.get("rounds", 3)} rounds, interpreted and compiled interleaved, so drift in the machine falls on both alike. All of it is from {E(BUILD)}; Appendix A says how to run it again.</li>
<li><b>Checked.</b> {sum(1 for n in SIZES for k in ks(n) if c(n, k))} configurations ({CONFIGS} of them interpreted and compiled), {REPAIRS:,} repairs: every removal's DCG counts (cache misses, re-evaluations, elements re-sorted, elements merged) are {"the same" if AGREE else "NOT the same"} interpreted and compiled, and {"none" if not WRONG else WRONG} of the outputs {"is" if not WRONG else "are"} wrong.</li>
</ul>
{RUSTTAB}
<p class="defs"><b>How the numbers are said.</b> A <b>speedup</b> is one time divided by another, and the text names both: “compiled is 5× faster (interpreted time ÷ compiled time)”. The DCG's <b>overhead</b> is the first run with DCG, which builds it, divided by the plain sort's one run: the price of the first output. The <b>crossover</b> is where two straight lines meet. Over x edits, each way of keeping the output current costs y = ax + b in total: from scratch, with no DCG, a = b = one run from scratch; with DCG, a is one repair, and b is the first run, which builds the DCG and produces the first output. The lines meet at x = (b with DCG − b from scratch) ÷ (a from scratch − a with DCG), and the crossover is that x rounded up: the number of edits after which the DCG has cost less in total. When a with DCG is no less than a from scratch, the DCG's line never comes down to meet the other: “never”.</p>''')

    # ---- 3.2 interpreted against compiled
    sp = lambda n, k, f: (val(n, k, f, "interp") / val(n, k, f)) if val(n, k, f) and val(n, k, f, "interp") else None
    SI = SIZES_I or SIZES
    pts_r = {n: [(k, sp(n, k, "repair")) for k in ks(n)] for n in SI}
    pts_f = {n: [(k, sp(n, k, "first")) for k in ks(n)] for n in SI}
    allr = [y for n in SI for (_, y) in pts_r[n] if y]; allf = [y for n in SI for (_, y) in pts_f[n] if y]
    worst = min((y, n, k) for n in SI for (k, y) in pts_r[n] if y)
    N.update(rep_lo=min(allr), rep_hi=max(allr), first_lo=min(allf), first_hi=max(allf), worst=worst)
    plain_sp = {n: at_size(n, "plain", "interp") / at_size(n, "plain") for n in SI}
    rising = all(pts_r[n][0][1] and pts_r[n][-1][1] and pts_r[n][0][1] < pts_r[n][-1][1] for n in SI)
    TREND = ("The gain is smallest with the finest chunks, whose time is mostly the DCG's own bookkeeping, already in Rust, and largest with coarse chunks, which are mostly Fumola code."
             if rising else "The gain does not simply grow with the chunks at every size (Figure " + str(F[0]) + ").")
    N["plain_sp"] = plain_sp
    kmax = max(max(ks(n)) for n in SIZES)
    inner = (panel(70, 40, 310, 220, "A repair with DCG: interpreted ÷ compiled", [{"name": f"{n:,} elements", "color": COL[n], "pts": pts_r[n], "label": f"{n:,}"} for n in SI],
                   list(range(0, kmax + 1, 2)), lambda y, full=False: f"{y:.1f}×" if y < 10 else f"{y:.0f}×", ylog=True, ylab="speedup", xlog=False, xlab="chunk level K")
             + panel(480, 40, 310, 220, "The first run with DCG: interpreted ÷ compiled", [{"name": f"{n:,} elements", "color": COL[n], "pts": pts_f[n], "label": f"{n:,}"} for n in SI],
                     list(range(0, kmax + 1, 2)), lambda y, full=False: f"{y:.1f}×" if y < 10 else f"{y:.0f}×", ylog=True, ylab="speedup", xlog=False, xlab="chunk level K"))
    rows = [[f"{n:,}", fx(min(y for _, y in pts_r[n] if y)) + " to " + fx(max(y for _, y in pts_r[n] if y)), fx(min(y for _, y in pts_f[n] if y)) + " to " + fx(max(y for _, y in pts_f[n] if y)),
             fx(plain_sp[n])] for n in SI]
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
    grows = all(N["best"][a][0] <= N["best"][b][0] for a, b in zip(SIZES, SIZES[1:]))
    mid = [n for n in SIZES if n not in single]
    def _names(ns): return ", ".join(f"{n:,}" for n in ns[:-1]) + (" and " if len(ns) > 1 else "") + f"{ns[-1]:,}" if ns else ""
    KWORDS = ("A middle level, which grows with the input" if not single and grows else
              ("A single chunk at " + _names(single) + " elements" + ("; a middle level from " + f"{min(mid):,}" + " up" if mid else "")) if single else
              "It depends on the size")
    inner = panel(70, 40, 720, 260, "A repair with DCG, compiled, by chunk level", [{"name": f"{n:,} elements", "color": COL[n], "pts": [(k, val(n, k, "repair")) for k in ks(n)], "label": f"{n:,}"} for n in SIZES],
                  list(range(0, kmax + 1)), lambda y, full=False: fnum(y, full) + (" ms" if full else ""), ylog=True, ylab="ms", xlog=False, xlab="chunk level K (larger: fewer, bigger chunks)")
    out.append(f'''<h3 id="q-k">{SEC}.3 Which chunk level K makes a repair fastest, at each size?</h3>
<p><b>{KWORDS} ({", ".join(f"K = {N['best'][n][0]} at {n:,}" for n in SIZES)}{("; at " + _names(single) + " elements that level, and every level above it, is a single chunk") if single else ""}). {"The finest chunks pay the DCG's overhead on every element; the coarsest re-sort, and pass along, nearly everything." if not single else "The finest chunks pay the DCG's overhead on every element. Compiled, Fumola passes elements along cheaply enough that one chunk, re-sorted whole by Rust, is fastest at the smaller sizes" + ((f"; at {mid[-1]:,} elements one chunk is " + ("close behind the best" if val(mid[-1], max(ks(mid[-1])), 'repair') <= 1.25 * N['best'][mid[-1]][1] else "well behind the best") + f" ({fms(val(mid[-1], max(ks(mid[-1])), 'repair'))} ms against {fms(N['best'][mid[-1]][1])}).") if mid else ".")}</b></p>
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
    def _soon(n):
        cs = [(crossover(val(n, k, "first"), val(n, k, "repair"), at_size(n, "plain")), val(n, k, "repair"), k) for k in ks(n) if val(n, k, "first") and val(n, k, "repair")]
        cs = [c for c in cs if c[0] is not None]
        return min(cs)[2] if cs else N["best"][n][0]
    sov = [val(n, _soon(n), "first") / at_size(n, "plain") for n in SIZES]
    ov = {n: [(k, val(n, k, "first") / at_size(n, "plain")) for k in ks(n) if val(n, k, "first")] for n in SIZES}
    rows = []
    for n in SIZES:
        k = N["best"][n][0]
        rows.append([f"{n:,}", f"K = {k}", fms(at_size(n, "plain")), fms(val(n, k, "first")), fx(val(n, k, "first") / at_size(n, "plain"))])
    N["overhead"] = {n: val(n, N["best"][n][0], "first") / at_size(n, "plain") for n in SIZES}
    inner = panel(70, 40, 720, 240, "The first run with DCG ÷ the plain sort, compiled", [{"name": f"{n:,} elements", "color": COL[n], "pts": ov[n], "label": f"{n:,}"} for n in SIZES],
                  list(range(0, kmax + 1)), lambda y, full=False: f"{y:.1f}×" if y < 10 else f"{y:.0f}×", ylog=True, ylab="first run with DCG ÷ plain sort", xlog=False, xlab="chunk level K")
    out.append(f'''<h3 id="q-overhead">{SEC}.5 What does building the DCG cost, before the first output?</h3>
<p><b>At the chunk level that repairs fastest, the first run takes {fx(min(N["overhead"].values()))} to {fx(max(N["overhead"].values()))} as long as the plain sort (first run with DCG ÷ one plain sort, both compiled); at the level that pays off soonest (section {SEC}.6), {fx(min(sov))} to {fx(max(sov))}. That is the investment a repair must earn back.{" It falls as chunks grow, since a coarser DCG has fewer nodes to build." if all(ov[n][0][1] > ov[n][-1][1] for n in SIZES) else ""}</b></p>
{fig(svg(860, 320, inner, "First run over plain sort by chunk level"), f"The DCG's overhead: the first run with DCG, which builds it, ÷ one plain sort from scratch, both compiled, by chunk level K. Log scale. From {E(BUILD)}.")}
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
        panels.append(panel(70 + (i % 3) * 310, 40 + (i // 3) * 300, 200, 220, f"{n:,} elements", ser, xs[::2] if len(xs) > 6 else xs, lambda y, full=False: fnum(y, full) + (" ms" if full else ""),
                            ylog=False, ylab="total ms", xlog=False, xlab="edits"))
        for (k, why) in ([(ks_, "pays off soonest")] + ([(kf, "repairs fastest")] if kf != ks_ else [])) if kf != ks_ else [(kf, "both")]:
            m, mr = cr(n, k), crossover(val(n, k, "first"), val(n, k, "repair"), rust)
            rp = val(n, k, "repair")
            nev = lambda beat, who: f"never (to beat: {fms(beat)} ms; {who} ÷ repair {fx(beat / rp)})"
            wh = val(n, k, "whole"); mw = crossover(val(n, k, "first"), wh, rust) if wh else None
            nevw = (f"never (Rust from scratch ÷ (repair + read-out) {fx(rust / wh)})" if wh else "…")
            rows.append([f"{n:,}", f"K = {k}", why, fms(val(n, k, "first")), fms(rp), fms(plain), (f"{m}" if m is not None else nev(plain, "plain sort")), (f"{mr}" if mr is not None else nev(rust, "Rust from scratch")),
                         fms(wh), (f"{mw}" if mw is not None else nevw)])
    # (Matthew, 2026-12-09: "I want to see the never's change, and I want to know what input size is required before it
    # happens") Rust from scratch ÷ the fastest repair, by size: at 1 or more, a repair beats Rust sorting everything
    rr_ = {n: rust_wasm(n) / N["best"][n][1] for n in SIZES if rust_wasm(n) and N["best"][n][1]}
    N["rust_over_repair"] = rr_
    wins = [n for n in SIZES if rr_.get(n, 0) >= 1]
    est = None
    big = [n for n in SIZES if n >= 10000 and n in rr_]
    if not wins and len(big) >= 3:
        import math as _m
        def fit(pts):
            xs = [_m.log(x) for x, _ in pts]; ys = [_m.log(y) for _, y in pts]; mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
            b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs); return my - b * mx, b
        a1, b1 = fit([(n, N["best"][n][1]) for n in big]); a2, b2 = fit([(n, rust_wasm(n)) for n in big])
        if b2 > b1: est = _m.exp((a1 - a2) / (b2 - b1))
        N["rust_fit"] = (b1, b2)
    N["rust_first_win"] = wins[0] if wins else None; N["rust_est"] = est
    if wins:
        lo10 = min([n for n in rr_ if n >= 10000] or [min(rr_)]); hi_ = max(rr_)
        grow_r, grow_s = N["best"][hi_][1] / N["best"][lo10][1], rust_wasm(hi_) / rust_wasm(lo10)
        RUSTLINE = ("Against Rust's sort, both as Wasm, “never” turns with size: one repair at the fastest chunk level costs "
                    + "; ".join((f"as much as Rust sorting everything at {n:,} elements ({fx(rr_[n])}, Rust from scratch ÷ repair)" if rr_[n] < 1.05 else f"less at {n:,} ({fx(rr_[n])})") for n in wins)
                    + f", and more at every smaller size. From {lo10:,} to {hi_:,} elements, a repair grows {fx(grow_r)} while Rust's sort grows {fx(grow_s)}: a repair pays for the edit's path, Rust's sort for the whole input.")
    else:
        lo_n, hi_n = min(rr_), max(rr_)
        trend = ("the gap narrows with size" if rr_[hi_n] > 1.2 * rr_[lo_n] else "the gap stays about the same across the sizes measured" if rr_[hi_n] > 0.8 * rr_[lo_n] else "the gap widens with size")
        RUSTLINE = (f"Against Rust's sort, both as Wasm, no size measured pays off yet: one repair costs more than Rust sorting everything; {trend}, Rust from scratch ÷ repair going from {fx(rr_[lo_n])} at {lo_n:,} elements to {fx(rr_[hi_n])} at {hi_n:,}"
                    + (f"; fitted to the sizes from 10,000 up, the two would meet near {est:,.0f} elements (an estimate from the trend, not a measurement)." if est else "."))
    rrpts = [(n, rr_[n]) for n in SIZES if n in rr_]
    rwpts = [(n, rust_wasm(n) / val(n, N["best"][n][0], "whole")) for n in SIZES if rust_wasm(n) and val(n, N["best"][n][0], "whole")]
    N["rust_over_whole"] = dict(rwpts)
    RRFIG_ARGS = lambda: fig(svg(860, 320, panel(70, 40, 600, 240, "Rust from scratch ÷ one repair with DCG, both as Wasm", [{"name": "Rust ÷ repair, at the fastest chunk level", "color": COL["graph"], "pts": rrpts, "label": "Rust ÷ repair"},
                                                                                       {"name": "Rust ÷ (repair + reading the whole output)", "color": COL["plain"], "pts": rwpts, "label": "÷ (repair + read-out)"},
                                                                                       {"name": "where a repair wins (1×)", "color": COL["rust"], "dash": True, "pts": [(rrpts[0][0], 1.0), (rrpts[-1][0], 1.0)], "label": "1×"}],
                                 [n for n, _ in rrpts if n in (500, 1000, 10000, 20000, 50000, 100000, 200000) or n == rrpts[-1][0]], lambda y, full=False: f"{y:.2f}×", ylog=True, ylab="Rust ÷ repair", xlog=True, xlab="elements"), "Rust from scratch over a repair, by size"),
                f"Where “never” turns: Rust's sort of everything, from scratch, ÷ one repair with DCG at the fastest chunk level, both as Wasm, by input size: the repair alone (to the output tree's root), and the repair plus reading the whole output into one array. At or above 1× (dashed), a single repair beats Rust sorting everything. Log scales. From {E(BUILD)}.")
    diff = [n for n in SIZES if N["soon"][n] != N["best"][n][0]]
    _kl = lambda ks_: " or ".join(str(k) for k in sorted(set(ks_)))
    _rng = lambda xs: ("no number of" if any(x is None for x in xs) else (f"{min(xs)}" if min(xs) == max(xs) else f"{min(xs)} to {max(xs)}"))
    out.append(f'''<h3 id="q-crossover">{SEC}.6 With the best settings, after how many edits has the DCG paid for itself, and from what size does one repair beat Rust's sort?</h3>
<p><b>Compiled, at the chunk level that pays off soonest, {(f"after {list(N['cross'].values())[0]} edit{'' if list(N['cross'].values())[0] == 1 else 's'} at every size, " + "from " + f"{min(SIZES):,}" + " to " + f"{max(SIZES):,}" + " elements") if len(set(N['cross'].values())) == 1 and None not in N['cross'].values() else ("after " + ", ".join((f"{N['cross'][n]} edit{'' if N['cross'][n] == 1 else 's'} at {n:,} elements (K = {N['soon'][n]})") if N['cross'][n] is not None else f"never at {n:,} elements" for n in SIZES))}, the first run plus the repairs has cost less in total than sorting from scratch after every edit. {(f"The level that repairs fastest is not always the one that pays off soonest: from {min(diff):,} elements up, K = " + _kl([N['best'][n][0] for n in diff]) + f" repairs fastest, but its first run costs more, so it pays off only after " + _rng([cr(n, N['best'][n][0]) for n in diff]) + " edits.") if diff else ""} {RUSTLINE}</b></p>
{fig(svg(990, 320 + 300 * ((len(SIZES) - 1) // 3), "".join(panels), "Cumulative time against edits"), f"Total time in ms against the number of edits, compiled: each line is y = ax + b. Sorting from scratch: a = b = one plain sort (one at the start, one after each edit). With DCG: b = its first run, a = one repair. Where the lines cross, the DCG has paid for itself. The level that pays off soonest, solid; the level that repairs fastest, dashed, where it differs; Rust's sort as Wasm, dashed, for reference. After the 2017 Adapton talk's plots. From {E(BUILD)}.")}
{table("The crossover, compiled: the chunk level that pays off soonest, and the one that repairs fastest where it differs. Each edit column counts the edits after which the total with DCG (its first run, then a repair per edit) is less than sorting from scratch at the start and after every edit. “Never” means one repair with DCG already costs more than one sort from scratch; in parentheses, the time a repair would have to beat (that sort's time from scratch) and the ratio of that sort from scratch ÷ one repair with DCG (for Rust: Rust from scratch ÷ repair with DCG), under 1× when the repair is slower. Rust's sort is the runtime's arraySort compiled to Wasm, as compiled Fumola is (section " + str(SEC) + ".1).", ["elements", "level", "chosen as", "first run with DCG, ms", "a repair with DCG, ms", "plain sort, ms", "edits until with DCG costs less than the plain sort", "… than Rust's sort, as Wasm", "a repair + reading the whole output into an array, ms", "edits until that costs less than Rust's sort"], rows)}
<p>Each line is y = ax + b over x edits: sorting from scratch, a = b = one sort; with DCG, a = one repair and b = the first run. The crossover is where they meet, x = (b with DCG − b from scratch) ÷ (a from scratch − a with DCG), rounded up; “never” where a with DCG ≥ a from scratch, so the lines do not meet.</p>
{RRFIG_ARGS() if len(rrpts) >= 2 else ""}''')

    # ---- 3.7 memory
    if any(val(n, k, "rss_mb") for n in SIZES for k in ks(n)):
        inner = panel(70, 40, 720, 240, "Peak memory, compiled", [{"name": f"{n:,} elements", "color": COL[n], "pts": [(k, val(n, k, "rss_mb")) for k in ks(n)], "label": f"{n:,}"} for n in SIZES],
                      list(range(0, kmax + 1)), lambda y, full=False: fnum(y, full) + (" MB" if full else ""), ylog=True, ylab="MB", xlog=False, xlab="chunk level K")
        hi = val(10000, min(ks(10000)), "rss_mb"); lo = val(10000, max(ks(10000)), "rss_mb")
        out.append(f'''<h3 id="q-memory">{SEC}.7 How much memory does the DCG take?</h3>
<p><b>{"Less with each level of K, down to the process's own floor" if hi and lo and hi > 1.5 * lo else "About the same at every level"}: at 10,000 elements, {fms(hi)} MB at K = {min(ks(10000))} and {fms(lo)} MB with a single chunk (peak resident memory of the whole process, compiled).</b></p>
{fig(svg(860, 320, inner, "Peak memory by chunk level"), f"Peak resident memory of the process, compiled, by chunk level K. Log scale. From {E(BUILD)}.")}''')
    N["fig_next"] = F[0]; N["build"] = BUILD
    return "\n".join(out), N
