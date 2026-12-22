#!/usr/bin/env python3
"""^report(104): #3248's statics experiment again, with adapton-ml at its latest main (3478627001: release 0.3.0 and
#24's lower-allocation repair), beside report 98's numbers (adapton-ml bad5330, #4's engine). Matthew, 2026-12-22:
"redo 3248 with the latest version of adapton-ml ... I want to see the latest numbers and decide next steps"."""
import html, json, math, os, re, statistics as stx, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools")); sys.path.insert(0, os.path.join(ROOT, "096")); sys.path.insert(0, os.path.join(ROOT, "095"))
import ill096
E = lambda s: html.escape(str(s), quote=True)
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M %Z"], capture_output=True, text=True).stdout.strip()
TITLE = "Incremental Type Checking for Hazel, Again: Report 98’s Experiment on adapton-ml 0.3.0"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json"))).get("104", "")
D98 = os.path.join(ROOT, "098", "data"); D = os.path.join(HERE, "data")
OLD_RUNS = ["49615541867", "49615645637", "49615746929"]           # report 98's Table 2: adapton-ml bad5330
OLD_COUNT_RUN = "49664158395"
CFG = json.load(open(os.path.join(D, "runs.json")))                 # {"timing": [...], "verify": [...], "sha": ..., "aml": ...}
NEW_RUNS, VER_RUNS = CFG["timing"], CFG["verify"]
OLD = [os.path.join(D98, f"run-{r}.log") for r in OLD_RUNS]
NEW = [os.path.join(D, f"run-{r}.log") for r in NEW_RUNS if os.path.exists(os.path.join(D, f"run-{r}.log"))]
VER = [os.path.join(D, f"run-{r}.log") for r in VER_RUNS if os.path.exists(os.path.join(D, f"run-{r}.log"))]
KCS = (0, 2, 4); CNAMES = ("puts", "gets", "forces", "misses", "reevals", "reuses")

def kv_lines(path, tag):
    out = []
    for line in open(path):
        if tag + " " not in line: continue
        line = line[line.index(tag):]
        out.append(dict(re.findall(r"(\w+)=(\S+)", line)))
    return out

def meds(logs, shape):
    """{defs: {"dev": median ms, "trie": {kc: median ms}, "re": most re-analyzed}} across logs and the six edits"""
    acc = {}
    for p in logs:
        for d in kv_lines(p, "STATICS-DEV"):
            if d["shape"] != shape: continue
            acc.setdefault(int(d["defs"]), {"dev": [], "trie": {k: [] for k in KCS}, "re": 0})["dev"].append(float(d["dev_ms"]))
        for d in kv_lines(p, "STATICS-ADAPTON-TRIE"):
            if d["shape"] != shape: continue
            a = acc.setdefault(int(d["defs"]), {"dev": [], "trie": {k: [] for k in KCS}, "re": 0})
            if int(d["kc"]) in a["trie"]: a["trie"][int(d["kc"])].append(float(d["trie_ms"]))
            a["re"] = max(a["re"], int(d["reanalyzed"]))
    return {n: {"dev": stx.median(v["dev"]) if v["dev"] else None,
                "trie": {k: (stx.median(x) if x else None) for k, x in v["trie"].items()}, "re": v["re"]} for n, v in acc.items()}

def setups(logs):
    acc = {}
    for p in logs:
        for d in kv_lines(p, "STATICS-ADAPTON-SETUP"):
            acc.setdefault((d["shape"], int(d["defs"]), int(d["kc"])), []).append(float(d["first_run_ms"]))
    return {k: stx.median(v) for k, v in acc.items()}

def counts(logs):
    per = {}
    for p in logs:
        for d in kv_lines(p, "STATICS-ADAPTON-TRIE"):
            if "puts" in d: per.setdefault((d["shape"], int(d["defs"]), int(d["kc"])), []).append({c: int(d.get(c, 0)) for c in CNAMES})
    return {k: {c: stx.mean(x[c] for x in v) for c in CNAMES} for k, v in per.items()}

def errors(logs):
    return [l.strip() for p in logs for l in open(p) if "STATICS-ERROR" in l or "STATICS-ADAPTON-ERROR" in l]

