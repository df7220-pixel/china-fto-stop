"""Independent challenges for synthetic model predictions only."""
from itertools import combinations, product
from behavior import A, STATES, signature
from active_probe import ALL, COST, OBS, planner
from threshold_probe import NOVEL
from quality import save

# Freeze the validation grid before consulting the held-out thresholds.
WIDE=list(product([True,False],[-1,1],[n/2 for n in range(1,25)]))


def witnesses(pred,states):
    """Smallest set distinguishing pred from all other known models."""
    patterns=[signature(i,states) for i in ALL]
    masks={}
    for j in range(len(states)):
        mask=sum(1<<i for i in ALL if patterns[pred][j]!=patterns[i][j])
        if mask:
            masks.setdefault(mask,j)
    for k in range(1,len(ALL)):
        for group in combinations(masks,k):
            if all(any(m&(1<<i) for m in group) for i in ALL if i!=pred):
                return [states[masks[m]] for m in group]
    raise ValueError('indistinguishable models')


def targeted(pred):
    states=witnesses(pred,STATES)
    limit=A[pred][2]
    if limit is not None:
        states.extend([(True,-1,limit),(True,-1,limit+.5)])
    elif pred==6:
        states.append((True,-1,12))
    else:
        states.extend([(True,-1,1),(True,1,1)])
    return list(dict.fromkeys(states))


def audit(pred,primary_roots,records,required):
    # Each record carries all upstream origin IDs, including shared annotations.
    if not primary_roots or not all(primary_roots) or not required:
        return 'review-metadata'
    seen=set()
    for roots,state,value in records:
        if type(value) is not bool or state not in WIDE:
            return 'review-metadata'
        if signature(pred,[state])[0]!=value:
            return 'review-conflict'
        if roots and all(roots) and set(roots).isdisjoint(primary_roots):
            seen.add(state)
    return 'consistent-on-checks' if set(required)<=seen else 'review-origin-or-gap'


def predict(bits,bank):
    solve=planner(COST,ALL,'optimal')
    while len(bank)>1:
        j=solve(bank)[1]
        bank=tuple(i for i in bank if OBS[i][j]==bits[j])
    return bank[0]


def run():
    cases=[]
    def check(kind,label,pred,truth):
        checks=[witnesses(pred,STATES),targeted(pred),STATES,WIDE]
        row=dict(kind=kind,label=label,pred=pred,minimum=checks[0],target_states=checks[1])
        for name,states in zip(('minimum_check','targeted','original','wide'),checks):
            records=[({'B'},s,truth(s)) for s in states]
            row[name]=audit(pred,{'A'},records,states)
            row[name+'_first_difference']=next((s for _,s,v in records if signature(pred,[s])[0]!=v),None)
        cases.append(row)
    for i in ALL:
        truth=lambda s:signature(i,[s])[0]
        check('control',i,i,truth)
        check('missing',i,predict(OBS[i],tuple(x for x in ALL if x!=i)),truth)
        flipped=tuple(truth((a,-d,t)) for a,d,t in STATES)
        check('reverse',i,predict(flipped,ALL),truth)
    for t in NOVEL:
        truth=lambda s:s[2]<=t
        check('threshold',t,predict(tuple(map(truth,STATES)),ALL),truth)
    for kind in ('control','missing','reverse','threshold'):
        group=[r for r in cases if r['kind']==kind]
        print(kind,[sum(r[k]=='review-conflict' for r in group)
                    for k in ('minimum_check','targeted','original','wide')])
    save('premise.json',cases)
    return cases


if __name__=='__main__':
    run()
