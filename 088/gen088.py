#!/usr/bin/env python3
"""^report(88), ^ticket(1008): caching earlier work in a live programming environment, with demand-driven stable sorting
as the example in depth. Matthew, 2026-12-10: "a kind of data-oriented sales pitch to the reader: If you have a live
editing environment for programs, with live results, and complex combinatoric algorithms come up --- how are you going to
cache and re-use the earlier work, like a spreadsheet but generalized?" Two goals for every technique: minimal overhead and
a minimal crossover. Built on ^report(87)'s data and the report-88 sweep (Adapton/fumola report88-sweep.yml); a few
sections turn to Hazel. Work in progress: every experiment not yet in is a placeholder box saying what it will measure,
which job makes it, and its status (Matthew, 2026-12-10: "insert place-holders for the missing experiments, so I can see
what you are planning in the document"). Technical content only."""
import html, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "tools")); sys.path.insert(0, os.path.join(ROOT, "087"))
from _style import EXTRA, BUBBLE  # noqa: E402
import tab88 as T  # noqa: E402  (the sweep's tables, "" until their data is in)
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
TITLE = "Caching Earlier Work in Live Programs: Demand-Driven Stable Sorting, Pushed Toward Minimal Overhead"
import blurbs as BLURBS  # noqa: E402
DESC = BLURBS.get("088") or TITLE
SWEEP_RUN = "48630770777"
FUMOLA = "https://github.com/Adapton/fumola/actions/runs/"

PH_CSS = (".ph { border: 2px dashed var(--muted, #8a929c); border-radius: 8px; padding: 10px 14px; margin: 14px 0; }"
          " .ph .tag { font: 700 11px system-ui, sans-serif; letter-spacing: .06em; text-transform: uppercase; color: #b07d00; }"
          " .ph .st { font-size: 13px; color: var(--muted, #5b6470); } .ph p { margin: 6px 0; }"
          " @media (prefers-color-scheme: dark) { .ph .tag { color: #e0b341; } }")

def ph(kind, what, shows, source, status):
    """A placeholder for an experiment not yet in: what it measures, what it will show, which job, where it stands."""
    return (f'<div class="ph"><div class="tag">placeholder · {kind}</div><p><b>{what}</b></p><p>{shows}</p>'
            f'<p class="st">Source: {source}. Status: {status}.</p></div>')

SWEEP = f'the report-88 sweep (<a href="{FUMOLA}{SWEEP_RUN}">run {SWEEP_RUN}</a>: five comparators × the level tree\'s shape and the balanced cut × 2,000 to 100,000 elements × chunk levels, 30 removals each, 3 rounds; Rust\'s <code>sort_by</code> with the same comparators in the same job)'
import rep88 as R  # noqa: E402
FIND88 = ''
if {'nat', 'record'} <= set(R.CMPS_IN):
    _pn = R.best('nat', 'tree', 100000, lambda c: c['repair'])[1]; _pr = R.best('record', 'tree', 100000, lambda c: c['repair'])[1]
    _rn, _rr = R.rust('nat', 100000, 'native'), R.rust('record', 100000, 'native')
    _xs = [R.cross(c, c['plain']) for cm in R.CMPS_IN for n in R.SIZES if n >= 10000 for c in [R.best(cm, 'tree', n, lambda c: R.cross(c, c['plain']) if R.cross(c, c['plain']) is not None else 1e9)[1]] if c and R.cross(c, c['plain']) is not None]
    def _fast(cm, n=100000):
        o = [R.cell(cm, sh, n, k) for sh in R.SHAPES for k in R.levels(cm, sh, n)]
        return min((c for c in o if c), key=lambda c: c["repair"])
    _SHORT = {"nat": "with whole numbers", "record": "with records", "point": "with points", "seq16": "with sequences, 12-long prefixes", "seq128": "with 124-long prefixes"}
    _lad = [(cm, _fast(cm)["repair"] / R.rust(cm, 100000, "native")) for cm in R.CMPS_IN]
    _top = R.CMPS_IN[-1]; _tw = _fast(_top)["repair"] / R.rust(_top, 100000, "wasm")
    FIND88 = (f"<li><b>The dearer the comparison, the smaller Fumola's gap to Rust:</b> at 100,000 elements the fastest repair costs Rust's whole native sort " + "; ".join((f"{v:,.1f}×" if v < 10 else f"{v:,.0f}×") + " " + _SHORT[c] for c, v in _lad) + f". With the dearest, one repair is within {_tw:.1f}× of Rust sorting everything as Wasm (sections 8 and 9).</li>"
              f"<li><b>Against sorting again in Fumola, the DCG pays within {min(_xs)} to {max(_xs)} edits from 10,000 elements up,</b> at the level that pays soonest; against Rust\'s sort it never pays up to 100,000 elements, though the dearest comparator comes close (section 9).</li>")
