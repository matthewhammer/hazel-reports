#!/usr/bin/env python3
"""^report(75): Gnome World's Drawing in Hazel, Part One: the Sky. ^ticket(908) (Matthew, 2026-11-28; "Yes, start 908", 2026-11-30).

Writes 075/index.html, 075/data/meta.json and 075/img/thumb*.svg from body.html and:
  data/sky-frames.json   hazeljs-examples trial/908-drawing, node/sky-frames.mjs in the sky-frames job on a GitHub runner: the save
                         check's tour, the world saved and loaded into a page on Hazel's trial/915-cells-speed library, the sky drawn
                         three ways (all JavaScript; Hazel's display list; Hazel's command buffer), every pixel compared, the sky alone
                         and whole frames timed, each way profiled by script (the job's result.json)
  data/sky-check.json    node/sky-check.mjs in the same job: the page's own sky code run in Node against Hazel's two ways, call by call
  data/profile-split.json drivers/split_profiles.py: the profiles put to scripts and, in the compiled sky, to its functions
  data/machine.txt       the runner
The illustrations are drawn in figs075.py; the measured figures plot the run."""
import html, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); DATA = os.path.join(HERE, "data")
sys.path.insert(0, HERE)
import figs075 as F
import figs075g as FG
import ground075 as GR
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
g73 = open(os.path.join(ROOT, "073", "gen073.py"), encoding="utf-8").read(); i = g73.index('EXTRA = """'); EXTRA73 = g73[i + 11: g73.index('"""', i + 12)]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)

R = json.load(open(os.path.join(DATA, "sky-frames.json")))
CK = json.load(open(os.path.join(DATA, "sky-check.json")))
SPLIT = json.load(open(os.path.join(DATA, "profile-split.json"))) if os.path.exists(os.path.join(DATA, "profile-split.json")) else None
MACHINE = open(os.path.join(DATA, "machine.txt")).read().split("\n")
RUN = R["run"]; COMMIT = R["commit"]; FIRST_RUN = R.get("firstRun")
CPU = MACHINE[1].split(":", 1)[1].strip() if len(MACHINE) > 1 and ":" in MACHINE[1] else "?"
CHROME = (MACHINE[3].replace("Google Chrome", "").strip() if len(MACHINE) > 3 else "?")
SC = ["sky", "land", "storm"]
SCN = {"sky": "up in the sky", "land": "on the land", "storm": "a storm, up in the sky"}
WAY = {"js": "1 · all JavaScript", "act": "3 · command buffer", "list": "2 · display list"}
WAYS = ["js", "list", "act"]
def f(x, d=2): return f"{x:,.{d}f}"
def f3(x): return f"{x:,.3f}"
def fx(x): return f"{x:.2f}"
def fps(ms): return f"about {1000 / ms:,.0f} fps"
T = R["times"]
def sky(k, way, part): return T["component"][k][way]["summary"][part]["median"]
def frame(k, way): return T["frame"][k][way]["summary"]["frame"]["median"]
def frng(k, way): s = T["frame"][k][way]["summary"]["frame"]; return s["min"], s["max"]
def srng(k, way, part): s = T["component"][k][way]["summary"][part]; return s["min"], s["max"]

# ---- the numbers the prose reads
N = {"run": str(RUN), "commit": COMMIT[:7], "commit10": COMMIT[:10], "cpu": E(CPU), "chrome": E(CHROME), "first_run": str(FIRST_RUN or ""),
     "rounds": str(R["rounds"]), "frames": str(R["frames"]), "build_ms": str(R["build"]["ms"]), "tour_steps": f"{R['tour']['steps']:,}",
     "save_kb": f"{len(json.dumps(R.get('saveKB', 0)))}", "hazel": R["page"]["build"][:10], "seed": str(R["page"]["seed"]), "view": R["page"]["view"], "canvas": R["page"]["canvas"].replace("x", " by ")}
N["save_kb"] = str(R.get("saveKB", "130"))
# the pixels
pix = R["pixels"]
comp_frames = sum(len(pix["component"][k]) for k in SC)
comp_differ = max(max(c[w]["differ"] for c in pix["component"][k] for w in ("list", "act")) for k in SC)
comp_max = max(max(c[w]["maxDiff"] for c in pix["component"][k] for w in ("list", "act")) for k in SC)
fr_differ = max(max(pix["frame"][k][w]["differ"] for w in ("list", "act", "jsAgain")) for k in SC)
N.update({"pix_comp_frames": str(comp_frames), "pix_pixels": f"{pix['component']['sky'][0]['list']['pixels']:,}", "pix_comp_differ": str(comp_differ), "pix_comp_max": str(comp_max),
          "pix_frame_differ": str(fr_differ), "pix_all_same": "every pixel the same" if comp_differ == 0 and fr_differ == 0 else "NOT every pixel the same",
          "pix_all_same_cap": "Every pixel the same" if comp_differ == 0 and fr_differ == 0 else "NOT every pixel the same",
          "ck_views": str(CK["tally"]["views"]), "ck_calls": f"{CK['tally']['calls']:,}", "ck_list": str(CK["tally"]["listSame"]), "ck_buf": str(CK["tally"]["bufSame"]), "ck_buf32": str(CK["tally"]["bufSameF32"]),
          "ck_seeds": str(len(CK["seeds"])), "ck_seed_differ": str(sum(s["differ"] for s in CK["seeds"]))})
# the census
cen = R["census"]
N.update({f"cen_{k}_shapes": str(cen[k]["shapes"]) for k in SC}); N.update({f"cen_{k}_nums": str(cen[k]["numbers"]) for k in SC})
N.update({f"cen_{k}_clouds": str(cen[k]["byKind"].get("CloudAt", 0)) for k in SC})
N["corners"] = str(cen["sky"]["polygonCorners"][0])
# the times
for k in SC:
    for w in WAYS: N[f"fr_{k}_{w}"] = f3(frame(k, w)); N[f"frx_{k}_{w}"] = fx(frame(k, w) / frame(k, "js"))
    N[f"fr_{k}_again"] = f3(frame(k, "js again")); N[f"frx_{k}_again"] = fx(frame(k, "js again") / frame(k, "js"))
    N[f"fps_{k}_js"] = fps(frame(k, "js"))
    N[f"sk_{k}_js"] = f3(sky(k, "js", "whole")); N[f"sk_{k}_jsc"] = f3(sky(k, "js", "compute"))
    for w in ("list", "act"):
        N[f"sk_{k}_{w}"] = f3(sky(k, w, "whole")); N[f"sk_{k}_{w}c"] = f3(sky(k, w, "compute")); N[f"sk_{k}_{w}p"] = f3(sky(k, w, "paint"))
        N[f"skx_{k}_{w}"] = fx(sky(k, w, "whole") / sky(k, "js", "whole")); N[f"skcx_{k}_{w}"] = fx(sky(k, w, "compute") / sky(k, "js", "compute"))
        N[f"skd_{k}_{w}"] = f3(sky(k, w, "whole") - sky(k, "js", "whole"))
