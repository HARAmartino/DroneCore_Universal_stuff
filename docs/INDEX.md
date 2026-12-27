# 設計資料索引
- [設計要件定義書](DroneCore_Universal_設計要件定義書_v0.1.md) / [基本設計書](DroneCore_Universal_電子基板ハードウェア基本設計書_v0.1.md)
- [設計原則](CORE_PRINCIPLES.md) / [設計方針](DESIGN.md)
- [安全](SAFETY.md) / [信頼性](RELIABILITY.md) / [セキュリティ](SECURITY.md)
- [品質](QUALITY_SCORE.md) / [技術的負債](TECH_DEBT.md) / [要件追跡](REQUIREMENTS_TRACEABILITY.csv) / [ADR索引](DECISIONS.md)
- [参照資料](references/INDEX.md) / [現在のG1計画](exec-plans/active/G1_RESOURCE_ALLOCATION.md)
- [v0.3データ](../hardware/kicad_v0.3_review/) / [再構成KiCad](../hardware/kicad_reconstructed_v0.3/README.md) / [v0.1データ](../design_data/)
- [ゲート](../project/validation_gates.json) / [機能](../project/feature_list.json) / [成果物](../project/artifact_manifest.json)

旧版と後続候補を混同しない。v0.3も最終仕様ではない。

- [共通Skills](../skills/README.md) / [検証スクリプト](../scripts/README.md)

- [所有者判断・質問](OWNER_DECISIONS.md)

- [人間によるゼロベース再設計・引き継ぎ](HUMAN_REDESIGN.md) / [所有者方針の決定ADR](adr/ADR-009-owner-vision-human-redesign.md)

- [製品ビジョン（対話中）](PRODUCT_VISION.md)

- [ユーザー体験・AIセットアップ構想（対話中）](USER_EXPERIENCE.md)

- [公開ドローン作例・適合候補の調査](research/OPEN_DRONE_REFERENCE_BUILDS.md)

- [現行要件差分](REQUIREMENTS_CURRENT.md) / [複数FW・20A級検討計画](exec-plans/active/MULTI_FIRMWARE_20A.md) / [ADR-010](adr/ADR-010-multi-firmware-20a.md)

- [完全公開・ライセンス方針](OPEN_SOURCE_POLICY.md) / [初期Arduino調査](research/EARLY_ARDUINO_OPEN_HARDWARE.md) / [ライセンス調査台帳](LICENSE_INVENTORY.csv) / [ADR-011](adr/ADR-011-open-hardware.md)

- [共通規格・開発プラットフォーム構想](PLATFORM_STRATEGY.md) / [ADR-012](adr/ADR-012-platform-vision.md)

- [価格目標・原価戦略](COST_TARGET_STRATEGY.md)

- [初期普及の比較調査](research/EARLY_ADOPTION_BENCHMARK.md) / [無線規格・拡張構想](WIRELESS_INTEROPERABILITY.md)

- [周辺機器エコシステム比較・非干渉の設計検討](research/PERIPHERAL_ECOSYSTEM_BENCHMARK.md)

- [長期的な社会・産業への影響の比較](research/LONG_TERM_IMPACT_BENCHMARK.md)

- [設計要件定義書 v0.2 統合レビュー草案（履歴保全）](DroneCore_Universal_設計要件定義書_v0.2_DRAFT.md) / [制作障壁分析](research/BUILD_BARRIER_ANALYSIS.md) / [統合計画](exec-plans/active/REQUIREMENTS_V02.md)。※2026-12-27に正式承認版の [設計要件定義書 v0.2](DroneCore_Universal_設計要件定義書_v0.2.md) へ統合済み（草案は履歴保全）。

