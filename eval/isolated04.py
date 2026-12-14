"""Replay two snapshots without rerunning the query writers."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'variants/recall'))
from ablate import fuse
x=json.loads(Path(__file__).with_name('isolated04.json').read_text(encoding='utf8'))
q=x['q']
assert all(len(rows)==7 and all(len(r)==3 for r in rows) for rows in q.values())
assert all(len({q[g][i][0] for g in q})==1 for i in range(7))
for j,d in enumerate(x['snapshots']):
    assert set(d)=={k for rows in q.values() for row in rows for k in row}
    assert all(0<len(v)<=10 and len(v)==len(set(v)) for v in d.values())
    print('round',j+1,'short',sum(len(v)<10 for v in d.values()))
    for arm,rows in q.items():
        out=[]
        for i,keys in enumerate(rows):
            routes=[d[k] for k in keys]
            order=fuse(routes)
            t=x['targets'][i]
            def rank(ids):
                return next((n for n,v in enumerate(order,1) if v in ids),0)
            out.append((rank([t]),rank([t,x['published'][i]]),int(t in routes[0])))
        print(arm,out,'@10,30,strict5,new',sum(0<a<=10 for a,b,c in out),sum(a>0 for a,b,c in out),sum(0<a<=10 and i not in (2,4) for i,(a,b,c) in enumerate(out)),sum(a>0 and not c for a,b,c in out))