BAL88 = ""
if [c for c in R.CMPS_IN if R.have(c, "balanced")]:
    def _ratios(cmp, key):
        v = []
        for n in R.SIZES:
            for k in R.levels(cmp, "balanced", n):
                t, b = R.cell(cmp, "tree", n, k), R.cell(cmp, "balanced", n, k)
                if t and b: v.append(t[key] / b[key])
        return v
    _cm = [c for c in R.CMPS_IN if R.have(c, "balanced") and R.have(c, "tree")]
    _f = {c: _ratios(c, "build") for c in _cm}; _r = {c: _ratios(c, "repair") for c in _cm}
    def _ov(cmp, sh):
        return min(R.cell(cmp, sh, n, k)["build"] / R.cell(cmp, sh, n, k)["plain"] for n in [max(R.SIZES)] for k in R.levels(cmp, sh, n))
    _gain = [_ov(c, "tree") / _ov(c, "balanced") for c in _cm]
    BAL88 = (f'<p><b>Measured: balance makes the first run faster, by up to {max(max(v) for v in _f.values()):.1f}× at fine levels, and leaves the best settings almost where they were: the least overhead at {max(R.SIZES):,} elements moves by {100 * (min(_gain) - 1):+.0f} to {100 * (max(_gain) - 1):+.0f}% (a plus is balance helping), and the soonest crossover does not move.</b> '
             f'Repairs are mixed: with records, compared field by field, a balanced repair is up to {max(_r["record"]):.2f}× faster; with whole numbers, up to {1 / min(_r["nat"]):.2f}× slower, most at fine levels. '
             'The likely cost: this first version counts the list\'s cells on every repair, a walk over every chunk that a cheap comparison cannot hide; keeping the count in the DCG (one cell per run) would remove it. '
             'So balance is the right default, as the first run is the overhead; its repair needs that one more change before it is the best at every level.</p>')
RUNNING = "the last job (sequences with a 124-long prefix, level-tree division) still running on GitHub since 12:39 MST"

# ---- sections 10 to 12, from the Hazel run (tab88.HZT, HZM)
def _hzn(w, c, n=10000): return T.HZT[(w, c, n)]["sort_ms"]
_C3 = ("nat", "rec", "pt")
if T.HZT:
    _jit = [_hzn("jit", c) for c in _C3]; _js = [_hzn("js", c) for c in _C3]; _in = [_hzn("interp", c) for c in _C3]
    _rep = [R.cell(T.HZ_CMP[c], T._shape_of(T.HZ_CMP[c]), 10000, R.best(T.HZ_CMP[c], T._shape_of(T.HZ_CMP[c]), 10000, lambda x: x["repair"])[0])["repair"] for c in _C3]
    _r2 = [a / b for a, b in zip(_rep, _jit)]
    HZ10 = (f'<p><b>Measured: hazel-jit sorts 10,000 elements again in {min(_jit):.1f} to {max(_jit):.1f} ms, {min(j / s for j, s in zip(_jit, _js)):.1f} to {max(j / s for j, s in zip(_jit, _js)):.1f}× JavaScript\'s own sort, and {min(_r2):.1f} to {max(_r2):.1f}× faster than a repair of the same sort by Fumola\'s DCG. '
            f'Interpreted, Hazel takes {min(_in) / 1e3:.0f} to {max(_in) / 1e3:.0f} s, about {min(i / j for i, j in zip(_in, _jit)):,.0f} to {max(i / j for i, j in zip(_in, _jit)):,.0f}× hazel-jit.</b> '
            'So for Hazel the order of work is plain: compile first. At this size hazel-jit sorting again after every edit already fits in a frame (16.7 ms), and a DCG built on Fumola\'s current costs would be slower than not caching at all. '
            'A DCG pays in Hazel where the work after an edit is far dearer than this sort compiled: larger inputs, dearer comparisons (section 8\'s axis: the dearer the comparison, the smaller the DCG\'s overhead), or whole programs, and in the interpreter, where any reuse saves seconds. '
            'Its overhead has to be measured against hazel-jit, not against the interpreter; that is the budget section 11 sets.</p>')
    _mi = [T.HZM[("interp", c, 10000)]["rss_added_kb"] / 1024 for c in _C3]; _mj = [T.HZM[("jit", c, 10000)]["rss_added_kb"] / 1024 for c in _C3]
    HZ12 = (f'<p><b>Measured: in space, hazel-jit is already near JavaScript: three sorts of 10,000 elements add at most {max(_mj):.1f} MB to its peak, where the interpreter adds {min(_mi):,.0f} to {max(_mi):,.0f} MB.</b> '
            'Report 87 found that most of Fumola\'s gap to Rust in space is its values, not its graph (section 3); hazel-jit\'s values are JavaScript\'s own (its lists are cells and segments over arrays, ^report(71)), so a DCG in hazel-jit would add the graph\'s nodes alone. '
            'That cost is what a Hazel DCG would be judged by: at a node per chunk, not per element, 10,000 elements at K = 6 is about 160 chunks, a few hundred nodes. '
            'Hazel\'s term ids, kept across edits, are the natural names for those nodes, and the balanced cut (section 5) chooses by names, so it carries over.</p>')
