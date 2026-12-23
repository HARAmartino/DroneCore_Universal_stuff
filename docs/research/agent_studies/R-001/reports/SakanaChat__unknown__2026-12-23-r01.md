# Sakana Chat（unknown）調査まとめ — R-001

| メタデータ | 値 |
|---|---|
| task_id / task_version | R-001 / v0.1 |
| service / provider / model（確認元） | Sakana Chat / unknown / unknown（画面で確認できるサービス表示以外は推測しない） |
| interface・設定 | ブラウザーのチャット画面 / 詳細設定 unknown |
| run_id / date | 2026-12-23-r01 / 2026-12-23 |
| design_baseline_commit / task_document_commit | `e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72` / `289ac13d1fa5a42d2f2fec723abb2d28ed7fa920` |
| task file blob SHA | `951ca674bf380fc5a214d74ed94ed636f5ffe743`（指定値。オブジェクト単位の再ハッシュは未実施） |
| role | independent |
| independence・既読資料 | independent。指定された課題・運用・テンプレート・設計基準資料と公開一次資料のみ。他エージェント報告、`COMPARISON.md`、他モデルの比較結論は読んでいない。進捗・索引・受付資料も参照していない。メモリ／過去要約からの他モデル結論への露出なし。 |
| tools / access limitations | 公開資料閲覧と算術計算。GitHubへの書き込み、リポジトリ全体のチェックアウト、ファームウェアビルド、物理試験は未実施。RM0433・RM0399は取得時の変換エラーで本文を確認できなかった。 |
| status | partial。候補比較と取得不能・未検証事項を整理したが、各FWのDCU向けビルド、資源割当表、タイミング実証、物理検証は未実施。 |

> 本文中の `[ID]` は §6 出典台帳の Source ID を指す。

## 1. 結論要約

本報告は候補の採用、回路確定、製造承認を行わない。課題は公開資料による机上比較に限定し、A〜Cの必須比較と、根拠を得た追加候補Dを扱う。課題文と設計基準は指定コミットから分けて確認した [R-01]。

- **A（H743単一MCU）**は、MCU数と部品数を抑えられる一方、飛行制御と4基分の3相コミュテーションを同じ処理系に載せる。既存FWのDShot/PWM出力機能は、独自ESCのセンサーレス整流処理を提供するものではない。Aを成立させるには、各FWの制御タスク、割込み、タイマー、ADC、DMAとの共存をそれぞれ実装・計測しなければならない。
- **B（H747デュアルコア）**は、M7/M4のソフトウェア分担が可能でも、周辺資源・メモリー・電源・クロック・リセットが同一ICにある。デュアルコアであることは独立した安全停止や故障分離の証明ではない。固定した3つのFW版について、M4をESC制御に割り当てる既存ボード定義や統合手順は今回確認できていない。
- **C（FC用MCU＋共通ESC MCU）**は、FCとESC処理を別MCUに分け、標準的なFC→ESC信号を境界にできる。例として調べたSTM32G474RET6は周辺機能が豊富だが、LQFP64でGPIOは52本。旧案のESC信号49本にFCからの4本のDShot入力を足す単純な割当は53本となり、他の信号も加える前にピン数上の再設計が必要となる。これは旧ピン案をそのまま移す場合の警告であり、C全体を不成立と確定するものではない。
- **D（4基それぞれにESC用MCU）**は、Silicon Labs EFM8BB2向けのBLHeli_S公開コードなど、既存のESCファームウェア技術を再利用する比較候補として追加した。1枚基板に4系統を統合する構成、20A級の熱設計、各FWとのテレメトリー適合は未検証。MCU数ゼロのSHOULDを理由に除外しない。
- **どの候補も成立性は未確定**。独立停止、充電中のモーター駆動禁止、過電流・温度保護、G1〜G8の未合格状態、製造・通電・飛行HOLDは維持する [B-04][B-02]。

## 2. 共通条件と変更しない要求

- 小型・中型の代表機体で**同一の主力1枚PCB**を使い、標準機能を1枚に統合する。サイズ別基板や標準機能を外部基板に移す案を前提にしない。
- 4基のBLDCを独立駆動し、各系統の3相パワー段、故障保護・停止を維持する。
- PX4、ArduPilot、Betaflightは**同時実行ではなく、同一基板で個別選択**する目標。各FWについて固定版、上流ボード定義、出力ドライバー、ESC境界、移植差分を別々に見る。
- USB-C PD 60W級（20V/3A）、セル監視、Wi-Fi等の既存要求は削除しない。独立したハードウェア停止や充電中のゲート駆動禁止も維持する [B-03]。
- ESC専用MCUゼロは**SHOULD**。安全・機能・汎用性より優先しない。
- Holybro X500 v2の20A ESC級は適合目標だが、20Aの測定点、連続／ピーク区分、温度・気流条件は未決。製造元資料は20A ESC×4と4S対応を掲げる一方、今回確認したページには電流の定義や熱条件がない。したがって `4×20A` を基板または電池の保証電流として扱わない [HB-01]。
- 完成基板販売価格目標は100〜150 USD程度、可能なら30 USD程度。部品費・PCB製造費・実装／検査費・販売価格は別。旧BOMは現行見積ではなく、100枚・1,000枚の価格はunknown [B-04]。
- v0.2は未承認草案。草案中の追加候補を新しいMUSTに昇格させない。MUST／SHOULD／GOAL／OPENを変更しない。
- 調査用に次のFW版を固定した。これはR-001で比較する版であり、製品出荷版の決定ではない。PX4 v1.18.0（commit `935addf1d6bec6e955b155494a52e7eb4b750eb3`）、ArduPilot Copter-4.7.3（`d9c5097c3d8333435712ffed86bca8ce00c4bb46`）、Betaflight 2026.12.2（`f2dcc029b93038e3bb7db1f6add578cea8463cbb`）。各リリースページは調査日までに公開された版を示す。いずれもDCU上でのビルド・動作は未確認 [PX-01][AP-01][BF-01]。

