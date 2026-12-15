#!/usr/bin/env python3
"""^report(97): adapton-lean, Adapton's graphical semantics in Lean 4, the fourth member of adapton-consensus
(^ticket(1066)). Matthew, 2026-12-13: "please create a WIP report about the Lean implementation".

The storage measurements are data/runs.jsonl: adapton-lean's `stress` probe and `mergesort` driver, lists against trees,
three rounds on the laptop (2 cores, nice). The other numbers are from adapton-lean's own runs, named where used."""
import html, json, math, os, re, statistics as st, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "096")); sys.path.insert(0, os.path.join(ROOT, "tools"))
import ill096
import dcg_style as D
E = lambda s: html.escape(str(s), quote=True)
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
TITLE = "Adapton in Lean: a Formal Semantics That Runs, and a Fourth Member of the Consensus"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json"))).get("097", "")
LEAN_SHA = "6ef7b0680b"
LEAN = "https://github.com/Adapton/adapton-lean"
CONS = "https://github.com/Adapton/adapton-consensus"

# ---- the storage measurements: the median of three rounds
ROWS = [json.loads(l) for l in open(os.path.join(HERE, "data", "runs.jsonl"))]
AGG = {}
for r in ROWS:
    d = {k: float(v) for k, v in re.findall(r"(\w+)=([\d.]+)", r["line"])}
    AGG.setdefault((r["probe"], r["args"], r["store"]), []).append(d)
def med(probe, args, store, key):
    xs = [x[key] for x in AGG.get((probe, args, store), []) if key in x]
    return st.median(xs) if xs else None
STRESS = ["100 20", "300 20", "1000 20", "3000 20", "1000 200", "10000 20"]
MS = "300 3 3 10"

def ms(x): return "—" if x is None else (f"{x / 1000:.2f} s" if x >= 1000 else f"{x:.0f} ms")
def table(head, body, label, n):
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {label}</p><div class="wrap"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"]
    for r in body: t.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return "".join(t) + "</table></div>"
FIG = [0]
def nf(): FIG[0] += 1; return FIG[0]
def fig(svg, cap):
    n = nf(); return f'<figure id="figure-{n}">{svg}<figcaption>Figure {n}. {cap}</figcaption></figure>'
def code(text, lang="lean"):
    return f'<pre class="code" data-lang="{lang}">{E(text)}</pre>'
def plain(text):
    return f'<pre class="plain">{E(text)}</pre>'

# ---------------------------------------------------------------- Figure: the consensus group
def fig_consensus():
    W, H = 900, 300
    o = [f'<svg class="ill" viewBox="0 0 {W} {H}" role="img" aria-label="Four members, one standard">']
    o.append('<rect x="350" y="105" width="200" height="86" rx="10" fill="none" stroke="var(--accent)" stroke-width="2.2"/>'
             '<text class="lbl" x="450" y="132" text-anchor="middle" font-weight="700">the standard</text>'
             '<text class="small" x="450" y="152" text-anchor="middle">standard/*.json, v3</text>'
             '<text class="small" x="450" y="170" text-anchor="middle">21,536 events · 2,772 nodes</text>'
             '<text class="small" x="450" y="185" text-anchor="middle">10,957 edges</text>')
    members = [(120, 60, "Fumola", "a language, in Rust"), (120, 230, "adapton-rs", "a Rust library"),
               (780, 60, "adapton-ml", "an OCaml library"), (780, 230, "adapton-lean", "a formalization, in Lean 4")]
    for x, y, name, what in members:
        lean = name == "adapton-lean"
        o.append(f'<rect x="{x - 95}" y="{y - 28}" width="190" height="56" rx="8" fill="{"color-mix(in srgb, var(--accent) 12%, var(--paper))" if lean else "var(--paper)"}" stroke="var(--ink)" stroke-width="{2 if lean else 1.2}"/>'
                 f'<text class="lbl" x="{x}" y="{y - 4}" text-anchor="middle" font-weight="700">{name}</text>'
                 f'<text class="small" x="{x}" y="{y + 14}" text-anchor="middle">{what}</text>')
        tx = 350 if x < 450 else 550; ty = 130 if y < 150 else 170
        sx = x + 95 if x < 450 else x - 95
        o.append(f'<path d="M{sx} {y} L{tx} {ty}" stroke="var(--muted)" stroke-width="1.4" fill="none" stroke-dasharray="{"0" if not lean else "0"}"/>')
        o.append(f'<text class="small" x="{(sx + tx) / 2}" y="{(y + ty) / 2 - 6}" text-anchor="middle">agrees</text>')
    o.append('<text class="small" x="450" y="232" text-anchor="middle">A change of semantics: any member proposes a new standard;</text>'
             '<text class="small" x="450" y="250" text-anchor="middle">it is adopted at four of four, every pull request merged together.</text>')
    o.append("</svg>")
    return fig("".join(o), "adapton-consensus: four members, one standard. Each member runs the same experiment and must log the same history, item for item; "
               "none is canonical, adapton-lean included. A member that drifts is made to agree again; a member that wants new semantics proposes them, and they are adopted when all four reproduce them.")

# ---------------------------------------------------------------- Figure: the poke example, before and after
def fig_poke():
    W, H = 900, 300; p = "f-poke"
    o = [f'<svg class="ill" viewBox="0 0 {W} {H}" role="img" aria-label="The graph of Fumola&apos;s poke test, before and after the poke">', D.defs(p)]
    def panel(ox, title, signaled):
        top, c7, t8 = (ox + 70, 70), (ox + 300, 200), (ox + 300, 70)
        q = []
        q.append(f'<text class="lbl" x="{ox + 20}" y="24" font-weight="600">{title}</text>')
        q.append(D.edge(p, top[0] + 14, top[1] + 10, c7[0] - 14, c7[1] - 10, "put"))
        q.append(D.edge(p, top[0] + 15, top[1] - 6, t8[0] - 15, t8[1] - 6, "put", curve=-14))
        q.append(D.edge(p, top[0] + 15, top[1] + 4, t8[0] - 15, t8[1] + 4, "force", "signaled" if signaled else None, curve=10))
        q.append(D.edge(p, t8[0], t8[1] + 13, c7[0], c7[1] - 14, "get", "signaled" if signaled else None))
        q.append(f'<circle cx="{top[0]}" cy="{top[1]}" r="12" fill="none" stroke="var(--muted)" stroke-width="1.6" stroke-dasharray="3 2"/>'
                 f'<text class="small" x="{top[0]}" y="{top[1] + 30}" text-anchor="middle">the top level</text>')
        q.append(D.thunk(*t8, "8 := thunk { @p }", side=True))
        q.append(D.cell(*c7, "7 := 1" if not signaled else "7 := 2 (poked)", side=True, state="changed" if signaled else None))
        q.append(f'<text class="small" x="{ox + 170}" y="58">1002 put</text><text class="small" x="{ox + 170}" y="104">1003 force</text>'
                 f'<text class="small" x="{ox + 120}" y="160">1001 put</text><text class="small" x="{ox + 306}" y="140">1004 get</text>')
        return "".join(q)
    o.append(panel(0, "After the first force: 8 read 1", False))
    o.append(panel(460, "After the poke: 1004, then 1003, signaled", True))
    o.append('<text class="small" x="20" y="270">Forcing 8 again repairs it: its get saw 1, the cell holds 2, so 8 is re-evaluated (Repair-reevaluated), edge 1004 leaves</text>'
             '<text class="small" x="20" y="288">the graph, a new get (1006) records 2, and the force returns 2.</text>')
    o.append("</svg>")
    return fig("".join(o), "Fumola’s pinned poke test, in Replayground’s colours and arrowheads (a thunk a blue circle, a cell a green square; puts teal with two heads, the force thick blue, the get thin blue; "
               "signaled edges magenta). The numbers are the edges’ ids, as the history logs them.")

