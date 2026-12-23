#!/usr/bin/env python3
"""Writes 103/data/agenda.json (^report(103): the decision questions Claude asks Matthew, kept for him to revisit with
Cyrus). Matthew, 2026-12-17: "put each decision question you ask me into a new WIP report, I will share it with Cyrus
next week to revisit each one. The A vs B is the first to add." The page uses the agenda's format (103/drivers/gen103.py,
from ^report(101)'s): an item a question. For each: what was asked and when, the choices, Matthew's answer if he gave
one (in the body, dated), Claude's lean (guess), and what to revisit with Cyrus (meeting). When he and Cyrus settle
one, it goes in that item's "decided" and in DECIDED.
Rewritten top to bottom 2026-12-23 at Matthew's request: sections by topic (they were by the day asked), duplicate
questions folded together (m22 and m24 into d3, m23 into d1, m26 into d2, m16 into m10), an outline, and every status
checked against the branches. Item ids never change: the copy chips and old links use them.
ADD A QUESTION HERE THE SAME TURN IT IS ASKED, in its topic's section, then:
python3 tools/publish_agenda.py 103 "what changed"."""
import json, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
R = lambda n: f'<code class="ref"><b>^report(</b>{n}<b>)</b></code>'
RL = lambda n: f'<a href="../{n:03d}/">{R(n)}</a>'
DEMO = lambda url, label: f'<a class="demo" href="{url}">▶ {label}</a>'
PR = lambda n: f'<a href="https://github.com/hazelgrove/hazel/pull/{n}">#{n}</a>'
# the page's stamp is the clock's when this runs, never typed: typed stamps ran ahead of the clock twice on 2026-12-18
UPDATED = subprocess.run(["date", "+%Y-%m-%d %H:%M %Z"], capture_output=True, text=True).stdout.strip()
SLIDE = "https://build.hazel.org/trial/994-pinball-livelit/?slide=livelits-foreign-data-beside-the-program&fresh=1"
# the latest one-slide explanation of foreign livelit state: the MVP's layer D, its newest deploy (Matthew, 2026-12-23:
# "a button we can press to try the latest one-slide explanation of the foreign livelit state idea")
SLIDE_MVP = "https://build.hazel.org/livelits-mvp-foreign/?slide=livelits-foreign-data-beside-the-program&fresh=1"
ANS = lambda when, words: f'<p><b>Matthew\'s answer ({when}):</b> {words}</p>'
STACK = ("<code>livelits-mvp-core2</code> (A), <code>livelits-mvp-jit</code> (C), <code>livelits-mvp-foreign</code> (D) "
         "and <code>livelits-mvp-games</code> (E)")
NOW = "2026-12-23 MST"
TRY_FOREIGN = DEMO(SLIDE_MVP, "Try it: foreign livelit state, in one slide")


# ---------------------------------------------------------------------------------------------------------------
# 1. The livelits MVP: what it is, and what it rests on
# ---------------------------------------------------------------------------------------------------------------

m7 = {
    "id": "livelit-mvp-editors", "title": "Port the MVP's jit view and update to dev's editor model, or bring the modular editors (#2469) along?",
    "asked": "Claude, 2026-12-22 08:46 (surveying the livelit branches against Matthew's MVP)", "ticket": None, "tone": "good", "as_of": NOW,
    "status": "answered 12-22: port to dev, in stages; done",
    "body": (
        "<p><b>Answer:</b> port to dev's editor model. Matthew accepted Claude's recommendation on 12-22, with one condition: stop and ask if the jit turned out to need DefStatics, or more of #2469 than the projector-view plumbing. It did not. The whole stack is cut from dev without " + PR(2469) + ".</p>"
        "<p><b>The question.</b> Matthew defined the MVP on 12-22. It has three parts: the PLDI '21 livelits with splice_ref, hazel-jit for view and update code, and foreign_new, foreign_set and foreign_get, with Pinball and Gnome Dig as tests in their own stacked PR. The jit work (" + PR(2817) + ") and the games (" + PR(3010) + ") sat on " + PR(2635) + ", which merges the modular editors (" + PR(2469) + ", still open) into the livelits branch.</p><ul>"
        "<li><b>Port to dev.</b> A smaller diff, and nothing waits on #2469; the cost is porting #2817's projector-view and worker code off #2469's interfaces.</li>"
        "<li><b>Bring #2469 along.</b> Less porting, but the stack waits on #2469 and carries its review.</li></ul>"
        "<p><b>Where it stands:</b> four layers, " + STACK + ", all pushed, no pull requests open yet.</p>"),
    "meeting": "Confirm: the MVP goes in without the modular editors.",
}

m8 = {
    "id": "livelit-mvp-cells", "title": "Keep the mutable cells and fields (#2873) in the MVP, or leave them out now that foreign data holds the games' state?",
    "asked": "Matthew and Claude, 2026-12-22 09:26", "ticket": None, "tone": "good", "as_of": NOW,
    "status": "answered 12-22: leave #2873 out; keep both games",
    "body": (
        "<p><b>Answer (Matthew, \"Yes, drop #2873\"):</b> the MVP leaves out " + PR(2873) + " and keeps both games. Its jit compiles without the cell cases; " + PR(2873) + " and then " + PR(2859) + " land later, on their own.</p>"
        "<p><b>Why it could go:</b> Matthew asked how much of the imperative features the MVP still needs once foreign data holds livelit state. Pinball and Gnome Dig keep all their state in foreign data: foreign_new in init, then foreign_get, a pure State → Action → State step and foreign_set in update. Neither uses cells, arrays or objects.</p>"),
    "meeting": "Confirm the stance: livelits in notebooks with no mutable state in the program; everything mutable is foreign.",
}

