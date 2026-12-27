# CP13-04 3FW（PX4/ArduPilot/Betaflight）＋ AM32（GPL-3.0）固定版照合・DShot/DMA適合・配布要件レビュー

**REVIEW ONLY — 製造・通電・飛行は HOLD。G1 / G3 は未合格。DCUカスタムボードの実ビルドは未実施（本VMには `arm-none-eabi-gcc` 不在）。**

2026-12-26 / 根拠: [ADR-013](../../../docs/adr/ADR-013-architecture-d-x500-pricing-gpl.md)（O-07/O-09/O-22/O-25）、[CP-13計画](../../../docs/exec-plans/active/CP13_CANDIDATE_D_INTEGRATED_DESIGN.md)（`CP13-04`）、[CP13-01資源レビュー](../h743-candidate-d-review/README.md)。

---

## 1. 固定版セット（DISC-05 解消）

R-001 報告間でばらついていた参照版を、以下の **単一の公式固定版セット** に統一し、GitHub API でコミットSHA・参照ファイルblob・ライセンスファイルblobを直接照合した（`pinned_fw_matrix.csv`）：

| FW | 役割 | リポジトリ / 固定Ref | コミットSHA | ライセンス | ビルド状況 |
|---|---|---|---|---|---|
| **PX4** | FC主力 | `PX4/PX4-Autopilot` @ `v1.16.0` | `6ea3539157ca358c70a515878b77077af7d4611d` | BSD-3-Clause | 上流 `fmu-v6c` を CP-11 r02 で実ビルド済（DCU移植は未） |
| **ArduPilot** | FC主力 | `ArduPilot/ardupilot` @ `Copter-4.6.3` | `92b0cd788ec29406f26c6f9c31d5ceedbd1cc538` | GPL-3.0-or-later | 静的ソース照合済（ARM GCC不在のため未ビルド） |
| **Betaflight** | FC主力 | `betaflight/betaflight` @ `4.5.2` + `betaflight/config` @ `18e0321` | `024f8e13...` / `18e03216...` | GPL-3.0-only | 静的ソース照合済（ARM GCC不在のため未ビルド） |
| **AM32** | ESC主力（O-25） | `am32-firmware/AM32` @ `v2.22` | `3863f9dfd9132cc0f6d42dce5dede49faa72c8ca` | GPL-3.0-only | 静的ソース照合済（`G071`/`F421` ターゲット確認済） |

---

## 2. `CP13-01` ピン・DMA割当と 3FW 互換性（`dshot_dma_3fw_compatibility.csv`）

- **`ArduPilot` `MatekH743/hwdef.dat` との直接一致**:
  - `PD12..PD15` = `TIM4_CH1..4`（AUX 5〜8）が完全一致。
  - `PC6`/`PC7` = `USART6` `NODMA`（HW FIFO運用）が完全一致。
  - `DMA_NOSHARE SPI1* SPI4*`（2系統IMUの専用非共有DMA）が `CP13-01` の `DMA1_S5/6`（SPI1）・`DMA1_S7/DMA2_S0`（SPI4）と完全一致。
- **`PX4 v1.16.0` との整合**: `TIM1 CH1..4` を内部 DShot×4 とし **`TIM8` を完全フリー化** したことで、FMUv6C 系の `TIM8_CH3` HRT 競合（C-01）を解消。
- **`Betaflight 4.5.2` ＋ `AM32 v2.22` との整合**: `TIM1` BDShot ＋ USBパススルーにより、ユーザーが外部書込み器なしで ESC 設定・更新できる（O-15 / O-25 整合）。
- **D-Cache / MPU 注意点（C-06 残件）**: STM32H7 の Cortex-M7 D-Cache と DMA1/2 の整合のため、全3FWで DShot・SPI・ADC DMA バッファを非キャッシュ D2 SRAM（または32Bアライン＋明示的キャッシュ操作）へ配置することを各ボード定義の必須条件とする。

---

## 3. GPL-3.0 配布要件と 5MCU 工場書込み方針（`gpl3_distribution_checklist.json`）

- **GPL-3.0 遵守（O-25）**:
  1. 出荷バイナリと完全一致する AM32（および出荷時書込みFC FW）のソースコード・DCU向け改変差分を公開・提供。
  2. GPL-3.0 ライセンス全文・著作権・改変通知を同梱/公開。
  3. **書込みロック（STM32 RDP Level 2 等）を禁止**し、FC USB パススルーおよび SWD パッドによるユーザー自身の再ビルド・再書込み手段（Installation Information）を保証。
  4. ハードウェア設計原本のライセンス種別および Private リポジトリ公開操作は O-09 の別承認ゲートとして分離維持。
- **5MCU（H743×1 + G071×4）工場書込み**:
  - PCB 底面の片面に 5MCU 分の SWD ポゴピン用テストパッド（`SWDIO`/`SWCLK`/`NRST`/`GND`）を集約配置し、FCT 治具での一括ブートローダ書込み（または事前書込みIC調達）＋以降は USB パススルー更新とする。

---

## 4. 再現手順と残件
- 静的検査: `python3 firmware/dcu/cp13_04_multi_fw_am32/scripts/test_cp13_04_multi_fw.py`
- 残件: Docker/ARM GCC 環境での ArduPilot・Betaflight・AM32 の実クロスビルドと DCU カスタムターゲット生成、および実機での D-Cache・NVIC 遅延測定（G3）。
