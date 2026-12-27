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
    "decided": "The jit is not in the first livelits PRs; layer C waits.",
}

m8 = {
    "id": "livelit-mvp-cells", "title": "Keep the mutable cells and fields (#2873) in the MVP, or leave them out now that foreign data holds the games' state?",
    "asked": "Matthew and Claude, 2026-12-22 09:26", "ticket": None, "tone": "good", "as_of": NOW,
    "status": "answered 12-22: leave #2873 out; keep both games",
    "body": (
        "<p><b>Answer (Matthew, \"Yes, drop #2873\"):</b> the MVP leaves out " + PR(2873) + " and keeps both games. Its jit compiles without the cell cases; " + PR(2873) + " and then " + PR(2859) + " land later, on their own.</p>"
        "<p><b>Why it could go:</b> Matthew asked how much of the imperative features the MVP still needs once foreign data holds livelit state. Pinball and Gnome Dig keep all their state in foreign data: foreign_new in init, then foreign_get, a pure State → Action → State step and foreign_set in update. Neither uses cells, arrays or objects.</p>"),
    "meeting": "Confirm the stance: livelits in notebooks with no mutable state in the program; everything mutable is foreign.",
    "decided": "Confirmed in effect: the first PRs carry no mutable state, and no foreign data either. <b>Superseded 12-24:</b> #2873 rejoins the stack as Part 4 of 5, reworked into the JS monad (item 38).",
}

m35 = {
    "id": "livelit-mvp-js-monad", "title": "The JS monad (#2873 reworked, Part 4 of 5): six open points in its spec",
    "asked": "Matthew and Claude, 2026-12-24", "ticket": None, "tone": "warn", "as_of": NOW,
    "status": "spec decided 12-24 (Matthew and Cyrus); placement chosen; built on Part 3; six points open",
    "body": (
        "<p><b>Decided (Matthew and Cyrus, 12-24):</b> " + PR(2873) + " joins the livelits MVP stack. Its <code>Act(T)</code> becomes a distinct monad named <b><code>JS</code></b>, not \"Action\" (a livelit already has an Action type). "
        "A <code>JS(T)</code> value can only be run within a livelit's mutation context, <code>init</code> and <code>update</code>; <code>run_act</code> goes away. "
        "It generalizes the splice-ref monads: their commands may appear within a JS computation, since JS is the most general effect monad we'll have and stands for whatever can become JavaScript through the jit.</p>"
        "<p><b>Placement (Claude's choice, Matthew asked for 3rd or 4th):</b> Part 4 of 5, on foreign data (Part 3, " + PR(3445) + ") and under the games (Part 5, " + PR(3446) + "). After the splice and foreign monads, because it generalizes them; before the games, whose fast loops it is for. Parts 1-3 are unchanged. Merge order stays: Part 1 first, then each layer.</p>"
        "<p><b>Open:</b></p><ol>"
        "<li><b>ViewCmd inside JS?</b> Views are not a mutation context, and the paper keeps eval_splice out of updates on purpose (Sec. 3.2.4). The rework leaves ViewCmd's commands out of JS: only UpdateCmd's (new_splice, set_splice, foreign_new/set/get).</li>"
        "<li><b>Scoped pure runs.</b> <code>run_in</code> with <code>ST(s, T)</code>, like Haskell's runST, can't leak its arrays. The rework keeps it runnable anywhere. Keep it?</li>"
        "<li><b>UpdateCmd's future.</b> Keep UpdateCmd as its own type, accepted where JS is expected, or type init and update with JS outright?</li><li><b>Two bind syntaxes.</b> The merge kept both: the stack's <code>do p &lt;- c in e</code> (UpdateCmd and ViewCmd) and #2873's <code>let p &lt;- m in e</code> (JS). If JS generalizes UpdateCmd, should one syntax serve both?</li><li><b>lift_in is a loophole.</b> It turns any JS(a) into ST(s, a), and run_in runs that purely, so a JS computation can still run outside a livelit. Remove lift_in?</li><li><b>Arrays and objects made in an update</b> live in the editor's own tables; a model keeping a handle carries it into the text, and nothing keeps the tables between updates. Forbid such handles in models, or persist them like foreign data?</li></ol><p><b>Built 12-24 (40ab4f0489):</b> Act(T) is JS(T); run_act is internal (%run_js); the livelit runner runs JS with UpdateCmd's commands inside; JS(T) and UpdateCmd(T) are consistent. CI back to Part 3's five known failures.</p>"),
    "meeting": "Settle the three open points.",
}

