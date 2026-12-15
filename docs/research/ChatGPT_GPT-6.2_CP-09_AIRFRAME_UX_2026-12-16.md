# ChatGPT（GPT-6.2）調査まとめ — CP-09 既存機体適合・初心者UX r01
2026-12-16 JST / design baseline ccc57860b3d0a5b490b377f39c74c147d327ad73 / status: partial
同一モデルの先行調査。R-001の独立報告数には加えない。公開Web本文・検索結果・GitHub固定ref・既存要求を利用。実機、CADの寸法測定、現行総費用見積、初心者テストなし。モデルGPT-6.2（実行環境）、thinking effort unknown。
根拠: [UX](../USER_EXPERIENCE.md)、[製品ビジョン](../PRODUCT_VISION.md) 対話3-2/3-3/6/8、[障壁分析](BUILD_BARRIER_ANALYSIS.md)、[旧機体調査](OPEN_DRONE_REFERENCE_BUILDS.md)、[現行要求](../REQUIREMENTS_CURRENT.md)、[CP-08](ChatGPT_GPT-6.2_CP-08_INTEGRATED_COMPARISON_2026-12-16.md)。O-01/02/05/07/08/12/13/15〜17/19/21、SYS-001〜004、FC、CHG、NET、SAF、B01〜22。元の機体設計の尊重、同一PCB、3FW、独立安全、AI不要を維持。

## 1. 結論
- 同一プロジェクトで300〜500mm級をカバーするdevFrameを、同一DCU基板の適合調査の優先候補とする（AI提案、採用未決）。300級は試作報告、450級は詳細な機体組立資料があるが、CADと部品の版一致・搭載条件・電流・権利は未確認。
- TBS Source One V6 5インチはさらに小型の制約を把握する参考。元の推進系の定格、狭い搭載条件、公開ファイルの権利を確認するまで採用しない。
- X500 v2は20A級の商用比較対象。OSS機体の採用候補とは分ける。Flix旧版とCrazyflieは初心者向けUX・教育の参考であり現候補の直接換装対象ではない。
- 初心者への価値は単なる配線削減ではなく「対応機体の識別・部品選択・設定・異常理由・復旧」まで一貫して支援すること。専用アプリ、SDK、AI必須を前提にしない。

## 2. 元機体比較
[機体別差分台帳](../../design_data/cp09_airframe_compatibility_v0.1.csv)は6行、原設計とDCU側の残件を分離した。全候補未検証。
| 機体 | 確認した元設計の特徴 | DCU適合に関する評価 |
|---|---|---|
| devFrame 300 | RC1の公開リリースに300級の試作完了記録。試験進行中との記載 | 小型側優先候補。具体的な部品・電池・搭載空間・重量は不明 |
| devFrame 450 | 450mm、4Sの基本仕様、15mm系のアクセサリ取付、暫定1.5kgの記載 | 中型側優先候補。元BOMの電力系欄に不足があり、3Sの別注記とも区別する。FC取付・配電等の差分未検証 |
| TBS Source One V6 5inch | 240mm、スタック穴20/30.5mm角、支柱22/30mm、フレーム136.5gの製品表示 | 小型FPV境界候補。穴間隔は基板最大外形ではない。元のESC例は25/30A等で、20A級目標との互換を推測しない |
| Holybro X500 v2 | 500mm、144mm角の本体板、板間28mm、4S、20A ESC×4の製品表示 | 商用比較対象。実際の空き領域、既存ESC/PDB等の差分、電気・熱・重心を評価する必要 |
| Flix version 0 | 固定refの旧版部品表で1Sブラシ付き推進。プロジェクトREADMEにはスマホ・シミュレーション・教育の記載 | 旧3〜6S BLDC候補と異なるため直接換装対象外。Flix全世代を1Sと断定しない |
| Crazyflie 2.1 Brushless | メーカー公称32gの小型開発基盤 | 旧DCU重量推定44〜89gは元機体全体より大きい。現DCUの実測重量は不明。直接換装の成立を主張しない |
devFrameの固定README（RC1と取得したcommit）はCERN OHL v1.2、公式ローリング文書はCERN v2.0と記載。版・対象ファイルによる相違を解消するまで改変/配布条件は未確定。RC1と450ガイドが同一版とも断定しない。TBSは公開CAD一覧があるが取得commitのREADME/LICENSEは取得失敗。商品V6ページとのファイル版対応も未確認。Flix固定ライセンスファイル取得失敗。X500は公開CADの存在からOSSとみなさない。元ファイルの再配布・改変は行わない。

