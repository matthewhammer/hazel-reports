#!/usr/bin/env python3
"""^report(72): The State of hazel-jit. ^ticket(912), ^ticket(913) (Matthew, 2026-11-29).

Writes 072/index.html, 072/data/meta.json and 072/img/thumb*.svg from body.html and:
  data/bench-floats.json   hazeljs-examples bench/floats (parse_bench.py): each game's own run, its rules in Ints and in
                           Floats, four ways (interpreted, the jit, compiled.js, plain JS), on one GitHub runner a game
  data/gnome-runner.json   Gnome world 0.0.162's save check on a GitHub runner: each piece, JavaScript and the jit
  data/gnome-pane.json     Gnome world in the Claude app's browser pane: the page's test hooks, interpreted and the jit"""
import html, json, math, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); DATA = os.path.join(HERE, "data")
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
def load(f):
    p = os.path.join(DATA, f)
    return json.load(open(p)) if os.path.exists(p) else None
B = load("bench-floats.json"); GR = load("gnome-runner.json"); GP = load("gnome-pane.json"); META = load("builds.json") or {}
gm = lambda xs: math.exp(sum(math.log(x) for x in xs) / len(xs)) if xs else float("nan")
def ms(x): return "–" if x is None else (f"{x:,.0f}" if x >= 100 else f"{x:.1f}" if x >= 10 else f"{x:.2f}" if x >= 1 else f"{x:.3f}")
def dur(x): return "–" if x is None else (f"{x / 60000:,.0f} min" if x >= 600000 else f"{x / 1000:,.0f} s" if x >= 10000 else f"{ms(x)} ms")
def times(x): return "–" if x is None else (f"{x:,.0f}×" if x >= 100 else f"{x:.1f}×" if x >= 10 else f"{x:.2f}×")
def way(g, nums, w):
    try: d = B["games"][g][nums][w]; return d.get("ms")
    except (KeyError, TypeError): return None
def same(g, nums, w):
    try: return B["games"][g][nums][w].get("same")
    except (KeyError, TypeError): return None
GAMES = sorted(B["games"]) if B else []
NAMES = {"bricks": "Bricks", "bugs": "Bugs", "checkers": "Checkers", "dig": "Gnome dig", "downhill": "Downhill", "go": "Go", "mahjong": "Mahjong", "mahjong-solitaire": "Mahjong solitaire",
         "minesweeper": "Minesweeper", "pinball": "Pinball", "snake": "Snake", "solitaire": "Solitaire", "starwave": "Star wave", "trails": "Trails"}

def ratios(a_nums, a_w, b_nums, b_w):
    out = {}
    for g in GAMES:
        a, b = way(g, a_nums, a_w), way(g, b_nums, b_w)
        if a and b: out[g] = b / a
    return out
R_JIT_JS = ratios("floats", "plain JS", "floats", "jit"); R_INT_JIT = ratios("floats", "jit", "floats", "interpreted")
R_FI_JIT = ratios("ints", "jit", "floats", "jit"); R_FI_INT = ratios("ints", "interpreted", "floats", "interpreted")
R_FRESH = ratios("floats", "jit", "floats", "jit, fresh copies"); R_AOT = ratios("floats", "jit", "floats", "compiled")
R_JIT_JS_INT = ratios("ints", "plain JS", "ints", "jit")

def t_games():
    h = ('<div class="wrap"><table class="nums"><thead><tr><th class="l">game</th><th class="l">its own run</th><th>plain JS</th><th>the jit</th><th>÷ JS</th>'
         '<th>interpreted</th><th>÷ the jit</th><th>answers</th></tr></thead><tbody>')
    for g in GAMES:
        js, jt, it = way(g, "floats", "plain JS"), way(g, "floats", "jit"), way(g, "floats", "interpreted")
        ok = [same(g, "floats", w) for w in ("jit", "interpreted", "plain JS") if same(g, "floats", w) is not None]
        h += (f'<tr><td class="l">{E(NAMES.get(g, g))}</td><td class="l">{E(B["games"][g]["what"])}</td><td>{ms(js)} ms</td><td>{ms(jt)} ms</td><td>{times(R_JIT_JS.get(g))}</td>'
              f'<td>{ms(it)} ms</td><td>{times(R_INT_JIT.get(g))}</td><td>{"the same" if ok and all(ok) else "DIFFER" if ok else "–"}</td></tr>')
    h += (f'<tr><td class="l"><b>geometric mean</b></td><td></td><td></td><td></td><td><b>{times(gm(list(R_JIT_JS.values())))}</b></td><td></td>'
          f'<td><b>{times(gm(list(R_INT_JIT.values())))}</b></td><td></td></tr>')
    return h + "</tbody></table></div>"

