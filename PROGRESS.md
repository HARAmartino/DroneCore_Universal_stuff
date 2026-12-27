# 作業引き継ぎ
更新: 2026-12-28（最新基準: ADR-014 / 要件v0.2承認済み / REV-A-01〜03.5完了 / REV-A-04・O-09準備完了）。

- **現行主力基準（ADR-014 / 候補D）**: `STM32H743VIT6`（LQFP100）＋ `STM32G071`×4（AM32 GPL-3.0）＋ `TI DRV8329`×4（`DRVOFF`独立遮断）＋ 4-bit microSD（`SDMMC1`）、95×65mm 6層2oz PCB、初期主力価格帯 130〜150 USD。
- **完了済みのAI設計・検証資料**: [設計要件定義書 v0.2](docs/DroneCore_Universal_設計要件定義書_v0.2.md)（オーナー承認済み）、[REV-A-02仕様](hardware/rev_a_candidate_d_spec/README.md)、[REV-A-03 KiCad 8参考設計](hardware/kicad_rev_a_candidate_d/README.md)（150部品・未配線参考配置・`kicad-cli 8.0.9` ERC 0 / DRC 0違反）、[REV-A-03.5 G1〜G8シミュレーション基盤](hardware/simulation/dcu_sim_harness/README.md)（`VIOLATED` 0件）。旧v0.1原本・v0.3 CSV・再構成KiCad（v0.3-PL0）は履歴として保全中（原ZIP未回収は変わらず）。
- **ゲート・安全状態**: **G1〜G8 全未合格、製造・通電・飛行 `HOLD`**。人間ゼロベース再設計前提（O-06）維持。

次の作業:
1. [REV-A-04 人間レビュー・KiCad対話配線・試作製造承認](docs/REV_A_04_HUMAN_REVIEW_AND_ROUTING_CHECKLIST.md): 人間による安全/電源ゼロベース検算・対話配線・試作Rev A限定サインオフ。
2. [O-09 ハードウェアOSSライセンス選定・公開準備](docs/O09_LICENSE_AND_RELEASE_READINESS.md): リポジトリは既にGitHub上でPublic状態のため、正式`LICENSE`/SPDX適用および権利・秘密確認のオーナー承認。
3. `REV-A-05`（試作最小ロット発注）→ `REV-A-06`（段階通電 Stage 1〜4・G1〜G8実測検証）。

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

## 対話6（2026-12-14）
本人回答「ユーチューブで自作してる動画を見て」を[製品ビジョン](docs/PRODUCT_VISION.md) v0.16に保存。UX・初期普及比較に動画をきっかけとする導入案を追記。動画施策は未承認、具体動画の調査は未実施。価格・回路・安全ゲート変更なし。

## 対話6-2 / O-16（2026-12-14）
本人の用途・形状・部品・拡張機構を考える楽しさとDCUをコアに機能を広げる希望を[製品ビジョン](docs/PRODUCT_VISION.md) v0.17に原文保存。UX・共通規格構想・現行要求・所有者判断・設計原則・AGENTSを同期。画像処理は拡張例で、特定機器や追加内蔵機能は未採用。開発支援・I/F・電力・定格は未確定。価格、回路、旧BOM、安全ゲートは変更なし。

## 対話6-3（2026-12-14）
本人の制御基盤というイメージと説明希望を[製品ビジョン](docs/PRODUCT_VISION.md) v0.18に保存。UXに公式FW資料と制御基盤/外部用途処理の境界案を追記。支援範囲は未承認、回路・価格・ゲート変更なし。

## 対話6-4〜6-5 / 周辺機器エコシステム調査（2026-12-14）
本人の「一般利用者が簡単に接続」「DCUは画像処理を扱わない」「邪魔をしない」「初期思想と同じ」との発言を[製品ビジョン](docs/PRODUCT_VISION.md) v0.19に原文記録。初期処理分担の再確認であり、新アーキテクチャではない。UX・共通規格構想・索引・AGENTSを同期。
[比較調査](docs/research/PERIPHERAL_ECOSYSTEM_BENCHMARK.md)を追加。Raspberry Pi/Arduino/PX4/ArduPilot/Betaflightの公開公式資料12点を参照し、公開I/F・既存ツール・第三者作例・ソフトウェアのみの検証案を整理。研究資料のblobをmanifestに追記。具体的な共通SDK/専用アプリ/追加端子・自動認識・定格・機器選定は未決、採用なし。設計原本・回路・BOM・価格・G1〜G8・製造/通電/飛行HOLDは変更なし。
次: G1資源割当・複数FW/20A級調査を継続しつつ、既存FWでの外部状態取得の非実機作例と接続資料を具体化する。今回はGitHub経由で読み書きし、ローカルで `python scripts/validate_repository.py` は実行できていない。コミット後のpush CI結果はActionsで確認。実機・SITL・ビルド・ERC/DRCは未実施。

## 対話7 / O-17（2026-12-14）
本人のオンライン（YouTube/X等）と閉じたリアルなコミュニティ（学内・授業・ワークショップの教材利用）、作品持ち寄り展示会のアイデアを[製品ビジョン](docs/PRODUCT_VISION.md) v0.20に原文保存。所有者判断、UX、共通規格構想、普及比較、AGENTSに反映。具体的な教育・展示施策や主催、専用SNS、費用、作品公開条件は未決。次の対話はDCU開発側の支援範囲。技術要求・回路・原本・価格・G1〜G8・製造/通電/飛行HOLDは変更なし。今回の変更は文書のみ。設計manifest対象外の文書更新のためmanifest変更なし。ローカル静的検証は未実施。前回コミット d58d60e のpush CI #38はsuccessを確認、今回のCIは別途確認する。

## 対話7-2（2026-12-14）
本人の利用者自身による新しい使い方・文化の創出を促進したいという希望を[製品ビジョン](docs/PRODUCT_VISION.md) v0.21に原文保存。開発元を基盤の維持者・創作の促進者とするAI提案を共通規格構想にも追記。運営形態、施策、予算、公式仕様の決定権は未決・未承認。次はコミュニティの改善提案と公式仕様の決定権の関係。文書のみ、manifest対象外。既存技術要件・価格・回路・安全ゲートを変更しない。ローカル検証未実施。

## 対話7-3 / O-18（2026-12-15）
本人のコミュニティ発改良の歓迎、継続的な取り込み、用途別派生製品の希望（対話7-5で用語訂正）を[製品ビジョン](docs/PRODUCT_VISION.md) v0.22に原文保存。対話7-2の創作促進とあわせ所有者判断O-18、共通規格構想、AGENTSへ反映。採否・互換性・版管理の方法はAI提案、未承認。次は長期利用と改版時の互換性について対話する。文書のみの更新でmanifest対象外。既存の技術要件・回路・価格・人間再設計・G1〜G8・製造/通電/飛行HOLDは変更なし。ローカル検証未実施、今回CIは別途確認。

## 対話7-4 / O-19（2026-12-15）
本人の主力DCUの互換性維持・拡張性向上、Pico/Zeroのような用途別派生製品のイメージを[製品ビジョン](docs/PRODUCT_VISION.md) v0.23に原文保存。前回AIの改版だけの解釈を補正。所有者判断・共通規格構想・設計原則・現行要件差分・AGENTSを同期。主力の単一共用・一枚統合は維持。派生仕様、具体的互換性条件、時期は未決。文書のみ、manifest対象外。回路・原価・G1〜G8・安全承認は変更なし。ローカル検証未実施、今回CIは別途確認。

## 対話7-5 / O-20（2026-12-15）
利用者の活動から生まれた需要を汲み取って派生製品の製品化を検討する本人方針を[製品ビジョン](docs/PRODUCT_VISION.md) v0.24に原文保存。現行説明・所有者判断・運用指示の用語を「用途別派生製品（製品バリエーション）」へ訂正し、主力の改版と区別。過去の発言引用・Git履歴は保全。所有者判断O-20、共通規格構想、設計原則、AGENTSを同期。具体的製品化基準はAI提案、未承認。次は主力の成立性・利用環境の検討を優先。文書のみ、manifest対象外。既存の技術要件・回路・価格・G1〜G8・製造/通電/飛行HOLDは変更なし。ローカル検証未実施、今回CIは別途確認。

