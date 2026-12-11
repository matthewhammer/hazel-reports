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
DIG_IMG = ('<div style="display: flex; gap: 0.6em; flex-wrap: wrap">'
           '<img src="img/gnome-dig-aside.png" alt="Gnome Dig level 1 at the start, drawn by Hazel on a canvas: blue sky, the gnome at the top of a shaft holding two grey boulders, bands of ground from brown to olive, blue gems, two red ghosts in dark tunnels, and thousands of thin dark-brown roots across the ground" width="560" style="max-width: 100%; flex: 1 1 280px; min-width: 0">'
           '<img src="img/gnome-dig-dug.png" alt="Gnome Dig level 2 after the Hazel robot has played: dark dug tunnels and shafts, with roots crossing in front of them, a red ghost at the top of a shaft, boulders resting in hollows" width="548" style="max-width: 100%; flex: 1 1 280px; min-width: 0">'
           '</div>')
PIN_BROWSER = '<li><b>In the browser</b>, the matrix of JIT on and off for view and update, against state in the AST and aside, is next: frames per second from the page’s meter, ^ticket(994).</li>'
TABLE_LABELS = ["The state’s size against where it lives, compiled: each game with its state aside, and with every tick committed to the text.",
                "Pinball in the browser, nine ways: where the state lives, and whether the view and the update are compiled. Ten seconds of play each, frames driven by a 16 ms timer; update and view per tick from the aside store’s counters."]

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
    o.append(box(540, 30, 240, 44, "the program", "checked, run, drawn: Dig 17 s", tint("var(--warn)")))
    o.append('<text class="small" x="10" y="106" font-weight="600">State aside: a tick touches only the store and the one use</text>')
    o.append(box(10, 116, 120, 44, "tick", "60 a second"))
    o.append(arrow(130, 138, 170, 138))
    o.append(box(170, 116, 130, 44, "update", "compiled"))
    o.append(arrow(300, 138, 340, 138))
    o.append(box(340, 116, 160, 44, "the store", "under the key", tint("var(--good)")))
    o.append(arrow(500, 138, 540, 138))
    o.append(box(540, 116, 240, 44, "this use’s view", "Dig: 5.7 ms a frame in all", tint("var(--good)")))
    o.append('<text class="small" x="10" y="192" font-weight="600">A checkpoint, as often as a query asks (score(2.): every 2 s)</text>')
    o.append(box(10, 202, 120, 44, "the store", "the state now"))
    o.append(arrow(130, 224, 340, 224, "given to its parameter", -8))
    o.append(box(340, 202, 160, 44, "compiled run", "2–7 ms, text untouched", tint("var(--good)")))
    o.append(arrow(500, 224, 540, 224))
    o.append(box(540, 202, 240, 44, "every livelit’s view", "a table reading the game’s log too", tint("var(--good)")))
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
<p class="series"><a href="../">Hazel reports</a> · report 086 · livelits · 2026-12-07, revised {updated} MST · <span class="wip">final draft</span> · after <a href="{R85}">report 085</a></p>
<h1>{TITLE}</h1>
<p class="sub">Matthew, 2026-12-07, reading ^report(85): how livelits “could also take advantage of database-style aux data that isn’t in the AST, or the Hazel’s evaluation, per se” (^ticket(993)); then pinball and Gnome Dig, built that way (^ticket(994), ^ticket(998)).</p>
<p class="main-idea"><b>Abstract.</b> Can a livelit keep its state, and indexes over it, beside the program rather than in its text? The challenge is that a livelit’s state today is a value in the AST, so every action rewrites the text and the program is checked and run again, at a cost that grows with the state. <b>Kept aside, in a store the text names, a game’s state updates at compiled speed and the program reaches it by asking, at a granularity it chooses: Gnome Dig plays at 57.1 fps with its state aside, and takes 17 s a frame with every tick committed to the text.</b></p>
<ul class="findings">
<li><b>The state’s size is the cost of the text.</b> Committed, pinball runs at 42.1 fps, Gnome Dig at 1.8, and Dig with its roots at 0.06; aside, all three run at 56 to 59 fps (Table 1).</li>
<li><b>Queries are cheap.</b> The program sees the state at checkpoints, each a 2 to 7 ms step of the compiled run, never a text edit (section 4.2).</li>
<li><b>Both halves compiled.</b> An interpreted view or update drops a game to 1 to 3 fps (Table 2).</li>
<li><b>Indexes fit the same place.</b> An action is the operation an index takes: a treap deletes any of 1,000 elements in about {TREAP_DEL_1K[1]} writes, where a re-sort changes {RESORT_ROOT_1K} nodes (section 3, ^report(85)).</li>
</ul>
<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#intro">Introduction</a>: where a livelit’s state lives, and why that matters at scale.</li>
<li><a href="#overview">Overview</a>: Gnome Dig, one tick two ways; pinball and a table that queries it.</li>
<li><a href="#design">Design: indexes beside the AST</a>: actions as operations, keeping an index right, queries.</li>
<li><a href="#impl">Implementation</a>: the store, checkpoints, splices, the games, and the costs found and fixed.</li>
<li><a href="#experiments">Experiments</a>: state size against where it lives; compiled and interpreted.</li>
<li><a href="#related">Related work</a>.</li>
<li><a href="#next">Future work</a>.</li>
<li><a href="#conclusion">Conclusion</a>.</li>
<li><a href="#method">How this was made</a>.</li>
</ol>

