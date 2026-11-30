#!/usr/bin/env python3
"""^report(76): Gnome World's Hazel, a Tour. Matthew, 2026-11-30: "create a 'tour' report for Gnome World that's focused on touring
the actual Hazel code, side-by-side with doing an automated run through the world, to show each piece of code as it's relevant
to what's being shown on screen."

Writes 076/index.html, 076/data/meta.json and 076/img/thumb*.svg from data/world-tour.json: hazeljs-examples' node/world-tour.mjs
in the world-tour job on a GitHub runner (0.0.166): Gnome world's 🧭 tour, recorded, each stop's moment, its picture (img/, as
WebP) and the calls so far of each Hazel entry point, and the rules' text, from which each stop's definition is shown here."""
import html, json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
s35 = open(os.path.join(ROOT, "035", "index.html")).read(); CSS = s35[s35.index("<style>") + 7: s35.index("</style>")]
updated = subprocess.run(["date", "+%Y-%m-%d %H:%M"], capture_output=True, text=True).stdout.strip()
E = lambda s: html.escape(str(s), quote=True)
R = json.load(open(os.path.join(HERE, "data", "world-tour.json"), encoding="utf-8"))
STOPS, OF, SRC = R["stops"], {s["id"]: s for s in R["stopsOf"]}, R["sources"]
NF = lambda n: f"{n:,}"

def definition(mod, d):
    """the definition as the tour lights it: the comment lines just above its let, then the let to the comments above the next"""
    t = SRC.get(mod, ""); m = re.search(r"^let " + re.escape(d) + r"\b", t, re.M)
    if not m: return "", ""
    a = m.start()
    while a > 0:
        p0 = t.rfind("\n", 0, a - 1)
        if re.match(r"\s*#", t[p0 + 1:a - 1]): a = p0 + 1
        else: break
    nx = t.find("\nlet ", m.start() + 4); z = len(t) if nx < 0 else nx
    while z > a:
        p0 = t.rfind("\n", 0, z)
        if p0 >= a and re.match(r"\s*#", t[p0 + 1:z]): z = p0
        else: break
    lines = t[a:z].rstrip("\n").split("\n")
    com = [l for l in lines if re.match(r"\s*#", l)]
    head = len(com) if lines[:len(com)] == com else 0
    words = " ".join(re.sub(r"^\s*#\s?|\s?#\s*$", "", l) for l in lines[:head] if not re.match(r"\s*#\s*-{3,}", l)).strip()
    return words, "\n".join(lines[head:])

def code_block(code, keep=28):
    ls = code.split("\n")
    first = f'<pre class="code" data-lang="hazel">{E(chr(10).join(ls[:keep]))}</pre>'
    if len(ls) <= keep: return first
    return first + f'<details class="more"><summary>the rest of it, {len(ls) - keep} more lines</summary><pre class="code" data-lang="hazel">{E(chr(10).join(ls[keep:]))}</pre></details>'

def top_calls(calls, n=6):
    xs = sorted(((k, v) for k, v in calls.items() if v), key=lambda kv: -kv[1])[:n]
    return ", ".join(f"<code>{E(k)}</code> {NF(v)}" for k, v in xs)

secs, outline = [], []
for s in STOPS:
    st = OF[s["id"]]; words, code = definition(st["mod"], st["def"]); n = s["n"]; sid = f"stop-{n}"
    nl = code.count("\n") + 1 if code else 0
    secs.append(f'''<h2 id="{sid}">{n + 2}. {E(st["what"])}: <code>{E(st["mod"])}.{E(st["def"])}</code></h2>
<p><b>On the screen at step {NF(s["steps"])} of the run ({E(s["phase"])}{": " + E(s["doing"]) if s.get("doing") else ""}): {E(st["what"].lower())}. The Hazel behind it is <code>{E(st["mod"])}.{E(st["def"])}</code>, {nl} lines of <code>world/rules/{E(st["mod"])}.hz</code>: {E(st["say"])}.</b></p>
<figure class="fig shot"><img src="img/{E(s["file"][:-4])}.webp" alt="The tour at stop {n}: the rules beside the world, {E(st["mod"])}.{E(st["def"])} lit" loading="lazy" width="1280" height="813">
<figcaption>Figure {n}. The page as the tour showed it at stop {n}, step {NF(s["steps"])}: the code beside the world, <code>{E(st["mod"])}.{E(st["def"])}</code> lit, the tour’s line over it; the world on the right, the gnome at tile ({s["gnome"][0]}, {s["gnome"][1]}). Gnome world 0.0.166, run {R["run"]} (headless Chrome on a GitHub runner, 1280 by 813).</figcaption></figure>
{f'<p>Its own comment says: <i>{E(words)}</i></p>' if words else ""}
{code_block(code) if code else '<p class="note">(its text not found in the recording)</p>'}
<p class="note">By then, the entry points the page called most, of the 41 (calls since the run began): {top_calls(s["calls"])}.</p>''')
    outline.append(f'<li><a href="#{sid}">{E(st["what"])}</a>: <code>{E(st["mod"])}.{E(st["def"])}</code>, at step {NF(s["steps"])}.</li>')

