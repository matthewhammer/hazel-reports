"""^report(75)'s illustrations: drawn here, with made-up amounts where it says so; the measured figures are in gen075.py."""
import html

E = lambda s: html.escape(str(s), quote=True)

# ---- a cloud as the page paints one (cloudArt): lobes along a flat base, lit on top, shaded beneath (a sketch of it)
def cloud(x, y, w, cls="cl", op=1.0):
    h = w * 0.5; base = y + h * 0.84; out = [f'<g opacity="{op}">']
    lobes = [(0.18, 0.30), (0.40, 0.42), (0.62, 0.36), (0.82, 0.24)]
    for t, r in lobes: out.append(f'<circle class="{cls}-sh" cx="{x + w * t:.1f}" cy="{base - h * r * 0.9:.1f}" r="{h * r:.1f}"/>')
    out.append(f'<rect class="{cls}-sh" x="{x + w * 0.12:.1f}" y="{base - h * 0.2:.1f}" width="{w * 0.76:.1f}" height="{h * 0.2:.1f}"/>')
    for t, r in lobes: out.append(f'<circle class="{cls}-lt" cx="{x + w * t - h * r * 0.1:.1f}" cy="{base - h * r * 1.05:.1f}" r="{h * r * 0.82:.1f}"/>')
    out.append('</g>'); return "".join(out)

def wrap(t, n):
    out, line = [], ""
    for w in t.split():
        if line and len(line) + 1 + len(w) > n: out.append(line); line = w
        else: line = (line + " " + w).strip()
    return out + ([line] if line else [])

def wave(x0, x1, y, amp, ph, k=0.045):
    import math
    pts = [f"{x0},{y + 60}"] + [f"{x:.1f},{y - amp * (math.sin((x + ph) * k) * 0.6 + math.sin((x + ph) * k * 0.4 + 1) * 0.8):.1f}" for x in range(int(x0), int(x1) + 1, 6)] + [f"{x1},{y + 60}"]
    return " ".join(pts)

# ---- Figure 1: the sky's layers, back to front, and what each is (an illustration; the counts are the page's own)
LAYERS = [
    ("1", "the gradient", "the whole view, its two colours mixed toward a storm’s grey by how stormy it is"),
    ("2", "the sun", "a disc, faded as a storm comes; it sinks as the camera climbs"),
    ("3", "far clouds", "190 of them, at depth 0.3: they move 0.3 of a tile as the camera moves a tile"),
    ("4", "the far hill", "a polygon, a corner every 8 pixels across the view, at depth 0.25"),
    ("5", "clouds between", "340, at depth 0.5"),
    ("6", "the nearer hill", "another polygon, at depth 0.5"),
    ("7", "the storm’s deck", "420 storm clouds at depth 0.6, drawn only while it rains"),
    ("8", "near clouds", "370, at depth 0.72, the largest"),
]
def fig_layers():
    o = ['<svg viewBox="0 0 760 392" role="img" aria-label="The sky\'s layers, back to front: a gradient, the sun, far clouds, a far hill, clouds between, a nearer hill, a storm\'s deck, near clouds; a small view composed of them at the left">',
         '<defs><linearGradient id="g75sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5fa8e0"/><stop offset="1" stop-color="#cfe9f7"/></linearGradient>',
         '<clipPath id="c75view"><rect x="16" y="44" width="360" height="210" rx="6"/></clipPath></defs>',
         '<text class="grp" x="16" y="30">a frame’s sky, composed</text>',
         '<g clip-path="url(#c75view)"><rect x="16" y="44" width="360" height="210" fill="url(#g75sky)"/>',
         '<circle cx="312" cy="88" r="17" fill="#fff6c2"/>',
         cloud(36, 70, 46, "cf", 0.7), cloud(150, 104, 40, "cf", 0.7), cloud(250, 60, 44, "cf", 0.7),
         f'<polygon points="{wave(16, 376, 204, 10, 30)}" fill="#a8c8a0"/>',
         cloud(70, 128, 72, "cf", 0.86), cloud(214, 120, 66, "cf", 0.86),
         f'<polygon points="{wave(16, 376, 228, 8, 150, 0.06)}" fill="#86b07a"/>',
         cloud(120, 160, 104, "cf", 1.0), cloud(286, 150, 96, "cf", 1.0),
         '<rect x="16" y="238" width="360" height="16" fill="#6b4a2b" opacity="0.85"/></g>',
         '<rect x="16" y="44" width="360" height="210" rx="6" fill="none" class="frame75"/>',
         '<text class="mut small" x="16" y="276">then, not ported: lightning and the birds up high (the page’s,</text>',
         '<text class="mut small" x="16" y="292">by its random numbers), then the world over it all: trees, the</text>',
         '<text class="mut small" x="16" y="308">ground, the water, houses, creatures, caves, the words</text>',
         '<text class="grp" x="400" y="30">back to front, every frame</text>']
    for i, (n, name, what) in enumerate(LAYERS):
        y = 50 + i * 42
        o.append(f'<circle class="num75" cx="410" cy="{y + 5}" r="9"/><text class="numt75" x="410" y="{y + 9}" text-anchor="middle">{n}</text>')
        o.append(f'<text class="lbl" x="426" y="{y + 9}"><tspan font-weight="700">{E(name)}</tspan></text>')
        for j, line in enumerate(wrap(what, 50)): o.append(f'<text class="mut small" x="426" y="{y + 24 + j * 13}">{E(line)}</text>')
    o.append('</svg>'); return "".join(o)

