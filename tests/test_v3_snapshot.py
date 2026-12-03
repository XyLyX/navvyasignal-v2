import unittest,hashlib,json
from datetime import datetime,timezone
from v3_core.publication_snapshot import build_snapshot

class SnapshotTests(unittest.TestCase):
    def row(self,story="story-a",date=1):
        body=json.dumps({"claims":[{"text":"Fixture","sources":["https://example.org"]}]})
        return ("revision-"+story,story,"Fixture","europe",["markets_capital"],body,hashlib.sha256(body.encode()).hexdigest(),datetime(2026,12,date,tzinfo=timezone.utc))
    def test_deterministic_order(self):
        a,b=self.row(),self.row("story-b",2)
        self.assertEqual(build_snapshot([a,b]),build_snapshot([b,a]))
        self.assertEqual(json.loads(build_snapshot([a,b])[0])["entries"][0]["id"],"story-b")
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            build_snapshot([self.row(),self.row()])
    def test_hash(self):
        row=list(self.row());row[6]="0"*64
        with self.assertRaises(ValueError):
            build_snapshot([row])
    def test_empty(self):
        self.assertEqual(json.loads(build_snapshot([])[0])["entries"],[])
