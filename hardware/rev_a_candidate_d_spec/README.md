# REV-A-02 試作プロトタイプ Rev A 詳細ブロック仕様・PCBA適合BOM・0Ω分離マップ・テストポイント台帳

**REVIEW ONLY — 製造・通電・飛行は HOLD。G1〜G8 は未合格。本仕様は `REV-A-03`（KiCad設計）および `REV-A-04`（人間レビュー）への入力資料である。**

2026-12-27 / 根拠: [設計要件定義書 v0.2](../../docs/DroneCore_Universal_設計要件定義書_v0.2.md)（オーナー承認済み）、[ADR-014](../../docs/adr/ADR-014-mainline-baseline-100p-drv8329-microsd-130-150usd.md)（O-28〜29）、[Rev A 試作計画](../../docs/exec-plans/active/PROTO_REVA_PCBA_PLAN.md)（O-30 / 案A）。

---

## 1. Rev A（1枚統合プロトタイプ）の物理・PCBA 設計方針

- **外形候補**: **95 × 65 mm（長方形、6,175 mm²、O-02）**、**6層 2 oz（外層/内層）FR4 TG170・ENIG仕上げ**（QFN/LGA実装性＋48A連続/80Aバースト対応）。
- **4ゾーン分離レイアウト**:
  1. **後部大電流ゾーン**: `XT60PW-M` ＋ `MR30`×4 ＋ `BSC028N06NS`×24 ＋ `DRV8329`×4 ＋ 0.5mΩ主シャント（最短・太幅リターン）。
  2. **側部充電ゾーン**: USB-C PD 60W（`TPS25730A` + `BQ25756E` + `BQ76942` + JST-XH バランス端子）の放熱プレーン。
  3. **中央低ノイズFCゾーン**: `STM32H743VIT6`（LQFP100）＋ `STM32G071`×4 ＋ 冗長IMU（基板重心近傍）＋ `BMP390` ＋ 4-bit microSD ＋ `TPS3813K33` 独立安全回路。
  4. **端部RFゾーン**: `ESP32-C5-WROOM-1-N4`（アンテナ直下の銅箔禁止領域を確保）。
- **PCBA 発注仕分け（最小ロット 裸PCB 5枚 / PCBA 2〜5枚）**:
  - SMT 部品（MCU・ドライバ・MOSFET・センサー・JST-GH・microSD・USB-C）は PCBA 一括実装。
  - 大電流 THT コネクター（`XT60PW-M`・`MR30`×4・任意テストヘッダ）は手はんだ後付けとして扱い、PCBA 追加手実装コストと納期遅延を抑える。

---

## 2. 主要確定候補部品（`pcba_bom_candidates_rev_a.csv`、全22ブロック）

- **FC / ESC / ゲートドライバ**: `STM32H743VIT6`（LQFP100）＋ `STM32G071G8U6`×4 ＋ `TI DRV8329`×4（`DRVOFF` ≤ 2.2 µs）
- **60V パワーMOSFET（×24）**: **Infineon `BSC028N06NS`**（60V, $R_{DS(\text{on})}$ max 2.8 mΩ @25°C / 約4.0 mΩ @100°C, $Q_G=37\text{ nC}$, TDSON-8 5×6mm）。`CP13-03` の 4.5 mΩ 仮定より低損失で余裕あり。代替：`BSC016N06NS`（1.6 mΩ）。
- **独立ハードウェア安全**: **TI `TPS3813K33DBVR`**（3.3V ウィンドウWDT, SOT-23-6）＋ `SN74LVC1G08`/`2G08`/`1G04` による純ハードウェア `SAFE_PERMIT -> DRVOFF` 回路。
- **電源・逆流防止**: `LM76003`（60V→5V 3.5A）＋ `TPS62827`（5V→3.3V 4A）＋ `LM74700-Q1` / `TPS2121`（理想ダイオード逆流防止・O-26 2台DCU対応）＋ IMU専用低ノイズLDO。
- **通信・センサー・ログ**: `ICM-42688-P`×2、`BMP390`、`ESP32-C5-WROOM-1-N4`、`TCAN332G`×2（3.3V CAN FD）、4-bit Push-Push microSD、`JST-GH` ロック式コネクター群、`XT60PW-M`、`MR30`×4。

---

## 3. 1枚統合基板での安全デバッグ設計（案A の要）

1. **0Ω抵抗／ジャンパによる13系統のブロック分離（`zero_ohm_isolation_map.csv`）**:
   - `ISO-01A〜D`: ESC 1〜4 の `VBAT` を個別に切り離し可能（Stage 1〜2 は全OPEN、Stage 3 で 1基ずつ段階投入）。
   - `ISO-02`: 充電/BMS の `VBAT` を切り離し可能（Stage 4 まで分離）。
   - `ISO-03〜07`: 5V・3.3V FC・3.3V ESC MCU・3.3V ESP・3.3V IMU を個別に切り離し、電流制限電源での単体検証が可能。
   - `ISO-08〜10`: `DRVOFF` 切り離し、`EXT_INTERLOCK_IN` モード切替（Pos A 地上連動 / Pos B 飛行分離）、`CHG-004` 故障注入テスト用ジャンパ。
2. **23箇所のテストポイント＋5MCU SWDパッド（`test_points_and_swd_pads.csv`）**:
   - `TP-01`〜`TP-18`（全電源レール、`PA9_VBUS_DIV`、`SAFE_PERMIT`、`DRVOFF_BUS`、`HW_WDT_OK`、`HW_CHG_ACTIVE`、`ESC_FAULT_OR_N`、`ESC1_DSHOT`、`ESC1_PHASE_A`、スターGND）をオシロ測定しやすい位置へ配置。
   - `SWD-FC` ＋ `SWD-ESC1〜4` の 5MCU 分の 1.27mm ポゴピンパッドを底面片面に集約。

---

## 4. 成果物と自動検査
- `pcba_bom_candidates_rev_a.csv` / `zero_ohm_isolation_map.csv` / `test_points_and_swd_pads.csv` / `rev_a_mechanical_and_bringup_spec.json`
- 検査: `python3 hardware/rev_a_candidate_d_spec/scripts/test_rev_a_02_spec.py`
- **次工程**: `REV-A-03`（KiCad 参考回路図・実フットプリント・6層2oz PCBレイアウト作成、ERC/DRC 0エラー確認）。
