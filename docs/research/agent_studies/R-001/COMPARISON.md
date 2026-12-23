# R-001 — 独立調査の統合比較（未承認）
基準SHA: `e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72` / 課題版: [TASK v0.1](TASK.md)（`289ac13d1fa5a42d2f2fec723abb2d28ed7fa920`） / 作成日: 2026-12-23 / 調整役: Antigravity（Gemini）
状態: review_ready

> **REVIEW ONLY — 技術採用・回路確定・製造・通電・飛行の承認ではない。** G1〜G8 はすべて `not_passed`、製造・通電・飛行は **HOLD** を維持する。調整役（Gemini）は自身の報告を特別扱いせず、全5サービス（7報告）を同一基準で照合する（[運用規則](../../MULTI_AGENT_WORKFLOW.md)）。

## 1. 提出記録
受領報告は計7件（5サービス・モデル、うち同一モデル追補2件）。自動検査（`scripts/research_audit.py`）上の `declared_independent_model_count` は **2**（`OpenAI / GPT-6.2` と `Anthropic / Claude Opus 5.5`）。これに加え、`Sakana Chat`（`independent` 申告だが `provider/model=unknown` のため自動計上外）、`Kimi / K3.1`（`specialist` / `disclosed_exposure`）、`Antigravity / Gemini`（`disclosed_exposure`）を比較対象として全件照合する。

| Report ID | パス・コミットSHA・blob SHA | サービス・モデル | 独立性・アクセス制限 | 状態 |
|---|---|---|---|---|
| R-001-GPT-6.2-r01 | [報告書](reports/ChatGPT__GPT-6.2__2026-12-15-r01.md) / commit `3e893ec6fd2ccdfc695abaac225613f5e6cad5af` / blob `d993114847f78a01d2bb3d789b22260cedb548f8` | ChatGPT / OpenAI / GPT-6.2 | `independent`（他モデル報告なし。旧設計・課題作成に関与済み）。Web・GitHub固定ref一部・DigiKeyキャッシュ価格。ビルド・実測なし | partial |
| R-001-GPT-6.2-r02 | [補足報告](reports/ChatGPT__GPT-6.2__2026-12-15-r02.md) / commit `a4e954b5f77ba84a7e4b220769d615f6ef25e5f3` / blob `dd032747a3b1353bdcb7f6e6f1513be3c384527e` | ChatGPT / OpenAI / GPT-6.2 | `followup` / `not_applicable`（r01を参照、独立数非加算）。パッケージ外形・1000枚仮定感度を追加 | partial |
| R-001-GPT-6.2-r03 | [根拠監査・訂正追補](reports/ChatGPT__GPT-6.2__2026-12-16-r03.md) / commit `8acdf17b7829a01e32449231073200f6deda909b` / blob `a7837441b3e3cf6843f44d789499a9dc372fcb6c` | ChatGPT / OpenAI / GPT-6.2 | `followup` / `not_applicable`（CP-01自己監査、独立数非加算） | partial |
| R-001-Kimi-K3.1-r01 | [報告書](reports/Kimi__K3.1__2026-12-16-r01.md) / commit `43129215078a228bbac6a772477035c04093bda9` / blob `1a214639db6027bcc92393c7fe04f053434d40dd` | Kimi / Moonshot AI / K3.1 | `specialist` / `disclosed_exposure`（共有会話・CP-04/07/08 r04を既読、R-001他報告・COMPARISONは未読）。ST PDF・固定ソースアーカイブ静的検査・Python算術。ビルド・価格・実測なし。注: メタデータの `task_document_commit` 欄に `TASK.md` blob SHA `951ca674...` を記載 | complete |
| R-001-Claude-Opus-5.5-r01 | [報告書](reports/Antigravity__Claude-Opus-5.5__2026-12-23-r01.md)（[根拠](evidence/Antigravity__Claude-Opus-5.5__2026-12-23-r01/calc_and_sources.md)） / commit `b966af5a8bfce36c34c2a20671d490eb40b5a48e` / blob `97d81d7d61685f56ea30070ada453475342ef293` | Antigravity / Anthropic / Claude Opus 5.5 | `independent`（隔離サブエージェント実行、他報告・PROGRESS・COMPARISON・他ブランチ未閲覧）。Web検索要約経由・PowerShell算術。PDF原文・上流ソース原文・ビルド・実測なし | partial |
| R-001-Gemini-r01 | [報告書](reports/Antigravity__Gemini__2026-12-23-r01.md)（[根拠](evidence/Antigravity__Gemini__2026-12-23-r01/calculations.md)） / commit `bcb0d6a2b414830b39cc15ad2cd3dc97e903c531` / blob `6aeec459bc10ae2c8f6cff31ccba1ea600cc7636` | Antigravity / Google / Gemini | `disclosed_exposure`（依頼前にPROGRESS/INDEX/CHATGPT_PARALLEL_WORK等を既読。R-001他報告本文・CP-*技術報告・Kimiブランチは未閲覧）。Web検索要約・机上算術。PDF原文・ビルド・実測なし | partial |
| R-001-SakanaChat-unknown-r01 | [報告書](reports/SakanaChat__unknown__2026-12-23-r01.md) / commit `a841079d1950472edf6ebb1b4a2185ee26d6cf39` / blob `80d63bc75bc9f97afedc4239ff0ae6a5b840e9f0` | Sakana Chat / unknown / unknown | `independent`（他報告・COMPARISON・PROGRESS・INDEX未閲覧。`provider/model` 不明のため自動計上外）。固定FWタグ・ST/TI/Silabsデータシート閲覧。RM0433/RM0399変換エラー未読、価格・ビルド・実測なし | partial |

