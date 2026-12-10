# ^report(88) outline (^ticket(1008)) -- technical notes only

The pitch (Matthew, 2026-12-10): a live editing environment with live results meets a combinatoric algorithm.
How do you cache and reuse the earlier work, like a spreadsheet but generalized? The example in depth is
demand-driven stable sorting (report 87's merge sort: ties take the left, so it is stable). Two goals for every
technique: minimal overhead (first run with the DCG over the plain run; time and space) and a minimal crossover
(the edits after which the DCG has paid).

Basis: report 87's data (one job; larger inputs; the monolith; the space ladder; the edit bench) and the
report-88 sweep (Adapton/fumola workflow report88-sweep.yml: five comparators x sizes 2k-100k x K, Rust sort_by).

1. The pitch, the two goals, the findings (short; Outline follows)
2. The contrast ladder: Rust native, Rust as Wasm, plain Fumola, the DCG; time and space (87 Table 21)
3. Technique: chunking, a level K per size; best K for least overhead vs soonest crossover (87 sec 4)
4. Technique: compiling, then linking bodies as they run (87 sec 3.7-3.9), editing the caller
5. Technique: the output as a level tree, demanded only as read (87 sec 4.6)
6. Technique: value layouts, for time and space (87 sec 3.5, Table 21)
7. The comparator axis (the new sweep): as the merge function gets dearer, overhead shrinks and the crossover comes sooner
8. Best parameters per size and comparator: one table
9. Hazel: where Hazel's live results would use a DCG (evaluation after an edit, probes, livelits, the Gnome World)
10. Hazel: hazel-jit and linking bodies as they run (a JS function per body; the browser has the linker)
11. Hazel: names and space (stable names for list cells, the values hazel-jit already shares with JS)