## 対話8（2026-12-15、回答待ち）
本人が長期目標の参考事例を希望。[比較調査](docs/research/LONG_TERM_IMPACT_BENCHMARK.md)に5事例、公開ウェブ資料14点、目的と実績の区別、DCUへの示唆を整理。[製品ビジョン](docs/PRODUCT_VISION.md) v0.25に本人発言と未決状態を記録し、索引・manifestを更新。長期目標や新規所有者判断は未確定。既存技術要件、回路、価格、安全ゲートは変更なし。前回push CI #67のsuccessを確認。ローカル検証未実施、今回CIは別途確認。

## 対話8 / O-21（2026-12-15、回答済み）
本人の長期目的「DroneCore Universal がドローンの制作を電子工作及びモノづくりの入口に位置させたい。ドローン制作におけるあらゆる障害を取り除く中心であること」を[製品ビジョン](docs/PRODUCT_VISION.md) v0.26に原文保存し、O-21、設計原則、共通規格構想、UX、AGENTSを同期。障壁の分類や評価指標はAI提案で未決。次は制作工程別の障壁・既存要件・設計検証課題の整理を優先する。現行技術要求・価格・回路・manifest対象成果物・G1〜G8・製造/通電/飛行HOLDは変更なし。前回push CI #72 success確認済み。今回のローカル検証は未実施、CIは別途確認。

## 要件統合レビュー v0.2（2026-12-15）
[統合計画](docs/exec-plans/active/REQUIREMENTS_V02.md)に従い、[障壁分析](docs/research/BUILD_BARRIER_ANALYSIS.md)（22件、上流資料8点、優先度・担当・評価案）と[要件v0.2草案](docs/DroneCore_Universal_設計要件定義書_v0.2_DRAFT.md)（旧50ID、O-01〜21、追加候補10件、設計衝突・未決事項・作業順）を作成。旧原本と再取得した草案をJSで比較し旧要求・旧分類・旧受入50件の一致を確認（SAFは旧個別分類なし）、O-ID21・C-ID10・B-ID22を計数。索引・manifestに追加。具体策・数値受入は未承認。旧原本、現行差分、追跡表、回路・BOM、ゲート・HOLDを変更せず。局所的な文書検査のみでローカルPython静的検証、実地UX、ビルド、ERC/DRC、実機は未実施。次は本人レビューとG1/複数FW・20A級の成立性調査、代表OSS作例に基づく非実機UX評価案。新規必須要件・主要アーキテクチャの承認は別途。今回CIは最終コミットで確認する。

## 複数エージェント比較の運用導入（2026-12-15）
本人希望: 比較・調査を他エージェントにも依頼し、ChatGPT（モデル名）まとめ等を蓄積して比較しながら進める。格納・進め方の設計を委任され、先に運用を整える。OpenAI Harness engineering、Anthropic Building effective agents / multi-agent research system / long-running harnesses の公式記事4件を確認。[運用書](docs/research/MULTI_AGENT_WORKFLOW.md)、[報告テンプレート](docs/research/templates/AGENT_REPORT.md)、[比較テンプレート](docs/research/templates/AGENT_COMPARISON.md)、[R-001](docs/research/agent_studies/R-001/TASK.md)、[比較台帳](docs/research/agent_studies/R-001/COMPARISON.md)、[導入計画](docs/exec-plans/active/MULTI_AGENT_RESEARCH_SETUP.md)を追加。共通基準SHA・独立報告・モデル識別・出典/条件・不一致・人間判断を管理し、既存計画と索引へ接続。固定資料4点をmanifestに登録。比較台帳pending、技術報告0件、他サービス起動・自動連携・技術比較は未実施。今回のローカルPython検証未実施、CIは最終コミットで確認。次: R-001の独立報告を実際に収集し比較。旧要求・回路・BOM・安全ゲート・Private設定は変更なし。

## R-001 / ChatGPT（GPT-6.2）初回調査報告（2026-12-15）
[共通課題](docs/research/agent_studies/R-001/TASK.md)に従い、設計基準 e5b9ea4、課題コミット 289ac13 で[個別報告](docs/research/agent_studies/R-001/reports/ChatGPT__GPT-6.2__2026-12-15-r01.md)を作成（報告コミット 3e893ec6fd2ccdfc695abaac225613f5e6cad5af、partial）。A〜Dの比較、ST製品仕様、3FWの既存H743構成例、固定タグ/ファイルblob（一部）、価格参考・面積算術・未検証事項を記録。価格キャッシュの時点不統一、1000枚価格・重量・消費電力・全体原価・実時間成立性・Betaflight本体固定版の不足を明記。比較台帳はsingle_report。独立調査のため他エージェントへはTASKを渡し、本報告の結論は事前に共有しない。報告をmanifestに登録。回路・BOM・要求・ゲート・Private設定は変更なし。ローカルPython検証、ビルド、CubeMX、ERC/DRC、実機なし。前回運用導入CI #99 success、今回CIは最終コミットで確認。次は他モデル報告受領・根拠比較・不足項目の調査。

## R-001 / GPT-6.2 追加調査（2026-12-15）
[補足報告](docs/research/agent_studies/R-001/reports/ChatGPT__GPT-6.2__2026-12-15-r02.md)（a4e954b5f77ba84a7e4b220769d615f6ef25e5f3）を追加。r01の価格4品番を公開価格表のキャッシュで再照合、1000枚の仮定価格とパッケージ外形の感度分析を追加。H743の100/144/176ピン・UFBGA、H745ZI、H7A3II等の比較候補を確認。価格は4〜5か月前のキャッシュ、在庫・供給・正式見積・全BOM・実時間成立性は未確認。共通TASK・r01は保全、比較台帳はsingle_report、独立報告数1・同一モデル補足1。manifestへ登録。前回CI #105 success確認。今回のローカルPython検証・ビルド・実機は未実施。次は必要I/Fとパッケージ適合の棚卸し、固定版FWの比較、同条件BOM、他モデルの報告照合。回路・要求・安全ゲート・Private設定は変更なし。


## ChatGPT担当の先行・並行作業計画（2026-12-16）
本人依頼により[計画](docs/exec-plans/active/CHATGPT_PARALLEL_WORK.md)を新規作成。CP-01〜13に分割し、P0/P1/P2・状態・依存・成果物・完了条件・人間/他モデルとの担当境界を定義。次の実行単位はCP-01（既存報告・一次資料監査）とCP-02（機能分解・旧BOM棚卸し）。原価等計算基盤、共通部品、資源・FW調査、UX、検証準備を先行し、R-001の統合比較と主要構成採用は別管理。既存R-001 TASK/報告/比較台帳・要求・回路・BOM・G1〜G8・HOLDは変更なし。今回の技術調査は未実施、計画のみ。前回CI #110 success確認。ローカルPython検証未実施、今回CIは最終コミットで確認。自動実行・別サービス起動なし。

## CP-01/02 先行作業（2026-12-16）
[CP-01監査追補](docs/research/agent_studies/R-001/reports/ChatGPT__GPT-6.2__2026-12-16-r03.md)（8acdf17b7829a01e32449231073200f6deda909b、partial）を追加。公開資料を実際に再取得し、優先MCU仕様・外形・価格階段、3FWの参照blob、X500 v2表記、旧ADC候補を確認。旧調査3文書は主要出典のサンプル監査のみ、過去の閲覧履歴は保証せず残り未監査。価格は4〜5か月前のキャッシュ、G474在庫0/購入上限、G071在庫228等は過去表示、現在の供給/見積ではない。固定版Betaflightペア、RM詳細、AM32版等は未完。比較台帳はsingle_report・独立1/追補2。
[CP-02機能台帳](docs/research/FUNCTION_BLOCK_INVENTORY.md)と[旧BOM対応CSV](design_data/legacy_bom_function_map_v0.1.csv)を作成。24行9列・RefDes一意、12ブロック、販売表示2行/予算22行、旧部品費16516〜38196円・PCB/実装込み20816〜61696円をJS集計で再確認。元の各列と数量を保持し、一式・複合・構成依存・共通機能を区別。現行重量/電力/価格は未確認。CP-02完了、CP-01部分実施、CP-03 ready。固定成果3点をmanifest登録。旧報告・旧BOM・共通TASK・回路・要求・G1〜G8/HOLD・Private設定変更なし。ローカルrepo検証未実施、今回CIは最終コミットで確認。次はCP-03の計算入力形式・集計とテスト、CP-01残件をCP-05/06と連携。


