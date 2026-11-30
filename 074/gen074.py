#!/usr/bin/env python3
"""^report(74): Cells and Actions in Hazel, Prototyped. ^ticket(915) (Matthew, 2026-11-29).

Writes 074/index.html, 074/data/meta.json and 074/img/thumb*.svg from body.html and:
  data/cells-profile-1.json  hazeljs-examples trial/915-cells (282097e), node/water-profile.mjs on a GitHub runner with Gnome
                             world on Hazel's trial/915-cells library (ed9eb5ba5a), run 46319423344: the water's passes five ways
                             (rung 5: node/WaterAct.hz, the passes as one action), the census, the calls alone, both paths' profiles
  data/node-hand.json        compiled WaterAct with each cost taken out by hand, in Node on the laptop, a made-up world (not a
                             build of the page; written by hand from hand-variants.cjs's output)
The illustrations are drawn here; the measured figures plot the run."""
import html, json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); DATA = os.path.join(HERE, "data")
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
g73 = open(os.path.join(ROOT, "073", "gen073.py"), encoding="utf-8").read(); i = g73.index('EXTRA = """'); EXTRA73 = g73[i + 11: g73.index('"""', i + 12)]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
P1 = json.load(open(os.path.join(DATA, "cells-profile-1.json")))
HAND = json.load(open(os.path.join(DATA, "node-hand.json")))
RUNS = [json.load(open(os.path.join(DATA, f"cells-profile-{i}.json"))) for i in (1, 2, 3)]
L, CEN, PA = P1["ladder"], P1["census"]["perStep"], P1["profileAct"]
def f(x, d=2): return f"{x:,.{d}f}"
def n0(x): return f"{x:,.0f}"
js, plain, shaped, hz, act = (L[k]["median"] for k in ("js", "plain", "shaped", "hazel", "act"))
STEPS = 160
pa_self = PA["self"]
def grp(pred): return sum(v for k, v in pa_self.items() if pred(k)) / STEPS
PA_ALL = PA["totalMs"] / STEPS
PA_INT = grp(lambda k: k.startswith("runtime · i"))
PA_RUN = grp(lambda k: k == "runtime · run")
PA_LOOPS = grp(lambda k: k.startswith("eval 17888 · (anonymous) @2:12303") or k.startswith("eval 17888 · (anonymous) @2:5810"))
PA_ACROSS = pa_self.get("eval 17888 · (anonymous) @2:12303", 0) / STEPS
PA_DOWN = pa_self.get("eval 17888 · (anonymous) @2:5810", 0) / STEPS
N = {
  "js": f(js, 3), "plain": f(plain), "shaped": f(shaped), "hz": f(hz), "act": f(act),
  "x_plain": f(plain / js, 1), "x_shaped": f(shaped / js, 1), "x_hz": f(hz / js, 1), "x_act": f(act / js, 1), "hz_act": f(hz / act, 1),
  "frame_act": f"{100 * act / 16.7:.1f}", "frame_hz": f"{100 * hz / 16.7:.0f}", "frame_js": f"{100 * js / 16.7:.1f}",
  "act_min": f(L["act"]["min"]), "act_max": f(L["act"]["max"]), "rounds": str(L["rounds"]),
  "tour_steps": n0(P1["tour"]["steps"]), "run": str(P1["run"]), "act_build_ms": str(P1["act"]["ms"]),
  "pa_all": f(PA_ALL), "pa_loops": f(PA_LOOPS), "pa_down": f(PA_DOWN), "pa_across": f(PA_ACROSS), "pa_int": f(PA_INT), "pa_run": f(PA_RUN),
  "p_loops": f"{100 * PA_LOOPS / PA_ALL:.0f}", "p_int": f"{100 * PA_INT / PA_ALL:.0f}", "pa_gc": f(PA["collectorMs"] / STEPS),
  "hz_gc": f(P1["profile"]["buckets"]["collector"] / STEPS),
  "down_tiles": n0(CEN["downTiles"]), "across_cells": n0(CEN["acrossCells"]), "calls": n0(CEN["downCalls"] + CEN["acrossCalls"]),
  "h_js": f(HAND["js"], 3), "h0": f(HAND["rows"][0][1] / HAND["js"], 1), "h1": f(HAND["rows"][1][1] / HAND["js"], 1),
  "h2": f(HAND["rows"][2][1] / HAND["js"], 1), "h3": f(HAND["rows"][3][1] / HAND["js"], 2), "h4": f(HAND["rows"][4][1] / HAND["js"], 1),
}

