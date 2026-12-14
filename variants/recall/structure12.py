"""Lexical, auditable component/relation hypotheses. Never infer claim coverage."""
import re,math
from collections import Counter,defaultdict

GROUPS={
 '接合':'连接 联接 相连 接合 耦合',
 '固定':'固定连接 固接 固定 焊接 紧固',
 '装配':'设置于 设置在 安装于 安装在 安装 设有 设置 配置',
 '位置':'位于 处于 布置于',
 '旋转':'转动连接 铰接 枢接 旋转 转动',
 '滑移':'滑动连接 滑动 移动',
 '传动':'驱动 带动 推动 传动',
 '接触':'抵接 接触 贴合 抵靠',
 '夹持':'夹持 夹紧 压紧',
 '嵌套':'套设 套接 插入 嵌入 穿过',
 '连通':'连通 导通 相通',
 '控制':'控制 调节 调整',
 '检测':'监测 检测 采集 获取 测量',
 '传送':'发送 传输 传递 输出 输入 接收',
 '支撑':'支撑 支承 承载'}
MAP={w:k for k,v in GROUPS.items() for w in v.split()}
VERB=re.compile('|'.join(sorted(MAP,key=len,reverse=True)))
SYM={'接合','接触','连通'}
def node(s,left):
    s=re.sub('所述|上述|该|分别|相互|之间|能够|用于|进行|可拆卸地','',s)
    parts=re.split('包括|通过|以及|其中|并且|从而|使得|[和与将把由对向在并及或]',s)
    s=(parts[-1] if left else parts[0]).strip('的了着于有地')
    s=re.sub(r'[^一-龥a-zA-Z0-9]','',s)
    s=s[-6:] if left else s[:6]
    return s if len(s)>=2 else ''

def edges(text):
    for clause in re.split('[，。；：、,;:！？]',text):
        hits=list(VERB.finditer(clause))
        for i,m in enumerate(hits):
            before=clause[hits[i-1].end() if i else 0:m.start()]
            after=clause[m.end():hits[i+1].start() if i+1<len(hits) else None]
            if re.search('不|未|禁止|避免',before[-4:]):continue
            rel=MAP[m.group()]
            a,b=node(before,True),node(after,False)
            pair=re.split('[与和]',before)
            if len(pair)==2 and not b and rel in SYM|{'固定','旋转','滑移'}:
                a,b=node(pair[0],True),node(pair[1],True)
            if a or b:yield a,rel,b

def features(text):
    out={k:set() for k in ('names','relations','bound','abstract')}
    links=defaultdict(set)
    for a,r,b in edges(text):
        out['relations'].add(r)
        for side,s in enumerate((a,b)):
            if not s:continue
            role='*' if r in SYM else str(side)
            for j in range(len(s)-1):
                g=s[j:j+2]
                out['names'].add(g)
                out['bound'].add((role,r,g))
        if a and b:
            if r in SYM:a,b=sorted((a,b))
            out['bound'].add(('pair',r,a[-2:],b[:2]))
            links[a].add((r,'*' if r in SYM else 'out'))
            links[b].add((r,'*' if r in SYM else 'in'))
            out['abstract'].add((r,))
    for roles in links.values():
        out['abstract'].update((u,v) for u in roles for v in roles if u<v)
    out['generic']={m.group(1) for m in re.finditer(r'(?=([一-龥a-zA-Z0-9]{2}))',text)}
    return out

class Index:
    """Binary TF-IDF inverted lists, scored separately for each channel."""
    def __init__(self,docs):
        self.n=len(docs)
        self.post=defaultdict(list)
        for i,text in enumerate(docs):
            for k,tokens in features(text).items():
                for t in tokens:self.post[k,t].append(i)
        self.weights={key:(1+math.log((self.n+1)/(1+len(rows))))**2 for key,rows in self.post.items()}
        self.norm=Counter()
        for key,rows in self.post.items():
            for i in rows:self.norm[key[0],i]+=self.weights[key]
    def scores(self,f):
        import numpy as np
        result={}
        for k,tokens in f.items():
            v=np.zeros(self.n)
            norm=sum(self.weights.get((k,t),0) for t in tokens)
            for t in sorted(tokens,key=str):
                rows=self.post.get((k,t),[])
                if rows:v[rows]+=self.weights[k,t]
            for i in np.flatnonzero(v):v[i]/=math.sqrt(norm*self.norm[k,int(i)])
            result[k]=v
        return result