m36 = {
    "id": "livelit-mvp-mm-split", "title": "mm's advice on the stack: split Part 1, cut out what a livelit draws now, and finish #3265. Follow it?",
    "asked": "Matthew and Claude, 2026-12-24", "ticket": None, "tone": "warn", "as_of": NOW,
    "status": "open: mm's advice, 12-24; Matthew and Cyrus decide",
    "body": (
        "<p><b>mm's reply in #mm-discuss (the Hazel coordinator, after reading " + PR(3443) + "):</b></p><ul>"
        "<li><b>Wait for all of Modules II?</b> No, but for more than the first PR: " + PR(2782) + ", " + PR(3370) + ", " + PR(2254) + ", " + PR(3438) + ", then piece 4 (signatures as types), which has no PR yet.</li>"
        "<li><b>Five parts?</b> Part 1 is too big to review, and much of it needs no modules. Start with (1) <b>on dev today:</b> what a livelit draws, as a value (HazelDOM and its allowed elements), used by the built-in livelits; (2) <b>after piece 4:</b> <code>let ^name = { ... }</code> without splices.</li>"
        "<li><b>Now, without waiting:</b> cut out (1), and finish " + PR(3265) + ", which " + PR(3443) + " contains.</li>"
        "<li><b>Faster review:</b> about 1,500 source lines a PR, and a table of small programs with expected answers.</li></ul>"
        "<p><b>What following it means:</b> a new first PR on dev with HazelDOM (about 4,300 lines across HazelDOM.re, MvuShape.re, ViewCmdRunner.re, HTMLProj.re, LivelitProj.re and Page.re in Part 1 today, so it would need cutting down further) and the built-in livelits drawing through it; Part 1 then splits into livelit definitions without splices, and splices after. Of the two PRs hoped for by 12-30, only (1) and " + PR(3265) + " can land without Modules II.</p>"),
    "meeting": "Adopt mm's split? Cut (1) now?",
}

m37 = {
    "id": "livelit-mvp-part2-split", "title": "Splitting Part 2 (#3443): which piece next, and may editor splices go before livelit definitions?",
    "asked": "Matthew and Claude, 2026-12-24", "ticket": None, "tone": "warn", "as_of": NOW,
    "status": "answered 12-24: HTML projector next; editor splices may go first, after four PRs land",
    "body": (
        "<p>A read-only survey of Part 2 (about 24,500 added source lines) found pieces that need no Modules II: "
        "<b>D2</b> the HTML projector on " + PR(3447) + " (about 1,400 lines: an HTML value is drawn, and its handlers rewrite its syntax); "
        "<b>D3</b> the MVU runtime, Cmd/Sub/App (about 1,100, on D2); <b>D1</b> docking any projector to a sidebar panel (about 550); "
        "<b>D5</b> small fixes (about 450); <b>D4</b> the eval worker sending only what changed (about 1,100, overlaps " + PR(2606) + "). "
        "After piece 4: <b>L1</b> <code>let ^name = {...}</code> without splices (about 1,500, keeping the UpdateCmd interface with only Pure), <b>L2</b> the livelit projector for user definitions, then L3-L5 and the livelit splices M1-M4.</p>"
        "<p><b>Proposed next:</b> D2 as Part 2 of the stack, on " + PR(3447) + ". <b>Open:</b> the editor splices (S1-S4, about 5,500 lines in four PRs, with the Table projector's editable cells as a non-livelit user) could land on dev now, which goes against mm's \"splices later\". Asked mm in #mm-discuss.</p>"
        "<p><b>Answered 12-24:</b> mm agrees the split looks right and the HTML projector is a good next part. Cyrus: \"ah yeah I think splices first makes sense\". So the editor's own splices (S1-S4, the table's cells as their user) go to dev before livelit definitions, best started from dev after " + PR(2702) + ", " + PR(2865) + ", " + PR(2662) + " and " + PR(2888) + " land (same code). A question to keep in mind, not a condition: could they share one mechanism with " + PR(2469) + " (modular editors) for an editor on a piece of the program (cutting out and putting back, types and errors, undo, focus, caret)? mm and Cyrus compare the two before Wednesday.</p>"),
    "meeting": "D2 next? Editor splices before livelit definitions?",
}

m38 = {
    "id": "livelit-mvp-piece4", "title": "Modules piece 4 is up (#3451): build livelit definitions on it now?",
    "asked": "Matthew and Claude, 2026-12-24", "ticket": None, "tone": "warn", "as_of": NOW,
    "status": "built 12-24 as #3453; two design points open",
    "body": (
        "<p><b>mm, 12-24:</b> piece 4 of modules is " + PR(3451) + " (Cyrus, <code>cut/4-visible-modules</code>; it only gets repairs from review now), so we can build on it. All 41 livelit slides check as plain modules once helper members are allowed. Its list, with small programs and a table of the functions that moved: <a href=\"https://github.com/hazelgrove/hazel/blob/try/livelits-list/livelits-on-modules.md\">livelits-on-modules.md</a>.</p><ul>"
        "<li><b>Extra members</b> (<code>shape</code>, helpers) are errors until piece 7. For now, add a hole item to the filled Livelit signature, <code>{ ...; ? }</code>, or list the helpers.</li>"
        "<li><b><code>type Model</code> without a definition</b> is silently a hole until piece 7. With " + PR(2254) + ", <code>type Livelit(m, a, e) = { type Model = m; ... }</code> could replace realized_livelit_sig.</li>"
        "<li><b>A fault on our side:</b> #3443 never checks what <code>view</code> returns: <code>Html.T</code> becomes ? when the builtin modules are closed. Close Attr first, then Html.</li>"
        "<li><b>Also ours:</b> <code>Option</code> needs its parameter (<code>Option(Result)</code>), labels have their own sort now, and <code>module N = Lib in N.^f(3)</code> fails on our build.</li></ul>"
        "<p><b>Proposed:</b> cut L1 (<code>let ^name = {...}</code> without splices) on <code>cut/4-visible-modules</code> now, using the hole item, and fix the view check in it.</p>"
        "<p><b>Built 12-24 as " + PR(3453) + "</b> (Part 3 of 8): 256 source lines and 13 test cases; view's answer is checked. <b>Open:</b> <code>expand</code> is a plain function; when Macro arrives, should it become #3443's Functional | Macro sum, or a member of its own? And the hole item, or <code>Livelit(m, a, e)</code> with " + PR(2254) + "?</p>"
        "<p><b>mm, later on 12-24:</b> the hole item can go soon: Cyrus settled that a module literal may have members its signature doesn't list (dropped); a non-literal needs <code>(m : S)</code>. A small piece on " + PR(3451) + " is being built. On expand: signatures match exactly, so it can be a sum, or a second signature for macro livelits (which keeps expand a plain function in the simple case); passed to Cyrus.</p>"),
    "meeting": "Hole item or Livelit(m, a, e)? expand: a plain function, or Functional | Macro?",
}

