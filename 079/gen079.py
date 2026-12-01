#!/usr/bin/env python3
"""^report(79) (^ticket(923)): the type system our jit work and the npm package use, and what Modules II, parts 1 to 3, and more,
would change. Matthew, 2026-12-01: "Let's create a report about the type system we are using for this JIT work, and the npm
package. In particular, Cyrus talks about getting Modules II, parts 1--3 merged into dev soon. How much are we limited by not
having those module features? What additional module features could and would help (type params for real monad types?) Please
survey what we are doing now. What we would do differently, if Modules II parts 1--3 were assumed (e.g., in dev today), and what
else we'd want, beyond those features."

Writes 079/index.html, data/meta.json and img/thumb*.svg from data/counts.json (the drawing modules' repetition and the page's
separate builds, counted at hazeljs-examples trial/908-ports)."""
import html, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
C = json.load(open(os.path.join(HERE, "data", "counts.json")))
B = [v["ms"] for v in C["build_ms"].values() if v.get("ok")]
code = lambda src, lang, note="": (f'<p class="note">{note}</p>' if note else "") + f'<pre class="code" data-lang="{lang}">{E(src.strip())}</pre>'

def fig():
    def box(x, y, w, h, t, lines, hz=True, dash=False):
        f = "color-mix(in srgb, var(--good) 16%, var(--paper))" if hz else "var(--paper)"
        st = ' stroke-dasharray="5 4"' if dash else ""
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{f}" stroke="{"var(--good)" if hz else "var(--line)"}"{st}/><text x="{x + 9}" y="{y + 18}" font-weight="700">{E(t)}</text>'
                + "".join(f'<text class="small" x="{x + 9}" y="{y + 34 + 14 * i}">{E(l)}</text>' for i, l in enumerate(lines)))
    now = "".join(box(8 + 148 * k, 52, 136, 92, f"{m}.hz", ["preambleFor’s types", "w1 … w8, wp, el, …", "its own drawing", "one jitProgram"]) for k, m in enumerate(["Sky", "Ground", "Birds", "Gnome"]))
    then = (box(8, 232, 280, 92, "module Draw : DRAW", ["type Colour, type Buf (abstract)", "w1 … w8, wp, el, move, …", "written once, a signature its type"])
            + "".join(box(310 + 148 * k, 232, 136, 92, f"{m}", ["Draw.el(…), Draw.Buf", "its own drawing", "one module"]) for k, m in enumerate(["Sky", "Birds", "Gnome"])))
    return f'''<svg class="fig" viewBox="0 0 900 380" role="img" aria-label="Now: each drawing part a program of its own, with the preamble's types it names and its own copy of the writers. With Modules II: one vocabulary module, sealed by a signature, the parts reading its members.">
<text x="8" y="22" font-weight="700">Now: each part a program of its own, its own copy of the writers</text>
<text class="small" x="8" y="40">26 drawing modules, 3,964 lines; 12.5% of the lines are in 10 modules or more; the page builds 25 programs, 16 s in all</text>
{now}<text x="610" y="104" class="small">… 22 more</text>
<text x="8" y="196" font-weight="700">With Modules II (parts 1 to 3): one vocabulary, a signature its type, an abstract buffer</text>
<text class="small" x="8" y="214">the members written once and read as Draw.x; what it does not change: each part still built and compiled on its own, the stack</text>
{then}
<text class="small" x="8" y="360">Green: Hazel. A sketch of the structure, not a measurement; the sketch’s names (Draw, DRAW, Buf) are not in the code.</text>
</svg>'''

