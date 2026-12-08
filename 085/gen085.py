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

TITLE = "Sorting under Edits: Sticky Ancestors and Chunks"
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
<p class="sub">Matthew, 2026-12-07: “a way to offer sequences in Hazel (and Hazel JIT) that work at large scale, support efficient random access of elements, and splits/merges, all in sublinear time”, and where Fumola got stuck (^ticket(990)); then sorting under edits (^ticket(992), ^ticket(995), ^ticket(996)).</p>
<p class="main-idea"><b>Abstract.</b> Hazel needs sequences that scale, and sorts over them that stay cheap when the sequence is edited live. The challenge is that a sort run again after an edit, even with every unchanged step reused, pays for its trace changing, and an edit that moves the top of the sort’s division changes a fraction of n of it; making the structure canonical, as reuse requires, meets lower bounds of a power of n. <b>Sticky ancestors, high gaps that stay when their element goes, keep that top still: the worst removal’s repair at 1,000 elements falls from {rpv(0, 1000, "inductive", "max")} evaluations to {rpv(4, 1000, "inductive", "max")}, and stops growing with n. Chunks cut by the elements’ symbols then make the graph coarse without making it unstable.</b></p>
<ul class="findings">
<li><b>Two problems.</b> A sort run again pays for its trace; a maintained structure pays for its update, a treap about {tbv("element", 1000, "del_w", "{:.1f}")} writes a delete, but needs the edit as an operation (section 3).</li>
<li><b>Every re-sort is linear at its top.</b> Removing the root’s element at 1,000 changes {ROOT1K} nodes, whatever the division, merge or naming (section 4.1).</li>
<li><b>Sticky ancestors</b> make the worst removal flat in n, inside the graph of demanded computation; {RP_COUNT:,} repairs checked, {RP_WRONG if RP_WRONG is not None else "…"} wrong (section 5.1).</li>
<li><b>Chunks</b>: 100,000 elements sort into {strv(100000, 9, "nodes")} nodes at K = 9, and a removal costs about {strv(100000, 9, "mean")} evaluations, as at 10,000 (section 5.2).</li>
<li><b>For Hazel’s sequences</b>: level trees with arrays at the leaves and levels hashed from the elements (section 4.5).</li>
</ul>
<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#intro">Introduction</a>: sequences for Hazel, Fumola’s level trees, and sorting under edits.</li>
<li><a href="#overview">Overview</a>: one removal at the root, three ways.</li>
<li><a href="#theory">Theory</a>: sorting again against maintaining; what a canonical shape costs.</li>
<li><a href="#impl">Implementation</a>: the sorts, sticky ancestors, chunks, the maintained treap, and sequences for Hazel.</li>
<li><a href="#experiments">Experiments</a>: every removal repaired; chunks at scale; the treap.</li>
<li><a href="#related">Related work</a>.</li>
<li><a href="#digging">Future work</a>.</li>
<li><a href="#conclusion">Conclusion</a>.</li>
<li><a href="#method">How this was made</a>.</li>
<li><a href="#earlier">Earlier measurements</a>: two-run diffs and a JavaScript model.</li>
</ol>

