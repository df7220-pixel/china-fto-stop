"""Inspect public catalogue and a small schema sample, without publishing source records."""
import json,urllib.request,urllib.parse
repo='TMSDMAP/patent_dataset'
base='https://huggingface.co'
def get(url):
    with urllib.request.urlopen(url,timeout=45) as f:
        return json.load(f)
m=get(base+'/api/datasets/'+repo)
sha=m['sha']
files=[x['rfilename'] for x in m['siblings']]
print('DATA',sha,len(files),files[:3],files[-3:])
for region in ['广东','上海','北京','浙江','江苏','宁夏']:
    group=[f for f in files if region in f]
    print('GROUP',region,len(group),group[:2],group[-2:])
sample=next(f for f in files if '广东' in f and f.lower().endswith(('.json','.jsonl','.zip','.gz')))
req=urllib.request.Request(base+'/datasets/'+repo+'/resolve/'+sha+'/'+urllib.parse.quote(sample),headers={'Range':'bytes=0-65535'})
with urllib.request.urlopen(req,timeout=50) as f:
    raw=f.read(65536)
    print('SAMPLE',sample,f.status,f.headers.get('Content-Range'),raw[:24])
import re
print('SCHEMA',re.findall(r'"([^"\n]{1,35})"\s*:',raw.decode('utf8','ignore'))[:45])
