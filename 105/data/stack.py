#!/usr/bin/env python3
"""^report(105)'s data: the livelits MVP PR stack, December 2026, and every request for Matthew to test something by hand.

Matthew, 2026-12-27: "Title: Livelits MVP PR stack, December 2026. Description: Describe the PR stack. Introduction: Full
list of the PR stack, and a summary of the main features of each, and PR number, and hazel.org/build link. One section
per PR, with a list of things for me to try that we cannot gauge from an AI code review, or simple
correctness/unit/property tests. For each PR, list what we've tested with automation, within the CI of that PR."
And: "Anything you want me to test, file it into that new report."

SO THIS FILE IS THE ONE PLACE FOR EVERY BY-HAND TEST REQUEST. To add one:
  1. append a dict to the part's "try" list below: {"id": a short slug that never changes, "added": "YYYY-MM-DD",
     "what": what to try (HTML), "steps": [steps, each one doable by ear], "look_for": what right looks like,
     "why": why no AI review or unit test can judge it, "status": "untried" | "ok" | "fault" | "blocked",
     optional "result": what Matthew found, dated};
     a request that spans parts goes in CROSS at the bottom;
  2. python3 tools/publish_agenda.py 105 "what changed"
     (it runs 105/drivers/gen105.py and the series tools, copies the page to the site, runs og_previews, and pushes both
     repositories).
Ids never change: links and Claude's references use them. Update "as_of" in a part when its CI facts are re-checked."""

BUILD = "https://build.hazel.org/{branch}/"
GH = "https://github.com/hazelgrove/hazel"
RAW = GH + "/blob/{branch}/{path}"

STARTED = "2026-12-27"

# CI as it reads on GitHub: Fast checks = formatting, warnings and the quick suite (make ci-quick: every `Quick test);
# Full tests = make ci, which adds the `Slow ones. On every PR of this stack Full tests show as "skipping".
CI_NOTE = ("On every PR in this stack, CI runs two jobs: <b>Static checks</b>, and <b>Fast checks</b>, which are formatting, "
           "warnings and the quick suite (<code>make ci-quick</code>, every test marked <code>`Quick</code>). <b>Full tests</b> "
           "(<code>make ci</code>, which adds the tests marked <code>`Slow</code>) show as skipped on all nine. So a "
           "<code>`Slow</code> test in this stack has not run in its PR's CI.")

