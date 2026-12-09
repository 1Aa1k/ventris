---
meta:
  id: kostka
  title: KOSTKA slaninky decoder
  endian: be
doc:  |

  :field cw_uptime_total: id1.id2.uptime_total
  :field cw_reset_number: id1.id2.reset_number
  :field cw_temp_mcu: id1.id2.temp_mcu
  :field cw_temp_pa: id1.id2.temp_pa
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

  :field dest_callsign: id1.id2.id3.id4.ax25_header.dest_callsign_raw.callsign_ror.callsign
  :field src_callsign: id1.id2.id3.id4.ax25_header.src_callsign_raw.callsign_ror.callsign
  :field src_ssid: id1.id2.id3.id4.ax25_header.src_ssid_raw.ssid
  :field dest_ssid: id1.id2.id3.id4.ax25_header.dest_ssid_raw.ssid
  :field rpt_callsign: id1.id2.id3.id4.ax25_header.repeater.rpt_instance[0].rpt_callsign_raw.callsign_ror.callsign
  :field ctl: id1.id2.id3.id4.ax25_header.ctl
  :field pid: id1.id2.id3.id4.data.pid
  :field monitor: id1.id2.id3.id4.data.ax25_info.monitor
  :field packet_type_q: id1.id2.id3.id4.data.ax25_info.packet_type_q
  :field item_count: id1.id2.id3.id4.data.ax25_info.item_count
  :field message: id1.id2.id3.id4.data.ax25_info.body.message

  :field obc_sys_stat: id1.id2.id3.id4.data.ax25_info.body.obc_sys_stat
  :field obc_sat_opmode: id1.id2.id3.id4.data.ax25_info.body.obc_sat_opmode
  :field obc_cpu_load_perc: id1.id2.id3.id4.data.ax25_info.body.obc_cpu_load_perc
  :field obc_uptime: id1.id2.id3.id4.data.ax25_info.body.obc_uptime
  :field obc_uptime_tot: id1.id2.id3.id4.data.ax25_info.body.obc_uptime_tot
  :field obc_unix_time: id1.id2.id3.id4.data.ax25_info.body.obc_unix_time
  :field obc_last_err: id1.id2.id3.id4.data.ax25_info.body.obc_last_err
  :field obc_temp_mcu_f: id1.id2.id3.id4.data.ax25_info.body.obc_temp_mcu_f
  :field obc_temp_ext_f: id1.id2.id3.id4.data.ax25_info.body.obc_temp_ext_f
  :field obc_reset_cnt: id1.id2.id3.id4.data.ax25_info.body.obc_reset_cnt
  :field obc_beacon_raw: id1.id2.id3.id4.data.ax25_info.body.obc_beacon_raw

  :field mrg_uptime: id1.id2.id3.id4.data.ax25_info.body.mrg_uptime
  :field mrg_uptime_tot: id1.id2.id3.id4.data.ax25_info.body.mrg_uptime_tot
  :field mrg_reset_cnt: id1.id2.id3.id4.data.ax25_info.body.mrg_reset_cnt
  :field mrg_rf_reset_cnt: id1.id2.id3.id4.data.ax25_info.body.mrg_rf_reset_cnt
  :field mrg_temp_mcu: id1.id2.id3.id4.data.ax25_info.body.mrg_temp_mcu
  :field mrg_temp_rf: id1.id2.id3.id4.data.ax25_info.body.mrg_temp_rf
  :field mrg_temp_pa: id1.id2.id3.id4.data.ax25_info.body.mrg_temp_pa
  :field mrg_digipeater_cnt: id1.id2.id3.id4.data.ax25_info.body.mrg_digipeater_cnt
  :field mrg_last_digipeater: id1.id2.id3.id4.data.ax25_info.body.mrg_last_digipeater
  :field mrg_rx_packet_cnt: id1.id2.id3.id4.data.ax25_info.body.mrg_rx_packet_cnt
  :field mrg_tx_packet_cnt: id1.id2.id3.id4.data.ax25_info.body.mrg_tx_packet_cnt
  :field mrg_act_rssi_raw: id1.id2.id3.id4.data.ax25_info.body.mrg_act_rssi_raw
  :field mrg_dcd_rssi_raw: id1.id2.id3.id4.data.ax25_info.body.mrg_dcd_rssi_raw
  :field mrg_beacon_raw: id1.id2.id3.id4.data.ax25_info.body.mrg_beacon_raw

  :field sol_temp_xp_f: id1.id2.id3.id4.data.ax25_info.body.sol_temp_xp_f
  :field sol_temp_xn_f: id1.id2.id3.id4.data.ax25_info.body.sol_temp_xn_f
  :field sol_temp_yp_f: id1.id2.id3.id4.data.ax25_info.body.sol_temp_yp_f
  :field sol_temp_yn_f: id1.id2.id3.id4.data.ax25_info.body.sol_temp_yn_f
  :field sol_temp_zp_f: id1.id2.id3.id4.data.ax25_info.body.sol_temp_zp_f
  :field sol_volt_xp_f: id1.id2.id3.id4.data.ax25_info.body.sol_volt_xp_f
  :field sol_volt_xn_f: id1.id2.id3.id4.data.ax25_info.body.sol_volt_xn_f
  :field sol_volt_yp_f: id1.id2.id3.id4.data.ax25_info.body.sol_volt_yp_f
  :field sol_volt_yn_f: id1.id2.id3.id4.data.ax25_info.body.sol_volt_yn_f
  :field sol_volt_zp_f: id1.id2.id3.id4.data.ax25_info.body.sol_volt_zp_f
  :field sol_beacon_raw: id1.id2.id3.id4.data.ax25_info.body.sol_beacon_raw

  :field eps_uptime: id1.id2.id3.id4.data.ax25_info.body.eps_uptime
  :field eps_uptime_tot: id1.id2.id3.id4.data.ax25_info.body.eps_uptime_tot
  :field eps_reset_cnt: id1.id2.id3.id4.data.ax25_info.body.eps_reset_cnt
  :field eps_temp_board: id1.id2.id3.id4.data.ax25_info.body.eps_temp_board
  :field eps_temp_bat: id1.id2.id3.id4.data.ax25_info.body.eps_temp_bat
  :field eps_bat_charge: id1.id2.id3.id4.data.ax25_info.body.eps_bat_charge
  :field eps_bat_in: id1.id2.id3.id4.data.ax25_info.body.eps_bat_in
  :field eps_bat_out: id1.id2.id3.id4.data.ax25_info.body.eps_bat_out
  :field eps_unreg: id1.id2.id3.id4.data.ax25_info.body.eps_unreg
  :field eps_ch1: id1.id2.id3.id4.data.ax25_info.body.eps_ch1
  :field eps_ch2: id1.id2.id3.id4.data.ax25_info.body.eps_ch2
  :field eps_ch3: id1.id2.id3.id4.data.ax25_info.body.eps_ch3
  :field eps_ch4: id1.id2.id3.id4.data.ax25_info.body.eps_ch4
  :field eps_ch5: id1.id2.id3.id4.data.ax25_info.body.eps_ch5
  :field eps_ch6: id1.id2.id3.id4.data.ax25_info.body.eps_ch6
  :field eps_gnd_wdt_timeout: id1.id2.id3.id4.data.ax25_info.body.eps_gnd_wdt_timeout
  :field eps_beacon_raw: id1.id2.id3.id4.data.ax25_info.body.eps_beacon_raw

  :field atr_uptime: id1.id2.id3.id4.data.ax25_info.body.atr_uptime
  :field atr_uptime_tot: id1.id2.id3.id4.data.ax25_info.body.atr_uptime_tot
  :field atr_reset_cnt: id1.id2.id3.id4.data.ax25_info.body.atr_reset_cnt
  :field atr_rssi: id1.id2.id3.id4.data.ax25_info.body.atr_rssi
  :field atr_rx_packet_cnt: id1.id2.id3.id4.data.ax25_info.body.atr_rx_packet_cnt
  :field atr_temp_mcu_f: id1.id2.id3.id4.data.ax25_info.body.atr_temp_mcu_f
  :field atr_temp_board_f: id1.id2.id3.id4.data.ax25_info.body.atr_temp_board_f
  :field atr_beacon_raw: id1.id2.id3.id4.data.ax25_info.body.atr_beacon_raw

  :field imu_accel_x_f: id1.id2.id3.id4.data.ax25_info.body.imu_accel_x_f
  :field imu_accel_y_f: id1.id2.id3.id4.data.ax25_info.body.imu_accel_y_f
  :field imu_accel_z_f: id1.id2.id3.id4.data.ax25_info.body.imu_accel_z_f
  :field imu_gyro_x_f: id1.id2.id3.id4.data.ax25_info.body.imu_gyro_x_f
  :field imu_gyro_y_f: id1.id2.id3.id4.data.ax25_info.body.imu_gyro_y_f
  :field imu_gyro_z_f: id1.id2.id3.id4.data.ax25_info.body.imu_gyro_z_f
  :field imu_mag_x_f: id1.id2.id3.id4.data.ax25_info.body.imu_mag_x_f
  :field imu_mag_y_f: id1.id2.id3.id4.data.ax25_info.body.imu_mag_y_f
  :field imu_mag_z_f: id1.id2.id3.id4.data.ax25_info.body.imu_mag_z_f
  :field imu_temp_f: id1.id2.id3.id4.data.ax25_info.body.imu_temp_f
  :field imu_beacon_raw: id1.id2.id3.id4.data.ax25_info.body.imu_beacon_raw

