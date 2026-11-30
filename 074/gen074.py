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
    rows = [("1", "all JavaScript (waterPasses)", "js", "bar-js"), ("2", "plain JavaScript behind the per-block calls", "plain", "bar-plain"),
            ("3", "Water.hz by hand in JavaScript, behind the calls", "shaped", "bar-shaped"), ("4", "Water.hz compiled, behind the calls", "hazel", "bar-hazel")]
    scale = 330 / (hz * 1.2)
    o = [f'<svg viewBox="0 0 640 282" role="img" aria-label="The water, a step, four ways: medians with the fastest and slowest of {L["rounds"]} rounds">']
    X = 270
    for t in range(0, 8):
        x = X + t * scale
        if x > 630: break
        o.append(f'<line class="grid" x1="{x}" y1="26" x2="{x}" y2="222"/><text class="mut small" x="{x}" y="240" text-anchor="middle">{t} ms</text>')
    for i, (num, name, k, cls) in enumerate(rows):
        y = 36 + i * 48; m, lo, hi = L[k]["median"], L[k]["min"], L[k]["max"]
        o.append(f'<text class="grp" x="8" y="{y + 12}">{num}</text><text class="lbl small" x="24" y="{y + 4}">{E(name.split(", behind")[0].split(" behind")[0])}</text>')
        if "behind" in name: o.append(f'<text class="mut small" x="24" y="{y + 19}">behind the page’s per-block calls</text>')
        if k == "act": o.append(f'<text class="mut small" x="24" y="{y + 19}">one call a step, the page’s arrays</text>')
        o.append(f'<rect class="{cls}" x="{X}" y="{y - 4}" width="{max(m * scale, 1.5):.1f}" height="20"/>')
        o.append(f'<line class="whisk" x1="{X + lo * scale:.1f}" y1="{y + 6}" x2="{min(X + hi * scale, 628):.1f}" y2="{y + 6}"/>')
        lab = f"{m:.3f} ms" if k == "js" else f"{m:.2f} ms, {m / js:.1f}×"
        o.append(f'<text class="lbl small" x="{X + m * scale + 6:.1f}" y="{y - 8}">{lab}</text>')
    o.append(f'<text class="mut small" x="8" y="258">Bars: the median of {L["rounds"]} rounds of 20 steps from one state; lines: the fastest to the slowest round (cut at the edge).</text>')
    o.append('<text class="mut small" x="8" y="273">Every round of every way gave every tile’s water and every block’s waking as the passes of 0.0.149.</text>')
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
    o = ['<svg viewBox="0 0 640 214" role="img" aria-label="Compiled WaterAct with one cost after another taken out by hand, against the all-JavaScript loop">']
    X = 230
    for i, (name, v) in enumerate([["waterPasses (all JavaScript)", jsv]] + rows):
        y = 20 + i * 30
        o.append(f'<text class="lbl small" x="8" y="{y + 12}">{E(name)}</text><rect class="{"bar-js" if i == 0 else "bar-act"}" x="{X}" y="{y}" width="{v * scale:.1f}" height="16"/>')
        o.append(f'<text class="mut small" x="{X + v * scale + 6:.1f}" y="{y + 12}">{v:.3f} ms{"" if i == 0 else f", {v / jsv:.2f}×"}</text>')
    o.append('<text class="mut small" x="8" y="206">Node 22 on the laptop, a made-up world of 128 by 64 tiles, the median of 7 rounds of 200 steps; each to the bit.</text>')
    o.append('</svg>')
    return "".join(o)


# ======================================================================================================================
# ^report(73)'s illustrations of the water and of the proposal, drawn by its own code (073/gen073.py, copied here as it is: figures 1,
# 2, 3 and 9 there, made-up amounts; their CSS is 073's EXTRA, loaded above as EXTRA73)
# # Figure 1: a slice of ground, its tiles' water, and its blocks of 8 by 8 (made-up)
AIR, SOIL, CLAY, SAND, SST, LIME, GRAN = 0, 1, 2, 3, 4, 6, 7
MCLS = {AIR: "m-air", SOIL: "m-soil", CLAY: "m-clay", SAND: "m-sand", SST: "m-sst", GRAN: "m-gran"}
COLS, ROWS, S = 32, 16, 17
def slice_world():
    surf = [4 + (1 if 7 <= c <= 13 else 0) - (1 if c >= 28 else 0) for c in range(COLS)]
    mat = [[AIR] * COLS for _ in range(ROWS)]; wat = [[0.0] * COLS for _ in range(ROWS)]; open_ = [[False] * COLS for _ in range(ROWS)]
    for c in range(COLS):
        for r in range(ROWS):
            if r < surf[c]: mat[r][c] = AIR
            elif 20 <= c <= 25 and r <= 8: mat[r][c] = AIR; open_[r][c] = True; wat[r][c] = 1.0 if r >= 5 else 0.0
            elif r < surf[c] + 3: mat[r][c] = SOIL
            elif r < 10: mat[r][c] = SAND
            elif r < 13: mat[r][c] = SST
            elif r < 14: mat[r][c] = CLAY
            else: mat[r][c] = GRAN
    for c in range(2, 13): mat[9][c] = AIR; open_[9][c] = True; wat[9][c] = 0.0
    for r in range(surf[12], 9): mat[r][12] = AIR; open_[r][12] = True
    for c in range(2, 6): wat[9][c] = 0.35 if c < 5 else 0.18
    for c in range(0, 6): wat[surf[c]][c] = 0.72; wat[surf[c] + 1][c] = 0.5          # the rain, at the left
    for c in range(14, 32):                                                            # the river's water, seeping out
        for r in range(ROWS):
            if mat[r][c] in (SOIL, SAND, SST) and not open_[r][c]:
                d = min(abs(c - 20), abs(c - 25)) if not (20 <= c <= 25) else 0
                if d <= 4: wat[r][c] = max(wat[r][c], (0.95 if mat[r][c] != SST else 0.7) - 0.17 * d)
    return mat, wat, open_
AWAKE = {(0, 0), (0, 2), (1, 2)}
def fig_world():
    mat, wat, open_ = slice_world(); x0, y0 = 46, 22
    o = [f'<svg viewBox="0 0 640 380" role="img" aria-label="A slice of ground in tiles, its water, and its blocks of eight by eight tiles, three of them awake">']
    o.append('<text class="mut small" x="46" y="14">32 by 16 tiles of a world 896 by 208; each tile one share of water, 0 to 1, of its pores</text>')
    for r in range(ROWS):
        for c in range(COLS):
            x, y = x0 + c * S, y0 + r * S
            o.append(f'<rect class="{MCLS[mat[r][c]]}" x="{x}" y="{y}" width="{S}" height="{S}"/>')
            w = wat[r][c]
            if w > 0: o.append(f'<rect class="{"wo" if open_[r][c] else "wg"}" x="{x}" y="{y + S * (1 - w):.1f}" width="{S}" height="{S * w:.1f}"/>')
    for c in range(COLS + 1): o.append(f'<line class="{"blk" if c % 8 == 0 else "tl"}" x1="{x0 + c * S}" y1="{y0}" x2="{x0 + c * S}" y2="{y0 + ROWS * S}"/>')
    for r in range(ROWS + 1): o.append(f'<line class="{"blk" if r % 8 == 0 else "tl"}" x1="{x0}" y1="{y0 + r * S}" x2="{x0 + COLS * S}" y2="{y0 + r * S}"/>')
    for (br, bc) in sorted(AWAKE):
        x, y = x0 + bc * 8 * S, y0 + br * 8 * S
        o.append(f'<rect class="awake" x="{x + 2}" y="{y + 2}" width="{8 * S - 4}" height="{8 * S - 4}"/>')
        o.append(f'<text class="awt" x="{x + 6}" y="{y + 14}">awake</text>')
    o.append(f'<text class="mut small" x="{x0 - 6}" y="{y0 + 4 * S + 4}" text-anchor="end">sky</text>')
    o.append(f'<text class="mut small" x="{x0 + 7 * S}" y="{y0 + 9 * S + 12}" text-anchor="middle">a tunnel, dug</text>')
    o.append(f'<text class="mut small" x="{x0 + 22.5 * S}" y="{y0 + 3 * S - 4}" text-anchor="middle">a river</text>')
    o.append(f'<text class="mut small" x="{x0 + 3 * S}" y="{y0 + 3 * S - 4}" text-anchor="middle">rain</text>')
    # legend
    ly = y0 + ROWS * S + 22; items = [("m-soil", "soil"), ("m-sand", "sand and gravel"), ("m-sst", "sandstone"), ("m-clay", "clay"), ("m-gran", "granite"), ("m-air", "open (air)")]
    x = x0
    for cls, name in items:
        o.append(f'<rect class="{cls} sw" x="{x}" y="{ly}" width="12" height="12"/><text class="mut small" x="{x + 16}" y="{ly + 10}">{name}</text>'); x += 16 + 7.2 * len(name) + 14
    ly += 22
    o.append(f'<rect class="m-soil" x="{x0}" y="{ly}" width="12" height="12"/><rect class="wg" x="{x0}" y="{ly + 5}" width="12" height="7"/><text class="mut small" x="{x0 + 16}" y="{ly + 10}">water in the ground (its height: the share of the pores)</text>')
    o.append(f'<rect class="m-air" x="{x0 + 330}" y="{ly}" width="12" height="12"/><rect class="wo" x="{x0 + 330}" y="{ly + 3}" width="12" height="9"/><text class="mut small" x="{x0 + 346}" y="{ly + 10}">open water</text>')
    ly += 22
    o.append(f'<line class="blk" x1="{x0}" y1="{ly + 6}" x2="{x0 + 22}" y2="{ly + 6}"/><text class="mut small" x="{x0 + 28}" y="{ly + 10}">a block: 8 by 8 tiles</text>')
    o.append(f'<rect class="awake" x="{x0 + 190}" y="{ly}" width="22" height="12"/><text class="mut small" x="{x0 + 218}" y="{ly + 10}">awake: its water moved more than a thousandth of a tile in the last 1.5 s</text>')
    o.append('</svg>')
    return "".join(o)

