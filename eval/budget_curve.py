"""Offline budget sensitivity for a frozen URL list. No live page or model calls."""
import json
from itertools import zip_longest
from pathlib import Path

ROOT=Path(__file__).parent

def order(routes):
    return list(dict.fromkeys(p for row in zip_longest(*(ids for _,ids in routes)) for p in row if p))

def measure(inputs,keys):
    if set(inputs)!=set(keys):
        raise ValueError('case mismatch')
    rows={}
    for k,arms in inputs.items():
        target=keys[k]['target']
        if set(arms)!={'direct','period','rotate1','rotate2'}:
            raise ValueError('unbalanced arms')
        rows[k]={}
        for a,r in arms.items():
            if len(r)!=3 or any(len(ids)<4 or len(set(ids))!=len(ids) for _,ids in r):
                raise ValueError('incomplete route or duplicate')
            hits=order(r)
            if len(hits)<12:
                raise ValueError('insufficient candidates')
            ranks=[ids.index(target)+1 if target in ids else None for _,ids in r]
            rows[k][a]=dict(route_ranks=ranks,rank=hits.index(target)+1 if target in hits else None,
                            budgets={str(n):target in hits[:n] for n in (4,8,12)})
    return rows

if __name__=='__main__':
    read=lambda name:json.loads((ROOT/name).read_text())
    result=measure(read('periods-input.json'),read('case-key.json'))
    if result!=read('periods-expected.json'):
        raise ValueError('frozen ranks changed')
    print('Verified 12 search lists at three reading budgets')
