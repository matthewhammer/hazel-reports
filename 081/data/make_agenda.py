#!/usr/bin/env python3
"""Writes 081/data/agenda.json (^report(81), the agenda for Matthew's 1-1 with Cyrus, Wednesday 2026-12-02, 10:00 Mountain).
Kept as Python so the long HTML strings need no JSON escaping; edit this, run it, then
python3 tools/publish_agenda.py 81 "what changed"."""
import json, os

R = lambda n: f'<code class="ref"><b>^report(</b>{n}<b>)</b></code>'
RL = lambda n: f'<a href="../{n:03d}/">{R(n)}</a>'
T = lambda n: f'<code class="ref"><b>^ticket(</b>{n}<b>)</b></code>'
UPDATED = "2026-12-02 10:14 MST"
AS_OF = "2026-12-02 09:05 MST (git, gh, npm and Gnome world 0.0.312 read then)"
C = lambda k: f'<a href="#challenges"><b>{k}</b></a>'   # a challenge in the common list

# ---------------------------------------------------------------- 1. the tour

tour_jit = {
    "id": "tour-jit", "title": "hazel-jit since 11-27", "asked": "Matthew (his list: the tour, mostly JIT)", "ticket": None,
    "status": "the stack CI green: #2873 → #2859 → #2857; call and callback merged into hazeljs (#2875); #2874 filed",
    "tone": "accent", "as_of": AS_OF,
    "body": (
        "<ul>"
        f"<li><b>Agreement, checked systematically (11-27, 31c7c89de1):</b> mixed mode's sweep fails on any parting between the interpreter and compiled code; random programs both ways.</li>"
        f"<li><b>Lists as array segments (11-28, {T(909)}, {RL(71)}):</b> a literal, a builtin's list and a page's array cross with no cells and no copy; one node shape, <code>{{$h, $n, $a, $i}}</code>, so a match sees one shape.</li>"
        f"<li><b>Cells and actions, now a PR to dev (11-30, #2873, {RL(74)}):</b> mutable arrays, cells, objects and actions as builtins, with syntax for actions; hazel-jit compiles them to loops and writes in place (b04d692ce5). This is what let the games' update and drawing move into Hazel.</li>"
        f"<li><b>string_of_float compiled (12-01),</b> as js_of_ocaml runs OCaml's (%.12g).</li>"
        f"<li><b>call and callback (#2875, merged into hazeljs 12-02, {RL(78)}):</b> a host's method called as an action, and a Hazel function a host calls back (events, frames, timers).</li>"
        f"<li><b>Limits found and filed:</b> #2874, a program past about 100 top-level lets overflows a browser-sized stack in analysis and in the jit (worked around in the page by grouping lets into tuple blocks; the preamble's type chain cannot be grouped).</li>"
        f"<li><b>Reports since the last meeting:</b> {RL(72)} the state of hazel-jit, {RL(71)} lists, {RL(73)} the water a step, {RL(74)} cells and actions, {RL(78)} call, {RL(79)} types for compiled code and Modules II.</li>"
        "</ul>"),
    "meeting": "Is the stack's order right for review (cells-and-actions first, as a language change of its own)? Anything in #2874 Cyrus wants handled in the statics rather than worked around?",
}

tour_world = {
    "id": "tour-world", "title": "Gnome world toward 100% Hazel: the corpus that drives the jit", "asked": "Matthew (his list: the tour)", "ticket": 920,
    "status": "0.0.163 (11-27) → 0.0.312 today; 51% Hazel (0.0.230, 11-30) → 67%; every part held bit for bit to its JavaScript",
    "tone": "accent2", "as_of": AS_OF,
    "body": (
        "<p>Gnome world (matthewhammer.org/hazeljs-examples/world/) is a full game ported from JavaScript to Hazel a part at a time; each part is a choice in the game (⚙️ Advanced, ⚖️ Hazel/JS Balance) and has a check on CI that runs both ways and compares every field, call or pixel. Cyrus endorsed the games as a corpus that Hazel's needs organically come from (11-25).</p><ul>"
        f"<li><b>The drawing in Hazel, twenty-seven parts</b> ({RL(75)}, a tour beside the code: {RL(76)}), the rules all Hazel, the water a step ({RL(73)}), the planning, rivers and folk ({RL(70)}), the speed run frame by frame ({RL(68)}).</li>"
        f"<li><b>What it took, and where it stands:</b> {RL(77)} (cells, Float, call) and {RL(80)} (at 0.0.284).</li>"
        "<li><b>Today:</b> the update's effects (sparks, words, banners, bursts, leaves, smoke, the party) made by Hazel with <code>obj</code> + <code>call(list, \"push\", o)</code>; the birds' and the party's motion; a dig's canvas churn in Firefox cut 85% (5,640 new canvases in 90 s of a speed run's dig, now about 800); the speed run now looks again for gems it gave up on (Matthew's run found 359 of 360, and the party never came).</li>"
        "</ul><p>The bars are in section 2, one card each.</p>"),
    "meeting": "Is the corpus approach still the right driver for the jit's next features (null fields, one program per game)? A short demo, if there is time.",
}

