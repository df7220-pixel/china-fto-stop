import json,sys
from pathlib import Path
sys.path.insert(0,'variants/recall')
from versions import grant
records=json.loads(Path('eval/recall-results.json').read_text())
errors=[]
for pid in dict.fromkeys(p for row in records for p in row['d'][row['a'][0]][0] if p.endswith('A')):
    try:
        result=grant(pid)
    except Exception as e:
        errors.append(pid)
        result='error-'+type(e).__name__
    print('VER',pid,result,flush=True)

if errors:
    raise RuntimeError('incomplete audit: '+str(len(errors)))
