#!/usr/bin/env python3
"""^report(80): Gnome world, 100% Hazel: where it stands, what is left, the challenges that remain, and the challenges met so
far with what was changed in Hazel (a prototype) to emit the JavaScript we want. Matthew, 2026-12-01: "what's the status of
going 100% into Hazel? Can we make a report about that, and what's left, and what challenges remain, if any? Also, a summary
of past challenges, and what we did to adapt Hazel (as a prototype for now) to emit the JS that we want."

Writes 080/index.html, data/meta.json and img/thumb*.svg from data/code.json, survey.json and effects.json (077/survey.py's
counts at hazeljs-examples, Gnome world as data/code.json says) and data/measured.json (the measurements quoted, each with its source)."""
import html, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
NF = lambda n: f"{n:,}"
D = lambda f: json.load(open(os.path.join(HERE, "data", f)))
CODE, SV, EF = D("code.json"), D("survey.json"), D("effects.json")
# (2026-12-01; Matthew: "a very slim progress bar ... what percent of all code is Hazel in the current selection") the HUD's 🌰 share,
# from world/hazel-share.json (node/hazel-share.mjs) copied as data/share.json: under 🌰 Most Hazel, every component's Hazel (the
# water as one action) over that Hazel and the JavaScript with no counterpart
SH = D("share.json"); _P = SH["parts"]; _hz = sum(v["hazel"] for k, v in _P.items() if k not in ("water:hazel", "water")); SHARE_MOST = round(100 * _hz / (_hz + SH["base"]))
G = {g["key"]: g for g in SV["groups"]}; NEED = {n["key"]: n for n in EF["needs"]}
pct = lambda k: G[k]["share"]
LINES = {k: sum(x["lines"] for x in CODE.get(k, [])) for k in ["rules", "draw", "step", "page", "make"]}
HZ = sum(LINES.values()); JS = CODE["app_js"]; VER, COMMIT = CODE["version"], CODE["commit"]
top = lambda k, n=4: ", ".join(f"<code>{E(name)}</code> ({c // 1000}k)" for name, c in G[k]["top"][:n])
code = lambda src, lang, note="": (f'<p class="note">{note}</p>' if note else "") + f'<pre class="code" data-lang="{lang}">{E(src.strip())}</pre>'

# ---- Figure 1: world/app.js by what it is, against the road to 100%
ORDER = [("twins", "has a Hazel twin", "var(--good)"), ("ported", "drawing ported: baselines", "color-mix(in srgb, var(--good) 60%, var(--paper))"),
         ("drawing", "drawing to port", "var(--accent)"), ("update", "update to port", "color-mix(in srgb, var(--accent) 70%, var(--paper))"),
         ("making", "making the world", "color-mix(in srgb, var(--accent) 45%, var(--paper))"), ("other", "helpers", "color-mix(in srgb, var(--accent) 25%, var(--paper))"),
         ("page", "the page: HUD, menus, input, sound", "var(--muted)"), ("glue", "calling Hazel (goes with it)", "var(--line)"), ("checks", "saves, checks, the bot", "color-mix(in srgb, var(--muted) 45%, var(--paper))")]
