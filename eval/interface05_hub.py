import requests,json,time
from pathlib import Path
root=Path(__file__).resolve().parent
def fetch(k):
    r=requests.post('https://www.veyip.com/api/mcp',headers={'Accept':'application/json, text/event-stream'},json=dict(jsonrpc='2.0',id=1,method='tools/call',params=dict(name='search_patents',arguments=dict(q=k))),timeout=30)
    r.raise_for_status()
    return json.loads(r.text.split('data: ')[-1])['result']
def parse(z,k):
    v=z.get('structuredContent')
    if not v:
        raise ValueError(str(z)[:200])
    assert v['query']==k and v['page']==1
    return list(dict.fromkeys(a['documentNumber'] for a in v['items']))[:10]
if __name__=='__main__':
    q=json.loads((root/'isolated04.json').read_text(encoding='utf8'))['q']
    dest=root/'interface05-hub.json'
    out=json.loads(dest.read_text(encoding='utf8')) if dest.exists() else {}
    for k in dict.fromkeys(q[g][i][j] for j in range(3) for i in range(7) for g in q):
        if k in out:continue
        try:
            time.sleep(.7)
            out[k]=parse(fetch(k),k)
        except Exception as e:
            print(str(e),flush=True)
            break
        dest.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')
        print(len(out),len(out[k]),flush=True)
