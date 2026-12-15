"""^report(96)'s illustrations and plots. The illustrations draw made-up amounts, not measurements; the plots draw the
CI's numbers, every point with its hover data (svg.viz circles: data-s, data-xl, data-x, data-yl, data-y)."""
import html, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "095"))
import ill095
from ill095 import _markers, _edge, _node, _fig
E = lambda s: html.escape(str(s), quote=True)

# the builds' colours; every series also carries a direct label, and the OCaml variants a dash pattern
COL = {"rust": "#c2410c", "ocaml": "#2563eb", "ocaml-s4M": "#0891b2", "flambda": "#7c3aed"}
DASH = {"rust": "", "ocaml": "", "ocaml-s4M": "7 4", "flambda": "2 4"}

def fig_dcg(num):
    """report 95's DCG of a lazy merge sort, which both ports build, node for node"""
    f = ill095.fig_dcg(num)
    i = f.index("<figcaption>")
    return f[:i] + (f"<figcaption>Figure {num}. The demanded computation graph of a lazy, balanced chunk sort of four chunks, as both ports build it (made up, not measured; "
                    "drawn for report 95), laid out as Replayground lays out merge sort and in its colours and arrowheads: the input’s chunks on the left, the tree of sorts beside them, "
                    "the sorted output a run of merge thunks reaching right. adapton-rs and adapton-ml make the same nodes under the same names, and the same edges in the same order.</figcaption></figure>")

def fig_edit(num):
    f = ill095.fig_adapton_edit(num)
    i = f.index("<figcaption>")
    return f[:i] + (f"<figcaption>Figure {num}. An edit, in both ports (made up, not measured; drawn for report 95): the push marks the paths above the changed cell; "
                    "the pull repairs only the marked edges.</figcaption></figure>")

# ---------------------------------------------------------------- Figure: one new edge, in each port's persistent maps
def fig_paths(num, pre=""):
    """what recording one edge writes, in im-rc's hash array mapped trie (adapton-rs) and in OCaml's balanced tree
    (adapton-ml): the path from the root to the entry is copied, the rest shared"""
    p = "f-paths"; W, H = 900, 470
    o = [f'<svg class="ill" viewBox="0 0 {W} {H}" role="img" aria-label="Recording one edge: the path copied in a hash trie and in a balanced tree">', _markers(p)]
    o.append(f'<text class="lbl" x="20" y="24" font-weight="600" fill="{COL["rust"]}">(a) adapton-rs: im-rc’s hash trie, 32 ways at each node</text>')
    o.append(f'<text class="lbl" x="470" y="24" font-weight="600" fill="{COL["ocaml"]}">(b) adapton-ml: OCaml’s Map, a balanced binary tree</text>')

    def box(x, y, w, h, state, label=None):
        stroke = "var(--bad)" if state == "new" else "var(--ink)"
        fill = "color-mix(in srgb, var(--bad) 22%, var(--paper))" if state == "new" else "var(--paper)"
        s = f'<rect x="{x:.0f}" y="{y:.0f}" width="{w}" height="{h}" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
        if label:
            s += f'<text class="small" x="{x + w / 2:.0f}" y="{y + h / 2 + 4:.0f}" text-anchor="middle">{E(label)}</text>'
        return s
    # (a) the trie: 4 levels, each a 32-slot node drawn as a strip of slots; the path's node at each level copied
    ys = [60, 130, 200, 270]
    for lv, y in enumerate(ys):
        # one old node beside the copied one, to show sharing
        o.append(box(40, y, 160, 34, "new"))
        for s in range(1, 8):
            o.append(f'<line x1="{40 + s * 20}" y1="{y}" x2="{40 + s * 20}" y2="{y + 34}" stroke="var(--bad)" stroke-width="1"/>')
        o.append(f'<text class="small" x="210" y="{y + 22}" fill="var(--bad)" font-weight="600">copied: 32 slots</text>')
        if lv < 3:
            o.append(box(330, y, 100, 34, "old", "shared"))
            o.append(_edge(p, 100 + lv * 8, y + 34, 100 + lv * 8, ys[lv + 1], "bad"))
            o.append(_edge(p, 170, y + 34, 360, ys[lv + 1], "faint"))
    o.append(box(40, 340, 160, 34, "new", "the entry"))
    o.append(_edge(p, 124, 304, 124, 340, "bad"))
    o.append('<text class="small" x="20" y="404">Each level takes 5 bits of the name’s hash: 100,000 nodes need about 4 levels.</text>'
             '<text class="small" x="20" y="420">A write copies the 4 nodes on the path, wide but few, and frees what it replaced</text>'
             '<text class="small" x="20" y="436">at once (a reference count reaching zero). A read follows 4 pointers and</text>'
             '<text class="small" x="20" y="452">compares the name once, at the entry.</text>')
    # (b) the balanced tree: about 17 levels for 100,000; draw 6 then an ellipsis, each a small node copied
    cx = 560; y0 = 52; dy = 44
    xs = [cx, cx + 70, cx + 20, cx + 90, cx + 50, cx + 110]
    for i, x in enumerate(xs):
        y = y0 + i * dy
        o.append(box(x - 30, y, 60, 28, "new", f"k{i + 1}"))
        side = 1 if i % 2 == 0 else -1
        o.append(box(x - 30 - side * 110, y + dy, 60, 28, "old", "shared"))
        o.append(_edge(p, x - side * 18, y + 28, x - side * 92, y + dy, "faint"))
        if i < len(xs) - 1:
            o.append(_edge(p, x + side * 10, y + 28, xs[i + 1], y + dy, "bad"))
    o.append(f'<text class="small" x="{cx + 150}" y="{y0 + 5 * dy + 52}" fill="var(--bad)" font-weight="600">⋮ about 17 levels</text>')
    o.append(f'<text class="small" x="{cx + 60}" y="{y0 + 14}" fill="var(--bad)" font-weight="600">copied: 5 words each</text>')
    o.append('<text class="small" x="470" y="404">A write copies every node on the path: about 17 small blocks for</text>'
             '<text class="small" x="470" y="420">100,000 nodes, each a new allocation for the garbage collector.</text>'
             '<text class="small" x="470" y="436">A read compares the name at every level (the hash first, so</text>'
             '<text class="small" x="470" y="452">almost always one integer compare), about 17 compares in all.</text>')
    o.append("</svg>")
    return _fig(num, "".join(o), pre + "What recording one edge wrote in each port’s persistent maps (made up, not measured: 100,000 nodes, as in the sort at 100,000 elements and K = 12). "
                "Both maps copied the path from the root to what changed and shared the rest, which is what made <code>scratch</code> free. adapton-rs’s trie copied a few wide nodes; "
                "adapton-ml’s tree copied many small ones. A new edge wrote three such maps (the edges, the target’s readers, and the engine’s record of both).")