## 3. 同一基板で適合を評価する方法
小型・中型とも同じDCUリビジョンを使用する方針を維持し、フレーム/モーター/電池の組合せは元機体の参照版から始める。異なるプロジェクトの部品を混成した新機体は作らない。取付アダプター等も必要性を検証するまでは案。標準FC/4ESC/充電機能を外部基板へ逃がすことは提案しない。
各機体の差分記録には元ファイル/版/権利、元BOMと現物仕様、変更理由、DCU側責任、残す元部品、未適合事項、検証状態を記載する。CAD上で外形と高さだけでなく取付、端子・ケーブル、重心、振動、熱、電源とアンテナの干渉、保守アクセスを確認。電気・機械・FW・安全・権利が揃わなければ対応済みにしない。CP-08の基板寸法・重量・電力・原価はunknownであり、70mm角旧候補とスタック穴間隔の単純比較は適合証明にならない。

## 4. 既存ツールとスマートフォン
QGroundControl v5.0 joystick資料はPX4/ArduPilot系の操作と仮想スティックに十分な通信品質が必要と明記。QGCガイドはAndroid/iOSを含む複数OSを記載（ローリング）。Betaflightの公式Appページ/セットアップ資料は現行の設定環境の候補であり、CP-06の4.5.2との組合せやスマホからの操縦を立証しない。2026.6 release notesの検索結果にはMAVLink/QGC拡張とモバイル機能の記載があるが、当該版のDCU対応は未検証、別途固定版比較が必要。Flying With QGroundControlの直接取得は失敗したため対応機能を確定しない。
既存ツールで可能な設定・復旧をまず比較。FW別に対応OS/接続方式/版/利用できる操作・表示/安全制約を公開する案。共通ファイル形式を考える際、異なるFWの機能・設定値を同一視しない。スマホ操作を理由にRCや安全要件の検証を省かない。

## 5. AI不要の初回体験 — 非実機評価案
次の課題は紙面または模擬画面で行う前提。実際のFW書込、通電、モーター回転、充電、飛行を指示しない。UI実装や新規必須要件ではなく評価設計案。
| ID | 利用者課題 | 確認すること | 障壁 |
|---|---|---|---|
| U01 | 作例への到達 | 動画等から元機体・版・DCU差分に到達できる | B01/02/17 |
| U02 | 部品と費用の確認 | 対応済み/未確認を識別し、必要な購入・工具・貸与品を区別できる | B03/04 |
| U03 | 機体・端子の資料照合 | 外形/電池/端子/推進系の非適合・情報不足を見つける | B05〜08 |
| U04 | FWと設定ツール選択 | 指定された参照版・対象ボード・端末条件を説明できる | B09/10/11 |
| U05 | 模擬異常の理解 | 不適合電池、通信断、センサー未検出、版不一致で拒否理由を理解し、安全確認を迂回しない | B07/08/11/12/13 |
| U06 | 模擬設定バックアップ/復旧 | 元版を特定し、読み取り専用サンプルを使って復旧の判断と記録ができる | B14/20 |
| U07 | 拡張資料の発見 | 外部機器とのI/F・制約を調べ、DCUの役割と外部処理を区別できる | B15/16 |
| U08 | 学習・共有・運用条件 | 既存コミュニティの資料、権利、安全・法規・プライバシーの確認先を説明できる | B18/19/21/22 |
評価指標案: 課題達成率、所要時間、支援回数、誤適合判定数、拒否理由の理解、復旧選択の正しさ、必要端末/工具/費用、教育担当者の準備負担。AIなし・専門知識ゼロの条件を基準とし、希望者のAI支援は別群。参加同意・年齢配慮、時間上限、参加人数、合格閾値は未決。未実施なので数値を作らない。日本等の法令は利用地域・用途確定時に公的資料で別途確認する。

