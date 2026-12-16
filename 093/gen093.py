#!/usr/bin/env python3
"""^report(93): Fumola and Rust side by side (^ticket(1031)). Matthew, 2026-12-12: "write 93 as the Fumola vs Rust
comparison"; "it only makes sense to compare within one language exec env, when talking about the benefits of a DCG,
and let's confirm this claim with data." Report 92's program, in Fumola (its data, 092/data) and in Rust over adapton_rs
(Adapton/adapton-rs's report 92 sweep on GitHub's runners, 093/data/rust-gh): the same input, symbols, levels, chunks
and trees. Each language's DCG against its own plain runs; across the languages, the plain runs only. Writes 093/index.html."""
import glob, html, json, math, os, re, statistics as st, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "087"))
from _panel import panel, key
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
TITLE = "Fumola and Rust, Side by Side: A DCG's Benefit Is Measured Within One Language"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json"))).get("093", "")
F_DIR = os.path.join(ROOT, "092", "data")
# Rust, twice: the run this report now reads (adapton-rs after Adapton/adapton-rs#6 and #7), and the run it first
# published (appendix B). Fumola's half is report 92's data, unchanged: its engine's speed has not changed since.
R_NEW = os.path.join(HERE, "data", "rust-gh-v4", "report92-rust-50000", "data"); R_NEW_RUN = open(os.path.join(HERE, "data", "rust-gh-v4", "RUN")).read().strip()
R_OLD = os.path.join(HERE, "data", "rust-gh", "report92-rust", "data"); R_OLD_RUN = "49025834766"
F_META = json.load(open(os.path.join(F_DIR, "runs.json")))
DORDER = ["one", "frac:0.02", "frac:0.1", "frac:0.25", "frac:0.5", "all"]
DLAB = {"one": "#one", "frac:0.02": "#fraction 0.02", "frac:0.1": "#fraction 0.1", "frac:0.25": "#fraction 0.25", "frac:0.5": "#fraction 0.5", "all": "#all"}
LANGS = ("fumola", "rust")
LNAME = {"fumola": "Fumola", "rust": "Rust"}

def rows_of(path):
    out = []
    for l in open(path):
        if l.startswith("{") and '"n"' in l:
            r = json.loads(l)
            if r.get("ok") and not r.get("wrong"): out.append(r)
    return out
def cell(rows, k, d=None):
    rs = [r for r in rows if r["K"] == k and (d is None or (r.get("frac") or r.get("demand")) == d)]
    if not rs: return None
    rep = st.median(st.median(r["stream_us"][1:]) for r in rs) / 1e3
    c = {"plain": st.median(r["plain"] for r in rs) / 1e3, "build": st.median(r["build"] for r in rs) / 1e3, "repair": rep,
         "ptsort": st.median(r["ptsort"] for r in rs) / 1e3, "pmin": st.median(r["pmin"] for r in rs) / 1e3, "ptmin": st.median(r["ptmin"] for r in rs) / 1e3,
         "ptmin_lo": min(r["ptmin"] for r in rs) / 1e3, "ptmin_hi": max(r["ptmin"] for r in rs) / 1e3,
         "elems": st.median(r.get("delems", 0) for r in rs), "chunks": rs[0]["chunks"], "rounds": len(rs)}
    c["over"] = c["build"] / c["plain"]
    c["cross"] = (c["build"] - c["plain"]) / (c["plain"] - c["repair"]) if c["plain"] > c["repair"] else None
    return c
def load(d):
    rows = [r for f in sorted(glob.glob(os.path.join(d, "report92-k*.jsonl"))) for r in rows_of(f)]
    mins = rows_of(os.path.join(d, "report92-min.jsonl"))
    return {"C": {(k, dd): cell(rows, k, dd) for k in (8, 12) for dd in DORDER}, "M": {k: cell(mins, k) for k in (4, 6, 8, 10, 12)},
            "mem": [json.loads(l) for l in open(os.path.join(d, "report92-mem.jsonl")) if '"arm"' in l],
            "meta": json.load(open(os.path.join(d, "run.json"))) if os.path.exists(os.path.join(d, "run.json")) else {}}
SETS = {"fumola": load(F_DIR), "rust": load(R_NEW), "rust0": load(R_OLD)}
R_META = SETS["rust"]["meta"]; O_META = SETS["rust0"]["meta"]
def pair(rk="rust"):
    """the two languages' data: Fumola's, and Rust's from the run named (rust: now; rust0: as first published)"""
    return {"fumola": SETS["fumola"], "rust": SETS[rk]}
DATA = pair("rust")
C = lambda lang, k, d, D=None: (D or DATA)[lang]["C"].get((k, d))
N = 50000
assert R_META["n"] == N and O_META["n"] == N
ROUNDS = {t: sorted({c["rounds"] for c in SETS[t]["C"].values() if c}) for t in SETS}
assert all(len(v) == 1 for v in ROUNDS.values()), ROUNDS
# what each figure and table plots: the builds, by run (plain text for captions, linked in Table 6)
import datetime
def mst(when):
    """a run's "YYYY-MM-DD HH:MM UTC" as Mountain Standard Time (UTC-7; December)"""
    return (datetime.datetime.strptime(when, "%Y-%m-%d %H:%M UTC") - datetime.timedelta(hours=7)).strftime("%Y-%m-%d %H:%M MST")
BUILD = {"fumola": f"Fumola {F_META['sha'][:10]} (Adapton/fumola run {F_META['run']}, measured 2026-12-12)",
         "rust": f"adapton-rs {R_META['sha'][:10]} (Adapton/adapton-rs run {R_NEW_RUN}, measured {mst(R_META['when'])[:10]}, after adapton-rs#6 and #7)",
         "rust0": f"adapton-rs {O_META['sha'][:10]} (Adapton/adapton-rs run {R_OLD_RUN}, measured {mst(O_META['when'])[:10]}, before adapton-rs#6)"}
assert mst(R_META["when"])[:10] == "2026-12-15" and mst(O_META["when"])[:10] == "2026-12-12"      # the prose names these two days
def builds(rk): return f"Builds: {BUILD['fumola']}; {BUILD[rk]}."

def cross(build, plain, repair):
    return (build - plain) / (plain - repair) if plain > repair else None
def cr(x): return "never" if x is None else "at once" if x <= 0 else f"{x:.2f}" if x < 10 else f"{x:,.0f}"
def ms(x): return "—" if x is None else (f"{x:,.0f} ms" if x >= 100 else f"{x:.1f} ms" if x >= 1 else f"{x * 1000:.0f} µs")
def ratio(x): return f"{x:.2f}×" if x < 10 else f"{x:,.0f}×"
def plain_med(t): return st.median(c["plain"] for c in SETS[t]["C"].values() if c)