else:
    HZ10 = HZ12 = ""
HZ11 = ('<p><b>What a DCG in hazel-jit would need, and the budget from sections 3 to 10: names for cached calls, a store for them in the JavaScript heap, and invalidation by a body\'s hash; and a repair cheaper than hazel-jit sorting again, which is milliseconds, not Fumola\'s hundreds.</b></p>'
        '<ul>'
        '<li><b>Names.</b> Fumola names a cached call by a symbol the program gives (a list cell\'s, a cut\'s), so an edit elsewhere leaves the name, and the call\'s result, where it was. In Hazel the stable ids of the syntax are the source: a list literal\'s cells, a livelit\'s model, a probe. Runtime lists need names the program carries, as Fumola\'s do; a name from the call\'s arguments (memoizing by value) does not survive an edit that shifts every later cell.</li>'
        '<li><b>A store.</b> One JavaScript object per cached call: its name, its result, the calls it read, the calls that read it, and a dirty bit; hazel-jit already shares one memo across compiled programs on a page (<code>$hazelJitMemo</code>). Section 12 puts its cost against JavaScript, not against the interpreter.</li>'
        '<li><b>Invalidation.</b> Two kinds of edit. An edit to data (a slider, a livelit\'s model, a list cell) writes one input and dirties what read it, as Fumola\'s repairs do. An edit to code recompiles the changed bodies only (section 6: linking as it runs; hazel-jit keys bodies by hash), and drops the cached calls those bodies made.</li>'
        '<li><b>Demand.</b> A probe or a livelit shows part of a value: forcing only what is shown is section 7\'s output demanded as read, which saved 1.0 to 1.3× in Fumola, more where less is shown.</li>'
        '<li><b>The budget.</b> Fumola\'s DCG costs 1.1 to 2.5× a first run (sections 2 and 8) and pays within 1 to 6 edits against Fumola. Against hazel-jit both numbers must hold against a sort a few times faster than Fumola\'s plain one (section 10): the graph\'s bookkeeping, not the comparisons, is what must get cheaper, as report 87 found for the monolith.</li>'
        '</ul>')

