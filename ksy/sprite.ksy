---
meta:
  id: sprite
  title: SPRITE Beacon Parser
  endian: be
doc: |
  :field dest_callsign: ax25_frame.ax25_header.dest_callsign_raw.callsign_ror.callsign
  :field src_callsign: ax25_frame.ax25_header.src_callsign_raw.callsign_ror.callsign
  :field src_ssid: ax25_frame.ax25_header.src_ssid_raw.ssid
  :field dest_ssid: ax25_frame.ax25_header.dest_ssid_raw.ssid
  :field ctl: ax25_frame.ax25_header.ctl
  :field pid: ax25_frame.payload.pid
  :field ccsds_version: ax25_frame.payload.ax25_info.ccsds_space_packet.packet_primary_header.ccsds_version
  :field packet_type: ax25_frame.payload.ax25_info.ccsds_space_packet.packet_primary_header.packet_type
  :field secondary_header_flag: ax25_frame.payload.ax25_info.ccsds_space_packet.packet_primary_header.secondary_header_flag
  :field is_stored_data: ax25_frame.payload.ax25_info.ccsds_space_packet.packet_primary_header.is_stored_data
  :field application_process_id: ax25_frame.payload.ax25_info.ccsds_space_packet.packet_primary_header.application_process_id
  :field grouping_flag: ax25_frame.payload.ax25_info.ccsds_space_packet.packet_primary_header.grouping_flag
  :field sequence_count: ax25_frame.payload.ax25_info.ccsds_space_packet.packet_primary_header.sequence_count
  :field packet_length: ax25_frame.payload.ax25_info.ccsds_space_packet.packet_primary_header.packet_length
  :field time_stamp_seconds: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.secondary_header.time_stamp_seconds
  :field sub_seconds: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.secondary_header.sub_seconds
  :field padding: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.secondary_header.padding
  :field sw_cmd_recv_cnt: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_cmd_recv_cnt
  :field sw_cmd_fmt_cnt: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_cmd_fmt_cnt
  :field sw_cmd_rjct_cnt: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_cmd_rjct_cnt
  :field sw_cmd_succ_cnt: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_cmd_succ_cnt
  :field padding1: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.padding1
  :field padding2: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.padding2
  :field sw_cmd_fail_code: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_cmd_fail_code
  :field sw_cmd_xsum_state: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_cmd_xsum_state
  :field reusable_spare_1: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.reusable_spare_1
  :field reusable_spare_2: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.reusable_spare_2
  :field reusable_spare_3: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.reusable_spare_3
  :field reusable_spare_4: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.reusable_spare_4
  :field reusable_spare_5: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.reusable_spare_5
  :field sw_cmd_arm_state_uhf: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_cmd_arm_state_uhf
  :field sw_cmd_arm_state_seq: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_cmd_arm_state_seq
  :field sw_cmd_arm_state_dbg: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_cmd_arm_state_dbg
  :field sw_eps_pwr_state_htr2: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_eps_pwr_state_htr2
  :field sw_eps_pwr_state_hvps: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_eps_pwr_state_hvps
  :field sw_eps_pwr_state_relay: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_eps_pwr_state_relay
  :field sw_eps_pwr_state_det: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_eps_pwr_state_det
  :field sw_eps_pwr_state_deploy: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_eps_pwr_state_deploy
  :field sw_eps_pwr_state_sband: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_eps_pwr_state_sband
  :field sw_eps_pwr_state_uhf: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_eps_pwr_state_uhf
  :field sw_eps_pwr_state_adcs: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_eps_pwr_state_adcs
  :field sw_time_since_rx: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_time_since_rx
  :field sw_bat_alive_state: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_bat_alive_state
  :field sw_mode_clt_cnt: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_mode_clt_cnt
  :field sw_mode_system_mode: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_mode_system_mode
  :field sw_sband_sync_state: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_sband_sync_state
  :field sw_sband_timeout: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_sband_timeout
  :field reusable_spare_8: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.reusable_spare_8
  :field sw_uhf_alive: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_uhf_alive
  :field sw_uhf_temp: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_uhf_temp
  :field reusable_spare_9: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.reusable_spare_9
  :field sw_seq_state_auto: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_seq_state_auto
  :field sw_seq_state_op1: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_seq_state_op1
  :field sw_seq_state_op2: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_seq_state_op2
  :field sw_seq_state_op3: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_seq_state_op3
  :field sw_seq_stop_code_auto: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_seq_stop_code_auto
  :field sw_seq_stop_code_op1: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_seq_stop_code_op1
  :field sw_seq_stop_code_op2: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_seq_stop_code_op2
  :field sw_seq_stop_code_op3: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_seq_stop_code_op3
  :field sw_seq_exec_buf_auto: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_seq_exec_buf_auto
  :field sw_seq_exec_buf_op1: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_seq_exec_buf_op1
  :field sw_seq_exec_buf_op2: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_seq_exec_buf_op2
  :field sw_seq_exec_buf_op3: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_seq_exec_buf_op3
  :field sw_store_partition_write_misc: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_store_partition_write_misc
  :field sw_store_partition_read_misc: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_store_partition_read_misc
  :field sw_store_partition_write_adcs: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_store_partition_write_adcs
  :field sw_store_partition_read_adcs: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_store_partition_read_adcs
  :field sw_store_partition_write_beacon: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_store_partition_write_beacon
  :field sw_store_partition_read_beacon: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_store_partition_read_beacon
  :field sw_store_partition_write_log: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_store_partition_write_log
  :field sw_store_partition_read_log: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_store_partition_read_log
  :field sw_store_partition_write_sci: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_store_partition_write_sci
  :field sw_store_partition_read_sci: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_store_partition_read_sci
  :field sw_fp_resp_cnt: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_resp_cnt
  :field sw_ana_bus_v: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_bus_v
  :field sw_ana_3p3_v: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_3p3_v
  :field sw_ana_2p5_v: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_2p5_v
  :field sw_ana_1p8_v: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_1p8_v
  :field sw_ana_1p0_v: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_1p0_v
  :field sw_ana_3p3_i: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_3p3_i
  :field sw_ana_1p8_i: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_1p8_i
  :field sw_ana_1p0_i: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_1p0_i
  :field sw_ana_cdh_temp: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_cdh_temp
  :field sw_ana_cdh_3p3_ref: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_cdh_3p3_ref
  :field sw_ana_sa12_v: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_sa12_v
  :field sw_ana_sa12_i: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_sa12_i
  :field sw_ana_sa34_v: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_sa34_v
  :field sw_ana_sa34_i: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_sa34_i
  :field sw_ana_bat1_v: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_bat1_v
  :field sw_ana_bat2_v: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_bat2_v
  :field sw_ana_eps_temp: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_eps_temp
  :field sw_ana_eps_3p3_ref: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_eps_3p3_ref
  :field sw_ana_eps_bus_v: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_eps_bus_v
  :field sw_ana_eps_bus_i: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_eps_bus_i
  :field sw_ana_xact_v: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_xact_v
  :field sw_ana_xact_i: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_xact_i
  :field sw_ana_uhf_v: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_uhf_v
  :field sw_ana_uhf_i: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_uhf_i
  :field sw_ana_sband_v: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_sband_v
  :field sw_ana_sband_i: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_sband_i
  :field sw_ana_inst_v: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_inst_v
  :field sw_ana_inst_i: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_inst_i
  :field sw_ana_ifb_v: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_ifb_v
  :field sw_ana_ifb_i: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_ifb_i
  :field sw_ana_ifb_temp: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_ana_ifb_temp
  :field sw_adcs_alive: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_alive
  :field sw_adcs_ecl: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_ecl
  :field sw_adcs_att_valid: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_att_valid
  :field sw_adcs_ref_valid: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_ref_valid
  :field sw_adcs_time_valid: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_time_valid
  :field sw_adcs_mode: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_mode
  :field sw_adcs_recommend_sun_point: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_recommend_sun_point
  :field sw_adcs_sun_point_state: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_sun_point_state
  :field sw_fp_task_state: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_task_state
  :field sw_adcs_ana_voltage_2p5: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_ana_voltage_2p5
  :field sw_adcs_ana_voltage_1p8: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_ana_voltage_1p8
  :field sw_adcs_ana_voltage_1p0: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_ana_voltage_1p0
  :field sw_adcs_ana_det_temp: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_ana_det_temp
  :field sw_adcs_ana_motor1_temp: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_ana_motor1_temp
  :field sw_adcs_ana_motor2_temp: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_ana_motor2_temp
  :field sw_adcs_ana_motor3_temp: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_ana_motor3_temp
  :field sw_adcs_ana_motor4_temp: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_ana_motor4_temp
  :field sw_adcs_ana_digital_bus_v: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_ana_digital_bus_v
  :field sw_adcs_cmd_acpt: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_cmd_acpt
  :field sw_adcs_cmd_fail: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_cmd_fail
  :field sw_adcs_time: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_time
  :field sw_adcs_sun_vec1: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_sun_vec1
  :field sw_adcs_sun_vec2: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_sun_vec2
  :field sw_adcs_sun_vec3: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_sun_vec3
  :field sw_adcs_wheel_sp1: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_wheel_sp1
  :field sw_adcs_wheel_sp2: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_wheel_sp2
  :field sw_adcs_wheel_sp3: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_wheel_sp3
  :field sw_adcs_body_rt1: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_body_rt1
  :field sw_adcs_body_rt2: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_body_rt2
  :field sw_adcs_body_rt3: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_body_rt3
  :field sw_adcs_body_rt1_dps: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_body_rt1_dps
  :field sw_adcs_body_rt1_rpm: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_body_rt1_rpm
  :field sw_adcs_body_rt2_dps: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_body_rt2_dps
  :field sw_adcs_body_rt2_rpm: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_body_rt2_rpm
  :field sw_adcs_body_rt3_dps: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_body_rt3_dps
  :field sw_adcs_body_rt3_rpm: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_body_rt3_rpm
  :field sw_adcs_body_quat1: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_body_quat1
  :field sw_adcs_body_quat2: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_body_quat2
  :field sw_adcs_body_quat3: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_body_quat3
  :field sw_adcs_body_quat4: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_adcs_body_quat4
  :field sw_spare_0: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_spare_0
  :field sw_spare_1: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_spare_1
  :field sw_fp_passive_count: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_passive_count
  :field sw_fp_err_count: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_err_count
  :field sw_fp_wp_state_wp31: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp31
  :field sw_fp_wp_state_wp30: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp30
  :field sw_fp_wp_state_wp29: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp29
  :field sw_fp_wp_state_wp28: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp28
  :field sw_fp_wp_state_wp27: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp27
  :field sw_fp_wp_state_wp26: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp26
  :field sw_fp_wp_state_wp25: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp25
  :field sw_fp_wp_state_wp24: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp24
  :field sw_fp_wp_state_wp23: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp23
  :field sw_fp_wp_state_wp22: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp22
  :field sw_fp_wp_state_wp21: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp21
  :field sw_fp_wp_state_wp20: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp20
  :field sw_fp_wp_state_wp19: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp19
  :field sw_fp_wp_state_wp18: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp18
  :field sw_fp_wp_state_wp17: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp17
  :field sw_fp_wp_state_wp16: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp16
  :field sw_fp_wp_state_wp15: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp15
  :field sw_fp_wp_state_wp14: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp14
  :field sw_fp_wp_state_wp13: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp13
  :field sw_fp_wp_state_wp12: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp12
  :field sw_fp_wp_state_wp11: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp11
  :field sw_fp_wp_state_wp10: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp10
  :field sw_fp_wp_state_wp9: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp9
  :field sw_fp_wp_state_wp8: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp8
  :field sw_fp_wp_state_wp7: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp7
  :field sw_fp_wp_state_wp6: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp6
  :field sw_fp_wp_state_wp5: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp5
  :field sw_fp_wp_state_wp4: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp4
  :field sw_fp_wp_state_wp3: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp3
  :field sw_fp_wp_state_wp2: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp2
  :field sw_fp_wp_state_wp1: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp1
  :field sw_fp_wp_state_wp0: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.sw_fp_wp_state_wp0
  :field padding3: ax25_frame.payload.ax25_info.ccsds_space_packet.data_section.user_data_field.sprite_sw_stat_t.padding3

