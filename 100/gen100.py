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
RUNS_NEW = [r for r in open(os.path.join(HERE, "data", "RUNS")).read().split()] if os.path.exists(os.path.join(HERE, "data", "RUNS")) else []
RUNS_OLD = ["49666896420"]   # as first published: before the Adapton arm produced DefStatics' aggregates (appendix B)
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
        elif tag == "STATICS-DEFSTATICS": R["ds"].setdefault((sh, n), []).append((float(d["ds_ms"]), int(d["analyzed"]), int(d["summed"]), d["errors_agree"] == "true",
                                                                                   float(d["sum_ms"]) if "sum_ms" in d else None, float(d["graft_ms"]) if "graft_ms" in d else None))
        elif tag in ("STATICS-ADAPTON-SETUP", "STATICS-ADAPTON-ITEM-SETUP"):
            R["tr0" if tag == "STATICS-ADAPTON-SETUP" else "it0"].setdefault((sh, n, int(d["kc"])), []).append((float(d["first_run_ms"]), cnt))
        elif tag in ("STATICS-ADAPTON-TRIE", "STATICS-ADAPTON-ITEM"):
            acnt = {c: int(d["agg_" + c]) for c in CNAMES if "agg_" + c in d}
            agree = all(d[k] == "true" for k in ("errs_agree", "warns_agree", "free_agree", "suffix_agree")) if "errs_agree" in d else None
            R["tr" if tag == "STATICS-ADAPTON-TRIE" else "it"].setdefault((sh, n, int(d["kc"])), []).append(
                (float(d["trie_ms"]), int(d["reanalyzed"]), cnt, float(d["agg_ms"]) if "agg_ms" in d else None, float(d["sfx_ms"]) if "sfx_ms" in d else None, acnt, agree))
    return R
def use(runs):
    """bind the runs every table and figure reads: the current ones, or the first published one for appendix B"""
    global RUNS, RS, HAVE, SIZES, HAS_AGG
    RUNS = [r for r in runs if os.path.exists(os.path.join(HERE, "data", f"run-{r}.log"))]
    RS = [load(os.path.join(HERE, "data", f"run-{r}.log")) for r in RUNS]
    HAVE = bool(RS) and any(R["ds"] for R in RS)
    SIZES = sorted({k for R in RS for k in R["dev"] if k in R["ds"]}, key=lambda k: (k[0] != "small", k[1]))
    HAS_AGG = any(v[3] is not None for R in RS for vs in R["it"].values() for v in vs)
use(RUNS_NEW)
def med_across(key, field, pick=lambda v: v):
    # per run, the median over the edits; then the median across runs
    vals = [stx.median([pick(v) for v in R[field][key]]) for R in RS if key in R[field] and R[field][key]]
    return stx.median(vals) if vals else None
def most(key, field, pick):
    vals = [pick(v) for R in RS if key in R[field] for v in R[field][key]]
    return max(vals) if vals else None
def mean_counts(key, field):
    xs = [v[2] if len(v) >= 3 else v[1] for R in RS if key in R[field] for v in R[field][key]]
    xs = [x for x in xs if x]
    return {c: stx.mean(x[c] for x in xs) for c in CNAMES} if xs else None

