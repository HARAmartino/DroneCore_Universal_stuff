# Antigravity（Gemini）調査まとめ — R-001
| メタデータ | 値 |
|---|---|
| task_id / task_version | R-001 / v0.1 |
| service / provider / model（確認元） | Antigravity / Google / Gemini（実行環境設定の人間可読名。厳密な公開バージョン番号・APIモデルIDは実行環境から非露出のため詳細版は unknown） |
| interface（chat / CLI / API等）・設定（分かる範囲） | Antigravity agent（chat、ローカルGit作業コピー読取・Web検索ツール利用、ローカルPythonは環境権限エラーにより未実行） |
| run_id / date | 2026-12-23-r01 / 2026-12-23 |
| design_baseline_commit / task_document_commit | e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72 / 289ac13d1fa5a42d2f2fec723abb2d28ed7fa920 |
| role（independent / specialist / reviewer / followup） | independent |
| independence（independent / disclosed_exposure / not_applicable）・既読資料 | disclosed_exposure（R-001依頼前の初期リポジトリ把握時に `PROGRESS.md`, `docs/INDEX.md`, `docs/exec-plans/active/CHATGPT_PARALLEL_WORK.md`, `project/research_intake.json`, `project/research_open_items.json`, `docs/research/agent_studies/R-001/COMPARISON.md` を閲覧済み。一方、`docs/research/agent_studies/R-001/reports/*` の他モデル個別報告本文、`docs/research/` 配下の `CP-*` 技術報告本文、およびリモートブランチ `origin/research/r001-kimi-k3-1-2026-12-16-r01` は一切未閲覧。本報告の主張・比較・算術はすべて一次資料検索と基準入力から独自に導出した） |
| tools / access limitations | ローカルGitリポジトリ参照、Web検索要約（ST/TI/PX4/ArduPilot/Betaflight/AM32/Holybro/流通サイト）を使用。PDF原本のページ番号単位の直接閲覧、ST eStore/流通のログイン見積、100枚同時点階段価格の全品番取得、ローカルPython検証・ファームウェアビルド・CubeMX・KiCad・実機計測は未実施 |
| status（complete / partial / blocked） | partial（机上調査・一次資料確認・差分算術比較まで完了。100枚確定階段価格、全BOM、実重量、実消費電力、実時間ビルド/計測は unknown） |

## 1. 結論要約
- **技術採用は未承認。製造・通電・飛行は HOLD、検証ゲート G1〜G8 はすべて未合格のままとする。**
- **現時点の机上調査における最有力推奨候補：候補 D（同一1枚PCB上に FC用100ピンMCU `STM32H743VIT6` ＋ 標準4-in-1独立ESC構成 `STM32G071` ×4 [AM32既存OSS FW] ＋ 汎用3相ゲートドライバ `DRV8300DRGER` または `FD6288Q` ×4 ＋ 内部DShot/Bidirectional DShot接続 ＋ 共通ハードウェア安全遮断）**。
- **推奨理由の要点**：
  1. **3FW互換性（O-07）と既存技術活用（O-03）**: PX4・ArduPilot・Betaflight のいずれも上流で `STM32H743`（100ピン品含む）＋ DShot/BDShot を標準サポートしており、FC側の上流差分を最小化できる。また ESC 側も `STM32G071`＋`AM32`（およびオープンソース4-in-1参照設計）をそのまま活用でき、USB経由の ESC パススルー設定・更新により初心者体験（O-15）とも強く整合する。
  2. **面積・コストの逆転（O-02 / O-03 / O-13）**: 従来 `ESC-002 (SHOULD: ESC用MCUゼロ)` の背景には「MCU追加＝面積・コスト増」の前提があったが、差分IC（FC MCU＋ESC MCU＋ゲートドライバ×4）の1kU参考比較では、**A（176ピンH743 + DRV8323H×4：720 mm²、約$18.46〜27.04）** に対し、**D（100ピンH743 + G071×4 + DRV8300D×4：324 mm²、約$13.90〜18.50）** の方が **IC本体面積で約55%小さく、差分IC単価でも同等以下〜安価**になり得る（ただし D ではハードウェア安全遮断・過電流保護の追加部品費と5MCU初回書込み工数を別途計上する必要がある）。
  3. **A・B・C の構造的課題**:
     - **A（H743単一）**: 3FWすべてに独自4基センサーレスBLDC転流ドライバを保守する負担が過大。ADC3基・TIM1/8/3/4混在のトリガー制約と高eRPM時の割り込み負荷（小型機例で4基計70,000転流/s級）が G1/G2/G3 の最大の壁となる。
     - **B（H747/H745デュアルコア）**: 3FW上流に M7+M4 の実用AMPターゲットが存在せず、独自M4 ESC＋IPC＋2コア書込み復旧を3FW分保守する負担がAよりさらに複雑化。また `H743` と `H747` は SMPS・MIPI-DSI等のピン構成が異なりピン互換ではない。
     - **C（FC + 共通ESC MCU 1個）**: FC側3FW互換性はDShot境界で確保できるが、「1個のMCUで4基のBLDCを20A/6S・小型高速機まで安定駆動する実績あるOSS ESCファームウェア」が存在せず、独自ESC FW開発・保守リスクと単一故障点が残る。
