#!/usr/bin/env python3
"""^report(73): The Water, a Step. ^ticket(914) (Matthew, 2026-11-29).

Writes 073/index.html, 073/data/meta.json and 073/img/thumb*.svg from body.html and:
  data/water-profile.json   hazeljs-examples trial/914-water-profile (c275a0a), node/water-profile.mjs on a GitHub runner, run
                            46313894938: Gnome world 0.0.163 after the save check's tour; the water's passes four ways (the
                            ladder), what the Hazel path hands over (the census), the calls alone, and a CPU profile of the path
The illustrations (figures 1 to 5) are drawn here from made-up amounts; figures 6 to 8 plot the run."""
import html, json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); DATA = os.path.join(HERE, "data")
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
W = json.load(open(os.path.join(DATA, "water-profile.json")))
L, CEN, DIR, PR = W["ladder"], W["census"]["perStep"], W["direct"], W["profile"]
STEPS = PR["steps"]

def f(x, d=2): return f"{x:,.{d}f}"
def n0(x): return f"{x:,.0f}"

# ---- the numbers the text uses
js, plain, shaped, hz = (L[k]["median"] for k in ("js", "plain", "shaped", "hazel"))
gap = hz - js
N = {
  "js": f(js, 3), "plain": f(plain, 2), "shaped": f(shaped, 2), "hz": f(hz, 2),
  "x_plain": f(plain / js, 1), "x_shaped": f(shaped / js, 1), "x_hz": f(hz / js, 1),
  "d_iface": f(plain - js, 2), "d_shape": f(shaped - plain, 2), "d_comp": f(hz - shaped, 2), "gap": f(gap, 2),
  "p_iface": f"{100 * (plain - js) / gap:.0f}", "p_shape": f"{100 * (shaped - plain) / gap:.0f}", "p_comp": f"{100 * (hz - shaped) / gap:.0f}",
  "frame_hz": f"{100 * hz / 16.7:.0f}", "frame_js": f"{100 * js / 16.7:.1f}",
  "down_calls": n0(CEN["downCalls"]), "across_calls": n0(CEN["acrossCalls"]), "calls": n0(CEN["downCalls"] + CEN["acrossCalls"]),
  "down_tiles": n0(CEN["downTiles"]), "down_dry": n0(CEN["downDry"]), "down_work": n0(CEN["downWork"]), "down_moved": n0(CEN["downMoved"]),
  "across_cells": n0(CEN["acrossCells"]), "across_givers": n0(CEN["acrossGivers"]), "across_moved": n0(CEN["acrossMoved"]),
  "p_dry": f"{100 * CEN['downDry'] / CEN['downTiles']:.0f}", "p_work": f"{100 * CEN['downWork'] / CEN['downTiles']:.0f}",
  "p_givers": f"{100 * CEN['acrossGivers'] / CEN['acrossCells']:.0f}",
  "awake": n0(CEN["downCalls"] / 8), "blocks": n0(112 * 26), "p_awake": f"{100 * CEN['downCalls'] / 8 / (112 * 26):.0f}",
  "tour_steps": n0(W["tour"]["steps"]), "run": "46313894938",
  "dir_hz": f(DIR["hazel"]["msStep"], 2), "dir_shaped": f(DIR["shaped"]["msStep"], 2), "dir_plain": f(DIR["plain"]["msStep"], 2),
  "call_down_hz": f(DIR["hazel"]["perDownCallUs"], 2), "call_down_plain": f(DIR["plain"]["perDownCallUs"], 2), "call_down_shaped": f(DIR["shaped"]["perDownCallUs"], 2),
  "call_across_hz": f(DIR["hazel"]["perAcrossCallUs"], 2), "call_across_plain": f(DIR["plain"]["perAcrossCallUs"], 2), "call_across_shaped": f(DIR["shaped"]["perAcrossCallUs"], 2),
  "rounds": str(L["rounds"]),
}
# objects made a step by the Hazel path, counted from the compiled code (figure 5) and the census: down, the page's object
# and the compiled "still" for each tile, an answer where a tile passes every test, and about 4 a call (the page's array, the
# segment in, the map's array and its segment); across, for each cell the page's object, map's record, a segment step (tls)
# and backward's record and cell, 13 for each giving tile and 1 (its cell) for each other, and about 6 a call
OBJ = (2 * CEN["downTiles"] + CEN["downWork"] + 4 * CEN["downCalls"]
       + 5 * CEN["acrossCells"] + 13 * CEN["acrossGivers"] + (CEN["acrossCells"] - CEN["acrossGivers"]) + 6 * CEN["acrossCalls"])
