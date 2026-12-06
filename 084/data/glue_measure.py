import re,json,collections,sys
app=open('/home/matthew/hazeljs-examples-ports/world/app.js').read()
lines=app.split('\n')
glue={}
for l in open('glue-list.txt'):
    m=re.match(r'\s*(\d+)\s+(\S+)',l)
    if m: glue[m.group(2)]=int(m.group(1))
# top-level items, two spaces in
starts=[]
for i,l in enumerate(lines):
    m=re.match(r'  (?:async )?(?:function\*? (\w+)\(|(?:const|let) (\w+) = )',l)
    if m: starts.append((i,m.group(1) or m.group(2)))
body={}
for k,(i,n) in enumerate(starts):
    j=starts[k+1][0] if k+1<len(starts) else len(lines)
    body.setdefault(n,"\n".join(lines[i:j]))
def strip(t): return re.sub(r'(^|[ \t])//[^\n]*',r'\1',t)
G={n:strip(body[n]) for n in glue if n in body}
out={}
# 1. builders
B=[n for n in G if n.endswith('Build')]
generic=[n for n in B if re.search(r'\bparts?Build\(',G[n]) and len(G[n])<600]
hand=[n for n in B if n not in generic]
out['builders']={'n':len(B),'chars':sum(len(G[n]) for n in B),'generic':len(generic),'generic_chars':sum(len(G[n]) for n in generic),'hand':len(hand),'hand_chars':sum(len(G[n]) for n in hand),
  'hand_jitPart':sum(1 for n in hand if 'jitPart(' in G[n]), 'hand_top':sorted(((len(G[n]),n) for n in hand),reverse=True)[:6]}
# 2. holders: const XH = { mode: ...
H=[n for n in G if re.match(r'^[A-Z0-9_]+$',n) and re.search(r'=\s*\{\s*mode:',G[n])]
out['holders']={'n':len(H),'chars':sum(len(G[n]) for n in H),'with_query':sum(1 for n in H if 'Q.get(' in G[n]),'avg':round(sum(len(G[n]) for n in H)/max(1,len(H)))}
# 3. Hz predicates
Z=[n for n in G if n.endswith('Hz')]
out['hz']={'n':len(Z),'chars':sum(len(G[n]) for n in Z)}
# 4. handle tables: entries k: (args) => k(args)
O=[n for n in G if n.endswith('Of')]
eta=re.compile(r'(\b\w+): \(([\w, ]*)\) => \1\(\2\)(?=[,\s}])')
tot=0;cnt=0
for n in O:
    for m in eta.finditer(G[n]): cnt+=1; tot+=len(m.group(0))-len(m.group(1))
out['tables']={'n':len(O),'chars':sum(len(G[n]) for n in O),'eta_entries':cnt,'eta_saved_if_shorthand':tot,
  'entries':sum(len(re.findall(r'\b\w+: ',G[n])) for n in O)}
# 5. dispatchers: the pattern  xHz() ? X.fn.f(...) : fJS(...)   or if (xHz()) ... else fJS
disp=re.compile(r'\w+Hz\(\)\s*\?|if \(\w+Hz\(\)\)')
D=[n for n in G if disp.search(G[n])]
out['dispatch']={'functions':len(D),'chars':sum(len(G[n]) for n in D),'sites':sum(len(disp.findall(G[n])) for n in D),
  'one_liners':sum(1 for n in D if G[n].count('\n')<=1),'one_liner_chars':sum(len(G[n]) for n in D if G[n].count('\n')<=1)}
# 6. drawing hand-over: …Layer, …Call
L=[n for n in G if n.endswith('Layer') or n.endswith('Call')]
push=sum(len(re.findall(r'\.push\(\{',G[n])) for n in L)
recs=sum(sum(len(m) for m in re.findall(r'\.push\(\{[^}]*\}\)',G[n])) for n in L)
out['handover']={'n':len(L),'chars':sum(len(G[n]) for n in L),'record_pushes':push,'record_push_chars':recs,
  'replay_calls':sum(len(re.findall(r'Replay|replay|PaintBuf|hzPaint',G[n])) for n in L)}
# 7. replayCalls
r=G.get('replayCalls','')
cases=re.findall(r'case (\d+):([^\n]*)',r)
simple=[c for c in cases if re.match(r'\s*c\.\w+\(b\[i( \+ \d)?\](, b\[i \+ \d\])*\);\s*i \+= \d+;\s*break;',c[1])]
out['replay']={'chars':len(r),'cases':len(cases),'simple_method_cases':len(simple)}
# all glue
out['all']={'functions':len(G),'chars':sum(len(t) for t in G.values()),'listed':sum(glue.values())}
json.dump(out,open('glue-measure.json','w'),indent=1); print(json.dumps(out,indent=1))
# 8. keys repeated across the handle tables
keys=collections.Counter()
for n in O:
    for k in set(re.findall(r'[{,]\s*(\w+):',G[n])): keys[k]+=1
rep=[(k,c) for k,c in keys.items() if c>=3]
out['tables']['keys_in_3plus']=sorted(rep,key=lambda x:-x[1])[:20]
# 9. hand-over: the part before the first Hazel call (prep) vs after
pre=0;post=0;nn=0
for n in L:
    t=G[n]; m=re.search(r'\w+H\.fn\w*[.(]|hzPaint\(',t)
    if m: pre+=m.start(); post+=len(t)-m.start(); nn+=1
out['handover'].update({'with_call':nn,'before_call':pre,'from_call':post})
# 10. the 'JS' twins' fallback lines inside glue: sites calling a …JS function
js_sites=sum(len(re.findall(r'\b\w+JS\(',G[n])) for n in G)
out['js_fallback_sites']=js_sites
json.dump(out,open('glue-measure.json','w'),indent=1)
print(json.dumps({k:out[k] for k in ('tables','handover')},indent=0)[:1500]); print('js sites',js_sites)