# ======================================================================================================================
# Figure 2: down, a tile over the tile under it, with numbers worked through
def fig_down():
    o = ['<svg viewBox="0 0 640 300" role="img" aria-label="Down: a tile of soil over a tile of sand; the free water above what clings seeps into the room below">']
    X, TA, TB, T = 40, 28, 156, 120
    o.append(f'<rect class="m-soil lite" x="{X}" y="{TA}" width="{T}" height="{T}"/><rect class="m-sand lite" x="{X}" y="{TB}" width="{T}" height="{T}"/>')
    wa, cl, wb = 0.70, 0.30, 0.20
    o.append(f'<rect class="wg" x="{X}" y="{TA + T * (1 - wa)}" width="{T}" height="{T * wa}"/>')
    o.append(f'<rect class="wg" x="{X}" y="{TB + T * (1 - wb)}" width="{T}" height="{T * wb}"/>')
    yc = TA + T * (1 - cl)
    o.append(f'<line class="cling" x1="{X}" y1="{yc}" x2="{X + T}" y2="{yc}"/><text class="lbl small" x="{X + 6}" y="{yc + 14}">clings: 0.30</text>')
    o.append(f'<text class="grp" x="{X + 6}" y="{TA + 16}">A, soil</text><text class="grp" x="{X + 6}" y="{TB + 16}">B, sand</text>')
    o.append(f'<text class="lbl small" x="{X + 6}" y="{TA + T * (1 - wa) + 14}">water 0.70</text><text class="lbl small" x="{X + 6}" y="{TB + T - 8}">water 0.20</text>')
    # brackets: free in A, room in B
    bx = X + T + 8
    o.append(f'<path class="brk" d="M{bx} {TA + T * (1 - wa)} h6 V{yc} h-6"/><text class="lbl small" x="{bx + 10}" y="{(TA + T * (1 - wa) + yc) / 2 + 4}">free</text>')
    o.append(f'<path class="brk" d="M{bx} {TB} h6 V{TB + T * (1 - wb)} h-6"/><text class="lbl small" x="{bx + 10}" y="{TB + T * (1 - wb) / 2 + 4}">room</text>')
    o.append(f'<path class="arrow-w" d="M{X + T / 2} {yc - 10} C {X + T / 2 + 30} {TA + T + 4}, {X + T / 2 + 30} {TB + 10}, {X + T / 2} {TB + 30}"/>')
    o.append(f'<text class="wt" x="{X + T / 2 + 30}" y="{TA + T + 10}">q</text>')
    lines = [("free", "(water − clings) × pores of A", "(0.70 − 0.30) × 0.45 = 0.18"),
             ("room", "(1 − water of B) × pores of B", "(1 − 0.20) × 0.35 = 0.28"),
             ("k", "the slower ground’s flow, × (1 + 1.5 a root), at most 1", "lesser(0.010, 0.035) = 0.010"),
             ("q", "lesser(free × k, room)", "lesser(0.0018, 0.28) = 0.0018"),
             ("A", "water − q ÷ pores of A, as a 32-bit float", "0.70 − 0.0018 ÷ 0.45 = 0.696"),
             ("B", "water + q ÷ pores of B, as a 32-bit float", "0.20 + 0.0018 ÷ 0.35 = 0.205"),
             ("wake", "q more than a thousandth of a tile?", "yes: the blocks round A stay awake")]
    y = 40
    for k, a, b in lines:
        o.append(f'<text class="grp" x="250" y="{y}">{k}</text><text class="lbl" x="296" y="{y}">{E(a)}</text><text class="mut" x="296" y="{y + 16}">{E(b)}</text>'); y += 36
    o.append('</svg>')
    return "".join(o)

# ======================================================================================================================
# Figure 3: across, a row of a block in the pass's way
def fig_across():
    lv = [0.40, 0.92, 0.88, 0.55, 0.97, 0.30, 0.62, 0.60, 0.95, 0.20]
    kinds = ["m-soil", "m-soil", "m-soil", "m-soil", "m-soil", "m-sand", "m-sand", "m-sand", "m-sand", "m-air"]
    o = ['<svg viewBox="0 0 640 356" role="img" aria-label="Across: a row of a block, each giving tile giving to the next tile the way the pass goes, then to the one before">']
    X, Y, CW, H = 40, 70, 54, 120
    o.append(f'<text class="grp" x="{X}" y="22">this step the pass goes →</text><text class="mut" x="{X + 210}" y="22">(the next step ←: the way turns each step)</text>')
    o.append(f'<rect class="blkr" x="{X + CW - 3}" y="{Y - 22}" width="{8 * CW + 6}" height="{H + 30}"/><text class="mut small" x="{X + CW + 2}" y="{Y - 28}">the block’s 8 tiles in this row: they give</text>')
    for i, (w, k) in enumerate(zip(lv, kinds)):
        x = X + i * CW
        o.append(f'<rect class="{k} lite" x="{x + 2}" y="{Y}" width="{CW - 4}" height="{H}"/><rect class="{"wo" if k == "m-air" else "wg"}" x="{x + 2}" y="{Y + H * (1 - w):.1f}" width="{CW - 4}" height="{H * w:.1f}"/>')
        o.append(f'<text class="mut small" x="{x + CW / 2}" y="{Y + H + 16}" text-anchor="middle">{w:.2f}</text>')
    o.append(f'<text class="mut small" x="{X + 2}" y="{Y + H + 34}">takes only</text><text class="mut small" x="{X + 9 * CW + 2}" y="{Y + H + 34}">takes only</text>')
    o.append(f'<text class="mut small" x="{X + 9 * CW + 6}" y="{Y + 14}">open</text>')
    # held: tile 4
    hx = X + 4 * CW + CW / 2
    o.append(f'<path class="arrow-w" d="M{hx} {Y + H + 40} v26"/><text class="lbl small" x="{hx + 8}" y="{Y + H + 54}">held: the tile under it has room,</text><text class="lbl small" x="{hx + 8}" y="{Y + H + 68}">so its water goes down, not across</text>')
    # the giver: tile 6
    gx = X + 6 * CW + CW / 2
    o.append(f'<rect class="giver" x="{X + 6 * CW + 1}" y="{Y - 1}" width="{CW - 2}" height="{H + 2}"/>')
    o.append(f'<path class="arrow-g" d="M{gx + 4} {Y + H * (1 - 0.62) - 8} q {CW / 2} -34 {CW - 4} 0"/><text class="grp" x="{gx + CW / 2 - 4}" y="{Y + H * (1 - 0.62) - 34}">1</text>')
    o.append(f'<path class="arrow-g" d="M{gx - 4} {Y + H * (1 - 0.62) - 8} q {-CW / 2} -48 {-CW + 4} 6"/><text class="grp" x="{gx - CW / 2 - 4}" y="{Y + H * (1 - 0.62) - 46}">2</text>')
    for i, t in enumerate(["Tile 0.62’s turn: 1, to the next tile the way the pass goes (0.60: drier by more than",
                           "a hundredth), then 2, to the tile before it (0.30). Each gives half the difference × the lesser",
                           "pores × k (the slower flow ÷ 2, × 2 with roots, at most 1). Ground gives to an open tile only when",
                           "it is nearly full itself (0.9 or more); the last tile here is open, and takes only from the 0.95."]):
        o.append(f'<text class="lbl small" x="{X}" y="{Y + H + 96 + 16 * i}">{E(t)}</text>')
    o.append('</svg>')
    return "".join(o)


