# DroneCore Universal

> ⚠️ **REVIEW DESIGN — NOT FOR MANUFACTURING OR FLIGHT**

DroneCore Universal is a review-stage universal drone controller hardware project integrating STM32H743, multi-firmware flight control (PX4 / ArduPilot / Betaflight), 4-in-1 ESC (STM32G071×4 + AM32 + TI DRV8329×4), USB-C PD 60W charging, BMS, independent hardware safety shutdown, sensor interfaces, BOM, simulation harness, and KiCad 8 design data.

## Status (2026-12-28)

- **Approved Rev A requirements baseline**: [設計要件定義書 v0.2](docs/DroneCore_Universal_設計要件定義書_v0.2.md) (O-01..O-30, ADR-013/014)
- **Mainline baseline (ADR-014 / Candidate D)**: `STM32H743VIT6` (LQFP100) + `STM32G071`×4 (AM32 GPL-3.0) + `TI DRV8329`×4 (`DRVOFF` independent shutdown) + 4-bit microSD (`SDMMC1`), 95×65 mm 6-layer 2oz PCB, target retail price 130–150 USD
- **Rev A reference KiCad & pre-hardware simulation**: `REV-A-01`..`REV-A-03.5` completed (`kicad-cli 8.0.9` ERC 0 / DRC 0 violations on unrouted reference placement; `ngspice-42` + thermal/SI + ARM/QEMU/RTA + G7 comm simulation `VIOLATED` 0)
- **Current gate**: Awaiting human pre-manufacturing review, interactive PCB routing, and Rev A prototype sign-off ([REV-A-04 checklist](docs/REV_A_04_HUMAN_REVIEW_AND_ROUTING_CHECKLIST.md)) and formal hardware license decision ([O-09 readiness](docs/O09_LICENSE_AND_RELEASE_READINESS.md))
- **Release status**: G1–G8 `not_passed` — **Manufacturing, energization, and flight remain `HOLD`**

## Main contents

- `docs/` — approved v0.2 requirements, ADRs (ADR-008..014), owner decisions (O-01..O-30), ExecPlans, Rev A human review checklist, O-09 license readiness, and preserved v0.1/v0.2-draft history
- `hardware/rev_a_candidate_d_spec/` — Rev A PCBA BOM candidates, 0Ω isolation map, test points & 5-MCU SWD pads, mechanical/bring-up spec
- `hardware/kicad_rev_a_candidate_d/` — Rev A Candidate D KiCad 8 hierarchical schematics (150 components), 95×65 mm 6-layer 2oz unrouted reference PCB, and `kicad-cli 8.0.9` 0-violation ERC/DRC logs
- `hardware/simulation/dcu_sim_harness/` — reusable PCBUnit-style G1–G8 pre-hardware simulation suite (`ngspice-42`, 2D thermal PDE, SI/IPC-2152, ARM+QEMU+RTA, G7 comm)
- `hardware/safety/` & `hardware/power/` — CP13-02 independent safety/FMEA and CP13-03 X500 v2 power/thermal/charging reviews
- `firmware/` — PX4 v1.16.0 FMUv6C reference build baseline, Candidate D 100p/144p resource review (`h743-candidate-d-review/`), 3FW+AM32 pinned matrix (`cp13_04_multi_fw_am32/`), and legacy 176p audit (`h743-review/`)
- `design_data/` — Candidate D BOM v0.3 & price sensitivity, CP-04..09 research tables, and preserved v0.1 pinout/BOM
- `hardware/kicad_v0.3_review/` & `hardware/kicad_reconstructed_v0.3/` — preserved legacy v0.3 review CSVs, reconstructed documentation sheets, and padless v0.3-PL0 placement study (historical reference only)
- `project/`, `scripts/`, `tests/`, `skills/` — artifact manifest, validation gates, static validators, and shared agent skills

## Repository completeness note

The active Rev A Candidate D reference package (`hardware/kicad_rev_a_candidate_d/`) is an unrouted reference placement with `kicad-cli 8.0.9` ERC 0 / DRC 0 violations (451 unconnected items intentionally left for human interactive routing; no Gerber/Drill/CPL manufacturing outputs generated).

Legacy v0.1/v0.3 artifacts (`hardware/kicad_v0.3_review/`, `hardware/kicad_reconstructed_v0.3/`) are preserved for traceability. The original generated v0.2/v0.3 KiCad ZIP bytes could not be recovered from the conversation backing store, so `hardware/kicad_reconstructed_v0.3/` remains explicitly marked as non-original and review-only.

## AI-assisted development
Start with [AGENTS.md](AGENTS.md), [PROGRESS.md](PROGRESS.md), [Architecture](ARCHITECTURE.md), [document index](docs/INDEX.md). See [Safety](docs/SAFETY.md). Static checks do not release hardware.

## Product vision / 人間による最終再設計
最終製品でも小型・中型の代表機体で同一の制御基板を使い、1枚PCBに統合する。長方形など形状の工夫を許容し、部品数・原価の削減を追求しながら信頼性のため既存技術を最大限活用する。誰でも容易に組立・プログラムできる開発プラットフォームと、将来の販売・量産を目指す。

**本リポジトリは現段階ではAIによる設計調査・参考案・検証資料の蓄積であり、最終製品の製造用設計ではない。** 最終的には人間の手でゼロベースから独立に再設計することを前提とする。詳細は [設計原則](docs/CORE_PRINCIPLES.md)、[所有者判断](docs/OWNER_DECISIONS.md)、[再設計引き継ぎ](docs/HUMAN_REDESIGN.md)。