- [複数エージェント調査運用](research/MULTI_AGENT_WORKFLOW.md) / [報告テンプレート](research/templates/AGENT_REPORT.md) / [比較テンプレート](research/templates/AGENT_COMPARISON.md) / [R-001 共通課題](research/agent_studies/R-001/TASK.md) / [R-001 比較台帳](research/agent_studies/R-001/COMPARISON.md) / [導入計画](exec-plans/active/MULTI_AGENT_RESEARCH_SETUP.md)。5サービス7報告を受領し統合比較済み（`review_ready`、自動検査上の独立計上モデル数2、技術採用未承認）。独立調査役は共通課題のみを参照。

- [ChatGPT担当の先行・並行作業計画](exec-plans/active/CHATGPT_PARALLEL_WORK.md) — CP-01〜13。CP-02/03/10/11 r02/12/13完了、ADR-013/014およびRev A試作計画へ引継ぎ済み。

- [CP-01 根拠監査・訂正追補（GPT-6.2 r03）](research/agent_studies/R-001/reports/ChatGPT__GPT-6.2__2026-12-16-r03.md) / [CP-02 機能ブロック台帳](research/FUNCTION_BLOCK_INVENTORY.md) / [旧BOM対応CSV](../design_data/legacy_bom_function_map_v0.1.csv)。旧原価の棚卸しであり現行見積・採用仕様ではない。

- [CP-03 構成別BOM比較形式](research/BOM_COMPARISON_FORMAT.md) / [集計CLI](../scripts/bom_compare.py) / [入力例（合成）](research/templates/BOM_COMPARISON_INPUT.csv) / [テスト](../scripts/test_bom_compare.py)。旧原価・合成例・将来の調査入力を区別。

- [CP-04 ChatGPT（GPT-6.2）共通部品調査 r01](research/ChatGPT_GPT-6.2_CP-04_COMMON_COMPONENTS_2026-12-16.md) / [22候補台帳](../design_data/common_component_candidates_v0.1.csv) / [センサー部分原価6シナリオ](../design_data/common_sensor_cost_scenarios_v0.1.csv)。未採用・過去価格表示による仮定、重量/電力/供給等は未確認。

- [CP-05 ChatGPT（GPT-6.2）MCU資源調査 r01](research/ChatGPT_GPT-6.2_CP-05_MCU_RESOURCES_2026-12-16.md) / [旧103信号のパッケージ照合CSV](../design_data/cp05_legacy_signal_package_audit_v0.1.csv)。固定ST XMLによる存在確認、採用・G1合格ではない。

- [CP-06 ChatGPT（GPT-6.2）FW再利用調査 r01](research/ChatGPT_GPT-6.2_CP-06_FIRMWARE_REUSE_2026-12-16.md) / [上流参照台帳（29ファイル）](../design_data/cp06_upstream_source_inventory_v0.1.csv)。固定refの根拠、実ビルド・適合・採用は未確認。

- [CP-07 ChatGPT（GPT-6.2）電源・充電・保護 r01](research/ChatGPT_GPT-6.2_CP-07_POWER_CHARGING_2026-12-16.md) / [3 IC部分原価](../design_data/cp07_charging_partial_cost_v0.1.csv) / [電力感度分析](../design_data/cp07_charge_power_sensitivity_v0.1.csv)。参考資料・仮定計算、未採用・実測なし。

- [CP-08 ChatGPT（GPT-6.2）製品全体比較 r01](research/ChatGPT_GPT-6.2_CP-08_INTEGRATED_COMPARISON_2026-12-16.md) / [統合暫定BOM](../design_data/cp08_integrated_partial_bom_v0.1.csv) / [販売価格感度](../design_data/cp08_sale_price_sensitivity_v0.1.csv)。8構成・数量シナリオ、全体原価・重量・電力は未確定。価格と為替条件は仮定、採用判断なし。

- [CP-09 ChatGPT（GPT-6.2）既存機体・初心者UX r01](research/ChatGPT_GPT-6.2_CP-09_AIRFRAME_UX_2026-12-16.md) / [機体別差分台帳](../design_data/cp09_airframe_compatibility_v0.1.csv)。元機体6件、非実機UX課題8件、採用・適合・実地評価は未確認。