## 3. 比較表

| 候補 | MCU・周辺資源の例（採用ではない） | 実時間・FW境界 | 故障分離・安全 | 面積・電力・原価・利用者負担 |
|---|---|---|---|---|
| **A: H743単一MCUでFC＋4ESC** | STM32H743IIT6、LQFP176、最大2MB Flash／1MB RAM、480MHz級、最大168 GPIO、3 ADC、4 DMAコントローラー。HRTIM1は10出力・5故障入力。旧案ではTIM1/TIM8/TIM3/TIM4に3本ずつのPWMを置く。 | 旧案の割当はPWM／Hi-Z／ADC／FAULT等を同じH743に集中。複数FWでFC制御と4基のセンサーレス整流を同時に実行する最悪負荷、割込み遅延、PWM同期、DMA競合は未確認。各FWへ独自ESC処理を持ち込む場合、3系統の移植・保守が必要。 | FCとESCが同一MCU・同一リセット系。MCU停止やフリーズに備える外部の独立ゲート停止が必須。ソフトだけでフェイルクローズを保証できない。 | 追加ESC MCUが不要という部品面の利点はあるが、MCU全体での原価・電力比較はunknown。低部品数と引き換えに、ソフトウェア保守とタイミング検証負担が最大になり得る。 |
| **B: H747等のデュアルコア** | STM32H747IIT6は176ピンLQFP候補。ファミリー仕様は最大2MB Flash／1MB RAM、M7最大480MHz・M4最大240MHz、最大168 GPIO、3 ADC、4 DMAコントローラー。クロック／動作条件は注文コード別確認が必要。 | M7にFC、M4にESCを置く案。タイマー／ADC／DMAはコア数だけ増えず、周辺機能の所有権、IRQ、共有メモリー、起動順、IPC遅延を定義する必要がある。固定FW版のM4 ESC分担ビルドは今回確認できず、3つのFWそれぞれに統合作業が要る。 | 同一ダイ・電源・クロック・リセットを共有するため、C/Dの独立MCUと同等の物理分離ではない。コア間通信や片側停止の挙動も未試験。外部安全ゲートが必要。 | Aと同じLQFP176寸法（24×24mm）候補だが、消費電流・部品価格・発熱は同条件で比較していない。1チップでも2コア起動・更新・復旧の利用者負担が増える可能性。 |
| **C: FC MCU＋共通ESC MCU** | H743 FC＋STM32G474RET6 ESC MCUは一例。G474REはLQFP64、10×10mm、512KB Flash／128KB RAM、170MHz、52 GPIO、5 ADC、16ch DMA、3つのモーター制御タイマー、HRTIMの12 PWM出力。 | H743は各FWの通常のPWM/DShot出力を使い、共通ESC MCUに4系統の指令を送る構成が考えられる。G474の周辺機能は候補に有利だが、4基同時の6ステップ制御、4入力指令、BEMF・電流監視、同期、DMA／IRQ予算は未実証。旧信号案のままならピン数リスクがある（CL-06）。 | FCとESCソフトの故障をMCU単位で分けられるが、1個のESC MCUが停止すると4基すべてに影響し得る。共通電源、基板、ゲート停止回路は残る。 | ESC MCU、デバッグ／更新経路、クロック・電源部品が増える。実面積、重量、電流、原価はunknown。1つのESCファームウェアを3つのFC FWから共用できれば保守負担を分離できる可能性があるが、復旧手順は2ファーム分となる。 |
| **D: 4基それぞれにESC MCU** | FC用H743＋EFM8BB21クラスを4個、各モーターに1個ずつ置く案。EFM8BB21F16系QFN20の例は50MHz、16KB Flash、2.25KB RAM、16 GPIO、3 PCA/PWMチャネル、5タイマー、ADC。QFN20本体は3×3mm。温度グレードは別確認。 | BLHeli_SはSilicon Labs 8-bit MCU向けの既存オープンソースESCファームウェアで、EFM8BB2系が資料に登場する。FCとESCの境界には4系統のDShot/PWMを使える可能性がある。正確なESC基板ターゲット、ゲートドライバーとの適合、4個の書込み・更新・テレメトリーを実装する必要がある。 | 個別ESC MCUの停止をモーター単位に分けやすい構成仮説。ただし各ESCの異常が他系統へ伝播しないことは、独立電源／FAULT／ゲート停止を含めて検証が必要。FC停止時の指令タイムアウトも未定。 | MCUと個別の書込み・テスト点が4個増える一方、各制御器は小型。MCU価格・供給、基板面積、実装検査費、重量はunknown。独立したファームウェア／復旧経路が増え、初学者の保守負担は高くなる可能性。 |

