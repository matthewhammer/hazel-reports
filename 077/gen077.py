#!/usr/bin/env python3
"""^report(77): Gnome World's Hazel, Its Structure, and the Way to a Livelit. Matthew, 2026-11-30: "after finishing the ports of the
drawing code, let's look at the remaining JS code, and think about how we can move as much as possible into Hazel, the goal is
to....in a later step.... have a livelit for this entire Gnome World game"; "moving towards the MVP arch of Hazel would be helpful in
the final steps, perhaps?"; "when we finish moving as much as possible to Hazel, let's write a report about the structure of the
Hazel code, and how we can open a PR to do this as a livelit, and what to expect." Then: "do Next in the queue items."

Writes 077/index.html, data/meta.json and img/thumb*.svg from data/code.json (the Hazel modules and world/app.js, counted at
the commit survey.py counts, Gnome world 0.0.198 at first and 0.0.208 since 2026-12-01), data/survey.json (world/app.js's top-level
functions, each sized and put in a group by its name: the survey) and data/effects.json (its top-level pieces by what each needs from
the browser). Revised 2026-12-01, Matthew: "can we update it, and the blurb?"."""
import html, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
NF = lambda n: f"{n:,}"
CODE = json.load(open(os.path.join(HERE, "data", "code.json")))
SV = json.load(open(os.path.join(HERE, "data", "survey.json")))
EF = json.load(open(os.path.join(HERE, "data", "effects.json")))
NEED = {n["key"]: n for n in EF["needs"]}; ON = {n["key"]: n for n in EF["method_calls_on"]}
G = {g["key"]: g for g in SV["groups"]}
RL = sum(x["lines"] for x in CODE["rules"]); DL = sum(x["lines"] for x in CODE["draw"])
UL = sum(x["lines"] for x in CODE.get("step", [])) + sum(x["lines"] for x in CODE.get("page", []))   # (0.0.209 on: the update and the page, in world/step and world/page)
DL += UL   # (counted with the rest of the game's Hazel: every "Hazel is N lines" below)
RN = len(CODE["rules"]); DN = len(CODE["draw"])
JS = CODE["app_js"]
pct = lambda k: G[k]["share"]
twin = round(pct("twins") + pct("ported"), 1)

# ---- (2026-12-05, at 0.0.457) the 🌰 share's totals: the game's Hazel, the JavaScript it replaces, the base
CP0 = json.load(open(os.path.join(HERE, "data", "components.json")))
GAME = CP0["groups"][:-1]; BASEG = CP0["groups"][-1]
HZ = sum(r["hazel"] for g in GAME for r in g["rows"]); JR = sum(r["js"] for g in GAME for r in g["rows"]); BASE = CP0["base"]
NCOMP = sum(len(g["rows"]) for g in GAME); SHARE = round(100 * HZ / (HZ + BASE))
BK = {r["key"]: r["js"] for r in BASEG["rows"]}
ALL = [x for k in ["rules", "draw", "step", "page", "make"] for x in CODE.get(k, [])]
ALLL = sum(x["lines"] for x in ALL); ALLN = len(ALL)
def fig_share():
    sc = 520 / HZ; y = 34; out = []
    items = [(f"Hazel: {NCOMP} components, {len(GAME)} categories", HZ, "var(--good)", 0, True),
             ("the JavaScript they replace (kept: twins)", JR, "var(--muted)", 0, True),
             ("the base: no Hazel counterpart", BASE, "var(--warn)", 0, True)] + [(r["label"], r["js"], "var(--line)", 16, False) for r in BASEG["rows"]]
    for label, n, col, ind, bold in items:
        w = max(1.5, n * sc)
        out.append(f'<text x="{8 + ind}" y="{y + 13}"{" font-weight=" + chr(34) + "700" + chr(34) if bold else ""}>{E(label)}</text><rect x="330" y="{y}" width="{w:.1f}" height="16" rx="3" fill="{col}"/>'
                   f'<text class="small" x="{336 + w:.1f}" y="{y + 12}">{n // 1000}k</text>')
        y += 24 if bold else 20
    return (f'<svg class="fig" viewBox="0 0 900 {y + 10}" role="img" aria-label="The 🌰 share: the game’s Hazel, the JavaScript it replaces, and the base by kind">'
            f'<text class="small" x="8" y="18">Gnome world {E(CODE["version"])}, characters with comments left out: under 🌰 Most Hazel, {SHARE}% of the code running is Hazel</text>' + "".join(out) + "</svg>")
FIGS = fig_share()

# ---- (to 0.0.284) Figure 1 was the survey by name, a bar per group; kept for its data, no longer shown
ORDER = [("drawing", "var(--accent)"), ("twins", "var(--good)"), ("ported", "var(--good)"), ("glue", "var(--line)"), ("page", "var(--muted)"), ("checks", "var(--muted)"),
         ("update", "var(--warn)"), ("making", "var(--warn)"), ("other", "var(--line)")]
LABEL = {"drawing": "drawing still JavaScript", "twins": "JavaScript twins of Hazel", "ported": "drawing ported: baselines", "glue": "the page’s side of calling Hazel", "page": "the page: HUD, menus, input, tour",
         "checks": "saving, checks, the test bot", "update": "update around the rules", "making": "making the world", "other": "everything else"}
bars = []; y = 34
for k, col in ORDER:
    g = G[k]; w = g["share"] / 40 * 400
    bars.append(f'<text x="8" y="{y + 13}">{E(LABEL[k])}</text><rect x="250" y="{y}" width="{w:.1f}" height="18" rx="3" fill="{col}"/>'
                f'<text class="small" x="{256 + w:.1f}" y="{y + 13}">{g["share"]}% · {g["chars"] // 1000}k characters · {g["count"]} functions</text>')
    y += 28
FIG1 = (f'<svg class="fig" viewBox="0 0 900 {y + 14}" role="img" aria-label="world/app.js by group, share of its characters">'
        f'<text class="small" x="8" y="18">world/app.js, {NF(JS["chars"])} characters in {NF(SV["functions"])} top-level functions, by what each does (the share of the characters)</text>'
        + "".join(bars) + "</svg>")