def fig1():
    x, W, rows, leg = 8, 884, [], []
    for i, (k, label, col) in enumerate(ORDER):
        w = W * pct(k) / 100
        rows.append(f'<rect x="{x:.1f}" y="40" width="{w:.1f}" height="34" fill="{col}" stroke="var(--paper)"/>')
        if w > 44: rows.append(f'<text x="{x + w / 2:.1f}" y="62" text-anchor="middle" class="small" font-weight="700">{pct(k)}%</text>')
        x += w
        lx, ly = 8 + (i % 3) * 296, 100 + (i // 3) * 20
        leg.append(f'<rect x="{lx}" y="{ly - 10}" width="12" height="12" fill="{col}"/><text class="small" x="{lx + 18}" y="{ly}">{E(label)} · {pct(k)}%, {G[k]["chars"] // 1000}k</text>')
    hz = (f'<text x="8" y="184" font-weight="700">The game’s Hazel: {NF(HZ)} lines</text>'
          + "".join(f'<rect x="{8 + sum(LINES[q] for q in ["rules", "draw", "step", "page"][:j]) / HZ * 884:.1f}" y="194" width="{LINES[k] / HZ * 884:.1f}" height="22" fill="color-mix(in srgb, var(--good) {[85, 55, 35, 20][j]}%, var(--paper))" stroke="var(--paper)"/>'
                    for j, k in enumerate(["rules", "draw", "step", "page"]))
          + f'<text class="small" x="8" y="236">the rules {NF(LINES["rules"])} · the drawing {NF(LINES["draw"])} · the update {NF(LINES["step"])} · the keyboard (trial) {NF(LINES["page"])}</text>')
    return (f'<svg class="fig" viewBox="0 0 900 250" role="img" aria-label="world/app.js by what it is: green has Hazel already; orange is the game’s own code still to port; grey is the page around the game. Below, the game’s Hazel by part.">'
            f'<text x="8" y="22" font-weight="700">world/app.js, {NF(JS["chars"])} characters, by what it is (Gnome world {VER})</text>'
            + "".join(rows) + "".join(leg) + hz + "</svg>")

# ---- Figure 2: one step and one frame, and the changes to Hazel each part of it rests on
def fig2():
    def box(x, y, w, h, t, lines, hz=True):
        f = "color-mix(in srgb, var(--good) 16%, var(--paper))" if hz else "var(--paper)"
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{f}" stroke="{"var(--good)" if hz else "var(--line)"}"/><text x="{x + 9}" y="{y + 18}" font-weight="700">{E(t)}</text>'
                + "".join(f'<text class="small" x="{x + 9}" y="{y + 34 + 14 * i}">{E(l)}</text>' for i, l in enumerate(lines)))
    def tag(x, y, n): return f'<circle cx="{x}" cy="{y}" r="10" style="fill: #b45309"/><text x="{x}" y="{y + 4}" text-anchor="middle" font-size="12" font-weight="700" style="fill: #fff">{n}</text>'
    arrow = lambda x1, y1, x2, y2: f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="var(--muted)" stroke-width="1.5" marker-end="url(#ah80)"/>'
    return (f'<svg class="fig" viewBox="0 0 900 400" role="img" aria-label="One step and one frame of Gnome world: the page calls compiled Hazel, which reads and writes the page’s arrays and objects in place and writes the canvas’s calls; numbered, the changes made to Hazel that each arrow rests on.">'
            '<defs><marker id="ah80" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="var(--muted)"/></marker></defs>'
            '<text x="8" y="22" font-weight="700">A step and a frame, and the changes to Hazel they rest on (numbered as in section 4)</text>'
            + box(8, 44, 200, 96, "the page (JavaScript)", ["the loop, 60 steps a second", "the keys, the touch, the pad", "the canvas, the sound, saves"], hz=False)
            + box(300, 44, 270, 96, "the rules, compiled ahead of time", ["World.step, the creatures’ minds,", "the beavers’ step (an action)", "rules-aot.json: ready in 0.3 s"])
            + box(640, 44, 252, 96, "the world’s state, the page’s own", ["typed arrays: tiles, water, roots", "objects: pebbles, boulders, trees,", "beavers, dams, bats, fish"], hz=False)
            + box(300, 196, 270, 96, "the update’s actions", ["Pebbles, Boulders, Caves, Drift,", "Takes (step/): fields in place,", "answering what the page should play"])
            + box(300, 320, 270, 66, "the drawing’s actions (32 modules)", ["write the canvas’s calls to a buffer;", "or call the canvas itself (#2875)"])
            + box(640, 196, 252, 96, "the canvas", ["the page replays the buffer:", f"{CODE['replay_calls']} calls; into kept pictures too;", "or Hazel calls it (call, #2875)"], hz=False)
            + box(8, 196, 200, 96, "events into Hazel (#2875)", ["callback(f): a function the", "browser calls, running f’s action", "the keyboard: Keys.hz"])
            + arrow(208, 92, 298, 92) + arrow(208, 120, 298, 230) + arrow(570, 92, 638, 92) + arrow(570, 244, 638, 120) + arrow(570, 350, 660, 294)
            + arrow(104, 140, 104, 194) + arrow(208, 244, 298, 254)
            + tag(285, 60, 7) + tag(612, 80, 1) + tag(612, 230, 2) + tag(285, 230, 3) + tag(620, 340, 4) + tag(104, 170, 5) + tag(285, 366, 6)
            + "".join(f'<text class="small" x="8" y="{306 + 13 * i}">{E(t)}</text>' for i, t in enumerate(["1 arrays, cells and actions", "2 field cells on the page’s objects", "3 Float as JavaScript’s numbers", "4 call · 5 callback", "6 the command buffer; preambles cut", "7 programs compiled ahead of time", "green: Hazel"]))
            + "</svg>")

