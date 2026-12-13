"""Measure shortcut strategies with no model and no access to labels at prediction time."""
from diagnostic import digest,grade,make,LETTERS
from collections import Counter
import sys


def predict(text,rule):
    lines=text.splitlines()
    opts=lines[1:5] if 'A. 记录1' in lines[-1] else lines[-4:]
    opts=[o.split(' ',1)[1] for o in opts]
    if rule=='first':
        return 0
    if rule=='longest':
        return max(range(4),key=lambda k:len(opts[k]))
    if rule=='shortest':
        return min(range(4),key=lambda k:len(opts[k]))
    if rule=='overlap':
        return max(range(4),key=lambda k:len(set(lines[0]) & set(opts[k])))
    raise ValueError(rule)


def controls(seed):
    forms=make(seed)
    for key in ('action','source'):
        assert Counter(r[5] for r in forms if r[3]==key)==dict.fromkeys(LETTERS,8)
    assert len({r[4] for r in forms})==64
    def rows(picks):
        return [dict(hash=digest(r[4]),logits=[int(j==i) for j in range(4)]) for r,i in zip(forms,picks)]
    oracle=rows([LETTERS.index(r[5]) for r in forms])
    assert grade(forms,oracle)==dict(action=32,source=32,stable_action=16,joint=32,strict=8)
    assert grade(forms,rows([0]*64))['stable_action']==0
    for name in ('first','longest','shortest','overlap'):
        print(name,grade(forms,rows([predict(r[4],name) for r in forms])))
    print('adjacent keys',sum(1 for t in set(r[0] for r in forms) for f in [0,1]
        if sum(LETTERS.index(a) for k,_,form,field,_,a in forms if k==t and form==f and field=='action')%2))


if __name__=='__main__':
    controls(int(sys.argv[1]))
