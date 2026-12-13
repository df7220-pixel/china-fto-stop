import json,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'variants/recall'))
from draft_feedback import paths
from ablate import fuse
def read(name):
    return json.loads((here/name).read_text(encoding='utf-8-sig'))
old=read('strong-replay-01.json')
new=read('draft-feedback.json')
d={**old['d'],**new['results']}
apps=['CN1347344A','CN1819436A','CN101973647A',None,'CN101842064A','CN1838922A','CN102419843A','CN1923147A']
assert len(new['rows'])==len(apps)==len(old['targets'])==8
runs={}
for i,(row,orig) in enumerate(zip(new['rows'],old['q']['D'])):
    assert row['seed']==old['d'][orig[0]][0]
    for arm,qs in paths(orig,row['query'],row['feedback']).items():
        assert len(set(qs))==3 and all(0<len(d[q])<=10 for q in qs)
        runs.setdefault(arm,[]).append(fuse([d[q] for q in qs]))
for arm,lists in runs.items():
    for include_app in (False,True):
        ranks=[next((j for j,p in enumerate(seq,1) if p==old['targets'][i] or
                    (include_app and p==apps[i])),0) for i,seq in enumerate(lists)]
        print(arm,include_app,ranks,[sum(0<x<=n for x in ranks) for n in (10,30)])
