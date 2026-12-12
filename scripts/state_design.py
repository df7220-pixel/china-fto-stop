"""Exact finite design and one-bit error probes for the synthetic behavior library."""
from itertools import combinations
from collections import Counter
from behavior import STATES, signature
from quality import save


def masks():
    return [sum(1<<j for j,v in enumerate(signature(i,STATES)) if v) for i in range(8)]


def designs(codes):
    diffs=[x^y for x,y in combinations(codes,2)]
    rows=[]
    for n in range(1,len(STATES)+1):
        best=-1
        counts=Counter()
        for idx in combinations(range(len(STATES)),n):
            mask=sum(1<<j for j in idx)
            dist=min((mask&d).bit_count() for d in diffs)
            counts[dist]+=1
            if dist>best:
                best=dist
                example=idx
        rows.append(dict(size=n,distance=best,example=example,counts=dict(counts)))
    return rows


def stress(indices):
    codes=[signature(i,[STATES[j] for j in indices]) for i in range(8)]
    results=Counter()
    for i,code in enumerate(codes):
        for j in range(len(indices)):
            altered=tuple((not b if j==k else b) for k,b in enumerate(code))
            dist=[sum(x!=y for x,y in zip(altered,v)) for v in codes]
            winners=[k for k,x in enumerate(dist) if x==min(dist)]
            results['exact_wrong' if min(dist)==0 else 'exact_reject']+=1
            results['tie' if len(winners)>1 else 'correct' if i in winners else 'wrong']+=1
    return dict(results)


def unknown(indices):
    # Unseen thresholds are tested on a finer reference grid in addition to sampled loads.
    candidates={signature(i,[STATES[j] for j in indices]):i for i in range(8)}
    return {str(t):candidates.get(tuple(STATES[j][2]<=t for j in indices)) for t in (0.5,1.5,2.5,4,5.5,7,8.5,10)}


def main():
    rows=designs(masks())
    cases=[]
    for d in (1,2,3,4):
        row=next(x for x in rows if x['distance']>=d)
        idx=row['example']
        results=dict(size=len(idx),distance=d,indices=idx,noise=stress(idx),out_of_set=unknown(idx))
        print(results)
        cases.append(results)
    print([(r['size'],r['distance'],r['counts'].get(r['distance'])) for r in rows])
    save('state-design.json',dict(rows=rows,cases=cases))


if __name__=='__main__':
    main()
