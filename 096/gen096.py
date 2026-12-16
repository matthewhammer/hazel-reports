#!/usr/bin/env python3
"""^report(96): adapton-ml (OCaml) against adapton-rs (Rust), the same incremental, demand-driven merge sort in both
(^ticket(1063)). Matthew, 2026-12-13: "please create a report that compares the OCaml version of Adapton to the Rust
version".

The measurements are adapton-ml's report96.yml (tools/report96/run.py): report 92's bench in both, on one GitHub runner,
four builds interleaved within each round (Rust; OCaml 5.2; the same OCaml binary with a 4M-word minor heap; OCaml 5.2
with flambda -O3), then a profile of each language's repairs alone. fetch096.py copies a run's artifact into 096/ci.

Revised 2026-12-15 (Matthew: "moving old data into appendix, and replacing with new data, and re-read to bottom to fit
new data, and integrate the story"; "Place the new numbers into the same figure and table numbers as the old numbers"),
after both engines changed (Adapton/adapton-ml#4, Adapton/adapton-rs#6) and the standard reached version 3:
  096/ci-new   the same workflow on both engines' new mains: the main body's Figures 3-9 and Tables 3-6;
  096/ci       the run first published: appendix B only, under new numbers;
  096/data/listtree-*   adapton-consensus's bench-listtree run: section 4, the merge sort on the list tree;
  096/data/bench-*      adapton-consensus's bench run: section 4.4.
bind(dir) binds every figure and table to one of the two report96 runs; numbers() names that run's numbers for the
prose (data/text.json, {{name}} for the new run's, {{old_name}} for the first published run's)."""
import html, json, math, os, re, statistics as st, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import ill096
from ill096 import COL, DASH, plot, bars, hbars
E = lambda s: html.escape(str(s), quote=True)
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
TITLE = "Adapton in OCaml and in Rust: the Same Work, at Different Speeds"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json"))).get("096", "")
NAME = {"rust": "Rust", "ocaml": "OCaml", "ocaml-s4M": "OCaml, 4M-word minor heap", "flambda": "OCaml, flambda -O3"}
BUILD_NO = {}
BN = lambda a: f"{BUILD_NO[a]} · {NAME[a]}"
SHORT = {"rust": "Rust", "ocaml": "OCaml", "ocaml-s4M": "OCaml 4M", "flambda": "flambda"}
SB = lambda a: f"{BUILD_NO[a]} {SHORT[a]}"
PRE = ""   # what every caption of the bound run's figures and tables starts with (appendix B's: "As first published ...")

def bind(dirname, pre=""):
    """Bind the page's data to one run of report96.yml: 096/ci (first published: the engines before
    Adapton/adapton-ml#4 and Adapton/adapton-rs#6) or 096/ci-new (both engines' new mains). Every figure and table
    below reads these globals, so appendix B is built with the old run bound and the main body with the new."""
    global CI, RUN, RUN_ID, VERS, ROWS, ARMS, SIZES, KS_N, KS, ALL_OK, SAME, TOT, PROF_RUN, PROF_NOTE, PRE
    CI = os.path.join(HERE, dirname); PRE = pre
    RUN = json.load(open(os.path.join(CI, "run.json")))
    RUN_ID = open(os.path.join(CI, "RUN")).read().strip()
    VERS = dict(l.split(" ", 1) for l in open(os.path.join(CI, "versions.txt")).read().strip().splitlines())
    ROWS = [json.loads(l) for l in open(os.path.join(CI, "runs.jsonl")) if l.startswith("{")]
    ARMS = [a["name"] for a in RUN["arms"]]
    BUILD_NO.update({a: i + 1 for i, a in enumerate(ARMS)})
    SIZES = [(n, ks) for n, ks in RUN["demand"]]
    KS_N, KS = RUN["ksweep"]
    ALL_OK = all(r.get("ok") and not r.get("wrong") for r in ROWS)
    # the same work: counts per repair equal across the builds, run for run
    SAME = TOT = 0
    for r in ROWS:
        if r["exp"] == "mem" or r["arm"] == "rust": continue
        o = next((x for x in ROWS if x["exp"] == r["exp"] and x["arm"] == "rust" and x["args"] == r["args"]), None)
        if not o: continue
        TOT += 1
        SAME += o["counts"] == r["counts"] and o["chunks"] == r["chunks"] and o["nodes"] == r["nodes"]
    PROF_RUN = open(os.path.join(CI, "PROFILE_RUN")).read().strip() if os.path.exists(os.path.join(CI, "PROFILE_RUN")) else RUN_ID
    PROF_NOTE = f"perf at 999 Hz, full call stacks, 100,000 elements, K = 12, the whole output, 600 removals; run {PROF_RUN}."

def dem(r):
    return "min" if r["args"][0] == "min" else r["args"][3]
def sel(exp, arm, n=None, k=None, d=None, rows=None):
    return [r for r in (ROWS if rows is None else rows) if r["exp"] == exp and r["arm"] == arm and (n is None or int(r["args"][1 + (r["args"][0] == "mem")]) == n)
            and (k is None or r["K"] == k) and (d is None or dem(r) == d)]
def med(xs): return st.median(xs) if xs else None
def cell(exp, arm, n, k, d, rows=None):
    rs = sel(exp, arm, n, k, d, rows)
    if not rs: return None
    rep = [u for r in rs for u in r["repair_us"]]
    c = {"build": med([r["build"] for r in rs]) / 1e3, "repair": med(rep) / 1e3, "plain": med([r["plain"] for r in rs]) / 1e3,
         "counts": [r["counts"] for r in rs], "chunks": rs[0]["chunks"], "nodes": rs[0]["nodes"], "n_rep": len(rep),
         "rep_min": min(rep) / 1e3, "rep_max": max(rep) / 1e3}
    gcs = [g for r in rs for g in r.get("gc", [])]
    if gcs:
        c["minor_words"] = med([g[0] for g in gcs]); c["promoted"] = med([g[2] for g in gcs]); c["minors"] = med([g[3] for g in gcs])
    return c
def ms(x): return "—" if x is None else (f"{x:,.0f} ms" if x >= 100 else f"{x:.1f} ms" if x >= 1 else f"{x * 1000:.0f} µs")
def rx(a, b): return "—" if not a or not b else f"{a / b:.2f}×"
def table(head, body, label, n):
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {label}</p><div class="wrap"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"]
    for r in body: t.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return "".join(t) + "</table></div>"
LAB = {"one": "#one", "frac:0.1": "#fraction 0.1", "all": "#all", "min": "minimum"}

# ---- figure: OCaml ÷ Rust against size
nf_ = [0]
def nf():
    nf_[0] += 1; return nf_[0]
def fig_ratio(num, what):
    ser = []
    for a in ARMS[1:]:
        for d, dash in (("one", ""), ("all", "")):
            pts = []
            for n, ks in SIZES:
                cr, ca = cell("demand", "rust", n, ks[0], d), cell("demand", a, n, ks[0], d)
                if cr and ca: pts.append((n, ca[what] / cr[what]))
            ser.append((f"{SB(a)}, {LAB[d]}", COL[a], DASH[a] or ("" if d == "all" else "3 3"), pts))
    w = "a repair" if what == "repair" else "the first run with a DCG"
    cap = (PRE + f"Builds 2, 3 and 4 against build 1: {w} in each OCaml build ÷ the same in Rust, against the input's size, each size at its first K, "
           f"for the first chunk (#one) and the whole output (#all); medians over every removal and round. 1.00× would be Rust's time. Run {RUN_ID}; hover a point for its numbers.")
    return plot(num, f"OCaml ÷ Rust, {w}, against size", ser, "elements (log scale)", f"OCaml ÷ Rust, {w}", cap, xlog=True,
                xticks=[n for n, _ in SIZES], xfmt=lambda n: f"{n:,}", yfmt=lambda v: f"{v:.2f}×", ymin=0, legend_right=190)

def fig_cross(num, n, k):
    """(Matthew, 2026-12-13: "let's show speedup numbers --- each language compares to itself, but the baseline OCaml sort
    compares to the baseline Rust sort"; "speedup numbers in the hover over") each point's bubble gives its speedup: a DCG
    point against its own language's plain sort after as many edits; a plain-sort point, OCaml's against Rust's"""
    ser, edits = [], list(range(0, 11))
    plain = {a: cell("demand", a, n, k, "all")["plain"] for a in ("rust", "ocaml") if cell("demand", a, n, k, "all")}
    name = {"rust": "Rust", "ocaml": "OCaml"}
    for a in ("rust", "ocaml"):
        for d in ("one", "all"):
            c = cell("demand", a, n, k, d)
            if c:
                pts = []
                for e in edits:
                    tot = c["build"] + e * c["repair"]
                    note = (f"speedup: {e * plain[a] / tot:.2f}× {name[a]}’s plain sort after {e} edit{'s' if e != 1 else ''} (per edit: {plain[a] / c['repair']:.1f}×)"
                            if e and a in plain else "the first run, before any edit")
                    pts.append((e, tot, note))
                ser.append((f"{SB(a)}, {LAB[d]}", COL[a], "" if d == "all" else "3 3", pts))
        if a in plain:
            r = plain["ocaml"] / plain["rust"] if len(plain) == 2 else None
            note = (f"OCaml’s plain sort takes {r:.2f}× Rust’s" if r else None)
            ser.append((f"{SB(a)}, plain sort", COL[a], "8 4", [(e, e * plain[a], note) for e in edits]))
    cap = (PRE + f"Builds 1 and 2, {n:,} elements, K = {k}: total time against edits. A solid or dotted line is the first run with a DCG, then a repair per edit "
           f"(the whole output, #all, or the first chunk, #one); the dashed line is the language's own plain sort after every edit. Where a language's DCG line "
           f"crosses its plain-sort line is its crossover. Hover a point for its numbers and its speedup: a DCG point’s against its own language’s plain sort "
           f"after as many edits, a plain-sort point’s OCaml against Rust. Medians from run {RUN_ID}.")
    return plot(num, f"Crossovers at {n:,} elements, K = {k}", ser, "edits", "total time (ms)", cap, xticks=[0, 2, 4, 6, 8, 10], legend_right=170)

def fig_k(num):
    ser = []
    for a in ("rust", "ocaml", "flambda"):
        for d in ("one", "all"):
            pts = [(k, cell("ksweep", a, KS_N, k, d)["repair"]) for k in KS if cell("ksweep", a, KS_N, k, d)]
            ser.append((f"{SB(a)}, {LAB[d]}", COL[a], DASH[a] or ("" if d == "all" else "3 3"), pts))
    cap = (PRE + f"Builds 1, 2 and 4, {KS_N:,} elements: a repair against the chunk level K (a chunk holds about 2<sup>K</sup> elements), for the first chunk "
           f"(dotted) and the whole output (solid); log scale. Medians over every removal and round of the K sweep, run {RUN_ID}; hover a point for its numbers.")
    return plot(num, f"Repair against K at {KS_N:,} elements", ser, "K (a chunk holds about 2^K elements)", "repair (ms, log)", cap,
                ylog=True, xticks=KS, xfmt=lambda k: f"K = {k}", legend_right=170)

def mem_growth(a, n, k, arm):
    rs = [r for r in sel("mem", a) if int(r["args"][2]) == n and r["K"] == k and r["args"][1] == arm]
    if not rs: return None
    g = []
    for r in rs:
        e = r["edits"]
        if len(e) > 1: g.append((e[-1][2] - r["rss0"]) / 1024 / len(e))
    return med(g)
def live_growth(a, n, k, arm):
    rs = [r for r in sel("mem", a) if int(r["args"][2]) == n and r["K"] == k and r["args"][1] == arm and r.get("live_words0")]
    return med([(r["live_words1"] - r["live_words0"]) * 8 / 1024 / 1024 / max(1, len(r["edits"])) for r in rs]) if rs else None