#-------------------------------------------------------------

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
            0x6465206F6B306B73: cw_message # de ok0kst
            _: not_cw_message

    instances:
      message_type1:
        type: u8
        pos: 0

  cw_message:
    seq:
      - id: de_ok0kst
        type: str
        size: 13
        encoding: ASCII
        valid: '"de ok0kst = u"' # 64 65 20 6F 6B 30 6B 73 74 20 3D 20 75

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
        value: uptime_total_raw.to_i
      reset_number:
        value: reset_number_raw.to_i
      temp_mcu:
        value: temp_mcu_raw.to_i
      temp_pa:
        value: temp_pa_raw.to_i
      cw_beacon:
        value: '"de ok0kst = u"+uptime_total_raw+"r"+reset_number_raw+"t"+temp_mcu_raw+"p"+temp_pa_raw'

# checking for Digi
  not_cw_message:
    seq:
      - id: id3
        type:
          switch-on: message_type2
          cases:
            0x9E966096: digi # OK0K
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

# checking for AX.25 telemetry beacons
  not_digi:
    seq:
      - id: id4
        type: ax25_frame
        doc-ref: "https://www.tapr.org/pub_ax25.html"

  ax25_frame:
    seq:
      - id: ax25_header
        type: ax25_header
      - id: data
        type:
          switch-on: ax25_header.ctl & 0x13
          cases:
            0x03: ui_frame
            0x13: ui_frame
            0x00: i_frame
            0x02: i_frame
            0x10: i_frame
            0x12: i_frame
            # 0x11: s_frame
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
        doc: "Repeater flag is set!"
      - id: ctl
        type: u1

  repeater:
    seq:
      - id: rpt_instance
        type: repeaters
        repeat: until
        repeat-until: ((_.rpt_ssid_raw.ssid_mask & 0x1) == 0x1)
        doc: "Repeat until no repeater flag is set!"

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
        valid:
          any-of: ['"CQ    "','"OK0KST"']
  ssid_mask:
    seq:
      - id: ssid_mask
        type: u1
    instances:
      ssid:
        value: (ssid_mask & 0x0f) >> 1
  i_frame:
    seq:
      - id: pid
        type: u1
      - id: ax25_info
        type: tlm
        size-eos: true
  ui_frame:
    seq:
      - id: pid
        type: u1
      - id: ax25_info
        type: tlm
        size-eos: true

 #----------------------------------------------------------

  tlm:
    instances:
      item_counter:
        pos: 0
        type: item_counter_t

      prefix:
        value: 'item_counter.fields.size > 0 ? item_counter.fields[0].value : ""'

      has_prefix:
        value: prefix == "OBC" or prefix == "MRG" or prefix == "SOL" or prefix == "EPS" or prefix == "ATR" or prefix == "IMU"
        doc: "New beacon format starts with a prefix, legacy format is recognized by the number of fields"

      beacon_type:
        value: >-
          has_prefix ? prefix :
          item_counter.fields.size == 9 ? "OBC_LEGACY" :
          item_counter.fields.size == 14 ? "MRG" :
          item_counter.fields.size == 10 ? "SOL_LEGACY" :
          item_counter.fields.size == 15 ? "EPS_LEGACY" :
          "MSG"
        doc: "Legacy MRG beacon starts with the U prefix, so both formats are decoded by the same type"

      body:
        pos: 0
        type:
          switch-on: beacon_type
          cases:
            '"OBC"': obc_v2
            '"EPS"': eps_v2
            '"SOL"': sol_v2
            '"MRG"': mrg
            '"ATR"': atr
            '"IMU"': imu
            '"OBC_LEGACY"': obc
            '"EPS_LEGACY"': eps
            '"SOL_LEGACY"': sol
            _: message

