# 作業引き継ぎ
更新: 2026-12-14。開始時のGit基準: 94eb1a41e058584952af35d3b7aa2171e6dfaf4d。

要件/基本設計 v0.1、ピン/AF/ADC/BEMF/安全表 v0.3、再構成KiCad文書シート、v0.3-PL0 PCB仮配置を管理中。
原ZIPは未回収。PCBは64仮外形、パッド/配線なし。KiCad読込・ERC/DRC・実機は未確認。G1～G8未合格。
ハーネス導入時に原資料との内容照合を実施: docs/DroneCore_Universal_設計要件定義書_v0.1.md=一致 / design_data/DroneCore_Universal_H743_176pin_assignment_v0.1.csv=一致 / design_data/DroneCore_Universal_概算BOM_v0.1.csv=一致。改行/BOM差を除く内容比較。

次の作業:
1. [G1資源割当](docs/exec-plans/active/G1_RESOURCE_ALLOCATION.md): ADC/TIM/DMA/IRQ、PX4所有権とトリガー競合を再現可能な形で検証。
2. 独立故障停止、BEMF、ESC電気設計のレビュー。
3. USB充電・電池保護詳細設計。

静的CIの結果は実行履歴で確認。製造・通電・飛行はHOLD。

## 原本照合と所有者判断（追記）
- 9ファイル（設計文書2、初期CSV2、v0.3 CSV5）は復元前のローカル原本のGit blob SHA-1と復元後のリモートblob SHAがすべて一致した。単なる改行/BOM除外の比較ではない。復元コミット 94eb1a41e058584952af35d3b7aa2171e6dfaf4d。
- [所有者判断](docs/OWNER_DECISIONS.md) O-01〜05は2026-12-14に本人回答済み。O-06として人間によるゼロベース再設計の前提を追加した。
- 元準備文書・比較調査書・KiCad ZIPのバイト列は未回復。過去チャット全文を参照できたという主張はしない。
- 今回は設計の仕様変更なし。CIの実際の結果は別途ログで確認。

## ハーネス導入結果
初回CI成功（対象 611f770、[実行記録](tests/reports/2026-12-14-harness-ci.md)）。5単体テストと静的検査合格。Node.js 20警告に対応し checkout v6.0.3 に更新。更新後のCI状態はActionsで確認する。設計ファイルおよびG1～G8の状態は変更なし。

## 所有者方針の確定（2026-12-14）
- [O-01〜06](docs/OWNER_DECISIONS.md) を記録。完全共用・一枚統合、長方形等の外形の工夫、低部品数/原価と既存技術の最大活用、AI裁量、開発基盤+将来販売・量産、人間の独立再設計。
- [人間再設計の引き継ぎ方針](docs/HUMAN_REDESIGN.md) と [ADR-009](docs/adr/ADR-009-owner-vision-human-redesign.md) を追加。以後の調査・設計案は根拠・比較・再現性を重視。
- 旧KiCad/原本とG1〜G8は変更なし。現行70mm角は候補のまま。長方形等の比較は次の機械/配置検討で実施し、寸法を勝手に固定しない。
- 次の技術作業はG1資源割当調査。人間の再設計に使える公式根拠・資源表・再現可能な設定・代替案を残す。

## 製品ビジョンの対話
本人の『ドローン界のラズパイ』という低価格・高汎用性の構想を [PRODUCT_VISION.md](docs/PRODUCT_VISION.md) に原文とともに記録。具体的な対応機体・性能・価格は未確定。自由回答形式で深掘りする。既存の回路、要求の定格、検証ゲートは変更なし。

## 製品ビジョン対話2
[PRODUCT_VISION.md](docs/PRODUCT_VISION.md) v0.2に本人の発言を記録。大型機ではなく小型〜中型、撮影・ホビー・施設/森林監視・宅配、屋内外、過大でない荷物、容易なセットアップと一般的なノートPC用PD充電器による充電を志向。積載重量・機体寸法・充電互換条件は未確定。次の対話は初回セットアップ体験。設計定格・検証ゲートは変更なし。

## 製品ビジョン対話3-1
[PRODUCT_VISION.md](docs/PRODUCT_VISION.md) v0.3 と [USER_EXPERIENCE.md](docs/USER_EXPERIENCE.md) を更新・新設。基板単体中心、普及電池規格、市販部品と自作フレーム、小規模ローカルLLMでも容易なセットアップ、スマートフォン基本操作。Arduino互換はアイデアとして記録。推進用モーターと補助サーボは区別して確認する。AI支援の方式・物理試験・電気設計は未確定。次の対話はAIに伝える情報と利用者の役割。

## 製品ビジョン対話3-2
[PRODUCT_VISION.md](docs/PRODUCT_VISION.md) v0.4 と [USER_EXPERIENCE.md](docs/USER_EXPERIENCE.md) v0.2 を更新。基本的な機体は専門知識ゼロ・AIなしでもWeb検索と少量の調整で動かせるという本人の補足を優先。AI支援は任意。次の対話は『とりあえず動く』の機能範囲。具体的な実装・定格・安全承認は変更なし。

## 初心者体験の比較調査
[Raspberry Pi・Arduino・PX4の公式資料比較](docs/research/BEGINNER_EXPERIENCE_BENCHMARK.md) を保存。基本環境・作例・拡張の境界は提案段階、本人未承認。電気設計・安全ゲート変更なし。

## 公開ドローン作例の調査
[比較調査](docs/research/OPEN_DRONE_REFERENCE_BUILDS.md) を保存。既存の組立ガイドと公開フレームを活用する本人希望を記録。X500/F450はOSSソフト採用の商用機体、devFrameはオープンハードウェア候補。具体採用と互換性は未検証。電気設計・安全ゲート変更なし。

