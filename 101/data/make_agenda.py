#!/usr/bin/env python3
"""Writes 101/data/agenda.json (^report(101), the agenda for Matthew's 1-1 with Cyrus, Wednesday 2026-12-16). Matthew,
2026-12-16: "a WIP report for my 1-1 meeting with Cyrus later today: status of the Foreign node idea, in Pinball, Gnome
Dig and Gnome World; status of the JIT in the same projects; status of our open PRs: has Cyrus added more reviews?", and
then a bonus item: adapton-ml helping with type checking, dev with the fix, and the modular editors (^report(100)).
Kept as Python so the long HTML strings need no JSON escaping; edit this, run it, then
python3 tools/publish_agenda.py 101 "what changed". Figures: 101/drivers/figs101.py (borrowed from this week's reports).
Reads data/prs.json (gh pr list, Matthew's open PRs) and data/cyrus.json (cyrus-'s comments and reviews on them)."""
import json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
R = lambda n: f'<code class="ref"><b>^report(</b>{n}<b>)</b></code>'
RL = lambda n: f'<a href="../{n:03d}/">{R(n)}</a>'
T = lambda n: f'<code class="ref"><b>^ticket(</b>{n}<b>)</b></code>'
UPDATED = "2026-12-16 10:35 MST"
AS_OF = "2026-12-16 08:45 MST (git and gh on hazelgrove/hazel, and the deployed builds, read then)"
DEMO = lambda url, label: f'<a class="demo" href="{url}">▶ {label}</a>'
B994 = "https://build.hazel.org/trial/994-pinball-livelit/"
B1018 = "https://build.hazel.org/trial/1018-gnome-world/"
FOREIGN_SLIDE = B994 + "?slide=livelits-foreign-data-beside-the-program&fresh=1"

# ---------------------------------------------------------------- 1. the Foreign node

foreign_idea = {
    "id": "foreign-idea", "title": "The Foreign node: the idea, and its slide rewritten this morning", "asked": "Matthew (his list, item 1)", "ticket": 1001,
    "status": "one slide shows it with a tape that outgrows the text; two faults found on that slide and fixed this morning; still a slide's own function, on drafts #3010 and #3202",
    "tone": "accent2", "as_of": AS_OF,
    "body": (
        "<p><b>A foreign node keeps a livelit's model in a store beside the AST, named by a key in the text. The text holds a small snapshot, and the program asks for fresher data at a period it names.</b></p>"
        f"<p><b>The slide, rewritten this morning.</b> {DEMO(FOREIGN_SLIDE, 'the idea in one slide')}</p><ul>"
        "<li><b>Its data is a tape that visibly outgrows the text:</b> a cellular automaton (Rule 110 on a ring), 128 cells a row. A click adds 1 or 100 rows, so the store passes ten thousand cells on the first big click. The livelit draws the newest 40 rows, each with its number.</li>"
        "<li><b>The use is one line, and its text never changes:</b> <code>^tape(foreign(\"0b6f…\", [[true]]))</code>, a key and a snapshot of one row of one cell.</li>"
        "<li><b>The program reads the store with ordinary Hazel:</b> <code>tape(1.)</code> asks for the grid no more than a second old; <code>length</code>, <code>nth</code> and <code>filter</code> do the rest. A second livelit shows the answer, and it follows each click.</li>"
        "<li><b>A checkpoint</b> is one more run of the compiled program with the store's value given to the use. At about 2,500 rows (320,000 cells) it took about 50 ms in Matthew's Firefox this morning (12 checkpoints, 664 ms in all); Pinball's take 2 to 7 ms.</li>"
        "</ul><p><b>Two faults the slide exposed, both fixed this morning</b> (on #3010's branch, checked on its deployed build's commit):</p><ul>"
        "<li><b>A reveal lost the answer.</b> Revealing any livelit's syntax (the eye) counts as an edit, which discards the compiled run's answers. The second livelit then showed the snapshot's answer, 1 row, until the next click. A game never showed this, because its ticks make a new checkpoint at once. Now a foreign use that the program asks about makes a checkpoint as soon as it is drawn after such an edit.</li>"
        "<li><b>A revealed foreign use wrote its whole store into the text.</b> A use showing its syntax holds it as one splice, and the compiled run did not see through the splice to the model, so the run had no parameter to give the store to. The next click fell back to writing the store into the program: 3 rows in the test, and it would have been 320,000 cells at Matthew's size. The run now sees through the splice (8 lines).</li>"
        "</ul><p><b>Still open</b> (<code>docs/livelits-aside.md</code>):</p><ul>"
        "<li>Between checkpoints the text is behind the store: a reload, an undo or a collaborator sees the snapshot. On this slide a reload starts the tape over.</li>"
        "<li>Before the first click the program sees the snapshot (1 row), not the store's first state.</li>"
        "<li>Keys are written by hand, and a copied use shares its key.</li>"
        "<li><code>foreign</code> is the slide's own identity function, not a builtin.</li>"
        "<li>A checkpoint redraws livelits, not the program's own result at the bottom of the slide, or probes.</li>"
        "<li>Pinball's history table stayed empty in Firefox on 12-11. Not re-checked since. This morning's counters show that checkpoints do run in Firefox, so the cause is elsewhere; the reveal fault above is one candidate.</li>"
        "</ul>"),
    "meeting": "Demo the slide. Then: should <code>foreign</code> become a builtin form with minted keys? And what should a reload, an undo or a collaborator see: the snapshot, or the store?",
}

