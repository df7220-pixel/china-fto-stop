import sys,time,json,re
from pathlib import Path
sys.path.insert(0,'variants/china-fto-lite/scripts')
from dispatch import schedule
from semantic import expand
from llama_cpp import Llama
engine=Llama(model_path='model.gguf',n_ctx=4096,n_threads=4,n_threads_batch=4,verbose=False,seed=42)
engine.create_completion('warm up',max_tokens=2,temperature=0)
def generate(card,mode):
    engine.reset()
    start=time.perf_counter()
    task='为中国产品专利检索写一行中文关键词，'+mode+'，只写3至6个短词，空格隔开，不写解释、编号或企业名称。'
    prompt='<|im_start|>system\n'+task+'<|im_end|>\n<|im_start|>user\n'+card+'<|im_end|>\n<|im_start|>assistant\n'
    ids=engine.tokenize(prompt.encode(),add_bos=False,special=True)
    res=engine.create_completion(ids,max_tokens=48,temperature=0,stop=['\n','<|im_end|>'])
    raw=res['choices'][0]['text'].strip()
    q=re.sub(r'[^a-zA-Z0-9一-鿿]+',' ',raw).strip()
    if re.search(r'法院|判决|公司|案件|专利号|\d{5}',q) or len(q)<2:
        q=''
    return [q,res['usage'],round(time.perf_counter()-start,4)]
for i,(product,card) in enumerate(json.loads(Path('eval/five-cards.json').read_text())):
    calls=[generate(card,m) for m in ('用常见技术名称','描述部件间的结构关系','按用途和功能换词')]
    t=time.perf_counter()
    extra=schedule(card,product,calls[0][0])
    plus=list(dict.fromkeys([calls[0][0] or product]+extra+[product,card]))[:3]
    dt=round(time.perf_counter()-t,5)
    variants={}
    for mode in ('terms','relation'):
        start=time.perf_counter()
        qs=expand(card,product,calls[0][0],mode,frozen=True)
        variants[mode]=[qs,round(time.perf_counter()-start,6)]
    print('TRIAL',json.dumps([i,calls,plus,dt,variants],ensure_ascii=False),flush=True)