## CP-03 原価・重量・電力の比較基盤（2026-12-16）
[比較形式](docs/research/BOM_COMPARISON_FORMAT.md)、[Python CLI](scripts/bom_compare.py)、[回帰/合成テスト](scripts/test_bom_compare.py)、[合成CSV](docs/research/templates/BOM_COMPARISON_INPUT.csv)を作成。27列、数量/通貨/日付/価格階段/根拠、per_unit/per_batch、カテゴリ/ブロック別、unknown/na、coverage重複検出、電力境界・動作条件を管理。未知値は部分和のみ、完全性は列挙行限定。旧24行を回帰し、部品費16516〜38196円・旧合計20816〜61696円、質量/電力各23行unknown・ASSY naを確認。合成100/1000枚、NRE按分、異常入力等をテスト。静的validatorに追加チェックを接続、既存チェック・安全条件は維持。CI #126でバッチ費の小数末尾表示の文字列比較により1件失敗、数値比較と直接除算へ修正。#129（082c815、job 152645867334）の実ログで新規11/既存8テスト合格、静的検証成功。固定4成果をmanifestへ登録。ローカルrepo検証未実施、最終CIは別途確認。入力形式・分類はAI参考案で現行価格/重量/電力の新規調査・正式見積・回路/実機・他モデル実データ投入なし。CP-03完了、CP-04 ready。次: 共通部品の一次資料調査・候補比較。R-001 TASK/報告、旧BOM、要件、G1〜G8/HOLDは変更なし。


## CP-04 共通部品・機能統合調査 r01（2026-12-16）
[ChatGPT（GPT-6.2）報告](docs/research/ChatGPT_GPT-6.2_CP-04_COMMON_COMPONENTS_2026-12-16.md)・[22候補台帳](design_data/common_component_candidates_v0.1.csv)・[センサー部分原価CSV](design_data/common_sensor_cost_scenarios_v0.1.csv)を作成。TI/TDK/Bosch/Espressif/JST等の公開製品情報・参照設計概要を調査、PDF/回路詳細は未解析。1〜4S統合充電ICは6S候補を満たさず主力直接置換を保留。C5-MINI本体面積、3.3V CAN、IMU2個維持の3構成を比較。DigiKey過去表示4品番の価格/在庫を記録し、3センサー品番の100/1000枚仮定をCP-03形式20行・6シナリオに投入、支持部品費/重量/電力はunknown。価格は約4〜5か月前のキャッシュで3センサー在庫0の表示、現在庫・正式見積ではない。Python追加回帰テスト実装、既存検査・manifest更新。CP-04部分実施、旧BMP388/DPS310比較・他候補の同条件価格/重量/電力・供給・端子定格・FW/安全適合は残件。CP-05/06へつなぐ。旧BOM・R-001 TASK/報告/比較台帳・回路・要件・ゲート・Private設定は変更なし。ローカルrepo検証なし、CIは最終コミットで確認。製造・通電・飛行HOLD。


## CP-05 MCU資源・パッケージ調査 r01（2026-12-16）
[ChatGPT（GPT-6.2）報告](docs/research/ChatGPT_GPT-6.2_CP-05_MCU_RESOURCES_2026-12-16.md)・[103信号比較CSV](design_data/cp05_legacy_signal_package_audit_v0.1.csv)を追加。ST公式 pin data commit 45c0459（CubeMX6.19.0 subset）を固定、6H7とG474のXMLを取得。旧v0.3 176行の番号/名前は正規化後全一致、使用I/O103（局所48/共通55）・予備37、旧39AF/18ADC群の存在を照合。100ピンH743は旧契約そのままでは不足、144ピンは再配置が条件、BGA140 I/O、H745ZI99/H747II114。H747と旧176の同番号同名は6/176。G474RE52 I/Oに旧48局所+4通信仮定で余裕0。PA0/PA1はXMLでADC1のみ正入力記載。3FWの既存タイマー/ADC/DMA設定を参照し競合検証に引継ぎ。正式DS/RM/errata・再配置・全資源所有権・時間予算・ビルドは未完、PDFスクリーンショット取得失敗。CP-05部分実施、G1チェック未変更。固定2成果をmanifest登録。旧要求、BOM、ピン表、R-001 TASK/比較台帳、回路、安全状態は変更なし。ローカルrepo検証なし、今回CIは最終コミットで確認。次: CP-06とCP-05/01/04残件。製造・通電・飛行HOLD。


## CP-06 FC・ESCファームウェア再利用調査 r01（2026-12-16）
[ChatGPT（GPT-6.2）報告](docs/research/ChatGPT_GPT-6.2_CP-06_FIRMWARE_REUSE_2026-12-16.md)・[上流参照台帳](design_data/cp06_upstream_source_inventory_v0.1.csv)を作成。29取得ファイルのrepo/ref/path/blobを記録。PX4 v1.16.0のTIM8 HRT/1920K Flash領域、ArduPilot Copter-4.6.3の128KB予約、Betaflight 4.5.2の本体/リンカー・config機構（18e0321とのビルド未確認）、3FWのICM42688P・DShot・ログ媒体例を照合。AM32 v2.22 G071とBluejay v0.21.0 EFM8を固定refで比較、Bluejayライセンスファイル未取得、NuttX/ChibiOS gitlinkはツールエラー。各ルートライセンス・配布条件の未確認範囲を記録。Flash領域≠実使用量、RAM/CPU負荷・ビルド・全機能/安全適合はunknown。CP-06部分実施、次はCP-07先行資料調査とCP-04/05/06残件。固定2成果をmanifest登録、前回CI #151 success、今回CIは最終コミットで確認。ローカルrepo検証・実機なし。R-001 TASK/比較台帳、旧資料・回路・要求・安全ゲート・Private設定は変更なし。製造・通電・飛行HOLD。


## CP-07 電源・充電・保護 r01（2026-12-16）
[ChatGPT（GPT-6.2）報告](docs/research/ChatGPT_GPT-6.2_CP-07_POWER_CHARGING_2026-12-16.md)・[3 IC部分原価](design_data/cp07_charging_partial_cost_v0.1.csv)・[電力感度CSV](design_data/cp07_charge_power_sensitivity_v0.1.csv)を作成。TI PMP41100/PMP41062の試験報告抽出本文で寸法・仕様・測定例を確認（PDF画像取得失敗、回路/BOM詳細未解析）。60W受電と電池側電力の区別、補助負荷2/5/10Wと効率85/90/95%の9仮定、中央例49.5W/充電経路損失5.5Wを算術確認。価格は4〜8か月前の非同時点キャッシュで100/1000枚の3 IC部分和1418.280/1266.140円、4費用項目・全重量/電力unknown。旧FB05/06 2684〜5804円と8〜18g旧推定は現行見積でない。電池適合/独立停止/配電・熱/ユーザー表示のレビュー項目を記録。追加Python回帰テスト2件、manifest同期。CP-07部分実施。次はCP-08の部分比較・CP-09/10、CP-04/05/06/07残件。前回CI #159 success、今回CIは最終コミット確認。ローカルrepo検証・実機・部品採用・回路・要求・R-001基準/比較台帳・安全状態の変更なし。製造・通電・飛行HOLD。