npm = {
    "id": "npm", "title": "hazeljs, the npm package", "asked": "Matthew (his list: npm package)", "ticket": 890,
    "status": "0.0.15 (11-29) and 0.0.16 (11-30) published; call and callback in the branch, not yet on npm",
    "tone": "accent2", "as_of": AS_OF,
    "body": (
        f"<p>Since 0.0.14 (11-25; then and now: {RL(67)}):</p><ul>"
        f"<li><b>A page's arrays cross as segments, no copy</b> ({T(909)}); <b>typed arrays and objects cross</b> as Hazel arrays and objects (9e9db5ca81).</li>"
        f"<li><b>Interpreted calls read arguments through the program's type aliases</b> ({T(912)}: 4cf718671c, 75f06dc1a8): whole numbers declared Float were read as Int and stuck the interpreter.</li>"
        f"<li><b>Hazel.jitProgramSaved</b> ({T(890)}): a page keeps its compiled program and runs it again without Hazel's statics (Gnome world's rules ready in 0.7 s after a reload, from 14 s). <b>Ints past 2<sup>31</sup> come in whole</b> ({T(792)}).</li>"
        "<li><b>Next:</b> 0.0.17 with call and callback (#2875), published from Matthew's sign-in.</li></ul>"),
    "meeting": "Publish 0.0.17 now, or wait for the stack's review? Who on the team reviews the package's API?",
}

dev_bugs = {
    "id": "dev-bugs", "title": "Bugs found in dev, and core Hazel's limits for the 100% campaign", "asked": "Matthew (his list: bugs in dev, limits of core Hazel)", "ticket": None,
    "status": "three filed (#2874, #2929, #2930), one fixed by PR (#2870), two not reproduced in a small form",
    "tone": "warn", "as_of": AS_OF,
    "body": (
        "<p><b>Found in dev's code (statics, interpreter, printer), each met porting the games:</b></p><ul>"
        "<li><b>Stack depth (#2874, filed 12-01):</b> analyzeProgram and jitProgram recurse once per top-level let and once per preamble type; past about 85–100 lets, or about 100 type aliases, a browser's stack overflows.</li>"
        "<li><b>LabeledTuple quadratic</b> (labels built by appending): a build 9% faster when linear; <b>PR #2870 to dev, CI green</b>.</li>"
        "<li><b>Float literals don't round-trip:</b> the printer writes six significant digits, so <code>3.141592653589793</code> prints back as <code>3.141593</code>; the fast parser rejects the module and the slow parse can fail. <b>Filed 12-02 as #2929</b> (the cause: <code>Atom.to_literal</code> prints with <code>%f</code>, six decimal places).</li>"
        "<li><b>The interpreter's float_mod is inexact</b> (<code>fst(modf(m /. n)) *. n</code>: float_mod(7., 3.) = 1.0000000000000004); the jit's is JS's exact <code>%</code>. <b>Filed 12-02 as #2930</b> (<code>Float.rem</code> would match JS).</li>"
        "<li><b>A parse error can hang a build</b> (a parameter named <code>fix</code>: five minutes, no error), and <b>a case inside an if inside a list of actions</b> compiles for minutes. <b>Not filed:</b> neither reproduced in a small module on 12-02 (a parameter named <code>fix</code> is read as Hazel's <code>fix</code> and the program is refused at once, with its reason; the nested case compiled in 157 ms); both came from big modules, to be cut down on a GitHub runner, not the laptop.</li>"
        "</ul><p>The language's limits for 100% are the challenges still remaining (section 2, the common list).</p>"),
    "meeting": "Filed on Matthew's word after the meeting: #2929 and #2930. Does either go into dev before the jit lands?",
}

