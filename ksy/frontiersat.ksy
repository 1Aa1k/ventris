---
meta:
  id: frontiersat
  title: CalgaryToSpace FrontierSat (CTS-SAT-1) Beacon Packet
  endian: le
doc-ref: https://github.com/CalgaryToSpace/CTS-SAT-1-OBC-Firmware/blob/main/docs/Non-Critical_Notes/Radio_Packet_Format.md
doc: |
  Decoder for CalgaryToSpace's FrontierSat (CTS-SAT-1) downlink beacon packets,

  Each frame consists of:
    - 4 bytes CSP header (big-endian, parsed separately)
    - 130 bytes COMMS_beacon_basic_packet_t (little-endian)
    - 4 bytes CRC32 trailer

  Sample frame (hex):
    C2A28A00  01 43545331 01 00 30C6AA01 30C6AA01 B28DEC479D010000
    05 01 0000 0000 4D050000 01 00 1C6C0000 0000 733E 63 FF7F B003
    C60E0000 A3000000 18010000 4F010000 C8000000 00010000
    C9040000 06 02 01 02 00 00 00 02
    48656C6C6F2066726F6D2043616C67617279546F53706163652046726F6E74696572536174
    0000000000 454E4400 CB7CB19B

  Field path reference:
    :field packet_type: frame.beacon.packet_type
    :field satellite_name: frame.beacon.satellite_name
    :field active_rf_switch_antenna: frame.beacon.active_rf_switch_antenna
    :field active_rf_switch_control_mode: frame.beacon.active_rf_switch_control_mode
    :field uptime_ms: frame.beacon.uptime_ms
    :field duration_since_last_uplink_ms: frame.beacon.duration_since_last_uplink_ms
    :field unix_epoch_time_ms: frame.beacon.unix_epoch_time_ms
    :field last_time_sync_source_enum: frame.beacon.last_time_sync_source_enum
    :field is_fs_mounted: frame.beacon.is_fs_mounted
    :field total_tcmd_queued_count: frame.beacon.total_tcmd_queued_count
    :field pending_queued_tcmd_count: frame.beacon.pending_queued_tcmd_count
    :field total_beacon_count_since_boot: frame.beacon.total_beacon_count_since_boot
    :field eps_mode_enum: frame.beacon.eps_mode_enum
    :field eps_reset_cause_enum: frame.beacon.eps_reset_cause_enum
    :field eps_uptime_sec: frame.beacon.eps_uptime_sec
    :field eps_error_code: frame.beacon.eps_error_code
    :field eps_battery_voltage_mv: frame.beacon.eps_battery_voltage_mv
    :field eps_battery_percent: frame.beacon.eps_battery_percent
    :field eps_battery_temperature_0_cc: frame.beacon.eps_battery_temperature_0_cc
    :field eps_battery_temperature_1_cc: frame.beacon.eps_battery_temperature_1_cc
    :field eps_total_fault_count: frame.beacon.eps_total_fault_count
    :field eps_enabled_channels_bitfield: frame.beacon.eps_enabled_channels_bitfield
    :field eps_total_pcu_power_input_cw: frame.beacon.eps_total_pcu_power_input_cw
    :field eps_total_pcu_power_output_cw: frame.beacon.eps_total_pcu_power_output_cw
    :field eps_total_avg_pcu_power_input_cw: frame.beacon.eps_total_avg_pcu_power_input_cw
    :field eps_total_avg_pcu_power_output_cw: frame.beacon.eps_total_avg_pcu_power_output_cw
    :field obc_temperature_cc: frame.beacon.obc_temperature_cc
    :field reboot_reason: frame.beacon.reboot_reason
    :field cts1_operation_state: frame.beacon.cts1_operation_state
    :field rbf_pin_state: frame.beacon.rbf_pin_state
    :field mpi_rx_mode_enum: frame.beacon.mpi_rx_mode_enum
    :field mpi_transceiver_state_enum: frame.beacon.mpi_transceiver_state_enum
    :field mpi_last_reason_for_stopping_enum: frame.beacon.mpi_last_reason_for_stopping_enum
    :field gnss_uart_interrupt_enabled: frame.beacon.gnss_uart_interrupt_enabled
    :field gnss_rx_mode_enum: frame.beacon.gnss_rx_mode_enum
    :field friendly_message: frame.beacon.friendly_message
    :field end_message: frame.beacon.end_message
    :field crc32: frame.crc32

seq:
  - id: frame
    type: frontiersat_frame_t

