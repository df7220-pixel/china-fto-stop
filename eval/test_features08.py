import unittest
from features08 import lookup,requests081,plan,web,validate
class Tests(unittest.TestCase):
    def test_batch(self):
        self.assertEqual(len(plan),15)
        for row in plan:
            batch=requests081(row['card'],row['features'])
            self.assertEqual(len(batch),3)
            for b in batch:
                validate('P081',b)
                self.assertNotIn('keywords',b)
    def test_protection(self):
        rows,order=lookup('full',['part','part'],{'full':['A','B','C'],'part':['D','A']}.get)
        self.assertEqual(order,['A','B','C','D'])
        self.assertEqual(len(rows),2)
    def test_unavailable(self):
        with self.assertRaises(ValueError):lookup('whole',['unit'],lambda k:None)
    def test_alignment(self):
        for row,snap in zip(plan,web):
            d=dict(zip([row['card']]+row['features'],snap))
            self.assertEqual(lookup(row['card'],row['features'],d.get)[0],snap[:3])
if __name__=='__main__':unittest.main()