def fig_mem(num, tab=6):
    groups = []
    for n, k, arms in RUN["mem"]:
        for arm in arms:
            if arm == "plain": continue
            g = [(NAME[a], COL[a], mem_growth(a, n, k, arm)) for a in ("rust", "ocaml", "flambda")]
            if all(v is not None for _, _, v in g): groups.append((f"{n // 1000}k, {LAB.get(arm, arm)}", g))
    cap = (PRE + f"Builds 1, 2 and 4: resident memory's growth an edit over {RUN['kept']} kept removals (no scratch), at 100,000 and 1,000,000 elements, K = 12, "
           f"for the first chunk and the whole output. OCaml's live heap over the same edits is in Table {tab}. Medians over rounds, run {RUN_ID}.")
    return bars(num, "Resident memory's growth over kept edits", groups, "MB an edit", cap, yfmt=lambda v: f"{v:.2f}")

def profile(a):
    p = os.path.join(CI, f"profile-{a}.json")
    try: return json.load(open(p))
    except Exception: return None
# what each function in a repair's profile does (the profile's own groups, by name, missed OCaml's anonymous functions)
GROUPS = [
    ("the merge's loop", r"Level_tree\.loop|chunk_merge"),
    # (the comparison the leaf sort is handed is an anonymous function: flambda names it by its place, level_tree.ml:161;
    # the plain compiler numbers it, fun_1252 in the first published build and fun_1352 in the new one)
    ("the leaf sort (stable sort, its comparison)", r"Array\.loop|Array\.isortto|Array\.merge|Array\.sortto|stable_sort|level_tree\.ml:161|Level_tree\.fun_1[23]52|Array\.fill|leaf_sort|Level_tree\.(merge|insertion|sort)_\d"),
    ("calls of the comparator closure", r"caml_apply|caml_curry|nat_le"),
    ("lists made into arrays", r"List\.rev|Array\.list_length|Array\.of_list|Array\.tolist|List\.length|Level_tree\.fill|array_of_rev"),
    ("the graph (the engine, and its maps and sets)", r"Stdlib\.Map|Stdlib\.Set|Engine\.find_opt|Engine\.|im_rc|hamt"),
    ("symbols (compare, hash)", r"Symbol\.|Siphash"),
]
def groups(p):
    out = {g: 0.0 for g, _ in GROUPS}; out["other"] = 0.0
    for t in p["top"]:
        g = next((g for g, rx in GROUPS if re.search(rx, t["function"])), "other")
        out[g] += t["share"]
    out["other"] += max(0.0, 100 - sum(t["share"] for t in p["top"]))
    return [(g, v) for g, v in out.items() if v >= 0.3 or g.startswith("the graph")]
def fig_profile(num):
    panels = []
    for a in ("ocaml", "flambda"):
        p = profile(a)
        if p and p.get("in_repairs"): panels.append((f"{BN(a)} ({p['in_repairs']:,} samples)", COL[a], groups(p)))
    rp = profile("rust"); rin = rp.get("in_repairs", 0) if rp else 0
    cap = (PRE + f"Builds 2 and 4 (build 1's profile caught {'no samples' if not rin else str(rin) + (' sample' if rin == 1 else ' samples')} in its repairs): where a repair's time goes, as shares of the samples taken in the timed part of a repair (under the removal or the force "
           f"of the output; not the bench's check or the read-back), each counted for the function it was in, grouped by kind of work. {PROF_NOTE}")
    return hbars(num, "Where each build's repairs spend their time, by kind of work", panels, cap) if panels else "<p><b>The profile is missing from this run.</b></p>"


# ---- named numbers for the prose, from the bound run
def cross(c):
    return None if c["plain"] <= c["repair"] else (c["build"] - c["plain"]) / (c["plain"] - c["repair"])
def numbers():
    """(NUM, RAW): every number the prose names, as text, and the times behind some of them (ms), for comparing the
    two runs"""
    RAW = {}
    NUM = {"rows": f"{len(ROWS):,}", "run": RUN_ID, "rounds": str(RUN["rounds"]), "removals": str(RUN["removals"]), "kept": str(RUN["kept"]),
           "same": f"{SAME:,}", "same_of": f"{TOT:,}", "machine": RUN.get("machine", ""), "rustc": VERS.get("rustc", "").replace("rustc ", ""),
           "ocaml_v": VERS.get("ocaml", ""), "ml_sha": VERS.get("adapton-ml", "")[:10], "rs_sha": VERS.get("adapton-rs", "")[:10]}
    ratios = {}
    for n, ks in SIZES:
        t = f"n{n // 1000}k"
        for k in ks:
            for d in ("one", "frac:0.1", "all", "min"):
                cr = cell("demand", "rust", n, k, d)
                if not cr: continue
                q = f"{t}_k{k}_{d.replace(':', '').replace('.', '')}"
                NUM[q + "_rs_rep"] = ms(cr["repair"]); NUM[q + "_rs_first"] = ms(cr["build"])
                RAW[q + "_rs_rep"] = cr["repair"]; RAW[q + "_rs_first"] = cr["build"]
                for a in ARMS[1:]:
                    ca = cell("demand", a, n, k, d)
                    if not ca: continue
                    tag = {"ocaml": "ml", "ocaml-s4M": "s4", "flambda": "fl"}[a]
                    NUM[q + f"_{tag}_rep"] = ms(ca["repair"]); NUM[q + f"_{tag}_first"] = ms(ca["build"])
                    RAW[q + f"_{tag}_rep"] = ca["repair"]; RAW[q + f"_{tag}_first"] = ca["build"]
                    NUM[q + f"_{tag}_rx"] = rx(ca["repair"], cr["repair"]); NUM[q + f"_{tag}_fx"] = rx(ca["build"], cr["build"])
                    ratios.setdefault((a, "repair", d), []).append(ca["repair"] / cr["repair"])
                    ratios.setdefault((a, "first", d), []).append(ca["build"] / cr["build"])
        cr = cell("demand", "rust", n, ks[0], "all"); co = cell("demand", "ocaml", n, ks[0], "all")
        if cr and co:
            NUM[f"{t}_plain_rs"] = ms(cr["plain"]); NUM[f"{t}_plain_ml"] = ms(co["plain"]); NUM[f"{t}_plain_rx"] = rx(co["plain"], cr["plain"])
            RAW[f"{t}_plain_rs"] = cr["plain"]; RAW[f"{t}_plain_ml"] = co["plain"]
    for (a, what, d), xs in ratios.items():
        tag = {"ocaml": "ml", "ocaml-s4M": "s4", "flambda": "fl"}[a]
        NUM[f"{tag}_{what}_{d.replace(':', '').replace('.', '')}_lo"] = f"{min(xs):.1f}"; NUM[f"{tag}_{what}_{d.replace(':', '').replace('.', '')}_hi"] = f"{max(xs):.1f}"
        NUM[f"{tag}_{what}_{d.replace(':', '').replace('.', '')}_med"] = f"{st.median(xs):.1f}"
    for n, ks in SIZES:
        for k in ks:
            for d in ("one", "all"):
                for a, tag in (("rust", "rs"), ("ocaml", "ml"), ("ocaml-s4M", "s4")):
                    c = cell("demand", a, n, k, d)
                    if c:
                        x = cross(c); q = f"n{n // 1000}k_k{k}_{d}_{tag}"
                        # (a first run that costs less than one plain sort is ahead before any edit: 0)
                        NUM[q + "_cross"] = "never" if x is None else "0" if x <= 0 else f"{x:.2f}"; NUM[q + "_over"] = f"{c['build'] / c['plain']:.2f}"
                        if c.get("minor_words"):
                            NUM[q + "_alloc"] = f"{c['minor_words'] / 1e6:.1f}"; NUM[q + "_prom"] = f"{c['promoted'] / 1e6:.1f}"; NUM[q + "_minors"] = f"{c['minors']:.0f}"
    for k in KS:
        for d in ("one", "all"):
            cr, co = cell("ksweep", "rust", KS_N, k, d), cell("ksweep", "ocaml", KS_N, k, d)
            if cr and co:
                NUM[f"ks{k}_{d}_rs"] = ms(cr["repair"]); NUM[f"ks{k}_{d}_ml"] = ms(co["repair"]); NUM[f"ks{k}_{d}_rx"] = f"{co['repair'] / cr['repair']:.1f}×"
    for n, k, arms in RUN["mem"]:
        for arm in arms:
            for a, tag in (("rust", "rs"), ("ocaml", "ml"), ("ocaml-s4M", "s4"), ("flambda", "fl")):
                v = mem_growth(a, n, k, arm)
                if v is not None: NUM[f"mem_n{n // 1000}k_{arm}_{tag}"] = f"{v:.2f}"
            v = live_growth("ocaml", n, k, arm)
            if v is not None: NUM[f"live_n{n // 1000}k_{arm}"] = f"{v:+.2f}".replace("-", "−"); NUM[f"liveu_n{n // 1000}k_{arm}"] = f"{abs(v):.2f}"
            w = mem_growth("ocaml", n, k, arm)
            if v is not None and w: NUM[f"live_share_n{n // 1000}k_{arm}"] = f"{100 * v / w:.0f}%"
            r_ = mem_growth("rust", n, k, arm)
            if w and r_: NUM[f"mem_x_n{n // 1000}k_{arm}"] = f"{w / r_:.0f}"
    for a, tag in (("ocaml", "ml"), ("flambda", "fl")):
        pp = profile(a)
        if pp and pp.get("in_repairs"):
            for g, _ in GROUPS + [("other", "")]: NUM[f"prof_{tag}_" + re.sub(r"[^a-z]+", "_", g.split(" (")[0]).strip("_")] = "0"
            for g, v in groups(pp):
                NUM[f"prof_{tag}_" + re.sub(r"[^a-z]+", "_", g.split(" (")[0]).strip("_")] = f"{v:.0f}"
                NUM[f"prof_{tag}_" + re.sub(r"[^a-z]+", "_", g.split(" (")[0]).strip("_") + "_1"] = f"{v:.1f}"
            arr = sum(v for g, v in groups(pp) if g.split(" (")[0] in ("the merge's loop", "the leaf sort", "calls of the comparator closure", "lists made into arrays"))
            NUM[f"prof_{tag}_array"] = f"{arr:.0f}"
            NUM[f"prof_{tag}_samples"] = f"{pp['in_repairs']:,}"
            NUM[f"prof_{tag}_loop"] = f"{next((t['share'] for t in pp['top'] if 'Level_tree.loop' in t['function']), 0):.0f}"
    rp = profile("rust")
    NUM["prof_rs_samples"] = f"{rp['samples']:,}" if rp else "no"
    NUM["prof_rs_in"] = f"{rp.get('in_repairs', 0):,}" if rp else "0"
    NUM["prof_rs_in_s"] = "sample" if rp and rp.get("in_repairs") == 1 else "samples"
    # the K sweep's spread of OCaml ÷ Rust, and each cell's times, for the comparison of the two runs
    for d in ("one", "all"):
        xs = []
        for k in KS:
            cr, co = cell("ksweep", "rust", KS_N, k, d), cell("ksweep", "ocaml", KS_N, k, d)
            if cr and co:
                xs.append((co["repair"] / cr["repair"], k)); RAW[f"ks{k}_{d}_rs"] = cr["repair"]; RAW[f"ks{k}_{d}_ml"] = co["repair"]
        NUM[f"ks_{d}_lo"] = f"{min(xs)[0]:.1f}"; NUM[f"ks_{d}_hi"] = f"{max(xs)[0]:.1f}"; NUM[f"ks_{d}_hi_k"] = str(max(xs)[1]); NUM[f"ks_{d}_lo_k"] = str(min(xs)[1])
    # how far apart one build's repairs are within the run: the middle half of every repair's time over its cell's median
    sp = []
    for n, ks in SIZES:
        for k in ks:
            for a in ("rust", "ocaml"):
                rs = sel("demand", a, n, k, "all")
                rep = sorted(u for r in rs for u in r["repair_us"])
                if len(rep) >= 8:
                    q = st.quantiles(rep, n=4); sp.append((q[2] - q[0]) / st.median(rep))
    NUM["iqr_med"] = f"{100 * st.median(sp):.0f}%"
    return NUM, RAW