m12 = {
    "id": "livelit-mvp-module-statics", "title": "Dev's module statics, or the livelits branch's Modules II?",
    "asked": "Claude, 2026-12-22 16:00 (stage 2 of merging dev into livelits-mvp-core2)", "ticket": None, "tone": "good", "as_of": NOW,
    "status": "answered 12-22: keep Modules II, and parts 1-3 come first",
    "body": (
        ANS("12-22 19:50", "\"Keep modules II\"") + ANS("12-22 20:05", "\"modules II (at least parts 1-3) are a pre-req, and remain a pre-req, for our PRs on livelits\"") +
        "<p><b>The question.</b> With dev merged in up to just before its reformat, everything compiled but 51 tests failed. The largest group, Statics.Modules 153-209, was dev's module type exports clashing with the branch's Modules II. Claude had recommended dev's statics, since Modules II is not one of the MVP's parts.</p>"
        "<p><b>What follows.</b> Modules II parts 1, 1b, 2 and 3 (" + PR(2493) + ", " + PR(2794) + ", " + PR(2494) + ", " + PR(2495) + ") are Alexander's; we do not touch them. Matthew chose our own copies on dev: <code>mm-modules-ii-1</code>, <code>-1b</code> and <code>-2</code> pass CI; <code>-3</code> fails only the three tests part 3 already fails. The livelits stack is being moved onto the part 3 copy (running on 12-23).</p>"),
    "meeting": "The order of landing: Modules II parts 1-3 before the livelits PRs. Does Cyrus agree, and who lands parts 1-3?",
}

m9 = {
    "id": "livelit-mvp-projector-shape", "title": "Keep the livelits branch's projector shapes, or move the livelits to dev's?",
    "asked": "Claude, 2026-12-22 09:49 (the first merge of dev into the livelits branch)", "ticket": None, "tone": "warn", "as_of": NOW,
    "status": "open; the stack kept the branch's shapes",
    "body": (
        "<p><b>Today</b> the stack keeps the branch's shapes and adapts dev's projectors to them. The branch (" + PR(2597) + ") left dev on 10-19, and dev went 1,446 commits further. Three of the branch's choices differ from what dev assumes:</p><ul>"
        "<li><b>A projector's syntax:</b> a segment of several pieces on the branch; one piece on dev.</li>"
        "<li><b>Projector.init:</b> the branch's takes the syntax and answers a model and an override; dev's six projectors (Checkbox, Slider, TextArea, Color, Keybinding, Card) use dev's signature.</li>"
        "<li><b>A projector's ancestor:</b> a variant (Tile, Projector or Splice) on the branch; a plain record on dev.</li></ul>"
        "<p>Moving to dev's shapes changes the livelit code instead, and leaves less to review against dev.</p>"),
    "meeting": "Which shapes, per item.",
}

# ---------------------------------------------------------------------------------------------------------------
# 2. Foreign data
# ---------------------------------------------------------------------------------------------------------------

d1 = {
    "id": "queries-a-or-b", "title": "How does a read of foreign data, written as ordinary Hazel, become a query: through the livelit use (A), or through a type (B)?",
    "asked": "Claude, 2026-12-17 10:20", "ticket": 1071, "tone": "good", "as_of": NOW,
    "status": "answered 12-17: both; built for field reads and case, on the MVP too",
    "body": (
        ANS("12-17 ~10:45", "\"Both A and B --- we want both cases to work that way.\"") +
        "<p><b>The question.</b> Matthew, 12-17: reads outside the livelit should \"do a query with regular Hazel syntax for field projection, or pattern match\", and by elaboration become a special form of foreign_get, with a projection and a rate of update for that context. The special form is <code>foreign_query(ref, projection, period)</code>. What was open is who turns <code>tape(1.).rows</code> into it:</p><ul>"
        "<li><b>(A) The livelit use.</b> Its expansion takes the projection.</li>"
        "<li><b>(B) A type.</b> Any projection or match on an expression of query type becomes a query, also through lets and functions.</li></ul>"
        f"<p><b>Built</b>, first on #3010's branch (adf58ff, {DEMO(SLIDE, 'that slide')}), then on the MVP's layer D ({DEMO(SLIDE_MVP, 'the latest slide')}):</p><ul>"
        "<li><b>A query value is a labeled tuple by convention:</b> <code>(foreign_ref = ForeignRef, period = Float, project = Grid -> T)</code>. Hazel has no type constructors that take arguments, and adding one touches every match on types in the checker.</li>"
        "<li><b>(A):</b> the livelit's <code>expand</code> returns a query value, so <code>tape(1.)</code> is a query, not yet an answer.</li>"
        "<li><b>(B):</b> wherever an expression has a query type, also after a <code>let</code>, the checker elaborates <code>e.rows</code> to <code>foreign_query(e.foreign_ref, fun v -> e.project(v).rows, e.period)</code>; a <code>case</code> on it goes the same way. A function's typed parameter follows the same rule but has not been tried.</li>"
        "<li><b>Measured on the slide:</b> a field read and a case at 1 second followed three clicks; a field read at 5 seconds held its answer through two of them, then caught up by itself. Nothing was written to the text.</li>"
        "<li><b>Costs:</b> a program can no longer take a query value apart with a <code>case</code>, only read its fields; and a query used where a plain value is expected is not read (item 11).</li></ul>"),
    "guess": "the labeled-tuple convention now, since it needs no new type former; a real type for foreign values later, if the convention leaks.", "guess_at": "2026-12-17",
    "meeting": "Is a labeled-tuple convention acceptable for query values, or should there be a real type?",
}

d2 = {
    "id": "get-set-and-reads", "title": "Which commands read and write foreign data, and is one foreign_get right for both update and view?",
    "asked": "Claude, 2026-12-17 09:10; the overload, 2026-12-22 19:50 (layer D)", "ticket": 1071, "tone": "warn", "as_of": NOW,
    "status": "answered 12-17 and built; the overload of foreign_get is open",
    "body": (
        ANS("12-17 ~09:20", "\"it's fine to have foreign_set and foreign_new, but instead of just an explicit monadic _get, which makes sense within the livelit update code, for instance, we want the accesses (especially outside the livelit) to do a \\\"query\\\" with regular Hazel syntax [...]\"") +
        "<p><b>Built</b>, on #3010's branch and on the MVP's layer D: <code>foreign_new</code> (in a livelit's init: allocates an id, answers a <code>ForeignRef</code>), <code>foreign_set</code>, and <code>foreign_get</code> inside the livelit; outside it, reads are queries (item 5).</p>"
        "<p><b>Open: one name for two command types.</b> foreign_get works in both update and view code because its result type is left unknown and a <code>do</code> takes the command type of its context. Typed update and view code is fine; an untyped <code>do</code> over foreign_get is ambiguous.</p>"),
    "meeting": "Keep one foreign_get, or split it into two names, one per command type?",
}