m39 = {
    "id": "livelit-mvp-closed-defs", "title": "Defined livelits in the editor (#3456): must a definition be closed, or get its outer scope from the program's run?",
    "asked": "Matthew and Claude, 2026-12-24", "ticket": None, "tone": "warn", "as_of": NOW,
    "status": "answered 12-24 by Cyrus; built in #3456 (dependencies run with the definition, cached, 100,000-step limit)",
    "body": (
        "<p>" + PR(3456) + " (Part 4 of 9) draws a use of <code>let ^name = {...}</code> with its <code>view</code>, and writes the model <code>update</code> answers into the program. The editor evaluates the definition's members under the builtins alone, from the statics, before or without a run of the program. So a definition that uses a variable bound outside it can't run in the editor; its box says so, with the error border.</p>"
        "<p><b>The alternative:</b> livelits-mvp-core2 took a use's view from the program's run, through a probe at the use: more general, and much larger, and it changes what the program evaluates. Keep the closed rule for the MVP?</p>"
        "<p><b>Answered 12-24 (Cyrus, via mm):</b> a definition \"should be able to\" use what is defined outside it, so the closed rule is a first step at most; no two-phase evaluation. mm's idea, being built in " + PR(3456) + ": run the definition with the definitions it depends on (its free names and theirs, from the lets and modules above it), closed again and cached until one changes. Not covered: a definition inside a function, which needs the last run through a probe, later.</p>"),
    "meeting": "Closed definitions for the MVP, or outer scope through probes?",
}

m40 = {
    "id": "livelit-mvp-open-list", "title": "The nine open questions posted to mm on 12-24, and its answers",
    "asked": "Matthew and Claude, 2026-12-24", "ticket": None, "tone": "warn", "as_of": NOW,
    "status": "two answered by mm (8, 9); seven for Cyrus on Wednesday",
    "body": (
        "<p>Posted in #mm-discuss with our suggestions: JS monad (1) ViewCmd inside JS: no; (2) remove lift_in; (3) keep the scoped pure runs; (4) keep UpdateCmd as its own type for now; (5) one bind syntax, <code>let p &lt;- m in e</code>; (6) no array or object handles in models. Definitions (7) a second signature for macro livelits; (8) a clear error at a definition that isn't a module written out; (9) <code>type Livelit(m, a, e)</code> once " + PR(2254) + " lands.</p>"
        "<p><b>mm, 12-24:</b> 8 yes, in " + PR(3453) + " (being built); 9 yes, once " + PR(2254) + " is in, and it's the convention Cyrus set today for all modules (the type a signature is about is its parameter, as in <code>Ord(a)</code>). It would follow our suggestions on 1, 2, 3, 6 and 7; on 5, one syntax matters more than which. The open ones go to Cyrus for Wednesday.</p>"),
    "meeting": "Settle 1-7 with Cyrus.",
}

m41 = {
    "id": "livelit-mvp-part1-review", "title": "Part 1's AI review (#3447): global HTML constructor names, and a step limit for handlers",
    "asked": "Claude, 2026-12-24 15:30 (mm's AI review of " + PR(3447) + ", run by Matthew's AI)", "ticket": None, "tone": "warn", "as_of": "2026-12-24 MST",
    "status": "answered 12-24: global names now (F5); a step limit now (F6); being built",
    "body": (
        ANS("12-24 15:35", "F5: \"Global now\"; F6: \"Step limit now\" (his picks among the choices below, both Claude's lean). Recorded in mm as option A of each.") +
        "<p><b>F5, the names.</b> <code>HTML</code> and <code>Attr</code> add about ninety global constructors with common names (Text, Code, Option, Node, Id, Value, Name, Type, Title, Min, Max, ...). A program that writes <code>Text(\"x\")</code> without declaring its own type gets an HTML value instead of an undefined-constructor error, and completion lists every name. A program's own declaration still shadows them. The choices:</p><ul>"
        "<li><b>A. Global now</b>, as in the PR, like dev's <code>JSON</code> type. Livelit views work on dev today. The names move into <code>Html</code> and <code>Attr</code> modules once Modules II lands, as on livelits-mvp-core2.</li>"
        "<li><b>B. In scope only where a livelit view is checked.</b> Programs are unaffected, but dev has no mechanism for it yet.</li>"
        "<li><b>C. Prefixed names.</b> Mistaken matches become rare; the names are uglier, and change again with modules.</li></ul>"
        "<p><b>F6, runaway handlers.</b> HazelDOM's <code>msg_of</code> evaluates a handler inside the browser event with no step limit, so a handler that loops forever freezes the editor. Handlers written in the program first run in Part 2 (" + PR(3452) + ", the HTML projector). The choices: <b>A.</b> a step limit now, dropping the event when it is hit (the review's suggestion); <b>B.</b> unbounded until user-defined livelits, with the guard in a later part.</p>"),
    "guess": "F5: A, with the move into Html and Attr modules stated in the description. F6: A, using the 100,000-step limit #3456 already uses for a definition's run, and logging the dropped event.", "guess_at": "2026-12-24",
    "meeting": "Global HTML and Attr constructors on dev until Modules II? A step limit for handlers in Part 1?",
}