- **最重要未解決点**：
  1. **D構成におけるハードウェア安全（SAF-001/003/004, CHG-004）**: `DRV8300D`/`FD6288Q` には専用 `nSLEEP` ピンや内蔵3相CSA/OCPがないため、`GVDD` 供給遮断スイッチ（UVLO利用）＋高速ハードウェア過電流ラッチの具体回路と故障注入検証が必須。
  2. **20A級の定格定義（O-08 / ESC-005 OPEN）**: X500 v2 の「BLHeli_S 20A ESC」は4S機向けであり、DCUの「20A級」が連続（静止/気流あり）かピークか、3S〜6S全範囲かで熱・銅厚・PCB面積・重量が大きく変わる。
  3. **販売価格目標（O-13）との衝突**: 現行のフル統合仕様（6S USB-C PD 60W充電＋BMS＋4×20A ESC＋Wi-Fi＋冗長IMU＋ロック式コネクタ）のまま **30 USD 販売**は、100/1000枚規模では差分IC＋充電3ICだけで原価上限を超過するため構造的に不成立。**100〜150 USD帯**が初期主力の現実的な検討範囲であり、全BOM・PCBA・検査・歩留まりの正式見積が未確認。
  4. **AM32 の GPL-3.0 ライセンス整合（O-09）**: 出荷時のバイナリ書込み配布に伴うソース公開・再書込み要件の確認が必要。

## 2. 共通条件と変更しない要求
- **固定基準**：
  - 設計基準コミット: `e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72`
  - 課題文書コミット: `289ac13d1fa5a42d2f2fec723abb2d28ed7fa920`（`R-001` v0.1）
  - 基準差分注記: `HEAD` までに `AGENTS.md`, `G1_RESOURCE_ALLOCATION.md`, `MULTI_FIRMWARE_20A.md` へ計13行の調査参照リンク追記があるのみで、要求・所有者判断・設計前提に変更はない。
- **維持する必須要件・所有者判断（変更禁止）**：
  - `SYS-001` (O-01): 小型・中型の代表機体で同一の主力基板を使用（サイズ別分割なし）。
  - `SYS-002` (O-02): FC＋4ESC＋USB-C PD 60W受電・充電＋BMS＋無線・センサーを1枚のPCBに統合（外形は長方形等を含め自由）。
  - `SYS-003`: 使用者によるはんだ付け不要。
  - `O-03`: 部品数・原価削減を追求しつつ、信頼性のため既存技術を最大活用。
  - `O-06`: 最終的には人間がゼロベースで独立再設計する前提（本報告は参考・根拠）。
  - `O-07` (`FC-001`拡張): PX4 / ArduPilot / Betaflight を同一基板で個別起動、派生フォーク・独自FWの移植を極力容易にする。
  - `O-08` (`ESC-005`拡張): Holybro X500 v2 の 20A ESC 級を適合目標（測定点・連続/ピーク・熱条件は OPEN）。
  - `O-13`: 完成基板の販売価格目標 100〜150 USD程度、可能なら 30 USD程度（旧10〜15 USDは撤回済み）。
  - `ESC-002`: ESC専用MCUゼロは `SHOULD`（安全・汎用性を犠牲にしない）。
  - `SAF-001〜008`, `CHG-001〜005`, `NET-001/004`: 充電中ESC駆動のハードウェア禁止、MCUフリーズ時独立停止、通信断時機上フェイルセーフを維持。
- **比較の共通除外・仮定**：
  - 以下の共通機能ブロックは全候補（A〜D）に共通して必要と仮定し、差分IC比較から除外した：60V N-MOSFET ×24、USB-C PD/充電/BMS（`TPS25730A`, `BQ25756E`, `BQ76942`, 充電FET/インダクタ）、低圧DC/DC、IMU×2、気圧計、無線モジュール（`ESP32-C5`等）、CANトランシーバ、ログ用ストレージ、ロック式コネクタ群、裸PCB、PCBA、検査・治具費。
  - ※ただし候補 D のように `DRV8300D`/`FD6288Q` を選ぶ場合、A/Bの `DRV8323H` に内蔵されている電流センスアンプ（CSA）・過電流検出（OCP）・`nSLEEP` 相当を外部回路で補う必要があるため、差分として明示的に注記する。
  - **非適合として棄却した別案（D-alt）**: 転流制御内蔵のオールインワンBLDCドライバIC（例: TI `MCF8316A`, 4.5–35V, 最大 **8Aピーク** [S11]）は、20A級目標（O-08）および6S過渡耐圧を物理的に満たさないため比較対象 D の本命から除外した。

## 3. 比較表
数値・単位・条件・出典IDを併記する。確証のない値は `unknown` とし、推測で埋めない。差分IC原価は2026-12-23閲覧のTI/ST/主要流通（DigiKey/Mouser/LCSC）の1kU・高数量参考レンジであり、同一時点の正式見積ではない。

