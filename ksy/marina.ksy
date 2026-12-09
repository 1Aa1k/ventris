---
meta:
  id: marina
  title: MARINA Telemetry, CW and Digipeater Decoder
  endian: be
doc-ref: "https://"
# Based on LASARSat satellite decoder
# 2026-07-08 DL7NDR
doc: |
  :field uptime_total: id1.id2.uptime_total
  :field reset_number: id1.id2.reset_number
  :field temp_mcu: id1.id2.temp_mcu
  :field temp_pa: id1.id2.temp_pa
  :field cw_beacon: id1.id2.cw_beacon

  :field digi_dest_callsign: id1.id2.id3.ax25_frame.ax25_header.dest_callsign_raw.callsign_ror.callsign
  :field digi_src_callsign: id1.id2.id3.ax25_frame.ax25_header.src_callsign_raw.callsign_ror.callsign
  :field digi_src_ssid: id1.id2.id3.ax25_frame.ax25_header.src_ssid_raw.ssid
  :field digi_dest_ssid: id1.id2.id3.ax25_frame.ax25_header.dest_ssid_raw.ssid
  :field rpt_instance___callsign: id1.id2.id3.ax25_frame.ax25_header.repeater.rpt_instance.___.rpt_callsign_raw.callsign_ror.callsign
  :field rpt_instance___ssid: id1.id2.id3.ax25_frame.ax25_header.repeater.rpt_instance.___.rpt_ssid_raw.ssid
  :field rpt_instance___hbit: id1.id2.id3.ax25_frame.ax25_header.repeater.rpt_instance.___.rpt_ssid_raw.hbit
  :field digi_ctl: id1.id2.id3.ax25_frame.ax25_header.ctl
  :field digi_pid: id1.id2.id3.ax25_frame.ax25_header.pid
  :field digi_message: id1.id2.id3.ax25_frame.ax25_info.digi_message

  :field mgs_int_mag_temp: id1.id2.id3.id4.ax25_frame.mgs_int_mag_temp
  :field mgs_int_mag_x: id1.id2.id3.id4.ax25_frame.mgs_int_mag_x
  :field mgs_int_mag_y: id1.id2.id3.id4.ax25_frame.mgs_int_mag_y
  :field mgs_int_mag_z: id1.id2.id3.id4.ax25_frame.mgs_int_mag_z
  :field mgs_int_imu_temp: id1.id2.id3.id4.ax25_frame.mgs_int_imu_temp
  :field mgs_int_accel_x: id1.id2.id3.id4.ax25_frame.mgs_int_accel_x
  :field mgs_int_accel_y: id1.id2.id3.id4.ax25_frame.mgs_int_accel_y
  :field mgs_int_accel_z: id1.id2.id3.id4.ax25_frame.mgs_int_accel_z
  :field mgs_int_gyr_x: id1.id2.id3.id4.ax25_frame.mgs_int_gyr_x
  :field mgs_int_gyr_y: id1.id2.id3.id4.ax25_frame.mgs_int_gyr_y
  :field mgs_int_gyr_z: id1.id2.id3.id4.ax25_frame.mgs_int_gyr_z

  :field dest_callsign: id1.id2.id3.id4.ax25_frame.ax25_header.dest_callsign_raw.callsign_ror.callsign
  :field src_callsign: id1.id2.id3.id4.ax25_frame.ax25_header.src_callsign_raw.callsign_ror.callsign
  :field obc_uptime: id1.id2.id3.id4.ax25_frame.obc_uptime
  :field obc_uptime_tot: id1.id2.id3.id4.ax25_frame.obc_uptime_tot
  :field obc_clock_time: id1.id2.id3.id4.ax25_frame.obc_clock_time
  :field obc_free_heap: id1.id2.id3.id4.ax25_frame.obc_free_heap
  :field obc_min_ever_heap: id1.id2.id3.id4.ax25_frame.obc_min_ever_heap
  :field obc_index_last_used_boot_slot: id1.id2.id3.id4.ax25_frame.obc_index_last_used_boot_slot
  :field obc_number_allowed_boot_attempts: id1.id2.id3.id4.ax25_frame.obc_number_allowed_boot_attempts
  :field obc_lifetime_boot_counter: id1.id2.id3.id4.ax25_frame.obc_lifetime_boot_counter
  :field obc_reset_cause: id1.id2.id3.id4.ax25_frame.obc_reset_cause

  :field psu_reset_cnt: id1.id2.id3.id4.ax25_frame.psu_reset_cnt
  :field psu_uptime: id1.id2.id3.id4.ax25_frame.psu_uptime
  :field psu_uptime_tot: id1.id2.id3.id4.ax25_frame.psu_uptime_tot
  :field psu_battery: id1.id2.id3.id4.ax25_frame.psu_battery
  :field psu_temp_bat: id1.id2.id3.id4.ax25_frame.psu_temp_bat
  :field psu_cur_in: id1.id2.id3.id4.ax25_frame.psu_cur_in
  :field psu_cur_out: id1.id2.id3.id4.ax25_frame.psu_cur_out
  :field psu_ch_state_num: id1.id2.id3.id4.ax25_frame.psu_ch_state_num
  :field psu_ch0_state: id1.id2.id3.id4.ax25_frame.psu_ch0_state
  :field psu_ch1_state: id1.id2.id3.id4.ax25_frame.psu_ch1_state
  :field psu_ch2_state: id1.id2.id3.id4.ax25_frame.psu_ch2_state
  :field psu_ch3_state: id1.id2.id3.id4.ax25_frame.psu_ch3_state
  :field psu_ch4_state: id1.id2.id3.id4.ax25_frame.psu_ch4_state
  :field psu_ch5_state: id1.id2.id3.id4.ax25_frame.psu_ch5_state
  :field psu_ch6_state: id1.id2.id3.id4.ax25_frame.psu_ch6_state
  :field psu_sys_state: id1.id2.id3.id4.ax25_frame.psu_sys_state
  :field psu_gnd_wdt: id1.id2.id3.id4.ax25_frame.psu_gnd_wdt
  :field psu_heater_mode: id1.id2.id3.id4.ax25_frame.psu_heater_mode

  :field sol_temp_zp: id1.id2.id3.id4.ax25_frame.sol_temp_zp
  :field sol_temp_xp: id1.id2.id3.id4.ax25_frame.sol_temp_xp
  :field sol_temp_yp: id1.id2.id3.id4.ax25_frame.sol_temp_yp
  :field sol_temp_zn: id1.id2.id3.id4.ax25_frame.sol_temp_zn
  :field sol_temp_xn: id1.id2.id3.id4.ax25_frame.sol_temp_xn
  :field sol_temp_yn: id1.id2.id3.id4.ax25_frame.sol_temp_yn
  :field sol_diode_zp: id1.id2.id3.id4.ax25_frame.sol_diode_zp
  :field sol_diode_xp: id1.id2.id3.id4.ax25_frame.sol_diode_xp
  :field sol_diode_yp: id1.id2.id3.id4.ax25_frame.sol_diode_yp
  :field sol_diode_zn: id1.id2.id3.id4.ax25_frame.sol_diode_zn
  :field sol_diode_xn: id1.id2.id3.id4.ax25_frame.sol_diode_xn
  :field sol_diode_yn: id1.id2.id3.id4.ax25_frame.sol_diode_yn

  :field cls_z_coils_power_setpoint: id1.id2.id3.id4.ax25_frame.cls_z_coils_power_setpoint
  :field cls_z_coil_current: id1.id2.id3.id4.ax25_frame.cls_z_coil_current
  :field cls_z_coil_current_sensor_temp: id1.id2.id3.id4.ax25_frame.cls_z_coil_current_sensor_temp
  :field cls_y_coil_power_setpoint: id1.id2.id3.id4.ax25_frame.cls_y_coil_power_setpoint
  :field cls_y_coil_current: id1.id2.id3.id4.ax25_frame.cls_y_coil_current
  :field cls_y_coil_current_sensor_temp: id1.id2.id3.id4.ax25_frame.cls_y_coil_current_sensor_temp
  :field cls_x_coil_power_setpoint: id1.id2.id3.id4.ax25_frame.cls_x_coil_power_setpoint
  :field cls_x_coil_current: id1.id2.id3.id4.ax25_frame.cls_x_coil_current
  :field cls_x_coil_current_sensor_temp: id1.id2.id3.id4.ax25_frame.cls_x_coil_current_sensor_temp

  :field lod_board_temp: id1.id2.id3.id4.ax25_frame.lod_board_temp
  :field lod_mag_x: id1.id2.id3.id4.ax25_frame.lod_mag_x
  :field lod_mag_y: id1.id2.id3.id4.ax25_frame.lod_mag_y
  :field lod_mag_z: id1.id2.id3.id4.ax25_frame.lod_mag_z
  :field lod_imu_temp: id1.id2.id3.id4.ax25_frame.lod_imu_temp
  :field lod_accel_x: id1.id2.id3.id4.ax25_frame.lod_accel_x
  :field lod_accel_y: id1.id2.id3.id4.ax25_frame.lod_accel_y
  :field lod_accel_z: id1.id2.id3.id4.ax25_frame.lod_accel_z
  :field lod_gyr_x: id1.id2.id3.id4.ax25_frame.lod_gyr_x
  :field lod_gyr_y: id1.id2.id3.id4.ax25_frame.lod_gyr_y
  :field lod_gyr_z: id1.id2.id3.id4.ax25_frame.lod_gyr_z

  :field dest_callsign: id1.id2.id3.id4.id5.ax25_frame.ax25_header.dest_callsign_raw.callsign_ror.callsign
  :field src_callsign: id1.id2.id3.id4.id5.ax25_frame.ax25_header.src_callsign_raw.callsign_ror.callsign
  :field uhf_uptime: id1.id2.id3.id4.id5.ax25_frame.uhf_uptime
  :field uhf_uptime_tot: id1.id2.id3.id4.id5.ax25_frame.uhf_uptime_tot
  :field uhf_reset_cnt: id1.id2.id3.id4.id5.ax25_frame.uhf_reset_cnt
  :field uhf_rf_reset_cnt: id1.id2.id3.id4.id5.ax25_frame.uhf_rf_reset_cnt
  :field uhf_trx_temp: id1.id2.id3.id4.id5.ax25_frame.uhf_trx_temp
  :field uhf_rf_temp: id1.id2.id3.id4.id5.ax25_frame.uhf_rf_temp
  :field uhf_pa_temp: id1.id2.id3.id4.id5.ax25_frame.uhf_pa_temp
  :field uhf_digipeater_cnt: id1.id2.id3.id4.id5.ax25_frame.uhf_digipeater_cnt
  :field uhf_last_digipeater: id1.id2.id3.id4.id5.ax25_frame.uhf_last_digipeater
  :field uhf_rx_cnt: id1.id2.id3.id4.id5.ax25_frame.uhf_rx_cnt
  :field uhf_tx_cnt: id1.id2.id3.id4.id5.ax25_frame.uhf_tx_cnt
  :field uhf_act_rssi_raw: id1.id2.id3.id4.id5.ax25_frame.uhf_act_rssi_raw
  :field uhf_dcd_rssi_raw: id1.id2.id3.id4.id5.ax25_frame.uhf_dcd_rssi_raw

  :field vhf_uptime: id1.id2.id3.id4.id5.ax25_frame.vhf_uptime
  :field vhf_uptime_tot: id1.id2.id3.id4.id5.ax25_frame.vhf_uptime_tot
  :field vhf_reset_cnt: id1.id2.id3.id4.id5.ax25_frame.vhf_reset_cnt
  :field vhf_rf_reset_cnt: id1.id2.id3.id4.id5.ax25_frame.vhf_rf_reset_cnt
  :field vhf_trx_temp: id1.id2.id3.id4.id5.ax25_frame.vhf_trx_temp
  :field vhf_rf_temp: id1.id2.id3.id4.id5.ax25_frame.vhf_rf_temp
  :field vhf_pa_temp: id1.id2.id3.id4.id5.ax25_frame.vhf_pa_temp
  :field vhf_digipeater_cnt: id1.id2.id3.id4.id5.ax25_frame.vhf_digipeater_cnt
  :field vhf_last_digipeater: id1.id2.id3.id4.id5.ax25_frame.vhf_last_digipeater
  :field vhf_rx_cnt: id1.id2.id3.id4.id5.ax25_frame.vhf_rx_cnt
  :field vhf_tx_cnt: id1.id2.id3.id4.id5.ax25_frame.vhf_tx_cnt
  :field vhf_act_rssi_raw: id1.id2.id3.id4.id5.ax25_frame.vhf_act_rssi_raw
  :field vhf_dcd_rssi_raw: id1.id2.id3.id4.id5.ax25_frame.vhf_dcd_rssi_raw

  :field marina_message: id1.id2.id3.id4.id5.ax25_frame.marina_message

