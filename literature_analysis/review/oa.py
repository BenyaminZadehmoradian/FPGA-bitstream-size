import json,time,urllib.request,urllib.parse,sys
M="mailto=research@example.org"
SEL="id,doi,title,publication_year,primary_location,cited_by_count,abstract_inverted_index,referenced_works,authorships"
def get(url):
    for i in range(6):
        try:
            with urllib.request.urlopen(url,timeout=40) as r: return json.load(r)
        except Exception as e: time.sleep(2*(i+1))
    return None
def norm(w):
    if not w: return None
    ab=None
    if w.get('abstract_inverted_index'):
        pos=[(p,k) for k,v in w['abstract_inverted_index'].items() for p in v]; ab=' '.join(k for p,k in sorted(pos))
    loc=(w.get('primary_location') or {}).get('source') or {}
    return {'id':w['id'],'doi':w.get('doi'),'title':w.get('title'),'year':w.get('publication_year'),'venue':loc.get('display_name'),
            'cites':w.get('cited_by_count'),'abstract':ab,'refs':w.get('referenced_works',[]),
            'authors':[a['author']['display_name'] for a in (w.get('authorships') or [])][:6]}
def search(q,n=100,filt=None):
    u="https://api.openalex.org/works?"+urllib.parse.urlencode({'search':q,'per-page':n,'select':SEL})+"&"+M
    if filt: u+="&filter="+filt
    d=get(u); return [norm(w) for w in (d or {}).get('results',[])]
def title(t):
    u="https://api.openalex.org/works?"+urllib.parse.urlencode({'search':t,'per-page':3,'select':SEL})+"&"+M
    d=get(u); r=(d or {}).get('results',[])
    return norm(r[0]) if r else None
def cited_by(wid,maxn=600):
    out=[];cur='*'
    while cur and len(out)<maxn:
        u=f"https://api.openalex.org/works?filter=cites:{wid.split('/')[-1]}&per-page=200&cursor={cur}&select={SEL}&{M}"
        d=get(u)
        if not d: break
        out+=[norm(w) for w in d['results']]; cur=d['meta'].get('next_cursor')
        if not d['results']: break
    return out
def works(ids):
    out=[]
    for i in range(0,len(ids),50):
        chunk='|'.join(x.split('/')[-1] for x in ids[i:i+50])
        d=get(f"https://api.openalex.org/works?filter=openalex_id:{chunk}&per-page=50&select={SEL}&{M}")
        out+=[norm(w) for w in (d or {}).get('results',[])]
    return out
