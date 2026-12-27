# Multi-firmware / 20A class feasibility
2026-12-14 / 未着手の調査計画。根拠 O-07/08、ADR-010、[現行要件](../../REQUIREMENTS_CURRENT.md)。旧G1計画を補完。回路変更、物理試験、製造は非対象。

## 一次資料で確認済みの入口
- PX4 porting: https://docs.px4.io/main/en/hardware/porting_guide ; https://docs.px4.io/main/en/hardware/board_support_guide
- ArduPilot STM32H743/ChibiOS hwdef: https://ardupilot.org/dev/docs/porting.html
- Betaflight H743/config.h: https://betaflight.com/docs/development/manufacturer/manufacturer-design-guidelines ; https://betaflight.com/docs/development/Custom-Board-Configuration
- ESC command boundary: https://betaflight.com/docs/development/API/Dshot ; https://docs.px4.io/main/en/esc/esc_protocols
- X500 v2: https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2 （BLHeli_S 20A ESC×4、4S対応、XT30）。20A表記だけでは持続条件は未確認。
公式資料は2026-12-14参照。対象FW版とコミットは今後固定。

## 作業
- [ ] 各FWの対象MCU/センサー/ストレージ/USB/通信/タイマー/DMA/IRQ/ADCと既存ドライバーの対応表を作る。
- [ ] 単一MCU直接制御、共通ESC処理層、デュアルコアまたは同一PCB上の専用ESC制御を比較。標準ESC指令・テレメトリ・独立安全、保守/上流差分、コスト・面積・重量を比較し、本人の主要構成承認を得る。
- [ ] ボード定義・共通ピン/資源仕様・起動/復旧の候補を整理。各上流版・代表フォークでの差分とビルド再現性、独自FWの移植経路を評価する。
- [ ] X500 v2の元ESC/モーター/電池の仕様と適合条件を調査。20Aの測定点・連続/ピーク・周囲温度・気流を定義。4系統同時負荷の配電、FET・端子・銅損・熱・電池能力と基板寸法を机上比較。20A×4は単純合計80A、相電流と電池電流を同一視しない。
- [ ] 旧BOM/ピン/PCB候補への影響、価格・重量・サイズと小型機適合性、未決事項を整理。
- [ ] G1/G2/G3/G5/G8の追加受入条件、将来の人間承認付き検証計画を提案。旧ゲートは未合格のまま。

## 受入（この調査の完了条件）
一次資料・版・比較表・候補ごとの未成立点、根拠と再現手順を保存。採用判断や製造承認とは別。旧データを上書きせず、新規版をPRで提案。再開は最初の未完項目。現時点ではDCU上でのビルド、実機、定格の試験は未実施。

## 複数エージェントでの調査
2026-12-15: [R-001](../../research/agent_studies/R-001/TASK.md) を共通比較課題とする。独立モデル別報告から [比較台帳](../../research/agent_studies/R-001/COMPARISON.md) を作成・照合し、この計画の調査項目へ反映する。既存のチェック項目や安全状態は変更しない。報告提出前。

2026-12-16: [CP-06初回調査](../../research/ChatGPT_GPT-6.2_CP-06_FIRMWARE_REUSE_2026-12-16.md)と[固定ref台帳](../../../design_data/cp06_upstream_source_inventory_v0.1.csv)を追加。3FWの既存出力/センサー/メモリ領域とESC技術・ルートライセンスを比較。実ビルド、完全依存固定、対象回路、全機能互換、定格安全は未検証。既存チェックボックス・G1〜G8は変更しない。
2026-12-16: [CP-07初回電源調査](../../research/ChatGPT_GPT-6.2_CP-07_POWER_CHARGING_2026-12-16.md)。PD60Wと電池側電力、充電/放電経路の区別、TI参照設計と旧原価・重量の限界を記録。X500 v2の20A表示は再確認したが測定点/連続/ピーク/熱条件・DCU定格は未決。既存チェック・安全ゲートを変更しない。

2026-12-23: [DCU H743共通ボード定義・資源監査](../../../firmware/dcu/h743-review/README.md)を追加。PX4専用の確定ピン定義とせず、103 I/OとADC/TIM/DMA/IRQの所有者候補・根拠・未決事項を共通資料として保存。PX4 FMUv6CのTIM8 HRT競合を明示し、他FWへの流用時も全資源を再検証する。標準PWM/DShotによる直接ESC制御や複数FW対応完了とはみなさない。既存チェック・安全ゲートは変更しない。

2026-12-27〜28追記: ADR-013/014 により主力基準を候補D（内部DShot/BDShot境界＋`G071`×4 AM32 GPL-3.0＋`DRV8329`×4＋X500 v2 4S 12A連続/20A 10秒バースト）へ確定。[CP13-03電力/熱](../../../hardware/power/cp13_03_x500_power_thermal/README.md)・[CP13-04 3FW+AM32固定版](../../../firmware/dcu/cp13_04_multi_fw_am32/README.md)・[REV-A-03.5事前シミュレーション](../../../hardware/simulation/dcu_sim_harness/README.md) 完了。実機ビルド・ベンチ検証は `PROTO_REVA_PCBA_PLAN.md` Stage 1〜4 へ引継ぎ。