# ---- the numbers the prose names ({{name}} in data/text.json): f = Fumola, r = Rust now, o = Rust as first published
NUM = {}
TAGS = (("f", "fumola"), ("r", "rust"), ("o", "rust0"))
for p, t in TAGS:
    S = SETS[t]
    for k in (8, 12):
        for d in DORDER:
            c = S["C"].get((k, d))
            if not c: continue
            n_ = f"{p}{k}_{d.replace('frac:0.', 'f').replace(':', '')}"
            NUM[n_ + "_over"] = f"{c['over']:.2f}"; NUM[n_ + "_cross"] = cr(c["cross"]); NUM[n_ + "_rep"] = ms(c["repair"]); NUM[n_ + "_save"] = f"{c['plain'] / c['repair']:.1f}"
            NUM[n_ + "_tree"] = f"{c['build'] / c['ptsort']:.2f}"; NUM[n_ + "_elems"] = f"{c['elems']:,.0f}"; NUM[n_ + "_first"] = ms(c["build"])
            NUM[n_ + "_extra"] = ms(c["build"] - c["plain"])
    NUM[f"{p}_plain"] = ms(plain_med(t))
    NUM[f"{p}_ptsort"] = ms(st.median(c["ptsort"] for c in S["C"].values() if c))
    NUM[f"{p}_rounds"] = str(ROUNDS[t][0])
    for k, c in S["M"].items():
        if c:
            NUM[f"{p}min{k}_tree"] = f"{c['build'] / c['ptmin']:.2f}" if c["build"] / c["ptmin"] < 10 else f"{c['build'] / c['ptmin']:,.0f}"
            NUM[f"{p}min{k}_rep"] = ms(c["repair"]); NUM[f"{p}min{k}_first"] = ms(c["build"]); NUM[f"{p}min{k}_ptmin"] = ms(c["ptmin"])
            NUM[f"{p}min{k}_cross"] = cr(cross(c["build"], c["ptmin"], c["repair"])); NUM[f"{p}min{k}_lo"] = ms(c["ptmin_lo"]); NUM[f"{p}min{k}_hi"] = ms(c["ptmin_hi"])
            NUM[f"{p}min{k}_save"] = f"{c['ptmin'] / c['repair']:.1f}"
            NUM[f"{p}min{k}_leaf"] = ms((c["build"] - c["ptmin"]) / c["chunks"]); NUM[f"{p}min{k}_rounds"] = str(c["rounds"]); NUM[f"{p}min{k}_leaves"] = f"{c['chunks']:,}"
    # which of the two levels pays soonest, and which repairs fastest, at the two ends of the demand
    for d in ("one", "all"):
        cs = {k: S["C"][(k, d)] for k in (8, 12)}
        NUM[f"{p}_{d}_soonK"] = str(min(cs, key=lambda k: cs[k]["cross"] if cs[k]["cross"] is not None else 1e9)); NUM[f"{p}_{d}_fastK"] = str(min(cs, key=lambda k: cs[k]["repair"]))
f_plain = plain_med("fumola"); r_plain = plain_med("rust"); o_plain = plain_med("rust0")
NUM["plain_gap"] = f"{f_plain / r_plain:,.0f}"; NUM["o_plain_gap"] = f"{f_plain / o_plain:,.0f}"
NUM["chip_ratio"] = f"{r_plain / o_plain:.2f}"        # the same plain program on the two runs' runners
_g = lambda t, k, d: SETS["fumola"]["C"][(k, d)]["repair"] / SETS[t]["C"][(k, d)]["repair"]
NUM["rep_gap8"] = f"{_g('rust', 8, 'all'):,.0f}"; NUM["o_rep_gap8"] = f"{_g('rust0', 8, 'all'):,.0f}"
NUM["rep_gap8_one"] = f"{_g('rust', 8, 'one'):,.0f}"; NUM["o_rep_gap8_one"] = f"{_g('rust0', 8, 'one'):,.0f}"
NUM["rep_gap_moved"] = f"{_g('rust', 8, 'all') / _g('rust0', 8, 'all'):.1f}"
NUM["f8_all_rep_over_rplain"] = f"{C('fumola', 8, 'all')['repair'] / r_plain:.1f}"
NUM["f_machine"] = "GitHub ubuntu-latest (AMD EPYC 9V74 for its K = 12 job)"; NUM["r_machine"] = E(R_META.get("machine", "")); NUM["o_machine"] = E(O_META.get("machine", ""))
_chip = lambda m: E(m.get("machine", "").split(",")[0].split(" Processor")[0].rsplit(" ", 1)[0])       # "AMD EPYC 7763 64-Core Processor, 4 cores, ..." -> "AMD EPYC 7763"
NUM["r_chip"] = _chip(R_META); NUM["o_chip"] = _chip(O_META)
NUM["r_sha"] = f"<code>{R_META['sha'][:10]}</code>"; NUM["o_sha"] = f"<code>{O_META['sha'][:10]}</code>"; NUM["f_sha"] = f"<code>{F_META['sha'][:10]}</code>"
NUM["r_run"] = f'<a href="https://github.com/Adapton/adapton-rs/actions/runs/{R_NEW_RUN}">{R_NEW_RUN}</a>'; NUM["o_run"] = f'<a href="https://github.com/Adapton/adapton-rs/actions/runs/{R_OLD_RUN}">{R_OLD_RUN}</a>'
NUM["r_when"] = mst(R_META["when"])[:10]; NUM["o_when"] = mst(O_META["when"])[:10]
# the claims the prose makes about how the two languages and the two Rust runs stand, checked here so a new run that
# breaks one stops the build instead of leaving a stale sentence
_fc, _rc, _oc = (lambda k, d, t=t: SETS[t]["C"][(k, d)] for t in ("fumola", "rust", "rust0"))
assert all(_rc(8, d)["cross"] < _fc(8, d)["cross"] for d in DORDER), "Rust no longer pays sooner than Fumola at K = 8 at every demand"
assert all(_oc(8, d)["cross"] > _fc(8, d)["cross"] for d in DORDER)
assert all(_fc(8, d)["cross"] < _fc(12, d)["cross"] and _fc(8, d)["repair"] < _fc(12, d)["repair"] for d in DORDER), "Fumola: K = 8 no longer best at every demand"
assert all(_rc(8, d)["repair"] < _rc(12, d)["repair"] for d in DORDER), "Rust: K = 8 no longer repairs fastest at every demand"
assert all(_rc(12, d)["cross"] < _rc(8, d)["cross"] for d in ("frac:0.1", "frac:0.25", "frac:0.5", "all")) and NUM["r_all_soonK"] == "12", "Rust: K = 12 no longer pays sooner from a tenth of the output up"
assert all(_rc(8, d)["cross"] < _rc(12, d)["cross"] for d in ("one", "frac:0.02"))
assert abs(_rc(8, "one")["cross"] - _rc(12, "one")["cross"]) < 0.1, "Rust, #one: the two levels' crossovers are no longer a tie"
assert all(_rc(12, d)["cross"] > _oc(12, d)["cross"] for d in DORDER), "Rust, K = 12: no longer later than first published"
assert _rc(12, "all")["cross"] > 1 > _rc(12, "frac:0.5")["cross"]
for k in (8, 12):
    for d in DORDER: assert _fc(k, d)["elems"] == _rc(k, d)["elems"] == _oc(k, d)["elems"], "the languages no longer hold the same prefix"
_rm = SETS["rust"]["M"]; _om = SETS["rust0"]["M"]
assert all(cross(c["build"], c["ptmin"], c["repair"]) is None for c in _om.values())
assert all(cross(_rm[k]["build"], _rm[k]["ptmin"], _rm[k]["repair"]) is None for k in (10, 12)) and all(cross(_rm[k]["build"], _rm[k]["ptmin"], _rm[k]["repair"]) > 20 for k in (4, 6))
assert _rm[8]["ptmin_lo"] < _rm[8]["repair"] < _rm[8]["ptmin_hi"], "Rust, minimum, K = 8: the repair is no longer inside the plain reduction's spread"
assert all(_rm[k]["build"] < _om[k]["build"] for k in (4, 6, 8)) and all(_rm[k]["build"] > _om[k]["build"] for k in (10, 12))
NUM["r_all_k_cross"] = f"{(_rc(8, 'all')['build'] - _rc(12, 'all')['build']) / (_rc(12, 'all')['repair'] - _rc(8, 'all')['repair']):.0f}"
def mem_growth(t, arm, k):
    rs = [r for r in SETS[t]["mem"] if r["arm"] == arm and r["K"] == k and r.get("ok")]
    if not rs: return None
    n = min(len(r["edits"]) for r in rs)
    return (st.median(r["edits"][n - 1][2] for r in rs) - st.median(r["edits"][0][2] for r in rs)) / 1024 / (n - 1)
def mem_at(t, arm, k):
    rs = [r for r in SETS[t]["mem"] if r["arm"] == arm and r["K"] == k and r.get("ok")]
    return st.median(r["edits"][0][2] for r in rs) / 1024 if rs else None
