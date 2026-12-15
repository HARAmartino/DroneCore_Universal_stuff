# ChatGPT（GPT-6.2）追加調査まとめ — R-001
| メタデータ | 値 |
|---|---|
| task_id / task_version | R-001 / v0.1（変更なし） |
| service / provider / model | ChatGPT / OpenAI / GPT-6.2（モデル情報） |
| interface・設定 | chat / thinking effort unknown |
| run_id / date | 2026-12-15-r02 / 2026-12-15 JST |
| design_baseline_commit / task_document_commit | e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72 / 289ac13d1fa5a42d2f2fec723abb2d28ed7fa920 |
| role / independence | followup / not_applicable（同じモデルのr01を参照、別モデルの独立報告ではない） |
| tools / limitations | Web検索・公開製品ページ・価格表閲覧、GitHub取得、JS算術。現行見積、実装、ビルド、実測、詳細データシート全頁照合なし |
| status | partial |
親報告: [r01](ChatGPT__GPT-6.2__2026-12-15-r01.md) / 3e893ec6fd2ccdfc695abaac225613f5e6cad5af / blob d993114847f78a01d2bb3d789b22260cedb548f8。
目的: 他モデルを待たず、初回の数値・根拠を再確認し、パッケージ選択と量産コストの比較不足を補う。元報告・共通課題を上書きしない。比較台帳の独立報告数は1のまま。

## 1. 結論
初回の4品番の価格表は今回閲覧したDigiKeyキャッシュで再確認できた。ただし在庫・価格取得時点が異なり、100枚分を即納できるという意味でもない。1000枚の正式見積は未取得。階段価格を利用した仮定シナリオを追加した。
重要な新しい比較軸は**MCU数とMCUパッケージサイズを分けること**。同じH743でも100/144/176ピンやUFBGAがあり、ESCを分離する場合にFC側の要求ピンが減るなら、2個のMCUでも旧176ピン1個より本体面積を抑える可能性がある。H745の144ピンデュアルコアもBの追加候補。H7A3はRAMが大きいがCPUクロックが低く、3FWの実績や資源は未確認。どの構成も採用・適合・安全は未確認。

## 2. 共通条件
R-001 TASK、O-01〜21、現行要求、旧原本を維持する。一枚共用PCB、4ESC、3FW、独立安全、USB-C PD60W受電とセル監視、Wi-Fi、20A級目標、販売価格100〜150 USD程度（可能なら30 USD）。小型化で端子・機能・保護を削除しない。今回の比較は基板上のMCU本体面積・価格であり基板全体ではない。

## 3. 追加比較
### 3.1 メーカー公表パッケージ
| MCU・パッケージ候補 | 公称コア・メモリ | 本体外形 mm | 本体投影面積 mm² | 根拠 |
|---|---|---|---:|---|
| H743IIT6 LQFP176 | M7 480MHz / 2MB Flash・1MB RAM | 24×24 | 576 | S01 |
| H743ZIT6 LQFP144 | M7 480MHz / 2MB Flash・1MB RAM | 20×20 | 400 | S02 |
| H743VIT6 LQFP100 | M7 480MHz / 2MB Flash・1MB RAM | 14×14 | 196 | S03 |
| H743IIK6 UFBGA | 同系列 | 10×10 | 100 | S01 |
| H745ZI LQFP144 | M7 480＋M4 240MHz / 2MB Flash・1MB RAM | 20×20 | 400 | S04 |
| H747IIT6 LQFP176 | M7 480＋M4 240MHz / 2MB Flash・1MB RAM | 24×24 | 576 | S05 |
| H7A3II | M7 280MHz / 2MB Flash・約1.4MB RAM | 今回の比較対象外 | unknown | S06 |
| G474RET6 LQFP64 | M4 170MHz / 512KB・128KB | 10×10 | 100 | S07 |
| G071KBT6 LQFP32 | M0+ 64MHz / 128KB・36KB | 7×7 | 49 | S08 |
H7A3はRAM容量の比較候補に留める。Flashは2MBのままであり、速度や3FW対応の優位性は未証明。H745/H747の共有周辺資源、全候補の必要ピン・ADC・TIM・DMA・IRQ、電源、外部I/Fの成立は未検証。パッケージ変更で旧ピン表を流用できるとは限らない。