def t_numbers():
    h = ('<div class="wrap"><table class="nums"><thead><tr><th class="l">game</th><th>the jit, Ints</th><th>the jit, Floats</th><th>÷</th>'
         '<th>interpreted, Ints</th><th>interpreted, Floats</th><th>÷</th></tr></thead><tbody>')
    for g in GAMES:
        h += (f'<tr><td class="l">{E(NAMES.get(g, g))}</td><td>{ms(way(g, "ints", "jit"))} ms</td><td>{ms(way(g, "floats", "jit"))} ms</td><td>{times(R_FI_JIT.get(g))}</td>'
              f'<td>{ms(way(g, "ints", "interpreted"))} ms</td><td>{ms(way(g, "floats", "interpreted"))} ms</td><td>{times(R_FI_INT.get(g))}</td></tr>')
    h += (f'<tr><td class="l"><b>geometric mean</b></td><td></td><td></td><td><b>{times(gm(list(R_FI_JIT.values())))}</b></td><td></td><td></td>'
          f'<td><b>{times(gm(list(R_FI_INT.values())))}</b></td></tr>')
    return h + "</tbody></table></div>"

J = load("bench-floats-jit.json")
def jway(g, nums, w):
    try: return J["games"][g][nums][w].get("ms")
    except (KeyError, TypeError): return None
def jratios(a_nums, a_w, b_nums, b_w):
    out = {}
    for g in GAMES:
        a, b = jway(g, a_nums, a_w), jway(g, b_nums, b_w)
        if a and b: out[g] = b / a
    return out
RJ_FI = jratios("ints", "jit", "floats", "jit"); RJ_JS_F = jratios("floats", "plain JS", "floats", "jit"); RJ_JS_I = jratios("ints", "plain JS", "ints", "jit")
RJ_FRESH = jratios("floats", "jit", "floats", "jit, fresh copies")

def t_numbers():
    h = ('<div class="wrap"><table class="nums"><thead><tr><th class="l">game</th><th>the jit, Ints</th><th>the jit, Floats</th><th>Floats ÷ Ints</th>'
         '<th>interpreted, Ints</th><th>interpreted, Floats</th><th>Floats ÷ Ints</th></tr></thead><tbody>')
    for g in GAMES:
        h += (f'<tr><td class="l">{E(NAMES.get(g, g))}</td><td>{ms(jway(g, "ints", "jit"))} ms</td><td>{ms(jway(g, "floats", "jit"))} ms</td><td>{RJ_FI.get(g, float("nan")):.2f}</td>'
              f'<td>{ms(way(g, "ints", "interpreted"))} ms</td><td>{ms(way(g, "floats", "interpreted"))} ms</td><td>{R_FI_INT.get(g, float("nan")):.2f}</td></tr>')
    h += (f'<tr><td class="l"><b>geometric mean</b></td><td></td><td></td><td><b>{gm(list(RJ_FI.values())):.2f}</b></td><td></td><td></td>'
          f'<td><b>{gm(list(R_FI_INT.values())):.2f}</b></td></tr>')
    return h + ("</tbody></table></div><p class=\"note\">The jit’s columns from <code>bench/floats-jit</code> (run 46280141721: no interpreter in the process, five rounds of each, "
                "Ints and Floats interleaved, the mean); the interpreter’s from <code>bench/floats</code> (run 46279716223, three rounds). Each row on one runner; rows on different runners.</p>")

