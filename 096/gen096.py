#!/usr/bin/env python3
"""^report(96): adapton-ml (OCaml) against adapton-rs (Rust), the same incremental, demand-driven merge sort in both
(^ticket(1063)). Matthew, 2026-12-13: "please create a report that compares the OCaml version of Adapton to the Rust
version".

The measurements are adapton-ml's report96.yml (tools/report96/run.py): report 92's bench in both, on one GitHub runner,
four builds interleaved within each round (Rust; OCaml 5.2; the same OCaml binary with a 4M-word minor heap; OCaml 5.2
with flambda -O3), then a profile of each language's repairs alone. fetch096.py copies a run's artifact into 096/ci.
This page computes its figures and tables from that data and carries the discussion (data/text.json)."""
import html, json, os, re, statistics as st, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import ill096
from ill096 import COL, DASH, plot, bars, hbars
CI = os.path.join(HERE, "ci")
E = lambda s: html.escape(str(s), quote=True)
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
TITLE = "Adapton in OCaml and in Rust: the Same Work, at Different Speeds"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json"))).get("096", "")
RUN = json.load(open(os.path.join(CI, "run.json")))
RUN_ID = open(os.path.join(CI, "RUN")).read().strip()
VERS = dict(l.split(" ", 1) for l in open(os.path.join(CI, "versions.txt")).read().strip().splitlines())
ROWS = [json.loads(l) for l in open(os.path.join(CI, "runs.jsonl")) if l.startswith("{")]
ARMS = [a["name"] for a in RUN["arms"]]
NAME = {"rust": "Rust", "ocaml": "OCaml", "ocaml-s4M": "OCaml, 4M-word minor heap", "flambda": "OCaml, flambda -O3"}
BUILD_NO = {a: i + 1 for i, a in enumerate(ARMS)}
BN = lambda a: f"{BUILD_NO[a]} · {NAME[a]}"
SHORT = {"rust": "Rust", "ocaml": "OCaml", "ocaml-s4M": "OCaml 4M", "flambda": "flambda"}
SB = lambda a: f"{BUILD_NO[a]} {SHORT[a]}"
SIZES = [(n, ks) for n, ks in RUN["demand"]]
KS_N, KS = RUN["ksweep"]
ALL_OK = all(r.get("ok") and not r.get("wrong") for r in ROWS)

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

# ---- the same work: counts per repair equal across the builds, run for run
same = tot = 0
for r in ROWS:
    if r["exp"] == "mem" or r["arm"] == "rust": continue
    o = next((x for x in ROWS if x["exp"] == r["exp"] and x["arm"] == "rust" and x["args"] == r["args"]), None)
    if not o: continue
    tot += 1
    same += o["counts"] == r["counts"] and o["chunks"] == r["chunks"] and o["nodes"] == r["nodes"]

