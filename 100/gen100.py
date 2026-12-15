#!/usr/bin/env python3
"""^report(100): the modular editors' incremental statics (hazelgrove/hazel#2469, as #2939's per-item branch) beside
adapton-ml over the same type checking code. Matthew, 2026-12-15: "Cyrus mentioned that Andrew's modular editors PR has
some incremental type checking features --- can we do another comparison against that PR, with and without Adapton
acting as a replacement for that mechanism. Also, please do a WIP report about that comparison, with code listings of
the modular editors' incremental logic, and that of adapton-ml over the same type checking code."

Reads data/run-RUN.log (hazelgrove/hazel's statics-experiment.yml on branch statics-defstatics-adapton) and
data/listings.json (the excerpts, from git at the commits named in them); writes 100/index.html."""
import html, json, math, os, re, statistics as stx, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools")); sys.path.insert(0, os.path.join(ROOT, "096")); sys.path.insert(0, os.path.join(ROOT, "095"))
import ill096
E = lambda s: html.escape(str(s), quote=True)
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M %Z"], capture_output=True, text=True, env={**os.environ, "TZ": "America/Denver"}).stdout.strip()
TITLE = "Two Incremental Type Checkers in One Hazel: the Modular Editors’ Item Cache, and Adapton in Its Place"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json"))).get("100", "")
PER_ITEM = "f209d529f6"          # origin/per-item/5-per-item-statics, #2939 (the engine of #2469, on the single editor)
OURS = json.load(open(os.path.join(HERE, "data", "listings.json")))["branch_commit"] if os.path.exists(os.path.join(HERE, "data", "listings.json")) else "?"
RUNS = [r for r in open(os.path.join(HERE, "data", "RUNS")).read().split()] if os.path.exists(os.path.join(HERE, "data", "RUNS")) else []
LST = json.load(open(os.path.join(HERE, "data", "listings.json"))) if os.path.exists(os.path.join(HERE, "data", "listings.json")) else {"items": {}}
CNAMES = ("puts", "gets", "forces", "misses", "reevals", "reuses")
CN = {"puts": "puts", "gets": "gets", "forces": "forces", "misses": "misses", "reevals": "re-evaluations", "reuses": "reuses"}

# ---------------------------------------------------------------- the log
kv = lambda line: dict(re.findall(r"(\w+)=(\S+)", line))
def load(path):
    R = {"dev": {}, "ds0": {}, "ds": {}, "tr0": {}, "tr": {}, "it0": {}, "it": {}, "machine": "", "errs": []}
    for line in open(path):
        if "STATICS-" not in line: continue
        line = line[line.index("STATICS-"):].strip()
        tag = line.split()[0]; d = kv(line)
        if tag == "STATICS-MACHINE": R["machine"] = line[len(tag):].strip(); continue
        if "ERROR" in tag: R["errs"].append(line); continue
        if "shape" not in d: continue
        sh, n = d["shape"], int(d["defs"])
        cnt = {c: int(d[c]) for c in CNAMES if c in d}
        if tag == "STATICS-DEV": R["dev"].setdefault((sh, n), []).append(float(d["dev_ms"]))
        elif tag == "STATICS-DEFSTATICS-SETUP": R["ds0"].setdefault((sh, n), []).append(float(d["first_run_ms"]))
        elif tag == "STATICS-DEFSTATICS": R["ds"].setdefault((sh, n), []).append((float(d["ds_ms"]), int(d["analyzed"]), int(d["summed"]), d["errors_agree"] == "true"))
        elif tag in ("STATICS-ADAPTON-SETUP", "STATICS-ADAPTON-ITEM-SETUP"):
            R["tr0" if tag == "STATICS-ADAPTON-SETUP" else "it0"].setdefault((sh, n, int(d["kc"])), []).append((float(d["first_run_ms"]), cnt))
        elif tag in ("STATICS-ADAPTON-TRIE", "STATICS-ADAPTON-ITEM"):
            R["tr" if tag == "STATICS-ADAPTON-TRIE" else "it"].setdefault((sh, n, int(d["kc"])), []).append((float(d["trie_ms"]), int(d["reanalyzed"]), cnt))
    return R
LOGS = [os.path.join(HERE, "data", f"run-{r}.log") for r in RUNS if os.path.exists(os.path.join(HERE, "data", f"run-{r}.log"))]
RS = [load(p) for p in LOGS]
HAVE = bool(RS) and any(R["ds"] for R in RS)
def med_across(key, field, pick=lambda v: v):
    # per run, the median over the edits; then the median across runs
    vals = [stx.median([pick(v) for v in R[field][key]]) for R in RS if key in R[field] and R[field][key]]
    return stx.median(vals) if vals else None