| 評価軸 | 候補 A: H743単一MCU（FC+4ESC直接） | 候補 B: H747/H745デュアルコア（M7:FC / M4:4ESC） | 候補 C: FC用MCU + 共通ESC MCU 1個 | 候補 D（追加・推奨候補）: FC用MCU + 標準独立ESC MCU×4（AM32等） |
|---|---|---|---|---|
| **代表部品構成候補（未採用）** | `STM32H743IIT6` (LQFP176) + `DRV8323HRTAT`×4 [S01, S08] | `STM32H747IIT6` (LQFP176) または `H745ZIT6` (LQFP144) + `DRV8323HRTAT`×4 [S02, S08] | `STM32H743VIT6` (LQFP100) + `STM32G474RET6` (LQFP64) + `DRV8323H`×4（or `DRV8300D`×4+外付CSA） [S01, S03, S08, S09] | `STM32H743VIT6` (LQFP100) + `STM32G071G8U6`×4 (UFQFPN28) + `DRV8300DRGER`×4（or `FD6288Q`×4）+ `GVDD`安全遮断/OCP [S01, S03, S07, S09, S10] |
| **MCU / Flash / RAM** | M7 480MHz / 2MB / 1MB（FC+4ESC共用）[S01] | M7 480MHz + M4 240MHz / 2MB / 1MB（2コア分割）[S02] | FC: M7 480MHz / 2MB / 1MB<br>ESC: M4 170MHz / 512KB / 128KB [S01, S03] | FC: M7 480MHz / 2MB / 1MB<br>ESC: M0+ 64MHz / 64KB / 36KB ×4 [S01, S03] |
| **ADC / TIM / DMA / IRQ 成立性** | **厳格・未実証**: ADCは3基（各1 Regular/1 Injectedトリガー）[S14]。旧v0.3でADC3に4TIM混在（HOLD）。`TIM3/4`は`BDTR/BRK`なし。`PA9` VBUS/TIM1競合。小型機で4基計70k転流/s級がFC割込と競合 [C01, C02] | **CPU分離は改善、周辺制約はAと同等**: コア分離でFC側RTOS遅延の影響は低減するが、ADC3基・TIM構成の制約とピン逼迫は解消せず。H743と非ピン互換（SMPS/DSI差）[S02, S13, S14] | **FC側は容易、ESC側が逼迫**: FCは4本DShotのみで余裕。ESC側G474RE（64pin）は5×ADC・7×COMP・HRTIM+3高度TIMを持つが [S03]、4基同時制御ではピン余裕極小・COMP共有・4基目非対称が課題 | **最も高い（機上実績あり）**: FCは4本DShot+DMAのみ（既存H743実績そのまま）[S04, S05]。各G071は1モーター専有で内蔵コンパレータ2基・128MHz高度PWMタイマーを使用、干渉ゼロ [S03, S07] |
| **故障分離・安全（SAF-001〜008）** | **弱**: FCハング/バグが4ESC転流に直結。`DRV8323H`内蔵OCP/`nSLEEP`＋独立WD/ラッチ必須 [S08]。机上合格不可 | **中弱**: 同一シリコン・電源ドメイン共有（共通原因故障あり）。`DRV8323H`＋独立WD/ラッチ必須 [S08]。机上合格不可 | **中**: FCとESCを物理分離。ただしESC MCU 1個が単一故障点（1基異常が全4基へ波及し得る）。独立安全遮断必須。机上合格不可 | **強（条件付）**: FCとESC4基が各独立MCU（1基故障の局所化）。ただし`DRV8300D`/`FD6288Q`は`nSLEEP`/内蔵CSAなし [S09, S10] → **`GVDD`強制遮断（UVLO利用）＋ハードOCPラッチが必須**。机上合格不可 |
| **PX4 対応・移植/保守負担** | **極大**: 上流（例 `px4_fmu-v6c` [S05]）に4ESC直接転流ドライバなし。独自NuttX高速割込ESC実装と保守が必要 | **極大**: 上流にM7+M4 AMP実用ターゲットなし [S06]。M4 ESC＋IPC＋2コアブートを独自維持 | **中（FC側小 / ESC側極大）**: 内部DShot採用ならFC側は `px4_fmu-v6c` 準拠で最小差分 [S04, S05]。ただしG474向け4in1独自ESC FWを完全新規開発・保守 | **最小**: FC側は `px4_fmu-v6c` 準拠＋標準 `drivers/dshot` [S04, S05]。ESC側は上流 **AM32** を再利用 [S07] |
| **ArduPilot 対応・移植/保守負担** | **極大**: `MatekH743` (`hwdef.dat` / ChibiOS [S05]) 等の既存資産に4ESC直接転流なし。独自ChibiOS実装が必要 | **極大**: 上流にM7+M4 AMP標準ターゲットなし [S06]。カスタムChibiOSブート/IPC維持が必要 | **中（FC側小 / ESC側極大）**: DShot/BDShot境界なら `MatekH743` 系 `hwdef.dat`＋SRAM4非キャッシュDMA設定をそのまま活用可能 [S04, S05]。ESC FWは独自開発 | **最小**: FC側は `MatekH743` 系 `hwdef.dat`＋標準DShot/BDShot＋パススルー [S04, S05]。ESC側は上流 **AM32** 再利用 [S07] |
| **Betaflight 対応・移植/保守負担** | **極大**: 単一スケジューラ設計のBetaflightに4ESC直接転流を組み込むのは非現実的・上流乖離大 [S04, S06] | **極大**: 上流は単一コア設計 [S06]。M4分担は完全フォーク化 | **中（FC側小 / ESC側極大）**: DShot/BDShot境界なら `MATEKH743` 系 `config.h` がほぼそのまま利用可能 [S04, S05]。ESC FWは独自開発 | **最小**: FC側は `MATEKH743` 系 `config.h`＋標準BDShot＋BetaflightパススルーでAM32設定/更新まで動作 [S04, S05, S07] |
| **派生フォーク / 独自FW移植性** | **極低**: 独自ESC転流コードを全フォークへ移植要 | **極低**: デュアルコアIPC＋M4管理を全フォークへ移植要 | **高（ESC固定前提）**: DShot/PWM 4本出力のみで駆動可 | **最高**: DShot/PWM 4本出力のみ＋業界標準AM32互換 |
| **ESC-002 (SHOULD: ESC MCUゼロ)** | 適合（0個） | 適合（1チップ内2コア） | 非適合（+1個、SHOULD緩和要） | 非適合（+4個、SHOULD緩和要） |
| **20A級（O-08）熱・電力適合性** | パワー段（60V MOSFET×24）は全候補共通。1基20A連続仮定で4基導通損計 ~12.8W（実損失はさらに増）[C05]。LQFP176大面積が放熱スペースを圧迫 | パワー段は共通。LQFP176が放熱スペースを圧迫。デュアルコア消費電力増は微増（実測 unknown） | パワー段は共通。FC 100pin化により基板放熱・大電流配線スペースをA/Bより確保しやすい | パワー段は共通。**IC総面積最小（324 mm²）**で20A×4（80A級）の大電流プレーン・放熱・コネクタ配置余地が最も大きい。ただし20A連続/ピーク条件と実測は全候補 `unknown` |
| **差分IC実装面積（本体のみ・共通除外）** | **720 mm²** (`576 + 144`) [C03] | **720 mm²** (`576 + 144`, H747IIT6) / **544 mm²** (H745ZIT6 144pin) [C03] | **440 mm²** (`196 + 100 + 144`, DRV8323H) / **360 mm²** (DRV8300D QFN) [C03] | **324 mm²** (`196 + 64 + 64`, DRV8300D/FD6288Q) ※安全遮断・OCP外付面積は別途 [C03] |
| **差分IC原価（1kU参考 USD、共通除外）** | **$18.46〜$27.04** [C04] | **$19.96〜$29.24** [C04] | **$18.36〜$26.24** (DRV8323H) / **$13.60〜$16.00** (DRV8300D+外付CSA別) [C04] | **$13.90〜$18.50** (DRV8300D) / **$17.30〜$21.10** (FD6288Q) ※安全/OCP外付別 [C04] |
| **差分IC原価（100枚 USD）** | `unknown`（同一時点・同一流通の100枚確定階段未取得） | `unknown` | `unknown` | `unknown` |
| **完成基板総原価・重量・総消費電力** | すべて `unknown`（旧v0.1 BOM 20,816〜61,696円・重量44〜89g試算は旧15A仮定であり現行見積ではない） | `unknown` | `unknown` | `unknown` |
| **O-13 販売価格目標（100〜150 / 30 USD）整合** | 30 USD: 不成立（構造超過）。100〜150 USD: IC費・開発保守費ともに圧迫大 | 30 USD: 不成立。100〜150 USD: 最高額IC＋開発費で最も厳しい | 30 USD: 不成立。100〜150 USD: IC費は改善余地あるが独自ESC FW開発・品質保証費が重い | **30 USD: 現行フル仕様では不成立** [C06]。**100〜150 USD: 4候補中で最も現実的**（ただし全BOM・PCBA・5MCU書込/検査費の実見積未確認のため未証明） |
| **部品点数・量産/書込み負担** | IC個数は最少（5個）。初回書込1MCU。ただし8層高密度配線負担大 | IC個数最少（5個）。2コア書込・デバッグ複雑 | IC個数6個。初回書込2MCU（FC+ESC）。ESC独自FWの量産検証負担極大 | **IC個数9個＋外付安全/OCP部品増**。初回ブートローダ書込が **5MCU（FC1+ESC4）** 必要（量産治具・事前書込ICの検討要） |
| **初心者UX・拡張性・後方互換（O-15〜19）** | 独自FW依存で更新・復旧・トラブルシュートが困難。3FW切替時の挙動差大 | 2コア管理が初心者・開発者双方の大きな障壁 | DShot境界でFC側UXは良好だが、ESC側設定ツール・保守が独自化 | **最高**: 標準Configurator（QGC/Mission Planner/Betaflight/AM32 Web Configurator）＋USBパススルーで専門知識・AI不要の運用に最も近い [S07]。主力改版時もDShot契約で後方互換を保ちやすい |
| **検証負担（G1〜G8）** | **最大**（G1/G2/G3で4ESC×3FWの実時間・脱調・ノイズ検証を全自前） | **最大**（G1〜G3に加え2コア同期・ブート障害検証） | **大**（G2で独自4in1 ESC FWの全機体・全eRPM検証が必須） | **最小〜中**（G2の転流実績はAM32資産を活用可。**代わりにG8の `GVDD`遮断・ハードOCP故障注入とG6の5MCUノイズ/EMI検証が重点**） |

