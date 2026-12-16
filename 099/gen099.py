#!/usr/bin/env python3
"""^report(99): Gnome World's load time in Hazel (WIP). Matthew, 2026-12-14: "Can we write a report (WIP) about the
Gnome World load time issue?" and "please include graphics for me to digest the data".

The data are CI runs on hazelgrove/hazel, branch measure/3265-gnome-world (Gnome World's slide branch, #3202's, with
measurement-only toggles): data/phases-*.log (a load, phase by phase), data/added-bindings-ab-*.log and
data/maketerm-ab-*.log (two fixes, each old and new alternated in one job), data/maketerm-profile.json (a CPU
profile's shares)."""
import html, json, os, re, statistics as st, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
E = lambda s: html.escape(str(s), quote=True)
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
TITLE = "Gnome World’s Load Time in Hazel: Where It Goes, and What Would Shorten It"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json"))).get("099", "")
PH_RUN, AB_RUN, MT_RUN = "49356150638", "49333619679", "49357551761"
kv = lambda line: dict(re.findall(r"(\w+)=(\S+)", line))

def lines(name, tag):
    return [kv(l[l.index(tag):]) for l in open(os.path.join(HERE, "data", name)) if tag + " " in l]

PROGRAMS = [("gnome-world", "Gnome World slide"), ("gnome-dig", "Gnome Dig slide"), ("mega-1k", "mega-1k"), ("mega-2k", "mega-2k"), ("mega-4k", "mega-4k")]
PHASES = [("parse_ms", "parse", "#4e79a7"), ("maketerm_ms", "MakeTerm", "#e15759"), ("statics_ms", "statics", "#f28e2b"), ("eval_ms", "evaluation", "#59a14f")]
PH = {}
CHARS = {}
for d in lines(f"phases-{PH_RUN}.log", "STATICS-PHASE"):
    CHARS[d["program"]] = int(d["chars"])
    for k, _, _ in PHASES: PH.setdefault((d["program"], k), []).append(float(d[k]))
med = lambda xs: st.median(xs) if xs else None
PHM = {k: med(v) for k, v in PH.items()}

AB = {}
for d in lines(f"added-bindings-ab-{AB_RUN}.log", "STATICS-CORPUS"):
    AB.setdefault((d["program"], d["mode"]), []).append(float(d["ms"]))
    CHARS.setdefault(d["program"], int(d["chars"]))
MT = {}
for d in lines(f"maketerm-ab-{MT_RUN}.log", "STATICS-MAKETERM"):
    MT.setdefault((d["program"], d["mode"]), []).append(float(d["ms"]))
PROF = json.load(open(os.path.join(HERE, "data", "maketerm-profile.json")))
JIT_RUN = "49360897211"
JIT = {}
JIT_FNS = {}
for d in lines(f"jit-{JIT_RUN}.log", "STATICS-JIT"):
    for k in ("interp_ms", "compile_ms", "mixed_rewrite_ms", "mixed_run_ms"):
        JIT.setdefault((d["program"], k), []).append(float(d[k]))
    JIT_FNS[d["program"]] = (int(d["mixed_functions"]), d["whole"], d["note"])

def ms(x): return "—" if x is None else (f"{x / 1000:.2f} s" if x >= 1000 else f"{x:.0f} ms")
def table(head, body, label, n):
    t = [f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {label}</p><div class="wrap"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"]
    for r in body: t.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return "".join(t) + "</table></div>"
FIG = [0]; TN = [0]
def nt(): TN[0] += 1; return TN[0]
def fig(svg, cap):
    FIG[0] += 1; n = FIG[0]
    return f'<figure id="figure-{n}">{svg}<figcaption>Figure {n}. {cap}</figcaption></figure>'
def hover(x, y, series, xl, xv, yl, yv, color):
    # an invisible point the page's bubble finds: series, then two labelled values
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="{color}" fill-opacity="0" data-s="{E(series)}" data-xl="{E(xl)}" '
            f'data-x="{E(xv)}" data-yl="{E(yl)}" data-y="{E(yv)}"/>')

# ---- Figure: a load, phase by phase, a stacked bar per program
def fig_phases():
    W, L, R, T, rowh = 700, 130, 70, 36, 46
    progs = [p for p in PROGRAMS if PHM.get((p[0], "parse_ms")) is not None]
    totals = {p: sum(PHM[(p, k)] for k, _, _ in PHASES) for p, _ in progs}
    xmax = max(totals.values()) * 1.04
    H = T + rowh * len(progs) + 40
    sx = lambda v: L + (W - L - R) * v / xmax
    o = [f'<svg class="viz" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Load time by phase">']
    # legend
    lx = L
    for _, lab, col in PHASES:
        o.append(f'<rect x="{lx}" y="8" width="12" height="12" rx="2" fill="{col}"/><text x="{lx + 17}" y="18" font-size="12" fill="var(--ink)">{lab}</text>')
        lx += 22 + 8 * len(lab) + 18
    for s in range(0, int(xmax / 1000) + 2, 2):
        x = sx(s * 1000)
        if x > W - R + 1: break
        o.append(f'<line x1="{x:.1f}" y1="{T - 6}" x2="{x:.1f}" y2="{H - 34}" stroke="var(--line)" stroke-width="1"/><text x="{x:.1f}" y="{H - 18}" font-size="11" text-anchor="middle" fill="var(--muted)">{s} s</text>')
    for i, (p, lab) in enumerate(progs):
        y = T + rowh * i + 8; h = rowh - 18; x0 = 0
        o.append(f'<text x="{L - 10}" y="{y + h / 2 + 4:.1f}" font-size="12.5" text-anchor="end" fill="var(--ink)">{E(lab)}</text>')
        for k, plab, col in PHASES:
            v = PHM[(p, k)]
            if v is None or v <= 0: continue
            xa, xb = sx(x0), sx(x0 + v)
            o.append(f'<rect x="{xa:.1f}" y="{y}" width="{max(xb - xa - 2, 0.8):.1f}" height="{h}" rx="3" fill="{col}"/>')
            if xb - xa > 46:
                o.append(f'<text x="{(xa + xb) / 2:.1f}" y="{y + h / 2 + 4:.1f}" font-size="11" text-anchor="middle" fill="#fff">{ms(v)}</text>')
            o.append(hover((xa + xb) / 2, y + h / 2, f"{lab}: {plab}", "time", ms(v), "share of the load", f"{100 * v / totals[p]:.0f}%", col))
            x0 += v
        o.append(f'<text x="{sx(x0) + 6:.1f}" y="{y + h / 2 + 4:.1f}" font-size="12" font-weight="600" fill="var(--ink)">{ms(totals[p])}</text>')
    o.append("</svg>")
    return fig("".join(o), f"A program’s load, phase by phase: parsing its text into the editor’s structure, MakeTerm building the term, the statics (with elaboration) and evaluation, the median of three rounds each, in the JavaScript build on GitHub’s runner (CI run {PH_RUN}). Hover a segment for its time and share. On Gnome World, MakeTerm is the largest phase; on Gnome Dig, evaluation, nearly 10 s, dwarfs the rest.")

def tab_phases(n):
    rows = []
    for p, lab in PROGRAMS:
        if PHM.get((p, "parse_ms")) is None: continue
        tot = sum(PHM[(p, k)] for k, _, _ in PHASES)
        rows.append([E(lab), f"{CHARS.get(p, 0) / 1024:.0f} KB"] + [ms(PHM[(p, k)]) for k, _, _ in PHASES] + [f"<b>{ms(tot)}</b>"])
    return table(["program", "text", "parse", "MakeTerm", "statics", "evaluation", "total"], rows,
                 f"Figure 1’s numbers: medians of three rounds, each from its own parse (CI run {PH_RUN}).", n)

