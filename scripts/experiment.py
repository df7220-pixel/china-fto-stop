"""Fixed factorial sensitivity analysis. No live search or inference of real recall."""
import csv
import itertools
import re
import sys
from collections import Counter
from quality import DATA, OUT, read, save
from free_patent_search import search


def rank():
    out = {}
    for case, cfg in read(DATA / "variants.json").items():
        out[case] = {}
        for family in "ABC":
            terms = cfg[family]
            if len(set(terms)) != 4:
                raise ValueError("four distinct variants required")
            for i, q in enumerate(terms):
                if re.search(r"(?i)CN\s*\d|\d{7}", q):
                    raise ValueError("identifier in query")
                result = search(DATA / cfg["corpus"], q, limit=200)
                if result["partial_page"]:
                    raise ValueError("expand pagination before using larger corpora")
                out[case][family+str(i+1)] = dict(query=q, sha=result["corpus_sha256"],
                    ids=[r["publication_id"] for r in result["records"]])
    save("variant-ranks.json", out)


def unique_budget(lists, budget=6):
    chosen = set()
    for i in range(max(map(len, lists), default=0)):
        for row in lists:
            if i < len(row):
                chosen.add(row[i])
                if len(chosen) == budget:
                    return chosen
    return chosen


def evaluate():
    ranks, key = read(OUT / "variant-ranks.json"), read(DATA / "variant-key.json")
    if set(ranks) != set(key) or not ranks:
        raise ValueError("case mismatch")
    trials, stats, budgets = [], [], []
    for case, queries in ranks.items():
        target = key[case]
        counts = Counter()
        for choices in itertools.product(range(1,5), repeat=3):
            codes = [c+str(i) for c,i in zip("ABC", choices)]
            for order in itertools.permutations(codes):
                ids = [queries[k]["ids"] for k in order]
                pos = [r.index(target)+1 if target in r else 0 for r in ids]
                path = "".join(x[0] for x in order)
                for k in (1, 3, 5, 10):
                    first = next((i for i,p in enumerate(pos,1) if 0 < p <= k), 0)
                    counts[path,k,first] += 1
                    trials.append([case, *order, *pos, k, first, len(set().union(*(r[:k] for r in ids)))])
                for n,k in ((1,6),(2,3),(3,2)):
                    pool = set().union(*(r[:k] for r in ids[:n]))
                    counts[n,"hit"] += int(target in pool)
                    counts[n,"seen"] += len(pool)
                    unique = unique_budget(ids[:n])
                    counts[n,"full"] += int(len(unique) == 6)
                    counts[n,"unique"] += int(target in unique)
                    counts[n,"fair"] += int(len(unique)==6 and target in unique)
                if all(len(unique_budget(ids[:n]))==6 for n in (1,2,3)):
                    counts["paired"] += 1
                    for n in (1,2,3):
                        counts[n,"paired"] += int(target in unique_budget(ids[:n]))
        for path in itertools.permutations("ABC"):
            name = "".join(path)
            for k in (1,3,5,10):
                nums = [counts[name,k,i] for i in (1,2,3,0)]
                if sum(nums) != 64:
                    raise ValueError("incomplete grid")
                stats.append([case,name,k,*nums])
        for n in (1,2,3):
            budgets.append([case,n,6//n,counts[n,"hit"],384,round(counts[n,"seen"]/384,2),
                            counts[n,"unique"],counts[n,"full"],counts[n,"paired"],counts["paired"]])
    with (OUT / "paths.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w = csv.writer(f)
        w.writerow("case q1 q2 q3 rank1 rank2 rank3 k first_hit unique_reviewed".split())
        w.writerows(trials)
    save("sensitivity.json", dict(first_hits=stats, budgets=budgets))
    lines = ["## Query sensitivity","", "Zero rank = absent. Reused cases, not independent observations.",
             "", "|Case|Order|K|First 1|First 2|First 3|Miss|","|---|---|---|---|---|---|---|"]
    lines += ["|"+"|".join(map(str,r))+"|" for r in stats]
    lines += ["","|Case|Rounds|K|Hit|Paths|Mean unique titles|Refill hits|Full paths|Paired hits|Paired paths|","|---|---|---|---|---|---|---|---|---|---|"]
    lines += ["|"+"|".join(map(str,r))+"|" for r in budgets]
    with (OUT / "summary.md").open("a",encoding="utf8") as f:
        f.write("\n"+"\n".join(lines)+"\n")
    print([r for r in stats if r[1]=="ABC" or r[2]==5])
    print(budgets)


if __name__ == "__main__":
    {"rank":rank,"evaluate":evaluate}[sys.argv[1]]()
