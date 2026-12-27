#!/usr/bin/env python3
"""Generate DroneCore Universal Rev A (Candidate D) KiCad 8 Reference Project.

REVIEW ONLY: AI reference design candidate for human zero-base redesign (O-06).
Manufacturing, energization, and flight remain HOLD. No fabrication outputs are generated.
"""

from __future__ import annotations

import csv
import json
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "hardware/kicad_rev_a_candidate_d"
PINOUT_CSV = ROOT / "firmware/dcu/h743-candidate-d-review/pinout_candidate_d_100p_144p.csv"
BOM_CSV = ROOT / "hardware/rev_a_candidate_d_spec/pcba_bom_candidates_rev_a.csv"
ISO_CSV = ROOT / "hardware/rev_a_candidate_d_spec/zero_ohm_isolation_map.csv"
TP_CSV = ROOT / "hardware/rev_a_candidate_d_spec/test_points_and_swd_pads.csv"

# Deterministic UUID namespace for reproducible KiCad files
NS = uuid.UUID("7f3b5c1a-4b2e-4c9a-9d1e-2a8b6c4d0e1f")


def uid(tag: str) -> str:
    return str(uuid.uuid5(NS, tag))


def fmt(val: float) -> str:
    s = f"{val:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def esc(text: str) -> str:
    return str(text).replace("\\", "\\\\").replace('"', '\\"')


# Official STM32H743VIT6 (LQFP100) non-IO pins verified from ST STM32_open_pin_data
# commit 45c04599e2e0a788c5ed9b6218dc5a28a36041f7 (STM32H743VITx.xml)
H743_NON_IO_PINS = [
    (6, "VBAT", "3V3_FC", "power_in"),
    (10, "VSS", "GND", "power_in"),
    (11, "VDD", "3V3_FC", "power_in"),
    (14, "NRST", "H743_NRST", "input"),
    (19, "VSSA", "GND", "power_in"),
    (20, "VREF+", "3V3_FC", "power_in"),
    (21, "VDDA", "3V3_FC", "power_in"),
    (26, "VSS", "GND", "power_in"),
    (27, "VDD", "3V3_FC", "power_in"),
    (48, "VCAP1", "H743_VCAP1", "power_out"),
    (49, "VSS", "GND", "power_in"),
    (50, "VDD", "3V3_FC", "power_in"),
    (73, "VCAP2", "H743_VCAP2", "power_out"),
    (74, "VSS", "GND", "power_in"),
    (75, "VDD", "3V3_FC", "power_in"),
    (94, "BOOT0", "H743_BOOT0", "input"),
    (99, "VSS", "GND", "power_in"),
    (100, "VDD", "3V3_FC", "power_in"),
]

H743_SPARE_PINS = [
    (17, "PC2_C"),
    (18, "PC3_C"),
    (22, "PA0"),
    (23, "PA1"),
    (97, "PE0"),
    (98, "PE1"),
]


def load_h743_pinout() -> list[tuple[int, str, str, str]]:
    """Return all 100 STM32H743VIT6 pins as (pin_no, pad_name, net_name_or_NC, elec_type)."""
    pins: list[tuple[int, str, str, str]] = []
    with PINOUT_CSV.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            pins.append((int(r["lqfp100_pin"]), r["pad"], r["signal_name"], "bidirectional"))
    for pno, pname in H743_SPARE_PINS:
        pins.append((pno, pname, "NC", "bidirectional"))
    for pno, pname, net, etype in H743_NON_IO_PINS:
        pins.append((pno, pname, net, etype))
    pins.sort(key=lambda x: x[0])
    assert len(pins) == 100 and [p[0] for p in pins] == list(range(1, 101)), "Expected 100 exact pins"
    return pins


# ---------------------------------------------------------------------------
# KiCad 8 Schematic Builder
# ---------------------------------------------------------------------------
class LibSymbol:
    """Generic rectangular IC / passive / connector library symbol on 2.54mm grid."""

    def __init__(
        self,
        lib_id: str,
        ref_prefix: str,
        pins: list[tuple[str, str, str]],  # (num, name, elec_type)
        width_mm: float = 20.32,
        is_power_flag: bool = False,
    ):
        self.lib_id = lib_id
        self.ref_prefix = ref_prefix
        self.pins = pins
        self.width_mm = width_mm
        self.is_power_flag = is_power_flag
        self.pin_offsets: dict[str, tuple[float, float, int]] = {}  # pin_num -> (dx, dy, angle)
        self._compute_layout()

    def _compute_layout(self) -> None:
        if self.is_power_flag:
            self.half_w = 2.54
            self.half_h = 2.54
            self.pin_offsets["1"] = (0.0, 0.0, 90)
            return
        n = len(self.pins)
        left_n = (n + 1) // 2
        right_n = n - left_n
        rows = max(left_n, right_n, 1)
        pitch = 2.54
        # Ensure half_w is an exact multiple of 2.54 mm so every pin lands on the 2.54mm grid
        self.half_w = max(round((self.width_mm / 2.0) / 2.54) * 2.54, 2.54)
        # Snap top_y to 2.54 grid
        top_y = (rows - 1) * pitch / 2.0
        top_y = round(top_y / 2.54) * 2.54
        self.half_h = max(top_y + 2.54, 2.54)
        pin_len = 2.54
        for i in range(left_n):
            pnum, _, _ = self.pins[i]
            y = top_y - i * pitch
            self.pin_offsets[pnum] = (-(self.half_w + pin_len), y, 0)
        for j in range(right_n):
            pnum, _, _ = self.pins[left_n + j]
            y = top_y - j * pitch
            self.pin_offsets[pnum] = (self.half_w + pin_len, y, 180)

    def to_sexp(self) -> str:
        name = self.lib_id
        short = name.split(":")[-1]
        lines = [f'    (symbol "{esc(name)}"']
        if self.is_power_flag:
            lines.append("      (power)")
        lines.append("      (pin_names (offset 1.016))")
        lines.append("      (exclude_from_sim no)")
        lines.append("      (in_bom yes)")
        lines.append("      (on_board yes)")
        lines.append(
            f'      (property "Reference" "{esc(self.ref_prefix)}" (at 0 {fmt(self.half_h + 2.54)} 0) '
            '(effects (font (size 1.27 1.27))))'
        )
        lines.append(
            f'      (property "Value" "{esc(short)}" (at 0 {fmt(-(self.half_h + 2.54))} 0) '
            '(effects (font (size 1.27 1.27))))'
        )
        lines.append(
            '      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))'
        )
        lines.append(
            '      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))'
        )
        if self.is_power_flag:
            lines.append(f'      (symbol "{esc(short)}_0_1"')
            lines.append(
                '        (polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 2.286) (xy 0 3.302) (xy 1.016 2.286) (xy 0 1.27))'
                ' (stroke (width 0) (type default)) (fill (type none)))'
            )
            lines.append("      )")
            lines.append(f'      (symbol "{esc(short)}_1_1"')
            lines.append(
                '        (pin power_out line (at 0 0 90) (length 0)'
                ' (name "pwr" (effects (font (size 1.27 1.27))))'
                ' (number "1" (effects (font (size 1.27 1.27)))))'
            )
            lines.append("      )")
        else:
            lines.append(f'      (symbol "{esc(short)}_0_1"')
            lines.append(
                f"        (rectangle (start {fmt(-self.half_w)} {fmt(self.half_h)}) "
                f"(end {fmt(self.half_w)} {fmt(-self.half_h)}) "
                "(stroke (width 0.254) (type default)) (fill (type background)))"
            )
            lines.append("      )")
            lines.append(f'      (symbol "{esc(short)}_1_1"')
            for pnum, pname, etype in self.pins:
                dx, dy, ang = self.pin_offsets[pnum]
                lines.append(
                    f"        (pin {etype} line (at {fmt(dx)} {fmt(dy)} {ang}) (length 2.54) "
                    f'(name "{esc(pname)}" (effects (font (size 1.016 1.016)))) '
                    f'(number "{esc(pnum)}" (effects (font (size 1.016 1.016)))))'
                )
            lines.append("      )")
        lines.append("    )")
        return "\n".join(lines)