## 2. 条件と必須要件の照合
- **基準整合**: 全5サービスが設計基準 `e5b9ea4dd79eb4d0d776e82dd9b0404eb9387f72` および `TASK v0.1` に準拠し、A〜C の必須比較と根拠付き D 候補の追加を実施した。必須要件（`SYS-001/002/003`、`FC-001/002`、`ESC-001/003/004`、`CHG-001〜005`、`NET-001/004`、`SAF-001〜008`）を無断変更した報告はない。
- **ESC-002（SHOULD: ESC用プログラマブルMCUゼロ）の扱い**: 全5報告とも `ESC-002` は `MUST` ではなく `SHOULD` であり、`O-03`（既存技術最大活用）および `O-07`（3FW対応・移植容易性）と安全性を犠牲にしないという基準を正しく維持した。C（+1 MCU）・D（+4 MCU）は `ESC-002` を満たさないため、採用には人間判断が必要であることも全報告で明示されている。
- **独立性・証拠の重み付けに関する注意**:
  - `Antigravity / Claude Opus 5.5` と `Antigravity / Gemini` は同一実行基盤（Antigravity + 同一Web検索ツール）で作成されており、検索要約への依存度も共通するため、両者の一致を完全に独立した二重検証と過大評価しない。
  - 一次資料の原文照合度では、`Kimi`（ST PDF + 4リポジトリ固定アーカイブのSHA-256・ツリー静的検査）と `Sakana Chat`（ST/TI/Silabs PDF + 3FW固定commit生ファイル参照）が最も直接的であり、`ChatGPT`（一部固定blob + DigiKeyキャッシュ）が続き、`Claude` / `Gemini` はWeb検索要約経由の数値が多い（次工程で原文照合が必要）。
  - 全5報告とも共通の一次資料（ST仕様、Holybro X500 v2ページ、3FW公式文書）を参照しているため、**多数決や一致数だけで技術成立を証明しない**。

## 3. 候補×評価軸の比較
全5報告を横並びで照合する。略記: GPT=ChatGPT(GPT-6.2 r01〜03), Kimi=Kimi(K3.1), Claude=Antigravity(Claude Opus 5.5), Gemini=Antigravity(Gemini), Sakana=Sakana Chat(unknown)。

