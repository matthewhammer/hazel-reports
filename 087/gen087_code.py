#!/usr/bin/env python3
"""^report(87)'s code page (087/code.html): the Fumola and Rust that report 87 times, at the commit its data was taken
from, with notes in the margin specific to this report: what each piece is timed as, and how the sort with DCG
differs from the plain sort (Matthew, 2026-12-09: "link to the fumola code that we are measuring ... on a sub-page for
posterity ... highlighting diffs between versions ... with indications that are specific to this report, perhaps in the
margins"). Every listing is cut from the repository by `git show <commit>:<path>`, so it is what ran.
"""
import html, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
from _style import EXTRA  # noqa: E402

FUMOLA = os.path.expanduser("~/fumola")
COMMIT = os.environ.get("CODE_COMMIT", "775413e995640a20e984fdc773b7f1a06b4aa9ce")
GH = "https://github.com/Adapton/fumola/blob/" + COMMIT + "/"
E = lambda s: html.escape(str(s), quote=True)

def src(path):
    return subprocess.run(["git", "-C", FUMOLA, "show", f"{COMMIT}:{path}"], capture_output=True, text=True, check=True).stdout.split("\n")

def find(lines, pat, start=0):
    for i in range(start, len(lines)):
        if re.search(pat, lines[i]):
            return i
    raise SystemExit(f"not found at {COMMIT}: {pat}")

def block(lines, pat):
    """(first line, last line), 1-based, of the definition starting at the first line matching `pat`: to its matching
    close brace (braces counted outside comments and strings, which these listings have none of that matter)"""
    i = find(lines, pat); depth = 0; seen = False
    for j in range(i, len(lines)):
        code = lines[j].split("//")[0]
        for ch in code:
            if ch == "{": depth += 1; seen = True
            elif ch == "}": depth -= 1
        if seen and depth <= 0:
            return i + 1, j + 1
    raise SystemExit("unclosed: " + pat)

def dedent(ls):
    pad = min((len(l) - len(l.lstrip()) for l in ls if l.strip()), default=0)
    return [l[pad:] for l in ls]

MARKS = {"same": ("as in the plain sort", "same"), "new": ("only with DCG", "new"), "changed": ("same job, another form", "changed"),
         "timed": ("the clock", "timed"), "": ("", "")}

def listing(path, lines, a, b, lang, segs, title):
    """lines a..b (1-based) of `path`, cut into segments [(first, last, mark, note)] (1-based, inside a..b, in order); the
    lines between segments are shown unmarked, without a note"""
    assert a <= b and all(x <= y for (x, y, _, _) in segs) and all(segs[i][1] < segs[i + 1][0] for i in range(len(segs) - 1)), (path, a, b, [(x, y) for (x, y, _, _) in segs])
    rows, at = [], a
    def row(x, y, mark, note):
        code = "\n".join(dedent_all[x - a: y - a + 1])
        label, cls = MARKS[mark]
        chip = f'<span class="chip {cls}">{E(label)}</span> ' if label else ""
        nums = f'<a class="ln" href="{GH}{path}#L{x}-L{y}" title="lines {x} to {y} on GitHub">{x}–{y}</a>' if y > x else f'<a class="ln" href="{GH}{path}#L{x}">{x}</a>'
        rows.append(f'<div class="seg {cls}"><pre class="code" data-lang="{lang}">{E(code)}</pre>'
                    f'<aside>{nums} {chip}{note}</aside></div>')
    dedent_all = dedent(lines[a - 1: b])
    for (x, y, mark, note) in segs:
        if x > at: row(at, x - 1, "", "")
        row(x, y, mark, note); at = y + 1
    if at <= b: row(at, b, "", "")
    return (f'<div class="listing"><p class="lt"><b>{title}</b> · <a href="{GH}{path}#L{a}-L{b}"><code>{E(path)}</code>, lines {a}–{b}</a></p>'
            + "".join(rows) + "</div>")

