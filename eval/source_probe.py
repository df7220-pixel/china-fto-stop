"""List public, ungated patent datasets. Never download restricted files."""
import urllib.request,urllib.parse,json
base='https://huggingface.co/api/datasets?limit=500&search='
seen=set()
for term in ['patent','专利']:
    with urllib.request.urlopen(base+urllib.parse.quote(term),timeout=45) as res:
        data=json.load(res)
    for d in data:
        name=d['id']
        if name in seen or d.get('gated') or d.get('private'):
            continue
        seen.add(name)
        if any(k in name.lower() for k in ('chinese','cn','china','patent','专利')):
            print('DATA',name,d.get('downloads'))