## CP-08 構成別製品全体比較 r01（2026-12-16）
[ChatGPT（GPT-6.2）報告](docs/research/ChatGPT_GPT-6.2_CP-08_INTEGRATED_COMPARISON_2026-12-16.md)・[統合暫定BOM](design_data/cp08_integrated_partial_bom_v0.1.csv)・[販売価格感度CSV](design_data/cp08_sale_price_sensitivity_v0.1.csv)を追加。基準548d69eの既存資料のみ再利用（新規外部価格/為替取得なし）。A〜D×100/1000枚、12機能ブロック、244行。1000枚既知部分和A4940.25231/B4786.27000/C5981.01231/D6319.92431円、各24行unknown、100枚は無線価格を含むため数量間の範囲差を明記。仮想レート130/150/170円、製造費配分率60/70/80%、販売価格30/100/150USDの108条件で残予算を計算。30USDは全条件負、100/150USD達成は未証明。MCU本体面積・小型候補・3FW・安全/熱/機体適合を区別。旧BOM価格や旧重量試算を転用せず、全体原価・重量・電力はnull。追加Python回帰テスト2件・manifest同期。CP-08部分実施、次はCP-09/10、CP-04〜08のESC電力段・配電/端子・安全・量産費などの残件。前回CI #169 success、今回CIは最終コミットで確認。ローカルrepo検証・実機・採用・R-001比較・要求・安全状態の変更なし。製造・通電・飛行HOLD。


## CP-09 既存機体適合・初心者UX r01（2026-12-16）
[ChatGPT（GPT-6.2）報告](docs/research/ChatGPT_GPT-6.2_CP-09_AIRFRAME_UX_2026-12-16.md)・[機体別差分台帳](design_data/cp09_airframe_compatibility_v0.1.csv)を追加。公開Web本文/検索結果・固定GitHub refを取得。devFrame 300/450を同一基板の優先調査候補、TBS Source One V6 5inchを小型境界、X500 v2を商用比較、Flix旧版/CrazyflieをUX参考に区別。devFrameの固定README CERN OHL v1.2とローリング文書v2.0の相違、TBS/Flix固定ライセンス取得失敗、RC1と450ガイドの版対応未確認を記録。QGC/Betaflightの公開資料を確認したがDCU・固定FWでのスマホ操作は未確認。AIなしの非実機UX課題8件・評価指標・総費用/工具の区分を提案。全機体のCAD・機械/電気適合・実地UX・総費用は未取得、採用なし。CP-09部分実施、次はCP-10・CP-08/09残件。固定2成果をmanifest登録。前回CI #178 success、今回CIは最終コミット確認。ローカルrepo検証・実機なし。旧BOM・回路・要求・R-001 TASK/比較台帳・安全状態・Private設定は変更なし。製造・通電・飛行HOLD。


## CP-10 調査受付・未決事項の検証ハーネス（2026-12-16）
[ガイド](docs/research/RESEARCH_AUDIT_GUIDE.md)、[受領JSON](project/research_intake.json)、[未決JSON](project/research_open_items.json)、[CLI](scripts/research_audit.py)、[テスト](scripts/test_research_audit.py)を追加しmanifest登録。R-001初回1・追補2、申告上独立1モデル、single_reportを構造確認。CP-01〜09主要残件12項目、既存open H-01〜13の13件を要求・ゲート・CP・根拠・必要証拠へリンク。task/版/基準・報告blob/index・メタデータ・親/役割・比較表/独立数・参照/状態を検査し、異常入力を拒否する14テスト（実データ回帰含む）を追加。既存validatorに追加分類research_audit。CI #191（e00fec8、job 152695229468）実ログで14新規/16 BOM/8既存テストと静的検証合格を確認。提出commitの存在/原文までは自動照合せず形式と記載一致のみ、独立性・出典真偽・要求対応の意味・全矛盾は人間レビュー。新規外部調査、ローカル全repo検証、ビルド、実機なし。CP-10初回ハーネス完了、次CP-11環境確認と残件。元R-001 TASK/報告/比較、旧BOM、要求、ゲート、Private設定変更なし。製造・通電・飛行HOLD。最終CIは別途確認。


## CP-11 基準ビルド可否・ELF証拠採取 r01（2026-12-16）
[報告](docs/research/ChatGPT_GPT-6.2_CP-11_BUILD_FEASIBILITY_2026-12-16.md)、[ELF CLI](scripts/elf_evidence.py)、[テスト](scripts/test_elf_evidence.py)を追加しmanifest登録。実環境: Python3.13.5、Git2.47.3、host GCC14.2.0/readelf2.44。ARM GCC/size、Docker/PodmanはPATHなし。git ls-remoteはgithub.com名前解決失敗。固定上流6ファイルと公式ガイドで4FWの入口・依存差を確認。一般ホストELFのコンパイル/readelf/size実行（x86-64、FWではない）。CLIはLOAD情報とハッシュをJSON化、Flash/RAM使用・実行余裕はnull。既存validatorにelf_evidence追加。CI #201（9339bb9、job 152701982650）実ログで新規6・調査14・BOM16・既存8の44テストと静的検証合格。実FWビルド/SITL・全依存固定・DCU移植・ローカル全repo検証・実機なし。CP-11部分実施、RISK-02 open、CP-12/13待機。次はCP-01/04〜09の独立残件。要求・R-001・安全状態は変更なし。製造/通電/飛行HOLD。最終CI別途確認。


## CP-04/08 第2巡原価調査 r02 追記（2026-12-16）
[報告](docs/research/ChatGPT_GPT-6.2_CP-04_08_COST_ROUND2_2026-12-16.md)・7品番価格台帳・統合BOM v0.2・108価格感度・12実装費感度を登録済み。8f1ed90のCI #216（job 152708686197）実ログで47テストと静的検証合格を確認。価格・実装費は参考、完成原価未確定。

## CP-04/07/08 電力系価格境界 r03（2026-12-16）
[報告](docs/research/ChatGPT_GPT-6.2_CP-04_07_08_POWER_COST_BOUNDARY_2026-12-16.md)・[未確認費用台帳](design_data/cp08_power_cost_boundary_v0.1.csv)を追加。Holybroの公開販売情報を取得（ESC検索結果のみ、直接取得失敗、PDB本文取得）。市販品の参考販売価格と旧予算を現行原価から分離。旧ESC予算3320〜9000円は歴史資料。13分類・18未確認行を統合BOM v0.2の8シナリオにJS照合、重複なし。v0.2・既存要求・R-001・安全状態変更なし。正式見積・部品選定・ローカル全repo検証・実機なし。RISK-03/05/09 open。製造・通電・飛行HOLD。最終CI別途確認。

## CP-04/07/08 製造費の引継ぎ調査 r04（2026-12-16 / Kimi K3.1）
[Kimi報告](docs/research/Kimi_K3.1_CP-04_07_08_MANUFACTURING_COST_2026-12-16.md)・[裸PCB6条件](design_data/cp08_bare_pcb_cost_sensitivity_v0.1.csv)・[Standard PCBA12条件](design_data/cp08_assembly_fee_sensitivity_v0.2.csv)・[Programming/FCT8条件](design_data/cp08_program_test_fee_sensitivity_v0.1.csv)・[算術テスト](scripts/test_manufacturing_cost_evidence.py)を追加しmanifest登録。JLCPCB公開見積で50×70、70×70、100×70 mm・4層・100/1000枚を比較し、表示費目・面積・固定費・数量の関係を保存。旧実装費v0.1を保全し、更新公開料金表を別版v0.2とした。Programming/FCTは概算固定費と仮定時間の式検証に限定し、裸PCB電気検査・書込み・FCT・飛行機能合格を分離。公開表示値はDCU正式見積・完成原価ではなく、統合BOM v0.2・販売価格感度・費用境界台帳の既知部分和は変更していない。Python 3.12.12で新規3テスト合格。索引・計画・scripts READMEを更新し、validatorの`manufacturing_cost`へ接続。ローカル全repo検証・ERC/DRC・実FWビルド・実機・正式見積・発注は未実施、既存回帰を含む全体静的検証は最終コミットのCIで確認。今回の調査単位は完了、CP-04/07/08全体は部分実施。RISK-03/05/09 open、G1〜G8未合格、製造・通電・飛行HOLD。R-001独立報告数・比較台帳は変更せず、Kimiの独立比較は別工程。