# ---- tables
def tab_sizes(num):
    body = []
    for n, ks in SIZES:
        k = ks[0]
        for d in ("one", "all", "min"):
            cr = cell("demand", "rust", n, k, d)
            if not cr: continue
            row = [f"{n:,}", str(k), LAB[d], ms(cr["build"]), ms(cr["repair"])]
            for a in ARMS[1:]:
                ca = cell("demand", a, n, k, d)
                row += [ms(ca["build"]) + f" ({rx(ca['build'], cr['build'])})", ms(ca["repair"]) + f" ({rx(ca['repair'], cr['repair'])})"] if ca else ["—", "—"]
            body.append(row)
    head = ["elements", "K", "demand", "first run, build 1", "repair, build 1"] + [h for a in ARMS[1:] for h in (f"first run, build {BUILD_NO[a]}", f"repair, build {BUILD_NO[a]}")]
    return table(head, body, PRE + f"Each size at its first K: the first run with a DCG and a repair (medians over every removal and round), each OCaml build with its ratio to Rust's. The {RUN['ci_run'] if 'ci_run' in RUN else 'CI'}'s demand sweep, run {RUN_ID}.", num)
def tab_plain(num):
    body = []
    for n, ks in SIZES:
        cr, co = cell("demand", "rust", n, ks[0], "all"), cell("demand", "ocaml", n, ks[0], "all")
        if cr and co: body.append([f"{n:,}", ms(cr["plain"]), ms(co["plain"]), rx(co["plain"], cr["plain"])])
    return table(["elements", "plain sort, build 1 (Rust)", "plain sort, build 2 (OCaml)", "OCaml ÷ Rust"], body,
                 PRE + f"The baseline, each language's own array merge sort from scratch (medians over every run at the size). Run {RUN_ID}.", num)
def tab_mem(num):
    body = []
    for n, k, arms in RUN["mem"]:
        for arm in arms:
            row = [f"{n:,}", str(k), LAB.get(arm, arm)]
            for a in ARMS:
                v = mem_growth(a, n, k, arm); row.append("—" if v is None else f"{v:.3f}")
            v = live_growth("ocaml", n, k, arm); row.append("—" if v is None else f"{v:.3f}")
            body.append(row)
    return table(["elements", "K", "arm"] + [f"RSS MB an edit, build {BUILD_NO[a]}" for a in ARMS] + ["OCaml live heap MB an edit, build 2"], body,
                 PRE + f"Memory over {RUN['kept']} kept removals (no scratch): resident memory's growth an edit in each build, and OCaml's live heap's (after a full major collection, outside the clock). Run {RUN_ID}.", num)
def tab_gc(num):
    body = []
    for n, ks in SIZES:
        k = ks[0]
        for d in ("one", "all"):
            co, c4 = cell("demand", "ocaml", n, k, d), cell("demand", "ocaml-s4M", n, k, d)
            if co and co.get("minor_words"):
                body.append([f"{n:,}", str(k), LAB[d], f"{co['minor_words']:,.0f}", f"{co['promoted']:,.0f}", f"{co['minors']:,.0f}",
                             f"{c4['minors']:,.0f}" if c4 and c4.get("minors") is not None else "—", rx(c4["repair"], co["repair"]) if c4 else "—"])
    return table(["elements", "K", "demand", "words allocated, a repair and its check", "words promoted, a repair and its check", "minor collections a repair, build 2", "the same, build 3", "repair, build 3 ÷ build 2"], body,
                 PRE + f"OCaml's garbage collector around a repair (medians over removals): the words allocated and promoted, the minor collections at the default minor heap (256k words) and at 4M words, and what the bigger heap does to the repair's time. "
                 f"The collector's counts are read around the repair and the bench's check of its result, so they include the check's own sort of the input, which is outside the clock. Run {RUN_ID}.", num)


# ---- numbering. The main body keeps the numbers it was first published with (Figures 1-11, Tables 1-9) and adds
# section 4's (Figures 12-13, Tables 10-12); appendix B's, the first published ones, come after them.
APP_F = {"paths": 14, "ratio_r": 15, "ratio_f": 16, "cross_a": 17, "cross_b": 18, "k": 19, "mem": 20, "profile": 21}
APP_T = {"builds": 13, "repr": 14, "sizes": 15, "plain": 16, "gc": 17, "mem": 18}
WAS_F = {"paths": 2, "ratio_r": 3, "ratio_f": 4, "cross_a": 5, "cross_b": 6, "k": 7, "mem": 8, "profile": 9}
WAS_T = {"builds": 1, "repr": 2, "sizes": 3, "plain": 4, "gc": 5, "mem": 6}

def builds_table(num, extra=""):
    t = table(["build", "what", "how"], [
        [BN("rust"), f"adapton-rs at <code>{VERS.get('adapton-rs', '')[:10]}</code>", f"rustc {E(VERS.get('rustc', '').replace('rustc ', ''))}, release profile"],
        [BN("ocaml"), f"adapton-ml at <code>{VERS.get('adapton-ml', '')[:10]}</code>", f"OCaml {E(VERS.get('ocaml', ''))}, dune's release profile (no flambda)"],
        [BN("ocaml-s4M"), "build 2's binary", "run with <code>OCAMLRUNPARAM=s=4M</code>: a minor heap of 4M words (32 MB), sixteen times the default"],
        [BN("flambda"), "adapton-ml, the same commit", f"OCaml {E(VERS.get('ocaml-flambda', '').split(' ')[0])} with flambda, <code>-O3</code>"],
    ], PRE + f"The four builds, all run on one runner ({E(RUN.get('machine', ''))}), interleaved within each round. Run {RUN_ID}.", num)
    return t.replace("</table></div>", extra + "</table></div>")
def repr_new(num):
    return table(["", "adapton-rs (Rust)", "adapton-ml (OCaml)"], [
        ["from a name to its node", "one lookup, by the symbol's own hash, finds the name's slot", "one lookup, by open addressing (each entry's hash beside it in an array of integers), finds the name's slot"],
        ["the graph", "slots and edges in two arenas, named by index; an edge is 48 bytes and holds its source's and target's slots", "objects that point at one another: a slot holds its node and the edges that read it; an edge is 8 words and points at its target's slot"],
        ["the engine's state", "changed in place", "changed in place"],
        ["a name seen before", "the symbol remembers its slot, so a get, force or put looks nothing up (since Adapton/adapton-rs#7)", "looked up again, once per operation"],
        ["a thunk that runs again", "takes up its old edges where it reads the same names in the same order", "the same"],
        ["reads at the top level", "record no edge (performance mode)", "the same"],
        ["<code>scratch</code> (undo an edit and its repair)", "runs on a copy of the engine, made in time linear in the graph", "runs on a copy of the graph, made in time linear in the graph"],
        ["a value", "<code>Rc&lt;dyn DynVal&gt;</code>: reference-counted, typed at run time by a downcast", "<code>Obj.t</code>: any OCaml value, untyped"],
        ["is it the same value?", "the type's own <code>Eq</code>, through <code>eq_dyn</code>", "OCaml's structural <code>compare</code>, which stops at physically equal parts"],
        ["a thunk", "a function pointer and its arguments", "a function (physically) and its argument"],
        ["a removed edge", "frees what it saw at once", "marked dead in its target's readers until they are compacted; drops what it saw at once (since Adapton/adapton-ml#7, section 3.7)"],
        ["memory", "freed when the last reference goes (reference counts)", "a generational garbage collector"],
        ["the sorts, the names, the levels", "the same, count for count", "the same, count for count"],
    ], f"How the two ports keep the same graph, since Adapton/adapton-ml#4 and Adapton/adapton-rs#6 (builds 1 to 4 of run {RUN_ID}). As first published: Table {APP_T['repr']}, in appendix B.", num)
def repr_old(num):
    return table(["", "adapton-rs (Rust)", "adapton-ml (OCaml)"], [
        ["the graph's maps", "im-rc's persistent hash array mapped tries (32-way nodes)", "OCaml's <code>Map</code> and <code>Set</code>: persistent balanced binary trees"],
        ["a value", "<code>Rc&lt;dyn DynVal&gt;</code>: reference-counted, typed at run time by a downcast", "<code>Obj.t</code>: any OCaml value, untyped"],
        ["is it the same value?", "the type's own <code>Eq</code>, through <code>eq_dyn</code>", "OCaml's structural <code>compare</code>, which stops at physically equal parts"],
        ["a thunk", "a function pointer and its arguments", "a function (physically) and its argument"],
        ["memory", "freed when the last reference goes (reference counts)", "a generational garbage collector"],
        ["the merge sort, the names, the levels", "the same, item for item (adapton-consensus)", "the same, item for item (adapton-consensus)"],
    ], PRE + "How the two ports kept the same graph.", num)

# ---- section 4: the merge sort on the list tree (adapton-consensus's bench-listtree run) and the standard's bench
def lt_bind(lt_run, sb_run, rs_sha, ml_sha):
    """bind section 4 to one bench-listtree run and one bench run of adapton-consensus, and the commits they pin"""
    global LT_RUN, SB_RUN, LT, LT_ROWS, LT_SIZES, LT_K, LT_ROUNDS, LT_EDITS, LT_SAME, LT_TOT, SBR, SBM, LT_RS, LT_ML
    LT_RUN, SB_RUN, LT_RS, LT_ML = lt_run, sb_run, rs_sha, ml_sha
    LT_DIR = os.path.join(HERE, "data", f"listtree-{LT_RUN}"); SB_DIR = os.path.join(HERE, "data", f"bench-{SB_RUN}")
    LT = json.load(open(os.path.join(LT_DIR, "summary.json")))
    LT_ROWS = [json.loads(l) for l in open(os.path.join(LT_DIR, "bench.jsonl")) if l.startswith("{")]
    LT_SIZES = sorted(set(r["n"] for r in LT)); LT_KS = sorted(set(r["k"] for r in LT_ROWS)); LT_K = LT_KS[0]
    assert len(LT_KS) == 1, "the list-tree bench measured more than one K: the count-stack plot must choose one"
    LT_ROUNDS = len(set(r["round"] for r in LT_ROWS if r["run"] == "bench"))
    LT_EDITS = max(sum(1 for r in LT_ROWS if r["run"] == "counts" and r["impl"] == "ocaml" and r["mode"] == "sort-tree" and r["n"] == n and r["step"] != "first") for n in LT_SIZES)
    # the two languages count the same: every step of the counting runs, counter for counter
    ck = lambda r: (r["mode"], r["n"], r["step"])
    ca = {ck(r): tuple(r[c] for c in CNAMES) for r in LT_ROWS if r["run"] == "counts" and r["impl"] == "ocaml"}
    cb = {ck(r): tuple(r[c] for c in CNAMES) for r in LT_ROWS if r["run"] == "counts" and r["impl"] == "rust"}
    LT_SAME = sum(ca[k] == cb.get(k) for k in ca); LT_TOT = len(ca)
    SBR = [json.loads(l) for l in open(os.path.join(SB_DIR, "bench.jsonl")) if l.startswith("{")]
    SBM = json.load(open(os.path.join(SB_DIR, "machine.json")))
CNAMES = ("puts", "gets", "forces", "misses", "reevals", "reuses")
CNAME = {"puts": "puts", "gets": "gets", "forces": "forces", "misses": "misses", "reevals": "re-evaluations", "reuses": "reuses"}
CCOL = {"puts": "#3d7be0", "gets": "#1aa39a", "forces": "#7b5cd6", "misses": "#d98b2b", "reevals": "#d0457a", "reuses": "#8a8f98"}
LMODE = {"tree": "the preparation step, edits on the tree", "list": "the preparation step, edits on the list", "sort-tree": "the merge sort, edits on the tree", "sort-list": "the merge sort, edits on the list"}
LIMPL = {"rust": "Rust", "ocaml": "OCaml"}
def lt(mode, impl, n): return next(r for r in LT if r["mode"] == mode and r["impl"] == impl and r["n"] == n)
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
def us(x): return "—" if x is None else ms(x)
def _svg(f): return f[f.index("<svg"): f.index("</svg>") + 6]

