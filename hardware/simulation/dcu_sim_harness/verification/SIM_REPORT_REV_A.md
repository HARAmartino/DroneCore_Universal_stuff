# DroneCore Universal RevA-Candidate-D 回路シミュレーション検証レポート

- 実行シミュレータ: `** ngspice-42 : Circuit level simulation program`（実バッチ実行・公差コーナー＋刻み細分化による誤差帯3値判定）
- 判定基準: [specs/sim_limits_rev_a.json](../specs/sim_limits_rev_a.json)（PCBUnit型凍結Oracle）
- 状態: **REVIEW ONLY — 製造・通電・飛行 `HOLD`。本結果は G1〜G8 実機合格の代替ではない。**

## 1. サマリー（3値機械判定結果）

| ID | 対象回路 | 指標 | 公称値 | 公差コーナー範囲 | 誤差帯（数値誤差＋実機マージン込） | 限界値（Oracle） | 判定 | ベンチ引継ぎ |
|---|---|---|---:|---|---|---|---|---|
| `SIM-01` | H-11 PA9 20V USB-C PD Overvoltage Divider & 3.3V Clamp | `v_pa9_max` | 3.151 V | 2.976 .. 3.324 V | 2.826 .. 3.474 V | <= 3.6 V | **`SATISFIED`** | 実機確認推奨 (Stage 1 & Stage 4) |
| `SIM-02` | SAF-001..003 / CHG-004 Independent Hardware Safety Chain (SAFE_PERMIT -> DRVOFF) | `t_drvoff_total_us` | 2.212 us | 2.211 .. 2.215 us | 1.211 .. 3.215 us | <= 40.0 us | **`SATISFIED`** | 実機確認推奨 (Stage 2 & Stage 3) |
| `SIM-03` | PWR-002 / O-26 5V Buck & USB Ideal-Diode OR-ing Droop & Reverse Blocking | `v_5v_min` | 4.877 V | 4.603 .. 5.153 V | 4.503 .. 5.253 V | >= 4.4 V | **`SATISFIED`** | 実機確認推奨 (Stage 1) |
| `SIM-04` | ESC-004 / X500 v2 4S VBAT Bus DC Drop & Burst Thermal Margin (48A Cont / 80A Burst) | `p_total_loss_w` | 21.440 W | 6.837 .. 28.320 W | 2.337 .. 32.820 W | <= 25.0 W | **`NOT_YET_KNOWN`** | **要実測 (Stage 3 & Stage 4 / TP-01 (VBAT_MAIN), TP-18 (IBAT_AMP_OUT))** |
| `SIM-05` | G8 / CHG-004 Hardware Charge-Inhibit Fault Injection (FC Stuck Armed) | `t_chg_cutoff_total_us` | 2.215 us | 2.215 .. 2.218 us | 1.212 .. 3.220 us | <= 40.0 us | **`SATISFIED`** | 実機確認推奨 (Stage 2 & Stage 4) |
| `SIM-06` | G8 / O-26 Dual-DCU EXT_INTERLOCK_IN Ground E-STOP Propagation | `t_dual_cutoff_total_us` | 2.226 us | 2.214 .. 2.290 us | 0.713 .. 3.791 us | <= 40.0 us | **`SATISFIED`** | 実機確認推奨 (Stage 2) |
| `SIM-07` | G2 / ESC-001..004 DRV8329 2A Sink + BSC028N06NS Gate Turn-Off Transient | `t_gate_off_ns` | 82.643 ns | 50.423 .. 150.617 ns | 15.423 .. 185.617 ns | <= 300.0 ns | **`SATISFIED`** | 実機確認推奨 (Stage 3) |
| `SIM-08` | G4 / CHG-003 BQ76942 4S Cell Tap Open-Wire Detection Signature | `dv_open_wire` | 2.496 V | 1.747 .. 3.244 V | 1.494 .. 3.497 V | >= 1.5 V | **`NOT_YET_KNOWN`** | **要実測 (Stage 4 / J_BAL / BMS_nALERT (PA10))** |
| `SIM-09` | G6 / NFR-002 Dual-IMU Low-Noise LDO (TPS7A2033) Switching Ripple Rejection | `v_imu_ripple_mvpp` | 0.124 mVpp | 0.014 .. 0.473 mVpp | -0.486 .. 0.973 mVpp | <= 5.0 mVpp | **`SATISFIED`** | 実機確認推奨 (Stage 1) |

## 2. 判定サマリーと次のアクション
- `SATISFIED`（誤差帯全体が限界内）: **7 件**
- `VIOLATED`（誤差帯全体が限界超過 — 設計修正必須）: **0 件**
- `NOT_YET_KNOWN`（誤差帯が限界を跨ぐ — 実機ベンチ計測へ引継ぎ）: **2 件**

### 再実行方法（今後の改版・派生機での再利用）
```bash
python3 hardware/simulation/dcu_sim_harness/run_sim_suite.py --spec hardware/simulation/dcu_sim_harness/specs/sim_limits_rev_a.json
```