def strip(o, x, y, n, label, marks=(), below=False):
    o.append(f'<text class="mut small" x="{x}" y="{y + 36 if below else y - 6}">{E(label)}</text>')
    for i in range(n):
        cls = "cell nb" if i in marks else "cell"
        o.append(f'<rect class="{cls}" x="{x + i * 22}" y="{y}" width="20" height="20" rx="2"/>')
def fig_cells():
    o = ['<svg viewBox="0 0 640 446" role="img" aria-label="Today a row is handed over as objects and written back; with cells, an action reads and writes the page’s array in place">']
    o.append('<text class="grp" x="16" y="20">Today: a row handed over</text><text class="grp" x="336" y="20">With cells: an action on the page’s arrays</text>')
    strip(o, 16, 44, 12, "wat, the page’s Float32Array", marks=(3, 4, 5, 6))
    for i in range(4):
        o.append(f'<rect class="fb fpage" x="{16 + i * 70}" y="96" width="62" height="34" rx="4"/><text class="mut small" x="{47 + i * 70}" y="117" text-anchor="middle">8 fields</text>')
        o.append(f'<line class="arrow" x1="{16 + (3 + i) * 22 + 10}" y1="66" x2="{47 + i * 70}" y2="94"/>')
    o.append('<rect class="fb fcomp" x="16" y="150" width="272" height="34" rx="4"/><text class="lbl small" x="152" y="171" text-anchor="middle">Water.down: a new record for each tile</text>')
    o.append('<line class="arrow" x1="152" y1="132" x2="152" y2="148"/>')
    for i in range(4):
        o.append(f'<rect class="fb fcomp" x="{16 + i * 70}" y="204" width="62" height="34" rx="4"/><text class="mut small" x="{47 + i * 70}" y="225" text-anchor="middle">3 fields</text>')
    o.append('<line class="arrow" x1="152" y1="186" x2="152" y2="202"/>')
    strip(o, 16, 274, 12, "written back into wat, every tile", marks=(3, 4, 5, 6), below=True)
    for i in range(4): o.append(f'<line class="arrow" x1="{47 + i * 70}" y1="240" x2="{16 + (3 + i) * 22 + 10}" y2="272"/>')
    # right: in place
    strip(o, 336, 44, 12, "wat, the page’s Float32Array", marks=(4, 9))
    xa, xb = 336 + 4 * 22 + 10, 336 + 9 * 22 + 10
    o.append(f'<path class="arrow-w" d="M{xa} 104 V70"/><path class="arrow-w" d="M{xb} 104 V70"/>')
    o.append(f'<text class="wt" x="{xa + 6}" y="92">a</text><text class="wt" x="{xb + 6}" y="92">b</text>')
    o.append('<rect class="fb fcomp" x="336" y="106" width="288" height="92" rx="6"/>')
    code = ["let wa <- wat[a] in", "…", "wat[a] := wa -. q /. pa;", "wat[b] := wb +. q /. pb"]
    for i, t in enumerate(code): o.append(f'<text class="lbl small mono" x="348" y="{128 + i * 18}">{E(t)}</text>')
    o.append('<text class="lbl small" x="336" y="220">A cell is the array and an index, two JS values:</text><text class="lbl small" x="336" y="235">no object is made for it. The page calls once</text>')
    o.append('<text class="lbl small" x="336" y="250">a step, with its arrays; a dry tile costs a read</text><text class="lbl small" x="336" y="265">and a test, as in the page’s loop.</text>')
    rows = [("get(cell(wat, a))", "wat[a]"), ("set(cell(wat, a), v)", "wat[a] = v (rounded to 32 bits by the array)"),
            ("then(m, fun x -> e)", "const x = …m…; …e…"), ("each(i, j, fun c -> m)", "for (let c = i; c < j; c++) { …m… }"),
            ("a self tail call in an action", "a turn of a loop")]
    o.append('<text class="grp" x="16" y="336">What the jit would write for each, in an action</text>')
    for i, (a, b) in enumerate(rows):
        o.append(f'<text class="lbl small mono" x="16" y="{358 + i * 17}">{E(a)}</text><text class="mut small mono" x="250" y="{358 + i * 17}">{E(b)}</text>')
    o.append('</svg>')
    return "".join(o)


# ======================================================================================================================
# ^ticket(916): Gnome world's pieces, what each does and how often, each with its Hazel version and the all-JS app's version.
# After ^report(64)'s figure 5 (fig_state: the state in JavaScript, the Hazel functions it is passed to, how often; 0.0.103, six
# functions), drawn again for Gnome world as of hazeljs-examples trial/916-js-baseline: every piece the page can run in Hazel or
# in JavaScript, in the order a step runs them. Filled: Hazel's by default in the shipped page; outlined: JavaScript's by default
PIECES = [
    # (piece, what it does, Hazel, the all-JS app's, how often, Hazel by default, dot's period in s)
    ("making the world", "the land, rock, rivers, villages, trees, rooms", "World.plan, ground, village, furnish, limbs, styles, dig_steps", "none: Hazel’s in every way", "once a world, made or loaded", True, 7),
    ("the speed run’s plan", "which thing next, which tree part, which gem", "Plan.order, trees, nearest, chunk", "botItemOrder, the page’s sort", "at each new target", False, 5),
    ("the speed run’s way", "a path to the target through the tiles", "Path.way", "wayJS", "at each new target", False, 5),
    ("the gnome", "running, jumping, climbing, digging, swimming", "World.step", "plain.js’s step", "every step", True, 1.1),
    ("carpet, tail, jellyfish, Clover", "flying and riding (the speed run goes on foot)", "Fly, Tail, Jelly, Ride", "flyJS, tailJS, jellyJS, rideJS", "every step, when on", True, 1.1),
    ("picking up", "things and hearts within reach", "Pickup.step", "pickupJS", "every step", True, 1.1),
    ("boulders", "one over open air wobbles, then falls", "Boulder.step", "boulderJS", "every step, each loose one", True, 1.1),
    ("the water", "down, then across, in the awake blocks", "Water.down, across, or WaterAct, one action", "waterPasses", "every step; a call a block’s row", False, 1.1),
    ("rivers, rain, pumps", "rivers held level, the pumps, rain, drying", "Rivers.hold, pump, rain, dry, …", "waterTail", "every step; drying each 30th", False, 1.1),
    ("beavers", "fell trees, carry logs, raise their dams", "World.beaver, water_row", "plain.js’s beaver, water_row", "every 6th step (10 a second)", True, 2.2),
    ("the wind", "its strength and gusts", "Wind.step, or WindAct", "windJS", "every step", True, 1.1),
    ("villagers, squirrels, bugs, hawks", "strolls, and flight from the gnome", "Folk.walk, squirrel, bug, hawk", "villagerMove, squirrelsJS, bugsJS, hawkJS", "every step, near the view", False, 1.1),
    ("a villager’s greeting", "who is speaking, and the line", "World.greet", "greetJS (new here)", "stopping by one", True, 6),
    ("birds, frogs", "songbirds, ducks, swans, frogs on pads", "Bird.step, swim, Frog.step", "songJS, swimJS, frogJS", "every step, near the view", True, 1.1),
    ("rabbits", "hopping, fleeing", "Bunny.step", "bunnyJS", "every step, near the view", True, 1.1),
    ("roots, threads", "a tree’s roots, a mushroom’s threads", "World.roots, threads", "none: Hazel’s in every way", "drawing: as one nears the view", True, 7),
]
def wrap(s, n):
    """s in lines of at most n characters, broken after a comma"""
    if len(s) <= n: return [s]
    parts, lines, cur = s.split(", "), [], ""
    for i, q in enumerate(parts):
        nxt = (cur + ", " if cur else "") + q
        if cur and len(nxt) > n: lines.append(cur + ","); cur = q
        else: cur = nxt
    return lines + [cur]
