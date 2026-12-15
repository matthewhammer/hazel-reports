#!/usr/bin/env python3
"""Drawn thumbnails for the series cards, built around the Adapton bonsai (adapton.org's own SVG,
~/adapton-homepage/adapton-logo-bonsai-dark.svg: its trunk ribbons and canopy triangles, recoloured by theme).

  python3 tools/thumb_art.py 093 094 095      writes NNN/img/thumb.svg (light rules, then one dark @media block);
                                              the build then runs theme_variants.py for -light and -dark

Matthew, 2026-12-12: "for the thumbnail 94 --- use the adapton bonsai tree combined with a gear (for Rust) somehow.
Spend some time making it nice looking, and detailed"; "for thumbnail 95 --- bonsai tree (adapton) next to a garden
growing red tomatoes and green peppers (for salsa)"; "for thumbnail 93 --- maybe something else ... this is too hard to
read, and doesn't look cool"."""
import math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BONSAI = os.path.expanduser("~/adapton-homepage/adapton-logo-bonsai-dark.svg")
W, H = 320, 200

# ---- the tree, from adapton.org's drawing: everything above the soil
src = open(BONSAI).read()
above = src[src.index("<!-- above the soil -->"): src.index("<!-- the pot")]
above = above.replace('<g fill="url(#ab-trunk)">', '<g class="trunk">', 1).replace('fill="url(#ab-trunk)"', 'class="trunk"')
CANOPY = {"#3d5c34": "c1", "#6A9955": "c2", "#3f9098": "c3", "#2f6f74": "c4"}
for col, cls in CANOPY.items():
    above = above.replace(f'fill="{col}"', f'class="{cls}"')
above = re.sub(r"<!--.*?-->", "", above, flags=re.S)
above = re.sub(r"\s*\n\s*", "\n", above).strip()
TREE_DEF = f'<g id="bonsai">{above}</g>'
BASE_X, BASE_Y, TOP_Y = 360, 470, 16          # the trunk's foot on the soil line, and the top of the canopy, in its units

def tree(x, y, h, flip=False):
    """the bonsai with its trunk's foot at (x, y), h tall"""
    s = h / (BASE_Y - TOP_Y)
    sx = -s if flip else s
    return f'<use href="#bonsai" transform="translate({x:.1f} {y:.1f}) scale({sx:.4f} {s:.4f}) translate({-BASE_X} {-BASE_Y})"/>'

