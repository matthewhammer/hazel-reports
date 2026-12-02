"""^report(81)'s figures, drawn at the top of each item's card by gen081.py (FIGS[item id] = [(html, caption, wide)]).
Inline SVG in the series' colours (CSS variables, so both themes), with figs037's helpers. Every number is from the source
its caption names: a file in 081/data/ (git, npm and GitHub read 2026-12-02), or a report in this series."""
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "037", "drivers"))
from figs037 import svg, text  # noqa: E402

DATA = os.path.join(HERE, "..", "data")
load = lambda f: json.load(open(os.path.join(DATA, f)))


def fig_share():
    """Gnome world's Hazel share by release, from world/hazel-share.json at each release (081/data/share-history.json)"""
    rows = load("share-history.json")
    vs = [int(r["version"].split(".")[2]) for r in rows]
    W, L, R, T, B = 760, 46, 24, 34, 40
    H = 250
    v0, v1, y0, y1 = vs[0], vs[-1], 0.45, 0.70
    X = lambda v: L + (v - v0) / (v1 - v0) * (W - L - R)
    Y = lambda s: (H - B) - (s - y0) / (y1 - y0) * (H - B - T)
    o = [text(8, 16, "Gnome world: the share of its code that is Hazel, by release (Hazel's characters over Hazel's and the JavaScript with no Hazel counterpart)", 12, "start", "var(--muted)")]
    for s in (0.5, 0.55, 0.6, 0.65, 0.7):
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(s):.1f}" y2="{Y(s):.1f}" stroke="var(--line)"/>')
        o.append(text(L - 6, Y(s) + 4, f"{round(s * 100)}%", 10.5, "end", "var(--muted)"))
    for v in range(240, v1 + 1, 20):
        o.append(text(X(v), H - B + 16, f"0.0.{v}", 10, "middle", "var(--muted)"))
    pts = " ".join(f"{X(v):.1f},{Y(r['share']):.1f}" for v, r in zip(vs, rows))
    o.append(f'<polyline points="{pts}" fill="none" stroke="var(--accent)" stroke-width="2.2"/>')
    for v, r in zip(vs, rows):
        o.append(f'<circle cx="{X(v):.1f}" cy="{Y(r["share"]):.1f}" r="2.6" fill="var(--accent)"><title>{r["version"]} ({r["at"][:10]}): {r["share"] * 100:.1f}% Hazel</title></circle>')
    a, z = rows[0], rows[-1]
    o.append(text(X(vs[0]) + 4, Y(a["share"]) + 18, f"{a['version']} ({a['at'][5:10]}): {a['share'] * 100:.0f}%", 11, "start", "var(--ink)"))
    o.append(text(X(vs[-1]) - 4, Y(z["share"]) - 10, f"{z['version']} (today): {z['share'] * 100:.0f}%", 11, "end", "var(--ink)"))
    return svg(W, H, f"Gnome world's Hazel share rose from {a['share'] * 100:.0f}% at {a['version']} to {z['share'] * 100:.0f}% at {z['version']}", o)


def fig_commits():
    """the stack's branches, commits a day (no merges) since 11-26 noon (081/data/branch-commits.json)"""
    c = load("branch-commits.json")
    days = [f"2026-{m:02d}-{d:02d}" for m, d in ((11, 26), (11, 27), (11, 28), (11, 29), (11, 30), (12, 1), (12, 2))]
    names = (("cells-and-actions", "#2873 cells-and-actions", "var(--good)"), ("hazel-jit", "#2859 hazel-jit", "var(--accent)"), ("hazeljs", "#2857 hazeljs", "var(--accent2)"))
    W, L, R, T, B = 700, 34, 16, 40, 34
    H = 210
    top = 10
    Y = lambda v: (H - B) - v / top * (H - B - T)
    gw = (W - L - R) / len(days)
    bw = gw / 4
    o = [text(8, 16, "Commits a day on the three stacked branches (merges left out; a commit on a lower branch shows again above it)", 12, "start", "var(--muted)")]
    x = L
    for _, lab, col in names:
        o.append(f'<rect x="{x}" y="24" width="10" height="10" fill="{col}"/>'); o.append(text(x + 14, 33, lab, 11, "start", "var(--ink)")); x += 20 + 6.6 * len(lab)
    for v in (0, 5, 10):
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="var(--line)"/>'); o.append(text(L - 6, Y(v) + 4, str(v), 10.5, "end", "var(--muted)"))
    for i, d in enumerate(days):
        for j, (k, _, col) in enumerate(names):
            v = c.get(k, {}).get(d, 0)
            if v:
                x = L + i * gw + (j + 0.5) * bw
                o.append(f'<rect x="{x:.1f}" y="{Y(v):.1f}" width="{bw - 2:.1f}" height="{Y(0) - Y(v):.1f}" rx="2" fill="{col}"><title>{k} {d}: {v}</title></rect>')
                o.append(text(x + bw / 2 - 1, Y(v) - 3, str(v), 9.5, "middle", "var(--ink)"))
        o.append(text(L + (i + 0.5) * gw, H - B + 16, d[5:], 10, "middle", "var(--muted)"))
    return svg(W, H, "Commits a day on cells-and-actions, hazel-jit and hazeljs since 11-26", o)