def fig_pieces():
    W, top, rh = 1000, 66, 46; H = top + rh * len(PIECES) + 52
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Gnome world\'s pieces in the order a step runs them: what each does, its Hazel version, its version in the all-JavaScript app, and how often it runs">']
    o.append('<style>.pt{font:600 12.5px system-ui,sans-serif;fill:var(--ink)}.pn{font:11.5px system-ui,sans-serif;fill:var(--muted)}.pm{font:11px ui-monospace,SFMono-Regular,Menlo,monospace;fill:var(--ink)}.ph{font:700 13px system-ui,sans-serif;fill:var(--ink)}'
             '.phz{fill:var(--accent);fill-opacity:.12;stroke:var(--accent)}.phz.on{fill-opacity:.34}.pjs{fill:var(--accent2);fill-opacity:.10;stroke:var(--accent2)}</style>')
    o.append(f'<rect x="12" y="{top - 6}" width="186" height="{rh * len(PIECES) - 4}" rx="12" fill="var(--accent2)" fill-opacity="0.10" stroke="var(--accent2)"/>')
    o.append(f'<text class="ph" x="24" y="{top + 18}">The page (world/app.js)</text>')
    for i, t in enumerate(["holds all the state:", "the gnome, hearts, gems,", "rivers, dams, beavers,", "trees, villagers, animals,", "the weather, the speed run;", "and the tiles, 9 arrays", "of 896 × 208 (186,368):", "what is there, its water,", "behind it, on it, gems,", "stones, slopes, roots.", "", "Each step it runs the", "pieces in order, hands", "each what it needs, and", "writes its answer back;", "60 steps a second.", "", "And it draws the world."]):
        o.append(f'<text class="pn" x="24" y="{top + 44 + i * 19}">{E(t)}</text>')
    X1, X2, X3, X4 = 222, 482, 726, 990
    o.append(f'<text class="pn" x="{X1}" y="{top - 36}">the piece, and what it does</text><text class="pn" x="{X2}" y="{top - 36}">its Hazel (world/rules)</text><text class="pn" x="{X3}" y="{top - 36}">in the all-JavaScript app; how often</text>')
    o.append(f'<rect class="phz on" x="{X1}" y="{top - 26}" width="12" height="10" rx="2"/><text class="pn" x="{X1 + 16}" y="{top - 17}">Hazel’s in the shipped page</text>'
             f'<rect class="phz" x="{X1 + 190}" y="{top - 26}" width="12" height="10" rx="2"/><text class="pn" x="{X1 + 206}" y="{top - 17}">JavaScript’s unless its Hazel switch is on</text>')
    for i, (name, what, hz, js, when, dflt, dur) in enumerate(PIECES):
        y = top + i * rh
        o.append(f'<rect class="{"phz on" if dflt else "phz"}" x="{X1 - 8}" y="{y - 2}" width="{X3 - X1 - 4}" height="{rh - 6}" rx="8"/>')
        o.append(f'<rect class="pjs" x="{X3 - 8}" y="{y - 2}" width="{X4 - X3 + 8}" height="{rh - 6}" rx="8"/>')
        o.append(f'<text class="pt" x="{X1}" y="{y + 14}">{E(name)}</text><text class="pn" x="{X1}" y="{y + 30}">{E(what)}</text>')
        for k, ln in enumerate(wrap(hz, 34)): o.append(f'<text class="pm" x="{X2}" y="{y + 14 + 15 * k}">{E(ln)}</text>')
        o.append(f'<text class="pm" x="{X3}" y="{y + 14}">{E(js)}</text><text class="pn" x="{X3}" y="{y + 30}">{E(when)}</text>')
        d = f"M198,{top + rh * len(PIECES) / 2:.0f}C210,{top + rh * len(PIECES) / 2:.0f} 204,{y + rh / 2 - 3:.0f} {X1 - 8},{y + rh / 2 - 3:.0f}"
        o.append(f'<path d="{d}" fill="none" stroke="var(--muted)" stroke-width="1" opacity="0.6"/>')
        o.append(f'<circle r="3.5" fill="var(--warn)"><animateMotion dur="{dur}s" repeatCount="indefinite" path="{d}" keyPoints="0;1;0" keyTimes="0;0.5;1" calcMode="linear"/></circle>')
    o.append(f'<text class="pn" x="12" y="{H - 26}">Hazel keeps nothing between calls: each piece is handed what it needs and gives its answer back, which the page writes into its state;</text>')
    o.append(f'<text class="pn" x="12" y="{H - 10}">WaterAct and WindAct, as actions, read and write the page’s own arrays and record in place.</text>')
    o.append('</svg>')
    return "".join(o)

# ---- the three runs, a table
def t_runs():
    rows = []
    for r, hz_c in zip(RUNS, ["ed9eb5ba5a", "0e0c31b954", "0fa3abd9cd (merged)"]):
        L_ = r["ladder"]; j = L_["js"]["median"]
        rows.append(f'<tr><td class="l">{r["run"]}</td><td class="l">{hz_c}</td><td>{r["tour"]["steps"]:,}</td><td>{j:.3f}</td>'
                    f'<td>{L_["hazel"]["median"]:.2f} ({L_["hazel"]["median"] / j:.1f}×)</td>'
                    f'<td>{r["profileAct"]["totalMs"] / 160:.2f}</td><td>{sum(L_["differ"].values())}</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">run</th><th class="l">Hazel trial</th><th>tour steps</th><th>all JavaScript, ms</th>'
            '<th>Water.hz, ms</th><th>the action’s own rounds, profiled, ms</th><th>differ</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')
N["t_runs"] = t_runs()
N["merged_build_s"] = f'{RUNS[2]["act"]["ms"] / 1000:.1f}'


# ======================================================================================================================
# ^ticket(916): the all-JavaScript baseline and the ways against it. data/js-baseline.json: hazeljs-examples trial/916-js-baseline,
# node/world-baseline.mjs in the js-baseline job (its result.json, the steps' own times left in the run's artifact): the save
# check's tour, the world saved, then each way's page from that save, the speed run three times (A bare, B with the page's timing
# marks, C under the CPU profiler), every way's world compared with the all-JavaScript way's
JB = json.load(open(os.path.join(DATA, "js-baseline.json")))
W73 = json.load(open(os.path.join(ROOT, "073", "data", "water-profile.json")))
ORDER = ["S0", "S3", "S2", "S2t", "S4", "S5", "S1"]
NAME = {"S0": "all JavaScript", "S3": "Hazel, compiled ahead of time", "S2": "Hazel, compiled in the page", "S2t": "the same, trial library",
        "S4": "… the water as one action", "S5": "… and the wind as an action", "S1": "Hazel, interpreted"}
HOW = {"S0": "⚡ on and the five Hazel switches off: every piece’s JavaScript version",
       "S3": "every piece’s Hazel, from <code>world/rules-aot.json</code> (compiled ahead of time by the <code>hazeljs</code> library)",
       "S2": "every piece’s Hazel, compiled by hazel-jit as the page loads (<code>?noaot</code>; the <code>hazeljs</code> library, build.hazel.org)",
       "S2t": "as S2, with the library of Hazel’s <code>trial/915-cells</code> (<code>?libat=trial/915-cells</code>)",
       "S4": "as S2t, and the water’s two passes as one action on the page’s own arrays (<code>WaterAct.hz</code>, <code>?water=act</code>)",
       "S5": "as S4, and the wind as an action on the page’s own record (<code>WindAct.hz</code>, <code>Obj(T)</code>, <code>?wind=act</code>)",
       "S1": "every piece’s Hazel, interpreted (<code>?interpreted</code>: the <code>hazeljs</code> library’s <code>Hazel.runProgram</code>)"}
