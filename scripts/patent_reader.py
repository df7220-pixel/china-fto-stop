"""Claim search and selective read API over a mixed verified CN snapshot."""
import json,re,time,hashlib
from pathlib import Path
from free_patent_search import rank,load

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'quality'


def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


def catalog():
    records={}
    for name in ('portal','selfie','wipers'):
        for line in (DATA/(name+'.jsonl')).read_text(encoding='utf-8-sig').splitlines():
            if line.strip():
                d=json.loads(line)
                pid=d['publication_id']
                if pid in records or not re.fullmatch('CN[0-9]{5,12}[ABCUY][0-9]?',pid):
                    raise ValueError('duplicate or invalid record')
                records[pid]=d
    return [records[k] for k in sorted(records)]


def iso(value):
    from datetime import date
    if not isinstance(value,str) or not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}',value):
        raise ValueError('missing or malformed publication date')
    return date.fromisoformat(value)


def as_of(docs,cutoff):
    if cutoff is None:
        return docs
    day=iso(cutoff)
    return [d for d in docs if iso(d.get('publication_date'))<=day]


def fetch(cache,dated=False):
    from fto_studio import document
    cache=Path(cache)
    cache.mkdir(parents=True,exist_ok=True)
    expected={k:v for group in json.loads((DATA/'claim-ranks.json').read_text()).values()
              for k,v in group['claims'].items()}
    docs=catalog()
    if set(expected)!={r['publication_id'] for r in docs}:
        raise ValueError('snapshot ID mismatch')
    for d in docs:
        pid=d['publication_id']
        path=cache/(pid+'.json')
        stamp=cache/(pid+'.date')
        if path.exists() and (not dated or stamp.exists()):
            rows=json.loads(path.read_text())
        else:
            for delay in (1,4,12):
                time.sleep(delay)
                try:
                    doc=document(pid)
                    if dated:
                        stamp.write_text(iso(doc.get('publication_date')).isoformat())
                    rows=[x for x in doc['rows'] if x['label'].startswith('权项')]
                    break
                except Exception:
                    if delay==12:
                        raise
        if not rows or [len(rows),digest(rows)]!=expected[pid]:
            raise ValueError('claim drift '+pid)
        path.write_text(json.dumps(rows,ensure_ascii=False))
        if dated:
            d['publication_date']=iso(stamp.read_text()).isoformat()
        d['claims']=rows
    return docs


def offline(path):
    """Use the project JSONL format without contacting any provider."""
    docs,excluded,unknown=load(path)
    if not docs or excluded or unknown:
        raise ValueError('supply a nonempty, prefiltered CN technical corpus')
    for d in docs:
        claims=d.get('claims',[])
        if not claims or len({r['number'] for r in claims})!=len(claims):
            raise ValueError('unique numbered claims required for every document')
        d['claims']=[dict(label='权项'+r['number'],text=r['text'],locator=r['locator']) for r in claims]
        d.setdefault('title','')
    return docs


class Reader:
    def __init__(self,docs):
        self.docs=docs
        self.lookup={d['publication_id']:d for d in docs}
        if len(self.lookup)!=len(docs):
            raise ValueError('duplicate document')
        self.handles={}

    def search(self,query,limit=5):
        if not 1<=limit<=50 or not query.strip() or re.search(r'(?i)CN\s*\d|ZL\s*\d|\d{5}|专利号|裁判|案号|法院|判决',query):
            raise ValueError('technical query required')
        order,scores,_=rank(self.docs,query)
        hits=[]
        for i in order[:limit]:
            d=self.docs[i]
            h='D'+str(i+1)
            self.handles[h]=d
            hits.append(dict(handle=h,title=d['title'],score=round(scores[i],9)))
        return hits

    def read(self,h,start=1,count=1):
        if h not in self.handles or start<1 or not 1<=count<=10:
            raise ValueError('select a returned handle and a valid range')
        rows=self.handles[h].get('claims')
        if not rows:
            raise ValueError('claims unavailable')
        if start>len(rows):
            raise ValueError('claim index outside document')
        return dict(handle=h,total=len(rows),rows=rows[start-1:start-1+count])


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('query')
    p.add_argument('--corpus',help='offline JSONL with numbered claims')
    p.add_argument('--as-of',help='inclusive publication cutoff YYYY-MM-DD')
    p.add_argument('--cache',default='.cn-cache')
    p.add_argument('--rank',type=int,default=1)
    p.add_argument('--start',type=int,default=1)
    p.add_argument('--count',type=int,default=1)
    a=p.parse_args()
    reader=Reader(as_of(offline(a.corpus) if a.corpus else fetch(a.cache,a.as_of is not None),a.as_of))
    hits=reader.search(a.query,10)
    if not 1<=a.rank<=len(hits):
        p.error('no such rank')
    h=hits[a.rank-1]['handle']
    d=reader.handles[h]
    print(json.dumps(dict(hits=hits,selected=d['publication_id'],source=d['source_ref'],
        claims=reader.read(h,a.start,a.count)),ensure_ascii=False,indent=2))