N["objects"] = f"{round(OBJ, -4):,.0f}"
# the profile, a step: places of the Hazel path
HP = PR["hazelPath"]
def grp(prefix): return sum(v for k, v in HP.items() if k.startswith(prefix)) / STEPS
P_PAGE, P_COMP, P_CROSS, P_RT = grp("page"), grp("compiled"), grp("crossing"), grp("runtime")
P_GC = PR["buckets"]["collector"] / STEPS
P_ALL = PR["buckets"]["hazel path"] / STEPS
N.update({"pr_all": f(P_ALL, 2), "pr_page": f(P_PAGE, 2), "pr_comp": f(P_COMP, 2), "pr_cross": f(P_CROSS, 2), "pr_rt": f(P_RT, 2), "pr_gc": f(P_GC, 2),
          "pr_mo": f(HP["crossing · $mo"] / STEPS, 2), "pr_mi": f(HP["crossing · $mi"] / STEPS, 2), "pr_tls": f(HP["runtime · tls"] / STEPS, 2),
          "pr_walk": f(HP["compiled · walk"] / STEPS, 2), "pr_check": f(HP["crossing · (anonymous)"] / STEPS, 2),
          "pr_memo": f((HP["crossing · $mo"] + HP["crossing · $mi"]) / STEPS, 2),
          "pp_page": f"{100 * P_PAGE / P_ALL:.0f}", "pp_comp": f"{100 * P_COMP / P_ALL:.0f}", "pp_cross": f"{100 * P_CROSS / P_ALL:.0f}", "pp_rt": f"{100 * P_RT / P_ALL:.0f}"})

# ======================================================================================================================
# Figure 1: a slice of ground, its tiles' water, and its blocks of 8 by 8 (made-up)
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

# ======================================================================================================================
# Figure 4: one row of one awake block, two ways
def box(o, x, y, w, h, cls, title, lines):
    o.append(f'<rect class="fb {cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/><text class="grp" x="{x + 10}" y="{y + 18}">{E(title)}</text>')
    for i, t in enumerate(lines): o.append(f'<text class="lbl small" x="{x + 10}" y="{y + 35 + 15 * i}">{E(t)}</text>')
def fig_paths():
    o = ['<svg viewBox="0 0 640 540" role="img" aria-label="One row of one awake block, down: in the page’s JavaScript, and through Water.hz">']
    o.append('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="ahd" d="M0 0 L10 5 L0 10 z"/></marker></defs>')
    o.append('<text class="grp" x="16" y="20">The page’s JavaScript</text><text class="grp" x="330" y="20">Through Water.hz (?water=hazel)</text>')
    box(o, 16, 32, 290, 70, "fpage", "for each of the block’s 8 tiles", ["wat[a] ≤ 0.0005? on to the next tile:", f"{N['p_dry']}% of the tiles handed over stop here"])
    box(o, 16, 122, 290, 86, "fpage", "the tests and q", ["mat[a], PORES, CLING, wat[b] …: read from", "typed arrays and the ground’s tables, as", "far as the tile gets"])
    box(o, 16, 228, 290, 70, "fpage", "written in place", ["wat[a] −= q ÷ pores; wat[b] += q ÷ pores", "(a Float32Array: stored as 32 bits)"])
    box(o, 16, 318, 290, 54, "fpage", "the blocks round it woken", ["if q > 0.001"])
    for y1, y2 in ((102, 122), (208, 228), (298, 318)): o.append(f'<line class="arrow" x1="160" y1="{y1}" x2="160" y2="{y2 - 2}"/>')
    box(o, 330, 32, 294, 70, "fpage", "the page: 8 objects", ["{wa, wb, pa, pb, fa, fb, cl, root}: 8 fields", "read from 5 arrays and 3 tables, each tile"])
    box(o, 330, 118, 294, 56, "fcross", "crossing in: checked, not copied", ["64 fields’ types; the array as a segment"])
    box(o, 330, 190, 294, 86, "fcomp", "Water.down, compiled: map", ["for each tile: a record “still”, then", "the tests, each read behind a guard;", "an answer record where water moves"])
    box(o, 330, 292, 294, 56, "fcross", "crossing out: checked; memo links", ["24 fields’ types; a symbol link each way"])
    box(o, 330, 364, 294, 70, "fpage", "the page: written back", ["16 floats into wat, every tile’s, moved", "or not; the blocks round it woken"])
    for y1, y2 in ((102, 118), (174, 190), (276, 292), (348, 364)): o.append(f'<line class="arrow" x1="477" y1="{y1}" x2="477" y2="{y2 - 2}"/>')
    o.append('<text class="mut small" x="16" y="458">Across is the same in both, with 10 cells of 7 fields (the block’s 8 and one either side) and answers of 2.</text>')
    ly = 478
    for i, (cls, name) in enumerate([("fpage", "the page (world/app.js)"), ("fcross", "the converters"), ("fcomp", "the compiled Water.hz")]):
        o.append(f'<rect class="fb {cls}" x="{16 + i * 200}" y="{ly}" width="14" height="14" rx="3"/><text class="mut small" x="{36 + i * 200}" y="{ly + 11}">{E(name)}</text>')
    o.append(f'<text class="mut small" x="16" y="{ly + 36}">A call for each awake block’s row, each pass: {N["calls"]} calls a step in the state measured (figure 7).</text>')
    o.append('</svg>')
    return "".join(o)