def P(k, kind): return (JB["modes"][k].get("passes") or {}).get(kind)
def e2e(k): return P(k, "A") or P(k, "C")
def tp_pass(k): return P(k, "B") or P(k, "C")
S0A = e2e("S0")
S1REF = JB.get("compared", {}).get("S1@S0")
def base_mean(k): return S1REF["stats"]["meanMs"] if k == "S1" and S1REF else S0A["stats"]["meanMs"]
def base_median(k): return S1REF["stats"]["medianMs"] if k == "S1" and S1REF else S0A["stats"]["medianMs"]
def xm(k): return e2e(k)["stats"]["meanMs"] / base_mean(k)
def same_world(k):
    if k == "S0": return "the baseline"
    c = JB.get("compared", {}).get(k)
    if not c: return "not compared"
    return "the same, every part" if not c["differ"] else "differs: " + ", ".join(c["differ"])
def XS(x): return ' <span class="x">' + fx(x) + '×</span>'
def fx(x): return f"{x:,.2f}" if x < 10 else f"{x:,.1f}" if x < 100 else f"{x:,.0f}"
# the parts of a step: the page's timing marks (⏱, TP) and the profile's parts, put together
COMPS = [("the gnome", ["the gnome"], ["the gnome"]), ("picking up", ["picking things up"], ["picking up"]),
         ("the water’s passes", ["water"], ["water"]), ("rivers, rain, pumps", ["rivers, rain, pumps"], ["rivers, rain, pumps"]),
         ("boulders", ["boulders"], ["boulders"]), ("beavers", ["beavers"], ["beavers"]), ("the wind", ["wind and smoke"], ["wind"]),
         ("villagers, squirrels", ["villagers", "squirrels"], ["villagers", "squirrels"]),
         ("birds, frogs, insects, hawks", ["birds, frogs, bugs"], ["birds, frogs, insects"]), ("rabbits", ["rabbits"], ["rabbits"]),
         ("the speed run’s plan and way", ["the speed run's way", "its path search"], ["the speed run's plan and way"]),
         ("the rest of a step", ["rainbows, the vortex", "trees, hearts, smoke", "pebbles", "music, sparks"], ["the rest of a step"])]
def tp_ms(k, keys):
    x = tp_pass(k); t = x.get("tp") or {}
    return sum(t.get(q, 0) for q in keys) / x["steps"]
def prof(k):
    x = P(k, "C"); return x and x.get("buckets"), x and x["steps"]
def prof_split(k, keys=None):
    b, n = prof(k)
    if not b: return None
    parts = b["parts"] if keys is None else {q: b["parts"].get(q, {"page": 0, "rules": 0}) for q in keys}
    page = sum(v["page"] for v in parts.values()) / n; rules = sum(v["rules"] for v in parts.values()) / n
    return {"page": page, "rules": rules, "gc": b["collectorMs"] / n, "steps": n}
# (the profiles bucketed again here, drivers/bucket_profiles.py: data/js-baseline-buckets.json; else the job's own)
BK = json.load(open(os.path.join(DATA, "js-baseline-buckets.json"))) if os.path.exists(os.path.join(DATA, "js-baseline-buckets.json")) else {}
def buckets(k):
    if k in BK: return BK[k]
    x = P(k, "C"); return x and x.get("buckets")
def split(k, comps=None):
    b = buckets(k); x = P(k, "C")
    if not b or not x: return None
    n = x["steps"]; parts = b["parts"] if comps is None else {q: b["parts"].get(q, {"page": 0, "rules": 0}) for q in comps}
    return {"page": sum(v["page"] for v in parts.values()) / n, "rules": sum(v["rules"] for v in parts.values()) / n, "gc": b["collectorMs"] / n, "n": n}
WAYS_D = [k for k in ["S0", "S3", "S2", "S2t", "S4", "S5", "S4s", "S1"] if k in JB["modes"] and JB["modes"][k].get("passes") and e2e(k) and e2e(k).get("stats")]
NAME["S4s"] = "S4, trial/915-cells-speed’s library"
HOW["S4s"] = "as S4, on the library of Hazel’s <code>trial/915-cells-speed</code>, whose action mode does an <code>Int</code> sum of two numbers inline, checks a read by its value and a write by reading the place, and counts no step in a short <code>each</code>"
def lib_of(k):
    i = JB["modes"][k]["info"]
    if i.get("aot"): return f'<code>rules-aot.json</code> ({i["aot"]["build"][:10]}, the <code>hazeljs</code> branch)'
    if not i.get("lib"): return "—"
    br = re.sub(r"^https://build\.hazel\.org/|/hazel-lib\.js$", "", i["lib"])
    return f'<code>{E(br)}</code> ({(i.get("build") or "")[:10]})'
def t_ways():
    rows = "".join(f'<tr><td class="l"><b>{k}</b></td><td class="l">{NAME[k]}</td><td class="l">{HOW[k]}</td><td class="l">{lib_of(k) if k != "S0" else "the rules’ bodies in JavaScript; the world made by <code>rules-aot.json</code>"}</td></tr>' for k in WAYS_D)
    return ('<div class="wrap"><table><thead><tr><th>way</th><th>name</th><th>what runs the pieces</th><th>Hazel’s library (build)</th></tr></thead><tbody>' + rows + '</tbody></table></div>')
def t_e2e():
    rows = []
    for k in WAYS_D:
        x = e2e(k); s = x["stats"]; base = base_mean(k)
        b2 = P(k, "B"); w = (f'{b2["stats"]["meanMs"]:.3f}', "1×" if k == "S0" else fx(b2["stats"]["meanMs"] / P("S0", "B")["stats"]["meanMs"]) + "×") if b2 else ("—", "—")
        rows.append(f'<tr><td class="l"><b>{k}</b> {NAME[k]}</td><td>{x["steps"]:,}</td><td>{s["totalMs"] / 1000:,.2f}</td><td>{s["meanMs"]:.3f}</td><td>{s["medianMs"]:.1f}</td><td>{s["p90"]:.1f}</td>'
                    f'<td><b>{"1" if k == "S0" else fx(s["meanMs"] / base)}×</b></td><td>{w[0]}</td><td>{w[1]}</td><td class="l">{E(same_world(k))}</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">way</th><th>steps</th><th>all, s</th><th>ms a step</th><th>median</th><th>90th %ile</th><th>× all JS</th><th>again, ms a step</th><th>again, ×</th><th class="l">the world after them</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')
def fig_e2e():
    ks = [k for k in WAYS_D if k != "S1"]; mx = max(e2e(k)["stats"]["meanMs"] for k in ks); X, Wb = 240, 280; sc = Wb / mx
    o = [f'<svg viewBox="0 0 640 {40 + 34 * len(ks) + 30}" role="img" aria-label="The speed run from one saved world, ms a step, each way, and its ratio to the all-JavaScript app">']
    for t in [0, 0.5, 1, 1.5, 2, 2.5, 3]:
        if t > mx * 1.05: break
        o.append(f'<line class="grid" x1="{X + t * sc:.1f}" y1="24" x2="{X + t * sc:.1f}" y2="{30 + 34 * len(ks)}"/><text class="mut small" x="{X + t * sc:.1f}" y="{46 + 34 * len(ks)}" text-anchor="middle">{t:g} ms</text>')
    for i, k in enumerate(ks):
        y = 30 + i * 34; v = e2e(k)["stats"]["meanMs"]
        o.append(f'<text class="grp" x="8" y="{y + 14}">{k}</text><text class="lbl small" x="44" y="{y + 14}">{E(NAME[k])}</text>')
        o.append(f'<rect class="{"bar-js" if k == "S0" else "bar-act" if k in ("S4", "S5", "S4s") else "bar-hazel"}" x="{X}" y="{y}" width="{max(v * sc, 1.5):.1f}" height="20"/>')
        o.append(f'<text class="lbl small" x="{X + v * sc + 6:.1f}" y="{y + 14}">{v:.3f} ms' + ("" if k == "S0" else f', {v / base_mean(k):.1f}×') + '</text>')
    o.append('</svg>'); return "".join(o)
