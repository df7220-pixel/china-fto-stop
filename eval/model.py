"""Fetch the frozen public model, without a metadata lookup for each runner."""
import hashlib, shutil, time, urllib.request, urllib.error
repo='Qwen/Qwen2.5-1.5B-Instruct-GGUF'
name='qwen2.5-1.5b-instruct-q4_k_m.gguf'
revision='91cad51170dc346986eccefdc2dd33a9da36ead9'
sha='6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e'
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
