"""^report(75) section 8's illustration: one call of Sky.hz's cx beside the page's own line (Matthew, 2026-11-30, of "Over half of
the compiled code's time is in one small function": "which function?", then "please add these details to the report ... as a new
section"). The code is the page's (world/app.js, drawSkyClouds) and hazel-jit's (the sky-frames job's profiles/sky-compiled-*.js,
Hazel trial/915-cells-speed 1b6ff6fef0), its names shortened and each guarded field read written o·f."""
import html

E = lambda s: html.escape(str(s), quote=True)

def fig_cx(calls_storm, calls_land, ns_call):
    o = ['<svg viewBox="0 0 760 520" role="img" aria-label="One call of cx: the page\'s JavaScript works out where a cloud is inline in its loop, with plain field reads and JavaScript\'s remainder; '
         'the compiled cx counts a step, reads nine fields each behind a guard, and calls float_mod twice through the builtins\' table, which makes a pair for each call">',
         '<text class="grp" x="16" y="22">one cloud, one frame: where it is across the view</text>']
    # the page's line
    o.append('<text class="lbl small" x="16" y="48"><tspan font-weight="700">the page’s JavaScript</tspan> (world/app.js, drawSkyClouds): inline in its loop over a depth’s clouds</text>')
    o.append('<rect x="16" y="56" width="728" height="58" rx="6" fill="none" class="frame75"/>')
    for i, t in enumerate(["for (const cl of list) { const D = cl.D,",
                           "  X = ((cl.X + drift * cl.spd * D.par) % cl.spanX + cl.spanX) % cl.spanX - 30,",
                           "  x = X - camX * D.par, y = cl.Y - camY * D.par; …"]):
        o.append(f'<text class="mono" style="white-space:pre" x="28" y="{74 + i * 15}">{E(t)}</text>')
    o.append('<text class="mut small" x="16" y="132">plain field reads (drift and camX are the function’s own); % is JavaScript’s own remainder; no call</text>')
    # the compiled cx
    o.append('<text class="lbl small" x="16" y="166"><tspan font-weight="700">Sky.hz’s cx</tspan>, as hazel-jit compiles it (names shortened; o·f is a guarded field read, below)</text>')
    o.append('<rect x="16" y="174" width="728" height="168" rx="6" fill="none" class="frame75"/>')
    lines = [("cx = (v, c) => {", None),
             ("  if (--$R.fuel < 0 || …) $R.out();", 1),
             ("  return $R.c2($R.b[\"float_mod\"],", 3),
             ("           $R.c2($R.b[\"float_mod\"],", 3),
             ("             c·x + v·drift * c·spd * c·par,", 2),
             ("             c·span)", 2),
             ("           + c·span,", 2),
             ("           c·span)", 2),
             ("         - 30 - v·x * c·par;", 2),
             ("}", None)]
    cls = {1: "bar-rt", 2: "bar-cross", 3: "bar-gc"}
    for i, (t, k) in enumerate(lines):
        y = 192 + i * 15
        if k: o.append(f'<rect class="{cls[k]}" x="22" y="{y - 10}" width="4" height="13"/>')
        o.append(f'<text class="mono" style="white-space:pre" x="34" y="{y}">{E(t)}</text>')
    notes = [(1, "bar-rt", "a step counted, every call", 206),
             (2, "bar-gc", "float_mod twice, through the builtins’ table", 228),
             (3, "bar-cross", "nine field reads: c.x, v.drift, c.spd, c.par twice, c.span three times, v.x; each behind its guard", 266)]
    for n, c, t, y in notes:
        o.append(f'<circle class="num75" cx="{404}" cy="{y - 4}" r="8"/><text class="numt75" x="404" y="{y}" text-anchor="middle">{n}</text>')
        words, line, out = t.split(), "", []
        for w in words:
            if line and len(line) + 1 + len(w) > 46: out.append(line); line = w
            else: line = (line + " " + w).strip()
        out.append(line)
        for j, l in enumerate(out): o.append(f'<text class="mut small" x="418" y="{y + j * 14}">{E(l)}</text>')
    # what o·f and $R.c2 are
    o.append('<text class="lbl small" x="16" y="368"><tspan font-weight="700">what each part is</tspan> (Hazel’s runtime, $R, and the compiled code’s own guard)</text>')
    o.append('<rect x="16" y="376" width="728" height="84" rx="6" fill="none" class="frame75"/>')
    for i, (t, k) in enumerate([("o·f  =  (o !== null && typeof o === \"object\" && o[\"f\"] !== undefined", 2),
                                ("          && o.$h === undefined ? o[\"f\"] : $R.dot(o, \"f\"))", 2),
                                ("$R.c2(f, a, b) { const d = f.$d; return d !== undefined ? d(a, b) : f([a, b]); }", 3),
                                ("float_mod: ([a, b]) => a % b", 3)]):
        y = 394 + i * 17
        o.append(f'<rect class="{cls[k]}" x="22" y="{y - 10}" width="4" height="13"/><text class="mono" style="white-space:pre" x="34" y="{y}">{E(t)}</text>')
    o.append('<text class="mut small" x="250" y="445">float_mod has no direct entry ($d): each call goes by f([a, b]), a new pair</text>')
    o.append(f'<text class="mut small" x="16" y="484">a frame: cx called {calls_storm:,} times in a storm (every fair cloud in its depth’s pass, and the storm’s deck), {calls_land:,} on the land;</text>')
    o.append(f'<text class="mut small" x="16" y="500">its own samples in the profiles of section 7, about {ns_call:.0f} ns a call; the page’s line has no call of its own to count</text>')
    o.append('</svg>')
    return "".join(o)
