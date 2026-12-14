"""Keep facts as sentences. All providers receive one independent input per route."""
def routes(card, features):
    if not isinstance(card,str) or not card.strip() or not isinstance(features,list):
        raise ValueError('missing facts')
    if not all(isinstance(f,str) and f.strip() for f in features):
        raise ValueError('empty feature')
    return list(dict.fromkeys([card.strip()]+[f.strip() for f in features]))

def requests081(card, features, limit=10):
    if type(limit)!=int or not 1<=limit<=100:
        raise ValueError('limit')
    return [dict(source='patent',search_strategy=['semantic','filter'],
                 semantic_query=t,filters={'jurisdiction':['CN']},limit=limit,offset=0)
            for t in routes(card,features)]

def lookup(card,features,search,keep=10):
    from ablate import fuse
    rows=[search(t) for t in routes(card,features)]
    if any(not isinstance(row,list) for row in rows):
        raise ValueError('incomplete lookup')
    if type(keep)!=int or keep<0:raise ValueError("keep")
    return rows,list(dict.fromkeys(rows[0][:keep]+fuse(rows)))

def dense(ids, docs, queries):
    """Independent cosine rankings over the same normalized matrix."""
    from ablate import fuse
    if len(ids)!=len(docs) or not len(queries):
        raise ValueError('shape')
    ranks=[[ids[i] for i in (-scores).argsort(kind='stable')] for scores in queries@docs.T]
    return ranks,fuse(ranks)
