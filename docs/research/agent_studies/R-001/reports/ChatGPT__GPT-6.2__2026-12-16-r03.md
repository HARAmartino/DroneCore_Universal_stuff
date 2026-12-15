# ChatGPT（GPT-6.2）根拠監査・訂正追補 — R-001 / CP-01
| メタデータ | 値 |
|---|---|
| task_id / task_version | R-001 / v0.1 |
| service / provider / model | ChatGPT / OpenAI / GPT-6.2（実行環境のモデル情報） |
| interface / run_id / date | chat / 2026-12-16-r03 / 2026-12-16 JST |
| design_baseline_commit / task_document_commit | e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72 / 289ac13d1fa5a42d2f2fec723abb2d28ed7fa920 |
| role / independence | followup / not_applicable。r01/r02の自己監査であり独立報告の追加ではない |
| audit snapshot | c81e1555d8ab53ae9e1c081868984605fb4e293c |
| tools / limitations | 公開Web本文の再取得・検索結果、GitHub固定ref取得、JS計算。取得時点のWebキャッシュを含む。正式データシート全頁、RM、実機、全上流ビルド、正式見積なし |
| status | partial（優先技術根拠の再確認を実施、旧調査全出典の監査は未完） |

## 1. 結論
r01/r02の主なMCU公称仕様、パッケージ外形、4品番の価格階段、既存3FWの参照ボード定義、X500 v2のキット表記を再確認した。比較結果は従前どおり仮説。特に価格情報を現行購入可能価格と扱わないこと、BetaflightのFW/configの固定ペアが未取得であること、ADC3候補の競合が解消されていないことを強調する。原報告は履歴保全。過去の閲覧日・実行履歴は今回の再取得から証明できない。今回の確認日は2026-12-16であり、以前の閲覧記録を遡及して保証しない。

## 2. 共通条件
R-001 TASK、O-01〜21、現行要件、旧原本を維持。主力一枚PCB、3FW個別起動、4ESC、PD60W受電、セル監視、独立安全、20A級目標を変更しない。G1〜G8未合格、製造・通電・飛行HOLD。採用構成の変更なし。

## 3. 優先監査台帳
判定は「再確認」「限定確認」「未確認」。再確認は記載の範囲の根拠を再取得できたという意味であり、技術適合の合格ではない。
| 対象（旧主張） | 判定 | 今回の根拠と範囲 | 残件・訂正 |
|---|---|---|---|
| r01 CL01 / r02 F02,F07: H743/H747/H745/H7A3 | 再確認 | ST製品概要・メモリ欄。H743/H747/H745は2MB Flash級・公称1MB RAM級、H7A3は2MB・約1.4MB、280MHz | 実使用可能RAMはリンカー・バンク/予約等に依存。H7A3の適合は仮説。F07の事実と推奨仮説を分ける |
| r01 CL02 | 限定確認 | STのH747/H745概要は両コアとデバイス全体の周辺資源を記載 | RM・共有資源の所有権/バス競合・AN5617本文未照合 |
| r01 CL03 | 再確認 | PX4 v1.16.0 fmu-v6c、ArduPilot Copter-4.6.3 Pixhawk6C、Betaflight config 18e0321の既存ファイルを再取得し下記blob一致 | Betaflight本体とconfigの組合せ、DCUのビルドと移植は未確認 |
| r01 CL04 / r02 F06 | 限定確認 | PX4 v1.16 DShot、ArduPilot DShot、Betaflight DShot API、Cloud Build APIの4.5以降のターゲット説明 | ArduPilot/Betaflight公開ガイドはrolling。機能同等性・固定版の実装未確認 |
| r01 CL05 / r02 F05 (AM32) | 限定確認 | AM32公開リポジトリのg071makefile.mkの存在を本文で確認 | 固定コミット、READMEの対象・実装/回路/ライセンスは未照合。4ESC集約の根拠にはしない |
| r01 CL06,CL10 | 仮説・未確認 | 設計比較と安全要求 | 上流差分・保護・実時間成立性の評価が必要 |
| r01 CL07 / r02 F01,F03,F04 | 再確認（算術・表示値） | STのMPN別外形（H743 II/ZI/VI、H747、H745）、STのG4/G0概要、DigiKeyのG474/G071外形・4価格階段 | 配線/ランド/実装/重量・電力・供給は未確認。下記訂正 |
| r01 CL08 / r02 F05 (X500) | 再確認 | Holybro Store kit contents: 20A表記のESC×4、4S互換。旧docs.holybro URLの直接取得は失敗、公式販売ページで代替 | 20Aの連続/ピーク/測定点/熱条件は依然不明 |
| r01 CL09 | 再確認（旧台帳の記載のみ） | 旧ADC候補18行、うちADC3候補10行、旧AF確認39行 | AF・ADC割当の正当性、競合解消は未確認 |
| r01 CL11 | 再確認 | TI DRV8323製品概要: 三相ゲートドライバー、電流シャントアンプ付き | パワー段設計・保護の適合は未確認 |