# ---- the parts in Hazel today
PARTS = [("the rules", f"{len(CODE['rules'])} files, {NF(LINES['rules'])} lines", "weeks; compiled ahead of time since 0.0.147", "the gnome’s step, Clover’s ride, the carpet’s and the tail’s flight, the creatures’ minds, the water, the rivers, the speed run’s plan and way, the beavers"),
         ("the drawing", f"32 modules, {NF(LINES['draw'])} lines (with the trial’s two)", "0.0.185 to 0.0.259", "every part of the world’s drawing (the land, things in it, weather and magic, every creature), the houses’ and trees’ pictures, the rooms and their things, the clouds, confetti, pebbles, stones, the compass, the lightning’s flash, the ground’s textures, the vortex and the roots’ pictures"),
         ("the update", f"{len(CODE['step']) - 1} modules and the beavers’ in the rules, {NF(LINES['step'])} lines", "0.0.209 to 0.0.284", "the pebbles, the boulders, the caverns’ bats and fish, the beavers; the drift (trees growing, smoke, sparks, leaves, the camera); coins, rainbow clouds, the vortex and hearts taken; a fallen tree’s limbs; the frogs’, wild bunnies’ and villagers’ minds, writing them in place"),
         ("making the world", f"{len(CODE['make']) - 1} programs, {NF(LINES['make'])} lines", "0.0.260 to 0.0.275", "the land, stones, water and places under it, the rivers, gems, boulders, the land’s slopes, caverns and ponds, the villages’ and great trees’ tiles, the hand-placed level, the last scans, rabbits, the rivers’ plants, villagers, the wild, where the vortex goes, where the trees can be climbed and the squirrels’ ways"),
         ("the page", f"1 module, {NF(LINES['page'])} lines", "hazelgrove/hazel#2875 (draft)", "the keyboard, installed by Hazel with callback")]
parts_rows = "".join(f'<tr><td class="l"><b>{E(a)}</b></td><td class="l">{E(b)}</td><td class="l">{E(c)}</td><td class="l">{E(d)}</td></tr>' for a, b, c, d in PARTS)

# ---- what is left
LEFT = [("drawing still JavaScript", "drawing", "draw() itself (the frame’s order, halos, labels: it calls the other parts) and the canvas’s plumbing (sprites, kept canvases); the roots’ chunks, the ground’s textures and the vortex are Hazel since 0.0.257 to 0.0.259, by eight new buffer calls", "call; or the drawing as one program"),
        ("the update around the rules", "update", "the hurt, travel and digging (each mostly effects: sounds, words, sparks, banners), the glue round the birds’ and the gnome’s minds (records made for them and read back; the frogs, wild bunnies and villagers write in place since 0.0.278 to 0.0.284), Clover’s hops, tick itself", "call for the effects; the other minds writing fields in place"),
        ("making the world", "making", "build itself and the wrappers round each Hazel piece of it (build calls the page’s functions, in order); what each piece does is Hazel since 0.0.260 to 0.0.275", "call; or the making as one program"),
        ("helpers", "other", "small helpers, geometry, constants: they go where their callers go", "nothing new"),
        ("the page: HUD, menus, input, sound", "page", "the HUD and minimap (canvas), the menus and panels (DOM), keys, touch, the pad, the music’s synthesizer, the tour", "call, callback"),
        ("calling Hazel", "glue", "building and calling each part, the replay, the choices: it shrinks as the parts become one program, and the replay goes with call; the builds’ copies are one function each since 0.0.280 to 0.0.283", "goes away"),
        ("saves, checks, the bot", "checks", "saving and loading (IndexedDB, files), the bug report, the speed run’s bot and its timing: saving can be Hazel (a save is the world, encoded); the checks and the bot stay outside the game", "call with then, callback; or stays")]
left_rows = "".join(f'<tr><td class="l">{E(a)}</td><td>{pct(k)}%</td><td>{G[k]["chars"] // 1000}k</td><td class="l">{top(k, 3)}</td><td class="l">{E(c)}</td><td class="l">{E(d)}</td></tr>' for a, k, c, d in LEFT)

# ---- the challenges that remain
REMAIN = [("<code>call</code> and <code>callback</code> wait to be merged", f"They make {NEED['method']['share']}% of what is left reachable (a method called on a browser object) and the events and later results the rest; but the library the page loads by default lacks them, so the update’s ports so far write fields only and answer the page what to play. They are a draft PR now, hazelgrove/hazel#2875, on the package’s branch (#2857), the trial’s commits folded into one.", "merging #2875 into the package’s branch (Matthew’s word), so build.hazel.org serves them"),
          ("Making new things", "Compiled Hazel writes fields that exist; it does not make an object or grow the page’s array. The beavers’ felled trees and piles were new objects each felling; we changed both versions to keep them on the trees. The drift and the coins and rainbows (0.0.250 to 0.0.255) leave their new sparks, puffs and bursts to the page: Hazel writes what changed, and the page, seeing it, makes them after. Met in part since 0.0.271: compiled Hazel hands back lists of records, which reach the page as plain objects with exact numbers, so the making makes its plants, villagers, frogs, insects and birds that way, and the page only links references (a frog’s lily pad) and colours.", "lists of records where a step makes things; else <code>call(arr, \"push\", o)</code> with <code>obj</code>"),
          ("The browser’s stack", "Building a module in the page recurses once for each top-level let: past about 100 of them (85 to 97 of real code), <code>analyzeProgram</code> and <code>jitProgram</code> overflow a browser-sized stack (filed: hazelgrove/hazel#2874). Met for lets in the page (0.0.277): a big module’s lets are regrouped into blocks, each one top-level let of a tuple, so 1,000 build at Chrome’s stack. Not for types: a preamble’s type definitions nest the same way, 100 build and 200 overflow, and a tuple cannot bind a type; so each program takes only the types it names, and the whole game as one program waits.", "a compiler that handles a chain of definitions (lets, types, modules) without recursing (#2874); Modules II for one shared vocabulary (^report(79))"),
          ("A world that does not depend on its view", "The roots grew as they were drawn (fixed: in the step); the camera moves only as the page draws, and the creatures step only near it, drawing the world’s dice. A livelit’s view may run any number of times.", "the camera into the update; the creatures’ nearness from the model"),
          ("Numbers and text", "Float compiles to JavaScript’s own numbers (the rule since 2026-12-01), and <code>string_of_float</code> is in hazel-jit now (2026-12-01, as js_of_ocaml prints it); but a float literal over six digits breaks the fast parser; bit operations (the caverns’ hash, the dice) are written round; <code>float_mod</code> is inexact interpreted.", "exact float printing (#2831), bit builtins: small PRs"),
          ("Time", "Most Hazel’s steps take about twice all JavaScript’s on a GitHub runner (6.6 to 10.1 s against 3.2 to 5.2 s for 12,000 steps); the parts are 1 to 1.5 times their JavaScript; records crossing the boundary fresh each call cost most.", "fewer crossings (one program, cells not records), and the rest of the jit’s costs (^report(54))"),
          ("Review and merge", "#2873 (arrays, cells, actions) is open, review required; #2859 (hazel-jit) open; #2857 (the package) a draft. Every port here runs on their prototype stack.", "Cyrus’s review; the order agreed")]