GP_ROWS = []
def t_gnome():
    h = ('<div class="wrap"><table class="nums"><thead><tr><th class="l">piece</th><th>plain JS</th><th>the jit</th><th>÷ JS</th>'
         '<th>interpreted</th><th>÷ the jit</th><th class="l">by default</th></tr></thead><tbody>')
    pane = (GP or {}).get("rows", {})
    def row(name, js, hz, unit, key=None, default=""):
        it = pane.get(key, {}) if key else {}
        ih, ij = it.get("interp"), it.get("jit")
        h_ = (f'<tr><td class="l">{E(name)}</td><td>{ms(js)} {unit}</td><td>{ms(hz)} {unit}</td><td>{times(hz / js) if js and hz else "–"}</td>'
              f'<td>{dur(ih)}</td><td>{times(ih / ij) if ih and ij else "–"}</td><td class="l">{E(default)}</td></tr>')
        return h_
    G = GR
    h += row("the water, a step", G["water_ms_step"]["js"], G["water_ms_step"]["hazel"], "ms", "water", "JavaScript (⚙️ Advanced: Hazel)")
    h += row("the way to a gem, a search", G["way_20_ms"]["js"] / 20, G["way_20_ms"]["hazel"] / 20, "ms", "way", "JavaScript (⚙️: Hazel)")
    P = G["plan_ms"]
    h += row("the speed run’s order of 12 things", P["orderJS"], P["orderHazel"], "ms", "order", "JavaScript (⚙️: Hazel)")
    h += row("the great trees’ parts, in order", P["treesJS"], P["treesHazel"], "ms", "trees", "JavaScript (⚙️: Hazel)")
    h += row("336 gems, nearest first", P["nearestJS"], P["nearestHazel"], "ms", "nearest", "JavaScript (⚙️: Hazel)")
    h += row("the rivers, a step", G["rivers_ms_step"]["js"], G["rivers_ms_step"]["hazel"], "ms", "rivers", "JavaScript (⚙️: Hazel)")
    F = G["folk_ms_step"]
    for k, n in [("walk", "80 villagers walking, a step"), ("squirrels", "14 squirrels, a step"), ("bugs", "70 insects, a step"), ("hawks", "2 hawks, a step")]:
        h += row(n, F["js"][k], F["hazel"][k], "ms", "folk_" + k, "JavaScript (⚙️: Hazel)")
    names = {"Fly.step": "the magic carpet, a step", "Tail.step": "the cat tail’s flight, a step", "through": "Clover’s ride, a step", "Boulder.step": "a boulder, a step",
             "Pickup.step": "picking things up, a step", "Wind.step": "the wind, a step", "Bunny.step": "a wild bunny, a step", "Frog.step": "a frog, a step",
             "Bird.step": "a songbird, a step", "Bird.swim": "a duck or swan, a step", "Jelly.step": "the flying jellyfish, a step"}
    for p in G["pieces"]:
        h += row(names.get(p["fn"], p["piece"]), p["js_us"], p["hazel_us"], "µs", None, "Hazel (⚡: JavaScript)")
    return h + "</tbody></table></div>"

# ---- the numbers the text quotes
gmv = lambda d: gm(list(d.values()))
lo = lambda d: min(d, key=d.get); hi = lambda d: max(d, key=d.get)
R_INT_JS = ratios("floats", "plain JS", "floats", "interpreted")
GRw, GRp = GR["water_ms_step"], GR["plan_ms"]
pieces = {p["fn"]: p for p in GR["pieces"]}
pc_ratios = [p["hazel_us"] / p["js_us"] for p in GR["pieces"]]
pane = (GP or {}).get("rows", {})
def pane_ratio(k):
    r = pane.get(k, {}); return (r.get("interp") / r.get("jit")) if r.get("interp") and r.get("jit") else None