# ---- Figure: MakeTerm's profile, its two halves and the functions doing the work
def fig_profile():
    fns = PROF["functions"][:12]
    W, L, R, T, rowh = 700, 175, 50, 64, 24
    H = T + rowh * len(fns) + 16
    xmax = 10.0
    sx = lambda v: L + (W - L - R) * v / xmax
    o = [f'<svg class="viz" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="MakeTerm profile">']
    # the split bar
    comp, build = PROF["split"]["canonical completion (complete_segment_deep)"], PROF["split"]["building the term (go_impl)"]
    xa = L; xb = L + (W - L - R) * comp / 100; xc = W - R
    o.append(f'<text x="{L - 10}" y="27" font-size="12.5" text-anchor="end" fill="var(--ink)">MakeTerm’s halves</text>')
    o.append(f'<rect x="{xa}" y="12" width="{xb - xa - 2:.1f}" height="22" rx="3" fill="#e15759"/><text x="{(xa + xb) / 2:.1f}" y="27" font-size="11.5" text-anchor="middle" fill="#fff">completion {comp}%</text>')
    o.append(f'<rect x="{xb:.1f}" y="12" width="{xc - xb:.1f}" height="22" rx="3" fill="#b07aa1"/><text x="{(xb + xc) / 2:.1f}" y="27" font-size="11.5" text-anchor="middle" fill="#fff">building the term {build}%</text>')
    o.append(hover((xa + xb) / 2, 23, "the canonical completion", "function", "complete_segment_deep", "share of MakeTerm", f"{comp}%", "#e15759"))
    o.append(hover((xb + xc) / 2, 23, "building the term", "function", "go_impl", "share of MakeTerm", f"{build}%", "#b07aa1"))
    for s in range(0, 11, 2):
        x = sx(s)
        o.append(f'<line x1="{x:.1f}" y1="{T - 8}" x2="{x:.1f}" y2="{H - 14}" stroke="var(--line)"/><text x="{x:.1f}" y="{T - 12}" font-size="11" text-anchor="middle" fill="var(--muted)">{s}%</text>')
    for i, (f, v) in enumerate(fns):
        y = T + rowh * i
        o.append(f'<text x="{L - 10}" y="{y + 15}" font-size="12" text-anchor="end" fill="var(--ink)" font-family="ui-monospace, monospace">{E(f)}</text>')
        o.append(f'<rect x="{L}" y="{y + 4}" width="{sx(v) - L:.1f}" height="{rowh - 8}" rx="3" fill="#e15759" fill-opacity="0.85"/>')
        o.append(f'<text x="{sx(v) + 6:.1f}" y="{y + 15}" font-size="11.5" fill="var(--ink)">{v:.1f}%</text>')
        o.append(hover((L + sx(v)) / 2, y + 12, f, "share of MakeTerm", f"{v:.1f}%", "", "", "#e15759"))
    o.append("</svg>")
    return fig("".join(o), f"Where MakeTerm’s time goes on Gnome World: its two halves, then the functions doing the work, each sample charged to the first function above it that is not a library helper such as a map’s insertion (a CPU profile of one load, CI run {PH_RUN}). No function takes more than 9%: the time is spread over many passes, each over the whole program.")

# ---- Figure: the two fixes, old and new in one job, per program
def fig_fixes():
    groups = [("Ctx.added_bindings (#3265)", AB, [("dev-lengths", "dev’s two lengths", "#9c755f"), ("walk-3265", "#3265’s walk", "#4e79a7"), ("size-2469", "#2469’s sizes", "#59a14f")], AB_RUN),
              ("the completion’s appends", MT, [("old-appends", "appended, as now", "#9c755f"), ("reversed", "built in reverse", "#4e79a7")], MT_RUN)]
    W, L, R = 700, 130, 30
    progs = [p for p in PROGRAMS]
    out = []
    for gi, (gname, data, arms, run) in enumerate(groups):
        rows = [(p, lab) for p, lab in progs if any(data.get((p, a)) for a, _, _ in arms)]
        rowh = 16 * len(arms) + 18
        T = 44; H = T + rowh * len(rows) + 30
        vals = [v for p, _ in rows for a, _, _ in arms for v in data.get((p, a), [])]
        xmax = max(vals) * 1.06
        sx = lambda v: L + (W - L - R) * v / xmax
        o = [f'<svg class="viz" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{E(gname)}">']
        o.append(f'<text x="8" y="16" font-size="13" font-weight="600" fill="var(--ink)">{chr(97 + gi)}. {E(gname)}</text>')
        lx = L
        for a, alab, col in arms:
            o.append(f'<circle cx="{lx + 6}" cy="30" r="5" fill="{col}"/><text x="{lx + 15}" y="34" font-size="11.5" fill="var(--ink)">{E(alab)}</text>')
            lx += 30 + 7 * len(alab)
        step = 500 if xmax > 2500 else 250 if xmax > 1000 else 100
        v = 0
        while v <= xmax:
            x = sx(v)
            o.append(f'<line x1="{x:.1f}" y1="{T}" x2="{x:.1f}" y2="{H - 26}" stroke="var(--line)"/><text x="{x:.1f}" y="{H - 10}" font-size="11" text-anchor="middle" fill="var(--muted)">{ms(v)}</text>')
            v += step
        for i, (p, lab) in enumerate(rows):
            y0 = T + rowh * i + 10
            o.append(f'<text x="{L - 10}" y="{y0 + 8 * len(arms):.0f}" font-size="12.5" text-anchor="end" fill="var(--ink)">{E(lab)}</text>')
            for j, (a, alab, col) in enumerate(arms):
                xs = data.get((p, a), [])
                if not xs: continue
                y = y0 + 16 * j + 4; m = st.median(xs)
                o.append(f'<line x1="{sx(min(xs)):.1f}" y1="{y}" x2="{sx(max(xs)):.1f}" y2="{y}" stroke="{col}" stroke-width="2" stroke-opacity="0.45"/>')
                o.append(f'<circle cx="{sx(m):.1f}" cy="{y}" r="5" fill="{col}" stroke="var(--paper)" stroke-width="2"/>')
                o.append(hover(sx(m), y, f"{lab}: {alab}", "median", ms(m), "range of the rounds", f"{ms(min(xs))} – {ms(max(xs))}", col))
        o.append("</svg>")
        out.append(o)
    svg = "".join("".join(o) for o in out)
    return fig(svg, f"Two fixes, each measured with its old and new code alternated in one job on one runner, five rounds after a warm-up: dot, the median; line, the range of the rounds. (a) The statics from scratch with three versions of <code>Ctx.added_bindings</code> (CI run {AB_RUN}); (b) MakeTerm with the canonical completion’s appends as they are, and built in reverse (CI run {MT_RUN}). In (a), every arm’s median sits inside the others’ ranges. In (b), so do all but one: on mega-1k, the reversed appends’ rounds (188–206 ms) all ran faster than the old ones (207–224 ms), about 9%. Neither fix changes the slides’ load measurably. Hover a dot for its median and range.")

def tab_fixes(n):
    rows = []
    for p, lab in PROGRAMS:
        a = [med(AB.get((p, m), [])) for m in ("dev-lengths", "walk-3265", "size-2469")]
        b = [med(MT.get((p, m), [])) for m in ("old-appends", "reversed")]
        rows.append([E(lab)] + [ms(x) for x in a] + [ms(x) for x in b] + [f"{b[0] / b[1]:.2f}×" if b[0] and b[1] else "—"])
    return table(["program", "statics: dev’s lengths", "#3265’s walk", "#2469’s sizes", "MakeTerm: appended", "built in reverse", "MakeTerm, appended ÷ reversed"], rows,
                 f"Figure 3’s medians (CI runs {AB_RUN} and {MT_RUN}).", n)