# ---------------------------------------------------------------- Figure: lists against trees
def fig_storage():
    """time per history event against the live graph's size: the list's lookups scan, so its cost per event grows with
    the graph; the tree's barely does"""
    ser = []
    for store, col in (("list", "#b45309"), ("tree", "#2563eb")):
        pts = sorted((med("stress", a, "tree", "graphEdges"), med("stress", a, store, "run_ms") * 1000 / med("stress", a, store, "events"))
                     for a in STRESS if med("stress", a, store, "run_ms") is not None)
        ser.append((f"{store}s", col, "", pts))
    n = nf()
    f = ill096.plot(n, "Time per history event against the live graph's size, list storage and tree storage", ser, "live edges at the end of the run (log scale)",
                    "time per history event (log scale)",
                    "A run’s time per event in its history, against the size of its live graph, for the probe’s six runs: with the specification’s storage (association lists, orange) "
                    "and with balanced trees (blue). Medians of three runs on the laptop, adapton-lean "
                    f"<code>{LEAN_SHA}</code>. The tree’s last point is the 10,000-deep chain, whose forces each check the stack (section 7). Hover a point for its numbers.", xlog=True, ylog=True,
                    xticks=[500, 1000, 4000, 12000, 40000], xfmt=lambda v: f"{v:,.0f}", yfmt=lambda v: f"{v:,.1f} µs" if v < 10 else f"{v:,.0f} µs", legend_right=120)
    return f


# ---------------------------------------------------------------- Appendix A: the small tests, drawn from Lean's own histories
TESTS = os.path.join(HERE, "data", "tests")
def mt(x): return int(x[0] if isinstance(x, list) else x)
def state_at(h, M):
    """the graph after every item at meta-time <= M: each name's latest version, each live edge as it last stood"""
    nodes, edges = {}, {}
    for it in h["nodes"]:
        if mt(it["metaTime"]) <= M: nodes[it["nodeId"][0]] = it["node"]
    for it in h["edges"]:
        if mt(it["metaTime"]) <= M: edges[int(it["edgeId"])] = it["edge"]
    gone = {int(e["edgeId"]) for e in h["events"] if e["type"] == "removeEdge" and mt(e["metaTime"]) <= M}
    return nodes, {i: e for i, e in edges.items() if i not in gone}
def layout(h):
    """columns by distance from the top level, over every edge the run ever made; thunks above cells in a column"""
    succ = {}
    for it in h["edges"]:
        e = it["edge"]; succ.setdefault(e["source"][0], set()).add(e["target"][0])
    depth, frontier = {"Here": 0}, ["Here"]
    while frontier:
        nxt = []
        for a in frontier:
            for b in sorted(succ.get(a, ())):
                if b not in depth: depth[b] = depth[a] + 1; nxt.append(b)
        frontier = nxt
    order = []
    for it in h["nodes"]:
        nm = it["nodeId"][0]
        if nm not in order: order.append(nm)
    kind = {it["nodeId"][0]: it["node"]["type"] for it in h["nodes"]}
    cols = {}
    for nm in order:
        cols.setdefault(depth.get(nm, 1), []).append(nm)
    for d in cols: cols[d].sort(key=lambda nm: (kind[nm] != "thunk", order.index(nm)))
    pos = {"Here": (0, 0)}
    for d, nms in cols.items():
        for i, nm in enumerate(nms): pos[nm] = (d, i)
    return pos, max(len(v) for v in cols.values()) if cols else 1, max(cols) if cols else 1
def panel(h, M, title, ox, pos, pw, p, rows, oy=0):
    nodes, edges = state_at(h, M)
    dx = min(210, (pw - 110) / max(1, max(c for c, _ in pos.values())))
    P = {nm: (ox + 50 + c * dx, oy + 80 + r * 105) for nm, (c, r) in pos.items()}
    o = [f'<text class="lbl" x="{ox + 10}" y="{oy + 26}" font-weight="600">{E(title)}</text>']
    live = [(i, e) for i, e in sorted(edges.items()) if e["source"][0] in P and e["target"][0] in P]
    count = {}
    for _, e in live: count[(e["source"][0], e["target"][0])] = count.get((e["source"][0], e["target"][0]), 0) + 1
    SPREAD = {1: [0], 2: [-28, 28], 3: [-34, 0, 34], 4: [-40, -14, 14, 40]}
    seen = {}
    for i, e in live:
        a, b = e["source"][0], e["target"][0]
        k = {"forceBegin": "force"}.get(e["action"]["type"], e["action"]["type"])
        n = seen.get((a, b), 0); seen[(a, b)] = n + 1
        curve = SPREAD[min(count[(a, b)], 4)][min(n, 3)]
        (x1, y1), (x2, y2) = P[a], P[b]
        L = math.hypot(x2 - x1, y2 - y1) or 1
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        o.append(D.edge(p, x1 + ux * 14, y1 + uy * 14, x2 - ux * 15, y2 - uy * 15, k, "signaled" if e.get("status") == "signaled" else None, curve=curve))
        # (the label at the curve's apex, a little beyond it; a straight edge's above its middle)
        off = curve * 0.5 + (9 if curve > 0 else -9 if curve < 0 else -9)
        mx, my = (x1 + x2) / 2 - uy * off, (y1 + y2) / 2 + ux * off
        under = "…" if e["action"]["type"] == "forceBegin" else ""
        o.append(f'<text class="small"{D.HALO} x="{mx:.0f}" y="{my + 3:.0f}" text-anchor="middle">{i} {k}{under}</text>')
    hx, hy = P["Here"]
    o.append(f'<circle cx="{hx}" cy="{hy}" r="12" fill="none" stroke="var(--muted)" stroke-width="1.6" stroke-dasharray="3 2"/>'
             f'<text class="small" x="{hx}" y="{hy + 30}" text-anchor="middle">the top level</text>')
    for nm, nd in nodes.items():
        x, y = P[nm]
        if nd["type"] == "thunk":
            res = nd.get("result")
            o.append(D.thunk(x, y, f"{nm}" + (f" ⇒ {res[1]}" if res else "")))
        else:
            o.append(D.cell(x, y, f"{nm} = {nd['value']}"))
    return "".join(o)