pane_rs = [x for x in (pane_ratio(k) for k in pane if k != "order") if x]
PO = pane.get("order", {})
N = {
 "updated": updated,
 "jit_js": f"{gmv(R_JIT_JS):.1f}", "jit_js_lo": f"{R_JIT_JS[lo(R_JIT_JS)]:.1f}", "jit_js_lo_g": NAMES[lo(R_JIT_JS)], "jit_js_hi": f"{R_JIT_JS[hi(R_JIT_JS)]:.0f}", "jit_js_hi_g": NAMES[hi(R_JIT_JS)],
 "int_jit": f"{gmv(R_INT_JIT):,.0f}", "int_jit_lo": f"{R_INT_JIT[lo(R_INT_JIT)]:,.0f}", "int_jit_lo_g": NAMES[lo(R_INT_JIT)], "int_jit_hi": f"{R_INT_JIT[hi(R_INT_JIT)]:,.0f}", "int_jit_hi_g": NAMES[hi(R_INT_JIT)],
 "int_js": f"{gmv(R_INT_JS):,.0f}", "aot_jit": f"{gmv(R_AOT):.1f}", "fresh": f"{gmv(RJ_FRESH):.2f}",
 "fi_jit": f"{gmv(RJ_FI):.2f}", "fi_jit_lo": f"{RJ_FI[lo(RJ_FI)]:.2f}", "fi_jit_lo_g": NAMES[lo(RJ_FI)], "fi_jit_hi": f"{RJ_FI[hi(RJ_FI)]:.2f}", "fi_jit_hi_g": NAMES[hi(RJ_FI)],
 "fi_int": f"{gmv(R_FI_INT):.2f}", "fi_int_lo": f"{R_FI_INT[lo(R_FI_INT)]:.2f}", "fi_int_hi": f"{R_FI_INT[hi(R_FI_INT)]:.2f}",
 "jit_js_int_j": f"{gmv(RJ_JS_I):.1f}", "jit_js_flt_j": f"{gmv(RJ_JS_F):.1f}",
 "g_water_x": f"{GRw['hazel'] / GRw['js']:.0f}", "g_order_x": f"{GRp['orderHazel'] / GRp['orderJS']:.1f}", "g_pc_lo": f"{min(pc_ratios):.1f}", "g_pc_hi": f"{max(pc_ratios):.1f}",
 "g_int_x": (f"{min(pane_rs):,.0f} to {max(pane_rs):,.0f}" if pane_rs else "(still being measured)"),
 "g_order_int_min": (f"{PO['interp'] / 60000:,.0f}" if PO.get("interp") else "?"), "g_order_int_jit": (f"{PO['jit']:.0f}" if PO.get("jit") else "?"),
 "g_order_int_x": (f"{PO['interp'] / PO['jit']:,.0f}" if PO.get("interp") and PO.get("jit") else "?"),
}
FIG = {"t_games": t_games(), "t_numbers": t_numbers(), "t_gnome": t_gnome()}

T = {}
T["gn_short"] = (f"compiled, a creature’s or a flight’s step takes {N['g_pc_lo']} to {N['g_pc_hi']} times its JavaScript twin’s, the water {N['g_water_x']} times and the planning {N['g_order_x']}; "
                 f"interpreted, {N['g_int_x']} times the jit’s, and the planning’s order {N['g_order_int_min']} minutes, {N['g_order_int_x']} times; what runs by default is a small part of a frame.")
T["ex_short"] = (f"compiled, the 14 games take {N['jit_js']} times plain JavaScript (geometric mean; {N['jit_js_lo']} to {N['jit_js_hi']}); interpreted, {N['int_jit']} times the jit; "
                 "every answer the same as before, in Floats.")
T["nb_short"] = (f"in Floats the games take {N['fi_jit']} of their Int time compiled, {N['fi_int']} interpreted: small whole numbers are the exact helpers’ fast path. "
                 "Where Ints grow past 2<sup>53</sup> (Gnome world’s random numbers) Floats were thirteen times as fast.")
