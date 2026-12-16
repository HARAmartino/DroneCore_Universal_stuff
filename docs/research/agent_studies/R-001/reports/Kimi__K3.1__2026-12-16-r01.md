# Kimi（K3.1）調査まとめ — R-001

> REVIEW ONLY：本報告は机上比較であり、技術採用・回路承認・実機合格ではない。製造・通電・飛行はHOLD。人間承認なしに物理試験を行わない。

| メタデータ | 値 |
|---|---|
| task_id / task_version | R-001 / v0.1 |
| service / provider / model（確認元） | Kimi / Moonshot AI / K3.1（実行環境のモデル識別） |
| interface（chat / CLI / API等）・設定（分かる範囲） | chat、GitHub公式MCP、Web一次資料、Python 3.12、固定版ソースアーカイブの静的検査 |
| run_id / date | 2026-12-16-r01 / 2026-12-16（Asia/Tokyo） |
| design_baseline_commit / task_document_commit | `e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72` / `951ca674bf380fc5a214d74ed94ed636f5ffe743` |
| role | specialist（MCU・ESC・3FWアーキテクチャ比較） |
| independence・既読資料 | `disclosed_exposure`。本継続コンテキストではChatGPT共有会話、継続要約、自分が作成したCP-04/07/08 r04を既読。R-001のChatGPT報告3件と`COMPARISON.md`は未読。既読資料の結論やr04価格は本報告の根拠に使用せず、固定TASK・設計基準・一次資料から再構成した。完全な盲検独立とは称しない |
| tools / access limitations | 実機、計測器、正式CAD/BOM/CPL、DCU正式見積、非公開Actions結果なし。上流FWのビルド・実行・実時間計測は未実施。確認した版以外への互換性は推定しない |
| status | `complete`（初期机上比較単位。全候補の比較軸、重要な未知、次の検証を記録。G1以降の合格ではない） |

## 1. 結論要約

**提案：G1の静的設計・検証計画では、D「H743 FC＋4個のAM32対応ESC MCU（1 MCU／1 BLDC）」を比較基準候補とし、Cを低MCU数の研究候補、A・Bを要成立性証明の保留候補とする。技術採用は未承認。**

- Dは、3FWが既に持つ標準DShot出力と、AM32の1 BLDC制御を最も分離したまま再利用できる。FCとESCの故障・実時間・保守境界が明確で、1 ESC MCU故障を1チャネルに限定できる可能性がある。ただし、DCU独自回路に合うAM32 target、ブートローダ、3FW用ボード定義、独立安全経路は新規に必要である。
- CはESC MCUが1個で済むが、4モーターを同時制御する共通ESC FW、4系統のアナログ・タイマー・DMA割付、共通ESCの故障対策を新規実証しなければならない。部品数削減の利点はあるが、AM32をそのまま4モーターへ使える根拠はない。
- AはMCU数こそ最少だが、FCと4 ESCを同一実時間領域へ統合する独自実装が3FWそれぞれに必要となる。H743のクロックやタイマー総数だけでは成立を示せない。
- Bはコア分担の見通しが良く見えるが、M4側ESC FWとコア間通信は独自実装である。PX4のH747対応、ArduPilotのH757対応を確認したが、それはM4でのESC分担を意味しない。固定版BetaflightにはH747／H757 targetがなく、追加の移植負担がある。
- 全候補共通の阻止事項は、20Aの定義、正確なMCU品番・パッケージ、24ゲート信号のピン割付、ADC／COMP／DMA／IRQの最悪条件、独立安全、20A級熱・配電、100／1000枚の正式原価、3FW切替・書込み・設定UXである。

最重要の判別点は、**「FCがDShotを出せること」と「FC MCUが4つの三相パワーステージを直接駆動できること」は別問題**という点である。Dは前者を既存資産で結合し、後者を1モーターずつのESCへ分ける方式である。

## 2. 共通条件と変更しない要求

### 2.1 固定条件

- 小型・中型の代表機で同一の主力一枚PCB、FC＋4 BLDC ESC＋標準機能統合、はんだ付け不要を維持する。
- PX4／ArduPilot／Betaflightの個別選択・起動を目標とし、同時実行は要求としない。
- 独立安全、USB-C PD 60W級受電、セル監視、Wi-Fiの既存要求を変更しない。ESC専用MCUゼロはMUSTではなくSHOULDとして扱う。
- X500 v2の20A ESC級は適合目標であり、連続20Aの合格値とはみなさない。Holybro一次資料は「BLHeli S ESC 20A（4 pcs）」「4S互換」を示すが、測定点、連続／ピーク、温度、冷却条件は示さない（S13）。
- 3S〜6Sは旧候補として扱い、現行承認済み電源範囲とはしない。完成基板販売100〜150 USD程度、可能なら30 USDは販売価格目標であり、部品費・製造費と混同しない。
- 画像認識など用途固有・高負荷処理は外部PC／SBCの責務とし、本比較のFC負荷には含めない。

### 2.2 候補の定義

