#!/usr/bin/env python3
"""Writes 089/data/agenda.json (^report(89), the agenda for Matthew's meeting with Cyrus, Friday 2026-12-11, made in the two
hours before it). Kept as Python so the long HTML strings need no JSON escaping; edit this, run it, then
python3 tools/publish_agenda.py 89 "what changed". Figures: 089/drivers/figs089.py (borrowed from this week's reports)."""
import json, os

R = lambda n: f'<code class="ref"><b>^report(</b>{n}<b>)</b></code>'
RL = lambda n: f'<a href="../{n:03d}/">{R(n)}</a>'
T = lambda n: f'<code class="ref"><b>^ticket(</b>{n}<b>)</b></code>'
UPDATED = "2026-12-11 10:51 MST"
AS_OF = "2026-12-11 08:10 MST (git and gh on hazelgrove/hazel, npm, Gnome world's latest release, read then)"
DEMO = lambda url, label: f'<a class="demo" href="{url}">▶ {label}</a>'

# ---------------------------------------------------------------- 1. hazel-jit

jit_features = {
    "id": "jit-features", "title": "hazel-jit: what is new since 12-02, for programs like Gnome world", "asked": "Matthew (his list, item 1.1)", "ticket": None,
    "status": "the stack CI green: #2873 → #2859 → #2857; the follow-up review's findings fixed 12-10",
    "tone": "accent", "as_of": AS_OF,
    "body": (
        "<p><b>Gnome world's last JavaScript went to Hazel this week because hazel-jit can now reach the host from inside a Hazel action.</b></p><ul>"
        f"<li><b>The host builtins</b> ({RL(82)}): <code>call</code> and <code>callback</code> (#2875, merged into hazeljs 12-02); <code>try_act</code>, <code>try_catch</code>, <code>try_finally</code> (a host's exception caught, not hazel-jit's own, 12-08); <code>host</code>, <code>construct</code> (<code>new</code> on a host class); <code>defined</code>, <code>field_or</code> (optional fields); <code>obj_with</code> (copy with changes); <code>js_string</code>, <code>js_number</code>, <code>to_fixed</code>. Their types moved down to the language PR (#2873) on 12-05, so the interpreter checks them too.</li>"
        "<li><b>Actions read as definitions:</b> <code>let p &lt;- m in</code> is a definition, like <code>let p = e in</code>; <code>m; e</code> binds a scoped action when <code>m</code> is an <code>ST(s, T)</code>; ExplainThis covers <code>Obj</code>, <code>ST</code>, <code>Floats32In</code> and <code>CellIn</code>.</li>"
        "<li><b>The boundary made strict:</b> an interpreter's array or object does not cross into compiled code (12-07); a host's method called directly is checked as <code>call</code> checks it; a field's presence is asked alike for a literal, a run-time or an indirect key; a float mod by zero is DivideByZero in both (12-10).</li>"
        "<li><b>Cyrus's follow-up review</b> of #2859 and #2873: bugs 1 to 5, F2, F8, F29 fixed and tested on 12-10, merged up the stack.</li>"
        f"<li><b>Guides written this week:</b> {RL(83)} porting JavaScript to Hazel for hazel-jit (a dev guide, for Alexander's question), {RL(84)} the glue left between page and Hazel, and how much of it could go.</li>"
        "</ul>"),
    "meeting": "Is the host builtins' set the right one to review with #2873, or should some wait for a later PR?",
}