## 製品ビジョン対話3-3
本人は機体自体の既存技術混成ではなく、既存OSSドローンへのDCU搭載を希望。PD充電・電源方式など必要な差分変更は許容。[PRODUCT_VISION.md](docs/PRODUCT_VISION.md) v0.5、UX、公開機体調査、AGENTSを更新。X500/F450等の商用機体をOSS機体と混同しない。次は元の機体の飛行制御ソフトがPX4以外の場合の利用体験を対話する。PX4採用方針・電気設計・ゲートは変更なし。

## 製品ビジョン対話3-3 補足
[PRODUCT_VISION.md](docs/PRODUCT_VISION.md) v0.6に既存OSSコミュニティが自らDCU版を作りやすく受け入れやすいことを重視する本人の発言を追記。UX・比較調査・AGENTSにも反映。既存開発資産をどこまで維持するかを次の自由回答の問いとする。公開範囲・ライセンス・ファームウェア対応・電気設計・検証ゲートは変更なし。

## 所有者判断 O-07/08（2026-12-14）
PX4・ArduPilot・Betaflightおよび派生/独自FWの移植容易性、X500 v2の20A ESC級対応を本人が指定。[現行要件差分](docs/REQUIREMENTS_CURRENT.md)、[ADR-010](docs/adr/ADR-010-multi-firmware-20a.md)、[検討計画](docs/exec-plans/active/MULTI_FIRMWARE_20A.md) を新設。旧設計原本・BOM・ピン表・ゲート状態を維持。次は各FWとESC制御境界、電力/熱/寸法/コストへの影響の机上比較。回路変更・ビルド・実機検証なし。

## 所有者判断 O-09（2026-12-14）
本人は完全公開を目指し、初期Arduinoを参考にすることを指定。[公開方針](docs/OPEN_SOURCE_POLICY.md)、[調査](docs/research/EARLY_ARDUINO_OPEN_HARDWARE.md)、[ライセンス台帳](docs/LICENSE_INVENTORY.csv)、ADR-011を追加。CERN-OHL-S-2.0/BSD-3-Clause/CC-BY-SA-4.0等は提案で未適用。現在のPrivate設定、既存原本、回路、検証ゲートを変更せず。公開前に権利・秘密・履歴・検証状態を確認し本人承認を得る。

## 所有者判断 O-10（2026-12-14）
[PRODUCT_VISION.md](docs/PRODUCT_VISION.md) v0.9にコミュニティによる低価格化・高度用途・未対応サイズへの発展、DCUの中心性という本人の原文を保存。公開方針・所有者判断・設計原則・AGENTSに反映。次の問いは公式基板と互換/派生基板の関係。具体ライセンス・商標・公開時期・公式製品定格・回路・検証ゲートは変更なし。

## 所有者判断 O-11（2026-12-14）
[PRODUCT_VISION.md](docs/PRODUCT_VISION.md) v0.10に本人回答「共通規格・開発プラットフォームにまで発展させたい」を記録。[PLATFORM_STRATEGY.md](docs/PLATFORM_STRATEGY.md)、ADR-012を新設し、公式基板と共通規格の区別を検討事項として整理。現行定格、設計データ、ライセンス、Private設定、安全ゲートは変更なし。次の対話は初期製品の価格目標。

## 価格の対話 O-12（2026-12-14）
[PRODUCT_VISION.md](docs/PRODUCT_VISION.md) v0.11に本人回答「5万円」を記録。機体全体の初回製作費と暫定解釈し、対象範囲・基板単体価格は確認待ち。原価・既存設計・ゲートは変更なし。

## 価格の対話 O-13（2026-12-14）
本人回答「10ドル」を完成統合基板の理想販売価格として[製品ビジョン](docs/PRODUCT_VISION.md) v0.12に記録。[価格目標・原価戦略](docs/COST_TARGET_STRATEGY.md)を新設。旧BOMの数量×単価を集計した結果、部品のみ16516〜38196円、PCB/実装等込み20816〜61696円。現行見積ではない。初回販売か長期量産目標かは確認待ち。回路・BOM原本・安全ゲート変更なし。

## 価格の対話 O-13補足（2026-12-14）
本人回答「15ドルまで妥協する」を[製品ビジョン](docs/PRODUCT_VISION.md) v0.13に原文保存。理想10 USD・許容上限15 USDの価格目標として原価戦略・現行要求・所有者判断・設計原則・AGENTSを更新。達成時期・採算性は未確認。旧BOM・回路・安全ゲートは変更なし。

## 対話5-4 / O-14（2026-12-14）
本人の無線規格の拡張希望を製品ビジョンv0.14、所有者判断、現行要求、設計原則、AGENTSに反映。[初期普及の比較調査](docs/research/EARLY_ADOPTION_BENCHMARK.md)と[無線拡張構想](docs/WIRELESS_INTEROPERABILITY.md)を追加。初期普及策・無線分担は提案。回路・価格目標・原本・安全ゲートは変更なし。最新コミットのCIは別途確認。

## 対話5-5 / O-13訂正・O-15（2026-12-14）
本人回答を[製品ビジョン](docs/PRODUCT_VISION.md) v0.15に保存。初期対象を学生・ライトな電子工作愛好家とし、専門ドローン開発者・研究者は後期対象。価格は100〜150 USD程度、可能なら30 USD程度。旧10〜15 USDを撤回済みと明記し、原価戦略・現行要求・無線・普及比較・UX・設計原則・AGENTS等の現行記述を同期。5万円の初回機体予算は変更指示なし。達成時期・採算性・販売条件・年齢層・具体的な普及方法は未確定。回路・旧BOM・安全ゲートは変更なし。