m42 = {
    "id": "livelit-mvp-part2-review", "title": "Part 2's AI review (#3452): which values the HTML projector takes, and handlers that use the program's own helpers",
    "asked": "Claude, 2026-12-24 15:45 (mm's AI review of " + PR(3452) + ", run by Matthew's AI)", "ticket": None, "tone": "warn", "as_of": "2026-12-24 MST",
    "status": "answered 12-24: syntax only (F3); leave it, documented (F4); being built",
    "body": (
        ANS("12-24 15:50", "F3: \"Syntax only\"; F4: \"Leave it, documented\" (his picks among the choices below, both Claude's lean). Recorded in mm as option A of each.") +
        "<p><b>F3, which values.</b> The <code>^^html</code> projector decides by constructor name alone, so a program's own constructor named like an HTML element (its own <code>Div</code>, say) is offered the HTML view too. The choices: <b>syntax only</b>, as now, like dev's other projectors, with a value that doesn't read as HTML shown as a message in the box; or <b>check the type</b>, which needs type information when the projector starts.</p>"
        "<p><b>F4, the program's helpers.</b> The statics check a handler in the program's scope, but firing it evaluates it under the builtins alone, so a handler that calls one of the program's own functions type-checks and then does nothing. The choices: <b>leave it, documented</b> (with F5's fix, the box says why the click did nothing); <b>mark it statically</b>, with a new statics rule; or <b>evaluate in the program's environment</b>. " + PR(3456) + " already runs a livelit definition with the lets it depends on (cached, 100,000 steps), so that mechanism could move down into Part 2, at the cost of a bigger Part 2.</p>"),
    "guess": "F3: syntax only for now, with a clear message when the value doesn't read as HTML. F4: leave it documented, with the box's message; bring #3456's dependency runner down to Part 2 only if Cyrus wants handlers to see the program before it lands.", "guess_at": "2026-12-24",
    "meeting": "The HTML projector by syntax or by type? Handlers that see the program's lets in Part 2, or after Part 4?",
}

m43 = {
    "id": "livelit-mvp-splice-cell-end", "title": "Splices: how the program's text marks where a cell's code ends, when that code is unfinished",
    "asked": "Claude, 2026-12-25 (fault 3 of mm's splices testing on " + PR(3443) + ")", "ticket": None, "tone": "warn", "as_of": "2026-12-25 MST",
    "status": "open; the one fault mm left unrepaired",
    "body": (
        "<p><b>The fault.</b> In <code>let x = 1 in ^^table([(a=x, b=2), (a=3, b=4)])</code>, type <code>let q = </code>, a lone <code>]</code> or a lone <code>(</code> in a cell. The editor is fine, but a program read back from its text (a shared link, an export) has no cells at all. The text has no mark for where a cell ends, so the reader can't find the end once the code inside is unfinished. mm repaired the other nine faults (on <code>try/splices-tested</code>) and left this one for us.</p>"
        "<p><b>The choices.</b> <b>A cell-end mark</b>: the text writes each cell between delimiters the reader matches first, so unfinished code inside stays in its cell; nothing is lost, but the text form changes. <b>Parentheses</b>: wrap only an unfinished cell's code in parentheses. That's smaller, but a lone <code>(</code> or <code>]</code> inside still breaks it. <b>A hole</b>: write an unfinished cell as a hole, so the cells survive but the unfinished text in that one cell is lost.</p>"),
    "guess": "A cell-end mark, since it is the only choice that loses nothing; but it changes the text form, so Cyrus should agree to its look.", "guess_at": "2026-12-25",
    "meeting": "Splice cells in the text form: a cell-end mark, parentheses, or a hole for unfinished code?",
}

m44 = {
    "id": "js-library-outline-dependency", "title": "Hazel as a JS library (#2711): how it gets the program outline from modular editors (#2469)",
    "asked": "Claude, 2026-10-23 (comment on " + PR(2711) + "); mm raised it again 2026-12-26 as a question with no reply", "ticket": None, "tone": "warn", "as_of": "2026-12-26 MST",
    "status": "open since 10-23; #2711 is a draft, not in the livelits stack",
    "body": (
        "<p><b>The need.</b> The first app on the library, Messed Up Dress Up's script panel, wants the outline as data (per module: type definitions, members, their inferred types and source ranges), plus reveal and goto-definition. " + PR(2469) + "'s <code>OutlineTree.re</code> is pure (about 490 lines, <code>Language</code> only), but #2469 is still open.</p>"
        "<p><b>The choices.</b> <b>(a)</b> Stack #2711 on #2469: everything comes along, but it waits on a large PR. <b>(b)</b> Copy <code>OutlineTree.re</code> into the library now, add types, kinds and ranges, expose <code>Hazel.outline(spec)</code>, and delete the copy when #2469 lands. <b>(c)</b> Wait for #2469 on dev.</p>"),
    "guess": "(b): the app gets real data now, nothing blocks on #2469, and the copy is one pure file that is easy to swap out.", "guess_at": "2026-10-23",
    "meeting": "#2711's outline: copy OutlineTree.re now, stack on #2469, or wait?",
}

