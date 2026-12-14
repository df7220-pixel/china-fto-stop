# Structure experiment 12

Run python eval/test_local12.py for offline paired counts and extraction tests.
The corpus, BGE model, protected prefix and limitations are as in local11.md.
No candidate expansion or legal inference. Seed 12 draws 1024 unique triples
excluding the 512 and 1024 previously scored queries. Seed 13 draws a further
512 excluding all three prior sets. Document pool is shared. Same-source
phrasing may favor character matching. These are paired text retrieval tasks,
not independent patent cases. No claim of full patent or country coverage.

All supplementary arms keep 6 of 10 or 20 of 30 whole-query hits, then fill
from the mean of each query clause's best relationship-window cosine, with a
fixed 0.05 times binary TF-IDF cosine bonus for the chosen lexical channel.
No score tuning. The whole arm just continues its original list. Primary
cutoff 30. Per-budget rank 0 denotes a miss. Counts are paired by query.

The extractor in variants/recall/structure12.py groups predicate synonyms and
uses short nearby strings as tentative arguments. Names are overlapping
character pairs in argument strings. Relations ignore arguments. Bound labels
combine role, relation and pairs of characters, plus endpoint hints. Unbound
averages name and relation scores separately. Abstract drops literal names,
retaining complete-edge predicates and pairs of roles sharing an exact node.
Combo averages bound and abstract. These are heuristics, not resolved entities,
full graphs or a verified analysis of claim relationships. Only 132/1024 queries
produced a linked pair. 800 had at least one two-ended edge. The generic control
was added after the first comparison. It uses adjacent Chinese or alphanumeric
pairs across the same visible text, not just argument spans.

| Main sample | @10 | @30 | @30 gains/losses vs window |
|---|---:|---:|---:|
| whole |619|706|13/59|
| window |671|752|0/0|
| names |681|760|9/1|
| relations |669|749|5/8|
| bound |675|757|6/1|
| abstract |661|746|5/11|
| unbound |674|756|8/4|
| combo |670|752|6/6|
| generic (exploratory) |687|765|13/0|

At 30 bound vs unbound changed 5 gains and 4 losses. Exact paired binomial
tests printed by the audit are nominal and uncorrected across comparisons.

Rebuild externally with the inputs described in local10.md and local11.md.
Run local10.py index, local11.py index, then local12.py in modes queries,
run, validate, cases in that order. The last mode requires the prior private
working copies of the public web snippets. Cases use sorted publication indices
as in cases11, stored before prefix protection. Reruns check existing ranks.

## Frozen replication

| 512 new queries | @10 | @30 |
|---|---:|---:|
| whole |316|350|
| window |337|377|
| names |340|377|
| relations |337|370|
| bound |339|378|
| abstract |332|376|
| generic |343|380|
| unbound |340|375|
| combo |338|378|

At 30 generic gained 3 and lost 0 versus window (nominal p=.25).
No firm incremental benefit from explicit binding or generic matching.
Among 15 known cases in 2079 publications, whole got 2/15 and 4/15 at
10 and 30. Every supplement got 3/15 and 5/15. Only five targets present.
No default change. Prioritize broader coverage and independent product wording.