end = R["end"]["calls"]; tot = sum(end.values())
calls_rows = "".join(f'<tr><td class="l"><code>{E(k)}</code></td><td>{NF(v)}</td><td>{v / R["steps"]:.2f}</td></tr>' for k, v in sorted(end.items(), key=lambda kv: -kv[1]) if v)
never = ", ".join(f"<code>{E(k)}</code>" for k, v in sorted(end.items()) if not v)
mods = sorted(((m, t.count("\n") + 1) for m, t in SRC.items()), key=lambda x: -x[1])
mod_rows = "".join(f'<tr><td class="l"><code>{E(m)}.hz</code></td><td>{n}</td><td>{len(re.findall(r"^let ", SRC[m], re.M))}</td></tr>' for m, n in mods)

TITLE = "Gnome World’s Hazel, a Tour"
DESC = (f"Gnome world’s speed run played beside its own Hazel: as each kind of thing happens on the screen for the first time, the code "
        f"behind it, lit, with what it does. {len(STOPS)} stops in {NF(R['steps'])} steps, from the world’s plan to a boulder’s fall: the gnome’s step, "
        f"the wind, the birds, the way, a dig, swimming, a thing found, roots, a jump, a villager’s words, a beaver’s tree, a climb, a frog, a gem. "
        f"Each recorded on a GitHub runner as the tour showed it, the code beside the world, with the definition in full and how often the page called Hazel by then.")
