"""Offline, recompute choices from saved decoder scores. Run after all arms finish."""
import json,sys
from pathlib import Path
from blind import ARMS, LETTERS, choose, digest, make, prompts
from transfer_set import panel


def audit(files):
    seen={}
    hashes=dict(zip(ARMS,map(digest,prompts())))
    for path in files:
        report=json.loads(Path(path).read_text())
        seed=report['seed']
        transfer=report['transfer']
        cases=(panel if transfer else make)(seed)
        if digest(cases)!=report['questions']:
            raise ValueError('panel mismatch')
        for name,a in report['arms'].items():
            key=(transfer,name)
            if key in seen or a['prompt_hash']!=hashes[name]:
                raise ValueError('repeat or prompt drift')
            rows=a['rows']
            if len(rows)!=len(cases):
                raise ValueError('selective omission')
            for r in rows:
                if LETTERS[choose(r['logits'])]!=r['choice'] or r['seconds']<0 or r['tokens']<=0:
                    raise ValueError('invalid row')
            correct=[r['choice']==c[3] for c,r in zip(cases,rows)]
            families={}
            for c,hit in zip(cases,correct):
                family=c[0][:-1] if transfer else c[0]
                families.setdefault(family,[]).append(hit)
            if sum(correct)!=a['correct']:
                raise ValueError('score mismatch')
            seen[key]=(seed,[r['tokens'] for r in rows],correct,{k:all(v) for k,v in families.items()},a)
    if len(seen)!=2*len(ARMS) or len({v[0] for v in seen.values()})!=1:
        raise ValueError('need all matched batches from one run')
    for transfer in (False,True):
        ref=seen[transfer,'plain']
        for name in ARMS:
            seed,tokens,hits,fam,a=seen[transfer,name]
            if tokens!=ref[1]:
                raise ValueError('query token drift')
            row=dict(panel='transfer' if transfer else 'development',arm=name,
                     correct=sum(hits),n=len(hits),families=sum(fam.values()),clusters=len(fam),
                     wins=sum(v and not ref[3][k] for k,v in fam.items()),
                     losses=sum(not v and ref[3][k] for k,v in fam.items()),
                     logical_input=sum(tokens)+a['prefix']*len(hits),
                     processed_input=sum(tokens)+a['prefix'],
                     seconds=round(a['prefix_s']+sum(r['seconds'] for r in a['rows']),2))
            print(json.dumps(row))


if __name__=='__main__':
    audit(sys.argv[1:])
