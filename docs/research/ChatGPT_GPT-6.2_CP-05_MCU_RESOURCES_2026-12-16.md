# ChatGPT（GPT-6.2）調査まとめ — CP-05 MCU資源・パッケージ r01
2026-12-16 JST / design baseline 806e5990477a1d1282896b56c79d19d077adc003 / status: partial
役割: 先行調査、R-001の同一モデル追補に相当し独立報告数に加えない。作成 GPT-6.2（実行環境）、thinking effort unknown。GitHub固定ref取得・JS集計と公開Web資料を使用。ピン候補の比較であり、回路変更・採用・実機・製造・通電・飛行は非対象。
根拠: O-01〜21、FC-001/005、ESC-001〜004、PWR-002/003、CHG、SNS、NET、NFR-003/005、SAF、現行要求、G1、複数FW/20A計画。主力一枚PCB、3FW、4ESC、PD60W、20A級、独立保護、共用・拡張性を維持。

## 1. 結論
- 従来の176ピン候補から電源/専用と未割当を分離すると、使用候補のI/Oは103本（モーター局所48、共通55）。これは旧方式の棚卸しであって最小必須ピン数ではない。温度・電池ID・拡張等の未割当や追加要件の影響は別。
- H743の100ピン版は82 I/Oのため旧103本を一対一で保てない。144ピン版は114 I/Oで数の上では余地があるが、旧信号8本のパッドが存在せず再配置が必要。176ピン版を必須と断定できない。
- H743 UFBGA176+25は旧使用パッドをすべて保持するが、物理位置は別。小型化・多層ファンアウト・検査・費用の比較が必要。
- H745ZI/H747IIは公称パッケージ端子数に対し使えるI/Oが少なく、単純な同ピン数の置換ではない。デュアルコア化だけで資源が増えるとはみなさない。
- FCとESCの処理を別MCUに分ける方式ではFC側の100ピンを検討できるが、共通55本にも19本のパッド再配置が必要。追加ESC側のG474RE（52 I/O）も、旧局所48本を維持し通信4本を仮定すると数の余地がなく、4系統集約を成立済みとしない。
- 既存3FWの参照ボードは既にタイマー/ADC/DMAを使用する。単一MCU直接駆動とデュアルコアの採用は、固定版の実時間所有権・安全・FW差分を確認してから比較する。

## 2. 旧信号の機能別棚卸し
[旧v0.3ピン表](../../hardware/kicad_v0.3_review/STM32H743_176pins_v0.3_review.csv)を使用。v0.1基本設計書は履歴とし、PA9のUSB/ESC競合はv0.3でPWMをPE11へ移した候補を参照する（動作未検証）。旧文書の予備39は本表の予備37と一致しないため混同しない。
| グループ | 旧候補数 | 処理分離時の扱い |
|---|---:|---|
| モーターPWM | 12 | ESC側局所処理候補 |
| モーター相許可 | 12 | ESC側、独立安全は削除しない |
| モーター電圧/電流計測 | 16 | ESC側局所処理候補 |
| モーターfault/enable request | 8 | ESC側局所処理候補、機上状態報告と独立保護は別途 |
| モーター局所小計 | 48 | 旧方式の信号数 |
| IMU（SPI×2、CS/DRDY込み） | 10 | FC側維持候補 |
| I2C（センサー、充電/監視） | 4 | FC側維持候補 |
| UART（GNSS、RC、Wi-Fi、拡張） | 8 | FC側維持候補 |
| USB | 3 | FC側維持候補 |
| CAN | 2 | FC側維持候補 |
| ログSPI | 4 | FC側維持候補 |
| 主電圧/電流 | 2 | FC側維持候補 |
| 充電状態 | 4 | FC側維持候補 |
| ARM_REQ / SAFETY_HEARTBEAT | 2 | FC側維持候補、独立回路の代替ではない |
| 補助GPIO | 8 | FC側維持候補 |
| 起動/クロック（I/O型のみ） | 6 | LSE/HSE、PB2固定候補、SWO |
| SWD | 2 | FC側維持候補 |
| 共通小計 | 55 | FC側候補 |
| 旧使用I/O合計 | 103 | 48+55 |
| 予備I/O | 37 | 将来拡張含む、用途未決 |
| 電源/専用分類 | 34 | 電源等の全接続条件を別確認 |
| NRST / BOOT0 | 2 | I/O集計から除外 |
| 全物理端子 | 176 | 103+37+34+2 |
上記は旧表の役割を保全した分類。モーター局所の移動は仮定で、FCへのfault/状態、独立停止、監視、温度、電池識別、通信手段・フロー制御、ログ媒体等に追加のI/Oが必要になり得る。GPIO増設ICを安全経路に入れてよいとは仮定しない。

