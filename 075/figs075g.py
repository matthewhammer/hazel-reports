"""^report(75) part two's illustrations, the ground: drawn here in the page's own formulas (groundCol, groundLayerJS) at a tile of
32 pixels, enlarged; the tiles' places are made up where it says so. The measured figures are in gen075.py."""
import html, math

E = lambda s: html.escape(str(s), quote=True)
jround = lambda x: math.floor(x + 0.5)   # (JavaScript's Math.round)

# ---- the page's colours (world/app.js: BANDS, bandAt, HUE, groundCol), the same arithmetic
BANDS = [(0, (161, 98, 7)), (6, (146, 64, 14)), (14, (124, 45, 18)), (26, (91, 33, 18)), (50, (64, 23, 14)), (90, (42, 16, 10))]
HUE = {2: (154, 74, 44), 3: (191, 144, 80), 4: (184, 102, 44), 5: (94, 74, 62), 6: (185, 174, 148), 7: (119, 112, 111)}
KIND = {1: "soil", 2: "clay", 3: "sand", 4: "sandstone", 5: "shale", 6: "limestone", 7: "granite"}
def mix(a, b, f): return tuple(jround(v + (b[i] - v) * f) for i, v in enumerate(a))
def band(d):
    d = max(0, d)
    for k in range(1, len(BANDS)):
        if d <= BANDS[k][0]: (d0, a), (d1, b) = BANDS[k - 1], BANDS[k]; return mix(a, b, (d - d0) / (d1 - d0))
    return BANDS[-1][1]
def ground_col(m, d):
    b = band(d)
    return b if m == 1 else mix(mix(HUE[m], b, 0.3), (20, 10, 5), min(0.5, max(0, d) / 110))
hexc = lambda c: "#%02x%02x%02x" % c

S = 32   # (a tile's pixels, as the check's view has it)
def tile_marks(m, c, r):
    """the rectangles groundLayerJS adds to its three paths for a flat tile at (c, r), relative to the tile's corner, as (path, x, y, w, h)"""
    s = S; sp = max(1, s * 0.08); h = (c * 73 + r * 151) % 97; out = []
    out.append((0, s * (0.15 + (h % 5) * 0.03), s * 0.3, sp, sp)); out.append((0, s * 0.65, s * (0.6 + (h % 3) * 0.08), sp, sp))
    if m == 3: out += [(1, s * 0.4, s * 0.15, sp * 1.3, sp), (0, s * 0.8, s * 0.45, sp * 1.2, sp * 1.2), (1, s * 0.25, s * 0.75, sp, sp)]
    elif m == 4: out.append((1, 0, s * (0.2 + (h % 6) * 0.1), s, max(1, s * 0.04)))
    elif m == 5: out += [(2, 0, s * 0.35, s, max(1, s * 0.035)), (2, 0, s * 0.72, s, max(1, s * 0.035))]
    elif m == 6: out += [(1, s * 0.5, s * 0.2, sp, sp), (1, s * 0.3, s * 0.62, sp * 1.5, sp * 0.6)]
    elif m == 7: out += [(1, s * 0.3, s * 0.15, sp, sp), (1, s * 0.75, s * 0.5, sp, sp), (0, s * 0.45, s * 0.8, sp, sp)]
    return h, out
PATHC = ["#000000", "#ffe8c8", "#000000"]; PATHO = [0.12, 0.1, 0.14]