def most(key, field, pick):
    vals = [pick(v) for R in RS if key in R[field] for v in R[field][key]]
    return max(vals) if vals else None
def mean_counts(key, field):
    xs = [v[2] if len(v) == 3 else v[1] for R in RS if key in R[field] for v in R[field][key]]
    xs = [x for x in xs if x]
    return {c: stx.mean(x[c] for x in xs) for c in CNAMES} if xs else None
SIZES = sorted({k for R in RS for k in R["dev"]}, key=lambda k: (k[0] != "small", k[1]))

def row(sh, n):
    k0 = (sh, n, 0)
    return dict(dev=med_across((sh, n), "dev"),
                ds0=med_across((sh, n), "ds0"), ds=med_across((sh, n), "ds", lambda v: v[0]), ds_an=most((sh, n), "ds", lambda v: v[1]),
                ds_ok=all(v[3] for R in RS for v in R["ds"].get((sh, n), [])),
                tr0=med_across(k0, "tr0", lambda v: v[0]), tr=med_across(k0, "tr", lambda v: v[0]), tr_an=most(k0, "tr", lambda v: v[1]),
                it0=med_across(k0, "it0", lambda v: v[0]), it=med_across(k0, "it", lambda v: v[0]), it_an=most(k0, "it", lambda v: v[1]),
                it_c=mean_counts(k0, "it"), tr_c=mean_counts(k0, "tr"))

# ---------------------------------------------------------------- helpers
TN, FIG = [0], [0]
def nt(): TN[0] += 1; return TN[0]
def table(head, body, label, n):
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {label}</p><div class="wrap"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"]
    for r in body: t.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return "".join(t) + "</table></div>"
def listing(key, cap):
    it = LST["items"].get(key)
    if not it: return f'<p class="pending">(listing {E(key)} not extracted yet)</p>'
    FIG[0] += 1
    src = f'<a href="https://github.com/hazelgrove/hazel/blob/{it["commit"]}/{it["path"]}#L{it["lo"]}-L{it["hi"]}"><code>{E(it["path"].split("/")[-1])}</code> lines {it["lo"]}–{it["hi"]}</a> at <code>{it["commit"][:10]}</code>'
    return (f'<figure id="figure-{FIG[0]}"><pre class="code" data-lang="{it["lang"]}">{E(it["text"])}</pre>'
            f'<figcaption>Figure {FIG[0]}. {cap} ({src}{", lightly elided" if it.get("elided") else ""}.)</figcaption></figure>')
f_ms = lambda v: "—" if v is None else (f"{v:,.0f} ms" if v >= 10 else f"{v:.1f} ms" if v >= 0.1 else f"{v:.2f} ms")
f_x = lambda v: "—" if v is None else (f"{v:.1f}×" if v < 10 else f"{v:,.0f}×")
def cross(dev, first, edit):
    if None in (dev, first, edit): return None
    if first <= dev: return 0
    return math.ceil((first - dev) / (dev - edit)) if dev > edit else None

# ---------------------------------------------------------------- tables and figures
def tab_results(n):
    body = []
    for sh, d in SIZES:
        r = row(sh, d)
        body.append([sh, f"{d:,}", f_ms(r["dev"]), f_ms(r["ds0"]), f"<b>{f_ms(r['ds'])}</b>", str(r["ds_an"]) if r["ds_an"] is not None else "—",
                     f_ms(r["it0"]), f"<b>{f_ms(r['it'])}</b>", str(r["it_an"]) if r["it_an"] is not None else "—", f_x(r["ds"] / r["it"]) if r["ds"] and r["it"] else "—",
                     f_ms(r["tr0"]), f_ms(r["tr"])])
    return table(["shape", "definitions", "dev: whole = edit", "modular editors (DefStatics): first run", "DefStatics: edit", "DefStatics: items re-analyzed, most",
                  "Adapton around DefStatics’ item analysis: first run", "Adapton-item: edit", "Adapton-item: items re-analyzed, most", "edit: DefStatics ÷ Adapton-item",
                  "Adapton, report 98’s design: first run", "report 98’s design: edit"], body,
                 "An edit’s statics on the modular editors’ branch, four ways, on report 98’s programs and edits. <b>dev</b>: the monolithic <code>Statics.mk</code>, the whole program again. "
                 "<b>DefStatics</b>: the modular editors’ item cache, <code>DefStatics.calc</code> with <code>~prev</code>, its summing pass included. "
                 "<b>Adapton-item</b>: adapton-ml’s level tree of thunks and hash trie of cells (report 98’s design), each thunk running DefStatics’ own item analysis, <code>calc_plain_item</code>: Adapton in place of DefStatics’ bookkeeping, nothing else changed; no summing pass. "
                 "<b>Report 98’s design</b>: the same, each thunk running <code>uexp_to_info_map</code> on the hollowed let, as in report 98. All at <i>K</i> = 0. "
                 f"Medians of six edits, then across {len(RS)} run{'s' if len(RS) != 1 else ''} ({', '.join(RUNS)}); JavaScript build. Re-analyzed: the most over the six edits.", n)

