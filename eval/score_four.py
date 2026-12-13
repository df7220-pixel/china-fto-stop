"""Recompute four-arm blind results from model usage and search traces; never requery."""
from pathlib import Path
import json
from relations import rank,order

def score(data,targets):
    if len(data)!=16 or {(r['i'],r['arm']) for r in data}!={(i,a) for i in range(4) for a in ('plain','skill','lite','plus')}:
        raise ValueError('unpaired input')
    for row in data:
        t=targets[row['i']]
        routes=[(q,ids) for q,ids,ms in row['routes']]
        if len(routes)>3 or any(len(ids)>10 or len(ids)!=len(set(ids)) for q,ids in routes):
            raise ValueError('query budget')
        def pos(hits):
            return hits.index(t)+1 if t in hits else None
        rr=pos(order(routes))
        rrf=pos(rank(routes))
        main=rr if row['arm']=='plain' else rrf
        u=row['usage']
        if u['prompt_tokens']+u['completion_tokens']!=u['total_tokens']:
            raise ValueError('usage mismatch')
        yield dict(i=row['i'],arm=row['arm'],rr=rr,rrf=rrf,main=main,
                   queries=len(routes),model=row['seconds'],search=sum(s for q,ids,s in row['routes'])/1000,**u)

if __name__=='__main__':
    read=lambda name:json.loads((Path(__file__).parent/name).read_text())
    rows=list(score(read('four-results.json'),read('four-key.json')))
    for r in rows:
        print(r)
    for arm in ('plain','skill','lite','plus'):
        part=[r for r in rows if r['arm']==arm]
        print(arm,{k:round(sum(r[k] for r in part),3) for k in ('prompt_tokens','completion_tokens','total_tokens','model','search','queries')})
        for k in ('main','rr','rrf'):
            print(k,[sum(0<(r[k] or 0)<=n for r in part) for n in (1,6,12)])

