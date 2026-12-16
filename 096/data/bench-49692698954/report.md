# Benchmarks: adapton-rs and adapton-ml, performance mode

Machine: AMD EPYC 7763 64-Core Processor, 4 CPUs (Linux-7.0.0-1020-azure-x86_64-with-glibc2.43). 15 rounds, Rust and OCaml alternating, one process per configuration. Run 49692698954.

Times in ms, medians: the first run over the rounds; the repair over every edit of every round. Memory: the process's peak resident set (max RSS, /usr/bin/time -f %M), MB, median over the rounds.

## mergesort: 20 removals, each repaired

| N | K | impl | first run (ms) | repair (ms) | first ÷ repair | memory (MB) | outputs agree |
|---|---|---|---|---|---|---|---|
| 1,000 | 3 | rust | 3.25 | 0.144 | 23× | 4.6 | yes |
| 1,000 | 3 | ocaml | 4.42 | 0.113 | 39× | 8.5 | yes |
| 1,000 | 6 | rust | 0.663 | 0.090 | 7× | 3.1 | yes |
| 1,000 | 6 | ocaml | 0.783 | 0.140 | 6× | 7.1 | yes |
| 10,000 | 3 | rust | 31.79 | 0.436 | 73× | 19.6 | yes |
| 10,000 | 3 | ocaml | 56.93 | 0.511 | 111× | 26.7 | yes |
| 10,000 | 6 | rust | 8.21 | 0.172 | 48× | 7.2 | yes |
| 10,000 | 6 | ocaml | 10.86 | 0.221 | 49× | 12.1 | yes |
| 100,000 | 3 | rust | 401.8 | 3.79 | 106× | 198.8 | yes |
| 100,000 | 3 | ocaml | 826.0 | 6.44 | 128× | 253.4 | yes |
| 100,000 | 6 | rust | 91.81 | 0.868 | 106× | 51.5 | yes |
| 100,000 | 6 | ocaml | 145.6 | 1.27 | 115× | 70.5 | yes |

## typecheck: nine edits to one definition, each repaired (K = 0)

From scratch: the whole edited program checked in one pass without Adapton (an association list as the context).

| shape | definitions | impl | first run (ms) | repair (ms) | from scratch (ms) | from scratch ÷ repair | memory (MB) | re-checked agree |
|---|---|---|---|---|---|---|---|---|
| small | 100 | rust | 1.38 | 0.026 | 0.009 | 0.35× | 3.4 | yes |
| small | 100 | ocaml | 1.96 | 0.020 | 0.004 | 0.20× | 5.9 | yes |
| small | 1,000 | rust | 17.73 | 0.024 | 0.056 | 2.33× | 13.3 | yes |
| small | 1,000 | ocaml | 29.06 | 0.026 | 0.038 | 1.46× | 15.9 | yes |
| small | 5,000 | rust | 103.4 | 0.036 | 0.263 | 7.31× | 63.6 | yes |
| small | 5,000 | ocaml | 198.7 | 0.035 | 0.458 | 13.09× | 67.9 | yes |
| large | 100 | rust | 2.69 | 0.036 | 0.055 | 1.53× | 4.4 | yes |
| large | 100 | ocaml | 1.91 | 0.023 | 0.051 | 2.22× | 6.2 | yes |
| large | 1,000 | rust | 24.38 | 0.036 | 0.339 | 9.42× | 20.3 | yes |
| large | 1,000 | ocaml | 31.63 | 0.026 | 0.501 | 19.27× | 16.9 | yes |
| large | 5,000 | rust | 142.7 | 0.052 | 1.69 | 32.42× | 99.0 | yes |
| large | 5,000 | ocaml | 204.6 | 0.043 | 3.32 | 77.23× | 72.5 | yes |