# ---- Figure 2: where a cloud is drawn, worked through (made-up amounts in the page's own formula)
def fig_place():
    span, x0, spd, par, drift, camx, s = 518.0, 120.4, 1.1, 0.5, 1200.0, 430.0, 32
    moved = x0 + drift * spd * par; wrapped = ((moved % span) + span) % span; X = wrapped - 30; x = X - camx * par; px = round(x * s)
    L, R = 40, 700; sc = (R - L) / span; at = lambda v: L + v * sc
    o = ['<svg viewBox="0 0 760 300" role="img" aria-label="A cloud\'s place across the view, worked through with made-up amounts: its start, moved by the drift at its speed and depth, wrapped round its span, less 30, less the camera at its depth">',
         '<defs><marker id="ah75" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="ahd" d="M0 0 L10 5 L0 10 z"/></marker></defs>',
         f'<text class="grp" x="{L}" y="24">one cloud of depth 0.5, across the world at its depth: a span of 896 × 0.5 + 70 = {span:g} tiles, wrapping round</text>',
         f'<line class="axis75" x1="{L}" y1="120" x2="{R}" y2="120"/>']
    for t in range(0, 519, 100):
        o.append(f'<line class="axis75" x1="{at(t):.1f}" y1="116" x2="{at(t):.1f}" y2="124"/><text class="mut small" x="{at(t):.1f}" y="138" text-anchor="middle">{t}</text>')
    o.append(f'<text class="mut small" x="{R}" y="138" text-anchor="end">{span:g}</text>')
    # the view at this depth: the camera's x times the depth, 25 tiles wide; drawn when between 2 + 1.4 w left of it and 37 right of its left edge
    vl, vr = camx * par, camx * par + 25
    o.append(f'<rect class="view75" x="{at(vl):.1f}" y="92" width="{(vr - vl) * sc:.1f}" height="56"/><text class="lbl small" x="{at(vl) + 4:.1f}" y="106">the view</text>')
    o.append(f'<line class="cull75" x1="{at(vl - 2 - 1.4 * 5):.1f}" y1="150" x2="{at(vl + 37):.1f}" y2="150"/><text class="mut small" x="{at(vl + 37) + 4:.1f}" y="154">drawn if its left edge is in here</text>')
    o.append(f'<circle class="c0" cx="{at(x0):.1f}" cy="120" r="6"/><text class="lbl small" x="{at(x0):.1f}" y="84" text-anchor="middle">starts at {x0:g}</text>')
    o.append(f'<path class="drift75" d="M{at(x0):.1f} 112 C {at(x0) + 120:.1f} 40, {R - 10:.1f} 40, {R:.1f} 100" marker-end="url(#ah75)"/>')
    o.append(f'<text class="mut small" x="{(at(x0) + R) / 2:.1f}" y="50" text-anchor="middle">the drift, {drift:g}, at its speed {spd:g} and depth {par:g}: + {drift * spd * par:g} = {moved:g}</text>')
    o.append(f'<path class="drift75" d="M{L:.1f} 100 C {L + 20:.1f} 70, {at(wrapped) - 30:.1f} 70, {at(wrapped):.1f} 110" marker-end="url(#ah75)"/>')
    o.append(f'<circle class="c1" cx="{at(wrapped):.1f}" cy="120" r="6"/><text class="lbl small" x="{at(wrapped) + 8:.1f}" y="76">round its span: {wrapped:g}</text>')
    o.append(f'<circle class="c2" cx="{at(X):.1f}" cy="120" r="6"/>')
    rows = [("its start, x", f"{x0:g} tiles", "made once from the seed"),
            ("moved by the drift", f"{x0:g} + {drift:g} × {spd:g} × {par:g} = {moved:g}", "drift grows with the wind and the clock"),
            ("wrapped round its span", f"({moved:g} mod {span:g}) = {wrapped:g}", "JavaScript’s %, twice, as the page writes it"),
            ("less 30", f"{X:g}", "so a cloud comes in from off the view"),
            ("less the camera at its depth", f"{X:g} − {camx:g} × {par:g} = {x:g} tiles", "the parallax: far clouds move less"),
            ("in the view?", f"−9 ≤ {x:g} ≤ 37: yes", "else nothing is drawn for it"),
            ("its picture’s left edge", f"round({x:g} × {s}) = {px} px", "a whole pixel, as the page rounds it")]
    for i, (a, b, c) in enumerate(rows):
        y = 186 + i * 16
        o.append(f'<text class="lbl small" x="{L}" y="{y}">{E(a)}</text><text class="mono" x="{L + 210}" y="{y}">{E(b)}</text><text class="mut small" x="{L + 470}" y="{y}">{E(c)}</text>')
    o.append('</svg>'); return "".join(o)