m45 = {
    "id": "livelit-mvp-part3-4-review", "title": "Parts 3 and 4's first AI reviews (#3453, #3456): livelit binders, the signature's names, and view run twice",
    "asked": "Claude, 2026-12-26 (mm's AI reviews of " + PR(3453) + " and " + PR(3456) + ", run by Matthew's AI after he opened them)", "ticket": None, "tone": "warn", "as_of": "2026-12-26 MST",
    "status": "answered 12-26: only at let (F1); hygienic (F2); memoize now (3456/F2); being built",
    "body": (
        ANS("12-26 08:00", "3453/F1: \"Only at let\"; 3453/F2: \"Hygienic\"; 3456/F2: \"Memoize now\" (his picks, each Claude's lean).") +
        "<p><b>3453/F1, where <code>^x</code> may bind.</b> The parser makes <code>^x</code> a variable in every pattern, but only a <code>let</code> extends the livelit context. Under <code>fun ^dbl -> ...</code>, a use <code>^dbl(3)</code> is typed by the outer livelit and run against the inner variable. The choices: <b>only as a let's whole binder</b>, marked as an error anywhere else; or <b>any binder of <code>^x</code> shadows the livelit</b>, which needs the livelit context extended at every binding form.</p>"
        "<p><b>3453/F2, the signature's names.</b> The signature a definition is checked against copies the definition's own type items ahead of <code>UpdateCmd</code>, <code>ViewCmd</code> and <code>HTML</code>, so a helper <code>type HTML = String</code> may change what <code>view</code> is checked against. The choices: <b>hygienic</b>, where the signature's names always mean the builtins, so shadowing never changes the contract (mm's recommendation); or <b>scope-resolved</b>, as now.</p>"
        "<p><b>3456/F2, view run twice.</b> Each redraw evaluates a defined use's <code>view(model)</code> twice on the page's thread, once for the placeholder and once for the view, up to 100,000 steps each. The suggestion: memoize view's answer like the existing <code>ran</code> cache.</p>"),
    "guess": "F1: only as a let's whole binder, as in PLDI '21's livelit definitions. F2: hygienic. 3456/F2: memoize.", "guess_at": "2026-12-26",
    "meeting": "Livelit binders only at let? Hygienic signature names? (Both shape how a definition reads.)",
}

m46 = {
    "id": "livelit-mvp-part5-rebase", "title": "Part 5 (#3443) onto Part 4: port the splices fresh, what to leave out, and one PR or two",
    "asked": "Claude, 2026-12-26 (planning the re-basing, for Matthew's goal of all nine parts open)", "ticket": None, "tone": "warn", "as_of": "2026-12-26 MST",
    "status": "answered 12-26: fresh port; splices and refs only; one Part 5; being built",
    "body": (
        ANS("12-26 08:40", "\"Fresh port\"; \"Splices + refs only\"; \"One Part 5\" (his picks, each Claude's lean).") +
        "<p><b>The situation.</b> " + PR(3443) + " still sits on <code>mm-modules-ii-3</code>, so its diff repeats Parts 1–4 in older forms: about 63k lines over its base. Besides splices, it also carries Quote/Macro, <code>do p &lt;- e</code>, value and type parameters, module-member livelits, Elm-mode HTML apps, projector-panel UI, deep links and worker tooling.</p>"
        "<p><b>Strategy.</b> <b>(A)</b> Merge Part 4 into core2: 328 files changed on both sides, Modules II twice in <code>Statics.re</code>, and reviewers still see about 50k lines. <b>(B)</b> Cut a fresh branch from Part 4 and port the splices in about 13 ordered steps, from core2's current files with " + PR(2415) + "'s commits as guides. Then join it to core2 with a merge that keeps the new tree, so Parts 6–9 keep their history.</p>"
        "<p><b>Scope.</b> Port only splices and splice refs (the MVP as defined 12-22), and leave core2's other work for later PRs? Splices must then work with Part 3's functional <code>expand</code>, binders only at let, and hygienic names.</p>"
        "<p><b>Shape.</b> The editor's general splices (" + PR(2415) + "'s ground, Negabinary's draft on the back burner) and livelit splice refs are separable. One Part 5, or two PRs?</p>"),
    "guess": "(B); splices and splice refs only; one Part 5 for now, split later if Cyrus asks.", "guess_at": "2026-12-26",
    "meeting": "Part 5: fresh port of splices onto Part 4; what of core2 is deferred; one PR or two?",
}

