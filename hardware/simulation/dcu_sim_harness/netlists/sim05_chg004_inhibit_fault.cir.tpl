* SIM-05: G8 / CHG-004 Hardware Charge-Inhibit Fault Injection (FC Stuck Armed)
* Even with ARM_REQ=HIGH and HW_WDT_OK=HIGH, asserting HW_CHG_ACTIVE at t=5us must drive DRVOFF_BUS HIGH.

VCC vcc 0 DC {vcc}
V_ARM arm_req 0 DC {vcc}
V_WDT hw_wdt_ok 0 DC {vcc}
V_EXT ext_ok 0 DC {vcc}
* Charge active asserts at t=5us (simulating USB-C PD 60W charger plug-in while FC is armed)
V_CHG hw_chg_active 0 PULSE(0 {vcc} 5u 10n 10n 50u 100u)

* U26B: SN74LVC1G04 inverting HW_CHG_ACTIVE -> SAFE_PERMIT_CHG_N
B_CHG_INV chg_inv_raw 0 V = {vcc} * (v(hw_chg_active) < ({vcc}/2))
R_U26B chg_inv_raw chg_ok_n 50
C_U26B chg_ok_n 0 30p

* U12 + U11: SN74LVC2G08 + SN74LVC1G08 AND cascade -> SAFE_PERMIT
B_AND safe_raw 0 V = {vcc} * (v(arm_req) > ({vcc}/2)) * (v(hw_wdt_ok) > ({vcc}/2)) * (v(chg_ok_n) > ({vcc}/2)) * (v(ext_ok) > ({vcc}/2))
R_G1 safe_raw safe_permit 150
C_G1 safe_permit 0 100p

* U26: SN74LVC1G04 -> R_ISO_DRVOFF -> DRVOFF_BUS (+ 10k fail-safe PU + 4x DRV8329 C_BUS)
B_INV inv_raw 0 V = {vcc} * (v(safe_permit) < ({vcc}/2))
R_INV inv_raw safe_permit_inv 30
R_ISO safe_permit_inv drvoff_bus {r_iso}
R_PU vcc drvoff_bus {r_pu}
C_BUS drvoff_bus 0 {c_bus}

.tran {tstep} 20u
.control
run
let v_half = {vcc} / 2.0
meas tran t_chg_rise WHEN v(hw_chg_active)=v_half RISE=1
meas tran t_drvoff_hi WHEN v(drvoff_bus)=2.0 RISE=1
let t_chg_logic_us = (t_drvoff_hi - t_chg_rise) * 1e6
let t_chg_cutoff_total_us = t_chg_logic_us + 2.2
echo "METRIC t_chg_logic_us=$&t_chg_logic_us"
echo "METRIC t_chg_cutoff_total_us=$&t_chg_cutoff_total_us"
quit
.endc
.end