# ---- Figure: evaluation, the interpreter against hazel-jit's mixed mode
def fig_jit():
    W, L, R, T, rowh = 700, 130, 80, 40, 52
    progs = [(p, lab) for p, lab in PROGRAMS if JIT.get((p, "interp_ms"))]
    xmax = max(max(med(JIT[(p, "interp_ms")]), med(JIT[(p, "mixed_rewrite_ms")]) + med(JIT[(p, "mixed_run_ms")])) for p, _ in progs) * 1.05
    H = T + rowh * len(progs) + 30
    sx = lambda v: L + (W - L - R) * v / xmax
    o = [f'<svg class="viz" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Evaluation with and without hazel-jit">']
    items = [("the interpreter", "#59a14f"), ("hazel-jit mixed: compiling", "#bab0ac"), ("hazel-jit mixed: running", "#76b7b2")]
    lx = L
    for lab, col in items:
        o.append(f'<rect x="{lx}" y="8" width="12" height="12" rx="2" fill="{col}"/><text x="{lx + 17}" y="18" font-size="12" fill="var(--ink)">{lab}</text>')
        lx += 30 + 7 * len(lab)
    step = 1000 if xmax > 3000 else 250
    v = 0
    while v <= xmax:
        x = sx(v); o.append(f'<line x1="{x:.1f}" y1="{T - 6}" x2="{x:.1f}" y2="{H - 26}" stroke="var(--line)"/><text x="{x:.1f}" y="{H - 10}" font-size="11" text-anchor="middle" fill="var(--muted)">{ms(v)}</text>'); v += step
    for i, (p, lab) in enumerate(progs):
        y = T + rowh * i + 4
        it, rw, rn = med(JIT[(p, "interp_ms")]), med(JIT[(p, "mixed_rewrite_ms")]), med(JIT[(p, "mixed_run_ms")])
        fns = JIT_FNS[p][0]
        o.append(f'<text x="{L - 10}" y="{y + 22}" font-size="12.5" text-anchor="end" fill="var(--ink)">{E(lab)}</text>')
        o.append(f'<rect x="{L}" y="{y}" width="{max(sx(it) - L, 1):.1f}" height="18" rx="3" fill="#59a14f"/><text x="{sx(it) + 6:.1f}" y="{y + 13}" font-size="11.5" fill="var(--ink)">{ms(it)}</text>')
        o.append(hover((L + sx(it)) / 2, y + 9, f"{lab}: the interpreter", "time", ms(it), "", "", "#59a14f"))
        y2 = y + 22
        o.append(f'<rect x="{L}" y="{y2}" width="{max(sx(rw) - L - 1, 1):.1f}" height="18" rx="3" fill="#bab0ac"/>')
        o.append(f'<rect x="{sx(rw):.1f}" y="{y2}" width="{max(sx(rw + rn) - sx(rw), 1):.1f}" height="18" rx="3" fill="#76b7b2"/>')
        o.append(f'<text x="{sx(rw + rn) + 6:.1f}" y="{y2 + 13}" font-size="11.5" fill="var(--ink)">{ms(rw + rn)} ({fns} functions compiled)</text>')
        o.append(hover((L + sx(rw)) / 2, y2 + 9, f"{lab}: hazel-jit compiling", "time", ms(rw), "functions compiled", str(fns), "#bab0ac"))
        o.append(hover((sx(rw) + sx(rw + rn)) / 2, y2 + 9, f"{lab}: hazel-jit running", "time", ms(rn), "against the interpreter", f"{it / max(rn, 0.1):.1f}× faster", "#76b7b2"))
    o.append("</svg>")
    return fig("".join(o), f"Evaluation two ways, the median of three rounds each, in one job (CI run {JIT_RUN}): the interpreter, and hazel-jit’s mixed mode, which compiles the functions it can to JavaScript (grey) and then runs the program with them (teal). hazel-jit’s whole-program compiling refused every one of these programs (the slides at a hole, the mega programs at a test), so mixed mode is the one that applies. Hover a bar for its time.")

def tab_jit(n):
    rows = []
    for p, lab in PROGRAMS:
        if not JIT.get((p, "interp_ms")): continue
        it, rw, rn = med(JIT[(p, "interp_ms")]), med(JIT[(p, "mixed_rewrite_ms")]), med(JIT[(p, "mixed_run_ms")])
        fns, whole, note = JIT_FNS[p]
        rows.append([E(lab), ms(it), ms(rw), ms(rn), f"<b>{ms(rw + rn)}</b>", f"{it / (rw + rn):.1f}×", f"{it / max(rn, 0.1):.1f}×", str(fns), E(f"refused ({note.replace('_', ' ')})")])
    return table(["program", "interpreter", "mixed: compile", "mixed: run", "mixed: total", "interpreter ÷ mixed total", "interpreter ÷ mixed run", "functions compiled", "whole-program compile"], rows,
                 f"Figure 4’s numbers (CI run {JIT_RUN}).", n)

WATER = json.load(open(os.path.join(HERE, "data", "water-49366386650.json")))   # the first published water numbers (appendix A)
# The water since 2026-12-14, the box only: two slide checks' logs, a line of counters after each held key
BOX_RUNS = [("49386085840", "6f002a2500"), ("49399583321", "3b28b62b9b")]
def slide_steps(run):
    out, prev = {}, None
    for l in open(os.path.join(HERE, "data", f"run-{run}", "slide-check.log"), encoding="utf-8"):
        m = re.match(r"\[([\d.]+) s\] (\d+)-\S+: (\{.*\})\s*$", l)
        if not m: continue
        t, n, d = float(m.group(1)), int(m.group(2)), json.loads(m.group(3)); a = d["aside"]
        w = re.search(r"💧 (\d+) blocks, (\d+) tiles", d["text"]); chk = re.search(r"check: 20 steps, (\d+) tiles, (\w+)", d["text"])
        if prev:
            pt, pd = prev; pa = pd["aside"]
            out[n] = dict(fps=(d["ticks"]["n"] - pd["ticks"]["n"]) / (t - pt), update=(a["update_ms"] - pa["update_ms"]) / max(a["updates"] - pa["updates"], 1),
                          view=(a["view_ms"] - pa["view_ms"]) / max(a["views"] - pa["views"], 1), n=a["updates"] - pa["updates"],
                          blocks=int(w.group(1)) if w else None, tiles=int(w.group(2)) if w else None, check=chk.groups() if chk else None)
        prev = (t, d)
    return out
BOX = {run: slide_steps(run) for run, _ in BOX_RUNS}
# the slide check's steps: 2-5, 7, 8 keys held with the water off; 11 presses Q; 12 the ~5 s after; 13 the C check; 14-16 settled; 18 digging down
BOX_PHASES = [("water off: running, digging, the carpet", [2, 3, 4, 5, 7, 8]), ("first ~5 s after Q: every block awake", [12]), ("water on, settled", [14, 15, 16]), ("water on, digging down", [18])]
def box_phase(steps):
    xs = [BOX[run][i] for run, _ in BOX_RUNS for i in steps]
    rng = lambda k, nd=1: [round(min(x[k] for x in xs), nd), round(max(x[k] for x in xs), nd)]
    tl = sorted({(x["blocks"], x["tiles"]) for x in xs if x["blocks"] is not None})
    awake = "-" if not tl else ("0 blocks" if tl == [(0, 0)] else " or ".join(f"{b} block{'s' if b != 1 else ''}, {t:,} tiles" for b, t in tl))
    return dict(update_ms=rng("update"), view_ms=rng("view"), fps=rng("fps", 0), awake=awake, steps=len(xs))
WATER2 = [dict(phase=lab, **box_phase(steps)) for lab, steps in BOX_PHASES]
W_OFF, W_Q, W_SET, W_DIG = WATER2
W_OLD_DIG = WATER["phases"][3]
BOX_CHECKS = [BOX[run][i]["check"] for run, _ in BOX_RUNS for i in (13, 19)]
assert all(c and c[1] == "same" for c in BOX_CHECKS), BOX_CHECKS
r2 = lambda lo_hi: f"{lo_hi[0]:.1f}" if lo_hi[0] == lo_hi[1] else f"{lo_hi[0]:.1f}–{lo_hi[1]:.1f}"
def fig_water():
    W, L, R, T, rowh = 700, 250, 60, 40, 48
    ph = WATER2 + [dict(W_OLD_DIG, phase="…before the box (2026-12-14, first published)", old=1)]
    xmax = 10.0
    H = T + rowh * len(ph) + 30
    sx = lambda v: L + (W - L - R) * v / xmax
    o = [f'<svg class="viz" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Water: update and view time per frame">']
    lx = L
    for lab, col in (("update (the rules, the water)", "#4e79a7"), ("view (drawing)", "#f28e2b")):
        o.append(f'<rect x="{lx}" y="8" width="12" height="12" rx="2" fill="{col}"/><text x="{lx + 17}" y="18" font-size="12" fill="var(--ink)">{lab}</text>')
        lx += 40 + 7 * len(lab)
    for v in range(0, 11, 2):
        x = sx(v); o.append(f'<line x1="{x:.1f}" y1="{T - 6}" x2="{x:.1f}" y2="{H - 26}" stroke="var(--line)"/><text x="{x:.1f}" y="{H - 10}" font-size="11" text-anchor="middle" fill="var(--muted)">{v} ms</text>')
    for i, p_ in enumerate(ph):
        y = T + rowh * i + 4
        o.append(f'<text x="{L - 10}" y="{y + 20}" font-size="12" text-anchor="end" fill="var(--{"muted" if p_.get("old") else "ink"})">{E(p_["phase"])}</text>')
        for j, (k, col) in enumerate((("update_ms", "#4e79a7"), ("view_ms", "#f28e2b"))):
            lo, hi = p_[k]; yy = y + j * 18; op = 0.5 if p_.get("old") else 1
            o.append(f'<rect x="{L}" y="{yy}" width="{sx(hi) - L:.1f}" height="14" rx="3" fill="{col}" fill-opacity="{0.35 * op}"/>')
            o.append(f'<rect x="{L}" y="{yy}" width="{sx(lo) - L:.1f}" height="14" rx="3" fill="{col}" fill-opacity="{op}"/>')
            o.append(f'<text x="{sx(hi) + 6:.1f}" y="{yy + 11}" font-size="11" fill="var(--ink)">{r2([lo, hi])} ms</text>')
            o.append(hover((L + sx(hi)) / 2, yy + 7, f'{p_["phase"]}: {"update" if j == 0 else "view"}', "per frame", f"{r2([lo, hi])} ms", "awake", p_["awake"], col))
    o.append("</svg>")
    return fig("".join(o), f"Gnome World’s slide in Chrome with its water off and on, per frame: the update (the rules, the water’s passes) and the view (drawing). Each bar is its phase’s range (solid to the low end, faint to the high end) over the slide check’s steps of that phase in two runs of the build whose passes take only the awake blocks’ box (CI run {BOX_RUNS[0][0]}, commit {BOX_RUNS[0][1]}; run {BOX_RUNS[1][0]}, commit {BOX_RUNS[1][1]}). The last, faint row is digging before the box, as first published (run {WATER['run']}, commit 497ef352f0; appendix A). Digging with the water on now costs what the water off costs; only the first seconds after Q, when every block is awake, stand out.")
