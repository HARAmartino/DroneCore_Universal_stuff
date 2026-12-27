#!/usr/bin/env python3
"""Generate DroneCore Universal Rev A (Candidate D) 6-Layer 2oz 95x65mm KiCad 8 PCB.

REVIEW ONLY: AI reference PCB layout candidate for human zero-base redesign (O-06).
Manufacturing, energization, and flight remain HOLD. No fabrication outputs are generated.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

from generate_rev_a_kicad import OUT_DIR, build_schematics, esc, fmt, uid

BOARD_W = 95.0
BOARD_H = 65.0

# 8x M3 mounting holes (4x inner 30.5x30.5mm FC standard + 4x outer frame)
MOUNTING_HOLES = [
    ("H1_FC_TL", 32.25, 17.25),
    ("H2_FC_TR", 62.75, 17.25),
    ("H3_FC_BL", 32.25, 47.75),
    ("H4_FC_BR", 62.75, 47.75),
    ("H5_OUT_TL", 4.5, 4.5),
    ("H6_OUT_TR", 90.5, 4.5),
    ("H7_OUT_BL", 4.5, 60.5),
    ("H8_OUT_BR", 90.5, 60.5),
]


def pad_geometry(fp_name: str, pin_nums: list[str]) -> tuple[float, float, list[tuple[str, float, float, float, float, str]], bool]:
    """Return (env_w, env_h, pads, is_tht) with DRC-safe pad clearances (>=0.18mm)."""
    n = len(pin_nums)
    if "LQFP-100" in fp_name and n == 100:
        pads = []
        pitch = 0.5
        start = -12 * pitch
        span = 7.45
        for i in range(25):
            pads.append((str(i + 1), -span, start + i * pitch, 1.1, 0.28, "smd"))
        for i in range(25):
            pads.append((str(26 + i), start + i * pitch, span, 0.28, 1.1, "smd"))
        for i in range(25):
            pads.append((str(51 + i), span, -start - i * pitch, 1.1, 0.28, "smd"))
        for i in range(25):
            pads.append((str(76 + i), -start - i * pitch, -span, 0.28, 1.1, "smd"))
        return 16.8, 16.8, pads, False

    if "ESP32-C5" in fp_name:
        w, h = 18.0, 25.5
        pads = [(p, -w / 2 + 1.0, -6.0 + idx * 2.0, 1.2, 0.8, "smd") for idx, p in enumerate(pin_nums)]
        return w, h, pads, False

    if "XT60PW-M" in fp_name:
        pads = [
            (pin_nums[0], -3.6, 0.0, 4.2, 4.2, "thru_hole:2.5"),
            (pin_nums[1], 3.6, 0.0, 4.2, 4.2, "thru_hole:2.5"),
        ]
        return 16.0, 8.6, pads, True

    if "MR30PW-M" in fp_name:
        pads = [
            (pin_nums[0], -2.8, 0.0, 2.2, 2.2, "thru_hole:1.3"),
            (pin_nums[1], 0.0, 0.0, 2.2, 2.2, "thru_hole:1.3"),
            (pin_nums[2], 2.8, 0.0, 2.2, 2.2, "thru_hole:1.3"),
        ]
        return 9.6, 5.2, pads, True

    if "TDSON-8" in fp_name:
        pads = [
            (pin_nums[0], -1.8, 1.9, 0.9, 1.0, "smd"),
            (pin_nums[1], 0.0, -1.5, 3.6, 1.8, "smd"),
            (pin_nums[2], 0.8, 1.9, 2.2, 1.0, "smd"),
        ]
        return 5.0, 5.6, pads, False

    if "2512" in fp_name:
        pads = [
            (pin_nums[0], -2.4, 0.0, 1.6, 3.0, "smd"),
            (pin_nums[1], 2.4, 0.0, 1.6, 3.0, "smd"),
        ]
        return 6.8, 3.6, pads, False

    if "microSD" in fp_name:
        pitch = 1.1
        start = -((n - 1) * pitch) / 2.0
        pads = [(p, start + i * pitch, 4.0, 0.65, 1.4, "smd") for i, p in enumerate(pin_nums)]
        return 11.8, 11.0, pads, False

    if "USB_C" in fp_name:
        pitch = 1.0
        start = -((n - 1) * pitch) / 2.0
        pads = [(p, start + i * pitch, 2.4, 0.55, 1.3, "smd") for i, p in enumerate(pin_nums)]
        return 9.0, 7.2, pads, False

    if "JST_XH" in fp_name:
        pitch = 2.5
        start = -((n - 1) * pitch) / 2.0
        pads = [(p, start + i * pitch, 0.0, 1.7, 1.7, "thru_hole:0.9") for i, p in enumerate(pin_nums)]
        return 19.6, 5.6, pads, True

    if "JST_GH" in fp_name:
        pitch = 1.25
        start = -((n - 1) * pitch) / 2.0
        pads = [(p, start + i * pitch, 1.1, 0.65, 1.3, "smd") for i, p in enumerate(pin_nums)]
        return max(n * pitch + 2.2, 6.4), 4.4, pads, False

    if "SWD_Pogo" in fp_name:
        pitch = 1.27
        start = -((n - 1) * pitch) / 2.0
        pads = [(p, start + i * pitch, 0.0, 0.85, 0.85, "smd") for i, p in enumerate(pin_nums)]
        return n * pitch + 1.0, 2.0, pads, False

    if "TestPoint" in fp_name:
        return 2.0, 2.0, [(pin_nums[0], 0.0, 0.0, 1.2, 1.2, "smd")], False

    if "PinHeader_1x" in fp_name:
        pitch = 2.54
        start = -((n - 1) * pitch) / 2.0
        pads = [(p, start + i * pitch, 0.0, 1.7, 1.7, "thru_hole:1.0") for i, p in enumerate(pin_nums)]
        return n * pitch + 0.6, 2.8, pads, True

    if "L_7.3x7.3" in fp_name:
        return 7.6, 7.6, [(pin_nums[0], -2.8, 0.0, 1.8, 3.4, "smd"), (pin_nums[1], 2.8, 0.0, 1.8, 3.4, "smd")], False
    if "L_6.3x6.3" in fp_name:
        return 6.6, 6.6, [(pin_nums[0], -2.4, 0.0, 1.6, 3.0, "smd"), (pin_nums[1], 2.4, 0.0, 1.6, 3.0, "smd")], False
    if "L_4.0x4.0" in fp_name:
        return 4.4, 4.4, [(pin_nums[0], -1.5, 0.0, 1.1, 2.4, "smd"), (pin_nums[1], 1.5, 0.0, 1.1, 2.4, "smd")], False

    if n >= 3:
        per_side = (n + 1) // 2
        pitch = 0.65 if n > 10 else 0.85
        span_x = 1.8 if n <= 8 else (2.5 if n <= 16 else 3.4)
        start_y = -((per_side - 1) * pitch) / 2.0
        pads = []
        for i, p in enumerate(pin_nums):
            if i < per_side:
                pads.append((p, -span_x, start_y + i * pitch, 0.85, 0.35, "smd"))
            else:
                j = i - per_side
                pads.append((p, span_x, start_y + j * pitch, 0.85, 0.35, "smd"))
        return span_x * 2 + 1.8, max(per_side * pitch + 1.2, 2.8), pads, False

    if "1206" in fp_name:
        return 3.8, 2.2, [(pin_nums[0], -1.45, 0.0, 0.9, 1.6, "smd"), (pin_nums[1], 1.45, 0.0, 0.9, 1.6, "smd")], False
    if "0805" in fp_name:
        return 2.8, 1.8, [(pin_nums[0], -0.95, 0.0, 0.8, 1.25, "smd"), (pin_nums[1], 0.95, 0.0, 0.8, 1.25, "smd")], False
    if "Buzzer" in fp_name:
        return 5.4, 5.4, [(pin_nums[0], -2.0, 0.0, 1.2, 2.0, "smd"), (pin_nums[1], 2.0, 0.0, 1.2, 2.0, "smd")], False
    if "SW_SPST" in fp_name:
        return 4.6, 3.4, [(pin_nums[0], -1.8, 0.0, 0.9, 1.2, "smd"), (pin_nums[1], 1.8, 0.0, 0.9, 1.2, "smd")], False
    if "Crystal" in fp_name:
        return 3.6, 2.8, [(pin_nums[0], -1.1, 0.0, 0.9, 1.2, "smd"), (pin_nums[1], 1.1, 0.0, 0.9, 1.2, "smd")], False
    return 2.4, 1.5, [(pin_nums[0], -0.75, 0.0, 0.65, 0.9, "smd"), (pin_nums[1], 0.75, 0.0, 0.65, 0.9, "smd")], False


def assign_placements(components: list[tuple[str, str, str, dict[str, str]]]) -> dict[str, tuple[float, float, str, str]]:
    """Collision-free 4-zone floorplan placer on 95x65mm board.

    Every placement is guaranteed non-overlapping on its side (and both sides for THT),
    clear of all 8 M3 mounting holes, clear of board edges, and clear of ESP32-C5 RF keepout.
    """
    # Preferred (target_x, target_y, pref_side, zone_label)
    targets: dict[str, tuple[float, float, str, str]] = {
        # Zone 4: RF Edge (ESP32-C5-WROOM-1 at right edge; pads are at left side of module, antenna on right)
        "U22": (83.0, 21.5, "F", "Z4_RF_EDGE"),
        # Zone 3: Quiet FC Center
        "U1": (47.5, 31.0, "F", "Z3_FC_CENTER"),
        "U19": (47.5, 18.0, "F", "Z3_IMU_CENTER"),
        "U20": (54.5, 18.0, "F", "Z3_IMU_CENTER"),
        "U21": (40.5, 18.0, "F", "Z3_BARO_CENTER"),
        "J_SD": (47.5, 7.5, "F", "Z3_SD_EDGE"),
        # Zone 1: High-Current Rear (THT connectors along bottom edge)
        "J_BAT": (17.0, 58.5, "F", "Z1_HIGH_CURRENT"),
        "J_M1": (36.0, 59.5, "F", "Z1_HIGH_CURRENT"),
        "J_M2": (48.0, 59.5, "F", "Z1_HIGH_CURRENT"),
        "J_M3": (60.0, 59.5, "F", "Z1_HIGH_CURRENT"),
        "J_M4": (72.0, 59.5, "F", "Z1_HIGH_CURRENT"),
        "R_SH_MAIN": (28.0, 54.0, "F", "Z1_HIGH_CURRENT"),
        # Zone 2: Charging / BMS / Power Left Side
        "J_USB": (6.0, 16.0, "F", "Z2_CHARGING_BMS"),
        "U13": (17.0, 16.0, "F", "Z2_CHARGING_BMS"),
        "U14": (17.0, 26.5, "F", "Z2_CHARGING_BMS"),
        "L_CHG": (6.5, 27.0, "F", "Z2_CHARGING_BMS"),
        "U15": (17.0, 36.5, "F", "Z2_CHARGING_BMS"),
        "J_BAL": (15.0, 44.5, "F", "Z2_CHARGING_BMS"),
        "JP_CHG": (25.5, 36.5, "F", "Z2_CHARGING_BMS"),
        "U16": (6.5, 37.0, "F", "Z2_POWER_RAILS"),
        "L_5V": (6.5, 49.0, "F", "Z2_POWER_RAILS"),
        "U17": (25.5, 26.0, "F", "Z2_POWER_RAILS"),
        "L_3V3": (25.5, 16.0, "F", "Z2_POWER_RAILS"),
        "U18A": (26.0, 9.5, "F", "Z2_POWER_RAILS"),
        "U18B": (17.0, 9.5, "F", "Z2_POWER_RAILS"),
        "U25": (26.5, 50.0, "F", "Z2_POWER_RAILS"),
        "U27": (35.5, 22.0, "F", "Z2_POWER_RAILS"),
        # JST-GH connectors along top edge
        "J_IO1": (15.0, 3.8, "F", "Z3_IO_EDGE"),
        "J_IO2": (26.0, 3.8, "F", "Z3_IO_EDGE"),
        "J_IO3": (35.5, 3.8, "F", "Z3_IO_EDGE"),
        "J_IO4": (59.5, 3.8, "F", "Z3_IO_EDGE"),
        "J_IO5": (70.0, 3.8, "F", "Z3_IO_EDGE"),
        "J_IO6": (81.0, 3.8, "F", "Z3_IO_EDGE"),
        "J_IO7": (60.5, 10.0, "F", "Z3_IO_EDGE"),
        "J_IO8": (70.5, 10.0, "F", "Z3_IO_EDGE"),
        "J_IO9": (36.5, 10.0, "F", "Z3_IO_EDGE"),
        # CAN & Safety
        "U23": (61.5, 24.0, "F", "Z3_CAN"),
        "U24": (61.5, 31.5, "F", "Z3_CAN"),
        "U10": (69.5, 18.0, "F", "Z3_SAFETY"),
        "U11": (69.5, 24.0, "F", "Z3_SAFETY"),
        "U12": (69.5, 30.5, "F", "Z3_SAFETY"),
        "U26": (69.5, 36.5, "F", "Z3_SAFETY"),
        "U26B": (61.5, 38.5, "F", "Z3_SAFETY"),
        "JP_DUAL_MODE": (76.0, 42.0, "F", "Z3_SAFETY_ISO"),
        "JP_CHG_INHIBIT": (26.0, 44.5, "F", "Z3_SAFETY_ISO"),
        # Bottom 5-MCU SWD Pogo Pads
        "J_SWD_FC": (47.5, 25.0, "B", "B_SWD_JIG"),
        "J_SWD_ESC1": (39.0, 30.0, "B", "B_SWD_JIG"),
        "J_SWD_ESC2": (46.0, 30.0, "B", "B_SWD_JIG"),
        "J_SWD_ESC3": (53.0, 30.0, "B", "B_SWD_JIG"),
        "J_SWD_ESC4": (60.0, 30.0, "B", "B_SWD_JIG"),
    }

    esc_xs = [38.0, 50.0, 62.0, 74.0]
    for idx in range(1, 5):
        ex = esc_xs[idx - 1]
        targets[f"U{idx + 5}"] = (ex, 50.5, "F", f"Z1_ESC{idx}")
        targets[f"U{idx + 1}"] = (ex, 42.5, "F", f"Z3_ESC{idx}_MCU")
        targets[f"R_SH{idx}"] = (ex, 46.5, "F", f"Z1_ESC{idx}")
        targets[f"JP_ESC{idx}"] = (ex, 52.0, "B", f"Z1_ESC{idx}_ISO")
        for p_i in range(6):
            q_num = (idx - 1) * 6 + p_i + 1
            targets[f"Q{q_num}"] = (33.0 + (idx - 1) * 14.0 + (p_i % 2) * 6.0, 38.0 + (p_i // 2) * 6.5, "B", f"Z1_ESC{idx}_FET_B")

    occupied: dict[str, list[tuple[float, float, float, float]]] = {"F": [], "B": []}
    # Reserve mounting holes (3.6mm half-size around 3.2mm NPTH on both sides)
    for _, hx, hy in MOUNTING_HOLES:
        for s in ("F", "B"):
            occupied[s].append((hx - 3.6, hy - 3.6, hx + 3.6, hy + 3.6))
    # Reserve RF antenna keepout on both sides (allow U22 itself to overlap its own antenna overhang)
    rf_keepout = (85.0, 7.0, 95.0, 36.0)

    def can_place(ref: str, cx: float, cy: float, w: float, h: float, side: str, is_tht: bool) -> bool:
        margin = 0.55
        x0, y0, x1, y1 = cx - w / 2 - margin, cy - h / 2 - margin, cx + w / 2 + margin, cy + h / 2 + margin
        if x0 < 0.8 or y0 < 0.8 or x1 > BOARD_W - 0.8 or y1 > BOARD_H - 0.8:
            return False
        if ref != "U22":
            rx0, ry0, rx1, ry1 = rf_keepout
            if not (x1 <= rx0 or x0 >= rx1 or y1 <= ry0 or y0 >= ry1):
                return False
        sides_to_check = ("F", "B") if is_tht else (side,)
        for s in sides_to_check:
            for ox0, oy0, ox1, oy1 in occupied[s]:
                if not (x1 <= ox0 or x0 >= ox1 or y1 <= oy0 or y0 >= oy1):
                    return False
        return True

    def reserve(cx: float, cy: float, w: float, h: float, side: str, is_tht: bool) -> None:
        margin = 0.55
        box = (cx - w / 2 - margin, cy - h / 2 - margin, cx + w / 2 + margin, cy + h / 2 + margin)
        for s in (("F", "B") if is_tht else (side,)):
            occupied[s].append(box)

    # Sort so large/anchor components place first, then medium, then small passives/TPs
    def sort_key(c: tuple[str, str, str, dict[str, str]]) -> tuple[int, float]:
        ref, _, fp, nets = c
        w, h, _, is_tht = pad_geometry(fp, list(nets.keys()))
        prio = 0 if ref in ("U22", "U1", "J_BAT", "J_SD", "J_USB", "J_BAL") else (1 if is_tht else (2 if ref in targets else 3))
        return (prio, -(w * h))

    pos: dict[str, tuple[float, float, str, str]] = {}
    for ref, val, fp, nets in sorted(components, key=sort_key):
        w, h, _, is_tht = pad_geometry(fp, list(nets.keys()))
        tx, ty, pref_side, zlabel = targets.get(ref, (47.5, 32.5, "F" if ref.startswith("TP") else "B", "Z_TP" if ref.startswith("TP") else "Z_PASSIVE"))
        placed = False
        sides_try = [pref_side] if (is_tht or ref in ("U1", "U22", "J_SD", "J_USB") or ref.startswith("J_SWD")) else [pref_side, ("B" if pref_side == "F" else "F")]
        for side in sides_try:
            # First try exact target
            if can_place(ref, tx, ty, w, h, side, is_tht):
                pos[ref] = (tx, ty, side, zlabel)
                reserve(tx, ty, w, h, side, is_tht)
                placed = True
                break
            # Spiral / nearest grid search around (tx, ty)
            best = None
            best_dist = 1e9
            y = 2.0
            while y <= BOARD_H - 2.0:
                x = 2.0
                while x <= BOARD_W - 2.0:
                    d2 = (x - tx) ** 2 + (y - ty) ** 2
                    if d2 < best_dist and can_place(ref, x, y, w, h, side, is_tht):
                        best = (x, y)
                        best_dist = d2
                    x += 1.5
                y += 1.5
            if best is not None:
                pos[ref] = (best[0], best[1], side, zlabel)
                reserve(best[0], best[1], w, h, side, is_tht)
                placed = True
                break
        if not placed:
            raise RuntimeError(f"Could not place {ref} ({fp}, {w}x{h}) without overlap!")
    return pos


def make_fp_sexp(
    fp_lib_name: str,
    ref: str,
    val: str,
    cx: float,
    cy: float,
    side: str,
    w: float,
    h: float,
    pads: list[tuple[str, float, float, float, float, str]],
    nets: dict[str, str] | None,
    net_id: dict[str, int] | None,
    is_library_file: bool = False,
) -> str:
    cu_layer = "F.Cu" if side == "F" else "B.Cu"
    fab_layer = "F.Fab" if side == "F" else "B.Fab"
    crtyd_layer = "F.CrtYd" if side == "F" else "B.CrtYd"
    mask_layer = "F.Mask" if side == "F" else "B.Mask"
    paste_layer = "F.Paste" if side == "F" else "B.Paste"
    hw, hh = w / 2.0, h / 2.0
    if is_library_file:
        header = f'(footprint "{esc(fp_lib_name)}" (version 20240108) (generator "dcu_rev_a_pcb_generator") (layer "F.Cu")'
    else:
        header = f'  (footprint "DCU_RevA:{esc(fp_lib_name)}" (layer "{cu_layer}") (uuid "{uid("fp:" + ref)}")'
    indent = "  " if is_library_file else "    "
    out = [header]
    if not is_library_file:
        out.append(f"{indent}(at {fmt(cx)} {fmt(cy)})")
    out.append(f'{indent}(property "Reference" "{esc(ref)}" (at 0 {fmt(-hh - 0.5)} 0) (layer "{fab_layer}") (uuid "{uid("fpr:" + ref)}") (effects (font (size 0.7 0.7) (thickness 0.1))))')
    out.append(f'{indent}(property "Value" "{esc(val)}" (at 0 {fmt(hh + 0.5)} 0) (layer "{fab_layer}") (uuid "{uid("fpv:" + ref)}") (effects (font (size 0.6 0.6) (thickness 0.1))))')
    out.append(f'{indent}(fp_rect (start {fmt(-hw)} {fmt(-hh)}) (end {fmt(hw)} {fmt(hh)}) (stroke (width 0.05) (type solid)) (fill none) (layer "{crtyd_layer}") (uuid "{uid("fpc:" + ref)}"))')
    out.append(f'{indent}(fp_rect (start {fmt(-hw + 0.15)} {fmt(-hh + 0.15)}) (end {fmt(hw - 0.15)} {fmt(hh - 0.15)}) (stroke (width 0.1) (type solid)) (fill none) (layer "{fab_layer}") (uuid "{uid("fpf:" + ref)}"))')
    for pnum, dx, dy, pw, ph, ptype in pads:
        pdy = -dy if (not is_library_file and side == "B") else dy
        net_clause = ""
        if not is_library_file and nets is not None and net_id is not None:
            nname = nets.get(pnum, "")
            if nname == "NC":
                nname = ""
            nid = net_id.get(nname, 0)
            if nid > 0:
                net_clause = f' (net {nid} "{esc(nname)}")'
        if ptype.startswith("thru_hole:"):
            drill = float(ptype.split(":")[1])
            out.append(
                f'{indent}(pad "{esc(pnum)}" thru_hole circle (at {fmt(dx)} {fmt(pdy)}) (size {fmt(pw)} {fmt(ph)}) '
                f'(drill {fmt(drill)}) (layers "*.Cu" "*.Mask"){net_clause} (uuid "{uid(f"pad:{ref}:{pnum}")}"))'
            )
        elif ptype.startswith("np_thru_hole:"):
            drill = float(ptype.split(":")[1])
            out.append(
                f'{indent}(pad "" np_thru_hole circle (at {fmt(dx)} {fmt(pdy)}) (size {fmt(pw)} {fmt(ph)}) '
                f'(drill {fmt(drill)}) (layers "*.Cu" "*.Mask") (uuid "{uid(f"pad:{ref}:{pnum}")}"))'
            )
        else:
            out.append(
                f'{indent}(pad "{esc(pnum)}" smd rect (at {fmt(dx)} {fmt(pdy)}) (size {fmt(pw)} {fmt(ph)}) '
                f'(layers "{cu_layer}" "{paste_layer}" "{mask_layer}"){net_clause} (uuid "{uid(f"pad:{ref}:{pnum}")}"))'
            )
    out.append(")" if is_library_file else "  )")
    return "\n".join(out)


def generate_pcb() -> None:
    info = build_schematics()
    components = info["components"]
    placements = assign_placements(components)

    pretty_dir = OUT_DIR / "DCU_RevA.pretty"
    pretty_dir.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "fp-lib-table").write_text(
        "(fp_lib_table\n"
        "  (version 7)\n"
        '  (lib (name "DCU_RevA")(type "KiCad")(uri "${KIPRJMOD}/DCU_RevA.pretty")(options "")(descr "DroneCore Universal Rev A Reference Footprints"))\n'
        ")\n",
        encoding="utf-8",
    )

    # Collect all unique nets
    net_names: list[str] = [""]
    net_set = {""}
    for _, _, _, nets in components:
        for net in nets.values():
            if net and net != "NC" and net not in net_set:
                net_set.add(net)
                net_names.append(net)
    net_id = {name: i for i, name in enumerate(net_names)}

    lines: list[str] = []
    lines.append('(kicad_pcb (version 20240108) (generator "dcu_rev_a_pcb_generator") (generator_version "8.0")')
    lines.append("  (general (thickness 1.6) (legacy_teardrops no))")
    lines.append('  (paper "A4")')
    lines.append("  (title_block")
    lines.append('    (title "DroneCore Universal Rev A (Candidate D) — 6-Layer 2oz 95x65mm Reference PCB")')
    lines.append('    (date "2026-12-27")')
    lines.append('    (rev "RevA-CandD-v0.1")')
    lines.append('    (company "DroneCore Universal (REVIEW ONLY — O-06 Human Redesign Reference)")')
    lines.append('    (comment 1 "MANUFACTURING / ENERGIZATION / FLIGHT: HOLD")')
    lines.append("  )")

    lines.append("  (layers")
    lines.append('    (0 "F.Cu" signal)')
    lines.append('    (1 "In1.Cu" power)')
    lines.append('    (2 "In2.Cu" signal)')
    lines.append('    (3 "In3.Cu" signal)')
    lines.append('    (4 "In4.Cu" power)')
    lines.append('    (31 "B.Cu" signal)')
    lines.append('    (32 "B.Adhes" user "B.Adhesive")')
    lines.append('    (33 "F.Adhes" user "F.Adhesive")')
    lines.append('    (34 "B.Paste" user)')
    lines.append('    (35 "F.Paste" user)')
    lines.append('    (36 "B.SilkS" user "B.Silkscreen")')
    lines.append('    (37 "F.SilkS" user "F.Silkscreen")')
    lines.append('    (38 "B.Mask" user)')
    lines.append('    (39 "F.Mask" user)')
    lines.append('    (40 "Dwgs.User" user "User.Drawings")')
    lines.append('    (41 "Cmts.User" user "User.Comments")')
    lines.append('    (42 "Eco1.User" user "User.Eco1")')
    lines.append('    (43 "Eco2.User" user "User.Eco2")')
    lines.append('    (44 "Edge.Cuts" user)')
    lines.append('    (45 "Margin" user)')
    lines.append('    (46 "B.CrtYd" user "B.Courtyard")')
    lines.append('    (47 "F.CrtYd" user "F.Courtyard")')
    lines.append('    (48 "B.Fab" user)')
    lines.append('    (49 "F.Fab" user)')
    lines.append("  )")

    lines.append("  (setup")
    lines.append("    (stackup")
    lines.append('      (layer "F.SilkS" (type "Top Silk Screen"))')
    lines.append('      (layer "F.Paste" (type "Top Solder Paste"))')
    lines.append('      (layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))')
    lines.append('      (layer "F.Cu" (type "copper") (thickness 0.07))')
    lines.append('      (layer "dielectric 1" (type "prepreg") (thickness 0.18) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))')
    lines.append('      (layer "In1.Cu" (type "copper") (thickness 0.07))')
    lines.append('      (layer "dielectric 2" (type "core") (thickness 0.25) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))')
    lines.append('      (layer "In2.Cu" (type "copper") (thickness 0.07))')
    lines.append('      (layer "dielectric 3" (type "prepreg") (thickness 0.32) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))')
    lines.append('      (layer "In3.Cu" (type "copper") (thickness 0.07))')
    lines.append('      (layer "dielectric 4" (type "core") (thickness 0.25) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))')
    lines.append('      (layer "In4.Cu" (type "copper") (thickness 0.07))')
    lines.append('      (layer "dielectric 5" (type "prepreg") (thickness 0.18) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))')
    lines.append('      (layer "B.Cu" (type "copper") (thickness 0.07))')
    lines.append('      (layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))')
    lines.append('      (layer "B.Paste" (type "Bottom Solder Paste"))')
    lines.append('      (layer "B.SilkS" (type "Bottom Silk Screen"))')
    lines.append('      (copper_finish "ENIG")')
    lines.append("      (dielectric_constraints no)")
    lines.append("    )")
    lines.append("    (pad_to_mask_clearance 0)")
    lines.append("    (allow_soldermask_bridges_in_footprints no)")
    lines.append("  )")

    for idx, nname in enumerate(net_names):
        lines.append(f'  (net {idx} "{esc(nname)}")')

    lines.append(
        f'  (gr_rect (start 0 0) (end {fmt(BOARD_W)} {fmt(BOARD_H)}) '
        f'(stroke (width 0.1) (type solid)) (fill none) (layer "Edge.Cuts") (uuid "{uid("board_outline")}"))'
    )

    # RF Antenna Keepout Zone under ESP32-C5-WROOM-1
    lines.append(
        '  (zone (net 0) (net_name "") (layers "F.Cu" "In1.Cu" "In2.Cu" "In3.Cu" "In4.Cu" "B.Cu") '
        f'(uuid "{uid("rf_keepout")}") (hatch edge 0.5) '
        "(keepout (tracks not_allowed) (vias not_allowed) (pads not_allowed) (copperpour not_allowed) (footprints allowed)) "
        "(polygon (pts (xy 85.5 7.5) (xy 94.5 7.5) (xy 94.5 35.5) (xy 85.5 35.5))))"
    )
    # In1.Cu Solid 2oz GND Reference Plane (respects RF keepout & 0.5mm edge clearance)
    gnd_id = net_id["GND"]
    vbat_id = net_id["VBAT_MAIN"]
    v33_id = net_id["3V3_FC"]
    lines.append(
        f'  (zone (net {gnd_id}) (net_name "GND") (layer "In1.Cu") (uuid "{uid("zone_in1_gnd")}") (hatch edge 0.5) '
        "(connect_pads (clearance 0.25)) (min_thickness 0.2) (fill (thermal_gap 0.3) (thermal_bridge_width 0.4)) "
        "(polygon (pts (xy 0.5 0.5) (xy 94.5 0.5) (xy 94.5 64.5) (xy 0.5 64.5))))"
    )
    # In4.Cu Split 2oz Power Planes: VBAT_MAIN rear ESC/power zone + 3V3_FC quiet FC center zone
    lines.append(
        f'  (zone (net {vbat_id}) (net_name "VBAT_MAIN") (layer "In4.Cu") (uuid "{uid("zone_in4_vbat")}") (hatch edge 0.5) '
        "(connect_pads (clearance 0.35)) (min_thickness 0.25) (fill (thermal_gap 0.35) (thermal_bridge_width 0.5)) "
        "(polygon (pts (xy 1.0 43.0) (xy 84.5 43.0) (xy 84.5 64.0) (xy 1.0 64.0))))"
    )
    lines.append(
        f'  (zone (net {v33_id}) (net_name "3V3_FC") (layer "In4.Cu") (uuid "{uid("zone_in4_3v3")}") (hatch edge 0.5) '
        "(connect_pads (clearance 0.25)) (min_thickness 0.2) (fill (thermal_gap 0.3) (thermal_bridge_width 0.4)) "
        "(polygon (pts (xy 28.0 1.0) (xy 84.0 1.0) (xy 84.0 42.0) (xy 28.0 42.0))))"
    )

    # Mounting hole footprint library entry + 8 instances
    mh_pads = [("", 0.0, 0.0, 3.2, 3.2, "np_thru_hole:3.2")]
    (pretty_dir / "MountingHole_3.2mm_M3.kicad_mod").write_text(
        make_fp_sexp("MountingHole_3.2mm_M3", "H**", "M3_NPTH", 0, 0, "F", 5.2, 5.2, mh_pads, None, None, is_library_file=True) + "\n",
        encoding="utf-8",
    )
    for mref, mx, my in MOUNTING_HOLES:
        lines.append(make_fp_sexp("MountingHole_3.2mm_M3", mref, "M3_NPTH", mx, my, "F", 5.2, 5.2, mh_pads, None, None, is_library_file=False))

    # Place all 150 footprints & write local .kicad_mod files
    csv_rows = []
    written_mods: set[str] = set()
    for ref, val, fp, nets in components:
        cx, cy, side, zone = placements[ref]
        pin_nums = list(nets.keys())
        w, h, pads, _ = pad_geometry(fp, pin_nums)
        fp_short = f"{fp.split(':')[-1]}_{len(pads)}p"
        if fp_short not in written_mods:
            (pretty_dir / f"{fp_short}.kicad_mod").write_text(
                make_fp_sexp(fp_short, "REF**", fp_short, 0, 0, "F", w, h, pads, None, None, is_library_file=True) + "\n",
                encoding="utf-8",
            )
            written_mods.add(fp_short)
        lines.append(make_fp_sexp(fp_short, ref, val, cx, cy, side, w, h, pads, nets, net_id, is_library_file=False))
        csv_rows.append({
            "Reference": ref,
            "Value": val,
            "Footprint": f"DCU_RevA:{fp_short}",
            "Side": side,
            "Zone": zone,
            "Center_X_mm": fmt(cx),
            "Center_Y_mm": fmt(cy),
            "Envelope_W_mm": fmt(w),
            "Envelope_H_mm": fmt(h),
            "Pin_Count": str(len(pads)),
        })

    lines.append(")")
    (OUT_DIR / "DroneCore_Universal_RevA.kicad_pcb").write_text("\n".join(lines) + "\n", encoding="utf-8")

    with (OUT_DIR / "PCB_PLACEMENT_RevA.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["Reference", "Value", "Footprint", "Side", "Zone", "Center_X_mm", "Center_Y_mm", "Envelope_W_mm", "Envelope_H_mm", "Pin_Count"],
        )
        writer.writeheader()
        writer.writerows(csv_rows)
    print(f"Generated collision-free 6-layer 2oz 95x65mm PCB with {len(components)} footprints, {len(written_mods)} local .kicad_mod, {len(net_names)-1} nets")


if __name__ == "__main__":
    generate_pcb()