# ---- the palette: light rules first, the dark ones in one @media block (theme_variants.py splits them)
LIGHT = """
.sky0{stop-color:#fdf8ee}.sky1{stop-color:#f1e6d0}
.ground{fill:#e6d7b8}.shadow{fill:#5b4a2e;opacity:.18}
.trunk{fill:#6a4fb3}.c1{fill:#2b4a12}.c2{fill:#2f9e22}.c3{fill:#17908a}.c4{fill:#155e57}
.pot{fill:#45366e}.potrim{fill:#5a478c}.potfoot{fill:#2f2550}.soil{fill:#4a3626}
.label{font:700 11px system-ui,-apple-system,"Segoe UI",sans-serif;fill:#b8ef8a;letter-spacing:.3px}
.rust0{stop-color:#d4612a}.rust1{stop-color:#8f3410}.rustline{stroke:#6b2408}.rusthole{fill:#f1e6d0}.rusthi{stroke:#f2a072;opacity:.55}
.bolt{fill:#5c1f07}.boltring{fill:#e9854d}
.wood{fill:#b07a45}.wood2{fill:#9a6636}.grain{stroke:#7a4c22;opacity:.55}.bedsoil{fill:#4a3626}
.stem{stroke:#3f7a2a}.leaf{fill:#3f8f2e}.leaf2{fill:#2d6e20}.cage{stroke:#8a8f98}
.tom0{stop-color:#ff6b4a}.tom1{stop-color:#c41d12}.calyx{fill:#2f7a1f}.shine{fill:#fff;opacity:.55}
.pep0{stop-color:#7fd34a}.pep1{stop-color:#2f8a1c}.pepstem{fill:#3d6b22}
.metal{fill:#8a8f98}.metal2{stroke:#6b7079}.metalhi{fill:#c9ced6}
.tag{font:700 12px system-ui,-apple-system,"Segoe UI",sans-serif;fill:#1f2328}
.nut{fill:#a8692e}.nut2{fill:#7a4a1c}.husk{fill:#6f9a3a}.husk2{fill:#4f7a24}.tile{fill:#fff6e0;stroke:#c9a46a}.tile2{fill:#e8f4ff;stroke:#7aa6d6}.tiletxt{font:700 9px ui-monospace,Menlo,monospace;fill:#5a3a12}
.camel{fill:#c99a62}.camel2{fill:#a77a45}.camelline{stroke:#6e4a22}.hoof{fill:#4a3420}.eye{fill:#2a1a0c}
.ocaml{fill:#ee6a1a}.ocaml2{fill:#c4500c}.stripe{stroke:#ffd9b8}.cellbox{fill:#fff6ea;stroke:#8a4a1a}.celltxt{font:700 6.5px ui-monospace,Menlo,monospace;fill:#6b3410}
.dune{fill:#ecdcb6}
.rule{stroke:#4b3f8f}.rulelab{font:700 7px ui-monospace,Menlo,monospace;fill:#4b3f8f}.judg{font:7.2px ui-monospace,Menlo,monospace;fill:#1f2328}
.stamp{stroke:#15803d;fill:none}.stamptxt{font:800 8px system-ui,sans-serif;fill:#15803d;letter-spacing:.6px}.lean{font:800 15px ui-monospace,Menlo,monospace;fill:#3b5bab}
"""
DARK = """
.sky0{stop-color:#1b1e26}.sky1{stop-color:#101217}
.ground{fill:#232019}.shadow{fill:#000;opacity:.45}
.trunk{fill:#9a7fd0}.c1{fill:#3d5c34}.c2{fill:#6a9955}.c3{fill:#3f9098}.c4{fill:#2f6f74}
.pot{fill:#2c2248}.potrim{fill:#3d3064}.potfoot{fill:#1a1430}.soil{fill:#2e2219}
.label{fill:#a6e37a}
.rust0{stop-color:#c4582a}.rust1{stop-color:#6e2a0e}.rustline{stroke:#3d1505}.rusthole{fill:#141619}.rusthi{stroke:#e8925f;opacity:.45}
.bolt{fill:#2e1004}.boltring{fill:#c46a3a}
.wood{fill:#7d5531}.wood2{fill:#6a4626}.grain{stroke:#3e2610;opacity:.6}.bedsoil{fill:#2e2219}
.stem{stroke:#4f8a38}.leaf{fill:#4c9a3a}.leaf2{fill:#356f28}.cage{stroke:#6b7079}
.tom0{stop-color:#ff5a3a}.tom1{stop-color:#a8170e}.calyx{fill:#3f8a2c}.shine{fill:#fff;opacity:.4}
.pep0{stop-color:#73c443}.pep1{stop-color:#256f16}.pepstem{fill:#4f7d30}
.metal{fill:#6b7079}.metal2{stroke:#9aa0aa}.metalhi{fill:#a2a9b3}
.tag{fill:#e8e6e3}
.nut{fill:#b8783a}.nut2{fill:#7a4a1c}.husk{fill:#7fae48}.husk2{fill:#5a8a2a}.tile{fill:#2a2418;stroke:#b8925a}.tile2{fill:#1c2a38;stroke:#6a96c6}.tiletxt{fill:#f2d6a8}
.camel{fill:#b58a56}.camel2{fill:#8e6638}.camelline{stroke:#3a2410}.hoof{fill:#2a1d12}.eye{fill:#120a04}
.ocaml{fill:#f07a2e}.ocaml2{fill:#b44a0c}.stripe{stroke:#ffd0a8}.cellbox{fill:#2a2118;stroke:#e08a4a}.celltxt{fill:#ffc896}
.dune{fill:#2b261c}
.rule{stroke:#b4a8f0}.rulelab{fill:#c4b5fd}.judg{fill:#e8e6e3}
.stamp{stroke:#4ade80}.stamptxt{fill:#4ade80}.lean{fill:#93b4f5}
"""
def svg(body, extra_defs=""):
    style = "<style>" + LIGHT.strip() + "\n@media (prefers-color-scheme: dark) {\n" + DARK.strip() + "\n}\n</style>"
    defs = (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" class="sky0"/><stop offset="1" class="sky1"/></linearGradient>'
            f'<radialGradient id="rust" cx="40%" cy="35%" r="75%"><stop offset="0" class="rust0"/><stop offset="1" class="rust1"/></radialGradient>'
            f'<radialGradient id="tom" cx="35%" cy="30%" r="75%"><stop offset="0" class="tom0"/><stop offset="1" class="tom1"/></radialGradient>'
            f'<linearGradient id="pep" x1="0" y1="0" x2="1" y2="1"><stop offset="0" class="pep0"/><stop offset="1" class="pep1"/></linearGradient>'
            f'{TREE_DEF}{extra_defs}</defs>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{style}{defs}'
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/>{body}</svg>\n')

def f(v): return f"{v:.1f}"

def pot(cx, y, w, h, text=None, gear=False):
    """a bonsai pot, the tree's foot at (cx, y): a rim, a tapered body, two feet, and a label on its face"""
    top, bot = w / 2, w / 2 - h * 0.35
    out = [f'<ellipse class="shadow" cx="{f(cx)}" cy="{f(y + h + 4)}" rx="{f(w * 0.62)}" ry="3.2"/>',
           f'<rect class="potfoot" x="{f(cx - bot + 3)}" y="{f(y + h - 1)}" width="7" height="4" rx="1"/><rect class="potfoot" x="{f(cx + bot - 10)}" y="{f(y + h - 1)}" width="7" height="4" rx="1"/>',
           f'<path class="pot" d="M{f(cx - top)} {f(y + 2)} L{f(cx + top)} {f(y + 2)} L{f(cx + bot)} {f(y + h)} L{f(cx - bot)} {f(y + h)} Z"/>',
           f'<rect class="potrim" x="{f(cx - top - 3)}" y="{f(y - 1)}" width="{f(w + 6)}" height="5" rx="2"/>',
           f'<ellipse class="soil" cx="{f(cx)}" cy="{f(y)}" rx="{f(top - 2)}" ry="1.6"/>']
    if gear:
        out.append(gear_shape(cx - top + 11, y + h / 2 + 2, 8, 8, 6.2, 0, hole=2.6, plain=True))
    if text:
        out.append(f'<text class="label" x="{f(cx + (5 if gear else 0))}" y="{f(y + h / 2 + 6)}" text-anchor="middle">{text}</text>')
    return "".join(out)

def gear_path(cx, cy, n, ro, rr, phase_deg):
    """a gear's outline: n trapezoid teeth between the root radius rr and the tip radius ro, a tooth centred at phase"""
    pts, step = [], 2 * math.pi / n
    for i in range(n):
        a = math.radians(phase_deg) + i * step
        for da, r in ((-0.5, rr), (-0.27, rr), (-0.17, ro), (0.17, ro), (0.27, rr)):
            pts.append((cx + r * math.cos(a + da * step), cy + r * math.sin(a + da * step)))
    return "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts) + " Z"

def circle_path(cx, cy, r):
    return f"M{f(cx + r)} {f(cy)} A{f(r)} {f(r)} 0 1 0 {f(cx - r)} {f(cy)} A{f(r)} {f(r)} 0 1 0 {f(cx + r)} {f(cy)} Z"

def gear_shape(cx, cy, n, ro, rr, phase, hole=None, spokes=0, plain=False):
    """a cast gear: the toothed rim, lightening holes between spokes, a hub with a bore and bolts; plain: a small emblem"""
    d = gear_path(cx, cy, n, ro, rr, phase)
    if plain:
        return f'<path fill="url(#rust)" fill-rule="evenodd" d="{d} {circle_path(cx, cy, hole)}"/>'
    holes = []
    rim_in, hub = rr * 0.78, rr * 0.3
    for i in range(spokes):
        a = math.radians(phase) + (i + 0.5) * 2 * math.pi / spokes
        mid = (rim_in + hub) / 2
        holes.append(circle_path(cx + mid * math.cos(a), cy + mid * math.sin(a), (rim_in - hub) / 2 * 0.86))
    out = [f'<path fill="url(#rust)" fill-rule="evenodd" class="rustline" stroke-width="1.2" stroke-linejoin="round" d="{d} {" ".join(holes)} {circle_path(cx, cy, hole or hub * 0.45)}"/>',
           f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(rim_in)}" fill="none" class="rustline" stroke-width="1" opacity=".7"/>',
           f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(rr - 2)}" fill="none" class="rusthi" stroke-width="1.4"/>',
           f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(hub)}" fill="none" class="rustline" stroke-width="1.2"/>']
    for i in range(spokes):
        a = math.radians(phase) + i * 2 * math.pi / spokes
        bx, by = cx + hub * 0.72 * math.cos(a), cy + hub * 0.72 * math.sin(a)
        out.append(f'<circle class="boltring" cx="{f(bx)}" cy="{f(by)}" r="{f(max(1.2, hub * 0.13))}"/><circle class="bolt" cx="{f(bx)}" cy="{f(by)}" r="{f(max(0.7, hub * 0.07))}"/>')
    return "".join(out)

