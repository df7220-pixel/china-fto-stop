"""Descriptive leave-one-case-out stress test; not independent validation."""
from itertools import product
from quality import DATA, read, save
from supplement import queue


def run():
    extra=read(DATA/'semantic-ranks.json')
    targets={**read(DATA/'held-key.json'),**read(DATA/'variant-key.json')}
    docs=read(DATA/'claim-ranks.json')
    names=['first','title','claims','combined','fusion','roots','keep','rel','vecfirst','vec','vecrel','hybrid']
    output=[]
    for k in [3,5,7]:
        ranks={}
        for case,d in docs.items():
            modes={**d['modes'],**extra[case]['modes']}
            target=sorted(d['claims']).index(targets[case])
            ranks[case]={}
            for mode in names:
                hits=set()
                for seq in product(*[[c+str(i) for i in range(1,5)] for c in 'ABC']):
                    pos=0
                    for tier in queue(modes[mode],seq):
                        pos+=len(tier)
                        if pos>k:
                            break
                        if target in tier:
                            hits.add(seq)
                            break
                ranks[case][mode]=hits
        for case,values in ranks.items():
            train={m:sum(len(ranks[j][m]) for j in ranks if j!=case) for m in names}
            for m in names:
                if train[m]==max(train.values()):
                    baseline=values['first']
                    hit=values[m]
                    row=[k,case,m,train[m],len(baseline),len(hit),len(hit-baseline),len(baseline-hit),max(map(len,values.values()))]
                    print(*row)
                    output.append(row)
    save('transfer.json',output)
    return output


if __name__=='__main__':
    run()