## CP-11 PX4固定版基準ビルド r02（2026-12-20 / Kimi）
[再現手順書](firmware/baselines/px4-v1.16.0-fmu-v6c/README.md)、工具`Dockerfile`、`build-info.json`、保存物検証器、5成果物、全証拠を追加し、baseline 40ファイルをmanifest登録。PX4 `v1.16.0` commit `6ea3539157ca358c70a515878b77077af7d4611d`、NuttX commit `886acbbdb4f061e5c0ce1a76afbcfa7cb7df9849`、target `px4_fmu-v6c_default`を固定。PX4/NuttXともstatus/diffなし、再帰サブモジュールcommitを保存。

工具はColima `dcu-px4` / QEMU / `linux/amd64`のUbuntu 24.04.5、ARM GCC/G++ 13.2.1、binutils 2.42、Python 3.12.3、CMake 3.28.3、Ninja 1.11.1。Image ID `sha256:c4cceb8fd5f221b8c8d5b4efb6954a7a97ca727e202370fc12bb664d7f6036d0`と観測base digestを記録。初回は浅いNuttX履歴に版タグがなく`IndexError`で失敗。tag取得後はcommit不変のまま`06b_fmu_v6c_build.log`で終了コード0、ELFリンクとPX4生成を確認。`10b`/`11b`はそれぞれ`10`/`11`の補正版で、初回・補正前ログも保全。

保存物はELF 44,611,160 bytes、MAP 7,944,276 bytes、PX4 1,801,252 bytes、FC BIN 1,916,364 bytes、PX4 I/O BIN 40,160 bytes。`verify_artifacts.py`で5件のサイズ/SHA-256、ELF証拠、`board_id=56`・`magic=PX4FWv1`・`git_identity=v1.16.0`・固定`git_hash`、metadata、`image_size`、base64+zlib展開したpackage画像とBINの完全一致を確認。初回の生base64比較で圧縮形式の見落としを検出し、実物に合わせて検査を修正後、最終合格。`python3 scripts/validate_repository.py`も合格（manifest 112件、42テスト中41件合格・ホスト工具不在の1件skip）。証拠原本の末尾空白は整形せず、作成・編集文書のdiff checkは別途確認。

リンカー集計FLASH 1,916,364 B/1920 KiB（97.47%）、AXI_SRAM 61,964 B/512 KiB（11.82%）は既存ボードのこのビルドの静的配置情報。ELF/LOAD単純合算をFlash/RAM実使用量とせず、実行時スタック・ヒープ・最悪負荷は未検証。APT依存は全固定していないため将来のbyte-for-byte一致は保証しない。

今回の引継ぎ単位は完了、CP-11全体はDCU移植・資源所有権・SITL等が残るため部分実施。DCU対応完了・G1/G3合格ではない。実機書込み・通電・飛行は未実施、G1〜G8未合格、製造・通電・飛行HOLD、要求・R-001は変更なし。作業後のColima `dcu-px4`は停止、残存コンテナなし、Docker Desktop設定は変更していない。次はこのbaselineを基準にDCUボード定義とADC/TIM/DMA/IRQ/GPIO所有権を設計・検証。GitHub Actionsの最終結果と浅いcloneからの再取得確認はpush後に実施する。


## DCU H743ボード定義・資源所有権監査（2026-12-23 / Kimi）
[専用計画](docs/exec-plans/completed/DCU_H743_RESOURCE_AUDIT.md)と[監査README](firmware/dcu/h743-review/README.md)を作成し、ボード定義JSON、103使用I/O表、ADC/TIM/DMA/IRQ 127行、資料台帳、専用検査を追加。作業基準は`bbb20b533ad1fa5b3c0bb25ebd65933708e2b3ff`。PX4 `6ea3539157ca358c70a515878b77077af7d4611d`、NuttX `886acbbdb4f061e5c0ce1a76afbcfa7cb7df9849`、ST DS12110 Rev 11・RM0433 Rev 9を固定して照合。

12 PWM/18 ADC/39 AFの一致、PA0/PA1のADC1-only、TIM3/TIM4のDMAMUX1要求23〜28/29〜32、ADC3のDMAMUX1=115/DMAMUX2=17を確認。TIM8-HRT、ADC3-only 10入力、旧M1_PWM_B=PA9と現行PE11の差異、TIM3/TIM4の能力、USB VBUS等8件の競合/未決を明示。DMAストリーム、RAM/Cache、IRQ優先度、ADC群/トリガー/変換時間、HRT、クロック、board ID、USB VID/PIDは未割当またはTBD。`buildable=false`で、実装可能なPX4 portとはしていない。

専用13検査合格。全体`python3 scripts/validate_repository.py`は54件合格・ホスト工具不在の1件skip、manifest 117件で合格。5設計成果をmanifest登録。旧v0.3表、旧要件、回路、BOM、R-001、G1〜G8、製造・通電・飛行HOLDは変更なし。DCUビルド、CubeMX、実機、通電、飛行、ERC/DRC、実時間・安全証明は未実施。次はTIM8/HRT解消、ADC時間予算、DMA/IRQ割当と同時負荷評価。今回の変更はローカル保存・stageまでで、commit/pushは未実施。

## CP-12 R-001 5報告受付登録・統合比較（2026-12-23 / 調整役 Antigravity・Gemini）
5サービス7報告（ChatGPT GPT-6.2 r01〜r03、Kimi K3.1、Antigravity Claude Opus 5.5、Antigravity Gemini、Sakana Chat）を[受領台帳](project/research_intake.json)と[artifact_manifest.json](project/artifact_manifest.json)（新規6件追加）へ登録し、[COMPARISON.md](docs/research/agent_studies/R-001/COMPARISON.md)を`review_ready`へ更新。`declared_independent_model_count=2`（OpenAI GPT-6.2、Anthropic Claude Opus 5.5；ほか3報告は`disclosed_exposure`または`unknown`のため自動計上外として併記・照合）。既提出報告の原本を保全したままバッククォート付きメタデータ値を受理できるよう`scripts/research_audit.py`へ`unquote_code`を追加し、更新2ファイルのblob SHAをmanifestへ同期。

全5報告で「3FWの標準ESC境界はDShot/PWMであり、FC直接転流（A/B）は3FW個別移植・実時間検証の負担が過大」「独立ハードウェア安全遮断と20A定義は全候補で未確定」「現行フル仕様での30 USD販売は困難」の方向が一致。統合提案は**候補D（同一1枚PCB上 FC H743 + 独立ESC MCU×4、DShot境界）**を第一比較基準候補、Cを次点、A/Bを保留とし、不一致・残件8件（DISC-01〜08）とオーナー判断4項目を整理。技術採用は未承認、RISK-12は`open`維持、G1〜G8未合格、製造・通電・飛行HOLD。ローカルWindows環境で`python`/`py`が起動不可のため`scripts/validate_repository.py`は未実行、push後のGitHub Actions CIで確認する。次はオーナーによる主要アーキテクチャ・20A定義・価格段階の判断（CP-13接続）と、G1/G8/CP-08の技術検証。

