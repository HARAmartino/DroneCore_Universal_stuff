# DroneCore Universal Rev A（候補D）G1〜G8 事前シミュレーション統合マトリクス

作成: 2026-12-27 / 基盤: `dcu_sim_harness`（PCBUnit誤差帯3値判定＋BTTF正規化証跡）
**REVIEW ONLY — 本マトリクスは製造前シミュレーション結果であり、`G1`〜`G8` の実機ゲート合格および製造・通電・飛行 `HOLD` 解除ではない。**

## 1. G1〜G8 事前シミュレーション結果一覧

| ゲート | 領域 | 実施した事前シミュレーション | ツール | 実測値・誤差帯 | 事前判定 | 実機ベンチ引継ぎ（HOLD理由） |
|---|---|---|---|---|---|---|
| **G1** | 資源割当 | ARM Cortex-M7 ELF ビルド＋QEMU実行（76ピン/EXTI競合ゼロ） | `arm-none-eabi-gcc 13.2 + QEMU 8.2` | text=2632B, QEMU=PASS | **`SATISFIED`** | Stage 1 実H743 SWD/DMA実測 |
| **G2** | 4ESC制御 | SIM-07 DRV8329 2A Sink + BSC028N06NS ゲートターンオフ過渡 | `ngspice-42` | 82.6 ns (誤差帯 15.4..185.6 ns <= 300 ns) | **`SATISFIED`** | Stage 3 無プロペラ1→4ESC相波形・OCP実測 |
| **G3** | 3FW統合 | 480MHz H743 9タスク Rate-Monotonic 最悪応答時間解析 (RTA) | `Python RTA` | CPU負荷 20.77..53.46% (<=70%, 全期限内) | **`SATISFIED`** | Stage 1/3 PX4・AP・BF 実機CPU/ジッタ測定 |
| **G4** | 充電・電池 | SIM-01 H-11 PA9 20V PD保護分圧＋3.3Vクランプ | `ngspice-42` | 3.151 V (誤差帯 2.826..3.474 V <= 3.6 V) | **`SATISFIED`** | Stage 1/4 TP-06 20V PD実測 |
| **G4** | 充電・電池 | SIM-08 BQ76942 4Sセル線断線検知電圧低下 | `ngspice-42` | ΔV=2.496 V (誤差帯 1.494..3.497 V vs >=1.5 V) | **`NOT_YET_KNOWN`** | **要実測 Stage 4 セル模擬器断線試験** |
| **G5** | 熱/電流適合 | SIM-04 4S 80Aバースト DC損失＋THM-01/02/03 95x65mm 2D熱PDE | `ngspice-42 + SciPy PDE` | プロペラ風 69.34°C(48A)/81.82°C(80A), 無風最悪 125.93..142.85°C | **`NOT_YET_KNOWN`** | **要実測 Stage 4 冷却ファン/サーモカメラ＋VBAT両面並列銅箔** |
| **G6** | PCB/RF/EMI | SIM-09 IMU LDO PSRR＋SI-01/02/03 (USB 90Ω/SD 50Ω/CAN 120Ω)＋SIM-03 OR-ing | `ngspice-42 + Hammerstad-Jensen` | IMUリップル 0.12 mVpp, USB=87.32Ω, SD=50.63Ω, CAN=119.52Ω | **`SATISFIED`** | REV-A-04 対話配線・インピーダンス照合＋Stage 1/3実測 |
| **G7** | 通信・映像 | RC CRSF (NET-004) / Dual-DCU FDCAN2 / ESP32-C5 断線復帰模擬 | `Discrete-Event Sim` | RC FS=496.0ms(誤検知0), CAN2=15.0ms, RF=未確定 | **`NOT_YET_KNOWN`** | **要実測 Stage 1/4 ESP32-C5実RF帯域・ESCノイズ下試験** |
| **G8** | フェイルセーフ | SIM-02 WDT停止 / SIM-05 CHG-004充電強制 / SIM-06 2台DCU E-STOP | `ngspice-42` | WDT=2.21µs, CHG=2.22µs, Dual=2.23µs (全誤差帯 <= 3.8 µs << 40 µs) | **`SATISFIED`** | Stage 2/3 オシロ実測 (TP-07/08/11/12/14) ＋人間安全審査 |

## 2. シミュレーションで判明した `REV-A-04` 対話配線・ベンチ試験への重要フィードバック
1. **G5（`VBAT_MAIN` 銅箔幅 — IPC-2152）**: 48A連続（ΔT=30°C）には内層 2oz 単層で `41.81 mm` 必要だが、`In4.Cu` の割当幅は `21.0 mm` のため、**`REV-A-04` 配線時は `In4.Cu`（21 mm）＋ `F.Cu`/`B.Cu` 表層2oz銅箔（必要 `16.07 mm`）の多層並列＋サーマルビア並列**が必須。
2. **G5（熱PDE — 無風ベンチ注意）**: プロペラ気流下（`h=20 W/m²K`）では 48A連続 `69.34°C` / 80A 10sバースト `81.82°C` で安全圏だが、**無風ベンチ（`h=10 W/m²K, 35°C`）では 125〜142°C に達する**ため、Stage 4 ベンチ試験時は送風ファン併用＋`NTC1`/`NTC2`・サーモカメラ監視を必須とする。
3. **G6（USB 2.0 差動インピーダンス最適幅）**: 6層 2oz（`h=0.18 mm`）での USB 90Ω差動ペアは **`W=0.23 mm / S=0.18 mm`** で公称 `87.32 Ω`（誤差帯 `82.0..92.98 Ω`）に収束する（`W=0.20 / S=0.22` では上限超過）。
4. **G4（`SIM-08` BQ76942 断線検知マージン）**: 70 µA 最小引込電流＋漏れマージン下限が `1.494 V` で `1.5 V` 閾値をわずかに跨ぐため、Stage 4 セル模擬器試験でパルス幅（>5 ms）と `BMS_nALERT` 発報閾値を実機確認する。

## 3. 全スイート一括再実行コマンド（今後の改版・派生機でも再利用可能）
```bash
python3 hardware/simulation/dcu_sim_harness/run_sim_suite.py
/usr/bin/python3 hardware/simulation/dcu_sim_harness/run_thermal_si_suite.py
python3 hardware/simulation/dcu_sim_harness/run_fw_g1_g3_g7_suite.py
python3 hardware/simulation/dcu_sim_harness/generate_g1_g8_matrix.py
```