# ---- Figure 3: the two ways (an illustration with a frame's first numbers; the counts are the census's)
def fig_ways(census):
    n_shapes, n_nums = census["shapes"], census["numbers"]
    o = ['<svg viewBox="0 0 760 456" role="img" aria-label="The two ways side by side: Hazel gives a list of shapes, which crosses to the page as an array of objects and is painted; or Hazel\'s action writes numbers into the page\'s Float32Array, which the page replays">',
         '<defs><marker id="ah75b" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="ahd" d="M0 0 L10 5 L0 10 z"/></marker></defs>',
         '<text class="grp" x="16" y="24">the display list: Hazel gives the shapes; they cross to the page as objects; the page paints them</text>']
    def box(x, y, w, h, cls, t1, t2=""):
        return (f'<rect class="fb {cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/><text class="lbl small" x="{x + 8}" y="{y + 18}">{t1}</text>'
                + (f'<text class="mut small" x="{x + 8}" y="{y + 34}">{t2}</text>' if t2 else ""))
    arr = lambda x1, y1, x2, y2: f'<line class="arrow" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" marker-end="url(#ah75b)"/>'
    o.append(box(16, 38, 150, 46, "fcomp", "Sky.shapes(view, sky)", "compiled Hazel"))
    o.append(arr(168, 61, 192, 61))
    o.append(box(196, 38, 196, 46, "fcomp", "a list of shapes, made in Hazel", f"{n_shapes} this frame, each an object"))
    o.append(arr(394, 61, 418, 61))
    o.append(box(422, 38, 140, 46, "fcross", "the converters", "Hazel’s value → the page’s"))
    o.append(arr(564, 61, 588, 61))
    o.append(box(592, 38, 152, 46, "fpage", "skyPaintList(list)", "the page: a switch on tag"))
    items = ['{tag: "Gradient", value: {top: {r: 95, g: 168, b: 224}, bottom: {r: 207, g: 233, b: 247}}}',
             '{tag: "Disc", value: {x: 656, y: 396.8, rad: 44.8, fill: {r: 255, g: 246, b: 194}, alpha: 1}}',
             '{tag: "CloudAt", value: {shape: 2, w: 4, storm: false, x: 557, y: 210, alpha: 0.7}}',
             '…',
             '{tag: "Polygon", value: {fill: {r: 168, g: 200, b: 160}, pts: [0, 450, 0, 392.6, 8, 391.9, … 208 numbers]}}',
             '…']
    for i, t in enumerate(items): o.append(f'<text class="mono" x="40" y="{108 + i * 15}">{E(t)}</text>')
    o.append('<text class="mut small" x="40" y="204">made each frame: the list’s cells and a record for each shape in Hazel, then the page’s array and objects</text>')
    o.append('<text class="grp" x="16" y="244">the command buffer: Hazel’s action writes the same as numbers into the page’s own array; the page replays them</text>')
    o.append(box(16, 258, 190, 46, "fcomp", "Sky.paint(view, sky, buf, at)", "compiled Hazel, an action"))
    o.append(arr(208, 281, 232, 281))
    o.append(f'<text class="lbl small" x="238" y="278">writes into buf, a Float32Array the page made once, from at[0] on:</text>')
    o.append(f'<text class="mut small" x="238" y="294">{n_nums} numbers this frame; at[0] is left at the end, where the page stops reading</text>')
    nums = [("1", "op"), ("95", ""), ("168", ""), ("224", ""), ("207", ""), ("233", ""), ("247", ""), ("2", "op"), ("656", ""), ("396.8", ""), ("44.8", ""), ("255", ""), ("246", ""), ("194", ""), ("1", ""),
            ("3", "op"), ("2", ""), ("4", ""), ("0", ""), ("557", ""), ("210", ""), ("0.7", ""), ("3", "op"), ("…", "")]
    x = 16
    for v, k in nums:
        w = 12 + 6.6 * len(v)
        o.append(f'<rect class="{"cell me" if k == "op" else "cell"}" x="{x:.1f}" y="312" width="{w:.1f}" height="22"/><text class="mono" x="{x + w / 2:.1f}" y="327" text-anchor="middle">{E(v)}</text>')
        x += w + 2
    o.append('<text class="mut small" x="16" y="352">the gradient: 1, then its two colours · the sun: 2, x, y, radius, colour, opacity · a cloud’s picture: 3, shape,</text>')
    o.append('<text class="mut small" x="16" y="367">width, stormy (1 or 0), x, y, opacity · a hill: 4, its colour, its corners’ count, then x and y of each</text>')
    o.append(arr(380, 372, 380, 386))
    o.append(box(290, 388, 200, 40, "fpage", "skyPaintBuf(buf, at[0])", "the page: a switch on each code"))
    o.append('<text class="mut small" x="16" y="446">made each frame: nothing; each number stored as a 32-bit float, as the canvas takes a point or an opacity anyway</text>')
    o.append('</svg>'); return "".join(o)