foreign_pinball = {
    "id": "foreign-pinball", "title": "Pinball, its model foreign", "asked": "Matthew (his list, item 1)", "ticket": 994,
    "status": "58.9 fps foreign, against 42.1 fps with every tick written to the text; its history is a query; draft #3010",
    "tone": "accent2", "as_of": AS_OF,
    "body": (
        f"<p><b>Pinball plays at the screen's rate with its model foreign, and its history table was the first query answered from a foreign node</b> ({RL(86)}). "
        f"{DEMO(B994 + '?slide=livelits-pinball-foreign-model&hud&fresh=1', 'Pinball, foreign model')} {DEMO(B994 + '?slide=livelits-pinball&hud&fresh=1', 'Pinball, state in the text')}</p><ul>"
        "<li><b>How data flows out:</b> a tick runs the compiled update in the store, with no edit to the text, no statics and no worker. The program asks with a period, <code>score(2.)</code>, and reads the answer with ordinary Hazel (<code>q.current</code>, <code>q.history</code>).</li>"
        "<li><b>📜 make history:</b> a mode that plays to finish games fast, so the table can be checked: 9 games in 14 s, each row appearing within the 2 s the program asks for, each checkpoint 1.3 to 3.2 ms.</li>"
        "<li><b>A second foreign livelit reads the first:</b> the table's rows are a splice of <code>q.history</code>; its time zone is its own state. A zone click takes 92 ms; it took 775 ms when it edited the text.</li>"
        "<li><b>After this morning's fixes:</b> the slide loads and its eye toggles both ways with no error. It was not watched playing on the new build.</li>"
        "<li><b>Open:</b> the table in Firefox (item 1.1); Pinball still takes a step a frame, not by the clock.</li>"
        "</ul>"),
    "meeting": "Demo: 📜 make history, then switch the time zone.",
}

foreign_dig = {
    "id": "foreign-dig", "title": "Gnome Dig, its model foreign", "asked": "Matthew (his list, item 1)", "ticket": 998,
    "status": "55.7 fps foreign, against 1.8 fps in the text; with its roots, 57.1 fps against one frame in 17 s; draft #3010",
    "tone": "accent2", "as_of": AS_OF,
    "body": (
        f"<p><b>Gnome Dig is the game that needs foreign: its model is too large to write into the text every tick</b> ({RL(86)}). {DEMO(B994 + '?slide=livelits-gnome-dig-foreign-model&hud&fresh=1', 'Gnome Dig, foreign model')}</p>"
        "<table class=\"nums\"><thead><tr><th class=\"l\">game</th><th>every tick written to the text</th><th>model foreign</th></tr></thead><tbody>"
        "<tr><td class=\"l\">Pinball (a few dozen numbers and a log)</td><td>42.1 fps</td><td>58.9 fps</td></tr>"
        "<tr><td class=\"l\">Gnome Dig (224 cells, boulders, ghosts)</td><td>1.8 fps</td><td>55.7 fps</td></tr>"
        "<tr><td class=\"l\">Gnome Dig with its roots (~106,000 numbers of drawing)</td><td>one frame in 17 s</td><td>57.1 fps</td></tr>"
        "</tbody></table><ul>"
        f"<li><b>Its slow start is fixed</b> (12-14): a waiting game is answered with its starting numbers, without building the level. That evaluation took 9.6 s and now takes 9 to 30 ms ({RL(99)}).</li>"
        "<li><b>It steps by the clock,</b> so a 165 Hz screen does not run it 2.75 times fast; its robot (Dig.robot) plays it.</li>"
        "<li><b>Matthew's call, 12-14:</b> foreign is the only path for the Gnome games; the plain slides, state in the text, are no longer measured or fixed.</li>"
        "</ul>"),
    "meeting": "Is the plain slide (state in the text) worth keeping in the deck as the contrast, or should it go?",
}

