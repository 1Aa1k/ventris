meta:
  id: gbsat
  title: GBSAT Beacon Telemetry Protocol
  endian: le

# Add a public protocol document when available.
# doc-ref: -

doc: |
  :field destination_callsign: destination_callsign.callsign_ror.callsign
  :field source_callsign: source_callsign.callsign_ror.callsign

  :field timestamp: timestamp

  :field pos_x_m: pos_x
  :field pos_y_m: pos_y
  :field pos_z_m: pos_z

  :field mode_now: mode_now
  :field startup_submode_now: startup_submode_now
  :field mode_before_curr_mode: mode_before_curr_mode
  :field error_code: error_code

  :field last_command_received: last_command_received
  :field last_command_executed: last_command_executed

  :field mission_data_size: mission_data_size
  :field status_log_size: status_log_size
  :field inspection_report_size: inspection_report_size
  :field subsystem_status_flag: subsystem_status_flag

  :field adcs_gyro_x_dps: adcs_gyro_x_dps
  :field adcs_gyro_y_dps: adcs_gyro_y_dps
  :field adcs_gyro_z_dps: adcs_gyro_z_dps

  :field adcs_mag_x_nt: adcs_mag_x_nt
  :field adcs_mag_y_nt: adcs_mag_y_nt
  :field adcs_mag_z_nt: adcs_mag_z_nt

  :field adcs_acc_g: adcs_acc_g
  :field adcs_mtq_util: adcs_mtq_util

  :field cs_stat: cs_stat
  :field last_cs_tx_stat: last_cs_tx_stat
  :field last_cs_rx_stat: last_cs_rx_stat

  :field eps_power_ch_stat: eps_power_ch_stat

  :field eps_solar_panel_0_w: eps_solar_panel_0_w
  :field eps_solar_panel_1_w: eps_solar_panel_1_w
  :field eps_solar_panel_2_w: eps_solar_panel_2_w
  :field eps_solar_panel_3_w: eps_solar_panel_3_w

  :field eps_batt_voltage_v: eps_batt_voltage_v
  :field eps_batt_current_a: eps_batt_current_a

  :field tcs_cs_temp: tcs_cs_temp
  :field tcs_eps_batt_temp: tcs_eps_batt_temp
  :field tcs_cdh_temp: tcs_cdh_temp
  :field tcs_gps_temp: tcs_gps_temp
  :field tcs_crdm_analog_temp: tcs_crdm_analog_temp
  :field tcs_crdm_digital_temp: tcs_crdm_digital_temp
  :field tcs_adcs_temp: tcs_adcs_temp