def tab_cross(n):
    body = []
    for sh, d in SIZES:
        r = row(sh, d)
        xd, xi = cross(r["dev"], r["ds0"], r["ds"]), cross(r["dev"], r["it0"], r["it"])
        # DefStatics against Adapton-item: when does the one with the cheaper first run lose its lead, if ever
        c = r["it_c"]
        body.append([sh, f"{d:,}", f_ms(r["dev"]), f_ms(r["ds0"]), f_ms(r["ds"]), f"<b>{xd if xd is not None else 'never'}</b>",
                     f_ms(r["it0"]), f_ms(r["it"]), f"<b>{xi if xi is not None else 'never'}</b>"] + [(f"{c[k]:,.1f}" if c[k] < 100 else f"{c[k]:,.0f}") if c else "—" for k in CNAMES])
    return table(["shape", "definitions", "dev: a whole analysis", "DefStatics: first run", "DefStatics: an edit", "DefStatics ahead of dev after (edits)",
                  "Adapton-item: first run", "Adapton-item: an edit", "Adapton-item ahead of dev after (edits)"] + [CN[k] for k in CNAMES], body,
                 "The crossovers (Figure 8a): the fewest edits after which each incremental checker’s total, its first run and then a repair per edit, is no more than dev’s, a whole analysis to start and again after every edit; 0: its first run already costs less. "
                 "The last six columns are adapton-ml’s counts in one Adapton-item repair, the mean over the six edits. DefStatics has no such counters; its own count is the items it re-analyzed (Table 2). Times as in Table 2.", n)

