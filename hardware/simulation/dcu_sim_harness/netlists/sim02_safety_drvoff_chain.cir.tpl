* SIM-02: SAF-001..003 / CHG-004 Independent Hardware Safety Chain (SAFE_PERMIT -> DRVOFF)
* Models HW_WDT_OK drop at t=5us -> SN74LVC AND/INV cascade -> R_ISO_DRVOFF + 10k PU -> 4x DRV8329 DRVOFF bus.
* Adds 2.2 us TI DRV8329 internal DRVOFF-to-HiZ datasheet maximum to produce total cutoff time.

VCC vcc 0 DC {vcc}
* Armed state before t=5us: ARM_REQ=HIGH, HW_WDT_OK drops at t=5us (simulating FC halt)
V_ARM arm_req 0 DC {vcc}
V_WDT hw_wdt_ok 0 PULSE({vcc} 0 5u 5n 5n 50u 100u)
V_CHG_N chg_ok_n 0 DC {vcc}
V_EXT ext_ok 0 DC {vcc}

* Behavioral 4-input AND (SN74LVC2G08 + SN74LVC1G08) with ~15ns combined propagation RC
B_AND safe_raw 0 V = {vcc} * (v(arm_req) > ({vcc}/2)) * (v(hw_wdt_ok) > ({vcc}/2)) * (v(chg_ok_n) > ({vcc}/2)) * (v(ext_ok) > ({vcc}/2))
R_G1 safe_raw safe_permit 150
C_G1 safe_permit 0 100p

* Behavioral Inverter (SN74LVC1G04) driving SAFE_PERMIT_INV (output R=30 ohm)
B_INV inv_raw 0 V = {vcc} * (v(safe_permit) < ({vcc}/2))
R_INV inv_raw safe_permit_inv 30

* ISO-08 0-ohm isolation resistor + 10k fail-safe pull-up + 4x DRV8329 DRVOFF bus capacitance
R_ISO safe_permit_inv drvoff_bus {r_iso}
R_PU vcc drvoff_bus {r_pu}
C_BUS drvoff_bus 0 {c_bus}

.tran {tstep} 20u
.control
run
* Measure time from HW_WDT_OK falling below VCC/2 to DRVOFF_BUS rising above 2.0V (TI DRV8329 VIH)
let v_half = {vcc} / 2.0
meas tran t_wdt_fall WHEN v(hw_wdt_ok)=v_half FALL=1
meas tran t_drvoff_hi WHEN v(drvoff_bus)=2.0 RISE=1
let t_logic_us = (t_drvoff_hi - t_wdt_fall) * 1e6
* Add TI DRV8329 datasheet max DRVOFF propagation (2.2 us)
let t_drvoff_total_us = t_logic_us + 2.2
echo "METRIC t_logic_us=$&t_logic_us"
echo "METRIC t_drvoff_total_us=$&t_drvoff_total_us"
quit
.endc
.end
