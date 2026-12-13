import unittest
from sealed import seal,grade,fingerprint


class Sealed(unittest.TestCase):
    def test_integrity(self):
        case=[dict(stem='样例'+str(i),options=['甲','乙','丙','丁'],correct=i) for i in range(2)]
        q,key=seal([case])
        expected=fingerprint([q,key])
        answers={k:v[1] for k,v in key.items()}
        self.assertEqual(len(q),4)
        self.assertEqual(grade(expected,key,q,answers)['strict'],1)
        self.assertEqual(grade(expected,key,q,dict.fromkeys(q,'A'))['strict'],0)
        self.assertEqual(grade(expected,key,q,dict.fromkeys(q,None))['correct'],0)
        for obj in [key,q,answers]:
            item=obj.popitem()
            with self.assertRaises(ValueError):
                grade(expected,key,q,answers)
            obj.update([item])
        for bad in [[],[case,case],[[case[0]]*2]]:
            with self.assertRaises(ValueError):
                seal(bad)


if __name__=='__main__':
    unittest.main()
