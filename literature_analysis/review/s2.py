import json, time, urllib.request, urllib.parse, os, sys
F="title,year,venue,externalIds,citationCount,abstract,authors"
def get(url, tries=6):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=30) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429,500,502,503,504): time.sleep(3*(i+1)); continue
            if e.code==404: return None
            raise
        except Exception: time.sleep(3*(i+1))
    return None
def edges(pid, kind):
    out=[]; off=0
    while True:
        d=get(f"https://api.semanticscholar.org/graph/v1/paper/{pid}/{kind}?fields={F}&limit=100&offset={off}")
        time.sleep(1.1)
        if not d or not d.get('data'): break
        key='citingPaper' if kind=='citations' else 'citedPaper'
        out+= [x[key] for x in d['data'] if x.get(key) and x[key].get('title')]
        if 'next' not in d: break
        off=d['next']
        if off>=1000: break
    return out
def search(q, n=100):
    d=get("https://api.semanticscholar.org/graph/v1/paper/search?"+urllib.parse.urlencode({'query':q,'fields':F,'limit':n}))
    time.sleep(1.1)
    return (d or {}).get('data',[]) or []
def match(t):
    d=get("https://api.semanticscholar.org/graph/v1/paper/search/match?"+urllib.parse.urlencode({'query':t,'fields':F}))
    time.sleep(1.1)
    return (d or {}).get('data',[None])[0] if d else None
