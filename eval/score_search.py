"""Reveal targets only after both immutable search artifacts are available."""
import sys,json
from pathlib import Path
from case_search import ROOT,digest
from patent_reader import catalog


def position(ids,target):
    return ids.index(target)+1 if target in ids else None


def grade(files,day=None):
    key=json.loads((ROOT/'eval/case-key.json').read_text())
    products=json.loads((ROOT/'eval/products.json').read_text())
    ids={d['publication_id'] for d in catalog()}
    data=[json.loads(Path(f).read_text()) for f in files]
    assert sorted(a['arm'] for a in data)==['plain','routed','search']
    assert len(set(a['corpus'] for a in data))==1
    counts=(len(ids),538)
    if day:
        from patent_reader import iso
        frozen=json.loads(Path('time-index.json').read_text())
        assert set(frozen['dates'])==ids
        ids={k for k,d in frozen['dates'].items() if iso(d)<=iso(day)}
        snap=frozen['timeline'][day]
        assert snap['count']==len(ids) and data[0]['corpus']==snap['corpus']
        counts=(len(ids),snap['claims'])
    assert len({a['width'] for a in data})==1
    for a in data:
        width=a['width']
        assert width in (3,5)
        assert a.get('cutoff')==day
        assert set(key)==set(a['batch'])==set(products)
        assert a['products']==digest(products) and (a['count'],a['claims'])==counts
        print('LOCK',digest(a),a['count'],a['claims'])
        for k,b in a['batch'].items():
            target=key[k]['target']
            assert set(b['baseline'])<=ids and len(b['runs'])==len(b['costs'])==2
            if target not in ids:
                print('UNAVAILABLE',k,target)
                continue
            assert b['baseline']==data[0]['batch'][k]['baseline']
            ranks=[]
            for r in b['runs']:
                order=r['ranking']
                assert len(order)==len(set(order))==len(r['scores']) and set(order)<=ids
                p=position(order,target)
                end=sum(s>=r['scores'][p-1] for s in r['scores']) if p else None
                ranks.append([p,end])
            assert [x[0] for x in b['runs'][0]['read']]==b['runs'][0]['ranking'][:width]
            print('RESULT',json.dumps(dict(arm=a['arm'],id=k,base=position(b['baseline'],target),
                  ranks=ranks,rejected=[r['rejected'] for r in b['runs']],read=target in [x[0] for x in b['runs'][0]['read']],
                  top5=any(end and end<=5 for _,end in ranks),
                  tokens=[sum(c[m] for c in b['costs']) for m in ('prompt_tokens','completion_tokens')],
                  seconds=round(sum(c['seconds'] for c in b['costs']),2),
                  queries=[r['query'] for r in b['runs']]),ensure_ascii=False))


if __name__=='__main__':
    if sys.argv[1]=='--as-of':
        grade(sys.argv[3:],sys.argv[2])
    else:
        grade(sys.argv[1:])
