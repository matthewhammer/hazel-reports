# hazel-jit history: research for the JIT history report (gathered 2026-11-30 by a read-only helper; verify before quoting)

Matthew's ask (2026-11-30): "a report on the history of our JIT work. Tell a narrative of how it started, how it progressed;
list the challenges that we encountered and foreshadow them in the narrative; list them in the table of contents, at the start
of this report. For each one we overcome, let's tell a story about it, and give illustrations with data for performance, or
graphics for the game, or whatever is relevant." R = ~/hazel-perf-report/, M = memory dir, T = ticket in ~/localhost-index/data.json.

## Timeline
- 09-25 "Performance is always highest priority" (livelit slides 9-36 s statics per keystroke).
- 10-10 ^report(1) "Why a slider isn't instant yet" (vs plain-JS Dress Up < 1 ms). 10-12 Witch slide 173.1 s cold, skin press 6.5 s (T3, T5, ^report(4)).
- 10-15 ^report(15): Dress Up ~1.4 ms JS/change; Full Body ~1 s/change. 10-22 ^report(29) Fumola: Hazel half the steps, 15x each; ^report(25) call cost.
- 10-26/11-03 ^report(34) hazeljs call boundary "costs too much"; ^report(40), T681 direct JS conversion.
- 11-05 meeting w/ Cyrus, T694: Matthew "Can we have some Reason code (hazel-jit let's call this component ...) compile some hazel ast into a mostly-equivalent JS code and call that instead?" Scope: livelit views behind a flag.
- 11-06 11:48 first compiled code 8c5cd80a29 (trial/694-view-jit), tests vs interpreter. ^report(45): Polygons render 14.1 ms interp vs 0.38 compiled.
- 11-07 views drawn from JS (T714 889271cfbb), model diff back (T715); Firefox 6 slides (T717): click 77 vs 124 ms (Polygons), 304 vs 354 (Witch). ^report(46): Petri rule 1.59 us jit, 0.46 Melange, 0.55 ReScript, 0.90 by hand, 358 interpreted. Witch small edit 5-9 s compiled or not; 70% the worker's 5.4 MB answer; cuts -> 1.3-1.7 s.
- 11-08 Matthew: "I'd really like Hazel to have a floor of 60FPS for small edits (sliders changing), just like in JS"; "each obstacle is worth studying, and overcoming." ^report(47): "the run itself has to be compiled"; ^report(48): 196 costs, Witch ~80x the floor. "Compiled run first" (T722): 0926a80c74 Witch run 4.8-6.3 ms vs 441-605 ms (76-127x); ab4a41e587 models as params, step 2.3-2.5 ms vs 684. ^report(49) picture 286-386 ms vs 1.35-1.74 s; ^report(50) 8 builds, drag 48.4 fps.
- 11-09 build 12 d9d63c13af: step 19-24 ms, ~58 fps (^report(51)); PRs #2817, #2819. 11-10 ^report(52): 10 changes ranked; build 45 fc1103900d 58.3 fps.
- 11-13 Cyrus meeting (T756-T763, ticketed 11-15): interpreter consistency in CI, bignum Ints, overflow stuck, no holes compiled, a step limit ("We need a way to limit compiled hazel functions that diverge").
- 11-15 first sweep 4b17e3b0ba run 43754503317: 316 checks/237 compiled/207 agreed/0 differ. Exact Ints (number, BigInt past safe) T757. Step budget T763: 11-26% microbench, 2-3 ms/Witch event.
- 11-16 ^report(54) "Same Answers as the Interpreter"; Matthew: "yes, fix them. I like the mixed mode idea a lot ... revise and extend 54 until further notice." Old Android phone (T765) "painfully slow ... Would Jit help?" -> I Ching AOT (hazeljs-examples 0.0.11), oracles compiled by default (0.0.13): ready 0.8 s vs 3.7 s.
- 11-17 mixed mode first step (trial/766-mixed, 40f097c83c): fib(16) 71.5 -> 0.2 ms; Petri 100 events 462.7 -> 20.6 ms. ^report(55) brief for John.
- 11-18 ^report(56), ^report(57). Astrology compiled: chart ~1 ms vs 1.4 s. 11-19 SInt 64 bits ("Yes, 64 bits"), #2828, trial/758-sint64-jit.
- 11-20 five games AOT (T794, 0.0.34) ~1,000x faster; Checkers 4 ahead 5 ms vs 11 s. ^report(60): compiled ~3,300x interpreter; plain JS ~13x faster again. Pinball 0.0.36.
- 11-21 ^report(61), ^report(62): Checkers 6 ahead. 11-22 Downhill, Bricks, Snake, Star wave (0.0.49-0.0.52), Gnome dig.
- 11-23 Matthew: "The JIT should live in as few active PRs as possible. Ideally at most two." #2857 (hazeljs) and #2859 (hazel-jit, rebuilt on dev 452666c1b9). hazeljs 0.0.10 Hazel.jit/compile. ^report(63): jit 317x interp, AOT 2,392x. Hybrid lists 8% slower, not merged. Gnome world 0.0.76 "planned in Hazel and stepped by hazel-jit".
- 11-24 converters by declared type: jit time 0.91 of compiled.js, 0.76 w/ links; records as plain objects (9ec865976d) 0.48. ^report(64): Hazel 2 of Gnome world's 12 parts.
- 11-25 Matthew: "livelits are no longer the critical path alone ... focus on the npm package, and also hazel jit." Cyrus endorses game ports. Merged tail calls as loops, tuple parts as args, constructors once, members by name, === literals (T853-T856). T857: exact Ints ~12% of a call, step count ~21%. ^report(65): 14 games jit 3.8x plain JS (11.9x on 11-19), 4,148x interpreter; Gnome speed run 25.5 s jit, 24.7 s plain, ~228 s interpreted. hazeljs 0.0.14 first npm with jit. Fly.hz (0.0.107) first Gnome logic ported.
- 11-26 holes merged (T769 25c106f545, b1b4e19286): 2,000-list w/ hole ~17x faster than interpreted. Witch w/ hole (T885): before nothing in 240 s; after 26-62 ms. Integer division fix (T891): World.step ~42% faster. Hazel.jitProgramSaved (T890).
- 11-27 meeting (^report(66)); Matthew "why does it take 5 seconds to build the gnome rules --- I thought that the jit was really fast?" (T894). AOT rules 0.0.147: 188 ms. ^report(67); ^report(68): frames not Hazel's fault, 30->60 fps; ^report(69): Water.hz 13x JS. Random programs checked both ways (T903).
- 11-28 JSNum proposed then reversed: "Float, use Float in" (T910). Lists as segments merged ("Merge it now", T909, 36ba048732). ^report(70): Hazel 14% of Gnome world's code. ^report(71): creatures in Floats, insect step 4.7 -> 0.37 us. Fuel trial T911 not merged. Drawing port asked (T908).
- 11-29 14 games in Floats (T912, hazeljs 0.0.15): 0.97 of Int time. ^report(72): games 4.0x plain JS; interpreter 3,670x jit. Plan.order reshaped 33 -> 14 ms. ^report(73): Water.hz 19.7x; Matthew "A type for mutable cell?" Cells/actions on trial/915-cells (^report(74)). John: probes in mixed mode (hazel-jit-probes 49ca30867c).
- 11-30 Matthew: "Coming as close as possible to matching the all JS version is the challenge for JIT." All-JS baseline (trial/916-js-baseline). Water as action 3.05x -> 1.87x (1b6ff6fef0). ^report(75) drawing: sky and ground. Gnome world 0.0.164/0.0.165 (new screen, tour).

