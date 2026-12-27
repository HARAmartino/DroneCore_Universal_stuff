#!/usr/bin/env python3
"""Static structural tests for CP13-02 Candidate D safety, ESC/driver comparison,
O-26 dual-DCU readiness, and O-27 modular boundaries.
REVIEW ONLY: never a hardware, electrical, or G8 safety approval.
"""
import csv
import json
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
COMP_CSV = BASE / "esc_mcu_gate_driver_comparison.csv"
FMEA_CSV = BASE / "fmea_and_fault_injection_plan.csv"
SPEC_JSON = BASE / "dual_dcu_and_modular_boundaries.json"


def load_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, strict=True))


class CP1302SafetyAuditTests(unittest.TestCase):
    def setUp(self):
        self.comp = load_csv(COMP_CSV)
        self.fmea = load_csv(FMEA_CSV)
        self.spec = json.loads(SPEC_JSON.read_text(encoding="utf-8"))

    def test_review_only_and_hold_preserved(self):
        self.assertTrue(self.spec["review_only"])
        self.assertFalse(self.spec["approved_for_manufacturing"])
        self.assertEqual(self.spec["gates_passed"], [])
        self.assertEqual(
            self.spec["release_status"],
            {"manufacturing": "HOLD", "energization": "HOLD", "flight": "HOLD"},
        )

    def test_esc_mcu_and_gate_driver_comparison_coverage(self):
        mcus = [r for r in self.comp if r["category"] == "ESC_MCU"]
        drivers = [r for r in self.comp if r["category"] == "GATE_DRIVER"]
        self.assertEqual(len(mcus), 3)
        self.assertEqual(len(drivers), 4)
        parts = {r["candidate_part"] for r in self.comp}
        self.assertTrue(any("STM32G071" in p for p in parts))
        self.assertTrue(any("AT32F421" in p for p in parts))
        self.assertTrue(any("EFM8BB21" in p for p in parts))
        self.assertIn("DRV8329", parts)
        self.assertIn("DRV8323H", parts)
        self.assertTrue(any("DRV8300D" in p for p in parts))
        for r in self.comp:
            self.assertTrue(r["primary_source_url"].startswith("https://"))

    def test_fmea_12_modes_all_unverified_and_net004_safe(self):
        self.assertEqual(len(self.fmea), 12)
        ids = [r["fault_id"] for r in self.fmea]
        self.assertEqual(ids, [f"FMEA-{i:02d}" for i in range(1, 13)])
        for r in self.fmea:
            self.assertEqual(r["status"], "unverified_review_only")
            self.assertTrue(r["independent_hw_action"])
            self.assertTrue(r["verification_method"])
        # Verify CHG-004 hardware charge inhibit is present
        chg = [r for r in self.fmea if "CHG-004" in r["requirements"]]
        self.assertEqual(len(chg), 1)
        self.assertIn("SAFE_PERMIT", chg[0]["independent_hw_action"])
        # Verify NET-004 comm loss does NOT hard-cut motors in hardware (docs/SAFETY.md)
        net = [r for r in self.fmea if "NET-004" in r["requirements"]]
        self.assertEqual(len(net), 1)
        self.assertIn("NO immediate hardware motor cutoff", net[0]["independent_hw_action"])

    def test_o26_and_o27_boundaries_present(self):
        o26 = self.spec["o26_dual_dcu_hardware_readiness"]
        self.assertIn("FDCAN2", o26["interfaces_reserved_in_cp13_01"]["inter_dcu_can"])
        self.assertIn("EXT_INTERLOCK_OUT", o26["interfaces_reserved_in_cp13_01"]["safety_interlock"])
        self.assertIn("LM74700", o26["electrical_requirements"]["power_backfeed_protection"])
        o27 = self.spec["o27_derivative_modular_boundaries"]
        self.assertGreaterEqual(len(o27["core_layer_shared_across_derivatives"]), 3)
        self.assertGreaterEqual(len(o27["swappable_power_layer"]), 3)
        self.assertGreaterEqual(len(o27["dnp_optional_layer"]), 5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
