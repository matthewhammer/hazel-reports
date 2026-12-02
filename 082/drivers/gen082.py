#!/usr/bin/env python3
"""^report(82), WIP: five Hazel features for the 100% campaign, a design. Matthew, 2026-12-02: "Work on those features --- make a
WIP report with a design and move forward while I read that". Writes 082/index.html and img/thumb.svg."""
import html, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
code = lambda src, lang: f'<pre class="code" data-lang="{lang}">{E(src.strip())}</pre>'
# what each feature unblocks, in characters of Gnome world's JavaScript (hazel-share at 0.0.336)
UNBLOCK = [("try_act", "catch a host's exception", [("newCanvas", 1955), ("purgePictures", 1452)]),
           ("construct + host", "new objects of the host's kinds", [("lineCtx + lineScene", 3168), ("build()'s fresh lists", 2400), ("make hand-overs' arrays", 1800)]),
           ("numbers <-> strings", "String(x), Number(s), toFixed", [("hexRGB, groundCol", 450), ("cache keys, HUD numbers", 900)]),
           ("defined", "a field missing or null", [("gnome/jelly/carpet steps", 3000), ("squirrels, Clover", 2600)]),
           ("obj_with", "copy with fields changed", [("the steps' copies, respawn", 1200)])]
def fig():
    y, rows, scale = 30, [], 760 / 5000
    for i, (name, what, items) in enumerate(UNBLOCK):
        x = 200
        rows.append(f'<text x="8" y="{y + 15}" class="small" font-weight="700">{E(name)}</text><text x="8" y="{y + 30}" class="small">{E(what)}</text>')
        for j, (lab, n) in enumerate(items):
            w = n * scale; col = ["var(--accent)", "color-mix(in srgb, var(--accent) 60%, var(--paper))", "color-mix(in srgb, var(--accent) 35%, var(--paper))"][j % 3]
            rows.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="34" fill="{col}" stroke="var(--paper)"/>')
            if w > 70: rows.append(f'<text x="{x + 4:.1f}" y="{y + 15}" class="small">{E(lab)}</text><text x="{x + 4:.1f}" y="{y + 29}" class="small">{n / 1000:.1f}k</text>')
            x += w
        y += 52
    ticks = "".join(f'<line x1="{200 + k * 1000 * scale:.1f}" y1="22" x2="{200 + k * 1000 * scale:.1f}" y2="{y}" stroke="var(--line)"/><text x="{200 + k * 1000 * scale:.1f}" y="16" text-anchor="middle" class="small">{k}k</text>' for k in range(0, 6))
    return f'<svg class="fig" viewBox="0 0 980 {y + 10}" role="img" aria-label="What each feature unblocks, in characters of Gnome world&#39;s JavaScript">{ticks}{"".join(rows)}</svg>'
