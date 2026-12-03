#!/usr/bin/env python3
"""^report(83), WIP: porting JavaScript to Hazel for hazel-jit, a developer's guide. Matthew, 2026-12-03 (^ticket(948)), after Alexander
Bandukwala asked on Slack for an overview of the changes to Hazel's surface language: "mint and enqueue a 'hazel dev guide to porting JS
to Hazel for use with Hazel JIT'" ... "as a WIP report, we publish and share asap". Writes 083/index.html and img/thumb.svg."""
import html, json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
code = lambda src, lang: f'<pre class="code" data-lang="{lang}">{E(src.strip())}</pre>'
# (counted 2026-12-03 in hazeljs-examples world/*/*.hz at 0.0.386: 138 modules, 1,688,181 characters; and world/hazel-share.json)
USES = [("let x <- … in", 11250), ("Act(…)", 2438), ("Obj(…)", 2207), (":= (a field, a slot)", 1890), ("call(o, m, args)", 1727), ("Ints32", 1155), ("field(o, k)", 939),
        ("Floats32", 946), ("get(field(o, k))", 446), ("host(name)", 422), ("Bytes", 399), ("each(from, to, f)", 255), ("field_or(o, k, d)", 178), ("obj((…))", 113),
        ("construct(c, args)", 68), ("js_string(x)", 61), ("defined(o, k)", 39), ("callback(f)", 20), ("to_fixed(x, n)", 14), ("string_sub", 8), ("js_number(s)", 4), ("try_act(a, d)", 2), ("obj_with(o, r)", 2)]
SHARE = {"version": "0.0.386", "hazel": 1277000, "js_base": 334000, "glue": 160000, "js_replaced": 534000, "running_share": 0.793, "original_js": 708000, "ported_share": 0.754, "ratio": 2.39}
def rig():
    box = lambda x, y, w, h, t1, t2, cls="": f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="var(--paper)" stroke="{"var(--accent)" if cls else "var(--ink)"}" stroke-width="{2 if cls else 1.2}"/><text x="{x + w / 2}" y="{y + 22}" text-anchor="middle" font-weight="700">{E(t1)}</text><text x="{x + w / 2}" y="{y + 42}" text-anchor="middle" class="small">{E(t2)}</text>'
    arrow = lambda x1, y1, x2, y2, t="": f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="var(--ink)" stroke-width="1.4" marker-end="url(#ah)"/>' + (f'<text x="{(x1 + x2) / 2}" y="{(y1 + y2) / 2 - 6}" text-anchor="middle" class="small">{E(t)}</text>' if t else "")
    parts = [box(20, 40, 210, 56, "statusWordsJS", "the JavaScript that works"), box(380, 40, 230, 56, "statusWords", "its pre-image, in Hazel", "a"),
             box(740, 40, 220, 56, "compiled JavaScript", "what hazel-jit writes"), box(380, 170, 230, 56, "drawStatus", "the page's dispatcher"),
             box(20, 170, 210, 56, "the twin", "kept, and the fallback"), box(740, 170, 220, 56, "node/hudtext-check", "both ways, 3,000 states"),
             arrow(230, 68, 376, 68, "port by hand"), arrow(610, 68, 736, 68, "hazel-jit"), arrow(495, 166, 495, 100, "the part on"),
             arrow(380, 198, 234, 198, "the part off"), arrow(740, 198, 614, 198, "same answers?")]
    return ('<svg class="fig" viewBox="0 0 980 250" role="img" aria-label="The rig: the JavaScript, its pre-image in Hazel, what hazel-jit compiles, the dispatcher choosing, the twin, and the check">'
            '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--ink)"/></marker></defs>' + "".join(parts) + "</svg>")
def uses():
    y, rows, mx = 10, [], max(n for _, n in USES)
    for name, n in USES:
        w = max(2, 560 * n / mx)
        rows.append(f'<text x="200" y="{y + 13}" text-anchor="end" class="small" font-family="ui-monospace, monospace">{E(name)}</text><rect x="210" y="{y + 2}" width="{w:.1f}" height="14" fill="var(--accent)"/><text x="{216 + w:.1f}" y="{y + 13}" class="small">{n:,}</text>')
        y += 20
    return f'<svg class="fig" viewBox="0 0 900 {y + 10}" role="img" aria-label="How often each extension appears in Gnome world&#39;s 138 Hazel modules">{"".join(rows)}</svg>'