## オーナー判断確定（O-22〜O-26 / ADR-013）と CP-13 着手準備（2026-12-26）
R-001 統合比較（`COMPARISON.md`）の4論点および多発機・2台運用についてオーナーと対話し、[ADR-013](docs/adr/ADR-013-architecture-d-x500-pricing-gpl.md)、[OWNER_DECISIONS.md](docs/OWNER_DECISIONS.md)（O-22〜26）、[REQUIREMENTS_CURRENT.md](docs/REQUIREMENTS_CURRENT.md)、[DECISIONS.md](docs/DECISIONS.md)、[INDEX.md](docs/INDEX.md)、[CHATGPT_PARALLEL_WORK.md](docs/exec-plans/active/CHATGPT_PARALLEL_WORK.md)、および [CP-13 統合設計計画](docs/exec-plans/active/CP13_CANDIDATE_D_INTEGRATED_DESIGN.md) を作成・更新した。
- **O-22（主要構成）**: `ESC-002`（ESC用MCUゼロ）に固執せず「ESCをFCと同じ1枚基板に乗せる」ことを本質と確認。**候補D（FC `STM32H743` ＋ 独立ESC MCU×4、内部DShot境界＋外部ハードウェア安全遮断）** を第一比較基準候補へ、C/A/Bを保留。
- **O-23（20A級基準）**: 「Holybro X500 v2 を問題なく動かせるか」を実用基準の一つに設定。6S同時20A連続は必須とせず、3S/4S/6S別の許容上限をCP-07/G5で定義・検証。
- **O-24（価格段階）**: **30 USD 目標** は初期主力から切り離して後ほど検討（将来量産・派生製品 O-19/20）、初期主力はビジョンを満たす **100〜150 USD 程度** に集中。
- **O-25（ESC FWライセンス）**: AM32 等の **GPL-3.0** 前提（出荷時書込み・ソース提供・再書込み手順公開）を承認。ハードウェア原本ライセンス・Private公開操作は別途承認を維持。
- **O-26（多発機・2台運用余地）**: 内蔵4系統を維持しつつ、外付けESC拡張用の予備AUX出力（PWM/DShot×4ch等）・FDCAN（DroneCAN）、および **DCU 2台運用（オクタ化／冗長化）をハードウェア的に可能にしておく** 配慮（ボード間通信・外部安全インターロック・電源逆流防止等）を G1/G8/CP-07 の検討項目へ組み込む（初期の二重冗長専用FW開発は必須としない）。
- 旧原本・旧v0.3ピン表・旧BOM・R-001報告/COMPARISON・`research_open_items.json`（RISK-12 `open`）は保全。G1〜G8未合格、製造・通電・飛行HOLD。次は `CP13-01`（候補D向け 100p/144p H743 資源・AUX/FDCAN/インターロック割当）および `CP13-02`（独立ハードウェア安全遮断・ゲートドライバ比較・2台連携ハードウェア要件）から順次実施する。

## CP13-01 候補D（100ピン/144ピン）H743資源割当レビュー（2026-12-26）
`81c5366` を `origin/main` へ push した上で、[CP13-01 候補D資源レビュー](firmware/dcu/h743-candidate-d-review/README.md)（`board_definition_candidate_d.json`, `pinout_candidate_d_100p_144p.csv`, `dma_tim_irq_allocation_candidate_d.csv`, 7自動検査）を作成し、4設計成果物を `artifact_manifest.json` へ登録、`scripts/validate_repository.py` へ接続した。
- ST公式 `STM32_open_pin_data`（`45c04599...`: `STM32H743VITx.xml`, `STM32H743ZITx.xml`, `GPIO-STM32H747_gpio_v1_0_Modes.xml`）および固定 `PX4/NuttX` `stm32h7x3xx_dmamux.h`（`886acbbd...`）と照合し、**LQFP100（`STM32H743VIT6`、82 I/O）に全73信号が競合ゼロで収まること（予備9 I/O）**、および LQFP144（`STM32H743ZIT6`、114 I/O）が100%互換上位構成（予備41 I/O）であることを確認。
- 内部ESC×4を `TIM1 CH1..4`、O-26 外部AUX×4を `TIM4 CH1..4` に配置し、**`TIM8` を PX4 HRT 用に完全フリー化（C-01解消）**。FC側アナログは **`ADC1` 4ch のみ（C-02解消、`PC2_C`/`PC3_C` 回避）**、`PA9` を USB VBUS 専用化（C-04解消）。O-26 向けに `FDCAN1`/`FDCAN2`・`UART7`・`EXT_INTERLOCK_OUT/IN` を確保。
- DMA1/DMA2 全16ストリーム（`TIM1_CH1..4` BDShot 4ストリーム、`TIM4_UP`、`SPI1`/`SPI4`/`SPI3`、`ADC1`、`USART1/2/3`）と9 EXTIライン（0/3/4/5/8/9/11/13/15）を重複ゼロで候補割当。`BDMA` 8ch は予備温存。
- `buildable=false`・`review_only=true`、旧 `h743-review`・旧v0.3表・G1〜G8未合格・製造/通電/飛行 HOLD を維持。残件は D-Cache/MPU・NVIC優先度・実ビルド（`CP13-04`）と独立安全遮断・2台電源/インターロック回路（`CP13-02`）。次は `CP13-02`。
- **O-27 追記（2026-12-26）**: 将来の低価格版（30 USD級）・1S/2S対応版・クアッド特化型等の派生型を作りやすくしておく本人方針を [OWNER_DECISIONS.md](docs/OWNER_DECISIONS.md)（O-27）と [CP-13計画](docs/exec-plans/active/CP13_CANDIDATE_D_INTEGRATED_DESIGN.md) へ反映。現行の候補D（内部DShot境界＋100p/144p互換）構造を維持し、コア層と差し替え/間引き（DNP）可能層の分離を `CP13-02` 以降で意識する。

## CP13-02 候補D ESC MCU・ゲートドライバ比較・独立安全遮断・2台/派生境界レビュー（2026-12-26）
[CP13-02安全レビュー](hardware/safety/cp13_02_candidate_d_safety/README.md)（`esc_mcu_gate_driver_comparison.csv`, `fmea_and_fault_injection_plan.csv`, `dual_dcu_and_modular_boundaries.json`, 4自動検査）を作成し、4成果物を `artifact_manifest.json` へ登録、`scripts/validate_repository.py`（`cp13_02_safety`）へ接続した。
- **DISC-01（ESC MCU）**: `STM32G071G8U6/GBU6`（AM32 GPL-3.0 主要上流・ST供給網）を第一比較基準、`AT32F421` を低価格派生代替、`EFM8BB21` を1S/2S超小型派生参考として整理。
- **DISC-02（ゲートドライバ・独立遮断）**: **`TI DRV8329`**（4.5–60V、4×5mm=80mm²/4基、TI 1kU参考 $1.355×4=$5.42、**専用独立遮断 `DRVOFF` 最大2.2 µs**、内蔵 `VDS_OCP`/`SEN_OCP`/1×CSA/`nFAULT`）を主力第一安全比較基準として抽出。`DRV8323H`（6×6mm=144mm²、$5.63）より小型・安価で外付安全/OCP不要。`DRV8300D`＋外付 `GVDD` 遮断/OCP は O-27 低価格派生候補として分離。
- **FMEA・O-26・O-27**: 12故障モード（`FMEA-01`〜`12`：`SAFE_PERMIT -> DRVOFF` 独立WDT、`CHG-004` 充電中ハードウェア禁止、`NET-004` 通信断非ハードカット、O-26 2台DCUインターロック切替＋理想ダイオード電源逆流防止、O-27 3層モジュラー/DNP境界）を定義。全件 `unverified_review_only`、G1〜G8未合格、製造・通電・飛行 HOLD 維持。