H743のADC、タイマー、GPIO、DMAの数は部品仕様であり、特定の4ESC制御が時間内に安全に動く証明ではない。H743のタイマー種別も一様ではなく、TIM1/TIM8は相補出力を持つ一方、TIM3/TIM4は汎用タイマーで相補出力を持たない。HRTIM1も10出力・5故障入力であり、旧案の全系統に対する割当やタイマー間同期は確認されていない [ST-01]。

### 3.1 固定FW版ごとの確認

| FW | 固定した比較版・既存対応の証拠 | ESC境界とDCU移植差分 |
|---|---|---|
| **PX4** | v1.18.0、commit `935addf1d6bec6e955b155494a52e7eb4b750eb3`。`fmu-v6c`のNuttX設定はSTM32H743VIを指定し、ボード設定にはDShotとPWM出力ドライバーが含まれる。VIはIIT6と同じパッケージではないため、ピン配置の流用はできない [PX-01]。 | PX4の文書上、DShot ESCはFMU出力に接続し、BDShotにはDMA対応タイマーが必要。別線UARTテレメトリーやBDShot/EDTの有無はESC側実装に依存する。DCUではボード定義、センサー・ストレージ・USB、タイマー／DMA、出力設定を新規に確認する。3相コミュテーションをH743内部で行う場合は、標準出力ドライバーとは別のESC制御実装が要る [PX-01]。 |
| **ArduPilot Copter** | Copter-4.7.3、commit `d9c5097c3d8333435712ffed86bca8ce00c4bb46`。固定版のCubeOrange `hwdef.dat` はSTM32H743xxを指定。固定版の`RCOutput.cpp`にもDShot出力処理がある。これはH743の既存例であり、DCUボード定義ではない [AP-01]。 | DShotはサーボ出力のタイマーグループ、DMA、プロトコル設定に依存する。BDShotもESCファームウェアとボード資源に依存する。DCUでは新しい`hwdef`、4出力のタイマー／DMAグループ、センサー、起動・安全・設定を定義する必要がある。公式オンラインのESC文書は調査日に取得したが、Copter-4.7.3のソースに固定された文書ではない [AP-02]。 |
| **Betaflight** | 2026.12.2、commit `f2dcc029b93038e3bb7db1f6add578cea8463cbb`。リリース資産にSTM32H743向けビルドがある。リリースが固定した`config`サブモジュールのMATEKH743設定にはMCU、モーターピン、タイマー、DMA設定がある。これは同ターゲットの例であってDCUの定義ではない [BF-01]。 | DShotと双方向DShotは既存のFC→ESC境界として使えるが、テレメトリー拡張はESCファームウェアにも依存する。Betaflightのカスタム基板文書は、モーター出力や電圧監視にタイマー／DMA割当が必要とする。DCU向けターゲットと各センサー・出力設定の作成が必要 [BF-02]。 |

3FWに共通する境界候補は、**4系統のFC→ESC指令（例：DShot）**である。DShotはスロットル指令をESCへ伝え、ESCがモーターを駆動するプロトコルであって、3相のコミュテーションを行う機能そのものではない。DShotフレームが存在することだけでは、ゲート駆動・BEMF検出・脱調復帰・過電流保護が成立しない [BF-02]。

テレメトリーは同一視できない。PX4資料はUARTテレメトリー、BDShot、対応ESCでのEDTを区別する。ArduPilot資料も信号線またはUART等の方式とESC依存を説明し、Betaflight資料もBDShotのRPMや拡張テレメトリーを区別している。全3FWと全ESCで、電圧・電流・温度・RPMが同一方式・同一頻度で得られるとは確認できていない [AP-02][PX-01][BF-02]。

## 4. Claim ID付きの主張・根拠・反証・制限

