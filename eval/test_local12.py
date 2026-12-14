"""Offline paired audit, zero denotes outside the specified review budget."""
from local09 import here,read
from test_local11 import paired
import sys
sys.path.insert(0,str(here.parent/'variants/recall'))
from structure12 import features,edges

def check(validation=False):
    assert list(edges('主轴驱动转子'))==[('主轴','传动','转子')]
    assert features('主轴驱动转子')['bound']!=features('转子驱动主轴')['bound']
    assert features('主轴驱动转子')['abstract']==features('电机带动齿轮')['abstract']
    assert list(edges('主轴不驱动转子'))==[]
    assert any(len(t)==2 for t in features('电机驱动主轴，主轴连接夹具')['abstract'])
    size=512 if validation else 1024
    x=read(here/('validation12.json' if validation else 'proxy12.json'))
    if validation:
        assert set(x['ids']).isdisjoint(read(here/'proxy12.json')['ids'])
    assert len(set(x['ids']))==len(x['counts'])==len(x['ids'])==size
    for old in ['proxy10','proxy11']:
        assert set(x['ids']).isdisjoint(read(here/(old+'.json'))['ids'])
    print('coverage',[sum(row[j]>0 for row in x['counts']) for j in range(4)])
    for k,rows in x['hits'].items():
        n=int(k)
        assert len(rows)==9
        for row in rows.values():
            assert len(row)==size and all(0<=i<=n for i in row)
        r={name:[i or 8001 for i in row] for name,row in rows.items()}
        for name,row in r.items():
            print(n,name,paired(r['window'],row,n))
        print('names vs generic',paired(r['generic'],r['names'],n))
        print('bound vs unbound',paired(r['unbound'],r['bound'],n))
        for j in (2,3):
            idx=[i for i,c in enumerate(x['counts']) if c[j]]
            print(j,len(idx),{name:sum(row[i]<=n for i in idx) for name,row in r.items()})

def cases():
    data=read(here/'cases12.json')
    ids=sorted(set(read(here/'local09.json')['ids'])|set(read(here/'motor10.json')['added']))
    x=read(here/'isolated04.json')
    grants=x['targets']+read(here/'strong-replay-01.json')['targets']
    apps=x['published']+['CN1347344A','CN1819436A','CN101973647A',None,'CN101842064A','CN1838922A','CN102419843A','CN1923147A']
    assert len(data)==len(grants)==len(apps)==15
    for n in (10,30):
        for name in data[0]['orders']:
            ranks=[]
            for row,g,a in zip(data,grants,apps):
                orders=row['orders']
                assert len(set(orders[name]))==len(orders[name])==30
                selected=list(dict.fromkeys(orders['whole'][:2*n//3]+orders[name]))[:n]
                ranks.append(next((i for i,j in enumerate(selected,1) if ids[j] in {g,a}),0))
            print(n,name,sum(bool(i) for i in ranks),ranks)
if __name__=='__main__':
    check()
    check(True)
    cases()
