* SIM-09: G6 / NFR-002 Dual-IMU Low-Noise LDO (TPS7A2033) Switching Ripple Rejection
* Models 500kHz buck ripple ({v_rip_in} Vpk) on 3V3_FC -> R_ISO_IMU + Pi filter + TPS7A2033 PSRR (~45dB @ 500kHz).

V_3V3 v33_fc 0 SIN(3.3 {v_rip_in} 500k)
R_ISO_IMU v33_fc ldo_in {r_iso_imu}
C_IN ldo_in 0 10u
* Behavioral TPS7A2033 LDO with DC output 3.3V and AC PSRR attenuation factor {psrr_gain} (~-45dB = 0.0056)
B_LDO ldo_int 0 V = 3.3 + {psrr_gain} * (v(ldo_in) - 3.3)
R_OUT ldo_int v33_imu 0.15
C_OUT v33_imu 0 {c_out} IC=3.3
R_LOAD v33_imu 0 110

.tran {tstep} 40u UIC
.control
run
meas tran v_max MAX v(v33_imu) FROM=20u TO=40u
meas tran v_min MIN v(v33_imu) FROM=20u TO=40u
let v_imu_ripple_mvpp = (v_max - v_min) * 1e3
echo "METRIC v_imu_ripple_mvpp=$&v_imu_ripple_mvpp"
quit
.endc
.end
