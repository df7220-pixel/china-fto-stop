"""All distractor subsets, fixed query and target. Never use target identity at retrieval time."""
from itertools import combinations
from collections import Counter
import sys
from behavior import experiments,position
from quality import save,read,DATA
from free_patent_search import rank


def vectors():
    from semantic_live import Encoder
    enc=Encoder()
    matrix=[]
    for part,i,regime,q,texts in experiments():
        if regime not in ('shared','neutral'):
            continue
        v=enc('为这个句子生成表示以用于检索相关文章：'+q)[0]
        matrix.append([part,i,regime,[float(v@enc(t)[0]) for t in texts]])
    return matrix


def measure(matrix):
    texts={(p,i,r):(q,docs) for p,i,r,q,docs in experiments()}
    scores={(p,i,r):s for p,i,r,s in matrix}
    counts=Counter()
    for p,i,r in texts:
        if r!='neutral':
            continue
        q,base=texts[p,i,r]
        named=texts[p,i,'shared'][1]
        # Fit once to all 16 surface variants. Hold the reference pool constant.
        ref=[dict(publication_id=str(j),title=t) for j,t in enumerate(base+named)]
        fixed=rank(ref,q)[1]
        for n in range(8):
            for subset in combinations([j for j in range(8) if j!=i],n):
                # Refit BM25 IDF to each changed candidate pool.
                pool=[dict(publication_id=str(j),title=named[j] if j in subset else base[j]) for j in range(8)]
                bm=rank(pool,q)[1]
                dense=[scores[p,i,'shared' if j in subset else 'neutral'][j] for j in range(8)]
                counts[n,'total']+=1
                for key,s in [('bm',list(bm.values())),('vec',dense),('fixed',[fixed[j+8] if j in subset else fixed[j] for j in range(8)])]:
                    end=position(s,i)[1]
                    for k in (1,3):
                        counts[n,key,k]+=end<=k
    return [[n,counts[n,'total'],*[counts[n,key,k] for key in ('bm','vec','fixed') for k in (1,3)]] for n in range(8)]


if __name__=='__main__':
    if '--dense' in sys.argv:
        m=vectors()
        save('name-vectors.json',m)
    else:
        m=read(DATA/'name-vectors.json')
    results=measure(m)
    save('name-bias.json',results)
    for row in results:
        print('BIAS',*row)
