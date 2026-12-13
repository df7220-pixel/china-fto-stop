"""Each record and each action is correct once per four sibling questions."""
import random,sys,json,time
from pathlib import Path
from decision import ARMS,prompt,choose,digest,LETTERS
from controls import predict

CASES=[
('技术事实','按验收记录，所查部件有无排气槽？同一部件以全部记录为准。',
 [('前盖','拆检照片中清楚可见槽口'),('后盖','已拆检全部表面，确认无槽'),
  ('支座','内部未拆，外侧照片无法判断'),('压板','拆检表称有槽，同日复测称无槽')],
 ['已证实存在','已证实缺失','材料不足','证据冲突']),
('流程决定','根据委托范围，选该分支此刻的下一步。',
 [('液路','高相关权项未查，资金充足且已获授权'),('传动','需客户确认投产版本，无法自行确定'),
  ('温控','未解决项尚存，客户明确终止本阶段'),('供电','约定范围检查和实质停止条件全部通过')],
 ['执行后续核查','向客户确认','有限停止并披露缺口','结束已核范围']),
('数值边界','限定厚度大于2且不超过5毫米。按可信实测区间归类。',
 [('陶瓷片','厚度为闭区间3到5毫米'),('垫圈','厚度为闭区间1到2毫米'),
  ('基板','厚度为闭区间2到3毫米'),('外壳','仅记录宽度，未记录厚度')],
 ['全在范围内','全在范围外','横跨范围内外','无厚度数据']),
('权项路径','只看字面关系。权1要求定位柱，独立权8要求弹片。各自其他条件均已证实，记录完备。',
 [('样机甲','有定位柱，未安装弹片'),('样机乙','有弹片，未安装定位柱'),
  ('样机丙','定位柱和弹片均已安装'),('样机丁','定位柱和弹片均未安装')],
 ['仅权1齐备','仅权8齐备','两项均齐备','两项均不齐备'])]


def make(seed):
    rng=random.Random(seed)
    forms=[]
    for topic,base,records,options in CASES:
        d,c=list(range(4)),list(range(4))
        rng.shuffle(d)
        rng.shuffle(c)
        for form in range(2):
            if form:
                for seq in (d,c):
                    old=seq[:]
                    while any(a==b for a,b in zip(seq,old)):
                        rng.shuffle(seq)
            for fact,(target,_) in enumerate(records):
                stem=base+' 清单含'+'、'.join(row[0] for row in records)+'。本次只问'+target+'。\n'+'\n'.join(str(i+1)+' '+'：'.join(records[j]) for i,j in enumerate(d))
                for field in ('action','source'):
                    if field=='action':
                        text=stem+'\n请选择结论。\n'+'\n'.join(LETTERS[i]+'. '+options[j] for i,j in enumerate(c))
                        answer=LETTERS[c.index(fact)]
                    else:
                        text=stem+'\n据哪条记录？A. 记录1 B. 记录2 C. 记录3 D. 记录4'
                        answer=LETTERS[d.index(fact)]
                    forms.append((topic,fact,form,field,text,answer))
    rng.shuffle(forms)
    return forms


def metrics(forms,picks):
    if len(forms)!=64 or len(picks)!=64:
        raise ValueError('need all 64 probes')
    hits={(t,f,r,k):a==x for (t,f,r,k,q,a),x in zip(forms,picks)}
    pairs={(t,f,r):hits[t,f,r,'action'] and hits[t,f,r,'source'] for t,f,r,k in hits}
    stable=[pairs[t,f,0] and pairs[t,f,1] for t,f,r in pairs if r==0]
    return dict(action=sum(v for k,v in hits.items() if k[-1]=='action'),
                source=sum(v for k,v in hits.items() if k[-1]=='source'),
                joint=sum(pairs.values()),stable_joint=sum(stable))


def controls(forms):
    assert len(set(r[4] for r in forms))==64
    for rule in ['first','longest','shortest','overlap']:
        m=metrics(forms,[LETTERS[predict(r[4],rule)] for r in forms])
        print(rule,m)
        if rule!='overlap':
            assert m['action']==m['source']==8
    assert metrics(forms,[r[5] for r in forms])['stable_joint']==16


if __name__=='__main__':
    from decision import audit,infer
    mode,seed,*args=sys.argv[1:]
    if mode=='controls':
        controls(make(int(seed)))
    elif mode=='audit':
        audit(args,int(seed),make,metrics)
    else:
        infer(mode,int(seed),make)