| Claim ID | 主張 | 種別 | Source ID・計算／条件 | 反証・制限 |
|---|---|---|---|---|
| CL-01 | 主力1枚PCB、4基のBLDC、個別選択する3FW、ESC MCUゼロはSHOULD、20Aは目標で定格条件OPEN。 | confirmed-source | R-01、B-02〜B-04 | 本報告は要件の変更・合否判定を行わない。 |
| CL-02 | H743IIT6はH743系の176ピン候補で、2MB Flash／最大1MB RAM、最大168 GPIO、3 ADC、4 DMAコントローラー、HRTIMを備える。 | confirmed-source | ST-01 | 仕様表の周辺数だけではピンMUX、DMA要求、時間内動作は確定しない。 |
| CL-03 | 旧案のESC系信号予算は、33デジタル＋16アナログ＝49信号。VBAT・IBAT検出を加えると51信号。 | calculated | B-07、式は§5.1 | 旧候補の配線数であり、新候補の必要信号数でも、完成済み割当でもない。 |
| CL-04 | H743のADC速度は入力チャネル群で異なり、旧案にはADC変換時間・同期・DMA実証未の記載がある。 | confirmed-source | ST-01、B-07 | ADCインスタンス、正確な変換シーケンス、ソースインピーダンスが未定。 |
| CL-05 | H747の2コアは演算資源の分担候補だが、周辺資源・安全機能を二重化するわけではない。 | confirmed-source / hypothesis | ST-02 | H747で3FWの片側コア分担ができないとは断定しない。実装・故障試験は未確認。 |
| CL-06 | G474RET6例はLQFP64・52 GPIO。旧案の49信号に4つのFC指令入力を加える素朴な構成では53 GPIO相当となり、少なくともそのままでは割当が足りない。 | confirmed-source / calculated | ST-03、B-07、§5.2 | ハードウェアモード変更、信号統合、別パッケージ等を検討していないため、C全体の不成立を示さない。 |
| CL-07 | 固定した各FW版にはH743対応例があるが、既存設定は異なる機体・ピン配置でありDCU対応を示さない。 | confirmed-source | PX-01、AP-01、BF-01 | 今回確認した範囲に限定。DCU固有ターゲットの有無をリポジトリ全体で探索・判定してはいない。 |
| CL-08 | DShotの標準境界はFCからESCへの指令。3相コミュテーションを行うESC側実装が別途必要。 | confirmed-source | PX-01、AP-02、BF-02 | 具体的な指令周期、テレメトリー、対応ESCファームウェアは各版・各機器で異なる。 |
| CL-09 | Silicon Labs EFM8BB2向けBLHeli_Sコードは公開され、EFM8BB21クラスは小型MCUの候補になる。 | confirmed-source / hypothesis | ESC-01 | 4個を同一DCU基板へ実装した設計、指定ゲートドライバーとの適合、20A級の連続動作は確認されていない。 |
| CL-10 | X500 v2の製造元ページはBLHeli_S 20A ESC×4、4S対応を示す。 | confirmed-source | HB-01 | 電流定格の測定点・持続時間・熱条件は同ページで確認できない。 |
| CL-11 | 独立安全はMCU分割だけでは証明されず、充電・MCU停止・故障時のハードウェア停止が必要。 | confirmed-source / unverified | B-03、B-04 | 故障注入・停止遅延・独立電源を含む検証は未実施。 |
| CL-12 | 旧BOMの部品費、PCB＋実装込み額は歴史資料であり、現行見積ではない。 | confirmed-source / calculated | B-08、B-04、§5.4 | 数量別正式見積、在庫、為替・税・物流・販売費はunknown。 |
| CL-13 | 14極（7極対）、20,000rpm、4モーターという仮定では6ステップ切替イベントは56,000回/秒。 | calculated / hypothesis | PX-01、§5.3 | X500の実モーター極数や設計上限回転数の確認ではない。処理時間も実測していない。 |
| CL-14 | 各候補の最悪負荷、熱、原価、重量、利用者の導入・復旧性は未検証。 | unverified | 物理・見積・UX試験なし | 本報告の机上計算は実測や安全判定の代替にならない。 |

### 4.1 故障分離の比較

- **A:** FCとESCが同一MCU。MCU停止時にハードウェア側で全ゲートを禁止する経路が必要。飛行中の全モーター停止は機体状況によって危険となり得るため、単純な「常に即時停止」を安全策として扱わない。
- **B:** 同一チップ内の2コアであり、共通故障要因が残る。コア間監視・独立ウォッチドッグの設定だけで安全分離済みとはできない。
- **C:** FC MCUとESC MCUの処理を分けられるが、共通ESC MCU故障で4系統全部に影響し得る。
- **D:** 各ESC MCUの故障をモーター単位に分けられる可能性があるが、共通電源・基板・FAULT論理・ゲート駆動部は残る。
- **全候補共通:** 充電中のゲート駆動禁止、MCU停止時の独立停止、過電流・過熱・起動時誤駆動を、ソフトウェアだけでなくハードウェア境界を含めて検証する。

## 5. 再現可能な計算・確認方法と実行／未実行

### 5.1 旧案の信号数

旧ハードウェア案の信号名から数えた。これは旧案の要求量を示すだけで、配線成立性の検証ではない。

```text
PWM    = 3相入力 × 4モーター = 12
Hi-Z   = 3相入力 × 4モーター = 12
nFAULT = 4モーター            =  4
nSLEEP = 4モーター            =  4
ARM_REQ                         =  1
デジタル合計                   = 33

BEMF   = 3相電圧 × 4モーター = 12
ISENSE = 1系統 × 4モーター   =  4
アナログ合計                   = 16

ESC信号合計 = 33 + 16 = 49
VBAT/IBAT検出を加算       = 49 + 2 = 51
```

旧ピン表のESC関連行にはPWM、Hi-Z、FAULT、SLEEP、BEMF、電流検出が記載されるが、複数行が「候補」「AF要確認」「DMA実証未」等の状態である。したがって、この表を確定済みのGPIO／周辺資源割当として使わない [B-07]。

### 5.2 CのGPIO予算リスク

