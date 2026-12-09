---
meta:
  id: erminaz2
  title: ERMINAZ-2 telemetry
  endian: be
  bit-endian: be
  ks-version: '0.10'
doc-ref: https://amsat-dl.org
doc: |
  Decoder for the ERMINAZ-2 pico-satellites (AMSAT-DL) as received by
  gr_satellites: a CCSDS TM transfer frame carrying one CCSDS space packet
  (APID 300 basic telemetry, APID 400 sensor board telemetry, APID 600
  digipeater message). Layout and names follow the mission database (XTCE).

  :field tf_version_number: frame.tf_version_number
  :field spacecraft_id: frame.spacecraft_id
  :field virtual_channel_id: frame.virtual_channel_id
  :field ocf_flag: frame.ocf_flag
  :field master_channel_frame_count: frame.master_channel_frame_count
  :field virtual_channel_frame_count: frame.virtual_channel_frame_count
  :field first_header_pointer: frame.first_header_pointer
  :field clcw_control_word_type: frame.ocf.control_word_type
  :field clcw_version_number: frame.ocf.version_number
  :field clcw_status_field: frame.ocf.status_field
  :field clcw_cop_in_effect: frame.ocf.cop_in_effect
  :field clcw_virtual_channel_identification: frame.ocf.virtual_channel_identification
  :field clcw_no_rf_available: frame.ocf.no_rf_available
  :field clcw_no_bit_lock: frame.ocf.no_bit_lock
  :field clcw_lockout: frame.ocf.lockout
  :field clcw_wait: frame.ocf.wait
  :field clcw_retransmit: frame.ocf.retransmit
  :field clcw_farm_b_counter: frame.ocf.farm_b_counter
  :field clcw_report_value: frame.ocf.report_value
  :field ccsds_version: frame.data_field.packet.version
  :field ccsds_type: frame.data_field.packet.type
  :field ccsds_sec_hdr_flag: frame.data_field.packet.sec_hdr_flag
  :field ccsds_apid: frame.data_field.packet.apid
  :field ccsds_group_flags: frame.data_field.packet.group_flags
  :field ccsds_sequence_count: frame.data_field.packet.sequence_count
  :field ccsds_packet_length: frame.data_field.packet.packet_length
  :field power_current: frame.data_field.packet.payload.power.current
  :field power_voltage: frame.data_field.packet.payload.power.voltage
  :field power_voltage_alt: frame.data_field.packet.payload.power.voltage_alt
  :field power_temperature_die: frame.data_field.packet.payload.power.temperature_die
  :field power_temperature: frame.data_field.packet.payload.power.temperature
  :field power_current_min: frame.data_field.packet.payload.power.current_min
  :field power_voltage_min: frame.data_field.packet.payload.power.voltage_min
  :field power_temperature_min: frame.data_field.packet.payload.power.temperature_min
  :field power_current_max: frame.data_field.packet.payload.power.current_max
  :field power_voltage_max: frame.data_field.packet.payload.power.voltage_max
  :field power_temperature_max: frame.data_field.packet.payload.power.temperature_max
  :field power_current_avg: frame.data_field.packet.payload.power.current_avg
  :field power_voltage_avg: frame.data_field.packet.payload.power.voltage_avg
  :field power_temperature_avg: frame.data_field.packet.payload.power.temperature_avg
  :field power_tte: frame.data_field.packet.payload.power.tte
  :field power_repcap: frame.data_field.packet.payload.power.repcap
  :field power_fullrepcap: frame.data_field.packet.payload.power.fullrepcap
  :field power_soc: frame.data_field.packet.payload.power.soc
  :field power_temp_mcu: frame.data_field.packet.payload.power.temp_mcu
  :field power_rtc_vbat: frame.data_field.packet.payload.power.rtc_vbat
  :field antenna_deploy_test_voltage: frame.data_field.packet.payload.antenna.deploy_test_voltage
  :field antenna_deploy_test_current: frame.data_field.packet.payload.antenna.deploy_test_current
  :field antenna_deploy_test_result: frame.data_field.packet.payload.antenna.deploy_test_result
  :field antenna_deploy_avg_voltage: frame.data_field.packet.payload.antenna.deploy_avg_voltage
  :field antenna_deploy_avg_current: frame.data_field.packet.payload.antenna.deploy_avg_current
  :field antenna_deploy_time: frame.data_field.packet.payload.antenna.deploy_time
  :field antenna_deploy_status: frame.data_field.packet.payload.antenna.deploy_status
  :field antenna_deploy_retry_count: frame.data_field.packet.payload.antenna.deploy_retry_count
  :field antenna_ant_first_deploy: frame.data_field.packet.payload.antenna.ant_first_deploy
  :field uptime: frame.data_field.packet.payload.uptime
  :field ror: frame.data_field.packet.payload.ror
  :field ror_unknown: frame.data_field.packet.payload.ror_unknown
  :field ror_low_power: frame.data_field.packet.payload.ror_low_power
  :field ror_window_watchdog: frame.data_field.packet.payload.ror_window_watchdog
  :field ror_independent_watchdog: frame.data_field.packet.payload.ror_independent_watchdog
  :field ror_software: frame.data_field.packet.payload.ror_software
  :field ror_power_on_power_down: frame.data_field.packet.payload.ror_power_on_power_down
  :field ror_external_reset_pin: frame.data_field.packet.payload.ror_external_reset_pin
  :field ror_brownout: frame.data_field.packet.payload.ror_brownout
  :field settings_first_deploy: frame.data_field.packet.payload.settings.first_deploy
  :field settings_low_power_counter: frame.data_field.packet.payload.settings.low_power_counter
  :field settings_iwdg_counter: frame.data_field.packet.payload.settings.iwdg_counter
  :field settings_swrst_counter: frame.data_field.packet.payload.settings.swrst_counter
  :field settings_brownout_counter: frame.data_field.packet.payload.settings.brownout_counter
  :field settings_trx_delay: frame.data_field.packet.payload.settings.trx_delay
  :field status_power_safe: frame.data_field.packet.payload.status.power_safe
  :field status_power_mon_fail: frame.data_field.packet.payload.status.power_mon_fail
  :field status_clcw_vcid0: frame.data_field.packet.payload.status.clcw_vcid0
  :field status_clcw_vcid1: frame.data_field.packet.payload.status.clcw_vcid1
  :field status_fct_en: frame.data_field.packet.payload.status.fct_en
  :field status_ssdv_last_error: frame.data_field.packet.payload.status.ssdv_last_error
  :field status_ssdv_last_frame_count: frame.data_field.packet.payload.status.ssdv_last_frame_count
  :field status_ssdv_file_number: frame.data_field.packet.payload.status.ssdv_file_number
  :field status_sd_state: frame.data_field.packet.payload.status.sd_state
  :field status_sd_last_error: frame.data_field.packet.payload.status.sd_last_error
  :field status_sb_cur_state: frame.data_field.packet.payload.status.sb_cur_state
  :field status_sb_last_error: frame.data_field.packet.payload.status.sb_last_error
  :field status_xfer_last_cmd: frame.data_field.packet.payload.status.xfer_last_cmd
  :field status_xfer_last_cmd_error: frame.data_field.packet.payload.status.xfer_last_cmd_error
  :field status_xfer_rxfsm_cur_state: frame.data_field.packet.payload.status.xfer_rxfsm_cur_state
  :field status_xfer_last_error_state: frame.data_field.packet.payload.status.xfer_last_error_state
  :field status_xfer_last_rxfsm_error: frame.data_field.packet.payload.status.xfer_last_rxfsm_error
  :field status_xfer_byte_stored: frame.data_field.packet.payload.status.xfer_byte_stored
  :field status_xfer_rb_remaining: frame.data_field.packet.payload.status.xfer_rb_remaining
  :field status_xfer_nak_count: frame.data_field.packet.payload.status.xfer_nak_count
  :field radio_rx_frames_invalid: frame.data_field.packet.payload.radio.rx_frames_invalid
  :field radio_tx_frames: frame.data_field.packet.payload.radio.tx_frames
  :field radio_rx_frames: frame.data_field.packet.payload.radio.rx_frames
  :field radio_rx_corrected_bits: frame.data_field.packet.payload.radio.rx_corrected_bits
  :field radio_rssi: frame.data_field.packet.payload.radio.rssi
  :field radio_freq_tracking: frame.data_field.packet.payload.radio.freq_tracking
  :field radio_agc: frame.data_field.packet.payload.radio.agc
  :field radio_datarate_tracking: frame.data_field.packet.payload.radio.datarate_tracking
  :field radio_phase_tracking: frame.data_field.packet.payload.radio.phase_tracking
  :field radio_rf_freq_tracking: frame.data_field.packet.payload.radio.rf_freq_tracking
  :field sb_timestamp: frame.data_field.packet.payload.timestamp
  :field radioactivity_timestamp: frame.data_field.packet.payload.radioactivity.timestamp
  :field radioactivity_integration_time: frame.data_field.packet.payload.radioactivity.integration_time
  :field radioactivity_counts: frame.data_field.packet.payload.radioactivity.counts
  :field radioactivity_doserate_raw: frame.data_field.packet.payload.radioactivity.doserate_raw
  :field radioactivity_doserate: frame.data_field.packet.payload.radioactivity.doserate_present.value
  :field sb_temperature: frame.data_field.packet.payload.temperature
  :field rotation_real: frame.data_field.packet.payload.rotation.real
  :field rotation_i: frame.data_field.packet.payload.rotation.i
  :field rotation_j: frame.data_field.packet.payload.rotation.j
  :field rotation_k: frame.data_field.packet.payload.rotation.k
  :field rotation_estimated_accuracy: frame.data_field.packet.payload.rotation.estimated_accuracy
  :field magnetic_field_x: frame.data_field.packet.payload.magnetic_field.x
  :field magnetic_field_y: frame.data_field.packet.payload.magnetic_field.y
  :field magnetic_field_z: frame.data_field.packet.payload.magnetic_field.z
  :field magnetic_field_raw_x: frame.data_field.packet.payload.magnetic_field_raw.x
  :field magnetic_field_raw_y: frame.data_field.packet.payload.magnetic_field_raw.y
  :field magnetic_field_raw_z: frame.data_field.packet.payload.magnetic_field_raw.z
  :field magnetic_field_raw_timestamp: frame.data_field.packet.payload.magnetic_field_raw.timestamp
  :field angular_velocity_ang_vel_x: frame.data_field.packet.payload.angular_velocity.ang_vel_x
  :field angular_velocity_ang_vel_y: frame.data_field.packet.payload.angular_velocity.ang_vel_y
  :field angular_velocity_ang_vel_z: frame.data_field.packet.payload.angular_velocity.ang_vel_z
  :field angular_velocity_real: frame.data_field.packet.payload.angular_velocity.real
  :field angular_velocity_i: frame.data_field.packet.payload.angular_velocity.i
  :field angular_velocity_j: frame.data_field.packet.payload.angular_velocity.j
  :field angular_velocity_k: frame.data_field.packet.payload.angular_velocity.k
  :field angular_velocity_raw_x: frame.data_field.packet.payload.angular_velocity_raw.x
  :field angular_velocity_raw_y: frame.data_field.packet.payload.angular_velocity_raw.y
  :field angular_velocity_raw_z: frame.data_field.packet.payload.angular_velocity_raw.z
  :field angular_velocity_raw_temperature: frame.data_field.packet.payload.angular_velocity_raw.temperature
  :field angular_velocity_raw_timestamp: frame.data_field.packet.payload.angular_velocity_raw.timestamp
  :field acceleration_x: frame.data_field.packet.payload.acceleration.x
  :field acceleration_y: frame.data_field.packet.payload.acceleration.y
  :field acceleration_z: frame.data_field.packet.payload.acceleration.z
  :field acceleration_raw_x: frame.data_field.packet.payload.acceleration_raw.x
  :field acceleration_raw_y: frame.data_field.packet.payload.acceleration_raw.y
  :field acceleration_raw_z: frame.data_field.packet.payload.acceleration_raw.z
  :field acceleration_raw_timestamp: frame.data_field.packet.payload.acceleration_raw.timestamp
  :field digipeater_radio_config: frame.data_field.packet.payload.radio_config
  :field digipeater_to: frame.data_field.packet.payload.to
  :field digipeater_fm: frame.data_field.packet.payload.fm
  :field digipeater_msg: frame.data_field.packet.payload.msg

