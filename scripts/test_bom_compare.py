"""CP-03 regression and synthetic tests; no physical measurements."""
import csv
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from decimal import Decimal

from bom_compare import FIELDS, legacy_rows, read_rows, summarize, write_rows

ROOT = Path(__file__).resolve().parents[1]
LEGACY = ROOT / "design_data/legacy_bom_function_map_v0.1.csv"


def row(**changes):
    result = dict(
        scenario_id="synthetic-100", configuration="SYNTHETIC", batch_boards="100",
        basis="synthetic", cost_scope="parts_pcb_assembly_test_nre_fixture",
        currency="JPY", operating_condition="synthetic_idle",
        power_boundary="board_input_partition", line_id="X1", block_id="FB01",
        coverage_ids="atom:X1", item="synthetic example, not a real part",
        qty_per_board="2", qty_basis="each", cost_category="part",
        cost_allocation="per_unit", price_kind="estimate", price_tier_qty="100",
        price_date="unknown", price_source="synthetic test assumption",
        price_low="10.25", price_high="12.50", mass_g="0.5",
        mass_source="synthetic test assumption", power_w="0.2",
        power_accounting="board_input_partition", power_source="synthetic test assumption")
    result.update(changes)
    return result


def fee(**changes):
    return row(**dict(dict(line_id="NRE1", block_id="FB12", coverage_ids="fee:nre",
                           qty_per_board="1", qty_basis="service", cost_category="nre",
                           cost_allocation="per_batch", price_tier_qty="na",
                           price_low="1000", price_high="2000", mass_g="na",
                           mass_source="service", power_w="na", power_accounting="na",
                           power_source="service"), **changes))


def one(rows):
    return summarize(rows)["scenarios"][0]


