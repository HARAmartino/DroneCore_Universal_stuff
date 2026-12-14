# 無線規格・拡張構想
2026-12-14 / O-14 本人確認済みの目標、以下の分担はAI提案。実装・適合・部品採用未確定。

## 既存要求との関係
NET-001 Wi-Fi IP通信 MUST、NET-002 Wi-Fi/BLE共用 SHOULD、NET-003 外付けローカル5G SHOULD、NET-004 通信断時機上安全 MUST、NET-005 独立RC/非常入力 SHOULDを維持する。Bluetooth Classicを含むか、追加規格の優先度は検討。現行100〜150 USD程度・可能なら30 USD程度の価格目標（対話5-5訂正）と一枚統合を維持する。

| 規格/方式 | 用途候補 | 実装候補 |
|---|---|---|
| Wi-Fi 2.4/5GHz | IP接続、設定、テレメトリー | 内蔵候補 |
| Bluetooth LE | スマートフォンでの初期設定・診断 | 内蔵候補 |
| Bluetooth Classic | 既存シリアル周辺機器 | 必要に応じ外付け、C5では非対応 |
| IEEE 802.15.4 / Thread / Zigbee | 低速センサー・IoT接続 | 共用チップの能力を評価、標準実装未決 |
| LTE/5G/ローカル5G | IPネットワーク拡張 | 外付けモデム/ゲートウェイ候補 |
| ExpressLRS、Crossfire、SBUS等 | 既存RC受信機の活用（SBUS/CRSFは機内I/F） | 外付け受信機と標準的な端子を評価 |
| LoRa/既存テレメトリ無線 | 低速データの候補 | 外付け、用途・帯域・法令確認 |
| UWB | 測位支援候補 | 外付け、飛行制御通信とは区別 |

ESP32-C5は2.4/5GHz Wi-Fi 6、Bluetooth LE、IEEE 802.15.4対応の旧候補であり、Classic BT・携帯5Gは内蔵しない。複数無線機能の同時動作性能、メモリ、電力、価格、技適、アンテナ条件は未検証。5GHz Wi-Fiと第5世代携帯通信は別規格。ローカル5Gの基地局・ネットワークは別途必要で、モジュール接続だけで使用できるとは限らない。

## 共通拡張の調査
既存UART/CAN/USB等の接続候補、IP接続と各FWの既存プロトコルを比較。コネクター、電源余力、データ帯域、ドライバー、認証、FW版、対応用途、復旧、RF共存を記載。すべての無線を同じ操縦用途で使う必要はない。地域の周波数・屋外/上空利用・免許等を確認。無線方式にかかわらず通信断時は機体側安全制御を維持し、未知のリンクを操縦適合としない。

## 参照（2026-12-14）
- https://www.espressif.com/en/products/socs/esp32-c5
- https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c5/product-overview.html
- https://docs.ardupilot.org/plane/docs/common-tbs-rc.html
- https://www.arib.or.jp/kikaku/kikaku_tushin/desc/std-t71.html
- https://laws.e-gov.go.jp/document?lawid=325AC0000000131

各規格/製品の詳細・対象版・法的条件は採用前に確認。G1〜G8とHOLDを変更しない。
