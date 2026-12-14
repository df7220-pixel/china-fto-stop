"""Offline check of paired ranks; no model or vendor access."""
from local09 import here,read
base=set(read(here/'local09.json')['ids'])
m=read(here/'motor10.json')
new=set(m['added'])
target=read(here/'strong-replay-01.json')['targets'][3]
assert len(base)==1587 and len(new-base)==492 and target in base-new
for name in ('whole','parts','combined','best','rrf'):
    row=m[name]
    assert len(set(row))==len(row)==300 and set(row)<=base|new
    print(name,[p for p in row if p in base].index(target)+1,row.index(target)+1)
r=read(here/'proxy10.json')
assert len(set(r['ids']))==len(r['ids'])==512
for name in ('whole','mean','best','mixed','rrf','keep10','keep30'):
    row=r[name]
    assert len(row)==512 and all(1<=n<=8000 for n in row)
    print(name,[sum(n<=k for n in row) for k in (1,10,30,100,300)])
    for k in (10,30):
        pairs=list(zip(r['whole'],row))
        print(k,'gain/loss',sum(b<=k<a for a,b in pairs),sum(a<=k<b for a,b in pairs))
