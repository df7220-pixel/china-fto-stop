"""Deterministic expansions for search only; never assert aliases as product facts."""
import re
from dispatch import schedule
GROUPS="""盖子 封盖 上盖 盖体
壳体 外壳 壳体 外罩
按钮 按键 操作件
弹簧 弹性件 弹性元件
夹住 夹持 夹紧
移动 滑动 位移
转动 旋转 转动
支撑 支承 支架
孔洞 通孔 开口
插入 插接 嵌入
卡住 卡合 锁止
固定 紧固 定位
挡住 阻挡 限位
连接 联接 连接件
管子 管道 管体
马达 电机 驱动机构
齿轮 齿轮组 传动件
弯曲 弯折 弯部
板子 板体 板件
套管 套筒 管套
检测 感测 传感器
信号 指令 信息
开关 通断 控制
密封 防漏 密闭
加热 发热 热源
冷却 散热 降温
充电 供电 电源
屏幕 显示屏 显示装置
无线 通信 网络
手机 移动终端 移动设备
发送 传输 传送
接收 获取 采集
存储 保存 记录
调节 调整 调控
带动 驱动 传动
折叠 收折 折合
分离 脱离 分开
支架 固定架 安装架
安装 装配 设置
底部 底座 下部
滑槽 导槽 导轨"""
REL=[('卡|扣|锁|止|挡','限位','相互卡合'),('转|铰|翻|摆','转动连接','枢接'),('滑|推|拉|移|伸缩','相对移动','滑动配合'),('驱动|带动|传动|电机','传动连接','驱动机构'),('抵|压|顶|贴','抵接','接触配合'),('穿|插|套|嵌','插接','套设'),('弹|复位','弹性连接','复位机构'),('固定|装|连接|设有','固定连接','设置于'),('接收|发送|信号|控制','信号传输','控制单元'),('检测|测量|识别','检测模块','信号采集'),('流|管|排出','连通','通道')]
def evidence(card):
    # Avoid extracting physical links from electrical quantities and software nouns.
    clauses=re.split('[，。；！？,;]',card)
    positive='，'.join(c for c in clauses if not re.search('未提供|尚不|不明|没有|未披露|未公开|未知',c))
    return re.sub('存储卡|内存卡|显卡|银行卡|发电机|电压|电流|插座|无线连接|移动终端|转换|转码|传输流|数据流|导入|输入|客户端|软件|装置|设备|结构|半导体|管理|弹窗|套件|包装',' ',positive)

def expand(card,product,raw,mode,*,frozen=False):
    defaults=schedule(card,product,raw)
    if mode not in ('terms','relation'):
        raise ValueError(mode)
    seed=raw or product
    tokens=[w for w in raw.split() if w!=product and w in card and 1<len(w)<=9]
    groups=[list(dict.fromkeys(g.split())) for g in GROUPS.splitlines()]
    facts=card if frozen else evidence(card)
    found=[g for g in groups if any(w in facts for w in g)]
    if not frozen:
        tokens=[w for w in tokens if w in facts]
    out=[seed]
    def add(words):
        q=' '.join(dict.fromkeys([product]+words))
        if q.replace(' ','') not in [x.replace(' ','') for x in out]:
            out.append(q)
    if mode=='terms':
        if not frozen and not found:
            return defaults
        aliases=[[w for w in g if w not in card] for g in found]
        for j in range(2):
            add(tokens[:2]+[g[j%len(g)] for g in aliases if g][:3] if j==0 else [g[-1] for g in aliases if g][:4])
    else:
        links=[r for r in REL if re.search(r[0],facts)]
        if not frozen and not links:
            return defaults
        nouns=[w for w in tokens if not any(re.search(r[0],w) for r in links)]
        for j in (1,2):
            add((nouns or tokens)[:3 if j==1 else 1]+[r[j] for r in links[:2]])
    for q in defaults+[product,card]:
        if q not in out:
            out.append(q)
    return out[:3]