types:
  frontiersat_frame_t:
    seq:
      - id: csp_header
        type: u4be
        doc: |
          4-byte CSP (CubeSat Space Protocol) header.
          For FrontierSat beacons, this is always 0xC2A28A00.
        valid: '0xC2A28A00'
      - id: beacon
        type: beacon_basic_packet_t
        doc: |
          130-byte COMMS_beacon_basic_packet_t data.
      - id: crc32
        type: u4le
        doc: |
          CRC32 trailer appended by the AX100 radio.

  beacon_basic_packet_t:
    seq:
      - id: packet_type
        type: u1
        enum: comms_packet_type_enum
        doc: |
          Always BEACON_BASIC (0x01) for this packet type.
      - id: satellite_name
        type: str
        size: 4
        encoding: ASCII
        doc: |
          Fixed 4-byte ASCII identifier. Expected value: "CTS1".
        valid: '"CTS1"'
      - id: active_rf_switch_antenna
        type: u1
        doc: |
          Which physical antenna is currently selected by the RF switch.
          Either 1 or 2.
      - id: active_rf_switch_control_mode
        type: u1
        enum: comms_rf_switch_control_mode_enum
        doc: |
          Control mode governing the RF antenna switch selection.
      - id: uptime_ms
        type: u4le
        doc: |
          OBC uptime in milliseconds since last reboot.
      - id: duration_since_last_uplink_ms
        type: u4le
        doc: |
          Milliseconds elapsed since the last uplink was received.
          Equal to uptime if no uplink has ever been received.
      - id: unix_epoch_time_ms
        type: u8le
        doc: |
          Current OBC time as a Unix timestamp in milliseconds (UTC).
          Divide by 1000 to get seconds. Zero if clock is not synced.
      - id: last_time_sync_source_enum
        type: u1
        enum: time_sync_source_enum
        doc: |
          Source that was last used to synchronize the OBC clock.
      - id: is_fs_mounted
        type: u1
        doc: |
          1 if the onboard filesystem (SD card) is currently mounted, 0 if not.
      - id: total_tcmd_queued_count
        type: u2le
        doc: |
          Cumulative number of telecommands that have been queued since boot.
      - id: pending_queued_tcmd_count
        type: u2le
        doc: |
          Number of telecommands currently waiting in the queue/agenda.
      - id: total_beacon_count_since_boot
        type: u4le
        doc: |
          Cumulative number of beacon packets transmitted since the last reboot.
      - id: eps_mode_enum
        type: u1
        enum: eps_mode_enum
        doc: |
          Current EPS (Electrical Power System) operating mode, as reported by EPS.
      - id: eps_reset_cause_enum
        type: u1
        enum: eps_reset_cause_enum
        doc: |
          Reason for the most recent EPS reset, as reported by EPS.
      - id: eps_uptime_sec
        type: u4le
        doc: |
          EPS uptime in seconds since its last reset.
      - id: eps_error_code
        type: u2le
        doc: |
          Last error code reported by the EPS. 0 = no error.
      - id: eps_battery_voltage_mv
        type: u2le
        doc: |
          Battery bus voltage in millivolts (mV). 4S Li-ion battery.
      - id: eps_battery_percent
        type: u1
        doc: |
          Battery state-of-charge as a percentage (0–100 %).
      - id: eps_battery_temperature_0_cc
        type: s2le
        doc: |
          Battery temperature sensor 0 in centi-Celsius (°C × 100).
          Divide by 100 for °C. 0x7FFF if sensor is unavailable.
          Note that this field is broken on our EPS model.
      - id: eps_battery_temperature_1_cc
        type: s2le
        doc: |
          Battery temperature sensor 1 in centi-Celsius (°C × 100).
          Divide by 100 for °C. Note: sensor 2 is non-functional on this unit.
      - id: eps_total_fault_count
        type: s4le
        doc: |
          Cumulative number of EPS faults detected since boot.
      - id: eps_enabled_channels_bitfield
        type: u4le
        doc: |
          Bitmask of currently enabled EPS power channels.
          Each set bit corresponds to an active power rail.
      - id: eps_total_pcu_power_input_cw
        type: s4le
        doc: |
          Total instantaneous power flowing into the PCU in centi-Watts (cW).
          Divide by 100 for Watts. Positive = charging.
      - id: eps_total_pcu_power_output_cw
        type: s4le
        doc: |
          Total instantaneous power flowing out of the PCU in centi-Watts (cW).
          Divide by 100 for Watts.
      - id: eps_total_avg_pcu_power_input_cw
        type: s4le
        doc: |
          Average PCU input power (running average) in centi-Watts (cW).
      - id: eps_total_avg_pcu_power_output_cw
        type: s4le
        doc: |
          Average PCU output power (running average) in centi-Watts (cW).
      - id: obc_temperature_cc
        type: s4le
        doc: |
          OBC (STM32 die) temperature in centi-Celsius (°C × 100).
          Divide by 100 for °C.
      - id: reboot_reason
        type: u1
        enum: stm32_reset_cause_enum
        doc: |
          STM32 reset cause for the most recent OBC reboot.
      - id: cts1_operation_state
        type: u1
        enum: cts1_operation_state_enum
        doc: |
          Current high-level operational state of the satellite.
      - id: rbf_pin_state
        type: u1
        enum: obc_rbf_state_enum
        doc: |
          Remove-Before-Flight (RBF) pin state.
          FLYING (1) = pin removed, in-flight mode.
          BENCH (0)  = pin inserted, bench/test mode.
      - id: mpi_rx_mode_enum
        type: u1
        enum: mpi_rx_mode_enum
        doc: |
          Current receive mode of the MPI (Mini Plasma Imager) instrument.
      - id: mpi_transceiver_state_enum
        type: u1
        enum: mpi_transceiver_state_enum
        doc: |
          Current hardware transceiver state of the MPI.
      - id: mpi_last_reason_for_stopping_enum
        type: u1
        enum: mpi_reason_for_stopping_enum
        doc: |
          Reason the MPI last exited active sensing mode.
      - id: gnss_uart_interrupt_enabled
        type: u1
        doc: |
          1 if the GNSS UART receive interrupt is currently enabled, 0 if not.
      - id: gnss_rx_mode_enum
        type: u1
        enum: gnss_rx_mode_enum
        doc: |
          Current GNSS receiver data-collection mode.
      - id: friendly_message
        type: str
        size: 42
        encoding: ASCII
        doc: |
          Null-terminated configurable ASCII message (42 bytes, zero-padded).
          Default: "Hello from CalgaryToSpace FrontierSat"
      - id: end_message
        type: str
        size: 4
        encoding: ASCII
        doc: |
          Fixed end marker. Expected value: "END\0".
        valid: '"END\0"'

