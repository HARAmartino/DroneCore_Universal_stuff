# ChatGPT（GPT-6.2）調査まとめ — CP-04 共通部品・機能統合 r01
2026-12-16 JST / design baseline 2353fa95258cad863e4b3babb05b1c7854911e08 / status: partial
役割: ChatGPTの先行調査。R-001の独立報告数に加えない。公開Web製品ページ/参照設計概要/流通価格表示とGitHubの現行要求・旧BOMを取得。PDF全頁・回路ファイル・固定版全FW・同日正式見積・実測は未取得。モデル: GPT-6.2（実行環境）、thinking effort unknown。

## 1. 結論と範囲
一枚共用PCB、3FW、4ESC、20A級、PD60W受電、3S〜6S初期候補、Wi-Fi IP、セル監視・独立保護を維持。部品の内蔵機能が多いことは安全・適合の証明ではない。候補22件を[台帳](../../design_data/common_component_candidates_v0.1.csv)に整理。構成A〜Dに共通する機能の比較であり、同じ部品が全構成に適合するとは限らない。初期優先調査はPD/充電の既存参照設計、小型C5、3.3V CAN、IMUの組合せ。主力の6S候補を外すことや保護・冗長性を削ることはしない。旧BOMの費用を新候補に流用しない。

## 2. 重要な統合候補
| 領域 | 比較と根拠 | 判断・次の検証 |
|---|---|---|
| PD受電 | TPS25730Aは管理済み電源経路を内蔵し抵抗設定が可能（S01）。TPS25751とBQ25756を組み合わせた参照設計もある（S02/R02） | PD専用ファームウェアや外付け部品を減らせる可能性。USBデータ共存・交渉失敗・独立停止を別評価。採用なし |
| 充電 | BQ25756Eは1〜7S向け、外付け電力段が必要（S03）。BQ25790は充電用4スイッチとBATFETを内蔵するが1〜4Sのみ（S05） | 6S候補を維持する限りBQ25790を主力の直接置換案としない。参考比較として保留。外付け段の重さと放熱をCP-07で評価 |
| 電池監視 | BQ76942は3〜10S、BQ76952は3〜16S（S06/07） | 3〜6Sならまず42の既存案を評価。52は追加範囲の価値比較。監視ICの保護機能のみで異常時の独立停止を満たすとは扱わない |
| 低圧電源 | LM76003の公称最大3.5A/60V、LMR36520は2A/65V（S08/09）。TPS62827は公称最大4A（S10）、旧BOMの2A表記は設計候補値。TPS7A20は300mA低雑音LDO（S11） | 5V/3.3Vの負荷・ピーク・発熱・電圧余裕から比較。3.3V入力→3.3V LDO出力を仮定しない。インダクタ内蔵電源モジュールも後続比較 |
| センサー | ICM-42688-P/42670-Pは同じ2.5×3mm本体投影面積、LNモード公称電流0.88/0.55mA（S12/13）。BMP390は2×2mm、24bit、最大200Hz（S14） | 2IMUを保った価格比較。42670-Pのドライバー/ノイズ/振動・同一機能・独立故障検出は未確認。既存42688-P採用例（S15）は有力な再利用根拠だがDCUでの合格ではない |
| 無線 | C5-WROOM 18×27.5mm、C5-MINI 15.4×21.3mm、両方2.4/5GHz Wi-Fi6＋BLE（S16検索要旨、S17公式文書一覧）。C6系は2.4GHzのみ（S18） | MINIの本体投影面積比較は495→328.02mm²、33.7%減（計算）。アンテナkeepout・実装・認証・価格/重量/電力未確認。5GHz Wi-Fiと携帯5Gは別。外付けローカル5Gを維持 |
| 外部I/F | TCAN3413は3.3V CAN FD・柔軟なI/O電圧・standby（S19）。JST GHは1.25mmロック式（S20） | CAN専用5V負荷低減の可能性。5Vレール全廃の根拠ではない。GHは信号/低電力用の比較に限定し、推進/主電源用定格端子を別調査 |
| ログ・安全・受動部品 | SPI NOR/microSDをFW別に比較する。外部watchdog TPS3431等（S21）や電圧監視統合候補、電源モジュール（S10） | 具体品番・ログ互換・電源断耐性、独立停止・ラッチ、電力段・受動部品の内訳は未確認。独立保護を簡略化しない |

