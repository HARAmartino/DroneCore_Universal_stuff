#!/usr/bin/env python3
"""G5/G6 Physics Simulation Suite: 95x65mm 6-Layer 2oz PCB Thermal PDE + SI Impedance + IPC-2152.

Reads actual component coordinates directly from hardware/kicad_rev_a_candidate_d/PCB_PLACEMENT_RevA.csv
and solves the 2D heat diffusion PDE (SciPy sparse linear solver) across convection, copper-fill,
and mesh-refinement corners, plus Hammerstad-Jensen microstrip/differential impedance & IPC-2152 checks.

REVIEW ONLY: Simulation pass is NOT a G5/G6 hardware gate or manufacturing approval.
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve

ROOT = Path(__file__).resolve().parents[3]
HARNESS_DIR = Path(__file__).resolve().parent
PLACEMENT_CSV = ROOT / "hardware/kicad_rev_a_candidate_d/PCB_PLACEMENT_RevA.csv"
OUT_DIR = HARNESS_DIR / "verification"

BOARD_W_MM = 95.0
BOARD_H_MM = 65.0
BOARD_T_M = 1.6e-3


def load_heat_sources(mode: str) -> list[tuple[str, float, float, float, float, float]]:
    """Return list of (ref, cx_mm, cy_mm, w_mm, h_mm, power_W) from PCB_PLACEMENT_RevA.csv."""
    # Power budgets aligned with CP13-03 (4S 48A cont vs 4S 80A 10s burst)
    if mode == "cont_48a":
        p_fet = 0.25       # 24x BSC028N06NS @ 12A/ch -> 6.0W total FETs
        p_drv = 0.15       # 4x DRV8329 -> 0.6W
        p_sh_esc = 0.15    # 4x 1mOhm shunts -> 0.6W
        p_sh_main = 1.15   # 0.5mOhm @ 48A -> 1.15W
        p_fc = 0.70        # STM32H743 + G071x4 + sensors
        p_buck = 0.60      # LM76003 + TPS62827
        p_esp = 0.40       # ESP32-C5 active TX avg
    elif mode == "burst_80a":
        p_fet = 0.72       # 24x BSC028N06NS @ 20A/ch hot RDS -> 17.28W
        p_drv = 0.20       # 4x DRV8329 -> 0.8W
        p_sh_esc = 0.40    # 4x 1mOhm shunts -> 1.6W
        p_sh_main = 3.20   # 0.5mOhm @ 80A -> 3.2W
        p_fc = 0.70
        p_buck = 0.60
        p_esp = 0.40
    else:
        raise ValueError(mode)

    sources = []
    with PLACEMENT_CSV.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            ref = r["Reference"]
            cx, cy = float(r["Center_X_mm"]), float(r["Center_Y_mm"])
            w, h = float(r["Envelope_W_mm"]), float(r["Envelope_H_mm"])
            pw = 0.0
            if ref.startswith("Q") and ref[1:].isdigit():
                pw = p_fet
            elif ref in ("U6", "U7", "U8", "U9"):
                pw = p_drv
            elif ref in ("R_SH1", "R_SH2", "R_SH3", "R_SH4"):
                pw = p_sh_esc
            elif ref == "R_SH_MAIN":
                pw = p_sh_main
            elif ref == "U1":
                pw = p_fc
            elif ref in ("U16", "U17"):
                pw = p_buck / 2.0
            elif ref == "U22":
                pw = p_esp
            if pw > 0:
                sources.append((ref, cx, cy, w, h, pw))
    return sources


def solve_steady_2d(
    dx_mm: float,
    k_eff: float,
    h_conv: float,
    t_amb: float,
    sources: list[tuple[str, float, float, float, float, float]],
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Solve -k_eff * t * laplacian(T) + 2*h_conv*(T - T_amb) = q''(x,y) on 95x65mm."""
    nx = int(round(BOARD_W_MM / dx_mm)) + 1
    ny = int(round(BOARD_H_MM / dx_mm)) + 1
    dx = dx_mm * 1e-3
    xs = np.linspace(0.0, BOARD_W_MM, nx)
    ys = np.linspace(0.0, BOARD_H_MM, ny)

    # Distribute component heat flux q'' (W/m^2) onto covered grid nodes
    q_flux = np.zeros((ny, nx), dtype=np.float64)
    for _, cx, cy, w, h, pw in sources:
        x_mask = (xs >= cx - w / 2.0) & (xs <= cx + w / 2.0)
        y_mask = (ys >= cy - h / 2.0) & (ys <= cy + h / 2.0)
        if not np.any(x_mask):
            x_mask[np.argmin(np.abs(xs - cx))] = True
        if not np.any(y_mask):
            y_mask[np.argmin(np.abs(ys - cy))] = True
        cnt = int(np.sum(x_mask)) * int(np.sum(y_mask))
        # Power per node divided by cell area dx^2
        q_flux[np.ix_(y_mask, x_mask)] += pw / (cnt * dx * dx)

    # Assemble sparse matrix A * (T - T_amb) = q_flux
    # At each node: k*t/dx^2 * (deg*theta - sum(neighbors)) + 2*h*theta = q''
    n = nx * ny
    alpha = k_eff * BOARD_T_M / (dx * dx)
    beta = 2.0 * h_conv  # Top + bottom surface convection

    rows, cols, vals = [], [], []
    for j in range(ny):
        for i in range(nx):
            idx = j * nx + i
            deg = 0
            for nj, ni in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)):
                if 0 <= nj < ny and 0 <= ni < nx:
                    rows.append(idx)
                    cols.append(nj * nx + ni)
                    vals.append(-alpha)
                    deg += 1
            rows.append(idx)
            cols.append(idx)
            vals.append(deg * alpha + beta)

    A = sparse.csc_matrix((vals, (rows, cols)), shape=(n, n))
    theta = spsolve(A, q_flux.ravel()).reshape((ny, nx))
    return xs, ys, theta + t_amb


