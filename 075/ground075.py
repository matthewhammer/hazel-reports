"""^report(75) part two, the ground: the numbers, figures and tables from the ground-frames run (data/ground-frames.json, staged by
drivers/stage_ground.py) and its call check (data/ground-check.json). gen075.py imports it and puts its entries into the page."""
import html, json, os

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
E = lambda s: html.escape(str(s), quote=True)
G = json.load(open(os.path.join(DATA, "ground-frames.json")))
GC = json.load(open(os.path.join(DATA, "ground-check.json")))
SC = ["land", "under", "deep"]
SCN = {"land": "on the land", "under": "under the land", "deep": "deep down"}
KIND = {"1": "soil", "2": "clay", "3": "sand", "4": "sandstone", "5": "shale", "6": "limestone", "7": "granite"}
T = G["times"]
def gl(k, way, part="whole"): return T["component"][k][way]["summary"][part]["median"]
def glr(k, way, part="whole"): s = T["component"][k][way]["summary"][part]; return s["min"], s["max"]
def fr(k, way): return T["frame"][k][way]["summary"]["frame"]["median"]
def frr(k, way): s = T["frame"][k][way]["summary"]["frame"]; return s["min"], s["max"]
fx = lambda x: f"{x:.2f}"
def span(vals): lo, hi = min(vals), max(vals); return fx(lo) if fx(lo) == fx(hi) else f"{fx(lo)} to {fx(hi)}"
MACHINE = G.get("machine", [])
CPU = MACHINE[1].split(":", 1)[1].strip() if len(MACHINE) > 1 and ":" in MACHINE[1] else "?"
CHROME = MACHINE[3].replace("Google Chrome", "").strip() if len(MACHINE) > 3 else "?"
cen = G["census"]; pix = G["pixels"]

# ---- the profiles: Hazel's part and JavaScript's own computing, by the samples (the round's clock is too coarse for them)
P = G["profiles"]
OUT = ("the check's loop", "the browser (program)")
def part(name): return sum(v for k, v in P[name]["byScript"].items() if k not in OUT)
def js_own(k): b = P[f"{k}-compute-js"]["byScript"]; return b.get("the page (world/app.js)", 0) + b.get("collector", 0)
def fns(name):
    out = {}
    for k, v in P[name]["byFunction"].items():
        scr, fn = k.split(" · ", 1)
        if scr in OUT: continue
        lab = ("float_mod, through the builtins’ table" if fn == "float_mod" else "float_of_int, through the table" if fn == "float_of_int" else "$R.c2, the table’s call of two numbers" if fn == "c2"
               else "the compiled ground (paint)" if scr.startswith("the compiled ground") else "the collector" if scr == "collector" else "the converters at the call ($ACT)" if scr == "converters"
               else "the page (groundCall)" if scr.startswith("the page") else "other")
        out[lab] = out.get(lab, 0) + v
    return out
FU = fns("under-compute-act"); FL = fns("land-compute-act"); HU = part("under-compute-act"); HL = part("land-compute-act")
FR = {k: part(f"{k}-frame-ground") for k in ("land", "under")}
def hz_in_frame(k):
    b = P[f"{k}-frame-ground"]["byScript"]
    return sum(b.get(x, 0) for x in ("Hazel's runtime ($R)", "the compiled ground (Hazel's program)", "converters")) / FR[k]

