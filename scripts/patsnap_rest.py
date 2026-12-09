#!/usr/bin/env python3
"""Optional Patsnap REST adapter. Default dry run; zero automatic retries.
Only documented fixed endpoints. Never treats ranking as infringement evidence.
"""
import argparse
import hashlib
import json
import os
import sys
import urllib.request
import urllib.error
from pathlib import Path

BASE = "https://connect.zhihuiya.com"
ENDPOINTS = {
    "P002": "/search/patent/query-search-patent/v2",
    "P008": "/search/patent/semantic-search-patent",
    "P081": "/search-agent/rag/v4/search",
    "AI30": "/search/patent/similar-patent-comparison",
    "D201": "/jdf/patent_detail_text",
}
FIELDS = ("pn", "patent_number", "patent_id", "id", "apno", "apdt", "pbdt",
          "authority", "jurisdiction", "title", "ipc", "legal_status",
          "relevancy", "score", "current_assignee", "assignees", "url")

def validate(op, payload):
    if not isinstance(payload, dict):
        raise ValueError("Request must be JSON object")
    if op == "D201":
        vals = [payload.get(k) for k in ("patent_id", "patent_number")]
        if sum(v is not None for v in vals) != 1 or not any(isinstance(v,str) and v.strip() for v in vals):
            raise ValueError("D201: supply exactly one nonempty patent_id or patent_number")
        if max(len(v.split(",")) for v in vals if isinstance(v,str)) > 100:
            raise ValueError("D201 max100 IDs; use selective details")
        return
    cap = {"P002":20000, "P008":1000, "P081":1000, "AI30":20}[op]
    page = {"P002":1000, "P008":1000, "P081":100, "AI30":20}[op]
    limit, offset = payload.get("limit",20), payload.get("offset",0)
    if type(limit) is not int or type(offset) is not int or not 1 <= limit <= page or offset < 0 or offset + limit > cap:
        raise ValueError("Invalid pagination or provider depth cap")
    if op == "P002":
        if not isinstance(payload.get("query_text"),str) or not 0 < len(payload["query_text"]) <= 12000:
            raise ValueError("P002 requires query_text; validate Analytics syntax and CN technical filters")
        if payload.get("collapse_type","ALL") != "ALL":
            raise ValueError("Use ALL initially; do not silently collapse CN claims")
    elif op == "P008":
        if not isinstance(payload.get("text"),str) or not payload["text"].strip():
            raise ValueError("P008 requires technical text")
        if set(payload.get("country",[])) != {"CNA","CNB","CNU"}:
            raise ValueError("P008 needs CN A/B/U filters; no designs")
    elif op == "P081":
        s = payload.get("search_strategy")
        if not isinstance(s,list) or not s or set(s) - {"keyword","semantic","filter"} or len(s)!=len(set(s)):
            raise ValueError("P081 invalid strategy")
        if payload.get("source") != "patent" or "filter" not in s or not isinstance(payload.get("filters"),dict) or payload["filters"].get("jurisdiction") != ["CN"]:
            raise ValueError("P081 technical adapter requires source=patent and CN jurisdiction filter")
        for strategy,key,kind in (("semantic","semantic_query",str),("keyword","keywords",list)):
            if (strategy in s) != (key in payload) or (key in payload and (not isinstance(payload[key],kind) or not payload[key])):
                raise ValueError("P081 strategy/parameter mismatch")
        if "keywords" in payload and (len(payload["keywords"])>15 or not all(isinstance(x,str) and x.strip() for x in payload["keywords"])):
            raise ValueError("P081 keyword limits")
    elif op == "AI30":
        if payload.get("country") != ["CN"] or offset != 0:
            raise ValueError("AI30 requires country CN; no pagination")
        if not isinstance(payload.get("tech_means"),str) or not 50 <= len(payload["tech_means"]) <= 2000:
            raise ValueError("AI30 tech_means 50–2000 characters")
        if "tech_effect" in payload and (not isinstance(payload["tech_effect"],str) or not 10 <= len(payload["tech_effect"]) <= 2000):
            raise ValueError("AI30 optional tech_effect 10–2000 characters")

