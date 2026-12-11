#!/usr/bin/env python3
"""^report(84): Calling Hazel, the glue (^ticket(988)). Matthew, 2026-12-05: "🔌 calling Hazel: the glue --- let's look for ways to
compress this, or decide it's not very worthwhile. Mint and enqueue and ticket to create a WIP report with: notable patterns in
this code (10% of our codebase for Gnome World), ways we can re-encode these patterns with less code? challenges and limitations
that will prevent compression".

Writes 084/index.html, data/meta.json and img/thumb.svg from data/glue-measure.json (data/glue_measure.py over node/hazel-share.mjs's
list of the glue, SHARE_LIST=glue, at Gnome world 0.0.457), data/excerpts.json (world/app.js's own code, comments out) and
077/data/components.json (the 🌰 share's totals)."""
import html, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
NF = lambda n: f"{n:,}"
k = lambda n: f"{n / 1000:.1f}k"
M = json.load(open(os.path.join(HERE, "data", "glue-measure.json")))
X = json.load(open(os.path.join(HERE, "data", "excerpts.json")))
CP = json.load(open(os.path.join(ROOT, "077", "data", "components.json")))
VERSION, COMMIT = CP["version"], CP["commit"]
GAME = CP["groups"][:-1]; BASEG = CP["groups"][-1]; BK = {r["key"]: r["js"] for r in BASEG["rows"]}
HZ = sum(r["hazel"] for g in GAME for r in g["rows"]); BASE = CP["base"]; GLUE = BK["glue"]; SW = BK["switches"]
share = lambda hz, base: round(100 * hz / (hz + base), 1)
B, H, Z, O, D, L, R = M["builders"], M["holders"], M["hz"], M["tables"], M["dispatch"], M["handover"], M["replay"]
FX_KEYS = 6277 + 7545   # (FX, keysInstall: SHARE_LIST=glue at 0.0.457)

