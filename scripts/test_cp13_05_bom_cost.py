#!/usr/bin/env python3
"""Regression tests for CP13-05 Candidate D v0.3 BOM and 100-150 USD sensitivity table.
REVIEW ONLY: arithmetic and schema checks only; not a formal quote or cost approval.
"""
import csv
import json
import subprocess
import sys
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOM_CSV = ROOT / "design_data/cp13_05_candidate_d_bom_v0.3.csv"
SENS_CSV = ROOT / "design_data/cp13_05_sale_price_sensitivity.csv"


class CP1305BomCostTests(unittest.TestCase):
    def test_v03_bom_passes_bom_compare_and_exact_subtotals(self):
        out = subprocess.check_output(
            [sys.executable, str(ROOT / "scripts/bom_compare.py"), "summarize", str(BOM_CSV)],
            text=True,
        )
        data = json.loads(out)
        self.assertEqual(len(data["scenarios"]), 2)
        by_id = {s["scenario_id"]: s for s in data["scenarios"]}
        s100 = by_id["cp13-05-D100p-100"]
        s1000 = by_id["cp13-05-D100p-1000"]
        self.assertEqual(s100["row_count"], 34)
        self.assertEqual(s1000["row_count"], 34)
        self.assertFalse(s100["cost_currency_per_board"]["complete_for_listed_rows"])
        self.assertFalse(s1000["cost_currency_per_board"]["complete_for_listed_rows"])
        # DRV8329 is unknown at 100 boards (400 pcs < 1kU tier) and estimated at 1000 boards
        self.assertIn("ESC-DRV8329", s100["cost_currency_per_board"]["unknown_lines"])
        self.assertNotIn("ESC-DRV8329", s1000["cost_currency_per_board"]["unknown_lines"])
        self.assertEqual(
            Decimal(s1000["cost_currency_per_board"]["known_subtotal"][0]).quantize(Decimal("0.01")),
            Decimal("7498.51"),
        )

    def test_sensitivity_table_36_cases_o24_mainline_only(self):
        with SENS_CSV.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f, strict=True))
        self.assertEqual(len(rows), 36)
        sale_prices = {int(r["target_sale_usd"]) for r in rows}
        # O-24: mainline target is 100-150 USD; 30 USD separated to future derivative
        self.assertEqual(sale_prices, {100, 150})
        for r in rows:
            sale_jpy = Decimal(r["target_sale_usd"]) * Decimal(r["fx_jpy_per_usd"])
            mfg_budget = (sale_jpy * Decimal(r["mfg_cost_ratio"])).quantize(Decimal("0.01"))
            rem = (mfg_budget - Decimal(r["known_ic_partial_jpy"])).quantize(Decimal("0.01"))
            self.assertEqual(Decimal(r["target_sale_jpy"]), sale_jpy)
            self.assertEqual(Decimal(r["mfg_budget_jpy"]), mfg_budget)
            self.assertEqual(Decimal(r["remaining_budget_jpy"]), rem)


if __name__ == "__main__":
    unittest.main(verbosity=2)
