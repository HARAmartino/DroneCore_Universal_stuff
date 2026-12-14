# 初心者体験の比較調査 — Raspberry Pi / Arduino / PX4

2026-12-14 / AI調査・提案 / 所有者未承認。目的: 専門知識ゼロ、AIなしの基本利用と拡張開発の適切な境界を探る。製品仕様・対応機体・飛行承認ではない。

## 公式資料から確認した実例
| ID | 実例 | 確認事項 | DCUへの示唆（AI提案） |
|---|---|---|---|
| UX-R01 | Raspberry Pi Imager | OSの選択・書き込み、初回起動前のネットワーク等の設定 | インストールと初期接続を案内付きにする |
| UX-R02 | Raspberry Pi Camera Module 3 | 対応OSがカメラを検出し、標準ツールで映像を確認できる | 対応周辺機器は既存ドライバーや短い動作確認手順を用意 |
| UX-R03 | Arduino Blink | 内蔵LEDのサンプルがあり、IDEで選択・書き込み・確認できる | 最初の成功体験を既製の例にする |
| UX-R04 | Arduino Servo / Library Manager | 対応サーボを接続してライブラリと例を利用。電源等の条件確認は必要 | 互換表、既存ライブラリ・例、少量の設定で機能拡張 |
| UX-R05 | PX4 / QGroundControl | 機体構成、センサー校正、安全設定、調整、操縦を支援。仮想ジョイスティックも提供 | 独自地上局の全面開発を前提にせず、実績ある仕組みの再利用を検討 |
| UX-R06 | MAVSDK Python | テレメトリー、ミッション等のプログラム例を提供 | 高水準の開発例を再利用し、低レベル制御から分離 |

## 境界の仮案
- 基本環境: 対応部品の選択ガイド、組立説明、標準ファームウェアと導入/復旧、接続・校正・診断・充電状態、スマホ操作、姿勢安定と安全機能。AIとプログラミングは不要とする目標。
- 初心者用の完成例: 検証済みの部品構成・機体プロファイルで、安全条件が揃った状態での基本操縦を目標にする。高さ・位置の維持や離着陸支援は搭載センサーや環境で利用可否が決まる。初回の成功指標は未決。
- 拡張: カメラや追加測位センサー等の対応品は既存機能と手順を活用し、可能な範囲でコード不要の設定や既製例を検討。独自の撮影ロジック、監視、宅配、自律行動はSDK等の開発領域。具体的な標準提供範囲は所有者との対話待ち。
- ラズパイ／Arduinoが任意の周辺部品を無条件で動かせるわけではないのと同様、未知の機体を自動的に飛行適合としない。安全確認、電気定格、フレーム適合、法令、通信断対策は必要。AIなしで理解可能な手順を提供することと確認を省くことは別。

## 次の対話
最初に用意する公式の「動く作例」において、ユーザーが何を見て「もう基本的なドローンは完成した」と感じるかを自由回答で聞く。別用途への拡張との境界を確認する。既存要求・G1〜G8・製造HOLDは変更しない。

## 出典（公式Web資料、2026-12-14参照）
- UX-R01: https://www.raspberrypi.com/documentation/computers/imager.html
- UX-R02: https://www.raspberrypi.com/quickstart/raspberry-pi-camera-module-3/
- UX-R03: https://docs.arduino.cc/built-in-examples/basics/Blink
- UX-R04: https://docs.arduino.cc/learn/electronics/servo-motors および https://docs.arduino.cc/software/ide-v2/tutorials/ide-v2-installing-a-library/
- UX-R05: https://docs.px4.io/main/en/config_mc/ および https://docs.qgroundcontrol.com/master/en/qgc-user-guide/settings_view/virtual_joystick.html
- UX-R06: https://mavsdk.mavlink.io/main/en/python/quickstart.html
- 飛行モードの成立条件: https://docs.px4.io/main/en/flight_modes/mode_requirements
各URLは閲覧時点の情報。採用版は未固定。実機比較やユーザーテストは未実施。