# ---- 094: the bonsai growing from a gear (a toothed drum seen from a little above), two meshing gears behind
def gear_planter(cx, y, n, ro, rr, ry_ratio, depth, phase=0):
    """a thick gear seen from a little above: the top face at y (an ellipse ry_ratio as tall as wide), depth deep;
    the teeth's top faces and front faces drawn back to front, soil in the bore, rivets on the band"""
    P = lambda r, a, dy=0: (cx + r * math.cos(a), y + ry_ratio * r * math.sin(a) + dy)
    step = 2 * math.pi / n
    pts = lambda seq: " L".join(f"{f(x)} {f(yy)}" for x, yy in seq)
    out = [f'<ellipse class="shadow" cx="{f(cx)}" cy="{f(y + depth + ry_ratio * ro + 2)}" rx="{f(ro * 1.08)}" ry="{f(ry_ratio * ro * .7)}"/>']
    teeth = sorted(range(n), key=lambda i: math.sin(math.radians(phase) + i * step))
    # the drum's band (the gear's body between its root circle's front half, top and bottom)
    arc = [P(rr, math.pi - k * math.pi / 40) for k in range(41)]
    band = [P(rr, k * math.pi / 40, depth) for k in range(41)]
    out.append(f'<path fill="url(#rust)" class="rustline" stroke-width=".8" d="M{pts(arc[::-1])} L{pts(band[::-1])} Z"/>')
    for i in teeth:
        a = math.radians(phase) + i * step
        a0, a1, b0, b1 = a - .27 * step, a + .27 * step, a - .17 * step, a + .17 * step
        if math.sin(a) > -0.15:   # a front tooth: its face down the band
            face = [P(ro, b0), P(ro, b1), P(ro, b1, depth), P(ro, b0, depth)]
            side0 = [P(rr, a0), P(ro, b0), P(ro, b0, depth), P(rr, a0, depth)]
            side1 = [P(rr, a1), P(ro, b1), P(ro, b1, depth), P(rr, a1, depth)]
            for sd in (side0, side1):
                out.append(f'<path class="rust1f" fill="#000" fill-opacity=".28" d="M{pts(sd)} Z"/><path fill="url(#rust)" fill-opacity=".6" d="M{pts(sd)} Z"/>')
            out.append(f'<path fill="url(#rust)" class="rustline" stroke-width=".7" d="M{pts(face)} Z"/>')
            out.append(f'<path fill="#000" fill-opacity="{f(.08 + .25 * abs(math.cos(a)))}" d="M{pts(face)} Z"/>')
    # the top face: the toothed outline, flattened
    top = []
    for i in range(n):
        a = math.radians(phase) + i * step
        for da, r in ((-0.5, rr), (-0.27, rr), (-0.17, ro), (0.17, ro), (0.27, rr)):
            top.append(P(r, a + da * step))
    out.append(f'<path fill="url(#rust)" class="rustline" stroke-width="1" stroke-linejoin="round" d="M{pts(top)} Z"/>')
    out.append(f'<ellipse cx="{f(cx)}" cy="{f(y)}" rx="{f(rr - 3)}" ry="{f(ry_ratio * (rr - 3))}" fill="none" class="rusthi" stroke-width="1.2"/>')
    out.append(f'<ellipse class="soil" cx="{f(cx)}" cy="{f(y)}" rx="{f(rr * .72)}" ry="{f(ry_ratio * rr * .72)}"/>')
    out.append(f'<ellipse cx="{f(cx)}" cy="{f(y)}" rx="{f(rr * .72)}" ry="{f(ry_ratio * rr * .72)}" fill="none" class="rustline" stroke-width="1"/>')
    for k in range(7):   # rivets along the band
        a = math.pi * (k + .5) / 7
        x, yy = P(rr, a, depth * .5)
        out.append(f'<circle class="boltring" cx="{f(x)}" cy="{f(yy)}" r="1.5"/><circle class="bolt" cx="{f(x)}" cy="{f(yy)}" r=".8"/>')
    return "".join(out)

