"""Two-stage offline known-item regression. Never infers clearance."""
import json
import re
import sys
from pathlib import Path

from free_patent_search import search

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "quality"
OUT = ROOT / "quality-output"


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def save(name, obj):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf8")


def retrieve():
    results = {}
    for case in read(DATA / "questions.json"):
        name = case["case"]
        if name in results or not case["queries"]:
            raise ValueError("duplicate or empty case")
        rows = results[name] = []
        for query in case["queries"]:
            if not query.strip() or re.search(r"(?i)CN\s*\d|\d{7}", query):
                raise ValueError("query contains an identifier or is empty")
            r = search(DATA / case["corpus"], query, limit=200)
            rows.append(dict(query=query, corpus_sha256=r["corpus_sha256"],
                             eligible=r["eligible_count"], partial=r["partial_page"],
                             ranking=[x["publication_id"] for x in r["records"]]))
    save("rankings.json", results)


def score(results, answers):
    if not answers or set(results) != set(answers):
        raise ValueError("missing or unmatched cases")
    report = []
    for case, a in answers.items():
        k, deadline = a["k"], a["deadline"]
        rounds = results[case]
        if not (1 <= k <= 200 and 1 <= deadline <= len(rounds) and a["targets"]):
            raise ValueError("invalid benchmark configuration")
        for target in a["targets"]:
            ranks = [r["ranking"].index(target)+1 if target in r["ranking"] else None
                     for r in rounds]
            first = next((i for i, rank in enumerate(ranks, 1) if rank and rank <= k), None)
            report.append(dict(case=case, target=target, ranks=ranks, first_top_k=first,
                               k=k, deadline=deadline, passed=first is not None and first <= deadline))
    return report


def evaluate():
    report = score(read(OUT / "rankings.json"), read(DATA / "answers.json"))
    save("scores.json", report)
    lines = ["## Known-item regression (local titles only)", "",
             "|Case|Known item|Ranks by round|First top K|Deadline|Result|",
             "|---|---|---|---|---|---|"]
    for r in report:
        ranks = " / ".join(str(x or "-") for x in r["ranks"])
        lines.append(f"|{r['case']}|{r['target']}|{ranks}|{r['first_top_k']} (K={r['k']})|"
                     f"{r['deadline']}|{'PASS' if r['passed'] else 'FAIL'}|")
    lines += ["", "Fixed fixture only. No inference about FTO clearance or population recall."]
    text = "\n".join(lines)+"\n"
    (OUT / "summary.md").write_text(text, encoding="utf8")
    print(text)
    if not all(r["passed"] for r in report):
        raise SystemExit(1)


if __name__ == "__main__":
    {"retrieve": retrieve, "score": evaluate}[sys.argv[1]]()