## CP13-03 / CP13-04 / CP13-05 完了 — オーナー判断・次フェーズ移行ゲート到達（2026-12-26）
`CP-13` の残全件（`CP13-03`〜`05`）を完了し、新規設計成果物を `artifact_manifest.json` へ登録、全自動検査を `scripts/validate_repository.py` へ接続した。
- **CP13-03（電力・熱・充電）**: [hardware/power/cp13_03_x500_power_thermal/README.md](hardware/power/cp13_03_x500_power_thermal/README.md) を作成。X500 v2（4S）基準で 12A/ch連続（計48A）・20A/ch 10秒バースト（計80A、パワー段損失19.60W試算）、6Sは10A連続/16Aバーストへディレーティング（O-23）、1S–2Sは主力対象外（O-27派生枠）と定義。H-11（`PA9` 5V分圧専用 vs `PD2` PD状態 vs `HW_CHG_ACTIVE` 独立遮断）と6層2oz PCB・XT60・20Aロック式モーターコネクター候補を整理。
- **CP13-04（3FW＋AM32固定版・GPL-3.0）**: [firmware/dcu/cp13_04_multi_fw_am32/README.md](firmware/dcu/cp13_04_multi_fw_am32/README.md) を作成。PX4 `v1.16.0`・ArduPilot `Copter-4.6.3`・Betaflight `4.5.2`+`18e0321`・AM32 `v2.22` の固定コミット/ライセンスSHAを照合し、`MatekH743` と `CP13-01` の `TIM4`/`USART6`/`SPI1+SPI4` 一致を確認。GPL-3.0配布要件（ソース提供・RDPロック禁止・USBパススルー）と5MCU底面SWDポゴパッド方針を定義（ARM GCC不在のためDCU実ビルドは未実施）。
- **CP13-05（100〜150 USD 採算性・BOM v0.3）**: [docs/research/CP13_05_CANDIDATE_D_BOM_COST_ANALYSIS.md](docs/research/CP13_05_CANDIDATE_D_BOM_COST_ANALYSIS.md) と `cp13_05_candidate_d_bom_v0.3.csv`（`bom_compare.py` 合格）を作成。1,000枚時の既知主要IC部分和は **7,498.51 JPY（約\$49.99）**。150円・60%配分で **150 USD 目標なら残余予算 6,001 JPY（\$40.01）**、**100 USD 目標なら 1,501 JPY（\$10.01）** と算出。
- **状態**: `CP13-01`〜`05` のAI机上設計・検証パッケージ完了。G1〜G8未合格、製造・通電・飛行 **HOLD**、人間によるゼロベース再設計（O-06）前提を維持。次はオーナー判断ゲート（100p vs 144pパッケージ、130〜150 USD帯許容 vs 機能削減、v0.2要件書確定、KiCad正式回路/PCB着手または人間再設計開始、O-09ライセンス/公開時期）。

## ADR-014 初期主力基準構成の確定（O-28〜29 / 4-bit microSD 反映、2026-12-27）
オーナー判断（O-28〜29）に基づき、[ADR-014](docs/adr/ADR-014-mainline-baseline-100p-drv8329-microsd-130-150usd.md) を作成し、[OWNER_DECISIONS.md](docs/OWNER_DECISIONS.md)、[REQUIREMENTS_CURRENT.md](docs/REQUIREMENTS_CURRENT.md)、[DECISIONS.md](docs/DECISIONS.md)、[INDEX.md](docs/INDEX.md)、および [firmware/dcu/h743-candidate-d-review/](firmware/dcu/h743-candidate-d-review/README.md) を同期した。
- **O-28**: 初期主力は現行フル仕様を維持し、目標販売価格帯を **130〜150 USD 帯** とする。
- **O-29**: 初期主力の基準構成を **`STM32H743VIT6`（LQFP100）＋ `STM32G071`×4（AM32 GPL-3.0）＋ `TI DRV8329`×4** とし、ログ媒体を **4-bit microSD（`SDMMC1`：`PC8..12`, `PD2` + `SD_DETECT` `PB4`）単独** へ更新（旧 `SPI3` NOR Flash を置換）。LQFP100 で **76使用 / 予備 6 I/O**、9独立EXTI（0/3/4/5/8/10/11/13/15）、`SDMMC1` 内蔵 IDMA により `DMA2` 2ストリーム解放（14/16使用・2予備）。
- `artifact_manifest.json` の4ファイルハッシュを同期。G1〜G8未合格、製造・通電・飛行 **HOLD**、人間再設計（O-06）前提を維持。次はフェーズ3（v0.2要件書統合・参考回路設計または人間再設計開始・O-09ライセンス/公開時期）のオーナー判断。

## 試作プロトタイプ Rev A（PCBサービス PCBA）計画追加（O-30、2026-12-27）
オーナー判断（案A：ブロック分離用0Ω抵抗/ジャンパと測定TPを備えた1枚統合基板をPCBサービス最小ロット2〜5枚で試作）を [OWNER_DECISIONS.md](docs/OWNER_DECISIONS.md)（O-30）へ記録し、[Rev A試作計画](docs/exec-plans/active/PROTO_REVA_PCBA_PLAN.md)（`REV-A-01`〜`REV-A-06`）と [INDEX.md](docs/INDEX.md) を追加・更新した。G1〜G8未合格、製造・通電・飛行 **HOLD** は維持。

## REV-A-01 設計要件定義書 v0.2 統合版作成・オーナー承認（2026-12-27）
[設計要件定義書 v0.2](docs/DroneCore_Universal_設計要件定義書_v0.2.md) を新規作成し、オーナー承認を取得（Rev A 試作設計の正式基準、G1〜G8未合格・HOLD維持）。旧v0.1原本（50要件）および旧v0.2草案（O-01〜21）は保全。

## REV-A-02 試作 Rev A 詳細ブロック仕様・PCBA適合BOM・0Ω分離・TP台帳作成（2026-12-27）
[hardware/rev_a_candidate_d_spec/README.md](hardware/rev_a_candidate_d_spec/README.md)（`pcba_bom_candidates_rev_a.csv` 22ブロック、`zero_ohm_isolation_map.csv` 13系統、`test_points_and_swd_pads.csv` 23箇所、`rev_a_mechanical_and_bringup_spec.json`、5自動検査）を作成し、5成果物を `artifact_manifest.json` へ登録、`scripts/validate_repository.py`（`rev_a_02_spec`）へ接続した。
- 主要確定候補: `BSC028N06NS`（60V 2.8mΩ MOSFET×24）、`TPS3813K33DBVR`（3.3VウィンドウWDT）、`TCAN332G`×2（3.3V CAN FD）、`LM76003`/`TPS62827`/`LM74700-Q1`、`XT60PW-M`・`MR30`×4（THT後付け仕分け）・`JST-GH`ロック式コネクター群。外形候補 95×65 mm・6層2oz FR4 TG170。
- 1枚統合基板での安全Bring-up（Stage 1〜4）のため、ESC 1〜4 個別VBAT分離（`ISO-01A〜D`）・充電分離（`ISO-02`）・電源レール分離（`ISO-03〜07`）・安全/2台モード/CHG-004試験ジャンパ（`ISO-08〜10`）および5MCU底面SWDパッドを定義。
- G1〜G8未合格、製造・通電・飛行 **HOLD** 維持。次は `REV-A-03`（KiCad 参考回路図・実フットプリント・6層2oz PCBレイアウト、ERC/DRC確認）。

## REV-A-03 試作 Rev A（候補D）KiCad 8 参考回路図・6層2oz PCB配置＆ERC/DRC検証（2026-12-27）
[hardware/kicad_rev_a_candidate_d/README.md](hardware/kicad_rev_a_candidate_d/README.md) として、旧版（`hardware/kicad_v0.3_review/`, `hardware/kicad_reconstructed_v0.3/`）を保全した独立ディレクトリに **候補D（Rev A）KiCad 8 参考プロジェクト** を生成し、`kicad-cli 8.0.9` で実測 ERC/DRC を実行した。
- **回路図（5階層シート・150部品）**: `STM32H743VIT6` 全100ピン（ST公式 `STM32H743VITx.xml` 準拠: 使用76 / 予備6 `no_connect` / 電源・制御18）、4×ESC（`STM32G071`＋`TI DRV8329`＋`BSC028N06NS`×24＋`MR30`×4）、USB-C PD 60W/充電/BMS（`TPS25730A`/`BQ25756E`/`BQ76942`＋H-11 `PA9`分圧クランプ）、独立ハードウェア安全回路（`TPS3813K33`＋`SN74LVC`→`DRVOFF_BUS`）、13系統0Ω分離、18 TP＋5-MCU SWD。
- **PCB（95×65 mm・6層 2oz FR4 TG170 ENIG）**: 150フットプリント（4ゾーン配置・両面実装）、M3取付穴×8（内側30.5×30.5mm＋外側4隅）、`ESP32-C5` アンテナ銅箔キープアウト、`In1.Cu` 2oz GNDプレーン、`In4.Cu` 2oz `VBAT_MAIN`/`3V3_FC` 分割プレーン、裏面5-MCU SWDポゴパッド集約。
- **KiCad 8.0.9 CLI 実測結果**:
  - `kicad-cli sch erc --severity-all --exit-code-violations`: **0 Errors / 0 Warnings**（[erc_report.json](hardware/kicad_rev_a_candidate_d/verification/erc_report.json)）
  - `kicad-cli pcb drc --severity-all`: **0 Violations（0 Errors / 0 Warnings）**（[drc_report.json](hardware/kicad_rev_a_candidate_d/verification/drc_report.json)、銅箔パターン引き回しは人間対話配線用に未配線 `451 unconnected_items` と明記）