ACT = """# an action: Act(T). `let x <- a in b` runs a, names its answer x, and goes on; `pure(v)` answers v
let setNum : (Obj(FmOpq), String, Float) -> Act(()) = fun (o, k, v) ->
  let r <- host("Reflect") in let _ <- call(r, "set", (o, k, v)) in pure(());
let fresh : () -> Act(Obj(FmOpq)) = fun () -> let ob <- host("Object") in construct(ob, ())"""
OBJ = """# a host object, typed by the fields Hazel reads, or opaque when only calls go through it
type ItemCtx = Obj((fillStyle = String, font = String, textAlign = String, globalAlpha = Float)) in
type FmOpq = (opq = Bool) in                       # Obj(FmOpq): an object Hazel only hands back and calls

let dot : (ItemCtx, Float, Float, Float) -> Act(()) = fun (c, x, y, r) ->
  let _ <- call(c, "beginPath", ()) in              # () for no arguments
  let _ <- call(c, "arc", (x, y, r, 0., 7.)) in     # a tuple for several
  call(c, "fill", ());
let fs : (ItemCtx, String) -> Act(()) = fun (c, col) -> field(c, "fillStyle") := col;   # a typed field set
let tw : (Obj(FmOpq), String) -> Act(Float) = fun (c, t) ->
  let m <- call(c, "measureText", t) in field_or(m, "width", 0.)                       # one argument: the value itself
# a field the page may not have set: ask first (undefined would reach Hazel as (), which Boolean reads as true)
let has : (Obj(FmOpq), String) -> Act(Bool) = fun (o, k) ->
  let dn <- defined(o, k) in if dn then (let v <- objOf(o, k) in truthy(v)) else pure(false)"""
NEW = """let arr <- (let a <- host("Array") in construct(a, ())) in          # new Array()
let _ <- call(arr, "push", (line1, line2, line3)) in                 # arr.push(l1, l2, l3)
let p = obj((fire = true, x = x, y = y, life0 = 28., col = "#fde047")) in   # { fire: true, x, y, life0: 28, col: "#fde047" }
let o <- obj_with(here, (level = from, away = a0)) in                # { ...here, level: from, away: a0 }
let ok <- try_act((let g <- call(cv, "getContext", "2d") in truthy(g)), false) in   # try { ... } catch { false }"""
CB = """# page/Input.hz: the game's keys, routed in Hazel, installed on the window
let install = fun (win, keys, game, page) ->
  let _ <- call(win, "addEventListener", ("keydown", callback(fun e -> down(keys, game, page, e)))) in
  let _ <- call(win, "addEventListener", ("keyup", callback(fun e -> up(keys, game, page, e)))) in
  call(win, "addEventListener", ("blur", callback(fun _ -> routeAll(keys, game, page, [LetGoAll]))));
# draw/Line.hz: a canvas's method replaced by Hazel's, on an object the page draws with
let _ <- call(r, "set", (g, "addColorStop", callback(stopW(st, g)))) in ..."""
DATA = """# numbers as JavaScript's own: plain operators and integer literals under `use Float in`
let k = (use Float in float_max(1, float_min(2.2, w / 900))) in
let mm = (use Float in mi - 60 * floor(mi / 60)) in              # a minute's seconds, without %
# typed arrays: a slot read is an action, a slot set is :=
let w1 : (Floats32, Ints32, Float) -> Act(()) = fun (buf, at, a) -> let n <- at[0] in let _ <- (buf[n] := a) in at[0] := n + 1;
# a loop: each(from, to, fun i -> action), i an Int
let _ <- each(0, int_of_float(n), fun j -> (let it <- call(its, "at", float_of_int(j)) in ...)) in
# strings: ++, and JavaScript's String, toFixed and Number
"🕳️ " ++ js_string(depth) ++ " m down"        to_fixed(fps, 0) ++ " fps"        js_number("0x" ++ string_sub(col, 1, 2))"""
VALUES = """# data/preamble.hz: a JavaScript value, in Hazel
type Js = + Str(String) + Num(Float) + Flag(Bool) + Nil + List([Js]) + Rec([(String, Js)]) in
# data/Tables.hz (written by node/data-tables.mjs): a table as it is in world/app.js
let tCarpet = Rec([("fast", Num(233.)), ("up", Num(150.))]);
let tRides = Rec([("clover", List([Str("🐇"), Str("Clover"), Str("◀")])), ("carpet", List([Str("🧞"), Str("the magic carpet"), Str("▶")])), ...]);
# a value made on the host: a list's elements set by index (a push would spread a list element), an object's fields in order
let toJs : Js -> Act(Obj(DtOpq)) = fun v ->
  let pushAll : (Obj(DtOpq), [Js], Float) -> Act(()) = fun (a, xs, i) -> case xs | [] => pure(()) | x :: more =>
    (let w <- toJs(x) in let r <- host("Reflect") in let _ <- call(r, "set", (a, i, w)) in pushAll(a, more, (use Float in i + 1))) end in
  case v
  | Str(s) => (let g <- host("String") in call(g, "call", ((), s)))
  | List(xs) => (let ac <- host("Array") in let a <- construct(ac, ()) in let _ <- pushAll(a, xs, 0.) in pure(a))
  ...
  end"""