# ---------------------------------------------------------------- Figure: the graph by pointer and by index (2026-12-15)
def fig_slots(num, old="?"):
    """how both engines keep the graph since Adapton/adapton-ml#4 and Adapton/adapton-rs#6: one table from names to
    slots, a slot holding its node and its readers, each edge naming its target's slot: by pointer in OCaml, by index
    into an arena in Rust"""
    p = "f-slots"; W, H = 900, 400
    o = [f'<svg class="ill" viewBox="0 0 {W} {H}" role="img" aria-label="One name, one slot: the graph by pointer in adapton-ml and by index in adapton-rs">', _markers(p)]
    o.append(f'<text class="lbl" x="20" y="24" font-weight="600" fill="{COL["ocaml"]}">(a) adapton-ml: objects that point at one another</text>')
    o.append(f'<text class="lbl" x="470" y="24" font-weight="600" fill="{COL["rust"]}">(b) adapton-rs: two arenas, and indexes into them</text>')
    def box(x, y, w, h, label, hot=False, sub=None):
        stroke = "var(--accent)" if hot else "var(--ink)"
        fill = "color-mix(in srgb, var(--accent) 16%, var(--paper))" if hot else "var(--paper)"
        t = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
        t += f'<text class="small" x="{x + w / 2:.0f}" y="{y + (h / 2 + 4 if not sub else 17):.0f}" text-anchor="middle" font-weight="600">{E(label)}</text>'
        if sub:
            for i, l in enumerate(sub):
                t += f'<text class="small" x="{x + w / 2:.0f}" y="{y + 33 + i * 15}" text-anchor="middle">{E(l)}</text>'
        return t
    # (a) OCaml: the name table, a slot, its thunk and trace, an edge, the target's slot
    o.append('<text class="small" x="20" y="52">the name table</text>')
    for i in range(6):
        hot = i == 2
        o.append(box(20, 60 + i * 24, 44, 24, "hash" if hot else "", hot)); o.append(box(64, 60 + i * 24, 44, 24, "slot" if hot else "", hot))
    o.append(box(160, 60, 130, 82, "slot of “sort ab”", True, ["node: the thunk", "readers: edges", "that read it"]))
    o.append(_edge(p, 108, 120, 158, 104, "ink"))
    o.append(box(160, 180, 130, 82, "thunk", False, ["body, result", "trace: an array", "of its edges"]))
    o.append(_edge(p, 225, 142, 225, 178, "ink"))
    o.append(box(330, 180, 110, 82, "edge", False, ["8 words", "target: a slot", "(a pointer)"]))
    o.append(_edge(p, 290, 221, 328, 221, "ink"))
    o.append(box(330, 60, 110, 82, "slot of “leaf a”", False, ["node: the thunk", "readers: [this", "edge, …]"]))
    o.append(_edge(p, 385, 180, 385, 144, "ink"))
    o.append('<text class="small" x="20" y="300">A name is hashed and found once, by open addressing, in</text>'
             '<text class="small" x="20" y="316">one table. Its slot holds the node and the edges that read</text>'
             '<text class="small" x="20" y="332">it. Recording an edge writes the edge and one entry of its</text>'
             '<text class="small" x="20" y="348">target’s reader list, in place. A thunk that runs again takes</text>'
             '<text class="small" x="20" y="364">up its old edges where it reads the same names in the same</text>'
             '<text class="small" x="20" y="380">order. Memory no longer reachable goes to the collector.</text>')
    # (b) Rust: the same shapes, in arenas, by index
    o.append('<text class="small" x="470" y="52">the slots’ arena</text>')
    for i in range(8):
        hot = i in (2, 5)
        o.append(box(470 + i * 50, 60, 50, 34, f"slot {i}" if hot else str(i), hot))
    o.append('<text class="small" x="470" y="150">the edges’ arena</text>')
    for i in range(8):
        hot = i == 3
        o.append(box(470 + i * 50, 158, 50, 34, f"edge {i}" if hot else str(i), hot))
    o.append(_edge(p, 620, 158, 594, 96, "ink", label="source: 2", lx=-74, ly=6))
    o.append(_edge(p, 660, 158, 742, 96, "ink", label="target: 5", lx=14, ly=6))
    o.append(box(470, 222, 190, 40, "slot 2’s trace: [edge 3, …]"))
    o.append(box(680, 222, 190, 40, "slot 5’s readers: [edge 3, …]"))
    o.append('<text class="small" x="470" y="300">The same slots and edges, kept in two arenas and named by</text>'
             '<text class="small" x="470" y="316">their indexes. An edge is 48 bytes and holds its source’s and</text>'
             '<text class="small" x="470" y="332">target’s slots; an edge reference carries a generation, so a</text>'
             '<text class="small" x="470" y="348">removed edge’s place can be used again. Nothing is a pointer,</text>'
             '<text class="small" x="470" y="364">so a copy of the engine (what scratch runs on) needs no</text>'
             '<text class="small" x="470" y="380">pointer fixed.</text>')
    o.append("</svg>")
    return _fig(num, "".join(o), "One name, one slot: how both ports keep the graph since Adapton/adapton-ml#4 and Adapton/adapton-rs#6 (made up, not measured; drawn from the two READMEs). "
                "A name is looked up once to find its slot; the slot holds the node and its readers; an edge names its target’s slot, by pointer in OCaml (a) and by index in Rust (b); "
                "a thunk’s trace is an array of its edges. The engine’s state is changed in place. Before, both kept the graph in persistent maps and copied a path of them for every edge (Figure " + str(old) + ", in appendix B).")