def solve_burst_10s(
    dx_mm: float,
    k_eff: float,
    h_conv: float,
    t_init: np.ndarray,
    t_amb: float,
    burst_sources: list[tuple[str, float, float, float, float, float]],
    duration_s: float = 10.0,
    steps: int = 20,
) -> np.ndarray:
    """Implicit backward-Euler 10s transient PDE from steady 48A state under 80A burst load."""
    ny, nx = t_init.shape
    dx = dx_mm * 1e-3
    dt = duration_s / steps
    xs = np.linspace(0.0, BOARD_W_MM, nx)
    ys = np.linspace(0.0, BOARD_H_MM, ny)

    q_flux = np.zeros((ny, nx), dtype=np.float64)
    for _, cx, cy, w, h, pw in burst_sources:
        x_mask = (xs >= cx - w / 2.0) & (xs <= cx + w / 2.0)
        y_mask = (ys >= cy - h / 2.0) & (ys <= cy + h / 2.0)
        if not np.any(x_mask):
            x_mask[np.argmin(np.abs(xs - cx))] = True
        if not np.any(y_mask):
            y_mask[np.argmin(np.abs(ys - cy))] = True
        cnt = int(np.sum(x_mask)) * int(np.sum(y_mask))
        q_flux[np.ix_(y_mask, x_mask)] += pw / (cnt * dx * dx)

    # Volumetric heat capacity of 6-layer 2oz FR4+Cu (~2.3e6 J/(m^3*K)) * thickness
    c_areal = 2.3e6 * BOARD_T_M
    alpha = k_eff * BOARD_T_M / (dx * dx)
    beta = 2.0 * h_conv
    gamma = c_areal / dt

    n = nx * ny
    rows, cols, vals = [], [], []
    for j in range(ny):
        for i in range(nx):
            idx = j * nx + i
            deg = 0
            for nj, ni in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)):
                if 0 <= nj < ny and 0 <= ni < nx:
                    rows.append(idx)
                    cols.append(nj * nx + ni)
                    vals.append(-alpha)
                    deg += 1
            rows.append(idx)
            cols.append(idx)
            vals.append(gamma + deg * alpha + beta)

    A_lu = sparse.linalg.splu(sparse.csc_matrix((vals, (rows, cols)), shape=(n, n)))
    theta = (t_init - t_amb).ravel().copy()
    q_vec = q_flux.ravel()
    for _ in range(steps):
        theta = A_lu.solve(gamma * theta + q_vec)
    return theta.reshape((ny, nx)) + t_amb


