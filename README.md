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

**The actual KiCad schematic/project source files (`.kicad_sch`, `.kicad_pro`, `.kicad_pcb`) are not currently present in the active workspace, so they have not been committed yet.** They must be restored from the earlier v0.2/v0.3 KiCad artifact before this repository can be considered a complete hardware-design archive.
