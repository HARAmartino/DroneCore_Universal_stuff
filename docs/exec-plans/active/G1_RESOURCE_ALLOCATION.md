# G1 resource allocation
目的: H743でPX4と4ESCの資源競合・成立性を再現可能に評価。対象 FC-005、ESC-001/002、G1。非対象: 製造・飛行・採用確定。
- [ ] STデータシート、RM、pin XML、対象品番を照合
- [ ] v0.3ピン表・AF・ADCの差異を整理
- [ ] ADC/TIMトリガー、DMA要求・RAM/キャッシュ、IRQの所有権表を作る
- [ ] PX4/NuttX版を固定して競合を確認、CubeMX等の設定を保存
- [ ] サンプリング/負荷予算、条件付き判定、未成立箇所を記録
合格条件: 一次資料、再現可能な設定、競合表、タイミング根拠。実機G2/G3は別。再開時はPROGRESSと最初の未完項目。旧データを保持する。

所有者判断 O-03/O-06 の反映: 検討に時間がかかっても低部品数・原価と信頼性の両立を評価する。PX4/NuttXおよびメーカー公式技術を最大限利用。H743案は最終採用ではない。人間の独立再設計用に一次資料の版/該当箇所、候補比較、資源表、計算/再現手順、未成立条件を残す。G1合格自体も将来の別設計に自動転用しない。

O-07により本計画はPX4基準の初期調査として維持するが、PX4のみで資源配置を確定しない。並行する [MULTI_FIRMWARE_20A.md](MULTI_FIRMWARE_20A.md) でArduPilot/BetaflightとESC境界の比較を行い、G1/G3の現行受入範囲を追加定義する。ゲートの合格状態は変更しない。

2026-12-15: [R-001](../../research/agent_studies/R-001/TASK.md) で複数エージェントの独立比較を先行し、資源調査の根拠・反証を整理する。本計画の一次資料照合や実時間成立性の検証を代替しない。

2026-12-16: CP-05 [調査](../../research/ChatGPT_GPT-6.2_CP-05_MCU_RESOURCES_2026-12-16.md)・[比較CSV](../../../design_data/cp05_legacy_signal_package_audit_v0.1.csv)を追加。ST固定XMLで旧176番号/名前と旧39AF/18ADC群候補の同名端子存在を照合。PA0/PA1のADC1のみ記載等の訂正候補、パッケージ別旧I/O欠落、PX4/ArduPilot/Betaflight参照資源を記録。DS/RM詳細・CubeMX・所有権・時間予算は未完のためチェック項目・ゲートは変更しない。

2026-12-23: [専用計画](../completed/DCU_H743_RESOURCE_AUDIT.md)に基づき、[DCUボード定義・所有権監査](../../../firmware/dcu/h743-review/README.md)を作成。103使用I/O、39 AF、12 PWM、18 ADC、ADC/TIM/DMA/IRQ 127行、資料版と自動検査を保存。DS12110 Rev 11とRM0433 Rev 9で端子/トリガー/DMAMUXを照合し、TIM8-HRT、PA0/PA1、ADC3集中、旧M1_PWM_B差異を明示。DMAストリーム、RAM/Cache、IRQ優先度、ADC時間予算、CubeMXは未決のため、既存チェック項目・G1/G3・HOLDは変更しない。

2026-12-27〜28追記: ADR-013/014 により主力基準が候補D（`STM32H743VIT6` LQFP100 + `G071`×4 + 4-bit microSD `SDMMC1`）へ移行。[CP13-01候補D資源レビュー](../../../firmware/dcu/h743-candidate-d-review/README.md)（76ピン競合ゼロ・TIM8-HRT解消・14/16 DMA割当）および [REV-A-03.5 G1/G3シミュレーション](../../../hardware/simulation/dcu_sim_harness/verification/G1_G8_SIMULATION_MATRIX_REV_A.md)（ARM+QEMU+RTA）を実施済み。旧176p単一MCU監査は比較履歴として保全、G1実機合格は `PROTO_REVA_PCBA_PLAN.md` Stage 1 へ引継ぎ。
