---
meta:
  id: funcube1
  title: FUNcube-1 (AO-73) 256-byte telemetry frame
  endian: be
  bit-endian: be

doc-ref: 'https://funcube.org.uk/wp-content/uploads/2010/11/funcube-1-downlink-data-spec_ver1-as_flown.pdf'
doc: |
  FUNcube-1 (AO-73, NORAD 39444) downlink frame after FEC decoding:
  2048 bits = 2 bit sat id, 6 bit frame type, 440 bits real time
  telemetry (RTT), 1600 bits payload (whole orbit, high resolution or
  fitter message). Layout from AMSAT-UK "FUNcube-1 Downlink Data",
  Doc-ID FUNcube.Downlinkdata.doc, issue 0.13 (9 Aug 2013), sections 2-5.

  Values are raw channel counts. The spec gives no calibration equations,
  so none are applied here.

  Frame type numbering: the spec's transmission schedule (section 5) lists
  values 01..24. The frames received by SatNOGS (tests/fixtures) carry
  0..23, the numbering gr-satellites also uses
  (python/telemetry/funcube.py): in the fixture, types 12 and 20 hold
  high-resolution samples (battery voltage steady to a few counts over
  20 samples) and types 14, 17 and 18 hold fitter-message ASCII, which
  only fits schedule value minus one. This decoder follows the frames:
  0-11 whole orbit WO1-WO12, 12/16/20 high resolution HR1-HR3,
  the rest fitter message FM1-FM9.

  :field sat_id: sat_id
  :field frame_type: frame_type
  :field payload_kind: payload_kind
  :field photo_voltage_1: rtt.photo_voltage_1
  :field photo_voltage_2: rtt.photo_voltage_2
  :field photo_voltage_3: rtt.photo_voltage_3
  :field total_photo_current: rtt.total_photo_current
  :field battery_voltage: rtt.battery_voltage
  :field total_system_current: rtt.total_system_current
  :field reboot_count: rtt.reboot_count
  :field eps_software_errors: rtt.eps_software_errors
  :field boost_converter_temp_1: rtt.boost_converter_temp_1
  :field boost_converter_temp_2: rtt.boost_converter_temp_2
  :field boost_converter_temp_3: rtt.boost_converter_temp_3
  :field battery_temp: rtt.battery_temp
  :field latch_up_count_5v1: rtt.latch_up_count_5v1
  :field latch_up_count_3v3_1: rtt.latch_up_count_3v3_1
  :field reset_cause: rtt.reset_cause
  :field power_point_tracking_mode: rtt.power_point_tracking_mode
  :field sun_sensor_x_plus: rtt.sun_sensor_x_plus
  :field sun_sensor_y_plus: rtt.sun_sensor_y_plus
  :field sun_sensor_z_plus: rtt.sun_sensor_z_plus
  :field solar_panel_temp_x_plus: rtt.solar_panel_temp_x_plus
  :field solar_panel_temp_x_minus: rtt.solar_panel_temp_x_minus
  :field solar_panel_temp_y_plus: rtt.solar_panel_temp_y_plus
  :field solar_panel_temp_y_minus: rtt.solar_panel_temp_y_minus
  :field bus_3v3_voltage: rtt.bus_3v3_voltage
  :field bus_3v3_current: rtt.bus_3v3_current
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
  :field data_valid_mse: rtt.data_valid_mse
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
    doc: '0 = FUNcube-1 EM, 1 = FUNcube-2 on UKube, 2 = FUNcube-1 FM'
    valid:
      any-of: [0, 2]
  - id: frame_type
    type: b6
    valid:
      max: 23
  - id: rtt
    type: real_time_telemetry
  - id: payload
    size: 200
    type:
      switch-on: payload_kind
      cases:
        'payload_kinds::high_resolution': high_resolution_payload
  # whole orbit data spans 12 frames and needs reassembly across frames;
  # fitter messages are free-form bytes. Both are left as raw bytes.

instances:
  payload_kind:
    value: >-
      frame_type < 12 ? 0 :
      (frame_type == 12 or frame_type == 16 or frame_type == 20) ? 1 : 2
    enum: payload_kinds

enums:
  payload_kinds:
    0: whole_orbit
    1: high_resolution
    2: fitter_message

types:
  real_time_telemetry:
    doc: 'Spec section 4, Real Time Telemetry, 440 bits.'
    seq:
      # EPS, 192 bits
      - id: photo_voltage_1
        type: b16
      - id: photo_voltage_2
        type: b16
      - id: photo_voltage_3
        type: b16
      - id: total_photo_current
        type: b16
      - id: battery_voltage
        type: b16
      - id: total_system_current
        type: b16
      - id: reboot_count
        type: b16
      - id: eps_software_errors
        type: b16
      - id: boost_converter_temp_1
        type: b8
      - id: boost_converter_temp_2
        type: b8
      - id: boost_converter_temp_3
        type: b8
      - id: battery_temp
        type: b8
      - id: latch_up_count_5v1
        type: b8
      - id: latch_up_count_3v3_1
        type: b8
      - id: reset_cause
        type: b8
      - id: power_point_tracking_mode
        type: b8
      # BOB, 100 bits
      - id: sun_sensor_x_plus
        type: b10
      - id: sun_sensor_y_plus
        type: b10
      - id: sun_sensor_z_plus
        type: b10
      - id: solar_panel_temp_x_plus
        type: b10
      - id: solar_panel_temp_x_minus
        type: b10
      - id: solar_panel_temp_y_plus
        type: b10
      - id: solar_panel_temp_y_minus
        type: b10
      - id: bus_3v3_voltage
        type: b10
      - id: bus_3v3_current
        type: b10
      - id: bus_5v_voltage
        type: b10
      # RF, 48 bits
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
      # PA, 32 bits
      - id: pa_reverse_power
        type: b8
      - id: pa_forward_power
        type: b8
      - id: pa_board_temperature
        type: b8
      - id: pa_board_current
        type: b8
      # ANTS, 20 bits
      - id: ants_temp_0
        type: b8
      - id: ants_temp_1
        type: b8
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
      - id: data_valid_mse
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

  high_resolution_payload:
    doc: 'Spec section 4, High Resolution Data: 20 samples of 80 bits.'
    seq:
      - id: samples
        type: high_resolution_sample
        repeat: expr
        repeat-expr: 20

  high_resolution_sample:
    seq:
      - id: sun_sensor_x_plus
        type: b10
      - id: sun_sensor_y_plus
        type: b10
      - id: sun_sensor_y_minus
        type: b10
      - id: sun_sensor_z_plus
        type: b10
      - id: sun_sensor_z_minus
        type: b10
      - id: total_photo_current
        type: b15
      - id: battery_voltage
        type: b15
