"""Local closed-pool diagnostic. Inputs: JSON {publication: title+abstract}, model folder."""
import sys,json,math,re,hashlib
from pathlib import Path
import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer
def read(p):
    return json.loads(Path(p).read_text(encoding='utf8'))
x=read(Path(__file__).with_name('isolated04.json'))
texts=read(sys.argv[1])
ids=sorted(texts)
assert set(x['targets'])<=set(ids)
docs=[texts[k][:140] for k in ids]
base=Path(sys.argv[2])
tok=Tokenizer.from_file(str(base/'tokenizer.json'))
tok.enable_padding(length=192)
tok.enable_truncation(max_length=192)
model=base/'model_quantized.onnx'
sess=ort.InferenceSession(str(model),providers=['CPUExecutionProvider'])
def embed(strings):
    # Single examples avoid changes from quantization batch composition.
    def enc(s):
        a=tok.encode(s)
        args={name:np.array([v],dtype=np.int64) for name,v in [('input_ids',a.ids),('attention_mask',a.attention_mask),('token_type_ids',a.type_ids)]}
        return sess.run(None,args)[0][0,0]
    a=np.stack([enc(s) for s in strings])
    return a/np.linalg.norm(a,axis=1,keepdims=True)
def grams(s):
    return [w[j:j+2] for w in re.findall(r'\w+',s) for j in range(len(w)-1)]
def bm(qs):
    corpus=list(map(grams,docs))
    avg=sum(map(len,corpus))/len(ids)
    def score(q):
        out=np.zeros(len(ids))
        for term in set(grams(q)):
            f=np.array([row.count(term) for row in corpus])
            df=(f>0).sum()
            out+=math.log(1+(len(ids)-df+.5)/(df+.5))*f*2.2/(f+1.2*(.25+.75*np.array(list(map(len,corpus)))/avg))
        return out
    return np.stack(list(map(score,qs)))
vec=embed(docs)
out={'model_sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'ids':ids,'ranks':{}}
for name,qs in [('keywords',[row[0] for row in x['q']['A']]),('card',x['cards'])]:
    for method,scores in [('bm25',bm(qs)),('bge',embed(qs)@vec.T)]:
        ranks=[]
        for target,row in zip(x['targets'],scores):
            val=row[ids.index(target)]
            ranks.append([int(1+(row>val).sum()),int((row>=val).sum())])
        out['ranks'][name+'_'+method]=ranks
print(json.dumps(out,indent=1))
