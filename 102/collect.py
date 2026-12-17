"""python3 102/collect.py ../adapton-consensus at 787500f2759b. Archive per-trial medians and elapsed session totals."""
from pathlib import Path
from statistics import median
import json,runpy,sys
out={}
for n in (4,5,6):
 d=runpy.run_path(str(Path(sys.argv[1])/f'tools/tc{n}/measure.py'))
 d['check']()
 a={}
 for s in d['shapes']:
  for size in d['sizes']:
   for t in (1,2):
    if n==4:
     for m in d['modes']:
      g=d['batches'][d['runs'][t-1],s,size,m]
      a[f'{s}/{size}/{t}/{m}']=[median(r[k] for r in g) for k in ('index','prepare','all','paired','setup')]
    else:
     g=d['pick'](s,size,t)
     for key,w in [('fixed',False),('structural',True),('drop','drop'),('unbind','unbind')]:
      h=d['pick'](s,size,t,w)
      a[f'{s}/{size}/{t}/{key}']=[median(r[k] for r in h) for k in ('total','baseline','layout','index','puts','checked')]
     r=g[0]
     a[f'{s}/{size}/{t}/session']=[r['setup']+r['graph']+sum(x['total'] for x in g),r['base']+sum(x['baseline'] for x in g),r['graph'],r['setup'],r['base']]
 out[str(n)]=dict(machines=d['machines'],values=a)
out['columns']={'4':'index prepare all paired setup','5-6':'total baseline layout index puts checked','session':'total baseline graph setup base'}
Path(__file__).with_name('data').joinpath('trials.json').write_text(json.dumps(out,indent=1)+'\n')
