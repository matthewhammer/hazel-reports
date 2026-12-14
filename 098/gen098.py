#!/usr/bin/env python3
"""^report(98): Adapton (adapton-ml) in Hazel's core, for type checking and evaluation, beside the incremental evaluator
Hazel's dev runs today (^ticket(1068)). Matthew, 2026-12-13: compare and contrast; "I don't want to report specifics from
the submission"; and whether that work reflects what dev implements. Everything said here about dev is from its public
code (hazelgrove/hazel, origin/dev at 895813ef50); the measurements are two CI runs on branches of dev (section 7)."""
import html, json, math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import dcg_style as D
sys.path.insert(0, os.path.join(ROOT, "096")); sys.path.insert(0, os.path.join(ROOT, "095"))
import ill096
E = lambda s: html.escape(str(s), quote=True)
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
TITLE = "Adapton in Hazel’s Core? Hazel’s Incremental Evaluator, the Adapton Standard, and What Each Could Lend the Other"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json"))).get("098", "")
DEV = "895813ef50"
ID_RUN = "49170813260"; ST_RUN = "49170817981"; TR_RUN = "49308910499"; TR_SHA = "93fa3984af"
TIMER_WHOLE = TR_SHA in ("f56dae9b75",)  # that run timed with Sys.time, whole milliseconds under jsoo; later runs with performance.now()
def load_run(path):
    # the experiment's own log (CI run TR_RUN): per shape, size and edit, dev (from scratch and Statics.mk), the
    # association list (up to 400 definitions) and the trie at each kc
    import re
    kv = lambda line: dict(re.findall(r"(\w+)=(\S+)", line))
    dev, lst, trie, errs, parse = {}, {}, {}, [], {}
    for line in open(path):
        if "STATICS-" not in line: continue
        line = line[line.index("STATICS-"):]
        d = kv(line)
        if line.startswith("STATICS-ERROR") or line.startswith("STATICS-ADAPTON-ERROR"): errs.append(line.strip()); continue
        if line.startswith("STATICS-PARSE "):
            parse[(d["shape"], int(d["defs"]))] = {k: float(v) for k, v in d.items() if k.endswith("_ms") or k == "text_kb"}; continue
        if line.startswith("STATICS-PROGRESS"):
            if " parsed at=" in line: parse.setdefault(("typing", d["shape"], int(d["defs"])), {})["typing_s"] = float(d["at"].rstrip("s"))
            continue
        key = (d.get("shape", "small"), int(d["defs"]), d["edit"].replace("-", " "), int(d["k"]))
        if line.startswith("STATICS-DEV "): dev[key] = (float(d["whole_ms"]), float(d["dev_ms"]), float(d["dev_again_ms"]))
        elif line.startswith("STATICS-ADAPTON-TRIE "): trie[key + (int(d["kc"]),)] = (int(d["reanalyzed"]), float(d["trie_ms"]), int(d["chunks"]))
        elif line.startswith("STATICS-ADAPTON "): lst[key] = (int(d["reanalyzed"]), float(d["incr_ms"]))
    return dict(dev=dev, lst=lst, trie=trie, errs=errs, parse=parse)
RUN_LOG = os.path.join(HERE, "data", "trie-run.log")
RUN5 = load_run(RUN_LOG) if os.path.exists(RUN_LOG) else None
HAS_LARGE = bool(RUN5) and any(k[0] == "large" for k in RUN5["dev"])
PARSE_RUN = "49311718486"; PARSE_LOG = os.path.join(HERE, "data", f"run-{PARSE_RUN}.log")
PRUN = load_run(PARSE_LOG) if os.path.exists(PARSE_LOG) else None
HAS_PARSE = bool(PRUN) and any(k[0] != "typing" for k in PRUN["parse"])
KCS = (0, 2, 4)
def where_of(defs, k):
    n = defs // 2
    return "start" if k == 0 else "end" if k == n - 1 else "middle"
TRIE = [  # (definitions, edit, where, re-analyzed list, re-analyzed trie, list ms, trie ms, whole ms): CI run TR_RUN
    (100, "same type", "start", 1, 1, 3, 4, 6), (100, "same type", "middle", 1, 1, 1, 4, 6), (100, "same type", "end", 1, 1, 1, 4, 5),
    (100, "new type", "start", 100, 2, 8, 8, 5), (100, "new type", "middle", 50, 2, 3, 6, 6), (100, "new type", "end", 2, 2, 1, 6, 4),
    (400, "same type", "start", 1, 1, 5, 15, 25), (400, "same type", "middle", 1, 1, 3, 16, 22), (400, "same type", "end", 1, 1, 6, 17, 21),
    (400, "new type", "start", 400, 2, 47, 31, 20), (400, "new type", "middle", 200, 2, 22, 22, 18), (400, "new type", "end", 2, 2, 5, 16, 26)]
STAT = [  # (definitions, edit, where, re-analyzed, adapton-ml ms, whole ms): CI run ST_RUN, branch statics-adapton-experiment
    (100, "same type", "start", 1, 3, 11), (100, "same type", "middle", 1, 2, 7), (100, "same type", "end", 1, 2, 6),
    (100, "new type", "start", 100, 19, 8), (100, "new type", "middle", 50, 10, 7), (100, "new type", "end", 2, 6, 6),
    (400, "same type", "start", 1, 9, 26), (400, "same type", "middle", 1, 7, 32), (400, "same type", "end", 1, 9, 23),
    (400, "new type", "start", 400, 73, 28), (400, "new type", "middle", 200, 27, 28), (400, "new type", "end", 2, 6, 27)]
GH = "https://github.com/hazelgrove/hazel/blob/dev/"

def table(head, body, label, n):
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {label}</p><div class="wrap"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"]
    for r in body: t.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return "".join(t) + "</table></div>"
FIG = [0]
TN = [0]
def nt(): TN[0] += 1; return TN[0]
def fig(svg, cap):
    FIG[0] += 1; return f'<figure id="figure-{FIG[0]}">{svg}<figcaption>Figure {FIG[0]}. {cap}</figcaption></figure>'
def code(text, lang):
    return f'<pre class="code" data-lang="{lang}">{E(text)}</pre>'

# ---------------------------------------------------------------- Figure 1: two kinds of change
def fig_axes():
    W, H = 900, 330; p = "f-axes"
    o = [f'<svg class="ill" viewBox="0 0 {W} {H}" role="img" aria-label="Two kinds of change: an edit to the program, and an edit to the data">', D.defs(p)]
    # left: Hazel's reuse pass over a let chain, after an edit to the first binding
    o.append('<text class="lbl" x="20" y="26" font-weight="600">Hazel’s reuse pass: the program is edited</text>')
    rows = [("let x = 6", "bad", "edited"), ("let y = 10", "good", "reused: its free variables are clean"), ("let z = fun _ -> x", "bad", "re-run: it names x"),
            ("(z(1), y * 2)", "mixed", "z(1) re-run, y * 2 reused")]
    for i, (txt, st, why) in enumerate(rows):
        y = 62 + i * 58
        col = {"bad": "var(--bad)", "good": "var(--good)", "mixed": "var(--warn)"}[st]
        o.append(f'<rect x="30" y="{y - 18}" width="170" height="30" rx="5" fill="var(--paper)" stroke="{col}" stroke-width="2"/>'
                 f'<text class="small" x="42" y="{y + 2}" font-family="ui-monospace,Menlo,monospace">{E(txt)}</text>'
                 f'<text class="small" x="212" y="{y + 2}">{E(why)}</text>')
        if i: o.append(f'<path d="M115 {y - 46} L115 {y - 20}" stroke="var(--muted)" stroke-width="1.4" marker-end="url(#{p}-get)"/>')
    o.append('<text class="small" x="30" y="300">One top-down pass from the root; each expression’s id is its key, and</text>'
             '<text class="small" x="30" y="316">clean or dirty travels with each variable. No values are compared.</text>')
    o.append('<line x1="450" y1="14" x2="450" y2="318" stroke="var(--line)"/>')
    # right: the Adapton DCG after a cell changes
    o.append('<text class="lbl" x="470" y="26" font-weight="600">Adapton: the data is edited</text>')
    OUT, MID, OTH, C1, C2 = (560, 80), (520, 170), (720, 170), (520, 260), (720, 260)
    o.append(D.edge(p, OUT[0] - 6, OUT[1] + 13, MID[0] + 4, MID[1] - 14, "putForce"))
    o.append(D.edge(p, OUT[0] + 10, OUT[1] + 10, OTH[0] - 10, OTH[1] - 12, "putForce"))
    o.append(D.edge(p, MID[0], MID[1] + 14, C1[0], C1[1] - 14, "get", "signaled"))
    o.append(D.edge(p, OTH[0], OTH[1] + 14, C2[0], C2[1] - 14, "get"))
    o.append(D.thunk(*OUT, "total", r=12, side=True))
    o.append(D.thunk(*MID, "f(c1)", side=True, state="repair"))
    o.append(D.thunk(*OTH, "g(c2): reused", side=True))
    o.append(D.cell(*C1, "c1: changed", side=True, state="changed")); o.append(D.cell(*C2, "c2", side=True))
    o.append('<text class="small" x="545" y="212">f re-runs; if its result is</text><text class="small" x="545" y="228">unchanged, total is not re-run</text>')
    o.append('<text class="small" x="470" y="300">The change signals the edges that read it; a later force repairs only those,</text>'
             '<text class="small" x="470" y="316">comparing each result with the one recorded, and stops where it is unchanged.</text>')
    o.append("</svg>")
    return fig("".join(o), "Two kinds of change. Left: dev’s reuse pass after an edit to a program (made up, not measured), each expression keyed by its id; red re-runs, green is reused, amber is a mix. "
               "Right: Adapton after a cell changes, in Replayground’s colours and arrowheads (a thunk a blue circle, a cell a green square, a signaled edge magenta, a repair ringed brown).")

