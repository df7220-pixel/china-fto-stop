"""Paired title/claim retrieval. Build from local numbered claims; CI scores locked rankings."""
import hashlib
import itertools
import json
import sys
from pathlib import Path

from quality import DATA, OUT, read, save
from free_patent_search import rank

MODES = ("title", "first", "claims", "combined")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def inputs():
    cfg = {**read(DATA/"variants.json"), **read(DATA/"held.json")}
    for case, q in cfg.items():
        corpus = [json.loads(line) for line in (DATA/q["corpus"]).read_text(encoding="utf-8-sig").splitlines() if line.strip()]
        yield case, q, corpus


def build(directory):
    result = {}
    for case, cfg, docs in inputs():
        fingerprints = {}
        for d in docs:
            key = d["publication_id"]
            entries = read(directory/(key+".json"))
            if not entries or not all(r["text"].strip() and r["label"].startswith("权项") for r in entries):
                raise ValueError(key)
            if len(set(r["label"] for r in entries)) != len(entries):
                raise ValueError("duplicate claim "+key)
            fingerprints[key] = [len(entries), digest(entries)]
            d["claims"] = entries
        runs = {}
        for mode in MODES:
            rows = [dict(publication_id=d["publication_id"],
                         title=d["title"] if mode in ("title", "combined") else "",
                         claims=[] if mode=="title" else d["claims"][:1] if mode=="first" else d["claims"])
                    for d in docs]
            runs[mode] = {}
            for family in "ABC":
                for i, query in enumerate(cfg[family], 1):
                    order, scores, _ = rank(rows, query)
                    groups = []
                    for score, indices in itertools.groupby(order, key=lambda j:round(scores[j], 9)):
                        groups.append([rows[j]["publication_id"] for j in indices])
                    runs[mode][family+str(i)] = groups
        # Equal-weight reciprocal rank fusion. Ties get the mean position.
        fused = {}
        for code in runs["first"]:
            values = {}
            for field in ("first", "claims"):
                pos = 1
                for group in runs[field][code]:
                    for pid in group:
                        values[pid] = values.get(pid, 0) + 1/(60+pos+(len(group)-1)/2)
                    pos += len(group)
            ordered = sorted(values, key=lambda x: -values[x])
            fused[code] = [list(g) for _,g in itertools.groupby(ordered, key=lambda x:round(values[x],12))]
        runs["fusion"] = fused
        # Store only rank intervals and document fingerprints, never the original claim bodies.
        keys = sorted(fingerprints)
        packed = {m:{c:[[keys.index(x) for x in group] for group in groups]
                     for c,groups in series.items()} for m,series in runs.items()}
        result[case] = dict(queries=digest(cfg), claims=fingerprints, modes=packed)
    save("claim-ranks.json", result)


def score(snapshot):
    targets = {**read(DATA/"variant-key.json"), **read(DATA/"held-key.json")}
    report = []
    detail = {}
    for case, cfg, docs in inputs():
        s = snapshot[case]
        ids = {d["publication_id"] for d in docs}
        target = targets[case]
        if s["queries"] != digest(cfg) or set(s["claims"]) != ids or target not in ids:
            raise ValueError("snapshot mismatch "+case)
        for mode in MODES + ("fusion",):
            results = {}
            for code, groups in s["modes"][mode].items():
                groups = [[sorted(ids)[x] for x in group] for group in groups]
                all_ids = sum(groups, [])
                if len(set(all_ids)) != len(all_ids) or not set(all_ids)<=ids:
                    raise ValueError("invalid ranking")
                if mode == "title":
                    order, scores, _ = rank(docs, cfg[code[0]][int(code[1])-1])
                    live = [[docs[j]["publication_id"] for j in group] for _,group in
                            itertools.groupby(order, key=lambda i:round(scores[i],9))]
                    if live != groups:
                        raise ValueError("title ranking drift: "+case+" "+code)
                pos = 1
                results[code] = [999,999]
                for group in groups:
                    if target in group:
                        results[code] = [pos, pos+len(group)-1]
                        break
                    pos += len(group)
            detail[case+"-"+mode] = results
            for k in (1,3,5,10):
                certain = possible = 0
                for path in itertools.product(*[[c+str(i) for i in range(1,5)] for c in "ABC"]):
                    certain += min(results[j][1] for j in path)<=k
                    possible += min(results[j][0] for j in path)<=k
                report.append([case,mode,k,certain,possible])
    save("claim-results.json",dict(counts=report,rank_intervals=detail))
    lines = ["## Title and claim comparison (locked ranking replay)", "",
             "|Case|Field|K|Guaranteed paths /64|Possible paths /64|","|---|---|---|---|---|"]
    lines += ["|"+"|".join(map(str,row))+"|" for row in report]
    OUT.mkdir(exist_ok=True)
    with (OUT/"summary.md").open("a",encoding="utf8") as stream:
        stream.write("\n"+"\n".join(lines)+"\n")
    print([r for r in report if r[2] in (3,5)])


if __name__ == "__main__":
    if sys.argv[1]=="build":
        build(Path(sys.argv[2]))
    elif sys.argv[1]=="score":
        score(read(Path(sys.argv[2]) if len(sys.argv)>2 else DATA/"claim-ranks.json"))
    else:
        raise SystemExit("build <directory> or score [snapshot]")