# ---- Figure 2 (Matthew, 2026-12-01: "let's illustrate the code we have: Columns for JS and for Hazel, Rows for components, or groups
# of components (use an outline on the LHS of this list)"): each component's JavaScript and Hazel, side by side, on one scale
CP = json.load(open(os.path.join(HERE, "data", "components.json")))
def fig_code():
    rows = []; y = 58; X0, XJ, XH, W = 8, 340, 620, 250
    top = max(max(r["js"], r["hazel"]) for g in CP["groups"] for r in g["rows"]); sc = W / top
    k = lambda n: f"{n / 1000:.1f}k" if n < 10000 else f"{n // 1000}k"
    for gi, g in enumerate(CP["groups"]):
        tj = sum(r["js"] for r in g["rows"]); th = sum(r["hazel"] for r in g["rows"])
        rows.append(f'<text x="{X0}" y="{y + 13}" font-weight="700">{gi + 1}. {E(g["group"])}</text>'
                    f'<text class="small" x="{XJ}" y="{y + 13}" font-weight="700">{k(tj) if tj else "—"}</text>'
                    f'<text class="small" x="{XH}" y="{y + 13}" font-weight="700">{k(th) if th else "—"}</text>')
        y += 20
        for r in g["rows"]:
            tip = E(", ".join(r["files"]) + (" · " if r["files"] and r["js_top"] else "") + ", ".join(r["js_top"]))
            bj = r["js"] * sc; bh = r["hazel"] * sc
            rows.append(f'<g><title>{tip}</title><text class="small" x="{X0 + 18}" y="{y + 12}">{E(r["label"])}</text>'
                        + (f'<rect x="{XJ}" y="{y + 3}" width="{max(1.5, bj):.1f}" height="11" rx="2" fill="var(--muted)"/><text class="small" x="{XJ + max(1.5, bj) + 5:.1f}" y="{y + 12}">{k(r["js"])}</text>' if r["js"] else f'<text class="small" x="{XJ}" y="{y + 12}" fill="var(--muted)">—</text>')
                        + (f'<rect x="{XH}" y="{y + 3}" width="{max(1.5, bh):.1f}" height="11" rx="2" fill="var(--good)"/><text class="small" x="{XH + max(1.5, bh) + 5:.1f}" y="{y + 12}">{k(r["hazel"])}</text>' if r["hazel"] else f'<text class="small" x="{XH}" y="{y + 12}" fill="var(--muted)">—</text>')
                        + '</g>')
            y += 17
        y += 8
    head = (f'<text x="{X0}" y="20" font-weight="700">Gnome world {E(CP["version"])}: its code, component by component</text>'
            f'<text class="small" x="{X0}" y="38">characters, comments left out; one scale for both columns</text>'
            f'<text x="{XJ}" y="38" font-weight="700">JavaScript (world/app.js)</text><text x="{XH}" y="38" font-weight="700">Hazel (world/*/*.hz)</text>'
            f'<line x1="{XJ - 10}" y1="46" x2="{XJ - 10}" y2="{y}" stroke="var(--line)"/><line x1="{XH - 10}" y1="46" x2="{XH - 10}" y2="{y}" stroke="var(--line)"/>')
    return f'<svg class="fig" viewBox="0 0 900 {y + 6}" role="img" aria-label="Gnome world’s code by component: each component’s JavaScript and Hazel, in characters">' + head + "".join(rows) + "</svg>"
FIGC = fig_code()

# ---- Figure 3: how a step and a frame run now (a Hazlet), and the shape to move to (Hazel's model-view-update app)
def box(x, y, w, h, title, lines, cls="js"):
    fill = "var(--paper)" if cls == "js" else "color-mix(in srgb, var(--good) 16%, var(--paper))"
    stroke = "var(--line)" if cls == "js" else "var(--good)"
    t = "".join(f'<text class="small" x="{x + 10}" y="{y + 36 + 15 * i}">{E(l)}</text>' for i, l in enumerate(lines))
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}"/><text x="{x + 10}" y="{y + 20}"><tspan font-weight="700">{E(title)}</tspan></text>{t}'
def arrow(x1, y1, x2, y2, label="", dy=-6):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="var(--muted)" stroke-width="1.6" marker-end="url(#ah77)"/>'
            + (f'<text class="small" x="{mx}" y="{my + dy}" text-anchor="middle">{E(label)}</text>' if label else ""))
FIG2 = f'''<svg class="fig" viewBox="0 0 900 560" role="img" aria-label="Now: the page's JavaScript holds the state and calls Hazel's rules each step and Hazel's drawing each frame. Next: Hazel's app holds the model; update on each message, view each frame; the page only replays the drawing and passes events in.">
<defs><marker id="ah77" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="var(--muted)"/></marker></defs>
<text x="8" y="20"><tspan font-weight="700">Now, {CODE["version"]}: a Hazlet.</tspan> The page’s JavaScript owns the state and the loop; Hazel answers when called.</text>
{box(8, 36, 250, 150, "the page (world/app.js)", ["S: one mutable record, the world’s", "state; mat, bg, wat, shape… typed arrays", "the loop: requestAnimationFrame", "keys, touch, the pad; menus, HUD", "sound and music"])}
{box(350, 36, 250, 70, f"the rules: {RN} files, {NF(RL)} lines", [f"{CODE['entry_points']} entry points, compiled ahead of time"], "hz")}
{box(350, 116, 250, 70, f"the drawing: {DN} files, {NF(DL)} lines", ["each part an action on the arrays"], "hz")}
{box(660, 36, 232, 150, "the canvas", [f"replayCalls: {CODE['replay_calls']} calls by number", "into the pictures it keeps (the", "houses’, trees’, stones’, roots’);", "every layer drawn by Hazel"])}
{arrow(258, 66, 350, 66, "tick")}
{arrow(258, 150, 350, 150, "draw")}
{arrow(600, 150, 660, 150, "buffer")}
{arrow(350, 90, 258, 90, "results", 16)}
<text x="8" y="222"><tspan font-weight="700">Next: Hazel’s model-view-update app</tspan> (<tspan class="mono">Html.App</tspan>, on the livelits branch).</text>
<text x="8" y="240">Hazel owns the model and the loop’s logic; the page passes events in and plays the drawing.</text>
{box(8, 254, 250, 160, "Hazel: the model", ["the world: records, and the arrays", "and cells of hazelgrove/hazel#2873", "a seeded random generator", "the camera, the HUD’s numbers"], "hz")}
{box(350, 254, 250, 76, "Hazel: update", ["(msg, model) → model, Cmd", "Frame(t) | Key | Pointer | Menu"], "hz")}
{box(350, 340, 250, 74, "Hazel: view", ["model → Html: the HUD as Html,", "the world as one canvas node"], "hz")}
{box(660, 254, 232, 160, "the runtime (Hazel’s, in JS)", ["Sub: AnimationFrame, keys, resize", "Cmd: Random, PlayTone, Delay", "a canvas node: replays the buffer,", "keeps pictures painted once", "(new: not in Html.App yet)"])}
{arrow(258, 290, 350, 290, "the model")}
{arrow(600, 380, 660, 380, "buffer")}
{arrow(660, 290, 600, 290, "msgs")}
{arrow(475, 330, 475, 340, "")}
<text class="small" x="8" y="446">Green: Hazel. Plain: JavaScript. Above, the arrows are calls the page makes; below, the runtime’s, as Elm’s are. The ports so far moved the right-hand box’s drawing calls</text>
<text class="small" x="8" y="462">into Hazel and its state-writing out of the drawing (a lotus’s place, a faded beam, a petal’s dice), which is what the view below needs: a view writes nothing.</text>
<text class="small" x="8" y="490">An illustration of the structure, not a measurement.</text>
</svg>'''

