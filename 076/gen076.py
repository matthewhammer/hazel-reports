#!/usr/bin/env python3
"""^report(76): Gnome World's Hazel, a Tour. Matthew, 2026-11-30: "create a 'tour' report for Gnome World that's focused on touring
the actual Hazel code, side-by-side with doing an automated run through the world, to show each piece of code as it's relevant
to what's being shown on screen."

Writes 076/index.html, 076/data/meta.json and 076/img/thumb*.svg from data/world-tour.json: hazeljs-examples' node/world-tour.mjs
in the world-tour job on a GitHub runner (0.0.166): Gnome world's 🧭 tour, recorded, each stop's moment, its picture (img/, as
WebP) and the calls so far of each Hazel entry point, and the rules' text, from which each stop's definition is shown here."""
import html, json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
R = json.load(open(os.path.join(HERE, "data", "world-tour.json"), encoding="utf-8"))
STOPS, OF, SRC = R["stops"], {s["id"]: s for s in R["stopsOf"]}, R["sources"]
NF = lambda n: f"{n:,}"

def definition(mod, d, t=None):
    """the definition as the tour lights it: the comment lines just above its let, then the let to the comments above the next"""
    t = SRC.get(mod, "") if t is None else t; m = re.search(r"^let " + re.escape(d) + r"\b", t, re.M)
    if not m: return "", ""
    a = m.start()
    while a > 0:
        p0 = t.rfind("\n", 0, a - 1)
        if re.match(r"\s*#", t[p0 + 1:a - 1]): a = p0 + 1
        else: break
    nx = t.find("\nlet ", m.start() + 4); z = len(t) if nx < 0 else nx
    while z > a:
        p0 = t.rfind("\n", 0, z)
        if p0 >= a and re.match(r"\s*#", t[p0 + 1:z]): z = p0
        else: break
    lines = t[a:z].rstrip("\n").split("\n")
    com = [l for l in lines if re.match(r"\s*#", l)]
    head = len(com) if lines[:len(com)] == com else 0
    words = " ".join(re.sub(r"^\s*#\s?|\s?#\s*$", "", l) for l in lines[:head] if not re.match(r"\s*#\s*-{3,}", l)).strip()
    return words, "\n".join(lines[head:])

def code_block(code, keep=28):
    ls = code.split("\n")
    first = f'<pre class="code" data-lang="hazel">{E(chr(10).join(ls[:keep]))}</pre>'
    if len(ls) <= keep: return first
    return first + f'<details class="more"><summary>the rest of it, {len(ls) - keep} more lines</summary><pre class="code" data-lang="hazel">{E(chr(10).join(ls[keep:]))}</pre></details>'

def top_calls(calls, n=6):
    xs = sorted(((k, v) for k, v in calls.items() if v), key=lambda kv: -kv[1])[:n]
    return ", ".join(f"<code>{E(k)}</code> {NF(v)}" for k, v in xs)

secs, outline = [], []
for s in STOPS:
    st = OF[s["id"]]; words, code = definition(st["mod"], st["def"]); n = s["n"]; sid = f"stop-{n}"
    nl = code.count("\n") + 1 if code else 0
    secs.append(f'''<h2 id="{sid}">{n + 2}. {E(st["what"])}: <code>{E(st["mod"])}.{E(st["def"])}</code></h2>
<p><b>On the screen at step {NF(s["steps"])} of the run ({E(s["phase"])}{": " + E(s["doing"]) if s.get("doing") else ""}): {E(st["what"].lower())}. The Hazel behind it is <code>{E(st["mod"])}.{E(st["def"])}</code>, {nl} lines of <code>world/rules/{E(st["mod"])}.hz</code>: {E(st["say"])}.</b></p>
<figure class="fig shot"><img src="img/{E(s["file"][:-4])}.webp" alt="The tour at stop {n}: the rules beside the world, {E(st["mod"])}.{E(st["def"])} lit" loading="lazy" width="1280" height="813">
<figcaption>Figure {n}. The page as the tour showed it at stop {n}, step {NF(s["steps"])}: the code beside the world, <code>{E(st["mod"])}.{E(st["def"])}</code> lit, the tour’s line over it; the world on the right, the gnome at tile ({s["gnome"][0]}, {s["gnome"][1]}). Gnome world 0.0.166, run {R["run"]} (headless Chrome on a GitHub runner, 1280 by 813).</figcaption></figure>
{f'<p>Its own comment says: <i>{E(words)}</i></p>' if words else ""}
{code_block(code) if code else '<p class="note">(its text not found in the recording)</p>'}
<p class="note">By then, the entry points the page called most, of the 41 (calls since the run began): {top_calls(s["calls"])}.</p>''')
    outline.append(f'<li><a href="#{sid}">{E(st["what"])}</a>: <code>{E(st["mod"])}.{E(st["def"])}</code>, at step {NF(s["steps"])}.</li>')