## 3. パッケージ照合結果
メーカー公式 STM32_open_pin_data commit 45c04599e2e0a788c5ed9b6218dc5a28a36041f7（2026-11-16、CubeMX 6.19.0 subset）を固定し、6種類のH7のピン定義を取得。[比較CSV](../../design_data/cp05_legacy_signal_package_audit_v0.1.csv)に103行の同名パッド存在・物理位置・旧AF/ADC候補の存在を保存。旧パッド番号と新番号を混同しない。
| MCU候補 | パッケージ本体mm | XML I/O数 | 旧103本との差 | 旧使用パッド欠落（共通/局所） | 旧39 AF候補の欠落 | 旧18 ADC候補の群欠落 |
|---|---|---:|---:|---:|---:|---:|
| H743VIT6 | LQFP100 14×14 | 82 | -21 | 32 (19/13) | 4 | 8 |
| H743ZIT6 | LQFP144 20×20 | 114 | +11 | 8 (7/1) | 2 | 0 |
| H743IIT6 | LQFP176 24×24 | 140 | +37 | 0 | 0 | 0 |
| H743IIK6 | UFBGA176+25 10×10 | 140 | +37 | 0 | 0 | 0 |
| H745ZIT6 | LQFP144 20×20 | 99 | -4 | 18 (10/8) | 2 | 3 |
| H747IIT6 | LQFP176 24×24 | 114 | +11 | 8 (7/1) | 2 | 0 |
差は公称I/O型パッド数から旧使用103を引いた値で、実際に自由なGPIO数ではない。同名パッド欠落と、旧機能が別のピンで実現不能かは別の判定。AFは旧39のSignal名の存在確認で、AF番号・モード・電気条件や同時使用性は未検証。ADC群は同名パッドに旧候補群のうち少なくとも一つの正入力表記があるかの確認。全ADC群が同等という意味ではない。
同じ名前と物理番号の対を旧176行で照合するとH743IITxは176/176一致（発振・デバッグの別名、VDD33_USB表記を正規化）。H747IITxは同じ番号・名前の対が6/176のみ。H747は同じLQFP176でも電源/専用端子を含む回路再設計が必要。H743IIKxのボール番号は全て別。H745/747の数は固定XMLのType=I/Oの個数とIONb一致を根拠とする。

## 4. 構成別の初期資源予算（採用未決）
| R-001案 | 初期のI/O数量モデル | 机上判定・残件 |
|---|---|---|
| A H743直接制御 | 旧103 | 100ピンでは旧契約そのまま不可。144は数上+11、再配置・ADC/TIM/DMA/IRQ・拡張余裕が条件。176/BGAを比較に残す |
| B H745/H747コア分担 | 同じ103（コア分離は外部I/Oを減らさない） | H745ZIは旧契約そのまま不可。H747IIは数上+11、再配置と共有資源・起動/IPC・安全が条件 |
| C H743＋G474RE | FC: 55+4=59（4信号の仮定）、ESC: 48+4=52（同じ仮定） | H743VIは数上23の差、旧共通19本再配置とFW資源・追加安全/通信を評価。G474REは52 I/Oで余地0、発振・デバッグ・安全/状態等がさらに必要なら不足。4モーター集約は未成立のまま |
| D H743＋個別ESC | FC: 55+4=59（1モーター1信号の比較仮定） | H743VIの数上23の差、19本再配置、状態/通信/独立保護/更新等は別。ESC側は既存FW/回路の適合評価が必要 |
C/Dの4信号は最小限の数量感度を見る仮定で、通信方式・本数の決定ではない。G474REは固定XML 52 I/O・ADC入力候補パッド26、メーカー製品概要では5 ADCとHRTIM等を記載。しかし4系統の独立制御、アナログ入力の同時成立、CPU時間、保護・故障分離、FW実績を証明していない。追加端子を別用途と兼用することや集約のための安全削減を正当化しない。
本体面積のみ: H743ZIは400/576=69.4%、H743VIは196/576=34.0%、H743IIK6は100/576=17.4%。BGAファンアウト/実装/検査、パッド間隔、全PCB重量・価格は未評価。H747は外形同じでI/O数は26少ないため、部品数だけで比較しない。

