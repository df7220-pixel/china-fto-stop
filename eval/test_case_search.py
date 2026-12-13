import unittest,json
from case_search import reject,ROOT,plan,Reader
from patent_reader import catalog,offline,as_of
from tempfile import TemporaryDirectory
from pathlib import Path


class Tests(unittest.TestCase):
    def test_isolation(self):
        docs=catalog()
        self.assertEqual(len(docs),47)
        for d in docs:
            d['claims']=[dict(label='权项1',text='示例 CN1234567B：设备。')]
        r=Reader(docs)
        with self.assertRaises(ValueError):
            r.read('D1')
        for bad in ['CN1234567B','法院','判决','ZL12345678','']:
            with self.assertRaises(ValueError):
                r.search(bad)
        calls=[]
        def ask(q):
            calls.append(q)
            return '雨刮器 刮水器'
        runs=plan(r,'雨刷',ask)
        self.assertEqual(len(calls),2)
        self.assertEqual(runs[1]['rejected'],'no-new-tokens')
        self.assertEqual(runs[1]['ranking'],[])
        self.assertEqual(reject('夹持器'*6,set()),'degenerate')
        self.assertEqual(reject('无新增',set()),'no-query')
        self.assertEqual(len(runs[0]['read']),3)
        self.assertNotIn('1234567',calls[1])
        self.assertNotIn('示例',calls[0])
        self.assertIn('示例',calls[1])
        for d in docs:
            self.assertNotIn(d['publication_id'],calls[1])

    def test_offline(self):
        with TemporaryDirectory() as folder:
            path=Path(folder)/'sample.jsonl'
            d=dict(publication_id='CN1234567U',title='夹子',source='模拟',country='CN',
                   patent_type='utility_model',source_ref='本地档案',
                   claims=[dict(number='1',locator='P3',text='活动支臂与底座铰接')])
            path.write_text(json.dumps(d))
            reader=Reader(offline(path))
            h=reader.search('支臂')[0]['handle']
            self.assertEqual(reader.read(h)['rows'][0]['locator'],'P3')
            with self.assertRaises(ValueError):
                reader.read(h,2)
            d['claims']*=2
            path.write_text(json.dumps(d))
            with self.assertRaises(ValueError):
                offline(path)

    def test_context_budget(self):
        docs=catalog()
        for d in docs:
            d['claims']=[dict(label='权项1',text='◇'*150)]
        for width in (3,5):
            calls=[]
            def ask(q):
                calls.append(q)
                return '刮水器'
            rows=plan(Reader(docs),'雨刷',ask,width)
            self.assertEqual(len(rows[0]['read']),width)
            self.assertEqual(calls[1].count('◇'),300)
        with self.assertRaises(ValueError):
            plan(Reader(docs),'雨刷',ask,4)

    def test_cutoff(self):
        records=[dict(publication_date=d) for d in ('2015-12-30','2015-12-31','2016-01-01')]
        self.assertEqual(as_of(records,'2015-12-31'),records[:2])
        for bad in (None,'20151231','2015-02-29',''):
            with self.assertRaises(ValueError):
                as_of([dict(publication_date=bad,filing_date='2000-01-01')],'2015-12-31')

    def test_cards(self):
        for text in json.loads((ROOT/'eval/products.json').read_text()).values():
            self.assertNotRegex(text,r'\d{4}|法院|判决|涉案|专利|权利要求|原告|被告|https?')


if __name__=='__main__':
    unittest.main()
