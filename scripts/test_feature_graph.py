import unittest
from itertools import product
from feature_graph import TYPES,EDGES,PATHS,fixture,review,demo,hinge_trials,summarize


class GraphTests(unittest.TestCase):
    def setUp(self):
        self.a={k:[k] for k in TYPES}

    def test_truth_table(self):
        # Independently specify expected completeness, including both alternatives.
        for group,keys,oracle in [
            ('拍摄',['10','12','13a','13b'],lambda a,b,c,d:a and b and (c or d)),
            ('铰链',['8a','8b'],lambda a,b:a and b),
            ('凸痕',['9a','9b'],lambda a,b:a and b)]:
            for values in product(range(4),repeat=len(keys)):
                rows=[]
                for k,v in zip(keys,values):
                    if v&1:
                        rows+=fixture([k])
                    if v&2:
                        rows.append(('S1',EDGES[k],False,'N'))
                paths=review(group,'S1',self.a,rows)
                self.assertEqual(any(p['complete'] for p in paths),oracle(*(v==1 for v in values)))
                for path in paths:
                    for k,c in path['cells'].items():
                        self.assertEqual(c['state'],['缺证','支持','反向','冲突'][values[keys.index(k)]])

    def test_reverse(self):
        for k,(a,p,b) in EDGES.items():
            group=next(g for g,paths in PATHS.items() if any(k in path for path in paths))
            def state(edge):
                paths=review(group,'S1',self.a,[('S1',edge,True,'R')])
                return next(r['cells'][k]['state'] for r in paths if k in r['cells'])
            expected='支持' if k in ('10','13a','13b') else '反向' if k=='8a' else '缺证'
            self.assertEqual(state((b,p,a)),expected)
            if k=='8a':
                self.assertEqual(state((b,'上方',a)),'支持')
            if k in ('12','8b'):
                self.assertEqual(state((b,'设有',a)),'支持')

    def test_identity(self):
        # Both relations exist separately, attached to different hinges.
        self.a['铰链']=['H1','H2']
        for h1,h2 in product(['H1','H2'],repeat=2):
            rows=[('S1',(h1,'下方','自由端'),True,'A'),('S1',('锁','位于',h2),True,'B')]
            paths=review('铰链','S1',self.a,rows)
            self.assertEqual(any(x['complete'] for x in paths),h1==h2)

    def test_ambiguity(self):
        trials=hinge_trials()
        self.assertEqual(len(trials),55)
        self.assertEqual(sum(t['flat'] and t['position']!=t['lock'] for t in trials),40)
        for t in trials:
            same=t['position']==t['lock']
            self.assertEqual(t['possible'],same)
            self.assertEqual(t['status'],'未找到记录齐备的路径' if not same else
                             '需确认部件身份' if t['count']>1 else '各映射均有记录齐备的路径')
        self.assertEqual(summarize([]),'缺少可用部件映射')

    def test_sources(self):
        for bad in [('S2',EDGES['9b'],True,'E'),('S1',EDGES['9b'],None,'E'),('S1',EDGES['9b'],True,' ')]:
            result=review('凸痕','S1',self.a,fixture(['9a'])*10+[bad])[0]
            self.assertEqual(result['cells']['9b']['state'],'缺证')
            self.assertEqual(result['cells']['9a']['support'],['E-9a'])
        self.a['夹面']=['台面']
        self.assertEqual(review('凸痕','S1',self.a,fixture(['9a'])),[])


if __name__=='__main__':
    demo()
    unittest.main()