def fig_stack():
    """the PRs, as stacked: dev at the bottom (gh pr list, 2026-12-02)"""
    W, H = 760, 230
    o = []
    box = lambda x, y, w, t1, t2, col: [f'<rect x="{x}" y="{y}" width="{w}" height="44" rx="7" fill="var(--paper)" stroke="{col}" stroke-width="2"/>',
                                        text(x + w / 2, y + 19, t1, 12.5, "middle", "var(--ink)"), text(x + w / 2, y + 35, t2, 10.5, "middle", "var(--muted)")]
    arrow = lambda x1, y1, x2, y2, col: f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="1.8" marker-end="url(#ah)"/>'
    o.append('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--muted)"/></marker></defs>')
    o += box(30, 170, 140, "dev", "hazelgrove/hazel", "var(--muted)")
    o += box(220, 170, 200, "#2873 cells-and-actions", "into dev · CI green", "var(--good)")
    o += box(220, 95, 200, "#2859 hazel-jit", "into #2873 · CI green", "var(--accent)")
    o += box(220, 20, 200, "#2857 hazeljs (draft)", "into #2859 · CI green", "var(--accent2)")
    o += box(480, 95, 250, "#2872 hazel-jit-probes (John)", "into hazel-jit", "var(--warn)")
    o += box(480, 20, 250, "#2875 call-callback", "merged into hazeljs, 12-02", "var(--good)")
    o += box(480, 170, 250, "#2870 LabeledTuple, linear", "into dev · CI green", "var(--good)")
    o.append(arrow(220, 192, 172, 192, "var(--muted)"))
    o.append(arrow(320, 139, 320, 168, "var(--muted)"))
    o.append(arrow(320, 64, 320, 93, "var(--muted)"))
    o.append(arrow(480, 117, 422, 117, "var(--muted)"))
    o.append(arrow(480, 42, 422, 42, "var(--muted)"))
    o.append(f'<path d="M 605 214 C 605 226, 100 228, 100 216" fill="none" stroke="var(--muted)" stroke-width="1.8" marker-end="url(#ah)"/>')
    return svg(W, H, "The PRs as stacked: #2873 into dev, #2859 into #2873, #2857 into #2859; John's #2872 into hazel-jit; #2875 merged into hazeljs; #2870 into dev", o)


def fig_npm():
    """npm view hazeljs time --json (081/data/npm-time.json, read 2026-12-02)"""
    t = load("npm-time.json")
    pub = sorted([(v, d[:10]) for v, d in t.items() if v[0].isdigit() and "stage" not in v], key=lambda r: [int(x) for x in r[0].split(".")])
    d0 = dt.date(2026, 11, 14)
    day = lambda s: (dt.date.fromisoformat(s) - d0).days
    W, L, R, T = 760, 24, 24, 30
    H, base, n = 150, 100, 19
    X = lambda k: L + k / (n - 1) * (W - L - R)
    o = [text(8, 16, "hazeljs on npm, by day", 12, "start", "var(--muted)"), f'<line x1="{L}" x2="{W - R}" y1="{base}" y2="{base}" stroke="var(--muted)"/>']
    for k in range(0, n, 2):
        d = d0 + dt.timedelta(days=k)
        o.append(text(X(k), base + 18, d.strftime("%m-%d"), 10, "middle", "var(--muted)"))
    for k, lab in ((day("2026-11-27"), "last meeting, 11-27"), (day("2026-12-02"), "today")):
        o.append(f'<line x1="{X(k):.1f}" x2="{X(k):.1f}" y1="{T + 8}" y2="{base}" stroke="var(--warn)" stroke-dasharray="4 3"/>'); o.append(text(X(k), T + 2, lab, 10.5, "middle", "var(--warn)"))
    for v, d in pub:
        k = day(d)
        if k < 0: continue
        o.append(f'<circle cx="{X(k):.1f}" cy="{base - 12}" r="6" fill="var(--accent)"><title>{v}, {d}</title></circle>')
        o.append(text(X(k), base - 24, v, 10, "middle", "var(--ink)"))
    o.append(text(L, base + 40, "Since the last meeting: 0.0.15 (11-29) and 0.0.16 (11-30). call and callback (#2875, merged 12-02) are in the hazeljs branch, not yet on npm.", 11, "start", "var(--muted)"))
    return svg(W, H, "hazeljs on npm: 0.0.14 on 11-25, 0.0.15 on 11-29, 0.0.16 on 11-30", o)