seq:
  - id: id1
    type: type1

types:
  type1:
# checking for CW
    seq:
      - id: id2
        type:
          switch-on: message_type1
          cases:
            0x6465206F6D396D61: cw_message # de om9ma
            _: not_cw_message

    instances:
      message_type1:
        type: u8
        pos: 0

  cw_message:
   seq:
     - id: de_om9mar
       type: str
       size: 13
       encoding: ASCII
       valid: '"de om9mar = u"'

     - id: uptime_total_raw
       type: str
       terminator: 0x72  # r
       encoding: UTF-8

     - id: reset_number_raw
       type: str
       terminator: 0x74  # t
       encoding: UTF-8

     - id: temp_mcu_raw
       type: str
       terminator: 0x70  # p
       encoding: UTF-8

     - id: temp_pa_raw
       type: str
       encoding: UTF-8
       terminator: 0x20 #  "space"

     - id: ar
       type: str
       encoding: UTF-8
       size: 2
       valid: '"ar"' # 61 72

   instances:
          uptime_total:
            if: uptime_total_raw.substring(uptime_total_raw.length-1,uptime_total_raw.length) != "." and uptime_total_raw.substring(uptime_total_raw.length-2,uptime_total_raw.length-1) != "." and uptime_total_raw.substring(uptime_total_raw.length-3,uptime_total_raw.length-2) != "." and uptime_total_raw.substring(uptime_total_raw.length-4,uptime_total_raw.length-3) != "." and uptime_total_raw.substring(uptime_total_raw.length-5,uptime_total_raw.length-4) != "." and uptime_total_raw.substring(uptime_total_raw.length-6,uptime_total_raw.length-5) != "." and uptime_total_raw.substring(uptime_total_raw.length-7,uptime_total_raw.length-6) != "." and uptime_total_raw.substring(uptime_total_raw.length-8,uptime_total_raw.length-7) != "." and uptime_total_raw.substring(uptime_total_raw.length-9,uptime_total_raw.length-8) != "."
