#!/usr/bin/env python3
"""Static consistency checks for the review-only DCU H743 resource audit."""
import csv
import json
import re
import unittest
from pathlib import Path

AUDIT = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[4]
V3 = ROOT / "hardware/kicad_v0.3_review"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        rows = list(reader)
        if reader.fieldnames is None or any(None in row or any(value is None for value in row.values()) for row in rows):
            raise AssertionError(f"Invalid CSV: {path}")
        return rows


BOARD = json.loads((AUDIT / "board_definition.json").read_text(encoding="utf-8"))
GPIO = read_csv(AUDIT / "gpio_ownership.csv")
RESOURCES = read_csv(AUDIT / "resource_ownership.csv")
SOURCES = read_csv(AUDIT / "source_inventory.csv")
PINS = read_csv(V3 / "STM32H743_176pins_v0.3_review.csv")
AF = read_csv(V3 / "PIN_AF_checked_39.csv")
LEGACY_ADC = read_csv(V3 / "ADC_DMA_resource_candidates_v0.3.csv")
GPIO_BY_SIGNAL = {row["signal"]: row for row in GPIO}
RESOURCE_ADC = [row for row in RESOURCES if row["category"] == "ADC"]
DMA_REQUEST = {row["resource"]: row for row in RESOURCES if row["category"] == "DMA_REQUEST"}
IRQ = {row["resource"]: row for row in RESOURCES if row["category"] == "IRQ"}

EXPECTED_ADC = {
    "M1_BEMF_A": (19, "PF3", "ADC3_INP5"), "M1_BEMF_B": (20, "PF4", "ADC3_INP9"),
    "M1_BEMF_C": (21, "PF5", "ADC3_INP4"), "M2_BEMF_A": (24, "PF6", "ADC3_INP8"),
    "M2_BEMF_B": (25, "PF7", "ADC3_INP3"), "M2_BEMF_C": (26, "PF8", "ADC3_INP7"),
    "M1_ISENSE": (27, "PF9", "ADC3_INP2"), "M2_ISENSE": (28, "PF10", "ADC3_INP6"),
    "M3_BEMF_A": (32, "PC0", "ADC123_INP10"), "M3_BEMF_B": (33, "PC1", "ADC123_INP11"),
    "M3_ISENSE": (34, "PC2_C", "ADC3_INP0"), "M4_ISENSE": (35, "PC3_C", "ADC3_INP1"),
    "M3_BEMF_C": (40, "PA0", "ADC1_INP16"), "M4_BEMF_C": (41, "PA1", "ADC1_INP17"),
    "VBAT_SENSE": (42, "PA2", "ADC12_INP14"), "IBAT_SENSE": (47, "PA3", "ADC12_INP15"),
    "M4_BEMF_A": (54, "PC4", "ADC12_INP4"), "M4_BEMF_B": (55, "PC5", "ADC12_INP8"),
}
EXPECTED_DMA = {
    "ADC1": "9", "ADC2": "10", "ADC3 via DMAMUX1": "115", "ADC3 via DMAMUX2": "17",
    "TIM1": "CH1=11;CH2=12;CH3=13;CH4=14;UP=15;TRIG=16;COM=17",
    "TIM3": "CH1=23;CH2=24;CH3=25;CH4=26;UP=27;TRIG=28",
    "TIM4": "CH1=29;CH2=30;CH3=31;UP=32",
    "TIM8": "CH1=47;CH2=48;CH3=49;CH4=50;UP=51;TRIG=52;COM=53",
    "I2C1": "RX=33;TX=34", "I2C2": "RX=35;TX=36",
    "SPI1": "RX=37;TX=38", "SPI2": "RX=39;TX=40", "SPI3": "RX=61;TX=62",
    "USART1": "RX=41;TX=42", "USART2": "RX=43;TX=44",
    "USART3": "RX=45;TX=46", "USART6": "RX=71;TX=72",
}