# ======================================================================================================================
# Figure 5: across in Hazel, a row as two lists
def cell(o, x, y, label, cls="cell", w=46):
    o.append(f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="26" rx="4"/><text class="lbl small" x="{x + w / 2}" y="{y + 17}" text-anchor="middle">{E(label)}</text>')
def link(o, x1, y1, x2, y2): o.append(f'<line class="arrow" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>')
def lists_row(o, y, done, me, rest, title):
    """done: labels nearest first (drawn leftward from the middle); me: the tile whose turn it is, or None; rest: nearest first"""
    o.append(f'<text class="grp" x="16" y="{y - 10}">{E(title)}</text>')
    o.append(f'<text class="mut small" x="16" y="{y + 17}">done</text><text class="mut small" x="596" y="{y + 17}">rest</text>')
    mid = 296
    for i, (lab, cls) in enumerate(done):
        x = mid - 70 - i * 66; cell(o, x, y, lab, cls)
        if i + 1 < len(done): link(o, x, y + 13, x - 18, y + 13)
    if me: cell(o, mid, y, me[0], me[1])
    for i, (lab, cls) in enumerate(rest):
        x = mid + 70 + i * 66; cell(o, x, y, lab, cls)
        if i + 1 < len(rest): link(o, x + 46, y + 13, x + 64, y + 13)
def fig_lists():
    o = ['<svg viewBox="0 0 640 412" role="img" aria-label="Across in Hazel: one tile’s turn, before and after, as two lists; the cells it makes new, and the records it makes and drops">']
    lists_row(o, 40, [("z", "cell nb"), ("…", "cell"), ("…", "cell")], ("x", "cell me"), [("y", "cell nb"), ("…", "cell"), ("…", "cell")],
              "Before x’s turn: the tiles done, nearest first, and the tiles to come")
    o.append('<text class="lbl small" x="140" y="96">x gives 1, to y, then 2, to z; nothing is written in place:</text>')
    lists_row(o, 136, [("x′", "cell new"), ("z′", "cell new"), ("…", "cell")], None, [("y′", "cell new"), ("…", "cell"), ("…", "cell")],
              "After: three new records, each in a new cell; z and y are left for the collector")
    o.append('<text class="grp" x="16" y="208">Made and dropped on the way, seven more:</text>')
    tmp = ["x’s ground", "y’s ground", "give’s answer", "the move’s", "z’s ground", "give’s answer", "the move’s"]
    for i, t in enumerate(tmp):
        o.append(f'<rect class="cell tmp" x="{16 + i * 87}" y="218" width="81" height="26" rx="4"/><text class="mut small" x="{56 + i * 87}" y="235" text-anchor="middle">{E(t)}</text>')
    o.append('<text class="mut small" x="16" y="262">A tile’s ground: its pores, flow, roots and whether it is open. A move’s answer: the water, the list, moved.</text>')
    y = 284
    o.append(f'<rect class="fb fcomp" x="16" y="{y}" width="608" height="88" rx="6"/>')
    o.append(f'<text class="grp" x="28" y="{y + 22}">A tile that gives to a tile either side: 13 new objects. Any other tile: 1, its cell on done.</text>')
    o.append(f'<text class="lbl small" x="28" y="{y + 42}">And for every tile: a record from the first map, a segment object each step along the mapped list,</text>')
    o.append(f'<text class="lbl small" x="28" y="{y + 58}">and a record and a cell from backward, which turns done the right way round at the end.</text>')
    o.append(f'<text class="mut small" x="28" y="{y + 76}">The page’s loop makes none: it writes two numbers into wat.</text>')
    o.append('<rect class="cell new" x="16" y="386" width="22" height="16" rx="3"/><text class="mut small" x="44" y="398">new</text><rect class="cell nb" x="90" y="386" width="22" height="16" rx="3"/><text class="mut small" x="118" y="398">a neighbour of x, given to</text><rect class="cell tmp" x="290" y="386" width="22" height="16" rx="3"/><text class="mut small" x="318" y="398">made, used once, dropped</text>')
    o.append('</svg>')
    return "".join(o)

# ======================================================================================================================
# Figure 6: the ladder (measured)
def fig_ladder():
    rows = [("1", "the page’s JavaScript (waterPasses)", "js"), ("2", "plain JavaScript behind the page’s per-block calls", "plain"),
            ("3", "Water.hz written by hand in JavaScript, behind the calls", "shaped"), ("4", "Water.hz compiled by hazel-jit, behind the calls", "hazel")]
    top = max(L[k]["max"] for _, _, k in rows); scale = 330 / max(L["hazel"]["median"] * 1.25, 1)
    o = [f'<svg viewBox="0 0 640 330" role="img" aria-label="The water, a step, four ways: medians with the fastest and slowest of {L["rounds"]} rounds">']
    X = 250
    for t in (0, 1, 2, 3, 4, 5):
        x = X + t * scale
        if x > 630: break
        o.append(f'<line class="grid" x1="{x}" y1="26" x2="{x}" y2="232"/><text class="mut small" x="{x}" y="250" text-anchor="middle">{t} ms</text>')
    for i, (num, name, k) in enumerate(rows):
        y = 36 + i * 50; m, lo, hi = L[k]["median"], L[k]["min"], L[k]["max"]
        o.append(f'<text class="grp" x="8" y="{y + 12}">{num}</text><text class="lbl small" x="24" y="{y + 4}">{E(name.split(" behind")[0])}</text>')
        if " behind" in name: o.append(f'<text class="mut small" x="24" y="{y + 19}">behind the page’s per-block calls</text>')
        o.append(f'<rect class="bar-{k}" x="{X}" y="{y - 4}" width="{max(m * scale, 1.5):.1f}" height="20"/>')
        hx = min(X + hi * scale, 628)
        o.append(f'<line class="whisk" x1="{X + lo * scale:.1f}" y1="{y + 6}" x2="{hx:.1f}" y2="{y + 6}"/>')
        lab = f"{m:.3f} ms" if k == "js" else f"{m:.2f} ms, {m / js:.1f}×"
        o.append(f'<text class="lbl small" x="{X + m * scale + 6:.1f}" y="{y - 8}">{lab}</text>')
    for i, t in enumerate([f"The steps between: 2 − 1 = {N['d_iface']} ms, the calls and the objects they take; 3 − 2 = {N['d_shape']} ms, Hazel’s",
                           f"shape of the rules; 4 − 3 = {N['d_comp']} ms, what compiling adds to that shape.",
                           f"Bars: the median of {L['rounds']} rounds of 20 steps from one state; lines: the fastest to the slowest round",
                           "(cut at the edge)."]):
        o.append(f'<text class="mut small" x="8" y="{272 + 15 * i}">{E(t)}</text>')
    o.append('</svg>')
    return "".join(o)

# ======================================================================================================================
# Figure 7: where the Hazel path's time goes (measured, the profile)
def fig_profile():
    sc = 520 / (P_ALL + P_GC)
    parts = [("ppage", "the page", P_PAGE), ("pcomp", "the compiled Water.hz", P_COMP), ("pcross", "the converters", P_CROSS), ("prt", "the runtime", P_RT)]
    groups = [("pcomp", "compiled · ", {"walk": "walk (across’s loop)", "across, a tile": "across’s first map, a tile", "down, a tile": "down’s map, a tile", "across": "across", "backward": "backward", "give": "give"}),
              ("pcross", "crossing · ", {"$mo": "$mo: the answer’s memo link", "(anonymous)": "each element’s check", "$mi": "$mi: the argument’s memo", "IN": "IN, the arguments", "OUT": "OUT, the answer"}),
              ("prt", "runtime · ", {"tls": "tls: a list’s next segment", "ln_map": "ln_map: map over a list"})]
    rows = []
    for cls, pre, names in groups:
        items = sorted(((k[len(pre):], v / STEPS) for k, v in HP.items() if k.startswith(pre)), key=lambda t: -t[1])
        named = [(names[k], v) for k, v in items if k in names]; rest = sum(v for k, v in items if k not in names)
        rows += [(cls, a, v) for a, v in named] + ([(cls, "the rest", rest)] if rest >= 0.005 else [])
    H = 150 + 19 * len(rows) + 10
    o = [f'<svg viewBox="0 0 640 {H}" role="img" aria-label="The Hazel path’s time a step, by place and by function, from a CPU profile">']
    x, y = 16, 30
    o.append(f'<text class="grp" x="16" y="18">A step of the Hazel path: {P_ALL:.2f} ms in its functions, and the collector’s {P_GC:.2f} ms</text>')
    for cls, name, v in parts:
        o.append(f'<rect class="{cls}" x="{x:.1f}" y="{y}" width="{v * sc:.1f}" height="24"/>'); x += v * sc
    o.append(f'<rect class="pgc" x="{x + 6:.1f}" y="{y}" width="{P_GC * sc - 6:.1f}" height="24"/>')
    for i, (cls, name, v) in enumerate(parts + [("pgc", "the collector", P_GC)]):
        lx, ly = 16 + (i % 3) * 210, 76 + (i // 3) * 20
        o.append(f'<rect class="{cls}" x="{lx}" y="{ly - 10}" width="12" height="12"/><text class="lbl small" x="{lx + 18}" y="{ly}">{E(name)}: {v:.2f} ms</text>')
    y = 136
    o.append(f'<text class="grp" x="16" y="{y}">By function, ms a step</text>'); y += 12
    sc2 = 260 / max(v for _, _, v in rows)
    for cls, name, v in rows:
        o.append(f'<text class="lbl small" x="16" y="{y + 11}">{E(name)}</text><rect class="{cls}" x="250" y="{y + 1}" width="{max(v * sc2, 1.5):.1f}" height="13"/><text class="mut small" x="{256 + max(v * sc2, 1.5):.1f}" y="{y + 12}">{v:.2f}</text>')
        y += 19
    o.append('</svg>')
    return "".join(o)

# ======================================================================================================================
# Figure 8: what the Hazel path hands over a step, and what the page's loop does with it (measured, the census)
def fig_census():
    sc = 300 / CEN["acrossCells"]
    o = ['<svg viewBox="0 0 640 272" role="img" aria-label="A step: the tiles handed over, the tiles the page’s loop does more than look at, and the tiles whose water moves enough to wake">']
    rows = [("down", [("tiles handed over", CEN["downTiles"], "cwh"), ("dry: the loop stops at once", CEN["downDry"], "cdry"), ("past every test: q", CEN["downWork"], "cwork"), ("moved more than 0.001", CEN["downMoved"], "cmov")]),
            ("across", [("cells handed over", CEN["acrossCells"], "cwh"), ("tiles that give", CEN["acrossGivers"], "cwork"), ("moved more than 0.001", CEN["acrossMoved"], "cmov")])]
    y = 20
    for name, bars in rows:
        o.append(f'<text class="grp" x="8" y="{y + 12}">{name}</text>'); y += 4
        for lab, v, cls in bars:
            o.append(f'<rect class="{cls}" x="100" y="{y}" width="{max(v * sc, 1.5):.1f}" height="16"/><text class="lbl small" x="{100 + max(v * sc, 1.5) + 6:.1f}" y="{y + 12}">{n0(v)} {E(lab)}</text>')
            y += 22
        y += 14
    o.append(f'<text class="mut small" x="8" y="{y + 4}">A step, the mean of 20 from the state measured: {N["down_calls"]} calls of down, {N["across_calls"]} of across</text>')
    o.append(f'<text class="mut small" x="8" y="{y + 19}">(about {N["awake"]} awake blocks of {N["blocks"]}).</text>')
    o.append('</svg>')
    return "".join(o)

# ======================================================================================================================
# Figure 9: the proposal: a cell is a place in the page's array, not an object (an illustration)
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
# Figure 10: the page by part, and the rules in Hazel (sizes in the source; not a measurement of time)
PAGE = [("drawing", 380341, "pd"), ("stepping the world", 146729, "ps"), ("devices, saves, settings", 97459, "pi"),
        ("building the world, levels", 55669, "pb"), ("the speed run’s bot", 41453, "pr"), ("setup", 6376, "pi")]
def fig_page():
    tot = sum(v for _, v, _ in PAGE); hz = 167963; sc = 600 / tot
    o = ['<svg viewBox="0 0 640 214" role="img" aria-label="Gnome world’s page, its 729 kB of JavaScript by part, against its 168 kB of rules in Hazel">']
    o.append('<text class="grp" x="16" y="18">world/app.js: 729 kB of JavaScript (its parts in proportion)</text>')
    x = 16
    for name, v, cls in PAGE:
        o.append(f'<rect class="{cls}" x="{x:.1f}" y="28" width="{v * sc - 1.5:.1f}" height="24"/>'); x += v * sc
    for i, (name, v, cls) in enumerate(PAGE[:5]):
        lx, ly = 16 + (i % 3) * 210, 74 + (i // 3) * 18
        o.append(f'<rect class="{cls}" x="{lx}" y="{ly - 10}" width="12" height="12"/><text class="lbl small" x="{lx + 18}" y="{ly}">{E(name)}: {v / 1000:,.0f} kB</text>')
    o.append(f'<text class="grp" x="16" y="134">world/rules/*.hz: {hz / 1000:,.0f} kB of Hazel, in 17 modules</text>')
    o.append(f'<rect class="pcomp" x="16" y="144" width="{hz * sc:.1f}" height="24"/>')
    o.append(f'<text class="mut small" x="{24 + hz * sc:.1f}" y="161">World 56 kB (the plan, the gnome’s step), Folk 20, Plan 16, Bird 12, 13 more</text>')
    o.append('<text class="mut small" x="16" y="196">Sizes of the source at hazeljs-examples main 9cd6ecc (0.0.163), comments included; not a measure of time.</text>')
    o.append('</svg>')
    return "".join(o)

FIG = {"fig_world": fig_world(), "fig_down": fig_down(), "fig_across": fig_across(), "fig_paths": fig_paths(), "fig_lists": fig_lists(),
       "fig_ladder": fig_ladder(), "fig_profile": fig_profile(), "fig_census": fig_census(), "fig_cells": fig_cells(), "fig_page": fig_page()}
FIG.update(N)
body = open(os.path.join(HERE, "body.html"), encoding="utf-8").read()
for k, v in FIG.items(): body = body.replace("{{" + k + "}}", str(v))
body = body.replace("{{updated}}", updated)
left = re.findall(r"\{\{(\w+)\}\}", body); assert not left, left
TITLE = "The Water, a Step"
DESC = (f"Gnome world’s water seeps down and spreads across its ground, an awake block of tiles at a time. Compiled by hazel-jit, Water.hz takes "
        f"{N['x_hz']} times the page’s JavaScript a step (20 to 31 times over three runs). Four versions, every tile’s water the same to the bit, "
        f"split the gap: {N['p_iface']}% is handing each block’s row over as fresh objects, {N['p_shape']}% is Hazel’s shape of the rules "
        f"(a new record for each tile, a row as a list), {N['p_comp']}% is what compiled code adds to that shape written by hand.")
EXTRA = """
  table.nums td, table.nums th { text-align: right; font-variant-numeric: tabular-nums; } table.nums td.l, table.nums th.l { text-align: left; }
  .wrap { overflow-x: auto; } p.note { font-size: 0.9em; color: var(--muted); }
  :root { --w: #2a78d6; --soil: #9a6b45; --sand: #dcc08a; --sst: #c49a62; --clay: #a5603c; --gran: #8d939a; --air: #f4f6f8;
    --awake: #eb6834; --fpage: #0e7490; --fcross: #b45309; --fcomp: #6d28d9; --frt: #be185d; --fgc: #6b737d; --js: #2e9e5b; }
  @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --w: #60a5fa; --soil: #7d5a3e; --sand: #a68f63; --sst: #93754f; --clay: #8a5236;
    --gran: #686e75; --air: #23272c; --awake: #fb923c; --fpage: #67e8f9; --fcross: #fbbf24; --fcomp: #c4b5fd; --frt: #f9a8d4; --fgc: #9ca3af; --js: #4ade80; } }
  :root[data-theme="dark"] { --w: #60a5fa; --soil: #7d5a3e; --sand: #a68f63; --sst: #93754f; --clay: #8a5236; --gran: #686e75; --air: #23272c;
    --awake: #fb923c; --fpage: #67e8f9; --fcross: #fbbf24; --fcomp: #c4b5fd; --frt: #f9a8d4; --fgc: #9ca3af; --js: #4ade80; }
  figure.fig svg { width: 100%; height: auto; display: block; }
  svg .lbl { fill: var(--ink); font: 13px system-ui, sans-serif; } svg .mut { fill: var(--muted); font: 12px system-ui, sans-serif; }
  svg .grp { fill: var(--ink); font: 700 13px system-ui, sans-serif; } svg .small { font-size: 11.5px; }
  svg .m-air { fill: var(--air); } svg .m-soil { fill: var(--soil); } svg .m-sand { fill: var(--sand); } svg .m-sst { fill: var(--sst); }
  svg .m-clay { fill: var(--clay); } svg .m-gran { fill: var(--gran); } svg .lite { opacity: 0.55; }
  svg .wg { fill: var(--w); opacity: 0.55; } svg .wo { fill: var(--w); opacity: 0.85; }
  svg .tl { stroke: var(--paper); stroke-opacity: 0.35; stroke-width: 0.6; } svg .blk { stroke: var(--ink); stroke-width: 1.6; }
  svg .awake { fill: var(--awake); fill-opacity: 0.12; stroke: var(--awake); stroke-width: 2.5; stroke-dasharray: 6 3; }
  svg .awt { fill: var(--awake); font: 700 11.5px system-ui, sans-serif; }
  svg .cling { stroke: var(--ink); stroke-width: 1.4; stroke-dasharray: 5 3; } svg .brk { fill: none; stroke: var(--ink); stroke-width: 1.4; }
  svg .arrow-w { fill: none; stroke: var(--w); stroke-width: 2.6; marker-end: url(#ahw); } svg .wt { fill: var(--w); font: 700 15px system-ui, sans-serif; }
  svg .arrow-g { fill: none; stroke: var(--w); stroke-width: 2.4; marker-end: url(#ahw); }
  svg .blkr { fill: none; stroke: var(--ink); stroke-width: 1.4; stroke-dasharray: 2 3; } svg .giver { fill: none; stroke: var(--awake); stroke-width: 2.5; }
  svg .fb { fill: var(--paper); stroke-width: 2; } svg .fpage { stroke: var(--fpage); } svg .fcross { stroke: var(--fcross); } svg .fcomp { stroke: var(--fcomp); }
  .ahwp { fill: var(--w); } svg .arrow { stroke: var(--muted); stroke-width: 1.6; fill: none; marker-end: url(#ah); } svg .ahd { fill: var(--muted); }
  svg .cell { fill: var(--paper); stroke: var(--line); stroke-width: 1.5; } svg .cell.me { stroke: var(--awake); stroke-width: 2.5; } svg .cell.nb { stroke: var(--w); stroke-width: 2; } svg .cell.new { fill: var(--awake); fill-opacity: 0.18; stroke: var(--awake); stroke-width: 2; stroke-dasharray: 4 2; } svg .cell.tmp { stroke-dasharray: 3 3; } svg .sw { stroke: var(--muted); stroke-width: 0.8; }
  svg .grid { stroke: var(--line); } svg .whisk { stroke: var(--muted); stroke-width: 1.2; }
  svg .bar-js { fill: var(--js); } svg .bar-plain { fill: var(--fpage); } svg .bar-shaped { fill: var(--frt); } svg .bar-hazel { fill: var(--fcomp); }
  svg .ppage { fill: var(--fpage); } svg .pcomp { fill: var(--fcomp); } svg .pcross { fill: var(--fcross); } svg .prt { fill: var(--frt); } svg .pgc { fill: var(--fgc); }
  svg .cwh { fill: var(--muted); opacity: 0.55; } svg .mono { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; } svg .pd { fill: var(--fpage); } svg .ps { fill: var(--w); } svg .pi { fill: var(--fgc); } svg .pb { fill: var(--sand); } svg .pr { fill: var(--frt); } svg .cdry { fill: var(--sand); } svg .cwork { fill: var(--w); } svg .cmov { fill: var(--awake); }
  pre.code { background: var(--paper); border: 1px solid var(--line); border-radius: 8px; padding: 10px 12px; overflow-x: auto; font-size: 0.82em; line-height: 1.45; }
"""
# the water's arrow marker, for figures 2 and 3
MARK = '<svg width="0" height="0" style="position:absolute"><defs><marker id="ahw" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="ahwp" d="M0 0 L10 5 L0 10 z"/></marker></defs></svg>'
body = body.replace("<main>", "<main>" + MARK, 1)
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(DESC)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body)

def thumb(mode):
    base = ".h{fill:#1f2328;font:700 15px system-ui,sans-serif}.m{fill:#5b6470;font:10px system-ui,sans-serif}.k{fill:#1f2328;font:700 11px system-ui,sans-serif}.a{fill:#2e9e5b}.b{fill:#0e7490}.c{fill:#be185d}.d{fill:#6d28d9}.w{fill:#2a78d6;opacity:.6}.g{fill:#9a6b45;opacity:.5}"
    dark = ".h{fill:#e8e6e3}.m{fill:#a2a9b3}.k{fill:#e8e6e3}.a{fill:#4ade80}.b{fill:#67e8f9}.c{fill:#f9a8d4}.d{fill:#c4b5fd}.w{fill:#60a5fa}.g{fill:#7d5a3e}"
    style = base + ("\n" + dark if mode == "dark" else "\n@media (prefers-color-scheme: dark) {" + dark + "}" if mode == "auto" else "")
    sc = 200 / hz; out = []
    for i, (k, cls, lab) in enumerate([("js", "a", "JavaScript"), ("plain", "b", "the calls"), ("shaped", "c", "Hazel’s shape"), ("hazel", "d", "hazel-jit")]):
        y = 58 + i * 30; v = L[k]["median"]
        out.append(f'<text class="m" x="16" y="{y - 3}">{lab}</text><rect class="{cls}" x="16" y="{y}" width="{max(v * sc, 2):.1f}" height="11"/><text class="k" x="{22 + max(v * sc, 2):.1f}" y="{y + 10}">{v / js:.1f}×</text>')
    tiles = "".join(f'<rect class="g" x="{250 + c * 7}" y="{150 + r * 7}" width="6" height="6"/><rect class="w" x="{250 + c * 7}" y="{150 + r * 7 + (6 - 6 * w):.1f}" width="6" height="{6 * w:.1f}"/>'
                    for r in range(4) for c in range(8) for w in [max(0.0, min(1.0, 0.9 - 0.12 * r - 0.06 * abs(c - 3)))])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200">\n<style>{style}\n</style>\n'
            '<text class="h" x="16" y="26">The water, a step</text>\n<text class="m" x="16" y="42">Gnome world, time a step against the page’s JavaScript</text>\n'
            + "".join(out) + tiles + '\n<text class="m" x="16" y="186">every tile’s water the same, to the bit</text>\n</svg>\n')
os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
for name, mode in [("thumb-light.svg", "light"), ("thumb-dark.svg", "dark"), ("thumb.svg", "auto")]: open(os.path.join(HERE, "img", name), "w").write(thumb(mode))
META = {"gnome": "Gnome world 0.0.163 (hazeljs-examples main 9cd6ecc), its rules from world/rules-aot.json, compiled ahead of time by hazel-jit with build.hazel.org/hazeljs at fa3c219b49 (2026-11-29 14:54 UTC); the page's ?water=hazel path",
        "profile": "hazeljs-examples trial/914-water-profile c275a0a: 0.0.163 and node/water-profile.mjs, node/water-profile-page.js, .github/workflows/water-profile.yml; nothing of the page changed"}
meta = {"title": TITLE, "blurb": DESC, "builds": META,
        "runs": {"profile": "water-profile.yml run 46313894938 (Intel Xeon 6975P-C, Chrome 158 headless)", "save-0.0.162": "world-save.yml run 46275371392", "save-0.0.163": "world-save.yml run 46312132638"},
        "files": ["data/water-profile.json", "gen073.py"]}
json.dump(meta, open(os.path.join(DATA, "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 073/index.html;", updated)
for k in sorted(N): print(f"  {k}: {N[k]}")