remain_rows = "".join(f'<tr><td class="l"><b>{a}</b></td><td class="l">{b}</td><td class="l">{c}</td></tr>' for a, b, c in REMAIN)

# ---- the challenges met, and what changed in Hazel
PAST = [("1", "The water in Hazel was 20 to 31 times the page’s", "Records and lists copied in and out every step; no way to write the page’s arrays.", "Arrays, cells and actions (#2873): <code>a[i]</code>, <code>a[i] := v</code>, <code>let x &lt;- m in e</code>, <code>Act(T)</code>; a page’s typed arrays cross with no copy.", "the water as one action, to the bit, about 4 to 6 times (^report(74))"),
        ("2", "The page’s own objects could not be written", "Hazel’s records are values; the game’s pebbles, boulders and trees are the page’s objects.", "Field cells: <code>field(o, \"x\") := v</code> on <code>Obj(T)</code>, fields Hazel does not know left alone; a field tested with <code>in</code>, not read, so no getter runs.", "the update’s four ports, field for field the JavaScript’s"),
        ("3", "Hazel’s Int arithmetic is not JavaScript’s", "Int is exact: compiled, every + - * / is a runtime call with a 64-bit check.", "No new type (Matthew: “Float, use Float in”): code meant to compile writes numbers as Float under <code>use Float in</code>, which hazel-jit compiles to JavaScript’s own arithmetic.", "2,900 colours: Int 0.241 ms, Float 0.188, JavaScript 0.162"),
        ("1", "Lists crossing were copied", "A page’s array became a Hazel list cell by cell.", "hazel-jit’s lists as segments: a page’s array is a list with no copy, its tail made when first read.", "the water’s step 2.38 to 1.64 ms, the way 4.3 to 2.9"),
        ("6", "Drawing: tens of thousands of canvas calls a frame", "Hazel has no canvas; a call into the page for each draw command crossed the boundary each time.", "A command buffer: an action writes numbered calls into the page’s Float32Array, the page replays them (59 calls, kept pictures placed by number).", "29 parts, every pixel the same, most within 1.5 times; the houses’ pictures (4,416 houses, 4.8 million calls) and the trees’ (2,936 pictures, 1.1 million calls) the same"),
        ("4", "The rest of the page calls browser methods", "52% of what is left calls a method on a browser object: the canvas, the DOM, audio, storage.", "<code>call(o, \"m\", args)</code>, an action hazel-jit compiles to <code>o.m(…)</code> (trial/908-call).", "the birds by call: 0.89 times the buffer’s time with the page’s colour table, every pixel the same"),
        ("5", "Events must reach Hazel", "Keys, touch, timers call JavaScript functions.", "<code>callback(f)</code>: a function the browser can call that runs <code>f</code>’s action (trial/908-call).", "the keyboard in Hazel: the same as the page’s for 160 real key presses"),
        ("7", "The rules took 13 to 18 s to build in the browser", "A whole program compiled as the page loaded.", "Programs compiled ahead of time: <code>Hazel.jitProgramSaved</code> hands back the compiled program as text; a GitHub job commits it (rules-aot.json); the page makes it in a fraction of a second.", "ready in 0.29 s"),
        ("7", "🌰 Most Hazel compiled 29 parts in the browser", "Each part its own program, compiled as the page loaded: about a minute, part by part, before every part was Hazel.", "The parts compiled ahead of time too (0.0.227): a GitHub job opens the page, takes each part’s program as the page builds it, compiles it with <code>jitProgramSaved</code> and commits parts-aot.json; a lone function made a record, so its saved program wraps it (0.0.228).", "all 30 parts ready 4 s after a reload, none compiled in the browser"),
        ("6", "Building a module in the browser overflowed its stack", "Long runs of writes, large preambles, many top-level lets.", "The preamble cut to the types a module uses (<code>preambleFor</code>), each call’s writes grouped, modules kept to about 45 lets.", "every part builds in Chrome"),
        ("6", "The drawing’s last canvases", "The roots’ chunks, the ground’s textures and the vortex compose canvases onto each other, blend, clear and write text.", "Eight more buffer calls (63 to 70): a blend mode, a font, text’s alignment, a page’s string, a target canvas, clear, a canvas onto a canvas, a paired shift (0.0.257 to 0.0.259).", "the HUD’s drawing about 88% Hazel; every call the same as the page’s"),
        ("–", "Making the world makes new objects", "A world’s plants, villagers, frogs, insects and birds are new objects, made once.", "No change to Hazel: compiled Hazel returns lists of records, one shape a list, which reach the page as plain objects with exact numbers.", "the making from none to most of it Hazel (0.0.260 to 0.0.275); both levels and new worlds the same either way"),
        ("6", "A module past 100 top-level lets", "Each let a level deeper in the statics, the elaboration and the compiler.", "No change to Hazel: the page regroups a big module’s lets into tuple blocks before building it (0.0.277).", "1,000 lets build at Chrome’s stack (160 overflowed)"),
        ("3", "No <code>string_of_float</code>", "Colours as text, numbers in labels.", "<code>string_of_float</code> in hazel-jit, printing as js_of_ocaml does (%.12g, a point added to a whole number).", "in the package’s branch, under test"),
        ("2", "The creatures’ minds were fed records and read back", "Each frog’s, bunny’s or villager’s step made a record of it for its mind and copied the answer back; a frog’s pad was an object, a hop null between hops, a villager’s walk set up on its first step.", "No change to Hazel: the minds write the page’s frogs and bunnies in place with field cells; both versions keep a pad by its number, a hop as an object, on while it hops, and a villager’s walk set up the same way in each (0.0.278, 0.0.279, 0.0.284). A list read from an object’s field comes as the page’s array, not a Hazel list, so lists go in as arguments.", "every field the same over 10,000, 12,000 and 16,000 steps"),
        ("–", "Thirty-six parts, each built by its own copy", "Each part’s build was the same dozen lines, its holder’s name changed; so were the lines that start them and read each part’s mode.", "No change to Hazel: one function builds a part (partBuild), one a part of several programs (partsBuild), one starts a build (buildOne), one reads a mode (modeOf), each part a line naming its files and functions (0.0.280 to 0.0.283).", "about 30,000 characters of the page gone; every part from the same ahead-of-time key"),
        ("–", "The fuel check cost 18 to 30% of the plan", "hazel-jit counted steps at every function start.", "The step only where a long run can happen: recursive functions and unknown calls (trial/911-jit-costs).", "CI green on the trial; not merged yet"),
        ("–", "A function passed in from JavaScript stays uncompiled", "The beavers’ step needed the rules’ <code>World.beaver</code>.", "No change to Hazel: the step became a module of the rules’ program, compiled ahead of time with it.", "the beavers to the bit over 28,000 steps"),
        ("–", "Where JavaScript and Hazel could not agree to the bit", "Dice drawn at unpredictable points; <code>Math.hypot</code>; new objects; work done by the drawing.", "Both versions changed together (Matthew: “if it’s helpful to revise both versions … please let me know”): a dice ring both read; <code>sqrt</code>; piles kept on trees; roots grown in the step.", "each port exact; the CI run both ways the same at 60 checkpoints")]