# ---------------------------------------------------------

  message:
    seq:
      - id: message
        type: str
        encoding: UTF-8
        size-eos: true

  item_counter_t:
    seq:
      - id: fields
        type: item_field
        repeat: eos

  item_field:
    seq:
      - id: value
        type: str
        terminator: 0x2C
        eos-error: false
        encoding: ascii

  obc:
    seq:
      - id: obc_sys_stat_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "obc_sys_stat"
      - id: obc_sat_opmode_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "obc_sat_opmode"
      - id: obc_cpu_load_perc_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "obc_cpu_load_perc"
      - id: obc_uptime_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "obc_uptime"
      - id: obc_uptime_tot_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "obc_uptime_tot"
      - id: obc_unix_time_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "obc_unix_time"
      - id: obc_last_err_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "obc_last_err"
      - id: obc_temp_mcu_int_str
        type: str
        terminator: 0x2E
        encoding: ASCII
        doc: "obc_temp_mcu integer part"
      - id: obc_temp_mcu_frac_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "obc_temp_mcu fractional part"
      - id: obc_temp_ext_int_str
        type: str
        terminator: 0x2E
        encoding: ASCII
        doc: "obc_temp_ext integer part"
      - id: obc_temp_ext_frac_str
        type: str
        size-eos: true
        encoding: ASCII
        doc: "obc_temp_ext fractional part"

    instances:
      obc_sys_stat:
        value: obc_sys_stat_str.to_i
      obc_sat_opmode:
        value: obc_sat_opmode_str.to_i
      obc_cpu_load_perc:
        value: obc_cpu_load_perc_str.to_i
      obc_uptime:
        value: obc_uptime_str.to_i
      obc_uptime_tot:
        value: obc_uptime_tot_str.to_i
      obc_unix_time:
        value: obc_unix_time_str.to_i
      obc_last_err:
        value: obc_last_err_str.to_i
      obc_temp_mcu_f:
        value: 'obc_temp_mcu_int_str.to_i >= 0 ? (obc_temp_mcu_int_str.to_i + obc_temp_mcu_frac_str.to_i / 100.0) : (obc_temp_mcu_int_str.to_i - obc_temp_mcu_frac_str.to_i / 100.0)'
      obc_temp_ext_f:
        value: 'obc_temp_ext_int_str.to_i >= 0 ? (obc_temp_ext_int_str.to_i + obc_temp_ext_frac_str.to_i / 100.0) : (obc_temp_ext_int_str.to_i - obc_temp_ext_frac_str.to_i / 100.0)'
      obc_beacon_raw:
        value: 'obc_sys_stat_str+","+obc_sat_opmode_str+","+obc_cpu_load_perc_str+","+obc_uptime_str+","+obc_uptime_tot_str+","+obc_unix_time_str+","+obc_last_err_str+","+obc_temp_mcu_int_str+"."+obc_temp_mcu_frac_str+","+obc_temp_ext_int_str+"."+obc_temp_ext_frac_str'

  mrg:
    seq:
      - id: mrg_packet_id_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "mrg_packet_id_str (U in legacy format, MRG in new format)"
      - id: mrg_uptime_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "mrg_uptime"
      - id: mrg_uptime_tot_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "mrg_uptime_tot"
      - id: mrg_reset_cnt_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "mrg_reset_cnt"
      - id: mrg_rf_reset_cnt_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "mrg_rf_reset_cnt"
      - id: mrg_temp_mcu_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "mrg_temp_mcu"
      - id: mrg_temp_rf_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "mrg_temp_rf"
      - id: mrg_temp_pa_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "mrg_temp_pa"
      - id: mrg_digipeater_cnt_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "mrg_digipeater_cnt"
      - id: mrg_last_digipeater_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "mrg_last_digipeater"
      - id: mrg_rx_packet_cnt_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "mrg_rx_packet_cnt"
      - id: mrg_tx_packet_cnt_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "mrg_tx_packet_cnt"
      - id: mrg_act_rssi_raw_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "mrg_act_rssi_raw"
      - id: mrg_dcd_rssi_raw_str
        type: str
        terminator: 0x00
        eos-error: false
        encoding: UTF-8
        doc: "mrg_dcd_rssi_raw"

    instances:
      mrg_uptime:
        value: mrg_uptime_str.to_i
      mrg_uptime_tot:
        value: mrg_uptime_tot_str.to_i
      mrg_reset_cnt:
        value: mrg_reset_cnt_str.to_i
      mrg_rf_reset_cnt:
        value: mrg_rf_reset_cnt_str.to_i
      mrg_temp_mcu:
        value: mrg_temp_mcu_str.to_i
      mrg_temp_rf:
        value: mrg_temp_rf_str.to_i
      mrg_temp_pa:
        value: mrg_temp_pa_str.to_i
      mrg_digipeater_cnt:
        value: mrg_digipeater_cnt_str.to_i
      mrg_last_digipeater:
        value: mrg_last_digipeater_str
      mrg_rx_packet_cnt:
        value: mrg_rx_packet_cnt_str.to_i
      mrg_tx_packet_cnt:
        value: mrg_tx_packet_cnt_str.to_i
      mrg_act_rssi_raw:
        value: ((mrg_act_rssi_raw_str.to_i /2) - 134)
      mrg_dcd_rssi_raw:
        value: ((mrg_dcd_rssi_raw_str.to_i /2) - 134)
      mrg_beacon_raw:
        value: 'mrg_packet_id_str+","+mrg_uptime_str+","+mrg_uptime_tot_str+","+mrg_reset_cnt_str+","+mrg_rf_reset_cnt_str+","+mrg_temp_mcu_str+","+mrg_temp_rf_str+","+mrg_temp_pa_str+","+mrg_digipeater_cnt_str+","+mrg_last_digipeater_str+","+mrg_rx_packet_cnt_str+","+mrg_tx_packet_cnt_str+","+mrg_act_rssi_raw_str+","+mrg_dcd_rssi_raw_str'

  sol:
    seq:
      - id: sol_temp_xp_int_str
        type: str
        terminator: 0x2E
        encoding: ASCII
        doc: "sol_temp_xp integer part"
      - id: sol_temp_xp_frac_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_temp_xp fractional part"
      - id: sol_temp_xn_int_str
        type: str
        terminator: 0x2E
        encoding: ASCII
        doc: "sol_temp_xn integer part"
      - id: sol_temp_xn_frac_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_temp_xn fractional part"
      - id: sol_temp_yp_int_str
        type: str
        terminator: 0x2E
        encoding: ASCII
        doc: "sol_temp_yp integer part"
      - id: sol_temp_yp_frac_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_temp_yp fractional part"
      - id: sol_temp_yn_int_str
        type: str
        terminator: 0x2E
        encoding: ASCII
        doc: "sol_temp_yn integer part"
      - id: sol_temp_yn_frac_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_temp_yn fractional part"
      - id: sol_temp_zp_int_str
        type: str
        terminator: 0x2E
        encoding: ASCII
        doc: "sol_temp_zp integer part"
      - id: sol_temp_zp_frac_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_temp_zp fractional part"
      - id: sol_volt_xp_int_str
        type: str
        terminator: 0x2E
        encoding: ASCII
        doc: "sol_volt_xp integer part"
      - id: sol_volt_xp_frac_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_volt_xp fractional part"
      - id: sol_volt_xn_int_str
        type: str
        terminator: 0x2E
        encoding: ASCII
        doc: "sol_volt_xn integer part"
      - id: sol_volt_xn_frac_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_volt_xn fractional part"
      - id: sol_volt_yp_int_str
        type: str
        terminator: 0x2E
        encoding: ASCII
        doc: "sol_volt_yp integer part"
      - id: sol_volt_yp_frac_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_volt_yp fractional part"
      - id: sol_volt_yn_int_str
        type: str
        terminator: 0x2E
        encoding: ASCII
        doc: "sol_volt_yn integer part"
      - id: sol_volt_yn_frac_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_volt_yn fractional part"
      - id: sol_volt_zp_int_str
        type: str
        terminator: 0x2E
        encoding: ASCII
        doc: "sol_volt_zp integer part"
      - id: sol_volt_zp_frac_str
        type: str
        size-eos: true
        encoding: ASCII
        doc: "sol_volt_zp fractional part"

    instances:
      sol_temp_xp_f:
        value: 'sol_temp_xp_int_str.to_i >= 0 ? (sol_temp_xp_int_str.to_i + sol_temp_xp_frac_str.to_i / 100.0) : (sol_temp_xp_int_str.to_i - sol_temp_xp_frac_str.to_i / 100.0)'
      sol_temp_xn_f:
        value: 'sol_temp_xn_int_str.to_i >= 0 ? (sol_temp_xn_int_str.to_i + sol_temp_xn_frac_str.to_i / 100.0) : (sol_temp_xn_int_str.to_i - sol_temp_xn_frac_str.to_i / 100.0)'
      sol_temp_yp_f:
        value: 'sol_temp_yp_int_str.to_i >= 0 ? (sol_temp_yp_int_str.to_i + sol_temp_yp_frac_str.to_i / 100.0) : (sol_temp_yp_int_str.to_i - sol_temp_yp_frac_str.to_i / 100.0)'
      sol_temp_yn_f:
        value: 'sol_temp_yn_int_str.to_i >= 0 ? (sol_temp_yn_int_str.to_i + sol_temp_yn_frac_str.to_i / 100.0) : (sol_temp_yn_int_str.to_i - sol_temp_yn_frac_str.to_i / 100.0)'
      sol_temp_zp_f:
        value: 'sol_temp_zp_int_str.to_i >= 0 ? (sol_temp_zp_int_str.to_i + sol_temp_zp_frac_str.to_i / 100.0) : (sol_temp_zp_int_str.to_i - sol_temp_zp_frac_str.to_i / 100.0)'
      sol_volt_xp_f:
        value: 'sol_volt_xp_int_str.to_i >= 0 ? (sol_volt_xp_int_str.to_i + sol_volt_xp_frac_str.to_i / 100.0) : (sol_volt_xp_int_str.to_i - sol_volt_xp_frac_str.to_i / 100.0)'
      sol_volt_xn_f:
        value: 'sol_volt_xn_int_str.to_i >= 0 ? (sol_volt_xn_int_str.to_i + sol_volt_xn_frac_str.to_i / 100.0) : (sol_volt_xn_int_str.to_i - sol_volt_xn_frac_str.to_i / 100.0)'
      sol_volt_yp_f:
        value: 'sol_volt_yp_int_str.to_i >= 0 ? (sol_volt_yp_int_str.to_i + sol_volt_yp_frac_str.to_i / 100.0) : (sol_volt_yp_int_str.to_i - sol_volt_yp_frac_str.to_i / 100.0)'
      sol_volt_yn_f:
        value: 'sol_volt_yn_int_str.to_i >= 0 ? (sol_volt_yn_int_str.to_i + sol_volt_yn_frac_str.to_i / 100.0) : (sol_volt_yn_int_str.to_i - sol_volt_yn_frac_str.to_i / 100.0)'
      sol_volt_zp_f:
        value: 'sol_volt_zp_int_str.to_i >= 0 ? (sol_volt_zp_int_str.to_i + sol_volt_zp_frac_str.to_i / 100.0) : (sol_volt_zp_int_str.to_i - sol_volt_zp_frac_str.to_i / 100.0)'
      sol_beacon_raw:
        value: 'sol_temp_xp_int_str+"."+sol_temp_xp_frac_str+","+sol_temp_xn_int_str+"."+sol_temp_xn_frac_str+","+sol_temp_yp_int_str+"."+sol_temp_yp_frac_str+","+sol_temp_yn_int_str+"."+sol_temp_yn_frac_str+","+sol_temp_zp_int_str+"."+sol_temp_zp_frac_str+","+sol_volt_xp_int_str+"."+sol_volt_xp_frac_str+","+sol_volt_xn_int_str+"."+sol_volt_xn_frac_str+","+sol_volt_yp_int_str+"."+sol_volt_yp_frac_str+","+sol_volt_yn_int_str+"."+sol_volt_yn_frac_str+","+sol_volt_zp_int_str+"."+sol_volt_zp_frac_str'


  eps:
    seq:
      - id: eps_uptime_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "eps_uptime"
      - id: eps_uptime_tot_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "eps_uptime_tot"
      - id: eps_reset_cnt_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "eps_reset_cnt"
      - id: eps_temp_board_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "eps_temp_board"
      - id: eps_temp_bat_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "eps_temp_bat"
      - id: eps_bat_charge_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "eps_bat_charge"
      - id: eps_bat_in_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "eps_bat_in"
      - id: eps_bat_out_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "eps_bat_out"
      - id: eps_unreg_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "eps_unreg"
      - id: eps_ch1_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "eps_ch1"
      - id: eps_ch2_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "eps_ch2"
      - id: eps_ch3_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "eps_ch3"
      - id: eps_ch4_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "eps_ch4"
      - id: eps_ch5_str
        type: str
        terminator: 0x2C
        encoding: UTF-8
        doc: "eps_ch5"
      - id: eps_ch6_str
        type: str
        size-eos: true
        encoding: UTF-8
        doc: "eps_ch6"

    instances:
      eps_uptime:
        value: eps_uptime_str.to_i
      eps_uptime_tot:
        value: eps_uptime_tot_str.to_i
      eps_reset_cnt:
        value: eps_reset_cnt_str.to_i
      eps_temp_board:
        value: eps_temp_board_str.to_i
      eps_temp_bat:
        value: eps_temp_bat_str.to_i
      eps_bat_charge:
        value: eps_bat_charge_str.to_i
      eps_bat_in:
        value: eps_bat_in_str.to_i
      eps_bat_out:
        value: eps_bat_out_str.to_i
      eps_unreg:
        value: eps_unreg_str.to_i
      eps_ch1:
        value: eps_ch1_str.to_i
      eps_ch2:
        value: eps_ch2_str.to_i
      eps_ch3:
        value: eps_ch3_str.to_i
      eps_ch4:
        value: eps_ch4_str.to_i
      eps_ch5:
        value: eps_ch5_str.to_i
      eps_ch6:
        value: eps_ch6_str.to_i
      eps_beacon_raw:
        value: 'eps_uptime_str+","+eps_uptime_tot_str+","+eps_reset_cnt_str+","+eps_temp_board_str+","+eps_temp_bat_str+","+eps_bat_charge_str+","+eps_bat_in_str+","+eps_bat_out_str+","+eps_unreg_str+","+eps_ch1_str+","+eps_ch2_str+","+eps_ch3_str+","+eps_ch4_str+","+eps_ch5_str+","+eps_ch6_str'

