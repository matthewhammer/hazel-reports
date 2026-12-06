#!/usr/bin/env python3
"""^report(77)'s counts, from hazeljs-examples at a commit (Matthew, 2026-12-01: "can we update it, and the blurb?"):

  python3 077/survey.py [~/hazeljs-examples-ports]

Writes data/code.json (the Hazel files of world/rules and world/draw, their lines and top-level lets; world/app.js's size),
data/survey.json (world/app.js's top-level functions, each sized and put in a group by its name) and data/effects.json
(world/app.js's top-level pieces, each by the strongest thing it needs from its host: nothing but cells, a method call, a
callback into Hazel, an async result). The groups and the patterns are the ones the first version used (2026-11-30), the
effects' those of 2026-12-01; at 0.0.208 (2026-12-01) the creatures' JavaScript, kept as the baselines of their ports,
moved by name from "drawing still JavaScript" to "drawing ported", and a name ending in Step to the update; all are by name and by pattern, so a function can sit in a neighbour's group."""
import collections, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
REPO = os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else "~/hazeljs-examples-ports")
git = lambda *a: subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True).stdout.strip()
app = open(os.path.join(REPO, "world/app.js")).read()
version = json.load(open(os.path.join(REPO, "version.json")))["number"]

# ---- the Hazel files, and world/app.js's size
code = {"commit": git("rev-parse", "--short=7", "HEAD"), "version": version, "rules": [], "draw": [], "step": [], "page": [], "make": []}
for kind in ["rules", "draw", "step", "page", "make"]:   # (2026-12-01: world/make, the making)   # (0.0.209 on: the update in world/step, the page in world/page)
    d = os.path.join(REPO, "world", kind)
    for f in sorted(os.listdir(d)):
        if f.endswith(".hz"):
            t = open(os.path.join(d, f)).read()
            code[kind].append({"file": f, "lines": t.count("\n") + 1, "lets": len(re.findall(r"^let ", t, re.M))})
code["app_js"] = {"chars": len(app), "lines": app.count("\n") + 1}
m = re.search(r'const TAIL = "\(([^"]*)\)"', app); code["entry_points"] = len(m.group(1).split(", ")) if m else None
code["draw_tails"] = sorted(set(re.findall(r'tail: "\(([^"]*)\)"', app)))
code["replay_calls"] = len(set(re.findall(r"^        case (\d+):", app, re.M)))
json.dump(code, open(os.path.join(DATA, "code.json"), "w"), indent=1)

# ---- the survey: world/app.js's top-level functions, sized, in groups by name
lines = app.split("\n"); items = []
for i, l in enumerate(lines):
    m = re.match(r"  (?:async )?function (\w+)\(|  const (\w+) = (?:\(|\w+ =>|async)", l)
    if m: items.append((i, m.group(1) or m.group(2)))
rows = []
for k, (i, n) in enumerate(items):
    j = items[k + 1][0] if k + 1 < len(items) else len(lines)
    rows.append((sum(len(x) + 1 for x in lines[i:j]), n, i + 1))