foreign_world = {
    "id": "foreign-world", "title": "Gnome World as a livelit slide, foreign only", "asked": "Matthew (his list, item 1)", "ticket": 1018,
    "status": "new since 12-11: draft #3202 on #3010's branch; level 1 playable at 31–46 fps, water on demand",
    "tone": "accent2", "as_of": AS_OF,
    "body": (
        f"<p><b>Gnome World runs inside Hazel as one slide: a user-defined livelit whose model is foreign from the start.</b> {DEMO(B1018 + '?slide=livelits-gnome-world&fresh=1', 'Gnome World (arrows or WASD, X digs, Shift dashes, R the carpet, Q the water)')}</p><ul>"
        "<li><b>In</b> (Matthew's scope, 12-12): level 1 with digging, smooth scrolling, running and the magic carpet, gems and boulders, the great trees with ladders and bridges, other gnomes, birds and squirrels, a HUD with the minimap.</li>"
        "<li><b>The rules are Gnome world's own Hazel, unchanged</b> (<code>World.plan</code>, <code>World.step</code>, <code>Boulder.step</code>, <code>Fly.step</code>, <code>Folk</code>, <code>Bird</code>), written into the slide by a script, as Gnome Dig's are.</li>"
        "<li><b>Water, on demand:</b> <code>Water.hz</code>'s passes unchanged, over the awake blocks near the gnome. A check in the slide compares the boxed passes with the whole window, tile for tile.</li>"
        "<li><b>Firefox draws it:</b> the water's ~100 members made the livelit's lets 240 deep and overflowed Firefox's stack; they are now grouped, 27 deep.</li>"
        "<li><b>Not on this branch yet:</b> this morning's two foreign fixes are on #3010's branch; #3202's branch has not been merged up to it.</li>"
        "<li><b>Not yet in the slide:</b> the world's own drawing for ground, trees and houses (tiles by colour for now); villages, caverns and roots; levels 2 and 3; power-ups, beavers, weather, music.</li>"
        "</ul>"),
    "meeting": "Demo. Then: is a whole game as one livelit the right test of foreign, or should the next use be a smaller one that is not a game, as the tape slide is?",
}

# ---------------------------------------------------------------- 2. hazel-jit in the same projects

jit_games = {
    "id": "jit-games", "title": "hazel-jit in Pinball and Gnome Dig: compiled view and update", "asked": "Matthew (his list, item 2)", "ticket": None,
    "status": "compiled, both games run at 55–59 fps; with either half interpreted, 1 to 3 fps; the Full tests job takes 281 minutes on the game branches and two tests fail",
    "tone": "accent", "as_of": AS_OF,
    "body": (
        "<p><b>The games are playable because both halves of the livelit are compiled: the update that steps the model and the view that draws it.</b> With either one interpreted (<code>?jit_view=off</code>, <code>?jit_update=off</code>) a game runs at 1 to 3 fps.</p><ul>"
        "<li><b>Foreign and the jit meet at the checkpoint:</b> <code>foreign(key, literal)</code> compiles as a parameter of the slide's run, so a checkpoint runs that program again with the stored model, and nothing is compiled again.</li>"
        "<li><b>That parameter was missing for a revealed use</b> until this morning (item 1.1): the run looked for each use's model and did not see through the splice a revealed use holds.</li>"
        "<li><b>Compiled code is named</b> <code>hazel-jit-N.js</code>, so the browser's profiler shows it.</li>"
        "<li><b>Not green, and now partly explained</b> (10:30): the Full tests job on #3010 and #3202 is killed at its 100-minute limit. Given room to finish on Gnome World's branch (run 49800083011), the suite ran 7,030 tests in 281 minutes, against 67 minutes on the base branch (#2817), and <b>two tests fail</b> that the limit had been hiding:"
        "<ul><li><code>HeadlessRows</code>, corpus rows: 85 terms have no row, 31 in Gnome World's slide and 27 in each Gnome Dig slide.</li>"
        "<li><code>StaticsPasses</code>, the corpus within budget: the three Gnome slides analyze an expression 9 times and the two Pinball slides 6 times, against a budget of 5.</li></ul>"
        "The jit slide sweep is not the cost: it ends 12.5 minutes in. Where the other four hours go is not known yet, because the report's per-test times are all zero. A second run that stamps each result line with the clock started at 10:33 (run 49860500187). The deploys and the slide check pass.</li>"
        "</ul>"),
    "meeting": "The two failing tests are real: should the game slides meet the statics budget and the row check, or be left out of those two tests?",
}