def row(sh, n):
    k0 = (sh, n, 0)
    agg_counts = [v[5] for R in RS if k0 in R["it"] for v in R["it"][k0] if v[5]]
    return dict(dev=med_across((sh, n), "dev"),
                ds0=med_across((sh, n), "ds0"), ds=med_across((sh, n), "ds", lambda v: v[0]), ds_an=most((sh, n), "ds", lambda v: v[1]),
                ds_sum=med_across((sh, n), "ds", lambda v: v[4]) if HAS_AGG else None,
                ds_walk=med_across((sh, n), "ds", lambda v: v[0] - v[4]) if HAS_AGG else None,
                ds_ok=all(v[3] for R in RS for v in R["ds"].get((sh, n), [])),
                tr0=med_across(k0, "tr0", lambda v: v[0]), tr=med_across(k0, "tr", lambda v: v[0]), tr_an=most(k0, "tr", lambda v: v[1]),
                it0=med_across(k0, "it0", lambda v: v[0]), it_an=most(k0, "it", lambda v: v[1]),
                it_rep=med_across(k0, "it", lambda v: v[0]),                       # the repair: analysis and bookkeeping
                it_agg=med_across(k0, "it", lambda v: v[3]) if HAS_AGG else None,  # the aggregates brought up to date
                it=med_across(k0, "it", lambda v: v[0] + (v[3] or 0.0)),           # an edit: both
                it_sfx=med_across(k0, "it", lambda v: v[4]) if HAS_AGG else None,
                it_ok=all(v[6] for R in RS for v in R["it"].get(k0, []) if v[6] is not None),
                it_c=mean_counts(k0, "it"), tr_c=mean_counts(k0, "tr"),
                agg_c={c: stx.mean(x[c] for x in agg_counts) for c in CNAMES} if agg_counts else None)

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
        ratio = f_x(r["ds"] / r["it"]) if r["ds"] and r["it"] else "—"
        if HAS_AGG:
            body.append([sh, f"{d:,}", f_ms(r["dev"]), f_ms(r["ds0"]), f"<b>{f_ms(r['ds'])}</b>", f_ms(r["ds_walk"]), f_ms(r["ds_sum"]), str(r["ds_an"]),
                         f_ms(r["it0"]), f"<b>{f_ms(r['it'])}</b>", f_ms(r["it_rep"]), f_ms(r["it_agg"]), str(r["it_an"]), ratio, f_ms(r["tr"])])
        else:
            body.append([sh, f"{d:,}", f_ms(r["dev"]), f_ms(r["ds0"]), f"<b>{f_ms(r['ds'])}</b>", str(r["ds_an"]) if r["ds_an"] is not None else "—",
                         f_ms(r["it0"]), f"<b>{f_ms(r['it'])}</b>", str(r["it_an"]) if r["it_an"] is not None else "—", ratio, f_ms(r["tr0"]), f_ms(r["tr"])])
    runs = f"Medians of six edits, {'run' if len(RS) == 1 else 'then across runs'} {', '.join(RUNS)}; JavaScript build. Re-analyzed: the most over the six edits."
    if HAS_AGG:
        return table(["shape", "definitions", "dev: whole = edit", "DefStatics: first run", "DefStatics: edit", "of which its walk", "of which its summing pass", "DefStatics: items re-analyzed, most",
                      "Adapton-item: first run", "Adapton-item: edit", "of which the repair", "of which the aggregates", "Adapton-item: items re-analyzed, most", "edit: DefStatics ÷ Adapton-item", "report 98’s design: edit"], body,
                     "An edit’s statics on the modular editors’ branch, on report 98’s programs and edits, with both incremental checkers producing the same whole-program outputs. <b>dev</b>: the monolithic <code>Statics.mk</code>, the whole program again. "
                     "<b>DefStatics</b>: the modular editors’ item cache, <code>DefStatics.calc</code> with <code>~prev</code>; its time split by two timers added for this report: the summing pass (<code>step_chain</code>) and the rest, its walk of the chain. "
                     "<b>Adapton-item</b>: adapton-ml’s level tree of thunks and hash trie of cells, each thunk running DefStatics’ own item analysis (<code>calc_plain_item</code>); its edit is the repair (analysis and bookkeeping, with each re-analyzed item’s infos put in cells) plus bringing the aggregates up to date: three reductions over the level tree (errors, warnings, names). "
                     "<b>Report 98’s design</b>: the same loop, each thunk running <code>uexp_to_info_map</code>, no aggregates. All at <i>K</i> = 0. " + runs, n)
    return table(["shape", "definitions", "dev: whole = edit", "modular editors (DefStatics): first run", "DefStatics: edit", "DefStatics: items re-analyzed, most",
                  "Adapton around DefStatics’ item analysis: first run", "Adapton-item: edit", "Adapton-item: items re-analyzed, most", "edit: DefStatics ÷ Adapton-item",
                  "Adapton, report 98’s design: first run", "report 98’s design: edit"], body,
                 "As first published: an edit’s statics four ways, the Adapton arms producing no aggregates. " + runs, n)

