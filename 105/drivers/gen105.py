#!/usr/bin/env python3
"""^report(105)'s page: the livelits MVP PR stack, December 2026, from 105/data/stack.py. Run from the repository's root:
  python3 105/drivers/gen105.py
then the series tools (105/build.sh does both), or republish with python3 tools/publish_agenda.py 105 "what changed"."""
import html, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "105", "data"))
import stack as S

esc = html.escape
UPDATED = subprocess.run(["date", "+%Y-%m-%d %H:%M %Z"], capture_output=True, text=True).stdout.strip()
URL = "https://matthewhammer.org/hazel/reports/105/"
TITLE = "Livelits MVP PR stack, December 2026"
BLURB = json.load(open(os.path.join(ROOT, "blurbs.json"))).get("105", "")
TONE = {"untried": "warn", "ok": "good", "fault": "bad", "blocked": "muted"}
PR = lambda n: f'<a href="{S.GH}/pull/{n}">#{n}</a>'

all_items = [(p["part"], it) for p in S.PARTS for it in p["try"]] + [(None, it) for it in S.CROSS]
ids = [it["id"] for _, it in all_items]
assert len(ids) == len(set(ids)), "item ids must be unique"
counts = {k: sum(1 for _, it in all_items if it["status"] == k) for k in TONE}


def build(p):
    return S.BUILD.format(branch=p["branch"])


def item(n, part, it):
    tone = TONE[it["status"]]
    where = f"Part {part}" if part else "the whole stack"
    copy = f'^report(105), by-hand test {n} ("{it["id"]}", {where}): "{re.sub("<[^>]+>", "", it["what"])}". {URL}#{it["id"]}'
    steps = "".join(f"<li>{s}</li>" for s in it["steps"])
    prog = f'<pre class="code" data-lang="hazel"><code>{esc(it["program"])}</code></pre>' if it.get("program") else ""
    result = f'<p class="result"><b>Result:</b> {it["result"]}</p>' if it.get("result") else ""
    return f"""<section class="item {tone}" id="{it["id"]}">
<h4><span class="n">{n}.</span> {it["what"]} <span class="chip {tone}">{esc(it["status"])}</span> <a class="item-link" href="#{it["id"]}">#{n}</a> <button type="button" class="copy-item" data-copy="{esc(copy)}">copy item</button></h4>
<p class="meta">Added {esc(it["added"])} · {where}</p>
<ol class="steps">{steps}</ol>
{prog}<p><b>What right looks like:</b> {it["look_for"]}</p>
<p class="why"><b>Why by hand:</b> {it["why"]}</p>
{result}</section>"""


n = 0
numbered = {}
for part, it in all_items:
    n += 1
    numbered[it["id"]] = n

rows = "\n".join(
    f'<tr><td class="n">{p["part"]}</td><td>{PR(p["pr"])}</td><td><a href="#part-{p["part"]}">{p["title"]}</a><br><span class="muted">{p["summary"]}</span></td>'
    f'<td><code>{p["branch"]}</code><br><span class="muted">on <code>{p["base"]}</code></span></td><td><a href="{build(p)}">build</a></td></tr>'
    for p in S.PARTS)

def slides_html(p):
    d = S.SLIDES[p["part"]]
    now = "".join(f"<li><b>{S.REF[k][0]}</b>: {S.REF[k][1]}</li>" for k in d["now"])
    rest = "".join(f'<li><b>{nm}</b> <span class="chip muted">{S.RESTORE_NOTE}</span>: {t}</li>' for nm, t in d["restore"])
    return (f'<h3 id="part-{p["part"]}-slides">Slides in this part</h3>'
            f'<p><b>Now:</b> only reference slides inherited from dev; open them from the slide menu (no <code>?slide=</code> links work).</p><ul>{now}</ul>'
            f'<p><b>To restore:</b> {d["restore_note"]}</p>' + (f"<ul>{rest}</ul>" if rest else ""))


lost_rows = "".join(f'<tr><td class="n">{k}</td><td>{len(v["restore"])}</td><td>{"; ".join(nm for nm, _ in v["restore"]) or "none"}</td><td>{v["restore_note"]}</td></tr>' for k, v in S.SLIDES.items())

