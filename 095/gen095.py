#!/usr/bin/env python3
"""^report(95): an incremental, lazy merge sort in salsa and in adapton-rs (^ticket(1047)). Matthew, 2026-12-12: "as report
95 --- please do a WIP one about salsa (rust system for incremental computing) vs our adapton-rs crate. let's have this
report drive how we improve our crate"; "let's have report 95 contrast these systems along the challenge of 'incremental
mergeSort' that is lazy"; "CI and automated scripts generate the plots we discuss; our actual report 95 will have
discussion that reflects the data today, and isn't included in CI output directly".

Revised 2026-12-15 (Matthew: "moving old data into appendix, and replacing with new data, and re-read to bottom to fit
new data, and integrate the story"; "Place the new numbers into the same figure and table numbers as the old numbers"),
after adapton-rs's engine was rebuilt (Adapton/adapton-rs#6) and reviewed for speed (#7). The data:

  095/ci-v4    Adapton/adapton-rs's reports.yml on adapton-rs 0.2.0: the main body, under the first numbers;
  095/ci       Adapton/report95's run, the report's first data (adapton-rs 0.1.3): appendix B only, under new numbers;
  095/ci-rerun the rerun of 2026-12-13 (adapton-rs 0.1.5, to 200,000 elements): appendix B only;
  095/data/listtree-*   adapton-consensus's bench-listtree run: section 5, the merge sort on the list tree.

The functions below read the run that `bind` last bound, so appendix B is built with the first run bound and the main
body with the new one. Every number in the prose (data/text.json) is a {{name}} computed here (data/numbers.json lists them)."""
import datetime, html, json, math, os, re, statistics as st, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "096"))
import ill095
from ill096 import plot
ADA, SAL = ill095.ADA, ill095.SAL
E = lambda s: html.escape(str(s), quote=True)
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
TITLE = "An Incremental, Lazy Merge Sort in Salsa and in adapton-rs"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json"))).get("095", "")
SYS = ("adapton", "salsa"); NAME = {"adapton": "adapton-rs", "salsa": "salsa"}
NEW_DIR, OLD_DIR, RERUN_DIR = "ci-v4", "ci", "ci-rerun"
SPREAD_K = 12

def bind(dirname):
    """point the data functions at one fetched run (095/<dirname>)"""
    global CI, REPO_NAME, REPO, SRC_PREFIX, SRC_GIT, RUN, RUN_ID, SIZES, D, PICK, ALL_OK, NROWS, ci_html, FIGS, KS, K_DATA, SPREAD, VER, WHERE
    CI = os.path.join(HERE, dirname)
    # (the repository the data came from: Adapton/report95, or Adapton/adapton-rs's tools/report95 for a run on a later crate)
    REPO_NAME = open(os.path.join(CI, "REPO")).read().strip() if os.path.exists(os.path.join(CI, "REPO")) else "Adapton/report95"
    REPO = "https://github.com/" + REPO_NAME
    SRC_PREFIX = "tools/report95/" if REPO_NAME == "Adapton/adapton-rs" else ""
    SRC_GIT = os.path.expanduser("~/adapton-rs" if REPO_NAME == "Adapton/adapton-rs" else "~/report95")
    RUN = json.load(open(os.path.join(CI, "data", "run.json")))
    RUN_ID = open(os.path.join(CI, "RUN")).read().strip()
    SIZES = RUN["sizes"]; VER = RUN["versions"]
    WHERE = f"{REPO_NAME} run {RUN_ID}, adapton-rs {VER['adapton-rs']}, salsa {VER['salsa']}"
    D = {(s, n): {"k": rows(f"ksweep-{s}-n{n}.jsonl"), "d": rows(f"demand-{s}-n{n}.jsonl")} for s in SYS for n in SIZES}
    PICK = {(s, n): RUN["picked"][f"{s}-{n}"] for s in SYS for n in SIZES}
    ALL_OK = all(r["ok"] for v in D.values() for rs in v.values() for r in rs)
    NROWS = sum(len(rs) for v in D.values() for rs in v.values())
    ci_html = open(os.path.join(CI, "index.html")).read()
    FIGS = {m.group(1): m.group(0) for m in re.finditer(r'<figure id="figure-\d+">.*?\((cross-n\d+-[a-z0-9.]+\.svg)\).*?</figure>', ci_html, re.S)}
    KS = sorted({r["K"] for r in D[("adapton", SIZES[-1])]["k"]})
    # section 4's figures: the whole output's repair against K; one round's repairs, removal by removal
    K_DATA = {(s, n): [(k, cell(D[(s, n)]["k"], k, "all")["repair"]) for k in KS if cell(D[(s, n)]["k"], k, "all")] for s in SYS for n in SIZES}
    SPREAD = {s: [u / 1e3 for r in D[(s, SIZES[-1])]["k"] if r["K"] == SPREAD_K and r["frac"] == "all" and r["round"] == 0 for u in r["stream_us"]] for s in SYS}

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
    # how far one cell's rounds stand apart: the largest round's median repair less the smallest's, over the median
    rr = [st.median(r["stream_us"]) for r in rs]
    c["spread"] = (max(rr) - min(rr)) / st.median(rr) if len(rr) > 1 else None
    return c
def ms(x): return "—" if x is None else (f"{x:,.0f} ms" if x >= 100 else f"{x:.1f} ms" if x >= 1 else f"{x * 1000:.0f} µs")
def cr(x): return "never" if x is None else "at once" if x <= 0 else f"{x:.2f}"
def kib(x): return f"{x:,.0f} KiB"
def pct(v): return "0%" if round(100 * v) == 0 else f"{100 * v:+.0f}%".replace("-", "−")
def times(v): return f"{v:.1f}" if v < 10 else f"{v:.0f}"
def klist(ks):
    ks = [str(k) for k in ks]
    return "no level" if not ks else "K = " + (ks[0] if len(ks) == 1 else ", ".join(ks[:-1]) + " and " + ks[-1])
def table(head, body, label, n):
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {label}</p><div class="wrap"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"]
    for r in body: t.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return "".join(t) + "</table></div>"

