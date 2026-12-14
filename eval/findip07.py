from pathlib import Path
import json
p=Path(__file__)
x=json.loads(p.with_name('isolated04.json').read_text(encoding='utf8'))
d={k:['CN'+v for v in row] for k,*row in (s.split() for s in p.with_suffix('.txt').read_text().splitlines())}
assert set(d)=={g+str(i) for g in 'ABCD' for i in range(1,8)}
flat=[v for k in sorted(d) for v in d[k]]
assert len(set(flat))==224 and all(len(v)==10 for v in d.values())
assert sum(i*int(v[2:-1])*ord(v[-1]) for i,v in enumerate(flat,1))%1000000007==328016250
for g in 'ABCD':
    for linked in (False,True):
        ranks=[]
        for i,target in enumerate(x['targets']):
            labels=[target,x['published'][i]] if linked else [target]
            ranks.append(next((j for j,v in enumerate(d[g+str(i+1)],1) if v in labels),0))
        print(g,linked,ranks)
print('AB overlap',sum(len(set(d['A'+str(i)])&set(d['B'+str(i)])) for i in range(1,8)))
