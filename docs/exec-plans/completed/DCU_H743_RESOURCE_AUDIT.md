# DCU H743 board definition and resource ownership audit

更新: 2026-12-23。状態: 監査成果物の作成・静的検証は完了。G1/G3などの設計合格、DMA/IRQ割当、実機検証は別。

## 目的・非対象

既存v0.3ピン表を変更せず、STM32H743IIT6／LQFP176の共通ボード定義候補とADC／TIM／DMA／IRQ／GPIO所有権監査表を作成する。固定PX4/NuttXとST一次資料を照合し、競合・未割当・必要証拠を機械検査可能にする。

非対象: 製造、通電、実機書込み、飛行、PX4へのビルド可能なボード追加、主要構成の採用確定、旧資料の上書き、G1〜G8/HOLDの変更、独立ハードウェア安全回路のソフトウェア代替。

## 対象要件・ゲート

FC-005、ESC-001/002/004、SAF-001〜008、G1。複数FW移植容易性の所有者判断O-07、人間による独立再設計O-06にも資する共通資料とする。G2/G3の実機証拠は取得しない。

## 根拠コミット・一次資料

- 作業開始時のDCU `main` / `origin/main`: `bbb20b533ad1fa5b3c0bb25ebd65933708e2b3ff`。
- PX4 v1.16.0: `6ea3539157ca358c70a515878b77077af7d4611d`。
- 固定NuttX: `886acbbdb4f061e5c0ce1a76afbcfa7cb7df9849`。
- 固定NuttX `Kconfig`: `ARCH_CHIP_STM32H743II`、2 MiB Flash、LQFP176/UFBGA176の定義。FMUv6Cの`STM32H743VI`設定は流用しない。
- 固定NuttX pinmap/DMAMUX/IRQヘッダー、FMUv6C `board_config.h`。
- ST DS12110 Rev 11（2026-01）、Table 9、PDF pp.65〜70。
- ST RM0433 Rev 9（2026-10-02）、§17.3 Table 124、§25.4.19 Tables 212/213、§38/§39。
- 既存v0.3ピン表、39 AF表、18 ADC候補表、ESC failsafe表、固定PX4 baseline証拠。

## 作業分割

1. 18 ADCの端子チャネル、12 PWMのAF、ADC外部トリガー、DMA要求番号、関連IRQを一次資料と固定ソースで照合。
2. 全103使用信号を含むGPIO表、ADC/TIM/DMA/IRQ表、ボード定義JSON、資料台帳を新規作成。
3. TIM8 HRT競合、PA0/PA1訂正、ADC3集中、旧M1_PWM_B差異、TIM3/TIM4能力、DMA/IRQ未割当を明示。
4. 自動検査を追加し、103信号・12 PWM・18 ADC・安全信号・競合・未割当の退行を検査。
5. manifest、索引、G1/複数FW計画、PROGRESSを更新し、専用検査と全体静的検査を実行。

## 変更対象

- `firmware/dcu/h743-review/` 新規: README、board definition、2種の所有権CSV、資料台帳、検査スクリプト。
- `docs/exec-plans/active/DCU_H743_RESOURCE_AUDIT.md` 本計画。
- `docs/exec-plans/active/G1_RESOURCE_ALLOCATION.md`、`MULTI_FIRMWARE_20A.md` の実施ログ。
- `docs/INDEX.md`、`scripts/README.md`、`PROGRESS.md`、`project/artifact_manifest.json`。

旧v0.3 CSV、既存PX4 baseline、要件、回路、BOM、検証ゲートは変更しない。

## 合格条件・検証手順

この作業単位の合格条件は、全103使用信号の一意な網羅、12 PWM/18 ADCの既存表との一致、一次資料IDと固定commitの記録、TIM8競合の明示、DMA/IRQ未割当の保持、専用検査と`python3 scripts/validate_repository.py`の成功である。設計の実時間成立、実機、電気/安全合格は含まない。

```sh
python3 firmware/dcu/h743-review/scripts/test_dcu_resource_audit.py
python3 scripts/validate_repository.py
```

## 進捗

- [x] 要件、既存表、固定PX4/NuttXの対象品番とFMUv6C HRTを確認。
- [x] DS12110 Rev 11とRM0433 Rev 9を取得し、ADC端子、ADCトリガー、DMAMUX要求番号を照合。
- [x] ボード定義と所有権表を作成。
- [x] 自動検査と記録を更新。
- [x] 全体検証と差分レビュー。

検証結果: 専用13件合格。`python3 scripts/validate_repository.py`は54件合格・ホスト工具不在の1件skip、manifest 117件で合格。表の整合性確認のみで、DCUビルド、CubeMX、実機、ERC/DRC、時間成立、安全承認は未実施。

## 発見・判断ログ

- M2のTIM8はFMUv6C `HRT_TIMER=8` / `HRT_TIMER_CHANNEL=3`と衝突する。参照設定をコピーせず、HRT移動またはM2再配置を未決の代替案として残す。
- PA0/PA1はDS12110と固定NuttXともADC1のみ。旧ADC候補表の`ADC1/ADC2`は本監査では採用しない。旧CSVは保全する。
- 旧要件書のM1_PWM_B=PA9と現行v0.3のPE11は異なる。現行表を監査基準とし、PA9はUSB_FS_VBUSとして保持する。
- DMAMUX1要求番号はTIM3 CH1〜4/UP/TRIG=23〜28、TIM4 CH1〜4/UP=29〜32。ADC3はDMAMUX1=115に加えDMAMUX2=17の定義もあるが、実ストリーム/チャネルは選択しない。
- 同一ADCのregular/injectedトリガー選択と逐次変換、ADC3への10入力集中は、4モーター同時制御の時間成立を別途証明する必要がある。
- DMA要求番号の存在はDMA割当完了を意味しない。メモリドメイン、バッファー配置、D-Cache、優先度、競合負荷を未検証とする。

## 残リスク

DMA/IRQの最終所有者と優先度、HRT代替、ADC変換時間とサンプリング位置、クロック、板ID、USB VID/PID、PX4独自ESCドライバー、独立ハードウェア停止、全バスの同時負荷は未決。本資料はビルド可能なPX4 portでも製造設計でもない。

## 再開・取消方法

再開は本計画の最初の未完項目と`PROGRESS.md`から行う。取消は今回新規の`firmware/dcu/h743-review/`と本計画、関連索引/ログ/manifest追記を一単位として差分レビューし、既存ファイルや他作業を破棄しない。旧資料の上書きは行っていない。
