# CP-03 — 構成別BOM・原価・重量・電力の比較形式 v0.1

2026-12-16 JST / 作成 ChatGPT（GPT-6.2）/ 設計基準 c0b0432b721a6a8fe1a305c3eebd8a836e31e145
**比較・参考専用。設計採用、見積、製造・通電・飛行の承認ではない。**

目的: [CP-02機能台帳](FUNCTION_BLOCK_INVENTORY.md)を共通の計算入力にし、ChatGPT・Claude等から得た部品候補を同一の条件で比較できるようにする。O-03/13/21、SYS-004、NFR-006、PWR-002/003に関連する。既存要求・原本・共通課題は保全。
入力原本: [旧BOM対応CSV](../../design_data/legacy_bom_function_map_v0.1.csv)（blob 0761ba3e99fd569c0d55c1b3d4d2f14be494bbbf）。旧24行は履歴であり、現行価格・定格・数量別見積ではない。[価格目標](../COST_TARGET_STRATEGY.md)と区別する。

## 1. ファイルと実行方法

- [集計CLI](../../scripts/bom_compare.py)：Python 3.10+、標準ライブラリのみ。CSV→JSON、旧BOM→共通CSVの変換。Gitのルートから実行する。
- [入力サンプル](templates/BOM_COMPARISON_INPUT.csv)：完全に架空の部品・費用を使う2シナリオ、100枚と1000枚。実部品情報ではない。複製して実データに差し替える。
- [回帰・合成テスト](../../scripts/test_bom_compare.py)：既存BOMの再現と異常入力の拒否を検証。既存validatorへ追加チェックとして接続した。

```sh
python3 scripts/bom_compare.py legacy design_data/legacy_bom_function_map_v0.1.csv > /tmp/dcu_legacy.csv
python3 scripts/bom_compare.py summarize /tmp/dcu_legacy.csv
python3 scripts/bom_compare.py summarize docs/research/templates/BOM_COMPARISON_INPUT.csv
python3 scripts/test_bom_compare.py
python3 scripts/validate_repository.py --only bom_comparison
```
コマンド実行環境で一時ファイルを作る。Windows等では一時パスを環境に合わせる。出力の保存先を明示し、旧CSVを上書きしない。入力誤りは終了コード1。出力数値は10進Decimalの文字列（表示桁数が異なっても数値比較を行う）。非終端の除算はPython Decimalの精度に従う。通貨の丸め・為替換算は別処理。

## 2. 共通CSV仕様（27列、UTF-8、1行=1シナリオ内の計上単位）

空欄禁止。不明は `unknown`、適用外は `na`（理由を対応するsourceに記録）。単位が異なる値を同じ列で扱わない。行順は任意。
| フィールド | 定義・入力ルール |
|---|---|
| scenario_id / configuration | シナリオ識別子 / 比較する構成名。構成A/B/C/D等は候補であり採用名ではない |
| batch_boards | 正の整数、旧履歴の数量不明のみunknown可。シナリオ内で固定 |
| basis | legacy / research / synthetic。旧価格をresearchに混ぜない。syntheticはテスト用 |
| cost_scope | 含む費用範囲を明示した共通識別子。例 parts_pcb_assembly_test_nre_fixture。内容は付属報告で定義し、不足項目はunknown行を用意する |
| currency | 3文字の大文字通貨コード、シナリオ内で統一。為替換算なし |
| operating_condition | 動作条件識別子。対応する報告・根拠に電源電圧、状態、負荷、温度、測定/計算条件等を記載 |
| power_boundary | board_input_partition / load_only / unknown。下記参照 |
| line_id / block_id | 行ID（シナリオ内一意）、CP-02のFB01〜12 |
| coverage_ids | 計上対象の共通の原子ID（ASCII英数字と _.:/-、複数は ; 区切り）。同一シナリオで重複禁止 |
| item | 型番、品名、複合費用名など。代替候補は別シナリオに置く |
| qty_per_board / qty_basis | 正の整数、each（個別単位）/ bundle（一式・複合）/ service（サービス）。batch費は1 service。部品個数の断定ではない |
| cost_category | part / pcb / assembly / programming / test / nre / fixture / other_manufacturing / legacy_assembly_test。最後は旧ASSYを分解できない履歴用 |
| cost_allocation | per_unit（単位価格×数量）/ per_batch（NRE/治具費÷バッチ枚数） |
| price_kind | legacy_display / legacy_budget / estimate / catalog / quote / unknown / na。カタログ・見積には日付・数量階段が必要（batch費は階段na）。見積の真正性は自動検証しない |
| price_tier_qty | 単価の適用購入数量（整数）。今回の購入数量以上の階段価格を使用しない。旧不明はunknown、batch費na |
| price_date / price_source | 日付ISO形式、旧不明/仮定はunknown。sourceはURL・版・取得日・数量・条件・報告ID等への参照。カタログ/見積に日付必須。キャッシュ日と閲覧日を区別 |
| price_low / price_high | 単位費用の下限・上限（同じ通貨）。両方unknownまたはnaでも可。片方だけ不明は拒否 |
| mass_g / mass_source | 単位当たり質量[g]と根拠（計算/測定条件）。serviceはna |
| power_w / power_accounting / power_source | 単位当たり消費電力[W]・集計境界・根拠。未知はunknown、適用外はnaを3列で整合させる（sourceはna理由）。既知電力はpower_accountingがシナリオの境界と一致すること |
同じscenario_idの先頭8列は完全一致が必要。値の根拠・価格階段・供給可能性・実測条件・権利等はモデル別の報告に保存し、CSVから参照する。

