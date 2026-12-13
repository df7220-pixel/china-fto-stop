"""Three balanced rotations. Each arm can inspect at most twelve unique documents."""
import json
from pathlib import Path
from discovery import merge,check,digest

def main():
    raw=json.loads(Path('eval/periods-input.json').read_text())
    plans={k:{a:merge(routes)[:12] for a,routes in arms.items()} for k,arms in raw.items()}
    ids=dict.fromkeys(p for arms in plans.values() for hits in arms.values() for p in hits)
    print('LOCK',digest(plans),len(ids),flush=True)
    records={p:check(p) for p in ids}
    Path('periods.json').write_text(json.dumps(dict(plans=plans,records=records),indent=2))
    keys=json.loads(Path('eval/case-key.json').read_text())
    for k,arms in plans.items():
        for a,hits in arms.items():
            valid=[p for p in hits if records[p]['status']=='ok']
            route=[next(i for i,(_,xs) in enumerate(raw[k][a]) if p in xs) for p in valid]
            target=keys[k]['target']
            print('RESULT',k,a,len(hits),len(valid),sum(records[p]['status']=='late' for p in hits),
                  [route.count(i) for i in range(3)],target in hits,target in valid,valid)
    if not any(d['status']=='ok' for d in records.values()):
        raise RuntimeError('no usable records')

if __name__=='__main__':
    main()
