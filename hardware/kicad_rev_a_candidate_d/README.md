# DroneCore Universal Rev A（候補D）KiCad 8 参考設計パッケージ（REV-A-03）

**REVIEW ONLY — 製造・通電・飛行禁止（HOLD）。**
本パッケージは [ADR-014](../../docs/adr/ADR-014-mainline-baseline-100p-drv8329-microsd-130-150usd.md)（O-28〜O-30）、[設計要件定義書 v0.2](../../docs/DroneCore_Universal_設計要件定義書_v0.2.md)、および [Rev A 詳細仕様パッケージ](../rev_a_candidate_d_spec/README.md) に基づく **AI参考回路図・6層 2oz PCB参考配置案** です。[HUMAN_REDESIGN.md](../../docs/HUMAN_REDESIGN.md)（O-06）に従い、人間が一次資料からゼロベース再設計・事前レビュー（`REV-A-04`）を行うための参考資料であり、最終製造の正本ではありません。製造出力（Gerber / Drill / BOM / CPL）は生成していません。

> 既存の旧版資料（`hardware/kicad_v0.3_review/`、`hardware/kicad_reconstructed_v0.3/`）は保全しており、一切変更していません。

---

## 1. ファイル構成
- プロジェクト定義: [DroneCore_Universal_RevA.kicad_pro](DroneCore_Universal_RevA.kicad_pro)（6層 2oz DRCルール設定）
- 階層回路図（計5シート・150部品）:
  - [DroneCore_Universal_RevA.kicad_sch](DroneCore_Universal_RevA.kicad_sch) — ルート階層シート
  - [01_FC_STM32H743_Sensors_SD.kicad_sch](01_FC_STM32H743_Sensors_SD.kicad_sch) — `STM32H743VIT6`（LQFP100、ST公式 `STM32H743VITx.xml` 準拠の全100ピン: 使用76 / 予備6 `no_connect` / 電源・制御18）、`ICM-42688-P`×2、`BMP390`、4-bit microSD（`SDMMC1`）、`ESP32-C5-WROOM-1-N4`、`TCAN332G`×2、`JST-GH`×9、`SWD-FC`
  - [02_ESC_4x_G071_DRV8329.kicad_sch](02_ESC_4x_G071_DRV8329.kicad_sch) — `STM32G071G8U6`×4、`TI DRV8329`×4、`BSC028N06NS`×24、相シャント×4、`MR30PW-M`×4、`JP_ESC1..4`（`ISO-01A..D`）、`SWD-ESC1..4`
  - [03_Power_Safety_DualDCU.kicad_sch](03_Power_Safety_DualDCU.kicad_sch) — `XT60PW-M`、`0.5mΩ` メインシャント＋`INA180`、`LM76003`（5V）、`TPS62827`（3.3V）、`TPS7A2033`（IMU LDO）、`LM74700-Q1`/`TPS2121` OR-ing、独立ハードウェア安全回路（`TPS3813K33DBVR` WDT ＋ `SN74LVC1G08`/`2G08`/`1G04` → `R_ISO_DRVOFF` → `DRVOFF_BUS` プルアップフェイルセーフ）、`ISO-03..10`、オシロ用テストポイント `TP1..TP18`
  - [04_USBC_PD_Charger_BMS.kicad_sch](04_USBC_PD_Charger_BMS.kicad_sch) — `USB-C` 16ピン、H-11 `PA9` 5V耐圧分圧＋3.3Vクランプ、`TPS25730A`、`BQ25756E`、`BQ76942`、`JST-XH` 6Sバランス、`JP_CHG`（`ISO-02`）
- 6層 2oz 95×65 mm 参考PCB:
  - [DroneCore_Universal_RevA.kicad_pcb](DroneCore_Universal_RevA.kicad_pcb) — `Edge.Cuts` 95×65 mm、6層 2oz（`F.Cu`/`In1.Cu` GNDプレーン/`In2.Cu`/`In3.Cu`/`In4.Cu` `VBAT_MAIN`+`3V3_FC`分割プレーン/`B.Cu`）、M3取付穴×8（内側30.5×30.5mm＋外側4隅）、`ESP32-C5` アンテナ銅箔キープアウト、4ゾーン配置、裏面5-MCU SWDポゴパッド集約
  - [PCB_PLACEMENT_RevA.csv](PCB_PLACEMENT_RevA.csv) — 全150部品の配置座標・実装面・ゾーン・フットプリント台帳
- ローカルシンボル／フットプリントライブラリ:
  - [DCU_RevA.kicad_sym](DCU_RevA.kicad_sym) / [sym-lib-table](sym-lib-table) / `DCU_RevA.pretty/`（49フットプリント） / [fp-lib-table](fp-lib-table)
- 生成・検証スクリプト:
  - [scripts/generate_rev_a_kicad.py](scripts/generate_rev_a_kicad.py) / [scripts/generate_rev_a_pcb.py](scripts/generate_rev_a_pcb.py) / [scripts/test_rev_a_03_kicad.py](scripts/test_rev_a_03_kicad.py)

---

## 2. KiCad 8.0.9 CLI 実測 ERC / DRC 検証結果
実行環境: `kicad-cli 8.0.9`（Ubuntu 24.04）

| 検証項目 | 実行コマンド | 結果 | ログ |
|---|---|---|---|
| **回路図 ERC** | `kicad-cli sch erc --format json --severity-all --exit-code-violations` | **0 Errors / 0 Warnings（全5シート）** | [erc_report.json](verification/erc_report.json) / [erc_report.txt](verification/erc_report.txt) |
| **PCB DRC（配置・クリアランス・外形・キープアウト）** | `kicad-cli pcb drc --format json --severity-all` | **0 Violations（0 Errors / 0 Warnings）** | [drc_report.json](verification/drc_report.json) / [drc_report.txt](verification/drc_report.txt) |
| **ネットリスト抽出** | `kicad-cli sch export netlist` | **150部品・210ネット抽出完了** | [DroneCore_Universal_RevA.net](verification/DroneCore_Universal_RevA.net) |

### 残課題・`REV-A-04` 人間レビュー必須事項
1. **未配線ネット（`unconnected_items = 451`）**: 本PCBは4ゾーン配置・6層2ozスタックアップ・プレーン定義・アンテナキープアウトまでを **DRC違反ゼロ** で構成した参考配置であり、大電流ESCバス・USB/CAN差動ペア・高周波RF・安全遮断配線の最終引き回しは **`REV-A-04` の人間対話配線／ゼロベース再設計** で確定する前提です。
2. **正式メーカーフットプリント照合**: `DCU_RevA.pretty` の参考ランドパターンは各ICの公式データシート推奨ランド（サーマルパッド・ビアアレイ含む）と人間が照合する必要があります。
3. **ゲート・HOLD状態**: ERC/DRC違反ゼロは静的・幾何検証のみであり、`G1`〜`G8` は全て未合格、**製造・通電・飛行は `HOLD`** です。