| 候補 | 本報告で比較する具体形 | ESC処理の境界 |
|---|---|---|
| A | H743単一MCU、FC＋4 ESC直接制御 | H743がFC、4系統の整流／電流処理、ゲートPWM、ESC保護を実行 |
| B | H747を主候補、ArduPilotの実例確認にはH757も使用。M7＝FC、M4＝4 ESC | 同一シリコン内でM7とM4へ分担。コア間通信と共有資源の管理が必要 |
| C | H743 FC＋STM32G474RE共通ESC MCU | 別MCUが4モーターを集中制御。FCとは4系統DShotまたは別の明確なプロトコルで接続 |
| D | H743 FC＋4×STM32G071GB候補、各MCUにAM32 | 1 MCU／1 BLDC。FCとは標準DShot、必要時にテレメトリを接続 |

A〜Cの「直接制御」は、DShot信号を生成することではなく、4つの三相ブリッジを駆動することを意味する。公平比較のため、4組のゲートドライバ、MOSFET、電流検出、配電、コネクタは全候補で同一と仮定するが、実部品は未選定である。ゲート資源の計算ではhigh／low独立駆動を仮定し、ゲートドライバの3 PWM／1 PWMモードによる信号数削減は別途評価する。

AM32の既定20kHz制御ループと24kHz PWMは、A〜DのCPU資源を同じ土台で比較するための**仮の基準**である。DCUへの採用値、FOCの採用、実測性能を意味しない。AM32のコードはセンサーレス整流・BEMF処理を含み、本報告をFOC設計の証明には用いない。

### 2.3 固定版

「最新」とは断定せず、再現可能な調査対象として次を固定した。

| FW | 固定版 | commit | 主な確認対象 |
|---|---|---|---|
| PX4 | v1.16.1 | `94cb2012792b2ae89f0b147cfee53ee31ae550be` | H743／H747ボード定義、DShot driver、`EscStatus`、DShot文書 |
| ArduPilot | Copter-4.6.2 | `1ebd4d996e8b6bbeb1462a9655c00aa861d5beef` | H743／H757 `hwdef`、`RCOutput`、DShot DMA、ESC telemetry |
| Betaflight | 2025.12.4 | `c2af58a0cbe060bd44ee2eb53baf0f42baf7d15e` | STM32 target一覧、H743 target、motor／DShot driver |
| AM32 | v2.22 | `3863f9dfd9132cc0f6d42dce5dede49faa72c8ca` | G071対応、DShot、target定義、制御ループ、license |

## 3. 比較表

### 3.1 3FW対応、ESC再利用、故障分離

| 評価軸 | A：H743単一MCU | B：H747等デュアルコア | C：H743＋共通ESC MCU | D：H743＋4 ESC MCU |
|---|---|---|---|---|
| MCU数 | 1 | 1（2コア） | 2 | 5 |
| ESC専用MCUゼロ（SHOULD） | 満たす | 同一MCU内の分担なので満たす | 専用1個のためSHOULDから外れるがMUST違反ではない | 専用4個のためSHOULDから外れるがMUST違反ではない |
| PX4固定版の上流土台 | H743ボード定義あり | H747 CubeOrangePlus、DShot有効 | H743ボード定義あり | H743ボード定義あり |
| ArduPilot固定版の上流土台 | H743 `hwdef`あり | H747定義は未確認。H757 CubeOrangePlusは`CORE_CM7`で定義 | H743 `hwdef`あり | H743 `hwdef`あり |
| Betaflight固定版の上流土台 | STM32H743 targetあり | H747／H757 targetなしを固定版treeで確認 | STM32H743 targetあり | STM32H743 targetあり |
| 標準ESC境界 | 上流はDShot等のESC通信。4三相ブリッジの直接駆動は独自 | 同左。M4分担も独自 | FCはDShot等。共通ESC側の4チャネル受信と4モーター制御は独自 | FCはDShot、各ESCはAM32のDShot300／600 |
| 既存ESC FWの再利用 | AM32は単一BLDC向け。4チャネル化と3FW統合が必要 | AM32のM4への単純移植は未確認。4チャネル化が必要 | G474はAM32 v2.22の対応リスト外。4チャネル共通FWが必要 | G071対応を確認。ただしDCU用target、ピン、検出定数、bootloaderは新規 |
| 3FW別の上流差分・保守 | 3FWとも直接ESC統合が大きく、上流追従負担が最大級 | PX4／ArduPilotはコア間FW、BetaflightはMCU移植も追加。同梱更新が必要 | FC側はボード定義と出力設定に留められる可能性。共通ESC FWの保守が必要 | FC側は主にボード定義。ESC側はAM32 targetと版管理。3FW共通の標準境界を維持しやすい |
| 故障分離 | FC／全ESCが同一MCU・電源・リセット領域。独立故障分離に最も不利 | コア論理分離は可能だが、同一シリコン、共有メモリ・RCC・周辺・電源。独立安全とは証明されない | FCとESCは分離できるが、共通ESC MCU故障で4チャネルが同時に失われる | 1 ESC MCU故障を1チャネルへ限定する設計が可能。FC故障、共通電源、PCB、配電は依然共通 |
| 独立安全 | 未成立。外部ハードウェア遮断が必要 | 未成立。コア別watchdogだけで独立安全としない | 未成立。FC独立の安全経路と共通ESC故障時の全ゲート遮断が必要 | 未成立。各ESC遮断に加え、FC独立の全ゲート遮断が必要 |
| 初期机上評価 | 保留 | 保留 | 研究候補 | 比較基準候補 |