旧案の49ESC信号をそのまま共通ESC MCUへ移し、FCから4モーター分のDShot入力を受けると仮定すると、`49 + 4 = 53`信号となる。一方、STM32G474R系のデータシートは52 GPIOを示す。SWD、リセット、クロック、他の制御・安全信号はこの単純計算に含めていないため、**旧案をそのままG474RET6に載せる計画は資源割当から再検討が必要**。ただしゲートドライバー入力モード、FAULT統合、アナログ共有、別パッケージ等を選べば必要信号数が変わるため、C自体の可否は未確定である [ST-03]。

### 5.3 ADC・タイマー・最悪負荷の確認式

- **ADC要求の例:** 16アナログ系統（12 BEMF＋4 ISENSE）を仮に各32kHzで1回ずつ読む場合、`16 × 32,000 = 512,000 conversion/s`。32kHzは旧案のPWM検討レンジを使った例であり、各入力の必要サンプル周期ではない。H743の「最大3.6MSPS」は全入力で同じ条件の値ではなく、直結・高速・低速チャネルの区分、入力インピーダンス、サンプル時間、PWM同期、他の電圧・電流計測を含めて評価する必要がある。H743旧ピン案には複数の低速チャネル候補も含まれる。  
  したがって、`512k / 3.6M ≈ 14.2%`は単一ADCの見出し値に対する算術比にすぎず、実時間の余裕率や成立判定ではない [ST-01]。
- **6ステップ切替イベントの例:** 14極＝7極対という仮定で、`イベント/秒 = モーター数 × 6 × 極対数 × RPM / 60`。10,000rpmで28,000回/秒、20,000rpmで56,000回/秒、30,000rpmで84,000回/秒（4基合計）。PX4文書の「14極は代表的な小型モーターでよく使われる」という値を例示に使ったが、X500の実モーター極数やDCU対象モーターの上限回転数を確認したものではない。
- **CPU負荷感度の例:** 各切替で毎回CPU割込み処理を行う仮定では、`CPU時間率 ≈ イベント数 × 1イベント当たり処理時間`。20,000rpm例の56,000回/秒で1µs/イベントなら5.6%、5µsなら28%（480MHzコアを1秒間使える前提での比率）。これは他のFC処理、ADC、DMA、キャッシュ、割込み優先順位を含まず、割込み時間を仮定した机上感度分析である。実際の処理時間も、タイマー／ADCアナログウォッチドッグ／DMAによるオフロードの有無も測定していない。
- **DShot信号時間の例:** DShot600の16bitフレームは資料値26.72µs。8kHz更新周期は125µs。4系統を別タイマーで並列送信する場合、単純に4倍のフレーム時間とはならない。ただし実際のDMA割当、タイマーグループ、双方向テレメトリーの受信時間、FWごとの更新周期は別途確認が必要で、これはモーターの3相コミュテーション時間ではない [BF-02]。

### 5.4 面積・原価

- **部品本体面積のみの算術:** H743/H747のLQFP176は`24×24=576mm²`、G474RET6のLQFP64は`10×10=100mm²`、EFM8BB21 QFN20は`3×3=9mm²`、4個で`36mm²`。パッド、実装間隔、配線、放熱銅、基板外形は含めない。
- **旧BOMの歴史的集計:** 設計基準の原価資料は部品（PCB／実装を除く）16,516〜38,196円、PCB・実装等を含む額20,816〜61,696円としている。差分は下限`20,816−16,516=4,300円`、上限`61,696−38,196=23,500円`。旧品番・15A級の概算であり、100枚／1,000枚の正式見積、在庫、現行の20A級構成の価格ではない。完成基板の販売価格目標とも区別する [B-04]。

### 5.5 実行した確認／していない確認

- **実行した:** 指定コミットの対象資料を取得・閲覧。固定FWタグ、関連する既存ボード設定、データシート、ESCプロトコル資料を確認。上記の信号数・サンプル数・イベント数・面積・旧BOM差分を式に基づき算出。
- **未実行:** リポジトリの全体チェックアウト、`validate_repository.py`、CubeMX等の周辺資源割当、PX4／ArduPilot／Betaflightのビルド、DCU向けターゲット作成、割込み・DMAの実行時測定、CPU最悪負荷試験、回路図・ERC／DRC、熱／電流／EMI測定、物理試験。購入、通電、モーター駆動、飛行も行っていない。
- RM0440は表紙・目次を確認したのみ。RM0433・RM0399は取得時の変換エラーで本文を確認できず、レジスタレベルの資源競合を確定する根拠には使っていない。

## 6. 出典台帳

すべてのWeb資料の閲覧日は2026-12-23。URL・固定コミット・版・該当箇所と、支持するClaimを記載する。

