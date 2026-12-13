"""Post-hoc application-level audit only. Never import this into query generation."""
import json,sys
from itertools import zip_longest
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'variants/china-fto-lite/scripts'))
from protect import protected
data=json.loads((root/'eval/strong-replay-01.json').read_text(encoding='utf-8-sig'))
apps=['CN1347344A','CN1819436A','CN101973647A',None,'CN101842064A','CN1838922A','CN102419843A','CN1923147A']
def rank(seq,ids):
    return next((n for n,p in enumerate(seq,1) if p in ids),0)
for arm,rows in data['q'].items():
    ranks=[]
    for i,keys in enumerate(rows):
        routes=[data['d'][k] for k in keys]
        rr=list(dict.fromkeys(p for row in zip_longest(*routes) for p in row if p))
        merged=protected(routes) if arm=='C' else rr
        grant=data['targets'][i]
        assert [rank(seq,{grant}) for seq in (merged,rr)]==data['scores'][arm][i][:2]
        ids={grant,apps[i]}-{None}
        ranks.append(rank(merged,ids))
        if ranks[-1]:
            print(arm,i+1,[rank(r,ids) for r in routes],ranks[-1])
    print(arm,'@1,6,10,30', [sum(0<n<=k for n in ranks) for k in (1,6,10,30)])
