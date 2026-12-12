"""Replay frozen dot-product margins. Opposite queries share a candidate pair."""
from collections import defaultdict
from quality import DATA, read, save
from prefix_probe import summarize


def analyze(rows):
    groups=defaultdict(list)
    ids=set()
    for kind,names,i,source,dest,p,x,y in rows:
        key=(kind,names,i,source,dest,p)
        if key in ids or source==dest:
            raise ValueError(key)
        ids.add(key)
        groups[kind,names,p].append((x,y))
    if len(groups)!=16 or any(len(g)!=48 for g in groups.values()):
        raise ValueError('incomplete grid')
    result=[]
    for key,values in sorted(groups.items()):
        pair=sum(min(x,y)>1e-6 for x,y in values)
        single=sum((x>1e-6)+(y>1e-6) for x,y in values)
        contrast=sum(x+y>2e-6 for x,y in values)
        uncertain=sum(abs(x+y)<=2e-6 for x,y in values)
        result.append([*key,single,pair,contrast,uncertain])
    return result


if __name__=='__main__':
    rows=read(DATA/'crossed.json')
    result=analyze(rows)
    summarize(rows)
    for row in result:
        print('CENTER',*row)
    save('centered.json',result)