EVEN = 0.10   # two medians within 10% of each other are called even (the rounds of one cell stand a few percent apart: noise_*)
def numbers():
    """the bound run's named numbers for the prose (strings), and the raw values behind those the two runs are compared by"""
    N = {"rows": f"{NROWS:,}", "salsa_v": VER["salsa"], "adapton_v": VER["adapton-rs"], "run": RUN_ID, "repo": REPO_NAME, "sha": RUN["sha"][:10], "when": RUN["when"][:10],
         "machine": RUN.get("machine", "").split(",")[0], "when_mst": (datetime.datetime.strptime(RUN["when"], "%Y-%m-%d %H:%M UTC") - datetime.timedelta(hours=7)).strftime("%Y-%m-%d"), "rounds": str(RUN["rounds"]), "count": str(RUN["count"])}
    R = {}
    spreads = []
    for n in SIZES:
        t = f"n{n // 1000}k"
        ksn = sorted({r["K"] for r in D[("adapton", n)]["k"]})
        for s in SYS:
            p = PICK[(s, n)]; a = "a" if s == "adapton" else "s"
            N[f"{t}_{a}_fast"] = str(p["fastest_repair"]); N[f"{t}_{a}_soon"] = str(p["soonest_crossover"])
            for k in ksn:
                for d in ("one", "all"):
                    c = cell(D[(s, n)]["k"], k, d)
                    if c:
                        q = f"{t}_{a}{k}_{d}"
                        N[q + "_rep"] = ms(c["repair"]); N[q + "_first"] = ms(c["build"]); N[q + "_cross"] = cr(c["cross"]); N[q + "_over"] = f"{c['over']:.2f}"
                        R[q + "_rep"] = c["repair"]; R[q + "_first"] = c["build"]
                        if c["spread"] is not None: spreads.append(c["spread"])
                    cp = cell(D[(s, n)]["k"] + D[(s, n)]["d"], k, d)       # pooled with the demand sweep, as tables 3 and 4
                    if cp: N[f"{t}_{a}{k}_{d}_pmem"] = kib(cp["mem"]); R[f"{t}_{a}{k}_{d}_pmem"] = cp["mem"]
            for k in p["ks"]:
                for d in ("one", "frac:0.25", "all"):
                    c = cell(D[(s, n)]["d"], k, d)
                    if c:
                        q = f"{t}_{a}{k}_{d.replace('frac:0.25', 'quarter')}"
                        N[q + "_mem"] = kib(c["mem"]); N[q + "_xlazy"] = cr(c["cross_lazy"]); N[q + "_lazy"] = ms(c["plazy"])
                        N[q + "_drep"] = ms(c["repair"]); N[q + "_dcross"] = cr(c["cross"])
            # each system at its own fastest-repairing level (its demand sweep there, as table 2)
            kb = p["fastest_repair"]
            for d in ("one", "frac:0.25", "all"):
                c = cell(D[(s, n)]["d"], kb, d)
                if not c: continue
                q = f"{t}_{a}_best_{d.replace('frac:0.25', 'quarter')}"
                N[q + "_rep"] = ms(c["repair"]); N[q + "_first"] = ms(c["build"]); N[q + "_cross"] = cr(c["cross"]); N[q + "_xlazy"] = cr(c["cross_lazy"]); N[q + "_mem"] = kib(c["mem"]); N[q + "_over"] = f"{c['over']:.2f}"
                R[q + "_rep"] = c["repair"]; R[q + "_first"] = c["build"]; R[q + "_mem"] = c["mem"]
            # ... and at its soonest-paying level
            ksn_ = p["soonest_crossover"]
            for d in ("one", "all"):
                c = cell(D[(s, n)]["d"], ksn_, d)
                if c: q = f"{t}_{a}_soon_{d}"; N[q + "_rep"] = ms(c["repair"]); N[q + "_first"] = ms(c["build"]); N[q + "_cross"] = cr(c["cross"]); N[q + "_xlazy"] = cr(c["cross_lazy"])
            for k in ksn:
                us_ = [u for r in D[(s, n)]["k"] if r["K"] == k and r["frac"] == "all" for u in r["stream_us"]]
                if us_: N[f"{t}_{a}{k}_all_min"] = ms(min(us_) / 1e3); N[f"{t}_{a}{k}_all_max"] = ms(max(us_) / 1e3); N[f"{t}_{a}{k}_all_swing"] = times(max(us_) / min(us_))
                c1 = cell(D[(s, n)]["k"], k, "one")
                if c1: N[f"{t}_{a}{k}_one_pernode"] = f"{c1['build'] * 1000 / (2 * n / 2 ** k):.0f} µs"
        N[f"{t}_plain"] = ms(st.median(r["plain"] for s in SYS for r in D[(s, n)]["d"]) / 1e3); R[f"{t}_plain"] = st.median(r["plain"] for s in SYS for r in D[(s, n)]["d"]) / 1e3
        wins = {(what, d, w): [] for what in ("rep", "first") for d in ("one", "all") for w in ("a", "even", "s")}
        for k in ksn:
            N[f"{t}_chunks{k}"] = f"{n / 2 ** k:,.0f}"
            for d in ("one", "all"):
                ca, cs = cell(D[("adapton", n)]["k"], k, d), cell(D[("salsa", n)]["k"], k, d)
                if not ca or not cs: continue
                N[f"{t}_ratio{k}_{d}"] = times(ca["repair"] / cs["repair"]) if d == "one" else times(cs["repair"] / ca["repair"])    # (as first published: adapton ÷ salsa at #one, salsa ÷ adapton at #all)
                N[f"{t}_sa{k}_{d}"] = times(cs["repair"] / ca["repair"]); R[f"{t}_sa{k}_{d}"] = cs["repair"] / ca["repair"]            # salsa ÷ adapton-rs, a repair
                N[f"{t}_as{k}_{d}"] = times(ca["repair"] / cs["repair"])                                                            # adapton-rs ÷ salsa, a repair
                N[f"{t}_fsa{k}_{d}"] = f"{cs['build'] / ca['build']:.2f}"                                                           # salsa ÷ adapton-rs, the first run
                for what, v in (("rep", cs["repair"] / ca["repair"]), ("first", cs["build"] / ca["build"])):
                    wins[(what, d, "a" if v > 1 + EVEN else "s" if v < 1 / (1 + EVEN) else "even")].append(k)
        for (what, d, w), ks_ in wins.items(): N[f"{t}_{what}_{d}_{w}_ks"] = klist(ks_)
        for d in ("one", "all"):
            xs = [R[f"{t}_sa{k}_{d}"] for k in ksn if f"{t}_sa{k}_{d}" in R]
            N[f"{t}_sa_{d}_lo"] = times(min(xs)); N[f"{t}_sa_{d}_hi"] = times(max(xs))
        # each at its own level: salsa ÷ adapton-rs
        for d in ("one", "all"):
            v = R[f"{t}_s_best_{d}_rep"] / R[f"{t}_a_best_{d}_rep"]; R[f"{t}_best_ratio_{d}"] = v; N[f"{t}_best_ratio_{d}"] = times(v)
            N[f"{t}_best_mem_ratio_{d}"] = times(R[f"{t}_s_best_{d}_mem"] / R[f"{t}_a_best_{d}_mem"])
            # the edits after which adapton-rs's total (first run + repairs) is under salsa's, each at its own level
            fa, fs_, ra, rs_ = R[f"{t}_a_best_{d}_first"], R[f"{t}_s_best_{d}_first"], R[f"{t}_a_best_{d}_rep"], R[f"{t}_s_best_{d}_rep"]
            N[f"{t}_pass_{d}"] = "from the start" if fa <= fs_ and ra <= rs_ else f"after {(fa - fs_) / (rs_ - ra):.1f} edits" if rs_ > ra and fa > fs_ else "never"
        for k in ksn:
            for d in ("one", "all"):
                a_, s_ = R.get(f"{t}_a{k}_{d}_pmem"), R.get(f"{t}_s{k}_{d}_pmem")
                if a_ and s_: N[f"{t}_mem_ratio{k}_{d}"] = times(s_ / a_)
    N["kfall"] = f"{2 ** (KS[-1] - KS[0]):,}"; N["kmin"] = str(KS[0]); N["kmax"] = str(KS[-1])
    N["noise_med"] = f"{100 * st.median(spreads):.0f}%"; N["noise_max"] = f"{100 * max(spreads):.0f}%"; N["noise_n"] = str(len(spreads))
    N["even"] = f"{100 * EVEN:.0f}%"
    return N, R
def tuned():
    """each system at its fastest-repairing level, from its demand sweep there: {(system, size, demand): (K, cell)}"""
    return {(s, n, d): (PICK[(s, n)]["fastest_repair"], cell(D[(s, n)]["d"], PICK[(s, n)]["fastest_repair"], d)) for s in SYS for n in SIZES for d in ("one", "all")}
def kreps():
    return {(s, n, k, d): cell(D[(s, n)]["k"], k, d) for s in SYS for n in SIZES for k in KS for d in ("one", "all") if cell(D[(s, n)]["k"], k, d)}

# ---- the summary tables, from the bound run's data
def tab_same_k(n, k, num, pre="", post=""):
    body = []
    for d in ("one", "frac:0.25", "all"):
        ca, cs = cell(D[("adapton", n)]["k"] + D[("adapton", n)]["d"], k, d), cell(D[("salsa", n)]["k"] + D[("salsa", n)]["d"], k, d)
        if not ca or not cs: continue
        lab = {"one": "#one", "all": "#all"}[d] if d in ("one", "all") else "#fraction " + d.split(":")[1]
        body.append([f"<b>{lab}</b>", f"{ca['elems']:,.0f}", ms(ca["build"]), ms(cs["build"]), ms(ca["repair"]), ms(cs["repair"]), f"<b>{cs['repair'] / ca['repair']:.1f}×</b>", kib(ca["mem"]), kib(cs["mem"])])
    return table(["demand", "elements held", "first run, adapton-rs", "first run, salsa", "repair, adapton-rs", "repair, salsa", "salsa ÷ adapton-rs, repair", "memory an edit, adapton-rs", "memory an edit, salsa"], body,
                 f"{pre}The same level for both, K = {k}, {n:,} elements: the first run, a repair (median over the kept removals and rounds), and resident memory’s growth an edit. Medians over every run at this level in the CI’s data (K sweep and demand sweep); {WHERE}.{post}", num)
def tab_tuned(num, pre="", post=""):
    body = []
    for n in SIZES:
        for s in SYS:
            p = PICK[(s, n)]; k = p["fastest_repair"]
            o, a = cell(D[(s, n)]["d"], k, "one"), cell(D[(s, n)]["d"], k, "all")
            if not o or not a: continue
            body.append([f"{n:,}", NAME[s], f"{k}" + (f" (soonest: {p['soonest_crossover']})" if p["soonest_crossover"] != k else ""), ms(o["build"]), ms(a["build"]), ms(o["repair"]), ms(a["repair"]), cr(o["cross"]), cr(a["cross"]), cr(o["cross_lazy"]), cr(a["cross_lazy"])])
    return table(["elements", "system", "K, its fastest repair", "first run, #one", "first run, #all", "repair, #one", "repair, #all", "crossover vs array sort, #one", "crossover vs array sort, #all", "crossover vs lazy sort, #one", "crossover vs lazy sort, #all"], body,
                 f"{pre}Each system at the level that repairs fastest for it (its own K sweep, report 88’s criterion with the whole output demanded): the crossovers against the array plain sort and against the lazy plain sort to the same prefix, both from scratch after each edit; {WHERE}.{post}", num)