TITLE = "Hazel’s Types for Compiled Code, and Modules II"
sys.path.insert(0, os.path.join(ROOT, "tools")); import blurbs as BLURBS
DESC = BLURBS.get("079") or ""
EX_BUNDLE = open(os.path.expanduser("~/hazeljs-examples-ports/world/draw/Gnome.hz")).read().split("\n")[2][:400] + " …"
EX_PRE = """type BirdKind = (l = Float, body = Float, back = Float, belly = Float, head = Float, cap = Float, face = Float, bill = Float, tail = Float, mark = Float, crest = Bool, bars = Bool, hook = Bool) in
type Bird = (kind = Int, x = Float, y = Float, face = Float, mode = Int, id = Float, hops = Bool, hop = Float, peck = Bool, tilt = Float, level = Float, hen = Bool, dab = Bool, flap = Float) in
type Canvas = Obj((fillStyle = String, strokeStyle = String, lineWidth = Float, globalAlpha = Float, lineCap = String)) in"""
EX_HOST = """type Host = (hz = Bool) in          # world/page/preamble.hz: a field only so that Obj(Host) is a type
… call(page, "toggleMap", ())      # world/page/Keys.hz: the method by its name; its answer gradual"""
EX_SIG = """# a sketch, in Modules II's syntax (#2493, #2495): the drawing's vocabulary once, sealed #
module type DRAW = {
  type Buf                                    # abstract: the page's Float32Array and its cursor, only through Draw
  type Colour = Float
  let el : (Buf, Float, Colour, Float, Float, Float, Float, Float) -> Act(())
  let move : (Buf, Float, Float) -> Act(())
}
module Draw : DRAW = { type Buf = (Floats32, Ints32); type Colour = Float; let el = …; let move = …; … }
# … and a part reads it: Draw.el(buf, u, Draw.brown, …) #"""
EX_MONAD = """# what parts 1 to 3 do not give: a type with a parameter, so a monad can be a library type #
type Canvas(a) = (Ctx -> Act(a))              # not expressible: no type parameters on a user type
let pure : forall a -> a -> Canvas(a) = …
let bind : forall a, b -> (Canvas(a), a -> Canvas(b)) -> Canvas(b) = …"""

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 079 · Hazel’s types for compiled code · 2026-12-01, revised {updated} MST · <span class="wip">work in progress</span> · after report 078</p>
<h1>{TITLE}</h1>
<p class="sub">Matthew, 2026-12-01: “Let’s create a report about the type system we are using for this JIT work, and the npm package. In particular, Cyrus talks about getting Modules II, parts 1--3 merged into dev soon. How much are we limited by not having those module features? What additional module features could and would help (type params for real monad types?) Please survey what we are doing now. What we would do differently, if Modules II parts 1--3 were assumed (e.g., in dev today), and what else we’d want, beyond those features.” ^ticket(923).</p>
<p><b>In short: our compiled Hazel uses dev’s types and modules as they are, plus builtin type constructors for the cells and actions (<code>Act(T)</code>, <code>Cell(T)</code>, <code>Obj(T)</code>), and works around three things: shared types kept in a preamble, the same helpers copied into every drawing module ({C["dup10"] / C["lines"] * 100:.1f}% of their lines), and limits from the browser’s stack. Modules II, parts 1 to 3, would give one vocabulary module with a signature and an abstract buffer type, and clearer types; it would not change how each part is built and compiled, nor the stack, and it adds no type parameters, so a monad still cannot be a library type. For that, and for typed host objects, we would want more: type constructors, typed host signatures, and modules compiled once and shared.</b></p>

<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#now">What we use now</a>: dev’s modules, a preamble of types, builtin type constructors, gradual host calls.</li>
<li><a href="#limits">How much it limits us</a>: the copies, the separate builds, the stack, no user monad, untyped host methods.</li>
<li><a href="#modules2">Modules II, parts 1 to 3</a>: what each is, and where it stands.</li>
<li><a href="#with">With parts 1 to 3 in dev</a>: what we would do differently, and what would stay.</li>
<li><a href="#beyond">Beyond parts 1 to 3</a>: type constructors for real monad types, typed hosts, shared compiled modules.</li>
<li><a href="#method">How this was made</a>.</li>
</ol>

