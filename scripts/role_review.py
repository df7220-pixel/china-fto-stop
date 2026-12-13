"""Two-role sensitivity analysis on manually tagged observations. No legal inference."""
from itertools import product
from quality import save

RULES=('分件','分区','允许兼任')
ROLES=('承托','限位')
LAYOUTS={'分件':(('P','A'),('Q','A')),
         '一体分区':(('P','A'),('P','B')),
         '同区兼任':(('P','A'),('P','A'))}


def decide(unit,locations,records):
    """Locations are (part, zone). A fact ID identifies one observation within a source."""
    if not isinstance(unit,str) or not unit.strip() or len(locations)!=2 or any(len(x)!=2 or not all(
            isinstance(y,str) and y.strip() for y in x) for x in locations):
        raise ValueError('review unit and both locations')
    seen={}
    collisions=set()
    for sample,loc,role,value,source,fact in records:
        if sample!=unit or not all(isinstance(x,str) and x.strip() for x in (source,fact)):
            continue
        if type(value) is not bool or role not in ROLES:
            continue
        key=(source.strip(),fact.strip())
        assertion=(tuple(loc),role,value)
        if seen.setdefault(key,assertion)!=assertion:
            collisions.add(key)
    cells={}
    for role,loc in zip(ROLES,locations):
        refs={True:[],False:[]}
        for key,(place,target,positive) in seen.items():
            if key not in collisions and place==tuple(loc) and target==role:
                refs[positive].append(key)
        yes,no=refs[True],refs[False]
        state='冲突' if yes and no else '支持' if yes else '反向' if no else '缺证'
        cells[role]=dict(state=state,support=sorted(yes),against=sorted(no))
    a,b=map(tuple,locations)
    compatible=(a[0]!=b[0],a!=b,True)
    ready=all(c['state']=='支持' for c in cells.values())
    results={rule:('核对事实编号' if collisions else '结构条件不符' if not ok else
                   '记录齐备' if ready else '核对证据') for rule,ok in zip(RULES,compatible)}
    return dict(locations=locations,cells=cells,collisions=sorted(collisions),results=results,
                sensitive='记录齐备' in results.values() and len(set(results.values()))>1)


def compare(unit,candidates,records):
    """Only enumerate explicitly supplied joint hypotheses, never cross their rows."""
    records=list(records)
    rows=[decide(unit,pair,records) for pair in candidates]
    summary={}
    for rule in RULES:
        outcomes=[r['results'][rule] for r in rows]
        hits=outcomes.count('记录齐备')
        summary[rule]=('未提供映射' if not rows else '核对事实编号' if '核对事实编号' in outcomes
                       else '各映射均齐备' if hits==len(rows) else '依赖映射' if hits else '无齐备映射')
    return dict(summary=summary,rows=rows)


def observations(layout,bits):
    return [('S1',loc,role,positive,'图1',str(i)+str(positive))
            for i,(loc,role,value) in enumerate(zip(layout,ROLES,bits))
            for positive,mask in ((True,1),(False,2)) if value&mask]


def trials():
    return [dict(layout=name,bits=bits,**decide('S1',layout,observations(layout,bits)))
            for name,layout in LAYOUTS.items() for bits in product(range(4),repeat=2)]


if __name__=='__main__':
    save('role-review.json',trials())
