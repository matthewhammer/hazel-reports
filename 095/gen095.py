#!/usr/bin/env python3
"""^report(95): an incremental, lazy merge sort in salsa and in adapton-rs (^ticket(1047)). Matthew, 2026-12-12: "as report
95 --- please do a WIP one about salsa (rust system for incremental computing) vs our adapton-rs crate. let's have this
report drive how we improve our crate"; "let's have report 95 contrast these systems along the challenge of 'incremental
mergeSort' that is lazy"; "CI and automated scripts generate the plots we discuss; our actual report 95 will have
discussion that reflects the data today, and isn't included in CI output directly".

The measurements, plots and per-run tables are the CI's: Adapton/report95's report.yml, or adapton-rs's reports.yml for a rerun (fetched into 095/ci by fetch095.py, which records the repository).
This page inlines those figures, sums the data up in a few tables of its own, and carries the discussion (data/text.json)."""
import html, json, os, re, statistics as st, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ill095
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
CI = os.path.join(HERE, "ci")
E = lambda s: html.escape(str(s), quote=True)
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
TITLE = "An Incremental, Lazy Merge Sort in Salsa and in adapton-rs"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json"))).get("095", "")
# (the repository the data came from: Adapton/report95, or Adapton/adapton-rs's tools/report95 for a rerun on today's crate)
REPO_NAME = open(os.path.join(CI, "REPO")).read().strip() if os.path.exists(os.path.join(CI, "REPO")) else "Adapton/report95"
REPO = "https://github.com/" + REPO_NAME
SRC_PREFIX = "tools/report95/" if REPO_NAME == "Adapton/adapton-rs" else ""
SRC_GIT = os.path.expanduser("~/adapton-rs" if REPO_NAME == "Adapton/adapton-rs" else "~/report95")
RUN = json.load(open(os.path.join(CI, "data", "run.json")))
RUN_ID = open(os.path.join(CI, "RUN")).read().strip()
SYS = ("adapton", "salsa"); NAME = {"adapton": "adapton-rs", "salsa": "salsa"}
SIZES = RUN["sizes"]

def rows(f):
    p = os.path.join(CI, "data", f)
    return [json.loads(l) for l in open(p) if l.startswith("{")] if os.path.exists(p) else []
def cell(rs, k, d):
    rs = [r for r in rs if r["K"] == k and r["frac"] == d]
    if not rs: return None
    c = {"plain": st.median(r["plain"] for r in rs) / 1e3, "plazy": st.median(r["plazy"] for r in rs) / 1e3, "build": st.median(r["build"] for r in rs) / 1e3,
         "repair": st.median(st.median(r["stream_us"]) for r in rs) / 1e3, "ok": all(r["ok"] for r in rs),
         "mem": st.median((r["rss_after_kb"] - r["rss_before_kb"]) / max(1, len(r["stream_us"])) for r in rs), "elems": st.median(r["delems"] for r in rs)}
    c["over"] = c["build"] / c["plain"]
    c["cross"] = (c["build"] - c["plain"]) / (c["plain"] - c["repair"]) if c["plain"] > c["repair"] else None
    c["cross_lazy"] = (c["build"] - c["plazy"]) / (c["plazy"] - c["repair"]) if c["plazy"] > c["repair"] else None
    return c
def ms(x): return "—" if x is None else (f"{x:,.0f} ms" if x >= 100 else f"{x:.1f} ms" if x >= 1 else f"{x * 1000:.0f} µs")
def cr(x): return "never" if x is None else "at once" if x <= 0 else f"{x:.2f}"
def kib(x): return f"{x:,.0f} KiB"
def table(head, body, label, n):
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {label}</p><div class="wrap"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"]
    for r in body: t.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return "".join(t) + "</table></div>"

D = {(s, n): {"k": rows(f"ksweep-{s}-n{n}.jsonl"), "d": rows(f"demand-{s}-n{n}.jsonl")} for s in SYS for n in SIZES}
PICK = {(s, n): RUN["picked"][f"{s}-{n}"] for s in SYS for n in SIZES}
ALL_OK = all(r["ok"] for v in D.values() for rs in v.values() for r in rs)
NROWS = sum(len(rs) for v in D.values() for rs in v.values())

