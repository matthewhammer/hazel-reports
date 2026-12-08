#!/usr/bin/env python3
"""^report(86): livelits with indexes, database-style data beside the AST (^ticket(993)). Matthew, 2026-12-07: "In particular,
your observation that re-sorting is what would happen if we run a user-level sort code in Hazel, after doing a live edit to its
input ... I want to talk about how livelits, for instance, could also take advantage of database-style aux data that isn't in the
AST, or the Hazel's evaluation, per se." Then: "Let's create report 86 with this livelits focus, and interlink 85 and 86 in the
places that make sense". Writes 086/index.html, data/meta.json, img/thumb.svg."""
import html, json, os, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
pre = lambda code, lang="js": f'<pre class="code" data-lang="{lang}">{E(code)}</pre>'
R85 = "../085/"
TITLE = "Livelits with Indexes: Database-Style Data beside the AST"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json")))["086"]

# ^report(85)'s numbers this report leans on (085/data: sweep-990.txt, treap-990.txt)
RESORT_ROOT_1K = "2,171 to 4,743"         # changed nodes, one removal at the root of 1,000, every re-sort (085 section 6¾)
TREAP_DEL_1K = ("13.8", "1.64")           # Treap.fumola, #element naming: reads and writes per delete, mean, 1,000 (085 section 8)
TREAP_DEL_1K_CONTENT = "11.95"            # writes per delete with #content (Merkle) naming
TREAP_ROOT_1K = ("17", "4")               # reads and writes to delete the root

# ---- Figure 1: the two paths from an edit to a sorted view
def box(x, y, w, h, title, sub="", cls="var(--paper)", stroke="var(--line)"):
    t = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{cls}" stroke="{stroke}" stroke-width="1.5"/>'
    t += f'<text class="small" x="{x + w / 2}" y="{y + (h / 2 if not sub else h / 2 - 5)}" text-anchor="middle" font-weight="600">{E(title)}</text>'
    if sub: t += f'<text class="small" x="{x + w / 2}" y="{y + h / 2 + 11}" text-anchor="middle">{E(sub)}</text>'
    return t
def arrow(x1, y1, x2, y2, label="", dy=-6):
    t = f'<line x1="{x1}" y1="{y1}" x2="{x2 - 6}" y2="{y2}" stroke="var(--muted)" stroke-width="1.5"/><path d="M{x2 - 7} {y2 - 4} L{x2} {y2} L{x2 - 7} {y2 + 4} z" fill="var(--muted)"/>'
    if label: t += f'<text class="small" x="{(x1 + x2) / 2}" y="{(y1 + y2) / 2 + dy}" text-anchor="middle">{E(label)}</text>'
    return t
def fig1():
    tint = lambda c: f"color-mix(in srgb, {c} 14%, var(--paper))"
    o = []
    o.append('<text class="small" x="10" y="22" font-weight="600">A live edit, through the program</text>')
    o.append(box(10, 34, 150, 48, "edit the list", "a text edit, or a livelit action"))
    o.append(arrow(160, 58, 205, 58))
    o.append(box(205, 34, 150, 48, "the AST", "changes"))
    o.append(arrow(355, 58, 400, 58))
    o.append(box(400, 34, 170, 48, "evaluation", "runs the user’s sort again", tint("var(--warn)")))
    o.append(arrow(570, 58, 615, 58))
    o.append(box(615, 34, 160, 48, "sorted view", "a fraction of n at worst", tint("var(--warn)")))
    o.append('<text class="small" x="10" y="128" font-weight="600">A livelit action, through its index</text>')
    o.append(box(10, 140, 150, 48, "action", "delete row 17"))
    o.append(arrow(160, 164, 205, 150, "", 0)); o.append(arrow(160, 164, 205, 200, "", 0))
    o.append(box(205, 126, 150, 40, "model, in the AST", "row 17 removed"))
    o.append(box(205, 182, 150, 40, "index, beside it", "one delete", tint("var(--good)")))
    o.append(arrow(355, 202, 615, 202, "a query, not a sort", -8))
    o.append(box(615, 178, 160, 48, "sorted view", "O(log n) per action", tint("var(--good)")))
    return ('<svg class="fig" viewBox="0 0 790 240" role="img" aria-label="Two paths from an edit to a sorted view: through the AST and evaluation, which runs the user’s sort again; or through a livelit action, which updates the model and an index beside it, from which the view is a query">'
            + "".join(o) + "</svg>")
FIG1 = fig1()

# ---- Figure 2: keeping the index right: every change to the model is either the livelit's own action, or comes from elsewhere
def fig2():
    tint = lambda c: f"color-mix(in srgb, {c} 14%, var(--paper))"
    o = []
    o.append(box(10, 20, 170, 48, "the model changes", ""))
    o.append(arrow(180, 44, 250, 44, "by an action"))
    o.append(box(250, 20, 210, 48, "update the index", "then tag it with the new hash", tint("var(--good)")))
    o.append(f'<line x1="95" y1="68" x2="95" y2="104" stroke="var(--muted)" stroke-width="1.5"/>')
    o.append('<text class="small" x="102" y="92">from elsewhere: a text edit, undo, a collaborator, a reload</text>')
    o.append(box(10, 104, 170, 48, "compare hashes", "the index’s tag, the model’s"))
    o.append(arrow(180, 128, 250, 128, "equal"))
    o.append(box(250, 104, 210, 48, "keep the index", "", tint("var(--good)")))
    o.append(f'<line x1="95" y1="152" x2="95" y2="188" stroke="var(--muted)" stroke-width="1.5"/>')
    o.append('<text class="small" x="102" y="176">different</text>')
    o.append(box(10, 188, 170, 48, "diff the models", "into operations, if it can"))
    o.append(arrow(180, 212, 250, 212, "small diff"))
    o.append(box(250, 188, 210, 48, "replay them on the index", "O(k log n) for k operations", tint("var(--good)")))
    o.append(arrow(460, 212, 520, 212, "too large", -8))
    o.append(box(520, 188, 200, 48, "rebuild the index", "O(n log n), as on load", tint("var(--warn)")))
    return ('<svg class="fig" viewBox="0 0 730 250" role="img" aria-label="Keeping the index right: an action updates it and tags it with the model’s hash; a change from elsewhere is checked by hash, then replayed as operations if the models’ difference is small, else the index is rebuilt">'
            + "".join(o) + "</svg>")
