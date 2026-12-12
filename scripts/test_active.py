import unittest
import active_probe as active
import one_error, challenge_active, guarded_probe
from ask_next import recommend


class EvidenceTests(unittest.TestCase):
    def test_cost(self):
        rows=active.run()
        self.assertEqual(len(rows),127)
        self.assertTrue(all(full>=early>=best and ratio>=best for _,full,early,best,ratio in rows))
        self.assertEqual(sum(r[2]>r[3] for r in rows),115)
        self.assertEqual(recommend('cost','indexed','011')['values'],[1])
        with self.assertRaises(ValueError):
            recommend('cost','indexed','?')
        with self.assertRaises(ValueError):
            recommend('cost','indexed','0110')

    def test_errors(self):
        depth,runs=one_error.run()
        self.assertEqual((depth,len(runs)),(7,45))
        double,novel,missing=challenge_active.run()
        self.assertEqual(sum(i!=p and e>1 for i,f,p,n,e in double),113)
        self.assertEqual(sum(e==0 for t,p,n,e in novel),7)
        self.assertEqual(sum(i!=p and bool(diff) for i,p,path,diff in missing),8)
        depth,groups=guarded_probe.run()
        self.assertEqual((depth,list(map(len,groups))),(10,[8,70,281]))
        for group in groups:
            for i,flips,pred,path in group:
                bits=''.join(str(int(bool(active.OBS[i][j])^(k in flips))) for k,j in enumerate(path))
                result=recommend('guard','identity',bits)
                self.assertEqual(result['path'],path)
                self.assertEqual(result['status'],'review' if pred is None else 'conditional')
                self.assertEqual(result['values'],[] if pred is None else [i])

    def test_reversed_labels(self):
        for i in (1,2):
            reversed_bits=[active.OBS[i][j^4] for j in range(16)]
            self.assertEqual(tuple(reversed_bits),tuple(active.OBS[3-i]))
            self.assertEqual(guarded_probe.decode_safe(reversed_bits,10)[0],3-i)


if __name__=='__main__':
    unittest.main()