# "if" checks for "." in field. if found, it returns a "null" but keeps on parsing following fields.
            value: uptime_total_raw.to_i # ('.to_i' will even convert a "-" in front of a number into a negative integer)
          reset_number:
            if: reset_number_raw.substring(reset_number_raw.length-1,reset_number_raw.length) != "." and reset_number_raw.substring(reset_number_raw.length-2,reset_number_raw.length-1) != "." and reset_number_raw.substring(reset_number_raw.length-3,reset_number_raw.length-2) != "." and reset_number_raw.substring(reset_number_raw.length-4,reset_number_raw.length-3) != "." and reset_number_raw.substring(reset_number_raw.length-5,reset_number_raw.length-4) != "." and reset_number_raw.substring(reset_number_raw.length-6,reset_number_raw.length-5) != "." and reset_number_raw.substring(reset_number_raw.length-7,reset_number_raw.length-6) != "." and reset_number_raw.substring(reset_number_raw.length-8,reset_number_raw.length-7) != "." and reset_number_raw.substring(reset_number_raw.length-9,reset_number_raw.length-8) != "."
            value: reset_number_raw.to_i
          temp_mcu:
            if: temp_mcu_raw.substring(temp_mcu_raw.length-1,temp_mcu_raw.length) != "." and temp_mcu_raw.substring(temp_mcu_raw.length-2,temp_mcu_raw.length-1) != "." and temp_mcu_raw.substring(temp_mcu_raw.length-3,temp_mcu_raw.length-2) != "." and temp_mcu_raw.substring(temp_mcu_raw.length-4,temp_mcu_raw.length-3) != "." and temp_mcu_raw.substring(temp_mcu_raw.length-5,temp_mcu_raw.length-4) != "." and temp_mcu_raw.substring(temp_mcu_raw.length-6,temp_mcu_raw.length-5) != "." and temp_mcu_raw.substring(temp_mcu_raw.length-7,temp_mcu_raw.length-6) != "." and temp_mcu_raw.substring(temp_mcu_raw.length-8,temp_mcu_raw.length-7) != "." and temp_mcu_raw.substring(temp_mcu_raw.length-9,temp_mcu_raw.length-8) != "."
            value: temp_mcu_raw.to_i
          temp_pa:
            if: temp_pa_raw.substring(temp_pa_raw.length-1,temp_pa_raw.length) != "." and temp_pa_raw.substring(temp_pa_raw.length-2,temp_pa_raw.length-1) != "." and temp_pa_raw.substring(temp_pa_raw.length-3,temp_pa_raw.length-2) != "." and temp_pa_raw.substring(temp_pa_raw.length-4,temp_pa_raw.length-3) != "." and temp_pa_raw.substring(temp_pa_raw.length-5,temp_pa_raw.length-4) != "." and temp_pa_raw.substring(temp_pa_raw.length-6,temp_pa_raw.length-5) != "." and temp_pa_raw.substring(temp_pa_raw.length-7,temp_pa_raw.length-6) != "." and temp_pa_raw.substring(temp_pa_raw.length-8,temp_pa_raw.length-7) != "." and temp_pa_raw.substring(temp_pa_raw.length-9,temp_pa_raw.length-8) != "."
            value: temp_pa_raw.to_i
          cw_beacon:
            value: '"u"+uptime_total_raw+"r"+reset_number_raw+"t"+temp_mcu_raw+"p"+temp_pa_raw'

