#!/usr/bin/env python3
"""Automated consistency checks for REV-A-03 KiCad 8 reference project.

Static checks and verification log checks only — NEVER a manufacturing/energization/flight approval.
"""

from __future__ import annotations

import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
KICAD_DIR = ROOT / "hardware/kicad_rev_a_candidate_d"
PINOUT_CSV = ROOT / "firmware/dcu/h743-candidate-d-review/pinout_candidate_d_100p_144p.csv"
ISO_CSV = ROOT / "hardware/rev_a_candidate_d_spec/zero_ohm_isolation_map.csv"
TP_CSV = ROOT / "hardware/rev_a_candidate_d_spec/test_points_and_swd_pads.csv"


def balanced_sexp(text: str) -> bool:
    depth = 0
    quoted = escaped = False
    for ch in text:
        if quoted:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                quoted = False
        elif ch == '"':
            quoted = True
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0 and not quoted


class TestRevA03KiCad(unittest.TestCase):
    def test_project_files_and_balanced_sexp(self) -> None:
        sch_files = sorted(KICAD_DIR.glob("*.kicad_sch"))
        self.assertEqual(len(sch_files), 5, "Expected root + 4 hierarchical schematics")
        pcb_file = KICAD_DIR / "DroneCore_Universal_RevA.kicad_pcb"
        pro_file = KICAD_DIR / "DroneCore_Universal_RevA.kicad_pro"
        sym_file = KICAD_DIR / "DCU_RevA.kicad_sym"
        self.assertTrue(pcb_file.is_file() and pro_file.is_file() and sym_file.is_file())
        self.assertTrue((KICAD_DIR / "sym-lib-table").is_file())
        self.assertTrue((KICAD_DIR / "fp-lib-table").is_file())
        for f in sch_files + [pcb_file, sym_file]:
            txt = f.read_text(encoding="utf-8")
            self.assertTrue(balanced_sexp(txt), f"Unbalanced S-expression in {f.name}")
        pro = json.loads(pro_file.read_text(encoding="utf-8"))
        self.assertIn("HOLD", pro["text_variables"]["STATUS"])

    def test_h743_76_signals_present_in_fc_schematic(self) -> None:
        fc_txt = (KICAD_DIR / "01_FC_STM32H743_Sensors_SD.kicad_sch").read_text(encoding="utf-8")
        with PINOUT_CSV.open(encoding="utf-8-sig", newline="") as f:
            signals = [r["signal_name"] for r in csv.DictReader(f)]
        self.assertEqual(len(signals), 76)
        for sig in signals:
            self.assertIn(f'"{sig}"', fc_txt, f"Missing H743 signal {sig} in Sheet 01")

    def test_isolation_links_and_tps_in_placement(self) -> None:
        with (KICAD_DIR / "PCB_PLACEMENT_RevA.csv").open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 150)
        refs = {r["Reference"] for r in rows}
        self.assertEqual(len(refs), 150)

        # All 13 0-ohm isolation links from REV-A-02 must exist on PCB
        with ISO_CSV.open(encoding="utf-8-sig", newline="") as f:
            iso_refs = [r["refdes"] for r in csv.DictReader(f)]
        self.assertEqual(len(iso_refs), 13)
        for r in iso_refs:
            self.assertIn(r, refs, f"Missing isolation link {r} in PCB placement")

        # All 18 oscilloscope TPs + 5-MCU SWD bottom pogo pads must exist on PCB
        for i in range(1, 19):
            self.assertIn(f"TP{i}", refs, f"Missing TP{i} in PCB placement")
        for swd in ("J_SWD_FC", "J_SWD_ESC1", "J_SWD_ESC2", "J_SWD_ESC3", "J_SWD_ESC4"):
            self.assertIn(swd, refs, f"Missing {swd} in PCB placement")

        # All footprints inside 95x65mm board outline
        for r in rows:
            cx, cy = float(r["Center_X_mm"]), float(r["Center_Y_mm"])
            self.assertTrue(0.0 < cx < 95.0 and 0.0 < cy < 65.0, f"Out of 95x65mm bounds: {r['Reference']}")

    def test_erc_and_drc_reports_zero_violations(self) -> None:
        erc = json.loads((KICAD_DIR / "verification/erc_report.json").read_text(encoding="utf-8"))
        erc_viols = [v for sh in erc.get("sheets", []) for v in sh.get("violations", [])]
        self.assertEqual(len(erc_viols), 0, f"Expected 0 ERC violations, found {len(erc_viols)}")

        drc = json.loads((KICAD_DIR / "verification/drc_report.json").read_text(encoding="utf-8"))
        self.assertEqual(len(drc.get("violations", [])), 0, "Expected 0 DRC design-rule violations")
        # Honest tracking: unrouted nets remain > 0 until REV-A-04 human interactive routing
        self.assertGreater(len(drc.get("unconnected_items", [])), 0)

    def test_no_fabrication_outputs_generated(self) -> None:
        forbidden = {".gbr", ".gtl", ".gbl", ".drl", ".pos", ".gto", ".gts"}
        found = [p.name for p in KICAD_DIR.rglob("*") if p.is_file() and p.suffix.lower() in forbidden]
        self.assertEqual(found, [], f"Fabrication outputs are forbidden during REVIEW ONLY: {found}")


if __name__ == "__main__":
    unittest.main()
