# ChatGPT（GPT-6.2）調査まとめ — R-001
| メタデータ | 値 |
|---|---|
| task_id / task_version | R-001 / v0.1 |
| service / provider / model（確認元） | ChatGPT / OpenAI / GPT-6.2（実行環境のモデル情報） |
| interface・設定 | chat / thinking effort 不明 |
| run_id / date | 2026-12-15-r01 / 2026-12-15 JST |
| design_baseline_commit / task_document_commit | e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72 / 289ac13d1fa5a42d2f2fec723abb2d28ed7fa920 |
| role | independent（他モデル報告なし） |
| independence・既読資料 | independent from other R-001 reports; 本モデルは旧設計と課題作成に関与済みで背景知識あり。盲検ではない |
| tools / access limitations | GitHubファイル取得、公開Web検索/閲覧、JS四則演算。固定タグ/ファイルblob確認は一部。メーカー製品ページ中心、RM・データシートPDFの詳細照合、全コード/ビルド、実測、正式見積なし。価格は取得可能なキャッシュ値 |
| status | partial — 初回比較報告提出済み、成立性・原価・固定版の全評価未完 |

## 1. 結論要約
**FCとESCの処理分離を評価する方式C/Dを優先して詳しく調べる。A/Bは排除しない。採用提案ではなく調査順の仮説。** DCUの一枚PCBとMCU一個は異なる要求。O-07の3FW対応を考えると、飛行FWとモーター駆動の境界を既存のESCインターフェースに寄せる方が、3種類の上流への独自差分を抑える可能性がある。従来のH743直接駆動が物理的に不可能という証明はない。H747の追加M4はCPU処理分離に有利だが、2MB Flash・約1MB RAMはH743から増えず、周辺資源も独立4ESC用に倍増しない。Cの1個で4ESCを担うコントローラーも未実証。Dは1モーターごとの既存ESC FWを再利用する比較基準であり、5MCUを最終採用する主張ではない。Dの既存技術再利用でC/A/Bの独自開発コストに比較基準を与える。
最重要の未解決点: 4ESCの実時間・ADC資源競合、FWのFlash/RAM余裕、Dの対象FW・回路適合、20A級の熱/定格、独立保護、総原価・重量。全候補ともG1〜G8未合格。

## 2. 共通条件と変更しない要求
基準の所有者判断・旧要件・現行差分を優先。代表小型・中型に同じ一枚PCB、はんだ付け不要、4BLDC、機上安全、独立停止、USB-C PD60W受電・セル監視、Wi-Fi既存MUSTを共通。Bluetooth/5G等は規格ごとに外付けも可。3FWは個別起動。ESC専用MCUゼロはSHOULD。画像処理は外部。X500 v2の20A級、3S〜6Sは旧候補、連続/ピーク・温度・測定点は未確定。完成基板の販売価格100〜150 USD程度・可能なら30 USD程度。5万円は機体総額と暫定解釈。回路採用・実機・製造等は非対象。旧BOM・ピン配置・仮外形は確定仕様ではない。

