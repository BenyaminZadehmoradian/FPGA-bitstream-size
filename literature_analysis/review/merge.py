import json,re,collections,csv
def nt(t): return re.sub(r'[^a-z0-9]','',(t or '').lower())[:80]
P={}
def add(p,src,via):
    if not p or not p.get('title'): return
    k=nt(p['title'])
    if not k: return
    e=P.setdefault(k,{'title':p['title'],'year':p.get('year'),'venue':p.get('venue'),'abstract':p.get('abstract'),'doi':None,'cites':p.get('citationCount',p.get('cites')),'via':set(),'src':set()})
    e['via'].add(via); e['src'].add(src)
    if not e['abstract'] and p.get('abstract'): e['abstract']=p['abstract']
    d=p.get('doi') or (p.get('externalIds') or {}).get('DOI')
    if d and not e['doi']: e['doi']=d.replace('https://doi.org/','')
    if not e['venue'] and p.get('venue'): e['venue']=p['venue']
for fn,src in (('graph.jsonl','s2'),('g2.jsonl','oa')):
    try: lines=open(fn).read().splitlines()
    except FileNotFoundError: continue
    for l in lines:
        r=json.loads(l)
        if 'seed' in r:
            add(r.get('paper'),src,'seed:'+r['seed']); add(r.get('oa'),src,'seed:'+r['seed'])
            for c in r.get('cites',[]): add(c,src,'cites:'+r['seed'])
            for c in r.get('refs',[]): add(c,src,'ref:'+r['seed'])
        else:
            for c in r['results']: add(c,src,'q:'+r['search'])
KW={'bitstream':3,'reconfigur':2,'configuration':2,'fpga':2,'frame':1,'compress':2,'floorplan':2,'placement':1,'partial':1,'relocat':2,'icap':2,'scrub':1,'difference':1,'boot':1,'pblock':3,'readback':1}
rows=[]
for k,e in P.items():
    txt=(e['title']+' '+(e['abstract'] or '')).lower()
    s=sum(w for kw,w in KW.items() if kw in txt)
    nseed=len({v.split(':',1)[1] for v in e['via'] if v.startswith('cites:') or v.startswith('ref:')})
    rows.append(dict(score=s+2*nseed,nseed=nseed,year=e['year'],title=e['title'],venue=e['venue'],doi=e['doi'],cites=e['cites'],via=';'.join(sorted(e['via']))[:300],abstract=(e['abstract'] or '')[:1500]))
rows.sort(key=lambda r:-r['score'])
with open('all.csv','w',newline='') as f:
    w=csv.DictWriter(f,rows[0].keys()); w.writeheader(); w.writerows(rows)
print(len(rows))