| Source ID | 発行者・資料 | URL / commit・版 | 取得箇所・支持するClaim |
|---|---|---|---|
| R-01 | DCU `TASK.md` | `https://raw.githubusercontent.com/HARAmartino/DroneCore_Universal_stuff/289ac13d1fa5a42d2f2fec723abb2d28ed7fa920/docs/research/agent_studies/R-001/TASK.md` / task commit `289ac13d1fa5a42d2f2fec723abb2d28ed7fa920` / blob `951ca674bf380fc5a214d74ed94ed636f5ffe743` | v0.1の目的・候補・共通条件・停止条件。CL-01 |
| R-02 | DCU 運用規則、報告テンプレート | `https://raw.githubusercontent.com/HARAmartino/DroneCore_Universal_stuff/289ac13d1fa5a42d2f2fec723abb2d28ed7fa920/docs/research/MULTI_AGENT_WORKFLOW.md` ／ `https://raw.githubusercontent.com/HARAmartino/DroneCore_Universal_stuff/289ac13d1fa5a42d2f2fec723abb2d28ed7fa920/docs/research/templates/AGENT_REPORT.md` | independent/disclosed-exposure、命名、報告構成、Claim区分 |
| B-01 | DCU `AGENTS.md` | `https://raw.githubusercontent.com/HARAmartino/DroneCore_Universal_stuff/e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72/AGENTS.md` / design commit `e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72` | MUST等の変更禁止、安全HOLD、静的検査と実機合格の区別 |
| B-02 | DCU `OWNER_DECISIONS.md`、`REQUIREMENTS_CURRENT.md` | `https://raw.githubusercontent.com/HARAmartino/DroneCore_Universal_stuff/e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72/docs/OWNER_DECISIONS.md` ／ `https://raw.githubusercontent.com/HARAmartino/DroneCore_Universal_stuff/e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72/docs/REQUIREMENTS_CURRENT.md` | O-01〜21、複数FW・20A級、価格、安全、未決事項。CL-01、CL-10、CL-11 |
| B-03 | DCU v0.2統合草案（未承認） | `https://raw.githubusercontent.com/HARAmartino/DroneCore_Universal_stuff/e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72/docs/DroneCore_Universal_%E8%A8%AD%E8%A8%88%E8%A6%81%E4%BB%B6%E5%AE%9A%E7%BE%A9%E6%9B%B8_v0.2_DRAFT.md` | 冒頭、§4、§5〜8。草案・新規候補・全ゲートnot_passed。CL-01、CL-11 |
| B-04 | DCU `ARCHITECTURE.md`、`SAFETY.md`、`COST_TARGET_STRATEGY.md` | `https://raw.githubusercontent.com/HARAmartino/DroneCore_Universal_stuff/e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72/ARCHITECTURE.md` ／ `https://raw.githubusercontent.com/HARAmartino/DroneCore_Universal_stuff/e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72/docs/SAFETY.md` ／ `https://raw.githubusercontent.com/HARAmartino/DroneCore_Universal_stuff/e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72/docs/COST_TARGET_STRATEGY.md` | 旧H743／ESC案、安全HOLD、旧BOMと目標価格。CL-01、CL-10〜12 |
| B-05 | DCU G1・複数FW／20A級計画 | `https://raw.githubusercontent.com/HARAmartino/DroneCore_Universal_stuff/e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72/docs/exec-plans/active/G1_RESOURCE_ALLOCATION.md` ／ `https://raw.githubusercontent.com/HARAmartino/DroneCore_Universal_stuff/e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72/docs/exec-plans/active/MULTI_FIRMWARE_20A.md` | G1の未実施項目、FW版固定・資源競合・20A評価計画 |
| B-06 | DCU v0.1要件・ハードウェア基本設計 | `https://raw.githubusercontent.com/HARAmartino/DroneCore_Universal_stuff/e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72/docs/DroneCore_Universal_%E8%A8%AD%E8%A8%88%E8%A6%81%E4%BB%B6%E5%AE%9A%E7%BE%A9%E6%9B%B8_v0.1.md` ／ `https://raw.githubusercontent.com/HARAmartino/DroneCore_Universal_stuff/e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72/docs/DroneCore_Universal_%E9%9B%BB%E5%AD%90%E5%9F%BA%E6%9D%BF%E3%83%8F%E3%83%BC%E3%83%89%E3%82%A6%E3%82%A7%E3%82%A2%E5%9F%BA%E6%9C%AC%E8%A8%AD%E8%A8%88%E6%9B%B8_v0.1.md` | 取得した冒頭・ESC構想・旧ピン割当参照。全章の精読ではない。 |
| B-07 | DCU 旧H743ピン表 | `https://raw.githubusercontent.com/HARAmartino/DroneCore_Universal_stuff/e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72/design_data/DroneCore_Universal_H743_176pin_assignment_v0.1.csv` | ESC信号行を検索・確認。候補AF／DMA未実証。CL-03、CL-04、CL-06 |
| B-08 | DCU 概算BOM | `https://raw.githubusercontent.com/HARAmartino/DroneCore_Universal_stuff/e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72/design_data/DroneCore_Universal_%E6%A6%82%E7%AE%97BOM_v0.1.csv` | 旧部品と価格種別。現行見積ではない。CL-12 |
| ST-01 | ST STM32H743 DS12110 Rev.11（2026年1月） | `https://www.st.com/resource/en/datasheet/stm32h743xi.pdf` | §3.17・ADC表、§3.28タイマー、LQFP176、GPIO／DMA情報。CL-02、CL-04 |
| ST-02 | ST STM32H747 DS12930 Rev.3（2026年1月） | `https://www.st.com/resource/en/datasheet/stm32h747xi.pdf` | 1ページのコア・メモリー・GPIO・ADC・DMA・タイマー概要、LQFP176。CL-05 |
| ST-03 | ST STM32G474 DS12288 Rev.6（2021年11月） | `https://www.st.com/resource/en/datasheet/stm32g474re.pdf` | 1〜2ページ、Table 2、LQFP64／GPIO・ADC・タイマー概要。CL-06 |
| ST-04 | ST RM0440 Rev.9（2025年3月） | `https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf` | 表紙・目次まで取得。レジスタ／資源競合の確認には使っていない。 |
| ST-05 | ST RM0433、RM0399 | `https://www.st.com/resource/en/reference_manual/rm0433-stm32h743-stm32h750-value-line-advanced-armbased-32bit-mcus-stmicroelectronics.pdf` ／ `https://www.st.com/resource/en/reference_manual/rm0399-stm32h745-755-and-stm32h747-757-advanced-armbased-32bit-mcus-stmicroelectronics.pdf` | 取得・変換エラー。未読、主張の根拠として未使用。 |
| ST-06 | ST UM3042 Rev.2（2024年6月） | `https://www.st.com/resource/en/user_manual/um3042-stm32-motor-control-sdk--6step-firmware-library-stmicroelectronics.pdf` | 6ステップ方式とセンサーレスBEMF制御の概要。複数モーター同時実行の証明ではない。 |
| TI-01 | TI DRV832xデータシート Rev.D（2022年3月改訂） | `https://www.ti.com/lit/ds/symlink/drv8323.pdf` | 3相ゲートドライバー、入力方式、保護・FAULT機能。 |
| HB-01 | Holybro X500 v2 製品資料 | `https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2` | 20A ESC×4、4S対応の製品表記。電流・熱条件の詳細は資料にない。CL-10 |
| PX-01 | PX4 v1.18.0、commit `935addf1d6bec6e955b155494a52e7eb4b750eb3` | `https://github.com/PX4/PX4-Autopilot/releases/tag/v1.18.0` ／ `https://raw.githubusercontent.com/PX4/PX4-Autopilot/v1.18.0/boards/px4/fmu-v6c/default.px4board` ／ `https://raw.githubusercontent.com/PX4/PX4-Autopilot/v1.18.0/boards/px4/fmu-v6c/nuttx-config/nsh/defconfig` ／ `https://raw.githubusercontent.com/PX4/PX4-Autopilot/935addf1d6bec6e955b155494a52e7eb4b750eb3/docs/en/esc/esc_protocols.md` ／ `https://raw.githubusercontent.com/PX4/PX4-Autopilot/935addf1d6bec6e955b155494a52e7eb4b750eb3/docs/en/peripherals/dshot.md` | リリース日2026-11-24。H743VI、PWM／DShot設定、DShot／BDShot境界。CL-07、CL-08 |
| AP-01 | ArduPilot Copter-4.7.3、commit `d9c5097c3d8333435712ffed86bca8ce00c4bb46` | `https://github.com/ArduPilot/ardupilot/releases/tag/Copter-4.7.3` ／ `https://raw.githubusercontent.com/ArduPilot/ardupilot/Copter-4.7.3/libraries/AP_HAL_ChibiOS/hwdef/CubeOrange/hwdef.dat` ／ `https://raw.githubusercontent.com/ArduPilot/ardupilot/Copter-4.7.3/libraries/AP_HAL_ChibiOS/RCOutput.cpp` | リリース日2026-11-19。H743 hwdef、固定版RCOutputのDShot実装。CL-07、CL-08 |
| AP-02 | ArduPilotオンラインESCプロトコル／テレメトリー文書 | `https://docs.ardupilot.org/copter/docs/common-dshot-escs.html` ／ `https://docs.ardupilot.org/copter/docs/common-esc-telemetry.html` | 現行オンライン資料を調査日に閲覧。4.7.3固定の文書ではない。ESC・DMA・ボード依存。 |
| BF-01 | Betaflight 2026.12.2、commit `f2dcc029b93038e3bb7db1f6add578cea8463cbb`、設定サブモジュール `a2e472554b1296b6d1c98dadfeb87bdbf324ba33` | `https://github.com/betaflight/betaflight/releases/tag/2026.12.2` ／ `https://raw.githubusercontent.com/betaflight/config/a2e472554b1296b6d1c98dadfeb87bdbf324ba33/configs/MTKS/MATEKH743/config.h` | リリース日2026-12-10。H743ビルドとMATEKH743のピン／タイマー／DMA設定例。CL-07 |
| BF-02 | Betaflight DShot・カスタム基板文書 | `https://betaflight.com/docs/development/API/Dshot` ／ `https://betaflight.com/docs/development/Custom-Board-Configuration` | 現行オンライン資料を調査日に閲覧。固定版ソースとは別。DShot／DMA／タイマー要件。CL-08 |
| ESC-01 | Silicon Labs EFM8BB2 DS Rev.1.6、BLHeli公開リポジトリ | `https://www.silabs.com/documents/public/data-sheets/efm8bb2-datasheet.pdf` ／ `https://github.com/bitdump/BLHeli` | EFM8BB21系仕様とBLHeli_Sの対象・GPLv3表記。GitHubのESCファームウェアの完全な固定commitは未取得。CL-09 |