# ---- named numbers for the prose
NUM = {"rows": f"{NROWS:,}", "salsa_v": RUN["versions"]["salsa"], "adapton_v": RUN["versions"]["adapton-rs"]}
for n in SIZES:
    t = f"n{n // 1000}k"
    for s in SYS:
        p = PICK[(s, n)]; a = "a" if s == "adapton" else "s"
        NUM[f"{t}_{a}_fast"] = str(p["fastest_repair"]); NUM[f"{t}_{a}_soon"] = str(p["soonest_crossover"])
        for k in sorted({r["K"] for r in D[(s, n)]["k"]}):
            for d in ("one", "all"):
                c = cell(D[(s, n)]["k"], k, d)
                if c:
                    q = f"{t}_{a}{k}_{d}"
                    NUM[q + "_rep"] = ms(c["repair"]); NUM[q + "_first"] = ms(c["build"]); NUM[q + "_cross"] = cr(c["cross"]); NUM[q + "_over"] = f"{c['over']:.2f}"
        for k in p["ks"]:
            for d in ("one", "all"):
                c = cell(D[(s, n)]["d"], k, d)
                if c:
                    q = f"{t}_{a}{k}_{d}"
                    NUM[q + "_mem"] = kib(c["mem"]); NUM[q + "_xlazy"] = cr(c["cross_lazy"]); NUM[q + "_lazy"] = ms(c["plazy"])
        for k in sorted({r["K"] for r in D[(s, n)]["k"]}):
            us = [u for r in D[(s, n)]["k"] if r["K"] == k and r["frac"] == "all" for u in r["stream_us"]]
            if us: NUM[f"{t}_{a}{k}_all_min"] = ms(min(us) / 1e3); NUM[f"{t}_{a}{k}_all_max"] = ms(max(us) / 1e3)
            c1, c2 = cell(D[(s, n)]["k"], k, "one"), cell(D[(s, n)]["k"], k, "all")
            if c1: NUM[f"{t}_{a}{k}_one_pernode"] = f"{c1['build'] * 1000 / (2 * n / 2 ** k):.0f} µs"
    NUM[f"{t}_plain"] = ms(st.median(r["plain"] for s in SYS for r in D[(s, n)]["d"]) / 1e3)

for n in SIZES:
    t = f"n{n // 1000}k"
    for k in sorted({r["K"] for r in D[("adapton", n)]["k"]}):
        NUM[f"{t}_chunks{k}"] = f"{n / 2 ** k:,.0f}"
        ca, cs = cell(D[("adapton", n)]["k"], k, "one"), cell(D[("salsa", n)]["k"], k, "one")
        if ca and cs: NUM[f"{t}_ratio{k}_one"] = f"{ca['repair'] / cs['repair']:.1f}"
        ca, cs = cell(D[("adapton", n)]["k"], k, "all"), cell(D[("salsa", n)]["k"], k, "all")
        if ca and cs: NUM[f"{t}_ratio{k}_all"] = f"{cs['repair'] / ca['repair']:.1f}"
KS = sorted({r["K"] for r in D[("adapton", SIZES[-1])]["k"]})
NUM["kfall"] = f"{2 ** (KS[-1] - KS[0]):,}"; NUM["kmin"] = str(KS[0]); NUM["kmax"] = str(KS[-1])
# section 4's figures: the whole output's repair against K; one round's repairs, removal by removal
K_DATA = {(s, n): [(k, cell(D[(s, n)]["k"], k, "all")["repair"]) for k in KS if cell(D[(s, n)]["k"], k, "all")] for s in SYS for n in SIZES}
SPREAD_K = 12
SPREAD = {s: [u / 1e3 for r in D[(s, SIZES[-1])]["k"] if r["K"] == SPREAD_K and r["frac"] == "all" and r["round"] == 0 for u in r["stream_us"]] for s in SYS}