d3 = {
    "id": "what-the-text-holds", "title": "Where does foreign state live, what does the text keep of it, and what do a reload and an undo do?",
    "asked": "Claude, 2026-12-17 10:20; for the MVP, 2026-12-22 18:47 and 19:50 (layer D)", "ticket": 1073, "tone": "warn", "as_of": NOW,
    "status": "open; layer D keeps it in a store outside the text, not saved",
    "body": (
        "<p><b>Today, on the MVP's layer D,</b> foreign state lives in <code>ForeignStore</code>: one table in the editor's process, keyed by ref id, outside the program text, as Matthew's MVP asks. Nothing saves it. After a reload every ref starts again from its init, which stays in the text, and an undo of an update that changed only the store does not restore the store.</p>"
        "<p><b>Before,</b> on #3010's branch, a ref was written <code>ForeignRef(id, value)</code> and carried its value in the text, as a <code>SpliceRef</code> carries its splice's. That makes a reload, an undo and the worker's run see the last recorded value, but a large first value sits in the text. #3010's fuller store (checkpoints, follow timers) is built on HazelJitRun, which the MVP leaves out.</p>"
        "<p><b>Found 12-17:</b> a state carried back from JavaScript has no type of its own, since the model's type is now just the ref; a snapshot of Pinball read <code>board = 0</code> as an Int, not a Float. Whatever the text keeps, it will need the state's type.</p>"
        "<p><b>Three answers are needed:</b></p><ul>"
        "<li><b>Scope:</b> one global table, or one per document?</li>"
        "<li><b>A reload:</b> saved where: IndexedDB, or checkpoints written into the text?</li>"
        "<li><b>An undo, and the worker's run:</b> does an undo touch foreign data? Does the worker see a hole for a ref, or the last checkpoint?</li></ul>"),
    "guess": "one table per document; an optional snapshot in the text, written only when the program asks for one, which is what a reload and the worker see; an undo leaves foreign data alone.", "guess_at": "2026-12-17",
    "meeting": "Scope, reload and undo, as above.",
}

d4 = {
    "id": "model-beside-the-ref", "title": "When a model holds a ref and other fields, are the other fields written to the text? Does each ref have its own entry?",
    "asked": "Claude, 2026-12-17 10:05", "ticket": 1073, "tone": "warn", "as_of": NOW,
    "status": "open",
    "body": (
        "<p><b>Today</b> a model such as <code>(grid = ForeignRef(..), shown = 40)</code> is kept foreign as a whole, under the first ref's id (^ticket(1070)). A field that is not a ref, like <code>shown</code>, changes in the store only, so a reload loses the change. Two refs in one model share one entry.</p>"),
    "guess": "a field that is not a ref is the model's, written to the text as for any livelit; the ref's data never is. Each ref gets its own entry, so two uses can share a ref.", "guess_at": "2026-12-17",
    "meeting": "Both parts. The second decides whether two livelits can hold the same ref.",
}

d5 = {
    "id": "period-syntax", "title": "How does a context say how often it wants a query answered?",
    "asked": "Claude, 2026-12-17 10:20", "ticket": 1071, "tone": "warn", "as_of": NOW,
    "status": "open; today, a Float the use is applied to",
    "body": (
        "<p><b>Today</b> the program writes <code>tape(1.)</code> or <code>tape(5.)</code>: how stale an answer may be, in seconds. Each context is answered at its own rate. In a query value the period is a field.</p>"
        "<p><b>Open:</b> an argument, or a period that comes from the context (a cell, a livelit, a probe), with a default when none is given?</p>"),
    "meeting": "The syntax, and whether there is a default period.",
}

d7 = {
    "id": "query-as-plain-value", "title": "A query used where a plain value is expected: read silently, or must the program say so?",
    "asked": "Claude, 2026-12-17 11:25", "ticket": 1071, "tone": "warn", "as_of": NOW,
    "status": "open; today a type error",
    "body": (
        "<p><b>Today</b> <code>length(tape(1.))</code> is a type error when the answer is a list, since <code>tape(1.)</code> is a record of three fields. Field reads and cases on a query do read the data.</p><ul>"
        "<li><b>(a) Silently.</b> Where the checker expects a T and finds a query for a T, it reads with the whole projection. This touches the consistency check, which every expression goes through, and makes a function that wants the query itself (to pass it on unread) ambiguous with one that wants its answer.</li>"
        "<li><b>(b) The program says so,</b> with one reserved field, say <code>q.now</code>, for the whole answer.</li>"
        "<li><b>(c) Neither.</b> The livelit's projection always answers a record, and the program reads its fields. The slide and the games do this.</li></ul>"),
    "guess": "(c) for now, then (b); (a) only if reads through a field prove too heavy.", "guess_at": "2026-12-17",
    "meeting": "Which of the three; and with (a), does a typed parameter of query type still receive the query unread?",
}


