"""Replay public search URLs. Never expose snippets or case keys to the retrieval side."""
import json,sys,time
from pathlib import Path
from itertools import zip_longest
sys.path.insert(0,'scripts')
from patent_reader import digest,iso
from fto_studio import document

def merge(routes):
    return list(dict.fromkeys(x for row in zip_longest(*(ids for q,ids in routes)) for x in row if x))

def check(pid):
    time.sleep(1)
    try:
        d=document(pid)
        day=iso(d['publication_date']).isoformat()
        if day>'2015-12-31':
            return dict(status='late',day=day)
        rows=[r for r in d['rows'] if r['label'].startswith('权项')]
        return dict(status='ok' if rows else 'empty',day=day,n=len(rows),sha=digest(rows))
    except Exception as exc:
        return dict(status='error',error=type(exc).__name__)

def main():
    snapshot=json.loads(Path('eval/web-snapshot.json').read_text())
    lists={k:merge(v) for k,v in snapshot.items()}
    records={p:check(p) for p in dict.fromkeys(p for ids in lists.values() for p in ids)}
    ranked={k:[p for p in ids if records[p]['status']=='ok'] for k,ids in lists.items()}
    Path('verified.json').write_text(json.dumps(dict(records=records,ranked=ranked),indent=2))
    print('LOCK',digest(ranked))
    if not any(r['status']=='ok' for r in records.values()):
        raise RuntimeError('No readable in-window records')
    keys=json.loads(Path('eval/case-key.json').read_text())
    for k,ids in lists.items():
        target=keys[k]['target']
        print('RESULT',k,len(ids),{s:sum(records[p]['status']==s for p in ids) for s in ('late','ok','empty','error')},sum(records[p].get('n',0) for p in ids),ranked[k].index(target)+1 if target in ranked[k] else None,ranked[k])
if __name__=='__main__':
    main()