T["fuel_line"] = "Gnome world’s order of things: 32.8 ms as compiled, 26.8 ms with the check taken out by hand, ^report(71)"
T["sec_gnome"] = (
 f"<p><b>Compiled, Gnome world’s Hazel takes {N['g_pc_lo']} to {N['g_pc_hi']} times its JavaScript twin’s time for a creature’s or a flight’s step, and more where it handles much data at once: "
 f"{N['g_water_x']} times for a step of the water, {N['g_order_x']} times for the speed run’s planning. Interpreted, the pieces take {N['g_int_x']} times the jit’s time, "
 f"and the speed run’s order of 12 things took {N['g_order_int_min']} minutes, against {N['g_order_int_jit']} ms with the jit: {N['g_order_int_x']} times, far past any game’s ratio, and not explained yet. "
 "What Gnome world runs in Hazel by default (the gnome’s step, the flights, the ride, the boulders, the pickups, the wind and the wild creatures) is a small part of a frame: the gnome’s step "
 "takes 0.015 ms against 0.010 in JavaScript, and a frame’s drawing, in JavaScript, 8.5 ms.</b> The JavaScript and the jit on a GitHub runner, in the save check of 0.0.162 (its rules compiled "
 "ahead of time by the hazeljs build); the interpreter in the Claude app’s browser pane on the laptop, hidden and so slower than a runner, against the jit in the same pane on the same calls, as "
 "few as one to five, the jit’s the median of three rounds, so its ratio is rough:</p>\n" + FIG["t_gnome"] +
 "\n<p>Every piece gives the page’s own answers, compiled and interpreted: the save check compares each with its JavaScript twin call by call, and the pane’s test hooks do the same. "
 "Why the gap is largest for the water, the way and the planning is ^report(71)’s finding (<a href=\"../071/#why\">#why</a>): how the data is held and handed over, not the arithmetic. "
 "The water calls Hazel 4,600 times a step with fresh records each time; the way and the planning keep trees where JavaScript keeps arrays. "
 "Shaped as the page’s own way, with its rows in lists that <code>map</code> makes, read by <code>nth</code> in one step, the planning’s order went from 43 ms to 15 in the page (0.0.162).</p>")
T["sec_examples"] = (
 f"<p><b>Compiled, the 14 games’ Hazel, now in Floats, takes {N['jit_js']} times their plain JavaScript’s time (the geometric mean over each game’s own run), from {N['jit_js_lo']} times "
 f"({N['jit_js_lo_g']}) to {N['jit_js_hi']} times ({N['jit_js_hi_g']}). Interpreted, it takes {N['int_jit']} times the jit’s time ({N['int_jit_lo']} times for {N['int_jit_lo_g']} to "
 f"{N['int_jit_hi']} for {N['int_jit_hi_g']}), {N['int_js']} times JavaScript’s. Every answer, compiled and interpreted, is the same as the old Int rules’ compiled code gives.</b> "
 "Each game’s own run (a game of moves, a hand, a deal, 600 frames of the robot playing) is recorded once and replayed by each way, three rounds, on one GitHub runner a game "
 "(hazeljs-examples <code>bench/floats</code>, run 46279716223, with the library of <code>trial/912-interp-aliases</code>, whose jit is the hazeljs branch’s):</p>\n" + FIG["t_games"] +
 "\n<ul>"
 f"<li><b>Ahead of time.</b> The jit in these tables is today’s: the hazeljs branch’s, compiling as the program is built. The pages run slower than that. They still run each game’s <code>compiled.js</code>, "
 f"compiled from its Int rules by the jit of 11-19, which takes {N['aot_jit']} times as long as today’s jit "
 "(geometric mean): records as objects, direct calls, loops for self tail calls and lists as segments came after it. The next step for the pages is Gnome world’s: rules compiled ahead of time by today’s library, "
 "checked against the rules’ text, kept in a file the page loads. One change is in neither: counting steps only where a run can be long (<code>trial/911-jit-costs</code>, 0.906 of the jit’s time on these games, in Ints), not merged yet.</li>"
 f"<li><b>Fresh state.</b> A page that builds its state fresh at each call pays more for crossing: with every argument a fresh copy, the runs take {N['fresh']} times as long (geometric mean; the jit-only run below).</li>"
 "<li><b>The spread.</b> Pinball is nearly at JavaScript’s speed: its time is floating-point physics, the same arithmetic in both. The games furthest from it walk lists and make records where "
 "their JavaScript twins index arrays and write in place, as Gnome world’s water and planning do.</li>"
 "<li><b>The readings</b> (the I Ching, the Tarot, astrology, the petri net) have no own run in the bench; their answers in Floats are checked by <code>compare-compiled</code> and their node checks (below, How this was measured).</li></ul>")
