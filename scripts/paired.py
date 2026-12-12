from itertools import product
from quality import DATA, OUT, read, save


def paths(groups,target,k):
    def certain(code):
        pos=0
        for tier in groups[code]:
            pos+=len(tier)
            if target in tier:
                return pos<=k
        return False
    return {''.join(t) for t in product(*[[f+str(i) for i in range(1,5)] for f in 'ABC']) if any(certain(c) for c in t)}


def compare(original,extra):
    keys={**read(DATA/'held-key.json'),**read(DATA/'variant-key.json')}
    report=[]
    for case,d in original.items():
        target=sorted(d['claims']).index(keys[case])
        modes={**d['modes'],**extra[case]['modes']}
        for k in (3,5):
            baseline=paths(modes['first'],target,k)
            for name,groups in modes.items():
                hit=paths(groups,target,k)
                report.append([case,k,name,len(hit),len(hit-baseline),len(baseline-hit)])
    return report


if __name__=='__main__':
    report=compare(read(DATA/'claim-ranks.json'),read(OUT/'live.json'))
    save('paired.json',report)
    for row in report:
        print('PAIR',*row)