# ---- the summary tables, from the CI's data
def tab_same_k(n, k, num):
    body = []
    for d in ("one", "frac:0.25", "all"):
        ca, cs = cell(D[("adapton", n)]["k"] + D[("adapton", n)]["d"], k, d), cell(D[("salsa", n)]["k"] + D[("salsa", n)]["d"], k, d)
        if not ca or not cs: continue
        lab = {"one": "#one", "all": "#all"}[d] if d in ("one", "all") else "#fraction " + d.split(":")[1]
        body.append([f"<b>{lab}</b>", f"{ca['elems']:,.0f}", ms(ca["build"]), ms(cs["build"]), ms(ca["repair"]), ms(cs["repair"]), f"<b>{cs['repair'] / ca['repair']:.1f}×</b>", kib(ca["mem"]), kib(cs["mem"])])
    return table(["demand", "elements held", "first run, adapton-rs", "first run, salsa", "repair, adapton-rs", "repair, salsa", "salsa ÷ adapton-rs, repair", "memory an edit, adapton-rs", "memory an edit, salsa"], body,
                 f"The same level for both, K = {k}, {n:,} elements: the first run, a repair (median over the kept removals and rounds), and resident memory’s growth an edit. Medians over every run at this level in the CI’s data (K sweep and demand sweep).", num)
def tab_tuned(num):
    body = []
    for n in SIZES:
        for s in SYS:
            p = PICK[(s, n)]; k = p["fastest_repair"]
            o, a = cell(D[(s, n)]["d"], k, "one"), cell(D[(s, n)]["d"], k, "all")
            if not o or not a: continue
            body.append([f"{n:,}", NAME[s], f"{k}" + (f" (soonest: {p['soonest_crossover']})" if p["soonest_crossover"] != k else ""), ms(o["build"]), ms(a["build"]), ms(o["repair"]), ms(a["repair"]), cr(o["cross"]), cr(a["cross"]), cr(o["cross_lazy"]), cr(a["cross_lazy"])])
    return table(["elements", "system", "K, its fastest repair", "first run, #one", "first run, #all", "repair, #one", "repair, #all", "crossover vs array sort, #one", "crossover vs array sort, #all", "crossover vs lazy sort, #one", "crossover vs lazy sort, #all"], body,
                 "Each system at the level that repairs fastest for it (its own K sweep, report 88’s criterion with the whole output demanded): the crossovers against the array plain sort and against the lazy plain sort to the same prefix, both from scratch after each edit.", num)

# ---- the CI's figures, inline, with their hover data
ci_html = open(os.path.join(CI, "index.html")).read()
FIGS = {m.group(1): m.group(0) for m in re.finditer(r'<figure id="figure-\d+">.*?\((cross-n\d+-[a-z0-9.]+\.svg)\).*?</figure>', ci_html, re.S)}
nfig = [0]
def nf():
    nfig[0] += 1; return nfig[0]
def fig(name, cap):
    f = FIGS.get(name)
    if not f: return f"<p><b>Figure missing from the CI’s run: {E(name)}.</b></p>"
    n = nf()
    f = re.sub(r'<figure id="figure-\d+">', f'<figure id="figure-{n}">', f, count=1)
    return re.sub(r"<figcaption>.*?</figcaption>", f"<figcaption>Figure {n}. {E(cap)} Made by the CI ({REPO_NAME} run {RUN_ID}, <code>{E(name)}</code>); hover a point for its numbers.</figcaption>", f, count=1, flags=re.S)

# ---- a rerun beside the report's own data (095/ci-rerun): adapton-rs's reports.yml at 50,000, 100,000 and 200,000 elements,
# today's crate (Matthew, 2026-12-13: "additional cross-over comparison plots for 50k and 200k")
RCI = os.path.join(HERE, "ci-rerun")
HAS_R = os.path.exists(os.path.join(RCI, "index.html"))
if HAS_R:
    r_html = open(os.path.join(RCI, "index.html")).read()
    RRUN = json.load(open(os.path.join(RCI, "data", "run.json"))); RRUN_ID = open(os.path.join(RCI, "RUN")).read().strip()
    RREPO = open(os.path.join(RCI, "REPO")).read().strip()
    FIGS_R = {m.group(1): m.group(0) for m in re.finditer(r'<figure id="figure-\d+">.*?\((cross-n\d+-[a-z0-9.]+\.svg)\).*?</figure>', r_html, re.S)}
    # each size's table of the two levels, as the CI printed it: the rows at each system's fastest-repairing K, #one and #all
    R_ROWS = {}
    for cap, t in re.findall(r'<p[^>]*class="tcap"[^>]*>(.*?)</p>\s*<div class="wrap"><table>(.*?)</table>', r_html, re.S):
        mm = re.search(r"([\d,]+) elements, each system at its two levels", re.sub("<[^>]+>", "", cap))
        if not mm: continue
        n = int(mm.group(1).replace(",", ""))
        for row in re.findall(r"<tr>(.*?)</tr>", t, re.S):
            c = [html.unescape(re.sub("<[^>]+>", "", x)).strip() for x in re.findall(r"<t[dh]>(.*?)</t[dh]>", row, re.S)]
            if len(c) > 12 and c[2] in ("#one", "#all"):
                sysn = "adapton" if c[0] == "adapton-rs" else c[0]
                if int(c[1]) == RRUN["picked"][f"{sysn}-{n}"]["fastest_repair"]:
                    R_ROWS[(n, c[0], c[2])] = c