class ComparisonTests(unittest.TestCase):
    def test_legacy_regression(self):
        s = one(legacy_rows(LEGACY))
        self.assertEqual(s["row_count"], 24)
        self.assertEqual(s["batch_boards"], "unknown")
        self.assertEqual(s["basis"], "legacy")
        self.assertEqual(s["cost_currency_per_board"]["total_for_listed_rows"], ["20816", "61696"])
        self.assertEqual(s["cost_by_category"]["part"]["total_for_listed_rows"], ["16516", "38196"])
        self.assertEqual(s["price_kind_counts"], {"legacy_display": 2, "legacy_budget": 22})
        for field in ("mass_g_per_board", "power_w_per_board_at_declared_boundary"):
            m = s[field]
            self.assertIsNone(m["known_subtotal"])
            self.assertIsNone(m["total_for_listed_rows"])
            self.assertEqual(len(m["unknown_lines"]), 23)
            self.assertEqual(m["na_lines"], ["ASSY"])

    def test_batch_allocation_and_quantity(self):
        a = one([row(), fee()])
        b = one([row(batch_boards="1000"), fee(batch_boards="1000")])
        self.assertEqual(list(map(Decimal, a["cost_currency_per_board"]["total_for_listed_rows"])),
                         [Decimal("30.50"), Decimal("45.00")])
        self.assertEqual(list(map(Decimal, b["cost_currency_per_board"]["total_for_listed_rows"])),
                         [Decimal("21.50"), Decimal("27.00")])
        self.assertEqual(a["mass_g_per_board"]["total_for_listed_rows"], ["1.0"])
        self.assertEqual(a["power_w_per_board_at_declared_boundary"]["total_for_listed_rows"], ["0.4"])

    def test_partial_not_zero(self):
        unknown = row(line_id="X2", coverage_ids="atom:X2", price_kind="unknown",
                      price_low="unknown", price_high="unknown", price_tier_qty="unknown",
                      price_source="unknown", mass_g="unknown", mass_source="unknown",
                      power_w="unknown", power_accounting="unknown", power_source="unknown")
        s = one([row(), unknown])
        for field, subtotal in (("cost_currency_per_board", ["20.50", "25.00"]),
                                ("mass_g_per_board", ["1.0"]),
                                ("power_w_per_board_at_declared_boundary", ["0.4"])):
            m = s[field]
            self.assertEqual(m["known_subtotal"], subtotal)
            self.assertIsNone(m["total_for_listed_rows"])
            self.assertEqual(m["unknown_lines"], ["X2"])
            self.assertFalse(m["complete_for_listed_rows"])

    def test_duplicate_line_and_coverage(self):
        for other in (row(coverage_ids="atom:X2"),
                      row(line_id="X2", coverage_ids="atom:X1;atom:X2"),
                      row(line_id="X2", coverage_ids="atom:X2;atom:X2"),
                      row(line_id="X2", coverage_ids=" atom:X1")):
            with self.subTest(other=other["coverage_ids"]), self.assertRaises(ValueError):
                one([row(), other])

    def test_tier_and_invalid_fields(self):
        for changes in (dict(price_tier_qty="201"), dict(price_low="NaN"),
                        dict(price_high="Infinity"), dict(price_low="-1"),
                        dict(qty_per_board="1.5"), dict(price_low="99"),
                        dict(price_kind="quote"), dict(price_kind="legacy_display"),
                        dict(price_source="unknown"), dict(mass_g=""),
                        dict(mass_source="unknown"), dict(power_source="unknown"),
                        dict(batch_boards="unknown"), dict(cost_category="nre")):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                one([row(**changes)])

    def test_power_boundary_and_scenario_metadata(self):
        for changes in (dict(power_accounting="load_only"), dict(power_boundary="unknown"),
                        dict(operating_condition="unknown"), dict(power_w="unknown")):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                one([row(**changes)])
        for changes in (dict(currency="USD"), dict(batch_boards="1000"),
                        dict(operating_condition="synthetic_active")):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                one([row(), row(line_id="X2", coverage_ids="atom:X2", **changes)])

    def test_equal_declared_basis_only(self):
        report = summarize([row(), row(scenario_id="B", configuration="other"),
                            row(scenario_id="C", batch_boards="1000"),
                            row(scenario_id="D", currency="USD")])
        self.assertTrue(report["review_only"])
        self.assertIn(["B", "synthetic-100"], report["same_declared_basis_groups"])
        self.assertIn(["C"], report["same_declared_basis_groups"])
        self.assertIn(["D"], report["same_declared_basis_groups"])

    def test_services_and_na(self):
        with self.assertRaises(ValueError):
            one([fee(mass_g="1")])
        with self.assertRaises(ValueError):
            one([row(mass_g="na", mass_source="unknown")])
        s = one([fee()])
        self.assertIsNone(s["mass_g_per_board"]["total_for_listed_rows"])
        self.assertFalse(s["mass_g_per_board"]["complete_for_listed_rows"])

    def test_csv_cli_roundtrip(self):
        script = ROOT / "scripts/bom_compare.py"
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "legacy.csv"
            result = subprocess.run([sys.executable, str(script), "legacy", str(LEGACY)],
                                    check=True, capture_output=True)
            p.write_bytes(result.stdout)
            data = read_rows(p, FIELDS)
            self.assertEqual(len(data), 24)
            output = subprocess.check_output([sys.executable, str(script), "summarize", str(p)])
            self.assertEqual(json.loads(output)["scenarios"][0]["cost_currency_per_board"]
                             ["total_for_listed_rows"], ["20816", "61696"])
            p.write_text("scenario_id,scenario_id\na,b\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_rows(p, FIELDS)

    def test_checked_in_synthetic_template(self):
        p = ROOT / "docs/research/templates/BOM_COMPARISON_INPUT.csv"
        scenarios = summarize(read_rows(p, FIELDS))["scenarios"]
        self.assertEqual([s["basis"] for s in scenarios], ["synthetic", "synthetic"])
        self.assertEqual([s["batch_boards"] for s in scenarios], ["100", "1000"])
        self.assertEqual([list(map(Decimal, s["cost_currency_per_board"]["total_for_listed_rows"]))
                          for s in scenarios],
                         [[Decimal("30.50"), Decimal("45.00")],
                          [Decimal("21.50"), Decimal("27.00")]])

    def test_cp04_sensor_research_scenarios(self):
        p = ROOT / "design_data/common_sensor_cost_scenarios_v0.1.csv"
        expected = {"dual88-100": "1673.140", "mixed-100": "1405.540",
                    "dual70-100": "1137.940", "dual88-1000": "1495.345",
                    "mixed-1000": "1253.125", "dual70-1000": "1010.905"}
        scenarios = summarize(read_rows(p, FIELDS))["scenarios"]
        self.assertEqual(len(scenarios), 6)
        for s in scenarios:
            k = s["scenario_id"].removeprefix("sensor-")
            self.assertEqual(s["basis"], "research")
            self.assertEqual(s["cost_scope"], "sensor_block_only")
            cost = s["cost_currency_per_board"]
            self.assertEqual(list(map(Decimal, cost["known_subtotal"])),
                             [Decimal(expected[k])] * 2)
            self.assertEqual(cost["unknown_lines"], ["OTHER"])
            self.assertIsNone(cost["total_for_listed_rows"])
            self.assertIsNone(s["mass_g_per_board"]["known_subtotal"])
            self.assertIsNone(s["power_w_per_board_at_declared_boundary"]["known_subtotal"])

    def test_cp07_charging_partial_cost(self):
        p = ROOT / "design_data/cp07_charging_partial_cost_v0.1.csv"
        scenarios = summarize(read_rows(p, FIELDS))["scenarios"]
        self.assertEqual(len(scenarios), 2)
        expected = {"100": Decimal("1418.280"), "1000": Decimal("1266.140")}
        for s in scenarios:
            self.assertEqual(s["basis"], "research")
            self.assertEqual(s["cost_scope"], "charging_monitoring_parts_only")
            cost = s["cost_currency_per_board"]
            self.assertEqual(list(map(Decimal, cost["known_subtotal"])),
                             [expected[s["batch_boards"]]] * 2)
            self.assertEqual(cost["unknown_lines"], ["POWER", "PROTECT", "PORT", "SAFETY"])
            self.assertIsNone(cost["total_for_listed_rows"])
            self.assertIsNone(s["mass_g_per_board"]["known_subtotal"])
            self.assertIsNone(s["power_w_per_board_at_declared_boundary"]["known_subtotal"])

    def test_cp07_power_sensitivity_arithmetic(self):
        p = ROOT / "design_data/cp07_charge_power_sensitivity_v0.1.csv"
        with p.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 9)
        self.assertEqual(len({r["scenario_id"] for r in rows}), 9)
        for r in rows:
            self.assertEqual(r["basis"], "hypothetical_not_measurement")
            pin, aux, eta, bat, loss, nonbat = map(Decimal, (
                r["pd_input_w_assumed"], r["aux_input_w_assumed"],
                r["charging_path_efficiency_assumed"], r["battery_terminal_power_w_model"],
                r["charging_path_loss_w_model"], r["total_nonbattery_power_w_model"]))
            self.assertEqual(bat, (pin - aux) * eta)
            self.assertEqual(loss, (pin - aux) * (1 - eta))
            self.assertEqual(nonbat, aux + loss)
            self.assertEqual(pin, bat + nonbat)

    def test_csv_quoted_item(self):
        buf = io.StringIO()
        write_rows([row()], buf)
        self.assertEqual(list(csv.DictReader(io.StringIO(buf.getvalue()))), [row()])


if __name__ == "__main__":
    unittest.main(verbosity=2)
