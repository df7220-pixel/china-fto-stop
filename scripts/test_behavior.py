"""Regression controls for idealized response, errors and distractors."""
import unittest
from behavior import run, STATES, signature
from name_bias import measure
from quality import DATA, read
from state_design import designs, masks, stress
from threshold_probe import report, nearby


class BehaviorTests(unittest.TestCase):
    def test_baseline(self):
        frozen=read(DATA/'behavior.json')
        self.assertEqual(len(frozen),128)
        for old,new in zip(frozen,run()):
            self.assertEqual({k:old[k] for k in new},new)

    def test_bias(self):
        rows=measure(read(DATA/'name-vectors.json'))
        self.assertEqual(sum(r[1] for r in rows),4096)
        self.assertEqual(rows[1],[1,224,0,143,0,159,27,152])
        self.assertEqual(rows[-1],[7,32,13,22,0,0,3,4])

    def test_design(self):
        rows=designs(masks())
        self.assertEqual(sum(sum(r['counts'].values()) for r in rows),65535)
        self.assertEqual([next(r['size'] for r in rows if r['distance']>=d)
                          for d in range(1,5)],[3,6,9,15])
        self.assertEqual(rows[2]['counts'][1],1)
        self.assertEqual(stress(rows[2]['example'])['exact_wrong'],24)
        self.assertEqual(stress(rows[5]['example'])['exact_reject'],48)
        self.assertEqual(stress(rows[8]['example'])['correct'],72)

    def test_unseen(self):
        data=report()
        self.assertEqual(sum(bool(r['initial']) for r in data[:8]),7)
        for r in data:
            for step in r['refinement']:
                lo,hi=step['interval']
                self.assertTrue(lo<=r['value']<hi)
        self.assertEqual(nearby()[-1],[.001,6,5,5,5,5,0])

    def test_counterexample(self):
        self.assertEqual(signature(3,STATES),tuple(x[2]<=2.5 for x in STATES))
        self.assertNotEqual(signature(3,[(True,1,2.25)]),(True,))


if __name__=='__main__':
    unittest.main()
