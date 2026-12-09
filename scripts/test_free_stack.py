"""Synthetic and mocked tests; no external calls."""
import json
import tempfile
import unittest
from pathlib import Path
from free_patent_search import search, detail, load
from epo_ops import request_url, compact
FIXTURE=Path(__file__).resolve().parent.parent/"assets/free-stack/synthetic.jsonl"

class Local(unittest.TestCase):
    def test_scope(self):
        r=search(FIXTURE,"阀门 连杆",limit=1)
        self.assertEqual(r["records"][0]["publication_id"],"SYNTH-CN-U1")
        self.assertTrue(r["partial_page"])
        self.assertEqual(r["excluded_design_or_non_cn"],1)
        self.assertEqual(r["unresolved_type_ids"],["SYNTH-CN-UNKNOWN"])
        self.assertEqual(r["without_claim_text"],2)
        self.assertFalse(r["coverage_proven"])
        self.assertNotIn("claims",r["records"][0])
    def test_preserve_versions(self):
        r=search(FIXTURE,"阀门 连杆")
        self.assertEqual({x["publication_id"] for x in r["records"]},{"SYNTH-CN-U1","SYNTH-CN-B1"})
        self.assertEqual(r["unranked_eligible_count"],1)
    def test_details(self):
        r=detail(FIXTURE,["SYNTH-CN-U1","SYNTH-CN-D1"])
        self.assertEqual(r["records"][0]["claims"][0]["locator"],"fixture/U1#claim1")
        self.assertEqual(r["missing_ids"],["SYNTH-CN-D1"])
    def test_ledger(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger"
            r=search(FIXTURE,"阀门",limit=1,ledger=p)
            self.assertEqual(len(p.read_text().splitlines()),r["matched_count"])
            with self.assertRaises(FileExistsError): search(FIXTURE,"阀门",ledger=p)
    def test_ipc(self):
        r=search(FIXTURE,"",ipc_prefix="F16K")
        self.assertEqual(r["eligible_count"],2)
    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"rows"
            p.write_text(FIXTURE.read_text()+FIXTURE.read_text())
            with self.assertRaises(ValueError):load(p)
    def test_invalid_claim(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"rows"
            r=json.loads(FIXTURE.read_text().splitlines()[0]);r["claims"]=[{"text":"broken"}]
            p.write_text(json.dumps(r));self.assertRaises(ValueError,load,p)
    def test_no_model_download(self):
        with self.assertRaises((ValueError,ImportError)):search(FIXTURE,"阀门",semantic_model="/nonexistent")

class OPS(unittest.TestCase):
    def test_url(self):
        self.assertIn("Range=1-25",request_url("search","pn=CN AND ti=valve"))
        self.assertIn("/family/publication/docdb/CN.123.B/biblio,legal",request_url("family",docdb="CN.123.B"))
    def test_reject(self):
        with self.assertRaises(ValueError): request_url("search","valve",start=1,end=2001)
        with self.assertRaises(ValueError): request_url("legal",docdb="https://other.org")
    def test_xml(self):
        r=compact(b'<world-patent-data><biblio-search total-result-count="37"><document-id document-id-type="docdb"><country>CN</country><doc-number>123</doc-number><kind>B</kind></document-id></biblio-search></world-patent-data>')
        self.assertEqual(r["document_ids_all_roles"],["CN.123.B"])
        self.assertEqual(r["provider_total"],37)
        self.assertFalse(r["coverage_proven"])
    def test_fault(self):
        with self.assertRaises(ValueError):compact(b'<fault>error</fault>')
if __name__=="__main__":unittest.main()