## 4. 主要主張と根拠
| Claim ID | 主張 | 種別 | Source ID・計算/条件 | 反証・制限 |
|---|---|---|---|---|
| C01 | 候補Aの旧v0.3割当では、H743のADC3基（各1 Regular `EXTSEL` / 1 Injected `JEXTSEL`）に対し、TIM1/8/3/4の4系統PWMに紐づくBEMF・電流計10chがADC3単独に集中しており、非同期4モーターの独立静穏窓サンプリングは成立しない | confirmed-source / calculated | [S01, S14]、`hardware/kicad_v0.3_review/ADC_DMA_resource_candidates_v0.3.csv` | 全4モーターを完全同期PWM（同一周波数・固定位相）に制約しADC1/2/3へ再配分すれば回避できる可能性はあるが、TIM3/4のブレーク欠如やPA9競合・CPU負荷課題は残る |
| C02 | 候補Aで小型5インチ高速機（2207 1950KV・6S・14極・25,000 RPM仮定）を4基直接転流すると、電気周波数約2,917 Hz・4基合計 **約70,000転流/s**（平均14.3 µs間隔）に達し、PX4/ArduPilot/BetaflightのFC処理と単一Cortex-M7上で同居させる実時間リスクが極めて高い | calculated | `evidence/.../calculations.md` §4。X500 v2中型機例（10,000 RPM仮定）でも4基計28,000転流/s（35.7 µs間隔） | 実際のCPU占有率と最悪割り込み遅延は実機・波形測定（G2/G3）なしでは確定できない（unverified） |
| C03 | 差分IC本体フットプリント合計は、A/B（720 mm²）に対し、D（`H743VIT6` 196 + `G071G8U6`×4 64 + `DRV8300DRGER`×4 64 = **324 mm²**）の方が **55.0%小さい** | calculated | [S01, S02, S03, S08, S09, S10]、`evidence/.../calculations.md` §1 | パッド拡張・デカップリングコンデンサ・Dに必要な外付`GVDD`遮断スイッチ/過電流コンパレータ・配線の実専有面積は未計測（正式PCB配置要） |
| C04 | 差分ICの1kU参考単価合計は、A（$18.46〜27.04）・B（$19.96〜29.24）に対し、D（$13.90〜18.50：`DRV8300D`構成）の方が安価〜同等レンジにある | calculated | [S01, S02, S03, S08, S09, S10, S16]、`evidence/.../calculations.md` §2 | 価格は2026-12-23検索時点のTI.com 1kUおよび主要流通参考レンジの混在であり、同一時点・同一条件の正式見積ではない。100枚価格は `unknown`。Dの外付OCP/安全部品費・5MCU書込費は別途加算が必要 |
| C05 | X500 v2の20A級（O-08）で、仮に1基20A連続・4基同時（高温時 $R_{DS(\text{on})}=4\text{ m}\Omega$ 仮定）とするとMOSFET導通損だけで4基計 **12.8 W** となる一方、X500 v2の4S 5000mAh・18分ホバリング平均（1基約3.3A）では **0.36 W** 程度であり、20Aの測定条件（連続/ピーク・気流）の定義が設計成立を左右する | calculated | [S12]、`evidence/.../calculations.md` §5 | スイッチング損・ゲート駆動損・PCB銅損・シャント損・実選MOSFETの特性および実機温度測定は未実施（G5で検証必須） |
| C06 | O-13の **30 USD 販売目標**は、製造原価率を直販上限寄りの60%（上限$18.00）と仮定しても、差分IC（$13.90〜29.24）＋充電3IC（約$5.60〜6.21）だけで超過するため、現行フル統合仕様のまま100/1000枚規模での達成は不成立。100〜150 USD帯が現実的な検討範囲 | calculated | [S15, S16]、`evidence/.../calculations.md` §3 | 10万枚超の長期量産契約価格や、6S充電/冗長IMU等を省いた将来派生製品（O-19/20）はこの算術の対象外。100〜150 USD帯も全BOM・PCBA・検査・歩留まり未確認のため達成未証明 |
| C07 | PX4・ArduPilot・Betaflight のいずれも、`STM32H743`（100ピン含む）＋ DShot/BDShot を上流で標準サポートする一方、`STM32H747/H745` の M7+M4 デュアルコアを実運用する公式上流ターゲットは存在しない | confirmed-source | [S04, S05, S06] | 将来の上流変更や独自フォークでの実装可能性を否定するものではないが、O-03（既存技術最大活用）および保守性で大きく劣る |
| C08 | `STM32H743IIT6` と `STM32H747IIT6` は同じLQFP176パッケージでも、内蔵SMPS電源ピンやMIPI-DSI関連ピンの有無が異なり無条件のピン互換ではない | confirmed-source | [S01, S02, S13] | 共通PCBで両者を差し替える設計は不可（旧基本設計書§1とも整合） |
| C09 | `DRV8300D` には専用 `ENABLE/SHUTDOWN` ピンがないが、`GVDD` 供給がUVLO閾値を下回ると内蔵 `GVDDUV` 保護が全ハイサイド/ローサイド出力（`GHx`/`GLx`）を強制LOWにする | confirmed-source | [S09] | 候補Dで `SAF-001/003`・`CHG-004` を満たすには、`GVDD` 遮断スイッチの応答時間（<40 µs目標等）、コンデンサ放電経路、単一故障耐性を独立に回路設計・故障注入試験（G8）する必要がある |
| C10 | 転流内蔵オールインワンBLDCドライバ（例：TI `MCF8316A`）は最大 8Aピーク / 35V であり、20A級（O-08）および6S過渡耐圧を満たせない | confirmed-source | [S11] | 60V/20A級以上の転流内蔵ワンチップ品が将来または別メーカーで見つかれば再評価の余地あり（現時点の調査では不適合） |