class SchematicSheet:
    def __init__(self, filename: str, title: str, sheet_uuid: str, root_uuid: str, page: int, paper: str = "A2"):
        self.filename = filename
        self.title = title
        self.sheet_uuid = sheet_uuid
        self.root_uuid = root_uuid
        self.page = page
        self.paper = paper
        self.lib_symbols: dict[str, LibSymbol] = {}
        self.items: list[str] = []
        self.pwr_flag_idx = 0

    def register_lib(self, sym: LibSymbol) -> None:
        self.lib_symbols[sym.lib_id] = sym

    def add_text(self, text: str, x: float, y: float, size: float = 2.0) -> None:
        self.items.append(
            f'  (text "{esc(text)}" (exclude_from_sim no) (at {fmt(x)} {fmt(y)} 0)\n'
            f'    (effects (font (size {fmt(size)} {fmt(size)})) (justify left))\n'
            f'    (uuid "{uid(self.filename + ":txt:" + str(len(self.items)))}")\n'
            "  )"
        )

    def place_symbol(
        self,
        lib: LibSymbol,
        ref: str,
        value: str,
        footprint: str,
        x: float,
        y: float,
        pin_nets: dict[str, str],
        datasheet: str = "~",
    ) -> None:
        """Place symbol on 2.54mm grid and connect every pin via wire+global_label or no_connect."""
        self.register_lib(lib)
        x = round(x / 2.54) * 2.54
        y = round(y / 2.54) * 2.54
        suid = uid(f"{self.filename}:sym:{ref}")
        path_str = f"/{self.root_uuid}" if self.sheet_uuid == self.root_uuid else f"/{self.root_uuid}/{self.sheet_uuid}"
        lines = [
            f'  (symbol (lib_id "{esc(lib.lib_id)}") (at {fmt(x)} {fmt(y)} 0) (unit 1)',
            "    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (fields_autoplaced yes)",
            f'    (uuid "{suid}")',
            f'    (property "Reference" "{esc(ref)}" (at {fmt(x)} {fmt(y - lib.half_h - 2.54)} 0) (effects (font (size 1.27 1.27))))',
            f'    (property "Value" "{esc(value)}" (at {fmt(x)} {fmt(y + lib.half_h + 2.54)} 0) (effects (font (size 1.27 1.27))))',
            f'    (property "Footprint" "{esc(footprint)}" (at {fmt(x)} {fmt(y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))',
            f'    (property "Datasheet" "{esc(datasheet)}" (at {fmt(x)} {fmt(y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))',
        ]
        for pnum, _, _ in lib.pins:
            lines.append(f'    (pin "{esc(pnum)}" (uuid "{uid(f"{self.filename}:{ref}:p:{pnum}")}"))')
        lines.append(
            f'    (instances (project "DroneCore_Universal_RevA" (path "{path_str}" (reference "{esc(ref)}") (unit 1))))'
        )
        lines.append("  )")
        self.items.append("\n".join(lines))

        # Wire every pin cleanly (KiCad sch Y increases downward, lib Y increases upward)
        for pnum, _, etype in lib.pins:
            dx, dy, ang = lib.pin_offsets[pnum]
            px = round((x + dx) / 2.54) * 2.54
            py = round((y - dy) / 2.54) * 2.54
            net = pin_nets.get(pnum, "NC")
            if net == "NC" or not net:
                if etype != "no_connect":
                    self.items.append(
                        f'  (no_connect (at {fmt(px)} {fmt(py)}) (uuid "{uid(f"{self.filename}:{ref}:nc:{pnum}")}"))'
                    )
            else:
                stub = -5.08 if ang == 0 else 5.08
                lx = round((px + stub) / 2.54) * 2.54
                lang = 180 if ang == 0 else 0
                just = "right" if ang == 0 else "left"
                self.items.append(
                    f"  (wire (pts (xy {fmt(px)} {fmt(py)}) (xy {fmt(lx)} {fmt(py)})) "
                    f'(stroke (width 0) (type default)) (uuid "{uid(f"{self.filename}:{ref}:w:{pnum}")}"))'
                )
                self.items.append(
                    f'  (global_label "{esc(net)}" (shape bidirectional) (at {fmt(lx)} {fmt(py)} {lang}) '
                    "(fields_autoplaced yes) "
                    f"(effects (font (size 1.016 1.016)) (justify {just})) "
                    f'(uuid "{uid(f"{self.filename}:{ref}:gl:{pnum}")}"))'
                )

    def add_pwr_flag(self, net: str, x: float, y: float) -> None:
        self.pwr_flag_idx += 1
        ref = f"#FLG{self.page}{self.pwr_flag_idx:02d}"
        pf_lib = LibSymbol("DCU:PWR_FLAG", "#FLG", [("1", "pwr", "power_out")], is_power_flag=True)
        self.register_lib(pf_lib)
        x = round(x / 2.54) * 2.54
        y = round(y / 2.54) * 2.54
        suid = uid(f"{self.filename}:flg:{ref}")
        path_str = f"/{self.root_uuid}" if self.sheet_uuid == self.root_uuid else f"/{self.root_uuid}/{self.sheet_uuid}"
        self.items.append(
            f'  (symbol (lib_id "DCU:PWR_FLAG") (at {fmt(x)} {fmt(y)} 0) (unit 1)\n'
            "    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (fields_autoplaced yes)\n"
            f'    (uuid "{suid}")\n'
            f'    (property "Reference" "{ref}" (at {fmt(x)} {fmt(y - 3.81)} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'    (property "Value" "PWR_FLAG" (at {fmt(x)} {fmt(y - 5.08)} 0) (effects (font (size 1.27 1.27))))\n'
            f'    (property "Footprint" "" (at {fmt(x)} {fmt(y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'    (property "Datasheet" "" (at {fmt(x)} {fmt(y)} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'    (pin "1" (uuid "{uid(f"{self.filename}:{ref}:p1")}"))'
            f'    (instances (project "DroneCore_Universal_RevA" (path "{path_str}" (reference "{ref}") (unit 1))))\n'
            "  )"
        )
        lx = x + 5.08
        self.items.append(
            f"  (wire (pts (xy {fmt(x)} {fmt(y)}) (xy {fmt(lx)} {fmt(y)})) "
            f'(stroke (width 0) (type default)) (uuid "{uid(f"{self.filename}:{ref}:w")}"))'
        )
        self.items.append(
            f'  (global_label "{esc(net)}" (shape bidirectional) (at {fmt(lx)} {fmt(y)} 0) '
            "(fields_autoplaced yes) (effects (font (size 1.016 1.016)) (justify left)) "
            f'(uuid "{uid(f"{self.filename}:{ref}:gl")}"))'
        )

    def render(self, extra_root_blocks: list[str] | None = None) -> str:
        libs = "\n".join(sym.to_sexp() for sym in self.lib_symbols.values())
        body = "\n".join(self.items + (extra_root_blocks or []))
        return (
            "(kicad_sch\n"
            "  (version 20231120)\n"
            '  (generator "dcu_rev_a_generator")\n'
            '  (generator_version "8.0")\n'
            f'  (uuid "{self.sheet_uuid}")\n'
            f'  (paper "{self.paper}")\n'
            "  (title_block\n"
            f'    (title "{esc(self.title)}")\n'
            '    (date "2026-12-27")\n'
            '    (rev "RevA-CandD-v0.1")\n'
            '    (company "DroneCore Universal (REVIEW ONLY — AI Reference Candidate O-06)")\n'
            '    (comment 1 "MANUFACTURING / ENERGIZATION / FLIGHT: HOLD")\n'
            '    (comment 2 "Baseline: ADR-014 / O-28..O-30 / STM32H743VIT6 + 4x G071 + 4x DRV8329")\n'
            "  )\n"
            "  (lib_symbols\n"
            f"{libs}\n"
            "  )\n"
            f"{body}\n"
            "  (sheet_instances\n"
            f'    (path "/" (page "{self.page}"))\n'
            "  )\n"
            ")\n"
        )


def build_schematics() -> dict[str, list[tuple[str, str, str, dict[str, str]]]]:
    """Build root + 4 hierarchical schematics and return component list for PCB sync."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    root_uuid = uid("root_sheet")
    s1_uuid = uid("sheet_01_fc")
    s2_uuid = uid("sheet_02_esc")
    s3_uuid = uid("sheet_03_pwr_safe")
    s4_uuid = uid("sheet_04_pd_chg_bms")

    # Component registry for PCB sync: (ref, value, footprint, pin_nets)
    components: list[tuple[str, str, str, dict[str, str]]] = []

    def add_comp(sheet: SchematicSheet, lib: LibSymbol, ref: str, val: str, fp: str, x: float, y: float, nets: dict[str, str]):
        sheet.place_symbol(lib, ref, val, fp, x, y, nets)
        components.append((ref, val, fp, nets))

    # Common passive/2-pin/3-pin libs
    lib_r = LibSymbol("DCU:R_0603", "R", [("1", "~", "passive"), ("2", "~", "passive")], width_mm=7.62)
    lib_c = LibSymbol("DCU:C_0603", "C", [("1", "~", "passive"), ("2", "~", "passive")], width_mm=7.62)
    lib_l = LibSymbol("DCU:L_PWR", "L", [("1", "~", "passive"), ("2", "~", "passive")], width_mm=10.16)
    lib_d = LibSymbol("DCU:D_2P", "D", [("1", "K", "passive"), ("2", "A", "passive")], width_mm=7.62)
    lib_jp2 = LibSymbol("DCU:JP_2P", "JP", [("1", "A", "passive"), ("2", "B", "passive")], width_mm=7.62)
    lib_jp3 = LibSymbol("DCU:JP_3P", "JP", [("1", "A", "passive"), ("2", "COM", "passive"), ("3", "B", "passive")], width_mm=10.16)
    lib_tp = LibSymbol("DCU:TestPoint", "TP", [("1", "TP", "passive")], width_mm=7.62)
    lib_sw = LibSymbol("DCU:SW_2P", "SW", [("1", "1", "passive"), ("2", "2", "passive")], width_mm=7.62)
    lib_xtal = LibSymbol("DCU:XTAL_2P", "Y", [("1", "1", "passive"), ("2", "2", "passive")], width_mm=7.62)

    # -----------------------------------------------------------------------
    # SHEET 01: FC STM32H743VIT6 + Sensors + microSD + ESP32-C5 + CAN + IO
    # -----------------------------------------------------------------------
    s1 = SchematicSheet("01_FC_STM32H743_Sensors_SD.kicad_sch", "Sheet 01: FC STM32H743VIT6, Dual IMU, Baro, microSD, ESP32-C5, Dual CAN, JST-GH", s1_uuid, root_uuid, 2, paper="A1")
    h743_pins = load_h743_pinout()
    lib_h743 = LibSymbol(
        "DCU:STM32H743VIT6",
        "U",
        [(str(pno), f"{pname}", etype) for pno, pname, _, etype in h743_pins],
        width_mm=40.64,
    )
    h743_nets = {str(pno): net for pno, _, net, _ in h743_pins}
    add_comp(s1, lib_h743, "U1", "STM32H743VIT6", "Package_QFP:LQFP-100_14x14mm_P0.5mm", 91.44, 152.4, h743_nets)

    # Crystals, VCAP, NRST, BOOT0, BOOT1
    add_comp(s1, lib_xtal, "Y1", "16MHz_HSE", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", 182.88, 30.48, {"1": "HSE_OSC_IN", "2": "HSE_OSC_OUT"})
    add_comp(s1, lib_xtal, "Y2", "32.768kHz_LSE", "Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm", 182.88, 45.72, {"1": "LSE_OSC32_IN", "2": "LSE_OSC32_OUT"})
    add_comp(s1, lib_c, "C1", "2.2uF_VCAP1", "Capacitor_SMD:C_0603_1608Metric", 182.88, 60.96, {"1": "H743_VCAP1", "2": "GND"})
    add_comp(s1, lib_c, "C2", "2.2uF_VCAP2", "Capacitor_SMD:C_0603_1608Metric", 182.88, 76.20, {"1": "H743_VCAP2", "2": "GND"})
    add_comp(s1, lib_r, "R1", "10k_NRST_PU", "Resistor_SMD:R_0603_1608Metric", 182.88, 91.44, {"1": "3V3_FC", "2": "H743_NRST"})
    add_comp(s1, lib_r, "R2", "10k_BOOT0_PD", "Resistor_SMD:R_0603_1608Metric", 182.88, 106.68, {"1": "H743_BOOT0", "2": "GND"})
    add_comp(s1, lib_r, "R3", "10k_BOOT1_PD", "Resistor_SMD:R_0603_1608Metric", 182.88, 121.92, {"1": "BOOT1_FIXED", "2": "GND"})

    # Dual IMUs (ICM-42688-P) & BMP390
    lib_imu = LibSymbol(
        "DCU:ICM-42688-P",
        "U",
        [
            ("1", "VDD", "power_in"), ("2", "VDDIO", "power_in"), ("3", "GND", "power_in"),
            ("4", "SCK", "input"), ("5", "MISO", "output"), ("6", "MOSI", "input"),
            ("7", "CS", "input"), ("8", "INT1", "output"),
        ],
        width_mm=20.32,
    )
    add_comp(s1, lib_imu, "U19", "ICM-42688-P_IMU1", "Package_LGA:LGA-14_3x2.5mm_P0.5mm", 243.84, 40.64, {
        "1": "3V3_IMU", "2": "3V3_IMU", "3": "GND",
        "4": "SPI1_SCK_IMU1", "5": "SPI1_MISO_IMU1", "6": "SPI1_MOSI_IMU1",
        "7": "IMU1_CS", "8": "IMU1_DRDY",
    })
    add_comp(s1, lib_imu, "U20", "ICM-42688-P_IMU2", "Package_LGA:LGA-14_3x2.5mm_P0.5mm", 243.84, 81.28, {
        "1": "3V3_IMU", "2": "3V3_IMU", "3": "GND",
        "4": "SPI4_SCK_IMU2", "5": "SPI4_MISO_IMU2", "6": "SPI4_MOSI_IMU2",
        "7": "IMU2_CS", "8": "IMU2_DRDY",
    })
    lib_baro = LibSymbol(
        "DCU:BMP390",
        "U",
        [("1", "VDD", "power_in"), ("2", "GND", "power_in"), ("3", "SCL", "input"), ("4", "SDA", "bidirectional")],
        width_mm=17.78,
    )
    add_comp(s1, lib_baro, "U21", "BMP390", "Package_LGA:Bosch_LGA-10_2x2mm_P0.5mm", 243.84, 116.84, {
        "1": "3V3_FC", "2": "GND", "3": "I2C1_SCL_SENSOR", "4": "I2C1_SDA_SENSOR",
    })

    # 4-bit microSD Socket (O-29 / ADR-014)
    lib_sd = LibSymbol(
        "DCU:MicroSD_4bit",
        "J",
        [
            ("1", "DAT2", "bidirectional"), ("2", "CD/DAT3", "bidirectional"), ("3", "CMD", "bidirectional"),
            ("4", "VDD", "power_in"), ("5", "CLK", "input"), ("6", "VSS", "power_in"),
            ("7", "DAT0", "bidirectional"), ("8", "DAT1", "bidirectional"), ("9", "CD_SW", "passive"),
        ],
        width_mm=20.32,
    )
    add_comp(s1, lib_sd, "J_SD", "MicroSD_PushPush_4bit", "Connector_Card:microSD_HC_Molex_104031-0811", 243.84, 162.56, {
        "1": "SDMMC1_D2", "2": "SDMMC1_D3", "3": "SDMMC1_CMD",
        "4": "3V3_FC", "5": "SDMMC1_CK", "6": "GND",
        "7": "SDMMC1_D0", "8": "SDMMC1_D1", "9": "SD_DETECT",
    })

    # ESP32-C5-WROOM-1-N4
    lib_esp = LibSymbol(
        "DCU:ESP32-C5-WROOM-1",
        "U",
        [
            ("1", "3V3", "power_in"), ("2", "GND", "power_in"), ("3", "EN", "input"),
            ("4", "BOOT", "input"), ("5", "TXD", "output"), ("6", "RXD", "input"),
            ("7", "STATUS", "output"),
        ],
        width_mm=22.86,
    )
    add_comp(s1, lib_esp, "U22", "ESP32-C5-WROOM-1-N4", "RF_Module:ESP32-C5-WROOM-1_18x25.5mm", 243.84, 213.36, {
        "1": "3V3_ESP", "2": "GND", "3": "ESP_EN",
        "4": "ESP_BOOT", "5": "USART2_RX_ESP", "6": "USART2_TX_ESP", "7": "ESP_STATUS",
    })

    # Dual CAN FD transceivers (TCAN332G)
    lib_can = LibSymbol(
        "DCU:TCAN332G",
        "U",
        [
            ("1", "TXD", "input"), ("2", "GND", "power_in"), ("3", "VCC", "power_in"), ("4", "RXD", "output"),
            ("5", "NC", "no_connect"), ("6", "CANL", "bidirectional"), ("7", "CANH", "bidirectional"), ("8", "S", "input"),
        ],
        width_mm=20.32,
    )
    add_comp(s1, lib_can, "U23", "TCAN332G_CAN1", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", 325.12, 40.64, {
        "1": "FDCAN1_TX", "2": "GND", "3": "3V3_FC", "4": "FDCAN1_RX",
        "5": "NC", "6": "CAN1_L", "7": "CAN1_H", "8": "GND",
    })
    add_comp(s1, lib_can, "U24", "TCAN332G_CAN2", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", 325.12, 81.28, {
        "1": "FDCAN2_TX_INTERDCU", "2": "GND", "3": "3V3_FC", "4": "FDCAN2_RX_INTERDCU",
        "5": "NC", "6": "CAN2_L", "7": "CAN2_H", "8": "GND",
    })

    # JST-GH Locking I/O Connectors (J_IO1..J_IO9) + SWD-FC Pogo Pads
    lib_gh4 = LibSymbol("DCU:JST_GH_4P", "J", [(str(i), f"P{i}", "passive") for i in range(1, 5)], width_mm=15.24)
    lib_gh6 = LibSymbol("DCU:JST_GH_6P", "J", [(str(i), f"P{i}", "passive") for i in range(1, 7)], width_mm=15.24)
    lib_swd5 = LibSymbol("DCU:SWD_POGO_5P", "J", [("1", "3V3", "passive"), ("2", "SWDIO", "passive"), ("3", "SWCLK", "passive"), ("4", "NRST", "passive"), ("5", "GND", "passive")], width_mm=17.78)

    add_comp(s1, lib_gh6, "J_IO1", "JST_GH_6P_GNSS", "Connector_JST:JST_GH_SM06B-GHS-TB_1x06-1MP_P1.25mm_Horizontal", 406.40, 35.56, {
        "1": "5V_MAIN", "2": "USART3_TX_GNSS", "3": "USART3_RX_GNSS", "4": "I2C1_SCL_SENSOR", "5": "I2C1_SDA_SENSOR", "6": "GND",
    })
    add_comp(s1, lib_gh4, "J_IO2", "JST_GH_4P_RC", "Connector_JST:JST_GH_SM04B-GHS-TB_1x04-1MP_P1.25mm_Horizontal", 406.40, 71.12, {
        "1": "5V_MAIN", "2": "USART1_TX_RC", "3": "USART1_RX_RC", "4": "GND",
    })
    add_comp(s1, lib_gh4, "J_IO3", "JST_GH_4P_CAN1", "Connector_JST:JST_GH_SM04B-GHS-TB_1x04-1MP_P1.25mm_Horizontal", 406.40, 101.60, {
        "1": "5V_MAIN", "2": "CAN1_H", "3": "CAN1_L", "4": "GND",
    })
    add_comp(s1, lib_gh4, "J_IO4", "JST_GH_4P_CAN2_DUAL", "Connector_JST:JST_GH_SM04B-GHS-TB_1x04-1MP_P1.25mm_Horizontal", 406.40, 132.08, {
        "1": "5V_MAIN", "2": "CAN2_H", "3": "CAN2_L", "4": "GND",
    })
    add_comp(s1, lib_gh6, "J_IO5", "JST_GH_6P_AUX_PWM", "Connector_JST:JST_GH_SM06B-GHS-TB_1x06-1MP_P1.25mm_Horizontal", 406.40, 167.64, {
        "1": "5V_MAIN", "2": "AUX1_PWM_DSHOT", "3": "AUX2_PWM_DSHOT", "4": "AUX3_PWM_DSHOT", "5": "AUX4_PWM_DSHOT", "6": "GND",
    })
    add_comp(s1, lib_gh4, "J_IO6", "JST_GH_4P_AUX_UART", "Connector_JST:JST_GH_SM04B-GHS-TB_1x04-1MP_P1.25mm_Horizontal", 406.40, 203.20, {
        "1": "5V_MAIN", "2": "USART6_TX_AUX", "3": "USART6_RX_AUX", "4": "GND",
    })
    add_comp(s1, lib_gh4, "J_IO7", "JST_GH_4P_I2C_EXT", "Connector_JST:JST_GH_SM04B-GHS-TB_1x04-1MP_P1.25mm_Horizontal", 406.40, 233.68, {
        "1": "3V3_FC", "2": "I2C1_SCL_SENSOR", "3": "I2C1_SDA_SENSOR", "4": "GND",
    })
    add_comp(s1, lib_gh6, "J_IO8", "JST_GH_6P_DUAL_INTERLOCK", "Connector_JST:JST_GH_SM06B-GHS-TB_1x06-1MP_P1.25mm_Horizontal", 487.68, 35.56, {
        "1": "EXT_INTERLOCK_OUT", "2": "EXT_INTERLOCK_IN", "3": "UART7_TX_DUAL_AUX", "4": "UART7_RX_ESC_TELEM", "5": "3V3_FC", "6": "GND",
    })
    add_comp(s1, lib_gh6, "J_IO9", "JST_GH_6P_SWD_FC", "Connector_JST:JST_GH_SM06B-GHS-TB_1x06-1MP_P1.25mm_Horizontal", 487.68, 76.20, {
        "1": "3V3_FC", "2": "SWDIO", "3": "SWCLK", "4": "SWO", "5": "H743_NRST", "6": "GND",
    })
    add_comp(s1, lib_swd5, "J_SWD_FC", "SWD-FC_POGO_5P", "DCU_RevA:SWD_Pogo_5Pin_1.27mm_Bottom", 487.68, 116.84, {
        "1": "3V3_FC", "2": "SWDIO", "3": "SWCLK", "4": "H743_NRST", "5": "GND",
    })

    # UI & Thermistors
    add_comp(s1, lib_r, "BZ1", "BUZZER_5V", "Buzzer_Beeper:Buzzer_SMD_5x5mm", 325.12, 132.08, {"1": "5V_MAIN", "2": "BUZZER_DRV"})
    add_comp(s1, lib_sw, "SW1", "USER_BTN", "Button_Switch_SMD:SW_SPST_PTS810", 325.12, 152.40, {"1": "USER_BTN", "2": "GND"})
    add_comp(s1, lib_sw, "SW2", "USER_SAFE_SWITCH", "Button_Switch_SMD:SW_SPST_PTS810", 325.12, 172.72, {"1": "USER_SAFE_SWITCH", "2": "GND"})
    add_comp(s1, lib_d, "D_STAT", "LED_STATUS_GRN", "LED_SMD:LED_0603_1608Metric", 325.12, 193.04, {"1": "GND", "2": "LED_STATUS"})
    add_comp(s1, lib_d, "D_FLT", "LED_FAULT_RED", "LED_SMD:LED_0603_1608Metric", 325.12, 213.36, {"1": "GND", "2": "LED_FAULT"})
    add_comp(s1, lib_r, "NTC1", "10k_NTC_BOARD", "Resistor_SMD:R_0603_1608Metric", 325.12, 233.68, {"1": "BOARD_TEMP_NTC", "2": "GND"})
    add_comp(s1, lib_r, "NTC2", "10k_NTC_ESC", "Resistor_SMD:R_0603_1608Metric", 325.12, 248.92, {"1": "ESC_TEMP_NTC", "2": "GND"})
    add_comp(s1, lib_r, "R_NTC1", "10k_NTC1_PU", "Resistor_SMD:R_0603_1608Metric", 325.12, 264.16, {"1": "3V3_FC", "2": "BOARD_TEMP_NTC"})
    add_comp(s1, lib_r, "R_NTC2", "10k_NTC2_PU", "Resistor_SMD:R_0603_1608Metric", 325.12, 279.40, {"1": "3V3_FC", "2": "ESC_TEMP_NTC"})

    # -----------------------------------------------------------------------
    # SHEET 02: 4x ESC (STM32G071 + TI DRV8329 + 24x BSC028N06NS + MR30 + ISO-01)
    # -----------------------------------------------------------------------
    s2 = SchematicSheet("02_ESC_4x_G071_DRV8329.kicad_sch", "Sheet 02: 4x Independent ESC (STM32G071G8U6 + TI DRV8329 + 24x BSC028N06NS + MR30 + ISO-01A..D)", s2_uuid, root_uuid, 3, paper="A1")
    lib_g071 = LibSymbol(
        "DCU:STM32G071G8U6",
        "U",
        [
            ("1", "VDD", "power_in"), ("2", "VSS", "power_in"), ("3", "DSHOT_IN", "bidirectional"),
            ("4", "TELEM_TX", "output"), ("5", "INHA", "output"), ("6", "INLA", "output"),
            ("7", "INHB", "output"), ("8", "INLB", "output"), ("9", "INHC", "output"), ("10", "INLC", "output"),
            ("11", "CSA_SO", "input"), ("12", "SWDIO", "bidirectional"), ("13", "SWCLK", "input"), ("14", "NRST", "input"),
        ],
        width_mm=25.40,
    )
    lib_drv = LibSymbol(
        "DCU:DRV8329",
        "U",
        [
            ("1", "VM", "power_in"), ("2", "GND", "power_in"), ("3", "DRVOFF", "input"), ("4", "nFAULT", "open_collector"),
            ("5", "INHA", "input"), ("6", "INLA", "input"), ("7", "INHB", "input"), ("8", "INLB", "input"),
            ("9", "INHC", "input"), ("10", "INLC", "input"),
            ("11", "GHA", "output"), ("12", "GLA", "output"), ("13", "GHB", "output"), ("14", "GLB", "output"),
            ("15", "GHC", "output"), ("16", "GLC", "output"),
            ("17", "SHA", "bidirectional"), ("18", "SHB", "bidirectional"), ("19", "SHC", "bidirectional"),
            ("20", "SP", "input"), ("21", "SN", "input"), ("22", "SO", "output"),
        ],
        width_mm=27.94,
    )
    lib_fet = LibSymbol("DCU:BSC028N06NS", "Q", [("1", "G", "input"), ("2", "D", "passive"), ("3", "S", "passive")], width_mm=10.16)
    lib_mr30 = LibSymbol("DCU:MR30_3P", "J", [("1", "PH_A", "passive"), ("2", "PH_B", "passive"), ("3", "PH_C", "passive")], width_mm=12.70)
    lib_swd4 = LibSymbol("DCU:SWD_POGO_4P", "J", [("1", "SWDIO", "passive"), ("2", "SWCLK", "passive"), ("3", "NRST", "passive"), ("4", "GND", "passive")], width_mm=15.24)

    for idx in range(1, 5):
        y_base = 55.88 + (idx - 1) * 114.30
        u_g0 = f"U{idx + 1}"       # U2..U5
        u_drv = f"U{idx + 5}"      # U6..U9
        vbat_net = f"ESC{idx}_VBAT"
        sh_src = f"ESC{idx}_LS_SRC"
        add_comp(s2, lib_jp2, f"JP_ESC{idx}", f"ISO-01{chr(64+idx)}_0R_2512", "DCU_RevA:SolderBridge_Heavy_2512", 40.64, y_base - 25.4, {
            "1": "VBAT_MAIN", "2": vbat_net,
        })
        add_comp(s2, lib_g071, u_g0, f"STM32G071G8U6_ESC{idx}", "Package_DFN_QFN:UFQFPN-28_4x4mm_P0.5mm", 91.44, y_base, {
            "1": "3V3_ESC_MCU", "2": "GND", "3": f"ESC{idx}_DSHOT", "4": f"ESC{idx}_TELEM_RAW",
            "5": f"ESC{idx}_INHA", "6": f"ESC{idx}_INLA", "7": f"ESC{idx}_INHB", "8": f"ESC{idx}_INLB",
            "9": f"ESC{idx}_INHC", "10": f"ESC{idx}_INLC", "11": f"ESC{idx}_CSA_SO",
            "12": f"ESC{idx}_SWDIO", "13": f"ESC{idx}_SWCLK", "14": f"ESC{idx}_NRST",
        })
        # Combine ESC telemetry via 1k series resistor to avoid multi-output ERC clash on UART7_RX_ESC_TELEM
        add_comp(s2, lib_r, f"R_TEL{idx}", "1k_TELEM", "Resistor_SMD:R_0603_1608Metric", 132.08, y_base - 30.48, {
            "1": f"ESC{idx}_TELEM_RAW", "2": "UART7_RX_ESC_TELEM",
        })
        add_comp(s2, lib_swd4, f"J_SWD_ESC{idx}", f"SWD-ESC{idx}_POGO_4P", "DCU_RevA:SWD_Pogo_4Pin_1.27mm_Bottom", 132.08, y_base + 25.4, {
            "1": f"ESC{idx}_SWDIO", "2": f"ESC{idx}_SWCLK", "3": f"ESC{idx}_NRST", "4": "GND",
        })
        add_comp(s2, lib_drv, u_drv, f"DRV8329_ESC{idx}", "Package_DFN_QFN:Texas_WQFN-36_4x5mm_P0.4mm", 203.20, y_base, {
            "1": vbat_net, "2": "GND", "3": "DRVOFF_BUS", "4": "ESC_FAULT_OR_N",
            "5": f"ESC{idx}_INHA", "6": f"ESC{idx}_INLA", "7": f"ESC{idx}_INHB", "8": f"ESC{idx}_INLB",
            "9": f"ESC{idx}_INHC", "10": f"ESC{idx}_INLC",
            "11": f"ESC{idx}_GHA", "12": f"ESC{idx}_GLA", "13": f"ESC{idx}_GHB", "14": f"ESC{idx}_GLB",
            "15": f"ESC{idx}_GHC", "16": f"ESC{idx}_GLC",
            "17": f"ESC{idx}_PHASE_A", "18": f"ESC{idx}_PHASE_B", "19": f"ESC{idx}_PHASE_C",
            "20": sh_src, "21": "GND", "22": f"ESC{idx}_CSA_SO",
        })
        # 6x BSC028N06NS MOSFETs per ESC (Q1..Q24)
        phases = ["A", "B", "C"]
        for p_i, ph in enumerate(phases):
            q_hi = (idx - 1) * 6 + p_i * 2 + 1
            q_lo = q_hi + 1
            qx = 294.64 + p_i * 55.88
            add_comp(s2, lib_fet, f"Q{q_hi}", "BSC028N06NS", "Package_TO_SOT_SMD:TDSON-8-1", qx, y_base - 25.4, {
                "1": f"ESC{idx}_GH{ph}", "2": vbat_net, "3": f"ESC{idx}_PHASE_{ph}",
            })
            add_comp(s2, lib_fet, f"Q{q_lo}", "BSC028N06NS", "Package_TO_SOT_SMD:TDSON-8-1", qx, y_base + 15.24, {
                "1": f"ESC{idx}_GL{ph}", "2": f"ESC{idx}_PHASE_{ph}", "3": sh_src,
            })
        add_comp(s2, lib_r, f"R_SH{idx}", "1mOhm_2512_3W", "Resistor_SMD:R_2512_6332Metric", 472.44, y_base + 15.24, {
            "1": sh_src, "2": "GND",
        })
        add_comp(s2, lib_mr30, f"J_M{idx}", f"MR30PW-M_M{idx}", "DCU_RevA:Amass_MR30PW-M_3Pin_THT", 472.44, y_base - 20.32, {
            "1": f"ESC{idx}_PHASE_A", "2": f"ESC{idx}_PHASE_B", "3": f"ESC{idx}_PHASE_C",
        })

    # -----------------------------------------------------------------------
    # SHEET 03: Power, Independent Hardware Safety Chain, ISO-03..10, TP-01..18
    # -----------------------------------------------------------------------
    s3 = SchematicSheet("03_Power_Safety_DualDCU.kicad_sch", "Sheet 03: Power Rails (LM76003/TPS62827/LM74700), Independent HW Safety (TPS3813/DRVOFF), ISO-03..10, TP-01..18", s3_uuid, root_uuid, 4, paper="A1")
    lib_xt60 = LibSymbol("DCU:XT60PW-M", "J", [("1", "VBAT+", "passive"), ("2", "GND", "passive")], width_mm=12.70)
    lib_ina = LibSymbol("DCU:INA180", "U", [("1", "OUT", "output"), ("2", "GND", "power_in"), ("3", "IN+", "input"), ("4", "IN-", "input"), ("5", "VS", "power_in")], width_mm=17.78)
    lib_buck = LibSymbol("DCU:BUCK_REG", "U", [("1", "VIN", "power_in"), ("2", "GND", "power_in"), ("3", "SW", "passive"), ("4", "VOUT", "power_out")], width_mm=20.32)
    lib_ldo = LibSymbol("DCU:LDO_3V3_IMU", "U", [("1", "VIN", "power_in"), ("2", "GND", "power_in"), ("3", "VOUT", "power_out")], width_mm=17.78)
    lib_oring = LibSymbol("DCU:LM74700_ORING", "U", [("1", "IN", "power_in"), ("2", "GND", "power_in"), ("3", "OUT", "passive")], width_mm=20.32)
    lib_wdt = LibSymbol("DCU:TPS3813K33", "U", [("1", "VDD", "power_in"), ("2", "GND", "power_in"), ("3", "WDI", "input"), ("4", "RESET_N", "output")], width_mm=20.32)
    lib_and1 = LibSymbol("DCU:SN74LVC1G08", "U", [("1", "A", "input"), ("2", "B", "input"), ("3", "GND", "power_in"), ("4", "Y", "output"), ("5", "VCC", "power_in")], width_mm=17.78)
    lib_and2 = LibSymbol("DCU:SN74LVC2G08", "U", [("1", "1A", "input"), ("2", "1B", "input"), ("3", "1Y", "output"), ("4", "2A", "input"), ("5", "2B", "input"), ("6", "2Y", "output"), ("7", "VCC", "power_in"), ("8", "GND", "power_in")], width_mm=20.32)
    lib_inv = LibSymbol("DCU:SN74LVC1G04", "U", [("1", "A", "input"), ("2", "GND", "power_in"), ("3", "Y", "output"), ("4", "VCC", "power_in")], width_mm=15.24)

    # Battery input + Main Shunt + VBAT divider
    add_comp(s3, lib_xt60, "J_BAT", "XT60PW-M", "DCU_RevA:Amass_XT60PW-M_2Pin_THT", 45.72, 45.72, {"1": "VBAT_PACK_IN", "2": "GND"})
    add_comp(s3, lib_r, "R_SH_MAIN", "0.5mOhm_2512_5W", "Resistor_SMD:R_2512_6332Metric", 101.60, 45.72, {"1": "VBAT_PACK_IN", "2": "VBAT_MAIN"})
    add_comp(s3, lib_ina, "U25", "INA180A1IDBVR", "Package_TO_SOT_SMD:SOT-23-5", 162.56, 45.72, {
        "1": "IBAT_SENSE", "2": "GND", "3": "VBAT_PACK_IN", "4": "VBAT_MAIN", "5": "3V3_FC",
    })
    add_comp(s3, lib_r, "R_VBAT1", "100k_VBAT_DIV", "Resistor_SMD:R_0603_1608Metric", 45.72, 86.36, {"1": "VBAT_MAIN", "2": "VBAT_SENSE"})
    add_comp(s3, lib_r, "R_VBAT2", "10k_VBAT_DIV", "Resistor_SMD:R_0603_1608Metric", 101.60, 86.36, {"1": "VBAT_SENSE", "2": "GND"})

    # Power Rails + ISO-03..07
    add_comp(s3, lib_r, "R_ISO_5V", "ISO-03_0R_1206", "Resistor_SMD:R_1206_3216Metric", 45.72, 132.08, {"1": "VBAT_MAIN", "2": "BUCK_5V_IN"})
    add_comp(s3, lib_buck, "U16", "LM76003RNPR_5V", "Package_DFN_QFN:Texas_WQFN-30_4x6mm", 116.84, 132.08, {"1": "BUCK_5V_IN", "2": "GND", "3": "BUCK_5V_SW", "4": "5V_BUCK_OUT"})
    add_comp(s3, lib_l, "L_5V", "10uH_5A", "Inductor_SMD:L_6.3x6.3_H3", 182.88, 132.08, {"1": "BUCK_5V_SW", "2": "5V_BUCK_OUT"})
    add_comp(s3, lib_oring, "U18A", "LM74700-Q1_5V_OR", "Package_TO_SOT_SMD:SOT-23-6", 254.00, 132.08, {"1": "5V_BUCK_OUT", "2": "GND", "3": "5V_MAIN"})
    add_comp(s3, lib_oring, "U18B", "TPS2121_USB_OR", "Package_DFN_QFN:VQFN-12_3x3mm", 254.00, 167.64, {"1": "VBUS_5V_SAFE", "2": "GND", "3": "5V_MAIN"})

    add_comp(s3, lib_r, "R_ISO_3V3", "ISO-04_0R_1206", "Resistor_SMD:R_1206_3216Metric", 45.72, 182.88, {"1": "5V_MAIN", "2": "BUCK_3V3_IN"})
    add_comp(s3, lib_buck, "U17", "TPS62827DMQR_3V3", "Package_SON:Texas_VSON-HR-6_1.5x2mm", 116.84, 182.88, {"1": "BUCK_3V3_IN", "2": "GND", "3": "BUCK_3V3_SW", "4": "3V3_FC"})
    add_comp(s3, lib_l, "L_3V3", "1uH_5A", "Inductor_SMD:L_4.0x4.0_H2", 182.88, 182.88, {"1": "BUCK_3V3_SW", "2": "3V3_FC"})

    add_comp(s3, lib_r, "R_ISO_ESC3V3", "ISO-05_0R_0805", "Resistor_SMD:R_0805_2012Metric", 45.72, 223.52, {"1": "3V3_FC", "2": "3V3_ESC_MCU"})
    add_comp(s3, lib_r, "R_ISO_ESP", "ISO-06_0R_0805", "Resistor_SMD:R_0805_2012Metric", 116.84, 223.52, {"1": "3V3_FC", "2": "3V3_ESP"})
    add_comp(s3, lib_r, "R_ISO_IMU", "ISO-07_0R_0603", "Resistor_SMD:R_0603_1608Metric", 182.88, 223.52, {"1": "3V3_FC", "2": "3V3_IMU_LDO_IN"})
    add_comp(s3, lib_ldo, "U27", "TPS7A2033_IMU_LDO", "Package_TO_SOT_SMD:SOT-23-5", 254.00, 223.52, {"1": "3V3_IMU_LDO_IN", "2": "GND", "3": "3V3_IMU"})

    # Independent Hardware Safety Chain (TPS3813K33 -> AND gates -> Inverter -> ISO-08 -> DRVOFF_BUS)
    add_comp(s3, lib_wdt, "U10", "TPS3813K33DBVR", "Package_TO_SOT_SMD:SOT-23-6", 355.60, 45.72, {
        "1": "3V3_FC", "2": "GND", "3": "SAFETY_HEARTBEAT", "4": "HW_WDT_OK",
    })
    add_comp(s3, lib_jp3, "JP_DUAL_MODE", "ISO-09_DUAL_MODE", "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical", 355.60, 91.44, {
        "1": "EXT_INTERLOCK_IN", "2": "SAFE_PERMIT_EXT_IN", "3": "3V3_FC",
    })
    add_comp(s3, lib_jp2, "JP_CHG_INHIBIT", "ISO-10_CHG_INHIBIT", "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", 355.60, 127.00, {
        "1": "HW_CHG_ACTIVE", "2": "SAFE_PERMIT_CHG_RAW",
    })
    add_comp(s3, lib_inv, "U26B", "SN74LVC1G04_CHG_INV", "Package_TO_SOT_SMD:SOT-353_SC-70-5", 426.72, 127.00, {
        "1": "SAFE_PERMIT_CHG_RAW", "2": "GND", "3": "SAFE_PERMIT_CHG_N", "4": "3V3_FC",
    })
    add_comp(s3, lib_and2, "U12", "SN74LVC2G08_SAFE1", "Package_TO_SOT_SMD:VSSOP-8_2.3x2mm_P0.5mm", 426.72, 60.96, {
        "1": "ARM_REQ", "2": "HW_WDT_OK", "3": "SAFE_STAGE1",
        "4": "SAFE_PERMIT_CHG_N", "5": "SAFE_PERMIT_EXT_IN", "6": "SAFE_STAGE2",
        "7": "3V3_FC", "8": "GND",
    })
    add_comp(s3, lib_and1, "U11", "SN74LVC1G08_SAFE2", "Package_TO_SOT_SMD:SOT-353_SC-70-5", 497.84, 60.96, {
        "1": "SAFE_STAGE1", "2": "SAFE_STAGE2", "3": "GND", "4": "SAFE_PERMIT", "5": "3V3_FC",
    })
    add_comp(s3, lib_r, "R_SAFE_FB", "1k_SAFE_FB", "Resistor_SMD:R_0603_1608Metric", 497.84, 96.52, {
        "1": "SAFE_PERMIT", "2": "SAFETY_STATE_IN",
    })
    add_comp(s3, lib_inv, "U26", "SN74LVC1G04_DRVOFF", "Package_TO_SOT_SMD:SOT-353_SC-70-5", 558.80, 60.96, {
        "1": "SAFE_PERMIT", "2": "GND", "3": "SAFE_PERMIT_INV", "4": "3V3_FC",
    })
    add_comp(s3, lib_r, "R_ISO_DRVOFF", "ISO-08_0R_0603", "Resistor_SMD:R_0603_1608Metric", 619.76, 60.96, {
        "1": "SAFE_PERMIT_INV", "2": "DRVOFF_BUS",
    })
    add_comp(s3, lib_r, "R_DRVOFF_PU", "10k_DRVOFF_FAILSAFE_PU", "Resistor_SMD:R_0603_1608Metric", 619.76, 96.52, {
        "1": "3V3_FC", "2": "DRVOFF_BUS",
    })
    add_comp(s3, lib_r, "R_ARM_PD", "10k_ARM_PD", "Resistor_SMD:R_0603_1608Metric", 497.84, 127.00, {
        "1": "ARM_REQ", "2": "GND",
    })
    add_comp(s3, lib_r, "R_FLT_PU", "10k_ESC_FAULT_PU", "Resistor_SMD:R_0603_1608Metric", 558.80, 127.00, {
        "1": "3V3_FC", "2": "ESC_FAULT_OR_N",
    })

    # 18 Oscilloscope Test Points (TP-01 .. TP-18)
    tp_map = [
        ("TP1", "TP-01_VBAT_MAIN", "VBAT_MAIN"),
        ("TP2", "TP-02_5V_MAIN", "5V_MAIN"),
        ("TP3", "TP-03_3V3_FC", "3V3_FC"),
        ("TP4", "TP-04_3V3_ESC_MCU", "3V3_ESC_MCU"),
        ("TP5", "TP-05_3V3_IMU", "3V3_IMU"),
        ("TP6", "TP-06_PA9_VBUS_DIV", "USB_OTG_FS_VBUS"),
        ("TP7", "TP-07_SAFE_PERMIT", "SAFE_PERMIT"),
        ("TP8", "TP-08_DRVOFF_BUS", "DRVOFF_BUS"),
        ("TP9", "TP-09_ARM_REQ", "ARM_REQ"),
        ("TP10", "TP-10_SAFETY_HEARTBEAT", "SAFETY_HEARTBEAT"),
        ("TP11", "TP-11_HW_WDT_OK", "HW_WDT_OK"),
        ("TP12", "TP-12_HW_CHG_ACTIVE", "HW_CHG_ACTIVE"),
        ("TP13", "TP-13_ESC_FAULT_OR_N", "ESC_FAULT_OR_N"),
        ("TP14", "TP-14_EXT_INTERLOCK_IN", "EXT_INTERLOCK_IN"),
        ("TP15", "TP-15_ESC1_DSHOT", "ESC1_DSHOT"),
        ("TP16", "TP-16_ESC1_PHASE_A", "ESC1_PHASE_A"),
        ("TP17", "TP-17_GND_STAR_REF", "GND"),
        ("TP18", "TP-18_IBAT_AMP_OUT", "IBAT_SENSE"),
    ]
    for i, (tref, tval, tnet) in enumerate(tp_map):
        col = i % 6
        row = i // 6
        add_comp(s3, lib_tp, tref, tval, "TestPoint:TestPoint_Pad_D1.2mm", 355.60 + col * 55.88, 193.04 + row * 25.4, {"1": tnet})

    # Power flags on Sheet 03 so KiCad ERC verifies all isolated/passive power domains are driven
    pwr_nets_for_flags = [
        "GND", "VBAT_PACK_IN", "VBAT_MAIN", "BUCK_5V_IN", "BUCK_3V3_IN",
        "5V_MAIN", "3V3_ESC_MCU", "3V3_ESP", "3V3_IMU_LDO_IN",
        "ESC1_VBAT", "ESC2_VBAT", "ESC3_VBAT", "ESC4_VBAT",
        "VBUS_USBC", "VBUS_5V_SAFE",
    ]
    for i, pnet in enumerate(pwr_nets_for_flags):
        s3.add_pwr_flag(pnet, 45.72 + (i % 5) * 45.72, 279.40 + (i // 5) * 15.24)

    # -----------------------------------------------------------------------
    # SHEET 04: USB-C PD 60W (TPS25730A) + Charger (BQ25756E) + BMS (BQ76942)
    # -----------------------------------------------------------------------
    s4 = SchematicSheet("04_USBC_PD_Charger_BMS.kicad_sch", "Sheet 04: USB-C PD 60W (TPS25730A) + Buck-Boost Charger (BQ25756E) + 3-10S BMS (BQ76942) + ISO-02", s4_uuid, root_uuid, 5, paper="A2")
    lib_usbc = LibSymbol("DCU:USB_C_16P", "J", [
        ("1", "VBUS", "passive"), ("2", "GND", "passive"), ("3", "D+", "bidirectional"),
        ("4", "D-", "bidirectional"), ("5", "CC1", "bidirectional"), ("6", "CC2", "bidirectional"),
    ], width_mm=17.78)
    lib_pd = LibSymbol("DCU:TPS25730A", "U", [
        ("1", "VBUS", "power_in"), ("2", "GND", "power_in"), ("3", "CC1", "bidirectional"), ("4", "CC2", "bidirectional"),
        ("5", "SCL", "input"), ("6", "SDA", "bidirectional"), ("7", "PD_OK", "output"),
        ("8", "VBUS_PRES", "output"), ("9", "HW_CHG_ACT", "output"), ("10", "PPHV", "power_out"),
    ], width_mm=25.40)
    lib_chg = LibSymbol("DCU:BQ25756E", "U", [
        ("1", "VAC", "power_in"), ("2", "GND", "power_in"), ("3", "SCL", "input"), ("4", "SDA", "bidirectional"),
        ("5", "nINT", "open_collector"), ("6", "SW1", "passive"), ("7", "SW2", "passive"), ("8", "BAT", "power_out"),
    ], width_mm=25.40)
    lib_bms = LibSymbol("DCU:BQ76942", "U", [
        ("1", "BAT", "power_in"), ("2", "GND", "power_in"), ("3", "SCL", "input"), ("4", "SDA", "bidirectional"),
        ("5", "nALERT", "open_collector"), ("6", "VC1", "input"), ("7", "VC2", "input"), ("8", "VC3", "input"),
        ("9", "VC4", "input"), ("10", "VC5", "input"), ("11", "VC6", "input"),
    ], width_mm=25.40)
    lib_xh7 = LibSymbol("DCU:JST_XH_7P_BAL", "J", [
        ("1", "GND", "passive"), ("2", "VC1", "passive"), ("3", "VC2", "passive"), ("4", "VC3", "passive"),
        ("5", "VC4", "passive"), ("6", "VC5", "passive"), ("7", "VC6", "passive"),
    ], width_mm=15.24)

    add_comp(s4, lib_usbc, "J_USB", "USB-C_16P_PD60W", "Connector_USB:USB_C_Receptacle_GCT_USB4105", 50.80, 60.96, {
        "1": "VBUS_USBC", "2": "GND", "3": "USB_OTG_FS_DP", "4": "USB_OTG_FS_DM", "5": "USB_CC1", "6": "USB_CC2",
    })
    # H-11 PA9 VBUS Divider (20V PD -> <=3.3V clamped)
    add_comp(s4, lib_r, "R_VBUS1", "51k_H11_DIV", "Resistor_SMD:R_0603_1608Metric", 50.80, 111.76, {"1": "VBUS_USBC", "2": "USB_OTG_FS_VBUS"})
    add_comp(s4, lib_r, "R_VBUS2", "10k_H11_DIV", "Resistor_SMD:R_0603_1608Metric", 101.60, 111.76, {"1": "USB_OTG_FS_VBUS", "2": "GND"})
    add_comp(s4, lib_d, "D_VBUS", "ZENER_3V3_CLAMP", "Diode_SMD:D_SOD-323", 101.60, 132.08, {"1": "USB_OTG_FS_VBUS", "2": "GND"})
    add_comp(s4, lib_r, "R_VBUS_5V", "0R_VBUS_OR_IN", "Resistor_SMD:R_0805_2012Metric", 50.80, 147.32, {"1": "VBUS_USBC", "2": "VBUS_5V_SAFE"})

    add_comp(s4, lib_pd, "U13", "TPS25730ASRSMR", "Package_DFN_QFN:Texas_RSM-32_4x4mm_P0.4mm", 152.40, 60.96, {
        "1": "VBUS_USBC", "2": "GND", "3": "USB_CC1", "4": "USB_CC2",
        "5": "I2C2_SCL_POWER", "6": "I2C2_SDA_POWER", "7": "PD_CONTRACT_OK",
        "8": "USB_VBUS_PRESENT", "9": "HW_CHG_ACTIVE", "10": "PD_PPHV_BUS",
    })
    add_comp(s4, lib_chg, "U14", "BQ25756ERRVR", "Package_DFN_QFN:Texas_RRV-36_5x6mm", 264.16, 60.96, {
        "1": "PD_PPHV_BUS", "2": "GND", "3": "I2C2_SCL_POWER", "4": "I2C2_SDA_POWER",
        "5": "CHARGER_nINT", "6": "CHG_SW1", "7": "CHG_SW2", "8": "CHG_BAT_NODE",
    })
    add_comp(s4, lib_l, "L_CHG", "4.7uH_8A_CHG", "Inductor_SMD:L_7.3x7.3_H4.5", 264.16, 127.00, {"1": "CHG_SW1", "2": "CHG_SW2"})
    add_comp(s4, lib_jp2, "JP_CHG", "ISO-02_0R_2512", "DCU_RevA:SolderBridge_Heavy_2512", 345.44, 60.96, {
        "1": "CHG_BAT_NODE", "2": "VBAT_MAIN",
    })
    add_comp(s4, lib_bms, "U15", "BQ76942PFBR", "Package_QFP:TQFP-48_7x7mm_P0.5mm", 386.08, 132.08, {
        "1": "CHG_BAT_NODE", "2": "GND", "3": "I2C2_SCL_POWER", "4": "I2C2_SDA_POWER",
        "5": "BMS_nALERT", "6": "BAL_VC1", "7": "BAL_VC2", "8": "BAL_VC3",
        "9": "BAL_VC4", "10": "BAL_VC5", "11": "BAL_VC6",
    })
    add_comp(s4, lib_xh7, "J_BAL", "JST_XH_7P_6S_BAL", "Connector_JST:JST_XH_B7B-XH-A_1x07_P2.50mm_Vertical", 482.60, 132.08, {
        "1": "GND", "2": "BAL_VC1", "3": "BAL_VC2", "4": "BAL_VC3",
        "5": "BAL_VC4", "6": "BAL_VC5", "7": "BAL_VC6",
    })
    # I2C1 & I2C2 Pull-ups + INT Pull-ups
    add_comp(s4, lib_r, "R_I2C1_SCL", "4.7k_I2C1", "Resistor_SMD:R_0603_1608Metric", 152.40, 182.88, {"1": "3V3_FC", "2": "I2C1_SCL_SENSOR"})
    add_comp(s4, lib_r, "R_I2C1_SDA", "4.7k_I2C1", "Resistor_SMD:R_0603_1608Metric", 203.20, 182.88, {"1": "3V3_FC", "2": "I2C1_SDA_SENSOR"})
    add_comp(s4, lib_r, "R_I2C2_SCL", "4.7k_I2C2", "Resistor_SMD:R_0603_1608Metric", 254.00, 182.88, {"1": "3V3_FC", "2": "I2C2_SCL_POWER"})
    add_comp(s4, lib_r, "R_I2C2_SDA", "4.7k_I2C2", "Resistor_SMD:R_0603_1608Metric", 304.80, 182.88, {"1": "3V3_FC", "2": "I2C2_SDA_POWER"})
    add_comp(s4, lib_r, "R_CHG_INT", "10k_CHG_INT", "Resistor_SMD:R_0603_1608Metric", 152.40, 208.28, {"1": "3V3_FC", "2": "CHARGER_nINT"})
    add_comp(s4, lib_r, "R_BMS_ALRT", "10k_BMS_ALRT", "Resistor_SMD:R_0603_1608Metric", 203.20, 208.28, {"1": "3V3_FC", "2": "BMS_nALERT"})

    # -----------------------------------------------------------------------
    # ROOT SHEET
    # -----------------------------------------------------------------------
    root = SchematicSheet("DroneCore_Universal_RevA.kicad_sch", "DroneCore Universal Rev A (Candidate D) — Root Hierarchical Schematic", root_uuid, root_uuid, 1, paper="A3")
    root.add_text(
        "REVIEW ONLY — AI Reference Candidate for Human Zero-Base Redesign (O-06)\\n"
        "MANUFACTURING / ENERGIZATION / FLIGHT: HOLD\\n"
        "Baseline: STM32H743VIT6 (LQFP100) + 4x STM32G071 + 4x TI DRV8329 + 24x BSC028N06NS + 4-bit microSD + USB-C PD 60W + TPS3813K33 Safety",
        30.48, 30.48, size=2.5,
    )
    sheet_blocks = []
    sub_specs = [
        ("01_FC_STM32H743_Sensors_SD", "01_FC_STM32H743_Sensors_SD.kicad_sch", s1_uuid, 30.48, 60.96, 2),
        ("02_ESC_4x_G071_DRV8329", "02_ESC_4x_G071_DRV8329.kicad_sch", s2_uuid, 152.40, 60.96, 3),
        ("03_Power_Safety_DualDCU", "03_Power_Safety_DualDCU.kicad_sch", s3_uuid, 30.48, 132.08, 4),
        ("04_USBC_PD_Charger_BMS", "04_USBC_PD_Charger_BMS.kicad_sch", s4_uuid, 152.40, 132.08, 5),
    ]
    for sname, sfile, suid, sx, sy, spage in sub_specs:
        sheet_blocks.append(
            f"  (sheet (at {fmt(sx)} {fmt(sy)}) (size 101.6 50.8)\n"
            "    (fields_autoplaced yes)\n"
            "    (stroke (width 0.1524) (type solid))\n"
            "    (fill (color 0 0 0 0.0000))\n"
            f'    (uuid "{suid}")\n'
            f'    (property "Sheetname" "{sname}" (at {fmt(sx)} {fmt(sy - 1.27)} 0) (effects (font (size 1.524 1.524)) (justify left bottom)))\n'
            f'    (property "Sheetfile" "{sfile}" (at {fmt(sx)} {fmt(sy + 52.07)} 0) (effects (font (size 1.27 1.27)) (justify left top)))\n'
            f'    (instances (project "DroneCore_Universal_RevA" (path "/{root_uuid}" (page "{spage}"))))\n'
            "  )"
        )

    # Write all 5 schematic files
    (OUT_DIR / root.filename).write_text(root.render(sheet_blocks), encoding="utf-8")
    all_libs: dict[str, LibSymbol] = {}
    for sh in (s1, s2, s3, s4):
        (OUT_DIR / sh.filename).write_text(sh.render(), encoding="utf-8")
        all_libs.update(sh.lib_symbols)

    # Write local project symbol library & sym-lib-table so ERC has 0 lib_symbol_issues warnings
    dcu_syms = []
    for lid, lsym in all_libs.items():
        if lid.startswith("DCU:"):
            short = lid.split(":", 1)[1]
            sexp = lsym.to_sexp().replace(f'(symbol "{esc(lid)}"', f'(symbol "{esc(short)}"', 1)
            dcu_syms.append(sexp)
    (OUT_DIR / "DCU_RevA.kicad_sym").write_text(
        '(kicad_symbol_lib (version 20231120) (generator "dcu_rev_a_generator") (generator_version "8.0")\n'
        + "\n".join(dcu_syms)
        + "\n)\n",
        encoding="utf-8",
    )
    (OUT_DIR / "sym-lib-table").write_text(
        "(sym_lib_table\n"
        "  (version 7)\n"
        '  (lib (name "DCU")(type "KiCad")(uri "${KIPRJMOD}/DCU_RevA.kicad_sym")(options "")(descr "DroneCore Universal Rev A Reference Symbols"))\n'
        ")\n",
        encoding="utf-8",
    )

    # Write .kicad_pro with 6-layer 2oz DRC settings
    pro = {
        "board": {
            "design_settings": {
                "rules": {
                    "min_clearance": 0.127,
                    "min_copper_edge_clearance": 0.3,
                    "min_hole_clearance": 0.25,
                    "min_hole_to_hole": 0.25,
                    "min_silk_clearance": 0.0,
                    "min_through_hole_diameter": 0.3,
                    "min_track_width": 0.127,
                    "min_via_annular_width": 0.125,
                    "min_via_diameter": 0.5,
                },
                "defaults": {
                    "board_outline_line_width": 0.1,
                    "copper_line_width": 0.2,
                    "silk_line_width": 0.12,
                },
            }
        },
        "meta": {"filename": "DroneCore_Universal_RevA.kicad_pro", "version": 1},
        "text_variables": {
            "STATUS": "REVIEW ONLY — AI REFERENCE DESIGN CANDIDATE FOR HUMAN ZERO-BASE REDESIGN (O-06); MANUFACTURING/ENERGIZATION/FLIGHT HOLD"
        },
    }
    (OUT_DIR / "DroneCore_Universal_RevA.kicad_pro").write_text(json.dumps(pro, indent=2) + "\n", encoding="utf-8")
    return {"components": components}


if __name__ == "__main__":
    info = build_schematics()
    print(f"Generated 5 KiCad 8 schematics with {len(info['components'])} components in {OUT_DIR}")
