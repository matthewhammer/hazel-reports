# The list-tree program: timed spans (K = 3, 30 edits, 5 rounds, medians)

inputTree and outputTree: the first run. edit and repair: the median over every edit of every round. Native sort: the edited input sorted by the language's own stable sort after each step (the merge sort's modes only), the median over the same steps. Peak: the process's maximum resident memory.

## 10,000 elements

| mode | impl | inputTree | outputTree | edit | repair | re-evaluations | native sort | peak |
|---|---|---|---|---|---|---|---|---|
| tree | ocaml | 6.7 ms | 17.7 ms | 4 µs | 20 µs | 9.0 | - | 26 MB |
| tree | rust | 3.9 ms | 8.4 ms | 2 µs | 17 µs | 9.0 | - | 18 MB |
| list | ocaml | 6.9 ms | 17.9 ms | 1 µs | 30 µs | 10.0 | - | 26 MB |
| list | rust | 4.2 ms | 8.6 ms | 1 µs | 26 µs | 10.0 | - | 18 MB |
| sort-tree | ocaml | 7.0 ms | 39.4 ms | 7 µs | 174 µs | 16.0 | 967 µs | 41 MB |
| sort-tree | rust | 4.6 ms | 19.7 ms | 5 µs | 113 µs | 16.0 | 113 µs | 27 MB |
| sort-list | ocaml | 6.7 ms | 38.2 ms | 3 µs | 172 µs | 17.0 | 956 µs | 41 MB |
| sort-list | rust | 4.1 ms | 21.2 ms | 2 µs | 124 µs | 17.0 | 116 µs | 27 MB |

## 30,000 elements

| mode | impl | inputTree | outputTree | edit | repair | re-evaluations | native sort | peak |
|---|---|---|---|---|---|---|---|---|
| tree | ocaml | 25.7 ms | 67.0 ms | 12 µs | 40 µs | 10.0 | - | 69 MB |
| tree | rust | 10.4 ms | 30.3 ms | 8 µs | 30 µs | 10.0 | - | 49 MB |
| list | ocaml | 25.5 ms | 66.7 ms | 6 µs | 66 µs | 11.0 | - | 69 MB |
| list | rust | 9.9 ms | 29.9 ms | 5 µs | 48 µs | 11.0 | - | 49 MB |
| sort-tree | ocaml | 25.4 ms | 142.5 ms | 20 µs | 490 µs | 19.5 | 3.3 ms | 117 MB |
| sort-tree | rust | 9.9 ms | 76.4 ms | 12 µs | 258 µs | 19.5 | 360 µs | 79 MB |
| sort-list | ocaml | 25.1 ms | 143.2 ms | 10 µs | 424 µs | 22.0 | 3.3 ms | 116 MB |
| sort-list | rust | 10.1 ms | 77.2 ms | 6 µs | 282 µs | 22.0 | 357 µs | 79 MB |

## 100,000 elements

| mode | impl | inputTree | outputTree | edit | repair | re-evaluations | native sort | peak |
|---|---|---|---|---|---|---|---|---|
| tree | ocaml | 119.5 ms | 317.6 ms | 37 µs | 79 µs | 11.0 | - | 241 MB |
| tree | rust | 40.2 ms | 143.1 ms | 20 µs | 56 µs | 11.0 | - | 165 MB |
| list | ocaml | 115.0 ms | 334.0 ms | 21 µs | 125 µs | 12.5 | - | 242 MB |
| list | rust | 40.4 ms | 139.7 ms | 11 µs | 83 µs | 12.5 | - | 165 MB |
| sort-tree | ocaml | 113.8 ms | 702.7 ms | 43 µs | 744 µs | 22.0 | 14.2 ms | 490 MB |
| sort-tree | rust | 40.4 ms | 343.4 ms | 22 µs | 478 µs | 22.0 | 1.3 ms | 273 MB |
| sort-list | ocaml | 116.9 ms | 731.8 ms | 25 µs | 758 µs | 23.0 | 14.4 ms | 490 MB |
| sort-list | rust | 40.9 ms | 372.7 ms | 16 µs | 576 µs | 23.0 | 1.3 ms | 273 MB |

## 300,000 elements

| mode | impl | inputTree | outputTree | edit | repair | re-evaluations | native sort | peak |
|---|---|---|---|---|---|---|---|---|
| tree | ocaml | 327.7 ms | 1008.2 ms | 59 µs | 139 µs | 14.0 | - | 742 MB |
| tree | rust | 122.7 ms | 523.7 ms | 36 µs | 111 µs | 14.0 | - | 516 MB |
| list | ocaml | 338.3 ms | 1014.5 ms | 36 µs | 204 µs | 15.0 | - | 740 MB |
| list | rust | 124.1 ms | 531.5 ms | 26 µs | 169 µs | 15.0 | - | 516 MB |
| sort-tree | ocaml | 330.7 ms | 2798.2 ms | 61 µs | 1.0 ms | 24.5 | 40.9 ms | 1614 MB |
| sort-tree | rust | 122.7 ms | 1412.5 ms | 35 µs | 816 µs | 24.5 | 3.6 ms | 894 MB |
| sort-list | ocaml | 334.1 ms | 2782.8 ms | 40 µs | 1.1 ms | 26.0 | 41.1 ms | 1621 MB |
| sort-list | rust | 119.1 ms | 1520.8 ms | 27 µs | 924 µs | 26.0 | 3.6 ms | 894 MB |

