import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from v3_core.prepare_release import prepare

class ReleaseTests(unittest.TestCase):
    def test_release_gate(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/"source.json"
            dst=Path(d)/"public"/"snapshot.json"
            for entries in ([],[{"revision_id":"fixture"}]):
                raw=json.dumps({"schema":"v3-preview-1","entries":entries}).encode()
                src.write_bytes(raw)
                src.with_suffix(".sha256").write_text(hashlib.sha256(raw).hexdigest())
                self.assertEqual(prepare(src,dst),bool(entries))
                self.assertEqual(dst.exists(),bool(entries))
            src.with_suffix(".sha256").write_text("0"*64)
            with self.assertRaises(ValueError):
                prepare(src,dst)