def t_rem():
    rows = []; r0 = split("S0")["rules"]
    for k in WAYS_D:
        sp = split(k)
        if not sp: continue
        rows.append(f'<tr><td class="l"><b>{k}</b> {NAME[k]}</td><td>{sp["page"] + sp["rules"] + sp["gc"]:.3f}</td><td>{sp["page"]:.3f}</td><td>{sp["rules"]:.3f}</td><td>{sp["gc"]:.3f}</td>'
                    f'<td><b>{"1" if k == "S0" else fx(sp["rules"] / r0)}×</b></td><td>{"1" if k == "S0" else fx((sp["rules"] + sp["gc"]) / (r0 + split("S0")["gc"]))}×</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">way</th><th>profiled, ms a step</th><th>the page’s own</th><th>the rules’ bodies</th><th>the collector</th><th>rules × all JS’s rules</th><th>rules and collector ×</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')
def fig_rem():
    ks = [k for k in WAYS_D if split(k) and k != "S1"]; sps = {k: split(k) for k in ks}; r0 = sps["S0"]["rules"]
    mx = max(v["page"] + v["rules"] + v["gc"] for v in sps.values()); X, Wb = 240, 250; sc = Wb / mx
    o = [f'<svg viewBox="0 0 640 {60 + 34 * len(ks) + 30}" role="img" aria-label="Each way\'s step, profiled: the page\'s own work, the rules\' bodies, and the collector; the rules\' remainder as a ratio to the all-JavaScript app\'s rules">']
    for i, (cls, name) in enumerate([("bar-page", "the page’s own work"), ("bar-rules", "the rules’ bodies"), ("bar-gc", "the collector")]):
        o.append(f'<rect class="{cls}" x="{X + i * 130}" y="8" width="12" height="12"/><text class="mut small" x="{X + 16 + i * 130}" y="18">{name}</text>')
    for i, k in enumerate(ks):
        y = 34 + i * 34; v = sps[k]; x = X
        o.append(f'<text class="grp" x="8" y="{y + 14}">{k}</text><text class="lbl small" x="44" y="{y + 14}">{E(NAME[k])}</text>')
        for cls, w in (("bar-page", v["page"]), ("bar-rules", v["rules"]), ("bar-gc", v["gc"])):
            o.append(f'<rect class="{cls}" x="{x:.1f}" y="{y}" width="{max(w * sc, 0.6):.1f}" height="20"/>'); x += w * sc
        o.append(f'<text class="lbl small" x="{x + 6:.1f}" y="{y + 14}">rules {v["rules"]:.3f} ms' + ("" if k == "S0" else f', {v["rules"] / r0:.1f}×') + '</text>')
    o.append(f'<text class="mut small" x="8" y="{60 + 34 * len(ks) + 6}">ms a step in the profiled pass (Chrome’s sampling profiler, a sample each {JB["profileUs"]} µs);</text>')
    o.append(f'<text class="mut small" x="8" y="{60 + 34 * len(ks) + 21}">the ratio: the rules’ bodies over the all-JavaScript app’s.</text>')
    o.append('</svg>'); return "".join(o)
def comp_rows():
    out = []
    for name, tpk, pk in COMPS:
        r = {"name": name, "tp": {k: tp_ms(k, tpk) for k in WAYS_D if tp_pass(k) and tp_pass(k).get("tp")}, "split": {k: split(k, pk) for k in WAYS_D}}
        out.append(r)
    return out
def t_comp():
    CR = comp_rows(); ks = [k for k in WAYS_D if k != "S1"]
    head = "".join(f'<th>{k}</th>' for k in ks)
    rows = []
    for r in CR:
        z = r["tp"].get("S0", 0)
        cells = "".join('<td>' + f'{r["tp"][k] * 1000:,.1f}' + ("" if k == "S0" or not z else XS(r["tp"][k] / z)) + '</td>' for k in ks if k in r["tp"])
        rows.append(f'<tr><td class="l">{E(r["name"])}</td>{cells}</tr>')
    tot = {k: sum(r["tp"].get(k, 0) for r in CR) for k in ks}
    cells = "".join('<td><b>' + f'{tot[k] * 1000:,.1f}' + '</b>' + ("" if k == "S0" else XS(tot[k] / tot["S0"])) + '</td>' for k in ks)
    rows.append(f'<tr><td class="l"><b>a step</b></td>{cells}</tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">the part of a step (µs a step, × all JS’s)</th>' + head + '</tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>')
def t_comp_rules():
    CR = comp_rows(); ks = [k for k in WAYS_D if k != "S1" and split(k)]
    head = "".join(f'<th>{k}</th>' for k in ks)
    rows = []
    for r in CR:
        z = r["split"]["S0"]["rules"] if r["split"].get("S0") else 0
        def cell(k):
            s = r["split"].get(k)
            if not s: return "<td>—</td>"
            return '<td>' + f'{s["rules"] * 1000:,.1f}<span class="pg"> + {s["page"] * 1000:,.1f}</span>' + ("" if k == "S0" or z < 0.0005 else XS(s["rules"] / z)) + '</td>'
        rows.append(f'<tr><td class="l">{E(r["name"])}</td>{"".join(cell(k) for k in ks)}</tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">the part (µs a step: the rules’ bodies + the page’s own; × all JS’s rules)</th>' + head + '</tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>')
# ---- the numbers the text uses
def mean(k): return e2e(k)["stats"]["meanMs"]
def X(k): return mean(k) / base_mean(k)
CMP = JB.get("compared", {})
diff_ways = [k for k in WAYS_D if k != "S0" and CMP.get(k) and CMP[k]["differ"]]
same_ways = [k for k in WAYS_D if k != "S0" and CMP.get(k) and not CMP[k]["differ"]]
SP = {k: split(k) for k in WAYS_D}
R0 = SP["S0"]["rules"]
CR = comp_rows()
def comp(name): return next(r for r in CR if r["name"] == name)
cw = comp("the water’s passes")["tp"]
others = [r for r in CR if r["name"] not in ("the water’s passes", "the rest of a step")]
ratios = [r["tp"]["S2"] / r["tp"]["S0"] for r in others if r["tp"].get("S0", 0) >= 0.0005 and r["tp"].get("S2")]
RUN1 = {}
_log1 = os.path.join(DATA, "js-baseline-46429051630-log.txt")
if os.path.exists(_log1):
    for ln in open(_log1, encoding="utf-8"):
        m = re.match(r"(S\w+) pass A: (\d+) steps .*? mean ([\d.]+),", ln)
        if m: RUN1[m.group(1)] = float(m.group(3))
over = [P(k, "C")["stats"]["meanMs"] / P(k, "B")["stats"]["meanMs"] - 1 for k in WAYS_D if k != "S1" and P(k, "C") and P(k, "B")]
# the speed helper's measurement (^ticket(915), parts/jit-code.html: hazeljs-examples trial/915-cells-speed, the water as one action
# in WorldTest.waterSameWith rounds of its own, against the all-JavaScript app's water step in a second page with the same state):
# before, Hazel trial/915-cells 67bfa2e669 (run 46430971068); after, trial/915-cells-speed 1b6ff6fef0 (four runs)
SPEED = {"before_x": 3.05, "before_act": 0.565, "before_js": 0.185, "before_run": "46430971068",
         "x": 1.87, "act": 0.325, "js": 0.175, "run": "46434342021", "runs": "46432599900, 46433116238, 46433836753 and 46434342021", "xs": "1.86 to 1.89",
         "nochecks": "1.45 to 1.51", "jsw": "1.25 to 1.26", "int_ms": 0.045, "int_x": 1.60}