# ---------------------------------------------------------------- Figure 2: statics as a graph, an edit that keeps a type
def fig_loop():
    # a loop of seven steps as a level tree of thunks (made-up symbols, s4 the highest level); step s3's input edited
    p = "f-loop"; W, H = 900, 470
    o = [f'<svg class="ill" viewBox="0 0 {W} {H}" role="img" aria-label="A loop of seven steps as a level tree of thunks: an edit to one step signals two paths to the root, and the repair walks only those">', D.defs(p)]
    xs = [110 + 113 * i for i in range(7)]          # the steps, in order
    NODE = {3: (xs[3], 60), 1: (xs[1], 135), 5: (xs[5], 135), 0: (xs[0], 210), 2: (xs[2], 210), 4: (xs[4], 210), 6: (xs[6], 210)}
    KIDS = {3: (1, 5), 1: (0, 2), 5: (4, 6)}
    STEP = [(x, 300) for x in xs]; VAL = [(x, 390) for x in xs]; INIT = (40, 390)
    def e(a, b, kind, r0=13, r1=15, **kw):
        (x1, y1), (x2, y2) = a, b
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy)
        return D.edge(p, x1 + dx / L * r0, y1 + dy / L * r0, x2 - dx / L * r1, y2 - dy / L * r1, kind, **kw)
    sig_nodes = {3, 1, 2}          # node(s3) is under node(s2) under node(s4): the paths from steps s3 and s4 to the root
    # the tree: each node forces its left subtree, its own step, its right subtree
    for n, (l, r) in KIDS.items():
        for c in (l, r):
            o.append(e(NODE[n], NODE[c], "force", state="signaled" if (n, c) in {(3, 1), (1, 2)} else None))
    for n in NODE:
        o.append(e(NODE[n], STEP[n], "force", state="signaled" if n in (2, 3) else None, r1=14))
    # each step gets the value before it and puts its own
    for i in range(7):
        before = INIT if i == 0 else VAL[i - 1]
        o.append(e(STEP[i], before, "get", r0=13, r1=13, state="signaled" if i == 3 else None))
        o.append(e(STEP[i], VAL[i], "put", r0=13, r1=13))
    # nodes, steps, cells
    for n, xy in NODE.items():
        o.append(D.thunk(*xy, f"node(s{n + 1})", side=True, state="repair" if n in sig_nodes else None))
    for i, xy in enumerate(STEP):
        o.append(D.thunk(*xy, "", state="repair" if i in (2, 3) else None))
        o.append(f'<text class="small"{D.HALO} x="{xy[0] + 17}" y="{xy[1] - 10}">step s{i + 1}</text>')
    for i, xy in enumerate(VAL):
        o.append(D.cell(*xy, f"v{i + 1}", state="changed" if i == 2 else None))
    o.append(D.cell(*INIT, "init"))
    o.append(f'<text class="small" x="{xs[2]}" y="{340}" text-anchor="middle" font-style="italic">input edited</text>')
    o.append(f'<text class="small" x="{xs[3]}" y="{432}" text-anchor="middle" font-style="italic">s4 re-runs; v4 unchanged</text>')
    o.append(f'<text class="small" x="{xs[5]}" y="{455}" text-anchor="middle" font-style="italic">never visited: steps s1, s2, s5–s7; nodes s1, s5–s7</text>')
    o.append(D.legend(p, 20, 20, kinds=("force", "put", "get"), step=22, signaled=True))
    o.append('</svg>')
    return fig("".join(o), "A loop as a level tree of thunks (made up: seven steps whose symbols’ levels put <i>s4</i> at the root). Each node thunk forces its left subtree, its own step, then its right subtree, so the steps run in order. Each step gets the value before it from a cell and puts its own into a cell named by its symbol, returning nothing. "
               "Here step <i>s3</i>’s input is edited. Its thunk is put again, which signals the force edges up from it, node(<i>s3</i>), node(<i>s2</i>), node(<i>s4</i>), to the root. Re-run, it writes a new <i>v3</i>, which signals <i>s4</i>’s get, and so the force edge from node(<i>s4</i>) to its step. "
               "Forcing the root repairs (brown rings) only those two paths: <i>s4</i> re-runs, writes a <i>v4</i> equal to the old one (a matched put, which signals nothing), and the repair stops. Steps <i>s5</i>–<i>s7</i> and their nodes are never visited. "
               "In Hazel’s experiment the steps are the top-level definitions, and the value passed is the context’s trie version. That version is named by its let and never changes, so a definition depends on what it looks up in the trie (projected gets), not on the value cell.")

def fig_statics():
    W, H = 900, 300; p = "f-stat"
    o = [f'<svg class="ill" viewBox="0 0 {W} {H}" role="img" aria-label="Type checking as a demanded computation graph: an edit that keeps a definition&apos;s type">', D.defs(p)]
    def panel(ox, title, after):
        TF, TG, TM = (ox + 90, 90), (ox + 250, 90), (ox + 330, 190)
        DF, DG = (ox + 90, 230), (ox + 250, 230)
        q = [f'<text class="lbl" x="{ox + 14}" y="26" font-weight="600">{title}</text>']
        q.append(D.edge(p, TF[0], TF[1] + 14, DF[0], DF[1] - 14, "get", "signaled" if after == 1 else None))
        q.append(D.edge(p, TG[0], TG[1] + 14, DG[0], DG[1] - 14, "get"))
        q.append(D.edge(p, TG[0] - 14, TG[1], TF[0] + 15, TF[1], "force", "signaled" if after == 1 else None))
        q.append(D.edge(p, TM[0] - 10, TM[1] - 10, TG[0] + 10, TG[1] + 12, "force", "signaled" if after == 1 else None))
        q.append(D.thunk(*TF, "type of f ⇒ Int → Int", state="repair" if after == 2 else None))
        q.append(D.thunk(*TG, "check g (calls f)"))
        q.append(D.thunk(*TM, "check main"))
        q.append(D.cell(*DF, "f’s tiles" + (" (edited)" if after else ""), state="changed" if after else None))
        q.append(D.cell(*DG, "g’s tiles"))
        return "".join(q)
    o.append(panel(0, "After the edit to f’s body: the path up signaled", 1))
    o.append('<line x1="450" y1="14" x2="450" y2="286" stroke="var(--line)"/>')
    o.append(panel(450, "After the repair: f re-checked, g reused", 2))
    o.append('<text class="small" x="470" y="282">f’s type is still Int → Int, so the forces realign and g is not re-checked.</text>')
    o.append("</svg>")
    return fig("".join(o), "A sketch (made up, not measured) of type checking as a demanded computation graph: each definition’s check a thunk named by its tiles’ id, reading its tiles and forcing the checks of what it uses. "
               "Editing f’s body without changing its type re-checks f alone; the comparison of f’s type with the one recorded stops the repair before g. Today dev re-analyzes the whole program after every edit.")

def tab_dev(n):
    return table(["what", "in dev", "where"], [
        ["the cache’s key", "an expression’s id, the one the editor keeps for its tile", f'<a href="{GH}src/language/dynamics/IncrEval.re">IncrEval.re</a>, <code>entries: Id.Map.t(entry)</code>'],
        ["what an entry holds", "the elaborated subterm, the reuse map of its free variables, its probe targets, its value and the evaluator’s state", "<code>entry</code>"],
        ["when an entry is reused", "the same elaborated subterm (compared structurally), the same provenance for every variable it uses, the same probe targets", "<code>reuse_check</code>"],
        ["provenance", "for each variable: the id it came from, a projection path into that value (tuples, lists, constructors), and a flag, Clean or Dirty", "<code>provenance</code>, <code>pat_provenance</code>"],
        ["inside a function call", "<b>nothing is cached</b>: no entry recorded, reused or used to update the reuse map; a function’s body re-runs at every call", "<code>caches_here</code> (true only with an empty call stack); the rule since the first version, 55c1ab7201 (April 2026)"],
        ["the next cache", "the entries made this run, plus the descendants of every reused entry copied over", "<code>copy_descendant_entries</code>"],
        ["the browser", "the worker streams completed entries back, so probes show partial results; reused parts are highlighted", "EvalResult.re, Highlight.re"],
        ["type checking", "<b>not incremental</b>: the statics run over the whole program after each edit", f'<a href="{GH}src/haz3lcore/derived/CachedStatics.re">CachedStatics.re</a>, <code>Statics.mk</code>'],
    ], f"Hazel’s incremental evaluation as dev runs it (origin/dev at <code>{DEV}</code>), read from the code.", n)

def tab_ids(n):
    return table(["what the user does", "the tile’s id", "where"], [
        ["types into a token (<code>5</code> → <code>56</code>, <code>x</code> → <code>xs</code>)", "<b>kept</b>: the token is rewritten under its own id", "<code>Insert.replace_shard</code>, taking <code>adjacent_monotile_or_new_id</code>"],
        ["deletes a character inside a token", "<b>kept</b>, the same way", "<code>Destruct</code>, through <code>replace_shard</code>"],
        ["deletes a whole token or form", "<b>handed to the hole</b> left in its place (when no other shard of the form keeps it)", "<code>Destruct.capture</code>"],
        ["types into a hole", "<b>the hole’s</b>: the new token takes the id of the hole it fills", "<code>Insert.preserve_grout_id</code>"],
        ["edits inside a form (<code>let … = … in …</code>, <code>fun</code>, <code>case</code>)", "<b>kept</b>: a form with several shards is one tile, whatever its children do", "the tile’s <code>id</code>"],
        ["pastes over a construct, or an agent rewrites a definition", "<b>kept for every unchanged piece</b> (matched as a common prefix and suffix, recursively); a changed construct gets the parser’s new id", "<code>EditIdentity.reuse</code>"],
        ["types a new token where there was nothing", "a new id", "<code>Id.mk</code>"],
        ["saves and reloads the document", "<b>kept</b>: the saved zipper carries its ids", "<code>PersistentZipper.persist</code> (an S-expression)"],
        ["opens a program from text (a committed <code>.hz</code> file, a share link, crash recovery)", "all new: parsing mints them", "<code>PersistentZipper.of_text</code>"],
    ], f"How the editor assigns ids in dev (<code>{DEV}</code>), read from the code. A term’s id is its first tile’s; elaboration keeps the user’s ids (a property test, Test_Statics_Properties, checks it), except for a few nodes made up for malformed input.", n)

