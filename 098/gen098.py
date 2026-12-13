#!/usr/bin/env python3
"""^report(98): Adapton (adapton-ml) in Hazel's core, for type checking and evaluation, beside the incremental evaluator
Hazel's dev runs today (^ticket(1068)). Matthew, 2026-12-13: compare and contrast; "I don't want to report specifics from
the submission"; and whether that work reflects what dev implements. Everything said here about dev is from its public
code (hazelgrove/hazel, origin/dev at 895813ef50); the measurements are two CI runs on branches of dev (section 7)."""
import html, json, math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import dcg_style as D
E = lambda s: html.escape(str(s), quote=True)
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
TITLE = "Adapton in Hazel’s Core? Hazel’s Incremental Evaluator, the Adapton Standard, and What Each Could Lend the Other"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json"))).get("098", "")
DEV = "895813ef50"
ID_RUN = "49170813260"; ST_RUN = "49170817981"; TR_RUN = "49173989726"; TR_SHA = "72144d2f"
def load_trie_run(path):
    # the experiment's own log lines (CI run TR_RUN): one row per size and edit, the association list where it ran
    import re
    kv = lambda line: dict(re.findall(r"(\w+)=(\S+)", line))
    lst, rows = {}, []
    for line in open(path):
        if line.startswith("STATICS-ADAPTON n="):
            d = kv(line); lst[(d["defs"], d["edit"], d["k"])] = (int(d["reanalyzed"]), float(d["incr_ms"]))
    for line in open(path):
        if line.startswith("STATICS-ADAPTON-TRIE "):
            d = kv(line); n = int(d["n"]); k = int(d["k"])
            where = "start" if k == 0 else "end" if k == n - 1 else "middle"
            rl, lm = lst.get((d["defs"], d["edit"], d["k"]), (None, None))
            rows.append((int(d["defs"]), d["edit"].replace("-", " "), where, rl, int(d["reanalyzed"]), lm,
                         float(d["trie_ms"]), float(d["dev_ms"]), float(d["dev_again_ms"])))
    order = {"same type": 0, "new type": 1}; wo = {"start": 0, "middle": 1, "end": 2}
    return sorted(rows, key=lambda r: (r[0], order[r[1]], wo[r[2]]))
TRIE5 = load_trie_run(os.path.join(HERE, "data", "trie-run.log")) if os.path.exists(os.path.join(HERE, "data", "trie-run.log")) else None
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

def tab_trie(n):
    # three zones: the association list (up to 400 definitions), the hash trie, and dev's own path (Statics.mk), each
    # Adapton time with its share of dev's in parentheses; a list cell tinted where the list is far above the trie
    rows = TRIE5 or [(d, e, w, rl, rt, lm, tm, wm, None) for d, e, w, rl, rt, lm, tm, wm in TRIE]
    def ms(x): return f"{x:.0f} ms"
    def pct(x, dev): return f'{ms(x)} <span class="pct">({100 * x / dev:.0f}%)</span>' if dev else ms(x)
    def hot(lst, tri, strong, mild):
        r = lst / max(tri, 0.5)
        return " hot2" if r >= strong else " hot1" if r >= mild else ""
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> Table 4’s programs and edits, and larger ones, in three zones. '
         '<b>Association list</b>: as in Table 4 (run up to 400 definitions only). <b>Hash trie</b>: the context an Adapton hash trie, each definition’s thunk adding its own bindings, and after an edit only the edited definition’s thunk put again, the rest forced. '
         '<b>dev</b>: dev’s own statics, <code>Statics.mk</code>, which analyzes every definition after any edit, then answers the unchanged program from its memo (its only incremental step). '
         'Each Adapton time has its share of dev’s time after the edit in parentheses: under 100% is faster than dev. Tinted list cells: the list far above the trie, '
         '<span class="key hot2">10× or more</span> or <span class="key hot1">1.3× or more</span>; hover for the ratio. One run each, in the JavaScript build, the timer in whole milliseconds. (hazelgrove/hazel #3248 at ' + TR_SHA + ', vendoring Adapton/adapton-ml #3; CI run ' + TR_RUN + '.)</p>'
         '<div class="wrap"><table class="zones"><tr><th colspan="3"></th><th colspan="2" class="z-l zh">Association list</th>'
         '<th colspan="2" class="z-t zh">Hash trie</th><th colspan="3" class="z-d zh">dev (no Adapton)</th></tr>'
         '<tr><th>definitions</th><th>edit</th><th>where</th><th class="z-l">re-analyzed</th><th class="z-l">time</th>'
         '<th class="z-t">re-analyzed</th><th class="z-t">time</th><th class="z-d">re-analyzed</th><th class="z-d">after the edit</th><th class="z-d">unchanged, again</th></tr>']
    for d, e, w, rl, rt, lm, tm, dm, da in rows:
        if rl is None:
            lc = '<td class="z-l na">—</td><td class="z-l na">—</td>'
        else:
            hc, hm = hot(rl, rt, 10, 1.3), hot(lm, tm, 10, 1.3)
            tc = f' title="{rl / rt:.0f}× the trie’s re-analyses"' if hc else ""
            tmt = f' title="{lm / max(tm, 0.5):.1f}× the trie’s time"' if hm else ""
            lc = f'<td class="z-l{hc}"{tc}>{rl}</td><td class="z-l{hm}"{tmt}>{pct(lm, dm)}</td>'
        t.append(f'<tr><td>{d:,}</td><td>{e}</td><td>{where(w)}</td>{lc}'
                 f'<td class="z-t"><b>{rt}</b></td><td class="z-t">{pct(tm, dm)}</td>'
                 f'<td class="z-d">all {d:,}</td><td class="z-d">{ms(dm)}</td><td class="z-d">{ms(da) if da is not None else "—"}</td></tr>')
    return "".join(t) + "</table></div>"

