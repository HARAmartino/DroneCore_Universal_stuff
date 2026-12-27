# ExecPlan — CP-13 候補D基準の統合設計・検証計画 v0.1

作成: 2026-12-26 / 根拠: [ADR-013](../../adr/ADR-013-architecture-d-x500-pricing-gpl.md)（O-22〜O-26）、[R-001統合比較](../../research/agent_studies/R-001/COMPARISON.md)
状態: completed（2026-12-26 `CP13-01`〜`CP13-05` 完了 → `ADR-014` および `PROTO_REVA_PCBA_PLAN.md` へ引継ぎ済み）。**REVIEW ONLY — G1〜G8 未合格、製造・通電・飛行 HOLD、最終は人間によるゼロベース再設計（O-06）。**

## 1. 目的とスコープ
オーナー決定（O-22〜O-26）を受け、**候補D（同一1枚PCB上の FC `STM32H743` ＋ 独立ESC MCU×4、内部 DShot / Bidirectional DShot 境界 ＋ 共通外部ハードウェア安全遮断）** を第一比較基準として、人間の独立再設計および G1〜G8 検証へ接続するための技術根拠・ピン/資源表・安全回路比較・3FW/AM32ビルド・100〜150 USD原価評価を体系的に揃える。

- **対象要件**: `SYS-001〜004`, `FC-001/005`, `ESC-001〜006`, `PWR-001〜003`, `CHG-001〜007`, `SNS-001〜004`, `NET-001〜005`, `NFR-001〜006`, `SAF-001〜008`、および `O-01〜27`。
- **派生型への配慮（O-19/20/24/27）**: 将来の低価格版（30 USD級）・1S/2Sマイクロ機版・クアッド特化型を作りやすくするため、各ブロックを「全派生共通コア層（FC・内部DShot×4・1st IMU・USB・RC・基本安全）」と「差し替え／間引き（DNP）可能層（パワー段電圧電流クラス・USB-C PD充電・2nd IMU・無線・AUX×4・FDCAN2・2台連携）」に整理して設計する。
- **非対象**: 部品・回路の最終確定、実機製造・通電・飛行の承認、Privateリポジトリの公開操作、初期主力での二重冗長FC専用FW開発。

## 2. 作業項目（優先順）

| ID | 関連ゲート/DISC | 作業内容 | 完了条件（技術合格とは別） |
|---|---|---|---|
| CP13-01 | G1 / DISC-03 / O-26 | **FC資源・パッケージ適合（100ピン `H743VIT6` vs 144ピン `H743ZIT6`）**: 内部DShot×4、IMU×2、気圧計、PD/充電/BMS I2C、無線、GNSS、RC、USB、ログ、SWD、安全監視に加え、**予備AUX出力（PWM/DShot×4ch等）・FDCAN（DroneCAN）・2台連携用外部インターロック/通信I/F**が競合ゼロで収まるかを `firmware/dcu/h743-review/` の手法で一次資料（DS12110/RM0433）照合。TIM8-HRT競合の解消とDMA/IRQ割当表を作成。 | 100ピン/144ピン別の競合ゼロ割当案（または不足根拠）、DMA/IRQ/TIM所有権表、再現用検証スクリプト |
| CP13-02 | G8 / DISC-01,02 / O-26 | **ESC MCU選定比較・独立ハードウェア安全遮断・2台運用ハードウェア配慮**: `STM32G071`（AM32 GPL-3.0）を第一比較に `AT32F421`/`EFM8BB21` と供給・温度・書込性を比較。ゲートドライバ（`DRV8323H` `nSLEEP`案 vs `DRV8300D` `GVDD`遮断＋外部OCP案）の部品点数・面積・応答時間・単一故障耐性を同条件比較。あわせて **2台DCU運用時の外部安全インターロック連動および電源逆流・衝突防止** のハードウェア要件と単体コスト影響を評価。 | 比較表、安全遮断ブロック図・FMEA初版、2台連携ハードウェア要件とトレードオフ記録 |
| CP13-03 | G4,G5 / DISC-07 / O-23 | **Holybro X500 v2 基準の電力・熱・充電定格定義**: X500 v2 標準構成（4S・市販20A ESC相当）のホバリング平均〜急上昇/積載ピーク負荷プロファイルから、連続/バースト電流・測定点・気流条件・3S/4S/6S別上限を定義。3S/4S小型〜中型機（1S/2S超小型機除く）の適合範囲と、USB-C PD 60W充電・電池保護のレビュー条件を整理。 | 定格条件案、電力・損失・熱収支計算（式と前提明示）、G4/G5試験計画草案 |
| CP13-04 | G1,G3 / DISC-05 / O-25 | **3FW（PX4/ArduPilot/Betaflight）＋ AM32（GPL-3.0）固定版ビルドとDShot/BDShot DMA検証**: PX4 v1.16.0基準ビルドに続き、ArduPilot・Betaflight・AM32の公式固定版を選定し、H743 DShot/BDShot DMA構成とAM32 GPL-3.0配布要件（ソース提供・再書込み手順・5MCU書込みジグ/SWD・UARTパススルー）を整理。 | 固定版台帳、各FWのビルド再現手順/ログ、GPL-3.0配布チェックリスト |
| CP13-05 | G6 / DISC-06 / O-24 | **100〜150 USD 主力目標の同条件BOM・量産費検証**: 候補Dの部品（ESC MCU×4、ゲートドライバ×4、20Aパワー段、安全回路、コネクター、充電/電源、センサー、無線）と裸PCB・PCBA・5MCU書込み/FCT費を CP-03 形式へ統合し、100/1000枚時の製造原価と 100〜150 USD 販売価格の採算性を検証。 | 統合BOM v0.3（候補D基準）、採算性感度表、未確認費目リスト |

