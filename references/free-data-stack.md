# Free-first stack — usable without Patsnap

Checked 2026-12-09. Free means no additional provider fee **within applicable limits**, not unlimited, not a claim about compute cost or equivalent corpus quality. Functions can be comparable; recall, latency, legal-event harmonization and original claim availability are not presumed comparable. Do not register, use paid quota or disclose technical secrets without authorization. No API credentials or corpus shipped; use available connectors, local files or manual import. External access requires internet and provider permission.

## Select a route at intake

| Route | Required setup | What can actually run | What is missing |
|---|---|---|---|
| F0 no key | User/authorized browser can access official CNIPA PSS, Google Patents or Espacenet; optional PDF export | Chinese keyword/claims/IPC query in PSS, family/citation leads, manual acquisition, claim comparison | Not automated bulk API; log pages and export truncation. |
| F1 free-limit API | EPO OPS application credentials, Python 3 or authorized HTTP client | CQL bibliographic keyword/classification search, family, legal events, images where covered | OPS explicitly does **not** provide CN structured description/claims. CN original claims and status require official route. |
| F2 free-limit SQL | BigQuery sandbox/project and permitted access, console/CLI/REST | Batch metadata, abstracts where present, IPC, family analysis | Official dataset documentation says US-only claims/description; archive GitHub 2026-04-18, check actual table availability and update date before use. Not a current CN register. |
| F3 local-first | Download/import authorized CN technical publications and records, Python 3; optional local embedding model | Search original supplied claim text, BM25 and hybrid fusion, candidate ledger, exact passage retrieval, no external query disclosure | Upfront corpus provisioning/storage, update work, local compute; coverage limited to corpus. |
| F4 combined (recommended) | F0 plus F1 or F2, optionally F3 | Broad discovery, independent search strategies, family expansion, original CN claim extraction, compact local ranking | Still audit source coverage, patent kind, status, versions, missing text and truncation; no assumption of commercial-grade completeness. |

CNIPA's [PSS portal](https://pss-system.cponline.cnipa.gov.cn/conventionalSearch) supports free registration and search/download of China patents ([CNIPA answer](https://www.cnipa.gov.cn/jact/front/mailpubdetail.do?sysid=12&transactId=494044)). Official [IP data resource service](http://ipdps.cnipa.gov.cn/) provides registration-based access to catalogs and FTP downloads of released base data; [2024 service guide, item 28](https://www.cnipa.gov.cn/module/download/downfile.jsp?classid=0&filename=90e629cd05114970bb26ce028198002c.pdf), [2019 legal-status and review/invalidity datasets notice](https://www.cnipa.gov.cn/art/2019/11/18/art_75_132024.html). Inspect current catalog, fees, data dictionary, permitted uses, update dates and base/backfile availability. Do not assume complete corpus or universal public REST access. User obtains access directly; do not publish third-party data in GitHub, bypass login or scrape prohibited pages. Google Patents and Espacenet public UI are not a documented general free bulk Google Patents search API. Use permitted browsing, authorized export, not unofficial reverse-engineered endpoints.

## Function parity (not measured accuracy parity)

| Commercial capability | Free workflow |
|---|---|
| P002 Boolean search | PSS full-text/claims/IPC; EPO OPS CQL bibliographic search; BigQuery metadata; log query fields and exact results. |
| P008 semantic search / P081 hybrid | Query expansion with technical synonyms, local BM25 plus optional BGE-M3 dense vectors + reciprocal rank fusion; independent IPC/family/citation search; broad subsets of product features. |
| AI30 feature/means comparison | Local selective claim extraction, exact element and relation evidence, LLM claim chart with literal/equivalent/unknown labels and interactive question loop; no automatic legal clearance. |
| D201 patent text | CNIPA authorized grant PDF/XML, user exports from permitted sources, OCR/vision with original page validation; do not substitute US/WO claim text. |
| Family, citation, legal event | EPO OPS family/citations and legal events, BigQuery family grouping, verify CN divisionals and latest grant/invalidity/status with CNIPA. Never collapse family before CN version review. |
| Commercial indexing/enrichment | Local data normalization and indexing; limited to what is actually imported. No automatic comprehensive Chinese semantic index, status curation or patent-language translation promised. |

## F1 — EPO OPS documented API

