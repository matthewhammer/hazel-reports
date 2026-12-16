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
TITLE = "Incremental Type Checking for Hazel: Where an Edit’s Time Goes, and What Adapton Changes"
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
        if "edit" not in d or line.startswith("STATICS-VERIFY") or line.startswith("STATICS-ADAPTON-SETUP"): continue
        key = (d.get("shape", "small"), int(d["defs"]), d["edit"].replace("-", " "), int(d["k"]))
        if line.startswith("STATICS-DEV "): dev[key] = (float(d["whole_ms"]), float(d["dev_ms"]), float(d["dev_again_ms"]))
        elif line.startswith("STATICS-ADAPTON-TRIE "): trie[key + (int(d["kc"]),)] = (int(d["reanalyzed"]), float(d["trie_ms"]), int(d["chunks"]))
        elif line.startswith("STATICS-ADAPTON "): lst[key] = (int(d["reanalyzed"]), float(d["incr_ms"]))
    return dict(dev=dev, lst=lst, trie=trie, errs=errs, parse=parse)
RUN_LOG = os.path.join(HERE, "data", "trie-run.log")
RUN5 = load_run(RUN_LOG) if os.path.exists(RUN_LOG) else None
FIX_RUN = "49325911749"; FIX_LOG = os.path.join(HERE, "data", f"run-{FIX_RUN}.log")
RUNB = RUN5
RUNF = load_run(FIX_LOG) if os.path.exists(FIX_LOG) else None
# (the same experiment again with adapton-ml at main, bad5330, with Adapton/adapton-ml#4's engine: dev with the fix,
# Adapton's edits and its first runs, all in one run; section 3's Table 2 and Figure 3 are made from it, and the
# first published ones, from RUNF and VER_RUN, are appendix E's)
NEW_RUNS = ["49615541867", "49615645637", "49615746929"]
# (the three runs with the node-by-node check, which found no difference in 144 edits; not timed, as the check's
# whole-program analyses slow every later size's dev about 2x)
CHECK_RUNS = ["49603877960", "49609264714", "49609335832"]
NEW_LOGS = [os.path.join(HERE, "data", f"run-{r}.log") for r in NEW_RUNS]
NEW_LOGS = [p for p in NEW_LOGS if os.path.exists(p)]
NEW_RUN = ", ".join(r for r in NEW_RUNS if os.path.exists(os.path.join(HERE, "data", f"run-{r}.log")))
NEW_LOG = NEW_LOGS[0] if NEW_LOGS else None
# (several runs, a list: medians() and the first runs take each value's median across them)
RUNN = [load_run(p) for p in NEW_LOGS] or None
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
    return table(["definitions", "edit", "where", "definitions re-analyzed (DCG thunks re-run)", "adapton-ml", "dev (no Adapton)", "adapton-ml against dev"],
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
    what = ("Section 3’s programs and edits, per edit" if shape == "small" else
            "The same, each <code>b<sub>i</sub></code> large: six conditional terms over <code>a<sub>i</sub></code> and <code>b<sub>i−1</sub></code>, about 60 nodes")
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {what}, in three zones. '
         '<b>Association list</b>: as in appendix A (run up to 400 definitions only). <b>Hash trie</b>: the context an Adapton hash trie, the definitions an Adapton <code>Loop</code> (a level tree of thunks, Figure 2) with one definition a chunk (<i>K</i> = 0); after an edit, only the edited definition’s step is put again and the root forced. '
         '<b>dev</b>: dev’s own statics, <code>Statics.mk</code>, which analyzes every definition after any edit, and then answers the unchanged program from its memo (its only incremental step). '
         'Each Adapton time has its share of dev’s time after the edit in parentheses: under 100% is faster than dev. Tinted list cells: the list far above the trie, '
         '<span class="key hot2">10× or more</span> or <span class="key hot1">1.3× or more</span>; hover for the ratio. One run each, in the JavaScript build' + (', the timer in whole milliseconds' if TIMER_WHOLE else '') + '. Statics only: parsing is outside every timer (section 9). (hazelgrove/hazel #3248 at ' + TR_SHA + ', vendoring Adapton/adapton-ml #3; CI run ' + TR_RUN + '.)</p>'
         '<div class="wrap"><table class="zones"><tr><th colspan="3"></th><th colspan="2" class="z-l zh">Association list</th>'
         '<th colspan="2" class="z-t zh">Hash trie, <i>K</i> = 0</th><th colspan="3" class="z-d zh">dev (no Adapton)</th></tr>'
         '<tr><th>definitions</th><th>edit</th><th>where</th><th class="z-l">definitions re-analyzed</th><th class="z-l">time</th>'
         '<th class="z-t">definitions re-analyzed</th><th class="z-t">time</th><th class="z-d">definitions re-analyzed</th><th class="z-d">after the edit</th><th class="z-d">unchanged, again</th></tr>']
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