def fig_test(name, panels, cap):
    h = json.load(open(os.path.join(TESTS, f"{name}.json")))
    pos, rows, cols = layout(h)
    # (side by side when each panel has room, else one above the other, each the figure's width)
    stack = cols * 190 + 110 > 900 / len(panels)
    W = 900; ph = 80 + rows * 105 + 20; pw = W if stack else W / len(panels); H = ph * len(panels) if stack else ph
    p = f"f-{name}"
    o = [f'<svg class="ill" viewBox="0 0 {W} {H:.0f}" role="img" aria-label="{E(name)}: its graph at {len(panels)} moments">', D.defs(p)]
    for j, (M, title) in enumerate(panels):
        if stack:
            o.append(panel(h, M, title, 0, pos, pw, p, rows, oy=j * ph))
            if j: o.append(f'<line x1="10" y1="{j * ph:.0f}" x2="{W - 10}" y2="{j * ph:.0f}" stroke="var(--line)"/>')
        else:
            o.append(panel(h, M, title, j * pw, pos, pw, p, rows))
            if j: o.append(f'<line x1="{j * pw:.0f}" y1="10" x2="{j * pw:.0f}" y2="{H - 10:.0f}" stroke="var(--line)"/>')
    o.append("</svg>")
    return fig("".join(o), f"<code>{name}</code>, drawn from adapton-lean’s own history of it (data/tests/{name}.json): " + cap)


# ---------------------------------------------------------------- section 3: the four cores, by size
CORE = json.load(open(os.path.join(HERE, "data", "core-size.json")))
COMPLEX = {
    "Fumola": (7, "the engine of a whole language: names with symbolic space and time, the archivist and editor roles, regions that delegate the graph’s operations, undelay, and its history handed to programs as values"),
    "adapton-rs": (5, "Adapton’s algorithm (signal, then repair; the double-use check) in two modes, performance and history, over persistent tries, with Rust’s ownership and typing to thread through"),
    "adapton-ml": (4, "the same algorithm and the same two modes; a garbage collector and structural comparison take away most of the plumbing"),
    "adapton-lean": (4, "the same algorithm in history mode alone, as total functions on fuel, plus the calculus’s expression rules, two storages behind one interface, and the derivation it builds"),
}
LANG = {"rust": "Rust", "ocaml": "OCaml", "lean": "Lean 4"}
def fig_core():
    W, H = 900, 250; x0, scale = 170, 440 / max(r["engine_lines"] + r["history_lines"] for r in CORE)
    o = [f'<svg class="ill" viewBox="0 0 {W} {H}" role="img" aria-label="Each member&apos;s core semantics in lines of code">']
    for i, r in enumerate(CORE):
        y = 30 + i * 50
        e, h = r["engine_lines"] * scale, r["history_lines"] * scale
        o.append(f'<text class="lbl" x="{x0 - 10}" y="{y + 15}" text-anchor="end" font-weight="600">{r["system"]}</text>'
                 f'<text class="small" x="{x0 - 10}" y="{y + 30}" text-anchor="end">{LANG[r["language"]]}</text>'
                 f'<rect x="{x0}" y="{y}" width="{e:.1f}" height="24" rx="3" fill="#2563eb"/>'
                 f'<rect x="{x0 + e + 2:.1f}" y="{y}" width="{h:.1f}" height="24" rx="3" fill="#0e7490" fill-opacity=".7"/>'
                 f'<text class="small" x="{x0 + e + h + 10:.1f}" y="{y + 16}">{r["engine_lines"]:,} + {r["history_lines"]:,} lines · complexity {COMPLEX[r["system"]][0]}/10</text>')
    o.append(f'<rect x="{x0}" y="{H - 26}" width="14" height="10" fill="#2563eb"/><text class="small" x="{x0 + 20}" y="{H - 17}">the engine</text>'
             f'<rect x="{x0 + 110}" y="{H - 26}" width="14" height="10" fill="#0e7490" fill-opacity=".7"/><text class="small" x="{x0 + 130}" y="{H - 17}">its history: types, and how it is handed out</text>')
    o.append("</svg>")
    return fig("".join(o), "Each member’s core semantics, in lines of code without comments or blank lines, at the commit adapton-consensus pins: the engine (blue), and its history (teal). "
               "The complexity is a judgment, on a scale where 10 is a protocol like distributed consensus (Table 1).")
def tab_core(n):
    body = []
    for r in CORE:
        body.append([f"<b>{r['system']}</b><br><code>{r['commit']}</code>", LANG[r["language"]],
                     "<br>".join(f"<code>{os.path.basename(os.path.dirname(f)) + '/' if 'graphical' in f else ''}{os.path.basename(f)}</code>" for f in r["engine_files"]),
                     f"{r['engine_lines']:,} lines<br>{r['engine_chars']:,} chars",
                     "<br>".join(f"<code>{os.path.basename(f)}</code>" for f in r["history_files"]),
                     f"{r['history_lines']:,} lines<br>{r['history_chars']:,} chars",
                     f"<b>{r['engine_lines'] + r['history_lines']:,}</b> lines<br>{r['engine_chars'] + r['history_chars']:,} chars",
                     f"<b>{COMPLEX[r['system']][0]}</b>: {COMPLEX[r['system']][1]}"])
    return table(["member", "language", "engine", "", "history", "", "core", "complexity (1–10)"], body,
                 "The four cores. Lines are those with code once comments and blank lines are gone; characters are their non-whitespace characters (count_core.py; data/core-size.json). "
                 "Fumola’s history is its handing to Fumola programs (peek_value.rs), since its JSON writer is written in Fumola; the others’ history files include their JSON writers. "
                 "Lean’s engine includes its calculus’s expression rules and its two storages. The complexity is a judgment, not a measurement: 1 is a memo table, 5 Adapton’s algorithm itself, 10 a protocol like distributed consensus.", n)