def tab_cross(n, fig="8a"):
    body = []
    for sh, d in SIZES:
        r = row(sh, d)
        xd, xi = cross(r["dev"], r["ds0"], r["ds"]), cross(r["dev"], r["it0"], r["it"])
        c, ac = r["it_c"], r["agg_c"]
        g = lambda v: f"{v:,.1f}" if v < 100 else f"{v:,.0f}"
        body.append([sh, f"{d:,}", f_ms(r["dev"]), f_ms(r["ds0"]), f_ms(r["ds"]), f"<b>{xd if xd is not None else 'never'}</b>",
                     f_ms(r["it0"]), f_ms(r["it"]), f"<b>{xi if xi is not None else 'never'}</b>"] + [g(c[k]) if c else "—" for k in CNAMES]
                    + ([f"{g(ac['forces'])} / {g(ac['reevals'])} / {g(ac['gets'])}" if ac else "—"] if HAS_AGG else []))
    return table(["shape", "definitions", "dev: a whole analysis", "DefStatics: first run", "DefStatics: an edit", "DefStatics ahead of dev after (edits)",
                  "Adapton-item: first run", "Adapton-item: an edit", "Adapton-item ahead of dev after (edits)"] + [CN[k] for k in CNAMES]
                 + (["the aggregates: forces / re-evaluations / gets"] if HAS_AGG else []), body,
                 f"The crossovers (Figure {fig}): the fewest edits after which each incremental checker’s total, its first run and then an edit’s cost per edit, is no more than dev’s, a whole analysis to start and again after every edit; 0: its first run already costs less. "
                 "The six count columns are adapton-ml’s counts in one Adapton-item repair, the mean over the six edits"
                 + ("; the last column, the counts of bringing the three aggregates up to date after it. " if HAS_AGG else ". ")
                 + "DefStatics has no such counters; its own counts are the items it re-analyzed and summed. Times as in the results table.", n)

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
    # by where the edit is, at each shape's largest size measured: DefStatics' edit and its parts; the Adapton arm's
    body = []
    for sh in ("small", "large"):
        ds = [d for s_, d in SIZES if s_ == sh and any((sh, d) in R["ds"] for R in RS)]
        if not ds: continue
        d = ds[-1]; rows_ds = RS[0]["ds"][(sh, d)]; rows_it = RS[0]["it"].get((sh, d, 0), [])
        for i, v in enumerate(rows_ds):
            where = ("start", "middle", "end")[i // 2]; kind = ("same type", "new type")[i % 2]
            it = rows_it[i] if i < len(rows_it) else None
            if HAS_AGG:
                body.append([sh, f"{d:,}", where, kind, f_ms(v[0]), f_ms(v[0] - v[4]), f_ms(v[4]), f_ms(v[5]), f"{v[2]:,}",
                             f_ms(it[0]) if it else "—", f_ms(it[3]) if it else "—", f_ms(it[4]) if it else "—"])
            else:
                body.append([sh, f"{d:,}", where, kind, f_ms(v[0]), str(v[1]), f"{v[2]:,}", f_ms(it[0]) if it else "—"])
    note = f"one run ({RUNS[0] if RUNS else ''}; single timings, so a row can carry a collection pause). Items summed is DefStatics’ own counter (<code>summed</code>): the summing pass redoes the items from the top of the chain down to the edited one."
    if HAS_AGG:
        return table(["shape", "definitions", "edit at", "edit", "DefStatics: edit", "its walk", "its summing pass", "of which grafting elaborations", "items summed",
                      "Adapton-item: the repair", "its aggregates", "the edited item’s own sum, on demand"], body,
                     "Each edit by where it falls in the chain, at each shape’s largest size, " + note
                     + " The last column is not part of an edit: it is what reading the edited item’s own sum (it and everything below it: DefStatics keeps one for every item) costs when asked for, combined from O(log n) cached subtrees.", n)
    return table(["shape", "definitions", "edit at", "edit", "DefStatics: edit", "items re-analyzed", "items summed", "Adapton-item: edit"], body,
                 "As first published: DefStatics’ edit by where it falls in the chain, at each shape’s largest size, " + note, n)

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
        ["also done", "a bottom-up summing pass (root infos, co-contexts, unused warnings, the grafted elaboration), from the lowest changed item", "the same whole-program outputs as three reductions over the level tree of definitions (errors, warnings, names), each cut off on its own; the merged map as a cell per node id; an item’s own sum on demand"],
        ["where the state lives", "the previous result, passed in (<code>~prev</code>); a cache of 8 results by root", "the engine’s graph: nodes, edges, cells"],
        ["checked", "parity tests against monolithic statics and a cold run (<code>DefStaticsCheck</code>)", "report 98’s node-by-node check against the whole program; the engine against the Adapton standard"],
    ]
    return table(["", "modular editors: DefStatics (#2469, #2939)", "adapton-ml (report 98’s design)"], rows, "The two mechanisms, side by side. Both wrap Hazel’s unchanged checker; neither makes a single definition’s analysis incremental.", n)

