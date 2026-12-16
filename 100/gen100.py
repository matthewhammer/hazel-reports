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
RUNS_MID = ["49674386673"]   # the second version: the aggregates by reduction, no item's own outputs kept (appendix B)
TRACE_RUN = "49684432705"    # each DefStatics edit three times, node's collections logged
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
                                                                                   float(d["sum_ms"]) if "sum_ms" in d else None, float(d["graft_ms"]) if "graft_ms" in d else None,
                                                                                   [float(d["ds_ms"]), float(d["ds_ms2"]), float(d["ds_ms3"])] if "ds_ms2" in d else None))
        elif tag in ("STATICS-ADAPTON-SETUP", "STATICS-ADAPTON-ITEM-SETUP"):
            R["tr0" if tag == "STATICS-ADAPTON-SETUP" else "it0"].setdefault((sh, n, int(d["kc"])), []).append((float(d["first_run_ms"]), cnt, float(d["eager_ms"]) if "eager_ms" in d else None))
        elif tag in ("STATICS-ADAPTON-TRIE", "STATICS-ADAPTON-ITEM"):
            acnt = {c: int(d["agg_" + c]) for c in CNAMES if "agg_" + c in d}
            agree = all(d[k] == "true" for k in ("errs_agree", "warns_agree", "free_agree", "suffix_agree")) if "errs_agree" in d else None
            R["tr" if tag == "STATICS-ADAPTON-TRIE" else "it"].setdefault((sh, n, int(d["kc"])), []).append(
                (float(d["trie_ms"]), int(d["reanalyzed"]), cnt, float(d["agg_ms"]) if "agg_ms" in d else None, float(d["sfx_ms"]) if "sfx_ms" in d else None, acnt, agree,
                 float(d["eager_ms"]) if "eager_ms" in d else None, float(d["eager_graft_ms"]) if "eager_graft_ms" in d else None,
                 int(d["eager_summed"]) if "eager_summed" in d else None, (d["eager_agree"] == "true") if "eager_agree" in d else None))
    return R
def use(runs):
    """bind the runs every table and figure reads: the current ones, or the first published one for appendix B"""
    global RUNS, RS, HAVE, SIZES, HAS_AGG, HAS_EAGER
    RUNS = [r for r in runs if os.path.exists(os.path.join(HERE, "data", f"run-{r}.log"))]
    RS = [load(os.path.join(HERE, "data", f"run-{r}.log")) for r in RUNS]
    HAVE = bool(RS) and any(R["ds"] for R in RS)
    SIZES = sorted({k for R in RS for k in R["dev"] if k in R["ds"]}, key=lambda k: (k[0] != "small", k[1]))
    HAS_AGG = any(v[3] is not None for R in RS for vs in R["it"].values() for v in vs)
    HAS_EAGER = any(v[7] is not None for R in RS for vs in R["it"].values() for v in vs)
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
                it=med_across(k0, "it", lambda v: v[0] + (v[3] or 0.0)),           # an edit, the top-level outputs: both
                it_eager=med_across(k0, "it", lambda v: v[7]) if HAS_EAGER else None,                       # every item's outputs
                it_all=med_across(k0, "it", lambda v: v[0] + (v[3] or 0.0) + v[7]) if HAS_EAGER else None,  # an edit, all of it
                it0_eager=med_across(k0, "it0", lambda v: v[2]) if HAS_EAGER else None,
                it0_all=med_across(k0, "it0", lambda v: v[0] + v[2]) if HAS_EAGER else None,
                it_sfx=med_across(k0, "it", lambda v: v[4]) if HAS_AGG else None,
                it_ok=all(v[6] for R in RS for v in R["it"].get(k0, []) if v[6] is not None),
                it_c=mean_counts(k0, "it"), tr_c=mean_counts(k0, "tr"),
                ad0=(med_across(k0, "it0", lambda v: v[0] + v[2]) if HAS_EAGER else med_across(k0, "it0", lambda v: v[0])),   # the Adapton line of the crossovers
                ad=(med_across(k0, "it", lambda v: v[0] + (v[3] or 0.0) + v[7]) if HAS_EAGER else med_across(k0, "it", lambda v: v[0] + (v[3] or 0.0))),
                agg_c={c: stx.mean(x[c] for x in agg_counts) for c in CNAMES} if agg_counts else None)

# ---------------------------------------------------------------- helpers
TN, FIG = [0], [0]
def nt(): TN[0] += 1; return TN[0]
def table(head, body, label, n):
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {label}</p><div class="wrap"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"]
    for r in body: t.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return "".join(t) + "</table></div>"