# ---------------------------------------------------------------- tables
def tab_syntax(n):
    rows = [
        ["<code>put n e</code>", "<code>n := e</code>", "put the value of <code>e</code> under the name <code>n</code>, in the current space: a cell, or a thunk node when <code>e</code> is a thunk; its value is the pointer"],
        ["<code>get p</code>", "<code>@p</code>", "read the cell <code>p</code> points to, recording a get edge"],
        ["<code>force p</code>", "<code>force p</code>", "demand the thunk <code>p</code> points to: its cached result, repaired if need be, or its body run; recording a force edge"],
        ["<code>thunk e</code>", "<code>thunk { e }</code>", "suspend <code>e</code>, capturing only the variables it names (Fumola’s rule since Adapton/fumola#162)"],
        ["<code>poke p e</code>", "<code>A.poke(p, e)</code>", "write a cell with no allocation edge, as a counter is written; still signals its readers"],
        ["<code>peek p d</code>", "<code>A.peek(p)</code>", "read a cell with no edge (or <code>d</code> if there is none)"],
        ["<code>within s e</code>", "<code>do within space s { e }</code>", "evaluate <code>e</code> with names taken inside the space <code>s</code>: <code>s(n)</code>"],
        ["<code>sym</code>, <code>symCall</code>, <code>symTag</code>, <code>symOf</code>, <code>symLevel</code>", "<code>`n</code>, <code>s(t)</code>, <code>s-`t</code>, <code>3</code>, <code>prim \"symbolLevel\"</code>", "names, and a name’s level (SipHash-1-3 over its printed form, as every member computes it)"],
        ["<code>var</code>, <code>lam</code>, <code>app</code>, <code>fix</code>, <code>lett</code>", "<code>x</code>, <code>func</code>, application, recursion, <code>let</code>", "the lambda calculus: closures capture only the variables their body names, as thunks do"],
        ["<code>nat</code>, <code>bool</code>, <code>prim</code>, <code>ite</code>; <code>pair</code>, lists, options", "literals, operators, <code>if</code>; records and variants", "data, as nested pairs: a list cell is (element, symbol, next cell)"],
    ]
    rows = [[r[0].replace("<code>", '<code data-lang="lean">'), r[1].replace("<code>", '<code data-lang="fumola">'), r[2]] for r in rows]
    return table(["form", "Fumola", "what it does"], rows, "The core calculus: Adapton’s primitives first, then the lambda calculus and data it needs. Every form is a constructor of <code>Exp</code> (AdaptonLean/Syntax.lean).", n)

def tab_rules(n):
    rows = [
        ["Put-new", "a put whose name holds nothing, or something different", "addNode (pokeNode for a poke), then addEdge for the put; if something was there, Signal"],
        ["Put-match", "a put of exactly what the name holds", "addEdge for the put; nothing else changes"],
        ["Poke-new, Poke-match", "a poke", "as the puts, with no allocation edge"],
        ["Signal", "a changed node with a reader that could be marked", "signalingBegin; edgeSignaled for each misaligned reader, then up through forces only; signalingEnd"],
        ["Force-miss", "a thunk with no result", "addEdge for the force, forceBegin (cacheMiss), then Evaluate"],
        ["Force-hit", "a cached result, its trace clean", "forceBegin (cacheHit), forceEnd"],
        ["Force-repair", "a cached result, a signaled edge in its trace", "forceBegin (cacheHit), repairBegin, then Repair-aligned or Repair-reevaluated"],
        ["Repair-aligned", "every signaled edge in the trace still holds", "edgeAligned for each (forcing a forced thunk on the edge’s behalf), repairEnd aligned, forceEnd"],
        ["Repair-reevaluated", "some edge no longer holds", "removeEdge for the old trace, addNode for a new version, repairEnd reevaluated, then Evaluate"],
        ["Evaluate", "running a thunk’s body", "its edges become its trace; forceEnd, updateEdge for the demand edge"],
    ]
    return table(["rule", "when", "what it logs"], rows, "The graphical rules: each is a function of the evaluator (AdaptonLean/Engine.lean), and an instance of each in the derivation the run builds. Every step ticks the meta-time as Fumola’s graphical engine does.", n)

def tab_counts(n):
    eng = [("Put-new", 885), ("Put-match", 495), ("Poke-new", 762), ("Signal", 381), ("Force-miss", 725), ("Force-hit", 712),
           ("Force-repair", 797), ("Repair-aligned", 597), ("Repair-reevaluated", 200), ("Evaluate", 925)]
    exp = [("E-var", 1563730), ("E-app", 564920), ("E-prim", 462692), ("E-nat", 440001), ("E-caseCons", 293659), ("E-lam", 246741),
           ("E-ifFalse", 156602), ("E-fst", 70719), ("E-let", 64599), ("E-snd", 46495)]
    body = [[a, f"{b:,}", c, f"{d:,}"] for (a, b), (c, d) in zip(eng, exp)]
    body.append(["<b>all graphical rules</b>", "<b>6,479</b>", "<b>all rules</b>", "<b>4,105,460</b>"])
    return table(["graphical rule", "instances", "expression rule (the ten most)", "instances"], body,
                 "The derivation of the standard’s merge sort (300 elements, K = 3, 20 removals), counted by rule. adapton-lean <code>b9acadb</code>, one run.", n)

def tab_storage(n):
    body = []
    for a in STRESS + [None]:
        if a is None:
            probe, args, label = "mergesort", MS, "merge sort (the standard)"
            ev = "21,536"
        else:
            probe, args = "stress", a
            nn, ed = a.split(); label = f"probe, {int(nn):,} × {ed}"
            ev = f"{med(probe, args, 'tree', 'events'):,.0f}"
        l, t = med(probe, args, "list", "run_ms"), med(probe, args, "tree", "run_ms")
        ge = med(probe, args, "tree", "graphEdges")
        body.append([label, ev, "—" if ge is None else f"{ge:,.0f}", ms(l), ms(t), "—" if not l else f"{l / t:.1f}×",
                     f"{med(probe, args, 'tree', 'rss') / 1024:,.0f} MB"])
    return table(["run", "events", "live edges at the end", "lists", "trees", "lists ÷ trees", "memory (trees)"], body,
                 f"Lists against trees: a run’s time (the evaluation, not the start-up), medians of three on the laptop, adapton-lean <code>{LEAN_SHA}</code>. "
                 "Memory is the process’s peak, the same for both to within 1%. The probe at 10,000 × 20 was not run with lists.", n)

