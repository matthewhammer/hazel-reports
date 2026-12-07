#!/usr/bin/env python3
"""^report(85): sequences for Hazel and hazel-jit after Fumola's level trees (^ticket(990)). Matthew, 2026-12-07: "I'm thinking about
a way to offer sequences in Hazel (and Hazel JIT) that work at large scale, support efficient random access of elements, and
splits/merges, all in sublinear time. I'm also wondering where we got stuck in Fumola, and what those limitations (or temp challenges)
mean for using level trees for Hazel." Then: "please write a report with these questions and some answers, and more digging we can
do. WIP report". Writes 085/index.html, data/meta.json, img/thumb.svg."""
import html, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)

# ---- Figure 1: a level tree over the gaps, cut at a threshold: the gaps at or above it are the tree's nodes, the runs below it arrays
LV = [0, 1, 0, 3, 0, 0, 2, 1, 0, 4, 1, 0, 0, 2, 0, 1, 3, 0, 1, 0, 0, 2, 0]   # (made-up levels, one per gap between 24 elements)
K = 2
def fig1():
    n = len(LV) + 1; x0, w = 40, 34; base = 250; out = []
    for i in range(n):
        out.append(f'<rect x="{x0 + i * w}" y="{base}" width="{w - 6}" height="22" rx="3" fill="var(--paper)" stroke="var(--line)"/><text class="small" x="{x0 + i * w + (w - 6) / 2}" y="{base + 15}" text-anchor="middle">{i}</text>')
    for g, lv in enumerate(LV):
        x = x0 + (g + 1) * w - 3; hgt = 18 + lv * 34; hi = lv >= K
        out.append(f'<line x1="{x}" y1="{base - 4}" x2="{x}" y2="{base - 4 - hgt}" stroke="{"var(--accent)" if hi else "var(--muted)"}" stroke-width="{3 if hi else 1.5}"/>'
                   f'<text class="small" x="{x}" y="{base - 10 - hgt}" text-anchor="middle">{lv}</text>')
    ty = base - 4 - (18 + K * 34) + 17
    out.append(f'<line x1="{x0 - 10}" y1="{ty}" x2="{x0 + n * w}" y2="{ty}" stroke="var(--warn)" stroke-dasharray="5 4"/><text class="small" x="{x0 + n * w + 4}" y="{ty + 4}">threshold k = {K}</text>')
    # chunks: runs between gaps at or above K
    cuts = [0] + [g + 1 for g, lv in enumerate(LV) if lv >= K] + [n]
    for a, b in zip(cuts, cuts[1:]):
        out.append(f'<path d="M{x0 + a * w} {base + 30} v8 h{(b - a) * w - 6} v-8" fill="none" stroke="var(--good)" stroke-width="2"/>'
                   f'<text class="small" x="{x0 + (a + b) * w / 2 - 3}" y="{base + 54}" text-anchor="middle">array of {b - a}</text>')
    return (f'<svg class="fig" viewBox="0 0 {x0 + n * w + 120} 320" role="img" aria-label="A level tree cut at a threshold: gaps at or above it are the tree, runs below it are arrays">'
            f'<text class="small" x="8" y="16">24 elements; each gap between two carries a level (made up here); the gaps at level {K} or more (blue) are the tree’s nodes, each run between them one array (green)</text>'
            + "".join(out) + "</svg>")
FIG1 = fig1()

