# DCU STM32H743 候補D（100ピン / 144ピン）資源所有権・ピン割当レビュー（CP13-01）

**REVIEW ONLY — 製造・通電・飛行は HOLD。G1〜G8 は未合格。`buildable=false`。**

2026-12-26 / 根拠: [ADR-013](../../../docs/adr/ADR-013-architecture-d-x500-pricing-gpl.md)（O-22〜O-26）、[CP-13計画](../../../docs/exec-plans/active/CP13_CANDIDATE_D_INTEGRATED_DESIGN.md)（`CP13-01`）。
旧候補A（176ピン直接駆動）の監査 [firmware/dcu/h743-review/](../h743-review/README.md) は保全したまま、**候補D（同一1枚PCB上の FC `STM32H743` ＋ 独立ESC MCU×4、内部DShot境界 ＋ 外部ハードウェア安全遮断）** 向けに **LQFP100（`STM32H743VIT6`）** と **LQFP144（`STM32H743ZIT6`）** の適合性を一次資料で検証したレビュー用資源割当表である。

---

## 1. 結論（DISC-03 / G1 / O-26）

1. **LQFP100（`STM32H743VIT6`、14×14 mm、82 I/O）に DCU 候補D の全必須機能＋O-26 拡張余地が競合ゼロで収まる（使用 73 I/O / 予備 9 I/O）。**
   - 内部ESC DShot/BDShot×4（`TIM1 CH1..4`）
   - 外部AUX PWM/DShot×4（`TIM4 CH1..4` — ヘキサ/オクタ5〜8基外付けESC・サーボ用、O-26）
   - 2系統IMU（`SPI1` + `SPI4`、各専用CS・独立EXTI DRDY）
   - 2系統I2C（`I2C1` センサー用、`I2C2` PD/充電/BMS用）
   - 5系統UART（`USART1` RC、`USART2` ESP32-C5、`USART3` GNSS、`USART6` 拡張/LTE・5G、`UART7` ESCテレメトリRX／2台DCU連携）
   - **2系統FDCAN**（`FDCAN1` DroneCAN/外付けESC、`FDCAN2` 2台DCU間通信/冗長CAN、O-26）
   - ログ用 `SPI3`（NOR Flash）、USB OTG FS、4ch `ADC1`（VBAT/IBAT/基板温度/ESC温度）
   - 独立ハードウェア安全I/F（`ARM_REQ` / `SAFETY_HEARTBEAT` / `SAFETY_STATE_IN` / `ESC_FAULT_OR_N`）＋ **2台DCU安全インターロック**（`EXT_INTERLOCK_OUT` / `EXT_INTERLOCK_IN`、O-26）
   - 充電・BMS状態 4本、ESP制御 3本、UI（`TIM12` Buzzer・安全スイッチ・ボタン・LED×2）
   - 予備 9 I/O には `PE0`/`PE1`（`UART8`）、`PA0`/`PA1`（予備ADC1/TIM2/5/UART4）、`PA8`、`PA10`、`PB4`、`PC2_C`、`PC3_C` が残る。
2. **LQFP144（`STM32H743ZIT6`、20×20 mm、114 I/O）は 73ピン核と 100% パッド名・AF 互換の上位構成（予備 41 I/O）。**
   - 100ピンで足りない場合や、将来「4系統個別の `ESC1..4_FAULT_N`」「`SDMMC1` 4-bit microSD（`SPI3` と両立）」を追加したくなった場合の上位互換パッケージとして保持する。
   - 基板面積・原価（O-03/O-24）の観点では **LQFP100（`STM32H743VIT6`、196 mm²）** を第一比較基準とする根拠が整った（最終採否は基板配線性・価格見積・人間再設計 O-06 で判断）。
3. **旧候補A監査（`h743-review`）の主要競合 C-01〜C-05 が構造的に解消した。**
   - **C-01（`TIM8`-HRT 競合）解消**: 内部ESCを `TIM1 CH1..4` に集約し、**`TIM8` を PX4 HRT 用に完全フリー**とした。
   - **C-02（`ADC3` 10入力集中）解消**: モーター相電圧/相電流を4個のESC MCU側へ分離したことで、FC側アナログ入力は **`ADC1` のみ4チャネル** となり、`PC2_C`/`PC3_C` アナログスイッチ経路も回避した。
   - **C-03（`PA0`/`PA1` ADC記載差）回避**: `PA0`/`PA1` は予備とし、FC計測は `PA2`/`PA3`/`PC0`/`PC1`（すべて `ADC1_INP`）を使用。
   - **C-04（`PA9` USB/PWM競合）解消**: `PA9` は `USB_OTG_FS_VBUS` 専用、`ESC2_DSHOT` は `PE11`（`TIM1_CH2`）。
   - **C-05（`TIM3`/`TIM4` ブレーク欠如）非該当**: FCはDShot指令のみを出力し、パワー段遮断は独立ハードウェア（`CP13-02`）が担う。