past_rows = "".join(f'<tr><td>{n}</td><td class="l"><b>{E(a)}</b></td><td class="l">{E(b)}</td><td class="l">{c}</td><td class="l">{d}</td></tr>' for n, a, b, c, d in PAST)

EX_ACTION = """# the boulders' step (world/step/Boulders.hz): the page's own boulder, written in place
let lying : (Obj(Boulder), Bool, Float, Thuds) -> Act(Thuds) = fun (b, below, wob, t) ->
  if below == false then pure(t)
  else if (use Float in wob < 0) then (let _ <- (field(b, "wob") := 45.) in pure(bump(t, true, false, false)))
  else ..."""
EX_JS = """// what hazel-jit makes of a field write and a Float sum (in spirit: the page's own object, JavaScript's own +)
if ("wob" in b) b["wob"] = 45;
const vx = vx1 + (ra - 0.5) * 30 * dt;"""

TITLE = "Gnome World, 100% Hazel: Where It Stands"
DESC0 = (f"Gnome world at {VER}: the rules, the world’s drawing but for draw() itself, most of the making, and the update’s pieces that need no effects are Hazel, {NF(HZ)} lines; {SV['game_left']}% of the page’s JavaScript is the game’s own code still to move. "
         "What is left, the challenges that remain, and the changes made to Hazel, as a prototype, to emit the JavaScript the game needs.")
