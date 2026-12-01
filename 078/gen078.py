#!/usr/bin/env python3
"""^report(78): Hazel's call, a host's method called as an action (^ticket(922)). Matthew, 2026-12-01: "let's write a report about
this call feature, where it fits, what it does, how much of our "JS into Hazel" task it unlocks, and some concrete examples of
Hazel and post JITJS." After ^ticket(919)'s trial: "We may need a monadic/effectful way to issue method calls on an object";
"Yes, trial call"; "Close the 12% gap" (its cause measured here, its fix not yet made).

Writes 078/index.html, data/meta.json and img/thumb*.svg from data/call.json (the examples' Hazel and the jit's JavaScript, the
measurements and their runs), data/examples.json (one helper of Birds.hz and BirdsCall.hz, compiled), data/pebble.json (a field
cell's update, compiled and run) and data/unlock.json (world/app.js's top-level pieces by the strongest thing each needs)."""
import html, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
J = lambda f: json.load(open(os.path.join(HERE, "data", f), encoding="utf-8"))
CALL, EX, PEB, UN = J("call.json"), J("examples.json"), J("pebble.json"), J("unlock.json")
T = CALL["times"]
med = lambda xs: sorted(xs)[len(xs) // 2]
RD = T["chrome_in"]["rounds"]
per_round = [c / b for c, b in zip(RD["call"], RD["buffer"])]

def code(src, lang, note=""):
    return (f'<p class="note">{note}</p>' if note else "") + f'<pre class="code" data-lang="{lang}">{E(src.strip())}</pre>'

def jsfmt(js):
    """the jit's JavaScript is one line; broken here at its statements, for reading (nothing else changed)"""
    out = re.sub(r"; (?=(let |return |if |x\$|t\$|[a-z]+\$\d+ = |buf\$|p\$))", ";\n  ", js)
    return out.replace("{ if (--$R.fuel", "{\n  if (--$R.fuel").replace("(() => { ", "(() => {\n  ")

# ---- Figure 1: the two ways a Hazel action reaches the canvas (made-up numbers: an ellipse 12 by 6 at 40, 30, in brown)
def fig_paths():
    def box(x, y, w, h, title, lines, hz=False):
        fill = "color-mix(in srgb, var(--good) 16%, var(--paper))" if hz else "var(--paper)"
        stroke = "var(--good)" if hz else "var(--line)"
        t = "".join(f'<text class="small mono" x="{x + 10}" y="{y + 38 + 15 * i}">{E(l)}</text>' for i, l in enumerate(lines))
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}"/><text x="{x + 10}" y="{y + 20}" font-weight="700">{E(title)}</text>{t}'
    def arrow(x1, y1, x2, y2, label):
        return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="var(--muted)" stroke-width="1.6" marker-end="url(#ah78)"/>'
                f'<text class="small" x="{(x1 + x2) / 2}" y="{y1 - 8}" text-anchor="middle">{E(label)}</text>')
    return f'''<svg class="fig" viewBox="0 0 900 400" role="img" aria-label="Above: a Hazel action writes numbered calls into the page's Float32Array, and the page's replay turns them into the canvas's calls. Below: a Hazel action calls the canvas's methods itself.">
<defs><marker id="ah78" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="var(--muted)"/></marker></defs>
<text x="8" y="20" font-weight="700">The buffer: Hazel writes numbers, the page replays them</text>
{box(8, 34, 200, 120, "Hazel: el(…)", ["w3(buf, at, 1., col, 6.)", "w8(buf, at, 29., 480, …)", "w1(buf, at, 10.)"], True)}
{box(270, 34, 300, 120, "the page’s Float32Array", ["… 1 8014374 6", "  29 480 360 144 72 0 0 7", "  10 …", "(each number a 32-bit float)"])}
{box(632, 34, 260, 120, "replayCalls, then the canvas", ["case 1: fillStyle = rgbText(k)", "case 6: beginPath()", "case 29: ellipse(b[i+1], …)", "case 10: fill()"])}
{arrow(208, 94, 270, 94, "writes")}{arrow(570, 94, 632, 94, "replays")}
<text x="8" y="200" font-weight="700">call: Hazel calls the canvas itself</text>
{box(8, 214, 200, 120, "Hazel: el(…)", ["fillStyle := rgbS(col)", "call(buf, “beginPath”, ())", "call(buf, “ellipse”, (…))", "call(buf, “fill”, ())"], True)}
{box(632, 214, 260, 120, "the canvas", ["fillStyle = “rgb(122,76,38)”", "beginPath()", "ellipse(480, 360, 144, 72, 0, 0, 7)", "fill()"])}
{arrow(208, 274, 632, 274, "the jit writes buf[“ellipse”](…): each number a double, no table, no replay")}
<text class="small" x="8" y="368">Green: Hazel, compiled by hazel-jit. Plain: the page’s JavaScript and the browser. The same four canvas calls either way; what differs is the trip.</text>
<text class="small" x="8" y="386">An illustration with made-up numbers (an ellipse at 480, 360), not a measurement.</text>
</svg>'''

