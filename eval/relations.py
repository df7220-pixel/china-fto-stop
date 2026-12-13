"""Replay ordered query prefixes without passing targets into ranking."""
import json
from pathlib import Path
from fractions import Fraction
from budget_curve import order

def rank(routes):
    scores={}
    for _,ids in routes:
        for i,p in enumerate(dict.fromkeys(ids),1):
            scores[p]=scores.get(p,0)+Fraction(1,60+i)
    return sorted(order(routes),key=lambda p:-scores[p])

def main():
    from discovery import check,digest
    raw=json.loads(Path('eval/relations-input.json').read_text())
    plans={k:{str(i):[order(r[:i]),rank(r[:i])] for i in range(1,len(r)+1)} for k,r in raw.items()}
    ids=dict.fromkeys(p for arms in plans.values() for pair in arms.values() for hits in pair for p in hits[:6])
    print('LOCK',digest(plans),len(ids),flush=True)
    records={p:check(p) for p in ids}
    Path('relations.json').write_text(json.dumps(dict(plans=plans,records=records),indent=2))
    keys=json.loads(Path('eval/case-key.json').read_text())
    for k,arms in plans.items():
        t=keys[k]['target']
        print('RESULT',k,records.get(t))
        for i,pair in arms.items():
            print('RESULT',k,i,[(hits.index(t)+1 if t in hits else None,sum(records[p]['status']=='ok' for p in hits[:6])) for hits in pair])
    print('RESULT errors',sum(r['status']=='error' for r in records.values()))
    if not any(r['status']=='ok' for r in records.values()):
        raise RuntimeError('no valid documents')

if __name__=='__main__':
    main()