sys.path.insert(0, os.path.join(ROOT, "tools")); import blurbs as BLURBS; DESC = BLURBS.get("080") or DESC0

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 080 · Gnome world, 100% Hazel · 2026-12-01, revised {updated} MST (at Gnome world {VER}) · <span class="wip">work in progress</span> · after report 079</p>
<h1>{TITLE}</h1>
<p class="sub">Matthew, 2026-12-01: “what’s the status of going 100% into Hazel? Can we make a report about that, and what’s left, and what challenges remain, if any? Also, a summary of past challenges, and what we did to adapt Hazel (as a prototype for now) to emit the JS that we want.”</p>
<p><b>In short: Gnome world’s rules, the drawing of its world as far as it goes without a new technique (the HUD’s drawing is about seven parts in eight Hazel), most of the making of its world, and the pieces of its update that need no effects are Hazel today, {NF(HZ)} lines compiled by hazel-jit and held to the JavaScript they replace, bit for bit; 🌰 Most Hazel runs them all, and CI plays the game both ways on every change and finds the two the same.</b> Of <code>world/app.js</code>’s {NF(JS["chars"])} characters, {SV["counterpart"]}% now has a Hazel twin; {SV["game_left"]}% is the game’s own code still to move (the drawing left, the update around the rules, the world’s making), and the rest is the page around the game (its HUD, menus, input and sound), the page’s side of calling Hazel, and the saves and checks. Nothing left is out of Hazel’s reach in kind: what calls a browser method needs <code>call</code>, what the browser calls needs <code>callback</code>, and both work, in a draft PR (#2875). The challenges that remain are of degree and of process: that PR merged; making new objects, met in part; the browser’s stack, met for lets and not for types; a world that does not depend on its view; small gaps in numbers and text; time; and review. Getting here took changes to Hazel on a prototype stack (#2873, #2859, #2857 and two trials): arrays, cells and actions; field cells on the page’s objects; Float as JavaScript’s numbers; lists that cross without a copy; a command buffer for the canvas; <code>call</code> and <code>callback</code>; programs compiled ahead of time; a cheaper fuel check.</p>

<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#status">Where it stands</a>: what is Hazel today, and what of the page is not.</li>
<li><a href="#left">What is left</a>: seven groups of the page’s JavaScript, their largest functions, and what moving each needs.</li>
<li><a href="#remain">The challenges that remain</a>: seven, each with what would meet it.</li>
<li><a href="#past">The challenges met, and what changed in Hazel</a>: nineteen, each with the change and what it bought.</li>
<li><a href="#road">The road to 100%</a>: the steps, in order.</li>
<li><a href="#method">How this was made</a>.</li>
</ol>

<h2 id="status">1. Where it stands</h2>
<p><b>The rules, the world’s drawing but for <code>draw()</code> itself, most of the world’s making, and the pieces of the update that need no effects are Hazel, {NF(HZ)} lines; the page around them is JavaScript, and so is {SV["game_left"]}% of it that is the game’s own. In the game, the HUD says it at a glance: under the frame times, 🌰 Most Hazel reads {SHARE_MOST}% Hazel.</b> That bar counts the code that runs for what is chosen, in characters with comments left out: each part’s Hazel against the JavaScript it replaces, and the JavaScript with no counterpart (Matthew: “as a rule, we will re-estimate as we go, and update this bar for each release”; the parts’ job recounts it on every change). Hazel is wordier than the JavaScript it replaces, about twice the characters, which pushes the share up. Each Hazel part is compiled by hazel-jit to JavaScript, chosen beside the JavaScript it replaces in ⚙️ Hazel/JS Balance (or all at once: 🎛️ Mixture, 🟨 All JavaScript, 🌰 Most Hazel), and held to it by a check of its own; and on every change CI plays the speed run all JavaScript and Most Hazel and fails if the two worlds part, or a Hazel part does not build, or a ride does not move.</p>
<figure class="fig">{fig1()}
<figcaption>Figure 1. Gnome world {VER} (hazeljs-examples {COMMIT}): <code>world/app.js</code> by group, each of its {SV["functions"]} top-level functions sized in characters and put in a group by its name (<a href="../077/">^report(77)</a>’s survey); green has a Hazel twin, orange is the game’s own code still to port, grey the page around the game. Below, the game’s Hazel, its lines by part.</figcaption></figure>
<div class="wrap"><table class="nums"><thead><tr><th class="l">in Hazel</th><th class="l">its size</th><th class="l">since</th><th class="l">what it does</th></tr></thead><tbody>{parts_rows}</tbody></table></div>

<h2 id="left">2. What is left</h2>
<p><b>The game’s own code still in JavaScript is {SV["game_left"]}% of the page: the drawing left ({pct("drawing")}%), the update around the rules ({pct("update")}%), the world’s making ({pct("making")}%) and helpers ({pct("other")}%); beyond the game, the page itself ({pct("page")}%), calling Hazel ({pct("glue")}%) and the saves and checks ({pct("checks")}%).</b> Of the code with no Hazel twin, {NEED["logic"]["share"]}% is logic over the state, which cells write now; {NEED["method"]["share"]}% calls a method on a browser object, which <code>call</code> reaches; {NEED["callback"]["share"]}% is called back by the browser (<code>callback</code>), and {NEED["async"]["share"]}% waits for a result that comes later (<code>call</code> on a promise’s <code>then</code> with a <code>callback</code>).</p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">group</th><th>share</th><th>chars</th><th class="l">the largest</th><th class="l">what moving it is</th><th class="l">needs</th></tr></thead><tbody>{left_rows}</tbody></table></div>
<p class="note">“100% Hazel” here means every line of the game’s own behaviour in Hazel, and every effect on the browser written in Hazel and done by it. What stays JavaScript by design: the page that loads the library and calls the first action, the JavaScript twins (the checks’ references and ⚡’s choice), and the checks and the bot, which watch the game from outside. Calling Hazel shrinks with it: one program, not thirty-two.</p>

<h2 id="remain">3. The challenges that remain</h2>
<p><b>None is a wall: each is a builtin to land, a build to move ahead of time, or a discipline; the largest are getting <code>call</code> and <code>callback</code> out of the trial, and building the whole game as one program in the browser’s stack.</b></p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">challenge</th><th class="l">why it matters</th><th class="l">what would meet it</th></tr></thead><tbody>{remain_rows}</tbody></table></div>

<h2 id="past">4. The challenges met, and what changed in Hazel</h2>
<p><b>Nineteen challenges, met by changes to Hazel’s language, to hazel-jit, to the package, or to both versions of the game; all on the prototype stack (the language’s #2873, the jit’s #2859, the package’s #2857, and the trials 908-call and 911-jit-costs), none in dev yet.</b> The numbers in the first column are Figure 2’s.</p>
<figure class="fig">{fig2()}
<figcaption>Figure 2. One step and one frame of Gnome world {VER} with 🌰 Most Hazel: the page calls compiled Hazel, which reads and writes the page’s arrays and objects in place and writes the canvas’s calls; numbered, the changes each arrow rests on. An illustration of the structure: the boxes’ contents are the game’s own names.</figcaption></figure>
<div class="wrap"><table class="nums"><thead><tr><th>#</th><th class="l">the challenge</th><th class="l">why</th><th class="l">what changed</th><th class="l">what it bought</th></tr></thead><tbody>{past_rows}</tbody></table></div>
{code(EX_ACTION, "hazel", "What the changes let a port write (Hazel):")}
{code(EX_JS, "javascript", "And what hazel-jit makes of it, in spirit (JavaScript):")}
<p>What the checks found along the way, besides: two faults in the page itself, unseen in play (the carpet’s and the jellyfish’s flights replaced since 0.0.205 by functions of the same name in their drawing; the world depending on how often it was drawn); and two in the checks’ own set-up (the water woken by a page’s history; the camera moved by a drawing more). Each is fixed, and the CI run is how the rest of the port stays honest.</p>

<h2 id="road">5. The road to 100%</h2>
<p><b>Five steps, the first the key: <code>call</code> merged into the package’s branch, then the effects, <code>draw()</code> and the making’s <code>build</code> by it, then the page, then one program.</b> Done since this report began: the parts compiled ahead of time (0.0.227); the drawing, to the milestone Matthew set (“100% of all draw code first”): the houses, trees, rooms, lodges, clouds, confetti, compass, cat head, pebbles, stones and the lightning’s flash (0.0.230 to 0.0.249), then, by eight new buffer calls, the ground’s textures, the vortex and the roots’ pictures (0.0.257 to 0.0.259); the update’s pieces that need no effects: the drift, the coins, rainbows, vortex and hearts (0.0.250 to 0.0.255), a fallen tree’s limbs (0.0.276), the frogs’, wild bunnies’ and villagers’ minds writing them in place (0.0.278 to 0.0.284); the builds’ copies folded into one function each (0.0.280 to 0.0.283); the making of the world, piece by piece, in seven programs (0.0.260 to 0.0.275); <code>string_of_float</code> in hazel-jit; <code>call</code> and <code>callback</code> as a draft PR (#2875); and big modules built in blocks (0.0.277).</p>
<ol>
<li><b><code>call</code> merged into the package’s branch</b> (#2875, on Matthew’s word), so the page’s default library has it and <code>callback</code>.</li>
<li><b>The update around the rules</b> ({pct("update")}%): its effects (sounds, words, sparks, banners) by <code>call</code>; the glue round the other minds (the birds’, the gnome’s), by minds that write the page’s objects in place, as the frogs’, bunnies’ and villagers’ do; each with a field-by-field check.</li>
<li><b><code>draw()</code> itself and the making’s <code>build</code></b> ({pct("drawing")}% and {pct("making")}%): each calls the other parts in order; by <code>call</code>, then inside one program.</li>
<li><b>The page</b> ({pct("page")}%): the HUD and minimap, the menus, input, the sound, the saves; by <code>call</code> and <code>callback</code>.</li>
<li><b>One program</b>: calling Hazel ({pct("glue")}%) goes, once the game builds as one program; that waits on a compiler that handles a chain of type definitions without recursing (#2874).</li>
</ol>
<p class="note">After that, the shape changes (<a href="../077/">^report(77)</a>, section 5): one Hazel program in model-view-update form, and the game as a livelit.</p>

<h2 id="method">6. How this was made</h2>
<ul>
<li><b>The counts</b> (<code>data/code.json</code>, <code>survey.json</code>, <code>effects.json</code>): <a href="../077/">^report(77)</a>’s <code>077/survey.py</code> at hazeljs-examples {COMMIT} (Gnome world {VER}): the Hazel files of world/rules, world/draw, world/step, world/make and world/page; <code>world/app.js</code>’s top-level functions by group; each piece with no Hazel twin by the strongest thing it needs from the browser.</li>
<li><b>The HUD’s share</b> (<code>data/share.json</code>): hazeljs-examples’ <code>world/hazel-share.json</code>, written by <code>node/hazel-share.mjs</code> with ^report(77)’s components: each part’s Hazel files against the JavaScript it replaces, by name, in characters with comments left out, and the JavaScript with no counterpart; Most Hazel’s share is every part’s Hazel (the water as one action) over that Hazel and the rest.</li>
<li><b>The measurements</b> (<code>data/measured.json</code>): each quoted from where it was made, named there (^report(73) to ^report(78), the update’s checks, the CI runs <code>world-run.yml</code> and <code>world-speedrun.yml</code>).</li>
<li><b>The changes to Hazel</b>: hazelgrove/hazel #2873 (arrays, cells and actions), #2859 (hazel-jit), #2857 (the package), #2875 (<code>call</code>, <code>callback</code>, from <code>trial/908-call</code>) and the trial <code>trial/911-jit-costs</code> (the fuel check), as they stood on 2026-12-02.</li>
</ul>
</main></body>'''

EXTRA = "\n  table.nums td.l, table.nums th.l { text-align: left; }\n  pre.code { white-space: pre-wrap; word-break: break-word; }\n"
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(DESC)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body)

def thumb(mode):
    d = mode == "dark"; bg, ink, mut, hz, js = ("#16181d", "#e8e6e3", "#a2a9b3", "#2f7d55", "#b7791f") if d else ("#ffffff", "#1f2328", "#5b6470", "#5fb98a", "#e0a030")
    x, bars = 16, ""
    for k, w in [("twins", 0), ("ported", 0), ("drawing", 1), ("update", 1), ("making", 1), ("other", 1), ("page", 2), ("glue", 2), ("checks", 2)]:
        ww = 288 * pct(k) / 100; bars += f'<rect x="{x:.1f}" y="70" width="{ww:.1f}" height="34" fill="{[hz, js, mut][w]}" stroke="{bg}"/>'; x += ww
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200"><rect width="320" height="200" fill="{bg}"/>'
            f'<text x="16" y="30" font-family="system-ui,sans-serif" font-weight="700" font-size="15" fill="{ink}">Gnome world, 100% Hazel</text>'
            f'<text x="16" y="52" font-family="system-ui,sans-serif" font-size="11" fill="{mut}">world/app.js at {VER}</text>{bars}'
            f'<text x="16" y="128" font-family="system-ui,sans-serif" font-size="11" fill="{ink}">green: a Hazel twin · orange: to port</text>'
            f'<text x="16" y="146" font-family="system-ui,sans-serif" font-size="11" fill="{ink}">grey: the page around the game</text>'
            f'<text x="16" y="178" font-family="system-ui,sans-serif" font-size="11" fill="{mut}">{NF(HZ)} lines of Hazel</text></svg>\n')
for n, m in [("thumb-light.svg", "light"), ("thumb-dark.svg", "dark"), ("thumb.svg", "light")]: open(os.path.join(HERE, "img", n), "w").write(thumb(m))
json.dump({"title": TITLE, "blurb": DESC, "builds": {"game": f"hazeljs-examples {COMMIT} (Gnome world {VER})", "hazel": "hazelgrove/hazel #2873, #2859, #2857; trial/908-call, trial/911-jit-costs"},
           "files": ["data/code.json", "data/survey.json", "data/effects.json", "data/measured.json", "data/share.json", "gen080.py"]}, open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 080/index.html;", updated)
