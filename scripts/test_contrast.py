import unittest
from collections import Counter
from contrast import measure
from constraint_probe import decide,parse
from check_crossed import analyze
from quality import read, DATA
from transfer import run


class Controls(unittest.TestCase):
    def test_direction_and_scope(self):
        self.assertEqual(parse('电机驱动齿轮'),parse('齿轮由电机驱动'))
        self.assertNotEqual(parse('齿轮驱动电机'),parse('电机驱动齿轮'))
        self.assertEqual(parse('夹臂与底座铰接'),parse('底座与夹臂铰接'))
        self.assertNotEqual(parse('夹臂与底座滑动连接'),parse('底座与夹臂铰接'))
        self.assertNotEqual(parse('转轴不驱动齿轮'),parse('转轴驱动齿轮'))
        self.assertIsNone(parse('转轴无法驱动齿轮'))

    def test_probes(self):
        rows=measure()
        refs=read(DATA/'contrasts.json')
        self.assertEqual(len(rows),272)
        self.assertEqual(len(rows),len(refs))
        scores=Counter()
        for row,(task,i,b,bm,dense,plain) in zip(rows,refs):
            self.assertEqual((row['task'],row['pair'],row['bit']),(task,i,b))
            self.assertAlmostEqual(row['bm25'],bm)
            scores[decide(*(parse(row[k]) for k in ('q','positive','negative')))]+=1
        self.assertEqual(scores,Counter({1:240,0:32}))

    def test_paired(self):
        r=analyze(read(DATA/'crossed.json'))
        self.assertIn(['direction','part',0,53,10,20,0],r)
        self.assertIn(['direction','symbol',0,45,2,16,0],r)
        self.assertIn(['negative','part',0,96,48,48,0],r)

    def test_order(self):
        rows=read(DATA/'order.json')
        self.assertEqual(len(rows),192)
        def both(label,same):
            return sum(min(x,y)>1e-6 for i,q,d,l,x,y in rows if l==label and (q%2==d%2)==same)
        self.assertEqual([both(l,s) for l in ('raw','append','canonical') for s in (True,False)],
                         [10,0,15,6,32,32])

    def test_case_transfer(self):
        results=run()
        self.assertEqual(len(results),9)
        for k,case,mode,train,first,hit,added,lost,best in results:
            self.assertEqual(first+added-lost,hit)
            self.assertLessEqual(hit,best)


if __name__=='__main__':
    unittest.main()
