#!/usr/bin/env python3
"""^report(74), ^ticket(916): each way's CPU profile from the js-baseline job (profiles/<way>.cpuprofile, Chrome's sampling
profiler over pass C, the speed run's steps from the save) put to the parts of a step and, within each part, to the rules' bodies
or the page's own work, as node/world-baseline.mjs's bucket() does, with one change: a frame that is both a part of the step and
the all-JavaScript app's twin of a rule (waterTail, the rivers' twin) counts as the rules', as the twins below it do.
  python3 bucket_profiles.py <dir with profiles/> <out.json>"""
import json, os, re, sys
COMP = {"botStep": "the speed run's plan and way", "gnomeStep": "the gnome", "pickupsNow": "picking up", "bouldersStep": "boulders", "waterStep": "water",
        "waterTail": "rivers, rain, pumps", "waterTailHazel": "rivers, rain, pumps", "beaversStep": "beavers", "windStep": "wind", "squirrelsStep": "squirrels",
        "villagersStep": "villagers", "wildStep": "birds, frogs, insects", "bunniesStep": "rabbits", "tick": "the rest of a step"}
TWINS = {"waterPasses", "waterTail", "holdRiver", "flyJS", "tailJS", "jellyJS", "pre", "post", "boulderJS", "pickupJS", "windJS", "bunnyJS", "frogJS", "songJS", "swimJS",
         "villagerMove", "squirrelsJS", "bugsJS", "hawkJS", "wayJS", "botItemOrder", "greetJS"}
SPECIAL = {"(root)", "(program)", "(idle)", "(garbage collector)"}
APP, PLAIN, LIB = re.compile(r"/world/app\.js"), re.compile(r"/world/plain\.js"), re.compile(r"hazel-lib\.js")
def is_rule(cf):
    u, n = cf.get("url", ""), cf.get("functionName", "")
    return bool(PLAIN.search(u) or LIB.search(u) or (not u and str(cf.get("scriptId")) != "0" and n not in SPECIAL) or (APP.search(u) and n in TWINS))
def bucket(prof):
    nodes = {n["id"]: n for n in prof["nodes"]}; parent = {}
    for n in prof["nodes"]:
        for c in n.get("children", []): parent[c] = n["id"]
    memo = {}
    def of(i):
        if i in memo: return memo[i]
        name = nodes[i]["callFrame"]["functionName"]
        if name == "(garbage collector)": r = ("collector", False)
        elif name in ("(idle)", "(program)", "(root)"): r = ("idle", False)
        else:
            rule, comp, p = False, None, i
            while p is not None:
                cf = nodes[p]["callFrame"]
                if is_rule(cf): rule = True
                if APP.search(cf.get("url", "")) and cf["functionName"] in COMP: comp = COMP[cf["functionName"]]; break
                p = parent.get(p)
            r = (comp, rule) if comp else ("outside", False)
        memo[i] = r; return r
    parts, out = {}, {"collector": 0.0, "idle": 0.0, "outside": 0.0}
    S, D = prof["samples"], prof["timeDeltas"]
    for k, i in enumerate(S):
        dt = (D[k + 1] if k + 1 < len(D) else 0) / 1000; comp, rule = of(i)
        if comp in out: out[comp] += dt; continue
        P = parts.setdefault(comp, {"page": 0.0, "rules": 0.0}); P["rules" if rule else "page"] += dt
    r2 = lambda x: round(x, 2)
    return {"collectorMs": r2(out["collector"]), "outsideMs": r2(out["outside"]), "idleMs": r2(out["idle"]),
            "parts": {k: {"page": r2(v["page"]), "rules": r2(v["rules"])} for k, v in parts.items()},
            "totalMs": r2(sum(v["page"] + v["rules"] for v in parts.values()))}
if __name__ == "__main__":
    d, outp = sys.argv[1], sys.argv[2]; res = {}
    for f in sorted(os.listdir(os.path.join(d, "profiles"))):
        if f.endswith(".cpuprofile"): res[f[:-11]] = bucket(json.load(open(os.path.join(d, "profiles", f))))
    json.dump(res, open(outp, "w"), indent=1); print(json.dumps({k: {"total": v["totalMs"], "gc": v["collectorMs"]} for k, v in res.items()}))