jit_world = {
    "id": "jit-world", "title": "hazel-jit in Gnome World: a frame's cost, and the load", "asked": "Matthew (his list, item 2)", "ticket": 1018,
    "status": "a frame: update 1.6–4.1 ms, view 1.0–1.3 ms; first frame in Chrome 5.0 s, from 9.5 s",
    "tone": "accent", "as_of": AS_OF,
    "body": (
        f"<p><b>Compiled, Gnome World's slide spends a few milliseconds of a frame in Hazel; what is slow is the load</b> ({RL(99)}, revised this morning).</p>"
        "<table class=\"nums\"><thead><tr><th class=\"l\">Chrome, GitHub's runner, two runs</th><th>fps</th><th>update</th><th>view</th></tr></thead><tbody>"
        "<tr><td class=\"l\">water off: running, digging, the carpet</td><td>31–46</td><td>1.6–4.1 ms</td><td>1.0–1.3 ms</td></tr>"
        "<tr><td class=\"l\">first ~5 s after Q (20 to 24 blocks awake)</td><td>38–42</td><td>5.3–6.2 ms</td><td>1.6–1.7 ms</td></tr>"
        "<tr><td class=\"l\">water on, settled</td><td>38–45</td><td>1.6–4.1 ms</td><td>1.7–2.1 ms</td></tr>"
        "<tr><td class=\"l\">water on, digging down (1 block awake)</td><td>46–47</td><td>2.1–2.6 ms</td><td>1.7 ms</td></tr>"
        "</tbody></table><ul>"
        "<li><b>Digging with the water on now costs what it costs with the water off;</b> it was 5.0 to 6.2 ms an update before only the awake blocks' box was stepped.</li>"
        "<li><b>The load, round 1</b> (first frame 9.5 → 8.1 s, medians of six cold loads): tutorial lessons parsed on first use; the theme from a generated file, not from evaluating its slide; <code>DefStatics.tfree_of_item</code> walks each type once.</li>"
        "<li><b>Round 2</b> (6.2 → 5.0 s, every fixed load faster than every base load): the first worker request posted after the first frame; one post where there were two; the editor drawn once, not twice; the worker keeps a request's shared values.</li>"
        "<li><b>What is left is whole-program work:</b> parsing, building the term (MakeTerm) and the first statics over 165 KB. No single cost dominates, and two plausible fixes changed nothing. Doing each phase per item, as Andrew's per-item series does, is the open remedy. One 856 ms post to the worker remains, 1.4 s after the first frame.</li>"
        "<li><b>#3273</b> (to dev, CI green, no review yet): the load's phases and their times shown under the loading nut, so a slow load says where it is.</li>"
        "</ul>"),
    "meeting": "Is the load the next thing to fix for the games, or is 5 s acceptable for a demo?",
}

jit_stack = {
    "id": "jit-stack", "title": "The hazel-jit PRs: the stack has not moved since 12-10, and the games run an older copy", "asked": "Matthew (his list, item 2)", "ticket": None,
    "status": "#2873 → #2859 → #2857: drafts since 12-11, no commits since 12-10; one note from Cyrus on #2859, not yet acted on",
    "tone": "warn", "as_of": AS_OF,
    "body": (
        "<p><b>The jit's own PRs were made drafts at the 12-11 meeting and have had no commits since 12-10; the work since went to Foreign, the games and Adapton.</b></p><ul>"
        "<li><b>#2873</b> (cells, arrays, objects, actions; to dev): Cyrus's last follow-up, 12-10, found no new bugs after F8's fix.</li>"
        "<li><b>#2859</b> (hazel-jit, on #2873): a note from Cyrus on 12-12, not yet acted on: three float rules the jit's agreement tests should pin. <code>round</code> ties away from zero (the jit already special-cases it; a test would keep it so). Once #2993 lands, <code>==</code> on floats compares bits, so <code>nan == nan</code> is true and <code>0.0 == -0.0</code> is false: the jit's <code>eq</code> starts with <code>a === b</code>, which answers the opposite on both. And <code>float_min</code> / <code>float_max</code>.</li>"
        "<li><b>#2857</b> (hazeljs, on #2859): unchanged.</li>"
        "<li><b>The games run a different copy of the jit.</b> Pinball, Gnome Dig and Gnome World are on the livelits line (#2817's <code>trial/694-view-jit</code>), whose <code>HazelJit.re</code> is about half the stack's size (1,430 lines against 2,848 when counted yesterday). The stack's work since 11-23 (actions, cells, the strict boundary, mixed mode's fixes) is not in the games, and the games' livelit entry points, this morning's fix among them, are not in the stack.</li>"
        "</ul>"),
    "meeting": "Which comes first: the stack to dev (#2873, then #2859 with the float rules pinned), or the livelits line moved onto the stack's jit?",
}