# ---- the groups' table
WHAT_NEXT = {
  "drawing": "What is left needs a new technique: the frame’s own code (draw, 30k), the roots’ chunks (canvases composed onto each other), the ground’s textures and the vortex (a blend mode and text), by new buffer calls (a target canvas, clear, blend modes, canvas onto canvas, text) or by call; the rest is the canvas’s plumbing. The creatures, the houses, the trees, the rooms and their things, the clouds and the items are done (0.0.185 to 0.0.249).",
  "twins": "Nothing to port: each is the JavaScript of something already in Hazel, kept as the other choice in ⚙️ Hazel/JS Balance (⚡ for the rules) and as the baseline every measurement is a ratio to. In an app they stay out of it, in the page or the checks.",
  "ported": "The JavaScript baselines of the ported drawing (the creatures’ among them: drawRabbit, birdBody, drawVillager…) kept as the other choice and the checks’ reference.",
  "glue": "Building each module, calling it, replaying its buffer, choosing the way: there because the page calls Hazel; in an app, the runtime’s.",
  "page": "The HUD, the map and the menus become the view’s Html; keys, touch and the pad become subscriptions and messages; music needs more than Cmd.PlayTone (a port to the page’s synthesizer).",
  "checks": "Saving and restoring become the model’s own encoding (a save is a model); the bot and the timing stay in JavaScript, outside the app.",
  "update": "The JavaScript around the Hazel rules each step: hurt, travel, digging, the camera, coins, rainbows (the pebbles, the boulders, the caverns’ bats and fish, now Hazel’s in world/step, and the beavers’, in the rules). Each a small port into update, the rules it calls already Hazel; most only read the world and write its records, which Hazel’s field cells now do in place (section 3).",
  "making": "Making the world once: build, handMade, the villages, the wild. Already in Hazel in part (World.plan, World.ground, World.village); the rest is init.",
  "other": "Small helpers, the world’s geometry, constants: they go where their callers go.",
}
rows = "".join(f'<tr><td class="l"><b>{E(LABEL[k])}</b></td><td>{G[k]["share"]}%</td><td>{G[k]["chars"] // 1000}k</td><td>{G[k]["count"]}</td>'
               f'<td class="l">{", ".join(f"<code>{E(n)}</code> {c // 1000}k" for n, c in G[k]["top"][:6])}</td><td class="l">{E(WHAT_NEXT[k])}</td></tr>' for k, _ in ORDER)

WHAT_BASE = {
  "glue": "the runtime’s: an app has no page calling it part by part; most of it goes with the choice of ways",
  "switches": "gone in an all-Hazel app; kept in the page version, where the JavaScript is the checks’ second way",
  "checks": "stay in JavaScript, outside the app: the hooks the GitHub checks drive",
  "machinery": "the runtime’s: loading the library, compiling parts, the ahead-of-time parts (PR 5)",
  "files": "a save is the model, encoded; storing it, a command whose answer is a message",
  "state": "the model’s fields: the HUD’s, the timings’, the share’s",
  "menus:browser": "the view’s Html: layout, focus, the code view, the hero picker (^ticket(949))",
  "input:browser": "subscriptions: keys and pointers the substrate has; the pad (the Gamepad API) it does not",
  "tour:browser": "the view’s Html, and scrolling the code beside the game",
  "sound:browser": "a port to the page: the songs are more than <code>Cmd.PlayTone</code>",
  "update:browser": "handed in, as the rules take the clock and the dice",
  "page": "the page’s version, asked once (0.0.457)"}
base_rows = "".join(f'<tr><td class="l">{E(r["label"])}</td><td>{r["js"] // 1000}k</td><td>{round(100 * r["js"] / BASE)}%</td><td class="l">{WHAT_BASE.get(r["key"], "")}</td></tr>' for r in BASEG["rows"])
rules_rows = "".join(f'<tr><td class="l"><code>{E(x["file"])}</code></td><td>{x["lines"]}</td><td>{x["lets"]}</td></tr>' for x in sorted(CODE["rules"], key=lambda x: -x["lines"]))
draw_rows = "".join(f'<tr><td class="l"><code>{E(x["file"])}</code></td><td>{x["lines"]}</td><td>{x["lets"]}</td></tr>' for x in sorted(CODE["draw"], key=lambda x: -x["lines"]))

MAP = [("the world’s state: <code>S</code>, one record of dozens of fields, and its typed arrays", "the model: a record, its arrays and cells (#2873) as fields", "the arrays cross with no copy already; the records are what the converters read each call"),
       ("<code>tick</code>, 60 a second, calling the rules’ entry points and the update’s parts", "<code>update(Frame(t), model)</code>", "the rules and the update around them are Hazel (no base JavaScript of their own at 0.0.457), each an action writing the page’s objects through field cells"),
       ("keys, touch, the pad, the menu’s buttons", "<code>Sub.OnDocumentKeyDown</code>, <code>Attr.on_click</code>, … → messages", "the substrate has keys and pointers; the pad (the Gamepad API) it does not"),
       ("<code>draw()</code>: every layer by Hazel (100% since 0.0.431), the page replaying each buffer", "<code>view(model)</code>: Html for the HUD, one canvas node for the world", "needs a canvas node that replays a buffer and keeps pictures: the new piece"),
       ("<code>Math.random</code>, at many points in a step", "a seeded generator in the model (<code>Cmd.Random</code> is one number a message)", "the rules already take their random numbers handed in; the caverns’ life reads them from a ring the page fills, shared with its JavaScript, so the two stay the same to the bit"),
       ("Web Audio: the music’s synthesizer, the sounds", "<code>Cmd.PlayTone</code>, or a port to the page", "the songs are more than tones: a port"),
       ("saving to IndexedDB, restoring", "a save is the model, encoded", "the world-save check already holds the encoding to a digest"),
       ("the ⚙️ panel’s choices, Hazel or JavaScript, part by part", "gone in the app: all Hazel; the choices stay in the page version, set one by one or at a stroke (🎛️ Mixture, 🟨 All JavaScript, 🌰 Most Hazel, since 0.0.215)", "the JavaScript twins become the checks’ references; CI already runs the game both ways and holds them equal"),]
map_rows = "".join(f'<tr><td class="l">{a}</td><td class="l">{b}</td><td class="l">{c}</td></tr>' for a, b, c in MAP)