def fig_bars():
    """each bar's Hazel and JavaScript, from world/hazel-share.json at 0.0.312 (081/data/bars.json)"""
    b = load("bars.json")
    order = (("rules", "🧠 the rules"), ("update", "🔁 the update"), ("bot", "🏃 the speed run's bot"), ("drawing", "🎨 the drawing"), ("making", "🌍 making the world"),
             ("page", "🖱️ the page"), ("checks", "💾 saves and checks"), ("helpers", "🧰 helpers"), ("glue", "🔌 calling Hazel (goal 0)"))
    W, L, R, T = 760, 190, 150, 30
    rh = 22
    H = T + rh * len(order) + 30
    mx = max(v["hazel"] + v["js"] for v in b.values())
    X = lambda v: v / mx * (W - L - R)
    o = [text(8, 16, "Each bar: Hazel (filled) and the JavaScript left (light), in characters", 12, "start", "var(--muted)")]
    for i, (k, lab) in enumerate(order):
        v = b.get(k, {"hazel": 0, "js": 0}); y = T + i * rh
        hz, js = v["hazel"], v["js"]; pct = hz / (hz + js) if hz + js else 0
        o.append(text(L - 8, y + 14, lab, 11.5, "end", "var(--ink)"))
        if hz: o.append(f'<rect x="{L}" y="{y + 3}" width="{X(hz):.1f}" height="15" fill="var(--accent)"><title>{lab}: {hz / 1000:.1f}k Hazel</title></rect>')
        if js: o.append(f'<rect x="{L + X(hz):.1f}" y="{y + 3}" width="{X(js):.1f}" height="15" fill="var(--line)" stroke="var(--muted)" stroke-width="0.6"><title>{lab}: {js / 1000:.1f}k JS</title></rect>')
        o.append(text(L + X(hz + js) + 6, y + 14, f"{pct * 100:.0f}% · {hz / 1000:.0f}k / {js / 1000:.0f}k", 10.5, "start", "var(--muted)"))
    return svg(W, H, "Each bar's Hazel and JavaScript in Gnome world 0.0.312", o)


FIGS = {
    "bar-rules": [(fig_bars(), "Gnome world 0.0.312's world/hazel-share.json, each part's category as the HUD's 🌰 bubble counts it (081/data/bars.json): Hazel's characters, and the base JavaScript by category. All the code running: 67% Hazel.", True)],
    "tour-jit": [(fig_commits(), "The stack's branches on hazelgrove/hazel, <code>git log --no-merges --since=2026-11-26T12:00 origin/&lt;branch&gt;</code>, fetched 2026-12-02 (081/data/branch-commits.json).", True)],
    "tour-world": [(fig_share(), "matthewhammer/hazeljs-examples, world/hazel-share.json at each release since it was made (0.0.230, 11-30), by node/hazel-share.mjs: Hazel's characters over Hazel's and the base JavaScript's, comments left out (081/data/share-history.json). The jump at 0.0.312 is the twins' helpers counted with their parts.", True)],
    "npm": [(fig_npm(), "<code>npm view hazeljs time --json</code>, read 2026-12-02 (081/data/npm-time.json).", True)],
    "prs": [(fig_stack(), "Open PRs on hazelgrove/hazel by Matthew and John, <code>gh pr list</code>, read 2026-12-02; CI from <code>gh pr checks</code>.", True)],
}