def span(vals): lo, hi = min(vals), max(vals); return fx(lo) if fx(lo) == fx(hi) else f"{fx(lo)} to {fx(hi)}"
N["frx_act_span"] = span([frame(k, "act") / frame(k, "js") for k in SC]); N["frx_list_span"] = span([frame(k, "list") / frame(k, "js") for k in SC])
N["frx_again_span"] = span([frame(k, "js again") / frame(k, "js") for k in SC])
N["skx_act_span"] = span([sky(k, "act", "whole") / sky(k, "js", "whole") for k in SC]); N["skx_list_span"] = span([sky(k, "list", "whole") / sky(k, "js", "whole") for k in SC])
N["skcx_act_span"] = span([sky(k, "act", "compute") / sky(k, "js", "compute") for k in SC]); N["skcx_list_span"] = span([sky(k, "list", "compute") / sky(k, "js", "compute") for k in SC])
N["sk_js_span"] = f"{min(sky(k, 'js', 'whole') for k in SC):.3f} to {max(sky(k, 'js', 'whole') for k in SC):.3f}"
N["fr_js_span"] = f"{min(frame(k, 'js') for k in SC):.2f} to {max(frame(k, 'js') for k in SC):.2f}"
N["skd_act_span"] = f"{min(sky(k, 'act', 'whole') - sky(k, 'js', 'whole') for k in SC):.3f} to {max(sky(k, 'act', 'whole') - sky(k, 'js', 'whole') for k in SC):.3f}"
N["skd_list_span"] = f"{min(sky(k, 'list', 'whole') - sky(k, 'js', 'whole') for k in SC):.3f} to {max(sky(k, 'list', 'whole') - sky(k, 'js', 'whole') for k in SC):.3f}"
N["share_sky"] = f"{min(sky(k, 'js', 'whole') / frame(k, 'js') for k in SC) * 100:.0f} to {max(sky(k, 'js', 'whole') / frame(k, 'js') for k in SC) * 100:.0f}"
N["share_act"] = f"{min((sky(k, 'act', 'whole') - sky(k, 'js', 'whole')) / frame(k, 'js') for k in SC) * 100:.1f} to {max((sky(k, 'act', 'whole') - sky(k, 'js', 'whole')) / frame(k, 'js') for k in SC) * 100:.1f}"
N["share_list"] = f"{min((sky(k, 'list', 'whole') - sky(k, 'js', 'whole')) / frame(k, 'js') for k in SC) * 100:.1f} to {max((sky(k, 'list', 'whole') - sky(k, 'js', 'whole')) / frame(k, 'js') for k in SC) * 100:.1f}"
ctl = R.get("control") or {}
N["ctl_land_frame"] = f3(ctl["frame"]["land"]["frame"]["median"]) if ctl.get("frame") else "?"
N["ctl_land_sky"] = f3(ctl["component"]["land"]["whole"]["median"]) if ctl.get("component") else "?"
N["ctl_storm_frame"] = f3(ctl["frame"]["storm"]["frame"]["median"]) if ctl.get("frame") else "?"
N["ctl_storm_sky"] = f3(ctl["component"]["storm"]["whole"]["median"]) if ctl.get("component") else "?"

# ======================================================================================================================
# measured figures
def ticks(mx):
    step = next(st for st in [0.05, 0.1, 0.2, 0.25, 0.5, 1, 2, 5, 10, 20, 50] if mx / st <= 7)
    return [round(i * step, 4) for i in range(int(mx / step) + 1)]
def fig_frames():
    mx = max(max(max(frame(k, w), frng(k, w)[1]) for w in WAYS + ["js again"]) for k in SC); X, Wb, LX = 200, 300, 516; sc = Wb / mx
    rows = []; y = 40
    o = []
    for k in SC:
        o.append(f'<text class="grp" x="8" y="{y + 4}">{E(SCN[k])}</text>'); y += 12
        for w in WAYS:
            v = frame(k, w); lo, hi = frng(k, w)
            o.append(f'<text class="lbl small" x="20" y="{y + 13}">{E(WAY[w])}</text>')
            o.append(f'<rect class="{"bar-js" if w == "js" else "bar-list" if w == "list" else "bar-act"}" x="{X}" y="{y}" width="{v * sc:.1f}" height="18"/>')
            o.append(f'<line class="whisk" x1="{X + lo * sc:.1f}" y1="{y + 9}" x2="{X + hi * sc:.1f}" y2="{y + 9}"/>')
            o.append(f'<text class="lbl small" x="{LX}" y="{y + 13}">{v:.3f} ms' + ("" if w == "js" else f', {v / frame(k, "js"):.2f}×') + '</text>')
            y += 24
        a = frame(k, "js again")
        o.append(f'<line class="floor75" x1="{X + a * sc:.1f}" y1="{y - 76}" x2="{X + a * sc:.1f}" y2="{y - 2}"/>')
        o.append(f'<text class="mut small" x="20" y="{y + 8}">all JavaScript measured again, last: {a:.3f} ms ({a / frame(k, "js"):.2f}×), the dashed line</text>'); y += 26
    for t in ticks(mx):
        o.insert(0, f'<line class="grid" x1="{X + t * sc:.1f}" y1="28" x2="{X + t * sc:.1f}" y2="{y - 10}"/><text class="mut small" x="{X + t * sc:.1f}" y="{y + 4}" text-anchor="middle">{t:g} ms</text>')
    return f'<svg viewBox="0 0 640 {y + 14}" role="img" aria-label="Whole frames, ms a frame, in three scenes: all JavaScript, the sky as a display list, the sky as a command buffer">' + "".join(o) + '</svg>'

