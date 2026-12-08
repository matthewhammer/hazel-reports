#!/usr/bin/env python3
"""^report(85): sequences for Hazel and hazel-jit after Fumola's level trees (^ticket(990)). Matthew, 2026-12-07: "I'm thinking about
a way to offer sequences in Hazel (and Hazel JIT) that work at large scale, support efficient random access of elements, and
splits/merges, all in sublinear time. I'm also wondering where we got stuck in Fumola, and what those limitations (or temp challenges)
mean for using level trees for Hazel." Then: "please write a report with these questions and some answers, and more digging we can
do. WIP report". Writes 085/index.html, data/meta.json, img/thumb.svg."""
import html, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)

# ---- Figure 1: a level tree over the gaps, cut at a threshold: the gaps at or above it are the tree's nodes, the runs below it arrays
LV = [0, 1, 0, 3, 0, 0, 2, 1, 0, 4, 1, 0, 0, 2, 0, 1, 3, 0, 1, 0, 0, 2, 0]   # (made-up levels, one per gap between 24 elements)
K = 2
def fig1():
    n = len(LV) + 1; x0, w = 40, 34; base = 250; out = []
    for i in range(n):
        out.append(f'<rect x="{x0 + i * w}" y="{base}" width="{w - 6}" height="22" rx="3" fill="var(--paper)" stroke="var(--line)"/><text class="small" x="{x0 + i * w + (w - 6) / 2}" y="{base + 15}" text-anchor="middle">{i}</text>')
    for g, lv in enumerate(LV):
        x = x0 + (g + 1) * w - 3; hgt = 18 + lv * 34; hi = lv >= K
        out.append(f'<line x1="{x}" y1="{base - 4}" x2="{x}" y2="{base - 4 - hgt}" stroke="{"var(--accent)" if hi else "var(--muted)"}" stroke-width="{3 if hi else 1.5}"/>'
                   f'<text class="small" x="{x}" y="{base - 10 - hgt}" text-anchor="middle">{lv}</text>')
    ty = base - 4 - (18 + K * 34) + 17
    out.append(f'<line x1="{x0 - 10}" y1="{ty}" x2="{x0 + n * w}" y2="{ty}" stroke="var(--warn)" stroke-dasharray="5 4"/><text class="small" x="{x0 + n * w + 4}" y="{ty + 4}">threshold k = {K}</text>')
    # chunks: runs between gaps at or above K
    cuts = [0] + [g + 1 for g, lv in enumerate(LV) if lv >= K] + [n]
    for a, b in zip(cuts, cuts[1:]):
        out.append(f'<path d="M{x0 + a * w} {base + 30} v8 h{(b - a) * w - 6} v-8" fill="none" stroke="var(--good)" stroke-width="2"/>'
                   f'<text class="small" x="{x0 + (a + b) * w / 2 - 3}" y="{base + 54}" text-anchor="middle">array of {b - a}</text>')
    return (f'<svg class="fig" viewBox="0 0 {x0 + n * w + 120} 320" role="img" aria-label="A level tree cut at a threshold: gaps at or above it are the tree, runs below it are arrays">'
            f'<text class="small" x="8" y="16">24 elements; each gap between two carries a level (made up here); the gaps at level {K} or more (blue) are the tree’s nodes, each run between them one array (green)</text>'
            + "".join(out) + "</svg>")
FIG1 = fig1()

# ---- Figure 2: splitting for mergeSort: at the middle index, an insertion moves every cut to its right; at the highest gap in the middle third, only cuts near it
def fig2():
    w = 22; x0 = 150; out = []; n = 24
    lv = LV + [1]
    def row(y, label, cuts, n, ins=None):
        r = [f'<text class="small" x="8" y="{y + 14}">{E(label)}</text>']
        for i in range(n):
            fill = "color-mix(in srgb, var(--warn) 40%, var(--paper))" if ins is not None and i == ins else "var(--paper)"
            lab = i if ins is None or i < ins else ("+" if i == ins else i - 1)
            r.append(f'<rect x="{x0 + i * w}" y="{y}" width="{w - 3}" height="20" rx="2" fill="{fill}" stroke="var(--line)"/><text class="small" x="{x0 + i * w + (w - 3) / 2}" y="{y + 14}" text-anchor="middle" font-size="9">{lab}</text>')
        for c in cuts: r.append(f'<line x1="{x0 + c * w - 2}" y1="{y - 6}" x2="{x0 + c * w - 2}" y2="{y + 26}" stroke="var(--accent)" stroke-width="3"/>')
        return "".join(r)
    med = lambda a, b: (a + b) // 2
    def medcuts(a, b, d=0):
        if b - a < 4 or d > 2: return []
        m = med(a, b); return [m] + medcuts(a, m, d + 1) + medcuts(m, b, d + 1)
    def lvcut(a, b, L, d=0):
        if b - a < 4 or d > 2: return []
        lo, hi = a + (b - a) // 3, b - (b - a) // 3
        g = max(range(lo, hi), key=lambda i: (L[i - 1] if 0 < i <= len(L) else -1, i))
        return [g] + lvcut(a, g, L, d + 1) + lvcut(g, b, L, d + 1)
    L2 = LV[:5] + [0] + LV[5:]   # (an element inserted at 5: a new gap of level 0)
    out.append(row(40, "by the middle index", medcuts(0, n), n))
    out.append(row(78, "… one inserted at 5", medcuts(0, n + 1), n + 1, ins=5))
    out.append(row(140, "by the highest gap", lvcut(0, n, LV), n))
    out.append(row(178, "… one inserted at 5", lvcut(0, n + 1, L2), n + 1, ins=5))
    return (f'<svg class="fig" viewBox="0 0 {x0 + (n + 1) * w + 20} 230" role="img" aria-label="Splitting for mergeSort: by the middle index, an insertion moves every cut to its right; by the highest gap in the middle third, the cuts stay">'
            f'<text class="small" x="8" y="18">mergeSort’s cuts, three rounds deep (blue), before and after one insertion (orange, +); each box numbered as before the insertion</text>'
            + "".join(out) + "</svg>")
FIG2 = fig2()

pre = lambda code, lang="js": f'<pre class="code" data-lang="{lang}">{E(code)}</pre>'
SEQ = '''// a sequence, as a tree whose leaves are arrays (hazel-jit's runtime; in Hazel, a builtin type Seq(T))
type Seq<T> =
  | { leaf: T[] }                                   // a run of elements whose gaps are all below the threshold
  | { hash: number, level: number, size: number,    // a gap at or above it: the hash of the elements around it (its name, as
      left: Seq<T>, right: Seq<T> }                 //   Fumola's symbol), the level drawn from that hash, the elements beneath
// at(i): down by the sizes, then an index into a leaf: O(log n) nodes, then O(1)
// split(i), concat(a, b): along one path each, the levels fixing the shape: O(log n) nodes, and a leaf copied at the cut'''
SPLIT = '''// mergeSort with the balanced split: a cut at the highest gap in the middle third, so each side holds a third at least
sort(t) = if size(t) <= LEAF then sortArray(leaf(t))
          else let g = highestGap(t, size(t) / 3, 2 * size(t) / 3)   // content's choice: the same gap after an edit elsewhere
               let (l, r) = splitAt(t, g)                              // named by g's own name, not by a position
               merge(sort(l), sort(r))'''

TITLE = "Sequences for Hazel, after Fumola’s Level Trees"
DESC = "Sequences for Hazel"
sys.path.insert(0, os.path.join(ROOT, "tools")); import blurbs as BLURBS; DESC = BLURBS.get("085") or DESC

# ---- Experiment 2 in Fumola (^ticket(990)): the sweep's results (fumola tools/sort-diff-sweep.py), copied to data/sweep-990.txt
import re
SORTS = [  # (strategy, division, merge, naming)
    ("inductive", "the tree’s highest gap", "lazy stream merge", "inductive: the subproblem’s symbol, as a space"),
    ("cartesian", "the tree’s highest gap", "lazy stream merge", "cartesian: the pair compared"),
    ("balanced", "balanced: highest gap in the middle third", "lazy stream merge", "inductive: the cut’s symbol, as a space"),
    ("balanced-cartesian", "balanced", "lazy stream merge", "cartesian"),
    ("eager", "the tree’s highest gap", "eager treap union (September’s appendSorted)", "inductive: the input node’s symbol"),
    ("treap", "the tree’s highest gap", "lazy treap union (new)", "cartesian: the pair of roots compared"),
    ("balanced-treap", "balanced", "lazy treap union (new)", "cartesian"),
]
def sweep():
    res = {}
    path = os.path.join(HERE, "data", "sweep-990.txt")
    if not os.path.exists(path): return res
    for line in open(path):
        m = re.match(r'(\d+) (\S+) (\d+)s "(.*)"', line.strip())
        if not m: continue
        n, st, secs, body = int(m.group(1)), m.group(2), int(m.group(3)), m.group(4)
        ents = re.findall(r'(none|root \d+|\d+):(?:(\d+):)?\((\d+), (\d+), (\d+), (\d+)\)', body)
        rows = []
        for who, lvl, e, ne, ol, orr in ents:
            e, ne, ol, orr = int(e), int(ne), int(ol), int(orr)
            rows.append({"who": who, "level": int(lvl) if lvl else None, "equal": e, "notEqual": ne, "onlyLeft": ol, "onlyRight": orr,
                         "changed": ne + orr, "total": e + ne + orr})
        res[(n, st)] = {"secs": secs, "rows": rows}
    return res
SW = sweep()
def fmt_n(x): return f"{x:,}"
def tab_axes():
    r = "".join(f'<tr><td class="l"><code>{st}</code></td><td class="l">{E(d)}</td><td class="l">{E(m)}</td><td class="l">{E(nm)}</td></tr>' for st, d, m, nm in SORTS)
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">sort</th><th class="l">division</th><th class="l">merge</th><th class="l">naming</th></tr></thead><tbody>'
            + r + '</tbody></table></div>')
def tab_root():
    body = []
    for st, *_ in SORTS:
        cells = []
        for n in (100, 1000):
            d = SW.get((n, st)); rr = d and [x for x in d["rows"] if x["who"].startswith("root")]
            cells.append(f'<td>{fmt_n(rr[0]["changed"])}</td><td>{100 * rr[0]["changed"] / rr[0]["total"]:.0f}%</td>' if rr else '<td>…</td><td></td>')
        body.append(f'<tr><td class="l"><code>{st}</code></td>{"".join(cells)}</tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">sort</th><th>root, 100</th><th>share</th><th>root, 1,000</th><th>share</th></tr></thead><tbody>'
            + "".join(body) + '</tbody></table></div>')
def rand_rows(n, st):
    d = SW.get((n, st)); return [x for x in d["rows"] if x["who"] not in ("none",) and not x["who"].startswith("root")] if d else []