# ---- the sources, at the commit
SW, LT, VP = "tools/chunk-time-sweep.py", "fumola/collections/levelTree.fumola", "crates/fumola_semantics/src/lib/vm_prim.rs"
sw, lt, vp = src(SW), src(LT), src(VP)
m0, m1 = block(sw, r"func mergeInto\(")
p0, p1 = block(sw, r"func plainSort\(")
tp0 = find(sw, r"let tp0 = clock") + 1; tn1 = find(sw, r"let tn1 = clock") + 1
tb0 = find(sw, r"let tb0 = clock") + 1; tb1 = find(sw, r"let tb1 = clock") + 1
o0, o1 = block(sw, r"let one = func\(p : Nat\)")
o1 = find(sw, r"^\s*\}\)\s*$", o0) + 2   # (the scratch's thunk closes the timed part; then the function's own close)
rm = find(sw, r"M\.chunkRemove\(head, s\)") + 1; tr = find(sw, r"let tr = clock") + 1; t1 = find(sw, r"let t1 = clock") + 1
r0, r1 = block(lt, r"public func reduce_<X,Y>\(")
cb0, cb1 = block(lt, r"func chunkBoundary\(")
sc0, sc1 = block(lt, r"func sortedChunkCell<X>\(")
ca0, ca1 = block(lt, r"func chunkAdvance<X>\(")
cm0, cm1 = block(lt, r"func chunkMerge<X>\(")
lf0, lf1 = block(lt, r"func leafSorted<X>\(")
ts0, ts1 = block(lt, r"public func chunkTreeSort_<X>\(")
cv0, cv1 = block(lt, r"public func chunkStreamVals<X>\(")
ot0, _ = block(lt, r"public func chunkStreamTree<X>\(")
_, ot1 = block(lt, r"func chunkTreeRec<X>\(")
ms0, ms1 = block(vp, r"fn merge_sort\(items")

# chunkMerge's parts, found by their lines, so the marks follow the code if it moves
def at(pat, base): return find(lt, pat, base - 1) + 1
cm_sw = at(r"switch \(xc, yc\) \{", cm0); cm_take = at(r"let takeX = switch", cm0); cm_e = at(r"let e = if takeX", cm0)
cm_cut = at(r"if \(acc\.size\(\) > 0 and chunkBoundary", cm0); cm_else = at(r"\} else \{", cm_cut); cm_end = at(r"^\s*\}\s*$", cm_else + 1)
# (the else branch: from `} else {` to the end of its two pushes)
cm_else_end = at(r"chunkMerge\(xc, i, yc2, j2", cm_else) + 1