end = R["end"]["calls"]; tot = sum(end.values())
calls_rows = "".join(f'<tr><td class="l"><code>{E(k)}</code></td><td>{NF(v)}</td><td>{v / R["steps"]:.2f}</td></tr>' for k, v in sorted(end.items(), key=lambda kv: -kv[1]) if v)
never = ", ".join(f"<code>{E(k)}</code>" for k, v in sorted(end.items()) if not v)
mods = sorted(((m, t.count("\n") + 1) for m, t in SRC.items()), key=lambda x: -x[1])
mod_rows = "".join(f'<tr><td class="l"><code>{E(m)}.hz</code></td><td>{n}</td><td>{len(re.findall(r"^let ", SRC[m], re.M))}</td></tr>' for m, n in mods)


# ---- (Matthew, 2026-11-30: "please extend [this report] with code for drawing, and each drawn image") the drawing in Hazel: each
# part ported (^report(75), ^ticket(908)), its code (data/draw/*.hz, as on main at the pictures' run) and two pictures from the
# draw-parts job (data/draw-parts.json): the whole frame, every ported part in Hazel, and the part alone
DP = json.load(open(os.path.join(HERE, "data", "draw-parts.json"), encoding="utf-8"))
DSRC = {f[:-3]: open(os.path.join(HERE, "data", "draw", f), encoding="utf-8").read() for f in os.listdir(os.path.join(HERE, "data", "draw")) if f.endswith(".hz")}
VIEWS = {p["key"]: p for p in DP["parts"]}
PARTS = [  # (key, module, entry actions, what it draws, the version it became a choice, report 75's section and its ratio to all JavaScript)
  ("sky", "Sky", ["paint", "clouds"], "the sky: its gradient, the sun, the clouds at three depths among the far hills", "0.0.180", "sky", "1.06 to 1.09 times the all-JavaScript sky’s time"),
  ("ground", "Ground", ["paint"], "the ground’s tiles, a square or a slope each, flecked by a hash", "0.0.180", "ground", "1.06 to 1.08 times"),
  ("wet", "OpenWater", ["paint"], "the water in the open: the rivers, pools and flooded tunnels, a wedge on each slope, waves in the wind", "0.0.181", "water", "0.97 to 1.13 times"),
  ("walls", "Walls", ["paint"], "the walls: masonry, timber and the rooms’ walls behind open tiles, pictures the page keeps, placed", "0.0.182", "walls", "0.96 to 1.045 times"),
  ("tunnels", "Tunnels", ["paint"], "the tunnels dug: each dug tile’s back wall, its edges against the ground shaded, its floor lit", "0.0.183", "tunnels", "1.04 to 1.05 times"),
  ("surface", "Surface", ["paint"], "the land’s top: topsoil, roots out of the slopes, grass bending in the wind, damp ground, gems, stones", "0.0.184", "surface", "1.22 times"),
  ("rooms", "Rooms", ["paint"], "the rooms: each room’s things (the page’s painter, by number), its hanging lamp, the doorways", "0.0.185", "rooms", "1.07 times"),
  ("fixtures", "Fixtures", ["paint", "trees"], "ladders, platforms, hatches and rope bridges; and the ladders up the great trees", "0.0.186, 0.0.194", "fixtures", "1.44 times, 0.014 ms a frame more"),
  ("lodges", "Lodges", ["paint"], "the beavers’ lodges (kept pictures, placed) and dams (logs stacked to the water, stakes)", "0.0.187", "lodges", "1.03 times"),
  ("works", "Works", ["paint"], "the village’s works: porches over the hatches, chimneys, light shafts and air shafts, pipes, beams, smoke", "0.0.188", "works", "1.05 times"),
  ("plants", "Plants", ["paint", "over"], "the rivers’ plants under the water, and over it the lilies’ pads and the lotuses", "0.0.189, 0.0.192", "plants", "1.24 times, the lilies with them"),
  ("dark", "Dark", ["paint"], "the dark under the ground, each tile’s darkness and light, written into the page’s picture in place", "0.0.190", "dark", "1.04 times"),
  ("weather", "Weather", ["rain", "leaves"], "the weather: the rain’s streaks in a shower, the leaves and petals the wind tears off", "0.0.191", "weather", "1.11 times"),
  ("bits", "Bits", ["paint", "bits"], "boulders, the hearts in the gnomes’ homes, and the dirt and fire flying", "0.0.193", "bits", "1.74 times, 0.07 ms a frame more"),
  ("magic", "Magic", ["coins", "rainbows"], "the magic: coins spinning, rainbow clouds, the beams of light when one is taken", "0.0.195", "magic", "1.04 times"),
  ("flowers", "Flowers", ["paint"], "the flowers: daisies, poppies, bluebells, buttercups, lupines, bending in the wind", "0.0.196", "flowers", "1.18 times"),
  # (^ticket(921), Matthew 2026-12-01: "let's extend this one with a tour of all of the drawing code, after the current tour given there")
  ("props", "Props", ["shrooms", "piles"], "the mushrooms on the land, a red toadstool or a brown one, and the piles of logs a felled tree leaves", "0.0.198", "props", "1.15 times"),
  ("caves", "Caves", ["paint", "xors"], "the caverns: stalactites and their drops, stalagmites, glowing mushrooms, the bats and the blind white fish", "0.0.199", "caves", "about 1.5 times"),
  ("wild", "Wild", ["paint"], "the frogs on land (croaking, the tongue at a fly, jumping) and the bugs: dragonflies, bees, butterflies; the birds between are Birds.hz’s", "0.0.200", "wild", "1.01 times, the whole world"),
  ("birds", "Birds", ["paint"], "the birds: perched, hopping, flying, soaring; the ducks and swans on the rivers; and the flocks up in the sky", "0.0.201, 0.0.208", "birds", "1.56 times"),
  ("critters", "Critters", ["squirrels", "beavers"], "the squirrels in the trees and the beavers in their rivers", "0.0.202", "critters", "1.81 times, 0.06 ms a frame more"),
  ("rabbits", "Rabbits", ["paint"], "the rabbits, sitting, nibbling, hopping; Clover in her saddle, waiting or ridden, and the reins", "0.0.203, 0.0.208", "rabbits", "1.33 times"),
  ("villagers", "Villagers", ["paint"], "the villagers, standing, walking, and busy at their rooms’ work", "0.0.204", "villagers", "1.47 times"),
  ("rides", "Rides", ["carpet", "jelly"], "the magic carpet, its strips rippling and its fringe, and the gnome as the jellyfish", "0.0.205", "rides", "0.075 ms a frame more"),
  ("gnome", "Gnome", ["gnome"], "the gnome facing us: standing, climbing, cheering, treading water, each hero and their gear", "0.0.206", "gnome", "about 1.45 times"),
  ("gnomeside", "GnomeSide", ["profile"], "the gnome from the side: running, jumping, swimming the crawl, sliding, riding", "0.0.207", "gnome", "about 1.34 times"),
]
PIC = {"gnomeside": "gnome"}   # (the two gnome modules, one picture: facing us and from the side)
CALLS = [(1, "fill colour", "a packed rgb"), (2, "fill colour and opacity", "r, g, b, opacity in thousandths"), (3, "line colour and opacity", "r, g, b, opacity in thousandths"),
  (4, "line width", "w"), (5, "fillRect", "x, y, w, h"), (6, "beginPath", ""), (7, "moveTo", "x, y"), (8, "lineTo", "x, y"), (9, "closePath", ""), (10, "fill", ""), (11, "stroke", ""),
  (12, "a rectangle into one of three kept paths", "which, x, y, w, h"), (13, "fill a kept path", "which"), (14, "save", ""), (15, "clip", ""), (16, "restore", ""),
  (17, "a wall’s kept picture, placed", "kind, look, x, y"), (18, "a tunnel edge’s kept picture", "top, left or right; x, y"), (19, "quadraticCurveTo", "cx, cy, x, y"), (20, "globalAlpha", "a"),
  (21, "a stone’s kept picture", "v, x, y"), (22, "fill colour, opacity written to k places", "r, g, b, a, k"), (23, "a gem’s colour", "k"), (24, "line colour", "a packed rgb"),
  (25, "a room’s thing, the page’s drawThing", "kind, room’s left and top, place, width (whole numbers)"), (26, "a lodge’s kept picture", "its place in the page’s list"), (27, "roundRect", "x, y, w, h, r"),
  (28, "arc", "x, y, r, from, to"), (29, "ellipse", "x, y, rx, ry, turn, from, to"), (30, "a fill fading down", "top, foot, r, g, b, opacity at each"), (31, "the smoke’s grey at its age", "age"),
  (32, "lineCap", "0 butt, 1 round"), (33, "bezierCurveTo", "c1x, c1y, c2x, c2y, x, y"), (34, "translate", "x, y"), (35, "rotate", "a"),
  (36, "tell the page a lotus’s place", "river, plant, x, y, lean (two floats each)"), (37, "tell the page a lily has no lotus", "river, plant"),
  (38, "translate, to 48 bits", "x, y as two 32-bit floats each"), (39, "rotate, to 48 bits", "a as two 32-bit floats"), (40, "a fill fading along a petal", "len (two floats), stops"),
  (41, "a fill glowing out from a point", "x, y, reach (two floats each), stops"), (42, "a fill fading along a line", "its ends (two floats each), k/den stops"),
  (43, "scale, to 48 bits", "sx, sy as two 32-bit floats each"), (44, "a petal may fly off here (the page’s dice)", "kind, x, y (two floats each)"),
  (45, "a fill fading along a line", "its ends (two floats each), stops at thousandths with packed colours"), (46, "a light for the dark", "x, y, r (three floats each, exact)"),
  (47, "rect", "x, y, w, h"), (48, "setLineDash", "n, then n lengths"), (49, "fill colour, its opacity written to k places", "r, g, b, k, the opacity as two floats"),
  (50, "strokeRect", "x, y, w, h"), (51, "globalAlpha, to 48 bits", "a as two floats"), (52, "a fill between two circles", "both circles as pairs, stops packed"),
  (53, "a glow", "x, y, reach as pairs; each stop’s opacity as three floats"), (54, "a strip of the carpet’s kept picture", "sx, sw, dx, dy"),
  (55, "arc, drawn either way", "x, y, r, from, to, the other way"), (56, "line colour, its opacity written to k places", "r, g, b, k, the opacity as two floats"),
  (57, "lineJoin", "0 miter, 1 round"), (58, "the page’s cat tail, behind the gnome facing us", "its wag as a pair"), (59, "the cat tail, behind the gnome from the side", "its wag as a pair")]