def where(w):
    # the word, and a small box in three parts with the edited part filled: start, middle or end of the program
    i = {"start": 0, "middle": 1, "end": 2}[w]
    cells = "".join(f'<rect x="{1 + 10 * k}" y="1" width="10" height="9" fill="{"var(--accent)" if k == i else "none"}"/>' for k in range(3))
    return (f'<span class="where"><svg width="32" height="11" viewBox="0 0 32 11" aria-hidden="true">{cells}'
            f'<rect x="1" y="1" width="30" height="9" fill="none" stroke="var(--muted)" stroke-width="1"/>'
            f'<path d="M11 1V10M21 1V10" stroke="var(--muted)" stroke-width="0.6"/></svg> {w}</span>')

def vs_dev(a, h):
    # adapton-ml's time against dev's: faster, or slower (tinted)
    return f"{h / a:.1f}× faster" if h >= a else f'<span class="slow">{a / h:.1f}× slower</span>'

def tab_stat(n):
    return table(["definitions", "edit", "where", "re-analyzed", "adapton-ml", "dev (no Adapton)", "adapton-ml against dev"],
                 [[f"{d}", e, where(w), f"<b>{r}</b>", f"{a} ms", f"{h} ms", vs_dev(a, h)] for d, e, w, r, a, h in STAT],
                 f"The first experiment (hazelgrove/hazel, branch <code>statics-adapton-experiment</code>, CI run {ST_RUN}), its labels as in the list above: for each program and edit, the definitions adapton-ml re-analyzed, its time to bring the statics up to date, dev’s time to analyze the whole edited program, and the two compared. One run each, on CI’s runner, in the JavaScript build, whose timer ticks in whole milliseconds.", n)

def run_rows(shape, kc=0):
    # (definitions, edit, where, list re-analyzed, list ms, trie re-analyzed, trie ms, dev ms, dev again ms), from RUN5
    out = []
    order = {"same type": 0, "new type": 1}
    for (sh, defs, edit, k), (whole, dm, da) in RUN5["dev"].items():
        if sh != shape: continue
        rl, lm = RUN5["lst"].get((sh, defs, edit, k), (None, None))
        rt, tm, _ = RUN5["trie"].get((sh, defs, edit, k, kc), (None, None, None))
        out.append((defs, edit, where_of(defs, k), rl, lm, rt, tm, dm, da))
    wo = {"start": 0, "middle": 1, "end": 2}
    return sorted(out, key=lambda r: (r[0], order[r[1]], wo[r[2]]))

def tab_trie(n, shape="small"):
    # three zones: the association list (up to 400 definitions), the hash trie (kc = 0), and dev's own path (Statics.mk),
    # each Adapton time with its share of dev's in parentheses; a list cell tinted where the list is far above the trie
    if RUN5:
        rows = run_rows(shape)
    else:
        rows = [(d, e, w, rl, lm, rt, tm, wm, None) for d, e, w, rl, rt, lm, tm, wm in TRIE]
    def ms(x): return "—" if x is None else (f"{x:.0f} ms" if TIMER_WHOLE or x >= 10 else f"{x:.1f} ms")
    def pct(x, dev):
        if x is None: return "—"
        if not dev: return ms(x)
        q = 100 * x / dev
        return f'{ms(x)} <span class="pct">({"&lt;1" if q < 1 else f"{q:.0f}"}%)</span>'
    def hot(lst, tri, strong, mild):
        r = lst / max(tri, 0.5)
        return " hot2" if r >= strong else " hot1" if r >= mild else ""
    what = ("Table 3’s programs and edits, and larger ones" if shape == "small" else
            "The same, each <code>b<sub>i</sub></code> large: six conditional terms over <code>a<sub>i</sub></code> and <code>b<sub>i−1</sub></code>, about 60 nodes")
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {what}, in three zones. '
         '<b>Association list</b>: as in Table 3 (run up to 400 definitions only). <b>Hash trie</b>: the context an Adapton hash trie, the definitions an Adapton <code>Loop</code> (a level tree of thunks, Figure 2) with one definition a chunk (<i>K</i> = 0); after an edit, only the edited definition’s step is put again and the root forced. '
         '<b>dev</b>: dev’s own statics, <code>Statics.mk</code>, which analyzes every definition after any edit, and then answers the unchanged program from its memo (its only incremental step). '
         'Each Adapton time has its share of dev’s time after the edit in parentheses: under 100% is faster than dev. Tinted list cells: the list far above the trie, '
         '<span class="key hot2">10× or more</span> or <span class="key hot1">1.3× or more</span>; hover for the ratio. One run each, in the JavaScript build' + (', the timer in whole milliseconds' if TIMER_WHOLE else '') + '. Statics only: parsing is outside every timer (section 5.3). (hazelgrove/hazel #3248 at ' + TR_SHA + ', vendoring Adapton/adapton-ml #3; CI run ' + TR_RUN + '.)</p>'
         '<div class="wrap"><table class="zones"><tr><th colspan="3"></th><th colspan="2" class="z-l zh">Association list</th>'
         '<th colspan="2" class="z-t zh">Hash trie, <i>K</i> = 0</th><th colspan="3" class="z-d zh">dev (no Adapton)</th></tr>'
         '<tr><th>definitions</th><th>edit</th><th>where</th><th class="z-l">re-analyzed</th><th class="z-l">time</th>'
         '<th class="z-t">re-analyzed</th><th class="z-t">time</th><th class="z-d">re-analyzed</th><th class="z-d">after the edit</th><th class="z-d">unchanged, again</th></tr>']
    for d, e, w, rl, lm, rt, tm, dm, da in rows:
        if rl is None:
            lc = '<td class="z-l na">—</td><td class="z-l na">—</td>'
        else:
            hc = hot(rl, rt or 1, 10, 1.3) if rt else ""
            hm = hot(lm, tm, 10, 1.3) if tm else ""
            tc = f' title="{rl / rt:.0f}× the trie’s re-analyses"' if hc else ""
            tmt = f' title="{lm / max(tm, 0.5):.1f}× the trie’s time"' if hm else ""
            lc = f'<td class="z-l{hc}"{tc}>{rl}</td><td class="z-l{hm}"{tmt}>{pct(lm, dm)}</td>'
        t.append(f'<tr><td>{d:,}</td><td>{e}</td><td>{where(w)}</td>{lc}'
                 f'<td class="z-t"><b>{"—" if rt is None else rt}</b></td><td class="z-t">{pct(tm, dm)}</td>'
                 f'<td class="z-d">all {d:,}</td><td class="z-d">{ms(dm)}</td><td class="z-d">{ms(da)}</td></tr>')
    return "".join(t) + "</table></div>"

def fig_cross():
    FIG[0] += 1; num = FIG[0]
    # time per edit against the number of definitions, log-log: dev, the list, the trie at each K; medians over the six
    # edits of each size; one panel per shape. Each point's bubble: its speedup over dev, and the edits' range.
    import statistics as stx
    cols = {"dev": "#888888", "list": "#d08a2c", 0: "#3d7be0", 2: "#7b5cd6", 4: "#1aa39a"}
    figs = []
    for shape in ("small", "large"):
        sizes = sorted({d for (sh, d, _, _) in RUN5["dev"] if sh == shape})
        if not sizes: continue
        def med(get):
            pts = []
            for d in sizes:
                vals = [v for v in (get(key) for key in RUN5["dev"] if key[0] == shape and key[1] == d) if v is not None]
                if vals: pts.append((d, stx.median(vals), vals))
            return pts
        devp = med(lambda key: RUN5["dev"][key][1])
        devm = {d: m for d, m, _ in devp}
        series = [("dev", cols["dev"], False, [(d, m, f"edits {min(v):.0f}–{max(v):.0f} ms") for d, m, v in devp])]
        lp = med(lambda key: RUN5["lst"].get(key, (None, None))[1])
        if lp: series.append(("association list", cols["list"], True, [(d, m, f"{devm[d] / m:.1f}× dev’s speed; edits {min(v):.0f}–{max(v):.0f} ms") for d, m, v in lp]))
        for kc in KCS:
            tp = med(lambda key, kc=kc: RUN5["trie"].get(key + (kc,), (None, None, None))[1])
            if tp: series.append((f"trie, K = {kc}", cols[kc], False, [(d, max(m, 0.5), f"{devm[d] / max(m, 0.5):.1f}× dev’s speed; edits {min(v):.0f}–{max(v):.0f} ms") for d, m, v in tp]))
        figs.append(ill096.plot(f"{num}{'a' if shape == 'small' else 'b'}", f"Time per edit against definitions, {shape} definitions", series,
                                "definitions", "time per edit", f"({'a' if shape == 'small' else 'b'}) {shape} definitions.", xlog=True, ylog=True,
                                xticks=sizes, xfmt=lambda v: f"{v:,}", W=900, H=360))
    cap = (f"Figure {num}. Time per edit against the number of definitions, log scales, the median of each size’s six edits (same type and new type, at the start, middle and end): dev (<code>Statics.mk</code>, every definition analyzed), the association list (up to 400 definitions), and the hash trie with the definitions an Adapton <code>Loop</code> chunked at <i>K</i> = 0, 2 and 4 (chunks of about 2<sup><i>K</i></sup> definitions). "
           f"Hover a point for its speedup over dev and the range of its six edits. A line flat in the number of definitions is the level tree at work; dev’s grows with it. {"Times under 1 ms are drawn at 0.5 ms (the timer ticks in whole milliseconds). " if TIMER_WHOLE else ""}{"Small definitions only so far: the large shape is in the next run. " if not any(k[0] == "large" for k in RUN5["dev"]) else ""}CI run {TR_RUN}.")
    return f'<div id="figure-{num}">{"".join(figs)}<p class="figcap">{cap}</p></div>'

ENG = {}
for arm_file, where_ in (("engine-native.jsonl", "native"), ("engine-js.jsonl", "JavaScript")):
    pth = os.path.join(HERE, "data", arm_file)
    if os.path.exists(pth): ENG[where_] = [json.loads(l) for l in open(pth)]

