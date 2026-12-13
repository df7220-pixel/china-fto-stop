"""Separate corpus coverage from conditional retrieval. Never insert missing targets."""
import json
from pathlib import Path
from pool_trial import as_of,CUTOFF


def audit(pool,keys,cases):
    ids={x['publication_id'] for x in as_of(pool,CUTOFF)}
    report={}
    if set(keys)!=set(cases):
        raise ValueError('incomplete case set')
    for k,d in keys.items():
        target=d['target']
        routes=cases[k]
        if set(routes)!={'title','expanded'}:
            raise ValueError('missing route')
        for hits in routes.values():
            if len(hits)>5 or len(set(hits))!=len(hits) or not set(hits)<=ids:
                raise ValueError('invalid candidate list')
        report[k]=dict(covered=target in ids,
            overlap=len(set(routes['title']) & set(routes['expanded'])),
            hit5={name:target in hits if target in ids else None for name,hits in routes.items()})
    return report


if __name__=='__main__':
    def read(path):
        return json.loads(Path(path).read_text())
    report=audit(read('pool.json'),read('eval/case-key.json'),read('candidates.json')['cases'])
    print('RESULT coverage',json.dumps(report))
    Path('coverage.json').write_text(json.dumps(report,indent=2))