def thumb094():
    big = dict(cx=212, cy=92, n=18, ro=80, rr=68)
    pitch_big = (big["ro"] + big["rr"]) / 2
    tooth = 2 * math.pi * pitch_big / big["n"]                      # the same tooth pitch on both gears, so they mesh
    n2 = 8; pitch_small = n2 * tooth / (2 * math.pi); ro2, rr2 = pitch_small + 6, pitch_small - 6
    ang = math.radians(42); dist = pitch_big + pitch_small
    sx, sy = big["cx"] + dist * math.cos(ang), big["cy"] + dist * math.sin(ang)
    big_phase = math.degrees(ang) + 180 / big["n"]                   # a gap of the big gear faces the small one
    small_phase = math.degrees(ang) + 180                            # a tooth of the small gear points into that gap
    body = ['<rect class="ground" x="0" y="178" width="320" height="22"/>',
            gear_shape(big["cx"], big["cy"], big["n"], big["ro"], big["rr"], big_phase, spokes=6),
            gear_shape(sx, sy, n2, ro2, rr2, small_phase, spokes=4),
            gear_planter(108, 150, 16, 58, 48, 0.3, 22, phase=6),
            tree(108, 150, 138)]
    return svg("".join(body))

# ---- 095: the bonsai beside a raised bed of tomatoes and green peppers
def tomato(x, y, r):
    return (f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="url(#tom)"/>'
            f'<path class="calyx" d="M{f(x)} {f(y - r - 1)} l{f(r * .45)} {f(r * .35)} l{f(-r * .3)} 0 l{f(r * .25)} {f(r * .45)} l{f(-r * .4)} {f(-r * .3)} l{f(-r * .4)} {f(r * .3)} l{f(r * .25)} {f(-r * .45)} l{f(-r * .3)} 0 Z"/>'
            f'<ellipse class="shine" cx="{f(x - r * .38)}" cy="{f(y - r * .2)}" rx="{f(r * .22)}" ry="{f(r * .32)}" transform="rotate(-25 {f(x - r * .38)} {f(y - r * .2)})"/>')
def pepper(x, y, s, tilt=0):
    """a green bell pepper hanging from (x, y): four lobes at the bottom, a curled stem on top"""
    d = (f"M{f(x - 5 * s)} {f(y + 2 * s)} C{f(x - 7.5 * s)} {f(y + 6 * s)} {f(x - 7 * s)} {f(y + 13 * s)} {f(x - 4.5 * s)} {f(y + 15 * s)} "
         f"C{f(x - 3 * s)} {f(y + 16.5 * s)} {f(x - 1.5 * s)} {f(y + 15 * s)} {f(x)} {f(y + 16 * s)} C{f(x + 1.5 * s)} {f(y + 15 * s)} {f(x + 3 * s)} {f(y + 16.5 * s)} {f(x + 4.5 * s)} {f(y + 15 * s)} "
         f"C{f(x + 7 * s)} {f(y + 13 * s)} {f(x + 7.5 * s)} {f(y + 6 * s)} {f(x + 5 * s)} {f(y + 2 * s)} C{f(x + 3 * s)} {f(y)} {f(x - 3 * s)} {f(y)} {f(x - 5 * s)} {f(y + 2 * s)} Z")
    return (f'<g transform="rotate({tilt} {f(x)} {f(y)})"><path fill="url(#pep)" d="{d}"/>'
            f'<path d="M{f(x - 1.5 * s)} {f(y + 4 * s)} C{f(x - 2.5 * s)} {f(y + 9 * s)} {f(x - 2 * s)} {f(y + 13 * s)} {f(x - 1 * s)} {f(y + 15 * s)}" fill="none" class="pepstem" stroke="#000" stroke-opacity=".18" stroke-width="{f(.8 * s)}"/>'
            f'<ellipse class="shine" cx="{f(x - 3.2 * s)}" cy="{f(y + 6 * s)}" rx="{f(1.1 * s)}" ry="{f(3 * s)}"/>'
            f'<path class="pepstem" d="M{f(x - 2 * s)} {f(y + 1.5 * s)} Q{f(x)} {f(y - .5 * s)} {f(x + 2 * s)} {f(y + 1.5 * s)} L{f(x + .8 * s)} {f(y + .5 * s)} Q{f(x + 1.5 * s)} {f(y - 3 * s)} {f(x + 3.5 * s)} {f(y - 3.5 * s)} L{f(x + 3 * s)} {f(y - 2.5 * s)} Q{f(x + .5 * s)} {f(y - 2 * s)} {f(x)} {f(y + .5 * s)} Z"/></g>')