for p, t in TAGS:
    for arm, k, n_ in (("sort all", 8, "all8"), ("sort all", 12, "all12"), ("sort one chunk", 8, "one8"), ("least", 8, "least8"), ("plain", 8, "plain8")):
        g = mem_growth(t, arm, k); NUM[f"{p}mem_{n_}"] = "—" if g is None else f"{max(0.0, g):.2f}"
        a = mem_at(t, arm, k); NUM[f"{p}mem_{n_}_at"] = "—" if a is None else f"{a:,.0f}"

# ---- (Matthew, 2026-12-12: "let's extend each report (92 and 93) rather than overwrite them"; "we need to tune each system/language")
# 100,000 elements, each language at the two levels its own K sweep picked: Fumola's in 092/data/n100000, Rust's in 094/n100000
R100_NEW = os.path.join(ROOT, "094", f"run-{R_NEW_RUN}", "n100000", "data")       # report 94's sweep of the rebuilt engine, the same run as R_NEW
R100_OLD = next(d for d in (os.path.join(ROOT, "094", "first-published", "n100000", "data"), os.path.join(ROOT, "094", "n100000", "data")) if os.path.exists(d))
def load100(d):
    rows = [r for f in sorted(glob.glob(os.path.join(d, "report92-k*.jsonl"))) for r in rows_of(f)]
    ks = sorted({r["K"] for r in rows}); meta = json.load(open(os.path.join(d, "runs.json")))
    assert meta.get("n", 100000) == 100000
    return {"KS": ks, "C": {(k, dd): cell(rows, k, dd) for k in ks for dd in DORDER}, "run": meta["run"], "sha": meta.get("sha", ""), "machine": meta.get("machine", "")}
SETS100 = {"fumola": load100(os.path.join(ROOT, "092", "data", "n100000")), "rust": load100(R100_NEW), "rust0": load100(R100_OLD)}
assert SETS100["rust"]["sha"] == R_META["sha"] and SETS100["rust"]["run"] == R_NEW_RUN and SETS100["rust0"]["sha"].startswith("c006a6409a")
BUILD100 = {"fumola": f"Fumola, report 92’s run at this size (Adapton/fumola run {SETS100['fumola']['run']})",
            "rust": f"adapton-rs {SETS100['rust']['sha'][:10]} (Adapton/adapton-rs run {SETS100['rust']['run']}, its report 94 job, after adapton-rs#6 and #7)",
            "rust0": f"adapton-rs {SETS100['rust0']['sha'][:10]} (Adapton/adapton-rs run {SETS100['rust0']['run']}, 2026-12-12, before adapton-rs#6)"}
def tab_100k(num, rk="rust", pre=""):
    body = []
    for lang, t in (("fumola", "fumola"), ("rust", rk)):
        g = SETS100[t]
        for k in g["KS"]:
            for d in ("one", "frac:0.1", "all"):
                c = g["C"].get((k, d))
                if not c: continue
                body.append([LNAME[lang], f"{k}", f"<b>{DLAB[d]}</b>", f"{c['elems']:,.0f}", f"{c['over']:.2f}", f"{c['plain'] / c['repair']:.1f}", f"<b>{cr(c['cross'])}</b>"])
    return table(["language", "K (its own)", "demand", "elements held", "overhead", "saving per edit", "crossover (edits)"], body,
                 f"{pre}100,000 elements, each language at the two levels its own sweep of K picked (the fastest repair, the soonest crossover; reports 92 and 94), each against its own plain sort: the first run with a DCG ÷ the plain sort (overhead), the plain sort ÷ a repair (the saving per edit), and the crossover. "
                 f"Builds: {BUILD100['fumola']}; {BUILD100[rk]}.", num)
for t, p_ in (("fumola", "f"), ("rust", "r"), ("rust0", "o")):
    g = SETS100[t]
    NUM[f"{p_}100_ka"], NUM[f"{p_}100_kb"] = str(g["KS"][0]), str(g["KS"][-1])
    NUM[f"{p_}100_plain"] = ms(st.median(c["plain"] for c in g["C"].values() if c))
    best = {d: min((g["C"][(k, d)] for k in g["KS"] if g["C"].get((k, d))), key=lambda c: c["cross"] if c["cross"] is not None else 1e9) for d in ("one", "all")}
    for d in ("one", "all"):
        NUM[f"{p_}100_{d}_cross"] = cr(best[d]["cross"]); NUM[f"{p_}100_{d}_save"] = f"{max(g['C'][(k, d)]['plain'] / g['C'][(k, d)]['repair'] for k in g['KS']):.1f}"
    for w, k in (("a", g["KS"][0]), ("b", g["KS"][-1])):
        for d in ("one", "all"):
            c = g["C"].get((k, d))
            if c: NUM[f"{p_}100_{w}_{d}_cross"] = cr(c["cross"]); NUM[f"{p_}100_{w}_{d}_over"] = f"{c['over']:.2f}"; NUM[f"{p_}100_{w}_{d}_save"] = f"{c['plain'] / c['repair']:.1f}"; NUM[f"{p_}100_{w}_{d}_rep"] = ms(c["repair"])
assert SETS100["rust"]["KS"] == SETS100["fumola"]["KS"] == [8, 12] and SETS100["rust0"]["KS"] == [12, 14], "section 2.6 says which levels each sweep chose"
assert SETS100["fumola"]["C"][(12, "one")]["cross"] < 1 and SETS100["rust"]["C"][(12, "one")]["cross"] < 1 and max(float(NUM["f100_all_cross"]), float(NUM["r100_all_cross"])) < 3
_p100 = {t: st.median(c["plain"] for c in SETS100[t]["C"].values() if c) for t in SETS100}
NUM["plain100_ratio"] = f"{_p100['fumola'] / _p100['rust']:,.0f}"
NUM["r100_chip"] = E(SETS100["rust"]["machine"].split(",")[0].split(" Processor")[0].rsplit(" ", 1)[0]); NUM["r100_rounds"] = str(SETS100["rust"]["C"][(8, "all")]["rounds"]); NUM["r100_run"] = f'<a href="https://github.com/Adapton/adapton-rs/actions/runs/{SETS100["rust"]["run"]}">{SETS100["rust"]["run"]}</a>'
def table(head, body, label, n):
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {label}</p><div class="wrap"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"]
    for r in body: t.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return "".join(t) + "</table></div>"

COL = {("fumola", 8): "#2563eb", ("fumola", 12): "#93c5fd", ("rust", 8): "#c2410c", ("rust", 12): "#fdba74"}

# ---- Figure 1: the illustration: one yardstick per language (made-up sizes, each language on its own scale)
def fig_yardsticks():
    W = 900
    o = [f'<svg class="ill" viewBox="0 0 {W} 250" role="img" aria-label="Within each language, a DCG is measured against the same program without it, each on its own scale">']
    def bar(x, y, w, fill, txt):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="4" fill="{fill}" fill-opacity="0.85"/><text class="small" x="{x + w + 8}" y="{y + 18}">{txt}</text>')
    o.append('<text class="lbl" x="20" y="24" font-weight="600">Fumola, on its own scale</text>')
    bar(40, 40, 520, "#93c5fd", "the same program, run again after the edit")
    bar(40, 72, 60, "#2563eb", "a repair with the DCG")
    o.append('<text class="lbl" x="20" y="134" font-weight="600">Rust, on its own scale</text>')
    bar(40, 150, 520, "#fdba74", "the same program, run again after the edit")
    bar(40, 182, 100, "#c2410c", "a repair with the DCG")
    o.append('<text class="small" x="40" y="236">What the DCG saves is the ratio of the two bars in each language; the two scales are not compared.</text>')
    o.append("</svg>")
    return "".join(o)

