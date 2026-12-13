"""Replay decision traces. The question letters never enter the Skill document."""
import json
from pathlib import Path
import diagnostic, decision, quartets
from blind import LETTERS
from controls import predict


def replay():
    archive=json.loads(Path(__file__).with_name('decision-results.json').read_text())
    for name,build in [('diagnostic',diagnostic.make),('indexed',decision.make),('balanced',quartets.make)]:
        experiment=archive[name]
        forms=build(experiment['run'])
        assert len({f[4] for f in forms})==len(forms)==64
        assert {x['arm'] for x in experiment['results']}==set(decision.ARMS)
        assert len(experiment['results'])==3
        for result in experiment['results']:
            picks=result['choices']
            assert len(picks)==64 and set(picks)<=set(LETTERS)
            hits={(t,f,r,k):a==choice for (t,f,r,k,_,a),choice in zip(forms,picks)}
            for k in ('action','source'):
                assert result[k]==sum(v for key,v in hits.items() if key[-1]==k)
            joint={(t,f,r):hits[t,f,r,'action'] and hits[t,f,r,'source'] for t,f,r,k in hits}
            assert result['joint']==sum(joint.values())
            if name=='balanced':
                assert result['stable_joint']==sum(joint[t,f,0] and joint[t,f,1] for t,f,r in joint if not r)
            else:
                assert result['strict']==sum(all(v for (topic,_,_),v in joint.items() if topic==t)
                                             for t in set(key[0] for key in joint))
                assert result['stable_action']==sum(hits[t,f,0,'action'] and hits[t,f,1,'action']
                                                     for t,f,r in joint if not r)
            print(name,result['arm'],result['joint'])
        if name=='balanced':
            for rule in ('first','longest','shortest','overlap'):
                m=quartets.metrics(forms,[LETTERS[predict(q,rule)] for *_,q,a in forms])
                assert m['source']==m['action']==8
            for (topic,f,form,k,text,ans) in forms:
                # Source oracle based on exact target name, independent of generated answer.
                if k=='source':
                    name_in_question=text.split('本次只问')[1].split('。')[0]
                    assert text.splitlines()[1+LETTERS.index(ans)].split(' ',1)[1].startswith(name_in_question+'：')


if __name__=='__main__':
    replay()
