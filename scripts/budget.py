"""Pool three queries into one review queue. Preserve ties and count both gains and losses."""
from collections import Counter
from itertools import product
from quality import DATA, OUT, read, save
from semantic_live import tiers


def pooled(groups, codes, target, k, reserve=None):
    scores=Counter()
    for code in codes:
        pos=1
        for tier in groups[code]:
            for idx in tier:
                scores[idx]+=1/(60+pos+(len(tier)-1)/2)
            pos+=len(tier)
    if reserve:
        base=pooled(reserve,codes,None,k)
        if len(base)>=k:
            return pooled(reserve,codes,target,k)
        for j in base[:3]:
            scores[j]+=1
    if target is None:
        out=[]
        for tier in tiers(scores):
            if len(out)+len(tier)>3:
                break
            out.extend(tier)
        return out
    end=0
    for tier in tiers(scores):
        end+=len(tier)
        if target in tier:
            return end<=k, end-len(tier)<k
    return False,False


def compare(snapshot,extra):
    keys={**read(DATA/'held-key.json'),**read(DATA/'variant-key.json')}
    report=[]
    for case,d in snapshot.items():
        target=sorted(d['claims']).index(keys[case])
        modes={**d['modes'],**extra[case]['modes']}
        for k in (3,5):
            baseline=set()
            for name in ['first']+[x for x in modes if x!='first']+(['protect_'+x for x in modes if x!='first'] if k==5 else []):
                groups=modes[name.removeprefix('protect_')]
                results={''.join(t):pooled(groups,t,target,k,modes['first'] if name.startswith('protect_') else None)
                         for t in product(*[[f+str(i) for i in range(1,5)] for f in 'ABC'])}
                hit={t for t,r in results.items() if r[0]}
                if name=='first':
                    baseline=hit
                report.append([case,k,name,len(hit),sum(r[1] for r in results.values()),
                               len(hit-baseline),len(baseline-hit)])
    return report


if __name__=='__main__':
    docs=read(DATA/'claim-ranks.json')
    extra=read(DATA/'semantic-ranks.json')
    report=compare(docs,extra)
    save('fixed-budget.json',report)
    for row in report:
        print('BUDGET',*row)

