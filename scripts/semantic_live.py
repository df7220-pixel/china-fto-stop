"""Opt-in regeneration of rankings; keep original documents and model outside artifacts."""
import hashlib
import re
import time
from pathlib import Path
from collections import Counter
from itertools import groupby
from claim_experiment import inputs, digest
from free_patent_search import rank
from quality import DATA, read, save


def classify(t):
    body = re.sub(r'^\s*\d+\s*[、.．:：]?\s*', '', t)
    ref = re.search('权利要求|权项|前述任一项|前项所述', body)
    if not ref:
        return 'root'
    return 'ref' if ref.start() <= 10 and not body.startswith('一种') else 'check'


def relations(t):
    verbs = '转动连接|可拆卸连接|滑动连接|固定连接|连接|铰接|枢接|卡接|套设|插入|嵌入|夹持|夹紧|伸缩|转动|折叠|收纳|固定|安装|适配|锁定|支撑|设于|设置在|位于|推送|重定向|跳转|访问|拦截|截取|替换|认证|发送|接收|转发|返回|映射|提交|检测'
    for clause in re.split('[，；。！？;]', t):
        s = re.sub(r'所述|[（(][0-9a-zA-Z，、, ]+[）)]|\s+', '', clause)
        for m in re.finditer(verbs,s):
            l,r = s[:m.start()][-15:],s[m.end():][:15]
            if l and r:
                yield l+' '+m[0]+' '+r


class Encoder:
    def __init__(self):
        import numpy as np
        import onnxruntime as ort
        import requests
        from tokenizers import Tokenizer
        def asset(name,sha):
            url = 'https://huggingface.co/Xenova/bge-small-zh-v1.5/resolve/75c43b069aac4d136ba6bc1122f995fedcfd2781/'
            response = requests.get(url+name,timeout=60)
            response.raise_for_status()
            if hashlib.sha256(response.content).hexdigest()!=sha:
                raise ValueError('model hash mismatch')
            return response.content
        self.tok=Tokenizer.from_str(asset('tokenizer.json','48cea5d44424912a6fd1ea647bf4fe50b55ab8b1e5879c3275f80e339e8fae26').decode())
        opt=ort.SessionOptions()
        opt.intra_op_num_threads=2
        self.model=ort.InferenceSession(asset('onnx/model_quantized.onnx','15b717c382bcb518ba457b93ea6850ede7f4f1cd8937454aa06972366cd19bcc'),opt,providers=['CPUExecutionProvider'])
        self.np=np
        self.cache={}

    def __call__(self,text):
        if text in self.cache:
            return self.cache[text]
        np=self.np
        ids=self.tok.encode(text).ids
        out=[]
        for start in range(0,len(ids)-2,448):
            x=np.array([[ids[0],*ids[1:-1][start:start+510],ids[-1]]],dtype=np.int64)
            v=self.model.run(None,dict(input_ids=x,attention_mask=np.ones_like(x),token_type_ids=np.zeros_like(x)))[0][0,0]
            out.append(v/np.linalg.norm(v))
        self.cache[text]=np.stack(out)
        return self.cache[text]


def tiers(scores):
    key=lambda i:round(scores[i],9)
    return [list(g) for _,g in groupby(sorted(scores,key=key,reverse=True),key)]


def run():
    from fto_studio import document
    enc=Encoder()
    original=read(DATA/'claim-ranks.json')
    out={}
    for case,cfg,docs in inputs():
        forms=[]
        counts=Counter()
        for pid in sorted(d['publication_id'] for d in docs):
            time.sleep(1)
            entries=[r for r in document(pid)['rows'] if r['label'].startswith('权项')]
            if [len(entries),digest(entries)]!=original[case]['claims'][pid]:
                raise ValueError('source drift '+pid)
            claims=[r['text'] for r in entries]
            kinds=list(map(classify,claims))
            counts.update(kinds)
            roots=[t for t,k in zip(claims,kinds) if k=='root']
            keep=[t for t,k in zip(claims,kinds) if k!='ref']
            rel=list(dict.fromkeys(x for t in keep for x in relations(t)))
            forms.append(dict(first=claims[:1],roots=roots,keep=keep,rel=rel))
        modes={n:{} for n in ('roots','keep','rel','vecfirst','vec','vecrel','hybrid')}
        for family in 'ABC':
            for i,q in enumerate(cfg[family],1):
                code=family+str(i)
                for field in ('roots','keep','rel'):
                    rows=[dict(publication_id=str(j),claims=[dict(text=t) for t in f[field]]) for j,f in enumerate(forms)]
                    idx,s,_=rank(rows,q)
                    modes[field][code]=tiers({j:s[j] for j in idx})
                query=enc('为这个句子生成表示以用于检索相关文章：'+q)[0]
                for field,name in [('first','vecfirst'),('keep','vec'),('rel','vecrel')]:
                    scores={}
                    for j,f in enumerate(forms):
                        seq=f[field]
                        if field=='rel' and seq:
                            seq=['；'.join(seq)]
                        if seq:
                            scores[j]=max(float((enc(t)@query).max()) for t in seq)
                    modes[name][code]=tiers(scores)
                rr=Counter()
                for field in ['keep','vec']:
                    pos=1
                    for tier in modes[field][code]:
                        for j in tier:
                            rr[j]+=1/(60+pos+(len(tier)-1)/2)
                        pos+=len(tier)
                modes['hybrid'][code]=tiers(rr)
        out[case]=dict(counts=counts,modes=modes)
        print(case,counts,flush=True)
        save('live.json',out)


if __name__=='__main__':
    run()
