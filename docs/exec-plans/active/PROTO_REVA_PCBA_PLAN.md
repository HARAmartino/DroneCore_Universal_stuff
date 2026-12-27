# ExecPlan — 試作プロトタイプ Rev A（PCBサービス PCBA・段階通電）計画 v0.1

作成: 2026-12-27 / 根拠: [ADR-014](../../adr/ADR-014-mainline-baseline-100p-drv8329-microsd-130-150usd.md)（O-28〜29）、[OWNER_DECISIONS.md](../../OWNER_DECISIONS.md)（O-30）、[CP-13計画](CP13_CANDIDATE_D_INTEGRATED_DESIGN.md)。
状態: in_progress（2026-12-27 `REV-A-01`〜`REV-A-03.5` 完了、`REV-A-04` 人間レビュー・KiCad対話配線・試作製造承認待ち）。**REVIEW ONLY — G1〜G8 未合格、製造・通電・飛行 HOLD。製造発注・通電・飛行は各ゲートでの人間レビューおよび承認が必須（O-04/O-06）。**

## 1. 方針（O-30 / 案A）
- **1回目試作（Rev A）から1枚統合基板（候補D：`STM32H743VIT6` LQFP100 ＋ `STM32G071`×4 ＋ `TI DRV8329`×4 ＋ 4-bit microSD ＋ USB-C PD 60W充電/BMS ＋ 独立ハードウェア安全遮断 ＋ O-26/O-27余地）として設計し、PCBサービス（JLCPCB 等）で最小ロット（裸PCB 5枚 / PCBA 2〜5枚）を試作する。**
- **1枚統合での安全デバッグ必須条件（Bring-up保護）**:
  1. **ブロック分離用 0Ω抵抗／ジャンパ**: 「FCロジック（3.3V/5V）」「USB-C PD充電・BMS」「ESC 4系統パワー段（VBAT）」を物理的に切り離して単独通電できる構成を回路図に必ず組み込む。
  2. **5MCU SWD テストパッド**: `H743`×1＋`G071`×4 の `SWDIO`/`SWCLK`/`NRST`/`GND` を基板片面に集約配置する。
  3. **主要安全・電源テストポイント**: `SAFE_PERMIT`, `DRVOFF`, `ESC_FAULT_OR_N`, `ARM_REQ`, `SAFETY_HEARTBEAT`, `HW_CHG_ACTIVE`, `VBAT`, `5V`, `3V3`, `PA9_VBUS_DIV` にオシロ測定用パッドを配置する。
  4. **PCBA 実装適合**: PCBAサービスで実装可能な標準部品（Basic/Extended）を優先し、大電流コネクター（XT60・モーターコネクター等）は実装可否に応じて手はんだ後付けを明示する。

## 2. 作業ステップ（優先順）

| ID | フェーズ | 作業内容 | 担当・承認境界 | 完了条件（技術合格とは別） |
|---|---|---|---|---|
| `REV-A-01` | 要件確定 | **設計要件定義書 v0.2 の統合・確定**: [v0.2草案](../../DroneCore_Universal_設計要件定義書_v0.2_DRAFT.md) に O-22〜O-30・ADR-013/014・CP-13結果を統合し、オーナー確認を経て正式要件 v0.2 を確定する。 | AI作成 → **オーナー承認** | v0.2 正式文書、旧v0.1保全、`validate_repository.py` 合格 |
| `REV-A-02` | 部品・詳細回路仕様 | **Rev A 詳細ブロック仕様・PCBA適合BOM確定**: 60V MOSFET・シャント・独立WDT・理想ダイオードOR・PD/充電/BMS周辺・ロック式コネクターの具体品番（JLCPCB等実装可否含む）、0Ω分離マップ、テストポイント台帳を作成。 | AI作成 → 人間レビュー | PCBA適合BOM候補、0Ω分離・TP台帳、一次資料出典 |
| `REV-A-03` | KiCad設計 | **KiCad 参考回路図・実フットプリント・6層2oz PCBレイアウト**: 候補D基準の電気回路図とPCB（長方形外形含む）を作成し、KiCad CLI で **ERC / DRC エラーゼロ** を確認する（O-06に基づきAI参考案として明記）。 | AI/人間協調（製造出力禁止） | KiCadプロジェクト、ERC/DRC 0エラーログ、3D/配置レビュー資料 |
| `REV-A-04` | 製造前ゲート | **製造前人間レビュー・試作製造承認**: 電源・安全回路（`SAFE_PERMIT -> DRVOFF`、`CHG-004`、`PA9` 5V分圧）の人間ゼロベース検証、ガーバー/BOM/CPL目視確認を行い、**試作 Rev A のみ製造許可**を判断（量産・飛行HOLD維持）。 | **人間レビュー・オーナー承認必須** | 人間レビュー記録、試作製造承認サインオフ |
| `REV-A-05` | 試作発注 | **PCBサービス最小ロット発注（裸PCB 5枚 / PCBA 2〜5枚）**: 承認済みガーバー/BOM/CPLで人間が発注を実行。後付け大電流コネクター・検証治具（電流制限電源・オシロ・ST-Link）を準備。 | **人間が発注実行** | 発注記録・受領確認・外観/ショート検査記録 |
| `REV-A-06` | 段階通電・G1〜G8 | **段階的通電（Bring-up Stage 1〜4）とゲート検証**:<br>・Stage 1: 電流制限電源で3.3V/5Vのみ → 5MCU SWD認識・書込 → IMU/microSD/USB/無線/CAN疎通（G1/G3）<br>・Stage 2: 独立安全遮断無負荷確認（`DRVOFF` ≤ 2.2 µs / `<40 µs`、G8前提）<br>・Stage 3: プロペラなし 1ESC→4ESC 低電流回転・OCP・波形確認（G2/G8）<br>・Stage 4: PD充電/BMS単体試験（G4）→ X500 v2 熱/推力ベンチ試験（G5/G6/G7）→ 実機飛行審査（人間承認） | **各Stage人間承認・安全監視下** | 各Stage実測ログ、G1〜G8証跡（未合格ゲートを合格にしない） |