L = []
L.append(listing(SW, sw, min(m0, p0), max(m1, p1), "fumola", sorted([
    (p0, p1, "", "<b>Splits by size</b>, the input array cut in half each time. Nothing is named or remembered: an edit means sorting again from scratch."),
    (m0, m1, "", "<b>The merge.</b> Compare the two heads, push the smaller onto the output, recur; when one side runs out, the rest of the other is appended in one step (<code>arrayConcat</code>, <code>arraySlice</code>). Compiled to Wasm, the recursion becomes a loop and the push happens in place."),
]), "The plain sort (timed as “the plain Fumola sort”)"))
L.append(listing(SW, sw, tp0, tn1, "fumola", [
    (tp0, tp0 + 2, "timed", "The plain sort, timed alone, over the input's values."),
    (tp0 + 3, tn1, "timed", "Rust's sort, timed alone, over the same values: one call to a primitive (below). It is the floor: no Fumola code runs."),
], "Timing the two from-scratch sorts"))
L.append(listing(VP, vp, ms0, ms1, "rust", [
    (ms0, ms1, "", "<b>The primitive <code>arraySort</code></b>, Fumola's runtime in Rust: a stable merge sort (not <code>slice::sort_by</code>, which may panic when a comparison is not a total order). The version with DCG calls this same code on each chunk."),
], "Rust's sort (timed as “Rust's sort”)"))
L.append(listing(SW, sw, tb0, tb1, "fumola", [
    (tb0, tb0, "timed", "The first run with DCG starts: chunking, the tree and the sorted output, from nothing."),
    (tb0 + 1, tb1 - 1, "new", "Each stage a <b>named thunk</b> (<code>`Sorted := thunk {…}</code>) inside its own <b>space</b>: the DCG records what each reads, so a later edit re-runs only the stages it touched."),
    (tb1, tb1, "timed", "The output tree's root forced, then the clock: this is “the first run”, the plain sort's counterpart plus building the DCG."),
], "The sort with DCG, end to end (timed as “the first run”)"))
L.append(listing(LT, lt, r0, r1, "fumola", [
    (r0, r1, "changed", "<b>Splits by the tree, not by size.</b> The level tree's shape comes from each element's symbol, so it stays the same away from an edit (the plain sort's halves would all shift). Each half is a thunk named by the symbol at the split, which is how a repair finds the work it can reuse."),
], "The recursion over the level tree"))
L.append(listing(LT, lt, ts0, ts1, "fumola", [
    (ts0, ts0 + 3, "new", "Leaves are <b>chunks</b>: runs of elements cut wherever a symbol's level reaches K. Larger K, fewer and larger chunks."),
    (ts0 + 4, ts1, "changed", "The same recursion as the plain sort's, through <code>reduce_</code>, with each merge in a space of its own."),
], "The sort over chunks"))
L.append(listing(LT, lt, sc0, sc1, "fumola", [
    (sc0, sc1, "changed", "<b>A chunk sorted in one step by Rust's sort</b>, the primitive above. This is the report's trade-off: the more of the work happens inside chunks, the more of it runs as Rust, and the more an edit has to redo."),
], "A leaf: one chunk, sorted by Rust"))
L.append(listing(LT, lt, lf0, lf1, "fumola", [
    (lf0, lf1, "new", "A leaf's sort, a thunk named by its chunk: an unchanged chunk is not sorted again."),
], "A leaf's sort, remembered by the DCG"))
L.append(listing(LT, lt, cm0, cm1, "fumola", [
    (cm0, cm0 + 1, "changed", "Takes two <b>chunk streams</b> and a position in each, not two arrays; the output is built as (element, symbol) pairs, the symbol kept for naming."),
    (cm_sw, cm_take - 1, "changed", "When both streams end, the last chunk goes out. The plain sort appends the rest in one step; this one keeps merging an element at a time, so that a cut can fall anywhere."),
    (cm_take, cm_e, "same", "<b>Compare the two heads</b> and take the smaller: the plain merge's <code>l[i] &lt;= r[j]</code>."),
    (cm_cut, cm_else - 1, "new", "<b>The cut.</b> When the next element starts a chunk by the input's rule, the chunk so far goes out, and the rest of the merge becomes a <b>named thunk</b> (<code>step := thunk {…}</code>). This is where a repair stops: past an edit, a cut lands where it did before, and the thunk there is found again."),
    (cm_else, cm_else_end, "same", "Push the element and recur, as the plain merge does; <code>chunkAdvance</code> steps across a chunk's end into the next cell, forcing it."),
], "The merge, a chunk at a time (against the plain merge)"))
L.append(listing(LT, lt, cb0, ca1, "fumola", [
    (cb0, cb1, "new", "The cut's rule: a symbol's level against K."),
    (ca0, ca1, "new", "One step along a stream of chunks."),
], "Two helpers"))
L.append(listing(LT, lt, ot0, ot1, "fumola", [
    (ot0, ot1, "new", "<b>The output as a level tree</b> over the sorted chunk stream, built as the input's tree is: each chunk a leaf, each node a named thunk. A first run ends when its root is forced; a repair ends when it is forced again, and only the nodes over changed chunks run, so demanding the output is incremental too."),
], "The output, demanded incrementally"))
L.append(listing(LT, lt, cv0, cv1 + 3, "fumola", [
    (cv0, cv1 + 3, "", "The sorted stream read out into one array, every chunk forced: what a sort from scratch gives, timed apart from the repair."),
], "Reading the whole output"))
L.append(listing(SW, sw, o0, o1, "fumola", [
    (o0, o0 + 3, "", "Each removal runs inside <code>A.scratch</code>, which puts the DCG back afterwards, so every removal starts from the same first run."),
    (rm - 1, rm, "timed", "The edit: one element removed from its chunk (<code>chunkRemove</code> edits one cell of the input list)."),
    (rm + 1, tr, "timed", "<b>The repair</b>: the output tree's root forced again; only thunks on the edit's path re-run. “A repair” in the report is from the edit to here."),
    (tr + 1, t1, "timed", "Then reading the whole output into one array, every element: timed apart, for the comparison with a sort from scratch."),
    (t1 + 1, o1, "", "What is printed: the time, the DCG's counts, and a check against the input sorted again without the element."),
], "One removal and its repair (timed as “a repair”)"))

