# ChatGPT（GPT-6.2）調査まとめ — CP-06 既存FC/ESCファームウェア再利用 r01
2026-12-16 JST / design baseline 720f23fc4a3a1001b19ae31033d3e6504ef06f3a / status: partial
role: followup, ChatGPT自身の先行調査。R-001独立報告数に加えない。モデルGPT-6.2（実行環境）、thinking effort unknown。GitHubの固定refファイル取得・公開Web検索・机上比較のみ。29件の取得済みファイルを[上流参照台帳](../../design_data/cp06_upstream_source_inventory_v0.1.csv)に保存。版は参照版であり最新版・推奨出荷版の主張ではない。
対象: FC-001/005、ESC-001/002、SNS、NET、NFR-005、O-03/07/09/19/21、G1/G3。[現行要求](../REQUIREMENTS_CURRENT.md)、[公開方針](../OPEN_SOURCE_POLICY.md)、[CP-05](ChatGPT_GPT-6.2_CP-05_MCU_RESOURCES_2026-12-16.md)を維持。一枚PCB上の4ESC、3FW個別起動、独立保護、20A級目標、拡張性を変更しない。回路、上流ソース変更、採用、実機、製造・通電・飛行は非対象。

## 1. 結論
- 3FWすべてにH743向け既存ボード例とDShot出力経路がある。既存ESC境界に寄せるC/Dは上流との互換・保守の点で有力な比較仮説。ただしDCUの成立、全機能の等価性、既存FW無変更バイナリの使用は未証明。
- PX4 FMUv6Cでは高精度時刻基盤にTIM8を指定する。旧DCUでは同じTIM8がESC局所処理候補であるため、既存ボード定義を単純流用できない具体例を確認。ArduPilot/Betaflightにもタイマー/DMA等の既存割当がある。
- Flashの公称2MiBは全部がアプリケーション用ではない。固定リンカー・予約設定を取得したが、実バイナリ/実行時RAMの使用量は未取得。H747で余裕が増える証明はない。
- ICM-42688-Pは3FWの参照ボードに採用・有効化例が確認できる。CP-04の廉価ICM-42670-Pを同等品として置換できる根拠は未取得。気圧計・ログ媒体の既存例はFW間で異なる。
- AM32 v2.22のG071対応とDShot等を固定ファイルで確認。Bluejay v0.21.0も比較用候補。4モーターの共通MCU用FW、DCUの回路適合・安全・定格・更新復旧を示すものではない。
- 今回は採用を決めない。既存資産を活かし、各FWの更新で独自差分を繰り返し抱え込まない設計が望ましいという暫定仮説。

## 2. FC側の再利用根拠
| 項目 | PX4 v1.16.0 / FMUv6C | ArduPilot Copter-4.6.3 / Pixhawk6C | Betaflight 4.5.2 / MATEKH743 config 18e0321（組合せ未検証） |
|---|---|---|---|
| ボード定義 | default.px4board、board_config.h、SPI、NuttX config (P01–06) | hwdef.dat と ChibiOS HAL (A01–02) | config.h と mk/config.mk、MCU別make定義 (B01–04,B08–09) |
| 出力境界 | DShotドライバー・テレメトリ用ファイル (P07) | RCOutput DShot、DMA・双方向条件 (A02) | DShot、条件付きテレメトリ (B05) |
| IMU例 | ICM42688P、BMI055/088 (P01,P06) | ICM42688、BMI055 (A01) | ICM42605/42688P (B06,B08) |
| 気圧計例 | MS5611 (P01) | BMP388 (A01) | DPS310 (B08) |
| 記憶媒体例 | SDMMC2有効、RAMTRON設定、SPI flash宣言 (P04,P06) | SDMMC2、FRAM、RAMTRON (A01) | SDカード、Blackbox既定媒体SD (B08) |
| USB/通信 | USB device、MAVLink、UART DMA (P01,P04) | OTG、複数UART、IOMCU用USART6 (A01) | ボードconfigとMSP等の上流仕組み。DCUのIP通信・USB・拡張動作は未確認 |
| ライセンス入口 | BSD-3-Clause (P08) | GPL v3条文 (A03) | GPL v3条文 (B07) |
この表は選択したボードと取得ファイルの記載を比較する。FW全体の対応部品一覧ではない。PX4/ArduPilotのMAVLink系、BetaflightのMSP系を同等の位置・速度指令APIと扱わない。通信・外部指令・安全条件の違いは別途要件レビュー。充電/BMS/独立停止、Wi-Fi/BLE、ユーザー設定・ログ回収のDCU共通機能が既存ボードにあるとは仮定しない。