GAPS = [("A canvas in the view", f"Html.App draws Html; a frame of Gnome world is tens of thousands of canvas calls, too many for Html nodes to diff. Either the view has one node whose content is a command buffer the runtime replays (the {CODE['replay_calls']} calls this work settled on, and pictures painted once and placed by number), or Hazel calls the canvas’s methods itself, as an action (section 3): no buffer, no replay, but a view that is not data.", "a new Html node and its runtime, about the size of the page’s replayCalls (11k characters); or one builtin, <code>call</code>, on trial"),
        ("An update that acts on the model in place", "Html.App’s update returns a new model. Gnome world’s model is mostly arrays (896 by 208, 186,368 tiles, an array for each of their kind, background, slope, water, gems…) and records of creatures; copying them each step costs more than the step. With #2873’s arrays, cells and actions, update can be an action, <code>(msg, model) → Act(Cmd)</code>, writing the model in place: the arrays as the drawing reads them, and the records through field cells, <code>Obj(T)</code>, which already write a page’s own objects in place (section 3).", "a change to the App runtime: run update as an action"),
        ("The jit in the app’s runtime", "The editor runs an App by evaluating it; 60 steps a second of the rules need them compiled. The page compiles the rules ahead of time with hazel-jit (#2859); the App runtime must run compiled code too, or the game is a slideshow in the editor.", "the App runtime calling hazel-jit’s output, as hazeljs does"),
        ("The model is not program text", "A livelit’s update writes its model into the program text, at each event (PLDI ’21, and Hazel’s livelits). A world of 186,368 tiles changing 60 times a second cannot be text. So the livelit’s model is the game’s settings (seed, level, hero, choices) and maybe a saved world; the running world is the app’s, in memory.", "a design choice, Cyrus’s to make; the two layers below"),
        ("The view must not write the model", "In the app, <code>view</code> is a function of the model, run when the runtime likes, or not at all while hidden; a livelit’s view the more so. The page’s drawing wrote the game’s state in places: a lotus’s place, a faded beam forgotten, a petal’s dice, and the trees’ roots, grown as the view came to them, which steer the water and which the gnome climbs. The CI run’s two ways parted by one drawing more in one of them (0.0.216); since 0.0.217 the roots grow in the step. And the camera moves only in the page’s frames and drawings, while the villagers and the creatures step only near it, drawing from the world’s dice: so where the view is, and how often it is drawn, decides who steps, and with them the wind’s gusts and the water (the run parted again by step 400 until both ways drew alike). In an app the camera is model, moved by update; a creature’s stepping cannot hang on the view. Every such write and read must move into the update.", "a discipline, now checked: the CI run fails if the all-JavaScript and Most-Hazel worlds part, its checkpoints every 200 steps naming what parted (the water, the tiles, the roots, the wind, the rain, the gnome)"),
        ("The stack, when the editor builds the program", "Each drawing part met the browser’s stack: a long chain of binds, a preamble of 31 types, or a module of 70 top-level definitions overflowed it while building, and the parts were split or bundled to fit (^report(75)). The whole game as one program in the editor is larger than any one part.", "the same discipline (short functions, only the types used), and the library’s compiler nesting less")]
gap_rows = "".join(f'<tr><td class="l"><b>{E(a)}</b></td><td class="l">{b}</td><td class="l">{E(c)}</td></tr>' for a, b, c in GAPS)

PRS = [("1", "hazelgrove/hazel#2873, arrays, cells and actions", "open, for dev; the seven bugs of Cyrus’s review fixed (12-04, 12-05), his design questions open", "the model’s arrays and an update that acts in place"),
       ("2", "hazelgrove/hazel#2859, hazel-jit, stacked on it, and hazelgrove/hazel#2857, hazeljs, the npm package, on that", "open; the six bugs of Cyrus’s review fixed; hazeljs published from #2857", "compiled rules and drawing; the runtime the app needs"),
       ("3", "the livelits, with the Html.App substrate, into dev", "settled to land (Cyrus, 2026-11-05); how, in one PR or several, open", "Html, Attr, Cmd, Sub and App; livelits’ definitions"),
       ("4", "new: a canvas for Html.App: a node that replays a buffer and keeps pictures, or <code>call</code>, a host’s method as an action", "<code>call</code> and <code>callback</code> in hazeljs (hazelgrove/hazel#2875); the node to write, on the livelits work", "the view of a game; small examples first (the Polygons slides), then Gnome world"),
       ("5", "new: the App runtime runs update as an action, compiled", "to write; needs 1 to 4", "60 updates a second over arrays"),
       ("6", "new: Gnome world in hazel-programs, an App, and <code>^gnome_world</code>, its livelit", f"to write; the game’s Hazel ({NF(ALLL)} lines), every category of it", "the example; the livelit’s model is the settings, its view the running game")]
pr_rows = "".join(f'<tr><td>{a}</td><td class="l">{b}</td><td class="l">{E(c)}</td><td class="l">{E(d)}</td></tr>' for a, b, c, d in PRS)

TITLE = "JS into Hazel for JIT, and Challenges for Hazel Livelits"
DESC = (f"Gnome world after seventeen parts of its drawing were ported: its Hazel is {NF(RL + DL)} lines in {RN + DN} files, the rules ({NF(RL)} lines, "
        f"{CODE['entry_points']} entry points) and the drawing ({NF(DL)} lines, every part pixel for pixel the JavaScript’s). A survey of the {NF(SV['functions'])} functions of JavaScript still in "
        f"world/app.js: {pct('drawing')}% is drawing not yet ported (the creatures most of it), {twin}% is JavaScript twins of what is now Hazel, kept as choices and baselines, "
        f"{pct('page')}% the page’s HUD, menus and input, {pct('update')}% the update around the rules. The shape to move to is Hazel’s model-view-update app (Html.App, on the livelits branch); "
        f"what it lacks for a game: a canvas node that replays a buffer and keeps pictures, an update that acts on arrays in place, the jit in its runtime. "
        f"A livelit whose model in the program text is the game’s settings, and the PRs, in order, that get there, with what to expect.")