class AuditTest(unittest.TestCase):
    def test_review_only_and_chip_selection(self):
        self.assertEqual(BOARD["status"], "REVIEW_ONLY")
        self.assertIs(BOARD["buildable"], False)
        self.assertEqual(BOARD["manufacturing_energization_flight"], "HOLD")
        self.assertEqual(BOARD["mcu"]["part"], "STM32H743IIT6")
        self.assertEqual(BOARD["mcu"]["package"], "LQFP176")
        self.assertEqual(BOARD["mcu"]["nuttx_chip_config"], "CONFIG_ARCH_CHIP_STM32H743II")
        self.assertIsNone(BOARD["mcu"]["clock_tree"])
        self.assertIsNone(BOARD["px4"]["board_id"])
        self.assertIsNone(BOARD["px4"]["usb_vid"])
        self.assertIsNone(BOARD["px4"]["usb_pid"])
        self.assertIsNone(BOARD["px4"]["hrt_timer"])
        self.assertFalse(any(BOARD["allocation_state"][key] for key in (
            "dma_streams_assigned", "dma_buffer_memory_domains_assigned", "dcache_policy_assigned",
            "irq_priorities_assigned", "adc_regular_injected_groups_assigned",
            "adc_sampling_schedule_assigned", "conversion_time_budget_verified", "cubeMX_project_saved")))

    def test_gpio_exactly_covers_103_used_io(self):
        expected = {(row["PinNo"], row["MCU_Pin"], row["Net_or_role"]) for row in PINS
                    if row["Domain"] not in {"電源/専用", "予備"} and row["MCU_Pin"] not in {"NRST", "BOOT0"}}
        actual = {(row["physical_pin"], row["pad"], row["signal"]) for row in GPIO}
        self.assertEqual(len(GPIO), 103)
        self.assertEqual(actual, expected)
        for field in ("physical_pin", "pad", "signal"):
            self.assertEqual(len({row[field] for row in GPIO}), 103, field)
        self.assertEqual(set(BOARD["fixed_non_io_functions"]), {"NRST", "BOOT0"})

    def test_all_39_af_rows_match_gpio(self):
        self.assertEqual(len(AF), 39)
        by_pad = {row["pad"]: row for row in GPIO}
        for row in AF:
            self.assertEqual(by_pad[row["MCU_Pin"]]["physical_pin"], row["Physical_Pin"])
            self.assertEqual(by_pad[row["MCU_Pin"]]["function_or_af"], row["Alternate_Function"])
            self.assertIn("V03_AF", by_pad[row["MCU_Pin"]]["source_ids"].split(";"))

    def test_twelve_pwm_channels_match_existing_tables(self):
        expected = {f"M{motor}_PWM_{phase}" for motor in range(1, 5) for phase in "ABC"}
        channels = []
        for timer in ("TIM1", "TIM8", "TIM3", "TIM4"):
            for channel, row in BOARD["timers"][timer]["channels"].items():
                channels.append((timer, channel, row))
                af = next(item for item in AF if item["MCU_Pin"] == row["pad"])
                self.assertEqual(af["Alternate_Function"], f"{timer}_{channel}")
                self.assertEqual(af["Physical_Pin"], str(row["physical_pin"]))
                self.assertEqual(GPIO_BY_SIGNAL[row["signal"]]["function_or_af"], f"{timer}_{channel}")
        self.assertEqual({row[2]["signal"] for row in channels}, expected)
        self.assertEqual(len(channels), 12)
        self.assertEqual(GPIO_BY_SIGNAL["M1_PWM_B"]["pad"], "PE11")
        self.assertEqual(GPIO_BY_SIGNAL["M1_PWM_B"]["function_or_af"], "TIM1_CH2")
        self.assertIn("C-04", GPIO_BY_SIGNAL["M1_PWM_B"]["conflict_id"])
        self.assertEqual(GPIO_BY_SIGNAL["USB_FS_VBUS"]["pad"], "PA9")

    def test_18_adc_inputs_match_sources_and_legacy_pin_roles(self):
        analog = {row["signal"]: row for row in BOARD["analog_inputs"]}
        self.assertEqual(set(analog), set(EXPECTED_ADC))
        self.assertEqual(len(RESOURCE_ADC), 18)
        resource_by_consumer = {row["consumer"]: row for row in RESOURCE_ADC}
        legacy = {row["analog_net"]: row for row in LEGACY_ADC}
        for signal, (physical_pin, pad, channel) in EXPECTED_ADC.items():
            self.assertEqual(analog[signal]["physical_pin"], physical_pin)
            self.assertEqual(analog[signal]["pad"], pad)
            self.assertEqual(analog[signal]["adc_options"], [channel])
            self.assertEqual(GPIO_BY_SIGNAL[signal]["function_or_af"], channel)
            self.assertEqual(resource_by_consumer[signal]["resource"], f"{pad}/{channel}")
            self.assertEqual((legacy[signal]["physical_pin"], legacy[signal]["pad"]), (str(physical_pin), pad))
        self.assertEqual(analog["M3_BEMF_C"]["adc_options"], ["ADC1_INP16"])
        self.assertEqual(analog["M4_BEMF_C"]["adc_options"], ["ADC1_INP17"])
        self.assertIn("C-03", resource_by_consumer["M3_BEMF_C"]["conflict_id"])
        self.assertIn("C-03", resource_by_consumer["M4_BEMF_C"]["conflict_id"])

    def test_adc3_concentration_and_trigger_hold_are_explicit(self):
        adc3_only = [row for row in BOARD["analog_inputs"] if row["adc_options"][0].startswith("ADC3_")]
        self.assertEqual(len(adc3_only), 10)
        for row in RESOURCE_ADC:
            self.assertEqual(row["status"], "pin_channel_confirmed_integration_hold")
            self.assertIn("C-02", row["conflict_id"])
            self.assertIn("TBD", row["trigger_or_request"])
        self.assertFalse(BOARD["allocation_state"]["adc_sampling_schedule_assigned"])
        self.assertFalse(BOARD["allocation_state"]["conversion_time_budget_verified"])

    def test_tim8_hrt_conflict_cannot_be_silently_removed(self):
        self.assertIsNone(BOARD["px4"]["hrt_timer"])
        reference = [row for row in RESOURCES if row["category"] == "REFERENCE" and "HRT_TIMER=8" in row["resource"]]
        self.assertEqual(len(reference), 1)
        self.assertIn("C-01", reference[0]["conflict_id"])
        self.assertIn("C-01", next(row for row in RESOURCES if row["category"] == "TIM" and row["resource"].startswith("TIM8:"))["conflict_id"])
        for signal in ("M2_PWM_A", "M2_PWM_B", "M2_PWM_C"):
            self.assertEqual(GPIO_BY_SIGNAL[signal]["status"], "unresolved_conflict")
            self.assertIn("C-01", GPIO_BY_SIGNAL[signal]["conflict_id"])
        self.assertIn("C-01", IRQ["TIM8_CC"]["conflict_id"])

    def test_dma_request_ids_but_no_stream_allocation(self):
        self.assertEqual(set(DMA_REQUEST), set(EXPECTED_DMA))
        for resource, request in EXPECTED_DMA.items():
            self.assertEqual(DMA_REQUEST[resource]["trigger_or_request"], f"DMAMUX request ID(s): {request}")
            self.assertEqual(DMA_REQUEST[resource]["proposed_owner"], "UNASSIGNED")
            self.assertEqual(DMA_REQUEST[resource]["status"], "request_id_confirmed_stream_unassigned")
        streams = [row for row in RESOURCES if row["category"] in {"DMA_STREAM", "DMA_CHANNEL"}]
        self.assertEqual(len(streams), 24)
        self.assertTrue(all(row["proposed_owner"] == "UNASSIGNED" and row["status"] == "unassigned" for row in streams))
        self.assertFalse(BOARD["allocation_state"]["dma_streams_assigned"])
        self.assertFalse(BOARD["allocation_state"]["dcache_policy_assigned"])

    def test_irq_shared_vectors_and_priorities_remain_open(self):
        expected_offsets = {"ADC12": 18, "ADC3": 127, "TIM3": 29, "TIM4": 30,
                            "TIM8_BRK/TIM12": 43, "TIM8_UP/TIM13": 44,
                            "TIM8_TRGCOM/TIM14": 45, "TIM8_CC": 46,
                            "EXTI9_5": 23, "EXTI15_10": 40,
                            "DMAMUX1_OVR": 102, "DMAMUX2_OVR": 128}
        for name, offset in expected_offsets.items():
            self.assertIn(f"offset={offset}", IRQ[name]["trigger_or_request"])
        self.assertEqual(len(IRQ), 62)
        for row in IRQ.values():
            self.assertEqual(row["status"], "vector_confirmed_priority_unassigned")
            self.assertIn("NVIC priority TBD", row["trigger_or_request"])
        self.assertFalse(BOARD["allocation_state"]["irq_priorities_assigned"])

    def test_safety_signals_and_independent_hardware_hold(self):
        raw = [row for row in GPIO if row["domain"] == "ESC-PWM" or "PHASE_EN" in row["signal"] or "EN_REQ" in row["signal"]]
        self.assertEqual(len(raw), 28)
        for row in raw:
            self.assertIn("LOW functional intention only", row["safe_or_reset_requirement"])
            self.assertIn("independent external failsafe HOLD", row["safe_or_reset_requirement"])
            self.assertIn("V03_SAFE", row["source_ids"].split(";"))
        faults = [row for row in GPIO if "FAULT_N" in row["signal"]]
        self.assertEqual(len(faults), 4)
        self.assertTrue(all("Independent hardware fault latch" in row["safe_or_reset_requirement"] for row in faults))
        for row in faults + [GPIO_BY_SIGNAL["ARM_REQ"], GPIO_BY_SIGNAL["SAFETY_HEARTBEAT"]]:
            self.assertNotIn("V03_SAFE", row["source_ids"].split(";"))
        self.assertIn("never a sole arm permit", GPIO_BY_SIGNAL["ARM_REQ"]["safe_or_reset_requirement"])
        self.assertIn("External window watchdog HOLD", GPIO_BY_SIGNAL["SAFETY_HEARTBEAT"]["safe_or_reset_requirement"])
        self.assertIs(BOARD["safety_contract"]["independent_hardware_failsafe_required"], True)
        self.assertIs(BOARD["safety_contract"]["firmware_is_not_independent_failsafe"], True)

    def test_conflicts_sources_and_evidence_are_complete(self):
        defined = {row["id"] for row in BOARD["conflicts"]}
        self.assertEqual(defined, {f"C-{number:02d}" for number in range(1, 9)})
        used = set()
        for row in GPIO + RESOURCES:
            used.update(re.findall(r"C-\d{2}", row["conflict_id"]))
            self.assertTrue(row["required_evidence"].strip())
            self.assertTrue(row["source_ids"].strip())
        self.assertLessEqual(used, defined)
        source_ids = {row["source_id"] for row in SOURCES}
        self.assertEqual(len(source_ids), len(SOURCES))
        for row in GPIO + RESOURCES:
            self.assertLessEqual(set(row["source_ids"].split(";")), source_ids)
        for source in SOURCES:
            self.assertTrue(source["locator"].strip())
            self.assertTrue(source["verification"].strip())
            self.assertTrue(source["limitations"].strip())
        self.assertIn("Rev 11", next(row for row in SOURCES if row["source_id"] == "DS12110")["version_or_commit"])
        self.assertIn("Rev 9", next(row for row in SOURCES if row["source_id"] == "RM0433")["version_or_commit"])

    def test_no_status_claims_allocation_or_approval(self):
        forbidden = {"approved", "allocated", "assigned", "passed", "verified", "buildable"}
        for row in GPIO + RESOURCES:
            self.assertNotIn(row["status"].lower(), forbidden)
        self.assertEqual(BOARD["px4"]["direct_six_step_esc_driver"], "required_but_not_implemented")
        self.assertIs(BOARD["px4"]["standard_pwm_or_dshot_is_esc_control_proof"], False)

    def test_readme_reproduction_and_limits(self):
        text = (AUDIT / "README.md").read_text(encoding="utf-8")
        for phrase in ("REVIEW ONLY", "103", "18", "12", "TIM8", "PA0", "PA1",
                       "test_dcu_resource_audit.py", "製造・通電・飛行はHOLD", "G1〜G8は未合格"):
            self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