calls_vocab = "".join(f'<tr><td>{n}</td><td class="l">{E(w)}</td><td class="l">{E(a)}</td></tr>' for n, w, a in CALLS)

def head_comment(t):
    m = re.match(r"\s*#(.*?)#", t, re.S); return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""

SHORT = {'sky': 'The sky', 'ground': 'The ground’s tiles', 'wet': 'The open water', 'walls': 'The walls', 'tunnels': 'The tunnels', 'surface': 'The land’s top', 'rooms': 'The rooms', 'fixtures': 'Ladders, platforms and bridges', 'lodges': 'Lodges and dams', 'works': 'The village’s works', 'plants': 'The rivers’ plants and lilies', 'dark': 'The dark', 'weather': 'The weather', 'bits': 'Boulders, hearts and flying bits', 'magic': 'The magic', 'flowers': 'The flowers', 'props': 'Mushrooms and piles of logs', 'caves': 'The caverns, their bats and fish', 'wild': 'The frogs and the bugs', 'birds': 'The birds', 'critters': 'The squirrels and the beavers', 'rabbits': 'The rabbits, and Clover', 'villagers': 'The villagers', 'rides': 'The magic carpet and the jellyfish', 'gnome': 'The gnome, facing us', 'gnomeside': 'The gnome, from the side'}
draw_secs, draw_outline = [], []
for i, (key, mod, entries, what, ver, s75, ratio) in enumerate(PARTS):
    t = DSRC[mod]; pk = PIC.get(key, key); v = VIEWS.get(pk, {}).get("view", {}); n_lines = t.count("\n") + 1; n_lets = len(re.findall(r"^let ", t, re.M))
    codes = []
    for d in entries:
        words, code = definition(mod, d, t)
        if code: codes.append((d, words, code))
    did = f"draw-{key}"; fig = len(STOPS) + 1 + i
    ents = ", ".join(f"<code>{E(mod)}.{E(d)}</code>" for d, _, _ in codes)
    body_codes = "".join((f'<p class="note">{E(w)}</p>' if w else "") + code_block(c, 40) for d, w, c in codes)
    draw_secs.append(f"""<h3 id="{did}">{chr(65 + i)}. {E(SHORT[key])}: <code>{E(mod)}.hz</code></h3>
<p><b>{E(what[0].upper() + what[1:])}, drawn by {ents}: {n_lines} lines of Hazel, {n_lets} top-level definitions; a choice in ⚙️ Hazel/JS Balance since Gnome world {E(ver)}; every pixel the same as the JavaScript’s, at {E(ratio)} (<a href="../075/#{s75}">^report(75)</a>).</b></p>
<figure class="fig pair"><div class="two"><img src="img/draw-frame-{pk}.webp" alt="The whole frame with every ported part drawn by Hazel, at {E(v.get('why', ''))}" loading="lazy" width="800" height="450"><img src="img/draw-alone-{pk}.webp" alt="Only what {E(mod)}.hz draws, on a plain backdrop" loading="lazy" width="800" height="450"></div>
<figcaption>Figure {fig}. Left, the whole frame, every part ported so far drawn by Hazel; right, {("only what <code>" + E(mod) + ".hz</code> draws, " + (f"{VIEWS.get(pk, {}).get('zoom')} times closer about the middle of the view") + ", on a checked backdrop") if (VIEWS.get(pk, {}).get("zoom") or 1) > 1 else ("the same view with only what <code>" + E(mod) + ".hz</code> draws, on a checked backdrop")} (its layer function, in Hazel, into a canvas of its own). The view: {E(v.get('why', ''))}, the camera at tile ({v.get('x', '?')}, {v.get('y', '?')}).</figcaption></figure>
<p>Its own comment says: <i>{E(head_comment(t))}</i></p>
{body_codes}
<details class="more"><summary>the whole module, {n_lines} lines</summary><pre class="code" data-lang="hazel">{E(t.rstrip())}</pre></details>""")
    draw_outline.append(f'<li><a href="#{did}">{E(SHORT[key])}</a>: <code>{E(mod)}.hz</code>.</li>')
