---
meta:
  id: greencube
  title: GreenCube (IO-117) Telemetry + Digipeater Decoder
  endian: be
doc-ref: 'https://www.s5lab.space/index.php/decoding-ledsat-2/'
# 2026-08-30, extended by DL7NDR to decode digipeater packets
doc: |
  :field header: id1.csp_header.header
  :field priority: id1.csp_header.priority
  :field src: id1.csp_header.src
  :field dest: id1.csp_header.dest
  :field dest_port: id1.csp_header.dest_port
  :field src_port: id1.csp_header.src_port
  :field hmac: id1.csp_header.hmac
  :field xtea: id1.csp_header.xtea
  :field rdp: id1.csp_header.rdp
  :field crc: id1.csp_header.crc
  :field tlm_id: id1.id2.tlm_id
  :field unix_time_ms: id1.id2.unix_time_ms
  :field unix_time: id1.id2.unix_time
  :field process_time: id1.id2.process_time
  :field solar_x_voltage: id1.id2.solar_x_voltage
  :field solar_y_voltage: id1.id2.solar_y_voltage
  :field solar_x_current: id1.id2.solar_x_current
  :field solar_y_current: id1.id2.solar_y_current
  :field eps_bootcause: id1.id2.eps_bootcause
  :field mppt_x_temperature: id1.id2.mppt_x_temperature
  :field mppt_y_temperature: id1.id2.mppt_y_temperature
  :field eps_temperature: id1.id2.eps_temperature
  :field battery_1_temperature: id1.id2.battery_1_temperature
  :field battery_2_temperature: id1.id2.battery_2_temperature
  :field battery_3_temperature: id1.id2.battery_3_temperature
  :field solar_total_current: id1.id2.solar_total_current
  :field system_total_current: id1.id2.system_total_current
  :field battery_voltage: id1.id2.battery_voltage
  :field eps_outputs: id1.id2.eps_outputs
  :field radio_pa_temperature: id1.id2.radio_pa_temperature
  :field radio_tx_count: id1.id2.radio_tx_count
  :field radio_rx_count: id1.id2.radio_rx_count
  :field radio_last_rssi: id1.id2.radio_last_rssi
  :field obc_boot_count: id1.id2.obc_boot_count
  :field radio_boot_count: id1.id2.radio_boot_count
  :field eps_boot_count: id1.id2.eps_boot_count
  :field payload_rx_count: id1.id2.payload_rx_count
  :field payload_tx_count: id1.id2.payload_tx_count
  :field software_status: id1.id2.software_status
  :field heater_status: id1.id2.heater_status
  :field obc_temperature: id1.id2.obc_temperature
  :field gyroscope_x: id1.id2.gyroscope_x
  :field gyroscope_y: id1.id2.gyroscope_y
  :field gyroscope_z: id1.id2.gyroscope_z
  :field magnetometer_x: id1.id2.magnetometer_x
  :field magnetometer_y: id1.id2.magnetometer_y
  :field magnetometer_z: id1.id2.magnetometer_z
  :field solarpanel_plus_x_temperature: id1.id2.solarpanel_plus_x_temperature
  :field solarpanel_plus_y_temperature: id1.id2.solarpanel_plus_y_temperature
  :field solarpanel_minus_x_temperature: id1.id2.solarpanel_minus_x_temperature
  :field solarpanel_minus_y_temperature: id1.id2.solarpanel_minus_y_temperature
  :field coarse_sun_sensor_plus_x: id1.id2.coarse_sun_sensor_plus_x
  :field coarse_sun_sensor_plus_y: id1.id2.coarse_sun_sensor_plus_y
  :field coarse_sun_sensor_minus_x: id1.id2.coarse_sun_sensor_minus_x
  :field coarse_sun_sensor_minus_y: id1.id2.coarse_sun_sensor_minus_y
  :field gps_status_flag: id1.id2.gps_status_flag
  :field gps_fix_time: id1.id2.gps_fix_time
  :field gps_latitude: id1.id2.gps_latitude
  :field gps_longitude: id1.id2.gps_longitude
  :field gps_altitude: id1.id2.gps_altitude
  :field sband_tx_count: id1.id2.sband_tx_count
  :field antenna_status_flag: id1.id2.antenna_status_flag
  :field acs_state_flag: id1.id2.acs_state_flag
  :field acs_parameters_flag: id1.id2.acs_parameters_flag
  :field digi_src_callsign: id1.id2.digi_src_callsign
  :field digi_dest_callsign: id1.id2.digi_dest_callsign
  :field satellite_name: id1.id2.satellite_name
  :field store_message_in_seconds: id1.id2.store_message_in_seconds
  :field digi_message: id1.id2.digi_message
  :field necessary_for_lengthcheck: id1.id2.necessary_for_lengthcheck

seq:
  - id: id1
    type: type1