# ---- Figure 2: what call unblocks, by the strongest thing each piece of world/app.js needs
def fig_unlock():
    rows = [("the game’s own code still to port", "game_own"), ("… the drawing left", "drawing_left"), ("… the update around the rules", "update"),
            ("the page around the game", "page"), ("all the JavaScript with no Hazel counterpart", "no_counterpart")]
    segs = [("cells: logic over the state, properties set", lambda d: d["needs"].get("logic", 0) + d["needs"].get("property", 0), "var(--good)"),
            ("call: the canvas", lambda d: d["method_on"].get("canvas", 0), "var(--accent)"),
            ("call: DOM, audio, storage", lambda d: sum(d["method_on"].get(k, 0) for k in ("dom", "audio", "storage", "speech/pad/files")), "color-mix(in srgb, var(--accent) 55%, var(--paper))"),
            ("call (or handed in): the clock, the dice", lambda d: d["method_on"].get("clock or dice only", 0), "color-mix(in srgb, var(--accent) 30%, var(--paper))"),
            ("neither: callbacks, results that come later", lambda d: d["needs"].get("callback", 0) + d["needs"].get("async", 0), "var(--warn)")]
    X0, W = 330, 540; y = 40; out = []
    for label, k in rows:
        d = UN[k]; x = X0
        out.append(f'<text x="8" y="{y + 15}">{E(label)}</text><text class="small" x="8" y="{y + 30}" fill="var(--muted)">{d["chars"] // 1000}k characters</text>')
        for _, f, col in segs:
            w = f(d) / 100 * W
            if w > 0.5:
                out.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="22" fill="{col}"/>')
                if w > 34: out.append(f'<text class="small" x="{x + w / 2:.1f}" y="{y + 15}" text-anchor="middle">{f(d):.0f}%</text>')
            x += w
        y += 44
    leg = "".join(f'<rect x="{8 + (i % 3) * 300}" y="{y + 6 + (i // 3) * 20}" width="12" height="12" fill="{col}"/><text class="small" x="{26 + (i % 3) * 300}" y="{y + 16 + (i // 3) * 20}">{E(n)}</text>' for i, (n, _, col) in enumerate(segs))
    return (f'<svg class="fig" viewBox="0 0 900 {y + 50}" role="img" aria-label="What each part of world/app.js needs: cells, call, or neither">'
            f'<text x="8" y="22" font-weight="700">What each part of world/app.js needs from Hazel, at most (share of its characters)</text>' + "".join(out) + leg + "</svg>")