HZFIND = (f'hazel-jit sorts 10,000 elements again in {min(_jit):.1f} to {max(_jit):.1f} ms, within {max(j / s for j, s in zip(_jit, _js)):.1f}× of JavaScript and faster than a Fumola DCG repair; the interpreter takes {min(_in) / 1e3:.0f} to {max(_in) / 1e3:.0f} s. A DCG in Hazel has hazel-jit to beat (sections 10 to 12).') if T.HZT else ''
body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 088 · Fumola and Hazel · 2026-12-10, revised {updated} MST · <span class="wip">work in progress</span> · after <a href="../087/">report 087</a></p>
<h1>{TITLE}</h1>
<p class="sub">Report 87 measured a demanded computation graph (DCG) for one program, a merge sort, in Fumola. This report makes the case to a reader building a live programming environment: when an edit reaches a costly combinatoric computation, here is how to reuse the earlier work, like a spreadsheet but for any program, and what each technique buys (^ticket(1008); after ^report(87)).</p>
<p class="main-idea"><b>The pitch. In a live environment every edit asks for the result again. Recomputing from scratch is simple and predictable; caching in a DCG reuses the earlier work, but costs extra on the first run (the overhead) and pays it back only after some edits (the crossover). We take one example, demand-driven stable sorting, and push both numbers down, technique by technique, against the most aggressive baseline we have: Rust's own sort, native and as Wasm, in time and in space.</b></p>
<ul class="findings">
<li><b>From report 87, already measured:</b> with chunks, compiled code and an output demanded as read, the DCG pays for itself within 2 edits, and from 400,000 one repair costs less than Rust sorting everything as Wasm (87 section 4.6).</li>
<li><b>In space</b> the DCG takes 141 to 264× Rust's peak memory; Fumola's values alone take 59 to 126× (87, the space table in section 4.6).</li>
{FIND88}
<li><b>For Hazel, compile first:</b> {HZFIND}</li>
<li><b>Still to measure:</b> {"the dearest comparator&#x27;s level-tree division (sequences with a 124-long prefix, still running), " if not R.have("seq128", "tree") else ""}a balanced repair without the per-repair walks, and a DCG inside hazel-jit itself (section 11 sketches it).</li>
</ul>
<p class="note-forward" style="border-left: 4px solid #9b59d0; padding: 0.5em 0.9em; margin: 1em 0; background: color-mix(in srgb, #9b59d0 8%, transparent)"><b>A note added 2026-12-12 (<a href="../093/">report 93</a>):</b> the comparisons with Rust’s sort in this report set two languages side by side, not a DCG against its own program. A DCG’s benefit is a ratio within one language, the same program with the graph against it without; report 93 writes report 92’s program in Fumola and in Rust (over <code>adapton_rs</code>, building the same trees) and measures each against its own plain runs, where the two behave alike.</p>
<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#pitch">The problem: live results over combinatoric work</a></li>
<li><a href="#goals">Two goals: minimal overhead, minimal crossover</a></li>
<li><a href="#ladder">The contrast ladder: Rust, plain Fumola, the DCG, in time and space</a></li>
<li><a href="#chunks">Technique: chunks, and the level that pays soonest</a></li>
<li><a href="#balance">Technique: a balanced division</a></li>
<li><a href="#compile">Technique: compiling, and linking bodies as they run</a></li>
<li><a href="#demand">Technique: an output demanded as it is read</a></li>
<li><a href="#cmp">The comparator axis: the dearer the work, the cheaper the cache</a></li>
<li><a href="#best">The best settings, by size and comparator</a></li>
<li><a href="#hazel-live">For Hazel: live results after an edit</a></li>
<li><a href="#hazel-jit">For Hazel: hazel-jit, and linking as it runs</a></li>
<li><a href="#hazel-names">For Hazel: names, balance and space</a></li>
</ol>

<h2 id="pitch">1. The problem: live results over combinatoric work</h2>
<p><b>A live environment re-runs the program on every edit. When the program sorts, searches or joins a large collection, re-running from scratch costs the whole computation per keystroke; a spreadsheet avoids that for formulas over cells, but not for a sort inside a function.</b> A DCG generalizes the spreadsheet: it records each computation's inputs and result as named nodes, and after an edit re-runs only the nodes the edit reached. Sorting is a hard case for it: one changed element can move anywhere in the output, so naive caching saves little.</p>
<p><b>Stable sorting, demanded.</b> The example is report 87's merge sort: stable (on ties, each merge takes the earlier element), divided into chunks, each chunk's sort and each merge a named node, and its output a stream that the reader demands, so a repair does only the work the read needs.</p>
<p><b>Checked: stable, element for element.</b> For every comparator and both divisions (the level tree and the balanced cut), interpreted and compiled, at 2,000 elements (K = 3 and 6) and 10,000 (K = 6), the chunked sort&#x27;s output equals the plain merge sort&#x27;s, element by element: 50 of 50 runs. Both are stable, so ties keep their input order; the points comparator has many ties (equal distances) (<a href="https://github.com/Adapton/fumola/actions/runs/48649827591">run 48649827591</a>, stability.yml).</p>