<h2 id="intro">1. Introduction</h2>
<p><b>A livelit is a GUI in the program: a model, a view and an update, whose model is an expression in the AST. Each action rewrites that expression, and Hazel checks and runs the program again. That is right for state the program means, and costly for state that changes sixty times a second or holds thousands of numbers.</b></p>
<ul>
<li><b>Background.</b> ^report(85) found that a sort run again after an edit pays for its trace changing, a fraction of n when the edit reaches the top of the sort’s division, while a maintained structure pays only for its update. A livelit owns its edits, so it is in a position to maintain one, if it has somewhere to keep it.</li>
<li><b>The question.</b> Matthew, reading ^report(85): could livelits keep “database-style aux data that isn’t in the AST”? This report keeps a livelit’s whole state there, aside, and measures what the text was costing.</li>
<li><b>Contributions.</b> (1) State aside: a store beside the AST under a key the text names, updated per action and drawn per use. (2) Queries: the program reads that state at a granularity it chooses, through checkpoints that are steps of the compiled run. (3) Two games built that way, pinball and Gnome Dig, and their measurement against state in the text. (4) A design for indexes kept the same way.</li>
</ul>

<h2 id="overview">2. Overview</h2>
<p><b>Gnome Dig is a one-screen game: a gnome digs through ground, gems and roots while boulders fall and ghosts follow. As a livelit, its rules are Hazel, its page’s part (the clock, the keys, the canvas drawing) is Hazel too, and its state, with the 2,685 roots of level 1 drawn into two layers, is about 106,000 numbers. Follow one tick of it two ways.</b></p>
<figure>{DIG_IMG}
<figcaption>Figure 1. The slide <i>Livelits / Gnome Dig, State Aside</i>. Left, level 1 at the start: the gnome at the top of its first shaft, two boulders in it, ghosts in their tunnels, gems, and the 2,685 roots of the level’s scene, drawn in two layers, so roots cross in front of the dug cells as they do in Dig’s own page. Right, level 2, after the robot (Dig’s own, in Hazel; the slide’s “🤖 Hazel plays” button) cleared level 1 and dug on: the roots hang in front of every dug cell. Every root is drawn by the slide’s Hazel, and the frame runs at 57.1 fps with the state aside. Compare the Livelit Playground’s <i>Tree Care</i> (2026-09): one tree grown by hand, its model written into the program text.</figcaption></figure>
<figure>{FIG4}
<figcaption>Figure 2. Where a tick goes, and a checkpoint. Committed to the text, every tick rewrites the use and the program is checked, run and drawn again. Aside, a tick updates the store and redraws its one use. A checkpoint gives the store’s state to the slide’s compiled run, as a parameter, and every livelit’s view is answered again; the text is not touched.</figcaption></figure>
<ul>
<li><b>Committed to the text.</b> The tick’s update makes a new model, the editor prints it into the use’s text, reads it back, checks and runs the program, and draws. For Dig with its roots that is one frame in 17 s.</li>
<li><b>Aside.</b> The use’s text holds <code>aside(key, snapshot)</code>. The tick’s update makes the new model in the store under the key, and only this use’s view is drawn again: 5.7 ms of work, 57.1 fps.</li>
<li><b>The program asks, or the state stays aside.</b> Dig’s expansion is the game now: score, gems left, lives, level, and whether it is over. Nothing in Dig’s slide asks for it, so no checkpoint is made: the program sees the game’s first state, and the live one never leaves the store. A program that asks gets checkpoints, where the store’s state is given to the slide’s compiled run as a parameter, 2 to 7 ms, and the text is not touched.</li>
<li><b>At a granularity it chooses.</b> Pinball, the first game built this way, makes the query explicit: its expansion is <code>Float -&gt; (current = …, history = …)</code>, whose argument is how stale an answer may be, in seconds, so <code>let q = score(2.)</code> asks for a state no more than 2 s old, and the editor checkpoints that often.</li>
<li><b>A second livelit reads the first.</b> Pinball keeps a log of finished games, <code>q.history</code>, and a second livelit, <code>^history</code>, shows it as a table with a time-zone switch. The zone is that livelit’s own state, kept aside too, and the rows are a splice it takes from each run: a zone click is one 92 ms frame.</li>
</ul>
<figure>{PIN_IMG}
<figcaption>Figure 3. The slide <i>Livelits / Pinball, State Aside</i> in Matthew’s Firefox, mid-game: a strike drawn beside the ball, the hold buttons under the table, and the page’s frame meter. This build (1845c81) still wrote each checkpoint into the text, the tall red bars at regular intervals; section 4.5 has the fix.</figcaption></figure>