def compact(op, response, payload):
    """Manifest only; does not prove completeness, kind, current status or coverage."""
    if not isinstance(response,dict):
        raise ValueError("Invalid vendor response")
    success = response.get("status") is True or (op == "P081" and response.get("status") == "success")
    if not success or response.get("error_code",0) != 0:
        raise ValueError("Vendor response error; inspect authorized raw file, do not count zero hits")
    d = response.get("data")
    if op=="D201":
        if not isinstance(d,list) or not all(isinstance(r,dict) and r.get("pn") for r in d):
            raise ValueError("Unexpected D201 schema or missing publication identity")
        return {"returned_count":len(d),"records":[{"pn":r.get("pn"),"claims_present":bool(r.get("claims")),"fields":sorted(r)} for r in d if isinstance(r,dict)],"claims_verified":False}
    if not isinstance(d,dict):
        raise ValueError("Unexpected response data")
    rows=d.get("docs" if op in ("P081","AI30") else "results")
    if not isinstance(rows,list) or not all(isinstance(x,dict) for x in rows):
        raise ValueError("Unexpected result schema")
    results=[]
    for row in rows:
        if op=="AI30":
            row=row.get("similar_patent",{})
            if not isinstance(row,dict):
                raise ValueError("Unexpected AI30 candidate")
            item={k:row[k] for k in FIELDS if k in row}
            item["passage_pointers"]=[{k:p[k] for k in ("section","sn","score") if k in p}
                for group in ("means","efficacy") for p in (row.get(group) if isinstance(row.get(group),list) else []) if isinstance(p,dict)]
        else:
            item={k:row[k] for k in FIELDS if k in row}
        if not any(item.get(k) for k in ("pn","patent_number","patent_id","id")):
            raise ValueError("Candidate missing identity")
        results.append(item)
    total=d.get("total_search_result_count",d.get("total_hits",d.get("count")))
    count=d.get("result_count",d.get("returned_count",len(results)))
    offset=payload.get("offset",0)
    cap={"P002":20000,"P008":1000,"P081":1000,"AI30":20}[op]
    if type(count) is not int or count!=len(results) or (total is not None and (type(total) is not int or total < count)):
        raise ValueError("Inconsistent result counts")
    return {"total_reported":total,"returned_count":count,"offset":offset,
            "next_offset":offset+count,"provider_cap":cap,
            "partial_or_unknown":total is None or offset+count<total or op in ("AI30","P008","P081"),
            "requires_review":True,"records":results}

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url,code,"Redirect blocked",headers,fp)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("operation",choices=ENDPOINTS)
    p.add_argument("request",help="JSON path or '-' for stdin")
    p.add_argument("--execute",action="store_true")
    p.add_argument("--confirm-paid",action="store_true")
    p.add_argument("--raw-output",type=Path)
    args=p.parse_args()
    try:
        payload=json.load(sys.stdin) if args.request=="-" else json.loads(Path(args.request).read_text(encoding="utf-8"))
        validate(args.operation,payload)
        endpoint=BASE+ENDPOINTS[args.operation]
        if not args.execute:
            print(json.dumps({"execution":"DRY_RUN","endpoint":endpoint,"request_validated":True,
                  "network_calls":0,"requires_paid_and_disclosure_authorization":True},ensure_ascii=False))
            return 0
        if not args.confirm_paid or args.raw_output is None:
            raise ValueError("Live requires explicit paid/data disclosure authorization, --confirm-paid, --raw-output")
        key=os.environ.get("ZHIHUIYA_API_KEY")
        if not key:
            raise ValueError("Missing ZHIHUIYA_API_KEY in secure environment")
        if args.raw_output.exists() or not args.raw_output.parent.is_dir():
            raise ValueError("Raw path must be new, within authorized existing project directory")
        req=urllib.request.Request(endpoint,data=json.dumps(payload,ensure_ascii=False).encode(),headers={"Authorization":"Bearer "+key,"Content-Type":"application/json","Accept":"application/json"},method="POST")
        opener=urllib.request.build_opener(NoRedirect())
        with opener.open(req,timeout=60) as res:
            raw=res.read(32*1024*1024+1)
        if len(raw)>32*1024*1024:
            raise ValueError("Response over safety limit; narrow next request, do not retry automatically")
        with args.raw_output.open("xb") as f:
            f.write(raw)
        result=compact(args.operation,json.loads(raw),payload)
        result.update({"execution":"EXECUTED","endpoint":endpoint,"raw_path":str(args.raw_output),
                       "sha256":hashlib.sha256(raw).hexdigest(),"response_bytes":len(raw),"official_status_verified":False})
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except (ValueError,TypeError,OSError,urllib.error.URLError) as exc:
        # Avoid printing untrusted server error bodies, paths or secrets.
        msg = str(exc) if isinstance(exc,ValueError) else type(exc).__name__
        print(json.dumps({"execution":"ERROR","reason":msg,"network_result_not_quiet":True},ensure_ascii=False))
        return 1

if __name__=="__main__":
    sys.exit(main())
