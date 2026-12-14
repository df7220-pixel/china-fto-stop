import json,requests,re,time,concurrent.futures
from pathlib import Path
from urllib.parse import urlencode
root=Path(__file__).resolve().parent
x=json.loads((root/'isolated04.json').read_text(encoding='utf8'))
def fetch(k):
    url=urlencode(dict(q=k,country='CN'))
    for trial in range(1):
        try:
            time.sleep(0.8)
            r=requests.get('https://patents.google.com/xhr/query',params={'url':url,'exp':''},timeout=25)
            if r.status_code in [403,429,503]:return {'error':str(r.status_code)}
            r.raise_for_status()
            z=r.json()['results']
            ids=list(dict.fromkeys(m[1] for c in z.get('cluster',[]) for v in c.get('result',[]) if (m:=re.match(r'patent/(CN[0-9]+[A-Z][0-9]?)/',v['id']))))[:10]
            if not ids and z.get('total_num_results')!=0:raise ValueError('missing list')
            return dict(ids=ids,total=z['total_num_results'])
        except Exception as e:
            err=type(e).__name__
    return dict(error=err)
if __name__=='__main__':
    dest=root/'interface05-native.json'
    out=json.loads(dest.read_text(encoding='utf8')) if dest.exists() else {}
    keys=[k for k in x['snapshots'][0] if 'ids' not in out.get(k,{})]
    for k in keys:
        v=fetch(k)
        out[k]=v
        dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')
        print(len(out),v.get('error',len(v.get('ids',[]))),flush=True)
        if v.get('error') in ['403','429','503']:break