### 3.2 計算資源、周辺、物理・費用

| 評価軸 | A | B | C | D |
|---|---|---|---|---|
| CPU／Flash／RAM | M7最大480MHz、最大2MB Flash、最大1MB RAM | M7最大480MHz＋M4最大240MHz、合計最大2MB Flash、1MB RAM。コアごとの専有量ではない | FCはAと同じ。ESC M4最大170MHz、512KB Flash、128KB SRAM | FCはAと同じ。各ESC M0+最大64MHz、128KB Flash、36KB SRAM |
| 三相ゲートPWM | 4モーターには12 complementary pair／24信号が必要。H743のHRTIM・TIM1／8等の家族総数は候補となるが、品番・ピン割付は未成立 | H747も同系資源を持つが、M4から使う周辺割当とピンが必要 | G474REのHRTIM・TIM1／8／20等は有望だが、LQFP64での同時割付は未成立 | FCは4 DShotのみ。各G071のTIM1が1モーター分の三相PWMを担う。DCU targetごとの割付は必要 |
| ADC／COMP | 最大3 ADC、2 COMP等の家族仕様。4モーター同時の電流・BEMF・電圧・温度とFC計測の競合はunknown | Aと同じ周辺をコア間で割当。同時性と所有権が追加課題 | 最大5 ADC、7 COMP、6 OPAMP、26 ADCチャネル（G474Rx）等。4モーター同時トポロジはunknown | 各G071は1 ADC、2 COMP等を1モーターに使用可能。AM32既存targetの方式を参考にできるがDCU独自検証が必要 |
| DMA／IRQ／バス | FCのSPI／SD／UART／DShotと4 ESCのDMA・IRQが競合。最悪割付unknown | 共有バス・Flash・SRAM・DMA・RCCの競合とコア間IRQが追加。unknown | ESC内部DMAに加え、FC間4系統DShot受信／双方向切替が必要。unknown | FC側は4 DShot＋任意のtelemetry。各ESC内は独立。共通バス競合を抑えやすいが検証は必要 |
| 20kHzの理論クロック枠（実測ではない） | 24,000 cycles／4モーター期間。4等分6,000だとFC余裕ゼロ | M4で12,000、4等分3,000 | 8,500、4等分2,125 | 各G071に3,200 cycles／モーター。FCは別途480MHz |
| 最悪実時間負荷（WCET） | unknown。全候補中でFCとの干渉が最大 | unknown。M4 WCETとM7干渉の両方 | unknown。4モーター同時ゼロクロス・過電流・通信が最悪条件候補 | unknown。AM32既存実装を使うがDCU targetでの最悪割込みは未計測 |
| 電源・20A熱・配電 | unknown。MCU統合でゲート配線は短縮できる可能性があるが、発熱集中とFCノイズが懸念 | Aと同傾向 | unknown。共通ESC付近に発熱・センスが集中 | unknown。MCU分散自体はMOSFET熱を分散しない。配置自由度はある |
| 面積／重量 | unknown。MCU最少でも外部COMP・安全回路が増える可能性 | unknown | unknown | unknown。4 MCU・4 bootloader・配線の増加 |
| 部品数 | 相対的にMCU最少。総部品数はunknown | MCUパッケージは1個だが総部品数unknown | DよりMCU3個少ない。総部品数unknown | MCU最多。ただし外部アナログ・安全部品を含む総数はunknown |
| 100／1000枚の部品・製造・完成原価 | unknown | unknown | unknown | unknown |
| 消費電力 | unknown | unknown | unknown | unknown |
| 拡張／後方互換 | 独自統合が3FW版へ強く結合 | 独自デュアルコア構成へ強く結合 | 共通ESCを交換しやすいが、4チャネル独自仕様へ結合 | 標準DShotと1 BLDC単位でFC・ESCを独立更新しやすい |
| 初心者への影響 | 一体更新は可能だが、障害時の切分けが難しい | 2イメージの整合と障害切分けが難しい | 2領域。共通ESC設定・更新UIが必要 | 通常のFC＋4-in-1 ESCに近い概念。事前書込みと統一設定UIで5 MCUを隠蔽できるが未実装 |
| 検証負担 | 最大：3FW×FC最大負荷×4 ESC×安全 | 最大級：上記にコア間・共有資源・Betaflight移植 | 大：4チャネル共通ESC、通信、故障、3FW結合 | 相対的に小さいが、AM32 target、3FW、更新、故障、20A検証は依然必須 |

原価・消費電力・面積・重量は、正確なBOMと条件がないため数値化しない。今回は価格調査・為替換算を行わず、100／1000枚の比較数量と販売価格目標だけを記録する。MCU単価だけで優劣を付けず、外部アナログ、安全回路、コネクタ、実装、検査、書込み、歩留まりを含めて再見積する。

## 4. 主要主張と根拠

### 4.1 FWごとの確認結果

#### PX4 v1.16.1