def tab_prov(num, pre=""):
    return table(["", ""], [["data and figures", f'<a href="{REPO}/actions/runs/{RUN_ID}">{REPO_NAME} run {RUN_ID}</a>' + (', published at <a href="https://adapton.github.io/report95/">adapton.github.io/report95</a>' if REPO_NAME == "Adapton/report95" else "")],
                            ["code", f'<a href="{REPO}/commit/{RUN["sha"]}"><code>{RUN["sha"][:10]}</code></a>; salsa {E(VER["salsa"])}, adapton-rs {E(VER["adapton-rs"])}'], ["runner", E(RUN.get("machine", ""))], ["when", E(RUN["when"])],
                            ["rounds", f"{RUN['rounds']} rounds of {RUN['count']} kept removals"],
                            ["results checked", f"{NROWS:,} rows, every result compared with a sort from scratch: " + ("all right" if ALL_OK else "<b>NOT ALL RIGHT</b>")]], f"{pre}Where the numbers come from.", num)

# ---- the CI's figures, inline, with their hover data
def fig(name, cap, n, pre=""):
    f = FIGS.get(name)
    if not f: return f"<p><b>Figure missing from the CI’s run: {E(name)}.</b></p>"
    f = re.sub(r'<figure id="figure-\d+">', f'<figure id="figure-{n}">', f, count=1)
    return re.sub(r"<figcaption>.*?</figcaption>", lambda _: f"<figcaption>Figure {n}. {E(pre)}{E(cap)} Total time against the number of edits: each system’s line starts at its first run and rises by a repair per edit, at its own fastest-repairing K; each dashed line rises by a whole sort per edit. "
                  f"Made by the CI ({WHERE}, <code>{E(name)}</code>); hover a point for its numbers.</figcaption>", f, count=1, flags=re.S)
def cross_name(n, d): return f"cross-n{n}-{d}.svg"

# ---- the numbers: the main body keeps the first published ones; appendix B's follow them
F = dict(dcg=1, edit=2, salsa=3, work=4, names=5, c50one=6, c50all=7, c100one=8, c100all=9, moved_one=10, moved_all=11, q50=12, q100=13, k=14, spread=15, lt_spans=16, lt_cross=17)
APP_F = dict(c50one=18, c50all=19, c100one=20, c100all=21, r50one=22, r50all=23, r200one=24, r200all=25, k=26, spread=27)
WAS_F = dict(c50one=6, c50all=7, c100one=8, c100all=9, r50one=10, r50all=11, r200one=12, r200all=13, k=14, spread=15)
TB = dict(model=1, tuned=2, runs="R", same_a=3, same_b=4, tests=5, prov=6, lt_spans=7, lt_cross=8)
APP_T = dict(moved=9, tuned=10, same_a=11, same_b=12, rerun=13, tests=14, prov=15)
WAS_T = dict(tuned=2, same_a=3, same_b=4, rerun="R", tests=5, prov=6)
OLD_PRE = "As first published, on adapton-rs 0.1.3, before Adapton/adapton-rs#6 and #7. "

# ---- the first published run, bound: appendix B's figures and tables under their new numbers
bind(OLD_DIR)
OLD, OLD_RAW = numbers()
OLD_TUNED, OLD_KREP, OLD_WHERE, OLD_SIZES = tuned(), kreps(), WHERE, list(SIZES)
OLD_TESTS = table(["guess", "what fitted it then", "what would test it"], [
    ["4.1: at small demands adapton-rs pays at the edit and per node, salsa at neither", f"the first chunk’s repair ratio grew as chunks shrank (adapton-rs ÷ salsa, 100,000: {OLD['n100k_ratio12_one']} at K = 12, {OLD['n100k_ratio8_one']} at K = 8, {OLD['n100k_ratio6_one']} at K = 6)",
     "count marks, edges walked and re-runs per repair; profile adapton-rs’s <code>signal</code> and <code>clean</code>"],
    ["4.2: at the whole output the salsa port re-runs every rest ahead of the edit, its keys being new", f"salsa’s repair barely fell with K, grew with the input, and swung with the removal (Figures {APP_F['k']} and {APP_F['spread']})",
     "log each removal’s position in the output against its repair; count salsa’s re-executions; port the rests to tracked structs named by symbol"],
    ["4.3: adapton-rs’s bookkeeping costs more per node, salsa’s interning more per element", "first runs: adapton-rs far behind at small chunks, ahead at the whole output with big ones",
     "first-run time per node against K; a salsa key that hashes a chunk’s name, not its elements"],
    ["4.4: salsa’s memory per edit is its new keys", "salsa’s memory an edit was larger for the whole output than for the first chunk",
     "the tracked-struct port’s memory; memory against the removal’s position"],
], OLD_PRE + f"Section 4’s guesses as they stood, what fitted them, and what would test them. The main body’s Table {TB['tests']} says what became of each.", APP_T["tests"])
OLD_HTML = dict(
    tuned=tab_tuned(APP_T["tuned"], OLD_PRE), same_a=tab_same_k(SIZES[-1], 12, APP_T["same_a"], OLD_PRE), same_b=tab_same_k(SIZES[0], 8, APP_T["same_b"], OLD_PRE), prov=tab_prov(APP_T["prov"], OLD_PRE),
    c50one=fig(cross_name(SIZES[0], "one"), f"{SIZES[0]:,} elements, the first chunk demanded.", APP_F["c50one"], OLD_PRE), c50all=fig(cross_name(SIZES[0], "all"), f"{SIZES[0]:,} elements, the whole output demanded.", APP_F["c50all"], OLD_PRE),
    c100one=fig(cross_name(SIZES[-1], "one"), f"{SIZES[-1]:,} elements, the first chunk demanded.", APP_F["c100one"], OLD_PRE), c100all=fig(cross_name(SIZES[-1], "all"), f"{SIZES[-1]:,} elements, the whole output demanded.", APP_F["c100all"], OLD_PRE),
    k=ill095.fig_k(APP_F["k"], K_DATA, WHERE + "; as first published, before Adapton/adapton-rs#6 and #7"),
    spread=ill095.fig_spread(APP_F["spread"], SPREAD, SPREAD_K, SIZES[-1], WHERE + "; as first published, before Adapton/adapton-rs#6 and #7"))

# ---- the rerun of 2026-12-13 (095/ci-rerun): adapton-rs's reports.yml at 50,000, 100,000 and 200,000 elements on
# adapton-rs 0.1.5 (Matthew, 2026-12-13: "additional cross-over comparison plots for 50k and 200k"); appendix B too
bind(RERUN_DIR)
RR, RR_RAW = numbers()
RR_PRE = f"As first published: the rerun of 2026-12-13, on adapton-rs {VER['adapton-rs']}, before Adapton/adapton-rs#6 and #7. "
def tab_rerun(num):
    body = []
    T_ = tuned()
    for n in SIZES:
        for d in ("one", "all"):
            (ka, a), (ks_, s) = T_[("adapton", n, d)], T_[("salsa", n, d)]
            body.append([f"{n:,}", "#" + d, f"{ka} / {ks_}", ms(a["repair"]), ms(s["repair"]), cr(a["cross"]), cr(s["cross"]), cr(a["cross_lazy"]), cr(s["cross_lazy"])])
    return table(["elements", "demand", "K, adapton-rs / salsa", "repair, adapton-rs", "repair, salsa", "crossover vs array sort, adapton-rs", "crossover vs array sort, salsa",
                  "crossover vs lazy sort, adapton-rs", "crossover vs lazy sort, salsa"], body,
                 f"{RR_PRE}Each system at its fastest-repairing K at each size; the repair is the median over the kept removals and rounds; {WHERE}.", num)
RR_HTML = dict(
    r50one=fig(cross_name(SIZES[0], "one"), f"{SIZES[0]:,} elements, the first chunk demanded.", APP_F["r50one"], RR_PRE), r50all=fig(cross_name(SIZES[0], "all"), f"{SIZES[0]:,} elements, the whole output demanded.", APP_F["r50all"], RR_PRE),
    r200one=fig(cross_name(SIZES[-1], "one"), f"{SIZES[-1]:,} elements, the first chunk demanded.", APP_F["r200one"], RR_PRE), r200all=fig(cross_name(SIZES[-1], "all"), f"{SIZES[-1]:,} elements, the whole output demanded.", APP_F["r200all"], RR_PRE),
    tab=tab_rerun(APP_T["rerun"]))
RR["where"] = WHERE

# ---- the main body: the new run bound
bind(NEW_DIR)
NUM, RAW = numbers()
NEW_TUNED, NEW_KREP = tuned(), kreps()
assert SIZES == OLD_SIZES, "the two runs measure different sizes: the figures and tables that share numbers would not match"
NUMALL = dict(NUM)
NUMALL.update({"old_" + k: v for k, v in OLD.items()}); NUMALL.update({"rr_" + k: v for k, v in RR.items()})
NUMALL.update({"F_" + k: str(v) for k, v in F.items()}); NUMALL.update({"AF_" + k: str(v) for k, v in APP_F.items()})
NUMALL.update({"T_" + k: str(v) for k, v in TB.items()}); NUMALL.update({"AT_" + k: str(v) for k, v in APP_T.items()})
# the two runs against each other: x_ how many times faster the new run is; p_ its change in percent
for q in RAW:
    if q in OLD_RAW and OLD_RAW[q] and RAW[q]:
        NUMALL["x_" + q] = times(OLD_RAW[q] / RAW[q]); NUMALL["p_" + q] = pct(RAW[q] / OLD_RAW[q] - 1)