def tab_compare(n):
    return table(["", "dev’s reuse pass", "the Adapton standard"], [
        ["what changes", "the program, by any edit", "the program’s inputs: puts and pokes to named cells, the program fixed"],
        ["identity", "the editor’s ids for the syntax (tylr’s tiles; a diff when an agent rewrites a definition)", "names the program chooses (symbols, spaces)"],
        ["how a change travels", "forward, in one pass from the root: dirty flags ride along with variables’ provenance", "backward from the changed cell (signal), then a demand-driven repair down the recorded edges"],
        ["values compared?", "no; closures are hard to compare in general", "yes, at every recorded edge, closures by the variables they name (as dev’s co-context check effectively does)"],
        ["an unchanged result", "stays dirty downstream", "stops the repair"],
        ["demand", "eager: the whole program, skipping the clean parts", "lazy: only what is forced"],
        ["inside functions", "nothing cached (the call stack must be empty)", "the main point: named thunks inside recursion"],
        ["space", "the cache rebuilt each run, so bounded by the program", "the graph persists between runs"],
        ["what is checked", "the value and the probes equal a from-scratch run’s", "the history equals the standard’s, item for item, across four members"],
    ], "Two incremental designs, side by side.", n)

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 098 · Hazel, incremental computation · 2026-12-13, revised {updated} MST · <span class="wip">work in progress</span> · ^ticket(1068), after <a href="../096/">report 096</a> and <a href="../097/">report 097</a></p>
<h1>{TITLE}</h1>
<p class="subtitle">Matthew, 2026-12-13: compare Hazel’s incremental-evaluation work with the Adapton standard, ask what adapton-ml could do inside Hazel’s type checking and evaluation, and say whether what has been written about that work is what dev runs.</p>
<p class="main-idea"><b>The main idea.</b> Hazel’s dev already re-uses evaluation across edits to the program, keyed by the editor’s ids and steered by clean and dirty flags, but only outside function calls, and its type checker starts over at every edit. Adapton re-uses across changes to data, compares results so that an unchanged one stops the work, and caches inside recursion. They cover different kinds of change, and they compose: adapton-ml is OCaml, as Hazel is, so the pieces dev lacks (incremental type checking, re-use inside calls) are where it could help first. And the names Adapton needs are already there: the editor keeps a node’s id when the node is edited, so a tile’s id names a place in the program, which is what an Adapton name is.</p>
<ul class="findings">
<li><b>Dev’s evaluator</b> caches by expression id, outside calls only, with provenance and flags for variables; its type checking is not incremental (<a href="#dev">2</a>).</li>
<li><b>The design written about it</b> goes further than dev in two places: re-use inside calls, and dirtiness tracked for parts of values (<a href="#reflects">3</a>).</li>
<li><b>The two designs differ</b> in what changes (the program, the data), how a change travels, and whether values are compared (<a href="#compare">4</a>).</li>
<li><b>The names are the editor’s ids:</b> editing a node keeps its id; deleting it hands the id to the hole, and filling the hole takes it back; only new syntax, and programs opened from text, get new ids (<a href="#names">5</a>).</li>
<li><b>Measured:</b> random edits re-assign no unchanged tile’s id; with adapton-ml, an edit that keeps a definition’s type re-analyzes it alone, 3–4× faster than the whole program, while a type change re-analyzes everything after it (<a href="#experiment">7</a>).</li>
<li><b>A map, built:</b> a hash trie whose lookups create their paths, read through projected edges; a type change then re-analyzes 2 definitions, not all after it, though the time is no better yet (<a href="#map">8</a>).</li>
<li><b>Adapton could lend</b> early cutoff to type checking and re-use inside calls to evaluation; the costs are bookkeeping per node, compiled to JavaScript (<a href="#lend">6</a>).</li>
</ul>
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#question">The question</a></li>
<li>2. <a href="#dev">What dev runs today</a></li>
<li>3. <a href="#reflects">Does the written design match dev?</a></li>
<li>4. <a href="#compare">Two designs, compared</a></li>
<li>5. <a href="#names">What the names should be</a></li>
<li>6. <a href="#lend">What Adapton could lend Hazel’s core</a></li>
<li>7. <a href="#experiment">The first experiment: statics per definition</a></li>
<li>8. <a href="#map">An Adapton map for the context</a></li>
<li>9. <a href="#next">What next</a></li>
<li>10. <a href="#method">How this was put together</a></li>
</ol>

