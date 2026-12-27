* SIM-03: PWR-002 / O-26 5V Buck (LM76003) & USB 5V Ideal-Diode OR-ing (LM74700-Q1 / TPS2121)
* Simulates 5V Buck dropout at t=200us while USB 5V is present; checks 5V_MAIN droop & reverse current blocking.

V_BUCK buck_in 0 PULSE({v_buck} 0.0 200u 20u 20u 500u 2m)
V_USB usb_in 0 DC {v_usb}

* Behavioral ideal-diode OR-ing (~25mV forward drop, ~40mOhm Ron, reverse blocking)
D_OR_BUCK buck_in v5_main D_IDEAL
D_OR_USB usb_in v5_main D_IDEAL
.model D_IDEAL D(IS=1e-4 N=0.35 RS=0.04)

* Bulk decoupling & load on 5V_MAIN
C_BULK v5_main 0 {c_bulk} IC={v_buck}
I_LOAD v5_main 0 DC {i_load}

.tran {tstep} 600u UIC
.control
run
meas tran v_5v_min MIN v(v5_main) FROM=50u TO=550u
meas tran i_buck_rev MAX i(V_BUCK) FROM=250u TO=550u
echo "METRIC v_5v_min=$&v_5v_min"
echo "METRIC i_buck_rev=$&i_buck_rev"
quit
.endc
.end