def tab_where(n):
    return table(["", ""], [
        ["adapton-lean", f'<a href="{LEAN}">Adapton/adapton-lean</a> at <code>{LEAN_SHA}</code> (the report’s runs); the merge sort’s agreement first at <code>b9acadb</code>'],
        ["the consensus", f'<a href="{CONS}">Adapton/adapton-consensus</a>; Lean joins in Adapton/adapton-consensus#1 (HISTORY entry 5)'],
        ["storage runs", '<a href="https://github.com/matthewhammer/hazel-performance-analysis/tree/main/097/data">097/data/runs.jsonl</a>: each run’s own report line (events, nodes, edges, run time) and /usr/bin/time’s peak memory and wall time'],
        ["machine", "the laptop: 2 cores (taskset -c 0-1), nice 10, Lean 4.36.0, compiled with Lake’s defaults"],
    ], "Where the numbers come from.", n)

# ---------------------------------------------------------------- listings
EXP = '''inductive Exp where
  -- Adapton's primitives
  | put (name e : Exp)          -- n := e
  | get (p : Exp)               -- @p
  | force (p : Exp)             -- force p
  | thunk (e : Exp)             -- thunk { e }
  | poke (p e : Exp)            -- A.poke(p, e)
  | peek (p dflt : Exp)         -- A.peek(p)
  | within (s e : Exp)          -- do within space s { e }
  -- names
  | sym (s : Sym) | symCall (f a : Exp) | symTag (s t : Exp) | symOf (e : Exp) | symLevel (s : Exp)
  -- the lambda calculus
  | var (x : String) | lam (x : String) (e : Exp) | app (f a : Exp)
  | fix (f x : String) (e : Exp) | lett (x : String) (e₁ e₂ : Exp)
  -- data
  | nat (n : Nat) | bool (b : Bool) | unit | prim (op : Prim) (a b : Exp) | ite (c t e : Exp)
  | pair (a b : Exp) | fst (e : Exp) | snd (e : Exp)
  | nil | cons (h t : Exp) | caseList (e enil : Exp) (h t : String) (econs : Exp)
  | none | some (e : Exp) | caseOpt (e enone : Exp) (x : String) (esome : Exp)'''

TEST = '''-- Fumola: force (1 := thunk { force (2 := thunk { 44 }) })
def testEventsProg : Exp := force (put (nat 1) (thunk (force (put (nat 2) (thunk (nat 44))))))

theorem test_events :
    eventsOf testEventsProg = some
      [ (1, .addNode (n 1 1)), (1, .addEdge 1001), (2, .addEdge 1002), (2, .forceBegin 1002 none),
        (3, .addNode (n 2 3)), (3, .addEdge 1003), (4, .addEdge 1004), (4, .forceBegin 1004 none),
        (5, .forceEnd 1004), (5, .updateEdge 1004), (6, .forceEnd 1002), (6, .updateEdge 1002) ] := by
  decide +kernel'''

FORCE = '''def forceNamed : Nat → Option Nat → Sym → M σ Value
  | 0, _, _ => throw "out of fuel"
  | f + 1, repairing, id => do
    tick
    let t ← thunkNode id
    let rule : Rule := match t.result with
      | some _ => if thunkDirty (← get) id then .forceRepair id else .forceHit id
      | none => .forceMiss id
    withRule rule <|
    match t.result with
    | some (rm, r) => do
      let eid ← match repairing with
        | some x => pure x
        | none => newEdge id m (.force (some r))     -- (no addEdge event, as Fumola's)
      ev (.forceBegin eid (some rm))
      if !thunkDirty (← get) id then
        ev (.forceEnd eid); pure r                    -- Force-hit
      else
        ev (.repairBegin (nodeId (← get) id))
        repair f id nid eid t.trace                   -- Force-repair
    | none => do
      let eid ← ... newEdge id m (.force none); ev (.addEdge x) ...
      ev (.forceBegin eid none)
      evaluate f id eid                               -- Force-miss'''

DERIV = '''inductive Deriv where
  | node (rule : Rule) (body : List Item)    -- a rule instance
inductive Item where
  | log (e : Entry)                          -- an entry its own step logs
  | sub (d : Deriv)                          -- the derivation of a premise

def Deriv.history (d : Deriv) : History := historyOfEntries d.entries
def State.history (s : State σ) : History := s.deriv.history   -- the state keeps no other log'''

MEMO = '''/-- `force (name := thunk { f(arg) })`: a memoized call, the thunk naming only `f` and its argument -/
def memo (name : Exp) (f : String) (arg : Exp) : Exp :=
  lett "$a" arg (force (put name (thunk (app (v f) (v "$a")))))

("left",  memo (symCall (v "cut") (txt "CL")) "bcr" (pair (bool false) (tup [v "xs", v "best", v "kk", v "le", v "nil"]))),
("right", memo (symCall (v "cut") (txt "CR")) "bcr" (pair (bool true) (tup [v "bestCell", v "k", v "best", v "kk", v "le", v "nil"])))'''

STORE = '''class Store (σ : Type) where
  empty : σ
  getNode : σ → Sym → Option Node
  setNode : σ → Sym → Node → σ
  getEdge : σ → Nat → Option Edge
  setEdge : σ → Nat → Edge → σ          -- a new edge, or a new state of one
  eraseEdge : σ → Nat → σ
  readers : σ → Sym → List Nat          -- the live edges into a node, in id order
  edgeCount : σ → Nat
  getVersion : σ → Sym → Option Nat
  setVersion : σ → Sym → Nat → σ

instance : Store ListGraph := ...   -- association lists: the specification, which the kernel evaluates
instance : Store TreeGraph := ...   -- balanced trees and a readers index: for runs of real size'''

DERIV_OUT = open(os.path.join(HERE, "data", "derivation-poke.txt")).read().rstrip()