d8 = {
    "id": "use-text-holds-the-ref", "title": "Should a saved use's text hold the ref its init made, or no model, so init runs foreign_new when the page loads?",
    "asked": "Matthew, 2026-12-23 ~10:00 (\"we were supposed to call foreign_new in the livelit's init(), not hardcode some string into the AST\")", "ticket": 1073, "tone": "good", "as_of": NOW,
    "status": "settled 12-23: as is; init runs foreign_new, the text keeps the ref it made",
    "body": (
        ANS("12-23", "\"nevermind --- it makes sense now / i missed that init() line\"") +
        "<p><b>What runs today.</b> The slide's init is <code>foreign_new([])</code>, and inserting a new <code>^tape</code> use runs it: the editor's UpdateCmdRunner allocates a fresh id and writes the use's model as <code>ForeignRef(id, [])</code>. But a livelit use keeps its model in its text, as every PLDI '21 use does (<code>^^livelit(^tape(model))</code>), so the saved slide shows the ref that init answered once: <code>ForeignRef(\"0b6f4c2e-…\", [])</code>, a fixed id. It reads as if the id were hardcoded, and every copy of the slide shares one store entry.</p><ul>"
        "<li><b>(a) Keep the ref in the text.</b> The use names its foreign data across reloads, which a store that outlives the page (item 7) needs. A copied use shares the data unless the copy runs init again.</li>"
        "<li><b>(b) No model in a saved use.</b> The text says only <code>^tape</code>; init runs foreign_new each time the page loads, so the id is never written. The data then lasts only as long as the page, unless the store keeps it under some other key.</li>"
        "<li><b>(c) The id in the text, the value not.</b> Today's ref also carries the init value (<code>[]</code>); dropping it leaves only the id, the smallest thing that names the data.</li></ul>"
        "<p>Not yet checked: whether the stack runs init for a use written with no model.</p>"),
    "meeting": "Nothing to decide; (b) and (c) stay possible if item 7's answer about reloads calls for them.",
}


m34 = {
    "id": "foreign-queries-in-the-worker", "title": "Queries at the bottom of the program never update on the MVP stack: rerun them in the editor as #3010 did, or send the store to the eval worker?",
    "asked": "Claude, 2026-12-23 ~10:15 (Matthew found it on layer D's slide: \"the queries that come last in the notepad are broken? They never update for me\")", "ticket": 1071, "tone": "good", "as_of": NOW,
    "status": "answered 12-23: (b), send the store to the worker; being built",
    "body": (
        "<p><b>What is wrong.</b> On layer D the store is a table in the editor's JavaScript. The program's result is computed by the eval worker, which has its own, empty table, so every query there reads the ref's init value: 0 rows. A click changes only the editor's table, and nothing reruns the program then. On " + PR(3010) + "'s branch, which Matthew tested last week, the editor ran the compiled program itself (HazelJitRun) and reran it when a query's period ended (<code>foreign_follow</code>). Layer C left HazelJitRun out, and that fix went with it.</p><ul>"
        "<li><b>(a) Port #3010's way:</b> HazelJitRun, its checkpoints and timers, in the editor. The version that worked; a large piece of code the MVP had left out.</li>"
        "<li><b>(b) Send the store to the worker:</b> each run's request carries the store's entries; a write to the store asks for a new run; the worker notes when each call site's answer falls due, and the editor asks again then. Smaller and new. The reuse of earlier results must also treat an answer read from the store as changed when the store has changed.</li></ul>"
        + ANS("12-23", "\"do what you recommend.\"") + "<p>So (b).</p>"),
    "guess": "(b): it fixes the interpreter and the jit alike, and keeps the MVP small.", "guess_at": "2026-12-23",
    "answer": "do what you recommend",
    "meeting": "Where a notebook's queries are answered: in the editor, or in the worker with the store sent along.",
}

m25 = {
    "id": "livelit-mvp-compiled-foreign-set", "title": "Should compiled updates write foreign data, or fall back to the interpreter for writes?",
    "asked": "Claude, 2026-12-22 19:50 (layer D)", "ticket": None, "tone": "accent", "as_of": NOW,
    "status": "OUR FOCUS NOW (12-23): compiled writes, to recover last week's speed",
    "body": (
        "<p><b>Today</b> a compiled update runs foreign_get, but foreign_set falls back to the interpreter: the store keeps Hazel values, and a JavaScript value cannot come back without its type. Keeping writes compiled needs a typed conversion back from JavaScript, as #3010's HazelJitRun had. It decides the games' frame rate (item 31).</p>"
        + ANS("12-23", "\"This is a high priority.\"") +
        "<p><b>Why now.</b> Matthew found the MVP stack's updates slower than #3010's branch was last week. The cause: every update that writes foreign data stops at its foreign_set and runs again on the interpreter, from the start. For the tape slide, that is rule 110 over 128 cells a row, interpreted; for Pinball and Gnome Dig, every frame. #3010's branch ran the whole program compiled (HazelJitRun), writes included. The missing mutable cells are not the cause: the games used a pure step there too.</p>"
        "<p><b>The plan:</b> a compiled update writes the store directly, turning its JavaScript value back into Hazel by the type the livelit declares for its model; then the same speed checks as last week.</p>"),
    "meeting": "Nothing to decide: being built. Tell Cyrus this is where our time goes first.",
}

# ---------------------------------------------------------------------------------------------------------------
# 3. Modules
# ---------------------------------------------------------------------------------------------------------------

m4 = {
    "id": "module-types-open", "title": "A module's sum types after the module: opened implicitly, by an explicit open, or reached by qualified names?",
    "asked": "Claude, 2026-12-18 09:20 (review findings 2729/F3, F16, F21)", "ticket": 1075, "tone": "warn", "as_of": NOW,
    "status": "asked of Cyrus in mm (2729/F3), 12-18; Matthew leans to qualified names and/or an explicit open",
    "body": (
        "<p><b>Matthew's lean (12-18), not a decision:</b> \"I personally would favor qualified constructors and/or explicit open. I wonder what Cyrus prefers though.\"</p>"
        "<p><b>Today,</b> on " + PR(2729) + ", after <code>module Common = { type Dir = + N + S } in</code> the rest of the program can write <code>let d = N in case d | N =&gt; 1 | S =&gt; 2 end</code>: every type and constructor of the module is in scope by its bare name; values stay qualified. The review raised three linked points: every module opens its types for all that follows (F3); an opened type silently shadows an outer module in a qualified type name (F16); an opened constructor silently shadows an outer module, breaking field access on it (F21). Two unsoundness findings (F19, F22) may depend on the answer.</p><ul>"
        "<li><b>(a) Qualified constructors only:</b> <code>Common.N</code> where no type is expected; a bare <code>N</code> still works where <code>Common.Dir</code> is expected. F16, F19 and F21 become moot, half of F22 stays. About 100 to 200 lines, best done on Modules II.</li>"
        "<li><b>(b) An explicit open:</b> <code>open Common in let d = N in …</code>. A shadowing the user wrote and can see; F19 and F22 remain. A new expression form, about 300 to 600 lines across ten or more files, and a choice of whether <code>open</code> brings values in too.</li>"
        "<li><b>Both:</b> qualified by default, <code>open M in</code> on top. The review tool's memo recommends (a) first, on Modules II, then (b).</li></ul>"
        "<p>Whichever is chosen is redone against Modules II's signatures (item 3), which replace this <code>let</code> rule.</p>"),
    "meeting": "Which of the three. A language design choice, and Cyrus's to weigh in on.",
}