jit_cells = {
    "id": "jit-cells", "title": "Mutable cells, arrays, objects and actions: the language PR to dev (#2873)", "asked": "Matthew (his list, item 1.2)", "ticket": None,
    "status": "open for dev, CI green, review required; #2859 (hazel-jit) and #2857 (hazeljs) stacked on it",
    "tone": "accent", "as_of": AS_OF,
    "body": (
        f"<p><b>#2873 is the language change under everything else here: <code>Cell(T)</code>, arrays, objects and <code>Act(T)</code>, with syntax for actions; hazel-jit compiles them to loops and in-place writes</b> ({RL(74)}). Without them a game's state was rebuilt every step, 20 to 31× JavaScript's time on the water; with them about 4×.</p><ul>"
        "<li><b>Since 12-02:</b> the host builtins' types (12-05); scoped actions and <code>let p &lt;- m</code> as definitions (12-07); module and type-printing fixes from dev's own review; a step-limited evaluation writes nothing (F8), nor does the stepper's refresh (F2).</li>"
        "<li><b>The stack, all CI green:</b> #2873 cells-and-actions → dev; #2859 hazel-jit → #2873; #2857 hazeljs (draft) → #2859. Fixes land at the bottom and are merged upward; nothing is force-pushed.</li>"
        "<li><b>Merged into dev this week:</b> #2870 (label lists in linear time, 12-11), #2842 (icons shipped, 12-03), #2837 (IBM Plex Sans, 12-08).</li>"
        "</ul><p>Figure: the glue that is left between a page and its Hazel parts, by pattern.</p>"),
    "meeting": "Who reviews #2873, and when can it go to dev? Then #2859 retargets to dev.",
}

jit_aside = {
    "id": "jit-aside", "title": "Aside: a livelit's state beside the AST", "asked": "Matthew (his list, item 1.3)", "ticket": 1001,
    "status": "a prototype on #3010 (draft, on trial/694-view-jit); documented in docs/livelits-aside.md; measured in ^report(86)",
    "tone": "accent2", "as_of": AS_OF,
    "body": (
        f"<p><b>A livelit's model normally lives in the program text, and each action rewrites it. Kept <i>aside</i>, the model lives in a store beside the AST, keyed by a string in the use, and a game runs at frame rate</b> ({RL(86)}).</p>"
        "<table class=\"nums\"><thead><tr><th class=\"l\">game</th><th>state in the text, each tick</th><th>aside</th></tr></thead><tbody>"
        "<tr><td class=\"l\">Pinball (a few dozen numbers and a log)</td><td>42.1 fps</td><td>58.9 fps</td></tr>"
        "<tr><td class=\"l\">Gnome Dig (224 cells, boulders, ghosts)</td><td>1.8 fps</td><td>55.7 fps</td></tr>"
        "<tr><td class=\"l\">Gnome Dig with its roots (~106,000 numbers of drawing)</td><td>one frame in 17 s</td><td>57.1 fps</td></tr>"
        "</tbody></table>"
        "<ul><li><b>The form:</b> <code>let aside = fun (key : String, snapshot) -&gt; snapshot in</code>, the slide's own function, not a builtin: to the program it is the identity, so the text stays a valid, checkable program holding a snapshot.</li>"
        "<li><b>Checkpoints</b> write the snapshot back to the text at a period the program asks for, so the program's queries (Pinball's history table) see it; a zone click redraws the table in 92 ms, not 775.</li>"
        f"<li><b>Reviewed critically</b> ({T(1001)}): four bugs found and fixed.</li></ul>"),
    "meeting": "Is <i>aside</i> a direction for livelits in general (state too big or too fast for the text), or a game-only device? What should the text hold: a snapshot, a key only, or a log?",
}

