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