- [CP-10 調査受付・未決事項の検証ガイド](research/RESEARCH_AUDIT_GUIDE.md) / [受領台帳](../project/research_intake.json) / [未決事項台帳](../project/research_open_items.json)。構造検査のみ、技術合格ではない。

- [CP-11 ChatGPT（GPT-6.2）基準ビルド可否 r01](research/ChatGPT_GPT-6.2_CP-11_BUILD_FEASIBILITY_2026-12-16.md) / [ELF証拠採取](../scripts/elf_evidence.py) / [CP-11 r02 Kimi PX4 v1.16.0／FMUv6C固定版](../firmware/baselines/px4-v1.16.0-fmu-v6c/README.md)。r02は未改変上流の既存ボード向け非実機ビルド成功、5成果物・証拠・再現手順を保存。DCU移植・SITL・実機検証は未実施。

- [CP-04/08 第2巡原価調査](research/ChatGPT_GPT-6.2_CP-04_08_COST_ROUND2_2026-12-16.md) / [統合BOM v0.2](../design_data/cp08_integrated_partial_bom_v0.2.csv)。部分価格のみ。
- [CP-04/07/08 電力系価格境界](research/ChatGPT_GPT-6.2_CP-04_07_08_POWER_COST_BOUNDARY_2026-12-16.md) / [未確認費用台帳](../design_data/cp08_power_cost_boundary_v0.1.csv)。市販価格・旧予算・現行原価を分離。
- [CP-04/07/08 r04 Kimi（K3.1）製造費の引継ぎ調査](research/Kimi_K3.1_CP-04_07_08_MANUFACTURING_COST_2026-12-16.md) / [裸PCB感度](../design_data/cp08_bare_pcb_cost_sensitivity_v0.1.csv) / [実装料金感度 v0.2](../design_data/cp08_assembly_fee_sensitivity_v0.2.csv) / [書込み・FCT式検証](../design_data/cp08_program_test_fee_sensitivity_v0.1.csv) / [算術テスト](../scripts/test_manufacturing_cost_evidence.py)。公開表示値と仮定条件の比較で、DCU正式見積・完成原価・技術合格ではない。R-001独立報告とは分離。

- [DCU H743ボード定義・資源所有権監査](../firmware/dcu/h743-review/README.md) / [ボード定義](../firmware/dcu/h743-review/board_definition.json) / [ADC・TIM・DMA・IRQ表](../firmware/dcu/h743-review/resource_ownership.csv) / [103 I/O表](../firmware/dcu/h743-review/gpio_ownership.csv) / [資料台帳](../firmware/dcu/h743-review/source_inventory.csv) / [専用計画](exec-plans/completed/DCU_H743_RESOURCE_AUDIT.md)。固定PX4/NuttXとST一次資料によるレビュー用表で、DMA/IRQ未割当、TIM8-HRT競合未解決、ビルド可能なDCU port・実機・安全合格ではない。

- [ADR-013 候補D第一基準・X500 v2基準・価格段階分離・GPL-3.0・多発/2台余地](adr/ADR-013-architecture-d-x500-pricing-gpl.md) / [CP-13 候補D統合設計計画](exec-plans/active/CP13_CANDIDATE_D_INTEGRATED_DESIGN.md)。O-22〜26のオーナー判断を反映した次工程の設計・検証計画（採用承認・技術合格ではない）。

- [CP13-01 DCU 候補D（100p/144p）資源割当レビュー](../firmware/dcu/h743-candidate-d-review/README.md) / [ボード定義JSON](../firmware/dcu/h743-candidate-d-review/board_definition_candidate_d.json) / [76ピン割当CSV（ADR-014 microSD反映）](../firmware/dcu/h743-candidate-d-review/pinout_candidate_d_100p_144p.csv) / [DMA・TIM・EXTI割当CSV](../firmware/dcu/h743-candidate-d-review/dma_tim_irq_allocation_candidate_d.csv)。ST固定XMLと固定NuttXによるLQFP100/144両対応の競合ゼロ候補表（`buildable=false`、G1/実機/安全合格ではない）。