| 論点 / 候補 | GPT (r01〜r03) | Kimi (K3.1) | Claude (Opus 5.5) | Gemini | Sakana Chat | 判定 |
|---|---|---|---|---|---|---|
| **総合順位・調査優先（未承認）** | **C/D 優先調査**（A/B排除せず） | **D をG1比較基準**、C 研究候補、A/B 保留 | **D 第一候補**、C 次点、A 研究枠、B 優先度低 | **D 最有力推奨**、C 次点、A/B 保留 | 採用・順位付けせず **全候補未確定**（各候補の反証条件を列挙） | **概ね一致（D/C重視、採用未確定）** |
| **候補 A（H743単一: FC+4ESC直接）** | 3FWモーター出力層への独自差分大。ADC3重複未解決 | 3FWそれぞれに独自直接駆動統合が必要で負担最大。20kHz枠 24k cycles/4基 | 3FW×転流移植が O-07 と衝突。6step+PWMで平均3,446 cycle/event、ジッタ懸念 | ADC3に4TIM混在（HOLD）、TIM3/4ブレークなし、PA9競合、小型機70k転流/s級 | 既存FWのDShotは転流機能ではない。3FW個別実装・計測が必須。保守・検証負担最大 | **一致（3FW保守・実時間リスク最大、未実証）** |
| **候補 B（H747/H745デュアルコア）** | Flash/RAM総量は増えず周辺も倍増しない。3FWのM4利用未確認 | PX4 H747/ArduPilot H757は存在するがM4分担なし。**BF 2025.12.4にH747/H757 target不在** | 3FWともM7単一扱い見込み。共有クロック/リセット/電源で故障分離弱 | 上流AMPターゲット不在、H743と非ピン互換（SMPS/DSI差）、最高額IC | 周辺・電源・クロック共有で独立安全にならない。固定3FWでM4分担定義なし | **一致（全5報告で優先度低・保留）** |
| **候補 C（FC MCU + 共通ESC MCU 1個）** | FC側標準境界の余地。G474REで4ESC処理は未実証、在庫0/上限表示 | G474REはAM32非対応、4ch独自FW・同時負荷・共通故障が課題 | DShot境界ならFC側小差分だが、4モーター既存OSS ESC FW不在 | 1チップ4基OSS FW不在、G474RE 64pin逼迫、ESC単一故障点 | **旧49信号+4DShot=53信号 > G474RE 52 GPIO** でそのままではピン不足（再設計要） | **一致（FC側良好だが4in1独自FWとピン/単一故障が壁）** |
| **候補 D（FC MCU + 独立ESC MCU×4）** | `H743` + `G071KBT6`×4（AM32比較基準）。書込・検査・更新負担要検証 | `H743` + `G071GB`×4（AM32 v2.22）。1基故障局所化、DCU target/bootloader新規要 | `H743` + `AT32F421`/`G071`×4（AM32）。追加部材約1.8〜2.0 USD、3FW最小差分 | `H743VIT6`(100p) + `G071G8U6`×4 + `DRV8300D`×4。IC面積最小(324mm²)・差分IC最安レンジ。**`GVDD`遮断＋外付OCP必須** | `H743` + `EFM8BB21`×4（`BLHeli_S` 8-bit）。3×3mm小型だが4MCU書込・保守・適合未検証 | **方向一致・実装方式分岐（AM32 G071/AT32 vs BLHeli_S EFM8）** |
| **3FW 参照固定版** | PX4 v1.16.0 / AP 4.6.3 / BF 4.5系(config `18e0321`) | PX4 v1.16.1 / AP 4.6.2 / BF 2025.12.4 / AM32 v2.22 | 固定commit未取得（検索要約: PX4 v1.16 BDShot等） | 固定commit未取得（検索要約: MatekH743/fmu-v6c等） | PX4 v1.18.0 / AP 4.7.3 / BF 2026.12.2 / BLHeli(ref未固定) | **条件違い（参照版が異なるが結論は整合）** |
| **独立安全（SAF-001〜008 / CHG-004）** | 全方式で外部独立保護必須。MCU数のみで証明不可 | 全候補未成立。FC独立の全ゲート遮断・FMEA必須 | 全候補共通で外部ハードラッチ必須（遮断点未設計） | Dで`DRV8300D`等を使う場合は`nSLEEP`/CSA不在のため`GVDD`遮断(UVLO)+外付OCPが必須 | 全候補でハードウェア境界の停止検証必須。飛行中の全停止リスクも区別 | **完全一致（全候補で外部ハード遮断が未設計・必須）** |
| **20A級（O-08 / ESC-005）** | X500 v2 20A×4・4S確認。連続/ピーク・熱不明 | 4×20A=80A（4S 1,184〜1,344W）は入力電流同時仮定の条件付き比較。定義OPEN | 同左（仮定5mΩで導通損16W/4基、主シャント3.2W）。定義未決 | 仮定4mΩで20A連続計12.8W vs ホバリング平均0.36W。測定条件定義が必須 | X500 v2資料に電流定義・熱条件なし。4×20Aを保証電流にしない | **完全一致（定義OPEN、熱・配電は全候補未検証）** |
| **面積・原価・O-13（100〜150 / 30 USD）** | r01: 176p固定でD面積増・MCU費3,860円。r02: **100p FC化でC(296)/D(392)がA(576)より小**。総原価unknown | 原価・面積・重量は全候補 `unknown`（数値化せず同日見積を要求） | 旧BOM 110〜255 USD（150円仮定）、H743単体約13.7 USD > 30 USD時許容12 USD → **30 USD全候補困難** | 100p H743+G071×4+DRV8300D×4で324mm²・$13.90〜18.50（1kU参考）。**30 USD不成立**、100〜150 USDが現実帯（未証明） | 本体面積のみ算術（176p 576, G474 100, EFM8×4 36mm²）。100/1000枚価格・総原価は `unknown` | **条件違い（30 USD困難・総原価unknownは一致）** |

