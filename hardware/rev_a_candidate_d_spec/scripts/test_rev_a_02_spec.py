#!/usr/bin/env python3
"""Static structural tests for REV-A-02 prototype specification (PCBA BOM,
0-ohm block isolation map, test points/5-MCU SWD pads, and staged bring-up).
REVIEW ONLY: never a schematic ERC/DRC or manufacturing/energization approval.
"""
import csv
import json
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
BOM_CSV = BASE / "pcba_bom_candidates_rev_a.csv"
ISO_CSV = BASE / "zero_ohm_isolation_map.csv"
TP_CSV = BASE / "test_points_and_swd_pads.csv"
MECH_JSON = BASE / "rev_a_mechanical_and_bringup_spec.json"


def load_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, strict=True))


class RevA02SpecTests(unittest.TestCase):
    def setUp(self):
        self.bom = load_csv(BOM_CSV)
        self.iso = load_csv(ISO_CSV)
        self.tp = load_csv(TP_CSV)
        self.mech = json.loads(MECH_JSON.read_text(encoding="utf-8"))

    def test_review_only_and_hold(self):
        self.assertTrue(self.mech["review_only"])
        self.assertFalse(self.mech["approved_for_manufacturing"])
        self.assertEqual(self.mech["gates_passed"], [])
        self.assertEqual(
            self.mech["release_status"],
            {"manufacturing": "HOLD", "energization": "HOLD", "flight": "HOLD"},
        )

    def test_pcba_bom_matches_adr014_baseline(self):
        self.assertEqual(len(self.bom), 22)
        parts = {r["part_number"] for r in self.bom}
        for req in ("STM32H743VIT6", "STM32G071G8U6", "DRV8329", "BSC028N06NS", "TPS3813K33DBVR", "TCAN332G"):
            self.assertIn(req, parts)
        self.assertTrue(any("microSD" in r["part_number"] for r in self.bom))
        for r in self.bom:
            self.assertIn(r["pcba_assembly_mode"], {"SMT_PCBA", "THT_HAND_OR_POST_ASSEMBLY"})
            self.assertTrue(r["source_url"].startswith("https://"))

    def test_zero_ohm_isolation_covers_all_4_escs_and_charging(self):
        ids = {r["iso_id"] for r in self.iso}
        self.assertEqual(len(self.iso), 13)
        for req in ("ISO-01A", "ISO-01B", "ISO-01C", "ISO-01D", "ISO-02", "ISO-08", "ISO-09", "ISO-10"):
            self.assertIn(req, ids)

    def test_test_points_and_all_5_mcu_swd_pads(self):
        ids = {r["tp_id"] for r in self.tp}
        self.assertEqual(len(self.tp), 23)
        for swd in ("SWD-FC", "SWD-ESC1", "SWD-ESC2", "SWD-ESC3", "SWD-ESC4"):
            self.assertIn(swd, ids)
        sigs = {r["signal_name"] for r in self.tp}
        for key_sig in ("SAFE_PERMIT", "DRVOFF_BUS", "PA9_VBUS_DIV", "HW_CHG_ACTIVE", "ESC_FAULT_OR_N"):
            self.assertIn(key_sig, sigs)

    def test_four_stage_bringup_present(self):
        stages = self.mech["staged_bringup_checklist"]
        self.assertEqual(len(stages), 4)
        self.assertIn("NO PROPELLERS", stages[2]["isolation_state"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
