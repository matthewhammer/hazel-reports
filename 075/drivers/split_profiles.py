#!/usr/bin/env python3
"""^report(75): the sky-frames job's CPU profiles, each sample's self time put to the script it is in, and in the compiled sky to
the Hazel function it is in (the innermost let ... = $R.fn(...) of the compiled source enclosing the sample's column, named by the
binding the compiled code gives it after: name$N = let$M). Reads the job's artifact folder (result.json, profiles/*.cpuprofile,
profiles/sky-compiled-<scriptId>.js); writes data/profile-split.json.
  python3 drivers/split_profiles.py <artifact folder> <out.json>"""
import json, os, re, sys
ART, OUT = sys.argv[1], sys.argv[2]
R = json.load(open(os.path.join(ART, "result.json")))
heads = {str(h["id"]): h for h in R.get("evalScripts", []) if "id" in h}
src = {}
for fn in os.listdir(os.path.join(ART, "profiles")):
    m = re.match(r"sky-compiled-(\d+)\.js$", fn)
    if m: src[m.group(1)] = open(os.path.join(ART, "profiles", fn), encoding="utf-8").read()

def ranges(s):
    """each $R.fn( ... ) call: (start, end, name), name from the binding that follows it"""
    out = []
    for m in re.finditer(r"(let\$\d+) = \$R\.fn\(", s):
        i, depth, q = m.end(), 1, None
        while i < len(s) and depth:
            c = s[i]
            if q:
                if c == "\\": i += 1
                elif c == q: q = None
            elif c in "\"'`": q = c
            elif c in "([{": depth += 1
            elif c in ")]}": depth -= 1
            i += 1
        nm = re.match(r"\s*,\s*([A-Za-z_][\w]*)\$\d+ = " + re.escape(m.group(1)) + r"\b", s[i:i + 200])
        out.append((m.start(), i, nm.group(1) if nm else m.group(1)))
    return out
RANGES = {k: ranges(v) for k, v in src.items()}
LINES = {k: [0] + [i + 1 for i, c in enumerate(v) if c == "\n"] for k, v in src.items()}
def fn_of(sid, line, col):
    if sid not in RANGES: return "?"
    off = LINES[sid][line] + col if line < len(LINES[sid]) else col
    best = None
    for a, b, n in RANGES[sid]:
        if a <= off < b and (best is None or a > best[0]): best = (a, b, n)
    return best[2] if best else "(the module's top)"

def kind(cf):
    n = cf["functionName"]
    if n == "(garbage collector)": return "collector"
    if n == "(idle)": return "idle"
    if n in ("(program)", "(root)"): return "the browser (program)"
    u = cf.get("url") or ""
    if "world/app.js" in u: return "the page (world/app.js)"
    if "hazel-lib" in u: return "Hazel's library (hazel-lib.js)"
    if u: return "other script"
    h = heads.get(str(cf["scriptId"]))
    if h: return h["kind"]
    if str(cf["scriptId"]) == "0": return "the canvas: finishing the drawing (getImageData)" if n == "getImageData" else "the canvas: its calls (native)"
    return "other eval'd"

out = {"functions": {}}
for fn in sorted(os.listdir(os.path.join(ART, "profiles"))):
    if not fn.endswith(".cpuprofile"): continue
    name = fn[:-len(".cpuprofile")]; P = json.load(open(os.path.join(ART, "profiles", fn)))
    by = {n["id"]: n for n in P["nodes"]}; self_, fns, tot = {}, {}, 0.0
    for i, sid in enumerate(P["samples"]):
        dt = (P["timeDeltas"][i + 1] if i + 1 < len(P["timeDeltas"]) else 0) / 1000; cf = by[sid]["callFrame"]; k = kind(cf)
        if k == "idle": continue
        tot += dt; self_[k] = self_.get(k, 0) + dt
        if k.startswith("the compiled sky"):
            f = fn_of(str(cf["scriptId"]), cf["lineNumber"], cf["columnNumber"]); fns[f] = fns.get(f, 0) + dt
    out[name] = {"totalMs": round(tot, 2), "byScript": {k: round(v, 2) for k, v in sorted(self_.items(), key=lambda x: -x[1])}}
    if fns: out["functions"][name] = {k: round(v, 2) for k, v in sorted(fns.items(), key=lambda x: -x[1])}
json.dump(out, open(OUT, "w"), indent=1)
print("wrote", OUT, "; compiled sources:", {k: len(v) for k, v in src.items()}, "; functions found:", {k: len(v) for k, v in RANGES.items()})
