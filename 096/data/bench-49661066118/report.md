# Benchmarks: adapton-rs and adapton-ml, performance mode

Machine: AMD EPYC 7763 64-Core Processor, 4 CPUs (Linux-7.0.0-1020-azure-x86_64-with-glibc2.43). 15 rounds, Rust and OCaml alternating, one process per configuration. Run 49661066118.

Times in ms, medians: the first run over the rounds; the repair over every edit of every round. Memory: the process's peak resident set (max RSS, /usr/bin/time -f %M), MB, median over the rounds.

## mergesort: 20 removals, each repaired

| N | K | impl | first run (ms) | repair (ms) | first ÷ repair | memory (MB) | outputs agree |
|---|---|---|---|---|---|---|---|
| 1,000 | 3 | rust | 3.32 | 0.151 | 22× | 4.7 | yes |
| 1,000 | 3 | ocaml | 4.87 | 0.117 | 41× | 8.3 | yes |
| 1,000 | 6 | rust | 0.715 | 0.094 | 8× | 3.2 | yes |
| 1,000 | 6 | ocaml | 1.09 | 0.130 | 8× | 7.2 | yes |
| 10,000 | 3 | rust | 34.51 | 0.568 | 61× | 20.8 | yes |
| 10,000 | 3 | ocaml | 61.98 | 0.571 | 109× | 27.1 | yes |
| 10,000 | 6 | rust | 9.34 | 0.191 | 49× | 7.8 | yes |
| 10,000 | 6 | ocaml | 12.55 | 0.261 | 48× | 12.5 | yes |
| 100,000 | 3 | rust | 459.6 | 7.45 | 62× | 214.5 | yes |
| 100,000 | 3 | ocaml | 916.0 | 8.50 | 108× | 258.9 | yes |
| 100,000 | 6 | rust | 103.5 | 1.08 | 95× | 58.8 | yes |
| 100,000 | 6 | ocaml | 178.7 | 1.48 | 121× | 72.6 | yes |

## typecheck: nine edits to one definition, each repaired (K = 0)

From scratch: the whole edited program checked in one pass without Adapton (an association list as the context).

| shape | definitions | impl | first run (ms) | repair (ms) | from scratch (ms) | from scratch ÷ repair | memory (MB) | re-checked agree |
|---|---|---|---|---|---|---|---|---|
| small | 100 | rust | 1.58 | 0.026 | 0.007 | 0.27× | 3.3 | yes |
| small | 100 | ocaml | 1.97 | 0.023 | 0.005 | 0.22× | 5.9 | yes |
| small | 1,000 | rust | 19.53 | 0.031 | 0.054 | 1.74× | 13.4 | yes |
| small | 1,000 | ocaml | 29.38 | 0.027 | 0.036 | 1.33× | 16.3 | yes |
| small | 5,000 | rust | 113.5 | 0.033 | 0.259 | 7.85× | 64.0 | yes |
| small | 5,000 | ocaml | 213.0 | 0.035 | 0.364 | 10.40× | 68.1 | yes |
| large | 100 | rust | 2.76 | 0.040 | 0.057 | 1.43× | 4.1 | yes |
| large | 100 | ocaml | 1.97 | 0.023 | 0.051 | 2.22× | 6.1 | yes |
| large | 1,000 | rust | 25.98 | 0.042 | 0.340 | 8.10× | 20.4 | yes |
| large | 1,000 | ocaml | 32.42 | 0.032 | 0.555 | 17.34× | 17.1 | yes |
| large | 5,000 | rust | 151.9 | 0.057 | 1.78 | 31.26× | 99.5 | yes |
| large | 5,000 | ocaml | 218.6 | 0.048 | 3.48 | 72.52× | 72.6 | yes |
