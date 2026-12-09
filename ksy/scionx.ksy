---
meta:
  id: scionx
  title: SCION-X Telemetry + Digipeater Decoder
  endian: le
doc-ref: 'https://github.com/JacyyChang/scionx-decode-writeup/blob/main/04_Beacon/SCIONX_TLMnew.xlsx'
# 2026-10-29 by DL7NDR
doc: |
  :field apid: scionx.type_check.telemetry.apid
  :field first_boot: scionx.type_check.telemetry.first_boot
  :field going_to_adcs_commission: scionx.type_check.telemetry.going_to_adcs_commission
  :field adcs_commissioned: scionx.type_check.telemetry.adcs_commissioned
  :field mag: scionx.type_check.telemetry.mag
  :field sp1: scionx.type_check.telemetry.sp1
  :field sp2: scionx.type_check.telemetry.sp2
  :field vhf: scionx.type_check.telemetry.vhf
  :field uhf: scionx.type_check.telemetry.uhf
  :field sys_sate_factory_reset: scionx.type_check.telemetry.sys_sate_factory_reset
  :field sys_sate_reset: scionx.type_check.telemetry.sys_sate_reset
  :field main_sd_select: scionx.type_check.telemetry.main_sd_select
  :field nominal: scionx.type_check.telemetry.nominal
  :field obc_time: scionx.type_check.telemetry.obc_time
  :field current_mode: scionx.type_check.telemetry.current_mode
  :field eps_state: scionx.type_check.telemetry.eps_state
  :field adcs_state: scionx.type_check.telemetry.adcs_state
  :field uhf_state: scionx.type_check.telemetry.uhf_state
  :field xband_state: scionx.type_check.telemetry.xband_state
  :field cip_state: scionx.type_check.telemetry.cip_state
  :field hyperscan_state: scionx.type_check.telemetry.hyperscan_state
  :field seuv_state: scionx.type_check.telemetry.seuv_state
  :field aprs_state: scionx.type_check.telemetry.aprs_state
  :field fsw_reboot_count: scionx.type_check.telemetry.fsw_reboot_count
  :field cmd_accept_count: scionx.type_check.telemetry.cmd_accept_count
  :field cmd_reject_count: scionx.type_check.telemetry.cmd_reject_count
  :field last_packet_send: scionx.type_check.telemetry.last_packet_send
  :field last_packet_send_time: scionx.type_check.telemetry.last_packet_send_time
  :field last_accept_cmd_time: scionx.type_check.telemetry.last_accept_cmd_time
  :field last_accept_cmd_type_opcode: scionx.type_check.telemetry.last_accept_cmd_type_opcode
  :field last_accept_cmd_type_apid: scionx.type_check.telemetry.last_accept_cmd_type_apid
  :field fsw_static_data_addr: scionx.type_check.telemetry.fsw_static_data_addr
  :field fsw_dynamic_data_addr: scionx.type_check.telemetry.fsw_dynamic_data_addr
  :field sd_write_pointer_beacon: scionx.type_check.telemetry.sd_write_pointer_beacon
  :field sd_write_pointer_plcip: scionx.type_check.telemetry.sd_write_pointer_plcip
  :field sd_write_pointer_plseuv: scionx.type_check.telemetry.sd_write_pointer_plseuv
  :field sd_write_pointer_plhyperscan: scionx.type_check.telemetry.sd_write_pointer_plhyperscan
  :field sd_write_pointer_adcsdetaildata: scionx.type_check.telemetry.sd_write_pointer_adcsdetaildata
  :field cmd_loss_timer: scionx.type_check.telemetry.cmd_loss_timer
  :field hyperscan_xband_write_file_number: scionx.type_check.telemetry.hyperscan_xband_write_file_number
  :field seuv_xband_write_file_number: scionx.type_check.telemetry.seuv_xband_write_file_number
  :field cip_xband_write_file_number: scionx.type_check.telemetry.cip_xband_write_file_number
  :field adcs_time: scionx.type_check.telemetry.adcs_time
  :field adcs_time_milliseconds: scionx.type_check.telemetry.adcs_time_milliseconds
  :field adcs_3v3_current: scionx.type_check.telemetry.adcs_3v3_current
  :field adcs_5v_current: scionx.type_check.telemetry.adcs_5v_current
  :field adcs_vbat_current: scionx.type_check.telemetry.adcs_vbat_current
  :field adcs_mcu_temperature: scionx.type_check.telemetry.adcs_mcu_temperature
  :field adcs_mag_temperature: scionx.type_check.telemetry.adcs_mag_temperature
  :field adcs_attitude_estimation_mode: scionx.type_check.telemetry.adcs_attitude_estimation_mode
  :field adcs_control_mode: scionx.type_check.telemetry.adcs_control_mode
  :field adcs_run_mode: scionx.type_check.telemetry.adcs_run_mode
  :field adcs_cubecontrol_signal: scionx.type_check.telemetry.adcs_cubecontrol_signal
  :field adcs_cubecontrol_motor: scionx.type_check.telemetry.adcs_cubecontrol_motor
  :field adcs_cubesense1: scionx.type_check.telemetry.adcs_cubesense1
  :field adcs_cubesense2: scionx.type_check.telemetry.adcs_cubesense2
  :field adcs_cubewheel1: scionx.type_check.telemetry.adcs_cubewheel1
  :field adcs_cubewheel2: scionx.type_check.telemetry.adcs_cubewheel2
  :field adcs_cubewheel3: scionx.type_check.telemetry.adcs_cubewheel3
  :field adcs_cubestar: scionx.type_check.telemetry.adcs_cubestar
  :field adcs_cubesense1_communications: scionx.type_check.telemetry.adcs_cubesense1_communications
  :field adcs_cubesense2_communications: scionx.type_check.telemetry.adcs_cubesense2_communications
  :field adcs_cubecontrol_signal_communications: scionx.type_check.telemetry.adcs_cubecontrol_signal_communications
  :field adcs_cubecontrol_motor_communications: scionx.type_check.telemetry.adcs_cubecontrol_motor_communications
  :field adcs_cubewheel1_communications: scionx.type_check.telemetry.adcs_cubewheel1_communications
  :field adcs_cubewheel2_communications: scionx.type_check.telemetry.adcs_cubewheel2_communications
  :field adcs_cubewheel3_communications: scionx.type_check.telemetry.adcs_cubewheel3_communications
  :field adcs_cubestar_communications: scionx.type_check.telemetry.adcs_cubestar_communications
  :field adcs_cam1_sram_overcurrent_detected: scionx.type_check.telemetry.adcs_cam1_sram_overcurrent_detected
  :field adcs_cam1_3v3_overcurrent_detected: scionx.type_check.telemetry.adcs_cam1_3v3_overcurrent_detected
  :field adcs_cam1_sensor_busy: scionx.type_check.telemetry.adcs_cam1_sensor_busy
  :field adcs_cam1_sensor_detection: scionx.type_check.telemetry.adcs_cam1_sensor_detection
  :field adcs_cam2_sram_overcurrent_detected: scionx.type_check.telemetry.adcs_cam2_sram_overcurrent_detected
  :field adcs_cam2_3v3_overcurrent_detected: scionx.type_check.telemetry.adcs_cam2_3v3_overcurrent_detected
  :field adcs_cam2_sensor_busy: scionx.type_check.telemetry.adcs_cam2_sensor_busy
  :field adcs_cam2_sensor_detection: scionx.type_check.telemetry.adcs_cam2_sensor_detection
  :field adcs_magnetometer_range: scionx.type_check.telemetry.adcs_magnetometer_range
  :field adcs_sun_sensor_range: scionx.type_check.telemetry.adcs_sun_sensor_range
  :field adcs_nadir_sensor_range: scionx.type_check.telemetry.adcs_nadir_sensor_range
  :field adcs_rate_sensor_range: scionx.type_check.telemetry.adcs_rate_sensor_range
  :field adcs_wheel_speed_range: scionx.type_check.telemetry.adcs_wheel_speed_range
  :field adcs_coarse_sun_sensor: scionx.type_check.telemetry.adcs_coarse_sun_sensor
  :field adcs_startracker_match: scionx.type_check.telemetry.adcs_startracker_match
  :field adcs_star_tracker_overcurrent_detected: scionx.type_check.telemetry.adcs_star_tracker_overcurrent_detected
  :field adcs_eci_referenced_x_coordinate: scionx.type_check.telemetry.adcs_eci_referenced_x_coordinate
  :field adcs_eci_referenced_y_coordinate: scionx.type_check.telemetry.adcs_eci_referenced_y_coordinate
  :field adcs_eci_referenced_z_coordinate: scionx.type_check.telemetry.adcs_eci_referenced_z_coordinate
  :field adcs_x_angular_rate: scionx.type_check.telemetry.adcs_x_angular_rate
  :field adcs_y_angular_rate: scionx.type_check.telemetry.adcs_y_angular_rate
  :field adcs_z_angular_rate: scionx.type_check.telemetry.adcs_z_angular_rate
  :field adcs_estimated_x_angular_rate: scionx.type_check.telemetry.adcs_estimated_x_angular_rate
  :field adcs_estimated_y_angular_rate: scionx.type_check.telemetry.adcs_estimated_y_angular_rate
  :field adcs_estimated_z_angular_rate: scionx.type_check.telemetry.adcs_estimated_z_angular_rate
  :field adcs_current_steps: scionx.type_check.telemetry.adcs_current_steps
  :field adcs_sun_vector_x: scionx.type_check.telemetry.adcs_sun_vector_x
  :field adcs_sun_vector_y: scionx.type_check.telemetry.adcs_sun_vector_y
  :field adcs_sun_vector_z: scionx.type_check.telemetry.adcs_sun_vector_z
  :field adcs_telecommand_counter: scionx.type_check.telemetry.adcs_telecommand_counter
  :field adcs_telemetry_request_counter: scionx.type_check.telemetry.adcs_telemetry_request_counter
  :field adcs_last_tc_id: scionx.type_check.telemetry.adcs_last_tc_id
  :field adcs_processed_flag: scionx.type_check.telemetry.adcs_processed_flag
  :field adcs_tc_error_status: scionx.type_check.telemetry.adcs_tc_error_status
  :field adcs_tc_parameter_error_index: scionx.type_check.telemetry.adcs_tc_parameter_error_index
  :field adcs_x_wheel_speed: scionx.type_check.telemetry.adcs_x_wheel_speed
  :field adcs_y_wheel_speed: scionx.type_check.telemetry.adcs_y_wheel_speed
  :field adcs_z_wheel_speed: scionx.type_check.telemetry.adcs_z_wheel_speed
  :field adcs_eclipse_sun_is_above_local_horizon: scionx.type_check.telemetry.adcs_eclipse_sun_is_above_local_horizon
  :field uhf_temperature: scionx.type_check.telemetry.uhf_temperature
  :field uhf_swd_function: scionx.type_check.telemetry.uhf_swd_function
  :field uhf_echo_mode: scionx.type_check.telemetry.uhf_echo_mode
  :field uhf_afc: scionx.type_check.telemetry.uhf_afc
  :field uhf_swd_announciate: scionx.type_check.telemetry.uhf_swd_announciate
  :field uhf_readback_mode: scionx.type_check.telemetry.uhf_readback_mode
  :field uhf_channel: scionx.type_check.telemetry.uhf_channel
  :field xband_symbol_rate: scionx.type_check.telemetry.xband_symbol_rate
  :field xband_transmit_power: scionx.type_check.telemetry.xband_transmit_power
  :field xband_modcod: scionx.type_check.telemetry.xband_modcod
  :field xband_roll_off: scionx.type_check.telemetry.xband_roll_off
  :field xband_pilot_signal: scionx.type_check.telemetry.xband_pilot_signal
  :field xband_fec_frame_size: scionx.type_check.telemetry.xband_fec_frame_size
  :field xband_system_state: scionx.type_check.telemetry.xband_system_state
  :field xband_central_frequency: scionx.type_check.telemetry.xband_central_frequency
  :field xband_buc_pll_lock_unlock: scionx.type_check.telemetry.xband_buc_pll_lock_unlock
  :field xband_buc_over_temperature: scionx.type_check.telemetry.xband_buc_over_temperature
  :field xband_sdr_not_initialized: scionx.type_check.telemetry.xband_sdr_not_initialized
  :field xband_buc_communication_error: scionx.type_check.telemetry.xband_buc_communication_error
  :field xband_system_over_temperature_stop: scionx.type_check.telemetry.xband_system_over_temperature_stop
  :field xband_warning_predistortion_not_ok: scionx.type_check.telemetry.xband_warning_predistortion_not_ok
  :field xband_pa_temperature: scionx.type_check.telemetry.xband_pa_temperature
  :field xband_measured_tx_power: scionx.type_check.telemetry.xband_measured_tx_power
  :field eps_sp0_voltage: scionx.type_check.telemetry.eps_sp0_voltage
  :field eps_sp1_voltage: scionx.type_check.telemetry.eps_sp1_voltage
  :field eps_sp2_voltage: scionx.type_check.telemetry.eps_sp2_voltage
  :field eps_sp3_voltage: scionx.type_check.telemetry.eps_sp3_voltage
  :field eps_sp4_voltage: scionx.type_check.telemetry.eps_sp4_voltage
  :field eps_sp0_current: scionx.type_check.telemetry.eps_sp0_current
  :field eps_sp1_current: scionx.type_check.telemetry.eps_sp1_current
  :field eps_sp2_current: scionx.type_check.telemetry.eps_sp2_current
  :field eps_sp3_current: scionx.type_check.telemetry.eps_sp3_current
  :field eps_sp4_current: scionx.type_check.telemetry.eps_sp4_current
  :field eps_battery_voltage: scionx.type_check.telemetry.eps_battery_voltage
  :field eps_battery_current: scionx.type_check.telemetry.eps_battery_current
  :field eps_main_battery_voltage: scionx.type_check.telemetry.eps_main_battery_voltage
  :field eps_main_battery_current: scionx.type_check.telemetry.eps_main_battery_current
  :field eps_main_soc: scionx.type_check.telemetry.eps_main_soc
  :field eps_battery_temperature_1: scionx.type_check.telemetry.eps_battery_temperature_1
  :field eps_battery_temperature_2: scionx.type_check.telemetry.eps_battery_temperature_2
  :field eps_battery_temperature_3: scionx.type_check.telemetry.eps_battery_temperature_3
  :field eps_sp0_temperature: scionx.type_check.telemetry.eps_sp0_temperature
  :field eps_sp1_temperature: scionx.type_check.telemetry.eps_sp1_temperature
  :field eps_sp2_temperature: scionx.type_check.telemetry.eps_sp2_temperature
  :field eps_sp3_temperature: scionx.type_check.telemetry.eps_sp3_temperature
  :field eps_sp4_temperature: scionx.type_check.telemetry.eps_sp4_temperature
  :field eps_main_board_temperature: scionx.type_check.telemetry.eps_main_board_temperature
  :field eps_distribution_board_temperature: scionx.type_check.telemetry.eps_distribution_board_temperature
  :field eps_cdh3v3_temperature: scionx.type_check.telemetry.eps_cdh3v3_temperature
  :field eps_cdh3v3_voltage: scionx.type_check.telemetry.eps_cdh3v3_voltage
  :field eps_cdh3v3_current: scionx.type_check.telemetry.eps_cdh3v3_current
  :field eps_uhf7v_voltage: scionx.type_check.telemetry.eps_uhf7v_voltage
  :field eps_uhf7v_current: scionx.type_check.telemetry.eps_uhf7v_current
  :field eps_h_scan5v_voltage: scionx.type_check.telemetry.eps_h_scan5v_voltage
  :field eps_h_scan5v_current: scionx.type_check.telemetry.eps_h_scan5v_current
  :field eps_adcs5v_voltage: scionx.type_check.telemetry.eps_adcs5v_voltage
  :field eps_adcs5v_current: scionx.type_check.telemetry.eps_adcs5v_current
  :field eps_adcs12v_voltage: scionx.type_check.telemetry.eps_adcs12v_voltage
  :field eps_adcs12v_current: scionx.type_check.telemetry.eps_adcs12v_current
  :field eps_adcs3v3_voltage: scionx.type_check.telemetry.eps_adcs3v3_voltage
  :field eps_adcs3v3_current: scionx.type_check.telemetry.eps_adcs3v3_current
  :field eps_cip12v_voltage: scionx.type_check.telemetry.eps_cip12v_voltage
  :field eps_cip12v_current: scionx.type_check.telemetry.eps_cip12v_current
  :field eps_xband12v_voltage: scionx.type_check.telemetry.eps_xband12v_voltage
  :field eps_xband12v_current: scionx.type_check.telemetry.eps_xband12v_current
  :field eps_seuv5v_voltage: scionx.type_check.telemetry.eps_seuv5v_voltage
  :field eps_seuv5v_current: scionx.type_check.telemetry.eps_seuv5v_current
  :field eps_seuv3v3_voltage: scionx.type_check.telemetry.eps_seuv3v3_voltage
  :field eps_seuv3v3_current: scionx.type_check.telemetry.eps_seuv3v3_current
  :field eps_aprs5v_voltage: scionx.type_check.telemetry.eps_aprs5v_voltage
  :field eps_aprs5v_current: scionx.type_check.telemetry.eps_aprs5v_current
  :field cip_mode: scionx.type_check.telemetry.cip_mode
  :field cip_temperature_0: scionx.type_check.telemetry.cip_temperature_0
  :field cip_temperature_1: scionx.type_check.telemetry.cip_temperature_1
  :field cip_temperature_2: scionx.type_check.telemetry.cip_temperature_2
  :field hyperscan_smartfusion2_current: scionx.type_check.telemetry.hyperscan_smartfusion2_current
  :field hyperscan_smartfusion2_temperature_1: scionx.type_check.telemetry.hyperscan_smartfusion2_temperature_1
  :field hyperscan_cmos_voltage_1: scionx.type_check.telemetry.hyperscan_cmos_voltage_1
  :field hyperscan_cmos_voltage_2: scionx.type_check.telemetry.hyperscan_cmos_voltage_2
  :field hyperscan_cmos_voltage_3: scionx.type_check.telemetry.hyperscan_cmos_voltage_3
  :field hyperscan_cmos_voltage_4: scionx.type_check.telemetry.hyperscan_cmos_voltage_4
  :field hyperscan_cmos_current: scionx.type_check.telemetry.hyperscan_cmos_current
  :field hyperscan_cmos_temperature_1: scionx.type_check.telemetry.hyperscan_cmos_temperature_1
  :field aprs_rx_voltage: scionx.type_check.telemetry.aprs_rx_voltage
  :field aprs_tx_voltage: scionx.type_check.telemetry.aprs_tx_voltage
  :field aprs_radio_on_off: scionx.type_check.telemetry.aprs_radio_on_off
  :field aprs_digipeater_on_off: scionx.type_check.telemetry.aprs_digipeater_on_off
  :field aprs_temperature: scionx.type_check.telemetry.aprs_temperature
  :field digi_dest_callsign: scionx.type_check.ax25_frame.ax25_header.dest_callsign_raw.callsign_ror.callsign
  :field digi_src_callsign: scionx.type_check.ax25_frame.ax25_header.src_callsign_raw.callsign_ror.callsign
  :field digi_src_ssid: scionx.type_check.ax25_frame.ax25_header.src_ssid_raw.ssid
  :field digi_dest_ssid: scionx.type_check.ax25_frame.ax25_header.dest_ssid_raw.ssid
  :field rpt_instance___callsign: scionx.type_check.ax25_frame.ax25_header.repeater.rpt_instance.___.rpt_callsign_raw.callsign_ror.callsign
  :field rpt_instance___ssid: scionx.type_check.ax25_frame.ax25_header.repeater.rpt_instance.___.rpt_ssid_raw.ssid
  :field rpt_instance___hbit: scionx.type_check.ax25_frame.ax25_header.repeater.rpt_instance.___.rpt_ssid_raw.hbit
  :field digi_ctl: scionx.type_check.ax25_frame.ax25_header.ctl
  :field digi_pid: scionx.type_check.ax25_frame.ax25_header.pid
  :field digi_message: scionx.type_check.ax25_frame.ax25_info.digi_message


