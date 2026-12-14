"""Compare matched queries, groups and cases. Missing keys are not misses."""
import json,sys,itertools
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'variants/recall'))
from ablate import fuse
def read(name):
    return json.loads((root/(name+'.json')).read_text(encoding='utf8'))
x=read('isolated04')
q=x['q']
rows=[(g,i,ks) for g in q for i,ks in enumerate(q[g])]
case={k:i for _,i,ks in rows for k in ks}
assert len(case)==61 and all(case[k]==i for _,i,ks in rows for k in ks)
data={s:read('interface05-'+s) for s in ['web','hub','native']}
data['native']={k:v['ids'] for k,v in data['native'].items() if 'ids' in v}
def rank(i,ls,linked):
    labels={x['targets'][i]}
    if linked and x['published'][i]:labels.add(x['published'][i])
    return next((j for j,p in enumerate(ls,1) if p in labels),0)
for s,d in data.items():
    assert set(d)<=set(case) and all(len(v)==len(set(v))<=10 for v in d.values())
    print(s,'valid,empty,positions',len(d),sum(not v for v in d.values()),sum(map(len,d.values())))
    print('hits',[(case[k]+1,k,rank(case[k],v,False),rank(case[k],v,True)) for k,v in d.items() if rank(case[k],v,True)])
for a,b in itertools.combinations(data,2):
    keys=data[a].keys() & data[b].keys()
    valid=[(g,i,ks) for g,i,ks in rows if set(ks)<=keys]
    print(a,b,'queries,complete rows,overlap',len(keys),len(valid),sum(len(set(data[a][k])&set(data[b][k])) for k in keys))
    for s in (a,b):
        d=data[s]
        for linked in (False,True):
            hit=[case[k]+1 for k in keys if rank(case[k],d[k],linked)]
            ranks=[rank(i,fuse([d[k] for k in ks]),linked) for g,i,ks in valid]
            print(s,'linked',linked,'query hits,cases,merged10,merged30',len(hit),sorted(set(hit)),sum(0<r<=10 for r in ranks),sum(r>0 for r in ranks))

for names in [('web','hub'),('web','hub','native')]:
    common=set.intersection(*(set(data[n]) for n in names))
    print('COMMON',names,len(common))
    for name in (*names,'mix'):
        def run(k):
            if name=='mix':return fuse([data[n][k] for n in names])[:10]
            return data[name][k]
        for linked in (False,True):
            hits=[case[k]+1 for k in common if rank(case[k],run(k),linked)]
            print(name,linked,'empty, hits, cases',sum(not run(k) for k in common),len(hits),sorted(set(hits)))
    if len(names)==2:
        for g,qs in q.items():
            for n in ('web','hub','mix'):
                values=[]
                for i,ks in enumerate(qs):
                    if not set(ks)<=common:continue
                    routes=[data[n][k] for k in ks] if n!='mix' else [data[s][k] for k in ks for s in names]
                    values.append(rank(i,fuse(routes),True))
                print(g,n,values)
for s,d in data.items():
    print(s,'first',[(rank(i,d[row[0]],False),rank(i,d[row[0]],True)) for i,row in enumerate(q['A'])])
print('shared by case',[sum(case[k]==i for k in common) for i in range(7)])
