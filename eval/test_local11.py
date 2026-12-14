"""Replay paired counts with no model dependencies."""
from local09 import here,read
import math
def paired(base,row,n):
    gain=sum(b<=n<a for a,b in zip(base,row))
    loss=sum(a<=n<b for a,b in zip(base,row))
    m=gain+loss
    p=min(1,2*sum(math.comb(m,i) for i in range(min(gain,loss)+1))/2**m)
    return sum(v<=n for v in row),gain,loss,round(p,5)

def audit():
    data=read(here/'proxy11.json')
    ids=data['ids']
    assert len(ids)==len(set(ids))==1024 and set(ids).isdisjoint(read(here/'proxy10.json')['ids'])
    assert all(0<=i<8000 for i in ids)
    r=data['ranks']
    assert len(r)==11
    for name,row in r.items():
        assert len(row)==1024
        budget=int(name.split('_keep')[1]) if '_keep' in name else None
        assert all(1<=v<=(budget or 8000) or (budget and v==8001) for v in row)
        print(name,[paired(r['whole'],row,n) for n in ([budget] if budget else [10,30,100])])
    print('against query only',paired(r['query_max_keep30'],r['both_mean_keep30'],30))
    print('against query mean',paired(r['query_mean'],r['both_mean'],30))
    for j in range(4):
        idx=[i for i,v in enumerate(data['relations']) if v==j]
        print(j,len(idx),[sum(r[k][i]<=30 for i in idx) for k in ('whole','query_max_keep30','both_mean_keep30','blend')])
if __name__=='__main__':
    audit()

def cases():
    data=read(here/'cases11.json')
    ids=sorted(set(read(here/'local09.json')['ids'])|set(read(here/'motor10.json')['added']))
    x=read(here/'isolated04.json')
    grants=x['targets']+read(here/'strong-replay-01.json')['targets']
    apps=x['published']+['CN1347344A','CN1819436A','CN101973647A',None,'CN101842064A','CN1838922A','CN102419843A','CN1923147A']
    labels=[{g,a} for g,a in zip(grants,apps)]
    assert len(ids)==2079
    print('covered',[i+1 for i,k in enumerate(labels) if k.intersection(ids)])
    for name,rows in data.items():
        assert len(rows)==15 and all(len(set(row))==len(row)==100 for row in rows)
        assert all(0<=j<len(ids) for row in rows for j in row)
    for n in (10,30):
        data['keep'+str(n)]=[list(dict.fromkeys(w[:2*n//3]+d))[:n] for w,d in zip(data['whole'],data['both'])]
    for name,rows in data.items():
        ranks=[next((i for i,j in enumerate(row,1) if ids[j] in k),0) for row,k in zip(rows,labels)]
        print(name,ranks,[sum(0<v<=n for v in ranks) for n in (10,30) if n<=len(rows[0])])

def edges():
    r=read(here/'proxy11.json')['ranks']
    for k,row in read(here/'edges11.json').items():
        assert len(row)==1024
        n=10 if k.endswith('10') else 30
        print('edges',k,paired(r['whole'],row,n),'relations vs edges',paired(row,r[k],n))
if __name__=='__main__':
    cases()
    edges()