def tab_water(n):
    fps = lambda v: f"about {1000 / v[0]:,.0f}" if v[0] == v[1] else f"{1000 / v[1]:,.0f}–{1000 / v[0]:,.0f}"
    rows = [[E(p_["phase"]), E(p_["awake"]), str(p_["steps"]), f'{p_["fps"][0]:.0f}–{p_["fps"][1]:.0f}', r2(p_["update_ms"]) + " ms", r2(p_["view_ms"]) + " ms", fps(p_["view_ms"])] for p_ in WATER2]
    return table(["phase", "awake, and tiles handed to the passes", "steps (two runs)", "frames per second, measured", "update", "view", "view alone, as fps"], rows,
                 f"Figure 5’s numbers, the box only: each phase’s range over its steps in CI runs {BOX_RUNS[0][0]} and {BOX_RUNS[1][0]}, computed from the slide check’s counters (time spent ÷ calls, per step). The last column is 1000 ÷ the view’s ms, the frame rate the view alone would allow if the update were free; the measured rate is the headless runner’s, with both and the browser’s own work.", n)
def tab_water_old(n):
    rows = [[E(p_["phase"]), E(p_["awake"]), f'{p_["fps"][0]}–{p_["fps"][1]}', f'{p_["update_ms"][0]}–{p_["update_ms"][1]} ms', f'{p_["view_ms"][0]}–{p_["view_ms"][1]} ms'] for p_ in WATER["phases"]]
    return table(["phase", "awake, and tiles handed to the passes", "frames per second", "update", "view"], rows,
                 f"The water’s cost as first published on 2026-12-14, the passes over the whole strip (CI run {WATER['run']}, commit 497ef352f0).", n)

# ---- The browser's load: two A/B jobs, base and fixed builds served in one job, six cold loads each, alternating
R1_RUN, R2_RUN, TL_RUN = "49405988031", "49444876780", "49399409642"
def ab_rows(run):
    rows = [json.loads(l[7:]) for l in open(os.path.join(HERE, "data", f"run-{run}", "ab.log")) if l.startswith("PHASES ")]
    return {lab: [r for r in rows if r["label"] == lab] for lab in ("base", "fix")}
R1, R2 = ab_rows(R1_RUN), ab_rows(R2_RUN)
assert all(len(R[l]) == 6 for R in (R1, R2) for l in ("base", "fix"))
fm = lambda R, lab, f: st.median(f(r) for r in R[lab])
first = lambda R, lab: [r["first"] for r in R[lab]]
S = lambda v: f"{v / 1000:.1f} s"
S2 = lambda v: f"{v / 1000:.2f} s"
ARMS = [("round 1, base", R1, "base", "#9c755f", "8d15f56b9a"), ("round 1, fixed", R1, "fix", "#4e79a7", "9ce4632a55"),
        ("round 2, base", R2, "base", "#9c755f", "a0eeb82d80"), ("round 2, fixed", R2, "fix", "#59a14f", "4934574ab0")]
COLD = [float(x) for x in re.search(r"first frames \(s\): (.*)", open(os.path.join(HERE, "data", f"run-{TL_RUN}", "cold.log")).read()).group(1).split()]
def fig_rounds():
    W, L, R, T, rowh = 700, 130, 70, 30, 40
    H = T + rowh * len(ARMS) + 34; xmax = 11500
    sx = lambda v: L + (W - L - R) * v / xmax
    o = [f'<svg class="viz" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="First frame, base and fixed builds, two rounds">']
    for s in range(0, 12, 2):
        x = sx(s * 1000); o.append(f'<line x1="{x:.1f}" y1="{T - 6}" x2="{x:.1f}" y2="{H - 28}" stroke="var(--line)"/><text x="{x:.1f}" y="{H - 12}" font-size="11" text-anchor="middle" fill="var(--muted)">{s} s</text>')
    for i, (lab, Rr, arm, col, build) in enumerate(ARMS):
        y = T + rowh * i + (8 if i >= 2 else 0); xs = first(Rr, arm); m = st.median(xs)
        o.append(f'<text x="{L - 10}" y="{y + 17}" font-size="12.5" text-anchor="end" fill="var(--ink)">{E(lab)}</text>')
        o.append(f'<rect x="{L}" y="{y + 3}" width="{sx(m) - L:.1f}" height="22" rx="3" fill="{col}" fill-opacity="0.8"/>')
        o.append(hover((L + sx(m)) / 2, y + 14, lab, "first frame, median of 6", S2(m), "range", f"{S2(min(xs))} – {S2(max(xs))}", col))
        for j, v in enumerate(xs):
            o.append(f'<circle cx="{sx(v):.1f}" cy="{y + 14}" r="3.5" fill="var(--paper)" stroke="var(--ink)" stroke-width="1.3"/>')
            o.append(hover(sx(v), y + 14, f"{lab}, load {j + 1} of 6", "first frame", S2(v), "build", build, col))
        o.append(f'<text x="{sx(max(xs)) + 8:.1f}" y="{y + 18}" font-size="12" font-weight="600" fill="var(--ink)">{S2(m)}</text>')
    o.append("</svg>")
    return fig("".join(o), f"Gnome World’s slide in headless Chrome on GitHub’s runner: the time from navigation to the livelit’s first frame, the base and the fixed build served in one job and opened cold in turn, six loads each. Bar, the median; circles, the six loads. Round 1 is CI run {R1_RUN} (base 8d15f56b9a, fixed 9ce4632a55); round 2 is CI run {R2_RUN} (base a0eeb82d80, fixed 4934574ab0). In both rounds every fixed load is faster than every base load. Compare within a round only: round 2’s base has round 1’s fixes, yet its job ran every phase faster than round 1’s. Hover a bar or a circle.")