aside_data = {
    "id": "aside-data", "title": "Aside and large or remote data: a reference and a sample in the text, the data beside it", "asked": "Matthew (12-11 ~09:00: cross-reference aside with large and remote data sets in Hazel, a feature request)", "ticket": None,
    "status": "a framing for discussion; aside is measured (^report(86)), remote data is not built",
    "tone": "accent2", "as_of": "2026-12-11 09:05 MST",
    "body": (
        "<p><b>The feature request: data too large to write into a program, often remote and changing, used in Hazel with live feedback. Keeping it in the AST as a literal is the simple answer, and aside shows its cost: with ~106,000 numbers in the text, Gnome Dig drew one frame in 17 s; kept aside, 57 fps. Aside's form already has the shape remote data needs: the text holds a key and a small snapshot of the right type, and the data itself lives beside the AST.</b></p>"
        "<table class=\"nums\"><thead><tr><th class=\"l\">what large or remote data needs</th><th class=\"l\">all data in the AST</th><th class=\"l\">aside, as built for the games</th><th class=\"l\">what remote data would add</th></tr></thead><tbody>"
        "<tr><td class=\"l\">a name for the data</td><td class=\"l\">the literal itself</td><td class=\"l\">a key in the text: <code>aside(key, snapshot)</code></td><td class=\"l\">the key as a reference: a URL and a content hash, so a result names the version it saw</td></tr>"
        "<tr><td class=\"l\">types and live feedback without the whole</td><td class=\"l\">checked against all of it</td><td class=\"l\">the snapshot is a value of the model's type; the program is checked with it</td><td class=\"l\">a small sample of the same type, so probes and views stay quick while the whole is fetched</td></tr>"
        "<tr><td class=\"l\">when the program sees new data</td><td class=\"l\">every change rewrites the text</td><td class=\"l\">checkpoints, at the staleness the program asks for (<code>score(2.)</code>: no older than 2 s)</td><td class=\"l\">a policy for change: polling or a subscription, each new version a checkpoint</td></tr>"
        "<tr><td class=\"l\">queries without moving the data</td><td class=\"l\">the program's own code over the literal</td><td class=\"l\">designed: an index beside the model answers sort, range, sums (86, section 3)</td><td class=\"l\">the same queries pushed to the source: select columns, filter rows, aggregate</td></tr>"
        "<tr><td class=\"l\">effects stay out of the program</td><td class=\"l\">none needed</td><td class=\"l\">the editor fills the store; the program stays pure</td><td class=\"l\">the fetch staged as an action (hazel-jit's actions and <code>call</code>), run by the host</td></tr>"
        "<tr><td class=\"l\">a cache, and reload</td><td class=\"l\">saved with the text</td><td class=\"l\">open: the store lives for a session</td><td class=\"l\">a cache by content hash, kept across sessions</td></tr>"
        "<tr><td class=\"l\">reaching compiled code</td><td class=\"l\">elaborated as a literal</td><td class=\"l\">given to the compiled run as a parameter</td><td class=\"l\">a host array crosses as a segment with no copy (hazel-jit's lists, ^report(71))</td></tr>"
        "</tbody></table>"
        "<ul><li><b>And the trace:</b> when the remote data changes, a DCG would repair the analysis instead of running it again (item 5, one trace two uses); a chunked, canonical sequence over the rows makes that repair cost the change, not the data's size (^report(88)).</li></ul>"),
    "meeting": "Is aside the mechanism for large and remote data in Hazel (a reference and a sample in the text, the data in a store)? What should the key be: a URL, a content hash, or both?",
}

# ---------------------------------------------------------------- 2. hazeljs

npm = {
    "id": "hazeljs", "title": "hazeljs, the npm package", "asked": "Matthew (his list, item 2)", "ticket": 890,
    "status": "npm at 0.0.16 (11-30); the branch (#2857, CI green) has call, callback and the host builtins, served at build.hazel.org/hazeljs",
    "tone": "accent2", "as_of": AS_OF,
    "body": (
        "<ul>"
        "<li><b>On npm:</b> 0.0.14 (11-25), 0.0.15 (11-29, <code>jitProgramSaved</code>: a page keeps its compiled program and runs it without Hazel's statics), 0.0.16 (11-30). Nothing published since.</li>"
        "<li><b>In the branch since:</b> call and callback (#2875, 12-02), the host builtins (12-02 to 12-05), the strict boundary and the review's fixes (12-07 to 12-10), merged up from #2873 and #2859.</li>"
        "<li><b>Who uses which:</b> Gnome world and the games load build.hazel.org/hazeljs (the branch, deployed on each push); hazeljs-examples' checks pin npm 0.0.15. "
        f"This week's measurements used both: {RL(88)}'s Hazel sort ran on npm 0.0.15 in Node.</li>"
        "<li><b>Next:</b> 0.0.17 from the branch, published from Matthew's sign-in, once the stack's API is agreed.</li>"
        "</ul>"),
    "meeting": "Publish 0.0.17 now, from the branch, or wait until #2873 and #2859 are reviewed?",
}

# ---------------------------------------------------------------- 3. Gnome world

