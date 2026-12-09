#!/usr/bin/env python3
"""Optional EPO OPS single-call helper; dry run unless explicitly authorized.
No CN claim-text endpoint: OPS structured claims do not cover CN.
"""
import argparse, base64, json, os, re, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

BASE="https://ops.epo.org/3.2"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def request_url(op, query=None, docdb=None, start=1, end=25):
    if op=="search":
        if not query or not 1<=start<=end<=2000 or end-start>=100:
            raise ValueError("Provide CQL and bounded range (<=100; tool cap 2000)")
        return BASE+"/rest-services/published-data/search/biblio?"+urllib.parse.urlencode({"q":query,"Range":f"{start}-{end}"})
    if not docdb or not re.fullmatch(r"CN\.[0-9]+\.[A-Z][0-9]?",docdb):
        raise ValueError("Use verified CN DOCDB country.number.kind")
    routes={"biblio":"/published-data/publication/docdb/"+docdb+"/biblio",
            "family":"/family/publication/docdb/"+docdb+"/biblio,legal",
            "legal":"/legal/publication/docdb/"+docdb}
    return BASE+"/rest-services"+routes[op]

def compact(raw):
    root=ET.fromstring(raw)
    tag=lambda e:e.tag.rsplit("}",1)[-1]
    if tag(root) not in ("world-patent-data",) or any(tag(e).lower() in ("fault","error") for e in root.iter()):
        raise ValueError("Unexpected OPS XML root; not zero hits")
    ids=set(); total=None
    for e in root.iter():
        if "total-result-count" in e.attrib:
            total=int(e.attrib["total-result-count"])
        if tag(e)=="document-id" and e.attrib.get("document-id-type")=="docdb":
            parts={tag(c):c.text for c in e}
            if all(parts.get(k) for k in ("country","doc-number","kind")):
                ids.add(".".join(parts[k] for k in ("country","doc-number","kind")))
        if tag(e)=="exchange-document" and all(e.get(k) for k in ("country","doc-number","kind")):
            ids.add(".".join(e.get(k) for k in ("country","doc-number","kind")))
    return {"document_ids_all_roles":sorted(ids),"provider_total":total,"scope":"EPO records; IDs may include citations/family, inspect raw XML to identify hit roles","official_cn_status_verified":False,"coverage_proven":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("op",choices=["search","biblio","family","legal"])
    p.add_argument("--query");p.add_argument("--docdb");p.add_argument("--start",type=int,default=1);p.add_argument("--end",type=int,default=25)
    p.add_argument("--execute",action="store_true");p.add_argument("--raw-output")
    a=p.parse_args()
    try:
        url=request_url(a.op,a.query,a.docdb,a.start,a.end)
        if not a.execute:
            print(json.dumps({"executed":False,"url":url,"note":"Dry run; no registration, disclosure or network request"},ensure_ascii=False))
            return
        if not a.raw_output or os.path.exists(a.raw_output):
            raise ValueError("Provide a new --raw-output path")
        key,secret=os.environ.get("EPO_OPS_KEY"),os.environ.get("EPO_OPS_SECRET")
        if not key or not secret: raise ValueError("Credentials unavailable")
        opener=urllib.request.build_opener(NoRedirect())
        basic=base64.b64encode((key+":"+secret).encode()).decode()
        auth=urllib.request.Request(BASE+"/auth/accesstoken",data=b"grant_type=client_credentials",headers={"Authorization":"Basic "+basic,"Content-Type":"application/x-www-form-urlencoded"})
        with opener.open(auth,timeout=30) as res:
            token=json.loads(res.read(65536))["access_token"]
        req=urllib.request.Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/ops+xml"})
        with opener.open(req,timeout=45) as res:
            raw=res.read(10*1024*1024+1)
            quota={k:v for k,v in res.headers.items() if k.lower().startswith(("x-throttling","x-individualquota","x-registeredquota","retry-after"))}
        if len(raw)>10*1024*1024: raise ValueError("Response exceeded local 10 MiB cap; narrow request")
        report=compact(raw)
        with open(a.raw_output,"xb") as f: f.write(raw)
        print(json.dumps(dict(report,executed=True,raw_output=a.raw_output,quota_headers=quota,request=url),ensure_ascii=False,indent=2))
    except Exception as e:
        # Don't print provider error bodies or any credential.
        p.exit(2,f"OPS operation failed (not zero results): {type(e).__name__}; inspect local configuration/status, do not retry blindly\n")
if __name__=="__main__": main()