def fig_sky():
    mx = max(max(sky(k, w, "whole") for w in WAYS) for k in SC); X, Wb = 200, 330; sc = Wb / (mx * 1.05)
    o = []; y = 30
    legend = [("bar-js", "JavaScript’s own computing (its canvas a stub)"), ("bar-hzc", "Hazel’s part: the call, with its converters"), ("bar-paint", "the canvas: the calls and the drawing finished")]
    for i, (cls, name) in enumerate(legend):
        o.append(f'<rect class="{cls}" x="8" y="{6 + i * 17}" width="12" height="12"/><text class="mut small" x="26" y="{16 + i * 17}">{E(name)}</text>')
    y = 74
    for k in SC:
        o.append(f'<text class="grp" x="8" y="{y + 4}">{E(SCN[k])}</text>'); y += 12
        for w in WAYS:
            whole = sky(k, w, "whole")
            o.append(f'<text class="lbl small" x="20" y="{y + 13}">{E(WAY[w])}</text>')
            if w == "js":
                c = sky(k, "js", "compute"); o.append(f'<rect class="bar-js" x="{X}" y="{y}" width="{c * sc:.1f}" height="18"/><rect class="bar-paint" x="{X + c * sc:.1f}" y="{y}" width="{(whole - c) * sc:.1f}" height="18"/>')
            else:
                c = sky(k, w, "compute"); o.append(f'<rect class="bar-hzc" x="{X}" y="{y}" width="{c * sc:.1f}" height="18"/><rect class="bar-paint" x="{X + c * sc:.1f}" y="{y}" width="{(whole - c) * sc:.1f}" height="18"/>')
            o.append(f'<text class="lbl small" x="{X + whole * sc + 6:.1f}" y="{y + 13}">{whole:.3f} ms' + ("" if w == "js" else f', {whole / sky(k, "js", "whole"):.2f}×; its own part {c:.3f}, {c / sky(k, "js", "compute"):.2f}×') + '</text>')
            y += 24
        y += 10
    for t in ticks(mx):
        o.insert(0, f'<line class="grid" x1="{X + t * sc:.1f}" y1="66" x2="{X + t * sc:.1f}" y2="{y - 10}"/><text class="mut small" x="{X + t * sc:.1f}" y="{y + 4}" text-anchor="middle">{t:g} ms</text>')
    return f'<svg viewBox="0 0 760 {y + 14}" role="img" aria-label="The sky alone, ms a frame: each way\'s own computing and the canvas\'s part">' + "".join(o) + '</svg>'

# (the profiles: each sample's self time to a script; the job's buckets, or drivers/split_profiles.py's)
PB = [("the compiled sky (Hazel's program)", "bar-hzc", "the compiled sky"), ("Hazel's runtime ($R)", "bar-rt", "Hazel’s runtime"), ("converters", "bar-cross", "the converters"),
      ("collector", "bar-gc", "the collector"), ("the page (world/app.js)", "bar-paint", "the page (world/app.js)"), ("the canvas: its calls (native)", "bar-native", "the canvas’s calls"),
      ("the canvas: finishing the drawing (getImageData)", "bar-raster", "the drawing finished")]
def prof(name):
    P = (SPLIT or {}).get(name) or R["profiles"].get(name)
    return P
def prof_rows(name):
    P = prof(name); bs = P["byScript"]; known = {k for k, _, _ in PB}
    other = sum(v for k, v in bs.items() if k not in known and k not in ("the check's loop", "the browser (program)"))
    return [(lab, cls, bs.get(k, 0)) for k, cls, lab in PB] + [("other", "bar-other", other)], P
def fig_prof(kind, scene):
    names = [f"{scene}-{kind}-{w}" for w in WAYS]
    if not all(prof(n) for n in names): return '<p class="note">(not in this run)</p>'
    tot = {n: sum(v for _, _, v in prof_rows(n)[0]) for n in names}; mx = max(tot.values()); X, Wb = 200, 420; sc = Wb / mx
    o = []; y = 12
    for i, (k, cls, lab) in enumerate(PB + [("other", "bar-other", "other")]):
        o.append(f'<rect class="{cls}" x="{8 + (i % 4) * 160}" y="{y + (i // 4) * 18}" width="12" height="12"/><text class="mut small" x="{24 + (i % 4) * 160}" y="{y + 10 + (i // 4) * 18}">{E(lab)}</text>')
    y = 56
    for n, w in zip(names, WAYS):
        rows, P = prof_rows(n); x = X
        o.append(f'<text class="lbl small" x="8" y="{y + 13}">{E(WAY[w])}</text>')
        for lab, cls, v in rows:
            if v <= 0: continue
            o.append(f'<rect class="{cls}" x="{x:.1f}" y="{y}" width="{v * sc:.1f}" height="18"><title>{E(lab)}: {v:.1f} ms</title></rect>'); x += v * sc
        o.append(f'<text class="lbl small" x="{x + 6:.1f}" y="{y + 13}">{tot[n]:.0f} ms</text>'); y += 28
    return f'<svg viewBox="0 0 680 {y + 6}" role="img" aria-label="Profiles by script, {E(kind)}, {E(scene)}">' + "".join(o) + '</svg>'

def t_prof(kind, scene):
    names = [f"{scene}-{kind}-{w}" for w in WAYS]
    if not all(prof(n) for n in names): return ""
    head = "".join(f"<th>{E(WAY[w])}</th>" for w in WAYS)
    rows = []
    for k, cls, lab in PB + [("other", "", "other")]:
        vals = []
        for n in names:
            rs = dict((l, v) for l, _, v in prof_rows(n)[0]); vals.append(rs.get(lab, 0))
        rows.append(f'<tr><td class="l">{E(lab)}</td>' + "".join(f"<td>{v:.1f}</td>" for v in vals) + "</tr>")
    tots = [sum(v for _, _, v in prof_rows(n)[0]) for n in names]
    rows.append('<tr><td class="l"><b>sampled in all</b></td>' + "".join(f"<td><b>{v:.1f}</b></td>" for v in tots) + "</tr>")
    return f'<div class="wrap"><table class="nums"><thead><tr><th class="l">ms of samples, by script</th>{head}</tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>"

