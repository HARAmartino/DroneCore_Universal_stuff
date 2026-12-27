#!/usr/bin/env python3
"""Static structural tests for CP13-01 Candidate D (100p/144p) resource allocation.
REVIEW ONLY: table and constraint consistency only; not a build, electrical, or safety pass.
"""
import csv
import json
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
BOARD_JSON = BASE / "board_definition_candidate_d.json"
PINOUT_CSV = BASE / "pinout_candidate_d_100p_144p.csv"
RES_CSV = BASE / "dma_tim_irq_allocation_candidate_d.csv"


def load_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, strict=True))


class CandidateDResourceAuditTests(unittest.TestCase):
    def setUp(self):
        self.board = json.loads(BOARD_JSON.read_text(encoding="utf-8"))
        self.pins = load_csv(PINOUT_CSV)
        self.res = load_csv(RES_CSV)

    def test_review_only_and_hold_boundaries(self):
        self.assertTrue(self.board["review_only"])
        self.assertFalse(self.board["buildable"])
        self.assertEqual(self.board["gates_passed"], [])
        self.assertEqual(
            self.board["release_status"],
            {"manufacturing": "HOLD", "energization": "HOLD", "flight": "HOLD"},
        )

    def test_76_pins_unique_on_lqfp100_and_lqfp144_with_microsd(self):
        self.assertEqual(len(self.pins), 76)
        pads = [r["pad"] for r in self.pins]
        sigs = [r["signal_name"] for r in self.pins]
        p100 = [int(r["lqfp100_pin"]) for r in self.pins]
        p144 = [int(r["lqfp144_pin"]) for r in self.pins]
        self.assertEqual(len(pads), len(set(pads)))
        self.assertEqual(len(sigs), len(set(sigs)))
        self.assertEqual(len(p100), len(set(p100)))
        self.assertEqual(len(p144), len(set(p144)))
        self.assertTrue(all(1 <= n <= 100 for n in p100))
        self.assertTrue(all(1 <= n <= 144 for n in p144))
        p_vi = self.board["packages_compared"]["primary_comparison"]
        p_zi = self.board["packages_compared"]["superset_option"]
        self.assertEqual(p_vi["used_io"] + p_vi["spare_io"], p_vi["total_io"])
        self.assertEqual(p_zi["used_io"] + p_zi["spare_io"], p_zi["total_io"])
        self.assertEqual(p_vi["total_io"], 82)
        self.assertEqual(p_zi["total_io"], 114)
        # O-29: 4-bit SDMMC1 microSD + SD_DETECT present
        sd_sigs = {"SDMMC1_D0", "SDMMC1_D1", "SDMMC1_D2", "SDMMC1_D3", "SDMMC1_CK", "SDMMC1_CMD", "SD_DETECT"}
        self.assertTrue(sd_sigs <= set(sigs))

    def test_exti_lines_are_unique(self):
        exti_rows = [r for r in self.pins if r["exti_line"]]
        self.assertEqual(len(exti_rows), 9)
        lines = [r["exti_line"] for r in exti_rows]
        self.assertEqual(len(lines), len(set(lines)))
        for r in exti_rows:
            pin_num = "".join(c for c in r["pad"] if c.isdigit())
            self.assertEqual(r["exti_line"], f"EXTI{pin_num}")

    def test_tim8_free_and_tim1_tim4_assigned(self):
        by_sig = {r["signal_name"]: r for r in self.pins}
        for i in range(1, 5):
            self.assertEqual(by_sig[f"ESC{i}_DSHOT"]["st_signal"], f"TIM1_CH{i}")
            self.assertEqual(by_sig[f"ESC{i}_DSHOT"]["st_af_or_mode"], "GPIO_AF1_TIM1")
            self.assertEqual(by_sig[f"AUX{i}_PWM_DSHOT"]["st_signal"], f"TIM4_CH{i}")
            self.assertEqual(by_sig[f"AUX{i}_PWM_DSHOT"]["st_af_or_mode"], "GPIO_AF2_TIM4")
        # Ensure zero TIM8 pins are claimed by motors or other peripherals
        self.assertFalse(any("TIM8" in r["st_signal"] for r in self.pins))

    def test_adc1_only_no_adc3_bottleneck(self):
        adc_rows = [r for r in self.pins if r["st_signal"].startswith("ADC")]
        self.assertEqual(len(adc_rows), 4)
        self.assertTrue(all(r["st_signal"].startswith("ADC1_INP") for r in adc_rows))
        self.assertFalse(any(r["pad"] in {"PC2_C", "PC3_C"} for r in self.pins))

    def test_o26_multi_motor_and_dual_dcu_interfaces(self):
        sigs = {r["signal_name"] for r in self.pins}
        required_o26 = {
            "AUX1_PWM_DSHOT", "AUX2_PWM_DSHOT", "AUX3_PWM_DSHOT", "AUX4_PWM_DSHOT",
            "FDCAN1_RX", "FDCAN1_TX", "FDCAN2_RX_INTERDCU", "FDCAN2_TX_INTERDCU",
            "EXT_INTERLOCK_OUT", "EXT_INTERLOCK_IN",
            "UART7_TX_DUAL_AUX", "UART7_RX_ESC_TELEM",
        }
        self.assertTrue(required_o26 <= sigs)

    def test_16_dma_streams_unique_and_sdmmc1_idma(self):
        dma_rows = [r for r in self.res if r["resource_type"] == "DMA"]
        self.assertEqual(len(dma_rows), 16)
        ids = [r["resource_id"] for r in dma_rows]
        self.assertEqual(len(ids), len(set(ids)))
        expected = {f"DMA{d}_Stream{s}" for d in (1, 2) for s in range(8)}
        self.assertEqual(set(ids), expected)
        assigned = [r for r in dma_rows if r["status"] == "assigned_candidate"]
        free = [r for r in dma_rows if r["status"] == "reserved_free"]
        self.assertEqual(len(assigned), 14)
        self.assertEqual(len(free), 2)
        for r in assigned:
            self.assertTrue(r["dmamux_or_irq"].startswith("DMAMUX1="))
        idma = [r for r in self.res if r["resource_type"] == "IDMA"]
        self.assertEqual(len(idma), 1)
        self.assertEqual(idma[0]["resource_id"], "SDMMC1_IDMA")


if __name__ == "__main__":
    unittest.main(verbosity=2)
