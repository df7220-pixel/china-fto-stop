#!/usr/bin/env python3
"""Local, offline candidate ranking and selective evidence retrieval. Not an FTO conclusion."""
import argparse
import collections
import hashlib
import json
import math
import re
from pathlib import Path

def tokens(s):
    out = []
    for term in re.findall(r"[\u3400-\u9fff]+|[a-z0-9]+", s.lower()):
        if re.fullmatch(r"[\u3400-\u9fff]+", term):
            out.extend(term)
            out.extend(term[i:i+2] for i in range(len(term)-1))
        else:
            out.append(term)
    return out

def load(path):
    rows, excluded, unknown, seen = [], 0, [], set()
    for i, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        r = json.loads(line)
        if not isinstance(r, dict):
            raise ValueError(f"Line {i}: object required")
        pid = r.get("publication_id", "")
        if not isinstance(pid, str) or not pid or pid in seen:
            raise ValueError(f"Line {i}: missing/duplicate publication_id; preserve publication versions")
        seen.add(pid)
        if r.get("country") and r["country"] != "CN" or r.get("patent_type") == "design":
            excluded += 1
            continue
        if r.get("country") != "CN" or r.get("patent_type") not in ("invention", "utility_model"):
            unknown.append(pid)
            continue
        for k in ("source", "source_ref", "title", "abstract"):
            if not isinstance(r.get(k, ""), str):
                raise ValueError(f"Line {i}: {k} must be string")
        if not r.get("source") or not r.get("source_ref"):
            raise ValueError(f"Line {i}: source and source_ref required")
        claims = r.get("claims", [])
        ipc = r.get("ipc", [])
        if not isinstance(ipc, list) or not all(isinstance(x,str) for x in ipc):
            raise ValueError(f"Line {i}: invalid ipc")
        if not isinstance(claims, list) or any(not isinstance(c, dict) or not isinstance(c.get("text"),str) or not c["text"].strip() or not isinstance(c.get("locator"),str) or not c["locator"] or not isinstance(c.get("number"),str) or not c["number"] for c in claims):
            raise ValueError(f"Line {i}: claims require number/text/locator strings")
        rows.append(r)
    return rows, excluded, unknown

def rank(rows, query, ipc_prefix=None, semantic_model=None):
    qt = set(tokens(query))
    if not qt and not ipc_prefix:
        raise ValueError("Need searchable query or IPC prefix")
    texts = [r.get("title","")+" "+r.get("abstract","")+" "+" ".join(c["text"] for c in r.get("claims",[])) for r in rows]
    docs = [collections.Counter(tokens(t)) for t in texts]
    sizes = [sum(d.values()) for d in docs]
    avg = sum(sizes)/max(1,len(sizes)) or 1
    df = collections.Counter(k for d in docs for k in d if k in qt)
    # Optional IPC filter keeps unclassified candidates for audit; not silently discarded.
    eligible = [i for i,r in enumerate(rows) if not ipc_prefix or not r.get("ipc") or any(x.upper().replace(" ","").startswith(ipc_prefix.upper().replace(" ","")) for x in r["ipc"])]
    scores = {}
    for i in eligible:
        d = docs[i]
        score = sum(math.log(1+(len(docs)-df[k]+.5)/(df[k]+.5))*d[k]*2.2/(d[k]+1.2*(.25+.75*sizes[i]/avg)) for k in qt if d[k])
        # Exact phrases are additional evidence of relevance, not coverage.
        if query.strip() and query.lower() in texts[i].lower():
            score += 1.0
        scores[i] = score
    order = sorted(eligible,key=lambda i:(-scores[i],rows[i]["publication_id"]))
    matched = [i for i in order if scores[i] > 0 or ipc_prefix]
    if semantic_model and eligible:
        path = Path(semantic_model)
        if not query.strip():
            raise ValueError("Semantic ranking requires a nonempty text query")
        if not path.is_dir():
            raise ValueError("Provide installed local model directory; no model downloads")
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(str(path.resolve()), local_files_only=True, trust_remote_code=False)
        # Chunk long claims to reduce truncation; similarity is candidate priority only.
        chunks, owners = [], []
        for i in eligible:
            for start in range(0,max(1,len(texts[i])),600):
                chunks.append(texts[i][start:start+750]); owners.append(i)
        q = model.encode([query],normalize_embeddings=True)[0]
        vectors = model.encode(chunks,batch_size=16,normalize_embeddings=True)
        sem = {}
        for i,v in zip(owners,vectors):
            sem[i] = max(sem.get(i,-2),float(v @ q))
        sem_order = sorted(eligible,key=lambda i:(-sem[i],rows[i]["publication_id"]))
        fused = collections.Counter()
        for j,i in enumerate(matched): fused[i] += 1/(60+j+1)
        for j,i in enumerate(sem_order): fused[i] += 1/(60+j+1)
        matched = sorted(eligible,key=lambda i:(-fused[i],rows[i]["publication_id"]))
        scores = fused
    return matched, scores, len(eligible)

