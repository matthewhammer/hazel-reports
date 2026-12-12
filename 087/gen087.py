#!/usr/bin/env python3
"""^report(87), ^ticket(1003): change propagation in Fumola, a tech report: the chunk-size continuum in milliseconds.
Matthew, 2026-12-08, on ^report(85) #streams: "it seems like we need to measure the actual work, in terms of ms for this
trade-off analysis ... Let's do an article, like a tech report that a lab would create and publish themselves, talking about
the status of change propagation in Fumola." Reads 087/data/chunk-time-*.txt (Adapton/fumola tools/chunk-time-table.py,
run on GitHub runners); writes 087/index.html, data/meta.json, img/thumb.svg. Technical content only (087/NOTES.md)."""
import glob, html, json, math, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "tools"))
from _panel import panel, fnum  # noqa: E402  (^report(85)'s hand-drawn charts, with hover bubbles)
from _style import EXTRA, BUBBLE  # noqa: E402
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
TITLE = "Experimental Analysis of Demanded Computation Graphs for Interpreted Languages"
import blurbs as BLURBS  # noqa: E402
DESC = BLURBS.get("087") or TITLE

# ---- the data: one line a configuration (size n, chunk level K)
ROW = re.compile(r'inductive n=(\d+) K=(\d+) rss_kb=(\S+) wall_s=(\S+) (.*)$')
def parse():
    out = {}
    for f in sorted(glob.glob(os.path.join(HERE, "data", "chunk-time-*.txt"))):
        for line in open(f):
            m = ROW.match(line.strip())
            if not m: continue
            n, k, rss, wall, rest = int(m[1]), int(m[2]), m[3], m[4], m[5]
            if rest.startswith("ERROR"):
                out[(n, k)] = {"error": True, "rss_mb": float(rss) / 1024 if rss != "?" else None, "wall": float(wall) if wall != "?" else None}
                continue
            body = rest.strip('"')
            g = lambda key: int(re.search(key + r" (\d+)", body)[1])
            reps = re.findall(r"(\w+):\((\d+), (\d+), (\d+), (\d+), (\d+)\)(WRONG)?", body)
            removals = [{"at": a, "us": int(us), "miss": int(mi), "reev": int(re_), "sorted": int(so), "merged": int(me), "wrong": bool(w)}
                        for (a, us, mi, re_, so, me, w) in reps]
            plain = re.search(r"plain (\d+)", body)
            out[(n, k)] = {"chunks": g("chunks"), "cells": g("cells"), "nodes": g("nodes"), "native_ms": g("native") / 1000,
                           "plain_ms": int(plain[1]) / 1000 if plain else None,
                           "build_ms": g("build") / 1000, "rss_mb": float(rss) / 1024, "wall": float(wall), "removals": removals,
                           "wrong_build": " WRONG" in body.split(" root ")[0]}
    return out
D = parse()
SIZES = sorted({n for (n, _) in D})
def ok(n, k): x = D.get((n, k)); return x if x and not x.get("error") else None
def rep_ms(n, k):
    x = ok(n, k)
    return [r["us"] / 1000 for r in x["removals"]] if x else []
def q(xs, p):
    if not xs: return None
    s = sorted(xs); return s[min(len(s) - 1, max(0, int(round(p * (len(s) - 1)))))]
def fms(v):
    if v is None: return "–"
    return f"{v:,.0f}" if v >= 100 else (f"{v:.1f}" if v >= 1 else f"{v:.2f}")
def Ks(n): return sorted(k for (m, k) in D if m == n and ok(m, k))
def med(xs): return q(xs, .5)
def plain(n): v = [ok(n, k)["plain_ms"] for k in Ks(n) if ok(n, k)["plain_ms"]]; return med(v)
def native(n): return med([ok(n, k)["native_ms"] for k in Ks(n)])
def single(n):
    one = [k for k in Ks(n) if ok(n, k)["chunks"] == 1]
    return (one[0], med(rep_ms(n, one[0]))) if one else (None, None)
def best(n):
    cand = [(med(rep_ms(n, k)), k) for k in Ks(n) if ok(n, k)["chunks"] > 1]
    return min(cand) if cand else (None, None)
WRONG = sum(r["wrong"] for x in D.values() if not x.get("error") for r in x["removals"]) + sum(1 for x in D.values() if not x.get("error") and x["wrong_build"])
REPAIRS = sum(len(x["removals"]) for x in D.values() if not x.get("error"))
CONFIGS = sum(1 for x in D.values() if not x.get("error"))

# ---- Figure 1 (an illustration, made-up levels): the continuum, one removal at three chunk levels
LV = [0, 1, 0, 3, 0, 0, 2, 1, 0, 4, 1, 0, 0, 2, 0, 1]   # one per gap after element i (16 elements, 15 gaps used)
def fig1():
    o = []; W = 46; x0 = 150
    rows = [(0, "K = 0: a chunk per element", "every element a node: the finest graph; a removal repairs a path of tiny steps, each one interpreted"),
            (2, "K = 2: middle-sized chunks", "a chunk ends where a gap's level reaches 2; a removal re-sorts its chunk natively, then the merges above it"),
            (5, "K = 5: one chunk", "no gap reaches 5: the whole input is one chunk, and a removal is one native sort of everything")]
    rem = 7
    for r, (K, title, sub) in enumerate(rows):
        y = 40 + r * 118
        o.append(f'<text class="small" x="10" y="{y - 14}" font-weight="600">{E(title)}</text>')
        o.append(f'<text class="small" x="10" y="{y + 66}">{E(sub)}</text>')
        start = 0
        for i in range(16):
            cut = i == 15 or LV[i] >= K and K > 0 or K == 0
            if cut:
                hot = start <= rem <= i
                fill = "color-mix(in srgb, var(--warn) 22%, var(--paper))" if hot else "color-mix(in srgb, var(--good) 12%, var(--paper))"
                o.append(f'<rect x="{x0 + start * W - 150 + 10}" y="{y}" width="{(i - start + 1) * W - 6}" height="34" rx="5" fill="{fill}" stroke="{"var(--warn)" if hot else "var(--good)"}" stroke-width="1.6"/>')
                start = i + 1
        for i in range(16):
            cx = x0 + i * W - 150 + 10 + W / 2 - 3
            col = "var(--warn)" if i == rem else "var(--ink)"
            o.append(f'<text class="small" x="{cx}" y="{y + 22}" text-anchor="middle" fill="{col}"{" font-weight=\"700\"" if i == rem else ""}>{"✕" if i == rem else chr(97 + i)}</text>')
    o.append(f'<text class="small" x="10" y="{40 + 3 * 118 - 10}">orange: the chunk a removal of element h re-sorts; above it, the merges whose inputs changed are repaired, one interpreted step at a time</text>')
    return f'<svg class="fig" viewBox="0 0 780 {40 + 3 * 118}" role="img" aria-label="Sixteen elements cut into chunks three ways: a chunk per element, middle-sized chunks where a gap&apos;s level reaches 2, and one chunk for everything; removing one element re-sorts the chunk that holds it">' + "".join(o) + "</svg>"
FIG1 = fig1()
def fig_comp():
    o = []
    box = lambda x, y, w, h, fill, stroke="var(--ink)": f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
    t = lambda x, y, s, bold=False, anchor="start": f'<text class="small" x="{x}" y="{y}" text-anchor="{anchor}"{" font-weight=\"600\"" if bold else ""}>{E(s)}</text>'
    wasm = "color-mix(in srgb, var(--good) 14%, var(--paper))"; rust = "color-mix(in srgb, var(--warn) 14%, var(--paper))"
    o.append(box(10, 30, 270, 250, wasm, "var(--good)")); o.append(t(24, 54, "Compiled Fumola (Wasm)", True))
    for i, (a, b) in enumerate([("a merge, a loop", "self tail calls as loops"), ("small numbers", "inline words, inline arithmetic"), ("calls between bodies", "Wasm to Wasm, by entry"), ("patterns", "tested inline")]):
        o.append(box(24, 70 + i * 50, 242, 40, "var(--paper)")); o.append(t(34, 87 + i * 50, a, True)); o.append(t(34, 102 + i * 50, b))
    o.append(box(500, 30, 270, 250, rust, "var(--warn)")); o.append(t(514, 54, "Fumola's runtime (Rust)", True))
    for i, (a, b) in enumerate([("values", "reference-counted, a slot each"), ("the DCG", "thunks, forces, names, cells"), ("primitives", "Rust's sort of a chunk, …"), ("the interpreter", "forms not compiled")]):
        o.append(box(514, 70 + i * 50, 242, 40, "var(--paper)")); o.append(t(524, 87 + i * 50, a, True)); o.append(t(524, 102 + i * 50, b))
    # (arrowheads drawn, not markers: one browser drew a marker far from its line, Matthew 12-10)
    head = lambda x, y, left: (f'<path d="M{x + 9} {y - 5} L{x} {y} L{x + 9} {y + 5} Z" fill="var(--ink)"/>' if left else f'<path d="M{x - 9} {y - 5} L{x} {y} L{x - 9} {y + 5} Z" fill="var(--ink)"/>')
    arr = lambda y, s, back=False: (f'<path d="M{500 if back else 280} {y} H{288 if back else 492}" stroke="var(--ink)" stroke-width="1.5" fill="none"/>' + head(280 if back else 500, y, back) + t(390, y - 6, s, anchor="middle"))
    o.append(arr(92, "an element, a field, a size, a push"))
    o.append(arr(142, "thunk, force, a name, a cell"))
    o.append(arr(192, "a call to a primitive"))
    o.append(arr(242, "a form handed back"))
    o.append(arr(268, "the interpreter runs a compiled body", back=True))
    o.append(t(390, 300, "each arrow out is a host call: the word in, a slot looked up, the work done, a slot out", anchor="middle"))
    return f'<svg class="fig" viewBox="0 0 780 312" role="img" aria-label="Compiled Wasm bodies on the left, Fumola&apos;s Rust runtime on the right, and the calls between them: an element, a field, a size or a push; the graph&apos;s operations; primitives; forms handed back; and the interpreter running a compiled body.">{"".join(o)}</svg>'

# (M4) the bench itself, interpreted and mixed, paired in one run (tools/jit-bench.py)
JM = {}
_jm = os.path.join(HERE, "data", "jit-continuum.txt")
if os.path.exists(_jm):
    for l in open(_jm):
        m = re.match(r"n=(\d+) K=(\d+) removals=(\d+) counts_agree=(\w+) wrong=(\w+) repair_ms interp=([\d.]+) mixed=([\d.]+).*?build_ms interp=([\d.]+) mixed=([\d.]+) plain_ms interp=([\d.]+) mixed=([\d.]+)", l)
        if m:
            g = m.groups()
            JM[(int(g[0]), int(g[1]))] = dict(removals=int(g[2]), agree=g[3] == "True", wrong=g[4] == "True", ri=float(g[5]), rm=float(g[6]),
                                              bi=float(g[7]), bm=float(g[8]), pi=float(g[9]), pm=float(g[10]))
