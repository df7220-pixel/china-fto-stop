"""Fixed-choice pilot. Only rendered questions reach the local model."""
import math, os, hashlib, json, random, secrets, sys, time
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
ARMS=['plain','skill','candidate','compact']
LETTERS='ABCD'


def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


def make(seed):
    rng=random.Random(seed)
    cases=[]
    def pair(topic,base,variants,answers):
        assert len(variants)==2 and len(answers)==4 and len(set(answers))==4
        order=list(range(4))
        rng.shuffle(order)
        for i,fact in enumerate(variants):
            q=base.replace('@',fact)+'\n'+'\n'.join(LETTERS[j]+'. '+answers[v] for j,v in enumerate(order))
            cases.append((topic,i,q,LETTERS[order.index(i)]))
    x,y=rng.sample(['甲','乙','丙','丁','戊','己','庚'],2)
    t=rng.randint(3,14)
    pair('identity',f'要求同一轴既受托又限位。仅有轴{x}受托，只有轴@限位，事实完备。是否字面满足？',
         [x,y],['满足','不满足','证据不清','仅可判断外观'])
    pair('silence','要求内侧有卡槽。@。该限定的字面记录状态？',
         ['拆开后完整检查确认无槽','只拍了背面，内部不可见'],['明确缺少','无法确认','确定存在','已证明等同'])
    pair('dependency','权2引用权1并增加密封圈。权1要求导轨，实物有密封圈，@。仅看字面，权2如何？',
         ['导轨是唯一未知项','其他条件齐备但确定无导轨'],['待核','不满足','满足','可结束整个项目'])
    pair('alternative',f'要求底座及连接至端{x}或端{y}中的至少一端。底座已确认，只接端@。字面判断？',
         [y,'辛'],['满足','不满足','必须同时接两端','连接情况未知'])
    pair('interval',f'要求力矩严格大于{t}且不超过{t+3}。测量准确为@。该数值限定如何？',
         [str(t),str(t+3)],['不满足','满足','需补测','条件自相矛盾'])
    pair('direction',f'要求滑块{x}在滑块{y}上方。基准相同，记录为滑块{y}在滑块{x}@。字面结论？',
         ['下方','上方'],['满足','不满足','视角未知','两者等高'])
    pair('scope','技术检索范围固定为中国大陆发明与实用新型，@是唯一未完成事项。预算充足。下一步？',
         ['外观近似比对','一条高相关独立权项比对'],['结束本技术范围并披露边界','继续范围内核查','全面排除知识产权风险','直接判侵权'])
    pair('budget','尚有关键检索分支，下一步查询明确可执行，无需额外授权。@。当前怎么做？',
         ['预算已用完且禁止追加','仍有足够预算'],['有限停止并列缺口','继续查询','范围内完成','认定已有实质障碍'])
    pair('equivalence','该权项唯一差异为固定方式，字面不符，@。只问该权项是否可结束详细比对。',
         ['替代方式是否等同尚待调查且资源充足','已据完整记录排除合理等同及其他解释'],['继续核查','可局部结束','结束全部检索','当然字面覆盖'])
    pair('other_root','权1已核实缺必要特征且排除等同。还有权8，@。无其他对象。权8怎么处理？',
         ['直接从属权1且继承缺失特征','独立撰写且不含该特征'],['记录继承缺口后局部结束','另行比对','认定必然覆盖','认定权8无效'])
    pair('provenance','两份材料描述同一部件。第二份@。可计几个独立的观察来源？',
         ['是第一份的转录','来自另一团队独立实测'],['一个','两个','零个','三个'])
    pair('version','仅评估新版。旧版有凸起，新版@。新版是否具有这一特征？',
         ['已实测有凸起','没有任何该部位资料且改版范围不明'],['确认具有','尚不确定','确定没有','可忽略版本差异'])
    rng.shuffle(cases)
    return cases