world = {
    "id": "world", "title": "Gnome world toward 100% Hazel, still on hazeljs", "asked": "Matthew (his list, item 3: the dashboard's summary, repeated here)", "ticket": 940,
    "status": "0.0.312 on 12-02 (67%) → 0.0.476 today: every game category 100% Hazel; 81% of all the code running, counting the glue",
    "tone": "good", "as_of": AS_OF,
    "body": (
        "<p><b>Every category of the game itself is now Hazel: the rules, the update, the bot, the drawing, making the world, the HUD, input's meaning, sound's choices, menus, the tour. What is left is the browser's own frame, input, sound and window, the page's state, saves and checks, and the glue that calls Hazel.</b> "
        f"{DEMO('https://matthewhammer.org/hazeljs-examples/world/', 'Gnome world')} (⚙️ Advanced → ⚖️ Balance switches each part between Hazel and JavaScript; the HUD's 🌰 bar is this table).</p>"
        "<div class=\"wrap share-wrap\">" + "{SHARE}" + "</div>"
        f"<p>How it got here: {RL(82)} the features it needed, {RL(83)} the porting guide, {RL(84)} the glue. The 12-02 agenda ({RL(81)}) had 67%: rules 100%, drawing 90%, update 75%, page 15%.</p>"),
    "meeting": "The glue (🔌, 190k) goes only when a whole frame is one Hazel program (#2874, one program per game). Is that the next language work, or do we stop the campaign here?",
}

# ---------------------------------------------------------------- 4. Pinball and Gnome Dig

games = {
    "id": "games", "title": "Pinball and Gnome Dig, 100% Hazel, as livelits in Hazel's notebook slides", "asked": "Matthew (his list, item 4)", "ticket": 994,
    "status": "draft #3010 (on trial/694-view-jit): both games' rules, keys and frame loop in Hazel, drawn on a canvas; robots play both",
    "tone": "accent2", "as_of": AS_OF,
    "body": (
        "<p><b>Two games written as user-defined livelits: the slide is the program, the game runs in place in the notebook, and its state lives in the AST or aside (item 1.3).</b></p><ul>"
        "<li><b>Pinball:</b> its physics, flippers, scoring and frame loop in Hazel; a history table of the game recorded as a dataset the program queries, refreshed by checkpoints.</li>"
        "<li><b>Gnome Dig:</b> its rules, keys and frame loop in Hazel; roots in three layers, the sun's shafts, ghosts and boulders, as Dig's own page draws them; 57 fps aside, its root layers made again only when the ground changes.</li>"
        f"<li><b>Robots</b> ({T(1002)}): Hazel plays both games. <b>Both step by the clock</b>, not the frame, so a game keeps its speed on any screen.</li>"
        "<li><b>A caution for the demo:</b> a robot run flat out froze this laptop's session on 12-08; compiling the big slides is done on GitHub.</li>"
        "</ul>"),
    "meeting": "A live demo: Pinball aside, then Gnome Dig aside. Are these the right shape for user-defined livelits, and should #3010 aim at the livelits branch?",
}

# ---------------------------------------------------------------- 5. Collections

coll_maintain = {
    "id": "coll-maintain", "title": "Collections in Hazel: canonical sequences and maps", "asked": "Matthew (his list, item 5)", "ticket": 846,
    "status": f"measured in Fumola: {R(85)}, {R(87)}, {R(88)}; in Hazel, a from-scratch baseline (88, section 10)",
    "tone": "accent", "as_of": AS_OF,
    "body": (
        "<p><b>A canonical collection has one shape for its contents, whatever edits made it: a level tree for a sequence (levels from each element's name), a treap for a map or set (priority from the key). So an edit changes only what it must, and work done for the old shape is reusable for the new one.</b></p><ul>"
        f"<li><b>Sequences:</b> level trees, chunked at a level K (a chunk about 2<sup>K</sup> elements), and divided by the balanced cut, the highest gap in the middle third ({RL(85)}, {RL(87)}).</li>"
        f"<li><b>Maps:</b> treaps keyed by the element, prioritized by the name's level, so the same set has the same tree by any route ({RL(85)}, Figure 4).</li>"
        "<li><b>For Hazel:</b> a <code>Seq</code> type beside <code>List</code>, a balanced tree with JavaScript arrays at its leaves, as hazel-jit's lists are already segments over arrays.</li>"
        "</ul>"),
    "meeting": "Should Hazel get canonical Seq and Map types as builtins (as hazel-jit's segments are), or as a library in Hazel?",
}