PARTS = [
  {
    "part": 1, "pr": 3447, "branch": "livelits-mvp-hazeldom", "base": "dev",
    "title": "What a livelit draws, as a value: HTML types and HazelDOM",
    "size": "18 files, +2,553 −201 against dev",
    "summary": "Builtin <code>HTML</code> and <code>Attr</code> types and the HazelDOM renderer; event handlers are values; the slider and emotion livelits draw from an HTML value.",
    "state": "Ready for review; the only part that can land before Modules II. mm's second look (12-27) said it is close; their landing read waits on the last fixes, now pushed (12-28).",
    "adds": [
      "Builtin sum types <code>HTML</code> and <code>Attr</code> list the elements and attributes a livelit may draw; <code>KeyEvent</code> and <code>MouseEvent</code> are handler payloads.",
      "<b>HazelDOM</b> draws an HTML value. Anything outside the types draws as a marked hole, never as raw markup. SVG tags go in the SVG namespace.",
      "Event handlers are values: firing one makes a msg, which goes to the livelit's <code>update</code>. A handler stops after 100,000 steps and sends nothing.",
      "The built-in slider and emotion livelits now draw this way. A Ctrl or Cmd shortcut (Ctrl+Z) reaches the editor from inside a livelit's box.",
      "The constructors are global, like <code>JSON</code>'s, until Modules II: <code>Anchor</code> for <code>&lt;a&gt;</code>, no <code>Alt</code> attribute, no <code>Bool</code>/<code>Int</code>/<code>Float</code> elements.",
    ],
    "ci": "As of 16:09 MST 12-28, head <code>f3521fc433</code>: Static checks and Fast checks pass; Full tests skipped. <code>dev</code> was merged in twice (675c3f0bc4 on 12-27, with full CI green, and again in ffa5608384).",
    "tested": [
      "<code>test/Test_HazelDOM.re</code>, about 30 cases: every constructor of HTML and Attr is drawn, and nothing else; well-typed and ill-typed HTML values; drawing lists, SVG, data and style attributes; a value that is not HTML draws as <code>hazel-dom-error</code>; handler msgs; the slider at 42 and emotion at 50; the slider's handler through <code>update</code>.",
      "<code>Test_LivelitProj</code>: key routing (a Ctrl shortcut reaches the editor unless aimed at a text field), and that a dispatched event still bubbles.",
      "<code>Test_CtxIndex</code>: a user <code>module Attr</code> shadows the builtin alias and the answers don't change. <code>Test_HazelJson_JsonADT</code>: the shared wrapper stripping.",
    ],
    "not_ci": [
      "How the slider and emotion livelits look and feel, and focus after a drag. Matthew checked drag and undo on an earlier head (12-24), before 62 dev commits and #2254 were merged in.",
      "Findings: F16–F25 and F27–F35 fixed and claimed 12-27; mm's second look found 8 of 11 repairs holding and sent ten suggested commits (<code>mm/suggested/3447-675c3f0</code>). Since then, commits by Codex on the loaner fixed F26 (OnInput on contenteditable), F36, F44–F46, F48, and F49–F56 (12-28): failed casts rejected, select values set after their options, stronger DOM laws, generated trees exercised. Not yet re-read by mm. <code>MM_AGENT=claude mm findings 3447</code>.",
    ],
    "try": [
      {"id": "p1-slider-emotion", "added": "2026-12-27", "status": "untried",
       "what": "The slider and emotion livelits on today's head",
       "steps": ["Open the Part 1 build and go to the Livelits reference slide.",
                 "Drag the slider, then the emotion face's slider, slowly and then fast.",
                 "Press Ctrl+Z with the slider still focused, then Ctrl+Shift+Z."],
       "look_for": "Each drag redraws at once and writes the number into the program; undo steps back one drag; the face's three circles and mouth look right in light and dark.",
       "why": "Smoothness, focus after a drag and how the drawing looks are judged by eye. The tests draw to a string."},
      {"id": "p1-tab-focus", "added": "2026-12-27", "status": "untried",
       "what": "Keyboard focus in and out of a livelit's box",
       "steps": ["Click the slider, then press the arrow keys, Tab and Escape.", "Click back in the program text and type."],
       "look_for": "Arrows move the slider; plain keys stay in the box; a click in the text puts the caret back with nothing lost.",
       "why": "Where the browser's focus goes is not modelled in the tests."},
    ],
  },
  {
    "part": 2, "pr": 3452, "branch": "livelits-mvp-htmlproj", "base": "livelits-mvp-hazeldom",
    "title": "The HTML projector: an HTML value drawn in the program, its handlers rewriting it",
    "size": "22 files, +1,207 −62 against Part 1",
    "summary": "An <code>^^html(...)</code> projector draws an HTML value written in the program; a handler is a function from that HTML to new HTML, written back into the text.",
    "state": "Ready for review; lands after Part 1.",
    "adds": [
      "An <code>html</code> projector draws an HTML value written in the program with HazelDOM. It draws the syntax, not its value: <code>Text(string_of_int(n))</code> draws as a marked hole until a msg writes it out.",
      "A handler's msg is a function from the drawn HTML to new HTML; firing it writes <code>msg(html)</code> into the program in its place (Elm's architecture, the text as the model).",
      "When a msg writes nothing, the box says why. A handler sees only the builtins and its own HTML, and the box names any program-only name it used.",
      "One key rule for html and livelit boxes (<code>HazelDOM.keep_keys</code>). A counter on the Projectors reference slide.",
    ],
    "ci": "Head <code>6da3a3273d</code> (Part 1 merged in, 12-27): Static checks and Fast checks pass; Full tests skipped. Part 1's 12-28 commits are not merged up yet.",
    "tested": [
      "<code>test/Test_HTMLProj.re</code>, 24 new cases: which programs are taken and declined; typing of <code>^^html(...)</code>, with a type error kept; drawing; the counter clicked twice gives <code>Text(\"2\")</code>; an input's handler; a msg that makes a non-HTML value writes nothing; key routing. The rewrite cases go through the projector's real view, a real click or input event and the <code>SetSyntax</code> it sends, then re-parse the text.",
      "<code>Test_HazelDOM</code>: the exported <code>constructor_of</code>.",
    ],
    "not_ci": [
      "The box is a fixed 40 by 12; how it sits in the program, and whether it is readable, is by eye.",
      "Findings: F21 (a written-back string with a quote or line break, now escaped), F26 and F28–F33 fixed 12-27. Left for Cyrus and Matthew as design questions: F22–F25, F27 and F29 (what a click writes back, and handlers that see the program's own names).",
    ],
    "try": [
      {"id": "p2-counter", "added": "2026-12-27", "status": "untried",
       "what": "The counter on the Projectors reference slide",
       "steps": ["Open the Part 2 build, go to the Projectors reference slide, find the counter (section C).",
                 "Click + five times quickly, then Ctrl+Z three times."],
       "look_for": "The 0 in the program text becomes 1, 2, ... with no lost click, and undo steps back one click at a time.",
       "why": "Lost clicks under fast input and how undo feels are timing and feel; the test clicks twice, slowly."},
      {"id": "p2-quote-text", "added": "2026-12-27", "status": "untried",
       "what": "A handler that writes text with a quote in it (mm's 3452/F21)",
       "steps": ["In a scratch slot, type: <code>^^html(Div([], [Input([OnInput(fun s -&gt; fun h -&gt; Div([], [Text(s)]))])]))</code>",
                 "Type <code>say \"hi\"</code> into the input box."],
       "look_for": "Fixed 12-27 (F21): the text should read <code>Text(\"say \\\"hi\\\"\")</code> with the quotes escaped, and the program should still parse. Say if it breaks.",
       "why": "What a broken write looks like on screen, and whether it can be recovered by hand."},
    ],
  },
  {
    "part": 3, "pr": 3453, "branch": "livelits-mvp-defs", "base": "cut/4b-written-signature",
    "title": "Livelits defined in the program: let ^name = { ... }, checked and expanded, no splices",
    "size": "31 files, +2,782 −244 against Cyrus's modules piece 4b (includes Part 1; its own part is 9 source files)",
    "summary": "A program defines a livelit as a module, <code>let ^name = { ... }</code>; it is checked against the Livelit signature and a use <code>^name(model)</code> evaluates to <code>expand(model)</code>.",
    "state": "Ready for review, stacked on Cyrus's modules pieces 4 and 4b (#3451, #3455); merges after them and Part 1. Merging Part 2 into it now conflicts in 32 files. <b>On hold (12-27, mm):</b> leave Parts 3–9 as they are until Cyrus's <code>cut/4b-written-signature</code> is rebuilt on his printing PRs and its new commit is posted; a merge before that would be thrown away.",
    "adds": [
      "<code>let ^name = { type Model; type Action; type Expansion; init; update; view; expand }</code>, checked by piece 4's module-against-signature analysis, so a wrong member is an error where it is written.",
      "A use <code>^name(model)</code> checks its model against Model and evaluates to <code>^name.expand(model)</code>.",
      "A livelit name binds only as a let's whole pattern. The signature's <code>UpdateCmd</code>, <code>ViewCmd</code> and <code>HTML</code> always mean the builtins (hygienic).",
      "Statics and evaluation only: the editor does not yet draw a defined livelit's uses (Part 4 does).",
    ],
    "ci": "Static checks and Fast checks pass, as on its base #3455; Full tests skipped.",
    "tested": [
      "<code>test/Test_UserLivelits.re</code>, 13 cases: a well-formed definition; a helper member; a definition that isn't a module written out; <code>let ^x = ?</code>; a missing member and a missing type; a view answering a String; wrong init and expand.",
      "<code>Test_Evaluator_Livelit</code> (a use evaluates to its expansion), <code>Test_Mark</code> (the binding errors), <code>Test_Statics_Prelude</code>, <code>Test_HazelDOM</code> (lists carry their element type).",
    ],
    "not_ci": [
      "Whether the error messages read well where they appear in the editor.",
      "6 open findings in mm, 3 of them bugs: a livelit whose types come from its own inner module is checked against the wrong types (3453/F10); typing a definition named like a built-in livelit turns its name into a slider (F11); go to definition doesn't find a defined livelit (F12).",
    ],
    "try": [
      {"id": "p3-define-dbl", "added": "2026-12-27", "status": "untried",
       "what": "Type a definition from scratch",
       "steps": ["In a scratch slot of the Part 3 build, type the <code>^dbl</code> program below letter by letter (don't paste).",
                 "Then misspell <code>expand</code>, and change <code>view</code> to answer <code>Pure(\"x\")</code>."],
       "program": "let ^dbl = {\n  type Model = Int; type Action = Int; type Expansion = Int;\n  let init = Pure(1);\n  let update = fun m -> fun a -> Pure(m + a);\n  let view = fun m -> Pure(Text(\"n\"));\n  let expand = fun m -> m * 2\n} in ^dbl(3)",
       "look_for": "The result is 6. While typing, the errors are where you are typing and say something you can act on; nothing jumps.",
       "why": "The tests check each finished program's errors, not what the editor shows while the definition is half typed."},
      {"id": "p3-slider-name", "added": "2026-12-27", "status": "untried",
       "what": "A definition named like a built-in (mm's 3453/F11)",
       "steps": ["Type <code>let ^slider = {</code> and go on."],
       "look_for": "Today the name is expected to turn into a slider; report what happens.",
       "why": "It's an editor trigger on typing, not in the statics the tests read."},
    ],
  },
  {
    "part": 4, "pr": 3456, "branch": "livelits-mvp-proj", "base": "livelits-mvp-defs",
    "title": "The livelit projector for livelits defined in the program",
    "size": "50 files, +2,319 −177 against Part 3 (includes Part 2)",
    "summary": "A use of a defined livelit is drawn: its view's HTML in a box, its handlers' actions run through update and the new model written into the program.",
    "state": "Ready for review, stacked on Part 3 with Part 2 merged in. Last commit 8e630488b8 (12-27): open models kept out of livelit writes, failed updates explained in the box. <b>On hold (12-27, mm):</b> leave Parts 3–9 as they are until Cyrus's <code>cut/4b-written-signature</code> is rebuilt on his printing PRs and its new commit is posted; a merge before that would be thrown away.",
    "adds": [
      "The box draws <code>view(model)</code> with HazelDOM; a handler's action runs <code>update(model)(action)</code> and the new model is written in place of the old. Typing <code>^name</code> and a space starts a use at <code>init</code>'s model.",
      "A definition may use lets above it: the editor runs it with just the lets it depends on, closed, under the builtins, with a cache, so an unrelated failing let doesn't stop it. It stops at 100,000 steps and the box says it took too long.",
      "A variable bound by a function's parameter has no value in the editor; the box says so.",
      "View runs once per redraw (memoized, at most 64 entries). The Livelits reference slide gets a defined slider, <code>^pct</code>.",
    ],
    "ci": "Head <code>8e630488b8</code>: Static checks and Fast checks pass; Full tests skipped.",
    "tested": [
      "<code>test/Test_UserLivelitProj.re</code> through the projector's real view, HazelDOM events and <code>SetSyntax</code>: drawing a counter, a slider, a pair model and a use inside <code>1 + ...</code>; a click on <code>^ctr(3)</code> gives <code>^ctr(4)</code>; a drag to 60 gives <code>^pct(60)</code>; dependencies (a chain, a shadowed name, a pattern binding two names); an unrelated looping let; the parameter and too-long messages.",
      "Updates to Test_HTMLProj, Test_HazelDOM, Test_LivelitProj and Test_Evaluator_Livelit for the merged base; several probe and table tests touched by the merge.",
    ],
    "not_ci": ["Matthew tried the defined slider in a browser on 12-24, before the 12-26 review fixes (memoized view, lookups in the program first)."],
    "try": [
      {"id": "p4-pct-drag", "added": "2026-12-27", "status": "untried",
       "what": "Drag the defined slider <code>^pct</code>",
       "steps": ["Open the Part 4 build, Livelits reference slide, section 3.", "Drag the slider across its range quickly; undo."],
       "look_for": "The percent text and the <code>25</code> in <code>^pct(25)</code> follow the drag as smoothly as the built-in slider does.",
       "why": "Speed under a drag (view memo, cache) is felt, not unit tested."},
      {"id": "p4-new-use", "added": "2026-12-27", "status": "untried",
       "what": "Start a new use by typing",
       "steps": ["Below the definition, type <code>^pct</code> and a space."],
       "look_for": "A slider appears at 50 (init's model), and the caret lands somewhere sensible after it.",
       "why": "Caret placement after the trigger is an editor feel."},
    ],
  },
  {
    "part": 5, "pr": 3443, "branch": "livelits-mvp-core2", "base": "livelits-mvp-proj",
    "title": "Splices and splice refs",
    "size": "212 files, +7,792 −724 against Part 4",
    "summary": "Splices: regions of client code inside a livelit's box (and table cells), edited as small programs of their own, with <code>new_splice</code>, <code>set_splice</code> and <code>eval_splice</code>.",
    "state": "Re-ported 12-26 onto Part 4 as splices and splice refs only. First-review fixes pushed. Blocked, like Parts 5-9, on Modules II in dev. <b>On hold (12-27, mm):</b> leave Parts 3–9 as they are until Cyrus's <code>cut/4b-written-signature</code> is rebuilt on his printing PRs and its new commit is posted; a merge before that would be thrown away.",
    "adds": [
      "Editor splices: projector syntax is a segment; splice terms for expressions, patterns and types; measuring; caret routing, where a splice is edited as a small program of its own; sub-editors; table cells as splices.",
      "Livelit splices: <code>UpdateCmd</code> gains NewSplice and SetSplice, <code>ViewCmd</code> gains EvalSplice, Editor and ResultView, chained by <code>Bind</code>, with helpers <code>new_splice</code>, <code>set_splice</code>, <code>eval_splice</code>. Each splice is typed in the client's scope.",
      "mm's repairs for nine of the ten faults it found trying splices on 12-25.",
    ],
    "ci": "Head <code>be0a348a7e</code> (12-27): Static checks and Fast checks pass (the formatting line is fixed); Full tests skipped. The out-of-memory fix is here: the evaluator no longer writes each closure's environment into values (12674092e8 and follow-ups).",
    "tested": [
      "<code>test/Test_SpliceSessions.re</code>: random editing sessions (QCheck, 12 per run in the quick suite) on programs with splices, going through the page's own key handler and clicks, checking 8 laws after every step: apart, undo, statics, caret, vertical, reread, ids, no raise. A hunt mode (<code>SPLICE_HUNT</code>) runs more by hand.",
      "<code>test/Test_SubEditor.re</code>: a sub-editor per cell, its syntax is the cell's, it draws the caret only in its cell, a point in it is in the splice.",
      "<code>Test_UserLivelitProj</code>: init's <code>new_splice</code> makes a splice and answers its ref; an update's <code>eval_splice</code> says why it fails (a view-only command). About 38 new cases in all, plus editing, read-back and parser suites touched.",
    ],
    "not_ci": [
      "Open, from the description: unfinished code in a cell (<code>let q = </code>, a lone <code>(</code>) loses all cells when the program is read back from text. This needs a text-form decision (Matthew and Cyrus).",
      "Open: inside an update, <code>eval_splice</code> is not a type error, only a run-time one, since Bind joins the two command types.",
      "Not tried in a browser. 9 open findings in mm, one a regression: an update or init can write a bare variable name (3443/F15).",
    ],
    "try": [
      {"id": "p5-splice-edit", "added": "2026-12-27", "status": "untried",
       "what": "Edit inside a splice",
       "steps": ["In a scratch slot of the Part 5 build, enter the splice program below.",
                 "Click into a splice (the <code>x</code> or the <code>2</code> in the use, or its field in the box); type, select with Shift+arrows, delete, and undo.",
                 "Press Left at the splice's start and Right at its end; press Up and Down."],
       "program": "let x = 1 in\nlet ^two = {\n  type Model = (lo=SpliceRef, hi=SpliceRef); type Action = Int; type Expansion = Int;\n  let init = Bind((new_splice((IntT, Some(\"0\"))), fun lo ->\n    Bind((new_splice((IntT, Some(\"9\"))), fun hi -> Pure((lo=lo, hi=hi))))));\n  let update = fun m -> fun a -> Pure(m);\n  let view = fun m -> Bind((eval_splice(m.lo), fun r -> Pure(Text(\"n\"))));\n  let expand = fun m -> case (m.lo, m.hi) | (SpliceRef((_, lo)), SpliceRef((_, hi))) => lo + hi end\n} in\n^^livelit(^two((lo=(x), hi=(2))))",
       "look_for": "The caret stays in the splice while you edit it and leaves only at its edges; the program around doesn't move; undo restores the splice, not some other part. (The program is <code>Test_UserLivelits</code>' <code>^two</code>; the result should be 3, and follow your edits.) Then type <code>^two</code> and a space below it: the new use's splices should hold 0 and 9, from init.",
       "why": "The random sessions check laws about the zipper, not whether moving in and out of a splice feels right on screen."},
      {"id": "p5-table-reload", "added": "2026-12-27", "status": "untried",
       "what": "Table cells kept as written, on reload",
       "steps": ["On a slide with a table (the b2t2 example tables), edit a cell to <code>1 + 2</code>, another to unfinished code such as <code>let q = </code>.",
                 "Reload the page."],
       "look_for": "The finished cell keeps <code>1 + 2</code> as written. The unfinished one is the known open fault: note whether all cells are lost, as described.",
       "why": "Reload goes through the browser's saved state; the tests read text back but not this path."},
      {"id": "p5-caret-routing", "added": "2026-12-27", "status": "untried",
       "what": "Clicks into splices and table cells",
       "steps": ["Click in the middle of a splice's text, at its very end, and just outside its box.", "Do the same in a table cell, then press Down from a selection in a cell (mm's crash, repaired)."],
       "look_for": "The caret lands where you clicked, drawn only in that cell; no crash.",
       "why": "Pixel positions of clicks and the drawn caret are not checked by the tests' coordinates."},
    ],
  },
  {
    "part": 6, "pr": 3444, "branch": "livelits-mvp-jit", "base": "livelits-mvp-core2",
    "title": "hazel-jit for livelit views and updates",
    "size": "13 files, +2,378 −23 against Part 5",
    "summary": "A livelit's view and update compile to JavaScript, with a <b>Compiled livelits</b> toggle in the Developer menu to turn it off.",
    "state": "Draft in the queue; blocked on Modules II. <b>On hold (12-27, mm):</b> leave Parts 3–9 as they are until Cyrus's <code>cut/4b-written-signature</code> is rebuilt on his printing PRs and its new commit is posted; a merge before that would be thrown away.",
    "adds": [
      "<code>HazelJit</code> and <code>HazelJitValue</code>, ported from #2817: a livelit's view and update compile to JavaScript, with the bench and <code>try_compile</code> exported.",
      "A <b>Compiled livelits</b> setting (<code>Settings.compiled_views</code>) in the Developer menu (NutMenu); LivelitProj reads it. On by default.",
      "A compiled update answers only <code>Pure</code>: anything else (splices, foreign writes, the JS monad) runs on the interpreter.",
    ],
    "ci": "Head <code>1909af3572</code>: Static checks and Fast checks pass; Full tests skipped.",
    "tested": [
      "<code>Test_UserLivelitProj</code>: 3 new cases on what compiles: Nat subtraction stops the run, Int subtraction is compiled, SInt arithmetic stops the run.",
    ],
    "not_ci": [
      "That compiled and interpreted views draw the same, across real livelits, and that compiled ones are faster, is not tested here.",
      "Whether the toggle takes effect without a reload. mm 3444/F6 (compiled views always on) was claimed fixed by the toggle and is still marked open. 5 open findings.",
      "<b>Found on the loaner (12-27, local patch, not pushed):</b> the jit didn't recognize <code>Bind</code> and <code>Pure</code> written as constructors applied to types, so it fell back to the interpreter. Codex's <code>06-constructors.diff</code> fixes it; it lands after Cyrus's rebuild.",
    ],
    "try": [
      {"id": "p6-toggle", "added": "2026-12-27", "status": "untried",
       "what": "Compiled views on and off with the toggle",
       "steps": ["Open the Part 6 build, Livelits reference slide.", "Drag <code>^pct</code>; open the Developer menu and turn off Compiled livelits; drag again; turn it back on."],
       "look_for": "The slider draws the same both ways; with it off, nothing breaks; if one way is visibly slower, say which.",
       "why": "Same drawing and felt speed in a real page; the tests compile three small programs."},
    ],
  },
  {
    "part": 7, "pr": 3445, "branch": "livelits-mvp-foreign", "base": "livelits-mvp-jit",
    "title": "Foreign data by a ref: foreign_new, foreign_set, foreign_get, queries",
    "size": "19 files, +910 −61 against Part 6",
    "summary": "Livelit state kept beside the program, not in its text: <code>foreign_new</code> in init, <code>foreign_set</code>/<code>foreign_get</code>/<code>foreign_modify</code>, and reads of a <code>Query(T)</code> value that update live.",
    "state": "Draft in the queue; blocked on Modules II. <b>On hold (12-27, mm):</b> leave Parts 3–9 as they are until Cyrus's <code>cut/4b-written-signature</code> is rebuilt on his printing PRs and its new commit is posted; a merge before that would be thrown away.",
    "adds": [
      "A foreign store beside the program. <code>foreign_new</code> in a livelit's init answers a <code>ForeignRef</code>; <code>foreign_get</code>, <code>foreign_set</code> and <code>foreign_modify</code> read and write it. An update's writes are committed only if the whole update succeeds.",
      "A query is a value of the builtin type <code>Query(T)</code> = <code>(foreign_ref, period, project)</code>; a read of one by ordinary syntax (<code>q.n</code>) elaborates to <code>foreign_query</code>. A record with those fields but not that type is no query.",
      "The eval worker gets a snapshot of the store with each run, so queries below the livelit update when it writes.",
    ],
    "ci": "Head <code>67ea78d4b5</code>: Static checks and Fast checks pass; Full tests skipped. That commit fixed a read of a query named <code>%foreign_query</code> outside its co_ctx, which only the full tests catch; the loaner ran the full <code>UserLivelitProj</code> suite at the new head: 60 of 60 pass.",
    "tested": [
      "<code>Test_UserLivelitProj</code>, 7 new cases: init's foreign_new stores under a fresh id; update reads and writes and view reads; an update that fails writes nothing; foreign_modify; the worker's copy is not a write; foreign_query reads the store; a read of a query elaborates to foreign_query (and a look-alike record doesn't).",
      "Touched: <code>Test_WorkerServer</code>, <code>Test_EvalResult</code>, <code>Test_Derivation</code>, <code>Test_NestedTypes</code>.",
    ],
    "not_ci": [
      "That a query in the result panel updates while you drag, and how soon. 6 open findings, five claimed fixed and not yet checked; one is that each change to foreign data re-runs every open program (3445/F7). Open design question 3445/F4: should a dot read on a query skip the fields foreign_ref, period and project?",
      "<b>Found on the loaner (12-27, local patch <code>07-foreign.diff</code>, not pushed):</b> a compiled update didn't run the foreign commands, built-ins weren't resolved in compiled code, and a compiled drawing kept a stale cache after a foreign write that returned the same ref (expected 9, got 5). Fixed with tests; lands after Cyrus's rebuild.",
    ],
    "try": [
      {"id": "p7-live-query", "added": "2026-12-27", "status": "untried",
       "what": "Queries update live after foreign_set",
       "steps": ["In a scratch slot of the Part 7 build, enter the counter below, which keeps its count in foreign data, and a query below it that reads the count.",
                 "Click the livelit's button several times, quickly."],
       "program": "let ^f = {\n  type Model = ForeignRef; type Action = Int; type Expansion = ForeignRef;\n  let init = foreign_new(1);\n  let update = fun m -> fun a -> Bind((foreign_get(m), fun n ->\n    Bind((foreign_set((m, n + a)), fun u -> Pure(m)))));\n  let view = fun m -> Bind((foreign_get(m), fun n ->\n    Pure(Button([OnClick(1)], [Text(string_of_int(n))]))));\n  let expand = fun m -> m\n} in\nlet r = ^^livelit(^f(ForeignRef((\"f0\", 1)))) in\nlet q : Query((n = Int)) = (foreign_ref = r, period = 1., project = fun x : Int -> (n = x)) in\nq.n",
       "look_for": "The button's number and the result <code>q.n</code> both go up on each click, without editing the program; the program text itself doesn't change. (Built from <code>Test_UserLivelitProj</code>'s foreign program, with <code>expand</code> answering the ref so the query can name it. Untested as a whole: tell Claude if it doesn't check.)",
       "why": "The live path runs through the eval worker and the page's redraw; the tests call the store directly."},
      {"id": "p7-reload", "added": "2026-12-27", "status": "untried",
       "what": "Foreign data across a reload",
       "steps": ["After a few clicks above, reload the page."],
       "look_for": "Say what the count is after the reload. The design keeps foreign data out of the text; whether it should survive a reload is a question to settle.",
       "why": "A question of intent as much as of correctness."},
    ],
  },
  {
    "part": 8, "pr": 2873, "branch": "cells-and-actions", "base": "livelits-mvp-foreign",
    "title": "The JS monad: arrays, cells and objects, run only in a livelit's init and update",
    "size": "79 files, +3,495 −73 against Part 7",
    "summary": "<code>JS(T)</code>: mutable arrays, cells and objects as effects, run only by a livelit's init and update, with <code>UpdateCmd</code>'s splice and foreign commands allowed inside.",
    "state": "Re-ported 12-26 onto the new Part 7; open questions for Matthew and Cyrus in the PR. Blocked on Modules II. <b>On hold (12-27, mm):</b> leave Parts 3–9 as they are until Cyrus's <code>cut/4b-written-signature</code> is rebuilt on his printing PRs and its new commit is posted; a merge before that would be thrown away.",
    "adds": [
      "A value of type <code>JS(T)</code> describes effects ending in a T: <code>floats32</code>, <code>cell</code>, <code>get</code>, <code>set</code>, <code>each</code>, objects, chained by <code>bind</code> and <code>pure</code>, or <code>let p &lt;- m in e</code>.",
      "Only a livelit's init and update run one (<code>UserLivelitEval.walk_js</code>); ordinary code can build and pass one but not run it. A <code>JS</code> node in a view is an error. A failed run writes nothing.",
      "<code>JS(T)</code> and <code>UpdateCmd(T)</code> are consistent, so a JS bind may start with <code>foreign_set</code> or <code>new_splice</code>.",
    ],
    "ci": "Head <code>338a6dff8e</code>: Static checks and Fast checks pass; Full tests skipped.",
    "tested": [
      "New <code>Test_Evaluator_Act</code> and <code>Test_Evaluator_ActHoles</code>: arrays, cells and objects, and holes in them.",
      "<code>Test_UserLivelitProj</code>: a JS computation's answer; <code>each</code>; a JS bind over <code>foreign_set</code> and over <code>new_splice</code>; a failed run leaves the foreign data alone. <code>Test_UserLivelits</code>: <code>JS(Model)</code> in init and update; an action then a value is an error.",
      "Parser, grammar, pretty-printer and type suites for the <code>let &lt;-</code> syntax and the new types. About 25 new cases in all.",
    ],
    "not_ci": [
      "No browser run. 9 open findings; mm 2873/F11: a large loop in an update can freeze the editor (claimed fixed, not checked).",
    ],
    "try": [
      {"id": "p8-view-only-error", "added": "2026-12-27", "status": "untried",
       "what": "The error shown when an update uses a view-only command, or a view a JS one",
       "steps": ["In the Part 8 build, write a livelit whose update is <code>fun m -&gt; fun a -&gt; Bind((eval_splice(m), fun v -&gt; Pure(m)))</code>, and fire it.",
                 "Then one whose view answers <code>pure(Text(\"x\"))</code> (lower-case: a JS value)."],
       "look_for": "A message in or by the box that says what was wrong and where, in words a student can act on; the editor stays usable.",
       "why": "The tests check that it fails and with which string, not where it shows or whether it reads well."},
      {"id": "p8-js-update", "added": "2026-12-27", "status": "untried",
       "what": "A JS update in the editor",
       "steps": ["Write a livelit whose update is <code>bind(foreign_new(a), fun _ -&gt; pure(m + a))</code> (from the tests), and click it many times."],
       "look_for": "Each click updates the model, with no slowdown as clicks pile up.",
       "why": "Arrays and objects made in an update live in editor tables that nothing clears; growth over a session is felt, not tested."},
    ],
  },
  {
    "part": 9, "pr": 3446, "branch": "livelits-mvp-games", "base": "cells-and-actions",
    "title": "Pinball and Gnome Dig as livelits, their state foreign",
    "size": "4 files, +1,562 against Part 8",
    "summary": "Two games written as livelits: state in foreign data, a pure step function, updates in the JS monad.",
    "state": "Draft in the queue; blocked on Modules II. <b>On hold (12-27, mm):</b> leave Parts 3–9 as they are until Cyrus's <code>cut/4b-written-signature</code> is rebuilt on his printing PRs and its new commit is posted; a merge before that would be thrown away.",
    "adds": [
      "<code>hazel-programs/docs/livelits/pinball-aside.hz</code> and <code>gnome-dig-aside.hz</code>. init is <code>foreign_new</code>; update is <code>bind(foreign_get(r), fun m -&gt; bind(foreign_set(r, step_state(m)(a)), fun _ -&gt; pure(r)))</code>.",
      "No subscriptions in this base: the step and frame buttons advance the games; nothing ticks them every frame. JS updates run on the interpreter, so the 60 fps path isn't addressed.",
      "These files are not in the web build (only <code>docs/reference</code> and <code>docs/b2t2</code> are copied), so they are not slides; paste them into a scratch slot.",
    ],
    "ci": "Head <code>853e018c11</code>: Static checks and Fast checks pass; Full tests skipped.",
    "tested": [
      "<code>test/Test_LivelitGames.re</code>, quick: Pinball's program checks with no errors; Gnome Dig's program checks; Gnome Dig plays as the editor does (definition, init stores a state, NewGame, KeyDown and Frames each change it, view draws a Div).",
      "<b>Marked <code>`Slow</code>, so not run in this PR's CI:</b> both games' runs (init, updates, view). Pinball now builds a board when a game starts, not all ten in its definition (c585fb4e1c). Updates have their own step limit, 1,000,000; definitions and views keep 100,000. Measured with no limit: Gnome Dig's NewGame(7.) takes 21,754,530 steps and Frames(10.) 1,984,572; Pinball's Frames(10.) 2,647,243; both views take more than 100,000.",
      "The out-of-memory runs are fixed (12-27, 12674092e8): the evaluator substituted every closure's environment into a value, making Gnome Dig's definition 419,024 nodes; the fix is in Part 5.",
      "<b>On the loaner (12-27), with Codex's local patches for Parts 3, 6, 7 and 9:</b> 104 of 104 livelit tests pass without <code>-q</code>, the games compiled with no fallback; the patched quick suite passed all 11,472 cases. With compiled updates the games run within the limits; the interpreter alone does not.",
    ],
    "not_ci": [
      "The main parser (menhir) can't read <code>let ^name = ...</code>, so the fast parse fails on these programs and the editor falls back on typing the text, which is quadratic: the editor may open them slowly. The test works around it. <b>Fixed on the loaner</b> (local patch <code>03-parser.diff</code> for Part 3: all 76 corpus files parse on the fast path in 3.2 s, and it agrees with the editor's parser on both games); lands after Cyrus's rebuild.",
      "In the editor, on the interpreter: both games' views take more than the 100,000 steps a view may, so their boxes will probably say they took too long.",
      "7 open findings; 3446/F1 is the parser problem above.",
    ],
    "try": [
      {"id": "p9-gnome-dig", "added": "2026-12-27", "status": "untried",
       "what": "Play Gnome Dig with the step and frame buttons",
       "steps": ["Open <a href=\"" + GH + "/blob/livelits-mvp-games/hazel-programs/docs/livelits/gnome-dig-aside.hz\">gnome-dig-aside.hz</a>, copy it, and paste it into a scratch slot of the Part 9 build. Time how long the paste takes to settle.",
                 "Start a new game; press the arrow keys with the box focused; press the frame button several times."],
       "look_for": "The board draws; keys move the gnome; frames advance it. Say how long opening took and how each step feels.",
       "why": "Game play, drawing and opening time are by eye and clock; the test checks that the state changes."},
      {"id": "p9-pinball", "added": "2026-12-27", "status": "untried",
       "what": "Open Pinball",
       "steps": ["Paste <a href=\"" + GH + "/blob/livelits-mvp-games/hazel-programs/docs/livelits/pinball-aside.hz\">pinball-aside.hz</a> into a scratch slot of the Part 9 build.",
                 "If it draws, use Tick and the flipper keys."],
       "look_for": "The definition should now check quickly (boards built at a game's start). Expected: the view says it took too long (more than 100,000 steps on the interpreter). Report what it shows, and how long the paste took.",
       "why": "Confirms which step limit stops it in the page, and how the editor copes with an 869-line program."},
    ],
  },
]

