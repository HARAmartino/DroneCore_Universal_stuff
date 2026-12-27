* SIM-07: G2 / ESC-001..004 DRV8329 2A Sink Gate Driver + BSC028N06NS Gate Turn-Off Transient
* Verifies fast gate discharge (10V -> <1.0V) with Rg={r_gate} and effective Ciss/Qg={c_gate_eff} to prevent shoot-through.

* DRV8329 gate output steps from 10V ON to 0V OFF at t=100ns with ~2A sink (~5 ohm internal Rds_sink)
V_DRV drv_out 0 PULSE(10.0 0.0 100n 10n 10n 2u 5u)
R_DRV_SINK drv_out gate_pin {r_drv_sink}
R_GATE gate_pin fet_gate {r_gate}
* Gate-to-source pull-down 10k fail-safe + effective gate capacitance (QG=37nC @ 10V -> ~3.7nF effective)
R_GS fet_gate 0 10k
C_GATE fet_gate 0 {c_gate_eff} IC=10.0

.tran {tstep} 1u UIC
.control
run
meas tran t_drv_fall WHEN v(drv_out)=5.0 FALL=1
meas tran t_gate_1v WHEN v(fet_gate)=1.0 FALL=1
let t_gate_off_ns = (t_gate_1v - t_drv_fall) * 1e9
echo "METRIC t_gate_off_ns=$&t_gate_off_ns"
quit
.endc
.end
