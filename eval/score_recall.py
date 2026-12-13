"""Check frozen plans, deduplication and measured usage before reading exact labels."""
from pathlib import Path
import csv,json
from itertools import zip_longest
root=Path(__file__).parent
def read(name):
    return json.loads((root/name).read_text())
def combine(routes):
    return list(dict.fromkeys(x for row in zip_longest(*routes) for x in row if x))

def score(records,baseline,keys):
    assert len(records)==len(baseline)==len(keys)==20
    for i,r in enumerate(records):
        target=keys[i][1]
        a,v,u,d=(r[k] for k in ('a','v','u','d'))
        assert a==baseline[i]['row'][1][0]
        assert d[a[0]]==baseline[i]['hits'][a[0]] and d[a[0]][0][0]==u[1]
        assert u[0]==i and len(v)==3
        for arm,subset in zip('ABCDEF', [[],[0],[0,1],[0,2],[0,1,2],[0,1,2]]):
            calls=[a]+[v[j] for j in subset]
            feedback=u[2][:2 if arm=='F' else 1 if arm=='E' else 0]
            qs=list(dict.fromkeys(q for q in [c[0] for c in calls]+feedback if q))
            lists=[d[q][0] for q in qs]
            assert all(len(x)==len(set(x))<=10 for x in lists)
            if arm=='F':
                lists.append(u[2][2])
            ranked=combine(lists)
            yield [i+1,arm,ranked.index(target)+1 if target in ranked else 0,len(ranked),len(qs),
                   sum(c[1]['total_tokens'] for c in calls),round(10000*sum(c[2] for c in calls)),sum(d[q][1] for q in qs)]
if __name__=='__main__':
    rows=list(score(read('recall-results.json'),read('five-results.json'),read('five-key.json')))
    with (root/'recall.csv').open() as f:
        assert list(csv.reader(f))[1:]==[[str(x) for x in r] for r in rows]
    for arm in 'ABCDEF':
        a=[r for r in rows if r[1]==arm]
        print(arm,[sum(0<r[2]<=n for r in a) for n in (10,30,50,100)])

    comparison=read('compare3b-results.json')
    keys=read('five-key.json')
    assert len(comparison)==len(keys)
    output=[]
    for arm in 'AB':
        for i,r in enumerate(comparison):
            assert r['n']==i
            calls=[r['a']] if arm=='A' else [r['a'],r['b']]
            qs=list(dict.fromkeys(c[0] for c in calls if c[0]))
            ranked=combine([r['d'][q][0] for q in qs])
            target=keys[i][1]
            output.append([i+1,arm,ranked.index(target)+1 if target in ranked else 0,len(ranked),len(qs),
                sum(c[1]['total_tokens'] for c in calls),round(10000*sum(c[2] for c in calls)),sum(r['d'][q][1] for q in qs)])
    with (root/'compare3b.csv').open() as f:
        assert list(csv.reader(f))[1:]==[[str(x) for x in r] for r in output]

    mapping=read('version-map.json')
    records=read('recall-results.json')
    assert set(mapping)=={p for r in records for p in r['d'][r['a'][0]][0] if p.endswith('A')}
    for p,v in mapping.items():
        if v['grant']:
            assert v['a'][2] and v['b'][2] and v['a'][0] and v['a'][0]==v['b'][0]
            assert v['a'][1]==v['grant'] and p[:-1]==v['grant'][:-1]
    matches=[]
    for i,r in enumerate(records):
        ids=r['d'][r['a'][0]][0]
        if any(x==keys[i][1] or mapping.get(x,{}).get('grant')==keys[i][1] for x in ids):
            matches.append(i+1)
    assert matches==[1,2,9,11,12]