EXTRA = """
  svg text.mono { fill: var(--ink); } svg .cf-sh { fill: #b9c8db; } svg .cf-lt { fill: #ffffff; } svg .frame75 { stroke: var(--line); stroke-width: 1.5; }
  svg .num75 { fill: var(--fcomp); } svg .numt75 { fill: var(--paper); font: 700 11px system-ui, sans-serif; }
  svg .axis75 { stroke: var(--muted); stroke-width: 1.4; } svg .view75 { fill: var(--w); fill-opacity: 0.12; stroke: var(--w); stroke-width: 1.5; }
  svg .cull75 { stroke: var(--awake); stroke-width: 3; stroke-dasharray: 5 3; } svg .drift75 { fill: none; stroke: var(--muted); stroke-width: 1.6; }
  svg .c0 { fill: var(--muted); } svg .c1 { fill: var(--fcomp); } svg .c2 { fill: var(--awake); }
  .pics75 { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 8px; } .pics75 figure { margin: 0; }
  .pics75 img { width: 100%; height: auto; border: 1px solid var(--line); border-radius: 6px; display: block; } .pics75 figcaption { font-size: 0.85em; color: var(--muted); }
  svg .bar-list { fill: var(--fcomp); } svg .bar-act { fill: var(--awake); } svg .bar-paint { fill: var(--fpage); } svg .bar-raster { fill: var(--sand); }
  svg .bar-cross { fill: var(--fcross); } svg .bar-rt { fill: var(--frt); } svg .bar-gc { fill: var(--fgc); } svg .bar-native { fill: var(--sand); } svg .bar-other { fill: var(--muted); opacity: 0.5; }
  svg .floor75 { stroke: var(--frt); stroke-width: 1.5; stroke-dasharray: 4 3; }
  table.nums td .x { color: var(--muted); font-size: 0.88em; white-space: nowrap; }
"""