def fig_cross():
    FIG[0] += 1; num = FIG[0]
    cols = {"dev": "#707070", "ds": "#d98b2b", "it": "#3d7be0", "tr": "#1aa39a"}
    panels = []
    for sh, d in SIZES:
        r = row(sh, d)
        if not (r["dev"] and r["ds0"] and r["it0"]): continue
        xs_ = [x for x in (cross(r["dev"], r["ds0"], r["ds"]), cross(r["dev"], r["it0"], r["it"])) if x is not None]
        span = min(40, max(6, 2 * max(xs_))) if xs_ else 20
        step = max(1, span // 10); xs = list(range(0, span + 1, step))
        ser = [("dev", cols["dev"], None, [(e, (e + 1) * r["dev"]) for e in xs]),
               ("DefStatics", cols["ds"], None, [(e, r["ds0"] + e * r["ds"]) for e in xs]),
               ("Adapton-item", cols["it"], None, [(e, r["it0"] + e * r["it"]) for e in xs])]
        if r["tr0"] and r["tr"]: ser.append(("report 98", cols["tr"], "6 4", [(e, r["tr0"] + e * r["tr"]) for e in xs]))
        svg = ill096.plot("x", f"Total time against edits, {sh}, {d:,} definitions", ser, "edits", "total time", "", xticks=xs[::2] if len(xs) > 6 else xs,
                          xfmt=lambda v: f"{v:,}", W=440, H=290, legend_right=118)
        panels.append(f'<div class="xpanel"><div class="xt"><b>{sh}, {d:,} definitions</b></div>{svg[svg.index("<svg"): svg.index("</svg>") + 6]}</div>')
    stack = []
    ccol = {"puts": "#3d7be0", "gets": "#1aa39a", "forces": "#7b5cd6", "misses": "#d98b2b", "reevals": "#d0457a", "reuses": "#8a8f98"}
    for sh in ("small", "large"):
        ds = [d for s, d in SIZES if s == sh and row(s, d)["it_c"]]
        if len(ds) < 2: continue
        tot, ser = {d: 0.0 for d in ds}, []
        for c in CNAMES:
            pts = []
            for d in ds:
                v = row(sh, d)["it_c"][c]; tot[d] += v; pts.append((d, tot[d], f"{CN[c]}: {v:,.1f} a repair"))
            ser.append((("+ " if c != "puts" else "") + CN[c], ccol[c], None, pts))
        t0 = tot[ds[0]]
        ser.append(("O(log n)", "var(--line)", "3 4", [(d, t0 * math.log2(d) / math.log2(ds[0])) for d in ds]))
        ser.append(("O(n)", "var(--line)", "8 4", [(d, t0 * d / ds[0]) for d in ds]))
        svg = ill096.plot("x", f"Counts per repair against definitions, {sh}", ser, "definitions", "counts in one repair, stacked", "", xlog=True, ylog=True,
                          xticks=ds, xfmt=lambda v: f"{v:,}", W=440, H=320, legend_right=118)
        stack.append(f'<div class="xpanel"><div class="xt"><b>{sh} definitions, Adapton-item, <i>K</i> = 0</b></div>{svg[svg.index("<svg"): svg.index("</svg>") + 6]}</div>')
    if not panels: return ""
    cap = (f"Figure {num}. (a) The crossover, one panel per shape and size: total time against the number of edits, linear scales. Dev’s line rises by a whole analysis per edit; each incremental checker’s starts at its first run and rises by one edit’s repair per edit. "
           "Orange: the modular editors’ DefStatics; blue: Adapton around DefStatics’ item analysis; teal, dashed: report 98’s design. "
           "(b) adapton-ml’s counts in one Adapton-item repair, stacked (each line adds a counter to those below it), against definitions, log scales, at <i>K</i> = 0, the only <i>K</i> measured here; faint guides O(log n) (dotted) and O(n) (dashed) from the smallest size’s total. "
           f"Runs {', '.join(RUNS)}. Hover a point for its numbers.")
    return (f'<div id="figure-{num}"><p class="xsub">(a) The crossover: total time against edits.</p><div class="xgrid">{"".join(panels)}</div>'
            + (f'<p class="xsub">(b) adapton-ml’s counts in one repair, stacked, against definitions.</p><div class="xgrid">{"".join(stack)}</div>' if stack else "")
            + f'<p class="figcap">{cap}</p></div>')

def tab_position(n):
    # DefStatics' edit by where the edit is, at each shape's largest size measured: time, items re-analyzed, items summed
    body = []
    for sh in ("small", "large"):
        ds = [d for s_, d in SIZES if s_ == sh and any((sh, d) in R["ds"] for R in RS)]
        if not ds: continue
        d = ds[-1]; rows_ds = RS[0]["ds"][(sh, d)]; rows_it = RS[0]["it"].get((sh, d, 0), [])
        for i, (ms, an, su, ok) in enumerate(rows_ds):
            where = ("start", "middle", "end")[i // 2]; kind = ("same type", "new type")[i % 2]
            body.append([sh, f"{d:,}", where, kind, f_ms(ms), str(an), f"{su:,}", f_ms(rows_it[i][0]) if i < len(rows_it) else "—"])
    return table(["shape", "definitions", "edit at", "edit", "DefStatics: edit", "items re-analyzed", "items summed", "Adapton-item: edit"], body,
                 f"DefStatics’ edit by where it falls in the chain, at each shape’s largest size, one run ({RUNS[0] if RUNS else ''}; single timings, so a row can carry a collection pause). "
                 "Items summed is DefStatics’ own counter (<code>summed</code>): the summing pass redoes the items from the top of the chain down to the edited one.", n)

def tab_designs(n):
    rows = [
        ["unit of reuse", "one item of the chain of top-level lets (a module’s members, a nested chain)", "one top-level definition: a thunk, named by its let’s tile id"],
        ["identity", "the item’s tile id; matched between the old chain and the new by id, moves detected", "the same tile id, as the thunk’s name"],
        ["is an item the same?", "<code>head_equal</code>: pointer equality, then structural compare of pattern and definition", "the thunk’s argument compared with the last one (the definition, and the trie version it reads)"],
        ["dependency", "by name: each item’s free value and type names (<code>d_free</code>, <code>d_tfree</code>), read after analysis", "by name too: a lookup in the hash trie is a get of that name’s path, recorded as an edge"],
        ["what travels down", "sets of dirty names, grown by an item whose exports changed (<code>export_delta</code>), shrunk by shadowing", "a put of a changed binding signals the edges that read it"],
        ["early cutoff", "an item whose exports compare equal adds no dirty names", "a put of an equal value is matched and signals nothing"],
        ["clean item downstream of a change", "kept without analysis; its context going out rebuilt from its exports (<code>prepend_entries</code>)", "not re-run: none of its edges was signalled"],
        ["order of work", "a walk of the whole chain, every edit, item by item", "the level tree over the definitions: a repair walks the changed paths, O(log n) thunks a change"],
        ["also done", "a bottom-up summing pass (root infos, co-contexts, unused warnings, the grafted elaboration), from the lowest changed item", "none here: each definition’s info is its own"],
        ["where the state lives", "the previous result, passed in (<code>~prev</code>); a cache of 8 results by root", "the engine’s graph: nodes, edges, cells"],
        ["checked", "parity tests against monolithic statics and a cold run (<code>DefStaticsCheck</code>)", "report 98’s node-by-node check against the whole program; the engine against the Adapton standard"],
    ]
    return table(["", "modular editors: DefStatics (#2469, #2939)", "adapton-ml (report 98’s design)"], rows, "The two mechanisms, side by side. Both wrap Hazel’s unchanged checker; neither makes a single definition’s analysis incremental.", n)

# ---------------------------------------------------------------- the page
def results_lead():
    big = [k for k in SIZES if k[0] == "small"][-1]
    r = row(*big)
    if not (r["ds"] and r["it"]): return "The results are below."
    return (f"At {big[1]:,} small definitions, an edit takes {f_ms(r['ds'])} with DefStatics and {f_ms(r['it'])} with Adapton around the same item analysis, "
            f"against {f_ms(r['dev'])} for dev’s whole analysis; DefStatics re-analyzes at most {r['ds_an']} items an edit, Adapton {r['it_an']}.")

R1 = row(*SIZES[-1]) if HAVE else None
body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · <code class="ref">^report(100)</code> · Hazel, incremental computation · {updated} · <span class="wip">work in progress</span> · after <code class="ref">^report(98)</code></p>
<h1>{TITLE}</h1>
<p class="subtitle">Matthew, 2026-12-15, after the team meeting: Cyrus mentioned that Andrew’s modular editors pull request (#2469) has incremental type checking; compare against it, with and without Adapton in place of its mechanism.</p>
<div class="main-idea"><b>The main idea.</b> The modular editors’ incremental statics and report 98’s Adapton design reuse the same thing, one top-level definition’s analysis, keyed by the same tile id, and find what an edit reaches the same way, by name. They differ in the bookkeeping: DefStatics walks the whole chain of definitions on every edit, carrying sets of dirty names, and then sums the results; Adapton’s graph signals only the definitions that read a changed name. So the comparison isolates the bookkeeping: the same item analysis, DefStatics’ walk or Adapton’s graph around it. With the walk, an edit’s time grows with the number of definitions; with the graph, it does not.</div>
<ul class="findings">
<li><b>Same reuse, different bookkeeping</b>: one definition at a time, by tile id, dependents by name (<a href="#mechanisms">2</a>).</li>
<li><b>The listings</b>: DefStatics’ reuse test, dirty names and item analysis; adapton-ml’s thunk, trie lookups and loop (<a href="#defstatics">3</a>, <a href="#adapton">4</a>).</li>
<li><b>Measured</b>: both re-analyze at most 2 definitions an edit. DefStatics’ edit grows with the chain, 1.7 to 117 ms from 100 to 5,000 small definitions; Adapton around the same item analysis stays at 0.3 to 1.3 ms, 6× to 168× faster (<a href="#results">5</a>).</li>
<li><b>Why</b>: DefStatics walks and sums the whole chain each edit; Adapton’s repair does about 60 to 90 counted operations at every size (<a href="#results">5</a>).</li>
<li><b>Not yet equal outputs</b>: DefStatics’ times include a summing pass the Adapton arm does not have (<a href="#caveats">6</a>).</li>
</ul>
<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#question">1. The question</a>: what the modular editors’ pull request adds to type checking, and the comparison asked for.</li>
<li><a href="#mechanisms">2. Two mechanisms, side by side</a>: the unit of reuse, identity, dependency, cutoff and order of work in each.</li>
<li><a href="#defstatics">3. The modular editors’ incremental statics</a>: DefStatics, in four listings.</li>
<li><a href="#adapton">4. adapton-ml over the same type checking code</a>: the thunk, the trie and the loop, in three listings.</li>
<li><a href="#results">5. Results</a>: an edit’s time four ways, the crossovers, and adapton-ml’s counts.</li>
<li><a href="#caveats">6. What the comparison does not show</a>: stale contexts, the summing pass, modules.</li>
<li><a href="#next">7. What next</a>.</li>
<li><a href="#method">Appendix. How this was measured</a>.</li>
</ol>

<h2 id="question">1. The question</h2>
<p><b>Andrew’s modular editors pull request, hazelgrove/hazel#2469, makes Hazel’s statics incremental at the granularity of top-level items, and its stacked follow-up #2939 (“Per-item 5/6: Per-item statics”) brings the same engine to the ordinary single editor.</b> The engine is <code>DefStatics</code>, a new module in <code>src/haz3lcore/derived/</code> (3,121 lines on #2939’s branch, at <code>{PER_ITEM}</code>). Its pull request reports an edit at 4,000 lines going from 2,324 ms to 8 ms. It is on where the Scratch and Documentation views ask for it (<code>~compositional=true</code>); exercises and editors analyzed in a context still use the monolithic <code>Statics.mk</code>.</p>
<p><b>The comparison asked for has two halves: DefStatics against report 98’s Adapton design, and DefStatics with Adapton in place of its mechanism.</b> The second is possible because the two designs cut the program at the same seam: one item’s analysis, given the context coming in. DefStatics’ <code>calc_plain_item</code> is that function; it becomes the body of an Adapton thunk, and DefStatics’ walk, dirty sets and summing pass are replaced by adapton-ml’s level tree of thunks and hash trie of cells (report 98, section 2). Everything is measured on #2939’s branch, on report 98’s synthetic programs and edits: chains of 100 to 5,000 top-level definitions, each edit replacing one literal, by one of the same type or by a float.</p>

<h2 id="mechanisms">2. Two mechanisms, side by side</h2>
<p><b>Both reuse a definition’s analysis by its tile id and find its dependents by name; they differ in how a change travels and what each edit walks.</b> DefStatics walks every item of the chain on every edit, testing each: is its head the same, and does it use a dirty name? A changed item’s exports are compared with its old ones, and the names that changed are added to the dirty set for the items below. Adapton walks nothing that did not change: the put of a changed binding into the trie signals exactly the edges that looked that name up, and forcing the root re-runs those thunks, along their paths in the level tree.</p>
{tab_designs(nt())}

<h2 id="defstatics">3. The modular editors’ incremental statics</h2>
<p><b>Each edit, <code>calc_chain</code> walks the old chain and the new one together, item by item, and decides for each whether to reuse it.</b> An item is clean when it was not moved, its head (pattern and definition) is equal to the old one’s, and it uses no dirty name (Figure 1). A clean item whose incoming context is the very same object is reused outright; one whose context changed only in names it does not use keeps its analysis, and its outgoing context is rebuilt by prepending its exports.</p>
{listing("ds_clean", "DefStatics’ reuse test, in <code>calc_chain</code>’s walk: an item is clean if its head is equal and it uses no dirty name; a clean item keeps its analysis, and only its outgoing context is rebuilt when the incoming one changed.")}
<p><b>Dependency is by name.</b> After analysis, each item records the free value and type names its pattern and definition use; an item is stale when one of them is dirty. The sentinel <code>"*"</code> stands for names it could not determine, and makes the item depend on any change (Figure 2).</p>
{listing("ds_stale", "Whether an item uses a dirty name: <code>depends</code> and <code>stale</code>.")}
<p><b>A re-analyzed item’s exports are compared entry by entry with its old ones, and only the names whose entries changed go dirty</b>: that is DefStatics’ early cutoff, the analogue of Adapton’s matched put (Figure 3).</p>
{listing("ds_delta", "The exports compared (<code>export_delta</code>), and, in <code>calc_chain</code>, the dirty names carried down: shadowed by this item’s exports, then grown by its own delta.")}
<p><b>The analysis of one item is Hazel’s unchanged statics on the item “hollowed”: its body replaced by a fresh hole, whose info gives the context going out</b> (Figure 4). Report 98’s design analyzes a definition the same way.</p>
{listing("ds_item", "One item’s analysis, <code>calc_plain_item</code>: the seam where Adapton replaces DefStatics’ bookkeeping in this comparison.")}

<h2 id="adapton">4. adapton-ml over the same type checking code</h2>
<p><b>In the Adapton arm, each definition is a step of an adapton-ml loop; the step looks up the names its definition mentions in a hash trie of cells and analyzes the definition in a thunk named by its tile id</b>, with DefStatics’ <code>calc_plain_item</code> as the analysis when <code>item_mode</code> is set (Figure 5). The thunk’s argument is the trie version it reads and the definition; re-running the step with an equal argument reuses the thunk’s result.</p>
{listing("ad_analyze", "One definition’s analysis in the Adapton arms (<code>test/Test_StaticsAdapton.re</code>): with <code>item_mode</code>, DefStatics’ own item analysis; without, <code>uexp_to_info_map</code> on the hollowed let (report 98). Then the trie lookups: the context is built from the names the definition mentions.")}
<p><b>A step reads the version of the trie before it from a cell, runs the analysis in its own thunk, and adds what its pattern binds, each binding a put</b> (Figure 6). A put of an equal entry is matched and signals nothing; a changed one signals only the gets that read that name’s path: Adapton’s early cutoff, and its dependency by name.</p>
{listing("ad_step", "A definition’s step: the trie version before it, the analysis in a thunk named <code>analyze-&lt;tile id&gt;</code>, and the bindings put into the trie.")}
<p><b>The steps are a level tree of thunks (adapton-ml’s <code>Loop</code>): an edit replaces one step’s input, and running the loop repairs only the paths the change marked</b> (Figure 7), O(log n) thunks for a change that stops at its users, where DefStatics walks all n items.</p>
{listing("ad_loop", "adapton-ml’s <code>Loop</code> (OCaml): the tree over the steps, <code>run</code> and <code>replace</code>; and the experiment’s edit, which replaces one step and runs the loop.")}

<h2 id="results">5. Results</h2>
''' + ((f'''<p><b>{results_lead()}</b></p>
{tab_results(nt())}
{fig_cross()}
{tab_cross(nt())}
<p><b>Both checkers re-analyze the same 2 definitions at most; what differs is everything around the analysis.</b> DefStatics’ edit grows with the program, from 1.7 ms at 100 small definitions to 117 ms at 5,000, and from 4.9 to 144 ms on large ones, about 20 to 70 µs for each definition in the chain, while Adapton around the same item analysis stays between 0.3 and 1.3 ms: 6× faster at 100 definitions, 115× to 168× at the largest sizes. Against dev’s whole analysis, DefStatics is 1.6× to 2.7× faster on small definitions and 10× to 28× on large ones, where an item’s analysis dominates.</p>
<p><b>DefStatics’ time has two parts that both grow with the chain: its walk, and its summing pass</b> (Table 4). An edit at the start of 5,000 small definitions sums 1 or 2 items and still takes 32 to 44 ms: the walk over every item, testing each head and rebuilding contexts. An edit at the end sums all 5,000 and takes 140 to 200 ms. Adapton’s repair does the same handful of operations wherever the edit is: about 20 to 29 puts, 24 to 38 gets, 2 misses and at most 2 re-evaluations at every size (Table 3, Figure 8b), because a put signals only the edges that read the changed name, and the level tree gives the repair a path of O(log n) thunks.</p>
{tab_position(nt())}
<p><b>The first runs are close, and none is cheap.</b> DefStatics’ first run costs 1.8 to 3.5× dev’s whole analysis on small definitions; Adapton-item’s costs 2.7 to 6×. On large definitions all three are within about 2× of each other, except DefStatics at 1,000 (2.6 s against dev’s 0.8 s); the largest sizes run near node’s heap limit (5,000 large definitions ran out of memory, as in report 98), so their first runs, one run each, are the least trustworthy numbers here. Each incremental checker is ahead of dev within 7 edits at every size, and within 3 from 400 definitions on, but for DefStatics at 5,000 small (4) (Table 3, Figure 8a).</p>
<p><b>Running DefStatics’ item analysis inside the thunks costs about what report 98’s <code>uexp_to_info_map</code> does</b>: the two Adapton arms’ edits are within 0.2 ms of each other from 400 definitions on (Table 2’s last columns), so the item analysis, elaboration included, is not what separates the designs.</p>''') if HAVE else '<p class="pending"><b>The measurements are running</b> (hazelgrove/hazel, branch <code>statics-defstatics-adapton</code>); this section fills in from their log.</p>') + f'''

<h2 id="caveats">6. What the comparison does not show</h2>
<ul>
<li><b>Stale contexts.</b> DefStatics keeps a reused item’s infos with the context it was analyzed in, which may differ from today’s in names the item does not use (<code>ctx_stale</code>), and re-analyzes it when the caret enters it (<code>refresh</code>). Adapton’s trie design analyzes a definition in only the names it looks up, so neither re-runs for unrelated names; the results agree on errors (checked for DefStatics against a cold run, edit by edit), not on every info’s context.</li>
<li><b>The summing pass.</b> DefStatics’ times include its bottom-up summing (root infos, co-contexts, unused-binding warnings across items, the grafted elaboration); the Adapton arms have no such pass. A fair final comparison gives the Adapton arm the same outputs.</li>
<li><b>Modules and members.</b> DefStatics also handles module literals and their members (<code>calc_member</code>, <code>mk_segment</code>); these programs are chains of plain lets, so that part is not exercised.</li>
<li><b>One branch, one machine per run.</b> Each run is one GitHub runner; dev’s time moved up to 2× between runners in report 98, so the ratios to dev are loose, while the incremental checkers’ ratios to each other, measured in one process, are firmer.</li>
</ul>

<h2 id="next">7. What next</h2>
<ol>
<li>Give the Adapton arm DefStatics’ outputs too (the merged map, the summing pass’s co-contexts and warnings), as thunks, so both produce the same result.</li>
<li>Count DefStatics’ own work per edit (items visited, heads compared: its <code>head_compares</code> and <code>summed</code>) beside adapton-ml’s counts.</li>
<li>Programs with modules and members, and Hazel’s own documentation slides, beside the synthetic chains.</li>
<li>Show this to Andrew before drawing conclusions about his design.</li>
</ol>

<h2 id="method">Appendix. How this was measured</h2>
{table(["", ""], [["branch", f'hazelgrove/hazel <code>statics-defstatics-adapton</code> at <code>{OURS}</code>: #2939’s <code>per-item/5-per-item-statics</code> (<code>{PER_ITEM}</code>) with report 98’s experiment (<code>test/Test_StaticsAdapton.re</code>) and adapton-ml (vendored in <code>src/adapton_ml</code>), plus the DefStatics and Adapton-item arms'],
                   ["runs", ", ".join(f'<a href="https://github.com/hazelgrove/hazel/actions/runs/{r}">{r}</a>' for r in RUNS) or "pending"],
                   ["runner", E(RS[0]["machine"]) if RS and RS[0]["machine"] else "—"],
                   ["programs and edits", "report 98’s: n pairs <code>let a_i = i in let b_i = a_i + b_(i-1)</code> (small) or a sum of six conditionals (large); six edits, a_k’s literal replaced by one of the same type or by a float, at the start, middle and end"],
                   ["timing", "the test bundle built without instrumentation, run under node; <code>performance.now()</code> around each call; no node-by-node check during timing"]], "Where the numbers come from.", nt())}
</main></body>'''

G92 = open(os.path.join(ROOT, "092", "gen092.py")).read()
EXTRA = G92[G92.index('EXTRA = """') + 11: G92.index('"""', G92.index('EXTRA = """') + 11)]
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
BUBBLE = open(os.path.join(ROOT, "091", "gen091.py")).read()
BUBBLE = BUBBLE[BUBBLE.index('BUBBLE = """') + 12: BUBBLE.index('</script>"""') + 9]
BUBBLE = BUBBLE.replace("""b.hidden = false; var x""", """if (d.n) { var nl = document.createElement("div"); nl.className = "note"; nl.textContent = d.n; b.appendChild(nl); }
      b.hidden = false; var x""")
MORE = """
.xgrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 0.6rem 1rem; }
.xpanel .xt { font-size: 0.9rem; color: var(--muted); }
.xpanel .xt b { color: var(--ink); font-weight: 600; }
.xsub { margin: 1rem 0 0.3rem; color: var(--muted); }
.subtitle { color: var(--muted); margin-top: -0.4rem; }
.main-idea { border-left: 4px solid var(--accent); padding: 0.5rem 0.9rem; margin: 1rem 0; background: color-mix(in srgb, var(--accent) 7%, var(--paper)); }
ul.findings li { margin: 0.25rem 0; }
.wrap { overflow-x: auto; max-width: 100%; }
.pending { color: var(--muted); }
.figcap { color: var(--muted); font-size: 0.9em; margin: 6px 0 1.2rem; max-width: 80ch; }
pre.code { overflow-x: auto; font-size: 0.82em; line-height: 1.4; }
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + MORE + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))
json.dump({"title": TITLE, "blurb": BLURB, "versions": {"per-item branch": PER_ITEM, "experiment branch": OURS}, "runs": RUNS, "files": ["gen100.py"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1)
print("wrote 100/index.html;", updated, "; runs:", RUNS or "none yet")
