"""Synthetic minimal pairs. No assumption that the clauses determine infringement."""
import sys
from collections import Counter
from pathlib import Path
from free_patent_search import rank
from semantic_live import Encoder
from quality import save

TRIPLES = [
    ('齿轮','齿条','滑台'), ('电机','转轴','卷筒'), ('推杆','连杆','摇臂'),
    ('手柄','偏心轮','压板'), ('活塞','滑块','导杆'), ('曲柄','摆杆','转盘'),
    ('滚轮','带轮','转子'), ('拉杆','摆臂','夹爪')]
JOINTS = [
    ('支臂','底座'),('转轴','套筒'),('滚轮','支架'),('滑块','导轨'),
    ('连杆','基座'),('套管','芯轴'),('支脚','平台'),('夹臂','固定座')]
TYPES = [('铰接','相对转动','沿轴移动'),('滑动连接','沿轴移动','相对转动')]
# Ideal revolute / prismatic pairs only; spell out constraints to avoid ambiguity.


def cases():
    for i,(u,v,c) in enumerate(TRIPLES):
        for bit,(a,b) in enumerate([(u,v),(v,u)]):
            for form,positive,negative in [
                ('direction',f'{a}驱动{b}',f'{b}驱动{a}'),
                ('passive',f'{b}由{a}驱动',f'{a}由{b}驱动'),
                ('paraphrase',f'{b}的动力来自{a}',f'{a}的动力来自{b}')]:
                yield form,i,bit,f'{a}驱动{b}',positive,negative
            yield 'polarity',i,bit,f'{a}驱动{b}',f'{b}由{a}驱动',f'{a}不驱动{b}'
            yield 'chain',i,bit,f'{a}驱动{b}，{b}驱动{c}',f'{c}由{b}驱动，{b}由{a}驱动',f'{a}驱动{b}，{a}驱动{c}'
            yield 'chain_control',i,bit,f'{a}驱动{b}，{b}驱动{c}',f'{a}驱动{b}，{b}驱动{c}',f'{c}由{a}驱动，{b}由{a}驱动'
            yield 'negative_query',i,bit,f'{a}不驱动{b}',f'{a}不驱动{b}',f'{b}由{a}驱动'
            yield 'mediator',i,bit,f'{a}通过{b}带动{c}',f'{a}驱动{b}，{b}驱动{c}',f'{a}驱动{c}，{c}驱动{b}'
            yield 'passive_flip',i,bit,f'{b}由{a}驱动',f'{a}驱动{b}',f'{b}驱动{a}'
            yield 'polarity_balanced',i,bit,f'{a}不驱动{b}',f'{a}无法驱动{b}',f'{a}驱动{b}'
            yield 'chain_balanced',i,bit,f'{a}通过{b}带动{c}',f'{a}驱动{b}，{b}驱动{c}',f'{a}驱动{b}，{a}驱动{c}'
            yield 'role',i,bit,f'{a}驱动{b}',f'{a}带动{b}',f'{a}驱动{b}的传感器'
    for i,(a,b) in enumerate(JOINTS):
        for bit,(joint,yes,no) in enumerate(TYPES):
            yield 'symmetric',i,bit,f'{a}与{b}{joint}',f'{b}与{a}{joint}',f'{a}与{b}{TYPES[1-bit][0]}'
            yield 'motion',i,bit,f'{a}与{b}仅允许{yes}',f'{b}与{a}允许{yes}，禁止{no}',f'{a}与{b}禁止{yes}，允许{no}'
            yield 'motion_control',i,bit,f'{a}与{b}仅允许{yes}',f'{a}与{b}允许{yes}，禁止{no}',f'{b}与{a}禁止{yes}，允许{no}'
            yield 'motion_balanced',i,bit,f'{a}与{b}仅允许{yes}',f'{a}与{b}允许{yes}，禁止{no}',f'{a}与{b}禁止{yes}，允许{no}'
            yield 'joint',i,bit,f'{a}与{b}仅允许{yes}',f'{a}与{b}{joint}',f'{a}与{b}{TYPES[1-bit][0]}'


def measure(dense=False):
    encoder=Encoder() if dense else None
    rows=[]
    for task,i,bit,q,p,n in cases():
        docs=[dict(publication_id=str(j),title=t) for j,t in enumerate([p,n])]
        scores=rank(docs,q)[1]
        rec=dict(task=task,pair=i,bit=bit,q=q,positive=p,negative=n,bm25=scores[0]-scores[1])
        if dense:
            for key,prefix in [('dense','为这个句子生成表示以用于检索相关文章：'),('plain','')]:
                rec[key]=float(encoder(prefix+q)[0]@(encoder(p)[0]-encoder(n)[0]))
        rows.append(rec)
    return rows


def summary(rows):
    for task in sorted(set(r['task'] for r in rows)):
        group=[r for r in rows if r['task']==task]
        line=[]
        for k in ('bm25','dense','plain','graph'):
            if k not in group[0]:
                continue
            wins=[r for r in group if r[k]>1e-6]
            both=sum(all(r in wins for r in group if r['pair']==i) for i in range(8))
            line.append([k,len(wins),sum(abs(r[k])<=1e-6 for r in group),both])
        print('RESULT',task,line)


if __name__=='__main__':
    rows=measure('--dense' in sys.argv)
    summary(rows)
    save('contrasts.json',rows)
