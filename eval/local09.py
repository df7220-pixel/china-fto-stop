"""python eval/local09.py MODEL_DIR BASE_JSON EXTRA_JSON QUERIES_JSON; no args replays ranks."""
from pathlib import Path
import json, sys, re, hashlib
from collections import Counter
here=Path(__file__).resolve().parent
def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8-sig'))

def build(model,base,extra,queries):
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer
    model=Path(model)
    tok=Tokenizer.from_file(str(model/'tokenizer.json'))
    tok.enable_truncation(max_length=192)
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=2
    sess=ort.InferenceSession(str(model/'model_quantized.onnx'),opt,providers=['CPUExecutionProvider'])
    def encode(s):
        t=tok.encode(s)
        v=sess.run(None,{k:np.array([a],dtype=np.int64) for k,a in
            [('input_ids',t.ids),('attention_mask',t.attention_mask),('token_type_ids',t.type_ids)]})[0][0,0]
        return v/np.linalg.norm(v)
    def grams(s):
        s=re.sub(r'\W','',s.lower())
        return Counter(a+b for a,b in zip(s,s[1:]))
    old,new=read(base),read(extra)
    docs=new|old
    ids=sorted(docs)
    texts=[docs[i][:150] for i in ids]
    mat=np.stack([encode(t) for t in texts])
    bags=[grams(t) for t in texts]
    df=Counter(g for b in bags for g in b.keys())
    lengths=np.array([sum(b.values()) for b in bags])
    norm=1.2*(.25+.75*lengths/lengths.mean())
    def bm25(s):
        score=np.zeros(len(ids))
        for g in grams(s):
            tf=np.array([b[g] for b in bags])
            score+=np.log((len(ids)+1)/(df[g]+.5))*tf*2.2/(tf+norm)
        return score
    def order(v):
        return (-v).argsort(kind='stable')
    def rr(v):
        return 1/(61+order(v).argsort())
    ranks=[]
    for row in read(here/'features08.json'):
        card=row['card']
        whole,a,b=np.stack([encode(t) for t in [card,*row['features']]])@mat.T
        lex=bm25(card)
        parts=(a+b)/2
        combined=(whole+a+b)/3
        hybrid=rr(lex)+rr(combined)
        ranks.append({k:order(v)[:300].tolist() for k,v in
            dict(bm25=lex,whole=whole,parts=parts,combined=combined,hybrid=hybrid).items()})
    snap=dict(ids=ids,base=sorted(old),extra=sorted(new),queries=read(queries),
              digest=hashlib.sha256(json.dumps(texts).encode()).hexdigest(),ranks=ranks)
    (here/'local09.json').write_text(json.dumps(snap),encoding='ascii')

def score():
    data=read(here/'local09.json')
    ids=data['ids']
    assert ids==sorted(set(data['base']+data['extra']))
    x=read(here/'isolated04.json')
    grant=x['targets']+read(here/'strong-replay-01.json')['targets']
    apps=x['published']+['CN1347344A','CN1819436A','CN101973647A',None,'CN101842064A','CN1838922A','CN102419843A','CN1923147A']
    assert len(grant)==len(apps)==len(data['ranks'])==15
    print(len(data['base']),len(data['extra']),len(ids))
    for linked in (False,True):
        keys=[{g,a} if linked else {g} for g,a in zip(grant,apps)]
        for name,pool in [('base',data['base']),('extra',data['extra']),('union',ids)]:
            print(linked,name,[i+1 for i,k in enumerate(keys) if k.intersection(pool)])
        for name in data['ranks'][0]:
            out=[]
            for k,r in zip(keys,data['ranks']):
                idx=r[name]
                assert len(set(idx))==len(idx)==300 and min(idx)>=0 and max(idx)<len(ids)
                out.append(next((j for j,p in enumerate(idx,1) if ids[p] in k),0))
            print(name,[sum(0<v<=n for v in out) for n in (10,30,100,300)],out)
if __name__=='__main__':
    if len(sys.argv)>1:
        build(*sys.argv[1:])
    score()