## 3. 進捗ログ
- **2026-12-26 `CP13-01`（完了・レビュー用静的割当）**: [候補D資源レビュー](../../../firmware/dcu/h743-candidate-d-review/README.md)（73ピン割当CSV・TIM/ADC/DMA/EXTI割当CSV・ボード定義JSON・7自動検査）を作成。ST公式 XML（`STM32H743VITx.xml`/`STM32H743ZITx.xml`/`GPIO-STM32H747_gpio_v1_0_Modes.xml`）および固定 NuttX `stm32h7x3xx_dmamux.h` と照合し、**LQFP100（`STM32H743VIT6`、82 I/O）に全73信号（DShot×4、AUX×4、FDCAN1/2、5 UART、2 IMU、2 I2C、SPI3ログ、USB、4ch ADC1、独立安全、2台連携インターロック）が競合ゼロ（予備9 I/O）で収まること**、および LQFP144（`H743ZIT6`）が100%互換上位構成（予備41 I/O）であることを確認。旧競合 C-01（`TIM8`-HRT）・C-02（`ADC3` 10ch集中）・C-04（`PA9`）を解消し、DMA1/2 16/16ストリームと9 EXTIラインを重複ゼロで候補割当した。D-Cache/MPU・NVIC優先度・実ビルド（`CP13-04`）とUSB VBUS/2台電源安全回路（`CP13-02`）は次工程。
- **2026-12-26 `CP13-02`（完了・レビュー用安全/比較設計）**: [CP13-02安全レビュー](../../../hardware/safety/cp13_02_candidate_d_safety/README.md)（ESC MCU/ゲートドライバ比較CSV・12故障モードFMEA/故障注入計画CSV・2台DCU/派生境界JSON・4自動検査）を作成。ESC MCU第一比較基準を `STM32G071`（AM32 GPL-3.0）、ゲートドライバ第一安全基準候補として **`TI DRV8329`**（4.5–60V、4×5mm、TI 1kU参考 $1.355×4=$5.42、**専用独立遮断 `DRVOFF` 最大2.2 µs**、内蔵 `VDS_OCP`/`SEN_OCP`/1×CSA/`nFAULT`）を抽出し DISC-02 を整理（`DRV8300D`＋外付安全/OCPは O-27 低価格派生候補、`DRV8323H` は旧対照）。`SAFE_PERMIT -> DRVOFF` 独立ハードウェア遮断、`CHG-004` 充電中ハードウェア禁止、`NET-004` 通信断非ハードカット、O-26 2台DCUインターロック切替＋電源逆流防止（理想ダイオードOR）、O-27 3層モジュラー境界を定義。全FMEA項目は `unverified_review_only`、G8未合格・HOLD維持。
- **2026-12-26 `CP13-03`（完了・レビュー用電力/熱/充電定格）**: [CP13-03電力・熱レビュー](../../../hardware/power/cp13_03_x500_power_thermal/README.md)（9動作点損失CSV・セル数別動作枠CSV・充電/H-11 VBUS分離JSON・4自動検査）を作成。X500 v2（4S）基準で 12A/ch連続（計48A）・20A/ch 10秒バースト（計80A、パワー段損失19.60W試算）、6Sは10A連続/16Aバーストへディレーティング（O-23）、1S–2Sは主力対象外（O-27派生枠）と明文化。H-11（`PA9` 5V分圧専用 vs `PD2` PD状態 vs `HW_CHG_ACTIVE` 独立遮断）と6層2oz PCB・XT60・20Aロック式モーターコネクター候補を整理。
- **2026-12-26 `CP13-04`（完了・3FW/AM32固定版照合・GPL-3.0配布要件）**: [CP13-04 3FW/AM32レビュー](../../../firmware/dcu/cp13_04_multi_fw_am32/README.md)（5リポジトリ固定SHA台帳CSV・3FW DShot/DMA適合CSV・GPL-3.0配布＆5MCU書込み方針JSON・4自動検査）を作成。PX4 `v1.16.0`・ArduPilot `Copter-4.6.3`・Betaflight `4.5.2`+`18e0321`・AM32 `v2.22` のコミット/ライセンスSHAを固定し、`MatekH743` の `PD12..15 TIM4`・`PC6/7 USART6 NODMA`・`DMA_NOSHARE SPI1/SPI4` と `CP13-01` の一致を確認（ARM GCC不在のため実クロスビルドは未実施）。
- **2026-12-26 `CP13-05`（完了・100〜150 USD 採算性・BOM v0.3）**: [CP13-05 BOM分析](../../research/CP13_05_CANDIDATE_D_BOM_COST_ANALYSIS.md)（`cp13_05_candidate_d_bom_v0.3.csv`・36条件販売価格感度CSV・2自動検査）を作成。1,000枚時の既知主要IC部分和は **7,498.51 JPY（約\$49.99）**、60%製造配分・150円換算で **150 USD 目標なら残余予算 6,001 JPY（\$40.01）**、**100 USD 目標なら 1,501 JPY（\$10.01）** と算出。**`CP13-01`〜`CP13-05` のAI机上設計・検証パッケージがすべて完了し、オーナー判断ゲートへ到達。**

## 4. 制約・保全・取消
- 旧 v0.1 要件原本・旧 v0.3 ピン表・旧 BOM・R-001 報告原本および `COMPARISON.md` は保全する。
- 成果物は `scripts/validate_repository.py` で静的整合を確認し、必要な固定設計成果物を `project/artifact_manifest.json` へ登録する。
- 取消は本計画および新規追加ファイルの通常 `git revert` で行い、既存履歴を破棄しない。