## 4. 不一致・誤り・不足の台帳
| ID | 対立する主張・差異・不備 | 原因 / 影響 | 追加調査・担当 | 状態 |
|---|---|---|---|---|
| DISC-01 | **D候補のESC MCU・FWの分岐**: `STM32G071` + AM32（GPT/Kimi/Gemini） vs `AT32F421` + AM32（Claude） vs `EFM8BB21` + `BLHeli_S`（Sakana Chat） | 32-bit ARM（AM32: 開発活発・G071供給・比較的高価）と安価ARM（AT32F421: LCSC安価だが英語一次資料・長期供給要確認）と8-bit（EFM8BB21: 超小型3×3mmだがBLHeli_S系は機能・保守・BDShot適合確認要）のトレードオフ | CP-04/06残件: 供給・温度グレード・AM32/Bluejay固定版・GPL-3.0条件を同条件比較 | open |
| DISC-02 | **D構成のゲートドライバ選択と安全・原価の逆転リスク**: Geminiは `DRV8300D`×4 による面積・原価削減を指摘したが、`nSLEEP`/CSA/OCP不在のため外付 `GVDD` 遮断＋ハードOCP回路が必要。他報告は `DRV8323H` 共通仮定または未選定 | 外付安全・OCP部品を含めた場合に、`DRV8300D`+外付回路が `DRV8323H`×4 より本当に安く小さくなるか未確認 | 安全・ハード専門調査（CP-07/G8先行）: 両案の部品点数・面積・応答時間(<40µs)・単一故障耐性を同条件比較 | open |
| DISC-03 | **FC MCU パッケージ（100ピン `H743VIT6` vs 176ピン `H743IIT6`）の適合性**: GPT r01は176ピン固定でDを面積増と評価したが、GPT r02・GeminiはD/Cでの100ピンFC化によりAより面積減と評価 | 100ピン（約82 I/O）でDCUの標準機能（DShot×4、IMU×2、気圧計、PD/充電/BMS I2C、ESP32-C5、GNSS、RC、FDCAN、拡張UART、USB、ログ、SWD、安全監視）が全数収まるかが未証明（144ピン `ZIT6` が必要になる可能性） | G1資源割当（`firmware/dcu/h743-review/` 拡張・CP-05残件）: 100ピン/144ピン別の競合ゼロ割当表を作成 | open |
| DISC-04 | **C候補 `STM32G474RET6`（LQFP64・52 GPIO）のピン不足**: Sakana Chatが旧49信号+4DShot=53本で不足を算術指摘、Kimi/Geminiも逼迫を指摘 | Cを継続検討するなら、ゲートドライバ3PWM/1PWM化による信号削減または100ピン（`G474VE`等）への変更が前提になる | C反証設計（G1/CP-05）: 最小信号数でG474REに収まるか、100ピン化時のDとの差を比較 | open |
| DISC-05 | **参照FW版の不統一と `H747/H757` 対応の精度差**: 3FWの固定版が報告ごとに異なる（PX4 1.16.0/1.16.1/1.18.0、AP 4.6.2/4.6.3/4.7.3、BF 4.5/2025.12.4/2026.12.2）。またClaude/Geminiは検索要約のみで原文ソース未照合 | Kimiの固定版静的検査（BF 2025.12.4にH747/H757なし）は強い一次根拠だが、DCUの公式対象版を1セットに固定して全3FWビルド確認する必要がある | CP-06/11: PX4 v1.16.0基準ビルドに加え、ArduPilot・Betaflight・AM32の固定版とH743 DShot/BDShot DMAビルドを確認 | open |
| DISC-06 | **価格データの時点・通貨・範囲の非統一**: GPT（DigiKey JPキャッシュJPY）、Gemini（TI 1kU+流通USDレンジ）、Claude（DigiKey/LCSC検索要約）、Kimi/Sakana（`unknown`） | 部品価格順位や100〜150 USD達成の証明には使えない。一方、現行フル仕様で **30 USD販売が不成立見込み** である点は算術根拠（Claude/GeminiおよびCP-08 r01/02）が一致 | CP-08残件（RISK-09）: 同一時点・同一条件の100/1000枚正式見積と5MCU書込/検査費を含めた全BOM比較 | open |
| DISC-07 | **20A級（O-08）定格と熱・配電条件の未確定**: 全5報告で `unknown / OPEN` | 「20A連続×4（静止/気流）」か「ピーク20A（市販20A BLHeli_S相当）」かでMOSFET・銅厚・重量・外形が激変する | オーナー合意＋CP-07/G5: 測定点・連続/ピーク時間・気流・対応セル数（4S主軸か6S同時20Aか）を定義 | open |
| DISC-08 | **メタデータ・一次資料照合の形式差**: Kimiが `task_document_commit` 欄に `TASK.md` blob SHA（`951ca674...`）を記載し、Kimi・Sakana Chatがメタデータ値にバッククォートを使用。Sakana ChatはRM0433/0399取得失敗、Claude/GeminiはPDF原文未照合 | 原本不変のため報告本文は修正せず、`scripts/research_audit.py` でバッククォートを正規化吸収。技術主張の確定にはST DS/RM原文照合が必須 | 調整役（今回対応済み）＋G1工程でRM0433/DS12110原文の該当ページを固定照合 | partial |

