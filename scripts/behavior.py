"""Synthetic behavior equivalence. Fixed-axis ideal mechanisms, not claim coverage."""
import sys
from itertools import product,combinations
from collections import Counter
from quality import save
from free_patent_search import rank

# Each tuple is (mechanism, independent behavior description, limiting load).
# Positive = clockwise. Accessible positions are aligned or between detents.
A=[
 ('双向分度销','销入孔位才约束两个方向，孔外均可旋转',None),
 ('单向棘爪','啮合时禁止逆转，顺转放行，齿间自由',None),
 ('反装棘爪','啮合时禁止顺转，逆转放行，齿间自由',None),
 ('摩擦片','任意角度均能保持，施加力矩超过{}牛米则打滑',2),
 ('摩擦片','任意角度均能保持，施加力矩超过{}牛米则打滑',5),
 ('摩擦片','任意角度均能保持，施加力矩超过{}牛米则打滑',8),
 ('双向止动机构','所有角度都阻止正转与反转',None),
 ('单向离合器','任何位置均只许顺转，不许逆转',None)]
B=[
 ('嵌齿定位盘','仅在对准凹槽时双向止动，未对准时两个转向均放行'),
 ('弹性挡舌','对位时顺时针可动、逆时针受阻，错位时不限向'),
 ('反向挡舌','对位时逆时针可动、顺时针受阻，错位时不限向'),
 ('磁粉制动器','不分位置与方向，静态制动极限为{}牛米，超限可动'),
 ('磁粉制动器','不分位置与方向，静态制动极限为{}牛米，超限可动'),
 ('磁粉制动器','不分位置与方向，静态制动极限为{}牛米，超限可动'),
 ('刚性夹套','整个行程内两种转向都被锁住'),
 ('滚柱逆止器','全程逆时针受阻，顺时针放行')]
PARTS=[('支臂','底座','翻板','框架'),('转盘','支架','摇杆','机身'),
       ('夹爪','固定座','摆臂','机架'),('轴套','壳体','旋钮','面板')]
STATES=list(product([True,False],[-1,1],[1,3,6,9]))


def blocked(i,state):
    aligned,direction,load=state
    if i==0:
        return aligned
    if i in (1,2):
        return aligned and direction==(-1 if i==1 else 1)
    if i in (3,4,5):
        return load<=A[i][-1]
    return i==6 or direction==-1


def signature(i,states):
    return tuple(blocked(i,x) for x in states)


def distinguish(states):
    counts=Counter(signature(i,states) for i in range(8))
    return len(counts),sum(v==1 for v in counts.values())


def experiments():
    for part,(a,b,c,d) in enumerate(PARTS):
        for i,(m,t,limit) in enumerate(A):
            q=f'{a}与{b}采用{m}，'+t.format(limit)
            for regime in ('neutral','shared','decoy','masked'):
                texts=[]
                for j,(model,s) in enumerate(B):
                    x,y=(a,b) if regime=='shared' or (regime=='decoy' and j!=i) else (c,d)
                    desc=s.format(A[j][-1])
                    texts.append(desc if regime=='masked' else f'{x}与{y}采用{model}，'+desc)
                yield part,i,regime,t.format(limit) if regime=='masked' else q,texts


def position(scores,i):
    return [1+sum(x>scores[i]+1e-6 for x in scores),sum(x>=scores[i]-1e-6 for x in scores)]


def run(enc=None):
    rows=[]
    for part,i,regime,q,texts in experiments():
        _,scores,_=rank([dict(publication_id=str(k),title=t) for k,t in enumerate(texts)],q)
        r=dict(part=part,target=i,regime=regime,bm=position(list(scores.values()),i))
        if enc:
            for key,prefix in [('dense','为这个句子生成表示以用于检索相关文章：'),('plain','')]:
                v=enc(prefix+q)[0]
                r[key]=position([float(v@enc(x)[0]) for x in texts],i)
        rows.append(r)
    return rows


def report(rows):
    for regime in ('neutral','shared','decoy','masked'):
        subset=[r for r in rows if r['regime']==regime]
        for key in ('bm','dense','plain'):
            if key in rows[0]:
                print('HIT',regime,key,[(k,sum(r[key][1]<=k for r in subset),
                                      sum(r[key][0]<=k for r in subset)) for k in (1,3)])
    for size in range(1,7):
        scores=[(distinguish(s),s) for s in combinations(STATES,size)]
        best=max(x[0] for x in scores)
        print('STATE',size,best,sum(x[0]==(8,8) for x in scores),len(scores))
        if best==(8,8):
            print('MINIMUM',next(s for result,s in scores if result==best))
            break


if __name__=='__main__':
    enc=None
    if '--dense' in sys.argv:
        from semantic_live import Encoder
        enc=Encoder()
    rows=run(enc)
    report(rows)
    save('behavior.json',rows)