## 5. ADC・TIM・DMA・IRQの確認と所有権の残件
旧ADC表18信号のうちADC3候補10、ADC1/2候補8。H743II固定XMLでは18とも候補群に少なくとも1つの正入力が存在。ただしPA0/PA1の正入力はADC1のみの記載（旧「ADC1/ADC2」は選択可能性を過大に見積もる可能性、訂正候補）。PC2_C/PC3_Cのアナログ経路・スイッチ条件はデータシート/RMと照合が必要。旧表の群表記はそのまま保全。10信号が1つのADC候補に集中することは10信号同時変換の証明ではなく、実時間成立性は未確認。
| 資源 | 旧直接駆動案の需要 | 必要な所有権・評価（未確定） |
|---|---|---|
| TIM | 4独立時基準候補、計12 PWM | FC/OS/出力/その他タイマーとの競合、周期/同期、停止時の境界。コア分担でも同じ周辺回路を二重所有しない |
| ADC | 18候補、別途温度等 | 群・入力・トリガー・同期・変換時間・優先度・計測誤差。パッケージ差とFC側監視 |
| DMA/DMAMUX | 個数は未確定 | 各FWの要求、ストリーム/チャンネル、帯域、メモリ到達性・キャッシュ、競合の最悪値 |
| IRQ/EXTI | IMU、fault、通信、OS等 | NVIC優先順位/EXTI線共有・最大遅延、M4との所有権、負荷の評価 |
| 通信・記憶 | SPI3系統、I2C2系統、UART4系統、CAN、USBの旧候補 | ピン・DMA・RAM・ドライバー・帯域・ログ/復旧、ユーザー拡張。必要なら追加I/Fを見積もる |
| 電源・デバッグ | パッケージ固有 | 電源、リセット、発振、ブート、SWD、独立保護・監視を省略しない |
RM0433 Rev9 (2026-10) 目次/公開テキスト §2 メモリ・バス、§17 DMAMUXを確認。PDFスクリーンショットの取得はツールエラー、全章詳細と該当表照合は未完。詳細トリガー割当やDMA設定を今回決定しない。

### 既存FW資源の初回照合（CP-06への引き継ぎ）
| 固定参照 | 今回確認した記載 | 意味 |
|---|---|---|
| PX4 v1.16.0 fmu-v6c timer_config.cpp | TIM1/4/5/17を既存I/Oタイマーとして使用、TIM3はブザー記載 | 旧DCUと重なる資源あり。旧ボードコードを無変更流用できる証明ではない |
| PX4同版 defconfig | ADC1/3、BDMA/DMA1/2、SPI1/2 DMA、UART DMA、TIM12/1/4/5 | 既存の有効化設定あり。実占有時間・全ドライバーの所有権は未評価 |
| ArduPilot Copter-4.6.3 Pixhawk6C hwdef.dat | ADC1、TIM1/4/5のPWM、TIM3アラーム、DMA不足に関するコメント・優先設定 | ボード毎の配分・制約が存在 |
| Betaflight config 18e0321 MATEKH743 | モーター端子・タイマー割当、ADC1/3 DMA option、複数TIMUP DMA option | FW本体との固定ペア未取得。実装/移植の成立性は未確認 |
上流例は既存設計の参考でDCUの資源割当を規定しない。CP-06で各固定版、ドライバー、リンカー/ビルド、保守差分、既存ESC境界の検証を行う。G1のチェックを完了扱いしない。