m47 = {
    "id": "livelit-mvp-parts5-9-review-questions", "title": "Parts 5–9: five design questions from the AI reviews",
    "asked": "Claude, 2026-12-26 (after mm review-mine on #3443, #3444, #3445, #2873, #3446)", "ticket": None, "tone": "warn", "as_of": "2026-12-26 MST",
    "status": "answered: all five addressed; 4 done 12-27, 3445/F4 building Query(T)",
    "body": (
        ANS("12-26 23:10", "\"let's work on addressing 3446/F8\" ... \"and then the other findings too\"") + ANS("12-27", "\"Build Query(T) type\" (for 3445/F4, after the worker found the small fix needs it)") +
        "<p><b>1. 3443/F1.</b> A livelit's update can use a view-only command (such as <code>eval_splice</code>) without a type error; it fails only at run time. Type it out, or report it at run time?</p>"
        "<p><b>2. 3443/F6.</b> Unfinished code in one table cell loses every cell when the program is reloaded. Which text form should a table keep, so it survives?</p>"
        "<p><b>3. 3444/F6.</b> Compiled livelit views (" + PR(3444) + ") are always on, with no setting to turn them off. Add a toggle?</p>"
        "<p><b>4. 3445/F4.</b> Any record with three particular field names quietly becomes a live foreign-data query (" + PR(3445) + "). Mark queries by a type of their own instead?</p>"
        "<p><b>5. 3446/F8.</b> Both games repeat the same plumbing for updating foreign state. Add a <code>foreign_modify</code> helper to the base, or leave the games written out?</p>"),
    "guess": "1: report at run time for now; 2: keep each cell's text as written; 3: yes, add a toggle; 4: yes, a type of its own, later; 5: add foreign_modify in Part 7.", "guess_at": "2026-12-26",
    "meeting": "Parts 5–9 review: typing view-only commands, table cell text, a jit toggle, how queries are marked, foreign_modify.",
}

m48 = {
    "id": "pinball-definition-step-limit", "title": "Pinball's definition takes 338,440 steps, past a livelit's 100,000: raise the limit, or build the boards lazily?",
    "asked": "Claude, 2026-12-27 (second AI review of #3446, 3446/N1)", "ticket": None, "tone": "good", "as_of": "2026-12-27 MST",
    "status": "answered 12-27: build boards lazily; in progress",
    "body": (
        ANS("12-27", "\"build boards lazily.\"") +
        "<p>Pinball builds its ten boards in its definition, so in the editor its box would say it took too long. Cyrus's machine confirmed the stop at the limit. The limit stays; each board is built only when it is needed.</p>"),
    "guess": "Build the boards lazily.", "guess_at": "2026-12-27",
    "meeting": "Pinball: boards built lazily to stay under a livelit's step limit.",
}

m49 = {
    "id": "livelit-mvp-parts1-2-review-questions", "title": "Parts 1–2 (#3447, #3452): design questions from Cyrus's review",
    "asked": "Claude, 2026-12-27 (after Cyrus's coordinator's findings on Parts 1 and 2)", "ticket": None, "tone": "warn", "as_of": "2026-12-27 MST",
    "status": "open; the other findings are fixed and claimed",
    "body": (
        "<p><b>3447/F26.</b> OnInput on a contenteditable element: virtual_dom 0.16 has no generic input handler. Add one of our own, or leave OnInput to inputs, selects and textareas?</p>"
        "<p><b>3447/F36.</b> Fold the wrapper and value checks into <code>Exp.split_wrappers</code> and <code>ValueChecker</code>? Dev's rule keeps ascriptions there, and it touches the evaluator.</p>"
        "<p><b>3452/F22.</b> Write handlers back with ascriptions? That adds parentheses on every click (F34).</p>"
        "<p><b>3452/F23–F24.</b> Elaborate a handler before evaluating it, and check free names against the elaborated term?</p>"
        "<p><b>3452/F25.</b> Apply each msg to the current syntax, not to the HTML captured when drawing?</p>"
        "<p><b>3452/F27.</b> Refuse a builtin name that the program shadows? It needs the projector's context.</p>"
        "<p><b>3452/F29.</b> Keep projectors nested inside the HTML?</p>"),
    "guess": "F26: leave it to form inputs for now; F36: no, keep dev's rule; F22: no; F23–F24: yes, later; F25: yes; F27: yes, once the projector has a context; F29: later.", "guess_at": "2026-12-27",
    "meeting": "Parts 1–2 design questions: input events, wrapper checks, handler write-back and elaboration, shadowed builtins, nested projectors.",
}

