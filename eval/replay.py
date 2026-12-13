"""Reconstruct public forms and rescore the archived answer sequences offline."""
import json
from pathlib import Path
from blind import ARMS, make, score, prompts, digest, LETTERS
from transfer_set import panel


def verify(path,seed,arms):
    rows=json.loads(path.read_text())
    assert len(rows)==len(arms)*2
    for name in arms:
        for phase,gen in [('development',make),('transfer',panel)]:
            row,=[r for r in rows if r['job']==f'paired-pilot ({name}, {phase})']
            cases=gen(seed)
            answers=row['answers']
            assert digest(cases)==row['questions']
            if row['prompt']!=digest(prompts()[ARMS.index(name)]):
                print('prompt changed since archive',name)
            assert all(row[k]==v for k,v in score(cases,answers).items())
            assert all(a in LETTERS for a in answers)
            if phase=='transfer':
                correct={(c[0],c[1]):a==c[3] for c,a in zip(cases,answers)}
                groups={g[:-1] for g,i in correct}
                paired=[sum(all(correct[g+s,i] for s in '02') for i in (0,1)) for g in groups]
                assert sum(paired)==row['stable_correct'] and paired.count(2)==row['robust_family']
            assert row['logical_input']-row['processed_input']==(len(cases)-1)*row['prefix']
            print(phase,name,row['correct'],row.get('robust_family','-'))


if __name__=='__main__':
    root=Path(__file__).parent
    verify(root/'pilot-results.json',49070913437,ARMS[:3])
    verify(root/'replication-results.json',49071257935,ARMS)