# requests that span parts
CROSS = [
  {"id": "x-nothing-tried", "added": "2026-12-27", "status": "untried",
   "what": "First browser pass over the whole stack, bottom up",
   "steps": ["Open each part's build in order, 1 to 9, and do its first item.", "Stop at the first part that misbehaves: the parts above it carry the same code."],
   "look_for": "Each part's first item works; note the first part where one doesn't.",
   "why": "No part of the stack at its current head has been tried in a browser. Parts 1, 2 and 4 were tried on 12-24, on heads since changed by review fixes and merges."},
]

# ---- Slides (12-27). Source: hazel-work-notes/drafts/livelit-slides-inventory.md, read-only investigation.
# Matthew, 12-27: "Please have the parts of report [105] talk about the slides included. And what I should test on each."
# Every head registers only docs/reference (incl. "Livelits / Builtins") and b2t2; no ?slide= deep links (DeepLink.re dropped).
REF_PARSE = ("Open it from the slide menu with the console open; note any <code>SLOW PARSE</code> line and the seconds it takes to open "
             "(the main parser can't read <code>let ^name</code>, so the editor falls back on a slow parse).")
REF = {  # reference slides every head inherits from dev, with what to test by hand
  "builtins": ("Livelits / Builtins (livelits-builtins.hz)", "Drag the slider and emotion livelits: smooth drag, caret and focus back in the text after. " + REF_PARSE),
  "projectors": ("Projectors (projectors.hz)", "Fold, check-box and slider projectors: layout beside the text, caret in and out of each."),
  "probes": ("Probes (probes.hz)", "Probe values update live as you edit above them. " + REF_PARSE),
  "tables": ("Tables (tables.hz)", "Edit a cell; the caret stays in it; layout holds. " + REF_PARSE),
  "tuples": ("Tuples (tuples.hz)", REF_PARSE),
}
RESTORE_NOTE = "testable once restored"
SLIDES = {
  1: {"now": ["builtins", "probes", "tables", "tuples"], "restore": [],
      "restore_note": "Part 1 never carried the livelit decks; nothing to restore here."},
  2: {"now": ["builtins", "projectors"], "restore": [],
      "restore_note": "Parts 1-4 never carried the decks. The inventory places Emotion and Color Picker at Parts 2-4; restore them at Part 3 or 4."},
  3: {"now": ["builtins"], "restore": [
        ("Define a Slider (defined-slider.hz), S", "Define the livelit by hand; errors appear where you type; the slider drags."),
        ("Emotion (emotion.hz), S", "Click the face's parts; each click updates the model in the text, focus stays in the box."),
        ("Color Picker (color-picker.hz), S", "Pick colors fast; the expansion value below follows live."),
        ("Higher-order, Functional Expansion (expansion.hz), S-M", "Edit the expansion function; the result updates without a jump."),
        ("Either, Two Versions: About, Unknown Expansion, Type Parameter (either/*.hz), S-M", "Read the error placement and wording as each use changes type."),
        ("Expansion Type Errors: About, Functional 1-3 (expansion-errors/*.hz), S-M", "Errors land on the mismatched use and read well.")],
      "restore_note": "About half a day for Parts 3 and 4 together, mostly a mechanical rewrite (<code>do</code> to <code>Bind</code>, <code>Html.*</code> to constructors)."},
  4: {"now": ["builtins"], "restore": [
        ("Lockable Cell (lockable-cell.hz), S", "Lock and unlock; the caret and focus stay sensible; the model writes into the text."),
        ("Overview (overview.hz, 251 lines), M", "Read it through as a tour; every box draws and responds; how long it takes to open.")],
      "restore_note": "Part 4 is where a defined livelit is first drawn, so the drawn demos land here."},
  5: {"now": ["builtins", "tables"], "restore": [
        ("Color (Figure 3) (color-fig3.hz), M", "Edit the splices for each channel; the swatch updates live; caret stays in the splice."),
        ("Editable Parameters (splices-mvp.hz), M", "Edit inside splices: select, delete, undo; leave only at the edges."),
        ("Timings (timings.hz), M", "Watch the timings while dragging; say whether updates feel instant."),
        ("Dynamic Row or Column (splice-row.hz), M", "Add and remove splices; layout reflows; focus lands in the new one."),
        ("Result View (result-view.hz), M", "Splice results in the box update as you type in the splice."),
        ("Splices in Text (splices-in-text.hz), M", "Caret through text and splices, by arrows and clicks.")],
      "restore_note": "About half a day: port to <code>splice_ref</code>. This is the Part whose 12-26 re-port (72086044cf) dropped every deck."},
  6: {"now": ["builtins"], "restore": [
        ("Advanced / JavaScript (advanced/javascript.hz), M", "Deferred with the JS monad (12-23 plan); then: compiled and interpreted draw the same.")],
      "restore_note": "Dropped by 52aa606154 when the new Part 5 was merged in. No slide of its own is ready to restore now."},
  7: {"now": ["builtins"], "restore": [
        ("Foreign: Data Beside the Program (foreign.hz, 119 lines), S-M", "Click the livelit; the query below updates live without the text changing; say how soon and what a reload keeps.")],
      "restore_note": "About 30-60 minutes: 4 <code>do</code> to <code>Bind</code>, <code>Html</code> to constructors, a <code>Query(T)</code> expansion. Dropped by d7e30b62f2. The slide Matthew asked about."},
  8: {"now": ["builtins"], "restore": [],
      "restore_note": "No slide of its own; it carried the decks from Part 7 until e6894ada0a dropped them."},
  9: {"now": ["builtins"], "restore": [
        ("Pinball, Its Model Foreign (pinball-aside.hz), S", "Open time; whether the box says it took too long (338,440 steps vs 100,000); flippers if it draws."),
        ("Gnome Dig, Its Model Foreign (gnome-dig-aside.hz), S", "Open time; keys move the gnome; frames advance; drawing keeps up.")],
      "restore_note": "Minutes: both files are current and only need registering (2f39a9b054 kept the files, not the registration). Until then, paste them into a scratch slot, as below."},
}
LOST_LATER = ("Waiting on later PRs, not on any of the nine: Parameters (livelit parameters deferred), Hygiene 1-4 and Macro errors 1-3 "
              "(Macro is gone), the 15-slide Playground (rewrite each by script; Full Body, Witch and Scenes are large), and the 10-slide "
              "MVU deck (its runtime was dropped).")