PROG = """// a program: a preamble of types, modules of definitions, and a tail naming what the page gets
const J = Hazel.jitProgram({ preamble: preambleFor(pre, mod), modules: [{ name: "HudText", text: mod }],
  tail: "(cellWords = HudText.cellWords, hudWords = HudText.hudWords, statusWords = HudText.statusWords)" });
// J.ok, J.compiled, J.value.statusWords(...) — the page builds it with jitPart, the same spec read from world/parts-aot.json when the parts job has compiled it

// the page: a holder, a table, a dispatcher, the twin
const SWO = { cls: "", text: "", ms: "", fly: "" };                       // the answer's record (none comes back as a value)
function drawStatus() { const st = $("status"), o = hudHz() && HDH.fn.statusWords ? (HDH.fn.statusWords(hudTextOf(), SWO), SWO) : statusWordsJS(SWO);
  st.className = o.cls; st.textContent = o.text; }
function statusWordsJS(o) { const b = S.built; /* the JavaScript as it was */ }"""
JIT1 = """# Hazel: a string n times (rep), a number's text or "?" (orQ)
let rep : (String, Float) -> String = fun (s, n) -> if (use Float in n >= 1) then s ++ rep(s, (use Float in n - 1)) else "";
let orQ : Float -> String = fun x -> if nz(x) then js_string(x) else "?";"""
JIT2 = """// hazel-jit (draw/HudText.hz in world/parts-aot.json, trimmed): each function a $R.fn, its arguments taken apart, a fuel check, then the JavaScript
rep = $R.fn(function w(a) { /* the pattern (s, n) */ return w.$d(a[0], a[1]); }, 20, [rep], (s, n) => {
  if (--$R.fuel < 0 || (($R.fuel & 16383) === 0 && performance.now() > $R.deadline)) $R.out();
  if ((n >= 1)) { return (s + rep.$d(s, (n - 1))); } else { return ""; } });
orQ = $R.fn((x) => { /* fuel */ return ((nz)(x) ? ($R.b["js_string"])(x) : "?"); }, 21, [nz]);
fresh = $R.fn(() => { /* fuel */ return () => { const ob = $R.run(($R.b["host"])("Object")); return $R.run($R.c2($R.b["construct"], ob, [])); }; }, 18, null);   // an action: a thunk"""
TRAPS = [("A field the page has not set reads as true.", "undefined crosses into Hazel as (), a JavaScript [], and Boolean([]) is true; Number(()) is 0, not NaN. Ask defined(o, k) first, read with field_or, and have a table's functions answer null, never undefined. HudPerf.hz's first has() would have opened the 🌰 bubble unasked; its check caught it (0.0.383)."),
         ("A null handed back to the page arrives as [].", "An exported function that answers JSON.parse(\"null\") gives the page an empty list; a null set into a field with Reflect.set stays null. Answer \"none\" through the table's out field (PFT.out, HWO), not a return."),
         ("A method that answers with a big object can make the whole action do nothing.", "Map.set returns the map, TypedArray.fill the array, Set.add the set, Object.assign its target: the answer's crossing failed silently (12-02). Call methods that answer undefined or a plain value; set fields one by one."),
         ("An array as the one argument of call or construct is spread.", "construct(host(\"Set\"), a) is new Set(a[0], a[1], …), a set of a string's characters; call(t, \"push\", x) with x a list pushes x's elements, so a list of lists comes out flat (data/Tables.hz's first version). Set an element by its index with Reflect, or pass a tuple."),
         ("A capitalized name is a constructor.", "let A <- host(\"Array\") fails with \"Constructor is not defined\"."),
         ("Top-level definitions cannot call each other in a circle.", "A definition sees only those above it. A local `let f : T = fun … -> … f(…) … in` may call itself, and the one around it."),
         ("A float literal past six digits breaks the module.", "Hazel prints 3.141592653589793 back as 3.141593, so the fast parser refuses the module; hand such a constant in from the page, or write an integer literal under use Float."),
         ("A comment inside a definition breaks parsing; a parse error can hang the build, or say nothing useful.", "Comments (# … #) go between definitions. A module the fast parser refuses falls to the slow one, which can run for minutes (build with a time limit) or fail with (Invalid_argument \"List.nth_exn 0 called on list of length 0\"), which meant a missing parenthesis in data/Tables.hz: count them first."),
         ("The browser's stack bounds a program.", "About 984 KB in Chrome. Keep a module under about 45 top-level definitions and a definition under about 15 nested lets; measure with node --stack-size=984 on the page's own program (preambleFor trims its preamble); split into programs (the HUD has five)."),
         ("Strings have no escapes.", "\"a\\\"b\" isn't a valid token: HTML with double-quoted attributes takes its quote from the host, String.fromCharCode(34) (draw/HudAgenda.hz, 0.0.388); a CSS selector can drop its quotes ([data-a=pause])."),
         ("No regular expressions.", "String work is ++, string_sub, string_length, string_split, js_string, to_fixed; a regex stays a one-line page helper in the table.")]