T["sec_numbers"] = (
 f"<p><b>In Floats the 14 games take {N['fi_jit']} of their Int version’s time compiled (geometric mean; from {N['fi_jit_lo']} for {N['fi_jit_lo_g']} to {N['fi_jit_hi']} for {N['fi_jit_hi_g']}), "
 f"and {N['fi_int']} interpreted ({N['fi_int_lo']} to {N['fi_int_hi']}). Their numbers are small whole numbers, the exact-integer helpers’ fast path, so Floats change them little. "
 "Where Ints grow large the difference is large: Gnome world’s random numbers pass 2<sup>53</sup> on the way, and an insect’s step took 4.7 µs in Ints, 0.37 µs in Floats.</b></p>"
 "<p>After the jit a Float is a JavaScript number and <code>a +. b</code> is <code>a + b</code>. An Int is a number while it is a safe integer and a <code>BigInt</code> past 2<sup>53</sup>, so every "
 "operation goes through the runtime, which tests both operands, does the arithmetic, tests the range, and falls to <code>BigInt</code> when it must:</p>"
 "<pre class=\"code\">iadd(a, b) { if (typeof a === \"number\" &amp;&amp; typeof b === \"number\") { const r = a + b;\n"
 "    if (r &lt;= 9007199254740991 &amp;&amp; r &gt;= -9007199254740991) return r; }\n"
 "  return this.inorm(BigInt(a) + BigInt(b)); }</pre>"
 "<p>For small numbers the engine inlines that, and the tests cost a little. Past 2<sup>53</sup> each operation makes <code>BigInt</code>s, which is what Folk.hz’s random numbers did at every draw. "
 "Integer division is <code>$R.idiv</code>, which also checks for 0; in Floats it is <code>floor(a / b)</code>, through the runtime’s builtin table until builtins are read once (^ticket(911)).</p>\n"
 + FIG["t_numbers"] +
 "\n<ul><li><b>Bugs</b> is the one game slower in Floats, and only as the page calls it, handing back the state the last step gave (1.31 times); with fresh copies of the state its time is the same. "
 "The difference is in the crossing, how a returned list or record is taken in again, not in the arithmetic. It is not explained yet. In the pane, interleaved in one page, its Floats took 1.3 ms against 1.4 in Ints.</li>"
 "<li><b>Gnome world, where Floats paid</b> (^report(71)): an insect’s step 4.7 µs to 0.37; the planning’s order, compiled alone, 41 ms to 30.</li>"
 "<li><b>Checkers</b> keeps its sides’ pieces as bit sets up to 2<sup>32</sup>. As Ints they crossed to the page cut to 32 bits by the library and were widened again by hand; as Floats they cross whole.</li></ul>"
 "<p><b>Four traps, found writing the examples in Floats (^ticket(912)).</b></p><ul>"
 "<li><code>float_mod</code> is not the same in the interpreter and the jit. The interpreter computes it as the fraction of a / b times b (BuiltinsBase.re), which is inexact unless b is a power of two: "
 "<code>float_mod(7., 3.)</code> is 1.0000000000000004 there, 1 compiled (JavaScript’s <code>%</code>). The examples use <code>a - floor(a / b) * b</code>, exact in both for whole numbers under 2<sup>53</sup>. "
 "Astrology’s older <code>float_mod(x, 360.)</code> differs slightly between the two.</li>"
 "<li><code>string_of_float</code> writes 3 as “3.”, and the jit does not compile it, so a program that uses it runs interpreted. A whole number is written <code>string_of_int(int_of_float(x))</code>.</li>"
 "<li>The library’s interpreter read a parameter typed by a type alias (<code>let robot : Game -&gt; Float</code>, <code>type Game = (…)</code>) as untyped, every whole number an <code>Int</code>, "
 "and stopped on <code>Int 1 == 1.</code>. Elaboration drops type aliases, so the fix (<code>trial/912-interp-aliases</code>, 4cf718671c then 75f06dc1a8) reads them from the program as written.</li>"
 "<li>Every page but Snake and Gnome world interpreted edited rules, and <code>?interpreted</code>, with hazeljs 0.0.4 from npm, which read every whole number from JavaScript as an <code>Int</code>, whatever type the rules declare. "
 "There, in Floats, the Petri net refused all of 100 events (in Ints it fired them in 366 ms) and the Tarot’s “Choice” spread stuck; the I Ching and astrology, whose pages hand Hazel only fractions, tags and text, ran as in Ints. "
 "So the Float rules waited on a branch (<code>floats</code>) for hazeljs 0.0.15, published on 11-29 with the library of <code>trial/912-interp-aliases</code>, whose interpreter reads arguments by their declared type. "
 "The pages load it since their release 0.0.163, where the Petri net fires all 100 events through Hazel (277 ms, in the browser pane) and the Tarot deals every spread, the Choices among them.</li></ul>")