sections = []
for p in S.PARTS:
    li = lambda xs: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    tries = "\n".join(item(numbered[it["id"]], p["part"], it) for it in p["try"])
    sections.append(f"""<h2 id="part-{p["part"]}">Part {p["part"]}: {PR(p["pr"])} {p["title"]}</h2>
<p class="meta">Branch <code>{p["branch"]}</code> on <code>{p["base"]}</code> · {p["size"]} · <a class="demo" href="{build(p)}">▶ Open the build</a></p>
<p><b>{p["summary"]}</b> {p["state"]}</p>
<h3 id="part-{p["part"]}-adds">What it adds</h3>
{li(p["adds"])}
{slides_html(p)}
<h3 id="part-{p["part"]}-try">Try by hand</h3>
{tries}
<h3 id="part-{p["part"]}-ci">Tested in this PR's CI</h3>
<p>{p["ci"]}</p>
{li(p["tested"])}
<h3 id="part-{p["part"]}-not">Not covered by CI</h3>
{li(p["not_ci"])}""")

cross = "\n".join(item(numbered[it["id"]], None, it) for it in S.CROSS)
outline = "".join(f'<li><a href="#part-{p["part"]}">Part {p["part"]}, {PR(p["pr"])}</a>: {p["title"]}</li>' for p in S.PARTS)
data_js = json.dumps({"report": 105, "updated": UPDATED, "parts": S.PARTS, "cross": S.CROSS}, ensure_ascii=False).replace("</", "<\\/")

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(TITLE)}</title>
<meta name="description" content="{esc(re.sub('<[^>]+>', '', BLURB))}">
<style>
  :root {{ --bg: #fbfaf7; --paper: #ffffff; --ink: #1f2328; --muted: #5b6470; --line: #e3e0d8;
    --accent: #6d28d9; --good: #15803d; --warn: #b45309; --bad: #b91c1c; --link: #1d4ed8; --accent2: #0e7490; }}
  @media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg: #15171a; --paper: #1d2024; --ink: #e8e6e3; --muted: #a2a9b3; --line: #33373d;
    --accent: #c4b5fd; --good: #4ade80; --warn: #fbbf24; --bad: #f87171; --link: #93c5fd; --accent2: #67e8f9; }} }}
  :root[data-theme="dark"] {{ --bg: #15171a; --paper: #1d2024; --ink: #e8e6e3; --muted: #a2a9b3; --line: #33373d;
    --accent: #c4b5fd; --good: #4ade80; --warn: #fbbf24; --bad: #f87171; --link: #93c5fd; --accent2: #67e8f9; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--bg); color: var(--ink); font: 16px/1.55 system-ui, "Segoe UI", Roboto, sans-serif; }}
  main {{ max-width: 1040px; margin: 0 auto; padding: 32px 16px 80px; }}
  h1 {{ font-size: 2em; line-height: 1.2; margin: 0 0 6px; }}
  h2 {{ font-size: 1.35em; margin: 48px 0 10px; padding-top: 8px; border-top: 2px solid var(--line); }}
  h3 {{ font-size: 1.08em; margin: 22px 0 6px; }} h4 {{ font-size: 1em; margin: 0 0 4px; }}
  p, li {{ max-width: 76ch; }}
  .series, .meta, .muted {{ color: var(--muted); }} .series {{ font-size: 0.92em; margin: 0 0 6px; }} .meta {{ font-size: 0.9em; margin: 0 0 8px; }}
  .wip {{ display: inline-block; font-size: 0.8em; font-weight: 600; color: var(--warn); border: 1px solid var(--warn); border-radius: 999px; padding: 0 8px; }}
  .headline {{ background: var(--paper); border-left: 4px solid var(--accent); padding: 10px 14px; border-radius: 6px; }}
  a {{ color: var(--link); text-underline-offset: 2px; }}
  a.demo {{ display: inline-block; border: 1px solid var(--accent2); color: var(--accent2); border-radius: 999px; padding: 0 10px; text-decoration: none; font-weight: 600; }}
  code {{ font-size: 0.9em; background: color-mix(in srgb, var(--line) 50%, transparent); padding: 0 4px; border-radius: 4px; overflow-wrap: anywhere; }}
  pre {{ background: var(--paper); border: 1px solid var(--line); border-radius: 6px; padding: 10px 12px; overflow-x: auto; }}
  pre code {{ background: none; padding: 0; overflow-wrap: normal; }}
  table {{ border-collapse: collapse; width: 100%; font-size: 0.94em; }}
  th, td {{ text-align: left; padding: 7px 8px; border-bottom: 1px solid var(--line); vertical-align: top; }}
  th {{ color: var(--muted); font-weight: 600; }} td.n {{ color: var(--muted); font-variant-numeric: tabular-nums; }}
  .scroll {{ overflow-x: auto; }}
  .chip {{ display: inline-block; font-size: 0.78em; font-weight: 600; border-radius: 11px; padding: 1px 9px; border: 1px solid currentColor; vertical-align: 2px; }}
  .chip.good {{ color: var(--good); }} .chip.warn {{ color: var(--warn); }} .chip.bad {{ color: var(--bad); }} .chip.muted {{ color: var(--muted); }}
  .item {{ background: var(--paper); border: 1px solid var(--line); border-left: 5px solid var(--line); border-radius: 8px; padding: 12px 16px; margin: 14px 0; }}
  .item.good {{ border-left-color: var(--good); }} .item.warn {{ border-left-color: var(--warn); }} .item.bad {{ border-left-color: var(--bad); }}
  .item h4 .n {{ color: var(--muted); }} .item .why {{ color: var(--muted); }} .item .steps li {{ margin: 3px 0; }}
  .result {{ border-left: 4px solid var(--good); padding-left: 10px; }}
  a.item-link {{ color: var(--muted); text-decoration: none; font-size: 0.8em; font-weight: normal; }}
  button.copy-item {{ font: inherit; font-size: 0.72em; padding: 0 6px; border: 1px solid var(--line); border-radius: 4px; background: transparent; color: var(--muted); cursor: pointer; }}
  button.copy-item.done {{ color: var(--good); border-color: var(--good); }}
  section.item:target {{ outline: 2px solid color-mix(in srgb, var(--good) 40%, transparent); }}
</style>
</head>
<body>
<main>
<p class="series"><a href="../">Hazel reports</a> · <code class="ref"><b>^report(</b>105<b>)</b></code> · livelits <span class="wip">work in progress</span> · started {S.STARTED}, updated {esc(UPDATED)}</p>
<h1>{esc(TITLE)}</h1>
<p class="sub">The livelits MVP is nine stacked pull requests on hazelgrove/hazel, each based on the one before. This report lists them, says what each adds, and collects everything Matthew should try by hand: the things no AI review or unit test can judge, such as feel, layout, caret and focus, speed and game play. It is the one place for those requests, and grows as more come up.</p>

<h2 id="outline">Outline</h2>
<ol>
<li><a href="#slides">Slides: what was lost in the re-port</a>.</li>
<li><a href="#stack">The stack</a>: nine PRs, their branches and builds.</li>
<li><a href="#ci">What CI runs on them</a>.</li>
{outline}
<li><a href="#cross">Across the stack</a>, and <a href="#method">how this list is kept</a>.</li>
</ol>

<div class="headline">
<p><b>Findings, as of {esc(UPDATED)}.</b></p>
<ul>
<li><b>{len(all_items)} by-hand tests</b>, {counts["untried"]} untried. No part, at its current head, has been tried in a browser.</li>
<li><b>All nine branches have a live build</b> on build.hazel.org.</li>
<li><b>CI is green on all nine</b> (Static and Fast checks); Full tests are skipped on every PR, so the <code>`Slow</code> game runs have not run there.</li>
<li><b>No livelit slide decks are on any head.</b> The 12-26 re-port dropped all of them, the <code>?slide=</code> links and the load timer; restoring waits on Matthew.</li>
<li><b>Part 1 is close to landing.</b> mm's second look held 8 of 11 repairs; Codex has since pushed fixes for F26, F36 and F44–F56 (12-28), not yet re-read by mm.</li>
<li><b>Parts 3 to 9 are on hold</b> (mm, 12-27) until Cyrus's <code>cut/4b-written-signature</code> is rebuilt and its new commit posted.</li>
<li><b>The games' out-of-memory runs are fixed</b>, and Pinball builds its boards lazily. Updates may take 1,000,000 steps; both games' views still need more than a view's 100,000 on the interpreter.</li>
<li><b>The loaner laptop</b> (Codex) has local, unpushed patches for Parts 3, 6, 7 and 9: the parser reads <code>let ^name</code>, and compiled updates run the games with no fallback (104 of 104 livelit tests). They land per part after Cyrus's rebuild.</li>
</ul>
</div>

<h2 id="slides">Slides: what was lost in the re-port</h2>
<p><b>The 12-26 re-port of Part 5 dropped every livelit slide deck, the <code>?slide=</code> deep links and the load timer.</b> Commit 72086044cf kept the fresh splices port's tree, which had none of them; each upper Part's merge then took that tree whole. Gone: the Livelits deck (37 slides), the Playground (15) and MVU (10). On all nine heads the only slides are dev's reference slides (including Livelits / Builtins) and b2t2. Every slide must be opened by hand from the slide menu. The load timer (LoadTimeline) went too, and the foreign-data build loads very slowly (<a href="#x-load-time">test</a>).</p>
<p>Restoring them waits on Matthew's decision, and Parts 3 to 9 are on hold until Cyrus's base branch is rebuilt. Each Part's section lists its slides now and to restore, with what to test on each. Sizes: S under 30 minutes, M 1 to 2 hours. Every file is recoverable from commit c6a0d7b56e.</p>
<div class="scroll"><table><tr><th>Part</th><th>Slides</th><th>To restore</th><th>Size</th></tr>{lost_rows}</table></div>
<p>{S.LOST_LATER}</p>

<h2 id="stack">The stack</h2>
<p>Merge order is 1 to 9. Part 1 sits on dev. Part 3 sits on Cyrus's modules pieces 4 and 4b (#3451, #3455). Parts 5 to 9 wait on Modules II landing in dev.</p>
<div class="scroll"><table>
<tr><th>Part</th><th>PR</th><th>What it adds</th><th>Branch</th><th>Build</th></tr>
{rows}
</table></div>

<h2 id="ci">What CI runs on them</h2>
<p>{S.CI_NOTE}</p>
<p>The tests marked <code>`Slow</code> in the stack are Part 9's two game runs (init, updates and view for Pinball and for Gnome Dig). Each part's open findings are in <code>MM_AGENT=claude mm findings &lt;pr&gt;</code>; the ones that bear on testing are named in its section.</p>

{chr(10).join(sections)}

<h2 id="cross">Across the stack</h2>
{cross}

<h2 id="method">How this list is kept</h2>
<ul>
<li>Every request for Matthew to test something by hand goes here, as an item in <code>105/data/stack.py</code>, in its part's <code>try</code> list (or <code>CROSS</code>). Item ids never change.</li>
<li>When Matthew tries one, its status becomes <code>ok</code>, <code>fault</code> or <code>blocked</code>, with his result, dated.</li>
<li>The page is made by <code>105/drivers/gen105.py</code> and republished with <code>python3 tools/publish_agenda.py 105 "what changed"</code>. Its data is also in this page's <code>report-data</code> element.</li>
<li>Sources: each PR's description, <code>gh pr checks</code>, its diff against its base and its test files, and <code>mm findings</code>, read on 2026-12-27, and re-checked on 2026-12-28 (CI heads, Part 1's new commits, the loaner's results).</li>
</ul>
</main>
<script type="application/json" id="report-data">{data_js}</script>
<script>
document.querySelectorAll("button.copy-item").forEach(btn => btn.addEventListener("click", async () => {{
  try {{ await navigator.clipboard.writeText(btn.dataset.copy); }} catch (_) {{}}
  btn.textContent = "copied"; btn.classList.add("done");
  setTimeout(() => {{ btn.textContent = "copy item"; btn.classList.remove("done"); }}, 1500);
}}));
</script>
</body>
</html>
"""
open(os.path.join(ROOT, "105", "index.html"), "w", encoding="utf-8").write(page)
print("wrote 105/index.html:", len(all_items), "items")