# ---- Figure 1: what action mode makes of an action (an illustration, from the compiled WaterAct)
def fig_mode():
    o = ['<svg viewBox="0 0 640 404" role="img" aria-label="An action in Hazel, and the statements action mode compiles it to">']
    o.append('<text class="grp" x="16" y="20">An action, in WaterAct.hz</text><text class="grp" x="336" y="20">What action mode writes for it</text>')
    left = [("each(c0, c_end, fun c ->", "fcomp", 0), ("let a = base + c in", "fpage", 1), ("bind(get(cell(wat, a)), fun wa ->", "fcross", 1),
            ("if wa <=. 0.0005 then pure(())", "fpage", 2), ("else …", "fpage", 2), ("bind(set(cell(wat, a), wa -. q /. pa),", "fcross", 3),
            ("     fun _ -> …)", "fcross", 3), ("…)", "fcomp", 0)]
    right = [("for (c = c0, n = c_end; c < n; c++) {", "fcomp", 0), ("  STEP;", "fcomp", 0), ("  a = $R.iadd(base, c);", "fpage", 1),
             ("  wa = (a >>> 0 < wat.length ? wat[a]", "fcross", 1), ("                  : $R.oob());", "fcross", 1), ("  if (wa <= 0.0005) { … }", "fpage", 2),
             ("  else { …", "fpage", 2), ("    wat[a] = wa - q / pa; …", "fcross", 3), ("  }", "fpage", 2), ("}", "fcomp", 0)]
    for k, (t, cls, d) in enumerate(left):
        o.append(f'<rect class="hl {cls}" x="{16 + 12 * d}" y="{34 + 22 * k}" width="4" height="16"/><text class="lbl small mono" x="{26 + 12 * d}" y="{46 + 22 * k}">{E(t)}</text>')
    for k, (t, cls, d) in enumerate(right):
        ind = len(t) - len(t.lstrip(" "))
        o.append(f'<rect class="hl {cls}" x="336" y="{34 + 22 * k}" width="4" height="16"/><text class="lbl small mono" x="{346 + 6.6 * ind:.1f}" y="{46 + 22 * k}">{E(t.lstrip(" "))}</text>')
    rows = [("fcomp", "each(i, j, fun c -> m): a for loop, a step counted each turn"),
            ("fcross", "get and set of cell(a, i): an indexed read and write, the index checked"),
            ("fpage", "let and if: a variable and an if, as they are in plain JavaScript"),
            ("fcross", "bind(m, fun x -> k): m’s answer in a variable, then k’s statements")]
    for k, (cls, t) in enumerate(rows):
        o.append(f'<rect class="hl {cls}" x="16" y="{264 + 20 * k}" width="14" height="14"/><text class="lbl small" x="38" y="{275 + 20 * k}">{E(t)}</text>')
    o.append('<text class="mut small" x="16" y="362">No object is made for a cell or an action written out: the loop works on the page’s own arrays.</text>')
    o.append('<text class="mut small" x="16" y="378">An action used as a value (passed, kept, run later) is a function of nothing; run, it is called.</text>')
    o.append('<text class="mut small" x="16" y="394">Names shortened from the compiled code (Hazel trial/915-cells, ed9eb5ba5a).</text>')
    o.append('</svg>')
    return "".join(o)

# ---- Figure 2: the five ways (measured)
def fig_ladder():
    rows = [("1", "the page’s JavaScript (waterPasses)", "js", "bar-js"), ("2", "plain JavaScript behind the per-block calls", "plain", "bar-plain"),
            ("3", "Water.hz by hand in JavaScript, behind the calls", "shaped", "bar-shaped"), ("4", "Water.hz compiled, behind the calls", "hazel", "bar-hazel"),
            ("5", "WaterAct.hz, one action a step, compiled", "act", "bar-act")]
    scale = 330 / (hz * 1.2)
    o = [f'<svg viewBox="0 0 640 330" role="img" aria-label="The water, a step, five ways: medians with the fastest and slowest of {L["rounds"]} rounds">']
    X = 270
    for t in range(0, 8):
        x = X + t * scale
        if x > 630: break
        o.append(f'<line class="grid" x1="{x}" y1="26" x2="{x}" y2="270"/><text class="mut small" x="{x}" y="288" text-anchor="middle">{t} ms</text>')
    for i, (num, name, k, cls) in enumerate(rows):
        y = 36 + i * 48; m, lo, hi = L[k]["median"], L[k]["min"], L[k]["max"]
        o.append(f'<text class="grp" x="8" y="{y + 12}">{num}</text><text class="lbl small" x="24" y="{y + 4}">{E(name.split(", behind")[0].split(" behind")[0])}</text>')
        if "behind" in name: o.append(f'<text class="mut small" x="24" y="{y + 19}">behind the page’s per-block calls</text>')
        if k == "act": o.append(f'<text class="mut small" x="24" y="{y + 19}">one call a step, the page’s arrays</text>')
        o.append(f'<rect class="{cls}" x="{X}" y="{y - 4}" width="{max(m * scale, 1.5):.1f}" height="20"/>')
        o.append(f'<line class="whisk" x1="{X + lo * scale:.1f}" y1="{y + 6}" x2="{min(X + hi * scale, 628):.1f}" y2="{y + 6}"/>')
        lab = f"{m:.3f} ms" if k == "js" else f"{m:.2f} ms, {m / js:.1f}×"
        o.append(f'<text class="lbl small" x="{X + m * scale + 6:.1f}" y="{y - 8}">{lab}</text>')
    o.append(f'<text class="mut small" x="8" y="306">Bars: the median of {L["rounds"]} rounds of 20 steps from one state; lines: the fastest to the slowest round (cut at the edge).</text>')
    o.append('<text class="mut small" x="8" y="321">Every round of every way gave every tile’s water and every block’s waking as the passes of 0.0.149.</text>')
    o.append('</svg>')
    return "".join(o)