def fig_r(name, cap):
    f = FIGS_R.get(name)
    if not f: return f"<p><b>Figure missing from the rerun: {E(name)}.</b></p>"
    n = nf()
    f = re.sub(r'<figure id="figure-\d+">', f'<figure id="figure-{n}">', f, count=1)
    return re.sub(r"<figcaption>.*?</figcaption>", f"<figcaption>Figure {n}. {E(cap)} Made by the CI ({RREPO} run {RRUN_ID}, adapton-rs {RRUN['versions']['adapton-rs']}, <code>{E(name)}</code>); hover a point for its numbers.</figcaption>", f, count=1, flags=re.S)
def tab_rerun(num):
    body = []
    for n in RRUN["sizes"]:
        for d in ("#one", "#all"):
            a, sa = R_ROWS.get((n, "adapton-rs", d)), R_ROWS.get((n, "salsa", d))
            if not a or not sa: continue
            body.append([f"{n:,}", d, f"{a[1]} / {sa[1]}", a[6], sa[6], a[10], sa[10], a[11], sa[11]])
    return table(["elements", "demand", "K, adapton-rs / salsa", "repair, adapton-rs", "repair, salsa", "crossover vs array sort, adapton-rs", "crossover vs array sort, salsa",
                  "crossover vs lazy sort, adapton-rs", "crossover vs lazy sort, salsa"], body,
                 f"The rerun ({RREPO} run {RRUN_ID}, adapton-rs {RRUN['versions']['adapton-rs']}, salsa {RRUN['versions']['salsa']}): each system at its fastest-repairing K at each size; the repair is the median over the kept removals and rounds, as the CI printed it.", num)

TEXT = json.load(open(os.path.join(HERE, "data", "text.json"))) if os.path.exists(os.path.join(HERE, "data", "text.json")) else {}
def T(k):
    v = TEXT.get(k, "<p><b>Being written.</b></p>")
    miss = [m for m in re.findall(r"\{\{(\w+)\}\}", v) if m not in NUM]
    if miss: raise SystemExit(f"text {k}: no number for {miss}")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: NUM[m.group(1)], v)

def src(path, start, end):
    """a listing from report95's source at the measured commit: from the line matching `start` to the one matching `end`"""
    s = subprocess.run(["git", "-C", SRC_GIT, "show", f"{RUN['sha']}:{SRC_PREFIX}{path}"], capture_output=True, text=True).stdout.split("\n")
    i = next(j for j, l in enumerate(s) if re.search(start, l)); e = next(j for j in range(i, len(s)) if re.search(end, s[j]))
    return "\n".join(s[i:e + 1])