### 二重計上と電力の扱い
- 一式（旧PASSIVE/CONN等）の中身を分解するとき、元の一式行を削除・置換するか、重複しない残額に分割する。例えば一式のcoverage_idsが cap1;cap2 なら個別cap1の併記を拒否する。ID名自体が異なる同一物の検出はできない。旧bundleの原子IDは内容未分解の履歴用なので、新候補にそのまま追加せず費用・部品のカバレッジを再定義する。
- board_input_partition は基板入力電力を非重複の負荷寄与と変換損失に分割した値を集計する方式。入力全体と下流レール電力を同時加算しない。load_only は負荷のみで変換損失を含まないため基板入力電力ではない。電力の計上境界・条件が異なる行は拒否。数値が境界と本当に整合するかは回路・測定レビューで確認する。
- 飛行時、待機時、充電時、異なる電圧/負荷を分ける。平均電力、ピーク電力、熱損失を同一数値として扱わない。モーター出力と基板内損失の境界も報告で定義。現時点では実電力・効率・放熱の算出/定格保証は非対象。

## 3. 計算と出力

単位価格×数量、バッチ費÷枚数を基板1枚当たりで合計。部品費・裸PCB・実装・検査・プログラミング・NRE/治具等はカテゴリ別にも表示。旧ASSYは分解不能なので一式カテゴリ。販売・税・送料・流通・保証・利益の計算を自動的に含めない。販売価格目標100〜150 USD程度・可能なら30 USDと製造原価を混同しない。歩留まり・送料等を追加する場合は条件付きの重複しない明示入力と別途レビューが必要。
質量と電力は同じ単位の既知行について数量×値を集計する。
JSONの各指標:
- known_rows / unknown_lines / na_lines：既知件数・不明行ID・適用外行ID。
- known_subtotal：既知部分和、既知なしはnull（ゼロではない）。
- total_for_listed_rows：不明行があるとnull。全行naでもnull。列挙した範囲だけの合計であり、完全な製品BOMや適合を保証しない。
- complete_for_listed_rows：既知行があり不明行がない場合のみtrue。機能/調達/安全の充足とは別。
- same_declared_basis_groups：batch・basis・cost_scope・currency・operating_condition・power_boundaryが一致するシナリオをグループ化するだけ。比較対象の要求充足、根拠の質、全機能範囲の同等性は人間が確認。順位を自動決定しない。

## 4. 実行確認済みの例（数値の根拠は既存履歴または合成テスト）

| シナリオ | 部品費／枚 | PCB・実装等を含む列挙範囲の費用／枚 | 質量 | 電力 |
|---|---:|---:|---|---|
| legacy-v01（バッチ不明、旧JPY） | 16,516〜38,196円 | 20,816〜61,696円 | unknown（23行、サービス1行na） | unknown（23行、サービス1行na） |
| synthetic-100 | 20.50〜25.00円 | 30.50〜45.00円（合成NRE1000〜2000円の按分含む） | 1.0g | 0.4W |
| synthetic-1000 | 20.50〜25.00円 | 21.50〜27.00円（同一合成NREの按分含む） | 1.0g | 0.4W |

合成例は計算動作の説明でありDCUの価格、重量、電力を意味しない。旧データは販売表示2件と予算22件、数量/時点不明。現行原価と混同しない。
CP-03のコード・テストをGitHub Actions #129（commit 082c8150e8f7254bf512bbde67d39759c98cc386、job 152645867334）で実行し、新規11テスト・既存validatorテスト8件・静的検証6分類の合格をログで確認。#126の初回はバッチ費の小数末尾表示が異なるためテスト1件失敗。数値比較に修正、直接除算へ変更し、再実行で解消。ローカル全リポジトリ検証は未実施。回路・ビルド・実機・G1〜G8の合格とは無関係。

## 5. 次工程と限界

CP-04で公開一次資料から機能別候補と比較入力を収集。構成別の採用や量産価格を先に固定しない。CP-05/06のMCU資源・FW根拠、CP-07の電源/熱、安全検討を反映し、CP-08で全体比較へ。入力テンプレートの具体的な列、分類、カバレッジの管理方法はAI提案・参考実装。複数モデルの実データ投入は未実施。原価の完全性、同じIDの実世界の意味、最新の価格/在庫、正しい電力境界は自動保証しない。数値と一次資料の照合、技術成立性と人間の独立再設計を別途行う。製造・通電・飛行HOLD。
