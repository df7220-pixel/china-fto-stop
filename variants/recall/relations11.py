"""Extract contextual relation spans without adding technical facts."""
import re

REL = re.compile('连接|固定|安装|设置|位于|设有|配合|驱动|带动|转动|滑动|抵接|夹持|套设|穿过|连通|控制|检测|根据|获取|传输|输出|输入|通过|调节|形成|支撑|用于')

def spans(text):
    if not text.strip():
        raise ValueError('empty document')
    clauses=[m.span() for m in re.finditer(r'[^，；。！？,;]+[，；。！？,;]*',text)]
    candidates=[]
    for lo,hi in clauses:
        hits=list(REL.finditer(text,lo,hi))
        if hits:
            mid=hits[0].start()
            start=max(0,min(mid-23,len(text)-52))
            candidates.append((len(set(h.group() for h in hits)),start))
    starts=[]
    for _,start in sorted(candidates,key=lambda v:-v[0]):
        if all(abs(start-p)>=26 for p in starts):
            starts.append(start)
            if len(starts)==2:
                break
    count=len(starts)
    for start in sorted([0,max(0,len(text)-52)],key=lambda v:-abs(v-starts[0]) if starts else v):
        if len(starts)<2:
            starts.append(start)
    return [text[i:i+52] for i in starts],count

def supplement(whole, local, budget):
    """Keep two thirds of a unique whole list, backfill from local then whole."""
    if type(budget) is not int or budget<1:
        raise ValueError("positive review budget required")
    whole=list(dict.fromkeys(whole))
    return list(dict.fromkeys(whole[:2*budget//3]+list(local)+whole))[:budget]

def search(texts, card, features, encode, budget=30):
    """Small-pool reference. Encoder returns L2-normalized vectors for short texts."""
    import numpy as np
    ids=list(texts)
    if not ids or not card.strip() or not features or any(not s.strip() for s in features):
        raise ValueError("missing texts or features")
    docs=[texts[i] for i in ids]
    windows=[spans(t)[0] for t in docs]
    q=encode([card,*features])
    full=q[0]@encode(docs).T
    local=encode([t for pair in windows for t in pair])
    matrix=(q[1:]@local.T).reshape(len(features),len(ids),2)
    scores=matrix.max(axis=2).mean(axis=0)
    if not np.isfinite(full).all() or not np.isfinite(scores).all():
        raise ValueError("invalid score")
    selected=supplement((-full).argsort(kind='stable'),(-scores).argsort(kind='stable'),budget)
    return [(ids[j],[windows[j][int(i)] for i in matrix[:,j].argmax(axis=1)]) for j in selected]