# ---------------------------------------------------------------- the numbers the prose uses
L1, T1 = med("stress", "3000 20", "list", "run_ms"), med("stress", "3000 20", "tree", "run_ms")
L2, T2 = med("stress", "1000 200", "list", "run_ms"), med("stress", "1000 200", "tree", "run_ms")
LM, TM = med("mergesort", MS, "list", "run_ms"), med("mergesort", MS, "tree", "run_ms")
N = dict(l1=ms(L1), t1=ms(T1), r1=f"{L1 / T1:.0f}×", l2=ms(L2), t2=ms(T2), r2=f"{L2 / T2:.0f}×", lm=ms(LM), tm=ms(TM), rm=f"{LM / TM:.1f}×")

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 097 · Adapton, formal semantics · 2026-12-13, revised {updated} MST · <span class="wip">work in progress</span> · ^ticket(1066), after <a href="../096/">report 096</a></p>
<h1>{TITLE}</h1>
<p class="subtitle">Matthew, 2026-12-13: “please create a WIP report about the Lean implementation”.</p>
<p class="main-idea"><b>The main idea.</b> Adapton now has four members that must log the same history for the same program: Fumola, adapton-rs, adapton-ml, and adapton-lean, which states Adapton’s graphical semantics in Lean 4. Lean’s evaluator runs, so it is checked against the others like any member, and it builds a derivation tree as it goes, so its histories are something Lean can reason about.</p>
<ul class="findings">
<li><b>It agrees:</b> the standard’s merge sort, written in Lean’s core calculus, logs the standard’s 21,536 events, 2,772 nodes and 10,957 edges, item for item, on its first full run (<a href="#agree">6</a>).</li>
<li><b>Histories come from derivations:</b> the run’s derivation has 4.1 million rule instances, 6,479 of them graphical; the history is read off it (<a href="#derivations">6</a>).</li>
<li><b>Four cores:</b> the same semantics in 600 lines of OCaml, 760 of Lean, 1,080 of Rust as a library and 2,200 of Rust as a language’s engine (<a href="#cores">3</a>).</li>
<li><b>Fumola’s pinned tests are theorems</b> the Lean kernel checks (<a href="#role">2</a>).</li>
<li><b>Maps matter where the graph is big:</b> trees run the probe {N["r1"]}–{N["r2"]} faster than lists, but the merge sort only {N["rm"]}, its time going to evaluation (<a href="#maps">7</a>).</li>
</ul>
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#consensus">adapton-consensus: one standard, four members</a></li>
<li>2. <a href="#role">The role of Lean</a></li>
<li>3. <a href="#cores">Four cores, compared</a></li>
<li>4. <a href="#syntax">A tour of the core calculus</a></li>
<li>5. <a href="#rules">A tour of the evaluation rules</a></li>
<li>6. <a href="#derivations">Derivations, histories, and the standard experiment</a></li>
<li>7. <a href="#maps">Lists and maps: running at the consensus’s scale</a></li>
<li>8. <a href="#next">What next</a></li>
<li>9. <a href="#method">How this was put together</a></li>
<li>Appendix A. <a href="#appendix-a">The small tests, drawn</a></li>
</ol>

