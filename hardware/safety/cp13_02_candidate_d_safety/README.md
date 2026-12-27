# CP13-02 候補D ESC MCU・ゲートドライバ比較・独立ハードウェア安全遮断・2台DCU/派生境界レビュー

**REVIEW ONLY — 製造・通電・飛行は HOLD。G1〜G8 は未合格。実機試験・回路承認ではない。**

2026-12-26 / 根拠: [ADR-013](../../../docs/adr/ADR-013-architecture-d-x500-pricing-gpl.md)（O-22〜O-27）、[CP-13計画](../../../docs/exec-plans/active/CP13_CANDIDATE_D_INTEGRATED_DESIGN.md)（`CP13-02`）、[SAFETY.md](../../../docs/SAFETY.md)、[CP13-01資源レビュー](../../../firmware/dcu/h743-candidate-d-review/README.md)。

---

## 1. 主要結論（DISC-01 / DISC-02 / G8 / O-26 / O-27）

### 1.1 ESC MCU 比較（DISC-01 / O-25 GPL-3.0）
- **第一比較基準: `STM32G071G8U6` / `STM32G071GBU6`**（ST, Cortex-M0+ 64MHz, 64KB/128KB Flash, 36KB RAM, UFQFPN28 4×4mm = 64 mm²/4基, -40〜85/105/125°C, 高速コンパレータ2基, 128MHz TIM1）。
  - AM32（GPL-3.0）の主要上流ターゲットであり、FC（`STM32H743`）と同一STエコシステム・Tier-1供給網・SWD＋FC USBパススルー更新で量産・初心者体験（O-15）に最も整合する。
- **低価格・派生代替: `AT32F421K8U7-4`**（Artery, Cortex-M4 120MHz, 64KB Flash, 16KB RAM, QFN32 4×4mm, -40〜105°C, AM32対応）。LCSC単価は安いが欧米Tier-1流通と英語errata整備でSTに劣るため、将来の低価格派生（O-27）の対照候補とする。
- **超小型 1S/2S 派生参考: `EFM8BB21F16G-QFN20`**（Silicon Labs, 8-bit 8051, QFN20 3×3mm）。BLHeli_S/Bluejay 向けかつ独自C2書込みのため、主力AM32基準からは除外し将来の超小型派生参考とする。

### 1.2 ゲートドライバ比較と **DISC-02 の解決策: `TI DRV8329` の発見**
R-001 では「`DRV8323H`（高価・6×6mm大面積） vs `DRV8300D`（安価・4×4mmだが `nSLEEP`/OCP/CSA が無く外付安全回路が必要）」の二択が対立していた（DISC-02）。今回の一次資料確認により、**第三の有力候補 `TI DRV8329`** が両者の弱点を解消する最適解候補として浮上した：

| 候補 | 耐圧・駆動 | 4基面積 | TI 1kU参考 (×4) | 独立遮断 | 内蔵OCP / CSA | 位置づけ |
|---|---|---|---|---|---|---|
| **`TI DRV8329`** | 4.5–60V / 1A・2A | **80 mm²** (4×5mm) | **$5.42** ($1.355) | **専用 `DRVOFF` ピン（最大 2.2 µs）** | **`VDS_OCP` + `SEN_OCP` + 1×CSA + `nFAULT`** | **主力第一比較基準（推奨）** |
| `TI DRV8323H` | 6–60V / 1A・2A | 144 mm² (6×6mm) | $5.63 ($1.407) | `nSLEEP` | `VDS_OCP` + 3×CSA + `nFAULT` | 旧v0.3基準（6-stepには3×CSA過剰・面積1.8倍） |
| `TI DRV8300D` + 外付安全/OCP | 100V / 0.75A・1.5A | 64 mm² + 外付分 | $1.20 ($0.300) + 外付分 | なし（`GVDD` UVLO遮断＋放電回路が必要） | なし（外付コンパレータ/ラッチ必須） | 低価格・O-27派生候補（`<40 µs` 実証要） |

- **`DRV8329` の利点**: 既存の `<40 µs` 遮断目標に対して **専用 `DRVOFF` 遅延が最大 2.2 µs** と 18倍の余裕があり、外付 `GVDD` 遮断スイッチも外付OCPコンパレータも不要。さらに `DRV8323H` より **面積44%減かつ安価**、動作下限も **4.5 V**（2S〜10S対応）で将来の低電圧派生にも強い。
- ※TI FAQ にある通り、ESC MCU電源は `DRV8329` 内蔵 `AVDD` に依存させず、独立3.3Vレールから給電して `DRVOFF` 遮断中もESC MCUのテレメトリ/診断が生存する構成とする。

---

## 2. 独立ハードウェア安全遮断アーキテクチャ（SAF-001〜008 / CHG-004）

