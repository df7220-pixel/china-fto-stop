"""Lite+ initial pass. Schedule independent routes without another model call."""
import re
from first import first

def schedule(card,product,raw):
    first(card,product,'')
    if re.search(r'法院|判决|公司|案件|专利号|\d{5}',card):
        raise ValueError('anonymize product facts first')
    routes=[]
    def add(q):
        q=q.strip()
        key=''.join(q.split())
        if key and key not in {''.join(s.split()) for s in routes}:
            routes.append(q)
    for line in raw.splitlines():
        if not re.search(r'无新增|停止|无需|结束检索|\d{5}|法院|判决|公司|案件|专利号',line):
            q=re.sub(r'[^a-zA-Z0-9一-鿿]+',' ',re.sub(r'^\s*\d+[.、)）]\s*','',line)).strip()
            if len(q)>=2:
                add(q)
                break
    parts=[s.strip() for s in re.split('[，。；、！？,;]',card) if len(s.strip())>=2]
    if parts:
        add(product+' '+' '.join(s for s in parts if product not in s)[:72])
        for x in sorted(parts,key=len,reverse=True):
            if product not in x:
                add(product+' '+x)
    add(product)
    return routes[:3]