## 4. 訂正・条件の明確化
価格：閲覧できたDigiKey日本ページは取得時点から4〜5か月前のクロール表示。r01のG474価格URLは /en/ だが今回使用した日本語 /ja/ ページでJPY表示を確認。r02の数量別算術は一致する。100/1000枚とは発注数量の仮定であり、適用される正式価格階段ではない。G071は100枚でも400個必要だが表示在庫228個。G474は表示在庫0、上限960個の表示があり1000枚分の即時調達は立証されていない。H747は表示在庫515個。これらは過去の表示であり現時点の供給断定ではない。
| MPN | 100枚仮定の階段・円/個 | 1000枚仮定の階段・円/個 |
|---|---:|---:|
| H743IIT6 | 80 / 2353.725 | 520 / 2178.76731 |
| H747IIT6 | 100 / 2190.42 | 800 / 2024.785 |
| G474RET6 | 100 / 1120.49 | 500 / 1040.76 |
| G071KBT6 | 100 / 376.49 | 500 / 344.918 |
A/B/C/DのMCU費（円/基板）: 100枚仮定 2353.725 / 2190.42 / 3474.215 / 3859.685、1000枚仮定 2178.76731 / 2024.785 / 3219.52731 / 3558.43931。DはH743+4×G071。税/送料/他部品/実装/検査/歩留まり/開発を含まない。正式見積に置換するまで価格順位・販売価格成立の証明に用いない。
面積：旧LQFP176の24×24=576mm²、LQFP144の20×20=400、LQFP100の14×14=196、UFBGA 10×10=100。H743IIK6のメーカー表記はUFBGA 176+25。G474 10×10、G071 7×7は流通側の品番属性で確認、正式機械図面は未取得。小型FC仮定 C=196+100=296、D=196+4×49=392。いずれも本体投影面積だけ。構成ごとの最適パッケージ・機能適合・実装面積は未確認。

