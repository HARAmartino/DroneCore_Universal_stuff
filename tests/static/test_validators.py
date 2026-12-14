import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from validate_repository import balanced, unique, read_csv

class ValidationTests(unittest.TestCase):
    def test_valid_balance(self):
        self.assertTrue(balanced('(root (text "a (b)"))'))
        self.assertTrue(balanced('(root (text "a \\"b\\""))'))

    def test_invalid_balance(self):
        for value in ['(root', ')(root)', '(root "unterminated)']:
            with self.subTest(value=value):
                self.assertFalse(balanced(value))

    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            unique(["PA8", "PA8"], "pin")

    def test_csv_rejects_bad_width_and_header(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "test.csv"
            p.write_text("A,B\n1,2,3\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_csv(p, ["A", "B"])
            p.write_text("WRONG,B\n1,2\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_csv(p, ["A", "B"])

    def test_csv_accepts_utf8_bom(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "test.csv"
            p.write_text("A,B\n1,2\n", encoding="utf-8-sig")
            self.assertEqual(read_csv(p, ["A", "B"]), [{"A":"1","B":"2"}])

if __name__ == "__main__":
    unittest.main()