m29 = {
    "id": "livelit-mvp-modules-50", "title": "Statics.Modules 50 (an alias captured by a later module): fix by part 3's binder sites, or mark it a known bug?",
    "asked": "Claude, 2026-12-22 21:30 (layer A)", "ticket": None, "tone": "warn", "as_of": NOW,
    "status": "known bug for now; moving the stack onto part 3 should settle it",
    "body": (
        "<p><b>Today</b> it is marked a known bug on layer A. An alias <code>A = N.U</code> is captured when a later module <code>N</code> shadows it. Part 3 (" + PR(2495) + ") solves this with binder sites. Porting them alone was a bigger change: resolving paths inside aliases broke FreeTypeHint and cost speed on Html.T.</p>"
        "<p><b>Since Matthew made parts 1-3 a prerequisite</b> (item 3), the stack is being based on our copy of part 3, which brings binder sites with it. That work is running as of 12-23.</p>"),
    "meeting": "None, if basing on part 3 fixes it; otherwise, port binder sites or keep the known bug until part 3 lands.",
}

m32 = {
    "id": "modules-ii-1b-scaling", "title": "Modules II part 1b made 'nested recursive, edit' grow like n^2.51 (limit n^2.45): accept, or find the cause?",
    "asked": "Claude, 2026-12-23 05:45 (our Modules II copies)", "ticket": None, "tone": "good", "as_of": NOW,
    "status": "found and fixed on our copy, 12-23",
    "body": (
        "<p><b>Found and fixed</b> on <code>mm-modules-ii-1b</code> (1ea023f221, CI passes). <code>Typ.leave_scope</code> did its work four times for every function and walked the whole builtins context each time; it now runs once per scope, and <code>let</code> and <code>case</code> share it.</p>"
        "<p><b>The question was:</b> our copy of part 1 on dev passed, but from 1b up, dev's Performance tests scaling check failed.</p>"),
    "meeting": "Offer the fix to Alexander for " + PR(2794) + "?",
}

m33 = {
    "id": "modules-ii-3-roundtrip", "title": "Part 3 drops dev's #2856 round-trip case for a signature type item missing '=': replace it?",
    "asked": "Claude, 2026-12-23 05:45 (our Modules II copies)", "ticket": None, "tone": "warn", "as_of": NOW,
    "status": "open",
    "body": (
        "<p>In a signature, <code>type ?</code> is now a complete abstract member, so <code>1 : {{ type ? x Nat w }}</code> prints with separators and no longer tests a missing '='. Two smaller changes from part 3 come with it: an open written signature counts as not wider, and TypeMember is not a module type in path_head.</p>"),
    "meeting": "Drop the case, or write one that still exercises a missing '='?",
}

# ---------------------------------------------------------------------------------------------------------------
# 4. Merging dev into the livelits branch
# ---------------------------------------------------------------------------------------------------------------

m10 = {
    "id": "livelit-mvp-perf-budgets", "title": "PerfBudgets: lower the budgets to what the livelits branch now runs in?",
    "asked": "Claude, 2026-12-22 13:30 and 17:45 (merging dev into livelits-mvp-core2)", "ticket": None, "tone": "warn", "as_of": NOW,
    "status": "open; PerfBudgets 3 fails on every layer",
    "body": (
        "<p><b>Today</b> every layer fails PerfBudgets 3 and nothing else (besides ColorConfiguration 4, which fails at random). The test fails when a count is more than a quarter under its budget, asking for a lower one.</p><ul>"
        "<li><b>PerfBudgets 3:</b> 16,164 nodes against 23,300; about 17,780 would fit.</li>"
        "<li><b>PerfBudgets 0 and 1</b>, at stage 1 of the merge: 96,438 steps against 227,000, and 270 against 420.</li></ul>"
        "<p>Lowering locks the gain in; keeping the budgets leaves room but hides a slide back toward dev's numbers.</p>"),
    "meeting": "Lower them, or keep them until the stack is final.",
}

m11 = {
    "id": "livelit-mvp-context-inspector", "title": "Dev's ContextInspector, or the branch's with its unfold menu?",
    "asked": "Claude, 2026-12-22 13:30", "ticket": None, "tone": "warn", "as_of": NOW,
    "status": "open; the merge took dev's",
    "body": ("<p>The merge kept dev's ContextInspector, so the branch's unfold menu is gone; ToggleContextUnfold is left with no users, and ConfigurationMode no longer sets gamma_unfold. The menu is not part of the MVP and could come back in its own PR (item 37 asks about it too).</p>"),
    "meeting": "Dev's, dropping the leftovers, or the branch's.",
}

m13 = {
    "id": "livelit-mvp-table-chrome", "title": "Errors on a table's chrome: dev's ErrorSites.located, or the branch's hidden-tile rule?",
    "asked": "Claude, 2026-12-22 16:00", "ticket": None, "tone": "warn", "as_of": NOW, "status": "open",
    "body": ("<p>Dev flags a projector for any error on an unpositioned id; the branch flags only errors on hidden tiles. Tables are not in the MVP. Claude recommends dev's rule.</p>"),
    "meeting": "Which rule.",
}

