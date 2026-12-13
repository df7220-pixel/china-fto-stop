"""Development replay only. Never pass the label table into retrieval."""
import sys,json
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'variants/recall'))
from ablate import expand,fuse
def read(name):
    return json.loads((here/name).read_text(encoding='utf-8-sig'))
q=read('strong-queries.json')['D']
d=read('ablate-snapshot.json')
assert set(d)=={k for row in q for k in expand(row)}
assert all(0<len(v)<=10 and len(v)==len(set(v)) for v in d.values())
targets=read('strong-replay-01.json')['targets']
apps=['CN1347344A','CN1819436A','CN101973647A',None,'CN101842064A','CN1838922A','CN102419843A','CN1923147A']
for mode in ('seed','drop_first','all'):
    for method in ('rr','rrf'):
        ranks=[]
        for i,row in enumerate(q):
            keys={'seed':row,'drop_first':[' '.join(k.split()[1:]) for k in row],'all':expand(row)}[mode]
            order=fuse([d[k] for k in keys],method)
            ranks.append([next((j for j,p in enumerate(order,1) if p in ids),0)
                          for ids in ((targets[i],),(targets[i],apps[i]))])
        print(mode,method,ranks,[[sum(0<r[c]<=n for r in ranks) for n in (10,30,50,100,999)] for c in (0,1)])

old=read('strong-replay-01.json')
for arm,rows in old['q'].items():
    for method in ('rr','rrf'):
        print(arm,method,[next((j for j,p in enumerate(fuse([old['d'][k] for k in row],method),1)
                              if p in (targets[i],apps[i])),0) for i,row in enumerate(rows)])