LOADK = [("downloading", "#bab0ac"), ("starting scripts", "#9c755f"), ("reading saved state", "#b07aa1"), ("applying theme", "#edc948"), ("loading program", "#4e79a7"), ("type checking", "#f28e2b"), ("first view", "#e15759"), ("drawing", "#59a14f")]
LOADM = {(arm, k): fm(R2, arm, lambda r, k=k: r["load"][k]) for arm in ("base", "fix") for k, _ in LOADK}
def fig_loadlist():
    W, L, R, T, rowh = 700, 130, 70, 56, 46
    H = T + rowh * 2 + 36; xmax = 6500
    sx = lambda v: L + (W - L - R) * v / xmax
    o = [f'<svg class="viz" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="The page’s own load list, base and fixed, round 2">']
    lx, ly = 8, 8
    for k, col in LOADK:
        if lx + 30 + 7 * len(k) > W: lx, ly = 8, ly + 18
        o.append(f'<rect x="{lx}" y="{ly}" width="12" height="12" rx="2" fill="{col}"/><text x="{lx + 17}" y="{ly + 10}" font-size="12" fill="var(--ink)">{k}</text>'); lx += 30 + 7 * len(k)
    for s in range(0, 7):
        x = sx(s * 1000); o.append(f'<line x1="{x:.1f}" y1="{T - 6}" x2="{x:.1f}" y2="{H - 28}" stroke="var(--line)"/><text x="{x:.1f}" y="{H - 12}" font-size="11" text-anchor="middle" fill="var(--muted)">{s} s</text>')
    for i, (arm, lab) in enumerate((("base", "round 2, base"), ("fix", "round 2, fixed"))):
        y = T + rowh * i + 6; h = rowh - 18; x0 = 0; tot = sum(LOADM[(arm, k)] for k, _ in LOADK)
        o.append(f'<text x="{L - 10}" y="{y + h / 2 + 4:.1f}" font-size="12.5" text-anchor="end" fill="var(--ink)">{lab}</text>')
        for k, col in LOADK:
            v = LOADM[(arm, k)]; xa, xb = sx(x0), sx(x0 + v)
            o.append(f'<rect x="{xa:.1f}" y="{y}" width="{max(xb - xa - 1.5, 0.8):.1f}" height="{h}" rx="3" fill="{col}"/>')
            if xb - xa > 46: o.append(f'<text x="{(xa + xb) / 2:.1f}" y="{y + h / 2 + 4:.1f}" font-size="11" text-anchor="middle" fill="#fff">{ms(v)}</text>')
            o.append(hover((xa + xb) / 2, y + h / 2, f"{lab}: {k}", "time, median of 6", ms(v), "share of the list", f"{100 * v / tot:.0f}%", col)); x0 += v
        o.append(f'<text x="{sx(x0) + 6:.1f}" y="{y + h / 2 + 4:.1f}" font-size="12" font-weight="600" fill="var(--ink)">{S2(tot)}</text>')
    o.append("</svg>")
    return fig("".join(o), f"The same loads as Figure 7’s round 2, by the page’s own list of phases (the list #3273 shows under the loading nut), which ends at the editor’s first frame: the median of six loads for each phase, base a0eeb82d80 and fixed 4934574ab0 (CI run {R2_RUN}). Only “drawing” changed: it runs from the first display to the next animation frame, and the second draw of the editor and the first post to the worker used to sit in it. Loading the program and type checking, 2.8 s together, are the same in both. Hover a segment.")
def tab_rounds(n):
    rows = []
    for lab, Rr, arm, col, build in ARMS:
        xs = first(Rr, arm); rows.append([E(lab), f"<code>{build}</code>", "6", f"<b>{S2(st.median(xs))}</b>", f"{S2(min(xs))} – {S2(max(xs))}"])
    return table(["arm", "build", "cold loads", "first frame, median", "range"], rows, f"Figure 7’s numbers, computed from the A/B jobs’ logs (CI runs {R1_RUN} and {R2_RUN}).", n)
mv = lambda R, arm, i: fm(R, arm, lambda r: r["views"][i])
FIXES = [
 ("1", "The tutorial’s lessons are parsed when the tutorial opens, not at every start", "ac3dee9d40, cbcc9d0019", "modules initialized, ms after navigation", fm(R1, "base", lambda r: r["modules_at"]), fm(R1, "fix", lambda r: r["modules_at"]), "−0.6 to −0.8 s"),
 ("1", "On a first visit the theme comes from a generated stylesheet, not from evaluating the Colors slide", "a1a7711d90", "saved state read to model loaded", fm(R1, "base", lambda r: r["theme"]), fm(R1, "fix", lambda r: r["theme"]), "−0.58 s"),
 ("1", "<code>DefStatics.tfree_of_item</code> walks each type once", "9dd14bd61a", "the first statics", fm(R1, "base", lambda r: r["statics"]), fm(R1, "fix", lambda r: r["statics"]), "−20 to −126 ms"),
 ("2", "The first worker request is posted after the first frame", "1d4bd086a7", "posting to the worker before the first frame", fm(R2, "base", lambda r: r["post"]), -1, "−640 ms"),
 ("2", "That request is held while the statics wait to be refreshed: one post, not two", "f6eff3536a", "posts of the program in a load (count)", fm(R2, "base", lambda r: len(r["posts"])), fm(R2, "fix", lambda r: len(r["posts"])), "the answer −531 ms; long tasks in the first 5 s −1.1 s"),
 ("2", "Font metrics are measured at boot, so the editor is drawn once, not twice", "5b8ab70b31, 007b6c8d45, 59e33fba41", "the second draw of the editor before the first frame", mv(R2, "base", 1), mv(R2, "fix", 1), "−652 ms"),
 ("2", "The worker keeps a request’s shared values after posting its result", "2b4c0d3cbb", "the worker’s last answer, after navigation", fm(R2, "base", lambda r: r["first"] + r["result_last_after"]), fm(R2, "fix", lambda r: r["first"] + r["result_last_after"]), "the answer −484 ms"),
]
def tab_fixlist(n):
    f = lambda v, what: ("none" if v < 0 else f"{v:.0f}" if "count" in what else ms(v))
    rows = [[rd, what, f"<code>{c}</code>", meas, f(b, meas), f(x, meas), E(q)] for rd, what, c, meas, b, x, q in FIXES]
    return table(["round", "change", "commits", "what the A/B job’s log holds for it", "base, median of 6", "fixed, median of 6", "its effect alone, as #3202’s description gives it"], rows,
                 f"Each change, with the mark in the A/B job’s log nearest to it (medians of six loads, CI runs {R1_RUN} and {R2_RUN}; the fixed arm has all of its round’s changes at once), and the effect of the change alone, quoted from #3202’s description: those came from intermediate builds whose logs this report does not hold.", n)
LT = [fm(R2, a, lambda r: r["lt5_ms"]) for a in ("base", "fix")]; FR = [fm(R2, a, lambda r: r["fr5_n"]) for a in ("base", "fix")]
POST1 = [fm(R2, "fix", lambda r: r["posts"][0][i]) for i in range(3)]
FF = [r for r in json.load(open(os.path.join(HERE, "data", "run-49399583321", "ff-results.json"))) if r["slug"] == "livelits-gnome-world"][0]
assert FF["drawn"] and FF["error"] is None and FF["after"]["drawn"]
R1B, R1F, R2B, R2F = (st.median(first(Rr, a)) for Rr, a in ((R1, "base"), (R1, "fix"), (R2, "base"), (R2, "fix")))
DEMO_W = '<a class="demo" href="https://build.hazel.org/trial/1018-gnome-world/?slide=livelits-gnome-world&amp;fresh=1">▶ Gnome World</a>'
DEMO_D = '<a class="demo" href="https://build.hazel.org/trial/994-pinball-livelit/?slide=livelits-gnome-dig-foreign-model&amp;hud&amp;fresh=1">▶ Gnome Dig</a>'
HARNESS = sum(PHM[("gnome-world", k)] for k, _, _ in PHASES)