[EPO OPS](https://www.epo.org/en/searching-for-patents/data/web-services/ops): registration/OAuth, XML API, up to 4 GB/week free, verify throttling and terms. [Coverage FAQ](https://www.epo.org/en/service-support/faq/searching-patents/open-patent-services/coverage/what-coverage-full-text) does not list CN as supported for structured claims/descriptions. [Reference guide](https://link.epo.org/web/ops_v3.2_documentation_-_version_1.3.19_en.pdf). Use secret environment variables EPO_OPS_KEY/EPO_OPS_SECRET, not prompts or repository. CLI defaults to no call:
```sh
python scripts/epo_ops.py search --query 'pn=CN AND ti=valve' --start 1 --end 25
python scripts/epo_ops.py family --docdb CN.123456789.B
```
Number above is illustrative, not a real verified candidate. Confirm CQL in current docs/test UI; search by broad English/Chinese equivalents in supported fields and IPC (do not interpret title-only as claims search). With explicit external-disclosure authorization and registered free quota, append `--execute --raw-output batch01.xml` (new path) to issue exactly one data request plus auth, record raw XML, quota headers and provider totals. For IDs from raw, check that hit roles, country, kind, original versions and application IDs are correct; CLI intentionally reports all document-ID roles, not hit counts. Large queries must be partitioned; do not mistake a range cap, 404, 429, XML fault, missing response or zero unsupported field hits for no patents. No automatic retries or quota top-ups. Track cumulative quota outside script; stop before free quota exhaustion.

## F2 — BigQuery metadata

[Public dataset access](https://docs.cloud.google.com/bigquery/public-data), [sandbox](https://docs.cloud.google.com/bigquery/docs/sandbox), [pricing](https://cloud.google.com/bigquery/pricing): first 1 TiB processed/month free, sandbox with no billing/card; 10 GiB storage free. Beyond allowance, usage on billing-enabled projects can incur fees. [Schema](https://github.com/google/patents-public-data/blob/master/tables/dataset_Google%20Patents%20Public%20Datasets.md) describes worldwide metadata and US full text, not CN claim text. [Archived repo](https://github.com/google/patents-public-data); inspect live table and freshness, no assumption of maintenance. Sample `assets/free-stack/bigquery_candidates.sql` is a metadata-only parameterized template, not executed live. First inspect `bq show --schema --format=prettyjson patents-public-data:patents.publications` if authorized; check region/schema/permissions. Example:
```sh
bq query --use_legacy_sql=false --dry_run --parameter='term:STRING:valve' --parameter='ipc_prefix:STRING:F16K' < assets/free-stack/bigquery_candidates.sql
# only after confirming schema, dry run bytes, remaining free quota, and disclosure authorization:
bq --format=prettyjson query --use_legacy_sql=false --maximum_bytes_billed=1000000000 --max_rows=1000 --parameter='term:STRING:valve' --parameter='ipc_prefix:STRING:F16K' < assets/free-stack/bigquery_candidates.sql > batch.json
```
The sample 1 GB local cap is deliberately conservative, not necessarily enough; do not raise absent user approval and free quota capacity. Check actual job result count vs exported rows; --max_rows is a presentation cap, not completeness. Repartition and export all relevant rows as needed; verify catalog schema, current date, missing country/kind/index attributes. Convert JSON array into JSONL one object per line, retain query and job metadata. Do not treat missing CN claims as zero hits.

## F3 — local search/data contract

Normalize any authorized source (CNIPA released bulk files, PSS/manual copies, PDF/OCR, EPO or SQL exports) to UTF-8 JSONL. Each record one distinct publication/version. For CSV use CSV reader with explicit header mapping; for XML use current provider data dictionary; for PDF/OCR capture original numbered claim text and page locator, verify OCR manually. Never invent missing claims or classify unknown kinds as designs. Example synthetic records in `assets/free-stack/synthetic.jsonl`. Required fields `publication_id`, `country`, `patent_type` (invention/utility_model/design or unknown), `source`, `source_ref`. Optional `application_id`, `family_id`, `version`, `ipc` (array), `title`, `abstract`, `claims` (array of objects number/text/locator, all strings); preserve original claim numbers and dependencies; source/version/date and OCR confidence separately. No authoritative patent validity status inferred. Include metadata-only rows even when claim text absent; mark unknown country/kind for resolution.

```sh
python scripts/free_patent_search.py search assets/free-stack/synthetic.jsonl --query '阀门 连杆 联动' --limit 2 --ledger ranked.jsonl
python scripts/free_patent_search.py detail assets/free-stack/synthetic.jsonl SYNTH-CN-U1
# optional, after explicit user installs local model and dependencies:
python scripts/free_patent_search.py search assets/free-stack/synthetic.jsonl --query '压力变化触发连杆位移' --semantic-model /local/models/bge-m3
```
No network, stdlib default, portable CLI. CJK unigram/bigram + words BM25; optional IPC prefix keeps unclassified records for review. Optional sentence-transformers locally provisioned [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) (MIT model card, multilingual), local directory only, trust_remote_code=False, passages chunked, max cosine score and RRF with lexical ranking. Optional dependency/model install and compute separate; no mandatory paid LLM or vector DB; optional branch not live-tested without model. Store model/version/hash if used. Avoid whole-product-only embeddings; run each feature group and its subsets. Local code operates in memory for manageable candidate corpora; for nationwide bulk indexing, use permitted data import into SQLite FTS5 with validated CJK tokenizer or a dedicated local search engine, not provided as a prebuilt nationwide database. BM25 can miss synonym-only claims, and dense models can miss directional containment. No reduction in legal review of material claim alternatives.

Return compact rank/IDs, counts, page bounds, source pointers, missing claim counts, type uncertainty and corpus hash. Store full candidate ledger outside skill, fetch selected original claims on demand. The ledger contains ranked candidates, not rejected zero-score rows; audit those from source; unknown type, missing claims, unreviewed tail and stale corpus remain gaps. No LLM context spent on repetitive full PDFs; measure tokens from actual same-task baseline rather than promise percentage savings.

## Integrated interactive loop and stop

1. Ask: free external access available? private product data allowed to leave machine? official portal/export available? preferred depth and budget? Choose F0–F4; if only local shortlist, define limited universe.
2. Search each feature and coupling via broad terms (including claims in PSS), independent IPC/citations/family. Preserve results and lineage; import known grants before ranking.
3. Retrieve CN grant versions and original claims; when a linkage or condition is material, show exact claim number and ask user a targeted implementation question. Reopen affected queries on answer. Retrieve status and relevant invalidity decisions officially; pending applications separate.
4. Record actual corpus coverage, field coverage, known-item recall, unreviewed ranges, missing text, unknown kind, latest update and unresolved status. Compare with baseline using same buckets/date and recall of material known grants, result/claim completeness, precision of top ranks, token/latency/fee, and false STOP rate. No benchmark on synthetic data establishes production equivalence.
5. Use existing stop protocol. If free sources suffice for scoped gates, STOP_SCOPED; qualified blocker STOP_BLOCKING; if CN originals inaccessible, truncated material results, source unavailable, or coverage unresolved, STOP_LIMITED for affected scope. Never require a commercial provider merely because it exists; only propose additional paid checks when a named evidence gap justifies them.
