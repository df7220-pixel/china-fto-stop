"""Guarantee one-error correction AND detection of any second error."""
from functools import lru_cache
from itertools import combinations
from one_error import FULL,QUESTIONS,YES,step,volume
from active_probe import OBS,ALL
from quality import save

DIFF={(i,j):sum(1<<k for k in range(16) if OBS[i][k]!=OBS[j][k])
      for i,j in combinations(ALL,2)}


@lru_cache(None)
def policy(c,u,v,r,d):
    if not c|u:
        return -2  # abstain: every compatible model needs two or more errors
    if (c|u|v).bit_count()==1:
        return -1
    if d==0 or volume(c,u,d)>2**d:
        return None
    errors={i:e for e,mask in enumerate((c,u,v)) for i in ALL if mask&(1<<i)}
    for i,j in combinations(sorted(errors),2):
        e,f=errors[i],errors[j]
        if min(e,f)<2 and min(d,(DIFF[i,j]&r).bit_count())<4-e-f:
            return None
    options=[]
    for j in range(16):
        if not r&(1<<j):
            continue
        pair=[advance(c,u,v,j,a) for a in (False,True)]
        options.append((max(volume(x,y,d-1) for x,y,z in pair),j,pair))
    for _,j,pair in sorted(options):
        if all(policy(*s,r^(1<<j),d-1) is not None for s in pair):
            return j
    return None


def advance(c,u,v,j,a):
    same=YES[j] if a else FULL^YES[j]
    return *step(c,u,j,a),(v&same)|(u&~same)


def decode_safe(answers,d,flips=()):
    c,u,v,r=FULL,0,0,QUESTIONS
    path=[]
    while True:
        j=policy(c,u,v,r,d-len(path))
        if j is None:
            raise ValueError('no guarded policy')
        if j<0:
            return (None if j==-2 else (c|u).bit_length()-1),path
        c,u,v=advance(c,u,v,j,answers[j]^(len(path) in flips))
        r^=1<<j
        path.append(j)


def run():
    d=next(k for k in range(7,17) if policy(FULL,0,0,QUESTIONS,k) is not None)
    print('guarded',d,policy.cache_info())
    summary=[]
    for n in range(3):
        results=[]
        for i,truth in enumerate(OBS):
            for flips in combinations(range(d),n):
                pred,path=decode_safe(truth,d,flips)
                if flips and flips[-1]>=len(path):
                    continue
                assert pred==(None if n==2 else i)
                results.append([i,flips,pred,path])
        summary.append(results)
        print(n,len(results),max(len(x[3]) for x in results))
    save('guarded.json',dict(depth=d,results=summary))
    return d,summary


if __name__=='__main__':
    run()