- `boards/cubepilot/cubeorange`はH743、`boards/cubepilot/cubeorangeplus`はH747を使用し、双方の`default.px4board`で`CONFIG_DRIVERS_DSHOT=y`を確認した。双方の`DIRECT_PWM_OUTPUT_CHANNELS`は6で、4 DShotの実例となる（S09）。
- `src/drivers/dshot/DShot.h`にはDShot150／300／600、disarm 0、throttle 1〜1999がある。`EscStatus.msg`は最大8 ESC、online／armed flags、ESCごとのreportを定義する（S09）。
- 公式DShot文書は、checksum、較正不要、回転方向コマンド、任意のtelemetryを説明する。追加のserial telemetryと双方向DShotは同一ではない。文書はDShot1200にも言及するが、今回確認した固定版`DShot.h`の速度enumは150／300／600であり、AM32との共通範囲は300／600とした（S09、S12）。
- したがって、PX4をA〜DのFC土台にすることは可能だが、A・Bのゲート駆動用ESC処理、Cの共通4チャネルESC処理は別途必要である。Dでは標準DShotを維持できる可能性が最も高い。

#### ArduPilot Copter-4.6.2

- `CubeOrange/hwdef.dat`は`MCU STM32H7xx STM32H743xx`、`CubeOrangePlus/hwdef.dat`は`MCU STM32H7xx STM32H757xx`と`define CORE_CM7`である。固定版`hwdef.dat`ではH747を確認できなかったが、H757のデュアルコア搭載ボードは存在する（S10）。
- `RCOutput`はDShot150〜600を扱い、DMAがない出力グループではDShot要求を通常PWMへフォールバックするコードを持つ。したがって、DCUでは「4出力がある」だけでなく、4出力のDMA割付を確認しなければならない（S10）。
- `AP_ESC_Telem`はRPM、ESC／motor温度、電流、電圧、consumption、uptime、拡張duty／flags等の取得APIを持つ。これはC・Dの状態設計に使える一方、A・Bの直接ゲート制御を提供するものではない（S10）。
- H757の`CORE_CM7`定義は、M4で4 ESCを実行する上流実装の証拠ではない。BのM4側は独自設計として扱う。

#### Betaflight 2025.12.4

- 固定版`src/platform/STM32/target`にはSTM32H743があるが、H747／H757はない。H743 targetはUART、SPI、ADC、timer、`USE_ESCSERIAL`等を有効化する（S11）。
- motor／DShotコードはDShot150／300／600を扱う。FCのmotor mixerとESC通信を提供するのであって、4つの三相ブリッジを直接制御するAM32相当のESC FWではない（S11）。
- A・C・DでもDCU独自のハードウェアtargetは必要である。Bはそれに加え、H747等のMCU移植、デュアルコア起動、M4側ESC、更新方式を新規検証する。

#### AM32 v2.22

- READMEは「1 BLDCを制御するESC FW」、G071対応、DShot300／600、双方向DShot、KISS standard ESC telemetry、Betaflight passthrough等を明示する（S12）。
- `Inc/targets.h`にはG071用targetと、ピン、電流検出感度、電圧分圧、dead time等のハードウェア依存定数がある。G071というMCU名だけでDCUへそのまま書き込める意味ではなく、DCU専用targetとbootloader選定が必要である。
- 既定値は`LOOP_FREQUENCY_HZ=20000`、`NOMINAL_PWM=24000`で、`TIM1_AUTORELOAD`はCPU周波数とPWM周波数から計算する。これは5.1の比較条件に使用するが、DCUの最適値や実測最大性能とはしない（S12）。
- Dはこの1 BLDC単位を4回使用する。A〜Cで4チャネル化する場合、global state、ADC、comparator、DMA、割込み、保護処理の分離を設計し直す必要がある。
- AM32はGPL-3.0。BetaflightとArduPilotもGPL系、PX4本体はBSD 3-Clauseだが依存物を含むため、配布形態・結合方法・ソース提供・noticeを人間が確認する。本報告は法的適合の結論ではない（S09〜S12）。

### 4.2 主張台帳

