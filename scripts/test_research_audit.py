"""CP-10 structural regression and negative cases (no hardware or network)."""
import copy
import unittest

from research_audit import audit, load_inputs


class ResearchAuditTests(unittest.TestCase):
    def setUp(self):
        self.inputs = load_inputs()

    def check(self):
        return audit(*self.inputs)

    def test_registered_data(self):
        result = self.check()
        self.assertTrue(result["review_only"])
        self.assertEqual(result["received_reports"], len(self.inputs[0]["reports"]))
        self.assertEqual(result["declared_independent_models"],
                         self.inputs[0]["declared_independent_model_count"])
        self.assertEqual(result["open_items"], len(self.inputs[1]["items"]))
        self.assertEqual(result["known_open_issues_linked"], len(self.inputs[5]))

    def test_duplicate_receipt(self):
        self.inputs[0]["reports"].append(copy.deepcopy(self.inputs[0]["reports"][0]))
        with self.assertRaises(ValueError):
            self.check()

    def test_wrong_baseline(self):
        self.inputs[0]["reports"][0]["design_baseline"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "wrong report baseline"):
            self.check()

    def test_wrong_blob(self):
        self.inputs[0]["reports"][0]["blob"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "manifest identity mismatch"):
            self.check()

    def test_wrong_model(self):
        self.inputs[0]["reports"][0]["service"] = "synthetic"
        with self.assertRaisesRegex(ValueError, "report model metadata mismatch"):
            self.check()

    def test_followup_not_independent(self):
        r = next(r for r in self.inputs[0]["reports"] if r["role"] == "followup")
        r["independence"] = "independent"
        with self.assertRaisesRegex(ValueError, "followup needs parent"):
            self.check()

    def test_followup_missing_parent(self):
        r = next(r for r in self.inputs[0]["reports"] if r["role"] == "followup")
        r["parent_id"] = "unknown"
        with self.assertRaisesRegex(ValueError, "followup needs parent"):
            self.check()

    def test_inflated_model_count(self):
        self.inputs[0]["declared_independent_model_count"] += 1
        with self.assertRaisesRegex(ValueError, "independent model count mismatch"):
            self.check()

    def test_wrong_submission_commit(self):
        self.inputs[0]["reports"][0]["submission_commit"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "comparison receipt mismatch"):
            self.check()

    def test_missing_comparison_receipt(self):
        self.inputs[0]["reports"].pop()
        with self.assertRaisesRegex(ValueError, "unregistered comparison receipt"):
            self.check()

    def test_unknown_requirement_gate_issue_cp(self):
        for key in ("requirements", "gates", "known_issues", "work_packages"):
            with self.subTest(key=key):
                inputs = copy.deepcopy(self.inputs)
                inputs[1]["items"][0][key].append("invalid")
                with self.assertRaisesRegex(ValueError, "invalid " + key):
                    audit(*inputs)

    def test_missing_open_issue_coverage(self):
        for item in self.inputs[1]["items"]:
            item["known_issues"] = []
        with self.assertRaisesRegex(ValueError, "known open issue coverage mismatch"):
            self.check()

    def test_no_unreviewed_closure(self):
        self.inputs[1]["items"][0]["status"] = "passed"
        with self.assertRaisesRegex(ValueError, "closure requires separate review"):
            self.check()

    def test_missing_source(self):
        self.inputs[1]["items"][0]["source"] = "no-such-file.md"
        with self.assertRaisesRegex(ValueError, "missing file"):
            self.check()


if __name__ == "__main__":
    unittest.main(verbosity=2)