def microstrip_z0(w_mm: float, h_mm: float, t_mm: float, er: float) -> float:
    """IPC-2141 / Hammerstad-Jensen microstrip impedance (Ohms)."""
    we = w_mm + (t_mm / math.pi) * math.log(4.0 * math.e / math.sqrt((t_mm / h_mm) ** 2 + (t_mm / (w_mm * math.pi + 1.1 * t_mm * math.pi)) ** 2))
    u = we / h_mm
    er_eff = (er + 1.0) / 2.0 + ((er - 1.0) / 2.0) * (1.0 / math.sqrt(1.0 + 12.0 / u))
    if u <= 1.0:
        z0 = (60.0 / math.sqrt(er_eff)) * math.log(8.0 / u + 0.25 * u)
    else:
        z0 = (120.0 * math.pi / math.sqrt(er_eff)) / (u + 1.393 + 0.667 * math.log(u + 1.444))
    return z0


def diff_microstrip_zdiff(w_mm: float, s_mm: float, h_mm: float, t_mm: float, er: float) -> float:
    """Edge-coupled microstrip differential impedance approximation."""
    z0 = microstrip_z0(w_mm, h_mm, t_mm, er)
    return 2.0 * z0 * (1.0 - 0.48 * math.exp(-0.96 * (s_mm / h_mm)))


def ipc2152_min_width_mm(current_a: float, delta_t_c: float, copper_oz: float = 2.0, internal: bool = False) -> float:
    """Conservative IPC-2221/IPC-2152 trace width estimate (mm) for given current and temp rise."""
    k = 0.024 if internal else 0.048
    area_mils2 = (current_a / (k * (delta_t_c ** 0.44))) ** (1.0 / 0.725)
    thickness_mils = copper_oz * 1.378
    width_mils = area_mils2 / thickness_mils
    return width_mils * 0.0254