TRY = """# a host call that may throw (the browser refusing a canvas): the fallback answers instead
let made <- try_act(call(d, "makeCanvas", (w, h)), blank) in ...
// hazel-jit: an action is a thunk; hazel-jit's own invalid operations (IndexOutOfBounds...) still propagate
try_act: ([m, d]) => () => { try { return m(); } catch (e) { if (e && e.$invalid) throw e; return d; } }"""
NEW = """# new objects of the host's own kinds: an array, a map, the booklet's Proxy over a canvas
let arr <- construct(host("Array"), ()) in let m <- construct(host("Map"), ()) in
let line <- construct(host("Proxy"), (ctx, obj((get = callback(fun (t, k) -> ...), set = callback(fun (t, k, v) -> ...))))) in ...
// hazel-jit
host: name => () => globalThis[name],
construct: ([c, a]) => () => Reflect.construct(c, Array.isArray(a) ? a : a === undefined || (Array.isArray(a) && !a.length) ? [] : [a])"""
NUM = """let key = "tree:" ++ js_string(t.h) ++ ":" ++ js_string(t.seed) in      # String(x), as the page writes the number
let r = js_number("0x" ++ string_sub(col, 1, 2)) in                     # Number(s): hex with 0x
let s = to_fixed(x, 2) in                                                # x.toFixed(2)
// hazel-jit: each JavaScript's own function, as string_of_int already is (native_builtin)
"js_string" => "String", "js_number" => "Number", to_fixed: ([x, d]) => x.toFixed(d)"""
OPT = """# a field the page's object may lack (Clover's hop, the gnome's climbPack): tested, and read with a default
let has <- defined(m, "hop") in
let pack <- field_or(g, "climbPack", false) in ...
// hazel-jit
defined: ([o, k]) => () => o != null && o[k] !== undefined && o[k] !== null,
field_or: ([o, k, d]) => () => { const v = o == null ? undefined : o[k]; return v === undefined || v === null ? d : v; }"""
SPREAD = """# a new object with the old one's fields and the record's over them: {...g, x: .., vx: 0}
let g2 <- obj_with(g, (x = sx, vx = 0., vy = 0.)) in ...
// hazel-jit
obj_with: ([o, r]) => () => Object.assign({}, o, r)"""
OUT = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hazel features for the 100% campaign</title><style>{CSS}</style></head><body><main>
<p class="kicker">^report(82) · WIP · updated {updated}</p>
<h1>Five Hazel features for the 100% campaign: a design</h1>
<p class="lede"><b>The JavaScript left in Gnome world mostly waits on five small things Hazel cannot say yet: catching a host's exception, constructing a host's objects, numbers and strings as JavaScript writes them, a field that may be missing, and copying an object with fields changed. Each is one builtin, a line or two of jit code, beside <code>call</code> and <code>callback</code> on trial/908-call.</b></p>
<nav class="outline"><h2>Outline</h2><ol>
<li><a href="#why">Why these five</a>: what each unblocks, by size.</li>
<li><a href="#try">try_act</a>: a host's exception caught in an action.</li>
<li><a href="#new">construct and host</a>: new arrays, maps and the booklet's Proxy.</li>
<li><a href="#num">Numbers and strings</a>: String, Number and toFixed as JavaScript's own.</li>
<li><a href="#opt">defined and field_or</a>: a field the page's object may lack.</li>
<li><a href="#spread">obj_with</a>: a copy with fields changed.</li>
<li><a href="#plan">The plan</a>: the branch, the checks, and what moves first.</li>
</ol></nav>
<h2 id="why">1. Why these five</h2>
<p><b>Everything else in Gnome world's drawing, update and making that could move to Hazel has moved: drawing is 99% Hazel, the update 81%, the making 88% (the 🌰 bar at 0.0.336).</b> What is left needs one of these features, or is glue that goes when the JavaScript twins go. Figure 1 sizes what each unblocks.</p>
<figure>{fig()}<figcaption>Figure 1. What each feature unblocks, in characters of world/app.js at 0.0.336 (node/hazel-share.mjs; the build() and steps' shares estimated from the functions' sizes).</figcaption></figure>
<h2 id="try">2. try_act: a host's exception caught in an action</h2>
<p><b>The page makes a canvas and, when the browser refuses one (out of memory), purges its pictures and tries again; Hazel cannot catch, so newCanvas and purgePictures stay JavaScript.</b> <code>try_act(act, fallback) : Act(a)</code> runs the action and answers the fallback if a host call in it throws. hazel-jit's own invalid operations (an index out of bounds, a missing method) still propagate: they are bugs, not the host's refusals.</p>
{code(TRY, "hazel")}
<h2 id="new">3. construct and host: new objects of the host's kinds</h2>
<p><b>Hazel makes records (<code>obj</code>) but not the host's own kinds: an array to fill, a Map, a Proxy.</b> <code>host(name)</code> is a global of the host; <code>construct(c, args)</code> is JavaScript's <code>new</code>. With <code>callback</code>, a Proxy's traps are Hazel functions: the booklet's line canvas (lineCtx, a Proxy rewriting fills and strokes as outlines) becomes Hazel's. build()'s fresh lists and Map, and the making's hand-overs' answers, follow.</p>
{code(NEW, "hazel")}
<h2 id="num">4. Numbers and strings as JavaScript writes and reads them</h2>
<p><b>Hazel prints a float with six decimals (#2929) and has no hex reading; the page's cache keys, colours and HUD numbers are JavaScript's String, Number and toFixed.</b> These become builtins that are exactly JavaScript's functions, as <code>string_of_int</code> already is under hazel-jit (native_builtin).</p>
{code(NUM, "hazel")}
<h2 id="opt">5. defined and field_or: a field that may be missing or null</h2>
<p><b>Compiled Hazel reads and writes only fields an object has; the page's objects grow fields as the game goes (Clover's hop, the gnome's climbPack, a squirrel's angle).</b> <code>defined(o, name)</code> tests one; <code>field_or(o, name, default)</code> reads it with a default. The drivers round the rules' steps (gnomeStep, jellyStep, carpetStep, the squirrels', Clover's hop) can then move.</p>
{code(OPT, "hazel")}
<h2 id="spread">6. obj_with: a copy with fields changed</h2>
<p><b>The steps' answers are copied back as new objects: <code>S.g = {{...g, climbPack: true}}</code>, the respawn's <code>{{...S.g, x, y, vx: 0}}</code>.</b> <code>obj_with(o, record)</code> is that copy: o's fields, the record's over them, a new object.</p>
{code(SPREAD, "hazel")}
<h2 id="plan">7. The plan</h2>
<p><b>Each builtin lands on trial/908-call (BuiltinsAct.re: its type and the interpreter's meaning; HazelJit.re: its jit code), is pushed, built and served at build.hazel.org, and then used by a port in Gnome world held to its JavaScript by a node check, as every port so far.</b> The order: try_act and construct first (the canvas host: drawing to 100%), then defined and obj_with (the update's drivers), then numbers and strings. Tickets 924 to 931 on the dashboard track them.</p>
<h2 id="status">8. Status: built and tried</h2>
<p><b>All nine builtins are on trial/908-call (BuiltinsAct.re and HazelJit.re), built and served at build.hazel.org/trial/908-call/hazel-lib.js, and each answered as designed in a first trial in Node.</b> try_act caught the page's thrown error and answered its fallback (7), and let a good answer through (2); host and construct made a real Map (set and got back 3) and an Array; defined told a field present, missing and null apart (true, false, false); field_or read 4 and the default 9; obj_with made a new object with the fields over the old ones; js_string, js_number and to_fixed gave JavaScript's own "12.5", "40", 31 (from "0x1f") and "3.14".</p>
<p><b>One thing found in call, not in the new builtins: a host's array handed to call as its one argument is spread as the arguments</b> (call's convention for a tuple), so <code>call(d, "keep", arr)</code> hands keep the array's first item. Passing it inside a record, or a call that takes it as a field, avoids it; a one-value tuple would be the language's fix.</p>
<p><b>Next:</b> the page loads build.hazel.org/hazeljs (the hazeljs branch, #2857); the builtins reach Gnome world once trial/908-call is merged there. Then the canvas host (newCanvas, purgePictures, lineCtx) moves first, each held to its JavaScript by a node check.</p>
</main></body></html>"""
open(os.path.join(ROOT, "082", "index.html"), "w").write(OUT)
open(os.path.join(ROOT, "082", "img", "thumb.svg"), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 300">{fig()[fig().index(">") + 1:-6]}</svg>')
print("wrote 082/index.html")
