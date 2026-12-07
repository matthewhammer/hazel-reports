// ^report(85) experiment 1 (^ticket(990); Matthew, 2026-12-07: "Yes, run it"): how many of mergeSort's subproblems an edit changes,
// under three ways to cut a run of elements in two, recursing down to leaves of LEAF elements or fewer:
//   tree    the highest-level gap (ties: the rightmost), as Fumola's level tree is shaped and its lazy mergeSort recurs today;
//   median  the middle index (Matthew's balanced split, cut by position);
//   third   the highest-level gap within the middle third (the balanced split, cut by the contents).
// A gap's level is the level of the element after it, as in fumola/collections/levelTree.fumola, drawn geometrically (each level up
// half as likely) from a hash of the element's name; with WINDOW=2, from a hash of the two elements around the gap.
// One edit at a time: an insertion (a new element) or a removal, at the root's gap ("root": the highest gap of the whole sequence,
// where Fumola's top merges sit) or at a random place ("random"). A subproblem is a run of elements, known by its first and last
// element and its length; "changed" counts the subproblems after the edit that were not there before (each a sort and a merge to
// redo), and "work" sums their lengths over n (the merging redone, as a multiple of the input).
//   node split-stability.mjs [n ...]          (env LEAF=8, EDITS=200, WINDOW=1, SEED=10)
const LEAF = +(process.env.LEAF || 8), EDITS = +(process.env.EDITS || 200), WINDOW = +(process.env.WINDOW || 1), SEED = +(process.env.SEED || 10);
const NS = process.argv.slice(2).map(Number); if (!NS.length) NS.push(100, 1000, 10000);
const hash = s => { let h = 2166136261 ^ SEED; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
  h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d); h ^= h >>> 12; h = Math.imul(h, 0x297a2d39); h ^= h >>> 15; return h >>> 0; };
const geo = h => { let l = 0; while (l < 31 && (h & 1)) { l++; h >>>= 1; } return l; };   // (level k with chance 2^-(k+1))
let rngState = SEED * 7919 + 1; const rnd = () => (rngState = (rngState * 16807) % 2147483647) / 2147483647;
const levelsOf = els => els.map((e, i) => i === 0 ? -1 : geo(hash(WINDOW >= 2 ? els[i - 1] + "|" + e : e)));   // (gap i: before element i)
const highest = (lv, lo, hi) => { let g = -1, best = -2; for (let i = lo; i < hi; i++) if (lv[i] >= best) { best = lv[i]; g = i; } return g; };   // (ties: the rightmost)
const win = (lv, a, b, k) => { const t = Math.floor((b - a) / k), lo = Math.max(a + 1, a + t), hi = Math.min(b - 1, b - t); return lo <= hi ? highest(lv, lo, hi + 1) : (a + b) >> 1; };
const CUT = {
  tree: (lv, a, b) => highest(lv, a + 1, b),
  median: (lv, a, b) => (a + b) >> 1,
  quarter: (lv, a, b) => win(lv, a, b, 4), fifth: (lv, a, b) => win(lv, a, b, 5),
  // (the tree's own split, unless it leaves a side under an eighth; then the middle third)
  keep: (lv, a, b) => { const g = highest(lv, a + 1, b), n = b - a; return (g - a) * 8 >= n && (b - g) * 8 >= n ? g : CUT.third(lv, a, b); },
  third: (lv, a, b) => { const t = Math.floor((b - a) / 3), lo = Math.max(a + 1, a + t), hi = Math.min(b - 1, b - t); return lo <= hi ? highest(lv, lo, hi + 1) : (a + b) >> 1; },
};
// every subproblem of the recursion: "first|last|length", and the depth
const subproblems = (els, rule) => { const lv = levelsOf(els), out = new Map(); let depth = 0;
  const go = (a, b, d) => { depth = Math.max(depth, d); out.set(els[a] + "|" + els[b - 1] + "|" + (b - a), b - a); if (b - a <= LEAF) return;
    let c = CUT[rule](lv, a, b); if (c <= a || c >= b) c = (a + b) >> 1; go(a, c, d + 1); go(c, b, d + 1); };
  go(0, els.length, 0); return { set: out, depth }; };
const changed = (before, after) => { let k = 0, w = 0; for (const [key, len] of after) if (!before.has(key)) { k++; w += len; } return [k, w]; };
const fmt = x => x < 10 ? x.toFixed(2) : x < 100 ? x.toFixed(1) : String(Math.round(x));
console.log(`split stability: leaves of ${LEAF} or fewer, ${EDITS} random edits of each kind, levels by ${WINDOW >= 2 ? "two elements around each gap" : "the element after each gap"}, seed ${SEED}`);
console.log("n       rule    depth  | insert at root: changed work | remove at root: changed work | insert random: mean max work | remove random: mean max work");
for (const n of NS) {
  const els = Array.from({ length: n }, (_, i) => "e" + i), lv0 = levelsOf(els), root = highest(lv0, 1, n);
  for (const rule of (process.env.RULES || "tree,median,third").split(",")) {
    const base = subproblems(els, rule), row = [`${String(n).padEnd(7)} ${rule.padEnd(7)} ${String(base.depth).padStart(5)}  |`];
    const edit = (kind, p) => { const e2 = els.slice(); if (kind === "insert") e2.splice(p, 0, "new" + p); else e2.splice(p, 1); return changed(base.set, subproblems(e2, rule).set); };
    for (const kind of ["insert", "remove"]) { const [k, w] = edit(kind, root); row.push(` ${String(k).padStart(14)} ${fmt(w / n).padStart(4)} |`); }
    for (const kind of ["insert", "remove"]) { rngState = SEED * 7919 + (kind === "insert" ? 1 : 2); let sk = 0, mk = 0, sw = 0;
      for (let e = 0; e < EDITS; e++) { const p = 1 + Math.floor(rnd() * (n - 2)); const [k, w] = edit(kind, p); sk += k; mk = Math.max(mk, k); sw += w; }
      row.push(` ${fmt(sk / EDITS).padStart(13)} ${String(mk).padStart(4)} ${fmt(sw / EDITS / n).padStart(4)} |`); }
    console.log(row.join("")); } }