<h2 id="goals">2. Two goals: minimal overhead, minimal crossover</h2>
<p><b>Overhead is the first run with the DCG over the plain run; the crossover is the number of edits after which the first run plus a repair per edit costs less than running again after every edit.</b> A low overhead makes the cache cheap to try; a low crossover makes it pay soon. Both are measured against two baselines: the same sort in Fumola without a DCG, and Rust's sort, which no interpreted language matches from scratch. Each technique below says what it did to both numbers.</p>
{T.fig_cross(1)}

<h2 id="ladder">3. The contrast ladder: Rust, plain Fumola, the DCG, in time and space</h2>
<p><b>From report 87 (section 4.6): at 500,000 elements Rust sorts a vector in 12.6 ms and 13.6 MB; Fumola's plain merge sort takes 2,567 ms and 1.7 GB; with the DCG at chunk level K = 10 (chunks of about 1,024 elements), the first run takes 26.6 s and a repair 475 ms.</b> Most of the gap in space is not the graph but Fumola's values: holding the input at all costs 59 to 126× Rust's peak.</p>
{(T.ladder() or ph("table", "The ladder for each comparator: Rust native and Wasm, plain Fumola, the DCG's first run and a repair, peak memory",
    "One table per comparator, sizes as rows, so the reader sees where each rung sits when the work per comparison grows.",
    SWEEP, RUNNING))}

<h2 id="chunks">4. Technique: chunks, and the level that pays soonest</h2>
<p><b>A node per element costs more bookkeeping than the sort itself; a chunk of about 2^K elements, sorted in one step, trades a bigger re-sort on each repair for fewer nodes.</b> Report 87 found the fastest repair at K = 6 to 10 and the soonest crossover at coarser levels, whose first run is cheap (87 sections 4.3 to 4.6).</p>
{(T.chunks() or ph("figure", "Overhead and crossover against K, per comparator",
    "Two small multiples per comparator (overhead; crossover), one line per size: where the soonest-paying level moves when comparisons get dearer.",
    SWEEP, RUNNING))}

<h2 id="balance">5. Technique: a balanced division</h2>
<p><b>Report 87's DCG merged along the level tree over the chunks, whose shape comes from the symbols' random levels: balanced only in expectation, and in earlier measurements its root split was as lopsided as 2 : n − 2. A merge's work grows with its smaller side, so a lopsided tree inflates the first run and moves the crossover out.</b> The balanced cut (^ticket(990)) divides each run of chunks at the highest gap in its middle third, so each side holds at least a third, and the cut stays put under edits elsewhere. It is now the default for this report's DCG sorts.</p>
<p><b>Measured: report 87\'s trees are lopsided but not pathological.</b> With sticky levels, the smaller side of the root holds 21 to 39% of the leaves (50% is balanced), and the depth runs about twice log2 of the leaves. The balanced cut bounds the smaller side at a third and the depth at about 1.7 log2 of the leaves; whether that pays is the next table\'s question.</p>
{(T.shapes() or ph("table", "Each chunk tree's shape: leaves, depth and root split, by size and K",
    "How lopsided report 87's trees were, measured: the root split as a fraction, and the depth against log2 of the leaves.",
    SWEEP + " (the shape probe, M.treeShape)", RUNNING))}
{BAL88}
{(T.balance() or ph("figure", "Balanced against the level tree: first run, repair, crossover",
    "Paired bars per size and comparator; the claim to test is that balance lowers the first run and the repair alike, most where the tree is most lopsided.",
    SWEEP, RUNNING))}