# ---- the crossover against elements held, both languages, both K (figure 2; figure 6 on the first published Rust run)
def fig_cross_shape(num, rk="rust", pre=""):
    D = pair(rk); ser = []
    for lang in LANGS:
        for k in (8, 12):
            pts, notes = [], {}
            for d in DORDER:
                c = C(lang, k, d, D)
                if not c or c["cross"] is None or not c["elems"]: continue
                x = c["elems"]; y = max(c["cross"], 0.02)
                if any(p[0] == x for p in pts): continue
                pts.append((x, y)); notes[x] = f"{DLAB[d]}: crossover {cr(c['cross'])} edits; first run with a DCG {c['over']:.2f}× its own plain sort"
            ser.append({"name": f"{LNAME[lang]}, K = {k}", "color": COL[(lang, k)], "dash": lang == "rust", "pts": pts, "label": f"{LNAME[lang]} K={k}", "notes": notes})
    xs = sorted({x for s in ser for x, _ in s["pts"]})
    k_svg, kh = key([(s["color"], s["dash"], s["name"]) for s in ser], x=80, y=14, width=800)
    top = 14 + kh + 40
    svg = panel(80, top, 700, 380, "Edits until the DCG pays, against its own language’s plain sort", ser, xs, lambda y, f=False: f"{y:.2f}", ylog=False, ylab="crossover (edits)", xlog=True, xlab="elements the demanded tree held")
    cap = (f"Figure {num}. {pre}The crossover (the edits after which the first run with a DCG plus a repair per edit costs less than sorting again from scratch after every edit, in the same language) against how many elements the demanded tree held, "
           f"{N:,} elements, K = 8 and K = 12, each language on GitHub’s runners. Solid: Fumola; dashed: Rust over adapton_rs. {builds(rk)} Hover a point for its numbers.")
    return f'<figure id="figure-{num}"><svg class="viz" viewBox="0 0 960 {top + 440}" width="100%" role="img" aria-label="Crossover against elements held, both languages">{k_svg}{svg}</svg><figcaption>{E(cap)}</figcaption></figure>'

# ---- the graph's cost over the same program without it, against the work per node (the minimum element; figure 3, and 7)
def fig_min(num, rk="rust", pre=""):
    D = pair(rk); ser = []
    for lang in LANGS:
        pts, notes = [], {}
        for k in (4, 6, 8, 10, 12):
            c = D[lang]["M"].get(k)
            if not c: continue
            y = c["build"] / c["ptmin"]
            pts.append((k, y)); notes[k] = f"K = {k}, {c['chunks']:,} leaves: first run with a DCG {ms(c['build'])} against {ms(c['ptmin'])} without, {ratio(y)}"
        ser.append({"name": f"{LNAME[lang]}: the minimum element’s first run with a DCG ÷ the plain tree reduction", "color": COL[(lang, 8)], "dash": lang == "rust", "pts": pts, "label": LNAME[lang], "notes": notes})
    k_svg, kh = key([(s["color"], s["dash"], s["name"]) for s in ser], x=80, y=14, width=800)
    top = 14 + kh + 40
    svg = panel(80, top, 700, 360, "The graph’s cost over the same program, by chunk level (log)", ser, [4, 6, 8, 10, 12], lambda y, f=False: ratio(y), ylog=True, ylab="first run ÷ plain", xlog=False, xlab="chunk level K")
    cap = (f"Figure {num}. {pre}The minimum element by reduceUp: the first run with a DCG over the same program without a graph (report 92’s plain tree reduction), by chunk level K, in each language, {N:,} elements. "
           f"A node’s work here is a scan of its chunk, so the graph’s cost per node shows. {builds(rk)} Hover a point for its numbers.")
    return f'<figure id="figure-{num}"><svg class="viz" viewBox="0 0 960 {top + 420}" width="100%" role="img" aria-label="The graph’s cost over the same program, by K">{k_svg}{svg}</svg><figcaption>{E(cap)}</figcaption></figure>'

def tab_within(num, rk="rust", pre=""):
    D = pair(rk); body = []
    for k in (8, 12):
        for d in DORDER:
            f, r = C("fumola", k, d, D), C("rust", k, d, D)
            if not f or not r: continue
            body.append([f"{k}", f"<b>{DLAB[d]}</b>", f"{f['elems']:,.0f}", f"{f['over']:.2f}", f"{r['over']:.2f}",
                         f"{f['plain'] / f['repair']:.1f}", f"{r['plain'] / r['repair']:.1f}", f"<b>{cr(f['cross'])}</b>", f"<b>{cr(r['cross'])}</b>"])
    return table(["K", "demand", "elements held (both)", "overhead, Fumola", "overhead, Rust", "saving per edit, Fumola", "saving per edit, Rust", "crossover, Fumola", "crossover, Rust"], body,
                 f"{pre}Within each language, each against its own plain sort: the first run with a DCG ÷ the plain sort (overhead), the plain sort ÷ a repair (the saving per edit), and the crossover (edits). {N:,} elements, the same input, chunks and trees in both; "
                 f"medians of {ROUNDS['fumola'][0]} rounds (Fumola) and {ROUNDS[rk][0]} (Rust), one run each. {E(builds(rk))}", num)

def tab_plain(num, rk="rust", pre=""):
    D = pair(rk); rows = []
    for name, key_, src in (("the array plain sort", "plain", "C"), ("the tree plain sort (the DCG’s algorithm, no graph), K = 8", "ptsort", "C8"),
                            ("the plain scan for the minimum", "pmin", "C"), ("the plain tree reduction for the minimum, K = 8", "ptmin", "M8")):
        vals = []
        for lang in LANGS:
            if src == "C": xs = [c[key_] for c in D[lang]["C"].values() if c]
            elif src == "C8": xs = [c[key_] for (k, _), c in D[lang]["C"].items() if c and k == 8]
            else: xs = [D[lang]["M"][8][key_]]
            vals.append(st.median(xs))
        rows.append([name, ms(vals[0]), ms(vals[1]), f"<b>{vals[0] / vals[1]:,.0f}×</b>"])
    return table(["the same plain program, from scratch", "Fumola", "Rust", "Fumola ÷ Rust"], rows,
                 f"{pre}The plain runs, no graph in either: what running report 92’s programs costs in each language, {N:,} elements, medians over every run of the sweeps. This is the only comparison across the two languages that this report rests a claim on: "
                 f"it measures Fumola’s overall expense as a language, compiled to Wasm beside its interpreter, against native Rust. {E(builds(rk))}", num)

def tab_min(num, rk="rust", pre=""):
    D = pair(rk); body = []
    for k in (4, 6, 8, 10, 12):
        f, r = D["fumola"]["M"].get(k), D["rust"]["M"].get(k)
        if not f or not r: continue
        body.append([f"{k}", f"{f['chunks']:,}", ratio(f["build"] / f["ptmin"]), cr(cross(f["build"], f["ptmin"], f["repair"])), ms(r["build"]), ms(r["ptmin"]), ms(r["repair"]), ratio(r["build"] / r["ptmin"]), cr(cross(r["build"], r["ptmin"], r["repair"]))])
    return table(["K", "leaves", "Fumola: first run with a DCG ÷ the plain tree reduction", "Fumola: crossover", "Rust: first run with a DCG", "Rust: the plain tree reduction", "Rust: a repair", "Rust: first run ÷ the plain tree reduction", "Rust: crossover"], body,
                 f"{pre}The minimum element by reduceUp, by chunk level K, each language against its own plain tree reduction, {N:,} elements: the first run’s ratio, and the edits until the DCG pays (“never”: a repair costs more than the plain tree reduction). "
                 f"Medians of {D['fumola']['M'][8]['rounds']} rounds (Fumola) and {D['rust']['M'][8]['rounds']} (Rust), one run each. {E(builds(rk))}", num)

def tab_mem(num, rk="rust", pre=""):
    body = []
    for arm, k, label in (("plain", 8, "array plain sort, again each edit"), ("sort one chunk", 8, "DCG sort, #one, K = 8"), ("sort all", 8, "DCG sort, #all, K = 8"), ("sort all", 12, "DCG sort, #all, K = 12"), ("least", 8, "minimum element by reduceUp, K = 8")):
        g = [mem_growth(t, arm, k) for t in ("fumola", rk)]; a = [mem_at(t, arm, k) for t in ("fumola", rk)]
        body.append([label] + ["—" if x is None else f"{max(0.0, x):.2f}" for x in g] + ["—" if x is None else f"{x:,.0f}" for x in a])
    return table(["", "MB an edit, Fumola", "MB an edit, Rust", "resident MB after the first edit, Fumola", "resident MB after the first edit, Rust"], body,
                 f"{pre}Resident memory’s growth over 100 kept removals (after the first run and the first edit), and its size after the first edit, each approach in its own process, {N:,} elements. {E(builds(rk))}", num)

