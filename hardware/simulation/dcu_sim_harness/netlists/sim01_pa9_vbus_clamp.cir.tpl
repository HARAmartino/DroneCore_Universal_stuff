* SIM-01: H-11 PA9 20V USB-C PD Overvoltage Divider & 3.3V Zener Clamp
* Tests 5V -> {v_pd}V fast PD transition (10us rise) across resistor & Zener tolerance corners.

V_PD vbus 0 PULSE(5.0 {v_pd} 50u 10u 10u 400u 1m)
R_TOP vbus pa9 {r_top}
R_BOT pa9 0 {r_bot}
* ESD / input capacitance of STM32H743 PA9 + TVS (~15pF)
C_PA9 pa9 0 15p
* Behavioral 3.3V Zener clamp model (vz={vz}V, r_dyn=15 ohm)
D_ZENER 0 pa9 DZ_CLAMP
.model DZ_CLAMP D(IS=1e-12 N=1.0 BV={vz} IBV=5m RS=15)

.tran {tstep} 300u
.control
run
meas tran v_pa9_max MAX v(pa9)
meas tran v_pa9_ss AVG v(pa9) FROM=200u TO=290u
echo "METRIC v_pa9_max=$&v_pa9_max"
echo "METRIC v_pa9_ss=$&v_pa9_ss"
quit
.endc
.end
