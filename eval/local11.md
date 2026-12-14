# Local retrieval 11

This is a ranking experiment only. No new IPC coverage, claims, clearance or stop inference.
Run python eval/test_local11.py for a dependency-free audit. Cases use the 2079
publication IDs of motor10 and local09 in sorted union order (zero-based).
Same application counts across all 15 known cards, including 10 absent targets:

| method | top 10 | top 30 |
|---|---:|---:|
| whole |2|4|
| feature mean on full text |3|5|
| whole on two windows |2|4|
| two-sided mean of best window per feature |4|5|
| equal whole and two-sided score |3|5|
| protected prefix plus two-sided |3|5|

Only five cases covered. Case 11 rose from outside 100 to 5 with two-sided scoring.
Case 14 fell from 11 to 27. Prior cases are known, excerpts depend on web queries.

## Paired text proxy

Data and model as local10.md. Seed 11, 1024 unique query triples excluding the
512 prior triples and row IDs. All 8000 output rows remain searchable. The paired
row always exists. No publication IDs, same-source phrasing and near duplicates
possible. The query consists of three clauses, not a lawyer's feature analysis.
Whole uses their exact concatenation. Full output truncated at 160 tokens including
special tokens. Within that prefix pick two 52-character spans near predicates,
preferring distinct trigger words per clause and starts at least 26 characters
apart. Use edge fallback for missing windows (64 no trigger spans, 1015 one,
6921 two). No inference of missing components. Each feature scores its best
window, then average across features. Protected lists reserve floor(2K/3)
whole results and fill from unique secondary hits. Separate lists for K=10,30.
Missing rank in these truncated lists uses 8001.

| strategy | top 10 | top 30 | gained / lost at 30 vs whole |
|---|---:|---:|---:|
| whole |590|680|0 / 0|
| query max |550|646|31 / 65|
| whole query vs windows |580|646|94 / 128|
| two-sided mean |532|607|84 / 157|
| equal blend |643|711|72 / 41|
| protected + query max |589|691|24 / 13|
| protected + two-sided |655|727|68 / 21|

Primary cutoff 30. Nominal paired exact binomial tests are descriptive,
uncorrected for multiple comparisons. Versus protected query max, protected
two-sided gains 67 and loses 31. Cases without any relation trigger in the
query lost 5 net hits (43 vs 48 of 71), an exploratory subgroup.

## Rebuild

Use external cwd and inputs as local10.md. Run local10.py index, then local11.py
with each of index, queries, run, edges, cases in order. Keep matching NPY files
together in a fresh directory. Cases require the three original local excerpt maps.
The reusable variants/recall/relations11.py search function accepts short texts
keyed by unique ID, card, list of features, normalized batch encoder and budget.
It returns selected IDs with one original text span per feature for manual review.
No texts or embeddings are committed. This is experimental, not a default change.

Post-hoc control replacing relation windows with the first and last 52
characters of the same token-limited prefix: protected top 10 hits 613,
protected top 30 hits 703. At 30 relation windows gain 51, lose 27 vs edges
(nominal p=0.00877). Window placement matters in this proxy. This does not
isolate predicate semantics from position, overlap or clause-selection effects.