# ---------------------------------------------------------------- 2. the bars

BARS_INTRO = ("Gnome world's HUD (🌰 bar, hover) counts the code running now by part, in characters with comments left out: Hazel against the JavaScript left with no Hazel counterpart (world/hazel-share.json, node/hazel-share.mjs, 0.0.312). "
              "One card a bar: its numbers, its <b>patterns</b> (pure Hazel, or actions using our extensions: cells, arrays, objects, <code>call</code>, <code>obj</code>), and its <b>challenges</b>, each a link into the common list below (overcome O, still remaining X).")

def bar(id_, title, nums, tone, patterns, challenges, meeting):
    return {"id": id_, "title": title, "asked": "Matthew (his ask, 09:0x: a breakdown of each bar)", "ticket": None, "status": nums, "tone": tone, "as_of": AS_OF,
            "body": f"<p><b>Patterns:</b> {patterns}</p><p><b>Challenges:</b> {challenges}</p>", "meeting": meeting}

b_rules = bar("bar-rules", "🧠 The rules: the game's logic each step", "100%: 104.5k Hazel, 0 JS", "good",
    "pure functions, records in and records out: World.step (the gnome), Fly and Tail (the carpet, the cat tail), the creatures' minds (Bunny, Frog, Bird, Jelly), Wind, Folk (villagers, squirrels, insects, hawks), Rivers; Floats under <code>use Float in</code>. One exception: the water as one action, WaterAct.hz, writing the world's arrays in place (about 4× JS's time, from 20–31× as a pure function, " + RL(73) + ", " + RL(74) + ").",
    f"{C('O1')} speed, {C('O5')} numbers, {C('O6')} lists crossing, {C('O2')} the water as an action, {C('O10')} build time.",
    "None; the first bar at 100%.")
b_update = bar("bar-update", "🔁 The update around the rules: the world's state", "75%: 82.9k Hazel, 27.0k JS", "accent",
    "actions on the page's own objects, written in place through field cells (the creatures' minds in place: frogs, bunnies, villagers, ducks and swans); effects through <code>call</code> on one page object of one-line effects (sounds, banners, the trip through the vortex); new objects with <code>obj</code> pushed onto the page's lists (sparks, words, confetti, leaves, smoke); typed arrays read and written (the dig, the pickups).",
    f"{C('O2')}, {C('O3')}, {C('O4')}; remaining: {C('X1')} the glue around the rules' calls (the gnome's, carpet's and jellyfish's steps, tick itself), {C('X2')} Clover's hop ending (a null), {C('X4')} field names and fields made later, {C('X7')} a call run twice.",
    "Is one program per game (#2874 proper) the way to the last 25%, or should step code be allowed to call another program?")
b_bot = bar("bar-bot", "🏃 The speed run's bot", "69%: 36.0k Hazel, 15.9k JS", "accent",
    "pure planning (Plan.hz: the order of things, the trees' parts, the nearest gem; Path.hz: A* over a window) and actions over typed arrays with <code>each</code> loops and accumulator cells (Bot.hz: steering, the dig's count and chunks, a search over the whole world).",
    f"{C('O2')}; {C('O7')} recursion over 57,344 tiles overflowed: loops with cells instead; remaining: the run's own glue (choosing the next target, the agenda in the HUD) and {C('X1')}.",
    "None.")
b_draw = bar("bar-drawing", "🎨 The drawing", "90%: 524.3k Hazel, 56.9k JS", "accent2",
    "actions writing a command buffer (a Float32Array and its fill mark) that the page replays onto the canvas (about 70 ops: paths, fills, gradients, transforms, cached pictures, text); pictures painted once into cached sprites; a few parts call the canvas directly (<code>call</code>: a villager's words, the birds). 29 parts, each pixel for pixel the same as its JavaScript (" + RL(75) + ").",
    f"{C('O8')} bit-for-bit pictures, {C('O7')} (the trees split into two programs), {C('X8')} compile-time traps, {C('X5')} float literals, {C('X3')} atan2; remaining: draw() itself (22k, the orchestration) and the picture caches, {C('X9')}.",
    "draw() itself: Hazel orchestrating the frame by calling the page's parts (call), or wait for one program per game?")