FIG2 = fig2()


# ---- section 9, pinball (^ticket(994), PR #3010)
PIN_RUNS = [  # compiled ms per run, four runs each of `cli jit --views` (CLI, Node, two cores), with its interpreter ratio, 2026-12-07, commit 1845c81fcd
    ("Pinball (state in the AST)", [(3.40, 59), (3.12, 59), (3.18, 65), (3.24, 60)]),
    ("Pinball, State Aside", [(3.89, 47), (2.97, 64), (3.06, 61), (3.48, 53)])]
def _rng(xs): return f"{min(xs):.1f}–{max(xs):.1f}" if max(xs) - min(xs) >= 0.05 else f"{xs[0]:.1f}"
PIN_TABLE = ('<div class="wrap"><table class="nums"><thead><tr><th class="l">slide</th><th>compiled run, ms</th><th>interpreted run, ms</th><th>ratio</th></tr></thead><tbody>'
    + "".join(f'<tr><td class="l">{n}</td><td>{_rng([c for c, _ in rs])}</td><td>{min(c * r for c, r in rs):.0f}–{max(c * r for c, r in rs):.0f}</td><td>{min(r for _, r in rs)}–{max(r for _, r in rs)}×</td></tr>' for n, rs in PIN_RUNS) + '</tbody></table></div>')
PIN_IMG = '<img src="img/pinball-aside.png" alt="The pinball slide in Firefox: the table mid-game, score 5530, two balls left, a strike drawn beside the ball, the hold buttons below, and the frame meter at 50 fps with tall red bars at regular intervals" style="max-width: 100%">' if os.path.exists(os.path.join(HERE, "img", "pinball-aside.png")) else '<p><i>(screenshot to come)</i></p>'
PIN_BROWSER = '<li><b>In the browser</b>, the matrix of JIT on and off for view and update, against state in the AST and aside, is next: frames per second from the page’s meter, ^ticket(994).</li>'
TABLE_LABELS = ["Pinball in the browser, nine ways: where the state lives, and whether the view and the update are compiled. Ten seconds of play each, frames driven by a 16 ms timer; update and view per tick from the aside store’s counters.",
                "Pinball’s two slides, the whole run with both livelits’ views, compiled by hazel-jit and interpreted: the range over four runs each (CLI).",
                "Pinball against Gnome Dig, compiled: the state aside, or in the text, its ticks committed or not."]

PIN_MATRIX = json.load(open(os.path.join(HERE, "data", "pinball-matrix.json")))["rows"]
def _ms(x): return "–" if x is None else (f"{x:.1f}" if x < 100 else f"{x:.0f}")
PIN_MATRIX_TABLE = ('<div class="wrap"><table class="nums"><thead><tr><th class="l">state</th><th class="l">view</th><th class="l">update</th><th>fps</th><th>frame, median ms</th><th>95th</th><th>longest</th><th>frames over 50 ms</th><th>update, ms</th><th>view, ms</th></tr></thead><tbody>'
    + "".join(f'<tr><td class="l">{st}</td><td class="l">{v}</td><td class="l">{u}</td><td>{fps:.1f}</td><td>{_ms(p50)}</td><td>{_ms(p95)}</td><td>{_ms(mx)}</td><td>{o50}</td><td>{_ms(um)}</td><td>{_ms(vm)}</td></tr>'
              for st, v, u, fps, p50, p95, mx, o50, um, vm, _b in PIN_MATRIX) + '</tbody></table></div>')

# ---- Figure 4: where a tick goes, and a checkpoint
def fig4():
    tint = lambda c: f"color-mix(in srgb, {c} 14%, var(--paper))"
    o = []
    o.append('<text class="small" x="10" y="20" font-weight="600">State in the AST: each tick committed</text>')
    o.append(box(10, 30, 120, 44, "tick", "60 a second"))
    o.append(arrow(130, 52, 170, 52))
    o.append(box(170, 30, 130, 44, "update", "the new model"))
    o.append(arrow(300, 52, 340, 52))
    o.append(box(340, 30, 160, 44, "the use’s text", "rewritten", tint("var(--warn)")))
    o.append(arrow(500, 52, 540, 52))
    o.append(box(540, 30, 240, 44, "the program", "checked, run, drawn again", tint("var(--warn)")))
    o.append('<text class="small" x="10" y="106" font-weight="600">State aside: a tick touches only the store and the one use</text>')
    o.append(box(10, 116, 120, 44, "tick", "60 a second"))
    o.append(arrow(130, 138, 170, 138))
    o.append(box(170, 116, 130, 44, "update", "0.1 ms, compiled"))
    o.append(arrow(300, 138, 340, 138))
    o.append(box(340, 116, 160, 44, "the store", "under the key", tint("var(--good)")))
    o.append(arrow(500, 138, 540, 138))
    o.append(box(540, 116, 240, 44, "this use’s view", "0.7 ms, compiled", tint("var(--good)")))
    o.append('<text class="small" x="10" y="192" font-weight="600">A checkpoint, as often as a query asks (score(2.): every 2 s)</text>')
    o.append(box(10, 202, 120, 44, "the store", "the state now"))
    o.append(arrow(130, 224, 340, 224, "given to its parameter", -8))
    o.append(box(340, 202, 160, 44, "compiled run", "2–3 ms, text untouched", tint("var(--good)")))
    o.append(arrow(500, 224, 540, 224))
    o.append(box(540, 202, 240, 44, "every livelit’s view", "the history table’s too", tint("var(--good)")))
    return ('<svg class="fig" viewBox="0 0 790 256" role="img" aria-label="Where a tick goes. In the AST, each tick rewrites the use’s text, and the program is checked, run and drawn again. Aside, a tick updates the store and redraws one use. A checkpoint gives the store’s state to the slide’s compiled run, which answers every livelit’s view without touching the text.">'
            + "".join(o) + "</svg>")
FIG4 = fig4()

