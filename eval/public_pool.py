"""Build an independent CN title pool using public parquet metadata only."""
from pathlib import Path
import urllib.request,json,time,hashlib,re,collections,datetime
from concurrent.futures import ThreadPoolExecutor
import pyarrow.parquet as pq
import pyarrow as pa
REPO='nbettencourt/google-patents-data-preview'
REV='deff048976080397c8770a1ce3324425540f3bdd'
PREFIX=('B60S','H04L','G03B','F16M')
HF='https://huggingface.co'
def get(url):
    for delay in (0,10,30):
        time.sleep(delay)
        try:
            with urllib.request.urlopen(url,timeout=100) as r:
                return r.read()
        except Exception:
            if delay==30: raise

def download(item):
    path=item['rfilename']
    raw=get(HF+'/datasets/'+REPO+'/resolve/'+REV+'/'+path)
    assert hashlib.sha256(raw).hexdigest()==item['lfs']['sha256']
    table=pq.read_table(pa.BufferReader(raw),columns=['publication_number','country_code','kind_code','title_localized','abstract_localized','publication_date','ipc','claims_localized'])
    rows=[]
    for r in table.to_pylist():
        if r['country_code']!='CN': continue
        pid=r['publication_number'].replace('-','')
        if not re.fullmatch(r'CN\d+[ABCUY]\d?',pid): continue
        title=next((x['text'] for x in (r['title_localized'] or []) if x['language']=='zh' and x['text']),None)
        ipc=sorted(set(x['code'].replace(' ','') for x in r['ipc'] or [] if x.get('code')))
        day=str(r['publication_date'])
        try: day=datetime.datetime.strptime(day,'%Y%m%d').date().isoformat()
        except ValueError: continue
        abstract=next((x['text'] for x in (r['abstract_localized'] or []) if x['language']=='zh' and x['text']),'')
        rows.append([pid,day,title,ipc,bool(r['claims_localized']),abstract])
    print('PART',path,table.num_rows,len(rows),flush=True)
    return rows

def main():
    obj=json.loads(get(HF+'/api/datasets/'+REPO+'?blobs=true'))
    assert obj['sha']==REV and not obj.get('gated')
    files=[x for x in obj['siblings'] if x['rfilename'].endswith('.parquet')]
    print('SIZE',len(files),sum(x['size'] for x in files),flush=True)
    with ThreadPoolExecutor(3) as ex:
        records=[r for pack in ex.map(download,files) for r in pack]
    print('STATS',len(records),sum(bool(r[2]) for r in records),sum(r[4] for r in records),
          collections.Counter(r[1][:4] for r in records).most_common(10))
    selected={}
    abstracts={}
    for pid,day,title,ipc,claims,abstract in records:
        if title and ipc:
            abstracts[pid]=abstract
            selected[pid]=dict(publication_id=pid,publication_date=day,title=title,ipc=ipc)
    pool=[selected[k] for k in sorted(selected)]
    for day in ['2015-12-31','2020-12-31','9999-12-31']:
        subset=[r for r in pool if r['publication_date']<=day]
        print('STATS',day,len(subset),{p:sum(any(i.startswith(p) for i in r['ipc']) for r in subset) for p in PREFIX})
    Path('pool.json').write_text(json.dumps(pool,ensure_ascii=False))
    lock=hashlib.sha256(Path('pool.json').read_bytes()).hexdigest()
    print('LOCK',lock)
    if lock!='77b8d826cbb20ecbd4e23c5306a1f28b19d0659289a6be34ac582f8c2eb79782':
        raise ValueError('unexpected pool')
    Path('abstracts.json').write_text(json.dumps(abstracts,ensure_ascii=False))
if __name__=='__main__':main()
