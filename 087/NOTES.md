# ^report(87) notes (^ticket(1003)): what the report must say, from Matthew, 2026-12-08

- **The questions:**
  - Is change propagation ever faster than sorting from scratch in Fumola itself?
  - For small edits, is fine-grained or coarse-grained faster?
- **Baselines:** a plain merge sort written in Fumola (no graph), and Rust's native arraySort. Matthew: "keep that datapoint going forward".
- **A continuum:** K runs from fine-grained (K = 0, one element a chunk) to a single chunk. Matthew: "at one extreme, chunking degenerates into a native sort"; "we want to find some patterns in that continuum".
- **The framing:** chunking is compilation in a limited way. It replaces sorting in Fumola with sorting in Rust, but only at the level of one chunk. For Hazel, interpreting against compiling to JS (hazel-jit) was 2 to 3 orders of magnitude.
- **The next step (future work):** compile Fumola to Wasm, as hazel-jit compiles Hazel to JavaScript (^report(54), the living hazel-jit report; ^report(74) for cells and actions). That would close the gap between the interpreter and the per-chunk native work. Matthew: "let's reference our JIT work in this report as a next step for Fumola".

## Technical context from Matthew, 2026-12-08 (only the technical thoughts, ideas and plans; nothing personal)

- **The audience:** the report should serve an outside researcher who comes to Fumola and Adapton with these same questions. So it needs a self-contained introduction, and the numbers come with their context.
- **Related work to cite:** Chen, Acar and Tangwongsan, "Functional programming for dynamic and large data with self-adjusting computation", ICFP 2014 (https://dl.acm.org/doi/pdf/10.1145/2692915.2628150).
- **Prior work:** a version of this was done, unpublished, with Adapton DCGs entirely in Rust, as a library, as opposed to the interpreted language Fumola.
- **The framing, in his words:** hazel-jit makes JS "that's almost what someone would write by hand, but with a few extra checks, because of Hazel's semantics", and cuts the interpreter's cost by 2 or 3 orders of magnitude. "The analogue of doing this for Fumola would be to try compiling it into Wasm (if not native machine code) ... That way, the sort logic around the DCG would have a real chance to be as fast as the intra-chunk sorting."

## Next step, estimated: an MVP compiling Fumola to Wasm (2026-12-08)

- **The goal:** run this report's sort benchmark compiled rather than interpreted, and see how much of the gap to the per-chunk Rust sort closes.
- **The subset:** functions and recursion, closures, numbers, booleans, tuples, arrays, variants and pattern matching. That is enough for the plain merge sort and the chunk-stream merges.
- **The graph stays in Rust:** thunks, force, names, spaces and cells become calls from the Wasm into Fumola's existing Rust runtime. The win comes from running the pure code between those calls natively, as hazel-jit does for Hazel.
- **Numbers:** a fast path in 64-bit integers, falling back to the runtime's big integers on overflow.
- **Checked against the interpreter:** every compiled run's answer compared with the interpreted one, as hazel-jit's agreement checks do.
- **The estimate:** 30 to 40 hours by raw instinct, which past estimates suggest is about 5x high, so plan on about 10 to 15 hours of working time, and time it. The Rust builds run on GitHub, because the laptop crashes under heavy builds; that slows each iteration.
- **A cheaper first step, if wanted:** compile Fumola to Rust closures inside the existing crate (a closure-compiling interpreter). No Wasm toolchain, and it likely recovers part of the gap. A few hours.
- **How:** translate Fumola's `Exp` cases into Wasm, case by case, as hazel-jit's `go` does for Hazel's. `Exp` has 60 cases (fumola_syntax ast.rs).
  - The sort benchmark needs about 30 of them: Var, Literal, Un, Bin, Rel, Tuple, Proj, Opt, Variant, Dot, Array, Index, Function, Call, Block, Do, Not, And, Or, If, Switch, Return, Annot, Paren, Prim, Force, Thunk, Bang, DoAdaptonPutForceThunk, DebugShow.
  - The others (actors and Candid, async and await, loops and labels, try and throw, quoted ASTs) can wait.
  - The DCG cases (Force, Thunk, Bang, DoAdaptonPutForceThunk, the spaces) become calls into the Rust runtime.

## Prior results: Adapton in Rust, with chunked sequences (IODyn, 2017)

Source: https://github.com/cuplv/adapton-talk (results for the PLEMM 2017 talk; the code is cuplv/adapton.rust, cuplv/iodyn.rust and cuplv/adapton-lab.rust).

- **What was run:** a tree over a sequence of machine words, with chunks at the leaves. Each chunk runs plain Rust (`iter().max()`, `retain()`, `iter().map(format!)`), and the results combine up the tree. The edit is one random insertion. It ran on a 2015 MacBook Pro. There was no merge sort (Matthew: "These results have chunked results, but not for mergeSort").
- **At 1,000,000 elements, against native Rust:**

  | Benchmark | First run against native | One update | Against re-running native |
  |---|---|---|---|
  | Fold (max) | 2.07× (6.46 ms against 3.12) | 0.05 ms | 62× faster |
  | Filter | 2.24× | 0.11 ms | 49× faster |
  | Map to strings | 1.12× | 0.20 ms | 378× faster |
  | Reverse, over a level tree | 3.23× | 0.10 ms | 28× faster |

  It pays for itself after 1 to 3 changes. At 10,000,000 elements the fold's update is 0.09 ms, 341× faster than native.
- **What it shows for this report:** compiled, with chunks, Adapton beats native by orders of magnitude. In Fumola's interpreter, at 10,000 elements, the first run is about 500× native and the best repair is about 20× native (160 ms against 8 ms). The algorithmic idea is the same, so the gap is the interpreter. This is the case for compiling Fumola to Wasm, and the result to aim for.