N = {
  "g_run": str(G["run"]), "g_failed": str(G.get("failedRun") or ""), "g_commit": G["commit"][:7], "g_cpu": E(CPU), "g_chrome": E(CHROME),
  "g_rounds": str(G["rounds"]), "g_frames": str(G["frames"]), "g_tour": f"{G['tour']['steps']:,}", "g_seed": str(G["page"]["seed"]),
  "g_build_ms": str(G["build"]["ground"]["ms"]), "g_sky_build_ms": str(G["build"]["sky"]["ms"]),
  "g_views": str(sum(len(pix["component"][k]) for k in SC)), "g_pixels": f"{pix['component']['land'][0]['act']['pixels']:,}",
  "g_ck_views": str(GC["tally"]["views"]), "g_ck_calls": f"{GC['tally']['calls']:,}", "g_ck_f32": str(GC["tally"]["sameF32"]), "g_ck_same": str(GC["tally"]["same"]),
  "g_ck_numbers": f"{GC['tally']['numbers']:,}", "g_col_differ": str(GC["colours"]["differ"]), "g_col_ms": f"{GC['colours']['ms']:.1f}",
}
comp_differ = max(c["act"]["differ"] for k in SC for c in pix["component"][k])
frame_differ = max(pix["frame"][k][w]["differ"] for k in SC for w in ("ground", "both", "jsAgain"))
N["g_all_same"] = "every pixel the same" if comp_differ == 0 and frame_differ == 0 else "NOT every pixel the same"
N["g_all_same_cap"] = N["g_all_same"][0].upper() + N["g_all_same"][1:]
N["gx_act_span"] = span([gl(k, "act") / gl(k, "js") for k in SC]); N["gx_again_span"] = span([gl(k, "js again") / gl(k, "js") for k in SC])
N["gx_act_land_under"] = span([gl(k, "act") / gl(k, "js") for k in ("land", "under")])
N["gd_act_land_under"] = f"{min(gl(k, 'act') - gl(k, 'js') for k in ('land', 'under')):.3f} to {max(gl(k, 'act') - gl(k, 'js') for k in ('land', 'under')):.3f}"
N["gfx_ground_span"] = span([fr(k, "ground") / fr(k, "js") for k in SC]); N["gfx_both_span"] = span([fr(k, "both") / fr(k, "js") for k in SC]); N["gfx_again_span"] = span([fr(k, "js again") / fr(k, "js") for k in SC])
N["g_js_span"] = f"{min(gl(k, 'js') for k in SC):.2f} to {max(gl(k, 'js') for k in SC):.2f}"
N["g_fr_span"] = f"{min(fr(k, 'js') for k in SC):.2f} to {max(fr(k, 'js') for k in SC):.2f}"
N["g_share"] = f"{min(gl(k, 'js') / fr(k, 'js') for k in SC) * 100:.0f} to {max(gl(k, 'js') / fr(k, 'js') for k in SC) * 100:.0f}"
N["g_jsc_span"] = f"{min(gl(k, 'js', 'compute') for k in SC) * 1000:.0f} to {max(gl(k, 'js', 'compute') for k in SC) * 1000:.0f}"
N["g_actc_span"] = f"{min(gl(k, 'act', 'compute') for k in SC) * 1000:.0f} to {max(gl(k, 'act', 'compute') for k in SC) * 1000:.0f}"
N["g_px_land"], N["g_px_under"] = fx(HL / js_own("land")), fx(HU / js_own("under"))
N["g_fm_share"] = f"{100 * FU['float_mod, through the builtins’ table'] / HU:.0f}"
N["g_table_share"] = f"{100 * (FU['float_mod, through the builtins’ table'] + FU.get('$R.c2, the table’s call of two numbers', 0) + FU.get('float_of_int, through the table', 0)) / HU:.0f}"
N["g_cg_share"] = f"{100 * FU['the compiled ground (paint)'] / HU:.0f}"; N["g_gc_share"] = f"{100 * FU['the collector'] / HU:.0f}"; N["g_conv_share"] = f"{100 * FU['the converters at the call ($ACT)'] / HU:.0f}"
N["g_hz_frame"] = f"{min(hz_in_frame(k) for k in ('land', 'under')) * 100:.1f} to {max(hz_in_frame(k) for k in ('land', 'under')) * 100:.1f}"
N["g_deep_again"] = fx(gl("deep", "js again") / gl("deep", "js")); N["g_deep_act"] = fx(gl("deep", "act") / gl("deep", "js"))
for k in SC:
    N[f"g_{k}_tiles"] = str(cen[k]["ground"]); N[f"g_{k}_nums"] = f"{cen[k]['numbers']:,}"
N["g_nums_span"] = f"{min(cen[k]['numbers'] for k in SC):,} to {max(cen[k]['numbers'] for k in SC):,}"
N["g_kb_max"] = f"{max(cen[k]['numbers'] for k in SC) * 4 / 1024:.0f}"
# (without float_mod's and float_of_int's calls through the table, and the arrays they make, what Hazel's part would be: an estimate from the samples)
est = (HU - FU["float_mod, through the builtins’ table"] - FU.get("$R.c2, the table’s call of two numbers", 0) - FU.get("float_of_int, through the table", 0)) / js_own("under")
N["g_est_x"] = f"{est:.1f}"