## 5. 計算・再現方法・検証
- **計算・式の保存先**: [calculations.md](../evidence/Antigravity__Gemini__2026-12-23-r01/calculations.md)（相対パス: `docs/research/agent_studies/R-001/evidence/Antigravity__Gemini__2026-12-23-r01/calculations.md`）
- **計算内容**:
  1. 候補 A〜D の差分IC本体面積（mm²）の合算と削減率。
  2. 候補 A〜D の差分IC 1kU参考単価レンジ（USD）と充電系3IC参考単価（TI 1kU）の合算。
  3. O-13 販売価格（30 / 100 / 150 USD）に対する仮想製造原価率（40% / 50% / 60%）からの許容製造原価と残余予算の逆算。
  4. 6ステップBLDC転流レート（中型機10,000 RPM仮定 vs 小型機25,000 RPM仮定、14極）の算術計算。
  5. 20A連続×4基 vs ホバリング平均（X500 v2 4S 5000mAh・18分）のMOSFET導通損比較。
- **検証の実行状況**:
  - 実行済み: リポジトリ内基準文書の読取、`git diff --stat e5b9ea4..HEAD` による基準差分確認、外部一次資料・流通情報のWeb検索（2026-12-23）、手計算/検算。
  - 未実行: `python scripts/validate_repository.py`（本Windows環境の `python.exe`/`py.exe` がアクセス権限エラーで起動不可のため未実行）、ファームウェアのクロスビルド、CubeMX `.ioc` 生成、KiCad ERC/DRC、実機オシロ/熱/故障注入試験。
  - **記載値と実測値の区別**: 本報告の数値はすべて「一次資料・流通サイトの記載値」または「明示した仮定に基づく机上計算値」であり、実測値は0件。