# ---------------------------------------------------------------- plots
def _ticks_log(lo, hi):
    out = []
    e = math.floor(math.log10(lo))
    while 10 ** e <= hi * 1.0001:
        for m in (1, 2, 5):
            v = m * 10 ** e
            if lo / 1.0001 <= v <= hi * 1.0001: out.append(v)
        e += 1
    return out

def fmt_ms(v):
    return f"{v:,.0f} ms" if v >= 100 else f"{v:.1f} ms" if v >= 1 else f"{v * 1000:.0f} µs"

def plot(num, aria, series, xlab, ylab, cap, xlog=False, ylog=False, xticks=None, xfmt=str, yfmt=fmt_ms, ymin=None, ymax=None, W=900, H=400, legend_right=170):
    """series: [(label, colour, dash, [(x, y)])]. A line plot, log axes optional, end labels kept apart, every point
    a hover circle."""
    L, R, T, B = 74, legend_right, 24, 54
    # (a point may carry a third element, a note the hover bubble shows on a line of its own)
    NOTES = {(si, i): p[2] for si, (_, _, _, pts) in enumerate(series) for i, p in enumerate(pts) if len(p) > 2 and p[2]}
    series = [(lab, col, dash, [(p[0], p[1]) for p in pts]) for lab, col, dash, pts in series]
    allx = [x for s in series for x, _ in s[3]]; ally = [y for s in series for _, y in s[3] if y is not None]
    x0, x1 = min(allx), max(allx)
    if ylog:
        y0 = ymin or min(ally) / 1.3; y1 = ymax or max(ally) * 1.3
    else:
        y0 = ymin if ymin is not None else 0; y1 = ymax or max(ally) * 1.1
    fx = (lambda v: math.log10(v)) if xlog else (lambda v: v)
    fy = (lambda v: math.log10(v)) if ylog else (lambda v: v)
    X = lambda x: L + (fx(x) - fx(x0)) / ((fx(x1) - fx(x0)) or 1) * (W - L - R)
    Y = lambda y: H - B - (fy(y) - fy(y0)) / ((fy(y1) - fy(y0)) or 1) * (H - T - B)
    o = [f'<svg class="viz" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{E(aria)}">']
    if ylog:
        yt = _ticks_log(y0, y1)
    else:
        span = y1 - y0; raw = span / 6; mag = 10 ** math.floor(math.log10(raw)); step = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw))
        yt = []; v = math.ceil(y0 / step) * step
        while v <= y1 + 1e-9: yt.append(round(v, 10)); v += step
    for v in yt:
        o.append(f'<line x1="{L}" y1="{Y(v):.1f}" x2="{W - R}" y2="{Y(v):.1f}" stroke="var(--line)"/><text class="small" x="{L - 8}" y="{Y(v) + 4:.1f}" text-anchor="end">{E(yfmt(v))}</text>')
    for t in (xticks or sorted(set(allx))):
        o.append(f'<line x1="{X(t):.1f}" y1="{H - B}" x2="{X(t):.1f}" y2="{H - B + 5}" stroke="var(--muted)"/><text class="small" x="{X(t):.1f}" y="{H - B + 19}" text-anchor="middle">{E(xfmt(t))}</text>')
    o.append(f'<text class="small" x="{(L + W - R) / 2:.0f}" y="{H - 12}" text-anchor="middle">{E(xlab)}</text>'
             f'<text class="small" transform="translate(16 {(T + H - B) / 2:.0f}) rotate(-90)" text-anchor="middle">{E(ylab)}</text>')
    ends = sorted(((Y(pts[-1][1]), i) for i, (_, _, _, pts) in enumerate(series) if pts))
    ly = {}; last = -1e9
    for y, i in ends:
        y = max(y, last + 14); ly[i] = y; last = y
    for si, (lab, col, dash, pts) in enumerate(series):
        if not pts: continue
        d = " ".join(f"{'M' if i == 0 else 'L'}{X(x):.1f},{Y(y):.1f}" for i, (x, y) in enumerate(pts))
        if len(pts) > 1:
            o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
        for pi, (x, y) in enumerate(pts):
            note = NOTES.get((si, pi))
            o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="4" fill="{col}" stroke="var(--paper)" stroke-width="2" data-s="{E(lab)}" data-xl="{E(xlab)}" data-x="{E(xfmt(x))}" data-yl="{E(ylab)}" data-y="{E(yfmt(y))}"' + (f' data-n="{E(note)}"' if note else "") + '/>')
        o.append(f'<text class="small" x="{X(pts[-1][0]) + 10:.1f}" y="{ly[si] + 4:.1f}" fill="var(--ink)">{E(lab)}</text>')
    o.append("</svg>")
    return f'<figure id="figure-{num}">{"".join(o)}<figcaption>Figure {num}. {cap}</figcaption></figure>'

