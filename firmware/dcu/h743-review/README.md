# DCU STM32H743 board / resource ownership audit

**REVIEW ONLY。製造・通電・飛行はHOLD。G1〜G8は未合格。**

2026-12-23。既存v0.3ピン候補とPX4 v1.16.0／固定NuttX、ST DS12110 Rev 11／RM0433 Rev 9を照合した、レビュー用の共通ボード定義と所有権表である。ビルド可能なPX4ボード追加、回路採用、実時間成立、安全合格を意味しない。旧CSVと旧要件書は変更していない。

## 成果物

| ファイル | 内容 |
|---|---|
| `board_definition.json` | STM32H743IIT6／LQFP176、12 PWM、18 ADC、バス、安全契約、8競合、未割当状態。`buildable=false` |
| `gpio_ownership.csv` | 103使用I/Oのpad／AFまたはADC機能／所有者候補／IRQ候補／安全・リセット要求／必要証拠 |
| `resource_ownership.csv` | ADC／TIM／DMA要求・ストリーム／IRQの127行。各資源のconsumer、trigger/request、owner候補、状態、競合、根拠 |
| `source_inventory.csv` | 固定commit、ST資料版・SHA-256・ページ、旧表、参照範囲と限界 |
| `scripts/test_dcu_resource_audit.py` | 103 I/O、39 AF、12 PWM、18 ADC、安全28信号、DMA/IRQ未割当、TIM8競合等の自動検査 |

103は旧表のI/O型使用候補で、電源/専用34、予備37とは別。NRST／BOOT0はI/O集計から除外し、`board_definition.json`の`fixed_non_io_functions`に記録した。`gpio_ownership.csv`という名前だが、一般GPIOだけでなくアナログ、AF、クロック、デバッグを含む使用I/O台帳である。

## 確認できたこと

- 固定NuttXには`CONFIG_ARCH_CHIP_STM32H743II`があり、2 MiB Flash、LQFP176／UFBGA176を明示する。FMUv6Cの`STM32H743VI`設定をそのまま使わない。
- 12 PWMのAFはM1=TIM1、M2=TIM8、M3=TIM3、M4=TIM4の各CH1〜3。現行M1_PWM_BはPE11／TIM1_CH2である。
- 18 ADCの端子機能はDS12110 Table 9と固定NuttX pinmapで一致した。PA0／PA1はADC1_INP16／ADC1_INP17であり、旧候補表のADC1/ADC2という幅広い記載を本監査へは持ち込まない。
- RM0433 Table 212/213にはTIM1／TIM3／TIM4／TIM8からADC regular／injectedへのトリガー候補がある。ただし選択、ブランキング後の位置、逐次変換時間、4モーター同時スケジュールは未決である。
- DMAMUX要求IDは固定NuttXとRM0433 Table 124で一致した。TIM3=23〜28、TIM4=29〜32、TIM1=11〜17、TIM8=47〜53、ADC1/2=9/10、ADC3はDMAMUX1=115およびDMAMUX2=17である。
- NuttXのIRQ番号を監査表へ記録した。これは`STM32_IRQ_FIRST`以降の外部割込みオフセットであり、NVIC優先度や割込み遅延の実証ではない。

## 主要競合・未決事項

| ID | 監査結果 | 現在の扱い |
|---|---|---|
| C-01 | FMUv6CはHRTにTIM8/CH3を使い、DCU M2のTIM8_CH1〜3と競合 | 未解決。HRTを別資源へ移すかM2を再配置する。両立済みとしない |
| C-02 | ADC3-onlyが10入力あり、4タイムベースの変換・トリガー・DMAを調整する必要がある | ADC群、regular/injected、サンプリング位置、変換時間、最悪負荷を未検証 |
| C-03 | 旧PA0/PA1のADC1/ADC2記載は一次資料と一致しない | 新表はADC1のみ。旧表は保全して人間レビュー |
| C-04 | 旧要件書のM1_PWM_B=PA9とv0.3のPE11が異なる | 現行監査はPE11。PA9はUSB_FS_VBUS |
| C-05 | TIM3/TIM4はTIM1/TIM8のadvanced-control timerではない | 相補PWM・Break相当を仮定しない。外部独立停止をソフトウェアで代替しない |
| C-06 | DMA要求IDが分かってもDMA1/2/BDMA、RAM、D-Cacheは未割当 | 全ストリーム/チャネルを`UNASSIGNED`で保持 |
| C-07 | ADC12、TIM8、DMA、EXTI等には共有IRQがあり、優先度・遅延は未決 | ISR所有者、共有ベクター処理、最悪遅延の設計が必要 |
| C-08 | PA9とPG5のUSB VBUS役割は回路・USB仕様の確認が必要 | H-11を維持。代替扱いしない |

DMA要求IDの存在はDMA割当完了ではない。全バスとESCを同時に動かした場合の帯域、優先度、アクセス可能メモリ、キャッシュ整合を別途設計する。PX4の標準PWM/DShot対応をDCUの6ステップ直接ESC制御の実装証拠としない。

## 安全上の境界

12 PWM、12 PHASE_EN、4 EN_REQのLOWは機能意図にすぎず、実測済みの安全状態ではない。4 FAULT_N、ARM_REQ、SAFETY_HEARTBEATについても、独立ハードウェアのラッチ・ゲート・window watchdogと、リセット/起動/故障時の電気試験が必要である。ファームウェアIRQやheartbeatだけを独立保護とみなさない。

## 再現手順

リポジトリルートで標準ライブラリのみの検査を実行する。

```sh
python3 firmware/dcu/h743-review/scripts/test_dcu_resource_audit.py
python3 scripts/validate_repository.py
```

一次資料は`source_inventory.csv`のURL・版・SHA-256・PDFページで再取得・照合する。PDF自体はリポジトリへ格納していない。固定PX4/NuttXの`cp11/...`パスはDOROONワークスペースからの相対パス、その他のローカル`locator`は本リポジトリからの相対パスである。

ST資料の再取得例:

```sh
curl -fL 'https://www.st.com/resource/en/datasheet/stm32h743ii.pdf' -o STM32H743II.pdf
curl -fL 'https://www.st.com/resource/en/reference_manual/rm0433-stm32h742-stm32h743753-and-stm32h750-value-line-advanced-armbased-32bit-mcus-stmicroelectronics.pdf' -o RM0433.pdf
shasum -a 256 STM32H743II.pdf RM0433.pdf
```

## 次の設計作業

1. TIM8/HRT競合を解消し、HRTを含む全タイマー所有権を再検査する。
2. ADC群・regular/injected・トリガー・サンプリング位置を選び、クロックとアナログ入力条件から最悪変換時間を計算する。
3. DMAストリーム、RAM領域、D-Cache、IRQ所有者と優先度を割り当て、同時負荷の評価条件を保存する。
4. CubeMX等の再現可能な設定を保存し、独自ESCドライバーと独立安全回路を人間レビューする。
5. その後もDCUビルド、SITL、実機、電気、安全は別ゲートであり、本静的監査の合格を転用しない。