# ======================================================================================================================
def ticks(mx):
    step = next(st for st in [0.05, 0.1, 0.2, 0.25, 0.5, 1, 2, 5, 10] if mx / st <= 7)
    return [round(i * step, 4) for i in range(int(mx / step) + 1)]
WAYF = [("js", "1 · all JavaScript", "bar-js"), ("ground", "4 · the ground in Hazel", "bar-act"), ("both", "5 · the ground and the sky in Hazel", "bar-list")]
def fig_gframes():
    mx = max(max(frr(k, w)[1] for w, _, _ in WAYF + [("js again", "", "")]) for k in SC); X, Wb, LX = 250, 270, 530; sc = Wb / mx
    o = []; y = 40
    for k in SC:
        o.append(f'<text class="grp" x="8" y="{y + 4}">{E(SCN[k])}</text>'); y += 12
        for w, lab, cls in WAYF:
            v = fr(k, w); lo, hi = frr(k, w)
            o.append(f'<text class="lbl small" x="20" y="{y + 13}">{E(lab)}</text><rect class="{cls}" x="{X}" y="{y}" width="{v * sc:.1f}" height="18"/>')
            o.append(f'<line class="whisk" x1="{X + lo * sc:.1f}" y1="{y + 9}" x2="{X + hi * sc:.1f}" y2="{y + 9}"/>')
            o.append(f'<text class="lbl small" x="{LX}" y="{y + 13}">{v:.2f} ms' + ("" if w == "js" else f', {v / fr(k, "js"):.2f}×') + '</text>'); y += 24
        a = fr(k, "js again")
        o.append(f'<line class="floor75" x1="{X + a * sc:.1f}" y1="{y - 76}" x2="{X + a * sc:.1f}" y2="{y - 2}"/>')
        o.append(f'<text class="mut small" x="20" y="{y + 8}">all JavaScript measured again, last: {a:.2f} ms ({a / fr(k, "js"):.2f}×), the dashed line</text>'); y += 26
    for t in ticks(mx):
        o.insert(0, f'<line class="grid" x1="{X + t * sc:.1f}" y1="28" x2="{X + t * sc:.1f}" y2="{y - 10}"/><text class="mut small" x="{X + t * sc:.1f}" y="{y + 4}" text-anchor="middle">{t:g} ms</text>')
    return f'<svg viewBox="0 0 640 {y + 14}" role="img" aria-label="Whole frames, ms a frame, in three scenes: all JavaScript, the ground in Hazel, the ground and the sky in Hazel">' + "".join(o) + '</svg>'

def fig_galone():
    mx = max(max(gl(k, w) for w in ("js", "act", "js again")) for k in SC); X, Wb = 200, 300; sc = Wb / (mx * 1.05)
    o = []
    legend = [("bar-js", "JavaScript’s own computing (its canvas and paths stubs)"), ("bar-hzc", "Hazel’s part: the call, with its converters"), ("bar-paint", "the canvas: the calls and the drawing finished")]
    for i, (cls, name) in enumerate(legend):
        o.append(f'<rect class="{cls}" x="8" y="{6 + i * 17}" width="12" height="12"/><text class="mut small" x="26" y="{16 + i * 17}">{E(name)}</text>')
    y = 74
    for k in SC:
        o.append(f'<text class="grp" x="8" y="{y + 4}">{E(SCN[k])}</text>'); y += 12
        for w, lab in (("js", "1 · all JavaScript"), ("act", "4 · command buffer"), ("js again", "1 · again, last")):
            whole = gl(k, w); c = gl(k, w, "compute")
            o.append(f'<text class="lbl small" x="20" y="{y + 13}">{E(lab)}</text>')
            o.append(f'<rect class="{"bar-hzc" if w == "act" else "bar-js"}" x="{X}" y="{y}" width="{max(1, c * sc):.1f}" height="18"/><rect class="bar-paint" x="{X + c * sc:.1f}" y="{y}" width="{(whole - c) * sc:.1f}" height="18"/>')
            o.append(f'<text class="lbl small" x="{X + whole * sc + 6:.1f}" y="{y + 13}">{whole:.3f} ms' + ("" if w == "js" else f', {whole / gl(k, "js"):.2f}×') + '</text>'); y += 24
        y += 10
    for t in ticks(mx):
        o.insert(0, f'<line class="grid" x1="{X + t * sc:.1f}" y1="66" x2="{X + t * sc:.1f}" y2="{y - 10}"/><text class="mut small" x="{X + t * sc:.1f}" y="{y + 4}" text-anchor="middle">{t:g} ms</text>')
    return f'<svg viewBox="0 0 640 {y + 14}" role="img" aria-label="The ground alone, ms a frame: each way\'s own computing and the canvas\'s part">' + "".join(o) + '</svg>'

