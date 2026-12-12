#!/usr/bin/env python3
"""^report(92)'s code page (092/code.html), made as report 87's is (Matthew, 2026-12-12: "in an earlier report, we included
the Fumola code as a sub page --- I liked that, and please do that again ... syntax highlighting, margin notes"): report
87's listing machinery (087/gen087_code.py, everything before its sources), here at the commit report 92's data comes from.
New in this report, and marked so: the level tree built from the lazy sorted stream up to the demand size d
(chunkStreamTreeUpTo), and the bench's demand mode. The bench program is listed as generated (DEMAND=12500, K = 12), since
that is what ran; levelTree.fumola is cut by `git show` at the commit."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
os.environ["CODE_COMMIT"] = "991f92e4ba9cd24c16c12b0401481d50f07e184e"
_src87 = open(os.path.join(ROOT, "087", "gen087_code.py")).read()
_g = {"__file__": os.path.join(ROOT, "087", "gen087_code.py"), "__name__": "gen087_code_lib"}
exec(compile(_src87[: _src87.index("# ---- the sources, at the commit")], "087/gen087_code.py", "exec"), _g)
src, block, find, listing, E, COMMIT, GH, EXTRA = (_g[k] for k in ("src", "block", "find", "listing", "E", "COMMIT", "GH", "EXTRA"))
_g["MARKS"]["new92"] = ("new in this report", "new92")

LT, SWP = "fumola/collections/levelTree.fumola", "tools/cmp-sweep.py"
lt, swp = src(LT), src(SWP)
BENCH = open(os.path.join(HERE, "data", "bench-k12-d12500.fumola")).read().split("\n")
GEN = "data/bench-k12-d12500.fumola"

def generated(lines, a, b, segs, title):
    """a listing of the generated bench program: its line numbers are the generated file's, so not links to GitHub"""
    h = listing(GEN, lines, a, b, "fumola", segs, title)
    h = re.sub(r'<a class="ln" href="[^"]*"( title="[^"]*")?>', '<span class="ln">', h)
    h = re.sub(r'(<span class="ln">[^<]*)</a>', r"\1</span>", h)
    h = re.sub(r'<a href="[^"]*"><code>data/bench-k12-d12500\.fumola</code>, lines (\d+)–(\d+)</a>',
               r'<a href="data/bench-k12-d12500.fumola"><code>the bench program</code>, lines \1–\2</a>, as <a href="' + GH + SWP + r'"><code>tools/cmp-sweep.py</code></a> generates it with <code>DEMAND=12500</code>, K = 12', h)
    return h

def bl(pat): return find(BENCH, pat) + 1
m0 = bl(r"func mergeInto\("); p1 = bl(r"func plainSort\(") + 3
tp0, tp1, tb0, tb1 = bl(r"let tp0 = clock"), bl(r"let tp1 = clock"), bl(r"let tb0 = clock"), bl(r"let tb1 = clock")
so, ot = bl(r"let sorted_ = "), bl(r"let outTree_ = ")
o0 = bl(r"let one = func\(p : Nat\)"); o1 = find(BENCH, r"^\s*\}\)\s*$", o0) + 2
rm, tn, tr, t1 = bl(r"M\.chunkRemove\(head, s\)"), bl(r"let treeNow = force outTree_"), bl(r"let tr = clock"), bl(r"let t1 = tr")

up0, _ = block(lt, r"public func chunkStreamTreeUpTo<X>\(")
_, up1 = block(lt, r"func chunkTreeUpToRec<X>\(")
upr = find(lt, r"func chunkTreeUpToRec<X>\(") + 1
ur1 = find(lt, r"let rem1 = ", upr) + 1; ur2 = find(lt, r"chunkTreeUpToRec\(if \(rem1 == 0\)", upr) + 1
ot0, _ = block(lt, r"public func chunkStreamTree<X>\(")
_, ot1 = block(lt, r"func chunkTreeRec<X>\(")
bs0, bs1 = block(lt, r"public func balancedChunkSortBy_<X>\(")
br0, br1 = block(lt, r"func balancedChunkRun<X>\(")
cm0, cm1 = block(lt, r"func chunkMergeBy<X>\(")
lf0, lf1 = block(lt, r"func leafSortedBy<X>\(")
cut = find(lt, r"if \(acc\.size\(\) > 0 and chunkBoundary", cm0 - 1) + 1
sd0 = find(swp, r"^# \(\^ticket\(1017\)") + 1; sd1 = find(swp, r"^OUT_TREE = ") + 1