CROSS += [
  {"id": "x-ref-slow-parse", "added": "2026-12-27", "status": "untried",
   "what": "Reference slides that define livelits: SLOW PARSE and open time",
   "steps": ["On any Part's build (Part 1 and Part 9 at least), open the browser console.",
             "From the slide menu, open Livelits / Builtins, then Probes, Tables and Tuples, one at a time.",
             "For each, count the seconds until it is editable, and note any <code>SLOW PARSE</code> line in the console."],
   "look_for": "Each opens in a second or two. A <code>SLOW PARSE</code> line means the main parser failed on <code>let ^name</code> and the editor fell back on the slow path.",
   "why": "Open time in a real page; the tests parse with a workaround."},
  {"id": "x-load-time", "added": "2026-12-27", "status": "untried",
   "what": "Fresh load time of each Part's build",
   "steps": ["In a private window (no saved state), open each Part's build.",
             "Count the seconds the spinning nut shows before the editor is usable.",
             "Compare Part 1 (hazeldom) with Part 5 (core2), Part 6 (jit) and Part 7 (foreign)."],
   "look_for": "All about the same as Part 1. Say which Part first gets slower, and by how much.",
   "why": "Matthew saw a very slow load on the foreign-data build. The load timer (LoadTimeline) was dropped in the re-port, so only a clock can tell now."},
]