def tab_engine(n):
    # report 92's sort bench, adapton-ml before (persistent maps, 52a9b07) and after (hash tables, 122c407): the first
    # build and the repairs after each removal, medians over three rounds of 30 removals
    import statistics as stx
    rows = []
    for where_ in ("native", "JavaScript"):
        for N in (10000, 100000):
            for dem in ("all", "one"):
                r = {a: [x for x in ENG.get(where_, []) if x["n"] == N and x["frac"] == dem and x["arm"] == a] for a in ("maps", "hash")}
                if not r["maps"] or not r["hash"]: continue
                b = {a: stx.median(x["build"] for x in r[a]) / 1000 for a in r}
                rp = {a: stx.median(v for x in r[a] for v in x["repair_us"][1:]) / 1000 for a in r}
                f = lambda v: f"{v:.0f} ms" if v >= 10 else f"{v:.1f} ms"
                rows.append([where_, f"{N:,}", "whole output" if dem == "all" else "first element", f(b["maps"]), f(b["hash"]), f'<b>{b["maps"] / b["hash"]:.2f}×</b>', f(rp["maps"]), f(rp["hash"]), f'<b>{rp["maps"] / rp["hash"]:.2f}×</b>'])
    return table(["build", "elements", "demand", "first run, maps", "first run, hash tables", "change", "repair, maps", "repair, hash tables", "change"], rows,
                 "adapton-ml’s graph in persistent maps (Adapton/adapton-ml #3 at 52a9b07) and in mutable hash tables (122c407), on report 092’s sort bench: a merge sort over a level tree of chunks (<i>K</i> = 8), then 30 removals, each repaired. "
                 "First run: building the graph from nothing. Repair: the median time to bring the demanded output up to date after a removal. Change: maps’ time over hash tables’ (above 1, the tables are faster). Three rounds, one core of this laptop (an Intel Core i7-1370P, under <code>nice</code>), the JavaScript build under node; its timer ticks in whole milliseconds, so its 10,000-element repairs (2–4 ms) are coarse.", n)

def tab_parse(n):
    # parsing beside type checking, the same program: FastParse, zipper, MakeTerm, statics from scratch, Statics.mk,
    # and the trie's median edit for scale
    import statistics as stx
    P = {k: v for k, v in (PRUN or {}).get("parse", {}).items() if k[0] != "typing"}
    if not P: return ""
    rows = []
    for (sh, d) in sorted(P, key=lambda k: (k[0] != "small", k[1])):
        v = P[(sh, d)]
        tr = [RUN5["trie"][k][1] for k in RUN5["trie"] if k[0] == sh and k[1] == d and k[4] == 0]
        f = lambda x: f"{x:.0f} ms" if x >= 10 else f"{x:.1f} ms"
        rows.append([sh, f"{d:,}", f'{v["text_kb"]:.0f} KB', f(v["fastparse_ms"]), f(v["zipper_ms"]), f(v["maketerm_ms"]), f(v["statics_ms"]), f(v["mk_ms"]), f(stx.median(tr)) if tr else "—"])
    return table(["shape", "definitions", "text", "parse (FastParse)", "tiles into a zipper", "MakeTerm", "statics from scratch", "dev’s Statics.mk", "trie, an edit (median)"], rows,
                 "Parsing beside type checking, on the same program, once each (CI run " + PARSE_RUN + ", commit 7fbdfe88df; the trie’s column from run " + TR_RUN + "). Parse: the editor’s linear text parser, FastParse (the Menhir parse, woven back into tiles). Tiles into a zipper: remolding and regrouting them. MakeTerm: the term from the zipper, which dev runs after every edit. Statics: <code>uexp_to_info_map</code> on the whole term, and dev’s <code>Statics.mk</code>, on the program as parsed. Last, for scale, the median time of an edit’s statics with the trie (<i>K</i> = 0, section 5.2).", n)

def tab_related(n):
    return table(["", "Porter et al.’s Malcom (2025)", "this report’s experiment (adapton-ml in a branch of dev)"], [
        ["granularity", "every expression and every binder", "each top-level definition"],
        ["what is incremental", "a type checker written for it (the marked and annotated lambda calculus)", "a generic engine around Hazel’s unchanged statics"],
        ["identity", "nodes of a mutable tree, ordered by pre- and post-order timestamps (order maintenance)", "names: each definition’s tile id; the context’s versions and paths"],
        ["binding", "each variable points to its binder; each binder keeps its variables in a splay tree; a map from names to binders", "the context a hash trie of cells; a definition gets the paths of the names it looks up"],
        ["how a change travels", "dirty types in a priority queue, in program order, until quiescent; may interleave with edits", "a put signals the edges that read it; forcing the root repairs, on demand"],
        ["an unchanged result", "stops, when its type compares equal (an optimization)", "stops, at every edge, and at a projected part of a value"],
        ["order of work", "timestamps", "the level tree over definitions (symbols’ levels)"],
        ["what is guaranteed", "equal to re-analysis from scratch, proved in Agda", "checked against the whole program’s statics, edit by edit; the engine checked against the Adapton standard"],
        ["measured", "100 nested merge sorts, 500 random edits: 276× faster in total", "up to 2,000 one-line definitions: at most 2 re-analyzed, under 1 ms against dev’s 154 ms"],
        ["in Hazel", "planned for a future version", "a draft PR on a branch of dev (#3248)"],
    ], "Two incremental type checkers for Hazel, side by side.", n)

TOY = [json.loads(l) for l in open(os.path.join(HERE, "data", "toy-bench.jsonl"))] if os.path.exists(os.path.join(HERE, "data", "toy-bench.jsonl")) else []
TOYD = [json.loads(l) for l in open(os.path.join(HERE, "data", "toy-depth.jsonl"))] if os.path.exists(os.path.join(HERE, "data", "toy-depth.jsonl")) else []
TOYJS = json.load(open(os.path.join(HERE, "data", "toy-js.json")))["rows"] if os.path.exists(os.path.join(HERE, "data", "toy-js.json")) else []

def fig_toy():
    # the toy checker's crossover: from scratch against the repair at each loop K, per shape, log-log, medians over nine edits
    import statistics as stx
    FIG[0] += 1; num = FIG[0]
    kc = {0: "#0b3d91", 1: "#2a62c4", 2: "#4f8be0", 3: "#7aa9ea", 4: "#a6c4f0"}
    figs = []
    for shape in ("small", "large"):
        sizes = sorted({x["defs"] for x in TOY if x["shape"] == shape})
        def med(key, k=None):
            out = []
            for d in sizes:
                g = [x for x in TOY if x["shape"] == shape and x["defs"] == d and (k is None or x["k"] == k)]
                if g: out.append((d, stx.median(x[key] for x in g)))
            return out
        scr = dict(med("scratch_us"))
        series = [("from scratch", "#888888", True, [(d, v / 1000, "one pass, no Adapton") for d, v in scr.items()])]
        for k in range(5):
            series.append((f"repair, K = {k}", kc[k], False, [(d, v / 1000, f"{scr[d] / v:.2f}× from scratch’s speed") for d, v in med("repair_us", k)]))
        figs.append(ill096.plot(f"{num}{'a' if shape == 'small' else 'b'}", f"Toy checker, time per edit, {shape} definitions", series,
                                "definitions", "time per edit", f"({'a' if shape == 'small' else 'b'}) {shape} definitions.", xlog=True, ylog=True,
                                xticks=sizes, xfmt=lambda v: f"{v:,}", W=900, H=340))
    cap = (f"Figure {num}. The toy type checker (adapton-consensus, <code>drivers/ocaml/typecheck.ml</code>, Adapton/adapton-consensus #2): time per edit against the number of definitions, log scales, the median of nine edits per program (<code>a<sub>i</sub></code> made same, new, then back, at the start, middle and end). "
           "Grey, dashed: checking the whole edited program from scratch in one pass. Blue, dark to light: the repair with the loop chunked at <i>K</i> = 0 to 4 (chunks of about 2<sup><i>K</i></sup> definitions), the trie at its default depth. Where a blue line is below the grey, Adapton wins: hover a point for the ratio. "
           "adapton-ml native, performance mode, one core of this laptop, one run per program.")
    return f'<div id="figure-{num}">{"".join(figs)}<p class="figcap">{cap}</p></div>'

def tab_depth(n):
    import statistics as stx
    rows = []
    for d in (100, 1000):
        deps = sorted({x["depth"] for x in TOYD if x["defs"] == d})
        sc = stx.median(x["scratch_us"] for x in TOYD if x["defs"] == d)
        for dep in deps:
            g = lambda k: [x["repair_us"] for x in TOYD if x["defs"] == d and x["depth"] == dep and x["k"] == k]
            vals = {k: stx.median(g(k)) for k in (0, 1, 2) if g(k)}
            best = min(vals.values())
            cells = [(f"<b>{v:.0f} µs</b>" if v == best else f"{v:.0f} µs") for k, v in sorted(vals.items())]
            dflt = " (default)" if dep == max(deps) else ""
            leaves = 1 << dep
            rows.append([f"{d:,}", f"{dep}{dflt}", f"{leaves:,}", f"{d / leaves:.0f}", *cells, f"{sc:.0f} µs"])
    return table(["definitions", "trie depth", "leaves", "keys a leaf", "repair, K = 0", "K = 1", "K = 2", "from scratch"], rows,
                 "Tuning the two constants apart, on small definitions: the trie’s depth (its leaves, so the keys a leaf holds) and the loop’s chunk level <i>K</i>. Each cell the median repair over three runs of nine edits; bold, the best in its row. adapton-ml native, this laptop.", n)