| Claim ID | 主張 | 種別 | Source ID・計算／条件 | 反証・制限 |
|---|---|---|---|---|
| K01 | H743はM7最大480MHz、最大2MB Flash、最大1MB RAM、HRTIM・TIM1／8等を持つ | confirmed-source | S02、pp.1〜2、41〜43 | 「最大」はファミリー仕様。正確なDCU品番・revision・温度・VOSは未選定 |
| K02 | H747はM7 480MHz＋M4 240MHz、合計最大2MB Flash・1MB RAMで、コアごとの専有メモリではない | confirmed-source | S03、pp.1〜2 | Flash／SRAMの同時アクセス性能は未測定 |
| K03 | G474RE候補はM4 170MHz、512KB Flash、128KB SRAM、HRTIM、3つのadvanced motor timer、5 ADC、7 COMPを持つ | confirmed-source | S05、pp.1〜2、15〜16、35〜36 | ペリフェラル総数はLQFP64の同時ピン割付を保証しない |
| K04 | G071GB候補はM0+ 64MHz、128KB Flash、36KB SRAM、7ch DMA、TIM1、ADC、2 COMPを持つ | confirmed-source | S07、pp.1、27〜28 | AM32対応は電気的・熱的な20A適合を意味しない |
| K05 | PX4の固定版にはH743／H747のDShot対応ボード例がある | confirmed-source | S09 | DCUボードへの移植と実機検証は別 |
| K06 | ArduPilotの固定版にはH743とH757の定義があるが、H757例は`CORE_CM7`でありM4 ESC分担の証拠ではない | confirmed-source | S10 | H747非対応の断定ではなく、固定版`hwdef.dat`で未確認 |
| K07 | Betaflight固定版にはH743 targetがあり、H747／H757 targetは確認できない | confirmed-source | S11、固定版target tree | 他版・外部targetの不在を意味しない |
| K08 | 3FWの標準ESC境界と、4三相ブリッジの直接駆動は別である | confirmed-source | S09〜S12のDShot driverとAM32の役割 | 独自driverを追加すれば直接駆動自体は可能かもしれないが未実装 |
| K09 | AM32 v2.22はG071・DShot300／600・双方向DShotをサポートし、Dの既存資産となる | confirmed-source | S12 | DCU専用target、bootloader、検出定数、20A回路は新規検証 |
| K10 | high／low独立駆動の4つの三相6スイッチブリッジには12 complementary pair、24ゲート信号が必要 | calculated | 4×3相×2信号、5.3 | ゲートドライバの3 PWM／1 PWMモード等を使う場合は外部要件が変わる |
| K11 | A〜Dの20kHz理論クロック枠は、A 24,000、B M4 12,000、C 8,500、D各G071 3,200 cycles | calculated | S02、S03、S05、S07、S12、5.1 | WCET、命令効率、キャッシュ、FPU、割込みを含まず、実時間合格ではない |
| K12 | DShot16 bitの送信時間は300で53.333µs、600で26.667µs | calculated | 16／bitrate、5.2。S09〜S12 | 更新周期、turnaround、deadtime、telemetry時間を含まない |
| K13 | X500 v2の一次資料は20A ESC 4個と4S互換を示すが、20Aの測定点・連続性・温度は未定義 | confirmed-source | S13 | 20A連続相電流や80Aバッテリ保証へ拡張しない |
| K14 | 4×20Aを同時ESC入力電流と仮定すると80A、4S公称14.8Vで1,184W | calculated | 4×20A、P=VI、5.4 | 仮定が相電流なら成立しない。モーター出力・効率・熱定格でもない |
| K15 | Bのコア分離は独立安全の証明にならない | hypothesis（一次資料に基づく設計評価） | S03、S04。同一シリコン・共有資源 | 外部遮断と分割電源を追加すれば改善できるが未設計 |
| K16 | Dが初期G1比較基準として最も既存資産を分離して再利用しやすい | hypothesis | K05〜K12、比較表 | 定量原価・WCET・熱・UX未検証。採用決定ではない |

## 5. 計算・再現方法・検証

### 5.1 CPU理論クロック枠

AM32固定版の既定20kHz制御ループを仮に4モーターへ適用した場合の、1制御期間あたりのクロック数だけを求めた。

```text
period = 1 / 20,000 = 50 µs
total_cycles = CPU_Hz / 20,000
equal_share_per_motor = total_cycles / motor_count
```

| 候補 | 使用CPU | motor_count | total cycles／50µs | 4等分または1モーター当たり | FC等へ残る時間 |
|---|---:|---:|---:|---:|---|
| A | 480MHz | 4 | 24,000 | 6,000 | 4等分をESCだけに使えば0 |
| B | M4 240MHz | 4 | 12,000 | 3,000 | M4側その他処理を含めず0 |
| C | 170MHz | 4 | 8,500 | 2,125 | 通信・保護を含めず0 |
| D | 各64MHz | 1 | 3,200 | 3,200 | 各ESC内のその他処理を含めず0。FCは別CPU |

M7、M4、M0+では1 cycleの命令効率もFPUも異なる。Aの6,000がDの3,200より優れるとは断言できない。逆に、Dの既存コード資産があることもWCETの代替にはならない。最悪センサー同時イベント、ADC／DMA競合、Flashアクセス、ログ、通信、割込み優先度を入れた計測が必要である。

### 5.2 DShotフレーム時間

```text
DShot300: 16 bit / 300,000 bit/s = 53.333333 µs
DShot600: 16 bit / 600,000 bit/s = 26.666667 µs
```

これは16 bit本体の送信時間だけである。4ラインが並列送出できるか、共通ESCが4ラインを同時受信できるか、双方向DShotの方向切替とtelemetryを含む更新レートは別の検証である。DShot300を初期共通基準とする提案は、AM32・PX4・ArduPilot・Betaflightの固定版で共通するためであり、最高性能の主張ではない。

### 5.3 ゲートPWM資源

```text
4 motors × 3 phases = 12 complementary high/low pairs
12 pairs × 2 signals = 24 gate-control signals
```

H743／H747はHRTIM1の10出力、TIM1／TIM8の三相PWM、TIM15／16／17等を持つ。G474REはHRTIMの12出力、TIM1／8／20、TIM15／16／17等を持つ。家族総数だけでは24信号と各ADC trigger、DShot、安全GPIO、UART／SPI／I2C、USB、Wi-Fiを同時に割り付けられるか決まらない。G071はTIM1が三相PWM multiplexed on 6 channelsを持つため、Dの1モーター構成の土台となる（S02、S03、S05、S07）。