m30 = {
    "id": "livelit-mvp-shared-ids", "title": "Terms that share an id with the node around them: fix in MakeTerm, or in ErrorSites.located?",
    "asked": "Claude, 2026-12-22 23:40", "ticket": None, "tone": "warn", "as_of": NOW, "status": "open; two tests worked around",
    "body": ("<p>Since the dev merge a term can share its id with its host (dev's hosted kids). Two tests were fixed by working around it (ProblemCollection, TableDecorations), but in the app a table's chrome may still be flagged for an error inside a cell.</p>"),
    "meeting": "Where to fix it, and whether before the PRs.",
}

m14 = {
    "id": "livelit-mvp-test-changes", "title": "Approve the merge's test changes?",
    "asked": "Claude, 2026-12-22 16:00", "ticket": None, "tone": "warn", "as_of": NOW, "status": "open",
    "body": ("<p>Three changes. The slider-only LivelitProj test is deleted, since the branch removed the builtin slider. Widths include toggle_cols. Dev's four known-bug module tests (222, 225, 227, 229) pass under Modules II and became ordinary tests, which stands now that Modules II is kept (item 3).</p>"),
    "meeting": "OK, or which to undo.",
}

m15 = {
    "id": "livelit-mvp-grammar-gen", "title": "Grammar 0: generate the branch's new syntax-tree constructors, or exempt them?",
    "asked": "Claude, 2026-12-22 17:45", "ticket": None, "tone": "warn", "as_of": NOW, "status": "open",
    "body": ("<p>Dev's test that the type generator reaches every constructor fails on Bind, Quote, Unquote, SigItemTypeAbstract and SigItemModule. Generating one needs printer support; exempting one is a line. Claude recommends generating Bind (the do-syntax is in the MVP) and exempting the rest.</p>"),
    "meeting": "Generate, exempt, or split as recommended.",
}

m17 = {
    "id": "livelit-mvp-scroll-width", "title": "Scroll width: dev's per-code-box sizing, or the branch's grow-only measure?",
    "asked": "Claude, 2026-12-22 17:45", "ticket": None, "tone": "warn", "as_of": NOW, "status": "open; the merge took dev's",
    "body": ("<p>The merge took dev's per-box sizing (#2995) and dropped the branch's grow-only --main-scroll-width, which had cut the cost of re-measuring. Claude recommends dev's, and measuring that cost again later.</p>"),
    "meeting": "Dev's or the branch's.",
}

m18 = {
    "id": "livelit-mvp-deeplink-panel", "title": "Should a deep link's ?panel= open that panel in every editor mode's sidebar?",
    "asked": "Claude, 2026-12-22 17:45", "ticket": None, "tone": "warn", "as_of": NOW, "status": "open; every mode, for now",
    "body": ("<p>Dev made sidebar state per mode, and settings load before the mode is known, so the merge applies ?panel= to every mode.</p>"),
    "meeting": "Every mode, or the first mode shown.",
}

m31 = {
    "id": "livelit-mvp-fullview", "title": "The inspector's full view: always break a module type per member (dev), or keep one that fits on a line (branch)?",
    "asked": "Claude, 2026-12-22 23:40", "ticket": None, "tone": "warn", "as_of": NOW, "status": "open; dev's, for now",
    "body": ("<p>The merge follows dev's rule, and TypToSegment.FullView 0 was changed to match.</p>"),
    "meeting": "Dev's or the branch's.",
}

# ---------------------------------------------------------------------------------------------------------------
# 5. The jit and the games
# ---------------------------------------------------------------------------------------------------------------

m19 = {
    "id": "livelit-mvp-jit-default", "title": "The livelit jit: on by default, with a Settings toggle?",
    "asked": "Claude, 2026-12-22 18:22 (layer C)", "ticket": None, "tone": "warn", "as_of": NOW, "status": "open; on, no toggle",
    "body": ("<p>Layer C compiles livelit view and update code (from #2817, with no DefStatics and no #2469). <code>HazelJitValue.enabled</code> is true and no toggle was ported. Claude recommends on by default with a toggle, so a reviewer can compare the two.</p>"),
    "meeting": "On or off; toggle or not.",
}

m20 = {
    "id": "livelit-mvp-jit-tests", "title": "Port the jit tests (Test_HazelJit and Test_HazelJit_Agree, about 3,600 lines) into layer C?",
    "asked": "Claude, 2026-12-22 18:22 (layer C)", "ticket": None, "tone": "warn", "as_of": NOW, "status": "open; none ported",
    "body": ("<p>Without them CI has no jit-specific tests. Claude recommends porting the agreement tests that cover view and update code, and leaving the rest for the full jit PR.</p>"),
    "meeting": "All, some, or rely on a browser check.",
}

m21 = {
    "id": "livelit-mvp-jit-sint", "title": "Compiled SInt is 64 bits; dev's interpreter's SInt is an OCaml int. Align which way?",
    "asked": "Claude, 2026-12-22 18:22 (layer C)", "ticket": None, "tone": "warn", "as_of": NOW, "status": "open",
    "body": ("<p>SInt was settled on 11-19 as 64 bits, but dev's interpreter uses a native int: 63 bits natively, 32 under JavaScript. The jit and the interpreter disagree at the edges.</p>"),
    "meeting": "The interpreter to 64 bits, the jit to native int, or leave it.",
}

d6 = {
    "id": "games-when", "title": "How is the games' play checked?",
    "asked": "Claude, 2026-12-17 10:20", "ticket": 1074, "tone": "warn", "as_of": NOW,
    "status": "ported on layer E; play unchecked by eye",
    "body": (
        "<p><b>Today</b> Pinball and Gnome Dig are ported to the new form on layer E. Each step is <code>do m &lt;- foreign_get(r) in do _u &lt;- foreign_set(r, step_state(m)(a)) in Pure(r)</code>. Gnome World, on " + PR(3202) + "'s branch, is not ported.</p>"
        "<p><b>The difficulty:</b> Claude cannot watch a game play, since the app's browser runs no animation frames while its pane is hidden. So a game needs Matthew's eyes, or a play check on GitHub.</p>"),
    "meeting": "Is a play check in CI worth building before the games' PR?",
}

