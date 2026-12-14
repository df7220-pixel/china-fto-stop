# Local retrieval 10

Run python eval/test_local10.py to audit both snapshots. Known case 11 was
selected for its prior gain. Not blind, not a full IPC database. Google Patents
classification queries returned HTTP 503. Forty site:patents.google.com/patent/CN
web searches (queries in motor10.json, up to 25 results each, /zh only) produced
578 IDs, 492 new. None of the 578 was the target. Prior pool retained including
the target; this tests resistance to distractors only. Compare the two pools by
filtering the same ordered list, not against the separate run in local09.
BGE small zh v1.5 quantized ONNX, CLS normalized, batch 16 padded, 160 token cap.
Text limited to first 150 characters. Batching and token limits differ from 09.

| Rank | 1587 | 2079 |
|---|---:|---:|
| Whole |47|167|
| Mean of two authored features |10|18|
| Mean including whole |19|36|
| Maximum feature score |9|15|
| RRF whole and feature mean |24|48|

Independent proxy corpus: https://huggingface.co/datasets/chenmingxuan/Chinese-Patent-Summary
Download Chinese-Patent-Summary.json as corpus10.json; SHA256 in proxy10.json.
From external cwd with tokenizer.json and model_quantized.onnx, run local10.py
index then proxy. Use numpy, tokenizers, onnxruntime. For motor mode supply
extra09.json, rich08.json (local09 input maps), motor.json with qs list and d
ID-to-text map. Raw texts not redistributed. Scores reproducible from snapshots.

512 unique triples in seeded order. After first occurrence of the Chinese word
for includes, take three clauses of at least eight characters within the next
400 characters, total 48-140. Match against 8000 paired output texts by row ID.
Whole concatenates exactly those clauses. Same-source wording, no publication
IDs, possible near duplicates. This tests segmentation, not FTO case recall.

| Hits /512 | @1 | @10 | @30 | @100 | @300 |
|---|---:|---:|---:|---:|---:|
| Whole |200|299|353|392|440|
| Mean |160|268|319|362|407|
| Maximum |167|281|335|383|421|
| Equal whole and mean |186|288|345|382|429|
| RRF k=60 |175|283|342|386|430|

At 30 mean gained 7 and lost 41 vs whole. Maximum gained 18 and lost 36.
Post-hoc: protect first floor(2K/3) whole results, fill unique slots by
maximum clause similarity. At K=10: 305 (+19/-13). At K=30: 359 (+16/-10).
Each K has its own list. Requires held-out replication before adoption.