## 5. 再取得の証拠
| Source | URL / repo+ref | 参照箇所 |
|---|---|---|
| A01 | https://www.st.com/en/microcontrollers-microprocessors/stm32h743ii.html | Product overview / All features / Quality and Reliability |
| A02 | https://www.st.com/en/microcontrollers-microprocessors/stm32h747ii.html | 同上 |
| A03 | https://www.st.com/en/microcontrollers-microprocessors/stm32h745zi.html | 同上 |
| A04 | https://www.st.com/en/microcontrollers-microprocessors/stm32h743zi.html ; https://www.st.com/en/microcontrollers-microprocessors/stm32h743vi.html | Quality and Reliability |
| A05 | https://www.st.com/en/microcontrollers-microprocessors/stm32h7a3ii.html | Product overview / Memories |
| A06 | https://www.st.com/en/microcontrollers-microprocessors/stm32g474re.html ; https://www.st.com/en/microcontrollers-microprocessors/stm32g071kb.html | Product overview / core / memory |
| A07 | https://www.digikey.jp/ja/products/detail/stmicroelectronics/STM32H743IIT6/7915904 | JPY価格表、80/520階段 |
| A08 | https://www.digikey.jp/ja/products/detail/stmicroelectronics/STM32H747IIT6/10326796 | 100/800階段 |
| A09 | https://www.digikey.jp/ja/products/detail/stmicroelectronics/STM32G474RET6/10326780 | 100/500階段、10×10、在庫・上限 |
| A10 | https://www.digikey.jp/ja/products/detail/stmicroelectronics/STM32G071KBT6/9817788 | 100/500階段、7×7、在庫 |
| A11 | https://github.com/PX4/PX4-Autopilot/blob/v1.16.0/boards/px4/fmu-v6c/default.px4board | blob e6b812fffd8f1c7812aaca85630190d4d4a508b6、ARCHITECTURE / DRIVERS_DSHOT |
| A12 | https://github.com/ArduPilot/ardupilot/blob/Copter-4.6.3/libraries/AP_HAL_ChibiOS/hwdef/Pixhawk6C/hwdef.dat | blob d7a8bd14badd2d74f82d1ac5a0498429431a047e、H743 / Flash / OS timer |
| A13 | https://github.com/betaflight/config/blob/18e0321/configs/MATEKH743/config.h | blob bdeb937f4b78251c03add173c9fcfbd55b36de4e、FC_TARGET_MCU |
| A14 | https://docs.px4.io/v1.16/en/peripherals/dshot ; https://ardupilot.org/copter/docs/common-dshot-escs.html ; https://betaflight.com/docs/development/API/Dshot | DShot guide / API |
| A15 | https://betaflight.com/docs/development/API/Cloud-Build-API | Firmware 4.5 |
| A16 | https://github.com/am32-firmware/AM32 | repository listing、g071makefile.mk |
| A17 | https://holybro.com/products/px4-development-kit-x500-v2 | kit contents |
| A18 | https://www.ti.com/product/DRV8323 | overview |
A01〜10, A14〜18は2026-12-16に公開ページ取得（更新日時/データシート版は未固定、キャッシュ）。A11〜13はGitHub固定refで取得。PX4 hardware guide v1.16も取得したが今回のファイル照合だけでMCU全設定を証明しない。

## 6. 旧調査の優先サンプル監査（CP-01）
旧文書の閲覧記録そのものは証明できない。ここで実際に開いた範囲のみ再確認し、残りを未監査と明記する。
| 旧資料 | 再確認した出典・主張 | 残件 |
|---|---|---|
| PERIPHERAL_ECOSYSTEM_BENCHMARK | S6 PX4 MAVSDK（https://docs.px4.io/main/en/robotics/mavsdk）、S9 ArduPilot companion（https://ardupilot.org/copter/docs/common-companion-computers.html）本文で外部処理の役割を確認。S12 Betaflight companion URLの直接取得は失敗、公式検索結果でRC入力 over MSPとの記載のみ確認 | S12本文/版、その他9資料、DCU適合は未監査。位置/速度目標APIとの同等性なし |
| LONG_TERM_IMPACT_BENCHMARK | S1 Raspberry Pi Foundation（https://www.raspberrypi.org/about/）の教育目的、S10 micro:bit 2025報告（https://microbit.org/news/2025-12-29/our-impact-in-2025/）の対象キャンペーンで英国小学校90%超への配布を再確認 | 残り12出典、因果効果は未監査 |
| BUILD_BARRIER_ANALYSIS | S2 PX4 standard config（https://docs.px4.io/main/en/config/）の設定・校正項目、S4 ArduPilot prearm（https://ardupilot.org/copter/docs/common-prearm-safety-checks.html）ページ取得、S5 Betaflight setup（https://betaflight.com/docs/wiki/getting-started/setup-guide）の基本RC知識を前提とする説明、S8 Bitcraze troubleshooting（https://www.bitcraze.io/support/troubleshooting/）の問題解決項目 | S4の詳細条件と残り4資料、初心者の実測は未監査。障壁分類の仮説状態を維持 |

## 7. 未完・次の検証
CP-01は部分実施。旧調査の残り資料、固定版Betaflight本体/config、AM32固定版・権利、メーカーPDF/RM、同日調達見積は残件。CP-05/06等と連携して確認する。今回実行は公開資料・GitHub取得と算術。ビルド・実機・ERC/DRCなし。独立比較の結論を変更せず元報告を保存。他モデルに本追補を先に提示しない。

## 8. 引き継ぎ
比較台帳に自己監査として登録、独立報告数は1。既存要件・回路・BOM・ゲート変更なし。人間の独立再設計の参考。製造・通電・飛行HOLD。