# ---- Figure 4 (Matthew, 2026-12-11 and 12-15): the crossover plot in his sense: total time against the number of edits
sys.path.insert(0, os.path.join(ROOT, "096"))
from ill096 import plot
def _svg(f): return f[f.index("<svg"): f.index("</svg>") + 6]
def fig_total(num):
    panels = []
    for lang in LANGS:
        for d in ("one", "all"):
            cs = {k: C(lang, k, d) for k in (8, 12)}
            soon = min(cs, key=lambda k: cs[k]["cross"] if cs[k]["cross"] is not None else 1e9); fast = min(cs, key=lambda k: cs[k]["repair"])
            for k, why in ([(soon, "pays soonest and repairs fastest")] if soon == fast else [(soon, "pays soonest"), (fast, "repairs fastest")]):
                c = cs[k]; xs = list(range(0, 11))
                def note(e, c=c):
                    dd = (e + 1) * c["plain"] - (c["build"] + e * c["repair"])
                    return f"{ms(dd)} ahead of sorting again" if dd >= 0 else f"{ms(-dd)} behind sorting again"
                ser = [("plain sort", "#707070", "8 4", [(e, (e + 1) * c["plain"], "a whole sort to start, and one more per edit") for e in xs]),
                       (f"DCG, K = {k}", COL[(lang, 8)], "", [(e, c["build"] + e * c["repair"], note(e)) for e in xs])]
                p = plot("x", f"Total time against edits, {LNAME[lang]}, {DLAB[d]}, K = {k}, {N:,} elements", ser, "edits", "total time", "", xticks=xs[::2], W=440, H=280, legend_right=96)
                panels.append(f'<div class="xpanel"><div class="xt"><b>{LNAME[lang]}, {DLAB[d]}, K = {k}</b> ({why} of K = 8 and 12): first run {ms(c["build"])}, a repair {ms(c["repair"])}, a plain sort {ms(c["plain"])}; ahead after {cr(c["cross"])} edits</div>{_svg(p)}</div>')
    cap = (f"Figure {num}. The crossover plots: total time against the number of edits, linear scales, {N:,} elements, at the two ends of the demand (the first chunk, <code>#one</code>, and the whole output, <code>#all</code>). "
           "The plain sort (dashed) sorts the input once to start and again after every edit, so its line rises by a whole sort per edit. The DCG’s line starts at its first run and rises by one repair per edit. "
           "Where the DCG’s line passes under the plain sort’s, the first run has paid for itself. Each language is drawn at the level, of K = 8 and K = 12, that pays soonest for that demand and, where it differs, also at the level that repairs fastest; "
           f"each panel’s heading says which, and the crossover (Table 1’s). The two languages’ time axes differ by about {NUM['plain_gap']} times and are not compared. {E(builds('rust'))} Hover a point for its numbers.")
    return f'<div id="figure-{num}"><div class="xgrid">{"".join(panels)}</div><p class="figcap">{cap}</p></div>'

# ---- section 2.8: the standard's new sort, the merge sort on the list tree, in Rust (adapton-consensus's bench-listtree run)
LT_RUN = "49692694630"; LT_DIR = os.path.join(HERE, "data", f"listtree-{LT_RUN}")
LT = [r for r in json.load(open(os.path.join(LT_DIR, "summary.json"))) if r["impl"] == "rust"]
LT_ROWS = [json.loads(l) for l in open(os.path.join(LT_DIR, "bench.jsonl")) if l.startswith("{")]
LT_ROWS = [r for r in LT_ROWS if r["impl"] == "rust"]
LT_SIZES = sorted(set(r["n"] for r in LT)); LT_KS = sorted(set(r["k"] for r in LT_ROWS)); LT_K = LT_KS[0]
assert len(LT_KS) == 1, "the list-tree bench measured more than one K: the count-stack plot must choose one"
LT_ROUNDS = len(set(r["round"] for r in LT_ROWS if r["run"] == "bench"))
LT_EDITS = max(sum(1 for r in LT_ROWS if r["run"] == "counts" and r["mode"] == "sort-tree" and r["n"] == n and r["step"] != "first") for n in LT_SIZES)
LT_PINS = json.load(open(os.path.join(LT_DIR, "PINS.json")))      # adapton-consensus's versions.json at the run's commit
LT_SHA = LT_PINS["adapton-rs"]["commit"]
LT_BUILD = f"adapton-rs {LT_SHA[:10]} (Adapton/adapton-consensus run {LT_RUN}, bench-listtree)"
CNAMES = ("puts", "gets", "forces", "misses", "reevals", "reuses")
CNAME = {"puts": "puts", "gets": "gets", "forces": "forces", "misses": "misses", "reevals": "re-evaluations", "reuses": "reuses"}
CCOL = {"puts": "#3d7be0", "gets": "#1aa39a", "forces": "#7b5cd6", "misses": "#d98b2b", "reevals": "#d0457a", "reuses": "#8a8f98"}
LMODE = {"sort-tree": "edits on the tree", "sort-list": "edits on the list"}
def lt(mode, n): return next(r for r in LT if r["mode"] == mode and r["n"] == n)
def lt_first(r): return (r["inputTree_us"] + r["outputTree_us"]) / 1e3      # ms
def lt_step(r): return (r["edit_us"] + r["repair_us"]) / 1e3                # ms: an edit and its repair
def lt_native(r): return r["native_sort_us"] / 1e3
def lt_total(r): return sum(r["counts"][c] for c in CNAMES)
def lt_cross(r):
    """the fewest edits after which the DCG's total (its first run, then an edit and a repair per edit) is no more than
    the native sort's (a sort of the input to start, and again after every edit); None if it never is"""
    nat, first, step = lt_native(r), lt_first(r), lt_step(r)
    if first <= nat: return 0
    return math.ceil((first - nat) / (nat - step)) if nat > step else None
def lx(x): return "never" if x is None else f"{x:,}"