seq:

  # ============================================================
  # AX.25 Header
  # ============================================================

  - id: destination_callsign
    type: callsign_raw
    doc: 'AX.25 destination callsign'

  - id: destination_ssid
    contents: [0xE0]
    doc: 'AX.25 destination SSID field'

  - id: source_callsign
    type: callsign_raw
    doc: 'AX.25 source callsign'

  - id: source_ssid
    contents: [0xE1]
    doc: 'AX.25 source SSID field'

  - id: control
    contents: [0x03]
    doc: 'AX.25 UI frame control field'

  - id: pid
    contents: [0xF0]
    doc: 'AX.25 no-layer-3 protocol identifier'


  # ============================================================
  # GBSAT Payload Header
  # ============================================================

  - id: payload_header
    size: 4
    doc: 'GBSAT payload header'


  # ============================================================
  # Beacon Payload - 64 bytes
  # ============================================================

  # ------------------------------------------------------------
  # Time / Position
  # ------------------------------------------------------------

  - id: time_raw
    type: u4
    doc: '[s] Seconds elapsed since 2024-01-01 00:00:00 UTC'

  - id: pos_x
    type: s4
    doc: '[m] ECEF X position'

  - id: pos_y
    type: s4
    doc: '[m] ECEF Y position'

  - id: pos_z
    type: s4
    doc: '[m] ECEF Z position'


  # ------------------------------------------------------------
  # CDH / Mode
  # ------------------------------------------------------------

  - id: mode_now
    type: u1
    doc: 'Current spacecraft operating mode'

  - id: startup_submode_now
    type: u1
    doc: 'Current startup submode'

  - id: mode_before_curr_mode
    type: u1
    doc: 'Operating mode before the current mode'

  - id: error_code
    type: u2
    doc: 'Spacecraft error code'

  - id: last_command_received
    type: u1
    doc: 'Last command received'

  - id: last_command_executed
    type: u1
    doc: 'Last command executed'


  # ------------------------------------------------------------
  # Stored Data
  # ------------------------------------------------------------

  - id: mission_data_size
    type: u2
    doc: '[page] Number of mission-data pages'

  - id: status_log_size
    type: u2
    doc: '[page] Number of status-log pages'

  - id: inspection_report_size
    type: u2
    doc: '[page] Number of inspection-report pages'

  - id: subsystem_status_flag
    type: u1
    doc: 'Subsystem status flags'


  # ------------------------------------------------------------
  # ADCS
  # ------------------------------------------------------------

  - id: adcs_gyro_x
    type: s2
    doc: '[centi-deg/s] Gyroscope X-axis angular rate'

  - id: adcs_gyro_y
    type: s2
    doc: '[centi-deg/s] Gyroscope Y-axis angular rate'

  - id: adcs_gyro_z
    type: s2
    doc: '[centi-deg/s]'

  - id: adcs_mag_x
    type: s2
    doc: '[10 nT/count] Magnetometer X-axis'

  - id: adcs_mag_y
    type: s2
    doc: '[10 nT/count] Magnetometer Y-axis'

  - id: adcs_mag_z
    type: s2
    doc: '[10 nT/count] Magnetometer Z-axis'

  - id: adcs_mtq_util
    type: u1
    doc: 'Magnetorquer utilization/status data'

  - id: adcs_raw_acc_cg
    type: s1
    doc: '[cG] Acceleration, centi-g'


  # ------------------------------------------------------------
  # Communication Subsystem
  # ------------------------------------------------------------

  - id: cs_stat
    type: u2
    doc: 'Communication subsystem status'

  - id: last_cs_tx_stat
    type: u1
    doc: 'Last communication subsystem TX status'

  - id: last_cs_rx_stat
    type: u1
    doc: 'Last communication subsystem RX status'


  # ------------------------------------------------------------
  # EPS
  # ------------------------------------------------------------

  - id: eps_power_ch_stat
    type: u1
    doc: 'EPS power-channel status'

  - id: eps_solar_panel_power_dw
    type: u1
    repeat: expr
    repeat-expr: 4
    doc: '[dW] Solar-panel power, 0.1 W per count'

  - id: eps_raw_batt_voltage
    type: u2
    doc: '[mV] Battery voltage'

  - id: eps_raw_batt_current
    type: s2
    doc: '[mA] Battery current'


  # ------------------------------------------------------------
  # TCS
  # ------------------------------------------------------------

  - id: tcs_cs_temp
    type: s1
    doc: '[degC] Communication subsystem temperature'

  - id: tcs_eps_batt_temp
    type: s1
    doc: '[degC] EPS battery temperature'

  - id: tcs_cdh_temp
    type: s1
    doc: '[degC] CDH temperature'

  - id: tcs_gps_temp
    type: s1
    doc: '[degC] GPS temperature'

  - id: tcs_crdm_analog_temp
    type: s1
    doc: '[degC] CRDM analog temperature'

  - id: tcs_crdm_digital_temp
    type: s1
    doc: '[degC] CRDM digital temperature'

  - id: tcs_adcs_temp
    type: s1
    doc: '[degC] ADCS temperature'


instances:

  # ============================================================
  # Time
  # ============================================================

  timestamp:
    value: time_raw + 1704067200
    doc: '[s] Unix timestamp converted from GBSAT epoch (2024-01-01 00:00:00 UTC)'


  # ============================================================
  # ADCS - Converted Values
  # ============================================================

  adcs_gyro_x_dps:
    value: adcs_gyro_x / 100.0
    doc: '[deg/s] Gyroscope X-axis angular rate'

  adcs_gyro_y_dps:
    value: adcs_gyro_y / 100.0
    doc: '[deg/s] Gyroscope Y-axis angular rate'

  adcs_gyro_z_dps:
    value: adcs_gyro_z / 100.0
    doc: '[deg/s] Gyroscope Z-axis angular rate'

  adcs_mag_x_nt:
    value: adcs_mag_x * 10
    doc: '[nT] Magnetometer X-axis'

  adcs_mag_y_nt:
    value: adcs_mag_y * 10
    doc: '[nT] Magnetometer Y-axis'

  adcs_mag_z_nt:
    value: adcs_mag_z * 10
    doc: '[nT] Magnetometer Z-axis'

  adcs_acc_g:
    value: adcs_raw_acc_cg / 100.0
    doc: '[g] Acceleration'


  # ============================================================
  # EPS - Converted Values
  # ============================================================

  eps_solar_panel_0_w:
    value: eps_solar_panel_power_dw[0] * 0.1
    doc: '[W] Solar-panel channel 0 power'

  eps_solar_panel_1_w:
    value: eps_solar_panel_power_dw[1] * 0.1
    doc: '[W] Solar-panel channel 1 power'

  eps_solar_panel_2_w:
    value: eps_solar_panel_power_dw[2] * 0.1
    doc: '[W] Solar-panel channel 2 power'

  eps_solar_panel_3_w:
    value: eps_solar_panel_power_dw[3] * 0.1
    doc: '[W] Solar-panel channel 3 power'

  eps_batt_voltage_v:
    value: eps_raw_batt_voltage / 1000.0
    doc: '[V] Battery voltage'

  eps_batt_current_a:
    value: eps_raw_batt_current / 1000.0
    doc: '[A] Battery current'


types:

  # ============================================================
  # AX.25 Callsign Helper Types
  # ============================================================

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
        size: 6
        encoding: ASCII
        valid:
          any-of:
            - '"KAIST0"'
            - '"GBSAT0"'