def bars(num, aria, groups, ylab, cap, yfmt=lambda v: f"{v:.2f}", ref=None, W=900, H=380):
    """groups: [(group label, [(series label, colour, value)])]: grouped vertical bars, each labelled with its value
    and hoverable; ref: a horizontal reference line (value, label)"""
    L, R, T, B = 74, 20, 30, 70
    vals = [v for _, g in groups for _, _, v in g] + ([ref[0]] if ref else [])
    y1 = max(vals) * 1.18
    Y = lambda y: H - B - y / y1 * (H - T - B)
    o = [f'<svg class="viz" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{E(aria)}">']
    raw = y1 / 5; mag = 10 ** math.floor(math.log10(raw)); step = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)); v = 0
    while v <= y1:
        o.append(f'<line x1="{L}" y1="{Y(v):.1f}" x2="{W - R}" y2="{Y(v):.1f}" stroke="var(--line)"/><text class="small" x="{L - 8}" y="{Y(v) + 4:.1f}" text-anchor="end">{E(yfmt(v))}</text>')
        v += step
    gw = (W - L - R) / len(groups)
    for gi, (glab, g) in enumerate(groups):
        bw = min(46, (gw - 24) / len(g))
        gx = L + gi * gw + (gw - bw * len(g)) / 2
        for si, (slab, col, val) in enumerate(g):
            x = gx + si * bw
            o.append(f'<rect x="{x + 2:.1f}" y="{Y(val):.1f}" width="{bw - 4:.1f}" height="{Y(0) - Y(val):.1f}" rx="3" fill="{col}" data-s="{E(slab)}" data-xl="case" data-x="{E(glab)}" data-yl="{E(ylab)}" data-y="{E(yfmt(val))}"/>'
                     f'<circle cx="{x + bw / 2:.1f}" cy="{Y(val):.1f}" r="0.1" fill="none" data-s="{E(slab)}" data-xl="case" data-x="{E(glab)}" data-yl="{E(ylab)}" data-y="{E(yfmt(val))}"/>'
                     f'<text class="small" x="{x + bw / 2:.1f}" y="{Y(val) - 5:.1f}" text-anchor="middle">{E(yfmt(val))}</text>')
        o.append(f'<text class="small" x="{L + gi * gw + gw / 2:.1f}" y="{H - B + 18}" text-anchor="middle" font-weight="600">{E(glab)}</text>')
    if ref:
        o.append(f'<line x1="{L}" y1="{Y(ref[0]):.1f}" x2="{W - R}" y2="{Y(ref[0]):.1f}" stroke="var(--ink)" stroke-dasharray="5 4"/>'
                 f'<text class="small" x="{W - R - 4}" y="{Y(ref[0]) - 6:.1f}" text-anchor="end">{E(ref[1])}</text>')
    # legend
    seen = []
    for _, g in groups:
        for slab, col, _ in g:
            if slab not in [s for s, _ in seen]: seen.append((slab, col))
    lx = L
    for slab, col in seen:
        o.append(f'<rect x="{lx}" y="{H - 30}" width="12" height="12" rx="2" fill="{col}"/><text class="small" x="{lx + 18}" y="{H - 20}">{E(slab)}</text>')
        lx += 30 + 7.2 * len(slab)
    o.append(f'<text class="small" transform="translate(16 {(T + H - B) / 2:.0f}) rotate(-90)" text-anchor="middle">{E(ylab)}</text>')
    o.append("</svg>")
    return f'<figure id="figure-{num}">{"".join(o)}<figcaption>Figure {num}. {cap}</figcaption></figure>'

