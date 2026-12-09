#!/bin/bash
# Mutation check for ksy/robusta3a.ksy: each named field mis-read, shifted
# or swapped must make tests/test_robusta3a.py fail. Runs from the repo root. Restores the original ksy and decoder at the end.
cd "$(dirname "$0")/.." || exit 1
KSC=${KSC:-kaitai-struct-compiler}
PY=python3
ORIG=/tmp/robusta3a.orig.ksy
LOG=/tmp/mut_r3a.log
cp ksy/robusta3a.ksy $ORIG
run() {
  name=$1; shift
  cp $ORIG ksy/robusta3a.ksy
  "$@"
  $KSC --target python --outdir satnogsdecoders/decoder ksy/robusta3a.ksy >/dev/null 2>&1 || { echo "$name: compile failed"; return; }
  timeout -s INT 420 $PY -m pytest -q -x -p no:cacheprovider tests/test_robusta3a.py > $LOG 2>&1
  echo "$name: $(tail -n 1 $LOG)"
}
sub() {  # sub OLD NEW: replace the first occurrence in the ksy
  python3 - "$1" "$2" <<'PY'
import sys
p = 'ksy/robusta3a.ksy'
s = open(p).read()
assert sys.argv[1] in s, sys.argv[1]
open(p, 'w').write(s.replace(sys.argv[1], sys.argv[2], 1))
PY
}
swap() {  # swap A B: exchange two field ids everywhere
  sed -i "s/- id: $1\$/- id: tmp_x/; s/- id: $2\$/- id: $1/; s/- id: tmp_x\$/- id: $2/" ksy/robusta3a.ksy
}
le_reset() {  # le_reset PRECEDING_SIZE_LINE: reset counter after it read little-endian
  sub "$1
      - id: param_reset
        contents: [0xf2]
      - id: nb_of_reset
        type: u2" "$1
      - id: param_reset
        contents: [0xf2]
      - id: nb_of_reset
        type: u2le"
}
run unix_time_little_endian sub '      - id: unix_time
        type: u4' '      - id: unix_time
        type: u4le'
run beacon_gate_wrong_type sub '_root.packet_type == 5 and' '_root.packet_type == 6 and'
run src_callsign_accepts_other sub "            - '\"FX6FRD\"'" "            - '\"FX6FRD\"'
            - '\"XX6FRD\"'"
run obdh_sched_little_endian sub '      - id: nb_of_scheduled_cmd
        type: u2' '      - id: nb_of_scheduled_cmd
        type: u2le'
run obdh_reset_little_endian sub '      - id: nb_of_reset
        type: u2' '      - id: nb_of_reset
        type: u2le'
run obdh_fat_swapped swap fat0_free_space_pct fat1_free_space_pct
run adcs_reset_little_endian le_reset '        doc: wheel_speed_nb_3, rpm. 8/8 exact, -4170..579.'
run adcs_block_shift_1B sub '      - id: unknown_0
        size: 6
      - id: param_point_err' '      - id: unknown_0
        size: 5
      - id: param_point_err'
run adcs_point_err_little_endian sub '      - id: point_err_raw
        type: u2' '      - id: point_err_raw
        type: u2le'
run adcs_point_err_scale_180_32768 sub 'value: point_err_raw * 0.00549325' 'value: point_err_raw * 0.0054931640625'
run adcs_gyro_xy_swapped swap gyro_x_raw gyro_y_raw
run adcs_gyro_z_unsigned sub '      - id: gyro_z_raw
        type: s2' '      - id: gyro_z_raw
        type: u2'
run adcs_gyro_no_half_bin sub 'value: (gyro_x_raw + 0.5) * 0.0077821' 'value: gyro_x_raw * 0.0077821'
run adcs_gyro_old_scale sub 'value: (gyro_y_raw + 0.5) * 0.0077821' 'value: (gyro_y_raw + 0.5) * 0.007781'
run adcs_mag_yz_swapped swap mag_y_raw mag_z_raw
run adcs_mag_scale_0_1 sub 'value: (mag_x_raw + 0.5) * 0.122072' 'value: (mag_x_raw + 0.5) * 0.1'
run adcs_mag_no_half_bin sub 'value: (mag_y_raw + 0.5) * 0.122072' 'value: mag_y_raw * 0.122072'
run adcs_rw12_swapped swap rw1_rpm rw2_rpm
run adcs_rw3_little_endian sub '      - id: rw3_rpm
        type: s2' '      - id: rw3_rpm
        type: s2le'
