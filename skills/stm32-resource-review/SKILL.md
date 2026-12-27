---
name: stm32-resource-review
description: Review STM32H743 pins, alternate functions, ADC, timers, DMA, interrupt ownership and PX4 conflicts.
---
# stm32-resource-review
1. ADR-014、要件v0.2（FC-005）、`firmware/dcu/h743-candidate-d-review/`（LQFP100 76ピン表）およびG1計画を読む（旧v0.3 176ピン表は履歴比較用）。
2. 対象パッケージとST資料の版を固定し、候補・確定・実測を区別。
3. 資源所有権、競合、タイマー同期、ADC/DMA、メモリ・IRQを再現可能な表で評価する。
4. CubeMX等の設定/ログ、静的ピンチェック、未解決点を記録する。G1の評価とG2/G3実測を分離する。
5. 旧版の表を残し、ADR・関連データ・PROGRESSを更新する。