T["in_short"] = (
 f"After the jit, Hazel runs as JavaScript, and in the examples it takes about {N['jit_js']} times their plain JavaScript’s time (the 14 games, geometric mean; from {N['jit_js_lo']} to {N['jit_js_hi']} times); "
 f"the interpreter takes about {N['int_jit']} times the jit’s. Gnome world’s compiled pieces take {N['g_pc_lo']} to {N['g_pc_hi']} times their twins’ for a step, more where data is handed over in bulk "
 f"(the water {N['g_water_x']} times). Every example is now written in Floats with every answer the same (on the pages since their 0.0.163, with hazeljs 0.0.15 from npm), and that changed the games’ compiled time little ({N['fi_jit']} of the Int time), "
 "because their integers are small; it paid in Gnome world, where they were not. After the jit, values are JavaScript’s own forms (lists as cells or array segments, records as objects); "
 "computation is JavaScript functions and calls, self tail calls as loops, matches as chains of tests, plus checks: a fuel step at each function, guards on record reads, exact integers. "
 "Next for values: let the interpreter carry the jit’s forms as a foreign value, taken apart only where it is read, so mixed mode converts nothing a compiled function passes to another. "
 "Next for computation: compile a group of mutually tail-recursive functions as one loop with a switch on which is running, as a single function’s self tail calls already are; then read types to drop the guards.")
T["sec_method"] = (
 "<p><b>Every number above names its build and its run here.</b></p>"
 "<div class=\"wrap\"><table class=\"nums\"><thead><tr><th class=\"l\">what</th><th class=\"l\">build</th></tr></thead><tbody>"
 + "".join(f"<tr><td class=\"l\">{E(k)}</td><td class=\"l\">{E(v)}</td></tr>" for k, v in META.items()) +
 "</tbody></table></div><ul>"
 "<li><b>The games</b>: hazeljs-examples <code>bench/floats</code> (71c2fd1), run 46279716223: for each game, a GitHub runner of its own; each of three rounds runs "
 "<code>node/package-bench.mjs --runs --aot-as-is</code> on the Int rules (<code>--rules=ints</code>) and on the Float rules, a fresh process each. A run is recorded once with compiled.js and "
 "replayed by each way; the interpreter plays it once, the others to warm up and then at least five times and 0.3 s, the median taken; the table is the mean of the rounds. Every way’s final state is compared with compiled.js’s.</li>"
 "<li><b>Int against Float, compiled</b>: <code>bench/floats-jit</code> (7ec180a), run 46280141721, the same without the interpreter (<code>--no-interp</code>), five rounds: the interpreter’s run "
 "in the same process changed the jit’s times after it (the first run, 46278627992, made with the library before the alias fix, had its Float processes slowed throughout, plain JavaScript too, and is not used).</li>"
 "<li><b>Gnome world</b>: the JavaScript and the jit from the save check of 0.0.162 (run 46275371392); the interpreter in the browser pane (Gnome world at <code>?test&amp;interpreted&amp;libat=trial/912-interp-aliases</code>, "
 "its rules built interpreted in 32 s), through the page’s test hooks (<code>riversSame</code>, <code>folkSame</code>, <code>waterSame</code>, <code>waySame</code>, <code>planSame</code>), each comparing Hazel with the page’s JavaScript; "
 "the jit in the same pane, the same hooks and counts, compiled as the page loaded (28 s), the median of three rounds. Both gave the JavaScript’s answers at every call.</li>"
 "<li><b>The Float rewrite</b>: six helper agents, one set of games each, from a brief of facts checked first in the pane (<code>use Float in</code>, literals by the type they meet, the Int-only builtins, "
 "exact quotients); every example then type-checked and compiled whole under the jit in the pane, Snake’s robot games compared state by state with compiled.js (1,800 steps), and the bench’s answers above. "
 "The readings and the games again by <code>compare-compiled</code> and each example’s own node check (the bench’s checks job, {checks}).</li>"
 "<li><b>Compiled code</b> in sections 4 and 7: <code>Hazel.compile</code> of the hazeljs build, with the fuel check and the label test abbreviated; the depths of mutual and self recursion measured in the pane.</li></ul>")