旧15A/60A候補を現行保証値にしない。充電入力60Wと電池側電力は別。参照設計の効率・定格・部品点数をDCUに転用するには回路/BOM/熱の照合が必要。今回、設計詳細・製造手順は作成しない。

## 3. 価格・供給の参考スナップショット
2026-12-16 JSTにDigiKey日本の価格表を閲覧。取得表示は約4〜5か月前のキャッシュ、価格時点は不明。JPY税抜、CT/Digi-ReelまたはTRの表示。正式見積・現在庫ではない。送料/税/リール料金/最低発注/歩留まりは除外。
| ID | 部品 | 100個階段 JPY | 1000個階段 JPY | その他表示 | 過去表示在庫 |
|---|---|---:|---:|---|---:|
| P01 | ICM-42688-P | 628 | 562.148 | 500個580.020 | 0 |
| P02 | ICM-42670-P | 360.400 | 319.928 | 500個330.904 | 0 |
| P03 | BMP390 | 417.140 | 371.049 | 500個383.552 | 0 |
| P04 | ESP32-C5-WROOM-1-N4 | 658.830 | unknown | 250個625.084 CT、650個592.59385 TR | 475 |
全3センサーが過去表示で在庫0であり調達可能性は立証されていない。C5-MINIの同条件価格、他候補の100/1000個価格、重量・全動作電力、最新供給、代替品はunknown。P04は1000枚分の価格を決めるためのTR購入単位/余剰数・在庫を未確認のため計算に混ぜない。

## 4. CP-03形式への初回実データ投入
[センサー部分比較CSV](../../design_data/common_sensor_cost_scenarios_v0.1.csv)を作成。価格kind=estimate（過去表示を用いた仮定）、price_date=unknown、閲覧日/キャッシュ/URL/階段はprice_source。100/1000枚の各3構成、IMU2個とBMP390 1個を同じ範囲で比較。2個同品種の場合の購入数は200/2000だが、表示階段100/1000を仮に適用。同一条件の周辺回路費はunknown行を明示、重量/電力は全行unknown。値は1枚当たりの既知部分和。
| IMU構成（いずれも候補） | 100枚想定 | 1000枚想定 | 旧候補dual88との差 |
|---|---:|---:|---|
| dual88: 42688-P×2 | 1673.140円 | 1495.345円 | 基準 |
| mixed: 各1個 | 1405.540円 | 1253.125円 | 267.600 / 242.220円減 |
| dual70: 42670-P×2 | 1137.940円 | 1010.905円 | 535.200 / 484.440円減 |
計算: 数量×仮定階段単価の和。100枚dual88=2×628+417.14。1000枚mixed=562.148+319.928+371.049。列挙範囲でも支持部品費不明なので完全な合計はnull。構成ごとの機能等価性・価格順位・在庫・調達を保証しない。
メーカー公称LN電流の差0.33mA/個。仮に3.3Vで単純比較すると約1.089mW/個の差、2個なら約2.178mW。メーカーの詳細条件・電圧・実FW動作条件・周辺回路が未照合のため、電力CSVには入力しない。消費電力・重量の削減量はunknown。
C5本体面積: 18×27.5=495mm²、15.4×21.3=328.02mm²、差166.98mm²、比率33.73%減。基板全体の面積/重量の削減率ではない。

