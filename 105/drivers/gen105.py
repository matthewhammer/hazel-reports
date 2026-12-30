"""Build the report from the recorded preview revisions and the manual checks."""
from pathlib import Path
from html import escape as esc
import sys, json
D = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(D/'data'))
import stack as S
title = "Trying the Livelits MVP in Hazel"
blurb = "Start with a slider you can edit. Then try a splice, a live query or a game. Nine live builds, six copyable programs and 21 checks with expected results."
url = "https://matthewhammer.org/hazel/reports/105/"
programs = {f.stem:f.read_text().strip() for f in (D/'data').glob('*.hz')}
items = [i for p in S.PARTS for i in p['tests']] + S.CROSS
numbers = {i["id"]:n for n,i in enumerate(items,1)}
assert len(numbers)==len(items)==21
def launch(p):
    return f'<a class="demo" target="_blank" rel="noopener" href="{S.BUILD.format(branch=p["branch"])}">Open Part {p["part"]} ↗</a>'
def sha(v):
    return f'<a href="{S.GH}/commit/{v}"><code>{v[:9]}</code></a>'
def copy(name):
    return f'<button type="button" class="copy-item" data-program="{name}">Copy {name} program</button>'
def photo(name, caption):
    return f'<figure><a href="img/{name}.png"><img loading="lazy" src="img/{name}.png" alt="{esc(caption)}"></a><figcaption>{caption}</figcaption></figure>'
def item(i,p=None):
    k=i['id']
    name=i["sample"]
    code = f'<div class="route">{copy(name)} <a href="data/{name}.hz">Source file</a></div><pre class="code" data-lang="hazel"><code>{esc(programs[name])}</code></pre>' if name else ''
    context=f'Part {p["part"]} · #{p["pr"]} · {p["branch"]}@{p["live"][:9]}' if p else 'Across builds'
    note=f'Report 105 · {context} · {i["title"]}\n{url}#{k}\nBrowser and displayed revision —\nSteps —\nExpected — {i["expect"]}\nObserved — '
    return f'''<section class="item" id="{k}"><h4><a href="#{k}">{numbers[k]}.</a> {i["title"]}</h4>
<p>{i["steps"]}</p>{code}<p><b>Look for</b> · {i["expect"]}</p>
<button class="copy-item" type="button" data-note="{esc(note)}">Copy feedback template</button></section>'''
obs = {
2:"On af513a636, pasting a phrase with double quotes left the input in place and explained the refusal. Pasting hello then replaced the input. Undo restored it. In a separate input test, the copied source kept the nested text widget and left the identical typed string plain.",
3:'In Chromium, the pasted definition evaluated to 6.',
4:'Right Arrow changed the slider from 25% to 26% and the result from 25 to 26.',
5:'Changing x + 2 to x + 4 changed the result from 3 to 5. The same editor survived both undo and redo.',
7:'On 7a809ee55 the button and query both changed from 1 to 2 after one click. The overlapping edit is a separate manual check.',
8:'The button and result both changed from 1 to 2 on the first click. Repeated clicks and rollback still need testing.'}
def checks(p):
    c=p['checks']
    def status(k):
        return c.get('checks / '+k,'not reported').lower().replace('_',' ')
    return f'Static checks {status("Static checks")} · Fast checks {status("Fast checks")} · Full tests {status("Full tests")}'