```text
  [ARM_REQ (ext pull-down)] ────────┐
  [HW Window WDT (SAFETY_HEARTBEAT)]├──► [Hardware AND / Latch: SAFE_PERMIT] ──► INVERT (pull-up) ──► DRVOFF (x4 DRV8329)
  [NOT HW_CHG_ACTIVE (PD/Charger)] ─┤             │                                                      (<= 2.2 us OFF)
  [EXT_INTERLOCK_OK (jumper-sel)] ──┤             └──► SAFETY_STATE_IN (PE15 EXTI15: FC readback)
  [USER_SAFE_OK (Safety Switch)] ───┘

  [x4 DRV8329 nFAULT (wired-OR)] ────────────────────► ESC_FAULT_OR_N (PC5 EXTI5: FC fault notification)
```

- **原則（`docs/SAFETY.md` 準拠）**:
  1. **FW単独に依存しない**: FCがフリーズしても独立ウィンドウWDTが `SAFE_PERMIT` を落とし、ハードウェアで `DRVOFF=HIGH`（全24 MOSFET OFF）へ移行する。
  2. **充電中駆動禁止（`CHG-004`）**: PD/充電回路の `HW_CHG_ACTIVE` がハードウェアで直接 `SAFE_PERMIT` を禁止する（FCのバグで解除不可）。
  3. **通信断の扱い（`NET-004`）**: RC/Wi-Fi断はハードウェア即時全停止に**接続しない**。機上FCのフェイルセーフ（RTH/自動着陸）に委ねる。

---

## 3. O-26 2台DCU運用のハードウェア要件（単体コスト最小化との両立）

- **通信・安全I/F（`CP13-01` 確保済み）**: `FDCAN2`（`PB12/13`）、`UART7`（`PE8/7`）、`EXT_INTERLOCK_OUT`（`PD10` オープンドレイン）、`EXT_INTERLOCK_IN`（`PD11` EXTI11）。
- **インターロック切替モード**:
  - 地上E-STOP連動（片方停止で両方停止）と、オクタコプター飛行中の分離モード（片系故障時に健全な4基を道連れにせず FC EXTI11 通知のみとする）をジャンパ／ソルダブリッジで選択可能にする。
  - 単体運用時は `EXT_INTERLOCK_IN` の弱プルアップにより未接続でも正常動作する。
- **電源逆流・衝突防止**:
  - 2台間ハーネスに `5V` や `VBAT` を直結しない（通信＋インターロック＋信号GNDのみ）。
  - 各基板の 5V/ロジック給電経路に理想ダイオードOR回路（`LM74700-Q1` / `TPS2121` 級）および USB VBUS 逆流防止を設け、片系短絡時に他系ロジック電源が落ちるのを防ぐ。
- **単体コスト影響**: コネクター1個＋ESD＋オープンドレインFET＋ジャンパ程度に抑え、高価な専用二重冗長アービタICは主力へ無条件搭載しない。

---

## 4. O-27 派生型を作りやすい3層モジュラー境界

1. **全派生共通コア層**: FCコアピン契約（`TIM1` DShot×4, `SPI1` IMU1, `I2C1` センサー, `USART1` RC, USB, SWD）＋ 独立 `SAFE_PERMIT -> DRVOFF` 経路。
2. **差し替え可能パワー層**: 主力（3S–6S 20A X500 v2 / `DRV8329`）／1S–2Sマイクロ派生（低耐圧統合ドライバ・簡易充電）／30 USD級派生（`DRV8300D`＋外付OCPまたは4Sクアッド特化）。
3. **DNP（未実装）可能オプション層**: 2nd IMU（`SPI4`）、ESP無線、USB-C PD 60W充電/BMS、AUX×4（`TIM4`）、`FDCAN1/2`、2台連携インターロック（未実装でも安全デフォルト状態になるプルアップ/ダウンを独立配置）。

---

## 5. 成果物と検証

- `esc_mcu_gate_driver_comparison.csv`: ESC MCU 3候補・ゲートドライバ 4候補の一次資料比較表
- `fmea_and_fault_injection_plan.csv`: 12故障モード（`FMEA-01`〜`FMEA-12`）の独立HW動作・FW境界・目標応答時間・試験計画（全件 `unverified_review_only`）
- `dual_dcu_and_modular_boundaries.json`: 安全論理式・O-26 2台運用要件・O-27 3層境界の機械可読定義
- `scripts/test_cp13_02_safety_audit.py`: 上記3成果物の整合性・安全境界・HOLD状態・`NET-004` 非ハードカット規則の自動検査

### 未決・次工程への引き継ぎ
- `DRV8329` / `DRV8300D` のPDF原本（Rev最新）での詳細タイミング・温度ディレーティング・電流センス抵抗値と `VDSLVL` 定数計算は `CP13-03` / 人間再設計（O-06）で確定する。
- 実価格（100/1000枚同条件見積）と5MCU書込み治具費は `CP13-05` で比較する。
- 実機故障注入試験（`FMEA-01`〜`12`）は G8 ゲートであり、人間レビュー・承認なしに実行しない。