## 7. 未決、反対案、次に行う検証

### 未決事項・反対案

1. **Aを優先する反対案:** ESC MCUを追加せず部品点数を抑えられる可能性がある。ただし3FWそれぞれの制御処理とFC負荷を同時に満たし、独立ハードウェア停止を実証するまでは採用根拠にしない。
2. **Bを優先する反対案:** M4をESC専用にできればコア間の処理分離が見込める。しかし固定FW版の起動・IPC・周辺資源・停止境界の確認が必要で、コア分担を安全分離と同義にしない。
3. **Cを優先する反対案:** 一つのESCファームウェアで3FWを共通化できる可能性がある。一方、ESC MCUの4モーター同時処理、G474RET6の52 GPIOに対する再割当、共通ESC MCU故障の扱いを先に詰める必要がある。
4. **Dを優先する反対案:** 既存の1モーター用ESCファームウェアと標準FC→ESC信号を活用しやすい可能性がある。ただし4MCU分のコスト・供給・書込み・故障通知・ライセンスを確認し、20A級の設計条件を独立に確かめる必要がある。
5. **20A級の定格条件:** 測定点、連続／ピーク時間、周囲温度、気流、対象モーター／プロペラ、電池セル数、基板銅箔・端子条件がOPEN。これらを決めるまで電池電流、熱余裕、銅損、端子定格を確定しない。
6. **標準テレメトリー:** 3FWで共通して必要なデータ（RPMのみか、温度・電圧・電流も含むか）、通信方式、更新率、異常時の意味、各ESCの実装を定義する必要がある。
7. **MCSDK／BLHeli再利用:** STの6ステップライブラリはセンサーレス制御を含むが、今回確認した資料からは、指定MCU上の4モーター同時実行や各FWとの統合を確認できない。BLHeli_Sも特定のSilicon Labs MCUと基板定義に依存する。再利用可能性をそのまま適合証明にしない。
8. **費用・供給・UX:** 100枚／1,000枚価格、MCUの調達・ライフサイクル、実装・検査、完成基板販売価格、重量、初学者のFW選択・更新・復旧負担はunknown。