body = f'''<body><main>
<p class="series"><a href="../">Hazel reports</a> · report 076 · Gnome world, a tour · 2026-11-30, revised {updated} MST · after report 075</p>
<h1>{TITLE}</h1>
<p class="sub">Matthew, 2026-11-30: “create a ‘tour’ report for Gnome World that’s focused on touring the actual Hazel code, side-by-side with doing an automated run through the world, to show each piece of code as it’s relevant to what’s being shown on screen.” Gnome world 0.0.165 has the tour in the game itself (🧭, over the code); this report is one run of it, recorded.</p>
<p><b>In short: Gnome world’s rules are {len(SRC)} Hazel modules, {NF(sum(n for _, n in mods))} lines, compiled ahead of time by hazel-jit; the page calls {sum(1 for v in end.values() if v)} of their 41 entry points as the game plays, {NF(tot)} calls in the {NF(R["steps"])} steps of this run, about {tot / R["steps"]:.0f} a step. The tour shows the code behind each kind of thing the first time it happens on the screen: {len(STOPS)} stops, the first at step 4, the last at step {NF(STOPS[-1]["steps"])}.</b> Take it yourself: <a href="https://matthewhammer.org/hazeljs-examples/world/">Gnome world</a>, then ⚙️ → 📜 Code → 🧭 Tour, or 📜 and then 🧭 over the code.</p>

<h2 id="outline">Outline</h2>
<ol class="outline">
<li><a href="#tour">The tour</a>: what it shows, and how it was recorded.</li>
<li><a href="#program">The program</a>: the modules, and how often the page calls each entry point.</li>
{"".join(outline)}
<li><a href="#method">How this was made</a>.</li>
</ol>

<h2 id="tour">1. The tour</h2>
<p><b>🧭 opens the rules beside the world and starts the speed run at a pace to follow; each step it watches what happens, and the first time a kind of thing happens on the screen, the code goes to the Hazel definition behind it, lights it, and says what it does.</b> The stops and their order are the run’s: the gnome’s first steps come at once; a villager’s words when it first passes one; a climb when the run reaches the great trees; a gem when it starts to dig for them. A beaver’s tree, a frog and a boulder count only when they are in view (0.0.166), so each stop’s code is for what the picture shows.</p>
<p>Recorded on a GitHub runner (<code>node/world-tour.mjs</code>): the page as anyone opens it (the rules compiled ahead of time), the girl, a fresh world, the page’s clock tied to its frame, every entry point counted as the page calls it; then 🧭, the world stepped four steps at a time, and the page pictured whole at each stop once the code had scrolled to it. In the game a stop stays 7 s; here each comes at its own moment.</p>

<h2 id="program">2. The program</h2>
<p><b>The rules are {len(SRC)} modules of Hazel; the page builds them into one program whose tail names 41 entry points, and calls them as the game steps and draws.</b> The plan of the world is made once, before this run’s counting began; the rest are counted below.</p>
<div class="wrap"><table class="nums"><thead><tr><th class="l">module</th><th>lines</th><th>top-level definitions</th></tr></thead><tbody>{mod_rows}</tbody></table></div>
<div class="wrap"><table class="nums"><thead><tr><th class="l">entry point (the tail’s name)</th><th>calls in the run</th><th>a step</th></tr></thead><tbody>{calls_rows}</tbody></table></div>
<p class="note">Not called in this run: {never}. The plan, the grounds, the villages and the trees’ limbs make the world, before the counting; the rest belong to rides the speed run never takes, or to Hazel versions of pieces that are JavaScript unless chosen in ⚙️ Advanced.</p>

{"".join(secs)}

<h2 id="method">{len(STOPS) + 3}. How this was made</h2>
<ul>
<li><b>The game</b>: hazeljs-examples main {R["commit"]}, Gnome world {E(R["page"]["version"])}: the tour in <code>world/app.js</code> (<code>TOUR_STOPS</code>, <code>tourWatch</code>, <code>tourCode</code>), the rules in <code>world/rules/*.hz</code>, compiled ahead of time (<code>rules-aot.json</code>).</li>
<li><b>The recording</b>: the world-tour job’s run {R["run"]} on a GitHub runner, headless Chrome, a window 1280 by 813; seed {R["page"]["seed"]}; {NF(R["steps"])} steps. Each picture is the page at the stop, after 1.5 s for the code to scroll; the counts are each entry point’s calls since the run began.</li>
<li><b>The data</b>: <code>data/world-tour.json</code>, the job’s <code>result.json</code>: each stop’s moment and counts, and the rules’ text this report shows.</li>
</ul>
</main></body>'''
EXTRA = """
  figure.shot img { width: 100%; height: auto; border: 1px solid var(--line); border-radius: 8px; display: block; }
  details.more { margin: -6px 0 12px; } details.more summary { cursor: pointer; color: var(--muted); font-size: 0.92em; }
  table.nums td.l, table.nums th.l { text-align: left; }
"""
head = ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{TITLE}</title>\n<meta name=\"description\" content=\"{E(DESC)}\">\n<style>" + CSS + EXTRA + "</style>\n</head>\n")
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(head + body)
def thumb(mode):
    dark = mode == "dark"
    bg, ink, mut, code, lit = ("#16181d", "#e8e6e3", "#a2a9b3", "#22262d", "#a16207") if dark else ("#ffffff", "#1f2328", "#5b6470", "#f3f4f6", "#fde047")
    lines = "".join(f'<rect x="16" y="{62 + i * 11}" width="{60 + (i * 37) % 70}" height="5" rx="2" fill="{mut}" opacity="0.6"/>' for i in range(10))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 200" width="320" height="200"><rect width="320" height="200" fill="{bg}"/>'
            f'<text x="16" y="26" font="700 15px system-ui" font-family="system-ui,sans-serif" font-weight="700" font-size="15" fill="{ink}">Gnome world’s Hazel, a tour</text>'
            f'<text x="16" y="44" font-family="system-ui,sans-serif" font-size="10" fill="{mut}">{len(STOPS)} stops, the code beside the world</text>'
            f'<rect x="12" y="56" width="140" height="124" rx="6" fill="{code}"/><rect x="12" y="84" width="140" height="26" fill="{lit}" opacity="0.55"/>{lines}'
            f'<rect x="164" y="56" width="144" height="124" rx="6" fill="#8cc4ec"/><path d="M164 130 Q200 112 236 126 T308 120 V180 H164Z" fill="#6b4a2b"/>'
            f'<path d="M222 132 l6 -16 l6 16z" fill="#b91c1c"/></svg>\n')
for name, mode in [("thumb-light.svg", "light"), ("thumb-dark.svg", "dark"), ("thumb.svg", "light")]: open(os.path.join(HERE, "img", name), "w").write(thumb(mode))
json.dump({"title": TITLE, "blurb": DESC, "builds": {"game": f"hazeljs-examples main {R['commit']}, Gnome world {R['page']['version']}", "run": f"world-tour.yml run {R['run']}"},
           "files": ["data/world-tour.json", "gen076.py", "img/stop-*.webp"]}, open(os.path.join(HERE, "data", "meta.json"), "w"), indent=1, ensure_ascii=False)
print("wrote 076/index.html;", updated, len(STOPS), "stops")
