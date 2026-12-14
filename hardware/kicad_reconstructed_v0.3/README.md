# DroneCore Universal — KiCad reconstructed review package

> ⚠️ **RECONSTRUCTED REVIEW COPY — NOT THE ORIGINAL GENERATED KiCad SOURCE**
>
> ⚠️ **NOT FOR MANUFACTURING OR FLIGHT**

The earlier generated archives `DroneCore_Universal_KiCad_v0.2_REVIEW.zip` and `DroneCore_Universal_KiCad_v0.3_REVIEW.zip` are still visible in the ChatGPT conversation history, but their downloadable backing bytes are no longer available to the active workspace. Therefore the original `.kicad_sch` source files could not be byte-for-byte recovered.

This folder reconstructs the review-stage KiCad package from the surviving authoritative project material:

- `docs/DroneCore_Universal_設計要件定義書_v0.1.md`
- `docs/DroneCore_Universal_電子基板ハードウェア基本設計書_v0.1.md`
- `design_data/DroneCore_Universal_H743_176pin_assignment_v0.1.csv`
- `hardware/kicad_v0.3_review/STM32H743_176pins_v0.3_review.csv`
- `hardware/kicad_v0.3_review/PIN_AF_checked_39.csv`
- `hardware/kicad_v0.3_review/BEMF_12ch_measurement_contract_v0.3.csv`
- `hardware/kicad_v0.3_review/ESC_Failsafe_Mapping_v0.3.csv`
- `hardware/kicad_v0.3_review/ADC_DMA_resource_candidates_v0.3.csv`

## What this reconstruction is

These schematic files are **KiCad review/documentation sheets** that preserve the system partitioning, major component choices, signal assignments, safety HOLDs, and power architecture supported by the surviving design sources.

They are **not a replacement for the lost original detailed circuit connectivity**. No ERC/DRC pass is claimed. No manufacturing release is implied.

## Files

- `DroneCore_Universal_RECONSTRUCTED_v0.3.kicad_sch` — top-level review sheet
- `01_MCU_176pins_RECONSTRUCTED.kicad_sch` — MCU/pin/timer/ADC review sheet
- `02_ESC_4x_RECONSTRUCTED.kicad_sch` — 4× ESC architecture and failsafe review sheet
- `03_POWER_RECONSTRUCTED.kicad_sch` — power-rail review sheet
- `04_USB_CHARGE_BMS_RECONSTRUCTED.kicad_sch` — USB-C PD / charger / BMS review sheet
- `DroneCore_Universal_RECONSTRUCTED_v0.3.kicad_pro` — minimal KiCad project metadata
- `RECOVERY_MANIFEST.md` — recovery status and limitations

## New PCB placement study (v0.3-PL0)

The matching `.kicad_pcb` is a new 70 × 70 mm placement-only board with 64 padless mechanical envelopes. See `PCB_PLACEMENT_README.md` and `PCB_PLACEMENT_v0.3_PL0.csv`. No electrical nets, copper routing, validated footprints, or manufacturing approval.