# ---- Figure: one tile at a time (an illustration at 32 pixels a tile, drawn three times as large; the places made up)
def fig_tile():
    Z = 3.0; T = S * Z
    tiles = [(1, 211, 101, 4, 0), (3, 212, 101, 4, 0), (4, 213, 101, 9, 0), (5, 214, 101, 30, 0), (7, 215, 101, 60, 0), (2, 216, 100, 2, 1)]
    o = ['<svg viewBox="0 0 760 {H}" role="img" aria-label="Six tiles of ground as the page draws them, three times as large: each filled in its kind\'s colour at its depth, two dark flecks placed by a hash of where it is, its kind\'s own marks, and a slope\'s tile a triangle with its diagonal drawn faintly">',
         '<text class="grp" x="16" y="24">six tiles, as the page draws each (at 32 pixels a tile, here three times as large)</text>']
    x0, y0 = 16, 48
    for j, (m, c, r, d, slope) in enumerate(tiles):
        x = x0 + j * (T + 26); y = y0; col = ground_col(m, d)
        if slope:
            o.append(f'<rect x="{x}" y="{y}" width="{T}" height="{T}" fill="none" class="frame75" stroke-dasharray="3 3"/>')
            o.append(f'<polygon points="{x},{y + T} {x + T},{y} {x + T},{y + T}" fill="{hexc(col)}"/>')
            o.append(f'<line x1="{x}" y1="{y + T}" x2="{x + T}" y2="{y}" stroke="#000" stroke-opacity="0.35" stroke-width="{Z}"/>')
        else:
            o.append(f'<rect x="{x}" y="{y}" width="{T}" height="{T}" fill="{hexc(col)}"/>')
            h, marks = tile_marks(m, c, r)
            for p, mx, my, mw, mh in marks:
                # (the flecks shown darker than the page's faint ones, so they can be seen here; their places and sizes are the page's)
                o.append(f'<rect x="{x + mx * Z:.1f}" y="{y + my * Z:.1f}" width="{mw * Z:.1f}" height="{mh * Z:.1f}" fill="{PATHC[p]}" fill-opacity="{min(0.85, PATHO[p] * 5):.2f}"/>')
        o.append(f'<text class="lbl small" x="{x}" y="{y + T + 16}"><tspan font-weight="700">{E(KIND[m])}</tspan>{", a slope" if slope else ""}</text>')
        o.append(f'<text class="mut small" x="{x}" y="{y + T + 30}">{d} rows down</text>')
        o.append(f'<text class="mono small" x="{x}" y="{y + T + 44}">{hexc(col)}</text>')
        if not slope: o.append(f'<text class="mut small" x="{x}" y="{y + T + 58}">h = {tile_marks(m, c, r)[0]}</text>')
    y = y0 + T + 84
    notes = [
        ("1", "its colour", "by its kind and how far under the land as the world was made it is: the earth’s bands (golden near the top, dark red-brown by 90 rows), a kind’s own hue mixed three tenths of the way to them, darker still with depth; the page keeps each colour’s text once made (groundCol)"),
        ("2", "the fill", "fillRect over the tile and half a pixel more, so tiles leave no seam"),
        ("3", "two dark flecks", "placed by a hash of where the tile is, h = (73 c + 151 r) mod 97: one across by h mod 5, one down by h mod 3"),
        ("4", "its kind’s marks", "sand, light and dark grains; sandstone, a light band down by h mod 6; shale, two dark lines; limestone, light spots; granite, light and dark specks; soil and clay, none"),
        ("5", "into three paths", "every fleck and mark is a rectangle added to one of three paths (dark, light, the lines), each filled once at the end in its faint colour (12%, 10%, 14%): three fills a frame, not hundreds"),
        ("6", "a slope’s tile", "where the land steps by a tile: a triangle under its diagonal, and the diagonal drawn faintly; no flecks"),
    ]
    for r in range(0, len(notes), 2):   # (a row of two notes as tall as its longer one)
        pair = notes[r:r + 2]; rows = max(len(wrap(w, 56)) for _, _, w in pair)
        for j, (n, name, what) in enumerate(pair):
            cx = 16 + j * 372; cy = y
            o.append(f'<circle class="num75" cx="{cx + 9}" cy="{cy + 5}" r="9"/><text class="numt75" x="{cx + 9}" y="{cy + 9}" text-anchor="middle">{n}</text>')
            o.append(f'<text class="lbl" x="{cx + 25}" y="{cy + 9}"><tspan font-weight="700">{E(name)}</tspan></text>')
            for k, line in enumerate(wrap(what, 56)): o.append(f'<text class="mut small" x="{cx + 25}" y="{cy + 24 + k * 13}">{E(line)}</text>')
        y += 24 + rows * 13 + 14
    o.append('</svg>'); return "".join(o).replace("{H}", str(y))

def wrap(t, n):
    out, line = [], ""
    for w in t.split():
        if line and len(line) + 1 + len(w) > n: out.append(line); line = w
        else: line = (line + " " + w).strip()
    return out + ([line] if line else [])

