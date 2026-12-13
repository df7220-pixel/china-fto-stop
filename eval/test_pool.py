import unittest
from pool_trial import Index,sample,as_of,CUTOFF

class PoolTests(unittest.TestCase):
    docs=[dict(publication_id=p,title='夹具',ipc=['F16M'],publication_date=d)
          for p,d in [('B',CUTOFF),('A','2014-10-10'),('C','2016-01-01')]]

    def test_cutoff_ties_and_no_fill(self):
        idx=Index(as_of(self.docs,CUTOFF))
        self.assertEqual(idx.search('夹具'),['A','B'])
        self.assertEqual(idx.search('苹果'),[])

    def test_abstract_route(self):
        self.assertEqual(Index(self.docs,{'B':'弹簧'}).search('弹簧'),['B'])

    def test_mask_and_deduplicate(self):
        data={p:'夹，具'+'滑块'*50 for p in 'ABC'}
        rows=list(sample(self.docs,data))
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0][2],'滑块'*40)
        self.assertEqual(rows,list(sample(self.docs[::-1],data)))

    def test_short_after_mask(self):
        self.assertFalse(list(sample(self.docs,{'B':'夹具'*60})))

    def test_audit(self):
        from pool_audit import audit
        routes={'title':['A'],'expanded':['B']}
        def run(target):
            return audit(self.docs,{'q':{'target':target}},{'q':routes})['q']
        self.assertEqual(run('A')['hit5'],{'title':True,'expanded':False})
        for target in ['C','absent']:
            self.assertIsNone(run(target)['hit5']['expanded'])
        routes['expanded']=['C']
        with self.assertRaises(ValueError):
            run('A')

if __name__=='__main__':
    unittest.main()