# (2026-12-01, at 0.0.255) every name node/hazel-share.mjs gives a Hazel counterpart is ported too (the HUD's components and this
# survey kept in step): its C table's regular expressions, read from the repository
_hs = open(os.path.join(REPO, "node/hazel-share.mjs")).read(); _hs = _hs[_hs.index("const C = ["):_hs.index("];", _hs.index("const C = ["))]
SHARED = "|".join("(?:" + x + ")" for x in re.findall(r", (/\^[^/]*\$/)\]", _hs) for x in [x[1:-1]])
R=[
 ("page", "the page: HUD, map, menus and the ⚙️ panel, input, the tour, sound, loading", r"(^drawMode$|^touch|^hud|^minimap|map2|[Pp]ad|^typing|^tour|^song|^music|^sound|^status|^drawStatus|^building|^loadLib|^say|^menu|[Dd]ialog|^ride[A-Z]|Pop$|^fit$|^text$|^load$|^frameBody|^drawTalk|^talk|^hush|^speak|^voice|^key|^button|^show|^hide|^banner|^toast|^help|^zine|^volume|^levelOf|^heroPicker|^codeView|^fsAnchor|^buildRulesNow$|^useAotRules$|^restartNow$|^readNote|^loadText|^cellWords|^buildHeads|Note$)"),
 ("twins", "the rules’ JavaScript twins (the ⚡ choice, and the checks that hold them equal)", r"(JS$|Same$|Ref$|^bouldersStep$)"),   # (0.0.210: bouldersStep is now the JavaScript choice beside step/Boulders.hz)
 ("checks", "saving, restoring, bug reports, the test bot and timing", r"(^restore|[Ss]ave|^digest|^timeSpeedRun|^bot|^snapshot|^bugReport|^noteError|^plain$|^shapeOf|^keep|^kept|^resume|^tmark|^pmark|^TP|^perf)"),
 ("glue", "the page’s side of calling Hazel: building each module, calling it, replaying its buffer, choosing the way", r"(Build$|Call$|^replayCalls$|^preambleFor$|^drawPorts|^rgba?Text$|^hzBox$|Layer$)"),
 ("ported", "drawing ported to Hazel: the JavaScript baseline kept as the other choice, and the glue", r"(" + SHARED + "|^(drawThing|drawRoom|gemCompass|catHeadGem|drawPebbles|skyFlash|hzPaint|treesPaint|housePaint|jitPart|jitRecord|drawLimbs|treeSprite)$|LayerJS$|^replayCalls$|^preambleFor$|Build$|Call$|Layer$|^drawPorts|^rgba?Text|^drawRiverUnder$|^drawRiverOver$|^lotus$|^drawCoins$|^drawRainbows$|^drawFlowers$|^drawShroom$|^drawPile$|^drawTreeLadders$|^paintHouse$|^paintSmallHouse$|^roofPath$|^houseGeom$|^leafyTree$|^leafyFrame$|^pineTree$|^weepingWillow$|^taper3$|^tallCrown$|^paintTall$|^taper$|^poly$|^plantsRivers$|^darkImg$|^skyPaint|^(drawVillager|drawVillagerProfile|drawBusy|drawRabbit|drawBunnies|drawClover|drawRider|birdBody|drawBird|skyBirds|drawFrog|drawBug|drawWild|squirrelBody|drawSquirrels|drawBeaver|drawBat|drawCaveFish|drawCaves|caveShrooms|stalactite|stalagmite|carpetTop|drawCarpet|drawJelly|gnome|gnomeProfile|gnomeLook|catTail)$)"),
 ("drawing", "drawing still in JavaScript: creatures, kept pictures (trees, houses, sprites), items, the frame", r"(?!.*Step$|greatTree$)(^draw|^paint|Body$|Sprite$|^gnome|Profile$|Tree$|^pineTree|^weepingWillow|^tex$|Art$|^cloud|^carpet|^line|^rootChunk|^dropCanvas|^newCanvas|^stone|^edges|Crown|Box$|^sway|^pick$|^catTail|^catHead|^gemCompass|^skyFlash|^lend|^mixHex|^hexRGB|^groundCol|^backCol|^sprite|^leafy|^roofPath|^stalactite|^stalagmite|^caveShrooms|^purgePictures|^skyBirds|^treeGraph|^shapeSurface|^rootSet)"),
 ("making", "making the world (once a world)", r"(^build$|^handMade|^village|^make|^plan|^plant|^grow|^carve|^place|^byKind|^furnish|^ensureRoots|^setLevel|^riverAt|^natural|^slopeBanks|^buildTreeMask|^dryLand|^lodgeBeavers|^vortexOf)"),
 ("update", "the game’s update each step (the gnome, creatures, water, wind, digging): the JavaScript around the Hazel rules", r"(^tick$|Step$|^hurt|^travel|^dig|^move|^fall|^jump|^climb|^swim|^pickup|^take|^gem|^wind|^water|^wild|^frog|^bird|^bunn|^beaver|^squirrel|^villager|^folk|^boulder|^jelly|^ride$|^land|^camStep|^houseSmoke|^pebbles|^stepFlight|^nextRide|^fallen)"),
]
cats = {k: [] for k, _, _ in R}; cats["other"] = []
for n, name, line in rows:
    for k, _, pat in R:
        if re.search(pat, name): cats[k].append((n, name)); break
    else: cats["other"].append((n, name))
tot = sum(n for n, _, _ in rows); out = []
for k, desc, _ in R + [("other", "everything else: small helpers, constants, the world’s geometry", "")]:
    xs = sorted(cats[k], reverse=True); s = sum(n for n, _ in xs)
    out.append({"key": k, "what": desc, "chars": s, "share": round(100 * s / tot, 1), "count": len(xs), "top": [[b, a] for a, b in xs[:14]]})
counter = sum(g["chars"] for g in out if g["key"] in ("twins", "ported"))
json.dump({"total": tot, "functions": len(rows), "groups": out, "counterpart": round(100 * counter / tot, 1),
           "game_left": round(sum(g["share"] for g in out if g["key"] in ("drawing", "update", "making", "other")), 1)}, open(os.path.join(DATA, "survey.json"), "w"), indent=1)