## 3. 進捗ログ
- **2026-12-27 `REV-A-01`（オーナー承認済み）**: [設計要件定義書 v0.2](../../DroneCore_Universal_設計要件定義書_v0.2.md) を作成し、オーナー承認を取得（Rev A 試作設計の正式基準、G1〜G8未合格・HOLD維持）。
- **2026-12-27 `REV-A-02`（完了）**: [Rev A 詳細仕様パッケージ](../../../hardware/rev_a_candidate_d_spec/README.md)（22ブロックPCBA適合BOM候補CSV・13系統0Ω分離マップCSV・23箇所TP/5MCU SWDパッドCSV・95×65mm 6層2oz外形＆4段階Bring-up JSON・5自動検査）を作成。`BSC028N06NS`（60V 2.8mΩ）・`TPS3813K33`（3.3VウィンドウWDT）・`TCAN332G`（3.3V CAN FD）・`MR30`/`XT60PW-M`/`JST-GH` を一次資料で固定。
- **2026-12-27 `REV-A-03`（完了・参考配置＆実測ERC/DRC 0違反）**: [Rev A KiCad 8 参考設計パッケージ](../../../hardware/kicad_rev_a_candidate_d/README.md)（ルート＋4階層回路図・150部品・ST公式100ピン準拠・95×65mm 6層2oz PCB・M3穴×8・`ESP32-C5`アンテナキープアウト・`In1.Cu` GND/`In4.Cu`電源プレーン・13系統0Ω分離・18 TP＋裏面5-MCU SWD）を作成。`kicad-cli 8.0.9` にて **ERC 0 Errors / 0 Warnings**、**PCB DRC 0 Violations（0 Errors / 0 Warnings）** を実測確認（銅箔パターン引き回しは人間対話配線用として未配線 `451 unconnected_items`、製造出力ゼロ・HOLD維持）。
- **2026-12-27 `REV-A-03.5`（完了・再利用シミュレーション基盤＆ngspice実測）**: [手法調査](../../research/HARDWARE_SIMULATION_METHODOLOGY.md) および PCBUnit型再利用ハーネス [dcu_sim_harness](../../../hardware/simulation/dcu_sim_harness/README.md) を構築し、`ngspice-42` 9回路36ラン＋95×65mm 2D熱PDE＋SI/IPC-2152＋ARM Cortex-M7/QEMU/RTA＋G7通信模擬を実行（[G1〜G8統合マトリクス](../../../hardware/simulation/dcu_sim_harness/verification/G1_G8_SIMULATION_MATRIX_REV_A.md)、`VIOLATED` 0件）。
- **2026-12-27 `REV-A-04` 準備資料整備（人間レビュー・承認待ち）**: [REV-A-04 人間レビュー＆対話配線チェックリスト](../../REV_A_04_HUMAN_REVIEW_AND_ROUTING_CHECKLIST.md) および並行タスク [O-09 ライセンス・公開準備パッケージ](../../O09_LICENSE_AND_RELEASE_READINESS.md) を作成。人間によるゼロベース確認・KiCad対話配線・試作Rev A製造承認サインオフ待ち（HOLD維持）。

## 4. 安全・保全・取消
- 本計画の追加は製造・通電・飛行の承認ではない。`project/validation_gates.json` の G1〜G8 `not_passed` および `HOLD` を維持する。
- O-06 に基づき、Rev A 試作で得た実測・不具合知見は最終量産版の人間ゼロベース再設計へフィードバックする。
- 取消は本計画ファイルの通常 `git revert` で行う。