## 3. 比較表
A=H743IIT6直接駆動、B=H747IIT6 M7/ESC側M4分担、C=H743IIT6＋G474RET6（4ESC共通MCU候補）、D=H743IIT6＋G071KBT6×4（AM32等の既存1モーターESC FWを評価する比較候補）。CのG474・DのG071は比較用例であり最終品番・パッケージではない。共通の無線/充電IC等は個数比較から除外。
| 評価軸 | A | B | C | D |
|---|---|---|---|---|
| FC/ESC用MCUパッケージ数 | 1 | 1 | 2 | 5 |
| CPU（最大公称） | M7 480MHz | M7 480＋M4 240MHz（合算性能ではない） | M7 480＋M4 170MHz | M7 480＋M0+ 64MHz×4 |
| Flash/RAM（公称） | 2MB/約1MB | 同じ総量を両コアで分配 | FC 2MB/約1MB＋ESC 512KB/128KB | FC同左＋各ESC 128KB/36KB |
| ADC/TIM/DMA/IRQ・バス | FCと直接競合。旧資源表の成立未確認 | CPUは分離できるが共有周辺・メモリの所有権が必要 | FCとESCのMCU資源は分離。4系統をESC側で処理できるか未確認 | 各ESCで資源分離。既存FW/対象品番・ドライバー適合未確認 |
| 最悪CPU負荷・タイミング | unknown | unknown | unknown | unknown |
| FCのFW容量余裕 | unknown | unknown、追加ESCイメージと共有領域 | unknown、ESC容量別 | unknown、ESC容量別 |
| 3FWへの移植 | 3FWのモーター出力層/資源制御への独自差分が大きくなり得る | H747ボード/起動/IPC/ESC側FW、3FW側境界を追加 | H743ボード＋標準ESC出力を使う可能性。ESC共通FWは独自開発 | H743ボード＋既存ESC出力を使う可能性。既存ESC FWの適合・ライセンス確認 |
| 標準指令/状態 | 内部API等、各FWへの橋渡し必要 | IPC等の橋渡し・状態取得が必要 | DShot等の既存境界候補、実装と機能検証が必要 | 既存DShot対応ESC FWを評価、設定/更新/状態機能は版別に検証 |
| 故障分離 | 共通MCU障害が全系統に波及し得る | 同一ダイ/電源/リセット等の共通原因が残る | FCとESCの資源分離、ESC側障害は4系統に波及し得る | ESCごとの論理分離、共通電池/PCB/保護の故障は残る |
| 独立安全 | 全方式に必要。MCU個数のみで安全証明にならない | 同左 | 同左 | 同左 |
| MCU本体面積の算術和（mm²） | 576 | 576 | 676 | 772 |
| MCU部品費参考（JPY/基板、約100枚の階段価格） | 約2354 | 約2190 | 約3474 | 約3860（G071×4は400個発注想定、100個階段の単価） |
| 追加クロック/電源/受動部品・検査 | 基準、詳細unknown | デュアルコア用電源/起動構成の差分unknown | MCU1個分の周辺・接続・書込検査増加、数量unknown | MCU4個分、独立書込/検査/更新の負担、数量unknown |
| 完成重量/PCB面積/消費電力/熱/総原価 | unknown | unknown | unknown | unknown |
| 20A級適合 | 未実証、駆動電流は主にパワー段/配電/放熱の問題 | 同左 | 同左 | 同左 |
| 拡張・後方互換・初心者への影響 | 上流差分・復旧依存が増える可能性 | 2イメージの整合・復旧支援が必要 | FCとESCの更新境界の明示・再利用 | ESC設定/個別更新が複雑になる可能性。出荷時設定・既存ツールの利用可否を検証 |
| 検証負担（定性仮説） | 3FW×直接駆動統合の負担大 | 共有資源＋起動/IPC＋複数FW | 4ESC独自FW＋FC側標準境界の検証 | 既存ESC FW適合・4系統・更新・安全統合の検証 |
公称値/面積/価格の根拠 S01–04,S12–15。価格はキャッシュ時点不統一のため順位・調達保証に用いない。面積は本体のみ、ランド/配線/電源/放熱/間隔/周辺部品を含まず、基板重量や寸法を推定しない。

### 3.1 FW別の既存根拠と追加作業
| FW・参照固定版 | 確認内容 | 追加検証 |
|---|---|---|
| PX4 v1.16.0 / fmu-v6c | 固定タグ default.px4board blob e6b812fffd8f1c7812aaca85630190d4d4a508b6。Cortex-M7、board ADC、DShot等。公式Pixhawk6CはH743。S05/S06 | NuttX submodule/全コミット固定、timer_config・DMA・ADC/IRQ・SPI・USB・ログ・メモリマップを取得し、DCUとの差分・最悪負荷・ビルドを評価 |
| ArduPilot Copter-4.6.3 / Pixhawk6C | 固定タグ hwdef.dat blob d7a8bd14badd2d74f82d1ac5a0498429431a047e。H743、2048KB Flash、128KB先頭予約、TIM2 OSタイマー、UART/USB/タイマー出力、DMA優先設定。S07/S08 | ChibiOS版・メモリ・ボード定義/ドライバーと出力割当・DMA競合、機上安全/設定・復旧を評価 |
| Betaflight 4.5系の参照 / MATEKH743 | config短縮コミット18e0321、config.h blob bdeb937f4b78251c03add173c9fcfbd55b36de4e。H743、IMU候補、SD、モーター/タイマーマッピング。4.5公式資料はDShot対応。S09/S10 | FW本体4.5.2の指定パス取得404、対応する正確なFWタグ/コミットとconfigの組合せは未固定。ビルド、DShot/設定・安全、Wi-Fi等の機能差を個別評価 |
既存H743ターゲットの存在は同一DCUで動作する証明ではない。H747について3FWの同一基板対応やM4利用を確認していない。4.5/4.6/1.16は参照版で最新版の主張ではない。全FWの外部位置/速度指令の等価性は前提にしない。対応端末・通信・センサー・ログ・充電/保護の統合は別途評価。

