# ADR-014: 初期主力基準構成の確定（100ピン H743VIT6 + G071×4 + DRV8329×4 + 4-bit microSD + 130〜150 USD帯）

2026-12-27 / 所有者確認済み方針（O-28〜O-29）。根拠: [ADR-013](ADR-013-architecture-d-x500-pricing-gpl.md)（O-22〜O-27）、[CP-13統合設計計画](../exec-plans/active/CP13_CANDIDATE_D_INTEGRATED_DESIGN.md)（`CP13-01`〜`05`）、および 2026-12-26〜27 の本人対話。

> **REVIEW ONLY**: 本ADRは次工程（要件v0.2統合・参考回路設計・人間によるゼロベース再設計 O-06）に向けた初期主力基準構成の決定であり、G1〜G8 合格・製造・通電・飛行の承認ではない。製造・通電・飛行は **HOLD** を維持する。

## 1. 決定内容
1. **初期主力の販売価格帯（O-28 / O-24 具体化）**
   - 現行フル仕様（6S USB-C PD 60W充電＋BMS＋冗長IMU＋無線＋20A級×4＋独立ハードウェア安全遮断＋はんだ付け不要ロック式コネクター）を維持し、初期主力の目標販売価格帯を **130〜150 USD 帯** とする。
   - 100 USD ちょうどを狙うための初期機能削減は行わず、30 USD 級・1S/2Sマイクロ機・クアッド特化型は O-27 の将来派生製品枠で扱う。
2. **初期主力の基準部品構成とログ媒体（O-29）**
   - **FC MCU**: `STM32H743VIT6`（LQFP100、14×14 mm、82 I/O）。※実PCB配線でピン追加が必要になった場合は100%パッド名互換の上位 `STM32H743ZIT6`（LQFP144）へ移行可能。
   - **ESC MCU**: `STM32G071G8U6` / `STM32G071GBU6` × 4（AM32 GPL-3.0 主要上流ターゲット）。
   - **ゲートドライバ**: `TI DRV8329` × 4（4.5–60V、4×5 mm、専用独立遮断ピン `DRVOFF` 最大 2.2 µs、内蔵 `VDS_OCP`/`SEN_OCP`/1×CSA/`nFAULT`）。
   - **ログ媒体**: 旧案の `SPI3` NOR Flash に代わり、**4-bit microSD（`SDMMC1`：`PC8..PC12`, `PD2` + `SD_DETECT`）単独** とする。
     - PX4 / ArduPilot / Betaflight の標準ログ構成および初心者体験（O-15）に整合。
     - LQFP100 で **76使用 / 予備 6 I/O**（`PA0`/`PA1`, `PE0`/`PE1` `UART8`, `PC2_C`/`PC3_C`）に競合ゼロで収容。
     - STM32H7 `SDMMC1` 内蔵 IDMA により `DMA2` 2ストリームが新たに解放され、DMA1/2 は **14/16 使用（2ストリーム予備）** となる。

## 2. 影響・保全
- [OWNER_DECISIONS.md](../OWNER_DECISIONS.md)（O-28〜29）、[REQUIREMENTS_CURRENT.md](../REQUIREMENTS_CURRENT.md)、[DECISIONS.md](../DECISIONS.md)、および [firmware/dcu/h743-candidate-d-review/](../../firmware/dcu/h743-candidate-d-review/README.md) を本決定へ同期する。
- 旧 v0.1 要件原本・旧 v0.3 ピン表・旧 `h743-review`・R-001 報告は保全する。
- G1〜G8 未合格、製造・通電・飛行 **HOLD** を維持する。
