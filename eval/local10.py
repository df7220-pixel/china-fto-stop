"""Run from an external working directory with model and corpus. See local10.md."""
import numpy as np, onnxruntime as ort, json, re, hashlib, sys
from pathlib import Path
from tokenizers import Tokenizer
from local09 import read,here
def encode(strings):
    tok=Tokenizer.from_file('tokenizer.json')
    tok.enable_truncation(max_length=160)
    tok.enable_padding()
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=3
    s=ort.InferenceSession('model_quantized.onnx',opt,providers=['CPUExecutionProvider'])
    out=[]
    for i in range(0,len(strings),16):
        ts=tok.encode_batch(strings[i:i+16])
        inp={k:np.array([getattr(t,attr) for t in ts],dtype=np.int64) for k,attr in
             [('input_ids','ids'),('attention_mask','attention_mask'),('token_type_ids','type_ids')]}
        v=s.run(None,inp)[0][:,0]
        out.append(v/np.linalg.norm(v,axis=1,keepdims=True))
    return np.vstack(out)
if __name__=='__main__' and sys.argv[1]=='index':
    x=read('corpus10.json')
    assert len(x)==8000
    np.save('index10.npy',encode([r['output'] for r in x]))

def rank(docs,queries):
    # Three clauses per query; same information budget in every arm.
    vec=encode([s for q in queries for s in [''.join(q),*q]])
    scores=(vec@docs.T).reshape(len(queries),4,-1)
    whole=scores[:,0]
    mean=scores[:,1:].mean(axis=1)
    def rr(x):
        return 1/(61+(-x).argsort(kind='stable').argsort(kind='stable'))
    return {k:(-v).argsort(kind='stable') for k,v in
            dict(whole=whole,mean=mean,best=scores[:,1:].max(axis=1),
                 mixed=(whole+mean)/2,rrf=rr(whole)+rr(mean)).items()}

def proxy():
    x=read('corpus10.json')
    mat=np.load('index10.npy')
    assert mat.shape[0]==len(x)==8000
    chosen={}
    for i in np.random.default_rng(10).permutation(len(x)):
        tail=x[i]['input'].partition('\u5305\u62ec')[2]
        chunks=[v for v in re.split(r'(?<=[\uff1b\u3002\uff0c])',tail[:400]) if len(v)>=8][:3]
        if len(chunks)==3 and 48<=sum(map(len,chunks))<=140:
            chosen.setdefault(tuple(chunks),int(i))
        if len(chosen)==512:break
    assert len(chosen)==512
    queries=list(chosen)
    ids=list(chosen.values())
    out={'sha256':hashlib.sha256(Path('corpus10.json').read_bytes()).hexdigest(),'ids':ids}
    routes=rank(mat,queries)
    # Exploratory allocation after inspecting the first comparison.
    for n in (10,30):
        keep=2*n//3
        rows=[]
        for w,b in zip(routes['whole'],routes['best']):
            rows.append(list(dict.fromkeys([*w[:keep],*b,*w])))
        routes['keep'+str(n)]=np.array(rows)
    for k,orders in routes.items():
        ranks=[int(np.flatnonzero(row==i)[0])+1 for row,i in zip(orders,ids)]
        out[k]=ranks
        print(k,[sum(v<=n for v in ranks) for n in (1,10,30,100,300)])
    (here/'proxy10.json').write_text(json.dumps(out))

def motor():
    new=read('motor.json')
    old=read('extra09.json')|read('rich08.json')
    assert sorted(old)==read(here/'local09.json')['ids']
    docs=new['d']|old
    ids=sorted(docs)
    texts=[docs[p][:150] for p in ids]
    mat=encode(texts)
    row=read(here/'features08.json')[10]
    v=encode([row['card'],*row['features']])@mat.T
    def rr(x):
        return 1/(61+(-x).argsort(kind='stable').argsort(kind='stable'))
    whole,a,b=v
    avg=(a+b)/2
    out=dict(added=sorted(new['d']),queries=new['qs'],digest=hashlib.sha256(json.dumps(texts).encode()).hexdigest())
    target=read(here/'strong-replay-01.json')['targets'][3]
    for k,s in dict(whole=whole,parts=avg,combined=v.mean(axis=0),best=np.maximum(a,b),rrf=rr(whole)+rr(avg)).items():
        order=[ids[i] for i in (-s).argsort(kind='stable')]
        out[k]=order[:300]
        print(k,order.index(target)+1,[p for p in order if p in old].index(target)+1)
    (here/'motor10.json').write_text(json.dumps(out))

if __name__=='__main__':
    if sys.argv[1]=='motor':motor()
    if sys.argv[1]=='proxy':proxy()