def jm(n, k, f): x = JM.get((n, k)); return x[f] if x else None
# ---- Figures 2 to 4: by chunk level K, one chart per input size
COL = {"rep": "var(--s1)", "p90": "var(--s1)", "plain": "var(--s2)", "native": "var(--s3)", "build": "var(--s4)"}
def by_k(n, f): return [(k, f(k)) for k in Ks(n)]
def fig_repair():
    parts = []
    for i, n in enumerate(SIZES):
        ox = 70 + (i % 2) * 420; oy = 40 + (i // 2) * 300
        xs = Ks(n)
        if len(xs) < 2: continue
        sr = [{"name": "repair, median", "color": COL["rep"], "pts": by_k(n, lambda k: med(rep_ms(n, k))), "label": "repair"},
              {"name": "repair, 90th percentile", "color": COL["p90"], "dash": True, "pts": by_k(n, lambda k: q(rep_ms(n, k), .9)), "label": None},
              {"name": "plain Fumola sort, from scratch", "color": COL["plain"], "dash": True, "pts": [(xs[0], plain(n)), (xs[-1], plain(n))], "label": "Fumola sort"},
              {"name": "native Rust sort, from scratch", "color": COL["native"], "dash": True, "pts": [(xs[0], native(n)), (xs[-1], native(n))], "label": "native sort"}]
        if any(jm(n, k, "rm") for k in xs):
            sr.append({"name": "repair, compiled to Wasm (mixed mode), median", "color": "var(--s5)", "pts": [(k, jm(n, k, "rm")) for k in xs if jm(n, k, "rm")], "label": "repair, compiled"})
        parts.append(panel(ox, oy, 290, 200, f"{n:,} elements: one removal, repaired", sr, xs, fnum, ylog=True, ylab="milliseconds", xlog=False, xlab="chunk level K (a chunk is about 2^K elements)"))
    rows = (len(SIZES) + 1) // 2
    return (f'<svg class="fig viz" viewBox="0 0 900 {40 + rows * 300}" role="img" aria-label="One chart per input size: the time to repair one removal, median and 90th percentile, by chunk level K, against a plain merge sort in Fumola and Rust&apos;s native sort, each from scratch">' + "".join(parts) + "</svg>")
def fig_memory():
    parts = []
    for i, n in enumerate(SIZES):
        ox = 70 + (i % 2) * 420; oy = 40 + (i // 2) * 300
        xs = Ks(n)
        if len(xs) < 2: continue
        sr = [{"name": "peak memory, MB", "color": "var(--s1)", "pts": by_k(n, lambda k: ok(n, k)["rss_mb"]), "label": "peak MB"},
              {"name": "DCG nodes after the build", "color": "var(--s2)", "dash": True, "pts": by_k(n, lambda k: ok(n, k)["nodes"]), "label": "DCG nodes"}]
        parts.append(panel(ox, oy, 290, 200, f"{n:,} elements: memory and DCG", sr, xs, fnum, ylog=True, ylab="MB, or nodes", xlog=False, xlab="chunk level K"))
    rows = (len(SIZES) + 1) // 2
    return (f'<svg class="fig viz" viewBox="0 0 900 {40 + rows * 300}" role="img" aria-label="One chart per input size: the process&apos;s peak memory and the graph&apos;s nodes after the build, by chunk level K">' + "".join(parts) + "</svg>")
def fig_build():
    parts = []
    for i, n in enumerate(SIZES):
        ox = 70 + (i % 2) * 420; oy = 40 + (i // 2) * 300
        xs = Ks(n)
        if len(xs) < 2: continue
        sr = [{"name": "the first run with DCG, from scratch", "color": COL["build"], "pts": by_k(n, lambda k: ok(n, k)["build_ms"]), "label": "first run with DCG"},
              {"name": "plain Fumola sort, from scratch", "color": COL["plain"], "dash": True, "pts": [(xs[0], plain(n)), (xs[-1], plain(n))], "label": "Fumola sort"},
              {"name": "native Rust sort, from scratch", "color": COL["native"], "dash": True, "pts": [(xs[0], native(n)), (xs[-1], native(n))], "label": "native sort"}]
        parts.append(panel(ox, oy, 290, 200, f"{n:,} elements: the first run", sr, xs, fnum, ylog=True, ylab="milliseconds", xlog=False, xlab="chunk level K"))
    rows = (len(SIZES) + 1) // 2
    return (f'<svg class="fig viz" viewBox="0 0 900 {40 + rows * 300}" role="img" aria-label="One chart per input size: the first run with the graph, by chunk level K, against both sorts from scratch">' + "".join(parts) + "</svg>")
FIG2, FIG3, FIG4 = fig_repair(), fig_memory(), fig_build()

# ---- tables
def tab_summary():
    rows = []
    for n in SIZES:
        fine = [k for k in Ks(n) if k <= 1]
        fk = fine[0] if fine else None
        b, bk = best(n); sk, s = single(n)
        rows.append(f'<tr><td>{n:,}</td><td>{fms(native(n))}</td><td>{fms(plain(n))}</td>'
                    f'<td>{fms(med(rep_ms(n, fk))) if fk is not None else "–"}{f" (K = {fk})" if fk is not None else ""}</td>'
                    f'<td>{fms(b)} (K = {bk})</td><td>{fms(s)}{f" (K = {sk})" if sk is not None else ""}</td>'
                    f'<td>{(plain(n) / b):.1f}×</td><td>{(plain(n) / s):.1f}×</td></tr>' if b and s else
                    f'<tr><td>{n:,}</td><td colspan="7">not yet</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th>elements</th><th>native sort, ms</th><th>Fumola sort, ms</th><th>repair, finest, ms</th>'
            '<th>repair, best middle K, ms</th><th>repair, one chunk, ms</th><th>Fumola sort ÷ best middle</th><th>Fumola sort ÷ one chunk</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')
def tab_all():
    rows = []
    for (n, k) in sorted(D):
        x = D[(n, k)]
        if x.get("error"):
            rows.append(f'<tr><td>{n:,}</td><td>{k}</td><td colspan="9">did not finish (peak {fms(x["rss_mb"])} MB, {fms(x["wall"])} s)</td></tr>'); continue
        r = rep_ms(n, k)
        rows.append(f'<tr><td>{n:,}</td><td>{k}</td><td>{x["chunks"]:,}</td><td>{x["nodes"]:,}</td><td>{fms(x["rss_mb"])}</td><td>{fms(x["build_ms"])}</td>'
                    f'<td>{fms(med(r))}</td><td>{fms(q(r, .9))}</td><td>{fms(max(r))}</td><td>{fms(x["plain_ms"])}</td><td>{fms(x["native_ms"])}</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th>elements</th><th>K</th><th>chunks</th><th>DCG nodes</th><th>peak MB</th><th>build, ms</th>'
            '<th>repair, median ms</th><th>90th</th><th>worst</th><th>Fumola sort, ms</th><th>native sort, ms</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>')
TAB_RUST = ('<div class="wrap"><table class="nums"><thead><tr><th class="l">benchmark (1,000,000 elements)</th><th>first run ÷ native</th><th>one update, ms</th><th>native rerun ÷ update</th></tr></thead><tbody>'
            '<tr><td class="l">fold (max)</td><td>2.07</td><td>0.05</td><td>62×</td></tr>'
            '<tr><td class="l">filter</td><td>2.24</td><td>0.11</td><td>49×</td></tr>'
            '<tr><td class="l">map to strings</td><td>1.12</td><td>0.20</td><td>378×</td></tr>'
            '<tr><td class="l">reverse, over a level tree</td><td>3.23</td><td>0.10</td><td>28×</td></tr></tbody></table></div>')
TABLE_LABELS = ["The two questions answered at each size: both sorts from scratch, and one removal repaired at the finest, the best middle and the coarsest chunk level (medians).",
                "Where a repair's time goes, by chunk level: the repair alone (to the sorted stream), split by a fit into the DCG's evaluations, merging in Fumola and re-sorting natively; and reading the output apart (means).",
                "Report 87's bench compiled to Wasm in mixed mode, against the interpreter, paired: the same program, input and removals run twice in one job, medians over the removals; the compiled plain sort for comparison.",
                "Fumola compiled to Wasm against the interpreter: a chunked merge sort of 8,192 elements with DCG, the build from scratch and one removal repaired, by chunk size; the same program and answers, one run each.",
                "Where one compiled repair's time goes (median over 31 removals, one GitHub job): self time in the compiled Wasm; in the host imports it calls (values crossing in and out, arrays, tuples, fields, calls between compiled functions); in forms handed back to the interpreter (the DCG's brackets among them); in the interpreter's primitives (the native chunk sort among them); the rest rounds to zero. Profiling adds the difference between the first two columns, most of it to the imports.",
                "The changes to the boundary, timed against each other in one job on one GitHub runner (run 48379262211): the interpreter, and the compiled code with none of them (step 0, which keeps two smaller fixes made alongside: cheaper element reads and sizes, and tail positions in switches and blocks), in-place pushes (step 1), also calls by entry and inline patterns (step 2), also switches on a tuple without building it (step 3), and also direct handles (step 4), switched by FUMOLA_JIT_STEPS in one build; medians over 30 removals, then over 3 interleaved rounds. Every variant's counts agree with the interpreter's.",
                "Adapton in Rust with chunked sequences (IODyn, 2017): its first run against native Rust, one update, and the speedup over re-running native; one random insertion, a 2015 laptop.",
                "The builds and the runs.",
                "Earlier interpreted runs (Appendix C), every configuration: the DCG and memory a first run with DCG makes, the repair of one removal (median, 90th percentile, worst over the removals), and both sorts from scratch.",
                "A removal inside a chunk against one that crosses a boundary, joining two chunks: the same input, 30 of each at every chunk level, medians."]

TABLE_LABELS_ALL = list(TABLE_LABELS)
JIT = [tuple(float(x) for x in l.split()) for l in open(os.path.join(HERE, "data", "jit-m3.txt")) if l.strip() and not l.startswith("#")]
def tab_mixed():
    rows = "".join(f'<tr><td>{n:,}</td><td>{k}</td><td>{fms(x["ri"])}</td><td>{fms(x["rm"])}</td><td>{x["ri"] / x["rm"]:.1f}×</td>'
                   f'<td>{fms(x["bi"])}</td><td>{fms(x["bm"])}</td><td>{fms(x["pm"])}</td></tr>' for (n, k), x in sorted(JM.items()))
    return ('<div class="wrap"><table class="nums"><thead><tr><th>elements</th><th>K</th><th>repair, interpreted, ms</th><th>repair, compiled, ms</th><th>repair speedup</th>'
            '<th>build, interpreted, ms</th><th>build, compiled, ms</th><th>Fumola sort, compiled, ms</th></tr></thead><tbody>' + rows + '</tbody></table></div>')
def jbest(n):
    c = [(x["rm"], k) for (m, k), x in JM.items() if m == n]
    return min(c) if c else (None, None)
def jsp(n, which):
    c = [x["ri"] / x["rm"] for (m, k), x in JM.items() if m == n]
    return (min(c) if which == "min" else max(c)) if c else 0
# ---- where a compiled repair's time goes (tools/jit-prof.py on GitHub; self time by boundary, cut at the program's clock reads)
def parse_prof():
    out, cur = {}, None
    p = os.path.join(HERE, "data", "jit-prof.txt")
    if not os.path.exists(p): return out
    for line in open(p):
        m = re.match(r"n=(\d+) K=(\d+) (mixed|interp) .*repair_ms unprofiled=([\d.]+) profiled=([\d.]+)", line)
        if m:
            cur = (int(m[1]), int(m[2]), m[3]); out[cur] = {"un": float(m[4]), "pr": float(m[5])}; continue
        m = re.match(r"\s+repair, median of \d+ by category: total=([\d.]+)ms (.*)", line)
        if m and cur:
            out[cur]["parts"] = {k: float(v) for k, v in re.findall(r"(\w+)=([\d.]+)ms", m[2])}
    return out
JP = parse_prof()
# (section 3.4) self time by phase, the first run and a repair, from the profile taken after boundary steps 1 and 2
def parse_phases():
    out, cur = {}, None
    p = os.path.join(HERE, "data", "jit-prof-unbox2.txt")
    if not os.path.exists(p): return out
    for line in open(p):
        m = re.match(r"n=(\d+) K=(\d+) (mixed|interp) ", line)
        if m:
            cur = (int(m[1]), int(m[2])) if m[3] == "mixed" else None; continue
        m = re.match(r"\s+(build|repair, median of \d+ by category): total=([\d.]+)ms (.*)", line)
        if m and cur:
            out.setdefault(cur, {})["first" if m[1] == "build" else "repair"] = {k: float(v) for k, v in re.findall(r"(\w+)=([\d.]+)ms", m[3])}
    return out
PH = parse_phases()
PHASE_PARTS = [("compiled Wasm", ("wasm",)), ("crossings: the runtime's operations, called from Wasm", ("import",)),
               ("the runtime's primitives (DCG operations, Rust's sort)", ("primcall",)), ("forms handed back to the interpreter", ("deleg", "mcall", "dot", "var")),
               ("interpreted, before a body is compiled", ("interp",)), ("compiling", ("compile",))]
def phase_share(n, k, phase, keys):
    x = PH.get((n, k), {}).get(phase); 
    if not x: return None
    return 100 * sum(x.get(q, 0) for q in keys) / (sum(x.values()) or 1)
def tab_phases():
    cfgs = [c for c in [(10000, 6), (10000, 16), (1000, 4)] if c in PH]
    if not cfgs: return ""
    head = "".join(f"<th>{n:,}, K = {k}: first run with DCG</th><th>a repair with DCG</th>" for (n, k) in cfgs)
    rows = "".join("<tr><td class=\"l\">" + name + "</td>" + "".join(f"<td>{phase_share(n, k, 'first', keys):.0f}%</td><td>{phase_share(n, k, 'repair', keys):.0f}%</td>" for (n, k) in cfgs) + "</tr>" for name, keys in PHASE_PARTS)
    return (f'<div class="wrap" data-cap="Where compiled time goes, by phase: self time in each part of the first run with DCG (which builds the DCG) and of a median repair with DCG, as a share of the profiled time; from the profile after boundary steps 1 and 2 (data/jit-prof-unbox2.txt). The profiler adds about a third to a repair, mostly charged to the crossings."><table class="nums"><thead><tr><th class="l">where</th>' + head + "</tr></thead><tbody>" + rows + "</tbody></table></div>")
def tab_prof():
    rows = []
    for (n, k, mode), x in sorted(JP.items()):
        if mode != "mixed" or "parts" not in x: continue
        p = x["parts"]; t = sum(p.values())
        cell = lambda v: f"<td>{v:.1f} ({100 * v / t:.0f}%)</td>"
        rows.append(f'<tr><td>{n:,}</td><td>{k}</td><td>{x["un"]:.1f}</td><td>{x["pr"]:.1f}</td>' + cell(p.get("wasm", 0)) + cell(p.get("import", 0))
                    + cell(p.get("deleg", 0)) + cell(p.get("primcall", 0)) + '</tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th>elements</th><th>K</th><th>repair, ms</th><th>repair, profiled, ms</th><th>compiled Wasm, ms</th>'
            '<th>host imports, ms</th><th>handed back, ms</th><th>primitives, ms</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>') if rows else ""
# ---- the boundary changes, paired: one job, one runner, rounds interleaved (tools/jit-steps.py, FUMOLA_JIT_STEPS)
def parse_steps():
    out = {}
    p = os.path.join(HERE, "data", "jit-steps.txt")
    if not os.path.exists(p): return out
    for line in open(p):
        m = re.match(r"n=(\d+) K=(\d+) rounds=(\d+) counts_agree=(\w+)", line)
        if not m: continue
        v = {name: {"r": float(r), "p": float(pl), "b": float(bu)} for name, r, pl, bu in re.findall(r"(\w+) repair=([\d.]+) plain=([\d.]+) build=([\d.]+)", line)}
        v["ok"] = m[4] == "True"; v["rounds"] = int(m[3])
        out[(int(m[1]), int(m[2]))] = v
    return out
ST = parse_steps()
def tab_unbox():
    rows = []
    have = [c for c in ["steps0", "steps1", "steps2", "steps3", "steps4"] if ST and all(c in v for v in ST.values())]
    last = have[-1] if have else "steps2"
    cols = have
    for (n, k), v in sorted(ST.items()):
        rows.append(f'<tr><td>{n:,}</td><td>{k}</td><td>{fms(v["interp"]["r"])}</td>' + "".join(f'<td>{fms(v[c]["r"])}</td>' for c in cols) +
                    f'<td>{v["steps0"]["r"] / v[last]["r"]:.2f}×</td><td>{v["interp"]["r"] / v[last]["r"]:.1f}×</td>'
                    f'<td>{fms(v["steps0"]["p"])}</td><td>{fms(v[last]["p"])}</td></tr>')
    L = last[-1]
    return ('<div class="wrap"><table class="nums"><thead><tr><th>elements</th><th>K</th><th>repair, interpreted, ms</th><th>compiled, step 0, ms</th>'
            + "".join(f'<th>step {c[-1]}, ms</th>' for c in cols[1:]) +
            f'<th>step {L} against step 0</th><th>step {L} against interpreted</th><th>plain sort, step 0, ms</th><th>step {L}, ms</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>') if rows else ""
def stp(n, k, a, b, what="r"):
    v = ST.get((n, k)); return v[a][what] / v[b][what] if v else 0
def jprof(n, k, part):
    x = JP.get((n, k, "mixed"), {}); p = x.get("parts", {}); t = sum(p.values()) or 1
    return 100 * p.get(part, 0) / t
def tab_jit():
    rows = "".join(f'<tr><td>{int(c):,}</td><td>{int(k):,}</td><td>{fms(bi)}</td><td>{fms(bc)}</td><td>{bi / bc:.0f}×</td><td>{fms(ri)}</td><td>{fms(rc)}</td><td>{ri / rc:.0f}×</td></tr>'
                   for (_, c, k, bi, bc, ri, rc) in JIT)
    return ('<div class="wrap"><table class="nums"><thead><tr><th>elements a chunk</th><th>chunks</th><th>build, interpreted, ms</th><th>build, compiled, ms</th><th>build speedup</th>'
            '<th>repair, interpreted, ms</th><th>repair, compiled, ms</th><th>repair speedup</th></tr></thead><tbody>' + rows + '</tbody></table></div>')

def S(n, f, default="…"):
    try: return f(n)
    except Exception: return default
# ---- inside a chunk or across a boundary (a reader's question; MODE=kinds runs, 087/data/chunk-kinds-*.txt)
def parse_kinds():
    out = {}
    for f in sorted(glob.glob(os.path.join(HERE, "data", "chunk-kinds-*.txt"))):
        for line in open(f):
            m = ROW.match(line.strip())
            if not m or m[5].startswith("ERROR"): continue
            n, k = int(m[1]), int(m[2])
            ts = {"b": [], "i": [], "parts": []}
            for tag, us, mi, rv, so, me, tr in re.findall(r"\b([bi])\d+:\((\d+), (\d+), (\d+), (\d+), (\d+)(?:, (\d+))?\)", m[5]):
                ts[tag].append(int(us) / 1000)
                if tr: ts["parts"].append({"total": int(us) / 1000, "repair": int(tr) / 1000, "evals": int(mi) + int(rv), "sorted": int(so), "merged": int(me)})
            out[(n, k)] = ts
    return out
DK = parse_kinds()
def kinds_rows():
    rows = []
    for (n, k), ts in sorted(DK.items()):
        b, i = med(ts["b"]), med(ts["i"])
        rows.append(f'<tr><td>{n:,}</td><td>{k}</td><td>{len(ts["i"])}</td><td>{fms(i)}</td><td>{len(ts["b"])}</td><td>{fms(b)}</td><td>{(b / i):.2f}×</td></tr>' if b and i else
                    f'<tr><td>{n:,}</td><td>{k}</td><td colspan="5">{len(ts["i"])} inside, {len(ts["b"])} across</td></tr>')
    return rows
def _ratio_range(n, ks):
    rs = [med(DK[(n, k)]["b"]) / med(DK[(n, k)]["i"]) for k in ks if (n, k) in DK and DK[(n, k)]["b"] and DK[(n, k)]["i"]]
    return f"{min(rs):.2f} to {max(rs):.2f}×" if rs else "…"
KINDS_ANSWER = (f"<b>About the same: the chunk size sets the cost, not where the edit falls.</b> Through the useful middle of the continuum, a removal that crosses a boundary costs {_ratio_range(1000, range(1, 8))} what one inside a chunk costs at 1,000 elements (K = 1 to 7), and {_ratio_range(10000, range(2, 7))} at 10,000 (K = 2 to 6): joining two chunks re-sorts their union, natively, and renames one leaf, and the graph above barely changes. With a few large chunks the comparison is noisy, as the 30 boundary removals repeat the few boundaries there are, and crossing comes out cheaper as often as dearer; with one chunk there is no boundary to cross. "
                + "Measured on the same input at each chunk level: 30 removals of elements inside a chunk and 30 of elements that start one, whose removal joins it to the chunk before, each evenly spread over the input, on one GitHub runner a size (medians below). "
                + '<div class="wrap" data-cap="' + E(TABLE_LABELS[-1]) + '"><table class="nums"><thead><tr><th>elements</th><th>K</th><th>inside: removals</th><th>inside: median ms</th><th>across: removals</th><th>across: median ms</th><th>across ÷ inside</th></tr></thead><tbody>'
                + "".join(kinds_rows()) + "</tbody></table></div>") if DK else (
                "Being measured now: at each chunk level, 30 removals of elements inside a chunk against 30 of elements that start one, whose removal joins two chunks, on the same input, at 1,000 and 10,000 elements (<code>MODE=kinds</code>). A first trial at 300 elements and K = 2 ran both kinds in 13 to 23 ms; the full comparison will appear here.")
# ---- where a repair's time goes (a reader's question): the repair alone (to the sorted stream) fitted, per size, to its
# graph evaluations, the elements merged in Fumola, and the elements re-sorted natively; the output's reading apart
def fit_parts(n):
    ps = [p for (m, k), ts in DK.items() if m == n for p in ts.get("parts", [])]
    if len(ps) < 12: return None
    import numpy as np
    A = np.array([[p["evals"], p["merged"], p["sorted"]] for p in ps], float); y = np.array([p["repair"] for p in ps])
    c, *_ = np.linalg.lstsq(A, y, rcond=None); pred = A @ c
    r2 = 1 - ((y - pred) ** 2).sum() / max(1e-12, ((y - y.mean()) ** 2).sum())
    return {"per_eval": c[0], "per_merged": c[1], "per_sorted": c[2], "r2": r2, "n": len(ps)}
FITS = {n: fit_parts(n) for n in sorted({m for (m, _) in DK})}
def parts_rows():
    rows = []
    for (n, k), ts in sorted(DK.items()):
        ps = ts.get("parts", []); f = FITS.get(n)
        if not ps or not f: continue
        mean = lambda key: sum(p[key] for p in ps) / len(ps)
        g, me, so = f["per_eval"] * mean("evals"), f["per_merged"] * mean("merged"), f["per_sorted"] * mean("sorted")
        rd = mean("total") - mean("repair")
        rows.append(f'<tr><td>{n:,}</td><td>{k}</td><td>{fms(mean("repair"))}</td><td>{fms(g)}</td><td>{fms(me)}</td><td>{fms(so)}</td><td>{fms(rd)}</td></tr>')
    return rows
PARTS = ('<div class="wrap"><table class="nums"><thead><tr><th>elements</th><th>K</th><th>the repair, mean ms</th><th>the DCG: evaluations</th>'
         '<th>merging in Fumola</th><th>re-sorting chunks (Fumola’s preparation and the native sort)</th><th>reading the output, ms</th></tr></thead><tbody>' + "".join(parts_rows()) + "</tbody></table></div>") if any(FITS.values()) else ""
if not PARTS:
    TABLE_LABELS.pop(1)
def fit_line(n):
    f = FITS.get(n)
    return (f"at {n:,} elements, {f['per_eval']:.2f} ms an evaluation of the graph, {f['per_merged'] * 1000:.1f} µs an element merged in Fumola, "
            f"{f['per_sorted'] * 1000:.2f} µs an element re-sorted (R² {f['r2']:.2f}, {f['n']} repairs)") if f else ""
N1, N2 = (SIZES[0], SIZES[-1]) if SIZES else (0, 0)
BIG = 10000 if 10000 in SIZES else N2
bB, kB = best(BIG); skB, sB = single(BIG)
import results as RS  # noqa: E402  (section 4, from one dataset: data/report87-data.jsonl)
RS.SEC = 4
fx = RS.fx
RES, RN = RS.section(6)
# (Matthew, 2026-12-10: "what can we expect as we do more improvements to the Monolith approach? The overhead may go
# down for Fumola vs Rust, and DCG vs no DCG?") what the lines do if Fumola's own code gets faster, two ways: a
# projection from section 4's lines, not a measurement
def _proj():
    rr = RN.get("rust_over_repair") or {}
    if not rr: return ""
    def turn(f):
        w = [n for n in RS.SIZES if rr.get(n, 0) * f >= 1]
        return f"{min(w):,}" if w else "past 200,000"
    worst = {}
    for n in RS.SIZES:
        k = RN["soon"][n]; pl = RS.at_size(n, "plain")
        worst[n] = RS.crossover(RS.val(n, k, "first"), RS.val(n, k, "repair"), pl / 1.3)
    wv = [v for v in worst.values() if v is not None]
    return (f'<p id="q-project"><b>What more work on the monolith should do to these lines (a projection from the lines above, not a measurement).</b> Every rung so far makes Fumola\'s own code faster; Rust\'s line does not move. '
            f'<b>Against Rust,</b> a repair\'s line comes down and \u201cnever\u201d turns at smaller sizes: it turns at {turn(1)} elements now; if a repair at the fastest level were 1.3\u00d7 faster (what arrays and tuples bought one chunk, section 3.5), at {turn(1.3)}; if 2\u00d7, at {turn(2)}. '
            f'<b>Against Fumola without a DCG,</b> the crossover depends on the ratio of the two lines, not on their speed: if the plain sort, the first run and a repair all get faster alike, it does not move. '
            f'So far they have not: the layouts and the monolith sped the plain sort and one chunk\'s repair more than a repair at a middle level, whose time is the DCG\'s bookkeeping (sections 3.5, 3.7). '
            f'Even if the plain sort became 1.3\u00d7 faster while repairs and first runs stayed where they are, the DCG would still pay off within {max(wv) if wv else "\u2026"} edits at the level that pays off soonest. '
            f'The DCG\'s overhead (first run \u00f7 plain sort, section 4.5) would rise in that case; it falls only if the DCG\'s own bookkeeping gets faster too, which is the runtime\'s work, not the compiler\'s.</p>')
PROJ = _proj()
# (Matthew, 2026-12-10: "can we gather numbers to extend the cross-over plots into 300k, 400k, 500k? Is that feasible,
# for some values of K?") one job at the newest runtime (arrays flat, tuples inline, step 6), 100,000 and 200,000 again
# as anchors; at section 4's commit a run at 200,000 peaked at 12.5 GB and 300,000 took the runner down (run 48569123685)
def _large():
    import statistics as st, collections
    p = os.path.join(HERE, "data", "large2.jsonl")
    if not os.path.exists(p): return None
    runs, rust, meta = collections.defaultdict(list), collections.defaultdict(list), {}
    for l in open(p):
        d = json.loads(l)
        if "meta" in d: meta = d["meta"]
        elif "K" in d and d.get("ok"): runs[(d["n"], d["K"])].append(d)
        elif d.get("rust") == "arraySort" and d.get("target") == "wasm": rust[d["n"]].append(d["ms"])
    rows = []
    for (n, k), rs in sorted(runs.items()):
        pl = st.median(r["plain"] for r in rs) / 1e3; b = st.median(r["build"] for r in rs) / 1e3
        rep = st.median(st.median(r["repair_us"]) for r in rs) / 1e3; rw = st.median(rust[n]); mem = max(r["rss_kb"] for r in rs) / 1e6
        x = None if rep >= pl else int(-(-(b - pl) // (pl - rep)))
        # (Matthew, 2026-12-10: "reframe as another crossover") Rust's sort again after every edit as the other line
        xr = None if rep >= rw else int(-(-(b - rw) // (rw - rep)))
        rows.append((n, k, pl, b, rep, rw, xr, x, mem))
    return rows, meta
LARGE = _large()
# (Matthew, 2026-12-10: "measure overhead by time ... and by space"; vanilla Rust is the most aggressive space contrast)
# peak memory of each way, the whole process, median of 3 rounds (GitHub run 48616782065, tools/rust-mem.py)
MEM = {}
for _l in open(os.path.join(HERE, "data", "rust-mem.jsonl")):
    _r = json.loads(_l)
    if "what" in _r and _r.get("exit") == 0 and _r.get("rss_kb"):
        MEM.setdefault((_r["what"], _r["target"], _r["n"]), []).append(_r["rss_kb"] / 1024)
def mem(what, target, n):
    v = sorted(MEM.get((what, target, n), []))
    return v[len(v) // 2] if v else None
def _mem_ladder(rows):
    peak = {}
    for r in rows:
        peak[r[0]] = max(peak.get(r[0], 0), r[8] * 1024)
    sizes = sorted(n for n in peak if mem("ordinary", "native", n))
    cols = [("Rust's sort, native", "ordinary", "native"), ("Rust's sort, Wasm (wasmtime)", "ordinary", "wasm"),
            ("Fumola: the input only, native", "input", "native"), ("Fumola: the input, Rust's arraySort, native", "arraysort", "native"),
            ("Fumola: the plain merge sort, hybrid", "plain", "hybrid")]
    body = ""
    for n in sizes:
        rn = mem("ordinary", "native", n)
        cells = "".join(f"<td>{mem(w, t, n):,.0f}</td>" for _, w, t in cols)
        body += f"<tr><td>{n:,}</td>{cells}<td>{peak[n]:,.0f}</td><td>{mem('input', 'native', n) / rn:,.0f}×</td><td>{peak[n] / rn:,.0f}×</td></tr>"
    cap = ("Peak memory of each way to sort, the whole process, MB (/usr/bin/time %M): the medians of 3 rounds, one GitHub job (run 48616782065, tools/rust-mem.py), "
           "except the DCG's column, the most of Table 19's runs at that size (every chunk level measured, the first run and 30 repairs). Rust's sort: a vector of 64-bit numbers, "
           "sorted once, no Fumola. The last two columns divide by Rust's native peak.")
    head = "".join(f"<th>{c}</th>" for c, _, _ in cols)
    return (f'<div class="wrap" data-cap="{E(cap)}"><table class="nums"><thead><tr><th>elements</th>{head}<th>with DCG, hybrid (Table 19)</th>'
            f'<th>input only ÷ Rust</th><th>DCG ÷ Rust</th></tr></thead><tbody>{body}</tbody></table></div>', sizes, peak)
# (Matthew, 2026-12-10: "re-do Table 19 with mono in place of hybrid, and have both in the report") the monolith at the
# same sizes, GitHub run 48606076852 (trial/1004-large2, mono-large.yml): data/mono-large.txt, medians of 3 rounds
def _mono_large():
    rows = []
    for line in open(os.path.join(HERE, "data", "mono-large.txt")):
        m = re.match(r"n=(\d+) K=(\d+) .*?native_s6 repair=([\d.]+) .*?build=([\d.]+) native=([\d.]+) rss_mb=(\d+) mono_O3_s6 repair=([\d.]+) stream=[\d.]+ plain=([\d.]+) build=([\d.]+) native=([\d.]+) rss_mb=(\d+)", line)
        if not m: continue
        n, k = int(m[1]), int(m[2])
        h_rep, h_build = float(m[3]), float(m[4])
        rep, plain, build, rust, rss = float(m[7]), float(m[8]), float(m[9]), float(m[10]), int(m[11])
        cross = lambda base: math.ceil((build - base) / (base - rep)) if base > rep else None
        rows.append((n, k, plain, build, rep, cross(plain), rust, cross(rust), rss / 1024, h_rep))
    return rows
def _mono_large_html():
    rows = _mono_large()
    if not rows: return ""
    nv = lambda v: f"{v:,}" if v is not None else "never"
    body = "".join(f'<tr><td>{n:,}</td><td>{k}</td><td>{fms(pl)}</td><td>{fms(b)}</td><td>{fms(rep)}</td><td>{nv(x)}</td><td>{fms(rw)}</td><td>{nv(xr)}</td><td>{m:.1f}</td><td>{rep / hr:.2f}×</td></tr>'
                   for (n, k, pl, b, rep, x, rw, xr, m, hr) in rows)
    cap = ("Table 19 again, in the monolith (the runtime and the compiled bodies linked into one Wasm module by wasm-merge and wasm-opt -O3, run by wasmtime), at the same runtime (step 6), "
           "one GitHub job (run 48606076852), 3 rounds interleaved with the hybrid, medians in ms; K = 10 or 8, and 18. Rust's sort: the runtime's arraySort inside the same module, as Wasm. "
           "Crossovers as in Table 19. The last column: the monolith's repair over the hybrid's in the same job. Every count agrees with the hybrid's; no output wrong.")
    return (f'<div class="wrap" data-cap="{E(cap)}"><table class="nums"><thead><tr><th>elements</th><th>K</th><th>plain sort, ms</th><th>first run with DCG, ms</th><th>a repair, ms</th>'
            f'<th>crossover (repair vs plain)</th><th>Rust\'s sort, Wasm, ms</th><th>crossover (repair vs Rust)</th><th>peak memory, GB</th><th>repair, monolith ÷ hybrid</th></tr></thead><tbody>' + body + '</tbody></table></div>')
def _mono_lead():
    rows = _mono_large()
    if not rows: return ""
    by = {(r[0], r[1]): r for r in rows}
    r5 = by.get((500000, 10)); r4 = by.get((400000, 10)); r3 = by.get((300000, 10))
    ratios = [r[4] / r[9] for r in rows]
    nv = lambda v: f"{v:,} edits" if v is not None else "never"
    return (f'<p id="q-larger-mono"><b>In the monolith, the same picture, a little slower: a repair takes {min(ratios):.2f} to {max(ratios):.2f}× the hybrid\'s, and with Rust\'s sort as Wasm inside the same module, one repair beats it from {min(r[0] for r in rows if r[7] is not None):,} elements, against 400,000 in the hybrid.</b> '
            f'At K = 10 the crossover against Rust\'s sort is {nv(r3[7])} at 300,000, {nv(r4[7])} at 400,000 and {nv(r5[7])} at 500,000; against the plain sort, {r5[5]:,} edits at 500,000. '
            'Rust\'s sort here runs inside the monolith, as Wasm, so it is slower than the hybrid\'s native one, which brings the turn closer. The two ways differ in what crosses a boundary, not in the DCG\'s work: the counts agree.</p>')
def _large_html():
    if not LARGE: return ""
    rows, meta = LARGE
    best = {}
    for r in rows:
        if r[0] not in best or r[4] < best[r[0]][4]: best[r[0]] = r
    turn = [n for n in sorted(best) if best[n][6] is not None]
    nv = lambda v: f"{v:,}" if v is not None else "never"
    body = "".join(f'<tr><td>{n:,}</td><td>{k}</td><td>{fms(pl)}</td><td>{fms(b)}</td><td>{fms(rep)}</td><td>{nv(x)}</td><td>{fms(rw)}</td><td>{nv(xr)}</td><td>{m:.1f}</td></tr>'
                   for (n, k, pl, b, rep, rw, xr, x, m) in rows)
    cap = (f"Larger inputs, in the hybrid (the native runtime, each compiled body its own Wasm module; not the monolith), at the newest runtime (arrays in a fixed layout, tuples inline, step 6; Adapton/fumola trial/1004-large2), one GitHub job (run {meta.get('run', '48575123156')}), "
           "3 rounds interleaved, medians in ms; each size at a few chunk levels, 100,000 and 200,000 again as anchors. Rust's sort: the runtime's arraySort as Wasm, in the same job. "
           "Crossover: the edits after which the first run with DCG plus a repair per edit costs less than sorting again after every edit, with the plain sort or with Rust's sort; never where a repair costs no less than that sort. Peak memory: the whole process, the most of the three rounds. Every run completed.")
    tab = (f'<div class="wrap" data-cap="{E(cap)}"><table class="nums"><thead><tr><th>elements</th><th>K</th><th>plain sort, ms</th><th>first run with DCG, ms</th><th>a repair, ms</th>'
           f'<th>crossover (repair vs plain)</th><th>Rust\'s sort, Wasm, ms</th><th>crossover (repair vs Rust)</th><th>peak memory, GB</th></tr></thead><tbody>' + body + '</tbody></table></div>')
    b5 = best[max(best)]
    lead = (f'<p id="q-larger"><b>Larger inputs: at the newest runtime, “never” turns between 300,000 and 400,000 elements, and 500,000 elements fit in {max(r[8] for r in rows):.1f} GB.</b> '
            f'Section 4\'s commit could not go past 200,000: a run there peaked at 12.5 GB of the runner\'s 16, and 300,000 shut the runner down. At the newest runtime, with arrays in a fixed layout and tuples inline (section 3.5), the same runs at 100,000 and 200,000 peaked at 0.6 and 1.6 GB, where they had taken 4.4 and 12.5: the layouts cut memory as well as time. '
            f'Against Rust\'s sort of everything as Wasm, at the fastest of the levels measured, the crossover is \u201cnever\u201d up to 300,000, where a repair took {fms(best[300000][4])} ms and Rust {fms(best[300000][5])}; it is after {", ".join(f"{best[n][6]:,} edits at {n:,}" for n in sorted(best) if best[n][6] is not None)}: from {turn[0]:,} up, one repair costs less than Rust sorting everything, so the DCG\'s dearer first run is earned back. '
            f'At 500,000 the fastest repair took {fms(b5[4])} ms against a plain sort of {fms(b5[2])} ms, and the DCG paid for itself after {b5[7]} edits at K = {b5[1]}, or after 3 at the coarsest level, whose first run is cheap. '
            'This job ran the newest runtime on another runner, so its numbers are not section 4\'s: Rust\'s sort of the runtime\'s arrays took 99 ms at 100,000 here against 150 there, partly the layouts and partly the runner, which moves the turn later; the anchors at 100,000 and 200,000 show both sides. Only K = 8 and 18 were measured at the anchors, and 8, 10, 12 and 18 above them, so the fastest level between them is not pinned down.</p>')
    ladder, msz, mpeak = _mem_ladder(rows)
    if msz:
        lo, hi = msz[0], msz[-1]
        r_lo, r_hi = mem("ordinary", "native", lo), mem("ordinary", "native", hi)
        lead2 = (f'<p id="q-space"><b>Overhead in space: against Rust\'s sort of a plain vector, the DCG takes {mpeak[lo] / r_lo:,.0f} to {max(mpeak[n] / mem("ordinary", "native", n) for n in msz):,.0f}× the memory; '
                 f'most of that is Fumola holding the input at all, {mem("input", "native", lo) / r_lo:,.0f}× already.</b> '
                 f'Rust sorting {lo:,} numbers peaks at {r_lo:.1f} MB and {hi:,} at {r_hi:.1f} MB: the vector, its sorted copy, and the program. '
                 f'Fumola builds the same input as its own values (a symbol and a number per element, each counted and boxed), which takes {mem("input", "native", lo):,.0f} MB at {lo:,} and {mem("input", "native", hi):,.0f} MB at {hi:,}; '
                 f'sorting it with Rust\'s arraySort or the plain merge sort adds at most {max(max(mem(w, t, n) for w, t in (("arraysort", "native"), ("plain", "hybrid"))) / mem("input", "native", n) - 1 for n in msz) * 100:.0f}% to that, and the DCG at most {max(mpeak[n] / mem("input", "native", n) for n in msz):.1f}× the input alone. '
                 'So the cost in space is first the representation of values and only then the graph: the same lesson as in time (section 3.6). Peaks are whole processes, and the allocator returns memory late, so a single round varies by up to a third; the table gives medians.</p>')
        tab = tab + "\n" + _mono_lead() + "\n" + _mono_large_html() + "\n" + lead2 + "\n" + ladder
    return lead + "\n" + "{FIG_LARGE}" + "\n" + tab
def fig_large(num):
    if not LARGE: return ""
    from _panel import panel as _p
    rows, meta = LARGE
    by = {(n, k): (pl, b, rep, rw) for (n, k, pl, b, rep, rw, q, x, m) in rows}
    parts = []
    for i, n in enumerate([300000, 400000, 500000]):
        pl, rw = by[(n, 10)][0], by[(n, 10)][3]
        span = 30; xs = list(range(0, span + 1, 3))
        ser = [{"name": "plain sort, again each edit", "color": "var(--s2)", "pts": [(e, (e + 1) * pl) for e in xs], "label": "plain sort"}]
        for k, dash in ((10, False), (18, True)):
            _, b, rep, _ = by[(n, k)]
            ser.append({"name": f"with DCG, K = {k}: first run + repairs", "color": "var(--s3)", "dash": dash, "pts": [(e, b + e * rep) for e in xs], "label": f"DCG, K = {k}"})
        ser.append({"name": "Rust's sort as Wasm, again each edit", "color": "var(--s4)", "dash": True, "pts": [(e, (e + 1) * rw) for e in xs], "label": "Rust"})
        parts.append(_p(70 + i * 310, 80, 200, 220, f"{n:,} elements", ser, xs[::2], lambda y, full=False: fnum(y, full) + (" ms" if full else ""), ylog=False, ylab="total ms", xlog=False, xlab="edits"))
    from _panel import key as _key
    k_svg, _ = _key([("var(--s2)", False, "plain sort, again after each edit"), ("var(--s3)", False, "with DCG, K = 10: first run, then a repair per edit"),
                     ("var(--s3)", True, "with DCG, K = 18 (one chunk)"), ("var(--s4)", True, "Rust's sort as Wasm, again after each edit")], x=70, y=16)
    return (f'<figure id="figure-large"><svg class="viz" viewBox="0 0 990 380" width="100%" role="img" aria-label="Cumulative time against edits at 300,000, 400,000 and 500,000 elements, at the newest runtime">{k_svg}{"".join(parts)}</svg>'
            f'<figcaption>Figure {num}. Total time against edits, 300,000 to 500,000 elements, in the hybrid, at the newest runtime (the table below; run {meta.get("run", "48575123156")}).</figcaption></figure>')
LARGEHTML = _large_html()
if LARGEHTML:
    # the figure takes the number of 4.7's memory figure, which moves up one, as does every figure after it
    _m = re.search(r'Figure (\d+)\. Peak resident memory', RES)
    _n = int(_m.group(1)) if _m else RN.get("fig_next", 12)
    if _m: RES = RES.replace(f"Figure {_n}. Peak resident memory", f"Figure {_n + 1}. Peak resident memory", 1)
    RN["fig_next"] = RN.get("fig_next", _n + 1) + 1
    LARGEHTML = LARGEHTML.replace("{FIG_LARGE}", fig_large(_n))
    _a = '<h3 id="q-memory">'
    RES = RES.replace(_a, LARGEHTML + "\n" + _a, 1) if _a in RES else RES + LARGEHTML
if PROJ:
    _a = '<h3 id="q-memory">'
    RES = RES.replace(_a, PROJ + "\n" + _a, 1) if _a in RES else RES + PROJ
LBL = dict(zip(["summary", "parts", "mixed", "jit", "prof", "unbox", "rust", "builds", "all", "kinds"], TABLE_LABELS_ALL))
def cap(h, name):
    return h.replace('<div class="wrap">', f'<div class="wrap" data-cap="{E(LBL[name])}">', 1) if h else h
if RN:
    k10, r10 = RN["best"][10000]
    REPWIN = fx(RS.at_size(10000, "plain") / r10)
    ovs = [RS.val(n, RN["soon"][n], "first") / RS.at_size(n, "plain") for n in RS.SIZES]
    OVERLINE = f"{fx(min(ovs))} to {fx(max(ovs))} one plain sort (first run with DCG ÷ plain sort, at the chunk levels that pay off soonest)"
    wins = [RS.at_size(n, "plain") / RN["best"][n][1] for n in RS.SIZES]
    WINRANGE = fx(min(wins)) + " to " + fx(max(wins))
    slower = [n for n in RS.SIZES if RS.rust_wasm(n) < RN["best"][n][1]]
    RUSTABS = ("Rust sorting everything, also as Wasm, is still faster than one repair" if len(slower) == len(RS.SIZES)
               else f"From {min(n for n in RS.SIZES if n not in slower):,} elements up, one repair costs no more than Rust sorting everything, both as Wasm" if len(slower) < len(RS.SIZES) else "")
    cs = [v for v in RN["cross"].values() if v is not None]
    MAXCROSS = max(cs) if cs else "no"
    CROSSLINE = ", ".join((f"{RN['cross'][n]} edit{'' if RN['cross'][n] == 1 else 's'} at {n:,} elements") if RN["cross"][n] is not None else f"never at {n:,} elements" for n in RS.SIZES) + "; against Rust's sort, " + ("never yet" if all(v is None for v in RN["cross_rust"].values()) else "sometimes")
else:
    REPWIN = MAXCROSS = CROSSLINE = RUSTABS = WINRANGE = OVERLINE = "…"
RUSTFIND = (("one repair at the fastest chunk level costs no more than Rust sorting everything from " + f"{RN['rust_first_win']:,}" + " elements up (Rust from scratch ÷ repair " + ", ".join(f"{fx(RN['rust_over_repair'][n])} at {n:,}" for n in RS.SIZES if n >= RN['rust_first_win']) + "): there, “never” turns") if RN and RN.get("rust_first_win") else
            ("not yet: " + (RUSTABS if RUSTABS.startswith("Rust") else RUSTABS[0].lower() + RUSTABS[1:])) if RN else "…")
FIG_COMP = fig_comp()
def fig_arr():
    """section 3.3: two arrays sharing one buffer; a push in place past used, and a push that copies"""
    o = []
    t = lambda x, y, s, bold=False, anchor="start", col="var(--ink)": f'<text class="small" x="{x}" y="{y}" text-anchor="{anchor}" fill="{col}"{" font-weight=\"600\"" if bold else ""}>{E(s)}</text>'
    good = "color-mix(in srgb, var(--good) 14%, var(--paper))"; warn = "color-mix(in srgb, var(--warn) 22%, var(--paper))"
    X0, W, Y = 150, 64, 92
    cell = lambda i, y, fill, stroke, label, dash=False: (f'<rect x="{X0 + i * W}" y="{y}" width="{W - 8}" height="34" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="1.8"{" stroke-dasharray=\"5 4\"" if dash else ""}/>'
                                                       + (t(X0 + i * W + (W - 8) / 2, y + 22, label, anchor="middle") if label else ""))
    o.append(t(10, Y + 22, "one buffer", True))
    for i in range(6):
        o.append(cell(i, Y, "var(--paper)" if i >= 4 else good if i < 3 else good, "var(--ink)" if i < 4 else "var(--muted, var(--ink))", ["x0", "x1", "x2", "x3", "", ""][i], dash=i >= 4))
    o.append(t(X0 + 6 * W + 4, Y + 14, "used = 4"))
    o.append(t(X0 + 6 * W + 4, Y + 30, "cap = 6"))
    # the views: a sees three, b sees four
    br = lambda x1, x2, y, label, col: (f'<path d="M{x1} {y + 8} V{y} H{x2} V{y + 8}" stroke="{col}" stroke-width="2" fill="none"/>' + t((x1 + x2) / 2, y - 6, label, True, "middle", col))
    o.append(br(X0, X0 + 3 * W - 8, Y - 46, "a: len = 3", "var(--accent)"))
    o.append(br(X0, X0 + 4 * W - 8, Y - 18, "b: len = 4", "var(--ink)"))
    # push onto b: in place, into slot 4
    # (an arrowhead drawn, not a marker: one browser drew the marker far off to the right, Matthew 12-10)
    ax = X0 + 4 * W + 28
    o.append(f'<path d="M{ax} {Y + 70} V{Y + 46}" stroke="var(--good)" stroke-width="2"/><path d="M{ax - 6} {Y + 48} L{ax} {Y + 38} L{ax + 6} {Y + 48} Z" fill="var(--good)"/>')
    o.append(t(X0 + 4 * W + 28, Y + 86, "push onto b (len = used): writes slot 4 in place;", anchor="middle", col="var(--good)"))
    o.append(t(X0 + 4 * W + 28, Y + 102, "a and b still see what they saw", anchor="middle", col="var(--good)"))
    # push onto a: copies into a new buffer
    Y2 = Y + 140
    o.append(t(10, Y2 + 22, "push onto a", True))
    o.append(t(10, Y2 + 38, "(len < used)"))
    for i in range(4):
        o.append(cell(i, Y2, warn, "var(--warn)", ["x0", "x1", "x2", "y"][i]))
    o.append(cell(4, Y2, "var(--paper)", "var(--warn)", "", dash=True)); o.append(cell(5, Y2, "var(--paper)", "var(--warn)", "", dash=True))
    o.append(t(X0 + 6 * W + 4, Y2 + 22, "a new buffer: x0 to x2 copied, then y", col="var(--warn)"))
    defs = ""
    return (f'<svg class="fig" viewBox="0 0 820 {Y2 + 52}" role="img" aria-label="A buffer of capacity six holding x0 to x3, used four. Array a sees x0 to x2, array b sees x0 to x3. '
            f'A push onto b writes the fifth slot in place. A push onto a cannot, since b sees the fourth slot, so it copies x0 to x2 into a new buffer and adds y.">{defs}{"".join(o)}</svg>')
FIG_ARR = fig_arr()
# (section 3.7) the monolithic Wasm, from its own job (data/mono.txt, mono.yml): the hybrid, the runtime as Wasm
# interpreting, the monolith, the monolith after wasm-opt -O3, interleaved; counts checked against today's
def parse_mono(fname="mono.txt"):
    out, info = {}, {}
    p = os.path.join(HERE, "data", fname)
    if not os.path.exists(p): return out, info
    for line in open(p):
        m = re.match(r"# run (\d+), Adapton/fumola (\w+)", line)
        if m: info["run"], info["sha"] = m[1], m[2]
        m = re.match(r"(mono(?:-O3)?\.wasm) (\d+) bytes", line)
        if m: info[m[1]] = int(m[2])
        m = re.match(r"(\d+) bodies, (\d+) with an entry", line)
        if m: info["bodies"] = int(m[1])
        m = re.match(r"# run \d+.*runner CPU (.*)$", line)
        if m: info["cpu"] = m[1].strip()
        m = re.match(r"n=(\d+) K=(\d+) rounds=\d+ counts_agree=(\w+) wrong=(\w+) (.*?)(?: \||$)", line)
        if m:
            v = {name: {"r": float(st) if st else float(r), "w": float(r), "p": float(pl), "b": float(b)}
                 for name, r, st, pl, b in re.findall(r"(\w+) repair=([\d.]+)(?: stream=([\d.]+))? plain=([\d.]+) build=([\d.]+)", m[5])}
            v["agree"] = m[3] == "True" and m[4] == "False"
            out[(int(m[1]), int(m[2]))] = v
    return out, info
MONO, MONO_INFO = parse_mono()
# the same monolith bench on three GitHub runners: run 1 (775413e, step 3 only), run 2 (14c84d9, steps 3 and 4; the
# monolith's step 4 failed from 40,000 up), run 3 (0625061, the fix; data/mono.txt). Step 3 against step 3 in every run.
MONO_RUNS = [(parse_mono("mono-run1.txt"), "native_mixed", "mono_O3"), (parse_mono("mono-run2.txt"), "native_s3", "mono_O3_s3"), ((MONO, MONO_INFO), "native_s3", "mono_O3_s3")]
def _fastk(M, a, n):
    ks = [k for (nn, k) in M if nn == n and a in M[(nn, k)]]
    return min(ks, key=lambda k: M[(n, k)][a]["r"]) if ks else None
def mono_runs():
    """hybrid ÷ the optimized monolith, step 3 against step 3, at each size's fastest chunk level today, per run;
    and in run 3, step 4 against step 4, and the monolith's step 3 ÷ its step 4"""
    rows = {}
    for n in sorted({n for (n, k) in MONO}):
        r = []
        for (M, _), a, b in MONO_RUNS:
            k = _fastk(M, a, n)
            r.append((k, M[(n, k)][a]["r"] / M[(n, k)][b]["r"]) if k is not None and b in M[(n, k)] else None)
        k = _fastk(MONO, "native_mixed", n); v = MONO[(n, k)]
        rows[n] = dict(runs=r, k4=k, s4=v["native_mixed"]["r"] / v["mono_O3"]["r"], d=v["mono_O3_s3"]["r"] / v["mono_O3"]["r"], dn=v["native_s3"]["r"] / v["native_mixed"]["r"])
    return rows
MR = mono_runs() if MONO and all(M for (M, _), a, b in MONO_RUNS) else {}
# run 4: the monolith job again, on the commit with arrays in a fixed layout, steps 3, 4 and 5 side by side
M4, M4_INFO = parse_mono("mono-run4.txt")
def m4_rows():
    rows = {}
    for n in sorted({n for (n, k) in M4}):
        k = _fastk(M4, "native_s5", n); v = M4[(n, k)]
        rows[n] = dict(k=k, t4=v["native_mixed"]["r"] / v["mono_O3"]["r"], t5=v["native_s5"]["r"] / v["mono_O3_s5"]["r"],
                       m=v["mono_O3"]["r"] / v["mono_O3_s5"]["r"], nt=v["native_mixed"]["r"] / v["native_s5"]["r"], p=v["native_s5"]["p"] / v["mono_O3_s5"]["p"])
    return rows
M4R = m4_rows() if M4 else {}
def m4_range(pred=lambda n, k: True, key="mono_O3", key5="mono_O3_s5"):
    xs = [v[key]["r"] / v[key5]["r"] for (n, k), v in M4.items() if pred(n, k) and key in v and key5 in v]
    return (min(xs), max(xs)) if xs else (1, 1)
def tab_mono_s5():
    if not M4R: return ""
    body = "".join(f'<tr><td>{n:,}</td><td>{v["k"]}</td><td>{fx(v["t4"])}</td><td>{fx(v["t5"])}</td><td>{fx(v["m"])}</td><td>{fx(v["nt"])}</td><td>{fx(v["p"])}</td></tr>' for n, v in M4R.items())
    cap = (f"The monolith job again, on the commit with arrays in a fixed layout (run {M4_INFO.get('run', '')}, {M4_INFO.get('cpu', '')}), 3 rounds interleaved, medians; "
           "each size at the chunk level whose repair is fastest in the hybrid, at step 5. The hybrid ÷ the optimized monolith, at step 4 and at step 5 (above 1×, the monolith is faster); "
           "then step 4 ÷ step 5, what the fast path to read an element and a size bought, in the monolith and natively; and the plain sort, hybrid ÷ the monolith, at step 5. Every count agrees.")
    return (f'<div class="wrap" data-cap="{E(cap)}"><table class="nums"><thead><tr><th>elements</th><th>K</th><th>hybrid ÷ monolith, step 4</th><th>hybrid ÷ monolith, step 5</th>'
            '<th>step 5, monolith</th><th>step 5, hybrid</th><th>plain sort, hybrid ÷ monolith</th></tr></thead><tbody>' + body + '</tbody></table></div>')
def _m4_text():
    if not M4R: return ""
    one = lambda n, k: 2 ** k >= n
    s5m = m4_range(); s5o = m4_range(one); s5n = m4_range(key="native_mixed", key5="native_s5")
    big = [v["t5"] for n, v in M4R.items() if n >= 20000]; small = [v["t5"] for n, v in M4R.items() if n <= 10000]
    agree = all(v.get("agree") for v in M4.values())
    t5 = lambda pred: [v["native_s5"]["r"] / v["mono_O3_s5"]["r"] for (n, k), v in M4.items() if pred(n, k)]
    t5c = (min(t5(lambda n, k: n >= 20000 and k >= 10)), max(t5(lambda n, k: n >= 20000 and k >= 10)))
    t5f = (min(t5(lambda n, k: n >= 20000 and k == 6)), max(t5(lambda n, k: n >= 20000 and k == 6)))
    return (f'<p id="mono-s5"><b>Step 5, with arrays in a fixed layout (run 4, the table below).</b> The same job, on the commit with the new layout, timing steps 3, 4 and 5 side by side. '
            f'The fast path to read an element and a size, which <code>wasm-opt</code> inlines into the bodies, made the monolith\'s repair {fx(s5m[0])} to {fx(s5m[1])} faster (step 4 ÷ step 5), most with one chunk ({fx(s5o[0])} to {fx(s5o[1])}), where a repair reads every element; '
            f'natively, where it is still a host call, {fx(s5n[0])} to {fx(s5n[1])}, within the noise. '
            f'With it, the chunk level decides: from 20,000 elements up, a repair at K = 10 or coarser is {fx(t5c[0])} to {fx(t5c[1])} the hybrid\'s speed, about even or a little faster, while at K = 6, where a repair is mostly the DCG\'s bookkeeping, which runs as Wasm, it is {fx(t5f[0])} to {fx(t5f[1])}; on this runner K = 6 was the hybrid\'s fastest level at 20,000 and 30,000, the coarser levels elsewhere (the table). Small inputs are still slower ({fx(min(small))} to {fx(max(small))}); the plain sort is faster at every size. '
            f'{"Every count agrees. " if agree else ""}Reading is no longer what holds the monolith back: what remains is the handle compiled code goes through to reach an array, a call for every push, and tuples, then still persistent vectors (since held inline, section 3.5, item 8).</p>')
M5, M5_INFO = parse_mono("mono-run5.txt")
def _m5_text():
    if not M5: return ""
    def rg(M, a, b, pred):
        xs = [v[a]["r"] / v[b]["r"] for (n, k), v in M.items() if pred(n, k) and a in v and b in v]
        return f"{fx(min(xs))} to {fx(max(xs))}"
    agree = all(v.get("agree") for v in M5.values())
    return (f' A second run of the same job on another runner (run {M5_INFO.get("run", "")}, the same CPU model) agrees: step 5 made the monolith\'s repair {rg(M5, "mono_O3", "mono_O3_s5", lambda n, k: True)} faster, natively {rg(M5, "native_mixed", "native_s5", lambda n, k: True)}; '
            f'from 20,000 elements up the monolith was {rg(M5, "native_s5", "mono_O3_s5", lambda n, k: n >= 20000 and k >= 10)} the hybrid\'s speed at K = 10 or coarser and {rg(M5, "native_s5", "mono_O3_s5", lambda n, k: n >= 20000 and k == 6)} at K = 6{"; every count agrees" if agree else ""}.')
M4TEXT = _m4_text().replace("</p>", _m5_text() + "</p>", 1) if M4 else ""
def tab_mono_runs():
    if not MR: return ""
    ids = [i.get("run", "?") for (_, i), a, b in MONO_RUNS]
    body = "".join(f'<tr><td>{n:,}</td>' + "".join(f'<td>{fx(x[1])} <span class="muted">K = {x[0]}</span></td>' if x else "<td>–</td>" for x in v["runs"])
                   + f'<td>{fx(v["s4"])} <span class="muted">K = {v["k4"]}</span></td><td>{fx(v["d"])}</td><td>{fx(v["dn"])}</td></tr>' for n, v in MR.items())
    cap = (f"The hybrid's repair ÷ the optimized monolith's (above 1×, the monolith is faster), each size at the chunk level whose repair is fastest in the hybrid, in three GitHub jobs on three runners "
           f"(runs {ids[0]}, {ids[1]}, {ids[2]}; only the last recorded its CPU, {MONO_INFO.get('cpu', '…')}). Runs 1 to 3: step 3 against step 3, like for like. "
           "Run 3, step 4: both sides with direct handles. The last two columns: what direct handles bought in run 3, step 3's repair ÷ step 4's, in the monolith and in the hybrid. Every count agrees.")
    return (f'<div class="wrap" data-cap="{E(cap)}"><table class="nums"><thead><tr><th>elements</th><th>run 1, step 3</th><th>run 2, step 3</th><th>run 3, step 3</th><th>run 3, step 4</th>'
            '<th>direct handles, monolith</th><th>direct handles, hybrid</th></tr></thead><tbody>' + body + '</tbody></table></div>')
def _mr(key, lo=30000):
    xs = [v["runs"][key][1] if isinstance(key, int) else v[key] for n, v in MR.items() if n >= lo and (not isinstance(key, int) or v["runs"][key])]
    return (min(xs), max(xs)) if xs else (1, 1)
# ^ticket(1005) rung 3 step 2: arrays in a fixed layout (fumola 89c9a0c) against the persistent vector (0625061), both
# built in one job, rounds interleaved; the new side also at step 5 (a fast path to read an element and a size)
LAY, LAY_INFO = parse_mono("layout.txt")
def _lay_inplace():
    p = os.path.join(HERE, "data", "layout.txt")
    xs = [int(b) / int(a) for a, b in re.findall(r"apush (\d+) in_place (\d+)", open(p).read())] if os.path.exists(p) else []
    return (min(xs), max(xs)) if xs else None
LAY_INPLACE = _lay_inplace()
def lay(n, k, a, b, f="r", L=None):
    v = (LAY if L is None else L).get((n, k), {})
    return v[a][f] / v[b][f] if a in v and b in v else None
def lay_range(a, b, f="r", pred=lambda n, k: True, L=None):
    L = LAY if L is None else L
    xs = [lay(n, k, a, b, f, L) for (n, k) in L if pred(n, k) and lay(n, k, a, b, f, L)]
    return (min(xs), max(xs)) if xs else (1, 1)
def tab_layout(L=None, I=None, what=None):
    L = LAY if L is None else L; I = LAY_INFO if I is None else I
    if not L: return ""
    def c(x): return f"{x:.2f}×" if x else "–"
    body = "".join(f'<tr><td>{n:,}</td><td>{k}</td><td>{c(lay(n, k, "native_old", "native_mixed", "r", L))}</td><td>{c(lay(n, k, "native_old", "native_mixed", "p", L))}</td>'
                   f'<td>{c(lay(n, k, "mono_O3_old", "mono_O3", "r", L))}</td><td>{c(lay(n, k, "mono_O3_old", "mono_O3", "p", L))}</td>'
                   f'<td>{c(lay(n, k, "interp_old", "interp", "r", L))}</td><td>{c(lay(n, k, "native_mixed", "native_s5", "r", L))}</td><td>{c(lay(n, k, "mono_O3", "mono_O3_s5", "r", L))}</td></tr>'
                   for (n, k) in sorted(L))
    cap = (f"{what or 'Arrays in a fixed layout against the persistent vector'}: the commit before the change ÷ the commit with it (above 1×, the change is faster), both built and timed in one GitHub job "
           f"(run {I.get('run', '')}, {I.get('cpu', '')}), 3 rounds interleaved, medians. A repair ends at the output tree's root, forced again. "
           "The hybrid: the native runtime, each body its own Wasm module; the monolith: after wasm-opt -O3; both at step 4. The interpreter only to 10,000 elements. "
           "The last two columns: step 4 ÷ step 5 (the fast path to read an element and a size), both with the change. Two chunk levels at most sizes, one with small chunks and one with large. Every count agrees.")
    return (f'<div class="wrap" data-cap="{E(cap)}"><table class="nums"><thead><tr><th>elements</th><th>K</th><th>a repair, hybrid</th><th>plain sort, hybrid</th>'
            '<th>a repair, monolith</th><th>plain sort, monolith</th><th>a repair, interpreted</th><th>step 5, hybrid</th><th>step 5, monolith</th></tr></thead><tbody>' + body + '</tbody></table></div>')
def _lay_text():
    if not LAY: return ""
    one = lambda n, k: 2 ** k >= n          # no gap reaches K: one chunk, the whole input one array
    big = lambda n, k: n >= 10000
    rn1 = lay_range("native_old", "native_mixed", "r", one); rm1 = lay_range("mono_O3_old", "mono_O3", "r", one)
    rnm = lay_range("native_old", "native_mixed", "r", lambda n, k: not one(n, k)); rmm = lay_range("mono_O3_old", "mono_O3", "r", lambda n, k: not one(n, k))
    pn = lay_range("native_old", "native_mixed", "p", big); pm = lay_range("mono_O3_old", "mono_O3", "p", big)
    it = lay_range("interp_old", "interp", "r"); s5n = lay_range("native_mixed", "native_s5"); s5m = lay_range("mono_O3", "mono_O3_s5")
    ip = LAY_INPLACE or (0, 0)
    r2 = lambda a: f"{a[0]:.2f} to {a[1]:.2f}×"
    return (f'<li id="layout-5"><b>5. Arrays in a fixed layout</b> (technique 8, a change to the runtime; the commit before it and the commit with it, built and timed in one job, the table below). '
            f'With one chunk, where the whole input is one array, a repair is {r2(rn1)} faster with the hybrid and {r2(rm1)} in the monolith; the plain sort, from 10,000 elements up, {r2(pn)} and {r2(pm)}. '
            f'With middle-sized chunks a repair is unchanged ({r2((min(rnm[0], rmm[0]), max(rnm[1], rmm[1])))}), and so is the interpreter ({r2(it)}). '
            f'Our reading: the fixed layout makes a read a load and a push an append, where the persistent vector walked or copied a block, so it pays where a run is mostly reading and pushing long arrays: the plain sort, and one chunk\'s pass over every element. '
            f'A repair at a middle level re-sorts one small chunk and repairs the merges on its path; its time is the DCG\'s bookkeeping and the calls, which the layout does not touch, and the interpreter\'s is its own steps. '
            f'{100 * ip[0]:.0f} to {100 * ip[1]:.0f}% of the pushes the compiled merges made appended in place.</li>'
            f'<li id="layout-6"><b>6. A fast path to read an element and a size</b> (step 5, with the fixed layout). In the monolith, where <code>wasm-opt</code> inlines it into the compiled bodies, a repair is {r2(s5m)} faster (step 4 ÷ step 5); natively it is a host call still, and the difference is within the noise ({r2(s5n)}). '
            'Reads are now a small part of a repair: the fast path saves the slot, the reference count and the error machinery, but compiled code still finds the array through its handle and calls for every push.</li>')
LAYTEXT = _lay_text()
LAYT, LAYT_INFO = parse_mono("layout-tuples.txt")
def _layt_text():
    if not LAYT: return ""
    big = lambda n, k: n >= 10000
    r2 = lambda a: f"{a[0]:.2f} to {a[1]:.2f}×"
    pn = lay_range("native_old", "native_mixed", "p", big, LAYT); pm = lay_range("mono_O3_old", "mono_O3", "p", big, LAYT)
    rm = lay_range("mono_O3_old", "mono_O3", "r", big, LAYT); rn = lay_range("native_old", "native_mixed", "r", big, LAYT)
    it = lay_range("interp_old", "interp", "r", L=LAYT)
    return (f'<li id="layout-7"><b>7. Tuples in the same layout: slower.</b> A tuple\'s fields as the same length and buffer, timed against arrays alone (the second table below). '
            f'From 10,000 elements up the plain sort ran {r2(pn)} as fast with the hybrid and {r2(pm)} in the monolith (the commit before ÷ the commit with it; below 1×, slower), a repair {r2(rn)} and {r2(rm)}, the interpreter {r2(it)}. '
            'Our reading: a tuple is small and short-lived, built once and read a field or two at a time, so what it costs is its allocation, not its reads. The persistent vector keeps a few elements inline, with no allocation of its own; the fixed layout allocates twice, the buffer\'s header and its elements, and the merge builds a pair per element. '
            'So tuples did not take arrays\' layout (the change is kept on its branch, exp/1004-tuples); what would suit them is no allocation for the fields at all, item 8.</li>')
LAYTTEXT = _layt_text()
LAYI, LAYI_INFO = parse_mono("layout-tuples-inline.txt")
def _layi_text():
    if not LAYI: return ""
    one = lambda n, k: 2 ** k >= n
    r2 = lambda a: f"{a[0]:.2f} to {a[1]:.2f}×"
    rn = lay_range("native_old", "native_mixed", "r", one, LAYI); rm = lay_range("mono_O3_old", "mono_O3", "r", one, LAYI)
    mid = lambda n, k: not one(n, k)
    rnm = lay_range("native_old", "native_mixed", "r", mid, LAYI); rmm = lay_range("mono_O3_old", "mono_O3", "r", mid, LAYI)
    pn = lay_range("native_old", "native_mixed", "p", L=LAYI); pm = lay_range("mono_O3_old", "mono_O3", "p", L=LAYI)
    it = lay_range("interp_old", "interp", "r", L=LAYI)
    return (f'<li id="layout-8"><b>8. Tuples inline: faster.</b> A tuple\'s fields held inside the value itself, up to four, contiguous and with no allocation of their own (Rust\'s <code>SmallVec</code>), timed against arrays alone (the third table below). '
            f'With one chunk a repair is {r2(rn)} faster with the hybrid and {r2(rm)} in the monolith; at middle levels it is unchanged ({r2((min(rnm[0], rmm[0]), max(rnm[1], rmm[1])))}), and so are the plain sort ({r2((min(pn[0], pm[0]), max(pn[1], pm[1])))}) and the interpreter ({r2(it)}). Every count agrees. '
            'This supports item 7\'s reading, that the allocation was the cost. With none, a tuple\'s fields sit at a fixed offset in its value, which compiled code could read with a load, as it could an array\'s. Why one chunk gains and the plain sort does not is not yet profiled.</li>')
LAYITEXT = _layi_text()
# (Matthew, 2026-12-10: "Yes, start it", compiled code reading arrays and tuples with plain loads) step 6: a tuple's
# field and an option's content on the same inlinable fast path as step 5's element, steps 5 and 6 in one build
LAY6, LAY6_INFO = parse_mono("layout-step6.txt")
def _lay6_text():
    if not LAY6: return ""
    r2 = lambda a: f"{a[0]:.2f} to {a[1]:.2f}×"
    rn = lay_range("native_s5", "native_s6", "r", L=LAY6); rm = lay_range("mono_O3_s5", "mono_O3_s6", "r", L=LAY6)
    rmb = lay_range("mono_O3_s5", "mono_O3_s6", "r", lambda n, k: n >= 50000, LAY6)
    pn = lay_range("native_s5", "native_s6", "p", L=LAY6); pm = lay_range("mono_O3_s5", "mono_O3_s6", "p", L=LAY6)
    return (f'<li id="layout-9"><b>9. A fast path to read a tuple\'s field and an option\'s content</b> (step 6, with tuples inline; the fourth table below): the same fast path as step 5\'s, inlined by <code>wasm-opt</code> into the monolith\'s bodies. '
            f'It bought little: a repair is {r2(rn)} faster with the hybrid and {r2(rm)} in the monolith (step 5 ÷ step 6), the most in the monolith from 50,000 elements up ({r2(rmb)}); the plain sort {r2((min(pn[0], pm[0]), max(pn[1], pm[1])))}. Every count agrees. '
            'This fits item 8\'s reading from the other side: what a tuple cost was its allocation, and once it has none, the call that reads a field is a small part of a repair. '
            'Reading with plain loads now meets the limit the probe left out (section 3.6): the values themselves are reference-counted and boxed (a number past a small one, every element of an array), so a read still finds a value through its handle and a pointer, and a push still calls the runtime.</li>')
LAY6TEXT = _lay6_text()
def tab_step6():
    if not LAY6: return ""
    rows = "".join(f'<tr><td>{n:,}</td><td>{k}</td><td>{fx(lay(n, k, "native_s5", "native_s6", "r", LAY6))}</td><td>{fx(lay(n, k, "mono_O3_s5", "mono_O3_s6", "r", LAY6))}</td>'
                   f'<td>{fx(lay(n, k, "native_s5", "native_s6", "p", LAY6))}</td><td>{fx(lay(n, k, "mono_O3_s5", "mono_O3_s6", "p", LAY6))}</td><td>{fx(lay(n, k, "native_s6", "mono_O3_s6", "r", LAY6))}</td></tr>' for (n, k) in sorted(LAY6))
    cap = ("Step 6, the fast path to read a tuple's field and an option's content, against step 5: step 5 ÷ step 6 (above 1×, step 6 is faster), both in one build (exp/1004-direct-reads), "
           "timed in one GitHub job (run 48565457993, AMD EPYC 7763 64-Core Processor), 3 rounds interleaved, medians. A repair ends at the output tree's root, forced again. "
           "The hybrid: the native runtime, each body its own Wasm module; the monolith: after wasm-opt -O3. The last column: the hybrid ÷ the monolith at step 6 (above 1×, the monolith is faster). Every count agrees.")
    return (f'<div class="wrap" data-cap="{E(cap)}"><table class="nums"><thead><tr><th>elements</th><th>K</th><th>a repair, hybrid</th><th>a repair, monolith</th>'
            f'<th>plain sort, hybrid</th><th>plain sort, monolith</th><th>hybrid ÷ monolith, step 6</th></tr></thead><tbody>' + rows + '</tbody></table></div>')
def _cross(v):
    """edits until first run + repairs costs no more than a plain sort each time (section 4.6's crossover), or None"""
    f, r, p = v["b"], v["r"], v["p"]
    if f <= p: return 0
    if r >= p: return None
    return math.ceil((f - p) / (p - r))
def mono_pick():
    """a configuration a size: the chunk level that pays off soonest with the hybrid (as section 4.6 picks)"""
    best = {}
    for (n, k), v in MONO.items():
        t = v.get("native_mixed")
        if not t or _cross(t) is None: continue
        key = (_cross(t), t["r"])
        if n not in best or key < best[n][0]: best[n] = (key, k)
    return sorted((n, k) for n, (_, k) in best.items())
def tab_mono():
    rows = []
    for (n, k) in mono_pick():
        v = MONO[(n, k)]
        t, m, o = v["native_mixed"], v["mono"], v["mono_O3"]
        rows.append(f'<tr><td>{n:,}</td><td>{k}</td><td>{fms(t["r"])}</td><td>{fms(m["r"])}</td><td>{fms(o["r"])}</td><td>{t["r"] / o["r"]:.2f}×</td>'
                    f'<td>{fms(t["p"])}</td><td>{fms(o["p"])}</td><td>{t["p"] / o["p"]:.2f}×</td><td>{fms(t["b"])}</td><td>{fms(o["b"])}</td></tr>')
    cap = (f"The monolithic Wasm against the hybrid, one GitHub job (run {MONO_INFO.get('run', '')}), 3 rounds interleaved, medians in ms; "
           "the hybrid: the native runtime with each compiled body its own Wasm module behind host imports; the monolith: the runtime compiled to Wasm and every body linked into one module; "
           "+ wasm-opt: the same after wasm-opt -O3; both sides with direct handles (step 4). A repair ends at the output tree's root, forced again. Each size at the chunk level that pays off soonest in the hybrid (as section 4.6 picks). Ratios are the hybrid's time ÷ the optimized monolith's: above 1×, the monolith is faster. Every count agrees.")
    return (f'<div class="wrap" data-cap="{E(cap)}"><table class="nums"><thead><tr><th>elements</th><th>K</th><th>a repair, hybrid</th><th>monolith</th><th>+ wasm-opt</th><th>hybrid ÷ + wasm-opt</th>'
            '<th>plain sort, hybrid</th><th>+ wasm-opt</th><th>hybrid ÷ + wasm-opt</th><th>first run with DCG, hybrid</th><th>+ wasm-opt</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>') if rows else ""
def fig_mono(num):
    if not MONO: return ""
    from _panel import panel as _p
    parts = []
    for i, (n, k) in enumerate(mono_pick()):
        v = MONO[(n, k)]; t, o = v["native_mixed"], v["mono_O3"]
        span = max(10, 2 * max(_cross(t) or 0, _cross(o) or 0)); xs = list(range(0, span + 1, max(1, span // 10)))
        ser = [{"name": "plain sort, hybrid", "color": "var(--s2)", "pts": [(e, (e + 1) * t["p"]) for e in xs], "label": "plain, hybrid"},
               {"name": "plain sort, monolith + wasm-opt", "color": "var(--s2)", "dash": True, "pts": [(e, (e + 1) * o["p"]) for e in xs], "label": "plain, monolith"},
               {"name": f"with DCG, K = {k}, hybrid", "color": "var(--s3)", "pts": [(e, t["b"] + e * t["r"]) for e in xs], "label": "DCG, hybrid"},
               {"name": f"with DCG, K = {k}, monolith + wasm-opt", "color": "var(--s3)", "dash": True, "pts": [(e, o["b"] + e * o["r"]) for e in xs], "label": "DCG, monolith"}]
        parts.append(_p(70 + (i % 3) * 310, 80 + (i // 3) * 300, 200, 220, f"{n:,} elements, K = {k}", ser, xs[::2], lambda y, full=False: fnum(y, full) + (" ms" if full else ""), ylog=False, ylab="total ms", xlog=False, xlab="edits"))
    rows = (len(mono_pick()) + 2) // 3
    from _panel import key as _key
    k_svg, _ = _key([("var(--s2)", False, "plain sort, the hybrid"), ("var(--s2)", True, "plain sort, the monolith (+ wasm-opt)"),
                     ("var(--s3)", False, "with DCG, the hybrid"), ("var(--s3)", True, "with DCG, the monolith (+ wasm-opt)")], x=70, y=16)
    return (f'<figure id="figure-{num}"><svg class="viz" viewBox="0 0 990 {80 + rows * 300}" width="100%" role="img" aria-label="Cumulative time against edits, the hybrid against the monolith">{k_svg}{"".join(parts)}</svg>'
            f'<figcaption>Figure {num}. Total time against edits, the hybrid against the monolith (run {MONO_INFO.get("run", "")}).</figcaption></figure>')
def fig_hazel():
    o = []
    t = lambda x, y, s, bold=False, anchor="start", col="var(--ink)": f'<text class="small" x="{x}" y="{y}" text-anchor="{anchor}" fill="{col}"{" font-weight=\"600\"" if bold else ""}>{E(s)}</text>'
    hot = "color-mix(in srgb, var(--warn) 26%, var(--paper))"; cold = "color-mix(in srgb, var(--good) 12%, var(--paper))"
    # top: a list, and a merge sort that halves it by length
    o.append(t(10, 22, "A linked list, sorted by halving it by length: removing c moves every split after it", True))
    xs = "abcdefghijklmnop"
    for i, ch in enumerate(xs):
        x = 20 + i * 46
        o.append(f'<rect x="{x}" y="34" width="34" height="26" rx="4" fill="{hot if i >= 2 else cold}" stroke="{"var(--warn)" if i >= 2 else "var(--good)"}" stroke-width="1.6"/>' + t(x + 17, 52, "✕" if i == 2 else ch, anchor="middle", col="var(--warn)" if i == 2 else "var(--ink)"))
        if i < 15: o.append(f'<path d="M{x + 34} 47 H{x + 46}" stroke="var(--ink)" stroke-width="1.6"/>')
    o.append(t(20, 82, "every sub-sort from c on sees different elements: little of the last run is reused"))
    # bottom: a level tree with chunks; the edit touches one chunk and the merges above it
    o.append(t(10, 118, "A level tree with chunks: divided by the elements' own levels, so removing c changes one chunk and the merges above it", True))
    chunks = [(0, 3), (4, 7), (8, 11), (12, 15)]
    for j, (a, b) in enumerate(chunks):
        x = 20 + a * 46
        o.append(f'<rect x="{x - 4}" y="226" width="{(b - a + 1) * 46 - 4}" height="34" rx="6" fill="{hot if j == 0 else cold}" stroke="{"var(--warn)" if j == 0 else "var(--good)"}" stroke-width="1.6"/>')
        for i in range(a, b + 1):
            o.append(t(20 + i * 46 + 17, 248, "✕" if i == 2 else xs[i], anchor="middle", col="var(--warn)" if i == 2 else "var(--ink)"))
    nodes = [(3, 195, 0, 1, True), (11, 195, 2, 3, False), (7, 150, None, None, True)]
    cx = lambda c: 20 + (chunks[c][0] + chunks[c][1] + 1) / 2 * 46 - 4
    for (k, y, l, r, h) in nodes[:2]:
        x = (cx(l) + cx(r)) / 2
        o.append(f'<path d="M{x} {y + 12} L{cx(l)} 226 M{x} {y + 12} L{cx(r)} 226" stroke="var(--ink)" stroke-width="1.5" fill="none"/>')
        o.append(f'<rect x="{x - 40}" y="{y - 12}" width="80" height="24" rx="12" fill="{hot if h else cold}" stroke="{"var(--warn)" if h else "var(--good)"}" stroke-width="1.6"/>' + t(x, y + 4, "merge", anchor="middle"))
    xl, xr = (cx(0) + cx(1)) / 2, (cx(2) + cx(3)) / 2; xm = (xl + xr) / 2
    o.append(f'<path d="M{xm} 162 L{xl} 183 M{xm} 162 L{xr} 183" stroke="var(--ink)" stroke-width="1.5" fill="none"/>')
    o.append(f'<rect x="{xm - 40}" y="138" width="80" height="24" rx="12" fill="{hot}" stroke="var(--warn)" stroke-width="1.6"/>' + t(xm, 154, "merge", anchor="middle"))
    o.append(t(20, 284, "orange: run again after the edit; green: reused from the DCG. Each chunk is an array, sorted or scanned in one step."))
    return f'<svg class="fig" viewBox="0 0 760 296" role="img" aria-label="Above, a linked list of sixteen elements, a to p, with c removed: halving by length shifts every split after c, so almost every sub-sort runs again. Below, the same elements in a level tree of four chunks: only the first chunk and the two merges above it run again; the rest is reused.">{"".join(o)}</svg>'
FIG_HAZEL = fig_hazel()
def _rng(keys, phases=("first", "repair")):
    xs = [phase_share(n, k, ph, keys) for (n, k) in [(10000, 6), (10000, 16), (1000, 4)] for ph in phases if phase_share(n, k, ph, keys) is not None]
    return f"{min(xs):.0f} to {max(xs):.0f}%" if xs else "…"
PH_CROSS, PH_WASM, PH_COMPILE = _rng(("import",)), _rng(("wasm",)), _rng(("compile",), ("first",))
PH_PRIM16 = f"{phase_share(10000, 16, 'repair', ('primcall',)):.0f}%" if phase_share(10000, 16, 'repair', ('primcall',)) is not None else "…"
TAB_PROBE = ('<div class="wrap" data-cap="What one operation costs compiled code, four ways, nanoseconds per element over 10,000 elements (an element is two operations, a size one), median of 7 interleaved rounds, one GitHub job (run 48346254783): the hybrid&#x27;s host imports; Wasm-to-Wasm calls into the runtime compiled to Wasm; plain loads from a fixed layout in the runtime&#x27;s memory; Rust reading the same layout. The same results in every variant."><table class="nums"><thead><tr><th class="l">loop</th><th>host imports (the hybrid)</th><th>Wasm to Wasm</th><th>direct reads</th><th>Rust, same layout</th><th>host ÷ direct</th></tr></thead><tbody>'
             '<tr><td class="l">read: an element and its field</td><td>31.9</td><td>44.8</td><td>2.12</td><td>0.55</td><td>15×</td></tr>'
             '<tr><td class="l">push: an element onto an owned array</td><td>37.4</td><td>49.8</td><td>6.24</td><td>2.35</td><td>6.0×</td></tr>'
             '<tr><td class="l">size</td><td>6.6</td><td>7.0</td><td>2.09</td><td>0.27</td><td>3.1×</td></tr></tbody></table></div>')

# ---- section 3, Compilation into Wasm (Matthew, 2026-12-09: "a section called 'compilation into Wasm' where we describe the
# techniques we are using, and where the main costs sit as we do initial build, and repair, with compiled Fumola using a DCG";
# "we had some ideas to have a monolithic Wasm with no calls across the Wasm compilation boundary, after linking")
COMP_HEAD = f"""<h2 id="compiling">3. Compilation into Wasm</h2>
<p><b>Fumola's compiler translates the interpreter's expressions into Wasm one function body at a time, while the program runs, and runs the result inside the interpreter's own DCG. The DCG's operations stay in the Rust runtime, which compiled code calls. So the costs sit in three places: the compiled code, the calls across the boundary into the runtime, and the runtime's own work.</b></p>
<p><b>The hybrid.</b> We call this arrangement, the native runtime with each compiled body its own Wasm module behind host imports, the <i>native-Wasm hybrid</i>, or <i>the hybrid</i>; section 4's compiled times are the hybrid's. The <i>monolith</i> (sections 3.6 and 3.7) puts the runtime, compiled to Wasm, and every body into one Wasm module.</p>
<figure>{FIG_COMP}<figcaption>Figure 2. What runs where. Compiled bodies (Wasm, left) call the runtime (Rust, right) for every operation on a value that is not a small number, and for the DCG's operations; a form the compiler does not cover is handed back to the interpreter, which may in turn run other compiled bodies.</figcaption></figure>
<h3 id="c-how">3.1 How does a body get compiled?</h3>
<p><b>The second time the interpreter is about to run a function's or a thunk's body, it compiles that body to a small Wasm module, and from then on runs the module instead.</b></p>
<ul>
<li><b>Case by case.</b> The compiler covers about 30 of Fumola's 60 expression forms, the ones the sort needs: functions and calls, numbers and booleans, tuples, arrays, options and variants, pattern matching, blocks, and the DCG's forms (thunk, force, names, spaces, cells). Any other form inside a body is handed back to the interpreter in place, with the body's variables, and the result comes back to the compiled code.</li>
<li><b>One store, re-entered.</b> Every module runs in one wasmtime store (Cranelift). When compiled code calls into the interpreter and the interpreter meets another compiled body, that body runs in the same store.</li>
<li><b>The DCG is the runtime's.</b> A thunk, a force, a name, a space or a cell is a call into Fumola's Rust runtime, the same code the interpreter uses, so the DCG a compiled run builds is the interpreter's, node for node: every removal's counts of cache misses, re-evaluations, elements re-sorted and elements merged agree (section 4.1).</li>
<li><b>The cost of compiling.</b> 45 to 57 bodies in a run, 65 to 89 ms in all, about 1.5 ms each (translating, wasmtime's compile, instantiating), paid inside the first run.</li>
</ul>
<h3 id="c-values">3.2 How do values cross between compiled code and the runtime?</h3>
<p><b>As 64-bit words. A small natural number is the word itself (tagged odd), so arithmetic and comparisons on it stay in Wasm; unit and the booleans are fixed words; every other value stays in the runtime, reference-counted, and the word is a slot number in a table of the values a run has touched, or, for a value read out of another (step 4), the value's own address, borrowed.</b></p>
<ul>
<li><b>So every operation on such a value is a call.</b> Reading an array's element or its size, a tuple's field or an object's, building a tuple, pushing onto an array, testing a pattern against an option: each is a call from Wasm into the runtime (a wasmtime host import), which looks up the slot, does the operation on the runtime's own value, and puts any result that is not a small number into a new slot (or, since step 4, borrows it). In the monolith, since step 5, reading an array's element or size is inlined into the compiled body instead (section 3.5).</li>
<li><b>A number past 2<sup>62</sup></b> takes the runtime's big-integer path, so overflow is never silent.</li>
</ul>
<h3 id="c-techniques">3.3 Which techniques cut the crossings?</h3>
<p><b>Nine, each checked against the interpreter. The third to the seventh, in four steps, were timed against each other in one job (section 3.5); the eighth and ninth, new layouts for arrays and for tuples, each against the commit before it (section 3.5, items 5 to 8).</b></p>
<ol>
<li><b>Self tail calls become loops</b> (<code>return_call</code>), so a merge that recurses once per element runs in constant stack.</li>
<li><b>Small-number arithmetic inline</b>, with a fallback to the runtime on overflow.</li>
<li><b>In-place pushes onto an owned accumulator.</b> An analysis finds parameters that no other compiled variable can hold (every other use only reads them, and the push is in a self tail call); such a push grows the runtime's array in place when nothing else holds it, instead of copying its last block.</li>
<li><b>Calls between compiled functions by entry</b>: the argument passed as is, Wasm to Wasm, instead of through the interpreter's environment, a persistent hash map per call.</li>
<li><b>Patterns tested inline</b>: <code>null</code>, <code>?p</code>, tuples, literals and variables, with a call only to look inside an option or a tuple.</li>
<li><b>A switch on a tuple, without the tuple</b>: <code>switch (xc, yc)</code> tests its components where they are, so the merge no longer builds a pair twice per element only to take it apart.</li>
<li><b>Direct handles</b>: a value read out of another crosses as a borrowed address, with no slot of its own and no reference count.</li>
<li><b>Arrays in a fixed layout</b> (a change to the runtime, timed against the commit before it; then step 5, a fast path to read it): an array is a length and a shared, contiguous buffer of elements, in place of the persistent vector (a tree of 64-element blocks). It is a change to the runtime, so the interpreter, compiled code and the monolith all use it; it is what lets compiled code read an array with plain loads next (section 3.6).</li>
<li><b>Tuples inline</b> (a change to the runtime, timed against arrays alone): a tuple's fields held inside its value, up to four, with no allocation of their own, in place of a persistent vector; the same layout as arrays was tried first and was slower (section 3.5, items 7 and 8).</li>
</ol>
<p id="c-arrays"><b>How the array operations stay cheap, and how writes stay exclusive.</b> The persistent vector made every operation cheap and every copy share structure. The fixed layout keeps the cheap operations the sort uses and copies where it must.</p>
<figure>{FIG_ARR}<figcaption>Figure 3. Two arrays sharing one buffer. <code>a</code> sees the first three elements, <code>b</code> all four. A push onto <code>b</code> writes the slot past <code>used</code>, which no array sees yet, in place; a push onto <code>a</code> would overwrite what <code>b</code> sees, so it copies <code>a</code>'s three elements into a new buffer first.</figcaption></figure>
<ul>
<li><b>The layout.</b> An array value is <code>(buf, len)</code>, the buffer <code>{{used, cap, data}}</code> in a fixed order: <code>data[0..used]</code> hold elements, and an array sees <code>data[0..len]</code>, with <code>len ≤ used</code>. Elements below <code>used</code> never move, and the buffer never grows where it is: when it is full, the array moves to a new buffer twice the size. So an element's address, and the buffer's, are fixed for the buffer's life.</li>
<li><b>Reading</b> an element or the length is a bounds check and a load, where the persistent vector walked a tree. Compiled code reaches it through a fast path (step 5): no slot for the result, no reference count, no error machinery, a word built straight from the element; anything unusual (an index that is not a small number, out of bounds, not an array) takes the general path, kept out of line. In the monolith the fast path is small enough for <code>wasm-opt</code> to inline into each compiled body, so a read there is a few loads once the array is found through its handle, rather than a call.</li>
<li><b>Pushing</b> appends in place when the array ends where the buffer's use ends (<code>len = used</code>) and there is room, even when other arrays share the buffer: the new slot is past what any of them sees. An accumulator in the merge grows this way whether or not the interpreter or another variable still holds the array it came from, which covers what the in-place push analysis (technique 3) did for compiled code, and the interpreter too. Pushing onto an array that someone else already pushed past (<code>len &lt; used</code>) copies it first.</li>
<li><b>Popping, cloning, and keeping a prefix</b> are a change of length or a reference count: no copy.</li>
<li><b>Setting an element</b> (of a <code>var</code> array) is in place only when this array is the buffer's only owner; a shared buffer is copied first. Taking out the last element is the same.</li>
<li><b>What copies:</b> a suffix, a slice, a concatenation, and a push or set as above. In the sort these happen only when an edit reshapes a chunk, not in a repair's merges.</li>
<li><b>Why writes are exclusive.</b> Two guards, one static and one dynamic. Rust's type system: a write takes the array mutably (<code>&amp;mut self</code>), so no reference into it is live during the write, and buffers are reference-counted without atomics (<code>Rc</code>), which the type system keeps on one thread, so two writes can never race. The reference count: setting or taking out an element first checks that this array is the buffer's only owner (<code>Rc::get_mut</code>), which no type can say, since a copy of an array shares its buffer. The push into a shared buffer is the one write with no exclusive owner; it is safe because it writes only the slot past every array's view and moves nothing, an invariant the code states and tests check, inside a small <code>unsafe</code> core. Compiled code will read the layout directly but leave every write to the runtime, so these guards hold across the boundary.</li>
</ul>
"""
def _mono_line():
    """the monolith against the hybrid, a size at a time, at the chunk level that pays off soonest in the hybrid"""
    if not MONO: return ""
    picks = mono_pick()
    r = {n: MONO[(n, k)]["native_mixed"]["r"] / MONO[(n, k)]["mono_O3"]["r"] for n, k in picks}
    p = {n: MONO[(n, k)]["native_mixed"]["p"] / MONO[(n, k)]["mono_O3"]["p"] for n, k in picks}
    slow = [n for n in r if r[n] < 1]; fast = [n for n in r if r[n] >= 1]
    turn = min(fast) if fast and (not slow or min(fast) > max(slow)) else None
    out = "Built and timed at every size: every body the runtime looked for was in the monolith, and every count agrees. "
    if turn:
        out += (f"At the chunk level that pays off soonest at each size, a repair after wasm-opt is slower than the hybrid below {turn:,} elements ({fx(min(r[n] for n in slow))} to {fx(max(r[n] for n in slow))}, the hybrid's time ÷ the monolith's) "
                f"and faster from {turn:,} up ({fx(min(r[n] for n in fast))} to {fx(max(r[n] for n in fast))}); ")
    else:
        out += f"At the chunk level that pays off soonest at each size, a repair after wasm-opt runs {fx(min(r.values()))} to {fx(max(r.values()))} the hybrid's speed (the hybrid's time ÷ the monolith's); "
    out += f"the plain sort is faster at every size ({fx(min(p.values()))} to {fx(max(p.values()))})."
    # and at the level whose repair is fastest in the hybrid (many edits): where the monolith gains most
    fastk = {}
    for (n, k), v in MONO.items():
        if n not in fastk or v["native_mixed"]["r"] < MONO[(n, fastk[n])]["native_mixed"]["r"]: fastk[n] = k
    fr = {n: MONO[(n, k)]["native_mixed"]["r"] / MONO[(n, k)]["mono_O3"]["r"] for n, k in fastk.items()}
    big = sorted(n for n in fr if fr[n] >= 1)
    if big:
        out += (f" At the level whose repair is fastest in the hybrid (what pays over many edits), the monolith's repair is faster from {big[0]:,} elements up, "
                f"by {fx(min(fr[n] for n in big))} to {fx(max(fr[n] for n in big))}" + (f" (at {', '.join(f'{n:,}: K = {fastk[n]}' for n in big)})." if len(big) <= 4 else "."))
    return out
def _mono_why():
    """the decomposition of section 3.7: the hybrid's repair split by the profile's shares (Table 1), the runtime's part scaled by
    its measured slowdown as Wasm (section 3.6), against what the monolith measured"""
    key = (10000, 6)
    if key not in MONO or phase_share(10000, 6, "repair", ("wasm",)) is None: return None
    t = MONO[key]["native_mixed"]["r"]; m = MONO[key]["mono"]["r"]; o = MONO[key]["mono_O3"]["r"]
    w = phase_share(10000, 6, "repair", ("wasm",)) / 100
    lo, hi = t * ((1 - w) * 1.46 + w), t * ((1 - w) * 1.63 + w)
    return dict(t=t, m=m, o=o, w=w, rt=t * (1 - w), wc=t * w, lo=lo, hi=hi, save_lo=lo - m, save_hi=hi - m)
MW = _mono_why()
def _monolead():
    if not MR: return ""
    small = [v["runs"][2][1] for n, v in MR.items() if n <= 1000]
    a, b = _mr(1), _mr(2); c = _mr(0); d = _mr("s4")
    return (f"Small repairs lose ({fx(min(small)) if f'{min(small):.2f}' == f'{max(small):.2f}' else fx(min(small)) + ' to ' + fx(max(small))} the hybrid's speed at 500 and 1,000 elements, the latest run). From 30,000 elements up, two of three runs, on different runners, found the monolith even with the hybrid ({fx(min(a[0], b[0]))} to {fx(max(a[1], b[1]))}, step 3 against step 3), and the first found it {fx(c[0])} to {fx(c[1])} faster. "
            f"Direct handles (step 4) help more in the monolith than natively, since a slot and a reference count cost more in Wasm: with them, the latest run puts the monolith {fx(d[0])} to {fx(d[1])} faster from 30,000 up. The plain sort, which has no DCG, is faster in every run. "
            "Arrays in a fixed layout, the start of the next rung, made the plain sort and a repair with one chunk 1.2 to 1.3× faster on both sides, and a repair at a middle level no faster; tuples with their fields inline made one chunk's repair up to 1.26× faster natively and 1.14× in the monolith (section 3.5); the large gain the probe promises (15× for a read, section 3.6) needs compiled code to read the layout itself.")
MONOLEAD = _monolead()
def _mono_find():
    if not MR: return "…"
    d = _mr("s4"); a, b = _mr(1), _mr(2)
    return f"about as fast as the hybrid from 30,000 elements up ({fx(min(a[0], b[0], d[0]))} to {fx(max(a[1], b[1], d[1]))}), slower for small inputs"
def _mono_find2():
    # runs 4 and 5 (step 5, arrays in a fixed layout): the chunk level decides, from 20,000 up
    try:
        rs = []
        for M in (M4, M5):
            rs += [(n, k, v["native_s5"]["r"] / v["mono_O3_s5"]["r"]) for (n, k), v in M.items() if n >= 20000]
        c = [x for n, k, x in rs if k >= 10]; f = [x for n, k, x in rs if k == 6]
        return (f"repairs about as fast as the hybrid from 20,000 elements up at chunk level 10 or coarser ({fx(min(c))} to {fx(max(c))}), "
                f"slower at K = 6, where a repair is mostly the DCG's bookkeeping ({fx(min(f))} to {fx(max(f))}), and slower for small inputs")
    except Exception:
        return None
MONOFIND = _mono_find2() or ("repairs " + _mono_find())
COMP_MONO = (f"""<h3 id="c-mono">3.7 What did the monolith buy?</h3>
<p><b>Linking alone about breaks even: it removes the transitions into the runtime and makes the runtime itself, now Wasm, 1.5× slower. {MONOLEAD}</b></p>
<ul>
<li><b>How it is built.</b> A recording run of the hybrid keeps the text of every body it compiles ({MONO_INFO.get("bodies", "…")} on these {len(MONO)} configurations). Fumola's runtime, compiled to Wasm, has the compiler's front half installed: on a body's second run it generates the body's text, as the hybrid does, and finds the precompiled function by the text's hash. Binaryen's <code>wasm-merge</code> links the runtime, the bodies and a small dispatcher into one module ({MONO_INFO.get("mono.wasm", 0) / 1e6:.1f} MB), resolving every call between them to a direct call; <code>wasm-opt -O3</code> then optimizes across what was the boundary ({MONO_INFO.get("mono-O3.wasm", 0) / 1e6:.1f} MB).</li>
<li><b>An MVP.</b> An error inside compiled code ends the run (there is no host to catch it), and bodies are found only if a recording run compiled them; neither happens on this bench.</li>
</ul>
{tab_mono()}
{fig_mono(4)}
<p><b>Three runs, three runners.</b> The first run of the monolith at every size found it 1.2 to 1.3× faster than the hybrid for large repairs; two more runs, on other runners, found it even. The table below puts the three side by side, step 3 against step 3 so that the code is the same; runs 1 and 3 timed the monolith alike (a repair at 100,000 elements, K = 10, took 106 and 109 ms) but the hybrid differently (136 and 108 ms), and run 2's runner was slower at both. So what moved between runners is mostly the native side: how fast Wasm runs beside native code depends on the machine, and a claim about the monolith needs more than one run. The last two columns are what direct handles bought in the latest run: up to 9% in the monolith, where the slot and the reference count they skip run as Wasm, and up to 6% natively, mostly less (section 3.5).</p>
{tab_mono_runs()}
{M4TEXT}
{tab_mono_s5()}
{(f"""<p><b>Why linking alone makes a small repair slower.</b> Linking removes one thing and slows another, and a small repair has much more of the second.</p>
<ul>
<li><b>What linking removes:</b> the transition into the runtime, wasmtime's host-call wrapper. The probe measured it at 2 to 4 ns a call (section 3.6).</li>
<li><b>What linking slows:</b> everything the runtime does, which in the hybrid runs as native code and in the monolith runs as Wasm, about 1.5× slower (1.46 to 1.63×, section 3.6): the work inside each operation compiled code calls (reference counts, a slot per result, persistent vectors), the DCG's bookkeeping, Rust's sort of a chunk, and the interpreter for forms handed back.</li>
<li><b>The arithmetic, at 10,000 elements and K = 6.</b> In the hybrid a repair takes {fms(MW["t"])} ms. The profile puts {100 * MW["w"]:.0f}% of it in the compiled code itself ({fms(MW["wc"])} ms) and the rest in the runtime ({fms(MW["rt"])} ms; Table 1). As Wasm the runtime's part becomes 1.46 to 1.63× as long, so a repair would take {fms(MW["lo"])} to {fms(MW["hi"])} ms before counting the transitions saved. The monolith measured {fms(MW["m"])} ms: the transitions it saves come to about {fms(max(0, MW["save_lo"]))} to {fms(MW["save_hi"])} ms. Real, but smaller than what the slower runtime costs. After <code>wasm-opt</code>, {fms(MW["o"])} ms. (An estimate: the shares come from a profiling run, another job, whose profiler adds to the crossings; the times are this job's.)</li>
<li><b>Why large repairs fare better than small ones (our reading, not yet profiled).</b> At larger inputs the best chunk level is larger, and a repair re-merges larger chunks: more of its time is compiled code and its calls into the runtime, which linking makes direct, and less is the DCG's bookkeeping, which linking slows. The two about cancel.</li>
<li><b>Why the plain sort gains instead.</b> It has no DCG, and little runtime work per call: it reads small numbers, which cross as plain words, and pushes them. Its time is mostly compiled code and transitions, so removing the transitions, and letting <code>wasm-opt</code> inline the small operations, makes it faster.</li>
</ul>
<p><b>What this means for “never”.</b> In the terms of section 4.6, each way of keeping the output current is a line y = ax + b over x edits. Against Rust's sort, the line with DCG always starts higher (its b, the first run, is larger), so it meets Rust's line only if its slope a, one repair, is smaller than Rust's, one whole sort. Rust's sort as Wasm does not change. Linking alone makes a small repair's a larger and leaves a large repair's about where it was, so it does not yet move the turn (section 4.6 has where it falls). Arrays in a fixed layout lowered a with one chunk, by 1.2 to 1.3×, and left it at middle levels (section 3.5); compiled code reading the layout itself is what should lower it at every level. It is also the foundation of the next rung: with everything in one module, compiled code can reach the runtime's values directly.</p>
<p><b>The ladder, and where we are.</b> In the hybrid, compiled bodies are separate Wasm modules, and each operation on a value is a host call into the native runtime (measured in section 4). Then:</p>
<ol>
<li><b>Linked:</b> the runtime and every body in one Wasm module; each operation a direct call. Measured here: transitions gone, the runtime 1.5× slower; a net loss for small repairs, about even for large ones.</li>
<li><b>Linked and optimized:</b> <code>wasm-opt -O3</code> across the old boundary, inlining what is small. Measured here: a few percent more at every size, and 1.1 to 1.2× for the plain sort.</li>
<li><b>Direct handles, then fixed layouts:</b> a value read out of another crosses as a pointer to the runtime's own value, not a new slot, skipping the slot and the reference counts; then the hot values laid out so that a read is a plain load (a change to how the runtime represents arrays, until now persistent vectors). Direct handles are built: with the hybrid's native runtime they bought a few percent at most (section 3.5), in the monolith up to 9% (the table of three runs above). Fixed layouts have begun: arrays are in one (technique 8, section 3.3), and a repair with one chunk, and the plain sort, are 1.2 to 1.3× faster for it, with the hybrid and in the monolith alike; a repair at a middle level is unchanged (section 3.5). A fast path to read an element, inlined into the monolith's bodies, bought up to 12 to 16% more there, most with one chunk (step 5, runs 4 and 5 above). Tuples took a layout of their own, their fields inline in the value, which made a repair with one chunk up to 1.26× faster (section 3.5). Fast paths to read an element, a field and an option's content, inlined into the monolith's bodies (steps 5 and 6), bought a few percent at most (section 3.5, items 6 and 9). The probe put a read at 2 ns for an element and its field, against 32 through the hybrid's calls (section 3.6), but its values were plain numbers in the layout; the runtime's are reference-counted and boxed, so a read still finds a value through a pointer and a push still calls the runtime. The next rung is the values themselves: small numbers unboxed in an array's buffer, and pushes in compiled code. It is the rung that should lower a repair's a at every size.</li>
</ol>""") if MW else ""}
""" if MONO else "")

# (Matthew, 2026-12-10: "the monolith breaks even with the hybrid ... a way to run this faster version of someone's
# program in a browser, potentially? ... That's the real environment we should be targeting") the Wasm interpreter,
# the only way Fumola runs in a browser today, against the optimized monolith, from every monolith run's file
def _browser_rows():
    rows = []
    for name, fn in (("1", "mono-run1.txt"), ("2", "mono-run2.txt"), ("3", "mono.txt"), ("4", "mono-run4.txt"), ("5", "mono-run5.txt")):
        try: lines = open(os.path.join(HERE, "data", fn)).read().splitlines()
        except OSError: continue
        for line in lines:
            m = re.match(r"n=(\d+) K=(\d+)", line)
            if not m or "wasm_interp" not in line: continue
            v = {k: {a: float(b) for a, b in re.findall(r"(\w+)=([\d.]+)", body)} for k, body in re.findall(r"(\w+) (repair=[^|]*?)(?= \w+ repair=| \|)", line)}
            mo = v.get("mono_O3_s5") or v.get("mono_O3"); wi = v["wasm_interp"]
            rows.append((name, int(m.group(1)), int(m.group(2)), wi["repair"] / mo["repair"], wi["build"] / mo["build"], wi["plain"] / mo["plain"]))
    return rows
BROWSER = _browser_rows()
def tab_browser():
    if not BROWSER: return ""
    by = {}
    for r, n, k, a, b, c in BROWSER: by.setdefault((n, k), []).append((a, b, c))
    rng = lambda xs: f"{fx(min(xs))} to {fx(max(xs))}"
    body = "".join(f'<tr><td>{n:,}</td><td>{k}</td><td>{rng([x[0] for x in v])}</td><td>{rng([x[1] for x in v])}</td><td>{rng([x[2] for x in v])}</td></tr>' for (n, k), v in sorted(by.items()))
    cap = (f"The runtime compiled to Wasm and interpreting, the only way Fumola runs in a browser today, against the optimized monolith: the interpreter's time ÷ the monolith's (above 1×, the monolith is faster), "
           f"each the range over the {len({r[0] for r in BROWSER})} monolith runs of this section (runs 1 to 5), each run one GitHub job with the rounds interleaved; wasmtime, not a browser. The interpreter as Wasm only to 10,000 elements. Every count agrees.")
    return (f'<div class="wrap" data-cap="{E(cap)}"><table class="nums"><thead><tr><th>elements</th><th>K</th><th>a repair</th><th>the first run with DCG</th><th>the plain sort</th></tr></thead><tbody>' + body + '</tbody></table></div>')
def _browser_lead():
    if not BROWSER: return ""
    rep = [r[3] for r in BROWSER]; first = [r[4] for r in BROWSER]; plain = [r[5] for r in BROWSER]
    return (f"In a browser there is no native runtime, so the hybrid cannot run there; today Fumola runs in a browser only as its interpreter compiled to Wasm. Against that interpreter the monolith repairs "
            f"{fx(min(rep))} to {fx(max(rep))} faster, its first run with DCG {fx(min(first))} to {fx(max(first))} faster, and the plain sort {fx(min(plain))} to {fx(max(plain))} (five runs, up to 10,000 elements, in wasmtime). "
            f"That the monolith breaks even with the hybrid is the good news: it is the form of compiled Fumola that a browser could run, and it gives up little of the hybrid's speed.")
COMP_BROWSER = f"""<h3 id="c-browser">3.8 Could the monolith run in a browser?</h3>
<p><b>{_browser_lead()}</b> The browser is the environment to target, even though these experiments use wasmtime on the command line. Six things stand between this MVP and a page that assembles and runs it.</p>
{tab_browser()}
<ol>
<li><b>Linking while the program runs.</b> The monolith is linked ahead of time, by <code>wasm-merge</code>, from the bodies a recording run compiled (section 3.7). A page must compile bodies as the program runs. The browser's way is dynamic linking: each body its own module, importing the runtime's memory, table and exported functions, so a call into the runtime is an ordinary Wasm-to-Wasm call between instances (cheap in current engines). What that loses is <code>wasm-opt</code> inlining across the boundary, which is what made steps 5 and 6 pay in the monolith; so the compiler must emit those fast paths itself, as loads at offsets it knows, which makes a fixed, declared layout for the hot values (<code>#[repr(C)]</code>, offsets exported by the runtime) a requirement rather than an option. The other way around it, from section 3.6, is to copy only the small hot operations into each body.</li>
<li><b>Making Wasm in the page.</b> The compiler writes each body as Wasm text, which wasmtime assembles; a page needs the binary, so the compiler must emit binary Wasm (or ship an assembler). Then compiling: <code>WebAssembly.compile</code> is asynchronous, and browsers limit synchronous compiles of all but small modules on the main thread, so bodies should compile in the background, in a worker or asynchronously, while the interpreter keeps running the body, as the hybrid already does before a body's second run.</li>
<li><b>The stack.</b> These runs give wasmtime a 512 MB stack, as the interpreter recurses deeply. A browser gives Wasm about 1 MB, and does not let a page raise it. Deep programs need the interpreter's recursion moved to the heap (an explicit continuation), or shallower recursion in the DCG's forcing. Tail calls (<code>return_call</code>, technique 1) are standard in current Chrome and Firefox; other engines need checking.</li>
<li><b>Errors.</b> In the MVP an error inside compiled code ends the run (section 3.7). In a page, compiled code must hand an error back to the interpreter, which Wasm's exception handling allows.</li>
<li><b>Memory and size.</b> wasm32 caps memory at 4 GB, and the finest chunks take up to 2 GB at 10,000 elements (section 4.7): in a browser, coarse chunks are a necessity, not only faster. The runtime is about 5 to 6 MB of Wasm, the same download as the interpreter a page would load today.</li>
<li><b>Another engine.</b> Every number here is wasmtime's (Cranelift). V8 and SpiderMonkey compile Wasm in tiers and differ in how they call across instances, so the ratios need measuring again in a browser; on GitHub, with a headless browser, since the laptop cannot take one.</li>
</ol>
<p><b>A path.</b> First, the monolith in a page as it is, linked ahead of time from a recording run, to measure the browser's ratios against its own interpreter (the table above, in V8). Then bodies compiled in the page as separate modules linked to the runtime, with the fast paths emitted as loads. The DCG and Rust's sort of each chunk run as Wasm in both, as they already do in the monolith.</p>
"""
# (Matthew, 2026-12-10: "suppose an interactive user is editing the program and re-running with the past program's
# DCG, but the monolith needs to change, for the new code? --- is that possible?") section 3.9: link each body as it is
# compiled, so an edit recompiles only what changed (^ticket(1007))
def fig_dyn():
    o = []
    t = lambda x, y, s, bold=False, anchor="start", col="var(--ink)": f'<text class="small" x="{x}" y="{y}" text-anchor="{anchor}" fill="{col}"{" font-weight=\"600\"" if bold else ""}>{E(s)}</text>'
    box = lambda x, y, w, h, fill="var(--paper)", stroke="var(--ink)", dash=False: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="1.8"{" stroke-dasharray=\"5 4\"" if dash else ""}/>'
    good = "color-mix(in srgb, var(--good) 14%, var(--paper))"; soft = "color-mix(in srgb, var(--accent) 10%, var(--paper))"
    # the runtime: one instance, its memory and its table of bodies
    o.append(box(10, 30, 330, 250, soft, "var(--accent)")); o.append(t(24, 54, "the runtime: one Wasm instance", True, col="var(--accent)"))
    o.append(box(30, 70, 290, 80)); o.append(t(44, 94, "memory", True)); o.append(t(44, 114, "values, and the DCG: its nodes and"))
    o.append(t(44, 132, "cached results, kept across edits"))
    o.append(box(30, 168, 290, 96)); o.append(t(44, 192, "table of bodies", True))
    for i, lab in enumerate(["0: g", "1: f", "2: h"]):
        o.append(box(44 + i * 92, 206, 80, 40, good if i == 1 else "var(--paper)", "var(--good)" if i == 1 else "var(--ink)")); o.append(t(84 + i * 92, 231, lab, anchor="middle"))
    # the bodies: small modules
    bx = 430
    o.append(t(bx, 54, "compiled bodies: one small module each", True))
    mods = [("g", 70, False, False), ("f, before the edit", 130, True, False), ("f, after the edit", 190, False, True), ("h", 250, False, False)]
    for name, y, old, new in mods:
        o.append(box(bx, y, 220, 40, good if new else "var(--paper)", "var(--good)" if new else "var(--muted, var(--ink))" if old else "var(--ink)", dash=old))
        o.append(t(bx + 14, y + 25, name, new, col="var(--good)" if new else "var(--ink)"))
    o.append(t(bx + 236, 155, "no longer called", col="var(--muted, var(--ink))"))
    o.append(t(bx + 236, 215, "compiled after the edit,", col="var(--good)")); o.append(t(bx + 236, 231, "set into slot 1", col="var(--good)"))
    # imports: each body imports the runtime's memory, table and operations
    o.append(f'<path d="M{bx} 90 H{353}" stroke="var(--ink)" stroke-width="1.5"/><path d="M355 84 L345 90 L355 96 Z" fill="var(--ink)"/>')
    o.append(t(352, 84, "imports"))
    o.append(f'<path d="M{bx} 210 C380 210 360 226 {44 + 92 + 90} 226" stroke="var(--good)" stroke-width="2" fill="none"/><path d="M{44 + 92 + 91} 220 L{44 + 92 + 81} 226 L{44 + 92 + 91} 232 Z" fill="var(--good)"/>')
    defs = ""
    return (f'<svg class="fig" viewBox="0 0 900 300" role="img" aria-label="The runtime is one Wasm instance holding the memory, with the values and the DCG, and a table of bodies. '
            f'Each compiled body is a small module that imports the runtime. After an edit to f, f is compiled again into a new module and set into f\'s slot of the table; the old module is no longer called, and the DCG stays in the runtime\'s memory.">{defs}{"".join(o)}</svg>')
def _edit_lead():
    rep = [r[3] for r in BROWSER] if BROWSER else []
    vs = f"{fx(min(rep))} to {fx(max(rep))}" if rep else "many times"
    return vs
# (^ticket(1007), measured) the edit bench: tools/dyn-bench.py, GitHub (data/dyn-bench.jsonl; the run in DYN_RUN)
DYN_RUN = "48618413640"
DYN = [json.loads(l) for l in open(os.path.join(HERE, "data", "dyn-bench.jsonl")) if l.strip()]
def _dyn_tab():
    rows = []
    for i, d in enumerate(DYN, 1):
        a, b = d["interp"], d["dyn"]
        lk = {x["run"]: x for x in b.get("link", [])}
        e = lk.get("MONO_EDITED", {})
        f = lk.get("MONO", {})
        rows.append(f'<tr><td>{i}</td><td class="l">{d["case"]}</td><td>{a["first_ms"]:,.0f}</td><td>{a["after_edit_ms"]:,.0f}</td>'
                    f'<td>{b["first_ms"]:,.0f}</td><td>{b["after_edit_ms"]:,.0f}</td><td>{a["after_edit_ms"] / b["after_edit_ms"]:.1f}×</td>'
                    f'<td>{f.get("linked", "")}</td><td>{e.get("linked", "")} ({e.get("link_ms", 0):.0f} ms)</td></tr>')
    return ('<div class="wrap" data-cap="An edit to the caller, then the program run again in the same session, the DCG kept: interpreted (the browser hybrid: the runtime as Wasm, interpreting the edited code) against linked (each body compiled to its own module and linked to the runtime as it is first run). Milliseconds, the medians of 5 interleaved rounds in node on one GitHub runner (run ' + DYN_RUN + '). Bodies linked: in the first run; after the edit, with the time spent compiling and linking them.">'
            '<table class="nums"><thead><tr><th>#</th><th class="l">the edit (mergeSort.fumola)</th><th>interpreted, first run</th><th>interpreted, after the edit</th>'
            '<th>linked, first run</th><th>linked, after the edit</th><th>interpreted ÷ linked, after the edit</th><th>bodies linked, first run</th><th>bodies linked after the edit</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')
def _dyn(case_prefix):
    return next(d for d in DYN if d["case"].startswith(case_prefix))
_D10 = _dyn("chunked: size 10,000")
_DT = _dyn("tiny: size")
COMP_EDIT = f"""<h3 id="c-edit">3.9 What happens to the monolith when the program changes?</h3>
<p><b>It need not be rebuilt: the bodies are linked to the runtime one at a time, as they are first run, so an edit compiles only bodies it has not seen, and the DCG, in the runtime's memory, is kept. Built and measured (^ticket(1007)): after an edit to the chunked sort of 10,000 elements, linked runs {_D10["interp"]["after_edit_ms"] / _D10["dyn"]["after_edit_ms"]:.1f}× faster than interpreting; on the tiny examples the two tie.</b> Section 3.7's monolith is linked ahead of time into one 5 to 6 MB module; linking again after every edit would recompile the whole runtime.</p>
<figure>{fig_dyn()}<figcaption>Figure 5. Bodies linked as they are compiled, after an edit to f. One runtime instance holds the values and the DCG in its memory and the compiled bodies in a table; the edit compiles f again into a small module and sets it into f's slot.</figcaption></figure>
<p><b>How it runs.</b> The runtime is built once as Wasm with its operations exported. When it first runs a body, it hands the body's text to the host (node, here; a browser the same way), which assembles it with wabt, instantiates it against the runtime's memory, table and operations, and puts its two functions in the shared table; calls go through the table, Wasm to Wasm. Bodies are found by the hash of their text, so a body seen before is reused, not compiled again. The edit itself is the runtime's own: it sets the edited file's new text, and the session runs the program again with its DCG.</p>
<p><b>The edits</b> change only a caller in <code>mergeSort.fumola</code>, never the sort: the size by one, or which element is removed. Rows 6 to 10 sort by comparators of rising cost, written in Fumola (^report(88)). The table:</p>
{_dyn_tab()}
<ul>
<li><b>Tiny inputs (rows 1, 2): a tie after the edit, a loss at first.</b> The first run links 40 to 60 bodies (about 200 ms of node assembling text), more than the run itself; after the edit both take about {_DT["interp"]["after_edit_ms"]:,.0f} ms.</li>
<li><b>Chunked inputs (rows 3 to 5): linked wins, and more so after the edit.</b> At 10,000 elements, {_D10["interp"]["first_ms"]:,.0f} against {_D10["dyn"]["first_ms"]:,.0f} ms at first, and {_D10["interp"]["after_edit_ms"]:,.0f} against {_D10["dyn"]["after_edit_ms"]:,.0f} ms after the edit, linking 8 bodies in under 25 ms.</li>
<li><b>The dearer the comparator, the more linking wins (rows 6 to 10).</b> Interpreted, sorting 1,000 elements again after the edit takes {_dyn("by nat")["interp"]["after_edit_ms"]:,.0f} ms with whole numbers and {_dyn("by seq128")["interp"]["after_edit_ms"]:,.0f} ms with 128-element sequences; linked, {_dyn("by nat")["dyn"]["after_edit_ms"]:,.0f} and {_dyn("by seq128")["dyn"]["after_edit_ms"]:,.0f} ms ({_dyn("by seq128")["interp"]["after_edit_ms"] / _dyn("by seq128")["dyn"]["after_edit_ms"]:.0f}× faster).</li>
<li><b>Why 8 bodies are linked after the edit, not 1: they are hot for the first time, not changed.</b> Each body linked after the edit, labelled with its source and diffed against the first run's (tools/body-diff.py, the chunked sort of 1,000), comes from a span the first run never linked: the level tree's setup, which runs once per run (<code>setStickyLevel</code>, <code>stickyInput</code>, <code>chunkInput</code>, <code>fromList</code>, <code>mergeStrategy</code> and a result thunk). A body is compiled on its second run, so these compile on the program's second run, edit or not. They cost 15 to 20 ms in all.</li>
</ul>
<p><b>What it gives up.</b> Linked one at a time, bodies are not optimized together with the runtime, so <code>wasm-opt</code> cannot inline its small operations into them; the compiler must emit those fast paths itself. Steps 5 and 6, which that inlining made, bought a few percent (section 3.5). Which DCG nodes an edit to a body invalidates is a separate question: here the edits change a caller's constant, which the DCG sees as new input.</p>
"""
COMP_NEXT = f"""<h3 id="c-next">3.6 What would remove the crossings altogether?</h3>
<p><b>One representation of values, used by both sides, so nothing is converted at the boundary, and then no boundary at all. Three measurements say where the gain comes from: not from making the calls cheaper, but from removing the work each operation does. Compiled code reading a fixed layout itself read an element and its field 15× faster than through the hybrid's calls.</b></p>
<ul>
<li><b>The design</b> (^ticket(1005)). Compile the runtime itself to Wasm and link compiled code to it: one memory, the runtime's values in it, and compiled code calling the runtime's operations as ordinary Wasm calls, reading nothing directly at first; then fixed layouts for the hot values (a tuple's fields, an array's elements and length) that compiled code reads itself.</li>
<li><b>First measurement: the runtime as Wasm</b> runs this bench 1.46 to 1.63× slower than native (Wasm time ÷ native time), evenly across repairs, the plain sort and the first run, every count the same (GitHub run 48321321651).</li>
<li><b>Second: the call.</b> The operations compiled code calls most, written once and called three ways from the same Wasm loop: as the hybrid's host imports, Wasm to Wasm into the runtime compiled to Wasm, and from Rust directly. A host import costs only 2 to 4 ns more than calling the operation from Rust; the time is in the operation itself (reference counts, a slot per result, the persistent vector), which runs slower as Wasm. So the Wasm-to-Wasm calls were slower than host imports for reading an element and a field and for pushing: 11 to 13% slower in one run (48330227804), 25 to 35% in another (48346254783).</li>
<li><b>Third: direct reads.</b> The values in a fixed layout in the runtime's memory (an array: a count, a length, a capacity and its elements; a tuple: a count, a length and its fields), and the same loops reading it with plain loads: a bounds check, an element and its field; a push that adds one to the element's count and stores it, calling the runtime only to grow; a size that is one load. Nanoseconds per element at 10,000 elements, the same results in every variant (run 48346254783, the table below): reading an element and its field 31.9 through host imports, 2.12 directly (15× faster); pushing 37.4 and 6.24 (6×); a size 6.6 and 2.09 (3×). Rust reading the same layout takes 0.55, 2.35 and 0.27: the Wasm loads cost 3 to 8× Rust's, mostly bounds checks and wasm32 address arithmetic. The probe leaves out what the real design must add: the runtime's own operations (the DCG, the interpreter) using that layout too, or converting at the edges of a compiled region.</li>
</ul>
{TAB_PROBE}
<ul>
<li><b>A monolithic Wasm.</b> The step after linking: put the runtime and the compiled code into one module, so no call crosses a compilation boundary, and the runtime's small operations can be inlined into the compiled code, where a fixed layout turns them into loads. The catch is when to link: the runtime is about 6 MB of Wasm (the whole interpreter, as built for the timing above), too much to recompile each time a body is compiled. Two ways around it: link ahead of time, once, with the bodies a recording run compiles (section 3.7 does this); or copy only the small hot operations into each compiled module, with the values in a fixed layout both sides know.</li>
<li><b>For Hazel</b>, the same aim from the other side: its interpreter holding finished values in the plain JavaScript forms hazel-jit's code already uses, so compiled code and the interpreter share them without conversion.</li>
</ul>
"""

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 087 · Fumola · 2026-12-08, revised {updated} MST · <span class="wip">work in progress</span> · after report 086</p>
<h1>{TITLE}</h1>
<p class="sub">Hazel may benefit from a demanded computation graph (DCG), which records a run so that after an edit only what the edit reaches runs again, notably for its computations over collections (section 6). Before building one for Hazel, we measure one in a language close to Hazel: Fumola, with Adapton's DCG, interpreted and compiled to Wasm. What we learn carries over to Hazel (^ticket(1003), ^ticket(1004), ^ticket(1005); after <a href="../085/">^report(85)</a>; <a href="code.html">the code measured</a>).</p>
<p class="main-idea"><b>The first results are encouraging. With chunking and compiled code, building the DCG costs only {OVERLINE}, and it pays for itself within {MAXCROSS} edits. Making the output a level tree as well lets it be demanded incrementally, so a repair grows much more slowly than the input (4.6); linking the runtime and the compiled code into one Wasm module about breaks even, while laying arrays out flat made the plain sort and one chunk's repair 1.2 to 1.3× faster (3.5, 3.7).</b> Rust's sort, a plain merge sort in Fumola and the same sort with DCG were timed on the same input in one job.</p>
<ul class="findings">
<li><b>Compiling helps everywhere:</b> a repair {fx(RN["rep_lo"])} to {fx(RN["rep_hi"])} faster than interpreted (4.2).</li>
<li><b>Against sorting again in Fumola,</b> a repair is {WINRANGE} faster (plain sort ÷ repair, 4.6); <b>against Rust's sort, also as Wasm,</b> {RUSTFIND} (4.6); at the newest runtime, which fits 500,000 elements in 3.5 GB, one repair costs less than Rust sorting everything from 400,000 up (4.6).</li>
<li><b>Not yet balanced:</b> the DCG's merges follow the level tree's shape over the chunks, balanced only in expectation, not the balanced cut; ^report(88) will measure both.</li>
<li><b>In space,</b> the DCG takes 141 to 264× the memory of Rust sorting a plain vector, mostly for Fumola's values: the input alone takes 59 to 126× (4.6).</li>
<li><b>The monolith</b> (runtime and compiled code in one Wasm module) {MONOFIND} (3.7). It is the form a browser could run, where Fumola now runs only interpreted, as Wasm: against that, the monolith repairs 8 to 20× faster (3.8).</li>
<li><b>Where compiled time goes:</b> the runtime's work on the values compiled code hands it. Arrays in a fixed layout cut it for long arrays (1.2 to 1.3×); compiled code reading such a layout itself was 15× faster in a probe (3.4 to 3.6).</li>
</ul>
<p class="note-forward" style="border-left: 4px solid #9b59d0; padding: 0.5em 0.9em; margin: 1em 0; background: color-mix(in srgb, #9b59d0 8%, transparent)"><b>A note added 2026-12-12 (<a href="../093/">report 93</a>):</b> the comparisons with Rust’s sort in this report set two languages side by side, not a DCG against its own program. A DCG’s benefit is a ratio within one language, the same program with the graph against it without; report 93 writes report 92’s program in Fumola and in Rust (over <code>adapton_rs</code>, building the same trees) and measures each against its own plain runs, where the two behave alike.</p>
<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#intro">Introduction</a>: change propagation, chunks, and the questions.</li>
<li><a href="#overview">Overview</a>: the continuum, one removal at three chunk sizes.</li>
<li><a href="#compiling">Compilation into Wasm</a>: how a body is compiled; how values cross; the techniques; where the time goes in the first run and in a repair; what each change bought; what would remove the crossings; the monolith, whether a browser could run it, and what an edit to the program asks of it.</li>
<li><a href="#results">Experimental results</a>: the setup; compiled against interpreted; the best chunk level; against Rust; the DCG's overhead; the crossover; memory.</li>
<li><a href="#discussion">Discussion</a>: chunking as compilation at one granularity.</li>
<li><a href="#hazel">What this means for Hazel</a>: why linked lists stand in the way of a DCG, what a level tree with chunks gives, and seven design points for a sequence type.</li>
<li><a href="#related">Related work</a>.</li>
<li><a href="#future">Future work</a>.</li>
<li><a href="#conclusion">Conclusion</a>.</li>
<li><a href="#method-a">How this was made</a>, and how to run it again.</li>
<li><a href="#qa">Q and A</a>: a reader’s questions, answered.</li>
</ol>

<h2 id="intro">1. Introduction</h2>
<p><b>Fumola is a small language whose evaluator records a demanded computation graph, as Adapton does, so that after an edit to the input it repairs the last run instead of running again. Whether that pays depends on two costs: the DCG's own overhead, and how much of the run an edit disturbs. Chunks trade one against the other.</b></p>
<ul>
<li><b>Why Hazel.</b> Hazel represents every sequence as a linked list today, and a DCG for Hazel would need sequences that edits disturb only locally. Fumola has both a DCG and such a sequence, the level tree, so this report tests the two together (section 6).</li>
<li><b>The setting.</b> <a href="../085/">^report(85)</a> made re-sorting under edits stable: a level tree over the input, sticky ancestors so a removal never moves the top of the division, and chunks cut by the elements’ symbols, each sorted by one call to Rust's sort. It counted the work as evaluations in the DCG, which hides how much each evaluation does.</li>
<li><b>The questions.</b> Measured in milliseconds: is change propagation ever faster than sorting from scratch in the same language? And for a small edit, is a fine-grained DCG faster, or a coarse one? The chunk level K sets the grain: a chunk ends at a gap whose level reaches K, so a chunk holds about 2<sup>K</sup> elements; K = 0 is one element a chunk, and a K past every level is a single chunk, where a repair is one Rust sort of everything.</li>
<li><b>Contributions.</b> (1) A microsecond clock in Fumola, and a bench that times the build, each repair, and both baselines in one process. (2) The continuum measured at {', '.join(f'{n:,}' for n in RS.SIZES)} elements, every chunk level ({sum(1 for n in RS.SIZES for k in RS.ks(n) if RS.c(n, k))} configurations compiled, {RS.CONFIGS} of them interpreted too; {RS.REPAIRS:,} repairs). (3) A compiler from Fumola to Wasm that runs inside the interpreter, the techniques that cut its costs, where its time goes, and the runtime and compiled code linked into one Wasm module (section 3). (4) One dataset, from one job on one machine, interpreted and compiled to Wasm, asked one question at a time (section 4). (5) An output level tree, so that demanding the output is incremental too (section 4.1). (6) What the results mean for collections in Hazel, and for designing its sequence type (section 6).</li>
</ul>

<h2 id="overview">2. Overview</h2>
<p><b>Take one removal, element h of sixteen, and follow it at three chunk levels.</b></p>
<figure>{FIG1}
<figcaption>Figure 1. The continuum, with made-up levels. Finest: every element is its own chunk and node, so a removal repairs a path of small steps, each interpreted. Middle: the removal re-sorts its chunk in one call to Rust's sort, then the merges above it. Coarsest: one chunk, and the repair is Rust's sort of the whole input, plus Fumola passing every element along.</figcaption></figure>
<ul>
<li><b>The finest chunks</b> have the most reuse and the most overhead: a DCG node per element, each repaired step a step of Fumola plus the DCG's bookkeeping.</li>
<li><b>Middle-sized chunks</b> do the bulk of the sorting in Rust and keep a small DCG above it; a removal re-sorts one chunk and repairs the merges on its path.</li>
<li><b>One chunk</b> is Rust's sort of everything again, but Fumola still moves every element into and out of it, so its cost grows with the whole input. Compiling makes that pass cheaper per element; linking the runtime and compiled code alone did not make it cheaper (section 3.7), and laying arrays out flat did, by 1.2 to 1.3× (section 3.5); it does not make it shorter, so one chunk approaches Rust's sort plus a fast scan, not a repair that touches a path.</li>
</ul>

{COMP_HEAD}
<h3 id="c-phases">3.4 Where does the time go, in the first run and in a repair?</h3>
<p><b>In both phases the crossings between compiled code and the runtime are the largest share, {PH_CROSS}; the compiled code itself takes {PH_WASM}. What differs is the rest. The first run also pays for compiling ({PH_COMPILE}) and for building the DCG, through the runtime's primitives; a repair pays nothing to compile, and its primitives grow with the chunks: with one chunk, at 10,000 elements, they are {PH_PRIM16} of a repair, mostly Rust re-sorting the chunk, which is the work itself.</b></p>
{tab_phases()}
{(f'''<p id="compiled-profile"><b>An earlier, finer profile of a repair, before the boundary changes, says the same with more detail (the table below).</b> At 10,000 elements and K = 6, the host calls took {jprof(10000, 6, "import"):.0f}% of a profiled repair, the compiled code {jprof(10000, 6, "wasm"):.0f}%, forms handed back {jprof(10000, 6, "deleg"):.0f}%, primitives {jprof(10000, 6, "primcall"):.0f}%. The profiler itself costs two clock reads a boundary, charged mostly to the calls, so their true share is between a quarter and a half; perf, without the profiler, agrees on the shape: wasmtime's host-call wrappers, with the operations inlined into them, about 23% of samples, the DCG's own code about a tenth at K = 6 and under 1% with one chunk. What the calls do: a number past a small one becomes a boxed big integer, an array is a persistent vector built a push at a time, and each result takes a slot; freeing and cloning values and rebalancing vectors are the largest named costs after the wrappers. Not yet profiled: the finest chunks (K = 0).</p>
{cap(tab_prof(), "prof")}''') if JP else ""}
<h3 id="c-steps">3.5 What did each change at the boundary buy?</h3>
<p id="steps-lead"><b>Most at first, then less, until the representation changed. Of four steps at the boundary, the first two, in-place pushes and then calls by entry with inline patterns, made a repair at 10,000 elements 1.4 to 1.7× faster; the next two steps, a switch without its tuple and direct handles, bought a few percent at most. Changing the runtime's layouts bought more again: arrays as a flat buffer made one chunk's repair and the plain sort 1.2 to 1.3× faster, and tuples with their fields inline made one chunk's repair up to 1.26× faster, while a repair at a middle level, mostly the DCG's bookkeeping, stayed where it was. Fast paths to read an element, a field or an option's content, inlined into the monolith's bodies, bought a few percent at most (items 1 to 9).</b></p>
{(f'''<p id="unbox-1">The first two changes to the boundary: pushing onto an accumulator in place, then calling compiled functions and matching patterns without the runtime's general machinery. Timed against each other on one runner, together they make a repair at 10,000 elements {stp(10000, 6, "steps0", "steps2"):.2f}× faster at K = 6 and {stp(10000, 16, "steps0", "steps2"):.2f}× with one chunk, and the plain sort {stp(10000, 6, "steps0", "steps2", "p"):.1f}× faster. After them a repair is {stp(10000, 6, "interp", "steps2"):.1f}× and {stp(10000, 16, "interp", "steps2"):.0f}× faster than interpreted (the table below).</p>
<ul>
<li><b>1. In-place pushes.</b> The merges grow their output one push at a time, and each push copied the persistent vector's last block, up to 64 elements, because the compiled code still held the old array. The compiler now checks, for each parameter, that no other compiled variable can hold the same array: every other use only reads it (its size, an element, an argument to another function, a value handed to the interpreter), and the push is in a call of the function itself in tail position. Such a push grows the array in place whenever the runtime holds no other reference to it; otherwise it copies, as before. In the bench, 94 to 99% of these pushes ran in place. On its own this step made one chunk's repair {stp(10000, 16, "steps0", "steps1"):.2f}× faster, and K = 6's {stp(10000, 6, "steps0", "steps1"):.2f}×. Switch cases and a block's last expression also became tail positions, so the merge loops instead of recursing.</li>
<li><b>2. Calls and patterns.</b> A per-import profile then put calls between compiled functions at 16% of a repair and pattern matching at 7%. Each call built a persistent hash map of the callee's parameters, and the callee read them back by hashing. Now a compiled function with plain parameters takes its argument directly, in its closure's own environment. Patterns of <code>null</code>, <code>?p</code>, tuples, literals and variables are tested inline. After that, calls take 8% and matching almost none. This step made K = 6's repair {stp(10000, 6, "steps1", "steps2"):.2f}× faster and left one chunk's unchanged, as a single chunk's repair makes few calls.</li>
<li><b>3. A switch on a pair, without the pair.</b> The merge switches on <code>(xc, yc)</code> twice per element, and each switch built the pair (a <code>tuple</code>, two <code>push</code>es and a <code>finish</code>) only to take it apart again (a <code>proj</code> per case). Now the components go to locals and each case tests them where they are: the merge's body went from 7 tuple builds and 16 projections to 5 and 8. It made almost no difference to a repair: {stp(10000, 6, "steps2", "steps3"):.2f}× at K = 6 and {stp(10000, 16, "steps2", "steps3"):.2f}× with one chunk, within what three rounds can tell apart. The build at K = 6 was {stp(10000, 6, "steps2", "steps3", "b"):.2f}× faster. The crossings it removed were real but small beside the rest of a repair.</li>
<li><b>4. Direct handles.</b> A value read out of another (an array's element, a tuple's field, a record's field, an option's content) now crosses as a borrowed address, not a new slot: no slot, no reference count. Values are cloned only when they leave the run or are stored into another value, and an in-place push only goes through a slot. With the hybrid's native runtime it made no difference that three rounds can see: {stp(10000, 6, "steps3", "steps4"):.2f}× at K = 6 and {stp(10000, 16, "steps3", "steps4"):.2f}× with one chunk (step 3 ÷ step 4). Natively, a slot and a reference count are a few nanoseconds; most of a read is the host call and the persistent vector's lookup, which a borrowed address does not remove. In the monolith, where the runtime runs as Wasm and a slot and a reference count cost more, it bought up to 9% (section 3.7).</li>
{LAYTEXT}
{LAYTTEXT}
{LAYITEXT}
{LAY6TEXT}
<li><b>Measured fairly.</b> The steps are switches in one build, run in one job with the rounds interleaved. Comparing runs from different GitHub runners, even as a speedup over the interpreter, misled: one runner's interpreter was 1.9× slower than another's while its compiled code was about the same, which made the plain sort's speedup over the interpreter appear to rise from 16× to 28× for a change that barely touches it.</li>
<li><b>Checked.</b> Every removal's counts agree with the interpreter's in every variant. Tests check the emitted code: the bench's merge pushes in place and matches inline, and four ways of naming the array again (a second name, a later argument, a call that is not a tail call, a <code>let</code>) keep the copy.</li>
<li><b>After step 4: no conversion at all.</b> Steps 3 and 4 show the limit of removing costs one kind at a time. With one chunk, a repair's remaining imports are mostly reading elements and tuple fields and pushing, each a host call on a reference-counted value. The next design avoids conversion entirely: compile the runtime itself to Wasm and link compiled code to it, so both use one representation in one memory, and compiled code calls the runtime's functions as ordinary Wasm calls (reading nothing directly at first). Section 3.6 measures what that takes, and items 5 to 8 above are its first rung. The same aim, for Hazel, is for its interpreter to hold finished values in the plain JavaScript forms hazel-jit's code uses (^ticket(1005)).</li>
</ul>
{cap(tab_unbox(), "unbox")}
{tab_layout()}
{tab_layout(LAYT, LAYT_INFO, 'Tuples in the same layout, against arrays alone')}
{tab_layout(LAYI, LAYI_INFO, 'Tuples inline, against arrays alone')}
{tab_step6()}''') if ST else ""}

{COMP_NEXT}
{COMP_MONO}
{COMP_BROWSER}
{COMP_EDIT}
<h2 id="results">4. Experimental results</h2>
<p><b>One dataset, asked one question at a time. Each subsection states its question, answers it in a sentence, and shows one comparison.</b></p>
{RES}
<h2 id="discussion">5. Discussion</h2>
<p><b>Chunking is compilation at one granularity: each chunk's sort runs in Rust while everything above it runs in Fumola, interpreted or compiled. The continuum is a dial between Fumola's work and Rust's, and its patterns are Fumola's cost showing; compiling Fumola lowers that cost and moves the best chunk size (sections 4.2, 4.3).</b></p>
<ul>
<li><b>Why the finest chunks lose.</b> Every element is a DCG node, and every node a repair touches is a step of Fumola with the DCG's bookkeeping besides; the plain sort does less per element. Compiling helps here least (section 4.2), as the bookkeeping is Rust already.</li>
<li><b>Why the minimum moves.</b> A repair costs the chunk it re-sorts (Rust, cheap) plus the merges above (Fumola, about a chunk's worth of elements per level, and more levels for smaller chunks). Larger inputs have more levels, so larger chunks pay off.</li>
<li><b>Why the coarse end grows with n.</b> One Rust sort is cheap ({fms(RS.rust_wasm(10000))} ms at 10,000, as Wasm), but Fumola still passes every element into the chunk and out of it, at Fumola's speed.</li>
<li><b>Compiled natively, the picture changes.</b> In Rust, Adapton over chunked sequences ran its first time at 1.1 to 3.2× native and updated 28 to 378× faster than re-running native (the table below). The algorithm is the same; the difference is the language's cost per step, which compiling Fumola to Wasm has begun to cut (section 4.2).</li>
</ul>
{cap(TAB_RUST, "rust")}

<h2 id="hazel">6. What this means for Hazel: collections, and DCGs over them</h2>
<p><b>A DCG pays off when an edit reaches only a small part of a computation. For a computation over a collection, that depends on how the collection is represented: the DCG can only reuse the pieces the representation keeps the same from one run to the next. Hazel's linked lists keep almost nothing the same; a level tree with chunks keeps almost everything, and this report measures what that costs and what it buys.</b></p>
<figure>{FIG_HAZEL}<figcaption>Figure {RN.get("fig_next", 7) if RN else 7}. One removal, under a DCG, over the same sixteen elements represented two ways, with made-up levels.</figcaption></figure>
<h3 id="hazel-lists">6.1 Why Hazel's lists stand in the way</h3>
<ul>
<li><b>Every sequence in Hazel is a linked list today.</b> A map, a filter or a fold walks it from its head, one element a step; a sort divides it by length.</li>
<li><b>Under a DCG, the pieces a computation can reuse are the calls whose inputs did not change.</b> Over a linked list those calls are suffixes: an edit at position i re-runs every call from the head to i, and a sort that halves by length shifts every split after the edit, so nearly every sub-sort sees different elements (Figure {RN.get("fig_next", 7) if RN else 7}, above). Without a stable division, the work a removal repairs grows linearly with the input (<a href="../085/">^report(85)</a>).</li>
</ul>
<h3 id="hazel-tree">6.2 What a level tree with chunks gives instead</h3>
<ul>
<li><b>A division that does not move.</b> A level tree divides a sequence by each element's own level, drawn from its name, not by length, so an edit changes only the nodes on its path to the root; sticky ancestors keep even the top of the tree in place (<a href="../085/">^report(85)</a>).</li>
<li><b>Fewer, larger nodes.</b> Below a chunk level, runs of elements are arrays, sorted or scanned in one step, so the DCG has a node per chunk, not per element. What that costs and buys, and how to choose the chunk size, are in section 6.3.</li>
</ul>
<h3 id="hazel-design">6.3 What these findings suggest for a sequence type in Hazel</h3>
<p><b>A sequence type for Hazel, designed so that a DCG can keep computations over it current, would follow from each finding here. Seven design points, each with the evidence for it.</b></p>
<ol>
<li><b>Divide by names, not by length.</b> A level tree's shape comes from its elements' own names, so an edit moves only the nodes on its path; a division by length moves every split after the edit, and the work a repair does then grows with the input (section 6.1, <a href="../085/">^report(85)</a>). Sticky ancestors keep even the top in place under removals.</li>
<li><b>Leaves are chunks, not elements.</b> One element a chunk loses to recomputing from scratch: every element is a DCG node, and the bookkeeping costs more than the work it saves (sections 4.3, 5). With a node per chunk, the first run costs {OVERLINE}, and the DCG pays for itself within {MAXCROSS} edits (sections 4.5, 4.6).</li>
<li><b>The chunk size is a choice, with two good answers.</b> If few edits are expected, coarse chunks pay off soonest: a cheap first run. If many, middle-sized chunks repair fastest: a dearer first run, earned back over the edits (section 4.6; at {max(RS.SIZES):,} elements, K = {RN["soon"][max(RS.SIZES)] if RN else "…"} against K = {RN["best"][max(RS.SIZES)][0] if RN else "…"}). The best size also grows with the input and with the speed of the code inside a chunk (section 4.3). So the type should carry its chunk size as a parameter with a default chosen from its length, not fix it.</li>
<li><b>Outputs are sequences too, demanded incrementally.</b> A sort, map or filter over a sequence should give a sequence of the same kind, a level tree over its result, so that a consumer demands only what it reads. Ending a computation by walking its whole output makes every repair at least as long as the output, whatever the DCG saves above it (section 4.1).</li>
<li><b>Operations build their own DCG.</b> Map, filter, fold, sort and merge as library code whose recursion makes one named thunk per tree node, as Fumola's <code>levelTree</code> does: a Hazel program that uses them gets incremental computation over its collections without naming anything itself.</li>
<li><b>Chunks in the compiled code's own form.</b> A chunk is an array, the form hazel-jit's compiled code already passes to a page without copying (its segments, <a href="../074/">^report(74)</a>). Compiled code should read a chunk directly: reading through calls into a runtime, with a reference count and a slot per element, was 15× slower than direct loads in this report's probe (section 3.6). Removing the boundary without changing the representation was not enough: linking Fumola's runtime and its compiled code into one Wasm module about broke even (section 3.7). Changing the representation was: Fumola's arrays laid out flat, shared by its interpreter and compiled code, made the passes over long arrays 1.2 to 1.3× faster with no change to the compiler, and small tuples held inline, with no allocation of their own, made one chunk's repair up to 1.26× faster (section 3.5). For Hazel's compiled JavaScript this suggests (not measured there) that what compiled code builds per element, such as a pair in a merge, should avoid an allocation of its own where the engine cannot remove it. For Hazel, that puts the weight on the interpreter and compiled code sharing one representation of values, not on making calls between them cheaper. And an accumulator that only one function holds should grow in place (section 3.3).</li>
<li><b>Names for elements, and holes.</b> Two questions are open for Hazel. Where an element's name comes from: where it was made, or the editor's own term ids. And what a cached result is when a computation's inputs contain holes. Both need answers before the design is fixed, and the costs above need measuring again in JavaScript, where Hazel's compiled code runs.</li>
</ol>
<p>Matthew and Cyrus have discussed sequence representations and chunking for Hazel several times; these points are what the measurements here add to that discussion.</p>

<h2 id="related">7. Related work</h2>
<ul>
<li><b>Adapton:</b> Hammer, Phang, Hicks and Foster, “Adapton: Composable, Demand-Driven Incremental Computation”, PLDI 2014; with names, Hammer et al., “Incremental Computation with Names”, OOPSLA 2015.</li>
<li><b>Chunked data in self-adjusting computation:</b> Chen, Acar and Tangwongsan, <a href="https://dl.acm.org/doi/pdf/10.1145/2692915.2628150">“Functional Programming for Dynamic and Large Data with Self-Adjusting Computation”</a>, ICFP 2014: probabilistic chunking by a hash of each item’s identity, and the same trade of block size against update time, measured for merge sort among others. Chen, Dunfield and Acar, “Type-Directed Automatic Incrementalization”, PLDI 2012: blocks chosen by type.</li>
<li><b>Adapton in Rust, chunked:</b> cuplv/adapton.rust and the IODyn collections (cuplv/iodyn.rust), with results at <a href="https://github.com/cuplv/adapton-talk">cuplv/adapton-talk</a> (2017): folds, maps, filters and reverse over chunked sequences, no merge sort (section 5's table).</li>
<li><b>Re-sorting under edits in Fumola:</b> <a href="../085/">^report(85)</a>: level trees, sticky ancestors, chunks counted in evaluations.</li>
</ul>

<h2 id="future">8. Future work</h2>
<ol>
<li><b>Sequences for Hazel.</b> A sequence type on the level tree, with array leaves, outputs demanded incrementally, and collection operations that build their DCG themselves (section 6.3; ^ticket(846), ^ticket(990)).</li>
<li><b>Fixed layouts in the monolith.</b> The runtime's hot values laid out so that compiled code reads them with plain loads (section 3.6's probe: 15× for an element and its field), the rung after direct handles (section 3.7, ^ticket(1005)). Arrays and tuples are laid out so already (section 3.5: arrays as a length and a shared buffer; tuples with their fields inline, as arrays' layout made them slower, allocating twice for a small tuple). Compiled code reads them on an inlined fast path (steps 5 and 6), which bought a few percent; what remains is the values themselves, reference-counted and boxed, where the probe's were plain numbers: small numbers unboxed in an array's buffer, and pushes done by compiled code.</li>
<li><b>Larger inputs still.</b> Past 200,000 elements, where section 4.6's trend says a repair should pull further ahead of Rust sorting everything; and the monolith there, with fixed layouts.</li>
<li><b>Other edits.</b> Insertions, including of a sticky element (<a href="../085/">^report(85)</a> section 4.2), and runs of edits.</li>
<li><b>The finest chunks, profiled.</b> Where a repair's time goes at K = 0, per evaluation: the DCG's bookkeeping against Fumola's own steps.</li>
</ol>

<h2 id="conclusion">9. Conclusion</h2>
<p><b>In Fumola, compiled to Wasm, with chunks and an output that is demanded incrementally, a DCG pays for itself within {MAXCROSS} edits, and a repair is {WINRANGE} faster than sorting again in Fumola (one plain sort ÷ one repair, at each size's fastest level). {RUSTABS}: a repair pays for the edit's path, a sort for the whole input.</b> The best chunk level depends on the input's size and on how many edits are expected (sections 4.3, 4.6). What remains is mostly the runtime's work on the values compiled code hands it (section 3.4); linking the runtime and the compiled code into one Wasm module about breaks even, as the runtime runs slower as Wasm than natively (section 3.7), while laying arrays out flat and holding small tuples inline made a repair with one chunk 1.2 to 1.3× faster (section 3.5), and compiled code reading such a layout itself was 15× faster in a probe (section 3.6): the gains are in the representation, not the boundary. For Hazel, the lesson is about collections: a DCG over them needs a division that edits do not move, chunks at the leaves, and outputs that are demanded incrementally too, which a level tree gives (section 6).</p>

<h2 id="method-a">A. How this was made</h2>
<p><b>To run section 4 again.</b> Everything in sections 4.1 to 4.7 is one job: <code>.github/workflows/report87-data.yml</code> in Adapton/fumola, or by hand (about three hours on a GitHub runner):</p>
<pre class="code" data-lang="sh">git clone https://github.com/Adapton/fumola &amp;&amp; cd fumola &amp;&amp; git checkout {RS.META.get("sha", "exp/1004-wasm") or "exp/1004-wasm"}
cargo build --release -p fumola_jit --features run --bin fumola-mixed
cargo build --release -p rust_sort_probe &amp;&amp; cargo build --release -p rust_sort_probe --target wasm32-wasip1
RUSTFLAGS="-C link-arg=-zstack-size=536870912" cargo build --release -p fumola --no-default-features --bin fumola-eval --target wasm32-wasip1
cp target/wasm32-wasip1/release/rust-sort-probe.wasm target/release/
RUST_WASM=target/wasm32-wasip1/release/fumola-eval.wasm RUST_PROBE=target/release/rust-sort-probe ROUNDS=3 COUNT=30 \
  python3 tools/report87-data.py target/release/fumola-mixed 500:0-10 1000:0-12 10000:2-16 20000:4-18@compiled 30000:4-18@compiled \
  40000:4-18@compiled 50000:4-18@compiled 100000:6,8,10,12,14,16,18@compiled 200000:8,10,12,14,16,18@compiled &gt; report87-data.jsonl</pre>
<p>One JSON line a run, raw times in microseconds; <code>087/results.py</code> in the reports repository turns them into section 4. The code measured is on <a href="code.html">its own page</a>.</p>

<div class="wrap" data-cap="{E(LBL['builds'])}"><table class="nums"><thead><tr><th class="l">what</th><th class="l">where</th></tr></thead><tbody>
<tr><td class="l">section 4's dataset</td><td class="l">Adapton/fumola at {RS.META.get("sha", "")[:10]}, tools/report87-data.py in .github/workflows/report87-data.yml, GitHub run {RS.META.get("run", "")}; data/report87-data.jsonl</td></tr>
<tr><td class="l">Rust's sorts, native and Wasm</td><td class="l">{"the same job (rust lines in data/report87-data.jsonl)" if RS.RUST_IN_JOB else "GitHub run 48349437499 (tools/runtime-wasm.py and crates/rust_sort_probe, runtime-wasm.yml); data/rust-wasm.txt"}</td></tr>
<tr><td class="l">the runtime as Wasm (section 3.6)</td><td class="l">crates/fumola/src/bin/fumola-eval.rs for wasm32-wasip1, tools/runtime-wasm.py, GitHub run 48321321651</td></tr>
<tr><td class="l">the call and direct-read probes (section 3.6)</td><td class="l">crates/fumola_jit/src/probe_core.rs and probe_flat.rs, crates/fumola_rt_probe, the fumola-link-probe binary, link-probe.yml; GitHub runs 48330227804 and 48346254783</td></tr>
<tr><td class="l">the code page</td><td class="l">087/gen087_code.py, listings cut by git show at section 4's commit</td></tr>
<tr><td class="l">the boundary steps 1 to 4</td><td class="l">exp/1004-wasm at 7c498c7 (in-place pushes; tests/own.rs), 27d3062 (calls by entry, inline patterns), 81511c8 (a switch on a tuple, unbuilt) and 14c84d9 (direct handles), timed paired by tools/jit-steps.py, GitHub run 48379262211, data/jit-steps.txt (section 3.5); profiles data/jit-prof-unbox.txt, data/jit-prof-unbox2.txt</td></tr>
<tr><td class="l">the compiled profile</td><td class="l">exp/1004-wasm at af5e428: tools/jit-prof.py (self time by boundary, FUMOLA_JIT_PROF=1) and tools/jit-perf.sh (perf, grouped by crate), GitHub run 48193498501; data/jit-prof.txt, data/jit-perf.txt (section 3.4)</td></tr>
<tr><td class="l">the machine</td><td class="l">GitHub’s ubuntu-latest runners, single-threaded processes</td></tr>
<tr><td class="l">the data</td><td class="l">087/data/report87-data.jsonl (section 4); this page’s JSON</td></tr>
<tr><td class="l">the figures</td><td class="l">087/gen087.py; Figure 1 an illustration with made-up levels</td></tr>
</tbody></table></div>

<h2 id="qa">B. Q and A</h2>
<p><b>Questions readers asked, and their answers from this report's data.</b></p>
<ol>
<li><b>When does keeping less dependency information save more than recomputing a larger chunk costs?</b> Up to the chunk level that repairs fastest: {", ".join(f"K = {RN['best'][n][0]} at {n:,}" for n in RS.SIZES)} elements (section 4.3). Coarser than that, each repair re-sorts more than it saves in bookkeeping; finer, the DCG's nodes cost more than the re-sorting they avoid. Compiling Fumola moves the balance coarser, as it makes Fumola's own steps cheaper and leaves the DCG's bookkeeping, already Rust, as it was.</li>
<li><b>Is there a comparison on the same machine, with the same inputs and edits?</b> Yes: section 4's dataset ran in one job on one machine, every size and chunk level, interpreted and compiled interleaved, over the same input (seed 10) and the same removals.</li>
<li><b>Is there a public example, and the command to run it?</b> Fumola is public, at github.com/Adapton/fumola; Appendix A has the commit, the commands and the workflow that make section 4, and the code measured is on <a href="code.html">its own page</a>.</li>
<li><b>Do the compiled times include compiling and startup, and where does the up-front cost pay off?</b> Each body is compiled the second time it runs, inside the first run: 45 to 57 bodies, 65 to 89 ms in all, about 1.5 ms each (section 3.1), so the first-run times in section 4 include compiling; repairs come after it, in steady state. Where the up-front cost pays off is the crossover, as our 2017 Adapton results in Rust measured it (section 5's table): section 4.6 gives it, with cumulative plots, at each size's best chunk levels.</li>
</ol>
</main></body>'''

head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(DESC)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
_tn = [0]
def _caption(m):
    i = _tn[0]; _tn[0] += 1
    return f'<p class="tcap" id="table-{i + 1}"><b>Table {i + 1}.</b> {m.group(1) or ""}</p>\n<div class="wrap"><table'
# (every table carries its caption, data-cap, so a table that moves keeps it; numbered in page order)
body = re.sub(r'<div class="wrap"(?: data-cap="([^"]*)")?><table', _caption, body)
NUMS = dict(re.findall(r'<h2 id="([\w-]+)">([0-9A-Z]+)\.', body))
o0 = body.index('<ol class="outline">'); o1 = body.index('</ol>', o0)
outl = body[o0:o1].replace('<ol class="outline">', '<ol class="outline" style="list-style: none; padding-left: 0">')
outl = re.sub(r'<li><a href="#([\w-]+)">', lambda m: f'<li>{NUMS.get(m.group(1), "")}. <a href="#{m.group(1)}">', outl)
body = body[:o0] + outl + body[o1:]
os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))

# ---- thumbnail: repair time against K, a U
STY = ("<style>.bg { fill: #ffffff; } .t { font: 700 15px system-ui, sans-serif; fill: #1f2328; } .m { font: 9px system-ui, sans-serif; fill: #5b6470; } .u { fill: none; stroke: #2563eb; } .p { stroke: #eb6834; }"
       " .r { stroke: #b07d00; fill: none; } @media (prefers-color-scheme: dark) { .bg { fill: #16181d; } .t { fill: #e8e6e3; } .m { fill: #a2a9b3; } .u { stroke: #60a5fa; } .p { stroke: #f08a5d; } .r { stroke: #e0b341; } }</style>")
# (Matthew, 2026-12-09: the crossover plots are the more interesting picture for the thumbnail) total time against
# edits at the largest size measured interpreted and compiled: sorting again each edit, against the first run with DCG
# plus a repair each edit (the level that pays off soonest), and Rust's sort as Wasm, dashed
if RN:
    n = max(RS.SIZES); k = RN["soon"][n]
    first, rep, plain_, rust_ = RS.val(n, k, "first"), RS.val(n, k, "repair"), RS.at_size(n, "plain"), RS.rust_wasm(n)
    E = 10
    tot = lambda e, a, b: a + e * b
    top = max(tot(E, plain_, plain_), tot(E, first, rep))
    X = lambda e: 20 + e / E * 280; Y = lambda v: 182 - v / top * 122
    line = lambda f: " ".join(f"{X(e):.0f},{Y(f(e)):.0f}" for e in range(E + 1))
    thumb = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200">{STY}<rect class="bg" width="320" height="200"/>'
             f'<text class="t" x="16" y="28">With DCG, in milliseconds</text><text class="m" x="16" y="44">total time over 10 edits, {n:,} elements: sorting again against the DCG</text>'
             f'<polyline class="p" points="{line(lambda e: (e + 1) * plain_)}" fill="none" stroke-width="2.5"/>'
             f'<polyline class="u" points="{line(lambda e: first + e * rep)}" stroke-width="2.5"/>'
             f'<polyline class="r" points="{line(lambda e: (e + 1) * rust_)}" fill="none" stroke-width="1.5" stroke-dasharray="5 4"/></svg>\n')
    open(os.path.join(HERE, "img", "thumb.svg"), "w").write(thumb)
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
json.dump({"title": TITLE, "blurb": DESC,
           "builds": {"fumola": "Adapton/fumola exp/990-balanced-split, bench/1003-chunk-ms at efc813e, release, GitHub ubuntu-latest"},
           "measures": {"repair ms": "one removal inside A.scratch: the cell removed and the output forced, by prim clockMicros",
                        "build ms": "chunking, the level tree and the sorted output forced, from scratch, with the graph",
                        "plain ms": "a plain merge sort written in Fumola over the same values, no graph",
                        "native ms": "Rust's arraySort over the same values", "peak MB": "/usr/bin/time %M of the process"},
           "runs": f"{CONFIGS} configurations, {REPAIRS} repairs, {WRONG} wrong",
           "files": ["gen087.py", "data/chunk-time-*.txt"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 087/index.html;", updated, CONFIGS, "configs", REPAIRS, "repairs", WRONG, "wrong")