def fig_lt(num, tab):
    panels = []
    for n in LT_SIZES:
        r = lt("sort-tree", n); nat, first, step = lt_native(r), lt_first(r), lt_step(r); x = lt_cross(r)
        span = (2 * x if x else 200); stepx = max(1, span // 10); xs = list(range(0, span + 1, stepx))
        def note(e, nat=nat, first=first, step=step):
            d = (e + 1) * nat - (first + e * step)
            return f"{ms(d)} ahead of the native sort" if d >= 0 else f"{ms(-d)} behind the native sort"
        ser = [("native sort", "#707070", "8 4", [(e, (e + 1) * nat, "a whole sort to start, and one more per edit") for e in xs]),
               ("DCG", COL[("rust", 8)], "", [(e, first + e * step, note(e)) for e in xs])]
        p = plot("x", f"Total time against edits, Rust, {n:,} elements, K = {LT_K}", ser, "edits", "total time", "", xticks=xs[::2], xfmt=lambda v: f"{v:,}", W=440, H=280, legend_right=96)
        head = (f"never ahead: an edit and its repair ({ms(step)}) cost more than a sort ({ms(nat)})" if x is None else "ahead from the start" if x == 0 else f"ahead after {x:,} edits")
        panels.append(f'<div class="xpanel"><div class="xt"><b>Rust, {n:,} elements:</b> {head}</div>{_svg(p)}</div>')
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
    cap = (f"Figure {num}. The standard’s new sort, the merge sort on the list tree, in Rust only, K = {LT_K} (the only K this run measured, so the fixed K is neither chosen as the soonest to pay nor as the fastest to repair); {E(LT_BUILD)}. "
           f"(a) The crossover, one panel per size, edits on the tree: total time against the number of edits, linear scales. Rust’s native sort (dashed) sorts the input once to start and again after every edit, so its line rises by a whole sort per edit. "
           f"The DCG’s line starts at its first run (<code>inputTree</code> + <code>outputTree</code>) and rises by one <code>edit</code> + <code>repair</code> per edit. Each panel’s heading says after how many edits the DCG is ahead (Table {tab}). "
           f"(b) The count-stack plot: the engine’s six counts in one edit and its repair, against the input’s size, log scales. Each line adds one counter to those below it, so the top line is the total. "
           f"Faint guides: O(log n) (dotted) and O(n) (dashed), both drawn from the smallest size’s total. Each counter is its median over the {LT_EDITS} edits, Performance mode. Hover a point for that counter alone.")
    return (f'<div id="figure-{num}"><p class="xsub">(a) The crossover: total time against edits.</p><div class="xgrid">{"".join(panels)}</div>'
            f'<p class="xsub">(b) The engine’s counts in one edit and its repair, stacked, against size (K = {LT_K}).</p><div class="xgrid">{"".join(stacks)}</div><p class="figcap">{cap}</p></div>')

def tab_lt(num, fig):
    g = lambda v: f"{v:,.0f}" if v >= 100 or v == int(v) else f"{v:.1f}"
    body = []
    for n in LT_SIZES:
        for mode in ("sort-tree", "sort-list"):
            r = lt(mode, n); x = lt_cross(r); nat, first, step = lt_native(r), lt_first(r), lt_step(r)
            body.append([f"{n:,}", "tree" if mode == "sort-tree" else "list", ms(nat), ms(first), f"{first / nat:,.0f}×", ms(step), f"{nat / step:.1f}×", f"<b>{lx(x)}</b>"]
                        + [g(r["counts"][c]) for c in CNAMES] + [f"<b>{g(lt_total(r))}</b>", f"{r['peak_mb']:,.0f} MB"])
    return table(["elements", "edits on", "Rust’s native sort", "DCG: first run", "first run ÷ a native sort", "DCG: an edit and its repair", "a native sort ÷ an edit and its repair", "crossover: edits"]
                 + [CNAME[c] for c in CNAMES] + ["all six", "peak memory"], body,
                 f"The merge sort on the list tree in Rust against Rust’s native sort (Figure {fig}), K = {LT_K}: the first run (<code>inputTree</code> + <code>outputTree</code>), an edit and its repair (medians over {LT_EDITS} edits in each of {LT_ROUNDS} rounds, Timing mode), "
                 f"the native sort (Rust’s own stable sort of the whole edited input, timed after each step), and the crossover: the fewest edits after which the DCG’s total is no more than the native sort’s, a sort to start and again after every edit "
                 f"(“never”: an edit and its repair cost more than a sort). Then the engine’s six counts in one edit and its repair (medians over {LT_EDITS} edits, Performance mode): cells and thunks put, cell reads, thunk forces, "
                 f"thunk bodies run for want of a result, thunk bodies run again because an input changed, and forces answered from a cached result. Peak memory is the process’s largest resident set. One run; {E(LT_BUILD)}.", num)

def lt_numbers():
    n0, n1 = LT_SIZES[0], LT_SIZES[-1]
    NUM["lt_k"] = str(LT_K); NUM["lt_n0"] = f"{n0:,}"; NUM["lt_n1"] = f"{n1:,}"; NUM["lt_rounds"] = str(LT_ROUNDS); NUM["lt_edits"] = str(LT_EDITS)
    NUM["lt_sha"] = f"<code>{LT_SHA[:10]}</code>"; NUM["lt_run"] = f'<a href="https://github.com/Adapton/adapton-consensus/actions/runs/{LT_RUN}">{LT_RUN}</a>'
    for n in LT_SIZES:
        for mode, m in (("sort-tree", "t"), ("sort-list", "l")):
            r = lt(mode, n); t = f"lt{m}{n // 1000}k"
            NUM[t + "_nat"] = ms(lt_native(r)); NUM[t + "_first"] = ms(lt_first(r)); NUM[t + "_step"] = ms(lt_step(r)); NUM[t + "_cross"] = lx(lt_cross(r))
            NUM[t + "_save"] = f"{lt_native(r) / lt_step(r):.1f}"; NUM[t + "_over"] = f"{lt_first(r) / lt_native(r):,.0f}"; NUM[t + "_counts"] = f"{lt_total(r):,.0f}"; NUM[t + "_reuses"] = f"{r['counts']['reuses']:,.0f}"
            NUM[t + "_rest"] = f"{lt_total(r) - r['counts']['reuses']:,.0f}"; NUM[t + "_reevals"] = f"{r['counts']['reevals']:g}"; NUM[t + "_gets"] = f"{r['counts']['gets']:g}"
    never = [n for n in LT_SIZES if lt_cross(lt("sort-tree", n)) is None]; pays = [n for n in LT_SIZES if lt_cross(lt("sort-tree", n)) is not None]
    assert never and pays and max(never) < min(pays), (never, pays)     # the prose says: never at the small sizes, pays at the large
    assert all((lt_cross(lt("sort-list", n)) is None) == (n in never) for n in LT_SIZES)
    NUM["lt_never"] = " and ".join(f"{n:,}" for n in never); NUM["lt_pays"] = " and ".join(f"{n:,}" for n in pays)
    NUM["lt_pays_lo"] = lx(min(lt_cross(lt(m, n)) for n in pays for m in ("sort-tree", "sort-list"))); NUM["lt_pays_hi"] = lx(max(lt_cross(lt(m, n)) for n in pays for m in ("sort-tree", "sort-list")))
    grow = lt_total(lt("sort-tree", n1)) / lt_total(lt("sort-tree", n0)); glog = math.log2(n1) / math.log2(n0)
    NUM["lt_grow"] = f"{grow:.1f}"; NUM["lt_grow_log"] = f"{glog:.2f}"; NUM["lt_grow_n"] = f"{n1 / n0:,.0f}"; NUM["lt_grow_log2"] = f"{glog ** 2:.1f}"
    ru = lambda n: lt("sort-tree", n)["counts"]["reuses"]; rest = lambda n: lt_total(lt("sort-tree", n)) - ru(n)
    NUM["lt_reuse_grow"] = f"{ru(n1) / ru(n0):.1f}"; NUM["lt_rest_grow"] = f"{rest(n1) / rest(n0):.2f}"
    assert ru(n1) > rest(n1) and ru(n0) > rest(n0) and (ru(n1) - ru(n0)) > (rest(n1) - rest(n0)) and abs(rest(n1) / rest(n0) - glog) < 0.3
    assert glog < grow < 4 and grow < (n1 / n0) / 5, grow            # the prose says: steeper than the O(log n) guide, far under the O(n) guide
    # report 92's sort in Rust, at 50,000, beside Rust's native sort as this other run timed it at the two sizes either side
    lo, hi = max(n for n in LT_SIZES if n < N), min(n for n in LT_SIZES if n > N)
    NUM["lt_nat_lo_n"] = f"{lo:,}"; NUM["lt_nat_hi_n"] = f"{hi:,}"; NUM["lt_nat_lo"] = ms(lt_native(lt("sort-tree", lo))); NUM["lt_nat_hi"] = ms(lt_native(lt("sort-tree", hi)))
    assert lt_native(lt("sort-tree", hi)) < r_plain, "Rust's native sort of twice the input no longer costs less than report 92's plain sort"
    NUM["plain_over_nat_hi"] = f"{r_plain / lt_native(lt('sort-tree', hi)):.1f}"
    NUM["v2_gets"] = "31,000"       # adapton-consensus's HISTORY: the gets in one repair of the older sort at the standard's size
lt_numbers()

# ---- appendix B: what moved where, and Rust then and now
MOVED = [("Figure 2", "Figure 6", "the crossover against the elements held"), ("Table 1", "Table 9", "within each language"), ("Table 2", "Table 10", "the plain runs"),
         ("Figure 3", "Figure 7", "the minimum element’s first run, by K"), ("Table 3", "Table 11", "the minimum element"), ("Table 4", "Table 12", "memory over kept edits"), ("Table 5", "Table 13", "100,000 elements, each language tuned")]
def tab_moved(num):
    return table(["as first published", "here, in this appendix", "what it shows", "the same number in the body now reads"],
                 [[a, f'<a href="#{b.lower().replace(" ", "-")}">{b}</a>', w, f'<a href="#{a.lower().replace(" ", "-")}">{a}</a>: Rust from run {R_NEW_RUN}'] for a, b, w in MOVED],
                 f"Where the first published figures and tables with Rust numbers went. Each keeps its content, as measured on {BUILD['rust0']}; Fumola’s columns are the same data in both places. "
                 "Figure 1 (an illustration) and Table 6 (the sources, now with every Rust run) did not move. Table 13’s Rust rows are report 94’s first published run at 100,000 elements.", num)
def tab_then_now(num):
    body = []
    for k in (8, 12):
        for d in ("one", "all"):
            o, r = SETS["rust0"]["C"][(k, d)], SETS["rust"]["C"][(k, d)]
            body.append([f"sort, K = {k}, {DLAB[d]}", f"{o['over']:.2f} → <b>{r['over']:.2f}</b>", f"{o['plain'] / o['repair']:.1f} → <b>{r['plain'] / r['repair']:.1f}</b>", f"{cr(o['cross'])} → <b>{cr(r['cross'])}</b>",
                         f"{ms(o['build'])} → {ms(r['build'])}", f"{ms(o['repair'])} → {ms(r['repair'])}", f"{ms(o['plain'])} → {ms(r['plain'])}"])
    for k in (4, 8, 12):
        o, r = SETS["rust0"]["M"][k], SETS["rust"]["M"][k]
        body.append([f"minimum element, K = {k}", f"{ratio(o['build'] / o['ptmin'])} → <b>{ratio(r['build'] / r['ptmin'])}</b>", f"{o['ptmin'] / o['repair']:.2f} → <b>{r['ptmin'] / r['repair']:.2f}</b>",
                     f"{cr(cross(o['build'], o['ptmin'], o['repair']))} → <b>{cr(cross(r['build'], r['ptmin'], r['repair']))}</b>", f"{ms(o['build'])} → {ms(r['build'])}", f"{ms(o['repair'])} → {ms(r['repair'])}", f"{ms(o['ptmin'])} → {ms(r['ptmin'])}"])
    return table(["Rust: program", "overhead: first run ÷ its plain program", "saving per edit: its plain program ÷ a repair", "crossover (edits)", "first run", "a repair", "its plain program"], body,
                 f"Rust then and now, {N:,} elements: as first published → as the body reads now. The plain program is the array plain sort for the sort’s rows and the plain tree reduction for the minimum’s. "
                 f"The two runs used different chips ({NUM['o_chip']}, then {NUM['r_chip']}): the same plain sort took {NUM['chip_ratio']} times as long on the second, "
                 f"so compare the ratios (the first three columns), each taken within one run, and not the milliseconds. Then: {BUILD['rust0']}. Now: {BUILD['rust']}. One run each, medians of {ROUNDS['rust'][0]} rounds.", num)

TEXT = json.load(open(os.path.join(HERE, "data", "text.json")))
def T(k):
    v = TEXT.get(k, "<p><b>Being written.</b></p>")
    missing = [m for m in re.findall(r"\{\{(\w+)\}\}", v) if m not in NUM]
    if missing: raise SystemExit(f"text {k}: no number for {missing}")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: NUM[m.group(1)], v)