# ---- Figure 3: where the action's time goes (measured)
def fig_act_profile():
    parts = [("pcomp", "the pass down’s loops", PA_DOWN), ("pcomp2", "the pass across’s loops", PA_ACROSS), ("prt", "the exact-integer helpers", PA_INT), ("pcross", "wake_near’s actions", PA_RUN)]
    rest = PA_ALL - sum(v for _, _, v in parts)
    parts.append(("pgc", "the rest", rest))
    sc = 560 / PA_ALL
    o = ['<svg viewBox="0 0 640 132" role="img" aria-label="The action’s time a step, by place, from a CPU profile">']
    o.append(f'<text class="grp" x="16" y="18">A step of WaterAct: {PA_ALL:.2f} ms in its functions; the collector: {PA["collectorMs"] / STEPS:.2f} ms</text>')
    x = 16
    for cls, name, v in parts:
        o.append(f'<rect class="{cls}" x="{x:.1f}" y="30" width="{max(v * sc - 1.5, 1):.1f}" height="24"/>'); x += v * sc
    for i, (cls, name, v) in enumerate(parts):
        lx, ly = 16 + (i % 3) * 210, 76 + (i // 3) * 20
        o.append(f'<rect class="{cls}" x="{lx}" y="{ly - 10}" width="12" height="12"/><text class="lbl small" x="{lx + 18}" y="{ly}">{E(name)}: {v:.2f} ms</text>')
    o.append('</svg>')
    return "".join(o)

# ---- Figure 4: what is left in the gap, by hand (Node, a made-up world; not a build of the page)
def fig_hand():
    rows = HAND["rows"]; jsv = HAND["js"]; scale = 300 / rows[0][1]
    o = ['<svg viewBox="0 0 640 214" role="img" aria-label="Compiled WaterAct with one cost after another taken out by hand, against the page’s loop">']
    X = 230
    for i, (name, v) in enumerate([["the page’s loop", jsv]] + rows):
        y = 20 + i * 30
        o.append(f'<text class="lbl small" x="8" y="{y + 12}">{E(name)}</text><rect class="{"bar-js" if i == 0 else "bar-act"}" x="{X}" y="{y}" width="{v * scale:.1f}" height="16"/>')
        o.append(f'<text class="mut small" x="{X + v * scale + 6:.1f}" y="{y + 12}">{v:.3f} ms{"" if i == 0 else f", {v / jsv:.2f}×"}</text>')
    o.append('<text class="mut small" x="8" y="206">Node 22 on the laptop, a made-up world of 128 by 64 tiles, the median of 7 rounds of 200 steps; each to the bit.</text>')
    o.append('</svg>')
    return "".join(o)

# ---- the three runs, a table
def t_runs():
    rows = []
    for r, hz_c in zip(RUNS, ["ed9eb5ba5a", "0e0c31b954", "0fa3abd9cd (merged)"]):
        L_ = r["ladder"]; j = L_["js"]["median"]
        rows.append(f'<tr><td class="l">{r["run"]}</td><td class="l">{hz_c}</td><td>{r["tour"]["steps"]:,}</td><td>{j:.3f}</td>'
                    f'<td>{L_["hazel"]["median"]:.2f} ({L_["hazel"]["median"] / j:.1f}×)</td><td>{L_["act"]["median"]:.2f} ({L_["act"]["median"] / j:.1f}×)</td>'
                    f'<td>{L_["act"]["min"]:.2f}</td><td>{r["profileAct"]["totalMs"] / 160:.2f}</td><td>{sum(L_["differ"].values())}</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">run</th><th class="l">Hazel trial</th><th>tour steps</th><th>the page, ms</th>'
            '<th>Water.hz, ms</th><th>the action, ms</th><th>its fastest round</th><th>its own rounds (profile)</th><th>differ</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')
N["t_runs"] = t_runs()
N["merged_build_s"] = f'{RUNS[2]["act"]["ms"] / 1000:.1f}'

FIG = {"fig_mode": fig_mode(), "fig_ladder": fig_ladder(), "fig_act_profile": fig_act_profile(), "fig_hand": fig_hand()}
FIG.update(N)
body = open(os.path.join(HERE, "body.html"), encoding="utf-8").read()
for k, v in FIG.items(): body = body.replace("{{" + k + "}}", str(v))
body = body.replace("{{updated}}", updated)
left = re.findall(r"\{\{(\w+)\}\}", body); assert not left, left
TITLE = "Cells and Actions in Hazel, Prototyped"
DESC = (f"Report 73’s proposal, built on a trial branch of Hazel: arrays that cross as themselves, cells and actions as builtins, "
        f"the interpreter running an action in order and hazel-jit compiling one to loops on the page’s arrays. Gnome world’s water, "
        f"written as one action, gives every tile the same water as the page, to the bit, in {N['x_act']} times the page’s time "
        f"(Water.hz compiled: {N['x_hz']} times), and makes no objects. Since: typed Cell(T) and Act(T), a page’s arrays in interpreted code, and the syntax (let x <- m in, a[i] := v), each merged, and writes undone when an action stops at a hole, writable record fields, and run with a scope the statics check, with its three leaks.")
EXTRA = EXTRA73 + """
  svg .hl.fpage { fill: var(--fpage); } svg .hl.fcross { fill: var(--fcross); } svg .hl.fcomp { fill: var(--fcomp); }
  svg .bar-act { fill: var(--awake); } svg .pcomp2 { fill: var(--fcomp); opacity: 0.6; }
"""
MARK = '<svg width="0" height="0" style="position:absolute"><defs><marker id="ahw" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="ahwp" d="M0 0 L10 5 L0 10 z"/></marker></defs></svg>'
body = body.replace("<main>", "<main>" + MARK, 1)
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(DESC)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body)