b_make = bar("bar-making", "🌍 Making the world", "76%: 79.1k Hazel, 25.0k JS", "accent2",
    "actions on the world's typed arrays (land, stones, rivers, caverns, villages, plants, the wild, the trees' crowns), the page's die passed in and out; lists of records returned and mapped by the page.",
    f"{C('O7')}, {C('X8')} (a parameter named <code>fix</code> hung a build), {C('O5')}; remaining: build()'s own glue and the make* wrappers, {C('X1')}.",
    "None.")
b_page = bar("bar-page", "🖱️ The page: HUD, menus, input, sound (events)", "15%: 13.4k Hazel, 73.9k JS", "warn",
    "Hazel draws the map of the world and a villager's words; the keys can be Hazel's (Keys.hz installs its handlers with <code>callback</code>, ?keys=hazel). The rest is DOM: the HUD, menus, touch, sound.",
    f"{C('O3')}; remaining: {C('X9')}, the DOM as host objects one call at a time.",
    "Is the page in scope for 100%, or does the campaign stop at the game (rules, update, drawing, making)?")
b_rest = bar("bar-rest", "💾 Saves and checks, 🧰 helpers, 🔌 calling Hazel", "0%, 0%, and 5% of all code (goal 0)", "muted",
    "saves, restore, the digest, the bug report (30.1k) and helpers (123.4k: colour, geometry, the canvas caches) are JavaScript; helpers shrink as their callers move (today 10k were found to serve only JavaScript twins of Hazel parts). <b>Calling Hazel</b> (61.5k: the holders, the builds, the replay, the page's effects object) is the glue between the two, and its goal is none.",
    f"remaining: {C('X1')}: the glue goes away only when a whole frame (tick, draw) is one Hazel program calling the page.",
    "None.")

challenges = {
    "id": "challenges", "title": "The challenges, one list for every bar: overcome, and still remaining", "asked": "Matthew (his ask, 09:0x)", "ticket": None,
    "status": "10 overcome, 9 remaining", "tone": "muted", "as_of": AS_OF,
    "body": (
        "<p><b>Overcome</b></p><ul>"
        f"<li id=\"O1\"><b>O1 Speed.</b> The interpreter was far too slow for a game; hazel-jit compiles Hazel to JavaScript, with mixed mode for what it can't (holes); the 14 games went from 11.9× to 3.8× plain JS's time by 11-27 ({RL(72)}).</li>"
        f"<li id=\"O2\"><b>O2 State.</b> Pure records rebuilt each step cost 20–31× on the water; arrays, cells, objects and actions (#2873, {RL(74)}) write in place: about 4×.</li>"
        f"<li id=\"O3\"><b>O3 Effects and the host.</b> <code>call</code> and <code>callback</code> (#2875, {RL(78)}): sounds, banners, events.</li>"
        "<li id=\"O4\"><b>O4 New objects.</b> <code>obj(record)</code> makes one and <code>call(list, \"push\", o)</code> adds it to a page list (0.0.300; it was there all along).</li>"
        "<li id=\"O5\"><b>O5 Numbers.</b> Games are Float under <code>use Float in</code>; Ints past 2<sup>31</sup> cross whole; string_of_float compiled.</li>"
        f"<li id=\"O6\"><b>O6 Lists crossing.</b> Array segments, no copy ({RL(71)}).</li>"
        "<li id=\"O7\"><b>O7 Program size and the browser's stack.</b> Lets grouped into tuple blocks, each part given only the types it names (preambleFor), a big part split into two programs, recursion over the world replaced by loops with cells.</li>"
        "<li id=\"O8\"><b>O8 Bit-for-bit pictures.</b> A command buffer the page replays; numbers that must be exact written as two 32-bit floats; colours written as the replay writes them.</li>"
        "<li id=\"O9\"><b>O9 Checks.</b> Every part runs both ways in Node on CI (about 70 checks), plus whole runs in Chrome; a speed run's every step compared.</li>"
        "<li id=\"O10\"><b>O10 Build time.</b> Parts compiled ahead of time (parts-aot.json, a CI job) and saved programs: a reload has the rules in 0.7 s.</li>"
        "</ul><p><b>Still remaining</b></p><ul>"
        "<li id=\"X1\"><b>X1 One program per game</b> (#2874 proper): step code can't call the rules' program, so the glue around those calls stays JavaScript; the preamble's type chain can't be grouped.</li>"
        "<li id=\"X2\"><b>X2 Null and new arrays:</b> no field can be set empty (Clover's hop ending, the talk button), and Hazel can't make a JS array.</li>"
        "<li id=\"X3\"><b>X3 Math:</b> no atan2 or hypot (the page computes them and hands them in).</li>"
        "<li id=\"X4\"><b>X4 Fields:</b> a field named with a capital (R) can't be named; writing a field the object lacks throws, so every field must exist from the start.</li>"
        "<li id=\"X5\"><b>X5 Float literals</b> past six digits don't round-trip (handed in from the page).</li>"
        "<li id=\"X6\"><b>X6 Interpreter and jit differ</b> on float_mod.</li>"
        "<li id=\"X7\"><b>X7 A call as an action's last expression ran twice</b> in one case (the vortex's trip); not understood, worked around.</li>"
        "<li id=\"X8\"><b>X8 Compile-time traps:</b> a nested case in a list of actions takes minutes; a parse error can hang the build.</li>"
        "<li id=\"X9\"><b>X9 draw() itself and the page,</b> and the drawing's cost in Firefox where many tunnels are dug (42 ms a frame in Matthew's run at 09:02, roots, tunnels, creatures; the canvas churn is fixed, the cost is not).</li>"
        "</ul>"),
    "meeting": "Which remaining ones are language work for the team (X1, X2, X4), and which stay ours?",
}

