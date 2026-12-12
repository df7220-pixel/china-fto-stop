import unittest
from supplement import measure, prefix
from quality import DATA, read
from budget import compare
from semantic_live import classify, relations, tiers
from paired import paths
from budget import pooled


class Contrast(unittest.TestCase):
    def test_reference(self):
        self.assertEqual(classify('2.根据权利要求1所述的部件'), 'ref')
        self.assertEqual(classify('3.一种设备，包括权利要求1所述的部件'), 'check')
        self.assertEqual(classify('4.一种装置，包括弹片'), 'root')

    def test_snapshot(self):
        original=read(DATA/'claim-ranks.json')
        frozen=read(DATA/'semantic-ranks.json')
        for key,v in frozen.items():
            n=len(original[key]['claims'])
            self.assertEqual(sum(v['counts'].values()),sum(x[0] for x in original[key]['claims'].values()))
            for groups in v['modes'].values():
                self.assertEqual(len(groups),12)
                for tiers_ in groups.values():
                    ids=sum(tiers_,[])
                    self.assertEqual(len(ids),len(set(ids)))
                    self.assertTrue(set(ids)<=set(range(n)))
        rows=compare(original,frozen)
        baseline={(c,k):value for c,k,m,value,*_ in rows if m=='first'}
        for c,k,m,value,upper,gained,lost in rows:
            self.assertEqual(value,baseline[c,k]+gained-lost)
            self.assertLessEqual(value,upper)
            self.assertLessEqual(upper,64)

    def test_supplement(self):
        self.assertIsNone(prefix([[1,2]],1))
        self.assertEqual(prefix([[1,2],[3]],2,[1]),[2,3])
        results=measure()
        for c,name,n,head,deep,alt,gain,loss in results:
            self.assertEqual(alt-deep,gain-loss)
            self.assertLessEqual(head+alt,n)
        self.assertIn(['W01','rel',64,26,13,22,11,2],results)
        self.assertIn(['S01','vecrel',64,43,2,12,10,0],results)

    def test_clause(self):
        self.assertIn('支臂 连接 底座',list(relations('支臂连接底座，夹持。')))

    def test_tie(self):
        groups = {f+str(i): [[0],[1,2]] for f in 'ABC' for i in range(1,5)}
        self.assertFalse(paths(groups,1,2))
        self.assertEqual(len(paths(groups,1,3)),64)
        self.assertEqual(pooled(groups,['A1','B1','C1'],1,2),(False,True))
        self.assertEqual(pooled(groups,['A1','B1','C1'],9,2),(False,False))

    def test_budget(self):
        a={'A1':[[0],[1],[2],[3],[4],[5],[6]]}
        b={'A1':[[6],[5],[4],[3],[2],[1],[0]]}
        self.assertEqual([i for i in range(7) if pooled(b,['A1'],i,5,a)[0]], [0,1,2,5,6])
        self.assertEqual(tiers({0:.01,1:.01}),[[0,1]])


if __name__ == '__main__':
    unittest.main()