def t_frames():
    rows = []
    for k in SC:
        for w in WAYS + ["js again"]:
            v = frame(k, w); lo, hi = frng(k, w); d = T["frame"][k][w]["summary"]["draw"]["median"]
            rows.append(f'<tr><td class="l">{E(SCN[k])}</td><td class="l">{E(WAY.get(w, "1 · all JavaScript, again, last"))}</td><td><b>{v:.3f}</b></td><td>{lo:.3f} to {hi:.3f}</td><td>{d:.3f}</td><td>{"1" if w == "js" else fx(v / frame(k, "js"))}×</td><td>{1000 / v:,.0f}</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">scene</th><th class="l">build</th><th>ms a frame (median)</th><th>its rounds, fastest to slowest</th><th>of which draw()</th><th>× all JS</th><th>fps</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')

def t_sky():
    rows = []
    for k in SC:
        for w in WAYS:
            whole = sky(k, w, "whole"); lo, hi = srng(k, w, "whole"); c = sky(k, w, "compute"); p = sky(k, w, "paint") if w != "js" else None
            rows.append(f'<tr><td class="l">{E(SCN[k])}</td><td class="l">{E(WAY[w])}</td><td><b>{whole:.3f}</b></td><td>{lo:.3f} to {hi:.3f}</td><td>{c:.3f}</td><td>{"" if p is None else f"{p:.3f}"}</td>'
                        f'<td>{"1" if w == "js" else fx(whole / sky(k, "js", "whole"))}×</td><td>{"1" if w == "js" else fx(c / sky(k, "js", "compute"))}×</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">scene</th><th class="l">build</th><th>the sky, ms a frame</th><th>its rounds</th><th>its own computing</th><th>the page’s replay</th><th>× all JS</th><th>own computing × JS’s</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')

def t_pixels():
    rows = []
    for k in SC:
        c = pix["component"][k]; fr = pix["frame"][k]
        for w, lab in (("list", WAY["list"]), ("act", WAY["act"])):
            rows.append(f'<tr><td class="l">{E(SCN[k])}</td><td class="l">{E(lab)}</td><td>{len(c)}</td><td>{max(x[w]["differ"] for x in c)}</td><td>{max(x[w]["maxDiff"] for x in c)}</td><td>{fr[w]["differ"]}</td><td>{fr[w]["maxDiff"]}</td></tr>')
        rows.append(f'<tr><td class="l">{E(SCN[k])}</td><td class="l">1 · all JavaScript, drawn again</td><td></td><td></td><td></td><td>{fr["jsAgain"]["differ"]}</td><td>{fr["jsAgain"]["maxDiff"]}</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">scene</th><th class="l">against all JavaScript</th><th>sky alone: frames</th><th>pixels differing (most in a frame)</th><th>largest difference</th><th>whole frame: pixels differing</th><th>largest difference</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')

def t_census():
    rows = []
    for k in SC:
        c = cen[k]
        rows.append(f'<tr><td class="l">{E(SCN[k])}</td><td>{c["st"]:g}</td><td>{c["clouds"]:,}</td><td>{c["byKind"].get("CloudAt", 0)}</td><td>{", ".join(str(x) for x in c["polygonCorners"])}</td><td>{c["shapes"]}</td><td>{c["numbers"]}</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">scene</th><th>how stormy</th><th>clouds looked at</th><th>cloud pictures drawn</th><th>hills’ corners</th><th>shapes in the list</th><th>numbers in the buffer</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')

def pictures():
    o = ['<div class="pics75">']
    for k in SC:
        o.append(f'<figure><img src="img/sky-{k}.webp" alt="The sky alone, {E(SCN[k])}: drawn by Hazel’s command buffer, every pixel the same as all JavaScript’s" loading="lazy" width="800" height="450"><figcaption>the sky alone, {E(SCN[k])}</figcaption></figure>')
        o.append(f'<figure><img src="img/frame-{k}.webp" alt="The whole frame, {E(SCN[k])}" loading="lazy" width="800" height="450"><figcaption>the whole frame, {E(SCN[k])}</figcaption></figure>')
    o.append('</div>'); return "".join(o)

def t_split():
    """the compiled sky's own samples by function (drivers/split_profiles.py), in the compute profiles"""
    if not SPLIT or "functions" not in SPLIT: return ""
    rows = []
    for name, fns in SPLIT["functions"].items():
        if "-compute-" not in name: continue
        tot = sum(fns.values())
        rows.append(f'<tr><td class="l">{E(name)}</td>' + "<td class=\"l\">" + "; ".join(f"{E(k)} {v:.1f}" for k, v in list(fns.items())[:8]) + f"</td><td>{tot:.1f}</td></tr>")
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">profile</th><th class="l">the compiled sky’s samples, by the Hazel function they are in (ms)</th><th>in all</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>")

