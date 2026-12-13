"""Input product is a literal span of the user card; no access to patent metadata."""
import re

def first(card,product,raw):
    if not product or product not in card or re.search(r'\d{5}|公司|法院|专利号',product):
        raise ValueError('confirm product name from input')
    result=[]
    for line in raw.splitlines():
        q=re.sub(r'[^a-zA-Z0-9一-鿿]+',' ',re.sub(r'^\s*\d+[.、)）]\s*','',line)).strip()
        if not q or re.search(r'无新增|停止|无需检索|不再检索|结束检索|\d{5}|法院|判决|公司|案件|专利号',q):
            continue
        if product not in q.replace(' ',''):
            q=product+' '+q
        if q not in result:
            result.append(q)
        if len(result)==3:
            break
    return result or [product]