CHECKS = [("node/hudtext-check.mjs", "the cell's words, the status line's, the line under the game", "3,000 gnomes; 4,000 states; 3,000 states", "every line the same"),
          ("node/hudshare-check.mjs", "the 🌰 bubble", "400 made-up counts", "478,592 canvas calls the same"),
          ("node/hudperf-check.mjs", "the 📊 box and the share counted", "2,000 frames", "every call, and 743 shares, the same"),
          ("node/hudmain-check.mjs", "the HUD each frame and its small pieces", "3,000 frames", "47,392 calls and changes the same"),
          ("node/menus-check.mjs", "the ⚙️ menu", "3,000 steps, with a menu and without", "every change the same"),
          ("node/misc-check.mjs", "the world's chance, in Floats", "50,000 tiles and numbers", "every answer the same to the bit")]
uses_svg, rig_svg = uses(), rig()
OUT = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Porting JavaScript to Hazel for hazel-jit</title><style>{CSS}
table.cheat td:first-child {{ font-family: ui-monospace, monospace; white-space: nowrap; }}</style></head><body><main>
<p class="kicker">^report(83) · WIP · updated {updated}</p>
<h1>Porting JavaScript to Hazel for hazel-jit: a developer's guide</h1>
<p class="lede"><b>Gnome world's Hazel was written by a trick: start from JavaScript that works, write the Hazel that hazel-jit compiles back into nearly that JavaScript (its pre-image), keep the JavaScript as the twin, and check the two give the same answers on thousands of made-up states.</b> This guide is the trick's vocabulary: the few extensions to Hazel's surface language it uses (host objects and calls, actions, callbacks, numbers and loops as JavaScript's own), how each is written, what hazel-jit makes of it, and where it bites. Asked for by Alexander Bandukwala (Slack, 2026-12-03); ^ticket(948). It builds on ^report(82), which designed five of these builtins.</p>
<nav class="outline"><h2 id="outline">Outline</h2><ol>
<li><a href="#trick">The trick</a>: a pre-image of the JavaScript, a twin and a check, and what it has done to Gnome world.</li>
<li><a href="#act">Actions</a>: everything that touches the page is an action, written with <code>let x &lt;- … in</code>.</li>
<li><a href="#objects">Host objects and calls</a>: <code>Obj</code>, <code>host</code>, <code>call</code>, <code>construct</code>, fields, <code>obj</code>.</li>
<li><a href="#callbacks">Callbacks, and installing them</a>: a Hazel function the page calls.</li>
<li><a href="#data">Numbers, strings, loops and arrays</a>: JavaScript's own arithmetic, typed arrays, <code>each</code>.</li>
<li><a href="#values">Data as Hazel values</a>: the game's constant tables as one part.</li>
<li><a href="#program">A program and the page</a>: the tail, the holder, the dispatcher, the table and the twin.</li>
<li><a href="#jit">What hazel-jit makes of it</a>: Hazel beside the JavaScript it compiles to.</li>
<li><a href="#traps">Traps</a>: eleven that have cost a release or a morning.</li>
<li><a href="#checks">The checks</a>: the twin run beside the Hazel on made-up states.</li>
<li><a href="#next">What next</a>, and <a href="#method">how this was put together</a>.</li>
</ol></nav>

