"""2x2 query/candidate voice control with explicit role restatement."""
from itertools import product
from contrast import TRIPLES
from semantic_live import Encoder
from quality import save


def variants(x,y):
    return [x+'驱动'+y,y+'由'+x+'驱动',x+'向'+y+'传递动力',y+'从'+x+'获得动力',
            '输入端为'+x+'，输出端为'+y,'输出端为'+y+'，输入端为'+x]


def run(enc):
    out=[]
    for i,(a,b,_) in enumerate(TRIPLES):
        left,right=variants(a,b),variants(b,a)
        for q,d in product(range(2),range(2,6)):
            for label in ('raw','append','canonical'):
                x,y=left[q],right[q]
                u,v=left[d],right[d]
                if label=='append':
                    x,y=x+'。'+left[4],y+'。'+right[4]
                    u,v=u+'。'+left[4],v+'。'+right[4]
                elif label=='canonical':
                    x,y=left[0],right[0]
                    u,v=left[0],right[0]
                diff=enc(u)[0]-enc(v)[0]
                out.append([i,q,d,label,float(enc(x)[0]@diff),float(-enc(y)[0]@diff)])
    return out


def report(rows):
    for label in ('raw','append','canonical'):
        for same in (True,False):
            pairs=[(x,y) for _,q,d,l,x,y in rows if l==label and (q%2==d%2)==same]
            print('ORDER',label,same,len(pairs),sum(min(x,y)>1e-6 for x,y in pairs),
                  sum(max(x,y)<-1e-6 for x,y in pairs))


if __name__=='__main__':
    rows=run(Encoder())
    report(rows)
    save('order.json',rows)