# ---------------------------------------------------------------- 3. open PRs, and Cyrus's reviews

PRS = json.load(open(os.path.join(HERE, "prs.json")))
CY = json.load(open(os.path.join(HERE, "cyrus.json")))
esc = lambda s: html.escape(s, quote=False)

def short(s, n=170):
    s = " ".join(s.replace("🤖", "").split()).strip(" *#:")
    return esc(s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " …")

def human(p):
    """the latest review by a person other than Matthew or Cyrus's account: who, what, when"""
    rv = [r for r in p["reviews"] if r["author"]["login"] not in ("matthewhammer", "cyrus-")]
    if not rv: return ""
    r = sorted(rv, key=lambda r: r["submittedAt"])[-1]
    return f'{r["author"]["login"]}: {r["state"].lower().replace("_", " ")}, {r["submittedAt"][5:10]}'

rows_new, rows_quiet, none_yet = [], [], []
for p in sorted(PRS, key=lambda p: -p["number"]):
    c = CY.get(str(p["number"]))
    kind = "draft" if p["isDraft"] else "open"
    base = "" if p["baseRefName"] == "dev" else f' <span class="small">(on {esc(p["baseRefName"])})</span>'
    title = short(p["title"].split("): ", 1)[-1] if p["title"].startswith("non-") else p["title"], 80)
    if c and c["new"]:
        rows_new.append(f'<tr><td class="l">#{p["number"]}</td><td class="l">{title}{base}</td><td>{kind}</td><td>{c["new"]}</td><td>{c["last"][5:10]}</td>'
                        f'<td class="l">{short(c["bottom"])}</td><td class="l">{human(p)}</td></tr>')
    elif c and c["total"]:
        rows_quiet.append(f'#{p["number"]} (last {c["last"][5:10]})')
    elif c and c["requested"]:
        none_yet.append(f'#{p["number"]}')
N_NEW = sum(c["new"] for c in CY.values()); N_PRS = sum(1 for c in CY.values() if c["new"])
NO_CYRUS = [p for p in PRS if str(p["number"]) not in CY]

prs_reviews = {
    "id": "prs-reviews", "title": f"Has Cyrus added more reviews? Yes: {N_NEW} entries on {N_PRS} PRs since the 12-11 meeting", "asked": "Matthew (his list, item 3)", "ticket": None,
    "status": f"{len(PRS)} open PRs of Matthew's on hazelgrove/hazel; {N_PRS} have new review entries from Cyrus's account since 12-11, the newest this morning",
    "tone": "good", "as_of": AS_OF,
    "body": (
        f"<p><b>Since the 12-11 meeting, Cyrus's account has added {N_NEW} review entries across {N_PRS} of Matthew's open PRs.</b> They are AI reviews run for him (each says so), with follow-ups that push fixes or open fix PRs. Most end with no bugs found and a short list of questions that need a person. The newest are from this morning: #3265 at 6:20 and #2749 at 7:28, after #2729, #2697 and #2698 earlier.</p>"
        "<table class=\"nums\"><thead><tr><th class=\"l\">PR</th><th class=\"l\">what</th><th>state</th><th>entries since 12-11</th><th>latest</th><th class=\"l\">its bottom line, in its words</th><th class=\"l\">a person's review</th></tr></thead><tbody>"
        + "".join(rows_new) + "</tbody></table><ul>"
        f"<li><b>Reviewed before 12-11, nothing new since:</b> {', '.join(rows_quiet)}.</li>"
        "<li><b>#3265, the fix item 4 measures, was reviewed this morning:</b> no bugs or regressions; one small test gap to fill before merge (no test reaches the branch where the later context is the shorter one).</li>"
        f"<li><b>Review requested of Cyrus, none yet:</b> {', '.join(none_yet) or 'none'}.</li>"
        "<li><b>A person asked for changes:</b> 7h3kk1d on #2583 (deep links), 12-14: the link's position is wrong when part of a token is selected, and the link should be read once at startup; also on #2608, 10-21. Negabinary on #2606, 11-19.</li>"
        f"<li><b>Nothing from Cyrus's account</b> on the other {len(NO_CYRUS)}, the drafts off dev among them: the games (#3010, #3202), the adapton-ml experiment (#3248), and #3273, new on 12-14.</li>"
        "</ul>"),
    "meeting": "Which of these can merge as they stand, and which questions in the reviews are Cyrus's to answer? #3265 needs one test and a person's approval. #2673, #2606 and #2610 each wait on a decision, by their last review.",
}