## 6. 利用者費用・工具の境界
devFrame 450の元ガイドは一般工具に加え、はんだ付け工具・切断/穴あけ工具、PC、RC送信機を列挙。冒頭の工具削減という設計意図と、現実の必要工具一覧を区別する。DCUのはんだ付け不要目標は電子接続に関わるが、元フレーム製作工具まで全て不要になるとは言えない。元資料を削らず、購入済み部品/貸与工具/初回購入/消耗品を分ける。
総費用 = 完成DCU販売価格 + 元機体に残る部品・機材 + DCU適合に必要な差分部品 + 電池・対応PD充電器/ケーブル + 必要操作端末/RC等 + 工具/製作サービス + 税送料等（実際の重複を除外）。既存資産を流用した場合と新規購入を別シナリオにする。CP-08の仮想製造費や販売価格を実売額として混ぜない。O-12の5万円の費用範囲未確定、O-13の100〜150 USD程度・可能なら30 USDを維持。今回は機体ごとの完全価格・入手性を取得できていないため総額unknown。

## 7. 出典・再現
2026-12-16 JST、公開WebとGitHub取得。公開文書はキャッシュを含み、最新版の主張ではない。
| ID | URL / ref | 取得範囲 |
|---|---|---|
| S01 | https://goodrobots.github.io/devFrame/ | Features/Specifications |
| S02 | https://goodrobots.github.io/devFrame/docs/build-intro/ | Basic Specs, BOM, Required Tools, Support Equipment, Software; 更新2024-08-03 |
| S03 | https://goodrobots.github.io/devFrame/docs/frame-details/ | Interfaces, Fasteners; 更新2024-08-03 |
| S04 | https://github.com/goodrobots/devFrame/releases | RC1 v1.0.0-RC.1、短縮dbdabe5、試作記録 |
| S05 | https://github.com/goodrobots/devFrame/blob/v1.0.0-RC.1/README.md | blob 4a0917ec66de5cc1c5b0c0ddc28997d6c491a9fc |
| S06 | https://github.com/goodrobots/devFrame/blob/c9938178f9b1a9a901f1514f938382c84368daa1/README.md | blob a08782e1f76c81e9ccf3079aff7d9567e7f8d01a |
| S07 | https://www.team-blacksheep.com/products/product%3A8547 | V6 5inch製品仕様・推奨例（検索取得） |
| S08 | https://github.com/tbs-trappy/source_one | 公開ファイル一覧、V6 DWG/STL名称。固定commit 232ccff173c556d23cc857f0c07a6eaa66ddbc41のREADME/LICENSEは取得失敗 |
| S09 | https://holybro.com/collections/multicopter-kit/products/px4-development-kit-x500-v2 | kit contents, mechanical specification |
| S10 | https://github.com/okalachev/flix/blob/b4ccba24bc0d82b933a104949d42570e68461cd2/README.md | blob eeaa686895c4b0ffb9cea7bb2cf101ee50f9811d |
| S11 | https://github.com/okalachev/flix/blob/b4ccba24bc0d82b933a104949d42570e68461cd2/docs/version0.md | blob d2e43d1479c0747fc8920acf361c41a5c23e2ef0 |
| S12 | https://www.bitcraze.io/products/crazyflie-2-1-brushless/ | 公称重量（検索取得） |
| S13 | https://docs.qgroundcontrol.com/Stable_V5.0/en/qgc-user-guide/setup_view/joystick.html | 通信要件本文 |
| S14 | https://docs.qgroundcontrol.com/master/en/qgc-user-guide/index.html | 対応OS（検索取得） |
| S15 | https://betaflight.com/app ; https://betaflight.com/docs/wiki/getting-started/setup-guide | 設定環境（検索取得） |
| S16 | https://betaflight.com/docs/wiki/release/Betaflight-2026-6-Release-Notes | MAVLink/モバイル拡張（検索取得のみ） |
旧公開機体調査の全URLは未監査。今回確認した事実のみ更新資料で区別した。F450等の再確認は未実施。上流CAD本体・機械測定・ライセンス全文・完全BOM・ユーザー評価未実施。G1〜G8未合格、製造/通電/飛行HOLD。CP-09部分実施。次はCP-10の静的検証・未確認項目の機械可読管理を改善し、CP-09残件をCP-08の機械/原価条件と連携。既存R-001比較・要求・回路・旧BOMは保全。
