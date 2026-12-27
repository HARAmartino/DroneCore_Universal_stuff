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

## 2. 判定サマリーと次のアクション
- `SATISFIED`（誤差帯全体が限界内）: **3 件**
- `VIOLATED`（誤差帯全体が限界超過 — 設計修正必須）: **0 件**
- `NOT_YET_KNOWN`（誤差帯が限界を跨ぐ — 実機ベンチ計測へ引継ぎ）: **1 件**

### 再実行方法（今後の改版・派生機での再利用）
```bash
python3 hardware/simulation/dcu_sim_harness/run_sim_suite.py --spec hardware/simulation/dcu_sim_harness/specs/sim_limits_rev_a.json
```
