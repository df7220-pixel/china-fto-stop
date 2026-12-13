import json,sys,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'variants/china-fto-lite/scripts'))
from dispatch import schedule
from first import first
from score_four import score

class DispatchTests(unittest.TestCase):
    def test_fallback(self):
        self.assertEqual(schedule('台灯','台灯','无新增'),['台灯'])
        with self.assertRaises(ValueError):
            schedule('台灯','风扇','停止')

    def test_structures(self):
        out=schedule('台灯。支架能旋转，按钮开关。','台灯','灯座 转轴')
        self.assertEqual(out,['灯座 转轴','台灯 支架能旋转 按钮开关','台灯 支架能旋转'])

    def test_replay(self):
        read=lambda f:json.loads((root/'eval'/f).read_text())
        cards=read('four-cards.json')
        products=read('four-products.json')
        data=read('four-results.json')
        for r in data:
            if r['arm'] in ('lite','plus'):
                i=r['i']
                fn=first if r['arm']=='lite' else schedule
                self.assertEqual(fn(cards[i],products[i],r['raw']),[q for q,ids,ms in r['routes']])
        rows=list(score(data,read('four-key.json')))
        self.assertEqual([(r['i'],r['rr'],r['rrf']) for r in rows if r['arm']=='plus' and r['rr']],[(2,6,7),(3,5,2)])

if __name__=='__main__':
    unittest.main()
