"""^report(88)'s numbers, from the report-88 sweep (088/data/report88-<cmp>-<shape>.jsonl; Adapton/fumola tools/report87-data.py
with SWEEP_GEN=cmp-sweep.py). One row per (comparator, shape, size, K, mode, round); a row's repair_us lists 31 repairs (the
root and 30 removals), stream_us the same repairs forced to the output tree only. Rust's sort_by rows (rust: sort_by) carry
the comparator and the target, native or wasm. Medians: over a round's repairs, then over rounds."""
import glob, json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
CMPS = ["nat", "record", "point", "seq16", "seq128"]
CMP_NAME = {"nat": "whole numbers", "record": "records, field by field", "point": "points, by distance", "seq16": "sequences, 12-long prefix", "seq128": "sequences, 124-long prefix"}
SHAPES = ["tree", "balanced"]

def med(v):
    v = sorted(x for x in v if x is not None)
    if not v: return None
    m = len(v) // 2
    return v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2

ROWS, RUST = [], []
for f in sorted(glob.glob(os.path.join(HERE, "data", "report88-*.jsonl"))):
    shape = "balanced" if f.endswith("-balanced.jsonl") else "tree"
    for line in open(f):
        line = line.strip()
        if not line.startswith("{"): continue
        try: r = json.loads(line)
        except ValueError: continue
        if "meta" in r: continue
        if r.get("rust") == "sort_by": RUST.append(r); continue
        if "n" in r and "mode" in r:
            r.setdefault("shape", shape); ROWS.append(r)

def have(cmp, shape=None):
    return any(r.get("cmp") == cmp and (shape is None or r["shape"] == shape) and r.get("ok") for r in ROWS)
CMPS_IN = [c for c in CMPS if have(c)]
SIZES = sorted({r["n"] for r in ROWS})
WRONG = sum(1 for r in ROWS if r.get("wrong"))

def cell(cmp, shape, n, k, mode="compiled"):
    """medians for one configuration, or None"""
    rs = [r for r in ROWS if r.get("cmp") == cmp and r["shape"] == shape and r["n"] == n and r["K"] == k and r["mode"] == mode and r.get("ok")]
    if not rs: return None
    rep = med([med(r["repair_us"]) for r in rs]) / 1e3
    stream = med([med(r["stream_us"]) for r in rs]) / 1e3
    plain = med([r.get("plain") for r in rs]) / 1e3
    build = med([r.get("build") for r in rs]) / 1e3
    rss = max((r.get("rss_kb") or 0) for r in rs) / 1024
    one = rs[0]
    return {"repair": rep, "stream": stream, "plain": plain, "build": build, "rss": rss, "rounds": len(rs),
            "leaves": one.get("leaves"), "depth": one.get("depth"), "root_left": one.get("root_left"), "nodes": one.get("nodes"), "chunks": one.get("chunks")}

def rust(cmp, n, target):
    return med([r["ms"] for r in RUST if r.get("cmp") == cmp and r["n"] == n and r["target"] == target and r.get("ms") is not None])

def levels(cmp, shape, n, mode="compiled"):
    return sorted({r["K"] for r in ROWS if r.get("cmp") == cmp and r["shape"] == shape and r["n"] == n and r["mode"] == mode and r.get("ok")})

def cross(c, base):
    """edits until the first run plus a repair per edit costs less than `base` per edit (base again each edit, from scratch)"""
    if c is None or base is None: return None
    if base <= c["repair"]: return None
    return max(0, math.ceil((c["build"] - base) / (base - c["repair"])))

def best(cmp, shape, n, key, mode="compiled"):
    """the level minimizing key(cell), and its cell"""
    cands = [(k, cell(cmp, shape, n, k, mode)) for k in levels(cmp, shape, n, mode)]
    cands = [(k, c) for k, c in cands if c is not None and key(c) is not None]
    if not cands: return None, None
    return min(cands, key=lambda kc: key(kc[1]))
