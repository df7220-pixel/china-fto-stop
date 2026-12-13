import unittest
from unittest.mock import patch
import discovery as d

class Snapshot(unittest.TestCase):
    def test_merge(self):
        self.assertEqual(d.merge([('a',['A','B','D']),('b',['C','B'])]),['A','C','B','D'])

    @patch('discovery.time.sleep')
    @patch('discovery.document')
    def test_dates(self,fetch,sleep):
        for day,status in [('2015-12-31','ok'),('2016-01-01','late'),('2015-02-29','error')]:
            fetch.return_value=dict(publication_date=day,rows=[dict(label='权项1')])
            self.assertEqual(d.check('fixture')['status'],status)
        fetch.return_value=dict(publication_date='2014-01-02',rows=[])
        self.assertEqual(d.check('fixture')['status'],'empty')

if __name__=='__main__':
    unittest.main()