L_SALSA = src("src/salsa_sort.rs", r"^/// The rest of a merge, run when something forces it", r"^fn merge_from")
L_SALSA2 = src("src/salsa_sort.rs", r"^        if !acc.is_empty\(\) && e.2 >= k \* LEVEL_UNIT", r"^        }$")
MODEL = table(["", "adapton-rs", "salsa"], [
    ["an input", "a cell, named: <code>cell(name, v)</code>; edited by <code>put</code>", "an input struct’s field; edited by a setter on <code>&amp;mut db</code>, which starts a new revision"],
    ["a computation", "a thunk: a function pointer and its arguments, <b>named</b>; <code>memo(name, f, args)</code>", "a tracked function, keyed by its arguments (interned together), or by a salsa struct"],
    ["identity across runs", "the name: a thunk put again under its name with equal arguments is kept, with its result", "the key: equal arguments are the same memo; a tracked struct’s identity fields act like a name"],
    ["after an edit", "<b>push then pull</b>: the edit marks the edges that observed the old value, up through their forcers; a later force repairs marked edges, in order", "<b>pull only</b>: the revision advances; a later call verifies its memo’s inputs (red-green), re-executing what changed"],
    ["early cutoff", "an edge records the value it saw; a repair that recomputes an equal value realigns its readers", "backdating: a re-executed function whose value is equal keeps its old changed-at revision"],
    ["allocation", "allocation edges, marked and checked (since 0.1.1)", "a tracked struct is created inside a function and matched across runs by its identity"],
    ["skipping whole subgraphs", "no", "durability: a function that read only high-durability inputs skips verification when only low ones changed"],
    ["forgetting", "nothing is collected yet", "LRU or SIEVE eviction per function; interned values collected after unused revisions, unless immortal"],
    ["threads", "one, a thread-local engine", "parallel queries; the database is <code>Sync</code>"],
], "The two systems, part by part.", 1)
TESTS = table(["guess", "what fits it so far", "what would test it"], [
    ["4.1: at small demands adapton-rs pays at the edit and per node, salsa at neither", f"the first chunk’s repair ratio grows as chunks shrink (adapton-rs ÷ salsa, 100,000: {NUM['n100k_ratio12_one']} at K = 12, {NUM['n100k_ratio8_one']} at K = 8, {NUM['n100k_ratio6_one']} at K = 6)",
     "count marks, edges walked and re-runs per repair; profile adapton-rs’s <code>signal</code> and <code>clean</code>"],
    ["4.2: at the whole output the salsa port re-runs every rest ahead of the edit, its keys being new", "salsa’s repair barely falls with K, grows with the input, and swings with the removal (figures 10 and 11)",
     "log each removal’s position in the output against its repair; count salsa’s re-executions; port the rests to tracked structs named by symbol"],
    ["4.3: adapton-rs’s bookkeeping costs more per node, salsa’s interning more per element", "first runs: adapton-rs far behind at small chunks, ahead at the whole output with big ones",
     "first-run time per node against K; a salsa key that hashes a chunk’s name, not its elements"],
    ["4.4: salsa’s memory per edit is its new keys", "salsa’s memory an edit is larger for the whole output than for the first chunk",
     "the tracked-struct port’s memory; memory against the removal’s position"],
], "Section 4’s guesses, what fits them, and what would test them.", 5)

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 095 · Rust, incremental computation · 2026-12-12, revised {updated} MST · <span class="wip">work in progress</span> · ^ticket(1047), after <a href="../094/">report 094</a></p>
<h1>{TITLE}</h1>
<h2 id="abstract">Abstract</h2>
{T("abstract")}
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#intro">Introduction: the challenge, and two ways to meet it</a></li>
<li>2. <a href="#background">Background</a><ol style="list-style: none"><li>2.1 <a href="#bg-adapton">adapton-rs: names and a demanded computation graph</a></li><li>2.2 <a href="#bg-salsa">salsa: revisions and red-green checking</a></li><li>2.3 <a href="#bg-compare">Compared: what the designs predict</a></li></ol></li>
<li>3. <a href="#experiments">Experiments</a><ol style="list-style: none"><li>3.1 <a href="#setup">Setup</a></li><li>3.2 <a href="#tuning">Each system’s own level</a></li><li>3.3 <a href="#crossovers">Crossovers, at 50,000 and 100,000 elements</a>{'; <a href="#crossovers-rerun">measured again, to 200,000</a>' if HAS_R else ''}</li><li>3.4 <a href="#same-k">The same level for both</a></li><li>3.5 <a href="#memory">Memory</a></li><li>3.6 <a href="#correctness">What checking every result found</a></li><li>3.7 <a href="#summary">Summary</a></li></ol></li>
<li>4. <a href="#why">Why the systems differ: some speculation</a><ol style="list-style: none"><li>4.1 <a href="#why-small">Small demands: nothing paid at the edit</a></li><li>4.2 <a href="#why-whole">The whole output: names, not checking</a></li><li>4.3 <a href="#why-first">First runs: bookkeeping per node and hashing per chunk</a></li><li>4.4 <a href="#why-memory">Memory: the same keys again</a></li><li>4.5 <a href="#why-test">What would settle it</a></li></ol></li>
<li>5. <a href="#improve">What adapton-rs should take from this</a></li>
<li>6. <a href="#conclusion">Conclusion and next steps</a></li>
<li>Appendix A. <a href="#appendix-a">Measuring it again</a></li>
</ol>
<h2 id="intro">1. Introduction: the challenge, and two ways to meet it</h2>
{T("intro")}
{T("intro2")}
<h2 id="background">2. Background</h2>
{T("bg")}
<h3 id="bg-adapton">2.1 adapton-rs: names and a demanded computation graph</h3>
{T("bg_adapton")}
{ill095.fig_dcg(nf())}
{T("bg_adapton2")}
{ill095.fig_adapton_edit(nf())}
{T("bg_adapton3")}
<h3 id="bg-salsa">2.2 salsa: revisions and red-green checking</h3>
{T("bg_salsa")}
{ill095.fig_salsa_edit(nf())}
{T("bg_salsa2")}
<h3 id="bg-compare">2.3 Compared: what the designs predict</h3>
{T("bg_compare")}
{MODEL}
{T("bg_compare2")}
{ill095.fig_work(nf())}
{T("bg_compare3")}
{ill095.fig_names(nf())}
{T("bg_compare4")}
<h2 id="experiments">3. Experiments</h2>
<h3 id="setup">3.1 Setup</h3>
{T("setup")}
<p>The rest of a merge in salsa: an interned key, and the tracked function of it that the consumer calls when it reaches the end of a chunk (<a href="{REPO}/blob/{RUN['sha']}/{SRC_PREFIX}src/salsa_sort.rs">src/salsa_sort.rs</a>):</p>
<pre class="code" data-lang="rust">{E(L_SALSA)}</pre>
<p>and where a merge hands the rest over, when the next element starts a chunk:</p>
<pre class="code" data-lang="rust">{E(L_SALSA2)}</pre>
{T("setup2")}
<h3 id="tuning">3.2 Each system’s own level</h3>
{T("tuning")}
{tab_tuned(2)}
<h3 id="crossovers">3.3 Crossovers, at 50,000 and 100,000 elements</h3>
{T("crossovers")}
{fig("cross-n50000-one.svg", "50,000 elements, the first chunk demanded.")}
{fig("cross-n50000-all.svg", "50,000 elements, the whole output demanded.")}
{fig("cross-n100000-one.svg", "100,000 elements, the first chunk demanded.")}
{fig("cross-n100000-all.svg", "100,000 elements, the whole output demanded.")}
{(chr(10).join([chr(60) + 'h4 id="crossovers-rerun"' + chr(62) + "Measured again, at 50,000 and 200,000 elements" + chr(60) + "/h4" + chr(62), T("crossovers_rerun"),
    fig_r("cross-n50000-one.svg", "The rerun: 50,000 elements, the first chunk demanded."), fig_r("cross-n50000-all.svg", "The rerun: 50,000 elements, the whole output demanded."),
    fig_r("cross-n200000-one.svg", "The rerun: 200,000 elements, the first chunk demanded."), fig_r("cross-n200000-all.svg", "The rerun: 200,000 elements, the whole output demanded."),
    tab_rerun("R"), T("crossovers_rerun2")])) if HAS_R else ""}
