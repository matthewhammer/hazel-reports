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
# components (use an outline on the LHS of this list)") each component: its Hazel files and its JavaScript, by name; sizes in
# characters with comments left out on both sides (the Hazel files' long headers would weigh them down)
COMPONENTS = [
 ("The rules", [
  ("the gnome’s step; the world’s plan, villages", ["rules/World.hz", "rules/Ride.hz"], r"^swimJS$"),
  ("the cat tail", ["rules/Tail.hz"], r"^tailJS$"), ("the jellyfish", ["rules/Jelly.hz"], r"^jellyJS$"),
  ("boulders", ["rules/Boulder.hz"], r"^boulderJS$"), ("picking things up", ["rules/Pickup.hz"], r"^pickupJS$"), ("the wind", ["rules/Wind.hz"], r"^windJS$"),
  ("the water", ["rules/Water.hz", "rules/water.hz", "rules/WaterAct.hz"], r"^(waterPassesRef|waterSame)$"), ("the rivers and rain", ["rules/Rivers.hz"], r"^riversSame$"),
  ("the speed run’s plan and way", ["rules/Plan.hz", "rules/Path.hz"], r"^(planSame|wayJS|waySame)$"),
  ("villagers, squirrels, insects, hawks", ["rules/Folk.hz"], r"^(folkSame|squirrelsJS|bugsJS|hawkJS)$"),
  ("frogs, flies, birds, rabbits: their minds", ["rules/Frog.hz", "rules/Fly.hz", "rules/Bird.hz", "rules/Bunny.hz"], r"^(frogJS|flyJS|bunnyJS)$"),
  ("the rules’ types", ["rules/preamble.hz"], None)]),
 ("The update in Hazel (0.0.209 on)", [
  ("the pebbles", ["step/Pebbles.hz"], r"^pebblesStepJS$"), ("the boulders’ step", ["step/Boulders.hz"], r"^bouldersStep$"), ("the caverns’ bats and fish", ["step/Caves.hz"], r"^cavesStepJS$"), ("the beavers’ step (in the rules’ program)", ["rules/Beavers.hz"], r"^(beaversStepJS|fellView|treePieces)$"),
  ("the world’s drift: trees growing, smoke, sparks, leaves, the camera (0.0.250 to 0.0.254)", ["step/Drift.hz"], r"^(camStepJS|leavesStepJS)$"),
  ("coins, rainbow clouds, the vortex, hearts taken (0.0.251 to 0.0.255)", ["step/Takes.hz"], r"^(coinsStepJS|rainbowsStepJS|vortexStepJS|heartsBackJS)$"),
  ("a fallen tree’s limbs and pieces (0.0.276)", ["step/Fall.hz", "step/fall-preamble.hz"], r"^fallenOf$"),
  ("the frogs’, wild bunnies’ and villagers’ minds, writing them in place (0.0.278 to 0.0.284)", ["step/Frogs.hz", "step/frog-preamble.hz", "step/Bunnies.hz", "step/bunny-preamble.hz", "step/Villagers.hz", "step/villager-preamble.hz"], r"^(frogStep|frogsStep|bunnyStep|villagerMoveHazel)$"),
  ("the keyboard (trial, by callback)", ["page/Keys.hz", "page/preamble.hz"], r"^(keyDownJS|keyUpJS)$"), ("the update’s types", ["step/preamble.hz"], None)]),
 ("Making the world in Hazel (0.0.260 on)", [
  ("the world as made: land, places under it, rivers, stones, gems, boulders, slopes, caverns, water, villages, the wild, where the trees can be climbed", ["make/Ground.hz", "make/Caverns.hz", "make/Village.hz", "make/Finish.hz", "make/Plants.hz", "make/Wild.hz", "make/Crowns.hz"], r"^(growLimbs|buildTreeMask|treeGraph|makeSquirrels|vortexOf|makeWild|wildPerches|makeVillagers|plantRiver|makeBunnies|superSpotJS|finderJS|dryJS|gemCountJS|villageCarveJS|greatFixJS|handCarveJS|podJS|handCarve|handAcross|landJS|stonesJS|wetJS|underJS|blobJS|riversJS|slopeBanks|riverName|gemsJS|bouldersJS|shapeSurfaceJS|diggable|cavernsJS|pondsJS|caveBusy)$"),
  ("the making’s types", ["make/preamble.hz"], None)]),
 ("The drawing: the land", [
  ("the sky, its clouds and the lightning’s flash", ["draw/Sky.hz"], r"^(skyLayerJS|skyPaintBuf|skyPaintList|cloudArt|skyFlashJS|skyFlash)$"), ("the ground", ["draw/Ground.hz"], r"^groundLayerJS$"),
  ("the open water", ["draw/OpenWater.hz"], r"^waterLayerJS$"), ("the walls", ["draw/Walls.hz"], r"^wallsLayerJS$"), ("the tunnels", ["draw/Tunnels.hz"], r"^tunnelsLayerJS$"),
  ("the land’s top", ["draw/Surface.hz"], r"^surfaceLayerJS$"), ("the dark", ["draw/Dark.hz"], r"^(darkLayerJS|darkImg)$")]),
 ("The drawing: things in the world", [
  ("the rooms", ["draw/Rooms.hz"], r"^roomsLayerJS$"), ("ladders, platforms, bridges", ["draw/Fixtures.hz"], r"^(fixturesLayerJS|drawTreeLadders)$"),
  ("lodges and dams", ["draw/Lodges.hz"], r"^(lodgesLayerJS|drawLodge)$"), ("the village’s works", ["draw/Works.hz"], r"^worksLayerJS$"),
  ("the rivers’ plants and lilies", ["draw/Plants.hz"], r"^(plantsLayerJS|liliesLayerJS|drawRiverUnder|drawRiverOver|lotus|taper|plantsRivers)$"),
  ("the flowers", ["draw/Flowers.hz"], r"^(flowersLayerJS|drawFlowers)$"), ("mushrooms and piles", ["draw/Props.hz"], r"^(shroomsLayerJS|pilesLayerJS|drawShroom|drawPile)$"),
  ("the houses’ pictures and fronts (0.0.230, 0.0.244)", ["draw/Houses.hz"], r"^(paintHouse|paintSmallHouse|roofPath|houseGeom|houseFrontJS)$"),
  ("the trees’ and bushes’ pictures, great and fallen trees, prop roots (0.0.233 to 0.0.242)", ["draw/Trees.hz", "draw/PinesWillows.hz"], r"^(bushSpriteJS|leafyTree|leafyFrame|pineTree|weepingWillow|taper3|tallCrown|paintTall|greatSprite|paintFallen|paintPropRoots|drawLimbs|treeSprite)$"),
  ("the rooms’ and houses’ things, the rooms (0.0.238, 0.0.243)", ["draw/Things.hz"], r"^(drawThingJS|drawRoomJS|drawThing|drawRoom)$")]),
 ("The drawing: weather and magic", [
  ("rain and falling leaves", ["draw/Weather.hz"], r"^(rainLayerJS|leavesLayerJS)$"), ("boulders, hearts, bits, confetti, pebbles, stones, edges", ["draw/Bits.hz"], r"^(bouldersLayerJS|bitsLayerJS|confettiJS|drawPebblesJS|drawPebbles|stoneTile|edges)$"),
  ("coins, rainbows, the compass, the cat head (0.0.246)", ["draw/Magic.hz"], r"^(drawCoins|drawRainbows|gemCompassJS|catHeadGemJS|gemCompass|catHeadGem)$")]),
 ("The drawing: the creatures", [
  ("the caverns, bats, fish", ["draw/Caves.hz"], r"^(cavesLayerJS|drawCaves|drawBat|drawCaveFish|caveShrooms|stalactite|stalagmite)$"),
  ("frogs and bugs", ["draw/Wild.hz"], r"^(wildLayerJS|drawWild|drawFrog|drawBug)$"), ("the birds", ["draw/Birds.hz"], r"^(birdsLayerJS|skyBirdsLayerJS|birdBody|drawBird|skyBirds)$"),
  ("squirrels and beavers", ["draw/Critters.hz"], r"^(squirrelsLayerJS|beaversLayerJS|squirrelBody|drawBeaver|drawSquirrels)$"),
  ("the rabbits, Clover", ["draw/Rabbits.hz"], r"^(rabbitsLayerJS|riderLayerJS|drawRabbit|drawBunnies|drawClover|drawRider)$"),
  ("the villagers", ["draw/Villagers.hz"], r"^(villagersLayerJS|drawVillager|drawVillagerProfile|drawBusy)$"),
  ("the carpet and the jellyfish", ["draw/Rides.hz"], r"^(carpetLayerJS|jellyLayerJS|carpetTop|drawCarpet|drawJelly)$"),
  ("the gnome", ["draw/Gnome.hz", "draw/GnomeSide.hz"], r"^(gnomeJS|gnomeProfileJS|gnome|gnomeProfile|gnomeLook|catTail)$"),
  ("the drawing’s types", ["draw/preamble.hz"], None)]),
 ("The drawing not yet ported", [
  ("the houses around them (placing, the party, lamps)", [], r"^(drawHouse|drawHouseFront|drawParty)$"),
  ("trees, bushes, roots", [], r"(Tree$|Sprite$|sprite$|Crown$|^weepingWillow|^leafy|^sway|^drawSwaying|^drawLimbs|^rootChunk|^drawRootChunks|^rootSet|^paintPropRoots|^drawPropRoots|^treeGraph|^underTree|^paintTall|^tallCrown|^paintFallen|^drawFallen|Box$)"),
  ("the items", [], r"^(catHeadFound|pick)$"),
  ("the frame’s own code", [], r"^draw$"), ("the rest of the drawing", [], "*drawing")]),
 ("Only JavaScript, around the game", [
  ("the update around the rules", [], "*update"), ("making the world", [], "*making"), ("the page: HUD, menus, input, tour, sound", [], "*page"),
  ("saving, checks, the test bot", [], "*checks"), ("calling Hazel: build, call, replay", [], "*glue"), ("small helpers", [], "*other"), ("the rest of the ported drawing’s JavaScript", [], "*ported"), ("the rest of the twins", [], "*twins")]),
]
def js_code(t): return len(re.sub(r"(^|[ \t])//[^\n]*", r"\1", t).replace("\n\n", "\n"))
def hz_code(t): return len(re.sub(r"#[^#]*#", "", t))
fn = [(n, js_code("\n".join(lines[i:(items[k + 1][0] if k + 1 < len(items) else len(lines))]))) for k, (i, n) in enumerate(items)]
taken = set(); comps = []
for gname, rowsg in COMPONENTS:
    rs = []
    for label, files, pat in rowsg:
        hz = sum(hz_code(open(os.path.join(REPO, "world", f)).read()) for f in files)
        if pat is None: js, names = 0, []
        elif pat.startswith("*"):
            names = [(n, c) for n, c in fn if n not in taken and grp(n) == pat[1:]]
            js = sum(c for _, c in names)
        else:
            names = [(n, c) for n, c in fn if n not in taken and re.search(pat, n)]
            js = sum(c for _, c in names)
        taken.update(n for n, _ in names)
        if not files and js < 500: continue   # (a leftover row with next to nothing in it)
        rs.append({"label": label, "js": js, "hazel": hz, "files": files, "js_top": [n for n, c in sorted(names, key=lambda x: -x[1])[:4]]})
    comps.append({"group": gname, "rows": rs})
json.dump({"units": "characters, comments left out", "commit": code["commit"], "version": version, "groups": comps}, open(os.path.join(DATA, "components.json"), "w"), indent=1, ensure_ascii=False)
print("components:", "; ".join(f"{g['group']}: JS {sum(r['js'] for r in g['rows']) // 1000}k, Hazel {sum(r['hazel'] for r in g['rows']) // 1000}k" for g in comps))