rows=[]
sections=[]
for p in S.PARTS:
    n=p['part']
    pr=f'<a href="{S.GH}/pull/{p["pr"]}">#{p["pr"]}</a>'
    rows.append(f'<tr><td>{n}</td><td><a href="#part-{n}">{p["title"]}</a></td><td>{pr}</td><td>{launch(p)}</td><td>{sha(p["live"])}</td></tr>')
    evidence=f'<p class="result"><b>Observed in the browser</b> · {obs[n]}</p>' if n in obs else ''
    if n in (5,7): evidence+=photo({5:'splice',7:'query'}[n],obs[n])
    sections.append(f'''<h2 id="part-{n}">Part {n} · {p["title"]}</h2>
<div class="route">{launch(p)} {pr} {sha(p["live"])} <a href="#stack">All builds ↑</a></div>
<p class="meta" id="part-{n}-slides"><code>{p["branch"]}</code> based on <code>{p["base"]}</code></p>
<p id="part-{n}-adds"><b>{p["summary"]}</b> {p["review"]}</p>{evidence}
<h3 id="part-{n}-try">Try by hand</h3>{''.join(item(i,p) for i in p["tests"])}
<h3 id="part-{n}-ci">Automated coverage</h3>
<p>{checks(p)}. <a href="{S.GH}/pull/{p["pr"]}/checks">Current checks</a></p>
<p id="part-{n}-not">{p["coverage"]}</p>''')
review = json.loads((D/'data/review.json').read_text())
reviews = review['reviews']
def count(key):
    return sum(r[key] for r in reviews.values())
def finding_count(kind):
    n = count(kind)
    return f"{n} {kind[:-1] if n == 1 else kind}"
total, fixed, dismissed, remaining = map(count, ['total','fixed','dismissed','open'])
resolved = fixed + dismissed
review_rows = []
for part in S.PARTS:
    n, pr = part['part'],part['pr']
    r = reviews[str(pr)]
    assert r['total']==r['fixed']+r['dismissed']+r['open']
    assert r['open']==len(r['ids'])
    review_rows.append(f"""<tr><td><a href="#part-{n}">{n} · {part['title']}</a></td>
<td><a href="{S.GH}/pull/{pr}">#{pr}</a></td><td>{r['fixed']+r['dismissed']} / {r['total']}</td>
<td><b>{r['open']}</b></td><td>{r['bugs']+r['regressions']}</td><td>{sha(r['head']) if 'head' in r else 'Unavailable'}</td></tr>""")
progress=f"""<h2 id="review">Review progress</h2>
<p>As of <time datetime="{review['as_of']}">{review['as_of'][:10]} at {review['as_of'][11:16]} UTC</time>, the Hazel review tracker (mm) lists <b>{resolved} of {total} findings resolved ({resolved/total:.0%})</b>. The tracker marks {fixed} fixed and {dismissed} dismissed. The {remaining} open items include {finding_count('bugs')} and {finding_count('regressions')}.</p>
<div class="scroll"><table><thead><tr><th>Part</th><th>PR</th><th>Resolved / total</th><th>Open</th><th>Open bugs and regressions</th><th>PR head at review snapshot</th></tr></thead><tbody>{''.join(review_rows)}</tbody></table></div>
<p>For a quick Part 2 check, <a href="#p2-counter">click the HTML counter</a> and undo each change. Record whether each click produces exactly one edit. In <a href="#p8-js-update">Part 8</a>, note whether the counter still works when you introduce a local function with the same name as an action.</p>
<p>For <a href="#p6-toggle">Part 6</a>, matching results alone cannot establish that the compiled path ran. For <a href="#part-9">Part 9</a>, launching one game checks that preview only. The bundled examples also need to pass the parser suite.</p>
<p>Each finding counts once on its own PR. A fix awaiting verification stays open. A follow-up review can add findings, and the same defect can affect several branches. Even at 100%, approvals, CI and dependencies can still hold up a merge. The <a href="data/review.json">review snapshot</a> records open IDs by PR. The <a href="drivers/review_snapshot.py">refresh script</a> reads those counts from mm. The preview may lag behind the PR head. Browser observations and CI summaries refer to the earlier revisions in <a href="#stack">Choose a build</a>.</p>"""

