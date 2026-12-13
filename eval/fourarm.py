import json,time
from pathlib import Path
from llama_cpp import Llama

task='仅为中国产品专利检索生成三组不同的中文关键词。每行一组，每组3至6个短词，以空格隔开。只输出三行，不要序号、案件、专利号、解释或报告。'
skill=Path('SKILL.md').read_text()+'\n'+Path('references/query-pass.md').read_text()+'\n优先写部件间结构关系或请求响应关系，再换技术同义词，最后按功能扩展。'
import sys
sys.path.insert(0,'variants/china-fto-lite/scripts')
from first import first
from dispatch import schedule
lite=Path('variants/china-fto-lite/SKILL.md').read_text().split('---',2)[2].strip()
products=json.loads(Path('eval/four-products.json').read_text())
engine=Llama(model_path='model.gguf',n_ctx=16384,n_threads=4,n_threads_batch=4,verbose=False,seed=42)
engine.create_completion('warm up',max_tokens=2,temperature=0)
for i,card in enumerate(json.loads(Path('eval/four-cards.json').read_text())):
    arms=['plain','skill','lite','plus']
    for arm in arms[i%4:]+arms[:i%4]:
        engine.reset()
        t=time.perf_counter()
        prompt='<|im_start|>system\n'+{'plus':'','plain':'','skill':skill+'\n','lite':lite+'\n'}[arm]+task+'<|im_end|>\n<|im_start|>user\n'+card+'<|im_end|>\n<|im_start|>assistant\n'
        ids=engine.tokenize(prompt.encode(),add_bos=False,special=True)
        res=engine.create_completion(ids,max_tokens=128,temperature=0,stop=['<|im_end|>'])
        raw=res['choices'][0]['text']
        if arm in ('lite','plus'):
            print('READY',json.dumps([str(i)+arm,(first if arm=="lite" else schedule)(card,products[i],raw)],ensure_ascii=False))
        print('PAIR',json.dumps([i,arm,res['usage'],round(time.perf_counter()-t,3),res['choices'][0]['text']],ensure_ascii=False),flush=True)
