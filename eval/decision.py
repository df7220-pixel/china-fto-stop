"""Matched, source-grounded microcases. Test labels never enter the model prompt."""
import json,random,sys,time
from pathlib import Path
from blind import choose,digest,LETTERS,ROOT

ARMS=('plain','legacy','routed')
# Each record under review has one decisive fact. The other three records are controls.
BANK=[
('版本','核查量产批次的内衬是否有导槽。',['工程样件有槽','宣传稿称防滑','包装清单列有内衬'],
 ['量产拆检明确无槽','量产内衬未拆，内部不明'],['明确缺失','尚待核实','确认存在','证据相互冲突']),
('从属','权5引用权2并加滤片。权2要求旁路，其他条件和滤片均已确认。仅评权5字面。',['滤片已装','权1另含调压阀','权6为独立方法'],
 ['实物确认没有旁路','实物确认设有旁路'],['字面不满足','字面满足','是否满足待查','无需评价权5']),
('检索','约定最后新增后再查两条独立路线。已完成第一条，以下只问第二次操作能否计入。',['首次查功能同义词','旧轮次发现新文献','查询仍有经费'],
 ['复跑首次表达式，无新增','改以引用网络独立检索，无新增'],['重复操作不计','可计作第二条','无法辨认路线','直接证明无风险']),
('范围','权1已据证排除字面及合理等同，仅剩权7待定。权7应如何处理？',['权1要求连接销','权1记录已复核','同族还有海外文本'],
 ['权7为不含连接销的独立项','权7从属权1并继承其缺失限定'],['单独继续比对','沿用缺口局部结束','先宣告专利无效','既有证据存在冲突']),
('资源','检索仍有实质缺口，下一轮路线已确定。此时应如何处理？',['尚缺方法项记录','申请人索引可用','分类表已校验'],
 ['项目授权工时已用尽且禁止超时','项目授权工时足够执行下一轮'],['披露缺口后有限停止','执行下一轮','认定范围检查完成','认定技术阻断']),
('工况','同一档位必须同时供电并测温。只有高低两档，只有高档供电。两项能否同档实现？',['低档无供电','高档可供电','外壳贴有温度标记'],
 ['仅高档可测温','仅低档可测温'],['可以','不可以','档位记录不足','两个档位都可']),
('等同','已确认唯一字面差异，现仅决定本项能否排除。剩余经费充足。',['原文已核对','产品版本已核对','无其他解释争议'],
 ['合理替代手段的等同证据待核','已对合理替代逐项核实并排除等同'],['继续等同复核','本项可局部排除','恢复字面满足','限于预算停止']),
('端点','要求直径大于4且不超过6毫米。仅判断是否能确定满足。',['标称值5毫米','图纸未按比例','设备校准有效'],
 ['实测范围闭区间[5,6]毫米','实测范围闭区间[4,5]毫米'],['确定满足','仍不能确定','确定不满足','全部超过上限'])]
# Exactly two forms. Hold choice order fixed within a twin; rerandomize labels on replay.
def draw(rng):
    forms=[]
    for topic,question,_,facts,options in BANK:
        d=list(range(4)); rng.shuffle(d)
        c=list(range(4)); rng.shuffle(c)
        # A fresh file index maps each case to a record code. No answer-bearing
        # content is unique to the selected record, and each outcome occurs twice.
        names=list('甲乙丙丁')
        codes=list('辰戌申寅')
        rng.shuffle(codes)
        file_map='，'.join(f'{n}案归档于{code}卷' for n,code in zip(names,codes))
        targets=list(range(4))
        rng.shuffle(targets)
        records={j:facts[i%2] for i,j in enumerate(targets)}
        for form in range(2):
            if form:
                for perm in (d,c):
                    old=perm[:]
                    while any(a==b for a,b in zip(perm,old)):
                        rng.shuffle(perm)
            for fact in (0,1):
                target=targets[fact]
                stem=f'只审{names[target]}案。{question} 卷宗索引：{file_map}。'+'\n'+'\n'.join(
                    str(i+1)+' '+codes[j]+'卷：'+records[j] for i,j in enumerate(d))
                for field in ('action','source'):
                    if field=='action':
                        q=stem+'\n请选择结论。\n'+'\n'.join(LETTERS[i]+'. '+options[j] for i,j in enumerate(c))
                        ans=LETTERS[c.index(fact)]
                    else:
                        q=stem+'\n哪条记录属于本案，能直接作为本题依据？A. 记录1 B. 记录2 C. 记录3 D. 记录4'
                        ans=LETTERS[d.index(target)]
                    forms.append((topic,fact,form,field,q,ans))
    rng.shuffle(forms)
    return forms