# ---- the estimates, each from a stated assumption (section 3 says them)
TABLE_ENTRY, TWIN_LINE, REPLAY_ROW = 160, 60, 35
big3 = 3875 + 2971 + 1707   # (drawPortsBuild, makeBuild, musicBuild: kept as escape hatches, at half their size)
est = [
  ("builders", "one spec table for the 74 builders", B["chars"], B["n"] * TABLE_ENTRY + big3 // 2 + 1500, "removed"),
  ("holders", "a holder factory; the predicates made from it", H["chars"] + Z["chars"], H["n"] * 70 + 1000 + Z["n"] * 30, "removed"),
  ("tables", "shorthand entries; one shared base table", O["chars"], O["chars"] - O["eta_saved_if_shorthand"] - 500, "removed"),
  ("dispatch", "a generic twin() for the one-line dispatchers", D["chars"], D["chars"] - D["one_liners"] * (round(D["one_liner_chars"] / D["one_liners"]) - TWIN_LINE), "removed"),
  ("replay", "the replay's switch generated from a table", R["chars"], R["cases"] * REPLAY_ROW + 800, "removed"),
  ("prep", "the hand-overs' preparation moved into the parts", L["before_call"], L["before_call"] // 2, "moved"),
]
removed = sum(a - b for key, _, a, b, how in est if how == "removed"); moved = sum(a - b for key, _, a, b, how in est if how == "moved")
after1 = share(HZ + round(moved * 1.5), BASE - removed - moved)
twins_cut = D["chars"] - 8000 + Z["chars"] + 3000 + SW
after2 = share(HZ + round(moved * 1.5), BASE - removed - moved - twins_cut + (D["chars"] - est[3][3]))

# ---- Figure 1: the life of a call, what the glue does at load and at each frame
def box(x, y, w, h, title, lines, size, hz=False):
    fill = "color-mix(in srgb, var(--good) 16%, var(--paper))" if hz else "var(--paper)"
    t = "".join(f'<text class="small" x="{x + 8}" y="{y + 34 + 14 * i}">{E(l)}</text>' for i, l in enumerate(lines))
    sz = f'<text class="small" x="{x + w - 8}" y="{y + 18}" text-anchor="end" font-weight="700">{E(size)}</text>' if size else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{"var(--good)" if hz else "var(--line)"}"/><text x="{x + 8}" y="{y + 18}" font-weight="700">{E(title)}</text>{sz}{t}'
def arrow(x1, y1, x2, y2, label="", dx=0, dy=-6):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="var(--muted)" stroke-width="1.6" marker-end="url(#ah84)"/>'
            + (f'<text class="small" x="{(x1 + x2) / 2 + dx}" y="{(y1 + y2) / 2 + dy}" text-anchor="middle">{E(label)}</text>' if label else ""))
FIG1 = f'''<svg class="fig" viewBox="0 0 900 470" role="img" aria-label="The life of a call to a Hazel part: at load, a holder, a builder and a handle table; at each frame, a dispatcher, the hand-over's preparation, the compiled part, and the replay onto the canvas">
<defs><marker id="ah84" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="var(--muted)"/></marker></defs>
<text x="8" y="20" font-weight="700">At load: a part made ready</text>
{box(8, 32, 260, 92, "a holder (SKYH, BDH, …)", ["its way: Hazel or JavaScript, from", "?all=, the ⚙️ menu or a save; its", "fn, buffer, timings and errors"], f"{H['n']} · {k(H['chars'])}")}
{box(320, 32, 270, 92, "a builder (skyBuild, …)", ["fetch the .hz files; jitPart: the", "ahead-of-time text, else compile;", "check its functions; say what failed"], f"{B['n']} · {k(B['chars'])}")}
{box(642, 32, 250, 92, "a handle table (ridesOf, …)", ["the page’s functions and arrays a", "part calls back: world, mat, ww,", "carpetHits… ({O['entries']} entries)"], f"{O['n']} · {k(O['chars'])}")}
{arrow(268, 78, 320, 78, "build")}
{arrow(590, 78, 642, 78, "hand")}
<text x="8" y="160" font-weight="700">At each step or frame: a call</text>
{box(8, 172, 200, 108, "a dispatcher", ["rideWanted, skyLayer…:", "Hazel’s, if built and", "chosen, else the …JS", "twin"], f"{D['sites']} sites · {k(D['chars'])}")}
{box(240, 172, 200, 108, "the hand-over", ["views and records built,", "seeded arrays made,", "columns gathered: the", "arguments"], k(L["before_call"]))}
{box(472, 172, 180, 108, "the compiled part", ["a Hazel module,", "compiled by hazel-jit,", "writing calls into", "a Float32Array"], "Hazel", True)}
{box(684, 172, 208, 108, "the replay", ["replayCalls: a switch", f"of {R['cases']} canvas calls by", "number; hzPaint grows", "the buffer and retries"], k(R["chars"]))}
{arrow(208, 226, 240, 226)}
{arrow(440, 226, 472, 226)}
{arrow(652, 226, 684, 226, "buffer", 0, -8)}
{arrow(108, 280, 108, 318, "")}
<text class="small" x="116" y="306">else</text>
{box(8, 318, 200, 54, "the …JS twin", [f"{M['js_fallback_sites']} calls to twins in the glue"], "")}
{box(472, 318, 420, 54, "the effects tables (FX, keysInstall)", ["what a part calls on the page: its lists, sounds, pictures"], k(FX_KEYS))}
{arrow(562, 318, 562, 280, "")}
<text class="small" x="8" y="402">Grey: JavaScript, the glue; green: Hazel. Sizes: characters with comments left out, at Gnome world {E(VERSION)}; “sites” are the dispatchers’ choices,</text>
<text class="small" x="8" y="418">each a test of whether the part is Hazel’s. An illustration of the mechanism, with the measured sizes of each piece; the arrows are calls.</text>
<text class="small" x="8" y="446">The glue in all: {k(GLUE)} characters, {NF(M['all']['functions'])} top-level functions and tables; the boxes above are {k(sum([H['chars'], B['chars'], O['chars'], D['chars'], L['before_call'], R['chars'], FX_KEYS]))} of it.</text>
</svg>'''

# ---- Figure 2: each pattern, now and after its re-encoding
def fig2():
    top = max(e[2] for e in est); sc = 420 / top; y = 40; out = []
    for key, label, a, b, how in est:
        out.append(f'<text x="8" y="{y + 12}">{E(label)}</text>'
                   f'<rect x="420" y="{y}" width="{a * sc:.1f}" height="11" rx="2" fill="var(--muted)"/><text class="small" x="{426 + a * sc:.1f}" y="{y + 10}">{k(a)} now</text>'
                   f'<rect x="420" y="{y + 14}" width="{max(1.5, b * sc):.1f}" height="11" rx="2" fill="{"var(--good)" if how == "moved" else "var(--accent)"}"/><text class="small" x="{426 + max(1.5, b * sc):.1f}" y="{y + 24}">{k(b)} after{" (the rest moved into Hazel)" if how == "moved" else ""}</text>')
        y += 40
    return (f'<svg class="fig" viewBox="0 0 900 {y + 30}" role="img" aria-label="Each pattern of the glue, its size now and after its re-encoding">'
            f'<text class="small" x="8" y="20">characters with comments left out; “after” is an estimate from the assumptions in section 3</text>' + "".join(out)
            + f'<text class="small" x="8" y="{y + 16}">In all, about {k(removed)} removed and {k(moved)} moved into Hazel, of the glue’s {k(GLUE)}.</text></svg>')
FIG2 = fig2()

pre = lambda code, lang="js": f'<pre class="code" data-lang="{lang}">{E(code)}</pre>'
SPEC = '''// one table: each part's holder, files, tail, and the functions it must have
const PARTS = {
  sky:   { h: SKYH, pre: "draw/preamble.hz", mods: ["draw/Sky.hz"], tail: "clouds shapes paint cloud flash tent", must: "paint" },
  birds: { h: BDH,  pre: "draw/preamble.hz", mods: ["draw/Birds.hz"], tail: "Birds.paint", trim: true },
  // ... seventy-two more, one line each
};
const build = key => specBuild(PARTS[key]);   // fetch, jitPart (or the ahead-of-time text), check, errors: once'''
TWIN = '''// a dispatcher is a choice between two functions; written once
const twin = (isHz, hz, js) => (...a) => isHz() ? hz(...a) : js(...a);
const rideWanted = twin(rsHz, () => KEYH.fn.rsWanted(ridesOf()) || null, rideWantedJS);'''
GEN = '''// the replay's switch made at load from a table, as fast as the hand-written one
const OPS = [[5, "fillRect", 4], [7, "moveTo", 2], [8, "lineTo", 2], [6, "beginPath", 0] /* ... */];
const replayCalls = new Function("b", "n", "ctx", "for (let i = 0; i < n;) switch (b[i]) {" +
  OPS.map(([c, m, k]) => `case ${c}: ctx.${m}(${[...Array(k)].map((_, j) => `b[i + ${j + 1}]`)}); i += ${k + 1}; break;`).join("") + "}");'''

est_rows = "".join(f'<tr><td class="l">{E(label)}</td><td>{k(a)}</td><td>{k(b)}</td><td>{k(a - b)}</td><td class="l">{"moved into Hazel" if how == "moved" else "removed"}</td></tr>' for key, label, a, b, how in est)
pat_rows = "".join(f'<tr><td class="l">{a}</td><td>{b}</td><td>{c}</td><td class="l">{d}</td></tr>' for a, b, c, d in [
  ("holders: a part’s way, function, buffer, timings", H["n"], k(H["chars"]), f"about {H['avg']} characters each, the same fields"),
  ("“is it Hazel’s?” predicates", Z["n"], k(Z["chars"]), "one line each, the holder’s mode and its functions tested"),
  ("builders", B["n"], k(B["chars"]), f"{B['generic']} one-line calls of partBuild or partsBuild ({k(B['generic_chars'])}); {B['hand']} written out ({k(B['hand_chars'])}), {B['hand_jitPart']} calling jitPart themselves"),
  ("handle tables", O["n"], k(O["chars"]), f"{O['entries']} entries; world in 17 tables, ww in 12, wh in 11; {O['eta_entries']} only pass their arguments on"),
  ("dispatchers", D["functions"], k(D["chars"]), f"{D['sites']} choices; {D['one_liners']} are one line ({k(D['one_liner_chars'])})"),
  ("hand-overs: layers and drawing by call", L["n"], k(L["chars"]), f"of the {L['with_call']} that call a part, {k(L['before_call'])} before the call, preparing its arguments"),
  ("the replay", 1, k(R["chars"]), f"a switch of {R['cases']} cases, one per canvas call"),
  ("the effects tables, FX and keysInstall", 2, k(FX_KEYS), "the page’s lists, sounds and pictures a part calls"),
])

TITLE = "Calling Hazel: the Glue, and How Much of It Could Go"
DESC = "Gnome world's glue measured."
sys.path.insert(0, os.path.join(ROOT, "tools")); import blurbs as BLURBS; DESC = BLURBS.get("084") or DESC

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 084 · the glue · 2026-12-05, revised {updated} MST (at Gnome world {E(VERSION)}) · <span class="wip">final draft</span> · after report 083</p>
<h1>{TITLE}</h1>
<p class="sub">Matthew, 2026-12-05: “🔌 calling Hazel: the glue --- let’s look for ways to compress this, or decide it’s not very worthwhile.” He asked for its notable patterns, ways to re-encode them with less code, and the challenges and limitations that would prevent compression (^ticket(988)). The glue is the 🌰 share’s largest base category: the JavaScript of Gnome world that exists because the page calls Hazel.</p>
<p><b>In short: about a quarter of the glue could go, and it is worth doing for the part builders, not for the share.</b> Of the glue’s {k(GLUE)} characters (comments left out; {round(100 * GLUE / BASE)}% of the base, about a tenth of all the code), about {k(removed)} is boilerplate a table or a generator could write with no change at run time, the builders {k(est[0][2] - est[0][3])} of it, and about {k(moved)} is argument preparation that could move into the Hazel parts. That lifts the share from {share(HZ, BASE)}% to about {after1}%. The rest is the price of two choices, calling Hazel part by part from a page and keeping each part’s JavaScript twin as a second way; going further means changing one of those (dropping the twins from the page: about {after2}%), which is a decision, not a re-encoding. <b>Since then:</b> the builders’ table is done (Gnome world 0.0.459, section 5), and at 0.0.475 the glue is 190.2k and the share 81.3% (the dashboard’s 🌰 table); the holders and predicates are still open.</p>

<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#what">What the glue is</a>: the life of a call to a Hazel part, and the glue’s patterns, measured.</li>
<li><a href="#patterns">Notable patterns</a>: holders, builders, handle tables, dispatchers, hand-overs, the replay, each with the page’s own code.</li>
<li><a href="#reencode">Re-encoding them with less code</a>: six changes, what each saves, and the assumptions behind the estimates.</li>
<li><a href="#limits">Challenges and limitations</a>: the checks that read the page’s text, the share’s accounting, the two ways, the hot paths, the boundary.</li>
<li><a href="#verdict">Worth it?</a>: the builders yes, done at 0.0.459; the holders next if wanted; the rest only with the app.</li>
<li><a href="#method">How this was made</a>.</li>
</ol>

<h2 id="what">1. What the glue is</h2>
<p><b>The glue is what a JavaScript page needs to call Hazel part by part: at load, a holder, a builder and a handle table for each part; at each step or frame, a dispatcher that chooses Hazel or JavaScript, the hand-over that prepares the arguments, and the replay of the part’s buffer onto the canvas.</b> Gnome world has {B['n']} builders and {D['sites']} choices between Hazel and JavaScript, so the same few shapes are written dozens of times; Figure 1 follows one call, and the table counts each shape.</p>
<figure class="fig">{FIG1}
<figcaption>Figure 1. The life of a call to a Hazel part, with the size of each piece of glue at Gnome world {E(VERSION)}.</figcaption></figure>
<div class="wrap"><table class="nums"><thead><tr><th class="l">pattern</th><th>how many</th><th>characters</th><th class="l">notes</th></tr></thead><tbody>{pat_rows}</tbody></table></div>
<p class="note">By name and by pattern over the {NF(M['all']['functions'])} top-level functions and tables that node/hazel-share.mjs counts as glue (section 6). A function is counted under one pattern; the rest of the glue ({k(GLUE - sum([H['chars'], Z['chars'], B['chars'], O['chars'], D['chars'], L['chars'], R['chars'], FX_KEYS]))}) is smaller helpers of the same machinery and the dispatchers’ own lines inside larger functions.</p>

<h2 id="patterns">2. Notable patterns</h2>
<p><b>Six shapes make up most of the glue, and four of them are the same few lines written once per part: the holder, the predicate, the builder and the one-line dispatcher.</b> The other two, the hand-over and the replay, are where the real work of crossing is.</p>
<h3 id="holders">Holders and predicates</h3>
<p><b>Each part has a holder, a record of its way, its compiled functions, its buffer and its timings, and most have a predicate that says whether the Hazel way is ready.</b> {H['n']} holders of about {H['avg']} characters each, and {Z['n']} predicates of one line.</p>
{pre(X["holder"])}
{pre(X["pred"])}
<h3 id="builders">Builders</h3>
<p><b>A builder fetches a part’s Hazel files, compiles them (or takes the ahead-of-time text), checks the functions it needs and records what failed.</b> {B['generic']} builders are already one line, calling <code>partBuild</code> or <code>partsBuild</code>; {B['hand']} are written out, {B['hand_jitPart']} of them calling <code>jitPart</code> themselves, because they were written before the generic ones existed or need one more step (the sky’s clouds made once a seed, the music’s songs). The written-out ones are {k(B['hand_chars'])}, the largest single pattern.</p>
{pre(X["skyBuild"])}
<h3 id="tables">Handle tables</h3>
<p><b>A handle table is the page as a part sees it: the functions it may call back and the arrays it reads, built once and handed in on each call.</b> {O['n']} tables with {O['entries']} entries; the world is in 17 of them, its width in 12 and height in 11, and {O['eta_entries']} entries only pass their arguments on (<code>carpetHits: (x, y) =&gt; carpetHits(x, y)</code>).</p>
{pre(X["ridesOf"])}
<h3 id="dispatchers">Dispatchers</h3>
<p><b>A dispatcher calls the part’s Hazel when it is built and chosen, and its JavaScript twin otherwise.</b> {D['functions']} functions hold {D['sites']} such choices, and {D['one_liners']} of them are one line; the glue calls the twins {M['js_fallback_sites']} times in all.</p>
{pre(X["dispatch"])}
<h3 id="handover">Hand-overs</h3>
<p><b>A hand-over turns the page’s state into the part’s arguments, calls it, and replays what it drew; about two thirds of it is the preparation, not the call.</b> Of the {L['with_call']} layers and drawings by call that call a part, {k(L['before_call'])} comes before the call: views built, seeded arrays made once a seed, the columns in view gathered, pictures fetched. That code is not boilerplate; it is page-side logic that stayed in JavaScript because each part was ported with the arguments the JavaScript already had.</p>
<h3 id="replay">The replay</h3>
<p><b>The replay is one switch over {R['cases']} canvas calls, run for every call every part writes, tens of thousands a frame; <code>hzPaint</code> wraps it, doubling the buffer when a part runs out of room.</b></p>
{pre(X["replay"])}
{pre(X["hzPaint"])}

<h2 id="reencode">3. Re-encoding them with less code</h2>
<p><b>Six changes would take about {k(removed)} out of the glue and move about {k(moved)} into Hazel, with no change at run time but the last: the builders’ spec table is most of it.</b></p>
<figure class="fig">{FIG2}
<figcaption>Figure 2. Each pattern’s size now (grey) and after its re-encoding (blue; green where the rest moves into Hazel), estimated as the table below says.</figcaption></figure>
<div class="wrap"><table class="nums"><thead><tr><th class="l">change</th><th>now</th><th>after</th><th>saved</th><th class="l"></th></tr></thead><tbody>{est_rows}</tbody></table></div>
<ul>
<li><b>One spec table for the builders.</b> Each part a line: its holder, its preamble and modules, its tail, the functions it must have; one function does what every builder does. Assumed: {TABLE_ENTRY} characters a line, the three largest builders kept as escape hatches at half their size (the drawing’s own, the making’s, the music’s), and 1.5k for the shared function.</li>
<li><b>A holder factory, and the predicates made from it.</b> A holder from its name and its ways; the predicate from the functions the spec says it must have. Assumed: 70 characters a holder, 30 a predicate, 1k for the factory.</li>
<li><b>Shorthand entries and one shared base table.</b> An entry that only passes its arguments on becomes the function itself, and the world and its size go in one table every part gets. Small: {k(O['eta_saved_if_shorthand'])} and about 0.5k.</li>
<li><b>A generic twin for the one-line dispatchers.</b> Assumed: {TWIN_LINE} characters each, against {round(D['one_liner_chars'] / D['one_liners'])} now. The larger dispatchers carry their own preparation and stay.</li>
<li><b>The replay’s switch generated at load from a table.</b> A table of codes, methods and argument counts, made into the same switch by <code>new Function</code>, so it runs as fast as the hand-written one; the cases with colours, paths and pictures need their own rows. Assumed: {REPLAY_ROW} characters a row and 0.8k for the generator.</li>
<li><b>The hand-overs’ preparation moved into the parts.</b> The part reads the page’s objects itself (<code>Obj(T)</code>, host calls), as the ports since 0.0.256 do. Assumed: half of it moves, at one and a half times its size in Hazel. This is the only change that runs differently.</li>
</ul>
{pre(SPEC)}
{pre(TWIN)}
{pre(GEN)}
<p class="note">Sketches, not code from the page: what each re-encoding would look like.</p>

<h2 id="limits">4. Challenges and limitations</h2>
<p><b>Five things limit how far the glue can shrink: the checks read the page’s text, the share counts by names, the two ways are a requirement, the hot paths cannot pay for indirection, and the preparation meets the boundary’s costs.</b></p>
<ul>
<li><b>The checks read the page’s text.</b> Most of the hundred-odd checks on GitHub build a stand-in page from slices of <code>world/app.js</code>, found by a function’s name (<code>fn("ringsHere")</code>, <code>grab(/const FX = .../)</code>). A builder or dispatcher turned into a table entry is no longer a function to slice, so each re-encoding moves the checks that lift it with it. The release notes already record checks broken by a smaller change (a getter added to a table, 0.0.385).</li>
<li><b>The 🌰 share counts by names.</b> node/hazel-share.mjs gives a function to a component by a pattern on its name; a dispatcher’s lines are glue, its twin the component’s. A generic <code>twin()</code> hides which component a call belongs to, the trap ^ticket(984) found once (a dispatcher hid the level runs’ 9.1k). Each re-encoding needs the share’s patterns moved too, and checked with <code>SHARE_HIDDEN</code> and <code>SHARE_DISPATCH</code>.</li>
<li><b>The two ways are a requirement.</b> Every part can be Hazel or JavaScript, chosen in ⚙️ Hazel/JS Balance, and CI plays the game both ways and holds them equal. The dispatchers, the predicates, the holders’ modes, the {M['js_fallback_sites']} calls to twins and the {k(SW)} of switches exist for that. Dropping the twins from the page while keeping them in the checks would take about {k(twins_cut)} more out of the base, the largest cut there is, and is a decision about what the page is for.</li>
<li><b>The hot paths cannot pay for indirection.</b> The replay runs for each of tens of thousands of calls a frame, and the dispatchers each step: a table looked up at run time, or a closure in the way, costs there. Generating code at load keeps the speed, at the price of code that is harder to read and to step through.</li>
<li><b>The preparation meets the boundary.</b> Moving a hand-over’s preparation into Hazel means the part reads the page’s objects: an array handed in is copied, a <code>null</code> for an object sent the call the slow way until the library’s fix (^ticket(932)), each field read goes through <code>Reflect</code>, and a module past about 45 top-level lets overflows the browser’s stack when built. Each move needs a timing as well as a check.</li>
</ul>

<h2 id="verdict">5. Worth it?</h2>
<p><b>The builders’ spec table, yes; the holders and predicates with it; the rest only as part of the app.</b> Together the first two take about {k((est[0][2] - est[0][3]) + (est[1][2] - est[1][3]))} out, change nothing at run time, and make the machinery readable in one place, which the livelit PR will need. The share moves by a few points at most ({share(HZ, BASE)}% to about {after1}% with all six), so compressing the glue is not a way to raise it; the share’s base is mostly the two ways and the page’s calling, and the app shape (^report(77), section 5) replaces both.</p>
<p><b>Done at Gnome world 0.0.459 (^ticket(989), Matthew: “Yes, do it”): the builders’ spec table took the glue from {k(GLUE)} to 188.6k, 19.7k off against the estimate’s {k(est[0][2] - est[0][3])}, and the share from {share(HZ, BASE)}% to 81%.</b> Every builder is now <code>partBuild</code> or <code>partsBuild</code> of a short spec: the module and its functions, the preamble its folder’s, the tail made from the names, the functions it must have all of them unless said; the ten written out by hand became specs with a step for after (the sky’s clouds made again, the houses’ pictures let go, the caverns’ table handed in, the music applied). Each spec is the very program it was: 91 compared in Node with the old text, one by one, and in the page every part but the three changed that day found its ahead-of-time text by the same key, so nothing builds differently (the same four parts unbuilt at load before and after). One check, blocks-check, read the old text and now reads the specs. The holders and predicates, the next {k((est[1][2] - est[1][3]))}, are not done: whether to do them is Matthew’s call.</p>
<p><b>At Gnome world 0.0.475 (the latest count, world/hazel-share.json): the glue is 190.2k, 1.6k more than at 0.0.459, and all the code running is 81.3% Hazel.</b> The game itself has since gone 100% Hazel category by category (the HUD, input’s meaning, sound’s choices, menus, the tour), and each part ported brought its holder, spec and dispatcher with it, so the glue grew a little while the game’s own JavaScript went to Hazel. It is now most of the JavaScript left: 190k of 335k. The rest is the Hazel/JS switches (44k), the checks, saves and files (51k), the page’s state and machinery (26k), and the browser’s own frame, input, sound and window (22.5k), which stay JavaScript by nature (world/hazel-share.json’s baseBy).</p>

<h2 id="method">6. How this was made</h2>
<ul>
<li><b>The glue</b>: <code>SHARE_LIST=glue node node/hazel-share.mjs</code> at hazeljs-examples {E(COMMIT)} (Gnome world {E(VERSION)}): {NF(M['all']['functions'])} top-level functions and tables, {k(M['all']['listed'])} in all, sized in characters with comments left out (<code>data/glue-list.txt</code>); the glue’s {k(GLUE)} also counts the dispatchers’ own lines inside larger functions.</li>
<li><b>The patterns</b>: <code>data/glue_measure.py</code> (<code>data/glue-measure.json</code>): each function’s text from its first line to the next top-level one, comments out; holders by an upper-case name whose value starts with <code>mode:</code>; builders by a name ending in <code>Build</code>, one-line ones calling <code>partBuild</code> or <code>partsBuild</code> in under 600 characters; predicates <code>…Hz</code>; tables <code>…Of</code>; dispatchers by <code>xHz() ?</code> or <code>if (xHz())</code>; hand-overs <code>…Layer</code> and <code>…Call</code>, split at their first call to a part.</li>
<li><b>The estimates</b>: the assumptions in section 3, each a size per entry; not built and measured. The share after them adds the moved preparation to Hazel at one and a half times its size.</li>
<li><b>The excerpts</b>: <code>world/app.js</code> at that commit, comments taken out (<code>data/excerpts.json</code>).</li>
</ul>
</main></body>'''

EXTRA = """
  table.nums td.l, table.nums th.l { text-align: left; }
  pre.code { overflow-x: auto; font-size: 0.82em; }
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(DESC)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body)

STY = ("<style>.bg { fill: #ffffff; } .t { font: 700 15px system-ui, sans-serif; fill: #1f2328; } .m { font: 9px system-ui, sans-serif; fill: #5b6470; } .now { fill: #9aa3ad; } .aft { fill: #2563eb; }"
       " @media (prefers-color-scheme: dark) { .bg { fill: #16181d; } .t { fill: #e8e6e3; } .m { fill: #a2a9b3; } .now { fill: #5b6470; } .aft { fill: #60a5fa; } }</style>")
thumb = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200">{STY}<rect class="bg" width="320" height="200"/>'
         f'<text class="t" x="16" y="28">🔌 the glue</text><text class="m" x="16" y="46">{k(GLUE)} of JavaScript that calls Hazel: now, and re-encoded</text>'
         + "".join(f'<rect class="now" x="16" y="{62 + 20 * i}" width="{a / est[0][2] * 200:.0f}" height="7" rx="2"/><rect class="aft" x="16" y="{70 + 20 * i}" width="{max(2, b / est[0][2] * 200):.0f}" height="7" rx="2"/>'
                   f'<text class="m" x="{24 + a / est[0][2] * 200:.0f}" y="{70 + 20 * i}">{key}</text>' for i, (key, _, a, b, how) in enumerate(est)) + "</svg>\n")
open(os.path.join(HERE, "img", "thumb.svg"), "w").write(thumb)
json.dump({"title": TITLE, "blurb": DESC, "builds": {"game": f"hazeljs-examples {COMMIT}, Gnome world {VERSION}"},
           "files": ["data/glue-measure.json", "data/glue_measure.py", "data/glue-list.txt", "data/excerpts.json", "gen084.py"]}, open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print(f"wrote 084/index.html; removed {removed}, moved {moved}, share {share(HZ, BASE)} -> {after1}, twins cut {twins_cut} -> {after2}")
