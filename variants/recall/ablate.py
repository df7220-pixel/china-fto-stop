"""Ablate one space-separated unit at a time. No target or case inputs."""
from itertools import zip_longest

def expand(queries):
    seed=list(dict.fromkeys(' '.join(q.split()) for q in queries if q.strip()))
    extra=[]
    for query in seed:
        words=query.split()
        if len(words)>=3:
            extra.extend(' '.join(words[:i]+words[i+1:]) for i in range(len(words)))
    return list(dict.fromkeys(seed+extra))

def fuse(routes,method='rr'):
    routes=[list(dict.fromkeys(r)) for r in routes]
    order=list(dict.fromkeys(p for row in zip_longest(*routes) for p in row if p))
    if method=='rr':
        return order
    if method!='rrf':
        raise ValueError(method)
    scores=dict.fromkeys(order,0.)
    for route in routes:
        for i,p in enumerate(route,1):
            if p:
                scores[p]+=1/(10+i)
    return sorted(order,key=lambda p:-scores[p])