# ---- Figure: whole-program passes against per-item work (a sketch, not measured)
def fig_items():
    W, H = 720, 250
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Whole-program passes against per-item work">']
    passes = [("parse", "#4e79a7"), ("MakeTerm", "#e15759"), ("statics", "#f28e2b"), ("evaluation", "#59a14f")]
    o.append('<text x="20" y="24" font-size="13" font-weight="600" fill="var(--ink)">Today: every pass over the whole program, on load and after every edit</text>')
    for i, (lab, col) in enumerate(passes):
        y = 38 + 22 * i
        o.append(f'<rect x="120" y="{y}" width="560" height="16" rx="3" fill="{col}" fill-opacity="0.85"/><text x="110" y="{y + 12}" font-size="11.5" text-anchor="end" fill="var(--ink)">{lab}</text>')
    o.append('<text x="20" y="150" font-size="13" font-weight="600" fill="var(--ink)">Per item: the program divided into its items; an edit redoes only the edited item’s work</text>')
    n = 12; w = 560 / n
    for k in range(n):
        x = 120 + k * w
        edited = k == 7
        for i, (lab, col) in enumerate(passes):
            y = 164 + 18 * i
            o.append(f'<rect x="{x + 1:.1f}" y="{y}" width="{w - 3:.1f}" height="13" rx="2" fill="{col}" fill-opacity="{0.9 if edited else 0.18}"/>')
    o.append(f'<text x="{120 + 7.5 * w:.1f}" y="{164 + 18 * 4 + 6}" font-size="11" text-anchor="middle" fill="var(--ink)">the edited item</text>')
    for i, (lab, _) in enumerate(passes):
        o.append(f'<text x="110" y="{164 + 18 * i + 11}" font-size="11.5" text-anchor="end" fill="var(--ink)">{lab}</text>')
    o.append("</svg>")
    return fig("".join(o), "A sketch, not measured. Above: today each phase is a pass over the whole program, on load and again after every edit. Below: with the program divided into items (top-level definitions and members), the phases run per item, and an edit redoes the edited item’s, the others’ kept; a first load still does all of them, once.")

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 099 · Hazel, performance · 2026-12-14, revised {updated} MST · <span class="wip">work in progress</span> · after <a href="../098/">report 098</a></p>
<h1>{TITLE}</h1>
<p class="subtitle">Matthew, 2026-12-14: Gnome World’s slide loads slowly enough that it got its own PR (#3202); where does its load time go, and what would shorten it? Revised 2026-12-16: what was fixed since. {DEMO_W}</p>
<p class="main-idea"><b>The main idea.</b> Two rounds of fixes to what the page did around the program brought Gnome World’s first frame in Chrome from {S(R1B)} to {S(R1F)}, then from {S(R2B)} to {S(R2F)}. What is left is mostly passes over the whole 165 KB program: parsing, building the term (MakeTerm) and the statics. No single fix shortens those; per-item work is the open remedy.</p>
<ul class="findings">
<li><b>In the browser</b>: first frame {S(R2F)}, the median of six cold loads, each round one A/B job (<a href="#browser">8</a>).</li>
<li><b>In the test harness</b>, as of 12-14, not re-measured: {S(HARNESS)}; MakeTerm 2.9 s, statics 1.6 s, parsing 1.25 s (<a href="#phases">2</a>).</li>
<li><b>MakeTerm</b> is spread over many functions, none above 9% (<a href="#maketerm">3</a>).</li>
<li><b>Two fixes, no change</b>: <code>Ctx.added_bindings</code> and the completion’s appends (<a href="#fixes">4</a>).</li>
<li><b>Gnome Dig’s evaluation</b>, 9.6 s: fixed 12-14, now 9–30 ms (<a href="#eval">5</a>).</li>
<li><b>Water</b>: digging with it on costs {r2(W_DIG["update_ms"])} ms an update, as with it off; it was {W_OLD_DIG["update_ms"][0]}–{W_OLD_DIG["update_ms"][1]} ms. Firefox loads the slide again (<a href="#water">6</a>).</li>
<li><b>Open</b>: per-item work on this program (<a href="#items">7</a>); one {ms(POST1[1])} post to the worker after the first frame (<a href="#browser">8</a>).</li>
</ul>
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#setting">The setting</a>: the slide, its branch, and the two ways its load is timed.</li>
<li>2. <a href="#phases">Where a load’s time goes</a>: the harness’s four phases, as of 12-14.</li>
<li>3. <a href="#maketerm">Inside MakeTerm</a>: a profile of the largest phase.</li>
<li>4. <a href="#fixes">Two fixes that changed nothing</a>: each measured old against new.</li>
<li>5. <a href="#eval">Evaluation, and what hazel-jit changes</a>: Gnome Dig’s 9.6 s, and its fix, landed.</li>
<li>6. <a href="#water">Water, on demand</a>: its cost now that only the awake blocks’ box is stepped; Firefox.</li>
<li>7. <a href="#items">What would shorten it: per-item work</a>: the design, and what report 100 measured of it.</li>
<li>8. <a href="#browser">The browser’s load, timed and shortened</a>: two rounds of fixes, and what is left.</li>
<li>9. <a href="#next">What next</a>: what is open, and what was done since 12-14.</li>
<li>10. <a href="#method">How this was measured</a></li>
<li>A. <a href="#app-first">The water’s numbers as first published</a></li>
</ol>

<h2 id="setting">1. The setting</h2>
<p><b>Gnome World is a game written in Hazel, shown as a livelit slide; its program is 165 KB, about 38,500 nodes, and it got its own PR because loading it, like Gnome Dig before it, slowed the deck it was in.</b> {DEMO_W} The slide is Gnome World’s rules and drawing, generated from the game’s Hazel modules, with the slide’s own glue (#3202, on #3010’s livelit branch). That branch is based on modular editors (#2469) as of late October, so it already has #2469’s faster context (its stored sizes and name-keyed maps); every number here is with it, and dev’s own fix for the same cost (#3265) is not on this branch. Its program is 815 <code>let</code>s, 36 type definitions (mostly large labeled tuples), 3 modules and 2 livelits. Both games keep their model foreign, beside the program.</p>
<p><b>The load is timed two ways, and the two are different measurements.</b> Sections 2 to 5 use a test harness: Hazel’s own phases (OCaml compiled to JavaScript by js_of_ocaml) run under node with no page, on the measurement branch as of 2026-12-14; evaluation is Hazel’s interpreter, unless section 5 says hazel-jit. Section 8 uses headless Chrome: the time from navigation to the livelit’s first frame, on the release build.</p>

<h2 id="phases">2. Where a load’s time goes</h2>
<p><b>On Gnome World, the harness’s load is about {S(HARNESS)}, half of it MakeTerm; on Gnome Dig it was 14 s, evaluation taking 9.6 s, twice everything else together, until section 5’s fix.</b> The load here is the editor’s steps in a test, with no browser: parse the text into the editor’s structure, build the term, run the statics with elaboration, evaluate. A slide in the browser also starts the page, lays out and draws the program, posts it to the worker, and compiles and runs the livelit; section 8 times that.</p>
<p><b>These numbers are as of 2026-12-14 and were not measured again after the later fixes.</b> One of those fixes is in a phase the harness times: <code>DefStatics.tfree_of_item</code> walking each type once (9dd14bd61a), which #3202’s description puts at 20 to 126 ms less statics. The others are in the page’s startup, its drawing and its worker, which the harness does not run, so they would not change Figure 1. Gnome Dig’s bar is from before its fix.</p>
{fig_phases()}
{tab_phases(nt())}
<p><b>The mega corpus shows the same order</b>, MakeTerm about twice the statics, and parsing close to the statics. Gnome Dig’s evaluation is the outlier; section 5 says why.</p>

<h2 id="maketerm">3. Inside MakeTerm</h2>
<p><b>MakeTerm is half the canonical completion, half building the term, and its time is spread over many functions, none above 9%.</b> The completion (<code>complete_segment_deep</code>) supplies the missing parts of unfinished forms so a program can be read as a term; on a complete program like Gnome World it finds nothing to add, but it still walks and regroups every segment. Building the term (<code>go_impl</code>) reads each tile’s shape and mold, records each term’s data by id, and collects each term’s surrounding whitespace and comments. Each is close to linear; there are simply many of them, each over the whole program.</p>
{fig_profile()}

<h2 id="fixes">4. Two fixes that changed nothing</h2>
<p><b>Two places looked quadratic, and fixing each changed the slides’ load by no more than its own run-to-run spread.</b> Each was measured with its old and new code alternated in one job on one runner, so the two arms share every condition.</p>
<ul>
<li><b><code>Ctx.added_bindings</code></b> took the length of the whole context at every <code>let</code>, which made dev’s statics quadratic on long chains of top-level definitions (report 098, which measures dev’s fix, #3265; that PR is open with a review requested, as of 2026-12-16). On Gnome World’s branch it is already fixed, by #2469’s stored sizes, and its definitions are not one long chain: all three versions are within 0.9–1.2× of each other.</li>
<li><b>The completion’s appends</b>: its fold over a segment appended each piece to the end of the list, copying it every time. Built in reverse instead, MakeTerm is 0.89× to 1.17× its old time on the slides and mega-2k and -4k, inside the spread, with the same term; only on mega-1k is the gain outside the spread, about 9%.</li>
</ul>
{fig_fixes()}
{tab_fixes(nt())}

<h2 id="eval">5. Evaluation, and what hazel-jit changes</h2>
<p><b>Gnome Dig’s 9.6 s of evaluation was real work, not an error: its livelit’s <code>expand</code>, which evaluating the slide’s last line calls, built a whole starting level only to read its score. The fix that skips the level landed on 2026-12-14; with it, evaluation takes 9–30 ms.</b> {DEMO_D} Both slides end the same way, a livelit on its initial model, the game <code>Waiting</code>. Gnome World’s <code>expand</code>, given <code>Waiting</code>, returns constants, and its evaluation takes 23 ms. Gnome Dig’s called <code>game_of(m)</code>, which for <code>Waiting</code> is <code>start(7.)</code>, the level for seed 7, built in the interpreter, then read its score, gems, lives and level. Figures 1 and 4 show it before the fix.</p>
{fig_jit()}
{tab_jit(nt())}
<p><b>hazel-jit helps where evaluation does real work, and costs more than it saves where it does not.</b> Its whole-program compiling refused all five programs. Its mixed mode compiled 120 of Gnome Dig’s functions in 1.3 s and ran the program in 0.54 s, 1.9 s against the interpreter’s 8 s; on Gnome World, compiling 146 functions took 0.6 s to save a few of its 20 ms; on the mega programs, 7 functions, about no change. A compiled program could be kept, as Gnome World’s parts are, so that a load pays only the run.</p>
<p><b>Not building the level removes the cost: with <code>expand</code> answering <code>Waiting</code> with the starting numbers (score 0, 10 gems, 3 lives, level 0), Gnome Dig’s evaluation takes 9–30 ms instead of 9.6 s, and the slide evaluates to the same record</b> (three rounds in one job, CI run 49363493819, on the measurement branch: a one-line change to <code>make_dig.py</code> and the two Dig slides it writes). Its harness load becomes about 4.1 s, like Gnome World’s.</p>
<p><b>Landed, 2026-12-14:</b> the same change is on #3010’s branch (commit e825f3af3a, “Gnome Dig: expand answers a waiting game with its starting numbers, without building the level”) and merged from there into Gnome World’s (75f1afabc7). The 9–30 ms is the measurement branch’s; the harness was not run again on #3010’s branch. Still unanswered: the view still calls <code>game_of</code>, so drawing the waiting slide may build the level once in the browser, which the harness does not draw.</p>
<h2 id="water">6. Water, on demand</h2>
<p><b>Gnome World’s water, the largest cost of the game’s first Hazel port, is in the slide on demand, off when it starts and switched on by pressing Q. Since 2026-12-14 only the awake blocks’ box goes through its passes: digging with the water on costs {r2(W_DIG["update_ms"])} ms an update over 80 tiles, inside the range of the water off ({r2(W_OFF["update_ms"])} ms), where it cost {W_OLD_DIG["update_ms"][0]}–{W_OLD_DIG["update_ms"][1]} ms over about 1,000 tiles.</b> {DEMO_W} The slide runs the game’s own pure water rules (<code>Water.hz</code>, its passes down and across) the way the page does, over the awake 8×8 blocks near the gnome, from the water the level’s plan starts with; digging wakes the blocks around the dug tile, and the gnome can swim. It is on #3202’s branch, off by default.</p>
{fig_water()}
{tab_water(nt())}
<p><b>What changed (commit 241e02affe, checked in 6f002a2500’s build):</b> the passes take the awake blocks’ rows and columns, plus one column each side and one row below, not the whole strip around the gnome. A sleeping block gives no water and takes some only beside an awake one, so the result is the same. The slide checks that: a development key, C, runs 20 steps both ways and compares every tile’s water, every block’s wake time and the sweep’s direction. Both runs’ checks read “same”, twice each: over 25,200 tiles with every block awake, and 2,560 after digging. The seconds after Q still cost the most, {r2(W_Q["update_ms"])} ms an update in the step after the key (and {BOX[BOX_RUNS[0][0]][11]["update"]:.1f} and {BOX[BOX_RUNS[1][0]][11]["update"]:.1f} ms in the short step that presses it): every block is awake then, so the box is the whole window. The first published 7.4–9.2 ms for those seconds was not taken from the log the same way, so the two are not compared here. These ranges are from single key-held steps in two runs; one step can run 2 ms slow with nothing awake, as the water-off range shows. The numbers first published here, before the box, are in appendix A.</p>
<p><b>Firefox loads the slide again (fixed 2026-12-14).</b> The water’s roughly 100 helper members made the livelit’s chain of nested member <code>let</code>s 240 deep, and Firefox’s smaller stack overflowed while loading. The generator now groups members into blocks, the glue in blocks of 16 (27 deep), the Rules and Ops modules in blocks of 8; no member’s code changed. The smallest node stack the command line needs went from about 900 KB to 750 KB (quoted from #3202’s description; <code>stack-ladder.yml</code>, CI run 49397719986, which kept no file). In CI run 49399583321 (commit 3b28b62b9b) Firefox drew the slide {FF["load_s"]} s after opening it, with no error, and still drew after play: one load, in the slide check’s build, which is slower than the release build.</p>
<p><b>Still simplified from the page:</b> only blocks near the gnome are stepped; no rivers, rain or drying; the roots by the page’s fallback formula; not yet checked against the page tile for tile. The in-place version of the rules (<code>WaterAct.hz</code>, about 4× the page’s JavaScript in the game) needs Hazel’s arrays and actions (#2873), which are not on the livelit branches.</p>
<h2 id="items">7. What would shorten it: per-item work</h2>
<p><b>Since the harness’s time is spread over whole-program passes, the remedy is not to make each pass over the whole program on every load and edit: divide the program into items and do each item’s work apart. This is still untried on Gnome World’s program.</b> An edit then redoes only its item’s parse, term, statics and evaluation request; a first load still does all of them once, but can show the program as items finish.</p>
{fig_items()}
<p><b>Andrew’s per-item series is that design</b>, six stacked PRs (as of 2026-12-14): dividing a program into items and completing each apart (#2935), parse basics for it (#2940), normalizing, parsing, laying out and viewing per item (#2937), per-item statics (#2939), and sending the evaluation request in pieces (#2941). Per-item statics is also where report 098’s Adapton work would fit: a thunk per item, named by its id.</p>
<p><b>Report 100 has since measured per-item statics on an edit, not on a load.</b> The modular editors’ per-item statics (<code>DefStatics</code>, already on this branch) re-checks only the definitions an edit reaches, but walks the whole chain and sums every item above the edit each time: 166 ms an edit at 5,000 small synthetic definitions, against dev’s 383 ms, and 64 ms for adapton-ml producing the same outputs. That says an edit’s statics need not cost the whole program. It says nothing yet about a first load, where every item is new, nor about parsing and MakeTerm, the larger part of Figure 1.</p>

<h2 id="browser">8. The browser’s load, timed and shortened</h2>
<p><b>In headless Chrome on GitHub’s runner, Gnome World’s slide now shows its livelit’s first frame {S(R2F)} after navigation (the median of six cold loads; {S2(min(first(R2, "fix")))} to {S2(max(first(R2, "fix")))}). Two rounds of fixes on 2026-12-14 got it there, each measured against its base in one job: {S(R1B)} to {S(R1F)}, then {S(R2B)} to {S(R2F)}. None of them touched parsing, MakeTerm or evaluation.</b> {DEMO_W} Each job builds the base and the fixed commit, serves both, and opens the slide cold in each in turn, six times; in both rounds every fixed load was faster than every base load, so each round’s gain is outside its loads’ spread. Each round is one job on one runner.</p>
{fig_rounds()}
{tab_rounds(nt())}
<p><b>Round 1 removed work the page did before it reached the program</b> (CI run {R1_RUN}): the tutorial’s lessons were parsed at every start, and a first visit evaluated the built-in Colors slide to make a theme the stylesheet already holds (a generated file now, checked byte for byte by a test). Its third change, to the statics, shows as {ms(FIXES[2][4] - FIXES[2][5])} in the medians, inside the loads’ spread. <b>Round 2 removed work the page did twice</b> (CI run {R2_RUN}): the editor was drawn, the font measured, and the editor drawn again; and the program, {POST1[2] / 1e6:.1f} MB, was posted to the worker before the first frame and then a second time, because the boot’s statics ran without evaluation. Table 6 gives each change, the mark in the job’s log nearest to it, and its own effect as #3202’s description states it.</p>
{tab_fixlist(nt())}
{fig_loadlist()}
<p><b>What is left before the editor’s first frame is the program itself: loading it {S(LOADM[("fix", "loading program")])}, type checking {S(LOADM[("fix", "type checking")])}, the first view {S(LOADM[("fix", "first view")])}, of {S(sum(LOADM[("fix", k)] for k, _ in LOADK))}</b> (Figure 8, the fixed build; the livelit’s own first frame follows about {(R2F - fm(R2, "fix", lambda r: r["load_total"])) / 1000:.1f} s later). After the first frame, the fixed build spends {S(LT[1])} of its first 5 s in long tasks, where the base spent {S(LT[0])}, and draws {FR[1]:.0f} frames there against {FR[0]:.0f}. The one hitch left is the single post of the program to the worker: {ms(POST1[1])} on the main thread, starting {S(POST1[0])} after the first frame. #3273, open to dev with its checks green as of 2026-12-16, shows Figure 8’s list under the loading nut, each phase with its time.</p>
<p><b>The harness’s {S(HARNESS)} and the browser’s {S(R2F)} are close by accident; they do not measure the same thing.</b> The harness is parse, MakeTerm, statics and evaluation under node, in the test’s build, on the measurement branch. The browser’s time has the page’s download and start, layout, drawing, and the livelit’s compile and first frame in it, on the release build; evaluation in the worker comes after. Its own list gives 1.7 s to loading the program and 1.1 s to type checking, where the harness gives parsing and MakeTerm 4.2 s and the statics 1.6 s. The two were not run on one build in one job, so this report cannot say how much of that gap is the build and how much is what each phase’s mark covers.</p>
<p><b>Before the fixes, where a load went</b> (CI run {TL_RUN}, commit c3067ecc08): four cold loads of the release build reached the first frame in {min(COLD):.1f} to {max(COLD):.1f} s. In the slide check’s build, which keeps names and is about 30% slower, one load of 12.75 s held: parse 0.5 s, MakeTerm 1.0, layout 0.4; the first statics 2.5; the editor drawn twice (2.1 with layout); the program posted to the worker on the main thread, 1.1 s. Those are quoted from #3202’s description. The later rounds went after the last two.</p>

<h2 id="next">9. What next</h2>
<ol>
<li>Try Andrew’s per-item series on Gnome World’s program: measure its load and an edit with it, phase by phase, as in section 2.</li>
<li>Run the harness again on #3202’s branch as it is now, and on the release build beside the browser’s list, so sections 2 and 8 can be compared phase for phase.</li>
<li>The single post to the worker, {ms(POST1[1])} about {S(POST1[0])} after the first frame: send the program in pieces, or off the main thread.</li>
<li>For dev, measure the remaining whole-program cost the statics profile names, recording a type and status for every node in a balanced map (39% of the statics after #3265).</li>
<li>Gnome Dig: check in the browser whether its view builds the level when the waiting slide is first drawn.</li>
<li>Gnome World’s drawing: the world is drawn more simply than the game’s; port World’s own drawing modules for ground, trees and houses, and time the view with them.</li>
<li>Water: decide whether to bring #2873’s arrays and actions to the livelit branches for the in-place rules; check the water against the page tile for tile.</li>
</ol>
<p><b>Done since this report’s first version (2026-12-14):</b></p>
<ul>
<li><s>Put Gnome Dig’s <code>expand</code> fix on #3010’s branch.</s> Landed 2026-12-14, commit e825f3af3a (section 5).</li>
<li><s>Water: hand the passes only the awake blocks’ tiles.</s> Done 2026-12-14, commit 241e02affe: {r2(W_DIG["update_ms"])} ms an update while digging (section 6).</li>
<li><s>Time the browser’s part of a slide’s load.</s> Timed, and shortened in two rounds, 2026-12-14 (section 8).</li>
<li>Not on the first list: Firefox’s stack overflow on load, fixed 2026-12-14 (section 6).</li>
</ul>

<h2 id="method">10. How this was measured</h2>
<p><b>The harness (sections 2 to 5), as of 2026-12-14.</b> CI runs on hazelgrove/hazel’s branch <code>measure/3265-gnome-world</code>, which is Gnome World’s slide branch (#3202) with measurement-only toggles and a timing test (<code>test/Test_StaticsCorpusTiming.re</code>), in the JavaScript build under node on GitHub’s runner, timed with <code>performance.now()</code>: the phases (run {PH_RUN}, three rounds per program, each from its own parse); the <code>added_bindings</code> comparison (run {AB_RUN}) and the completion comparison (run {MT_RUN}), each five rounds after a warm-up with its arms alternated; a CPU profile of one Gnome World load (<code>node --cpu-prof</code>); evaluation with the interpreter and with hazel-jit (run {JIT_RUN}); Gnome Dig with its fix (run 49363493819). The programs are the slides’ own <code>.hz</code> files and the corpus’s <code>hazel-programs/mega</code>.</p>
<p><b>The water (section 6).</b> The slide check (<code>scripts/slide_check.mjs</code>) plays the slide in headless Chrome on GitHub’s runner, holding keys in turn and printing the slide’s counters after each. This report computes each step’s update and view time as time spent ÷ calls between two prints, from the logs of runs {BOX_RUNS[0][0]} and {BOX_RUNS[1][0]} (in <code>data/run-*/slide-check.log</code>). Steps 2 to 5, 7 and 8 are the water off; 12, the seconds after Q; 14 to 16, settled; 18, digging down. Firefox’s load is from run {BOX_RUNS[1][0]}’s <code>ff-results.json</code>.</p>
<p><b>The browser’s load (section 8).</b> <code>gw-ab.yml</code> builds two commits’ release builds in one job and opens the slide cold in each in turn with <code>scripts/load_timeline.mjs</code>, a fresh headless Chrome each time, six loads each; the first frame is the livelit’s first tick, in ms after navigation. The medians and ranges in Figures 7 and 8, Table 5, Table 6’s middle columns, the long tasks, frames and the post are computed here from the jobs’ <code>ab.log</code> (runs {R1_RUN} and {R2_RUN}, in <code>data/run-*/</code>); the four cold loads from run {TL_RUN}’s <code>cold.log</code>. Quoted from #3202’s description, not computed here: each change’s effect alone (Table 6’s last column), the 12.75 s load’s split (run {TL_RUN}), and the stack ladder (run 49397719986). Report 100’s numbers are its own. All times are a GitHub runner’s; a laptop’s will differ.</p>

<h2 id="app-first">A. The water’s numbers as first published</h2>
<p><b>Moved here on 2026-12-16, when section 6 took the numbers of the build whose passes take only the awake blocks’ box.</b> These are the first published ones, from one slide check (CI run {WATER['run']}, commit 497ef352f0), when the passes covered the whole strip around the gnome: one awake block cost as much as many. How its ranges were taken from the log is not recorded; section 6’s are computed step by step. Section 6’s first version said the water added about 3–7 ms an update while any block was awake.</p>
{tab_water_old(nt())}
</main></body>'''

G92 = open(os.path.join(ROOT, "092", "gen092.py")).read()
EXTRA = G92[G92.index('EXTRA = """') + 11: G92.index('"""', G92.index('EXTRA = """') + 11)]
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
G91 = open(os.path.join(ROOT, "091", "gen091.py")).read()
BUBBLE = G91[G91.index('BUBBLE = """') + 12: G91.index('</script>"""') + 9]
BUBBLE_CSS = G91[G91.index("  .bubble {"): G91.index("  .bubble .k") + G91[G91.index("  .bubble .k"):].index("\n")]
MORE = """
.subtitle { color: var(--muted); margin-top: -0.4rem; }
.main-idea { border-left: 4px solid var(--accent); padding: 0.5rem 0.9rem; margin: 1rem 0; background: color-mix(in srgb, var(--accent) 7%, var(--paper)); }
ul.findings li { margin: 0.25rem 0; }
.wrap { overflow-x: auto; max-width: 100%; }
figure { margin: 1.2rem 0; }
a.demo{display:inline-block;padding:2px 10px;border:1px solid var(--accent);border-radius:12px;text-decoration:none;font-weight:600}
""" + BUBBLE_CSS + "\n"
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + MORE + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))
json.dump({"title": TITLE, "blurb": BLURB, "runs": {"phases": PH_RUN, "added_bindings": AB_RUN, "maketerm": MT_RUN, "jit": JIT_RUN, "water_first_published": WATER["run"], "water_box": [r for r, _ in BOX_RUNS],
                    "browser_ab_round_1": R1_RUN, "browser_ab_round_2": R2_RUN, "browser_cold_loads": TL_RUN},
           "browser": {"what": "ms from navigation to the livelit's first frame, headless Chrome on GitHub's runner, release build, six cold loads per arm, alternating",
                       "round_1": {"base": first(R1, "base"), "fixed_9ce4632a55": first(R1, "fix")}, "round_2": {"base_a0eeb82d80": first(R2, "base"), "fixed_4934574ab0": first(R2, "fix")},
                       "round_2_load_list_median_ms": {arm: {k: LOADM[(arm, k)] for k, _ in LOADK} for arm in ("base", "fix")}},
           "water_box_phases": WATER2,
           "files": ["gen099.py", "data/phases-49356150638.log", "data/added-bindings-ab-49333619679.log", "data/maketerm-ab-49357551761.log", "data/maketerm-profile.json", "data/jit-49360897211.log", "data/digfix-49363493819.log", "data/water-49366386650.json",
                     "data/run-49386085840/slide-check.log", "data/run-49399583321/slide-check.log", "data/run-49399583321/ff-results.json", "data/run-49405988031/ab.log", "data/run-49444876780/ab.log", "data/run-49399409642/cold.log"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1)
print("wrote 099/index.html;", updated)
