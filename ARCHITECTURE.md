# Architecture — review baseline
正本は [要件定義](docs/DroneCore_Universal_設計要件定義書_v0.1.md) と [基本設計](docs/DroneCore_Universal_電子基板ハードウェア基本設計書_v0.1.md)。

- STM32H743IIT6 + PX4、4系統独自ESC、IMU・電源監視。外部PCなしで基本姿勢安定化を維持する要件。
- ESP32-C5候補。外部PCは画像処理・経路計画などの高負荷処理。通信断時は機体側の安全処理。
- 3S/4S/6S LiPo候補、USB-C PD 60W充電候補。TPS25730A/BQ25756E/BQ76942候補。充放電経路と独立インターロックを設計。
- DRV8323H候補×4。3PWM＋3相許可、BEMFと電流測定、独立停止は未実装。
- 70mm角・8層候補。現状は再構成文書シートと64仮外形のみ、実パッド/ネット/配線なし。
- H747/追加ESC MCUを代替として比較。H747は同じ176ピンでも互換ではない。
