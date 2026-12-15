# The list-tree program: timed spans (K = 3, 30 edits, 5 rounds, medians)

inputTree and outputTree: the first run. edit and repair: the median over every edit of every round. Native sort: the edited input sorted by the language's own stable sort after each step (the merge sort's modes only), the median over the same steps. Peak: the process's maximum resident memory.

## 10,000 elements

| mode | impl | inputTree | outputTree | edit | repair | re-evaluations | native sort | peak |
|---|---|---|---|---|---|---|---|---|
| tree | ocaml | 8.7 ms | 25.7 ms | 10 µs | 36 µs | 9.0 | - | 26 MB |
| tree | rust | 5.2 ms | 9.4 ms | 9 µs | 34 µs | 9.0 | - | 19 MB |
| list | ocaml | 8.4 ms | 25.5 ms | 5 µs | 54 µs | 10.0 | - | 26 MB |
| list | rust | 4.9 ms | 9.8 ms | 4 µs | 44 µs | 10.0 | - | 19 MB |
| sort-tree | ocaml | 8.9 ms | 57.9 ms | 12 µs | 250 µs | 16.0 | 1.2 ms | 40 MB |
| sort-tree | rust | 5.4 ms | 21.4 ms | 13 µs | 210 µs | 16.0 | 139 µs | 28 MB |
| sort-list | ocaml | 8.8 ms | 58.8 ms | 6 µs | 269 µs | 17.0 | 1.2 ms | 41 MB |
| sort-list | rust | 4.9 ms | 21.3 ms | 7 µs | 240 µs | 17.0 | 140 µs | 29 MB |

## 30,000 elements

| mode | impl | inputTree | outputTree | edit | repair | re-evaluations | native sort | peak |
|---|---|---|---|---|---|---|---|---|
| tree | ocaml | 36.1 ms | 92.8 ms | 22 µs | 59 µs | 10.0 | - | 69 MB |
| tree | rust | 13.0 ms | 32.4 ms | 23 µs | 56 µs | 10.0 | - | 51 MB |
| list | ocaml | 36.7 ms | 94.4 ms | 12 µs | 84 µs | 11.0 | - | 69 MB |
| list | rust | 13.0 ms | 32.5 ms | 14 µs | 88 µs | 11.0 | - | 51 MB |
| sort-tree | ocaml | 35.7 ms | 211.6 ms | 29 µs | 522 µs | 19.5 | 4.0 ms | 118 MB |
| sort-tree | rust | 13.2 ms | 84.4 ms | 28 µs | 506 µs | 19.5 | 432 µs | 85 MB |
| sort-list | ocaml | 36.4 ms | 215.3 ms | 16 µs | 518 µs | 22.0 | 3.9 ms | 115 MB |
| sort-list | rust | 13.6 ms | 84.8 ms | 18 µs | 540 µs | 22.0 | 433 µs | 85 MB |

## 100,000 elements

| mode | impl | inputTree | outputTree | edit | repair | re-evaluations | native sort | peak |
|---|---|---|---|---|---|---|---|---|
| tree | ocaml | 130.9 ms | 401.1 ms | 36 µs | 86 µs | 11.0 | - | 243 MB |
| tree | rust | 53.1 ms | 135.2 ms | 36 µs | 88 µs | 11.0 | - | 175 MB |
| list | ocaml | 134.5 ms | 401.8 ms | 24 µs | 137 µs | 12.5 | - | 244 MB |
| list | rust | 53.8 ms | 135.2 ms | 24 µs | 133 µs | 12.5 | - | 175 MB |
| sort-tree | ocaml | 132.7 ms | 939.5 ms | 50 µs | 803 µs | 22.0 | 16.4 ms | 489 MB |
| sort-tree | rust | 53.2 ms | 341.5 ms | 40 µs | 702 µs | 22.0 | 1.5 ms | 297 MB |
| sort-list | ocaml | 131.3 ms | 931.0 ms | 30 µs | 848 µs | 23.0 | 15.9 ms | 490 MB |
| sort-list | rust | 53.4 ms | 346.6 ms | 26 µs | 737 µs | 23.0 | 1.5 ms | 297 MB |

## 300,000 elements

| mode | impl | inputTree | outputTree | edit | repair | re-evaluations | native sort | peak |
|---|---|---|---|---|---|---|---|---|
| tree | ocaml | 424.6 ms | 1241.9 ms | 62 µs | 146 µs | 14.0 | - | 745 MB |
| tree | rust | 175.0 ms | 490.6 ms | 54 µs | 142 µs | 14.0 | - | 545 MB |
| list | ocaml | 429.7 ms | 1250.5 ms | 43 µs | 228 µs | 15.0 | - | 740 MB |
| list | rust | 173.0 ms | 490.6 ms | 46 µs | 213 µs | 15.0 | - | 545 MB |
| sort-tree | ocaml | 427.6 ms | 3588.3 ms | 61 µs | 986 µs | 24.5 | 48.4 ms | 1614 MB |
| sort-tree | rust | 172.3 ms | 1397.3 ms | 58 µs | 1.0 ms | 24.5 | 4.6 ms | 975 MB |
| sort-list | ocaml | 427.4 ms | 3551.6 ms | 42 µs | 1.1 ms | 26.0 | 48.0 ms | 1617 MB |
| sort-list | rust | 172.4 ms | 1354.6 ms | 46 µs | 1.0 ms | 26.0 | 4.6 ms | 974 MB |