def hbars(num, aria, panels, cap, W=900):
    """panels: [(title, colour, [(label, percent)])]: one horizontal bar chart per panel, side by side"""
    rows = max(len(r) for _, _, r in panels)
    H = 60 + rows * 24
    pw = W / len(panels)
    o = [f'<svg class="viz" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{E(aria)}">']
    for pi, (title, col, rs) in enumerate(panels):
        x0 = pi * pw + 10
        o.append(f'<text class="lbl" x="{x0}" y="22" font-weight="600" fill="{col}">{E(title)}</text>')
        top = max([v for _, v in rs] + [1])
        for i, (lab, v) in enumerate(rs):
            y = 40 + i * 24
            bw = v / top * (pw * 0.34)
            o.append(f'<rect x="{x0}" y="{y}" width="{bw:.1f}" height="16" rx="2" fill="{col}" data-s="{E(title)}" data-xl="function" data-x="{E(lab)}" data-yl="share of samples" data-y="{v:.1f}%"/>'
                     f'<circle cx="{x0 + bw:.1f}" cy="{y + 8}" r="0.1" fill="none" data-s="{E(title)}" data-xl="function" data-x="{E(lab)}" data-yl="share of samples" data-y="{v:.1f}%"/>'
                     f'<text class="small" x="{x0 + bw + 6:.1f}" y="{y + 12}">{v:.1f}%  {E(lab)}</text>')
    o.append("</svg>")
    return f'<figure id="figure-{num}">{"".join(o)}<figcaption>Figure {num}. {cap}</figcaption></figure>'
