import json
from s2 import match, search as s2search
from oa import *
seeds=json.load(open('seeds.json'))
BROAD={'X0','X1','X7','X12','X13','X14','X17'}
done=set()
try:
    for l in open('g2.jsonl'): done.add(json.loads(l).get('seed') or ('Q:'+json.loads(l).get('search','')))
except FileNotFoundError: pass
out=open('g2.jsonl','a')
for sid,t in seeds:
    if sid in done: continue
    p=match(t)
    rec={'seed':sid,'query':t,'paper':p}
    doi=((p or {}).get('externalIds') or {}).get('DOI')
    w=None
    if doi:
        d=get(f"https://api.openalex.org/works/doi:{doi}?select={SEL}&{M}")
        w=norm(d) if d else None
    if not w and p:
        w=title(p['title'])
        if w and w['title'] and w['title'].lower()[:30]!=p['title'].lower()[:30]: w=None
    rec['oa']=w
    if w and sid not in BROAD:
        rec['cites']=cited_by(w['id'],800)
        rec['refs']=works(w['refs']) if w['refs'] else []
    out.write(json.dumps(rec)+'\n'); out.flush()
    print(sid,'|',(p or {}).get('title','NOMATCH')[:55],'| oa',bool(w),len(rec.get('cites',[])),len(rec.get('refs',[])),flush=True)
Q=json.load(open('queries.json'))
for q in Q:
    if 'Q:'+q in done: continue
    r=search(q,100)
    out.write(json.dumps({'search':q,'results':r})+'\n'); out.flush()
    print('Q',q,len(r),flush=True)
print('DONE')
