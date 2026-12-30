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
1:'In Documentation → Livelits, one Right Arrow press moved the slider from 85 to 86.',
2:"On af513a636, pasting a phrase with double quotes left the input in place and explained the refusal. Pasting hello then replaced the input. Undo restored it. In a separate input test, the copied source kept the nested text widget and left the identical typed string plain.",
3:'In Chromium, the pasted definition evaluated to 6.',
4:'Right Arrow changed the slider from 25% to 26% and the result from 25 to 26.',
5:'Changing x + 2 to x + 4 changed the result from 3 to 5. The same editor survived both undo and redo.',
7:'The button and query advanced together from 1 to 2 to 3, including through a parameterized type alias. The overlapping edit is a separate manual check.',
8:'Five clicks moved the button and result from 1 to 6. A sixth click moved both to 7. This checks ordinary updates. Use the separate refusal test for recovery.'}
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

data=json.dumps(dict(report=105,review=review, date="2026-12-30", parts=S.PARTS,cross=S.CROSS,programs=programs,observations=obs),ensure_ascii=False).replace('</','<\\/')
page=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{blurb}"><meta property="og:title" content="{title}"><meta property="og:image" content="{url}img/slider.png">
<style>{(D/'drivers/style.css').read_text()}</style></head><body><main>
<p class="series"><a href="../">Hazel reports</a> · ^report(105) · 30 December 2026 · <span class="wip">work in progress</span></p>
<h1>{title}</h1>
<p class="sub">When you move a slider inside a program, does it feel like editing code or using an app? Try both on the same line. The slider below is defined in Hazel, and moving it changes the value the program computes.</p>
<div class="route" id="outline">{launch(S.PARTS[3])} {copy("slider")} <a href="#meeting">Questions for Matthew and Cyrus</a> <a href="#stack">All nine builds</a> <a href="#review">Review progress</a></div>
<ol id="slides"><li>In the top left menu, switch from <b>Tutorial</b> to <b>Scratch</b>. Choose an empty scratchpad. Use a fresh browser profile for experiments if you have saved work.</li>
<li>Click <b>Copy slider program</b> on this page. Back in Hazel, click the small empty hole in the first row above the result bar and paste. If nothing happens, click the hole again. <a href="#p4-pct-drag">View the source</a>.</li>
<li>The control starts at <b>25%</b>. Focus the slider and press Right Arrow once. Compare the number beside the slider with the number below the line. Then drag and undo.</li></ol>
{photo('slider','Part 4 in Chromium after one arrow press. The control reads 26% and the program evaluates to 26.')}
<div class="headline"><b>Where to go next</b><p>For a small typing test, <a href="#p3-define-dbl">double a number</a>. To edit code inside a control, <a href="#p5-splice-edit">inspect a splice</a>. To check whether two displays agree, <a href="#p7-live-query">interrupt a live query</a>. For a longer session, <a href="#part-9">play Gnome Dig or Pinball</a>.</p></div>
<h2 id="meeting">Questions for Matthew and Cyrus · December 30</h2>
<p><b>If you have 15 minutes, take the first three.</b> Aim to leave with a landing order, a decision on HTML, and an agreed test for definition edits. These are proposals for discussion. The <a href="#review">review table</a> tracks the engineering work separately.</p>
<h3 id="meeting-order">1. What can land independently?</h3>
<p>The merge conflicts on Parts 1 and 2 are resolved. Can <a href="#part-1">built-in controls</a> land first while the HTML decision stays open? Part 2 targets Part 1. <a href="#part-3">Part 3</a> targets <code>cut/4b-written-signature</code>. Which modules revision should Part 3 integrate with, and who will coordinate the switch? A local integration of Part 3 at <code>f4da416cf</code> with <a href="https://github.com/hazelgrove/hazel/pull/3705">Modules PR 3705</a> at <code>38b0adb7a</code> resolved all ten file conflicts. The PR bases are unchanged. The later parser and test work on Part 3 is independent of this local integration.</p>
<p><b>Proposal.</b> Pick the first PR Cyrus can review for landing and name the prerequisite for the next one. Keep the games separate from the core decision.</p>
<h3 id="meeting-html">2. Does HTML need its own projector?</h3>
<p>Cyrus asked whether a library livelit could replace the <a href="#p2-counter">HTML projector</a> (Part 2, F41). Try a handler that uses <code>string_of_int</code>. The projector permits it. In the reported Part 4 experiment, the model checker rejected that handler as an outside reference, but accepted one using only its arguments.</p>
<p><b>Decision.</b> Should a closed model be allowed to use a resolved builtin, even when a local name could shadow it? Keep the projector until a library version can demonstrate the same edits, undo, nested clicks and splice behavior. Agree on which of those are required for replacement.</p>
<h3 id="meeting-identity">3. Should Part 3 move onto Modules #3705 now or wait for dev?</h3>
<p>In <a href="#part-3">Part 3</a> (F16), change a definition without touching its use. The probe should stay attached to the use, the result should change, and cached evaluation should agree with a fresh run. Undo should restore the original answer. The use must record its dependency on the definition.</p>
<p><b>Verified locally.</b> Commit <code>34c63c9aa</code> on the separate integration branch adds defined livelits to the shared <code>Programs.arb</code> generator from <a href="https://github.com/hazelgrove/hazel/pull/3637">PR 3637</a>. About one draw in twenty defines a livelit. A built-in such as <code>^slider</code> reads no local variable for its name. A user-defined <code>^dbl</code> reads its binding, so changing <code>expand</code> invalidates the cached result.</p>
<p>The combined branch passed 832 targeted quick tests (seed 42) and 195 quick tests with a fresh seed (3453). All 44 UserLivelits tests passed (seed 3705), including 80 generated edits to <code>expand</code> with undo and 60 model checks. These runs overlap.</p>
<p><b>Asked Cyrus in mm.</b> Please record the base choice on #3453 (<code>ask:3453-1</code>). If we move now, who will coordinate the switch with the rest of the stack? F16 stays open until the shared checks run on the agreed PR base.</p>
<h3 id="meeting-splices">4. When should parentheses become an editable splice?</h3>
<p>Compare <code>n = (1 + 2)</code> in an ordinary integer field with code in a typed <code>SpliceRef</code> slot. The parser sees the parentheses before it knows the type. Should the editor wait for type information before showing a splice control? Is a provisional marker acceptable if only the typed slot can write back? At <code>647b2ddc1</code> a test marks both fields and checks that only the typed slot owns an editor. In Chromium the result went from 3 to 5, back to 3 after two undos, then to 5 after two redos. Try the <a href="#p5-splice-edit">Part 5 edit and undo test</a> (F8).</p>
<h3 id="meeting-effects">5. Which effects can a private run promise?</h3>
<p>Matthew favors keeping <code>lift_in</code> for now. In <a href="#part-8">Part 8</a> (F28), the following program type-checks but gets stuck. A private run has no editor in which to create a foreign reference.</p>
<pre><code>run_in@&lt;ForeignRef&gt;(typfun s -&gt;
  lift_in@&lt;s&gt;@&lt;ForeignRef&gt;(foreign_new(1)))</code></pre>
