# Architecture — Rev A Candidate D mainline baseline (ADR-014)

現行の設計基準はオーナー承認済みの [設計要件定義書 v0.2](docs/DroneCore_Universal_設計要件定義書_v0.2.md) および [ADR-013](docs/adr/ADR-013-architecture-d-x500-pricing-gpl.md) / [ADR-014](docs/adr/ADR-014-mainline-baseline-100p-drv8329-microsd-130-150usd.md)（2026-12-27確定）。

## Mainline architecture (Candidate D / Rev A)
- **Flight Controller MCU**: `STM32H743VIT6`（LQFP100、使用76 / 予備6 I/O、9独立EXTI、`SDMMC1` IDMAによりDMA2 2ストリーム余剰）。PX4 / ArduPilot / Betaflight を同一基板で個別選択・起動する目標（O-07）。
- **4-in-1 Integrated ESC (same PCB)**: `STM32G071`×4（AM32 GPL-3.0）＋ `TI DRV8329`×4（専用独立遮断 `DRVOFF` ≤ 2.2 µs、内蔵OCP/`nFAULT`）＋ `BSC028N06NS`（60V 2.8mΩ MOSFET×24）。FCとの境界は内部 DShot / Bidirectional DShot×4（`TIM1`/`TIM4`）。X500 v2（4S）基準で 12A/ch連続（計48A）・20A/ch 10秒バースト（計80A）、6Sは10A連続/16Aバーストへディレーティング（O-23）。
- **Independent Hardware Safety**: `TPS3813K33` ウィンドウWDT ＋ `SN74LVC` 独立ロジックにより `SAFE_PERMIT -> DRVOFF_BUS` をハードウェア遮断（`CHG-004` 充電中駆動禁止を含む）。通信断（`NET-004`）は即時ハードカットせずFWフェイルセーフへ委譲。
- **Power / USB-C PD / BMS**: 3S/4S/6S LiPo対応（1S–2Sは派生枠 O-27）、USB-C PD 60W受電・充電（`TPS25730A` / `BQ25756E` / `BQ76942` ＋ H-11 `PA9` 5V分圧クランプ）、低圧電源（`LM76003` / `TPS62827` / `LM74700-Q1` 理想ダイオードOR）。
- **Sensors / Storage / Wireless / Expansion**: デュアルIMU、気圧計、**4-bit microSD（`SDMMC1`）単独**（旧`SPI3` NOR Flashを置換）、`ESP32-C5` 無線（アンテナ銅箔キープアウト付き）、予備AUX×4、FDCAN×2（`TCAN332G`×2）、2台DCU連携用インターロック/逆流防止余地（O-26）。
- **Rev A Reference PCB**: 95×65 mm・6層 2oz FR4 TG170 ENIG（[hardware/kicad_rev_a_candidate_d/](hardware/kicad_rev_a_candidate_d/README.md)、150部品、13系統0Ω分離、18 TP＋裏面5-MCU SWDポゴパッド）。`kicad-cli 8.0.9` にて ERC 0 / DRC 0違反確認済み（人間対話配線用の未配線参考配置、製造出力禁止）。

## Legacy baseline (historical preservation)
- 旧基準（[要件定義 v0.1](docs/DroneCore_Universal_設計要件定義書_v0.1.md) / [基本設計 v0.1](docs/DroneCore_Universal_電子基板ハードウェア基本設計書_v0.1.md) / `hardware/kicad_v0.3_review/` / `hardware/kicad_reconstructed_v0.3/`）の `STM32H743IIT6`（176ピン単一MCU直接ESC制御）・`DRV8323H`×4・70mm角8層・64仮外形（v0.3-PL0）は比較履歴として保全している。

## Product and handoff boundary
最終製品でも小型・中型の代表機体で完全に同一の一枚PCBを使う。第三者向け開発基盤と将来の販売・量産（初期主力 130〜150 USD 帯、O-28）が目的。長方形等の外形・実装の工夫は許容するが分割基板への要件緩和はしない。現在の技術構成はAIによる参考設計・試作案であり、最終的な人間の独立したゼロベース再設計（O-06）を拘束しない。製造・通電・飛行は `HOLD`（G1〜G8未合格）。