# ---- Figure 2: splitting for mergeSort: at the middle index, an insertion moves every cut to its right; at the highest gap in the middle third, only cuts near it
def fig2():
    w = 22; x0 = 150; out = []; n = 24
    lv = LV + [1]
    def row(y, label, cuts, n, ins=None):
        r = [f'<text class="small" x="8" y="{y + 14}">{E(label)}</text>']
        for i in range(n):
            fill = "color-mix(in srgb, var(--warn) 40%, var(--paper))" if ins is not None and i == ins else "var(--paper)"
            lab = i if ins is None or i < ins else ("+" if i == ins else i - 1)
            r.append(f'<rect x="{x0 + i * w}" y="{y}" width="{w - 3}" height="20" rx="2" fill="{fill}" stroke="var(--line)"/><text class="small" x="{x0 + i * w + (w - 3) / 2}" y="{y + 14}" text-anchor="middle" font-size="9">{lab}</text>')
        for c in cuts: r.append(f'<line x1="{x0 + c * w - 2}" y1="{y - 6}" x2="{x0 + c * w - 2}" y2="{y + 26}" stroke="var(--accent)" stroke-width="3"/>')
        return "".join(r)
    med = lambda a, b: (a + b) // 2
    def medcuts(a, b, d=0):
        if b - a < 4 or d > 2: return []
        m = med(a, b); return [m] + medcuts(a, m, d + 1) + medcuts(m, b, d + 1)
    def lvcut(a, b, L, d=0):
        if b - a < 4 or d > 2: return []
        lo, hi = a + (b - a) // 3, b - (b - a) // 3
        g = max(range(lo, hi), key=lambda i: (L[i - 1] if 0 < i <= len(L) else -1, i))
        return [g] + lvcut(a, g, L, d + 1) + lvcut(g, b, L, d + 1)
    L2 = LV[:5] + [0] + LV[5:]   # (an element inserted at 5: a new gap of level 0)
    out.append(row(40, "by the middle index", medcuts(0, n), n))
    out.append(row(78, "… one inserted at 5", medcuts(0, n + 1), n + 1, ins=5))
    out.append(row(140, "by the highest gap", lvcut(0, n, LV), n))
    out.append(row(178, "… one inserted at 5", lvcut(0, n + 1, L2), n + 1, ins=5))
    return (f'<svg class="fig" viewBox="0 0 {x0 + (n + 1) * w + 20} 230" role="img" aria-label="Splitting for mergeSort: by the middle index, an insertion moves every cut to its right; by the highest gap in the middle third, the cuts stay">'
            f'<text class="small" x="8" y="18">mergeSort’s cuts, three rounds deep (blue), before and after one insertion (orange, +); each box numbered as before the insertion</text>'
            + "".join(out) + "</svg>")
FIG2 = fig2()

pre = lambda code, lang="js": f'<pre class="code" data-lang="{lang}">{E(code)}</pre>'
SEQ = '''// a sequence, as a tree whose leaves are arrays (hazel-jit's runtime; in Hazel, a builtin type Seq(T))
type Seq<T> =
  | { leaf: T[] }                                   // a run of elements whose gaps are all below the threshold
  | { gap: number, level: number, size: number,     // a gap at or above it: its level, and the size beneath
      left: Seq<T>, right: Seq<T> }
// at(i): down by the sizes, then an index into a leaf: O(log n) nodes, then O(1)
// split(i), concat(a, b): along one path each, the levels fixing the shape: O(log n) nodes, and a leaf copied at the cut'''
SPLIT = '''// mergeSort with the balanced split: a cut at the highest gap in the middle third, so each side holds a third at least
sort(t) = if size(t) <= LEAF then sortArray(leaf(t))
          else let g = highestGap(t, size(t) / 3, 2 * size(t) / 3)   // content's choice: the same gap after an edit elsewhere
               let (l, r) = splitAt(t, g)                              // named by g's own name, not by a position
               merge(sort(l), sort(r))'''

TITLE = "Sequences for Hazel, after Fumola’s Level Trees"
DESC = "Sequences for Hazel"
sys.path.insert(0, os.path.join(ROOT, "tools")); import blurbs as BLURBS; DESC = BLURBS.get("085") or DESC

