"""Fetch the frozen public model, without a metadata lookup for each runner."""
import hashlib, shutil, time, urllib.request, urllib.error
repo='Qwen/Qwen2.5-3B-Instruct-GGUF'
name='qwen2.5-3b-instruct-q4_k_m.gguf'
revision='7dabda4d13d513e3e842b20f0d435c732f172cbe'
sha='626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d'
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