pre_t = DSRC["preamble"]
DRAW = f"""<h2 id="drawing">{len(STOPS) + 3}. The drawing in Hazel</h2>
<p><b>Since this tour was recorded, the drawing has been ported from the page’s JavaScript to Hazel in twenty-seven parts (<a href="../075/">^report(75)</a>), from the sky to every creature, each a module in <code>world/draw/</code> and each a choice in ⚙️ Hazel/JS Balance; here is every module’s code, and the picture it draws: the whole frame, and that part alone.</b> (The gnome’s two modules share one picture; Clover ridden and the flocks up in the sky are in the rabbits’ and the birds’ modules.) They all speak one vocabulary: an action writes the canvas’s calls as numbers into the page’s own <code>Float32Array</code>, and the page’s <code>replayCalls</code> plays them, call by call; a few read the world’s own arrays (<code>Bytes</code>, <code>Ints32</code>, <code>Floats32</code>) in place, and one writes a picture’s bytes. The types they share are a preamble, of which the page hands each module only the ones it names.</p>
<p>The pictures are from the draw-parts job (<code>node/draw-parts.mjs</code>, run {E(DP.get("run", ""))}, Gnome world {E(DP.get("version", ""))}): headless Chrome on a GitHub runner, 800 by 450, the world fresh and 8,000 steps of the speed run into it, the page’s clock held at one moment. What the first level lacks the script placed: a tunnel two rows under the land (the level is mostly not for digging, and the run dug a dozen tiles), a shower and leaves, coins, a rainbow cloud and beams, dirt and fire, a boulder set wobbling; and the gnome on the magic carpet for its picture.</p>
<div class="wrap"><table class="nums"><thead><tr><th>call</th><th class="l">what the page does</th><th class="l">its numbers</th></tr></thead><tbody>{calls_vocab}</tbody></table></div>
<details class="more"><summary>the preamble of types, {pre_t.count(chr(10)) + 1} lines</summary><pre class="code" data-lang="hazel">{E(pre_t.rstrip())}</pre></details>
{"".join(draw_secs)}"""