## Challenges (each: first seen; overcome/status; data)
C1 The page, not the evaluator (Witch slider). 11-07/08: edit 5-9 s, 70% worker's 5.4 MB answer, view drawn 4x/edit. Overcome: run compiled in page, edit after paint: 4.2-6.5 s -> 20-30 ms; 55-58 fps (^report(46), 49-52). DATA: R/052/data/numbers.json pre_builds_step_ms builds1-3 [4170,6520],[1850,2380],[1330,1710]; builds[n].measured pics/fps/view (4-45); ingredients. IMG: R/050/img/drag-on.png drag-off.png drag-c-on.png drag-c-off.png witch-picture.svg witch-variants.png; R/051/img/drag-b12-on.png drag-b12-off.png.
C2 Same answers as the interpreter. 11-13 Cyrus. Overcome: CI sweep + mixed mode + random programs: 316/237/207 (11-15); 313/260/233 build 49; 289/234/211 (11-27) 0 differ; 2,000 random: 61 compiled, 60 agreed. Open: cast out of unknown erased (T898), polymorphism (T897). DATA: R/054/data/numbers.json sweep, sweep.first_sweep, sweep.not_compiled; R/065/data/sweep.json; R/056/data/not-compiled.tsv; numbers.json witch_builds.builds (view 5.8 -> 7.3 ms w/ budget).
C3 Numbers (exact Ints, SInt overflow, division, Floats). 11-15: `use SInt in 2147483647 + 1` -2147483648 browser interp vs 2147483648 native & jit. Overcome: number/BigInt hybrid, SInt 64, idiv Math.trunc(a/b)+0. Cost: Ints ~60% of Folk.bug compiled -> "Float, use Float in": games 0.97; insect 4.7 -> 0.37 us. Trap: interpreter float_mod inexact, jit exact. DATA: 054 numbers.json sint_today; 065 tables.json left-timed (Ints plain geomean 0.85); 071 tables rest (5.88 -> 2.32 us), floats; 072 tables numbers (geomean 0.97).
C4 Divergence and fuel. 11-13. Budget 50 ms / 50M calls (T763); costs 11-33% microbench, ~21% games (065 left-timed "no steps" 0.78), 18-30% Plan.order (32.8 -> 26.8 ms). Open: trial/911-jit-costs 0.906 on 14 games (R/071/data/bench911.json), not merged.
C5 Holes and mixed mode. 11-13 rule "no code with holes compiled". Mixed 11-17; "JIT code with holes" 11-25; casts from Ascriptions after 3 CI rounds; merged 11-26. 2,000-list w/ hole 17x; Witch w/ hole nothing in 240 s -> 26-62 ms, 5.7 ms/frame. DATA: R/055/data/tables.json, brief.json; T885.
C6 The boundary (values crossing). ^report(34), ^report(45) two trips; ^report(60): crossing 40 of 46 us of an expert Minesweeper cell; ^report(63) "most time converting". Overcome: jit/compiled.js 7.50 -> 0.91 -> 0.76 -> 0.48 -> 0.35 -> 0.34 (R/065/data/crossing-timeline.json rows[].ratio). Trap 11-26 memo hid costs: fresh inputs 7-9x JS. Left: crossing 5-70% of a Gnome call (071 tables cost).
C7 Shape of compiled code. 11-07 vs ReScript/Melange: one array arg, records as labeled arrays, $R.eq everywhere. Overcome 11-24/25 matching layouts: 14 games 3.1x faster than 11-19. DATA: R/065/data/tables.json compare, speed, today-petri, fourway.
C8 Lists as cells. Hybrid 11-23 8% slower, not merged. Segments merged 11-28: water 2.38 -> 1.60 ms, way 4.3 -> 2.6 ms; 14 games 1.08x slower (dig 1.49x). DATA: R/071/data/segments.json; 071 tables trial, games, hybrid; R/054/data/lists-bench.json.
C9 Building the program (statics, stack). Gnome world 15 s first browser build, 4.8-7 s cold Node; statics 69.6%, jit 0.5%. AOT 0.0.147 4-16 s -> 0.2 s; jitProgramSaved. Statics PRs warm 3.2 -> 0.33 s (trial, not merged). Stack: World.hz at browser limit; Ground.hz overflowed (11-30). DATA: R/067/data/world.json build.libs[].first/warm, profile; R/064/data/stack-margin.txt.
C10 Was it Hazel? (speed run frames). 11-27 Zoom demo; compiled rules 1.3-1.8% of busy thread; fixed 12 ms steps + paint; 30 -> 60 fps 0.0.149. DATA: R/068/data/frames-46093539386.json, frames-46095645407.json, sizes.json.
C11 No arrays or mutation (water). Water.hz 13x (^report(69)), 30.8x (^report(72)), 19.7x (^report(73), split 28/50/22); cells+actions 3.05 -> 1.87x, 1.45-1.51x all checks out; trial only. DATA: R/073/data/water-profile.json ladder (js 0.235, plain 1.455, shaped 3.67, hazel 4.635 ms); R/074/data/js-baseline.json summary (S0 0.2817 ms/step; S2 12.21x; S3 12.53x; S4 3.37x; S4s 2.37x; tp.water).
C12 One home, and dev. 11-23 spread over #2817, trial/794-games-aot, trial/758, package copy -> #2859 + #2857; moving to dev found repeated labels, dev's 32-bit SInt wrap, module patterns losing annotations. Both PRs drafts.
C13 Drawing. Sky & ground every pixel; command buffer 1.06-1.09x; frames 1.01-1.05x; ground's Hazel part 5.7-7.6x, 40% float_mod via builtins table. DATA: R/075/data/runs.json, sky-frames.json, ground-frames.json, profile-split.json. IMG: R/075/img/frame-land.webp sky-storm.webp ground-under.webp gframe-deep.webp.
Other pictures: R/065/img/gnome-world.jpg, R/066/img/jellyfish-three.png, ~/hazeljs-examples/world/manual/pictures/scene-meadow.webp scene-river.webp scene-crown.webp. Code share: R/064/data/sizes-now.json, R/070/data/sizes-0.0.152.json, sizes-0.0.156.json (8% -> 10% -> 14%).

