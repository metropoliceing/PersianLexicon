import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from lookup import Lexicon, Term, normalize

ROOT = Path(__file__).resolve().parents[1]
LOGISTICS = "contractor.logistics.inventory"
DOCUMENTS = "contractor.engineering.documents"


class TestLookup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lexicon = Lexicon.from_directory(ROOT / "data")

    def test_reservation_spelling(self):
        r = self.lexicon.lookup("موجودی رزرو شده", domain=LOGISTICS, include_pending=True)
        self.assertEqual(r["status"], "review_required")
        self.assertEqual(r["candidates"][0]["canonical"], "موجودی رزروشده")
        self.assertEqual(r["candidates"][0]["match_kind"], "alias")

    def test_arabic_letters_and_zwnj(self):
        r = self.lexicon.lookup("درخواست‌خريد", domain=LOGISTICS, include_pending=True)
        self.assertEqual(r["candidates"][0]["canonical"], "درخواست خرید")
        self.assertEqual(r["query"], "درخواست‌خريد")
        self.assertEqual(normalize("كار  جديد"), "کار جدید")

    def test_rfi_collision(self):
        r = self.lexicon.lookup("rfi", include_pending=True)
        self.assertEqual(r["status"], "ambiguous")
        self.assertEqual({x["canonical"] for x in r["candidates"]},
                         {"درخواست اطلاعات", "درخواست بازرسی"})

    def test_exact_domain_narrows_without_approval(self):
        r = self.lexicon.lookup("RFI", domain=DOCUMENTS, include_pending=True)
        self.assertEqual(r["status"], "review_required")
        self.assertEqual(r["candidates"][0]["canonical"], "درخواست اطلاعات")

    def test_other_acronym_collision(self):
        self.assertEqual(self.lexicon.lookup("PT", include_pending=True)["status"], "ambiguous")

    def test_default_withholds_pending(self):
        r = self.lexicon.lookup("RFI")
        self.assertEqual((r["status"], r["withheld_pending"], r["candidates"]),
                         ("review_required", 2, []))

    def test_strict_domain_never_falls_back(self):
        self.assertEqual(self.lexicon.lookup("RFI", domain=LOGISTICS,
                                             include_pending=True)["status"], "not_found")

    def test_does_not_rewrite_quantities_or_sentences(self):
        for query in ("۴٫۵", "PO-123", "PO صادر نشد", "درخواست خرید ۱۲ عدد"):
            r = self.lexicon.lookup(query, include_pending=True)
            self.assertEqual((r["status"], r["query"]), ("not_found", query))

    def test_unknown_and_empty(self):
        self.assertEqual(self.lexicon.lookup("xyz123")["status"], "not_found")
        with self.assertRaises(ValueError):
            self.lexicon.lookup(" \u200c ")

    def test_approved_and_pending_gate(self):
        a = Term("a", "test", "رسید", ("RCV", "rcv"), "original", "approved")
        b = Term("b", "other", "تحویل", ("RCV",), "original", "pending")
        self.assertEqual(Lexicon([a]).lookup("rcv")["status"], "matched")
        r = Lexicon([a, b]).lookup("rcv")
        self.assertEqual(r["status"], "review_required")
        self.assertEqual([t["id"] for t in r["candidates"]], ["a"])
        self.assertEqual(Lexicon([a, b]).lookup("rcv", include_pending=True)["status"], "ambiguous")
        self.assertEqual(Lexicon([a, b]).lookup("rcv", domain="test")["status"], "matched")

    def test_same_meaning_has_multiple_evidence_records_not_two_meanings(self):
        a = Term("a", "test", "رسید", ("RCV",), "original", "approved")
        b = Term("b", "test", "رسید", ("RCV",), "original", "approved")
        r = Lexicon([b, a]).lookup("rcv")
        self.assertEqual(r["status"], "matched")
        self.assertEqual([c["id"] for c in r["candidates"]], ["a", "b"])

    def test_cli_json_from_another_directory(self):
        with tempfile.TemporaryDirectory() as cwd:
            proc = subprocess.run([sys.executable, str(ROOT / "lookup.py"), "RFI",
                                   "--include-pending"], cwd=cwd, check=True, capture_output=True)
        r = json.loads(proc.stdout)
        self.assertEqual((r["schema_version"], r["status"]), (1, "ambiguous"))

    def test_cli_invalid_data_no_success_payload(self):
        with tempfile.TemporaryDirectory() as cwd:
            proc = subprocess.run([sys.executable, str(ROOT / "lookup.py"), "RFI",
                                   "--data", cwd], capture_output=True)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, b"")


if __name__ == "__main__":
    unittest.main()