# ---- the effects: each top-level piece (functions and the statements between them) by the strongest thing it needs
units = []; cur = None
for ln in lines:
    if re.match(r"^  [^ /}\)\]]", ln):
        if cur: units.append(cur)
        m = re.match(r"^  (?:async )?function\*? ?(\w+)|^  (?:const|let|var) (\w+)", ln)
        cur = {"name": (m.group(1) or m.group(2)) if m else ln.strip()[:30], "text": ln + "\n"}
    elif cur is not None and not re.match(r"^  //", ln):
        cur["text"] += ln + "\n"
if cur: units.append(cur)
NEEDS = [
 ('async',    r'\bawait\b|\.then\(|new Promise|indexedDB|\bfetch\(|FileReader|\.onload\b|\.onsuccess\b|\.onerror\b|navigator\.clipboard|requestFullscreen'),
 ('callback', r'addEventListener|requestAnimationFrame|setTimeout|setInterval|\.on\w+\s*=\s*(\(|e\b|ev\b|function|\(\)\s*=>)|new (Mutation|Resize|Intersection)Observer|onended'),
 ('method',   r'\b(ctx|c|g|cx|realCtx|R|el|n|cv|node|osc|gain|ac|src|filt|out|buf|det|pan|lfo|o)\.(fill|stroke|arc|ellipse|moveTo|lineTo|quadraticCurveTo|bezierCurveTo|beginPath|closePath|save|restore|translate|rotate|scale|setTransform|drawImage|getImageData|putImageData|measureText|fillText|strokeText|fillRect|strokeRect|clearRect|rect|roundRect|clip|createLinearGradient|createRadialGradient|createPattern|setLineDash|getContext|appendChild|removeChild|append|remove|replaceChildren|setAttribute|focus|blur|click|connect|disconnect|start|stop|setValueAtTime|linearRampToValueAtTime|exponentialRampToValueAtTime|setTargetAtTime|createOscillator|createGain|createBiquadFilter|createBuffer|createBufferSource|createStereoPanner|createDynamicsCompressor|getBoundingClientRect|scrollIntoView|closest|contains)\(|document\.\w+\(|\$\(|Math\.random\(|performance\.now\(|Date\.now\(|localStorage\.\w+\(|speechSynthesis\.\w+\(|navigator\.getGamepads\(|URL\.createObjectURL\(|new (Blob|Path2D|OffscreenCanvas|Image|AudioContext|SpeechSynthesisUtterance)\b|\bnewCanvas\(|\bkept\(|\bkeep\(|\bSND\.\w+\(|classList\.\w+\('),
 ('property', r'\.style\.|\.textContent\s*=|\.innerHTML\s*=|\.hidden\s*=|\.(fillStyle|strokeStyle|lineWidth|globalAlpha|font|textAlign|textBaseline|lineCap|lineJoin|width|height|value|checked|disabled|title)\s*=(?!=)'),
]
FAM = [('canvas', r'\b(ctx|c|g|cx|realCtx|R|cv)\.(fill|stroke|arc|ellipse|moveTo|lineTo|quadraticCurveTo|bezierCurveTo|beginPath|closePath|save|restore|translate|rotate|scale|setTransform|drawImage|getImageData|putImageData|measureText|fillText|strokeText|fillRect|strokeRect|clearRect|rect|roundRect|clip|createLinearGradient|createRadialGradient|createPattern|setLineDash|getContext)\(|\bnewCanvas\(|new (Path2D|OffscreenCanvas|Image)\b'),
 ('dom', r'document\.\w+\(|\$\(|\.(appendChild|removeChild|append|remove|replaceChildren|setAttribute|focus|blur|click|getBoundingClientRect|scrollIntoView|closest|contains)\(|classList\.\w+\('),
 ('audio', r'\.(connect|disconnect|start|stop|setValueAtTime|linearRampToValueAtTime|exponentialRampToValueAtTime|setTargetAtTime|createOscillator|createGain|createBiquadFilter|createBuffer|createBufferSource|createStereoPanner|createDynamicsCompressor)\(|new AudioContext|\bSND\.\w+\('),
 ('storage', r'localStorage\.\w+\(|\bkept\(|\bkeep\('),
 ('speech/pad/files', r'speechSynthesis\.\w+\(|navigator\.getGamepads\(|URL\.createObjectURL\(|new (Blob|SpeechSynthesisUtterance)\b')]