TITLE = "Gnome World’s Hazel, a Tour"
DESC0 = (f"Gnome world’s speed run played beside its own Hazel: as each kind of thing happens on the screen for the first time, the code "
        f"behind it, lit, with what it does. {len(STOPS)} stops in {NF(R['steps'])} steps, from the world’s plan to a boulder’s fall: the gnome’s step, "
        f"the wind, the birds, the way, a dig, swimming, a thing found, roots, a jump, a villager’s words, a beaver’s tree, a climb, a frog, a gem. "
        f"Each recorded on a GitHub runner as the tour showed it, the code beside the world, with the definition in full and how often the page called Hazel by then. "
        f"Then the drawing in Hazel: every part ported from JavaScript, each its code and the picture it draws, alone and in the whole frame.")
# (2026-12-01) the card's blurb, at most 50 words, from blurbs.json: the page's description too
import sys; sys.path.insert(0, os.path.join(ROOT, "tools")); import blurbs as BLURBS; DESC = BLURBS.get("076") or DESC0
body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 076 · Gnome world, a tour · 2026-11-30, revised {updated} MST · <span class="wip">work in progress</span> · after report 075</p>
<h1>{TITLE}</h1>
<p class="sub">Matthew, 2026-11-30: “create a ‘tour’ report for Gnome World that’s focused on touring the actual Hazel code, side-by-side with doing an automated run through the world, to show each piece of code as it’s relevant to what’s being shown on screen.” Gnome world 0.0.165 has the tour in the game itself (🧭, over the code); this report is one run of it, recorded.</p>
<p><b>In short: Gnome world’s rules are {len(SRC)} Hazel modules, {NF(sum(n for _, n in mods))} lines, compiled ahead of time by hazel-jit; the page calls {sum(1 for v in end.values() if v)} of their 41 entry points as the game plays, {NF(tot)} calls in the {NF(R["steps"])} steps of this run, about {tot / R["steps"]:.0f} a step. The tour shows the code behind each kind of thing the first time it happens on the screen: {len(STOPS)} stops, the first at step 4, the last at step {NF(STOPS[-1]["steps"])}.</b> Take it yourself: <a href="https://matthewhammer.org/hazeljs-examples/world/">Gnome world</a>, then ⚙️ → 📜 Code → 🧭 Tour, or 📜 and then 🧭 over the code.</p>

