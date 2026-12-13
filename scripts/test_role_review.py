import unittest
from role_review import compare,decide,observations,trials,LAYOUTS,save


class Roles(unittest.TestCase):
    def test_matrix(self):
        rows=trials()
        self.assertEqual(len(rows),48)
        allowed={'分件':{'分件','分区','允许兼任'},'一体分区':{'分区','允许兼任'},'同区兼任':{'允许兼任'}}
        for row in rows:
            valid=allowed[row['layout']]
            expected=valid if row['bits']==(1,1) else set()
            self.assertEqual({k for k,v in row['results'].items() if v=='记录齐备'},expected)
            self.assertEqual(row['sensitive'],len(expected) in (1,2))
            for role,bit in zip(('承托','限位'),row['bits']):
                self.assertEqual(row['cells'][role]['state'],['缺证','支持','反向','冲突'][bit])
        save('role-review.json',rows)

    def test_reuse(self):
        for layout in LAYOUTS.values():
            a,b=observations(layout,(1,1))
            for rows in ([a,b],[b,a],[a,b]*10):
                self.assertEqual(decide('S1',layout,rows),decide('S1',layout,[a,b]))
            for wrong in [('S2',*b[1:]),(b[0],('P','C'),*b[2:]),(*b[:3],None,*b[4:]),
                          (*b[:4],' ',b[5]),(*b[:5],'')]:
                self.assertEqual(decide('S1',layout,[a]*10+[wrong])['cells']['限位']['state'],'缺证')
            duplicate=(*b[:5],a[5])
            for rows in ([a,duplicate],[duplicate,a],[a,b,duplicate]):
                out=decide('S1',layout,rows)
                self.assertEqual(set(out['results'].values()),{'核对事实编号'})

    def test_joint_candidates(self):
        a,b,c=('P','A'),('P','B'),('Q','A')
        records=observations((a,c),(1,1))
        blocked=compare('S1',[(a,b),(b,c)],records)
        self.assertEqual(set(blocked['summary'].values()),{'无齐备映射'})
        mixed=compare('S1',[(a,b),(b,c),(a,c)],iter(records))
        self.assertEqual(set(mixed['summary'].values()),{'依赖映射'})
        self.assertEqual(set(compare('S1',[],records)['summary'].values()),{'未提供映射'})
        save('role-mapping.json',dict(blocked=blocked,mixed=mixed))

    def test_uncertain(self):
        with self.assertRaises(ValueError):
            decide('S1',[('P','A'),('P','')],[])


if __name__=='__main__':
    unittest.main()