PF = [("float_mod, through the builtins’ table", "bar-rt"), ("$R.c2, the table’s call of two numbers", "bar-cross"), ("float_of_int, through the table", "bar-raster"),
      ("the compiled ground (paint)", "bar-hzc"), ("the collector", "bar-gc"), ("the converters at the call ($ACT)", "bar-native"), ("the page (groundCall)", "bar-paint"), ("other", "bar-other")]
def fig_gprof():
    rows = [("1 · all JavaScript, its own computing", {"the page (groundLayerJS)": P["under-compute-js"]["byScript"].get("the page (world/app.js)", 0), "the collector": P["under-compute-js"]["byScript"].get("collector", 0)}),
            ("4 · Hazel’s part", FU)]
    tot = max(sum(r[1].values()) for r in rows); X, Wb = 230, 340; sc = Wb / tot
    o = []; y = 10
    leg = PF[:7] + [("the page (groundLayerJS)", "bar-js")]
    for i, (lab, cls) in enumerate(leg):
        o.append(f'<rect class="{cls}" x="{8 + (i % 2) * 320}" y="{y + (i // 2) * 18}" width="12" height="12"/><text class="mut small" x="{26 + (i % 2) * 320}" y="{y + 10 + (i // 2) * 18}">{E(lab)}</text>')
    y = 92
    colour = dict(leg); colour["other"] = "bar-other"
    for lab, parts in rows:
        o.append(f'<text class="lbl small" x="8" y="{y + 13}">{E(lab)}</text>'); x = X
        order = [k for k, _ in leg if k in parts] + [k for k in parts if k not in dict(leg)]
        for k in order:
            v = parts[k]
            if v <= 0: continue
            o.append(f'<rect class="{colour.get(k, "bar-other")}" x="{x:.1f}" y="{y}" width="{v * sc:.1f}" height="18"><title>{E(k)}: {v:.1f} ms</title></rect>'); x += v * sc
        o.append(f'<text class="lbl small" x="{x + 6:.1f}" y="{y + 13}">{sum(parts.values()):.0f} ms</text>'); y += 30
    return f'<svg viewBox="0 0 650 {y + 4}" role="img" aria-label="The ground\'s own computing under the land, by function: JavaScript\'s and Hazel\'s part">' + "".join(o) + '</svg>'

def t_gcensus():
    rows = []
    for k in SC:
        c = cen[k]; kinds = ", ".join(f"{KIND[m]} {n}" for m, n in sorted(c["byKind"].items(), key=lambda x: -x[1]))
        rows.append(f'<tr><td class="l">{E(SCN[k])}</td><td>{c["tiles"]}</td><td>{c["ground"]}</td><td class="l">{E(kinds)}</td><td>{c["slopes"]}</td><td>{c["calls"].get("12", 0):,}</td><td>{c["numbers"]:,}</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">scene</th><th>tiles in view</th><th>tiles of ground</th><th class="l">of each kind</th><th>slopes</th><th>flecks and marks</th><th>numbers in the buffer</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')
def t_gpixels():
    rows = []
    for k in SC:
        c = pix["component"][k]; f = pix["frame"][k]
        rows.append(f'<tr><td class="l">{E(SCN[k])}</td><td>{len(c)}</td><td>{max(x["act"]["differ"] for x in c)}</td><td>{f["ground"]["differ"]}</td><td>{f["both"]["differ"]}</td><td>{f["jsAgain"]["differ"]}</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">scene</th><th>the ground alone: views</th><th>pixels differing (most in a view)</th><th>whole frame, build 4: pixels differing</th><th>build 5</th><th>build 1 drawn again</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')