# ---------------------------------------------------------------- the page
XF = 11   # the crossover figure's number: after the ten listings (checked at the end)
def named():
    """numbers the prose names, from the current runs"""
    small = [k for k in SIZES if k[0] == "small"]; large = [k for k in SIZES if k[0] == "large"]
    S, L, S0 = row(*small[-1]), row(*large[-1]), row(*small[0])
    ratios = [row(*k)["ds"] / row(*k)["it"] for k in SIZES]
    its = [v for R in RS for vs in R["it"].values() for v in vs if v[6] is not None]
    aggs = [v[3] for v in its]; sfx = [v[4] for v in its]
    walk_frac = [row(*k)["ds_walk"] / row(*k)["ds"] for k in SIZES]
    first = lambda key: [row(*k)[key] / row(*k)["dev"] for k in SIZES]
    grafts = [v[5] / v[4] for R in RS for vs in R["ds"].values() for v in vs if v[4] and v[2] > 100]
    edits = [row(*k)["it"] for k in SIZES]
    # (the largest large size runs at node's heap limit: its ratio is named apart)
    main = [k for k in SIZES if k != large[-1]]
    ratios_main = [row(*k)["ds"] / row(*k)["it"] for k in main]
    big_ds = [v[0] for R in RS for v in R["ds"].get(large[-1], [])]
    rep98 = [row(*k)["it_rep"] / row(*k)["tr"] for k in SIZES if row(*k)["tr"]]
    return dict(S=S, L=L, S0=S0, sn=small[-1][1], ln=large[-1][1], s0n=small[0][1], rmin=min(ratios), rmax=max(ratios), edits=len(its), agree=sum(1 for v in its if v[6]),
                agg_lo=min(aggs), agg_hi=max(aggs), sfx_lo=min(sfx), sfx_hi=max(sfx), walk_lo=min(walk_frac), walk_hi=max(walk_frac), it_lo=min(edits), it_hi=max(edits),
                ds_first=(min(first("ds0")), max(first("ds0"))), it_first=(min(first("it0")), max(first("it0"))), graft_hi=max(grafts) if grafts else 0,
                ds_edits=sum(len(vs) for R in RS for vs in R["ds"].values()), ds_agree=sum(1 for R in RS for vs in R["ds"].values() for v in vs if v[3]),
                mmin=min(ratios_main), mmax=max(ratios_main), big_ratio=L["ds"] / L["it"], big_slow=sum(1 for x in big_ds if x > 2000), big_n=len(big_ds),
                rep98=(min(rep98), max(rep98)))
N = named() if HAVE and HAS_AGG else None
def slow_edits():
    """over every run, old and new: DefStatics' timed edits, and those over three times their group's median"""
    tot, slow = 0, []
    for r in RUNS_OLD + RUNS_NEW:
        pth = os.path.join(HERE, "data", f"run-{r}.log")
        if not os.path.exists(pth): continue
        for (sh, n), vs in load(pth)["ds"].items():
            ms = [v[0] for v in vs]; tot += len(ms); m = stx.median(ms)
            slow += [(r, sh, n, i, x, ms) for i, x in enumerate(ms) if x > 3 * m and x > 100]
    return tot, slow
SLOW_TOT, SLOW = slow_edits()
def results_lead():
    S = N["S"]
    return (f"With both producing the same whole-program outputs, an edit at {N['sn']:,} small definitions takes {f_ms(S['ds'])} with DefStatics and {f_ms(S['it'])} with Adapton around the same item analysis, "
            f"against {f_ms(S['dev'])} for dev’s whole analysis. Adapton’s edit is {f_x(N['mmin'])} to {f_x(N['mmax'])} faster than DefStatics’ up to {N['sn']:,} small and 2,000 large definitions, the ratio growing with the program.")

