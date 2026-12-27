#!/usr/bin/env python3
"""Static arithmetic and policy tests for CP13-03 X500 v2 power, thermal, and charging envelope.
REVIEW ONLY: analytical model check only; not a G4/G5 thermal or electrical approval.
"""
import csv
import json
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
ENV_CSV = BASE / "x500_power_thermal_envelope.csv"
LIM_CSV = BASE / "cell_count_operating_limits.csv"
CHG_JSON = BASE / "charging_and_vbus_review.json"


def load_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, strict=True))


class CP1303PowerThermalTests(unittest.TestCase):
    def setUp(self):
        self.env = load_csv(ENV_CSV)
        self.lim = load_csv(LIM_CSV)
        self.chg = json.loads(CHG_JSON.read_text(encoding="utf-8"))

    def test_review_only_and_hold(self):
        self.assertTrue(self.chg["review_only"])
        self.assertEqual(self.chg["gates_passed"], [])
        self.assertEqual(
            self.chg["release_status"],
            {"manufacturing": "HOLD", "energization": "HOLD", "flight": "HOLD"},
        )

    def test_power_and_loss_arithmetic(self):
        rds = self.chg["model_assumptions"]["mosfet_rds_on_hot_ohm"]
        rsh = self.chg["model_assumptions"]["main_shunt_ohm"]
        sw = self.chg["model_assumptions"]["sw_loss_per_amp_w_at_4s"]
        self.assertEqual(len(self.env), 9)
        for r in self.env:
            self.assertEqual(r["status"], "calculated_unverified_g5")
            v = float(r["v_nom_v"])
            i_esc = float(r["i_per_esc_a"])
            i_tot = float(r["i_total_4ch_a"])
            self.assertAlmostEqual(i_tot, i_esc * 4.0, places=2)
            self.assertAlmostEqual(float(r["p_total_w"]), v * i_tot, places=2)
            p_cond = 4.0 * (i_esc ** 2) * (2.0 * rds)
            p_sw = 4.0 * i_esc * sw * (v / 14.8)
            p_sh = (i_tot ** 2) * rsh
            self.assertAlmostEqual(float(r["p_mosfet_cond_4ch_w"]), p_cond, places=3)
            self.assertAlmostEqual(float(r["p_sw_est_4ch_w"]), p_sw, places=3)
            self.assertAlmostEqual(float(r["p_shunt_main_w"]), p_sh, places=3)
            self.assertAlmostEqual(float(r["p_powerstage_loss_total_w"]), p_cond + p_sw + p_sh, places=2)

    def test_cell_limits_match_o23_and_o27(self):
        by_cell = {r["cell_count"]: r for r in self.lim}
        self.assertEqual(by_cell["1S-2S"]["support_class"], "excluded_mainline")
        self.assertEqual(by_cell["4S"]["support_class"], "primary_x500_benchmark")
        self.assertEqual(float(by_cell["4S"]["per_esc_burst_10s_a"]), 20.0)
        # O-23: 6S simultaneous 80A continuous is NOT required
        self.assertLess(float(by_cell["6S"]["total_cont_a"]), 80.0)
        self.assertLess(float(by_cell["6S"]["total_burst_10s_a"]), 80.0)

    def test_h11_vbus_and_cp07_charging_consistency(self):
        c = self.chg["usb_c_pd_60w_charging_envelope"]["cp07_central_case"]
        self.assertAlmostEqual(c["net_battery_power_w"], (c["pd_input_w"] - c["aux_load_w"]) * c["charger_efficiency"], places=2)
        self.assertAlmostEqual(c["charger_path_loss_w"], (c["pd_input_w"] - c["aux_load_w"]) * (1.0 - c["charger_efficiency"]), places=2)
        h11 = self.chg["h11_vbus_separation_design"]
        self.assertIn("20 V", h11["pa9_usb_otg_fs_vbus"])
        self.assertIn("SAFE_PERMIT", h11["hw_chg_active_interlock"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