seq:
  - id: ax25_frame
    type: ax25_frame
    doc-ref: 'https://www.tapr.org/pub_ax25.html'
types:
  ax25_frame:
    seq:
      - id: ax25_header
        type: ax25_header
      - id: payload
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
      - id: ctl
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
          any-of:
            - '"SPRITE"'
            - '"LASP  "'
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
        type: ax25_info_data
        size-eos: true
  ui_frame:
    seq:
      - id: pid
        type: u1
      - id: ax25_info
        type: ax25_info_data
        size-eos: true
  ax25_info_data:
    seq:
      - id: ccsds_space_packet
        type: ccsds_space_packet_t
  ccsds_space_packet_t:
    seq:
      - id: packet_primary_header
        type: packet_primary_header_t
        size: 6
      - id: data_section
        type: data_section_t
  packet_primary_header_t:
    seq:
      - id: ccsds_version
        type: b3
      - id: packet_type
        type: b1
      - id: secondary_header_flag
        type: b1
      - id: is_stored_data
        type: b1
      - id: application_process_id
        type: b10
      - id: grouping_flag
        type: b2
      - id: sequence_count
        type: b14
      - id: packet_length
        type: u2
  data_section_t:
    seq:
      - id: secondary_header
        type: secondary_header_t
        size: 6
        if: _parent.packet_primary_header.secondary_header_flag
      - id: user_data_field
        type:
          switch-on: _parent.packet_primary_header.application_process_id
          cases:
            0x01: sprite_beacon_t
  secondary_header_t:
    doc: |
      The Secondary Header is a feature of the Space Packet which allows
      additional types of information that may be useful to the user
      application (e.g., a time code) to be included.
      See: 4.1.3.2 in CCSDS 133.0-B-1
    seq:
      - id: time_stamp_seconds
        type: u4
      - id: sub_seconds
        type: u1
      - id: padding
        type: u1
  sprite_sw_stat_t:
    seq:
      - id: sw_cmd_recv_cnt
        type: u2
        doc: |
          Number of received commands
      - id: sw_cmd_fmt_cnt
        type: u2
        doc: |
          Number of bad format commands
      - id: sw_cmd_rjct_cnt
        type: u2
        doc: |
          Number of rejected commands
      - id: sw_cmd_succ_cnt
        type: u2
        doc: |
          Number of successful commands
      - id: padding1
        type: u2
        doc: |
          padding
      - id: padding2
        type: u2
        doc: |
          padding
      - id: sw_cmd_fail_code
        type: u1
        doc: |
          Command failure code
          Enumeration values: 0/SUCCESS 1/MODE 2/ARM 3/SOURCE 4/OPCODE 5/METHOD 6/LENGTH 7/RANGE 8/CHECKSUM 9/PKT_TYPE
      - id: sw_cmd_xsum_state
        type: u1
        doc: |
          Checksum checking state
          Enumeration values: 0/DIS 1/ENA
      - id: reusable_spare_1
        type: b1
      - id: reusable_spare_2
        type: b1
      - id: reusable_spare_3
        type: b1
      - id: reusable_spare_4
        type: b1
      - id: reusable_spare_5
        type: b1
      - id: sw_cmd_arm_state_uhf
        type: b1
        doc: |
          Command arm state uhf
          Enumeration values: 0/OFF 1/ARMED
      - id: sw_cmd_arm_state_seq
        type: b1
        doc: |
          Command arm state seq
          Enumeration values: 0/OFF 1/ARMED
      - id: sw_cmd_arm_state_dbg
        type: b1
        doc: |
          Command arm state dbg
          Enumeration values: 0/OFF 1/ARMED
      - id: sw_eps_pwr_state_htr2
        type: b1
        doc: |
          Power States htr2
          Enumeration values: 0/OFF 1/ON
      - id: sw_eps_pwr_state_hvps
        type: b1
        doc: |
          Power States hvps
          Enumeration values: 0/OFF 1/ON
      - id: sw_eps_pwr_state_relay
        type: b1
        doc: |
          Power States relay
          Enumeration values: 0/OFF 1/ON
      - id: sw_eps_pwr_state_det
        type: b1
        doc: |
          Power States det
          Enumeration values: 0/OFF 1/ON
      - id: sw_eps_pwr_state_deploy
        type: b1
        doc: |
          Power States deploy
          Enumeration values: 0/OFF 1/ON
      - id: sw_eps_pwr_state_sband
        type: b1
        doc: |
          Power States sband
          Enumeration values: 0/OFF 1/ON
      - id: sw_eps_pwr_state_uhf
        type: b1
        doc: |
          Power States uhf
          Enumeration values: 0/OFF 1/ON
      - id: sw_eps_pwr_state_adcs
        type: b1
        doc: |
          Power States adcs
          Enumeration values: 0/OFF 1/ON
      - id: sw_time_since_rx
        type: u4
        doc: |
          Time since last packet received
      - id: sw_bat_alive_state
        type: u1
        doc: |
          Battery State
          Enumeration values: 0/DEAD 1/ALIVE
      - id: sw_mode_clt_cnt
        type: u1
        doc: |
          CLT Count
      - id: sw_mode_system_mode
        type: u1
        doc: |
          System mode
          Enumeration values: 0/PHOENIX 1/SAFE 2/NOMINAL
      - id: sw_sband_sync_state
        type: u1
        doc: |
          SBAND Sync State
          Enumeration values: 0/DIS 1/ENA
      - id: sw_sband_timeout
        type: u4
        doc: |
          SBAND Sync Timeout Count
      - id: reusable_spare_8
        type: u1
      - id: sw_uhf_alive
        type: u1
        doc: |
          Indicates good communication with UHF
      - id: sw_uhf_temp
        type: s1
        doc: |
          UHF Temperature
      - id: reusable_spare_9
        type: u1
      - id: sw_seq_state_auto
        type: u1
        doc: |
          State of the engines auto
          Enumeration values: 0/IDLE 1/ACTIVE 2/SUSPEND 3/PAUSE 4/STALE
      - id: sw_seq_state_op1
        type: u1
        doc: |
          State of the engines op1
          Enumeration values: 0/IDLE 1/ACTIVE 2/SUSPEND 3/PAUSE 4/STALE
      - id: sw_seq_state_op2
        type: u1
        doc: |
          State of the engines op2
          Enumeration values: 0/IDLE 1/ACTIVE 2/SUSPEND 3/PAUSE 4/STALE
      - id: sw_seq_state_op3
        type: u1
        doc: |
          State of the engines op3
          Enumeration values: 0/IDLE 1/ACTIVE 2/SUSPEND 3/PAUSE 4/STALE
      - id: sw_seq_stop_code_auto
        type: u1
        doc: |
          Reason for last termination auto
          Enumeration values: 0/NOMINAL 1/CMD 2/INIT 3/REJECT 4/STALE 5/BAD_INT 6/INT_FAIL
      - id: sw_seq_stop_code_op1
        type: u1
        doc: |
          Reason for last termination op1
          Enumeration values: 0/NOMINAL 1/CMD 2/INIT 3/REJECT 4/STALE 5/BAD_INT 6/INT_FAIL
      - id: sw_seq_stop_code_op2
        type: u1
        doc: |
          Reason for last termination op2
          Enumeration values: 0/NOMINAL 1/CMD 2/INIT 3/REJECT 4/STALE 5/BAD_INT 6/INT_FAIL
      - id: sw_seq_stop_code_op3
        type: u1
        doc: |
          Reason for last termination op3
          Enumeration values: 0/NOMINAL 1/CMD 2/INIT 3/REJECT 4/STALE 5/BAD_INT 6/INT_FAIL
      - id: sw_seq_exec_buf_auto
        type: u2
        doc: |
          Buffer ID of Top level sequence auto
          Enumeration values: 0/RAM_SMALL0 1/RAM_SMALL1 2/RAM_SMALL2 3/RAM_SMALL3 4/RAM_SMALL4 5/RAM_SMALL5 6/RAM_MED0 7/RAM_MED1 8/RAM_MED2 9/RAM_MED3 10/RAM_LARGE0 11/RAM_LARGE1 12/NVM_SMALL0 13/NVM_SMALL1 14/NVM_SMALL2 15/NVM_SMALL3 16/NVM_SMALL4 17/NVM_SMALL5 18/NVM_SMALL6 19/NVM_SMALL7 20/NVM_SMALL8 21/NVM_SMALL9 22/NVM_SMALL10 23/NVM_SMALL11 24/NVM_SMALL12 25/NVM_SMALL13 26/NVM_SMALL14 27/NVM_SMALL15 28/NVM_SMALL16 29/NVM_SMALL17 30/NVM_SMALL18 31/NVM_SMALL19 32/NVM_SMALL20 33/NVM_SMALL21 34/NVM_SMALL22 35/NVM_SMALL23 36/NVM_SMALL24 37/NVM_SMALL25 38/NVM_SMALL26 39/NVM_SMALL27 40/NVM_SMALL28 41/NVM_SMALL29 42/NVM_SMALL30 43/NVM_SMALL31 44/NVM_SMALL32 45/NVM_SMALL33 46/NVM_SMALL34 47/NVM_SMALL35 48/NVM_SMALL36 49/NVM_SMALL37 50/NVM_SMALL38 51/NVM_SMALL39 52/NVM_SMALL40 53/NVM_SMALL41 54/NVM_SMALL42 55/NVM_SMALL43 56/NVM_SMALL44 57/NVM_SMALL45 58/NVM_SMALL46 59/NVM_SMALL47 60/NVM_SMALL48 61/NVM_SMALL49 62/NVM_SMALL50 63/NVM_SMALL51 64/NVM_SMALL52 65/NVM_SMALL53 66/NVM_SMALL54 67/NVM_SMALL55 68/NVM_SMALL56 69/NVM_SMALL57 70/NVM_SMALL58 71/NVM_SMALL59 72/NVM_SMALL60 73/NVM_SMALL61 74/NVM_SMALL62 75/NVM_SMALL63 76/NVM_SMALL64 77/NVM_SMALL65 78/NVM_SMALL66 79/NVM_SMALL67 80/NVM_SMALL68 81/NVM_SMALL69 82/NVM_SMALL70 83/NVM_SMALL71 84/NVM_SMALL72 85/NVM_SMALL73 86/NVM_SMALL74 87/NVM_SMALL75 88/NVM_SMALL76 89/NVM_SMALL77 90/NVM_SMALL78 91/NVM_SMALL79 92/NVM_LARGE0 93/NVM_LARGE1 94/HOLDING0
      - id: sw_seq_exec_buf_op1
        type: u2
        doc: |
          Buffer ID of Top level sequence op1
          Enumeration values: 0/RAM_SMALL0 1/RAM_SMALL1 2/RAM_SMALL2 3/RAM_SMALL3 4/RAM_SMALL4 5/RAM_SMALL5 6/RAM_MED0 7/RAM_MED1 8/RAM_MED2 9/RAM_MED3 10/RAM_LARGE0 11/RAM_LARGE1 12/NVM_SMALL0 13/NVM_SMALL1 14/NVM_SMALL2 15/NVM_SMALL3 16/NVM_SMALL4 17/NVM_SMALL5 18/NVM_SMALL6 19/NVM_SMALL7 20/NVM_SMALL8 21/NVM_SMALL9 22/NVM_SMALL10 23/NVM_SMALL11 24/NVM_SMALL12 25/NVM_SMALL13 26/NVM_SMALL14 27/NVM_SMALL15 28/NVM_SMALL16 29/NVM_SMALL17 30/NVM_SMALL18 31/NVM_SMALL19 32/NVM_SMALL20 33/NVM_SMALL21 34/NVM_SMALL22 35/NVM_SMALL23 36/NVM_SMALL24 37/NVM_SMALL25 38/NVM_SMALL26 39/NVM_SMALL27 40/NVM_SMALL28 41/NVM_SMALL29 42/NVM_SMALL30 43/NVM_SMALL31 44/NVM_SMALL32 45/NVM_SMALL33 46/NVM_SMALL34 47/NVM_SMALL35 48/NVM_SMALL36 49/NVM_SMALL37 50/NVM_SMALL38 51/NVM_SMALL39 52/NVM_SMALL40 53/NVM_SMALL41 54/NVM_SMALL42 55/NVM_SMALL43 56/NVM_SMALL44 57/NVM_SMALL45 58/NVM_SMALL46 59/NVM_SMALL47 60/NVM_SMALL48 61/NVM_SMALL49 62/NVM_SMALL50 63/NVM_SMALL51 64/NVM_SMALL52 65/NVM_SMALL53 66/NVM_SMALL54 67/NVM_SMALL55 68/NVM_SMALL56 69/NVM_SMALL57 70/NVM_SMALL58 71/NVM_SMALL59 72/NVM_SMALL60 73/NVM_SMALL61 74/NVM_SMALL62 75/NVM_SMALL63 76/NVM_SMALL64 77/NVM_SMALL65 78/NVM_SMALL66 79/NVM_SMALL67 80/NVM_SMALL68 81/NVM_SMALL69 82/NVM_SMALL70 83/NVM_SMALL71 84/NVM_SMALL72 85/NVM_SMALL73 86/NVM_SMALL74 87/NVM_SMALL75 88/NVM_SMALL76 89/NVM_SMALL77 90/NVM_SMALL78 91/NVM_SMALL79 92/NVM_LARGE0 93/NVM_LARGE1 94/HOLDING0
      - id: sw_seq_exec_buf_op2
        type: u2
        doc: |
          Buffer ID of Top level sequence op2
          Enumeration values: 0/RAM_SMALL0 1/RAM_SMALL1 2/RAM_SMALL2 3/RAM_SMALL3 4/RAM_SMALL4 5/RAM_SMALL5 6/RAM_MED0 7/RAM_MED1 8/RAM_MED2 9/RAM_MED3 10/RAM_LARGE0 11/RAM_LARGE1 12/NVM_SMALL0 13/NVM_SMALL1 14/NVM_SMALL2 15/NVM_SMALL3 16/NVM_SMALL4 17/NVM_SMALL5 18/NVM_SMALL6 19/NVM_SMALL7 20/NVM_SMALL8 21/NVM_SMALL9 22/NVM_SMALL10 23/NVM_SMALL11 24/NVM_SMALL12 25/NVM_SMALL13 26/NVM_SMALL14 27/NVM_SMALL15 28/NVM_SMALL16 29/NVM_SMALL17 30/NVM_SMALL18 31/NVM_SMALL19 32/NVM_SMALL20 33/NVM_SMALL21 34/NVM_SMALL22 35/NVM_SMALL23 36/NVM_SMALL24 37/NVM_SMALL25 38/NVM_SMALL26 39/NVM_SMALL27 40/NVM_SMALL28 41/NVM_SMALL29 42/NVM_SMALL30 43/NVM_SMALL31 44/NVM_SMALL32 45/NVM_SMALL33 46/NVM_SMALL34 47/NVM_SMALL35 48/NVM_SMALL36 49/NVM_SMALL37 50/NVM_SMALL38 51/NVM_SMALL39 52/NVM_SMALL40 53/NVM_SMALL41 54/NVM_SMALL42 55/NVM_SMALL43 56/NVM_SMALL44 57/NVM_SMALL45 58/NVM_SMALL46 59/NVM_SMALL47 60/NVM_SMALL48 61/NVM_SMALL49 62/NVM_SMALL50 63/NVM_SMALL51 64/NVM_SMALL52 65/NVM_SMALL53 66/NVM_SMALL54 67/NVM_SMALL55 68/NVM_SMALL56 69/NVM_SMALL57 70/NVM_SMALL58 71/NVM_SMALL59 72/NVM_SMALL60 73/NVM_SMALL61 74/NVM_SMALL62 75/NVM_SMALL63 76/NVM_SMALL64 77/NVM_SMALL65 78/NVM_SMALL66 79/NVM_SMALL67 80/NVM_SMALL68 81/NVM_SMALL69 82/NVM_SMALL70 83/NVM_SMALL71 84/NVM_SMALL72 85/NVM_SMALL73 86/NVM_SMALL74 87/NVM_SMALL75 88/NVM_SMALL76 89/NVM_SMALL77 90/NVM_SMALL78 91/NVM_SMALL79 92/NVM_LARGE0 93/NVM_LARGE1 94/HOLDING0
      - id: sw_seq_exec_buf_op3
        type: u2
        doc: |
          Buffer ID of Top level sequence op3
          Enumeration values: 0/RAM_SMALL0 1/RAM_SMALL1 2/RAM_SMALL2 3/RAM_SMALL3 4/RAM_SMALL4 5/RAM_SMALL5 6/RAM_MED0 7/RAM_MED1 8/RAM_MED2 9/RAM_MED3 10/RAM_LARGE0 11/RAM_LARGE1 12/NVM_SMALL0 13/NVM_SMALL1 14/NVM_SMALL2 15/NVM_SMALL3 16/NVM_SMALL4 17/NVM_SMALL5 18/NVM_SMALL6 19/NVM_SMALL7 20/NVM_SMALL8 21/NVM_SMALL9 22/NVM_SMALL10 23/NVM_SMALL11 24/NVM_SMALL12 25/NVM_SMALL13 26/NVM_SMALL14 27/NVM_SMALL15 28/NVM_SMALL16 29/NVM_SMALL17 30/NVM_SMALL18 31/NVM_SMALL19 32/NVM_SMALL20 33/NVM_SMALL21 34/NVM_SMALL22 35/NVM_SMALL23 36/NVM_SMALL24 37/NVM_SMALL25 38/NVM_SMALL26 39/NVM_SMALL27 40/NVM_SMALL28 41/NVM_SMALL29 42/NVM_SMALL30 43/NVM_SMALL31 44/NVM_SMALL32 45/NVM_SMALL33 46/NVM_SMALL34 47/NVM_SMALL35 48/NVM_SMALL36 49/NVM_SMALL37 50/NVM_SMALL38 51/NVM_SMALL39 52/NVM_SMALL40 53/NVM_SMALL41 54/NVM_SMALL42 55/NVM_SMALL43 56/NVM_SMALL44 57/NVM_SMALL45 58/NVM_SMALL46 59/NVM_SMALL47 60/NVM_SMALL48 61/NVM_SMALL49 62/NVM_SMALL50 63/NVM_SMALL51 64/NVM_SMALL52 65/NVM_SMALL53 66/NVM_SMALL54 67/NVM_SMALL55 68/NVM_SMALL56 69/NVM_SMALL57 70/NVM_SMALL58 71/NVM_SMALL59 72/NVM_SMALL60 73/NVM_SMALL61 74/NVM_SMALL62 75/NVM_SMALL63 76/NVM_SMALL64 77/NVM_SMALL65 78/NVM_SMALL66 79/NVM_SMALL67 80/NVM_SMALL68 81/NVM_SMALL69 82/NVM_SMALL70 83/NVM_SMALL71 84/NVM_SMALL72 85/NVM_SMALL73 86/NVM_SMALL74 87/NVM_SMALL75 88/NVM_SMALL76 89/NVM_SMALL77 90/NVM_SMALL78 91/NVM_SMALL79 92/NVM_LARGE0 93/NVM_LARGE1 94/HOLDING0
      - id: sw_store_partition_write_misc
        type: u4
        doc: |
          Partition write address
      - id: sw_store_partition_read_misc
        type: u4
        doc: |
          Partition read address
      - id: sw_store_partition_write_adcs
        type: u4
        doc: |
          Partition write address
      - id: sw_store_partition_read_adcs
        type: u4
        doc: |
          Partition read address
      - id: sw_store_partition_write_beacon
        type: u4
        doc: |
          Partition write address
      - id: sw_store_partition_read_beacon
        type: u4
        doc: |
          Partition read address
      - id: sw_store_partition_write_log
        type: u4
        doc: |
          Partition write address
      - id: sw_store_partition_read_log
        type: u4
        doc: |
          Partition read address
      - id: sw_store_partition_write_sci
        type: u4
        doc: |
          Partition write address
      - id: sw_store_partition_read_sci
        type: u4
        doc: |
          Partition read address
      - id: sw_fp_resp_cnt
        type: u2
        doc: |
          FP Response Count
      - id: sw_ana_bus_v
        type: u2
        doc: |
          Bus Voltage
      - id: sw_ana_3p3_v
        type: u2
        doc: |
          3p3 Voltage
      - id: sw_ana_2p5_v
        type: u2
        doc: |
          2p5 Voltage
      - id: sw_ana_1p8_v
        type: u2
        doc: |
          1p8 Voltage
      - id: sw_ana_1p0_v
        type: u2
        doc: |
          1p0 Voltage
      - id: sw_ana_3p3_i
        type: u2
        doc: |
          3p3 Current
      - id: sw_ana_1p8_i
        type: u2
        doc: |
          1p8 Current
      - id: sw_ana_1p0_i
        type: u2
        doc: |
          1p0 Current
      - id: sw_ana_cdh_temp
        type: u2
        doc: |
          CDH Temperature
      - id: sw_ana_cdh_3p3_ref
        type: u2
        doc: |
          CDH 3.3 RefV
      - id: sw_ana_sa12_v
        type: u2
        doc: |
          Solar Array 1 Voltage
      - id: sw_ana_sa12_i
        type: u2
        doc: |
          Solar Array 1 Current
      - id: sw_ana_sa34_v
        type: u2
        doc: |
          Solar Array 2 Voltage
      - id: sw_ana_sa34_i
        type: u2
        doc: |
          Solar Array 2 Current
      - id: sw_ana_bat1_v
        type: u2
        doc: |
          Battery 1 Voltage
      - id: sw_ana_bat2_v
        type: u2
        doc: |
          Battery 2 Voltage
      - id: sw_ana_eps_temp
        type: u2
        doc: |
          EPS Board Temperature
      - id: sw_ana_eps_3p3_ref
        type: u2
        doc: |
          EPS Board 3.3V Ref
      - id: sw_ana_eps_bus_v
        type: u2
        doc: |
          EPS Bus Voltage
      - id: sw_ana_eps_bus_i
        type: u2
        doc: |
          EPS Bus Current
      - id: sw_ana_xact_v
        type: u2
        doc: |
          XACT Voltage
      - id: sw_ana_xact_i
        type: u2
        doc: |
          XACT Current
      - id: sw_ana_uhf_v
        type: u2
        doc: |
          UHF Voltage
      - id: sw_ana_uhf_i
        type: u2
        doc: |
          UHF Current
      - id: sw_ana_sband_v
        type: u2
        doc: |
          SBAND Voltage
      - id: sw_ana_sband_i
        type: u2
        doc: |
          SBAND Current
      - id: sw_ana_inst_v
        type: u2
        doc: |
          Payload Voltage
      - id: sw_ana_inst_i
        type: u2
        doc: |
          Payload Current
      - id: sw_ana_ifb_v
        type: u2
        doc: |
          Interface Board Voltage
      - id: sw_ana_ifb_i
        type: u2
        doc: |
          Interface Board Current
      - id: sw_ana_ifb_temp
        type: u2
        doc: |
          Interface Board Temperature
      - id: sw_adcs_alive
        type: u1
        doc: |
          Alive state of communication
          Enumeration values: 0/OFF 1/DEAD 2/ALIVE
      - id: sw_adcs_ecl
        type: u1
        doc: |
          State of eclipse
          Enumeration values: 0/DAY 1/ECL
      - id: sw_adcs_att_valid
        type: b1
        doc: |
          Attitude Valid
          Enumeration values: 0/NO 1/YES
      - id: sw_adcs_ref_valid
        type: b1
        doc: |
          Refs Valid
          Enumeration values: 0/NO 1/YES
      - id: sw_adcs_time_valid
        type: b1
        doc: |
          Time Valid
          Enumeration values: 0/NO 1/YES
      - id: sw_adcs_mode
        type: b1
        doc: |
          ADCS Mode
          Enumeration values: 0/SUN_POINT 1/FINE_REF_POINT
      - id: sw_adcs_recommend_sun_point
        type: b1
        doc: |
          Recommend Sun Point
          Enumeration values: 0/NO 1/YES
      - id: sw_adcs_sun_point_state
        type: b3
        doc: |
          Sun Point State
          Enumeration values: 0/NA 2/SEARCH_INIT 3/SEARCHING 4/WAITING 5/CONVERGING 6/ON_SUN 7/NOT_ACTIVE
      - id: sw_fp_task_state
        type: u1
        doc: |
          Task State
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_adcs_ana_voltage_2p5
        type: u1
        doc: |
          Voltage_2p5
      - id: sw_adcs_ana_voltage_1p8
        type: u1
        doc: |
          Voltage_1p8
      - id: sw_adcs_ana_voltage_1p0
        type: u1
        doc: |
          Voltage_1p0
      - id: sw_adcs_ana_det_temp
        type: s1
        doc: |
          Tracker Detector temperature
      - id: sw_adcs_ana_motor1_temp
        type: s2
        doc: |
          Wheel 1 Temp
      - id: sw_adcs_ana_motor2_temp
        type: s2
        doc: |
          Wheel 2 Temp
      - id: sw_adcs_ana_motor3_temp
        type: s2
        doc: |
          Wheel 3 Temp
      - id: sw_adcs_ana_motor4_temp
        type: s2
        doc: |
          Wheel 4 Temp
      - id: sw_adcs_ana_digital_bus_v
        type: s2
        doc: |
          Digital Bus Voltage
      - id: sw_adcs_cmd_acpt
        type: u1
        doc: |
          ADCS Command Accept Count
      - id: sw_adcs_cmd_fail
        type: u1
        doc: |
          ADCS Command Reject Count
      - id: sw_adcs_time
        type: s4
        doc: |
          ADCS GPS Time
      - id: sw_adcs_sun_vec1
        type: s2
        doc: |
          ADCS Sun Vector 1
      - id: sw_adcs_sun_vec2
        type: s2
        doc: |
          ADCS Sun Vector 2
      - id: sw_adcs_sun_vec3
        type: s2
        doc: |
          ADCS Sun Vector 3
      - id: sw_adcs_wheel_sp1
        type: s2
        doc: |
          ADCS Wheel Speed 1
      - id: sw_adcs_wheel_sp2
        type: s2
        doc: |
          ADCS Wheel Speed 2
      - id: sw_adcs_wheel_sp3
        type: s2
        doc: |
          ADCS Wheel Speed 3
      - id: sw_adcs_body_rt1
        type: s4
        doc: |
          ADCS Body Frame Rate 1
          Conversion for [rad/s]: c0=0.000000e+00 c1=5.000000e-09
          Conversion for [rpm]: c0=0.0   c1=4.77464829275686e-08
          Conversion for [deg/s]: c0=0.0   c1=2.864788975654116e-07
      - id: sw_adcs_body_rt2
        type: s4
        doc: |
          ADCS Body Frame Rate 2
          Conversion for [rad/s]: c0=0.000000e+00 c1=5.000000e-09
          Conversion for [rpm]: c0=0.0   c1=4.77464829275686e-08
          Conversion for [deg/s]: c0=0.0   c1=2.864788975654116e-07
      - id: sw_adcs_body_rt3
        type: s4
        doc: |
          ADCS Body Frame Rate 3
          Conversion for [rad/s]: c0=0.000000e+00 c1=5.000000e-09
          Conversion for [rpm]: c0=0.0   c1=4.77464829275686e-08
          Conversion for [deg/s]: c0=0.0   c1=2.864788975654116e-07
      - id: sw_adcs_body_quat1
        type: s4
        doc: |
          ADCS Body Quat 1
      - id: sw_adcs_body_quat2
        type: s4
        doc: |
          ADCS Body Quat 2
      - id: sw_adcs_body_quat3
        type: s4
        doc: |
          ADCS Body Quat 3
      - id: sw_adcs_body_quat4
        type: s4
        doc: |
          ADCS Body Quat 4
      - id: sw_spare_0
        type: u4
        doc: |
          Spare Telemetry
      - id: sw_spare_1
        type: u4
        doc: |
          Spare Telemetry
      - id: sw_fp_passive_count
        type: u2
        doc: |
          Passive Count
      - id: sw_fp_err_count
        type: u2
        doc: |
          Error Count
      - id: sw_fp_wp_state_wp31
        type: b2
        doc: |
          WP State wp31
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp30
        type: b2
        doc: |
          WP State wp30
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp29
        type: b2
        doc: |
          WP State wp29
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp28
        type: b2
        doc: |
          WP State wp28
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp27
        type: b2
        doc: |
          WP State wp27
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp26
        type: b2
        doc: |
          WP State wp26
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp25
        type: b2
        doc: |
          WP State wp25
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp24
        type: b2
        doc: |
          WP State wp24
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp23
        type: b2
        doc: |
          WP State wp23
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp22
        type: b2
        doc: |
          WP State wp22
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp21
        type: b2
        doc: |
          WP State wp21
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp20
        type: b2
        doc: |
          WP State wp20
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp19
        type: b2
        doc: |
          WP State wp19 (SBD ON 15MIN -> SBD OFF)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp18
        type: b2
        doc: |
          WP State wp18 (SBD OV -> SBD OFF)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp17
        type: b2
        doc: |
          WP State wp17 (3.3V OV -> CDH RESET)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp16
        type: b2
        doc: |
          WP State wp16 (UHF OV -> UHF RESET)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp15
        type: b2
        doc: |
          WP State wp15 (1.0V OC -> CDH RESET)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp14
        type: b2
        doc: |
          WP State wp14 (1.8V OC -> CDH RESET)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp13
        type: b2
        doc: |
          WP State wp13 (3.3V OC -> CDH RESET)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp12
        type: b2
        doc: |
          WP State wp12 (HVPS T OOL (45C 5s) -> HVPS RAMP DAC + FIXED OFF THEN HVPS OFF)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp11
        type: b2
        doc: |
          WP State wp11 (HVPS HIGH COUNTS -> HVPS STANDBY)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp10
        type: b2
        doc: |
          WP State wp10 (HVPS 12V OC -> HVPS OFF)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp9
        type: b2
        doc: |
          WP State wp9 (DET n6V OC -> DET OFF)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp8
        type: b2
        doc: |
          WP State wp8 (DET p6V OC -> DET OFF)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp7
        type: b2
        doc: |
          WP State wp7 (DET 3.3V OC -> DET OFF)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp6
        type: b2
        doc: |
          WP State wp6 (HVPS OV -> HVPS OFF)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp5
        type: b2
        doc: |
          WP State wp5 (HVPS OC -> HVPS OFF)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp4
        type: b2
        doc: |
          WP State wp4 (SBD OC -> SBD OFF)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp3
        type: b2
        doc: |
          WP State wp3 (UHF OC -> UHF RESET)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp2
        type: b2
        doc: |
          WP State wp2 (XACT SUN_POINT -> CDH SAFE)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp1
        type: b2
        doc: |
          WP State wp1 (XACT OC -> XACT RESET)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: sw_fp_wp_state_wp0
        type: b2
        doc: |
          WP State wp0 (BUS OC -> CDH RESET)
          Enumeration values: 0/DIS 1/PASSIVE 2/ENA
      - id: padding3
        type: u4
        doc: |
          Packet padding
  sprite_beacon_t:
    seq:
      - id: sprite_sw_stat_t
        type: sprite_sw_stat_t