<h2 id="design">3. Design: indexes beside the AST</h2>
<p><b>The store that holds a game’s state can hold an index over a livelit’s model: derived data, updated per action, checked against the model by hash, and reached by the program as queries. None of this section is built; its numbers are ^report(85)’s, measured in Fumola.</b></p>
<figure>{FIG1}
<figcaption>Figure 4. Two paths from an edit to a sorted view. Above: through the AST and evaluation, which runs the user’s sort again. Below: a livelit’s action updates its model, which stays in the AST as the source of truth, and an index beside it; the sorted view is then a query of the index.</figcaption></figure>
<ul>
<li><b>An action is an operation.</b> “Add a row”, “delete this point”: a livelit’s action names the edit, which is what a maintained structure needs. A treap deletes along one path, about {TREAP_DEL_1K[0]} reads and {TREAP_DEL_1K[1]} writes at 1,000 elements (<a href="{R85}#two">^report(85)</a>); the evaluator, seeing only a new AST, would run the user’s sort again. A table would keep a sorted index per column and sums per group; a plot a spatial index for hit-testing; Gnome world its map in content-defined chunks.</li>
<li><b>Keeping it right.</b> The model is the truth and the index a cache of it, tagged with the model’s hash (Hazel’s Merkle hashes, #2673, #2661). A change that bypasses the livelit (a text edit, undo, a collaborator, a reload) shows as a hash that differs; it is replayed as operations when the models’ difference is small, else the index is rebuilt. The index is never saved.</li>
<li><b>Undo.</b> Named by content, a persistent treap keeps every version, so undo is a pointer to an old root, at about {TREAP_DEL_1K_CONTENT} writes a delete instead of {TREAP_DEL_1K[1]}; named by element, undo replays the action’s inverse.</li>
<li><b>Queries.</b> If the livelit expands to a plain list, the user’s sort runs again after every action and the index is wasted. If it expands to a Seq whose operations the index answers, <code>Seq.sort</code>, <code>Seq.range</code> and sums are queries, as a database answers from an index; the meaning stays the program’s, and the evaluator need not change.</li>
<li><b>History is allowed.</b> A re-sort must match a run from scratch, so its structures must be canonical, at the cost <a href="{R85}#balanced">^report(85)</a> prices. An index is maintained, never rebuilt to match, so an AVL or red-black tree, shaped by its history, gives a deterministic O(log n) per action; only an index shared by hash must be canonical again.</li>
</ul>
<figure>{FIG2}
<figcaption>Figure 5. Keeping the index right. An action keeps the index and the model in step. A change from elsewhere is noticed when the hashes differ, and is replayed as operations if the difference is small (O(k log n) for k operations), else the index is rebuilt (O(n log n), as on load).</figcaption></figure>
{pre(SKETCH)}

<h2 id="impl">4. Implementation</h2>
<p><b>On PR #3010 (branch <code>trial/994-pinball-livelit</code>): user-defined livelits whose state lives in the AST or aside, a store keyed by the use, checkpoints as steps of the compiled run, splices inside an aside model, and the two games. Measuring found seven costs, each fixed.</b></p>
<h3 id="store">4.1 The store</h3>
<ul>
<li><b>Aside.</b> <code>aside(key, snapshot)</code> evaluates to its snapshot; the store keeps the live model under the key. A tick runs the compiled update into the store and redraws the one use, whose view is cached by a version the tick bumps.</li>
<li><b>Ticks.</b> A <code>subs</code> member (<code>Model -&gt; Sub.T</code>, as model–view–update apps have) subscribes the livelit to animation frames, through a new <code>Sub.animation_frame_clock</code> giving the wall-clock time, and to window resizes; a subscription ends when its use has been off the page for 3 s.</li>
</ul>
<h3 id="checkpoints">4.2 Queries and checkpoints</h3>
<ul>
<li><b>A checkpoint is a step of the compiled run.</b> <code>aside(key, literal)</code> counts as a literal model to hazel-jit, so the aside use’s model is a parameter of the slide’s compiled run. A checkpoint runs the slide again with the store’s state given to it: 2.1 to 3.4 ms on a local build, 3.6 to 6.5 ms deployed. Only when that run cannot be used is the snapshot written into the text.</li>
<li><b>How often.</b> The editor finds the shortest period any use of the query asks for, and checkpoints at that period, and at the first tick after the program changes.</li>
</ul>
<h3 id="splices">4.3 Splices in an aside model</h3>
<ul>
<li><b>A livelit that reads another’s answer.</b> <code>^history(aside(key, (zone = Boulder, rows = (q.history))))</code>: the zone is the livelit’s own state, the rows a splice of client code. The compiled run samples such a model, and the store takes its splices from the latest run and keeps the rest (commit b30d7ff256).</li>
</ul>
<h3 id="games">4.4 The games</h3>
<ul>
<li><b>Rules and glue, both Hazel.</b> Each game’s rules from hazeljs-examples are the livelit’s members; what the page’s JavaScript did around them is written in Hazel too. Pinball draws as SVG; Dig as a list of canvas calls on one <code>&lt;hazel-canvas&gt;</code>, the gnome by Gnome world’s own Hazel drawing, made pure.</li>
<li><b>Dig’s roots</b> are drawn into a back and a front layer, kept in the model and made again only when the ground’s signature changes, which is on a dig.</li>
<li><b>Robots</b> (^ticket(1002), commit 53ab2bf542): Dig’s own robot (<code>Dig.robot</code>, already Hazel) and pinball’s look-ahead robot, ported from hazeljs-examples’ JavaScript to Hazel in the livelit, play when a button under the game or the R key turns them on.</li>
<li><b>Steps by the clock.</b> Each frame took one game step (1/60 s), so a 165 Hz screen ran the games 2.75 times fast (Alexander, on Slack). Gnome Dig now takes as many steps as the wall clock says are due, at most 4 a frame (63c800f325). The same change left pinball’s slide on its loading screen, so pinball still takes a step a frame (section 7).</li>
</ul>
<h3 id="costs">4.5 Costs found and fixed</h3>
<ol>
<li><b>Checkpoints written as text</b>, 210 to 290 ms every 2 s: now a step of the compiled run, 2 to 7 ms.</li>
<li><b>A projector’s shape evaluated the whole definition</b>, about 150,000 nodes, twice a second, 130 to 420 ms each: now read once per definition; pinball aside went from 48.5 to 58.9 fps.</li>
<li><b>Floats came back as Ints</b> from JavaScript, and the snapshot then had type errors: a user livelit’s entry now carries its type members.</li>
<li><b>A zone click edited the text</b> and recompiled the slide, 775 ms: the zone is kept aside, 92 ms.</li>
<li><b>Dig’s root layers were made every tick</b>, 28.1 fps, because the ground’s signature weighed the boulders’ order, which Dig’s step reverses: summed in any order, 57.1 fps.</li>
<li><b>The command palette re-bound every hotkey</b> each frame, about 2.5 ms: now only when its entries change.</li>
<li><b>Compiled code had no script name</b>, so the browser’s profiler could not see it: each compiled program is now <code>hazel-jit-N.js</code>.</li>
</ol>

<h3 id="review">4.6 A critical review</h3>
<p><b>A review of the store found five bugs, each fixed and tested (^ticket(1001), commit 161defbbac).</b></p>
<ol>
<li><b>An edit to an aside slide compiled it again</b>: hazel-jit had no case for <code>aside(key, snapshot)</code>, so reusing the last run failed and every answer was dropped. It compiles as its snapshot now, and the error names the term’s form instead of printing it (106,000 numbers for Gnome Dig).</li>
<li><b>A run that kept failing wrote the text at every tick</b>, because the program written by our own commit counted as a new program. The editor now waits out its own commits.</li>
<li><b>The shape member’s cache held one definition</b> and thrashed between two aside uses (pinball’s and the history table’s). It is kept per key.</li>
<li><b>A livelit nested in a model’s splice</b> reset the record of the last splice; it is now set after the model compiles.</li>
<li><b>A JavaScript state did not convert back</b> with compiled views off; it does.</li>
</ol>

<h2 id="experiments">5. Experiments</h2>
<p><b>Committing every tick to the text costs in proportion to the state: from 24 ms a frame for pinball to 17 s for Dig with its roots. Aside, the state’s size does not reach the frame, and every game runs at 56 to 59 fps, provided its view and update are both compiled.</b></p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">game</th><th class="l">state</th><th>aside: fps</th><th>aside: work a frame, ms</th><th>committed: fps</th><th>committed: frame, median ms</th></tr></thead><tbody>
<tr><td class="l">pinball</td><td class="l">a few dozen numbers and a log</td><td>58.9</td><td>9.1</td><td>42.1</td><td>24.1</td></tr>
<tr><td class="l">Gnome Dig</td><td class="l">224 cells, boulders, ghosts</td><td>55.7</td><td>7.1</td><td>1.8</td><td>556</td></tr>
<tr><td class="l">Gnome Dig, with its roots</td><td class="l">and ~106,000 numbers of drawing</td><td>57.1</td><td>5.7</td><td>0.06</td><td>17,339</td></tr>
</tbody></table></div>
{PIN_MATRIX_TABLE}
<ul>
<li><b>The state’s size is the cost.</b> A committed tick prints the model into the text and the editor reads, checks and runs it again; the frame grows with the model. Aside, a tick touches the store and one use.</li>
<li><b>Both halves compiled, or the game does not run.</b> An interpreted update takes 140 to 235 ms a tick, an interpreted view path 400 to 900 ms a frame: 1 to 3 fps, whatever holds the state. The game’s own interpreted view is 9 ms, so most of that path’s time is elsewhere in the page, not yet traced.</li>
<li><b>Ticks kept transient</b> (drawn, not committed) ran slower than committing for pinball, 37.3 fps, and at 31.7 fps for Dig; not yet explained.</li>
<li><b>The whole slide’s run</b>, in the CLI: 3.0 to 3.9 ms compiled for either pinball slide, against about 200 ms interpreted.</li>
<li><b>Measured</b> locally in the browser pane, compiled, after 8 to 15 s of loading: Table 2 and the first two rows of Table 1 for 10 s each, frames on a timer that waits 16 ms after each frame’s work; Dig with its roots for 5 s, on a timer that starts a frame every 16.7 ms when the work fits (commit de5dcfe333). Committed with its roots is one frame: the page did not finish a second in 45 s.</li>
</ul>

<h2 id="related">6. Related work</h2>
<ul>
<li><b>Livelits</b> (Omar et al., “Filling Typed Holes with Live GUIs”, PLDI 2021) put GUIs in typed holes, with their models in the program; this report moves the model of a fast-changing livelit out of the text, and keeps the text as the source of truth at checkpoints.</li>
<li><b>The model–view–update architecture</b> (Elm) gives the update a named message; that message is the operation an index needs, and its subscriptions are how the games get their ticks.</li>
<li><b>Database indexes and materialized views</b> are maintained per insert and delete rather than recomputed; section 3 is that idea, with the livelit as the code that knows the edit.</li>
<li><b>^report(85)</b> takes the other route, inside the graph of demanded computation: <a href="{R85}#sticky">sticky ancestors</a> keep a re-sort’s trace stable under removals, for any code over a sequence, not only a livelit’s.</li>
</ul>

<h2 id="next">7. Future work</h2>
<ol>
<li><b>A table livelit with an index.</b> 1,000 to 100,000 rows sorted by a column, a treap index updated per action, against sorting again: time per action and per redraw; JavaScript first, in hazeljs-examples.</li>
<li><b>The hash check.</b> Edit the model as text and by undo: how often the diff is small enough to replay, and what a rebuild costs.</li>
<li><b>A Seq backed by an index</b>, in hazel-jit’s runtime: sort, range and sum read the index when the value has one.</li>
<li><b>Undo by persistent roots</b>, for an index and for a game.</li>
<li><b>Loose ends.</b> The interpreted view path’s 400 to 900 ms; the transient ticks’ long frames; pinball by the clock, whose slide stopped loading (bisected on 3e4bc734a1); measurements driven by the robots instead of a player’s hand.</li>
<li><b>The text after a session.</b> Reload, undo and the keys (which key a copied slide gets) are open in the design (<code>docs/livelits-aside.md</code>): today the text holds the first snapshot until a checkpoint writes it.</li>
<li><b>Hazel’s livelits branches</b> (#2597, #2635): which livelits can carry an index, and where the runtime would keep it.</li>
</ol>

<h2 id="conclusion">8. Conclusion</h2>
<p><b>Livelits can be where Hazel keeps what a database keeps: state, and indexes over it, beside the program, updated per action at compiled speed, and offered to the program as queries it asks at a granularity of its choosing.</b> Pinball and Gnome Dig show the state half: kept aside, a game plays at the page’s frame rate however large its state, where committing it to the text costs from 24 ms a frame to 17 s. The index half, a sorted view or an aggregate maintained per action and reached by a query, is designed here and not yet built. For code a livelit does not own, ^report(85) supplies the other route: a user’s sort, run again, pays for its trace changing, and sticky ancestors and symbol-cut chunks keep that small.</p>

<h2 id="method">A. How this was made</h2>
<ul>
<li><b>The design</b> is written up for the team in <a href="https://github.com/hazelgrove/hazel/blob/trial/994-pinball-livelit/docs/livelits-aside.md"><code>docs/livelits-aside.md</code></a> on the branch: the form, the store, queries and checkpoints, splices, shape, the counters and switches, and what stays open.</li>
<li><b>The games</b>: PR #3010’s branch, <code>trial/994-pinball-livelit</code>. Table 2 is from a local build in the laptop’s browser pane, hidden, so frames were driven by a timer (<code>?frames=timer</code>, index.html’s <code>hazelFrames</code>): for each configuration, 8 s of loading, a launch held 1.2 s, then 10 s measured; the aside rows on 0d21c1de81, the AST rows on 7a82a97c02. Table 1’s Dig rows on 291f0688b8 and, with roots, de5dcfe333. Update and view times per tick are the aside store’s counters (<code>hazelLivelitAside</code>); long frames were traced with the editor’s timeline (<code>hazelBenchMarks</code>). Data: <code>086/data/pinball-matrix.json</code>.</li>
<li><b>Section 3 is a design</b>, not a measurement; its numbers are ^report(85)’s, measured in Fumola (085/data/sweep-990.txt, treap-990.txt). The code listing is a sketch of an API, not code that runs.</li>
<li><b>The figures</b> are diagrams drawn by <code>086/gen086.py</code>, and Figures 1 and 3 screenshots. Figure 1’s are the canvas alone, each taken in two parts in the browser pane at 1:1 and joined (<code>086/img/gnome-dig-aside.png</code>, <code>gnome-dig-dug.png</code>, the second at commit 53ab2bf542).</li>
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
NUMS = dict(re.findall(r'<h2 id="(\w+)">([0-9A-Z]+)\.', body))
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
           "builds": {"trial/994-pinball-livelit": "PR #3010: pinball and Gnome Dig as user-defined livelits, state in the AST or aside (commits 0d21c1de81, 7a82a97c02, 291f0688b8, de5dcfe333, b30d7ff256)",
                      "design": "section 3 is a design; its numbers are ^report(85)'s, measured in Fumola (Adapton/fumola branch exp/990-balanced-split)"},
           "measures": {"changed nodes": "^report(85) section 6¾: notEqual + onlyRight of the two-run diff, one removal at the root of 1,000",
                        "treap reads / writes": "^report(85) section 8: Treap.fumola's counters per delete, mean over every position of 1,000"},
           "runs": "browser pane, local builds, 5 to 10 s of play per configuration; 086/data/pinball-matrix.json",
           "files": ["gen086.py"]},
          open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 086/index.html;", updated)
