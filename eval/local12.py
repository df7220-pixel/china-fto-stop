"""Held-out reranking on paired Chinese text, fixed candidate budgets."""
from local11 import triple,read,here,encode,Tokenizer
import hashlib,json,sys
from pathlib import Path
import numpy as np

def select(x,validation=False):
    old=read(here/'proxy10.json')
    assert hashlib.sha256(Path('corpus10.json').read_bytes()).hexdigest()==old['sha256']
    seen={triple(x[i]) for i in old['ids']+read(here/'proxy11.json')['ids']}
    size=512 if validation else 1024
    if validation:
        seen.update(triple(x[i]) for i in read(here/'proxy12.json')['ids'])
    chosen={}
    for i in np.random.default_rng(13 if validation else 12).permutation(len(x)):
        q=triple(x[i])
        if q and q not in seen:
            chosen.setdefault(q,int(i))
        if len(chosen)==size:break
    assert len(chosen)==size
    return chosen

if __name__=='__main__' and sys.argv[1]=='queries':
    chosen=select(read('corpus10.json'))
    np.save('queries12.npy',encode([s for q in chosen for s in [''.join(q),*q]]).reshape(1024,4,-1))

from structure12 import features,Index

def compare(docs,full,local,queries,vec):
    idx=Index(docs)
    for start in range(0,len(queries),32):
        block=vec[start:start+32]
        whole=block[:,0]@full.T
        win=(block[:,1:]@local.reshape(-1,full.shape[1]).T).reshape(len(block),-1,len(docs),2).max(3).mean(1)
        for q,w,s in zip(queries[start:start+32],whole,win):
            f=features(q)
            adjustments=idx.scores(f)
            adjustments['unbound']=(adjustments['names']+adjustments['relations'])/2
            adjustments['combo']=(adjustments['bound']+adjustments['abstract'])/2
            orders={'whole':(-w).argsort(kind='stable'),'window':(-s).argsort(kind='stable')}
            for name,boost in adjustments.items():
                orders[name]=(-(s+.05*boost)).argsort(kind='stable')
            yield orders,[len(f['names']),len(f['relations']),sum(t[0]=='pair' for t in f['bound']),sum(len(t)==2 for t in f['abstract'])]

def prefix(orders,k):
    first=orders['whole'][:2*k//3].tolist()
    return {key:list(dict.fromkeys(first+row[:k].tolist()))[:k] for key,row in orders.items()}

def texts(validation=False):
    x=read('corpus10.json')
    chosen=select(x,validation)
    tok=Tokenizer.from_file('tokenizer.json')
    tok.enable_truncation(max_length=160)
    docs=[r['output'][:tok.encode(r['output']).offsets[-2][1]] for r in x]
    out=dict(ids=list(chosen.values()),counts=[],hits={'10':{},'30':{}})
    v=encode([s for q in chosen for s in [''.join(q),*q]]).reshape(len(chosen),4,-1) if validation else np.load('queries12.npy')
    rows=compare(docs,np.load('index10.npy'),np.load('relations11.npy'),[''.join(q) for q in chosen],v)
    for target,(orders,counts) in zip(chosen.values(),rows):
        out['counts'].append(counts)
        for n in (10,30):
            for name,row in prefix(orders,n).items():
                out['hits'][str(n)].setdefault(name,[]).append(row.index(target)+1 if target in row else 0)
    p=here/('validation12.json' if validation else 'proxy12.json')
    if p.exists():
        previous=read(p)
        for n,groups in previous['hits'].items():
            for name,row in groups.items():
                assert out['hits'][n][name]==row
    p.write_text(json.dumps(out,separators=(',',':')))

if __name__=='__main__' and sys.argv[1]=='run':
    texts()

def cases():
    from relations11 import spans
    raw=read('motor.json')['d']|read('extra09.json')|read('rich08.json')
    ids=sorted(raw)
    docs=[raw[p][:150] for p in ids]
    assert hashlib.sha256(json.dumps(docs).encode()).hexdigest()==read(here/'motor10.json')['digest']
    tok=Tokenizer.from_file('tokenizer.json')
    tok.enable_truncation(max_length=160)
    full=encode(docs)
    docs=[t[:tok.encode(t).offsets[-2][1]] for t in docs]
    local=encode([s for t in docs for s in spans(t)[0]])
    cards=read(here/'features08.json')
    q=['\u3002'.join(r['features']) for r in cards]
    v=np.stack([encode([r['card'],*r['features']]) for r in cards])
    out=[]
    for orders,c in compare(docs,full,local,q,v):
        out.append(dict(counts=c,orders={k:r[:30].tolist() for k,r in orders.items()}))
    (here/'cases12.json').write_text(json.dumps(out))

if __name__=='__main__' and sys.argv[1]=='cases':
    cases()

if __name__=='__main__' and sys.argv[1]=='validate':
    texts(True)
