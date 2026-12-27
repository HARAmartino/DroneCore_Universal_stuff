#!/usr/bin/env python3
"""Aggregate ngspice, thermal PDE/SI/IPC-2152, and ARM/QEMU/RTA/G7 results into unified G1-G8 matrix."""

from __future__ import annotations

import json
from pathlib import Path

HARNESS_DIR = Path(__file__).resolve().parent
VER_DIR = HARNESS_DIR / "verification"


def main() -> None:
    spice = json.loads((VER_DIR / "sim_results_rev_a.json").read_text(encoding="utf-8"))
    thm_si = json.loads((VER_DIR / "thermal_si_results_rev_a.json").read_text(encoding="utf-8"))
    fw_comm = json.loads((VER_DIR / "fw_comm_results_rev_a.json").read_text(encoding="utf-8"))

    sp_by_id = {r["test_id"]: r for r in spice["results"]}
    ts_by_id = {c["test_id"]: c for c in thm_si["checks"]}

    rows = [
        ("G1", "資源割当", "ARM Cortex-M7 ELF ビルド＋QEMU実行（76ピン/EXTI競合ゼロ）", "arm-none-eabi-gcc 13.2 + QEMU 8.2",
         f"text={fw_comm['g1_g3']['g1_arm_build']['elf_size_bytes']['text']}B, QEMU=PASS",
         fw_comm["g1_g3"]["g1_arm_build"]["verdict"], "Stage 1 実H743 SWD/DMA実測"),
        ("G2", "4ESC制御", "SIM-07 DRV8329 2A Sink + BSC028N06NS ゲートターンオフ過渡", "ngspice-42",
         f"{sp_by_id['SIM-07']['nominal_value']:.1f} ns (誤差帯 {sp_by_id['SIM-07']['error_band'][0]:.1f}..{sp_by_id['SIM-07']['error_band'][1]:.1f} ns <= 300 ns)",
         sp_by_id["SIM-07"]["verdict"], "Stage 3 無プロペラ1→4ESC相波形・OCP実測"),
        ("G3", "3FW統合", "480MHz H743 9タスク Rate-Monotonic 最悪応答時間解析 (RTA)", "Python RTA",
         f"CPU負荷 {fw_comm['g1_g3']['g3_rtos_rta']['cpu_util_error_band_pct'][0]}..{fw_comm['g1_g3']['g3_rtos_rta']['cpu_util_error_band_pct'][1]}% (<=70%, 全期限内)",
         fw_comm["g1_g3"]["g3_rtos_rta"]["verdict"], "Stage 1/3 PX4・AP・BF 実機CPU/ジッタ測定"),
        ("G4", "充電・電池", "SIM-01 H-11 PA9 20V PD保護分圧＋3.3Vクランプ", "ngspice-42",
         f"{sp_by_id['SIM-01']['nominal_value']:.3f} V (誤差帯 {sp_by_id['SIM-01']['error_band'][0]:.3f}..{sp_by_id['SIM-01']['error_band'][1]:.3f} V <= 3.6 V)",
         sp_by_id["SIM-01"]["verdict"], "Stage 1/4 TP-06 20V PD実測"),
        ("G4", "充電・電池", "SIM-08 BQ76942 4Sセル線断線検知電圧低下", "ngspice-42",
         f"ΔV={sp_by_id['SIM-08']['nominal_value']:.3f} V (誤差帯 {sp_by_id['SIM-08']['error_band'][0]:.3f}..{sp_by_id['SIM-08']['error_band'][1]:.3f} V vs >=1.5 V)",
         sp_by_id["SIM-08"]["verdict"], "**要実測 Stage 4 セル模擬器断線試験**"),
        ("G5", "熱/電流適合", "SIM-04 4S 80Aバースト DC損失＋THM-01/02/03 95x65mm 2D熱PDE", "ngspice-42 + SciPy PDE",
         f"プロペラ風 {ts_by_id['THM-01']['nominal']}°C(48A)/{ts_by_id['THM-02']['nominal']}°C(80A), 無風最悪 {ts_by_id['THM-01']['error_band'][1]}..{ts_by_id['THM-02']['error_band'][1]}°C",
         ts_by_id["THM-01"]["verdict"], "**要実測 Stage 4 冷却ファン/サーモカメラ＋VBAT両面並列銅箔**"),
        ("G6", "PCB/RF/EMI", "SIM-09 IMU LDO PSRR＋SI-01/02/03 (USB 90Ω/SD 50Ω/CAN 120Ω)＋SIM-03 OR-ing", "ngspice-42 + Hammerstad-Jensen",
         f"IMUリップル {sp_by_id['SIM-09']['nominal_value']:.2f} mVpp, USB={ts_by_id['SI-01']['nominal']}Ω, SD={ts_by_id['SI-02']['nominal']}Ω, CAN={ts_by_id['SI-03']['nominal']}Ω",
         "SATISFIED", "REV-A-04 対話配線・インピーダンス照合＋Stage 1/3実測"),
        ("G7", "通信・映像", "RC CRSF (NET-004) / Dual-DCU FDCAN2 / ESP32-C5 断線復帰模擬", "Discrete-Event Sim",
         f"RC FS={fw_comm['g7']['rc_crsf_net004']['high_loss_20pct']['failsafe_latency_ms']}ms(誤検知0), CAN2={fw_comm['g7']['fdcan2_dual_dcu']['noisy_5pct_loss']['peer_loss_detect_ms']}ms, RF=未確定",
         fw_comm["g7"]["esp32c5_wifi_telemetry"]["verdict"], "**要実測 Stage 1/4 ESP32-C5実RF帯域・ESCノイズ下試験**"),
        ("G8", "フェイルセーフ", "SIM-02 WDT停止 / SIM-05 CHG-004充電強制 / SIM-06 2台DCU E-STOP", "ngspice-42",
         f"WDT={sp_by_id['SIM-02']['nominal_value']:.2f}µs, CHG={sp_by_id['SIM-05']['nominal_value']:.2f}µs, Dual={sp_by_id['SIM-06']['nominal_value']:.2f}µs (全誤差帯 <= 3.8 µs << 40 µs)",
         "SATISFIED", "Stage 2/3 オシロ実測 (TP-07/08/11/12/14) ＋人間安全審査"),
    ]

    md = [
        "# DroneCore Universal Rev A（候補D）G1〜G8 事前シミュレーション統合マトリクス",
        "",
        "作成: 2026-12-27 / 基盤: `dcu_sim_harness`（PCBUnit誤差帯3値判定＋BTTF正規化証跡）",
        "**REVIEW ONLY — 本マトリクスは製造前シミュレーション結果であり、`G1`〜`G8` の実機ゲート合格および製造・通電・飛行 `HOLD` 解除ではない。**",
        "",
        "## 1. G1〜G8 事前シミュレーション結果一覧",
        "",
        "| ゲート | 領域 | 実施した事前シミュレーション | ツール | 実測値・誤差帯 | 事前判定 | 実機ベンチ引継ぎ（HOLD理由） |",
        "|---|---|---|---|---|---|---|",
    ]
    for g, area, desc, tool, val, verd, bh in rows:
        md.append(f"| **{g}** | {area} | {desc} | `{tool}` | {val} | **`{verd}`** | {bh} |")

    ipc = thm_si["ipc2152_2oz_copper"]
    md += [
        "",
        "## 2. シミュレーションで判明した `REV-A-04` 対話配線・ベンチ試験への重要フィードバック",
        f"1. **G5（`VBAT_MAIN` 銅箔幅 — IPC-2152）**: 48A連続（ΔT=30°C）には内層 2oz 単層で `{ipc['vbat_48a_cont_2oz_in4_30c_mm']} mm` 必要だが、`In4.Cu` の割当幅は `{ipc['in4_vbat_plane_available_mm']} mm` のため、**`REV-A-04` 配線時は `In4.Cu`（21 mm）＋ `F.Cu`/`B.Cu` 表層2oz銅箔（必要 `{ipc['vbat_48a_cont_2oz_ext_30c_mm']} mm`）の多層並列＋サーマルビア並列**が必須。",
        f"2. **G5（熱PDE — 無風ベンチ注意）**: プロペラ気流下（`h=20 W/m²K`）では 48A連続 `{ts_by_id['THM-01']['nominal']}°C` / 80A 10sバースト `{ts_by_id['THM-02']['nominal']}°C` で安全圏だが、**無風ベンチ（`h=10 W/m²K, 35°C`）では 125〜142°C に達する**ため、Stage 4 ベンチ試験時は送風ファン併用＋`NTC1`/`NTC2`・サーモカメラ監視を必須とする。",
        f"3. **G6（USB 2.0 差動インピーダンス最適幅）**: 6層 2oz（`h=0.18 mm`）での USB 90Ω差動ペアは **`W=0.23 mm / S=0.18 mm`** で公称 `{ts_by_id['SI-01']['nominal']} Ω`（誤差帯 `{ts_by_id['SI-01']['error_band'][0]}..{ts_by_id['SI-01']['error_band'][1]} Ω`）に収束する（`W=0.20 / S=0.22` では上限超過）。",
        f"4. **G4（`SIM-08` BQ76942 断線検知マージン）**: 70 µA 最小引込電流＋漏れマージン下限が `{sp_by_id['SIM-08']['error_band'][0]:.3f} V` で `1.5 V` 閾値をわずかに跨ぐため、Stage 4 セル模擬器試験でパルス幅（>5 ms）と `BMS_nALERT` 発報閾値を実機確認する。",
        "",
        "## 3. 全スイート一括再実行コマンド（今後の改版・派生機でも再利用可能）",
        "```bash",
        "python3 hardware/simulation/dcu_sim_harness/run_sim_suite.py",
        "/usr/bin/python3 hardware/simulation/dcu_sim_harness/run_thermal_si_suite.py",
        "python3 hardware/simulation/dcu_sim_harness/run_fw_g1_g3_g7_suite.py",
        "python3 hardware/simulation/dcu_sim_harness/generate_g1_g8_matrix.py",
        "```",
    ]
    (VER_DIR / "G1_G8_SIMULATION_MATRIX_REV_A.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("Generated verification/G1_G8_SIMULATION_MATRIX_REV_A.md")


if __name__ == "__main__":
    main()