def tab_perdef(n):
    # the cost of checking one definition from scratch: Hazel's statics (CI, JavaScript) against the toy's (laptop, native and JavaScript)
    import statistics as stx
    rows = []
    for shape in ("small", "large"):
        for d in (100, 1000, 2000, 5000):
            hz = [v[1] for k, v in RUN5["dev"].items() if k[0] == shape and k[1] == d] if RUN5 else []
            nat = [x["scratch_us"] for x in TOY if x["shape"] == shape and x["defs"] == d]
            js = [r["js_us"] for r in TOYJS if r["shape"] == shape and r["defs"] == d]
            f = lambda v: f"{v:,.2f} µs" if v < 10 else f"{v:,.0f} µs"
            hzd = stx.median(hz) * 1000 / d if hz else None
            nd = stx.median(nat) / d if nat else None
            jd = js[0] / d if js else None
            rows.append([shape, f"{d:,}", f(hzd) if hzd else "—", f(nd) if nd else "—", f(jd) if jd else "—", f"{hzd / jd:,.0f}×" if hzd and jd else "—"])
    return table(["shape", "definitions", "Hazel’s statics (dev’s Statics.mk), a definition", "toy, native", "toy, JavaScript", "Hazel ÷ toy, both JavaScript"], rows,
                 "What checking one definition costs, from scratch: the whole program’s time divided by its definitions. Hazel: dev’s <code>Statics.mk</code> after an edit, the median of six edits, CI run " + TR_RUN + " (GitHub’s runner, JavaScript). The toy: one pass with an association list (this laptop; JavaScript by js_of_ocaml under node). Machines differ, so the last column is a rough ratio.", n)

def tab_compare(n):
    return table(["", "the draft paper ideas (dev’s reuse pass)", "the Adapton standard"], [
        ["what changes", "the program, by any edit", "the program’s inputs: puts and pokes to named cells, the program fixed"],
        ["identity", "the editor’s ids for the syntax (tylr’s tiles; a diff when an agent rewrites a definition)", "names the program chooses (symbols, spaces)"],
        ["how a change travels", "forward, in one pass from the root: dirty flags ride along with variables’ provenance", "backward from the changed cell (signal), then a demand-driven repair down the recorded edges"],
        ["values compared?", "no; closures are hard to compare in general", "yes, at every recorded edge, closures by the variables they name (as dev’s co-context check effectively does)"],
        ["an unchanged result", "stays dirty downstream", "stops the repair"],
        ["demand", "eager: the whole program, skipping the clean parts", "lazy: only what is forced"],
        ["inside functions", "dev: nothing cached (the call stack must be empty); the draft: the cache keyed by call stack, to depth 4", "the main point: named thunks inside recursion"],
        ["space", "the cache rebuilt each run, so bounded by the program", "the graph persists between runs"],
        ["what is checked", "the value and the probes equal a from-scratch run’s", "the history equals the standard’s, item for item, across four members"],
    ], "Two incremental designs, side by side.", n)

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 098 · Hazel, incremental computation · 2026-12-13, revised {updated} MST · <span class="wip">work in progress</span> · ^ticket(1068), after <a href="../096/">report 096</a> and <a href="../097/">report 097</a></p>
<h1>{TITLE}</h1>
<p class="subtitle">Matthew, 2026-12-13: compare Hazel’s incremental-evaluation work with the Adapton standard, ask what adapton-ml could do inside Hazel’s type checking and evaluation, and say whether what has been written about that work is what dev runs.</p>
<p class="main-idea"><b>The main idea.</b> Hazel’s type checker starts over at every edit, so its cost grows with the program. With Adapton it can cost what the edit touches. In a branch of dev, adapton-ml makes each top-level definition’s statics a thunk named by its tile’s id. The context is a hash trie of cells, read through projected gets. The definitions are a level tree of thunks that pass the context along by destination. Then an edit re-analyzes at most 2 definitions, and its statics take about 1 ms from 100 to 5,000 definitions, where dev’s grow to 1.1 s.</p>
<ul class="findings">
<li><b>The setup</b>: a thunk per definition; the context a hash trie of cells; the definitions a level tree passing values by destination (<a href="#setup">3</a>).</li>
<li><b>The engine</b>: moving adapton-ml’s graph from persistent maps to hash tables made repairs 1.5× faster natively, 1.6–1.8× in JavaScript (<a href="#engine">4</a>).</li>
<li><b>Measured</b>: at most 2 definitions re-analyzed; about 1 ms against dev’s 4.5 ms to 1.1 s (<i>K</i> = 0). Chunking gains nothing yet (<a href="#results">5</a>).</li>
<li><b>Why Hazel’s statics cost so much</b>: they are quadratic, a third of their time counting the context at every <code>let</code>; a toy checker is a thousand times cheaper (<a href="#toy">5.4</a>). MakeTerm, rebuilt per edit, takes 2–4× the statics (<a href="#parsing">5.3</a>).</li>
<li><b>Names</b>: the editor’s ids survive editing (<a href="#names">6</a>).</li>
<li><b>Related work</b>: Porter et al.’s incremental typing is precise at every expression in a checker of its own; the draft paper ideas re-use evaluation by id, without comparing values (<a href="#designs">7</a>).</li>
</ul>
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#question">The question</a></li>
<li>2. <a href="#dev">What dev runs today</a></li>
<li>3. <a href="#setup">The algorithmic setup</a></li>
<li>4. <a href="#engine">The engine: maps or hash tables</a></li>
<li>5. <a href="#results">Results</a></li>
<li>6. <a href="#names">The names: the editor’s ids</a></li>
<li>7. <a href="#designs">Related work on Hazel, compared</a></li>
<li>8. <a href="#lend">What Adapton could lend Hazel’s core</a></li>
<li>9. <a href="#next">What next</a></li>
<li>10. <a href="#method">How this was put together</a></li>
</ol>

<h2 id="question">1. The question</h2>
<p><b>Hazel re-runs a program on every edit, so how much of that work can be kept, and could Adapton keep more of it?</b> Hazel’s team has built incremental evaluation into dev: after an edit, parts of the program whose inputs have not changed are not re-evaluated. Separately, the Adapton standard (<a href="../097/">report 097</a>) holds four members to one semantics of incremental computation. This report sets the two side by side (what dev runs is read from its public code), with the team’s published incremental typing and the ideas of its recent submission on incremental evaluation (section 7). Then it tries Adapton where dev has nothing incremental, the type checker, and measures it.</p>