# (2026-12-01) the card's blurb, at most 50 words, from blurbs.json: the page's description too
sys.path.insert(0, os.path.join(ROOT, "tools")); import blurbs as BLURBS; DESC = BLURBS.get("077") or DESC

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 077 · JavaScript into Hazel, and livelits · 2026-11-30, rewritten 2026-12-01, revised {updated} MST (at Gnome world {CODE["version"]}) · <span class="wip">work in progress</span> · after report 076</p>
<h1>{TITLE}</h1>
<p class="sub">Matthew, 2026-12-01: “let’s rewrite 77 to refocus it: keep the figures, and the context for them. But the story is different, and maybe the title: ‘JS into Hazel for JIT, and challenges for Hazel livelits.’” Before that, 2026-11-30: “after finishing the ports of the drawing code, let’s look at the remaining JS code, and think about how we can move as much as possible into Hazel, the goal is to....in a later step.... have a livelit for this entire Gnome World game”, and “moving towards the MVP arch of Hazel would be helpful in the final steps, perhaps?” First written at Gnome world 0.0.198 as a survey of its structure; rewritten at {CODE["version"]} around two questions: how a JavaScript program goes into Hazel, compiled by hazel-jit, and what a whole game asks of Hazel’s livelits. Revised at {CODE["version"]} (2026-12-05), after every category of the game was taken to Hazel.</p>
<p><b>In short: Gnome world went into Hazel a part at a time, each part a Hazel module compiled by hazel-jit to JavaScript and held, bit for bit, to the JavaScript it replaces; at {CODE["version"]} every category of the game is Hazel, {SHARE}% of the code running under 🌰 Most Hazel.</b> Its Hazel is {NF(ALLL)} lines in {ALLN} files: the rules, the update around them, the making of the worlds, the drawing, the HUD, the speed runs, the rides, the input, the menus’ logic, the music’s choices, the tour and the constant tables. What stays JavaScript ({BASE // 1000}k characters) is the page’s side of calling Hazel, the ⚙️ switches between the two ways, the checks’ hooks, and the browser’s halves: the DOM, Web Audio, the pad, timers. Drawing everything in Hazel takes about what drawing everything in JavaScript does: a median 10.0 ms a frame against 9.6, both at 60 frames a second (one GitHub runner, Matthew’s save’s speed run). What made it possible, in the language: arrays, cells and actions (#2873), field cells that write the page’s own objects in place, Float compiled to JavaScript’s own numbers, and <code>call</code> and <code>callback</code> with the host objects they reach (#2875, ^report(83)). What a whole game asks of Hazel’s livelits: a canvas node in the view, an update that acts on arrays in place, the jit in the app’s runtime, and a livelit whose model in the program text is the game’s settings (section 5).</p>

<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#today">Gnome world today</a>: the 🌰 share, and the code component by component, Hazel and the JavaScript it replaces side by side.</li>
<li><a href="#port">How JavaScript goes into Hazel</a>: a part at a time, each held to its twin; the checks, the CI run both ways, the two versions changed together where it helped, and what the checks found.</li>
<li><a href="#effects">What Hazel needed, and needs, from the browser</a>: cells write the page’s objects; <code>call</code> and <code>callback</code> (#2875) reach the rest.</li>
<li><a href="#survey">The JavaScript still to move</a>: none of the game’s own: the base, what it is, and what each kind would take in an app.</li>
<li><a href="#livelits">Challenges for Hazel livelits</a>: the shape to move to, each piece’s place in it, six gaps, and the livelit’s two layers.</li>
<li><a href="#prs">The PRs, in order, and what to expect</a>.</li>
<li><a href="#method">How this was made</a>.</li>
</ol>

<h2 id="today">1. Gnome world today</h2>
<p><b>Gnome world is a Hazlet whose game is all Hazel: its rules, its update, the making of its worlds, its drawing, the HUD, the speed runs, the rides, the input, the menus’ logic, the music’s choices, the tour and its constant tables are Hazel programs the page calls; what stays JavaScript is the page’s side of calling them and what only a browser does.</b> (A Hazlet is our word for Hazel inside a JavaScript program’s event handlers, ^report(37); Messed Up Dress Up was the first.) Its Hazel is {NF(ALLL)} lines in {ALLN} files: the rules ({RN} files, {NF(RL)} lines, one program whose tail names {CODE["entry_points"]} entry points, compiled ahead of time on GitHub; ^report(76) tours them), and the parts, each a program of one or a few modules built from <code>world/draw</code>, <code>world/step</code>, <code>world/page</code>, <code>world/make</code>, <code>world/sound</code> and <code>world/data</code>, compiled ahead of time too (<code>parts-aot.json</code>) and each a choice in ⚙️ Hazel/JS Balance (^report(75)). By the 🌰 share’s accounting (the HUD’s bar, <code>node/hazel-share.mjs</code>), {NCOMP} components in {len(GAME)} categories are Hazel, {HZ // 1000}k characters against the {JR // 1000}k of JavaScript they replace, which stays as the other choice and the checks’ reference; the base, JavaScript with no Hazel counterpart, is {BASE // 1000}k (section 4). Under 🌰 Most Hazel, {SHARE}% of the code running is Hazel. The JavaScript is <code>world/app.js</code>, {NF(JS["lines"])} lines and {NF(JS["chars"])} characters, at Gnome world {CODE["version"]} (hazeljs-examples {CODE["commit"]}).</p>
<figure class="fig">{FIGS}
<figcaption>Figure 1. The 🌰 share at Gnome world {CODE["version"]}: the game’s Hazel, the JavaScript it replaces (kept as twins), and the base, the JavaScript with no Hazel counterpart, by kind; characters with comments left out (section 7).</figcaption></figure>
<figure class="fig">{FIGC}
<figcaption>Figure 2. The game’s code, component by component, from the 🌰 share: each component’s JavaScript (grey) and its Hazel (green), in characters with comments left out, on one scale, by category; last, the base, the JavaScript with no Hazel counterpart, by kind. The JavaScript beside a Hazel bar is kept on purpose, the other choice in ⚙️ Hazel/JS Balance and the reference every check holds the Hazel to. The Hazel runs about twice the JavaScript’s length: its types written out, and each canvas call a write into the buffer.</figcaption></figure>
<details class="more"><summary>the rules, file by file ({NF(RL)} lines)</summary><div class="wrap"><table class="nums"><thead><tr><th class="l">file</th><th>lines</th><th>top-level lets</th></tr></thead><tbody>{rules_rows}</tbody></table></div></details>
<details class="more"><summary>the drawing, file by file ({NF(DL)} lines)</summary><div class="wrap"><table class="nums"><thead><tr><th class="l">file</th><th>lines</th><th>top-level lets</th></tr></thead><tbody>{draw_rows}</tbody></table></div></details>

<h2 id="port">2. How JavaScript goes into Hazel</h2>
<p><b>A part at a time: the JavaScript of a part is written again as a Hazel module, compiled by hazel-jit, chosen in ⚙️ Hazel/JS Balance beside the JavaScript it replaces, and held to it, call for call, pixel for pixel or field for field, before the next part.</b> The JavaScript is not deleted: it is the other choice, the baseline every measurement is a ratio to (^report(75)), and the reference every check compares with.</p>
<ul>
<li><b>The rules first</b> (weeks ago): the gnome’s step, the creatures’ minds, the water, compiled ahead of time on GitHub and called each step; ⚡ swaps in their plain JavaScript.</li>
<li><b>Then the drawing</b>: twenty-seven parts, each an action reading the world’s arrays in place and writing the canvas’s calls into the page’s buffer, which the page replays (^report(75), toured in ^report(76)); every pixel the same, most within 1.5 times the JavaScript’s time. And the first of the pictures the page paints once and keeps: the houses’ (0.0.230, draw/Houses.hz), their calls replayed into the picture’s own canvas; every house the styles make, 4,416 of them, painted both ways in Node, 4.8 million calls the same. Then the trees’ and bushes’ (0.0.233 to 0.0.235, draw/Trees.hz and draw/PinesWillows.hz): leafy trees with limbs grown and lit as the page grows them, pines, willows, tall trees and bushes, 2,936 pictures, 1.1 million calls the same; Hazel has no <code>atan2</code> or <code>hypot</code>, so both versions now use the same <code>sqrt</code> and <code>atan</code> formulas, and the trees’ module, at 97 top-level lets, was split in two when building it overflowed the browser’s stack (hazelgrove/hazel#2874). Then, to the milestone Matthew set (“100% of all draw code first”), everything else that ports without a new technique (0.0.237 to 0.0.249): the great and fallen trees, the props’ roots, the rooms and their things, the house fronts, the lodges, the clouds, the confetti, the compass and the cat head, the pebbles, the stones and edges, and the lightning’s flash (a new buffer call, setTransform), each with a call-for-call check in Node.</li>
<li><b>Now the update around the rules</b>: the pebbles (0.0.209), the boulders (0.0.210), the caverns’ bats and fish (0.0.211) and the beavers (0.0.212); then the drift (0.0.250, 0.0.253, 0.0.254: trees growing, beavers easing, smoke, sparks, leaves, the camera) and what a step takes (0.0.251, 0.0.252, 0.0.255: coins, rainbow clouds, the vortex, hearts back), each an action that writes the page’s own objects through field cells, checked field by field after every step in Node. Where a step makes something new (sparks, bursts) or plays a sound, Hazel writes what changed and the page, seeing it, does the rest.</li>
<li><b>Both ways at a stroke, and how much is Hazel</b>: ⚙️ Hazel/JS Balance has 🎛️ Mixture, 🟨 All JavaScript and 🌰 Most Hazel (0.0.215), every part compiled ahead of time on GitHub so Most Hazel starts as fast as all JavaScript (0.0.227), and the HUD’s 🌰 bar says what share of the code running is Hazel (0.0.230; 57% under Most Hazel at 0.0.255, {SHARE}% at {CODE["version"]}, in characters with comments left out, recounted each release); and on every change CI plays the speed run both ways in Chrome, drives every ride by its keys, and fails if a Hazel part does not build, a ride does not move, or the two worlds part (0.0.214; Matthew: “we want to speedrun with all JS and speedrun with maximum Hazel, as part of gnome world CI”).</li>
<li><b>Then the rest, to 100%</b> (0.0.256 to {CODE["version"]}; Matthew: “push categories to 100%”): every category of the 🌰 share taken to no JavaScript of its own. The making of the worlds (<code>world/make</code>), the speed runs’ bot and each level’s run (<code>Run*.hz</code>, <code>LevelRun.hz</code>, <code>LevelWalk.hz</code>), the HUD (<code>draw/Hud*.hz</code>), the rides (<code>Drive.hz</code>, <code>Ride.hz</code>, <code>RideState.hz</code>), the input as a Hazel sum type with its router (<code>page/Input.hz</code> and the controller’s modes), the menus’ logic, the music’s choices (<code>sound/Dj.hz</code>), the tour, the trophies and the dreams, and the constant tables (<code>data/Tables.hz</code>, 36 of them, the page’s filled from Hazel’s). Each with its check in Node or Chrome, every call or field the same. A module whose build overflowed the browser’s stack was split, by building prefixes of its lets to find the deep one; a part of several programs builds them all or falls back to JavaScript whole.</li>
<li><b>Both versions changed together, where it eased the port</b> (Matthew: “if it’s helpful to revise both versions to help ease the port challenges, please let me know”): the caverns’ dice drawn from one ring both read, and distances by <code>sqrt</code> where <code>Math.hypot</code> may differ in the last bit; a felled tree’s pile and pieces kept on the tree, so the beavers’ step only writes fields; the roots grown in the step, not by the drawing.</li>
<li><b>What the checks found</b>: two faults in the page itself, unseen by play. The carpet’s drawing had a function named as the carpet’s flight (<code>carpetStep</code>), and the jellyfish’s likewise; the second of a name replaced the first, so neither ride had moved since 0.0.205 (CI now fails on a name declared twice). And the trees’ roots grew as the view came to them, so a slow computer grew them later and the water and the gnome’s climbing followed: the CI run’s two ways parted because one drew the world once more (0.0.217 grows them in the step). Then the same run found the camera: it moves only as the page draws, and the creatures step only near it, so one drawing more changed who stepped, the dice, the wind and the water. Since the run draws alike both ways, the two agree at all 60 checkpoints of 12,000 steps. Both are lessons for livelits (section 5): the view must neither write the model nor be read by the update.</li>
</ul>

<h2 id="effects">3. What Hazel needed, and needs, from the browser</h2>
<p><b>Of the JavaScript with no Hazel counterpart, sorted by the strongest thing each piece needs from the browser, {NEED["logic"]["share"]}% needs nothing but logic over the state and cells to write it, and {NEED["method"]["share"]}% needs a method called on a browser object: {ON["canvas"]["share"]}% on the canvas. Cells write a page’s own objects in place; <code>call</code> makes the method calls, and <code>callback</code> the callbacks (^report(78), #2875): with the two, no piece is out of Hazel’s reach in kind, and the ports since 0.0.256 used them throughout.</b> Callbacks into Hazel ({NEED["callback"]["share"]}%) and results that come later ({NEED["async"]["share"]}%) are the rest: the first by <code>callback</code>, the second by <code>call</code> on the promise’s <code>then</code> with a callback; in the app, the subscriptions and commands are their shape.</p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">what a piece needs, at most</th><th>share</th><th class="l">the largest</th><th class="l">in Hazel today</th></tr></thead><tbody>
<tr><td class="l">logic over the state; cells to write it</td><td>{NEED["logic"]["share"]}%</td><td class="l">{", ".join(f"<code>{E(n)}</code>" for n, c in NEED["logic"]["top"][:4])}</td><td class="l">yes: arrays, and records through field cells</td></tr>
<tr><td class="l">a property set on a browser object</td><td>{NEED["property"]["share"]}%</td><td class="l">{", ".join(f"<code>{E(n)}</code>" for n, c in NEED["property"]["top"][:3])}</td><td class="l">yes: a field cell runs the property’s setter (<code>fillStyle</code>, <code>lineWidth</code>)</td></tr>
<tr><td class="l">a method called: on the canvas</td><td>{ON["canvas"]["share"]}%</td><td class="l">{", ".join(f"<code>{E(n)}</code>" for n, c in ON["canvas"]["top"][:4])}</td><td class="l">by the buffer and the page’s replay; directly, with <code>call</code></td></tr>
<tr><td class="l">… on the DOM, audio, storage</td><td>{round(ON["dom"]["share"] + ON["audio"]["share"] + ON["storage"]["share"] + ON["speech/pad/files"]["share"], 1)}%</td><td class="l">{", ".join(f"<code>{E(n)}</code>" for n, c in (ON["dom"]["top"][:1] + ON["audio"]["top"][:1] + ON["storage"]["top"][:1]))}</td><td class="l">with <code>call</code> and <code>host</code></td></tr>
<tr><td class="l">… only the clock or the dice</td><td>{ON["clock or dice only"]["share"]}%</td><td class="l">{", ".join(f"<code>{E(n)}</code>" for n, c in ON["clock or dice only"]["top"][:3])}</td><td class="l">handed in, as the rules take them now; or <code>call</code> on <code>performance</code> and <code>Math</code></td></tr>
<tr><td class="l">a callback into Hazel (events, frames, timers)</td><td>{NEED["callback"]["share"]}%</td><td class="l">{", ".join(f"<code>{E(n)}</code>" for n, c in NEED["callback"]["top"][:3])}</td><td class="l">with <code>callback</code> (the input’s listeners hand Hazel its values); in the app, subscriptions</td></tr>
<tr><td class="l">a result that comes later (IndexedDB, fetch, building Hazel)</td><td>{NEED["async"]["share"]}%</td><td class="l">{", ".join(f"<code>{E(n)}</code>" for n, c in NEED["async"]["top"][:3])}</td><td class="l">with <code>call</code> on the promise’s <code>then</code> and a <code>callback</code>; in the app, a command whose answer is a message</td></tr>
</tbody></table></div>
<ul>
<li><b>Cells write the page’s objects in place.</b> A list of the page’s own objects handed to compiled Hazel as <code>Obj(T)</code> is written field by field with <code>field(o, "x") := v</code>: the same objects, fields Hazel does not know left alone, numbers as full doubles; and a field cell runs a setter on the object’s prototype, so a canvas’s <code>fillStyle</code> is set from Hazel today. One condition: a field must already be on the object (a pebble has no <code>floor</code> until it lands, so it would need one from the start). The update’s pieces that only read the world and write records, the pebbles first, need nothing new.</li>
<li><b>A method call, and a call back: <code>call</code> and <code>callback</code>.</b> <code>call(o, "m", args)</code>, an action the jit compiles to <code>o.m(…)</code>, and <code>callback(f)</code>, a function the browser can call that runs <code>f</code>’s action, came into hazeljs by hazelgrove/hazel#2875, with <code>host</code>, <code>construct</code>, <code>defined</code>, <code>field_or</code>, <code>try_act</code> and the rest (^report(78) is their report, ^report(83) the manual for porting with them). The ports since 0.0.256 use them throughout: the HUD’s text by the canvas’s own methods, the menus’ DOM, the trophies’ records. Measured on the birds, <code>call</code> drew every pixel the same in Chrome at about 1.12 times the buffer’s time. Two traps the ports found and the library now takes (trial branches, for Matthew to merge): an array declared <code>Obj(T)</code> was refused at the boundary, and a null for one sent the call the slow way, which read a world that refers to itself until the stack overflowed (^ticket(985), ^ticket(932)).</li>
<li><b>Beside it, smaller</b>: numbers written as text as JavaScript writes them (a colour’s <code>rgba(…, 0.55)</code>: <code>string_of_float</code>, compiled since 12-02 as js_of_ocaml prints it), which the buffer avoided by sending numbers; <code>new</code>, or the page’s own makers handed in (a canvas painted once, a <code>Path2D</code>); and bit operations, for the page’s dice and the caverns’ hash.</li>
</ul>
<p class="note">By pattern, over the {NF(EF["pieces"])} top-level pieces with no Hazel counterpart ({NF(EF["chars"])} characters, comments out; the twins and the ported drawing’s baselines left out); each counted once, under the strongest need it shows (section 7).</p>

<h2 id="survey">4. The JavaScript still to move</h2>
<p><b>None of the game’s own: at {CODE["version"]} every category of the 🌰 share has no base JavaScript, and the {BASE // 1000}k characters left with no Hazel counterpart are the page’s side of calling Hazel and what only a browser does.</b> The largest is calling Hazel ({BK.get("glue", 0) // 1000}k: building the parts, calling them, replaying their buffers, and a dispatcher for each call that chooses Hazel or JavaScript), there because the page calls Hazel at all; then the ⚙️ switches ({BK.get("switches", 0) // 1000}k) and the checks’ hooks ({BK.get("checks", 0) // 1000}k), which exist because the page keeps both ways; and the browser’s halves of the input, the menus, the tour, the sound and the update ({sum(n for k, n in BK.items() if k.endswith(":browser")) // 1000}k together): the DOM, the Gamepad API’s polling, touch timers, Web Audio, the browser’s voices.</p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">the base, by kind</th><th>characters</th><th>of the base</th><th class="l">in an app</th></tr></thead><tbody>{base_rows}</tbody></table></div>
<p class="note">By node/hazel-share.mjs: a component claims its JavaScript by name patterns; a dispatcher’s own lines, through its call to Hazel, count as glue and its JavaScript twin with its component; what no component claims is the base, put in a kind by name. Honest to within a few thousand characters (^ticket(984), ^ticket(987) found and fixed what had hidden behind dispatchers).</p>

<h2 id="livelits">5. Challenges for Hazel livelits</h2>
<p><b>A whole game as a livelit asks more of Hazel than a slider or a colour: a model of arrays changing sixty times a second, a view of tens of thousands of canvas calls, an update that must be compiled to keep up, and a world that must not depend on how it is drawn.</b> The shape to move to, each piece’s place in it, the gaps, and the livelit’s two layers.</p>
<h3 id="shape">The shape now, and the shape to move to</h3>
<p><b>Now the page owns the state and the loop, and calls Hazel; in the shape to move to, Hazel owns the model and the logic, and the page only passes events in and plays the drawing.</b> Hazel has that shape already, on the livelits branch (hazelgrove/hazel#2635, settled to go into dev): <code>Html.App</code>, an Elm-style app of <code>init</code>, <code>update : (msg, model) → (model, Cmd)</code>, <code>view : model → Html</code> and <code>subs : model → Sub</code>, with subscriptions to animation frames, keys and resizes, and commands for random numbers, tones and delays. The ports so far have moved toward it twice over: each part of the drawing is a view of the world, and where the page’s drawing wrote the game’s state (a lotus’s place, a faded beam forgotten, a petal’s dice), the Hazel draws only and the state is written by the page, as an update would.</p>
<figure class="fig">{FIG2}
<figcaption>Figure 3. How a step and a frame run now (above), and in Hazel’s model-view-update app (below). An illustration of the structure: the boxes’ contents are the page’s and the substrate’s own names.</figcaption></figure>

<h3 id="map">Gnome world as an app</h3>
<p><b>Every piece of the page has a place in the app; some need something the app does not have yet (the gaps, next).</b></p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">now, in the page</th><th class="l">in Hazel’s app</th><th class="l">what it takes</th></tr></thead><tbody>{map_rows}</tbody></table></div>

<h3 id="gaps">What the app lacks for a game</h3>
<p><b>Six gaps: three are new code in Hazel (a canvas node, or <code>call</code>; update as an action; the jit in the app’s runtime), one is a design choice (the model is not the program text), and two are disciplines this work keeps and checks (the stack; a view that never writes the model).</b></p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">gap</th><th class="l">why</th><th class="l">its size</th></tr></thead><tbody>{gap_rows}</tbody></table></div>
<p>What the ports measured says Hazel’s own computing will not be the cost: most parts are within 1.5 times the JavaScript’s time, the rest a fraction of a millisecond more a frame, and Hazel’s part of a part is under a millisecond. The costs are at the edges: converting fresh records each call (the bits flying, ^report(75)), and the page replaying the buffer (most of the birds’ 1.56 times); then, in the editor, evaluating rather than compiling.</p>

<h3 id="livelit">Gnome world as a livelit</h3>
<p><b>Two layers: a livelit, <code>^gnome_world</code>, whose model in the program text is the game’s settings, and whose view is the running game, an app with its own model in memory.</b> A livelit’s model is written into the program text at each of its updates, so that undo, save and reload keep it (the livelits’ design, after Omar et al., PLDI 2021). That suits a slider or a colour; it cannot hold a world of 186,368 tiles changing 60 times a second. So:</p>
<ul>
<li><b>The livelit’s model</b>: the seed, the level, the hero, the parts in Hazel or JavaScript, the speed; perhaps a saved world, as the page’s save is now, written when the player saves, not each step. Revealed, it reads as a record (read-only, as Cyrus set for livelits, 2026-10-03).</li>
<li><b>Its view</b>: the app, running: its <code>init</code> builds the world from the livelit’s model, its update runs at each frame, its view draws the canvas and the HUD.</li>
<li><b>Its expansion</b>: a value of the game for the program around it, for example the world’s summary (points, gems found, the time), a <code>Functional</code> expansion; the program can then compute with a game played in the editor.</li>
</ul>
<p>The rules and the drawing stay modules, as now: the livelit’s definition opens them; nothing of their structure changes.</p>

<h2 id="prs">6. The PRs, in order, and what to expect</h2>
<p><b>Three PRs are open or settled and three are to write; the game itself comes last, as an example in hazel-programs.</b></p>
<div class="wrap"><table class="nums"><thead><tr><th>#</th><th class="l">PR</th><th class="l">where it is</th><th class="l">what it gives the game</th></tr></thead><tbody>{pr_rows}</tbody></table></div>
<p>What to expect:</p>
<ul>
<li><b>Size</b>: the game’s Hazel is {NF(ALLL)} lines in {ALLN} files; the example would be the largest Hazel program in hazel-programs by far.</li>
<li><b>Speed</b>: in the page, compiled, drawing everything in Hazel takes a median 10.0 ms a frame against all JavaScript’s 9.6 (p90 23.9 against 21.1), both at 60 frames a second, and the steps a frame 5.5 ms against 7.0: one GitHub runner, Matthew’s save’s speed run, the GPU’s work flushed before each part (node/draw-parts.mjs at Gnome world 0.0.456). That run also found the page asking its version with two DOM queries every step, 27% of the page’s thread under all JavaScript; 0.0.457 asks once. In the editor the game can keep up only once PR 5 runs the compiled code; until then it is a check of meaning, not of speed.</li>
<li><b>The checks come along</b>: every part has a call-by-call check in Node and a pixel check in Chrome against the JavaScript, every piece of the update a field-by-field check in Node; and since 0.0.214, on every change to the game, CI runs the speed run twice in Chrome, all JavaScript and Most Hazel, drives every ride by its keys, and fails if a part does not build, a ride does not move, or the two worlds part (Matthew: “we want to speedrun with all JS and speedrun with maximum Hazel, as part of gnome world CI”). They are how the app version is held to the page’s.</li>
<li><b>Review</b>: PRs 4 and 5 change the livelits’ substrate, Cyrus’s design; they should come with small examples first (a canvas of polygons, a falling-sand toy over arrays) and the game after.</li>
<li><b>Risk</b>: the stack when the editor builds a program this large (section 5); the record conversions at the runtime’s boundary; the music, which is more than tones.</li>
</ul>
<p class="note">Next in this work, before the PRs: every level’s run played whole both ways on GitHub (^ticket(963)); the menus’ browser half by host calls, if wanted (^ticket(949)); the library’s two fixes merged up the stack (^ticket(985), ^ticket(932)); then the app’s shape (section 5). This report is revised as they land.</p>

<h2 id="method">7. How this was made</h2>
<ul>
<li><b>The counts</b> (<code>077/survey.py</code>, <code>data/code.json</code>): the files of <code>world/rules/</code>, <code>world/draw/</code>, <code>world/step/</code> and <code>world/page/</code> at hazeljs-examples {CODE["commit"]} (Gnome world {CODE["version"]}), their lines and top-level <code>let</code>s; <code>world/app.js</code>’s size; the rules’ tail, its {CODE["entry_points"]} names.</li>
<li><b>The share</b> (<code>data/components.json</code>, from hazeljs-examples’ <code>world/hazel-share.json</code>, which node/hazel-share.mjs writes on each release): each top-level function of <code>world/app.js</code> sized in characters, comments left out; a component’s JavaScript the functions its patterns name, its Hazel the files it builds from; a dispatcher’s own lines glue; what no component claims, the base, by kind. Figures 1 and 2 and section 4 are its numbers, the HUD’s 🌰 bar their sum. The survey by name this report used to 0.0.284 (<code>data/survey.json</code>, each function in a group by a pattern on its name) is still written, and section 3’s needs are counted over its pieces.</li>
<li><b>The needs</b> (<code>data/effects.json</code>): each top-level piece of <code>world/app.js</code> (a function, or the statements to the next one) counted once, under the first of these its text matches: a result that comes later (<code>await</code>, <code>.then</code>, IndexedDB, <code>fetch</code>), a callback into the page (<code>addEventListener</code>, <code>requestAnimationFrame</code>, timers), a method called on a browser object (the canvas’s, the DOM’s, Web Audio’s, storage, <code>Math.random</code>, <code>performance.now</code>), a property set; else logic. The cells’ and <code>call</code>’s behaviour: tested in Node on the library Gnome world loads, and on trial/908-call’s test.</li>
<li><b>The substrate</b>: <code>src/language/builtins/BuiltinsADT.re</code> on <code>integration/livelits-modular-editors</code> (hazelgrove/hazel#2635), its <code>Cmd</code>, <code>Sub</code> and <code>App</code> types, and <code>docs/livelits.md</code> there; dev has neither yet.</li>
<li><b>The measurements quoted</b> are ^report(75)’s, each with its build.</li>
</ul>
</main></body>'''

EXTRA = """
  table.nums td.l, table.nums th.l { text-align: left; }
  details.more { margin: 6px 0 12px; } details.more summary { cursor: pointer; color: var(--muted); font-size: 0.92em; }
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(DESC)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body)

def thumb(mode):
    dark = mode == "dark"
    bg, ink, mut, js, hz = ("#16181d", "#e8e6e3", "#a2a9b3", "#2a2f37", "#1f4d36") if dark else ("#ffffff", "#1f2328", "#5b6470", "#eef0f3", "#d8f0e2")
    bar = lambda y, w, c, t: f'<rect x="16" y="{y}" width="{w}" height="12" rx="3" fill="{c}"/><text x="{22 + w}" y="{y + 10}" font-family="system-ui,sans-serif" font-size="9" fill="{mut}">{t}</text>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200"><rect width="320" height="200" fill="{bg}"/>'
            f'<text x="16" y="26" font-family="system-ui,sans-serif" font-weight="700" font-size="15" fill="{ink}">Gnome world’s Hazel</text>'
            f'<text x="16" y="44" font-family="system-ui,sans-serif" font-size="10" fill="{mut}">its structure, and the way to a livelit</text>'
            + bar(60, 270, "#2e8b57", f"Hazel {HZ // 1000}k") + bar(78, JR / HZ * 270, mut, f"JavaScript it replaces {JR // 1000}k") + bar(96, BASE / HZ * 270, "#c0841a", f"base {BASE // 1000}k")
            + f'<text x="16" y="128" font-family="system-ui,sans-serif" font-size="10" fill="{ink}">{SHARE}% Hazel, every game category</text>' +
            f'<rect x="16" y="140" width="88" height="44" rx="6" fill="{hz}"/><text x="24" y="166" font-family="system-ui" font-size="10" fill="{ink}">model</text>'
            f'<rect x="116" y="140" width="88" height="44" rx="6" fill="{hz}"/><text x="124" y="166" font-family="system-ui" font-size="10" fill="{ink}">update</text>'
            f'<rect x="216" y="140" width="88" height="44" rx="6" fill="{hz}"/><text x="224" y="166" font-family="system-ui" font-size="10" fill="{ink}">view</text></svg>\n')
for name, mode in [("thumb-light.svg", "light"), ("thumb-dark.svg", "dark"), ("thumb.svg", "light")]: open(os.path.join(HERE, "img", name), "w").write(thumb(mode))
json.dump({"title": TITLE, "blurb": DESC, "builds": {"game": f"hazeljs-examples {CODE['commit']}, Gnome world {CODE['version']}"},
           "files": ["data/code.json", "data/survey.json", "data/effects.json", "survey.py", "gen077.py"]}, open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 077/index.html;", updated)