def fig_cross(runf=None, run_label=None, setupk=None):
    setupk = SETUPK_N if setupk is None else setupk
    runf = runf or RUNN
    run_label = run_label or f"runs {NEW_RUN}, medians across them, adapton-ml at main (bad5330, with Adapton/adapton-ml#4)"
    FIG[0] += 1; num = FIG[0]
    # time per edit against definitions, log-log, medians of six edits: dev before the fix (RUNB), dev with it, and the
    # Adapton design at K = 0, 2, 4 (both RUNF, one runner); one panel per shape; each point's bubble its ratio to dev
    cols = {"before": "#b0b0b0", "after": "#707070", 0: "#3d7be0", 2: "#7b5cd6", 4: "#1aa39a"}
    figs = []
    for shape in ("small", "large"):
        b, a = medians(RUNB, shape), medians(runf, shape)
        sizes = sorted(set(b) | set(a))
        if not sizes: continue
        series = [("dev, before the fix", cols["before"], True, [(d, b[d]["dev"], "every definition analyzed") for d in sizes if d in b]),
                  ("dev, with the fix", cols["after"], False, [(d, a[d]["dev"], "every definition analyzed") for d in sizes if d in a])]
        for kc in KCS:
            pts = [(d, a[d]["trie"][kc], f"{a[d]['dev'] / a[d]['trie'][kc]:,.0f}× dev with the fix") for d in sizes if d in a and a[d]["trie"][kc]]
            if pts: series.append((f"Adapton, K = {kc}", cols[kc], False, pts))
        figs.append(ill096.plot(f"{num}{'a' if shape == 'small' else 'b'}", f"Time per edit against definitions, {shape} definitions", series,
                                "definitions", "time per edit", f"({'a' if shape == 'small' else 'b'}) {shape} definitions.", xlog=True, ylog=True,
                                xticks=sizes, xfmt=lambda v: f"{v:,}", W=900, H=360))
    cap = (f"Figure {num}. An edit’s statics against the number of definitions, log scales, medians of six edits: dev before the fix (light grey, dashed; run {TR_RUN}), dev with it (grey), and the Adapton design with its loop chunked at <i>K</i> = 0, 2 and 4 (chunks of about 2<sup><i>K</i></sup> definitions; {run_label}, the same runner as dev with the fix). "
           "Adapton’s lines are flat: an edit re-analyzes at most 2 definitions at every size. Hover a point for its ratio to dev.")
    # (c) the crossover: total time against edits, one panel per shape and size (Matthew, 2026-12-15: the crossover plot
    # "integrates the initial run overhead and the repair speedup into one graphical image"). Dev analyzes the whole
    # program once to start and again after every edit: (e + 1) x dev. Adapton pays its first run at every K, then one
    # edit's repair per edit: first + e x edit. Where Adapton's line passes under dev's is the crossover.
    panels, pays = [], []
    for shape in ("small", "large"):
        b, a = medians(RUNB, shape), medians(runf, shape)
        for d in sorted(a):
            dev = a[d]["dev"]
            ks = [(kc, setupk.get((shape, d, kc)), a[d]["trie"][kc]) for kc in KCS if a[d]["trie"][kc] and setupk.get((shape, d, kc))]
            if not ks: continue
            def cross(first, edit):
                if first <= dev: return 0
                return math.ceil((first - dev) / (dev - edit)) if dev > edit else None
            cr = [(cross(f_, e_), kc) for kc, f_, e_ in ks if cross(f_, e_) is not None]
            soon = min(cr) if cr else None
            span = min(40, max(6, 2 * soon[0])) if soon else 20
            step = max(1, span // 10); xs = list(range(0, span + 1, step))
            def note(e, first, edit):
                saved = (e + 1) * dev - (first + e * edit)
                return (f"saves {saved:,.0f} ms against dev" if saved >= 0 else f"{-saved:,.0f} ms behind dev")
            ser = []
            if d in b: ser.append(("dev before fix", cols["before"], "6 4", [(e, (e + 1) * b[d]["dev"]) for e in xs]))
            ser.append(("dev", cols["after"], None, [(e, (e + 1) * dev) for e in xs]))
            for kc, f_, e_ in ks:
                ser.append((f"K = {kc}", cols[kc], None, [(e, f_ + e * e_, note(e, f_, e_)) for e in xs]))
            svg = ill096.plot("x", f"Total time against edits, {shape}, {d:,} definitions", ser, "edits", "total time", "", xticks=xs[::2] if len(xs) > 6 else xs, xfmt=lambda v: f"{v:,}", W=440, H=290, legend_right=118)
            svg = svg[svg.index("<svg"): svg.index("</svg>") + 6]
            if soon is None: head = "Adapton does not catch up"
            elif soon[0] == 0: head = f"Adapton ahead from the start (K = {soon[1]})"
            else: head = f"Adapton ahead after {soon[0]} edit{'s' if soon[0] != 1 else ''} (K = {soon[1]})"
            pays.append((shape, d, soon))
            panels.append(f'<div class="xpanel"><div class="xt"><b>{shape}, {d:,} definitions:</b> {head}</div>{svg}</div>')
    xgrid = f'<p class="xsub">({"c"}) The crossover: total time against edits.</p><div class="xgrid">{"".join(panels)}</div>' if panels else ""
    # (d) the counts per repair against definitions, stacked, at K = 0 (the K with the fastest repair at nearly every size;
    # Matthew, 2026-12-15: a count-stack plot beside every crossover plot; the goal, sublinear growth)
    stack = ""
    cnt = COUNTS if setupk is SETUPK_N else {}
    ccol = {"puts": "#3d7be0", "gets": "#1aa39a", "forces": "#7b5cd6", "misses": "#d98b2b", "reevals": "#d0457a", "reuses": "#8a8f98"}
    cname = {"puts": "puts", "gets": "gets", "forces": "forces", "misses": "misses", "reevals": "re-evaluations", "reuses": "reuses"}
    spans = []
    for shape in ("small", "large"):
        ds = sorted(d for (sh, d, kc) in cnt if sh == shape and kc == 0)
        if len(ds) < 2: continue
        ser, run_tot = [], {d: 0.0 for d in ds}
        for c in CNAMES:
            pts = []
            for d in ds:
                run_tot[d] += cnt[(shape, d, 0)][c]
                pts.append((d, run_tot[d], f"{cname[c]}: {cnt[(shape, d, 0)][c]:,.1f} a repair"))
            ser.append((("+ " if c != "puts" else "") + cname[c], ccol[c], None, pts))
        t0, d0 = run_tot[ds[0]], ds[0]
        ser.append(("O(log n)", "var(--line)", "3 4", [(d, t0 * math.log2(d) / math.log2(d0)) for d in ds]))
        ser.append(("O(n)", "var(--line)", "8 4", [(d, t0 * d / d0) for d in ds]))
        svg = ill096.plot("x", f"Engine counts per repair against definitions, {shape}, K = 0", ser, "definitions", "counts in one repair, stacked", "", xlog=True, ylog=True,
                          xticks=ds, xfmt=lambda v: f"{v:,}", W=440, H=320, legend_right=118)
        spans.append(f'<div class="xpanel"><div class="xt"><b>{shape} definitions, <i>K</i> = 0:</b> from {t0:,.0f} to {run_tot[ds[-1]]:,.0f} counts a repair, {ds[0]:,} to {ds[-1]:,} definitions</div>{svg[svg.index("<svg"): svg.index("</svg>") + 6]}</div>')
    if spans:
        stack = f'<p class="xsub">(d) The engine’s counts in one repair, stacked, against definitions (<i>K</i> = 0).</p><div class="xgrid">{"".join(spans)}</div>'
        cap += (f" (d) The engine’s counts in one repair at <i>K</i> = 0, the <i>K</i> with the fastest repair at nearly every size, against the number of definitions, log scales: each line adds one counter to those below it, so the top line is the total. "
                f"Faint guides: O(log n) (dotted) and O(n) (dashed), both from the smallest size’s total. Means over the six edits, CI run {COUNT_RUN}. Hover a point for that counter alone.")
    cap += (" (c) The crossover, one panel per shape and size: total time against the number of edits, on linear scales. Dev analyzes the whole program once to start and again after every edit, so its line rises by a whole analysis per edit; "
            "Adapton’s line starts at its first run (building the graph over every definition) and rises by one edit’s repair per edit, at each <i>K</i>. Where Adapton’s line passes under dev’s, its first run has paid for itself; "
            "each panel’s heading names the first edit count at which some <i>K</i> is ahead. Hover a point for its total and what it saves against dev.")
    return f'<div id="figure-{num}">{"".join(figs)}{xgrid}{stack}<p class="figcap">{cap}</p></div>'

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
                 "Parsing beside type checking, on the same program, once each (CI run " + PARSE_RUN + ", commit 7fbdfe88df; the trie’s column from run " + TR_RUN + "). Parse: the editor’s linear text parser, FastParse (the Menhir parse, woven back into tiles). Tiles into a zipper: remolding and regrouting them. MakeTerm: the term from the zipper, which dev runs after every edit. Statics: <code>uexp_to_info_map</code> on the whole term, and dev’s <code>Statics.mk</code>, on the program as parsed. Last, for scale, the median time of an edit’s statics with the trie (<i>K</i> = 0, section 3).", n)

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
        ["measured", "by the authors (their §7): 100 nested merge sorts, 500 random edits, 276× faster than from scratch in total; not rerun here", "100 to 5,000 definitions: at most 2 re-analyzed, about 1 ms an edit, against 2.6 ms to 1.4 s for dev with #3265’s fix"],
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
    cap = (f"Figure {num}. The toy type checker (adapton-consensus’s <code>drivers/ocaml/typecheck.ml</code>, timed by its <code>tools/bench_typecheck.py</code>): time per edit against the number of definitions, log scales, the median of nine edits per program (<code>a<sub>i</sub></code> made same, new, then back, at the start, middle and end). "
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
    # one definition's statics from scratch: Hazel before and with the fix (CI, JavaScript), the toy (laptop)
    import statistics as stx
    rows = []
    f = lambda v: "—" if v is None else (f"{v:,.2f} µs" if v < 10 else f"{v:,.0f} µs")
    for shape in ("small", "large"):
        b, a = medians(RUNB, shape), medians(RUNF, shape)
        for d in (100, 1000, 2000, 5000):
            nat = [x["scratch_us"] for x in TOY if x["shape"] == shape and x["defs"] == d]
            js = [r["js_us"] for r in TOYJS if r["shape"] == shape and r["defs"] == d]
            hb = b[d]["dev"] * 1000 / d if d in b else None
            ha = a[d]["dev"] * 1000 / d if d in a else None
            rows.append([shape, f"{d:,}", f(hb), f(ha), f(stx.median(nat) / d) if nat else "—", f(js[0] / d) if js else "—"])
    return table(["shape", "definitions", "Hazel, before the fix", "Hazel, with the fix", "toy, native", "toy, JavaScript"], rows,
                 "What checking one definition costs, from scratch: the whole program’s time divided by its definitions. Hazel: dev’s <code>Statics.mk</code>, medians of six edits (CI runs " + TR_RUN + " and " + FIX_RUN + ", GitHub’s runner, JavaScript). The toy: one pass, an association list as the context (this laptop; JavaScript by js_of_ocaml under node).", n)

def load_kv(path, tag):
    import re
    out = []
    if not os.path.exists(path): return out
    for line in open(path):
        if tag + " " not in line: continue
        line = line[line.index(tag):]
        out.append({k: v for k, v in re.findall(r"(\w+)=(\S+)", line)})
    return out
VER_RUN = "49336334171"; CHAIN_RUN = "49336353682"
SETUP = {(d["shape"], int(d["defs"])): float(d["first_run_ms"]) for d in load_kv(os.path.join(HERE, "data", f"run-{VER_RUN}.log"), "STATICS-ADAPTON-SETUP") if d["kc"] == "0"}
VERIFY = load_kv(os.path.join(HERE, "data", f"run-{VER_RUN}.log"), "STATICS-VERIFY") + load_kv(os.path.join(HERE, "data", f"run-{CHAIN_RUN}.log"), "STATICS-VERIFY")
def _setup_medians(logs):
    import statistics as stx
    acc = {}
    for p in logs:
        for d in load_kv(p, "STATICS-ADAPTON-SETUP"):
            if d["kc"] == "0": acc.setdefault((d["shape"], int(d["defs"])), []).append(float(d["first_run_ms"]))
    return {k: stx.median(v) for k, v in acc.items()}
SETUP_N = _setup_medians(NEW_LOGS)
def _setup_by_k(logs):
    # every K's first run: {(shape, definitions, K): median ms}
    import statistics as stx
    acc = {}
    for p in logs:
        for d in load_kv(p, "STATICS-ADAPTON-SETUP"):
            acc.setdefault((d["shape"], int(d["defs"]), int(d["kc"])), []).append(float(d["first_run_ms"]))
    return {k: stx.median(v) for k, v in acc.items()}
SETUPK_N = _setup_by_k(NEW_LOGS)
# (the engine's counts per first run and per edit: a run of the same experiment that logs them, 2026-12-15; counts do
# not vary between runs, so the times stay the three timing runs' medians)
COUNT_RUN = "49664158395"
COUNT_LOG = os.path.join(HERE, "data", f"run-{COUNT_RUN}.log")
CNAMES = ("puts", "gets", "forces", "misses", "reevals", "reuses")
def _counts(log):
    # {(shape, definitions, K): {counter: mean per repair}}, and the first runs' {(shape, definitions, K): {counter: n}}
    import statistics as stx
    per, first = {}, {}
    if not os.path.exists(log): return per, first
    for d in load_kv(log, "STATICS-ADAPTON-TRIE"):
        if "puts" in d: per.setdefault((d["shape"], int(d["defs"]), int(d["kc"])), []).append({c: int(d[c]) for c in CNAMES})
    for d in load_kv(log, "STATICS-ADAPTON-SETUP"):
        if "puts" in d: first[(d["shape"], int(d["defs"]), int(d["kc"]))] = {c: int(d[c]) for c in CNAMES}
    return {k: {c: stx.mean(x[c] for x in v) for c in CNAMES} for k, v in per.items()}, first
COUNTS, FIRST_COUNTS = _counts(COUNT_LOG)

def _crossover(dev, first, edit):
    # the fewest edits after which Adapton's total (first run, then a repair per edit) is no more than dev's (a whole
    # analysis to start and after every edit); None if it never is
    if first <= dev: return 0
    return math.ceil((first - dev) / (dev - edit)) if dev > edit else None

SETUPK_OLD = _setup_by_k([os.path.join(HERE, "data", f"run-{VER_RUN}.log")])
SETUP_CHAIN = {int(d["defs"]): float(d["first_run_ms"]) for d in load_kv(os.path.join(HERE, "data", f"run-{CHAIN_RUN}.log"), "STATICS-ADAPTON-SETUP") if d["kc"] == "0"}
CHAIN = load_run(os.path.join(HERE, "data", f"run-{CHAIN_RUN}.log")) if os.path.exists(os.path.join(HERE, "data", f"run-{CHAIN_RUN}.log")) else None

def medians(run, shape):
    # per size: dev's median, the trie's median at each K, the most re-analyzed
    import statistics as stx
    out = {}
    if not run: return out
    for one in (run if isinstance(run, list) else [run]):
        for (sh, d, e, k), v in one["dev"].items():
            if sh != shape: continue
            out.setdefault(d, {"dev": [], "trie": {0: [], 2: [], 4: []}, "re": 0})["dev"].append(v[1])
    for one in (run if isinstance(run, list) else [run]):
        for (sh, d, e, k, kc), (re_, ms, _) in one["trie"].items():
            if sh != shape or d not in out: continue
            out[d]["trie"][kc].append(ms); out[d]["re"] = max(out[d]["re"], re_)
    return {d: {"dev": stx.median(v["dev"]), "trie": {kc: (stx.median(x) if x else None) for kc, x in v["trie"].items()}, "re": v["re"]} for d, v in out.items()}

def tab_cross(n, runf=None, setupk=None, counts=None, runs=""):
    runf = runf or RUNN; setupk = SETUPK_N if setupk is None else setupk; counts = COUNTS if counts is None else counts
    f = lambda v: "—" if v is None else (f"{v:,.0f} ms" if v >= 10 else f"{v:.1f} ms")
    g = lambda v: "—" if v is None else (f"{v:,.0f}" if v >= 100 or v == int(v) else f"{v:.1f}")
    rows = []
    for shape in ("small", "large"):
        a = medians(runf, shape)
        for d in sorted(a):
            dev = a[d]["dev"]
            ks = [(_crossover(dev, setupk[(shape, d, kc)], a[d]["trie"][kc]), kc) for kc in KCS
                  if a[d]["trie"][kc] and setupk.get((shape, d, kc)) and _crossover(dev, setupk[(shape, d, kc)], a[d]["trie"][kc]) is not None]
            if not ks: continue
            x, kc = min(ks)
            fr, ed = setupk[(shape, d, kc)], a[d]["trie"][kc]
            c = counts.get((shape, d, kc))
            rows.append([shape, f"{d:,}", f(dev), str(kc), f(fr), f(ed), f"<b>{x}</b>", f((x + 1) * dev), f(fr + x * ed)] + [g(c[k]) if c else "—" for k in CNAMES])
    have = bool(counts)
    return table(["shape", "definitions", "dev with the fix: a whole analysis", "<i>K</i> (soonest to pay)", "Adapton: first run", "Adapton: a repair", "crossover: edits", "dev’s total there", "Adapton’s total there",
                  "puts", "gets", "forces", "misses", "re-evaluations", "reuses"], rows,
                 "The crossover, by program size (Figure 3c): the fewest edits after which Adapton’s total, its first run and then a repair per edit, is no more than dev’s, a whole analysis to start and again after every edit; at the <i>K</i> that pays soonest of 0, 2 and 4. "
                 "0 means Adapton’s first run already costs less than dev’s whole analysis. Times as in Table 2. " + runs
                 + (f"The last six columns are the engine’s counts in one repair at that <i>K</i>, the mean over the six edits (CI run {COUNT_RUN}, the same experiment logging adapton-ml’s counters; the counts do not vary between runs): "
                    "cells and thunks put, cell reads, thunk forces, thunk bodies run for want of a result, thunk bodies run again because an input changed, and forces answered from a cached result."
                    if have else "This run predates the engine’s counts in the log, so the last six columns are empty."), n)

def tab_summary(n, runf=None, setup=None, runs=None):
    runf = runf or RUNN; setup = setup or SETUP_N
    runs = runs or (f"Dev before the fix: CI run {TR_RUN}; dev with it, Adapton’s edits and Adapton’s first runs: runs {NEW_RUN}, each value the median across them (each run one runner), "
                    f"adapton-ml at its main (bad5330), with Adapton/adapton-ml#4’s engine; dev’s time varied up to 2× between these runs, on different GitHub machines. ")
    rows = []
    f = lambda v: "—" if v is None else (f"{v:,.0f} ms" if v >= 10 else f"{v:.1f} ms")
    for shape in ("small", "large"):
        b, a = medians(RUNB, shape), medians(runf, shape)
        for d in sorted(set(b) | set(a)):
            db = b.get(d, {}).get("dev"); da = a.get(d, {}).get("dev"); tr = a.get(d, {}).get("trie", {}).get(0)
            re_ = a.get(d, {}).get("re"); su = setup.get((shape, d))
            ratio = (f"{da / tr:.1f}×" if da / tr < 10 else f"{da / tr:,.0f}×") if da and tr else "—"
            rows.append([shape, f"{d:,}", f(db), f(da), f(su), f"<b>{f(tr)}</b>" if tr else "—", str(re_) if re_ else "—", ratio])
    return table(["shape", "definitions", "dev before the fix: whole = edit", "dev with the fix: whole = edit", "Adapton: whole (first run)", "Adapton: edit", "definitions re-analyzed, most (DCG thunks re-run)", "edit: dev with the fix ÷ Adapton"], rows,
                 f"An edit’s statics, by program size. <b>whole</b>: analyzing the whole program; <b>edit</b>: bringing the statics up to date after one edit. Dev has no incremental mode: after an edit it analyzes the whole program again, so for dev the two are one number. Adapton’s first run builds its graph over the whole program; after that, an edit costs only what it reaches. "
                 + runs + "Medians of six edits: <code>a<sub>k</sub></code>’s literal replaced by one of the same type or by a float, at the start, middle and end; these programs’ type changes stop at their one user (section 1). "
                 "Definitions re-analyzed: the most whose statics ran again after one edit, each a DCG thunk (<code>check-x</code>) re-run; the least possible is 1 when a type is kept and 2 when it changes. At 5,000 large definitions, node ran out of memory in dev’s pass. JavaScript build, statics only.", n)

def tab_chain(n):
    # the cascading chain in Hazel: dev, Adapton's cascading edit (a Float at a_0) and its other edits
    import statistics as stx
    if not CHAIN: return ""
    rows = []
    f = lambda v: "—" if v is None else (f"{v:,.0f} ms" if v >= 10 else f"{v:.1f} ms")
    for d in sorted({k[1] for k in CHAIN["dev"]}):
        dev = stx.median(v[1] for k, v in CHAIN["dev"].items() if k[1] == d)
        cas = [v for k, v in CHAIN["trie"].items() if k[1] == d and k[4] == 0 and k[2] == "new type" and k[3] == 0]
        oth = [v[1] for k, v in CHAIN["trie"].items() if k[1] == d and k[4] == 0 and not (k[2] == "new type" and k[3] == 0)]
        if not cas: continue
        re_, ms, _ = cas[0]
        rows.append([f"{d:,}", f(dev), f(SETUP_CHAIN.get(d)), f"<b>{f(ms)}</b>", f"{re_:,}", f"{dev / ms:.1f}×", f(stx.median(oth))])
    return table(["definitions", "dev before the fix: whole = edit", "Adapton: whole (first run)", "Adapton: edit, the cascade", "definitions re-analyzed (DCG thunks re-run)", "edit: dev ÷ Adapton", "Adapton: edit, the other five (median)"], rows,
                 f"A type change that cascades, in Hazel: the chain, where each <code>b<sub>i</sub></code> has its predecessor’s type, so a Float at <code>a<sub>0</sub></code> changes every <code>b</code>’s type (CI run {CHAIN_RUN}; dev here is before the fix). Below 1×, Adapton is slower than dev.", n)

def tab_standard(n):
    U = "https://github.com/Adapton/"
    L = lambda repo, path, text=None: f'<a href="{U}{repo}/blob/main/{path}"><code>{text or path}</code></a>'
    return table(["", "Fumola", "adapton-rs", "adapton-ml", "adapton-lean"], [
        ["projected gets", "<code>getAt</code> (" + L("fumola", "fumola/system/adapton.fumola", "adapton.fumola") + ")", L("adapton-rs", "src/proj.rs"), L("adapton-ml", "src/proj.ml"), "in the calculus and its derivation rules"],
        ["the hash trie", L("fumola", "fumola/collections/hashTrie.fumola", "hashTrie.fumola"), L("adapton-rs", "src/hash_trie.rs"), L("adapton-ml", "src/hash_trie.ml"), L("adapton-lean", "AdaptonLean/Lib/HashTrie.lean", "Lib/HashTrie.lean")],
        ["the loop", L("fumola", "fumola/collections/loop.fumola", "loop.fumola"), L("adapton-rs", "src/loops.rs"), L("adapton-ml", "src/loop.ml"), L("adapton-lean", "AdaptonLean/Lib/Loop.lean", "Lib/Loop.lean")],
        ["what it is", "a language whose execution model is Adapton’s, in Rust", "a Rust library (0.2.0 on crates.io)", "an OCaml library, which Hazel’s experiment vendors", "Adapton’s semantics in Lean 4, with a runnable core calculus"],
        ["pinned at", "93a4900345", "c36329b2a9", "6193b85a7b", "de3baf4c8d"],
    ], "The standard’s three pieces in each implementation (Adapton/adapton-consensus <code>versions.json</code>, standard version 2). Each runs <code>typecheck</code> and the merge sort and writes the same history.", n)

def tab_compare(n):
    return table(["", "the draft paper ideas (dev’s reuse pass)", "the Adapton standard"], [
        ["what changes", "the program, by any edit", "the program’s inputs: puts and pokes to named cells, the program fixed"],
        ["identity", "the editor’s ids for the syntax (tylr’s tiles; a diff when an agent rewrites a definition)", "names the program chooses (symbols, spaces)"],
        ["how a change travels", "forward, in one pass from the root: dirty flags ride along with variables’ provenance", "backward from the changed cell (signal), then a demand-driven repair down the recorded edges"],
        ["values compared?", "no: re-use is decided by provenance, so closures are never compared", "yes, at every recorded edge; a thunk, closure and all, is matched by the name its allocation is keyed by"],
        ["an unchanged result", "stays dirty downstream", "stops the repair"],
        ["demand", "eager: the whole program, skipping the clean parts", "lazy: only what is forced"],
        ["inside functions", "dev: nothing cached (the call stack must be empty); the draft: the cache keyed by call stack, to depth 4", "the main point: named thunks inside recursion"],
        ["space", "the cache rebuilt each run, so bounded by the program", "the graph persists between runs"],
        ["what is checked", "the value and the probes equal a from-scratch run’s", "the history equals the standard’s, item for item, across four members"],
    ], "Two incremental designs, side by side.", n)

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 098 · Hazel, incremental computation · 2026-12-13, revised {updated} MST · <span class="wip">work in progress</span> · ^ticket(1068), after <a href="../096/">report 096</a> and <a href="../097/">report 097</a></p>
<h1>{TITLE}</h1>
<p class="subtitle">Matthew, 2026-12-13: what could adapton-ml do inside Hazel’s type checking, and how does that compare with Hazel’s own incremental work?</p>
<p class="main-idea"><b>The main idea.</b> Hazel type checks the whole program again after every edit. On long chains of top-level definitions that was quadratic, from one list length counted at every <code>let</code>; the fix (#3265) makes it about linear, though Hazel’s real programs see no change. Either way, an edit pays for every definition. With Adapton, each definition’s check is a thunk named by its tile’s id, the context is a hash trie of cells, and the definitions are a level tree: an edit then re-checks only the definitions its type change reaches, in under 1 ms when that is one or two. These three pieces are now part of the Adapton standard: four implementations agree on them, event for event.</p>
<ul class="findings">
<li><b>Today</b>: the statics were quadratic in top-level definitions; the fix makes them about linear, and leaves real programs as they were (<a href="#today">1</a>).</li>
<li><b>Still per edit</b>: MakeTerm, at 2–4× the statics, also grows faster than the program (<a href="#today">1</a>).</li>
<li><b>The design</b>: a thunk per definition, a hash trie of cells read by projected gets, a level tree over the definitions (<a href="#design">2</a>).</li>
<li><b>Measured</b>: a type change that stops at its user re-checks 2 definitions in 0.4–1.1 ms, against the fixed dev’s 2.8 ms to 2.4 s; one that cascades costs more than from scratch (<a href="#results">3</a>).</li>
<li><b>Where it pays</b>: where checking a definition costs more than its bookkeeping, unlike a toy checker (<a href="#where">4</a>).</li>
<li><b>Related work</b>: Porter et al.’s incremental typing is precise at every expression; the draft paper ideas re-use evaluation by id (<a href="#related">6</a>).</li>
<li><b>The standard</b>: the toy checker and its three pieces became Adapton standard version 2 on 12-14, adopted by all four implementations; version 3, on 12-15, adds timed spans and the engine’s counts within them (<a href="#standard">7</a>).</li>
</ul>
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#today">What an edit costs in Hazel today</a></li>
<li>2. <a href="#design">Incremental statics with Adapton</a></li>
<li>3. <a href="#results">Results</a></li>
<li>4. <a href="#where">Where Adapton pays: a toy checker</a></li>
<li>5. <a href="#engine">The engine’s own cost</a></li>
<li>6. <a href="#related">Related work on Hazel</a></li>
<li>7. <a href="#standard">The Adapton standard, versions 2 and 3</a></li>
<li>8. <a href="#next">What next</a></li>
<li>9. <a href="#method">How this was measured</a></li>
<li>Appendices: <a href="#app-list">A. The first experiment</a> · <a href="#app-eval">B. Dev’s incremental evaluator</a> · <a href="#names">C. The editor’s ids</a> · <a href="#app-data">D. Per-edit data</a> · <a href="#app-before-4">E. Table 2 and Figure 3 before adapton-ml#4</a></li>
</ol>

<h2 id="today">1. What an edit costs in Hazel today</h2>
<p><b>After every edit, Hazel builds the program’s term again (MakeTerm) and analyzes all of it again (the statics). On programs of top-level definitions, both grew faster than the program; one fix made the statics close to linear, and MakeTerm is next.</b> The programs here are synthetic, written by the experiment (<code>program_text</code> in hazelgrove/hazel #3248’s test): <i>n</i> pairs of definitions, <code>let a<sub>i</sub> = i in let b<sub>i</sub> = a<sub>i</sub> + b<sub>i−1</sub> in …</code>, ending in the last <code>b</code>, 100 to 5,000 definitions. In <b>large</b> ones, each <code>b<sub>i</sub></code> is six conditional terms over <code>a<sub>i</sub></code> and <code>b<sub>i−1</sub></code>, about 60 nodes. Every <code>b</code> uses the one before it, so the definitions depend on each other in one chain from the first to the last. The edits replace one literal, <code>a<sub>k</sub></code>’s: with <code>k + 1000</code> (its type kept), or with <code>1.5</code> (now a Float), at the start, middle or end. A Float at <code>a<sub>k</sub></code> gives <code>b<sub>k</sub> = a<sub>k</sub> + b<sub>k−1</sub></code> an error, but Hazel marks the error and <code>b<sub>k</sub></code> stays an Int, so no type after it changes: these edits’ type changes stop at their one user. Section 3 also measures one that does not stop. Dev’s evaluator re-uses work across edits (appendix B), but nothing re-uses the statics.</p>
<p><b>The statics were quadratic.</b> Dev’s <code>Statics.mk</code> took 4.5 ms at 100 small definitions and 1.14 s at 5,000: 45 µs a definition, then 228 µs. A CPU profile at 2,000 definitions put 35% of the analysis in <code>Ctx.added_bindings</code>. To take a pattern’s variables out of the co-context, <code>CoCtx.mk</code> asks which bindings the pattern added, and <code>added_bindings</code> answered by taking the length of the whole context before and after, builtins included, at every <code>let</code>.</p>
<p><b>The fix</b> walks the new context until it reaches the old one’s list, which <code>extend</code> shares, in time proportional to what the pattern added (hazelgrove/hazel #3265). #2469 (modular editors, open) does the same with stored sizes, among other changes to the context. With the fix, the statics at 5,000 small definitions take 282 ms, 4.0× faster, and about 56 µs a definition at every size (Table 2). Large definitions gain less, and still grow, so a cost of their own remains. The next profile’s largest item is storing each node’s record in the map by id (39%).</p>
<p><b>On Hazel’s real programs, the fix changes nothing measurable.</b> On Gnome World’s and Gnome Dig’s slides (165 and 124 KB, 38,477 and 29,015 nodes) and the mega corpus (4,204 to 26,415 nodes), dev’s two lengths, the fix’s walk and #2469’s stored sizes are within 0.9–1.2× of each other, inside the runs’ own spread: Gnome World’s statics take 1.1–1.2 s each way (CI run 49333619679, alternated in one job, on #3202’s branch, which already has #2469’s other context changes). These programs do not hold thousands of top-level bindings in one scope; their statics time is spent elsewhere, about 30 µs a node.</p>
{tab_parse(nt()) if HAS_PARSE else ""}
<p><b>MakeTerm costs 2–4× the statics, and it too grows faster than the program</b> (Table 1: 4.7 s at 5,000 small definitions). Its profile points at two list operations: <code>List.nth</code> by position inside a loop over a segment (39% of MakeTerm proper), and repeated list appends in the canonical completion. Once the statics are incremental, MakeTerm is most of what an edit pays. The editor’s linear parser, FastParse, runs only when text comes in, not per edit.</p>

<h2 id="design">2. Incremental statics with Adapton</h2>
<p><b>Three pieces make an edit’s statics cost what the edit touches: a thunk per definition, a context whose lookups depend on their own paths, and a loop over the definitions that an edit repairs along one path.</b> All three are in adapton-ml (Adapton/adapton-ml #3, merged), which is OCaml, as Hazel is, and, as the Adapton standard’s version 2, in the other three implementations too (section 7). They run around Hazel’s statics, which are unchanged: each definition is analyzed by <code>Statics.uexp_to_info_map</code>.</p>
{fig_statics()}
<ul>
<li><b>A thunk per definition</b>, named by its tile’s id. The editor keeps a tile’s id as the tile is edited (appendix C), so the id names a place in the program, which is what an Adapton name is. If an edit leaves a definition’s type unchanged, what it gives the next definition is equal, and Adapton’s early cutoff stops the repair there.</li>
<li><b>The context is a hash trie of cells</b>, William Pugh and Tim Teitelbaum’s structure (“Incremental computation via function caching”, POPL 1989, doi:<a href="https://doi.org/10.1145/75277.75305">10.1145/75277.75305</a>, §6), as the Motoko base library’s Trie adapts it (<a href="https://github.com/dfinity/motoko-base/blob/master/src/Trie.mo">Trie.mo</a>). A key’s path is the low bits of its hash. Each version of the context is a persistent trie whose nodes are cells, named by the version and the path; adding a binding puts new cells along one path and shares the rest. Lookups are <b>projected gets</b>: from a branch, only the child taken; from the leaf, only the value under the key. So a definition depends on the paths of the names it uses and nothing else, and a changed binding signals only those lookups. Three choices keep small edits small: the empty trie is built whole, to a depth chosen from the program’s size, with hysteresis; no operation shortens a path; and every node stores its subtree’s size, read in one projected get. Cells are read only by gets, never by peeking.</li>
<li><b>The definitions are a level tree.</b> adapton-ml’s <code>Loop</code> expands a loop into a level tree of thunks over its steps (Figure 2), shaped by each step’s symbol (here, the definition’s id). Each step reads the context before it from a cell and puts its own into a cell named by its symbol (destination passing), returning nothing, so a later step depends only on that cell, which signals only when its contents change. After an edit, forcing the root repairs the edited step’s path, O(log <i>n</i>) thunks, and nothing else. With a level <i>K</i>, steps are grouped into chunks of about 2<sup><i>K</i></sup>.</li>
</ul>
{fig_loop()}

<h2 id="results">3. Results</h2>
<p><b>An edit re-checks at most 2 definitions at every size (the least possible: 1 when a type is kept, 2 when it changes), in 0.4–1.1 ms, while dev, even with the fix, takes time in proportion to the program: Adapton is 2.7× faster at 100 small definitions, about 1,000× at 5,000, and about 2,700× at 2,000 large ones.</b> Each figure is the median of six edits (<code>a<sub>k</sub></code>’s literal replaced by one of the same type, or by a float, at the start, middle and end of the program), then the median across three runs. Adapton’s edits are faster than when this report first appeared (0.5–1.6 ms; appendix E), since adapton-ml’s engine took up Jane Street Incremental’s ideas (Adapton/adapton-ml#4). Most of the ratios’ rise is dev’s, though: dev’s own time moved up to 2× from one GitHub runner to the next (545 to 1,182 ms at 5,000 small definitions, against 282 ms on the run behind the first Table 2), while Adapton’s moved little, so the large ratios are loose.</p>
<p><b>The results are checked node by node.</b> After every edit, up to 2,000 definitions, each definition’s analysis on the Adapton side is compared with the whole edited program’s, from scratch: the same nodes, the same types (an expression’s synthesized and expected types, a pattern’s type) and the same error status. Each analysis is read back by forcing its thunk with the current arguments, so one left stale by the repair would run again and be counted. Over 72 edits (CI runs {VER_RUN} and {CHAIN_RUN}), about 1.07 million node comparisons in all (6,000 per edit at 2,000 small definitions, 86,000 at 2,000 large ones), there were no differences and no stale analyses. Three more runs with adapton-ml#4’s engine ({', '.join(CHECK_RUNS)}), 144 edits, found none either; the timing runs leave the check out, since its whole-program analyses slow every later size’s dev. On 2026-12-15 the vendored adapton-ml moved on to its main (8512905135: the speed review and the fix for a live heap that grew with every edit, Adapton/adapton-ml#6 and Adapton/adapton-ml#7). A checked run on it (49702527048) found no differences over 48 more edits, 966,000 node comparisons, and its times and a timing run’s (49702528795) fall within the spread of the runs behind Table 2: edits of 0.4 to 1.2 ms at every size but one (1.8 ms at 1,000 large definitions in the timing run, 0.9 ms in the checked one). So Table 2 stands as measured.</p>
<p><b>Adapton’s first run now costs about as much as dev’s whole program.</b> Building the graph over every definition took 0.96 s at 5,000 small definitions (1.6 s before adapton-ml#4), against 0.72 s for dev with the fix on the same runners, and 1.1 s at 2,000 large ones, against dev’s 2.4 s: the price paid once, on opening a program, for each later edit’s fraction of a millisecond.</p>
{tab_summary(nt()) if RUNN else ""}
{fig_cross() if RUNN else ""}
{tab_cross(nt()) if RUNN else ""}
<p><b>Where the first run pays for itself depends on the program’s size, not the edit: after 13 edits at 100 small definitions, after 1 or 2 from 400 on, and from the start with large definitions, whose first run already costs less than dev’s whole analysis</b> (Figure 3c, Table 3). <b>And a repair’s work grows more slowly than the program: at <i>K</i> = 0, adapton-ml does 62 counted operations in one repair at 100 small definitions and 92 at 5,000, 61 and 69 from 100 to 2,000 large ones, under even an O(log n) guide</b> (Figure 3d): the 2 misses are the edited definition and its user, and the puts and gets are mostly the trie’s path for the changed binding. At <i>K</i> = 2 and 4, a repair re-runs a whole chunk, and the counts grow with the chunk (Table 3’s rows at 400 to 2,000 small definitions). The counts come from CI run {COUNT_RUN}, the same experiment logging the engine’s counters; they do not vary between runs.</p>
<p><b>A type change that cascades re-checks every definition it reaches, and then costs about as much as dev or more.</b> In a chain where each <code>b<sub>i</sub></code> has its predecessor’s type (<code>b<sub>i</sub> = if a<sub>i</sub> &gt; 0 then b<sub>i−1</sub> else b<sub>i−1</sub></code>), a Float at <code>a<sub>0</sub></code> changes every <code>b</code>’s type. Adapton re-checks exactly those, 2,501 at 5,000 definitions, the least possible, and takes 1.1–4.4× dev’s time before the fix (Table 4; 1.1× at 5,000 definitions); other edits in the same chain still take about 1 ms. In section 4’s toy checker, whose checks are far cheaper, the same cascade is 250–1,000× slower than checking from scratch: the engine’s work is linear in what it re-checks (per definition, about 2.4 re-evaluations, 38 gets and 19 puts, mostly the new trie version’s path), but each operation costs microseconds.</p>
{tab_chain(nt()) if CHAIN else ""}
<p><b>Chunking does not pay here.</b> With <i>K</i> = 2 or 4, the re-analyses are the same, but the time is up to several times higher: re-running a chunk costs more than the thunks it saves. Adapton’s own time per edit, under 1 ms in the JavaScript build, is bookkeeping: replacing the edited step, walking one path of the level tree, comparing what the edit reached.</p>

<h2 id="where">4. Where Adapton pays: a toy checker</h2>
<p><b>Adapton pays where checking a definition costs more than its bookkeeping. A toy checker, a thousand times cheaper a definition than Hazel’s statics, needs it only for large definitions or thousands of small ones.</b> The toy has integers, floats, variables, arithmetic, a comparison and <code>if</code>, the same programs and edits, and the same three pieces around it (it is the standard’s <code>typecheck</code> experiment, section 7). Its checker is one recursive pass with an association list as the context.</p>
{fig_toy() if TOY else ""}
<p><b>The crossover.</b> With large definitions, the repair wins from about 150–200 of them, 18× faster at 5,000. With one-line definitions, checking from scratch wins until a few thousand: each costs about 0.03 µs natively, and no repair costs less than about 30 µs, whatever the change. Tuning the loop’s <i>K</i> and the trie’s depth separately moves that floor by at most 2× (Table 4).</p>
{tab_depth(nt()) if TOYD else ""}
<p><b>Hazel’s statics are not the toy’s.</b> With the fix, a definition still costs 26–56 µs to check from scratch, hundreds of times the toy’s even with both in JavaScript (Table 6): Hazel records a type, mode, status, context and co-context for every node, and the toy only each definition’s type. Compiling to JavaScript makes the toy 3.5–5× slower, which is a small part of the gap. As long as Hazel’s analysis costs this much a definition, Adapton’s 1 ms an edit wins from a few dozen definitions on; if the analysis became as cheap as the toy’s, it would win only near thousands.</p>
{tab_perdef(nt()) if TOY else ""}

<h2 id="engine">5. The engine’s own cost</h2>
<p><b>Adapton’s bookkeeping is the engine’s graph, and keeping it in mutable hash tables instead of persistent maps made repairs about 1.5× faster natively and 1.6–1.8× in JavaScript.</b> The graph is four tables: nodes by symbol, edges by number, each node’s readers, and the top level’s newest edge by name. The data the engine stores, the trie’s versions among it, stays persistent. Semantics are unchanged: adapton-ml’s tests pass in both modes, and the standard’s experiments agree. A repair is many small lookups and updates to the graph, each a log-time walk and a rebuilt path in a persistent map, and one hash and write in a table; a first run is mostly the program itself.</p>
{tab_engine(nt())}
<p><b>Since then, adapton-ml’s engine has gone further, and Table 2’s edits are the result.</b> Adapton/adapton-ml#4 (2026-12-14) took up Jane Street Incremental’s ideas: the graph by pointer, a slot per name holding its node and readers, found once in an open-addressing table; the engine’s state mutated in place; a re-run thunk’s old edges reused; no edges recorded at the top level; a hash that allocates nothing. No history changed. On the toy checker’s large programs at 5,000 definitions, a first run went from 356 to 165 ms, a repair from 117 to 38 µs and the peak heap from 100 to 73 MB, natively; in Hazel’s JavaScript build, an edit’s statics went from 0.5–1.6 ms to 0.4–1.1 ms (Table 2, against appendix E). adapton-rs has since taken the same steps (Adapton/adapton-rs#6).</p>

<h2 id="related">6. Related work on Hazel</h2>
<p><b>Hazel’s team has incremental designs for type checking and for evaluation; each is precise where this design is coarse, and this design is generic where they are specific.</b></p>
<p><b>Incremental bidirectional typing via order maintenance</b> (Thomas J. Porter, Marisa Kirisame, Ivan Wei, Pavel Panchekha and Cyrus Omar, <a href="https://arxiv.org/abs/2504.08946">arXiv:2504.08946</a>, 2025) makes type checking incremental at every expression. A calculus of local update steps, proved equal to re-analysis from scratch in Agda, carries a change through the marked program. Its implementation, Malcom, keeps the program as a mutable tree ordered by order-maintenance timestamps, points each variable at its binder (binders keep their variables in splay trees), and processes dirty types from a priority queue in program order; it skips a type whose new value equals the old, as Adapton’s early cutoff does. The authors report, from their own benchmark (their section 7, Figure 7: 100 nested merge sorts built up, then 500 random edits, each reverted, timed in cycles), that it is 276× faster than from scratch in total; we have not run Malcom, and quote their result. It is planned for a future Hazel.</p>
{tab_related(nt())}
<p><b>The two reach the same counts by different means.</b> Malcom’s binder pointers and this design’s trie both make a type change reach exactly the uses of that name; Malcom’s timestamps and this design’s level tree both avoid walking the unchanged program. Malcom is precise at every expression and binder, and proved; this design works at top-level definitions, re-checks a changed definition whole, and leaves Hazel’s statics as they are. The two could combine: per-definition thunks around Malcom’s analysis of each definition.</p>
<p><b>The draft paper ideas</b> (the team’s recent submission on incremental evaluation, discussed to compare against) re-use evaluation across arbitrary edits, keyed by the editor’s ids, deciding re-use by provenance and dirty flags instead of comparing values. Calculi add call-stack keys (re-use inside calls), print traces, pattern matching, and re-use of a pattern’s unchanged parts, each proved in Lean to agree with a reference evaluator after any sequence of edits. Its core is dev’s runtime (appendix B). Its related work makes two separate points: that Adapton re-uses work only across changes to inputs the programmer marks, and that function caching, which compares a call’s inputs by value, is defeated by closures, which cannot be compared in general. The second is not about Adapton. Adapton keys the allocation of each thunk by a name, so a re-run that allocates under the same name gets the same node, closure and all, and matching never compares a closure’s code: every version of Adapton matches higher-order memo entries this way. The first does not hold here either: the language implementation names the inputs, the editor’s tiles by their ids, and the programmer marks nothing. <b>Chordata</b> (Kirisame et al., 2026), as the draft describes it, learns re-usable patterns of reductions on abstract-machine states, and runs on a separate Hazel variant.</p>

<h2 id="standard">7. The Adapton standard, versions 2 and 3</h2>
<p><b>The design’s three pieces are now standard behavior for every Adapton implementation, and the toy checker is the experiment that holds them to it.</b> The Adapton standard (<a href="../097/">report 097</a>) is a history, every event, node version and edge in order, that the four implementations reproduce item for item. On 12-14 it became version 2 (Adapton/adapton-consensus, HISTORY entry 7): to the merge sort it adds <code>typecheck</code>, section 4’s toy, whose standard history has 2,439 events, 290 node versions and 1,582 edges, and whose outputs, each definition’s type and errors after every repair, must equal the statics from scratch.</p>
<p><b>What it holds each implementation to.</b> Projected gets and forces: an edge records its projection, re-applies it when signaling, and compares it on repair. The hash trie: cells named by version and path, each node’s size kept, built whole to a fixed depth, read only by projected gets. The loop: a level tree of thunks over the steps, destination passing, chunks at whole level K. These are section 2’s three choices, so the design Hazel would vendor is no longer one library’s: it is what four implementations agree on.</p>
{tab_standard(nt())}
<p><b>On 12-15 the standard became version 3 (Adapton/adapton-consensus #9, HISTORY entry 10), with <code>typecheck</code> unchanged.</b> It adds the list-tree experiments (the merge sort’s treeFromList preparation step) and two more parts read from the same history: where each timed span begins and ends, and the engine’s counts within each span (puts, gets, forces, misses, re-evaluations, reuses). Those counters are the ones Table 3 and Figure 3d report for Hazel’s statics.</p>
<p><b>How it was adopted.</b> As the standard’s workflow says, a new semantics is proposed by one member and adopted only when all four reproduce it: adapton-ml’s history was proposed (Adapton/adapton-consensus #2), adapton-rs (Adapton/adapton-rs #4, published as 0.2.0), Fumola (Adapton/fumola #164) and adapton-lean (Adapton/adapton-lean #1) reproduced it, edge statuses included, and the five pull requests merged together, each implementation then pinned at its main. adapton-consensus’s CI builds the four at their pins and compares their histories on every change.</p>

<p><b>Version 3, adopted 12-15 (HISTORY entry 10).</b> It adds the list-tree experiments (a list becomes a chunked level tree by a DCG, edited as a list or as a tree, the merge sort’s preparation step) and two more parts to what the four implementations must agree on: where each timed span begins and ends in the history, and the engine’s counts within each span (puts, gets, forces, misses, re-evaluations, reuses). So the times each implementation reports are for the same spans, and its counts are the same counts; adapton-lean defines both from its derivation tree. The merge sort on the list tree is proposed next.</p>

<h2 id="next">8. What next</h2>
<ol>
<li>Land #3265 (or #2469’s context changes on their own). Then MakeTerm: <a href="../099/">report 099</a> found that its appends alone gain little on real programs, so the remedy is per-item work (Andrew’s #2935–#2941), measured on Gnome World and the mega corpus as well as the synthetic programs.</li>
<li>Take the trie into the editor: keys by binder ids, the builtins in it, driven by the tile ids an edit changes, definitions inside functions and modules, Hazel’s own programs.</li>
<li>Propose to the standard, in a later version: destination passing as a thunk form of its own, a thunk given its destination’s symbol, ending in a put to it, so its readers are signaled only when its result changes.</li>
<li>A standard notation for records and arrays as values, now that projected gets are in the standard, so each implementation’s history shows them alike.</li>
<li>Try Adapton inside calls for evaluation, where dev’s evaluator caches nothing.</li>
</ol>

<h2 id="method">9. How this was measured</h2>
<p>Hazel’s statics: hazelgrove/hazel #3248, vendoring adapton-ml (#3), in its own workflow on GitHub’s runners, the JavaScript build, <code>performance.now()</code>: CI run {TR_RUN} (dev as it is), run {FIX_RUN} (with #3265’s fix), run {PARSE_RUN} (parsing and MakeTerm), and CPU profiles by <code>node --cpu-prof</code>. Each program is built once, a definition at a time; edits change the term directly, so no timer includes parsing. The engine comparison and the toy ran on this laptop (an Intel Core i7-1370P, one core, under <code>nice</code>), natively and with js_of_ocaml. What dev runs is read from hazelgrove/hazel at <code>{DEV}</code>. The figures of graphs are made up to illustrate. The draft paper ideas are the team’s recent submission (an OOPSLA 2027 draft), discussed to compare against; its text and figures are not copied.</p>

<h2 id="appendices">Appendices</h2>
<h3 id="app-list">A. The first experiment: the context as an association list</h3>
<p><b>With Hazel’s own context, an association list passed whole to each definition’s thunk, an edit that keeps a type re-checked one definition, 3–4× faster than dev; an edit that changes a type re-checked every definition after it, up to 2.6× slower than dev.</b> Every later definition takes the whole context as its argument, so a type change changes all of their arguments, used or not. That is what the trie removes.</p>
{tab_stat(nt())}
<h3 id="app-eval">B. Dev’s incremental evaluator</h3>
<p><b>Dev re-uses evaluation from one run to the next, keyed by expression id, when the expression and the provenance of its free variables are unchanged; it caches nothing inside a function call, and its statics start over.</b> Provenance says where each variable’s value came from and whether that source was re-used, so dev never compares values. Its core is the draft paper ideas’; the draft’s call-stack keys and pattern-part re-use are not in dev at <code>{DEV}</code>.</p>
{tab_dev(nt())}
{fig_axes()}
{tab_compare(nt())}
<h3 id="names">C. The editor’s ids</h3>
<p><b>An edited node keeps its id; no edit re-assigns an unchanged tile’s id, and an edited token keeps its own 98% of the time.</b> A property test (hazelgrove/hazel, branch <code>id-persistence-test</code>, CI run {ID_RUN}) drove 8,000 seeded random actions through the editor on five programs: 35,306 tiles came through an edit unchanged, and no edit minted more new ids than it made new tiles. Of 1,319 edits that changed one token’s text, the token kept its id in 1,288. A program opened from text gets new ids everywhere; a saved document keeps them.</p>
{tab_ids(nt())}
<h3 id="app-data">D. Per-edit data</h3>
<p>Each edit of section 3’s run before the fix, with the association list where it ran (up to 400 definitions).</p>
{tab_trie(nt())}
{tab_trie(nt(), "large") if HAS_LARGE else ""}
<h3 id="app-before-4">E. Table 2 and Figure 3 as first published, before adapton-ml#4</h3>
<p><b>Moved here on 2026-12-15, when adapton-ml’s engine changed under them.</b> Adapton/adapton-ml#4 brought Jane Street Incremental’s ideas into adapton-ml’s engine: the graph by pointer (a slot per name in an open-addressing table, in place of hash tables of nodes, edges and readers), mutable engine state, edges reused when a thunk re-runs, no edges recorded at the top level, and a hash that allocates nothing. It changes no history: the standard’s experiments agree item for item before and after. Section 3’s Table 2 and Figure 3 are now made from the same experiment with adapton-ml at its main after that change (bad5330), the medians of three runs; these are the first published ones, from one run each: dev with the fix and Adapton’s edits from run {FIX_RUN}, Adapton’s first runs from run {VER_RUN}, adapton-ml as #3 left it.</p>
{tab_summary(nt(), RUNF, SETUP, f"Dev before the fix: CI run {TR_RUN}; dev with it and Adapton’s edits: run {FIX_RUN} (one runner); Adapton’s first runs: run {VER_RUN}; adapton-ml as Adapton/adapton-ml#3 left it, before #4. ") if RUNF else ""}
{fig_cross(RUNF, f"run {FIX_RUN}, adapton-ml before Adapton/adapton-ml#4", SETUPK_OLD) if RUNF else ""}
{tab_cross(nt(), RUNF, SETUPK_OLD, {}, f"Dev and Adapton’s repairs: run {FIX_RUN}; Adapton’s first runs: run {VER_RUN}; adapton-ml before Adapton/adapton-ml#4. ") if RUNF else ""}
</main></body>'''

G92 = open(os.path.join(ROOT, "092", "gen092.py")).read()
BUBBLE = open(os.path.join(ROOT, "091", "gen091.py")).read()
BUBBLE = BUBBLE[BUBBLE.index('BUBBLE = """') + 12: BUBBLE.index('</script>"""') + 9]
BUBBLE = BUBBLE.replace("""b.hidden = false; var x""", """if (d.n) { var nl = document.createElement("div"); nl.className = "note"; nl.textContent = d.n; b.appendChild(nl); }
      b.hidden = false; var x""")
EXTRA = G92[G92.index('EXTRA = """') + 11: G92.index('"""', G92.index('EXTRA = """') + 11)]
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
MORE = """
.xgrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 0.6rem 1rem; }
.xpanel .xt { font-size: 0.9rem; color: var(--muted); }
.xpanel .xt b { color: var(--ink); font-weight: 600; }
.xsub { margin: 1rem 0 0.3rem; color: var(--muted); }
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