def fig_lt_spans(num):
    """the timed spans against size, the merge sort on the list tree, each language beside its own native sort"""
    def series(what):
        ser = []
        for impl in ("rust", "ocaml"):
            for mode, dash in (("sort-tree", ""), ("sort-list", "3 3")):
                pts = []
                for n in LT_SIZES:
                    r, o = lt(mode, impl, n), lt(mode, "rust", n)
                    v, vo = (lt_step(r), lt_step(o)) if what == "step" else (lt_first(r), lt_first(o))
                    note = (f"{v / vo:.2f}× Rust’s; " if impl == "ocaml" else "") + (f"{lt_native(r) / v:.1f}× faster than {LIMPL[impl]}’s native sort" if lt_native(r) >= v else f"{v / lt_native(r):.1f}× slower than {LIMPL[impl]}’s native sort")
                    pts.append((n, v, note))
                ser.append((f"{LIMPL[impl]}, {'tree' if mode == 'sort-tree' else 'list'} edits", COL[impl], dash, pts))
            ser.append((f"{LIMPL[impl]}, native sort", COL[impl], "8 4", [(n, lt_native(lt("sort-tree", impl, n)), "the whole edited input sorted again") for n in LT_SIZES]))
        return ser
    a = plot("x", f"An edit and its repair against size, the merge sort on the list tree, K = {LT_K}", series("step"), "elements (log scale)", "an edit and its repair (log)", "",
             xlog=True, ylog=True, xticks=LT_SIZES, xfmt=lambda n: f"{n:,}", H=340, legend_right=190)
    b = plot("x", f"The first run against size, the merge sort on the list tree, K = {LT_K}", series("first"), "elements (log scale)", "the first run (log)", "",
             xlog=True, ylog=True, xticks=LT_SIZES, xfmt=lambda n: f"{n:,}", H=340, legend_right=190)
    cap = (f"Figure {num}. The merge sort on the list tree, K = {LT_K}, in Rust and in OCaml (adapton-rs <code>{LT_RS}</code> and adapton-ml <code>{LT_ML}</code>, the commits builds 1 and 2 are made from, in adapton-consensus’s drivers), "
           f"against the input’s size, log scales. (a) An edit and its repair, the spans <code>edit</code> + <code>repair</code>: solid, the edits made on the tree; dotted, on the list; dashed, the language’s own native sort of the whole edited input. "
           f"(b) The first run, the spans <code>inputTree</code> + <code>outputTree</code>, and the same native sorts. Medians over {LT_EDITS} edits (removals and replacements of one element) in each of {LT_ROUNDS} rounds, Timing mode, the two languages alternating in one job; "
           f"adapton-consensus run {LT_RUN}. Hover a point for its numbers.")
    return (f'<div id="figure-{num}"><p class="xsub">(a) An edit and its repair.</p>{_svg(a)}<p class="xsub">(b) The first run.</p>{_svg(b)}<p class="figcap">{cap}</p></div>')