enums:

  comms_packet_type_enum:
    0x01: beacon_basic        # Beacon packets are always this value.
    0x02: beacon_peripheral   # Unused entirely.
    0x03: log_message
    0x04: tcmd_response
    0x10: bulk_file_downlink

  comms_rf_switch_control_mode_enum:
    0: toggle_before_every_beacon  # default
    1: force_ant1
    2: force_ant2
    3: use_adcs_normal
    4: use_adcs_flipped            # assumes antennas are backwards
    255: unknown                   # error/unset

  time_sync_source_enum:
    0: none
    1: gnss_uart
    2: gnss_pps
    3: telecommand_absolute
    4: telecommand_correction
    5: eps_rtc                     # precise to 1 second only

  eps_mode_enum:
    0: startup
    1: nominal
    2: safety
    3: emergency_low_power

  eps_reset_cause_enum:
    0: power_on
    1: watchdog
    2: commanded
    3: control_system_reset
    4: emergency_low_power

  stm32_reset_cause_enum:
    0: unknown
    1: low_power_reset
    2: window_watchdog_reset
    3: independent_watchdog_reset
    4: software_reset
    5: external_reset_pin_reset
    6: brownout_reset
    7: option_byte_loader_reset
    8: firewall_reset

  cts1_operation_state_enum:
    0: booted_and_waiting          # awaiting deployment trigger (~60 min countdown)
    1: deploying                   # short-lived; antenna deployment in progress
    2: nominal_with_radio_tx       # normal flight ops, TX enabled
    3: nominal_without_radio_tx    # normal ops, TX disabled (bench testing)

  obc_rbf_state_enum:
    0: bench                       # RBF pin inserted, ground/test mode
    1: flying                      # RBF pin removed, flight mode

  mpi_rx_mode_enum:
    0: command_mode                # MPI is in command mode
    1: sensing_mode                # science data is being collected
    2: not_listening_to_mpi        # MPI may be transmitting but OBC ignores it

  mpi_transceiver_state_enum:
    0: inactive
    1: mosi
    2: miso
    3: duplex

  mpi_reason_for_stopping_enum:
    0: not_set
    1: temperature_exceeded
    2: telecommand
    3: max_time_exceeded
    4: self_check_done

  gnss_rx_mode_enum:
    0: command_mode                # GNSS is in command mode
    1: firehose_mode               # GNSS is in firehose data-storage mode
    2: disabled                    # GNSS data not being collected/stored