# checking for Digi
  not_cw_message:
    seq:
      - id: id3
        type:
          switch-on: message_type2
          cases:
            0x9E9A729A: digi # OM9M
            _: not_digi # going to telemetry beacons

    instances:
      message_type2:
        type: u4
        pos: 14 # beginning of digi callsign

  digi:
    seq:
      - id: ax25_frame
        type: ax25_frame

    types:
      ax25_frame:
        seq:
          - id: ax25_header
            type: ax25_header
          - id: ax25_info
            type: ax25_info_data
            size-eos: true

      ax25_info_data:
        seq:
          - id: digi_message
            type: str
            encoding: utf-8
            size-eos: true

      ax25_header:
        seq:
          - id: dest_callsign_raw
            type: callsign_raw
          - id: dest_ssid_raw
            type: ssid_mask
          - id: src_callsign_raw
            type: callsign_raw
          - id: src_ssid_raw
            type: ssid_mask
          - id: repeater
            type: repeater
            if: (src_ssid_raw.ssid_mask & 0x01) == 0
            doc: 'Repeater flag is set!'
          - id: ctl
            type: u1
          - id: pid
            type: u1

      repeater:
        seq:
          - id: rpt_instance
            type: repeaters
            repeat: until
            repeat-until: ((_.rpt_ssid_raw.ssid_mask & 0x1) == 0x1)
            doc: 'Repeat until no repeater flag is set!'

      repeaters:
        seq:
          - id: rpt_callsign_raw
            type: callsign_raw
          - id: rpt_ssid_raw
            type: ssid_mask

      callsign_raw:
        seq:
          - id: callsign_ror
            process: ror(1)
            size: 6
            type: callsign

      callsign:
        seq:
          - id: callsign
            type: str
            encoding: ASCII
            size: 6

      ssid_mask:
        seq:
          - id: ssid_mask
            type: u1
        instances:
          ssid:
            value: (ssid_mask & 0x1f) >> 1
          hbit:
            value: (ssid_mask & 0x80) >> 7