## 6. 出典台帳
| Source ID | 発行者・資料名 | URL / repo+commit | 版・公開日（不明ならunknown）/ 閲覧日 | ページ・節・行・表 | 支持するClaim |
|---|---|---|---|---|---|
| S01 | STMicroelectronics `STM32H743xI/G` Datasheet (`DS12110`) & 流通（DigiKey/Mouser/LCSC） | https://www.st.com/resource/en/datasheet/stm32h743xi.pdf / 流通検索 | DS12110（版詳細はPDF直接未閲覧のためWeb要約準拠）/ 閲覧 2026-12-23 | Features, Package (LQFP176 24x24mm, LQFP100 14x14mm), 1kU参考単価 | C01, C03, C04, C08 |
| S02 | STMicroelectronics `STM32H747xI/G` Datasheet (`DS12930`) & `RM0399` & 流通 | https://www.st.com/resource/en/datasheet/stm32h747xi.pdf / https://www.st.com/resource/en/reference_manual/rm0399-stm32h745755-and-stm32h747757-advanced-armbased-32bit-mcus-stmicroelectronics.pdf | unknown / 閲覧 2026-12-23 | Dual-core M7 480MHz + M4 240MHz, 2MB Flash, 1MB RAM, LQFP176 / LQFP144, 参考単価 | C03, C04, C08 |
| S03 | STMicroelectronics `STM32G474xx` / `STM32G071x8/xB` Datasheet & 流通 | https://www.st.com/en/microcontrollers-microprocessors/stm32g474re.html / https://www.st.com/en/microcontrollers-microprocessors/stm32g071g8.html | unknown / 閲覧 2026-12-23 | G474RE (170MHz, 512KB/128KB, 5ADC, 7COMP, LQFP64 10x10mm), G071G8U6 (64MHz, 64KB/36KB, 2COMP, UFQFPN28 4x4mm), 参考単価 | C03, C04 |
| S04 | ArduPilot / PX4 / Betaflight DShot & Bidirectional DShot 公式ドキュメント | https://ardupilot.org/dev/docs/porting.html / https://docs.px4.io/main/en/esc/esc_protocols / https://betaflight.com/docs/development/API/Dshot | rolling docs / 閲覧 2026-12-23 | DShot / Bidirectional DShot, SRAM4 non-cached DMA (ChibiOS), `drivers/dshot` (PX4), `BIDIR_DSHOT` (Betaflight) | C07 |
| S05 | 上流ボード定義（ArduPilot `MatekH743` `hwdef.dat` / Betaflight `MATEKH743` `config.h` / PX4 `px4_fmu-v6c`） | https://github.com/ArduPilot/ardupilot (`libraries/AP_HAL_ChibiOS/hwdef/MatekH743/`) / https://github.com/betaflight/config / https://github.com/PX4/PX4-Autopilot (`boards/px4/fmu-v6c`) | rolling / commit未固定（Web検索確認）/ 閲覧 2026-12-23 | `STM32H743` ターゲット定義、ピン・タイマー・IMU・DShot構成 | C07 |
| S06 | PX4 / ArduPilot / Betaflight STM32H747/H745 デュアルコア対応調査 | https://docs.px4.io/main/en/hardware/porting_guide / https://ardupilot.org/dev/docs/porting.html / https://betaflight.com/ | rolling / 閲覧 2026-12-23 | 上流でM7+M4 AMPを実運用する標準量産ターゲット不在の確認 | C07 |
| S07 | AM32 Open Source ESC Firmware & オープンソース4-in-1参照設計 | https://github.com/am32-firmware/AM32 / https://github.com/AlkaMotors/AM32-MultiRotor-ESC-firmware / https://github.com/Jun-copter/FATALIS-4-in-1-ESC | rolling（タグ未固定）/ 閲覧 2026-12-23 | STM32G071 / AT32F421対応、GPL-3.0、DShot/BDShot/KISS Telemetry、Betaflight Passthrough、4x G071 + FD6288Q 4-in-1回路構成 | C03, C04, C07 |
| S08 | Texas Instruments `DRV8323H` 製品ページ・流通 | https://www.ti.com/product/DRV8323 | unknown / 閲覧 2026-12-23 | 6–60V, 1A/2A, 40-WQFN (6x6mm), TI 1kU ~$1.49 / 流通参考 $1.99–5.07 | C03, C04 |
| S09 | Texas Instruments `DRV8300` (`DRV8300DRGER` / `DRV8300DPWR`) 製品ページ・データシート要約 | https://www.ti.com/product/DRV8300 | unknown / 閲覧 2026-12-23 | 100V, 750mA/1.5A, 24-VQFN (4x4mm) / 20-TSSOP, 専用ENピンなし、GVDD UVLO (`GVDDUV`) で全出力LOW、TI 1kU ~$0.30–0.50 | C03, C04, C09 |
| S10 | Fortior Tech `FD6288Q` 流通仕様（LCSC / JLCPCB） | https://www.lcsc.com/ (FD6288Q検索) | unknown / 閲覧 2026-12-23 | 250V浮遊耐圧, 1.5A/1.8A, QFN-24 (4x4mm), LCSC参考 $1.15 (1k+) / $2.56 (1u) | C03, C04 |
| S11 | Texas Instruments `MCF8316A` 製品ページ・流通 | https://www.ti.com/product/MCF8316A | unknown / 閲覧 2026-12-23 | 4.5–35V, 最大 **8A peak**, 40-VQFN (7x5mm), 参考 $2.73–4.95 | C10 |
| S12 | Holybro `X500 V2` 製品仕様 | https://docs.holybro.com/drone-development-kit/px4-development-kit-x500v2 | unknown / 閲覧 2026-12-23 | 2216 KV920、BLHeli_S 20A ESC×4、1045プロペラ、4S 2000–5000mAh、500mmホイールベース、610g、ホバリング約18分（4S 5000mAh） | C05 |
| S13 | STMicroelectronics `AN4938` (Getting started with STM32H74xI/G hardware development) | https://www.st.com/resource/en/application_note/an4938-getting-started-with-stm32h74xi-g-and-stm32h75xi-g-mcu-hardware-development-stmicroelectronics.pdf | unknown / 閲覧 2026-12-23 | LQFP176でのH743（SMPSなし・LDO）とH747（SMPS/MIPI-DSI差異）の電源・ピン非互換 | C08 |
| S14 | STMicroelectronics `RM0433` (STM32H742/743/753/750 Reference Manual) | https://www.st.com/resource/en/reference_manual/rm0433-stm32h742-stm32h743-753-and-stm32h750-value-line-advanced-armbased-32bit-mcus-stmicroelectronics.pdf | unknown / 閲覧 2026-12-23 | ADC1/2/3独立トリガー（`ADC_CFGR.EXTSEL[4:0]`, `ADC_JSQR.JEXTSEL[4:0]`）、`TIM1/8` `BDTR/BRK` と `TIM3/4` の機能差、DMAMUX | C01 |
| S15 | リポジトリ基準文書（`e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72`） | `docs/OWNER_DECISIONS.md`, `docs/REQUIREMENTS_CURRENT.md`, `docs/COST_TARGET_STRATEGY.md`, `docs/DroneCore_Universal_電子基板ハードウェア基本設計書_v0.1.md`, `hardware/kicad_v0.3_review/ADC_DMA_resource_candidates_v0.3.csv` | commit `e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72` / 閲覧 2026-12-23 | O-01〜21、旧BOM集計、v0.3 ADC/DMA HOLD状態 | C01, C06 |
| S16 | Texas Instruments `TPS25730A`, `BQ25756E`, `BQ76942` 製品ページ（1kU参考単価） | https://www.ti.com/product/TPS25730A / https://www.ti.com/product/BQ25756E / https://www.ti.com/product/BQ76942 | unknown / 閲覧 2026-12-23 | TI 1kU参考: TPS25730A ~$0.219, BQ25756E ~$3.09, BQ76942 ~$2.29–2.90 | C04, C06 |