def fig_lt_cross(num, tab):
    """(Matthew, 2026-12-15) the crossover plot, total time against edits, and beside it the count-stack plot: the
    engine's counts in one repair against the input's size, at one fixed K"""
    panels = []
    for n in LT_SIZES:
        for impl in ("rust", "ocaml"):
            r = lt("sort-tree", impl, n); nat, first, step = lt_native(r), lt_first(r), lt_step(r)
            x = lt_cross(r)
            span = (2 * x if x else 200); stepx = max(1, span // 10); xs = list(range(0, span + 1, stepx))
            def note(e):
                d = (e + 1) * nat - (first + e * step)
                return f"{d:,.0f} ms ahead of the native sort" if d >= 0 else f"{-d:,.0f} ms behind the native sort"
            ser = [(f"native sort", "#707070", "8 4", [(e, (e + 1) * nat, "a whole sort to start, and one more per edit") for e in xs]),
                   (f"Adapton", COL[impl], "", [(e, first + e * step, note(e)) for e in xs])]
            p = plot("x", f"Total time against edits, {LIMPL[impl]}, {n:,} elements, K = {LT_K}", ser, "edits", "total time", "", xticks=xs[::2], xfmt=lambda v: f"{v:,}", W=440, H=280, legend_right=96)
            head = (f"never ahead: an edit and its repair ({us(step)}) cost more than a sort ({us(nat)})" if x is None else "ahead from the start" if x == 0 else f"ahead after {x:,} edits")
            panels.append(f'<div class="xpanel"><div class="xt"><b>{LIMPL[impl]}, {n:,} elements:</b> {head}</div>{_svg(p)}</div>')
    stacks = []
    for mode in ("sort-tree", "sort-list"):
        run_tot = {n: 0.0 for n in LT_SIZES}; ser = []
        for c in CNAMES:
            pts = []
            for n in LT_SIZES:
                v = lt(mode, "rust", n)["counts"][c]; run_tot[n] += v
                pts.append((n, run_tot[n], f"{CNAME[c]}: {v:,.1f} in one edit and its repair"))
            ser.append((("+ " if c != "puts" else "") + CNAME[c], CCOL[c], None, pts))
        n0 = LT_SIZES[0]; t0 = run_tot[n0]
        ser.append(("O(log n)", "var(--muted)", "2 5", [(n, t0 * math.log2(n) / math.log2(n0)) for n in LT_SIZES]))
        ser.append(("O(n)", "var(--muted)", "9 5", [(n, t0 * n / n0) for n in LT_SIZES]))
        p = plot("x", f"The engine's counts in one repair against size, {LMODE[mode]}, K = {LT_K}", ser, "elements (log scale)", "counts in one edit and its repair, stacked (log)", "", xlog=True, ylog=True,
                 xticks=LT_SIZES, xfmt=lambda v: f"{v:,}", yfmt=lambda v: f"{v:,.0f}", W=440, H=330, legend_right=118)
        stacks.append(f'<div class="xpanel"><div class="xt"><b>{LMODE[mode]}, K = {LT_K}:</b> from {t0:,.0f} to {run_tot[LT_SIZES[-1]]:,.0f} counts, {n0:,} to {LT_SIZES[-1]:,} elements</div>{_svg(p)}</div>')
    cap = (f"Figure {num}. The merge sort on the list tree, K = {LT_K} (the only K this run measured), edits on the tree; adapton-rs <code>{LT_RS}</code> and adapton-ml <code>{LT_ML}</code>, adapton-consensus run {LT_RUN}. "
           f"(a) The crossover, one panel per language and size: total time against the number of edits, linear scales. The native sort (dashed) sorts the input once to start and again after every edit, so its line rises by a whole sort per edit. "
           f"Adapton’s line starts at its first run (<code>inputTree</code> + <code>outputTree</code>) and rises by one <code>edit</code> + <code>repair</code> per edit. Where Adapton’s line passes under the native sort’s, its first run has paid for itself; each panel’s heading says after how many edits (Table {tab}). "
           f"(b) The count-stack plot: the engine’s six counts in one edit and its repair, against the input’s size, log scales. Each line adds one counter to those below it, so the top line is the total. "
           f"Faint guides: O(log n) (dotted) and O(n) (dashed), both drawn from the smallest size’s total. Each counter is its median over the {LT_EDITS} edits, Performance mode; Rust and OCaml count the same in {LT_SAME:,} of {LT_TOT:,} steps, so one stack serves both. Hover a point for that counter alone.")
    return (f'<div id="figure-{num}"><p class="xsub">(a) The crossover: total time against edits.</p><div class="xgrid">{"".join(panels)}</div>'
            f'<p class="xsub">(b) The engine’s counts in one edit and its repair, stacked, against size (K = {LT_K}).</p><div class="xgrid">{"".join(stacks)}</div><p class="figcap">{cap}</p></div>')

def tab_lt_spans(num):
    body = []
    for n in LT_SIZES:
        for mode in ("tree", "list", "sort-tree", "sort-list"):
            r, o = lt(mode, "rust", n), lt(mode, "ocaml", n)
            body.append([f"{n:,}", LMODE[mode], us(r["inputTree_us"] / 1e3), us(o["inputTree_us"] / 1e3) + f" ({rx(o['inputTree_us'], r['inputTree_us'])})",
                         us(r["outputTree_us"] / 1e3), us(o["outputTree_us"] / 1e3) + f" ({rx(o['outputTree_us'], r['outputTree_us'])})",
                         us(r["edit_us"] / 1e3), us(o["edit_us"] / 1e3), us(r["repair_us"] / 1e3), us(o["repair_us"] / 1e3) + f" ({rx(o['repair_us'], r['repair_us'])})",
                         us(lt_native(r)), us(lt_native(o)) + (f" ({rx(lt_native(o), lt_native(r))})" if lt_native(r) else ""), f"{r['peak_mb']:,.0f} MB", f"{o['peak_mb']:,.0f} MB ({rx(o['peak_mb'], r['peak_mb'])})"])
    return table(["elements", "program and edits", "inputTree, Rust", "inputTree, OCaml", "outputTree, Rust", "outputTree, OCaml", "edit, Rust", "edit, OCaml", "repair, Rust", "repair, OCaml",
                  "native sort, Rust", "native sort, OCaml", "peak memory, Rust", "peak memory, OCaml"], body,
                 f"The list-tree program’s timed spans, K = {LT_K}, in Rust (adapton-rs <code>{LT_RS}</code>) and OCaml (adapton-ml <code>{LT_ML}</code>), each OCaml figure with its ratio to Rust’s. <code>inputTree</code> and <code>outputTree</code> are the first run; "
                 f"<code>edit</code> and <code>repair</code> are medians over {LT_EDITS} edits in each of {LT_ROUNDS} rounds. The native sort is the language’s own stable sort of the whole edited input (the merge sort’s rows only), timed after each step. Peak memory is the process’s largest resident set. "
                 f"Timing mode; adapton-consensus run {LT_RUN}.", num)

def tab_lt_cross(num, fig):
    g = lambda v: f"{v:,.0f}" if v >= 100 or v == int(v) else f"{v:.1f}"
    body = []
    for n in LT_SIZES:
        for mode in ("sort-tree", "sort-list"):
            for impl in ("rust", "ocaml"):
                r = lt(mode, impl, n); x = lt_cross(r); nat, first, step = lt_native(r), lt_first(r), lt_step(r)
                body.append([f"{n:,}", "tree" if mode == "sort-tree" else "list", LIMPL[impl], us(nat), us(first), us(step), f"{nat / step:.1f}×",
                             "<b>never</b>" if x is None else f"<b>{x:,}</b>", "—" if x is None else us((x + 1) * nat), "—" if x is None else us(first + x * step)]
                            + [g(r["counts"][c]) for c in CNAMES] + [f"<b>{g(lt_total(r))}</b>"])
    return table(["elements", "edits on", "language", "native sort", "Adapton: first run", "Adapton: an edit and its repair", "a sort ÷ an edit and its repair", "crossover: edits", "the native sort’s total there", "Adapton’s total there"]
                 + [CNAME[c] for c in CNAMES] + ["all six"], body,
                 f"The crossover of the merge sort on the list tree against each language’s native sort (Figure {fig}a), K = {LT_K}: the fewest edits after which Adapton’s total, its first run and then an edit and a repair per edit, is no more than the native sort’s, "
                 f"a sort to start and again after every edit. “never”: an edit and its repair cost more than a sort. The last seven columns are the engine’s counts in one edit and its repair (Figure {fig}b): cells and thunks put, cell reads, thunk forces, "
                 f"thunk bodies run for want of a result, thunk bodies run again because an input changed, and forces answered from a cached result; each its median over the {LT_EDITS} edits. Times as in Table {num - 1}; adapton-consensus run {LT_RUN}.", num)

def sb_rows():
    """the standard's bench, medians as its own report.md takes them: (experiment, size label, K, {impl: (first ms, repair ms, peak MB)})"""
    out = []
    ms_keys = sorted(set((r["n"], r["k"]) for r in SBR if r["exp"] == "mergesort"))
    for n, k in ms_keys:
        d = {}
        for impl in ("rust", "ocaml"):
            g = [r for r in SBR if r["exp"] == "mergesort" and r["n"] == n and r["k"] == k and r["impl"] == impl]
            d[impl] = (st.median(r["us"] for r in g if r["step"] == "first") / 1e3, st.median(r["us"] for r in g if r["step"] != "first") / 1e3, st.median(r["maxrss_kb"] for r in g if r["step"] == "first") / 1024)
        out.append(("mergesort", f"{n:,} elements", k, d))
    tc_keys = sorted(set((r["shape"], r["defs"], r["k"]) for r in SBR if r["exp"] == "typecheck"), key=lambda t: (t[0] != "small", t[1]))
    for shape, defs, k in tc_keys:
        d = {}
        for impl in ("rust", "ocaml"):
            g = [r for r in SBR if r["exp"] == "typecheck" and r["shape"] == shape and r["defs"] == defs and r["impl"] == impl]
            rounds = sorted(set(r["round"] for r in g))
            d[impl] = (st.median(st.median(r["build_us"] for r in g if r["round"] == q) for q in rounds) / 1e3, st.median(r["repair_us"] for r in g) / 1e3,
                       st.median(st.median(r["maxrss_kb"] for r in g if r["round"] == q) for q in rounds) / 1024)
        out.append(("typecheck", f"{defs:,} {shape} definitions", k, d))
    return out
def tab_sb(num):
    body = []
    for exp, size, k, d in sb_rows():
        r, o = d["rust"], d["ocaml"]
        body.append([exp, size, str(k), us(r[0]), us(o[0]) + f" ({rx(o[0], r[0])})", us(r[1]), us(o[1]) + f" ({rx(o[1], r[1])})", f"{r[2]:.1f} MB", f"{o[2]:.1f} MB ({rx(o[2], r[2])})"])
    return table(["experiment", "size", "K", "first run, Rust", "first run, OCaml", "repair, Rust", "repair, OCaml", "peak memory, Rust", "peak memory, OCaml"], body,
                 f"Two older experiments on the same engines (adapton-rs <code>{LT_RS}</code>, adapton-ml <code>{LT_ML}</code>), each OCaml figure with its ratio to Rust’s: the older merge sort as the standard held it until version 4 (20 removals, each repaired) and the standard’s type checker (nine edits to one definition, each repaired). "
                 f"Medians: the first run over {SBM['rounds']} rounds, the repair over every edit of every round; performance mode, Rust and OCaml alternating, one process per configuration, on one runner ({E(SBM['cpu'])}). adapton-consensus run {SB_RUN}.", num)

def lt_raw():
    """the bound list-tree run's times (ms), for comparing two runs: {(what, impl, n): ms}, the sort with edits on the tree"""
    out = {}
    for impl in ("rust", "ocaml"):
        for n in LT_SIZES:
            r = lt("sort-tree", impl, n); out[("rep", impl, n)] = lt_step(r); out[("first", impl, n)] = lt_first(r); out[("nat", impl, n)] = lt_native(r)
    return out
def lt_numbers():
    N = {"lt_run": LT_RUN, "lt_k": str(LT_K), "lt_edits": str(LT_EDITS), "lt_rounds": str(LT_ROUNDS), "lt_same": f"{LT_SAME:,}", "lt_same_of": f"{LT_TOT:,}",
         "lt_n_lo": f"{LT_SIZES[0]:,}", "lt_n_hi": f"{LT_SIZES[-1]:,}", "lt_n_x": f"{LT_SIZES[-1] / LT_SIZES[0]:.0f}", "sb_run": SB_RUN, "sb_rounds": str(SBM["rounds"]), "sb_machine": SBM["cpu"]}
    rng = lambda xs, f="{:.2f}": (f.format(min(xs)), f.format(max(xs)))
    for mode, tag in (("sort-tree", "st"), ("sort-list", "sl"), ("tree", "t"), ("list", "l")):
        rs, os_ = [lt(mode, "rust", n) for n in LT_SIZES], [lt(mode, "ocaml", n) for n in LT_SIZES]
        N[f"lt_{tag}_rep_x_lo"], N[f"lt_{tag}_rep_x_hi"] = rng([lt_step(o) / lt_step(r) for r, o in zip(rs, os_)])
        N[f"lt_{tag}_first_x_lo"], N[f"lt_{tag}_first_x_hi"] = rng([lt_first(o) / lt_first(r) for r, o in zip(rs, os_)], "{:.1f}")
        N[f"lt_{tag}_peak_x_lo"], N[f"lt_{tag}_peak_x_hi"] = rng([o["peak_mb"] / r["peak_mb"] for r, o in zip(rs, os_)], "{:.1f}")
        for impl, it in (("rust", "rs"), ("ocaml", "ml")):
            xs = [lt(mode, impl, n) for n in LT_SIZES]
            N[f"lt_{tag}_{it}_rep_lo"] = us(lt_step(xs[0])); N[f"lt_{tag}_{it}_rep_hi"] = us(lt_step(xs[-1]))
            N[f"lt_{tag}_{it}_first_lo"] = us(lt_first(xs[0])); N[f"lt_{tag}_{it}_first_hi"] = us(lt_first(xs[-1]))
            N[f"lt_{tag}_{it}_peak_hi"] = f"{xs[-1]['peak_mb']:,.0f} MB"
            if xs[0]["native_sort_us"] is not None:
                N[f"lt_{tag}_{it}_nat_lo"] = us(lt_native(xs[0])); N[f"lt_{tag}_{it}_nat_hi"] = us(lt_native(xs[-1]))
                N[f"lt_{tag}_{it}_speed_lo"], N[f"lt_{tag}_{it}_speed_hi"] = rng([lt_native(x) / lt_step(x) for x in xs], "{:.1f}")
                cr = [(lt_cross(x), x["n"]) for x in xs]
                have = [c for c, _ in cr if c is not None]
                N[f"lt_{tag}_{it}_cross_lo"] = f"{min(have):,}" if have else "never"; N[f"lt_{tag}_{it}_cross_hi"] = f"{max(have):,}" if have else "never"
                N[f"lt_{tag}_{it}_never"] = " and ".join(f"{n:,}" for c, n in cr if c is None) or "no size"
                for x in xs: N[f"lt_{tag}_{it}_cross_n{x['n'] // 1000}k"] = "never" if lt_cross(x) is None else f"{lt_cross(x):,}"
        if rs[0]["native_sort_us"] is not None:
            N[f"lt_{tag}_nat_x_lo"], N[f"lt_{tag}_nat_x_hi"] = rng([lt_native(o) / lt_native(r) for r, o in zip(rs, os_)], "{:.1f}")
        # the count stack: its total at the smallest and largest size, the exponent between them, the guides there
        t0, t1 = lt_total(rs[0]), lt_total(rs[-1]); n0, n1 = LT_SIZES[0], LT_SIZES[-1]
        N[f"lt_{tag}_tot_lo"] = f"{t0:,.0f}"; N[f"lt_{tag}_tot_hi"] = f"{t1:,.0f}"; N[f"lt_{tag}_tot_x"] = f"{t1 / t0:.1f}"
        N[f"lt_{tag}_exp"] = f"{math.log(t1 / t0) / math.log(n1 / n0):.2f}"
        N[f"lt_{tag}_log_guide"] = f"{t0 * math.log2(n1) / math.log2(n0):,.0f}"; N[f"lt_{tag}_lin_guide"] = f"{t0 * n1 / n0:,.0f}"
        N[f"lt_{tag}_first_tot_lo"] = f"{lt_total(rs[0], 'first_counts'):,.0f}"; N[f"lt_{tag}_first_tot_hi"] = f"{lt_total(rs[-1], 'first_counts'):,.0f}"
        N[f"lt_{tag}_first_per_n_lo"] = f"{lt_total(rs[0], 'first_counts') / n0:.1f}"; N[f"lt_{tag}_first_per_n_hi"] = f"{lt_total(rs[-1], 'first_counts') / n1:.1f}"
        for c in CNAMES:
            g2 = lambda v: f"{v:,.0f}" if v == int(v) else f"{v:,.1f}"
            for r in rs: N[f"lt_{tag}_{c}_n{r['n'] // 1000}k"] = g2(r["counts"][c])
            N[f"lt_{tag}_{c}_lo"] = g2(rs[0]["counts"][c]); N[f"lt_{tag}_{c}_hi"] = g2(rs[-1]["counts"][c]); N[f"lt_{tag}_{c}_x"] = f"{rs[-1]['counts'][c] / rs[0]['counts'][c]:.1f}"
        rest0, rest1 = t0 - rs[0]["counts"]["reuses"], t1 - rs[-1]["counts"]["reuses"]
        N[f"lt_{tag}_rest_lo"] = f"{rest0:,.0f}"; N[f"lt_{tag}_rest_hi"] = f"{rest1:,.0f}"; N[f"lt_{tag}_rest_x"] = f"{rest1 / rest0:.1f}"
        N[f"lt_{tag}_reuse_share_hi"] = f"{100 * rs[-1]['counts']['reuses'] / t1:.0f}%"
    N["lt_log_x"] = f"{math.log2(LT_SIZES[-1]) / math.log2(LT_SIZES[0]):.2f}"
    # the standard's bench: OCaml ÷ Rust, by experiment
    for exp in ("mergesort", "typecheck"):
        rows = [d for e, _, _, d in sb_rows() if e == exp]
        N[f"sb_{exp}_rep_lo"], N[f"sb_{exp}_rep_hi"] = rng([d["ocaml"][1] / d["rust"][1] for d in rows])
        N[f"sb_{exp}_first_lo"], N[f"sb_{exp}_first_hi"] = rng([d["ocaml"][0] / d["rust"][0] for d in rows], "{:.1f}")
        N[f"sb_{exp}_rep_faster"] = str(sum(d["ocaml"][1] < d["rust"][1] for d in rows)); N[f"sb_{exp}_n"] = str(len(rows))
    for e, size, k, d in sb_rows():
        if e == "mergesort" and size.startswith("100,000"):
            N[f"sb_ms100k_k{k}_rs"] = us(d["rust"][1]); N[f"sb_ms100k_k{k}_ml"] = us(d["ocaml"][1]); N[f"sb_ms100k_k{k}_rx"] = rx(d["ocaml"][1], d["rust"][1])
    return N

# ---- builds 5 and 6: variants, each measured in a run of its own beside builds 1 and 2 (096/ci-variant, 096/ci-variant2),
# and compared only within that run
def load_variant(dirname, build_no, display, short, colour, pfx, tag, branch):
    VCI = os.path.join(HERE, dirname)
    if not os.path.exists(os.path.join(VCI, "runs.jsonl")): return None
    VRUN = json.load(open(os.path.join(VCI, "run.json"))); VID = open(os.path.join(VCI, "RUN")).read().strip()
    VROWS = [json.loads(l) for l in open(os.path.join(VCI, "runs.jsonl")) if l.startswith("{")]
    VNAME = next(a["name"] for a in VRUN["arms"] if a["name"] not in ("rust", "ocaml", "ocaml-s4M", "flambda"))
    VVERS = dict(l.split(" ", 1) for l in open(os.path.join(VCI, "versions.txt")).read().strip().splitlines())
    NAME[VNAME] = display; SHORT[VNAME] = short; BUILD_NO[VNAME] = build_no; COL[VNAME] = colour; DASH[VNAME] = ""
    V = dict(dir=VCI, id=VID, rows=VROWS, name=VNAME, build=build_no, display=display, short=short, pfx=pfx, branch=branch,
             ok=all(r.get("ok") and not r.get("wrong") for r in VROWS))
    vsame = vtot = 0
    for r in VROWS:
        if r["exp"] == "mem" or r["arm"] != VNAME: continue
        o = next((x for x in VROWS if x["exp"] == r["exp"] and x["arm"] == "rust" and x["args"] == r["args"]), None)
        if o: vtot += 1; vsame += o["counts"] == r["counts"] and o["nodes"] == r["nodes"]
    NUM = VNUM
    NUM.update({pfx + "run": VID, pfx + "rows": f"{len(VROWS):,}", pfx + "same": f"{vsame:,}", pfx + "same_of": f"{vtot:,}", pfx + "sha": VVERS.get("variant", "").split(" ")[-1][:10]})
    vr = {}
    for n, ks in SIZES:
        for k in ks:
            for d in ("one", "all"):
                cr, co, cv = (cell("demand", a, n, k, d, VROWS) for a in ("rust", "ocaml", VNAME))
                if cr and co and cv:
                    q = f"{pfx}n{n // 1000}k_k{k}_{d}"
                    NUM[q + "_ml"] = f"{co['repair'] / cr['repair']:.2f}×"; NUM[q + f"_{tag}"] = f"{cv['repair'] / cr['repair']:.2f}×"
                    NUM[q + "_gain"] = f"{(1 - cv['repair'] / co['repair']) * 100:.0f}%"
                    NUM[q + "_fml"] = f"{co['build'] / cr['build']:.2f}×"; NUM[q + f"_f{tag}"] = f"{cv['build'] / cr['build']:.2f}×"
                    vr.setdefault(d, []).append(cv["repair"] / co["repair"]); vr.setdefault("f" + d, []).append(cv["build"] / co["build"])
    for d, xs in vr.items():
        NUM[f"{pfx}{d}_gain_lo"] = f"{(1 - max(xs)) * 100:.0f}%"; NUM[f"{pfx}{d}_gain_hi"] = f"{(1 - min(xs)) * 100:.0f}%"; NUM[f"{pfx}{d}_gain_med"] = f"{(1 - st.median(xs)) * 100:.0f}%"
        NUM[f"{pfx}{d}_slow_med"] = f"{(st.median(xs) - 1) * 100:.0f}%"; NUM[f"{pfx}{d}_slow_hi"] = f"{(max(xs) - 1) * 100:.0f}%"
        NUM[f"{pfx}{d}_ratio_med"] = f"{st.median(xs):.2f}×"
    for k in KS:
        for d in ("one", "all"):
            cr, co, cv = (cell("ksweep", a, KS_N, k, d, VROWS) for a in ("rust", "ocaml", VNAME))
            if cr and co and cv:
                NUM[f"{pfx}ks{k}_{d}_ml"] = f"{co['repair'] / cr['repair']:.1f}×"; NUM[f"{pfx}ks{k}_{d}_{tag}"] = f"{cv['repair'] / cr['repair']:.1f}×"
    for a, t in (("ocaml", "ml"), (VNAME, tag)):
        try:
            pp = json.load(open(os.path.join(VCI, f"profile-{a}.json")))
            if pp.get("in_repairs"):
                NUM[f"{pfx}prof_{t}_loop"] = f"{next((x['share'] for x in pp['top'] if 'Level_tree.loop' in x['function'] or 'chunk_merge_by' in x['function']), 0):.0f}"
        except Exception: pass
    return V

VNUM = {}
bind("ci")   # (the variants ran beside the first published builds 1 and 2, at this run's sizes)
VARIANTS = [v for v in (load_variant("ci-variant", 5, "OCaml, merge into a Dynarray", "Dynarray", "#16a34a", "v_", "dy", "merge-dynarray"),
                        load_variant("ci-variant2", 6, "OCaml, merge into a scratch array", "scratch", "#9333ea", "w_", "sc", "merge-scratch")) if v]
HAS_V = bool(VARIANTS)

def tab_variant(V, num):
    body = []; VROWS, VNAME, b = V["rows"], V["name"], V["build"]
    for n, ks in SIZES:
        k = ks[0]
        for d in ("one", "all"):
            cr, co, cv = (cell("demand", a, n, k, d, VROWS) for a in ("rust", "ocaml", VNAME))
            if cr and co and cv:
                body.append([f"{n:,}", str(k), LAB[d], ms(cr["repair"]), ms(co["repair"]) + f" ({rx(co['repair'], cr['repair'])})",
                             ms(cv["repair"]) + f" ({rx(cv['repair'], cr['repair'])})", rx(cv["repair"], co["repair"]),
                             ms(cr["build"]), rx(co["build"], cr["build"]), rx(cv["build"], cr["build"])])
    return table(["elements", "K", "demand", "repair, build 1", "repair, build 2", f"repair, build {b}", f"repair, build {b} ÷ 2", "first run, build 1", "first run, build 2 ÷ 1", f"first run, build {b} ÷ 1"], body,
                 f"On the engine first published (before Adapton/adapton-ml#4): build {b}, {V['display'][7:]}, beside the first published builds 1 and 2 measured in the same run ({V['id']}): a repair and the first run, each size at its first K; medians over every removal and round. “Build {b} ÷ 2” is build {b}'s repair time over build 2's: below 1×, the variant is faster.", num)
def fig_variant(V, num):
    ser = []; VROWS, VNAME, b = V["rows"], V["name"], V["build"]
    for a in ("ocaml", VNAME):
        for d in ("one", "all"):
            pts = [(n, cell("demand", a, n, ks[0], d, VROWS)["repair"] / cell("demand", "rust", n, ks[0], d, VROWS)["repair"]) for n, ks in SIZES if cell("demand", a, n, ks[0], d, VROWS)]
            ser.append((f"{SB(a)}, {LAB[d]}", COL[a], "" if d == "all" else "3 3", pts))
    cap = (f"On the engines first published (before Adapton/adapton-ml#4 and Adapton/adapton-rs#6): builds 2 and {b} against build 1, measured together in run {V['id']}: a repair in OCaml ÷ the same in Rust, with the merge's list (build 2) and {V['display'][7:]} (build {b}), "
           f"each size at its first K, the first chunk (dotted) and the whole output (solid). Hover a point for its numbers.")
    return plot(num, f"OCaml ÷ Rust, a repair, build 2 and build {b}", ser, "elements (log scale)", "OCaml ÷ Rust, a repair", cap, xlog=True,
                xticks=[n for n, _ in SIZES], xfmt=lambda n: f"{n:,}", yfmt=lambda v: f"{v:.2f}×", ymin=0, legend_right=170)

# ---- the prose (data/text.json), with {{name}} for a number: the new run's by its name, the first published run's as
# old_name, the variants' as v_ and w_, section 4's as lt_ and sb_, the two runs compared as x_, appendix B's figure
# and table numbers as F_ and T_
TEXT = json.load(open(os.path.join(HERE, "data", "text.json"))) if os.path.exists(os.path.join(HERE, "data", "text.json")) else {}
NUMALL = {}
def T(k):
    v = TEXT.get(k, "<p><b>Being written.</b></p>")
    miss = [m for m in re.findall(r"\{\{(\w+)\}\}", v) if m not in NUMALL]
    if miss: raise SystemExit(f"text {k}: no number for {miss}")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: NUMALL[m.group(1)], v)