HAND = json.load(open(os.path.join(DATA, "node-hand.json"))) if os.path.exists(os.path.join(DATA, "node-hand.json")) else None
RUNS = json.load(open(os.path.join(DATA, "runs.json"))) if os.path.exists(os.path.join(DATA, "runs.json")) else []
def t_hand():
    if not HAND: return ""
    names = [v["name"] for v in HAND["scenes"]["storm"]["variants"]]
    rows = [f'<tr><td class="l">the all-JavaScript sky’s own computing (its canvas a stub)</td>' + "".join(f'<td>{HAND["scenes"][k]["jsMs"] * 1000:.1f} µs</td>' for k in ("storm", "land")) + "</tr>"]
    for i, n in enumerate(names):
        rows.append(f'<tr><td class="l">{"Hazel’s part, " if i == 0 else "… "}{E(n)}</td>' + "".join(f'<td>{HAND["scenes"][k]["variants"][i]["ms"] * 1000:.1f} µs <span class="x">{HAND["scenes"][k]["variants"][i]["x"]:.2f}×</span></td>' for k in ("storm", "land")) + "</tr>")
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">Node on the laptop, a frame of the sky, the median of 9 rounds of 2,000</th><th>a storm, up in the sky</th><th>on the land</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')
def t_runs():
    if not RUNS: return ""
    rows = []
    for r in RUNS:
        sm = r["summary"]; rng = lambda key, part: f'{min(sm[k][part][key] for k in SC):.2f} to {max(sm[k][part][key] for k in SC):.2f}'
        again = f'{min(sm[k]["frame"]["jsAgain"] / sm[k]["frame"]["js"] for k in SC):.2f} to {max(sm[k]["frame"]["jsAgain"] / sm[k]["frame"]["js"] for k in SC):.2f}'
        rows.append(f'<tr><td class="l">{r["run"]}{" (these figures)" if r["run"] == RUN else ""}</td><td class="l">{r["commit"]}</td><td class="l">{E(r["cpu"])}</td><td>{r["rounds"]} × {r["frames"]}</td><td>{r["pixelsDiffering"]}</td>'
                    f'<td>{rng("xAct", "sky")}</td><td>{rng("xList", "sky")}</td><td>{rng("xActCompute", "sky")}</td><td>{rng("xListCompute", "sky")}</td><td>{rng("xAct", "frame")}</td><td>{rng("xList", "frame")}</td><td>{again}</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">run</th><th class="l">commit</th><th class="l">the runner’s processor</th><th>rounds × frames</th><th>pixels differing, most</th>'
            '<th>sky: 3 × JS</th><th>sky: 2 × JS</th><th>Hazel’s part: 3</th><th>Hazel’s part: 2</th><th>frame: 3 × JS</th><th>frame: 2 × JS</th><th>frame: JS again</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>')
if HAND:
    hs, hl = HAND["scenes"]["storm"]["variants"], HAND["scenes"]["land"]["variants"]
    N.update({"hand_as": f'{hs[0]["x"]:.2f} and {hl[0]["x"]:.2f}', "hand_fields": f'{hs[2]["x"]:.2f} and {hl[2]["x"]:.2f}', "hand_nth": f'{hs[3]["x"]:.2f} and {hl[3]["x"]:.2f}',
              "hand_steps": f'{hs[4]["x"]:.2f} and {hl[4]["x"]:.2f}', "hand_builtins": f'{hs[1]["x"]:.2f} and {hl[1]["x"]:.2f}', "hand_views": str(HAND["views"]), "hand_node": HAND["node"]})
N["runs_n"] = str(len(RUNS))
if SPLIT:
    def bs(n, k): return SPLIT[n]["byScript"].get(k, 0)
    def hz_part(n): return sum(v for k, v in SPLIT[n]["byScript"].items() if k not in ("the check's loop", "the browser (program)"))
    pa, pl, pj = "storm-compute-act", "storm-compute-list", "storm-compute-js"
    js_own = bs(pj, "the page (world/app.js)") + bs(pj, "collector")
    N.update({"p_cx_share": f'{100 * SPLIT["functions"][pa]["cx"] / bs(pa, "the compiled sky (Hazel's program)"):.0f}',
              "p_conv_share": f'{100 * bs(pa, "converters") / hz_part(pa):.0f}', "p_conv_share_l": f'{100 * bs(pl, "converters") / hz_part(pl):.0f}',
              "p_comp_x": f'{bs(pa, "the compiled sky (Hazel's program)") / bs(pj, "the page (world/app.js)"):.2f}',
              "p_act_x": f'{hz_part(pa) / js_own:.2f}', "p_list_x": f'{hz_part(pl) / js_own:.2f}'})
N["run1"], N["run2"] = (str(RUNS[0]["run"]), str(RUNS[1]["run"])) if len(RUNS) >= 2 else ("", "")
# ---- section 8: inside cx (Matthew, 2026-11-30: "which function?", then "please add these details ... as a new section")
import figs075cx as FCX
CX_DECK, CX_FAIR = 420, 900   # (Sky.clouds: the storm's deck; the fair clouds at three depths, 190 + 340 + 370)
CX_CALLS = {"storm": CX_FAIR + CX_DECK, "land": CX_FAIR}
def cx_frames(name): return (len((R["profiles"].get(name) or {}).get("rounds") or []) + 1) * R["frames"]   # (each profile's block: one warming round and its rounds)
def t_cx():
    if not SPLIT or "functions" not in SPLIT: return ""
    rows = []
    for k in ("storm", "land"):
        for w in ("act", "list"):
            n = f"{k}-compute-{w}"; fns = SPLIT["functions"].get(n) or {}; tot = sum(fns.values()); fr = cx_frames(n); cx = fns.get("cx", 0)
            rest = "; ".join(f"{E(f)} {v / tot * 100:.0f}%" for f, v in list(fns.items()) if f != "cx" and v / tot >= 0.005)
            rows.append(f'<tr><td class="l">{E(SCN[k])}</td><td class="l">{E(WAY[w])}</td><td><b>{cx:.1f}</b></td><td>{cx / tot * 100:.0f}%</td><td>{cx / fr * 1000:.1f}</td><td>{CX_CALLS[k]:,}</td><td>{cx / fr / CX_CALLS[k] * 1e6:.0f}</td><td class="l">{rest}</td></tr>')
    for k in ("storm", "land"):
        n = f"{k}-compute-js"; pj = SPLIT[n]["byScript"].get("the page (world/app.js)", 0); fr = cx_frames(n)
        rows.append(f'<tr><td class="l">{E(SCN[k])}</td><td class="l">1 · all JavaScript: the whole sky’s own computing</td><td>{pj:.1f}</td><td></td><td>{pj / fr * 1000:.1f}</td><td></td><td></td><td class="l">the page’s samples, every part of its sky</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">scene</th><th class="l">profile of the computing alone</th><th>cx’s own samples, ms</th><th>of the compiled sky’s</th><th>µs a frame</th><th>calls a frame</th><th>ns a call</th><th class="l">the compiled sky’s other functions</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')