m27 = {
    "id": "livelit-mvp-subs", "title": "Should the editor run a livelit's subscriptions (animation frames, timers)?",
    "asked": "Claude, 2026-12-22 20:50 (layer E)", "ticket": None, "tone": "warn", "as_of": NOW, "status": "open; buttons only",
    "body": ("<p>The stack does not run a livelit's subscriptions, so Pinball and Gnome Dig move only by buttons (a frame, a second). Interpreted, a frame costs about 145-150 ms, so real-time play also needs compiled writes to foreign data (item 13).</p>"),
    "meeting": "Run subscriptions in the MVP, or buttons only.",
}

m28 = {
    "id": "livelit-mvp-dig-canvas", "title": "Gnome Dig's drawing: bring hazel-canvas (Attr.ops_rev) into the stack, or keep the SVG stand-in?",
    "asked": "Claude, 2026-12-22 20:50 (layer E)", "ticket": None, "tone": "warn", "as_of": NOW, "status": "open; SVG",
    "body": ("<p>Layer E draws Dig in SVG, one square per cell. The canvas drawing and the scene (trees, roots, burrows, about 700 lines) were left out.</p>"),
    "meeting": "Canvas or SVG for the MVP.",
}

# ---------------------------------------------------------------------------------------------------------------
# 6. Review findings on other pull requests
# ---------------------------------------------------------------------------------------------------------------

m1 = {
    "id": "load-timeline-gate", "title": "The load's timeline after loading: shown to everyone, behind a flag, or on the loading screen only?",
    "asked": "Claude, 2026-12-18 09:20 (review finding 3273/F1)", "ticket": 1075, "tone": "good", "as_of": NOW,
    "status": "answered 12-18: behind the performance HUD's flag",
    "body": (
        ANS("12-18", "\"gate behind URL flag, like we do for HUD --- or maybe HUD covers it too, so we just have one flag for all of the HUD stuff about performance\"") +
        "<p><b>The question.</b> On " + PR(3273) + " a card of the load's phases and times stayed at the bottom right for 8 seconds after every load, for every user, and a table of them went to the console.</p>"
        "<p><b>What follows:</b> the card and the table appear only when the performance HUD's flag is on, spelled as " + PR(2818) + " spells it, so one flag covers both once that lands. The phases still show under the loading nut and stay in <code>window.hazelLoadTimeline</code>.</p>"),
    "meeting": "One flag for every performance overlay: is a URL flag enough, or should the Flags slide's setting turn it on too?",
}

m2 = {
    "id": "explainer-guard", "title": "The explainer's crash guard: skip colouring for any unmeasured term, or only under a projector?",
    "asked": "Claude, 2026-12-18 09:20 (review finding 2810/F1)", "ticket": 1075, "tone": "good", "as_of": NOW,
    "status": "answered 12-18: the broad guard, for now",
    "body": (
        ANS("12-18", "\"Okay, agree with reviewer for now, Try a broad guard.\"") +
        "<p><b>The question.</b> " + PR(2810) + " stops the page failing when the caret is on a livelit: <code>Highlight.color</code> answers no colours for a term whose top tile was never measured. That holds for every caller, so a real measurement bug elsewhere now shows as a missing highlight, not an error.</p>"),
    "meeting": "\"For now\": what would make us narrow it? A count of skipped highlights in a debug panel would show whether real bugs are hidden.",
}

m3 = {
    "id": "inspectors-overlap", "title": "The expanded cursor inspector and the context inspector overlap: stack them, or let opening one close the other?",
    "asked": "Claude, 2026-12-18 09:20 (review finding 2676/F28)", "ticket": 1075, "tone": "good", "as_of": NOW,
    "status": "answered 12-18: stack them, to try",
    "body": (
        ANS("12-18", "\"Let's try stacking first, and see how we feel about it.\"") +
        "<p><b>The question.</b> On " + PR(2676) + " both panels sit at the bottom of the page at the same depth, so the context inspector covers the end of the expanded panel's last lines. Stacked, they have not yet been seen by eye.</p>"),
    "meeting": "How stacking feels in use, on the branch's build.",
}

m5 = {
    "id": "load-crash", "title": "A saved document whose loading crashes the parser: fail loudly, load empty with a notice, or stay as is?",
    "asked": "Claude, 2026-12-18 14:31 (review finding 2610/F4)", "ticket": 1075, "tone": "warn", "as_of": NOW,
    "status": "open",
    "body": (
        "<p><b>Today,</b> on " + PR(2610) + ", inserting a saved document's characters while the page loads can overflow the stack or fail an assertion, and a catch-all hides it. <code>Parser.to_zipper</code> has the same catch-all.</p><ul>"
        "<li><b>(a) Fail loudly:</b> the error reaches the console, and the page does not load the document.</li>"
        "<li><b>(b) Catch by name where the backup is loaded:</b> <code>PersistentZipper.from_backup_text</code> catches <code>Stack_overflow</code> and <code>Assert_failure</code> only, and loads an empty buffer that says \"PARSE CRASHED\". Recommended by the agent that read the code.</li>"
        "<li><b>(c) Stay as is.</b></li></ul>"),
    "meeting": "Which of the three.",
}

m6 = {
    "id": "gamma-unfold", "title": "An unfolded context entry in the cursor inspector: the definition as written, or with its aliases expanded?",
    "asked": "Claude, 2026-12-18 14:31 (review finding 2698/F9)", "ticket": 1075, "tone": "warn", "as_of": NOW,
    "status": "open",
    "body": (
        "<p><b>Today,</b> on " + PR(2698) + ", a long context entry has a toggle that unfolds it over several lines; a type alias unfolds to its definition as written, its aliases left as names. The other choice also expands those aliases.</p>"),
    "meeting": "As written, or expanded.",
}

S_MVP = [m7, m8, m12, m9]
S_FOREIGN = [d1, d2, d3, d8, d4, d5, d7, m34, m25]
S_MODULES = [m4, m29, m32, m33]
S_MERGE = [m10, m11, m13, m30, m14, m15, m17, m18, m31]
S_JIT = [m19, m20, m21, d6, m27, m28]
S_REVIEWS = [m1, m2, m3, m5, m6]
DECIDED = []