<h2 id="trick">1. The trick</h2>
<p><b>A port is a pre-image: Hazel written so that hazel-jit compiles it back into the JavaScript pattern it came from, run in the JavaScript's place by a switch, and checked against it.</b> The JIT is part of the rig: it is what makes the Hazel run at the JavaScript's speed. The checks prove the two behave the same; they do not prove the code has the same shape. Figure 1 is one port of today's, the status line under the game.</p>
<figure>{rig_svg}<figcaption>Figure 1. The rig, for one function (Gnome world 0.0.381): the page's statusWordsJS, ported by hand to HudText.hz's statusWords, compiled by hazel-jit; the page's drawStatus calls the Hazel when the HUD's part is on and the twin when it is off; node/hudtext-check.mjs runs both on 3,000 made-up states.</figcaption></figure>
<p><b>What it has done: 79.3% of the code Gnome world runs with every Hazel part on is Hazel</b> (0.0.386: 1.277M characters of Hazel; 334k of JavaScript, 160k of it the glue that calls Hazel). Counted by characters this flatters Hazel, whose ports run about 2.4 times the length of the JavaScript they replace (1.277M for 534k). A count that does not depend on Hazel's length: <b>about 75% of the original JavaScript (534k of some 708k, the glue left out) now has a running Hazel twin checked equal to it.</b> The JavaScript twins are still shipped, for the checks and as the fallback. Much of the Hazel is the JavaScript transliterated into actions over opaque host objects, so it says no more than the JavaScript did; some parts are Hazel-typed through and through (the rules, the input's sum type, the drawing's records).</p>

<h2 id="act">2. Actions</h2>
<p><b>Anything that touches the host (reads a field, calls a method, sets a slot) is an action, of type <code>Act(T)</code>; <code>let x &lt;- a in b</code> runs <code>a</code> and goes on with its answer, and <code>pure(v)</code> answers <code>v</code> without doing anything.</b> Gnome world's modules use the bind 11,250 times. Pure Hazel (arithmetic, strings, lists, cases) stays outside <code>Act</code> and is just called. hazel-jit compiles an action to a JavaScript thunk the runtime runs (<a href="#jit">section 7</a>); a sequence of binds becomes a sequence of statements.</p>
{code(ACT, "hazel")}
<p>The bind is read by the library's fast parser; a module only the slow parser reads cannot use it (<a href="#traps">traps</a>).</p>