### 5.4 20A級の条件付き電力

X500 v2の4S公称電圧を14.8V、満充電を16.8Vとした単純比較である。

```text
I_sum = 4 × 20A = 80A
P_nominal = 4 × 20A × 14.8V = 1,184W
P_full = 4 × 20A × 16.8V = 1,344W
```

**この80Aは、20Aが4 ESCそれぞれの入力電流で、同時にその値になる場合だけの算術和である。** Holybro資料は測定点を示さないため、相電流ならバッテリ電流へそのまま加算できない。また、この電力はモーター出力、ESC損失、PCB許容電力、バッテリ保証ではない。USB-C PD 60W受電は充電・設定用の別経路であり、駆動電力を供給する根拠にしない。

### 5.5 実行した再現手順と結果

固定版ソースをtagから取得し、SHA-256を記録した。

| アーカイブ | SHA-256 |
|---|---|
| PX4 v1.16.1 | `84be66a7b3ce834aaa98e1f038a1f04863ef5940bfb10fc72551910237f94414` |
| ArduPilot Copter-4.6.2 | `ff507954022e817886d19bd1fd236a889df43f6c3645541b7afd9f4ed27327e4` |
| Betaflight 2025.12.4 | `b3f3e2aff8e21ced67c8743e5f1fa7d88180638ab0aec03d623c91bb69e84e2d` |
| AM32 v2.22 | `b37edb3236e003f2bfec5c099ca4ae413f20131dcf25deb1e58f60aa3b565ed9` |

静的検査の結果：

```text
PX4 H743 board dirs: 30
PX4 H747 board dirs: 1
ArduPilot H743 hwdef.dat: 60
ArduPilot H747 hwdef.dat: 0
ArduPilot H757 hwdef.dat: 9
Betaflight H743 target dir: yes
Betaflight H747/H757 target dir: 0
```

この件数は固定版tree内の定義数であり、全ボードの動作保証やDCU対応数ではない。代表例の本文を個別に読み、件数だけで対応を判断していない。

算術検証はPython `Decimal`で実行し、次を得た。

```text
A: total_cycles_per_20kHz_period=24000, equal_share_per_motor=6000
B_M4: total_cycles_per_20kHz_period=12000, equal_share_per_motor=3000
C: total_cycles_per_20kHz_period=8500, equal_share_per_motor=2125
D_each_G071: total_cycles_per_20kHz_period=3200, equal_share_per_motor=3200
DShot300: 16-bit frame=53.333333 us
DShot600: 16-bit frame=26.666667 us
4x20A arithmetic current sum=80 A (conditional)
conditional power at 4S nominal 14.8V=1184.0 W
conditional power at 4S full 16.8V=1344.0 W
3-phase bridges: complementary_pairs=12, gate_signals=24
```

実行済みは一次資料の静的検査と上記算術だけである。3FW／AM32のビルド、静的ピン割付ツール、シミュレーション、HIL、実機、熱、EMC、通電、飛行は`not_run`である。

## 6. 出典台帳

閲覧日は全て2026-12-16。Web資料の公開日が不明なものは`unknown`とする。ソースコードはtag名だけでなく解決したcommitを正本とする。

