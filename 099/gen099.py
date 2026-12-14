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

WATER = json.load(open(os.path.join(HERE, "data", "water-49366386650.json")))
def fig_water():
    W, L, R, T, rowh = 700, 250, 60, 40, 48
    ph = WATER["phases"]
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
        o.append(f'<text x="{L - 10}" y="{y + 20}" font-size="12" text-anchor="end" fill="var(--ink)">{E(p_["phase"])}</text>')
        for j, (k, col) in enumerate((("update_ms", "#4e79a7"), ("view_ms", "#f28e2b"))):
            lo, hi = p_[k]; yy = y + j * 18
            o.append(f'<rect x="{L}" y="{yy}" width="{sx(hi) - L:.1f}" height="14" rx="3" fill="{col}" fill-opacity="0.35"/>')
            o.append(f'<rect x="{L}" y="{yy}" width="{sx(lo) - L:.1f}" height="14" rx="3" fill="{col}"/>')
            o.append(f'<text x="{sx(hi) + 6:.1f}" y="{yy + 11}" font-size="11" fill="var(--ink)">{lo}–{hi} ms</text>')
            o.append(hover((L + sx(hi)) / 2, yy + 7, f'{p_["phase"]}: {"update" if j == 0 else "view"}', "per frame", f"{lo}–{hi} ms", "awake", p_["awake"], col))
    o.append("</svg>")
    return fig("".join(o), f"Gnome World’s slide in Chrome with its water off and on, per frame: the update (the rules, the water’s passes) and the view (drawing), each bar its phase’s range (solid to the low end, faint to the high end), from the slide check (CI run {WATER['run']}). Once the water settles it costs almost nothing; while any block is awake, the passes cover the whole strip around the gnome, about 1,000 tiles.")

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
<p class="subtitle">Matthew, 2026-12-14: Gnome World’s slide loads slowly enough that it got its own PR (#3202); where does its load time go, and what would shorten it?</p>
<p class="main-idea"><b>The main idea.</b> Loading Gnome World’s slide in Hazel’s test harness takes about 5.8 s before the game runs: 1.25 s to parse, 2.9 s to build the term (MakeTerm), 1.6 s for the statics, and 23 ms to evaluate. Gnome Dig’s takes 14 s, 9.6 of them evaluating. No single cost dominates MakeTerm or the statics; each is many passes over the whole program, and two plausible fixes changed nothing measurable. What would shorten the load, and every edit after it, is not redoing those passes over the whole program: dividing it into items, as Andrew’s per-item series does.</p>
<ul class="findings">
<li><b>Where it goes</b>: MakeTerm 2.9 s, the statics 1.6 s, parsing 1.25 s on Gnome World; on Gnome Dig, evaluation 9.6 s (<a href="#phases">2</a>).</li>
<li><b>MakeTerm</b> is half completion, half building the term, spread over many functions, none above 9% (<a href="#maketerm">3</a>).</li>
<li><b>Two fixes, no change</b>: <code>Ctx.added_bindings</code> (already fixed on this branch by #2469) and the completion’s appends, each measured old against new in one job (<a href="#fixes">4</a>).</li>
<li><b>Gnome Dig’s evaluation</b> built a level only to read its score: 9.6 s, 4× faster with hazel-jit’s mixed mode, and 9–30 ms with a one-line fix that skips it (<a href="#eval">5</a>).</li>
<li><b>Water</b>, switched on with the Q key, costs almost nothing settled and 3–7 ms an update while blocks are awake (<a href="#water">6</a>).</li>
<li><b>The remedy for the rest</b> is per-item work, as Andrew’s series (#2935–#2941) does (<a href="#items">7</a>).</li>
</ul>
<h2 id="outline">Outline</h2>
<ol class="outline" style="list-style: none; padding-left: 0">
<li>1. <a href="#setting">The setting</a></li>
<li>2. <a href="#phases">Where a load’s time goes</a></li>
<li>3. <a href="#maketerm">Inside MakeTerm</a></li>
<li>4. <a href="#fixes">Two fixes that changed nothing</a></li>
<li>5. <a href="#eval">Evaluation, and what hazel-jit changes</a></li>
<li>6. <a href="#water">Water, switched on with the Q key</a></li>
<li>7. <a href="#items">What would shorten it: per-item work</a></li>
<li>8. <a href="#next">What next</a></li>
<li>9. <a href="#method">How this was measured</a></li>
</ol>

<h2 id="setting">1. The setting</h2>
<p><b>Gnome World is a game written in Hazel, shown as a livelit slide; its program is 165 KB, about 38,500 nodes, and it got its own PR because loading it, like Gnome Dig before it, slowed the deck it was in.</b> The slide is Gnome World’s rules and drawing, generated from the game’s Hazel modules, with the slide’s own glue (#3202, on #3010’s livelit branch). That branch is based on modular editors (#2469) as of late October, so it already has #2469’s faster context (its stored sizes and name-keyed maps); every number here is with it, and dev’s own fix for the same cost (#3265) is not on this branch. Its program is 815 <code>let</code>s, 36 type definitions (mostly large labeled tuples), 3 modules and 2 livelits.</p>
<p><b>The phases are Hazel’s own code</b>, OCaml compiled to JavaScript by js_of_ocaml and run under node, as in the browser; evaluation is Hazel’s interpreter, unless section 5 says hazel-jit.</p>

<h2 id="phases">2. Where a load’s time goes</h2>
<p><b>On Gnome World, the load is about 5.8 s, half of it MakeTerm; on Gnome Dig, evaluation takes 9.6 s, twice everything else together.</b> The load here is the editor’s steps in a test, with no browser: parse the text into the editor’s structure, build the term, run the statics with elaboration, evaluate. A slide in the browser also lays out and draws the program and compiles and runs the livelit, which this does not time.</p>
{fig_phases()}
{tab_phases(nt())}
<p><b>The mega corpus shows the same order</b>, MakeTerm about twice the statics, and parsing close to the statics. Gnome Dig’s evaluation is the outlier; section 5 says why.</p>

<h2 id="maketerm">3. Inside MakeTerm</h2>
<p><b>MakeTerm is half the canonical completion, half building the term, and its time is spread over many functions, none above 9%.</b> The completion (<code>complete_segment_deep</code>) supplies the missing parts of unfinished forms so a program can be read as a term; on a complete program like Gnome World it finds nothing to add, but it still walks and regroups every segment. Building the term (<code>go_impl</code>) reads each tile’s shape and mold, records each term’s data by id, and collects each term’s surrounding whitespace and comments. Each is close to linear; there are simply many of them, each over the whole program.</p>
{fig_profile()}

<h2 id="fixes">4. Two fixes that changed nothing</h2>
<p><b>Two places looked quadratic, and fixing each changed the slides’ load by no more than its own run-to-run spread.</b> Each was measured with its old and new code alternated in one job on one runner, so the two arms share every condition.</p>
<ul>
<li><b><code>Ctx.added_bindings</code></b> took the length of the whole context at every <code>let</code>, which made dev’s statics quadratic on long chains of top-level definitions (report 098, #3265). On Gnome World’s branch it is already fixed, by #2469’s stored sizes, and its definitions are not one long chain: all three versions are within 0.9–1.2× of each other.</li>
<li><b>The completion’s appends</b>: its fold over a segment appended each piece to the end of the list, copying it every time. Built in reverse instead, MakeTerm is 0.89× to 1.17× its old time on the slides and mega-2k and -4k, inside the spread, with the same term; only on mega-1k is the gain outside the spread, about 9%.</li>
</ul>
{fig_fixes()}
{tab_fixes(nt())}

<h2 id="eval">5. Evaluation, and what hazel-jit changes</h2>
<p><b>Gnome Dig’s 9.6 s of evaluation is real work, not an error: its livelit’s <code>expand</code>, which evaluating the slide’s last line calls, builds a whole starting level only to read its score; hazel-jit’s mixed mode makes that about 4× faster, and not building the level at all would remove it.</b> Both slides end the same way, a livelit on its initial model, the game <code>Waiting</code>. Gnome World’s <code>expand</code>, given <code>Waiting</code>, returns constants, and its evaluation takes 23 ms. Gnome Dig’s calls <code>game_of(m)</code>, which for <code>Waiting</code> is <code>start(7.)</code>, the level for seed 7, built in the interpreter, then reads its score, gems, lives and level.</p>
{fig_jit()}
{tab_jit(nt())}
<p><b>hazel-jit helps where evaluation does real work, and costs more than it saves where it does not.</b> Its whole-program compiling refused all five programs. Its mixed mode compiled 120 of Gnome Dig’s functions in 1.3 s and ran the program in 0.54 s, 1.9 s against the interpreter’s 8 s; on Gnome World, compiling 146 functions took 0.6 s to save a few of its 20 ms; on the mega programs, 7 functions, about no change. A compiled program could be kept, as Gnome World’s parts are, so that a load pays only the run.</p>
<p><b>Not building the level removes the cost: with <code>expand</code> answering <code>Waiting</code> with the starting numbers (score 0, 10 gems, 3 lives, level 0), Gnome Dig’s evaluation takes 9–30 ms instead of 9.6 s, and the slide evaluates to the same record</b> (CI run 49363493819, on the measurement branch: a one-line change to <code>make_dig.py</code> and the two Dig slides it writes). Its load becomes about 4.1 s, like Gnome World’s. The view still calls <code>game_of</code>, so drawing the waiting slide may build the level once in the browser; this harness does not draw.</p>
<h2 id="water">6. Water, switched on with the Q key</h2>
<p><b>Gnome World’s water, the largest cost of the game’s first Hazel port, is in the slide, off when it starts and switched on by pressing Q: settled, it costs almost nothing; while any block is awake, it adds about 3–7 ms an update, because its passes cover the whole strip around the gnome.</b> The slide runs the game’s own pure water rules (<code>Water.hz</code>, its passes down and across) the way the page does, over the awake 8×8 blocks near the gnome, from the water the level’s plan starts with; digging wakes the blocks around the dug tile, and the gnome can swim. It is on #3202’s branch (commit 497ef352f0), off by default.</p>
{fig_water()}
<p><b>The next speed-up</b> is to hand the passes only the awake blocks’ tiles, not the whole strip: one awake block now costs as much as many. The in-place version of the rules (<code>WaterAct.hz</code>, about 4× the page’s JavaScript in the game) needs Hazel’s arrays and actions (#2873), which are not on the livelit branches. Simplified from the page: only blocks near the gnome are stepped; no rivers, rain or drying; the roots by the page’s fallback formula; not yet checked against the page tile for tile.</p>
<h2 id="items">7. What would shorten it: per-item work</h2>
<p><b>Since the time is spread over whole-program passes, the remedy is not to make each pass over the whole program on every load and edit: divide the program into items and do each item’s work apart.</b> An edit then redoes only its item’s parse, term, statics and evaluation request; a first load still does all of them once, but can show the program as items finish.</p>
{fig_items()}
<p><b>Andrew’s per-item series is that design</b>, six stacked PRs, all updated today: dividing a program into items and completing each apart (#2935), parse basics for it (#2940), normalizing, parsing, laying out and viewing per item (#2937), per-item statics (#2939), and sending the evaluation request in pieces (#2941). Per-item statics is also where report 098’s Adapton work would fit: a thunk per item, named by its id.</p>

<h2 id="next">8. What next</h2>
<ol>
<li>Put Gnome Dig’s <code>expand</code> fix on #3010’s branch (it is on the measurement branch only), after a slide check that it still plays; and see whether its view builds the level when the slide is first drawn.</li>
<li>Water: hand the passes only the awake blocks’ tiles; and decide whether to bring #2873’s arrays and actions to the livelit branches for the in-place rules.</li>
<li>Try Andrew’s per-item series on Gnome World’s program: measure its load and an edit with it, phase by phase, as here.</li>
<li>Time the browser’s part of a slide’s load, which this harness leaves out: layout and drawing, and the livelit’s compile and first run.</li>
<li>For dev, measure the remaining whole-program cost the statics profile names, recording a type and status for every node in a balanced map (39% of the statics after #3265).</li>
</ol>

<h2 id="method">9. How this was measured</h2>
<p>CI runs on hazelgrove/hazel’s branch <code>measure/3265-gnome-world</code>, which is Gnome World’s slide branch (#3202) with measurement-only toggles and a timing test (<code>test/Test_StaticsCorpusTiming.re</code>), in the JavaScript build under node on GitHub’s runner, timed with <code>performance.now()</code>: the phases (run {PH_RUN}, three rounds per program, each from its own parse); the <code>added_bindings</code> comparison (run {AB_RUN}) and the completion comparison (run {MT_RUN}), each five rounds after a warm-up with its arms alternated; a CPU profile of one Gnome World load (<code>node --cpu-prof</code>); evaluation with the interpreter and with hazel-jit (run {JIT_RUN}); and the water, in Chrome, by the slide check’s frame counters (run {WATER['run']}). The programs are the slides’ own <code>.hz</code> files and the corpus’s <code>hazel-programs/mega</code>.</p>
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
""" + BUBBLE_CSS + "\n"
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + MORE + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))
json.dump({"title": TITLE, "blurb": BLURB, "runs": {"phases": PH_RUN, "added_bindings": AB_RUN, "maketerm": MT_RUN},
           "files": ["gen099.py", "data/phases-49356150638.log", "data/added-bindings-ab-49333619679.log", "data/maketerm-ab-49357551761.log", "data/maketerm-profile.json"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1)
print("wrote 099/index.html;", updated)