seq:
  - id: scionx
    type: scionx_t

types:
  scionx_t:
    seq:
      - id: type_check
        type:
          switch-on: check
          cases:
            0x03f0: tlm
            _: digi

    instances:
        check:
              type: u2be
              pos: 14

  tlm:
    seq:
      - id: ax25_header
        type: ax25_header
      - id: telemetry
        type: telemetry

    types:
      ax25_header:
        seq:   
          - id: dest_callsign_raw
            type: callsign_raw
          - id: dest_ssid
            type: u1
          - id: src_callsign_raw
            type: callsign_raw
          - id: src_ssid
            type: u1
          - id: ctl_pid
            type: u2be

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
              any-of:
                - '"BN0SCX"'
                - '"BN0CU "'


      telemetry:
        seq:   
          - id: apid
            type: u1
          - id: first_boot
            type: b1
          - id: going_to_adcs_commission
            type: b1
          - id: adcs_commissioned
            type: b1
          - id: mag
            type: b1
          - id: sp1
            type: b1
          - id: sp2
            type: b1
          - id: vhf
            type: b1
          - id: uhf
            type: b1
          - id: sys_sate_factory_reset
            type: b1
          - id: sys_sate_reset
            type: b1
          - id: main_sd_select
            type: b1
          - id: nominal
            type: b1
          - id: nan
            type: b4
          - id: obc_time
            type: u4
          - id: current_mode
            type: u1
          - id: eps_state
            type: b1
          - id: adcs_state
            type: b1
          - id: uhf_state
            type: b1
          - id: xband_state
            type: b1
          - id: cip_state
            type: b1
          - id: hyperscan_state
            type: b1
          - id: seuv_state
            type: b1
          - id: aprs_state
            type: b1
          - id: fsw_reboot_count
            type: u2
          - id: cmd_accept_count
            type: u2
          - id: cmd_reject_count
            type: u2
          - id: last_packet_send
            type: u4
          - id: last_packet_send_time
            type: u4
          - id: last_accept_cmd_time
            type: u4
          - id: last_accept_cmd_type_opcode
            type: b4
          - id: last_accept_cmd_type_apid
            type: b4
          - id: fsw_static_data_addr
            type: u4
          - id: fsw_dynamic_data_addr
            type: u4
          - id: sd_write_pointer_beacon
            type: u4
          - id: sd_write_pointer_plcip
            type: u4
          - id: sd_write_pointer_plseuv
            type: u4
          - id: sd_write_pointer_plhyperscan
            type: u4
          - id: sd_write_pointer_adcsdetaildata
            type: u4
          - id: cmd_loss_timer
            type: u4
          - id: hyperscan_xband_write_file_number
            type: u2
          - id: seuv_xband_write_file_number
            type: u2
          - id: cip_xband_write_file_number
            type: u2
          - id: adcs_time
            type: u4
          - id: adcs_time_milliseconds
            type: u2
          - id: adcs_3v3_current
            type: u2
          - id: adcs_5v_current
            type: u2
          - id: adcs_vbat_current
            type: u2
          - id: adcs_mcu_temperature
            type: u2
          - id: adcs_mag_temperature
            type: u2
          - id: adcs_attitude_estimation_mode
            type: b4
          - id: adcs_control_mode
            type: b4
          - id: adcs_run_mode
            type: b2
          - id: nan_2
            type: b6
          - id: adcs_cubecontrol_signal
            type: b1
          - id: adcs_cubecontrol_motor
            type: b1
          - id: adcs_cubesense1
            type: b1
          - id: adcs_cubesense2     
            type: b1
          - id: adcs_cubewheel1
            type: b1
          - id: adcs_cubewheel2     
            type: b1
          - id: adcs_cubewheel3     
            type: b1
          - id: adcs_cubestar     
            type: b1
          - id: adcs_cubesense1_communications
            type: b1
          - id: adcs_cubesense2_communications
            type: b1
          - id: adcs_cubecontrol_signal_communications
            type: b1
          - id: adcs_cubecontrol_motor_communications
            type: b1
          - id: adcs_cubewheel1_communications
            type: b1
          - id: adcs_cubewheel2_communications    
            type: b1
          - id: adcs_cubewheel3_communications    
            type: b1
          - id: adcs_cubestar_communications
            type: b1
          - id: adcs_cam1_sram_overcurrent_detected
            type: b1
          - id: adcs_cam1_3v3_overcurrent_detected
            type: b1
          - id: adcs_cam1_sensor_busy
            type: b1
          - id: adcs_cam1_sensor_detection
            type: b1
          - id: adcs_cam2_sram_overcurrent_detected
            type: b1
          - id: adcs_cam2_3v3_overcurrent_detected
            type: b1
          - id: adcs_cam2_sensor_busy
            type: b1
          - id: adcs_cam2_sensor_detection
            type: b1
          - id: adcs_magnetometer_range
            type: b1
          - id: adcs_sun_sensor_range
            type: b1
          - id: adcs_nadir_sensor_range
            type: b1
          - id: adcs_rate_sensor_range
            type: b1
          - id: adcs_wheel_speed_range
            type: b1
          - id: adcs_coarse_sun_sensor
            type: b1
          - id: adcs_startracker_match
            type: b1
          - id: adcs_star_tracker_overcurrent_detected 
            type: b1
          - id: adcs_eci_referenced_x_coordinate
            type: s2
          - id: adcs_eci_referenced_y_coordinate
            type: s2
          - id: adcs_eci_referenced_z_coordinate
            type: s2
          - id: adcs_x_angular_rate
            type: s2
          - id: adcs_y_angular_rate
            type: s2
          - id: adcs_z_angular_rate
            type: s2
          - id: adcs_estimated_x_angular_rate
            type: s2
          - id: adcs_estimated_y_angular_rate
            type: s2
          - id: adcs_estimated_z_angular_rate
            type: s2
          - id: adcs_current_steps
            type: b4
          - id: nan_3
            type: b4
          - id: adcs_sun_vector_x
            type: s2
          - id: adcs_sun_vector_y
            type: s2
          - id: adcs_sun_vector_z
            type: s2
          - id: adcs_telecommand_counter
            type: u2
          - id: adcs_telemetry_request_counter
            type: u2
          - id: adcs_last_tc_id
            type: u1
          - id: adcs_processed_flag 
            type: b1
          - id: adcs_tc_error_status 
            type: b4
          - id: adcs_tc_parameter_error_index
            type: u1
          - id: adcs_x_wheel_speed
            type: s2
          - id: adcs_y_wheel_speed
            type: s2
          - id: adcs_z_wheel_speed
            type: s2
          - id: adcs_eclipse_sun_is_above_local_horizon
            type: b1
          - id: nan_4
            type: b7
          - id: uhf_temperature
            type: s1
          - id: uhf_swd_function
            type: b1
          - id: uhf_echo_mode
            type: b1
          - id: uhf_afc
            type: b1
          - id: uhf_swd_announciate
            type: b1
          - id: uhf_readback_mode
            type: b2
          - id: uhf_channel
            type: b2
          - id: xband_symbol_rate
            type: u1
          - id: xband_transmit_power
            type: u1
          - id: xband_modcod
            type: u1
          - id: xband_roll_off
            type: b2
          - id: xband_pilot_signal
            type: b1
          - id: xband_fec_frame_size
            type: b1
          - id: xband_system_state
            type: b2
          - id: nan_5
            type: b2
          - id: xband_central_frequency
            type: f4
          - id: xband_buc_pll_lock_unlock 
            type: b1
          - id: xband_buc_over_temperature 
            type: b1
          - id: xband_sdr_not_initialized 
            type: b1
          - id: xband_buc_communication_error 
            type: b1
          - id: xband_system_over_temperature_stop 
            type: b1
          - id: xband_warning_predistortion_not_ok 
            type: b1
          - id: nan_6
            type: b2
          - id: xband_pa_temperature
            type: s2
          - id: xband_measured_tx_power
            type: u2
          - id: eps_sp0_voltage
            type: u2
          - id: eps_sp1_voltage
            type: u2
          - id: eps_sp2_voltage
            type: u2
          - id: eps_sp3_voltage
            type: u2
          - id: eps_sp4_voltage
            type: u2
          - id: eps_sp0_current
            type: u2
          - id: eps_sp1_current
            type: u2
          - id: eps_sp2_current
            type: u2
          - id: eps_sp3_current
            type: u2
          - id: eps_sp4_current
            type: u2
          - id: eps_battery_voltage
            type: u2
          - id: eps_battery_current
            type: s2
          - id: eps_main_battery_voltage
            type: u2
          - id: eps_main_battery_current
            type: s2
          - id: eps_main_soc
            type: u2
          - id: eps_battery_temperature_1
            type: s1
          - id: eps_battery_temperature_2
            type: s1
          - id: eps_battery_temperature_3
            type: s1
          - id: eps_sp0_temperature
            type: s1
          - id: eps_sp1_temperature
            type: s1
          - id: eps_sp2_temperature
            type: s1
          - id: eps_sp3_temperature
            type: s1
          - id: eps_sp4_temperature
            type: s1
          - id: eps_main_board_temperature
            type: s1
          - id: eps_distribution_board_temperature
            type: s1
          - id: eps_cdh3v3_temperature
            type: s1
          - id: eps_cdh3v3_voltage
            type: u2
          - id: eps_cdh3v3_current
            type: u2
          - id: eps_uhf7v_voltage
            type: u2
          - id: eps_uhf7v_current
            type: u2
          - id: eps_h_scan5v_voltage
            type: u2
          - id: eps_h_scan5v_current
            type: u2
          - id: eps_adcs5v_voltage
            type: u2
          - id: eps_adcs5v_current
            type: u2
          - id: eps_adcs12v_voltage
            type: u2
          - id: eps_adcs12v_current
            type: u2
          - id: eps_adcs3v3_voltage
            type: u2
          - id: eps_adcs3v3_current
            type: u2
          - id: eps_cip12v_voltage
            type: u2
          - id: eps_cip12v_current
            type: u2
          - id: eps_xband12v_voltage
            type: u2
          - id: eps_xband12v_current
            type: u2
          - id: eps_seuv5v_voltage
            type: u2
          - id: eps_seuv5v_current
            type: u2
          - id: eps_seuv3v3_voltage
            type: u2
          - id: eps_seuv3v3_current
            type: u2
          - id: eps_aprs5v_voltage
            type: u2
          - id: eps_aprs5v_current
            type: u2
          - id: cip_mode
            type: b2
          - id: nan_7
            type: b6
          - id: cip_temperature_0
            type: u2
          - id: cip_temperature_1
            type: u2
          - id: cip_temperature_2
            type: u2
          - id: hyperscan_smartfusion2_current
            type: u2
          - id: hyperscan_smartfusion2_temperature_1
            type: u2
          - id: hyperscan_cmos_voltage_1
            type: u2
          - id: hyperscan_cmos_voltage_2
            type: u2
          - id: hyperscan_cmos_voltage_3
            type: u2
          - id: hyperscan_cmos_voltage_4
            type: u2
          - id: hyperscan_cmos_current
            type: u2
          - id: hyperscan_cmos_temperature_1
            type: u2
          - id: nan_8
            type: u1
          - id: aprs_rx_voltage
            type: u1
          - id: aprs_tx_voltage
            type: u1
          - id: aprs_radio_on_off
            type: b2
          - id: aprs_digipeater_on_off
            type: b2
          - id: nan_9
            type: b4
          - id: aprs_temperature
            type: u2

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
