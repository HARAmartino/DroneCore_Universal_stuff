* SIM-04: ESC-004 / X500 v2 4S VBAT Bus DC Resistive Loss & Shunt Sense Headroom
* Models XT60 -> 0.5mOhm main shunt -> 2oz VBAT bus -> 4x ESC (HS+LS FET pair + 1mOhm ESC shunt) @ {i_ch}A/ch.

V_BAT vbat_pack 0 DC {v_bat}
R_SH_MAIN vbat_pack vbat_main {r_sh_main}
R_BUS_2OZ vbat_main vbat_esc_bus {r_bus_2oz}

* 4x ESC conduction paths (2 FETs in series + 1mOhm shunt per channel)
R_ESC1 vbat_esc_bus e1_mid {r_fet_pair}
R_SH1 e1_mid e1_out {r_sh_esc}
I_ESC1 e1_out 0 DC {i_ch}

R_ESC2 vbat_esc_bus e2_mid {r_fet_pair}
R_SH2 e2_mid e2_out {r_sh_esc}
I_ESC2 e2_out 0 DC {i_ch}

R_ESC3 vbat_esc_bus e3_mid {r_fet_pair}
R_SH3 e3_mid e3_out {r_sh_esc}
I_ESC3 e3_out 0 DC {i_ch}

R_ESC4 vbat_esc_bus e4_mid {r_fet_pair}
R_SH4 e4_mid e4_out {r_sh_esc}
I_ESC4 e4_out 0 DC {i_ch}

.op
.control
run
let i_tot = -i(V_BAT)
let v_drop_bus = v(vbat_pack) - v(e1_out)
let v_sh_main_mv = (v(vbat_pack) - v(vbat_main)) * 1e3
let p_total_loss_w = i_tot * v_drop_bus
echo "METRIC i_tot=$&i_tot"
echo "METRIC v_drop_bus=$&v_drop_bus"
echo "METRIC v_sh_main_mv=$&v_sh_main_mv"
echo "METRIC p_total_loss_w=$&p_total_loss_w"
quit
.endc
.end