# ---- listings with margin notes and emphasis (Matthew, 2026-12-16: "please use syntax highlighting, and other emphasis,
# and margin notes on 100"). For a listing: `cut`, stretches to leave out, each from the first line holding one text to
# the line before the first line holding another (or to the end); `notes`, each anchored at the first line holding a
# text, shown in the margin beside the stretch of code that starts there; `em`, texts to emphasize wherever they occur.
ANNOT = {
    "ds_clean": dict(
        notes=[("| (ps, [n, ...nt]) =>", "<b>One step of the walk.</b> It runs for every item of the chain, on every edit: <code>ps</code> is last time's items, <code>n</code> this time's next node."),
               ("let (prev_it, moved_in, ps) =", "<b>Identity is the tile id.</b> The old item with this node's id is its previous self; one found elsewhere has moved; none is an insertion."),
               ("let clean =", "<b>The reuse test.</b> Not moved, the same head (pattern and definition), and no name it uses is dirty."),
               ("switch (clean, prev_it) {", "<b>Reuse.</b> The same context object: the old item whole. A context that changed only in names it does not use: keep its analysis, and rebuild what it passes on from its exports.")],
        em=["head_equal(q.d_node, n)", "!stale(q, dirty_vars, dirty_tnames)", "phys_equal(ctx, q.d_ctx_in)", "Ctx.prepend_entries(ctx, q.d_exports)", "q.d_id == nid"]),
    "ds_stale": dict(
        notes=[("let depends =", "<b>Dependency by name.</b> An item depends on a change if a dirty name is among its free names. <code>\"*\"</code> stands for free names it could not determine: then it depends on any change."),
               ("let stale =", "<b>Stale</b> if a dirty value name or type name is one it uses. Adapton's counterpart is an edge from the item's lookup of that name.")],
        em=["List.mem(free, v, ~equal=Poly.equal)", "q.d_free", "q.d_tfree"]),
    "ds_delta": dict(
        notes=[("let export_delta =", "<b>The cutoff.</b> A re-analyzed item's exports are compared with its old ones, entry by entry. Only names whose entry changed become dirty."),
               ("vars == [] && tnames == []", "<b>Unchanged</b> exports dirty nothing below. Adapton's counterpart: a put of an equal value is matched and signals nothing."),
               ("let delta = export_delta(p_exports, it.d_exports);", "<b>In the walk.</b> The dirty sets travel down the chain: this item's exports shadow incoming dirty names, then its own changed names are added.")],
        em=["entry_equal(o, n)", "Unchanged", "shadow_filter(it.d_exports, dirty_vars)", "seed_delta(delta, incoming, incoming_t)"]),
    "ds_item": dict(
        notes=[("and calc_plain_item =", "<b>The seam.</b> One item, given the context coming in. This is the function both designs call: DefStatics from its walk, Adapton from a thunk."),
               ("let hole = Exp.fresh(EmptyHole);", "<b>Hollowed.</b> The item's body is replaced by a fresh hole, so the analysis sees the definition and not the rest of the program."),
               ("let (map, elab) =", "<b>Hazel's unchanged checker,</b> on the hollowed item. The context going out is read from the hole's info.")],
        em=["Statics.mk_unmemoized(~probe_ids, settings, ctx_in, hollow)", "incr(last_analyzed)", "rebuild(hole)"]),
    "ad_analyze": dict(
        cut=[("let incremental =", "/* one definition's statics, its context looked up in the trie")],
        notes=[("let analyze =", "<b>The thunk's body.</b> One definition, hollowed as DefStatics hollows it."),
               ("item_mode^", "<b>Item mode:</b> DefStatics' own item analysis, with this definition's part of each aggregate (its errors, warnings and names) returned beside it."),
               (": {", "<b>Otherwise,</b> report 98's design: Hazel's checker on the hollowed let."),
               ("let analyze_trie =", "<b>The context is looked up, not passed.</b> Each name the definition mentions is found in the hash trie; each <code>H.find</code> is a get of that name's path, and so an edge. A change to another name signals nothing here.")],
        em=["DefStatics.calc_plain_item(", "H.find(trie, Adapton.Symbol.text(x))", "Statics.uexp_to_info_map(~ctx, ~ancestors=[], e, Id.Map.empty)"]),
    "ad_step": dict(
        notes=[("let check_step =", "<b>A step of the loop,</b> one per definition. It reads the trie version before it from a cell."),
               ("let (m, entries, extra) =", "<b>The analysis is a thunk named by the tile id.</b> Re-running the step with an equal argument reuses its result: no analysis."),
               ("switch (extra) {", "<b>Item mode.</b> The step records which item changed, for the summing pass, and puts its parts where the reductions read them. A put of an equal part signals nothing."),
               ("let vars =", "<b>What it binds goes into the trie,</b> a put per binding. An unchanged entry is matched; a changed one signals only the definitions that looked that name up.")],
        em=["Adapton.memo(", 'Adapton.Symbol.text("analyze-" ++ id)', "Adapton.get(before)", 'Adapton.cell(Adapton.Symbol.text("err-" ++ id), errs)', "H.add("]),
    "ad_loop": dict(
        cut=[("(** [make ~name ?k items ~init f]", "(** Bring the loop up to date"), ("(** The cell holding the value after step [i]. *)", "(* ... and the experiment's edit")],
        notes=[("let run_node", "<b>A tree node</b> forces its left subtree, its own step, then its right subtree: the steps run in order."),
               ("let rec tree lp thunks lo hi =", "<b>The level tree.</b> In each range the step whose symbol has the highest level is the node. The shape depends on the symbols, not on positions, so an insertion moves little."),
               ("let run (lp", "<b>Run</b> forces the root. After an edit only the paths the change marked are repaired, O(log n) thunks."),
               ("let replace (lp", "<b>An edit</b> gives one step a new input."),
               ("let edit_trie =", "<b>The experiment's edit:</b> replace one definition's step, then run. Nothing walks the other definitions.")],
        em=["Option.iter force lp.root", "if level c > level !split then split := c", "Adapton.Loop.replace(r.lp, j, (let_e.annotation, p, def, r.ids[j]))", "Adapton.Loop.run(r.lp)"]),
    "ad_agg_node": dict(
        notes=[("let rope_node =", "<b>A reduction's node,</b> for a list kept as a rope (errors, warnings): left subtree, this definition's part from its cell, right subtree. Top-level functions, so the thunks keep their identity."),
               ("let names_node =", "<b>The same shape</b> for the names summary, combined with <code>names_cat</code>.")],
        em=["Adapton.get(c)", "~f=Adapton.force", "rcat(rcat(a, m), b)", "names_cat(names_cat(a, m), b)"]),
    "ad_names_cat": dict(
        notes=[("let names_cat =", "<b>Two stretches of the program, combined.</b> <code>l</code> is above <code>r</code>."),
               ("List.fold_left(", "<b>Each binder of <code>l</code> still waiting for a use:</b> used by <code>r</code>, it is settled as used; rebound by <code>r</code> first, as unused; otherwise it keeps waiting. A hole in <code>r</code> clears them, as in DefStatics."),
               ("nm_free:", "<b>Free names:</b> <code>l</code>'s, and <code>r</code>'s that <code>l</code> does not bind.")],
        em=["List.mem(r.nm_free, name, ~equal=String.equal)", "List.mem(r.nm_bound, name, ~equal=String.equal)", "s_diff(r.nm_free, l.nm_bound, [])"]),
    "ad_agg_tree": dict(
        cut=[("let agg_make =", "  let rec go = (lo: int, hi: int) =>"), ("  let (root, top) = go(0, n);", "let agg_force =")],
        notes=[("type agg('s) = {", "<b>A reduction:</b> its root thunk, each definition's node, and its cell."),
               ("  let rec go = (lo: int, hi: int) =>", "<b>Built in the loop's shape:</b> the highest level in a range is its node. One thunk per definition, named by the definition's symbol."),
               ("let agg_force =", "<b>The whole program's answer:</b> force the root. Unchanged, that is one cached force."),
               ("let agg_suffix =", "<b>One item's own sum, on demand:</b> its part, its right subtree, and for each ancestor with it on the left, that ancestor's part and right subtree. O(log n) cached forces.")],
        em=["Adapton.thunk(", "Adapton.Symbol.call(Adapton.Symbol.text(prefix), syms[c])", "~f=Adapton.force", "cat(here(c), outer)"]),
    "ad_eager": dict(
        notes=[("let eager_pass =", "<b>Every item's sum, kept as DefStatics keeps them.</b> Plain data beside the graph."),
               ("let tail_item =", "<b>The tail expression</b> is an item too, analyzed by a thunk of its own."),
               ("for (j in eager_dirty^ downto 0) {", "<b>From the lowest item that changed up to the first.</b> Every sum above an edit changes, so this loop is the floor for any design that keeps them all."),
               ("let s =", "<b>DefStatics' own function,</b> over the sum below: the same outputs by the same code."),
               ("eager_overlay :=", "<b>The patched infos</b> go into a persistent map, as DefStatics writes them.")],
        em=["DefStatics.summarize(", "for (j in eager_dirty^ downto 0) {", "Adapton.memo("]),
}