L = []
L.append(generated(BENCH, m0, p1, [
    (m0, m0 + 5, "", "<b>The merge</b> of the plain sort: compare the heads by <code>le</code>, push the smaller, recur; the rest of a side appended in one step."),
    (m0 + 6, p1, "", "<b>The plain sort</b>, split by size. Nothing is named or remembered: after an edit it sorts the whole input again. This is the line every crossover is against."),
], "The plain Fumola sort (timed as “plain Fumola, from scratch”)"))
L.append(generated(BENCH, tp0, tb1, [
    (tp0, tp1, "timed", "The plain sort, timed alone over the input’s values: the whole input, whatever the demand."),
    (tb0, so - 1, "timed", "The first run with DCG starts: the input cut into chunks at level K, a list of them, and the level tree over it."),
    (so, so, "", "The sort: chunks divided by the <b>balanced cut</b> (report 88’s best practice), merged lazily, a chunk at a time."),
    (so + 1, so + 1, "", "The whole output read into an array. Defined, never forced with a demand set: forcing it would make every merge run."),
    (ot, ot, "new92", "<b>The demand’s origin</b>: a level tree over the sorted stream’s first d elements (here 12,500), in the named thunk <code>OutTree</code>."),
    (ot + 1, tb1, "timed", "<b>The first run ends when that tree is forced</b>: the sort, but only as much merging as the first d elements need."),
], "Timing the plain sort and the first run with DCG"))
L.append(listing(LT, lt, up0, up1, "fumola", [
    (up0, up0 + 7, "new92", "<b>The prefix tree.</b> As <code>chunkStreamTree</code> (below) builds the whole output’s tree, but counting elements: a cell’s <code>next</code> is forced only while fewer than d are in. Whole cells, so the last cell in may carry the tree past d."),
    (up0 + 8, ur1 - 1, "new92", "The same recursion as <code>chunkTreeRec</code>, with the count still wanted passed down and back."),
    (ur1, ur2, "new92", "<b>Where demand stops:</b> with this cell the prefix is full, so the stream after it is not forced, and the merges below never make those chunks."),
    (ur2 + 1, up1, "new92", "Each node a <b>named thunk</b> (<code>prec1</code>, <code>pbinary</code>, <code>prec2</code>: names of its own, apart from the whole tree’s), so forcing the tree again after an edit reruns only nodes whose cells or counts changed."),
], "New: the output as a level tree, up to d elements"))
L.append(listing(LT, lt, ot0, ot1, "fumola", [
    (ot0, ot1, "same", "Report 87’s output tree over the whole stream, for comparison: the prefix tree above is this with a count. Demand d = 50,000 (all) builds the same tree by the prefix code."),
], "For comparison: the whole output’s tree (reports 87 and 88)"))
L.append(listing(LT, lt, bs0, br1, "fumola", [
    (bs0, bs1, "", "The sort’s entry, a named thunk over the list of chunks."),
    (br0, br1, "", "<b>The balanced cut</b>: each run of chunks cut at the highest gap in its middle third, each side a thunk named by the cut, the merge within the cut’s space. Both sides are forced, but a side’s result is a stream whose first chunk only is made."),
], "The sort over chunks, balanced"))
L.append(listing(LT, lt, lf0, lf1, "fumola", [
    (lf0, lf1, "", "A leaf: one chunk sorted in Fumola by <code>le</code>, a thunk named by its chunk. Every leaf is sorted on a first run, at any demand: a merge needs both sides’ first elements."),
], "A leaf chunk"))
L.append(listing(LT, lt, cm0, cm1, "fumola", [
    (cm0, cut - 1, "", "The merge of two chunk streams by <code>le</code>, an element at a time."),
    (cut, cut + 6, "", "<b>The cut that makes demand matter.</b> When the next element starts a chunk, the chunk so far goes out and the rest of the merge becomes a named thunk. Until someone forces it, the rest of this merge does not run."),
    (cut + 7, cm1, "", "Otherwise push and recur."),
], "The lazy merge, a chunk at a time"))
L.append(generated(BENCH, o0, o1, [
    (o0, o0 + 3, "", "Each removal inside <code>A.scratch</code>, which puts the DCG back afterwards: every repair starts from the same first run."),
    (rm - 1, rm, "timed", "The edit: one element removed from its chunk."),
    (tn, tr, "timed", "<b>The repair: <code>OutTree</code> forced again</b>, the demand re-made by the DCG, not by the harness walking the stream."),
    (tr + 1, t1, "new92", "The prefix read out after the clock, to check it; with a demand set, the end time is the repair’s."),
    (t1 + 1, o1, "", "Printed: the time, the DCG’s counts, the check."),
], "One removal and its repair (timed as “a repair”)"))
L.append(listing(SWP, swp, sd0, sd1, "python", [
    (sd0, sd1, "new92", "The generator’s demand mode: <code>DEMAND=d</code> swaps the output tree for the prefix tree and turns off every walk of the whole output."),
], "The bench generator’s demand switch"))

