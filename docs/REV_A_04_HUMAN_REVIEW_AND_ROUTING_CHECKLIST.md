# REV-A-04 製造前人間レビュー・KiCad 対話配線・試作製造承認チェックリスト

作成: 2026-12-27 / 根拠: [PROTO_REVA_PCBA_PLAN.md](exec-plans/active/PROTO_REVA_PCBA_PLAN.md)（O-30）、[HUMAN_REDESIGN.md](HUMAN_REDESIGN.md)（O-06）、[SAFETY.md](SAFETY.md)
対象設計: [hardware/kicad_rev_a_candidate_d/](../hardware/kicad_rev_a_candidate_d/README.md)（Rev A 候補D）
状態: **REVIEW ONLY — 製造・通電・飛行 `HOLD`。本チェックリストの全項目を人間が確認・サインオフするまで製造出力（Gerber / Drill / CPL）の生成および発注を禁止する。**

---

## 0. 本レビューの位置づけ（O-06 人間ゼロベース再設計境界）
- `REV-A-03`（KiCad 8 参考回路図・参考PCB）および `REV-A-03.5`（`dcu_sim_harness` G1〜G8 事前シミュレーション）は **AI による参考案・事前検証資料** である。
- 本ゲート `REV-A-04` の目的は、人間エンジニアが一次資料（ST / TI / Infineon / Bosch / TDK / Espressif 公式データシート）に基づき安全・電源・フットプリントをゼロベース確認し、KiCad 上で最終対話配線を完了させたうえで、**「試作プロトタイプ Rev A（裸PCB 5枚 / PCBA 2〜5枚）のみの製造許可」**を判断することにある（量産・通電・飛行の `HOLD` は維持）。

---

## 1. 電気回路・安全クリティカル回路のゼロベース確認

| # | 確認対象 | 参照資料・実測根拠 | 人間確認ポイント | 確認 |
|---|---|---|---|---|
| **1-1** | **独立ハードウェア安全遮断**<br>(`SAF-001..003`) | [Sheet 03](../hardware/kicad_rev_a_candidate_d/03_Power_Safety_DualDCU.kicad_sch) / `SIM-02` (`2.21 µs`) | ・`TPS3813K33DBVR` (`U10`) の WDI・タイムアウト設定抵抗/コンデンサ値が公式データシート通りか<br>・`R_DRVOFF_PU` (10kΩ) によりリセット時・FC未起動時・`R_ISO_DRVOFF` 開放時に `DRVOFF_BUS` が確実に HIGH（全4基 `DRV8329` Hi-Z）になるか<br>・`ARM_REQ` (`PE10`) に外部プルダウン `R_ARM_PD` (10kΩ) があるか | [ ] |
| **1-2** | **充電中駆動禁止**<br>(`CHG-004`) | [Sheet 03/04](../hardware/kicad_rev_a_candidate_d/04_USBC_PD_Charger_BMS.kicad_sch) / `SIM-05` (`2.22 µs`) | ・`TPS25730A` (`U13`) の `HW_CHG_ACTIVE` が `JP_CHG_INHIBIT` → `U26B` (`SN74LVC1G04`) → `U12` AND ゲートへ接続され、FCがアーム状態でもハードウェア単独で `DRVOFF_BUS=HIGH` に落とせるか | [ ] |
| **1-3** | **H-11 `PA9` 20V PD 保護**<br>(`CHG-001`) | [Sheet 04](../hardware/kicad_rev_a_candidate_d/04_USBC_PD_Charger_BMS.kicad_sch) / `SIM-01` (`3.15 V`, 誤差帯 `<= 3.47 V`) | ・USB-C PD 20V 契約時に `R_VBUS1` (51kΩ) / `R_VBUS2` (10kΩ)＋`D_VBUS` (3.3V ツェナー) で `PA9` が常に `<= 3.6 V` に収まるか<br>・`USB_VBUS_PRESENT` (`PA15`) と `SDMMC1_CMD` (`PD2`) の分離が維持されているか | [ ] |
| **1-4** | **O-26 2台DCU・5V OR-ing**<br>(`PWR-002` / `O-26`) | [Sheet 03](../hardware/kicad_rev_a_candidate_d/03_Power_Safety_DualDCU.kicad_sch) / `SIM-03`・`SIM-06` | ・`LM74700-Q1` (`U18A`) / `TPS2121` (`U18B`) の逆流阻止方向と外部MOSFET（必要な場合）がデータシート通りか<br>・`JP_DUAL_MODE` (`ISO-09`) の Pos A（地上E-STOP連動）／Pos B（飛行中独立通知）のピン配置に誤りがないか | [ ] |
| **1-5** | **BQ25756E / BQ76942 充電・BMS周辺**<br>(`CHG-002..003`) | [Sheet 04](../hardware/kicad_rev_a_candidate_d/04_USBC_PD_Charger_BMS.kicad_sch) / `SIM-08` (`NOT_YET_KNOWN`) | ・`BQ25756E` の4スイッチ昇降圧外付けMOSFET 4個・ゲート駆動・インダクタ・補償RCを TI 公式リファレンス（PMP41100 等）から補完したか<br>・`BQ76942` のセルバランス抵抗・RCフィルタ・保護FET・断線検知パルス幅（>5 ms）を確認したか | [ ] |
| **1-6** | **STM32H743VIT6 全100ピン & 電源** | [Sheet 01](../hardware/kicad_rev_a_candidate_d/01_FC_STM32H743_Sensors_SD.kicad_sch) / [pinout CSV](../firmware/dcu/h743-candidate-d-review/pinout_candidate_d_100p_144p.csv) | ・`VCAP1` (Pin 48) / `VCAP2` (Pin 73) の 2.2 µF 低ESRキャパシタ、`VDD`/`VDDA`/`VREF+` デカップリング、`BOOT0`/`BOOT1` プルダウン、`Y1`/`Y2` 負荷容量を確認したか | [ ] |