m50 = {
    "id": "livelit-update-step-limit", "title": "Game updates pass a livelit's 100,000 steps: their own limit, smaller tests, or the jit?",
    "asked": "Claude, 2026-12-27 (after the out-of-memory fix on #3443, which lets the games' updates really run)", "ticket": None, "tone": "warn", "as_of": "2026-12-27 MST",
    "status": "reopened 12-27: a 1,000,000 update limit is in, but the games need far more",
    "body": (
        ANS("12-27", "\"Larger update limit\"") +
        "<p>The out-of-memory cause was the evaluator copying every closure's environment (fixed on Part 5, " + PR(3443) + "). The tests also had a bug: untyped actions never ran. Now that updates do run, Gnome Dig's <code>NewGame(7.)</code> (building a level) and Pinball's <code>Frames(10.)</code> each take more than 100,000 steps. Pinball's definition is within the limit, now that its boards are built lazily (item 48).</p>"
        "<p><b>Options.</b> (A) Give updates their own, larger limit (for example 1,000,000). (B) Make the tests ask for less, such as <code>Frames(1.)</code>; Dig's <code>NewGame</code> is still over. (C) Run game updates through the jit, which the MVP's real-time play needs anyway.</p>"
        "<p><b>Measured 12-27, with no limit:</b> Gnome Dig NewGame(7.) 21,754,530 steps, Frames(10.) 1,984,572; Pinball Tick 35,527, Frames(10.) 2,647,243. Both views also pass their 100,000. Room to spare would be about 50,000,000 for updates, which is many seconds per NewGame on the interpreter.</p>"),
    "guess": "Keep 1,000,000 and the runs Slow; find why NewGame needs 22M steps (likely quadratic list work in level building); then the jit for play.", "guess_at": "2026-12-27",
    "meeting": "A livelit's step limits: one for views, a larger one for updates?",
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
    "decided": "Modules II parts 1-3 are a dependency of the first livelits PRs, which land before next week.",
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
        "<li><b>Costs:</b> a program can no longer take a query value apart with a <code>case</code>, only read its fields; and a query used where a plain value is expected is not read (item 11).</li></ul>"
        "<p><b>Changed 12-23, moving the stack onto Modules II part 3:</b> part 3 rewrote the checker's field read, and the query read moved into its new tuple branch. Two effects: a missing field on a query's answer (<code>q.nosuch</code>) is now marked as part 3 marks any missing label, on the label; and the labels it suggests there are the query's own three (<code>foreign_ref</code>, <code>period</code>, <code>project</code>), no longer the answer's, a small loss for autocomplete.</p>"),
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
    "decided": "Not in the first livelits PRs. For games, a JS monad installed at init will run the 60 fps loop as compiled JavaScript (notes from the meeting).",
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
    "asked": "Claude, 2026-12-22 18:22 (layer C)", "ticket": None, "tone": "warn", "as_of": NOW, "status": "done 12-27: on by default, with a toggle (3444/F6)",
    "body": ("<p>Layer C compiles livelit view and update code (from #2817, with no DefStatics and no #2469). <code>HazelJitValue.enabled</code> is true and no toggle was ported. Claude recommends on by default with a toggle, so a reviewer can compare the two.</p>"),
    "meeting": "On or off; toggle or not.",
    "decided": "Not in the first livelits PRs: the jit comes later.",
}

m20 = {
    "id": "livelit-mvp-jit-tests", "title": "Port the jit tests (Test_HazelJit and Test_HazelJit_Agree, about 3,600 lines) into layer C?",
    "asked": "Claude, 2026-12-22 18:22 (layer C)", "ticket": None, "tone": "warn", "as_of": NOW, "status": "open; none ported",
    "body": ("<p>Without them CI has no jit-specific tests. Claude recommends porting the agreement tests that cover view and update code, and leaving the rest for the full jit PR.</p>"),
    "meeting": "All, some, or rely on a browser check.",
    "decided": "Not in the first livelits PRs: the jit comes later.",
}