# ---------------------------------------------------------
# New beacon format: type prefix followed by integer values,
# temperatures in 0.01 degC and voltages in 0.01 mV

  obc_v2:
    seq:
      - id: beacon_prefix
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "beacon_prefix (OBC)"
      - id: obc_sys_stat_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "obc_sys_stat"
      - id: obc_sat_opmode_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "obc_sat_opmode"
      - id: obc_cpu_load_perc_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "obc_cpu_load_perc"
      - id: obc_uptime_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "obc_uptime"
      - id: obc_uptime_tot_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "obc_uptime_tot"
      - id: obc_unix_time_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "obc_unix_time"
      - id: obc_last_err_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "obc_last_err"
      - id: obc_temp_mcu_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "obc_temp_mcu [0.01 degC]"
      - id: obc_temp_ext_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "obc_temp_ext [0.01 degC]"
      - id: obc_reset_cnt_str
        type: str
        size-eos: true
        encoding: ASCII
        doc: "obc_reset_cnt"

    instances:
      obc_sys_stat:
        value: obc_sys_stat_str.to_i
      obc_sat_opmode:
        value: obc_sat_opmode_str.to_i
      obc_cpu_load_perc:
        value: obc_cpu_load_perc_str.to_i
      obc_uptime:
        value: obc_uptime_str.to_i
      obc_uptime_tot:
        value: obc_uptime_tot_str.to_i
      obc_unix_time:
        value: obc_unix_time_str.to_i
      obc_last_err:
        value: obc_last_err_str.to_i
      obc_temp_mcu_f:
        value: obc_temp_mcu_str.to_i / 100.0
      obc_temp_ext_f:
        value: obc_temp_ext_str.to_i / 100.0
      obc_reset_cnt:
        value: obc_reset_cnt_str.to_i
      obc_beacon_raw:
        pos: 0
        size-eos: true
        type: str
        encoding: ASCII

  eps_v2:
    seq:
      - id: beacon_prefix
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "beacon_prefix (EPS)"
      - id: eps_uptime_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "eps_uptime"
      - id: eps_uptime_tot_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "eps_uptime_tot"
      - id: eps_reset_cnt_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "eps_reset_cnt"
      - id: eps_temp_board_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "eps_temp_board"
      - id: eps_temp_bat_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "eps_temp_bat"
      - id: eps_bat_charge_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "eps_bat_charge"
      - id: eps_bat_in_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "eps_bat_in"
      - id: eps_bat_out_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "eps_bat_out"
      - id: eps_unreg_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "eps_unreg"
      - id: eps_ch1_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "eps_ch1"
      - id: eps_ch2_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "eps_ch2"
      - id: eps_ch3_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "eps_ch3"
      - id: eps_ch4_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "eps_ch4"
      - id: eps_ch5_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "eps_ch5"
      - id: eps_ch6_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "eps_ch6"
      - id: eps_gnd_wdt_timeout_str
        type: str
        size-eos: true
        encoding: ASCII
        doc: "eps_gnd_wdt_timeout"

    instances:
      eps_uptime:
        value: eps_uptime_str.to_i
      eps_uptime_tot:
        value: eps_uptime_tot_str.to_i
      eps_reset_cnt:
        value: eps_reset_cnt_str.to_i
      eps_temp_board:
        value: eps_temp_board_str.to_i
      eps_temp_bat:
        value: eps_temp_bat_str.to_i
      eps_bat_charge:
        value: eps_bat_charge_str.to_i
      eps_bat_in:
        value: eps_bat_in_str.to_i
      eps_bat_out:
        value: eps_bat_out_str.to_i
      eps_unreg:
        value: eps_unreg_str.to_i
      eps_ch1:
        value: eps_ch1_str.to_i
      eps_ch2:
        value: eps_ch2_str.to_i
      eps_ch3:
        value: eps_ch3_str.to_i
      eps_ch4:
        value: eps_ch4_str.to_i
      eps_ch5:
        value: eps_ch5_str.to_i
      eps_ch6:
        value: eps_ch6_str.to_i
      eps_gnd_wdt_timeout:
        value: eps_gnd_wdt_timeout_str.to_i
      eps_beacon_raw:
        pos: 0
        size-eos: true
        type: str
        encoding: ASCII

  sol_v2:
    seq:
      - id: beacon_prefix
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "beacon_prefix (SOL)"
      - id: sol_temp_xp_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_temp_xp [0.01 degC]"
      - id: sol_temp_xn_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_temp_xn [0.01 degC]"
      - id: sol_temp_yp_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_temp_yp [0.01 degC]"
      - id: sol_temp_yn_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_temp_yn [0.01 degC]"
      - id: sol_temp_zp_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_temp_zp [0.01 degC]"
      - id: sol_volt_xp_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_volt_xp [0.01 mV]"
      - id: sol_volt_xn_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_volt_xn [0.01 mV]"
      - id: sol_volt_yp_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_volt_yp [0.01 mV]"
      - id: sol_volt_yn_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "sol_volt_yn [0.01 mV]"
      - id: sol_volt_zp_str
        type: str
        size-eos: true
        encoding: ASCII
        doc: "sol_volt_zp [0.01 mV]"

    instances:
      sol_temp_xp_f:
        value: sol_temp_xp_str.to_i / 100.0
      sol_temp_xn_f:
        value: sol_temp_xn_str.to_i / 100.0
      sol_temp_yp_f:
        value: sol_temp_yp_str.to_i / 100.0
      sol_temp_yn_f:
        value: sol_temp_yn_str.to_i / 100.0
      sol_temp_zp_f:
        value: sol_temp_zp_str.to_i / 100.0
      sol_volt_xp_f:
        value: sol_volt_xp_str.to_i / 100000.0
      sol_volt_xn_f:
        value: sol_volt_xn_str.to_i / 100000.0
      sol_volt_yp_f:
        value: sol_volt_yp_str.to_i / 100000.0
      sol_volt_yn_f:
        value: sol_volt_yn_str.to_i / 100000.0
      sol_volt_zp_f:
        value: sol_volt_zp_str.to_i / 100000.0
      sol_beacon_raw:
        pos: 0
        size-eos: true
        type: str
        encoding: ASCII

  atr:
    seq:
      - id: beacon_prefix
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "beacon_prefix (ATR)"
      - id: atr_uptime_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "atr_uptime"
      - id: atr_uptime_tot_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "atr_uptime_tot"
      - id: atr_reset_cnt_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "atr_reset_cnt"
      - id: atr_rssi_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "atr_rssi"
      - id: atr_rx_packet_cnt_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "atr_rx_packet_cnt"
      - id: atr_temp_mcu_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "atr_temp_mcu [0.01 degC], 0 if not valid"
      - id: atr_temp_board_str
        type: str
        size-eos: true
        encoding: ASCII
        doc: "atr_temp_board [0.01 degC], 0 if not valid"

    instances:
      atr_uptime:
        value: atr_uptime_str.to_i
      atr_uptime_tot:
        value: atr_uptime_tot_str.to_i
      atr_reset_cnt:
        value: atr_reset_cnt_str.to_i
      atr_rssi:
        value: atr_rssi_str.to_i
      atr_rx_packet_cnt:
        value: atr_rx_packet_cnt_str.to_i
      atr_temp_mcu_f:
        value: atr_temp_mcu_str.to_i / 100.0
      atr_temp_board_f:
        value: atr_temp_board_str.to_i / 100.0
      atr_beacon_raw:
        pos: 0
        size-eos: true
        type: str
        encoding: ASCII

  imu:
    seq:
      - id: beacon_prefix
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "beacon_prefix (IMU)"
      - id: imu_accel_x_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "imu_accel_x [0.01 of IMU value]"
      - id: imu_accel_y_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "imu_accel_y [0.01 of IMU value]"
      - id: imu_accel_z_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "imu_accel_z [0.01 of IMU value]"
      - id: imu_gyro_x_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "imu_gyro_x [0.01 of IMU value]"
      - id: imu_gyro_y_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "imu_gyro_y [0.01 of IMU value]"
      - id: imu_gyro_z_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "imu_gyro_z [0.01 of IMU value]"
      - id: imu_mag_x_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "imu_mag_x [0.01 of IMU value]"
      - id: imu_mag_y_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "imu_mag_y [0.01 of IMU value]"
      - id: imu_mag_z_str
        type: str
        terminator: 0x2C
        encoding: ASCII
        doc: "imu_mag_z [0.01 of IMU value]"
      - id: imu_temp_str
        type: str
        size-eos: true
        encoding: ASCII
        doc: "imu_temp [0.01 degC]"

    instances:
      imu_accel_x_f:
        value: imu_accel_x_str.to_i / 100.0
      imu_accel_y_f:
        value: imu_accel_y_str.to_i / 100.0
      imu_accel_z_f:
        value: imu_accel_z_str.to_i / 100.0
      imu_gyro_x_f:
        value: imu_gyro_x_str.to_i / 100.0
      imu_gyro_y_f:
        value: imu_gyro_y_str.to_i / 100.0
      imu_gyro_z_f:
        value: imu_gyro_z_str.to_i / 100.0
      imu_mag_x_f:
        value: imu_mag_x_str.to_i / 100.0
      imu_mag_y_f:
        value: imu_mag_y_str.to_i / 100.0
      imu_mag_z_f:
        value: imu_mag_z_str.to_i / 100.0
      imu_temp_f:
        value: imu_temp_str.to_i / 100.0
      imu_beacon_raw:
        pos: 0
        size-eos: true
        type: str
        encoding: ASCII