seq:
  - id: frame
    type: tm_frame
types:
  tm_frame:
    doc: |
      CCSDS TM Space Data Link transfer frame (OSDLP), 223 octets: the
      RS(255,223) information block with the parity removed.
    seq:
      - id: channel_id
        type: u2
        valid:
          expr: (_ >> 14) == 0 and (_ & 0x1) == 1 and _root._io.size == 223
      - id: master_channel_frame_count
        type: u1
      - id: virtual_channel_frame_count
        type: u1
      - id: data_field_status
        type: u2
        valid:
          expr: (_ & 0xf800) == 0x1800
        doc: |
          No secondary header, no sync flag, packet order flag 0, segment
          length ID 0b11.
      - id: data_field
        size: _root._io.size - 10
        type:
          switch-on: first_header_pointer
          cases:
            0: data_field
      - id: ocf
        type: clcw
        doc: Operational control field, the CLCW reporting the on-board TC (FARM) state.
    instances:
      tf_version_number:
        value: channel_id >> 14
      spacecraft_id:
        value: (channel_id >> 4) & 0x3ff
      virtual_channel_id:
        value: (channel_id >> 1) & 0x7
      ocf_flag:
        value: channel_id & 0x1
      first_header_pointer:
        value: data_field_status & 0x7ff
  data_field:
    doc: One space packet at the start, the rest is idle data (0xe0).
    seq:
      - id: packet
        type: space_packet
      - id: idle_data
        size-eos: true
  space_packet:
    seq:
      - id: packet_id
        type: u2
        valid:
          expr: (_ >> 12) == 0
        doc: Version 0, type TM.
      - id: packet_sequence
        type: u2
      - id: packet_length
        type: u2
        valid:
          expr: _ + 7 <= _io.size and (apid != 300 or _ == 119) and (apid != 400 or _ == 129)
        doc: Packet data field length in octets minus one.
      - id: payload
        size: packet_length + 1
        type:
          switch-on: 'apid == 400 and sensor_board_fill == 0xdeadbeaf ? 0 : apid'
          cases:
            300: telemetry_basic
            400: telemetry_sensor_board
            600: digipeater_message
    instances:
      sensor_board_fill:
        pos: 10
        type: u4
        doc: |
          Without sensor board data the satellite sends the APID 400 packet
          filled with 0xdeadbeaf; such a packet is not decoded.
      version:
        value: packet_id >> 13
      type:
        value: (packet_id >> 12) & 0x1
      sec_hdr_flag:
        value: (packet_id >> 11) & 0x1
      apid:
        value: packet_id & 0x7ff
        doc: |
          100 management response, 101 ping response / telemetry map,
          111 command acknowledgement, 300 basic telemetry, 400 sensor
          board telemetry, 500 SSDV, 600 digipeater, 700 file transfer
          reply, 701 file transfer control. Only 300, 400 and 600 are
          decoded; the others are opaque in the mission database too, and
          an SSDV chunk (256 octets) does not fit into one frame.
      group_flags:
        value: packet_sequence >> 14
      sequence_count:
        value: packet_sequence & 0x3fff
  telemetry_basic:
    doc: APID 300, basic telemetry of the board.
    seq:
      - id: power
        type: power
      - id: antenna
        type: antenna
      - id: uptime
        type: u4
      - id: ror
        type: u1
        doc: |
          Reasons of the last reset, one bit per reset_cause_t value
          (bit n set: cause n), as in the firmware:
          0 unknown, 1 low power, 2 window watchdog, 3 independent
          watchdog, 4 software, 5 power-on/power-down, 6 external reset
          pin, 7 brownout. On STM32 every internal reset also sets the
          external pin flag.
      - id: settings
        type: settings
      - id: status
        type: status
      - id: radio
        type: radio
    instances:
      ror_unknown:
        value: (ror >> 0) & 1
      ror_low_power:
        value: (ror >> 1) & 1
      ror_window_watchdog:
        value: (ror >> 2) & 1
      ror_independent_watchdog:
        value: (ror >> 3) & 1
      ror_software:
        value: (ror >> 4) & 1
      ror_power_on_power_down:
        value: (ror >> 5) & 1
      ror_external_reset_pin:
        value: (ror >> 6) & 1
      ror_brownout:
        value: (ror >> 7) & 1
  power:
    seq:
      - id: current
        type: s2
      - id: voltage
        type: u2
      - id: voltage_alt
        type: u2
      - id: temperature_die
        type: s1
      - id: temperature
        type: s1
      - id: current_min
        type: s2
      - id: voltage_min
        type: u2
      - id: temperature_min
        type: s1
      - id: current_max
        type: s2
      - id: voltage_max
        type: u2
      - id: temperature_max
        type: s1
      - id: current_avg
        type: s2
      - id: voltage_avg
        type: u2
      - id: temperature_avg
        type: s1
      - id: tte
        type: u2
      - id: repcap
        type: s2
      - id: fullrepcap
        type: s2
      - id: soc
        type: s1
      - id: temp_mcu
        type: s1
      - id: rtc_vbat
        type: s2
  antenna:
    seq:
      - id: deploy_test_voltage
        type: s2
      - id: deploy_test_current
        type: s2
      - id: deploy_test_result
        type: u1
      - id: deploy_avg_voltage
        type: s2
      - id: deploy_avg_current
        type: s2
      - id: deploy_time
        type: u1
      - id: deploy_status
        type: u1
      - id: deploy_retry_count
        type: u1
      - id: ant_first_deploy
        type: u1
  settings:
    seq:
      - id: first_deploy
        type: u1
      - id: low_power_counter
        type: u2
      - id: iwdg_counter
        type: u2
      - id: swrst_counter
        type: u2
      - id: brownout_counter
        type: u2
      - id: trx_delay
        type: u2
  status:
    seq:
      - id: power_safe
        type: u1
      - id: power_mon_fail
        type: u1
      - id: clcw_vcid0
        type: u4
        doc: CLCW of VCID 0, raw.
      - id: clcw_vcid1
        type: u4
        doc: CLCW of VCID 1, raw.
      - id: fct_en
        type: u1
        doc: |
          Enabled functions, bit mask: 1 digipeater, 2 SSDV, 4 sensor
          board, 8 CW, 16 beacon, 32 file transfer.
      - id: ssdv_last_error
        type: u2
      - id: ssdv_last_frame_count
        type: u2
      - id: ssdv_file_number
        type: u2
      - id: sd_state
        type: u1
        doc: 0 unmounted, 1 mounted, 2 error.
      - id: sd_last_error
        type: u1
      - id: sb_cur_state
        type: u1
      - id: sb_last_error
        type: u1
      - id: xfer_last_cmd
        type: u1
      - id: xfer_last_cmd_error
        type: u1
      - id: xfer_rxfsm_cur_state
        type: u1
      - id: xfer_last_error_state
        type: u1
      - id: xfer_last_rxfsm_error
        type: u1
      - id: xfer_byte_stored
        type: u4
      - id: xfer_rb_remaining
        type: u2
      - id: xfer_nak_count
        type: u2
  radio:
    seq:
      - id: rx_frames_invalid
        type: u2
      - id: tx_frames
        type: u2
      - id: rx_frames
        type: u2
      - id: rx_corrected_bits
        type: u4
      - id: rssi
        type: s1
      - id: freq_tracking
        type: s2
      - id: agc
        type: s1
      - id: datarate_tracking
        type: s4
      - id: phase_tracking
        type: s2
      - id: rf_freq_tracking
        type: s4
  telemetry_sensor_board:
    doc: APID 400, telemetry of the sensor board.
    seq:
      - id: timestamp
        type: u8
      - id: radioactivity
        type: radioactivity
      - id: temperature
        type: f4
      - id: rotation
        type: rotation
      - id: magnetic_field
        type: vector_f4
      - id: magnetic_field_raw
        type: vector_s2_timestamp
      - id: angular_velocity
        type: angular_velocity
      - id: angular_velocity_raw
        type: angular_velocity_raw
      - id: acceleration
        type: vector_f4
      - id: acceleration_raw
        type: vector_s2_timestamp
  radioactivity:
    seq:
      - id: timestamp
        type: u4
      - id: integration_time
        type: u4
      - id: counts
        type: u2
      - id: doserate_raw
        type: f4
        doc: |
          BG51 dose rate as sent. The flying firmware reads the sensor
          board's float with deserialize_u32() and sends the float's bit
          pattern as a number (e.g. 1070288192.0 for 1.588 uSv/h).
      - id: doserate_present
        type: optional_value(doserate_calc)
        size: 0
        if: doserate_valid
        doc: Dose rate in uSv/h, restored from doserate_raw.
    instances:
      doserate_valid:
        value: doserate_raw >= 864026624.0 and doserate_raw < 1275068416.0
        doc: Bit pattern of a float in [2^-24, 2^25), the range the mission database handles.
      doserate_bits:
        value: doserate_raw.to_i
      doserate_exponent:
        value: (doserate_bits >> 23) & 0xff
      doserate_calc:
        value: >-
          (1.0 + (doserate_bits & 0x7fffff) / 8388608.0) *
          (doserate_exponent >= 127 ? (1 << (doserate_exponent - 127)) * 1.0 :
          1.0 / (1 << (127 - doserate_exponent)))
  rotation:
    seq:
      - id: real
        type: f4
      - id: i
        type: f4
      - id: j
        type: f4
      - id: k
        type: f4
      - id: estimated_accuracy
        type: f4
  vector_f4:
    seq:
      - id: x
        type: f4
      - id: y
        type: f4
      - id: z
        type: f4
  vector_s2_timestamp:
    seq:
      - id: x
        type: s2
      - id: y
        type: s2
      - id: z
        type: s2
      - id: timestamp
        type: u4
  angular_velocity:
    seq:
      - id: ang_vel_x
        type: f4
      - id: ang_vel_y
        type: f4
      - id: ang_vel_z
        type: f4
      - id: real
        type: f4
      - id: i
        type: f4
      - id: j
        type: f4
      - id: k
        type: f4
  angular_velocity_raw:
    seq:
      - id: x
        type: s2
      - id: y
        type: s2
      - id: z
        type: s2
      - id: temperature
        type: s2
      - id: timestamp
        type: u4
  digipeater_message:
    doc: APID 600, a digipeated chat message.
    seq:
      - id: radio_config
        type: u2
      - id: to
        type: str
        size: 6
        terminator: 0
        encoding: UTF-8
      - id: fm
        type: str
        size: 6
        terminator: 0
        encoding: UTF-8
      - id: msg
        type: str
        size-eos: true
        terminator: 0
        encoding: UTF-8
  clcw:
    seq:
      - id: control_word_type
        type: b1
      - id: version_number
        type: b2
      - id: status_field
        type: b3
      - id: cop_in_effect
        type: b2
      - id: virtual_channel_identification
        type: b6
      - id: reserved_spare_1
        type: b2
      - id: no_rf_available
        type: b1
      - id: no_bit_lock
        type: b1
      - id: lockout
        type: b1
      - id: wait
        type: b1
      - id: retransmit
        type: b1
      - id: farm_b_counter
        type: b2
      - id: reserved_spare_2
        type: b1
      - id: report_value
        type: b8
  optional_value:
    doc: Zero-size holder that exists only for a valid value, so get_fields omits the field otherwise.
    params:
      - id: value
        type: f8
