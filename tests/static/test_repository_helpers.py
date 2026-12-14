import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("validate_repository", ROOT / "scripts/validate_repository.py")
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)

class RepositoryChecks(unittest.TestCase):
    def test_balanced(self):
        self.assertTrue(v.balanced('(outer (inner "quoted ( text )"))'))
        self.assertFalse(v.balanced('(outer (inner)'))
        self.assertFalse(v.balanced(')'))
        self.assertFalse(v.balanced('(outer "unterminated)'))

    def test_unique(self):
        self.assertEqual(v.unique([1, 2], "sample"), {1, 2})
        with self.assertRaises(ValueError):
            v.unique([1, 1], "sample")

    def test_path_escape(self):
        with self.assertRaises(ValueError):
            v.repo_path("../outside")