coll_cross = {
    "id": "coll-cross", "title": "Two kinds of maintenance: traces over program changes, structures over edits and queries", "asked": "Matthew (his list, item 5)", "ticket": 1008,
    "status": "trace maintenance pays within 1 to 6 edits in Fumola; hazel-jit from scratch beats it at 10,000 elements today",
    "tone": "accent", "as_of": AS_OF,
    "body": (
        "<p><b>Trace maintenance keeps a program's evaluation (a demanded computation graph) and repairs it when the program or its input changes. Data-structure maintenance keeps a collection and updates it per insert, remove and query. A live environment needs both, and canonical collections let the first get close to the second.</b></p><ul>"
        f"<li><b>Traces, over program changes</b> ({RL(87)}, {RL(88)}): a stable merge sort under a DCG costs 1.1 to 2.5× its first run and pays back within 1 to 6 edits against sorting again in Fumola. The dearer the comparison, the closer to Rust: a repair costs 70× Rust's sort with whole numbers, 1.4× with 124-long sequence prefixes, at 100,000 elements. The figure: total time against edits.</li>"
        f"<li><b>For Hazel, compile first</b> ({RL(88)}, section 10): hazel-jit sorts 10,000 elements from scratch in 4.5 to 7.8 ms, within 2.6× of JavaScript and faster than a Fumola DCG repair; the interpreter takes 19 to 35 s. A DCG in Hazel has hazel-jit to beat.</li>"
        f"<li><b>Structures, over edit and query streams</b> ({RL(85)}, {RL(86)}): the same sort maintained by insert and remove, not rerun; and indexes kept beside a livelit's model, so a query reads the index, not the whole model.</li>"
        "</ul>"),
    "meeting": "Which comes first for Hazel: trace maintenance in the evaluator (a DCG in hazel-jit's runtime, 88 section 11), or canonical collections with their own update and query operations?",
}

coll_index = {
    "id": "coll-index", "title": "Indexes beside the AST: data-structure maintenance inside a livelit", "asked": "Matthew (his list, item 5)", "ticket": None,
    "status": f"a design with measurements in {R(86)}",
    "tone": "muted", "as_of": AS_OF,
    "body": (
        f"<p><b>A livelit holding database-style data can keep an index beside its model, kept in step by its actions, so a sorted view after an edit reads the index rather than re-running the program's sort</b> ({RL(86)}). This is the structure side of item 5, applied where Hazel already is.</p>"),
    "meeting": "Worth pursuing on the livelits branch, beside aside?",
}

