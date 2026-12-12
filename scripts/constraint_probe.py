"""Controlled grammar for contrast probes only, not a claim parser."""
import re
from contrast import cases
from collections import Counter

# Each term is a directed triple or a symmetric ideal-joint constraint.
def parse(text, aliases=False):
    if aliases:
        text=text.replace('带动','驱动').replace('可绕轴旋转','仅允许相对转动').replace('作轴向平移','仅允许沿轴移动')
    var=r'([\u4e00-\u9fff]{1,5}?)'
    joint=re.fullmatch(var+'与'+var+'(铰接|滑动连接|仅允许相对转动|仅允许沿轴移动|(?:允许|禁止)(?:相对转动|沿轴移动)，(?:禁止|允许)(?:相对转动|沿轴移动))',text)
    if joint:
        a,b,op=joint.groups()
        if op in ('铰接','仅允许相对转动','允许相对转动，禁止沿轴移动','禁止沿轴移动，允许相对转动'):
            k='R'
        elif op in ('滑动连接','仅允许沿轴移动','允许沿轴移动，禁止相对转动','禁止相对转动，允许沿轴移动'):
            k='P'
        else:
            return None
        return {(min(a,b),k,max(a,b))}
    chain=re.fullmatch(var+'通过'+var+'(?:带动|驱动)'+var,text)
    if chain:
        a,b,c=chain.groups()
        return {(a,'drive',b),(b,'drive',c)}
    result=set()
    for clause in text.split('，'):
        passive=re.fullmatch(var+'由'+var+'驱动',clause)
        source=re.fullmatch(var+'的动力来自'+var,clause)
        direct=re.fullmatch(var+'(不驱动|驱动)'+var,clause)
        if passive or source:
            b,a=(passive or source).groups()
            result.add((a,'drive',b))
        elif direct:
            a,op,b=direct.groups()
            if a.endswith(('未','不能','不再','无法','可能','间接','从不','并非','没有','可','并不')):
                return None
            result.add((a,'drive' if op=='驱动' else 'not-drive',b))
        else:
            return None
    return result


def decide(q,p,n):
    if not all((q,p,n)) or (q<=p)==(q<=n):
        return 0
    return 1 if q<=p else -1


def run():
    scores=Counter()
    for task,i,bit,q,p,n in cases():
        q,p,n=map(parse,(q,p,n))
        for kind in ('full','undirected','unsigned'):
            def transform(x):
                if not x:
                    return None
                if kind=='undirected':
                    return {(min(a,b),v,max(a,b)) for a,v,b in x}
                if kind=='unsigned':
                    return {(a,v.replace('not-',''),b) for a,v,b in x}
                return x
            scores[kind,decide(*map(transform,(q,p,n)))]+=1
    print(scores)
    # Out-of-grammar probes, kept separate from the engineered template set.
    probes=[
      ('齿轮驱动齿条','齿条受齿轮驱动','齿轮不驱动齿条'),
      ('电机驱动转轴','转轴由电机带动','电机不驱动转轴'),
      ('夹臂与底座仅允许相对转动','夹臂与底座可绕轴旋转','夹臂与底座滑动连接'),
      ('导杆与滑座仅允许沿轴移动','导杆与滑座作轴向平移','导杆与滑座铰接'),
      ('手柄驱动压板','压板的动力来自手柄','手柄驱动压板的传感器'),
      ('手柄驱动连杆','连杆由手柄驱动','手柄无法驱动连杆'),
      ('电机驱动转轴','电机使转轴旋转','转轴驱动电机'),
      ('推杆驱动滑块','推杆通过连杆驱动滑块','滑块驱动推杆')]
    for flag in (False,True):
        print('challenge',flag,[decide(*(parse(t,flag) for t in group)) for group in probes])


if __name__=='__main__':
    run()