<h2 id="objects">3. Host objects and calls</h2>
<p><b>A host object is <code>Obj(T)</code>, where <code>T</code> is a record of the fields Hazel reads by name, or an opaque marker when Hazel only calls it and hands it back; <code>host("Math")</code> is a global, <code>call(o, "m", args)</code> a method call and <code>construct(c, args)</code> JavaScript's <code>new</code>.</b> A call's arguments are one value, a tuple for several, or <code>()</code> for none. Fields: <code>get(field(o, "k"))</code> and <code>field(o, "k") := v</code> for a typed field; <code>field_or(o, "k", d)</code> for one that may be missing or null; <code>defined(o, "k")</code> to ask; a key known only at run time through <code>host("Reflect")</code>'s get and set.</p>
{code(OBJ, "hazel")}
<p><b>New objects:</b> <code>obj((…))</code> makes a plain object from a record, <code>obj_with(o, (…))</code> a copy with fields changed, <code>construct</code> any of the host's kinds; <code>try_act(a, d)</code> answers <code>d</code> if a host call in <code>a</code> throws (^report(82) designed these).</p>
{code(NEW, "hazel")}

<h2 id="callbacks">4. Callbacks, and installing them</h2>
<p><b><code>callback(f)</code> hands a Hazel function to the host, which calls it with its own arguments; installing one is a call like any other: <code>addEventListener</code> with a callback.</b> The game's keys are routed this way (page/Input.hz: a Hazel sum type of inputs, installed on the window and the on-screen pad), and line art wraps a canvas's methods with Hazel's (draw/Line.hz). When the part is off, the page installs its own JavaScript listeners instead.</p>
{code(CB, "hazel")}

<h2 id="data">5. Numbers, strings, loops and arrays</h2>
<p><b>Under <code>use Float in</code>, arithmetic is JavaScript's own: plain operators, integer literals, <code>floor</code>, <code>float_max</code>; typed arrays (<code>Ints32</code>, <code>Floats32</code>, <code>Bytes</code>) are read with <code>t[k]</code> and set with <code>t[k] := v</code>; <code>each(from, to, f)</code> is a for loop.</b> Matthew's rule since 2026-12-01: code meant to JIT to native JavaScript writes <code>Float</code>, not <code>Int</code> (whose checked arithmetic costs). A page's array crosses into a Hazel list with no copy; a list Hazel makes is not a JavaScript array, so when the page needs one, Hazel makes a host array and pushes onto it.</p>
{code(DATA, "hazel")}

<h2 id="values">Data as Hazel values</h2>
<p><b>A table the page never changes can be written as a Hazel value and handed to the page as a JavaScript one: Gnome world's 28 constant tables (the items, the birds, the bubble's parts) are one data part, data/Tables.hz (0.0.387).</b> A small sum type says what a JavaScript value is; node/data-tables.mjs writes each table from the page's literal; the part's one function builds each value with host calls and fills the page's table again, field by field, so every reference the page holds stays good. node/data-check.mjs fails when a table in the page changes and Tables.hz has not been written again.</p>
{code(VALUES, "hazel")}

<h2 id="program">6. A program and the page</h2>
<p><b>A program is a preamble of types, modules of definitions, and a tail naming what the page gets; the page keeps each part in a holder, calls it through a dispatcher with a table of what it may touch, and keeps the JavaScript as the twin.</b> The answer comes back in a record the page owns (a value handed back is converted, and a null is not kept). Gnome world's HUD is five such programs, split so each builds within a browser's stack.</p>
{code(PROG, "js")}

<h2 id="jit">7. What hazel-jit makes of it</h2>
<p><b>Each Hazel function becomes a <code>$R.fn</code> whose body is close to the JavaScript it came from: <code>use Float in n &gt;= 1</code> is <code>n &gt;= 1</code>, <code>++</code> is <code>+</code>, a builtin is JavaScript's own function, and an action is a thunk.</b> The cost of the trick is in the frame around the body: taking apart the tuple of arguments, and a fuel check on every call that lets a long run stop (^ticket(911)).</p>
{code(JIT1, "hazel")}
{code(JIT2, "js")}

<h2 id="traps">8. Traps</h2>
<p><b>Eleven traps, each of which has cost a release or a morning; the checks caught the first two, and the spread lists, before they shipped.</b></p>
<ol>{"".join(f"<li><b>{E(a)}</b> {E(b)}</li>" for a, b in TRAPS)}</ol>

