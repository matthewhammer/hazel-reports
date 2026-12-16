from pathlib import Path
from statistics import median as med
import json,subprocess,math,re
P=Path(__file__).resolve().parent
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
print(*detail,sep='\n')
title='Direct binding cells in Hazel’s incremental type checker'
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
page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>{css}
.plots{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(335px,100%),1fr));gap:26px}}
.pair{{display:grid;grid-template-columns:48px 1fr 60px;align-items:center;border-top:1px solid var(--line);padding:7px 0;font-size:14px;font-variant-numeric:tabular-nums}}
.bar{{display:flex;gap:6px;align-items:center}}.bar i{{display:inline-block;height:10px;border-radius:0 3px 3px 0}}.pair strong{{text-align:right;color:var(--accent2)}}table{{white-space:nowrap}}td,th{{font-variant-numeric:tabular-nums;text-align:right;padding:6px 8px}}figure{{margin:22px 0;padding:15px;background:var(--paper);border:1px solid var(--line);border-radius:12px}}figcaption{{font-size:14px;color:var(--muted);margin-top:14px}}
</style></head><body><main>
<p class="series"><a href="../">Hazel reports</a> · ^report(102) · 16 December 2026 · Experiment</p>
<h1>{title}</h1>
<p class="subtitle">How much time does an edit take when Hazel reads each variable’s binding directly and still produces every item’s summary? The comparison is Andrew Blinn’s modular editor cache, <code>DefStatics</code>, on the same programs as <a href="../100/">^report(100)</a>.</p>
<ol class="outline"><li><a href="#edits">Full edit times</a></li><li><a href="#cells">Which dependencies change</a></li><li><a href="#position">Why position matters</a></li><li><a href="#first">When setup pays off</a></li><li><a href="#validation">Renaming and shadowing</a></li><li><a href="#next">What next</a></li><li><a href="#method">How this was put together</a></li></ol>
<h2 id="edits">Full edit times</h2>
<p><b>Direct cells took less time in {nwin} of 10 comparisons.</b> Across the ten programs, the ratio of DefStatics time to direct-cell time ranged from {lo:.2f}× to {hi:.2f}×. The 100-definition small case split between runners (0.93× and 1.04×), so it has no clear winner. At 5,000 definitions the small and large cases favor direct cells by 2.20× and 4.15× respectively. These ratios compare against DefStatics. They do not isolate the effect of replacing the trie. The figures include the work of producing each item’s summary and grafting the elaboration.</p>
<figure><b>Milliseconds per edit</b> · <span style="color:#bd641d">■</span> DefStatics above · <span style="color:#1974bb">■</span> direct cells below
{plot(summary)}<figcaption>Figure 1. Each pair shares a linear scale starting at zero. Scales vary between pairs. Left, definition count. Right, DefStatics divided by direct cells. Values above 1 favor direct cells.</figcaption></figure>
<h2 id="cells">Which dependencies change</h2>
<p>Each program alternates a literal binding and a consumer. A small body adds the new value to the preceding result. A large one combines six conditionals. For example, changing <code>a1</code> from an integer to a float can change the analysis of <code>b1</code>.</p>
<pre><code>let a0 = 0 in let b0 = a0 + 0 in
let a1 = 1 in let b1 = a1 + b0 in
let a2 = 2 in let b2 = a2 + b1 in b2</code></pre>
<p>In <a href="../100/">^report(100)</a> each step extended a persistent hash trie. Here, the first traversal associates each generated name with its binding’s tile ID. Every use reads the corresponding context entry with <code>Adapton.get</code> inside a memoized analysis. The demanded computation graph records the dependency. Writing an equal entry leaves its readers clean. The loop carries a constant empty context between definitions.</p>
<p>This adapts the <a href="https://adapton.github.io/adapton-consensus/reports/003/">adapton-ml binding optimization</a> to Hazel. Both paths call the modular editor’s item checker. DefStatics walks the chain to find reusable items. The direct path receives the edited index and repairs the graph. Both call <code>DefStatics.summarize</code> to rebuild the affected summaries.</p>
<h2 id="position">Why position matters</h2>
<p>An early edit leaves few enclosing summaries to rebuild. The last literal has almost the whole chain above it. Even when only one item needs analysis, every enclosing summary can incorporate the changed elaboration.</p>
{table('Body|Position|Edit|DefStatics ms|Cells ms|Repair + roots ms|Summaries ms|Analyzed D|Analyzed C|Summed D|Summed C',detail)}
<p>Table 1. All six edits at 5,000 definitions. D denotes DefStatics and C direct cells. Counts come from the two implementations. Repair includes the three root aggregates. The columns show separate medians. The independent suffix lookup is excluded.</p>
<p>For the last type-preserving edit in the large program, the direct checker reanalyzed {detail[-1][8]} item and rebuilt {detail[-1][10]:,} summaries. Of its {detail[-1][4]:.2f} ms, {detail[-1][6]:.2f} ms went into those summaries. The first type-preserving edit needed just {detail[7][10]} summary and took {detail[7][4]:.2f} ms overall.</p>
<h2 id="first">When setup pays off</h2>
{table('Body|Defs|D setup|C setup|D edit|C edit|D/C|C repair + roots|C summaries|Break-even edits|'+'|'.join('D/C run '+str(i+1) for i in range(len(ids))),summary)}
<p>Table 2. Times in milliseconds. Break-even estimates the first whole number of typical edits at which the initial check plus repairs costs no more with direct cells. A dash means there is no sustained advantage at these rates. This model assumes the same edit mix throughout. It does not measure a long editing session.</p>
<p>Using the median of three DefStatics calls per edit to reduce sensitivity to pauses gives direct cells the lower median in {robust} of 10 cases. The main comparison follows ^report(100) and uses the first call. Only DefStatics has these repeated calls. Small differences should be treated cautiously.</p>
<h2 id="validation">Renaming and shadowing</h2>
<p><b>Direct binding cells survived renaming and shadowing once each use tracked which binder it resolved to.</b> The timed version above maps each spelling to one binding. A second implementation adds a resolution cell keyed by the definition and spelling. Each analysis reads that cell, then reads the selected binding’s entry. The binding retains its tile ID through a rename.</p>
<pre><code>let x = 1 in
let y = x + x in
let x = 1.5 in
let w = x + y in w</code></pre>
<p>Renaming the outer <code>x</code> rewrites both uses in <code>y</code>. Renaming the inner one rewrites only the use in <code>w</code>. Renaming the inner binder to <code>y</code> would capture the existing use of <code>y</code>. The refactoring rejects that candidate before updating the graph by checking every occurrence’s binding ID.</p>
<p>We also deliberately changed just the inner binding site to <code>z</code>. The unchanged <code>x</code> in <code>w</code> then denotes the outer integer instead of the float. The checker had to remove a type error and restore it on undo.</p>
{validation_table}
<p>Table 3. The <a href="{base}/actions/runs/49852478467">validation run</a> at <a href="{base}/commit/68c1a32c62ad3a1e07c12ecb72cbde8576afbe8d">68c1a32c62</a> completed 125 repairs and rejected nine captures. For both body sizes we tested 10, 100, 400 and 1,000 definitions. Each program included eight seeded random choices of binder plus targeted edits to outer, inner, middle and final bindings and resets.</p>
<p>Across 1,041,960 node comparisons there were zero type or error-status differences, extra nodes or stale analyses. We checked definition nodes against a fresh whole-program analysis. Both the repaired graph and warm DefStatics agreed with cold DefStatics on every summary’s diagnostic IDs, free names, hole flag, overlay IDs and elaboration under <code>Exp.fast_equal</code>. This compares syntax without annotation identity.</p>
<p>The scope is nonrecursive chains of single-variable lets. This validation rebuilds the lexical index over the entire program on each edit. The timing figures above exclude that cost and do not establish rename speedups.</p>
<h2 id="next">What next</h2>
<ol><li>Measure end-to-end rename costs with incremental name resolution and extend the cases to nested functions and patterns.</li><li>Measure the old trie and direct cells in alternating order in the same build to isolate the effect of changing the representation.</li></ol>
<h2 id="method">How this was put together</h2>
<p>Starting from <a href="{base}/commit/a98b8beb9aa8b05fd4e12315d03c1b5e42126058">a98b8beb9a</a>, the full-output experiment on the <a href="{base}/pull/2939">per-item branch #2939</a> of <a href="{base}/pull/2469">the modular editors #2469</a>, this study holds the baseline at <a href="{base}/commit/f209d529f6491f58888ed73a82b3e06ca4a8b238">f209d529f6</a>. The earlier dev comparisons remain in ^report(100).</p>
<p>GitHub Actions, Ubuntu, js_of_ocaml under Node, Dune dev profile without coverage, K = 0. {links}. Runner CPU counts and models in that order were {" and ".join(machines)}. Compare within each run first. The combined ratio divides the two combined times. Each process checks both shapes at 100, 400, 1,000, 2,000 and 5,000 definitions. Each edit starts from the original program, replacing the first, middle or last literal with another integer or the float 1.5. Timing excludes parsing, edit construction, undo, validation and the optional suffix query. Each point takes the median of six edits within a run, then the median across runs. These six cases represent different work, so their spread is not a noise estimate.</p>
<p>For all {60*len(ids)} paired edits, DefStatics’ error IDs matched a cold check. Direct cells passed the aggregate and suffix checks and matched the cold check on each summary’s error IDs, warning and unused IDs, free names, hole flag and overlay IDs. The harness constructs elaborations but does not compare complete elaboration trees or every type annotation.</p>
</main></body></html>'''
(P/'index.html').write_text(page)
