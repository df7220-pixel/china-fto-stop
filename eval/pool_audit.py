"""Reveal known items after selection. No target insertion."""
import json
from pathlib import Path
pool=json.loads(Path('pool.json').read_text())
ids={x['publication_id'] for x in pool}
for k,d in json.loads(Path('eval/case-key.json').read_text()).items():
    print('RESULT',k,d['target'] in ids)
