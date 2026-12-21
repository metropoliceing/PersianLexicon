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
            "software.forms", "software.reports", "software.localization",
            "commerce.catalog", "commerce.delivery", "finance.cheques", "finance.payroll",
            "construction.masonry", "construction.finishes", "construction.formwork",
            "laboratory.aggregate", "laboratory.equipment", "project.procurement",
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

    def test_procurement_and_inventory_do_not_merge(self):
        for code, domain, spoken in [
            ("RFQ", "project.procurement", "آر اف کیو"),
            ("SKU", "commerce.catalog", "اس کی یو"),
        ]:
            result = self.bank.lookup(code, include_pending=True)
            self.assertEqual(result["status"], "ambiguous")
            self.assertIn("contractor.logistics.inventory",
                          {m["domain"] for m in result["candidates"]})
            scoped = self.bank.lookup(code.lower(), domain=domain, include_pending=True)
            self.assertEqual(len(scoped["candidates"]), 1)
            said = self.bank.lookup(spoken, domain=domain, include_pending=True)
            self.assertEqual(said["candidates"][0]["id"], scoped["candidates"][0]["id"])
            self.assertEqual(self.bank.lookup(code, domain="software.forms",
                                               include_pending=True)["status"], "not_found")

    def test_reference_numbers_are_not_lookup_commands(self):
        for query in ("شماره چک ۰۰۰۲", "کد پستی ۱۲۳۴۵۶۷۸۹۰", "SKU-005"):
            result = self.bank.lookup(query, include_pending=True)
            self.assertEqual(result["query"], query)
            self.assertEqual(result["status"], "not_found")

    def test_persian_and_english_variants(self):
        for query, expected in [
            ("اي اس آر", "بازشناسی خودکار گفتار"),
            ("آر تی ال", "راست به چپ"),
            ("پیوت تیبل", "جدول محوری"),
            ("شناسه صیادی", "شناسه صیادی"),
            ("جک زیر سقف", "جک سقفی"),
            ("دیتالاگر", "ثبت‌کننده داده"),
            ("Sample RATE", "نرخ نمونه‌برداری"),
            ("كنترل موس", "کنترل ماوس"),
            ("پیش غذا", "پیش‌غذا"),
            ("شماره فاکتور", "شماره صورتحساب"),
            ("Marshall flow", "روانی مارشال"),
        ]:
            result = self.bank.lookup(query, include_pending=True)
            self.assertIn(expected, [m["canonical"] for m in result["candidates"]])