<h2 id="compile">6. Technique: compiling, and linking bodies as they run</h2>
<p><b>Compiling Fumola to Wasm made a repair 1.04 to 11.9× faster than interpreting (87 section 4.2). Linking each body to the runtime as it is first run keeps the DCG across a program edit: after an edit to a 10,000-element sort's caller, linked ran 4.1× faster than interpreted, and 36× with the dearest comparator (87 section 3.9).</b></p>
<p><b>The monolith, at 100,000 to 500,000 elements (87 section 4.6, the second large-input table): a repair takes 1.01 to 1.21× the hybrid's, and with Rust's sort running as Wasm inside the same module, one repair beats it from 300,000 elements (K = 10: after 287 edits at 300,000, 137 at 400,000, 141 at 500,000).</b> One module is the form a browser can run; it costs little against the hybrid.</p>

<h2 id="demand">7. Technique: an output demanded as it is read</h2>
<p><b>When the output is a level tree as well, a reader that looks at part of it forces only that part: a repair then grows much more slowly than the input (87 section 4.6).</b></p>
{(T.demand() or ph("figure", "Repair to the read against repair to the whole output, per comparator",
    "The two times the sweep already records for every removal (the output tree forced, and every element read), so the reader sees what partial demand saves when comparisons cost more.",
    SWEEP, RUNNING))}

<h2 id="cmp">8. The comparator axis: the dearer the work, the cheaper the cache</h2>
<p><b>The DCG's bookkeeping is a fixed cost per node; the work it saves is comparisons. So the dearer each comparison, the smaller the overhead looks and the sooner the cache pays.</b> Five comparators, each a real thing to sort by, cheapest to dearest: whole numbers; records (priority, deadline, id) compared field by field; points by distance from a centre; and sequences with a shared prefix of 12 or 124, compared element by element. Each has a caller in <code>mergeSort.fumola</code> at 1,000 and 10,000 elements, and one with an element removed, to run in the browser.</p>
<p><b>Already measured, 1,000 elements, after an edit to the caller</b> (87 Table 13): interpreted, 355 ms with whole numbers and 10,444 ms with 124-long prefixes; linked, 106 and 290 ms.</p>
{(T.axis() or ph("figure", "Overhead and crossover against the cost of one comparison",
    "x: Rust's time per comparison for each comparator (from sort_by); y: overhead, and crossover against Rust and against plain Fumola, at the best level for each.",
    SWEEP, RUNNING))}

<h2 id="best">9. The best settings, by size and comparator</h2>
{(T.best_table() or ph("table", "For each size and comparator: the level and shape that minimize overhead, and those that minimize the crossover, with both numbers",
    "The report's summary table: what a reader would pick, and what it costs and saves against Rust and plain Fumola.",
    SWEEP, RUNNING))}

<h2 id="hazel-live">10. For Hazel: live results after an edit</h2>
<p><b>Hazel already shows live results: every edit re-evaluates the program, and probes and livelits show values in place. Where a program sorts or folds a large list, Hazel re-runs it whole today; a DCG over its evaluation would re-run only what the edit reached.</b> The techniques above map over: chunks are runs of list cells; a stable name per cell is what an edit keeps; the output demanded as read is what a probe or a livelit shows.</p>
{HZ10}
{T.hazel_time()}

<h2 id="hazel-jit">11. For Hazel: hazel-jit, and linking as it runs</h2>
<p><b>Section 6's linking is hazel-jit's model already: each Hazel function compiles to a JavaScript function the browser links as it runs, so an edit recompiles only what changed. What Fumola adds is a runtime whose DCG survives the edit.</b></p>
{HZ11}

<h2 id="hazel-names">12. For Hazel: names, balance and space</h2>
<p><b>Stable names are the DCG's currency: Fumola's symbols name list cells, and the balanced cut is chosen by them. Hazel's terms carry ids that survive edits, a natural source of names. In space, report 87 found Fumola's values, not the graph, the larger cost; hazel-jit's values are already plain JavaScript ones.</b></p>
{HZ12}
{T.hazel_mem()}
</main></body>'''

head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(DESC)}\">\n<style>" + CSS + EXTRA + PH_CSS + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
json.dump({"title": TITLE, "blurb": DESC,
           "builds": {"fumola": "Adapton/fumola exp/1004-dynlink, release, GitHub ubuntu-latest"},
           "measures": {"overhead": "the first run with the DCG ÷ the plain run", "crossover": "edits until the first run plus a repair per edit costs less than running again per edit"},
           "runs": "work in progress: report 87's data, and the report-88 sweep when it lands",
           "files": ["gen088.py"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 088/index.html;", updated)
