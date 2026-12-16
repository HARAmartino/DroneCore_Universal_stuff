# Kimi（K3.1）引継ぎ調査 — CP-04/07/08 r04 製造・実装・書込み・検査費

2026-12-16 JST / 基準 `8d7df9cf8d94c9884e2b03df4f2ccf33ed0e21d8` / status: partial

ChatGPT（GPT-6.2）のCP-04/07/08 r03で残った「量産費の根拠と安全・適合性レビューに必要な証拠の整理」を引き継いだ作業。本報告と追加CSVはKimi（K3.1）が作成した。ChatGPTの報告やR-001独立報告数には加えず、R-001の独立比較は別作業とする。

対象: ESC-005、PWR-001〜003、SYS-001〜004、NFR-006、O-01/02/03/08/13/19/21、RISK-03/05/09。一枚統合、同一共用基板、4ESC、20A級目標、複数FW、独立安全を変更しない。外形・層数・実装方式・部品の採用、製造用BOMの確定、発注、設計データの外部送信、製造・通電・飛行は行わない。

## 1. 裸PCBの公開インタラクティブ見積

[JLCPCB公開見積](https://cart.jlcpcb.com/quote)に2026-12-16 JSTでアクセスし、Gerberはアップロードせず、カート保存・発注もせずに以下条件を入力した。DCUの正式見積ではなく、外形面積と数量の費用感度を比較する公開表示値である。

共通条件: Standard PCB、FR-4、4層、Single PCB、Industrial/Consumer electronics、Different Design 1、厚さ1.6 mm、Green/White、FR4 TG135、HASL(with lead)、外層銅1 oz、内層銅0.5 oz、Specify Stackup No、Via Covering Plugged、Via Plating Method Not Specified、最小ビア0.3 mm/(0.4/0.45 mm)、外形公差±0.2 mm、Remove Mark、Flying Probe Fully Test、標準5〜6日（追加費0 USD）。表面処理とビア被覆の追加費は各0 USD。送料・税・クーポン・Desktop Priceは比較に含めない。

[比較CSV](../../design_data/cp08_bare_pcb_cost_sensitivity_v0.1.csv)に表示費目を保存した。金額はUSD、per boardは表示バッチ価格を数量で除した値である。

| 外形mm | 数量 | Board | Testing | Film | Engineering | Confirm file | 標準納期費 | Web価格/バッチ | Web価格/枚 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 50×70 | 100 | 35.00 | 2.90 | 1.30 | 25.00 | 0.00 | 0.00 | 64.20 | 0.64200 |
| 50×70 | 1000 | 350.00 | 29.00 | 1.30 | 25.00 | 1.05 | 0.00 | 406.35 | 0.40635 |
| 70×70 | 100 | 49.10 | 4.10 | 1.80 | 25.00 | 0.00 | 0.00 | 80.00 | 0.80000 |
| 70×70 | 1000 | 490.00 | 40.60 | 1.80 | 25.00 | 1.05 | 0.00 | 558.45 | 0.55845 |
| 100×70 | 100 | 70.00 | 5.80 | 2.60 | 25.00 | 0.00 | 0.00 | 103.40 | 1.03400 |
| 100×70 | 1000 | 700.00 | 57.90 | 2.60 | 25.00 | 1.05 | 0.00 | 786.55 | 0.78655 |

1000枚では注文額が300 USDを超えるため、生産ファイル確認が自動選択され1.05 USDが表示された。100枚では同費目0 USD。見積画面上の推定配送重量はCSVに記録したが、送料は含めていない。

### 面積・数量から読み取れる範囲

- Board費はこの6条件では面積と数量に比例した。TestingとFilmも面積に応じて増え、Engineering feeは各バッチ25 USDで固定表示だった。
- 70×70 mmと50×70 mmの差は、100枚で15.80 USD/バッチ、1000枚で152.10 USD/バッチ。100×70 mmは70×70 mmよりそれぞれ23.40 USD、228.10 USD高い。
- 数量を100枚から1000枚へ増やすと、固定費の按分により1枚当たり価格は下がる。ただし100枚未満での試作や歩留まり、実装、部品、検査を含む完成基板の単価ではない。
- 50×70 mmへの縮小や100×70 mmへの拡大は価格比較の仮定にすぎない。必要な64仮配置、20A級の熱・電流、端子、独立保護、機体適合を満たすことは示していない。70 mm角も現行の確定外形ではない。

## 2. Standard PCBAの更新料金と選択費用

[公開PCBA料金表](https://jlcpcb.com/help/article/pcb-assembly-price)を2026-12-16 JSTに再取得した。r02で使用していた旧CSVを保全し、新しい表示値で[感度CSV v0.2](../../design_data/cp08_assembly_fee_sensitivity_v0.2.csv)を作成した。

主な表示値の差:

| 費目 | r02 / v0.1の記録 | 今回の公開表 / v0.2 |
|---|---:|---:|
| Setup + Stencil、片面 | 25.00 + 7.86 = 32.86 USD | 25.56 + 8.21 = 33.77 USD |
| Setup + Stencil、両面 | 50.00 + 15.72 = 65.72 USD | 51.12 + 16.42 = 67.54 USD |
| Feeder Loading | 1.50 USD/種類 | 1.53 USD/種類 |
| SMT、100,001〜1,000,000接合 | 0.0011 USD/接合 | 0.0012 USD/接合 |

v0.2もr02と同じ仮定の300/600/900自動接合点・枚、40/80/120フィーダー種類、片面/両面、100/1000枚で計算した。選択費用は次式であり、実際のDCU実装データではない。

`接合点/枚 × 注文接合数の単価 + (Setup + Stencil + Feeder Loading) / 枚数`

両面仮定の抜粋:

| 数量 | 接合点/枚・種類 | 選択費用 USD/枚 |
|---|---|---:|
| 100 | 300・40 | 1.767400 |
| 100 | 600・80 | 2.679400 |
| 100 | 900・120 | 3.681400 |
| 1000 | 300・40 | 0.488740 |
| 1000 | 600・80 | 0.909940 |
| 1000 | 900・120 | 1.331140 |

この金額には、裸PCB、部品、Pre-reflow/Manual Assembly、Hand-soldering Labor、Packing、Handling fee、Single board assembly surcharge、Fixture、X-ray、書込み、FCT、送料・税・歩留まりを含まない。公開表に新たに確認できた費目も、DCUの数量・面積・部品数・検査対象数が未確定のため無断で加算しない。特にX-rayはComponent Quantityで価格階段が示されるため、基板枚数へそのまま適用しない。v0.1との差は料金表の取得版と条件の違いであり、DCUの見積値上がりを意味しない。

## 3. 書込み・通電機能検査の費用境界

JLCPCB公式の[PCBA Programming Service](https://jlcpcb.com/help/article/pcba-programming-service)と[Functional Test Service](https://jlcpcb.com/help/article/functional-test-service)を2026-12-16 JSTに取得した。

| サービス | 公開価格の考え方 | DCUで必要な未確定条件 |
|---|---|---|
| Programming | 概算8 USDのEngineering fee + 概算8 USD/時間 | Standard PCBA、実装後の書込み、対象品番、基板上の書込みI/F、HEX/BIN、操作手順、作業時間 |
| FCT | 概算16 USDのEngineering fee + 概算8 USD/時間 | Standard PCBA、DFM/写真、試験手順・合否条件、治具要否、デモ、作業時間 |

[式検証CSV](../../design_data/cp08_program_test_fee_sensitivity_v0.1.csv)は、労働時間を仮に1時間・10時間とした算術例である。DCUに必要な時間の見積ではない。実時間が未確認のため、完成原価には組み込まない。

なお、個別サービス案内ページにはProgramming 7.86 USD + 7.86 USD/時間、Power-on Testing 15.70 USD + 7.86 USD/時間という表示もある。今回は専用サービスページの概算値を感度式に使い、二つの表示を混ぜない。正式な発注条件と審査結果は未取得である。

裸PCBのFlying Probe Fully Test、PCBAのFlying Probe Test、Programming、FCTは目的と費用境界が異なる。裸PCB見積のTestingをFC/ESCのファームウェア書込みや飛行機能の合格証拠として扱わない。FCTや書込みが実施されても、G1〜G8、独立安全、20A級、実機飛行の合格とは別である。

## 4. 既存BOM・費用境界への影響

- B12（裸PCB）: 公開の仮定見積を取得したが、正式CAD、層構成、銅厚、外形、表面処理、パネル、検査条件が未確定なので、現行BOMの`PCB`はunknownのまま維持する。
- B13（実装・検査・書込み等）: 公開の選択費用式と概算固定費/時間単価を追加した。実接合点数、実装面、フィーダー、手実装、X-ray、書込み/試験時間、治具、歩留まりが未確定なので、`ASSEMBLY`、`PROGRAM`、`TEST`、`NRE`、`FIXTURE`、`MFG-OTHER`はunknownを維持する。
- `cp08_power_cost_boundary_v0.1.csv`、統合暫定BOM v0.2、販売価格感度 v0.2は変更しない。公開の仮定価格を既知の完成原価に加算せず、過去の部分和や残予算も再計算していない。
- CP-04/07/08の今回の調査単位は完了。正式設計と見積が必要なCP-04/07/08全体は部分実施のままとし、完了や量産承認とは扱わない。

## 5. 検証と残課題

`python3 scripts/test_manufacturing_cost_evidence.py`をPython 3.12.12で実行し、3件合格。6条件の費目和・1枚当たり価格、12条件のPCBA選択費用、8条件のProgramming/FCT式を確認した。既存CP-03の回帰テストとリポジトリ全体の静的検証はCIで確認する。ローカル全体検証、ERC/DRC、実FWビルド、実機、正式見積、発注は未実施。

次に必要な根拠:

1. 人間の独立再設計で比較する正式な外形・層構成・銅厚・配電/放熱条件と、同条件の裸PCB見積。
2. 実BOM/CPL、両面/片面、接合点、手実装、隠れ接合、パネルの実装条件。
3. 書込みI/Fと対象FW、書込み時間、電源投入を限定した試験手順、合否条件、治具、独立安全を侵害しない試験範囲。
4. 歩留まり、検査不良、再作業、梱包、送料・税を含む同条件の完成基板見積。

RISK-03/05/09はopen、G1〜G8未合格、製造・通電・飛行HOLDを維持する。