## 5. 一次資料と参照設計索引
閲覧日2026-12-16 JST。以下は製品ページ/検索取得の概要、PDF本文・回路/BOM・試験データ未解析。版がページに示される場合のみ記載。製品詳細は採用前に固定データシートで再確認。
| ID | URL | 参照箇所/版 |
|---|---|---|
| S01 | https://www.ti.com/product/TPS25730A | features, overview, datasheet Rev.A listed 2026-07-16 |
| S02 | https://www.ti.com/product/TPS25751 | product overview / compatible chargers |
| S03 | https://www.ti.com/product/BQ25756E | overview, 1–7S title, design resources |
| S04 | https://www.ti.com/product/BQ25756 | product overview/ EVM |
| S05 | https://www.ti.com/product/BQ25790 | features, integration, 1–4S |
| S06 | https://www.ti.com/product/ja-jp/BQ76942 | parametric table / EVM |
| S07 | https://www.ti.com/product/BQ76952 | parametric table |
| S08 | https://www.ti.com/product/LM76003 | product summary |
| S09 | https://www.ti.com/product/LMR36520 | parametric table |
| S10 | https://www.ti.com/product/ja-jp/TPS62827 | features, package, related modules |
| S11 | https://www.ti.com/product/TPS7A20 | product summary |
| S12 | https://www.invensense.tdk.com/en-us/products/6-axis/icm-42688-p | features, package, listed DS-000347 v1.9 |
| S13 | https://www.invensense.tdk.com/en-us/products/6-axis/icm-42670-p | features, package, listed DS-000451 v1.2 |
| S14 | https://www.bosch-sensortec.com/en/products/environmental-sensors/pressure-sensors/bmp390 | package, max sample rate, listed DS002 |
| S15 | https://docs.px4.io/v1.14/en/flight_controller/pixhawk6c | sensor list (search excerpt) |
| S16 | https://products.espressif.com/product-selector | C5 variants spec search excerpt; direct page retrieval failed |
| S17 | https://www.espressif.com/support/documents/technical-documents | document listing C5-MINI datasheet v1.4 (2026-09-14); WROOM v1.3 listed in Japanese module docs |
| S18 | https://www.espressif.com/en/module-category/esp32-c6-series | module series summary |
| S19 | https://www.ti.com/product/TCAN3413 | features / overview, Rev.A listed |
| S20 | https://www.jst-mfg.com/product/index.php?lang=2&series=105 | GH product profile |
| S21 | https://www.ti.com/product/TPS3431 | watchdog overview / related TPS3851 |
| P01 | https://www.digikey.jp/ja/products/detail/tdk-invensense/ICM-42688-P/10824934 | CT price table, stock |
| P02 | https://www.digikey.jp/ja/products/detail/tdk-invensense/ICM-42670-P/14319531 | CT price table, stock |
| P03 | https://www.digikey.jp/ja/products/detail/bosch-sensortec/BMP390/16164575 | CT price table, stock |
| P04 | https://www.digikey.jp/ja/products/detail/espressif-systems/ESP32-C5-WROOM-1-N4/27566799 | CT/TR price table, stock |
| R01 | https://www.ti.com/tool/PMP41100 | 27W sink-only、4–7S、TPS25730D+BQ25756E、参照BOM/試験/回路あり。60W・3S成立を示さない |
| R02 | https://www.ti.com/tool/PMP41062 | 100W級、4–10S、TPS25751+BQ25756、双方向。3S・DCU安全を示さない |
| R03 | https://www.ti.com/tool/BQ25756EEVM | 充電コントローラ評価資料 |
| R04 | https://www.ti.com/product/BQ76942 | BQ76942EVM資料一覧 |
| R05 | https://www.ti.com/tool/BQ25792EVM | 1–4S統合充電比較資料。主力6S候補には非適合 |
| R06 | https://www.ti.com/product/TCAN3413 | TCAN-SOIC8-EVM / IBIS資料一覧 |
資料の公開がDCUへの適合やライセンス許諾を意味するわけではない。

## 6. 残課題・引き継ぎ
CP-04は部分実施。22件は候補の初期棚卸しで全市場を網羅しない。次: CP-05/06でI/FとFWの固定版対応（特にIMU/ログ/無線）、CP-07でPD契約と電力予算・セル保護・独立停止・熱・定格、CP-04残件として全候補の同条件価格/重量/消費電力、代替、コネクター品番/定格、受動部品の内訳、正式資料の照合。CP-08で全体原価比較。実行した算術はJS、CP-03 Python集計は追加テストで確認する。R-001の他モデル報告なし。旧BOM・要求・安全ゲート変更なし。人間独立再設計用の参考、製造・通電・飛行HOLD。