<h2 id="checks">9. The checks</h2>
<p><b>Each port has a check: a node script that runs the page's own JavaScript, sliced from world/app.js, beside the Hazel, built as the page builds it, on made-up states, and compares every answer and every call on the page.</b> They run on every push (GitHub Actions); a local run is pinned and niced on this laptop. Today's:</p>
<table class="cheat"><tr><th>check</th><th>what</th><th>cases</th><th>result</th></tr>{"".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td><td>{E(d)}</td></tr>" for a, b, c, d in CHECKS)}</table>

<h2 id="uses">How often each is used</h2>
<p><b>The bind, <code>Act</code>, <code>Obj</code> and <code>call</code> are the trick's bulk; the newer builtins (<code>try_act</code>, <code>obj_with</code>, <code>js_number</code>) have only begun.</b> Figure 2 counts them in Gnome world's 138 Hazel modules.</p>
<figure>{uses_svg}<figcaption>Figure 2. Occurrences of each extension in hazeljs-examples world/*/*.hz at Gnome world 0.0.386 (138 modules, 1.69M characters), counted as text.</figcaption></figure>

<h2 id="next">What next</h2>
<ol>
<li>A reference table of every extension: its type, its exact meaning, and the JavaScript hazel-jit writes for it, from hazel-jit's source rather than from use.</li>
<li>Mixed mode: a Hazel part called from interpreted Hazel, and the casts hazel-jit inserts (^report(54)).</li>
<li>The glue: 160k of JavaScript that only calls Hazel, to compress and redesign once the campaign reaches its fixed point (^ticket(946)), the way to 90%.</li>
<li>A worked example from start to finish: a page function, its port, its dispatcher, its check.</li>
<li>Questions from Alexander, Cyrus and the team, answered here.</li>
</ol>

<h2 id="method">How this was put together</h2>
<p>Written 2026-12-03 from the ports of that day (Gnome world 0.0.377 to 0.0.387: the HUD's five programs, the menu, the world's chance, the constant tables) and the modules they sit among, in hazeljs-examples. The compiled listing is draw/HudText.hz's from world/parts-aot.json (the parts job's, hazel-jit's build of that day), trimmed. The counts are of the modules' text; the shares are node/hazel-share.mjs's at 0.0.386. Work in progress: corrections welcome.</p>
<script type="application/json" id="report-data">{json.dumps({"what": "^report(83): porting JavaScript to Hazel for hazel-jit, a developer's guide (WIP)", "uses": [{"extension": a, "count": b} for a, b in USES], "share": SHARE, "checks": [dict(zip(["check", "what", "cases", "result"], r)) for r in CHECKS], "updated": updated}, ensure_ascii=False).replace("</", "<\\/")}</script>
</main></body></html>
"""
open(os.path.join(ROOT, "083", "index.html"), "w").write(OUT)
THUMB = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 135"><style>
.b { fill: #fff; stroke: #1f2937; stroke-width: 2; } .h { fill: #fff7e0; stroke: #d97706; stroke-width: 3; } .t { font: 700 15px ui-monospace, monospace; fill: #1f2937; } .a { stroke: #1f2937; stroke-width: 2.5; fill: none; }
@media (prefers-color-scheme: dark) { .b { fill: #111827; stroke: #e5e7eb; } .h { fill: #3b2a08; stroke: #fbbf24; } .t { fill: #e5e7eb; } .a { stroke: #e5e7eb; } }
</style>
<rect class="b" x="8" y="18" width="62" height="40" rx="7"/><text class="t" x="39" y="44" text-anchor="middle">JS</text>
<rect class="h" x="89" y="18" width="62" height="40" rx="7"/><text class="t" x="120" y="44" text-anchor="middle">hz</text>
<rect class="b" x="170" y="18" width="62" height="40" rx="7"/><text class="t" x="201" y="44" text-anchor="middle">JS</text>
<path class="a" d="M70 38 H85 M80 33 L86 38 L80 43 M151 38 H166 M161 33 L167 38 L161 43"/>
<path class="a" d="M201 58 V100 H39 V62 M34 67 L39 61 L44 67"/><text class="t" x="120" y="95" text-anchor="middle">= ?</text>
</svg>"""
open(os.path.join(ROOT, "083", "img", "thumb.svg"), "w").write(THUMB)
print("083/index.html:", len(OUT), "characters")