types:
  type1:
    seq:
      - id: csp_header
        type: csp_header
      - id: id2 # tlm_id
        type:
          switch-on: packet_type
          cases:
            0x3610: tlm  # current telemetry
            0x3611: tlm  # stored telemetry
            0x3612: tlm  # beacon
            0x761A: tlm
            0x1D03: digi # digipeated packet
            _: discard

    instances:
      packet_type:
        type: u2
        pos: 4

  csp_header:
    seq:
      - id: header
        type: u4
    instances:
      priority:
        value: ((header >> 30) & 0x03)
      src:
        value: ((header >> 25) & 0x1f)
      dest:
        value: ((header >> 20) & 0x1f)
      dest_port:
        value: ((header >> 14) & 0x3f)
      src_port:
        value: ((header >> 8) & 0x3f)
      hmac:
        value: ((header >> 3) & 0x01)
      xtea:
        value: ((header >> 2) & 0x01)
      rdp:
        value: ((header >> 1) & 0x01)
      crc:
        value: ((header) & 0x01)

  tlm:
    seq:
      - id: tlm_id
        type: u2
      - id: unix_time_ms
        type: u2
      - id: unix_time
        type: u4
      - id: process_time
        type: u2
      - id: solar_x_voltage
        type: u2
      - id: solar_y_voltage
        type: u2
      - id: solar_x_current
        type: u2
      - id: solar_y_current
        type: u2
      - id: eps_bootcause
        type: u1
      - id: mppt_x_temperature
        type: s1
      - id: mppt_y_temperature
        type: s1
      - id: eps_temperature
        type: s1
      - id: battery_1_temperature
        type: s1
      - id: battery_2_temperature
        type: s1
      - id: battery_3_temperature
        type: s1
      - id: solar_total_current
        type: u2
      - id: system_total_current
        type: u2
      - id: battery_voltage
        type: u2
      - id: eps_outputs
        type: u1
      - id: radio_pa_temperature
        type: s1
      - id: radio_tx_count
        type: u2
      - id: radio_rx_count
        type: u2
      - id: radio_last_rssi
        type: s2
      - id: obc_boot_count
        type: u2
      - id: radio_boot_count
        type: u2
      - id: eps_boot_count
        type: u2
      - id: payload_rx_count
        type: u1
      - id: payload_tx_count
        type: u1
      - id: software_status
        type: u1
      - id: heater_status
        type: u1
      - id: obc_temperature
        type: u1
      - id: gyroscope_x
        type: s2
      - id: gyroscope_y
        type: s2
      - id: gyroscope_z
        type: s2
      - id: magnetometer_x
        type: s2
      - id: magnetometer_y
        type: s2
      - id: magnetometer_z
        type: s2
      - id: solarpanel_plus_x_temperature
        type: s1
      - id: solarpanel_plus_y_temperature
        type: s1
      - id: solarpanel_minus_x_temperature
        type: s1
      - id: solarpanel_minus_y_temperature
        type: s1
      - id: coarse_sun_sensor_plus_x
        type: u2
      - id: coarse_sun_sensor_plus_y
        type: u2
      - id: coarse_sun_sensor_minus_x
        type: u2
      - id: coarse_sun_sensor_minus_y
        type: u2
      - id: gps_status_flag
        type: u1
      - id: gps_fix_time
        type: u4
      - id: gps_latitude
        type: u4
      - id: gps_longitude
        type: u4
      - id: gps_altitude
        type: u4
      - id: sband_tx_count
        type: u2
      - id: antenna_status_flag
        type: u2
      - id: acs_state_flag
        type: u1
      - id: acs_parameters_flag
        type: u1

  digi:
    seq:
      - id: tlm_id
        type: u2
      - id: digi_src_callsign
        type: str
        terminator: 0x3e
        encoding: utf8
      - id: digi_dest_callsign
        type: str
        terminator: 0x2c
        encoding: utf8
      - id: space_1
        type: u1
      - id: satellite_name
        type: str
        terminator: 0x2c
        encoding: utf8
      - id: store
        type: str
        size: 7
        encoding: utf8
      - id: store_message_in_seconds_raw
        type: str
        terminator: 0x20
        encoding: utf8
      - id: digi_message
        type: str
        terminator: 0x0a
        encoding: utf8

    instances:
      store_message_in_seconds:
        value: store_message_in_seconds_raw.to_i

  discard:
    seq:
      - id: lengthcheck 
        type: str
        encoding: utf-8 # if un-encodeable, whole frame will be discarded
        size-eos: true # accepts zero length

    instances:
      necessary_for_lengthcheck:
            if: lengthcheck.length != 0
            value: lengthcheck.to_i / 0 # in case of an integer, this produces 'ZeroDivisionError' and stops parsing else it produces 'ValueError: invalid literal for int()'