def moves(pat, kpred=lambda k: True):
    out = []
    for q in RAW:
        m = re.fullmatch(pat, q)
        if m and q in OLD_RAW and kpred(int(m.group(1))): out.append(RAW[q] / OLD_RAW[q] - 1)
    return out
for tag, pat in (("salsa_rep", r"n\d+k_s(\d+)_(?:one|all)_rep"), ("salsa_first", r"n\d+k_s(\d+)_(?:one|all)_first")):
    m = moves(pat); NUMALL[f"x_{tag}_lo"] = pct(min(m)); NUMALL[f"x_{tag}_hi"] = pct(max(m)); NUMALL[f"x_{tag}_med"] = pct(st.median(m)); NUMALL[f"x_{tag}_n"] = str(len(m))
m = moves(r"n\d+k_a(\d+)_(?:one|all)_rep", lambda k: k >= 12); NUMALL["x_a_big_lo"] = pct(min(m)); NUMALL["x_a_big_hi"] = pct(max(m)); NUMALL["x_a_big_med"] = pct(st.median(m))
m = moves(r"n\d+k_s(\d+)_(?:one|all)_rep", lambda k: k >= 12); NUMALL["x_s_big_lo"] = pct(min(m)); NUMALL["x_s_big_hi"] = pct(max(m)); NUMALL["x_s_big_med"] = pct(st.median(m))
m = [1 / (1 + v) for v in moves(r"n\d+k_a(\d+)_(?:one|all)_rep", lambda k: k <= 8)]; NUMALL["x_a_small_lo"] = times(min(m)); NUMALL["x_a_small_hi"] = times(max(m))
m = [1 / (1 + v) for v in moves(r"n\d+k_a(\d+)_(?:one|all)_first", lambda k: k <= 8)]; NUMALL["x_a_small_first_lo"] = times(min(m)); NUMALL["x_a_small_first_hi"] = times(max(m))
m = moves(r"n\d+k_a(\d+)_(?:one|all)_first", lambda k: k >= 12); NUMALL["x_a_big_first_lo"] = pct(min(m)); NUMALL["x_a_big_first_hi"] = pct(max(m))
m = [RAW[q] / OLD_RAW[q] - 1 for q in RAW if q.endswith("_plain")]; NUMALL["x_plain_abs"] = "under 1%" if max(abs(v) for v in m) < 0.01 else f"{100 * max(abs(v) for v in m):.0f}%"
NUMALL.update({"old_run_date": OLD["when_mst"], "new_run_date": NUM["when_mst"], "rerun_date": RR["when_mst"]})

def fig_moved(num, d):
    """a repair against K at the largest size, both runs: what the rebuild moved, and what it did not"""
    n = SIZES[-1]; ser = []
    for s, col in (("adapton", ADA), ("salsa", SAL)):
        for KR, lab, dash in ((OLD_KREP, f"{NAME[s]}{' ' + OLD['adapton_v'] if s == 'adapton' else ''}, first published", "6 4"), (NEW_KREP, f"{NAME[s]}{' ' + NUM['adapton_v'] if s == 'adapton' else ''}, this run", "")):
            pts = []
            for k in KS:
                c = KR.get((s, n, k, d))
                if not c: continue
                o, w = OLD_KREP.get((s, n, k, d)), NEW_KREP.get((s, n, k, d))
                pts.append((k, c["repair"], f"first published {ms(o['repair'])}, this run {ms(w['repair'])}: {pct(w['repair'] / o['repair'] - 1)}" if o and w else ""))
            ser.append((lab, col, dash, pts))
    what = "the first chunk demanded" if d == "one" else "the whole output demanded"
    return plot(num, f"A repair against K, {what}, {n:,} elements, both runs", ser, "K (a chunk holds about 2^K elements)", f"a repair, {what} (log)",
                f"What moved between the two runs: a repair with {what}, against the chunk level K, {n:,} elements, log scale. Dashed: the run first published ({OLD_WHERE}). "
                f"Solid: this run ({WHERE}). Each point is the median over {RUN['count']} kept removals in each of {RUN['rounds']} rounds. The two runs were on different runners of one model, "
                f"so read a system’s two lines against each other only where they stand far apart. Hover a point for both runs’ numbers.",
                ylog=True, xticks=KS, xfmt=lambda k: f"K = {k}", H=380, legend_right=250)
def tab_runs(num):
    body = []
    for n in SIZES:
        for d in ("one", "all"):
            for s in SYS:
                (ko, o), (kn, w) = OLD_TUNED[(s, n, d)], NEW_TUNED[(s, n, d)]
                body.append([f"{n:,}", "#" + d, NAME[s], f"{ko} → {kn}", ms(o["repair"]), f"<b>{ms(w['repair'])}</b>", pct(w["repair"] / o["repair"] - 1), ms(o["build"]), f"<b>{ms(w['build'])}</b>",
                             f"{cr(o['cross'])} → <b>{cr(w['cross'])}</b>", f"{cr(o['cross_lazy'])} → <b>{cr(w['cross_lazy'])}</b>"])
    return table(["elements", "demand", "system", "K, its fastest repair: then → now", "repair, first published", "repair, this run", "change", "first run, first published", "first run, this run",
                  "crossover vs array sort: then → now", "crossover vs lazy sort: then → now"], body,
                 f"The two runs side by side, each system at its own fastest-repairing K in each run: first published ({OLD_WHERE}) and this run ({WHERE}). Different runners of one model, one run each: "
                 f"salsa’s rows, on unchanged code, show how far a number moves between them. As first published this table held the rerun of 2026-12-13, now Table {APP_T['rerun']} in appendix B.", num)

# ---- section 5: the merge sort on the list tree (adapton-consensus's bench-listtree run), its Rust rows
LT_RUN = "49692694630"
LT_DIR = os.path.join(HERE, "data", f"listtree-{LT_RUN}")
LT = json.load(open(os.path.join(LT_DIR, "summary.json")))
LT_ROWS = [json.loads(l) for l in open(os.path.join(LT_DIR, "bench.jsonl")) if l.startswith("{")]
LT_META = json.load(open(os.path.join(LT_DIR, "meta.json"))) if os.path.exists(os.path.join(LT_DIR, "meta.json")) else {}
LT_RS = LT_META.get("adapton_rs", "")[:10]; LT_WHERE = f"adapton-consensus run {LT_RUN}" + (f", adapton-rs <code>{LT_RS}</code>" if LT_RS else "")
LT_SIZES = sorted(set(r["n"] for r in LT)); LT_KS = sorted(set(r["k"] for r in LT_ROWS)); LT_K = LT_KS[0]
assert len(LT_KS) == 1, "the list-tree bench measured more than one K: the count-stack plot must choose one"
LT_ROUNDS = len(set(r["round"] for r in LT_ROWS if r["run"] == "bench"))
LT_EDITS = max(sum(1 for r in LT_ROWS if r["run"] == "counts" and r["impl"] == "rust" and r["mode"] == "sort-tree" and r["n"] == n and r["step"] != "first") for n in LT_SIZES)
CNAMES = ("puts", "gets", "forces", "misses", "reevals", "reuses")
CNAME = {"puts": "puts", "gets": "gets", "forces": "forces", "misses": "misses", "reevals": "re-evaluations", "reuses": "reuses"}
CCOL = {"puts": "#3d7be0", "gets": "#1aa39a", "forces": "#7b5cd6", "misses": "#d98b2b", "reevals": "#d0457a", "reuses": "#8a8f98"}
LMODE = {"tree": "the preparation step, edits on the tree", "list": "the preparation step, edits on the list", "sort-tree": "the merge sort, edits on the tree", "sort-list": "the merge sort, edits on the list"}
def lt(mode, n, impl="rust"): return next(r for r in LT if r["mode"] == mode and r["impl"] == impl and r["n"] == n)
def lt_first(r): return (r["inputTree_us"] + r["outputTree_us"]) / 1e3      # ms
def lt_step(r): return (r["edit_us"] + r["repair_us"]) / 1e3                # ms: an edit and its repair
def lt_native(r): return None if r["native_sort_us"] is None else r["native_sort_us"] / 1e3
def lt_total(r, which="counts"): return sum(r[which][c] for c in CNAMES)
def lt_cross(r):
    """the fewest edits after which Adapton's total (its first run, then an edit and a repair per edit) is no more than
    the native sort's (a sort of the input to start, and again after every edit); None if it never is"""
    nat, first, step = lt_native(r), lt_first(r), lt_step(r)
    if first <= nat: return 0
    return math.ceil((first - nat) / (nat - step)) if nat > step else None