# ---- Figure: the world's arrays into the action, its numbers out, the page's replay (an illustration; one tile's numbers real)
def fig_flow(census):
    c, r, m, d = 212, 101, 3, 4
    col = ground_col(m, d); key = col[0] * 65536 + col[1] * 256 + col[2]; h, marks = tile_marks(m, c, r)
    x, y = c * S, r * S
    nums = [("1", "fill"), (f"{key}", "colour")] + [("5", "fillRect"), (f"{x}", "x"), (f"{y}", "y"), ("32.5", "w"), ("32.5", "h")]
    for p, mx, my, mw, mh in marks[:2]: nums += [("12", "rect"), (str(p), "path"), (f"{x + mx:g}", "x"), (f"{y + my:g}", "y"), (f"{mw:g}", "w"), (f"{mh:g}", "h")]
    o = ['<svg viewBox="0 0 760 470" role="img" aria-label="The world\'s arrays handed to Ground.paint as they are; the action reads each tile in view and writes the canvas\'s calls as numbers into a Float32Array; the page\'s replayCalls reads them back and calls the canvas">',
         '<text class="grp" x="16" y="24">the page’s arrays, handed over as they are</text>']
    arrs = [("mat", "Uint8Array, 896 × 208", "what is in each tile: 0 air, 1 to 7 the grounds, 8 masonry, 9 timber", "0 0 0 1 1 3 3 2 …"),
            ("shape", "Uint8Array, 896 × 208", "a slope’s tile: 1 or 2; else 0", "0 0 0 1 0 0 0 0 …"),
            ("surf", "Int32Array, 896", "the land’s top row as made: the page’s Int16Array surf0, copied at each call", "100 100 99 99 …"),
            ("cols", "Int32Array, 8 × 256", "the colours, made once by Ground.colours", "… 10511366 …")]
    for i, (n, ty, what, eg) in enumerate(arrs):
        yy = 40 + i * 46
        o.append(f'<rect class="view75" x="16" y="{yy}" width="226" height="38" rx="5"/><text class="lbl small" x="24" y="{yy + 15}"><tspan font-weight="700">{n}</tspan> · {E(ty)}</text><text class="mono small" x="24" y="{yy + 31}">{E(eg)}</text>')
        o.append(f'<text class="mut small" x="250" y="{yy + 23}">{E(what)}</text>')
    o.append('<path class="drift75" d="M 128 226 L 128 250" marker-end="url(#ah)"/>')
    o.append('<rect x="16" y="254" width="728" height="88" rx="6" fill="none" class="frame75"/>')
    o.append('<text class="lbl" x="28" y="274"><tspan font-weight="700">Ground.paint</tspan>, an action, compiled in hazel-jit’s action mode: for each row r0 to r1, each column c0 to c1</text>')
    steps = ["m ← mat[r·896 + c]; not ground (0, 8, 9): nothing", "d = r − surf[c]; its colour ← cols[m·256 + d kept to 0…255]; sk ← shape[i]",
             "write the colour, then a slope’s 12 path calls, or the fill and its flecks; move the cursor on past them"]
    for i, t in enumerate(steps): o.append(f'<text class="mono small" x="40" y="{294 + i * 16}">{E(t)}</text>')
    o.append('<path class="drift75" d="M 128 342 L 128 362" marker-end="url(#ah)"/>')
    o.append(f'<text class="lbl small" x="16" y="378">the command buffer, a Float32Array: one tile of sand, ({c}, {r}), its first {len(nums)} numbers (h = {h})</text>')
    bx = 16
    for v, lab in nums:
        w = max(28, 7.2 * len(v) + 10)
        if bx + w > 744: break
        o.append(f'<rect class="view75" x="{bx:.1f}" y="386" width="{w:.1f}" height="22"/><text class="mono small" x="{bx + w / 2:.1f}" y="401" text-anchor="middle">{E(v)}</text><text class="mut small" x="{bx + w / 2:.1f}" y="422" text-anchor="middle">{E(lab)}</text>')
        bx += w + 2
    n0 = census.get("numbers") if census else None
    o.append(f'<text class="mut small" x="16" y="446">then replayCalls: a switch on each call’s number, the canvas called with the numbers after it; {f"{n0:,} numbers" if n0 else "the numbers"} for a frame on the land</text>')
    o.append('<text class="mut small" x="16" y="462">(the colour’s text made once and kept; three paths made a frame, as the page’s own ground makes them)</text>')
    o.append('</svg>'); return "".join(o)