## 7. 未決・反対案・次の検証
- **反対案（候補 A または C を成立させる条件）**：
  - **候補 A を選ぶ正当化条件**: オーナーが「3FW対応（O-07）をPX4単独等へ縮小し、かつ小型高eRPM機を対象外（中型低eRPM機のみ）に限定し、独自ESCファームウェアの開発・長期保守コストを許容する」と判断し、さらに G1/G2/G3 で同期PWM＋ADC1/2/3再配置による実機オシロ波形・最悪遅延を合格させた場合のみ。
  - **候補 C を選ぶ正当化条件**: 4個のESC MCUの初回書込み工数やAM32（GPL-3.0）のライセンス制約をどうしても避けたく、かつ `STM32G474VE`（100pin等）上で4基独立転流を実現する独自オープンソースESCファームウェアの開発期間・検証投資をオーナーが明示承認した場合のみ。
- **反証可能な次の検証（G1以降へ接続）**：
  1. **候補 D の安全遮断・過電流保護の机上設計と故障注入計画（G8先行）**: `DRV8300DRGER` の `GVDD` ライン遮断スイッチ＋放電回路で `<40 µs` 以内に全 `GHx/GLx` がLOWへ落ちることをSPICEシミュレーションおよび評価基板で検証。あわせて外部総電流／個別電流OCPラッチの応答速度と追加BOM・面積を算出し、DRV8323H構成と公平比較する。
  2. **100ピン `STM32H743VIT6` の3FW共通ピン契約作成（G1）**: PX4 (`px4_fmu-v6c`)・ArduPilot (`MatekH743`)・Betaflight (`MATEKH743`) の3者で、DShot4本＋IMU×2 (SPI1/2)＋気圧計/BMS/PD (I2C)＋ESP32-C5 UART＋GNSS＋RC＋FDCAN＋USB-C＋ログ(SPI/SDMMC)が **AF・DMA・SRAM4非キャッシュ・TIM衝突ゼロ** で収まる共通ピン表と CubeMX `.ioc` を作成する。
  3. **20A級の定格定義と熱試算（O-08 / G5）**: オーナーと「20A連続（気流あり/なし）・ピーク電流・持続時間・対応セル数（4S主軸か6S同時20Aか）」を合意し、60V MOSFET選定・PCB銅厚（2oz/3oz）・長方形外形候補の熱・重量・コストを算定する。
  4. **AM32 ライセンス・書込み工程確認（O-09 / 量産性）**: `am32-firmware/AM32` の固定タグ・ライセンス全文を取得し、GPL-3.0 準拠での出荷条件および 5MCU（FC1+ESC4）の一括書込み治具コストを評価する。
  5. **同一時点・同一条件の100/1000枚見積による全BOM比較**: 候補D（`DRV8300D`+安全外付）と候補A/Cで、受動部品・安全回路・PCBA・書込み検査まで含めた全原価と100〜150 USD販売時の採算性を検証する。
