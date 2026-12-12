"""Compare two additional review slots with a fixed first-five baseline."""
from itertools import product
from quality import DATA, read, save
from semantic_live import tiers


def queue(groups,codes):
    scores={}
    for code in codes:
        pos=1
        for group in groups[code]:
            for idx in group:
                scores[idx]=scores.get(idx,0)+1/(60+pos+(len(group)-1)/2)
            pos+=len(group)
    return tiers(scores)


def prefix(groups, n, excluded=()):
    found=[]
    for tier in groups:
        group=[idx for idx in tier if idx not in excluded]
        if len(found)+len(group)>n:
            return None
        found.extend(group)
        if len(found)==n:
            return found
    return None


def measure():
    keys={**read(DATA/'held-key.json'),**read(DATA/'variant-key.json')}
    extra=read(DATA/'semantic-ranks.json')
    report=[]
    for case,d in read(DATA/'claim-ranks.json').items():
        target=sorted(d['claims']).index(keys[case])
        modes={**d['modes'],**extra[case]['modes']}
        names=['first','claims','rel','vec','vecrel','hybrid','split']
        for name in names:
            count=initial=deeper=alt=unique=lost=0
            for codes in product(*[[f+str(i) for i in range(1,5)] for f in 'ABC']):
                q=queue(modes['first'],codes)
                first=prefix(q,5)
                if first is None:
                    continue
                a=prefix(q,2,first)
                if name=='split':
                    one=prefix(queue(modes['rel'],codes),1,first)
                    two=prefix(queue(modes['vecrel'],codes),1,first+(one or []))
                    b=one+two if one and two else None
                else:
                    b=prefix(queue(modes[name],codes),2,first)
                if a is None or b is None:
                    continue
                count+=1
                if target in first:
                    initial+=1
                    continue
                deeper+=target in a
                alt+=target in b
                unique+=target in b and target not in a
                lost+=target in a and target not in b
            report.append([case,name,count,initial,deeper,alt,unique,lost])
    return report


if __name__=='__main__':
    data=measure()
    save('supplement.json',data)
    for row in data:
        print(*row)