## 3. CP-05に戻す資源・メモリ根拠
PX4 P02のHRT_TIMERは8、HRT_TIMER_CHANNELは3。P03のI/OタイマーにもTIM1/4/5/17がある。旧DCU局所TIM1/8/3/4と機能の重複がある。P04ではADC1/3、DMA1/2、BDMA、SPI1/2 DMA、UART DMAを有効化。P02ではADC1にシステム計測、ADC3にハードウェア識別。旧DCUではADC3に10信号の候補があり、変換の所有権・同時利用の成立性が未検証。単にピンのAFが存在するだけでは解決しない。
A01は128KB Flash予約、IOMCU、タイマー出力、I2CのDMAを抑える理由を記載。A02にはDShotのDMAロック処理がある。B08はADC1/3とTIMUPのDMA optionを設定。これらは別基板の例でありDCUに同じ設定をコピーする指示ではない。
| 固定参照 | 公称/設定Flash | アプリ領域に関する取得根拠 | 実Flash使用量 / 実RAM余裕 |
|---|---|---|---|
| PX4 P05 | 2048 KiB相当 | linker FLASH 1920K、先頭128Kは対象領域外 | unknown / unknown |
| ArduPilot A01 | FLASH_SIZE_KB 2048 | FLASH_RESERVE_START_KB 128。差1920KBは名目上の残り、他の予約・配置未検証 | unknown / unknown |
| Betaflight B03–04 | 2048 KiB相当 | FLASH 128K、FLASH_CONFIG 128K、FLASH1 1792K。設定領域を除いた領域の算術和1920K、単一連続の空き領域ではない | unknown / unknown |
| AM32 E02 | G071ファミリー | リンカーの選択式のみ取得。個別ターゲット・bootloader予約・実サイズ未取得 | unknown / unknown |
Kはリンカー記載の単位。全領域をコードとして利用可能という意味ではない。P05は複数メモリバンクを記載、B04もITCM/DTCM/AXI/D2等の領域を区別。設定値CONFIG_RAM_SIZE等を総RAM使用量と誤認しない。各FWのELF/map、セクション、ヒープ/スタックのピーク、DMA到達性、ログ、デバッグ、アップデート余裕、CPU最悪負荷をCP-11で確認する必要。H747のM4用イメージや共有領域も別予算が必要。

## 4. ESC技術の比較
| 候補 | 取得した事実 | DCUに対する可能性・限界 |
|---|---|---|
| AM32 v2.22 / G071 | E01–06。G071向けmake定義、機種別target、DShot・双方向・既存設定ツールを記載、GPL v3条文 | 個別ESC方式Dの比較候補。回路・品番・bootloader・設定/更新・安全・実装条件の適合はunknown。4BLDC一個のMCU対応を確認していない |
| Bluejay v0.21.0 | J01。EFM8 BB21/BB51、DShotと双方向の記載 | 既存8-bit ESC技術を活かす別のD候補。価格・供給・電力・20A級・権利・回路適合は未確認。固定版ライセンスファイル取得失敗のため採用・コード取り込みは保留 |
| 独自共通ESC層 A/B/C | 設計仮説。3FWに既存モーター出力層がある | 共通化による部品数削減と保守差分を比較。4ESCのリアルタイム・故障分離・全FWの境界を未検証 |
既存公開ガイドではPX4・ArduPilot・BetaflightのDShot対応が確認できる。テレメトリ、状態情報、設定、更新、復旧、ESC機種別の対応は同等としない。DShotはFCとESC間の既存境界候補であり、直接三相駆動や安全機構の代替ではない。

