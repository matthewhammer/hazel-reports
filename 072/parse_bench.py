#!/usr/bin/env python3
"""^report(72): hazeljs-examples bench/floats job logs -> data/bench-floats.json.

Each game's job prints, for each round and each version of the rules (ints, floats):
  == <game>, <ints|floats>, round <n>
  exit <code>
  run, <what>: interpreted 1234 ms (77 us a call); jit 4.053 ms (6.75 us a call); jit, fresh copies 11 ms (...);
     compiled 8.206 ms (...); plain JS 0.793 ms (...)
a way that differs from compiled.js's answers ends "(DIFFERS)"; one that threw is "<way> error: <message>".

  python3 072/parse_bench.py <log> <out.json>"""
import json, math, re, sys, collections

WAY = r"(interpreted|jit, fresh copies|jit|compiled|plain JS)"
log = open(sys.argv[1], encoding="utf-8", errors="replace").read().splitlines()
cur = None; runs = collections.defaultdict(lambda: collections.defaultdict(list)); exits = []; what = {}
for line in log:
    line = re.sub(r"^(?:[^\t]*\t[^\t]*\t)?﻿?[0-9TZ:.-]+ ", "", line)
    if "grep -E" in line or "echo" in line[:12]: continue
    m = re.match(r"== ([\w-]+), (ints|floats), round (\d)", line)
    if m: cur = (m.group(1), m.group(2)); continue
    m = re.match(r"exit (\d+)", line)
    if m and cur: exits.append((cur[0], cur[1], int(m.group(1)))); continue
    if line.startswith("run, ") and cur:
        head = re.split(r": (?=interpreted |jit |compiled |plain JS )", line, maxsplit=1)
        what[cur[0]] = head[0][5:]
        rest = head[1] if len(head) > 1 else ""
        row = {}
        for w in re.finditer(WAY + r" ([\d.]+) ms \(([\d.]+) us a call\)( \(DIFFERS\))?", rest):
            row[w.group(1)] = {"ms": float(w.group(2)), "us": float(w.group(3)), "same": not w.group(4)}
        for w in re.finditer(WAY + r" error: ([^;]*)", rest):
            row[w.group(1)] = {"error": w.group(2)[:200]}
        runs[cur[0]][cur[1]].append(row)

def mean(xs): return sum(xs) / len(xs) if xs else None
out = {"games": {}, "exits_nonzero": [e for e in exits if e[2] != 0]}
for g, by in sorted(runs.items()):
    G = {"what": what.get(g, "")}
    for nums, rows in by.items():
        ways = {}
        for w in ["interpreted", "jit", "jit, fresh copies", "compiled", "plain JS"]:
            ok = [r[w] for r in rows if w in r and "ms" in r[w]]
            errs = [r[w]["error"] for r in rows if w in r and "error" in r[w]]
            if ok or errs:
                ways[w] = {"ms": mean([x["ms"] for x in ok]), "us": mean([x["us"] for x in ok]), "rounds": len(ok),
                           "same": all(x["same"] for x in ok) if ok else None, "errors": errs[:2]}
        G[nums] = ways
    out["games"][g] = G
gm = lambda xs: math.exp(sum(math.log(x) for x in xs) / len(xs)) if xs else None
def ratio(g, a, wa, b, wb):
    try: return out["games"][g][b][wb]["ms"] / out["games"][g][a][wa]["ms"]
    except (KeyError, TypeError, ZeroDivisionError): return None
R = {}
for name, args in {"jit_float_over_int": ("ints", "jit", "floats", "jit"), "interp_float_over_int": ("ints", "interpreted", "floats", "interpreted"),
                   "jit_float_over_js": ("floats", "plain JS", "floats", "jit"), "jit_int_over_js": ("ints", "plain JS", "ints", "jit"),
                   "interp_float_over_jit_float": ("floats", "jit", "floats", "interpreted"), "interp_int_over_jit_int": ("ints", "jit", "ints", "interpreted"),
                   "fresh_float_over_jit_float": ("floats", "jit", "floats", "jit, fresh copies")}.items():
    vals = {g: ratio(g, *args) for g in out["games"]}
    R[name] = {"by_game": vals, "gm": gm([v for v in vals.values() if v])}
out["ratios"] = R
json.dump(out, open(sys.argv[2], "w"), indent=1)
for g, G in out["games"].items():
    f = G.get("floats", {}); i = G.get("ints", {})
    s = lambda d, w: f"{d[w]['ms']:.3f}" if w in d and d[w].get("ms") is not None else ("ERR" if w in d else "-")
    print(f"{g:18} ints: interp {s(i,'interpreted'):>10} jit {s(i,'jit'):>8} | floats: interp {s(f,'interpreted'):>10} jit {s(f,'jit'):>8} js {s(f,'plain JS'):>7} | same F jit {f.get('jit',{}).get('same')} interp {f.get('interpreted',{}).get('same')}")
for k, v in R.items(): print(k, None if v["gm"] is None else round(v["gm"], 3))
print("nonzero exits:", out["exits_nonzero"])