def search(path, query, limit=20, offset=0, ipc_prefix=None, semantic_model=None, ledger=None):
    if not 1 <= limit <= 200 or offset < 0:
        raise ValueError("limit 1–200, offset >= 0")
    rows, excluded, unknown = load(path)
    ranked, scores, eligible = rank(rows, query, ipc_prefix, semantic_model)
    def compact(i):
        r=rows[i]
        return {**{k:r.get(k) for k in ("publication_id","patent_type","title","family_id","source","source_ref","version")}, "score":round(scores[i],6),"has_claim_text":bool(r.get("claims"))}
    if ledger:
        # Refuse overwriting existing evidence; store all ranked IDs, not all claim text.
        with open(ledger,"x",encoding="utf-8") as f:
            for i in ranked:
                f.write(json.dumps(compact(i),ensure_ascii=False)+"\n")
    return dict(scope="supplied_corpus_only",coverage_proven=False,official_status_verified=False,
                corpus_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),
                query=query,ipc_prefix=ipc_prefix,mode="local_bm25_rrf" if semantic_model else "local_bm25",
                corpus_technical_count=len(rows),excluded_design_or_non_cn=excluded,
                unresolved_type_ids=unknown,without_claim_text=sum(not r.get("claims") for r in rows),
                eligible_count=eligible,matched_count=len(ranked),unranked_eligible_count=eligible-len(ranked),
                offset=offset,returned_count=len(ranked[offset:offset+limit]),partial_page=offset>0 or offset+limit<len(ranked),
                ledger=ledger,records=[compact(i) for i in ranked[offset:offset+limit]])

def detail(path, ids):
    rows, _, _ = load(path)
    lookup={r["publication_id"]:r for r in rows}
    missing=[i for i in ids if i not in lookup]
    return dict(scope="supplied_corpus_only",official_status_verified=False,missing_ids=missing,
                records=[lookup[i] for i in ids if i in lookup])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="op",required=True)
    s=sub.add_parser("search");s.add_argument("corpus");s.add_argument("--query",required=True)
    s.add_argument("--ipc-prefix");s.add_argument("--limit",type=int,default=20);s.add_argument("--offset",type=int,default=0)
    s.add_argument("--semantic-model");s.add_argument("--ledger")
    d=sub.add_parser("detail");d.add_argument("corpus");d.add_argument("ids",nargs="+")
    a=p.parse_args()
    try:
        if a.op=="detail":
            if len(a.ids)>20: raise ValueError("Detail maximum 20 IDs; use smaller batches")
            result=detail(a.corpus,a.ids)
        else: result=search(a.corpus,a.query,a.limit,a.offset,a.ipc_prefix,a.semantic_model,a.ledger)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except Exception as e:
        p.exit(2,f"Local operation failed (not zero results): {e}\n")
if __name__=="__main__": main()
