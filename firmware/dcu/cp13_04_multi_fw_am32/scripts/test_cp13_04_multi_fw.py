#!/usr/bin/env python3
"""Static structural tests for CP13-04 3FW + AM32 pinned matrix and GPL-3.0 checklist.
REVIEW ONLY: source pinning & consistency check only; not a DCU build or G3 pass.
"""
import csv
import json
import re
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
MAT_CSV = BASE / "pinned_fw_matrix.csv"
CMP_CSV = BASE / "dshot_dma_3fw_compatibility.csv"
GPL_JSON = BASE / "gpl3_distribution_checklist.json"
HEX40 = re.compile(r"^[0-9a-f]{40}$")


def load_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, strict=True))


class CP1304MultiFwTests(unittest.TestCase):
    def setUp(self):
        self.mat = load_csv(MAT_CSV)
        self.cmp = load_csv(CMP_CSV)
        self.gpl = json.loads(GPL_JSON.read_text(encoding="utf-8"))

    def test_review_only_and_hold(self):
        self.assertTrue(self.gpl["review_only"])
        self.assertFalse(self.gpl["dcu_port_built"])
        self.assertEqual(self.gpl["gates_passed"], [])
        self.assertEqual(
            self.gpl["release_status"],
            {"manufacturing": "HOLD", "energization": "HOLD", "flight": "HOLD"},
        )

    def test_all_5_upstream_pins_have_valid_40char_shas(self):
        self.assertEqual(len(self.mat), 5)
        ids = {r["fw_id"] for r in self.mat}
        self.assertEqual(ids, {"PX4", "ArduPilot", "Betaflight", "Betaflight_Config", "AM32"})
        for r in self.mat:
            self.assertRegex(r["commit_sha"], HEX40)
            self.assertRegex(r["reference_blob_sha"], HEX40)
            self.assertRegex(r["license_blob_sha"], HEX40)
        am32 = [r for r in self.mat if r["fw_id"] == "AM32"][0]
        self.assertIn("GPL-3.0", am32["license_spdx"])

    def test_3fw_compatibility_covers_key_subsystems(self):
        subs = {r["subsystem"] for r in self.cmp}
        self.assertEqual(
            subs,
            {
                "Internal_ESC_1_4",
                "External_AUX_5_8",
                "HRT_System_Timer",
                "Dual_IMU_SPI",
                "CAN_and_O26_Dual",
                "Power_ADC",
                "ESC_MCU_FW",
            },
        )
        for r in self.cmp:
            self.assertEqual(r["status"], "static_compatible_unbuilt")

    def test_gpl3_checklist_and_5mcu_flashing(self):
        reqs = self.gpl["gpl3_esc_distribution_requirements"]
        self.assertEqual(len(reqs), 4)
        self.assertEqual(self.gpl["five_mcu_factory_flashing_strategy"]["mcus_per_board"], 5)
        self.assertIn("SWDIO", self.gpl["five_mcu_factory_flashing_strategy"]["pcb_layout_requirement"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