## 5. 統合提案
**注意: 以下の提案は G1 以降の調査・設計検討の優先順位案であり、主要構成の採用承認・技術合格ではない。**

1. **第一比較基準候補（推奨検討軸）: 候補 D（同一1枚PCB上の FC用 `STM32H743` [100ピン/144ピン比較] ＋ 独立ESC MCU×4 [第一比較 `STM32G071`+AM32、対照 `AT32F421`/`EFM8BB21`] ＋ 内部 DShot/Bidirectional DShot 境界 ＋ 共通外部ハードウェア安全遮断）**
   - **根拠**: 5報告中4報告（GPT/Kimi/Claude/Gemini）が D（または C/D）を優先軸とし、全5報告で「3FWの標準ESC境界はDShot/PWMであり、FC直接転流（A/B）は3FW個別移植・実時間検証の負担が極めて大きい」点が一致した。D は既存技術最大活用（O-03）、3FW・フォーク移植容易性（O-07）、初心者向け設定ツール再利用（O-15）、単一ESC故障の局所化に最も整合する。
   - **残リスク・未解決**: `ESC-002 (SHOULD)` 非充足、5MCU（FC1+ESC4）の初回書込・検査工数、`DRV8300D` 等を使う場合の外部安全遮断・OCP回路の追加コスト/面積/応答性、AM32（GPL-3.0）配布条件、100ピンH743のI/O収容可否。