| Source ID | 発行者・資料名 | URL / repo+commit | 版・公開日／閲覧日 | ページ・節・行・表 | 支持するClaim |
|---|---|---|---|---|---|
| S01 | DroneCore Universal、R-001 TASK・設計基準文書 | repo `HARAmartino/DroneCore_Universal_stuff`、baseline `e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72`、TASK blob `951ca674bf380fc5a214d74ed94ed636f5ffe743` | v0.1、2026-12-15／2026-12-16 | TASKの共通条件・評価軸、指定設計文書 | 共通条件、評価範囲 |
| S02 | ST、STM32H742xI/G・STM32H743xI/G Datasheet | https://www.st.com/resource/en/datasheet/stm32h743bi.pdf | DS12110 Rev 11、2026-01／2026-12-16 | pp.1〜2 Features、Table 5、§3.28、pp.41〜43 | K01、K11、ゲート資源 |
| S03 | ST、STM32H747xI/G Datasheet | https://www.st.com/resource/en/datasheet/stm32h747ag.pdf | DS12930 Rev 3、2026-01／2026-12-16 | pp.1〜2 Features、Table 5、§3.29、pp.41〜42 | K02、K11、K15 |
| S04 | ST、RM0399 STM32H745/755・H747/757 Reference manual | https://www.st.com/resource/en/reference_manual/rm0399-stm32h745747-and-stm32h755757-advanced-armbased-32bit-mcus-stmicroelectronics.pdf | Rev 5、2026-10／2026-12-16 | §9.7.1 RCC register mapping、BOOT_C1/C2、WW1/2RSC | K15、Bの共有資源・reset検証 |
| S05 | ST、STM32G474xB/xC/xE Datasheet | https://www.st.com/resource/en/datasheet/stm32g474cb.pdf | DS12288 Rev 6、2021-11／2026-12-16 | pp.1〜2、Table 2 pp.15〜16、Table 7・§3.24 pp.35〜36 | K03、K11、ゲート資源 |
| S06 | ST、RM0440 STM32G4 Reference manual | https://www.st.com/resource/en/reference_manual/rm0440-stm32g4-series-advanced-armbased-32bit-mcus-stmicroelectronics.pdf | Rev 9、2025-03／2026-12-16 | DMA、HRTIM、ADC、COMPの参照先。詳細割付は未実施 | Cの次検証 |
| S07 | ST、STM32G071x8/xB Datasheet | https://www.st.com/resource/en/datasheet/stm32g071c8.pdf | DS12232 Rev 5、2025-06／2026-12-16 | p.1 Features、Table 7・§3.18 pp.27〜28 | K04、K11、DのTIM1 |
| S08 | ST、RM0444 STM32G0x1 Reference manual | https://www.st.com/resource/en/reference_manual/rm0444-stm32g0x1-advanced-armbased-32bit-mcus-stmicroelectronics.pdf | Rev 6、2024-12／2026-12-16 | DMA、DMAMUX、ADC、TIM1の参照先。詳細割付は未実施 | Dの次検証 |
| S09 | PX4 Development Team、PX4-Autopilot | https://github.com/PX4/PX4-Autopilot/tree/94cb2012792b2ae89f0b147cfee53ee31ae550be | v1.16.1、commit date 2025-11-10／2026-12-16 | `boards/cubepilot/cubeorange*`、`src/drivers/dshot/DShot.h`、`msg/EscStatus.msg`、`docs/en/peripherals/dshot.md`、BSD license | K05、K08、K12、license |
| S10 | ArduPilot、ardupilot | https://github.com/ArduPilot/ardupilot/tree/1ebd4d996e8b6bbeb1462a9655c00aa861d5beef | Copter-4.6.2、commit date 2025-07-17／2026-12-16 | `libraries/AP_HAL_ChibiOS/hwdef/CubeOrange*`、`RCOutput.cpp`、`AP_ESC_Telem`、license | K06、K08、K12 |
| S11 | Betaflight、betaflight | https://github.com/betaflight/betaflight/tree/c2af58a0cbe060bd44ee2eb53baf0f42baf7d15e | 2025.12.4、commit date 2026-06-02／2026-12-16 | `src/platform/STM32/target`、`STM32H743/target.h`、`src/main/drivers/motor*`、DShot、license | K07、K08、K12 |
| S12 | AM32、AM32-MultiRotor-ESC-firmware | https://github.com/am32-firmware/AM32/tree/3863f9dfd9132cc0f6d42dce5dede49faa72c8ca | v2.22、commit date 2026-11-07／2026-12-16 | `README.md`、`Inc/targets.h`、`Src/main.c`、`Src/dshot.c`、`LICENSE` | K08、K09、K11、K12、license |
| S13 | Holybro、PX4 Development Kit - X500 v2 | https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2 | 公開日unknown／2026-12-16 | PX4 Development Kit Includes、ESCs・battery・mechanical specification | K13、K14の条件 |

## 7. 未決・反対案・次の検証

### 7.1 採用前に残る阻止事項

| 優先度 | 未決事項 | 必要な成果物・反証可能な合格条件 | 現状態 |
|---|---|---|---|
| 1 | 20Aの意味 | 測定点（バッテリ入力／DC bus／相電流）、連続・peak時間、4S電圧範囲、モーター・prop、周囲温度、冷却、MOSFET・shunt・PCB許容を固定。条件未固定のまま20A合格としない | `unknown` |
| 1 | 独立安全 | FCソフトと独立した全ゲート遮断、故障時の安全状態、配線断・short・MCU暴走・brownout・watchdogのFMEA。全候補でハードウェア遮断を設計 | 未成立 |
| 1 | 正確な品番と資源割付 | package、pin、AF、24 gate信号、ADC、COMP、DMA request、IRQ、timer、DShot、UART／SPI／I2C、USB、Wi-Fi、安全信号を1表で競合ゼロにする。A〜Cは4モーター同時条件を含む | 未実施 |
| 1 | 最悪実時間 | FC最大負荷、4 ESC同時ゼロクロス、過電流、DShot双方向、logging、通信を加えたWCET・ jitter・ deadline miss。CPU理論cycle数で代替しない | `not_run` |
| 1 | 20A熱・配電・EMC | 電流段階、MOSFET／shunt／PCB／コネクタ温度、相電流・バッテリ電流、電圧ripple、FC sensorノイズ。人間承認後に限り実施 | `not_run` |
| 2 | 3FW対応と更新 | 固定版build、ボード定義、DShot telemetry、個別boot、fail-safeなFW切替、AM32 target／bootloader、設定・更新のversion matrix | `not_run` |
| 2 | 初心者UX | はんだ付け不要のconnector、誤挿入防止、初期設定、モーター番号・回転、battery／20A制限、診断、rollbackを専門知識なしで完了できるか評価 | 未実装 |
| 2 | license・SBOM | PX4、ArduPilot、Betaflight、AM32、STライブラリ、依存物、結合形態、配布物、source offer、noticeを人間が確認 | 未実施 |
| 2 | 100／1000枚原価 | 正確BOM／CPL、MCU・外部アナログ・安全部品・PCB・実装・書込み・検査・NRE・歩留まりを分離した同日見積。販売価格と分離 | `unknown` |
| 3 | 面積・重量・消費電力 | 同一外形・同一電源条件のCAD、重量、standby／flight compute負荷の計測。MCU個数だけで推定しない | `unknown` |