A = {
    "report": 103,
    "meeting": "2026-12-23",
    "meeting_time": "with Cyrus, not yet set (usually Wednesday 10:00 MST)",
    "started": "2026-12-17",
    "updated": UPDATED,
    "page_title": "Decisions to Revisit",
    "title": "Decisions to revisit with Cyrus",
    "sub": ("The design questions Claude has put to Matthew since 12-17, most of them while building the livelits MVP. Each item gives the choices, Matthew's answer if he gave one, and what to ask Cyrus. "
            "<b>Our focus now (12-23): recovering last week's speed,</b> by letting compiled livelit updates write foreign data (item 13). "
            "Of 37, 10 are answered or fixed and 27 open. The ones that are Cyrus's to weigh in on: how a module's types are opened, how foreign data is read and kept, and whether a query value needs a real type. "
            "<br>" + TRY_FOREIGN),
    "outline": {
        "title": "Outline",
        "intro": "Six sections, by topic. Each opens with where it stands.",
        "points": [
            {"text": "<b>Now: recovering last week's speed.</b> On the MVP stack an update that writes foreign data falls back to the interpreter; making those writes compiled comes first (item 13)."},
            {"text": "<b>1. The livelits MVP's scope.</b> Settled by Matthew: port to dev without the modular editors, leave the mutable cells out, and land Modules II parts 1-3 first. To confirm with Cyrus; one smaller question on projector shapes."},
            {"text": "<b>2. Foreign data.</b> Built: new, set and get, and reads by ordinary syntax that become queries. Open: where state is kept and what survives a reload or undo, the rate syntax, and whether a query value needs a real type."},
            {"text": "<b>3. Modules.</b> One question for Cyrus (how a module's types are opened). Part 1b's scaling regression is found and fixed on our copy; part 3 should settle the one test still failing."},
            {"text": "<b>4. Merging dev into the livelits branch.</b> Nine small choices the merge made, most of them dev's way. Each needs a yes or a no."},
            {"text": "<b>5. The jit and the games.</b> Whether the jit is on by default and tested; whether the editor runs a livelit's timers, which real-time play needs."},
            {"text": "<b>6. Review findings on other PRs.</b> Three answered 12-18, two open."},
        ],
    },
    "short": [
        "<b>Our focus now:</b> compiled writes to foreign data, to recover last week's speed (item 13).",
        "<b>The MVP's scope is settled</b> by Matthew; it needs Cyrus's agreement, chiefly on landing Modules II parts 1-3 first.",
        "<b>Foreign data works</b> on the stack; how it is kept, and how a query is typed, are open.",
        "<b>Modules:</b> the open question is how a module's types are opened, Cyrus's to weigh in on.",
        "<b>Dev merge:</b> nine yes-or-no choices.",
        "<b>The jit and the games:</b> four choices, and how play gets checked.",
        "<b>Reviews:</b> two open choices on other PRs.",
    ],
    "sections": [
        {"id": "mvp", "title": "1. The livelits MVP: what it is, and what it rests on",
         "intro": "All three of Matthew's scope decisions are made and built; they are here to confirm with Cyrus. The MVP stack: " + STACK + ", cut from dev.",
         "items": S_MVP, "next": ["Confirm the scope with Cyrus, and who lands Modules II parts 1-3.", "Open the stack's PRs once it sits on part 3."]},
        {"id": "foreign", "title": "2. Foreign data in livelits",
         "intro": "The commands and the query reads are built (" + RL(101) + ", item 1, and the MVP's layer D). Five questions are open, about keeping state and typing queries. " + TRY_FOREIGN + " The newest build of layer D, opened at its slide <i>Foreign: Data Beside the Program</i>: a livelit's state kept beside the program, not in its text.",
         "items": S_FOREIGN, "next": ["Bring the open questions to Cyrus, the query type (item 5) and keeping state (item 7) first."]},
        {"id": "modules", "title": "3. Modules",
         "intro": "One design question for Cyrus; the rest is work on our copies of Alexander's Modules II.",
         "items": S_MODULES, "next": ["Cyrus's view on opening a module's types.", "Offer the part 1b fix to Alexander."]},
        {"id": "merge", "title": "4. Merging dev into the livelits branch",
         "intro": "Where dev and the branch disagreed, the merge had to pick. Each item says which way it went.",
         "items": S_MERGE, "next": ["A yes or a no on each; undo the ones that get a no."]},
        {"id": "jit-games", "title": "5. The jit and the games",
         "intro": "Layer C compiles view and update code; layer E ports Pinball and Gnome Dig to foreign data. Both run, without timers.",
         "items": S_JIT, "next": ["Decide on subscriptions and compiled writes together: real-time play needs both."]},
        {"id": "reviews", "title": "6. Review findings on other pull requests",
         "intro": "Design questions the project's review tool (Mergemageddon) raised on Matthew's PRs, put to him on 12-18.",
         "items": S_REVIEWS, "next": ["Build the answered ones; decide the two open ones."]},
    ],
    "if_time": [],
    "method": [
        "A question is added here in the turn it is asked, in its topic's section. <b>Matthew's answers are quoted</b>, with the time he gave them; \"Best guess\" is Claude's lean and nothing more. Requests for a go-ahead (to merge, to record a review decision) are not design questions and are not listed.",
        "Rewritten top to bottom on 2026-12-23: sections by topic; questions asked twice (on #3010's branch, then again on the MVP stack) folded into one item each.",
        "<b>Sentence highlights:</b> click any sentence to mark it pre discussion; again, post discussion; again, not highlighted. <b>Each item has a <i>copy item</i> chip:</b> it copies the item's number, id, title and link.",
    ],
    "decided": DECIDED,
}
A["items"] = [it for s in A["sections"] for it in s["items"]]
json.dump(A, open(os.path.join(HERE, "agenda.json"), "w"), ensure_ascii=False, indent=1)
print("wrote agenda.json:", len(A["items"]), "questions")
