"""CP-04/07/08 r04 public manufacturing-cost arithmetic tests.

Review-only data checks. These are not supplier quotes for DCU and not hardware tests.
"""
import csv
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "design_data"


def read_csv(name):
    with (DATA / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class ManufacturingCostEvidenceTests(unittest.TestCase):
    def test_bare_pcb_public_estimates(self):
        rows = read_csv("cp08_bare_pcb_cost_sensitivity_v0.1.csv")
        self.assertEqual(len(rows), 6)
        keys = set()
        expected = {
            ("50", "70", "100"): "64.20",
            ("50", "70", "1000"): "406.35",
            ("70", "70", "100"): "80.00",
            ("70", "70", "1000"): "558.45",
            ("100", "70", "100"): "103.40",
            ("100", "70", "1000"): "786.55",
        }
        for row in rows:
            key = (row["length_mm"], row["width_mm"], row["quantity"])
            keys.add(key)
            self.assertEqual(row["layers"], "4")
            self.assertEqual(row["basis"], "public_interactive_estimate_not_dcu_quote")
            self.assertEqual(Decimal(row["area_cm2"]),
                             Decimal(row["length_mm"]) * Decimal(row["width_mm"]) / 100)
            fee_fields = (
                "engineering_fee_usd_batch", "via_covering_fee_usd_batch",
                "surface_finish_fee_usd_batch", "testing_fee_usd_batch",
                "film_fee_usd_batch", "board_fee_usd_batch",
                "confirm_production_file_fee_usd_batch", "build_time_fee_usd_batch",
            )
            total = sum((Decimal(row[field]) for field in fee_fields), Decimal(0))
            self.assertEqual(total, Decimal(expected[key]))
            self.assertEqual(total, Decimal(row["calculated_web_price_usd_batch"]))
            self.assertEqual(Decimal(row["calculated_web_price_usd_per_board"]),
                             total / Decimal(row["quantity"]))
        self.assertEqual(keys, set(expected))

    def test_standard_pcba_selected_fee_update(self):
        rows = read_csv("cp08_assembly_fee_sensitivity_v0.2.csv")
        self.assertEqual(len(rows), 12)
        keys = set()
        for row in rows:
            n = int(row["batch_boards"])
            joints = int(row["assumed_automated_joints_per_board"])
            types = int(row["assumed_feeder_types"])
            sides = int(row["assumed_assembly_sides"])
            keys.add((n, joints, types, sides))
            batch = n * joints
            self.assertEqual(int(row["batch_joints"]), batch)
            rate = (Decimal("0.0016") if batch <= 50000 else
                    Decimal("0.0013") if batch <= 100000 else Decimal("0.0012"))
            fixed = Decimal("33.77") * sides
            feeders = Decimal("1.53") * types
            self.assertEqual(Decimal(row["rate_usd_per_joint"]), rate)
            self.assertEqual(Decimal(row["setup_stencil_usd_batch"]), fixed)
            self.assertEqual(Decimal(row["feeders_usd_batch"]), feeders)
            placement = rate * joints
            self.assertEqual(Decimal(row["placement_usd_per_board"]), placement)
            self.assertEqual(Decimal(row["selected_fees_usd_per_board"]),
                             placement + (fixed + feeders) / n)
            self.assertEqual(row["basis"], "hypothetical_selected_standard_pcba_fees_not_quote")
        self.assertEqual(keys, {(n, j, t, side) for n in (100, 1000)
                                for j, t in ((300, 40), (600, 80), (900, 120))
                                for side in (1, 2)})

    def test_programming_and_fct_formula(self):
        rows = read_csv("cp08_program_test_fee_sensitivity_v0.1.csv")
        self.assertEqual(len(rows), 8)
        keys = set()
        for row in rows:
            service = row["service"]
            n = Decimal(row["batch_boards"])
            hours = Decimal(row["assumed_total_labor_hours"])
            engineering = Decimal(row["engineering_fee_usd_approx_batch"])
            rate = Decimal(row["labor_rate_usd_per_hour_approx"])
            labor = Decimal(row["labor_fee_usd_model_batch"])
            total = Decimal(row["total_fee_usd_model_batch"])
            self.assertEqual(engineering, Decimal("8") if service == "programming" else Decimal("16"))
            self.assertEqual(rate, Decimal("8"))
            self.assertEqual(labor, rate * hours)
            self.assertEqual(total, engineering + labor)
            self.assertEqual(Decimal(row["total_fee_usd_per_board_model"]), total / n)
            self.assertEqual(row["basis"], "hypothetical_formula_check_not_time_estimate_or_quote")
            keys.add((service, int(n), int(hours)))
        self.assertEqual(keys, {(service, n, hours)
                                for service in ("programming", "fct")
                                for n in (100, 1000) for hours in (1, 10)})


if __name__ == "__main__":
    unittest.main(verbosity=2)