def leaf(x, y, ang, L, cls="leaf"):
    a = math.radians(ang); ex, ey = x + L * math.cos(a), y + L * math.sin(a)
    nx, ny = -math.sin(a) * L * .32, math.cos(a) * L * .32
    mx, my = (x + ex) / 2, (y + ey) / 2
    return f'<path class="{cls}" d="M{f(x)} {f(y)} Q{f(mx + nx)} {f(my + ny)} {f(ex)} {f(ey)} Q{f(mx - nx)} {f(my - ny)} {f(x)} {f(y)} Z"/>'
def plant(x, base, top, sway, leaves, cls_alt=False):
    """a stem from the soil at (x, base) up to top, swaying, with leaf pairs along it; returns (svg, points on the stem)"""
    pts = [(x + sway * math.sin(t * 2.6) * t, base - (base - top) * t) for t in (i / 12 for i in range(13))]
    d = "M" + " L".join(f"{f(px)} {f(py)}" for px, py in pts)
    out = [f'<path class="stem" d="{d}" fill="none" stroke-width="2" stroke-linecap="round"/>']
    for i, (px, py) in enumerate(pts[2::2]):
        L = leaves * (1 - 0.06 * i)
        out.append(leaf(px, py, -150 + 8 * (i % 2), L, "leaf2" if (i + cls_alt) % 2 else "leaf") + leaf(px, py, -30 - 8 * (i % 2), L, "leaf" if (i + cls_alt) % 2 else "leaf2"))
    return "".join(out), pts
def thumb095():
    body = ['<rect class="ground" x="0" y="178" width="320" height="22"/>',
            pot(70, 152, 84, 22, "adapton"), tree(70, 152, 128)]
    # the raised bed: soil, then the plants, then the planks in front
    bx0, bx1, btop = 150, 314, 152
    body.append(f'<ellipse class="shadow" cx="{(bx0 + bx1) / 2}" cy="182" rx="{(bx1 - bx0) / 2 + 4}" ry="3.5"/>')
    body.append(f'<rect class="bedsoil" x="{bx0 + 3}" y="{btop - 3}" width="{bx1 - bx0 - 6}" height="8" rx="2"/>')
    # tomatoes, staked in wire cages
    for x, top, sway, fruit in ((172, 44, 3, [(-6, 74, 6.8), (5, 82, 6), (-3, 92, 7.2), (7, 104, 6.4), (-7, 118, 5.6)]),
                                (210, 52, -3, [(6, 80, 7), (-5, 90, 6.2), (5, 100, 6.8), (-6, 114, 6), (4, 126, 5.4)])):
        s, pts = plant(x, btop, top, sway, 11)
        body.append(s)
        for cy in range(int(top) + 22, btop - 2, 22):
            body.append(f'<ellipse cx="{x}" cy="{cy}" rx="13" ry="3" fill="none" class="cage" stroke-width="1"/>')
        body.append(f'<path d="M{x - 13} {top + 22} L{x - 11} {btop} M{x + 13} {top + 22} L{x + 11} {btop}" class="cage" stroke-width="1.1" fill="none"/>')
        for dx, cy, r in fruit:
            body.append(f'<path class="stem" d="M{x} {cy - r - 6} Q{x + dx / 2} {cy - r - 6} {x + dx} {cy - r}" fill="none" stroke-width="1"/>' + tomato(x + dx, cy, r))
    # green peppers, bushier and lower
    for x, top, sway, fruit in ((252, 70, 2, [(-9, 96, 1.35, 8), (8, 108, 1.4, -6), (-4, 124, 1.25, 4)]),
                                (291, 66, -2, [(8, 92, 1.4, -8), (-8, 106, 1.35, 6), (6, 124, 1.25, -3)])):
        for k, off in enumerate((-7, 0, 7)):
            s, _ = plant(x + off, btop, top + abs(off) * 2, sway + off * .3, 13, cls_alt=k % 2)
            body.append(s)
        for dx, cy, sc, tilt in fruit:
            body.append(pepper(x + dx, cy, sc, tilt))
    # the planks, with the bed's name cut into the front one
    for i, (y, cls) in enumerate(((btop + 4, "wood"), (btop + 15, "wood2"))):
        body.append(f'<rect class="{cls}" x="{bx0}" y="{y}" width="{bx1 - bx0}" height="11" rx="1.5"/>')
        body.append(f'<path class="grain" fill="none" stroke-width=".8" d="M{bx0 + 6} {y + 3.5} q40 -1.5 70 0 t70 .5 M{bx0 + 30} {y + 7.5} q30 1.5 60 0 t66 -.5"/>')
    body.append(f'<rect class="wood2" x="{bx0 - 2}" y="{btop + 2}" width="7" height="26" rx="1"/><rect class="wood2" x="{bx1 - 5}" y="{btop + 2}" width="7" height="26" rx="1"/>')
    body.append(f'<text class="tag" x="{(bx0 + bx1) / 2}" y="{btop + 13.5}" text-anchor="middle" style="font-size:10.5px;letter-spacing:2px;fill:#3a2410;opacity:.85">SALSA</text>')
    return svg("".join(body))