SKETCH = """// a table livelit, its index beside its model (a sketch, in hazel-jit's runtime, JavaScript)
const table = {
  model: rows,                                    // in the AST: the livelit's model, the source of truth
  index: {                                        // beside it: derived from the model, maintained, never in the AST
    byPrice: Treap.from(rows, r => r.price),       //   a sorted view, as Fumola's Treap.fumola keeps one
    sums: GroupSums.from(rows, r => r.category),   //   a maintained aggregate
    at: hashOf(rows),                              //   the hash of the model this index matches
  },
  update(action) {                                // an action says what changed: the operations an index wants
    switch (action.kind) {
      case "delete": this.index.byPrice.delete(action.row); this.index.sums.sub(action.row); break;
      case "insert": this.index.byPrice.insert(action.row); this.index.sums.add(action.row); break;
    }
    this.model = apply(this.model, action);
    this.index.at = hashOf(this.model);           // a Merkle hash: O(log n) to bring up to date, not a rehash of n
  },
};
// what the livelit expands to: a Seq whose queries the index answers
//   Seq.sort(xs)          the index's own order: a walk, no sort run
//   Seq.range(xs, a, b)   a split of the index: O(log n)
//   Seq.sumBy(xs, k)      the maintained sum for k: O(1)"""

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 086 · livelits · 2026-12-07, revised {updated} MST · <span class="wip">work in progress</span> · after <a href="{R85}">report 085</a></p>
<h1>{TITLE}</h1>
<p class="sub">Matthew, 2026-12-07, reading ^report(85): how livelits “could also take advantage of database-style aux data that isn’t in the AST, or the Hazel’s evaluation, per se” (^ticket(993)); then pinball, built that way (^ticket(994)).</p>
<p class="main-idea"><b>The main idea.</b> A livelit owns its edits, so it can keep its state and its indexes beside the AST and update them per action. <b>The program reaches them by asking: a query, at the granularity it asks for, answered by a step of the compiled run, never by rewriting the text.</b></p>
<ul class="findings">
<li><b>Indexes, by design.</b> An action is an operation an index takes: a treap deletes any of 1,000 elements in about {TREAP_DEL_1K[1]} writes, where a re-sort changes {RESORT_ROOT_1K} nodes (sections 1 to 8, ^report(85)).</li>
<li><b>Pinball, built.</b> State aside and compiled: 58.9 fps, no frame over 21 ms; every tick committed to the text: 42.1 fps (section 9.5).</li>
<li><b>Queries are cheap.</b> A checkpoint as a compiled step costs 2 to 7 ms; as a text edit it cost 210 to 290 ms (section 9.2).</li>
<li><b>Compiled, both halves.</b> An interpreted view or update drops the game to 1 to 3 fps (Table 1).</li>
<li><b>A bigger state presses harder.</b> Gnome Dig with its roots, aside: 57.1 fps; every tick committed to the text: 17 s a frame (section 9.6).</li>
<li><b>Zone clicks are a redraw now.</b> The table keeps its zone aside and takes its rows, a splice, from each run: one 92 ms frame, where it edited the text and took 775 ms (section 9.4). Still open: comments with a quote across a line hang the statics (hazelgrove/hazel#3017).</li>
</ul>
<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#problem">A user’s sort after a live edit</a>: it is the re-sorting problem, and what that costs.</li>
<li><a href="#own">Livelits own their edits</a>: an action is an operation, so a maintained structure fits.</li>
<li><a href="#examples">Three livelits and their indexes</a>: a table, a plot, and Gnome world’s map.</li>
<li><a href="#where">Where the index lives, and keeping it right</a>: beside the model, tagged with its hash.</li>
<li><a href="#undo">Undo and versions</a>: persistent names make every version an old root.</li>
<li><a href="#queries">How a program reaches the index</a>: a Seq whose queries the index answers.</li>
<li><a href="#history">History is allowed here</a>: an index may depend on its history, as a re-sort’s state may not.</li>
<li><a href="#routes">Two routes, with ^report(85)</a>: sticky ancestors inside the DCG, indexes outside evaluation.</li>
<li><a href="#pinball">Pinball and Gnome Dig, built</a>: livelits whose state lives aside, a dataset and a table that queries it, three costs fixed, and the comparisons.</li>
<li><a href="#next">What next</a>: the experiments, in order.</li>
<li><a href="#conclusion">Conclusion</a>: livelits as the place for state and indexes beside the program.</li>
<li><a href="#method">How this was made</a>.</li>
</ol>

<h2 id="problem">1. A user’s sort after a live edit</h2>
<p><b>When a program sorts a livelit’s list and the list is edited live, Hazel runs the sort again: today in full, and with a graph of demanded computation, as a repair whose cost is at least the distance between the old run’s trace and the new one’s. ^report(85) measured that distance in Fumola: small for most edits, but {RESORT_ROOT_1K} nodes of about 18,000 to 29,000 when the edit reaches the top of the sort’s division, at 1,000 elements, in every sort tried.</b></p>
<ul>
<li><b>Today.</b> Hazel’s evaluator re-evaluates the program after an edit; a sort over the list is run again over every element.</li>
<li><b>With a DCG.</b> Hazel has none yet; with one, the sort would be repaired, reusing the steps whose inputs did not change. ^report(85) sections <a href="{R85}#fumola">6¾</a> and <a href="{R85}#two">8</a> say what that buys: removals at positions chosen without regard to the hash cost about as much at 1,000 elements as at 100, but a removal that moves the top of the division changes a fraction of n, because the sort’s trace does.</li>
<li><b>The alternative.</b> Maintaining a sorted structure instead of sorting again, a different problem, with a cost floor set by the structure rather than by a trace (<a href="{R85}#two">^report(85), section 8</a>). The question for Hazel is who could maintain one. Livelits can.</li>
</ul>

<h2 id="own">2. Livelits own their edits</h2>
<p><b>A livelit’s model changes through its own actions, and an action says what changed: “add a row”, “delete this point”, “drag this bar”. Those are the operations a maintained structure takes (insert, delete), so a livelit can keep one beside its model and update it per action in O(log n), where the evaluator, seeing only that the AST changed, would run the user’s code again.</b></p>
<figure>{FIG1}
<figcaption>Figure 1. Two paths from an edit to a sorted view. Above: through the AST and evaluation, which runs the user’s sort again (or, with a DCG, repairs it at the cost of the trace’s difference). Below: a livelit’s action updates its model, which stays in the AST as the source of truth, and an index beside it; the sorted view is then a query of the index.</figcaption></figure>
<ul>
<li><b>An action is an operation.</b> In model–view–update terms, a livelit’s update takes a message and a model to a new model. The message is the edit, named: it is what a database’s insert or delete statement is. The evaluator never sees the message, only its effect on the AST.</li>
<li><b>Maintenance needs the operation, not the difference.</b> A maintained treap deletes an element along one path and rejoins two spines: in Fumola, at 1,000 elements, about {TREAP_DEL_1K[0]} node reads and {TREAP_DEL_1K[1]} writes on average, and {TREAP_ROOT_1K[0]} and {TREAP_ROOT_1K[1]} for the root (<a href="{R85}#two">^report(85), section 8</a>). Given only the old and new lists, it would first have to find what changed.</li>
<li><b>Outside the AST and outside evaluation.</b> The index is derived data: the model can rebuild it, so it need not be saved, and it is no part of the program’s meaning. That is what lets it be a structure the language does not have (a treap, a spatial grid) and an update the language does not run.</li>
</ul>

<h2 id="examples">3. Three livelits and their indexes</h2>
<p><b>A table livelit would keep a sorted index per column it is sorted by, sums and counts per group, and a search index; a plot or canvas livelit a spatial index for hit-testing and dragging; Gnome world, as a livelit, its map in content-defined chunks and an index of where things are. In each, an action is one or a few index operations, and a redraw is a query.</b></p>
<ul>
<li><b>A table.</b> Deleting a row is a delete in each sorted index and a subtraction in each group’s sums. Sorting by another column builds that column’s index once, O(n log n), and keeps it after. Filtering is a range query: a split of the index, O(log n), then a walk of what it returns.</li>
<li><b>A plot or canvas.</b> Moving a point is a delete and an insert in a spatial index (a grid, or a treap by one coordinate with ranges by the other); which point the pointer is over is a query, not a scan of every point each frame.</li>
<li><b>Gnome world’s map.</b> The tiles in chunks whose boundaries the contents choose, the arrays at the leaves of ^report(85) <a href="{R85}#arrays">section 2</a>, so an edit to a tile copies one chunk; and an index of what stands where, which the game’s own actions (dig, place, walk) keep, instead of a search each frame. Gnome world’s glue does such bookkeeping in JavaScript today (^report(84)); as a livelit it would be the livelit’s index.</li>
</ul>

<h2 id="where">4. Where the index lives, and keeping it right</h2>
<p><b>Beside the model, keyed by the livelit’s instance, and tagged with the hash of the model it matches. An action updates both; any other change to the model (a text edit of its expression, undo, a collaborator’s edit, a reload) is caught by the hash, and then replayed as operations when the models’ difference is small, or rebuilt from the model when it is not.</b></p>
<figure>{FIG2}
<figcaption>Figure 2. Keeping the index right. The model stays the source of truth; the index carries the hash of the model it was built for. An action keeps them in step. A change from elsewhere is noticed when the hashes differ, and is replayed as operations if the difference is small (O(k log n) for k operations), else the index is rebuilt (O(n log n), as on load).</figcaption></figure>
<ul>
<li><b>Two sources of truth is the danger.</b> The model is the truth and the index is a cache of something computed from it. The hash is what makes the cache safe: Hazel’s values have structural, Merkle-style hashes (#2673, #2661), cheap to bring up to date after an edit, so the check is a comparison, not a recomputation.</li>
<li><b>Edits that bypass the livelit.</b> The model is an expression in the program, so it can be edited as text, undone, or changed by a collaborator, and none of those go through the livelit’s actions. A diff of the old and new models into operations, which is what the index needs, is cheap when the change is small and local, as most are; a rebuild is the fallback, and costs what loading the program costs.</li>
<li><b>Not saved.</b> Since the model rebuilds it, the index need not be stored with the program; a cache of it across sessions is an optimization, keyed by the model’s hash.</li>
</ul>

<h2 id="undo">5. Undo and versions</h2>
<p><b>Undo is where ^report(85)’s two namings for the maintained treap matter: named by content, as a Merkle tree, every version of the index survives, so undo returns to an old root at no cost; named by element, one cell each, versions are overwritten, so undo needs the inverse operation. Persistence costs about {TREAP_DEL_1K_CONTENT} writes per delete at 1,000 elements against {TREAP_DEL_1K[1]}.</b></p>
<ul>
<li><b>Persistent, by content.</b> A delete renames the path above the change, so the old root still names the old tree, and the two share every subtree the delete did not touch. Undo, redo and a history slider are then pointers to roots. The same hashes can serve as the model’s and the index’s tags.</li>
<li><b>Overwritten, by element.</b> Fewer writes, and the structure is a set of cells; undo replays the action’s inverse, which an MVU livelit can derive from the action (an insert undoes a delete), O(log n) again.</li>
<li><b>Which to choose</b> depends on whether the livelit offers history (a slider over past states, a diff view): then persistence pays for itself.</li>
</ul>

<h2 id="queries">6. How a program reaches the index</h2>
<p><b>If a livelit expands to a plain list and the user’s code sorts it, Hazel sorts again after every action, and the index is wasted. If it expands to a Seq whose operations the index answers, then <code>Seq.sort</code>, <code>Seq.range</code> and an aggregate are queries: the program asks, and the store answers from what it maintains, as a database answers a query from an index rather than by scanning the table.</b></p>
{pre(SKETCH)}
<ul>
<li><b>A value that carries its index.</b> The expansion is a Seq value (the builtin sequence type ^report(85) sketches in <a href="{R85}#ops">section 4</a>) whose representation includes the index. Its operations are builtins, so they run in the runtime, not as Hazel code over a list.</li>
<li><b>The meaning stays the program’s.</b> <code>Seq.sort(xs)</code> means what sorting the list means; the index only answers it faster. A Seq built any other way (a literal, a map over another) has no index and is sorted the ordinary way.</li>
<li><b>The evaluator need not change.</b> This works without a DCG: the expensive part (keeping the order) happens in the livelit’s update, and evaluation calls a builtin that reads it. With a DCG later, the builtin’s result is one value the trace reuses.</li>
</ul>

<h2 id="history">7. History is allowed here</h2>
<p><b>A re-sort must reproduce a run from scratch, so every structure in its trace must be canonical, and ^report(85)’s <a href="{R85}#balanced">section 7</a> shows what that costs: a power of n for a deterministic canonical shape, or O(log n) only in expectation, with a hash. An index is maintained, never rebuilt to match a run from scratch, so it may depend on its history: an AVL or red-black tree gives a deterministic O(log n) worst case per action.</b></p>
<ul>
<li><b>Answers, not shapes.</b> What a rebuild must reproduce is the index’s answers (the same order, the same sums), not its shape. So a rebuild after a missed edit can build any balanced tree.</li>
<li><b>Except when the index is shared.</b> If two clients compare indexes by hash (a collaborator’s, a cache), the shape must be canonical again, and a treap with a hash is the choice, with its bounds in expectation.</li>
</ul>

<h2 id="routes">8. Two routes, with ^report(85)</h2>
<p><b>^report(85) found two ways to keep a sorted view cheap under edits. Inside the graph of demanded computation, sticky ancestors make the input’s structure keep its top when elements are removed, so a re-sort’s trace changes little (<a href="{R85}#sticky">section 9</a>). Outside evaluation, a livelit’s index does the maintenance where the edit is known. Hazel can have both: livelits keep their indexes now, and a DCG-based evaluator later reuses traces for the user’s own code.</b></p>
<ul>
<li><b>Sticky ancestors</b> keep everything in the DCG and in trace stability, and admit only the history of which high-level elements have come and gone. They help any code over the sequence, not only code a livelit wrote.</li>
<li><b>Indexes</b> need the edit as an operation, which only the code that made it has: the livelit. They help the views and queries the livelit offers, at a structure’s cost rather than a trace’s.</li>
<li><b>Measured</b> on the Fumola side in ^report(85): the re-sorts in sections <a href="{R85}#fumola">6¾</a> and <a href="{R85}#repair">10</a>, the maintained treap in <a href="{R85}#two">section 8</a>.</li>
</ul>

<h2 id="pinball">9. Pinball, built</h2>
<p><b>The first livelit built on these lines is a game: pinball, from hazeljs-examples, as a user-defined livelit on PR #3010 (^ticket(994)). Its state can live in the program text or aside, in a store beside the AST under a key the text names. Aside and compiled, it plays at the frame clock’s ceiling, 58.9 fps with no frame over 21 ms, against 42.1 fps when every tick is committed to the text. Its expansion is a query, the current game and every finished game, and a second livelit, a table with a time-zone switch, reads that dataset. Measuring it found three costs, each now fixed, and showed that both halves must be compiled: either one interpreted drops the game to 1 to 3 fps.</b></p>
<figure>{PIN_IMG}
<figcaption>Figure 3. The slide <i>Livelits / Pinball, State Aside</i> in Matthew’s Firefox, build 1845c81, mid-game: a strike drawn beside the ball, the hold buttons under the table, and the page’s frame meter. Its tall red bars, at regular intervals, are the checkpoints of that build, each written into the text (section 9.4); this build had not yet fixed them.</figcaption></figure>

<h3 id="pin-play">9.1 Making it playable</h3>
<ul>
<li><b>The rules and the glue, both Hazel.</b> The slide holds pinball’s rules from hazeljs-examples (ten boards as data, one 1/60 s step of the game) as members of a user-defined livelit <code>^pinball</code>, and what the page’s JavaScript did around them, written in Hazel too: the table drawn as SVG, a tick each animation frame, the flipper and plunger keys.</li>
<li><b>A <code>subs</code> member</b> (<code>Model -> Sub.T</code>, as model–view–update apps have) subscribes the livelit to animation frames, through a new <code>Sub.animation_frame_clock</code> that gives the wall-clock time (for the dataset’s dates), and to window resizes. A subscription ends when its use has been off the page for 3 s; two earlier rules stopped the ticks after one or two frames.</li>
<li><b>Controls.</b> Hold buttons under the table (flip, launch, flip), and keys on the focused table: Left or Z, Right or /, Down held to pull the plunger. Matthew: “pressing down doesn’t work well, because the page scrolls”. A livelit’s key handler now stops the browser’s default for keys that scroll the page (arrows, space, page up and down, home, end), outside text fields, in the compiled and interpreted paths alike.</li>
<li><b>Drawn as played.</b> The aside view is cached by a version, which a tick must bump, or the game showed only when something else redrew. Tunnels: the ball vanished along a link between two holes; the links and the ball along them are drawn now. Matthew asked for a visual effect for a collision, since Hazel has no sound yet: a strike, a fan of seven lines from the point of contact, fading over a third of a second (its opacity printed with <code>string_of_float</code>, cherry-picked into this branch’s hazel-jit).</li>
<li><b>Fitting the window.</b> The table is sized by CSS to the window’s height (400 to 1,000 px, aspect 3:5), in a block whose shape is the literal <code>Block(80, 40)</code>: a shape computed from the model fell back to an inline one, a row high.</li>
</ul>

<h3 id="pin-aside">9.2 The state, aside</h3>
<figure>{FIG4}
<figcaption>Figure 4. Where a tick goes, and a checkpoint. Committed to the text, every tick rewrites the use and the program is checked, run and drawn again. Aside, a tick updates the store and redraws its one use. A checkpoint gives the store’s state to the slide’s compiled run, as a parameter, and every livelit’s view is answered again; the text is not touched.</figcaption></figure>
<ul>
<li><b>Two places for the state.</b> In the AST, each tick commits the new model to the use’s text, as any livelit action does. Aside, the use’s text holds <code>aside(key, snapshot)</code>, whose value is the snapshot: the store keeps the live model under the key, and a tick updates only the store and redraws the one use.</li>
<li><b>A query sets how often the program sees the state.</b> The expansion is <code>Float -> (current = …, history = …)</code>, and its argument is the asker’s granularity in seconds: <code>let q = score(2.)</code> asks for a state no more than 2 seconds old. The editor finds the shortest period any use of the score asks for, and at that period makes a checkpoint.</li>
<li><b>A checkpoint is a step of the compiled run.</b> <code>aside(key, literal)</code> counts as a literal model to hazel-jit, so the aside use’s model is a parameter of the slide’s compiled run, and a checkpoint runs the slide once more with the store’s state given to it, in JavaScript as the store holds it: 2.1 to 3.4 ms on a local build, 3.6 to 6.5 ms on the deployed one. Only when that run cannot be used (compiled views off, a run that failed) is the snapshot written into the text.</li>
</ul>

<h3 id="pin-data">9.3 The dataset, and a table that reads it</h3>
<ul>
<li><b>The dataset.</b> The model keeps a log: each finished game’s start (wall-clock milliseconds, UTC), board, seconds played and score. <code>q.history</code> is that log, a plain list the rest of the program may sort or filter.</li>
<li><b>A second livelit reads it.</b> <code>^history</code> takes the rows as a splice, <code>(q.history)</code>, client code it reads with <code>eval_splice</code>: a use’s model is otherwise closed, so a parameter naming <code>q</code> was refused. Its own model is a zone, chosen by four buttons, one pressed at a time: Cambridge UK (Cyrus), Ann Arbor (the lab), Boulder (Matthew), California (Andrew). The zone is view-level state: it changes how dates are printed, never the data, which stays UTC.</li>
<li><b>Dates in Hazel.</b> The calendar is Howard Hinnant’s day-number arithmetic, in Int; summer time is computed from it (UK: the last Sundays of March and October at 01:00 UTC; US: the second Sunday of March to the first of November at 2:00 local). Checked against Python’s zone database at the minute before and after each 2026 change, in all four zones: 32 dates of 32 agree.</li>
<li><b>Through the checkpoint.</b> The compiled run answers both livelits’ views, so a checkpoint redraws the table from it (22 draws from the run in one check, none on the interpreter after the first run).</li>
</ul>

<h3 id="pin-costs">9.4 Three costs that measuring found</h3>
<ul>
<li><b>Checkpoints written as text: 210 to 290 ms every 2 s.</b> Matthew: “those spikes seem like regular intervals, not just my flipper”. A press costs under 1 ms; the long frames were each checkpoint, which wrote <code>aside(key, snapshot)</code> into the text, so the 670-line slide was parsed, checked and run again. It cost far more than a committed tick in the AST slide (24 ms frames, Table 1), likely because <code>aside(…)</code> was not a literal model then, so the program was no longer “the same but for its models” and hazel-jit compiled the whole slide again. Now a step of the compiled run, 2 to 7 ms.</li>
<li><b>The shape, evaluated twice a second: 130 to 420 ms each.</b> The editor’s timeline put the aside slide’s remaining long frames (21 in 10 s) in one place, the projectors’ shapes: a hook evaluated the whole pinball definition, about 150,000 nodes, to read its <code>shape</code> member, at most every 500 ms. It is read once per definition now; the aside slide went from 48.5 fps, 21 frames over 50 ms, to 58.9 fps and none.</li>
<li><b>Floats came back as Ints.</b> Matthew: “I got to game over, but the table never updated”. Carried back from JavaScript, each whole Float became an Int (<code>board = 0</code>, <code>started = 1796675239265</code>), as the compiled definition keeps no type members to read the numbers by, and the snapshot written into the text gave the program two type errors. A user livelit’s entry now carries its type members, and the state comes back with all 21 of its numbers Floats; the text fallback refuses to write a state whose types it cannot read.</li>
<li><b>A zone click blanked the table, then froze the page.</b> Played to the end on the deployed build, the game’s row appeared in the table (in Boulder, 13:38 MST; in Ann Arbor, 15:38 EST), but each zone click emptied it for about 4 s: choosing a zone changes <code>^history</code>’s model in the text, the program runs again, and that run takes the game from the text, its first state, until the next checkpoint. A checkpoint now also comes at the first tick after the program changes: blank for under a second. The freeze remains: <code>^history</code>’s model holds a splice, so it is no model literal and not a parameter of the compiled run, and a new zone is a new program, compiled again, about 1 s to JavaScript on the laptop. Either hazel-jit takes a model’s literal fields as parameters around its splices, or the zone, view-level state, is kept aside too. <b>Done the second way</b> (commit b30d7ff256): the use is written <code>^history(aside(key, (zone = Boulder, rows = (q.history))))</code>; its splices read as written bare, the compiled run samples such a model, and the state aside takes its splices from the latest run and keeps the zone. A click is one 92 ms frame, where editing the text took 775; two games made two rows, California re-dated them in PST, and a third game’s row arrived with the zone kept.</li>
</ul>

<h3 id="pin-matrix">9.5 The comparison</h3>
{PIN_MATRIX_TABLE}
<ul>
<li><b>Both halves compiled, or the game does not run.</b> An interpreted update takes 140 to 235 ms a tick, and an interpreted view path 400 to 900 ms a frame: 1 to 3 fps either way, whatever holds the state. Interpreted, the game’s own view is 9 ms (aside, update compiled), so most of that view path’s time is elsewhere in the page, not yet traced.</li>
<li><b>Aside beats the text by a frame’s work.</b> Compiled, the aside slide runs at the timer’s ceiling, 58.9 fps, its frames 17 ms apart with 9 ms of callbacks; committing every tick to the text, frames are 24 ms apart (42.1 fps), none over 50 ms. Pinball’s model is small, so its write-back is cheap; a larger state, Gnome world’s, would pay for printing and rechecking it each tick.</li>
<li><b>Ticks kept transient</b> (the AST slide’s default: each tick drawn, not committed) ran at 37.3 fps with 6 frames over 50 ms, slower than committing; not yet explained.</li>
<li><b>The whole slide’s run, in the CLI</b> (Table 2): 3.0 to 3.9 ms compiled for either slide, against about 200 ms interpreted; the two slides’ difference there is noise, as that run is the program once, with each game’s first state.</li>
</ul>
{PIN_TABLE}

<h3 id="dig">9.6 Gnome Dig: a bigger state</h3>
<p><b>Gnome Dig, a one-screen game with a state of 224 cells and its boulders, ghosts and animals, shows what pinball’s small state hid: committing every tick to the text drops it to 1.8 fps, each frame 545 ms of work, where its state aside plays at 55.7 fps with 7.1 ms. With its roots, ~106,000 numbers of drawing in the model, aside plays at 57.1 fps and committed takes 17 s a frame.</b> Matthew: Gnome Dig “will still start to press on the difference between aside and AST” (^ticket(998), the same PR, #3010).</p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">game</th><th class="l">state</th><th>fps</th><th>frame, median ms</th><th>work a frame, ms</th></tr></thead><tbody>
<tr><td class="l">pinball</td><td class="l">aside</td><td>58.9</td><td>17.0</td><td>9.1</td></tr>
<tr><td class="l">pinball</td><td class="l">AST, each tick committed</td><td>42.1</td><td>24.1</td><td>8.1</td></tr>
<tr><td class="l">Gnome Dig</td><td class="l">aside</td><td>55.7</td><td>17.1</td><td>7.1</td></tr>
<tr><td class="l">Gnome Dig</td><td class="l">AST, ticks transient</td><td>31.7</td><td>30.9</td><td>24.3</td></tr>
<tr><td class="l">Gnome Dig</td><td class="l">AST, each tick committed</td><td>1.8</td><td>555.9</td><td>544.7</td></tr>
<tr><td class="l">Gnome Dig, with its roots and shafts, before the fix</td><td class="l">aside</td><td>28.1</td><td>33.6</td><td>11.7</td></tr>
<tr><td class="l">Gnome Dig, with its roots and shafts</td><td class="l">aside</td><td>57.1</td><td>16.3</td><td>5.7</td></tr>
<tr><td class="l">Gnome Dig, with its roots and shafts</td><td class="l">AST, each tick committed</td><td>0.06</td><td>17,339</td><td>17,314</td></tr>
</tbody></table></div>
<ul>
<li><b>Built the way pinball was.</b> Dig’s Hazel rules are the livelit’s members, and its page’s part is Hazel too: a tick each frame, the keys, the drawing. The drawing is a list of canvas calls on one <code>&lt;hazel-canvas&gt;</code>: the ground, gems, boulders and ghosts by the slide, and the gnome by Gnome world’s own Hazel drawing, made pure (each drawing function takes the numbers written so far and returns them with its own; #3010 has no actions to write a buffer with).</li>
<li><b>The state’s size is the cost.</b> A committed tick writes the model into the use’s text and the editor reads it back: pinball’s model is a few dozen numbers, Dig’s a 224-cell list and more, and its frame goes from 24 ms to 556 ms. Aside, neither game’s size matters to the frame.</li>
<li><b>The roots cost little per frame once they are made only when the ground changes.</b> Matthew asked for Dig’s roots, “including the layered effect post-dig, where roots remain in foreground”, and its sunlight shafts. Level 1’s scene has 2,685 roots, about 106,000 numbers of drawing in two layers, kept in the model and made again when the ground’s signature changes. At first that was every tick, 28.1 fps: Dig’s step gives the boulders back in reverse order, and the signature weighed their order. Summed in any order, the layers are made only on a dig, and Dig with its roots plays at 57.1 fps, 5.7 ms of work a frame (commit de5dcfe333). Committed to the text instead, the same model makes one frame take 17 s.</li>
<li><b>Found on the way.</b> The command palette re-bound every hotkey at each page view, each animation frame (about 2.5 ms); it now does so only when its entries change. The compiled code was invisible to the browser’s sampling profiler until it got a script name (<code>hazel-jit-N.js</code>); the profiler still shows it as idle, so the cause was found by a readout of the signature on the page.</li>
<li><b>Measured</b> locally, compiled, 10 s each after 15 s of loading (commit 291f0688b8); pinball’s rows from Table 1. Those rows had frames on a timer that waited 16 ms after each frame’s work; the last two rows use a timer that starts a frame every 16.7 ms when the work fits, as the screen would (commit de5dcfe333), 5 s each. The AST row with roots is one frame: the page did not finish a second in 45 s.</li>
</ul>

<h3 id="pin-means">9.7 What it says for livelits with indexes</h3>
<ul>
<li><b>State beside the AST works.</b> A livelit can keep its live state outside the text, update it per action at the speed of compiled code, and draw only itself, as sections 2 and 4 propose for an index.</li>
<li><b>The program sees it by asking.</b> A query’s granularity decides how stale the program’s view of the state may be, and a checkpoint is cheap when it is a step of the compiled run with a new parameter, not an edit. That is section 6’s query, with time as its argument.</li>
<li><b>The text stays the source of truth only at checkpoints.</b> Between them the store is ahead of the text. Section 4’s hash check is what would keep the two honest when the text is edited by hand, and section 5’s persistent versions what an undo of a game would need; neither is built.</li>
</ul>

<h2 id="next">10. What next</h2>
<ol>
<li><b>A table livelit with an index, in JavaScript first.</b> In hazeljs-examples, a table of 1,000 to 100,000 rows sorted by a column, with a treap index updated per action, against sorting again after each action: time per action and per redraw.</li>
<li><b>The hash check.</b> Edit the model as text and by undo; measure how often the models’ diff is small enough to replay, and what a rebuild costs.</li>
<li><b>A Seq backed by an index, in hazel-jit’s runtime.</b> A builtin Seq whose sort, range and sum read an index when the value has one; a program over a livelit’s rows, timed with and without.</li>
<li><b>Undo by persistent roots.</b> The content-named treap of ^report(85) as the index; undo and a history slider as root pointers; the extra writes against the saved replays.</li>
<li><b>Pinball’s loose ends.</b> The interpreted view path’s 400 to 900 ms; the transient ticks’ long frames; the same nine runs in Firefox (<code>?frames=timer</code>, then <code>hazelFrames.report()</code>); a game’s undo by persistent versions.</li>
<li><b>In Hazel’s livelits.</b> On the livelits branches (#2597, #2635), where a livelit’s model, actions and expansion already are: which of them can carry an index, and where the runtime would keep it.</li>
</ol>

<h2 id="conclusion">11. Conclusion</h2>
<p><b>Livelits can be where Hazel keeps what a database keeps: state and indexes beside the program, updated per action at compiled speed, and offered to the program as queries whose answers it asks for at a granularity of its choosing.</b> Pinball shows the first half working at the frame rate of the page: its state never round-trips through the text, and the program sees it through a 2 to 7 ms step of the compiled run. What it does not yet show is the second half at scale: an index (a sorted view, an aggregate) maintained per action and reached by a query (sections 4 and 6), and a state large enough that writing it into the text would cost more than pinball’s does. Gnome Dig, next in the same PR (^ticket(998)), has the larger state; a table livelit with a treap index, the experiment of section 10, has the index. ^report(85) supplies the other half for code a livelit does not own: a user’s sort, run again, pays for its trace changing, and sticky ancestors and symbol-cut chunks keep that small.</p>

<h2 id="method">12. How this was made</h2>
<ul>
<li><b>Sections 1 to 8: a design, not a measurement.</b> Their numbers are ^report(85)’s, measured in Fumola: the re-sorts’ changed nodes (085/data/sweep-990.txt) and the maintained treap’s reads and writes (085/data/treap-990.txt).</li>
<li><b>Pinball</b> (section 9): PR #3010’s branch, <code>trial/994-pinball-livelit</code>. Table 1 is from a local build in the laptop’s browser pane, hidden, so frames were driven by a 16 ms timer (<code>?frames=timer</code>, index.html’s <code>hazelFrames</code>): for each configuration, 8 s of loading, a launch held 1.2 s, then 10 s measured; the aside rows on 0d21c1de81, the AST rows on 7a82a97c02 (the shape fix touches only aside uses). Update and view times per tick are the aside store’s counters (<code>hazelLivelitAside</code>); the long frames were traced with the editor’s timeline (<code>hazelBenchMarks</code>). Data: <code>086/data/pinball-matrix.json</code>.</li>
<li><b>The figures</b> are diagrams drawn by <code>086/gen086.py</code>; the code listing is a sketch of an API, not code that runs.</li>
</ul>
</main></body>'''

EXTRA = """
  pre.code { overflow-x: auto; font-size: 0.82em; }
  .tcap { margin: 1.2em 0 0.3em; font-size: 0.92em; }
  .main-idea { border-left: 4px solid var(--accent, #2563eb); padding: 0.4em 0 0.4em 0.9em; margin: 1.2em 0 0.6em; }
  ul.findings { margin-top: 0.3em; } ul.findings li { margin: 0.25em 0; }
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
_tn = [0]
def _caption(m):
    i = _tn[0]; _tn[0] += 1
    return f'<p class="tcap" id="table-{i + 1}"><b>Table {i + 1}.</b> {TABLE_LABELS[i] if i < len(TABLE_LABELS) else ""}</p>\n' + m.group(0)
body = re.sub(r'<div class="wrap"><table', _caption, body)
NUMS = dict(re.findall(r'<h2 id="(\w+)">([0-9]+)\.', body))
o0 = body.index('<ol class="outline">'); o1 = body.index('</ol>', o0)
outl = body[o0:o1].replace('<ol class="outline">', '<ol class="outline" style="list-style: none; padding-left: 0">')
outl = re.sub(r'<li><a href="#(\w+)">', lambda m: f'<li>{NUMS.get(m.group(1), "")}. <a href="#{m.group(1)}">', outl)
body = body[:o0] + outl + body[o1:]
os.makedirs(os.path.join(HERE, "img"), exist_ok=True); os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body)

# ---- thumbnail: the two paths, small
STY = ("<style>.bg { fill: #ffffff; } .t { font: 700 15px system-ui, sans-serif; fill: #1f2328; } .m { font: 9px system-ui, sans-serif; fill: #5b6470; }"
       " .b { fill: #ffffff; stroke: #d6d1c6; } .w { fill: #fdf0e1; stroke: #b45309; } .g { fill: #e3f4e8; stroke: #15803d; } .a { stroke: #5b6470; fill: none; }"
       " @media (prefers-color-scheme: dark) { .bg { fill: #16181d; } .t { fill: #e8e6e3; } .m { fill: #a2a9b3; } .b { fill: #1d2024; stroke: #5d636b; }"
       " .w { fill: #3a2a14; stroke: #fbbf24; } .g { fill: #16301f; stroke: #4ade80; } .a { stroke: #a2a9b3; } }</style>")
def tb(x, y, cls, t):
    return f'<rect class="{cls}" x="{x}" y="{y}" width="80" height="30" rx="5" stroke-width="1.5"/><text class="m" x="{x + 40}" y="{y + 19}" text-anchor="middle">{t}</text>'
thumb = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200">{STY}<rect class="bg" width="320" height="200"/>'
         '<text class="t" x="16" y="28">Livelits with indexes</text><text class="m" x="16" y="44">an action updates an index; a view queries it</text>'
         + tb(16, 70, "b", "edit") + '<path class="a" d="M96 85 h20"/>' + tb(116, 70, "b", "evaluation") + '<path class="a" d="M196 85 h20"/>' + tb(216, 70, "w", "sort again")
         + tb(16, 130, "b", "action") + '<path class="a" d="M96 145 h20"/>' + tb(116, 130, "g", "index") + '<path class="a" d="M196 145 h20"/>' + tb(216, 130, "g", "query")
         + "</svg>\n")
open(os.path.join(HERE, "img", "thumb.svg"), "w").write(thumb)
json.dump({"title": TITLE, "blurb": BLURB,
           "builds": {"none": "a design: nothing is built; the numbers quoted are ^report(85)'s, measured in Fumola (Adapton/fumola branch exp/990-balanced-split)"},
           "measures": {"changed nodes": "^report(85) section 6¾: notEqual + onlyRight of the two-run diff, one removal at the root of 1,000",
                        "treap reads / writes": "^report(85) section 8: Treap.fumola's counters per delete, mean over every position of 1,000"},
           "runs": "none new",
           "files": ["gen086.py"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 086/index.html;", updated)