def _a(repo, run): return f'<a href="https://github.com/{repo}/actions/runs/{run}">{repo} run {run}</a>'
def _c(repo, sha): return f'<a href="https://github.com/{repo}/commit/{sha}"><code>{sha[:10]}</code></a>'
def tab_sources(num):
    return table(["", "Fumola", "Rust, now (sections 2.2 to 2.5, 2.7)", "Rust, as first published (appendix B)", "Rust, the list-tree sort (section 2.8)"],
                 [["data", _a("Adapton/fumola", F_META["run"]) + " (report 92)", _a("Adapton/adapton-rs", R_NEW_RUN), _a("Adapton/adapton-rs", R_OLD_RUN), _a("Adapton/adapton-consensus", LT_RUN) + " (bench-listtree)"],
                  ["code", _c("Adapton/fumola", F_META["sha"]), _c("Adapton/adapton-rs", R_META["sha"]) + ", after adapton-rs#6 and #7", _c("Adapton/adapton-rs", O_META["sha"]) + " (0.1.1), before adapton-rs#6", _c("Adapton/adapton-rs", LT_SHA) + ", the standard’s pin"],
                  ["measured", "2026-12-12", mst(R_META["when"]), mst(O_META["when"]), mst(LT_PINS["_run_created"])],
                  ["machine", "GitHub ubuntu-latest", E(R_META.get("machine", "")), E(O_META.get("machine", "")), "GitHub ubuntu-latest"],
                  ["files", "<code>092/data/</code>", "<code>093/data/rust-gh-v4/</code>", "<code>093/data/rust-gh/</code>", f"<code>093/data/listtree-{LT_RUN}/</code>"]],
                 "Where the numbers come from: the builds this report measures. Every figure and table names the one it plots. Section 2.6’s Rust rows at 100,000 elements are report 94’s sweeps: the same run and commit as “Rust, now” (its report 94 job), and for table 13 report 94’s first published run.", num)

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 093 · Fumola and Rust, incremental computation · 2026-12-12, revised {updated} MST · <span class="wip">work in progress</span> · ^ticket(1031), after <a href="../092/">report 092</a></p>
<h1>{TITLE}</h1>
<h2 id="abstract">Abstract</h2>
{T("abstract")}
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#intro">Introduction</a>: the question, the method, and what changed on 2026-12-15.</li>
<li>2. <a href="#experiments">Experiments</a>
<ol style="list-style: none"><li>2.1 <a href="#setup">Setup: one program, two languages</a>: the program, the builds, the yardstick.</li>
<li>2.2 <a href="#within">Within each language: the same shape</a>: overhead, saving and crossover, each against its own plain sort.</li>
<li>2.3 <a href="#plain">The plain runs: Fumola’s overall expense</a>: the comparison across languages, and why a repair’s ratio across them is not a measure.</li>
<li>2.4 <a href="#parts">Where the shapes part: the work per node</a>: the minimum element.</li>
<li>2.5 <a href="#memory">Memory</a>: growth over kept edits.</li>
<li>2.6 <a href="#n100000">At 100,000 elements, each language tuned</a>: the rebuilt Rust engine picks Fumola’s two levels.</li>
<li>2.7 <a href="#crossplots">Crossover plots</a>: total time against edits, both languages.</li>
<li>2.8 <a href="#listtree">The standard’s new sort, in Rust</a>: the merge sort on the list tree, its crossover and its counts.</li>
<li>2.9 <a href="#summary">Summary</a></li></ol></li>
<li>3. <a href="#conclusion">Conclusion and next steps</a></li>
<li>Appendix A. <a href="#appendix-a">Measuring both again</a>: the scripts and the builds.</li>
<li>Appendix B. <a href="#appendix-b">As first published, before adapton-rs#6 and #7</a>: the first Rust numbers, under new figure and table numbers.</li>
</ol>
<h2 id="intro">1. Introduction</h2>
{T("intro")}
<figure id="figure-1">{fig_yardsticks()}<figcaption>Figure 1. The yardstick (made-up sizes, not a measurement of any build): within each language, a DCG is measured against the same program run again without it, each language on its own scale.</figcaption></figure>
<h2 id="experiments">2. Experiments</h2>
<h3 id="setup">2.1 Setup: one program, two languages</h3>
{T("setup")}
<h3 id="within">2.2 Within each language: the same shape</h3>
{T("within")}
{fig_cross_shape(2)}
{tab_within(1)}
<h3 id="plain">2.3 The plain runs: Fumola’s overall expense</h3>
{T("plain")}
{tab_plain(2)}
<h3 id="parts">2.4 Where the shapes part: the work per node</h3>
{T("parts")}
{fig_min(3)}
{tab_min(3)}
<h3 id="memory">2.5 Memory</h3>
{T("memory")}
{tab_mem(4)}
<h3 id="n100000">2.6 At 100,000 elements, each language tuned</h3>
{T("n100k")}
{tab_100k(5)}
<h3 id="crossplots">2.7 Crossover plots</h3>
{T("crossplots")}
{fig_total(4)}
<h3 id="listtree">2.8 The standard’s new sort, in Rust</h3>
{T("listtree")}
{fig_lt(5, 7)}
{tab_lt(7, 5)}
<h3 id="summary">2.9 Summary</h3>
{T("summary")}
<h2 id="conclusion">3. Conclusion and next steps</h2>
{T("conclusion")}
<h2 id="appendix-a">Appendix A. Measuring both again</h2>
{T("appendix")}
{tab_sources(6)}
<h2 id="appendix-b">Appendix B. As first published, before adapton-rs#6 and #7</h2>
{T("appendix_b")}
{tab_moved(8)}
{fig_cross_shape(6, "rust0", "As first published (Figure 2 then). ")}
{tab_within(9, "rust0", "As first published (Table 1 then). ")}
{tab_plain(10, "rust0", "As first published (Table 2 then). ")}
{fig_min(7, "rust0", "As first published (Figure 3 then). ")}
{tab_min(11, "rust0", "As first published (Table 3 then; the three columns of Rust’s milliseconds are added). ")}
{tab_mem(12, "rust0", "As first published (Table 4 then; the two columns of resident size are added). ")}
{tab_100k(13, "rust0", "As first published (Table 5 then). ")}
{tab_then_now(14)}
</main></body>'''
# every figure and table number is used once
_f = re.findall(r'id="figure-(\d+)"', body); _t = re.findall(r'id="table-(\d+)"', body)
assert sorted(_f, key=int) == [str(i) for i in range(1, 8)], _f
assert sorted(_t, key=int) == [str(i) for i in range(1, 15)], _t

EXTRA = """
  .main-idea { border-left: 4px solid var(--accent, #2563eb); padding: 0.4em 0 0.4em 0.9em; margin: 1.2em 0 0.6em; }
  ul.findings { margin-top: 0.3em; } ul.findings li { margin: 0.25em 0; }
  .tcap { margin: 1.2em 0 0.3em; font-size: 0.92em; }
  svg .small, svg text { font-size: 12px; fill: var(--ink); }
  svg .lbl { font-size: 12.5px; }
  svg .grid { stroke: var(--line); stroke-width: 1; }
  .wrap { overflow-x: auto; max-width: 100%; }
  .xgrid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 0.6rem 1rem; }
  .xpanel .xt { font-size: 0.9rem; color: var(--muted); }
  .xpanel .xt b { color: var(--ink); font-weight: 600; }
  .xsub { margin: 1rem 0 0.3rem; color: var(--muted); }
  .figcap { color: var(--muted); font-size: 0.9em; margin: 6px 0 1.2rem; max-width: 80ch; }
  .moved { border: 1px solid var(--line); border-left: 4px solid var(--accent, #2563eb); padding: 0.5rem 0.9rem; margin: 1rem 0; }
  .bubble { position: fixed; z-index: 50; pointer-events: none; background: var(--paper); color: var(--ink); border: 1px solid var(--line);
            border-radius: 6px; padding: 8px 12px; font: inherit; font-size: 1rem; line-height: 1.45; box-shadow: 0 2px 10px rgba(0,0,0,0.18); }
  .bubble .sw { display: inline-block; width: 0.75em; height: 0.75em; border-radius: 50%; margin-right: 6px; vertical-align: -1px; }
  .bubble .k { color: var(--muted); }
"""
BUBBLE = open(os.path.join(ROOT, "091", "gen091.py")).read()
BUBBLE = BUBBLE[BUBBLE.index('BUBBLE = """') + 12: BUBBLE.index('</script>"""') + 9]
BUBBLE = BUBBLE.replace('b.hidden = false;', 'if (d.n) { var q = document.createElement("div"); q.textContent = d.n; q.style.fontWeight = "600"; b.appendChild(q); } b.hidden = false;', 1)
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))

# the thumbnail: the crossover against elements held, both languages, K = 8
th = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200"><style>.bg{fill:#fff}.t{font:700 15px system-ui,sans-serif;fill:#1f2328}.m{font:10px system-ui,sans-serif;fill:#5b6470}'
      '@media (prefers-color-scheme: dark){.bg{fill:#16181d}.t{fill:#e8e6e3}.m{fill:#a2a9b3}}</style><rect class="bg" width="320" height="200"/>'
      '<text class="t" x="16" y="28">Fumola and Rust, side by side</text><text class="m" x="16" y="44">crossover against demand, each against its own plain sort</text>']
for lang in LANGS:
    pts = [(C(lang, 8, d)["elems"], C(lang, 8, d)["cross"]) for d in DORDER if C(lang, 8, d) and C(lang, 8, d)["cross"] is not None]
    tx = lambda x: 20 + (math.log10(x) - math.log10(200)) / (math.log10(50000) - math.log10(200)) * 280; ty = lambda y: 185 - y / 4 * 125
    th.append(f'<polyline points="{" ".join(f"{tx(x):.0f},{ty(y):.0f}" for x, y in pts)}" fill="none" stroke="{COL[(lang, 8)]}" stroke-width="2.5"{" stroke-dasharray=\"5 3\"" if lang == "rust" else ""}/>')
th.append("</svg>\n")
os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
for n_ in ("thumb.svg", "thumb-light.svg", "thumb-dark.svg"): open(os.path.join(HERE, "img", n_), "w").write("".join(th))
json.dump({"title": TITLE, "blurb": BLURB,
           "builds": {"fumola": f"Adapton/fumola {F_META['sha'][:10]}, compiled to Wasm (FUMOLA_JIT=1), performance mode, GitHub ubuntu-latest, measured 2026-12-12; unchanged in the 2026-12-15 revision",
                      "rust": f"Adapton/adapton-rs {R_META['sha'][:10]} (after adapton-rs#6 and #7), release build, GitHub ubuntu-latest ({R_META.get('machine', '')}), {R_META['when']}",
                      "rust, as first published (appendix B)": f"Adapton/adapton-rs {O_META['sha'][:10]} (0.1.1), release build, GitHub ubuntu-latest ({O_META.get('machine', '')}), {O_META['when']}",
                      "rust, the list-tree sort (section 2.8)": f"Adapton/adapton-rs {LT_SHA[:10]}, adapton-consensus run {LT_RUN} (bench-listtree), K = {LT_K}"},
           "measures": {"within": "a language's DCG against its own plain sort", "plain": "the plain runs, the only comparison across languages a claim rests on",
                        "crossover": "edits until first run + repairs < plain per edit",
                        "list_tree": "the merge sort on the list tree against Rust's native sort: spans in ms, the crossover in whole edits, six engine counts per edit and repair"},
           "runs": f"Adapton/fumola run {F_META['run']}; Adapton/adapton-rs run {R_NEW_RUN} (now) and {R_OLD_RUN} (as first published); Adapton/adapton-consensus run {LT_RUN}",
           "numbers": {k: re.sub(r"<[^>]+>", "", v) for k, v in sorted(NUM.items())},
           "files": ["gen093.py", "data/text.json", "../092/data/report92-k8.jsonl", "../092/data/report92-k12.jsonl", "data/rust-gh-v4/report92-rust-50000/data/", "data/rust-gh/report92-rust/data/", f"data/listtree-{LT_RUN}/"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 093/index.html;", updated)
