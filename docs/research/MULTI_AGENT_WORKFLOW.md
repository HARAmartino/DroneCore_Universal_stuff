# 複数エージェントによる独立調査・比較運用 v0.1
2026-12-15 / 作成 ChatGPT（GPT-6.2） / 本人の運用設計委任に基づく初期運用。
目的はモデルの勝敗ではなく、異なる探索経路で抜け・誤りを見つけ、第三者が再現できる設計根拠を残すこと。チャットではなくGitリポジトリを正本とする。既存AGENTS・PLANS・O-04/06・安全HOLDが優先。調査報告は採用仕様ではない。

## 公開一次資料から取り入れる考え方
| 出典・公開日（閲覧2026-12-15） | DCUでの適用 |
|---|---|
| [OpenAI: Harness engineering](https://openai.com/index/harness-engineering/) 2026-02-11、Repository knowledge / Agent legibility | AGENTSは案内、詳細は索引・版管理された文書へ。計画・検証・根拠をGitに残す。独立レビューを組み込む |
| [Anthropic: Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) 2024-12-19、Parallelization / Evaluator-optimizer | 同一課題の独立回答と、必要時の専門分担を使い分ける。最小構成から開始し、評価→修正を限定的に回す |
| [Anthropic: How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) 2025-06-13、Architecture / Prompt engineering | 課題ごとに目的・範囲・出力・資料・停止条件を指定。統合役が矛盾と出典を照合。調査の重複は独立比較に必要な場合のみ |
| [Anthropic: Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) 2025-11-26、Environment management / Incremental progress | 初期化役が共通作業環境を整え、各回の成果・未完・検証・次工程を残す。未検証を完了扱いしない |
これらはソフトウェア/調査の事例であり、DCUのハードウェア安全を保証しない。OpenAI記事の軽いマージゲート等を安全設計に転用しない。

## 役割・手順
1. 調整役（任意モデル）が課題ID、設計基準SHA、課題版、必須条件、共通比較軸、停止条件を固定。INDEXとPROGRESSに入口を置く。
2. 独立調査役（初期は2種類程度を推奨、人数の強制なし）が同じ課題・同じ基準から、他モデルの当該課題の結論を読まずに報告。旧設計は背景であり採用前提にしない。既に読んだ場合は disclosed_exposure と記録し独立と偽らない。必要なら専門調査を追加し、同一課題の独立比較と区別。
3. 提出は各自の専用ブランチ/作業コピー（原則）。報告と自分専用の根拠添付以外を変更しない。同一ファイルを共同編集しない。PRは報告提出用、回路の採用PRではない。権限がなければMarkdownを本人/調整役に渡す。無断でPrivate情報を外部公開・送信しない。本人が各サービスへ渡す範囲を決める。
4. 調整役が提出を凍結し、実際の提出SHA・出典・前提・調査能力/不足を記録。必要なら匿名化した比較表（モデル名は監査台帳に保持）を作り、根拠の原文、版、単位、条件、計算を照合。共通出典の重複は独立証拠数に数えない。意見多数決やモデルブランドで決めない。
5. 重要な不一致は別のレビュー役へ具体的な質問として渡す。独立報告を上書きせず追補版を残す。再調査は原則1回の focused follow-up から始め、未解決なら保留・次の検証へ。調整役も自身の結論を特別扱いしない。
6. 比較結果は提案として保存。採用・却下・保留の理由と残リスクを記録し、思想/必須要件/主要構成は人間承認。採用決定は既存ADR/追跡・計画に反映。報告の受領と技術合格を区別する。各課題を終了する前に検証状況・次工程をPROGRESSへ。

## 置き場所と命名
課題ごとに docs/research/agent_studies/<task-id>/ を設ける。
- TASK.md: 共通課題。設計基準SHAは固定、課題の変更は版を上げて再配布。
- reports/<service>__<model>__<run-id>.md: 例 ChatGPT__GPT-6.2__2026-12-15-r01.md、Claude__unknown__2026-12-15-r01.md。例は実行済みではない。modelは実際に確認できる表示名/API IDを記載。不明ならunknown。サービスとモデルを混同しない。別セッション/再調査は新しいrun-id。ASCIIの安全なパス表現を用い正式表示名は本文に保持。
- evidence/<report-stem>/ : 再現用データ・計算・コード・ログ。権利と秘密を確認し、取得できない一次資料はURL/版/該当箇所を記録する。
- COMPARISON.md: 調整役の比較・検証・推奨・保留。入力報告のパスとコミット/ハッシュを記載。採用仕様は別のADR。
各報告の題名は「ChatGPT（GPT-6.2）調査まとめ」等とする。空の他モデル報告は作らない。既存の歴史資料は作成モデル不明の場合に推定して改名しない。
独立調査中は他の報告/比較を閲覧しないよう指示するが、同じリポジトリの権限では技術的なアクセス隔離を保証しない。必要なら本人が同じ基準スナップショットと課題だけを各モデルへ渡す。
調整役が受領した実体を main に取り込み、必要な成果をmanifestに追加・更新して既存静的検証を実行。提出役は共有manifestを競合更新しない。報告ブランチでは既存設計ファイルを変更しないため既存検査を維持できる。mainへの書き込み権限しかないエージェントは直接書き込まず報告文を返す（調整役が取り込む）。

## 評価ルール
必須条件との整合、一次資料と版、再現可能な計算/検証、比較条件の公平性、未確定・反証・リスク、UXと保守性。各主張は confirmed-source / calculated / hypothesis / unverified のいずれかとし、実測はログと条件がある場合のみ。出典なし・基準違い・単位/条件不一致・必須違反は要修正/保留、未検証は採用の根拠にしない。実機安全の証明とAIの信頼度を混同しない。
重大判断は少なくとも独立2報告を目安に比較するが、届かない場合は single_report / blocked と明示し進められる机上調査のみ進める。外部エージェントの自動起動/API利用料/PR自動マージは未導入。最初は手動で開始し、実際に必要になったときだけ自動化する。

## テンプレートと最初の課題
[報告書](templates/AGENT_REPORT.md) / [比較表](templates/AGENT_COMPARISON.md) / [R-001 MCU・ESC・複数FWの比較](agent_studies/R-001/TASK.md)。本運用書は設計・製造承認ではない。
