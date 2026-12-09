#!/usr/bin/env python3
"""Conservative structural check for scoped search saturation; not a legal risk calculator."""
import argparse
import json
import sys


def evaluate(data):
    issues = []
    if not isinstance(data, dict):
        return {"gate": "G2", "result": "NOT_READY", "issues": ["Input must be an object."], "buckets": []}
    depth = data.get("depth", "standard")
    thresholds = {"quick": 1, "standard": 2, "deep": 3}
    if not isinstance(depth,str) or depth not in thresholds:
        issues.append("Unknown depth.")
        depth = "standard"
    q = data.get("quiet_rounds", thresholds[depth])
    if type(q) is not int or q < thresholds[depth]:
        issues.append("Quiet rounds below the selected depth default (use quick for screening).")
        q = thresholds[depth]
    if data.get("known_scope") is not True:
        issues.append("Scope not defined.")
    if data.get("coverage_complete") is not True:
        issues.append("Overall coverage not confirmed.")
    buckets = data.get("buckets")
    if not isinstance(buckets, list) or not buckets:
        issues.append("No bucket ledger.")
        buckets = []
    seen_buckets = set()
    results = []
    for b in buckets:
        if not isinstance(b, dict):
            issues.append("Invalid bucket record.")
            continue
        bid = b.get("id")
        if not isinstance(bid, str) or not bid or bid in seen_buckets:
            issues.append("Missing or duplicate bucket ID.")
            continue
        seen_buckets.add(bid)
        if b.get("material") is False:
            if not b.get("exclusion_reason"):
                issues.append(f"{bid}: excluded bucket without reason.")
            continue
        errors = []
        if b.get("material") is not True:
            errors.append("Materiality not confirmed.")
        if not b.get("coverage_audit"):
            errors.append("No coverage audit record (broad claims, seeds where available, exclusions/tail).")
        kinds=b.get("covered_patent_types")
        if not isinstance(kinds,list) or not kinds or any(k not in ("invention","utility_model") for k in kinds):
            errors.append("Declare covered technical patent kinds; design excluded.")
        elif len(set(kinds)) < 2 and not b.get("type_exclusion_reason"):
            errors.append("Narrow technical type coverage requires explicit reason.")
        if not b.get("coverage_note"):
            errors.append("No coverage note.")
        for k in ("unresolved_coverage_gaps", "unreviewed_material_candidates"):
            if b.get(k) != []:
                errors.append(f"{k} must explicitly be an empty list for closure.")
        rounds = b.get("rounds")
        if not isinstance(rounds, list) or not rounds:
            errors.append("No search rounds.")
            rounds = []
        quiet_strategies = set()
        valid_strategies = set()
        seen_round_ids = set()
        seen_queries = set()
        accepted = 0
        for r in rounds:
            valid = isinstance(r, dict)
            if valid:
                rid = r.get("id")
                strategy = r.get("strategy")
                source = r.get("source")
                query = r.get("query")
                valid = (all(isinstance(x, str) and x.strip() for x in (rid, strategy, source, query))
                         and rid not in seen_round_ids
                         and (source.strip().casefold(), " ".join(query.split()).casefold()) not in seen_queries
                         and isinstance(r.get("evidence_ref"),str) and bool(r["evidence_ref"].strip())
                         and type(r.get("result_count")) is int and r["result_count"] >= 0
                         and type(r.get("reviewed_count")) is int and r["reviewed_count"] == r["result_count"]
                         and r.get("executed") is True and r.get("reviewed") is True
                         and r.get("truncated") is False
                         and type(r.get("material_discovery")) is bool)
            if not valid:
                quiet_strategies.clear()
                continue
            seen_round_ids.add(rid)
            seen_queries.add((source.strip().casefold(), " ".join(query.split()).casefold()))
            strategy = strategy.strip().casefold()
            valid_strategies.add(strategy)
            accepted += 1
            if r["material_discovery"]:
                quiet_strategies.clear()
            else:
                quiet_strategies.add(strategy)
        if len(valid_strategies) < (1 if depth == "quick" else 2):
            errors.append("Fewer than two distinct valid discovery strategies.")
        if len(quiet_strategies) < q:
            errors.append(f"Only {len(quiet_strategies)} distinct quiet strategies after last discovery/invalid round; need {q}.")
        results.append({"id":bid,"accepted_rounds":accepted,"quiet_rounds":len(quiet_strategies),"issues":errors})
        issues.extend(f"{bid}: {x}" for x in errors)
    if not results:
        issues.append("No material buckets evaluated.")
    return {"gate":"G2","result":"NOT_READY" if issues else ("SCREENING_ONLY" if depth == "quick" else "STRUCTURAL_PASS"),
            "issues":issues,"buckets":results,
            "warning":"Structural check only; review real sources, independent strategies, coverage and all other legal gates. Not a risk conclusion."}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="Path to project search ledger JSON, or - for stdin")
    args = parser.parse_args()
    try:
        if args.input == "-":
            d = json.load(sys.stdin)
        else:
            with open(args.input, encoding="utf-8") as f:
                d = json.load(f)
        result = evaluate(d)
    except (OSError, ValueError) as e:
        result = {"gate":"G2","result":"NOT_READY","issues":[f"Input error: {e}"]}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["result"] in ("STRUCTURAL_PASS", "SCREENING_ONLY") else 1


if __name__ == "__main__":
    sys.exit(main())