<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#tour">The tour</a>: what it shows, and how it was recorded.</li>
<li><a href="#program">The program</a>: the modules, and how often the page calls each entry point.</li>
{"".join(outline)}
<li><a href="#drawing">The drawing in Hazel</a>: every part, the sky to the gnome, each its code and the picture it draws, alone and in the frame.<ol class="outline">{"".join(draw_outline)}</ol></li>
<li><a href="#method">How this was made</a>.</li>
</ol>

<h2 id="tour">1. The tour</h2>
<p><b>🧭 opens the rules beside the world and starts the speed run at a pace to follow; each step it watches what happens, and the first time a kind of thing happens on the screen, the code goes to the Hazel definition behind it, lights it, and says what it does.</b> The stops and their order are the run’s: the gnome’s first steps come at once; a villager’s words when it first passes one; a climb when the run reaches the great trees; a gem when it starts to dig for them. A beaver’s tree, a frog and a boulder count only when they are in view (0.0.166), so each stop’s code is for what the picture shows.</p>
<p>Recorded on a GitHub runner (<code>node/world-tour.mjs</code>): the page as anyone opens it (the rules compiled ahead of time), the girl, a fresh world, the page’s clock tied to its frame, every entry point counted as the page calls it; then 🧭, the world stepped four steps at a time, and the page pictured whole at each stop once the code had scrolled to it. In the game a stop stays 7 s; here each comes at its own moment.</p>

<h2 id="program">2. The program</h2>
<p><b>The rules are {len(SRC)} modules of Hazel; the page builds them into one program whose tail names 41 entry points, and calls them as the game steps and draws.</b> The plan of the world is made once, before this run’s counting began; the rest are counted below.</p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">module</th><th>lines</th><th>top-level definitions</th></tr></thead><tbody>{mod_rows}</tbody></table></div>
<div class="wrap"><table class="nums"><thead><tr><th class="l">entry point (the tail’s name)</th><th>calls in the run</th><th>a step</th></tr></thead><tbody>{calls_rows}</tbody></table></div>
<p class="note">Not called in this run: {never}. The plan, the grounds, the villages and the trees’ limbs make the world, before the counting; the rest belong to rides the speed run never takes, or to Hazel versions of pieces that are JavaScript unless chosen in ⚙️ Advanced.</p>