run eps_reset_little_endian le_reset '        size: 11'
run eps_bms_voltage_little_endian sub '      - id: bms_voltage
        type: u2' '      - id: bms_voltage
        type: u2le'
run eps_bus_voltage_little_endian sub '      - id: bus_voltage
        type: u2' '      - id: bus_voltage
        type: u2le'
run eps_bms_bus_voltage_swapped swap bms_voltage bus_voltage
run eps_heater_bat_swapped swap heater_bat_1 heater_bat_2
run eps_heater_sband_swapped swap heater_sband_1 heater_sband_2
run eps_heater_sband_unsigned sub '      - id: heater_sband_1
        type: s1' '      - id: heater_sband_1
        type: u1'
run eps_block_shift_1B sub '      - id: unknown_8
        size: 13' '      - id: unknown_8
        size: 12'
run eps_bms_current_little_endian sub '      - id: bms_current
        type: s2' '      - id: bms_current
        type: s2le'
run eps_bms_bus_current_swapped swap bms_current bus_current
run eps_dod_heater_rw_swapped swap dod heater_rw_1
run eps_heater_rw_swapped swap heater_rw_1 heater_rw_2
# 223-byte beacon EPS block (eps_beacon_223, 2026-12-07)
run eps223_gate_wrong_len sub '_parent.len == 63' '_parent.len == 62'
run eps223_0e_item_1B_short sub '      - id: unknown_9
        type: u2' '      - id: unknown_9
        type: u1'
run eps223_bms_voltage_little_endian sub '        type: u2
        doc: mV, EPS.BMS_VOLTAGE (csum). 5/5' '        type: u2le
        doc: mV, EPS.BMS_VOLTAGE (csum). 5/5'
run eps223_bms_current_unsigned sub '        type: s2
        doc: mA, EPS.BMS_CURRENT (csum). 5/5' '        type: u2
        doc: mA, EPS.BMS_CURRENT (csum). 5/5'
run eps223_sp_y_reads_sp_x swap unknown_12 sp_y_voltage
run eps223_sp_y_little_endian sub '      - id: sp_y_voltage
        type: u2' '      - id: sp_y_voltage
        type: u2le'
run eps223_bus_current_little_endian sub '        type: s2
        doc: mA, EPS.DISTRIB_MAIN_POWER_BUS_CURRENT_MEAS (csum). 5/5' '        type: s2le
        doc: mA, EPS.DISTRIB_MAIN_POWER_BUS_CURRENT_MEAS (csum). 5/5'
run eps223_heater_bat_2_reads_bat_1 swap unknown_31 heater_bat_2
run eps223_heater_sband_2_unsigned sub '        type: s1
        doc: degC, ..._SBAND.MEAS_2_ANT. 6/6' '        type: u1
        doc: degC, ..._SBAND.MEAS_2_ANT. 6/6'
run eps223_tail_shift_1B sub '      - id: unknown_39
        size: 12' '      - id: unknown_39
        size: 11'
run eps223_reset_little_endian le_reset '          with no dashboard number to prove it. 0x5a byte 16 or 20.'
run ttc_rx_tx_swapped swap radio_rx_pkt_cntr radio_tx_pkt_cntr
run ttc_can_rx_tx_swapped swap can_rx_pkt_cntr can_tx_pkt_cntr
run ttc_tx_can_tx_swapped swap radio_tx_pkt_cntr can_tx_pkt_cntr
run ttc_crc_can_tx_swapped swap radio_rx_pkt_crc_fail_cntr can_tx_pkt_cntr
run ttc_format_can_rx_swapped swap radio_rx_pkt_format_fail can_rx_pkt_cntr
run ttc_pa_som_swapped swap temp_pa som_temperature
run ttc_reset_little_endian le_reset '      - id: unknown_17
        size: 3'
run mctl_reset_little_endian le_reset '      - id: unknown_5
        size: 2'
run mctl_block_shift_1B sub '      - id: unknown_0
        size: 3' '      - id: unknown_0
        size: 2'
cp $ORIG ksy/robusta3a.ksy
$KSC --target python --outdir satnogsdecoders/decoder ksy/robusta3a.ksy || exit 1
timeout -s INT 420 $PY -m pytest -q -p no:cacheprovider tests/test_robusta3a.py > $LOG 2>&1
echo "original: $(tail -n 1 $LOG)"
