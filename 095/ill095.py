"""^report(95)'s illustrations (section 2) and its speculation's figures (section 4). Each function returns one <figure>.
The illustrations draw made-up graphs, not measurements; nodes are outlined in var(--ink), a changed or re-run one in
var(--bad), a reused or verified one in var(--good), and every state also carries a word or a glyph."""
import html
E = lambda s: html.escape(str(s), quote=True)
ADA, SAL = "#2563eb", "#c2410c"   # (the CI's figures' colors for the two systems)

def _markers(p):
    out = []
    for nm, col in (("ink", "var(--ink)"), ("bad", "var(--bad)"), ("good", "var(--good)"), ("faint", "var(--muted)")):
        out.append(f'<marker id="{p}-{nm}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                   f'<path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>')
    return "<defs>" + "".join(out) + "</defs>"

def _edge(p, x1, y1, x2, y2, state="ink", dash=False, w=None, label=None, lx=0, ly=0):
    col = {"ink": "var(--ink)", "bad": "var(--bad)", "good": "var(--good)", "faint": "var(--muted)"}[state]
    sw = w or (2.6 if state == "bad" else 1.4)
    op = ' stroke-opacity="0.45"' if state == "faint" else ""
    d = ' stroke-dasharray="6 4"' if dash else ""
    s = f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{col}" stroke-width="{sw}"{op}{d} marker-end="url(#{p}-{state})"/>'
    if label:
        s += f'<text class="small" x="{(x1 + x2) / 2 + lx:.0f}" y="{(y1 + y2) / 2 + ly:.0f}" fill="{col}" font-weight="600">{label}</text>'
    return s

def _node(x, y, label, kind="thunk", state="plain", w=96, h=30, tag=None):
    """kind: thunk (rounded), cell (square), root (the demand). state: plain, bad (changed / re-run), good (reused /
    verified), faint (not visited), lazy (made, not forced)"""
    stroke = {"plain": "var(--ink)", "bad": "var(--bad)", "good": "var(--good)", "faint": "var(--muted)", "lazy": "var(--ink)"}[state]
    fill = {"plain": "var(--paper)", "bad": "color-mix(in srgb, var(--bad) 22%, var(--paper))", "good": "color-mix(in srgb, var(--good) 16%, var(--paper))",
            "faint": "var(--paper)", "lazy": "var(--paper)"}[state]
    if kind == "root":
        fill = "color-mix(in srgb, var(--accent) 20%, var(--paper))" if state == "plain" else fill
        stroke = "var(--accent)" if state == "plain" else stroke
    rx = 15 if kind in ("thunk", "root") else 3
    dash = ' stroke-dasharray="5 4"' if state == "lazy" else ""
    op = ' opacity="0.5"' if state == "faint" else ""
    s = (f'<g{op}><rect x="{x - w / 2:.0f}" y="{y - h / 2:.0f}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"{dash}/>'
         f'<text class="small" x="{x:.0f}" y="{y + 4:.0f}" text-anchor="middle">{E(label)}</text>')
    if tag:
        s += f'<text class="small" x="{x:.0f}" y="{y + h / 2 + 14:.0f}" text-anchor="middle" fill="{stroke}" font-weight="600">{E(tag)}</text>'
    return s + "</g>"

def _fig(num, svg, cap):
    return f'<figure id="figure-{num}">{svg}<figcaption>Figure {num}. {cap}</figcaption></figure>'

# ---------------------------------------------------------------- Figure: adapton-rs's DCG for a small lazy merge sort
def fig_dcg(num):
    """(redrawn 2026-12-13 in Replayground's vocabulary, tools/dcg_style.py: Matthew, "the arrow color and arrow heads
    already are assigned")"""
    import math, os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
    import dcg_style as D
    # (laid out as Replayground lays out mergeSort, fumola.org/#mergesort: the input list a column of cells on the left,
    # the tree of sorts beside it, and the sorted output a run of merge thunks reaching right as far as it was demanded)
    p = "f-dcg"; W, H = 900, 400
    o = [f'<svg class="ill" viewBox="0 0 {W} {H}" role="img" aria-label="A demanded computation graph for a lazy, balanced chunk sort of four chunks, laid out as Replayground lays out merge sort">', D.defs(p)]
    ys = (70, 150, 230, 310)
    CELLS = [(60, y) for y in ys]; LEAF = [(190, y) for y in ys]
    SAB, SCD = (300, 110), (300, 270); ALL = (410, 190)
    OUT1, RS3, RS9, RS15 = (510, 190), (610, 190), (710, 190), (810, 190)
    def e(a, b, kind, r0=13, r1=15, **kw):
        (x1, y1), (x2, y2) = a, b
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy)
        return D.edge(p, x1 + dx / L * r0, y1 + dy / L * r0, x2 - dx / L * r1, y2 - dy / L * r1, kind, **kw)
    # the tree of sorts: each sort put-forces the sorts of its run's halves; the leaves read their chunks
    o.append(e(ALL, SAB, "putForce")); o.append(e(ALL, SCD, "putForce"))
    o.append(e(SAB, LEAF[0], "putForce")); o.append(e(SAB, LEAF[1], "putForce"))
    o.append(e(SCD, LEAF[2], "putForce")); o.append(e(SCD, LEAF[3], "putForce"))
    for lf, c in zip(LEAF, CELLS):
        o.append(e(lf, c, "get", r1=13))
    # the output: the root's first chunk, then the rest of the merge, each rest put by the one before it
    o.append(e(ALL, RS3, "put", curve=-26))
    o.append(e(RS3, RS9, "put")); o.append(e(RS9, RS15, "put"))
    OUTT = (610, 70)
    o.append(e(OUTT, ALL, "force")); o.append(e(OUTT, RS3, "force")); o.append(e(OUTT, RS9, "force"))
    for c, n in zip(CELLS, "abcd"):
        o.append(D.cell(*c, f"chunk {n}"))
    for lf, n in zip(LEAF, "abcd"):
        o.append(D.thunk(*lf, f"chunkSort({n})"))
    o.append(D.thunk(*SAB, "sort(a, b)")); o.append(D.thunk(*SCD, "sort(c, d)"))
    o.append(D.thunk(*ALL, "sort(a..d): chunk 1"))
    o.append(D.thunk(*RS3, "rest @s3")); o.append(D.thunk(*RS9, "rest @s9"))
    o.append(D.thunk(*RS15, "rest @s15", state="lazy", tag="made, not forced"))
    o.append(D.thunk(*OUTT, "out tree", r=12, side=True))
    lx, ly = 470, 262
    o.append(D.legend(p, lx, ly, kinds=("putForce", "force", "put", "get"), step=20))
    o.append(f'<text class="small" x="40" y="{H - 12}">Input on the left, output on the right. The run of rests reaches only as far as the output was demanded: here, chunk 3.</text>')
    o.append("</svg>")
    return _fig(num, "".join(o), "The demanded computation graph of a lazy, balanced chunk sort of four chunks (made up, not measured), laid out as Replayground lays out merge sort "
                "(<a href=\"https://fumola.org/#mergesort\">fumola.org</a>), in its colours and arrowheads: the input’s chunks a column of cells on the left; the tree of sorts beside them, each sort "
                "put-forcing the sorts of its run’s halves (only the root is put by the program itself); and the sorted output a run of merge thunks reaching right, the root making chunk 1 and putting the rest, each rest putting the next.")

# ---------------------------------------------------------------- the mini graph shared by the edit figures
def _mini(p, ox, states, edges, tags=None, cellb="cell b′"):
    """root, two merges, four sorts, four cells, at x offset ox (panel width 430). states: node -> state; edges:
    (from, to) -> state; tags: node -> text under it"""
    tags = tags or {}
    P = {"out": (ox + 215, 60), "mab": (ox + 110, 135), "mcd": (ox + 320, 135),
         "sa": (ox + 55, 215), "sb": (ox + 165, 215), "sc": (ox + 265, 215), "sd": (ox + 375, 215),
         "a": (ox + 55, 290), "b": (ox + 165, 290), "c": (ox + 265, 290), "d": (ox + 375, 290)}
    E_ = [("out", "mab"), ("out", "mcd"), ("mab", "sa"), ("mab", "sb"), ("mcd", "sc"), ("mcd", "sd"), ("sa", "a"), ("sb", "b"), ("sc", "c"), ("sd", "d")]
    o = []
    for f, t in E_:
        (x1, y1), (x2, y2) = P[f], P[t]
        st = edges.get((f, t), "ink")
        y0 = y1 + (33 if tags.get(f) else 15)
        o.append(_edge(p, x1 + (x2 - x1) * 0.22, y0, x2 - (x2 - x1) * 0.12, y2 - 16, st, w=1.1 if len(t) == 1 and st == "ink" else None))
    lab = {"out": "out tree", "mab": "sort(a, b)", "mcd": "sort(c, d)", "sa": "sort(a)", "sb": "sort(b)", "sc": "sort(c)", "sd": "sort(d)",
           "a": "cell a", "b": cellb, "c": "cell c", "d": "cell d"}
    for k, (x, y) in P.items():
        kind = "root" if k == "out" else "cell" if len(k) == 1 else "thunk"
        o.append(_node(x, y, lab[k], kind, states.get(k, "plain"), w=100 if k.startswith("m") or k == "out" else 78, tag=tags.get(k)))
    return "".join(o)

def fig_adapton_edit(num):
    p = "f-ae"; W, H = 900, 420
    o = [f'<svg class="ill" viewBox="0 0 {W} {H}" role="img" aria-label="An edit in adapton-rs: marks pushed up from the cell, then a repair pulled down the marked edges">', _markers(p)]
    o.append('<text class="lbl" x="20" y="22" font-weight="600">(a) put b ← b′: mark up (push, at the edit)</text>')
    o.append('<text class="lbl" x="470" y="22" font-weight="600">(b) force the demand again: repair down (pull)</text>')
    marked = {("sb", "b"): "bad", ("mab", "sb"): "bad", ("out", "mab"): "bad"}
    o.append(_mini(p, 0, {"b": "bad"}, marked, {"b": "changed"}))
    o.append('<text class="small" x="196" y="262" fill="var(--bad)" font-weight="600">①</text><text class="small" x="150" y="182" fill="var(--bad)" font-weight="600">②</text>'
             '<text class="small" x="178" y="102" fill="var(--bad)" font-weight="600">③</text>')
    o.append(_mini(p, 450, {"b": "bad", "sb": "bad", "mab": "bad", "out": "bad", "mcd": "faint", "sc": "faint", "sd": "faint", "c": "faint", "d": "faint", "sa": "faint", "a": "faint"},
                   {("sb", "b"): "bad", ("mab", "sb"): "bad", ("out", "mab"): "bad", ("out", "mcd"): "faint", ("mcd", "sc"): "faint", ("mcd", "sd"): "faint",
                    ("sc", "c"): "faint", ("sd", "d"): "faint", ("mab", "sa"): "faint", ("sa", "a"): "faint"},
                   {"sb": "re-run", "mab": "re-run", "out": None, "mcd": "not entered"}))
    o.append('<text class="small" x="20" y="340">The changed cell’s readers are marked, then their forcers’,</text>'
             '<text class="small" x="20" y="356">up to the demand: about one edge a level. Nothing re-runs yet.</text>'
             '<text class="small" x="20" y="372">The cost is paid now, whatever the next demand asks for.</text>')
    o.append('<text class="small" x="470" y="340">Each thunk walks its edges in order and goes down only the marked</text>'
             '<text class="small" x="470" y="356">ones: sort(b) re-runs, then sort(a, b). If a re-run returns what its</text>'
             '<text class="small" x="470" y="372">forcer saw before, that edge is clean again and the walk stops there.</text>')
    o.append('<text class="small" x="470" y="398">sort(c, d)’s edge was never marked: it is skipped, its subgraph unvisited.</text>')
    o.append("</svg>")
    return _fig(num, "".join(o), "An edit in adapton-rs (made up, not measured): the push marks the paths above the changed cell; the pull repairs only the marked edges.")

def fig_salsa_edit(num):
    p = "f-se"; W, H = 900, 430
    o = [f'<svg class="ill" viewBox="0 0 {W} {H}" role="img" aria-label="An edit in salsa: the revision advances, then the next call verifies every memo it reaches">', _markers(p)]
    o.append('<text class="lbl" x="20" y="22" font-weight="600">(a) set b ← b′: revision 3 → 4 (at the edit)</text>')
    o.append('<text class="lbl" x="470" y="22" font-weight="600">(b) call the demand again: verify down (pull)</text>')
    tags = {k: "R3" for k in ("out", "mab", "mcd", "sa", "sb", "sc", "sd")}
    tags["b"] = "changed at R4"
    o.append(_mini(p, 0, {"b": "bad"}, {}, tags))
    good = "good"
    o.append(_mini(p, 450, {"b": "bad", "sb": "bad", "mab": "bad", "out": "bad", "mcd": good, "sc": good, "sd": good, "sa": good},
                   {("sb", "b"): "bad", ("mab", "sb"): "bad", ("out", "mab"): "bad", ("out", "mcd"): good, ("mcd", "sc"): good, ("mcd", "sd"): good,
                    ("mab", "sa"): good, ("sc", "c"): good, ("sd", "d"): good, ("sa", "a"): good},
                   {"sb": "↻ re-run", "mab": "↻ re-run", "mcd": "✓ verified", "sa": "✓", "sc": "✓", "sd": "✓"}))
    o.append('<text class="small" x="20" y="342">Every memo keeps the revision it was verified at</text>'
             '<text class="small" x="20" y="358">(R3, here) and the one its value last changed at.</text>'
             '<text class="small" x="20" y="374">The setter stamps cell b with R4 and touches nothing else:</text>'
             '<text class="small" x="20" y="390">the edit costs a counter.</text>')
    o.append('<text class="small" x="470" y="342">A memo verified before R4 checks its dependencies in order. Unchanged</text>'
             '<text class="small" x="470" y="358">ones are verified at R4 (green, ✓) without running; sort(b) read a</text>'
             '<text class="small" x="470" y="374">changed cell and re-runs (↻), then sort(a, b). If a re-run’s value is</text>'
             '<text class="small" x="470" y="390">equal, it keeps its old changed-at revision (backdating) and its readers</text>'
             '<text class="small" x="470" y="406">stay green. Every memo the demand reaches is visited: seven here, not three.</text>')
    o.append("</svg>")
    return _fig(num, "".join(o), "The same edit in salsa (made up, not measured): nothing happens at the edit; the next call verifies every memo it reaches and re-runs only those whose inputs changed.")

# ---------------------------------------------------------------- where the work goes
def fig_work(num):
    W, H = 900, 290
    o = [f'<svg class="ill" viewBox="0 0 {W} {H}" role="img" aria-label="Where each system spends its work after an edit, for a small and a whole demand">']
    cols = [(210, "at the edit"), (430, "then a demand for the first chunk"), (660, "or for the whole output")]
    for x, t in cols:
        o.append(f'<text class="lbl" x="{x}" y="30" font-weight="600">{t}</text>')
    rows = [(80, "adapton-rs", ADA, [(70, "mark the paths above it"), (40, "repair the marked path"), (70, "repair the marked edges")]),
            (190, "salsa", SAL, [(6, "advance the revision"), (34, "verify the first chunk’s memos"), (200, "verify every memo reached")])]
    for y, name, col, bars in rows:
        o.append(f'<text class="lbl" x="20" y="{y + 18}" font-weight="600" fill="{col}">{name}</text>')
        for (x, _), (w, lab) in zip(cols, bars):
            o.append(f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="4" fill="color-mix(in srgb, {col} 30%, var(--paper))" stroke="{col}" stroke-width="1.6"/>')
            o.append(f'<text class="small" x="{x}" y="{y + 46}">{lab}</text>')
    o.append('<text class="small" x="20" y="268">Bar lengths are schematic: salsa pays nothing at the edit and, at the demand, visits in proportion to what is demanded;</text>'
             '<text class="small" x="20" y="284">adapton-rs pays at the edit in proportion to what observed the change, and at the demand in proportion to what was marked.</text>')
    o.append("</svg>")
    return _fig(num, "".join(o), "Where each design should spend its work after one edit (an illustration of the designs, not a measurement; section 3.4 measures it, section 4 questions it).")

# ---------------------------------------------------------------- names against keys
def fig_names(num):
    p = "f-nk"; W, H = 900, 400
    o = [f'<svg class="ill" viewBox="0 0 {W} {H}" role="img" aria-label="Names against keys: what one edit does to the rests of a merge">', _markers(p)]
    xs = [60 + i * 140 for i in range(6)]; ed = 3
    def row(y, title, col, nexts, states, tags):
        o.append(f'<text class="lbl" x="20" y="{y - 34}" font-weight="600" fill="{col}">{title}</text>')
        for i, x in enumerate(xs):
            st = states[i]
            stroke = {"bad": "var(--bad)", "good": "var(--good)"}[st]
            fill = {"bad": "color-mix(in srgb, var(--bad) 20%, var(--paper))", "good": "color-mix(in srgb, var(--good) 14%, var(--paper))"}[st]
            o.append(f'<rect x="{x}" y="{y}" width="64" height="34" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
                     f'<text class="small" x="{x + 32}" y="{y + 21}" text-anchor="middle">chunk {i + 1}</text>')
            if i < len(xs) - 1:
                o.append(f'<rect x="{x + 64}" y="{y}" width="52" height="34" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
                         f'<text class="small" x="{x + 90}" y="{y + 21}" text-anchor="middle">{nexts[i]}</text>')
                o.append(_edge(p, x + 116, y + 17, x + 138, y + 17, w=1.4))
            o.append(f'<text class="small" x="{x + 32}" y="{y + 52}" text-anchor="middle" fill="{stroke}" font-weight="600">{tags[i]}</text>')
    row(80, "adapton-rs: each cell’s rest is a thunk named by the symbol that starts the next chunk", ADA,
        ["@s7", "@s12", "@s18", "@s23", "@s30"], ["good"] * ed + ["bad"] + ["good"] * 2, ["same", "same", "same", "re-run", "same", "same"])
    o.append(f'<text class="small" x="{xs[ed] - 40}" y="{80 - 12}" fill="var(--bad)" font-weight="600">edit here ↓</text>')
    row(250, "salsa port: each cell’s rest is an interned key, made of the two input streams’ current cells", SAL,
        ["k₂", "k₃", "k₄", "k₅", "k₆"], ["bad"] * (ed + 1) + ["good"] * 2, ["new key", "new key", "new key", "re-run", "same", "same"])
    o.append(f'<text class="small" x="{xs[ed] - 40}" y="{250 - 12}" fill="var(--bad)" font-weight="600">edit here ↓</text>')
    o.append('<text class="small" x="20" y="168">A cell before the edit holds the same name, so it equals its old self: the walk from the front stops at early cutoff.</text>')
    o.append('<text class="small" x="20" y="338">k₄ holds the edited input cell, so it is a new key; chunk 3’s cell holds k₄, so it is a new value, and the key that holds it, k₃,</text>'
             '<text class="small" x="20" y="354">is new too; and so on to the front, at every level of the merge. A new key is a new memo, run from scratch when something calls it:</text>'
             '<text class="small" x="20" y="370">the old problem of hashing a linked list, where a change to one cell makes every cell before it new.</text>')
    o.append("</svg>")
    return _fig(num, "".join(o), "Names against keys: what one edit does to the rests of one merge (made up, not measured; section 4.2’s speculation). In the salsa port, a demand for the whole output meets new keys all the way to the edit; for the first chunk, only the front’s.")

# ---------------------------------------------------------------- data figures for section 4
def _plot(num, aria, series, xlab, ylab, xs_ticks, cap, xfmt=str, ymax=None, W=900, H=380):
    """series: [(label, color, dashed, [(x, y)])]; a line plot with hover dots (svg.viz, the series' bubble)"""
    L, R, T, B = 70, 160, 30, 50
    allx = [x for s in series for x, _ in s[3]]; ally = [y for s in series for _, y in s[3]]
    x0, x1 = min(allx), max(allx); y1 = ymax or max(ally) * 1.1
    X = lambda x: L + (x - x0) / (x1 - x0) * (W - L - R)
    Y = lambda y: H - B - y / y1 * (H - T - B)
    o = [f'<svg class="viz" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{E(aria)}">']
    step = 1 if y1 <= 8 else 2 if y1 <= 16 else 5 if y1 <= 45 else 10
    v = 0
    while v <= y1:
        o.append(f'<line x1="{L}" y1="{Y(v):.1f}" x2="{W - R}" y2="{Y(v):.1f}" stroke="var(--line)"/><text class="small" x="{L - 8}" y="{Y(v) + 4:.1f}" text-anchor="end">{v:g}</text>')
        v += step
    for t in xs_ticks:
        o.append(f'<text class="small" x="{X(t):.1f}" y="{H - B + 18}" text-anchor="middle">{xfmt(t)}</text>')
    o.append(f'<text class="small" x="{(L + W - R) / 2:.0f}" y="{H - 10}" text-anchor="middle">{E(xlab)}</text>'
             f'<text class="small" transform="translate(18 {(T + H - B) / 2:.0f}) rotate(-90)" text-anchor="middle">{E(ylab)}</text>')
    ends = sorted(((Y(pts[-1][1]), i) for i, (_, _, _, pts) in enumerate(series)))
    ly_ = {}; last = -1e9
    for y, i in ends:
        y = max(y, last + 14); ly_[i] = y; last = y
    for si, (lab, col, dashed, pts) in enumerate(series):
        d = " ".join(f"{'M' if i == 0 else 'L'}{X(x):.1f},{Y(y):.1f}" for i, (x, y) in enumerate(pts))
        if len(pts) > 1:
            o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2"' + (' stroke-dasharray="6 4"' if dashed else "") + "/>")
        for x, y in pts:
            o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="4" fill="{col}" stroke="var(--paper)" stroke-width="2" data-s="{E(lab)}" data-xl="{E(xlab)}" data-x="{E(xfmt(x))}" data-yl="{E(ylab)}" data-y="{y:.2f} ms"/>')
        lx, ly = pts[-1]
        o.append(f'<text class="small" x="{X(lx) + 10:.1f}" y="{ly_[si] + 4:.1f}" fill="var(--ink)">{E(lab)}</text>')
    o.append("</svg>")
    return f'<figure id="figure-{num}">{"".join(o)}<figcaption>Figure {num}. {cap}</figcaption></figure>'

def fig_k(num, data, run):
    """data: {(sys, n): [(K, ms)]}: the whole output's repair against K"""
    ser = []
    for s, col in (("adapton", ADA), ("salsa", SAL)):
        for n in sorted({n for (_, n) in data}):
            ser.append((f"{'adapton-rs' if s == 'adapton' else 'salsa'}, {n // 1000}k", col, n != max(n_ for (_, n_) in data), data[(s, n)]))
    ks = sorted({k for v in data.values() for k, _ in v})
    return _plot(num, "Whole-output repair against K, both systems, both sizes", ser, "K (a chunk holds about 2^K elements)", "repair, whole output (ms)", ks,
                 f"A repair with the whole output demanded, against the chunk level K: the median over kept removals and rounds, each system at both sizes (dashed: 50,000; solid: 100,000). The CI’s K sweep ({run}); hover a point for its numbers.",
                 xfmt=lambda k: f"K = {k}")

def fig_spread(num, data, k, n, run):
    """data: {sys: [ms per removal]}: one round's repairs, removal by removal"""
    ser = [("adapton-rs" if s == "adapton" else "salsa", ADA if s == "adapton" else SAL, False, [(i + 1, v) for i, v in enumerate(data[s])]) for s in ("adapton", "salsa")]
    return _plot(num, "Whole-output repair, removal by removal", ser, "removal (in the order made)", "repair, whole output (ms)", [1, 5, 10, 15, 20, 25, 30],
                 f"Each of round 1’s 30 kept removals, repaired with the whole output demanded, K = {k}, {n:,} elements: salsa’s repairs swing with the removal, adapton-rs’s stay in a band. The CI’s K sweep ({run}); hover a point for its numbers.")