coll_probes = {
    "id": "coll-probes", "title": "Probes in Hazel and post-execution queries to a DCG in Fumola: one trace, two uses", "asked": "Matthew (12-11 ~08:50: the relationship, as public ideas, since probes are on dev)", "ticket": None,
    "status": "a framing for discussion; no experiment yet",
    "tone": "accent", "as_of": "2026-12-11 08:55 MST (probes as on dev, not checked out; Fumola from reports 85 to 88)",
    "body": (
        "<p><b>Both keep a trace of a run and answer questions about it afterwards: probes ask what a term's value was in each call that reached it; a DCG's post-execution queries ask for a node's value, and after an edit the DCG repairs the answer instead of running again. Both name the trace's parts by names that survive an edit. So the techniques Fumola uses to keep a sequence's trace small and stable carry over to probes.</b></p><ul>"
        "<li><b>Probes on dev:</b> the evaluator emits a stream of events (a span opens and closes around each probed term, and a call event records the frame and its argument); samples are a fold over that stream. A sample is named by a hash of its term's id and its call stack, so it stays the same sample across edits, much as Managed Time keys executions. The dynamic focus is a path in the call tree. Each keystroke runs the program again; unchanged top-level definitions are not evaluated again. Probing a whole program costs 1.3 to 4.5× the run (an anonymous OOPSLA 2027 submission, on its study's programs of up to about 300 lines). Under deep recursion the per-sample work on the call stack grows with depth, and samples are not yet bounded.</li>"
        f"<li><b>A DCG in Fumola</b> ({RL(85)}, {RL(87)}, {RL(88)}): the trace is a graph of named thunks; a query after the run forces a node, and an edit repairs only what the edit reached. The names are symbols the program gives (a list cell's), so a node's name survives an edit elsewhere.</li>"
        "</ul><p><b>What carries over, technique by technique:</b></p><ul>"
        "<li><b>Chunks.</b> <code>map</code> and <code>fold</code> run one frame deeper per element, so a list of n elements gives call stacks n deep and n samples each hashing its whole stack: about n² work. A DCG names a chunk of 2<sup>K</sup> elements, not each element; probes could key, and keep, samples per chunk, and show one chunk's samples at a time.</li>"
        "<li><b>Sticky ancestors.</b> In Fumola an edit near the root of a sort's division renamed everything under it, until sticky levels kept the ancestors' names fixed. In probes, inserting an element at the front of a list moves every later call one frame deeper, so every sample's id changes and its display settings and the focus have to fall back to evaluation steps. Naming a frame by the list cell it works on, not by its depth, would keep those ids, as sticky ancestors do.</li>"
        "<li><b>Balance.</b> A list's recursion is a call tree that is a path n long; divided by a balanced cut it is log n deep. Call-stack keys and the focus bar would shrink to log n, and \"the samples of this term under this call\" becomes a range query in a balanced tree.</li>"
        f"<li><b>Demand.</b> A probe shows the samples on screen and in focus; a DCG computes only what is demanded ({RL(88)}, section 7). A trace kept as a DCG could make a probe a post-execution query, forced only when shown.</li>"
        "<li><b>Repair, not rerun.</b> Probes rerun the program on every keystroke, reusing only unchanged top-level definitions. A DCG would reuse below that grain, and the samples would be read from the repaired trace.</li>"
        "</ul>"),
    "meeting": "Should probes' trace and a DCG share one representation in Hazel (samples as queries to a repaired trace)? A first measurement: probes on a list recursion of 1,000 to 10,000 elements on dev, the sample-id cost against depth, before and after naming frames by list cell.",
}

# ---------------------------------------------------------------- after the meeting (Matthew's notes, 2026-12-11)
jit_aside["decided"] = "Cyrus: rename <i>aside</i> to <b>Foreign</b>, as in foreign data: a foreign node holds a reference and a snapshot in the text, the data beside it. Focus on it next, starting with a minimal slide on how to use it, queries included."
aside_data["decided"] = "Foreign is the name for both: the games' state kept beside the AST, and large or remote data by reference. The next step is the minimal slide (item 1.3)."
jit_cells["decided"] = "Focus on the open PRs in Cyrus's review stack; a PR not quite ready becomes a draft. Moved to draft on 12-11, on Matthew's word: hazel-jit (#2859), cells and actions (#2873), SInt 64 bits (#2828); hazeljs (#2857) was one already. Every other open PR stays open, the earlier performance PRs among them (#2673, #2681, #2697, #2793)."
jit_features["decided"] = "Discussed; hazel-jit's PR is a draft until it is ready for Cyrus's stack."
DECIDED = [
    "We discussed most of the items.",
    "<b>Aside is renamed Foreign</b> (Cyrus), as in foreign data: one idea for a livelit's fast state and for large or remote data.",
    "<b>The review stack:</b> focus on the open PRs in Cyrus's review stack; a PR not quite ready is a draft, not open. now drafts: #2859, #2873, #2828; the rest stay open, the performance PRs among them.",
    "<b>Next: the Foreign node.</b> A minimal slide explaining how to use it, including how its queries work (checkpoints at the staleness the program asks for).",
    "<b>Foreign data are Hazel values</b>: lists, tuples, numbers, strings. For now the database is such a value.",
    "<b>Queries are ordinary Hazel</b>: projecting a tuple's labeled field or component, a list's position (an array under hazel-jit, for speed), and the standard List library's functions (Andrew's #2687, assumed available to recognize in a program).",
    "<b>Later:</b> when the data is held by another database or machine, those same operations are translated into that system's language (for example Spark's).",
    "<b>Done after the meeting (12-11):</b> aside renamed foreign on trial/994-foreign (both names read; the game slides say foreign), and the slide <i>Livelits / Foreign: Data Beside the Program</i>; bit operations with Motoko's syntax minted as ^ticket(1013).",
]

