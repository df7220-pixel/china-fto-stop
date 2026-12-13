import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'variants/china-fto-lite/scripts'))
from semantic import expand

class Semantic(unittest.TestCase):
    def test_exclusions(self):
        for name,card,bad in [
            ('相机','相机用存储卡导入照片','限位|套设|卡合'),
            ('发电机','发电机输出电压与电流','传动连接|抵接|马达|连通'),
            ('插座','智能插座采用无线连接','插接|套设|固定连接'),
            ('钢板','钢板尚未提供检测结果','检测模块|传感器')]:
            for mode in ('terms','relation'):
                self.assertNotRegex(' '.join(expand(card,name,name,mode)),bad)
    def test_positive(self):
        self.assertIn('限位',' '.join(expand('夹具将工件卡住','夹具','夹具 工件','relation')))
        self.assertIn('弹性件',' '.join(expand('夹具内装有弹簧','夹具','夹具 弹簧','terms')))
if __name__=='__main__':
    unittest.main()