## 6. 出典と再現
設計基準 SHA 806e599。旧CSV blob:
- STM32H743_176pins_v0.3_review.csv: 2161b9512667fc8a8f90fae2b5a8290e28ebeaa0
- PIN_AF_checked_39.csv: 2076e549c7d7aaab210066339d2f7213d04fe848
- ADC_DMA_resource_candidates_v0.3.csv: 3d91fb3dd1279aab4c3a01d48396c53ce76b8554
公式XMLは全て https://github.com/STMicroelectronics/STM32_open_pin_data/tree/45c04599e2e0a788c5ed9b6218dc5a28a36041f7/mcu から2026-12-16取得。<Pin>のName/Position/Type、子<Signal>のName、<IONb>を抽出。
| XML | blob SHA1 |
|---|---|
| STM32H743VITx.xml | a138c2cb6a35ac1c879ac0770d7ea170588fefe2 |
| STM32H743ZITx.xml | 7e1473ffb767fd37d81d4219269b85f1096df62c |
| STM32H743IITx.xml | 558ea7b7170d1ac956c2d76c520d0f911595547d |
| STM32H743IIKx.xml | b5c554b35cf56597977d9945b185b3a54bd0f9e4 |
| STM32H745ZITx.xml | 5405f874e9f6e90cf883b97e1f6e536fce45e40b |
| STM32H747IITx.xml | 5daa49e825cb254662ab6f01a911af511591174e |
| STM32G474R(B-C-E)Tx.xml | bd7e1ce17c9374ed0c28dc48cdebedf537e509fa |
再現アルゴリズム（今回JSで実行）: 旧CSVの先頭4列を抽出、全176行。XMLの名前を正規表現 ^P[A-K]\\d+(?:_C)?\\b で正規化（末尾のデバッグ/発振別名を除く、_Cは保持）、VDD33_USBはVDD33USBに正規化。H743IIで番号・名前を照合し全176一致。旧Domainが予備/電源専用でなくH743IIでType=I/Oの103行を選択、旧Net_or_roleの先頭が M[1-4]_ の48行を局所とする。各パッケージで同名I/Oの存在・Position、旧39AFのSignal名、旧ADC候補群のうちADC[123]_INP番号の存在を判定。欠落数はCSVから再集計可。G474は同XMLのADC[1-5]_IN番号付きパッドを数えた。正式データシートの全ピン表との独立照合・CubeMX設定は未実行。
公開一次資料（2026-12-16取得）:
- https://www.st.com/en/microcontrollers-microprocessors/stm32h743-753/products.html （package/I/O）
- https://www.st.com/en/microcontrollers-microprocessors/stm32h745zi.html （製品概要）
- https://www.st.com/resource/en/datasheet/stm32h747ii.pdf （DS12930 Rev2, Fig.8 p58 公開抽出テキストのみ。取得した版が最新とは限らない。スクリーンショット取得失敗。ピン計数は固定XMLを根拠）
- https://www.st.com/resource/en/reference_manual/rm0433-stm32h742-stm32h743-753-and-stm32h750-value-line-advanced-armbased-32bit-mcus-stmicroelectronics.pdf （RM0433 Rev9、目次・公開抽出テキスト、スクリーンショット取得失敗）
- https://www.st.com/en/microcontrollers-microprocessors/stm32g474re.html （overview, I/O, ADC, timer）
上流固定ref・blob（2026-12-16 GitHub取得）:
- https://github.com/PX4/PX4-Autopilot/blob/v1.16.0/boards/px4/fmu-v6c/src/timer_config.cpp — e26a8c5d1e2ce3c5c7f25b2b6c1bcca4e12f4836
- https://github.com/PX4/PX4-Autopilot/blob/v1.16.0/boards/px4/fmu-v6c/nuttx-config/nsh/defconfig — 9e051bd1f90cd66ddb7e4ceb3b49ccaa507607ee
- https://github.com/ArduPilot/ardupilot/blob/Copter-4.6.3/libraries/AP_HAL_ChibiOS/hwdef/Pixhawk6C/hwdef.dat — d7a8bd14badd2d74f82d1ac5a0498429431a047e
- https://github.com/betaflight/config/blob/18e0321/configs/MATEKH743/config.h — bdeb937f4b78251c03add173c9fcfbd55b36de4e
参照版は調査基準であり最新版の主張ではない。

## 7. 未決・引き継ぎ
CP-05部分実施: 旧使用信号棚卸し、固定XML6候補・G474、旧39 AF/18 ADC候補の同名パッド照合、初期FW参照を実行。残件は正式DS/RM/errata、全必須I/Fと温度/電池識別/拡張の不足、候補別の再配置・完全な資源所有権・G474/個別ESC適合、実時間と負荷予算・安全・量産性。CP-06を優先しCP-05/CP-01/CP-04残件と連携。回路・旧ピン表・BOM・要求・R-001 TASK/比較台帳の採用状態は変更しない。ローカル全repo検証、ビルド、実機なし。人間独立再設計の参考。G1〜G8未合格・製造/通電/飛行HOLD。