def thumb(mode):
    base = ".h{fill:#1f2328;font:700 15px system-ui,sans-serif}.m{fill:#5b6470;font:10px system-ui,sans-serif}.k{fill:#1f2328;font:700 11px system-ui,sans-serif}.a{fill:#2e9e5b}.d{fill:#6d28d9}.e{fill:#eb6834}"
    dark = ".h{fill:#e8e6e3}.m{fill:#a2a9b3}.k{fill:#e8e6e3}.a{fill:#4ade80}.d{fill:#c4b5fd}.e{fill:#fb923c}"
    style = base + ("\n" + dark if mode == "dark" else "\n@media (prefers-color-scheme: dark) {" + dark + "}" if mode == "auto" else "")
    sc = 230 / hz; out = []
    for i, (k, cls, lab) in enumerate([("js", "a", "the page’s JavaScript"), ("hazel", "d", "Water.hz, per-block calls"), ("act", "e", "WaterAct, one action")]):
        y = 66 + i * 38; v = L[k]["median"]
        out.append(f'<text class="m" x="16" y="{y - 4}">{lab}</text><rect class="{cls}" x="16" y="{y}" width="{max(v * sc, 2):.1f}" height="13"/><text class="k" x="{22 + max(v * sc, 2):.1f}" y="{y + 11}">{v / js:.1f}×</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200">\n<style>{style}\n</style>\n'
            '<text class="h" x="16" y="26">Cells and actions in Hazel</text>\n<text class="m" x="16" y="42">Gnome world’s water, a step, against the page’s loop</text>\n'
            + "".join(out) + '\n<text class="m" x="16" y="186">to the bit; the action makes no objects</text>\n</svg>\n')
os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
for name, mode in [("thumb-light.svg", "light"), ("thumb-dark.svg", "dark"), ("thumb.svg", "auto")]: open(os.path.join(HERE, "img", name), "w").write(thumb(mode))
META = {"hazel-trial": "hazelgrove/hazel trial/915-cells, from the hazeljs branch (75f06dc1a8): 0179ea01f0 (arrays, cells and actions as builtins; action mode), ed9eb5ba5a (peek and size inline); deployed to build.hazel.org/trial/915-cells",
        "examples-trial": "hazeljs-examples trial/915-cells 282097e: node/WaterAct.hz, Gnome world's waterSameWith test hook, cells-profile.yml",
        "node-hand": "hand-variants.cjs in ~/.cache/hazel-cells: not a build of the page"}
json.dump({"title": TITLE, "blurb": DESC, "builds": META, "runs": {"cells-profile": "cells-profile.yml run " + str(P1["run"])},
           "files": ["data/cells-profile-1.json", "data/node-hand.json", "gen074.py"]}, open(os.path.join(DATA, "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 074/index.html;", updated)
for k in sorted(N): print(f"  {k}: {N[k]}")
