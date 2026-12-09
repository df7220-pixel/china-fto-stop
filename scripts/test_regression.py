#!/usr/bin/env python3
"""Offline synthetic tests; no network, no actual patent data, no accuracy claim."""
import copy
import unittest
from check_search_gate import evaluate
from patsnap_rest import compact, validate

def ledger():
    def r(i,strategy,q,discovery=False):
        return dict(id=i,strategy=strategy,source="fictional",query=q,
                    executed=True,reviewed=True,truncated=False,material_discovery=discovery,
                    evidence_ref="fixture/"+i,result_count=2,reviewed_count=2)
    return dict(depth="standard",known_scope=True,coverage_complete=True,buckets=[dict(
        id="B1",material=True,coverage_note="CN technical",coverage_audit="known item and broad claim audit",
        covered_patent_types=["invention","utility_model"],unresolved_coverage_gaps=[],unreviewed_material_candidates=[],
        rounds=[r("1","keywords","a",True),r("2","classification","b"),r("3","citations","c")])])
class Gate(unittest.TestCase):
    def check(self,edit):
        d=ledger();edit(d);self.assertEqual(evaluate(d)["result"],"NOT_READY")
    def test_valid(self): self.assertEqual(evaluate(ledger())["result"],"STRUCTURAL_PASS")
    def test_quick(self):
        d=ledger();d["depth"]="quick"; self.assertEqual(evaluate(d)["result"],"SCREENING_ONLY")
    def test_discovery(self): self.check(lambda d:d["buckets"][0]["rounds"][-1].update(material_discovery=True))
    def test_truncated(self): self.check(lambda d:d["buckets"][0]["rounds"][-1].update(truncated=True))
    def test_duplicate(self): self.check(lambda d:d["buckets"][0]["rounds"][-1].update(query="b"))
    def test_missing_type(self): self.check(lambda d:d["buckets"][0].update(covered_patent_types=["invention"]))
    def test_design(self): self.check(lambda d:d["buckets"][0].update(covered_patent_types=["design"]))
    def test_unreviewed(self): self.check(lambda d:d["buckets"][0]["rounds"][-1].update(reviewed_count=1))
    def test_unknown_result_count(self): self.check(lambda d:d["buckets"][0]["rounds"][-1].update(result_count=None))
    def test_open_gap(self): self.check(lambda d:d["buckets"][0].update(unresolved_coverage_gaps=["database unavailable"]))
    def test_missing_record(self): self.check(lambda d:d["buckets"][0]["rounds"][-1].update(evidence_ref=""))
    def test_bad_depth(self): self.check(lambda d:d.update(depth=[]))
    def test_not_a_dict(self): self.assertEqual(evaluate(None)["result"],"NOT_READY")

class Provider(unittest.TestCase):
    def test_valid_p008(self):
        validate("P008",dict(text="mechanism",country=["CNA","CNB","CNU"],limit=20,offset=0))
    def test_invalid_p008(self):
        with self.assertRaises(ValueError): validate("P008",dict(text="test",country=["CND"]))
    def test_cap(self):
        with self.assertRaises(ValueError): validate("P008",dict(text="test",country=["CNA","CNB","CNU"],limit=100,offset=999))
    def test_family_collapse(self):
        with self.assertRaises(ValueError): validate("P002",dict(query_text="test",collapse_type="DOCDB"))
    def test_hybrid(self):
        validate("P081",dict(source="patent",search_strategy=["keyword","filter","semantic"],semantic_query="a lock moves",keywords=["lock"],filters={"jurisdiction":["CN"]}))
    def test_strategy_mismatch(self):
        with self.assertRaises(ValueError): validate("P081",dict(source="patent",search_strategy=["keyword","filter"],filters={"jurisdiction":["CN"]}))
    def test_failed_call(self):
        with self.assertRaises(ValueError): compact("P002",{"status":False,"error_code":1},{"limit":20})
    def test_compact(self):
        x=compact("P081",{"status":True,"error_code":0,"data":{"docs":[{"id":"fictional","title":"Lock","text":"x"*10000}],"total_hits":100,"returned_count":1}},{"limit":20})
        self.assertTrue(x["partial_or_unknown"]);self.assertEqual(x["returned_count"],1);self.assertNotIn("text",x["records"][0])
    def test_counts(self):
        with self.assertRaises(ValueError): compact("P002",{"status":True,"data":{"results":[],"result_count":100,"total_search_result_count":100}},{"limit":20})
    def test_detail(self):
        x=compact("D201",{"status":True,"data":[{"pn":"fictional","claims":[{"text":"original"}]}]},{}); self.assertFalse(x["claims_verified"])
    def test_ai30(self):
        x=compact("AI30",{"status":True,"data":{"docs":[{"similar_patent":{"pn":"fictional","means":[{"section":"claim","sn":1,"passage":"original"}]}}],"count":1}},{"limit":20})
        self.assertTrue(x["partial_or_unknown"]);self.assertEqual(x["records"][0]["passage_pointers"][0]["section"],"claim")

if __name__=="__main__": unittest.main()
