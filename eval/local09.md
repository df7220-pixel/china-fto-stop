# Local retrieval 09

Known-case replay, not blind. Run python eval/local09.py for stored results.
The first 618 CN publication IDs are from features08. The additional 1,134
come from 60 broad web searches (site:patents.google.com/patent/CN plus
queries in local09.json, four per card, up to 25 results each, /zh links).
IPC strings are search terms, not database filters. Union 1,587, overlap 165.
No target injection. Use first 150 characters of title plus web excerpt,
preferring prior data for duplicates. Web excerpts depend on query and time.
No complete claims or description index. Only IDs and rankings are shared.
To rebuild with authorized title/excerpt dictionaries keyed by publication ID,
pass model directory, base JSON, extra JSON and query list JSON in order.
Xenova/bge-small-zh-v1.5 quantized ONNX, normalized CLS, 192 tokens.
Replay needs only Python. Rebuild needs numpy, onnxruntime and tokenizers.

Same application coverage rose from 4 to 5 of 15 (new case 11).
Grant-only coverage rose from 2 to 3. Conditional denominator 5 or 3.
All arms use the entire common pool. Counts below are cases in top 10/30/100/300.

| Method | Same application | Grant |
|---|---|---|
| Character bigram BM25 | 3/4/5/5 | 1/2/3/3 |
| Whole card cosine | 3/4/5/5 | 2/2/3/3 |
| Mean of two feature cosines | 3/5/5/5 | 1/3/3/3 |
| Whole and both features mean | 3/5/5/5 | 1/3/3/3 |
| RRF of BM25 and three-way mean, k=60 | 3/5/5/5 | 1/3/3/3 |

Case 11 moved from 51 (whole) to 12 (parts), but case 14 slipped
from 9 to 18. One discordant pair at 30 cannot establish reliable gain.
RRF is fusion only. No learned reranker tested. Zero means outside top 300
or absent. Candidate coverage is the main constraint in this sample.