{"".join(secs)}

{DRAW}

<h2 id="method">{len(STOPS) + 4}. How this was made</h2>
<ul>
<li><b>The game</b>: hazeljs-examples main {R["commit"]}, Gnome world {E(R["page"]["version"])}: the tour in <code>world/app.js</code> (<code>TOUR_STOPS</code>, <code>tourWatch</code>, <code>tourCode</code>), the rules in <code>world/rules/*.hz</code>, compiled ahead of time (<code>rules-aot.json</code>).</li>
<li><b>The recording</b>: the world-tour job’s run {R["run"]} on a GitHub runner, headless Chrome, a window 1280 by 813; seed {R["page"]["seed"]}; {NF(R["steps"])} steps. Each picture is the page at the stop, after 1.5 s for the code to scroll; the counts are each entry point’s calls since the run began.</li>
<li><b>The data</b>: <code>data/world-tour.json</code>, the job’s <code>result.json</code>: each stop’s moment and counts, and the rules’ text this report shows.</li>
<li><b>The drawing</b> (section {len(STOPS) + 3}): <code>data/draw/*.hz</code> and <code>data/draw/replayCalls.js</code>, the modules and the page’s replay as on hazeljs-examples {E(DP.get("commit", ""))}; <code>data/draw-parts.json</code>, the draw-parts job’s <code>result.json</code> (run {E(DP.get("run", ""))}): each part’s view; the pictures from its artifact, as WebP.</li>
</ul>
</main></body>'''
EXTRA = """
  figure.shot img { width: 100%; height: auto; border: 1px solid var(--line); border-radius: 8px; display: block; }
  details.more { margin: -6px 0 12px; } details.more summary { cursor: pointer; color: var(--muted); font-size: 0.92em; }
  table.nums td.l, table.nums th.l { text-align: left; }
  figure.pair .two { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
  figure.pair img { width: 100%; height: auto; border: 1px solid var(--line); border-radius: 6px; display: block; }
  @media (max-width: 640px) { figure.pair .two { grid-template-columns: 1fr; } }
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(DESC)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body)
def thumb(mode):
    dark = mode == "dark"
    bg, ink, mut, code, lit = ("#16181d", "#e8e6e3", "#a2a9b3", "#22262d", "#a16207") if dark else ("#ffffff", "#1f2328", "#5b6470", "#f3f4f6", "#fde047")
    lines = "".join(f'<rect x="16" y="{62 + i * 11}" width="{60 + (i * 37) % 70}" height="5" rx="2" fill="{mut}" opacity="0.6"/>' for i in range(10))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200"><rect width="320" height="200" fill="{bg}"/>'
            f'<text x="16" y="26" font="700 15px system-ui" font-family="system-ui,sans-serif" font-weight="700" font-size="15" fill="{ink}">Gnome world’s Hazel, a tour</text>'
            f'<text x="16" y="44" font-family="system-ui,sans-serif" font-size="10" fill="{mut}">{len(STOPS)} stops, the code beside the world</text>'
            f'<rect x="12" y="56" width="140" height="124" rx="6" fill="{code}"/><rect x="12" y="84" width="140" height="26" fill="{lit}" opacity="0.55"/>{lines}'
            f'<rect x="164" y="56" width="144" height="124" rx="6" fill="#8cc4ec"/><path d="M164 130 Q200 112 236 126 T308 120 V180 H164Z" fill="#6b4a2b"/>'
            f'<path d="M222 132 l6 -16 l6 16z" fill="#b91c1c"/></svg>\n')
for name, mode in [("thumb-light.svg", "light"), ("thumb-dark.svg", "dark"), ("thumb.svg", "light")]: open(os.path.join(HERE, "img", name), "w").write(thumb(mode))
json.dump({"title": TITLE, "blurb": DESC, "builds": {"game": f"hazeljs-examples main {R['commit']}, Gnome world {R['page']['version']}", "run": f"world-tour.yml run {R['run']}"},
           "files": ["data/world-tour.json", "data/draw-parts.json", "data/draw/*.hz", "gen076.py", "img/stop-*.webp", "img/draw-*.webp"]}, open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 076/index.html;", updated, len(STOPS), "stops")