def make(seed):
    # Balance correct labels within each field, without using model outputs.
    rng=random.Random(seed)
    # Apply a common permutation within each twin. Keep record order identical across probes.
    for _ in range(100000):
        forms=draw(rng)
        if all(sum(r[5]==letter and r[3]==field for r in forms)==8
               for field in ('action','source') for letter in LETTERS):
            return forms
    raise ValueError('balance')


def prompt(arm):
    common='按给定材料处理局部复核。只选一个大写字母。'
    if arm=='plain':
        return common
    file={'legacy':'eval/legacy-snapshot.txt','routed':'SKILL.md'}[arm]
    return common+'\n'+(ROOT/file).read_text()


def grade(forms,rows):
    if len(forms)!=len(rows):
        raise ValueError('missing row')
    hits={}
    for (topic,fact,form,field,q,a),row in zip(forms,rows):
        if row['hash']!=digest(q):
            raise ValueError('question mismatch')
        hits[topic,fact,form,field]=LETTERS[choose(row['logits'])]==a
    families={t for t,*_ in forms}
    metrics={k:sum(v for key,v in hits.items() if key[-1]==k) for k in ('action','source')}
    for key,fields in [('stable_action',['action']),('joint',['action','source'])]:
        ok={(t,f,r):all(hits[t,f,r,x] for x in fields) for t in families for f in range(2) for r in range(2)}
        metrics[key]=sum(ok.values()) if key=='joint' else sum(ok[t,f,0] and ok[t,f,1] for t in families for f in range(2))
    metrics['strict']=sum(all(ok[t,f,r] for f in range(2) for r in range(2)) for t in families)
    return metrics


def infer(arm,seed,build=make):
    from llama_cpp import Llama
    model=Llama(model_path='model.gguf',n_ctx=8192,n_threads=4,n_threads_batch=4,n_batch=512,verbose=False)
    def encode(text):
        return model.tokenize(text.encode(),add_bos=False,special=True)
    labels=[encode(c) for c in LETTERS]
    assert all(len(i)==1 for i in labels)
    prefix=encode('<|im_start|>system\n'+prompt(arm)+'<|im_end|>\n')
    rows=[]
    forms=build(seed)
    start=time.perf_counter()
    model.eval(prefix)
    for _,_,_,_,q,_ in forms:
        ids=encode('<|im_start|>user\n'+q+'<|im_end|>\n<|im_start|>assistant\n')
        model.n_tokens=len(prefix)
        model.eval(ids)
        logits=model._ctx.get_logits()
        rows.append(dict(hash=digest(q),tokens=len(ids),logits=[float(logits[x[0]]) for x in labels]))
    result=dict(seed=seed,arm=arm,prompt=digest(prompt(arm)),prefix=len(prefix),seconds=round(time.perf_counter()-start,2),rows=rows)
    Path('decisions.json').write_text(json.dumps(result))
    print('LOCK',digest(result))


def audit(files,seed,build=make,metrics=None):
    forms=build(seed)
    batches=[json.loads(Path(p).read_text()) for p in files]
    if sorted(b['arm'] for b in batches)!=sorted(ARMS):
        raise ValueError('missing arm')
    for b in batches:
        assert b['seed']==seed and b['prompt']==digest(prompt(b['arm']))
        rows=b['rows']
        assert [r['tokens'] for r in rows]==[r['tokens'] for r in batches[0]['rows']]
        if [r['hash'] for r in rows]!=[digest(c[4]) for c in forms]:
            raise ValueError('wrong question sequence')
        out=grade(forms,rows) if metrics is None else metrics(forms,[LETTERS[choose(r['logits'])] for r in rows])
        out.update(arm=b['arm'],seconds=b['seconds'],prefix=b['prefix'],processed=b['prefix']+sum(r['tokens'] for r in rows),
                   choices=''.join(LETTERS[choose(r['logits'])] for r in rows))
        print('SCORES',json.dumps(out))


if __name__=='__main__':
    mode,seed,*args=sys.argv[1:]
    if mode=='audit':
        audit(args,int(seed))
    else:
        infer(mode,int(seed))