# ---- 093: Fumola and Rust on the two platforms of a balance, level: the same program, weighed side by side
def thumb093():
    beam_y, xl, xr = 150, 80, 240
    body = ['<rect class="ground" x="0" y="184" width="320" height="16"/>',
            '<ellipse class="shadow" cx="160" cy="186" rx="96" ry="3.5"/>',
            # the case: a plinth, a column, the beam with a pivot, the pointer on a dial
            '<rect class="metal" x="58" y="170" width="204" height="14" rx="4"/><rect class="metalhi" x="62" y="171.5" width="196" height="2" rx="1"/>',
            f'<path class="metal" d="M148 170 L152 {beam_y + 4} L168 {beam_y + 4} L172 170 Z"/>',
            f'<rect class="metal" x="{xl - 4}" y="{beam_y - 3}" width="{xr - xl + 8}" height="7" rx="3.5"/><rect class="metalhi" x="{xl - 2}" y="{beam_y - 2}" width="{xr - xl + 4}" height="1.6" rx=".8"/>',
            f'<circle class="metal" cx="160" cy="{beam_y}" r="7"/><circle class="metalhi" cx="160" cy="{beam_y}" r="2.6"/>',
            f'<path d="M136 {beam_y - 14} A30 30 0 0 1 184 {beam_y - 14}" fill="none" class="metal2" stroke-width="1.6"/>',
            ''.join(f'<path d="M{f(160 + 27 * math.sin(math.radians(a)))} {f(beam_y + 10 - 27 * math.cos(math.radians(a)))} L{f(160 + 31 * math.sin(math.radians(a)))} {f(beam_y + 10 - 31 * math.cos(math.radians(a)))}" class="metal2" stroke-width="{1.6 if a == 0 else 1}"/>' for a in range(-40, 41, 10)),
            f'<path class="metal" d="M158.5 {beam_y - 4} L160 {beam_y - 26} L161.5 {beam_y - 4} Z"/>']
    for x, name, gear in ((xl, "Fumola", False), (xr, "Rust", True)):
        body.append(f'<rect class="metal" x="{x - 4}" y="{beam_y - 14}" width="8" height="12" rx="1.5"/>'
                    f'<rect class="metal" x="{x - 40}" y="{beam_y - 18}" width="80" height="5" rx="2.5"/><rect class="metalhi" x="{x - 38}" y="{beam_y - 17.5}" width="76" height="1.4" rx=".7"/>')
        body.append(pot(x, beam_y - 42, 64, 20, name, gear=gear) + tree(x, beam_y - 42, 96, flip=gear))
    return svg("".join(body))


# ---- 096: OCaml's camel and Rust's gears, either side of the bonsai: the same tree, two ways to grow it
def camel(tx, ty, s):
    """a two-humped camel walking right (local box about 106 x 88, feet at y 86), saddlebags of array cells"""
    g = [f'<g transform="translate({f(tx)} {f(ty)}) scale({s})">']
    # the far legs first, darker
    for x0, x1, kx in ((30, 26, 33), (78, 82, 76)):
        g.append(f'<path class="camel2" d="M{x0 - 3} 48 L{x0 + 4} 48 L{kx + 2.5} 66 L{x1 + 2.5} 84 L{x1 - 2.5} 84 L{kx - 2.5} 66 Z"/>'
                 f'<ellipse class="hoof" cx="{x1}" cy="85" rx="4" ry="1.8"/>')
    g.append('<path class="camelline" fill="none" stroke-width="1.6" stroke-linecap="round" d="M11 40 C6 46 6 52 8 58"/>'
             '<path class="camel2" d="M6.5 56 l3 0 l-1 6 z"/>')
    body = ("M10 38 C10 30 18 24 22 20 C26 6 38 4 44 18 C47 22 49 22 52 18 C56 6 68 8 70 22 C72 28 76 30 80 26 "
            "C84 20 86 12 90 9 C93 7 98 8 100 11 L105 15 C106 18 103 20 98 19 C94 18 92 21 90 25 C88 33 86 40 82 45 "
            "C80 49 77 51 74 51 C60 55 34 55 22 51 C14 49 10 44 10 38 Z")
    g.append(f'<path class="camel" d="{body}"/><path class="camelline" fill="none" stroke-width="1.1" stroke-linejoin="round" d="{body}"/>')
    g.append('<path class="camel2" opacity=".55" d="M22 47 C36 52 60 52 74 47 C70 51 60 54 46 54 C34 54 26 52 22 47 Z"/>')  # belly shade
    g.append('<path class="camel2" opacity=".5" d="M27 15 C31 8 39 8 42 16 C38 12 31 11 27 15 Z M55 15 C59 9 66 10 68 18 C64 13 59 12 55 15 Z"/>')  # hump light
    # the near legs, knees and hooves
    for x0, x1, kx in ((22, 18, 26), (72, 76, 70)):
        g.append(f'<path class="camel" d="M{x0 - 4} 46 L{x0 + 5} 46 L{kx + 3} 66 L{x1 + 2.6} 84 L{x1 - 2.6} 84 L{kx - 3} 66 Z"/>'
                 f'<path class="camelline" fill="none" stroke-width=".9" d="M{x0 - 4} 46 L{kx - 3} 66 L{x1 - 2.6} 84 M{x0 + 5} 46 L{kx + 3} 66 L{x1 + 2.6} 84"/>'
                 f'<ellipse class="camel2" cx="{kx}" cy="66" rx="3.6" ry="2.6"/><ellipse class="hoof" cx="{x1}" cy="85" rx="4.4" ry="2"/>')
    # head: eye, ear, nostril, mouth
    g.append('<circle class="eye" cx="95.5" cy="12" r="1.3"/><path class="camel2" d="M90 9 l-2.5 -4 l4 2.5 z"/>'
             '<circle class="eye" cx="103" cy="15.5" r=".6"/><path class="camelline" fill="none" stroke-width=".8" d="M99 18.6 C101 18.8 103 18.4 104.5 17"/>')
    # a blanket in OCaml's orange over the dip between the humps, striped, and saddlebags made of array cells
    g.append('<path class="ocaml" d="M40 16 C45 23 51 23 56 16 L60 34 C52 37 44 37 36 34 Z"/>'
             '<path class="stripe" fill="none" stroke-width="1.3" d="M38 27 C46 30 50 30 58 27 M37.5 31 C46 34 50 34 58.5 31"/>'
             '<path class="ocaml2" d="M36 34 C44 37 52 37 60 34 L60 36 C52 39 44 39 36 36 Z"/>')
    for i, v in enumerate((1, 3, 7)):
        g.append(f'<rect class="cellbox" x="{37 + i * 8}" y="38" width="8" height="8" stroke-width=".9"/><text class="celltxt" x="{41 + i * 8}" y="44.3" text-anchor="middle">{v}</text>')
    g.append("</g>")
    return "".join(g)

