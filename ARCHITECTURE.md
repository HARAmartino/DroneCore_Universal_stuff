# Architecture — review baseline
従来の設計基準は [要件定義](docs/DroneCore_Universal_設計要件定義書_v0.1.md) と [基本設計](docs/DroneCore_Universal_電子基板ハードウェア基本設計書_v0.1.md)。

- STM32H743IIT6 + PX4、4系統独自ESC、IMU・電源監視。外部PCなしで基本姿勢安定化を維持する要件。
- ESP32-C5候補。外部PCは画像処理・経路計画などの高負荷処理。通信断時は機体側の安全処理。
- 3S/4S/6S LiPo候補、USB-C PD 60W充電候補。TPS25730A/BQ25756E/BQ76942候補。充放電経路と独立インターロックを設計。
- DRV8323H候補×4。3PWM＋3相許可、BEMFと電流測定、独立停止は未実装。
- 70mm角・8層は既存候補。外形は固定せず長方形等を含め比較する。現状は再構成文書シートと64仮外形のみ、実パッド/ネット/配線なし。
- H747/追加ESC MCUを代替として比較。H747は同じ176ピンでも互換ではない。

## Product and handoff boundary
最終製品でも小型・中型の代表機体で完全に同一の一枚PCBを使う。第三者向け開発基盤と将来の販売・量産が目的。長方形等の外形・実装の工夫は許容するが分割基板への要件緩和はしない。独自の統合で部品数/コストを減らし、信頼性のため既存技術を最大限活用する。詳細は [所有者判断](docs/OWNER_DECISIONS.md)。現在の技術構成はAIによる候補であり、最終的な人間の独立したゼロベース再設計を拘束しない。

## 現行の追加設計目標（O-07/08）
上記は旧候補。PX4/ArduPilot/Betaflightを同一PCBで個別に選択して動かせるよう、共通ハードウェア契約とFWごとのボードサポート、ESC分離方式を比較する。ESC20A級対応に向け電力・熱設計を見直す。H743単一/デュアルコア/同一PCB上のESC制御MCUは候補比較とし、採用確定ではない。[現行要件](docs/REQUIREMENTS_CURRENT.md)・[調査計画](docs/exec-plans/active/MULTI_FIRMWARE_20A.md)。