<p><b>Decision.</b> Is documenting this limitation sufficient for the MVP, or does it need a diagnostic first? Should the 12 host-only operations be exposed in ordinary Hazel at all (F3)? At <code>940a123fa</code> mm verified F22 and F25. A private run indexes copies by handle. In the live build a write through an alias returned <code>(7, 0)</code> for the private read and the original array. A saved read now retains its private value across replay and preview rollback. mm verified F37–F40 through <code>599533943</code>. The live alias test still returned <code>(7, 0)</code>.</p>
<h3 id="meeting-costs">6. Which measurements should delay a merge?</h3>
<p><a href="https://github.com/hazelgrove/hazel/pull/3447#issuecomment-8132651129">Part 1’s performance report</a> at <code>388fc981c</code> counts V8 block executions. Completion went from 324 to 336 (+3.7%) and edit re-evaluation from 513,159 to 526,917 (+2.7%). These counts measure work. Does the earlier F65 acceptance cover this result, or do we need elapsed times? Separately, <a href="https://github.com/hazelgrove/hazel/runs/162725145632">Part 3’s quick tests</a> used 7.6 versus 6.0 CPU minutes (F19). At <code>85515a07a</code> the parser reads livelit binders directly and the reference test shares scans across three lookup policies. In three alternating runs per revision against <code>f4da416cf</code>, median CPU seconds fell from 12.28 to 5.96 for UserLivelits and from 4.64 to 4.26 for Ctx.Index (Node 22.24, dev build, AC, CPU 2, seed 42). Concurrent work made earlier timings noisy. The Test times check closed F19 at <code>85515a07a</code>. Should we wait for whole-suite measurements on the agreed base?</p>
<h3 id="meeting-games">7. What counts as a playable MVP example?</h3>
<p><a href="#p9-pinball">Pinball</a> now builds its board when a game starts. At <code>f9968e22d</code>, 240 targeted checks passed, including five game tests. Both games parsed and type-checked. Compiled updates and views ran under the editor budget. A supplied history row rendered after switching from Boulder to Ann Arbor.</p>
<p>The inline box clipped both games. The examples now reserve space with explicit root width and height in character and line units. Local Chromium accepted New Game and Step in <a href="#p9-gnome-dig">Gnome Dig</a> and New Game and Frame in Pinball. Next Board changed Starfield to Volcano in both the board and the surrounding result. The first Frame click established time zero. The second advanced the result by 1/60 second. At <code>8a7326d20</code>, 108 targeted checks passed with the stored entry cleared before each game’s first compiled update. mm verified the reload fix (F21). At <code>25415fb0a</code>, Make History preserves the row that normal play already recorded (F22). The regression failed before the fix and passed after it. It runs through the interpreter because the compiler can lack numeric types for a new row. mm verified F22. Should we keep the sizing convention?</p>
<p>At <code>321638625</code> a manual start shows simulation time (F16). A game begun by a UTC Tick shows a calendar date. With supplied rows, Chromium kept <code>Sim +1:05</code> unchanged as the calendar cell moved from <code>17:00 MST</code> in Boulder to <code>19:00 EST</code> in Ann Arbor. The focused tests cover all four zones.</p>
<p><b>Live history (F33).</b> A finished game changed the query result while the table kept its empty list. Without a probe sample the editor reused the previous splice result because its code was unchanged. At <code>077f6898b</code> the editor checks the foreign store version before reusing that result. This can also rerun a splice after an unrelated write. The definition cache is unchanged.</p>
<p>In local Chromium and the public preview at <code>077f6898b</code>, Frame followed by Next Board logged Starfield. Repeating the pair put Volcano above Starfield. The surrounding result counted one game, then two. The regression failed before the change and all 109 focused checks passed afterward. mm verified F33. Should we include this two-board test in the merge checks?</p>
<p><b>Replacing game state (F31 and F32).</b> JavaScript can represent both <code>5</code> and <code>5.</code> as the same number. A record can change its labels without changing any values. Reusing the old store entry in either case could leave the wrong Hazel value. At <code>37fae8753</code> each game gives its update result an explicit <code>State</code> type. The compiled path rebuilds a replacement using its labels and available type information. If a whole number is ambiguous, the interpreter handles the update before any pending writes commit.</p>
<p>Both regressions failed on the prior code. All 112 focused checks passed after the fix. Local Chromium exercised Gnome Dig and both Pinball board changes. The public preview at <code>37fae8753</code> passed the same two-board check. mm verified F31 and F32. At <code>2608b66fa</code> the fallback also handles a JavaScript BigInt whose Hazel type is unknown (F39). All 112 focused checks passed with cases for both Nat and Int at 2<sup>53</sup>. The <a href="#game-cost">paired frame measurements</a> show the cost of rebuilding the state and how often the previous method retried in the interpreter. Should we require an end-to-end browser timing check before landing Part 9?</p>
<p><b>Proposal.</b> Require a browser play test for each game we ship. If it fails, simplify or defer that example before raising the editor-wide limit. Choose who will check it on the integrated build.</p>
<p><a href="#review">Check remaining findings</a> · <a href="#stack">Open a live build</a></p>
<h2 id="stack">Choose a build</h2>
<p>Each link opens a moving branch preview. Compare the short revision in the top right of Hazel with the last column. A later part can still be missing an earlier fix. In particular, Part 3 targets the module work on <code>cut/4b-written-signature</code>. The numbers indicate a testing order.</p>
<div class="scroll"><table><thead><tr><th>Part</th><th>What to try</th><th>PR</th><th>Preview</th><th>Observed revision</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
{progress}
<h2 id="game-cost">What does rebuilding game state cost?</h2>
<p><b>Keep the typed replacement.</b> It costs more on a typical frame. In Pinball it also avoids long pauses when a new value has no previous numeric type to copy. In Gnome Dig neither method fell back, so the extra work showed up directly. A future optimization could reuse unchanged fields when their types and labels are known to match.</p>
<p>Each cell shows milliseconds for <b>earlier conversion → typed replacement</b>. Conversion is part of update. The first two columns use only pairs where both updates stayed compiled. The last three include all frames and any interpreter retry. The 95th percentile is the time within which 95% of the sampled calls finished.</p>
<div class="scroll"><table><thead><tr><th>Game</th><th>Median conversion</th><th>Median update</th><th>Update p95</th><th>Update + view p95</th><th>Update + view over 16.67 ms</th></tr></thead><tbody>
<tr><td>Gnome Dig</td><td>0.078 → 0.135</td><td>0.189 → 0.243</td><td>0.53 → 2.83</td><td>6.39 → 7.17</td><td>5 → 5</td></tr>
<tr><td>Pinball</td><td>0.246 → 0.423</td><td>0.531 → 0.704</td><td>243.20 → 11.02</td><td>243.65 → 11.79</td><td>136 → 6</td></tr>
</tbody></table></div>
<p>Pinball’s earlier conversion retried 132 of 1,440 updates in the interpreter, with a median cost of 244.73 ms for those updates. The typed path retried none. Both compiled on the other 1,308 pairs. On those pairs alone, update plus view p95 rose from 11.42 to 11.71 ms. Gnome Dig stayed compiled for all 1,440 pairs.</p>
<p><b>How to read the comparison.</b> We put the conversion code from <code>077f6898b</code> into a temporary build of <code>2608b66fa</code>. Both paths received the same starting state and action in alternating order. The current output seeded the next frame. All gameplay data matched. Pinball frames 13 and 98 differed in list type annotations on every replay. The checks match when those annotations are ignored. They do not establish full type equivalence.</p>
<p>Three fresh Node processes each replayed 120 frames once to warm up and four times for measurement. Gnome Dig used seed 7 and ArrowDown. Pinball used robot play. Timing includes update and view generation. Browser rendering, editor work and worker communication are outside these timers, so the 60 Hz threshold is a reference, not a count of dropped frames. Both paths used the same fix for the first strike’s SVG opacity. Without it the compiled view could not format the fade, and interpretation exceeded the editor budget.</p>
<p><a href="data/game-cost.zip">Download the benchmark, raw timings and replay instructions (ZIP)</a>. The archive includes the environment, patches, comparison flags and a Python summary script.</p>
<h2 id="ci">What has been checked?</h2>
<p>All nine previews reached the editor in fresh Chromium sessions. On December 30 we integrated <code>dev</code> into Part 1 and Part 1 into Part 2. GitHub then reported all nine PRs mergeable against their respective bases. Approval and passing tests are separate checks. Open correctness findings still need attention before landing. Each chapter separates browser observations from the expected behavior you can test. The CI summaries record GitHub job results at the checked heads. A skipped full suite leaves gaps even when fast checks pass.</p>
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
