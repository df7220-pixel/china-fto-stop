"""Independent catalog. Rank before reading target metadata. No target injection."""
import collections,hashlib,json,math,re,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from free_patent_search import tokens
from patent_reader import as_of,digest

CUTOFF='2015-12-31'
PREFIXES=('B60S','G03B','F16M','H04L')


class Index:
    def __init__(self,docs,abstracts=None):
        self.docs=docs
        self.idx=collections.defaultdict(list)
        self.lengths=[]
        for i,d in enumerate(docs):
            words=tokens(d['title']+' '+(abstracts or {}).get(d['publication_id'],''))
            self.lengths.append(len(words))
            for w,n in collections.Counter(words).items():
                self.idx[w].append((i,n))
        self.avg=sum(self.lengths)/max(1,len(docs))

    def search(self,q,limit=10):
        scores=collections.Counter()
        for w in sorted(set(tokens(q))):
            items=self.idx.get(w,())
            weight=math.log((len(self.docs)+1)/(len(items)+.5))
            for i,n in items:
                scores[i]+=weight*n*2.2/(n+1.2*(.25+.75*self.lengths[i]/self.avg))
        return [self.docs[i]['publication_id'] for i in sorted(scores,key=lambda i:(-scores[i],self.docs[i]['publication_id']))[:limit]]


def sample(docs,abstracts):
    # First 32 per class in fixed, salted digest order. Keep one sample per unique title.
    seen=set()
    for code in PREFIXES:
        count=0
        for d in sorted(docs,key=lambda x:digest('cohort-01/'+x['publication_id'])):
            if not any(x.startswith(code) for x in d['ipc']): continue
            title=d['title']
            if title in seen: continue
            pid=d['publication_id']
            raw=abstracts.get(pid,'')
            text=re.sub(r'[^一-鿿]','',raw)
            text=text.replace(re.sub(r'[^一-鿿]','',title),'')
            if len(text)<80: continue
            seen.add(title)
            yield code,pid,text[:80]
            count+=1
            if count==32: break


def trial():
    docs=as_of(json.loads(Path('pool.json').read_text()),CUTOFF)
    abstracts=json.loads(Path('abstracts.json').read_text())
    print('STATS eligible',len(docs),'abstracts',sum(bool(abstracts[d['publication_id']]) for d in docs))
    index=Index(docs)
    cases=json.loads((ROOT/'eval/products.json').read_text())
    outputs={k:dict(title=index.search(q,5)) for k,q in cases.items()}
    tests=[]
    groups=collections.defaultdict(list)
    for code,pid,q in sample(docs,abstracts):
        hits=index.search(q,10)
        groups[code].append((pid,hits))
        tests.append([code,pid,hits.index(pid)+1 if pid in hits else None])
    for code in PREFIXES:
        g=groups[code]
        print('RESULT rotated',code,sum(g[(i+1)%len(g)][0] in hits for i,(_,hits) in enumerate(g)) if len(g)>1 else None)
        ranks=[p for c,_,p in tests if c==code]
        print('RESULT proxy',code,len(ranks),[sum(p is not None and p<=k for p in ranks) for k in (1,5,10)])
    del index
    expanded=Index(docs,abstracts)
    for k,q in cases.items():
        outputs[k]['expanded']=expanded.search(q,5)
    Path('candidates.json').write_text(json.dumps(dict(cases=outputs,proxy=tests)))
    print('LOCK ranked',digest(outputs))
    del expanded
    from fto_studio import document
    lookup={d['publication_id']:d for d in docs}
    reads={}
    for k,paths in outputs.items():
        print('RESULT ranking',k,paths)
        for pid in dict.fromkeys(p for hits in paths.values() for p in hits[:3]):
            if pid in reads: continue
            time.sleep(1)
            try:
                d=document(pid)
                if d['publication_date']!=lookup[pid]['publication_date']:
                    raise ValueError('date mismatch')
                rows=[x for x in d['rows'] if x['label'].startswith('权项')]
                if not rows: raise ValueError('no claims')
                reads[pid]=dict(n=len(rows),sha=digest(rows))
            except Exception as e:
                reads[pid]=dict(error=type(e).__name__)
    print('RESULT claims',len(reads),sum('sha' in r for r in reads.values()),sum(r.get('n',0) for r in reads.values()))
    Path('read-index.json').write_text(json.dumps(reads))


if __name__=='__main__':
    trial()
