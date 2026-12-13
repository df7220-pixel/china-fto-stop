"""Rebuild all five plans without model or network; count each shared query once per arm."""
import json,sys,csv
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'variants/china-fto-lite/scripts'))
from protect import protected
from dispatch import schedule
from semantic import expand
from relations import order
def read(key):
    return json.loads((ROOT/f'five-{key}.json').read_text())

def score():
    cards,keys,data=map(read,('cards','key','results'))
    assert len(cards)==len(data)==len(keys)==len(set(p for _,p in keys))==20
    for i,record in enumerate(data):
        product,card=cards[i]
        target=keys[i][1]
        (n,calls,plus,dt,variants),hits=record['row'],record['hits']
        assert n==i and len(calls)==3
        raw=calls[0][0]
        plain=[q or product for q,u,s in calls]
        assert plus==list(dict.fromkeys([plain[0]]+schedule(card,product,raw)+[product,card]))[:3]
        plans=dict(single=plain[:1],plain=plain,plus=plus)
        for mode in ('terms','relation'):
            plans[mode]=expand(card,product,raw,mode,frozen=True)
            assert plans[mode]==variants[mode][0]
        assert set(hits)==set(q for qs in plans.values() for q in qs)
        for arm,qs in plans.items():
            assert len(qs)==(1 if arm=='single' else 3)
            unique=list(dict.fromkeys(qs))
            lists=[hits[q][0] for q in qs]
            assert all(len(ids)==len(set(ids))<=10 for ids in lists)
            rr=order(list(zip(qs,lists)))
            ranked=rr if arm in ('single','plain') else protected(lists)
            pos=lambda result:result.index(target)+1 if target in result else 0
            used=calls if arm=='plain' else calls[:1]
            overhead=variants[arm][1] if arm in variants else dt if arm=='plus' else 0
            yield [i+1,arm,pos(ranked),pos(rr),len(unique),
                   sum(c[1]['prompt_tokens'] for c in used),sum(c[1]['completion_tokens'] for c in used),
                   round(sum(c[2] for c in used)*1000000+overhead*1000000),sum(hits[q][1] for q in unique)]
if __name__=='__main__':
    rows=list(score())
    with (ROOT/'five.csv').open() as f:
        assert list(csv.reader(f))[1:]==[[str(x) for x in row] for row in rows]
    for arm in ('single','plain','plus','terms','relation'):
        a=[r for r in rows if r[1]==arm]
        print(arm,[sum(0<r[2]<=k for r in a) for k in (1,6,12)],sum(0<r[3]<=6 for r in a),[sum(r[k] for r in a) for k in range(4,9)])
