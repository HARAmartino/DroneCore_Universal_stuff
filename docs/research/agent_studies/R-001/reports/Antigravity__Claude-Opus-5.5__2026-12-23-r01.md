# Antigravity（Claude Opus 5.5）調査まとめ — R-001
| メタデータ | 値 |
|---|---|
| task_id / task_version | R-001 / v0.1 |
| service / provider / model（確認元） | Antigravity / Anthropic / Claude Opus 5.5（実行環境設定の表示名。API IDはunknown） |
| interface（chat / CLI / API等）・設定（分かる範囲） | Antigravity エージェント（親エージェントから起動されたサブエージェント）。ローカル Git 作業コピー + PowerShell 5.1 + Web 検索ツール。温度等の生成設定は unknown |
| run_id / date | 2026-12-23-r01 / 2026-12-23 |
| design_baseline_commit / task_document_commit | e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72 / 289ac13d1fa5a42d2f2fec723abb2d28ed7fa920 |
| role（independent / specialist / reviewer / followup） | independent |
| independence（independent / disclosed_exposure / not_applicable）・既読資料 | independent（他モデル報告・COMPARISON・PROGRESS・INDEX・research_intake/open_items・CHATGPT_PARALLEL_WORK・ChatGPT_*/Kimi_*・research/* ブランチは未閲覧。git log / branch 一覧も未閲覧。課題指示書・TASK・テンプレート・運用書と e5b9ea4 の基準入力のみ参照） |
| tools / access limitations | git（show / ls-tree / switch）、PowerShell 算術、search_web（要約+引用URL）。ST/TI の PDF 本文・上流ソース本文は直接未取得（検索要約経由）。Python はサンドボックスで起動不可のため未実行。CubeMX・ビルド・実機は未実施 |
| status（complete / partial / blocked） | partial（全候補×全軸を記載したが、外部数値の一次資料原文照合・FW 版固定・見積取得が未完） |

> REVIEW ONLY。製造・通電・飛行は HOLD、G1〜G8 は未合格のまま。本報告は技術採用を承認しない（O-04/O-06）。

## 1. 結論要約
- **推奨候補（条件付き・未承認）: D「FC用MCU1個 ＋ 同一PCB上の既存OSS ESCファーム（AM32 等）用小型MCU×4、境界は DShot/双方向DShot」**を第一の評価対象とし、**C（FC用MCU＋共通ESC処理MCU1個）を次点**、**A（H743単一）は「ESC専用MCUゼロ」を必須とする場合のみの研究枠**、**B（H747デュアルコア）は優先度低**とする。
- 根拠の骨子:
  1. 3FW（PX4 / ArduPilot / Betaflight）はいずれも上流で「外部ESCへ DShot 等で指令する」構造であり、FC MCU 上でセンサレス転流を行う上流実装は見当たらない（CL-06, unverified/検索要約）。A/B は**3つのFWそれぞれに転流・BEMF・電流保護コードを移植・保守**する必要があり、O-07「派生フォーク・独自FWの移植を極力容易に」と強く衝突する（CL-07, hypothesis）。
  2. D は ESC 側が FW 非依存（ボード定義で DShot 出力4本を割り当てるだけ）になり、上流差分を最小化できる。ESC-002（ESC専用MCUゼロ）は SHOULD であり、O-03「既存技術を最大限活用」・安全/汎用性を優先できる（CL-09）。追加部材は小型MCU×4で約 1.8〜2.0 USD（AT32F421 例、LCSC 価格の検索要約、CL-12）。
  3. B は 3FW とも M7 単一コアとして扱う見込みで（CL-04/05, unverified）、M4 側 ESC ファームは独自・共有クロック/リセット/電源ドメインのため故障分離が弱く、各FWの起動コードにも差分が要る。
- **最重要未解決点**: (1) **価格目標との整合**。旧BOM部品合計は仮定レート150 JPY/USDで約110〜255 USD（CL-14）で、100〜150 USD販売価格どころか部材だけで超過し得る。H743単体でも約13.7 USD（DigiKey 520+、検索要約）で、30 USD目標（仮定原価率40%で許容約12 USD）とは A/B/C/D いずれも両立困難（CL-15/16）。(2) **20A級の定義**（連続/ピーク/測定点/温度）未決のため ESC 電力段・熱・面積が全候補で unknown。(3) 独立安全（CHG-004/SAF-001/SAF-003/NET-004）をどの層（ゲートドライバ EN / 電源遮断 / ESC MCU）でハードウェア実装するかが候補共通で未設計。
- 人間判断が必要な点: ESC-002 を SHOULD のまま D を許容するか、30 USD を努力目標として価格段階を分けるか。

## 2. 共通条件と変更しない要求
- 維持（変更しない）: SYS-001/002（小型・中型代表機で完全同一の1枚PCB、外形工夫可、サイズ別分割不可。O-01/02）、SYS-003（はんだ付け不要）、O-03（部品数・原価削減＋既存技術最大活用）、O-07/FC-001（3FW個別起動、フォーク・独自FW移植容易化、バイナリ互換は保証しない）、ESC-002 は SHOULD、O-08/ESC-005（X500 v2 20A ESC級、定義未決）、4BLDC ESC 内蔵、CHG-004/SAF-001/SAF-003/NET-004、USB-C PD 60W・セル監視・Wi-Fi、画像処理/Linux SBC は標準非搭載、O-13（販売価格100〜150 USD、可能なら30 USD）、O-15（初心者・AIなしで導入しやすい）。
- 対象: MCU/ESC/3FW アーキテクチャの机上比較。除外: 回路確定、実機試験、製造・通電・飛行、主力の用途別分割。
- 仮定（本報告で置いたもの。すべて hypothesis）: モーター極対数7、PWM 24 kHz、MOSFET Rds(on) 5 mΩ、主シャント 0.5 mΩ、為替 150 JPY/USD、販売価格に対する許容部材+製造原価率 40%。いずれも確定値ではなく感度確認用。
- 違反/未成立: 本報告は必須要求を変更しない。D/C は ESC-002（SHOULD）を満たさないことを明示する。30 USD 目標はどの候補でも現時点で未成立見込み（§3）。
- 旧設計（v0.1/v0.3: H743IIT6 + DRV8323H×4 + 60V FET×24 等）は背景であり採用前提にしない。v0.3 の ADC/DMA 割当と PA9（USB_VBUS/TIM1_CH2）競合は HOLD のまま。

## 3. 比較表
凡例: CS=confirmed-source（ただし本報告の外部 CS はすべて検索要約経由のため実質 unverified 扱い、§6 参照）、CA=calculated、HY=hypothesis、UV=unverified。数値の根拠は Claim ID（§4）/ Source ID（§6）/ 計算 K-n（evidence）。

| 評価軸 | A: H743単一でFC＋4ESC直接制御 | B: H747等デュアルコアでFC/ESC分担 | C: FC用MCU＋共通ESC処理MCU1個 | D: FC用MCU＋既存OSS ESC用MCU×4（同一PCB、DShot境界） |
|---|---|---|---|---|
| MCU / Flash / RAM | H743: M7 480 MHz、Flash 2 MB、RAM 1 MB（S-01, UV） | H747: M7 480 MHz + M4 240 MHz、Flash 2 MB（共有）、RAM 1 MB（共有）（S-02, UV） | FC: H743 級（候補）。ESC: 4モーター分のタイマー/ADC を持つ MCU（例 STM32G4 級、HY）。品番・容量 unknown | FC: H743 級またはより小型（候補）。ESC: AT32F421 / STM32G071 等 AM32 対応品×4（S-05, UV）。各 Flash/RAM は品番選定後（unknown） |
| ADC 成立性 | 18 アナログ入力（BEMF12＋ISENSE4＋VBAT/IBAT2、K-12）を ADC3基で PWM 同期サンプル。v0.3 割当は全 TBD/HOLD（S-R3）。成立性 unknown | 同左（ADC は M4 側に割当て可だが同一ペリフェラル共有）。unknown | FC 側は VBAT/IBAT 等のみ。ESC MCU 側に 16 入力が集中。品番依存 unknown | FC 側は VBAT/IBAT 等のみ。各 ESC MCU が自モーターの BEMF/電流を処理（AM32 既存実装、UV） |
| TIM / PWM | 12 PWM（K-13）を TIM1/TIM8/TIM3/TIM4 に割当（S-R3）。TIM3/4 は汎用タイマーで、高度制御タイマーのブレーク入力による高速遮断は TIM1/8 系に限られる見込み（UV, RM 未取得） | 同左 | ESC MCU に 12 PWM ＋ 4系統の遮断入力が必要。品番依存 unknown | 各 ESC MCU が 3相分のみ。FC は DShot 出力4本（タイマー+DMA）＝ 3FW の標準構成 |
| DMA / IRQ / 最悪負荷 | 6ステップ上限で転流 4.33万回/s ＋ PWM 同期 9.6万回/s、平均 約3,446 cycle/イベント（K-5、FC 処理未計上）。スループットより**FC タスクとのジッタ干渉**が支配的と推定（HY）。最悪負荷 unknown | ESC 割込みを M4 に分離でき M7 ジッタは減る見込み（HY）。DMA/バス・メモリは共有で競合解析が必要 unknown | FC と ESC の負荷は物理分離。ESC MCU 1個で 4モーター分の 13.9万イベント/s を処理（K-5 相当）。品番依存 unknown | 1 ESC MCU あたり転流 約1.08万回/s（K-3）＋自 PWM のみ。既存 4-in-1 ESC と同じ負荷構造（HY） |
| 故障分離・独立安全 | FC フリーズ＝4ESC 同時停止/暴走リスク。独立安全は外部ゲート（v0.3 Driver_safe 系、<40 µs 目標、S-R4）頼み。未実証 | コアは分離されるがクロック/リセット/電源/Flash 共有で共通原因故障が残る（HY）。外部ゲートは同様に必要 | FC と ESC が別ダイ。ESC MCU が単一故障点（4モーター同時）。外部ゲート必要 | FC/各 ESC が別ダイ、ESC 単体故障は1モーターに局所化。DShot 途絶時の停止は ESC ファーム挙動に依存（UV）。CHG-004/SAF-003 は外部ハードゲート（全 ESC の EN/ドライバ電源）で別途必須 |
| PX4 | 上流は外部ESC指令型。転流ドライバは無く独自追加が必要（S-06, UV）。H743 は FMUv6C で実績（S-08, UV） | M7 単一コア前提（S-07, UV）。M4 ファーム・起動/クロック調停の追加が必要 | ESC MCU との I/F を DShot にすれば上流ドライバ流用可。独自 I/F なら新規ドライバ | DShot / BDShot は上流機能（BDShot は v1.16 導入、S-08, UV）。ボード定義のみで足りる見込み（HY） |
| ArduPilot | 同上、転流は独自追加（UV）。H743 hwdef 実績多数（S-03, UV） | H757 を M7 単一として扱う（S-03, UV）。M4 は未使用 | 同上 | DShot/BDShot は上流機能（UV）。hwdef のみで足りる見込み（HY） |
| Betaflight | 同上（UV）。H743 は主要対応 MCU（S-04, UV） | H747/H757 は M7 単一として動作（S-04b, UV、H747 正式ターゲット有無は unknown） | 同上 | DShot/BDShot・RPM フィルタは中核機能（UV）。config.h 相当のみで足りる見込み（HY） |
| ESC 境界 | FC ファーム内部（関数呼出し）。標準指令・状態の境界なし | コア間共有メモリ/HSEM（独自プロトコル） | MCU 間（DShot×4 互換 or 独自 UART/SPI） | DShot/BDShot/EDT（3FW共通の既存標準、S-06/S-11, UV） |
| 移植・保守負担 / フォーク・独自FW | 最大: 3FW×転流・保護・BEMF を個別実装し上流追随（HY）。フォーク/独自FWは各自で転流移植が必要 | 大: M4 ESC ファーム自体は FW 非依存にできるが、3FW の起動・クロック・ペリフェラル所有権に差分（HY） | 中: ESC 側に 4モーター用独自ファーム（既存 OSS に該当なし、UV）。FC 側は DShot 互換なら小 | 小: ESC 側は既存 OSS（AM32, GPL-3.0, S-11, UV）。FC 側はボード定義のみ。独自FWは DShot 出力だけ実装すればよい（HY） |
| 20A級 電源/熱 | 電力段は全候補共通（FET 6×4、単純合計 80 A、4S で約1.18〜1.34 kW の比較値、K-6）。20A の定義未決のため熱 unknown。導通損 約4 W/ESC（仮定 Rds 5 mΩ、K-7） | 同左 | 同左 | 同左（ESC MCU 追加による発熱は小と推定、HY） |
| 面積 | MCU 176pin 1個 ＋ ゲートドライバ×4。最小と推定（HY）。数値 unknown | パッケージ候補は品番依存（H747 の LQFP 有無は unknown）。A と同等以上 | A ＋ ESC MCU 1個（中ピン数） | A ＋ 小型 QFN×4（QFN32 例）。ESC MCU が電力段近傍に置け配線は短くなる可能性（HY）。数値 unknown |
| 重量 | unknown | unknown | unknown | unknown（MCU 追加分は小と推定、HY） |
| 部品数 | 最少（ESC 用 MCU 0） | A と同等（MCU 1） | A＋1（＋水晶/電源デカップリング等） | A＋4（＋各デカップリング。DRV8323H のような CSA 内蔵ドライバ要否は ESC 方式次第） |
| 原価（100/1000枚） | MCU 単価 約13.7 USD@520+（S-09, UV）。総原価 unknown | H747 単価 unknown（H743 以上と推定、HY） | ESC MCU 単価 unknown | ESC MCU×4 約2.04 USD@100+ / 約1.77 USD@980+（K-11, S-10, UV）。総原価 unknown |
| 消費電力 | unknown（MCU 1個） | unknown | unknown | unknown（小型 MCU×4 の追加、品番依存） |
| 販売価格目標 100〜150 / 30 USD | 旧BOM（A 系）部材 約110〜255 USD（仮定150 JPY/USD、K-9）。100〜150 は再設計前提で unknown、30 は未成立見込み（MCU 単体 13.7 USD > 仮定許容 12 USD、K-10） | 同左以下にはならない見込み（HY） | A＋α。30 USD 未成立見込み | A との差額は ESC MCU 分 約2 USD ＋ 面積分（HY）。30 USD は FC MCU を H7 より安価な品に下げない限り未成立見込み |
| 拡張性・後方互換 | ESC が FW 内部に埋込まれ、将来の ESC 方式変更が全 FW に波及 | 同左 | ESC 境界を標準化すれば将来差替え容易 | DShot 境界で既存エコシステム（設定ツール、RPM フィルタ等）と互換。将来 ESC 方式変更も境界維持で吸収可（HY） |
| 初心者 UX | 3FW 公式ビルドがそのまま使えず独自ビルド配布が必須（HY） | 同左＋2イメージ管理 | ESC ファーム更新手段の提供が必要 | 既存の ESC 設定ツール（Web 版 ESC Configurator、BF パススルー等、S-05, UV）が流用可。ただし ESC ファーム更新・設定の追加手順は増える |
| 検証負担（G1〜G8） | G1: 3FW×ESC 資源競合の最悪負荷解析（最重）。G2/G3: 3FW 各々で転流・保護試験 | G1: コア間資源所有権。G2/G3: 3FW 各々で起動・コア連携 | G1: ESC MCU 資源。G2/G3: ESC 1系統＋3FW は DShot 確認 | G1: FC 側は標準。ESC 側は AM32 ターゲット適合。G2/G3: 3FW は DShot/BDShot 動作確認中心（HY） |

## 4. 主要主張と根拠
| Claim ID | 主張 | 種別（confirmed-source/calculated/hypothesis/unverified） | Source ID・計算/条件 | 反証・制限 |
|---|---|---|---|---|
| CL-01 | H743 は M7 480 MHz、Flash 最大 2 MB、RAM 1 MB（TCM 192 KB を含む）、ADC 3基 | unverified（検索要約経由。ST DS 原文未取得） | S-01 | DS 原文（DS12110 想定、版 unknown）で要照合 |
| CL-02 | H747 は M7 480 MHz ＋ M4 240 MHz、Flash/RAM は両コア共有、電源ドメイン D1/D2/D3 | unverified | S-02 | 同上（DS 番号 unknown）。パッケージ一覧は未確認 |
| CL-03 | ArduPilot は H757 系を M7 単一コアとして扱い、M4 を標準では使用しない | unverified | S-03 | 上流 hwdef 原文・コミット未確認 |
| CL-04 | Betaflight は H743/H750/H723/H725/H730 を対象とし、デュアルコア品は M7 単一として扱う | unverified | S-04, S-04b | H747 用ターゲットの有無は unknown |
| CL-05 | PX4 量産ボードは H7 単一コア構成。NuttX 側には H7 デュアルコア構成要素がある | unverified | S-07 | PX4 ソース原文未確認 |
| CL-06 | 3FW の上流には FC MCU 上で 4モーターのセンサレス転流を行う実装・確立例は見当たらない | unverified（不在の主張であり検索範囲内の観察） | S-06, S-13 | 見落としの可能性。上流リポジトリの全文検索で反証可能 |
| CL-07 | A/B は 3FW それぞれに転流・保護コードを追加・保守する必要があり、O-07 の移植容易性と衝突する | hypothesis | CL-06 より推論 | 共通 C ライブラリ化で差分を縮小できる可能性はあるが、RTOS/HAL が異なり（NuttX / ChibiOS / BF 独自）統合コストは unknown |
| CL-08 | 6ステップ・無負荷上限で転流 約1.08万回/s/モーター、4基で 約4.33万回/s。PWM 24 kHz 同期イベントと合わせ H743 で平均 約3,446 cycle/イベント | calculated（入力に仮定を含む） | K-1〜K-5 | 極対数・PWM 周波数は仮定。平均値でありジッタ/最悪応答は示さない |
| CL-09 | D は ESC-002（SHOULD）を満たさないが、O-03（既存技術最大活用）と O-07（移植容易）を最もよく満たす | hypothesis（要求文書の解釈） | S-R1, S-R2 | ESC-002 を MUST へ格上げする判断がされれば D は不成立 |
| CL-10 | AM32 は STM32F051/G071/G431、AT32F421 等で動作し、DShot/BDShot/EDT に対応、GPL-3.0 | unverified | S-05, S-11 | 対応 MCU/ターゲットと版は固定コミットで要確認。GPL-3.0 と O-09 の公開方針は整合し得るが同梱・配布条件は要確認 |
| CL-11 | PX4 の BDShot は v1.16 で導入、FMUv6C は H743、FMUv6X は H753 | unverified | S-08 | PX4 リリースノート原文で要確認 |
| CL-12 | AT32F421K8U7 ×4 の部材費は 約2.04 USD（100+）/ 約1.77 USD（980+） | calculated（価格は検索要約・変動） | K-11, S-10 | 閲覧日 2026-12-23 時点の表示。為替・送料・関税除外 |
| CL-13 | 20A×4=80 A は単純合計で、4S で 約1,184 W（14.8 V）/ 1,344 W（16.8 V）の比較値。電池電流の保証ではない | calculated | K-6, S-R2 | ホバー時電流・ピーク持続時間・同時性は unknown |
| CL-14 | 旧BOM 集計（部品 16,516〜38,196 JPY、PCB/実装込 20,816〜61,696 JPY）は仮定 150 JPY/USD で 約110〜255 USD / 約139〜411 USD | calculated（為替は仮定） | K-9, S-R5 | 旧BOM は予算仮定中心で現行見積ではない |
| CL-15 | H743IIT6 は DigiKey 520+ 単価 約13.7 USD | unverified（検索要約・変動価格） | S-09 | 正規代理店見積・量産価格は unknown |
| CL-16 | 仮定原価率 40% では 30 USD 販売時の許容部材+製造原価は 約12 USD で、H743 単体価格を下回る → H7 系 FC を含む A/B/C/D はいずれも 30 USD と両立困難 | calculated + hypothesis | K-10, CL-15 | 原価率の根拠なし。O-13 は「可能なら」の努力目標 |
| CL-17 | X500 v2 付属 ESC は BLHeli-S 20A（連続 20 A、10 s バースト 30 A）、3S〜4S、モーター 2216 KV920 | unverified（販売店ページを含む検索要約） | S-12 | Holybro 公式仕様原文で要確認。BLHeli_S 表記の条件（気流・温度）は unknown |
| CL-18 | DRV8323H は 6〜60 V、CSA 3ch、ハードウェア設定、MODE ピンで 6x/3x/1x PWM | unverified | S-14 | TI DS 原文で要確認 |
| CL-19 | 旧 v0.3 の ESC 系は MCU 線 28 本（PWM 12）、アナログ入力 18 本で、ADC チャネル・DMA 割当は全て TBD/HOLD | calculated / confirmed-source（repo） | K-12, K-13, S-R3, S-R4 | 旧候補の数え上げ。nFAULT 等は未計上 |
| CL-20 | 独立安全（充電中 ESC 禁止・MCU フリーズ停止）は MCU 構成によらず外部ハードウェア（ESC EN / ドライバ電源遮断ラッチ）で実装すべきで、A〜D 共通の必須ブロック | hypothesis（要求 CHG-004/SAF-001/SAF-003 と旧 BOM U18 からの設計推論） | S-R1, S-R5, S-R6 | 机上で合格扱いしない。故障分析・試験は未実施 |

## 5. 計算・再現方法・検証
- 計算 K-1〜K-13 の式・入力・仮定・コマンド・出力は [evidence/calc_and_sources.md](../evidence/Antigravity__Claude-Opus-5.5__2026-12-23-r01/calc_and_sources.md) に記録。
- 実行: PowerShell 5.1 算術で実行済み（出力を evidence に転記）。Python は起動不可のため未実行。CubeMX、上流 FW のビルド、ADC/DMA 割当ツール、熱解析は未実行。
- 記載値と実測値の区別: 本報告に実測値はない。外部数値は全て資料記載値（検索要約経由）で、計算値は記載値と仮定値からの導出。
- 主要結果:
  - 転流イベント（6ステップ上限）: 10,819/s/モーター、43,277/s/4基（K-3）。
  - PWM 24 kHz 同期を加えた平均許容: 約3,446 cycle/イベント @480 MHz（K-5。FC 処理・最悪ジッタ未計上）。
  - 単純合計 80 A、比較電力 1,184〜1,344 W（K-6）。導通損 4 W/ESC・16 W/4基（仮定 5 mΩ、K-7）、主シャント 3.2 W（仮定 0.5 mΩ、K-8）。
  - 旧BOM の USD 換算 部品 110.1〜254.6 USD（仮定 150 JPY/USD、K-9）。
  - 許容原価シナリオ 12 / 40 / 60 USD（30 / 100 / 150 USD × 仮定 40%、K-10）。
- 再現: evidence の PowerShell 行をそのまま実行すれば同一値が得られる。

## 6. 出典台帳
注: S-01〜S-14 は search_web ツールの要約と引用 URL（Google grounding redirect）経由で閲覧し、**原文 PDF・上流ソース本文は直接開いていない**。URL は引用元ドメイン/想定正規 URL を示し、版は unknown。次工程で原文と版を固定すること。S-R* はリポジトリ原本。

| Source ID | 発行者・資料名 | URL / repo+commit | 版・公開日（不明ならunknown）/閲覧日 | ページ・節・行・表 | 支持するClaim |
|---|---|---|---|---|---|
| S-01 | STMicroelectronics, STM32H743 製品ページ/データシート（検索要約） | https://www.st.com （STM32H743 製品ページ、redirect 経由） | unknown / 2026-12-23 | 概要（Features） | CL-01 |
| S-02 | STMicroelectronics, STM32H747 製品ページ/データシート（検索要約） | https://www.st.com （STM32H747 製品ページ、redirect 経由） | unknown / 2026-12-23 | 概要（Features） | CL-02 |
| S-03 | ArduPilot / CubePilot 関連資料（検索要約） | github.com/ArduPilot/ardupilot（hwdef、redirect 経由）、cubepilot.org | unknown / 2026-12-23 | 未特定 | CL-03 |
| S-04 | Betaflight, MCU/ターゲット関連ドキュメント（検索要約） | https://betaflight.com （redirect 経由） | unknown / 2026-12-23 | 未特定 | CL-04 |
| S-04b | Betaflight / GitHub、デュアルコア H7 の扱い（検索要約） | betaflight.com、github.com（redirect 経由） | unknown / 2026-12-23 | 未特定 | CL-04 |
| S-05 | AM32 プロジェクト（対応 MCU、設定ツール、検索要約） | https://github.com/am32-firmware/AM32 、am32.ca（redirect 経由） | unknown / 2026-12-23 | README 相当（未特定） | CL-10, 比較表 UX |
| S-06 | PX4/各 FW の ESC プロトコル資料（基準入口: MULTI_FIRMWARE_20A.md 記載 URL）＋検索要約 | https://docs.px4.io/main/en/esc/esc_protocols 、https://betaflight.com/docs/development/API/Dshot （本文未取得） | unknown / 2026-12-23 | 未特定 | CL-06 |
| S-07 | Apache NuttX / PX4 docs（H7 デュアルコア、検索要約） | nuttx.apache.org、docs.px4.io（redirect 経由） | unknown / 2026-12-23 | 未特定 | CL-05 |
| S-08 | PX4 docs（FMUv6C/6X、BDShot、検索要約） | https://docs.px4.io （redirect 経由） | unknown（v1.16 記載）/ 2026-12-23 | 未特定 | CL-11 |
| S-09 | DigiKey, STM32H743IIT6 商品ページ（検索要約） | https://www.digikey.com （redirect 経由） | 変動価格 / 2026-12-23 | 価格表 520+ | CL-15 |
| S-10 | LCSC, AT32F421K8U7 商品ページ（検索要約） | https://www.lcsc.com （redirect 経由） | 変動価格 / 2026-12-23 | 価格表 100+/980+ | CL-12 |
| S-11 | AM32 GitHub（ライセンス・BDShot/EDT、検索要約） | https://github.com/am32-firmware/AM32 （redirect 経由） | unknown / 2026-12-23 | LICENSE、README（未特定） | CL-10 |
| S-12 | Holybro X500 V2 / 販売店仕様（検索要約） | https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2 （基準入口）、holybro.com、robotshop.com（redirect 経由） | unknown / 2026-12-23 | 仕様表（未特定） | CL-17 |
| S-13 | 単一MCU FC+ESC 統合事例の検索（要約） | github.com ほか（redirect 経由） | unknown / 2026-12-23 | N/A | CL-06 |
| S-14 | Texas Instruments, DRV8323 データシート（検索要約） | https://www.ti.com/product/DRV8323 （redirect 経由） | unknown / 2026-12-23 | Features、MODE/GAIN 設定 | CL-18 |
| S-R1 | DCU, docs/OWNER_DECISIONS.md | repo e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72 | 2026-12-15 最終更新 / 2026-12-23 | O-01〜O-21 表 | CL-09, CL-20, §2 |
| S-R2 | DCU, docs/REQUIREMENTS_CURRENT.md | repo e5b9ea4 | 2026-12-14 / 2026-12-23 | FC-001, FC-005/ESC-002, ESC-005, PWR 行 | CL-09, CL-13, §2 |
| S-R3 | DCU, hardware/kicad_v0.3_review/ADC_DMA_resource_candidates_v0.3.csv | repo e5b9ea4 | v0.3 / 2026-12-23 | 全18行 | CL-19, 比較表 ADC/TIM |
| S-R4 | DCU, hardware/kicad_v0.3_review/ESC_Failsafe_Mapping_v0.3.csv | repo e5b9ea4 | v0.3 / 2026-12-23 | 全28行 | CL-19, 比較表 安全 |
| S-R5 | DCU, docs/COST_TARGET_STRATEGY.md、design_data/DroneCore_Universal_概算BOM_v0.1.csv | repo e5b9ea4 | v0.3 / v0.1 / 2026-12-23 | 旧BOM 集計表、U1/U18 行 | CL-14, CL-20 |
| S-R6 | DCU, docs/SAFETY.md、docs/exec-plans/active/MULTI_FIRMWARE_20A.md、G1_RESOURCE_ALLOCATION.md | repo e5b9ea4 | 2026-12-14 / 2026-12-23 | 全文 | CL-20, §7 |

## 7. 未決・反対案・次の検証
- 反対案と成立条件:
  - **A を推す条件**: ESC-002 を MUST 相当に扱う、または 30 USD に向け MCU 数を減らす価値が移植負担を上回ると本人が判断し、かつ (i) 転流・保護を FW 非依存の共通ライブラリとして 3FW の RTOS（NuttX/ChibiOS/BF）に載せる設計が示され、(ii) FC 最悪負荷下の転流ジッタが許容内と G1 で示せる場合。
  - **B を推す条件**: M4 側 ESC ファームを FW 非依存の単一バイナリとし、3FW の M7 起動コードの差分（クロック/電源/ペリフェラル所有権）が小さく、共通原因故障に対する外部ハード遮断で安全を確保できる場合。H747 ではなく DSI 等を持たない同系デュアルコア品の方が適否は要比較（品番 unknown）。
  - **C を推す条件**: 4モーター対応の ESC ファームを既存 OSS から得られる、または 4 MCU（D）より部品数・面積・原価が明確に小さいと見積で示せる場合。
  - **D が不成立になる条件**: ESC MCU 4個分の面積・部品数が SYS-002 の外形条件で収まらない、AM32 の対象 MCU/ドライバ構成が 20A級電力段と適合しない、または GPL-3.0 の同梱条件が O-09 の公開方針・販売形態と衝突する場合。
- 反証可能な試験・机上検証（物理試験は人間承認後）:
  1. 3FW の固定版（PX4 / ArduPilot / Betaflight のリリースタグとコミット）で、H743 ボード定義に DShot 4本＋BDShot を割り当てたビルドが通るか（ビルドのみ、実機不要）。
  2. 上流 3FW の全文検索で FC 内転流実装の有無を確認（CL-06 の反証）。
  3. ST DS/RM 原文で H743/H747 の TIM ブレーク入力、ADC トリガー、DMAMUX 割当を照合し、A/B の 12 PWM + 18 ADC の資源表を CubeMX で作成（G1）。
  4. AM32 固定コミットの対応ターゲット一覧と、DShot 信号喪失時の挙動（停止までの時間）をソースで確認。
  5. 20A の定義（連続/ピーク/測定点/周囲温度/気流）を本人と決め、FET・銅箔・端子の熱計算を候補共通で実施。
  6. 100/1000 枚の見積（部材・PCB・実装・検査）を同一除外条件で取得し、為替と見積日を記録。
- 要件との衝突: D/C は ESC-002（SHOULD）非充足。30 USD 目標は全候補で未成立見込み。旧BOM 規模の部材は 100〜150 USD とも衝突し得る。
- 残リスク: 外部数値が検索要約経由で原文未照合。極対数・PWM 周波数・Rds(on)・為替・原価率は仮定。
- 他役への具体的質問:
  - 本人へ: ESC-002 を SHOULD のまま「既存 OSS ESC ファーム用 MCU×4」を許容するか。30 USD を将来の派生製品/量産段階の目標として分離してよいか。
  - FW 専門役へ: 3FW の固定版で、DShot 出力 4本と BDShot を H743 の同一タイマー群に割り当てた場合の DMA 競合はあるか。
  - 電源・熱専門役へ: X500 v2 の 2216 KV920 + 1045 プロペラ・4S でのホバー/最大相電流の一次資料値と、20A 定義案。
  - 安全専門役へ: CHG-004/SAF-003 を全候補共通の外部ラッチで実現する場合、ESC MCU（D）やゲートドライバ EN のどこを遮断点とすべきか。

## 8. 引き継ぎ
- 変更ファイル（本ブランチの追加のみ）:
  - `docs/research/agent_studies/R-001/reports/Antigravity__Claude-Opus-5.5__2026-12-23-r01.md`
  - `docs/research/agent_studies/R-001/evidence/Antigravity__Claude-Opus-5.5__2026-12-23-r01/calc_and_sources.md`
- 既存設計ファイル、manifest、COMPARISON、PROGRESS、INDEX は未変更。
- 実行した検証: PowerShell 算術による K-1〜K-13 の計算、`git diff --cached --check`（末尾空白なし確認）。
- 未実施: Python 実行（環境で起動不可）、一次資料原文の取得・照合、FW 版固定とビルド、CubeMX 資源表、見積取得、熱解析、実機試験（HOLD）。
- 次工程: §7 の検証 1〜6。特に (1) 3FW 固定版での D 構成ボード定義ビルド、(3) H743/H747 の資源表、(5) 20A 定義、(6) 同一条件見積。
- 人間による独立再設計（O-06）の参考: 「ESC を FC ファームの外に置き、DShot 等の標準境界で 3FW と接続する」ことが、3FW 対応とフォーク移植容易性を最も低コストで満たす方向という仮説と、その反証条件（§7）。品番は全て候補。
- 製造・通電・飛行は HOLD。G1〜G8 は未合格のまま。本報告は技術採用・安全合格を意味しない。