4. **DMA1/DMA2 全16ストリームおよび EXTI 9系統を競合ゼロで候補割当した。**
   - `DMA1`（Stream 0〜7）＋ `DMA2`（Stream 0〜7）＝ 計 16/16 ストリームを重複なく割当（`TIM1_CH1..4` 4ストリームで Bidirectional DShot 対応、`TIM4_UP` 1ストリームで AUX DShot 対応、IMU1/2・SPI3・ADC1・RC/ESP/GNSS UART すべて専用DMA）。
   - `BDMA`（D3ドメイン 8ch）と `MDMA` は未使用予備として温存。
   - 全9本の割込み入力（`IMU1_DRDY`, `IMU2_DRDY`, `ESC_FAULT_OR_N`, `CHARGER_nINT`, `BMS_nALERT`, `EXT_INTERLOCK_IN`, `USER_BTN`, `USER_SAFE_SWITCH`, `SAFETY_STATE_IN`）を重複のない独立 EXTI ライン（0/3/4/5/8/9/11/13/15）へ配置。

---

## 2. 成果物一覧

| ファイル | 内容 |
|---|---|
| `board_definition_candidate_d.json` | 候補Dボード定義（100p/144p比較、一次資料SHA、C-01〜C-08解消状況、O-26余地、`buildable=false`） |
| `pinout_candidate_d_100p_144p.csv` | 73使用I/Oのパッド名、LQFP100/144物理ピン番号、ST AF名、EXTI、3FW所有者、安全/リセット注記 |
| `dma_tim_irq_allocation_candidate_d.csv` | TIM（4）/ ADC（1）/ DMA1・DMA2（16/16）/ BDMA予備 / EXTI（9）の所有権・DMAMUX1 ID 割当表 |
| `scripts/test_candidate_d_resource_audit.py` | 73ピン一意性、LQFP100/144物理ピン、9 EXTI非重複、16 DMA非重複、TIM8フリー、O-26、HOLD状態の自動検査 |

---

## 3. 使用した固定一次資料

- **ST 公式 pin data（`STMicroelectronics/STM32_open_pin_data` commit `45c04599e2e0a788c5ed9b6218dc5a28a36041f7`）**
  - `mcu/STM32H743VITx.xml`（blob `a138c2cb6a35ac1c879ac0770d7ea170588fefe2`）
  - `mcu/STM32H743ZITx.xml`（blob `7e1473ffb767fd37d81d4219269b85f1096df62c`）
  - `mcu/IP/GPIO-STM32H747_gpio_v1_0_Modes.xml`（blob `9b232549b3349e8720b398b67895776805c474c0`）
- **PX4 / NuttX 固定版（`PX4/NuttX` commit `886acbbdb4f061e5c0ce1a76afbcfa7cb7df9849`）**
  - `arch/arm/src/stm32h7/hardware/stm32h7x3xx_dmamux.h`（DMAMUX1 要求 ID 照合）
- **ST データシート / リファレンスマニュアル**: DS12110 Rev 11、RM0433 Rev 9 Table 124

---

## 4. 未解決・次工程への引き継ぎ（本レビューでは未完了）

- **C-06（D-Cache / MPU / SRAM配置）**: DMA1/2 バッファの D2 SRAM（非キャッシュ領域または明示的キャッシュ無効化）設計と、PX4 / ArduPilot / Betaflight 各FWでの実ビルド検証は `CP13-04` で実施する。
- **C-07（NVIC 割込み優先度・最悪遅延）**: EXTI ライン衝突は解消したが、各FWでの NVIC 優先度設定と実時間ジッタ計測は未実施（G3）。
- **C-08（USB VBUS 二重検知 `PA9` / `PD2`・H-11）**: USB OTG VBUS 分圧/ESD と PD コントローラ VBUS 検知の電気回路整合は `CP13-02` / `CP13-03` で確認する。
- **O-26 2台DCU運用の電気回路**: `FDCAN2`・`UART7`・`EXT_INTERLOCK_OUT/IN` の端子確保は完了したが、2台接続時の電源逆流防止・安全ラッチ連動回路は `CP13-02` で設計・比較する。

## 5. 再現コマンド

```sh
python3 firmware/dcu/h743-candidate-d-review/scripts/test_candidate_d_resource_audit.py
python3 scripts/validate_repository.py
```