def thumb096():
    body = ['<path class="dune" d="M0 170 C40 160 70 166 110 172 C150 178 190 164 240 168 C270 170 300 162 320 166 L320 200 L0 200 Z"/>',
            '<rect class="ground" x="0" y="178" width="320" height="22"/>']
    # Rust's gears, meshing, on the right
    big = dict(cx=268, cy=112, n=12, ro=40, rr=33)
    pitch_big = (big["ro"] + big["rr"]) / 2
    tooth = 2 * math.pi * pitch_big / big["n"]
    n2 = 7; pitch_small = n2 * tooth / (2 * math.pi); ro2, rr2 = pitch_small + 3.6, pitch_small - 3.6
    ang = math.radians(118); dist = pitch_big + pitch_small
    sx, sy = big["cx"] + dist * math.cos(ang), big["cy"] + dist * math.sin(ang)
    body.append(f'<ellipse class="shadow" cx="{big["cx"]}" cy="181" rx="46" ry="3.2"/>')
    body.append(f'<path class="metal" d="M{big["cx"] - 5} {big["cy"]} L{big["cx"] - 9} 179 L{big["cx"] + 9} 179 L{big["cx"] + 5} {big["cy"]} Z"/>')
    body.append(gear_shape(big["cx"], big["cy"], big["n"], big["ro"], big["rr"], math.degrees(ang) + 180 / big["n"], spokes=5))
    body.append(gear_shape(sx, sy, n2, ro2, rr2, math.degrees(ang) + 180, spokes=3))
    body.append(f'<circle class="metalhi" cx="{big["cx"]}" cy="{big["cy"]}" r="3.4"/>')
    # the bonsai, in the middle
    body.append(pot(164, 152, 80, 22, "adapton") + tree(164, 152, 122))
    # OCaml's camel, on the left
    body.append(f'<ellipse class="shadow" cx="58" cy="181" rx="44" ry="3"/>')
    body.append(camel(6, 178 - 86 * 0.95, 0.95))
    return svg("".join(body))

# ---- 097: a derivation tree, its rules as inference bars, the bonsai beside it, kernel-checked
def thumb097():
    body = ['<rect class="ground" x="0" y="178" width="320" height="22"/>']
    # the proof tree, conclusion at the bottom: each rule a bar, its premises above, its name at the right, a bud on it
    rules = [  # (x0, x1, y, name, judgement under the bar)
        (12, 200, 164, "", "⊢ 21,536 events"),
        (14, 56, 132, "Put", "c(7) ↦ 1"),
        (70, 114, 132, "Force", "t(8)"),
        (142, 180, 132, "Signal", "c(7)"),
        (74, 110, 100, "Eval", "t(8) ⇓ 1"),
        (144, 176, 100, "Repair", "aligned"),
        (78, 106, 68, "Get", "@p ⇓ 1"),
    ]
    buds = ("c2", "c3", "c2", "c4", "c2", "c3", "c2")
    for (x0, x1, y, name, j), bud in zip(rules, buds):
        body.append(f'<line class="rule" x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke-width="1.6" stroke-linecap="round"/>')
        body.append(f'<text class="judg" x="{(x0 + x1) / 2}" y="{y + 10}" text-anchor="middle">{j}</text>')
        if name:
            body.append(f'<text class="rulelab" x="{x1 + 2.5}" y="{y + 2.5}">{name}</text>')
        bx = x0 + 3
        if name: body.append(f'<path class="{bud}" d="M{bx} {y - 0.8} L{bx + 4} {y - 8} L{bx + 8} {y - 0.8} Z"/>')
    body.append('<text class="rulelab" x="12" y="160">Top</text>')
    body.append('<text class="judg" x="92" y="58" text-anchor="middle">p ↦ @c(7)</text>')
    body.append('<text class="lean" x="12" y="28">∀ e, ⊢ e ⇓ v</text>')
    # the kernel's stamp
    body.append('<g transform="rotate(-14 172 44)"><circle class="stamp" cx="172" cy="44" r="18" stroke-width="2"/>'
                '<circle class="stamp" cx="172" cy="44" r="14.5" stroke-width=".8"/>'
                '<text class="stamptxt" x="172" y="42" text-anchor="middle" style="font-size:7px">KERNEL</text>'
                '<text class="stamptxt" x="172" y="53" text-anchor="middle" style="font-size:10px">✓</text></g>')
    # the bonsai, on the right
    body.append(pot(270, 152, 70, 22, "adapton") + tree(272, 152, 108, flip=True))
    return svg("".join(body))

