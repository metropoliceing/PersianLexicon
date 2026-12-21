"""Exercise the authored Persian domain packs through the public lookup API."""
from collections import Counter
from pathlib import Path
import unittest

from lookup import Lexicon, normalize
from validate import iter_entries

DATA = Path(__file__).resolve().parents[1] / "data"


class PersianDomains(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = Lexicon.from_directory(DATA)
        cls.rows = [r for r in iter_entries(DATA) if r["id"].startswith("fa-")]

    def test_domain_coverage(self):
        counts = Counter(row["domain"] for row in self.rows)
        for domain in (
            "commerce.retail", "commerce.dining", "finance.billing", "project.field",
            "laboratory.asphalt", "laboratory.concrete", "laboratory.measurement",
            "laboratory.sample", "laboratory.soil", "software.remote", "speech.audio",
            "speech.recognition",
        ):
            self.assertGreaterEqual(counts[domain], 20, domain)

    def test_canonical_and_alias_round_trip(self):
        for row in self.rows:
            forms = [row["canonical"], *row["aliases"]]
            self.assertEqual(len(forms), len(set(map(normalize, forms))), row["id"])
            for term in forms:
                with self.subTest(term=term, domain=row["domain"]):
                    result = self.bank.lookup(term, domain=row["domain"], include_pending=True)
                    self.assertEqual([m["id"] for m in result["candidates"]], [row["id"]])
                    self.assertEqual(result["query"], term)
                    if row["review_status"] == "pending":
                        safe = self.bank.lookup(term, domain=row["domain"])
                        self.assertEqual(safe["candidates"], [])
                        self.assertEqual(safe["status"], "review_required")

    def test_cross_domain_abbreviation(self):
        result = self.bank.lookup("cbr", include_pending=True)
        self.assertEqual(result["status"], "ambiguous")
        domains = {item["domain"] for item in result["candidates"]}
        self.assertTrue({"contractor.civil.earthworks", "laboratory.soil"} <= domains)
        scoped = self.bank.lookup("سی بی آر", domain="laboratory.soil", include_pending=True)
        self.assertEqual(scoped["candidates"][0]["canonical"], "نسبت باربری کالیفرنیا")

    def test_persian_and_english_variants(self):
        for query, expected in [
            ("اي اس آر", "بازشناسی خودکار گفتار"),
            ("Sample RATE", "نرخ نمونه‌برداری"),
            ("كنترل موس", "کنترل ماوس"),
            ("پیش غذا", "پیش‌غذا"),
            ("شماره فاکتور", "شماره صورتحساب"),
            ("Marshall flow", "روانی مارشال"),
        ]:
            result = self.bank.lookup(query, include_pending=True)
            self.assertIn(expected, [m["canonical"] for m in result["candidates"]])