# ---- Figure 3: the birds, round by round (one runner, the same rounds, after the field test was fixed)
def fig_rounds():
    keys = [("js", "all JavaScript", "var(--muted)"), ("buffer", "the buffer and replay", "var(--good)"), ("call", "call", "var(--accent)")]
    top = 4.0; X0, Y0, W, H = 70, 30, 800, 190; n = 5; bw = 34; out = []
    for t in range(0, 5):
        yy = Y0 + H - t / top * H
        out.append(f'<line x1="{X0}" y1="{yy:.1f}" x2="{X0 + W}" y2="{yy:.1f}" stroke="var(--line)"/><text class="small" x="{X0 - 8}" y="{yy + 4:.1f}" text-anchor="end">{t} ms</text>')
    for r in range(n):
        cx = X0 + (r + 0.5) * W / n
        for j, (k, _, col) in enumerate(keys):
            v = RD[k][r]; h = v / top * H; x = cx + (j - 1.5) * (bw + 4)
            out.append(f'<rect x="{x:.1f}" y="{Y0 + H - h:.1f}" width="{bw}" height="{h:.1f}" rx="2" fill="{col}"><title>{E(k)}, round {r + 1}: {v:.2f} ms</title></rect>')
        out.append(f'<text class="small" x="{cx:.1f}" y="{Y0 + H + 18}" text-anchor="middle">round {r + 1}: call {per_round[r]:.2f}× the buffer</text>')
    leg = "".join(f'<rect x="{X0 + i * 220}" y="{Y0 + H + 34}" width="12" height="12" fill="{col}"/><text class="small" x="{X0 + 18 + i * 220}" y="{Y0 + H + 44}">{E(lbl)}</text>' for i, (_, lbl, col) in enumerate(keys))
    return (f'<svg class="fig" viewBox="0 0 900 {Y0 + H + 60}" role="img" aria-label="100 birds drawn three ways, five rounds">'
            f'<text x="8" y="18" font-weight="700">100 birds drawn, ms a frame, five rounds on one runner (run {E(T["chrome_in"]["run"])})</text>' + "".join(out) + leg + "</svg>")

FIG1, FIG2, FIG3 = fig_paths(), fig_unlock(), fig_rounds()
G, D, UP, PG, NC = UN["game_own"], UN["drawing_left"], UN["update"], UN["page"], UN["no_counterpart"]
unl = lambda d: round(d["needs"].get("logic", 0) + d["needs"].get("property", 0) + d["needs"].get("method", 0), 1)
nop = T["node_nop"]["ms"]; ct = T["colour_text"]

TITLE = "Hazel’s call: A Host’s Method as an Action"
sys.path.insert(0, os.path.join(ROOT, "tools")); import blurbs as BLURBS
DESC = BLURBS.get("078") or ""
body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 078 · Hazel’s call · 2026-12-01, revised {updated} MST · <span class="wip">work in progress</span> · after report 077</p>
<h1>{TITLE}</h1>
<p class="sub">Matthew, 2026-12-01, of ^report(77)’s survey of what the page’s JavaScript needs from the browser: “We may need a monadic/effectful way to issue method calls on an object”; then “Yes, trial call”; and: “let’s write a report about this call feature, where it fits, what it does, how much of our ‘JS into Hazel’ task it unlocks, and some concrete examples of Hazel and post JITJS.” It is on a trial branch of Hazel, <code>trial/908-call</code>, off the hazeljs package branch; ^ticket(919) and ^ticket(922).</p>
<p><b>In short: <code>call(o, "m", args)</code> is an action that calls a host object’s method when it runs, and hazel-jit compiles it to <code>o["m"](…)</code>, the browser’s own call. With the field cells Hazel already has, which write a page’s objects in place, it leaves {unl(G)}% of the game’s own JavaScript still to port needing nothing Hazel lacks, and all of the drawing and the update. Gnome world’s birds drawn by it match the JavaScript in every pixel, at about {med(per_round):.2f} times the buffer’s time; the gap is Hazel building colour text, 30 times slower than JavaScript, because the jit calls <code>string_of_int</code> through a table and checks every Int sum for overflow.</b></p>

