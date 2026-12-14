import json,sys,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'variants/recall'),str(root/'scripts')]
from features import routes,requests081,dense,lookup
from patsnap_rest import validate
from ablate import fuse
def load(name):
    return json.loads((root/'eval'/(name+'.json')).read_text(encoding='utf-8-sig'))
plan=load('features08')
web=load('features08-web')
assert len(plan)==len(web)==15
for row,w in zip(plan,web):
    assert len(w)==6 and all(0<len(r)<=10 for r in w)
    for payload in requests081(row['card'],row['features']):
        validate('P081',payload)

def build(names,base):
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer
    ids=sorted(set(p for w in web for r in w for p in r))
    titles=json.loads(Path(names).read_text(encoding='utf8'))
    tok=Tokenizer.from_file(str(base/'tokenizer.json'))
    tok.enable_truncation(max_length=192)
    model=base/'model_quantized.onnx'
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=2
    sess=ort.InferenceSession(str(model),opt,providers=['CPUExecutionProvider'])
    def enc(text):
        t=tok.encode(text)
        v=sess.run(None,{k:np.array([a],dtype=np.int64) for k,a in
            [('input_ids',t.ids),('attention_mask',t.attention_mask),('token_type_ids',t.type_ids)]})[0][0,0]
        return v/np.linalg.norm(v)
    mat=np.stack([enc(titles[p]) for p in ids])
    out=[]
    for row in plan:
        qs=routes(row['card'],row['features'])+row['control']
        ranks,_=dense(ids,mat,np.stack([enc(q) for q in qs]))
        out.append([[ids.index(p) for p in r[:30]] for r in ranks])
    return dict(model=hashlib.sha256(model.read_bytes()).hexdigest(),ids=ids,ranks=out)
if __name__=='__main__' and len(sys.argv)==4:
    out=build(sys.argv[1],Path(sys.argv[2]))
    Path(__file__).with_name('features08-'+sys.argv[3]+'.json').write_text(json.dumps(out),encoding='ascii')

def score(mode):
    z=load('features08-'+mode)
    ids=z['ids']
    assert ids==sorted(set(p for w in web for r in w for p in r))
    x=load('isolated04')
    grant=x['targets']+load('strong-replay-01')['targets']
    apps=x['published']+['CN1347344A','CN1819436A','CN101973647A',None,'CN101842064A','CN1838922A','CN102419843A','CN1923147A']
    vectors=[[[ids[j] for j in r] for r in w] for w in z['ranks']]
    assert len(vectors)==15
    print(mode)
    for label,rows in [('web',web),('dense',vectors)]:
        if label=='web' and mode=='snippet':continue
        print(label,len(ids))
        for group,cols in [('whole',[0]),('control',[3,4,5]),('features',[0,1,2]),('parts',[1,2])]:
            orders=[fuse([r[j] for j in cols])[:30] for r in rows]
            for linked in [False,True]:
                ranks=[next((j for j,p in enumerate(order,1) if p==grant[i] or
                             (linked and p==apps[i])),0) for i,order in enumerate(orders)]
                print(group,linked,[sum(0<v<=n for v in ranks) for n in (10,30)],ranks)

        print('protected top 10, same application')
        for keep in (4,10):
            orders=[list(dict.fromkeys(r[0][:keep]+fuse(r[:3]))) for r in rows]
            print(keep, [sum(any(p in (grant[i],apps[i]) for p in order[:n]) for i,order in enumerate(orders)) for n in (10,30)])
if __name__=='__main__':
    for mode in ('dense','snippet'):
        score(mode)
