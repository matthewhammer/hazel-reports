from pathlib import Path
from statistics import median as med
import json,subprocess,math,re
P=Path(__file__).resolve().parent
import sys
sys.path.insert(0,str(P.parent/"tools"))
import dcg_figures as drawings
runs=sorted((P/'data').glob('run-*.log'))
data=[json.loads(subprocess.check_output(['python3',str(P/'parse.py'),p.name])) for p in runs]
def fmt(x):
 return f'{x:.2f}' if isinstance(x,float) else str(x)
def table(headers,rows):
 return '<div style="overflow:auto"><table><thead><tr>'+''.join(f'<th>{h}</th>' for h in headers.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{fmt(x)}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def cross(x,y,a,b):
 if b>=a:return '—'
 return max(0,math.ceil((y-x)/(a-b)))
summary=[]
for rs in zip(*(d[0] for d in data)):
 s,n=rs[0][:2]
 x,y,a,b,_,rep,e=map(med,zip(*(r[2:9] for r in rs)))
 summary.append([s,n,x,y,a,b,a/b,rep,e,cross(x,y,a,b),*(r[6] for r in rs)])
print(*summary,sep='\n')
def plot(rows):
 out=''
 for s in ['small','large']:
  out+=f'<div><h3>{s.capitalize()} bodies</h3>'
  for _,n,x,y,a,b,r,*z in [q for q in rows if q[0]==s]:
   out+=f'<div class="pair"><b>{n:,}</b><div>'
   for t,c in [(a,'#bd641d'),(b,'#1974bb')]:
    out+=f'<div class="bar"><i style="background:{c};width:{t/max(a,b)*67:.2f}%"></i>{t:.2f}</div>'
   out+=f'</div><strong>{r:.2f}×</strong></div>'
  out+='</div>'
 return '<div class="plots">'+out+'</div>'
detail=[]
for s in ['small','large']:
 for edits in zip(*(d[1][s+'5000'] for d in data)):
  a,b,c,e,l,m,u,v,_=map(med,zip(*(z[:9] for z in edits)))
  k,kind=edits[0][9:]
  detail.append([s,{0:'first',1250:'middle',2499:'last'}[k],kind,a,b,c,e,int(l),int(m),int(u),int(v)])
title='What must Hazel recheck when a binding moves?'
css=(P.parent/'100/index.html').read_text().split('<style>')[1].split('</style>')[0]
base='https://github.com/hazelgrove/hazel'
commits={'49844570151':'79b9d649e46f950d882601f61fa500895f0e8f3f','49845209624':'8524408aff3d3a0213ab6250342ca79c2683781c'}
ids=[p.stem[4:] for p in runs]
links=', '.join(f'<a href="{base}/actions/runs/{i}">run {i}</a> at <a href="{base}/commit/{commits[i]}">{commits[i][:10]}</a>' for i in ids)
machines=[p.read_text().splitlines()[0].removeprefix('STATICS-MACHINE ') for p in runs]
validation=(P/'data/validation.log').read_text().splitlines()
assert len(validation)==126 and all(l.endswith('ty=0 err=0 extra=0 stale=0') for l in validation[:-1])
meta=dict(validation=validation,machines=machines,title=title,runs=ids,commits={i:commits[i] for i in ids},units='milliseconds',raw=[d[2] for d in data])
(P/'data/meta.json').write_text(json.dumps(meta,indent=1))
lo=min(r[6] for r in summary)
hi=max(r[6] for r in summary)
nwin=sum(r[6]>1 for r in summary)
robust=sum(med([d[0][i][-1]*d[0][i][5] for d in data])>row[5] for i,row in enumerate(summary))
checks=[('Shadowing example',validation[:5],1),('Small',validation[5:65],4),('Large',validation[65:125],4)]
validation_table=table('Program|Repairs|Rejected captures|Nodes compared',[[label,len(g),k,sum(int(re.search(r"nodes=(\d+)",l)[1]) for l in g)] for label,g,k in checks])
trials=json.loads((P/'data/trials.json').read_text())
meta['scope_and_rename_trials']=trials
(P/'data/meta.json').write_text(json.dumps(meta,indent=1))
def v(i,s,n,k):
 return list(map(med,zip(*(trials[str(i)]['values'][f'{s}/{n}/{t}/{k}'] for t in (1,2)))))
def pair(i,s,n,k):
 a,b=v(i,s,n,k)[:2]
 return [a,b,f'{b/a:.2f}×']
shapes=['small','large']
sizes=[100,400,1000,2000,5000]
cases=[(s,n) for s in shapes for n in sizes]
def sess(s,n):
 a,b,g,i,d=v(6,s,n,'session')
 return [s,f'{n:,}',g+i,d,a,b,f'{b/a:.2f}×']
def plot6():
 out=''
 for s in shapes:
  out+=f'<section><h3>{s.capitalize()} bodies</h3>'
  for n in sizes:
   a,b,r=pair(6,s,n,'structural')
   out+=f'<div class="pair"><b>{n:,}</b><div>'
   for t,c in [(b,'#c67124'),(a,'#1974bb')]:
    out+=f'<div class="bar"><i style="background:{c};width:{t/max(a,b)*48:.2f}%"></i>{t:,.2f}</div>'
   out+=f'</div><strong>{r}</strong></div>'
  out+='</section>'
 return '<div class="plots">'+out+'</div>'
ac='https://adapton.github.io/adapton-consensus/reports'
archive='https://github.com/Adapton/adapton-consensus/tree/787500f2759beb65b1e7c501e4f5c0447cae383b/tools'
page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>{css}
.plots{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(335px,100%),1fr));gap:26px}}
.pair{{display:grid;grid-template-columns:48px 1fr 60px;align-items:center;border-top:1px solid var(--line);padding:7px 0;font-size:14px;font-variant-numeric:tabular-nums}}
.bar{{display:flex;gap:6px;align-items:center}}.bar i{{display:inline-block;height:10px;border-radius:0 3px 3px 0}}.pair strong{{text-align:right;color:var(--accent2)}}table{{white-space:nowrap}}td,th{{font-variant-numeric:tabular-nums;text-align:right;padding:6px 8px}}figure{{margin:22px 0;padding:15px;background:var(--paper);border:1px solid var(--line);border-radius:12px}}figcaption{{font-size:14px;color:var(--muted);margin-top:14px}}
</style></head><body><main>
<p class="series"><a href="../">Hazel reports</a> · ^report(102) · Revised 16 December 2026 · Work in progress</p>
<h1>{title}</h1>
<p class="subtitle">When an edit changes which declaration a variable means, can Hazel reuse the work of checking the rest of the program? We compare adapton-ml with Andrew Blinn’s <code>DefStatics</code> from the modular editor branch, including the cost of producing the summaries the editor needs.</p>
<ol class="outline"><li><a href="#edits">A deletion with one reader</a></li><li><a href="#cells">What a use depends on</a></li><li><a href="#rename">How to find the uses</a></li><li><a href="#position">Why the traversal matters</a></li><li><a href="#first">A session of 27 edits</a></li><li><a href="#literal">The original literal edits</a></li><li><a href="#validation">What agreed</a></li><li><a href="#next">What next</a></li><li><a href="#method">How this was put together</a></li></ol>
<p><small>Revision of 16 December. The <a href="https://github.com/matthewhammer/hazel-reports/tree/b25e42e7685361895b8e75b91ff60051508e33c2/102">first edition</a> timed edits to literals. This edition adds timed refactorings, changes of scope and the cost of retaining the traversal tree.</small></p>
<h2 id="edits">A deletion with one reader</h2>
<p>Delete a binding halfway through a chain of 5,000 small definitions. Only one reader loses its target. Finding it took about 0.13 ms. Yet the checker took 386.50 ms to deliver the new result. It had thrown away the tree it used to visit definitions in order.</p>
<p>We gave each definition an empty position beside it. Now a deletion empties a position, an insertion fills one, and a move does both. The same deletion took <b>98.65 ms</b> on the new run. Warm DefStatics took <b>131.27 ms</b>. How often does that advantage survive other edits?</p>
<figure><b>Structural edits in milliseconds</b> · <span style="color:#c67124">■</span> DefStatics above · <span style="color:#1974bb">■</span> Sparse traversal below
{plot6()}
<figcaption>Figure 1. Initial definition count at left. Each pair starts at zero and has its own scale. The ratio divides DefStatics time by sparse traversal time. Each trial contributes the median of seven insertions, deletions or moves. We average the two trial medians. Times include rebuilding the syntax from the supplied edit.</figcaption></figure>
<p>At 100 definitions, DefStatics finished first for both body sizes. At 400 and above, the sparse traversal finished first. At 5,000 the ratios reached <b>1.75×</b> for small bodies and <b>8.47×</b> for large ones. These are measurements of generated Hazel programs under Node. They exclude parsing, drawing and browser interaction.</p>
<h2 id="cells">What a use depends on</h2>
<p>Consider two declarations named <code>x</code>. The first defines an integer. The second temporarily hides it.</p>
<pre class="code" data-lang="hazel"><code>let x = 1 in
let y = x + x in
let x = 1.5 in
let w = x + y in w</code></pre>
<p>Rename the first declaration and both occurrences in <code>y</code> together. The <code>x</code> in <code>w</code> still refers to the float. Now remove the second declaration instead. The text of <code>w</code> stays the same, but its <code>x</code> now refers to the integer. A cache keyed only by the text of <code>w</code> would miss the change.</p>
{table('Change|What the lookup in w observes|What the checker must reconsider',[['Rename outer x and its uses','Same inner binder','Spelling changes in y'],['Change inner 1.5 to 1','Same binder, new entry','Type of x in w'],['Remove inner x','Different binder','Lookup and type in w'],['Remove both x bindings','No binder','Unbound uses in y and w']])}
<p>The demanded computation graph (DCG) records two reads. A cell for the item and spelling answers <em>which binder?</em> A cell for that stable binder identity answers <em>what entry?</em> Two occurrences of the same name in one right-hand side can share the first read. If the entry changes, the graph revisits its dependents even when the lookup still points to the same binder.</p>
{drawings.lookup("hazel102lookup")}
<p>For each spelling we keep two ordered maps. One locates declarations and the other locates items that read the name. A read takes the nearest preceding declaration. In a nonrecursive <code>let</code>, the right-hand side runs before its own binding becomes visible. A change at position <i>i</i> can therefore affect reads after <i>i</i> through the right-hand side of the next declaration of that spelling, inclusive. With no next declaration the interval extends to the end.</p>
<p>This specializes an idea from <a href="https://www.cs.cmu.edu/~guyb/papers/ABLT10.pdf"><cite>Traceable Data Types for Self-Adjusting Computation</cite></a> (Acar, Blelloch, Ley-Wild, Tangwongsan and Türkoğlu, 2010). Track the result of a collection operation so a change can identify the observations it disturbed. Here the observation is the binder returned by a lookup. A popular name can still require hundreds of updates.</p>
<h2 id="rename">How to find every use without scanning the program</h2>
<p>A capture-avoiding rename has a stronger guarantee than a general edit. Every rewritten use must keep its target, and every untouched use must keep its own. Renaming the inner <code>x</code> above to <code>y</code> would capture the existing <code>y</code> in <code>w</code>. The refactoring must reject it.</p>
<p>For the timed renames we compared a full scan with two directories that keep inverse use lists. One uses a mutable table. The other uses <code>Adapton.Hash_trie</code>. In each case both checkers pay for preparing the same edit. The graph also pays for publishing the updated lookup results.</p>
{table('Body|Directory|Build index|Prepare edit|DCG total|DefStatics total',[[s,m,v(4,s,5000,m)[4],*v(4,s,5000,m)[1:4]] for s in shapes for m in ('full','table','trie')])}
<p>Table 1. Milliseconds at 5,000 definitions. Each of two runs supplies the median of 16 renames. Index construction is a one-time charge outside the totals. Full mode includes scanning scopes and finding changed items in preparation. The indexed modes include capture checks, directory maintenance, rewriting and rebuilding the syntax.</p>
<p>For large bodies, preparing the edit fell from 1,731.78 ms with scans to 0.80 ms with the table and 1.12 ms with the trie. The trie’s directory operations alone took 0.28 ms. <b>The trie retained the benefit of indexed repair.</b> Building the trie cost 1,421.68 ms for large bodies, compared with 245.38 ms for the table. That initial cost matters more than the difference in lookup time here. The two runs disagree on which indexed strategy has the lower total, so the figures offer little reason to choose one on repair time alone.</p>
<h2 id="position">Why the traversal matters after lookup</h2>
<p>We then allowed edits that change resolution. The first implementation kept the per-name histories and cached analyses, but reconstructed its loop and three reductions for errors, warnings and names after a structural edit. The second kept all four trees alive. Empty positions forward the loop’s input and contribute empty results to the reductions.</p>
{drawings.tree("hazel102tree")}
<p>A binder carries its analysis when it moves. Its place in the traversal belongs to the position. Conflating those identities broke swaps in an early test. Deletion also changes the parent of the first surviving successor. We clear displaced entries from the editor’s overlay, include that successor in the repair, then recompute summaries backward toward the root. The unaffected suffix keeps its results.</p>
{drawings.loop("hazel102loop")}
{table('Body|Operation|Route writes|Rebuild DCG|Sparse DCG|Paired DefStatics',[[s,k,int(v(6,s,5000,k)[4]),v(5,s,5000,k)[0],*v(6,s,5000,k)[:2]] for s in shapes for k in ('drop','unbind')])}
<p>Table 2. Two individual edits at 5,000 definitions, averaged across trials in milliseconds. “Drop” removes the middle literal. “Unbind” changes a shared binder’s name and leaves its uses untouched. DefStatics here ran alongside the sparse version. Writes count publications to lookup cells.</p>
<p>In the original traversal, deleting one binding with one reader cost more for small bodies than leaving 313 reads unbound. The sparse traversal reverses that ordering. An edit’s position and the number of readers tell different parts of the story.</p>
{table('Body|Defs|Structural rebuild|Structural sparse|Structural DS|Fixed rebuild|Fixed sparse|Fixed DS',[[s,f'{n:,}',*[x for k in ('structural','fixed') for x in (v(5,s,n,k)[0],*v(6,s,n,k)[:2])]] for s,n in cases])}
<p>Table 3. Milliseconds per edit. DS is warm DefStatics from the sparse run. Fixed-order edits keep the same binders at the same positions and can still redirect many uses. Each trial has 20 fixed-order and seven structural edits. The two traversal implementations ran on different workers. Only each implementation’s own DefStatics comparison is paired.</p>
<p>Structural medians fell in all ten comparisons with the rebuild runs. Fixed-order medians rose in nine. At 5,000 small definitions the fixed-order median rose from 159.68 to 195.19 ms. The new loop has twice as many positions and also removes obsolete overlay keys. We have not separated those costs from machine variation. A workload dominated by changes to existing definitions gives a different reason to choose a representation than one dominated by moves.</p>
<h2 id="first">When does setup pay for itself?</h2>
<p>A user opening a file pays for the first check before making any edits. We charged each checker for that check and then added the measured times for all 27 changes in order. Each trial contributes one session. This keeps slow edits in the total.</p>
{table('Body|Defs|Sparse setup|DS setup|Sparse session|DS session|DS / sparse',[sess(s,n) for s,n in cases])}
<p>Table 4. Mean of two session totals in milliseconds. Sparse setup includes building the index, graph and initial summaries. Both paths pay for syntax reconstruction after each edit. The generator and the initial conversion into positions are outside both timers.</p>
<p>With small bodies, structural edits already favored sparse traversal at 400 definitions. The full session still favored DefStatics through 1,000 definitions. The first sampled session win came at <b>2,000 small definitions</b> and <b>400 large definitions</b>. At 5,000 large definitions even the initial DefStatics check took 53.79 seconds on average. That first check helps explain the session ratio. These sampled sizes give no exact crossover for other editing patterns.</p>
<h2 id="literal">What the original literal edits tell us</h2>
<p>The first experiment asked a narrower question from <a href="../100/">^report(100)</a>. If the set of binders stays fixed, how much work remains when a variable reads its binding directly? Each trial replaced a literal near the beginning, middle or end with another integer or with a float, starting from the original program each time.</p>
{table('Body|Defs|DefStatics|Direct cells|DS / cells|Repair and roots|Summaries',[[s,n,a,b,f'{r:.2f}×',p,q] for s,n,x,y,a,b,r,p,q,*_ in summary])}
<p>Table 5. Median milliseconds across six literal replacements per run, then across two runs. Direct cells had the lower combined median in {nwin} of ten cases. At 5,000 definitions the ratios were 2.20× and 4.15×. These edits excluded constructing the edit and finding uses. They cannot measure the benefit of an indexed rename or the cost of moving a declaration.</p>
<p>Changing the last integer to another integer in the large program reanalyzed only {detail[-1][8]} item yet rebuilt {detail[-1][10]:,} summaries. Each enclosing <code>let</code> carries information about the expression below it. Keeping the traversal tree still leaves this backward pass.</p>
<details><summary>All six literal replacements for each body size at 5,000 definitions</summary>
{table('Body|Position|Edit|DS ms|Cells ms|Repair ms|Summaries ms|Analyzed DS|Analyzed cells|Summed DS|Summed cells',detail)}
</details>
<h2 id="validation">What agreed with a fresh check?</h2>
<p>A warm check reuses the previous result. A cold check starts from scratch. We used three different checks. Their coverage matters because matching diagnostics alone would miss a use that silently changed its binding.</p>
{validation_table}
<p>Table 6. The <a href="{base}/actions/runs/49852478467">separate rename validation</a> at <a href="{base}/commit/68c1a32c62ad3a1e07c12ecb72cbde8576afbe8d">68c1a32c62</a> completed 125 repairs and rejected nine captures. Across 1,041,960 node comparisons we found no differences in type or error status, extra nodes or stale analyses. This test rebuilt the lexical index. Its node-level result applies to that test alone.</p>
<p><b>Indexed renames.</b> An independent scan checked the rewritten syntax. Warm DefStatics and the graph agreed on diagnostic IDs, free names, holes, overlay IDs and root elaboration. Steps 3 and 11, counting from zero, also checked summary fields against cold DefStatics.</p>
<p><b>Changes of scope.</b> Each traversal version passed 540 timed edits and 588 additional stress edits. A separate lexical scan checked every active lookup after every change. We compared summary fields and root syntax with cold DefStatics on 240 timed edits and all stress edits, using warm DefStatics otherwise with a cold fallback on disagreement. The sparse stress tests also checked all retained overlay keys. Syntactic equality ignores annotation identity. We did not compare every overlay value or every node type in these runs.</p>
<h2 id="next">What next</h2>
<ol><li>Concentrate insertions at one gap until it fills. Split a small block locally and measure relabeling, peak memory and the slowest edit against rebuilding the tree.</li><li>Run dense and sparse layouts in alternating order on the same worker. Vary overlay cleanup separately and count summaries recomputed after early and late edits.</li><li>Extend the lexical checks to nested functions, recursive groups and patterns before measuring the interaction in the browser.</li></ol>
<h2 id="method">How this was put together</h2>
<p>The baseline is the per-item checker from <a href="{base}/pull/2939">hazelgrove/hazel#2939</a> on the modular editors in <a href="{base}/pull/2469">hazelgrove/hazel#2469</a>. Both paths use Hazel’s checking code. The comparison with dev and the earlier trie implementation remains in ^report(100). We make no claim about a production editor deployment.</p>
<p>All timings use js_of_ocaml under Node on Ubuntu GitHub Actions workers, a Dune dev build without coverage and loop parameter K = 0. We generate alternating literal and consumer definitions. Small bodies add two values. Large bodies combine six conditionals. In the scope experiments every eighth consumer reads the same early binding. This creates the high fan-out example. The programs are nonrecursive chains of single-variable lets with reserved gaps.</p>
<p>For the scope trials we replay 15 scripted changes followed by six seeded shadow and undo pairs. We alternate checker order within each trial and reverse it across trials. We sum phases per edit before taking medians. Session totals use the actual sequence. Each ratio divides the combined times before rounding. Two trials leave substantial uncertainty about close results. For example, large-body sparse sessions at 5,000 definitions took 18.33 and 24.89 seconds.</p>
<ul><li>Literal replacements, {links}. The starting point was <a href="{base}/commit/a98b8beb9aa8b05fd4e12315d03c1b5e42126058">a98b8beb9a</a> with DefStatics at <a href="{base}/commit/f209d529f6491f58888ed73a82b3e06ca4a8b238">f209d529f6</a>. All 120 paired edits passed the original diagnostic and summary checks.</li>
<li><a href="{ac}/004/">Indexed renames</a> at <a href="{base}/commit/5bcd93ffb4aa0a0cbd06d105733cc33a3d191832">5bcd93ffb4</a> and <a href="{base}/commit/68df0e1a62c46abad476dcd96c0acf5fd41ea05f">68df0e1a62</a>. We reversed table and trie order between runs. <a href="{archive}/tc4">Raw records and commands</a>.</li>
<li><a href="{ac}/005/">Per-name histories with rebuilding</a> at <a href="{base}/commit/32c1fb02788a9942cf746d19a30ed615dee03891">32c1fb0278</a>. <a href="{archive}/tc5">Raw records and commands</a>.</li>
<li><a href="{ac}/006/">Sparse traversal and interactive edit timings</a> at <a href="{base}/commit/46b8ce2738c3ee8d268252f95dd44352013855af">46b8ce2738</a>. <a href="{archive}/tc6">Raw records and commands</a>. The <a href="data/trials.json">per-trial data</a> include worker models, phase medians and session totals.</li></ul>
</main></body></html>'''
(P/'index.html').write_text(page)