OLD_PRE = "As first published, on the engines before Adapton/adapton-ml#4 and Adapton/adapton-rs#6. "
# ---- appendix B: the first published run bound, its figures and tables under their new numbers
bind("ci", OLD_PRE)
OLD, OLD_RAW = numbers()
OLD_RUN_ID, OLD_VERS, OLD_ROWS_N, OLD_SAME, OLD_ROWS = RUN_ID, dict(VERS), len(ROWS), f"{SAME} of {TOT}", ROWS
n_big = SIZES[-1][0]; n_mid = next((n for n, _ in SIZES if n == 100000), SIZES[0][0])
k_mid = next((ks[0] for n, ks in SIZES if n == n_mid), 12); k_big = SIZES[-1][1][0]
NUMALL.update({"old_" + k: v for k, v in OLD.items()}); NUMALL.update(VNUM)
NUMALL.update({"F_" + k: str(v) for k, v in APP_F.items()}); NUMALL.update({"T_" + k: str(v) for k, v in APP_T.items()})
OLD_HTML = dict(
    builds=builds_table(APP_T["builds"]), repr=repr_old(APP_T["repr"]), paths=ill096.fig_paths(APP_F["paths"], OLD_PRE),
    ratio_r=fig_ratio(APP_F["ratio_r"], "repair"), ratio_f=fig_ratio(APP_F["ratio_f"], "build"), sizes=tab_sizes(APP_T["sizes"]), plain=tab_plain(APP_T["plain"]),
    cross_a=fig_cross(APP_F["cross_a"], n_mid, k_mid), cross_b=fig_cross(APP_F["cross_b"], n_big, k_big), k=fig_k(APP_F["k"]),
    gc=tab_gc(APP_T["gc"]), mem=fig_mem(APP_F["mem"], APP_T["mem"]), tmem=tab_mem(APP_T["mem"]), profile=fig_profile(APP_F["profile"]))
MOVED = table(["as first published", "now, in this appendix", "what", "its place in the main body now holds"],
              [[f"Table {WAS_T[k]}", f"Table {APP_T[k]}", w, n] for k, w, n in (
                  ("builds", "the four builds", "the same four builds at the new commits"), ("repr", "how the two ports kept the graph", "how they keep it now"),
                  ("sizes", "first runs and repairs, by size", "the same, from the new run"), ("plain", "each language's plain sort", "the same, from the new run"),
                  ("gc", "OCaml's garbage collector around a repair", "the same, from the new run"), ("mem", "memory over kept removals", "the same, from the new run"))]
              + [[f"Figure {WAS_F[k]}", f"Figure {APP_F[k]}", w, n] for k, w, n in (
                  ("paths", "one new edge in each port's persistent maps", "one name, one slot: the graph by pointer and by index"), ("ratio_r", "OCaml ÷ Rust, a repair, against size", "the same, from the new run"),
                  ("ratio_f", "OCaml ÷ Rust, the first run, against size", "the same, from the new run"), ("cross_a", f"crossovers at {n_mid:,} elements", "the same, from the new run"),
                  ("cross_b", f"crossovers at {n_big:,} elements", "the same, from the new run"), ("k", "a repair against K", "the same, from the new run"),
                  ("mem", "resident memory's growth over kept edits", "the same, from the new run"), ("profile", "where a repair's time goes", "the same, from the new run"))],
              "Where the first published tables and figures went. Tables 7 to 9 and Figures 1, 10 and 11 did not move: Table 7 names the runs, Figure 1 is a drawing, and Tables 8 and 9 and Figures 10 and 11 are the two variants, which were measured on the first published engine and are marked so.", 19)

# ---- this afternoon's revision (2026-12-15, public for about three hours): its numbers only, for Table 20 and the
# prose's "this afternoon ... tonight" (rev1_name), from 096/ci-rev1 and the two adapton-consensus runs it used
bind("ci-rev1")
REV1, REV1_RAW = numbers()
REV1_RUN_ID, REV1_VERS = RUN_ID, dict(VERS)
lt_bind("49661060619", "49661066118", "5f2d10fa67", "57a1eaca0d")
REV1_LT = lt_numbers(); REV1_LTRAW = lt_raw()
NUMALL.update({"rev1_" + k: v for k, v in REV1.items()}); NUMALL.update({"rev1_" + k: v for k, v in REV1_LT.items()})

# ---- the heap fix's same-job run (Adapton/adapton-ml#7): arm `ocaml` is adapton-ml's main before the fix, `heapfix` after
bind("ci-heapfix")
HF_RUN_ID = RUN_ID; HF_SHA = VERS.get("variant", "").split(" ")[-1][:10]; HF_MAIN = VERS.get("adapton-ml", "")[:10]
NUMALL.update({"hf_run": HF_RUN_ID, "hf_sha": HF_SHA, "hf_main": HF_MAIN, "hf_rounds": str(RUN["rounds"]), "hf_kept": str(RUN["kept"])})
for n, k, arms in RUN["mem"]:
    for arm in arms:
        if arm == "plain": continue
        for a, tag in (("ocaml", "main"), ("heapfix", "fix")):
            v = live_growth(a, n, k, arm); w = mem_growth(a, n, k, arm)
            NUMALL[f"hf_live_n{n // 1000}k_{arm}_{tag}"] = f"{v:+.2f}".replace("-", "−"); NUMALL[f"hf_rss_n{n // 1000}k_{arm}_{tag}"] = f"{w:.2f}"
