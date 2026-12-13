import unittest
from itertools import product
from claim_gap import LABEL,MAP,review,routes,demo


def evidence(keys):
    return [('S1',k,True,'E-'+k) for k in keys]


def complete(n,records):
    return any(r['complete'] for r in review(n,'S1',records))


class ClaimTests(unittest.TestCase):
    def test_removal(self):
        count=0
        for n in MAP:
            for j,(_,keys) in enumerate(routes(n)):
                self.assertTrue(complete(n,evidence(keys)))
                for k in keys:
                    rest=evidence(set(keys)-{k})
                    for extra,expected in [
                        ([], '缺证'),([('S2',k,True,'B')],'缺证'),
                        ([('S1',k,True,' ')],'缺证'),([('S1',k,None,'C')],'缺证'),
                        ([('S1',k,False,'D')],'反向记录'),
                        (evidence(k)*10+[('S1',k,False,'D')],'冲突')]:
                        row=review(n,'S1',rest+extra)[j]
                        self.assertFalse(row['complete'])
                        self.assertEqual(row['status'][k],expected)
                        count+=1
        print('route mutations',count)

    def test_reference(self):
        self.assertEqual([len(routes(i)) for i in (12,13,14)],[2,4,8])
        self.assertEqual({c for c,_ in routes(14)},{(1,10,12,13,14),(1,7,11,12,13,14)})
        self.assertEqual(set(LABEL),{k for n in MAP for _,keys in routes(n) for k in keys})
        # Independent Boolean oracle. Preserve both chains even if one subsumes the other.
        for bits in product((False,True),repeat=12):
            a,n,u,v,w,x,y,z,A,B,C,d=bits
            keys='bce'+''.join(k for k,b in zip('anuvwxyzABCd',bits) if b)
            base=a and d
            ten=base and u
            eleven=ten and n and v
            twelve=(ten or eleven) and w and x
            thirteen=twelve and y and (z or A)
            for i,truth in enumerate((ten,eleven,twelve,thirteen,thirteen and (B or C)),10):
                self.assertEqual(complete(i,evidence(keys)),truth,(i,keys))

    def test_split(self):
        one=evidence('abcdeuwx')
        two=[('S2',k,True,'D') for k in 'yA']
        self.assertFalse(complete(13,one+two))
        self.assertTrue(complete(13,one+evidence('yA')))
        self.assertFalse(complete(11,one+evidence('n')))


if __name__=='__main__':
    demo()
    unittest.main()