## 5. A〜DのFW保守の比較仮説（採用なし）
| 案 | 上流からの変更範囲の候補 | 主な検証負担 |
|---|---|---|
| A 単一H743 | 各FWのボード・モーター出力層と局所処理の統合 | 3FWごとのリアルタイム資源・安全・更新時の差分 |
| B H745/H747 | 各FWのボード/起動、コア間境界、ESC側ソフト | メモリ共有、資源所有権、起動/復旧、共通故障、3FW差分 |
| C FC＋共通ESC用MCU | FCの標準出力層を活かす余地、別ESC用ソフト | 4系統共通ESCの成立、既存境界の実装・独立保護・更新 |
| D FC＋個別ESC | FCの標準出力層と既存ESCソフトを活かす余地 | 対象回路適合、複数イメージ、出荷設定・復旧・独立保護・総原価 |
A/Bを排除しない。C/Dの上流差分が小さくなるという仮説の反証条件は、共通機能/設定/安全/テレメトリを実現するために同等以上の上流改変が必要になる場合。Dの既存コード再利用が許容されない場合や部品/検査/保守費で不利な場合も再評価。

## 6. 権利・版の管理
取得したルートライセンスはP08/A03/B07/E06。個別ファイル・依存・設定ツール・bootloader・配布形態・商標を含む完全なSBOMではない。GPL派生コードを任意にBSD化せず、対応ソース等の配布義務を版ごとにレビュー。独立した共通仕様/ツールと派生実装の区別を検討する。別MCU化だけでライセンス上の独立性を保証しない。DCU自身のLICENSEやリポジトリ公開設定は未変更、人間判断待ち。
Betaflightは4.5.2の本体ファイル取得に成功し旧r01の未取得を一部解消。B02でconfig repoから別途取得しrevisionを記録する機構を確認。B08の18e0321との組合せを実ビルドしておらず、公式配布バイナリの同一ペアでもない。PX4/ArduPilotは.gitmodulesからNuttX/ChibiOSの依存先を確認したが、gitlinkの取得を試みツールエラーとなった。タグ/短縮refとblobを保全、全依存と完全commit固定は残件。

## 7. 出典・再現
全29件の取得済みファイルは[CSV](../../design_data/cp06_upstream_source_inventory_v0.1.csv)を参照。URLは https://github.com/{upstream_repository}/blob/{ref}/{path} で生成し、Git blob SHAを再確認する。参照タグは最新版ではない。
公開ガイドの補助根拠（2026-12-16のWeb検索結果、rollingと固定版を区別。全文取得はしていない）:
- https://docs.px4.io/v1.16/en/peripherals/dshot （v1.16の出力とテレメトリ）
- https://docs.ardupilot.org/copter/docs/common-dshot-escs.html （rolling、機種ごとの対応差）
- https://betaflight.com/docs/development/API/Dshot （rolling、双方向）
- https://betaflight.com/docs/development/API/Cloud-Build-API （4.5以降のconfig repo説明）
- https://betaflight.com/docs/development/manufacturer/creating-configuration （config方式）
- https://github.com/am32-firmware/AM32/releases （G071用リリース存在の検索結果、バイナリ未取得）
取得失敗: Betaflightの初期推測パス make/config.mk、make/mcu/STM32H7.mk、src/main/target/link/stm32_flash_h743.ld 等は404、正しいmk/とsrc/link/stm32_flash_h743_2m.ldを取得。PX4 ld.scriptは404、scripts/script.ldを取得。Bluejay LICENSE, LICENSE.md, LICENSE.txtは404（権利未確認）。PX4 NuttX/ArduPilot ChibiOS gitlinkはツールエラー。取得失敗を確認済みと記録しない。
実行は固定ref取得、主張照合、Flash領域の算術比較のみ。ソースの全解析、ビルド、実機、ファーム書込なし。元R-001の比較台帳はsingle_reportのまま。

## 8. 残件と再開
CP-06部分実施。次に固定依存・完全commit・ライセンス台帳、各上流のICM42670-P/BMP390等のドライバー対応・ログ媒体/USB/Wi-Fi/設定復旧、各FWの共通機能差分、AM32/Bluejayの対象回路と既存設定/更新環境を追加調査。CP-05の所有権・時間予算、CP-07電源・充電・保護、CP-11の非実機ビルド可否と連携。CP-07はCP-04の共通条件を参照し未確定を残したまま先行調査可能。製造・通電・飛行HOLD、G1〜G8未合格。人間独立再設計の資料。