body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 085 · sequences · 2026-12-07, revised {updated} MST · <span class="wip">work in progress</span> · after report 084</p>
<h1>{TITLE}</h1>
<p class="sub">Matthew, 2026-12-07: “I’m thinking about a way to offer sequences in Hazel (and Hazel JIT) that work at large scale, support efficient random access of elements, and splits/merges, all in sublinear time. I’m also wondering where we got stuck in Fumola, and what those limitations (or temp challenges) mean for using level trees for Hazel.” His questions, first answers, and the digging that would settle each (^ticket(990)). Earlier work this builds on: Fumola’s <code>collections/levelTree.fumola</code> and its mergeSort naming study (fumola#92), and the Seq prototype of ^report(54) (^ticket(846)).</p>
<p><b>In short: level trees fit Hazel’s sequences if we keep what made them work in Fumola, a shape fixed by the contents, and change three things: arrays at the leaves below a level threshold, levels hashed from the elements themselves with a little context, and, for mergeSort, a split at the highest gap in the middle third rather than at the tree’s root or the middle index.</b> Fumola got stuck on two things that are one thing: a level tree’s root split is as uneven as the draw makes it, and its lazy mergeSort follows the tree, so the merges near the root are both the largest and the most disturbed by an edit there. The balanced split Matthew proposes fixes the first by construction; whether it fixes the second depends on how the split chooses its cut, and a cut chosen by index would make things worse.</p>

<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#stuck">Where Fumola got stuck</a>: uneven root splits, and a merge network that follows them.</li>
<li><a href="#arrays">Arrays at the leaves</a>: a threshold on the levels; content-defined chunks.</li>
<li><a href="#levels">Levels without symbols</a>: from the elements, with a little context; duplicates; or from a generator.</li>
<li><a href="#ops">Random access, split and concat in sublinear time</a>.</li>
<li><a href="#transfer">What else transfers to Hazel and hazel-jit</a>.</li>
<li><a href="#mergesort">mergeSort with a balanced split</a>: Matthew’s new idea, its naming and its stability.</li>
<li><a href="#run">Experiment 1, run</a>: the split’s stability, measured.</li>
<li><a href="#digging">More digging</a>: the experiments, in order.</li>
<li><a href="#method">How this was made</a>.</li>
</ol>

<h2 id="stuck">1. Where Fumola got stuck</h2>
<p><b>Two limits, one cause: the tree’s shape is a single draw, so its root split can be very uneven, and the lazy mergeSort’s merge network is that tree, so an edit near the root disturbs the largest merges.</b></p>
<ul>
<li><b>Uneven splits.</b> A level tree is a treap over the gaps between elements: the gap with the highest level is the root, and so on down. Its depth is logarithmic in expectation, but its root split is uniform: one side may hold 2 elements and the other 126. Measured at seed 10 (2026-09-09): with positional symbols the root split was 2:62, 2:126 and 2:254 for 64, 128 and 256 elements; with symbols carrying entropy, the root sat at position 84 for every size from 128 up, so the split grew more lopsided as the sequence grew. In Fumola the levels come from the symbols (<code>Prim.symbolLevel</code>), deterministically, so a bad draw is permanent: there is no averaging over draws, only one.</li>
<li><b>An unstable top.</b> The lazy mergeSort sorts each subtree and merges the two, so its merge network is the level tree. The top merge does work in proportion to its smaller side, and an edit that changes the gaps near the root reshapes the top merges, which carry the most elements. Three namings were tried (fumola#92): <code>#inductive</code> (by the tree node), <code>#pathwise</code> (by its address) and <code>#cartesian</code> (by the pair of cells compared). For one removal at 1,000 elements, inductive left 1,741 nodes unmatched, cartesian 831, pathwise four to five times inductive at the root; removals at the leaves cost the same under all three. None reached sublinear change for edits near the root. As Matthew recalls, eager variants did not remove the instability either.</li>
<li><b>Where that left it.</b> Matthew’s judgement then (2026-09-09): “we need an alternative to these levelTrees for mergeSort to have a hope”, pointing to rake-and-compress contraction (balanced by construction) and to naming each merge by what it covers rather than where it sits. Those numbers were a specification for Fumola’s repair (its issue #22), not measurements of it.</li>
</ul>

<h2 id="arrays">2. Arrays at the leaves</h2>
<p><b>Yes: cut the level tree at a threshold k, so that only the gaps of level k or more are nodes, and each run of elements between them is one array.</b> The cut points are chosen by the contents, as the shape is, so the structure stays a function of the sequence and not of its history: this is content-defined chunking, as rsync and Merkle search trees (Prolly trees, in Noms and Dolt) use it. With levels drawn as Fumola’s are (each level up half as likely), the arrays hold about 2<sup>k</sup> elements on average and the tree has about n / 2<sup>k</sup> nodes, so the pointers’ overhead falls by that factor: at k = 5, about 32 elements an array and one node per 32.</p>
<figure class="fig">{FIG1}
<figcaption>Figure 1. A level tree cut at a threshold, with made-up levels: the gaps at or above it are the tree, each run below it one array. An edit inside a run changes that array only, unless the new gap’s level reaches the threshold, which splits the run there.</figcaption></figure>
<ul>
<li><b>An edit stays local.</b> Inserting an element copies its array (about 2<sup>k</sup> elements) and, if the new gap reaches the threshold, splits it in two; removing one may join two arrays. Above the arrays the tree changes as a level tree does, along one path.</li>
<li><b>The cost to watch: very long runs.</b> A run’s length is geometric, so some arrays are several times 2<sup>k</sup>, rarely much more; a cap that cuts a run at a fixed length would bring history back in (the cut would depend on where the run began). Better to let the levels decide and measure the tail.</li>
<li><b>How our Seq prototype differs.</b> ^ticket(846)’s Seq has array views at its leaves but chooses where one leaf ends by what fits (“a small leaf goes into the edge leaf when both fit in 32”), which depends on the edits’ order: fast, but not reusable across rebuilds. The threshold makes its leaves content-defined.</li>
</ul>
{pre(SEQ)}

<h2 id="levels">3. Levels without symbols</h2>
<p><b>Hazel has no symbols, but it has hashes of values: a gap’s level can be the hash of the elements on either side of it, a few of them, which keeps the shape a function of the contents and an edit’s effect local.</b></p>
<ul>
<li><b>From the elements.</b> Hazel’s values have structural hashes already (the Merkle hashes of #2673 and #2661). A gap’s level from a hash of the element after it alone fails on repeats: a run of equal elements gets equal levels, and equal levels make a spine, the same pathology as Fumola’s positional symbols. A hash of a small window (say the w elements ending at the gap) fixes ordinary repeats, and an edit then changes the levels of the next w gaps only.</li>
<li><b>Runs of identical windows.</b> A sequence of a thousand zeros still gives identical windows. One remedy: within a run of identical windows, mix in the position counted from the run’s start, which is also content-determined (it changes only when the run changes). Another: accept a spine there, but keep runs in arrays (section 2), where a spine costs nothing because there are no nodes.</li>
<li><b>From a generator.</b> Levels from a counter’s hash or a random draw, as ^ticket(846)’s prototype does, are balanced in expectation and cheap, but two equal sequences built differently get different shapes, so a cached result for one is no use for the other. Matthew’s wish, a generator determined by the elements, is the windowed hash above: it is a generator seeded by the content.</li>
</ul>

<h2 id="ops">4. Random access, split and concat in sublinear time</h2>
<p><b>With each node caching the size beneath it, finding the i-th element is a walk down one path, and split and concat each touch one path; with arrays at the leaves, each also copies at most the array where it cuts.</b></p>
<ul>
<li><b>at(i):</b> down by the sizes, O(depth) nodes, then an index into an array. Depth is logarithmic in expectation, and section 6’s balanced choice would make it logarithmic always.</li>
<li><b>split(i):</b> a treap’s split, along the path to i, rebuilding that path’s nodes; the levels fix the result’s shape, so no rotation is needed. The array at i is cut in two (copied, or shared as two views of one array, as the prototype does).</li>
<li><b>concat(a, b):</b> Pugh and Teitelbaum’s append (already written in levelTree.fumola, Figure 5.3 of their paper), which walks the right spine of a and the left spine of b, comparing levels; the new gap’s level is that of the windows across the join.</li>
<li><b>Measured so far</b> (^ticket(846), JavaScript, laptop): insert anywhere 0.7 to 1.7 µs from a thousand to a million elements (a copied array, 13 ms at a million), append 0.3 µs, get 0.5 µs (an array, 40 ns), a full walk at a million 3.3 ms (an array, 0.64).</li>
</ul>

<h2 id="transfer">5. What else transfers to Hazel and hazel-jit</h2>
<p><b>Most of Fumola’s level-tree work transfers as it is: the content-determined shape, the append and merge algorithms, demand-driven subtrees, the namings as reuse experiments, and the tools that measure what an edit changes.</b></p>
<ul>
<li><b>Names become hashes.</b> Fumola names a thunk by a symbol; Hazel’s incremental evaluator recognizes an unchanged expression by its hash (#2673). A subtree’s hash, made from its children’s, is its name: equal subsequences share one.</li>
<li><b>The algorithms.</b> append, merge (the union of two treaps in the order their levels ask), fromList, the metrics (depth, root split) and the scene drawings, all in levelTree.fumola.</li>
<li><b>Demand.</b> Fumola’s lazy subtrees (a thunk per subtree, forced as needed) map to Hazel’s lazy forms where it has them, and in hazel-jit to a leaf array made when first read.</li>
<li><b>The experiments.</b> The three namings and the two-run node diff (one edit, count what is unmatched) are a ready instrument for any new structure: run them on the threshold tree and on section 6’s split.</li>
<li><b>In hazel-jit.</b> Lists are already cells ending in array segments, so a page’s array crosses with no copy (^report(54)). A Seq would generalize the segment into a tree of segments: a page’s array is a Seq of one leaf, still with no copy.</li>
</ul>

<h2 id="mergesort">6. mergeSort with a balanced split</h2>
<p><b>Matthew’s idea, split the level tree into two halves of about equal size before recurring, does give a balanced merge network; whether it is stable depends entirely on where the cut is chosen. Cut at the middle index and one insertion moves every cut to its right, so nearly every subproblem changes; cut at the highest-level gap in the middle third and the cuts are the contents’ choice, so an edit moves only the cuts near it.</b></p>
<figure class="fig">{FIG2}
<figcaption>Figure 2. Three rounds of cuts before and after one insertion at position 5. By the middle index (top two rows), every cut to the right of the insertion moves by one, so every subproblem there gains one element and loses another. By the highest gap in the middle third of each subproblem (bottom two rows), the cuts stay on the same gaps unless the insertion lands near one. Made-up levels, those of Figure 1.</figcaption></figure>
<ul>
<li><b>Balanced, by construction.</b> A cut in the middle third leaves each side with a third or more, so the depth is at most log<sub>3/2</sub> n, about 1.7 log<sub>2</sub> n, always, not in expectation; and the merges at each depth are of similar sizes. This is the balance Fumola lacked, without rake-and-compress.</li>
<li><b>Stable, if the cut is a gap’s own choice.</b> An insertion changes its own subproblem at each depth (one per level of recursion, O(log n) in all) and moves a cut only if it lands in that subproblem’s middle third and outranks its highest gap, or if the third’s ends, which move with the size, pass over the highest gap. The second is rare when levels are spread; measuring how rare is the first experiment.</li>
<li><b>Naming the split path.</b> Name each split by its cut gap’s own name (in Fumola its symbol; in Hazel the hash of the window at it), and each sort and merge by the split it belongs to and its side. That is content-based, like <code>#cartesian</code>, and unlike <code>#pathwise</code> it survives shape changes elsewhere. The calling context (which strategy, which round) can be added as a tag, but should not be the name’s only part.</li>
<li><b>The root, then.</b> With these cuts the top merge is not special: an edit near the old tree’s root changes one subproblem per depth like any other edit. The merges along that path still produce new streams after the edit’s position (merge is a stream, and its suffix changes), so the cost of one edit is the sum, over its O(log n) subproblems, of what each merge must redo past the change; with lazy merges forced only as far as demanded, that may be sublinear, and with full demand it is O(n) in the worst case, as any sorted output is. Measuring it is the second experiment.</li>
<li><b>Arrays at the bottom.</b> Below the leaf size, sort the array in place (a Fumola builtin, as Matthew suggests, or JavaScript’s own sort in hazel-jit), and name the sorted array by the leaf’s hash.</li>
</ul>
{pre(SPLIT)}

<h2 id="run">6½. Experiment 1, run: the split’s stability</h2>
<p><b>Cut by the highest gap in the middle third, one insertion changes about 10 to 14 of mergeSort’s subproblems at 1,000 to 10,000 elements, and the merging to redo stays at about twice the input; cut by the middle index, it changes about 2,000 at 10,000 elements, growing with n; today’s level-tree recursion changes few subproblems, but they are deep and uneven, so its redone merging grows with n (2.9 to 4.0 times the input).</b></p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">rule</th><th>depth, 1,000</th><th>changed, 1,000</th><th>work, 1,000</th><th>depth, 10,000</th><th>changed, 10,000</th><th>work, 10,000</th></tr></thead><tbody><tr><td class="l">tree (the highest gap)</td><td>20</td><td>12.1</td><td>2.9</td><td>33</td><td>17.9</td><td>4.0</td></tr><tr><td class="l">median (the middle index)</td><td>7</td><td>122</td><td>4.9</td><td>11</td><td>2041</td><td>7.1</td></tr><tr><td class="l">third (the highest gap in the middle third)</td><td>11</td><td>9.9</td><td>2.1</td><td>15</td><td>13.6</td><td>2.0</td></tr></tbody></table></div>
<p class="note">One random insertion, 200 of them, mean; “changed” is the subproblems after the edit that were not there before (a run of elements, known by its first and last element and its length), “work” the sum of their lengths over n, the merging redone if every unchanged subproblem’s result is reused. Leaves of 8 or fewer. Removals at random gave the same picture; at the root’s gap, the middle third changed 17 to 41 subproblems at 10,000 (work 1.95 to 2.09), the tree 4 to 13 (1.03 to 2.36), the middle index 132 to 3,841. With levels from two elements around each gap, the same at 1,000. A model of the rules in JavaScript (085/drivers/split-stability.mjs), levels hashed as Fumola’s are distributed, ties to the rightmost gap as levelTree.fumola breaks them; not yet Fumola itself.</p>
<ul>
<li><b>What it settles.</b> The balanced split must be cut by the contents: by position it is the least stable of the three. Cut by the highest gap in the middle third, it is the most stable and the shallowest, and its redone merging is the geometric sum of one path, about 2n, whatever n is.</li>
<li><b>What it leaves.</b> About 2n of merging per edit is still linear: each changed subproblem re-merges its two sorted halves in full. Getting below it means reusing the unchanged parts of a merge’s output stream, which is what Fumola’s namings (<code>#cartesian</code> above all) were for; that is experiment 2, now on a balanced network.</li>
</ul>

<h2 id="digging">7. More digging</h2>
<p><b>Six experiments, the first three in Fumola with the tools it has, the last three toward Hazel.</b></p>
<ol>
<li><b>The split’s stability</b> (run in a JavaScript model, section 6½; next in Fumola itself). In levelTree.fumola, a <code>splitBalanced</code> by the highest gap in the middle third, and one by the middle index; for one insertion or removal at each position (root-adjacent and leaf), count the subproblems whose element set changes, n from 100 to 10,000. Expected: O(log n) for the gap’s choice, O(n) for the index.</li>
<li><b>mergeSort with it.</b> The three namings plus the split’s, with the two-run node diff of fumola#92: unmatched nodes for root-adjacent edits, against the 1,741 (inductive) and 831 (cartesian) at n = 1,000.</li>
<li><b>Levels from windows.</b> In Fumola without symbols: levels hashed from windows of w = 1, 2, 4 elements, on random data, sorted data and runs of repeats; root splits, depth, and how many levels an edit changes.</li>
<li><b>The threshold tree.</b> Extend ^ticket(846)’s JavaScript Seq with content-defined leaves (threshold k from 3 to 7): node count, leaf-length tail, insert, split, concat and walk times from a thousand to a million, against the prototype’s fit-in-32 leaves and against Immutable.js and @funkia/list (installed in November, not yet timed).</li>
<li><b>Seq in Hazel.</b> A builtin type <code>Seq(T)</code> and its operations (at, split, concat, fromList, toList, sort), the interpreter’s value, and hazel-jit’s runtime; the page boundary as segments have it.</li>
<li><b>Seq under Hazel’s incremental evaluator.</b> Whether equal subtrees are recognized by their hashes across edits, and how much of a sort is reused.</li>
</ol>

<h2 id="method">8. How this was made</h2>
<ul>
<li><b>Fumola’s state</b>: <code>fumola/collections/levelTree.fumola</code> at Fumola’s main (cb2bcf5), its header and <code>lazyMergeSort</code>’s three namings; the measurements of 2026-09-08 and 2026-09-09 (seed 10, one removal, two-run node diff; root splits by size), kept in this work’s notes.</li>
<li><b>The Seq prototype</b>: ^report(54) #seq and ^ticket(846) (2026-11-24, JavaScript, laptop).</li>
<li><b>The figures</b> are illustrations with made-up levels, drawn by <code>085/gen085.py</code>; Figure 2’s cuts are computed from those levels by the two rules the text describes.</li>
<li><b>Not yet run</b>: every claim in sections 2, 3 and 6 about stability and cost is an expectation from the structure, to be checked by section 7’s experiments.</li>
</ul>
</main></body>'''

EXTRA = """
  pre.code { overflow-x: auto; font-size: 0.82em; }
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(DESC)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body)
STY = ("<style>.bg { fill: #ffffff; } .t { font: 700 15px system-ui, sans-serif; fill: #1f2328; } .m { font: 9px system-ui, sans-serif; fill: #5b6470; } .hi { stroke: #2563eb; } .lo { stroke: #9aa3ad; } .ar { fill: none; stroke: #16a34a; }"
       " @media (prefers-color-scheme: dark) { .bg { fill: #16181d; } .t { fill: #e8e6e3; } .m { fill: #a2a9b3; } .hi { stroke: #60a5fa; } .lo { stroke: #5b6470; } .ar { stroke: #4ade80; } }</style>")
bars = "".join(f'<line class="{"hi" if lv >= K else "lo"}" x1="{20 + g * 12}" y1="150" x2="{20 + g * 12}" y2="{150 - 10 - lv * 18}" stroke-width="{3 if lv >= K else 1.5}"/>' for g, lv in enumerate(LV))
thumb = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200">{STY}<rect class="bg" width="320" height="200"/>'
         f'<text class="t" x="16" y="28">Sequences for Hazel</text><text class="m" x="16" y="44">level trees with arrays at the leaves</text>{bars}'
         f'<path class="ar" d="M16 160 v6 h300 v-6" stroke-width="2"/></svg>\n')
open(os.path.join(HERE, "img", "thumb.svg"), "w").write(thumb)
json.dump({"title": TITLE, "blurb": DESC, "files": ["gen085.py", "drivers/split-stability.mjs"]}, open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 085/index.html;", updated)
