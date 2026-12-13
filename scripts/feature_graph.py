"""Review selected manually encoded relationships, not claim coverage."""
from itertools import product
from quality import save

# Roles have distinct persistent IDs in these examples. Evidence nodes may share a type.
TYPES={'杆底':'下端','杆顶':'上端','接头①':'接头','接头②':'接头','夹具':'夹具',
       '铰链':'铰链','自由端':'自由端','锁':'锁紧装置','台面':'表面','夹面':'表面'}
# With identical types, require an independent anchor for each role.
EDGES={
 '10':('杆底','固定','接头①'),'12':('接头②','位于','杆顶'),
 '13a':('夹具','固定','接头①'),'13b':('夹具','固定','接头②'),
 '8a':('铰链','下方','自由端'),'8b':('锁','位于','铰链'),
 '9a':('台面','具有','凸痕'),'9b':('夹面','具有','凸痕')}
PATHS={'拍摄':[['10','12','13a'],['10','12','13b']],
       '铰链':[['8a','8b']],'凸痕':[['9a','9b']]}
INVERSE={'上方':'下方','设有':'位于'}
SYMMETRIC={'固定'}


def normal(edge):
    a,p,b=edge
    if p in INVERSE:
        a,p,b=b,INVERSE[p],a
    if p in SYMMETRIC and b<a:
        a,b=b,a
    return a,p,b


def bind(edge,assignment):
    a,p,b=edge
    return normal((assignment.get(a,a),p,assignment.get(b,b)))


def review(group,unit,anchors,records):
    # anchors supplied by reviewer, e.g. role -> list of candidate instance IDs.
    roles=sorted({x for path in PATHS[group] for k in path for x in EDGES[k] if x in TYPES})
    index={}
    for sample,edge,positive,ref in records:
        if sample==unit and unit and type(positive) is bool and ref and ref.strip():
            index.setdefault(normal(edge),{}).setdefault(positive,set()).add(ref)
    results=[]
    for ids in product(*(anchors.get(r,[]) for r in roles)):
        if not all(ids) or len(set(ids))!=len(ids):
            continue
        assignment=dict(zip(roles,ids))
        for path in PATHS[group]:
            cells={}
            for k in path:
                edge=bind(EDGES[k],assignment)
                facts=index.get(edge,{})
                opposite=(edge[2],edge[1],edge[0])
                reverse=index.get(opposite,{}) if edge[1]=='下方' else {}
                yes=facts.get(True,set())
                no=facts.get(False,set())|reverse.get(True,set())
                state='冲突' if yes and no else '支持' if yes else '反向' if no else '缺证'
                cells[k]=dict(edge=edge,state=state,support=sorted(yes),against=sorted(no))
            results.append(dict(binding=assignment,cells=cells,
                                complete=all(x['state']=='支持' for x in cells.values())))
    return results


def summarize(paths):
    by_mapping={}
    for path in paths:
        key=tuple(sorted(path['binding'].items()))
        by_mapping.setdefault(key,[]).append(path['complete'])
    if not by_mapping:
        return '缺少可用部件映射'
    outcomes=[any(v) for v in by_mapping.values()]
    if all(outcomes):
        return '各映射均有记录齐备的路径'
    if any(outcomes):
        return '需确认部件身份'
    return '未找到记录齐备的路径'


def hinge_trials():
    anchors={r:[r] for r in TYPES}
    results=[]
    for count in range(1,6):
        ids=['H'+str(i) for i in range(1,count+1)]
        anchors['铰链']=ids
        for h1,h2 in product(ids,repeat=2):
            rows=[('S1',(h1,'下方','自由端'),True,'图1'),('S1',('锁','位于',h2),True,'图2')]
            paths=review('铰链','S1',anchors,rows)
            flat=all(any(k==edge[1] and positive for _,edge,positive,_ in rows)
                     for k in ('下方','位于'))
            results.append(dict(count=count,position=h1,lock=h2,flat=flat,
                                possible=any(r['complete'] for r in paths),status=summarize(paths)))
    return results


def fixture(keys):
    return [('S1',EDGES[k],True,'E-'+k) for k in keys]


def demo():
    anchors={r:[r] for r in TYPES}
    examples={}
    for name,group,records in [
        ('可选固定','拍摄',fixture(['10','12','13b'])),
        ('位置颠倒','铰链',fixture(['8b'])+[('S1',('铰链','上方','自由端'),True,'E-反向')]),
        ('仅一个表面','凸痕',fixture(['9a'])*10),
        ('相反记录','凸痕',fixture(['9a','9b'])+[('S1',EDGES['9b'],False,'E-复测')])]:
        examples[name]=review(group,'S1',anchors,records)
    save('feature-graph.json',dict(examples=examples,hinges=hinge_trials()))


if __name__=='__main__':
    demo()