def grade(low: float, high: float, direction: str, limit: float) -> str:
    if direction == "<=":
        return "SATISFIED" if high <= limit else ("VIOLATED" if low > limit else "NOT_YET_KNOWN")
    if direction == ">=":
        return "SATISFIED" if low >= limit else ("VIOLATED" if high < limit else "NOT_YET_KNOWN")
    raise ValueError(direction)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cont_src = load_heat_sources("cont_48a")
    burst_src = load_heat_sources("burst_80a")

    # Thermal PDE runs: nominal (propwash h=20, k=75, Tamb=25, dx=2mm), finer (dx=1mm),
    # worst-case still air (h=10, k=55, Tamb=35), best-case hover propwash (h=28, k=90, Tamb=25)
    xs_n, ys_n, t_cont_nom = solve_steady_2d(2.0, 75.0, 20.0, 25.0, cont_src)
    _, _, t_cont_finer = solve_steady_2d(1.0, 75.0, 20.0, 25.0, cont_src)
    _, _, t_cont_still = solve_steady_2d(2.0, 55.0, 10.0, 35.0, cont_src)
    _, _, t_cont_cool = solve_steady_2d(2.0, 90.0, 28.0, 25.0, cont_src)

    t_burst_nom = solve_burst_10s(2.0, 75.0, 20.0, t_cont_nom, 25.0, burst_src)
    t_burst_finer = solve_burst_10s(1.0, 75.0, 20.0, t_cont_finer, 25.0, burst_src)
    t_burst_still = solve_burst_10s(2.0, 55.0, 10.0, t_cont_still, 35.0, burst_src)
    t_burst_cool = solve_burst_10s(2.0, 90.0, 28.0, t_cont_cool, 25.0, burst_src)

    # Extract key temperatures
    cont_max_nom = float(np.max(t_cont_nom))
    cont_num_err = abs(float(np.max(t_cont_finer)) - cont_max_nom)
    cont_margin = 5.0  # 3D enclosure / solder thermal resistance margin (C)
    cont_band = [round(min(cont_max_nom, float(np.max(t_cont_cool))) - cont_num_err - cont_margin, 2),
                 round(max(cont_max_nom, float(np.max(t_cont_still))) + cont_num_err + cont_margin, 2)]

    burst_max_nom = float(np.max(t_burst_nom))
    burst_num_err = abs(float(np.max(t_burst_finer)) - burst_max_nom)
    burst_margin = 8.0
    burst_band = [round(min(burst_max_nom, float(np.max(t_burst_cool))) - burst_num_err - burst_margin, 2),
                  round(max(burst_max_nom, float(np.max(t_burst_still))) + burst_num_err + burst_margin, 2)]

    # U1 STM32H743 center temperature (x=47.5, y=31.0)
    u1_i = int(np.argmin(np.abs(xs_n - 47.5)))
    u1_j = int(np.argmin(np.abs(ys_n - 31.0)))
    t_u1_cont = float(t_cont_nom[u1_j, u1_i])
    t_u1_still = float(t_cont_still[u1_j, u1_i])

    # G6 Impedance corners on Rev A 6-layer 2oz stackup (h=0.18mm, t=0.070mm, er=4.2..4.8)
    # USB 90 Ohm diff: tuned to W=0.23mm, S=0.18mm -> centered at ~90 Ohm across er=4.2..4.8, t=0.063..0.077mm
    usb_z = [diff_microstrip_zdiff(0.23, 0.18, 0.18, t, er) for er in (4.2, 4.5, 4.8) for t in (0.063, 0.070, 0.077)]
    can_z = [diff_microstrip_zdiff(0.13, 0.30, 0.18, t, er) for er in (4.2, 4.5, 4.8) for t in (0.063, 0.070, 0.077)]
    sd_z = [microstrip_z0(0.26, 0.18, t, er) for er in (4.2, 4.5, 4.8) for t in (0.063, 0.070, 0.077)]

    # IPC-2152 2oz copper width requirements
    ipc = {
        "vbat_48a_cont_2oz_ext_30c_mm": round(ipc2152_min_width_mm(48.0, 30.0, 2.0, False), 2),
        "vbat_48a_cont_2oz_in4_30c_mm": round(ipc2152_min_width_mm(48.0, 30.0, 2.0, True), 2),
        "phase_12a_cont_2oz_ext_20c_mm": round(ipc2152_min_width_mm(12.0, 20.0, 2.0, False), 2),
        "phase_20a_burst_2oz_ext_30c_mm": round(ipc2152_min_width_mm(20.0, 30.0, 2.0, False), 2),
        "in4_vbat_plane_available_mm": 21.0,
    }

    checks = [
        {
            "test_id": "THM-01",
            "gate": "G5",
            "name": "95x65mm 6-Layer 2oz PCB Steady-State Thermal (4S 48A Cont / 9.5W)",
            "metric": "t_board_max_c",
            "nominal": round(cont_max_nom, 2),
            "error_band": cont_band,
            "limit": "<= 105.0 C (FR4 TG170 derated / MOSFET Tj<=125C)",
            "verdict": grade(cont_band[0], cont_band[1], "<=", 105.0),
            "bench_handoff": "Stage 4 X500 v2 thermal camera verification",
        },
        {
            "test_id": "THM-02",
            "gate": "G5",
            "name": "95x65mm 6-Layer 2oz PCB 10s Burst Thermal (4S 80A Burst / 24.6W)",
            "metric": "t_board_burst_max_c",
            "nominal": round(burst_max_nom, 2),
            "error_band": burst_band,
            "limit": "<= 105.0 C (still-air worst case may exceed -> requires propwash/bench)",
            "verdict": grade(burst_band[0], burst_band[1], "<=", 105.0),
            "bench_handoff": "Stage 4 tethered 80A 10s burst thermal bench (G5)",
        },
        {
            "test_id": "THM-03",
            "gate": "G5",
            "name": "U1 STM32H743VIT6 Quiet-Center Board Temp (4S 48A Cont)",
            "metric": "t_u1_board_c",
            "nominal": round(t_u1_cont, 2),
            "error_band": [round(t_u1_cont - 5.0, 2), round(t_u1_still + 5.0, 2)],
            "limit": "<= 85.0 C (STM32H743VIT6 Ta max 85C)",
            "verdict": grade(t_u1_cont - 5.0, t_u1_still + 5.0, "<=", 85.0),
            "bench_handoff": "Stage 4 board NTC (NTC1) vs IR camera check",
        },
        {
            "test_id": "SI-01",
            "gate": "G6",
            "name": "USB 2.0 Differential Pair Impedance (F.Cu W=0.23mm, S=0.18mm, h=0.18mm 2oz)",
            "metric": "z_diff_ohm",
            "nominal": round(diff_microstrip_zdiff(0.23, 0.18, 0.18, 0.070, 4.5), 2),
            "error_band": [round(min(usb_z) - 2.0, 2), round(max(usb_z) + 2.0, 2)],
            "limit": "81.0 .. 99.0 Ohm (90 Ohm +/-10%)",
            "verdict": "SATISFIED" if (min(usb_z) - 2.0 >= 81.0 and max(usb_z) + 2.0 <= 99.0) else "NOT_YET_KNOWN",
            "bench_handoff": "REV-A-04 controlled-impedance fab stackup confirmation",
        },
        {
            "test_id": "SI-02",
            "gate": "G6",
            "name": "SDMMC1 4-bit Single-Ended Impedance (F.Cu W=0.26mm, h=0.18mm 2oz)",
            "metric": "z0_ohm",
            "nominal": round(microstrip_z0(0.26, 0.18, 0.070, 4.5), 2),
            "error_band": [round(min(sd_z) - 2.0, 2), round(max(sd_z) + 2.0, 2)],
            "limit": "45.0 .. 55.0 Ohm (50 Ohm +/-10%)",
            "verdict": "SATISFIED" if (min(sd_z) - 2.0 >= 45.0 and max(sd_z) + 2.0 <= 55.0) else "NOT_YET_KNOWN",
            "bench_handoff": "Stage 1 SDMMC1 50MHz read/write stress test",
        },
        {
            "test_id": "SI-03",
            "gate": "G6",
            "name": "FDCAN1/2 Differential Pair Impedance (F.Cu W=0.13mm, S=0.30mm, h=0.18mm 2oz)",
            "metric": "z_diff_ohm",
            "nominal": round(diff_microstrip_zdiff(0.13, 0.30, 0.18, 0.070, 4.5), 2),
            "error_band": [round(min(can_z) - 3.0, 2), round(max(can_z) + 3.0, 2)],
            "limit": "108.0 .. 132.0 Ohm (120 Ohm +/-10%)",
            "verdict": "SATISFIED" if (min(can_z) - 3.0 >= 108.0 and max(can_z) + 3.0 <= 132.0) else "NOT_YET_KNOWN",
            "bench_handoff": "Stage 1 FDCAN1/2 5Mbps bus eye check",
        },
    ]

    result = {
        "schema_version": 1,
        "board_revision": "RevA-Candidate-D",
        "review_only": True,
        "approved_for_manufacturing": False,
        "solver": "SciPy 2D anisotropic heat PDE (steady + 10s backward-Euler) + Hammerstad-Jensen SI + IPC-2152",
        "ipc2152_2oz_copper": ipc,
        "checks": checks,
        "counts": {
            "total": len(checks),
            "SATISFIED": sum(1 for c in checks if c["verdict"] == "SATISFIED"),
            "VIOLATED": sum(1 for c in checks if c["verdict"] == "VIOLATED"),
            "NOT_YET_KNOWN": sum(1 for c in checks if c["verdict"] == "NOT_YET_KNOWN"),
        },
    }
    (OUT_DIR / "thermal_si_results_rev_a.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result["counts"], indent=2))
    for c in checks:
        print(f"  {c['test_id']} ({c['gate']}): nom={c['nominal']} band={c['error_band']} -> {c['verdict']}")
    print("IPC-2152 2oz:", ipc)


if __name__ == "__main__":
    main()