# ---------------------------------------------------------------- 4. bonus: type checking three ways

statics_three = {
    "id": "statics-three", "title": "Bonus: type checking after an edit, three ways: dev with the fix, the modular editors, and adapton-ml", "asked": "Matthew (bonus item)", "ticket": 1068,
    "status": "measured on synthetic chains of definitions, one run; both incremental checkers keep the same outputs; the fix to dev was reviewed this morning",
    "tone": "accent", "as_of": "2026-12-16 08:45 MST (runs named in the reports)",
    "body": (
        f"<p><b>Dev re-checks the whole program after every edit. The modular editors' item cache and adapton-ml both re-check only the definitions an edit reaches, and they differ in the bookkeeping around that</b> ({RL(98)}, {RL(100)}).</p>"
        "<table class=\"nums\"><thead><tr><th class=\"l\">one edit's statics</th><th>5,000 small definitions</th><th>2,000 large definitions</th></tr></thead><tbody>"
        "<tr><td class=\"l\">dev with the fix (#3265): the whole program again</td><td>383 ms</td><td>2,356 ms</td></tr>"
        "<tr><td class=\"l\">modular editors' item cache (DefStatics, #2469 / #2939)</td><td>166 ms</td><td>122 ms</td></tr>"
        "<tr><td class=\"l\">… of which its walk of the chain</td><td>43 ms</td><td>53 ms</td></tr>"
        "<tr><td class=\"l\">… of which its summing pass</td><td>125 ms</td><td>69 ms</td></tr>"
        "<tr><td class=\"l\">adapton-ml around the same item analysis, the same outputs kept for every item</td><td>64 ms</td><td>38 ms</td></tr>"
        "<tr><td class=\"l\">adapton-ml, top-level outputs only (errors, warnings, names)</td><td>1.1 ms</td><td>2.2 ms</td></tr>"
        "<tr><td class=\"l\">definitions re-analyzed, either incremental checker</td><td>at most 2</td><td>at most 2</td></tr>"
        "</tbody></table><ul>"
        "<li><b>The fix</b> (#3265; reviewed this morning, no bugs, one test to add): one list length counted at every <code>let</code> made dev's statics quadratic in top-level definitions; with it they are about linear. Real programs do not change.</li>"
        "<li><b>The same reuse in both:</b> one top-level definition's analysis, keyed by its tile id, with dependents found by name. Adapton's thunks run the modular editors' own item analysis here, so only the bookkeeping differs.</li>"
        "<li><b>What Adapton saves is the walk:</b> DefStatics tests every item's head on every edit, 25 to 54% of its edit. Adapton's graph re-runs only what read a changed name, about 1 ms.</li>"
        "<li><b>The summing is the same work in both,</b> because every item above an edit holds the elaboration of what is below it. Made to keep those outputs, Adapton is 1.3 to 2.6 times faster on small definitions and 1.8 to 4.6 on large ones, not the 100 times the first version of the report showed.</li>"
        "<li><b>Checked:</b> every item's sum on the Adapton side agrees with DefStatics' analysis from scratch after 60 of 60 edits.</li>"
        "<li><b>The price is the first run:</b> 1.0 to 6.2 times dev's whole analysis for DefStatics, 1.3 to 11 for Adapton.</li>"
        "<li><b>Caveats:</b> one run on GitHub's machines; synthetic chains of plain lets, no modules; the largest sizes run at node's heap limit. Andrew has not seen this yet.</li>"
        "</ul>"),
    "meeting": "Which outputs does the editor read after every edit: every item's patched info and the grafted elaboration, or the program's errors and the item under the caret? That decides whether the floor is 64 ms or 1 ms. And: shall I show this to Andrew?",
}

