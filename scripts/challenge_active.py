"""Adversarial probes for the assumptions behind the decision tree."""
from itertools import combinations
from collections import Counter
from one_error import decode,choose,FULL,QUESTIONS
from active_probe import ALL,OBS,COST,planner,play
from behavior import STATES
from threshold_probe import NOVEL
from quality import save


def validate_reads(answers,path,pred,flips):
    bits=list(answers)
    for f in flips:
        bits[path[f]]=not bits[path[f]]
    return [i for i in ALL if sum(bits[j]!=OBS[i][j] for j in path)<=1],sum(a!=b for a,b in zip(bits,OBS[pred]))


def run():
    depth=next(k for k in range(10) if choose(FULL,0,QUESTIONS,k) is not None)
    paths=[]
    for i,true in enumerate(OBS):
        for flips in combinations(range(depth),2):
            pred,path=decode(true,depth,flips)
            if flips[-1]>=len(path):
                continue
            candidates,errors=validate_reads(true,path,pred,flips)
            assert candidates==[pred]
            paths.append([i,flips,pred,len(path),errors])
    print('two errors',len(paths),sum(i!=p for i,f,p,n,e in paths),sum(e>1 for i,f,p,n,e in paths))
    novel=[]
    for t in NOVEL:
        answers=[load<=t for _,_,load in STATES]
        pred,path=decode(answers,depth)
        candidates,errors=validate_reads(answers,path,pred,())
        novel.append([t,pred,len(path),errors])
    print('unseen',novel)
    table=[]
    for j in range(8):
        truth=OBS[j]
        others=tuple(i for i in ALL if i!=j)
        p=planner(COST,ALL,'optimal')
        seq=[]
        pool=others
        while len(pool)>1:
            _,q=p(pool)
            seq.append(q)
            pool=tuple(i for i in pool if OBS[i][q]==truth[q])
        wrong=pool[0]
        diff=[s for s in range(16) if OBS[wrong][s]!=truth[s]]
        table.append([j,wrong,seq,diff])
    print('leave out',[(r[0],r[1],len(r[2]),len(r[3])) for r in table])
    save('challenge-active.json',dict(double=paths,unknown=novel,holdout=table))
    return paths,novel,table


if __name__=='__main__':
    run()
