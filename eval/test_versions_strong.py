import sys,unittest
from pathlib import Path
from unittest.mock import patch
from bs4 import BeautifulSoup
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'variants/recall'))
import versions as v

class VersionTest(unittest.TestCase):
    def test_metadata(self):
        d=BeautifulSoup('<dd itemprop="directAssociations"><a href="/patent/CN100544183C/en"></a></dd><a href="/patent/CN1819436B/en"></a>','html.parser')
        self.assertEqual(v.related(d),['CN100544183C'])
    def test_numbers(self):
        self.assertTrue(v.same_application('00806175','008061750'))
        self.assertFalse(v.same_application('200880108740X','2008801087401'))
        with self.assertRaises(ValueError):
            v.same_application('123','123')
    def test_guards(self):
        a,b='CN1819436A','CN100544183C'
        for num,rev,claims,expect in [('2006100653361',[a],True,b),('2006100653361',[],True,None),('2006100653371',[a],True,None),('2006100653361',[a],False,None)]:
            with patch.object(v,'page',side_effect=[('200610065336',[b],True),(num,rev,claims)]):
                self.assertEqual(v.grant(a),expect)
if __name__=='__main__':
    unittest.main()