## Headline numbers
Witch step->picture: 4.17-6.52 s (b1) -> 1.33-1.71 (b3) -> 176-290 ms (b8) -> 19-24 ms (b12) -> ~20 ms 58.3 fps (b45) (052 numbers.json).
Interpreted vs compiled: Polygons 14.1 vs 0.38 ms; Witch run 441-605 vs 4.8-6.3 ms; 5 games ~3,300x (^60); 14 games 4,148x (^65), 3,670x (^72 tables examples geomean).
Jit vs plain JS: 13x (5 games 11-20) -> 11.9x (14 games, 11-19 build) -> 3.8x (11-25) -> 4.0x (11-29 Floats).
Gnome: World.step 2.58 us jit, 0.51 plain, 4,562 interpreted (11-25, 065 speedrun); speed run from one save 12.2x / 3.37x / 2.37x (11-30).

## Superseded / contradictory (do not repeat)
1 ^report(65) blurb (4,211x, 4.4x, 10.0x, first five games) superseded by its 14-game table (4,148x, 3.8x, 11.9x); never chain ratios across game sets/builds (^60 3,300x/13x; ^63 2,392x/16x).
2 "speed run 6% longer in Hazel" (^67, frame-paced wall clock, water JS) vs 12.2x (^74, step time, water Hazel).
3 water denominators changed ("the page" -> all-JS app, 11-30); 0.0.151 waking made JS ~5x cheaper; first action 3.8-6.0x "the page" superseded.
4 ^report(45) Node Witch numbers measured a program the page never holds (per ^49).
5 speedup range ^50 29-1,140x vs ^51 13-1,140x; drag fps noisy — quote view ms/frame.
6 SInt 32 (11-16) -> 64 (11-19); ^54 overflow section may still say 32 (T781).
7 holes rule lifted 11-25; merge 11-26.
8 JSNum reversed 11-28; undeclared result types 5-7x claim reversed 11-26.
9 (fixed 11-30) ^75 blurb order.
10 Open: T911 not merged; T757 dashboard open vs ^54 done on branch; T916 not in data.json; hazeljs 0.0.10-0.0.13 not on npm; segments merged despite 1.08x on 14 games.

## State (2026-11-30, after ^report(76) was published)
Next: write ^report(77), the JIT history (narrative; challenges C1-C13 in the outline at the start, foreshadowed in the story; a
story + figure per overcome challenge from the DATA paths above; pictures from R/050, R/051, R/075, R/065 img). Reports' build:
copy 076/build.sh's pattern (add_syntax before add_highlights). Publish under the lock with a new card (076's card code), quote
the blurb in chat. Then log both reports on the dashboard.