# Rust and OCaml count the same: every step of the counting runs, counter for counter
_ck = lambda r: (r["mode"], r["n"], r["step"])
_ca = {_ck(r): tuple(r[c] for c in CNAMES) for r in LT_ROWS if r["run"] == "counts" and r["impl"] == "ocaml"}
_cb = {_ck(r): tuple(r[c] for c in CNAMES) for r in LT_ROWS if r["run"] == "counts" and r["impl"] == "rust"}
LT_SAME = sum(_ca[k] == _cb.get(k) for k in _ca); LT_TOT = len(_ca)
def us(x): return "—" if x is None else ms(x)
def g2(v): return f"{v:,.0f}" if v >= 100 or v == int(v) else f"{v:,.1f}"
def _svg(f): return f[f.index("<svg"): f.index("</svg>") + 6]

def fig_lt_spans(num):
    """the timed spans against size, adapton-rs, beside Rust's native sort"""
    def series(what):
        ser = []
        for mode, col, dash, lab in (("sort-tree", ADA, "", "the merge sort, tree edits"), ("sort-list", ADA, "3 3", "the merge sort, list edits"), ("tree", "#1aa39a", "", "the preparation step, tree edits"), ("list", "#1aa39a", "3 3", "the preparation step, list edits")):
            pts = []
            for n in LT_SIZES:
                r = lt(mode, n); v = lt_step(r) if what == "step" else lt_first(r); nat = lt_native(lt("sort-tree", n))
                pts.append((n, v, f"{nat / v:.1f}× faster than Rust’s sort of the input" if nat >= v else f"{v / nat:.1f}× slower than Rust’s sort of the input"))
            ser.append((lab, col, dash, pts))
        ser.append(("Rust’s native sort", "#707070", "8 4", [(n, lt_native(lt("sort-tree", n)), "the whole edited input sorted again") for n in LT_SIZES]))
        return ser
    a = plot("x", f"An edit and its repair against size, the list-tree program in adapton-rs, K = {LT_K}", series("step"), "elements (log scale)", "an edit and its repair (log)", "",
             xlog=True, ylog=True, xticks=LT_SIZES, xfmt=lambda n: f"{n:,}", H=340, legend_right=230)
    b = plot("x", f"The first run against size, the list-tree program in adapton-rs, K = {LT_K}", series("first"), "elements (log scale)", "the first run (log)", "",
             xlog=True, ylog=True, xticks=LT_SIZES, xfmt=lambda n: f"{n:,}", H=340, legend_right=230)
    cap = (f"Figure {num}. The list-tree program in adapton-rs, K = {LT_K} (the only K this run measured), against the input’s size, log scales; {LT_WHERE}. "
           f"(a) An edit and its repair, the spans <code>edit</code> + <code>repair</code>: blue, the merge sort; green, the treeFromList preparation step alone; solid, the edits made on the tree; dotted, on the list; "
           f"dashed grey, Rust’s own stable sort of the whole edited input. (b) The first run, the spans <code>inputTree</code> + <code>outputTree</code>, and the same native sort. "
           f"Medians over {LT_EDITS} edits (removals and replacements of one element) in each of {LT_ROUNDS} rounds, Timing mode. Not report 92’s sort and not sections 3 and 4’s bench: a different program, K, demand and baseline. Hover a point for its numbers.")
    return (f'<div id="figure-{num}"><p class="xsub">(a) An edit and its repair.</p>{_svg(a)}<p class="xsub">(b) The first run.</p>{_svg(b)}<p class="figcap">{cap}</p></div>')