def verify(logs):
    v = [d for p in logs for d in kv_lines(p, "STATICS-VERIFY")]
    bad = [d for d in v if any(int(d.get(c, 0)) for c in ("type_differs", "error_differs", "extra_nodes", "stale"))]
    return len(v), bad

def machine(logs):
    for p in logs:
        for l in open(p):
            if "STATICS-MACHINE" in l: return l[l.index("STATICS-MACHINE") + 16:].strip()
    return "?"

SU_O, SU_N = setups(OLD), setups(NEW)
CO_O, CO_N = counts([os.path.join(D98, f"run-{OLD_COUNT_RUN}.log")]), counts(NEW)
ERR = errors(NEW + VER)
NVER, BADVER = verify(VER)
f = lambda v: "—" if v is None else (f"{v:,.0f} ms" if v >= 10 else f"{v:.1f} ms" if v >= 1 else f"{v:.2f} ms")
r = lambda a, b: "—" if not a or not b else (f"{a / b:.2f}×" if a / b < 10 else f"{a / b:,.0f}×")

def crossover(dev, first, edit):
    if first is None or edit is None or dev is None: return None
    if first <= dev: return 0
    return math.ceil((first - dev) / (dev - edit)) if dev > edit else None

TN = [0]; FN = [0]
def table(head, body, cap):
    TN[0] += 1; n = TN[0]
    return (f'<p class="tcap" id="table-{n}"><b>Table {n}.</b> {cap}</p><div class="wrap"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in body) + "</table></div>")

def tab_main():
    rows = []
    for shape in ("small", "large"):
        o, n = meds(OLD, shape), meds(NEW, shape)
        for d in sorted(set(o) | set(n)):
            oo, nn = o.get(d, {}), n.get(d, {})
            ot, nt = oo.get("trie", {}).get(0), nn.get("trie", {}).get(0)
            of, nf = SU_O.get((shape, d, 0)), SU_N.get((shape, d, 0))
            rows.append([shape, f"{d:,}", f(oo.get("dev")), f(nn.get("dev")), f(of), f"<b>{f(nf)}</b>", r(of, nf), f(ot), f"<b>{f(nt)}</b>", r(ot, nt),
                         str(nn.get("re") or "—"), r(nn.get("dev"), nt)])
    return table(["shape", "definitions", "dev (98’s runs)", "dev (these runs)", "first run, bad5330", "first run, 0.3.0", "first run: old ÷ new",
                  "edit, bad5330", "edit, 0.3.0", "edit: old ÷ new", "re-analyzed (most)", "edit: dev ÷ 0.3.0"], rows,
                 f"Report 98’s Table 2 against these runs, <i>K</i> = 0. Old: adapton-ml bad5330 (Adapton/adapton-ml#4’s engine), runs {', '.join(OLD_RUNS)}. "
                 f"New: adapton-ml {CFG['aml']} (0.3.0 and #24), runs {', '.join(NEW_RUNS)}. Each figure is the median of six edits (same type and new type, at the start, middle and end), "
                 "and across runs where there are several. Dev is the same code in both; its column shows how much the GitHub machines differ between the two sets. JavaScript build, statics only, <code>performance.now()</code>.")

def tab_k():
    rows = []
    for shape in ("small", "large"):
        o, n = meds(OLD, shape), meds(NEW, shape)
        for d in sorted(n):
            row = [shape, f"{d:,}"]
            for k in KCS:
                row += [f(o.get(d, {}).get("trie", {}).get(k)), f(n[d]["trie"].get(k))]
            for k in KCS:
                row += [f(SU_O.get((shape, d, k))), f(SU_N.get((shape, d, k)))]
            rows.append(row)
    h = ["shape", "definitions"] + [f"edit, <i>K</i>={k}: {w}" for k in KCS for w in ("old", "new")] + [f"first run, <i>K</i>={k}: {w}" for k in KCS for w in ("old", "new")]
    return table(h, rows, "Every chunk level <i>K</i> (chunks of about 2<sup><i>K</i></sup> definitions), old (bad5330) against new (0.3.0). Medians as in Table 1.")

def tab_cross():
    rows = []
    for shape in ("small", "large"):
        o, n = meds(OLD, shape), meds(NEW, shape)
        for d in sorted(n):
            best = {}
            for tag, m, su in (("old", o, SU_O), ("new", n, SU_N)):
                if d not in m: best[tag] = None; continue
                cs = [(crossover(m[d]["dev"], su.get((shape, d, k)), m[d]["trie"].get(k)), k) for k in KCS]
                cs = [c for c in cs if c[0] is not None]
                best[tag] = min(cs) if cs else None
            fmt = lambda b: "never" if b is None else f"{b[0]} (<i>K</i>={b[1]})"
            rows.append([shape, f"{d:,}", fmt(best["old"]), f"<b>{fmt(best['new'])}</b>"])
    return table(["shape", "definitions", "crossover, bad5330: edits", "crossover, 0.3.0: edits"], rows,
                 "The crossover: the fewest edits after which Adapton’s total (its first run, then a repair per edit) is no more than dev’s (a whole analysis to start and again after every edit), at the <i>K</i> that pays soonest. 0: the first run already costs no more than dev’s whole analysis. Each set uses its own runs’ dev.")

def tab_counts():
    rows = []
    for (shape, d, k) in sorted(CO_N):
        if k != 0: continue
        o, n = CO_O.get((shape, d, 0)), CO_N[(shape, d, 0)]
        rows.append([shape, f"{d:,}"] + [f"{o[c]:,.1f} → <b>{n[c]:,.1f}</b>" if o else f"<b>{n[c]:,.1f}</b>" for c in CNAMES])
    if not rows: return "<p class=\"pending\">These runs log no engine counts (the 0.3.0 counters did not reach the log).</p>"
    return table(["shape", "definitions"] + list(CNAMES), rows, f"The engine’s counts in one repair at <i>K</i> = 0, mean over the six edits: old (run {OLD_COUNT_RUN}) → new.")

def fig_edit():
    FN[0] += 1; num = FN[0]; out = []
    cols = {"dev": "#707070", "old": "#b0b0b0", "new": "#3d7be0"}
    for i, shape in enumerate(("small", "large")):
        o, n = meds(OLD, shape), meds(NEW, shape)
        sizes = sorted(set(o) | set(n))
        if not sizes: continue
        ser = [("dev (these runs)", cols["dev"], False, [(d, n[d]["dev"], "a whole analysis") for d in sizes if d in n and n[d]["dev"]]),
               ("Adapton, bad5330", cols["old"], True, [(d, o[d]["trie"][0], f"{o[d]['dev'] / o[d]['trie'][0]:,.0f}× its runs’ dev") for d in sizes if d in o and o[d]["trie"][0]]),
               ("Adapton, 0.3.0", cols["new"], False, [(d, n[d]["trie"][0], f"{n[d]['dev'] / n[d]['trie'][0]:,.0f}× dev" + (f"; {o[d]['trie'][0] / n[d]['trie'][0]:.2f}× bad5330" if d in o and o[d]['trie'][0] else "")) for d in sizes if d in n and n[d]["trie"][0]])]
        out.append(ill096.plot(f"{num}{'ab'[i]}", f"Time per edit against definitions, {shape} definitions", ser, "definitions", "time per edit",
                               f"({'ab'[i]}) {shape} definitions.", xlog=True, ylog=True, xticks=sizes, xfmt=lambda v: f"{v:,}", W=900, H=340))
    cap = (f"Figure {num}. An edit’s statics against the number of definitions, log scales, medians of six edits, <i>K</i> = 0: dev (grey), Adapton with adapton-ml bad5330 (light grey, dashed; report 98’s runs) and with 0.3.0 (blue; these runs). Hover a point for its ratios.")
    return f'<div id="figure-{num}">{"".join(out)}<p class="figcap">{cap}</p></div>'

def fig_first():
    FN[0] += 1; num = FN[0]; out = []
    for i, shape in enumerate(("small", "large")):
        n = meds(NEW, shape); sizes = sorted(n)
        ser = [("dev: a whole analysis", "#707070", False, [(d, n[d]["dev"]) for d in sizes if n[d]["dev"]]),
               ("first run, bad5330", "#b0b0b0", True, [(d, SU_O[(shape, d, 0)]) for d in sizes if (shape, d, 0) in SU_O]),
               ("first run, 0.3.0", "#3d7be0", False, [(d, SU_N[(shape, d, 0)], f"{SU_N[(shape, d, 0)] / n[d]['dev']:.1f}× dev" if n[d]["dev"] else "") for d in sizes if (shape, d, 0) in SU_N])]
        out.append(ill096.plot(f"{num}{'ab'[i]}", f"First run against definitions, {shape}", ser, "definitions", "time",
                               f"({'ab'[i]}) {shape} definitions.", xlog=True, ylog=True, xticks=sizes, xfmt=lambda v: f"{v:,}", W=900, H=320))
    cap = f"Figure {num}. Adapton’s first run (building the graph over every definition), <i>K</i> = 0, old and new, beside dev’s whole analysis. Log scales; hover for the ratio to dev."
    return f'<div id="figure-{num}">{"".join(out)}<p class="figcap">{cap}</p></div>'

PROSE = json.load(open(os.path.join(HERE, "prose.json")))   # the words, written after reading the numbers
body = (f'<body><main><h1>{TITLE}</h1><p class="subtitle"><code class="ref"><b>^report(</b>104<b>)</b></code> · WIP · updated {updated} · '
        f'<a href="https://github.com/hazelgrove/hazel/pull/3248">#3248</a> at {CFG["sha"]} · adapton-ml {CFG["aml"]}</p>'
        + PROSE["intro"] + PROSE["outline"]
        + '<h2 id="s1">1. Edit and first run, old against new</h2>' + PROSE["s1"] + tab_main() + fig_edit() + fig_first()
        + '<h2 id="s2">2. The crossover</h2>' + PROSE["s2"] + tab_cross()
        + '<h2 id="s3">3. Every chunk level, and the engine’s counts</h2>' + PROSE["s3"] + tab_k() + tab_counts()
        + '<h2 id="s4">4. Still the same answers</h2>' + PROSE["s4"].replace("{NVER}", str(NVER)).replace("{NBAD}", str(len(BADVER))).replace("{NERR}", str(len(ERR)))
        + '<h2 id="s5">5. Next steps: options</h2>' + PROSE["s5"]
        + '<h2 id="sa">Appendix: runs</h2>' + PROSE["appendix"].replace("{MACH_NEW}", E(machine(NEW))).replace("{MACH_OLD}", E(machine(OLD)))
        + "</main></body>")

G92 = open(os.path.join(ROOT, "092", "gen092.py")).read()
BUBBLE = open(os.path.join(ROOT, "091", "gen091.py")).read()
BUBBLE = BUBBLE[BUBBLE.index('BUBBLE = """') + 12: BUBBLE.index('</script>"""') + 9]
BUBBLE = BUBBLE.replace("""b.hidden = false; var x""", """if (d.n) { var nl = document.createElement("div"); nl.className = "note"; nl.textContent = d.n; b.appendChild(nl); }
      b.hidden = false; var x""")
EXTRA = G92[G92.index('EXTRA = """') + 11: G92.index('"""', G92.index('EXTRA = """') + 11)]
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
MORE = """
.subtitle { color: var(--muted); margin-top: -0.4rem; }
.main-idea { border-left: 4px solid var(--accent); padding: 0.5rem 0.9rem; margin: 1rem 0; background: color-mix(in srgb, var(--accent) 7%, var(--paper)); }
.wrap { overflow-x: auto; max-width: 100%; }
.pending { color: var(--muted); }
.figcap { color: var(--muted); font-size: 0.9em; margin: 6px 0 1.2rem; max-width: 80ch; }
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(BLURB)}\">\n<style>" + CSS + EXTRA + MORE + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body.replace("</main></body>", "</main>" + BUBBLE + "</body>"))
json.dump({"title": TITLE, "blurb": BLURB, "versions": {"#3248": CFG["sha"], "adapton-ml": CFG["aml"]}, "runs": CFG, "files": ["gen104.py", "prose.json"]},
          open(os.path.join(D, "meta.json"), "w"), indent=1)
print("wrote 104/index.html;", updated, "| errors:", len(ERR), "| verify:", NVER, "bad", len(BADVER))
