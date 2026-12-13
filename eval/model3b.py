import json, urllib.request
repo='Qwen/Qwen2.5-3B-Instruct-GGUF'
name='qwen2.5-3b-instruct-q4_k_m.gguf'
with urllib.request.urlopen('https://huggingface.co/api/models/'+repo+'?blobs=true',timeout=60) as res:
    manifest=json.load(res)
revision=manifest['sha']
sha=next(x['lfs']['sha256'] for x in manifest['siblings'] if x['rfilename']==name)
import hashlib, shutil, time, urllib.error
print('weights',revision,sha,flush=True)
for delay in (0,30,90):
    time.sleep(delay)
    try:
        url='https://huggingface.co/'+repo+'/resolve/'+revision+'/'+name
        with urllib.request.urlopen(url,timeout=180) as f,open('model.gguf','wb') as out:
            shutil.copyfileobj(f,out)
        break
    except urllib.error.HTTPError as error:
        if delay==90 or error.code not in (429,500,502,503,504):
            raise
with open('model.gguf','rb') as f:
    if hashlib.file_digest(f,'sha256').hexdigest()!=sha:
        raise ValueError('weights hash')
