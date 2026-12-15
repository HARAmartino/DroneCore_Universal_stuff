# CP-10 — 調査受付・未決事項の検証ハーネス v0.1
2026-12-16 JST / ChatGPT（GPT-6.2）/ 基準 80e4440317153715f31f26cf9ee08aa0f9b37dc5
参考専用。技術判断、要求の変更、独立性・一次資料の真偽、安全の承認は行わない。

## 目的
[複数エージェント運用](MULTI_AGENT_WORKFLOW.md)の調整役が提出後の報告実体・前提・役割・未決事項を追跡できるようにする。既存のBOM数値検証、要求追跡、manifest、G1〜G8の固定HOLD検査を維持。R-001の元TASK/報告/COMPARISONは変更せず、表記揺れを許容する限定的な構造検査を追加した。新しい自動AI起動や自動マージを導入しない。

## 使い方
GitルートでPython 3.10+とGitを使用。
```sh
python3 scripts/research_audit.py --json
python3 scripts/test_research_audit.py
python3 scripts/validate_repository.py --only research_audit
sh scripts/bootstrap.sh
```
既存validatorの追加分類として実行する。JSONはその時点の受領と未決事項の一覧、終了コード0は構造整合に限る。Git indexのblobを使うため、変更をstageしてmanifestを同期する（旧手順参照）。このプログラムはネットワークを使わない。

## 受領台帳
[project/research_intake.json](../../project/research_intake.json) は調整役の補助台帳。task_id/version/path/blob/baseline、比較台帳の状態、報告ID・パス・blob・提出commit・課題文commit・実際のprovider/service/model/run_id、役割・独立性自己申告・親ID・statusを保持する。R-001専用初期実装で、未受領のモデルの空レコードを作らない。既存3報告は同じモデル（初回1、追補2）、partial、single_report。報告受付は採用や合格ではない。
独立モデル数は申告上independentの初回で、blockedでなくprovider/modelがunknownでないものの異なるprovider/model組を数える。追補・専門役・レビュー・既読申告は加算しない。実際の独立性、モデル同一性、部分報告の充足度を証明しない。
検査: task/版/基準の一致、path/manifest/index blob、重複ID/パス/blob/run、報告本文の先頭メタデータ、親報告と役割、比較表の登録行/提出commitの一致、独立数/比較状態。過去提出commitや課題文commitの存在・内容を今回のスクリプトで検証するわけではない（SHA形式と報告/比較表の一致のみ）。既存文書と異なる様式の報告は調整役が原文を保全し、追補または検査の拡張をレビューする。任意Markdownの完全な解析ではない。比較のhuman_decided移行は人間の承認と規則の別途レビューを必要とする。
提出役は専用ブランチで報告/根拠だけ提出する。調整役が受領時に比較表、manifest、補助台帳を同期。未受領ブランチの報告は数えない。共有台帳の競合回避には運用が必要で、アクセス隔離やGit競合の自動解決はしない。

## 未決事項台帳
[project/research_open_items.json](../../project/research_open_items.json) はCP-01〜09の主要残件の初回まとめ。12項目、既存open H-01〜13を全件リンクする。各行は要求ID、ゲートID、既知課題ID、CP番号、根拠文書、次に必要な証拠を持つ。要求との対応はAIによる調査整理で網羅性・意味上の正しさは未レビュー。既存REQUIREMENTS_TRACEABILITYやゲートのevidenceを置換しない。ID参照とソースファイルの存在、全open既知課題の被覆、重複、open/blocked以外の状態を検査。close/合格への移行は証拠と人間レビューを経て別途拡張する。
設計根拠の再確認、4ESCと3FWの成立、充電と安全、定格、原価、機体適合、初心者UX、独立比較のどれも未完。リスクの優先度・十分な解決条件は未確定。台帳数を製品完成率として使わない。

## 検証の境界
既存BOM回帰と今回の受領/未決事項テストは静的検証。外部出典の正当性、実世界の意味上の矛盾、全価格/重量/電力の確認、上流の依存固定・ビルド、実機/ERC/DRC、安全は別工程。合成異常入力を検出できても、未知の全誤りを検出するものではない。CIの実行結果はPROGRESSを参照。CP-11では非実機の基準ビルドの環境/固定依存/ログを別に扱う。G1〜G8未合格、製造・通電・飛行HOLD。