if SPLIT and "functions" in SPLIT:
    _f = lambda n, fn="cx": (SPLIT["functions"].get(n) or {}).get(fn, 0)
    _pf = lambda k: _f(f"{k}-compute-act") / cx_frames(f"{k}-compute-act") * 1000   # (µs a frame)
    _js = lambda k: SPLIT[f"{k}-compute-js"]["byScript"].get("the page (world/app.js)", 0) / cx_frames(f"{k}-compute-js") * 1000
    N.update({"cx_us_storm": f"{_pf('storm'):.0f}", "cx_us_land": f"{_pf('land'):.0f}",
              "cx_ns_storm": f"{_pf('storm') / CX_CALLS['storm'] * 1000:.0f}", "cx_ns_land": f"{_pf('land') / CX_CALLS['land'] * 1000:.0f}",
              "cx_js_us_storm": f"{_js('storm'):.0f}", "cx_js_us_land": f"{_js('land'):.0f}",
              "cx_of_js_storm": f"{_pf('storm') / _js('storm') * 100:.0f}", "cx_of_js_land": f"{_pf('land') / _js('land') * 100:.0f}",
              "cx_share_land": f"{100 * _f('land-compute-act') / sum((SPLIT['functions'].get('land-compute-act') or {}).values()):.0f}",
              "cx_calls_storm": f"{CX_CALLS['storm']:,}", "cx_calls_land": f"{CX_CALLS['land']:,}", "cx_frames": f"{cx_frames('storm-compute-act'):,}"})
    FIG_CX = FCX.fig_cx(CX_CALLS["storm"], CX_CALLS["land"], _pf("storm") / CX_CALLS["storm"] * 1000)
else: FIG_CX = '<p class="note">(not in this run)</p>'
FIG = {"t_hand": t_hand(), "t_runs": t_runs(), "fig_layers": F.fig_layers(), "fig_place": F.fig_place(), "fig_ways": F.fig_ways(cen["sky"]), "pictures": pictures(), "fig_frames": fig_frames(), "fig_sky": fig_sky(),
       "fig_prof_compute": fig_prof("compute", "storm"), "fig_prof_frame": fig_prof("frame", "land"),
       "t_frames": t_frames(), "t_sky": t_sky(), "t_pixels": t_pixels(), "t_census": t_census(),
       "t_prof_compute": t_prof("compute", "storm"), "t_prof_frame": t_prof("frame", "land"), "t_split": t_split(), "t_cx": t_cx(), "fig_cx": FIG_CX}
FIG.update(N)
FIG.update(GR.entries(FG))
body = open(os.path.join(HERE, "body.html"), encoding="utf-8").read()
body = body.replace("{{part_ground}}", open(os.path.join(HERE, "parts", "ground.html"), encoding="utf-8").read())
body = body.replace("{{part_water}}", open(os.path.join(HERE, "parts", "water.html"), encoding="utf-8").read())   # (part three, 2026-11-30)
for k, v in FIG.items(): body = body.replace("{{" + k + "}}", str(v))
body = body.replace("{{updated}}", updated)
left = re.findall(r"\{\{(\w+)\}\}", body); assert not left, left
TITLE = "Gnome World’s Drawing in Hazel: Twenty-Seven Parts, from the Sky to the Gnome"
GN = GR.N
DESC = (f"Twenty-seven components of Gnome world’s drawing ported from JavaScript to Hazel, the sky, the ground, the open water, the walls, the tunnels, the land’s top, the rooms, the ladders, platforms, hatches and rope bridges, the beavers’ lodges and dams, the village’s works, the rivers’ plants, the dark under the ground, the weather, the boulders, hearts and flying bits, the coins and rainbow clouds, the flowers, the mushrooms and piles of logs, and the creatures: the caverns’ bats and fish, the frogs and bugs, the birds, the squirrels and beavers, the rabbits, the villagers, the magic carpet and the jellyfish, the gnome himself, facing us and from the side, and Clover ridden and the flocks up in the sky, so every creature, each drawing every pixel the same as Gnome world all in JavaScript, and each now a choice in the game’s Hazel/JS Balance. "
        f"What makes them fast is Hazel’s new arrays, cells and actions: the drawing reads the world’s own arrays in place and writes the canvas’s calls into the page’s own Float32Array, with no list copied either way. "
        f"The sky, written two ways, takes {N['skx_act_span']} times the all-JavaScript sky’s time as a command buffer an action writes into the page’s Float32Array, and {N['skx_list_span']} times as a display list. "
        f"The ground’s tiles, an action reading the world’s own arrays and writing the canvas’s calls as numbers, takes {GN['gx_act_land_under']} times; whole frames with the ground and the sky in Hazel, {GN['gfx_both_span']} times. "
        f"Hazel’s own part is what is off: {N['skcx_act_span']} times JavaScript’s own computing for the sky, {GN['g_px_land']} to {GN['g_px_under']} for the ground, {GN['g_fm_share']}% of that one builtin, float_mod, called through the builtins’ table."
        f" The open water, the third, takes 1.02 to 1.13 times the all-JavaScript water’s time; the walls, pictures the page keeps placed by Hazel, 1.03 to 1.045 times; the tunnels, 1.04 to 1.05 times; the land’s top, 1.22 times, and porting it found a bug in the page’s topsoil colour; the rooms, 1.07 times; the ladders and bridges, 0.014 ms more a frame; the lodges and dams, 1.03 times; the village’s works and its smoke, 1.05 times; the rivers’ plants, 1.20 times, and 1.24 with the lilies over the water; the dark, written into the page’s picture in place, 1.04 times; the rain and falling leaves, 1.11 times; the boulders, hearts and flying bits 1.74 times (0.07 ms a frame more), where handing over 240 fresh records a frame costs more than drawing them; the coins and rainbows, 1.04 times; the flowers, 1.18 times; the mushrooms and piles, 1.15 times. The creatures: the caverns with their bats and fish, 1.5 times, their 32-bit hash built of whole-number sums since Hazel has no bit operations; the frogs and bugs, 1.01 times with the page’s birds between; the birds, 1.56 times, most of it the page replaying 25,000 calls; the squirrels and beavers, 0.06 ms more a frame; the rabbits, 1.33 times; the villagers, 1.47 times; the carpet and the jellyfish, 0.075 ms more a frame; the gnome, about 1.4 times, facing us and from the side.")

