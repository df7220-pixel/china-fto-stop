import json,unittest
from relations import rank,order,Path

class Ranking(unittest.TestCase):
    def test_tie(self):
        self.assertEqual(rank([('x',['A','B']),('y',['C','D'])]),['A','C','B','D'])

    def test_votes(self):
        self.assertEqual(rank([('x',['A','B']),('y',['C','B'])])[0],'B')
        self.assertEqual(rank([('x',['A','B','B'])]),['A','B'])

    def test_prefixes(self):
        root=Path(__file__).parent
        keys=json.loads((root/'case-key.json').read_text())
        routes=json.loads((root/'relations-input.json').read_text())
        expected={'P42':[(0,0),(9,9),(5,2)],'P83':[(0,0),(0,0),(27,27),(9,6),(10,5),(11,8),(12,6)]}
        for k,r in routes.items():
            t=keys[k]['target']
            def pos(xs):
                return xs.index(t)+1 if t in xs else 0
            self.assertEqual([tuple(pos(fn(r[:i])) for fn in (order,rank)) for i in range(1,len(r)+1)],expected[k])

if __name__=='__main__':
    unittest.main()