# ---------------------------------------------------------------- 3. PRs

prs = {
    "id": "prs", "title": "PRs to polish before tomorrow's team meeting, to merge into dev", "asked": "Matthew (his list)", "ticket": None,
    "status": "#2870 and #2873 ready for dev; #2859 next; #2857 after",
    "tone": "good", "as_of": AS_OF,
    "body": (
        "<ul>"
        "<li><b>#2870 LabeledTuple, linear</b> (into dev, CI green, mergeable): small, shared statics code, a build 9% faster. <b>Ready.</b></li>"
        f"<li><b>#2873 Mutable arrays, cells, objects and actions</b> (into dev, CI green, mergeable): the language change under everything above, with action syntax; explained in {RL(74)}. <b>Polish:</b> a reviewer, and the explanation of Cell(T) and Act(T) read once more.</li>"
        f"<li><b>#2859 hazel-jit</b> (into #2873, CI green): the compiler, mixed mode, agreement tests; retargets to dev once #2873 merges. <b>Next after #2873.</b></li>"
        "<li><b>#2857 hazeljs</b> (draft, into #2859, CI green; #2875 call and callback merged in): the npm package's build. <b>After #2859.</b></li>"
        "<li><b>#2872, John's probes in compiled calls</b> (into hazel-jit): see the next item.</li>"
        "</ul>"),
    "meeting": "Merge #2870 tomorrow; and #2873 too, with which reviewer? The order after it: #2859, then #2857.",
}

probes = {
    "id": "probes", "title": "John's PR for probes (#2872), against the latest jit work", "asked": "Matthew (his ask, 08:5x)", "ticket": None,
    "status": "compatible and orthogonal: merges cleanly into hazel-jit and hazeljs; CI green; no review yet",
    "tone": "good", "as_of": "2026-12-02 09:04 MST (git merge-tree and gh, verified; the code read, not run)",
    "body": (
        "<ul>"
        "<li><b>Verified:</b> <code>hazel-jit-probes</code> (2ecf333887, 5 files, +240/−25) merges into hazel-jit (d70c26ff0b) and into hazeljs (70e2cad1a5, with call and callback) with no conflicts; CI green (Fast, Full tests, Static).</li>"
        "<li><b>What it does:</b> a probed term compiles to <code>$R.probe(...)</code>, calls enter and leave a probe stack, and the samples come back through mixed mode (<code>with_probes</code>, a new effect <code>RecordRunTimeSamples</code>); with probes on, tail calls aren't made into loops. Only tests pass the probe targets, so the package and the pages compile as before.</li>"
        "<li><b>Overlap with the newer work is textual only</b> (HazelJit.re, Builtins.re, Transition.re: neighbouring lines).</li>"
        "<li><b>Read, not run:</b> a probe shows an array, cell or object from compiled code as a record or tuple, where the interpreter shows a handle (<code>%arr:N</code>, <code>%obj:N</code>); an action or callback shows as opaque. A sample that can't convert reruns the call in the interpreter, which since #2873 could repeat a call's effects.</li>"
        "<li><b>Matthew reviewed it on 11-30</b> and made trial/2872-on-hazel-jit (7d68b498ba) with five <code>mixed_probes</code> agreement tests for John to add; no reply yet.</li>"
        "</ul>"),
    "meeting": "Merge #2872 into hazel-jit now (probes off by default), once John adds the five tests? Should compiled probes show handles as the interpreter does, and should mixed mode refuse to rerun a call that ran an action?",
}

