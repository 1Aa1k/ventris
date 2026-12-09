---
meta:
  id: jy1sat
  title: JY1Sat (JO-97) 256-byte telemetry frame, real-time telemetry
  endian: be
  bit-endian: be

doc-ref: 'https://funcube.org.uk/wp-content/uploads/2018/11/jy1sat_data_budget-with-tlm-equations-2f.xls'
doc: |
  JY1Sat (JO-97, NORAD 43803), FUNcube family. Downlink frame after AO-40
  FEC decoding: 2048 bits = 2 bit sat id (3 = extended), 6 bit frame type,
  8 bit extended header (0x10 for JY1Sat), 432 bits real-time telemetry
  (RTT), 1600 bits payload.

  RTT layout: FUNcube team data pack "jy1sat_data_budget-with-tlm-equations-2f.xls",
  sheet "Real time telemetry" (linked from https://funcube.org.uk/2018/11/15/jy1sat/).
  Same channel order and widths as Nayif-1 (gr-satellites
  python/telemetry/funcube.py RealTimeNayif1, there applied to extheader
  0x08 only). Checked against real SatNOGS frames: see
  reports/jy1sat-rtt.md in this repository. Shown on air (3567 frames,
  2026-11-17..12-04): header, sequence_number (one step per 120 s),
  imtq_uptime (one step per 5 s), the six sun_sensor_* channels (near zero in SGP4 Earth shadow, near full
  scale in sunlight), and data_valid_asib/rf/pa/eps/imtq (each clears its
  block to zero or a fixed fill at the sheet's bit boundaries). Every other
  channel name and width rests on the published sheet alone.
  in_eclipse_mode read 1 on every frame, sunlit or not.

  Values are the raw transmitted integers. The sheet's calibration column
  (mV/mA as sent for EPS; 3v3 bus = ADC/4; 5v bus = ADC/6; RF temp
  -0.98*ADC+234.58; RF currents 0.636*ADC; PA power 0.005*raw^2.0629;
  PA current 0.5496*ADC+2.5435) is not applied here.

  The 200-byte payload (whole orbit, high resolution, fitter message,
  SSDV) is left as raw bytes: its JY1Sat layout is not checked.

  :field sat_id: sat_id
  :field frame_type: frame_type
  :field ext_header: ext_header
  :field photo_voltage_1: rtt.photo_voltage_1
  :field photo_voltage_2: rtt.photo_voltage_2
  :field photo_voltage_3: rtt.photo_voltage_3
  :field battery_voltage: rtt.battery_voltage
  :field photo_current_1: rtt.photo_current_1
  :field photo_current_2: rtt.photo_current_2
  :field photo_current_3: rtt.photo_current_3
  :field total_photo_current: rtt.total_photo_current
  :field total_system_current: rtt.total_system_current
  :field reboot_count: rtt.reboot_count
  :field boost_converter_temp_1: rtt.boost_converter_temp_1
  :field boost_converter_temp_2: rtt.boost_converter_temp_2
  :field boost_converter_temp_3: rtt.boost_converter_temp_3
  :field battery_temp: rtt.battery_temp
  :field latch_up_count_5v_sw1: rtt.latch_up_count_5v_sw1
  :field channel_current_5v_sw1: rtt.channel_current_5v_sw1
  :field reset_cause: rtt.reset_cause
  :field power_point_tracking_mode: rtt.power_point_tracking_mode
  :field imtq_mode: rtt.imtq_mode
  :field imtq_error_code: rtt.imtq_error_code
  :field imtq_configuration_set: rtt.imtq_configuration_set
  :field imtq_mcu_temperature: rtt.imtq_mcu_temperature
  :field sun_sensor_x_plus: rtt.sun_sensor_x_plus
  :field sun_sensor_x_minus: rtt.sun_sensor_x_minus
  :field sun_sensor_y_plus: rtt.sun_sensor_y_plus
  :field sun_sensor_y_minus: rtt.sun_sensor_y_minus
  :field sun_sensor_z_plus: rtt.sun_sensor_z_plus
  :field sun_sensor_z_minus: rtt.sun_sensor_z_minus
  :field bus_3v3_voltage: rtt.bus_3v3_voltage
  :field imtq_uptime: rtt.imtq_uptime
  :field bus_5v_voltage: rtt.bus_5v_voltage
  :field rx_doppler: rtt.rx_doppler
  :field rx_rssi: rtt.rx_rssi
  :field rf_temperature: rtt.rf_temperature
  :field rx_current: rtt.rx_current
  :field tx_current_3v3: rtt.tx_current_3v3
  :field tx_current_5v: rtt.tx_current_5v
  :field pa_reverse_power: rtt.pa_reverse_power
  :field pa_forward_power: rtt.pa_forward_power
  :field pa_board_temperature: rtt.pa_board_temperature
  :field pa_board_current: rtt.pa_board_current
  :field ants_temp_0: rtt.ants_temp_0
  :field ants_temp_1: rtt.ants_temp_1
  :field ants_deployment_0: rtt.ants_deployment_0
  :field ants_deployment_1: rtt.ants_deployment_1
  :field ants_deployment_2: rtt.ants_deployment_2
  :field ants_deployment_3: rtt.ants_deployment_3
  :field sequence_number: rtt.sequence_number
  :field dtmf_command_count: rtt.dtmf_command_count
  :field dtmf_last_command: rtt.dtmf_last_command
  :field dtmf_command_success: rtt.dtmf_command_success
  :field data_valid_asib: rtt.data_valid_asib
  :field data_valid_eps: rtt.data_valid_eps
  :field data_valid_pa: rtt.data_valid_pa
  :field data_valid_rf: rtt.data_valid_rf
  :field data_valid_imtq: rtt.data_valid_imtq
  :field data_valid_ants_bus_b: rtt.data_valid_ants_bus_b
  :field data_valid_ants_bus_a: rtt.data_valid_ants_bus_a
  :field in_eclipse_mode: rtt.in_eclipse_mode
  :field in_safe_mode: rtt.in_safe_mode
  :field hardware_abf: rtt.hardware_abf
  :field software_abf: rtt.software_abf
  :field deployment_wait_at_next_boot: rtt.deployment_wait_at_next_boot

seq:
  - id: sat_id
    type: b2
    doc: '3 = extended protocol, sat identified by ext_header'
    valid: 3
  - id: frame_type
    type: b6
  - id: ext_header
    type: u1
    doc: '0x10 = JY1Sat'
    valid: 0x10
  - id: rtt
    type: real_time_telemetry
  - id: payload
    size: 200

types:
  real_time_telemetry:
    doc: 'Data pack sheet "Real time telemetry", 432 bits, MSB first.'
    seq:
      # EPS (i2c 0x02), 170 bits
      - id: photo_voltage_1
        type: b14
      - id: photo_voltage_2
        type: b14
      - id: photo_voltage_3
        type: b14
      - id: battery_voltage
        type: b14
      - id: photo_current_1
        type: b10
      - id: photo_current_2
        type: b10
      - id: photo_current_3
        type: b10
      - id: total_photo_current
        type: b10
      - id: total_system_current
        type: b10
      - id: reboot_count
        type: b8
      - id: boost_converter_temp_1
        type: b8
      - id: boost_converter_temp_2
        type: b8
      - id: boost_converter_temp_3
        type: b8
      - id: battery_temp
        type: b8
      - id: latch_up_count_5v_sw1
        type: b8
      - id: channel_current_5v_sw1
        type: b8
      - id: reset_cause
        type: b4
      - id: power_point_tracking_mode
        type: b4
      # iMTQ (i2c 0x10), 14 bits
      - id: imtq_mode
        type: b2
      - id: imtq_error_code
        type: b3
      - id: imtq_configuration_set
        type: b1
      - id: imtq_mcu_temperature
        type: b8
      # ASIB (i2c 0x35), 100 bits
      - id: sun_sensor_x_plus
        type: b10
      - id: sun_sensor_x_minus
        type: b10
      - id: sun_sensor_y_plus
        type: b10
      - id: sun_sensor_y_minus
        type: b10
      - id: sun_sensor_z_plus
        type: b10
      - id: sun_sensor_z_minus
        type: b10
      - id: bus_3v3_voltage
        type: b10
      - id: imtq_uptime
        type: b20
      - id: bus_5v_voltage
        type: b10
      # RF (i2c 0x33), 48 bits
      - id: rx_doppler
        type: b8
      - id: rx_rssi
        type: b8
      - id: rf_temperature
        type: b8
      - id: rx_current
        type: b8
      - id: tx_current_3v3
        type: b8
      - id: tx_current_5v
        type: b8
      # PA (i2c 0x34) and antenna temperatures, 48 bits
      - id: pa_reverse_power
        type: b8
      - id: pa_forward_power
        type: b8
      - id: pa_board_temperature
        type: b8
      - id: pa_board_current
        type: b8
      - id: ants_temp_0
        type: b8
      - id: ants_temp_1
        type: b8
      # ANTS deployment, 4 bits
      - id: ants_deployment_0
        type: b1
      - id: ants_deployment_1
        type: b1
      - id: ants_deployment_2
        type: b1
      - id: ants_deployment_3
        type: b1
      # SW, 48 bits
      - id: sequence_number
        type: b24
      - id: dtmf_command_count
        type: b6
      - id: dtmf_last_command
        type: b5
      - id: dtmf_command_success
        type: b1
      - id: data_valid_asib
        type: b1
      - id: data_valid_eps
        type: b1
      - id: data_valid_pa
        type: b1
      - id: data_valid_rf
        type: b1
      - id: data_valid_imtq
        type: b1
      - id: data_valid_ants_bus_b
        type: b1
      - id: data_valid_ants_bus_a
        type: b1
      - id: in_eclipse_mode
        type: b1
      - id: in_safe_mode
        type: b1
      - id: hardware_abf
        type: b1
      - id: software_abf
        type: b1
      - id: deployment_wait_at_next_boot
        type: b1
