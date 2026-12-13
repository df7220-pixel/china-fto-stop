"""Equal-budget replay. Input and time are attributed once per arm, including shared work."""
import json,sys
from pathlib import Path
from relations import rank,order
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'variants/china-fto-lite/scripts'))
from protect import protected
from dispatch import schedule

def read(name):
    return json.loads((ROOT/('equal-'+name+'.json')).read_text())

def pos(t,ids):
    return ids.index(t)+1 if t in ids else None

def score():
    cards,keys,data=map(read,('cards','key','results'))
    assert len(cards)==len(keys)==len(data)==20
    assert len({p for _,p in keys})==20
    for i,rec in enumerate(data):
        product,card=cards[i]
        target=keys[i][1]
        calls,hits=rec['calls'],rec['hits']
        assert rec['i']==i and len(calls)==3 and len(hits)==5
        plain=[c[0] or product for c in calls]
        plus=list(dict.fromkeys([plain[0]]+schedule(card,product,calls[0][0])+[product,card]))[:3]
        assert [h[0] for h in hits]==plain+plus[1:]
        assert all(len(ids)==len(set(ids))<=10 and ms>=0 for q,ids,ms in hits)
        for arm in ['plain','plus','protected']:
            a=arm=='plain'
            used=calls if a else calls[:1]
            routes=hits[:3] if a else hits[:1]+hits[3:]
            pairs=[(q,ids) for q,ids,_ in routes]
            lists=[ids for _,ids in pairs]
            rr=order(pairs)
            rrf=rank(pairs)
            keep=protected(lists)
            assert set(rr)==set(rrf)==set(keep)
            ranking={'plain':rr,'plus':rrf,'protected':keep}[arm]
            yield {'case':i+1,'arm':arm,'rank':pos(target,ranking),'rr':pos(target,rr),
                   'rrf':pos(target,rrf),'protected':pos(target,keep),'first':pos(target,lists[0]),
                   'input':sum(c[1]['prompt_tokens'] for c in used),
                   'output':sum(c[1]['completion_tokens'] for c in used),
                   'model':round(sum(c[2] for c in used)+(0 if a else rec['dt']),5),
                   'search':sum(t for _,_,t in routes)/1000}

if __name__=='__main__':
    rows=list(score())
    for name in ('plain','plus','protected'):
        a=[r for r in rows if r['arm']==name]
        print(name,{k:round(sum(r[k] for r in a),4) for k in ('input','output','model','search')})
        for k in ('rank','rr','rrf','protected','first'):
            print(k,[sum((r[k] or 999)<=n for r in a) for n in (1,6,12)])
    import csv
    with (ROOT/'equal.csv').open(encoding='utf8') as f:
        assert list(csv.reader(f))==[list(rows[0])]+[[format(x,'.8g') if isinstance(x,float) else str(x) if x is not None else '' for x in r.values()] for r in rows]