TITLE = "Report 92: the code measured"
CSS_SRC = open(os.path.join(ROOT, "035", "index.html")).read()
CSS = CSS_SRC[CSS_SRC.index("<style>") + 7: CSS_SRC.index("</style>")]
p87 = open(os.path.join(ROOT, "087", "gen087_code.py")).read()
PAGE_CSS = p87[p87.index('PAGE_CSS = """') + 14: p87.index('"""', p87.index('PAGE_CSS = """') + 14)]
PAGE_CSS += """
  .seg.new92 { border-left-color: #9b59d0; } .chip.new92 { border-color: #9b59d0; }
  span.ln { font-variant-numeric: tabular-nums; color: var(--muted); }
"""
body = f"""<body><main>
<p><a href="./">← Report 92</a></p>
<h1>{TITLE}</h1>
<p class="sub">The Fumola code report 92 times, at the commit its data comes from, <a href="https://github.com/Adapton/fumola/tree/{COMMIT}"><code>{COMMIT[:10]}</code></a> (branch exp/1017-demand), with notes in the margin for this report. Made as <a href="../087/code.html">report 87’s code page</a> is.</p>
<p>Two sorts run on the same 50,000 elements. <b>The plain Fumola sort</b> is a merge sort with no graph: after an edit it sorts everything again. <b>The sort with DCG</b> is the chunked merge sort of reports 87 and 88, divided by the balanced cut, whose merges make their output a chunk at a time, lazily. New here, the output is <b>demanded</b> through a level tree built from that lazy stream, <b>up to d elements</b>: the first run ends when that tree is forced, and so does each repair, so only the merging the first d elements need ever runs.</p>
<p class="legend">In the margin: <span><span class="chip same">as in the plain sort</span></span><span><span class="chip new92">new in this report</span></span><span><span class="chip timed">the clock</span></span></p>
{"".join(L)}
<p class="note">Made by <code>092/gen092_code.py</code>, with report 87’s listing code; each listing from levelTree.fumola and the generator is cut with <code>git show</code> at the commit above, and the bench program is the generator’s output, <a href="data/bench-k12-d12500.fumola">kept here</a>.</p>
</main></body></html>
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"The code report 92 times: the plain Fumola sort, the chunked sort with DCG, and the output demanded as a level tree up to d elements, with margin notes.\">\n"
        "<style>" + CSS + EXTRA + PAGE_CSS + "</style>\n</head>\n")
open(os.path.join(HERE, "code.html"), "w", encoding="utf-8").write(head + body)
print("092/code.html:", len(L), "listings at", COMMIT[:10])
