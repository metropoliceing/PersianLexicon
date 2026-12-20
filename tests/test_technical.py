import json
from pathlib import Path
import tempfile
import unittest

from lookup import Lexicon, normalize
from validate import iter_entries, validate

ROOT = Path(__file__).resolve().parents[1]


class TechnicalVocabulary(unittest.TestCase):
    def test_seed_coverage_and_provenance(self):
        seed = ROOT / "staging/technical_seed_20261221.jsonl"
        original = [json.loads(s) for s in seed.read_text(encoding="utf8").splitlines()]
        rows = [r for r in iter_entries(ROOT / "data")
                if r["id"].startswith("technical-")]
        self.assertCountEqual(
            [("technical." + r["domain"], r["term"], r["source"]) for r in original],
            [(r["domain"], r["canonical"], r["source"]) for r in rows])
        self.assertEqual(len({(r["domain"], normalize(r["canonical"])) for r in rows}),
                         len(original))

    def test_every_technical_form_is_searchable_in_its_domain(self):
        lex = Lexicon.from_directory(ROOT / "data")
        for row in iter_entries(ROOT / "data"):
            if not row["id"].startswith("technical-"):
                continue
            self.assertTrue(row["aliases"])
            for form in [row["canonical"], *row["aliases"]]:
                with self.subTest(form=form):
                    result = lex.lookup(form, domain=row["domain"], include_pending=True)
                    self.assertEqual([c["id"] for c in result["candidates"]], [row["id"]])
                    if row["review_status"] == "pending":
                        safe = lex.lookup(form, domain=row["domain"])
                        self.assertEqual(safe["status"], "review_required")
                        self.assertEqual(safe["candidates"], [])

    def test_bilingual_examples(self):
        lex = Lexicon.from_directory(ROOT / "data")
        for domain, query, expected in [
            ("network", "Firewall", "دیوار آتش"),
            ("concrete", "slump", "اسلامپ"),
            ("finance", "cash flow", "جریان نقدی"),
            ("project", "wbs", "ساختار شکست کار"),
            ("geotechnical", "OMC", "رطوبت بهینه"),
            ("electrical", "voltage drop", "افت ولتاژ"),
            ("mechanical", "pressure drop", "افت فشار"),
        ]:
            result = lex.lookup(query, domain="technical." + domain, include_pending=True)
            self.assertEqual(result["candidates"][0]["canonical"], expected)

    def test_invalid_file_is_rejected_before_lookup(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "broken.jsonl"
            for data in ["  ", "[]", "null", "{", "{}"]:
                path.write_text(data, encoding="utf8")
                with self.assertRaises(ValueError):
                    validate(folder)
                with self.assertRaises(ValueError):
                    Lexicon.from_directory(folder)