# ---- 098: the bonsai bearing hazelnuts, beside a few of the editor's tiles: Adapton in Hazel
def hazelnut(x, y, s, tilt=0):
    """a hazelnut in its leafy husk, hanging from (x, y)"""
    return (f'<g transform="rotate({tilt} {f(x)} {f(y)})">'
            f'<path class="husk2" d="M{f(x)} {f(y)} l{f(-1 * s)} {f(4 * s)} l{f(2 * s)} 0 Z"/>'
            f'<ellipse class="nut" cx="{f(x)}" cy="{f(y + 9 * s)}" rx="{f(4.6 * s)}" ry="{f(5.6 * s)}"/>'
            f'<ellipse class="nut2" cx="{f(x)}" cy="{f(y + 12.8 * s)}" rx="{f(2.6 * s)}" ry="{f(1.4 * s)}" opacity=".6"/>'
            f'<ellipse class="shine" cx="{f(x - 1.6 * s)}" cy="{f(y + 7.5 * s)}" rx="{f(1 * s)}" ry="{f(2 * s)}"/>'
            f'<path class="husk" d="M{f(x - 5.5 * s)} {f(y + 5 * s)} Q{f(x - 3 * s)} {f(y + 1 * s)} {f(x)} {f(y + 3 * s)} Q{f(x + 3 * s)} {f(y + 1 * s)} {f(x + 5.5 * s)} {f(y + 5 * s)} '
            f'L{f(x + 3.5 * s)} {f(y + 6.6 * s)} L{f(x + 1.5 * s)} {f(y + 5.4 * s)} L{f(x)} {f(y + 7 * s)} L{f(x - 1.5 * s)} {f(y + 5.4 * s)} L{f(x - 3.5 * s)} {f(y + 6.6 * s)} Z"/></g>')

def thumb098():
    body = ['<rect class="ground" x="0" y="178" width="320" height="22"/>', pot(118, 152, 84, 22, "adapton"), tree(118, 152, 132)]
    for x, y, sc, t in ((84, 62, 1.0, -8), (122, 54, 1.1, 4), (150, 80, 0.95, 10), (96, 96, 1.0, -4), (136, 104, 0.9, 6), (70, 88, 0.85, -12)):
        body.append(hazelnut(x, y, sc, t))
    # tylr's tiles, the editor's ids, on the right: each a hexagon-ish chip with its id
    for i, (txt, cls, idn) in enumerate((("let x = 6", "tile", "#13"), ("fun _ -> x", "tile2", "#3"), ("(z(1), y * 2)", "tile", "#10"))):
        y0 = 60 + i * 40; x0 = 210
        body.append(f'<path class="{cls}" stroke-width="1.4" d="M{x0} {y0} L{x0 + 8} {y0 - 12} L{x0 + 92} {y0 - 12} L{x0 + 100} {y0} L{x0 + 92} {y0 + 12} L{x0 + 8} {y0 + 12} Z"/>'
                    f'<text class="tiletxt" x="{x0 + 50}" y="{y0 + 3}" text-anchor="middle">{txt}</text>'
                    f'<text class="tiletxt" x="{x0 + 104}" y="{y0 - 8}" style="font-size:7px;opacity:.7">{idn}</text>')
    return svg("".join(body))

def thumb099():
    # Gnome World's load as stacked bars (parse, MakeTerm, statics, evaluation), a hazelnut beside them
    body = ['<rect class="ground" x="0" y="178" width="320" height="22"/>', hazelnut(60, 120, 1.3, -6)]
    rows = ((1.3, 3.1, 1.6, 0.05), (0.85, 2.2, 1.5, 9.6), (0.8, 1.6, 0.5, 1.2))
    cls = ("tile", "tile2", "tile", "tile2")
    for i, row in enumerate(rows):
        x, y = 120.0, 52 + i * 38
        for j, v in enumerate(row):
            w = 180 * v / 15.0
            if w < 1: continue
            body.append(f'<rect class="{cls[j]}" x="{x:.1f}" y="{y}" width="{max(w - 2, 1):.1f}" height="24" rx="3" stroke-width="1.2"/>')
            x += w
    return svg("".join(body))

def thumb100():
    # two bookkeepings over one chain of items: on the left the chain walked item by item (DefStatics), on the right a
    # level tree over the same items (Adapton), the edited item a hazelnut, its path up the tree marked
    body = ['<rect class="ground" x="0" y="178" width="320" height="22"/>']
    for i in range(7):
        y0 = 30 + i * 20
        body.append(f'<rect class="{"tile2" if i == 2 else "tile"}" x="22" y="{y0}" width="96" height="15" rx="3" stroke-width="1.2"/>')
        if i < 6: body.append(f'<path class="tile2" stroke-width="1.4" fill="none" d="M126 {y0 + 8} q8 10 0 20"/>')
    body.append(hazelnut(14, 66, 0.9, -6))
    pts = {0: (240, 36), 1: (200, 76), 2: (280, 76), 3: (180, 116), 4: (220, 116), 5: (260, 116), 6: (300, 116)}
    for c, par in ((1, 0), (2, 0), (3, 1), (4, 1), (5, 2), (6, 2)):
        (x1, y1), (x2, y2) = pts[par], pts[c]
        body.append(f'<line class="tile2" stroke-width="{3 if c in (4, 1) else 1.4}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>')
    for c, (x, y) in pts.items():
        body.append(f'<circle class="{"tile2" if c in (0, 1, 4) else "tile"}" cx="{x}" cy="{y}" r="9" stroke-width="1.4"/>')
    body.append(hazelnut(220, 128, 1.0, 4))
    return svg("".join(body))

MAKE = {"093": thumb093, "094": thumb094, "095": thumb095, "096": thumb096, "097": thumb097, "098": thumb098, "099": thumb099, "100": thumb100}
for num in sys.argv[1:]:
    p = os.path.join(ROOT, num, "img", "thumb.svg")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(MAKE[num]())
    print(f"{p}: {os.path.getsize(p):,} bytes")