CHECKS = (load("checks.json") or {}).get("summary", "run 46279716223")
T["sec_method"] = T["sec_method"].replace("{checks}", CHECKS)
FIG.update(N); FIG.update(T)
body = open(os.path.join(HERE, "body.html"), encoding="utf-8").read()
for k, v in FIG.items(): body = body.replace("{{" + k + "}}", str(v))
left = re.findall(r"\{\{(\w+)\}\}", body); assert not left, left
TITLE = "The State of hazel-jit"
DESC = (f"After the jit, Hazel runs as JavaScript: the 14 example games take {N['jit_js']} times their plain JavaScript (now written in Floats, every answer the same), "
        f"the interpreter {N['int_jit']} times the jit. How values and computation look after the jit, what Floats changed, and next steps: "
        "the interpreter carrying the jit's values without converting them, and mutual tail recursion as one loop.")
EXTRA = """
  table.nums td, table.nums th { text-align: right; font-variant-numeric: tabular-nums; } table.nums td.l, table.nums th.l { text-align: left; }
  .wrap { overflow-x: auto; } p.note { font-size: 0.9em; color: var(--muted); }
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(DESC)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body)

def thumb(mode):
    base = ".h{fill:#1f2328;font:700 15px system-ui,sans-serif}.m{fill:#5b6470;font:10px system-ui,sans-serif}.k{fill:#1f2328;font:700 11px system-ui,sans-serif}.a{fill:#0f766e}.b{fill:#6d28d9}.c{fill:#b45309}"
    dark = ".h{fill:#e8e6e3}.m{fill:#a2a9b3}.k{fill:#e8e6e3}.a{fill:#5eead4}.b{fill:#c4b5fd}.c{fill:#fbbf24}"
    style = base + ("\n" + dark if mode == "dark" else "\n@media (prefers-color-scheme: dark) {" + dark + "}" if mode == "auto" else "")
    js, jt, it = 1.0, gmv(R_JIT_JS), gmv(R_JIT_JS) * gmv(R_INT_JIT)
    X = lambda v: 220 * math.log10(v) / math.log10(max(it, 10) * 1.2) + 4
    rows = [("plain JavaScript", js, "a"), ("hazel-jit", jt, "b"), ("interpreted", it, "c")]
    out = []
    for i, (n, v, cls) in enumerate(rows):
        y = 62 + i * 40
        out.append(f'<text class="m" x="16" y="{y - 4}">{n}</text><rect class="{cls}" x="16" y="{y}" width="{X(v):.1f}" height="14"/><text class="k" x="{24 + X(v):.1f}" y="{y + 11}">{v:,.0f}×</text>' if v >= 10 else
                   f'<text class="m" x="16" y="{y - 4}">{n}</text><rect class="{cls}" x="16" y="{y}" width="{X(v):.1f}" height="14"/><text class="k" x="{24 + X(v):.1f}" y="{y + 11}">{v:.1f}×</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200">\n<style>{style}\n</style>\n'
            '<text class="h" x="16" y="26">The state of hazel-jit</text>\n<text class="m" x="16" y="42">14 games’ own runs, time (log scale)</text>\n'
            + "".join(out) + '\n<text class="m" x="16" y="186">in Floats, every answer the same</text>\n</svg>\n')
for name, mode in [("thumb-light.svg", "light"), ("thumb-dark.svg", "dark"), ("thumb.svg", "auto")]: open(os.path.join(HERE, "img", name), "w").write(thumb(mode))
meta = {"title": TITLE, "blurb": DESC, "builds": META,
        "runs": {"games": "hazeljs-examples bench/floats run 46279716223; bench/floats-jit run 46280141721", "gnome": "world-save.yml run 46275371392 (0.0.162); the browser pane for the interpreter"},
        "files": ["data/bench-floats.json", "data/bench-floats-jit.json", "data/gnome-runner.json", "data/gnome-pane.json", "data/checks.json", "data/builds.json", "parse_bench.py", "gen072.py"]}
json.dump(meta, open(os.path.join(DATA, "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 072/index.html;", updated)
for k in sorted(N): print(f"  {k}: {N[k]}")