def tab_random():
    body = []
    for st, *_ in SORTS:
        a, b = rand_rows(100, st), rand_rows(1000, st)
        ma = sum(x["changed"] for x in a) / len(a) if a else None; mb = sum(x["changed"] for x in b) / len(b) if b else None
        med = lambda xs: sorted(x["changed"] for x in xs)[len(xs) // 2] if xs else None
        mx = max(b, key=lambda x: x["changed"]) if b else None
        cell = lambda v: f'<td>{v:,.0f}</td>' if v is not None else '<td>…</td>'
        body.append(f'<tr><td class="l"><code>{st}</code></td>{cell(ma)}{cell(med(a))}{cell(mb)}{cell(med(b))}'
                    f'<td>{(mb / ma):.1f}×</td>' if ma and mb else f'<tr><td class="l"><code>{st}</code></td>{cell(ma)}{cell(med(a))}{cell(mb)}{cell(med(b))}<td>…</td>')
        body[-1] += (f'<td>{mx["changed"]:,} (position {mx["who"]})</td></tr>' if mx else '<td>…</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">sort</th><th>mean, 100</th><th>median, 100</th><th>mean, 1,000</th><th>median, 1,000</th><th>mean 1,000 ÷ 100</th><th>largest, 1,000</th></tr></thead><tbody>'
            + "".join(body) + '</tbody></table></div>')
NRAND = {n: len(rand_rows(n, "treap")) for n in (100, 1000)}

# ---- Figure 3: removing the balanced cut's own element moves the cut, and every element between the old and new cut changes side
def fig3():
    n = 24; w = 26; x0 = 150; out = []
    def cut(L, n):
        lo, hi = n // 3, n - n // 3
        return max(range(max(1, lo), hi + 1), key=lambda i: (L[i - 1], i))   # (cut before element i: the gap whose level is L[i-1])
    c1 = cut(LV, n)                     # removing the element at c1: its gap goes, the gap after it takes the element after's level
    L2 = LV[:c1 - 1] + LV[c1:]          # (n-1 elements: the removed element's gap dropped)
    c2 = cut(L2, n - 1)
    def row(y, label, m, c, removed=None, moved=()):
        r = [f'<text class="small" x="8" y="{y + 14}">{E(label)}</text>']
        k = 0
        for i in range(n):
            if removed is not None and i == removed:
                r.append(f'<rect x="{x0 + i * w}" y="{y}" width="{w - 3}" height="20" rx="2" fill="none" stroke="var(--warn)" stroke-dasharray="3 2"/>')
                continue
            side = "var(--accent)" if k < c else "var(--good)"
            fill = "color-mix(in srgb, var(--warn) 55%, var(--paper))" if i in moved else f"color-mix(in srgb, {side} 22%, var(--paper))"
            r.append(f'<rect x="{x0 + i * w}" y="{y}" width="{w - 3}" height="20" rx="2" fill="{fill}" stroke="var(--line)"/><text class="small" x="{x0 + i * w + (w - 3) / 2}" y="{y + 14}" text-anchor="middle" font-size="9">{i}</text>')
            k += 1
        # the cut, drawn before the element of index c in this row's own numbering
        idx = [i for i in range(n) if i != removed][c]
        r.append(f'<line x1="{x0 + idx * w - 2}" y1="{y - 8}" x2="{x0 + idx * w - 2}" y2="{y + 28}" stroke="var(--ink)" stroke-width="3"/>')
        return "".join(r)
    lo_old, lo_new = c1, [i for i in range(n) if i != c1][c2]
    moved = set(range(min(lo_old, lo_new), max(lo_old, lo_new))) - {c1}
    out.append(row(44, "before: cut at " + str(c1), n, c1))
    out.append(row(96, f"{c1} removed: cut at {lo_new}", n - 1, c2, removed=c1, moved=moved))
    # level bars for the gaps, above the first row
    lvl = []
    for g, l in enumerate(LV):
        x = x0 + (g + 1) * w - 2
        lvl.append(f'<line x1="{x}" y1="38" x2="{x}" y2="{38 - 5 - l * 5}" stroke="var(--muted)" stroke-width="2"/>')
    third = f'<path d="M{x0 + (n // 3) * w - 2} 132 v6 h{(n - 2 * (n // 3)) * w} v-6" fill="none" stroke="var(--muted)"/><text class="small" x="{x0 + (n // 2) * w}" y="152" text-anchor="middle">the middle third, where the cut may fall</text>'
    return (f'<svg class="fig" viewBox="0 0 {x0 + n * w + 20} 162" role="img" aria-label="Removing the element at the balanced cut moves the cut to the next highest gap in the middle third; every element between the two cuts changes side">'
            f'<text class="small" x="8" y="14">the top cut (black) before and after its own element is removed; blue is the left subproblem, green the right; orange elements changed side</text>'
            + "".join(lvl) + "".join(out) + third + "</svg>"), len(moved), c1, lo_new
FIG3, MOVED3, C1_3, C2_3 = fig3()

TREAP = """// Fumola, levelTree.fumola: the union of two treaps, each child a thunk named by the pair of roots compared
public func treapUnion<X>(a : Treap<X>, b : Treap<X>) : Treap<X> {
  switch (a, b) {
    case (null, _) b;
    case (_, null) a;
    case (?ra, ?rb) {
      let tag = (ra.symbol)(rb.symbol);        // a's root first: a holds the earlier part of the input
      if (outranks(ra, rb)) {                  // the higher level roots the result (ties: the later key)
        let (lo, hi) = treapSplit(tag, b, ra.element, ra.symbol);   // along one path of b
        ?{ element = ra.element; symbol = ra.symbol; level = ra.level;
           left  = `unionL(tag) := thunk { treapUnion(force(ra.left), lo) };    // lazy: forced on demand
           right = `unionR(tag) := thunk { treapUnion(force(ra.right), hi) } }
      } else { /* the same, with b's root */ }
    };
  }
};"""



def mean_changed(n, st):
    xs = rand_rows(n, st); return sum(x["changed"] for x in xs) / len(xs) if xs else None
def root_changed(n, st):
    d = SW.get((n, st)); rr = d and [x for x in d["rows"] if x["who"].startswith("root")]; return rr[0]["changed"] if rr else None
def rng(vals): vals = [v for v in vals if v is not None]; return (f"{min(vals):,.0f} to {max(vals):,.0f}" if vals else "…")
ROOT1K = rng([root_changed(1000, st) for st, *_ in SORTS]); ROOT100 = rng([root_changed(100, st) for st, *_ in SORTS])
M100 = rng([mean_changed(100, st) for st, *_ in SORTS]); M1K = rng([mean_changed(1000, st) for st, *_ in SORTS])
RATIOS = [mean_changed(1000, st) / mean_changed(100, st) for st, *_ in SORTS if mean_changed(1000, st) and mean_changed(100, st)]
RATIO = (f"{min(RATIOS):.1f}× to {max(RATIOS):.1f}×" if RATIOS else "…")
TREAP_ROOT = root_changed(1000, "treap"); BTREAP_ROOT = root_changed(1000, "balanced-treap"); BC_ROOT = root_changed(1000, "balanced-cartesian")
fmtv = lambda v: f"{v:,}" if v is not None else "…"


# ---- Figure 4: the same seven keys in two AVL trees (insertion order decides), and in the one treap their priorities allow
def fig4():
    def tree(ox, nodes, edges, title, sub):
        out = [f'<text class="small" x="{ox + 110}" y="18" text-anchor="middle" font-weight="600">{E(title)}</text>',
               f'<text class="small" x="{ox + 110}" y="34" text-anchor="middle">{E(sub)}</text>']
        for a, b in edges:
            (xa, ya, _), (xb, yb, _) = nodes[a], nodes[b]
            out.append(f'<line x1="{ox + xa}" y1="{ya}" x2="{ox + xb}" y2="{yb}" stroke="var(--line)" stroke-width="1.5"/>')
        for k, (x, y, pr) in nodes.items():
            out.append(f'<circle cx="{ox + x}" cy="{y}" r="13" fill="var(--paper)" stroke="var(--accent)" stroke-width="2"/>'
                       f'<text class="small" x="{ox + x}" y="{y + 4}" text-anchor="middle">{k}</text>')
            if pr is not None:
                out.append(f'<text class="small" x="{ox + x + 17}" y="{y - 9}" fill="var(--warn)" font-size="10">{pr}</text>')
        return "".join(out)
    A = {4: (110, 64, None), 2: (55, 114, None), 6: (165, 114, None), 1: (28, 164, None), 3: (82, 164, None), 5: (138, 164, None), 7: (192, 164, None)}
    Ae = [(4, 2), (4, 6), (2, 1), (2, 3), (6, 5), (6, 7)]
    B = {3: (80, 64, None), 1: (35, 114, None), 2: (60, 164, None), 5: (140, 114, None), 4: (115, 164, None), 6: (170, 164, None), 7: (195, 214, None)}
    Be = [(3, 1), (3, 5), (1, 2), (5, 4), (5, 6), (6, 7)]
    PR = {1: 2, 2: 0, 3: 1, 4: 0, 5: 3, 6: 0, 7: 1}
    T = {5: (140, 64, 3), 1: (55, 114, 2), 3: (95, 164, 1), 2: (72, 214, 0), 4: (118, 214, 0), 7: (190, 114, 1), 6: (165, 164, 0)}
    Te = [(5, 1), (5, 7), (1, 3), (3, 2), (3, 4), (7, 6)]
    return ('<svg class="fig" viewBox="0 0 760 240" role="img" aria-label="The keys 1 to 7 in two different AVL trees, and in the single treap that their priorities determine">'
            + tree(0, A, Ae, "AVL, inserted 4 2 6 1 3 5 7", "height-balanced")
            + tree(250, B, Be, "AVL, inserted 3 1 5 2 4 6 7", "the same set, another shape")
            + tree(520, T, Te, "treap, priorities from a hash", "one shape for the set (orange: priority)")
            + "</svg>")
FIG4 = fig4()


# ---- Figure 5: the same removal, seen by a re-sort (position ranges) and by a maintained treap (key ranges)
VAL5 = [11, 3, 14, 6, 0, 9, 13, 2, 8, 15, 5, 1, 12, 7, 10, 4]   # (made-up elements in input order; positions 0..15)
def fig5():
    n = len(VAL5); w = 30; x0 = 190; out = []
    CUT0, GONE, CUT1 = 8, 8, 12        # the top cut before position 8; position 8 (element 8) removed; the cut moves to before 12
    moved = {VAL5[i] for i in range(GONE + 1, CUT1)}
    def box(x, y, label, fill, stroke="var(--line)", dash=""):
        return (f'<rect x="{x}" y="{y}" width="{w - 4}" height="22" rx="3" fill="{fill}" stroke="{stroke}"{dash}/>'
                f'<text class="small" x="{x + (w - 4) / 2}" y="{y + 15}" text-anchor="middle">{label}</text>')
    tint = lambda c: f"color-mix(in srgb, {c} 22%, var(--paper))"
    hot = "color-mix(in srgb, var(--warn) 55%, var(--paper))"
    side0 = {VAL5[i]: ("var(--accent)" if i < CUT0 else "var(--good)") for i in range(n)}
    # row 1: input order, before
    y = 40; out.append(f'<text class="small" x="8" y="{y + 15}">input, by position</text>')
    for i, v in enumerate(VAL5): out.append(box(x0 + i * w, y, v, tint(side0[v])))
    out.append(f'<line x1="{x0 + CUT0 * w - 2}" y1="{y - 6}" x2="{x0 + CUT0 * w - 2}" y2="{y + 28}" stroke="var(--ink)" stroke-width="3"/>')
    # row 2: input after removing element 8, the new cut, moved elements orange
    y = 82; out.append(f'<text class="small" x="8" y="{y + 15}">… 8 removed, the cut moves</text>')
    for i, v in enumerate(VAL5):
        if i == GONE: out.append(box(x0 + i * w, y, "", "none", "var(--warn)", ' stroke-dasharray="3 2"')); continue
        out.append(box(x0 + i * w, y, v, hot if v in moved else tint(side0[v])))
    out.append(f'<line x1="{x0 + CUT1 * w - 2}" y1="{y - 6}" x2="{x0 + CUT1 * w - 2}" y2="{y + 28}" stroke="var(--ink)" stroke-width="3"/>')
    # row 3: sorted order, each element coloured by its position side: the moved ones scattered across it
    y = 140; out.append(f'<text class="small" x="8" y="{y + 15}">re-sort: the top merge’s output</text>')
    for i, v in enumerate(sorted(VAL5)):
        if v == 8: out.append(box(x0 + i * w, y, "", "none", "var(--warn)", ' stroke-dasharray="3 2"')); continue
        out.append(box(x0 + i * w, y, v, hot if v in moved else tint(side0[v])))
    # row 4: the maintained treap: only 8's key neighbourhood
    y = 198; out.append(f'<text class="small" x="8" y="{y + 15}">maintained treap: what changes</text>')
    near = {7, 9}
    for i, v in enumerate(sorted(VAL5)):
        if v == 8: out.append(box(x0 + i * w, y, "", "none", "var(--warn)", ' stroke-dasharray="3 2"')); continue
        out.append(box(x0 + i * w, y, v, hot if v in near else "var(--paper)"))
    return ('<svg class="fig" viewBox="0 0 {W} 236" role="img" aria-label="One removal: a re-sort moves elements between position ranges, scattered across key order; a maintained treap changes only the removed key’s neighbours">'.replace("{W}", str(x0 + n * w + 10))
            + '<text class="small" x="8" y="16">blue: left of the top cut, green: right; orange: changed by removing element 8 (dashed)</text>'
            + "".join(out) + "</svg>"), sorted(moved)
FIG5, MOVED5 = fig5()


# ---- the balanced division's own top cut at 100 (position 68), and the maintained treap's bench (fumola tools/treap-update-bench.py)
def cut68():
    out = {}
    path = os.path.join(HERE, "data", "cut-990.txt")
    if os.path.exists(path):
        for line in open(path):
            m = re.match(r'100 (\S+) cut68 ".* 68:\d+:\((\d+), (\d+), (\d+), (\d+)\)"', line.strip())
            if m: e, ne, ol, orr = map(int, m.groups()[1:]); out[m.group(1)] = (ne + orr, e + ne + orr)
    return out
CUT68 = cut68()
def treapbench():
    out = {}
    path = os.path.join(HERE, "data", "treap-990.txt")
    if not os.path.exists(path): return out
    for line in open(path):
        m = re.match(r'(element|content) (\d+)s "size (\d+) depth (\d+) build reads (\d+) writes (\d+) root (\d+) \(delete reads, writes, insert reads, writes\) \((\d+), (\d+), (\d+), (\d+)\) positions (\d+) delete mean reads (\d+)/100 writes (\d+)/100 max reads (\d+) max writes (\d+) at (\d+) insert mean reads (\d+)/100 writes (\d+)/100 max writes (\d+) at (\d+)"', line.strip())
        if not m: continue
        g = m.groups(); k = lambda i: int(g[i])
        out[(g[0], k(2))] = dict(secs=k(1), size=k(2), depth=k(3), build_r=k(4), build_w=k(5), root=k(6), root_dr=k(7), root_dw=k(8), root_ir=k(9), root_iw=k(10),
                                 n=k(11), del_r=k(12) / 100, del_w=k(13) / 100, del_rmax=k(14), del_wmax=k(15), del_wmax_at=k(16), ins_r=k(17) / 100, ins_w=k(18) / 100, ins_wmax=k(19), ins_wmax_at=k(20))
    return out
TB = treapbench()
def tab_treap():
    rows = []
    for nm, label in (("element", "#element: one cell an element, overwritten"), ("content", "#content: named by a hash of its contents, persistent")):
        for n in (100, 1000):
            d = TB.get((nm, n))
            if not d: rows.append(f'<tr><td class="l">{label}</td><td>{n:,}</td><td>…</td>' + '<td>…</td>' * 7 + '</tr>'); continue
            rows.append(f'<tr><td class="l">{label}</td><td>{n:,}</td><td>{d["n"]:,}</td><td>{d["depth"]}</td><td>{d["root_dr"]} / {d["root_dw"]}</td>'
                        f'<td>{d["del_r"]:.1f} / {d["del_w"]:.2f}</td><td>{d["del_rmax"]} / {d["del_wmax"]}</td><td>{d["ins_r"]:.1f} / {d["ins_w"]:.2f}</td><td>{d["ins_wmax"]}</td><td>{d["build_w"]:,}</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">naming</th><th>size</th><th>positions</th><th>depth</th><th>delete the root: reads / writes</th>'
            '<th>delete, mean: reads / writes</th><th>delete, most: reads / writes</th><th>insert, mean: reads / writes</th><th>insert, most writes</th><th>build: writes</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')
def tbv(nm, n, k, f="{:,}"):
    d = TB.get((nm, n)); return f.format(d[k]) if d else "…"


MAKE = """// Fumola, collections/Treap.fumola: the one place a node is written, and so the one place the two namings differ
func make<X>(element : X, symbol : Symbol, priority : Nat, left : Treap<X>, right : Treap<X>) : Pointer<Node<X>> {
  Counters.inc(`treapWrite);
  let n = { element; symbol; priority; left; right };          // the same record under both namings
  switch (naming()) {                                           // read with peek: no dependency, in no closure
    case (#element) { `te(symbol) := n };                       // one cell an element, overwritten
    case (#content) { `tc(Prim.symbolHash(symbol(nameOf(left))(nameOf(right)))) := n };   // Merkle: a new name, the old kept
  }
};

// n with these children: n itself, unwritten, when they are the ones it has (both namings)
func remake<X>(p : Pointer<Node<X>>, n : Node<X>, left : Treap<X>, right : Treap<X>) : Pointer<Node<X>> {
  if (left == n.left and right == n.right) p else make(n.element, n.symbol, n.priority, left, right)
};"""


# ---- ^ticket(992), sticky ancestors: fumola tools/sort-diff-sweep.py with STICKY=L, copied to data/sticky-992.txt
def sticky():
    res, cut = {}, {}
    path = os.path.join(HERE, "data", "sticky-992.txt")
    if not os.path.exists(path): return res, cut
    for line in open(path):
        line = line.strip()
        m = re.match(r'L3 100 (\S+) cut68 ".* 68:\d+:\((\d+), (\d+), (\d+), (\d+)\)"', line)
        if m: e, ne, ol, orr = map(int, m.groups()[1:]); cut[m.group(1)] = (ne + orr, e + ne + orr); continue
        m = re.match(r'L4 (\d+) (\S+) (\d+)s "(.*)"', line)
        if not m: continue
        n, st, body = int(m.group(1)), m.group(2), m.group(4)
        rows = []
        for who, lvl, e, ne, ol, orr in re.findall(r'(none|root \d+|\d+):(?:(\d+):)?\((\d+), (\d+), (\d+), (\d+)\)', body):
            e, ne, ol, orr = int(e), int(ne), int(ol), int(orr)
            rows.append({"who": who, "changed": ne + orr, "total": e + ne + orr})
        res[(n, st)] = rows
    return res, cut
STK, STKCUT = sticky()
def stk_root(n, st):
    rr = [x for x in STK.get((n, st), []) if x["who"].startswith("root")]; return rr[0]["changed"] if rr else None
def stk_mean(n, st):
    xs = [x for x in STK.get((n, st), []) if x["who"] != "none" and not x["who"].startswith("root")]
    return sum(x["changed"] for x in xs) / len(xs) if xs else None
def tab_sticky():
    body = []
    c = lambda v: f"<td>{v:,.0f}</td>" if v is not None else "<td>…</td>"
    for st, *_ in SORTS:
        body.append(f'<tr><td class="l"><code>{st}</code></td>{c(root_changed(100, st))}{c(stk_root(100, st))}{c(root_changed(1000, st))}{c(stk_root(1000, st))}'
                    f'{c(mean_changed(100, st))}{c(stk_mean(100, st))}{c(mean_changed(1000, st))}{c(stk_mean(1000, st))}'
                    f'{c(CUT68.get(st, (None,))[0])}{c(STKCUT.get(st, (None,))[0])}</tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">sort</th><th>root, 100</th><th>sticky</th><th>root, 1,000</th><th>sticky</th>'
            '<th>random mean, 100</th><th>sticky</th><th>random mean, 1,000</th><th>sticky</th><th>balanced top cut (68), 100</th><th>sticky (level 3)</th></tr></thead><tbody>'
            + "".join(body) + '</tbody></table></div>')
def stv(v): return f"{v:,.0f}" if v is not None else "…"

# ---- Figure 6: sticky ancestors: the cut's element removed, its placeholder stays, and so does the cut
def fig6():
    n = 24; w = 26; x0 = 150; out = []
    cutAt = 10                                    # (Figure 3's top cut, before element 10, level 4: the only gap sticky at level 4)
    def row(y, label, present):
        r = [f'<text class="small" x="8" y="{y + 14}">{E(label)}</text>']
        k = 0; xs = x0
        for i in range(n):
            if i == cutAt:
                # the placeholder (empty leaf), then the element under its derived symbol
                r.append(f'<rect x="{xs}" y="{y}" width="{w - 3}" height="20" rx="2" fill="none" stroke="var(--accent)" stroke-dasharray="3 2"/>'
                         f'<text class="small" x="{xs + (w - 3) / 2}" y="{y + 14}" text-anchor="middle" font-size="9">∅</text>')
                cutx = xs; xs += w
                if present:
                    r.append(f'<rect x="{xs}" y="{y}" width="{w - 3}" height="20" rx="2" fill="color-mix(in srgb, var(--good) 22%, var(--paper))" stroke="var(--line)"/>'
                             f'<text class="small" x="{xs + (w - 3) / 2}" y="{y + 14}" text-anchor="middle" font-size="8">10(1)</text>')
                else:
                    r.append(f'<rect x="{xs}" y="{y}" width="{w - 3}" height="20" rx="2" fill="none" stroke="var(--warn)" stroke-dasharray="3 2"/>')
                xs += w; continue
            side = "var(--accent)" if i < cutAt else "var(--good)"
            r.append(f'<rect x="{xs}" y="{y}" width="{w - 3}" height="20" rx="2" fill="color-mix(in srgb, {side} 22%, var(--paper))" stroke="var(--line)"/>'
                     f'<text class="small" x="{xs + (w - 3) / 2}" y="{y + 14}" text-anchor="middle" font-size="9">{i}</text>')
            xs += w
        r.append(f'<line x1="{cutx - 2}" y1="{y - 8}" x2="{cutx - 2}" y2="{y + 28}" stroke="var(--ink)" stroke-width="3"/>')
        return "".join(r)
    out.append(row(44, "with sticky ancestors", True))
    out.append(row(96, "… element 10 removed", False))
    return (f'<svg class="fig" viewBox="0 0 {x0 + (n + 1) * w + 20} 140" role="img" aria-label="Sticky ancestors: element 10, at the top cut, enters as a placeholder and itself; removed, the placeholder and the cut stay, and no element changes side">'
            f'<text class="small" x="8" y="16">Figure 3’s input, sticky at level 4: element 10’s gap is the top cut (black); its placeholder (∅) keeps the gap, and 10 itself sits under 10(1)</text>'
            + "".join(out) + "</svg>")
FIG6 = fig6()


# ---- repairs, measured inside A.scratch (fumola tools/repair-sweep.py), copied to data/repair-992.txt
def repairs():
    res = {}
    # (^ticket(995): the balanced sorts' rows, their length the level tree's size, in a file of their own)
    lines = []
    for f in ("repair-992.txt", "repair-995.txt"):
        path = os.path.join(HERE, "data", f)
        if os.path.exists(path): lines += open(path).read().splitlines()
    for line in lines:
        m = re.match(r'S(\d+) (\d+) (\S+) (\d+)s "(.*)"', line.strip())
        if not m: continue
        L, n, st, secs, body = int(m.group(1)), int(m.group(2)), m.group(3), int(m.group(4)), m.group(5)
        mm = re.match(r'nodes (\d+) cells (\d+) ', body)
        nodes, cells = (int(mm.group(1)), int(mm.group(2))) if mm else (None, None)
        rows = []
        for who, a, b, c, d, e, bad in re.findall(r'(root \d+|\d+):\((\d+), (\d+), (\d+), (\d+), (\d+)(?:, \d+)*\)(WRONG)?', body):
            rows.append({"who": who, "work": int(a) + int(b), "misses": int(a), "reevals": int(b), "hits": int(c), "aligned": int(d), "wrong": bool(bad)})
        res[(L, n, st)] = {"secs": secs, "rows": rows, "nodes": nodes, "cells": cells}
    return res
RP = repairs()
REPAIR_SORTS = ["inductive", "cartesian", "treap", "eager", "balanced", "balanced-cartesian", "balanced-treap"]
DIVISION_SORTS = REPAIR_SORTS[:4]   # (Figure 7's, one colour each)
def rp_stats(L, n, st):
    d = RP.get((L, n, st))
    if not d: return None
    rows = d["rows"]; rest = [r for r in rows if not r["who"].startswith("root")]
    root = [r for r in rows if r["who"].startswith("root")][0]
    worst = max(rest, key=lambda r: r["work"])
    return {"root": root["work"], "mean": sum(r["work"] for r in rest) / len(rest), "median": sorted(r["work"] for r in rest)[len(rest) // 2],
            "max": worst["work"], "maxAt": worst["who"], "min": min(r["work"] for r in rest), "n": len(rest), "wrong": sum(r["wrong"] for r in rows), "secs": d["secs"],
            "nodes": d["nodes"], "cells": d["cells"]}
def tab_repair():
    body = []
    c = lambda v, f="{:,.0f}": f"<td>{f.format(v)}</td>" if v is not None else "<td>…</td>"
    for st in REPAIR_SORTS:
        for L in (0, 4):
            cells = []
            for n in (100, 1000):
                x = rp_stats(L, n, st)
                cells += [c(x and x["root"]), c(x and x["mean"], "{:,.1f}"), c(x and x["median"]), (f'<td>{x["max"]:,} (at {x["maxAt"]})</td>' if x else "<td>…</td>")]
            body.append(f'<tr><td class="l"><code>{st}</code></td><td class="l">{"sticky, level 4" if L else "none"}</td>{"".join(cells)}</tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">sort</th><th class="l">sticky</th>'
            '<th>root, 100</th><th>mean, 100</th><th>median, 100</th><th>most, 100</th><th>root, 1,000</th><th>mean, 1,000</th><th>median, 1,000</th><th>most, 1,000</th></tr></thead><tbody>'
            + "".join(body) + '</tbody></table></div>')
RP_WRONG = sum(rp_stats(L, n, st)["wrong"] for (L, n, st) in RP) if RP else None
RP_COUNT = sum(rp_stats(L, n, st)["n"] + 1 for (L, n, st) in RP) if RP else 0
def rpv(L, n, st, k, f="{:,.0f}"):
    x = rp_stats(L, n, st); return f.format(x[k]) if x else "…"


# ---- Figures 7 and 8: line charts, log-scaled, drawn by hand (four series colours, validated: the reference palette's first four,
# light and dark, against this page's paper; contrast below 3:1 for two in light mode, so every line is labelled at its end and
# the numbers are in the tables beside them)
import math
SER = {"inductive": "var(--s1)", "cartesian": "var(--s2)", "treap": "var(--s3)", "eager": "var(--s4)"}
def panel(ox, oy, w, h, title, series, xs, yfmt, ylog=True, ymin=None, ymax=None, note=None, ylab="value", xlog=True, xlab="elements"):
    """series: dicts {name, color, dash, pts: [(x, y)], label (or None)}; xs: the x ticks (log scale)."""
    allY = [y for sr in series for (_, y) in sr["pts"] if y is not None and y > 0]
    if not allY: return f'<text class="small" x="{ox}" y="{oy + 20}">{E(title)}: no data yet</text>'
    lo = ymin if ymin is not None else min(allY); hi = ymax if ymax is not None else max(allY)
    if ylog:
        lo = 10 ** math.floor(math.log10(max(lo, 1e-9))); hi = 10 ** math.ceil(math.log10(hi))
        ty = lambda y: oy + h - (math.log10(max(y, lo)) - math.log10(lo)) / (math.log10(hi) - math.log10(lo)) * h
        yt = [10 ** k for k in range(int(round(math.log10(lo))), int(round(math.log10(hi))) + 1)]
    else:
        lo = 0 if ymin is None else ymin
        mag = 10 ** math.floor(math.log10(max(hi - lo, 1e-9)))
        step = next(m * mag / 10 for m in (1, 2, 5, 10, 20, 50) if (hi - lo) / (m * mag / 10) <= 6)   # (1, 2 or 5 times a power of ten)
        hi = math.ceil(hi / step) * step
        ty = lambda y: oy + h - (y - lo) / (hi - lo) * h
        yt = [lo + i * step for i in range(int(round((hi - lo) / step)) + 1)]
    if xlog:
        x0, x1 = math.log10(xs[0]), math.log10(xs[-1])
        tx = lambda x: ox + (math.log10(x) - x0) / (x1 - x0) * w
    else:
        tx = lambda x: ox + (x - xs[0]) / (xs[-1] - xs[0]) * w
    out = [f'<text class="lbl" x="{ox}" y="{oy - 10}" font-weight="600">{E(title)}</text>']
    for y in yt:
        out.append(f'<line class="grid" x1="{ox}" x2="{ox + w}" y1="{ty(y):.1f}" y2="{ty(y):.1f}"/><text x="{ox - 6}" y="{ty(y) + 4:.1f}" text-anchor="end">{yfmt(y)}</text>')
    for x in xs:
        out.append(f'<text x="{tx(x):.1f}" y="{oy + h + 16}" text-anchor="middle">{x:,}</text>')
    out.append(f'<text x="{ox + w / 2}" y="{oy + h + 32}" text-anchor="middle">{E(xlab)}</text>')
    labels = []
    for sr in series:
        pts = [(x, y) for (x, y) in sr["pts"] if y is not None]
        if not pts: continue
        d = " ".join(f'{tx(x):.1f},{ty(max(y, lo)):.1f}' for (x, y) in pts)
        dash = ' stroke-dasharray="6 4"' if sr.get("dash") else ""
        out.append(f'<polyline points="{d}" fill="none" stroke="{sr["color"]}" stroke-width="2"{dash}/>')
        for (x, y) in pts:
            out.append(f'<circle cx="{tx(x):.1f}" cy="{ty(max(y, lo)):.1f}" r="4" fill="{sr["color"]}" stroke="var(--paper)" stroke-width="2" '
                       f'data-s="{E(title.split(":")[0] + " · " + sr["name"])}" data-x="{x:,}" data-y="{yfmt(y, True)}" data-xl="{E(xlab)}" data-yl="{E(ylab)}" data-c="{sr["color"]}"></circle>')
        if sr.get("label"): labels.append([ty(max(pts[-1][1], lo)), sr["label"], tx(pts[-1][0])])
    labels.sort()
    for i in range(1, len(labels)):            # (keep end labels 16px apart)
        if labels[i][0] - labels[i - 1][0] < 16: labels[i][0] = labels[i - 1][0] + 16
    for (y, t, x) in labels:
        out.append(f'<text class="lbl" x="{x + 8:.1f}" y="{y + 4:.1f}">{E(t)}</text>')
    if note: out.append(f'<text x="{ox}" y="{oy + h + 50}">{E(note)}</text>')
    return "".join(out)
def fnum(y, full=False):
    if y == int(y): return f"{int(y):,}"
    return f"{y:,.0f}" if y >= 10 or full else (f"{y:.1f}" if y >= 1 else f"{y:.2f}")
SIZES = [50, 100, 200, 500, 1000]
def fig7():
    have = [n for n in SIZES if any(rp_stats(0, n, st) for st in DIVISION_SORTS)]
    if len(have) < 2: return "", False
    sr = []
    for st in DIVISION_SORTS:
        for L in (0, 4):
            pts = [(n, (rp_stats(L, n, st)["nodes"] / n) if rp_stats(L, n, st) and rp_stats(L, n, st)["nodes"] else None) for n in have]
            sr.append({"name": f"{st}{', sticky' if L else ''}", "color": SER[st], "dash": bool(L), "pts": pts, "label": st if not L else None})
    a = panel(70, 40, 300, 220, "DCG nodes per element, a run from scratch", sr, have, fnum, ylog=False, note="dashed: sticky ancestors at level 4", ylab="nodes per element")
    ph = [(n, (rp_stats(4, n, "inductive")["cells"] - n) if rp_stats(4, n, "inductive") and rp_stats(4, n, "inductive")["cells"] else None) for n in have]
    sr2 = [{"name": "placeholders", "color": "var(--s1)", "pts": ph, "label": "measured"},
           {"name": "n/16, expected", "color": "var(--muted)", "dash": True, "pts": [(n, n / 16) for n in have], "label": "n/16"}]
    b = panel(520, 40, 260, 220, "Placeholders in the input, sticky level 4", sr2, have, fnum, ylog=True, ymin=1, ylab="placeholders")
    return (f'<svg class="fig viz" viewBox="0 0 860 330" role="img" aria-label="Two charts: DCG nodes per element of a run from scratch, by input size, for four sorts with and without sticky ancestors; and the number of placeholders in the input at sticky level 4, by input size">'
            + a + b + "</svg>"), True
def fig8():
    have = [n for n in SIZES if any(rp_stats(0, n, st) for st in REPAIR_SORTS)]
    if len(have) < 2: return "", False
    parts = []
    for i, st in enumerate(REPAIR_SORTS):
        ox = 70 + (i % 2) * 420; oy = 40 + (i // 2) * 300   # (seven: four rows of two)
        sr = []
        for key, col, lab in (("max", "var(--s2)", "worst"), ("mean", "var(--s1)", "mean"), ("min", "var(--s3)", "best")):
            for L in (0, 4):
                pts = [(n, rp_stats(L, n, st)[key] if rp_stats(L, n, st) else None) for n in have]
                sr.append({"name": f"{lab}{', sticky' if L else ''}", "color": col, "dash": bool(L), "pts": pts, "label": (lab if not L else lab + ", sticky")})
        parts.append(panel(ox, oy, 280, 200, f"{st}: one removal, repaired", sr, have, fnum, ylog=True, ymin=1, ylab="work (evaluations)"))
    return (f'<svg class="fig viz" viewBox="0 0 900 {40 + ((len(REPAIR_SORTS) + 1) // 2) * 300}" role="img" aria-label="{len(REPAIR_SORTS)} charts, one per sort: the work a single removal costs to repair, worst, mean and best over every position, by input size, with and without sticky ancestors">'
            + "".join(parts) + f'<text x="70" y="{30 + ((len(REPAIR_SORTS) + 1) // 2) * 300}">work: thunks evaluated afresh plus re-evaluations; every position of each input; solid: no sticky ancestors, dashed: sticky level 4</text></svg>'), True
FIG7, HAVE7 = fig7()
FIG8, HAVE8 = fig8()

# ---- Section 10½ (^ticket(996)): granularity control, chunks below level K sorted in one step; Figure 9 and its table
CHUNK_FILE = os.path.join(HERE, "data", "chunk-996.txt")
def parse_chunks():
    out = {}
    if not os.path.exists(CHUNK_FILE): return out
    for line in open(CHUNK_FILE):
        m = re.match(r'(chunked-\w+) K=(\d+) "nodes (\d+) cells (\d+) root (\d+):\(([^)]*)\)(.*)"', line.strip())
        if not m: continue
        st, k, nodes, cells, rootAt, root, rest = m.groups()
        tup = lambda t: [int(x) for x in t.split(",")]
        r = tup(root)
        others = [(int(p), tup(t)) for p, t in re.findall(r' (\d+):\(([^)]*)\)', rest)]
        work = lambda v: v[0] + v[1]
        ws = [work(v) for _, v in others]; es = [v[5] for _, v in others]
        out[(st.replace("chunked-", ""), int(k))] = {
            "nodes": int(nodes), "cells": int(cells), "rootWork": work(r), "rootElems": r[5],
            "mean": sum(ws) / len(ws), "max": max(ws), "min": min(ws), "median": sorted(ws)[len(ws) // 2],
            "emean": sum(es) / len(es), "emax": max(es), "n": len(ws), "wrong": line.count("WRONG")}
    return out
CHUNKS = parse_chunks()
# the second half (^ticket(996)): chunked input and chunk streams, tools/chunk-stream-sweep.py, sticky level K+3
STREAM_FILE = os.path.join(HERE, "data", "stream-996.txt")
def parse_streams():
    out = {}
    if not os.path.exists(STREAM_FILE): return out
    for line in open(STREAM_FILE):
        m = re.match(r'(\w+) n=(\d+) K=(\d+) secs=(\d+) "chunks (\d+) cells (\d+) nodes (\d+)( WRONG)? root (\d+):\(([^)]*)\)(\w*)(.*)"', line.strip())
        if not m: continue
        nm, n, k, secs, ch, cells, nodes, w0, rootAt, root, rw, rest = m.groups()
        tup = lambda t: [int(x) for x in t.split(",")]
        r = tup(root); others = [tup(t) for _, t in re.findall(r' (\d+):\(([^)]*)\)', rest)]
        ws = sorted(v[0] + v[1] for v in others); es = sorted(v[2] + v[3] for v in others)
        out[(nm, int(n), int(k))] = {"chunks": int(ch), "nodes": int(nodes), "rootWork": r[0] + r[1], "rootElems": r[2] + r[3],
            "mean": sum(ws) / len(ws), "median": ws[len(ws) // 2], "max": ws[-1], "min": ws[0],
            "emean": sum(es) / len(es), "emax": es[-1], "n": len(ws), "wrong": line.count("WRONG"), "secs": int(secs)}
    return out
STREAMS = parse_streams()
STREAM_REP = [(10000, 4), (10000, 5), (10000, 6), (100000, 7), (100000, 8), (100000, 9)]   # (hundreds of chunks: a tree)
STREAM_EDGE = [(10000, 10)]                                                                   # (seven chunks: degenerate)
def strv(n, k, key, f="{:,.0f}", nm="inductive"):
    x = STREAMS.get((nm, n, k)); return f.format(x[key]) if x else "…"
CHUNK_KS = sorted({k for (_, k) in CHUNKS})
def chv(st, k, key, f="{:,.0f}"):
    x = CHUNKS.get((st, k)); return f.format(x[key]) if x else "…"
def fig9():
    if len(CHUNK_KS) < 2: return "", False
    parts = []
    for i, st in enumerate(("inductive", "cartesian")):
        ox = 70 + i * 440
        sr = [{"name": "nodes per element", "color": "var(--s1)", "pts": [(k, CHUNKS[(st, k)]["nodes"] / 1000 if (st, k) in CHUNKS else None) for k in CHUNK_KS], "label": "nodes / element"}]
        for key, col, lab in (("max", "var(--s2)", "work, worst"), ("mean", "var(--s3)", "work, mean"), ("emean", "var(--s4)", "elements re-sorted, mean")):
            sr.append({"name": lab, "color": col, "dash": key == "emean", "pts": [(k, CHUNKS[(st, k)][key] if (st, k) in CHUNKS else None) for k in CHUNK_KS], "label": lab})
        parts.append(panel(ox, 40, 300, 240, f"{st}: chunks below level K", sr, CHUNK_KS, fnum, ylog=True, ymin=1, ylab="count", xlog=False, xlab="chunk level K (chunks of about 2^K elements)"))
    return ('<svg class="fig viz" viewBox="0 0 900 350" role="img" aria-label="Two charts, one per sort: as the chunk level K grows, the graph a run from scratch builds per element, and the work and the elements re-sorted that one removal costs to repair, worst and mean, at 1,000 elements">'
            + "".join(parts) + "</svg>"), True
FIG9, HAVE9 = fig9()
def fig10():
    if not STREAMS: return "", False
    parts = []
    for i, n in enumerate((10000, 100000)):
        ks = [k for (m, k) in STREAM_REP if m == n and ("inductive", n, k) in STREAMS]
        if len(ks) < 2: continue
        ox = 70 + i * 440
        g = lambda key: [(k, STREAMS[("inductive", n, k)][key]) for k in ks]
        sr = [{"name": "graph nodes", "color": "var(--s1)", "pts": g("nodes"), "label": "graph nodes"},
              {"name": "elements re-sorted or re-merged, mean", "color": "var(--s4)", "dash": True, "pts": g("emean"), "label": "elements touched, mean"},
              {"name": "work, worst", "color": "var(--s2)", "pts": g("max"), "label": "work, worst"},
              {"name": "work, mean", "color": "var(--s3)", "pts": g("mean"), "label": "work, mean"}]
        parts.append(panel(ox, 40, 300, 240, f"{n:,} elements: chunked input and streams", sr, ks, fnum, ylog=True, ymin=10, ylab="count", xlog=False, xlab="chunk level K"))
    if not parts: return "", False
    return ('<svg class="fig viz" viewBox="0 0 900 350" role="img" aria-label="Two charts, at 10,000 and 100,000 elements: with chunked input and chunk streams, as the chunk level K grows, the graph a run from scratch builds, and for one removal the work, worst and mean, and the elements re-sorted or re-merged">'
            + "".join(parts) + "</svg>"), True
FIG10, HAVE10 = fig10()
def tab_streams():
    if not STREAMS: return ""
    body = []
    for (n, k) in STREAM_REP + STREAM_EDGE:
        x = STREAMS.get(("inductive", n, k)); y = STREAMS.get(("cartesian", n, k))
        if not x: continue
        edge = (n, k) in STREAM_EDGE
        body.append(f'<tr{" class=\"edge\"" if edge else ""}><td>{n:,}</td><td>{k}</td><td>{x["chunks"]:,}</td><td>{x["nodes"]:,}</td><td>{x["nodes"] / x["chunks"]:.1f}</td>'
                    f'<td>{x["rootWork"]:,}</td><td>{x["mean"]:,.0f}</td><td>{x["max"]:,}</td><td>{x["emean"]:,.0f}</td><td>{x["emax"]:,}</td>'
                    f'<td>{x["n"]}{" (" + str(x["wrong"]) + " wrong)" if x["wrong"] else ""}</td><td class="l">{"degenerate: " + str(x["chunks"]) + " chunks" if edge else ("cartesian the same" if y and abs(y["mean"] - x["mean"]) < 2 else "")}</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th>elements</th><th>chunk level K</th><th>chunks</th><th>graph nodes</th><th>nodes a chunk</th>'
            '<th>work, root</th><th>work, mean</th><th>worst</th><th>elements touched, mean</th><th>most</th><th>removals</th><th class="l"></th></tr></thead><tbody>' + "".join(body) + '</tbody></table></div>')
STREAM_WRONG = sum(x["wrong"] for (nm, n, k), x in STREAMS.items() if (n, k) in STREAM_REP)
STREAM_EDGE_WRONG = sum(x["wrong"] for (nm, n, k), x in STREAMS.items() if (n, k) in STREAM_EDGE)
STREAM_COUNT = sum(x["n"] + 1 for (nm, n, k), x in STREAMS.items() if (n, k) in STREAM_REP)
STREAM_EDGE_COUNT = sum(x["n"] + 1 for (nm, n, k), x in STREAMS.items() if (n, k) in STREAM_EDGE)
STREAM_COMMIT = "9eccfb5"
def tab_chunks():
    if not CHUNKS: return ""
    body = []
    for st in ("inductive", "cartesian"):
        for k in CHUNK_KS:
            x = CHUNKS.get((st, k))
            if not x: continue
            body.append(f'<tr><td class="l"><code>{st}</code></td><td>{k}</td><td>{k + 3}</td><td>{x["nodes"]:,}</td><td>{x["nodes"] / 1000:.1f}</td>'
                        f'<td>{x["rootWork"]:,}</td><td>{x["mean"]:,.0f}</td><td>{x["median"]:,}</td><td>{x["max"]:,}</td><td>{x["min"]:,}</td><td>{x["emean"]:,.0f}</td><td>{x["emax"]:,}</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">sort</th><th>chunk level K</th><th>sticky level</th><th>nodes, from scratch</th><th>per element</th>'
            '<th>work, root</th><th>work, mean</th><th>median</th><th>worst</th><th>best</th><th>elements re-sorted, mean</th><th>most</th></tr></thead><tbody>' + "".join(body) + '</tbody></table></div>')
CHUNK_WRONG = sum(x["wrong"] for x in CHUNKS.values())
CHUNK_COUNT = sum(x["n"] + 1 for x in CHUNKS.values())


# ---- inserting a sticky element (its placeholder too): sort-diff-sweep with STICKY=4 PLACEHOLDER=gone, data/insert-992.txt
def inserts():
    out = {}
    path = os.path.join(HERE, "data", "insert-992.txt")
    if not os.path.exists(path): return out
    for line in open(path):
        m = re.match(r'L4gone (\d+) (\S+) (\d+)s ".*?root \d+:\d+:\((\d+), (\d+), (\d+), (\d+)\)', line.strip())
        if m: e, ne, ol, orr = map(int, m.groups()[3:]); out[(int(m.group(1)), m.group(2))] = (ne + orr, e + ne + orr)
    return out
INS = inserts()
def ins_rng(n):
    v = [INS[(n, st)][0] for st, *_ in SORTS if (n, st) in INS]; return f"{min(v):,} to {max(v):,}" if v else "…"

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 085 · sequences · 2026-12-07, revised {updated} MST · <span class="wip">work in progress</span> · after report 084</p>
<h1>{TITLE}</h1>
<p class="sub">Matthew, 2026-12-07: “a way to offer sequences in Hazel (and Hazel JIT) that work at large scale, support efficient random access of elements, and splits/merges, all in sublinear time”, and where Fumola got stuck (^ticket(990)). Then sorting under edits (^ticket(992), ^ticket(996)).</p>
<p class="main-idea"><b>The main idea.</b> A user’s sort in Hazel, run again after a live edit, is a different problem from maintaining a sorted structure. <b>A re-sort pays for its trace changing; sticky ancestors keep that change small.</b></p>
<ul class="findings">
<li><b>Re-sorts.</b> Every one we tried changes a fraction of n nodes when an edit moves the top of its division (sections 6¾, 8).</li>
<li><b>Sticky ancestors</b>, high gaps that stay when their element goes, cut the root’s removal to {stv(stk_root(1000, "inductive"))} changed nodes at 1,000, and the worst repair stops growing with n (sections 9, 10).</li>
<li><b>Maintained structures</b> pay only for their update, a treap about {tbv("element", 1000, "del_w", "{:.1f}")} writes a delete, but need the edit itself: a livelit can, a user’s sort cannot (section 8, ^report(86)).</li>
<li><b>Chunks</b> cut by the elements’ symbols make the graph coarse without making it unstable: 100,000 elements sort into {strv(100000, 9, "nodes")} nodes at K = 9, and a removal costs about {strv(100000, 9, "mean")} evaluations, as at 10,000 (section 10½).</li>
<li><b>For Hazel’s sequences:</b> level trees, with arrays at the leaves, levels hashed from the elements, and mergeSort split at the highest gap in the middle third (sections 1 to 7).</li>
</ul>
<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#answers">Three questions, answered</a>: two problems; why a re-sort’s root is linear; how treaps and other trees get around the lower bounds.</li>
<li><a href="#stuck">Where Fumola got stuck</a>: uneven root splits, and a merge network that follows them.</li>
<li><a href="#arrays">Arrays at the leaves</a>: a threshold on the levels; content-defined chunks.</li>
<li><a href="#levels">Levels without symbols</a>: from the elements, with a little context; duplicates; or from a generator.</li>
<li><a href="#ops">Random access, split and concat in sublinear time</a>.</li>
<li><a href="#transfer">What else transfers to Hazel and hazel-jit</a>.</li>
<li><a href="#mergesort">mergeSort with a balanced split</a>: Matthew’s new idea, its naming and its stability.</li>
<li><a href="#run">Experiment 1, run</a>: the split’s stability, measured.</li>
<li><a href="#fumola">Experiment 2, in Fumola</a>: division, merge and naming as three axes; the lazy treap union; the root stays linear.</li>
<li><a href="#balanced">Size-balanced trees, and what a canonical shape costs</a>: which trees balance by size; the lower bounds for deterministic canonical shapes, checked; why hashing escapes them.</li>
<li><a href="#two">Two problems: maintaining a sorted structure, or sorting again</a>: what an edit must reproduce, a whole trace or a chosen state.</li>
<li><a href="#sticky">Sticky ancestors: history kept on purpose</a>: high gaps that stay when their element goes; removals get cheap, insertions at the top do not.</li>
<li><a href="#repair">Repairs, measured: every removal, inside a scratch</a>: the repair’s own work, at every position, with and without sticky ancestors.</li>
<li><a href="#chunks">Granularity control: chunks</a>: at the leaves, then the input and the streams in chunks, at 10,000 and 100,000 elements, and the two papers this follows.</li>
<li><a href="#digging">More digging</a>: the experiments, in order.</li>
<li><a href="#method">How this was made</a>.</li>
</ol>

<h2 id="answers">0. Three questions, answered</h2>
<p><b>Re-sorting through the DCG and maintaining a sorted structure are different problems. A re-sort pays for the difference between two from-scratch traces, and merge sort’s trace changes in a fraction of n places when an edit moves the top of its division: that, not the √n lower bound, is why its root is linear. The lower bounds price canonical structures, which reuse across runs requires; treaps escape them in expectation, through the hash, and AVL and red-black trees escape them by not being canonical, which only a maintained structure may do.</b> Matthew, at the end of the day: “I’m trying to understand the conclusions from today”, with three questions, answered here in his order.</p>
<ol>
<li><b>Is re-sorting via the DCG a different problem from maintaining a sort? Yes.</b> Maintaining a sort is the dictionary problem the papers in section 7 bound: a structure that owns its state and takes insertions and deletions. Re-sorting computes a function of the input again, reusing the last run where it can, so an edit costs at least the distance between the old run’s trace and the trace a run from scratch on the new input would build (section 8). Measured: the maintained treap deletes any element of 1,000 with {tbv("element", 1000, "del_r", "{:.1f}")} node reads and {tbv("element", 1000, "del_w", "{:.2f}")} writes on average, and its root with {tbv("element", 1000, "root_dr")} reads and {tbv("element", 1000, "root_dw")} writes; every re-sort changes {ROOT1K} nodes for the root’s removal (section 6¾).</li>
<li><b>Why does re-sorting via the DCG cost a fraction of n at the root? Trace instability, not the lower bound.</b> Removing the element at the top of the division moves the cut, a fraction of n elements change subproblem, and every sorted run and merge above them differs from the last run’s; change propagation cannot do better than that difference. The balanced sorts show it at their own top cut, too: at 100 elements, removing it (position 68) changes {CUT68.get("balanced", ("…",))[0]} nodes (balanced), {CUT68.get("balanced-cartesian", ("…",))[0]} (balanced, cartesian) and {CUT68.get("balanced-treap", ("…",))[0]} (balanced treap union). The lower bounds enter more narrowly. Reuse across runs matches a run that started over, so every structure in the trace must be canonical, a function of the input and not of the edits that led to it; and for a deterministic canonical representation of a sorted set, search or update costs Ω(n<sup>1/3</sup>) in the worst case (Andersson and Ottmann), Θ(√n) for a binary search tree (Sundar and Tarjan). So a re-sort whose output is a canonical, searchable, balanced tree cannot promise O(log n) updates in the worst case, however stable its trace. A sorted list escapes the bound by its O(n) search: it changes in O(1) cells a deletion, and the cost is in the merges above it. I first answered this question as if the lower bound were the reason; it is not.</li>
<li><b>How do treaps and other search trees get around the bound? Treaps through randomness, in expectation; AVL and red-black trees by not being canonical.</b> A treap’s shape is canonical given its hash, and its O(log n) holds in expectation over the hash, for edits chosen without looking at it; with a fixed, public hash, keys whose priorities rise with the key make it a path, Θ(n), worse than √n (section 7). AVL and red-black trees give a deterministic O(log n) worst case because their shape depends on their history, which the bounds allow and a run from scratch cannot match: usable for a structure that is maintained, never for one a re-sort must rebuild the same.</li>
</ol>
<p><b>And a fourth result, from the afternoon: the linear case can be removed inside the DCG.</b> Matthew’s sticky ancestors (section 9, ^ticket(992)) keep a high gap’s node when its element is removed, so a removal never moves the top of the division: removing the root’s element at 1,000 elements falls from {ROOT1K} changed nodes to {stv(min(v for v in (stk_root(1000, st) for st, *_ in SORTS) if v is not None) if STK else None)} to {stv(max(v for v in (stk_root(1000, st) for st, *_ in SORTS) if v is not None) if STK else None)}, while the structure stays a function of its input, now including which high-level elements have come and gone. Measured as the repair’s own work at every position of inputs from 50 to 1,000 (section 10), the worst removal for the inductive sort stops growing with sticky ancestors ({rpv(4, 1000, "inductive", "max")} at 1,000, against {rpv(0, 1000, "inductive", "max")} without). Inserting such an element still reshapes the top (section 9).</p>
<p class="note">Removals at positions chosen without regard to levels cost the re-sorts {M100} nodes on average at 100 elements and {M1K} at 1,000, {RATIO} as much for ten times the input: logarithmic growth in expectation fits; linear would be about 10×. 30 positions at 100 and 20 at 1,000; the cost is heavy-tailed (an element of level L costs about 2<sup>L</sup>), so these means are rough (section 6¾).</p>

<h2 id="stuck">1. Where Fumola got stuck</h2>
<p><b>Two limits, one cause: the tree’s shape is a single draw, so its root split can be very uneven, and the lazy mergeSort’s merge network is that tree, so an edit near the root disturbs the largest merges.</b></p>
<ul>
<li><b>Uneven splits.</b> A level tree is a treap over the gaps between elements: the gap with the highest level is the root, and so on down. Its depth is logarithmic in expectation, but its root split is uniform: one side may hold 2 elements and the other 126. Measured at seed 10 (2026-09-09): with positional symbols the root split was 2:62, 2:126 and 2:254 for 64, 128 and 256 elements; with symbols carrying entropy, the root sat at position 84 for every size from 128 up, so the split grew more lopsided as the sequence grew. In Fumola the levels come from the symbols (<code>Prim.symbolLevel</code>), deterministically, so a bad draw is permanent: there is no averaging over draws, only one.</li>
<li><b>An unstable top.</b> The lazy mergeSort sorts each subtree and merges the two, so its merge network is the level tree. The top merge does work in proportion to its smaller side, and an edit that changes the gaps near the root reshapes the top merges, which carry the most elements. Three namings were tried (fumola#92): <code>#inductive</code> (by the tree node), <code>#pathwise</code> (by its address) and <code>#cartesian</code> (by the pair of cells compared). For one removal at 1,000 elements, inductive left 1,741 nodes unmatched, cartesian 831, pathwise four to five times inductive at the root; removals at the leaves cost the same under all three. None reached sublinear change for edits near the root. As Matthew recalls, eager variants did not remove the instability either.</li>
<li><b>Where that left it.</b> Matthew’s judgement then (2026-09-09): “we need an alternative to these levelTrees for mergeSort to have a hope”, pointing to rake-and-compress contraction (balanced by construction) and to naming each merge by what it covers rather than where it sits. Those numbers were a specification for Fumola’s repair (its issue #22), not measurements of it.</li>
</ul>

<h2 id="arrays">2. Arrays at the leaves</h2>
<p><b>Yes: cut the level tree at a threshold k, so that only the gaps of level k or more are nodes, and each run of elements between them is one array.</b> The cut points are chosen by the contents, as the shape is, so the structure stays a function of the sequence and not of its history: this is content-defined chunking, as rsync and Merkle search trees (Prolly trees, in Noms and Dolt) use it. With levels drawn as Fumola’s are (each level up half as likely), the arrays hold about 2<sup>k</sup> elements on average and the tree has about n / 2<sup>k</sup> nodes, so the pointers’ overhead falls by that factor: at k = 5, about 32 elements an array and one node per 32.</p>
<figure class="fig">{FIG1}
<figcaption>Figure 1. A level tree cut at a threshold, with made-up levels: the gaps at or above it are the tree, each run below it one array. An edit inside a run changes that array only, unless the new gap’s level reaches the threshold, which splits the run there.</figcaption></figure>
<ul>
<li><b>An edit stays local.</b> Inserting an element copies its array (about 2<sup>k</sup> elements) and, if the new gap reaches the threshold, splits it in two; removing one may join two arrays. Above the arrays the tree changes as a level tree does, along one path.</li>
<li><b>The cost to watch: very long runs.</b> A run’s length is geometric, so some arrays are several times 2<sup>k</sup>, rarely much more; a cap that cuts a run at a fixed length would bring history back in (the cut would depend on where the run began). Better to let the levels decide and measure the tail.</li>
<li><b>How our Seq prototype differs.</b> ^ticket(846)’s Seq has array views at its leaves but chooses where one leaf ends by what fits (“a small leaf goes into the edge leaf when both fit in 32”), which depends on the edits’ order: fast, but not reusable across rebuilds. The threshold makes its leaves content-defined.</li>
</ul>
{pre(SEQ)}

<h2 id="levels">3. Levels without symbols</h2>
<p><b>Hazel has no symbols, but it has hashes of values: a gap’s level can be the hash of the elements on either side of it, a few of them, which keeps the shape a function of the contents and an edit’s effect local.</b></p>
<ul>
<li><b>From the elements.</b> Hazel’s values have structural hashes already (the Merkle hashes of #2673 and #2661). A gap’s level from a hash of the element after it alone fails on repeats: a run of equal elements gets equal levels, and equal levels make a spine, the same pathology as Fumola’s positional symbols. A hash of a small window (say the w elements ending at the gap) fixes ordinary repeats, and an edit then changes the levels of the next w gaps only.</li>
<li><b>Runs of identical windows.</b> A sequence of a thousand zeros still gives identical windows. One remedy: within a run of identical windows, mix in the position counted from the run’s start, which is also content-determined (it changes only when the run changes). Another: accept a spine there, but keep runs in arrays (section 2), where a spine costs nothing because there are no nodes.</li>
<li><b>From a generator.</b> Levels from a counter’s hash or a random draw, as ^ticket(846)’s prototype does, are balanced in expectation and cheap, but two equal sequences built differently get different shapes, so a cached result for one is no use for the other. Matthew’s wish, a generator determined by the elements, is the windowed hash above: it is a generator seeded by the content.</li>
</ul>

<h2 id="ops">4. Random access, split and concat in sublinear time</h2>
<p><b>With each node caching the size beneath it, finding the i-th element is a walk down one path, and split and concat each touch one path; with arrays at the leaves, each also copies at most the array where it cuts.</b></p>
<ul>
<li><b>at(i):</b> down by the sizes, O(depth) nodes, then an index into an array. Depth is logarithmic in expectation, and section 6’s balanced choice would make it logarithmic always.</li>
<li><b>split(i):</b> a treap’s split, along the path to i, rebuilding that path’s nodes; the levels fix the result’s shape, so no rotation is needed. The array at i is cut in two (copied, or shared as two views of one array, as the prototype does).</li>
<li><b>concat(a, b):</b> Pugh and Teitelbaum’s append (already written in levelTree.fumola, Figure 5.3 of their paper), which walks the right spine of a and the left spine of b, comparing levels; the new gap’s level is that of the windows across the join.</li>
<li><b>Measured so far</b> (^ticket(846), JavaScript, laptop): insert anywhere 0.7 to 1.7 µs from a thousand to a million elements (a copied array, 13 ms at a million), append 0.3 µs, get 0.5 µs (an array, 40 ns), a full walk at a million 3.3 ms (an array, 0.64).</li>
</ul>

<h2 id="transfer">5. What else transfers to Hazel and hazel-jit</h2>
<p><b>Most of Fumola’s level-tree work transfers as it is: the content-determined shape, the append and merge algorithms, demand-driven subtrees, the namings as reuse experiments, and the tools that measure what an edit changes.</b></p>
<ul>
<li><b>Names become hashes.</b> Fumola names a thunk by a symbol; Hazel’s incremental evaluator recognizes an unchanged expression by its hash (#2673). A subtree’s hash, made from its children’s, is its name: equal subsequences share one.</li>
<li><b>The algorithms.</b> append, merge (the union of two treaps in the order their levels ask), fromList, the metrics (depth, root split) and the scene drawings, all in levelTree.fumola.</li>
<li><b>Demand.</b> Fumola’s lazy subtrees (a thunk per subtree, forced as needed) map to Hazel’s lazy forms where it has them, and in hazel-jit to a leaf array made when first read.</li>
<li><b>The experiments.</b> The three namings and the two-run node diff (one edit, count what is unmatched) are a ready instrument for any new structure: run them on the threshold tree and on section 6’s split.</li>
<li><b>In hazel-jit.</b> Lists are already cells ending in array segments, so a page’s array crosses with no copy (^report(54)). A Seq would generalize the segment into a tree of segments: a page’s array is a Seq of one leaf, still with no copy.</li>
</ul>

<h2 id="mergesort">6. mergeSort with a balanced split</h2>
<p><b>Matthew’s idea, split the level tree into two halves of about equal size before recurring, does give a balanced merge network; whether it is stable depends entirely on where the cut is chosen. Cut at the middle index and one insertion moves every cut to its right, so nearly every subproblem changes; cut at the highest-level gap in the middle third and the cuts are the contents’ choice, so an edit moves only the cuts near it.</b></p>
<figure class="fig">{FIG2}
<figcaption>Figure 2. Three rounds of cuts before and after one insertion at position 5. By the middle index (top two rows), every cut to the right of the insertion moves by one, so every subproblem there gains one element and loses another. By the highest gap in the middle third of each subproblem (bottom two rows), the cuts stay on the same gaps unless the insertion lands near one. Made-up levels, those of Figure 1.</figcaption></figure>
<ul>
<li><b>Balanced, by construction.</b> A cut in the middle third leaves each side with a third or more, so the depth is at most log<sub>3/2</sub> n, about 1.7 log<sub>2</sub> n, always, not in expectation; and the merges at each depth are of similar sizes. This is the balance Fumola lacked, without rake-and-compress.</li>
<li><b>Stable, if the cut is a gap’s own choice.</b> An insertion changes its own subproblem at each depth (one per level of recursion, O(log n) in all) and moves a cut only if it lands in that subproblem’s middle third and outranks its highest gap, or if the third’s ends, which move with the size, pass over the highest gap. The second is rare when levels are spread; measuring how rare is the first experiment.</li>
<li><b>Naming the split path.</b> Name each split by its cut gap’s own name (in Fumola its symbol; in Hazel the hash of the window at it), and each sort and merge by the split it belongs to and its side. That is content-based, like <code>#cartesian</code>, and unlike <code>#pathwise</code> it survives shape changes elsewhere. The calling context (which strategy, which round) can be added as a tag, but should not be the name’s only part.</li>
<li><b>The root, then.</b> With these cuts the top merge is not special: an edit near the old tree’s root changes one subproblem per depth like any other edit. The merges along that path still produce new streams after the edit’s position (merge is a stream, and its suffix changes), so the cost of one edit is the sum, over its O(log n) subproblems, of what each merge must redo past the change; with lazy merges forced only as far as demanded, that may be sublinear, and with full demand it is O(n) in the worst case, as any sorted output is. Measuring it is the second experiment.</li>
<li><b>Arrays at the bottom.</b> Below the leaf size, sort the array in place (a Fumola builtin, as Matthew suggests, or JavaScript’s own sort in hazel-jit), and name the sorted array by the leaf’s hash.</li>
</ul>
{pre(SPLIT)}

<h2 id="run">6½. Experiment 1, run: the split’s stability</h2>
<p><b>Cut by the highest gap in the middle third, one insertion changes about 10 to 14 of mergeSort’s subproblems at 1,000 to 10,000 elements, and the merging to redo stays at about twice the input; cut by the middle index, it changes about 2,000 at 10,000 elements, growing with n; today’s level-tree recursion changes few subproblems, but they are deep and uneven, so its redone merging grows with n (2.9 to 4.0 times the input).</b></p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">rule</th><th>depth, 1,000</th><th>changed, 1,000</th><th>work, 1,000</th><th>depth, 10,000</th><th>changed, 10,000</th><th>work, 10,000</th></tr></thead><tbody><tr><td class="l">tree (the highest gap)</td><td>20</td><td>12.1</td><td>2.9</td><td>33</td><td>17.9</td><td>4.0</td></tr><tr><td class="l">median (the middle index)</td><td>7</td><td>122</td><td>4.9</td><td>11</td><td>2041</td><td>7.1</td></tr><tr><td class="l">third (the highest gap in the middle third)</td><td>11</td><td>9.9</td><td>2.1</td><td>15</td><td>13.6</td><td>2.0</td></tr></tbody></table></div>
<p class="note">One random insertion, 200 of them, mean; “changed” is the subproblems after the edit that were not there before (a run of elements, known by its first and last element and its length), “work” the sum of their lengths over n, the merging redone if every unchanged subproblem’s result is reused. Leaves of 8 or fewer. Removals at random gave the same picture; at the root’s gap, the middle third changed 17 to 41 subproblems at 10,000 (work 1.95 to 2.09), the tree 4 to 13 (1.03 to 2.36), the middle index 132 to 3,841. With levels from two elements around each gap, the same at 1,000. A model of the rules in JavaScript (085/drivers/split-stability.mjs), levels hashed as Fumola’s are distributed, ties to the rightmost gap as levelTree.fumola breaks them; not yet Fumola itself.</p>
<ul>
<li><b>What it settles.</b> The balanced split must be cut by the contents: by position it is the least stable of the three. Cut by the highest gap in the middle third, it is the most stable and the shallowest, and its redone merging is the geometric sum of one path, about 2n, whatever n is.</li>
<li><b>What it leaves.</b> About 2n of merging per edit is still linear: each changed subproblem re-merges its two sorted halves in full. Getting below it means reusing the unchanged parts of a merge’s output stream, which is what Fumola’s namings (<code>#cartesian</code> above all) were for; that is experiment 2, now on a balanced network.</li>
</ul>

<h2 id="fumola">6¾. Experiment 2, in Fumola: division, merge and naming; the treap</h2>
<p><b>In Fumola, removing the root’s symbol costs time linear in the input under every sort we have: at 1,000 elements it changes {ROOT1K} nodes, whatever the division, the merge or the naming, and the lazy treap union, whose sorted output has a canonical shape, does no better ({fmtv(TREAP_ROOT)}). A removal at a position drawn without regard to levels costs {M100} nodes on average at 100 elements and {M1K} at 1,000, {RATIO} as much for ten times the input.</b> Matthew, on the 2,171 of the best sort at the root: “2,171 at size 1,000 is not a good number.” It is not, and section 6½’s model said why: each changed subproblem re-merges in full.</p>
<ul>
<li><b>Three axes, independent.</b> Matthew: “it seems like the ‘balanced’ vs ‘not balanced’ choice could be orthogonal to the merge naming strategy?” It is: a sort here is a division (how the input is cut into subproblems), a merge (what combines two sorted halves, and what it returns), and a naming (what the merge’s nodes are called), and each combines with any choice of the others. They interact in one way: an inductive name carries the division inside it, as a space, so a division that moves renames everything under it; a cartesian name, the pair of elements compared, does not, since any division that keeps the input’s order compares a pair at most once, always in the same order. The seven sorts measured:</li>
</ul>
{tab_axes()}
<p><b>At the root.</b> The symbol of the highest-level gap removed (position 3 at 100 elements, 586 at 1,000); “changed” is the nodes of the second run that are new or hold something new (the diff’s notEqual and onlyRight), and the share is of all the second run’s nodes.</p>
{tab_root()}
<figure>{FIG3}
<figcaption>Figure 3. Why the root is linear, drawn with the made-up levels of Figure 1. The balanced division cuts at the highest gap in the middle third, here before element {C1_3}. Remove element {C1_3} and the cut moves to the next highest gap in the middle third, before {C2_3}, and the {MOVED3} elements between change side. Each of them leaves one subproblem’s sorted output and joins the other’s, at every level above, so the merges there have new inputs in a fraction of n places, and no naming reuses a merge whose inputs changed. The tree’s division does the same thing differently: deleting a treap’s root joins its two spines, and the subproblems along them gain or lose a fraction of n elements.</figcaption></figure>
<ul>
<li><b>The treap union, lazy (new).</b> The sorted output as a treap over the elements: keyed by the element (then its symbol, since elements repeat), prioritized by the symbol’s level, ties to the later key. So its shape, once forced, depends on the set of elements alone, as a level tree’s depends on its sequence. A union keeps the higher of the two roots as its root, splits the other treap at that root’s key along one path, and leaves both children as thunks, named by the pair of roots compared: <code>#cartesian</code> naming, for a tree. So it stays demand-driven, as the lazy stream merges are: asking for the first k elements forces the left spines it needs. It sorts correctly (a new test, <code>testTreapSort</code>, 47 of 47 passing), and at the root it changes {fmtv(TREAP_ROOT)} nodes with the tree’s division and {fmtv(BTREAP_ROOT)} with the balanced one, against {fmtv(BC_ROOT)} for the balanced, cartesian stream merge. A canonical output does not make the computation canonical: the unions of the new subproblems’ sets are new unions, whatever their results.</li>
<li><b>The eager union (September’s).</b> <code>eagerMergeSort</code>, with <code>appendSorted</code>, the treap union Fumola already had, merges as it goes and names each union by the input node it belongs to; as in September’s notes, it is the most disturbed at the root.</li>
</ul>
{pre(TREAP)}
<p><b>At random positions.</b> {NRAND[100]} positions at 100 elements and {NRAND[1000]} at 1,000, drawn uniformly (not by level), each removed alone and diffed against the run with nothing removed.</p>
{tab_random()}
<p class="note">Fumola release build, two-run node diff (<code>A.Diff.nodeValsDiff</code>), seed 10 input with positional symbols, every sort run to its last element. Each sort’s run with nothing removed, diffed against itself, has 0 changed nodes. The first balanced run did not: its cut search used <code>var</code>, and a <code>var</code> is a fresh gensym each run, so every thunk that closed over one differed from itself (Matthew: “it uses a gensym under the hood that’s always fresh … always use let”). Rewritten as a recursion over lets, its leaf removals at 1,000 fell from about 2,000 changed nodes to 44 to 502.</p>
<ul>
<li><b>What it settles.</b> Division, merge and naming are separate choices, and none of the combinations tried, the canonical treap output included, makes a removal at the root cost less than a fraction of n: the edit moves a fraction of n elements between subproblems, and every merge above them has new inputs.</li>
<li><b>What it leaves.</b> Whether the cost of an edit made without regard to levels grows like log n: an element of level L costs about 2<sup>L</sup> and has level L with chance 2<sup>−L</sup>, so the mean would be about one unit per level, as treaps and Acar’s self-adjusting sorts promise in expectation. The ratios above test that at two sizes; a third would settle it, but the diff at 10,000 did not finish in ten minutes. And for the worst case, a different kind of answer: keep the sorted treap as the maintained structure, so that an edit to the input is one insertion or removal in it, O(log n) nodes, rather than recomputing a sort.</li>
</ul>

<h2 id="balanced">7. Size-balanced trees, and what a canonical shape costs</h2>
<p><b>AVL and red-black trees are balanced by height, not size; the trees balanced by size are weight-balanced trees (BB[α]), Size Balanced Trees, scapegoat trees, Braun trees and median-split trees, and, in expectation only, treaps, skip lists and level trees. For reuse across runs a tree’s shape must be a function of its contents, and a deterministic shape costs more than log n per edit: Θ(√n) when the shape is fixed by the size alone (Snyder, 1977), Θ(n<sup>1/3</sup>) at best in any graph of bounded outdegree (Andersson and Ottmann, 1995), and Θ(√n) for a binary search tree fixed by its set (Sundar and Tarjan, 1990). Hashed priorities escape these bounds in expectation: O(log n) per update, even when restructuring a subtree costs its size (Seidel and Aragon).</b> Matthew: “what trees are ‘size balanced’ — AVL trees, and what else?”, then, of the bound I gave from memory: “Double check this — and add this discussion as section to report 85”.</p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">tree</th><th class="l">balanced by</th><th class="l">its shape is a function of</th><th class="l">update</th></tr></thead><tbody>
<tr><td class="l">AVL (Adelson-Velsky and Landis, 1962)</td><td class="l">height: the sides differ by at most one</td><td class="l">the history of operations</td><td class="l">O(log n) worst case</td></tr>
<tr><td class="l">red-black (Bayer, 1972; Guibas and Sedgewick, 1978)</td><td class="l">height: equal black nodes on every path</td><td class="l">the history</td><td class="l">O(log n) worst case</td></tr>
<tr><td class="l">B-trees (Bayer and McCreight, 1972)</td><td class="l">height: every leaf at one depth</td><td class="l">the history</td><td class="l">O(log<sub>B</sub> n)</td></tr>
<tr><td class="l">weight-balanced, BB[α] (Nievergelt and Reingold, 1972; Adams’ variant)</td><td class="l">size: each side holds at least a fraction α</td><td class="l">the history</td><td class="l">O(log n), by rotations</td></tr>
<tr><td class="l">Size Balanced Tree (Chen Qifeng)</td><td class="l">size: no subtree smaller than its nephews</td><td class="l">the history</td><td class="l">O(log n), by rotations</td></tr>
<tr><td class="l">scapegoat (Galperin and Rivest, 1993; Andersson’s general balanced trees)</td><td class="l">size, by rebuilding a subtree that drifts past α</td><td class="l">the history</td><td class="l">O(log n) amortized</td></tr>
<tr><td class="l">Braun trees (Braun and Rem)</td><td class="l">size, exactly: left = right or right + 1</td><td class="l">the count n alone</td><td class="l">O(log n) at the low end, as an array</td></tr>
<tr><td class="l">median split (the middle index of experiment 1)</td><td class="l">size, exactly</td><td class="l">the count n alone</td><td class="l">a rebuild, O(n)</td></tr>
<tr><td class="l">treaps (Vuillemin’s Cartesian trees, 1980; Seidel and Aragon, 1996)</td><td class="l">size, in expectation</td><td class="l">the set and its priorities (a hash)</td><td class="l">O(log n) expected</td></tr>
<tr><td class="l">skip lists (Pugh, 1990)</td><td class="l">size, in expectation</td><td class="l">the set and its levels (a hash)</td><td class="l">O(log n) expected</td></tr>
<tr><td class="l">level trees (Pugh and Teitelbaum, 1989)</td><td class="l">size, in expectation</td><td class="l">the sequence and its levels (a hash)</td><td class="l">O(log n) expected</td></tr>
<tr><td class="l">B-treaps (Golovin, 2008)</td><td class="l">size, in expectation; Θ(α) keys a node</td><td class="l">the set and a hash</td><td class="l">O(log<sub>α</sub> n) nodes expected</td></tr>
</tbody></table></div>
<figure>{FIG4}
<figcaption>Figure 4. The keys 1 to 7 in two AVL trees, both valid, one for each insertion order, and in the one treap their priorities (made up here; in Fumola a symbol’s level) allow. A shape that history decides is a shape two runs can disagree on with the same contents, so neither can reuse the other’s nodes by their shape.</figcaption></figure>
<ul>
<li><b>Only canonical shapes share across runs.</b> Of the trees above, the first six take their shape from the order of operations: two runs that reach the same set by different edits build different trees, and a cache keyed by shape or by name finds nothing in common. Braun and median trees are canonical, but by position, and position is what made the middle index the least stable cut in experiment 1. The hashed ones are canonical by content.</li>
<li><b>Checked: what a deterministic canonical shape costs.</b> I first said, from memory, that Sundar and Tarjan proved about √n for unique representations of sets. Checked against Golovin’s thesis (CMU-CS-08-135, 2008, section 1.3) and Andersson’s own abstract, it is three results. Snyder (FOCS 1977) proved Θ(√n) per insertion, deletion and search, both necessary and sufficient, worst case, for a tree-like graph of bounded degree, but his “unique” means that any two dictionaries with the same number of keys have the same shape: exactly a size-balanced canonical tree. He drew the moral “for dynamic problems, avoid uniquely represented data structures”. Andersson and Ottmann (SIAM J. Computing, 1995; FOCS 1991) gave Θ(n<sup>1/3</sup>) for that size-unique case in any graph of bounded outdegree, worst case, both bounds, which, in their words, “sheds new light on previously claimed lower bounds”. Sundar and Tarjan (STOC 1990; SIAM J. Computing, 1994) gave Θ(√n) per operation for a binary search tree whose shape is fixed by its set of keys, the stronger notion, in a model like Snyder’s.</li>
<li><b>Randomness is the escape, in expectation.</b> Golovin’s answer to Snyder is randomization: bounds in expectation or with high probability. For treaps with priorities from an 8-wise independent hash, Seidel and Aragon prove (thesis, Theorem 6) an expected depth of at most 2 ln n + 1, and, the part that matters here, that if restructuring a subtree of size k costs f(k), an update costs O(f(n)/n + Σ<sub>k&lt;n</sub> f(k)/k<sup>2</sup>) in expectation: O(log n) even when f(k) is linear in k.</li>
<li><b>How a treap gets around the bound: it doesn’t, it changes what is bounded.</b> Matthew: “So, how is a Treap getting around this O(n^1/2) lower bound?” The lower bounds are worst cases over inputs for a fixed deterministic rule from set to shape. A treap with one fixed hash is such a rule, and its worst case is worse than √n: keys whose priorities rise with the key make it a path, Θ(n) per operation (Fumola met this as root splits of 2 : 254 with positional symbols, #72). Its O(log n) holds in expectation, or with high probability, over the choice of hash, for any set and any edit chosen without looking at the hash, as a hash table’s O(1) does. So a randomized canonical shape hides which inputs are bad; it does not remove them. Two consequences. Removing the root of a maintained treap stays cheap (about two rotations expected), because choosing the highest priority uses one value of the hash and the spines below depend on the others; the root was expensive only for sorts that recompute over subproblems. And Fumola’s hash is fixed and public (Rust’s <code>DefaultHasher</code>, SipHash with fixed keys); a keyed hash, a seed per program, would make the “without looking at the hash” assumption honest. A deterministic worst case needs a history-dependent tree (AVL, red-black, weight-balanced), which a sort maintained by updates can use but a from-scratch rerun cannot line up with.</li>
<li><b>What it means for mergeSort.</b> A merge over a subproblem of k elements costs about k, so f(k) = Θ(k) is our case: the expected cost of an edit over the level tree’s division is O(log n), which is what the ratios of section 6¾ test. The term f(n)/n is the root: an edit there costs n and has chance 1/n. The root removal we chose on purpose is an edit made with knowledge of the hash, the adversary these bounds exclude; making it cheap deterministically is the problem Snyder, Andersson and Ottmann, and Sundar and Tarjan price at a power of n.</li>
<li><b>B-treaps are section 2’s threshold tree, done.</b> Golovin’s B-treap is a uniquely represented, bushy treap with Θ(α) keys a node: lookup, insertion and deletion touch O(log<sub>α</sub> n) nodes in expectation, and its depth is O(log<sub>α</sub> n) with high probability. It is the analysis our arrays at the leaves need, for blocks of a size chosen in advance; the content-defined chunks of section 2 differ in letting the hash choose where a block ends.</li>
</ul>
<p class="note">Sources: Daniel Golovin, Uniquely Represented Data Structures with Applications to Privacy, CMU-CS-08-135, 2008, section 1.3 (Snyder; Andersson and Ottmann; Sundar and Tarjan; history independence), section 4.5 and Theorem 6 (Seidel and Aragon’s treap properties), section 5.5 and Theorem 16 (B-treaps); Arne Andersson’s abstracts of New Tight Bounds on Uniquely Represented Dictionaries and Faster Uniquely Represented Dictionaries. Sundar and Tarjan’s and Snyder’s papers themselves were not read (the copies found refused the fetch), so their results are as Golovin states them. The years and the update costs of the first nine trees in the table are from memory, not checked.</p>

<h2 id="two">8. Two problems: maintaining a sorted structure, or sorting again</h2>
<p><b>Maintaining a sorted treap and re-sorting incrementally differ in what an edit must reproduce. A re-sort reaches the new state by running a sort from scratch again, reusing only the steps whose inputs did not change, so an edit costs at least the distance between the old and new runs’ traces: every intermediate result the sort builds. A maintained structure reaches the new state by an edit chosen for the change, so an edit costs at least the distance between the old and new stored states, and the designer chooses both the state and the edit. Merge sort’s trace holds a sorted copy of every subproblem, and an edit that moves the division changes them in a fraction of n places; a treap’s state is only its output, each node holding just its children’s pointers, and deleting even its root moves about two of them.</b> Matthew: “I’m still trying to understand why the maintenance problem is fundamentally harder when we don’t control the structure internally ourselves, which seems to be the key difference.” Then: “I don’t think ‘by key’ vs ‘by position’ is the main difference, is it?” It is not; the first draft of this section said it was.</p>
<figure>{FIG5}
<figcaption>Figure 5. One removal, made-up elements. Top two rows: the input by position, cut at its top gap; removing element 8, the cut’s own element, moves the cut, and {", ".join(map(str, MOVED5))} change side. Third row: the top merge’s output in the run before and the run after differs at each element that changed side, scattered through the output, and so does every merge above a subproblem they joined or left: the distance between the two traces. Bottom row: what a maintained treap changes when 8 is deleted: the right spine of its left subtree and the left spine of its right subtree rejoin, pointers near 8 and nothing else.</figcaption></figure>
<div class="wrap"><table class="nums"><thead><tr><th class="l"></th><th class="l">re-sorting incrementally (change propagation)</th><th class="l">maintaining a sorted structure</th></tr></thead><tbody>
<tr><td class="l">the program</td><td class="l">a sort written for one run, from scratch; the runtime reuses what it can of the last run</td><td class="l">a data structure with an operation for each kind of edit</td></tr>
<tr><td class="l">what an edit must reproduce</td><td class="l">the trace a run from scratch on the new input would build: every intermediate result</td><td class="l">a stored state the designer chose, and only that</td></tr>
<tr><td class="l">the floor on an edit’s cost</td><td class="l">the distance between the two runs’ traces (trace stability)</td><td class="l">the distance between the two stored states</td></tr>
<tr><td class="l">the intermediate state</td><td class="l">a sorted copy of each subproblem: its size is the subproblem’s</td><td class="l">none; the output’s nodes hold O(1) each, their children by pointer</td></tr>
<tr><td class="l">must runs line up?</td><td class="l">yes: reuse matches a run that started over, so the shapes must be canonical, and section 7’s bounds apply</td><td class="l">no: nothing is rebuilt, so the shape may depend on history (AVL, red-black) and have a deterministic worst case</td></tr>
<tr><td class="l">one removal, measured</td><td class="l">at a leaf, small; at the input’s top, a fraction of n (section 6¾)</td><td class="l">O(depth) reads and about two node writes expected, at any position</td></tr>
</tbody></table></div>
<ul>
<li><b>Not position against key.</b> Two cases rule it out. Maintaining a structure organized by position is cheap: an edit to the input’s own level tree is a treap deletion over its gaps, O(log n) even at its root. And a re-sort organized by key is still linear at its top: quicksort with the highest priority as its pivot recurses over key ranges, and removing that pivot makes the next one re-partition every element. In merge sort the positions show up only because its intermediate results are sorted copies of position ranges; what costs is that they are copies, rebuilt whenever a run from scratch would build them differently.</li>
<li><b>Why control is the difference.</b> Under change propagation the program’s whole trace is the structure being maintained, and a run from scratch on the new input decides what it must become; the program cannot choose a cheaper restructuring that leaves it different. A maintainer owns its state: it keeps what it needs and no more (the output, not every subproblem’s sorted copy), and it chooses the edit (rejoin two spines, not re-merge). Moving a subtree of any size is one pointer to it, where in a trace it is every result computed over it.</li>
<li><b>Why a re-sort must be canonical and a maintained one need not be.</b> Reuse across runs matches names and values from a run that started over, so every intermediate structure must come out the same whatever the history: section 7’s bounds then say a deterministic shape costs a power of n, and hashing gets O(log n) only in expectation. A maintained structure is never rebuilt, so its shape may depend on its history: an AVL or red-black tree gives a deterministic O(log n) worst case per edit, which no canonical structure can.</li>
<li><b>A re-sort can do as well only if its trace is as small.</b> A sort whose trace were just the treap it builds would re-sort as cheaply as a treap is maintained. Building one by insertion keeps every intermediate version in the trace; building one by quicksort keeps every partition. So the sort with the cheap update is the one that stops being a sort run again and becomes the structure edited: Treap.fumola, next.</li>
<li><b>What it means for Hazel.</b> An incremental evaluator running user code is the re-sorting problem: it reuses the user’s sort, and the sort’s trace is the user’s. A builtin <code>Seq.sort</code> could instead return a maintained sorted structure, as a database keeps an index rather than sorting a table again, and turn each edit of its input into an insert or delete. The two can meet: the evaluator handles user code by change propagation, and the builtin hands it an output that an edit changes in O(log n) places. <a href="../086/">^report(86)</a> takes this up for livelits: a livelit owns its edits, so it can keep such an index beside the AST and offer it to programs as queries (<a href="../086/#queries">its section 6</a>).</li>
</ul>

<p><b>Measured: the maintained treap (Fumola, collections/Treap.fumola, new). Built from 1,000 elements, it deletes any one of them with {tbv("element", 1000, "del_r", "{:.1f}")} node reads and {tbv("element", 1000, "del_w", "{:.2f}")} writes on average, at most {tbv("element", 1000, "del_wmax")} writes, and its root with {tbv("element", 1000, "root_dr")} reads and {tbv("element", 1000, "root_dw")} writes, when each element’s node is one cell; named by content, as a Merkle tree, a deletion renames the path above the change, {tbv("content", 1000, "del_w", "{:.2f}")} writes on average.</b> Matthew set the engineering problem: “The challenge here isn’t picking the best naming idea – it’s engineering the code so that we can fairly compare all possible choices, without duplicating any code or imposing some hidden cost to its stability.” So the module is written once, insert, delete, join and the builds, and a node is written in one function, where the naming is chosen:</p>
{pre(MAKE)}
<ul>
<li><b>What keeps the comparison fair.</b> The node is the same record under both namings: no field that one needs and the other pays for (a content hash stored in the node would change every ancestor’s value under <code>#element</code> too, which is the hidden cost Matthew warned of). The naming is read from a cell with <code>peek</code>, which records no dependency, and nothing in the module is a thunk, so no closure carries the choice into a value. A node whose children did not change is not written under either naming. Reads and writes are counted in one place each.</li>
<li><b>What is checked.</b> A new test, <code>testTreapCanonical</code>, under both namings, for 1 to 36 elements: built forwards and backwards, the same tree; in order; and every third element deleted, the tree that building without it gives (48 of 48 Fumola tests pass). The bench deletes each element of the input and inserts it back, and every 50th time, and for the root, checks the tree is exactly its old shape again.</li>
<li><b>Insertion writes more than deletion, the same way under both.</b> An insertion rotates the new node up, and each rotation writes the rising node again, so a node that rises k levels is written k times where once would do: a cost to remove, shared by both namings.</li>
</ul>
{tab_treap()}
<p class="note">Each position of the input (seed 10, positional symbols; for #content at 1,000, 250 positions drawn at random, since every position took longer than the run’s limit) deleted and inserted again, one at a time, on the tree built from all of them; reads and writes are Treap’s own counters (a write is a put of a named node, a read a dereference). Priority is the symbol’s hash, <code>Prim.symbolHash</code>, so ties do not occur in practice; the root is the element of highest priority (a different element from the level tree’s root). Fumola branch <code>exp/990-balanced-split</code>; <code>tools/treap-update-bench.py</code>; release build, one run at a time.</p>


<h2 id="sticky">9. Sticky ancestors: history kept on purpose</h2>
<p><b>Matthew’s sticky ancestors keep the top of the level tree when an element is removed, and with them removing the root’s element stops being the expensive edit: at sticky level 4 it changes {stv(stk_root(100, "inductive"))} nodes of the lazy inductive mergeSort at 100 elements, against {stv(root_changed(100, "inductive"))} without, and {stv(stk_root(1000, "inductive"))} at 1,000, against {stv(root_changed(1000, "inductive"))}. The price is history: the top depends on every element ever present above the sticky level, and inserting such an element still reshapes it.</b> Matthew: “how about this idea for our level trees — ‘sticky ancestors’ … When we remove an element from the levelTree, we do not remove the sticky nodes, just the ‘normal’ node and its leaf.” And: “I think it folds in what I’m learning about the need for some ‘history’ to leak into the maintenance structure, but isn’t breaking out of the ‘trace stability’ idea or the DCG idea.” (^ticket(992).)</p>
<figure>{FIG6}
<figcaption>Figure 6. Figure 3’s input and its top cut, with sticky ancestors. Element 10’s symbol has a sticky level, so it enters as two cells: a placeholder carrying its symbol, whose gap is the sticky node and whose leaf is empty (∅), and the element itself under the derived symbol 10(1), whose level is normal. Removing element 10 removes its own cell; the placeholder keeps the gap, the cut stays where it was, and no element changes side, where in Figure 3 six did.</figcaption></figure>
<ul>
<li><b>What “level 4” means: a threshold on the levels.</b> A symbol is sticky when its level, <code>Prim.symbolLevel</code>, is at or above a threshold; nothing about the tree’s shape enters it. Levels are large numbers because Fumola packs four geometric samples of the symbol’s hash into one, six bits each, the first in the top field (the root at 1,000 has level 2,121,729). The threshold here is the level 1,048,576, which is 4 × 2<sup>18</sup>: every level at or above it has 4 or more in its top field, so “level 4” names it by that field. About 1 symbol in 16 reaches it: 3 of 100, 58 of 1,000.</li>
<li><b>How it is built.</b> Two thresholds on the levels: below the low one, arrays (section 2, not yet built); at or above a much higher one, the sticky level, gaps that stay. An element whose symbol S is sticky enters the input as a placeholder carrying S and itself under the first of S(1), S(2), … whose level is normal (Matthew wrote S-1, S-2; in Fumola <code>-</code> on number symbols is subtraction, so the derivative is an application). The level tree is built from that input as before; a leaf is made in one place, and a placeholder’s leaf is empty. Removing an element removes its own cell. The sticky level is a cell read with <code>peek</code>, absent by default: unset, the benches generate byte-identical programs, and the inductive sort at 100 elements, position 68 removed, still changes exactly the nodes it did.</li>
<li><b>Why removals get cheap.</b> No removal moves a gap at the sticky level, so the merges above the sticky level keep their subproblems, each losing one element at most, which costs a merge O(1) changed cells with good naming. What a removal can reshape is the normal tree between two sticky gaps, a run of about 2<sup>L</sup> elements at sticky level L. So we expect a removal to cost about 2<sup>L</sup> plus the depth, wherever it is, rather than a fraction of n at the top; the table below tests it at two sizes.</li>
<li><b>It stays inside the DCG and trace stability.</b> The structure is still a function of its input; the input now includes the placeholders, a record of the sticky elements ever present. A run from scratch over that input builds the same tree, and the two-run diff measures the same thing as before. What leaks in is exactly the history Matthew named: which high-level elements have come and gone.</li>
<li><b>What it does not fix: insertion at the top.</b> Inserting an element with a sticky symbol adds a sticky gap, and a new high gap reshapes the top as a treap insertion does, so the merges above it get new subproblems: the insertion of a sticky element is now the expensive edit, where the removal was. It happens to about 2<sup>−L</sup> of insertions. Measured as the removal of the root’s element together with its placeholder (the same two runs, read in reverse), at sticky level 4 it changes {ins_rng(100)} nodes across the seven sorts at 100 elements and {ins_rng(1000)} at 1,000, against {ROOT100} and {ROOT1K} for the root’s removal without sticky ancestors (section 6¾).</li>
<li><b>The other route, for livelits.</b> Sticky ancestors keep the work inside the DCG, for any code over the sequence. A livelit, which owns its edits, can instead keep an index beside the AST and update it per action: <a href="../086/#routes">^report(86), section 8</a>.</li>
<li><b>What it costs to keep.</b> Placeholders accumulate as sticky elements come and go: at level 4, the input of 1,000 has {stv(58)} of them, and churn adds more. Removing a placeholder is the old expensive removal, so compaction is a batch operation to schedule, as a log-structured store compacts its tombstones. Section 7’s bounds still hold: the structure escapes them by depending on history, the way an AVL tree does, but keeps a run from scratch able to reproduce it, because the history is in the input.</li>
</ul>
{tab_sticky()}
<p class="note">“changed” as in section 6¾ (notEqual plus onlyRight of the two-run diff), seed 10, positional symbols; sticky level 4 (a first level sample of 4 or more: 3 of 100 elements, 58 of 1,000), except the last column, level 3, at which position 68, the balanced division’s top cut at 100, is sticky. Random positions are the same draws as section 6¾’s (30 at 100, 20 at 1,000). Fumola branch <code>exp/990-balanced-split</code> at 69f9ca0, <code>STICKY=L tools/sort-diff-sweep.py</code>; results in <code>085/data/sticky-992.txt</code>.</p>

<h2 id="repair">10. Repairs, measured: every removal, inside a scratch</h2>
<p><b>Measured as the repair’s own work, not as the difference between two runs, a removal at the root of 1,000 elements costs the lazy inductive mergeSort {rpv(0, 1000, "inductive", "root")} evaluations without sticky ancestors and {rpv(4, 1000, "inductive", "root")} with them; the worst removal of all 1,000 costs {rpv(0, 1000, "inductive", "max")} and {rpv(4, 1000, "inductive", "max")}.</b> Matthew pointed to the primitive that makes this cheap to measure: “it may help for your experiments to know about the primitive for snapshoting a DCG, doing some work with it, then recovering the snapshot and discarding (in a pure way) the first history and replacing it with something different.” It is <code>A.scratch</code> (Fumola edc7720, <code>prim "adaptonScratch"</code>): it runs a thunk on a branch of the graph, keeps the value it returns, and puts the whole state back.</p>
<ul>
<li><b>What it shows.</b> Without sticky ancestors the worst removal is the root’s, and it grows with the input: for the inductive sort {rpv(0, 50, "inductive", "max")} at 50 elements, {rpv(0, 1000, "inductive", "max")} at 1,000, linear. With them at level 4, the inductive and cartesian sorts’ worst removal stops growing: {rpv(4, 200, "inductive", "max")} at 200, {rpv(4, 1000, "inductive", "max")} at 1,000, about what a normal subtree of 2<sup>4</sup> elements and the path above it cost. The treap union’s worst grows slowly ({rpv(4, 1000, "treap", "max")} at 1,000), and the eager union’s still grows ({rpv(4, 1000, "eager", "max")}): an eager union rebuilds tree structure along whole spines, which sticky gaps do not stop. The mean grows gently either way ({rpv(0, 50, "inductive", "mean", "{:,.0f}")} to {rpv(0, 1000, "inductive", "mean", "{:,.0f}")} without, {rpv(4, 50, "inductive", "mean", "{:,.0f}")} to {rpv(4, 1000, "inductive", "mean", "{:,.0f}")} with), and the best stays between 13 and 31.</li>
<li><b>How the bench uses it.</b> The sort is built once. For each position, inside a scratch: remove the element’s cell from the input, force the output, so that realignment repairs what the removal reached, read the repair’s counters, and check the output against the input’s elements sorted; then the scratch puts the graph back for the next position. So every position is measured, not a sample, and a removal costs its repair, not a rebuild. Work is the repair’s fresh evaluations (thunks new, or put again with a new body) plus its re-evaluations (repairs that could not realign).</li>
<li><b>Checked.</b> {RP_COUNT:,} repairs, {RP_WRONG if RP_WRONG is not None else "…"} with a wrong output.</li>
<li><b>Which sorts.</b> All seven. The four that follow the level tree’s division, and the three that divide by size (section 6¾), which once took the input’s length as an argument fixed when they were built. Now that length is the level tree’s size, kept at each node through <code>reduce_</code> as the merges are (<code>levelTree.treeSize</code>), so a removal changes the sizes on its path only, O(log n) cells, and the sort sees the new length (^ticket(995)).</li>
<li><b>Dividing by size, repaired.</b> Without sticky ancestors it lowers the worst removal, which is still the root’s and still linear: {rpv(0, 1000, "balanced-cartesian", "max")} evaluations for the balanced cartesian sort at 1,000 against the inductive sort’s {rpv(0, 1000, "inductive", "max")}. But every removal now changes the length at the top, so each re-runs the cuts on its path: the mean removal costs {rpv(0, 1000, "balanced", "mean", "{:,.1f}")} against the inductive sort’s {rpv(0, 1000, "inductive", "mean", "{:,.1f}")}. With sticky ancestors at level 4 the worst nearly stops growing, as expected (sticky gaps become the cuts and no removal takes one): {rpv(4, 500, "balanced-cartesian", "max")} at 500, {rpv(4, 1000, "balanced-cartesian", "max")} at 1,000; but it stays above the level-tree sorts’ {rpv(4, 1000, "inductive", "max")}, and the mean stays about twice theirs. Divided by size, the treap union costs most: {rpv(4, 1000, "balanced-treap", "max")} at worst with sticky ancestors. So sticky ancestors on the level tree’s own division remain the cheapest repair measured here.</li>
</ul>
{('<figure>' + FIG7 + '<figcaption>Figure 7. Runs from scratch. Left: the graph each sort builds, in nodes per element, by input size; flat lines are linear growth. Right: the placeholders sticky ancestors add to the input at level 4, against the n/16 the level’s odds predict.</figcaption></figure>') if HAVE7 else ''}
{('<figure>' + FIG8 + '<figcaption>Figure 8. One removal, repaired: the work for the worst, the mean and the best position of each input, by input size, one chart per sort, without sticky ancestors (solid) and with them at level 4 (dashed). A line that rises with the input as fast as the input does is linear; a flat one is constant.</figcaption></figure>') if HAVE8 else ''}
{tab_repair()}
<p class="note">Fumola branch <code>exp/990-balanced-split</code> at 6694a3f (the four level-tree sorts) and f36778b (the three balanced ones, run in parts by <code>tools/repair-table.py</code>), <code>tools/repair-sweep.py &lt;sort&gt; &lt;size&gt; all</code>, with <code>STICKY=4</code> for the sticky rows; seed 10, positional symbols; “root” is the element whose gap is highest (position 3 at 100, 586 at 1,000), and the other columns cover every other position. Results in <code>085/data/repair-992.txt</code> and <code>repair-995.txt</code>.</p>

<h2 id="chunks">10½. Granularity control: chunks</h2>
<p><b>Cut by the elements’ symbols, chunks make the graph’s size a matter of the number of chunks, not of elements, and keep a removal’s repair to a few dozen evaluations. With the input and the sorted stream both in chunks, 100,000 elements at K = 9 sort into a graph of {strv(100000, 9, "nodes")} nodes, about {(STREAMS[("inductive", 100000, 9)]["nodes"] / STREAMS[("inductive", 100000, 9)]["chunks"]) if ("inductive", 100000, 9) in STREAMS else 0:.0f} a chunk, and a removal costs {strv(100000, 9, "mean")} evaluations on average and {strv(100000, 9, "max")} at most, at 10,000 elements and 100,000 alike. The price is in the work each evaluation does: a chunk’s worth of merging, so a removal re-merges {strv(100000, 9, "emean")} elements at K = 9, more than one chunk per level of the tree, an open question.</b> Matthew named the problem: “the challenge for this approach is getting coarse grained DCGs to be stable for small changes (let’s call it granularity control …)”, and “the chunks represent decisions about coarse vs fine-grained DCGs”. First chunks at the leaves only (Figure 9, Table 10), then the input and the merges’ streams in chunks too (Figure 10, Table 11).</p>
<ul>
<li><b>What a chunk is.</b> <code>reduceChunked_</code> walks the level tree as <code>reduce_</code> does, but a subtree whose highest gap is below level K (the level’s first geometric sample, as sticky ancestors count it) is not walked: its elements are collected and sorted by <code>arraySort</code>, and become a lazy list. The chunk is named by its highest gap, so removing any other element of it keeps the name. Above level K, the merges are the inductive or cartesian ones of the earlier sections, unchanged (<code>chunkedMergeSort_</code>, Fumola <code>exp/990-balanced-split</code>).</li>
<li><b>Prior work: blocks chosen by type.</b> Chen, Dunfield and Acar (“Type-Directed Automatic Incrementalization”, PLDI 2012) set the granularity of an incremental program by where a type marks data changeable: a matrix of changeable elements, <code>((int $C) vector) vector</code>, or of changeable rows, <code>((int) vector $C) vector</code>; and a blocked matrix, each m × m block one modifiable. Bigger blocks, less memory, slower updates: for a 1,000 × 1,000 product, a 1,200× speedup over a rerun with 20 × 20 blocks and 280× with 50 × 50, which still took about 300 MB. Their blocks are positional, as a matrix’s edits never shift positions; a sequence’s do.</li>
<li><b>Prior work: blocks chosen by identity.</b> Chen, Acar and Tangwongsan (“Functional Programming for Dynamic and Large Data with Self-Adjusting Computation”, ICFP 2014) chunk lists by <i>probabilistic chunking</i>: an item ends a block when the hash of its location or identifier is divisible by B, so an insertion changes only its own block (or splits it), and the boundaries depend neither on the values nor on positions. A symbol’s level reaching K is the same rule with B = 2<sup>K</sup>. Their merge sort over blocked lists, at 10<sup>7</sup> elements: 121 GB and 0.96 ms an update with B = 1, 10 GB and 3.0 ms with B = 100, 8 GB and 120 ms with B = 10,000; with fixed-size blocks, merge sort gained nothing noticeable. They do not say how a merge cuts its output into blocks.</li>
<li><b>Why chunks at the leaves were not enough.</b> Above level K every element still passed through a merge cell at each level, a chunk’s sorted list was still one cell per element, and the input was one cell per element: about five nodes an element before the sort began. Matthew: “it doesn’t make sense to measure graph nodes more until we do chunked lists/streams”. So the second half chunks everything.</li>
<li><b>Checked.</b> {CHUNK_COUNT:,} repairs, {CHUNK_WRONG} with a wrong output.</li>
</ul>
{('<figure>' + FIG9 + '<figcaption>Figure 9. Chunks at the leaves, 1,000 elements, one chart per sort, by chunk level K: the graph a run from scratch builds per element, and for one removal, repaired, the worst and the mean work, and the mean elements re-sorted (dashed). Sticky ancestors at level K + 3; past K = 5 there are none at this size.</figcaption></figure>') if HAVE9 else ''}
{tab_chunks()}
<p class="note">Fumola branch <code>exp/990-balanced-split</code>, <code>CHUNK=K STICKY=K+3 tools/repair-sweep.py chunked-inductive|chunked-cartesian 1000 100</code>: the root and 100 positions drawn at random (a fixed seed), each removal repaired inside <code>A.scratch</code> as in section 10; work is fresh evaluations plus re-evaluations; elements re-sorted is the count of elements chunks sorted during the repair. Results in <code>085/data/chunk-996.txt</code>.</p>

<h3 id="streams">Chunked input and chunk streams</h3>
<p><b>Everything in chunks: the input a list of chunks, the tree built over them, and each merge’s output a stream whose cells each hold a sorted run. At 10,000 and 100,000 elements the graph is about 15 nodes a chunk, and a removal’s repair stays between {strv(100000, 9, "mean")} and {strv(10000, 4, "mean")} evaluations on average, flat across sizes.</b></p>
<ul>
<li><b>The streams.</b> A cell of a sorted stream holds an array of (element, symbol) and one continuation. A merge takes two such streams and gives a chunk at a time, cutting its output before any element whose symbol starts a chunk at level K: the input’s rule, so a cut is where it is whatever else the merge holds (<code>chunkMerge</code>). The input is cut the same way (<code>chunkInput</code>), a level tree is built over its chunks, and a removal edits one chunk (<code>chunkRemove</code>); a sticky element’s placeholder is a chunk of its own, with no elements.</li>
<li><b>Representative sizes only.</b> Each size and K gives hundreds of chunks, a real tree for the graph to reuse, as Matthew asked (“for each param set we choose, there should be a real tree that’s tree shaped”); a million elements would take about 10 GB in Fumola, more than the laptop has. The last row of Table 11 is the degenerate case, {STREAMS[("inductive", 10000, 10)]["chunks"]} chunks, kept apart. Its removals once came back wrong when they fell in the first chunk: the sweep began its search at the list’s second cell, so those removals did nothing. Fixed (the head is now a pointer the tree reads), with a second fix it showed: each leaf chunk’s sort is now a thunk of its own whose closure holds only its chunk, so a removal at the root re-sorts the one chunk it joins, not all of them (at K=10 without sticky ancestors, 9,999 elements before, 5,405 after). Every repair in the table, {STREAM_COUNT:,} representative and {STREAM_EDGE_COUNT} at the edge, gave the right output ({STREAM_WRONG + STREAM_EDGE_WRONG} wrong).</li>
<li><b>Naming no longer matters.</b> The inductive and cartesian namings give the same counts to within 1%: each merge step is named inside its tree node’s space, and at a chunk’s granularity the cuts, not the names, decide what is reused.</li>
<li><b>The open question: re-merging.</b> A removal re-merges a few chunks at each level of the tree, not one: {strv(100000, 7, "emean")} elements at 100,000 and K = 7, where one chunk of about 110 at each of about ten levels would be about 1,100. A merge’s continuation holds the input cell it is reading; after the edited chunk passes, the states should be equal again and the old continuations reused, and the counts say that takes a few chunks. Why is the next thing to find.</li>
<li><b>Against probabilistic chunking.</b> Chen, Acar and Tangwongsan’s merge sort over blocked lists, at 10<sup>7</sup> elements, used 121 GB at B = 1 and 8 GB at B = 10,000, its update 0.96 ms to 120 ms. Here the graph falls the same way, by the chunk size, and the repair, counted in evaluations, does not grow; each evaluation does a chunk’s work, as their update time grows with B.</li>
<li><b>Fumola’s counters cost.</b> Counting merged elements one at a time made a 2,000-element sort take 63 s; each count is a write the graph records. Counted once a chunk, 2.8 s.</li>
</ul>
{('<figure>' + FIG10 + '<figcaption>Figure 10. Chunked input and chunk streams, at 10,000 and 100,000 elements, by chunk level K: the graph a run from scratch builds, and for one removal, repaired, the worst and the mean work and the mean elements re-sorted or re-merged (dashed). Sticky ancestors at level K + 3; inductive naming (cartesian the same).</figcaption></figure>') if HAVE10 else ''}
{tab_streams()}
<p class="note">Fumola branch <code>exp/990-balanced-split</code> at {STREAM_COMMIT}, <code>tools/chunk-stream-table.py</code> running <code>STICKY=K+3 tools/chunk-stream-sweep.py inductive|cartesian &lt;size&gt; K &lt;count&gt;</code>: the root and 100 positions at 10,000, 30 at 100,000, drawn at random (a fixed seed), each removal repaired inside <code>A.scratch</code> and checked; work is fresh evaluations plus re-evaluations; elements touched are those chunks sorted plus those merges merged during the repair. Results in <code>085/data/stream-996.txt</code>.</p>

<h2 id="digging">11. More digging</h2>
<p><b>Six experiments, the first three in Fumola with the tools it has, the last three toward Hazel.</b></p>
<ol>
<li><b>The split’s stability</b> (run in a JavaScript model, section 6½; next in Fumola itself). In levelTree.fumola, a <code>splitBalanced</code> by the highest gap in the middle third, and one by the middle index; for one insertion or removal at each position (root-adjacent and leaf), count the subproblems whose element set changes, n from 100 to 10,000. Expected: O(log n) for the gap’s choice, O(n) for the index.</li>
<li><b>mergeSort with it</b> (run, section 6¾). The namings with the balanced division, and the treap union, with the two-run node diff of fumola#92, at the root and at random positions, n = 100 and 1,000.</li>
<li><b>Levels from windows.</b> In Fumola without symbols: levels hashed from windows of w = 1, 2, 4 elements, on random data, sorted data and runs of repeats; root splits, depth, and how many levels an edit changes.</li>
<li><b>The threshold tree.</b> Extend ^ticket(846)’s JavaScript Seq with content-defined leaves (threshold k from 3 to 7): node count, leaf-length tail, insert, split, concat and walk times from a thousand to a million, against the prototype’s fit-in-32 leaves and against Immutable.js and @funkia/list (installed in November, not yet timed).</li>
<li><b>Seq in Hazel.</b> A builtin type <code>Seq(T)</code> and its operations (at, split, concat, fromList, toList, sort), the interpreter’s value, and hazel-jit’s runtime; the page boundary as segments have it.</li>
<li><b>Seq under Hazel’s incremental evaluator.</b> Whether equal subtrees are recognized by their hashes across edits, and how much of a sort is reused.</li>
</ol>

<h2 id="method">12. How this was made</h2>
<ul>
<li><b>Fumola’s state</b>: <code>fumola/collections/levelTree.fumola</code> at Fumola’s main (cb2bcf5), its header and <code>lazyMergeSort</code>’s three namings; the measurements of 2026-09-08 and 2026-09-09 (seed 10, one removal, two-run node diff; root splits by size), kept in this work’s notes.</li>
<li><b>The Seq prototype</b>: ^report(54) #seq and ^ticket(846) (2026-11-24, JavaScript, laptop).</li>
<li><b>The figures</b> are illustrations with made-up levels, drawn by <code>085/gen085.py</code>; Figure 2’s cuts are computed from those levels by the two rules the text describes.</li>
<li><b>Experiment 2</b>: Fumola branch <code>exp/990-balanced-split</code> (commits f24674a, 229d622, e49f634), with the array primitives of Adapton/fumola#152 merged in; <code>tools/sort-diff-sweep.py</code> writes each run’s program; <code>target/release/fumola eval</code>, one run at a time, on the laptop; seed 10 input, removal positions drawn by Python’s <code>random.Random(7)</code>. The results files are <code>085/data/sweep-990.txt</code> (the seven sorts), <code>cut-990.txt</code> (the balanced top cut at 100) and <code>treap-990.txt</code> (the maintained treap, <code>tools/treap-update-bench.py</code>), which this page’s tables read; the same numbers are embedded in the page as JSON.</li>
<li><b>Not yet run</b>: the claims in sections 2, 3 and 6 about arrays, levels and Seq are expectations from the structure, to be checked by section 11’s experiments 3 to 6.</li>
</ul>
</main></body>'''

EXTRA = """
  pre.code { overflow-x: auto; font-size: 0.82em; }
  .viz { --s1: #2a78d6; --s2: #eb6834; --s3: #1baf7a; --s4: #eda100; }
  @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .viz { --s1: #3987e5; --s2: #d95926; --s3: #199e70; --s4: #c98500; } }
  :root[data-theme="dark"] .viz { --s1: #3987e5; --s2: #d95926; --s3: #199e70; --s4: #c98500; }
  .viz .grid { stroke: var(--line); stroke-width: 1; }
  .viz text { fill: var(--muted); font-size: 11px; }
  .viz text.lbl { fill: var(--ink); }
  .viz { cursor: crosshair; }
  .tcap { margin: 1.2em 0 0.3em; font-size: 0.92em; }
  .main-idea { border-left: 4px solid var(--accent, #2563eb); padding: 0.4em 0 0.4em 0.9em; margin: 1.2em 0 0.6em; }
  ul.findings { margin-top: 0.3em; } ul.findings li { margin: 0.25em 0; }
  tr.edge td { color: var(--muted); font-style: italic; }
  .bubble { position: fixed; z-index: 50; pointer-events: none; background: var(--paper); color: var(--ink); border: 1px solid var(--line);
            border-radius: 6px; padding: 8px 12px; font: inherit; font-size: 1rem; line-height: 1.45; box-shadow: 0 2px 10px rgba(0,0,0,0.18); }
  .bubble .sw { display: inline-block; width: 0.75em; height: 0.75em; border-radius: 50%; margin-right: 6px; vertical-align: -1px; }
  .bubble .k { color: var(--muted); }
"""
# (Matthew, 2026-12-07: "for figure 8, and all future plots, I want to hover over the line and get the data in a bubble (labeled numbers,
# with vert and horz labels in the bubble along with the two numbers)"): the nearest point within 40 px of the pointer, in any chart
BUBBLE = """<script>(function () {
  var b = document.createElement("div"); b.className = "bubble"; b.hidden = true; document.body.appendChild(b);
  function near(svg, e) { var best = null, bd = 40 * 40;
    svg.querySelectorAll("circle[data-y]").forEach(function (c) { var r = c.getBoundingClientRect(), dx = r.left + r.width / 2 - e.clientX, dy = r.top + r.height / 2 - e.clientY, d = dx * dx + dy * dy;
      if (d < bd) { bd = d; best = c; } }); return best; }
  document.querySelectorAll("svg.viz").forEach(function (svg) {
    svg.addEventListener("mousemove", function (e) { var c = near(svg, e); if (!c) { b.hidden = true; return; }
      var d = c.dataset, cs = getComputedStyle(c).fill;
      b.innerHTML = '<div><span class="sw" style="background:' + cs + '"></span><b></b></div><div><span class="k"></span>: <span></span></div><div><span class="k"></span>: <span></span></div>';
      var f = b.querySelectorAll("b, span:not(.sw)"); f[0].textContent = d.s; f[1].textContent = d.xl; f[2].textContent = d.x; f[3].textContent = d.yl; f[4].textContent = d.y;
      b.hidden = false; var x = e.clientX + 14, y = e.clientY + 14, w = b.offsetWidth, h = b.offsetHeight;
      b.style.left = Math.min(x, innerWidth - w - 8) + "px"; b.style.top = (y + h > innerHeight ? e.clientY - h - 10 : y) + "px"; });
    svg.addEventListener("mouseleave", function () { b.hidden = true; });
  });
})();</script>"""

head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(DESC)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
TABLE_LABELS = [   # (Matthew, 2026-12-07: "give this a table number (like we have figure numbers), with a label to highlight")
    "Split stability in the JavaScript model: one random insertion, mean of 200, by cut rule and input size.",
    "The seven sorts measured in Fumola: each a division, a merge and a naming.",
    "Removing the root’s symbol: changed nodes and their share of the run, at 100 and 1,000 elements.",
    "Removals at random positions: mean and median changed nodes, at 100 and 1,000 elements.",
    "Trees balanced by height and by size: what fixes each one’s shape, and what an update costs.",
    "Re-sorting incrementally against maintaining a sorted structure, side by side.",
    "The maintained treap: node reads and writes per delete and insert, by naming and input size.",
    "Sticky ancestors against none: changed nodes at the root, at random positions, and at the balanced top cut.",
    "Repairs inside a scratch: work for the root, the mean, the median and the worst of every position.",
    "Chunks at the leaves, 1,000 elements: the graph from scratch, the work one removal costs, and the elements it re-sorts, by chunk level K (sticky level K + 3).",
    "Chunked input and chunk streams, at 10,000 and 100,000 elements: the graph from scratch, and for one removal the work and the elements it re-sorts or re-merges (sticky level K + 3; inductive naming, cartesian the same; the last row a degenerate edge case).",
]
_tn = [0]
def _caption(m):
    i = _tn[0]; _tn[0] += 1
    label = TABLE_LABELS[i] if i < len(TABLE_LABELS) else ""
    return f'<p class="tcap" id="table-{i + 1}"><b>Table {i + 1}.</b> {label}</p>\n' + m.group(0)
body = re.sub(r'<div class="wrap"><table', _caption, body)
NUMS = dict(re.findall(r'<h2 id="(\w+)">([0-9½¾]+)\.', body))
o0 = body.index('<ol class="outline">'); o1 = body.index('</ol>', o0)
outl = body[o0:o1].replace('<ol class="outline">', '<ol class="outline" style="list-style: none; padding-left: 0">')
outl = re.sub(r'<li><a href="#(\w+)">', lambda m: f'<li>{NUMS.get(m.group(1), "")}. <a href="#{m.group(1)}">', outl)
body = body[:o0] + outl + body[o1:]
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))
STY = ("<style>.bg { fill: #ffffff; } .t { font: 700 15px system-ui, sans-serif; fill: #1f2328; } .m { font: 9px system-ui, sans-serif; fill: #5b6470; } .hi { stroke: #2563eb; } .lo { stroke: #9aa3ad; } .ar { fill: none; stroke: #16a34a; }"
       " @media (prefers-color-scheme: dark) { .bg { fill: #16181d; } .t { fill: #e8e6e3; } .m { fill: #a2a9b3; } .hi { stroke: #60a5fa; } .lo { stroke: #5b6470; } .ar { stroke: #4ade80; } }</style>")
bars = "".join(f'<line class="{"hi" if lv >= K else "lo"}" x1="{20 + g * 12}" y1="150" x2="{20 + g * 12}" y2="{150 - 10 - lv * 18}" stroke-width="{3 if lv >= K else 1.5}"/>' for g, lv in enumerate(LV))
thumb = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200">{STY}<rect class="bg" width="320" height="200"/>'
         f'<text class="t" x="16" y="28">Sequences for Hazel</text><text class="m" x="16" y="44">level trees with arrays at the leaves</text>{bars}'
         f'<path class="ar" d="M16 160 v6 h300 v-6" stroke-width="2"/></svg>\n')
open(os.path.join(HERE, "img", "thumb.svg"), "w").write(thumb)
json.dump({"title": TITLE, "blurb": json.load(open(os.path.join(ROOT, "blurbs.json")))["085"],
           "builds": {"fumola": "Adapton/fumola branch exp/990-balanced-split (f24674a, 229d622, e49f634), release build, with the array primitives of Adapton/fumola#152",
                      "model": "085/drivers/split-stability.mjs, node, laptop"},
           "measures": {"changed": "nodes of the second run that are new or hold something new: notEqual + onlyRight of A.Diff.nodeValsDiff, two runs of the whole sort, one with one element removed",
                        "share": "changed over all of the second run's nodes",
                        "treap reads / writes": "Treap.fumola's own counters: a read is a dereference of a node, a write a put of a named node; per delete or insert of one element",
                        "split-stability changed / work": "subproblems not there before an edit, and the sum of their lengths over n, in the JavaScript model"},
           "runs": "seed 10 input with positional symbols; removal positions by Python's random.Random(7): 30 at 100, 20 at 1,000; each run once (the runs are deterministic: the no-edit control diffs to 0)",
           "files": ["gen085.py", "drivers/split-stability.mjs", "data/sweep-990.txt", "data/cut-990.txt", "data/treap-990.txt", "data/sticky-992.txt", "data/repair-992.txt", "data/repair-995.txt", "data/insert-992.txt"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 085/index.html;", updated)