<h3 id="same-k">3.4 The same level for both</h3>
{T("same_k")}
{tab_same_k(SIZES[-1], 12, 3)}
{tab_same_k(SIZES[0], 8, 4)}
<h3 id="memory">3.5 Memory</h3>
{T("memory")}
<h3 id="correctness">3.6 What checking every result found</h3>
{T("correctness")}
<h3 id="summary">3.7 Summary</h3>
{T("summary")}
<h2 id="why">4. Why the systems differ: some speculation</h2>
{T("why")}
<h3 id="why-small">4.1 Small demands: nothing paid at the edit</h3>
{T("why_small")}
<h3 id="why-whole">4.2 The whole output: names, not checking</h3>
{T("why_whole")}
{ill095.fig_k(nf(), K_DATA, f"{REPO_NAME} run {RUN_ID}")}
{T("why_whole2")}
{ill095.fig_spread(nf(), SPREAD, SPREAD_K, SIZES[-1], f"{REPO_NAME} run {RUN_ID}")}
{T("why_whole3")}
<h3 id="why-first">4.3 First runs: bookkeeping per node and hashing per chunk</h3>
{T("why_first")}
<h3 id="why-memory">4.4 Memory: the same keys again</h3>
{T("why_memory")}
<h3 id="why-test">4.5 What would settle it</h3>
{T("why_test")}
{TESTS}
<h2 id="improve">5. What adapton-rs should take from this</h2>
{T("improve")}
<h2 id="conclusion">6. Conclusion and next steps</h2>
{T("conclusion")}
<h2 id="appendix-a">Appendix A. Measuring it again</h2>
{T("appendix")}
{table(["", ""], [["data and figures", f'<a href="{REPO}/actions/runs/{RUN_ID}">{REPO_NAME} run {RUN_ID}</a>' + (', published at <a href="https://adapton.github.io/report95/">adapton.github.io/report95</a>' if REPO_NAME == "Adapton/report95" else "")], ["code", f'<a href="{REPO}/commit/{RUN["sha"]}"><code>{RUN["sha"][:10]}</code></a>; salsa {E(RUN["versions"]["salsa"])}, adapton-rs {E(RUN["versions"]["adapton-rs"])}'], ["runner", E(RUN.get("machine", ""))], ["rounds", f"{RUN['rounds']} rounds of {RUN['count']} kept removals"], ["results checked", f"{NROWS:,} rows, every result compared with a sort from scratch: " + ("all right" if ALL_OK else "<b>NOT ALL RIGHT</b>")]], "Where the numbers come from.", 6)}
</main></body>'''

G92 = open(os.path.join(ROOT, "092", "gen092.py")).read()
EXTRA = G92[G92.index('EXTRA = """') + 11: G92.index('"""', G92.index('EXTRA = """') + 11)]
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
BUBBLE = open(os.path.join(ROOT, "091", "gen091.py")).read()
BUBBLE = BUBBLE[BUBBLE.index('BUBBLE = """') + 12: BUBBLE.index('</script>"""') + 9]
CI_CSS = ci_html[ci_html.index(".viz {"): ci_html.index("</style>")] if ".viz {" in ci_html else ""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + "\npre.code { overflow-x: auto; max-width: 100%; } .wrap { overflow-x: auto; max-width: 100%; }\n</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))

# the series card's thumbnail: a repair of the whole output at each system's tuned level, both sizes
os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
vals = {(s, n): cell(D[(s, n)]["d"], PICK[(s, n)]["fastest_repair"], "all")["repair"] for s in SYS for n in SIZES}
hi = max(vals.values())
bars = []
for i, n in enumerate(SIZES):
    for j, s in enumerate(SYS):
        h = vals[(s, n)] / hi * 110; x = 40 + i * 140 + j * 50
        bars.append(f'<rect x="{x}" y="{180 - h:.0f}" width="40" height="{h:.0f}" rx="3" fill="{"#2563eb" if s == "adapton" else "#c2410c"}"/>')
th = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200"><style>.bg{fill:#fff}.t{font:700 15px system-ui,sans-serif;fill:#1f2328}.m{font:10px system-ui,sans-serif;fill:#5b6470}'
      '@media (prefers-color-scheme: dark){.bg{fill:#16181d}.t{fill:#e8e6e3}.m{fill:#a2a9b3}}</style><rect class="bg" width="320" height="200"/>'
      '<text class="t" x="16" y="28">salsa and adapton-rs</text><text class="m" x="16" y="44">a lazy incremental merge sort: repairs, 50k and 100k</text>' + "".join(bars) + "</svg>\n")
for n_ in ("thumb.svg", "thumb-light.svg", "thumb-dark.svg"): open(os.path.join(HERE, "img", n_), "w").write(th)
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
json.dump({"title": TITLE, "blurb": BLURB, "builds": {"adapton-rs": RUN["versions"]["adapton-rs"], "salsa": RUN["versions"]["salsa"]}, "runs": f"{REPO_NAME} run {RUN_ID}",
           "files": ["gen095.py", "fetch095.py", "data/text.json", "ci/"]}, open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1)
print("wrote 095/index.html;", updated, f"{NROWS} rows,", "all right" if ALL_OK else "NOT ALL RIGHT", f"; {len(FIGS)} CI figures")