# (2026-12-01) the card's blurb, at most 50 words, from blurbs.json: the page's description too
sys.path.insert(0, os.path.join(ROOT, "tools")); import blurbs as BLURBS; DESC = BLURBS.get("075") or DESC
EXTRA = EXTRA73 + F.EXTRA + """
  svg .bar-hzc { fill: var(--fcomp); }
"""
MARK = '<svg width="0" height="0" style="position:absolute"><defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path class="ahd" d="M0 0 L10 5 L0 10 z"/></marker></defs></svg>'
body = body.replace("<main>", "<main>" + MARK, 1)
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(DESC)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body)

def thumb(mode):
    base = ".h{fill:#1f2328;font:700 15px system-ui,sans-serif}.m{fill:#5b6470;font:10px system-ui,sans-serif}.k{fill:#1f2328;font:700 11px system-ui,sans-serif}.a{fill:#2e9e5b}.d{fill:#6d28d9}.e{fill:#eb6834}.c1{fill:#b9c8db}.c2{fill:#fff}.s{fill:#5fa8e0}"
    dark = ".h{fill:#e8e6e3}.m{fill:#a2a9b3}.k{fill:#e8e6e3}.a{fill:#4ade80}.d{fill:#c4b5fd}.e{fill:#fb923c}"
    style = base + ("\n" + dark if mode == "dark" else "\n@media (prefers-color-scheme: dark) {" + dark + "}" if mode == "auto" else "")
    out = []; rows = [("the sky, all JavaScript", "a", 1.0), ("the sky in Hazel", "e", sky("storm", "act", "whole") / sky("storm", "js", "whole")),
                      ("the ground, all JavaScript", "a", 1.0), ("the ground in Hazel", "e", GR.gl("under", "act") / GR.gl("under", "js"))]
    for i, (lab, cls, x) in enumerate(rows):
        y = 62 + i * 30 + (8 if i >= 2 else 0); w = 150 * x / 1.2
        out.append(f'<text class="m" x="16" y="{y - 4}">{lab}</text><rect class="{cls}" x="16" y="{y}" width="{w:.1f}" height="11"/><text class="k" x="{22 + w:.1f}" y="{y + 10}">{x:.2f}×</text>')
    cl = '<g transform="translate(232 40)"><circle class="c1" cx="20" cy="22" r="13"/><circle class="c1" cx="40" cy="18" r="17"/><circle class="c1" cx="60" cy="24" r="11"/><rect class="c1" x="10" y="26" width="58" height="9"/><circle class="c2" cx="18" cy="19" r="10"/><circle class="c2" cx="38" cy="14" r="13"/><circle class="c2" cx="58" cy="21" r="8"/></g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200">\n<style>{style}\n</style>\n'
            '<text class="h" x="16" y="26">Gnome world’s drawing in Hazel</text>\n<text class="m" x="16" y="42">the sky and the ground, a frame, against all JavaScript</text>\n'
            + cl + "".join(out) + '\n<text class="m" x="16" y="192">every pixel the same</text>\n</svg>\n')
