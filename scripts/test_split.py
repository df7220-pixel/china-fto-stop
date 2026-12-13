import unittest
from copy import deepcopy
from collections import Counter
from claim_split import parse, split_document
from check_split import GOLD,check
from quality import DATA,read,save


def exercise(data):
    result={}
    for doc,rows in data.items():
        assert len(rows)==len(GOLD[doc])
        counts=Counter()
        details=[]
        for n,line in enumerate(rows,1):
            r=parse(line)
            base=check(doc,n,line,r)
            assert base<={'boundary'}
            parts=r['parts']
            def verify(kind,changed,expected):
                issues=check(doc,n,line,changed)
                assert expected in issues,(doc,n,kind,issues)
                counts[kind]+=1
            verify('reference',dict(r,parents=[n]),'reference')
            for i,p in enumerate(parts):
                x=deepcopy(r)
                x['parts'][i]['text']+='增'
                verify('addition',x,'source')
                x=deepcopy(r)
                x['parts'].pop(i)
                verify('deletion',x,'coverage' if i==len(parts)-1 else 'source')
                if p['alternatives']:
                    x=deepcopy(r)
                    x['parts'][i]['alternatives']=[]
                    verify('alternative',x,'alternative')
                if i and p['start'] in GOLD[doc][n-1][1]:
                    x=deepcopy(r)
                    left=x['parts'][i-1]
                    left['text']+=p['text']
                    left['end']=p['end']
                    left['alternatives']+=p['alternatives']
                    x['parts'].pop(i)
                    verify('merge',x,'missing-cut')
                    assert p['start'] not in [a['start'] for a in x['parts']]
            details.append(dict(number=n,parents=r['parents'],starts=[p['start'] for p in parts],
                                manual=GOLD[doc][n-1][1],flags=r['review'],issues=sorted(base)))
        result[doc]=dict(counts=dict(counts),details=details)
        print(doc,counts,[r['number'] for r in details if r['issues']])
    return result


class Tests(unittest.TestCase):
    def test_shapes(self):
        data=read(DATA/'claim-shapes.json')
        self.assertEqual(set(data),set(GOLD))
        result=exercise(data)
        for doc,x in result.items():
            self.assertEqual([r['number'] for r in x['details'] if r['issues']],
                             [5,10,11] if doc=='CN203801006U' else [])
        save('split.json',result)

    def test_reject(self):
        for ref in ('1至3','2和3','4','0','1、2','1或1'):
            with self.assertRaises(ValueError):
                parse('4.根据权利要求'+ref+'所述的设备，其特征在于：包括底板。')

    def test_order(self):
        for lines in ([],['2.一种设备，其特征在于：有支架。']):
            with self.assertRaises(ValueError):
                split_document(lines)

    def test_shared(self):
        r=parse('2.根据权利要求1所述的设备，其特征在于：两端均有凹槽。')
        self.assertIn('均',r['review'])


if __name__=='__main__':
    unittest.main()
