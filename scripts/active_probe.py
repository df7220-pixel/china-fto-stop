"""Decision trees for deterministic synthetic evidence. Not a clearance classifier."""
from functools import lru_cache
from math import log2
from itertools import combinations
from behavior import STATES,signature
from quality import save

ALL=tuple(range(8))
OBS=[signature(i,STATES) for i in ALL]
UNIT=(1,)*16
COST=tuple({1:1,3:2,6:4,9:7}[load]+int(not aligned) for aligned,_,load in STATES)
GOALS={'identity':ALL,'indexed':(1,0,0,0,0,0,0,0),
       'directional':(0,1,1,0,0,0,0,1),'threshold':(0,0,0,1,1,1,0,0)}


def groups(pool,j):
    return tuple(tuple(i for i in pool if OBS[i][j]==x) for x in (0,1))


def entropy(p):
    return -(p*log2(p)+(1-p)*log2(1-p))


def planner(cost,goal,method):
    @lru_cache(None)
    def solve(pool):
        if len({goal[i] for i in pool})<2:
            return 0,None
        choices=[]
        for j in range(16):
            a,b=groups(pool,j)
            if not a or not b:
                continue
            gain=entropy(len(a)/len(pool))
            if method=='optimal':
                val=cost[j]+(len(a)*solve(a)[0]+len(b)*solve(b)[0])/len(pool)
            elif method=='information':
                val=-gain
            elif method=='ratio':
                val=-gain/cost[j]
            elif method=='cheap':
                val=cost[j]
            else:
                raise ValueError(method)
            choices.append((round(val,10),cost[j],j))
        j=min(choices)[2]
        return cost[j]+sum(len(s)*solve(s)[0] for s in groups(pool,j))/len(pool),j
    return solve


def play(plan,answers,limit=None):
    path=[]
    pool=ALL
    while True:
        _,j=plan(pool)
        if j is None or len(path)==limit:
            return pool,path
        path.append(j)
        pool=groups(pool,j)[answers[j]]


def fixed(cost,goal):
    diffs=[sum(1<<j for j in range(16) if OBS[a][j]!=OBS[b][j])
           for a,b in combinations(ALL,2) if goal[a]!=goal[b]]
    best=(float('inf'),())
    for size in range(1,17):
        if sum(sorted(cost)[:size])>best[0]:
            break
        for s in combinations(range(16),size):
            c=sum(cost[j] for j in s)
            if c>=best[0]:
                continue
            m=sum(1<<j for j in s)
            if all(m&d for d in diffs):
                best=c,s
    return best


def run():
    results={}
    for name,goal in GOALS.items():
        results[name]={'fixed':fixed(COST,goal)}
        for mode in ('information','cheap','ratio','optimal'):
            plan=planner(COST,goal,mode)
            paths=[]
            for i in ALL:
                pool,path=play(plan,OBS[i])
                assert {goal[k] for k in pool}=={goal[i]}
                paths.append(path)
            costs=[sum(COST[j] for j in p) for p in paths]
            summary=[sum(map(len,paths))/8,sum(costs)/8,max(costs),paths[0][0]]
            results[name][mode]=dict(values=summary,paths=paths)
            print(name,mode,summary)
        print('fixed',results[name]['fixed'])
    # Enumerate all nonconstant binary partitions, once modulo complement.
    partitions=[]
    for mask in range(1,128):
        goal=tuple((mask>>i)&1 for i in ALL)
        identify=planner(COST,ALL,'optimal')
        full=sum(sum(COST[j] for j in play(identify,x)[1]) for x in OBS)/8
        def stop_early(pool):
            if len({goal[i] for i in pool})==1:
                return 0,None
            return identify(pool)
        early=sum(sum(COST[j] for j in play(stop_early,x)[1]) for x in OBS)/8
        optimal=round(planner(COST,goal,'optimal')(ALL)[0], 10)
        ratio=round(planner(COST,goal,'ratio')(ALL)[0], 10)
        partitions.append([mask,full,early,optimal,ratio])
    print('partition means', [sum(r[i] for r in partitions)/127 for i in range(1,5)])
    print('strict improvement',sum(r[2]>r[3] for r in partitions),sum(r[4]>r[3] for r in partitions))
    save('active.json',dict(results=results,partitions=partitions))
    return partitions


if __name__=='__main__':
    run()