# ---- named numbers for the prose
NUM = {"rows": f"{len(ROWS):,}", "run": RUN_ID, "rounds": str(RUN["rounds"]), "removals": str(RUN["removals"]), "kept": str(RUN["kept"]),
       "same": f"{same:,}", "same_of": f"{tot:,}", "machine": RUN.get("machine", ""), "rustc": VERS.get("rustc", "").replace("rustc ", ""),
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
            for a in ARMS[1:]:
                ca = cell("demand", a, n, k, d)
                if not ca: continue
                tag = {"ocaml": "ml", "ocaml-s4M": "s4", "flambda": "fl"}[a]
                NUM[q + f"_{tag}_rep"] = ms(ca["repair"]); NUM[q + f"_{tag}_first"] = ms(ca["build"])
                NUM[q + f"_{tag}_rx"] = rx(ca["repair"], cr["repair"]); NUM[q + f"_{tag}_fx"] = rx(ca["build"], cr["build"])
                ratios.setdefault((a, "repair", d), []).append(ca["repair"] / cr["repair"])
                ratios.setdefault((a, "first", d), []).append(ca["build"] / cr["build"])
    cr = cell("demand", "rust", n, ks[0], "all"); co = cell("demand", "ocaml", n, ks[0], "all")
    if cr and co: NUM[f"{t}_plain_rs"] = ms(cr["plain"]); NUM[f"{t}_plain_ml"] = ms(co["plain"]); NUM[f"{t}_plain_rx"] = rx(co["plain"], cr["plain"])
for (a, what, d), xs in ratios.items():
    tag = {"ocaml": "ml", "ocaml-s4M": "s4", "flambda": "fl"}[a]
    NUM[f"{tag}_{what}_{d.replace(':', '').replace('.', '')}_lo"] = f"{min(xs):.1f}"; NUM[f"{tag}_{what}_{d.replace(':', '').replace('.', '')}_hi"] = f"{max(xs):.1f}"
    NUM[f"{tag}_{what}_{d.replace(':', '').replace('.', '')}_med"] = f"{st.median(xs):.1f}"

# crossovers (each language against its own plain sort), the K sweep, GC and memory, for the prose
def cross(c):
    return None if c["plain"] <= c["repair"] else (c["build"] - c["plain"]) / (c["plain"] - c["repair"])
for n, ks in SIZES:
    for k in ks:
        for d in ("one", "all"):
            for a, tag in (("rust", "rs"), ("ocaml", "ml"), ("ocaml-s4M", "s4")):
                c = cell("demand", a, n, k, d)
                if c:
                    x = cross(c); q = f"n{n // 1000}k_k{k}_{d}_{tag}"
                    NUM[q + "_cross"] = "never" if x is None else f"{x:.2f}"; NUM[q + "_over"] = f"{c['build'] / c['plain']:.2f}"
                    if c.get("minor_words"):
                        NUM[q + "_alloc"] = f"{c['minor_words'] / 1e6:.1f}"; NUM[q + "_prom"] = f"{c['promoted'] / 1e6:.1f}"; NUM[q + "_minors"] = f"{c['minors']:.0f}"
for k in KS:
    for d in ("one", "all"):
        cr, co = cell("ksweep", "rust", KS_N, k, d), cell("ksweep", "ocaml", KS_N, k, d)
        if cr and co:
            NUM[f"ks{k}_{d}_rs"] = ms(cr["repair"]); NUM[f"ks{k}_{d}_ml"] = ms(co["repair"]); NUM[f"ks{k}_{d}_rx"] = f"{co['repair'] / cr['repair']:.1f}×"
def _mem_nums():
    for n, k, arms in RUN["mem"]:
        for arm in arms:
            for a, tag in (("rust", "rs"), ("ocaml", "ml"), ("ocaml-s4M", "s4"), ("flambda", "fl")):
                v = mem_growth(a, n, k, arm)
                if v is not None: NUM[f"mem_n{n // 1000}k_{arm}_{tag}"] = f"{v:.2f}"
            v = live_growth("ocaml", n, k, arm)
            if v is not None: NUM[f"live_n{n // 1000}k_{arm}"] = f"{v:+.2f}"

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
    cap = (f"Builds 2, 3 and 4 against build 1: {w} in each OCaml build ÷ the same in Rust, against the input's size, each size at its first K, "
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
    cap = (f"Builds 1 and 2, {n:,} elements, K = {k}: total time against edits. A solid or dotted line is the first run with a DCG, then a repair per edit "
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
    cap = (f"Builds 1, 2 and 4, {KS_N:,} elements: a repair against the chunk level K (a chunk holds about 2<sup>K</sup> elements), for the first chunk "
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

def fig_mem(num):
    groups = []
    for n, k, arms in RUN["mem"]:
        for arm in arms:
            if arm == "plain": continue
            g = [(NAME[a], COL[a], mem_growth(a, n, k, arm)) for a in ("rust", "ocaml", "flambda")]
            if all(v is not None for _, _, v in g): groups.append((f"{n // 1000}k, {LAB.get(arm, arm)}", g))
    cap = (f"Builds 1, 2 and 4: resident memory's growth an edit over {RUN['kept']} kept removals (no scratch), at 100,000 and 1,000,000 elements, K = 12, "
           f"for the first chunk and the whole output. OCaml's live heap over the same edits is flat (Table 6). Medians over rounds, run {RUN_ID}.")
    return bars(num, "Resident memory's growth over kept edits", groups, "MB an edit", cap, yfmt=lambda v: f"{v:.2f}")

PROF_RUN = open(os.path.join(CI, "PROFILE_RUN")).read().strip() if os.path.exists(os.path.join(CI, "PROFILE_RUN")) else RUN_ID
PROF_NOTE = f"perf at 999 Hz, full call stacks, 100,000 elements, K = 12, the whole output, 600 removals; run {PROF_RUN}."
def profile(a):
    p = os.path.join(CI, f"profile-{a}.json")
    try: return json.load(open(p))
    except Exception: return None
# what each function in a repair's profile does (the profile's own groups, by name, missed OCaml's anonymous functions)
GROUPS = [
    ("the merge's loop", r"Level_tree\.loop|chunk_merge"),
    ("the leaf sort (stable sort, its comparison)", r"Array\.loop|Array\.isortto|Array\.merge|Array\.sortto|stable_sort|level_tree\.ml:161|Level_tree\.fun_1252|Array\.fill"),
    ("calls of the comparator closure", r"caml_apply|caml_curry|nat_le"),
    ("lists made into arrays", r"List\.rev|Array\.list_length|Array\.of_list|Array\.tolist|List\.length"),
    ("the graph's maps and sets", r"Stdlib\.Map|Stdlib\.Set|Engine\.find_opt|Engine\.|im_rc|hamt"),
    ("symbols (compare, hash)", r"Symbol\.|Siphash"),
]
def groups(p):
    out = {g: 0.0 for g, _ in GROUPS}; out["other"] = 0.0
    for t in p["top"]:
        g = next((g for g, rx in GROUPS if re.search(rx, t["function"])), "other")
        out[g] += t["share"]
    out["other"] += max(0.0, 100 - sum(t["share"] for t in p["top"]))
    return [(g, v) for g, v in out.items() if v >= 0.3]
for a, tag in (("ocaml", "ml"), ("flambda", "fl")):
    pp = profile(a)
    if pp and pp.get("in_repairs"):
        for g, v in groups(pp): NUM[f"prof_{tag}_" + re.sub(r"[^a-z]+", "_", g.split(" (")[0]).strip("_")] = f"{v:.0f}"
        NUM[f"prof_{tag}_samples"] = f"{pp['in_repairs']:,}"
        NUM[f"prof_{tag}_loop"] = f"{next((t['share'] for t in pp['top'] if 'Level_tree.loop' in t['function']), 0):.0f}"
rp = profile("rust")
NUM["prof_rs_samples"] = f"{rp['samples']:,}" if rp else "no"
def fig_profile(num):
    panels = []
    for a in ("ocaml", "flambda"):
        p = profile(a)
        if p and p.get("in_repairs"): panels.append((f"{BN(a)} ({p['in_repairs']:,} samples)", COL[a], groups(p)))
    cap = (f"Builds 2 and 4 (build 1's profile caught no samples in its repairs): where a repair's time goes, as shares of the samples taken in the timed part of a repair (under the removal or the force "
           f"of the output; not the bench's check or the read-back), each counted for the function it was in, grouped by kind of work. {PROF_NOTE}")
    return hbars(num, "Where each build's repairs spend their time, by kind of work", panels, cap) if panels else "<p><b>The profile is missing from this run.</b></p>"

_mem_nums()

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
    return table(head, body, f"Each size at its first K: the first run with a DCG and a repair (medians over every removal and round), each OCaml build with its ratio to Rust's. The {RUN['ci_run'] if 'ci_run' in RUN else 'CI'}'s demand sweep, run {RUN_ID}.", num)
def tab_plain(num):
    body = []
    for n, ks in SIZES:
        cr, co = cell("demand", "rust", n, ks[0], "all"), cell("demand", "ocaml", n, ks[0], "all")
        if cr and co: body.append([f"{n:,}", ms(cr["plain"]), ms(co["plain"]), rx(co["plain"], cr["plain"])])
    return table(["elements", "plain sort, build 1 (Rust)", "plain sort, build 2 (OCaml)", "OCaml ÷ Rust"], body,
                 "The baseline, each language's own array merge sort from scratch (medians over every run at the size).", num)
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
                 f"Memory over {RUN['kept']} kept removals (no scratch): resident memory's growth an edit in each build, and OCaml's live heap's (after a full major collection, outside the clock).", num)
def tab_gc(num):
    body = []
    for n, ks in SIZES:
        k = ks[0]
        for d in ("one", "all"):
            co, c4 = cell("demand", "ocaml", n, k, d), cell("demand", "ocaml-s4M", n, k, d)
            if co and co.get("minor_words"):
                body.append([f"{n:,}", str(k), LAB[d], f"{co['minor_words']:,.0f}", f"{co['promoted']:,.0f}", f"{co['minors']:,.0f}",
                             f"{c4['minors']:,.0f}" if c4 and c4.get("minors") is not None else "—", rx(c4["repair"], co["repair"]) if c4 else "—"])
    return table(["elements", "K", "demand", "words allocated a repair", "words promoted a repair", "minor collections a repair, build 2", "the same, build 3", "repair, build 3 ÷ build 2"], body,
                 "OCaml's garbage collector in a repair (medians over removals): what a repair allocates and promotes, its minor collections at the default minor heap (256k words) and at 4M words, and what the bigger heap does to the repair's time.", num)
BUILDS = table(["build", "what", "how"], [
    [BN("rust"), f"adapton-rs at <code>{NUM['rs_sha']}</code>", f"rustc {E(NUM['rustc'])}, release profile"],
    [BN("ocaml"), f"adapton-ml at <code>{NUM['ml_sha']}</code>", f"OCaml {E(NUM['ocaml_v'])}, dune's release profile (no flambda)"],
    [BN("ocaml-s4M"), "build 2's binary", "run with <code>OCAMLRUNPARAM=s=4M</code>: a minor heap of 4M words (32 MB), sixteen times the default"],
    [BN("flambda"), "adapton-ml, the same commit", f"OCaml {E(VERS.get('ocaml-flambda', '').split(' ')[0])} with flambda, <code>-O3</code>"],
], f"The four builds, all run on one runner ({E(NUM['machine'])}), interleaved within each round.", 1)
REPR = table(["", "adapton-rs (Rust)", "adapton-ml (OCaml)"], [
    ["the graph's maps", "im-rc's persistent hash array mapped tries (32-way nodes)", "OCaml's <code>Map</code> and <code>Set</code>: persistent balanced binary trees"],
    ["a value", "<code>Rc&lt;dyn DynVal&gt;</code>: reference-counted, typed at run time by a downcast", "<code>Obj.t</code>: any OCaml value, untyped"],
    ["is it the same value?", "the type's own <code>Eq</code>, through <code>eq_dyn</code>", "OCaml's structural <code>compare</code>, which stops at physically equal parts"],
    ["a thunk", "a function pointer and its arguments", "a function (physically) and its argument"],
    ["memory", "freed when the last reference goes (reference counts)", "a generational garbage collector"],
    ["the merge sort, the names, the levels", "the same, item for item (adapton-consensus)", "the same, item for item (adapton-consensus)"],
], "How the two ports keep the same graph.", 2)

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
                 f"Build {b}, {V['display'][7:]}, beside builds 1 and 2 measured in the same run ({V['id']}): a repair and the first run, each size at its first K; medians over every removal and round. “Build {b} ÷ 2” is build {b}'s repair time over build 2's: below 1×, the variant is faster.", num)
def fig_variant(V, num):
    ser = []; VROWS, VNAME, b = V["rows"], V["name"], V["build"]
    for a in ("ocaml", VNAME):
        for d in ("one", "all"):
            pts = [(n, cell("demand", a, n, ks[0], d, VROWS)["repair"] / cell("demand", "rust", n, ks[0], d, VROWS)["repair"]) for n, ks in SIZES if cell("demand", a, n, ks[0], d, VROWS)]
            ser.append((f"{SB(a)}, {LAB[d]}", COL[a], "" if d == "all" else "3 3", pts))
    cap = (f"Builds 2 and {b} against build 1, measured together in run {V['id']}: a repair in OCaml ÷ the same in Rust, with the merge's list (build 2) and {V['display'][7:]} (build {b}), "
           f"each size at its first K, the first chunk (dotted) and the whole output (solid). Hover a point for its numbers.")
    return plot(num, f"OCaml ÷ Rust, a repair, build 2 and build {b}", ser, "elements (log scale)", "OCaml ÷ Rust, a repair", cap, xlog=True,
                xticks=[n for n, _ in SIZES], xfmt=lambda n: f"{n:,}", yfmt=lambda v: f"{v:.2f}×", ymin=0, legend_right=170)

TEXT = json.load(open(os.path.join(HERE, "data", "text.json"))) if os.path.exists(os.path.join(HERE, "data", "text.json")) else {}
def T(k):
    v = TEXT.get(k, "<p><b>Being written.</b></p>")
    miss = [m for m in re.findall(r"\{\{(\w+)\}\}", v) if m not in NUM]
    if miss: raise SystemExit(f"text {k}: no number for {miss}")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: NUM[m.group(1)], v)

n_big = SIZES[-1][0]; n_mid = next((n for n, _ in SIZES if n == 100000), SIZES[0][0])
k_mid = next((ks[0] for n, ks in SIZES if n == n_mid), 12); k_big = SIZES[-1][1][0]
body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 096 · OCaml and Rust, incremental computation · 2026-12-13, revised {updated} MST · <span class="wip">work in progress</span> · ^ticket(1063), after <a href="../094/">report 094</a> and <a href="../095/">report 095</a></p>
<h1>{TITLE}</h1>
<p class="subtitle">Matthew, 2026-12-13: “please create a report that compares the OCaml version of Adapton to the Rust version”.</p>
{T("main_idea")}
{T("findings")}
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#intro">Two ports of one semantics</a></li>
<li>2. <a href="#background">Background</a><ol style="list-style: none"><li>2.1 <a href="#bg-shared">What the two share</a></li><li>2.2 <a href="#bg-differ">How they keep the graph</a></li></ol></li>
<li>3. <a href="#experiments">Experiments</a><ol style="list-style: none"><li>3.1 <a href="#setup">Setup</a></li><li>3.2 <a href="#same-work">The same work</a></li><li>3.3 <a href="#speed">First runs and repairs, by size</a></li><li>3.4 <a href="#crossovers">Crossovers</a></li><li>3.5 <a href="#ksweep">The chunk level</a></li><li>3.6 <a href="#gc">The garbage collector and flambda</a></li><li>3.7 <a href="#memory">Memory</a></li><li>3.8 <a href="#profile">Where the time goes</a></li>{'<li>3.9 <a href="#variant">A variant: the merge into a Dynarray</a></li>' if any(V['build'] == 5 for V in VARIANTS) else ''}{'<li>3.10 <a href="#variant2">A variant: the merge into a scratch array</a></li>' if any(V['build'] == 6 for V in VARIANTS) else ''}</ol></li>
<li>4. <a href="#why">Why OCaml is slower</a></li>
<li>5. <a href="#next">What next</a></li>
<li>Appendix A. <a href="#appendix-a">Measuring it again</a></li>
</ol>
<h2 id="intro">1. Two ports of one semantics</h2>
{T("intro")}
<h2 id="background">2. Background</h2>
<h3 id="bg-shared">2.1 What the two share</h3>
{T("bg_shared")}
{ill096.fig_dcg(nf())}
{T("bg_shared2")}
<h3 id="bg-differ">2.2 How they keep the graph</h3>
{T("bg_differ")}
{REPR}
{ill096.fig_paths(nf())}
{T("bg_differ2")}
<h2 id="experiments">3. Experiments</h2>
<h3 id="setup">3.1 Setup</h3>
{T("setup")}
{BUILDS.replace("</table></div>", "".join(f"<tr><td>{V['build']} · {V['display']}</td><td>adapton-ml's <code>{V['branch']}</code> branch at <code>{NUM[V['pfx'] + 'sha']}</code></td><td>as build 2; measured in a run of its own (run {V['id']}) beside builds 1 and 2, and compared only with them (3.{V['build'] + 4})</td></tr>" for V in VARIANTS) + "</table></div>")}
<h3 id="same-work">3.2 The same work</h3>
{T("same_work")}
<h3 id="speed">3.3 First runs and repairs, by size</h3>
{T("speed")}
{fig_ratio(nf(), "repair")}
{fig_ratio(nf(), "build")}
{T("speed2")}
{tab_sizes(3)}
{tab_plain(4)}
<h3 id="crossovers">3.4 Crossovers</h3>
{T("crossovers")}
{fig_cross(nf(), n_mid, k_mid)}
{fig_cross(nf(), n_big, k_big)}
<h3 id="ksweep">3.5 The chunk level</h3>
{T("ksweep")}
{fig_k(nf())}
<h3 id="gc">3.6 The garbage collector and flambda</h3>
{T("gc")}
{tab_gc(5)}
<h3 id="memory">3.7 Memory</h3>
{T("memory")}
{fig_mem(nf())}
{tab_mem(6)}
<h3 id="profile">3.8 Where the time goes</h3>
{T("profile")}
{fig_profile(nf())}
{chr(10).join(chr(10).join([chr(60) + f'h3 id="{"variant" if V["build"] == 5 else "variant2"}"' + chr(62) + ("3.9 A variant: the merge into a Dynarray" if V["build"] == 5 else "3.10 A variant: the merge into a scratch array") + chr(60) + "/h3" + chr(62),
    T("variant" if V["build"] == 5 else "variant3"), fig_variant(V, nf()), tab_variant(V, 8 if V["build"] == 5 else 9), T("variant2" if V["build"] == 5 else "variant4")]) for V in VARIANTS)}
<h2 id="why">4. Why OCaml is slower</h2>
{T("why")}
<h2 id="next">5. What next</h2>
{T("next")}
<h2 id="appendix-a">Appendix A. Measuring it again</h2>
{T("appendix")}
{table(["", ""], [["data", f'<a href="https://github.com/Adapton/adapton-ml/actions/runs/{RUN_ID}">Adapton/adapton-ml run {RUN_ID}</a>, the <code>report96</code> artifact (copied in <a href="https://github.com/matthewhammer/hazel-performance-analysis/tree/main/096/ci">096/ci</a>)'], ["code", f"adapton-ml <code>{NUM['ml_sha']}</code>, adapton-rs <code>{NUM['rs_sha']}</code>"], ["runner", E(NUM["machine"])], ["rounds", f"{RUN['rounds']} rounds; {RUN['removals']} removals a run, each repaired in scratch from the first run; {RUN['kept']} kept removals in the memory runs"], ["results checked", f"{len(ROWS):,} runs, every result compared with a sort from scratch: " + ("all right" if ALL_OK else "<b>NOT ALL RIGHT</b>")]], "Where the numbers come from.", 7)}
</main></body>'''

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
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + MORE + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))

# (the series card's thumbnail is drawn by tools/thumb_art.py 096, in build.sh: the camel, the bonsai and the gears)
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
json.dump({"title": TITLE, "blurb": BLURB, "builds": {a: NAME[a] for a in ARMS}, "versions": VERS, "runs": f"Adapton/adapton-ml run {RUN_ID}",
           "same_work": f"{same} of {tot}", "files": ["gen096.py", "ill096.py", "fetch096.py", "data/text.json", "ci/"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1)
print("wrote 096/index.html;", updated, f"{len(ROWS)} runs,", "all right" if ALL_OK else "NOT ALL RIGHT", f"; same work {same}/{tot}")
