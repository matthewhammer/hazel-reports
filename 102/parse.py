from pathlib import Path
import json,re,math,sys
from statistics import median as med
from collections import defaultdict
from html import escape
P=Path(__file__).resolve().parent
rows=defaultdict(dict)
raw=[]
for line in (P/'data'/sys.argv[1]).read_text().splitlines():
 m=re.search(r'STATICS-(DEFSTATICS|ADAPTON-ITEM)(-SETUP)? shape=.*',line)
 if not m: continue
 d=dict(re.findall(r'(\w+)=([^ ]+)',m[0].strip()))
 assert 'false' not in d.values(), d
 k=d['shape'],int(d['defs']),int(d.get('k',-1)),d.get('edit','setup')
 rows[k][m[1]]=d
 raw.append(m[0])
assert len(rows)==70 and all(len(v)==2 for v in rows.values())
groups=defaultdict(list)
setup={}
for (shape,n,k,edit),v in sorted(rows.items()):
 a,b=v['DEFSTATICS'],v['ADAPTON-ITEM']
 if k==-1:
  setup[shape,n]=float(a['first_run_ms']),float(b['first_run_ms'])+float(b['eager_ms'])
  continue
 f=lambda key:float(b[key])
 rep=f('trie_ms')+f('agg_ms')
 t=rep+f('eager_ms')
 groups[shape,n].append([float(a['ds_ms']),t,rep,f('eager_ms'),int(a['analyzed']),int(b['reanalyzed']),int(a['summed']),int(b['eager_summed']),med([float(a[q]) for q in ('ds_ms','ds_ms2','ds_ms3')]),k,edit])
summary=[]
for key,g in sorted(groups.items(),reverse=False):
 assert len(g)==6
 x,y=setup[key]
 a,b,c,d,*_=map(med,zip(*[r[:9] for r in g]))
 cross= max(0,math.ceil((y-x)/(a-b))) if a>b else ('—' if y>x else 'initial')
 summary.append([*key,x,y,a,b,a/b,c,d,cross,med([r[8] for r in g])/b])
summary.sort(key=lambda r:(r[0]!='small',r[1]))
print(json.dumps([summary,{s+str(n):v for (s,n),v in groups.items()},raw]))
