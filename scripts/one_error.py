"""Adaptive minimax policy for at most one false binary observation. No repeated state."""
from functools import lru_cache
from active_probe import ALL, OBS
from quality import save

FULL=(1<<8)-1
QUESTIONS=(1<<16)-1
YES=[sum(1<<i for i in ALL if OBS[i][j]) for j in range(16)]


def step(clean,used,j,answer):
    agree=YES[j] if answer else FULL^YES[j]
    return clean&agree,(used&agree)|(clean&~agree)


def volume(clean,used,left):
    return clean.bit_count()*(left+1)+used.bit_count()


@lru_cache(None)
def choose(clean,used,remaining,depth):
    if (clean|used).bit_count()<=1:
        return -1
    if depth==0 or volume(clean,used,depth)>2**depth:
        return None
    candidates=[]
    for j in range(16):
        if not remaining&(1<<j):
            continue
        pair=[step(clean,used,j,a) for a in [False,True]]
        loads=[volume(*s,depth-1) for s in pair]
        if max(loads)>2**(depth-1):
            continue
        candidates.append((max(loads),j,pair))
    for _,j,pair in sorted(candidates):
        if all(choose(*s,remaining^(1<<j),depth-1) is not None for s in pair):
            return j
    return None


def decode(answers,depth,flip=()):
    c,u,r=FULL,0,QUESTIONS
    path=[]
    while True:
        j=choose(c,u,r,depth-len(path))
        if j is None:
            raise ValueError('no policy')
        if j==-1:
            return (c|u).bit_length()-1,path
        c,u=step(c,u,j,answers[j]^(len(path) in flip))
        path.append(j)
        r^=1<<j


def run():
    d=next(k for k in range(10) if choose(FULL,0,QUESTIONS,k) is not None)
    print('minimax',d,choose.cache_info())
    results=[]
    for i,answers in enumerate(OBS):
        pred,path=decode(answers,d)
        assert i==pred
        results.append([i,None,path])
        for f in range(len(path)):
            pred,actual=decode(answers,d,(f,))
            assert pred==i
            results.append([i,f,actual])
    print('reachable paths',len(results),'clean paths',[(i,len(p)) for i,f,p in results if f is None])
    save('one-error.json',dict(worst=d,runs=results))
    return d,results

if __name__=='__main__':
    run()