### 3.2 MCU本体面積の感度分析（仮定）
| 比較構成 | 面積 mm² | 旧A 576mm²との比 | 注意 |
|---|---:|---:|---|
| A: H743IIT6 | 576 | 100% | r01比較基準 |
| B追加: H745ZI | 400 | 69.4% | 144ピン適合未確認 |
| C旧: H743II＋G474RE | 676 | 117.4% | r01 |
| C小型FC仮定: H743VI＋G474RE | 296 | 51.4% | 100ピンFC適合と4ESC処理未確認 |
| D旧: H743II＋G071KB×4 | 772 | 134.0% | r01 |
| D小型FC仮定: H743VI＋G071KB×4 | 392 | 68.1% | 100ピンFC適合・既存ESC FW適合未確認 |
本体投影面積のみ。ランド・外周リード・配線・部品間隔・安全分離・放熱・検査・追加電源・基板層数は除外。UFBGAはファンアウト、実装・検査・リワーク費も評価する。重量/PCB面積/消費電力/全体原価をこの値から直接推定しない。A/Bも小型パッケージで成立する可能性があるので同じ最適化機会を与える。

### 3.3 価格再照合と数量感度
DigiKey日本の閲覧日2026-12-15、ページは4〜5か月前のキャッシュと表示。価格はJPY、税抜き。実見積・最新価格ではない。
| 品番 | 100枚相当の仮定階段 / 単価 | 1000枚相当の仮定階段 / 単価 | キャッシュの在庫・制約 |
|---|---|---|---|
| H743IIT6 | 80 / 2353.725 | 520 / 2178.76731 | 2258 |
| H747IIT6 | 100 / 2190.42 | 800 / 2024.785 | 515、標準LT30週 |
| G474RET6 | 100 / 1120.49 | 500 / 1040.76 | 0、標準LT52週、トレイ購入上限960との表示 |
| G071KBT6 | 100 / 376.49 | 500 / 344.918 | 228、標準LT52週 |
表示在庫やLTは今の供給保証ではない。1000枚ではG071×4=4000個を要する。最大表示階段単価を仮定して計算しただけで注文可能性は未確認。小型パッケージやH745の同条件価格は未取得。
| r01構成 | MCU部分のみ100枚シナリオ（円/基板） | 1000枚シナリオ（円/基板） |
|---|---:|---:|
| A | 2353.72 | 2178.77 |
| B | 2190.42 | 2024.79 |
| C | 3474.22 | 3219.53 |
| D | 3859.68 | 3558.44 |
MCU部品費のみ。調達数・タイミング・供給制約が異なり、正式な価格順位・総原価を示さない。
CとDのMCU費差は100枚仮定で 385.47 円/基板、1000枚仮定で 338.91 円/基板。独自ESC FWの開発・保守費、周辺部品・実装・検査・歩留まりまで含めた比較が必要。MCU費差のみで採用しない。販売価格の成立は未証明。

## 4. 主要主張
| Claim | 主張 | 種別 | 根拠 | 制限 |
|---|---|---|---|---|
| F01 | r01の4品番の階段価格を再確認 | confirmed-source | S09〜12 | 古いキャッシュ、供給未確認 |
| F02 | H743は複数パッケージ、H745ZIは144ピンのデュアルコア | confirmed-source | S01〜04 | 資源/ピン互換は別 |
| F03 | C/Dで小型FCを仮定した面積比較 | calculated | §3.2 | 本体のみ、成立未確認 |
| F04 | 1000枚仮定のMCU費 | calculated | §3.3 | 見積ではない |
| F05 | AM32 upstreamにG071対応、X500 v2に20A×4/4Sの記載 | confirmed-source | S13/14 | DCU適合と20A連続/ピーク不明 |
| F06 | Betaflight 4.5以降はconfigリポジトリでターゲット定義 | confirmed-source | S15 | 対応する固定FW/configペアの取得・ビルド未実施 |
| F07 | H7A3はRAM比較候補 | confirmed-source / hypothesis | S06 | DCU対応の証明なし |

