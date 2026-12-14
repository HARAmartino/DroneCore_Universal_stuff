# 公開ドローン作例の調査 — 初心者向けリファレンス機体候補
2026-12-14 / 技術調査・候補提案 / 所有者による採用未承認。

目的: 「Webで作り方を調べ、市販の対応部品を集め、自分で組み立てる」だけで、ドローン開発の専門知識ゼロ・AIなしの利用者も基本機体を作れる環境。既存プロジェクトの活用を優先する。DroneCore Universal (DCU) の実機互換性は全候補未検証。

| 候補 | 公開情報・特徴 | DCUへの適用可能性（机上評価） |
|---|---|---|
| Holybro X500 v2 | PX4公式開発キット。500mm級、フレームCAD、写真/動画付き組立資料。4S・20A外付けESCの例。商用機体であり機体全体のOSSライセンスは未確認。 | 中型のベンチマークとして優先。現在の15A/系統は試験目標に過ぎず、元の20A ESCの代替は未証明。機械・電気・FWの再検証が必要。 |
| DJI F450 | PX4公式DIYガイド。450mm級、3〜4S対応20A ESC例。市販フレームでOSS機体とは扱わない。 | 安価な市販フレームの代表候補。供給性・適合性を確認する。 |
| devFrame (GoodRobots) | 300〜500級、STL/STEP、組立ガイド、CERN OHL v1.2。450級のArduCopter例。WIP、GitHub 13 stars（検索時表示）。 | 3Dプリント系オープンハードウェアの有力候補。機体サイズ違いを同一基板で検証する候補。PX4/DCU移植・構造強度・ライセンス義務の確認が必要。 |
| TBS Source One | 公開FPVカーボンフレームCAD・周辺STL、GitHub約600 stars。公式販売と第三者組立記事あり。7インチV6のスタック穴20/30.5mm角。 | 小型FPV市場の参考。現70mm角案をそのまま搭載できるとはいえず、高電流・寸法を検証。主構造はカーボン。ファイル再配布・改変ライセンス未確認。 |
| Flix | ESP32/Arduino、3Dプリント、市販部品、Wi-Fi/MAVLink、スマホ、シミュレータ、組立・設定説明。GitHub千件以上のstars。 | UXの好例。小型3.7Vブラシ付き推進が現DCUの3〜6S BLDC構想と異なるので直接換装対象外。明示ライセンス未確認、コード/CAD流用しない。 |
| Crazyflie 2.1+ / Brushless | オープンな飛行開発基盤。29g/32g級の超小型機、初回利用資料・拡張機器。 | UX・開発環境の参考。現基板候補の大きさ・重量では直接換装に不適。 |

## 旧提案（2026-12-14、次の所有者方針で修正）
最初は著名なPX4公式のX500 v2/F450クラスの組立資料と、実際にオープンハードウェアのdevFrameの資料を両方比較する。新しい機体を販売する必要はない。公式の対応機体例として、フレーム参照先、版、購入部品リスト、接続/設定ガイド、適合チェック、既存地上局への案内、問題診断と復旧を提供する。小型と中型の少なくとも2つの構成で同じDCUを検証する案。構成や寸法は採用未決。初心者でも安全条件を確認できることが重要で、任意部品・任意の3Dプリント機体を保証しない。最終人間設計で再検証する。G1〜G8・製造/通電/飛行HOLDを変更しない。

## 公式資料（2026-12-14参照）
- https://docs.px4.io/main/en/frames_multicopter/holybro_x500v2_pixhawk6c
- https://px4.io/project/s500-v2-2-2/
- https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2
- https://docs.px4.io/v1.17/en/frames_multicopter/dji_f450_cuav_5plus
- https://github.com/goodrobots/devFrame
- https://goodrobots.github.io/devFrame/docs/build-intro/
- https://github.com/tbs-trappy/source_one
- https://www.team-blacksheep.com/products/prod%3Asource1v6
- https://github.com/okalachev/flix
- https://www.bitcraze.io/products/crazyflie-2-1-plus/
- https://www.bitcraze.io/products/crazyflie-2-1-brushless/

公開CADやリポジトリの存在は利用・再配布・商用利用の許諾と同義ではない。採用前に対象版のライセンスと第三者権利を確認する。実機、供給、機体強度、定格、初心者テストは未実施。

## 所有者による方針修正（2026-12-14）
既存機体の要素を組み合わせてDCU専用機体を作る案は採用しない。機体単位で元のOSS設計を維持することを優先し、DCU搭載に必要な変更だけを差分として検討する。X500/F450はOSS機体そのものではないため、技術比較対象に留め、OSS機体の採用候補と混同しない。上表の候補はいずれも未検証。次の調査では元の機体の版・ライセンス・推進/電源・搭載寸法・ソフトウェア・必要変更を機体ごとに評価する。互換を保証しない。詳細は [PRODUCT_VISION.md](../PRODUCT_VISION.md) 対話3-3。

## コミュニティ受容性（追加評価観点）
本人は既存コミュニティ自身がDCU版を作りやすいことを重視する。候補比較では、元機体の再利用率に加え、既存ソフト・設定ツール・周辺機器の維持、必要な変更と検証の負担、資料の再利用許諾、上流コミュニティの貢献手順を調査する（AI提案）。支持・採用実績は未確認。機体の混成やコミュニティへの採用強制を前提にしない。
