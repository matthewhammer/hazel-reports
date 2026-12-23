#!/usr/bin/env python3
"""Writes 103/data/agenda.json (^report(103): the decision questions Claude asks Matthew, kept for him to revisit with
Cyrus). Matthew, 2026-12-17: "put each decision question you ask me into a new WIP report, I will share it with Cyrus
next week to revisit each one. The A vs B is the first to add." The page uses the agenda's format (103/drivers/gen103.py,
from ^report(101)'s): an item a question. For each: what was asked and when, the choices, Matthew's answer if he gave
one (in the body, dated), Claude's lean (guess), and what to revisit with Cyrus (meeting). When he and Cyrus settle
one, it goes in that item's "decided" and in DECIDED.
ADD A QUESTION HERE THE SAME TURN IT IS ASKED, then: python3 tools/publish_agenda.py 103 "what changed"."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
R = lambda n: f'<code class="ref"><b>^report(</b>{n}<b>)</b></code>'
RL = lambda n: f'<a href="../{n:03d}/">{R(n)}</a>'
T = lambda n: f'<code class="ref"><b>^ticket(</b>{n}<b>)</b></code>'
DEMO = lambda url, label: f'<a class="demo" href="{url}">▶ {label}</a>'
# the page's stamp is the clock's when this runs, never typed: typed stamps ran ahead of the clock twice on 2026-12-18
import subprocess
UPDATED = subprocess.run(["date", "+%Y-%m-%d %H:%M %Z"], capture_output=True, text=True).stdout.strip()
SLIDE = "https://build.hazel.org/trial/994-pinball-livelit/?slide=livelits-foreign-data-beside-the-program&fresh=1"
ANS = lambda when, words: f'<p><b>Matthew\'s answer ({when}):</b> {words}</p>'

d1 = {
    "id": "queries-a-or-b", "title": "How does a read of foreign data, written as ordinary Hazel, become a query: by the livelit use (A), or by a type (B)?",
    "asked": "Claude, 2026-12-17 10:20", "ticket": 1071, "tone": "good", "as_of": "2026-12-17 11:25 MST",
    "status": "answered 12-17: both; built 12-17 for field reads and case, not for a query used as a plain value",
    "body": (
        "<p><b>The question.</b> Matthew (12-17): accesses outside the livelit should \"do a query with regular Hazel syntax for field projection, or pattern match\", and by elaboration \"become a special form of foreign_get, with a projection given somehow (a pure function?), and a request for how often it's updated for that context in the notebook\". The special form exists: <code>foreign_query(ref, projection, period)</code>. What was open is who turns <code>tape(1.).rows</code> into it.</p><ul>"
        "<li><b>(A) The livelit use.</b> The use's expansion takes the projection, and statics elaborates <code>tape(1.).rows</code> to <code>tape(fun g -> g.rows, 1.)</code> by the livelit's declared Expansion type. Smaller, and local to livelit uses.</li>"
        "<li><b>(B) A type.</b> Foreign values have a type of their own, so any projection or match on an expression of that type becomes a query. Reaches reads that pass through lets and functions.</li></ul>"
        + ANS("12-17 ~10:45", "\"Both A and B --- we want both cases to work that way.\"") +
        f"<p><b>Built 12-17</b> (on #3010's branch, build adf58ff). {DEMO(SLIDE, 'the slide')}</p><ul>"
        "<li><b>A query value is a labeled tuple, by convention:</b> <code>(foreign_ref = ForeignRef, period = Float, project = Grid -> T)</code>. No new kind of type: Hazel has no type constructors that take arguments, and adding one touches every match on types in the checker.</li>"
        "<li><b>A:</b> the slide's livelit <code>expand</code> returns a query value, so <code>tape(1.)</code> is a query, not yet an answer. Its projection gives the program a record, <code>(grid = g, rows = length(g))</code>.</li>"
        "<li><b>B:</b> wherever an expression has a query type, also after a <code>let</code> (the slide reads through one; a function's typed parameter goes by the same rule and is not yet tried), the checker types <code>e.rows</code> against T and elaborates it to <code>foreign_query(e.foreign_ref, fun v -> e.project(v).rows, e.period)</code>; a <code>case</code> on it goes the same way, its rules inside the projection. Each read is one call site, answered at its own period.</li>"
        "<li><b>Measured on the slide:</b> a field read and a case at 1 second followed three clicks (201, 301, 401, 402 rows); a field read at 5 seconds held 301 through two of them, then read 402 by itself. No write to the text.</li>"
        "<li><b>A chain</b> <code>e.a.b</code> is one query for <code>e.a</code> and an ordinary read of <code>.b</code> on its answer: the same value, a smaller projection.</li>"
        "<li><b>The compiled program keeps the ref's value per call site, not the answer,</b> and applies the projection at each run: an elaborated projection closes over the program's variables, which differ from one call to the next.</li>"
        "<li><b>Not built: a query used where a plain value is expected</b>, as in <code>length(tape(1.))</code>. That is item 7.</li>"
        "<li><b>A cost of the convention:</b> a program can no longer take a query value apart with a <code>case</code>; its three fields are still read with a dot.</li></ul>"),
    "guess": "the labeled-tuple convention first, since it needs no new type former; a real type for foreign values later if the convention leaks (a program can build or take apart a query value by hand).", "guess_at": "2026-12-17",
    "meeting": "Is a labeled-tuple convention acceptable for query values, or should there be a real type?",
}

d2 = {
    "id": "get-set-and-reads", "title": "Which commands read and write foreign data, and how does the program read it?",
    "asked": "Claude, 2026-12-17 09:10", "ticket": 1071, "tone": "good", "as_of": "2026-12-17 10:40 MST",
    "status": "answered 12-17; built except the elaboration",
    "body": (
        "<p><b>The question.</b> Matthew named <code>foreign_new</code> (an effect in a livelit's init that allocates the id and answers a <code>ForeignRef</code>). Claude proposed two more commands by analogy with splices, <code>foreign_get(ref)</code> and <code>foreign_set(ref, value)</code>, and that the program read with <code>foreign_get</code> too.</p>"
        + ANS("12-17 ~09:20", "\"it's fine to have foreign_set and foreign_new, but instead of just an explicit monadic _get, which makes sense within the livelit update code, for instance, we want the accesses (especially outside the livelit) to do a \\\"query\\\" with regular Hazel syntax for field projection, or pattern match, etc --- and then at some level, elaboration? those become a special form of foreign_get --- with a projection given somehow (a pure function?), and a request for how often it's updated for that context in the notebook.\"") +
        f"<p><b>Built</b> (on #3010's branch): <code>foreign_new</code>, <code>foreign_set</code>, <code>foreign_get</code> as commands (get in update and in view), and <code>foreign_query(ref, projection, period)</code> as the special form, each call site answered at its own period. {DEMO(SLIDE, 'the slide')} The elaboration from ordinary syntax is the item above.</p>"),
    "meeting": "Is one name, foreign_get, right for both update and view? Its result type is left unknown so that it can serve both command types.",
}

d3 = {
    "id": "what-the-text-holds", "title": "What does a use's text hold for a ForeignRef: the id and a value, or the id alone?",
    "asked": "Claude, 2026-12-17 10:20", "ticket": 1073, "tone": "warn", "as_of": "2026-12-17 10:40 MST",
    "status": "open",
    "body": (
        "<p><b>Today</b> a ref is written <code>ForeignRef(id, value)</code>: it carries the value as the text last recorded it, as a <code>SpliceRef</code> carries its splice's. So a reload, an undo and the worker's run all see that recorded value, and a livelit whose first value is large has it in the text. The slide avoids this by starting its tape empty: <code>ForeignRef(\"0b6f…\", [])</code>.</p>"
        "<p><b>Found 12-17, porting Pinball:</b> a state behind a ref has no type of its own when carried back from JavaScript, since the model's type is now just the ref: a snapshot of Pinball's state read <code>board = 0</code> as an Int, not a Float. Nothing writes that back today; whatever the text is to hold, the ref will need the state's type.</p>"
        "<p><b>To hold the id alone, three answers are needed:</b></p><ul>"
        "<li><b>A reload:</b> what does the ref hold? Nothing, unless the store is kept somewhere that outlives the page.</li>"
        "<li><b>An undo:</b> does it touch foreign data at all?</li>"
        "<li><b>The worker's run, and the program's own result at the bottom:</b> a hole for a ref with no value, or the last checkpoint's value sent to the worker?</li></ul>"),
    "guess": "keep the carried value as an optional snapshot (what a reload and the worker see), written only when the program asks for one; an undo leaves foreign data alone.", "guess_at": "2026-12-17",
    "meeting": "The three answers above: reload, undo, the worker's run.",
}

d4 = {
    "id": "model-beside-the-ref", "title": "When a model holds a ref and other fields, are the other fields written to the text when they change? Is each ref's data kept under its own id?",
    "asked": "Claude, 2026-12-17 10:05", "ticket": 1073, "tone": "warn", "as_of": "2026-12-17 10:40 MST",
    "status": "open",
    "body": (
        "<p><b>Today</b> a model such as <code>(grid = ForeignRef(..), shown = 40)</code> is kept foreign as a whole, under the first ref's id (^ticket(1070)). A field that is not a ref, like <code>shown</code>, changes in the store only: the text keeps its old value, so a reload loses the change. And two refs in one model share one store entry.</p>"),
    "guess": "a field that is not a ref is the model's, so a change to it is written to the text as for any livelit, the ref's data never; each ref's data under its own id, so two uses can share a ref.", "guess_at": "2026-12-17",
    "meeting": "Both parts. The second decides whether two livelits can hold the same ref.",
}

d5 = {
    "id": "period-syntax", "title": "How does a context say how often it wants a query answered?",
    "asked": "Claude, 2026-12-17 10:20", "ticket": 1071, "tone": "warn", "as_of": "2026-12-17 10:40 MST",
    "status": "open; today it is the Float the use is applied to",
    "body": (
        "<p><b>Today</b> the program writes <code>tape(1.)</code> and <code>tape(5.)</code>: the use is a function of how stale an answer may be, in seconds. The slide's two contexts are answered at their own rates (measured: the 5-second one held its answer through three clicks, then caught up by itself). With query values (the first item) the period is a field of the query.</p>"
        "<p><b>Open:</b> is an argument the right syntax, or should the period come from the context (a cell, a livelit, a probe), or have a default when none is given?</p>"),
    "meeting": "The syntax, and whether there is a default period.",
}

d6 = {
    "id": "games-when", "title": "When do Pinball and the Gnome games move to the new form, and how is their play checked?",
    "asked": "Claude, 2026-12-17 10:20", "ticket": 1074, "tone": "warn", "as_of": "2026-12-17 10:40 MST",
    "status": "open; not started",
    "body": (
        "<p><b>Today</b> the three games are still written <code>foreign(key, snapshot)</code> with a slide's own identity function, and the editor still looks for that application. Moving them means changing the scripts that write Pinball's and Gnome Dig's slides, and Gnome World on #3202's branch; only then can the old search be deleted.</p>"
        "<p><b>The difficulty:</b> Claude cannot watch a game play (the app's browser runs no animation frames while its pane is hidden), so a port needs Matthew's eyes or a play check on GitHub.</p>"),
    "meeting": "Before or after the query elaboration lands? And is a play check in CI worth building first?",
}

DECIDED = []
d7 = {
    "id": "query-as-plain-value", "title": "A query used where a plain value is expected: is it read silently, or must the program say so?",
    "asked": "Claude, 2026-12-17 11:25", "ticket": 1071, "tone": "warn", "as_of": "2026-12-17 11:25 MST",
    "status": "open; today it is a type error",
    "body": (
        "<p><b>Today</b> a field read and a <code>case</code> on a query read the data. Passing the query itself where its answer is expected does not: <code>length(tape(1.))</code> is a type error when the answer is a list, since <code>tape(1.)</code> is a record of three fields.</p><ul>"
        "<li><b>(a) Silently.</b> Where the checker expects a T and finds a query for a T, it elaborates a read with the whole projection. It touches the consistency check, which every expression goes through, and it makes a function that wants the query itself (to pass it on unread) ambiguous with one that wants its answer.</li>"
        "<li><b>(b) The program says so.</b> One more reserved field, say <code>q.now</code>, reads the whole answer. Nothing implicit; one name to learn.</li>"
        "<li><b>(c) Neither.</b> The livelit's projection always answers a record, and the program reads its fields. This is what the slide does.</li></ul>"),
    "guess": "(c) for now, then (b); (a) only if reads through a field prove too heavy in the games' slides.", "guess_at": "2026-12-17",
    "meeting": "Which of the three; and if (a), does a typed function parameter of query type still receive the query unread?",
}

PR = lambda n: f'<a href="https://github.com/hazelgrove/hazel/pull/{n}">#{n}</a>'

m1 = {
    "id": "load-timeline-gate", "title": "The load's timeline after loading: shown to everyone, gated, or on the loading screen only?",
    "asked": "Claude, 2026-12-18 09:20 (from review finding 3273/F1)", "ticket": 1075, "tone": "good", "as_of": "2026-12-18 09:31 MST",
    "status": "answered 12-18: behind the performance HUD's flag; being built",
    "body": (
        f"<p><b>The question.</b> On {PR(3273)} the load's phases and times stay in a card at the bottom right for 8 seconds, then fade for 1.5, and a table of them is logged to the console, on every load for every user. The review asked whether that should be gated.</p><ul>"
        "<li><b>Always, as now:</b> a slow load is seen at once; the card covers part of the page for classroom users too.</li>"
        "<li><b>Gated</b> (a URL flag, a setting, or preview hosts only): loads stay clean; the phases still show under the loading nut and are still kept in <code>window.hazelLoadTimeline</code>. The review's recommendation.</li>"
        "<li><b>Loading screen only:</b> no card after loading at all.</li></ul>"
        + ANS("12-18, between 09:20 and 09:31", "\"gate behind URL flag, like we do for HUD --- or maybe HUD covers it too, so we just have one flag for all of the HUD stuff about performance\"") +
        f"<p><b>What follows:</b> the card and the console table appear only when the performance HUD's flag is on, spelled as {PR(2818)} (the frame-rate HUD) spells it, so one flag covers both when that lands.</p>"),
    "meeting": "One flag for every performance overlay (frame rate, load phases, and what comes later): is a URL flag enough, or should the Flags slide's setting turn it on too?",
}

m2 = {
    "id": "explainer-guard", "title": "The explainer's crash guard: skip colouring for any unmeasured term, or only for terms under a projector?",
    "asked": "Claude, 2026-12-18 09:20 (from review finding 2810/F1)", "ticket": 1075, "tone": "good", "as_of": "2026-12-18 09:31 MST",
    "status": "answered 12-18: the broad guard, for now",
    "body": (
        f"<p><b>The question.</b> {PR(2810)} stops the page failing when the caret is on a livelit: <code>Highlight.color</code> answers no colours for a term with an unmeasured top-level tile. That holds for every caller, so a genuine layout-measurement bug elsewhere now shows as a missing highlight, not an error.</p><ul>"
        "<li><b>Broad guard:</b> simple, and as two other overlays already behave; hides real measurement bugs. The review's recommendation.</li>"
        "<li><b>Projector-only:</b> other measurement bugs still fail fast; the suppression is tied to detecting a projector.</li></ul>"
        + ANS("12-18, between 09:20 and 09:31", "\"Okay, agree with reviewer for now, Try a broad guard.\"")),
    "guess": "the broad guard, with a comment at the guard saying the choice is deliberate and what it can hide.", "guess_at": "2026-12-18",
    "meeting": "\"For now\": what would make us narrow it? A count of skipped highlights, shown in a debug panel, would tell us whether real bugs are being hidden.",
}

m3 = {
    "id": "inspectors-overlap", "title": "The expanded cursor inspector and the context inspector overlap when both are open: stack them, or let opening one close the other?",
    "asked": "Claude, 2026-12-18 09:20 (from review finding 2676/F28)", "ticket": 1075, "tone": "good", "as_of": "2026-12-18 09:31 MST",
    "status": "answered 12-18: stack them first; being built, unseen by eye",
    "body": (
        f"<p><b>The question.</b> On {PR(2676)} both panels sit at the bottom of the page at the same depth, so the context inspector covers the left end of the expanded panel's last lines.</p>"
        + ANS("12-18, between 09:20 and 09:31", "\"Let's try stacking first, and see how we feel about it.\"")),
    "meeting": "How stacking feels in use, once it can be tried on the branch's build.",
}

m4 = {
    "id": "module-types-open", "title": "A module's sum types after the module: opened implicitly, opened by an explicit open, or reached by qualified names?",
    "asked": "Claude, 2026-12-18 09:20 (from review findings 2729/F3, F16, F21)", "ticket": 1075, "tone": "warn", "as_of": "2026-12-18 09:31 MST",
    "status": "asked of Cyrus in mm (2729/F3) on Matthew's word, 2026-12-18 19:38; Matthew leans to qualified constructors and/or an explicit open",
    "body": (
        f"<p><b>The question.</b> {PR(2729)} makes a module's sum types and their constructors usable after the module, \"as if defined here\". The review raised three linked points: every module opens its types for all that follows (F3); an opened type silently shadows an earlier outer module in a qualified type name (F16); an opened constructor silently shadows an earlier outer module, breaking field access on it (F21). Two findings of unsoundness (F19: opened types escape a local module's scope; F22: shadowed types in a module leave opened recursive sums open to capture) may depend on the answer.</p><ul>"
        "<li><b>Implicit open, as now.</b></li>"
        "<li><b>An explicit open.</b></li>"
        "<li><b>Qualified constructors only.</b></li></ul>"
        "<p><b>Matthew's lean (12-18, between 09:20 and 09:31), not a decision:</b> \"I personally would favor qualified constructors and/or explicit open. I wonder what Cyrus prefers though.\"</p>"
        "<p><b>What each choice changes</b> (read from the code on the pull request's branch, 12-18; nothing in its design has changed):</p>"
        "<p><b>Now.</b> After <code>module Common = { type Dir = + N + S } in</code>, the rest of the program can write <code>let d = N in case d | N =&gt; 1 | S =&gt; 2 end</code>: every type item and constructor of the module is in scope by its bare name; values stay qualified.</p><ul>"
        "<li><b>(a) Qualified constructors only.</b> <code>let d = Common.N in</code> where no type is expected; a bare <code>N</code> still works where <code>Common.Dir</code> is expected, as on dev. F16, F19 and F21 become moot; half of F22 remains (a qualified type must still not name the module's renamed inner items). The opening code in the checker's <code>let</code> rule goes; new work is the checking of <code>M.C</code> in expressions and patterns, estimated at 100 to 200 lines, best done on the Modules II stack.</li>"
        "<li><b>(b) An explicit open.</b> <code>open Common in let d = N in …</code>. F16 and F21 change in kind (a shadowing the user wrote and can see, scoped); F19 and F22 remain, and the fixes pushed 12-18 carry over. Nearly all of the pull request's machinery is kept, moved to the new form; new work is a new expression form, estimated at 300 to 600 lines across ten or more files, and a choice of whether <code>open</code> brings values in too.</li>"
        "<li><b>Both.</b> Qualified by default, with <code>open M in</code> as the convenience on top: nothing enters scope unasked. The review tool's own memo recommends (a) first, on Modules II, then (b).</li></ul>"
        "<p>Whichever is chosen is redone against Modules II's signatures, since that work replaces this <code>let</code> rule.</p>"),
    "meeting": "Which of the three; this is a language design choice, and Cyrus's to weigh in on.",
}

m5 = {
    "id": "load-crash", "title": "A saved document whose loading crashes the parser: fail loudly, load empty with a notice, or stay as is?",
    "asked": "Claude, 2026-12-18 14:31 (from review finding 2610/F4)", "ticket": 1075, "tone": "warn", "as_of": "2026-12-18 14:31 MST",
    "status": "open; no code changed",
    "body": (
        f"<p><b>The question.</b> On {PR(2610)}, inserting a saved document's characters can hit a stack overflow or a failed assertion while the page loads. Today a catch-all hides it. <code>Parser.to_zipper</code> has the same catch-all.</p><ul>"
        "<li><b>(a) Fail loudly at boot.</b> The error reaches the console and the page does not load the document.</li>"
        "<li><b>(b) Re-raise in the parser; catch by name where the backup text is loaded.</b> <code>PersistentZipper.from_backup_text</code> catches <code>Stack_overflow</code> and <code>Assert_failure</code> only, and loads an empty buffer that says \"PARSE CRASHED\". The agent that read the code recommends this one.</li>"
        "<li><b>(c) Stay as is.</b></li></ul>"),
    "meeting": "Which of the three.",
}

m6 = {
    "id": "gamma-unfold", "title": "An unfolded context entry in the cursor inspector: the definition as written, or with its aliases expanded?",
    "asked": "Claude, 2026-12-18 14:31 (from review finding 2698/F9)", "ticket": 1075, "tone": "warn", "as_of": "2026-12-18 14:31 MST",
    "status": "open; no code changed",
    "body": (
        f"<p><b>The question.</b> {PR(2698)} gives a long context entry a toggle that unfolds it over several lines. For a type alias, the unfolded text is the alias's definition as written.</p><ul>"
        "<li><b>Layout only, as now.</b> The same definition, on several lines; aliases inside it stay as names.</li>"
        "<li><b>Also expand aliases.</b> The unfolded entry shows the type with the aliases inside it replaced by their definitions.</li></ul>"),
    "meeting": "Which of the two.",
}

m7 = {
    "id": "livelit-mvp-editors", "title": "The livelits MVP: port its jit view and update to dev's editor model, or bring the modular editors (#2469) along?",
    "asked": "Claude, 2026-12-22 08:46 (from the survey of the livelit branches against Matthew's 12-22 MVP)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 08:46 MST",
    "status": "answered (Matthew, 2026-12-22, accepting Claude's recommendation): port to dev, in stages; stop and ask if the jit needs DefStatics or more of #2469 than projector-view plumbing",
    "body": (
        f"<p><b>The question.</b> Matthew defined the livelits MVP on 2026-12-22: the PLDI '21 livelits with splice_ref, hazel-jit for view and update, and foreign_new, foreign_set and foreign_get, with Pinball and Gnome Dig as tests in their own stacked PR. The jit work ({PR(2817)}) and the games ({PR(3010)}) are built on {PR(2635)}, which merges the modular editors ({PR(2469)}, still open) into the livelits branch.</p><ul>"
        "<li><b>Port to dev's editor model.</b> The MVP stack is cut from dev without #2469. The diff is smaller and nothing waits on #2469, but the projector-view and worker code in #2817 must be ported off #2469's APIs.</li>"
        "<li><b>Bring #2469 along.</b> The MVP stacks on #2469 (or on #2635). Less porting, but the stack waits on #2469 landing and carries its review.</li></ul>"),
    "meeting": "Which of the two.",
}
m8 = {
    "id": "livelit-mvp-cells", "title": "The livelits MVP: keep the mutable cells and fields (#2873), or leave them out now that foreign data holds the games' state?",
    "asked": "Matthew and Claude, 2026-12-22 09:26", "ticket": None, "tone": "good", "as_of": "2026-12-22 09:26 MST",
    "status": "answered: leave #2873 out; keep both games",
    "body": (
        f"<p><b>The question.</b> Matthew asked how much of the imperative features (mutable cells, fields) the MVP still needs, with foreign data holding livelit state, and whether Gnome Dig could go if only it needed them. On {PR(3010)}, Pinball and Gnome Dig both keep all their state in foreign data (foreign_new in init; foreign_get, a pure State -> Action -> State step and foreign_set in update), and use no cells, arrays or objects.</p>"
        f"<p><b>Answer (Matthew, \"Yes, drop #2873\").</b> The MVP leaves out {PR(2873)} and keeps both games; its jit compiles without the cell cases, and {PR(2873)} then {PR(2859)} land later on their own.</p>"),
    "meeting": "Confirm with Cyrus: livelits in notebooks with no mutable state in the program, everything mutable foreign.",
}
m9 = {
    "id": "livelit-mvp-projector-shape", "title": "The livelits MVP on dev: keep the livelit branch's projector shapes, or move the livelits to dev's?",
    "asked": "Claude, 2026-12-22 09:49 (from merging dev into the livelits branch, livelits-mvp-core)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 09:49 MST",
    "status": "open; the first merge (livelits-mvp-core at f21c96c935) does not compile yet",
    "body": (
        f"<p><b>The question.</b> The livelits branch ({PR(2597)}) left dev on 2026-10-19; dev has since gone 1,446 commits further. Three of the branch's choices differ from what dev's code now assumes:</p><ul>"
        "<li><b>A projector's syntax:</b> the branch makes it a segment (several pieces); dev makes it one piece.</li>"
        "<li><b>Projector.init:</b> the branch's takes the syntax and answers a model and an override; dev's projectors (Checkbox, Slider, TextArea, Color, Keybinding, Card) use dev's signature.</li>"
        "<li><b>A projector's ancestor:</b> the branch's is a variant (Tile, Projector or Splice); dev reads it as a plain record.</li></ul>"
        "<p>Keeping the branch's shapes adapts dev's projectors to them, as the first merge did; moving to dev's shapes changes the livelit code instead, and is less to review against dev.</p>"),
    "meeting": "Which shapes, per item.",
}

m10 = {
    "id": "livelit-mvp-perf-budgets", "title": "The livelits MVP on dev: lower PerfBudgets to what the livelits branch now runs in?",
    "asked": "Claude, 2026-12-22 13:30 (from the staged merge, livelits-mvp-core2)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 13:30 MST",
    "status": "open",
    "body": ("<p>With dev merged in up to 2d93ae9367, PerfBudgets 0 and 1 fail because the branch runs well under dev's budgets: 96,438 of 227,000 steps, and 270 of 420. "
             "Lowering the budgets locks in the gain; keeping them leaves room but hides a regression back toward dev's numbers.</p>"),
    "meeting": "Lower, keep, or recheck after the full merge.",
}

m11 = {
    "id": "livelit-mvp-context-inspector", "title": "The livelits MVP on dev: dev's ContextInspector, or the branch's with its unfold menu?",
    "asked": "Claude, 2026-12-22 13:30 (from the staged merge, livelits-mvp-core2)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 13:30 MST",
    "status": "open; the merge took dev's file for now",
    "body": ("<p>The merge kept dev's ContextInspector, so the branch's unfold menu is gone. Page's ToggleContextUnfold remains, but nothing uses it, and ConfigurationMode no longer sets gamma_unfold. "
             "The unfold menu is not part of the MVP; it could come back in its own PR.</p>"),
    "meeting": "Dev's (drop the leftovers), or restore the branch's.",
}

m12 = {
    "id": "livelit-mvp-module-statics", "title": "The livelits MVP on dev: dev's module statics, or the branch's modules II?",
    "asked": "Claude, 2026-12-22 16:00 (stage 2 of livelits-mvp-core2)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 16:00 MST",
    "status": "answered 2026-12-22 19:50: Matthew, \"Keep modules II\"", "answer": "Keep modules II",
    "body": ("<p>With dev merged up to just before the reformat, everything compiles but 51 tests fail; the largest group (Statics.Modules 153-209) is dev's module type exports "
             "(collect_type_exports, renamed-alias paths) clashing with the branch's modules II. Dev's CI is green on these tests. "
             "Claude recommends dev's module statics in the MVP, with modules II in its own PR later: modules II is not one of the four MVP ingredients, and dev's is less to review.</p>"),
    "meeting": "Dev's, the branch's, or port dev's path handling into modules II.",
}

m13 = {
    "id": "livelit-mvp-table-chrome", "title": "Table chrome errors: dev's ErrorSites.located, or the branch's hidden-tile rule?",
    "asked": "Claude, 2026-12-22 16:00", "ticket": None, "tone": "warn", "as_of": "2026-12-22 16:00 MST", "status": "open",
    "body": ("<p>Dev flags a projector for any error on an unpositioned id; the branch flags only errors on hidden tiles. Decides Editing.TableDecorations 2. "
             "Tables are not MVP; Claude recommends dev's rule.</p>"),
    "meeting": "Which rule.",
}

m14 = {
    "id": "livelit-mvp-test-changes", "title": "Approve the merge's test changes?",
    "asked": "Claude, 2026-12-22 16:00", "ticket": None, "tone": "warn", "as_of": "2026-12-22 16:00 MST", "status": "open",
    "body": ("<p>The slider-only LivelitProj test is deleted (the branch removed the builtin slider); widths include toggle_cols; dev's four known-bug module tests "
             "(222, 225, 227, 229) became ordinary tests under modules II. The last follows m12: if dev's statics win, those go back to known-bug tests.</p>"),
    "meeting": "OK, or which to undo.",
}

m15 = {
    "id": "livelit-mvp-grammar-gen", "title": "Grammar 0: generate the branch's new AST constructors, or exempt them?",
    "asked": "Claude, 2026-12-22 17:45 (stage 3 of livelits-mvp-core2, e1c9071f2c)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 17:45 MST", "status": "open",
    "body": ("<p>Dev's test that the type generator reaches every constructor fails on Bind, Quote, Unquote, SigItemTypeAbstract and SigItemModule. Generating them needs printer support; exempting them is one line. Claude recommends exempting Quote/Unquote and the Sig items (not MVP), and generating Bind (the do-syntax is MVP).</p>"),
    "meeting": "Generate, exempt, or split.",
}
m16 = {
    "id": "livelit-mvp-perf-budget-3", "title": "PerfBudgets 3: lower to about 17,780?",
    "asked": "Claude, 2026-12-22 17:45 (stage 3 of livelits-mvp-core2, e1c9071f2c)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 17:45 MST", "status": "open",
    "body": ("<p>After the full merge the branch runs 16,164 nodes against a budget of 23,300 (with m10's steps budgets, also under). Same question as m10.</p>"),
    "meeting": "Lower or keep.",
}
m17 = {
    "id": "livelit-mvp-scroll-width", "title": "Scroll width: dev's per-code-box sizing, or the branch's grow-only measure?",
    "asked": "Claude, 2026-12-22 17:45 (stage 3 of livelits-mvp-core2, e1c9071f2c)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 17:45 MST", "status": "open",
    "body": ("<p>The merge took dev's per-box sizing (#2995), dropping the branch's grow-only --main-scroll-width, which was a cost fix for re-measuring. Claude recommends dev's, and re-measuring the cost later.</p>"),
    "meeting": "Dev's or the branch's.",
}
m18 = {
    "id": "livelit-mvp-deeplink-panel", "title": "Should a deep link's ?panel= open that panel in every editor mode's sidebar?",
    "asked": "Claude, 2026-12-22 17:45 (stage 3 of livelits-mvp-core2, e1c9071f2c)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 17:45 MST", "status": "open",
    "body": ("<p>Dev made sidebar state per mode; settings load before the mode is known, so the merge applies ?panel= to every mode.</p>"),
    "meeting": "Every mode, or the first mode shown.",
}

m19 = {
    "id": "livelit-mvp-jit-default", "title": "The livelit jit: on by default, and a Settings toggle?",
    "asked": "Claude, 2026-12-22 18:22 (layer C, livelits-mvp-jit 6db2d03754)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 18:22 MST", "status": "open",
    "body": ("<p>Layer C compiles livelit view and update code (from #2817, no DefStatics, no #2469); HazelJitValue.enabled is true and no toggle was ported. Claude recommends on by default with a toggle, so a reviewer can compare.</p>"),
    "meeting": "On/off, toggle or not.",
}
m20 = {
    "id": "livelit-mvp-jit-tests", "title": "Port the jit tests (Test_HazelJit, Test_HazelJit_Agree, ~3,600 lines) into layer C?",
    "asked": "Claude, 2026-12-22 18:22 (layer C, livelits-mvp-jit 6db2d03754)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 18:22 MST", "status": "open",
    "body": ("<p>Without them CI has no jit-specific tests. Claude recommends porting the agreement tests that cover view and update, and leaving the rest.</p>"),
    "meeting": "Port all, some, or rely on a browser check.",
}
m21 = {
    "id": "livelit-mvp-jit-sint", "title": "Compiled SInt is 64-bit; dev's interpreter SInt is an OCaml int. Align which way?",
    "asked": "Claude, 2026-12-22 18:22 (layer C, livelits-mvp-jit 6db2d03754)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 18:22 MST", "status": "open",
    "body": ("<p>Settled 11-19 as 64 bits, but dev's interpreter uses native int (63-bit, 32-bit under JS). The two disagree at the edges.</p>"),
    "meeting": "Interpreter to 64-bit, jit to native int, or leave.",
}

m22 = {
    "id": "livelit-mvp-foreign-store", "title": "Where foreign state lives: a slim store outside the text, or refs carried in the text?",
    "asked": "Claude, 2026-12-22 18:47 (layer D, livelits-mvp-foreign dd6158a222)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 18:47 MST", "status": "built on layer D 990ff07628 (store; elaboration of field reads and case); open for review",
    "body": ("<p>Layer D has foreign_new/set/get, but the new value is written back into the ForeignRef in the program text. #3010's store (aside_store, checkpoints, follow timers) is built on HazelJitRun, which C left out. Your MVP says the state lives outside the AST, so Claude is porting a slimmer store without HazelJitRun.</p>"),
    "meeting": "Slim store, or text-carried refs for now.",
}
m23 = {
    "id": "livelit-mvp-query-elaboration", "title": "Reads by ordinary syntax: port the Statics query elaboration now?",
    "asked": "Claude, 2026-12-22 18:47 (layer D, livelits-mvp-foreign dd6158a222)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 18:47 MST", "status": "built on layer D 990ff07628 (store; elaboration of field reads and case); open for review",
    "body": ("<p>Without it (adf58ffefd, 441 lines, 10 conflicts with C's Statics), reads outside the livelit call foreign_query by hand. Your 12-17 design says ordinary syntax elaborates to a query, so Claude is porting it after the store.</p>"),
    "meeting": "Port now, or explicit foreign_query for the MVP.",
}

m24 = {
    "id": "livelit-mvp-store-scope", "title": "The foreign store: one global table, per document, and persisted how?",
    "asked": "Claude, 2026-12-22 19:50 (layer D, livelits-mvp-foreign 990ff07628)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 19:50 MST", "status": "open",
    "body": ("<p>D's ForeignStore is one table in the editor's process, keyed by ref id, with no persistence: after a reload every ref returns to its init (which stays in the text). Undo of a store-only update does not restore the store.</p>"),
    "meeting": "Scope (global or per document), persistence (IndexedDB or checkpoints in text), undo.",
}
m25 = {
    "id": "livelit-mvp-compiled-foreign-set", "title": "Compiled updates that write foreign data?",
    "asked": "Claude, 2026-12-22 19:50 (layer D, livelits-mvp-foreign 990ff07628)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 19:50 MST", "status": "open",
    "body": ("<p>A compiled update handles foreign_get, but foreign_set falls back to the interpreter: the store keeps Hazel values and a JS value cannot come back without its type. Keeping it compiled needs typed conversion back from JS (HazelJitRun-style). Matters for Pinball and Gnome Dig frame rates.</p>"),
    "meeting": "Add typed conversion, or interpret writes for the MVP.",
}
m26 = {
    "id": "livelit-mvp-foreign-get-overload", "title": "foreign_get is both an update and a view command; split it?",
    "asked": "Claude, 2026-12-22 19:50 (layer D, livelits-mvp-foreign 990ff07628)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 19:50 MST", "status": "open",
    "body": ("<p>An untyped do over foreign_get is ambiguous; typed update and view code is fine.</p>"),
    "meeting": "Split into two names, or keep.",
}

m27 = {
    "id": "livelit-mvp-subs", "title": "Should the editor run a livelit's subs (animation frames, timers)?",
    "asked": "Claude, 2026-12-22 20:50 (layer E, livelits-mvp-games df628d0868)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 20:50 MST", "status": "open",
    "body": ("<p>The stack does not run a livelit's subscriptions, so Pinball and Gnome Dig move only by buttons (frame, 1 s). Interpreted, a frame costs ~145-150 ms, so real-time play also needs compiled updates that write foreign data (m25).</p>"),
    "meeting": "Run subs in the MVP, or buttons only.",
}
m28 = {
    "id": "livelit-mvp-dig-canvas", "title": "Gnome Dig's drawing: bring hazel-canvas (Attr.ops_rev) into the stack, or keep the SVG stand-in?",
    "asked": "Claude, 2026-12-22 20:50 (layer E, livelits-mvp-games df628d0868)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 20:50 MST", "status": "open",
    "body": ("<p>E draws Dig as SVG, one square per cell; the canvas op-list drawing and the scene (trees, roots, burrows, ~700 lines) were dropped.</p>"),
    "meeting": "Canvas or SVG for the MVP.",
}

m29 = {
    "id": "livelit-mvp-modules-50", "title": "Statics.Modules 50: port part 3's binder sites now, or mark it a known bug?",
    "asked": "Claude, 2026-12-22 21:30 (layer A, livelits-mvp-core2 c54c6598f0)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 21:30 MST", "status": "open; marked a known bug for now",
    "body": ("<p>With modules II kept, one module test still fails: an alias A = N.U is captured when a later module N shadows it. Part 3 ({PR(2495)}) solves this with binder sites, a bigger port; resolving paths inside aliases broke FreeTypeHint and cost speed on Html.T. Also: Statics.Info 7 now accepts Var(M), and Settling 9/53 show a signature as itself, not a labeled tuple, matching part 3.</p>"),
    "meeting": "Port binder sites, or known bug until part 3 lands.",
}

m30 = {
    "id": "livelit-mvp-shared-ids", "title": "Terms sharing an id with the node around them: fix in MakeTerm or in ErrorSites.located?",
    "asked": "Claude, 2026-12-22 23:40 (stack heads A be09469f45, C e274b1c08b, D 05c5f7a063, E 92e25e885e)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 23:40 MST", "status": "open",
    "body": ("<p>Since the dev merge a term can share its id with its host (dev's hosted kids). Two tests were fixed by working around it (ProblemCollection, TableDecorations), but in the app the table chrome may still be flagged for an error inside a cell.</p>"),
    "meeting": "Where to fix, and whether before the PRs.",
}
m31 = {
    "id": "livelit-mvp-fullview", "title": "Inspector full view: always break a module type per member (dev), or keep one that fits on one line (branch)?",
    "asked": "Claude, 2026-12-22 23:40 (stack heads A be09469f45, C e274b1c08b, D 05c5f7a063, E 92e25e885e)", "ticket": None, "tone": "warn", "as_of": "2026-12-22 23:40 MST", "status": "open",
    "body": ("<p>The merge follows dev's rule; TypToSegment.FullView 0 was changed to match.</p>"),
    "meeting": "Dev's or the branch's.",
}

m32 = {
    "id": "modules-ii-1b-scaling", "title": "Modules II part 1b: 'nested recursive, edit' now grows like n^2.51 (limit n^2.45); accept or investigate?",
    "asked": "Claude, 2026-12-23 05:45 (our Modules II copies, mm-modules-ii-1/1b/2/3)", "ticket": None, "tone": "warn", "as_of": "2026-12-23 05:45 MST", "status": "open",
    "body": ("<p>Our copy of part 1 on dev passes; from 1b up, dev's Performance tests scaling check fails. Likely part 1b's Typ.sig_members resolution. Claude recommends finding the cause before the livelits stack sits on part 3.</p>"),
    "meeting": "Investigate, or accept with a raised limit.",
}
m33 = {
    "id": "modules-ii-3-roundtrip", "title": "Part 3 drops dev's #2856 round-trip case for a Sig type item missing '='; replace it?",
    "asked": "Claude, 2026-12-23 05:45 (our Modules II copies, mm-modules-ii-1/1b/2/3)", "ticket": None, "tone": "warn", "as_of": "2026-12-23 05:45 MST", "status": "open",
    "body": ("<p>In a signature, `type ?` is now a complete abstract member, so `1 : {{ type ? x Nat w }}` prints with separators. Also: an open written signature counts as not wider; TypeMember is not a module type in path_head.</p>"),
    "meeting": "Drop, or write a replacement that still exercises a missing '='.",
}

MM_ITEMS = [m1, m2, m3, m4, m5, m6, m7, m8, m9, m10, m11, m12, m13, m14, m15, m16, m17, m18, m19, m20, m21, m22, m23, m24, m25, m26, m27, m28, m29, m30, m31, m32, m33]
ITEMS = [d1, d2, d3, d4, d5, d6, d7]
A = {
    "report": 103,
    "meeting": "2026-12-23",
    "meeting_time": "next week, with Cyrus (not yet set; usually Wednesday 10:00 MST)",
    "started": "2026-12-17",
    "updated": UPDATED,
    "page_title": "Decisions to Revisit",
    "title": "Decisions to revisit with Cyrus: the questions Claude asked Matthew",
    "sub": ("Each design question Claude puts to Matthew is kept here, with the choices, his answer if he gave one, and what to revisit with Cyrus. "
            "Matthew, 2026-12-17: \"put each decision question you ask me into a new WIP report, I will share it with Cyrus next week to revisit each one. The A vs B is the first to add.\" "
            "Section 1 is foreign data in livelits (" + RL(101) + ", item 1); section 2, added 2026-12-18, is the design questions that reviews raised on open pull requests."),
    "short": [
        "<b>Answered, both ways wanted, and built:</b> a read of foreign data written as ordinary Hazel, a field read or a case, becomes a query through the livelit use (A) and through its type (B).",
        "<b>Answered:</b> <code>foreign_new</code> and <code>foreign_set</code> are fine; an explicit get belongs inside the livelit; outside, reads are queries.",
        "<b>Open:</b> what a use's text holds for a ref (reload, undo, the worker's run).",
        "<b>Open:</b> a model's fields beside a ref, and whether each ref has its own store entry.",
        "<b>Open:</b> how a context says how often it wants an answer.",
        "<b>Open:</b> when the games move to the new form, and how their play is checked.",
        "<b>Open, new:</b> whether a query used as a plain value is read silently.",
        "<b>Answered 12-18, from reviews:</b> the load's timeline goes behind the performance HUD's flag; the explainer keeps its broad crash guard for now; the two inspectors are stacked, to try.",
        "<b>Open, for Cyrus:</b> a module's sum types after it: implicit open, explicit open, or qualified constructors. Matthew leans to the last two.",
    ],
    "sections": [
        {"id": "foreign", "title": "1. Foreign data in livelits", "intro": "Questions from 2026-12-17, the day foreign_new and ForeignRef were built.",
         "items": ITEMS, "next": ["Bring the five open questions to Cyrus."]},
        {"id": "reviews", "title": "2. Review findings on open pull requests", "intro": "Design questions the project's review tool (Mergemageddon) raised on Matthew's pull requests, put to him on 2026-12-18.",
         "items": MM_ITEMS, "next": ["Build the three answered ones; bring the module question to Cyrus."]},
    ],
    "if_time": [],
    "method": [
        "A question is added here in the turn it is asked, in the order asked within its topic. <b>Matthew's answers are quoted</b>, with the time he gave them; \"Best guess\" is Claude's lean and nothing more. Requests for a go-ahead (to merge, to record a review decision) are not design questions and are not listed.",
        "<b>Sentence highlights:</b> click any sentence to mark it pre discussion; again, post discussion; again, not highlighted. <b>Each item has a <i>copy item</i> chip:</b> it copies the item's number, id, title and link.",
    ],
    "decided": DECIDED,
}
A["items"] = ITEMS
json.dump(A, open(os.path.join(HERE, "agenda.json"), "w"), ensure_ascii=False, indent=1)
print("wrote agenda.json:", len(ITEMS), "questions")