mm_queue = {
    "id": "mm-queue", "title": "Mergemageddon: 73 findings waited on Matthew this morning; 55 are decided, 18 remain on 9 PRs", "asked": "Matthew (added 12-16, from his dashboard)", "ticket": None,
    "status": "55 decisions recorded by 9:15; of the 18 left, 13 are design choices for Matthew or Cyrus and 5 wait on those",
    "tone": "warn", "as_of": "2026-12-16 09:12 MST (mm my-prs on the mm-hazel dashboard)",
    "body": (
        "<p><b>The reviews in item 3.1 leave their open findings with the PR's author to decide, and Matthew's queue held 73 of them on 20 of his 46 open PRs this morning.</b> Each was read against its PR's code and given a drafted decision. Matthew approved 55 of the drafts in two batches and they are recorded: 35 won't fix, 7 file an issue, 2 invalid, 11 fix here. 18 remain. Under the process an author decides each finding on their own PR (fix here, won't fix, file an issue, or invalid); a shepherd recommends and a maintainer can override.</p>"
        "<table class=\"nums\"><thead><tr><th class=\"l\">what waits on Matthew</th><th>count</th><th class=\"l\">where</th></tr></thead><tbody>"
        "<tr><td class=\"l\">findings still to decide</td><td>18</td><td class=\"l\">#2676, #2729 (4 each); #2859 (3); #2810 (2); #2610, #2614, #2698, #2808, #3273 (1 each)</td></tr>"
        "<tr><td class=\"l\">decided \"fix here\" this morning</td><td>11</td><td class=\"l\">pushed already: #2815 (two menu fixes), #2673 (the hash no longer recurses per list cell), #2610 (a test, and its description), #2828 (one comment). Still to write: #2606 (two), #2671, #2808 and #2809 (a test each)</td></tr>"
        "<tr><td class=\"l\">findings sent to him to fix</td><td>5</td><td class=\"l\">#2681, one of them a bug</td></tr>"
        "<tr><td class=\"l\">questions addressed to him</td><td>3</td><td class=\"l\">#2583, #2698, #2809</td></tr>"
        "<tr><td class=\"l\">PRs with merge conflicts</td><td>10</td><td class=\"l\">#2616, #2650, #2689, #2690, #2691, #2711, #2717, #2819, #2873, #3202</td></tr>"
        "<tr><td class=\"l\">PRs with CI failing</td><td>4</td><td class=\"l\">#2597, #2616, #2650, #3202</td></tr>"
        "<tr><td class=\"l\">reviews requested of him</td><td>2 of a cap of 5</td><td class=\"l\">#2872 (John's probes in mixed mode's compiled calls), #2766 (Cyrus's projector wrappers, a draft)</td></tr>"
        "</tbody></table><ul>"
        "<li><b>One review claim was false</b> and is recorded as invalid: 2807/F1 says a variable lookup copies the whole bound value; it makes one new node and shares the rest.</li>"
        "<li><b>13 are design choices:</b> #2729 (whether a module's sum types open implicitly after it, and whether it lands before Modules II, #2493), four findings; #2676 and #2698 (the inspector's full-type panel against the context inspector); #2859 (delete the uncalled livelit entry points, gate the timing output, the comment style), three; #2808 (<code>Evaluator.passes</code> as a public ref); #2810, two; #3273 (the load-phase toast always on, or gated).</li>"
        "<li><b>The two load-path PRs are one decision, still open:</b> 2614/F2 and 2610/F3. The draft says #2614 lands first and #2610 resolves the conflict. Three of #2676's findings wait on its design choice, because their suggested commits are one chain.</li>"
        "<li><b>Found along the way:</b> hazel-jit's own branch (#2859) still checks 32-bit SInt, while #2828 makes it 64 everywhere; and the three float rules Cyrus named on 12-12 are not pinned by any test there.</li>"
        "</ul>"),
    "meeting": "The 13 design choices, #2729 first: does implicit opening land now? Then: which load-path PR lands first, #2610 or #2614?",
}

DECIDED = []