def fig_lt_cross(num, tab):
    """(Matthew, 2026-12-15) the crossover plot, total time against edits, and beside it the count-stack plot: the
    engine's counts in one repair against the input's size, at one fixed K"""
    panels = []
    for n in LT_SIZES:
        r = lt("sort-tree", n); nat, first, step = lt_native(r), lt_first(r), lt_step(r)
        x = lt_cross(r)
        span = (2 * x if x else 200); stepx = max(1, span // 10); xs = list(range(0, span + 1, stepx))
        def note(e):
            d = (e + 1) * nat - (first + e * step)
            return f"{ms(d)} ahead of the native sort" if d >= 0 else f"{ms(-d)} behind the native sort"
        ser = [("native sort", "#707070", "8 4", [(e, (e + 1) * nat, "a whole sort to start, and one more per edit") for e in xs]),
               ("adapton-rs", ADA, "", [(e, first + e * step, note(e)) for e in xs])]
        p = plot("x", f"Total time against edits, adapton-rs, {n:,} elements, K = {LT_K}", ser, "edits", "total time", "", xticks=xs[::2], xfmt=lambda v: f"{v:,}", W=440, H=280, legend_right=96)
        head = (f"never ahead: an edit and its repair ({us(step)}) cost more than a sort ({us(nat)})" if x is None else "ahead from the start" if x == 0 else f"ahead after {x:,} edits")
        panels.append(f'<div class="xpanel"><div class="xt"><b>{n:,} elements:</b> {head}</div>{_svg(p)}</div>')
    stacks = []
    for mode in ("sort-tree", "sort-list"):
        run_tot = {n: 0.0 for n in LT_SIZES}; ser = []
        for c in CNAMES:
            pts = []
            for n in LT_SIZES:
                v = lt(mode, n)["counts"][c]; run_tot[n] += v
                pts.append((n, run_tot[n], f"{CNAME[c]}: {v:,.1f} in one edit and its repair"))
            ser.append((("+ " if c != "puts" else "") + CNAME[c], CCOL[c], None, pts))
        n0 = LT_SIZES[0]; t0 = run_tot[n0]
        ser.append(("O(log n)", "var(--muted)", "2 5", [(n, t0 * math.log2(n) / math.log2(n0)) for n in LT_SIZES]))
        ser.append(("O(n)", "var(--muted)", "9 5", [(n, t0 * n / n0) for n in LT_SIZES]))
        p = plot("x", f"The engine's counts in one repair against size, {LMODE[mode]}, K = {LT_K}", ser, "elements (log scale)", "counts in one edit and its repair, stacked (log)", "", xlog=True, ylog=True,
                 xticks=LT_SIZES, xfmt=lambda v: f"{v:,}", yfmt=lambda v: f"{v:,.0f}", W=440, H=330, legend_right=118)
        stacks.append(f'<div class="xpanel"><div class="xt"><b>{LMODE[mode]}, K = {LT_K}:</b> from {t0:,.0f} to {run_tot[LT_SIZES[-1]]:,.0f} counts, {n0:,} to {LT_SIZES[-1]:,} elements</div>{_svg(p)}</div>')
    cap = (f"Figure {num}. The merge sort on the list tree in adapton-rs, K = {LT_K} (the only K this run measured, so neither the K of first payoff nor the K of smallest repair by any test here); {LT_WHERE}. "
           f"(a) The crossover, one panel per size, edits on the tree: total time against the number of edits, linear scales. The native sort (dashed) sorts the input once to start and again after every edit, so its line rises by a whole sort per edit. "
           f"adapton-rs’s line starts at its first run (<code>inputTree</code> + <code>outputTree</code>) and rises by one <code>edit</code> + <code>repair</code> per edit. Where it passes under the native sort’s, the first run has paid for itself; each panel’s heading says after how many edits (Table {tab}). "
           f"A panel that never crosses is drawn to 200 edits. (b) The count-stack plot: the engine’s six counts in one edit and its repair, against the input’s size, log scales. Each line adds one counter to those below it, so the top line is the total. "
           f"Faint guides: O(log n) (dotted) and O(n) (dashed), both drawn from the smallest size’s total. Each counter is its median over the {LT_EDITS} edits, Performance mode. Hover a point for that counter alone.")
    return (f'<div id="figure-{num}"><p class="xsub">(a) The crossover: total time against edits.</p><div class="xgrid">{"".join(panels)}</div>'
            f'<p class="xsub">(b) The engine’s counts in one edit and its repair, stacked, against size (K = {LT_K}).</p><div class="xgrid">{"".join(stacks)}</div><p class="figcap">{cap}</p></div>')

def tab_lt_spans(num):
    body = []
    for n in LT_SIZES:
        for mode in ("tree", "list", "sort-tree", "sort-list"):
            r = lt(mode, n); nat = lt_native(r)
            body.append([f"{n:,}", LMODE[mode], us(r["inputTree_us"] / 1e3), us(r["outputTree_us"] / 1e3), us(r["edit_us"] / 1e3), us(r["repair_us"] / 1e3), us(nat),
                         "—" if nat is None else f"{nat / lt_step(r):.1f}×", f"{r['peak_mb']:,.0f} MB"])
    return table(["elements", "program and edits", "inputTree", "outputTree", "edit", "repair", "Rust’s native sort", "a sort ÷ an edit and its repair", "peak memory"], body,
                 f"The list-tree program’s timed spans in adapton-rs, K = {LT_K}; {LT_WHERE}. <code>inputTree</code> and <code>outputTree</code> are the first run; "
                 f"<code>edit</code> and <code>repair</code> are medians over {LT_EDITS} edits in each of {LT_ROUNDS} rounds. The native sort is Rust’s own stable sort of the whole edited input (the merge sort’s rows only), timed after each step; "
                 f"below 1×, an edit and its repair cost more than sorting again. Peak memory is the process’s largest resident set. Timing mode.", num)

def tab_lt_cross(num, fig_):
    body = []
    for n in LT_SIZES:
        for mode in ("sort-tree", "sort-list"):
            r = lt(mode, n); x = lt_cross(r); nat, first, step = lt_native(r), lt_first(r), lt_step(r)
            body.append([f"{n:,}", "tree" if mode == "sort-tree" else "list", us(first), us(step), us(nat), "<b>never</b>" if x is None else f"<b>{x:,}</b>"]
                        + [g2(r["counts"][c]) for c in CNAMES] + [f"<b>{g2(lt_total(r))}</b>"])
    return table(["elements", "edits on", "first run", "an edit and its repair", "Rust’s native sort", "edits to break even"] + [CNAME[c] for c in CNAMES] + ["all six"], body,
                 f"The crossover of the merge sort on the list tree in adapton-rs against Rust’s native sort (Figure {fig_}a), K = {LT_K}; {LT_WHERE}. Edits to break even: the fewest edits after which adapton-rs’s total, its first run and then an edit and a repair per edit, "
                 f"is no more than the native sort’s, a sort to start and again after every edit; “never”: an edit and its repair cost more than a sort. The last seven columns are the engine’s counts in one edit and its repair (Figure {fig_}b): cells and thunks put, cell reads, thunk forces, "
                 f"thunk bodies run for want of a result, thunk bodies run again because an input changed, and forces answered from a cached result; each its median over the {LT_EDITS} edits, Performance mode. Times as in Table {TB['lt_spans']}.", num)

def lt_numbers():
    N = {"lt_run": LT_RUN, "lt_k": str(LT_K), "lt_chunk": str(2 ** LT_K), "lt_edits": str(LT_EDITS), "lt_rounds": str(LT_ROUNDS), "lt_same": f"{LT_SAME:,}", "lt_same_of": f"{LT_TOT:,}", "lt_rs_sha": LT_RS or "main",
         "lt_n_lo": f"{LT_SIZES[0]:,}", "lt_n_hi": f"{LT_SIZES[-1]:,}", "lt_n_x": f"{LT_SIZES[-1] / LT_SIZES[0]:.0f}", "lt_log_x": f"{math.log2(LT_SIZES[-1]) / math.log2(LT_SIZES[0]):.2f}",
         "lt_machine": LT_META.get("machine", "")}
    rng = lambda xs, f="{:.1f}": (f.format(min(xs)), f.format(max(xs)))
    for mode, tag in (("sort-tree", "st"), ("sort-list", "sl"), ("tree", "t"), ("list", "l")):
        rs = [lt(mode, n) for n in LT_SIZES]
        N[f"lt_{tag}_rep_lo"] = us(lt_step(rs[0])); N[f"lt_{tag}_rep_hi"] = us(lt_step(rs[-1])); N[f"lt_{tag}_rep_x"] = times(lt_step(rs[-1]) / lt_step(rs[0]))
        N[f"lt_{tag}_first_lo"] = us(lt_first(rs[0])); N[f"lt_{tag}_first_hi"] = us(lt_first(rs[-1])); N[f"lt_{tag}_peak_hi"] = f"{rs[-1]['peak_mb']:,.0f} MB"
        N[f"lt_{tag}_first_us_per_n_lo"], N[f"lt_{tag}_first_us_per_n_hi"] = rng([1000 * lt_first(r) / r["n"] for r in rs])
        for r in rs:
            N[f"lt_{tag}_rep_n{r['n'] // 1000}k"] = us(lt_step(r)); N[f"lt_{tag}_first_n{r['n'] // 1000}k"] = us(lt_first(r))
        if rs[0]["native_sort_us"] is not None:
            N[f"lt_{tag}_nat_lo"] = us(lt_native(rs[0])); N[f"lt_{tag}_nat_hi"] = us(lt_native(rs[-1]))
            N[f"lt_{tag}_speed_lo"], N[f"lt_{tag}_speed_hi"] = rng([lt_native(x) / lt_step(x) for x in rs])
            N[f"lt_{tag}_first_over_lo"], N[f"lt_{tag}_first_over_hi"] = rng([lt_first(x) / lt_native(x) for x in rs], "{:,.0f}")
            cr_ = [(lt_cross(x), x["n"]) for x in rs]
            have = [c for c, _ in cr_ if c is not None]
            N[f"lt_{tag}_cross_lo"] = f"{min(have):,}" if have else "never"; N[f"lt_{tag}_cross_hi"] = f"{max(have):,}" if have else "never"
            wins_ = [(lt_native(x) - lt_step(x)) / lt_native(x) for x in rs if lt_cross(x) is not None]
            if wins_: N[f"lt_{tag}_win_lo"] = f"{100 * min(wins_):.0f}%"; N[f"lt_{tag}_win_hi"] = f"{100 * max(wins_):.0f}%"
            N[f"lt_{tag}_never"] = " and ".join(f"{n:,}" for c, n in cr_ if c is None) or "no size"
            N[f"lt_{tag}_pays"] = ", ".join(f"{n:,}" for c, n in cr_ if c is not None) or "no size"
            for x in rs:
                N[f"lt_{tag}_cross_n{x['n'] // 1000}k"] = "never" if lt_cross(x) is None else f"{lt_cross(x):,}"; N[f"lt_{tag}_nat_n{x['n'] // 1000}k"] = us(lt_native(x))
                N[f"lt_{tag}_speed_n{x['n'] // 1000}k"] = f"{lt_native(x) / lt_step(x):.1f}"
        # the count stack: its total at the smallest and largest size, the exponent between them, the guides there
        t0, t1 = lt_total(rs[0]), lt_total(rs[-1]); n0, n1 = LT_SIZES[0], LT_SIZES[-1]
        N[f"lt_{tag}_tot_lo"] = f"{t0:,.0f}"; N[f"lt_{tag}_tot_hi"] = f"{t1:,.0f}"; N[f"lt_{tag}_tot_x"] = f"{t1 / t0:.1f}"
        N[f"lt_{tag}_rep_exp"] = f"{math.log(lt_step(rs[-1]) / lt_step(rs[0])) / math.log(n1 / n0):.2f}"
        N[f"lt_{tag}_exp"] = f"{math.log(t1 / t0) / math.log(n1 / n0):.2f}"
        N[f"lt_{tag}_log_guide"] = f"{t0 * math.log2(n1) / math.log2(n0):,.0f}"; N[f"lt_{tag}_lin_guide"] = f"{t0 * n1 / n0:,.0f}"
        N[f"lt_{tag}_first_tot_lo"] = f"{lt_total(rs[0], 'first_counts'):,.0f}"; N[f"lt_{tag}_first_tot_hi"] = f"{lt_total(rs[-1], 'first_counts'):,.0f}"
        N[f"lt_{tag}_first_per_n_lo"], N[f"lt_{tag}_first_per_n_hi"] = rng([lt_total(r, "first_counts") / r["n"] for r in rs])
        for c in CNAMES:
            for r in rs: N[f"lt_{tag}_{c}_n{r['n'] // 1000}k"] = g2(r["counts"][c])
            N[f"lt_{tag}_{c}_lo"] = g2(rs[0]["counts"][c]); N[f"lt_{tag}_{c}_hi"] = g2(rs[-1]["counts"][c]); N[f"lt_{tag}_{c}_x"] = f"{rs[-1]['counts'][c] / max(1e-9, rs[0]['counts'][c]):.1f}"
        for r in rs: N[f"lt_{tag}_tot_n{r['n'] // 1000}k"] = f"{lt_total(r):,.0f}"
        rest0, rest1 = t0 - rs[0]["counts"]["reuses"], t1 - rs[-1]["counts"]["reuses"]
        N[f"lt_{tag}_rest_lo"] = f"{rest0:,.0f}"; N[f"lt_{tag}_rest_hi"] = f"{rest1:,.0f}"; N[f"lt_{tag}_rest_x"] = f"{rest1 / rest0:.1f}"
        N[f"lt_{tag}_reuse_share_hi"] = f"{100 * rs[-1]['counts']['reuses'] / t1:.0f}%"
    return N
NUMALL.update(lt_numbers())
json.dump(NUMALL, open(os.path.join(HERE, "data", "numbers.json"), "w"), indent=1, ensure_ascii=False, sort_keys=True)

TEXT = json.load(open(os.path.join(HERE, "data", "text.json")))
USED = set()
def T(k):
    v = TEXT.get(k, "<p><b>Being written.</b></p>")
    miss = [m for m in re.findall(r"\{\{(\w+)\}\}", v) if m not in NUMALL]
    if miss: raise SystemExit(f"text {k}: no number for {miss}")
    USED.add(k)
    return re.sub(r"\{\{(\w+)\}\}", lambda m: NUMALL[m.group(1)], v)

def src(path, start, end):
    """a listing from the bench's source at the measured commit: from the line matching `start` to the one matching
    `end`. Read from 095/data/src-<commit>/ when it is there (fetched from GitHub), else from a local checkout."""
    cached = os.path.join(HERE, "data", f"src-{RUN['sha'][:10]}", os.path.basename(path))
    if os.path.exists(cached): s = open(cached).read().split("\n")
    else: s = subprocess.run(["git", "-C", SRC_GIT, "show", f"{RUN['sha']}:{SRC_PREFIX}{path}"], capture_output=True, text=True).stdout.split("\n")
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
    ["where the graph lives", f"since {NUM['adapton_v']}: a slot per name in one vector, found through one hash table by the name’s own hash; edges in a second vector, referred to by index (before: four persistent maps)", "memos in tables keyed by integer ids; each memo lists the ids it read"],
    ["skipping whole subgraphs", "no", "durability: a function that read only high-durability inputs skips verification when only low ones changed"],
    ["forgetting", "nothing is collected yet", "LRU or SIEVE eviction per function; interned values collected after unused revisions, unless immortal"],
    ["threads", "one, a thread-local engine", "parallel queries; the database is <code>Sync</code>"],
], f"The two systems, part by part (adapton-rs {NUM['adapton_v']}, salsa {NUM['salsa_v']}).", TB["model"])
TESTS = table(["guess, as first published", "what this run says", "what would still test it"], [
    ["4.1: at small demands salsa won on adapton-rs’s bookkeeping per node, not on its marking at the edit",
     f"<b>fits</b>: the rebuild changed the bookkeeping and kept the marking, and the gap closed where nodes are many (adapton-rs ÷ salsa, the first chunk, {SIZES[-1]:,}: {OLD['n100k_ratio6_one']} → {NUM['n100k_ratio6_one']} at K = 6, {OLD['n100k_ratio8_one']} → {NUM['n100k_ratio8_one']} at K = 8, {OLD['n100k_ratio12_one']} → {NUM['n100k_ratio12_one']} at K = 12)",
     "the engine’s counts per repair in this bench (it prints none); a profile of the first chunk’s repair at K = 14, where salsa is still ahead"],
    ["4.2: at the whole output the salsa port re-runs every rest ahead of the edit, its keys being new", f"<b>stands, untested</b>: salsa’s code is the same and its repairs moved {NUMALL['x_salsa_rep_lo']} to {NUMALL['x_salsa_rep_hi']} between the runs; its repair still barely falls with K and swings with the removal (Figures {F['k']} and {F['spread']})",
     "log each removal’s position in the output against its repair; count salsa’s re-executions; port the rests to tracked structs named by symbol"],
    ["4.3: adapton-rs’s bookkeeping costs more per node, salsa’s interning more per element", f"<b>the first half is gone</b>: first runs at K = 6 are even ({NUM['n100k_a6_one_first']} and {NUM['n100k_s6_one_first']}, the first chunk); <b>the second half stands</b> (K = 12, the whole output: {NUM['n100k_a12_all_first']} and {NUM['n100k_s12_all_first']})",
     "a salsa key that hashes a chunk’s name, not its elements"],
    ["4.4: salsa’s memory per edit is its new keys", f"<b>stands, untested</b>: {NUM['n100k_s12_all_pmem']} an edit for the whole output and {NUM['n100k_s12_one_pmem']} for the first chunk, K = 12, {SIZES[-1]:,}",
     "the tracked-struct port’s memory; memory against the removal’s position"],
], f"Section 4’s guesses, and what this run ({WHERE}) says of each. As first published: Table {APP_T['tests']}, in appendix B.", TB["tests"])
MOVED = table(["as first published", "now, in this appendix", "what", "its place in the main body now holds"],
              [[f"Table {WAS_T[k]}", f"Table {APP_T[k]}", w, n] for k, w, n in (
                  ("tuned", "each system at its own level", "the same, from the new run"), ("rerun", "the rerun of 2026-12-13, to 200,000 elements", "the two runs side by side"),
                  ("same_a", "the same level for both, K = 12, 100,000", "the same, from the new run"), ("same_b", "the same level for both, K = 8, 50,000", "the same, from the new run"),
                  ("tests", "section 4’s guesses", "the guesses, and what the new run says of each"), ("prov", "where the numbers came from", "the same, for the new run"))]
              + [[f"Figure {WAS_F[k]}", f"Figure {APP_F[k]}", w, n] for k, w, n in (
                  ("c50one", "crossover, 50,000, the first chunk", "the same, from the new run"), ("c50all", "crossover, 50,000, the whole output", "the same, from the new run"),
                  ("c100one", "crossover, 100,000, the first chunk", "the same, from the new run"), ("c100all", "crossover, 100,000, the whole output", "the same, from the new run"),
                  ("r50one", "the rerun: crossover, 50,000, the first chunk", "a repair against K, the first chunk, both runs"), ("r50all", "the rerun: crossover, 50,000, the whole output", "a repair against K, the whole output, both runs"),
                  ("r200one", "the rerun: crossover, 200,000, the first chunk", "crossover, 50,000, a quarter of the output, the new run"), ("r200all", "the rerun: crossover, 200,000, the whole output", "crossover, 100,000, a quarter of the output, the new run"),
                  ("k", "the whole output’s repair against K", "the same, from the new run"), ("spread", "one round’s repairs, removal by removal", "the same, from the new run"))],
              "Where the first published tables and figures went. Table 1 and Figures 1 to 5 did not move: they describe the designs, not a run (Table 1 gained a row for where the graph lives). "
              "The new run stops at 100,000 elements, so the rerun’s four figures and its table have no like-for-like successor; their old numbers now hold what the last column says.", APP_T["moved"])

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 095 · Rust, incremental computation · 2026-12-12, revised {updated} MST · <span class="wip">work in progress</span> · ^ticket(1047), after <a href="../094/">report 094</a></p>
<h1>{TITLE}</h1>
<h2 id="abstract">Abstract</h2>
{T("abstract")}
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#intro">Introduction: the challenge, and two ways to meet it</a></li>
<li>2. <a href="#background">Background</a>: the two designs, and what they predict.<ol style="list-style: none"><li>2.1 <a href="#bg-adapton">adapton-rs: names and a demanded computation graph</a></li><li>2.2 <a href="#bg-salsa">salsa: revisions and red-green checking</a></li><li>2.3 <a href="#bg-compare">Compared: what the designs predict</a></li></ol></li>
<li>3. <a href="#experiments">Experiments</a>: the new run, on adapton-rs {NUM["adapton_v"]}.<ol style="list-style: none"><li>3.1 <a href="#setup">Setup</a></li><li>3.2 <a href="#tuning">Each system’s own level</a></li><li>3.3 <a href="#crossovers">Crossovers, at 50,000 and 100,000 elements</a>; <a href="#crossovers-rerun">what moved since first publication</a></li><li>3.4 <a href="#same-k">The same level for both</a></li><li>3.5 <a href="#memory">Memory</a></li><li>3.6 <a href="#correctness">What checking every result found</a></li><li>3.7 <a href="#summary">Summary</a></li></ol></li>
<li>4. <a href="#why">Why the systems differ: the guesses, after the rebuild</a><ol style="list-style: none"><li>4.1 <a href="#why-small">Small demands: it was the bookkeeping</a></li><li>4.2 <a href="#why-whole">The whole output: names, not checking</a></li><li>4.3 <a href="#why-first">First runs: hashing per chunk</a></li><li>4.4 <a href="#why-memory">Memory: the same keys again</a></li><li>4.5 <a href="#why-test">What would settle it</a></li></ol></li>
<li>5. <a href="#listtree">The merge sort on the list tree, in adapton-rs</a>: the sort that replaced this one in the Adapton standard.<ol style="list-style: none"><li>5.1 <a href="#lt-program">The program</a></li><li>5.2 <a href="#lt-spans">Times per span</a></li><li>5.3 <a href="#lt-cross">Crossover and counts</a></li></ol></li>
<li>6. <a href="#improve">What adapton-rs took from this, and what is left</a></li>
<li>7. <a href="#conclusion">Conclusion and next steps</a></li>
<li>Appendix A. <a href="#appendix-a">Measuring it again</a></li>
<li>Appendix B. <a href="#appendix-b">As first published, before adapton-rs#6 and #7</a>: the first run’s tables and figures, and what they said.</li>
</ol>
<h2 id="intro">1. Introduction: the challenge, and two ways to meet it</h2>
{T("intro")}
{T("intro2")}
<h2 id="background">2. Background</h2>
{T("bg")}
<h3 id="bg-adapton">2.1 adapton-rs: names and a demanded computation graph</h3>
{T("bg_adapton")}
{ill095.fig_dcg(F["dcg"])}
{T("bg_adapton2")}
{ill095.fig_adapton_edit(F["edit"])}
{T("bg_adapton3")}
<h3 id="bg-salsa">2.2 salsa: revisions and red-green checking</h3>
{T("bg_salsa")}
{ill095.fig_salsa_edit(F["salsa"])}
{T("bg_salsa2")}
<h3 id="bg-compare">2.3 Compared: what the designs predict</h3>
{T("bg_compare")}
{MODEL}
{T("bg_compare2")}
{ill095.fig_work(F["work"])}
{T("bg_compare3")}
{ill095.fig_names(F["names"])}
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
{tab_tuned(TB["tuned"], post=f" As first published: Table {APP_T['tuned']}, in appendix B.")}
<h3 id="crossovers">3.3 Crossovers, at 50,000 and 100,000 elements</h3>
{T("crossovers")}
{fig(cross_name(SIZES[0], "one"), f"{SIZES[0]:,} elements, the first chunk demanded.", F["c50one"])}
{fig(cross_name(SIZES[0], "all"), f"{SIZES[0]:,} elements, the whole output demanded.", F["c50all"])}
{fig(cross_name(SIZES[-1], "one"), f"{SIZES[-1]:,} elements, the first chunk demanded.", F["c100one"])}
{fig(cross_name(SIZES[-1], "all"), f"{SIZES[-1]:,} elements, the whole output demanded.", F["c100all"])}
<h4 id="crossovers-rerun">What moved since first publication</h4>
{T("crossovers_rerun")}
{fig_moved(F["moved_one"], "one")}
{fig_moved(F["moved_all"], "all")}
{tab_runs(TB["runs"])}
{T("crossovers_rerun2")}
{fig(cross_name(SIZES[0], "frac0.25"), f"{SIZES[0]:,} elements, a quarter of the output demanded.", F["q50"])}
{fig(cross_name(SIZES[-1], "frac0.25"), f"{SIZES[-1]:,} elements, a quarter of the output demanded.", F["q100"])}
<h3 id="same-k">3.4 The same level for both</h3>
{T("same_k")}
{tab_same_k(SIZES[-1], 12, TB["same_a"], post=f" As first published: Table {APP_T['same_a']}, in appendix B.")}
{tab_same_k(SIZES[0], 8, TB["same_b"], post=f" As first published: Table {APP_T['same_b']}, in appendix B.")}
<h3 id="memory">3.5 Memory</h3>
{T("memory")}
<h3 id="correctness">3.6 What checking every result found</h3>
{T("correctness")}
<h3 id="summary">3.7 Summary</h3>
{T("summary")}
<h2 id="why">4. Why the systems differ: the guesses, after the rebuild</h2>
{T("why")}
<h3 id="why-small">4.1 Small demands: it was the bookkeeping</h3>
{T("why_small")}
<h3 id="why-whole">4.2 The whole output: names, not checking</h3>
{T("why_whole")}
{ill095.fig_k(F["k"], K_DATA, WHERE)}
{T("why_whole2")}
{ill095.fig_spread(F["spread"], SPREAD, SPREAD_K, SIZES[-1], WHERE)}
{T("why_whole3")}
<h3 id="why-first">4.3 First runs: hashing per chunk</h3>
{T("why_first")}
<h3 id="why-memory">4.4 Memory: the same keys again</h3>
{T("why_memory")}
<h3 id="why-test">4.5 What would settle it</h3>
{T("why_test")}
{TESTS}
<h2 id="listtree">5. The merge sort on the list tree, in adapton-rs</h2>
{T("lt_intro")}
<h3 id="lt-program">5.1 The program</h3>
{T("lt_program")}
<h3 id="lt-spans">5.2 Times per span</h3>
{T("lt_spans")}
{fig_lt_spans(F["lt_spans"])}
{tab_lt_spans(TB["lt_spans"])}
<h3 id="lt-cross">5.3 Crossover and counts</h3>
{T("lt_cross")}
{fig_lt_cross(F["lt_cross"], TB["lt_cross"])}
{tab_lt_cross(TB["lt_cross"], F["lt_cross"])}
{T("lt_counts")}
<h2 id="improve">6. What adapton-rs took from this, and what is left</h2>
{T("improve")}
<h2 id="conclusion">7. Conclusion and next steps</h2>
{T("conclusion")}
<h2 id="appendix-a">Appendix A. Measuring it again</h2>
{T("appendix")}
{tab_prov(TB["prov"])}
<h2 id="appendix-b">Appendix B. As first published, before adapton-rs#6 and #7</h2>
{T("old_note")}
{MOVED}
<h3 id="old-tuning">B.1 Each system’s own level</h3>
{T("old_tuning")}
{OLD_HTML["tuned"]}
<h3 id="old-crossovers">B.2 Crossovers</h3>
{T("old_crossovers")}
{OLD_HTML["c50one"]}
{OLD_HTML["c50all"]}
{OLD_HTML["c100one"]}
{OLD_HTML["c100all"]}
<h3 id="old-rerun">B.3 The rerun of 2026-12-13, to 200,000 elements</h3>
{T("old_rerun")}
{RR_HTML["r50one"]}
{RR_HTML["r50all"]}
{RR_HTML["r200one"]}
{RR_HTML["r200all"]}
{RR_HTML["tab"]}
<h3 id="old-same-k">B.4 The same level for both, and memory</h3>
{T("old_same_k")}
{OLD_HTML["same_a"]}
{OLD_HTML["same_b"]}
<h3 id="old-why">B.5 The guesses</h3>
{T("old_why")}
{OLD_HTML["k"]}
{OLD_HTML["spread"]}
{OLD_TESTS}
<h3 id="old-prov">B.6 Where its numbers came from</h3>
{OLD_HTML["prov"]}
</main></body>'''

# every figure and table number appears once; every text is used
_f = re.findall(r'id="figure-(\d+)"', body); _t = re.findall(r'id="table-(\w+)"', body)
assert sorted(_f, key=int) == [str(i) for i in range(1, 28)] and len(set(_f)) == len(_f), _f
assert sorted(t for t in _t if t != "R") == sorted(str(i) for i in range(1, 16)) and len(set(_t)) == len(_t), _t
assert "missing from" not in body, "a CI figure is missing"
unused = sorted(set(TEXT) - USED)
if unused: print("text.json keys not used:", unused)

G92 = open(os.path.join(ROOT, "092", "gen092.py")).read()
EXTRA = G92[G92.index('EXTRA = """') + 11: G92.index('"""', G92.index('EXTRA = """') + 11)]
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
BUBBLE = open(os.path.join(ROOT, "091", "gen091.py")).read()
BUBBLE = BUBBLE[BUBBLE.index('BUBBLE = """') + 12: BUBBLE.index('</script>"""') + 9]
# (a point's note, data-n, on a line of its own in the bubble: as report 96's)
BUBBLE = BUBBLE.replace("""b.hidden = false; var x""", """if (d.n) { var nl = document.createElement("div"); nl.className = "note"; nl.textContent = d.n; b.appendChild(nl); }
      b.hidden = false; var x""")
MORE = """
pre.code { overflow-x: auto; max-width: 100%; } .wrap { overflow-x: auto; max-width: 100%; }
.xgrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 0.6rem 1rem; }
.xpanel .xt { font-size: 0.9rem; color: var(--muted); }
.xpanel .xt b { color: var(--ink); font-weight: 600; }
.xsub { margin: 1rem 0 0.3rem; color: var(--muted); }
.figcap { color: var(--muted); font-size: 0.9em; margin: 6px 0 1.2rem; max-width: 80ch; }
.moved { border: 1px solid var(--line); border-left: 4px solid var(--accent); padding: 0.5rem 0.9rem; margin: 1rem 0; }
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + MORE + "</style>\n</head>\n")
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
json.dump({"title": TITLE, "blurb": BLURB, "builds": {"adapton-rs": VER["adapton-rs"], "salsa": VER["salsa"]}, "runs": f"{REPO_NAME} run {RUN_ID}",
           "first_published": {"runs": OLD_WHERE, "where": "appendix B"}, "rerun_2026_12_13": {"runs": RR["where"], "where": "appendix B"},
           "list_tree": {"runs": f"Adapton/adapton-consensus run {LT_RUN} (bench-listtree)", "K": LT_K, "sizes": LT_SIZES, "adapton_rs": LT_RS},
           "files": ["gen095.py", "ill095.py", "fetch095.py", "data/text.json", "data/numbers.json", f"{NEW_DIR}/", f"{OLD_DIR}/", f"{RERUN_DIR}/", f"data/listtree-{LT_RUN}/", f"data/src-{RUN['sha'][:10]}/"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1)
print("wrote 095/index.html;", updated, f"{NROWS} rows,", "all right" if ALL_OK else "NOT ALL RIGHT", f"; {len(FIGS)} CI figures")
