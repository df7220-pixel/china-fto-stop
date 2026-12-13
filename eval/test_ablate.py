import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'variants/recall'))
from ablate import expand,fuse

class AblationTest(unittest.TestCase):
    def test_expand(self):
        self.assertEqual(expand([' a  b c','b c','a b c','']),['a b c','b c','a c','a b'])
    def test_duplicate(self):
        self.assertEqual(fuse([['x','x','y'],['z','y']],'rrf'),['y','x','z'])
    def test_round_robin(self):
        self.assertEqual(fuse([[],['x','y'],['z','x','w']]),['x','z','y','w'])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            fuse([], 'other')
if __name__=='__main__':
    unittest.main()