### 次に行う検証

1. **版固定の資源表:** 各FW固定commitで、4系統の出力ピン、タイマー／チャネル、DMA要求、ADCインスタンス・チャネル・サンプル時間、IRQ優先度、SPI／SDIO／USB等の共有資源を一表にする。DCU用ターゲットは既存H743ボードの流用とせず個別に定義する。
2. **AのG1成立条件:** 4ESCの最大回転数、ポール数、PWM更新周期、BEMF／電流検出窓、最悪同時負荷、許容ジッター・停止遅延を定義し、各FW上で同一条件のタイミング測定を計画する。
3. **Bのコア境界:** H747のM7／M4起動・停止・リセット・IPC・共有周辺資源を整理し、FC再起動時や片コア停止時のESC出力状態を故障分析する。
4. **CのI/O再設計:** G474RET6案を含む候補ごとに、全ピン・ADC入力分類・HRTIM／TIM出力・DShot入力・SWD・安全信号を割り当てる。旧49信号＋4指令のままでは53信号となる点を先に解消する。
5. **Dの再利用条件:** EFM8BB2系の正確な温度グレード、部品供給、ESC基板ターゲット、公開FWの固定版、DShot入力・テレメトリー、書込み・復旧手段、GPLv3配布条件を確認する。
6. **安全と20A条件:** 回路レビュー前に安全分析と受入条件を定義し、独立停止、充電インターロック、過電流・過熱保護、電圧降下、ノイズ、熱、端子定格を別々に検証する。物理試験は人間承認済み計画・安全設備・合否条件が整うまで行わない。
7. **原価とUX:** 現行候補BOMを作る段階で、部品・PCB・実装・検査・歩留まりを分離し、100枚／1,000枚の正式見積と供給条件を取得する。FWの選択、インストール、バックアップ、復旧は各方式で別に評価する。

## 8. 引き継ぎ・未実施・次工程

- **変更ファイル:** なし。GitHubに報告ファイルは作成していない。保存予定先は `docs/research/agent_studies/R-001/reports/SakanaChat__unknown__2026-12-23-r01.md`。
- **実行した確認:** 指定コミットの課題・運用・テンプレート、設計基準の指定文書、旧ピン表・BOMの関連部分、固定FWのリリース／ボード設定、ST・TI・Silicon Labs・Holybroの公開資料を閲覧。机上計算のみ実施。
- **できなかった確認:** RM0433／RM0399の本文確認、全候補の完全なAF／DMA／IRQ割当、FWのビルドとDCUターゲット起動、最悪負荷の計測、電気・熱・EMI・安全試験、価格見積、初学者UX評価。
- **独立性:** `COMPARISON.md`、他エージェントのR-001報告、進捗・索引・受付資料、他モデルの比較結論は読んでいない。設計基準の`AGENTS.md`は進捗・索引の確認を案内するが、本調査では独立性を保つためそれらを参照していない。
- **次工程:** 人間レビューのもと、まずG1のFW版別資源割当と20A級の条件定義を行う。技術採用・要求変更・製造承認は本報告の範囲外。
- **安全状態:** G1〜G8は未合格のまま。製造・通電・モーター駆動・飛行HOLDを維持する。
