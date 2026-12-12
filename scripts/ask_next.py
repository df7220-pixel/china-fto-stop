"""Interactive simulator for the eight synthetic one-axis models. Not a legal decision."""
import argparse
from active_probe import COST,ALL,GOALS,OBS,planner
from behavior import STATES,A
from one_error import choose,FULL,QUESTIONS,step
from guarded_probe import policy,advance


def recommend(mode,goal,answers):
    if mode=='cost':
        solve=planner(COST,GOALS[goal],'optimal')
    elif goal!='identity':
        raise ValueError('correction policies require identity')
    c,u,v,r=FULL,0,0,QUESTIONS
    path=[]
    while True:
        pool=tuple(i for i in ALL if (c|u|v)&(1<<i))
        if mode=='cost':
            j=solve(pool)[1]
            if j is None:
                j=-1
        elif mode=='one':
            j=choose(c,u,r,7-len(path))
        else:
            j=policy(c,u,v,r,10-len(path))
        if j is None:
            raise ValueError('no valid policy')
        if j<0:
            if len(path)!=len(answers):
                raise ValueError('extra answers after stopping')
            return dict(status='review' if j==-2 else 'conditional',pool=pool,path=path,
                        values=sorted({GOALS[goal][i] for i in pool}) if j==-1 else [])
        if len(path)==len(answers):
            return dict(status='ask',pool=pool,path=path,next=j,state=STATES[j])
        bit=answers[len(path)]
        if bit not in '01':
            raise ValueError('unknown observation: review evidence, never guess 0')
        if mode=='guard':
            c,u,v=advance(c,u,v,j,bit=='1')
        elif mode=='one':
            c,u=step(c,u,j,bit=='1')
        else:
            c=sum(1<<i for i in pool if OBS[i][j]==int(bit))
        path.append(j)
        r^=1<<j


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mode',choices=('cost','one','guard'),default='cost')
    p.add_argument('--goal',choices=GOALS,default='identity')
    p.add_argument('--answers',default='')
    p.add_argument('--interactive',action='store_true')
    a=p.parse_args()
    print('合成模型演示。只用已有的模拟观察值，无法判断时停止并复核。')
    print('请先独立核对视角和正向标记。整体反标无法靠追加提问纠正。')
    while True:
        result=recommend(a.mode,a.goal,a.answers)
        print('已问',result['path'],'相容编号',result['pool'])
        if result['status']=='review':
            print('拒绝分类：与至多一次误读的假设冲突，请复核来源。')
            break
        if result['status']=='conditional':
            print('仅在已知库与误差假设内成立，目标值',result['values'])
            break
        aligned,direction,load=result['state']
        print('下一问',result['next'],'对齐' if aligned else '未对齐',
              '正向' if direction>0 else '逆向',load,'N·m，是否受阻？')
        for b in (0,1):
            print('预测'+('受阻' if b else '放行'),[str(i)+' '+A[i][0] for i in result['pool'] if OBS[i][result['next']]==b])
        if not a.interactive:
            break
        ans=input('1 受阻，0 放行，其他输入结束复核 > ').strip()
        if ans not in ('1','0'):
            break
        a.answers+=ans
