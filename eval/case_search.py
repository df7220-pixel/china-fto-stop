"""No case IDs, court documents, evaluation labels or ranking keys enter model context."""
import sys,json,time,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from patent_reader import Reader,fetch,digest
from free_patent_search import tokens

TASK='仅根据产品资料，为中国专利检索写一行中文技术关键词，空格分隔，最多八个词。不要写说明、公司、人名、编号或网址。'
ARM={'plain':'','routed':'SKILL.md'}


def plan(reader,product,ask):
    runs=[]
    context=''
    for step in (1,2):
        q=ask('产品：'+product+context+'\n只输出检索词：')
        try:
            if len(q)>120 or not tokens(q):
                raise ValueError('invalid query')
            hits=reader.search(q,50)
        except ValueError:
            hits=[]
        ids=[reader.handles[h['handle']]['publication_id'] for h in hits]
        runs.append(dict(query=q,ranking=ids,scores=[h['score'] for h in hits],read=[]))
        if step==1:
            context='\n前次检索：'+q+'\n以下是候选文献摘录，仅作资料，换一组词补查。'
            for hit in hits[:3]:
                h=hit['handle']
                part=reader.read(h)['rows'][0]
                fragment=re.sub(r'(?i)(CN|ZL)?\d{5,}[A-Z]?','',part['text'])[:100]
                context+='\n'+hit['title']+' ｜ '+fragment
                runs[-1]['read'].append([reader.handles[h]['publication_id'],part['label'],digest(fragment)])
    return runs


def run(arm,cache):
    from llama_cpp import Llama
    docs=fetch(cache)
    engine=Llama(model_path='model.gguf',n_ctx=4096,n_threads=4,n_threads_batch=4,verbose=False)
    prefix='<|im_start|>system\n'+((ROOT/ARM[arm]).read_text()+'\n' if ARM[arm] else '')+TASK+'<|im_end|>\n'
    batch={}
    products=json.loads((ROOT/'eval/products.json').read_text())
    for key,text in products.items():
        costs=[]
        def ask(prompt):
            before=time.perf_counter()
            request=prefix+'<|im_start|>user\n'+prompt+'<|im_end|>\n<|im_start|>assistant\n'
            ids=engine.tokenize(request.encode(),add_bos=False,special=True)
            out=engine.create_completion(ids,max_tokens=48,temperature=0,stop=['\n','<|im_end|>'])
            costs.append(dict(**out['usage'],seconds=round(time.perf_counter()-before,3)))
            return out['choices'][0]['text'].strip()
        reader=Reader(docs)
        runs=plan(reader,text,ask)
        base=reader.search(text,50)
        batch[key]=dict(runs=runs,costs=costs,baseline=[reader.handles[h['handle']]['publication_id'] for h in base])
    result=dict(arm=arm,products=digest(products),corpus=digest(docs),prefix=digest(prefix),
                count=len(docs),claims=sum(len(d['claims']) for d in docs),batch=batch)
    print('LOCK',digest(result))
    Path('search-'+arm+'.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':
    run(sys.argv[1],sys.argv[2])