R1 = row(*SIZES[-1]) if HAVE else None
body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · <code class="ref">^report(100)</code> · Hazel, incremental computation · {updated} · <span class="wip">work in progress</span> · after <code class="ref">^report(98)</code></p>
<h1>{TITLE}</h1>
<p class="subtitle">Matthew, 2026-12-15, after the team meeting: Cyrus mentioned that Andrew’s modular editors pull request (#2469) has incremental type checking; compare against it, with and without Adapton in place of its mechanism.</p>
<div class="main-idea"><b>The main idea.</b> The modular editors’ incremental statics and report 98’s Adapton design reuse the same thing, one top-level definition’s analysis, keyed by the same tile id, and find what an edit reaches the same way, by name. They differ in the bookkeeping: DefStatics walks the whole chain of definitions on every edit, carrying sets of dirty names, and then sums the results; Adapton’s graph signals only the definitions that read a changed name. So the comparison isolates the bookkeeping: the same item analysis, DefStatics’ walk or Adapton’s graph around it. With the walk, an edit’s time grows with the number of definitions; with the graph, it does not.</div>
<ul class="findings">
<li><b>Same reuse, different bookkeeping</b>: one definition at a time, by tile id, dependents by name (<a href="#mechanisms">2</a>).</li>
<li><b>The listings</b>: DefStatics’ reuse test, dirty names and item analysis; adapton-ml’s thunk, trie lookups and loop (<a href="#defstatics">3</a>, <a href="#adapton">4</a>).</li>
<li><b>Same outputs</b>: the Adapton arm now produces DefStatics’ whole-program errors, warnings, unused binders and free names, as reductions over the level tree, and agrees with DefStatics on every edit (<a href="#adapton">4</a>, <a href="#results">5</a>).</li>
<li><b>Measured</b>: DefStatics’ edit grows with the chain, {f_ms(N['S0']['ds'])} to {f_ms(N['S']['ds'])} from {N['s0n']:,} to {N['sn']:,} small definitions; Adapton’s, aggregates included, stays between {f_ms(N['it_lo'])} and {f_ms(N['it_hi'])}: {f_x(N['mmin'])} to {f_x(N['mmax'])} faster (<a href="#results">5</a>).</li>
<li><b>Why</b>: DefStatics walks the whole chain each edit and re-sums from the top down to the edit; Adapton re-runs the thunks on the edit’s paths (<a href="#results">5</a>).</li>
<li><b>Still not equal</b>: DefStatics keeps every item’s own sum, each root’s patched info and the grafted elaboration; here an item’s sum is on demand and the other two are not produced (<a href="#caveats">6</a>).</li>
</ul>
<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#question">1. The question</a>: what the modular editors’ pull request adds to type checking, and the comparison asked for.</li>
<li><a href="#mechanisms">2. Two mechanisms, side by side</a>: the unit of reuse, identity, dependency, cutoff and order of work in each.</li>
<li><a href="#defstatics">3. The modular editors’ incremental statics</a>: DefStatics, in four listings.</li>
<li><a href="#adapton">4. adapton-ml over the same type checking code</a>: the thunk, the trie and the loop; then DefStatics’ aggregates as reductions over the level tree; six listings.</li>
<li><a href="#results">5. Results</a>: an edit’s time with both producing the same outputs, each one’s parts, the crossovers, and adapton-ml’s counts.</li>
<li><a href="#caveats">6. What the comparison does not show</a>: what DefStatics still produces that Adapton does not, names that change, modules.</li>
<li><a href="#next">7. What next</a>.</li>
<li><a href="#method">Appendix A. How this was measured</a>.</li>
<li><a href="#first">Appendix B. As first published</a>: before the Adapton arm produced the aggregates.</li>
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
{listing("ad_step", "A definition’s step: the trie version before it, the analysis in a thunk named <code>analyze-&lt;tile id&gt;</code>, and the bindings put into the trie; in item mode, also its part of each aggregate and its infos, put in cells.")}
<p><b>The steps are a level tree of thunks (adapton-ml’s <code>Loop</code>): an edit replaces one step’s input, and running the loop repairs only the paths the change marked</b> (Figure 7), O(log n) thunks for a change that stops at its users, where DefStatics walks all n items.</p>
{listing("ad_loop", "adapton-ml’s <code>Loop</code> (OCaml): the tree over the steps, <code>run</code> and <code>replace</code>; and the experiment’s edit, which replaces one step and runs the loop.")}

<p><b>DefStatics’ whole-program outputs are an aggregation over the definitions, so here they are reductions over the same level tree, built from Adapton’s own primitives.</b> Each definition’s step puts its part of each aggregate in a cell: its error ids, its warning ids, and a summary of its names. A tree node is a thunk that forces its left subtree, gets its own definition’s cell, and forces its right subtree (Figure 8). An edit that changes a definition’s part signals that one get, and forcing the root re-runs only the thunks from there up, O(log n) of them; a put of an equal part signals nothing, so each output is cut off on its own. A list is kept as a tree, a rope, whose concatenation is one node: a flat list at the root would cost its length on every change.</p>
{listing("ad_agg_node", "A reduction’s tree node, for a rope (errors, warnings) and for the names summary: left subtree, own cell, right subtree, in order.")}
<p><b>The unused binders need a summary that combines.</b> DefStatics decides a binder is unused from the names used by everything below it. Here a stretch of the program is summarized by the names it uses from above it, the value names it binds, whether it holds a hole, the binders settled as unused inside it, and the binders still waiting for a use. Combining a stretch with the one to its right settles the left one’s waiting binders: used if the right uses the name, unused if the right rebinds it first, still waiting otherwise; a hole on the right clears them, as in DefStatics (Figure 9).</p>
{listing("ad_names_cat", "Combining two stretches’ names summaries: what the unused-binder warnings and the program’s free names are reduced with.")}
<p><b>The trees have the loop’s shape, and an item’s own sum is read from them on demand</b> (Figure 10): the definition whose symbol has the highest level splits each range. DefStatics’ sum for item <i>k</i>, the item and everything below it, is <i>k</i>’s own part, its right subtree, and, for each ancestor with <i>k</i> on its left, that ancestor’s part and right subtree: O(log n) cached forces. DefStatics’ merged map, from node id to info, is a cell per node id, put when its item is re-analyzed.</p>
{listing("ad_agg_tree", "A reduction’s tree over the definitions (<code>agg_make</code>), its root forced (<code>agg_force</code>), and an item’s own sum on demand (<code>agg_suffix</code>).")}

<h2 id="results">5. Results</h2>
''' + ((f'''<p><b>{results_lead()}</b></p>
{tab_results(nt())}
{fig_cross()}
{tab_cross(nt(), str(XF) + "a")}
<p><b>The two now produce the same outputs, and they agree.</b> After each of {N['edits']} edits, outside the clock, the Adapton arm’s whole-program error ids, its warning ids with the unused binders, the program’s free names, and the edited item’s own sum (its errors and whether a hole lies at or below it) are compared with DefStatics’ analysis of the edited program from scratch: {N['agree']} of {N['edits']} agree on all four. DefStatics’ own incremental result agrees with its cold run on its errors in {N['ds_agree']} of {N['ds_edits']} edits. Both re-analyze at most 2 definitions an edit.</p>
<p><b>DefStatics’ edit grows with the chain in both of its parts, and the walk alone is {N['walk_lo'] * 100:.0f} to {N['walk_hi'] * 100:.0f}% of it</b> (Table 2’s split, the median of six edits; Table 4 by position). At {N['sn']:,} small definitions its edit takes {f_ms(N['S']['ds'])}: {f_ms(N['S']['ds_walk'])} walking the chain (testing every item’s head, rebuilding contexts) and {f_ms(N['S']['ds_sum'])} in the summing pass. The summing pass redoes every item from the top of the chain down to the edited one, so it is small for an edit at the start and largest for one at the end; grafting elaborations is at most {N['graft_hi'] * 100:.0f}% of it. Even an edit that sums one item pays the walk.</p>
<p><b>Adapton’s aggregates cost {f_ms(N['agg_lo'])} to {f_ms(N['agg_hi'])} an edit.</b> Each output is a reduction over the level tree of definitions (section 4): after an edit that changes no output, as when a literal keeps its type, the three roots are three cached forces; after one that adds an error, the errors tree re-runs the thunks on the changed definitions’ paths to the root, a few dozen at most, while the names and warnings trees are cut off at their leaves (Table 3’s last column). The whole edit, repair and aggregates, stays between {f_ms(N['it_lo'])} and {f_ms(N['it_hi'])} at every size.</p>
<p><b>{len(SLOW)} of DefStatics’ {SLOW_TOT} timed edits, over both runs, took several times as long as the same work beside them, and the cause is not established.</b> All are at the largest size of their run: {"; ".join(f"{f_ms(x)} at {n:,} {sh} definitions (run {r}), where the next edit, summing the same items and one more, took {f_ms(ms[i + 1])}" for r, sh, n, i, x, ms in SLOW)}. The slow one at 5,000 small definitions took {f_ms(RS[0]['ds'][('small', 5000)][2][0])} in the other run: the same program, edit and code. So the time is not the algorithm’s steady cost, and not a first-use cost either, since smaller sizes show none. A collection at a nearly full heap is the likely cause, but these runs logged no collections, so that is a guess. The medians leave these edits out. The {f_x(N['big_ratio'])} at {N['ln']:,} large definitions is weak for another reason: it is the median of six edits in one run, at a size that fills node’s heap.</p>
{tab_position(nt())}
<p><b>An item’s own sum, which DefStatics keeps for every item, is computed here only when asked for, and costs {f_ms(N['sfx_lo'])} to {f_ms(N['sfx_hi'])}.</b> It combines the O(log n) cached subtrees to the item’s right. The cost is not in the graph but in the names summary: a stretch’s free and bound names are kept as sorted lists, and combining two long stretches merges lists as long as their names, so the sum of an item near the start of {N['sn']:,} definitions merges thousands of names. A names summary kept in a trie would make that logarithmic too; it is not done here.</p>
<p><b>The first run is where each pays: DefStatics’ costs {f_x(N['ds_first'][0])} to {f_x(N['ds_first'][1])} dev’s whole analysis, and Adapton-item’s {f_x(N['it_first'][0])} to {f_x(N['it_first'][1])}.</b> Adapton’s first run now also builds the three reductions and puts a cell for every node’s info, and it is the costlier of the two on small definitions up to 2,000 ({f_ms(row('small', 2000)['it0'])} against {f_ms(row('small', 2000)['ds0'])} there), about even at {N['sn']:,} ({f_ms(N['S']['it0'])} against {f_ms(N['S']['ds0'])}), and the cheaper on large ones from 1,000 up. Table 3 and Figure {XF}a give the edits after which each is ahead of dev. The largest sizes’ first runs, one run each at the heap’s limit, are the least trustworthy numbers here.</p>
<p><b>The Adapton-item repair costs {f_x(N['rep98'][0])} to {f_x(N['rep98'][1])} report 98’s design’s edit</b> (Table 2’s last column against the repair’s): it runs DefStatics’ item analysis, elaboration included, and puts each re-analyzed item’s infos in cells, one per node, about 60 for a large definition. That is the price of the merged map, paid per edit, and it does not grow with the program.</p>
''') if HAVE else '<p class="pending"><b>The measurements are running</b> (hazelgrove/hazel, branch <code>statics-defstatics-adapton</code>); this section fills in from their log.</p>') + f'''

<h2 id="caveats">6. What the comparison does not show</h2>
<ul>
<li><b>Stale contexts.</b> DefStatics keeps a reused item’s infos with the context it was analyzed in, which may differ from today’s in names the item does not use (<code>ctx_stale</code>), and re-analyzes it when the caret enters it (<code>refresh</code>). Adapton’s trie design analyzes a definition in only the names it looks up, so neither re-runs for unrelated names; the whole-program outputs agree (section 5), not every info’s context.</li>
<li><b>What DefStatics still produces that the Adapton arm does not.</b> For every item, eagerly: its own sum; its root’s info patched to read as in a whole-program analysis (its term continuing into the item below, its co-context and synthesized types over the suffix); and the grafted elaboration of the whole program. Here an item’s sum is on demand, and the patched infos and the graft are not produced. The elaboration is one nested term, so replacing item <i>k</i>’s part rebuilds <i>k</i> levels of it in any design that keeps it as one tree; DefStatics’ timer puts grafting at no more than {N['graft_hi'] * 100:.0f}% of its summing pass.</li>
<li><b>Names that change.</b> No edit here adds, removes or renames a binder, so the names reduction is cut off at its leaf on every edit. An edit that changes a definition’s names would re-run that tree’s path to the root with summaries as long as their stretches’ names, lists merged at each node: linear in the names near the root, as it stands.</li>
<li><b>Modules and members.</b> DefStatics also handles module literals and their members (<code>calc_member</code>, <code>mk_segment</code>); these programs are chains of plain lets, so that part is not exercised.</li>
<li><b>One branch, one machine per run.</b> Each run is one GitHub runner; dev’s time moved up to 2× between runners in report 98, so the ratios to dev are loose, while the incremental checkers’ ratios to each other, measured in one process, are firmer.</li>
</ul>

<h2 id="next">7. What next</h2>
<ol>
<li>The remaining outputs: each root’s patched info as a thunk over its own sum, and the elaboration consumed per item, where #2941 sends the evaluation request in pieces, so that no one nested term is rebuilt.</li>
<li>The slow edits’ cause: a run that times each DefStatics edit three times from the same state and logs node’s collections.</li>
<li>Edits that change names (a rename, a new binder), and a names summary kept in a trie so that combining stretches is logarithmic.</li>
<li>A reduction over a loop’s tree as part of adapton-ml’s <code>Loop</code>, and then of the Adapton standard: here it is built beside the loop, in the experiment.</li>
<li>Count DefStatics’ own work per edit (items visited, heads compared: its <code>head_compares</code> and <code>summed</code>) beside adapton-ml’s counts.</li>
<li>Programs with modules and members, and Hazel’s own documentation slides, beside the synthetic chains.</li>
<li>Show this to Andrew before drawing conclusions about his design.</li>
</ol>

<h2 id="method">Appendix A. How this was measured</h2>
{table(["", ""], [["branch", f'hazelgrove/hazel <code>statics-defstatics-adapton</code> at <code>{OURS}</code>: #2939’s <code>per-item/5-per-item-statics</code> (<code>{PER_ITEM}</code>) with report 98’s experiment (<code>test/Test_StaticsAdapton.re</code>) and adapton-ml (vendored in <code>src/adapton_ml</code>), plus the DefStatics and Adapton-item arms'],
                   ["runs", ", ".join(f'<a href="https://github.com/hazelgrove/hazel/actions/runs/{r}">{r}</a>' for r in RUNS) or "pending"],
                   ["runner", E(RS[0]["machine"]) if RS and RS[0]["machine"] else "—"],
                   ["programs and edits", "report 98’s: n pairs <code>let a_i = i in let b_i = a_i + b_(i-1)</code> (small) or a sum of six conditionals (large); six edits, a_k’s literal replaced by one of the same type or by a float, at the start, middle and end"],
                   ["timing", "the test bundle built without instrumentation, run under node; <code>performance.now()</code> around each call; no node-by-node check during timing; node’s heap limit raised to 8 GB"],
                   ["DefStatics’ timers", "two, added on this branch: around its summing pass (<code>step_chain</code>) and, within it, around grafting elaborations; a clock the experiment sets"]], "Where the numbers come from.", nt())}
<!--APPENDIX-B-->
</main></body>'''
assert FIG[0] == XF, (FIG[0], XF)
use(RUNS_OLD)
appendix = (f'''<h2 id="first">Appendix B. As first published, before the Adapton arm produced the aggregates</h2>
<p><b>Moved here on 2026-12-15, the day they were published.</b> The first version of this report compared DefStatics, whose time includes its summing pass, with an Adapton arm that had no such pass, and said so. Matthew asked for the comparison to be made as fair as possible, with the aggregation done by Adapton’s own primitives. Section 5’s tables and figure are now from a run in which the Adapton arm produces the same whole-program outputs and DefStatics’ two parts are timed apart (run {RUNS_NEW[0]}); these are the first published ones (run {RUNS_OLD[0]}), under new numbers. That run stopped at 2,000 large definitions: node ran out of memory at 5,000.</p>
{tab_results(nt())}
{fig_cross()}
{tab_cross(nt(), str(FIG[0]) + "a")}
{tab_position(nt())}''') if RS else ""
body = body.replace("<!--APPENDIX-B-->", appendix)
use(RUNS_NEW)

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
