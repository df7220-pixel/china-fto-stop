"""Rebuild local relation window and ranking snapshots. See local11.md."""
import hashlib, json, re, sys
from pathlib import Path
import numpy as np
from tokenizers import Tokenizer
from local10 import encode, read, here
sys.path.insert(0,str(here.parent/'variants/recall'))
from relations11 import spans

def index(x,control=False):
    tok=Tokenizer.from_file('tokenizer.json')
    tok.enable_truncation(max_length=160)
    docs=[]
    counts=[]
    for row in x:
        s=row['output']
        stop=tok.encode(s).offsets[-2][1]
        pieces,n=spans(s[:stop])
        if control:pieces=[s[:min(52,stop)],s[max(0,stop-52):stop]]
        docs.extend(pieces)
        counts.append(n)
    print(np.bincount(counts),flush=True)
    np.save('edges11.npy' if control else 'relations11.npy',encode(docs).reshape(len(x),2,-1))



def triple(row):
    tail=row['input'].partition('\u5305\u62ec')[2]
    chunks=tuple(v for v in re.split(r'(?<=[\uff1b\u3002\uff0c])',tail[:400]) if len(v)>=8)[:3]
    return chunks if len(chunks)==3 and 48<=sum(map(len,chunks))<=140 else ()

def select(x):
    old=read(here/'proxy10.json')
    assert hashlib.sha256(Path('corpus10.json').read_bytes()).hexdigest()==old['sha256']
    seen={triple(x[i]) for i in old['ids']}
    chosen={}
    for i in np.random.default_rng(11).permutation(len(x)):
        q=triple(x[i])
        if q and q not in seen:
            chosen.setdefault(q,int(i))
        if len(chosen)==1024:
            break
    assert len(chosen)==1024
    return chosen

def queries():
    chosen=select(read('corpus10.json'))
    vec=encode([s for q in chosen for s in [''.join(q),*q]])
    np.save('queries11.npy',vec.reshape(len(chosen),4,-1))

def run(control=False):
    from relations11 import REL
    chosen=select(read('corpus10.json'))
    vec=np.load('queries11.npy')
    whole=np.load('index10.npy')
    windows=np.load('edges11.npy' if control else 'relations11.npy')
    assert windows.shape==(8000,2,whole.shape[1]) and vec.shape==(1024,4,whole.shape[1])
    out=dict(ids=list(chosen.values()),relations=[sum(bool(REL.search(c)) for c in q) for q in chosen],ranks={})
    for i in range(0,len(chosen),32):
        q=vec[i:i+32].reshape(128,-1)
        doc=(q@whole.T).reshape(32,4,8000)
        local=(q@windows.reshape(16000,-1).T).reshape(32,4,8000,2).max(axis=3)
        a=doc[:,0]
        b=doc[:,1:].max(axis=1)
        c=local[:,0]
        d=local[:,1:].mean(axis=1)
        scores=dict(whole=a,query_max=b,query_mean=doc[:,1:].mean(axis=1),
                    doc_max=c,both_mean=d,both_max=local[:,1:].max(axis=1),blend=(a+d)/2)
        orders={k:(-v).argsort(kind='stable') for k,v in scores.items()}
        for k in ('query_max','both_mean'):
            for n in (10,30):
                key=k+'_keep'+str(n)
                prefix=2*n//3
                orders[key]=[list(dict.fromkeys([*w[:prefix],*r[:n+prefix]]))[:n]
                             for w,r in zip(orders['whole'],orders[k])]
        for k,rows in orders.items():
            ranks=out['ranks'].setdefault(k,[])
            for row,target in zip(rows,out['ids'][i:i+32]):
                hit=np.flatnonzero(np.asarray(row)==target)
                ranks.append(int(hit[0])+1 if len(hit) else 8001)
    if control:
        prior=read(here/'proxy11.json')
        assert prior['ids']==out['ids'] and prior['ranks']['whole']==out['ranks']['whole']
        out={k:out['ranks'][k] for k in ('both_mean','both_mean_keep10','both_mean_keep30','blend')}
    (here/('edges11.json' if control else 'proxy11.json')).write_text(json.dumps(out))



def cases():
    docs=read('motor.json')['d']|read('extra09.json')|read('rich08.json')
    ids=sorted(docs)
    assert ids==sorted(set(read(here/'local09.json')['ids'])|set(read(here/'motor10.json')['added']))
    texts=[docs[p][:150] for p in ids]
    assert hashlib.sha256(json.dumps(texts).encode()).hexdigest()==read(here/'motor10.json')['digest']
    whole=encode(texts)
    tok=Tokenizer.from_file('tokenizer.json')
    tok.enable_truncation(max_length=160)
    local=encode([part for t in texts for part in spans(t[:tok.encode(t).offsets[-2][1]])[0]])
    out={}
    for row in read(here/'features08.json'):
        q=encode([row['card'],*row['features']])
        a,b,c=q@whole.T
        m=(q@local.T).reshape(3,len(ids),2).max(axis=2)
        d=m[1:].mean(axis=0)
        for k,v in dict(whole=a,parts=(b+c)/2,doc=m[0],both=d,blend=(a+d)/2).items():
            out.setdefault(k,[]).append((-v).argsort(kind='stable')[:100].tolist())
    (here/'cases11.json').write_text(json.dumps(out))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['index','queries','run','cases','edges'])
    mode=parser.parse_args().mode
    if mode in ('edges','index'):
        index(read('corpus10.json'),mode=='edges')
    if mode in ('run','edges'):
        run(mode=='edges')
    if mode=='cases':
        cases()
    if mode=='queries':
        queries()
