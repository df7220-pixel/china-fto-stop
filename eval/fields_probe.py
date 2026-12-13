"""Identify public data layouts; print column names only."""
import urllib.request,json
from concurrent.futures import ThreadPoolExecutor
def inspect(name):
    try:
        with urllib.request.urlopen('https://huggingface.co/api/datasets/'+name+'?blobs=true',timeout=20) as f:
            d=json.load(f)
        if d.get('gated') or d.get('private'): return
        files=sorted(d['siblings'],key=lambda x:-x.get('size',0))
        print('SIZE',name,d['sha'],len(files),[(r['rfilename'],r.get('size')) for r in files[:2]],flush=True)
        with urllib.request.urlopen('https://datasets-server.huggingface.co/first-rows?dataset='+name+'&config=default&split=train',timeout=35) as f:
            r=json.load(f)
        print('FIELDS',name,[i['name'] for i in r['features']][:45],flush=True)
    except Exception as e:
        print('SOURCE',name,str(e)[:70],flush=True)
with ThreadPoolExecutor(3) as ex:
    list(ex.map(inspect,['niban73/my-patents-data','chenmingxuan/Chinese-Patent-Summary','Pyke/patent_abstract','nbettencourt/google-patents-data-preview','PatSnap/patent-invalidity-search-bench','KomeijiForce/patent_abstract','Euterpezz/Chinese-Patent-Summary','liweqweq/patent_digest']))
