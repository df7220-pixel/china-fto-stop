"""Offline cross-check for archived date and reading-window comparisons."""
import json
from case_search import ROOT
from patent_reader import iso


def check(data):
    a,b=data['3'],data['5']
    assert a['manifest']==b['manifest'] and a['hist']==b['hist']
    assert len(a['hist'])==15
    for h in a['hist']:
        assert a['manifest'][h['cutoff']]['count']==h['count']
        available=h['cutoff']=='all' or iso(h['date'])<=iso(h['cutoff'])
        assert available==(h['ranks'] is not None)
    for width,batch in data.items():
        assert len(set(batch['locks']))==3
        rows=batch['rows']
        assert len(rows)==9 and len({(r['id'],r['arm']) for r in rows})==9
        for r in rows:
            assert r['top5']==any(end is not None and end<=5 for _,end in r['ranks'])
            first=r['ranks'][0][0]
            assert r['read']==(first is not None and first<=int(width))
            item=next(h for h in batch['hist'] if h['id']==r['id'] and h['cutoff']=='2015-12-31')
            assert item['ranks']['raw']==r['base']
            assert item['ranks'].get(r['arm'])==first
            old=next(x for x in a['rows'] if (x['arm'],x['id'])==(r['arm'],r['id']))
            assert old['queries'][0]==r['queries'][0] and old['ranks'][0]==r['ranks'][0]
        for arm in ('plain','routed','search'):
            group=[r for r in rows if r['arm']==arm]
            assert len(group)==3
            print(width,arm,sum(r['top5'] for r in group),sum(r['read'] for r in group),
                  sum(sum(r['tokens']) for r in group),round(sum(r['seconds'] for r in group),2),
                  [r['ranks'][1][0] for r in group])


if __name__=='__main__':
    check(json.loads((ROOT/'eval/dated-results.json').read_text()))