<h2 id="consensus">1. adapton-consensus: one standard, four members</h2>
<p><b>Adapton’s semantics is whatever its members agree on, and the agreement is checked, item for item, on every change.</b> <a href="{CONS}">adapton-consensus</a> holds a shared experiment (report 092’s lazy incremental merge sort: 300 elements, chunk level K = 3, 20 removals, each repaired) and the history its members agreed on, the <i>standard</i>. A history is every event, node version and edge, in order, with Fumola’s identities: a node is its name, its time and the meta-time of its version; edges are numbered from 1001. Agreement means the same items in the same order, up to how each language prints values and functions.</p>
{fig_consensus()}
<p><b>Every member keeps to it, and any member may change it.</b> A pull request to a member runs the experiment and compares with the standard. A change that drifts fails, says where, and agrees again before it merges. A change of semantics goes the other way: the proposer opens a pull request to adapton-consensus that updates the standard and says what changes and why, the others follow with analogous changes, and it is adopted only when all four reproduce it, every pull request merging together. No member is canonical. The first decision made this way was how a thunk is compared: by the variables its body names, not by everything in scope.</p>
<p><b>Lean joined on 2026-12-13</b> (Adapton/adapton-consensus#1, merged): the consensus’s CI now builds adapton-lean at its pin and runs it beside the other three on every change.</p>
<p><b>Since this report was first written, the standard is at version 3 (adopted 2026-12-15, four of four, Adapton/adapton-consensus#9).</b> It holds four experiments: this report’s merge sort, unchanged; <code>typecheck</code> (report 098’s, version 2); and two for the list-tree incremental isomorphism, <code>listtree-list</code> and <code>listtree-tree</code>, the merge sort’s treeFromList preparation step with edits made to the list or to the tree. And the standard now has three parts, all read from the one history: the histories agree; where each timed span begins and ends agrees (<code>timeBegin</code>, <code>timeEnd</code>, taking no meta-time); and the engine’s counts within each span agree (puts, gets, forces, misses, re-evaluations, reuses). Lean reproduces all three, the counts included (section <a href="#derivations">6</a>). The numbers in this report are from the merge sort under version 1, whose history version 3 keeps unchanged.</p>

<h2 id="role">2. The role of Lean</h2>
<p><b>adapton-lean is a formalization that runs: a fourth point of agreement that can also be reasoned about.</b> Fumola, adapton-rs and adapton-ml are implementations, written to be used. adapton-lean is written to be read and proved about. It states Adapton’s graphical semantics in Lean 4, as Fumola’s graphical engine in history mode does it, over a small core calculus with Adapton’s primitives. Its evaluator runs, to give concrete histories for testing, so the consensus checks it like any member. It is an equal member: it counts in the four of four, and its output is no more canonical than the others’.</p>
<p><b>What it proves today is small, and checked by the kernel.</b> Fumola’s own pinned histories (its <code>test_events</code>, and the poke tests adapton-rs and adapton-ml share) are theorems about the evaluator, decided by Lean’s kernel with <code>decide +kernel</code>, so no compiled code is trusted:</p>
{code(TEST)}
<p>Later, for Lean to agree to a change of semantics, its theorems about from-scratch consistency (that a repaired result equals a from-scratch run’s) will be redone for the new semantics too. That is the point of having a formal member: a proposed change must not only reproduce the new standard but keep its proofs.</p>

<h2 id="cores">3. Four cores, compared</h2>
<p><b>The same semantics takes 600 lines of OCaml, 760 of Lean, 1,080 of Rust as a library, and 2,200 of Rust as a language’s engine.</b> Each member’s core is its engine (put, get, force, signal, repair, evaluation) and its history, counted without comments or blank lines, at the commit the consensus pins. They agree item for item on the standard’s 21,536 events; what differs is what each must carry besides the algorithm.</p>
{fig_core()}
{tab_core(1)}
<p><b>OCaml is the smallest, and Lean is close behind despite carrying more.</b> A garbage collector and structural comparison spare adapton-ml the ownership and type plumbing adapton-rs threads through the same two modes. adapton-lean has one mode but must make everything total and explicit: fuel, the state as data, two storages, the derivation, and the expression rules its own calculus needs. Fumola’s engine is the largest because it serves a language: symbolic time, its two roles, regions, and histories as values all live there. None of this changes the algorithm, whose complexity sits in the middle of the scale for all four: signaling and demand-driven repair, with the double-use check, are subtle but far from a distributed protocol.</p>

<h2 id="syntax">4. A tour of the core calculus</h2>
<p><b>The calculus is Fumola’s core: Adapton’s primitives, names, and just enough lambda calculus and data to write the standard’s merge sort.</b> Every form is a constructor of one inductive type:</p>
{code(EXP)}
{tab_syntax(2)}
<p><b>The primitives are the graph’s; the rest is ordinary.</b> <code>put</code>, <code>get</code> and <code>force</code> are the three actions an edge can record, and <code>thunk</code> makes what <code>force</code> demands. Names are first-class symbols, and <code>within</code> puts every name made inside a space under that space, as <code>cmerge(cut)</code> holds a merge’s rests. <code>poke</code> and <code>peek</code> are the two ways around the graph’s bookkeeping that the experiment needs: counters are poked, and the sticky level is peeked.</p>
<p><b>A thunk’s identity is its body and the variables it names.</b> Whether a put matches what is already under its name decides whether a thunk keeps its result, so it must be decided as the other members decide it. adapton-ml compares a thunk’s function and argument; Fumola, since Adapton/fumola#162, the variables its body names. Lean captures exactly those variables, and writes every memoized call as <code>f(arg)</code>, so the two coincide:</p>
{code(MEMO)}
<p>Closures (<code>lam</code>, <code>fix</code>) capture the same way, so a function passed inside a thunk’s argument (the merge sort’s comparison, <code>le</code>) compares equal from run to run, as a top-level OCaml function does.</p>

<h2 id="rules">5. A tour of the evaluation rules</h2>
<p><b>The evaluator is a set of mutually recursive functions, one per rule, each logging what Fumola’s graphical engine logs at that step.</b> An expression has a rule per form (E-var, E-app, E-put, …); the graph has the rules below, which the expression rules for <code>put</code>, <code>get</code>, <code>force</code> and <code>poke</code> call into.</p>
{tab_rules(3)}
<p><b>A force is three rules, chosen by the thunk’s state.</b> With no result, it is a miss and the body runs. With a result and a clean trace, it is a hit. With a signaled edge in its trace, it is a repair: Algorithm 1 of “Incremental computation with names” (OOPSLA 2015), walking the trace in order, forcing each forced thunk on its edge’s behalf, until every edge realigns or one does not and the thunk runs again:</p>
{code(FORCE)}
<p><b>Every function takes fuel, so every function is total.</b> Each recursive call spends one, structurally, so Lean accepts the definitions without a termination proof and the kernel can evaluate them; running out is an error, never a wrong answer.</p>
{fig_poke()}
<p>The example in Figure {FIG[0]} is Fumola’s pinned poke test, run to its repair. Its derivation, with the expression rules left out, is the rules and the events each logs, nested as they ran:</p>
{plain(DERIV_OUT)}

<h2 id="derivations">6. Derivations, histories, and the standard experiment</h2>
<p id="agree"><b>A derivation is data, and the history is read off it.</b> The evaluator builds the derivation as it runs: each rule instance is a node whose body is, in order, the entries its own step logs and the derivations of its premises. The state keeps no other log, so every history the evaluator reports is, by definition, a derivation’s:</p>
{code(DERIV)}
<p><b>The standard’s merge sort runs in the calculus and agrees with the standard on its first full run.</b> <code>AdaptonLean/MergeSort.lean</code> writes report 092’s balanced chunk sort in the calculus, following adapton-ml’s port effect for effect: the same names for every cell and thunk, the same effects in the same order. Chunks are lists, and a merge accumulates cons cells and reverses them, as the OCaml port’s list version does. Its history agrees with <code>standard/mergesort.json</code> item for item: 21,536 events, 2,772 nodes and 10,957 edges, and all 21 outputs are right. Under adapton-consensus’s runner, Lean and adapton-ml agree on all three parts, edge statuses included.</p>
<p><b>Under version 3, Lean defines a span and its counts from the derivation too, as it defines the history (Adapton/adapton-lean#3).</b> A span is a rule, <code>timed l e</code>: one rule instance whose premise is the derivation of <code>e</code>, its label and the meta-times it began and ended. Its <code>timeBegin</code> and <code>timeEnd</code> events are read off that instance, so the history is still a function of the derivation alone. The counts on <code>timeEnd</code> are the graphical rule instances in the span’s premise: puts are Put-new and Put-match; gets, E-get and E-getAt; forces, the program’s own E-force and E-forceAt; misses, Force-miss; re-evaluations, Repair-reevaluated; reuses, Force-hit and Repair-aligned. Each count is a number of rule instances, which adapton-ml and adapton-rs keep as counters, and all three agree on every span of both list-tree experiments.</p>
{tab_counts(4)}
<p><b>The derivation is big, and almost all of it is evaluation.</b> 4.1 million rule instances, 1.6 million of them a variable’s lookup; the graphical rules are 6,479. Printed in full, its outline is 2.9 GB, most of it indentation. The graphical part alone, with the expression rules between them flattened, is 28,016 lines, nested up to 36 deep, and is <a href="{LEAN}/blob/main/examples/mergesort/derivation-engine.txt">kept in the repository</a>.</p>

<h2 id="maps">7. Lists and maps: running at the consensus’s scale</h2>
<p><b>The graph’s storage is a parameter: association lists, which the kernel can evaluate, for the theorems; balanced trees for runs.</b> The first version kept nodes, edges and versions in association lists, which read as a specification and which the kernel can evaluate, but where every lookup scans and a run grows quadratically with its graph. Lean’s maps (<code>Std.TreeMap</code>, <code>Lean.RBMap</code>) cannot replace them outright: the kernel cannot evaluate either, not even the derived comparison on symbols, so the theorems would be lost. So the engine is written once against an interface, with two instances:</p>
{code(STORE)}
<p>The two are not yet proved equivalent; on every program tried (the probe at three sizes) they give the same history, compared in Lean. A proof is planned (<a href="#next">8</a>).</p>
{fig_storage()}
{tab_storage(5)}
<p><b>Trees win where the graph is big: {N["r1"]} on the probe at 32,000 events ({N["l1"]} against {N["t1"]}), and {N["r2"]} at 311,000 ({N["l2"]} against {N["t2"]}).</b> The probe is a chain of N thunks over N cells, each the sum of its cell and the next thunk, with pokes and repairs; its graph holds thousands of live edges, and every put, get and signal looks one up. <b>On the merge sort itself the difference is {N["rm"]} ({N["lm"]} against {N["tm"]}, Table 5).</b> Its live graph stays small while its derivation is large: the time goes to evaluating 4.1 million expression rules, not to finding edges. Lists would have done for the standard as it is; trees are for what comes next, more experiments and bigger ones. Memory is the same with either, to within 1%.</p>
<p><b>Two smaller costs were in the derivation, not the storage, and are gone.</b> Reading a derivation’s entries, or its rules, by appending each node’s list to its siblings’ is quadratic in the derivation’s depth; both now build their lists with an accumulator, which took reading the probe’s history at 32,000 events from 1.8 s to 7 ms. And the probe’s largest size grows faster than its size for a reason of its own: its chain is 10,000 forces deep, and each force checks the stack for itself. Merge sort’s stack is logarithmic.</p>

<h2 id="next">8. What next</h2>
<ol>
<li><s>Give adapton-lean its own <code>consensus</code> check.</s> Done: adapton-lean’s CI runs the consensus’s experiments against the standard on every pull request.</li>
<li>Add each rule instance’s judgment (the state it reads and writes) and a validity predicate on derivations; prove the evaluator’s derivations valid, and a program’s valid derivation unique.</li>
<li>Prove from-scratch consistency: after any edits, a demanded thunk’s repaired result equals a from-scratch evaluation’s. This is what Lean will redo to agree to a change of semantics.</li>
<li>Prove the two storages equivalent: for every program and fuel, the same value and the same derivation (^ticket(1067)).</li>
<li>Compare, inside Lean, the evaluator with the graph and one without: the same program from scratch at every edit, the same answers, and the cost of each.</li>
</ol>

<h2 id="method">9. How this was put together</h2>
<p>The Lean code is adapton-lean; the numbers in sections 6 and 7 are its own runs, on the laptop. The storage comparison is the median of three rounds, each running the probe at six sizes and the merge sort, with lists and with trees, its driver’s own report line and the process’s peak memory kept for each run.</p>
{tab_where(6)}
<h2 id="appendix-a">Appendix A. The small tests, drawn</h2>
<p><b>Each small test of the suite, before and after, drawn from adapton-lean’s own history of it.</b> The figures are not drawn by hand: the report’s generator reads each test’s history (events, node versions, edges, as JSON), rebuilds the graph at the meta-times named, the live nodes and edges and each edge’s state, and draws it in Replayground’s colours and arrowheads. An edge is labelled with its id, as the history numbers it; a thunk with its result, once it has one; a cell with its value. A force still under way (its thunk’s body running) ends its label with “…”.</p>
{fig_test("test_events", [(2, "Meta-time 2: 1 put, its force under way"), (6, "Meta-time 6: both forces done")],
  "Fumola’s <code>test_events</code>, <code>force (1 := thunk { force (2 := thunk { 44 }) })</code>. At meta-time 2 the top level has put thunk 1 (edge 1001) and is forcing it (1002). Inside, 1 puts thunk 2 (1003) and forces it (1004); both forces end with 44.")}
{fig_test("test_poke_events", [(1, "After poke 7 := 1"), (2, "After poke 7 := 1 again"), (3, "After poke 7 := 2")],
  "Fumola’s poke test: a poke makes no edge; poking an equal value changes nothing (the cell keeps its version from meta-time 1), and a different value makes a new version (meta-time 3).")}
{fig_test("test_poke_signals_repair", [(5, "After the first force: 8 read 1"), (6, "After the poke: 1004, then 1003, signaled")],
  "Fumola’s <code>test_poke_signals</code>: the same picture as Figure 3, now drawn from the history. The poke signals the get that saw 1, and through its source the top level’s force.")}
{fig_test("test_poke_signals_repair", [(6, "Before the second force"), (10, "After it: 8 re-evaluated, 2")],
  "The repair after the poke (<code>test_poke_signals_repair</code>). Forcing 8 again makes a new force edge (1005), finds a signaled edge in 8’s trace, and re-evaluates 8: its old get (1004) leaves the graph, a new get (1006) records 2, and 8’s result is 2.")}
{fig_test("sum_doubles", [(6, "Meta-time 6: three forces under way"), (9, "Meta-time 9: all three done")],
  "<code>sum_doubles</code>, a recursive function over the list [1, 2, 3] that sums each element’s double, the sum of each suffix a thunk named by the suffix’s length. With no edit, its two moments are during the evaluation and after it: each thunk is put and forced by the one before, and 12 comes back.")}
</main></body>'''

G92 = open(os.path.join(ROOT, "092", "gen092.py")).read()
EXTRA = G92[G92.index('EXTRA = """') + 11: G92.index('"""', G92.index('EXTRA = """') + 11)]
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
BUBBLE = open(os.path.join(ROOT, "091", "gen091.py")).read()
BUBBLE = BUBBLE[BUBBLE.index('BUBBLE = """') + 12: BUBBLE.index('</script>"""') + 9]
MORE = """
.subtitle { color: var(--muted); margin-top: -0.4rem; }
.main-idea { border-left: 4px solid var(--accent); padding: 0.5rem 0.9rem; margin: 1rem 0; background: color-mix(in srgb, var(--accent) 7%, var(--paper)); }
ul.findings li { margin: 0.25rem 0; }
.wrap { overflow-x: auto; max-width: 100%; }
pre.plain { font: 12px/1.45 ui-monospace, SFMono-Regular, Menlo, monospace; background: color-mix(in srgb, var(--ink) 5%, var(--paper)); border: 1px solid var(--line); border-radius: 6px; padding: 0.7rem 0.9rem; overflow-x: auto; }
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + MORE + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))
json.dump({"title": TITLE, "blurb": BLURB, "versions": {"adapton-lean": LEAN_SHA, "lean": "4.36.0"},
           "runs": "097/data/runs.jsonl: three rounds; probe (stress N EDITS) and mergesort, list and tree storage",
           "measures": {"run_ms": "the evaluation's time in ms, from the driver", "rss": "peak resident memory in KB (/usr/bin/time)", "events/nodes/edges": "the history's sizes"},
           "files": ["gen097.py", "data/runs.jsonl", "data/derivation-poke.txt"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1)
print("wrote 097/index.html;", updated, f"{len(ROWS)} runs")