## 5. 再現方法
価格式: A=h743、B=h747、C=h743+g474、D=h743+4*g071。入力は§3.3。面積式: 各パッケージ長さ×幅の算術和、比較比=合計/576×100。JSで計算した。FW・電気・温度・重量の検証なし。

## 6. 出典台帳（2026-12-15閲覧）
| ID | 資料 | URL | 該当箇所 |
|---|---|---|---|
| S01 | ST H743II | https://www.st.com/en/microcontrollers-microprocessors/stm32h743ii.html | 概要・品番別パッケージ |
| S02 | ST H743ZI | https://www.st.com/en/microcontrollers-microprocessors/stm32h743zi.html | 品番別パッケージ |
| S03 | ST H743VI | https://www.st.com/en/microcontrollers-microprocessors/stm32h743vi.html | 品番別パッケージ |
| S04 | ST H745ZI | https://www.st.com/en/microcontrollers-microprocessors/stm32h745zi.html | 概要・パッケージ |
| S05 | ST H747II | https://www.st.com/en/microcontrollers-microprocessors/stm32h747ii.html | 概要・パッケージ |
| S06 | ST H7A3II | https://www.st.com/en/microcontrollers-microprocessors/stm32h7a3ii.html | CPU・メモリ概要 |
| S07 | ST G474RE / DigiKey | https://www.st.com/en/microcontrollers-microprocessors/stm32g474re.html | 概要、パッケージはS11 |
| S08 | ST G071KB / DigiKey | https://www.st.com/ja/microcontrollers-microprocessors/stm32g071kb.html | 概要、パッケージはS12 |
| S09 | DigiKey H743IIT6 | https://www.digikey.jp/ja/products/detail/stmicroelectronics/STM32H743IIT6/7915904 | 数量・単価・在庫 |
| S10 | DigiKey H747IIT6 | https://www.digikey.jp/ja/products/detail/stmicroelectronics/STM32H747IIT6/10326796 | 同上 |
| S11 | DigiKey G474RET6 | https://www.digikey.jp/ja/products/detail/stmicroelectronics/STM32G474RET6/10326780 | 同上 |
| S12 | DigiKey G071KBT6 | https://www.digikey.jp/ja/products/detail/stmicroelectronics/STM32G071KBT6/9817788 | 同上 |
| S13 | AM32 upstream | https://github.com/am32-firmware/AM32 | README対応MCU、検索結果で確認、固定版未照合 |
| S14 | Holybro X500 v2 | https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2 | kit contents |
| S15 | Betaflight Cloud Build API | https://betaflight.com/docs/development/API/Cloud-Build-API | 4.5以降のconfig repository説明 |
メーカー製品ページ・価格表の版/更新日時は不明。全PDF・固定コミットの再取得やビルドは未実施。価格の正確な再現には本報告の取得値を使用し、最新見積とは区別する。

## 7. 次の検証・反対案
(1) FCのみと直接駆動で必要なピン/周辺資源を別に棚卸し、100/144/176/BGAで適合性を評価。旧ピン表をそのまま移植しない。
(2) 全候補の共通機能を含めたBOMの比較と調達条件を統一する。100/1000枚の同日見積、代替品・供給・実装/検査・保守負担を追加。
(3) 3FWの固定版ビルドと実容量、上流差分、Cの共通ESC制御の成立、Dの既存FW/ライセンス適合を独立検証する。
(4) 20A級の定格・熱・安全は既存G2/G5/G8計画で別検証。いずれも未完。
## 8. 引き継ぎ
r01を保全しr02を同一モデルの補足報告として登録。他モデルの独立調査へ結論を先に共有しない。比較未実施。回路・BOM・要件・ゲートは変更しない。製造・通電・飛行HOLD。
