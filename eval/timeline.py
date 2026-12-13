"""Separate locked query sensitivity from end-to-end historical retrieval."""
from case_search import ROOT,Reader,fetch,digest,as_of
from patent_reader import iso
from pathlib import Path
import json,sys

DATES=['2014-12-31','2015-12-31','2017-12-31','2019-12-31',None]


def snapshot(cache):
    docs=fetch(cache,True)
    timeline={}
    for day in DATES:
        pool=as_of(docs,day)
        timeline[day or 'all']=dict(count=len(pool),claims=sum(len(d['claims']) for d in pool),
                                     corpus=digest(pool))
    print('MANIFEST',timeline)
    frozen={'dates':{d['publication_id']:d['publication_date'] for d in docs},'timeline':timeline}
    Path('time-index.json').write_text(json.dumps(frozen,indent=2))


def sensitivity(cache):
    # Only reuse first queries, which never saw future candidate snippets.
    docs=fetch(cache,True)
    queries=json.loads((ROOT/'eval/products.json').read_text())
    out={}
    for day in DATES:
        pool=as_of(docs,day)
        reader=Reader(pool)
        ranks={}
        for k,q in queries.items():
            ranks[k]={}
            for arm in ('raw','plain','routed','search'):
                if arm=='raw':
                    text=q
                else:
                    one=json.loads(Path('search-'+arm+'.json').read_text())['batch'][k]['runs'][0]
                    if one['rejected']:
                        continue
                    text=one['query']
                hits=reader.search(text,50)
                ranks[k][arm]=[reader.handles[h['handle']]['publication_id'] for h in hits]
        out[day or 'all']=ranks
    Path('time-ranks.json').write_text(json.dumps(out))


def reveal():
    from score_search import position
    key=json.loads((ROOT/'eval/case-key.json').read_text())
    frozen=json.loads(Path('time-index.json').read_text())
    out=json.loads(Path('time-ranks.json').read_text())
    for k,c in key.items():
        pid=c['target']
        for date,queries in out.items():
            active=date=='all' or iso(frozen['dates'][pid])<=iso(date)
            for ids in queries[k].values():
                assert date=='all' or all(iso(frozen['dates'][i])<=iso(date) for i in ids)
            print('HIST',k,frozen['dates'][pid],date,frozen['timeline'][date]['count'],
                  {a:position(ids,pid) for a,ids in queries[k].items()} if active else 'not-yet-public')


if __name__=='__main__':
    if sys.argv[1]=='freeze':
        snapshot(sys.argv[2])
    elif sys.argv[1]=='rank':
        sensitivity(sys.argv[2])
    else:
        reveal()