- **安全・ゲート状態**: 製造出力（Gerber/Drill/CPL）は未生成。G1〜G8未合格、**製造・通電・飛行 `HOLD`** 維持（O-06 人間ゼロベース再設計の参考案）。次は **`REV-A-04`（人間による製造前ゼロベース安全/電源レビュー・対話配線・試作製造承認）**。

## REV-A-03.5 再利用ハードウェア・シミュレーション基盤構築 & ngspice 検証（2026-12-27）
Google DeepMind（BTTF `arXiv:2610.06790v2`）・Anthropic（Diode協業）・OpenAI（Astra/AMD協業）・PCBUnit（`arXiv:2612.27211`）の調査を [docs/research/HARDWARE_SIMULATION_METHODOLOGY.md](docs/research/HARDWARE_SIMULATION_METHODOLOGY.md) にまとめ、今後の改版・派生機でも再利用できるユニットテスト型シミュレーション基盤 [hardware/simulation/dcu_sim_harness/](hardware/simulation/dcu_sim_harness/README.md) を構築した。
- **実測結果（`ngspice-42` 公差コーナー＋時間刻み細分化・誤差帯3値機械判定）**:
  - `SIM-01`（H-11 `PA9` 20V PD保護）: 誤差帯 `2.826..3.474 V` `<= 3.6 V` → **`SATISFIED`**
  - `SIM-02`（`SAF-001..003 / CHG-004` `SAFE_PERMIT -> DRVOFF` 独立安全遮断）: 誤差帯 `1.211..3.215 µs` `<= 40.0 µs` → **`SATISFIED`**
  - `SIM-03`（`PWR-002 / O-26` 5V Buck / USB OR-ing）: 誤差帯 `4.503..5.253 V` `>= 4.4 V` → **`SATISFIED`**
  - `SIM-04`（`ESC-004 / X500 v2` 4S 80Aバースト DC損失）: 公称 `21.44 W` / 100°C高温ワースト `28.32 W`（誤差帯 `2.337..32.820 W` が `25.0 W` を跨ぐ） → **`NOT_YET_KNOWN`**（Stage 3/4 実測 `TP-01`/`TP-18` へ自動引継ぎ）
- `scripts/validate_repository.py`（`rev_a_sim_harness`）へ回帰テストを接続し、成果物を `project/artifact_manifest.json` へ登録。
- **G1〜G8 拡充シミュレーション完了（同日追記）**: [G1_G8_SIMULATION_MATRIX_REV_A.md](hardware/simulation/dcu_sim_harness/verification/G1_G8_SIMULATION_MATRIX_REV_A.md) として全8ゲートを網羅:
  - `ngspice-42`: 計9回路36ラン（`SIM-01..09`、G2ゲートオフ・G4断線・G6 IMU PSRR・G8 `CHG-004`/`O-26`追加）→ `SATISFIED` 7 / `VIOLATED` 0 / `NOT_YET_KNOWN` 2（`SIM-04`, `SIM-08`）
  - G5/G6（`SciPy` 95×65mm 2D熱PDE＋Hammerstad-Jensen SI＋IPC-2152）: プロペラ風 `69.3°C`(48A)/`81.8°C`(80A)安全、無風最悪 `125〜142°C`（`NOT_YET_KNOWN` → Stage 4送風必須）、USB 90Ω最適幅 `W=0.23/S=0.18mm` 特定、`VBAT_MAIN` `In4.Cu`＋表層並列必須を特定
  - G1/G3（`arm-none-eabi-gcc 13.2` Cortex-M7 ELF＋`QEMU 8.2` 実行＋9タスク RTA）: 76ピン/EXTI実行検証 `PASS`、CPU負荷誤差帯 `20.8..53.5%`（`<=70%`）
  - G7（離散イベント通信模擬）: RC CRSF（20%損失時 `500ms` 誤検知0）・`FDCAN2`（`20ms`）`SATISFIED`、`ESP32-C5` 実RFは `NOT_YET_KNOWN`（Stage 1/4引継ぎ）
- G1〜G8未合格、製造・通電・飛行 **HOLD** 維持。次は **`REV-A-04`（人間レビュー・対話配線・試作製造承認）**。

## REV-A-04 人間レビュー手順書 & O-09 ライセンス・公開準備パッケージ作成（2026-12-27）
並行作業として以下2点を整備し、`project/artifact_manifest.json` および [INDEX.md](docs/INDEX.md) を同期した。
1. [docs/REV_A_04_HUMAN_REVIEW_AND_ROUTING_CHECKLIST.md](docs/REV_A_04_HUMAN_REVIEW_AND_ROUTING_CHECKLIST.md): 安全・電源ゼロベース検算、公式フットプリント照合、PCBA/THT仕分け、`REV-A-03.5` シミュレーション知見反映の対話配線ルール（`VBAT_MAIN` 多層並列・USB `W=0.23/S=0.18mm`・Stage 4送風必須）、および試作Rev A限定サインオフ欄。
2. [docs/O09_LICENSE_AND_RELEASE_READINESS.md](docs/O09_LICENSE_AND_RELEASE_READINESS.md) & [docs/LICENSE_INVENTORY.csv](docs/LICENSE_INVENTORY.csv): O-25（AM32 GPL-3.0）反映、CERN-OHL v2.0（S/W/P）比較、Private公開前チェックリスト・公開タイミング案（ライセンス未適用・Private設定維持・オーナー承認待ち）。
- G1〜G8未合格、製造・通電・飛行 **HOLD** 維持。次はオーナーによる **`REV-A-04` 人間レビュー／対話配線** および **`O-09` ライセンス・公開タイミング判断**。

## 全フォルダ横断の陳腐化監査・ドキュメント同期（2026-12-28）
`ADR-013/014`・要件v0.2承認・`REV-A-01〜04`・`REV-A-03.5` 完了後に旧状態（2026-12-14〜15時点の176p単一MCU/DRV8323H/v0.1/64仮外形/Private想定）のまま残っていた横断ドキュメント・台帳・計画ヘッダを一括同期した。
- **ルート**: `README.md`, `PROGRESS.md`冒頭サマリ, `AGENTS.md`, `ARCHITECTURE.md`, `CHANGELOG.md`
- **docs/**: `DESIGN.md`, `QUALITY_SCORE.md`, `COST_TARGET_STRATEGY.md`, `CORE_PRINCIPLES.md`, `OPEN_SOURCE_POLICY.md`, `O09_LICENSE_AND_RELEASE_READINESS.md`, `INDEX.md`（GitHub Public化済み反映・76ピン表記修正・v0.2承認反映）
- **docs/exec-plans/active/**: `CP13_CANDIDATE_D_INTEGRATED_DESIGN.md`, `PROTO_REVA_PCBA_PLAN.md`, `REQUIREMENTS_V02.md`, `MULTI_AGENT_RESEARCH_SETUP.md`, `G1_RESOURCE_ALLOCATION.md`, `MULTI_FIRMWARE_20A.md` の状態同期
- **project/・firmware/・hardware/・scripts/・skills/**: `feature_list.json`, `known_issues.json`, `validation_gates.json`（G1〜G8 `not_passed`・`HOLD`・`passes: false` は厳格維持）, `firmware/README.md`, `firmware/AGENTS.md`, `hardware/AGENTS.md`, `scripts/README.md`, `skills/stm32-resource-review/SKILL.md`
- 旧v0.1原本・v0.2草案・v0.3 CSV・再構成KiCad・過去ADR/調査報告は保全。`scripts/validate_repository.py` および `tests/static` 全合格を確認。