# checking for beacons
  not_digi:
    seq:
      - id: id4
        type:
          switch-on: message_type3
          cases:
            0x4D47532C: mgs # MGS,
            0x4F42432C: obc # OBC,
            0x5053552C: psu # PSU,
            0x534F4C2C: sol # SOL,
            0x434C532C: cls # CLS,
            0x4C4F442C: lod # LOD,
            _: v_or_u # vhf or uhf beacon

    instances:
      message_type3:
        type: u4
        pos: 16

  mgs:
    seq:
      - id: ax25_frame
        type: ax25_frame

    types:
      ax25_frame:
        seq:
          - id: ax25_header
            type: ax25_header

          - id: mgs_pass_packet_type
            type: str
            terminator: 0x2C
            encoding: utf8
            valid: '"MGS"'
          - id: mgs_int_mag_temp_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: mgs_int_mag_x_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: mgs_int_mag_y_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: mgs_int_mag_z_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: mgs_int_imu_temp_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: mgs_int_accel_x_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: mgs_int_accel_y_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: mgs_int_accel_z_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: mgs_int_gyr_x_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: mgs_int_gyr_y_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: mgs_int_gyr_z_str
            type: str
            size-eos: true
            encoding: utf8

        instances:
          mgs_int_mag_temp:
            value: mgs_int_mag_temp_str.to_i
          mgs_int_mag_x:
            value: mgs_int_mag_x_str.to_i
          mgs_int_mag_y:
            value: mgs_int_mag_y_str.to_i
          mgs_int_mag_z:
            value: mgs_int_mag_z_str.to_i
          mgs_int_imu_temp:
            value: mgs_int_imu_temp_str.to_i
          mgs_int_accel_x:
            value: mgs_int_accel_x_str.to_i
          mgs_int_accel_y:
            value: mgs_int_accel_y_str.to_i
          mgs_int_accel_z:
            value: mgs_int_accel_z_str.to_i
          mgs_int_gyr_x:
            value: mgs_int_gyr_x_str.to_i
          mgs_int_gyr_y:
            value: mgs_int_gyr_y_str.to_i
          mgs_int_gyr_z:
            value: mgs_int_gyr_z_str.to_i

      ax25_header:
        seq:
          - id: dest_callsign_raw
            type: callsign_raw
          - id: dest_ssid_raw
            type: ssid_mask
          - id: src_callsign_raw
            type: callsign_raw
          - id: src_ssid_raw
            type: ssid_mask
          - id: ctl
            type: u1
          - id: pid
            type: u1

      callsign_raw:
        seq:
          - id: callsign_ror
            process: ror(1)
            size: 6
            type: callsign
      callsign:
        seq:
          - id: callsign
            type: str
            encoding: ASCII
            size: 6
            valid:
              any-of: ['"CQ    "','"OM9MAR"']
      ssid_mask:
        seq:
          - id: ssid_mask
            type: u1
        instances:
          ssid:
            value: (ssid_mask & 0x1f) >> 1
          hbit:
            value: (ssid_mask & 0x80) >> 7

  obc:
    seq:
      - id: ax25_frame
        type: ax25_frame

    types:
      ax25_frame:
        seq:
          - id: ax25_header
            type: ax25_header

          - id: obc_pass_packet_type
            type: str
            terminator: 0x2C
            encoding: utf8
            valid: '"OBC"'
          - id: obc_uptime_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: obc_uptime_tot_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: obc_clock_time_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: obc_free_heap_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: obc_min_ever_heap_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: obc_index_last_used_boot_slot_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: obc_number_allowed_boot_attempts_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: obc_lifetime_boot_counter_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: obc_reset_cause
            type: str
            size-eos: true
            encoding: utf8

        instances:
          obc_uptime:
            value: obc_uptime_str.to_i
          obc_uptime_tot:
            value: obc_uptime_tot_str.to_i
          obc_clock_time:
            value: obc_clock_time_str.to_i
          obc_free_heap:
            value: obc_free_heap_str.to_i
          obc_min_ever_heap:
            value: obc_min_ever_heap_str.to_i
          obc_index_last_used_boot_slot:
            value: obc_index_last_used_boot_slot_str.to_i
          obc_number_allowed_boot_attempts:
            value: obc_number_allowed_boot_attempts_str.to_i
          obc_lifetime_boot_counter:
            value: obc_lifetime_boot_counter_str.to_i

      ax25_header:
        seq:
          - id: dest_callsign_raw
            type: callsign_raw
          - id: dest_ssid_raw
            type: ssid_mask
          - id: src_callsign_raw
            type: callsign_raw
          - id: src_ssid_raw
            type: ssid_mask
          - id: ctl
            type: u1
          - id: pid
            type: u1

      callsign_raw:
        seq:
          - id: callsign_ror
            process: ror(1)
            size: 6
            type: callsign
      callsign:
        seq:
          - id: callsign
            type: str
            encoding: ASCII
            size: 6
            valid:
              any-of: ['"CQ    "','"OM9MAR"']
      ssid_mask:
        seq:
          - id: ssid_mask
            type: u1
        instances:
          ssid:
            value: (ssid_mask & 0x1f) >> 1
          hbit:
            value: (ssid_mask & 0x80) >> 7

  psu:
    seq:
      - id: ax25_frame
        type: ax25_frame

    types:
      ax25_frame:
        seq:
          - id: ax25_header
            type: ax25_header

          - id: psu_pass_packet_type
            type: str
            terminator: 0x2C
            encoding: utf8
            valid: '"PSU"'
          - id: psu_rst_cnt_str
            type: str
            terminator: 0x2c
            encoding: utf8
          - id: psu_uptime_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: psu_uptime_tot_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: psu_bat_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: psu_temp_bat_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: psu_cur_in_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: psu_cur_out_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: psu_ch_state_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: psu_sys_state_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: psu_gnd_wdt_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: psu_heater_mode_str
            type: str
            size-eos: true
            encoding: utf8


        instances:
          psu_reset_cnt:
            value: psu_rst_cnt_str.to_i
          psu_uptime:
            value: psu_uptime_str.to_i
          psu_uptime_tot:
            value: psu_uptime_tot_str.to_i
          psu_battery:
            value: psu_bat_str.to_i
          psu_temp_bat:
            value: psu_temp_bat_str.to_i
          psu_cur_in:
            value: psu_cur_in_str.to_i
          psu_cur_out:
            value: psu_cur_out_str.to_i
          psu_ch_state_num:
            value: psu_ch_state_str.to_i(16)
          psu_ch0_state:
            value: (psu_ch_state_num >> 0 ) & 0x01
          psu_ch1_state:
            value: (psu_ch_state_num >> 1 ) & 0x01
          psu_ch2_state:
            value: (psu_ch_state_num >> 2 ) & 0x01
          psu_ch3_state:
            value: (psu_ch_state_num >> 3 ) & 0x01
          psu_ch4_state:
            value: (psu_ch_state_num >> 4 ) & 0x01
          psu_ch5_state:
            value: (psu_ch_state_num >> 5 ) & 0x01
          psu_ch6_state:
            value: (psu_ch_state_num >> 6 ) & 0x01
          psu_sys_state:
            value: psu_sys_state_str.to_i
          psu_gnd_wdt:
            value: psu_gnd_wdt_str.to_i
          psu_heater_mode:
            value: psu_heater_mode_str.to_i

      ax25_header:
        seq:
          - id: dest_callsign_raw
            type: callsign_raw
          - id: dest_ssid_raw
            type: ssid_mask
          - id: src_callsign_raw
            type: callsign_raw
          - id: src_ssid_raw
            type: ssid_mask
          - id: ctl
            type: u1
          - id: pid
            type: u1

      callsign_raw:
        seq:
          - id: callsign_ror
            process: ror(1)
            size: 6
            type: callsign
      callsign:
        seq:
          - id: callsign
            type: str
            encoding: ASCII
            size: 6
            valid:
              any-of: ['"CQ    "','"OM9MAR"']
      ssid_mask:
        seq:
          - id: ssid_mask
            type: u1
        instances:
          ssid:
            value: (ssid_mask & 0x1f) >> 1
          hbit:
            value: (ssid_mask & 0x80) >> 7

  sol:
    seq:
      - id: ax25_frame
        type: ax25_frame

    types:
      ax25_frame:
        seq:
          - id: ax25_header
            type: ax25_header

          - id: sol_pass_packet_type
            type: str
            terminator: 0x2C
            encoding: utf8
            valid: '"SOL"'
          - id: sol_temp_yn_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: sol_temp_xp_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: sol_temp_zp_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: sol_temp_zn_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: sol_temp_xn_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: sol_temp_yp_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: sol_diode_yn_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: sol_diode_xp_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: sol_diode_zp_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: sol_diode_zn_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: sol_diode_xn_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: sol_diode_yp_str
            type: str
            size-eos: true
            encoding: utf8

        instances:
          sol_temp_zp:
            value: 'sol_temp_zp_str == "nan" ? -32768 : sol_temp_zp_str.to_i'
          sol_temp_xp:
            value: 'sol_temp_xp_str == "nan" ? -32768 : sol_temp_xp_str.to_i'
          sol_temp_yp:
            value: 'sol_temp_yp_str == "nan" ? -32768 : sol_temp_yp_str.to_i'
          sol_temp_zn:
            value: 'sol_temp_zn_str == "nan" ? -32768 : sol_temp_zn_str.to_i'
          sol_temp_xn:
            value: 'sol_temp_xn_str == "nan" ? -32768 : sol_temp_xn_str.to_i'
          sol_temp_yn:
            value: 'sol_temp_yn_str == "nan" ? -32768 : sol_temp_yn_str.to_i'
          sol_diode_zp:
            value: 'sol_diode_zp_str == "nan" ? -32768 : sol_diode_zp_str.to_i'
          sol_diode_xp:
            value: 'sol_diode_xp_str == "nan" ? -32768 : sol_diode_xp_str.to_i'
          sol_diode_yp:
            value: 'sol_diode_yp_str == "nan" ? -32768 : sol_diode_yp_str.to_i'
          sol_diode_zn:
            value: 'sol_diode_zn_str == "nan" ? -32768 : sol_diode_zn_str.to_i'
          sol_diode_xn:
            value: 'sol_diode_xn_str == "nan" ? -32768 : sol_diode_xn_str.to_i'
          sol_diode_yn:
            value: 'sol_diode_yn_str == "nan" ? -32768 : sol_diode_yn_str.to_i'

      ax25_header:
        seq:
          - id: dest_callsign_raw
            type: callsign_raw
          - id: dest_ssid_raw
            type: ssid_mask
          - id: src_callsign_raw
            type: callsign_raw
          - id: src_ssid_raw
            type: ssid_mask
          - id: ctl
            type: u1
          - id: pid
            type: u1

      callsign_raw:
        seq:
          - id: callsign_ror
            process: ror(1)
            size: 6
            type: callsign
      callsign:
        seq:
          - id: callsign
            type: str
            encoding: ASCII
            size: 6
            valid:
              any-of: ['"CQ    "','"OM9MAR"']
      ssid_mask:
        seq:
          - id: ssid_mask
            type: u1
        instances:
          ssid:
            value: (ssid_mask & 0x1f) >> 1
          hbit:
            value: (ssid_mask & 0x80) >> 7

  cls:
      seq:
        - id: ax25_frame
          type: ax25_frame

      types:
        ax25_frame:
          seq:
            - id: ax25_header
              type: ax25_header

            - id: cls_pass_packet_type
              type: str
              terminator: 0x2C
              encoding: utf8
              valid: '"CLS"'
            - id: cls_z_coils_power_setpoint_str
              type: str
              terminator: 0x2c
              encoding: utf8
            - id: cls_z_coil_current_str
              type: str
              terminator: 0x2C
              encoding: utf8
            - id: cls_z_coil_current_sensor_temp_str
              type: str
              terminator: 0x2C
              encoding: utf8
            - id: cls_y_coil_power_setpoint_str
              type: str
              terminator: 0x2C
              encoding: utf8
            - id: cls_y_coil_current_str
              type: str
              terminator: 0x2C
              encoding: utf8
            - id: cls_y_coil_current_sensor_temp_str
              type: str
              terminator: 0x2C
              encoding: utf8
            - id: cls_x_coil_power_setpoint_str
              type: str
              terminator: 0x2C
              encoding: utf8
            - id: cls_x_coil_current_str
              type: str
              terminator: 0x2C
              encoding: utf8
            - id: cls_x_coil_current_sensor_temp_str
              type: str
              size-eos: true
              encoding: utf8

          instances:
            cls_z_coils_power_setpoint:
              value: cls_z_coils_power_setpoint_str.to_i
            cls_z_coil_current:
              value: cls_z_coil_current_str.to_i
            cls_z_coil_current_sensor_temp:
              value: cls_z_coil_current_sensor_temp_str.to_i
            cls_y_coil_power_setpoint:
              value: cls_y_coil_power_setpoint_str.to_i
            cls_y_coil_current:
              value: cls_y_coil_current_str.to_i
            cls_y_coil_current_sensor_temp:
              value: cls_y_coil_current_sensor_temp_str.to_i
            cls_x_coil_power_setpoint:
              value: cls_x_coil_power_setpoint_str.to_i
            cls_x_coil_current:
              value: cls_x_coil_current_str.to_i
            cls_x_coil_current_sensor_temp:
              value: cls_x_coil_current_sensor_temp_str.to_i

        ax25_header:
          seq:
            - id: dest_callsign_raw
              type: callsign_raw
            - id: dest_ssid_raw
              type: ssid_mask
            - id: src_callsign_raw
              type: callsign_raw
            - id: src_ssid_raw
              type: ssid_mask
            - id: ctl
              type: u1
            - id: pid
              type: u1

        callsign_raw:
          seq:
            - id: callsign_ror
              process: ror(1)
              size: 6
              type: callsign
        callsign:
          seq:
            - id: callsign
              type: str
              encoding: ASCII
              size: 6
              valid:
                any-of: ['"CQ    "','"OM9MAR"']
        ssid_mask:
          seq:
            - id: ssid_mask
              type: u1
          instances:
            ssid:
              value: (ssid_mask & 0x1f) >> 1
            hbit:
              value: (ssid_mask & 0x80) >> 7

  lod:
    seq:
      - id: ax25_frame
        type: ax25_frame

    types:
      ax25_frame:
        seq:
          - id: ax25_header
            type: ax25_header

          - id: lod_pass_packet_type
            type: str
            terminator: 0x2C
            encoding: utf8
            valid: '"LOD"'
          - id: lod_board_temp_str
            type: str
            terminator: 0x2c
            encoding: utf8
          - id: lod_mag_x_str
            type: str
            terminator: 0x2c
            encoding: utf8
          - id: lod_mag_y_str
            type: str
            terminator: 0x2c
            encoding: utf8
          - id: lod_mag_z_str
            type: str
            terminator: 0x2c
            encoding: utf8
          - id: lod_imu_temp_str
            type: str
            terminator: 0x2c
            encoding: utf8
          - id: lod_accel_x_str
            type: str
            terminator: 0x2c
            encoding: utf8
          - id: lod_accel_y_str
            type: str
            terminator: 0x2c
            encoding: utf8
          - id: lod_accel_z_str
            type: str
            terminator: 0x2c
            encoding: utf8
          - id: lod_gyr_x_str
            type: str
            terminator: 0x2c
            encoding: utf8
          - id: lod_gyr_y_str
            type: str
            terminator: 0x2c
            encoding: utf8
          - id: lod_gyr_z_str
            type: str
            size-eos: true
            encoding: utf8
        
        instances:
          lod_board_temp:
            value: lod_board_temp_str.to_i
          lod_mag_x:
            value: lod_mag_x_str.to_i
          lod_mag_y:
            value: lod_mag_y_str.to_i
          lod_mag_z:
            value: lod_mag_z_str.to_i
          lod_imu_temp:
            value: lod_imu_temp_str.to_i
          lod_accel_x:
            value: lod_accel_x_str.to_i
          lod_accel_y:
            value: lod_accel_y_str.to_i
          lod_accel_z:
            value: lod_accel_z_str.to_i
          lod_gyr_x:
            value: lod_gyr_x_str.to_i
          lod_gyr_y:
            value: lod_gyr_y_str.to_i
          lod_gyr_z:
            value: lod_gyr_z_str.to_i

      ax25_header:
        seq:
          - id: dest_callsign_raw
            type: callsign_raw
          - id: dest_ssid_raw
            type: ssid_mask
          - id: src_callsign_raw
            type: callsign_raw
          - id: src_ssid_raw
            type: ssid_mask
          - id: ctl
            type: u1
          - id: pid
            type: u1

      callsign_raw:
        seq:
          - id: callsign_ror
            process: ror(1)
            size: 6
            type: callsign
      callsign:
        seq:
          - id: callsign
            type: str
            encoding: ASCII
            size: 6
            valid:
              any-of: ['"CQ    "','"OM9MAR"']
      ssid_mask:
        seq:
          - id: ssid_mask
            type: u1
        instances:
          ssid:
            value: (ssid_mask & 0x1f) >> 1
          hbit:
            value: (ssid_mask & 0x80) >> 7

  v_or_u:
    seq:
      - id: id5
        type:
          switch-on: message_type4
          cases:
            0x552C: u # U,
            0x562C: v # V,
            _: marina_message # AX.25 message from MARINA

    instances:
      message_type4:
        type: u2
        pos: 16

  u:
    seq:
      - id: ax25_frame
        type: ax25_frame

    types:
      ax25_frame:
        seq:
          - id: ax25_header
            type: ax25_header

          - id: uhf_packet_id_str
            type: str
            terminator: 0x2C
            encoding: utf8
            valid: '"U"'
          - id: uhf_uptime_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: uhf_uptime_tot_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: uhf_reset_cnt_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: uhf_rf_reset_cnt_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: uhf_trx_temp_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: uhf_rf_temp_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: uhf_pa_temp_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: uhf_digipeater_cnt_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: uhf_last_digipeater_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: uhf_rx_cnt_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: uhf_tx_cnt_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: uhf_act_rssi_raw_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: uhf_dcd_rssi_raw_str
            type: str
            terminator: 0
            encoding: utf8

        instances:
          uhf_uptime:
            value: uhf_uptime_str.to_i
          uhf_uptime_tot:
            value: uhf_uptime_tot_str.to_i
          uhf_reset_cnt:
            value: uhf_reset_cnt_str.to_i
          uhf_rf_reset_cnt:
            value: uhf_rf_reset_cnt_str.to_i
          uhf_trx_temp:
            value: uhf_trx_temp_str.to_i
          uhf_rf_temp:
            value: uhf_rf_temp_str.to_i
          uhf_pa_temp:
            value: uhf_pa_temp_str.to_i
          uhf_digipeater_cnt:
            value: uhf_digipeater_cnt_str.to_i
          uhf_last_digipeater:
            value: uhf_last_digipeater_str
          uhf_rx_cnt:
            value: uhf_rx_cnt_str.to_i
          uhf_tx_cnt:
            value: uhf_tx_cnt_str.to_i
          uhf_act_rssi_raw:
            value: uhf_act_rssi_raw_str.to_i / 2 - 134
          uhf_dcd_rssi_raw:
            value: uhf_dcd_rssi_raw_str.to_i / 2 - 134

      ax25_header:
        seq:
          - id: dest_callsign_raw
            type: callsign_raw
          - id: dest_ssid_raw
            type: ssid_mask
          - id: src_callsign_raw
            type: callsign_raw
          - id: src_ssid_raw
            type: ssid_mask
          - id: ctl
            type: u1
          - id: pid
            type: u1

      callsign_raw:
        seq:
          - id: callsign_ror
            process: ror(1)
            size: 6
            type: callsign
      callsign:
        seq:
          - id: callsign
            type: str
            encoding: ASCII
            size: 6
            valid:
              any-of: ['"CQ    "','"OM9MAR"']
      ssid_mask:
        seq:
          - id: ssid_mask
            type: u1
        instances:
          ssid:
            value: (ssid_mask & 0x1f) >> 1
          hbit:
            value: (ssid_mask & 0x80) >> 7

  v:
    seq:
      - id: ax25_frame
        type: ax25_frame

    types:
      ax25_frame:
        seq:
          - id: ax25_header
            type: ax25_header

          - id: vhf_packet_id_str
            type: str
            terminator: 0x2C
            encoding: utf8
            valid: '"V"'
          - id: vhf_uptime_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: vhf_uptime_tot_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: vhf_reset_cnt_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: vhf_rf_reset_cnt_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: vhf_trx_temp_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: vhf_rf_temp_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: vhf_pa_temp_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: vhf_digipeater_cnt_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: vhf_last_digipeater_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: vhf_rx_cnt_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: vhf_tx_cnt_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: vhf_act_rssi_raw_str
            type: str
            terminator: 0x2C
            encoding: utf8
          - id: vhf_dcd_rssi_raw_str
            type: str
            terminator: 0
            encoding: utf8

        instances:
          vhf_uptime:
            value: vhf_uptime_str.to_i
          vhf_uptime_tot:
            value: vhf_uptime_tot_str.to_i
          vhf_reset_cnt:
            value: vhf_reset_cnt_str.to_i
          vhf_rf_reset_cnt:
            value: vhf_rf_reset_cnt_str.to_i
          vhf_trx_temp:
            value: vhf_trx_temp_str.to_i
          vhf_rf_temp:
            value: vhf_rf_temp_str.to_i
          vhf_pa_temp:
            value: vhf_pa_temp_str.to_i
          vhf_digipeater_cnt:
            value: vhf_digipeater_cnt_str.to_i
          vhf_last_digipeater:
            value: vhf_last_digipeater_str
          vhf_rx_cnt:
            value: vhf_rx_cnt_str.to_i
          vhf_tx_cnt:
            value: vhf_tx_cnt_str.to_i
          vhf_act_rssi_raw:
            value: vhf_act_rssi_raw_str.to_i / 2 - 134
          vhf_dcd_rssi_raw:
            value: vhf_dcd_rssi_raw_str.to_i / 2 - 134

      ax25_header:
        seq:
          - id: dest_callsign_raw
            type: callsign_raw
          - id: dest_ssid_raw
            type: ssid_mask
          - id: src_callsign_raw
            type: callsign_raw
          - id: src_ssid_raw
            type: ssid_mask
          - id: ctl
            type: u1
          - id: pid
            type: u1

      callsign_raw:
        seq:
          - id: callsign_ror
            process: ror(1)
            size: 6
            type: callsign
      callsign:
        seq:
          - id: callsign
            type: str
            encoding: ASCII
            size: 6
            valid:
              any-of: ['"CQ    "','"OM9MAR"']
      ssid_mask:
        seq:
          - id: ssid_mask
            type: u1
        instances:
          ssid:
            value: (ssid_mask & 0x1f) >> 1
          hbit:
            value: (ssid_mask & 0x80) >> 7

  marina_message:
    seq:
      - id: ax25_frame
        type: ax25_frame

    types:
      ax25_frame:
        seq:
          - id: ax25_header
            type: ax25_header

          - id: marina_message
            type: str
            encoding: utf8
            size-eos: true

      ax25_header:
        seq:
          - id: dest_callsign_raw
            type: callsign_raw
          - id: dest_ssid_raw
            type: ssid_mask
          - id: src_callsign_raw
            type: callsign_raw
          - id: src_ssid_raw
            type: ssid_mask
          - id: ctl
            type: u1
          - id: pid
            type: u1

      callsign_raw:
        seq:
          - id: callsign_ror
            process: ror(1)
            size: 6
            type: callsign
      callsign:
        seq:
          - id: callsign
            type: str
            encoding: ASCII
            size: 6
            valid:
              any-of: ['"CQ    "','"OM9MAR"']
      ssid_mask:
        seq:
          - id: ssid_mask
            type: u1
        instances:
          ssid:
            value: (ssid_mask & 0x1f) >> 1
          hbit:
            value: (ssid_mask & 0x80) >> 7