_hf = [cell("demand", "heapfix", n, k, d)["repair"] / cell("demand", "ocaml", n, k, d)["repair"] for n, ks in SIZES for k in ks for d in ("one", "all")]
NUMALL["hf_rep_x_med"] = f"{st.median(_hf):.2f}×"; NUMALL["hf_rep_x_lo"] = f"{min(_hf):.2f}"; NUMALL["hf_rep_x_hi"] = f"{max(_hf):.2f}"

# ---- the main body: tonight's run bound
bind("ci-new")
NUM, RAW = numbers()
lt_bind("49692694630", "49692698954", VERS.get("adapton-rs", "")[:10], VERS.get("adapton-ml", "")[:10])   # (adapton-consensus pins these same two commits)
NUMALL.update(NUM); NUMALL.update(lt_numbers())
# tonight's list-tree times over this afternoon's, by language: a repair, a first run, and the native sort (the
# yardstick between the two runners: no Adapton in it)
_lr = lt_raw()
for what in ("rep", "first", "nat"):
    for impl, it in (("rust", "rs"), ("ocaml", "ml")):
        xs = [_lr[(what, impl, n)] / REV1_LTRAW[(what, impl, n)] for n in LT_SIZES if (what, impl, n) in REV1_LTRAW]
        NUMALL[f"y_lt_{what}_{it}_lo"] = f"{min(xs):.2f}"; NUMALL[f"y_lt_{what}_{it}_hi"] = f"{max(xs):.2f}"
_rev1 = {}
fx = lambda v: f"{v:.1f}×" if v < 10 else f"{v:.0f}×"
# the work is the same in the two runs too: each run's counts, chunks and nodes against the first published run's
_old = {(r["exp"], r["arm"], tuple(r["args"])): r for r in OLD_ROWS if r["exp"] != "mem"}
_xs = [(r, _old.get((r["exp"], r["arm"], tuple(r["args"])))) for r in ROWS if r["exp"] != "mem"]
NUMALL["rounds_runs"] = f"{len(_xs):,}"
NUMALL["x_same"] = f"{sum(1 for r, o in _xs if o and o['counts'] == r['counts'] and o['chunks'] == r['chunks'] and o['nodes'] == r['nodes']):,}"; NUMALL["x_same_of"] = f"{len(_xs):,}"
for q in RAW:
    if q in OLD_RAW: NUMALL["x_" + q] = fx(OLD_RAW[q] / RAW[q])     # how many times faster tonight's run is than the first published
    if q in REV1_RAW: NUMALL["y_" + q] = f"{RAW[q] / REV1_RAW[q]:.2f}×"   # tonight's time over this afternoon's
# the yardstick between this afternoon's runner and tonight's: each language's plain sort, which no engine or library
# change touched
for t_ in ("rs", "ml"):
    ys = [RAW[q] / REV1_RAW[q] for q in RAW if re.match(r"ks\d+_(one|all)_" + t_ + "$", q) and q in REV1_RAW]
    NUMALL[f"y_ks_{t_}_lo"] = f"{min(ys):.2f}"; NUMALL[f"y_ks_{t_}_hi"] = f"{max(ys):.2f}"; NUMALL[f"y_ks_{t_}_med"] = f"{st.median(ys):.2f}"
_yard = [RAW[q] / REV1_RAW[q] for q in RAW if "_plain_" in q and q in REV1_RAW]
NUMALL["y_plain_lo"] = f"{100 * (min(_yard) - 1):.0f}%"; NUMALL["y_plain_hi"] = f"{100 * (max(_yard) - 1):.0f}%"
_yo = [RAW[q] / OLD_RAW[q] for q in RAW if "_plain_" in q and q in OLD_RAW]
NUMALL["x_plain_lo"] = f"{100 * (min(_yo) - 1):.0f}%"; NUMALL["x_plain_hi"] = f"{100 * (max(_yo) - 1):.0f}%"
# what moved between the two runs where neither engine's change shows: the K sweep at K = 12 and above, both
# languages, both demands
moves = [RAW[q] / OLD_RAW[q] - 1 for q in RAW if q in OLD_RAW and re.match(r"ks(\d+)_", q) and int(re.match(r"ks(\d+)_", q).group(1)) >= 12]
NUMALL["x_big_lo"] = f"{100 * min(moves):+.0f}%".replace("-", "−"); NUMALL["x_big_hi"] = f"{100 * max(moves):+.0f}%"; NUMALL["x_big_abs"] = f"{100 * max(abs(m) for m in moves):.0f}%"
NUMALL.update({"old_run_date": "2026-12-13", "rev1_run_date": "the afternoon of 2026-12-15", "new_run_date": "the evening of 2026-12-15"})

def tab_rev1(num):
    """this afternoon's revision's headline numbers beside tonight's (Table 20): a reader who saw the afternoon's page
    can see what changed, and which pull requests moved it"""
    A = lambda k: NUMALL["rev1_" + k]; B = lambda k: NUMALL[k]
    both = lambda f: (f(A), f(B))
    ML6, ML7, RS7 = "Adapton/adapton-ml#6 (the speed review)", "Adapton/adapton-ml#7 (a removed edge drops what it saw)", "Adapton/adapton-rs#7 (a symbol remembers its slot)"
    rows = [
        ["report 92's bench: run, and commits", f"run {REV1_RUN_ID}: adapton-ml <code>{REV1['ml_sha']}</code>, adapton-rs <code>{REV1['rs_sha']}</code>", f"run {RUN_ID}: adapton-ml <code>{NUM['ml_sha']}</code>, adapton-rs <code>{NUM['rs_sha']}</code>", f"{ML6}, {ML7}, {RS7}"],
        ["each language's plain sort, 1,000,000 elements (no engine in it: the yardstick between the two runners)", *both(lambda g: f"Rust {g('n1000k_plain_rs')}, OCaml {g('n1000k_plain_ml')}"), "nothing: a slower runner tonight"],
        ["OCaml ÷ Rust, a repair of the whole output (3.3)", *both(lambda g: f"{g('ml_repair_all_lo')}–{g('ml_repair_all_hi')}×, median {g('ml_repair_all_med')}×"), f"{ML6}"],
        ["OCaml ÷ Rust, a repair of the first chunk (3.3)", *both(lambda g: f"{g('ml_repair_one_lo')}–{g('ml_repair_one_hi')}×, median {g('ml_repair_one_med')}×"), f"{ML6}"],
        ["OCaml ÷ Rust, the first run, whole output (3.3)", *both(lambda g: f"{g('ml_first_all_lo')}–{g('ml_first_all_hi')}×, median {g('ml_first_all_med')}×"), f"{ML6}"],
        ["OCaml ÷ Rust, a first-chunk repair, K = 6 to 16 at 100,000 elements (3.5)", *both(lambda g: f"{g('ks_one_lo')}–{g('ks_one_hi')}×"), f"{ML6}"],
        ["a first-chunk repair at K = 6, 100,000 elements (3.5)", *both(lambda g: f"Rust {g('ks6_one_rs')}, OCaml {g('ks6_one_ml')} ({g('ks6_one_rx')})"), "not moved beyond the runner"],
        ["OCaml's live heap over kept removals, 1,000,000 elements, whole output (3.7)", *both(lambda g: f"{g('live_n1000k_all')} MB an edit"), f"{ML7}"],
        ["OCaml's profile at K = 12: array work, and the engine and graph (3.8)", *both(lambda g: f"{g('prof_ml_array')}%, {g('prof_ml_the_graph_1')}%"), f"{ML6}"],
        ["the list tree's bench: run", f"adapton-consensus run {A('lt_run')}", f"adapton-consensus run {B('lt_run')}", "the same three pull requests, and the standard's version 4"],
        [f"the sort on the list tree, K = {B('lt_k')}: an edit and its repair in Rust, {B('lt_n_lo')} to {B('lt_n_hi')} elements (4.2)", *both(lambda g: f"{g('lt_st_rs_rep_lo')} to {g('lt_st_rs_rep_hi')}"), f"{RS7}"],
        ["the same, OCaml ÷ Rust (4.2)", *both(lambda g: f"{g('lt_st_rep_x_lo')}–{g('lt_st_rep_x_hi')}×"), f"{RS7}"],
        ["its first run, OCaml ÷ Rust (4.2)", *both(lambda g: f"{g('lt_st_first_x_lo')}–{g('lt_st_first_x_hi')}×"), f"{ML6}"],
        ["its crossover against the native sort, edits (4.3)", *both(lambda g: f"OCaml {g('lt_st_ml_cross_lo')}–{g('lt_st_ml_cross_hi')}; Rust {g('lt_st_rs_cross_lo')}–{g('lt_st_rs_cross_hi')}, never at {g('lt_st_rs_never')}"), f"{ML6}, {RS7}"],
        ["its six counts in one edit and its repair (4.3)", *both(lambda g: f"{g('lt_st_tot_lo')} to {g('lt_st_tot_hi')}"), "nothing: the counts are the standard's"],
        ["the older merge sort in adapton-consensus's bench, a repair, OCaml ÷ Rust (4.4)", *both(lambda g: f"{g('sb_mergesort_rep_lo')}–{g('sb_mergesort_rep_hi')}×"), f"{RS7}"],
    ]
    return table(["", "this afternoon's revision (2026-12-15)", "tonight's", "moved by"], rows,
                 "This afternoon's revision beside tonight's. The afternoon's page was public for about three hours on 2026-12-15, made from the runs in its column; its data is kept in 096/ci-rev1 and 096/data. "
                 "Each run is one run. Times are not compared between the two columns without the yardstick in the second row. The last column names the change most likely behind each move; only the heap fix (3.7) was measured apart from the others, in a job of its own.", num)

variant_rows = "".join(f"<tr><td>{V['build']} · {V['display']}</td><td>adapton-ml's <code>{V['branch']}</code> branch at <code>{NUMALL[V['pfx'] + 'sha']}</code>, a branch of the engine first published (before Adapton/adapton-ml#4)</td>"
                       f"<td>as the first published build 2; measured in a run of its own (run {V['id']}) beside the first published builds 1 and 2, and compared only with them (3.{V['build'] + 4})</td></tr>" for V in VARIANTS)
def variant_sections():
    out = []
    for V in VARIANTS:
        five = V["build"] == 5
        out += [f'<h3 id="{"variant" if five else "variant2"}">' + ("3.9 A variant, on the first published engine: the merge into a Dynarray" if five else "3.10 A variant, on the first published engine: the merge into a scratch array") + "</h3>",
                T("variant_note"), T("variant" if five else "variant3"), fig_variant(V, 10 if five else 11), tab_variant(V, 8 if five else 9), T("variant2" if five else "variant4")]
    return "\n".join(out)