N.update({
  "e2e_steps": f'{e2e("S0")["steps"]:,}', "e2e_s0_ms": f'{mean("S0"):.3f}',
  "e2e_warm_s0": f'{P("S0", "B")["stats"]["meanMs"]:.3f}', "e2e_warm_x_s2": fx(P("S2", "B")["stats"]["meanMs"] / P("S0", "B")["stats"]["meanMs"]), "e2e_warm_x_s4": fx(P("S4", "B")["stats"]["meanMs"] / P("S0", "B")["stats"]["meanMs"]),
  "e2e_s2_ms": f'{mean("S2"):.2f}', "e2e_x_s2": fx(X("S2")), "e2e_x_s3": fx(X("S3")) if "S3" in WAYS_D else "—",
  "e2e_s4_ms": f'{mean("S4"):.2f}', "e2e_x_s4": fx(X("S4")),
  "e2e_s4s_sentence": (f', and on Hazel’s <code>trial/915-cells-speed</code>, whose action mode is faster, {mean("S4s"):.2f} ms, {fx(X("S4s"))} times' if "S4s" in WAYS_D else ""),
  "e2e_world_sentence": ("Every way leaves the world the same as the all-JavaScript app’s after the same steps, every part of it." if not diff_ways and same_ways else
                         "After the same steps, " + "; ".join(f'{k}’s world differs from the all-JavaScript app’s in {", ".join(CMP[k]["differ"])}' for k in diff_ways) + "."),
  "e2e_s1_outline": "",
  "r_s0": f'{R0:.3f}', "r_s2": f'{SP["S2"]["rules"]:.3f}', "r_s4": f'{SP["S4"]["rules"]:.3f}',
  "rem_x_s2": fx(SP["S2"]["rules"] / R0), "rem_x_s4": fx(SP["S4"]["rules"] / R0),
  "rem_s4s_sentence": (f', {SP["S4s"]["rules"]:.3f} ms on <code>trial/915-cells-speed</code> ({fx(SP["S4s"]["rules"] / R0)} times)' if SP.get("S4s") else ""),
  "p_s0": f'{SP["S0"]["page"]:.3f}', "p_s2": f'{SP["S2"]["page"]:.3f}', "p_s4": f'{SP["S4"]["page"]:.3f}',
  "prof_us": str(JB["profileUs"]), "prof_over": f"by {100 * min(over):.0f}% to {100 * max(over):.0f}% here, pass C against pass B" if over else "",
  "c_water_s0": f'{cw["S0"] * 1000:.0f}', "c_step_s0": f'{sum(r["tp"]["S0"] for r in CR) * 1000:.0f}',
  "c_water_x_s2": fx(cw["S2"] / cw["S0"]), "c_water_x_s4": fx(cw["S4"] / cw["S0"]),
  "c_min_x": fx(min(ratios)), "c_max_x": fx(max(ratios)),
  "c_rest_s0": f'{sum(r["tp"]["S0"] for r in CR if r["name"] != "the water’s passes") * 1000:.0f}',
  "c_rest_s2": f'{sum(r["tp"]["S2"] for r in CR if r["name"] != "the water’s passes") * 1000:.0f}',
  "t_ways": t_ways(), "t_e2e": t_e2e(), "t_rem": t_rem(), "t_comp": t_comp(), "t_comp_rules": t_comp_rules(),
  "commit_short": JB.get("commit", "")[:7], "jb_run": str(JB.get("run", "")), "jb_run1": "46429051630", "machine": E(JB.get("machine", "")),
  "build_s2": (JB["modes"]["S2"]["info"].get("build") or "")[:10], "build_s4": (JB["modes"]["S4"]["info"].get("build") or "")[:10],
  "build_s4s_caption": (f'; S4s, Hazel’s <code>trial/915-cells-speed</code> ({(JB["modes"]["S4s"]["info"].get("build") or "")[:10]})' if "S4s" in WAYS_D else ""),
  "tour_steps2": f'{JB["tour"]["steps"]:,}', "save_kb": str(JB.get("saveKB", "")),
  "greet_same": f'{JB["greet"]["same"]:,}', "greet_n": f'{JB["greet"]["n"]:,}',
  "r1_s0": f'{RUN1.get("S0", 0):.3f}', **{f"r1_x_{k.lower()}": (fx(RUN1[k] / RUN1["S0"]) if k in RUN1 and "S0" in RUN1 else "—") for k in ("S2", "S3", "S4", "S5")},
  "w73_js": f'{W73["ladder"]["js"]["median"]:.3f}', "w73_hz": f'{W73["ladder"]["hazel"]["median"]:.2f}', "w73_x": fx(W73["ladder"]["hazel"]["median"] / W73["ladder"]["js"]["median"]),
  "speed_x": fx(SPEED["x"]), "speed_act": f'{SPEED["act"]:.3f}', "speed_js": f'{SPEED["js"]:.3f}', "speed_nochecks": SPEED["nochecks"], "speed_run": SPEED["run"], "speed_runs": SPEED["runs"], "speed_xs": SPEED["xs"],
  "before_x": fx(SPEED["before_x"]), "before_act": f'{SPEED["before_act"]:.3f}', "before_js": f'{SPEED["before_js"]:.3f}', "before_run": SPEED["before_run"], "speed_jsw": SPEED["jsw"],
})
N["jit_outline"] = (f'the water as one action takes {N["before_x"]} times the all-JavaScript app’s water step on Hazel’s <code>trial/915-cells</code> and {N["speed_x"]} times on <code>trial/915-cells-speed</code>, whose action mode writes <code>Int</code> sums inline; '
                    f'with every check taken out by hand, {N["speed_nochecks"]} times remains, about half of it where the arrays come from (the all-JavaScript loop, handed its arrays in a record each step as the action is, takes {N["speed_jsw"]} times its own time) and half the shape of the code the jit writes; the two side by side, line by line.')
N["in_short"] = (f'Measured against Gnome world all in JavaScript (section 1), the speed run from one saved world takes {N["e2e_x_s2"]} times as long with every piece in Hazel compiled by hazel-jit, '
                 f'and {N["e2e_x_s4"]} times with the water written as one action on the page’s own arrays{(" (" + fx(X("S4s")) + " times on the faster action mode of <code>trial/915-cells-speed</code>)") if "S4s" in WAYS_D else ""} (section 3). '
                 f'Portioning the page’s own work out of each way’s run, the rules’ bodies take {N["rem_x_s2"]} and {N["rem_x_s4"]} times the all-JavaScript app’s rules (section 4). '
                 f'The water is most of every way’s step. As one action, in rounds of its own, it takes {N["before_x"]} times the all-JavaScript app’s water step on <code>trial/915-cells</code> and {N["speed_x"]} times on <code>trial/915-cells-speed</code> ({N["speed_xs"]} in four runs), every tile to the bit. '
                 f'<b>Even with every check taken out by hand, {N["speed_nochecks"]} times remains: about half of it is where the arrays come from (the all-JavaScript app’s own loop, handed its arrays and sizes in a record each step as the action is, takes {N["speed_jsw"]} times its own time), and the other half is the shape of the code the jit writes (the pass’s values held in a closure, <code>wake_near</code>’s calls, the rest); the largest cost the jit could still take out is <code>Int</code>’s tests ({SPEED["int_ms"]:.3f} ms a step; {SPEED["int_x"]:.2f} times without them), which needs knowing that the operands are small</b> (section 5). '
                 f'The rest of the report follows the prototype of cells and actions on Hazel’s <code>trial/915-cells</code>: what is built, how it compiles, and what it says of the proposal.')
# (the interpreted way, a run of its own: data/js-baseline-s1.json, js-baseline.yml dispatched with modes S1)
_s1 = os.path.join(DATA, "js-baseline-s1.json")
if os.path.exists(_s1):
    J1 = json.load(open(_s1)); x1 = (J1["modes"].get("S1") or {}).get("passes", {}).get("C"); c1 = J1.get("compared", {}); r1 = c1.get("S1@S0")
    if x1 and x1.get("stats") and x1["steps"] and r1:
        s0n = J1["modes"]["S0"]["passes"]["A"]["stats"]["meanMs"]
        N["e2e_s1_outline"] = f'; interpreted, {x1["stats"]["meanMs"] / 1000:,.0f} s a step, about {round(x1["stats"]["meanMs"] / r1["stats"]["meanMs"], -3):,.0f} times the all-JavaScript app’s on the same few steps'
        N["s1_item"] = (f'<li><b>Interpreted (S1)</b>, a run of its own ({J1.get("run", "")}: its own tour, {J1["tour"]["steps"]:,} steps, and save; the speed run’s plan and way the page’s, since ^report(72) timed <code>Plan.order</code> alone, interpreted, at 110 minutes; three minutes of steps at most): '
                        f'{x1["steps"]} steps in {x1["stats"]["totalMs"] / 1000:,.0f} s, {x1["stats"]["meanMs"] / 1000:,.0f} s a step. The all-JavaScript app took {r1["stats"]["meanMs"]:.1f} ms a step over the same {r1["steps"]} steps from the same save (the run’s first steps, which plan its first target; over 10,000 it averages {s0n:.3f} ms): about {round(x1["stats"]["meanMs"] / r1["stats"]["meanMs"], -3):,.0f} times as long on the same steps; '
                        f'its world after them {"the same as the all-JavaScript app’s, every part" if not c1.get("S1", {}).get("differ") else ("the same as the all-JavaScript app’s but for <code>rootSets</code>, the count of root and thread drawings the page keeps, which an interpreted page does not make (it draws roots only with compiled rules; the roots’ tiles, which the water reads, are the same)" if c1["S1"]["differ"] == ["rootSets"] else "differs from the all-JavaScript app’s in " + ", ".join(c1["S1"]["differ"]))}. '
                        f'At that pace the {N["e2e_steps"]} steps of the other ways would take about {x1["stats"]["meanMs"] * 10000 / 3.6e6:,.0f} hours.</li>')
    else:
        N["s1_item"] = f'<li><b>Interpreted (S1)</b>: a run of its own ({J1.get("run", "")}) did not get through its steps: {E(str((J1["modes"].get("S1") or {}).get("failed") or "no steps"))[:200]}.</li>'