A = {
    "report": 89,
    "meeting": "2026-12-11",
    "meeting_time": "about 10:00 MST (Friday)",
    "started": "2026-12-11",
    "updated": UPDATED,
    "page_title": "Agenda for December 11",
    "title": "Agenda: Matthew and Cyrus, Friday 2026-12-11",
    "sub": (f"The topics Matthew brings to Cyrus on Friday 2026-12-11, covering the nine days since the last agenda ({RL(81)}, Wednesday 12-02): hazel-jit and its PRs, the npm package, Gnome world at 100% of its game in Hazel, Pinball and Gnome Dig as livelits, and collections. "
            "Each item has data and, where there is one, a live demo; figures are borrowed from this week's reports. Made in the two hours before the meeting; the notes from it are at the end and under each item."),
    "short": [
        "<b>hazel-jit:</b> host builtins, strict boundary, review fixes; the stack #2873 → #2859 → #2857 all green; aside runs games at frame rate, and has the shape large, remote data needs.",
        "<b>hazeljs:</b> npm at 0.0.16; the branch has everything since; 0.0.17 waits on the API's review.",
        "<b>Gnome world:</b> every game category 100% Hazel (0.0.476); 81% of all code, counting the glue.",
        "<b>Games:</b> Pinball and Gnome Dig as livelits in slides, at ~57 fps aside, robots playing.",
        "<b>Collections:</b> canonical sequences and maps; traces vs structures; probes and DCG queries share a trace, so chunks, balance and sticky ancestors carry over.",
    ],
    "sections": [
        {"id": "jit", "title": "1. hazel-jit: features, PRs, and aside", "intro": "New since 12-02, the language PR under it, and keeping a livelit's state aside.",
         "items": [jit_features, jit_cells, jit_aside, aside_data],
         "next": ["A reviewer for #2873; then #2859 retargets to dev.", "Aside: decide its scope (games, or livelits in general)."]},
        {"id": "pkg", "title": "2. hazeljs", "intro": "The package, and what of the branch is not yet on npm.",
         "items": [npm], "next": ["0.0.17 on Matthew's word."]},
        {"id": "gw", "title": "3. Gnome world: 100% of the game in Hazel", "intro": "The dashboard's 🌰 table, repeated as it is there.",
         "items": [world], "next": ["The glue: one program per game (#2874), if it is next."]},
        {"id": "livelit-games", "title": "4. Pinball and Gnome Dig in Hazel's slides", "intro": "Two games as livelits, 100% Hazel, in the notebook.",
         "items": [games], "next": ["Demo, then decide where #3010 goes."]},
        {"id": "coll", "title": "5. Collections in Hazel", "intro": "Canonical sequences and maps; trace maintenance over program change streams against data-structure maintenance over edit and query streams.",
         "items": [coll_maintain, coll_cross, coll_probes, coll_index], "next": ["Choose the order: a DCG in hazel-jit, or canonical Seq and Map."]},
    ],
    "if_time": [],
    "method": [
        "Started 2026-12-11 from Matthew's list, in his order. Public from its first draft, as agendas are. <b>Sentence highlights:</b> click any sentence to mark it pre discussion; again, post discussion; again, not highlighted.",
        "Every number names its source: git and gh on hazelgrove/hazel (2026-12-11 08:10), <code>npm view hazeljs time</code>, Gnome world's world/hazel-share.json at its latest release (the dashboard's table), or a report in this series. Borrowed figures link back to their report and number.",
        "<b>Each item has a <i>copy item</i> chip:</b> it copies the item's number, its id, its title and its link.",
    ],
    "decided": DECIDED,
}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "agenda.json")
json.dump(A, open(out, "w"), ensure_ascii=False, indent=1)
print("wrote", out)
