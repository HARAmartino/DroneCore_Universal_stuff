* SIM-06: G8 / O-26 Dual-DCU EXT_INTERLOCK_IN E-STOP Propagation & Reset Fail-Safe
* Models JP_DUAL_MODE Pos A (coupled ground E-STOP): peer fault pulls EXT_INTERLOCK_IN LOW at t=5us.

VCC vcc 0 DC {vcc}
V_ARM arm_req 0 DC {vcc}
V_WDT hw_wdt_ok 0 DC {vcc}
V_CHG_N chg_ok_n 0 DC {vcc}
* Peer DCU open-drain interlock pulls line LOW through cable RC (100 ohm, 200pF)
V_PEER peer_drv 0 PULSE({vcc} 0 5u 20n 20n 50u 100u)
R_CABLE peer_drv ext_interlock_in {r_cable}
C_CABLE ext_interlock_in 0 {c_cable}

B_AND safe_raw 0 V = {vcc} * (v(arm_req) > ({vcc}/2)) * (v(hw_wdt_ok) > ({vcc}/2)) * (v(chg_ok_n) > ({vcc}/2)) * (v(ext_interlock_in) > ({vcc}/2))
R_G1 safe_raw safe_permit 150
C_G1 safe_permit 0 100p

B_INV inv_raw 0 V = {vcc} * (v(safe_permit) < ({vcc}/2))
R_INV inv_raw safe_permit_inv 30
R_ISO safe_permit_inv drvoff_bus 0.05
R_PU vcc drvoff_bus 10k
C_BUS drvoff_bus 0 {c_bus}

.tran {tstep} 20u
.control
run
let v_half = {vcc} / 2.0
meas tran t_peer_fall WHEN v(peer_drv)=v_half FALL=1
meas tran t_drvoff_hi WHEN v(drvoff_bus)=2.0 RISE=1
let t_dual_cutoff_total_us = (t_drvoff_hi - t_peer_fall) * 1e6 + 2.2
echo "METRIC t_dual_cutoff_total_us=$&t_dual_cutoff_total_us"
quit
.endc
.end
