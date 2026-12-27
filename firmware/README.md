# Firmware
DCU向け実機ファームウェアは未実装（G1〜G3/G7および `PROTO_REVA_PCBA_PLAN.md` に従って追加する）。

- [候補D（LQFP100/144）H743資源割当レビュー](dcu/h743-candidate-d-review/README.md): ADR-014 基準（`STM32H743VIT6` 76使用/6予備 I/O、4-bit microSD `SDMMC1`、9 EXTI、DMA割当）。`buildable=false`、G1未合格。
- [3FW（PX4/ArduPilot/Betaflight）＋ AM32（GPL-3.0）固定版マトリクス](dcu/cp13_04_multi_fw_am32/README.md): 5上流リポジトリ固定SHA・DShot/DMA適合・GPL-3.0配布＆5-MCU SWD書込み方針。DCU移植未ビルド、G3未合格。
- [PX4 v1.16.0 / FMUv6C 固定版基準ビルド](baselines/px4-v1.16.0-fmu-v6c/README.md): 未改変の上流ソースによる既存ボードの非実機ビルド、5成果物・証拠・再現手順。DCU対応・実機・G1/G3合格ではない。
- [旧176ピン H743資源所有権監査（履歴）](dcu/h743-review/README.md): 旧v0.3単一MCU案の監査表（比較履歴として保全）。