os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
for name, mode in [("thumb-light.svg", "light"), ("thumb-dark.svg", "dark"), ("thumb.svg", "auto")]: open(os.path.join(HERE, "img", name), "w").write(thumb(mode))
META = {
  "hazel": "hazelgrove/hazel trial/915-cells-speed 1b6ff6fef0 (^report(74)'s faster action mode, on trial/915-cells): its library at build.hazel.org/trial/915-cells-speed/hazel-lib.js, which the page loads with ?libat=trial/915-cells-speed",
  "examples": f"hazeljs-examples trial/908-drawing {COMMIT[:10]}, from trial/916-js-baseline fda3207: world/draw/preamble.hz and world/draw/Sky.hz (the sky in Hazel, its types), world/app.js (skyLayerJS, the sky moved whole from draw(); SKYH, skyBuild, skyLayer, skyPaintList, skyPaintBuf; ?sky=js|list|act; test hooks), node/sky-check.mjs, node/sky-frames.mjs, node/sky-frames-page.js, .github/workflows/sky-frames.yml",
  "build 1": "all JavaScript: the page with ⚡ (every rule the page's JavaScript) and every Hazel switch off; the sky by skyLayerJS",
  "build 2": "the same page, the sky by Sky.shapes (a display list, compiled by hazel-jit in the page) painted by skyPaintList",
  "build 3": "the same page, the sky by Sky.paint (an action writing a Float32Array command buffer, compiled in action mode) replayed by skyPaintBuf",
  "build 4": f"the same page at hazeljs-examples trial/908-drawing {GR.G['commit'][:10]}, the ground by Ground.paint (an action on the world's arrays mat and shape as they are, writing the canvas's calls as numbers into a Float32Array) replayed by replayCalls; the sky the page's",
  "build 5": "build 4's ground and build 3's sky",
  "build 22": "hazeljs-examples 0.0.198 (main 13687e4, measured on trial/908-ports): the mushrooms and piles of logs by Props.shrooms and Props.piles, replayed by replayCalls; on the default library (hazelgrove/hazel 09051be2fa); node/props-check.mjs, node/props-frames.mjs",
  "build 21": "hazeljs-examples 0.0.196 (main 171922c, measured on trial/908-ports): the flowers by Flowers.paint (calls 43 scale, 44 a petal may fly off by the page's dice), replayed by replayCalls; on the default library (hazelgrove/hazel 09051be2fa); node/flowers-check.mjs, node/flowers-frames.mjs",
  "build 20": "hazeljs-examples 0.0.195 (main c4be638, measured on trial/908-ports): the coins, rainbow clouds and beams by Magic.coins and Magic.rainbows (call 42, a fill fading along a line; the page forgets faded beams itself), replayed by replayCalls; on the default library (hazelgrove/hazel 09051be2fa); node/magic-check.mjs, node/magic-frames.mjs",
  "build 19": "hazeljs-examples 0.0.194 (main 87a1104, measured on trial/908-ports): the ladders up the great trees by Fixtures.trees (the page's sway and treePush worked out in Hazel), with the fixtures; on the default library (hazelgrove/hazel 09051be2fa); node/fixtures-check.mjs, node/fixtures-frames.mjs",
  "build 18": "hazeljs-examples 0.0.193 (main e5cfa25, measured on trial/908-ports): the boulders and hearts by Bits.paint (call 41, a radial glow, its middle and reach as two 32-bit floats each), the bits flying by Bits.bits; on the default library (hazelgrove/hazel 09051be2fa); node/bits-check.mjs, node/bits-frames.mjs",
  "build 17": "hazeljs-examples 0.0.192 (main 0fd9481, measured on trial/908-ports): the lilies' pads and the lotuses over the water by Plants.over (call 40, a fill fading along a petal; translate, rotate and a lotus's place told back as two 32-bit floats each), with the plants; on the default library (hazelgrove/hazel 09051be2fa); node/plants-check.mjs, node/plants-frames.mjs",
  "build 16": "hazeljs-examples 0.0.191 (main ab27935, measured on trial/908-ports): the rain and the leaves by Weather.rain and Weather.leaves, the leaves' translate and rotate as two 32-bit floats each (calls 38, 39), replayed by replayCalls; on the default library (hazelgrove/hazel 09051be2fa); node/weather-check.mjs, node/weather-frames.mjs",
  "build 15": "hazeljs-examples 0.0.190 (main 9cc20d3, measured on trial/908-ports): the dark under the ground by Dark.paint, writing the page's ImageData bytes in place (top and surf0 copied into Int32Arrays each frame); on the default library (hazelgrove/hazel 09051be2fa); node/dark-check.mjs, node/dark-frames.mjs",
  "build 14": "hazeljs-examples 0.0.189 (main 65affc7, measured on trial/908-ports): the rivers' plants by Plants.paint (calls 32 to 37: line cap, bezier, translate, rotate, a lotus's place told back), replayed by replayCalls; each drawing module built with only the preamble's types it names (preambleFor); on the default library (hazelgrove/hazel 09051be2fa); node/plants-check.mjs, node/plants-frames.mjs",
  "build 13": "hazeljs-examples 0.0.188 (main 1d97cf7, measured on trial/908-ports): the village's works by Works.paint, the porches, ducts' caps, pipes and beams and the smoke (calls 28 to 31: arc, ellipse, a fill fading down, the smoke's grey by its age), replayed by replayCalls, on the default library (hazelgrove/hazel 09051be2fa); node/works-check.mjs, node/works-frames.mjs",
  "build 12": "hazeljs-examples 0.0.187 (main 1a97c05, measured on trial/908-ports): the lodges and dams by Lodges.paint, the lodges' kept pictures by number (call 26), the logs as rounded rectangles (call 27), replayed by replayCalls, on the default library (hazelgrove/hazel 09051be2fa); node/lodges-check.mjs, node/lodges-frames.mjs",
  "build 11": "hazeljs-examples 0.0.186 (main 93dc75b, measured on trial/908-ports): the fixtures by Fixtures.paint (pi handed in), replayed by replayCalls, on the default library (hazelgrove/hazel 09051be2fa); node/fixtures-check.mjs, node/fixtures-frames.mjs",
  "build 10": "hazeljs-examples 0.0.185 (main 7a9d619, measured on trial/908-ports): the rooms by Rooms.paint, the page's drawThing by number with whole numbers (call 25), replayed by replayCalls; on the default library (hazelgrove/hazel 09051be2fa); node/rooms-check.mjs, node/rooms-frames.mjs",
  "build 9": "hazeljs-examples 0.0.184 (main 992ca92, measured on trial/908-ports): the land's top by Surface.paint, replayed by replayCalls (calls 19 to 24 added), the topsoil's colour fixed in both ways; on the default library (hazelgrove/hazel 09051be2fa); node/surface-check.mjs, node/surface-frames.mjs",
  "build 8": "hazeljs-examples 0.0.183 (main 1b7607f, measured on trial/908-ports): the tunnels by Tunnels.paint (two passes, the page's roots between, the edges' pictures placed by number) replayed by replayCalls, on the default library (hazelgrove/hazel 09051be2fa); node/tunnels-check.mjs, node/tunnels-frames.mjs",
  "build 7": "hazeljs-examples 0.0.182 (main 7638a1d, measured on trial/908-ports): the walls by Walls.paint (which kept picture on which tile, from mat and bg as they are) replayed by replayCalls, on the default library (hazelgrove/hazel 09051be2fa); node/walls-check.mjs, node/walls-frames.mjs",
  "build 6": "hazeljs-examples 0.0.181 (main 4261bbb, measured on trial/908-ports): the open water by OpenWater.paint (an action on mat, shape and wat as they are) replayed by replayCalls, on the default library build.hazel.org/hazeljs (hazelgrove/hazel 09051be2fa); node/water-check.mjs, node/water-frames.mjs",
  "measures": "ms a frame: a round of N frames timed as a whole on the page's real clock (performance.now, 0.1 ms grain), divided by N; each frame's drawing finished inside its time (getImageData of one pixel); the median of the rounds. Whole frames: draw() and its finishing, the frame's clock a sixtieth of a second on each. The sky alone: skyLayerJS, or Hazel's call and the page's replay, on the page's canvas. Own computing: JavaScript's sky with its canvas a stub, or Hazel's call alone. Pixels: getImageData of each, every channel of every pixel compared.",
}
json.dump({"title": TITLE, "blurb": DESC, "builds": META, "machine": MACHINE, "runs": {"sky-frames": f"sky-frames.yml run {RUN} (hazeljs-examples {COMMIT[:10]}); the earlier runs in data/runs.json", "ground-frames": f"ground-frames.yml run {GR.G['run']} (hazeljs-examples {GR.G['commit'][:10]}); its first run {GR.G.get('failedRun')} stopped: Ground.hz did not build in Chrome", "node-hand": "drivers/hand_variants.mjs on the laptop, Node " + (HAND or {}).get("node", "?") + ": not a build of the page"},
           "files": ["data/ground-frames.json", "data/ground-check.json", "drivers/stage_ground.py", "ground075.py", "figs075g.py", "parts/ground.html", "data/sky-frames.json", "data/sky-check.json", "data/profile-split.json", "data/node-hand.json", "data/runs.json", "data/machine.txt", "drivers/stage_run.py", "drivers/split_profiles.py", "drivers/hand_variants.mjs", "gen075.py", "figs075.py", "figs075cx.py"]},
          open(os.path.join(DATA, "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 075/index.html;", updated)
for k in sorted(N): print(f"  {k}: {N[k]}")