<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#fits">Where it fits</a>: the action builtins, field cells beside it, and the host’s objects.</li>
<li><a href="#does">What it does</a>: its arguments, its answer, and what the interpreter does with it.</li>
<li><a href="#compiled">Compiled: a dot on a canvas</a>, in Hazel and in the jit’s JavaScript.</li>
<li><a href="#birds">The birds, two ways</a>: one helper as buffer writes and as calls, and the JavaScript it replaces.</li>
<li><a href="#update">An update through field cells</a>: a pebble falling, written in place.</li>
<li><a href="#unlocks">What it unlocks</a>: the page’s JavaScript by what it needs, before and after.</li>
<li><a href="#measured">Measured on the birds</a>: every pixel the same; the times, and a getter on every write.</li>
<li><a href="#gap">The gap left</a>: colour text, and the jit’s builtins and Int sums.</li>
<li><a href="#next">What it does not do yet</a>, and the questions for the design.</li>
<li><a href="#method">How this was made</a>.</li>
</ol>

<h2 id="fits">1. Where it fits</h2>
<p><b>Hazel’s actions (hazelgrove/hazel#2873) already read and write arrays and fields in place; <code>call</code> adds the one thing they could not do, call a method, so that an action can work a host’s object as JavaScript does.</b> An action is a value that says what to do, done only when run; the jit (#2859) compiles one to statements on the page’s own arrays and objects.</p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">builtin</th><th class="l">what it does when run</th><th class="l">the jit writes</th></tr></thead><tbody>
<tr><td class="l"><code>get(cell(a, i))</code>, <code>a[i] := v</code></td><td class="l">read or write an array’s element (Floats32, Bytes, Ints32)</td><td class="l"><code>a[i]</code>, <code>a[i] = v</code></td></tr>
<tr><td class="l"><code>get(field(o, "x"))</code>, <code>field(o, "x") := v</code></td><td class="l">read or write a record’s field, a page’s own object’s among them (<code>Obj(T)</code>)</td><td class="l"><code>o["x"]</code>, <code>o["x"] = v</code>; a property’s setter runs</td></tr>
<tr><td class="l"><code>pure</code>, <code>bind</code> (<code>let x &lt;- m in e</code>), <code>each</code></td><td class="l">an answer; one action, then the next; a loop</td><td class="l">statements in order, a <code>for</code> loop</td></tr>
<tr><td class="l"><b><code>call(o, "m", args)</code></b> (new, on trial)</td><td class="l">call the method <code>m</code> of the host’s object <code>o</code></td><td class="l"><code>o["m"](a, b, …)</code></td></tr>
</tbody></table></div>
<p>The host’s object is handed in as <code>Obj(T)</code>, where <code>T</code> is a record of the fields Hazel reads or writes (for a canvas, <code>fillStyle</code>, <code>lineWidth</code> and the like); its methods are not in <code>T</code>, and a call’s arguments and answer are gradual, as an array’s element is. A field must already be on the object; a method must be there when the call runs.</p>

<h2 id="does">2. What it does</h2>
<p><b><code>call(o, "m", args)</code> is an action: building it does nothing; running it calls <code>o.m</code> with <code>args</code> spread as its arguments and answers what the method returns.</b></p>
<ul>
<li><b>The arguments</b>: a tuple written out is spread (<code>call(c, "arc", (x, y, r, 0., 7.))</code> calls <code>arc</code> with five); <code>()</code> is none; anything else is one argument. A tuple made elsewhere, not written out, is spread when the call runs.</li>
<li><b>The answer</b>: the method’s, as JavaScript gives it; <code>()</code> where it gives none.</li>
<li><b>An action like any other</b>: kept in a variable and run twice, it calls twice; bound, its calls happen in order with the reads and writes around them.</li>
<li><b>In the interpreter</b> there is no host to call, and a <code>call</code> stays as it is: the jit is where it runs (^ticket(919)’s test, in <code>Test_HazelLib</code>, runs compiled code against a page’s object).</li>
</ul>

<h2 id="compiled">3. Compiled: a dot on a canvas</h2>
<p><b>Four lines of Hazel become four lines of the canvas’s own calls, inside the function the jit makes for any Hazel function.</b> The setting of <code>fillStyle</code> is a field cell; the calls are <code>call</code>; the rest (the arguments taken apart, the fuel counted at a function’s start) is what the jit writes for every function.</p>
{code(CALL["dot"]["hazel"], "hazel", "Hazel:")}
{code(jsfmt(CALL["dot"]["js"]), "js", "The jit’s JavaScript (from Hazel.compileProgram; one line, broken here at its statements):")}
<p>Each call is <code>(c$4)["arc"](x$5, y$6, r$7, 0, 7)</code>: the browser’s own call, its numbers as they are. The field’s write tests the field is there with <code>in</code>, which runs no getter (section 7 says why that matters), then writes it. Each call’s answer is wrapped in <code>$R.unit(…)</code>, which turns a method’s <code>undefined</code> into Hazel’s <code>()</code>; where the answer is thrown away it need not be.</p>

<h2 id="birds">4. The birds, two ways</h2>
<p><b><code>BirdsCall.hz</code> is <code>Birds.hz</code> with each numbered write turned into the canvas’s own method or property, by a script (<code>world/draw/make_call.py</code>), so the two draw the same birds by construction.</b> Here is one helper, a filled ellipse, all three ways: the page’s JavaScript, Hazel writing the buffer, Hazel calling the canvas.</p>
{code(CALL["js_E"], "js", "The page’s JavaScript, inside birdBody:")}
{code(EX["Birds"]["el"]["hazel"], "hazel", "Birds.hz, writing the buffer (1 a fill colour, 6 beginPath, 29 an ellipse, 10 fill):")}
{code(jsfmt(EX["Birds"]["el"]["js"]), "js", "… compiled: three runtime calls to the writers, which store the numbers:")}
{code(CALL["replay29"], "js", "… and the page’s replay, later, case 29 of 59:")}
{code(EX["BirdsCall"]["el"]["hazel"], "hazel", "BirdsCall.hz, calling the canvas:")}
{code(jsfmt(EX["BirdsCall"]["el"]["js"]), "js", "… compiled: the canvas’s own calls:")}
<figure class="fig">{FIG1}
<figcaption>Figure 1. The two ways a Hazel action reaches the canvas: numbers written into the page’s array and replayed by the page, or the canvas’s methods called directly. An illustration, with made-up numbers.</figcaption></figure>
<p>The buffer needs a table of 59 numbered calls, kept the same in Hazel’s writers and the page’s replay; a buffer large enough, guessed by the page; and pairs or triples of 32-bit floats for a number that must cross exactly. <code>call</code> needs none of these. What it does need is the colour as text, which the buffer left to the page (section 8).</p>

<h2 id="update">5. An update through field cells</h2>
<p><b>The update around the rules is mostly records written in place, which field cells already do; <code>call</code> covers the rest (sounds, the clock, the dice).</b> A pebble falling to the floor, as the page’s <code>pebblesStep</code> does, here on the page’s own object:</p>
{code(PEB["hazel"], "hazel", "Hazel:")}
{code(jsfmt(PEB["js"]), "js", "The jit’s JavaScript:")}
<p>Run twice on <code>{{x: 3.5, y: 9.9, vy: 0.2, rest: false, front: true}}</code> with the floor at 10, it leaves <code>{E(json.dumps(PEB["after"]))}</code>: the same object, written in place, its <code>front</code>, which Hazel’s type does not name, left alone. <code>float_min</code> goes through the builtins’ table (<code>$R.b["float_min"]</code>), the cost section 8 comes back to.</p>

<h2 id="unlocks">6. What it unlocks</h2>
<p><b>Of the game’s own JavaScript still to port ({G["chars"] // 1000}k characters: the drawing left, the update, the world’s making, their helpers), {G["needs"].get("logic", 0) + G["needs"].get("property", 0):.1f}% needs only logic and field cells, and {G["needs"].get("method", 0)}% needs a method called; with <code>call</code>, {unl(G)}% needs nothing Hazel lacks. All of the drawing left and all of the update are in that.</b> What is left is callbacks into Hazel and results that come later ({G["needs"].get("callback", 0) + G["needs"].get("async", 0):.1f}%), mostly in the page around the game.</p>
<figure class="fig">{FIG2}
<figcaption>Figure 2. <code>world/app.js</code>’s top-level pieces, each counted once under the strongest thing it needs (^report(77), section 3, its method; here also by part). Green, Hazel today; orange, <code>call</code>; red, neither.</figcaption></figure>
<div class="wrap"><table class="nums"><thead><tr><th class="l">part of world/app.js</th><th>characters</th><th>cells only</th><th>a method call</th><th class="l">… of which, on</th><th>callbacks, later results</th></tr></thead><tbody>
{"".join(f'<tr><td class="l">{E(lbl)}</td><td>{d["chars"] // 1000}k</td><td>{d["needs"].get("logic", 0) + d["needs"].get("property", 0):.1f}%</td><td>{d["needs"].get("method", 0)}%</td><td class="l">{E(", ".join(f"{k} {v}%" for k, v in sorted(d["method_on"].items(), key=lambda kv: -kv[1]) if v >= 0.5))}</td><td>{d["needs"].get("callback", 0) + d["needs"].get("async", 0):.1f}%</td></tr>' for lbl, d in [("the game’s own code still to port", G), ("… the drawing left", D), ("… the update around the rules", UP), ("the page around the game", PG), ("all the JavaScript with no Hazel counterpart", NC)])}
</tbody></table></div>
<p class="note">“Unlocks” means needs nothing Hazel lacks, not ported: each piece is still to write in Hazel and to hold to the JavaScript, as the drawing’s parts were. The clock and the dice can be called (<code>performance.now</code>, <code>Math.random</code>) or handed in, as the rules take them now; handed in keeps a step repeatable.</p>

<h2 id="measured">7. Measured on the birds</h2>
<p><b>Every pixel the same; and, round by round on one runner, the birds by <code>call</code> take {min(per_round):.2f} to {max(per_round):.2f} times the buffer’s time ({min(RD["call"]):.2f} to {max(RD["call"]):.2f} ms against {min(RD["buffer"]):.2f} to {max(RD["buffer"]):.2f} for 100 birds). At first they took about {T["chrome_getter"]["ms"]["call"] / T["chrome_getter"]["ms"]["buffer"]:.1f} times: the jit tested that a field was there by reading it, and a canvas’s <code>fillStyle</code> getter writes the colour out as text.</b></p>
<ul>
<li><b>Pixels</b>: in Chrome, {E(CALL["pixels"]["chrome"])}; in Node, {E(CALL["pixels"]["node"])} (doubles, where the buffer agreed only as 32-bit floats).</li>
<li><b>Without a canvas</b>: in Node, against a canvas whose methods do nothing, 100 birds take {nop["call"]:.2f} ms by <code>call</code>, {nop["write"]:.2f} ms to write the buffer and {nop["replay"]:.2f} ms more to replay it, {nop["js"]:.2f} ms in JavaScript. So, the canvas aside, <code>call</code> costs what writing the buffer does and saves the replay.</li>
<li><b>A getter on every write</b>: a field’s write tested the field with <code>o["fillStyle"] !== undefined</code>, a read; on a plain object that is cheap, on a canvas it runs the getter, which writes the current colour out as text, about 5,000 times a frame for 100 birds. Testing with <code>"fillStyle" in o</code> runs no getter (trial/908-call c0a08efa93); the birds went from about {T["chrome_getter"]["ms"]["call"] / T["chrome_getter"]["ms"]["buffer"]:.1f} times the buffer to {med(per_round):.2f}.</li>
</ul>
<figure class="fig">{FIG3}
<figcaption>Figure 3. The birds three ways on one runner, five rounds of 100 frames each, the rounds in order. The runner was noisy (all JavaScript {min(RD["js"]):.2f} to {max(RD["js"]):.2f} ms), so the comparison that holds is within a round: <code>call</code> above the buffer in each.</figcaption></figure>

<h2 id="gap">8. The gap left: colour text</h2>
<p><b>The rest of the gap is Hazel building each colour’s text: {ct["per"]:,} colours, about a frame’s, take {ct["ms"]["rgb"]:.2f} ms in Hazel and {ct["js_template"]:.3f} in JavaScript, about {ct["ms"]["rgb"] / ct["js_template"]:.0f} times; the buffer sent numbers and left the text to the page, which keeps a table.</b> Taken apart, in Node, with the same loop around each:</p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">{ct["per"]:,} times</th><th>ms</th></tr></thead><tbody>
<tr><td class="l">the loop alone</td><td>{ct["ms"]["loop"]:.3f}</td></tr>
<tr><td class="l">the Int sums only (<code>k / 65536</code>, <code>k / 256 - (k / 65536) * 256</code>, …)</td><td>{ct["ms"]["arith"]:.3f}</td></tr>
<tr><td class="l">the text only (<code>"rgb(" ++ string_of_int(7) ++ …</code>)</td><td>{ct["ms"]["strings"]:.3f}</td></tr>
<tr><td class="l">the whole colour (<code>rgbS</code>)</td><td>{ct["ms"]["rgb"]:.3f}</td></tr>
<tr><td class="l">JavaScript’s template, for comparison; with the replay’s table</td><td>{ct["js_template"]:.3f}; {ct["js_table"]:.3f}</td></tr>
</tbody></table></div>
{code(CALL["rgb"]["hazel"], "hazel", "Hazel:")}
{code(jsfmt(CALL["rgb"]["js"]), "js", "The jit’s JavaScript:")}
<p>Two things in it cost: the builtins go through a table (<code>($R.b["string_of_int"])(…)</code>, <code>$R.b["int_of_float"]</code>), and each Int sum is a runtime call (<code>$R.idiv</code>, <code>$R.imul</code>, <code>$R.isub</code>) that checks for a result past 2<sup>53</sup>, since Hazel’s Int is 64 bits and turns into a BigInt there. Ways to close it, none made yet:</p>
<ol>
<li><b>The known builtins compiled as JavaScript’s own</b>: <code>string_of_int</code> as <code>String(n)</code>, <code>float_min</code> as <code>Math.min</code>, written inline, not looked up (^report(75)’s first next step, met again).</li>
<li><b>Int sums that cannot overflow written plainly</b>: here every operand is under 2<sup>24</sup>; a sum of two such is safe, and the jit could know it from the operands (a colour’s parts, an index).</li>
<li><b>The colours made once</b>: a bird’s colours depend only on its kind, so their text could be made once per kind, in Hazel, not at every write; a change to the module, not the language.</li>
</ol>

<h2 id="next">9. What it does not do yet</h2>
<ul>
<li><b>The interpreter</b> has no host: in the editor, a <code>call</code> stays as it is. A livelit that draws must run compiled, or the interpreter must be handed the host’s objects, as hazeljs hands it a page’s arrays.</li>
<li><b>Methods are untyped</b>: a call’s arguments and answer are gradual. A host’s object could be typed with its methods as well as its fields, a record of functions to actions; not on trial.</li>
<li><b>A view that is not data</b>: drawn by <code>call</code>, a frame is a run of effects, not a value a livelit could keep, show or diff, as the buffer is. For Html.App’s canvas (^report(77)) the buffer may still be the right shape for the view, and <code>call</code> the way to everything else; a question for the design, Cyrus’s.</li>
<li><b>Callbacks and results that come later</b>: an event handler or a timer calling Hazel, an IndexedDB read finishing; in the app, subscriptions and commands. <code>call</code> does not give them.</li>
<li><b>Making objects</b>: no <code>new</code>; a page can hand in its own makers (a canvas, a <code>Path2D</code>) as objects with methods.</li>
</ul>

<h2 id="method">10. How this was made</h2>
<ul>
<li><b>Hazel</b>: hazelgrove/hazel <code>trial/908-call</code>, off <code>hazeljs</code> (09051be2fa): 879f564575 adds <code>call</code> (<code>BuiltinsAct.re</code>; <code>HazelJit.re</code>, its runtime and its action mode; a test in <code>Test_HazelLib.re</code>); c0a08efa93 tests a field with <code>in</code>. Its library at build.hazel.org/trial/908-call/hazel-lib.js. The library’s build stamp (<code>Hazel.build</code>) is not to be trusted there: under dune’s cache it kept the first commit’s; the runs below say which library they had by its behaviour (a field write that runs a getter, or not).</li>
<li><b>The game</b>: hazeljs-examples <code>trial/908-ports</code>: <code>world/draw/BirdsCall.hz</code>, made from <code>Birds.hz</code> by <code>world/draw/make_call.py</code>; the page’s <code>?birds=call</code> on <code>?libat=trial/908-call</code>; <code>node/birds-call-check.mjs</code> (call by call, Node) and <code>node/birds-call-frames.mjs</code> (pixels and times, Chrome on a GitHub runner). Runs {E(T["chrome_getter"]["run"])} (before c0a08efa93) and {E(T["chrome_in"]["run"])} (after).</li>
<li><b>The examples</b>: Hazel’s source as written; the JavaScript from <code>Hazel.compileProgram</code> on that library, one line broken at its statements here and nothing else changed (<code>data/examples.json</code>, <code>data/pebble.json</code>, <code>data/call.json</code>).</li>
<li><b>The counts</b>: ^report(77)’s <code>077/survey.py</code> patterns, over <code>world/app.js</code> at Gnome world 0.0.208, by part (<code>data/unlock.json</code>).</li>
<li><b>Found on the way</b>: the checks’ <code>cdp.mjs</code> opened a page with only what came before the first <code>&amp;</code> in its address, so <code>?test=1&amp;libat=…</code> loaded the default library; and Cloudflare served the old library for its five minutes after a deploy, ignoring a query string. Both caught by a check saying what it loaded.</li>
</ul>
</main></body>'''

EXTRA = """
  table.nums td.l, table.nums th.l { text-align: left; }
  pre.code { white-space: pre-wrap; word-break: break-word; }
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(DESC)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body)

def thumb(mode):
    dark = mode == "dark"
    bg, ink, mut, hz, cv = ("#16181d", "#e8e6e3", "#a2a9b3", "#1f4d36", "#3a2f1f") if dark else ("#ffffff", "#1f2328", "#5b6470", "#d8f0e2", "#fbeedd")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200"><rect width="320" height="200" fill="{bg}"/>'
            f'<text x="16" y="28" font-family="system-ui,sans-serif" font-weight="700" font-size="16" fill="{ink}">Hazel’s call</text>'
            f'<text x="16" y="46" font-family="system-ui,sans-serif" font-size="10" fill="{mut}">a host’s method as an action</text>'
            f'<rect x="16" y="66" width="120" height="96" rx="8" fill="{hz}"/><text x="26" y="90" font-family="ui-monospace,monospace" font-size="9" fill="{ink}">call(c, "arc",</text>'
            f'<text x="26" y="104" font-family="ui-monospace,monospace" font-size="9" fill="{ink}">  (x, y, r, 0., 7.))</text>'
            f'<line x1="140" y1="114" x2="184" y2="114" stroke="{mut}" stroke-width="2"/><path d="M184 109 L194 114 L184 119 z" fill="{mut}"/>'
            f'<rect x="198" y="66" width="106" height="96" rx="8" fill="{cv}"/><circle cx="251" cy="114" r="26" fill="#facc15"/>'
            f'<text x="16" y="186" font-family="system-ui,sans-serif" font-size="10" fill="{mut}">compiled: c["arc"](x, y, r, 0, 7)</text></svg>\n')
for name, mode in [("thumb-light.svg", "light"), ("thumb-dark.svg", "dark"), ("thumb.svg", "light")]: open(os.path.join(HERE, "img", name), "w").write(thumb(mode))
json.dump({"title": TITLE, "blurb": DESC, "builds": {"hazel": "hazelgrove/hazel trial/908-call c0a08efa93 (879f564575 before)", "game": "hazeljs-examples trial/908-ports, Gnome world 0.0.208"},
           "runs": {"before": T["chrome_getter"]["run"], "after": T["chrome_in"]["run"]},
           "files": ["data/call.json", "data/examples.json", "data/pebble.json", "data/unlock.json", "gen078.py"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 078/index.html;", updated)
