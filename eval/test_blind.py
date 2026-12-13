import unittest
from collections import Counter
from blind import choose,score,make,LETTERS
from transfer_set import panel


class Controls(unittest.TestCase):
    def test_logits(self):
        self.assertEqual(choose([0,-1,2,1]),2)
        for v in ([0]*4,[1,1,0,0],[1,2,3,float('nan')]):
            with self.assertRaises(ValueError):
                choose(v)

    def test_many_forms(self):
        for seed in range(100):
            for build,n in [(make,24),(panel,32)]:
                cases=build(seed)
                self.assertEqual(len(set(c[2] for c in cases)),n)
                self.assertEqual(score(cases,[c[3] for c in cases])['both'],n//2)
                for letter in LETTERS:
                    self.assertEqual(score(cases,[letter]*n)['both'],0)
                self.assertEqual(score(cases,['?']*n)['invalid'],n)
                with self.assertRaises(ValueError):
                    score(cases,['A']*(n-1))
            self.assertEqual(Counter(c[3] for c in cases),Counter(dict.fromkeys(LETTERS,8)))
            for family,i,q,ans in cases:
                other=next(c for c in cases if c[0][:-1]==family[:-1] and c[1]==i and c[0]!=family)
                self.assertNotEqual(ans,other[3])
                def correct(prompt,key):
                    return prompt.splitlines()[1+LETTERS.index(key)][3:]
                self.assertEqual(correct(q,ans),correct(other[2],other[3]))


if __name__=='__main__':
    unittest.main()
