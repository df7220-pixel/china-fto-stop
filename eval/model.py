import hashlib,json,urllib.request,shutil
from pathlib import Path
repo='Qwen/Qwen2.5-1.5B-Instruct-GGUF'
name='qwen2.5-1.5b-instruct-q4_k_m.gguf'
with urllib.request.urlopen('https://huggingface.co/api/models/'+repo+'?blobs=true',timeout=40) as f:
    data=json.load(f)
sha=next(x['lfs']['sha256'] for x in data['siblings'] if x['rfilename']==name)
if sha!='6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e':
    raise ValueError('model changed; require new baseline')
print('weights',data['sha'],sha,flush=True)
with urllib.request.urlopen('https://huggingface.co/'+repo+'/resolve/'+data['sha']+'/'+name,timeout=180) as f,open('model.gguf','wb') as out:
    shutil.copyfileobj(f,out)
with open('model.gguf','rb') as f:
    if hashlib.file_digest(f,'sha256').hexdigest()!=sha:
        raise ValueError('weights hash')
