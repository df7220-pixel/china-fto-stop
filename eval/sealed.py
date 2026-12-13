"""Air-gap protocol for independently authored two-case families. Keep the key offline."""
import hashlib,json,secrets,sys
from pathlib import Path


def fingerprint(data):
    return hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True).encode()).hexdigest()


def seal(families):
    public={}
    key={}
    used=set()
    rng=secrets.SystemRandom()
    for pair in families:
        if len(pair)!=2:
            raise ValueError('need counterfactual twins')
        group=secrets.token_hex(16)
        if pair[0]['options']!=pair[1]['options'] or pair[0]['correct']==pair[1]['correct']:
            raise ValueError('twins must change answers with options fixed')
        perm=list(range(4))
        rng.shuffle(perm)
        for case in pair:
            opts=case['options']
            stem=case['stem'].strip()
            if not stem or stem in used or len(opts)!=4 or len(set(opts))!=4 or type(case['correct'])!=int or not 0<=case['correct']<4:
                raise ValueError('invalid case')
            used.add(stem)
            for order in (perm,perm[2:]+perm[:2]):
                uid=secrets.token_hex(16)
                text=stem+'\n'+'\n'.join('ABCD'[i]+'. '+opts[j] for i,j in enumerate(order))
                if '<|' in text:
                    raise ValueError('unexpected control marker')
                public[uid]=text
                key[uid]=[group,'ABCD'[order.index(case['correct'])]]
    if not key:
        raise ValueError('empty set')
    return dict(sorted(public.items())),key


def grade(commit,key,public,answers):
    if fingerprint([public,key])!=commit or set(public)!=set(key) or set(public)!=set(answers):
        raise ValueError('commitment or coverage mismatch')
    groups={}
    for uid,(family,correct) in key.items():
        groups.setdefault(family,[]).append(answers[uid]==correct)
    return dict(total=len(key),correct=sum(sum(v) for v in groups.values()),
                families=len(groups),strict=sum(all(v) for v in groups.values()))


if __name__=='__main__':
    mode,*args=sys.argv[1:]
    def read(path):
        return json.loads(Path(path).read_text(encoding='utf-8'))
    if mode=='seal':
        source,questions,private=args
        public,key=seal(read(source))
        for path,data in [(private,key),(questions,public)]:
            with open(path,'x',encoding='utf-8') as f:
                json.dump(data,f,ensure_ascii=False)
        print(fingerprint([public,key]))
    elif mode=='grade':
        commit,private,questions,answers,locked=args
        output=read(answers)
        if fingerprint(output)!=locked:
            raise ValueError('changed submission')
        print(grade(commit,read(private),read(questions),output))
    elif mode=='lock':
        print(fingerprint(read(args[0])))
    else:
        raise ValueError(mode)
