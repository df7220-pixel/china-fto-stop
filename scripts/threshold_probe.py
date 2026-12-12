"""Interval inference with deliberately unseen breakaway values. Assumes monotonicity."""
from behavior import STATES,signature
from quality import save

NOVEL=(.5,1.5,2.5,4,5.5,7,8.5,10)
GRID=(1,3,6,9)


def candidate(limit):
    pattern=tuple(load<=limit for _,_,load in STATES)
    return [i for i in range(8) if signature(i,STATES)==pattern]


def trace(limit,steps):
    # Declared hypothesis family: finite threshold in [0,12), unknown exact value.
    lo=max([0]+[x for x in GRID if x<=limit])
    hi=min([12]+[x for x in GRID if x>limit])
    for _ in range(steps):
        middle=(lo+hi)/2
        if middle<=limit:
            lo=middle
        else:
            hi=middle
    return lo,hi


def report():
    output=[]
    for limit in NOVEL+(2,5,8):
        initial=candidate(limit)
        rows=[]
        for steps in range(5):
            lo,hi=trace(limit,steps)
            retained=[x for x in (2,5,8) if lo<=x<hi]
            rows.append(dict(interval=[lo,hi],possible=retained))
        output.append(dict(value=limit,initial=initial,refinement=rows))
    return output


if __name__=='__main__':
    data=report()
    save('threshold.json',data)
    print('unseen with exact library match',sum(bool(r['initial']) for r in data[:8]))
    for steps in range(5):
        print('extra',steps,'compatible with a known threshold',
              [r['value'] for r in data if r['refinement'][steps]['possible']])


def nearby():
    result=[]
    for delta in (.5,.1,.01,.001):
        values=[x+d for x in (2,5,8) for d in (-delta,delta)]
        counts=[]
        for steps in (0,1,2,4,8,12):
            count=0
            for val in values:
                lo,hi=trace(val,steps)
                count+=any(lo<=x<hi for x in (2,5,8))
            counts.append(count)
        result.append([delta,*counts])
    return result


if __name__=='__main__':
    print('neighbors',nearby())
    save('nearby.json',nearby())