else:
    N["s1_item"] = ('<li><b>Interpreted (S1)</b>: not in this run. In the first run the interpreted page built its rules and made the world, then in about half an hour did not get through loading the save and the speed run’s first steps, '
                    'with the speed run’s plan in Hazel too (^report(72) timed <code>Plan.order</code> alone, interpreted, at 110 minutes). The job’s interpreted way now keeps the plan and the way the page’s and stops after 60 steps; it is run only when asked.</li>')
_frag = os.path.join(HERE, "parts", "jit-code.html")
# (the fragment as written, given its section's number and its figure's, here, as it is included)
N["part_jit_code"] = (open(_frag, encoding="utf-8").read().replace('<h2 id="jit-code">', '<h2 id="jit-code">5. ', 1).replace('<figcaption>', '<figcaption>Figure 8. ', 1)
                      if os.path.exists(_frag) else '<!-- parts/jit-code.html: the section on the code the jit writes, not written yet -->')

FIG = {"fig_mode": fig_mode(), "fig_ladder": fig_ladder(), "fig_act_profile": fig_act_profile(), "fig_hand": fig_hand(),
       "fig_pieces": fig_pieces(), "fig_world": fig_world(), "fig_down": fig_down(), "fig_across": fig_across(), "fig_cells": fig_cells(),
       "fig_e2e": fig_e2e(), "fig_rem": fig_rem()}
FIG.update(N)
body = open(os.path.join(HERE, "body.html"), encoding="utf-8").read()
for k, v in FIG.items(): body = body.replace("{{" + k + "}}", str(v))
body = body.replace("{{updated}}", updated)
left = re.findall(r"\{\{(\w+)\}\}", body); assert not left, left
TITLE = "Cells and Actions in Hazel, Prototyped"
DESC = (f"Report 73’s proposal, built on a trial branch of Hazel: arrays that cross as themselves, cells and actions as builtins, "
        f"the interpreter running an action in order and hazel-jit compiling one to loops on the page’s arrays. Gnome world’s water, "
        f"written as one action, gives every tile the same water as the all-JavaScript app, to the bit, in {N['before_x']} times its water step, and {N['speed_x']} times on a faster action mode "
        f"(Water.hz, called a block’s row at a time: {N['x_hz']} times in the same rounds), and makes no objects. Against Gnome world all in JavaScript, the speed run from one save takes {N['e2e_x_s2']} times as long with every piece in Hazel, "
        f"{N['e2e_x_s4']} times with the water as an action; with every check out, the action is still {N['speed_nochecks']} times the JavaScript, half for where its arrays come from and half for the shape of the code the jit writes. Since: typed Cell(T) and Act(T), a page’s arrays in interpreted code, and the syntax (let x <- m in, a[i] := v), each merged, and writes undone when an action stops at a hole, writable record fields, and run with a scope the statics check, with its three leaks.")
EXTRA = EXTRA73 + """
  svg .hl.fpage { fill: var(--fpage); } svg .hl.fcross { fill: var(--fcross); } svg .hl.fcomp { fill: var(--fcomp); }
  svg .bar-act { fill: var(--awake); } svg .pcomp2 { fill: var(--fcomp); opacity: 0.6; }
  svg .bar-page { fill: var(--fpage); } svg .bar-rules { fill: var(--fcomp); } svg .bar-gc { fill: var(--fgc); }
  table.nums td .x { color: var(--muted); font-size: 0.88em; white-space: nowrap; } table.nums td .pg { color: var(--muted); font-size: 0.85em; }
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
    sc = 230 / mean("S2"); out = []
    for i, (k, cls, lab) in enumerate([("S0", "a", "all JavaScript"), ("S2", "d", "every piece Hazel, compiled"), ("S4", "e", "the water as one action")]):
        y = 66 + i * 38; v = mean(k)
        out.append(f'<text class="m" x="16" y="{y - 4}">{lab}</text><rect class="{cls}" x="16" y="{y}" width="{max(v * sc, 2):.1f}" height="13"/><text class="k" x="{22 + max(v * sc, 2):.1f}" y="{y + 11}">{v / mean("S0"):.1f}×</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200">\n<style>{style}\n</style>\n'
            '<text class="h" x="16" y="26">Cells and actions in Hazel</text>\n<text class="m" x="16" y="42">Gnome world’s speed run, a step, against all JavaScript</text>\n'
            + "".join(out) + '\n<text class="m" x="16" y="186">the same world, every part; the action makes no objects</text>\n</svg>\n')
os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
for name, mode in [("thumb-light.svg", "light"), ("thumb-dark.svg", "dark"), ("thumb.svg", "auto")]: open(os.path.join(HERE, "img", name), "w").write(thumb(mode))
META = {"hazel-trial": "hazelgrove/hazel trial/915-cells, from the hazeljs branch (75f06dc1a8): 0179ea01f0 (arrays, cells and actions as builtins; action mode), ed9eb5ba5a (peek and size inline); deployed to build.hazel.org/trial/915-cells",
        "examples-trial": "hazeljs-examples trial/915-cells 282097e: node/WaterAct.hz, Gnome world's waterSameWith test hook, cells-profile.yml",
        "node-hand": "hand-variants.cjs in ~/.cache/hazel-cells: not a build of the page",
        "examples-baseline": f"hazeljs-examples trial/916-js-baseline {JB.get('commit', '')[:7]} (from trial/915-cells 9ad2c15): Gnome world all in JavaScript (⚡ now covers the villagers and the greeting), the water and the wind as actions (?water=act, ?wind=act), node/world-baseline.mjs and js-baseline.yml",
        "hazel-speed": "hazelgrove/hazel trial/915-cells-speed 1b6ff6fef0 (the speed helper's, ^ticket(915)): action mode with Int sums of two numbers inline, reads tested by their value, writes by reading the place, a short each counting no step; deployed to build.hazel.org/trial/915-cells-speed",
        "js-baseline": "each way's page, the save loaded, the speed run's steps: pass A bare (ms a step: the mean), pass B with the page's timing marks (each part of a step, ms), pass C under Chrome's sampling profiler (the page's own work, the rules' bodies, the collector, by part); the profiles bucketed again by drivers/bucket_profiles.py (waterTail counted as the rivers' twin)"}
json.dump({"title": TITLE, "blurb": DESC, "builds": META, "runs": {"cells-profile": "cells-profile.yml run " + str(P1["run"]), "js-baseline": f"js-baseline.yml run {JB.get('run', '')}, and the first, cancelled in the interpreted way, 46429051630 (its log)",
           "speed": "the speed helper's cells profile runs 46430971068 (trial/915-cells), 46432599900, 46433116238, 46433836753, 46434342021 (trial/915-cells-speed): parts/jit-code.html"},
           "files": ["data/cells-profile-1.json", "data/node-hand.json", "data/js-baseline.json", "data/js-baseline-s1.json", "data/js-baseline-buckets.json", "data/js-baseline-46429051630-log.txt", "drivers/bucket_profiles.py", "parts/jit-code.html", "gen074.py"]}, open(os.path.join(DATA, "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 074/index.html;", updated)
for k in sorted(N): print(f"  {k}: {N[k]}")
