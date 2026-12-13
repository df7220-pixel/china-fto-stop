import sys,unittest,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'variants/china-fto-lite/scripts'))
from first import first

class FirstPass(unittest.TestCase):
    def test_no_stop(self):
        for raw in ('','无新增','停止检索','无需检索','CN123456789B'):
            self.assertEqual(first('桌灯可转动','桌灯',raw),['桌灯'])

    def test_anchor(self):
        self.assertEqual(first('桌灯可转动','桌灯','底座\n底座\n桌灯 旋转'),['桌灯 底座','桌灯 旋转'])

    def test_no_invention(self):
        with self.assertRaises(ValueError):
            first('桌灯可转动','电机','横轴')

    def test_budget(self):
        self.assertEqual(len(first('桌灯','桌灯','一\n二\n三\n四')),3)

    def test_replay(self):
        read=lambda f:json.loads((root/'eval'/f).read_text())
        cards=read('unseen-cards.json')
        anchors=read('trio-products.json')
        for r in read('trio-results.json'):
            if r['arm']=='lite':
                i=r['i']
                self.assertEqual(first(cards[i],anchors[i],r['raw']),[x[0] for x in r['routes']])

if __name__=='__main__':
    unittest.main()