- [CP13-02 候補D ESC/ゲートドライバ比較・独立安全遮断・2台DCU/派生境界レビュー](../hardware/safety/cp13_02_candidate_d_safety/README.md) / [比較CSV](../hardware/safety/cp13_02_candidate_d_safety/esc_mcu_gate_driver_comparison.csv) / [FMEA・故障注入計画CSV](../hardware/safety/cp13_02_candidate_d_safety/fmea_and_fault_injection_plan.csv) / [2台・派生境界JSON](../hardware/safety/cp13_02_candidate_d_safety/dual_dcu_and_modular_boundaries.json)。`STM32G071` + `TI DRV8329`（`DRVOFF` ≤ 2.2 µs）第一安全比較基準、12故障モード、O-26/O-27境界（全件未実証、G8未合格・HOLD）。

- [CP13-03 X500 v2基準 電力・熱・充電定格レビュー](../hardware/power/cp13_03_x500_power_thermal/README.md) / [損失CSV](../hardware/power/cp13_03_x500_power_thermal/x500_power_thermal_envelope.csv) / [セル数別動作枠CSV](../hardware/power/cp13_03_x500_power_thermal/cell_count_operating_limits.csv) / [充電・H-11分離JSON](../hardware/power/cp13_03_x500_power_thermal/charging_and_vbus_review.json)。4S 12A連続/20A 10秒バースト、6Sディレーティング、H-11分離（机上試算のみ、G4/G5未合格）。

- [CP13-04 3FW＋AM32（GPL-3.0）固定版照合・DShot/DMA適合レビュー](../firmware/dcu/cp13_04_multi_fw_am32/README.md) / [固定版台帳CSV](../firmware/dcu/cp13_04_multi_fw_am32/pinned_fw_matrix.csv) / [3FW適合CSV](../firmware/dcu/cp13_04_multi_fw_am32/dshot_dma_3fw_compatibility.csv) / [GPL-3.0＆5MCU書込みJSON](../firmware/dcu/cp13_04_multi_fw_am32/gpl3_distribution_checklist.json)。PX4/ArduPilot/Betaflight/AM32固定SHA照合（DCU移植未ビルド、G3未合格）。

- [CP13-05 候補D 100〜150 USD 採算性・BOM v0.3分析](research/CP13_05_CANDIDATE_D_BOM_COST_ANALYSIS.md) / [統合BOM v0.3](../design_data/cp13_05_candidate_d_bom_v0.3.csv) / [36条件販売価格感度CSV](../design_data/cp13_05_sale_price_sensitivity.csv)。1,000枚時既知IC部分和 7,498.51 JPY（正式見積・完成原価未確定、G6未合格）。

- [ADR-014 初期主力基準構成の確定](adr/ADR-014-mainline-baseline-100p-drv8329-microsd-130-150usd.md)（O-28〜29：`H743VIT6` LQFP100 + `G071`×4 + `DRV8329`×4 + 4-bit microSD単独 + 130〜150 USD帯）。

- [試作プロトタイプ Rev A（PCBサービス PCBA・段階通電）計画](exec-plans/active/PROTO_REVA_PCBA_PLAN.md)（O-30 / 案A：`REV-A-01` 要件v0.2確定 → `REV-A-02` PCBA適合詳細仕様/0Ω分離 → `REV-A-03` KiCad設計 → `REV-A-04` 人間製造前承認 → `REV-A-05` 最小ロット発注 → `REV-A-06` 段階通電・G1〜G8）。