---

## 2. 公式メーカーフットプリント照合 & PCBA 実装仕分け

| # | 確認項目 | 対象部品 | 確認 |
|---|---|---|---|
| **2-1** | **パワー／QFN 公式推奨ランド置換** | `DRV8329` (36-WQFN)、`BSC028N06NS` (PG-TDSON-8 ×24)、`LM76003` (WQFN-30)、`BQ25756E` (VQFN-36)、`TPS25730A` (VQFN-32)、`STM32G071` (UFQFPN-28 ×4)、`TPS62827` (VSON-6) — サーマルパッド寸法・ペースト分割率（50〜70%）・サーマルビアアレイ（Φ0.3mm テント/プラグイン）を各社公式データシートと照合 | [ ] |
| **2-2** | **PCBA 実装 vs 手はんだ後付け（THT）** | [pcba_bom_candidates_rev_a.csv](../hardware/rev_a_candidate_d_spec/pcba_bom_candidates_rev_a.csv) に従い、`XT60PW-M`・`MR30PW-M`×4・`JP_DUAL_MODE`・`JP_CHG_INHIBIT` を **DNP（後付けTHT）** としてBOM/CPLから除外したか | [ ] |
| **2-3** | **Bring-up 用 0Ω分離の初期状態** | [zero_ohm_isolation_map.csv](../hardware/rev_a_candidate_d_spec/zero_ohm_isolation_map.csv) に従い、**`ISO-01A..D` (`JP_ESC1..4`) と `ISO-02` (`JP_CHG`) を工場出荷時 OPEN（未実装）** に設定したか（Stage 1 ロジック単独通電保護） | [ ] |
| **2-4** | **5-MCU 裏面 SWD パッド & TP 配置** | `SWD-FC` / `SWD-ESC1..4` が裏面でポゴピン治具またはプローブでアクセス可能か、`TP-01..TP-18` がシルク印字付きで露出しているか | [ ] |

---

## 3. KiCad 対話配線ガイド（`REV-A-03.5` シミュレーション知見反映）

[G1_G8_SIMULATION_MATRIX_REV_A.md](../hardware/simulation/dcu_sim_harness/verification/G1_G8_SIMULATION_MATRIX_REV_A.md) で得られた数値条件を、対話配線時の設計ルールとして適用する。