2. **次点・反証研究候補: 候補 C（FC用 H743 ＋ 共通ESC MCU 1個 [`STM32G474` 等]）**
   - **根拠**: DShot境界でFC側3FW差分を抑えつつESC MCUを1個にできるが、4基同時制御の既存OSS ESC FWがなく独自開発・保守負担と単一故障点が残る。また `G474RE`（64ピン）ではピン不足リスク（DISC-04）がある。
   - **逆転条件**: D の5MCU書込・検査・面積負担が許容外となり、かつ C で4モーター同時制御の既存資産または低コスト実装と独立安全が実証できた場合。
3. **保留候補: 候補 A（H743単一直接制御）・候補 B（H747/H745デュアルコア）**
   - **A 保留理由**: 3FWそれぞれへの独自センサーレス転流実装・保守と、ADC3基・TIM3/4ブレーク欠如・高eRPM割込負荷（G1/G2/G3）が最大の障壁。`ESC-002` を MUST に格上げする場合のみ再評価。
   - **B 保留理由**: 全5報告で最も優先度が低い。3FW上流にM7+M4 AMP実用ターゲットがなく（Betaflight固定版にはH747/H757 target不在）、同一シリコン共有資源による共通原因故障、H743との非ピン互換、高コストが重なる。

## 6. 人間判断・次の工程
以下について **オーナー（人間）の判断** を得た上で、承認内容のみを ADR および `CP-13`（統合設計計画）へ反映する：

1. **主要アーキテクチャ方針（`ESC-002` の扱い）**: `ESC-002`（ESC用プログラマブルMCUゼロ）を `SHOULD` のまま維持し、**候補 D（同一1枚PCB上の FC + 4独立ESC MCU、DShot境界）** を主力設計の第一基準候補として G1 以降の詳細検討（ピン表・安全回路・BOM見積）へ進めてよいか？（あるいは C/A を並行検証枠として残すか）
2. **20A級（O-08 / ESC-005）の定格定義**: 20A を「連続（気流あり/なし）」「ピーク（例: 10秒バースト）」「測定点（相電流 / ESC入力電流）」「対象セル数（4S主軸か6S同時20Aか）」のどの条件で設計目標とするか？
3. **販売価格目標（O-13）の段階分離**: 現行フル統合仕様の初期主力は **100〜150 USD帯** を目標とし、**30 USD帯** は将来の大規模量産または機能簡略化した用途別派生製品（O-19/20）の目標として切り分けてよいか？
4. **OSSライセンス方針（O-09）**: AM32（GPL-3.0）等の ESC ファームウェアを工場出荷時に書き込んで配布する前提で、ソース提供・再書込み手順の公開方針に問題がないか？

### 承認後に進む次の技術検証（G1〜G8 未合格・製造/通電/飛行 HOLD 維持）
- **G1 / CP-05**: 100ピン `STM32H743VIT6`（および144ピン `ZIT6`）で DCU 全機能＋DShot×4 が競合ゼロで収まるか、`firmware/dcu/h743-review/` の資源所有権監査を拡張検証。
- **G8 / CP-07**: 候補 D における外部ハードウェア安全遮断（`DRV8323H` `nSLEEP` 案 vs `DRV8300D` `GVDD` 遮断＋外部OCP案）の回路比較と故障注入計画。
- **CP-06 / CP-11**: 固定版 ArduPilot・Betaflight・AM32 の基準ビルド確認と、3FW共通の DShot/BDShot DMA 検証。
- **CP-08**: 5MCU書込・検査費・安全回路・20Aパワー段を含めた同一条件100/1000枚見積と 100〜150 USD 採算性の検証。