def _apply_cuts(lines, cuts):
    for a, b in cuts or []:
        i = next(k for k, l in enumerate(lines) if a in l)
        j = next((k for k in range(i + 1, len(lines)) if b in lines[k]), len(lines))
        open_, close = ("(*", "*)") if any(l.lstrip().startswith("(*") for l in lines) and not any(l.lstrip().startswith("/*") for l in lines[:i]) else ("/*", "*/")
        lines = lines[:i] + [f"{open_} … {j - i} lines left out … {close}", ""] + lines[j:]
    return lines

def listing(key, cap):
    it = LST["items"].get(key)
    if not it: return f'<p class="pending">(listing {E(key)} not extracted yet)</p>'
    FIG[0] += 1
    an = ANNOT.get(key, {})
    lines = _apply_cuts(it["text"].split("\n"), an.get("cut"))
    # the stretches: a new one starts at each note's line
    starts = {}
    for anchor, note in an.get("notes", []):
        k = next((k for k, l in enumerate(lines) if anchor in l), None)
        assert k is not None, (key, anchor)
        assert k not in starts, (key, anchor, "two notes on one line")
        starts[k] = note
    cutpoints = sorted(set([0] + list(starts)))
    segs = [(a, (cutpoints[n + 1] if n + 1 < len(cutpoints) else len(lines))) for n, a in enumerate(cutpoints)]
    def code(a, b):
        t = E("\n".join(lines[a:b]))
        for e in an.get("em", []):
            assert E(e) in E("\n".join(lines)), (key, e)
            t = t.replace(E(e), f'<mark class="em">{E(e)}</mark>')
        return t
    rows = []
    for n, (a, b) in enumerate(segs):
        cls = "code seg" + (" first" if n == 0 else "") + (" last" if n == len(segs) - 1 else "")
        note = starts.get(a)
        rows.append((f'<aside class="mn" style="grid-row:{n + 1}">{note}</aside>' if note else "")
                    + f'<pre class="{cls}" data-lang="{it["lang"]}" style="grid-row:{n + 1}">{code(a, b)}</pre>')
    src = f'<a href="https://github.com/hazelgrove/hazel/blob/{it["commit"]}/{it["path"]}#L{it["lo"]}-L{it["hi"]}"><code>{E(it["path"].split("/")[-1])}</code> lines {it["lo"]}–{it["hi"]}</a> at <code>{it["commit"][:10]}</code>'
    elided = it.get("elided") or an.get("cut")
    return (f'<figure id="figure-{FIG[0]}" class="lst"><div class="lgrid">{"".join(rows)}</div>'
            f'<figcaption>Figure {FIG[0]}. {cap} ({src}{", with stretches left out" if elided else ""}.) Emphasis and margin notes are this report’s.</figcaption></figure>')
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
    if HAS_EAGER:
        body = []
        for sh, d in SIZES:
            r = row(sh, d)
            body.append([sh, f"{d:,}", f_ms(r["dev"]), f_ms(r["ds0"]), f"<b>{f_ms(r['ds'])}</b>", f_ms(r["ds_walk"]), f_ms(r["ds_sum"]),
                         f_ms(r["it0_all"]), f"<b>{f_ms(r['it_all'])}</b>", f_ms(r["it_rep"]), f_ms(r["it_agg"]), f_ms(r["it_eager"]),
                         f"<b>{f_x(r['ds'] / r['it_all'])}</b>", f_ms(r["it"]), f_x(r["ds"] / r["it"])])
        return table(["shape", "definitions", "dev: whole = edit", "DefStatics: first run", "DefStatics: edit", "of which its walk", "of which its summing pass",
                      "Adapton: first run", "Adapton: edit, every item’s outputs kept", "of which the repair", "of which the aggregates", "of which every item’s sum",
                      "edit: DefStatics ÷ Adapton, the same outputs", "Adapton: edit, top-level outputs only", "DefStatics ÷ that"], body,
                     "An edit’s statics on the modular editors’ branch, on report 98’s programs and edits, both incremental checkers producing the same outputs. <b>dev</b>: the monolithic <code>Statics.mk</code>, the whole program again. "
                     "<b>DefStatics</b>: the modular editors’ item cache, <code>DefStatics.calc</code> with <code>~prev</code>; its time split by two timers added for this report: the summing pass (<code>step_chain</code>) and the rest, its walk of the chain. "
                     "<b>Adapton</b>: adapton-ml’s level tree of thunks and hash trie of cells, each thunk running DefStatics’ own item analysis (<code>calc_plain_item</code>). Its edit, with every item’s outputs kept as DefStatics keeps them, is three parts: the repair (analysis and bookkeeping, each re-analyzed item’s infos put in cells); the whole-program aggregates, three reductions over the level tree; and every item’s sum, patched root info and grafted elaboration, by DefStatics’ own <code>summarize</code> from the lowest changed item up. "
                     "The last two columns leave that third part out: the top-level outputs only. All at <i>K</i> = 0. " + runs, n)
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
        xd, xi = cross(r["dev"], r["ds0"], r["ds"]), cross(r["dev"], r["ad0"], r["ad"])
        c, ac = r["it_c"], r["agg_c"]
        g = lambda v: f"{v:,.1f}" if v < 100 else f"{v:,.0f}"
        body.append([sh, f"{d:,}", f_ms(r["dev"]), f_ms(r["ds0"]), f_ms(r["ds"]), f"<b>{xd if xd is not None else 'never'}</b>",
                     f_ms(r["ad0"]), f_ms(r["ad"]), f"<b>{xi if xi is not None else 'never'}</b>"] + [g(c[k]) if c else "—" for k in CNAMES]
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
        xs_ = [x for x in (cross(r["dev"], r["ds0"], r["ds"]), cross(r["dev"], r["ad0"], r["ad"])) if x is not None]
        span = min(40, max(6, 2 * max(xs_))) if xs_ else 20
        step = max(1, span // 10); xs = list(range(0, span + 1, step))
        ser = [("dev", cols["dev"], None, [(e, (e + 1) * r["dev"]) for e in xs]),
               ("DefStatics", cols["ds"], None, [(e, r["ds0"] + e * r["ds"]) for e in xs]),
               ("Adapton" if HAS_EAGER else "Adapton-item", cols["it"], None, [(e, r["ad0"] + e * r["ad"]) for e in xs])]
        if HAS_EAGER: ser.append(("top-level only", cols["tr"], "6 4", [(e, r["it0"] + e * r["it"]) for e in xs]))
        elif r["tr0"] and r["tr"]: ser.append(("report 98", cols["tr"], "6 4", [(e, r["tr0"] + e * r["tr"]) for e in xs]))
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
           + ("Orange: the modular editors’ DefStatics; blue: Adapton around DefStatics’ item analysis, every item’s outputs kept (the same outputs); teal, dashed: Adapton keeping the top-level outputs only. " if HAS_EAGER else "Orange: the modular editors’ DefStatics; blue: Adapton around DefStatics’ item analysis; teal, dashed: report 98’s design. ")
           + "(b) adapton-ml’s counts in one Adapton-item repair, stacked (each line adds a counter to those below it), against definitions, log scales, at <i>K</i> = 0, the only <i>K</i> measured here; faint guides O(log n) (dotted) and O(n) (dashed) from the smallest size’s total. "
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
    if HAS_EAGER:
        body = []
        for sh in ("small", "large"):
            ds = [d for s_, d in SIZES if s_ == sh and any((sh, d) in R["ds"] for R in RS)]
            if not ds: continue
            d = ds[-1]; rows_ds = RS[0]["ds"][(sh, d)]; rows_it = RS[0]["it"].get((sh, d, 0), [])
            for i, v in enumerate(rows_ds):
                where = ("start", "middle", "end")[i // 2]; kind = ("same type", "new type")[i % 2]; it = rows_it[i]
                body.append([sh, f"{d:,}", where, kind, f_ms(v[0]), f_ms(v[0] - v[4]), f_ms(v[4]), f_ms(v[5]), f"{v[2]:,}",
                             f_ms(it[0]), f_ms(it[3]), f_ms(it[7]), f_ms(it[8]), f"{it[9]:,}"])
        return table(["shape", "definitions", "edit at", "edit", "DefStatics: edit", "its walk", "its summing pass", "of which grafting", "items summed",
                      "Adapton: the repair", "its aggregates", "every item’s sum", "of which grafting", "items summed"], body,
                     "Each edit by where it falls in the chain, at each shape’s largest size, " + note
                     + " Both sum the same items, by the same function; grafting is timed by the same timer inside it.", n)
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
        ["also done", "a bottom-up summing pass (root infos, co-contexts, unused warnings, the grafted elaboration), from the lowest changed item", "the whole-program outputs as three reductions over the level tree of definitions (errors, warnings, names), each cut off on its own; the merged map as a cell per node id; every item’s sum, patched root info and grafted elaboration by DefStatics’ own <code>summarize</code>, from the lowest changed item up"],
        ["where the state lives", "the previous result, passed in (<code>~prev</code>); a cache of 8 results by root", "the engine’s graph: nodes, edges, cells"],
        ["checked", "parity tests against monolithic statics and a cold run (<code>DefStaticsCheck</code>)", "report 98’s node-by-node check against the whole program; the engine against the Adapton standard"],
    ]
    return table(["", "modular editors: DefStatics (#2469, #2939)", "adapton-ml (report 98’s design)"], rows, "The two mechanisms, side by side. Both wrap Hazel’s unchanged checker; neither makes a single definition’s analysis incremental.", n)

# ---------------------------------------------------------------- the page
XF = 12   # the crossover figure's number: after the eleven listings (checked at the end)
def named():
    """numbers the prose names, from the current run"""
    small = [k for k in SIZES if k[0] == "small"]; large = [k for k in SIZES if k[0] == "large"]
    S, L, S0 = row(*small[-1]), row(*large[-1]), row(*small[0])
    re_ = lambda ks: [row(*k)["ds"] / row(*k)["it_all"] for k in ks]
    rd_ = lambda ks: [row(*k)["ds"] / row(*k)["it"] for k in ks]
    its = [v for R in RS for vs in R["it"].values() for v in vs if v[6] is not None]
    dss = [v for R in RS for vs in R["ds"].values() for v in vs]
    big_it = [v for v in its if v[9] and v[9] > 100]; big_ds = [v for v in dss if v[2] > 100]
    per_it = [v[7] / v[9] * 1000 for v in big_it]; per_ds = [v[4] / v[2] * 1000 for v in big_ds]
    first = lambda key: [row(*k)[key] / row(*k)["dev"] for k in SIZES]
    return dict(S=S, L=L, S0=S0, sn=small[-1][1], ln=large[-1][1], s0n=small[0][1],
                re_s=(min(re_(small)), max(re_(small))), re_l=(min(re_(large)), max(re_(large))), rd=(min(rd_(SIZES)), max(rd_(SIZES))),
                edits=len(its), agree=sum(1 for v in its if v[6]), eager_agree=sum(1 for v in its if v[10]),
                ds_edits=len(dss), ds_agree=sum(1 for v in dss if v[3]),
                agg_lo=min(v[3] for v in its), agg_hi=max(v[3] for v in its), sfx_lo=min(v[4] for v in its), sfx_hi=max(v[4] for v in its),
                per_it=(stx.median(per_it), min(per_it), max(per_it)), per_ds=(stx.median(per_ds), min(per_ds), max(per_ds)),
                graft=max(v[8] / v[7] for v in big_it), walk=(min(row(*k)["ds_walk"] / row(*k)["ds"] for k in SIZES), max(row(*k)["ds_walk"] / row(*k)["ds"] for k in SIZES)),
                it_lo=min(row(*k)["it"] for k in SIZES), it_hi=max(row(*k)["it"] for k in SIZES),
                ds_first=(min(first("ds0")), max(first("ds0"))), it_first=(min(first("it0_all")), max(first("it0_all"))),
                rep98=(min(row(*k)["it_rep"] / row(*k)["tr"] for k in SIZES), max(row(*k)["it_rep"] / row(*k)["tr"] for k in SIZES)))
N = named() if HAVE and HAS_EAGER else None
def slow_timings():
    """the runs that time each DefStatics edit three times from the same state: the timings, and those over three times
    the median of their three"""
    tot, slow = 0, []
    for r in [TRACE_RUN] + RUNS_NEW:
        pth = os.path.join(HERE, "data", f"run-{r}.log")
        if not os.path.exists(pth): continue
        for (sh, n), vs in load(pth)["ds"].items():
            for v in vs:
                if not v[6]: continue
                tot += 3; m = stx.median(v[6])
                slow += [(r, sh, n, x, sorted(v[6])[:2]) for x in v[6] if x > 3 * m and x > 100]
    return tot, slow
def windows():
    """from the two runs that log node's collections: each DefStatics edit with its three timings and the full
    collections (Mark-Compact) logged since the edit before it, while it was timed and checked: (run, shape,
    definitions, [three times], [(heap before in MB, last pause in ms, marking steps in ms)])"""
    out = []
    for r in [TRACE_RUN] + RUNS_NEW:
        pth = os.path.join(HERE, "data", f"run-{r}.log")
        if not os.path.exists(pth): continue
        cur = []
        for l in open(pth):
            if "Mark-Compact" in l:
                m = re.search(r"Mark-Compact (?:\(\w+\) )?([\d.]+) \([\d.]+\) -> ([\d.]+) \([\d.]+\) MB, (?:pooled: [\d.]+ MB, )?([\d.]+) / [\d.]+ ms(?: \(\+ ([\d.]+) ms in)?", l)
                if m: cur.append((float(m.group(1)), float(m.group(3)), float(m.group(4) or 0)))
            elif l.startswith("STATICS-DEFSTATICS "):
                d = kv(l)
                if "ds_ms2" in d: out.append((r, d["shape"], int(d["defs"]), [float(d["ds_ms"]), float(d["ds_ms2"]), float(d["ds_ms3"])], cur))
                cur = []
            elif l.startswith("STATICS-") and not l.startswith("STATICS-PROGRESS"): cur = []
    return out
WIN = windows()
is_slow = lambda t: max(t) > 3 * stx.median(t) and max(t) > 100
SLOW = [w for w in WIN if is_slow(w[3])]
WIN_GC = [w for w in WIN if w[4]]
BIG = [g for w in WIN if (w[1], w[2]) == ("large", 5000) for g in w[4]]
BIG_N = [len(w[4]) for w in WIN if (w[1], w[2]) == ("large", 5000)]
def results_lead():
    return (f"With both producing the same outputs for every item, Adapton’s edit is {f_x(N['re_s'][0])} to {f_x(N['re_s'][1])} faster than DefStatics’ on small definitions and {f_x(N['re_l'][0])} to {f_x(N['re_l'][1])} on large ones: "
            f"at {N['sn']:,} small definitions, {f_ms(N['S']['it_all'])} against {f_ms(N['S']['ds'])}. What Adapton saves is DefStatics’ walk of the chain and part of its summing pass; the rest is work that every item above the edit needs in either design.")

R1 = row(*SIZES[-1]) if HAVE else None
body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · <code class="ref">^report(100)</code> · Hazel, incremental computation · {updated} · <span class="wip">work in progress</span> · after <code class="ref">^report(98)</code></p>
<h1>{TITLE}</h1>
<p class="subtitle">Matthew, 2026-12-15, after the team meeting: Cyrus mentioned that Andrew’s modular editors pull request (#2469) has incremental type checking; compare against it, with and without Adapton in place of its mechanism.</p>
<div class="main-idea"><b>The main idea.</b> The modular editors’ incremental statics and report 98’s Adapton design reuse the same thing, one top-level definition’s analysis, keyed by the same tile id, and find what an edit reaches the same way, by name. They differ in the bookkeeping: DefStatics walks the whole chain of definitions on every edit and then sums every item above the edit; Adapton’s graph re-runs only what read a changed name. Made to produce the same outputs, Adapton saves the walk, and the summing is the same work in both, because every item above an edit holds the elaboration of what is below it.</div>
<ul class="findings">
<li><b>Same reuse, different bookkeeping</b>: one definition at a time, by tile id, dependents by name (<a href="#mechanisms">2</a>).</li>
<li><b>The listings</b>: DefStatics’ reuse test, dirty names and item analysis; adapton-ml’s thunk, trie, loop, reductions and summing (<a href="#defstatics">3</a>, <a href="#adapton">4</a>).</li>
<li><b>The same outputs, checked</b>: every item’s sum agrees with DefStatics’ after {N['eager_agree']} of {N['edits']} edits (<a href="#results">5</a>).</li>
<li><b>Measured, the same outputs</b>: Adapton’s edit is {f_x(N['re_s'][0])} to {f_x(N['re_s'][1])} faster on small definitions, {f_x(N['re_l'][0])} to {f_x(N['re_l'][1])} on large ones; at {N['sn']:,} small, {f_ms(N['S']['it_all'])} against {f_ms(N['S']['ds'])} (<a href="#results">5</a>).</li>
<li><b>Measured, top-level outputs only</b>: {f_ms(N['it_lo'])} to {f_ms(N['it_hi'])} an edit, {f_x(N['rd'][0])} to {f_x(N['rd'][1])} faster; not the same outputs (<a href="#results">5</a>).</li>
<li><b>Why</b>: the walk is {N['walk'][0] * 100:.0f} to {N['walk'][1] * 100:.0f}% of DefStatics’ edit; every item’s sum is linear in the items above the edit in any design (<a href="#results">5</a>).</li>
</ul>
<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#question">1. The question</a>: what the modular editors’ pull request adds to type checking, and the comparison asked for.</li>
<li><a href="#mechanisms">2. Two mechanisms, side by side</a>: the unit of reuse, identity, dependency, cutoff and order of work in each.</li>
<li><a href="#defstatics">3. The modular editors’ incremental statics</a>: DefStatics, in four listings.</li>
<li><a href="#adapton">4. adapton-ml over the same type checking code</a>: the thunk, the trie and the loop; DefStatics’ aggregates as reductions over the level tree; every item’s sum; seven listings.</li>
<li><a href="#results">5. Results</a>: an edit’s time with both producing the same outputs, each one’s parts, the top-level outputs alone, the crossovers, and the slow timings’ cause.</li>
<li><a href="#caveats">6. What the comparison does not show</a>: what is checked and what is not, names that change, modules.</li>
<li><a href="#next">7. What next</a>.</li>
<li><a href="#method">Appendix A. How this was measured</a>.</li>
<li><a href="#first">Appendix B. Earlier versions</a>: the first two publications’ numbers, and why they moved.</li>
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

<p><b>Every item’s own outputs are kept beside the graph, by DefStatics’ own function.</b> DefStatics’ summing pass gives each item a sum (the item and the chain below it), a patched info for its root, and the suffix’s elaboration grafted into its own. All of those above an edited item change with the edit, so they are redone from the lowest item that changed up to the first: the steps record which items their thunks re-analyzed, the tail expression is an item analyzed by a thunk of its own, and <code>DefStatics.summarize</code> folds upward from there (Figure 11). The sums and patched infos are plain data, not thunks’ results: a thunk’s result is compared with its last one, and comparing two suffixes’ elaborations walks them, quadratic over a chain.</p>
{listing("ad_eager", "Every item’s sum brought up to date: the tail’s thunk, then DefStatics’ <code>summarize</code> from the lowest changed item up to the first, each over the sum below, its patched infos written into a map.")}

<h2 id="results">5. Results</h2>
''' + ((f'''<p><b>{results_lead()}</b></p>
{tab_results(nt())}
{fig_cross()}
{tab_cross(nt(), str(XF) + "a")}
<p><b>The two now produce the same outputs, and they agree, item by item.</b> After each of {N['edits']} edits, outside the clock, every item’s sum on the Adapton side is compared with DefStatics’ analysis of the edited program from scratch: its errors, its warnings with the unused binders, its free names, whether a hole lies at or below it, and the ids its patched infos are written at. {N['eager_agree']} of {N['edits']} edits agree at every item. The whole-program aggregates from the reductions agree in {N['agree']} of {N['edits']}. DefStatics’ own incremental result agrees with its cold run on its errors in {N['ds_agree']} of {N['ds_edits']}. Both re-analyze at most 2 definitions an edit.</p>
<p><b>Keeping every item’s outputs costs the same kind of work in both, because those outputs change for every item above an edit.</b> An item’s sum holds the elaboration of everything below it, and its root’s info is patched from that sum. Change one literal and every sum above it is a new value. So Adapton’s third part is DefStatics’ own <code>summarize</code>, run from the lowest changed item up to the first (section 4): at {N['sn']:,} small definitions it takes {f_ms(N['S']['it_eager'])} of Adapton’s {f_ms(N['S']['it_all'])} edit, where DefStatics’ summing pass takes {f_ms(N['S']['ds_sum'])} of its {f_ms(N['S']['ds'])}. For each item summed, Adapton’s pass takes {N['per_it'][0]:.0f} µs (median; {N['per_it'][1]:.0f} to {N['per_it'][2]:.0f}) and DefStatics’ {N['per_ds'][0]:.0f} µs ({N['per_ds'][1]:.0f} to {N['per_ds'][2]:.0f}): the same function, but DefStatics’ pass also re-merges its map of infos and decides which sums to keep (Table 4). Grafting elaborations is at most {N['graft'] * 100:.0f}% of Adapton’s pass.</p>
<p><b>What Adapton removes is the walk: {N['walk'][0] * 100:.0f} to {N['walk'][1] * 100:.0f}% of DefStatics’ edit.</b> DefStatics tests every item’s head and rebuilds contexts down the whole chain on every edit, {f_ms(N['S']['ds_walk'])} at {N['sn']:,} small definitions wherever the edit is. Adapton’s repair, {f_ms(N['S']['it_rep'])} there, re-runs only the thunks the edit reaches.</p>
{tab_position(nt())}
<p><b>With only the top-level outputs kept, Adapton’s edit is {f_ms(N['it_lo'])} to {f_ms(N['it_hi'])} at every size, {f_x(N['rd'][0])} to {f_x(N['rd'][1])} faster than DefStatics’.</b> That is the repair and the three reductions (errors, warnings, names), which cost {f_ms(N['agg_lo'])} to {f_ms(N['agg_hi'])} an edit; one item’s own sum, read on demand from the reductions, costs {f_ms(N['sfx_lo'])} to {f_ms(N['sfx_hi'])} (its names summary merges sorted lists; a trie would make that logarithmic). This is not the same output as DefStatics’: it is what an editor that reads the program’s errors and the item under the caret would ask for. Whether the editor needs every root’s patched info after every edit is the question the two numbers frame.</p>
<p><b>The first run is where each pays: DefStatics’ costs {f_x(N['ds_first'][0])} to {f_x(N['ds_first'][1])} dev’s whole analysis, and Adapton’s {f_x(N['it_first'][0])} to {f_x(N['it_first'][1])}.</b> Adapton’s first run builds the reductions, puts a cell for every node’s info and sums every item. Table 3 and Figure {XF}a give the edits after which each is ahead of dev. The largest sizes’ first runs, one run each with the heap nearly full, are the least trustworthy numbers here.</p>
<p><b>{len(SLOW)} of {3 * len(WIN)} timings of a DefStatics edit took over three times as long as the same call’s other two, and each fell where node was running a full collection.</b> Two runs (runs {TRACE_RUN} and {RUNS[0]}) time each DefStatics edit three times from the same previous result, so the three do the same work, and log node’s collections. Of their {len(WIN)} edits, {len(WIN_GC)} had a full collection logged while they were timed and checked, and the slow timings are all among those: {"; ".join(f"{f_ms(max(t))} at {n:,} {sh} definitions, where the other two took {f_ms(sorted(t)[0])} and {f_ms(sorted(t)[1])}, with {len(g)} collection{'s' if len(g) != 1 else ''} on a heap of {max(x[0] for x in g) / 1000:.1f} GB, {sum(x[2] for x in g) / 1000:.1f} s of marking done in steps between the program’s own" for r, sh, n, t, g in SLOW)}. None of the {len(WIN) - len(WIN_GC)} edits without a collection had a slow timing. At 5,000 large definitions the heap stood at {min(x[0] for x in BIG) / 1000:.1f} to {max(x[0] for x in BIG) / 1000:.1f} GB of its 8 GB limit and every edit had {min(BIG_N)} to {max(BIG_N)} full collections, so every number at that size is from a heap at its limit. The earlier runs’ slow edits (appendix B) were at the same sizes, the largest of each run. The medians leave such timings out.</p>
<p><b>The Adapton repair costs {f_x(N['rep98'][0])} to {f_x(N['rep98'][1])} report 98’s design’s edit</b> (run {RUNS[0]}, the same process): it runs DefStatics’ item analysis, elaboration included, and puts each re-analyzed item’s infos in cells, one per node. That is the price of the merged map, paid per edit, and it does not grow with the program.</p>
''') if HAVE else '<p class="pending"><b>The measurements are running</b> (hazelgrove/hazel, branch <code>statics-defstatics-adapton</code>); this section fills in from their log.</p>') + f'''

<h2 id="caveats">6. What the comparison does not show</h2>
<ul>
<li><b>Stale contexts.</b> DefStatics keeps a reused item’s infos with the context it was analyzed in, which may differ from today’s in names the item does not use (<code>ctx_stale</code>), and re-analyzes it when the caret enters it (<code>refresh</code>). Adapton’s trie design analyzes a definition in only the names it looks up, so neither re-runs for unrelated names; the whole-program outputs agree (section 5), not every info’s context.</li>
<li><b>What “the same outputs” is checked on.</b> Every item’s sum is compared with DefStatics’ on its errors, warnings, unused binders, free names, holes and the ids of its patched infos. The patched infos’ contents and the grafted elaboration are not compared: they are built by the same function from the same kind of item, but elaboration makes fresh ids, so two runs’ terms differ. Two differences are known. The Adapton side analyzes a definition in only the names it looks up, so its items’ contexts are smaller, and a type that leaves a module’s scope (<code>Typ.leave_scope</code>) would need the full context; no program here has one. And an item’s node on the Adapton side has a hole for its body, so its root’s <code>user_term</code> continues one item down, not to the end of the program. Probe targets and type-side free names are empty in these programs.</li>
<li><b>Names that change.</b> No edit here adds, removes or renames a binder, so the names reduction is cut off at its leaf on every edit. An edit that changes a definition’s names would re-run that tree’s path to the root with summaries as long as their stretches’ names, lists merged at each node: linear in the names near the root, as it stands.</li>
<li><b>Modules and members.</b> DefStatics also handles module literals and their members (<code>calc_member</code>, <code>mk_segment</code>); these programs are chains of plain lets, so that part is not exercised.</li>
<li><b>One branch, one machine per run.</b> Each run is one GitHub runner; dev’s time moved up to 2× between runners in report 98, so the ratios to dev are loose, while the incremental checkers’ ratios to each other, measured in one process, are firmer.</li>
</ul>

<h2 id="next">7. What next</h2>
<ol>
<li>Which outputs the editor reads after an edit. If it needs every root’s patched info and the grafted elaboration each time, the summing is the floor for both designs; if it reads the program’s errors and the item under the caret, Adapton’s top-level numbers apply. A representation that does not nest (each item’s elaboration naming the next, as #2941 sends evaluation requests in pieces) would remove the floor.</li>
<li>Compare the patched infos’ contents and the elaborations up to fresh ids.</li>
<li>Edits that change names (a rename, a new binder), and a names summary kept in a trie so that combining stretches is logarithmic.</li>
<li>A reduction over a loop’s tree as part of adapton-ml’s <code>Loop</code>, and then of the Adapton standard: here it is built beside the loop, in the experiment.</li>
<li>Count DefStatics’ own work per edit (items visited, heads compared: its <code>head_compares</code> and <code>summed</code>) beside adapton-ml’s counts.</li>
<li>Programs with modules and members, and Hazel’s own documentation slides, beside the synthetic chains.</li>
<li>Show this to Andrew before drawing conclusions about his design.</li>
</ol>

<h2 id="method">Appendix A. How this was measured</h2>
{table(["", ""], [["branch", f'hazelgrove/hazel <code>statics-defstatics-adapton</code> at <code>{OURS}</code>: #2939’s <code>per-item/5-per-item-statics</code> (<code>{PER_ITEM}</code>) with report 98’s experiment (<code>test/Test_StaticsAdapton.re</code>) and adapton-ml (vendored in <code>src/adapton_ml</code> as of Adapton/adapton-ml#4, <code>bad5330</code>, the copy report 98’s Table 2 was measured with; its main has since taken a speed review of the merge sort and a fix for a live heap that grew with every edit, Adapton/adapton-ml#6 and Adapton/adapton-ml#7, neither of which changed the edit times of report 98’s experiment when it moved to them), plus the DefStatics and Adapton-item arms'],
                   ["runs", ", ".join(f'<a href="https://github.com/hazelgrove/hazel/actions/runs/{r}">{r}</a>' for r in RUNS) or "pending"],
                   ["runner", E(RS[0]["machine"]) if RS and RS[0]["machine"] else "—"],
                   ["programs and edits", "report 98’s: n pairs <code>let a_i = i in let b_i = a_i + b_(i-1)</code> (small) or a sum of six conditionals (large); six edits, a_k’s literal replaced by one of the same type or by a float, at the start, middle and end"],
                   ["timing", "the test bundle built without instrumentation, run under node; <code>performance.now()</code> around each call; no node-by-node check during timing; node’s heap limit raised to 8 GB"],
                   ["DefStatics’ timers", "two, added on this branch: around its summing pass (<code>step_chain</code>) and, within it, around grafting elaborations; a clock the experiment sets"]], "Where the numbers come from.", nt())}
<!--APPENDIX-B-->
</main></body>'''
assert FIG[0] == XF, (FIG[0], XF)
def earlier(runs):
    use(runs)
    return f"{tab_results(nt())}\n{fig_cross()}\n{tab_cross(nt(), str(FIG[0]) + 'a')}\n{tab_position(nt())}"
appendix = f'''<h2 id="first">Appendix B. Earlier versions of this comparison</h2>
<p><b>This report was published three times on 2026-12-15, each time closer to an equal comparison; the first two versions’ tables and figures are here, under new numbers.</b> The first compared DefStatics, whose time includes its summing pass, with an Adapton arm that had no such pass, and said so. Matthew asked for the comparison to be made as fair as possible, with the aggregation done by Adapton’s own primitives: the second version gave the Adapton arm the whole-program errors, warnings and names, as reductions over the level tree, and timed DefStatics’ two parts apart. He then asked for the rest to be made equivalent: section 5 is the third version, in which the Adapton arm also keeps every item’s sum, patched root info and grafted elaboration (run {RUNS_NEW[0]}).</p>
<h3 id="first-1">B.1 As first published: no aggregates on the Adapton side (run {RUNS_OLD[0]})</h3>
<p>That run stopped at 2,000 large definitions: node ran out of memory at 5,000. Its ratios, 6× to 168×, compare unequal outputs.</p>
{earlier(RUNS_OLD)}
<h3 id="first-2">B.2 The second version: the whole-program aggregates, no item’s own outputs kept (run {RUNS_MID[0]})</h3>
<p>Its Adapton edit is what section 5 calls the top-level outputs only. Two of its DefStatics timings at 5,000 large definitions took over 2 s, which section 5 now explains.</p>
{earlier(RUNS_MID)}'''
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
.lst { margin: 1.2rem 0 1.6rem; }
.lgrid { display: grid; grid-template-columns: minmax(0, 1fr) minmax(12rem, 19rem); column-gap: 1.1rem; align-items: start; }
.lgrid pre.code.seg { grid-column: 1; align-self: stretch; margin: 0; border-radius: 0; border-top: 0; border-bottom: 0; padding-top: 0; padding-bottom: 0; }
.lgrid pre.code.seg.first { border-top: 1px solid var(--line); border-radius: 8px 8px 0 0; padding-top: 10px; }
.lgrid pre.code.seg.last { border-bottom: 1px solid var(--line); border-radius: 0 0 8px 8px; padding-bottom: 10px; }
.lgrid pre.code.seg.first.last { border-radius: 8px; }
.lgrid .mn { grid-column: 2; font-size: 0.86rem; line-height: 1.38; border-left: 3px solid var(--accent); padding: 0.05rem 0 0.05rem 0.65rem; margin: 0 0 0.6rem; }
.lgrid .mn b { color: var(--accent); }
.lgrid pre.code.seg:has(+ .mn), .lgrid .mn + pre.code.seg { box-shadow: inset 0 1px 0 color-mix(in srgb, var(--accent) 35%, transparent); }
.lgrid pre.code.seg.first { box-shadow: none; }
pre.code mark.em { background: color-mix(in srgb, var(--warn) 30%, transparent); color: inherit; border-radius: 3px; padding: 0 1px; box-shadow: 0 0 0 1px color-mix(in srgb, var(--warn) 45%, transparent); }
@media (max-width: 900px) {
  .lgrid { grid-template-columns: minmax(0, 1fr); }
  .lgrid .mn, .lgrid pre.code.seg { grid-column: 1; grid-row: auto !important; }
  .lgrid .mn { margin: 0.6rem 0 0.25rem; }
  .lgrid pre.code.seg { border: 1px solid var(--line); border-radius: 8px; padding: 8px 12px; box-shadow: none; }
}
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + MORE + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))
json.dump({"title": TITLE, "blurb": BLURB, "versions": {"per-item branch": PER_ITEM, "experiment branch": OURS}, "runs": RUNS, "files": ["gen100.py"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1)
print("wrote 100/index.html;", updated, "; runs:", RUNS or "none yet")