<h2 id="dev">2. What dev runs today</h2>
<p><b>Dev’s evaluator keeps a cache from one run to the next, keyed by expression id, and re-uses an entry when the expression and the provenance of its free variables are unchanged; it caches nothing inside a function call, and the type checker is not incremental.</b> The ids are the editor’s: tylr keeps a tile’s id as the user edits around it, so an unedited expression keeps its id from run to run.</p>
{tab_dev(nt())}
<p><b>Provenance is what lets it avoid comparing values.</b> Each variable in scope carries where its value came from (an id, and a path into that value when a pattern took it apart) and whether that source was re-used this run. An expression is re-used only if every variable it uses still comes from the same place, cleanly. The re-use check does compare the expression itself, structurally, against the elaborated term recorded with the entry.</p>
<p><b>Inside a call, nothing is cached.</b> A function’s body is a boundary: calling a function twice runs its body twice, and an edit to one line of a function re-runs every call of it. This is a deliberate rule, in the code since its first version, gathered into one predicate on 2026-12-12 (a2608c1674).</p>
<p><b>The statics start over.</b> Every edit re-runs the whole program’s analysis on the main thread. <code>Statics.mk</code> memoizes on the whole term, so it answers an unchanged program at once, but any edit makes a new term and a whole analysis. Our earlier profiling put an analysis at about 370 µs per expression and about 1.5 ms per top-level function, and on the livelit playground’s module slides the statics alone blocked Firefox’s main thread for 20 to 26 s (#2609, finding 7). That is where this report puts Adapton to work.</p>

<h2 id="setup">3. The algorithmic setup</h2>
<p><b>Three pieces make an edit’s statics cost what the edit touches: a thunk per definition, named by its tile’s id; a context that is a hash trie of cells, so a lookup depends on its own path alone; and a loop over the definitions that is a level tree, so an edit visits one path of it.</b> All three run outside Hazel’s statics, which are unchanged: each definition is analyzed by <code>Statics.uexp_to_info_map</code>, as dev’s whole program is.</p>
{fig_statics()}
<h3 id="setup-program">3.1 The programs and the edits</h3>
<ul>
<li><b>The program</b> is synthetic: <i>n</i> pairs of definitions, <code>let a<sub>i</sub> = i in let b<sub>i</sub> = a<sub>i</sub> + b<sub>i−1</sub> in …</code>, ending in the last <code>b</code>. <b>definitions</b>: 100 to 5,000 (<i>n</i> = 50 to 2,500). <b>Small</b> definitions are as written; in <b>large</b> ones each <code>b<sub>i</sub></code> is six conditional terms over <code>a<sub>i</sub></code> and <code>b<sub>i−1</sub></code>, about 60 nodes.</li>
<li><b>The edit</b> replaces one literal, <code>a<sub>k</sub></code>’s, in place, keeping its tile’s id as the editor does. <b>same type</b>: the literal becomes <code>k + 1000</code>, so <code>a<sub>k</sub></code> stays an Int. <b>new type</b>: it becomes <code>1.5</code>, so <code>a<sub>k</sub></code> becomes a Float and its entry in the context changes. Its one user, <code>b<sub>k</sub></code>, is still an Int (Hazel marks the error at <code>a<sub>k</sub></code>), so no other type changes.</li>
<li><b>where</b> is which <code>a<sub>k</sub></code>: <b>start</b> <i>k</i> = 0, <b>middle</b> <i>k</i> = <i>n</i>/2, <b>end</b> <i>k</i> = <i>n</i> − 1. The box shows the part of the program edited.</li>
<li><b>re-analyzed</b>: the definitions whose statics ran again to bring the program up to date. The least possible is 1 for a same-type edit (<code>a<sub>k</sub></code>) and 2 for a new-type edit (<code>a<sub>k</sub></code> and <code>b<sub>k</sub></code>).</li>
</ul>
<h3 id="setup-thunks">3.2 A thunk per definition</h3>
<p><b>Each top-level <code>let</code>’s statics is a thunk named by its tile’s id.</b> Its argument is the context coming in and the definition; its result, the context going out. If an edit leaves a definition’s type unchanged, the context going out is equal, the later thunks are put with equal arguments, and they keep their results: Adapton’s early cutoff. This was the first experiment, with the context as Hazel has it, an association list (Ctx.t). Its weakness: every later definition takes the whole context as its argument, so a type change re-runs all of them, used or not (section 5.1).</p>
<h3 id="setup-trie">3.3 The context as a hash trie of cells</h3>
<p><b>The context should be a map whose lookups are themselves incremental, so that a definition depends on exactly the names it looks up.</b> Each version of the context is a binary hash trie. A key’s path is the low bits of its hash, one bit a level, so a trie’s shape is a function of its keys alone. The trie’s nodes are cells, named by the version and the path (<i>version</i>(/<i>path</i>)); a branch holds its children’s cell handles, a leaf its bindings. Adding a binding puts new cells along one path, under the new version’s name, and shares every other subtree with the version before. Lookups are projected gets: from a branch the child it takes (<code>[Field b]</code>), from the leaf the value under its key (<code>[Field 0; Key k]</code>). A projected edge depends on that part alone, so a change beside a key, even in its own leaf, does not reach it.</p>
<ul>
<li><b>The structure</b> is William Pugh and Tim Teitelbaum’s hash trie (“Incremental computation via function caching”, POPL 1989, pp. 315–328, doi:<a href="https://doi.org/10.1145/75277.75305">10.1145/75277.75305</a>, section 6). The Motoko base library’s Trie adapts it (<a href="https://github.com/dfinity/motoko-base/blob/master/src/Trie.mo">dfinity/motoko-base, src/Trie.mo</a>; first written by Matthew Hammer as <code>stdlib/trie.as</code> in dfinity/motoko, 8953b59d4a, 2019-03-07).</li>
<li><b>The hashes</b> are the SipHash-1-3 every Adapton member already computes over a symbol’s printed form (report 097).</li>
<li><b>Fixed depth.</b> Motoko’s Trie splits a leaf when it passes eight keys; across small edits that would move keys and rename paths. Here the depth is chosen from the program’s size and changes only past thresholds, with hysteresis, so editing almost never changes it.</li>
<li><b>No operation shortens a path.</b> Motoko’s <code>filter</code> lifts a leaf beside an empty sibling into its parent’s place, so a key’s position stops being a function of its hash. Here filtering and removing leave empty nodes in place.</li>
<li><b>Cells, not thunks, and no peeking.</b> A first version made the trie’s nodes thunks. Replacing a thunk signals everything that forced it, because its new result is not known yet, and every version’s root forced the one before: one type change marked every definition, and each was checked and found unchanged. As cells, a changed binding is a put to its path, and a get is signaled only when the value it read really changed. The trie reads cells only through gets, never by peeking, which would leave no edge.</li>
</ul>
<h3 id="setup-loop">3.4 The definitions as a level tree</h3>
<p><b>Even with cells, visiting every definition after an edit costs time in proportion to the program; a level tree over the definitions visits one path.</b> Adapton/adapton-ml #3’s <code>Loop</code> expands a loop into a level tree of thunks over its steps (Figure 2), each step named by its symbol (here, its let’s id). The tree’s shape comes from the symbols’ levels, as a level tree’s does, so an insertion or a deletion changes only its own path. Each step passes a value to the next by destination: it reads the value before it from a cell and writes its own to a cell named by its symbol, returning nothing. What a later step depends on is its get of that cell, which signals only when the value really changed. After an edit, forcing the root repairs the paths the edit marked, O(log <i>n</i>) thunks each, and visits nothing else. Here a step’s value is the context’s newest trie version.</p>
{fig_loop()}
<p><b>Chunks.</b> With a level <i>K</i>, the steps are grouped into chunks, a new chunk at each step whose symbol has whole level <i>K</i> or above, about 2<sup><i>K</i></sup> steps each; the tree is over the chunks. A larger <i>K</i> keeps fewer thunks and edges, and re-runs a whole chunk after an edit to one of its steps. <i>K</i> = 0 is a chunk a step.</p>
<h3 id="setup-timed">3.5 What is timed</h3>
<p><b>Statics only.</b> Each program is built once, before any timer, and every edit is made to the term directly, so nothing is re-parsed. <b>dev</b> is <code>Statics.mk</code> on the edited term, as dev runs it after an edit, and again on the unchanged term (its memo). <b>Statics from scratch</b> is <code>uexp_to_info_map</code> on the whole term. <b>Adapton’s time</b> is the edit’s work alone: putting the edited step again, the repair, and the re-analyses it makes. Parsing and MakeTerm are timed on their own (section 5.3). All in the JavaScript build, on GitHub’s runners, one run per edit.</p>

<h2 id="engine">4. The engine: maps or hash tables</h2>
<p><b>adapton-ml’s graph moved from persistent maps to mutable hash tables. On report 092’s sort bench, repairs got about 1.5× faster natively and 1.6–1.8× in JavaScript at 100,000 elements, while first runs barely changed.</b> The graph is four tables: the nodes, keyed by symbol; the edges, keyed by number; each node’s readers; and the top level’s newest edge for each name. Before, the four were persistent <code>Map</code>s in one record, replaced on every update. Semantics are unchanged: the tests pass in both of adapton-ml’s modes, and adapton-consensus’s experiments agree. To keep a snapshot, <code>scratch</code> now copies the tables. The data the engine stores, the hash trie’s versions among it, is still persistent: only the engine’s own bookkeeping is mutable.</p>
{tab_engine(nt())}
<p><b>The change shows in repairs, not in building, and more at larger sizes and in JavaScript.</b> A repair is many small lookups and updates to the graph (finding an edge’s readers, checking a node, marking it clean), each a <i>log n</i> walk and a rebuilt path in a persistent map, and one hash and one write in a table. A first run is dominated by running the program itself. In JavaScript a persistent map’s rebuilt paths are allocations the garbage collector pays for, so the tables gain more there. The commit’s “about 2×” is this bench’s large repairs in JavaScript; we did not run the statics experiment on the old engine, so its gain in Hazel is not measured.</p>

<h2 id="results">5. Results</h2>
<h3 id="results-list">5.1 The first experiment: the association list</h3>
<p><b>An edit that keeps a definition’s type re-analyzes that definition alone and runs 3–4× faster than dev; an edit that changes a type re-analyzes everything after it and, near the start of the program, runs up to 2.6× slower than dev.</b> Each thunk’s argument is the whole context, so a change to <code>a<sub>k</sub></code>’s type changes the argument of every later definition, and each runs again, as its own call to the statics, with Adapton comparing its argument (a context of up to 400 entries) and storing its result. Nothing in that is cheaper than dev’s one pass, so a change at the start, re-running all 400, costs 2.6× dev; at the end, re-running 2, it is 4.5× faster.</p>
{tab_stat(nt())}
<h3 id="results-trie">5.2 The hash trie and the level tree</h3>
<p><b>With the trie as the context and the definitions a level tree, an edit re-analyzes at most 2 definitions at every size, and takes about 1 ms (0.6–1.4 ms, <i>K</i> = 0), while dev grows from 4.5 ms at 100 small definitions to 1.1 s at 5,000, and to 2.3 s at 2,000 large ones: about 1,200× faster than dev at 5,000 small definitions, 1,700× at 2,000 large ones.</b> The count is the least possible: 1 for a same-type edit, 2 for a new type, at the start, middle or end. The time is flat in the program’s size, the level tree at work. At 5,000 large definitions, dev’s pass ran node out of memory, so that size has no row.</p>
{tab_trie(nt())}
{tab_trie(nt(), "large") if HAS_LARGE else ""}
{fig_cross() if RUN5 else ""}
<p><b>Chunking does not pay yet.</b> With <i>K</i> = 2 (chunks of about 4 definitions) and <i>K</i> = 4 (about 16), the re-analyses are the same, since a chunk’s other steps are put with equal values and cut off, but the time is no lower and sometimes higher (up to 5 ms at <i>K</i> = 4): re-running a chunk costs more than the thunks it saves. Chunks should pay where the bookkeeping per step is large against its work, which these one-line definitions are not.</p>
<h3 id="parsing">5.3 Parsing, beside type checking</h3>
<p><b>On the same program, building the term costs more than type checking it: MakeTerm, which dev runs on the whole program after every edit, takes 2–4× the statics’ time, and grows faster than linearly too; Hazel’s linear parser costs about half the statics for one-line definitions, and up to twice for large ones.</b> At 5,000 small definitions, FastParse took 0.4 s, putting its tiles into a zipper 0.15 s, MakeTerm 4.7 s, and the statics 1.2 s (Table 6). So once the statics are incremental, about 1 ms an edit, MakeTerm is what an edit still pays for, in proportion to the program and more: it is the next place for the editor’s ids and Adapton’s early cutoff, a term rebuilt only along the edited tile’s path.</p>
<p><b>Two parsers.</b> The test first built its programs with the editor’s typing parser (<code>Parser.to_zipper</code>, the fallback when a paste cannot take the fast path), which types the text one character at a time and remolds as it goes: 3 s at 100 definitions, 491 s at 1,000, 35 minutes at 2,000, the reason the first run ran out of time. That is a cost of the test’s setup, not of an edit. FastParse parses with Menhir, linearly in principle, though its times here grow faster than the text (85 ms for 15 KB, 3.2 s for 325 KB of large definitions), so its weave back into tiles may not be.</p>
{tab_parse(nt()) if HAS_PARSE else ""}

<h3 id="toy">5.4 A toy type checker: cheap, and why Hazel’s statics are not</h3>
<p><b>The same three pieces around a toy checker (section 9’s proposed standard experiment) give the same counts, at most 2 definitions re-checked per edit, but the toy checks a definition about a thousand times faster than Hazel does, so checking it from scratch is hard to beat: Adapton wins with large definitions past about 150 of them, and with one-line definitions only near 5,000.</b> The toy language has integers, floats, variables, arithmetic, a comparison and <code>if</code>; the programs and edits are section 3.1’s. Its checker is a few lines: one recursive pass, the context an association list.</p>
{fig_toy() if TOY else ""}
<p><b>Tuning <i>K</i> for tiny programs helps a little, and not enough.</b> Two constants can be tuned apart: the loop’s chunk level <i>K</i>, and the trie’s depth (how many keys share a leaf). At 100 definitions the best pairs repair an edit in about 30 µs, against 3 µs to check the whole program again; at 1,000, about 40–50 µs against 25 µs. Below about 30 µs is the cost of any repair, however small the change: replacing the edited step, forcing the root, walking one path of the level tree, comparing what the edit reached. Chunks (<i>K</i> ≥ 2) cost more than they save at every size, more than the re-run of a few steps should: each re-run step puts a new version of its trie path, and that cost is not yet broken down.</p>
{tab_depth(nt()) if TOYD else ""}
<p><b>Hazel’s statics cost about 45 µs a definition in a program of 100, and the cost grows with the program: about 230 µs a definition at 5,000.</b> Dev’s <code>Statics.mk</code> takes 4.5 ms at 100 small definitions, 74 ms at 1,000, 192 ms at 2,000 and 1.14 s at 5,000 (Table 4), and with large definitions 2.3 s at 2,000; at 5,000 large ones, node ran out of memory. The toy’s cost per definition is flat, about 0.03 µs natively and 0.1–0.2 µs in JavaScript. So the gap is hundreds of times in a small program and grows with its size.</p>
{tab_perdef(nt()) if TOY else ""}
<p><b>Where Hazel’s analysis spends its time: a CPU profile of dev’s statics alone, at 2,000 small definitions, puts a third of it in one list length, which makes the analysis quadratic.</b> (CI run 49315190234: <code>node --cpu-prof</code> over ten whole analyses and ten of <code>Statics.mk</code>; shares of the time sampled under <code>uexp_to_info_map</code>, 2.9 s.)</p>
<ul>
<li><b>35%: counting the context, at every <code>let</code>.</b> To find what a pattern bound, so that its variables leave the co-context, <code>CoCtx.mk</code> calls <code>Ctx.added_bindings</code>, which takes <code>List.length</code> of the context before and after the pattern and splits off the difference. The context holds the builtins and every binding so far, so each <code>let</code> walks all of it, twice: quadratic in the number of definitions, as Table 4’s growth showed. The new bindings are the front of the context, ahead of the old one, which is shared, so walking the new context until it reaches the old one finds them in time proportional to what the pattern bound. That one change should make the statics close to linear.</li>
<li><b>27%: keeping information for every node.</b> Each expression’s and pattern’s record is inserted into a map keyed by id (<code>add_info</code>, a balanced tree’s insertion and rebalancing), one insertion per node. The toy keeps only each definition’s type and errors.</li>
<li><b>The rest is the analysis proper</b>: patterns (a quarter, overlapping the above, since a pattern’s analysis also extends the context and adds its records), comparing names, types’ meets and normal forms. The garbage collector takes 9% of the whole run.</li>
<li><b>JavaScript.</b> The toy runs 3.5–5× slower compiled by js_of_ocaml than natively, so part of Hazel’s cost is the build; most of the gap is what the analysis does.</li>
</ul>
<p><b>So Adapton pays in Hazel, and not in the toy, because each definition’s analysis is expensive and gets more so as the program grows; the per-edit repair, about 1 ms in Hazel’s JavaScript build, does not grow.</b> Making the analysis itself cheaper and linear would narrow the gap from both sides.</p>

<h2 id="names">6. The names: the editor’s ids</h2>
<p><b>The editor’s tile ids. An edited node keeps its id, so a tile’s id names a place in the program, not what is written there, and that is what an Adapton name is.</b> In Adapton a name outlives its contents: putting new contents under an old name makes a new version of the same node, and the edges that read the old version are signaled. An edit in Hazel would be exactly that: the same id, new syntax, a new version, and only the analyses and evaluations that read it in question.</p>
{tab_ids(nt())}
<p><b>Measured: no edit re-assigns an unchanged tile’s id, and an edited token keeps its own 98% of the time.</b> A property test (hazelgrove/hazel, branch <code>id-persistence-test</code>, CI run {ID_RUN}) drove 8,000 seeded random actions (moves, typed characters, deletions) through the editor’s own actions on five programs; 7,467 applied, 2,677 of them changing the tiles. After each, old and new tiles were matched by label, in order. 35,306 tiles came through an edit unchanged, and no edit minted more new ids than it made new tiles (961 new ids against 2,482 new tiles). Of the 1,319 edits that changed exactly one token’s text, the token kept its id in 1,288 (97.7%); the other 31, probably tokens split or turned into keywords, are still to be looked at.</p>
<p><b>Ids are sticky.</b> Typing into a token or deleting a character from it keeps its id. Even deleting a whole token and typing a new one usually keeps the id: the deletion hands the id to the hole left behind, and the new token takes the hole’s id. A form such as <code>let … in</code> is one tile, so its id holds through any edit to its parts. Only syntax typed where there was none gets a new id, and a paste or an agent’s rewrite keeps the ids of everything it leaves unchanged.</p>
<p><b>Two limits.</b> A program opened from text gets new ids everywhere, so a graph cannot survive opening a file (a saved document keeps them, so reloading the page is fine). And a node an edit changes into a different construct is new syntax, with a new id; its readers are signaled through the hole or the parent that held it.</p>
<p><b>A name is more than an id inside a function.</b> One piece of syntax evaluates many times, once per call, so for evaluation inside calls a name must also say which call: the tile’s id within a space for the call. For type checking, a definition’s tile id within its module is enough, since a definition is checked once per context it is defined in.</p>

<h2 id="designs">7. Related work on Hazel, compared</h2>
<p><b>Hazel’s team has two incremental designs, one for type checking and one for evaluation, and each answers the question this report asks in its own way.</b> For type checking, Porter, Kirisame, Wei, Panchekha and Omar’s incremental bidirectional typing (2025) propagates type updates through the marked program itself. For evaluation, the team’s recent submission (its ideas discussed here as the draft paper ideas, to compare against, not to claim) re-uses evaluation by id and dirty flags, and is dev’s runtime. Each is set beside this report’s Adapton experiment below.</p>
<h3 id="rel-porter">7.1 Incremental bidirectional typing via order maintenance</h3>
<p><b>Porter et al. make type checking incremental at every expression, by a calculus of local update steps, proved equal to re-analysis from scratch; their implementation never traverses the unchanged program, and is 276× faster than from scratch over a large stress test.</b> Thomas J. Porter, Marisa Kirisame, Ivan Wei, Pavel Panchekha and Cyrus Omar, “Incremental Bidirectional Typing via Order Maintenance”, <a href="https://arxiv.org/abs/2504.08946">arXiv:2504.08946</a>, April 2025.</p>
<ul>
<li><b>The calculus.</b> A program carries its types and error marks (the marked and annotated lambda calculus, a variant of the marked lambda calculus Hazel’s statics follow). An edit action marks some types dirty; small update steps, each cleaning one dirty type and dirtying its neighbours’, carry the change along the bidirectional rules. Updates may interleave with later edits; once they quiesce, the result equals a from-scratch analysis, proved in Agda.</li>
<li><b>The implementation, Malcom</b> (in OCaml). The program is a mutable tree. Each node has two timestamps, its place in a pre-order and a post-order walk, drawn from an order-maintenance structure (Bender et al.’s), so that whether one node contains another is a comparison of intervals. Each variable points to its binder, and each binder keeps its variables in a splay tree ordered by timestamp. A global map from each name to its binders finds a new variable’s binder in O(log <i>n</i>), and splitting a splay tree re-binds the variables a new binder captures. Dirty types wait in a priority queue ordered by timestamp, so updates flow in program order, upstream before downstream.</li>
<li><b>Early cutoff, as an optimization.</b> The calculus dirties every type that might change; Malcom skips dirtying a type whose new value equals the old, comparing types structurally (their “unchanged type optimization”).</li>
<li><b>The evaluation.</b> A synthesized edit trace builds 100 nested copies of merge sort (split, merge and sort per layer, the sorts shadowing one another, each choosing a split and a merge in scope at random), then makes 500 random edits, each reverted: replacing leaves and binders, wrapping and unwrapping. Edits that change binding structure grow with the program; most do not.</li>
<li><b>In Hazel?</b> Not yet: the authors plan to bring it to a future version of Hazel, and dev’s statics are still from scratch (section 2).</li>
</ul>
{tab_related(nt())}
<p><b>The two meet in the middle: Malcom is precise everywhere by building the structure into the program; the Adapton experiment gets the same counts for top-level definitions by putting a generic engine around Hazel’s unchanged statics.</b> What Malcom keeps per variable (a pointer to its binder) the experiment gets from the trie: a definition depends on exactly the paths of the names it looks up, so a type change reaches the definitions that use that name, as Malcom’s binder reaches its variables. Where Malcom orders updates by timestamps, the level tree orders the definitions by their symbols’ levels; both avoid walking the unchanged program. Malcom’s unchanged-type optimization is Adapton’s early cutoff, which the experiment gets at every edge, and, through projections, at a part of a value.</p>
<p><b>Where each is ahead.</b> Malcom works at every expression and every binder, inside functions and nested lets; the experiment works at top-level definitions only, and re-analyzes a changed definition whole, which is cheap for one-line definitions and not for a long one. Malcom is proved; the experiment is checked against the whole program’s statics, edit by edit. The experiment’s parts are generic and reusable (a trie and a loop, both in adapton-ml, section 3) and leave Hazel’s statics as they are; Malcom is a type checker of its own. The two could combine: the experiment’s per-definition thunks around Malcom’s analysis of each definition, or Malcom’s binder pointers kept as an Adapton map.</p>
<p><b>A shared benchmark.</b> Porter et al. hope their merge-sort tower will be ported to other systems. The Adapton standard’s toy type-checking experiment (section 9) is the place for a version of it, beside our lets.</p>
<h3 id="rel-draft">7.2 The draft paper ideas: incremental evaluation by provenance</h3>
<p><b>The team’s recent submission re-uses evaluation across arbitrary edits, keyed by the editor’s ids, deciding re-use by provenance and dirty flags rather than by comparing values; it is proved sound after any sequence of edits, and it is dev’s runtime.</b> It wants three things it found nowhere else: re-use across any edit to the program, not only changes to marked inputs; no special constructs for the programmer; and a runtime that stays debuggable, with intermediate values and stack traces. It builds a family of calculi on a reference evaluator:</p>
<ul>
<li>re-use by id, first deciding by comparing environments, then by flags that say whether each variable’s source was re-used;</li>
<li>the cache keyed by call stack and id, so that expressions inside calls can be re-used (in Hazel, up to a call depth of 4);</li>
<li>print statements with their call stacks; pattern matching; and re-use of the parts of a pattern whose components did not change, past a tuple “bottleneck”.</li>
</ul>
<p>Each calculus is proved, in Lean, to agree with the reference evaluator after any sequence of edits (multi-edit soundness). In Hazel, six scenarios, edit sequences generated by Hazel’s agent harness from text descriptions, each run 200 times: edits downstream of a report’s data ran 4–11× faster than evaluating from scratch, and a scenario where everything is downstream ran at 0.88×, re-use costing a little where there is nothing to re-use.</p>
<p><b>The draft sets Adapton aside on two grounds, and the experiment here meets both for type checking.</b> First, that Adapton changes only designated inputs and needs the programmer to mark them: here the marking is done by the language implementation, around its own statics, and the programmer marks nothing; the inputs are the editor’s tiles, named by their ids, as the draft’s are. Second, that comparing values is defeated by closures: types are small, comparable data, so type checking is where comparing pays most and costs least. For evaluation, the draft and Adapton agree on closures in practice: both treat two closures as equal when the variables their bodies use are equal.</p>
<p><b>Does dev run the draft? Its core, yes; the call-stack and pattern-part extensions, not at <code>{DEV}</code>.</b> Dev’s cache is keyed by id alone, and caches nothing with a non-empty call stack, a rule in the code since its first version; its flag has two values, Clean and Dirty. The draft’s benchmarks ran on an implementation with a flag to choose the calculus; whether the extensions live on a branch is a question for the authors.</p>
<p><b>The draft paper ideas and Adapton answer different questions: “is this the same piece of code, reading the same things?”; and “did what this read change?”</b> Live programming needs both, because a programmer edits the program and, through livelits, probes and inputs, its data.</p>
{fig_axes()}
{tab_compare(nt())}
<p><b>The deepest difference is the early cutoff.</b> The draft’s evaluator never compares values, so a re-run whose result is the same as last time still marks everything downstream dirty. Adapton compares each recorded value with the new one, and an unchanged result stops the repair; projected edges (section 3.3) make that finer, a part of a value rather than the whole. Not comparing is what lets the draft handle closures and keep probes and stack traces simple; comparing is what lets Adapton stop early. They also differ in demand: the draft’s pass is eager, walking the whole program and skipping what is clean; Adapton is lazy, and computes only what is forced.</p>
<h3 id="rel-other">7.3 Chordata</h3>
<p><b>A third design, Chordata (Kirisame et al., 2026), learns re-usable patterns of reductions on abstract-machine states (shortcut memoization), and re-uses even within one run.</b> As the draft describes it, Chordata gets speedups beyond what dependency tracking can, at the cost of a runtime whose re-use is harder to predict and debug, and it runs on a separate variant of Hazel. The draft sees the two as complementary: its own re-use on shallow expressions, Chordata’s inside recursion. Adapton’s named thunks inside recursion are a third candidate for that place (section 8).</p>

<h2 id="lend">8. What Adapton could lend Hazel’s core</h2>
<p><b>adapton-ml is OCaml, as Hazel is, so it links into Hazel’s core with no port; section 5 shows it working for the statics, the first of the two places dev lacks.</b></p>
<p><b>Type checking, with early cutoff.</b> Sections 3 and 5 do it for top-level definitions. Next are definitions inside modules and functions, and the editor’s real programs, where definitions use many names and the context holds the builtins.</p>
<p><b>Evaluation inside calls.</b> Dev’s boundary at function bodies is where Adapton’s named thunks are meant to work: a recursive function whose calls are named (the call’s tile id within a space for its caller, section 6) re-runs only the calls whose inputs changed. Combined with dev’s pass, the editor’s ids would decide what is the same code, and Adapton would decide, inside calls, what is the same computation.</p>
<p><b>Demand.</b> Probes and the visible part of a result are natural demands: only what is shown would be forced.</p>
<p><b>A test, from the consensus.</b> An Adapton engine inside Hazel could log its history in the standard’s format and be checked against Fumola, adapton-rs, adapton-ml and adapton-lean on the shared experiments.</p>
<p><b>What it costs.</b> Bookkeeping per node (section 4 and report 096), more in JavaScript; comparing large values (types are small, evaluation’s values may not be); choosing names well; and keeping probes right where results are re-used rather than re-run.</p>

<h2 id="next">9. What next</h2>
<ol>
<li>Fix <code>Ctx.added_bindings</code>’s two list lengths per <code>let</code> (section 5.4), measure dev’s statics again, and profile MakeTerm the same way.</li>
<li>Make MakeTerm incremental: a term rebuilt along the edited tile’s path, by the editor’s ids.</li>
<li>Run the statics experiment on adapton-ml’s old engine (persistent maps), to measure section 4’s change in Hazel itself.</li>
<li>Take the trie to the editor: key it by binder ids (Ctx.t’s entries carry them), put the builtins in, and drive it from the editor’s changed tile ids on Hazel’s own example programs.</li>
<li>Propose a standard toy type-checking experiment to adapton-consensus: lets in a small language, the context a hash trie, the definitions a <code>Loop</code>, edits that keep or change a type, timed per repair in every member; and a version of Porter et al.’s merge-sort tower.</li>
<li>Make destination passing a standard thunk form: a thunk given the symbol of its destination, ending in a put to it and returning its pointer, so its readers are never signaled when its result does not vary.</li>
<li>Add projected edges, the hash trie and <code>Loop</code> to the standard, with a standard way to write records and arrays as values.</li>
<li>Ask the incremental evaluator’s author whether re-use inside calls and finer-grained flags were built, and where; look at the 31 edits that gave a token a new id.</li>
</ol>

<h2 id="method">10. How this was put together</h2>
<p>What dev runs is read from hazelgrove/hazel at <code>{DEV}</code> (origin/dev on 2026-12-13): IncrEval.re, ReusePass.re, Evaluator.re, CachedStatics.re, and the history of IncrEval.re (55c1ab7201, April 2026, onward); how ids are assigned, from Insert.re, Destruct.re, Zipper.re, EditIdentity.re and PersistentZipper.re, read, then tested (section 6). The statics timings of dev’s editor are from our earlier profiling (October 2026, #2609 finding 7). The measurements are CI runs on branches of dev: the id test (run {ID_RUN}), the first statics experiment (run {ST_RUN}), and the trie with the level tree (hazelgrove/hazel #3248, its own workflow, run {TR_RUN}), vendoring Adapton/adapton-ml #3. The engine comparison (section 4) ran on this laptop, adapton-ml’s <code>bin/report92</code> built at 52a9b07 and 122c407, natively and with js_of_ocaml. The figures of graphs are made up to illustrate, not measured; the draft paper ideas are the team’s recent submission on incremental evaluation (an OOPSLA 2027 draft), discussed to compare against, its text and figures not copied; Porter et al. is read from arXiv:2504.08946.</p>
</main></body>'''

G92 = open(os.path.join(ROOT, "092", "gen092.py")).read()
BUBBLE = open(os.path.join(ROOT, "091", "gen091.py")).read()
BUBBLE = BUBBLE[BUBBLE.index('BUBBLE = """') + 12: BUBBLE.index('</script>"""') + 9]
BUBBLE = BUBBLE.replace("""b.hidden = false; var x""", """if (d.n) { var nl = document.createElement("div"); nl.className = "note"; nl.textContent = d.n; b.appendChild(nl); }
      b.hidden = false; var x""")
EXTRA = G92[G92.index('EXTRA = """') + 11: G92.index('"""', G92.index('EXTRA = """') + 11)]
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
MORE = """
.subtitle { color: var(--muted); margin-top: -0.4rem; }
.main-idea { border-left: 4px solid var(--accent); padding: 0.5rem 0.9rem; margin: 1rem 0; background: color-mix(in srgb, var(--accent) 7%, var(--paper)); }
ul.findings li { margin: 0.25rem 0; }
.wrap { overflow-x: auto; max-width: 100%; }
table.zones td, table.zones th { text-align: right; }
table.zones td:nth-child(-n+3), table.zones tr:nth-child(2) th:nth-child(-n+3) { text-align: left; }
table.zones .zh { text-align: center; font-weight: 700; }
table.zones .z-l { background: color-mix(in srgb, var(--warn) 9%, var(--paper)); }
table.zones .z-t { background: color-mix(in srgb, var(--accent) 9%, var(--paper)); }
table.zones .z-l.hot1, .key.hot1 { background: color-mix(in srgb, var(--bad) 22%, var(--paper)); }
table.zones .z-l.hot2, .key.hot2 { background: color-mix(in srgb, var(--bad) 45%, var(--paper)); font-weight: 700; }
.key { padding: 0 0.3em; border-radius: 3px; }
.where { white-space: nowrap; }
.where svg { vertical-align: -1px; margin-right: 0.25em; }
table.zones .pct { color: var(--muted); font-size: 0.88em; }
table.zones td:nth-child(4), table.zones td:nth-child(6), table.zones th.zh, table.zones tr:nth-child(2) th:nth-child(4), table.zones tr:nth-child(2) th:nth-child(6) { border-left: 2px solid var(--muted); }
table.zones .z-d { background: color-mix(in srgb, var(--muted) 10%, var(--paper)); }
table.zones td:nth-child(8), table.zones tr:nth-child(2) th:nth-child(8) { border-left: 2px solid var(--muted); }
table.zones .na { color: var(--muted); text-align: center; }
.slow { color: var(--bad); font-weight: 600; }
.pending { color: var(--muted); }
.figcap { color: var(--muted); font-size: 0.9em; margin: 6px 0 1.2rem; max-width: 80ch; }
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + MORE + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
json.dump({"title": TITLE, "blurb": BLURB, "versions": {"hazel dev": DEV},
           "measures": "none yet: the report reads dev's code and proposes an experiment (section 6)",
           "files": ["gen098.py"]}, open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1)
print("wrote 098/index.html;", updated)
