"""Crossed rendering of the same binary relation. Each query and its reversal share candidates."""
from itertools import product
from collections import defaultdict
from semantic_live import Encoder
from contrast import TRIPLES
from quality import save

PREFIXES=['','为这个句子生成表示以用于检索相关文章：','查询：','判断下列机械传动关系是否一致：']


def sentences(a,b,kind):
    if kind=='negative':
        return [[a+w+b for w in ('不驱动','无法驱动','未驱动')],
                [a+w+b for w in ('驱动','能够驱动','直接驱动')]]
    return [[x+'驱动'+y,y+'由'+x+'驱动',y+'的动力来自'+x] for x,y in ((a,b),(b,a))]


def run(encoder):
    data=[]
    for kind in ('negative','direction'):
        for names in ('part','symbol'):
            for i,(a,b,_) in enumerate(TRIPLES):
                if names=='symbol':
                    a,b='部件'+str(2*i+1),'部件'+str(2*i+2)
                variants=sentences(a,b,kind)
                for source,dest in product(range(3),repeat=2):
                    if source==dest:
                        continue
                    delta=encoder(variants[0][dest])[0]-encoder(variants[1][dest])[0]
                    for p,prefix in enumerate(PREFIXES):
                        margin=[float(encoder(prefix+v[source])[0]@delta)*sign for v,sign in zip(variants,[1,-1])]
                        data.append([kind,names,i,source,dest,p,*margin])
    return data


def summarize(rows):
    groups=defaultdict(list)
    for kind,names,i,source,dest,p,x,y in rows:
        groups[kind,names,p].append((x,y))
    for key,values in sorted(groups.items()):
        good=sum(x>1e-6 and y>1e-6 for x,y in values)
        wrong=sum(x<-1e-6 and y<-1e-6 for x,y in values)
        print('CROSS',*key,good,wrong,len(values)-good-wrong)


if __name__=='__main__':
    rows=run(Encoder())
    summarize(rows)
    save('crossed.json',rows)
