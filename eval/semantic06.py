"""Fixed public seven-card comparison, no network by default."""
import argparse,json,subprocess,sys,os,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from patsnap_rest import validate
def plan(card,terms,n=30):
    base=dict(source='patent',limit=n,offset=0,filters={'jurisdiction':['CN']})
    return {
        'bm25':('P081',dict(base,search_strategy=['keyword','filter'],keywords=terms)),
        'semantic':('P081',dict(base,search_strategy=['semantic','filter'],semantic_query=card)),
        'hybrid':('P081',dict(base,search_strategy=['semantic','keyword','filter'],semantic_query=card,keywords=terms)),
        'similar':('P008',dict(country=['CNA','CNB','CNU'],text=card,limit=n,offset=0))}
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--execute',action='store_true')
    ap.add_argument('--confirm-paid',action='store_true')
    ap.add_argument('--out',type=Path)
    ap.add_argument('--arms',nargs='+',choices=['bm25','semantic','hybrid','similar'],default=['bm25','semantic','hybrid','similar'])
    a=ap.parse_args()
    x=json.loads((root/'eval/isolated04.json').read_text(encoding='utf8'))
    if a.execute:
        if not (a.confirm_paid and a.out and os.getenv('ZHIHUIYA_API_KEY')):
            ap.error('Live requires --confirm-paid, --out and ZHIHUIYA_API_KEY')
        if a.out.resolve().is_relative_to(root):ap.error('Keep vendor data outside repository')
        a.out.mkdir(parents=True,exist_ok=False)
    for i,card in enumerate(x['cards']):
        for name in dict.fromkeys(a.arms):
            op,payload=plan(card,x['q']['A'][i][0].split())[name]
            validate(op,payload)
            if not a.execute:
                print(i+1,name,op,'DRY_RUN')
                continue
            path=a.out/f'{i+1}-{name}.json'
            cmd=[sys.executable,'-X','utf8',str(root/'scripts/patsnap_rest.py'),op,'-','--execute','--confirm-paid','--raw-output',str(path)]
            run=subprocess.run(cmd,input=json.dumps(payload),capture_output=True,encoding='utf8')
            if run.returncode:sys.exit('Provider error at '+path.name+'; stopped, no retry')
            records=json.loads(run.stdout)['records']
            ids=[re.sub(r'\s+','',r.get('pn') or r.get('patent_number') or '').upper() for r in records]
            if any(not re.fullmatch(r'CN\d+[A-Z]\d?',p) for p in ids):
                sys.exit('Unresolved publication ID at '+path.name)
            print(i+1,name,'count',len(ids),'grant and application ranks',*[next((j for j,p in enumerate(ids,1) if p in labels),None) for labels in ([x['targets'][i]],[x['targets'][i],x['published'][i]])])
if __name__=='__main__':main()