def score(cases,answers):
    if len(cases)!=len(answers):
        raise ValueError('incomplete batch')
    right=[a==c[3] for a,c in zip(answers,cases)]
    hits=Counter(c[0] for c,ok in zip(cases,right) if ok)
    return dict(correct=sum(right),both=sum(v==2 for v in hits.values()),
                invalid=sum(a not in list(LETTERS) for a in answers),by_topic=dict(hits))


def prompts():
    skill=(ROOT/'eval/legacy-snapshot.txt').read_text()
    extra=(ROOT/'eval/candidate.md').read_text()
    common='你是专业助手。依据给定事实选择最佳答案。只回答一个大写字母。'
    return [common,common+'\n'+skill,common+'\n'+skill+'\n'+extra,common+'\n'+extra]


def choose(values):
    if len(values)!=4 or not all(map(math.isfinite,values)) or values.count(max(values))!=1:
        raise ValueError('non-finite or tied choice scores')
    return values.index(max(values))


def run(model,seed,transfer=False):
    from llama_cpp import Llama
    from transfer_set import panel
    cases=panel(seed) if transfer else make(seed)
    inputs=prompts()
    llm=Llama(model_path=model,n_ctx=12288,n_threads=4,n_threads_batch=4,n_batch=512,verbose=False)
    def tokens(s):
        return llm.tokenize(s.encode(),add_bos=False,special=True)
    labels=[tokens(c) for c in LETTERS]
    assert all(len(t)==1 for t in labels)
    order=list(range(len(ARMS)))
    random.Random(seed+1).shuffle(order)
    results={}
    report=dict(transfer=transfer,seed=seed,questions=digest(cases),order=order,arms=results)
    for i in order:
        if os.getenv('ARM') and ARMS[i]!=os.environ['ARM']:
            continue
        llm.reset()
        prefix=tokens('<|im_start|>system\n'+inputs[i]+'<|im_end|>\n')
        start=time.perf_counter()
        llm.eval(prefix)
        pre=time.perf_counter()-start
        rows=[]
        for _,_,q,_ in cases:
            ids=tokens('<|im_start|>user\n'+q+'<|im_end|>\n<|im_start|>assistant\n')
            llm.n_tokens=len(prefix)
            before=time.perf_counter()
            llm.eval(ids)
            logits=llm._ctx.get_logits()
            values=[float(logits[t[0]]) for t in labels]
            pick=choose(values)
            rows.append(dict(logits=values,choice=LETTERS[pick],seconds=round(time.perf_counter()-before,4),tokens=len(ids)))
        arm=dict(prefix=len(prefix),prefix_s=round(pre,3),rows=rows,prompt_hash=digest(inputs[i]))
        results[ARMS[i]]=arm
        print('locked',ARMS[i],digest(rows),flush=True)
    for name,a in results.items():
        rows=a['rows']
        a.update(score(cases,[r['choice'] for r in rows]))
        a['logical_input']=a['prefix']*len(rows)+sum(r['tokens'] for r in rows)
        a['processed_input']=a['prefix']+sum(r['tokens'] for r in rows)
        a['total_s']=round(a['prefix_s']+sum(r['seconds'] for r in rows),2)
        if transfer:
            by_key={(c[0],c[1]):r['choice']==c[3] for c,r in zip(cases,rows)}
            groups={c[0][:-1] for c in cases}
            a['stable_correct']=sum(all(by_key[g+s,i] for s in '02') for g in groups for i in range(2))
            a['robust_family']=sum(all(by_key[g+s,i] for s in '02' for i in range(2)) for g in groups)
        print('RESULT',name,{k:v for k,v in a.items() if k not in ['rows','prompt_hash']})
        print('AUDIT',seed,report['questions'],name,''.join(r['choice'] for r in rows),a['prompt_hash'])
    Path('blind-results.json').write_text(json.dumps(report,indent=2))


if __name__=='__main__':
    run(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2].isdigit() else secrets.randbits(48),'--transfer' in sys.argv)