- **他役（調整役・別モデル・レビュー役）への具体的質問**：
  1. 候補 D の `DRV8300D`（`nSLEEP`なし・CSAなし）に対し、安全遮断と過電流保護をすべて外付けした場合の**追加部品点数・実装面積・原価**は、`DRV8323H`×4 を使う構成と比べて本当に優位を保てるか？
  2. `STM32G071` ×4 の代わりに、より安価な `AT32F421` ×4 等を検討する場合、供給安定性・英語一次資料・長期的入手性（NFR-006）およびAM32上流保守性のトレードオフはどうか？
  3. `STM32H743VIT6`（100ピン、約82 I/O）で、DCU必須の全周辺機能（ESP32-C5、冗長IMU×2、気圧計、PD/充電/BMS I2C、独立安全ステータス/割込、GNSS、RC、FDCAN、拡張UART、USB、ログ、SWD、DShot×4）が本当に不足なく収まるか（144ピン `ZIT6` が必要になる境界条件は何か）？

## 8. 引き継ぎ
- **本作業ブランチで追加したファイル（既存ファイル・manifest・比較台帳は未変更）**：
  - `docs/research/agent_studies/R-001/reports/Antigravity__Gemini__2026-12-23-r01.md`
  - `docs/research/agent_studies/R-001/evidence/Antigravity__Gemini__2026-12-23-r01/calculations.md`
- **実行した検証と結果**：
  - `git diff --stat e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72..HEAD` により基準コミット以降の主要仕様変更がないことを確認。
  - 外部一次資料・流通情報のWeb検索と差分算術の検算を実施。
- **未実施**：
  - ローカル `python scripts/validate_repository.py`（実行環境の `python.exe`/`py.exe` アクセス権限エラーのため未実行）。
  - 調整役による `main` 取り込み、`project/research_intake.json` / `project/artifact_manifest.json` / `COMPARISON.md` の更新（運用規則に従い提出役は未編集）。
  - 実ビルド、CubeMX、KiCad ERC/DRC、実機・安全試験。
- **次工程**：
  - 調整役が本報告と他モデル報告（ChatGPT、および別ブランチのKimi報告等）を `COMPARISON.md` で照合し、不一致点（特に `ESC-002 SHOULD` 緩和の是非、D構成の安全外付コスト、100ピンH743のI/O余裕）を整理した上で、オーナーへ主要アーキテクチャ選定レビューを提示する。
- **注意**: 本報告は人間による独立ゼロベース再設計（O-06）のための机上比較資料であり、技術採用・製造・通電・飛行の承認ではない。製造・通電・飛行は **HOLD** を維持する。