### 7.2 反対案を成立させる条件

- **Aを逆転採用できる条件**：単一H743で、3FWの最大負荷と4 ESC最悪同時処理に十分な余裕を計測し、24 gate＋全周辺を競合なく割り付け、外部安全遮断を実証し、Dに対する総BOM・面積優位が正式見積で示された場合。3FWへの差分を共通HAL以下へ局所化できることも必要である。
- **Bを逆転採用できる条件**：M4の4 ESC WCETとM7との共有資源干渉が合格し、BetaflightのH747等移植を含む保守負担がDより小さく、2コアの起動・更新・故障処理を安全に自動化できた場合。単にM7／M4の周波数を足すことは根拠にしない。
- **Cを逆転採用できる条件**：G474RE等1 MCUで4モーター制御と4系統通信を実装し、最悪同時負荷・共通ESC故障遮断に合格し、Dより少ない部品・検査・更新負担を定量できた場合。共通ESCを1個にする利点が、4チャネル同時故障リスクを上回る証拠が必要である。
- **Dを却下・保留する条件**：5 MCUと個別書込み・検査の費用／面積／故障点が他案の統合利益を上回る、AM32 targetのADC／COMP／TIM割付が成立しない、20A級回路でAM32の保護・telemetryが要件を満たさない、または統一UXを提供できない場合。
- **別のD派生案**：DroneCAN等のスマートESCも既存資産候補だが、3FW共通性、配線、コスト、AM32の該当targetを今回は比較していないため、DShot案の結論を転用しない。

### 7.3 G1へ提出する検証候補（物理試験より先）

1. **要求凍結**：20A定義、4S条件、制御方式（AM32相当のsix-stepかFOCか）、telemetry必須項目、独立安全状態、3FWの固定版を人間が承認する。
2. **同一条件の資源表**：A〜Dで同じ4パワーステージ仮定を使い、exact part numberと全ピン・DMA・IRQ・ADC triggerを割り付ける。A〜Cは少なくとも1つの競合ゼロ案、DはFC 4 DShotと各G071 targetを作る。
3. **ソフトウェアだけの再現検査**：PX4 H743／H747、ArduPilot H743／H757、Betaflight H743、AM32既存G071 targetを固定版でbuildする。BのBetaflightは移植工数をissue単位で見積もる。build成功は実機適合と分離する。
4. **Dの最小target設計**：AM32の既存G071 targetから、ピン、入力信号、bootloader、電流／電圧検出、dead time、保護、telemetryを差分管理する。4 ESCに同一imageを使えるか、個体識別をどう持たせるかを決める。
5. **Cの反証用設計**：G474REで4×20kHzループ、4系統DShot受信、ADC／DMA、共通故障遮断を静的に割り付ける。1つでも必須資源が不足すればCを保留し、コスト推定で補わない。
6. **A／Bの反証用設計**：直接ESC処理を3FWのどこへ置くか、IRQ優先度、共有メモリ、watchdog、update rollbackを図示する。3FW共通のESCライブラリ化ができなければ保守負担を個別に積算する。
7. **licenseと原価**：上記の具体BOM・結合形態ができた後にSBOMと100／1000枚見積を作成する。unknownを0にしない。

### 7.4 人間承認後の検証候補（今回は未実施）

- 実パワーステージなしの評価ボードで、cycle counterとlogic analyzerにより最悪WCET、DShot jitter、同時割込み、共有バス干渉を測る。
- プロペラなし・電流制限・外部遮断付きで、FC reset、ESC MCU reset、通信停止、ADC固定値、DMA停止、brownout、1 ESC故障を注入し、全ゲート安全状態を確認する。
- 承認された20A定義に基づき、無負荷から段階的に電流を上げ、相電流・入力電流・温度・ripple・FC sensorノイズを記録する。20Aへ直接到達する試験を最初から行わない。
- 3FWの個別起動、設定、ESC更新、失敗時rollback、誤操作防止を初心者相当の操作手順で検証する。飛行は別承認とする。

## 8. 引き継ぎ

- 提出物：`docs/research/agent_studies/R-001/reports/Kimi__K3.1__2026-12-16-r01.md`のみ。共有`COMPARISON.md`、manifest、要件、安全ゲート、既存報告は変更しない。
- 実行済み：固定版ST資料と上流コードの静的検査、代表ボード定義の確認、5.1〜5.4の算術、5.5のarchive hashと定義数確認。
- 未実施：上流FW build、回路・PCB、AM32 DCU target、実時間・熱・EMC・故障・原価・UX検証、全ての物理試験。
- 調整役への依頼：本報告を実提出SHAで凍結し、他報告と出典の版・条件・単位を照合する。共通出典を独立証拠数に加算しない。D推奨を採用仕様へ直接転記せず、A〜Dの反証条件と未決事項を残す。
- 次の人間独立再設計では、Dを仮の比較基準にしつつ、A〜Cのピン／DMA／実時間の反証から始めると、単一MCU案の可能性を残したまま既存資産再利用案を評価できる。
- **技術採用未承認、G1以降未合格、製造・通電・飛行HOLDを維持する。**