## 4. 主要主張と根拠
| Claim ID | 主張 | 種別 | Source ID・計算/条件 | 反証・制限 |
|---|---|---|---|---|
| CL01 | H743IIとH747IIの公称Flash/RAM総量は同程度。H747は追加M4 | confirmed-source | S01,S02 | 実際の利用可能メモリ・割当は別 |
| CL02 | H747で周辺資源がコアごとに独立複製されるとは限らない | confirmed-source | S02、S16検索要旨（共有資源） | RMの詳細、バス競合未照合 |
| CL03 | 3FWにH743の既存ターゲット例がある | confirmed-source | S05,S07,S09 | DCU、H747の対応未確認 |
| CL04 | 3FWに既存DShot経路がある | confirmed-source | S06,S08,S10 | 共通の機能/テレメトリ/モードの完全互換は未確認 |
| CL05 | AM32 upstream READMEにG071対応記載 | confirmed-source | S11 | 4モーター単一MCU対応やDCU回路適合を示さない。固定タグ未照合 |
| CL06 | C/DでFCの上流改変を抑える可能性 | hypothesis | CL03–05 | 安全・設定・更新・実装・保守の差分次第 |
| CL07 | MCU本体面積と部品費参考値 | calculated | S01–04,S12–15、§5 | 本体面積・過去キャッシュの階段価格のみ |
| CL08 | X500 v2は20A ESC×4・4S対応と公式記載 | confirmed-source | S17 | 連続/ピーク、熱条件、電流測定点不明 |
| CL09 | 旧ADC候補表は18信号、ADC3に複数モーターの候補が重複 | confirmed-source | R02 | 現行ADC配置は候補、G1合格でない |
| CL10 | H747/C/Dで安全が自動的に成立するわけではない | hypothesis | R01,R03,CL02 | ハザード分析と承認済み独立保護検証が必要 |
| CL11 | 旧DRV8323はゲートドライバーでESC制御MCUの代替ではない | confirmed-source | S18 | 外付けパワー段/制御/保護を評価 |

## 5. 計算・再現方法・検証
### 5.1 MCU単体コスト・面積
価格はDigiKey日本の取得ページに表示された税抜き階段価格（2026-12-15 JST閲覧、キャッシュ取得時点は不統一、発注見積なし）。単位JPY。100枚相当、H743は80個階段を100個に適用する仮定、G071は400個に100個階段を適用する仮定。送料・税・在庫制約・他部品・実装・検査・歩留まりを除く。実際の1000枚の価格はunknown。為替変換なし。販売USD目標との比較は現行見積・為替・流通費の確定後に行う。
| MPN | 取得された数量階段 | 価格（JPY/個） |
|---|---|---:|
| STM32H743IIT6 | 80 | 2353.725 |
| STM32H747IIT6 | 100 | 2190.42 |
| STM32G474RET6 | 100 | 1120.49 |
| STM32G071KBT6 | 100 | 376.49 |
算術: A=2353.725、B=2190.42、C=2353.725+1120.49=3474.215、D=2353.725+4×376.49=3859.685。小数を四捨五入して報告する（D約3860円）。同じ取得時点での再見積が必須。パッケージ本体面積 A/B=24×24=576、C=576+10×10=676、D=576+4×7×7=772 mm²。H743/H747 LQFP同じ外形でもピン互換を仮定しない。小型パッケージの採用で比較が変わるので別途検討。
全候補の総費用= MCU費＋共通機能費＋候補依存の周辺/安全/電源/PCB/実装/検査/歩留まり＋製品化・保守費。公称MHzからWやgを算出しない。完成基板の販売価格達成は未証明。

### 5.2 検証計画と判定境界
旧ADC資源表ではM1/2のBEMFと複数電流信号がADC3に集約候補。タイマーAFの確認数は39だが、AFだけでは実時間資源・競合・独立保護は証明できない。固定版のソース、メーカーのRM/ピンXML、リンカーマップとメモリ使用、CPU・遅延計測を含む既存G1計画を継続する。G1〜G8の受入値は技術・人間レビュー後に決める。C/Dも電力・熱・安全・対応FWの検証を省略しない。今回実行はGitHubファイル取得と資料比較・四則演算のみ。コードビルド、CubeMX、ハードウェア、ERC/DRC、ローカルPython検証なし。