def t_gframes():
    rows = []
    for k in SC:
        for w, lab in (("js", "1 · all JavaScript"), ("ground", "4 · the ground in Hazel"), ("both", "5 · the ground and the sky in Hazel"), ("js again", "1 · all JavaScript, again, last")):
            v = fr(k, w); lo, hi = frr(k, w); d = T["frame"][k][w]["summary"]["draw"]["median"]
            rows.append(f'<tr><td class="l">{E(SCN[k])}</td><td class="l">{E(lab)}</td><td><b>{v:.3f}</b></td><td>{lo:.3f} to {hi:.3f}</td><td>{d:.3f}</td><td>{"1" if w == "js" else fx(v / fr(k, "js"))}×</td><td>{1000 / v:,.0f}</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">scene</th><th class="l">build</th><th>ms a frame (median)</th><th>its rounds, fastest to slowest</th><th>of which draw()</th><th>× all JS</th><th>fps</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')
def t_galone():
    rows = []
    for k in SC:
        for w, lab in (("js", "1 · all JavaScript"), ("act", "4 · command buffer"), ("js again", "1 · all JavaScript, again, last")):
            whole = gl(k, w); lo, hi = glr(k, w); c = gl(k, w, "compute"); p = gl(k, w, "paint") if w == "act" else None
            rows.append(f'<tr><td class="l">{E(SCN[k])}</td><td class="l">{E(lab)}</td><td><b>{whole:.3f}</b></td><td>{lo:.3f} to {hi:.3f}</td><td>{c:.3f}</td><td>{"" if p is None else f"{p:.3f}"}</td><td>{"1" if w == "js" else fx(whole / gl(k, "js"))}×</td><td>{fx(whole / fr(k, "js") * 100)}%</td></tr>')
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">scene</th><th class="l">build</th><th>the ground, ms a frame</th><th>its rounds</th><th>its own computing</th><th>the page’s replay</th><th>× all JS</th><th>of build 1’s whole frame</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')
def t_gprof():
    names = [("under-compute-js", "1 · its own computing"), ("under-compute-act", "4 · Hazel’s part"), ("land-compute-js", "1, on the land"), ("land-compute-act", "4, on the land")]
    keys = ["the page (world/app.js)", "the compiled ground (Hazel's program)", "Hazel's runtime ($R)", "converters", "collector"]
    labs = {"the page (world/app.js)": "the page (world/app.js)", "the compiled ground (Hazel's program)": "the compiled ground", "Hazel's runtime ($R)": "Hazel’s runtime ($R)", "converters": "the converters", "collector": "the collector"}
    rows = []
    for k in keys: rows.append(f'<tr><td class="l">{E(labs[k])}</td>' + "".join(f'<td>{P[n]["byScript"].get(k, 0):.1f}</td>' for n, _ in names) + "</tr>")
    rows.append('<tr><td class="l"><b>in all, the check’s loop left out</b></td>' + "".join(f"<td><b>{part(n):.1f}</b></td>" for n, _ in names) + "</tr>")
    return ('<div class="wrap"><table class="nums"><thead><tr><th class="l">ms of samples, 41 rounds of 60 frames</th>' + "".join(f"<th>{E(l)}</th>" for _, l in names) + "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>")
def pictures():
    o = ['<div class="pics75">']
    for k in SC:
        o.append(f'<figure><img src="img/ground-{k}.webp" alt="The ground alone, {E(SCN[k])}: drawn by all JavaScript, every pixel the same as Hazel’s" loading="lazy" width="800" height="450"><figcaption>the ground alone, {E(SCN[k])}</figcaption></figure>')
        o.append(f'<figure><img src="img/gframe-{k}.webp" alt="The whole frame, {E(SCN[k])}" loading="lazy" width="800" height="450"><figcaption>the whole frame, {E(SCN[k])}</figcaption></figure>')
    o.append('</div>'); return "".join(o)

def entries(F):
    out = dict(N)
    out.update({"fig_tile": F.fig_tile(), "fig_flow": F.fig_flow(cen["land"]), "fig_gframes": fig_gframes(), "fig_galone": fig_galone(), "fig_gprof": fig_gprof(),
                "t_gcensus": t_gcensus(), "t_gpixels": t_gpixels(), "t_gframes": t_gframes(), "t_galone": t_galone(), "t_gprof": t_gprof(), "g_pictures": pictures()})
    return out