A = {
    "report": 81,
    "meeting": "2026-12-02",
    "meeting_time": "10:00 MST (Wednesday, the usual time)",
    "started": "2026-12-02",
    "updated": UPDATED,
    "page_title": "Agenda for December 2",
    "title": "Agenda: Matthew and Cyrus, Wednesday 2026-12-02, 10:00 Mountain",
    "sub": (f"The topics Matthew brings to his weekly 1-1 with Cyrus on Wednesday 2026-12-02 at 10:00 Mountain time (MST). The last agenda was for Friday 2026-11-27 ({RL(66)}); "
            "this one covers the work since: a tour (mostly the jit, then the npm package, bugs found in dev, core Hazel's limits), Gnome world's Hazel bars one by one, and the PRs to polish before tomorrow's team meeting. "
            "<b>A work in progress</b>, made in the hour before the meeting."),
    "short": [
        "<b>The tour:</b> cells and actions became a PR to dev (#2873), lists cross with no copy, call and callback merged into hazeljs; npm at 0.0.16; one dev limit filed (#2874), four more worth filing.",
        "<b>The bars:</b> Gnome world 67% Hazel: rules 100%, drawing 90%, making 76%, update 75%, bot 69%, page 15%; ten challenges overcome, nine remaining, one program per game first.",
        "<b>The PRs:</b> #2870 and #2873 ready for dev tomorrow; John's #2872 is compatible and orthogonal, merges cleanly, waits on five tests.",
    ],
    "sections": [
        {"id": "tour", "title": "1. A tour of the work since 11-27", "intro": "Mostly hazel-jit; then the npm package, the bugs found in dev, and core Hazel's limits for the 100% campaign.",
         "items": [tour_jit, tour_world, npm, dev_bugs],
         "next": ["0.0.17 of hazeljs with call and callback, on Matthew's word.", "File the four unfiled dev bugs, if agreed."]},
        {"id": "bars", "title": "2. Gnome world's bars: Hazel and JavaScript, one by one", "intro": BARS_INTRO,
         "items": [b_rules, b_update, b_bot, b_draw, b_make, b_page, b_rest, challenges],
         "next": ["The update's last 25% and draw() itself wait on X1 (one program per game) or on Hazel orchestrating through call.", "The drawing's cost in Firefox (X9): measure where many tunnels are dug."]},
        {"id": "prs-sec", "title": "3. The PRs, before tomorrow's team meeting", "intro": "Open PRs on hazelgrove/hazel by Matthew and John, CI as of this morning.",
         "items": [prs, probes],
         "next": ["Tomorrow: #2870 and #2873 to dev, with the reviewer named today.", "John: merge hazel-jit into #2872 and add the five agreement tests."]},
    ],
    "if_time": [],
    "method": [
        "Started 2026-12-02 from Matthew's list for the meeting, in his order, and his asks while it was made. Public from its first draft, as agendas are. <b>Sentence highlights:</b> click any sentence to mark it pre discussion; again, post discussion; again, not highlighted; shift-click to mark it for revision.",
        "Every number names its source: git and gh on hazelgrove/hazel (fetched 2026-12-02 09:0x), <code>npm view hazeljs time</code>, Gnome world's world/hazel-share.json at 0.0.312, a report in this series, or a ticket. #2872's compatibility: git merge-tree and gh (verified), and a reading of its code (not run).",
        "<b>Each item has a <i>copy item</i> chip:</b> it copies the item's number, its id, its title and its link.",
    ],
    "decided": [],
}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agenda.json")
json.dump(A, open(out, "w"), ensure_ascii=False, indent=1)
print("wrote", out)
