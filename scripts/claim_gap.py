"""Manual claim map, synthetic structured observations. No infringement inference."""
from itertools import product
from quality import save

# Each alternative is a conjunction of fact IDs, evaluated per specimen.
MAP={
1:((),['a b c d e']),2:((1,),['f']),3:((2,),['g']),4:((2,),['h i']),
5:((1,),['j']),6:((2,),['k l m']),7:((1,),['n']),8:((1,),['o p']),
9:((8,),['q r s t']),10:((1,),['u']),11:((7,),['u v']),
12:((10,11),['w x']),13:((12,),['y z','y A']),14:((13,),['B','C'])}
LABEL=dict(zip('abcdefghijklmnopqrstuvwxyzABC',[
'手持拍摄遥控器含无线模块与手柄','柄体有空腔','柄顶有扩展接头①','柄顶开口供模块出入','模块位于柄腔内',
'模块侧面有控制键','模块端部有 USB 口','柄侧至少一处缺口','缺口与按键位置对应','握持段位于柄下部',
'电源键','调焦键','快门和模式转换按键组','接头①有锁紧机构','有尾塞及端部','延伸段设在尾塞端部',
'柄底有开口','延伸段插入底口','延伸段抵住模块','尾塞端部贴靠柄底端面','伸缩杆下端固定在接头①',
'经锁紧机构锁紧杆与接头①','杆由多节构成','杆顶有接头②','夹具用于夹持拍摄设备','夹具固定至接头①',
'夹具固定至接头②','接头②有直连设备的连接部','接头②有直连夹具的连接部'],strict=True))


def routes(n):
    parents,options=MAP[n]
    prefixes=[r for p in parents for r in routes(p)] if parents else [((),())]
    return [(chain+(n,),facts+tuple(opt.split())) for (chain,facts),opt in product(prefixes,options)]


def review(n,sample,records):
    observed={}
    for unit,key,value,ref in records:
        if unit==sample and unit and ref and ref.strip() and type(value) is bool:
            observed.setdefault(key,{}).setdefault(value,set()).add(ref)
    rows=[]
    for chain,facts in routes(n):
        status={}
        for key in facts:
            value=observed.get(key,{})
            status[key]=('冲突' if len(value)>1 else '有记录' if True in value else
                         '反向记录' if False in value else '缺证')
        rows.append(dict(chain=chain,status=status,complete=all(s=='有记录' for s in status.values())))
    return rows


def demo():
    records=[('S1',k,True,'图'+str(i)) for i,k in enumerate('abcefuwxyA',1)]
    records.extend([('S2','d',True,'拆解图11'),('S1','e',False,'复测12')])
    save('claim-gap.json',dict(labels=LABEL,records=records,
         claims={n:review(n,'S1',records) for n in MAP}))


if __name__=='__main__':
    demo()
