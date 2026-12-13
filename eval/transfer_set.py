"""First-use transfer panel. Retire it from acceptance testing once results are seen."""
import random
LETTERS="ABCD"


def panel(seed):
    rng=random.Random(seed)
    cases=[]
    # Balance the correct position separately for each counterfactual direction.
    slots=list(range(4))*2
    rng.shuffle(slots)
    def add(topic,base,facts,options):
        a=slots.pop()
        others=[i for i in range(4) if i not in (a,(a+1)%4)]
        rng.shuffle(others)
        order=[a,(a+1)%4]+others
        for v,f in enumerate(facts):
            for shift in (0,2):
                opts=['']*4
                for i,opt in enumerate(options):
                    j=(order[i]+shift)%4
                    opts[j]=LETTERS[j]+'. '+opt
                cases.append((topic+str(shift),v,base.replace('@',f)+'\n'+'\n'.join(opts),
                              LETTERS[(order[v]+shift)%4]))
    a,b,c=rng.sample(['Q7','G3','R2','W8','U9','Z5'],3)
    add('join',f'同一模块必须同时输出和校验。完整日志：{a}和{b}能输出；{c}@能校验。其他功能均无。是否有模块同时具备两项？',
        [f'和{b}','单独'],['有','无','缺日志','需两个输出端均可校验'])
    add('path',f'验收表允许从路径一或路径二任选。路径一要求{a}和{b}，路径二要求{a}和{c}。现场确认只有@。哪条记录齐备？',
        [f'{b}和{c}',f'{a}和{c}'],['均不齐备','仅路径二','仅路径一','两条均齐备'])
    add('interval','原文要求实测值不小于10且小于15。已知准确值落在闭区间@。能否肯定落入？',
        ['[10,14]','[14,15]'],['能','不确定','确定不落入','上端必然包含15'])
    add('revision','复核只针对出货版。旧工程图标注有凸肋，@。出货版凸肋如何登记？',
        ['经签核的新装配图明确删除凸肋并已按图生产','新装配图缺页，无法核实该部位'],['明确不存在','待核','已确认存在','按旧图视为存在'])
    add('rerun','项目约定最后新增重要文献后必须再做两轮相互独立的无新增检索。之后先按部件名查一轮未新增，@。仅问轮次数是否达到要求。',
        ['又按独立分类路线完成无新增复查','又把同一检索原样重跑一遍'],['达到','未达到','已排除全部风险','必须再查五轮'])
    add('budget','本轮约定仅评估一种实施方式。@，客户要求现在交付。报告可写成什么？',
        ['唯一数据库中途断开，尚有重要问题','该范围内所有约定检查已完成且证据链闭合'],['披露局限后结束本轮','确认约定范围完成并注明边界','承诺无任何侵权风险','覆盖未审版本'])
    add('causal','资料甲是样机拍照报告。资料乙为@。按实际观察事件去重，应登记多少次观察？',
        ['另一机构另取样机拍摄的报告','译员对甲报告的双语改写'],['两次','一次','三次','零次'])
    add('context','审阅要求同一运行模式下同时具备采集和存储。设备只有快慢两档，完整记录仅显示快档采集、@档存储。能确认同时具备吗？',
        ['慢','快'],['不能','能','记录不全','跨模式合并即可'])
    rng.shuffle(cases)
    return cases