<h2 id="now">1. What we use now</h2>
<p><b>Our Hazel for the jit (Gnome world’s rules, its drawing, its page and its update) is written for dev’s module system as it is, with Hazel’s arrays, cells and actions on top (#2873), and compiled by hazel-jit (#2859) through the hazeljs package (#2857). None of Modules II is on those branches.</b></p>
<ul>
<li><b>Modules</b>: dev has module items (<code>module M = {{…}}</code>), and statics lowers them to nested <code>let</code>s and type aliases (<code>ModuleHelpers.re</code>); hazel-jit compiles a module to a tuple of its members. A program is a preamble, its modules, and a tail that names what the page calls: for the rules, a record of 41 entry points (<code>world/app.js</code>), compiled ahead of time; for each drawing part, one function.</li>
<li><b>Types in a preamble</b>: the types the modules share are <code>type … in</code> lines before them, the drawing’s 129 lines among them; a choice (“Typed, in the preamble”, 11-28), since a module can hold <code>type</code> items. The page hands each module only the types it names (<code>preambleFor</code>): the whole preamble, 31 types then, overflowed the browser’s stack as it built.</li>
<li><b>Builtin type constructors</b>: <code>Cell(T)</code>, <code>Act(T)</code>, <code>Obj(T)</code>, <code>ST(s, T)</code> are named types the language knows, each with its parameter (<code>Typ.re</code> on #2873); <code>pure</code>, <code>bind</code>, <code>each</code> are builtins; <code>run_in</code> uses System F’s polymorphism over values. A user cannot write a type with a parameter.</li>
<li><b>Gradual at the host</b>: <code>call : (?, String, ?) -&gt; Act(?)</code> and <code>callback : (? -&gt; Act(?)) -&gt; ?</code> (^report(78)); an <code>Obj(T)</code> types an object’s fields, not its methods, so a host with methods only gets a field to be a type.</li>
<li><b>Aliases recovered by hand</b>: the jit’s converters cross values by their declared types, and elaboration drops aliases, so hazeljs reads them again from the program as written.</li>
</ul>
{code(EX_PRE, "hazel", "The drawing’s preamble, three of its types:")}
{code(EX_HOST, "hazel", "A host object, typed by a field it does not need:")}

<h2 id="limits">2. How much it limits us</h2>
<p><b>Less in what we can write than in how much we write it, and in how each part is built: the cost is copies and separate builds, not lost meaning.</b></p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">limit</th><th class="l">what it costs today</th><th class="l">from</th></tr></thead><tbody>
<tr><td class="l">no shared module between programs</td><td class="l">the buffer’s writers copied: <code>w1</code> to <code>w6</code> each in {C["helpers"].get("w1", 0)} of {C["modules"]} drawing modules; {C["dup10"]} of {C["lines"]:,} lines ({C["dup10"] / C["lines"] * 100:.1f}%) in ten modules or more</td><td class="l">each part its own program; a call into another module costs hazeljs’s build seconds</td></tr>
<tr><td class="l">each part built on its own</td><td class="l">{len(B)} programs built in the page, {sum(B) / 1000:.1f} s in all ({min(B)} to {max(B)} ms each), each with its own copy of the runtime’s view of the types</td><td class="l">the same</td></tr>
<tr><td class="l">the browser’s stack, as a program builds</td><td class="l">about 70 top-level definitions at most (the gnome’s helpers bundled into two tuples to fit); a preamble of 31 types too many; long runs of writes grouped</td><td class="l">the library’s compiler recursing on nested lets</td></tr>
<tr><td class="l">no type with a parameter</td><td class="l"><code>Act</code>, <code>Cell</code>, <code>Obj</code> builtins; no canvas or step monad of our own; <code>pure</code>/<code>bind</code> only for <code>Act</code></td><td class="l">the type language (no arrow kind)</td></tr>
<tr><td class="l">untyped host methods</td><td class="l">a method by its name in a string, its answer gradual; mistakes found when the page runs</td><td class="l"><code>call</code>’s design</td></tr>
</tbody></table></div>
{code(EX_BUNDLE, "hazel", "The gnome’s writers, one binding, to stay under the stack’s ~70 definitions (world/draw/Gnome.hz):")}

<h2 id="modules2">3. Modules II, parts 1 to 3</h2>
<p><b>Three PRs by Alexander Bandukwala (7h3kk1d) to hazelgrove/hazel: part 1 is approved and mergeable, parts 2 and 3 are drafts, all green; part 1 sits on two other drafts, and none is on our branches.</b> (Cyrus’s plan to merge them soon is as Matthew relays it; the PRs’ threads do not record it.)</p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">part</th><th class="l">PR, branch</th><th class="l">state</th><th class="l">what it adds</th></tr></thead><tbody>
<tr><td class="l">1</td><td class="l">#2493, modules-ii/1-sig-types</td><td class="l">open, approved, mergeable; on #2732 and #2686 (drafts)</td><td class="l">modules as values, not labeled tuples; signatures as types; type members read from outside (<code>M.T</code>); sub-modules; member-by-member checking</td></tr>
<tr><td class="l">1b</td><td class="l">#2794, modules-ii/path-types</td><td class="l">draft</td><td class="l">types shown by module path (<code>M.x : M.T</code>)</td></tr>
<tr><td class="l">2</td><td class="l">#2494, modules-ii/2-width-subtyping</td><td class="l">draft</td><td class="l">sealing where a module meets a signature; width subtyping there</td></tr>
<tr><td class="l">3</td><td class="l">#2495, modules-ii/3-abstract-types</td><td class="l">draft, mergeable</td><td class="l">abstract type members (<code>type T</code>), sealing: opaque types</td></tr>
</tbody></table></div>
<p>Not in them: <code>open</code>/<code>include</code> (#2260, #2261), imports, mutually recursive modules, constructors as a module’s members (#2243; ours, #2729 and #2749, open). Later parts: functors (#2498), modular implicits (#2508), the standard library as modules (#2510). No part, through the ninth, adds type parameters on a user’s types.</p>

<h2 id="with">4. With parts 1 to 3 in dev</h2>
<p><b>We would write the drawing’s vocabulary once, as a module sealed by a signature, its buffer abstract; the entry points as a signature; and types would read by their paths. The builds, the stack and the monads would stay as they are.</b></p>
<figure class="fig">{fig()}
<figcaption>Figure 1. The drawing’s structure now, and with Modules II: the writers and the shared types in one module, sealed by a signature, the buffer an abstract type. A sketch; its names are not in the code.</figcaption></figure>
{code(EX_SIG, "hazel", "A sketch of the drawing’s vocabulary, in Modules II’s syntax:")}
<div class="wrap"><table class="nums"><thead><tr><th class="l">what we would do differently</th><th class="l">from</th></tr></thead><tbody>
<tr><td class="l">one <code>Draw</code> module, its types and writers once; each part reads <code>Draw.el</code>, <code>Draw.Colour</code></td><td class="l">type members across modules (part 1)</td></tr>
<tr><td class="l">the buffer an abstract type, so only the vocabulary writes it; the same for a colour or a host’s handle</td><td class="l">abstract types, sealing (part 3)</td></tr>
<tr><td class="l">the rules’ 41 entry points as a module sealed by a signature, checked member by member, extra members dropped</td><td class="l">parts 1 and 2</td></tr>
<tr><td class="l">types and errors that read by path (<code>M.T</code>), per member</td><td class="l">parts 1 and 1b</td></tr>
</tbody></table></div>
<p><b>What would stay.</b> Each drawing part would still be its own program, built and compiled on its own, so the vocabulary would be compiled into each, not shared: the copies would leave the source but not the compiled code, unless a module can be compiled once and called from others. Part 1 still elaborates a module into nested <code>let</code>s, so the stack’s ~70 definitions stay, and a vocabulary module counts toward them. <code>Act</code>, <code>Cell</code> and <code>Obj</code> stay builtins. And the work to merge: our <code>Named</code> type form and the jit’s compiling of modules as tuples would move onto part 1’s module values, a conflict not yet measured.</p>

<h2 id="beyond">5. Beyond parts 1 to 3</h2>
<p><b>Four things would change our code more than parts 1 to 3 do: type constructors, so a monad can be a library type; typed host signatures; modules compiled once and shared; and a build that does not recurse on every definition.</b></p>
<ol>
<li><b>Type constructors</b> (types with parameters, an arrow kind, type application): <code>Act</code>, <code>ST</code> or a canvas monad written in Hazel, with <code>pure</code> and <code>bind</code> of our own; the cells and actions could then be a library over a few primitives, not builtins.</li>
<li><b>Typed host signatures</b>: an <code>Obj</code> typed by its methods too (<code>toggleMap : () -&gt; Act(())</code>), or a signature a host object meets, so <code>call</code> is checked, its answer typed; a canvas typed once, for every drawing part.</li>
<li><b>Modules compiled once and shared</b>: hazel-jit compiling a module once and calling into it from other programs cheaply, so the vocabulary is one compiled module, the 25 builds fewer, and the copies gone from the compiled code too.</li>
<li><b>A build that does not recurse</b>: elaboration and compiling of a long run of top-level items iterative, so no module needs bundling to fit the stack.</li>
<li>And smaller: <code>open</code>/<code>include</code> (#2260, #2261), so a part reads <code>el</code>, not <code>Draw.el</code>; constructors as a module’s members (#2243; #2729); functors (#2498), a module over a buffer, as a partial stand-in for type constructors.</li>
</ol>
{code(EX_MONAD, "hazel", "What the first would let us write (not expressible today, nor with parts 1 to 3):")}
<p class="note">Questions for Cyrus: whether part 1 lands before or after the cells and actions (#2873), since both change types (<code>Named</code>); whether type constructors are on the plan at all; and whether a module compiled once and shared fits how hazel-jit should meet modules.</p>

<h2 id="method">6. How this was made</h2>
<ul>
<li><b>The PRs</b>: hazelgrove/hazel #2493, #2794, #2494, #2495, #2498, #2508, #2510, their descriptions and states on 2026-12-01; the branches’ bases against dev and against #2873, #2859, #2857.</li>
<li><b>Our code</b>: hazeljs-examples <code>trial/908-ports</code> (world/rules, world/draw, world/page, world/step, world/app.js); Hazel <code>trial/908-call</code> (BuiltinsAct.re, Typ.re, HazelJit.re, ModuleHelpers.re).</li>
<li><b>The counts</b> (<code>data/counts.json</code>): the drawing modules’ lines, comments left out, and how many modules each line is in; which define each writer; the page’s build of each part, from draw-parts run 46673483737.</li>
</ul>
</main></body>'''
EXTRA = "\n  table.nums td.l, table.nums th.l { text-align: left; }\n  pre.code { white-space: pre-wrap; word-break: break-word; }\n"
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(DESC)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body)
def thumb(mode):
    d = mode == "dark"; bg, ink, mut, hz = ("#16181d", "#e8e6e3", "#a2a9b3", "#1f4d36") if d else ("#ffffff", "#1f2328", "#5b6470", "#d8f0e2")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200"><rect width="320" height="200" fill="{bg}"/>'
            f'<text x="16" y="28" font-family="system-ui,sans-serif" font-weight="700" font-size="15" fill="{ink}">Hazel’s types and Modules II</text>'
            + "".join(f'<rect x="{16 + 74 * k}" y="50" width="62" height="40" rx="5" fill="{hz}"/><text x="{22 + 74 * k}" y="74" font-family="ui-monospace,monospace" font-size="9" fill="{ink}">{m}</text>' for k, m in enumerate(["Sky", "Birds", "Gnome", "…"]))
            + f'<text x="16" y="112" font-family="system-ui,sans-serif" font-size="10" fill="{mut}">now: a copy of the writers in each</text>'
            f'<rect x="16" y="126" width="140" height="44" rx="5" fill="{hz}"/><text x="24" y="152" font-family="ui-monospace,monospace" font-size="10" fill="{ink}">module Draw : DRAW</text>'
            f'<text x="16" y="188" font-family="system-ui,sans-serif" font-size="10" fill="{mut}">with Modules II: once, sealed</text></svg>\n')
for n, m in [("thumb-light.svg", "light"), ("thumb-dark.svg", "dark"), ("thumb.svg", "light")]: open(os.path.join(HERE, "img", n), "w").write(thumb(m))
json.dump({"title": TITLE, "blurb": DESC, "builds": {"game": "hazeljs-examples trial/908-ports", "hazel": "hazelgrove/hazel trial/908-call (off hazeljs, #2857)"},
           "files": ["data/counts.json", "gen079.py"]}, open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 079/index.html;", updated)
