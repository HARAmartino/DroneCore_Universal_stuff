#!/usr/bin/env python3
"""Regression & integrity tests for DCU reusable G1-G8 simulation harness (dcu_sim_harness).

Verifies frozen Oracle spec, deterministic error-band grading logic, committed ngspice /
thermal PDE / SI / ARM-QEMU-RTA / G7 verification reports, and (when ngspice is installed)
live batch simulation reproducibility.
"""

from __future__ import annotations

import csv
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HARNESS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HARNESS_DIR))
import run_sim_suite as harness  # noqa: E402


class TestRevASimHarness(unittest.TestCase):
    def test_error_band_three_state_grading(self) -> None:
        self.assertEqual(harness.grade_error_band(2.8, 3.4, "<=", 3.6), "SATISFIED")
        self.assertEqual(harness.grade_error_band(3.7, 4.1, "<=", 3.6), "VIOLATED")
        self.assertEqual(harness.grade_error_band(3.2, 3.8, "<=", 3.6), "NOT_YET_KNOWN")
        self.assertEqual(harness.grade_error_band(4.5, 5.2, ">=", 4.4), "SATISFIED")
        self.assertEqual(harness.grade_error_band(3.8, 4.2, ">=", 4.4), "VIOLATED")
        self.assertEqual(harness.grade_error_band(4.2, 4.8, ">=", 4.4), "NOT_YET_KNOWN")

    def test_frozen_spec_and_netlists_exist(self) -> None:
        spec = json.loads((HARNESS_DIR / "specs/sim_limits_rev_a.json").read_text(encoding="utf-8"))
        self.assertTrue(spec["review_only"])
        self.assertFalse(spec["approved_for_manufacturing"])
        self.assertEqual(spec["release_status"], {"manufacturing": "HOLD", "energization": "HOLD", "flight": "HOLD"})
        self.assertEqual(len(spec["tests"]), 9)
        for t in spec["tests"]:
            tpl = HARNESS_DIR / t["netlist_template"]
            self.assertTrue(tpl.is_file(), f"Missing netlist template: {tpl}")
            self.assertGreaterEqual(len(t["corners"]), 2)
            self.assertTrue(t["oracle"]["source_doc"])

    def test_committed_ngspice_artifacts_consistent(self) -> None:
        res_path = HARNESS_DIR / "verification/sim_results_rev_a.json"
        csv_path = HARNESS_DIR / "verification/sim_runs_rev_a.csv"
        md_path = HARNESS_DIR / "verification/SIM_REPORT_REV_A.md"
        self.assertTrue(res_path.is_file() and csv_path.is_file() and md_path.is_file())

        data = json.loads(res_path.read_text(encoding="utf-8"))
        self.assertTrue(data["review_only"])
        self.assertFalse(data["approved_for_manufacturing"])
        self.assertEqual(data["counts"]["total"], 9)
        self.assertEqual(data["counts"]["VIOLATED"], 0)
        self.assertEqual(data["counts"]["SATISFIED"] + data["counts"]["NOT_YET_KNOWN"], 9)

        for r in data["results"]:
            if r["verdict"] == "NOT_YET_KNOWN":
                self.assertTrue(r["bench_handoff_required"])
                self.assertTrue(r["bench_stage"] and r["bench_tp"])

        # 9 tests x (1 nominal + 1 finer + 2 corners) = 36 runs
        with csv_path.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 36)

    def test_thermal_si_fw_comm_and_g1_g8_matrix(self) -> None:
        ts = json.loads((HARNESS_DIR / "verification/thermal_si_results_rev_a.json").read_text(encoding="utf-8"))
        self.assertTrue(ts["review_only"] and not ts["approved_for_manufacturing"])
        self.assertEqual(ts["counts"]["total"], 6)
        self.assertEqual(ts["counts"]["VIOLATED"], 0)

        fc = json.loads((HARNESS_DIR / "verification/fw_comm_results_rev_a.json").read_text(encoding="utf-8"))
        self.assertTrue(fc["review_only"] and not fc["approved_for_manufacturing"])
        self.assertEqual(fc["g1_g3"]["g1_arm_build"]["verdict"], "SATISFIED")
        self.assertTrue(fc["g1_g3"]["g1_arm_build"]["qemu_arm_execution_passed"])
        self.assertEqual(fc["g1_g3"]["g3_rtos_rta"]["verdict"], "SATISFIED")
        self.assertEqual(fc["g7"]["rc_crsf_net004"]["verdict"], "SATISFIED")
        self.assertEqual(fc["g7"]["fdcan2_dual_dcu"]["verdict"], "SATISFIED")

        matrix_md = (HARNESS_DIR / "verification/G1_G8_SIMULATION_MATRIX_REV_A.md").read_text(encoding="utf-8")
        for g in ("**G1**", "**G2**", "**G3**", "**G4**", "**G5**", "**G6**", "**G7**", "**G8**"):
            self.assertIn(g, matrix_md)

    def test_live_ngspice_reproducibility_if_installed(self) -> None:
        if not shutil.which("ngspice"):
            self.skipTest("ngspice not installed in this environment")
        with tempfile.TemporaryDirectory() as td:
            live = harness.run_suite(HARNESS_DIR / "specs/sim_limits_rev_a.json", Path(td))
            committed = json.loads((HARNESS_DIR / "verification/sim_results_rev_a.json").read_text(encoding="utf-8"))
            self.assertEqual(live["counts"], committed["counts"])
            for lr, cr in zip(live["results"], committed["results"]):
                self.assertEqual(lr["verdict"], cr["verdict"])
                self.assertAlmostEqual(lr["nominal_value"], cr["nominal_value"], places=4)


if __name__ == "__main__":
    unittest.main()
