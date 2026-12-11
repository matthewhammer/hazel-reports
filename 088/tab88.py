"""^report(88)'s tables from the sweep (rep88.py); each returns "" until its data is in, so the page keeps its placeholder."""
import html, math
import rep88 as R
E = lambda s: html.escape(str(s), quote=True)
fms = lambda v: "–" if v is None else (f"{v:,.0f}" if v >= 100 else f"{v:,.1f}" if v >= 10 else f"{v:,.2f}")
fx = lambda v: "–" if v is None else f"{v:,.1f}×"
nv = lambda v: "never" if v is None else f"{v:,}"
SWEEP_RUN = "48630770777"

def _wrap(cap, head, rows):
    L = ' class="l"'
    th = "".join(f"<th{L if h.startswith('~') else ''}>{h.lstrip('~')}</th>" for h in head)
    def td(j, c):
        left = j == 0 and isinstance(c, str) and not c[:1].isdigit()
        return f"<td{L if left else ''}>{c}</td>"
    body = "".join("<tr>" + "".join(td(j, c) for j, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="wrap" data-cap="{E(cap)}"><table class="nums"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'

def _so_far():
    missing = [c for c in R.CMPS if c not in R.CMPS_IN]
    return "" if not missing else f" Comparators measured so far: {', '.join(R.CMPS_IN)}; still running: {', '.join(missing)}."

def _src():
    return f"one GitHub job per comparator and shape (run {SWEEP_RUN}), compiled (the hybrid), medians of 30 removals and 3 interleaved rounds."

def _shape_of(cmp):
    """the shape this report recommends, balanced, if measured"""
    return "balanced" if R.have(cmp, "balanced") else "tree"

def ladder():
    if not R.CMPS_IN: return ""
    rows = []
    for cmp in R.CMPS_IN:
        sh = _shape_of(cmp)
        for n in R.SIZES:
            k, c = R.best(cmp, sh, n, lambda c: R.cross(c, c["plain"]) if R.cross(c, c["plain"]) is not None else 1e9)
            if c is None: continue
            rn, rw = R.rust(cmp, n, "native"), R.rust(cmp, n, "wasm")
            rows.append([CMPN(cmp), f"{n:,}", fms(rn), fms(rw), fms(c["plain"]), fms(c["build"]), fms(c["repair"]), k, f"{c['rss']:,.0f}",
                         fx(c["plain"] / rn) if rn else "–", fx(c["repair"] / rn) if rn else "–"])
    cap = ("The ladder, by comparator and size, in milliseconds: Rust's sort_by, native and as Wasm (wasmtime), with the same comparator; Fumola's plain merge sort; the DCG's first run and one repair, "
           "at the chunk level that pays soonest against the plain sort, divided by the balanced cut; the process's peak memory, MB. The last two: plain Fumola and a repair over Rust native. " + _src() + _so_far())
    return _wrap(cap, ["~comparator", "elements", "Rust, native", "Rust, Wasm", "plain Fumola", "DCG first run", "a repair", "K", "peak MB", "plain ÷ Rust", "repair ÷ Rust"], rows)

def CMPN(c): return R.CMP_NAME.get(c, c)

def chunks(cmp="record", n=10000):
    sh = _shape_of(cmp)
    ks = R.levels(cmp, sh, n)
    if not ks: return ""
    rows = []
    for k in ks:
        c = R.cell(cmp, sh, n, k)
        rows.append([k, c["chunks"] or "–", fms(c["build"]), fx(c["build"] / c["plain"]), fms(c["repair"]), nv(R.cross(c, c["plain"])), nv(R.cross(c, R.rust(cmp, n, "wasm")))])
    cap = (f"One comparator ({CMPN(cmp)}) at {n:,} elements, by chunk level K (a chunk is about 2^K elements), {sh} division: the first run with the DCG and its overhead over the plain sort "
           f"({fms(R.cell(cmp, sh, n, ks[0])['plain'])} ms), a repair, and the crossovers against the plain sort and against Rust's sort as Wasm. " + _src())
    return _wrap(cap, ["K", "chunks", "first run, ms", "overhead", "a repair, ms", "crossover (vs plain)", "crossover (vs Rust, Wasm)"], rows)

def shapes():
    rows = []
    cmp = next((c for c in R.CMPS_IN if R.have(c, "tree")), None)
    if not cmp: return ""
    for n in R.SIZES:
        for k in R.levels(cmp, "tree", n):
            c = R.cell(cmp, "tree", n, k)
            if not c or not c["leaves"]: continue
            L = c["leaves"]; left = c["root_left"]
            small = min(left, L - left)
            rows.append([f"{n:,}", k, f"{L:,}", c["depth"], f"{math.log2(L):.1f}" if L > 1 else "0", f"{left:,} : {L - left:,}", f"{100 * small / L:.0f}%"])
    cap = ("The level tree over the chunks that report 87's sort merged along: its leaves (chunks and placeholders), its depth against log2 of the leaves (a balanced tree's), "
           "and its root split, with the smaller side as a share of the leaves (50% balanced). The same symbols for every comparator, so one comparator's runs suffice. " + _src())
    return _wrap(cap, ["elements", "K", "leaves", "depth", "log2 leaves", "root split", "smaller side"], rows)

def balance():
    rows = []
    for cmp in R.CMPS_IN:
        if not (R.have(cmp, "tree") and R.have(cmp, "balanced")): continue
        for n in R.SIZES:
            for k in R.levels(cmp, "balanced", n):
                t, b = R.cell(cmp, "tree", n, k), R.cell(cmp, "balanced", n, k)
                if not (t and b): continue
                rows.append([CMPN(cmp), f"{n:,}", k, fms(t["build"]), fms(b["build"]), fms(t["repair"]), fms(b["repair"]), fx(t["repair"] / b["repair"]),
                             nv(R.cross(t, t["plain"])), nv(R.cross(b, b["plain"]))])
    if not rows: return ""
    cap = ("The level tree's division against the balanced cut, same comparator, size and K, compiled: the first run, a repair, and the crossover against the plain sort. "
           "Tree ÷ balanced above 1× means balance helped. " + _src() + _so_far())
    return _wrap(cap, ["~comparator", "elements", "K", "first run, tree", "first run, balanced", "repair, tree", "repair, balanced", "repair, tree ÷ balanced", "crossover, tree", "crossover, balanced"], rows)

def demand():
    rows = []
    for cmp in R.CMPS_IN:
        sh = _shape_of(cmp)
        for n in R.SIZES:
            k, c = R.best(cmp, sh, n, lambda c: c["stream"])
            if c is None: continue
            rows.append([CMPN(cmp), f"{n:,}", k, fms(c["stream"]), fms(c["repair"]), fx(c["repair"] / c["stream"])])
    if not rows: return ""
    cap = ("A repair forced only to the output tree (what a reader of part of the output waits for) against a repair with every element read, at the level fastest for the first, in ms. " + _src() + _so_far())
    return _wrap(cap, ["~comparator", "elements", "K", "to the output tree", "every element read", "ratio"], rows)

def axis():
    rows = []
    for cmp in R.CMPS_IN:
        sh = _shape_of(cmp)
        for n in R.SIZES:
            rn = R.rust(cmp, n, "native")
            k, c = R.best(cmp, sh, n, lambda c: c["build"] / c["plain"])
            if c is None or not rn: continue
            k2, c2 = R.best(cmp, sh, n, lambda c: R.cross(c, c["plain"]) if R.cross(c, c["plain"]) is not None else 1e9)
            ns = rn * 1e6 / (n * max(1.0, math.log2(n)))
            rows.append([CMPN(cmp), f"{n:,}", f"{ns:.1f}", fx(c["build"] / c["plain"]), k, nv(R.cross(c2, c2["plain"])), k2, nv(R.cross(c2, R.rust(cmp, n, "wasm")))])
    if not rows: return ""
    cap = ("The comparator's cost against the DCG's two numbers: Rust's time per comparison (sort_by native ÷ n log2 n, ns); the least overhead over the plain sort and its K; the soonest crossover against the plain sort, its K, "
           "and at that K the crossover against Rust's sort as Wasm. " + _src() + _so_far())
    return _wrap(cap, ["~comparator", "elements", "Rust ns per comparison", "least overhead", "K", "soonest crossover (vs plain)", "K", "then vs Rust, Wasm"], rows)

def best_table():
    rows = []
    for cmp in R.CMPS_IN:
        for n in R.SIZES:
            opts = []
            for sh in R.SHAPES:
                for k in R.levels(cmp, sh, n):
                    c = R.cell(cmp, sh, n, k)
                    if c: opts.append((sh, k, c))
            if not opts: continue
            o = min(opts, key=lambda t: t[2]["build"] / t[2]["plain"])
            x = min(opts, key=lambda t: R.cross(t[2], t[2]["plain"]) if R.cross(t[2], t[2]["plain"]) is not None else 1e9)
            r = min(opts, key=lambda t: t[2]["repair"])
            rows.append([CMPN(cmp), f"{n:,}", f"{o[0]}, K = {o[1]}", fx(o[2]["build"] / o[2]["plain"]), f"{x[0]}, K = {x[1]}", nv(R.cross(x[2], x[2]["plain"])),
                         f"{r[0]}, K = {r[1]}", fms(r[2]["repair"]), nv(R.cross(r[2], R.rust(cmp, n, "wasm")))])
    if not rows: return ""
    cap = ("The settings a reader would pick, by comparator and size, compiled, over both divisions and every level measured: the least overhead (first run ÷ plain sort); the soonest crossover against the plain sort; "
           "the fastest repair, and its crossover against Rust's sort as Wasm. " + _src() + _so_far())
    return _wrap(cap, ["~comparator", "elements", "least overhead at", "overhead", "soonest crossover at", "edits", "fastest repair at", "a repair, ms", "edits to beat Rust, Wasm"], rows)

SHORT = {"nat": "whole numbers", "record": "records", "point": "points", "seq16": "12-long prefixes", "seq128": "124-long prefixes"}
def _secs(y, full=False):
    s = y / 1e3
    t = f"{s:,.0f}" if s >= 10 or s == 0 else f"{s:,.1f}" if s >= 1 else f"{s:,.2f}"
    return t + (" s" if full else "")

def fig_cross(num, sizes=(10000, 100000)):
    """Matthew, 2026-12-11: the crossover plots are the best way to convey this. Total time against edits, one panel per
    comparator and size: sorting again after each edit (plain Fumola; Rust native; Rust as Wasm) against the DCG's first run
    plus a repair per edit, at the level that pays soonest against plain Fumola, and at the level with the fastest repair."""
    from _panel import panel as _p, key as _key
    parts, row = [], 0
    for n in sizes:
        col = 0
        for cmp in R.CMPS_IN:
            sh = _shape_of(cmp)
            ks, cs = R.best(cmp, sh, n, lambda c: R.cross(c, c["plain"]) if R.cross(c, c["plain"]) is not None else 1e9)
            kf, cf = R.best(cmp, sh, n, lambda c: c["repair"])
            if cs is None: continue
            rn, rw = R.rust(cmp, n, "native"), R.rust(cmp, n, "wasm")
            x = R.cross(cs, cs["plain"]) or 0
            span = min(40, max(10, 2 * x)); step = max(1, span // 10)
            xs = list(range(0, span + 1, step))
            ser = [{"name": "plain Fumola, again each edit", "color": "var(--s2)", "pts": [(e, (e + 1) * cs["plain"]) for e in xs]},
                   {"name": f"DCG, K = {ks} (pays soonest)", "color": "var(--s3)", "pts": [(e, cs["build"] + e * cs["repair"]) for e in xs]}]
            if kf != ks:
                ser.append({"name": f"DCG, K = {kf} (fastest repair)", "color": "var(--s3)", "dash": True, "pts": [(e, cf["build"] + e * cf["repair"]) for e in xs]})
            if rw: ser.append({"name": "Rust as Wasm, again each edit", "color": "var(--s1)", "dash": True, "pts": [(e, (e + 1) * rw) for e in xs]})
            if rn: ser.append({"name": "Rust native, again each edit", "color": "var(--s1)", "pts": [(e, (e + 1) * rn) for e in xs]})
            parts.append(_p(62 + col * 188, 96 + row * 300, 140, 190, f"{n:,}: {SHORT[cmp]}", ser, xs[::2], _secs, ylog=False, ylab="total time", xlog=False, xlab="edits"))
            col += 1
        row += 1
    if not parts: return ""
    k_svg, _ = _key([("var(--s2)", False, "plain Fumola, sorted again after each edit"), ("var(--s3)", False, "with DCG, the level that pays soonest"),
                     ("var(--s3)", True, "with DCG, the level with the fastest repair"), ("var(--s1)", True, "Rust's sort_by as Wasm, again each edit"),
                     ("var(--s1)", False, "Rust's sort_by native, again each edit")], x=62, y=16)
    cap = (f"Figure {num}. Total time against edits, by comparator (columns) and size (rows), compiled (the hybrid), {_shape_of('nat')} division where measured: "
           "a line that sorts again after every edit rises by its whole sort per edit; the DCG's starts at its first run and rises by one repair per edit. Where the DCG's line crosses plain Fumola's is the crossover (section 2). "
           "Hover a point for its numbers. " + _src())
    return (f'<figure id="figure-{num}"><svg class="viz" viewBox="0 0 1000 {96 + row * 300}" width="100%" role="img" aria-label="Total time against edits, per comparator and size">{k_svg}{"".join(parts)}</svg>'
            f'<figcaption>{E(cap)}</figcaption></figure>')

# ---- Hazel (sections 10 and 12): hazeljs-examples node/sort88.mjs, GitHub run 48798702921, data/sort88/
HZ_RUN = "48798702921"
def _hz():
    import json, os
    d = os.path.join(R.HERE, "data", "sort88")
    T, M = {}, {}
    if not os.path.exists(os.path.join(d, "time.jsonl")): return T, M
    for l in open(os.path.join(d, "time.jsonl")):
        r = json.loads(l)
        if "way" in r: T[(r["way"], r["cmp"], r["n"])] = r
    for l in open(os.path.join(d, "mem.jsonl")):
        if l.startswith("{"):
            r = json.loads(l); M[(r["mem"], r["cmp"], r["n"])] = r
    return T, M
HZT, HZM = _hz()
HZ_CMP = {"nat": "nat", "rec": "record", "pt": "point"}
def hazel_time():
    if not HZT: return ""
    rows = []
    for n in sorted({k[2] for k in HZT}):
        for c in ("nat", "rec", "pt"):
            i, j, s = HZT.get(("interp", c, n)), HZT.get(("jit", c, n)), HZT.get(("js", c, n))
            if not (i and j and s): continue
            fc = R.cell(HZ_CMP[c], _shape_of(HZ_CMP[c]), n, R.best(HZ_CMP[c], _shape_of(HZ_CMP[c]), n, lambda x: x["repair"])[0]) if n in R.SIZES else None
            fp = fc["plain"] if fc else None
            rows.append([CMPN(HZ_CMP[c]), f"{n:,}", fms(i["sort_ms"]), fms(j["sort_ms"]), fms(s["sort_ms"]), fx(i["sort_ms"] / j["sort_ms"]), fx(j["sort_ms"] / s["sort_ms"]),
                         fms(fp), fms(fc["repair"]) if fc else "–"])
    cap = (f"Report 88's stable merge sort written in Hazel (top down, cut by count), per edit from scratch, ms: the sort's own time (the call with the sort, less the call that only makes the edited input). "
           f"hazeljs interpreting it; hazel-jit's compiled code; plain JavaScript's own Array.prototype.sort (stable) with the same comparator. Then Fumola from this report's sweep at the same size: the plain merge sort and the DCG's fastest repair, compiled. "
           f"One GitHub job (run {HZ_RUN}, hazeljs-examples node/sort88.mjs, AMD EPYC 7763), medians of 5 calls interpreted and 36 to 1,510 otherwise, a different element removed each call; all three ways return the same checksum on every row.")
    return _wrap(cap, ["~comparator", "elements", "hazeljs, interpreted", "hazel-jit", "plain JS", "interpreted ÷ hazel-jit", "hazel-jit ÷ JS", "Fumola, plain", "Fumola, a DCG repair"], rows)
def hazel_mem():
    if not HZM: return ""
    rows = []
    for n in sorted({k[2] for k in HZM}):
        for c in ("nat", "rec", "pt"):
            g = lambda w: HZM.get((w, c, n))
            if not all(g(w) for w in ("js", "jit", "interp")): continue
            mb = lambda w: g(w)["rss_added_kb"] / 1024
            rows.append([CMPN(HZ_CMP[c]), f"{n:,}", f"{g('js')['rss_before_kb'] / 1024:,.0f}", f"{g('jit')['rss_before_kb'] / 1024:,.0f}", f"{mb('js'):,.1f}", f"{mb('jit'):,.1f}", f"{mb('interp'):,.0f}"])
    cap = (f"Peak memory, MB, of a fresh node process per way (process.resourceUsage().maxRSS): after loading and building (JS loads no Hazel; hazel-jit's column includes hazeljs and the compile), and what three sorts added to the peak after that. "
           f"hazel-jit's sorts often stay under the peak its own build reached, so its column is a floor. Same job (run {HZ_RUN}).")
    return _wrap(cap, ["~comparator", "elements", "after loading, JS", "after building, hazel-jit", "sorting added, JS", "sorting added, hazel-jit", "sorting added, interpreted"], rows)