TITLE = "Report 87: the code measured"
CSS_SRC = open(os.path.join(ROOT, "035", "index.html")).read()
CSS = CSS_SRC[CSS_SRC.index("<style>") + 7: CSS_SRC.index("</style>")]
PAGE_CSS = """
  .listing { margin: 1.6em 0; }
  .listing .lt { margin: 0 0 0.4em; }
  .seg { display: grid; grid-template-columns: minmax(0, 1fr) 17rem; gap: 0 1rem; border-left: 4px solid transparent; padding-left: 8px; }
  .seg pre.code { margin: 0; padding: 2px 0; white-space: pre; }
  .seg aside { font-size: 0.86em; color: var(--ink); padding: 2px 0 8px; border-top: 1px solid var(--line); }
  .seg aside:empty { border-top: none; }
  .seg.same { border-left-color: #8a96a3; } .seg.new { border-left-color: #1baf7a; } .seg.changed { border-left-color: #eda100; } .seg.timed { border-left-color: #2a78d6; }
  .chip { display: inline-block; font-size: 0.85em; padding: 0 6px; border-radius: 9px; border: 1px solid var(--line); }
  .chip.same { border-color: #8a96a3; } .chip.new { border-color: #1baf7a; } .chip.changed { border-color: #eda100; } .chip.timed { border-color: #2a78d6; }
  a.ln { font-variant-numeric: tabular-nums; color: var(--muted); }
  .legend span { margin-right: 0.8em; }
  @media (max-width: 860px) { .seg { grid-template-columns: minmax(0, 1fr); } .seg aside { border-top: none; padding-bottom: 10px; } }
"""
body = f"""<body><main>
<p><a href="./">← Report 87</a></p>
<h1>{TITLE}</h1>
<p class="sub">The Fumola and Rust code report 87 times, cut from the repository at the commit its data comes from, <a href="https://github.com/Adapton/fumola/tree/{COMMIT}"><code>{COMMIT[:10]}</code></a> (branch exp/1004-wasm), with notes in the margin for this report.</p>
<p>Three sorts are timed on the same input. <b>Rust's sort</b> is the floor: no Fumola runs. <b>The plain Fumola sort</b> is a merge sort with no graph: an edit means sorting again from scratch. <b>The sort with DCG</b> is the same merge sort written for Adapton: its first run builds a DCG (demanded computation graph) of named thunks, and after an edit a <b>repair</b> re-runs only what the edit reaches. The bench program is generated by <a href="{GH}{SW}"><code>tools/chunk-time-sweep.py</code></a>; the sort with DCG is in <a href="{GH}{LT}"><code>fumola/collections/levelTree.fumola</code></a>. Each line number links to GitHub at that commit.</p>
<p class="legend">In the margin: <span><span class="chip same">as in the plain sort</span></span><span><span class="chip changed">same job, another form</span></span><span><span class="chip new">only with DCG</span></span><span><span class="chip timed">the clock</span></span></p>
{"".join(L)}
<p class="note">Made by <code>087/gen087_code.py</code>, which cuts each listing with <code>git show</code> at the commit above.</p>
</main></body></html>
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"The code report 87 times: Rust's sort, the plain Fumola sort, and the sort with DCG, with margin notes on how they differ.\">\n"
        "<style>" + CSS + EXTRA + PAGE_CSS + "</style>\n</head>\n")
open(os.path.join(HERE, "code.html"), "w", encoding="utf-8").write(head + body)
print("087/code.html:", len(L), "listings at", COMMIT[:10])