data=json.dumps(dict(report=105,review=review, date="2026-12-29", parts=S.PARTS,cross=S.CROSS,programs=programs,observations=obs),ensure_ascii=False).replace('</','<\\/')
page=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{blurb}"><meta property="og:title" content="{title}"><meta property="og:image" content="{url}img/slider.png">
<style>{(D/'drivers/style.css').read_text()}</style></head><body><main>
<p class="series"><a href="../">Hazel reports</a> · ^report(105) · 29 December 2026 · <span class="wip">work in progress</span></p>
<h1>{title}</h1>
<p class="sub">When you move a slider inside a program, does it feel like editing code or using an app? Try both on the same line. The slider below is defined in Hazel, and moving it changes the value the program computes.</p>
<div class="route" id="outline">{launch(S.PARTS[3])} {copy("slider")} <a href="#stack">All nine builds</a> <a href="#review">Review progress</a></div>
<ol id="slides"><li>In the top left menu, switch from <b>Tutorial</b> to <b>Scratch</b>. Choose an empty scratchpad. Use a fresh browser profile for experiments if you have saved work.</li>
<li>Click <b>Copy slider program</b> on this page. Back in Hazel, click the small empty hole in the first row above the result bar and paste. If nothing happens, click the hole again. <a href="#p4-pct-drag">View the source</a>.</li>
<li>The control starts at <b>25%</b>. Focus the slider and press Right Arrow once. Compare the number beside the slider with the number below the line. Then drag and undo.</li></ol>
{photo('slider','Part 4 in Chromium after one arrow press. The control reads 26% and the program evaluates to 26.')}
<div class="headline"><b>Where to go next</b><p>For a small typing test, <a href="#p3-define-dbl">double a number</a>. To edit code inside a control, <a href="#p5-splice-edit">inspect a splice</a>. To check whether two displays agree, <a href="#p7-live-query">interrupt a live query</a>. For a longer session, <a href="#part-9">play Gnome Dig or Pinball</a>.</p></div>
<h2 id="stack">Choose a build</h2>
<p>Each link opens a moving branch preview. Compare the short revision in the top right of Hazel with the last column. A later part can still be missing an earlier fix. In particular, Part 3 targets the module work on <code>cut/4b-written-signature</code>. The numbers indicate a testing order.</p>
<div class="scroll"><table><thead><tr><th>Part</th><th>What to try</th><th>PR</th><th>Preview</th><th>Observed revision</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
{progress}
<h2 id="ci">What has been checked?</h2>
<p>All nine previews reached the editor in fresh Chromium sessions. GitHub reported no merge conflicts across the nine PRs on December 29. Open correctness findings still need attention before landing. Each chapter separates browser observations from the expected behavior you can test. The CI summaries record GitHub job results at the checked heads. A skipped full suite leaves gaps even when fast checks pass.</p>
<p>For reference examples choose <b>Documentation</b>, then <b>Livelits</b> or <b>Projectors</b> in the next menu. For a pasted example, use Scratch. When reporting a problem, copy the feedback template below that test and fill in the actual revision, browser and first unexpected step.</p>
{''.join(sections)}
<h2 id="cross">Across the stack</h2>{''.join(item(i) for i in S.CROSS)}
<h2 id="method">How this guide was checked</h2>
<p>We opened each branch preview, read the editor’s commit link and compared it with the PR head at the time. The examples use real clipboard pastes into empty scratchpads. The screenshots show the controls and evaluation results from those runs. The manual checks remain open for reader feedback.</p>
<p>The <a href="data/builds.json">revision and CI snapshot</a>, <a href="data/stack.py">test descriptions</a> and <a href="drivers/gen105.py">page generator</a> accompany this page. The embedded report-data includes the examples and observations. Run <code>sh 105/build.sh</code> in <a href="https://github.com/matthewhammer/hazel-reports/tree/main/105">hazel-reports</a> to rebuild this edition.</p>
</main><script type="application/json" id="report-data">{data}</script>
<script>
const examples=JSON.parse(document.getElementById('report-data').textContent).programs;
document.querySelectorAll('button.copy-item').forEach(btn=>btn.addEventListener('click',async()=>{{
 const label=btn.textContent, text=btn.dataset.note || examples[btn.dataset.program];
 try {{await navigator.clipboard.writeText(text);btn.textContent='Copied ✓';setTimeout(()=>btn.textContent=label,1600)}}
 catch (_) {{const box=document.createElement('textarea');box.value=text;box.rows=6;btn.after(box);box.select()}}
}}))
</script></body></html>'''
(D/'index.html').write_text(page)
