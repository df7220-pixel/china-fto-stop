import unittest
from premise import ALL, STATES, WIDE, audit, predict, run, signature, targeted, save


class PremiseTests(unittest.TestCase):
    def test_challenges(self):
        rows=run()
        for kind,expected in [('control',0),('missing',8),('reverse',3),('threshold',8)]:
            group=[r for r in rows if r['kind']==kind]
            self.assertEqual(len(group),8)
            self.assertEqual(sum(r['targeted']=='review-conflict' for r in group),expected)
            self.assertTrue(all(r['targeted']==r['wide'] for r in group))
            if kind=='threshold':
                self.assertEqual(sum(r['original']=='review-conflict' for r in group),1)

    def test_provenance(self):
        for i in ALL:
            states=targeted(i)
            def check(roots):
                records=[(roots,s,signature(i,[s])[0]) for s in states]
                return audit(i,{'photo','caption'},records*10,states)
            for roots in (set(),{'photo'},{'scan','caption'},{None}):
                self.assertEqual(check(roots),'review-origin-or-gap')
            self.assertEqual(check({'independent'}),'consistent-on-checks')
            self.assertEqual(audit(i,{'photo'},[({'B'},states[0],None)],states),'review-metadata')
            self.assertEqual(audit(i,{'photo'},[({'B'},states[0],False),({'B'},states[0],True)],states),'review-conflict')

    def test_dense(self):
        misses=[]
        for n in range(1,1200):
            if n in (200,500,800):
                continue
            t=n/100
            pred=predict(tuple(s[2]<=t for s in STATES),ALL)
            def conflict(states):
                return any((s[2]<=t)!=v for s,v in zip(states,signature(pred,states)))
            self.assertEqual(conflict(targeted(pred)),conflict(WIDE))
            if not conflict(WIDE):
                misses.append(n)
        self.assertEqual(misses,[b+k for b in (200,500,800) for k in range(1,50)])
        save('premise-dense.json',dict(total=1196,missed_hundredths=misses))
        print('dense missed',len(misses))


if __name__=='__main__':
    unittest.main()