<h2 id="intro">1. Introduction</h2>
<p><b>Hazel’s lists are cells, so random access, split and concat are linear. Fumola, our Adapton-based language, has level trees: sequences as treaps over the gaps between elements, whose shape is a function of the contents, so a computation over them can be reused after an edit. Its lazy mergeSort over level trees got stuck on one edit: removing an element near the root disturbed the largest merges.</b></p>
<ul>
<li><b>Where Fumola got stuck.</b> A level tree’s root split is a single draw, so it can be very uneven (2:254 at 256 elements with positional symbols), and the mergeSort’s merge network is that tree. Three namings of the merges (fumola#92) left 831 to several thousand nodes unmatched for one removal near the root at 1,000; none was sublinear. Matthew then (2026-09-09): “we need an alternative to these levelTrees for mergeSort to have a hope”.</li>
<li><b>The question.</b> Is the linear root a property of the level tree, of the sort, or of sorting again at all? And for Hazel: what sequence structure, and what sort, survive live edits?</li>
<li><b>Contributions.</b> (1) The distinction between sorting again and maintaining a sorted structure, and why only the first must be canonical (section 3). (2) Seven sorts in Fumola, each a division, a merge and a naming, all linear at the root (section 4.1). (3) Sticky ancestors, which make the worst removal flat inside the graph (sections 4.2, 5.1). (4) Chunked input and chunked streams, which make the graph coarse without making it unstable (sections 4.3, 5.2). (5) A maintained treap with two namings, written once (sections 4.4, 5.3). (6) A design for Hazel’s sequences (section 4.5).</li>
</ul>

<h2 id="overview">2. Overview</h2>
<p><b>Follow one edit, the removal of the element at the top of a sort’s division, through a sort run again, through the same sort with sticky ancestors, and through a maintained sorted structure. The first changes a fraction of n; the second and third change a few nodes near the edit.</b></p>
<figure>{FIG3}
<figcaption>Figure 1. A sort run again: why the root is linear, with made-up levels. The balanced division cuts at the highest gap in the middle third, here before element {C1_3}. Remove element {C1_3} and the cut moves to the next highest gap in the middle third, before {C2_3}, and the {MOVED3} elements between change side. Each of them leaves one subproblem’s sorted output and joins the other’s, at every level above, so the merges there have new inputs in a fraction of n places, and no naming reuses a merge whose inputs changed.</figcaption></figure>
<figure>{FIG6}
<figcaption>Figure 2. The same input and cut, with sticky ancestors. Element 10’s symbol has a sticky level, so it enters as two cells: a placeholder carrying its symbol, whose gap is the sticky node and whose leaf is empty (∅), and the element itself under the derived symbol 10(1), whose level is normal. Removing element 10 removes its own cell; the placeholder keeps the gap, the cut stays where it was, and no element changes side.</figcaption></figure>
<figure>{FIG5}
<figcaption>Figure 3. Sorting again against maintaining, made-up elements. Top two rows: the input by position, cut at its top gap; removing element 8, the cut’s own element, moves the cut, and {", ".join(map(str, MOVED5))} change side. Third row: the top merge’s output before and after differs at each element that changed side, and so does every merge above: the distance between the two traces. Bottom row: a maintained treap deleting 8 rejoins two spines, pointers near 8 and nothing else.</figcaption></figure>
<ul>
<li><b>Sorting again</b> reproduces what a run from scratch on the new input would build, every intermediate sorted copy; the moved cut changes a fraction of them.</li>
<li><b>Sticky ancestors</b> keep a high gap when its element goes, so no removal moves the top cut, and the structure is still a function of its input, which now records which high elements have come and gone.</li>
<li><b>Maintaining</b> the sorted output as a treap changes only the stored state, a few pointers, but needs the edit itself as an operation, which a user’s sort never sees.</li>
</ul>

<h2 id="theory">3. Theory</h2>
<h3 id="two">3.1 Two problems: sorting again, or maintaining</h3>
<p><b>A sort run again, under change propagation, costs at least the distance between the old run’s trace and the trace a run from scratch on the new input would build. A maintained structure costs at least the distance between two stored states, and its designer chooses both the state and the edit. Merge sort’s trace holds a sorted copy of every subproblem; a treap’s state is only its output.</b></p>
<div class="wrap"><table class="nums"><thead><tr><th class="l"></th><th class="l">re-sorting incrementally (change propagation)</th><th class="l">maintaining a sorted structure</th></tr></thead><tbody>
<tr><td class="l">the program</td><td class="l">a sort written for one run, from scratch; the runtime reuses what it can of the last run</td><td class="l">a data structure with an operation for each kind of edit</td></tr>
<tr><td class="l">what an edit must reproduce</td><td class="l">the trace a run from scratch on the new input would build: every intermediate result</td><td class="l">a stored state the designer chose, and only that</td></tr>
<tr><td class="l">the floor on an edit’s cost</td><td class="l">the distance between the two runs’ traces (trace stability)</td><td class="l">the distance between the two stored states</td></tr>
<tr><td class="l">the intermediate state</td><td class="l">a sorted copy of each subproblem: its size is the subproblem’s</td><td class="l">none; the output’s nodes hold O(1) each, their children by pointer</td></tr>
<tr><td class="l">must runs line up?</td><td class="l">yes: reuse matches a run that started over, so the shapes must be canonical, and section 3.2’s bounds apply</td><td class="l">no: nothing is rebuilt, so the shape may depend on history (AVL, red-black) and have a deterministic worst case</td></tr>
<tr><td class="l">one removal, measured</td><td class="l">at a leaf, small; at the input’s top, a fraction of n (section 4.1)</td><td class="l">O(depth) reads and about two node writes expected, at any position (section 5.3)</td></tr>
</tbody></table></div>
<ul>
<li><b>Control is the difference, not position against key.</b> Under change propagation the whole trace is the structure being maintained, and a run from scratch decides what it must become. A maintainer keeps only what it needs and chooses the edit. Maintaining a structure by position is cheap (an edit to the input’s own level tree is a treap deletion), and a re-sort by key is still linear at its top (quicksort with the highest priority as its pivot re-partitions every element when that pivot goes).</li>
<li><b>For Hazel.</b> An incremental evaluator running a user’s sort is the first problem. A builtin <code>Seq.sort</code> could return a maintained structure instead, as a database keeps an index; and a livelit, which owns its edits, can keep such an index beside the AST: <a href="../086/">^report(86)</a>.</li>
</ul>

<h3 id="balanced">3.2 What a canonical shape costs</h3>
<p><b>Reuse across runs needs a shape that is a function of the contents, and a deterministic canonical shape costs a power of n per edit: Θ(√n) when the shape is fixed by the size alone (Snyder), Θ(n<sup>1/3</sup>) at best in any graph of bounded outdegree (Andersson and Ottmann), Θ(√n) for a binary search tree fixed by its set (Sundar and Tarjan). Hashed priorities escape the bounds in expectation: O(log n) per update, even when restructuring a subtree costs its size (Seidel and Aragon).</b></p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">tree</th><th class="l">balanced by</th><th class="l">its shape is a function of</th><th class="l">update</th></tr></thead><tbody>
<tr><td class="l">AVL (Adelson-Velsky and Landis, 1962)</td><td class="l">height: the sides differ by at most one</td><td class="l">the history of operations</td><td class="l">O(log n) worst case</td></tr>
<tr><td class="l">red-black (Bayer, 1972; Guibas and Sedgewick, 1978)</td><td class="l">height: equal black nodes on every path</td><td class="l">the history</td><td class="l">O(log n) worst case</td></tr>
<tr><td class="l">B-trees (Bayer and McCreight, 1972)</td><td class="l">height: every leaf at one depth</td><td class="l">the history</td><td class="l">O(log<sub>B</sub> n)</td></tr>
<tr><td class="l">weight-balanced, BB[α] (Nievergelt and Reingold, 1972; Adams’ variant)</td><td class="l">size: each side holds at least a fraction α</td><td class="l">the history</td><td class="l">O(log n), by rotations</td></tr>
<tr><td class="l">Size Balanced Tree (Chen Qifeng)</td><td class="l">size: no subtree smaller than its nephews</td><td class="l">the history</td><td class="l">O(log n), by rotations</td></tr>
<tr><td class="l">scapegoat (Galperin and Rivest, 1993; Andersson’s general balanced trees)</td><td class="l">size, by rebuilding a subtree that drifts past α</td><td class="l">the history</td><td class="l">O(log n) amortized</td></tr>
<tr><td class="l">Braun trees (Braun and Rem)</td><td class="l">size, exactly: left = right or right + 1</td><td class="l">the count n alone</td><td class="l">O(log n) at the low end, as an array</td></tr>
<tr><td class="l">median split (the middle index)</td><td class="l">size, exactly</td><td class="l">the count n alone</td><td class="l">a rebuild, O(n)</td></tr>
<tr><td class="l">treaps (Vuillemin’s Cartesian trees, 1980; Seidel and Aragon, 1996)</td><td class="l">size, in expectation</td><td class="l">the set and its priorities (a hash)</td><td class="l">O(log n) expected</td></tr>
<tr><td class="l">skip lists (Pugh, 1990)</td><td class="l">size, in expectation</td><td class="l">the set and its levels (a hash)</td><td class="l">O(log n) expected</td></tr>
<tr><td class="l">level trees (Pugh and Teitelbaum, 1989)</td><td class="l">size, in expectation</td><td class="l">the sequence and its levels (a hash)</td><td class="l">O(log n) expected</td></tr>
<tr><td class="l">B-treaps (Golovin, 2008)</td><td class="l">size, in expectation; Θ(α) keys a node</td><td class="l">the set and a hash</td><td class="l">O(log<sub>α</sub> n) nodes expected</td></tr>
</tbody></table></div>
<figure>{FIG4}
<figcaption>Figure 4. The keys 1 to 7 in two AVL trees, both valid, one for each insertion order, and in the one treap their priorities (made up here; in Fumola a symbol’s level) allow. A shape that history decides is a shape two runs can disagree on with the same contents, so neither can reuse the other’s nodes by their shape.</figcaption></figure>
<ul>
<li><b>Only canonical shapes share across runs.</b> The first six trees take their shape from the order of operations, so two runs reaching the same set by different edits build different trees. Braun and median trees are canonical by position, which makes a split by the middle index the least stable (Table 7). The hashed ones are canonical by content.</li>
<li><b>A treap changes what is bounded.</b> With one fixed hash a treap is a deterministic rule, and its worst case is a path, Θ(n), worse than √n (Fumola met it as root splits of 2 : 254). Its O(log n) holds in expectation over the hash, for edits chosen without looking at it. Fumola’s hash is fixed and public; a keyed hash, a seed per program, would make that assumption honest.</li>
<li><b>What it means for mergeSort.</b> A merge over k elements costs about k, so restructuring a subtree costs its size, and Seidel and Aragon’s bound gives an edit O(log n) in expectation. The root is the term f(n)/n: an edit there costs n with chance 1/n. A root removal chosen on purpose is the adversary the bound excludes; making it cheap deterministically is what the lower bounds price at a power of n, and what sticky ancestors do by letting history into the input.</li>
<li><b>History is allowed only when maintained.</b> An AVL or red-black tree gives a deterministic O(log n) worst case because its shape depends on its history, which a run from scratch cannot match: usable for a structure that is maintained, never for one a re-sort must rebuild the same.</li>
</ul>

<h2 id="impl">4. Implementation</h2>
<p><b>In Fumola, branch <code>exp/990-balanced-split</code>: seven sorts over level trees, sticky ancestors, chunked input and streams, and a maintained treap; then the design that carries them to Hazel.</b></p>
<h3 id="fumola">4.1 Sorts as a division, a merge and a naming</h3>
<p><b>A sort here is a division (how the input is cut into subproblems), a merge (what combines two sorted halves), and a naming (what the merge’s nodes are called), and each combines with any choice of the others. Under every one of the seven, removing the root’s element at 1,000 elements changes {ROOT1K} nodes: a fraction of n.</b></p>
{tab_axes()}
<ul>
<li><b>The divisions.</b> The tree’s: the level tree’s highest gap, then recursively. Balanced: the highest gap in the middle third of each subproblem, so each side holds a third or more and the depth is at most 1.7 log<sub>2</sub> n, always. The balanced sorts take their length from the level tree’s size, kept at each node (<code>levelTree.treeSize</code>), so a removal changes only the sizes on its path.</li>
<li><b>The namings.</b> An inductive name carries the division inside it, as a space, so a division that moves renames everything under it; a cartesian name, the pair of elements compared, does not.</li>
<li><b>The merges.</b> A lazy stream merge; September’s eager treap union; and a lazy treap union (new), whose sorted output is a treap over the elements with each child a thunk named by the pair of roots compared. Its output is canonical, but the computation is not: the unions over new subproblems are new unions.</li>
<li><b>No <code>var</code>.</b> A <code>var</code> is a fresh gensym each run, so a thunk that closes over one differs from itself; the first balanced sort used one in its cut search, and every closure over it changed. Written with lets, its no-edit control diffs to 0.</li>
</ul>

<h3 id="sticky">4.2 Sticky ancestors</h3>
<p><b>A symbol whose level is at or above a sticky threshold enters the input as two cells: a placeholder carrying the symbol, whose gap stays, and the element itself under a derived symbol of normal level. Removing the element removes its own cell, so no removal moves a sticky gap, and the merges above the sticky level keep their subproblems.</b> Matthew (^ticket(992)): “When we remove an element from the levelTree, we do not remove the sticky nodes, just the ‘normal’ node and its leaf … [it] isn’t breaking out of the ‘trace stability’ idea or the DCG idea.”</p>
<ul>
<li><b>The threshold.</b> “Level 4” is a first geometric sample of 4 or more in the symbol’s level, about 1 symbol in 16: 3 of 100, 58 of 1,000. A removal can then reshape only the normal tree between two sticky gaps, about 2<sup>L</sup> elements at level L.</li>
<li><b>Still a function of the input.</b> A run from scratch over the input, placeholders included, builds the same tree; what leaks in is the history Matthew named, which high elements have come and gone.</li>
<li><b>Insertion at the top</b> is now the expensive edit: a new sticky gap reshapes the top. It happens to about 2<sup>−L</sup> of insertions.</li>
<li><b>Placeholders accumulate</b>, and removing one is the old expensive removal, so compaction is a batch operation to schedule, as a log-structured store compacts its tombstones.</li>
</ul>

<h3 id="chunks">4.3 Chunks</h3>
<p><b>A subtree whose highest gap is below level K is a chunk: its elements are sorted as an array, and it is named by its highest gap, so removing any other element keeps the name. With the input a list of chunks and every merge’s output a stream of sorted chunks, the graph’s size is a matter of chunks, not elements.</b> Matthew: “the challenge for this approach is getting coarse grained DCGs to be stable for small changes (let’s call it granularity control …)”.</p>
<ul>
<li><b>The streams.</b> A cell holds an array of (element, symbol) and one continuation. A merge gives a chunk at a time, cutting its output before any element whose symbol starts a chunk at level K, the input’s rule, so a cut is where it is whatever else the merge holds (<code>chunkMerge</code>, <code>chunkInput</code>, <code>chunkRemove</code>).</li>
<li><b>Each leaf chunk’s sort is a thunk of its own</b>, whose closure holds only its chunk, built in a top-level helper; a closure over the whole environment would be invalidated by any edit.</li>
</ul>

<h3 id="treap">4.4 The maintained treap</h3>
<p><b><code>collections/Treap.fumola</code>: insert, delete, join and the builds written once, and a node written in one function, where the naming is chosen: one cell per element, overwritten, or a name made from a hash of its contents, persistent.</b> Matthew: “The challenge here isn’t picking the best naming idea – it’s engineering the code so that we can fairly compare all possible choices, without duplicating any code or imposing some hidden cost to its stability.”</p>
{pre(MAKE)}
<ul>
<li><b>Fair by construction.</b> The node is the same record under both namings; the naming is read with <code>peek</code>, which records no dependency; nothing in the module is a thunk; reads and writes are counted in one place each.</li>
<li><b>Checked.</b> <code>testTreapCanonical</code>, for 1 to 36 elements under both namings: built forwards and backwards, the same tree; every third element deleted, the tree built without it.</li>
</ul>

<h3 id="arrays">4.5 Sequences for Hazel: a design</h3>
<p><b>A level tree cut at a threshold k, with each run of elements between the remaining gaps one array; levels from hashes of the elements, since Hazel has no symbols; sizes cached at each node for random access, split and concat along one path. Not yet built.</b></p>
<figure class="fig">{FIG1}
<figcaption>Figure 5. A level tree cut at a threshold, with made-up levels: the gaps at or above it are the tree, each run below it one array. An edit inside a run changes that array only, unless the new gap’s level reaches the threshold, which splits the run there.</figcaption></figure>
<ul>
<li><b>Arrays at the leaves.</b> The cuts are chosen by the contents, content-defined chunking as rsync and Prolly trees use it, so the structure stays a function of the sequence. Arrays hold about 2<sup>k</sup> elements and the tree about n / 2<sup>k</sup> nodes. ^ticket(846)’s Seq prototype cuts leaves by what fits, which depends on the edits’ order; the threshold makes them content-defined.</li>
<li id="levels"><b>Levels without symbols.</b> A gap’s level from a hash of a small window of elements ending at it (Hazel’s Merkle hashes, #2673, #2661): a hash of one element alone gives repeats equal levels, a spine. Runs of identical windows mix in the position from the run’s start, or stay in one array.</li>
<li id="ops"><b>Random access, split, concat.</b> <code>at(i)</code> walks down by the cached sizes; <code>split(i)</code> is a treap’s split along one path; <code>concat</code> is Pugh and Teitelbaum’s append. ^ticket(846)’s prototype in JavaScript: insert anywhere 0.7 to 1.7 µs from a thousand to a million elements, get 0.5 µs, a full walk at a million 3.3 ms.</li>
<li id="mergesort"><b>A balanced split for the sort</b>: the highest gap in the middle third, the contents’ choice, so an edit moves only the cuts near it; in a JavaScript model it changed about 10 to 14 subproblems per insertion where the middle index changed about 2,000 at 10,000 elements (Table 7).</li>
<li><b>In hazel-jit</b>, lists are already cells ending in array segments, so a page’s array crosses with no copy (^report(54)); a Seq generalizes the segment into a tree of segments.</li>
</ul>
{pre(SEQ)}
<figure class="fig">{FIG2}
<figcaption>Figure 6. Three rounds of cuts before and after one insertion at position 5. By the middle index (top two rows), every cut to the right of the insertion moves by one. By the highest gap in the middle third of each subproblem (bottom two rows), the cuts stay on the same gaps unless the insertion lands near one. Made-up levels, those of Figure 5.</figcaption></figure>

<h2 id="experiments">5. Experiments</h2>
<h3 id="repair">5.1 Every removal, repaired</h3>
<p><b>Measured as the repair’s own work, at every position of inputs from 50 to 1,000: without sticky ancestors the worst removal is the root’s and grows linearly ({rpv(0, 50, "inductive", "max")} evaluations at 50 elements, {rpv(0, 1000, "inductive", "max")} at 1,000, for the inductive sort); with them at level 4 it stops growing ({rpv(4, 200, "inductive", "max")} at 200, {rpv(4, 1000, "inductive", "max")} at 1,000).</b> Fumola’s <code>A.scratch</code> runs a thunk on a branch of the graph and puts the whole state back, so each position is removed, its output forced and checked, and its repair counted, then undone for the next. {RP_COUNT:,} repairs, {RP_WRONG if RP_WRONG is not None else "…"} with a wrong output.</p>
{('<figure>' + FIG8 + '<figcaption>Figure 7. One removal, repaired: the work for the worst, the mean and the best position of each input, by input size, one chart per sort, without sticky ancestors (solid) and with them at level 4 (dashed). A line that rises as fast as the input is linear; a flat one is constant.</figcaption></figure>') if HAVE8 else ''}
{tab_repair()}
<ul>
<li><b>Which sorts benefit.</b> The inductive and cartesian sorts flatten to {rpv(4, 1000, "inductive", "max")} at worst. The treap union’s worst grows slowly ({rpv(4, 1000, "treap", "max")} at 1,000), and the eager union’s still grows ({rpv(4, 1000, "eager", "max")}): it rebuilds structure along whole spines. The mean grows gently either way ({rpv(0, 50, "inductive", "mean", "{:,.0f}")} to {rpv(0, 1000, "inductive", "mean", "{:,.0f}")} without, {rpv(4, 50, "inductive", "mean", "{:,.0f}")} to {rpv(4, 1000, "inductive", "mean", "{:,.0f}")} with).</li>
<li><b>Dividing by size</b> lowers the worst without sticky ancestors ({rpv(0, 1000, "balanced-cartesian", "max")} for the balanced cartesian sort at 1,000), but every removal changes the length at the top and re-runs the cuts on its path, so the mean is higher ({rpv(0, 1000, "balanced", "mean", "{:,.1f}")} against {rpv(0, 1000, "inductive", "mean", "{:,.1f}")}). With sticky ancestors its worst nearly stops growing ({rpv(4, 500, "balanced-cartesian", "max")} at 500, {rpv(4, 1000, "balanced-cartesian", "max")} at 1,000), still above the level-tree sorts’. Sticky ancestors on the level tree’s own division are the cheapest repair measured.</li>
</ul>
{('<figure>' + FIG7 + '<figcaption>Figure 8. Runs from scratch. Left: the graph each sort builds, in nodes per element, by input size; flat lines are linear growth. Right: the placeholders sticky ancestors add to the input at level 4, against the n/16 the level’s odds predict.</figcaption></figure>') if HAVE7 else ''}

<h3 id="streams">5.2 Chunks at scale</h3>
<p><b>With the input and the streams in chunks, the graph is about 15 nodes a chunk at 10,000 and 100,000 elements, and a removal’s repair stays between {strv(100000, 9, "mean")} and {strv(10000, 4, "mean")} evaluations on average, flat across sizes: 100,000 elements at K = 9 sort into {strv(100000, 9, "nodes")} nodes, and a removal costs {strv(100000, 9, "max")} at most. The price is a chunk’s worth of merging per evaluation.</b></p>
{('<figure>' + FIG10 + '<figcaption>Figure 9. Chunked input and chunk streams, at 10,000 and 100,000 elements, by chunk level K: the graph a run from scratch builds, and for one removal, repaired, the worst and the mean work and the mean elements re-sorted or re-merged (dashed). Sticky ancestors at level K + 3; inductive naming (cartesian the same).</figcaption></figure>') if HAVE10 else ''}
{tab_streams()}
<ul>
<li><b>Checked.</b> {STREAM_COUNT:,} representative repairs and {STREAM_EDGE_COUNT} at the degenerate edge (the last row, {STREAMS[("inductive", 10000, 10)]["chunks"]} chunks), {STREAM_WRONG + STREAM_EDGE_WRONG} wrong.</li>
<li><b>Naming no longer matters.</b> Inductive and cartesian give the same counts to within 1%: at a chunk’s granularity the cuts, not the names, decide what is reused.</li>
<li><b>The open question: re-merging.</b> A removal re-merges a few chunks at each level, not one: {strv(100000, 7, "emean")} elements at 100,000 and K = 7, where one chunk of about 110 at each of about ten levels would be about 1,100.</li>
</ul>

<h3 id="treap-results">5.3 The maintained treap</h3>
<p><b>Built from 1,000 elements, it deletes any one with {tbv("element", 1000, "del_r", "{:.1f}")} node reads and {tbv("element", 1000, "del_w", "{:.2f}")} writes on average, and its root with {tbv("element", 1000, "root_dr")} reads and {tbv("element", 1000, "root_dw")} writes; named by content, persistent, {tbv("content", 1000, "del_w", "{:.2f}")} writes. Insertion writes more under both namings, as each rotation writes the rising node again.</b></p>
{tab_treap()}

<h2 id="related">6. Related work</h2>
<ul>
<li><b>Level trees and append</b>: Pugh and Teitelbaum, “Incremental computation via function caching” (POPL 1989), whose append levelTree.fumola implements; skip lists (Pugh, 1990).</li>
<li><b>Content-defined chunking</b>: rsync, and Merkle search trees as Prolly trees in Noms and Dolt; section 4.5’s threshold and section 4.3’s chunks cut where the contents say.</li>
<li><b>Uniquely represented structures</b>: Snyder (FOCS 1977), Andersson and Ottmann (SIAM J. Computing 1995), Sundar and Tarjan (STOC 1990), as Daniel Golovin’s thesis (CMU-CS-08-135, 2008) states them, with its B-treaps; Seidel and Aragon’s treap bounds (Algorithmica 1996). Snyder’s and Sundar and Tarjan’s papers were not read here.</li>
<li><b>Self-adjusting computation and granularity</b>: Acar’s self-adjusting sorts, whose O(log n) expected updates the random-position means test; Chen, Dunfield and Acar, “Type-Directed Automatic Incrementalization” (PLDI 2012), blocks chosen by type; Chen, Acar and Tangwongsan, “Functional Programming for Dynamic and Large Data with Self-Adjusting Computation” (ICFP 2014), probabilistic chunking, the rule section 4.3 follows with B = 2<sup>K</sup>. Their merge sort at 10<sup>7</sup> elements used 121 GB at B = 1 and 8 GB at B = 10,000; the graph here falls the same way with the chunk size.</li>
<li><b>Fumola’s namings</b> (fumola#92): <code>#inductive</code>, <code>#pathwise</code>, <code>#cartesian</code>, the starting point of section 4.1.</li>
</ul>

<h2 id="digging">7. Future work</h2>
<ol>
<li><b>Re-merging.</b> Why a removal re-merges a few chunks per level rather than one (section 5.2).</li>
<li><b>Insertion of a sticky element</b>, and compaction of placeholders: when, and at what cost.</li>
<li><b>Levels from windows</b>, in Fumola without symbols: windows of 1, 2 and 4 elements, on random data, sorted data and runs of repeats.</li>
<li><b>The threshold tree</b> in ^ticket(846)’s JavaScript Seq: node count, leaf-length tail, and insert, split, concat and walk times from a thousand to a million, against Immutable.js and @funkia/list.</li>
<li><b>Seq in Hazel</b>: a builtin <code>Seq(T)</code> in the interpreter and hazel-jit’s runtime, and whether Hazel’s incremental evaluator reuses equal subtrees by their hashes.</li>
</ol>

<h2 id="conclusion">8. Conclusion</h2>
<p><b>A sort run again after a live edit is a different problem from maintaining a sorted structure: it pays for its trace, and every division, merge and naming tried is linear when the edit moves the top of the division. Sticky ancestors fix that inside the graph of demanded computation, by letting just enough history into the input, and chunks make the graph coarse without making it unstable.</b> For Hazel this suggests level trees with arrays at the leaves for its sequences, sticky ancestors and chunks for code a user writes over them, and, where a livelit owns the edits, a maintained index beside the AST (^report(86)).</p>

<h2 id="method">A. How this was made</h2>
<ul>
<li><b>Fumola</b>: branch <code>exp/990-balanced-split</code>, release build, one run at a time on the laptop; seed 10 input with positional symbols. Repairs (Table 4): 6694a3f for the four level-tree sorts, f36778b for the three balanced ones, <code>tools/repair-sweep.py</code> and <code>tools/repair-table.py</code>, <code>STICKY=4</code> for the sticky rows; “root” is position 3 at 100 and 586 at 1,000. Chunks (Table 5): 9eccfb5, <code>tools/chunk-stream-table.py</code>, the root and 100 random positions at 10,000, 30 at 100,000, <code>STICKY=K+3</code>. The treap (Table 6): <code>tools/treap-update-bench.py</code>, every position, or 250 at random for <code>#content</code> at 1,000. Results in <code>085/data/</code>: repair-992.txt, repair-995.txt, stream-996.txt, treap-990.txt.</li>
<li><b>Work</b> is a repair’s fresh evaluations plus its re-evaluations; “elements touched” those chunks sorted and merges merged during the repair. Counting merged elements one at a time made a 2,000-element sort take 63 s, each count a write the graph records; counted once a chunk, 2.8 s.</li>
<li><b>The figures</b> are illustrations with made-up levels, drawn by <code>085/gen085.py</code>, except Figures 7 to 9, which plot the tables. The years and update costs in Table 2 are from memory, not checked. Section 4.5 is expectations from the structure, not measurements.</li>
</ul>

<h2 id="earlier">B. Earlier measurements</h2>
<p><b>Before <code>A.scratch</code>, an edit’s cost was measured as the difference between two whole runs, one with the element removed (the diff’s notEqual plus onlyRight nodes), and the balanced split’s stability in a JavaScript model. Section 5 supersedes them; they are kept for their data.</b></p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">rule</th><th>depth, 1,000</th><th>changed, 1,000</th><th>work, 1,000</th><th>depth, 10,000</th><th>changed, 10,000</th><th>work, 10,000</th></tr></thead><tbody><tr><td class="l">tree (the highest gap)</td><td>20</td><td>12.1</td><td>2.9</td><td>33</td><td>17.9</td><td>4.0</td></tr><tr><td class="l">median (the middle index)</td><td>7</td><td>122</td><td>4.9</td><td>11</td><td>2041</td><td>7.1</td></tr><tr><td class="l">third (the highest gap in the middle third)</td><td>11</td><td>9.9</td><td>2.1</td><td>15</td><td>13.6</td><td>2.0</td></tr></tbody></table></div>
<p class="note">One random insertion, mean of 200: “changed” is the subproblems not there before the edit, “work” the sum of their lengths over n. Leaves of 8 or fewer; <code>085/drivers/split-stability.mjs</code>.</p>
{tab_root()}
{tab_random()}
<p class="note">Two-run node diff (<code>A.Diff.nodeValsDiff</code>), every sort run to its last element; {NRAND[100]} random positions at 100, {NRAND[1000]} at 1,000. At random positions the mean grows {RATIO} for ten times the input: logarithmic in expectation fits, linear would be about 10×. <code>085/data/sweep-990.txt</code>.</p>
{tab_sticky()}
<p class="note">Sticky level 4, except the last column, level 3, at which position 68, the balanced division’s top cut at 100, is sticky. <code>085/data/sticky-992.txt</code>.</p>
{('<figure>' + FIG9 + '<figcaption>Figure 10. Chunks at the leaves only, 1,000 elements, by chunk level K: the graph per element, and one removal’s worst and mean work and elements re-sorted (dashed). Above level K every element still passed through a merge cell at each level, which is why section 4.3 chunks the input and streams too.</figcaption></figure>') if HAVE9 else ''}
{tab_chunks()}
<p class="note"><code>CHUNK=K STICKY=K+3 tools/repair-sweep.py chunked-inductive|chunked-cartesian 1000 100</code>; {CHUNK_COUNT:,} repairs, {CHUNK_WRONG} wrong. <code>085/data/chunk-996.txt</code>.</p>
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
    "Re-sorting incrementally against maintaining a sorted structure, side by side.",
    "Trees balanced by height and by size: what fixes each one’s shape, and what an update costs.",
    "The seven sorts measured in Fumola: each a division, a merge and a naming.",
    "Repairs inside a scratch: work for the root, the mean, the median and the worst of every position.",
    "Chunked input and chunk streams, at 10,000 and 100,000 elements: the graph from scratch, and for one removal the work and the elements it re-sorts or re-merges (sticky level K + 3; inductive naming, cartesian the same; the last row a degenerate edge case).",
    "The maintained treap: node reads and writes per delete and insert, by naming and input size.",
    "Split stability in the JavaScript model: one random insertion, mean of 200, by cut rule and input size.",
    "Removing the root’s symbol, as a two-run diff: changed nodes and their share of the run, at 100 and 1,000 elements.",
    "Removals at random positions, as a two-run diff: mean and median changed nodes, at 100 and 1,000 elements.",
    "Sticky ancestors against none, as a two-run diff: changed nodes at the root, at random positions, and at the balanced top cut.",
    "Chunks at the leaves, 1,000 elements: the graph from scratch, the work one removal costs, and the elements it re-sorts, by chunk level K (sticky level K + 3).",
]
_tn = [0]
def _caption(m):
    i = _tn[0]; _tn[0] += 1
    label = TABLE_LABELS[i] if i < len(TABLE_LABELS) else ""
    return f'<p class="tcap" id="table-{i + 1}"><b>Table {i + 1}.</b> {label}</p>\n' + m.group(0)
body = re.sub(r'<div class="wrap"><table', _caption, body)
NUMS = dict(re.findall(r'<h2 id="(\w+)">([0-9A-Z]+)\.', body))
o0 = body.index('<ol class="outline">'); o1 = body.index('</ol>', o0)
outl = body[o0:o1].replace('<ol class="outline">', '<ol class="outline" style="list-style: none; padding-left: 0">')
outl = re.sub(r'<li><a href="#(\w+)">', lambda m: f'<li>{NUMS.get(m.group(1), "")}. <a href="#{m.group(1)}">', outl)
body = body[:o0] + outl + body[o1:]
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))
STY = ("<style>.bg { fill: #ffffff; } .t { font: 700 15px system-ui, sans-serif; fill: #1f2328; } .m { font: 9px system-ui, sans-serif; fill: #5b6470; } .hi { stroke: #2563eb; } .lo { stroke: #9aa3ad; } .ar { fill: none; stroke: #16a34a; }"
       " @media (prefers-color-scheme: dark) { .bg { fill: #16181d; } .t { fill: #e8e6e3; } .m { fill: #a2a9b3; } .hi { stroke: #60a5fa; } .lo { stroke: #5b6470; } .ar { stroke: #4ade80; } }</style>")
bars = "".join(f'<line class="{"hi" if lv >= K else "lo"}" x1="{20 + g * 12}" y1="150" x2="{20 + g * 12}" y2="{150 - 10 - lv * 18}" stroke-width="{3 if lv >= K else 1.5}"/>' for g, lv in enumerate(LV))
thumb = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200">{STY}<rect class="bg" width="320" height="200"/>'
         f'<text class="t" x="16" y="28">Sorting under edits</text><text class="m" x="16" y="44">sticky ancestors and chunks</text>{bars}'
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
