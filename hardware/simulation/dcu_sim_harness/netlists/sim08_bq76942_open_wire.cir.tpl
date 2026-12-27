* SIM-08: G4 / CHG-003 BQ76942 4S Cell Tap Open-Wire Detection Signature
* Models 4S LiPo (3.7V/cell) with Cell-2 balance/sense wire OPEN (R_OPEN=10Meg) and BQ76942 internal pull-down I_OW.

V_C1 c1 0 DC 3.7
V_C2 c2 c1 DC 3.7
V_C3 c3 c2 DC 3.7
V_C4 c4 c3 DC 3.7

* Input RC filters (100 ohm, 0.1uF) on VC1..VC4; Cell-2 tap has open wire (10Meg fault)
R_F1 c1 vc1 {r_filt}
C_F1 vc1 0 0.1u
R_OPEN c2 vc2_pre 10Meg
R_F2 vc2_pre vc2 {r_filt}
C_F2 vc2 vc1 0.1u IC=3.7
R_F3 c3 vc3 {r_filt}
C_F3 vc3 vc2 0.1u IC=3.7
R_F4 c4 vc4 {r_filt}
C_F4 vc4 vc3 0.1u IC=3.7

* BQ76942 internal open-wire pull-down test current pulsed on VC2 (100uA for 5ms)
I_OW vc2 vc1 PULSE(0 {i_ow} 1m 10u 10u 5m 20m)

.tran {tstep} 8m UIC
.control
run
let vcell2 = v(vc2) - v(vc1)
meas tran v_vc2_pre AVG vcell2 FROM=0.1m TO=0.9m
meas tran v_vc2_post MIN vcell2 FROM=1.5m TO=6.0m
let dv_open_wire = v_vc2_pre - v_vc2_post
echo "METRIC v_vc2_pre=$&v_vc2_pre"
echo "METRIC v_vc2_post=$&v_vc2_post"
echo "METRIC dv_open_wire=$&dv_open_wire"
quit
.endc
.end
