# DroneCore Universal

> ⚠️ **REVIEW DESIGN — NOT FOR MANUFACTURING OR FLIGHT**

DroneCore Universal is a review-stage universal drone controller hardware project integrating STM32H743, PX4, 4-in-1 ESC concepts, USB-C PD charging, BMS, sensor interfaces, pin assignments, BOM, and KiCad-related design data.

This repository contains design requirements, hardware architecture documents, MCU pin assignments, BOM estimates, and review-stage ESC / ADC / DMA validation materials.

## Status

- Review-stage design only
- Not approved for manufacturing
- Not approved for flight
- Electrical, thermal, safety, ERC/DRC, PX4 integration, and multi-ESC real-time validation remain incomplete

## Main contents

- `docs/` — requirements and hardware design documents
- `design_data/` — STM32H743 pin assignment and preliminary BOM
- `hardware/kicad_v0.3_review/` — ADC/DMA, BEMF, ESC failsafe, and pin/AF review data

See the documents in this repository for detailed HOLD items and validation requirements.


## Repository completeness note

The currently committed review package includes requirements, hardware basic design, BOM, STM32H743 pin assignments, ADC/DMA candidate data, BEMF measurement mapping, ESC failsafe mapping, and AF-check data.

**A reconstructed KiCad review package is now committed under `hardware/kicad_reconstructed_v0.3/`.** The original generated v0.2/v0.3 KiCad ZIP bytes could not be recovered from the conversation backing store, so this reconstructed package is explicitly marked as non-original and review-only. A new `.kicad_pcb` placement study (v0.3-PL0) now exists in the same directory. It uses padless mechanical placeholders, has no routing or electrical connectivity, and is not an original or manufacturing PCB.

## AI-assisted development
Start with [AGENTS.md](AGENTS.md), [PROGRESS.md](PROGRESS.md), [Architecture](ARCHITECTURE.md), [document index](docs/INDEX.md). See [Safety](docs/SAFETY.md). Static checks do not release hardware.

## Product vision / 人間による最終再設計
最終製品でも小型・中型の代表機体で同一の制御基板を使い、1枚PCBに統合する。長方形など形状の工夫を許容し、部品数・原価の削減を追求しながら信頼性のため既存技術を最大限活用する。誰でも容易に組立・プログラムできる開発プラットフォームと、将来の販売・量産を目指す。

**本リポジトリは現段階ではAIによる設計調査・参考案・検証資料の蓄積であり、最終製品の製造用設計ではない。** 最終的には人間の手でゼロベースから独立に再設計することを前提とする。詳細は [設計原則](docs/CORE_PRINCIPLES.md)、[所有者判断](docs/OWNER_DECISIONS.md)、[再設計引き継ぎ](docs/HUMAN_REDESIGN.md)。