## 6. 出典台帳
閲覧日: 2026-12-15 JST。製品Webページの版/更新日はunknown、公開文書の固定版は表記のもの。外部資料の完全なアーカイブは未取得。
| ID | 発行者・資料 | URL / 固定ref | 版/参照箇所 | Claim |
|---|---|---|---|---|
| S01 | ST H743II | https://www.st.com/en/microcontrollers-microprocessors/stm32h743ii.html | 製品概要・package | CL01/07 |
| S02 | ST H747II | https://www.st.com/en/microcontrollers-microprocessors/stm32h747ii.html | 製品概要・package | CL01/02/07 |
| S03 | ST G474RE | https://www.st.com/en/microcontrollers-microprocessors/stm32g474re.html | 概要・memory・package | CL07 |
| S04 | ST G071KB | https://www.st.com/en/microcontrollers-microprocessors/stm32g071kb.html | 概要・package | CL07 |
| S05 | PX4 fmu-v6c | https://github.com/PX4/PX4-Autopilot/blob/v1.16.0/boards/px4/fmu-v6c/default.px4board ; https://docs.px4.io/v1.16/en/flight_controller/pixhawk6c | v1.16.0 / board config; v1.16 hardware | CL03 |
| S06 | PX4 DShot | https://docs.px4.io/v1.16/en/peripherals/dshot | v1.16 / hardware support | CL04 |
| S07 | ArduPilot hwdef | https://github.com/ArduPilot/ardupilot/blob/Copter-4.6.3/libraries/AP_HAL_ChibiOS/hwdef/Pixhawk6C/hwdef.dat | Copter-4.6.3 / MCU, FLASH, timers, DMA | CL03 |
| S08 | ArduPilot DShot | https://ardupilot.org/copter/docs/common-dshot-escs.html | rolling / ESC support | CL04 |
| S09 | Betaflight config | https://github.com/betaflight/config/blob/18e0321/configs/MATEKH743/config.h | short commit 18e0321 / FC_TARGET_MCU, TIMER_PIN_MAPPING | CL03 |
| S10 | Betaflight 4.5 notes | https://betaflight.com/docs/wiki/release/Betaflight-4-5-Release-Notes ; https://betaflight.com/docs/wiki/getting-started/hardware/esc-firmware | 4.5 / DShot | CL04 |
| S11 | AM32 upstream | https://github.com/am32-firmware/AM32 | README / supported MCUs（rolling・検索要旨） | CL05 |
| S12 | DigiKey H743 | https://www.digikey.jp/ja/products/detail/stmicroelectronics/STM32H743IIT6/7915904 | cache / 80個単価 | CL07 |
| S13 | DigiKey H747 | https://www.digikey.jp/ja/products/detail/stmicroelectronics/STM32H747IIT6/10326796 | cache / 100個単価 | CL07 |
| S14 | DigiKey G474 | https://www.digikey.jp/en/products/detail/stmicroelectronics/STM32G474RET6/10326780 | cache / 100個単価 | CL07 |
| S15 | DigiKey G071 | https://www.digikey.jp/ja/products/detail/stmicroelectronics/STM32G071KBT6/9817788 | cache / 100個単価 | CL07 |
| S16 | ST AN5617 Rev2 | https://www.st.com/resource/en/application_note/an5617-stm32h745755-and-stm32h747757-lines-interprocessor-communications-stmicroelectronics.pdf | 検索要旨のみ、本文詳細未確認 | CL02補助 |
| S17 | Holybro X500 v2 | https://holybro.com/collections/multicopter-kit/products/px4-development-kit-x500-v2 | kit contents / ESC | CL08 |
| S18 | TI DRV8323 | https://www.ti.com/product/DRV8323 | product overview | CL11 |
R01: 設計基準SHAのOWNER_DECISIONS、REQUIREMENTS_CURRENT、v0.2草案、ARCHITECTURE、G1/複数FW計画、COST_TARGET_STRATEGY。R02: hardware/kicad_v0.3_review/ADC_DMA_resource_candidates_v0.3.csv および PIN_AF_checked_39.csv。R03: docs/SAFETY.md。いずれも同一基準SHA。

## 7. 未決・反対案・次の検証
Aが全3FWで十分な資源・小差分・独立安全を達成できるなら、部品数の利点から有力。Bが共有資源・メモリ・起動・障害境界を管理でき、FW差分/総原価でCを上回れば有力。Cは4ESCを1追加MCUで処理できる証拠が必須。Dは既存FWの固定版と対象回路での適合、4個の部品・書込・検査・更新負担が許容されることが必要。
追加レビュー課題: (1) 3FWそれぞれの固定版・実際の利用Flash/RAM・上流のESC境界、(2) A/B/Cの資源競合と時間予算、(3) Dの既存ESC FWの適合とライセンス、(4) 20A級・電源/熱・小型機適合、(5) 同日/同数量の総原価・重量・電力の比較。(6) 安全・充電時インターロック・独立停止、更新/復旧に関する人間レビュー。いずれも未完。比較相手にはこの報告を先に渡さず共通TASKを渡す。

## 8. 引き継ぎ
初回報告を保存。根拠と計算の机上比較に限定。統合台帳は単独報告とし、他モデルの独立報告を待つ状態。別サービス実行・実測・技術採用なし。G1〜G8および製造・通電・飛行HOLDを維持。人間によるゼロベース再設計用の参考資料。