A = {
    "report": 101,
    "meeting": "2026-12-16",
    "meeting_time": "about 10:00 MST (Wednesday)",
    "started": "2026-12-16",
    "updated": UPDATED,
    "page_title": "Agenda for December 16",
    "title": "Agenda: Matthew and Cyrus, Wednesday 2026-12-16",
    "sub": (f"The topics Matthew brings to his 1-1 with Cyrus on Wednesday 2026-12-16, covering the five days since the last agenda ({RL(89)}, Friday 12-11): the Foreign node, as an idea and in Pinball, Gnome Dig and Gnome World; hazel-jit in the same three; the open PRs and Cyrus's reviews of them; "
            "and, as a bonus, type checking after an edit three ways. Each item has data and, where there is one, a live demo; figures are borrowed from this week's reports. Rewritten at 8:55 on the morning of the meeting."),
    "short": [
        "<b>Foreign:</b> the idea now has a slide that shows why it is needed, a tape that grows by 12,800 cells a click while the text stays one line. That slide exposed two faults, both fixed this morning. Pinball and Gnome Dig run at 55–59 fps; Gnome World is new, a whole game as one foreign livelit.",
        "<b>hazel-jit:</b> compiled view and update are what make the three games playable. Gnome World's first frame is at 5.0 s, from 9.5 s. The Full tests job on the game branches takes 281 minutes where the base takes 67, and two tests fail there. The jit's own PR stack has not moved since 12-10, and the games run an older copy.",
        f"<b>PRs:</b> {len(PRS)} open; yes, Cyrus's account added {N_NEW} review entries on {N_PRS} of them since 12-11, two more this morning. Most end with no bugs. They left 73 findings for Matthew to decide in Mergemageddon; 55 are decided, and 18 remain, 13 of them design choices.",
        "<b>Bonus:</b> after one edit, dev re-checks everything (383 ms at 5,000 small definitions), the modular editors' cache takes 166 ms, adapton-ml 64 ms with the same outputs, or 1 ms keeping only the top-level ones.",
    ],
    "sections": [
        {"id": "foreign", "title": "1. The Foreign node", "intro": "The idea and its new slide, then each of the three games that keeps its model foreign.",
         "items": [foreign_idea, foreign_pinball, foreign_dig, foreign_world],
         "next": ["Decide whether <code>foreign</code> becomes a builtin with minted keys.", "Merge this morning's two fixes up to Gnome World's branch (#3202).", "Re-check Pinball's history table in Firefox on the fixed build."]},
        {"id": "jit", "title": "2. hazel-jit in the same projects", "intro": "What the jit does for the three games, what it costs, and where its own PRs stand.",
         "items": [jit_games, jit_world, jit_stack],
         "next": ["Read the timed test run when it ends, and get the Full tests job green on #3010 and #3202.", "Pin the float rules Cyrus named, in #2859's agreement tests.", "Choose: the stack to dev first, or the livelits line onto the stack's jit."]},
        {"id": "prs", "title": "3. Open PRs, Cyrus's reviews, and what they leave for Matthew", "intro": "Every open PR of Matthew's with a review entry from Cyrus's account since the last meeting, then what those reviews leave waiting on him in Mergemageddon.",
         "items": [prs_reviews, mm_queue], "next": ["Decide the 18 findings left in Mergemageddon, the 13 design choices among them.", "Write the fixes promised this morning: #2606, #2671, and a test each on #2808 and #2809.", "Add the one test #3265's review asks for.", "Resolve the conflicts on the PRs that are not backburner (#2873, #3202)."]},
        {"id": "statics", "title": "4. Bonus: type checking after an edit, three ways", "intro": "Dev with the fix, the modular editors' item cache, and adapton-ml.",
         "items": [statics_three], "next": ["Show report 100 to Andrew before drawing conclusions about his design."]},
    ],
    "if_time": [
        f"<b>The Adapton standard reached version 4 yesterday</b> ({RL(96)}, {RL(97)}): the merge sort on a level tree built from the input list. Three core implementations (OCaml, Rust, Lean) decide a version; Fumola and the newer ports follow.",
        "<b>adapton-ml 0.2.0</b> is ready to tag; opam has 0.1.0. Hazel's experiment (#3248) vendors its main.",
    ],
    "method": [
        "Started 2026-12-16 from Matthew's list, in his order, with his bonus item last, and rewritten at 8:55 MST after the morning's work on the Foreign slide. Public from its first draft, as agendas are. <b>Sentence highlights:</b> click any sentence to mark it pre discussion; again, post discussion; again, not highlighted.",
        "Every number names its source: git and gh on hazelgrove/hazel (2026-12-16 08:45 MST), the deployed builds, the PRs' own descriptions, or a report in this series. The Foreign slide's checks were made in the app's built-in Chromium browser on the deployed build of the commit now on #3010's branch; the 50 ms checkpoint is from the counters Matthew read in his Firefox. The review counts are entries (comments, reviews, line comments) by the account <code>cyrus-</code> on Matthew's open PRs at or after 2026-12-11 10:00 MST; each bottom line is quoted from the latest one. Borrowed figures link back to their report and number.",
        "<b>Each item has a <i>copy item</i> chip:</b> it copies the item's number, its id, its title and its link.",
    ],
    "decided": DECIDED,
}
out = os.path.join(HERE, "agenda.json")
json.dump(A, open(out, "w"), ensure_ascii=False, indent=1)
print("wrote", out, "|", N_NEW, "entries on", N_PRS, "PRs;", len(rows_new), "rows;", len(NO_CYRUS), "PRs with nothing from Cyrus")
