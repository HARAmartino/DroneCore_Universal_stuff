# 周辺機器エコシステムの比較とDCUへの適用案
2026-12-14 / v0.1 / 調査・提案（未採用）。基準: ec30f2cb5c66e20f56c7624903869882605cb427、DCU-REQ-001 §1,2,4.4,8.2、O-03/07/09/11/14/15/16、PRODUCT_VISION 対話6-3〜6-5。
製造・通電・飛行HOLD。既存上流機能の存在はDCUでの動作保証ではない。

## 目的と境界
本人希望は、一般利用者が周辺機器を容易に利用でき、DCUが用途固有処理の邪魔をしないこと。初期設計から映像/画像認識・用途判断は外部、飛行制御は機上。画像データは原則としてDCUの主MCUを通さず、カメラと処理側の既存I/Fを利用する。DCUは必要な接続・状態提供・対応FWで許された飛行要求の処理を担う。外部処理側は地上PC、任意の搭載コンピューター等であり、標準Linux SBCの追加は要求しない。カメラを必ずDCUの物理端子に接続するという意味ではない。特定の外部処理装置や言語を強制しない。

## 公式資料比較（2026-12-14確認）
| 事例 | 既存の仕組み | DCUで参考にする点 | 限界 |
|---|---|---|---|
| Raspberry Pi [S1,S2] | ハードウェア接続情報、Device Tree、カメラソフト/ドライバー | 接続図、機器・版ごとの導入資料、外部処理装置側の既存ライブラリを利用 | Linux/CSI/40ピンをDCUに移植する根拠ではない |
| Arduino [S3,S4,S5] | ボード/ライブラリの管理、依存・互換アーキテクチャ情報、同梱例 | 第三者の例を再現しやすい配布形式、対応版、簡潔な手順、既存ツール | Arduino API・電気I/F互換は未採用、飛行FW上でスケッチを任意実行させない |
| PX4 [S6,S7,S8] | MAVSDK、ROS 2、MAVLink、外部カメラマネージャー、SITL | 上流ツールで状態確認と外部連携、カメラ処理の独立 | PX4専用設計としない。対応モード・バージョンを検証 |
| ArduPilot [S9,S10] | MAVLinkによるコンパニオンPC連携、SITL | 既存MAVLink資産、上流設定・作例を維持 | PX4と同じ指令・設定が使えるとは限らない |
| Betaflight [S11,S12] | MSPによる状態・設定等、対応条件で外部RC入力 | 既存Configurator/MSPを尊重。対応機能を個別記載 | MSPのRC入力は位置/速度目標APIと同等ではない。安全な指令権限は別評価 |

## 接続形態の整理（新規仕様ではない）
| 機器の役割 | データ経路 | DCU側に必要な検討 |
|---|---|---|
| 飛行推定に用いるセンサー（GNSS、距離計等） | 対応FWのCAN/UART/I2C等へ | 上流ドライバー、定格、取付方向、校正、欠測時挙動 |
| 用途固有センサー・カメラ | 外部演算装置へ直接、または独立映像送信 | 必要時のみ適合した電源/制御接続、帯域・電力分離。DCU側画像処理なし |
| 外部処理装置 | DCUと有線/無線で状態・対応FWの許可された要求を交換 | 対応版、電気I/F、通信と安全境界、切断/過負荷/復旧 |
| 用途固有アクチュエーター（例：補助装置） | 外部装置側、または対応FWの既存I/F | 推進系と区別。追加電力・機能・権限は未確定 |

## 最小限から始める開発環境（AI提案）
1. 共通の公開接続資料: 端子・電圧・電流・ピン順・方向・電源の由来・プロトコル・対応FW/版。未確定値は明示し、同形状＝互換としない。
2. 周辺機器/ソフトの作例を人間が読める短い手順で提供。元のOSSプロジェクト、部品/版、必要な変更のみ、依存関係、正常時出力、復旧方法を記載。第三者も同じ形式で寄稿できる案。機械可読なデータは任意AIにも再利用可能。
3. 既存FWごとの対応表を整備し、上流のドライバー/設定ツール/SDKを優先。共通API・専用アプリ・自社製モジュール・認証制度は初期必須としない。自動認識は上流対応機器で可能な場合のみ評価。
4. 地上ソフトからの読み取り専用状態確認を最初の作例候補とし、カメラ等の外部データ経路がDCUに依存しないことを確認する。実機への指令や飛行は承認済みの後続工程まで行わない。

### 作例メタデータ案（書式・配布方式は未決）
機器名/版、上流URL・ライセンス、対応FWと固定版、接続先（DCU/外部装置）、データ経路、供給元/電圧/最大電流、必要ソフト/版、設定手順、動作確認、復旧、制限、安全状態、検証証拠。未知値は unknown、未検証は not_verified とし、利用者向け対応済み表示をしない。メーカー固有情報をDCU独自仕様と混同しない。

## 次の検証案（すべて未実施）
| ID | 判定方法案 | 関連ゲート |
|---|---|---|
| EXT-01 | 固定版ごとに上流の状態取得経路をソフトウェアだけで再現、依存・手順を記録。PX4/ArduPilotはSITL候補、Betaflightは別途対応する非実機環境を調査 | G3/G7 |
| EXT-02 | 外部機器なしでも基本機能が成立する設計。外部データ経路の有無で機上制御負荷を比較する計画 | G3/G7 |
| EXT-03 | 外部機器の接続・切断・過負荷・不適合の設計レビュー、独立した安全と電源予算を確認 | G5/G7/G8 |
| EXT-04 | 初学者がAIなしで作例・接続資料を理解し、非実機環境で状態確認まで再現できるか。詰まった箇所を記録 | UX（評価指標候補） |
数値目標・実機合格条件・端子数・追加部品・価格影響は未確定。まず資料・既存方式の再利用で増加部品を避け、G1と複数FW/20A級の計画を妨げない。製造・通電・飛行はHOLD。

## 参照（公開公式資料、2026-12-14閲覧）
- S1 Raspberry Pi Configuration / Device Tree: https://www.raspberrypi.com/documentation/computers/configuration.html
- S2 Raspberry Pi Camera software: https://www.raspberrypi.com/documentation/accessories/camera-software.html
- S3 Arduino CLI Platform specification: https://docs.arduino.cc/arduino-cli/platform-specification/
- S4 Arduino CLI Library specification: https://docs.arduino.cc/arduino-cli/library-specification
- S5 Arduino Getting Started / Libraries: https://docs.arduino.cc/learn/starting-guide/getting-started-arduino
- S6 PX4 MAVSDK: https://docs.px4.io/main/en/robotics/mavsdk
- S7 PX4 Camera Protocol v2: https://docs.px4.io/main/en/camera/mavlink_v2_camera
- S8 PX4 Simulation: https://docs.px4.io/main/en/simulation/
- S9 ArduPilot Copter Companion Computers: https://ardupilot.org/copter/docs/common-companion-computers.html
- S10 ArduPilot Using SITL: https://ardupilot.org/dev/docs/using-sitl-for-ardupilot-testing.html
- S11 Betaflight MSP Protocol Reference: https://betaflight.com/docs/development/MSP-Protocol-Reference-Dev
- S12 Betaflight MSP Companion Computer Control: https://betaflight.com/docs/wiki/guides/current/MSP-Companion-Computer-Control
公開ページは更新され得るため実装・試験時には固定版を再確認する。既存規格の引用は採用宣言ではない。