- [設計要件定義書 v0.2（オーナー承認済み・Rev A 試作設計基準）](DroneCore_Universal_設計要件定義書_v0.2.md)。全50要件・O-01〜O-30・ADR-013/014・CP-13・Rev A試作方針を統合（旧v0.1原本と旧v0.2草案は保全、G1〜G8未合格・HOLD）。

- [REV-A-02 試作 Rev A 詳細仕様・PCBA適合BOM・0Ω分離・TP台帳](../hardware/rev_a_candidate_d_spec/README.md) / [BOM候補CSV](../hardware/rev_a_candidate_d_spec/pcba_bom_candidates_rev_a.csv) / [0Ω分離マップCSV](../hardware/rev_a_candidate_d_spec/zero_ohm_isolation_map.csv) / [TP・5MCU SWD CSV](../hardware/rev_a_candidate_d_spec/test_points_and_swd_pads.csv) / [外形・Bring-up JSON](../hardware/rev_a_candidate_d_spec/rev_a_mechanical_and_bringup_spec.json)。`REV-A-03` KiCad設計への入力仕様（ERC/DRC・製造未承認、HOLD）。

- [REV-A-03 試作 Rev A（候補D）KiCad 8 参考設計パッケージ](../hardware/kicad_rev_a_candidate_d/README.md) / [階層回路図ルート](../hardware/kicad_rev_a_candidate_d/DroneCore_Universal_RevA.kicad_sch) / [6層2oz 95x65mm参考PCB](../hardware/kicad_rev_a_candidate_d/DroneCore_Universal_RevA.kicad_pcb) / [配置台帳CSV](../hardware/kicad_rev_a_candidate_d/PCB_PLACEMENT_RevA.csv) / [ERCログ](../hardware/kicad_rev_a_candidate_d/verification/erc_report.txt) / [DRCログ](../hardware/kicad_rev_a_candidate_d/verification/drc_report.txt)。`kicad-cli 8.0.9` 実測 ERC 0違反・DRC 0違反（未配線参考配置、製造出力禁止、G1〜G8未合格・HOLD）。

- [ハードウェア事前シミュレーション手法調査](research/HARDWARE_SIMULATION_METHODOLOGY.md) / [再利用シミュレーション基盤（dcu_sim_harness）](../hardware/simulation/dcu_sim_harness/README.md) / [G1〜G8 事前シミュレーション統合マトリクス](../hardware/simulation/dcu_sim_harness/verification/G1_G8_SIMULATION_MATRIX_REV_A.md) / [ngspice レポート](../hardware/simulation/dcu_sim_harness/verification/SIM_REPORT_REV_A.md)。`ngspice-42`（9回路36ラン）＋95×65mm 2D熱PDE＋SI/IPC-2152＋ARM Cortex-M7/QEMU/RTA＋G7通信模擬（全項目 `VIOLATED` 0件、未確定分は Stage 1〜4 実測引継ぎ、G1〜G8未合格・HOLD）。

- [REV-A-04 製造前人間レビュー・KiCad 対話配線・試作製造承認チェックリスト](REV_A_04_HUMAN_REVIEW_AND_ROUTING_CHECKLIST.md) — 安全/電源ゼロベース確認・公式フットプリント照合・シミュレーション知見反映の対話配線ルール・試作限定サインオフ欄（製造・通電・飛行 HOLD）。

- [O-09 ハードウェアOSSライセンス選定・公開準備パッケージ](O09_LICENSE_AND_RELEASE_READINESS.md) — O-25（AM32 GPL-3.0）反映版、CERN-OHL v2.0（S/W/P）比較、公開・正式ライセンス適用前チェックリスト（GitHub Public済み・正式ライセンス未適用・オーナー承認待ち）。

- [アイデア帳（派生型・拡張・改善メモ）](ideas/README.md) — スマホ・出先からの1行メモ向け未承認アイデア一覧（`manifest`管理外・非拘束、昇格はADR/オーナー判断経由）。
