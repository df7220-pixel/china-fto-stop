"""Reveal targets only after both immutable search artifacts are available."""
import sys,json
from pathlib import Path
from case_search import ROOT,digest
from patent_reader import catalog


def position(ids,target):
    return ids.index(target)+1 if target in ids else None


def grade(files):
    key=json.loads((ROOT/'eval/case-key.json').read_text())
    products=json.loads((ROOT/'eval/products.json').read_text())
    ids={d['publication_id'] for d in catalog()}
    data=[json.loads(Path(f).read_text()) for f in files]
    assert sorted(a['arm'] for a in data)==['plain','routed','search']
    assert len(set(a['corpus'] for a in data))==1
    for a in data:
        assert set(key)==set(a['batch'])==set(products)
        assert a['products']==digest(products) and a['count']==len(ids) and a['claims']==538
        print('LOCK',digest(a),a['count'],a['claims'])
        for k,b in a['batch'].items():
            target=key[k]['target']
            assert target in ids and len(b['runs'])==len(b['costs'])==2
            assert b['baseline']==data[0]['batch'][k]['baseline']
            ranks=[]
            for r in b['runs']:
                order=r['ranking']
                assert len(order)==len(set(order))==len(r['scores']) and set(order)<=ids
                p=position(order,target)
                end=sum(s>=r['scores'][p-1] for s in r['scores']) if p else None
                ranks.append([p,end])
            assert [x[0] for x in b['runs'][0]['read']]==b['runs'][0]['ranking'][:3]
            print('RESULT',json.dumps(dict(arm=a['arm'],id=k,base=position(b['baseline'],target),
                  ranks=ranks,rejected=[r['rejected'] for r in b['runs']],read=target in b['runs'][0]['ranking'][:3],
                  top5=any(end and end<=5 for _,end in ranks),
                  tokens=[sum(c[m] for c in b['costs']) for m in ('prompt_tokens','completion_tokens')],
                  seconds=round(sum(c['seconds'] for c in b['costs']),2),
                  queries=[r['query'] for r in b['runs']]),ensure_ascii=False))


if __name__=='__main__':
    grade(sys.argv[1:])