CD = r"Math\.random\(|performance\.now\(|Date\.now\("
need = collections.OrderedDict((k, [0, 0, []]) for k, _ in NEEDS); need["logic"] = [0, 0, []]
fam = collections.OrderedDict((k, [0, 0, []]) for k, _ in FAM); fam["clock or dice only"] = [0, 0, []]
# (2026-12-01, Matthew: "how much JS remains for Gnome World with no Hazel counterpart?") counted over the pieces with no
# Hazel counterpart: not the twins, not the ported drawing's baselines
grp = lambda n: next((k for k, _, p in R if re.search(p, n)), "other")
units = [u for u in units if grp(u["name"]) not in ("twins", "ported")]
for u in units:
    t = u["text"]; k = next((k for k, r in NEEDS if re.search(r, t)), "logic")
    need[k][0] += 1; need[k][1] += len(t); need[k][2].append((len(t), u["name"]))
    if k == "method":
        f = next((f for f, r in FAM if re.search(r, t)), "clock or dice only")
        fam[f][0] += 1; fam[f][1] += len(t); fam[f][2].append((len(t), u["name"]))
ut = sum(len(u["text"]) for u in units)
pack = lambda d: [{"key": k, "pieces": n, "chars": c, "share": round(100 * c / ut, 1), "top": [[nm, ch] for ch, nm in sorted(l, reverse=True)[:8]]} for k, (n, c, l) in d.items()]
json.dump({"over": "the JavaScript with no Hazel counterpart (not the twins, not the ported drawing's baselines)", "chars": ut, "pieces": len(units), "needs": pack(need), "method_calls_on": pack(fam)}, open(os.path.join(DATA, "effects.json"), "w"), indent=1)
print(f"{code['commit']} {version}: {len(rows)} functions; " + "; ".join(f"{g['key']} {g['share']}%" for g in out))
print("needs: " + "; ".join(f"{k} {round(100*c/ut,1)}%" for k, (n, c, l) in need.items()))

# ---- (Matthew, 2026-12-01: "let's illustrate the code we have: Columns for JS and for Hazel, Rows for components, or groups of
# components (use an outline on the LHS of this list)") each component: its Hazel and the JavaScript it replaces, in characters with
# comments left out. (2026-12-05, at 0.0.457) taken from world/hazel-share.json, the accounting the HUD's 🌰 bar and the dashboard
# use (node/hazel-share.mjs: 82 components by category, and the base, the JavaScript with no Hazel counterpart, by what it is), in
# place of this script's own list by name, which had drifted from the files
SH = json.load(open(os.path.join(REPO, "world", "hazel-share.json")))
CATS = [("rules", "The rules"), ("update", "The update around the rules"), ("making", "Making the world"), ("drawing", "The drawing"),
        ("hud", "The HUD"), ("bot", "The speed runs"), ("rides", "The rides"), ("input", "The input"), ("menus", "The menus"),
        ("sound", "Sound and music"), ("tour", "The tour"), ("data", "The constant tables"), ("helpers", "Small helpers")]
BASE = {"glue": "calling Hazel: building parts, calls, replay, the dispatchers", "switches": "the ⚙️ switches: each part Hazel or JavaScript",
        "checks": "checks, the test hooks", "machinery": "the parts' machinery: loading, compiling, the ahead-of-time parts",
        "files": "saves and files", "state": "the page's own state", "menus:browser": "the menus' browser half: the DOM, layout",
        "input:browser": "the input's browser half: the pad, touches, timers", "tour:browser": "the tour's browser half",
        "sound:browser": "the sound's browser half: voices, audio", "update:browser": "the update's browser half", "page": "the page's version"}
comps = []
for cat, gname in CATS:
    rs = [{"label": v["label"], "js": v["js"], "hazel": v["hazel"], "files": [], "js_top": [k]} for k, v in SH["parts"].items() if v["cat"] == cat]
    if rs: comps.append({"group": gname, "rows": sorted(rs, key=lambda r: -(r["js"] + r["hazel"]))})
left = [c for c, _ in CATS]; assert all(v["cat"] in left for v in SH["parts"].values()), "a category not in CATS"
comps.append({"group": "Only JavaScript: the base", "rows": [{"key": k, "label": BASE.get(k, k), "js": n, "hazel": 0, "files": [], "js_top": []} for k, n in sorted(SH["baseBy"].items(), key=lambda x: -x[1])]})
json.dump({"units": "characters, comments left out", "commit": code["commit"], "version": version, "from": "world/hazel-share.json (" + SH.get("version", "") + ")", "base": SH["base"], "groups": comps},
          open(os.path.join(DATA, "components.json"), "w"), indent=1, ensure_ascii=False)
print("components:", "; ".join(f"{g['group']}: JS {sum(r['js'] for r in g['rows']) // 1000}k, Hazel {sum(r['hazel'] for r in g['rows']) // 1000}k" for g in comps))