| 優先順 | ネット群 | 配線ルール（Rev A 6層 2oz `FR4 TG170`, `h=0.18 mm`） | 確認 |
|---|---|---|---|
| **1** | **大電流 `VBAT_MAIN` / `GND` リターン** | **IPC-2152 必須対応**: 48A連続（ΔT=30°C）には内層2oz単層で `41.8 mm` 必要（`In4.Cu` 幅は `21.0 mm`）。必ず **`In4.Cu`（21 mm）＋ `F.Cu`/`B.Cu` 表層2oz銅箔（必要 `16.1 mm` 相当）の多層並列＋大電流ビアアレイ**で配線する。`In1.Cu` は全面ソリッド `GND` プレーンを維持。 | [ ] |
| **2** | **4×ESC 相線・シャント・ゲート駆動** | ・相線（`ESCx_PHASE_A/B/C`）: 表層 2oz **`>= 4.8 mm`** 相当の短距離ベタ配線<br>・`R_SH1..4` および `R_SH_MAIN`: 4端子ケルビンセンス配線（大電流経路から独立）<br>・`GHx`/`GLx` ゲート配線: 電源ループと分離し最小ループ面積 | [ ] |
| **3** | **制御インピーダンス（`SI-01..03`）** | ・**USB 2.0 (`USB_OTG_FS_DP/DM`, 90 Ω差動)**: **`W=0.23 mm / S=0.18 mm`**（公称 `87.3 Ω`、等長 `<= 0.5 mm`）<br>・**SDMMC1 4-bit (`PC8..12, PD2`, 50 Ω単端)**: **`W=0.26 mm`**（公称 `50.6 Ω`、等長 `<= 2.0 mm`）<br>・**FDCAN1/2 (120 Ω差動)**: **`W=0.13 mm / S=0.30 mm`**（公称 `119.5 Ω`） | [ ] |
| **4** | **RF キープアウト & 静音アナログ** | ・`ESP32-C5` アンテナ直下（`X=85.5..94.5, Y=7.5..35.5 mm`）は全6層銅箔・ビア禁止<br>・`3V3_IMU` (`U27` → `U19`/`U20`) と `SPI1`/`SPI4` を大電流スイッチング領域から隔離 | [ ] |
| **5** | **最終 KiCad CLI 検証** | 対話配線完了後に `kicad-cli sch erc --severity-all` および `kicad-cli pcb drc --severity-all` を実行し、**Errors = 0 / Warnings = 0 / Unconnected items = 0** のログを保存 | [ ] |

---

## 4. `REV-A-05` 発注・`REV-A-06` ベンチ試験前の準備物チェック
- [ ] **電流制限付き安定化電源**（Stage 1: 5V / 0.5A 制限、Stage 3: 14.8V / 3A 制限）
- [ ] **オシロスコープ**（`TP-07/08` `DRVOFF` `< 40 µs`、`TP-15` BDShot、`TP-16` 相波形）
- [ ] **ST-Link V2/V3**（5-MCU `SWD-FC`, `SWD-ESC1..4` 書込用）
- [ ] **送風ファン & 赤外線サーモカメラ**（`THM-01/02` により無風ベンチで 125〜142°C 到達が判明したため、Stage 4 高負荷試験では送風＋温度監視を必須とする）
- [ ] **4S セル模擬器（または保護付きテストパック）**（Stage 4 `BQ76942` `SIM-08` 断線検知試験用）

---

## 5. 試作プロトタイプ Rev A 限定 製造承認サインオフ（人間記入）
> 本承認は **試作 Rev A（最小ロット：裸PCB 5枚 / PCBA 2〜5枚）の製造発注のみ** を許可するものであり、**量産・無監視通電・実機飛行の承認ではない**（`G1`〜`G8` 実機検証および別途承認が必要）。

- レビュー実施者（人間）: `____________________` / 実施日: `____-__-__`
- 最終配線後 ERC / DRC 結果: `Errors=___ / Warnings=___ / Unconnected=___`
- オーナー承認（試作 Rev A 製造のみ）: `____________________` / 承認日: `____-__-__`