prov = table(["", "the main body (Figures 3 to 9, Tables 3 to 6)", "appendix B, as first published"], [
    ["data", f'<a href="https://github.com/Adapton/adapton-ml/actions/runs/{RUN_ID}">Adapton/adapton-ml run {RUN_ID}</a>, the <code>report96</code> artifact (copied in <a href="https://github.com/matthewhammer/hazel-performance-analysis/tree/main/096/ci-new">096/ci-new</a>)',
     f'<a href="https://github.com/Adapton/adapton-ml/actions/runs/{OLD_RUN_ID}">Adapton/adapton-ml run {OLD_RUN_ID}</a> (copied in <a href="https://github.com/matthewhammer/hazel-performance-analysis/tree/main/096/ci">096/ci</a>)'],
    ["code", f"adapton-ml <code>{NUM['ml_sha']}</code>, adapton-rs <code>{NUM['rs_sha']}</code>", f"adapton-ml <code>{OLD['ml_sha']}</code>, adapton-rs <code>{OLD['rs_sha']}</code>"],
    ["runner", E(NUM["machine"]), E(OLD["machine"])],
    ["rounds", f"{RUN['rounds']} rounds; {RUN['removals']} removals a run, each repaired in scratch from the first run; {RUN['kept']} kept removals in the memory runs", "the same"],
    ["results checked", f"{len(ROWS):,} runs, every result compared with a sort from scratch: " + ("all right" if ALL_OK else "<b>NOT ALL RIGHT</b>"), f"{OLD_ROWS_N:,} runs, all right"],
    ["section 3.7's same-job comparison", f'<a href="https://github.com/Adapton/adapton-ml/actions/runs/{HF_RUN_ID}">Adapton/adapton-ml run {HF_RUN_ID}</a>: adapton-ml <code>{HF_MAIN}</code> (arm <code>ocaml</code>) against the fix at <code>{HF_SHA}</code> (arm <code>heapfix</code>), copied in <a href="https://github.com/matthewhammer/hazel-performance-analysis/tree/main/096/ci-heapfix">096/ci-heapfix</a>', "not in the first published report"],
    ["section 4", f'adapton-consensus runs <a href="https://github.com/Adapton/adapton-consensus/actions/runs/{LT_RUN}">{LT_RUN}</a> (bench-listtree) and <a href="https://github.com/Adapton/adapton-consensus/actions/runs/{SB_RUN}">{SB_RUN}</a> (bench), '
                  f'copied in <a href="https://github.com/matthewhammer/hazel-performance-analysis/tree/main/096/data">096/data</a>', "not in the first published report"],
], "Where the numbers come from.", 7)

body = f"""<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 096 · OCaml and Rust, incremental computation · 2026-12-13, revised {updated} MST · <span class="wip">work in progress</span> · ^ticket(1063), after <a href="../094/">report 094</a> and <a href="../095/">report 095</a></p>
<h1>{TITLE}</h1>
<p class="subtitle">Matthew, 2026-12-13: “please create a report that compares the OCaml version of Adapton to the Rust version”. Measured again twice on 2026-12-15, as both engines changed.</p>
{T("main_idea")}
{T("findings")}
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#intro">Two ports of one semantics</a>: what is compared, and what changed since this report first appeared.</li>
<li>2. <a href="#background">Background</a>: what the two share, and how each keeps the graph now.<ol style="list-style: none"><li>2.1 <a href="#bg-shared">What the two share</a></li><li>2.2 <a href="#bg-differ">How they keep the graph</a></li></ol></li>
<li>3. <a href="#experiments">Experiments: the first published bench, on tonight’s engines</a>: report 92’s merge sort in both languages, run again.<ol style="list-style: none"><li>3.1 <a href="#setup">Setup</a></li><li>3.2 <a href="#same-work">The same work</a></li><li>3.3 <a href="#speed">First runs and repairs, by size</a></li><li>3.4 <a href="#crossovers">Crossovers</a></li><li>3.5 <a href="#ksweep">The chunk level</a></li><li>3.6 <a href="#gc">The garbage collector and flambda</a></li><li>3.7 <a href="#memory">Memory</a></li><li>3.8 <a href="#profile">Where the time goes</a></li>{'<li>3.9 <a href="#variant">A variant, on the first published engine: the merge into a Dynarray</a></li>' if any(V['build'] == 5 for V in VARIANTS) else ''}{'<li>3.10 <a href="#variant2">A variant, on the first published engine: the merge into a scratch array</a></li>' if any(V['build'] == 6 for V in VARIANTS) else ''}</ol></li>
<li>4. <a href="#listtree">The merge sort on the list tree</a>: the rebuilt sort, its spans, crossovers and counts in both languages.<ol style="list-style: none"><li>4.1 <a href="#lt-program">The program</a></li><li>4.2 <a href="#lt-spans">Times per span</a></li><li>4.3 <a href="#lt-cross">Crossovers and counts</a></li><li>4.4 <a href="#lt-standard">Two older experiments</a></li></ol></li>
<li>5. <a href="#why">Where OCaml is slower, and where it is not</a>: what the three benches say together.</li>
<li>6. <a href="#next">What next</a></li>
<li>Appendix A. <a href="#appendix-a">Measuring it again</a></li>
<li>Appendix B. <a href="#appendix-b">As first published, before adapton-ml#4 and adapton-rs#6</a>: the first run’s tables and figures, what they said, and this afternoon’s revision beside tonight’s.</li>
</ol>
<h2 id="intro">1. Two ports of one semantics</h2>
{T("intro")}
<h2 id="background">2. Background</h2>
<h3 id="bg-shared">2.1 What the two share</h3>
{T("bg_shared")}
{ill096.fig_dcg(1)}
{T("bg_shared2")}
<h3 id="bg-differ">2.2 How they keep the graph</h3>
{T("bg_differ")}
{repr_new(2)}
{ill096.fig_slots(2, APP_F["paths"])}
{T("bg_differ2")}
<h2 id="experiments">3. Experiments: the first published bench, on tonight’s engines</h2>
<h3 id="setup">3.1 Setup</h3>
{T("setup")}
{builds_table(1, variant_rows)}
<h3 id="same-work">3.2 The same work</h3>
{T("same_work")}
<h3 id="speed">3.3 First runs and repairs, by size</h3>
{T("speed")}
{fig_ratio(3, "repair")}
{fig_ratio(4, "build")}
{T("speed2")}
{tab_sizes(3)}
{tab_plain(4)}
<h3 id="crossovers">3.4 Crossovers</h3>
{T("crossovers")}
{fig_cross(5, n_mid, k_mid)}
{fig_cross(6, n_big, k_big)}
<h3 id="ksweep">3.5 The chunk level</h3>
{T("ksweep")}
{fig_k(7)}
{T("ksweep2")}
<h3 id="gc">3.6 The garbage collector and flambda</h3>
{T("gc")}
{tab_gc(5)}
<h3 id="memory">3.7 Memory</h3>
{T("memory")}
{fig_mem(8, 6)}
{tab_mem(6)}
<h3 id="profile">3.8 Where the time goes</h3>
{T("profile")}
{fig_profile(9)}
{variant_sections()}
<h2 id="listtree">4. The merge sort on the list tree</h2>
{T("lt_intro")}
<h3 id="lt-program">4.1 The program</h3>
{T("lt_program")}
<h3 id="lt-spans">4.2 Times per span</h3>
{T("lt_spans")}
{fig_lt_spans(12)}
{tab_lt_spans(10)}
<h3 id="lt-cross">4.3 Crossovers and counts</h3>
{T("lt_cross")}
{fig_lt_cross(13, 11)}
{tab_lt_cross(11, 13)}
{T("lt_counts")}
<h3 id="lt-standard">4.4 Two older experiments</h3>
{T("lt_standard")}
{tab_sb(12)}
<h2 id="why">5. Where OCaml is slower, and where it is not</h2>
{T("why")}
<h2 id="next">6. What next</h2>
{T("next")}
<h2 id="appendix-a">Appendix A. Measuring it again</h2>
{T("appendix")}
{prov}
<h2 id="appendix-b">Appendix B. As first published, before adapton-ml#4 and adapton-rs#6</h2>
{T("old_note")}
{MOVED}
<h3 id="old-builds">B.1 The builds, and how the two ports kept the graph</h3>
{T("old_builds")}
{OLD_HTML["builds"]}
{OLD_HTML["repr"]}
{OLD_HTML["paths"]}
<h3 id="old-speed">B.2 First runs and repairs, by size</h3>
{T("old_speed")}
{OLD_HTML["ratio_r"]}
{OLD_HTML["ratio_f"]}
{OLD_HTML["sizes"]}
{OLD_HTML["plain"]}
<h3 id="old-crossovers">B.3 Crossovers</h3>
{T("old_crossovers")}
{OLD_HTML["cross_a"]}
{OLD_HTML["cross_b"]}
<h3 id="old-ksweep">B.4 The chunk level</h3>
{T("old_ksweep")}
{OLD_HTML["k"]}
<h3 id="old-gc">B.5 The garbage collector and flambda</h3>
{T("old_gc")}
{OLD_HTML["gc"]}
<h3 id="old-memory">B.6 Memory</h3>
{T("old_memory")}
{OLD_HTML["mem"]}
{OLD_HTML["tmem"]}
<h3 id="old-profile">B.7 Where the time went</h3>
{T("old_profile")}
{OLD_HTML["profile"]}
<h3 id="rev1">B.8 This afternoon’s revision, beside tonight’s</h3>
{T("rev1")}
{tab_rev1(20)}
</main></body>"""

# every figure and table number appears once, in order of its number within the main body and then appendix B
_f = [m for m in re.findall(r'id="figure-(\d+)"', body)]; _t = [m for m in re.findall(r'id="table-(\d+)"', body)]
assert sorted(_f, key=int) == [str(i) for i in range(1, 22)] and len(set(_f)) == len(_f), _f
assert sorted(_t, key=int) == [str(i) for i in range(1, 21)] and len(set(_t)) == len(_t), _t

G92 = open(os.path.join(ROOT, "092", "gen092.py")).read()
EXTRA = G92[G92.index('EXTRA = """') + 11: G92.index('"""', G92.index('EXTRA = """') + 11)]
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
BUBBLE = open(os.path.join(ROOT, "091", "gen091.py")).read()
BUBBLE = BUBBLE[BUBBLE.index('BUBBLE = """') + 12: BUBBLE.index('</script>"""') + 9]
BUBBLE = BUBBLE.replace("""b.hidden = false; var x""", """if (d.n) { var nl = document.createElement("div"); nl.className = "note"; nl.textContent = d.n; b.appendChild(nl); }
      b.hidden = false; var x""")
MORE = """
.subtitle { color: var(--muted); margin-top: -0.4rem; }
.main-idea { border-left: 4px solid var(--accent); padding: 0.5rem 0.9rem; margin: 1rem 0; background: color-mix(in srgb, var(--accent) 7%, var(--paper)); }
ul.findings li { margin: 0.25rem 0; }
.wrap { overflow-x: auto; max-width: 100%; }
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

# (the series card's thumbnail is drawn by tools/thumb_art.py 096, in build.sh: the camel, the bonsai and the gears)
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
json.dump({"title": TITLE, "blurb": BLURB, "builds": {a: NAME[a] for a in ARMS}, "versions": VERS, "runs": f"Adapton/adapton-ml run {RUN_ID}",
           "same_work": f"{SAME} of {TOT}",
           "first_published": {"runs": f"Adapton/adapton-ml run {OLD_RUN_ID}", "versions": OLD_VERS, "same_work": OLD_SAME, "where": "appendix B"},
           "list_tree": {"runs": f"Adapton/adapton-consensus run {LT_RUN} (bench-listtree)", "K": LT_K, "sizes": LT_SIZES, "counts_agree": f"{LT_SAME} of {LT_TOT}"},
           "standard_bench": {"runs": f"Adapton/adapton-consensus run {SB_RUN} (bench)", "machine": SBM["cpu"], "rounds": SBM["rounds"]},
           "this_afternoon": {"runs": f"Adapton/adapton-ml run {REV1_RUN_ID}; adapton-consensus runs 49661060619, 49661066118", "versions": REV1_VERS, "where": "appendix B.8, Table 20"},
           "heap_fix": {"runs": f"Adapton/adapton-ml run {HF_RUN_ID}", "main": HF_MAIN, "fix": HF_SHA, "where": "section 3.7"},
           "files": ["gen096.py", "ill096.py", "fetch096.py", "text096.py", "data/text.json", "ci-new/", "ci-rev1/", "ci-heapfix/", "data/listtree-49661060619/", "data/bench-49661066118/", "ci/", "ci-variant/", "ci-variant2/", f"data/listtree-{LT_RUN}/", f"data/bench-{SB_RUN}/"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1)
json.dump(NUMALL, open(os.path.join(HERE, "data", "numbers.json"), "w"), indent=0, sort_keys=True)
print("wrote 096/index.html;", updated, f"{len(ROWS)} runs,", "all right" if ALL_OK else "NOT ALL RIGHT", f"; same work {SAME}/{TOT}; list tree counts agree {LT_SAME}/{LT_TOT}")