<h2 id="question">1. The question</h2>
<p><b>Hazel re-runs a program on every edit, so how much of that work can be kept, and could Adapton keep more of it?</b> Hazel’s team has built incremental evaluation into dev: after an edit, parts of the program whose inputs have not changed are not re-evaluated. Separately, the Adapton standard (<a href="../097/">report 097</a>) holds four members to one semantics of incremental computation. This report sets the two side by side, without the specifics of any unpublished paper: what dev runs is read from its public code. A third question follows from the second: Adapton needs names that survive an edit, so what in Hazel could they be?</p>

<h2 id="dev">2. What dev runs today</h2>
<p><b>Dev’s evaluator keeps a cache from one run to the next, keyed by expression id, and re-uses an entry when the expression and the provenance of its free variables are unchanged; it caches nothing inside a function call, and the type checker is not incremental.</b> The ids are the editor’s: tylr keeps a tile’s id as the user edits around it, so an unedited expression keeps its id from run to run.</p>
{tab_dev(1)}
<p><b>Provenance is what lets it avoid comparing values.</b> Each variable in scope carries where its value came from (an id, and a path into that value when a pattern took it apart) and whether that source was re-used this run. An expression is re-used only if every variable it uses still comes from the same place, cleanly. The re-use check does compare the expression itself, structurally, against the elaborated term recorded with the entry.</p>
<p><b>Inside a call, nothing is cached.</b> A function’s body is a boundary: calling a function twice runs its body twice, and an edit to one line of a function re-runs every call of it. This is a deliberate rule, in the code since its first version, gathered into one predicate on 2026-12-12 (a2608c1674).</p>
<p><b>The statics start over.</b> Every edit re-runs the whole program’s analysis on the main thread. Our earlier profiling put an analysis at about 370 µs per expression and about 1.5 ms per top-level function, and on the livelit playground’s module slides the statics alone blocked Firefox’s main thread for 20 to 26 s (#2609, finding 7).</p>

<h2 id="reflects">3. Does the written design match dev?</h2>
<p><b>In its core, yes; in two extensions, no.</b> A draft by the evaluator’s author describes the design. Its core is what section 2 reads from the code: a cache keyed by ids, re-use decided by provenance and clean and dirty flags rather than by comparing values, patterns tracked by paths into values, and probes kept right. Dev does not run two parts of the design as written: re-use <i>inside</i> function calls, and dirtiness tracked separately for the parts of a value (a tuple one of whose components changed). Dev’s rule is the opposite of the first (no caching with a non-empty call stack), and its flag has two values, Clean and Dirty. Whether those parts lived on a branch and were left out of dev, or were never in Hazel’s code, is a question for the author; dev’s history shows the no-caching-in-calls rule from the first commit.</p>

<h2 id="compare">4. Two designs, compared</h2>
<p><b>They answer different questions: dev’s, “is this the same piece of code, reading the same things?”; Adapton’s, “did what this read change?”</b> Live programming needs both, because a programmer edits the program and, through livelits, probes and inputs, its data.</p>
{fig_axes()}
{tab_compare(2)}
<p><b>The deepest difference is the early cutoff.</b> Dev never compares values, so a re-run whose result is the same as last time still marks everything downstream dirty. Adapton compares each recorded value with the new one, and an unchanged result stops the repair. Avoiding comparison is what lets dev handle closures and keep probes simple; comparing is what lets Adapton stop early. The two meet in the middle on closures: both treat two closures as equal when the variables their bodies use are equal.</p>
<p><b>They also differ in demand.</b> Dev’s pass is eager: it walks the whole program and skips what is clean. Adapton is lazy: a thunk runs only when something forces it, so a view that shows a program’s first screenful never computes the rest.</p>

<h2 id="names">5. What the names should be</h2>
<p><b>The editor’s tile ids. An edited node keeps its id, so a tile’s id names a place in the program, not what is written there, and that is what an Adapton name is.</b> In Adapton a name outlives its contents: putting new contents under an old name makes a new version of the same node, and the edges that read the old version are signaled. An edit in Hazel would be exactly that: the same id, new syntax, a new version, and only the analyses and evaluations that read it in question.</p>
{tab_ids(3)}
<p><b>Measured: no edit re-assigns an unchanged tile’s id, and an edited token keeps its own 98% of the time.</b> A property test (hazelgrove/hazel, branch <code>id-persistence-test</code>, CI run {ID_RUN}) drove 8,000 seeded random actions (moves, typed characters, deletions) through the editor’s own actions on five programs; 7,467 applied, 2,677 of them changing the tiles. After each, old and new tiles were matched by label, in order. 35,306 tiles came through an edit unchanged, and no edit minted more new ids than it made new tiles (961 new ids against 2,482 new tiles). Of the 1,319 edits that changed exactly one token’s text, the token kept its id in 1,288 (97.7%); the other 31, probably tokens split or turned into keywords, are still to be looked at.</p>
<p><b>Ids are sticky.</b> Typing into a token or deleting a character from it keeps its id. Even deleting a whole token and typing a new one usually keeps the id: the deletion hands the id to the hole left behind, and the new token takes the hole’s id. A form such as <code>let … in</code> is one tile, so its id holds through any edit to its parts. Only syntax typed where there was none gets a new id, and a paste or an agent’s rewrite keeps the ids of everything it leaves unchanged.</p>
<p><b>Two limits.</b> A program opened from text gets new ids everywhere, so a graph cannot survive opening a file (a saved document keeps them, so reloading the page is fine). And a node an edit changes into a different construct (a token that becomes a keyword and starts a form) is new syntax, with a new id; its readers are signaled through the hole or the parent that held it.</p>
<p><b>A name is more than an id inside a function.</b> One piece of syntax evaluates many times, once per call, so for evaluation inside calls a name must also say which call: the tile’s id within a space for the call, as Fumola’s <code>within space</code> names a merge’s rests by the cut that made them. For type checking, a definition’s tile id within its module is enough, since a definition is checked once per context it is defined in.</p>

<h2 id="lend">6. What Adapton could lend Hazel’s core</h2>
<p><b>adapton-ml is OCaml, as Hazel is, so it links into Hazel’s core with no port; the first places it could help are the two dev lacks.</b></p>
<p><b>Type checking, with early cutoff.</b> Make each definition’s analysis a thunk named by its tile’s id (section 5), reading its tiles and forcing the analyses of what it uses. An edit to a definition’s body re-checks it; if its type comes out the same, the repair stops there and its callers are not re-checked. That is the common case in live programming, editing an implementation and not its interface, and it is where dev pays most today, the whole program re-analyzed per keystroke.</p>
{fig_statics()}
<p><b>Evaluation inside calls.</b> Dev’s boundary at function bodies is where Adapton’s named thunks are meant to work: a recursive function whose calls are named (the call’s tile id within a space for its caller, section 5) re-runs only the calls whose inputs changed. Combined with dev’s pass, the editor’s ids would decide what is the same code, and Adapton would decide, inside calls, what is the same computation.</p>
<p><b>Demand.</b> Probes and the visible part of a result are natural demands: only what is shown would be forced.</p>
<p><b>A test, from the consensus.</b> An Adapton engine inside Hazel could log its history in the standard’s format and be checked against Fumola, adapton-rs, adapton-ml and adapton-lean on the shared experiments.</p>
<p><b>What it would cost.</b> Bookkeeping per node, which report 096 measures for adapton-ml natively, and which compiling to JavaScript would add to; comparing large values (types are small, evaluation’s values may not be); choosing names well; and keeping probes right where results are re-used rather than re-run.</p>

<h2 id="experiment">7. The first experiment: statics per definition</h2>
<p><b>An edit that keeps a definition’s type re-analyzes that definition alone and runs 3–4× faster than dev; an edit that changes a type re-analyzes everything after it and, near the start of the program, runs up to 2.6× slower than dev.</b> adapton-ml, vendored into a branch of dev, memoizes each top-level definition’s statics: one thunk per <code>let</code>, named by its tile’s id, its argument the context coming in (an association list, Ctx.t as it is) and the definition, run outside the statics, so Statics.re is unchanged. The context going out is equal after an edit that keeps a type, so every later thunk is put with an equal argument and keeps its result.</p>
<p><b>The setup, and what each label in Tables 4 and 5 means:</b></p>
<ul>
<li><b>The program</b> is synthetic: <i>n</i> pairs of definitions, <code>let a<sub>i</sub> = i in let b<sub>i</sub> = a<sub>i</sub> + b<sub>i−1</sub> in …</code>, ending in the last <code>b</code>. <b>definitions</b>: 100 or 400 (<i>n</i> = 50 or 200).</li>
<li><b>The edit</b> replaces one literal, <code>a<sub>k</sub></code>’s, in place, keeping its tile’s id as the editor does. <b>same type</b>: the literal becomes <code>k + 1000</code>, so <code>a<sub>k</sub></code> stays an Int. <b>new type</b>: it becomes <code>1.5</code>, so <code>a<sub>k</sub></code> becomes a Float and its entry in the context changes. Its one user, <code>b<sub>k</sub> = a<sub>k</sub> + b<sub>k−1</sub></code>, is still an Int (Hazel marks the error at <code>a<sub>k</sub></code>), so no other type changes.</li>
<li><b>where</b> is which <code>a<sub>k</sub></code>: <b>start</b> <i>k</i> = 0, <b>middle</b> <i>k</i> = <i>n</i>/2, <b>end</b> <i>k</i> = <i>n</i> − 1. The box shows the part of the program edited.</li>
<li><b>re-analyzed</b>: the definitions whose statics ran again to bring the program up to date. The least possible is 1 for a same-type edit (<code>a<sub>k</sub></code>) and 2 for a new-type edit (<code>a<sub>k</sub></code> and <code>b<sub>k</sub></code>).</li>
<li><b>adapton-ml</b>: the time for that update with Adapton, each definition a thunk whose argument is the whole context coming in, an association list.</li>
<li><b>dev (no Adapton)</b>: Hazel’s statics run on the whole edited program from scratch (<code>Statics.uexp_to_info_map</code> on the full term), which is what dev does after every edit: its statics are not incremental. Every definition is analyzed.</li>
</ul>
{tab_stat(4)}
<p><b>The slowdowns are type changes early in the program: Adapton re-analyzes nearly as many definitions as dev, one at a time, with its bookkeeping on top.</b> Each thunk’s argument is the whole context, so a change to <code>a<sub>k</sub></code>’s type changes the argument of every later definition, used or not, and each runs again. Each runs as its own call to the statics, and for each, Adapton compares its argument with the last one (a context of up to 400 entries, compared entry by entry up to the first difference) and stores its result. Nothing in that is cheaper than dev’s one pass over the program, so a change at the start, re-running all 400, costs 2.6× dev; at the end, re-running 2, it is 4.5× faster. (Not yet profiled: the comparisons, growing with the context, are the likely reason the cost grows faster than the count.) This over-dirtying is what section 8’s map removes.</p>
<p>The experiment as first planned:</p>
<p><b>Memoize the statics per top-level definition with adapton-ml, each named by its tile’s id, and measure re-checking after edits that keep a definition’s type.</b> The corpus is Hazel’s own example programs and the livelit playground’s slides; the edits, a body change that keeps the type, a change that alters it, and a new definition; the measures, the statics’ time per edit with and without the graph, the analyses re-run, and memory. Its answer is the size of the early cutoff for type checking, the largest gap between the two designs. Before it, a property test should confirm Table 3 from the editor’s side: drive random edit sequences through the zipper and check that every tile the edits do not create keeps its id.</p>

<h2 id="map">8. An Adapton map for the context</h2>
<p><b>The context should be a map whose lookups are themselves incremental: a binary hash trie, its paths the prefixes of the keys’ hashes, its nodes named by those prefixes, and each lookup, not only each binding, creating the path it follows.</b> Then a definition depends on exactly the paths of the names it looks up, a related run of lookups and bindings shares the prefixes it has in common, and a change to one binding changes only the nodes on its own path: changes are isolated to their paths as early as possible. The keys are the binding sites’ ids, which Ctx.t’s entries already carry (each variable’s entry holds its binder’s id), and which survive editing (section 5).</p>
<ul>
<li><b>The structure</b> is William Pugh and Tim Teitelbaum’s hash trie (“Incremental computation via function caching”, POPL 1989, pp. 315–328, doi:<a href="https://doi.org/10.1145/75277.75305">10.1145/75277.75305</a>, section 6): each bit of a key’s hash says left or right, so a trie’s shape is a function of its keys alone. The Motoko base library’s Trie adapts it (<a href="https://github.com/dfinity/motoko-base/blob/master/src/Trie.mo">dfinity/motoko-base, src/Trie.mo</a>; first written by Matthew Hammer as <code>stdlib/trie.as</code> in dfinity/motoko, 8953b59d4a, 2019-03-07).</li>
<li><b>The hashes</b> are the SipHash-1-3 every Adapton member already computes over a symbol’s printed form (report 097).</li>
<li><b>Fixed depth.</b> Motoko’s Trie splits a leaf when it passes eight keys; across small edits that would move keys and rename paths. Here the depth is chosen from the program’s size (its number of distinct symbols) and changes only past thresholds, with hysteresis, so that leaves hold a few keys and editing almost never changes it.</li>
<li><b>No operation shortens a path.</b> Motoko’s <code>filter</code> rebuilds branches with <code>combineReducedNodes</code>, which lifts a leaf beside an empty sibling into its parent’s place and merges small leaves, so a key’s position stops being a function of its hash. Here filtering and removing leave empty nodes in place.</li>
<li><b>Lookups depend on parts.</b> A lookup forces each node with a projection: from a branch the child it takes, from the leaf the value under its key. A projected edge (adapton-ml’s new <code>get_at</code> and <code>force_at</code>) depends on that part alone, so a change beside a key, even in its own leaf, does not reach it. Projections are data (a field, an index, a key, several at once), to be written the same way in each member and added to the standard.</li>
</ul>
<p><b>Built and measured: with the trie as the context, a type change re-analyzes 2 definitions, not every one after it; the time is no better yet.</b> Adapton/adapton-ml #3 adds the trie; #3248 keys it by variable name, one version per binding, and gives each definition’s thunk the trie in place of the context: it looks up the names its definition mentions, analyzes the definition in the builtins and what it found, and returns what its pattern binds.</p>
{tab_trie(5)}
<p><b>Where the trie is slower than dev, the time goes to Adapton’s bookkeeping, not to analysis: the trie analyzes 2 definitions where dev analyzes 400.</b> Two costs add up:</p>
<ul>
<li><b>A walk over every definition.</b> After any edit, the experiment’s driver goes through all the definitions again: it puts each thunk back (comparing its argument with the last), forces it (finding it clean) and adds what it binds to a new version of the trie. At 400 definitions that walk is the trie’s 15–17 ms after a same-type edit, when 1 definition is analyzed: about 40 µs a definition in the JavaScript build, more than analyzing one of these one-line definitions.</li>
<li><b>Marking, after a type change.</b> The changed entry is part of the argument of its trie version’s root node, so that node is replaced, and replacing a thunk signals everything that forced it: a force edge is always signaled, because the thunk’s new result is not known yet. Every later version’s root forced the one before, and every definition’s lookups start at a root, so one type change marks all of them, and each is repaired: its edges checked one by one and found unchanged. That is the rest of the time, up to 31 ms at the start.</li>
</ul>
<p>Section 9 says how to remove both: keep the values in cells, so that a type change signals only the lookups of that one name, and visit only the definitions an edit touched.</p>
<p><b>Visiting only what an edit touched: a loop as a level tree.</b> Walking the definitions after every edit costs time in proportion to the program. Instead, Adapton/adapton-ml #3’s <code>Loop</code> expands a loop into a level tree of thunks over its steps (Figure 3), each step named by its symbol (here, its let’s id). The tree’s shape comes from the symbols’ levels, as a level tree’s does, so an insertion or a deletion changes only its own path. Each step passes a value to the next by destination: it reads the value before it from a cell and writes its own to a cell named by its symbol. A step’s result is then nothing, and what a later step depends on is its get of that cell, which signals only when the value really changed. After an edit, forcing the root repairs the paths the edit marked, O(log <i>n</i>) thunks each, and visits nothing else.</p>
{fig_loop()}

<h2 id="next">9. What next</h2>
<ol>
<li>Ask the incremental evaluator’s author whether re-use inside calls and finer-grained flags were built, and where.</li>
<li>Look at the 31 edits that changed one token and gave it a new id.</li>
<li>Make the trie’s time follow its counts. First, structure in thunks and values in cells: each binding’s value in a cell named by its version, the trie’s nodes holding the cells’ handles, so a type change is a put to one cell, and signaling, which follows a cell’s gets precisely, reaches only the lookups of that name and the definitions that made them. Second, visit only the definitions an edit touched, starting from the editor’s changed tile ids, instead of walking them all.</li>
<li>Add projected edges to the standard, with a standard way to write records and arrays as values, and a standard experiment that uses the hash-trie map (type checking or running a program of lets), for all four members.</li>
<li>Sketch re-use inside calls with named thunks behind dev’s pass, beside <code>caches_here</code>, and measure it on recursive programs.</li>
<li>Log a history from Hazel’s incremental runs in the consensus’s format, to check one experiment against the four members.</li>
</ol>

<h2 id="method">10. How this was put together</h2>
<p>What dev runs is read from hazelgrove/hazel at <code>{DEV}</code> (origin/dev on 2026-12-13): IncrEval.re, ReusePass.re, Evaluator.re, CachedStatics.re, and the history of IncrEval.re (55c1ab7201, April 2026, onward); how ids are assigned, from Insert.re, Destruct.re, Zipper.re, EditIdentity.re and PersistentZipper.re, read, then tested (section 5). The statics timings are from our earlier profiling of dev and the livelit branches (October 2026, #2609 finding 7). The measurements are two CI runs on branches of dev: the id test (run {ID_RUN}) and the statics experiment (run {ST_RUN}), and the experiment again with the trie (run {TR_RUN}). The figures are made up to illustrate, not measured; the comparison with the unpublished design is at the level of its ideas, as its author wrote them, with none of its specifics.</p>
</main></body>'''

G92 = open(os.path.join(ROOT, "092", "gen092.py")).read()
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
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + MORE + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body)
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
json.dump({"title": TITLE, "blurb": BLURB, "versions": {"hazel dev": DEV},
           "measures": "none yet: the report reads dev's code and proposes an experiment (section 6)",
           "files": ["gen098.py"]}, open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1)
print("wrote 098/index.html;", updated)