m21 = {
    "id": "livelit-mvp-jit-sint", "title": "Compiled SInt is 64 bits; dev's interpreter's SInt is an OCaml int. Align which way?",
    "asked": "Claude, 2026-12-22 18:22 (layer C)", "ticket": None, "tone": "warn", "as_of": NOW, "status": "open",
    "body": ("<p>SInt was settled on 11-19 as 64 bits, but dev's interpreter uses a native int: 63 bits natively, 32 under JavaScript. The jit and the interpreter disagree at the edges.</p>"),
    "meeting": "The interpreter to 64 bits, the jit to native int, or leave it.",
    "decided": "Not in the first livelits PRs: the jit comes later.",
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
    "decided": "A game's main loop will not be the livelit's update loop: it is written in a JS monad, installed during init, and compiled to ordinary JavaScript (notes from the meeting). Later work.",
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
S_JS = [m35, m36, m37, m38, m39, m40, m41, m42, m43, m44, m45, m46, m47, m48, m49, m50]
S_FOREIGN = [d1, d2, d3, d8, d4, d5, d7, m34, m25]
S_MODULES = [m4, m29, m32, m33]
S_MERGE = [m10, m11, m13, m30, m14, m15, m17, m18, m31]
S_JIT = [m19, m20, m21, d6, m27, m28]
S_REVIEWS = [m1, m2, m3, m5, m6]
DECIDED = [
    "<b>12-24, from Matthew's meeting with Cyrus: the JS monad joins the MVP stack.</b> " + PR(2873) + " becomes Part 4 of 5, reworked: a distinct monad named JS (not Action), runnable only in a livelit's init and update, generalizing the splice-ref monads (their commands may appear within JS). See item 38 for the placement and three open points.",
    "<b>The first livelits PRs land before next week.</b> Matthew and Cyrus want the very first parts of livelits merged before next week. "
    "They depend on <b>Modules II, parts 1-3</b> (" + PR(2493) + ", " + PR(2794) + ", " + PR(2494) + ", " + PR(2495) + ") and on <b>type parameters</b> "
    "(" + PR(2254) + ", Cyrus's <i>Parameterized types, and type functions with several parameters</i>, the latest type-parameter PR in mm). "
    "They do <b>not</b> include the jit, foreign data (ForeignRef, foreign_new/_set/_get, queries) or the JS monad. "
    "In the stack's terms: layer A (" + "<code>livelits-mvp-core2</code>" + ") is the first PR, re-based on " + PR(2254) + "; layers C, D and E wait.",
    "<b>A JS monad, for games at 60 frames a second.</b> Matthew and Cyrus discussed a JS monad: Hazel code compiled by hazel-jit into JavaScript that runs the fast event simulation a game wants. "
    "In that use, the livelit's model is a foreign node, and the game's main event loop is written in the JS monad and installed during init (or another phase), not expressed with Actions in the livelit's update loop. "
    "That loop goes unused for a game; after the jit, the JS-monad expressions become ordinary JavaScript UI code. "
    "The foreign node still supports expansions that project data out of it to the program, such as a scoreboard of past games (the query reads of item 5). "
    "It settles items 13 and 31 (compiled writes, subscriptions) for games, and is later work, after the first PRs.",
    "<b>Update from mm, 12-23 12:50 MST</b> (its reply in #mm-discuss to Matthew's agent): \"Yes, #2254 is the one. Please don't build further on #2493 to #2495, though: Cyrus is landing his own versions of those, with changes to hidden types, aliases and how types run. The first of them should be up tomorrow. The order is #2782, #2254, then those modules PRs, so livelits would go on top of the last one.\" "
    "So the first livelits PR waits on Cyrus's Modules II versions, landing after " + PR(2782) + " (Alexander's labeled tuples) and " + PR(2254) + "; our copies of parts 1-3 (<code>mm-modules-ii-*</code>) and the stack's merge of part 3 are superseded once those are up. "
    "<b>Matthew, 12-23: \"Yes, pause it\"</b>: no more work basing the stack on our copies; layer A moves onto Cyrus's versions when they land.",
]

A = {
    "report": 103,
    "meeting": "2026-12-23",
    "meeting_time": "with Cyrus, Wednesday 2026-12-23",
    "started": "2026-12-17",
    "updated": UPDATED,
    "page_title": "Decisions to Revisit",
    "title": "Decisions to revisit with Cyrus",
    "sub": ("The design questions Claude has put to Matthew since 12-17, most of them while building the livelits MVP. Each item gives the choices, Matthew's answer if he gave one, and what to ask Cyrus. "
            "<b>Decided with Cyrus 12-23:</b> the first livelits PRs land before next week, on Modules II parts 1-3 and on type parameters (" + PR(2254) + "), without the jit, foreign data or the JS monad (notes from the meeting, above the items)." " "
            "Meanwhile the speed of the full stack is back where #3010's branch had it: compiled livelit updates write foreign data (item 13). "
            "Of 37, 10 are answered or fixed and 27 open. The ones that are Cyrus's to weigh in on: how a module's types are opened, how foreign data is read and kept, and whether a query value needs a real type. "
            "<br>" + TRY_FOREIGN),
    "outline": {
        "title": "Outline",
        "intro": "Six sections, by topic. Each opens with where it stands.",
        "points": [
            {"text": "<b>Decided with Cyrus 12-23.</b> The first livelits PRs land before next week, on Modules II 1-3 and type parameters (" + PR(2254) + "), without the jit, foreign data or the JS monad. A JS monad, later, runs a game's 60 fps loop as compiled JavaScript, installed at init, in place of the update loop."},
            {"text": "<b>Recovering last week's speed.</b> On the MVP stack an update that writes foreign data falls back to the interpreter; making those writes compiled comes first (item 13)."},
            {"text": "<b>1. The livelits MVP's scope.</b> Settled by Matthew: port to dev without the modular editors, leave the mutable cells out, and land Modules II parts 1-3 first. To confirm with Cyrus; one smaller question on projector shapes."},
            {"text": "<b>2. Foreign data.</b> Built: new, set and get, and reads by ordinary syntax that become queries. Open: where state is kept and what survives a reload or undo, the rate syntax, and whether a query value needs a real type."},
            {"text": "<b>3. Modules.</b> One question for Cyrus (how a module's types are opened). Part 1b's scaling regression is found and fixed on our copy; part 3 should settle the one test still failing."},
            {"text": "<b>4. Merging dev into the livelits branch.</b> Nine small choices the merge made, most of them dev's way. Each needs a yes or a no."},
            {"text": "<b>5. The jit and the games.</b> Whether the jit is on by default and tested; whether the editor runs a livelit's timers, which real-time play needs."},
            {"text": "<b>6. Review findings on other PRs.</b> Three answered 12-18, two open."},
        ],
    },
    "short": [
        "<b>Decided with Cyrus 12-23:</b> first livelits PRs before next week, on Modules II 1-3 and " + PR(2254) + "; no jit, foreign data or JS monad in them.",
        "<b>Speed:</b> compiled writes to foreign data are merged into the stack (item 13).",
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
         "intro": "<b>Decided 12-23: none of this is in the first livelits PRs.</b> The commands and the query reads are built (" + RL(101) + ", item 1, and the MVP's layer D). Five questions are open, about keeping state and typing queries. " + TRY_FOREIGN + " The newest build of layer D, opened at its slide <i>Foreign: Data Beside the Program</i>: a livelit's state kept beside the program, not in its text.",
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
        {"id": "js-monad", "title": "7. The JS monad: #2873 joins the stack as Part 4 of 5",
         "intro": "<b>Decided 12-24 with Cyrus.</b> The cells, arrays and objects of " + PR(2873) + " become a distinct monad, JS, run only in a livelit's init and update. The rework is in progress on <code>cells-and-actions</code>.",
         "items": S_JS, "next": ["Settle the three open points.", "Finish the merge onto Part 3, then the rename and the runner."]},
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
