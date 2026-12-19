import unittest,tempfile,json
from pathlib import Path
from validate import validate
class TestData(unittest.TestCase):
    def test_seed(self):
        self.assertGreater(validate(Path(__file__).resolve().parents[1]/"data"),0)
    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            entry=dict(id="x",domain="test",canonical="واژه",aliases=[],source="original",review_status="pending")
            (Path(d)/"x.jsonl").write_text((json.dumps(entry)+"\n")*2)
            with self.assertRaises(ValueError): validate(d)
