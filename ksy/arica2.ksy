---
meta:
  id: arica2
  title: ARICA-2 CW + message decoder
  endian: be
doc-ref: "https://sakamotolab.phys.aoyama.ac.jp/research/future_space/ARICA-2_en/cw_beacon"
# 2026-05-06, DL7NDR
doc: |
  :field command_id: id1.id2.command_id
  :field setup_mode_completed: id1.id2.setup_mode_completed
  :field antenna_deployed: id1.id2.antenna_deployed
  :field spresense1_subcore_status_sub1: id1.id2.spresense1_subcore_status_sub1
  :field spresense1_subcore_status_sub2: id1.id2.spresense1_subcore_status_sub2
  :field spresense1_subcore_status_sub3: id1.id2.spresense1_subcore_status_sub3
  :field spresense1_subcore_status_sub4: id1.id2.spresense1_subcore_status_sub4
  :field spresense1_subcore_status_sub5: id1.id2.spresense1_subcore_status_sub5
  :field spresense2_subcore_status_sub1: id1.id2.spresense2_subcore_status_sub1
  :field spresense2_subcore_status_sub2: id1.id2.spresense2_subcore_status_sub2
  :field spresense2_subcore_status_sub3: id1.id2.spresense2_subcore_status_sub3
  :field spresense2_subcore_status_sub5: id1.id2.spresense2_subcore_status_sub5
  :field device_error_eps: id1.id2.device_error_eps
  :field device_error_sbd: id1.id2.device_error_sbd
  :field device_error_stx3: id1.id2.device_error_stx3
  :field device_error_uhf: id1.id2.device_error_uhf
  :field device_error_spr2: id1.id2.device_error_spr2
  :field ir_sensor_1_sleep_mode: id1.id2.ir_sensor_1_sleep_mode
  :field ir_sensor_2_power_on: id1.id2.ir_sensor_2_power_on
  :field adc_possible: id1.id2.adc_possible
  :field motor_driver_power_on: id1.id2.motor_driver_power_on
  :field imu_power_on: id1.id2.imu_power_on
  :field count_of_mode_change_to_power_saving_mode: id1.id2.count_of_mode_change_to_power_saving_mode
  :field reboot_count_of_spresense_1: id1.id2.reboot_count_of_spresense_1
  :field reboot_count_of_spresense_2: id1.id2.reboot_count_of_spresense_2
  :field communication_to_another_spresense: id1.id2.communication_to_another_spresense
  :field angular_velocity_x: id1.id2.angular_velocity_x
  :field angular_velocity_y: id1.id2.angular_velocity_y
  :field angular_velocity_z: id1.id2.angular_velocity_z
  :field ir_sensor_2_checks_the_earth: id1.id2.ir_sensor_2_checks_the_earth
  :field ir_sensor_1_checks_the_earth: id1.id2.ir_sensor_1_checks_the_earth
  :field count_of_attitude_control: id1.id2.count_of_attitude_control
  :field mode_spresense_1: id1.id2.mode_spresense_1
  :field mode_spresense_2: id1.id2.mode_spresense_2
  :field beacon_type: id1.id2.beacon_type

  :field thumbnail_preparation: id1.id2.thumbnail_preparation
  :field jpeg_image_preparation: id1.id2.jpeg_image_preparation
  :field gps_update: id1.id2.gps_update
  :field latitude_deg_only: id1.id2.latitude_deg_only
  :field longitude_deg_only: id1.id2.longitude_deg_only
  :field altitude_km: id1.id2.altitude_km
  :field gps_time: id1.id2.gps_time
  :field beacon_type: id1.id2.beacon_type

  :field battery_daughter_board_1_temp: id1.id2.battery_daughter_board_1_temp
  :field battery_heater: id1.id2.battery_heater
  :field power_flow_status: id1.id2.power_flow_status
  :field pdm_status_icm20948_2: id1.id2.pdm_status_icm20948_2
  :field pdm_status_icm20948_1: id1.id2.pdm_status_icm20948_1
  :field pdm_status_stx3: id1.id2.pdm_status_stx3
  :field pdm_status_spresense2: id1.id2.pdm_status_spresense2
  :field pdm_status_spresense1: id1.id2.pdm_status_spresense1
  :field pdm_status_gamma_ray_detector: id1.id2.pdm_status_gamma_ray_detector
  :field pdm_status_sbd: id1.id2.pdm_status_sbd
  :field pdm_status_nchrome_wire_cutter: id1.id2.pdm_status_nchrome_wire_cutter
  :field last_command_id_sbd: id1.id2.last_command_id_sbd
  :field uhf_communication_device_temp: id1.id2.uhf_communication_device_temp
  :field count_of_uplink_uhf: id1.id2.count_of_uplink_uhf
  :field voltage_of_received_radio: id1.id2.voltage_of_received_radio
  :field battery_voltage: id1.id2.battery_voltage
  :field beacon_type: id1.id2.beacon_type

  :field dest_callsign: id1.id2.ax25_frame.ax25_header.dest_callsign_raw.callsign_ror.callsign
  :field src_callsign: id1.id2.ax25_frame.ax25_header.src_callsign_raw.callsign_ror.callsign
  :field message: id1.id2.ax25_frame.ax25_info.message


  :field no_form_command_id: id1.id2.no_form_command_id
  :field no_form_setup_mode_completed: id1.id2.no_form_setup_mode_completed
  :field no_form_antenna_deployed: id1.id2.no_form_antenna_deployed
  :field no_form_spresense1_subcore_status_sub1: id1.id2.no_form_spresense1_subcore_status_sub1
  :field no_form_spresense1_subcore_status_sub2: id1.id2.no_form_spresense1_subcore_status_sub2
  :field no_form_spresense1_subcore_status_sub3: id1.id2.no_form_spresense1_subcore_status_sub3
  :field no_form_spresense1_subcore_status_sub4: id1.id2.no_form_spresense1_subcore_status_sub4
  :field no_form_spresense1_subcore_status_sub5: id1.id2.no_form_spresense1_subcore_status_sub5
  :field no_form_spresense2_subcore_status_sub1: id1.id2.no_form_spresense2_subcore_status_sub1
  :field no_form_spresense2_subcore_status_sub2: id1.id2.no_form_spresense2_subcore_status_sub2
  :field no_form_spresense2_subcore_status_sub3: id1.id2.no_form_spresense2_subcore_status_sub3
  :field no_form_spresense2_subcore_status_sub5: id1.id2.no_form_spresense2_subcore_status_sub5
  :field no_form_device_error_eps: id1.id2.no_form_device_error_eps
  :field no_form_device_error_sbd: id1.id2.no_form_device_error_sbd
  :field no_form_device_error_stx3: id1.id2.no_form_device_error_stx3
  :field no_form_device_error_uhf: id1.id2.no_form_device_error_uhf
  :field no_form_device_error_spr2: id1.id2.no_form_device_error_spr2
  :field no_form_ir_sensor_1_sleep_mode: id1.id2.no_form_ir_sensor_1_sleep_mode
  :field no_form_ir_sensor_2_power_on: id1.id2.no_form_ir_sensor_2_power_on
  :field no_form_adc_possible: id1.id2.no_form_adc_possible
  :field no_form_motor_driver_power_on: id1.id2.no_form_motor_driver_power_on
  :field no_form_imu_power_on: id1.id2.no_form_imu_power_on
  :field no_form_count_of_mode_change_to_power_saving_mode: id1.id2.no_form_count_of_mode_change_to_power_saving_mode
  :field no_form_reboot_count_of_spresense_1: id1.id2.no_form_reboot_count_of_spresense_1
  :field no_form_reboot_count_of_spresense_2: id1.id2.no_form_reboot_count_of_spresense_2
  :field no_form_communication_to_another_spresense: id1.id2.no_form_communication_to_another_spresense
  :field no_form_angular_velocity_x: id1.id2.no_form_angular_velocity_x
  :field no_form_angular_velocity_y: id1.id2.no_form_angular_velocity_y
  :field no_form_angular_velocity_z: id1.id2.no_form_angular_velocity_z
  :field no_form_ir_sensor_2_checks_the_earth: id1.id2.no_form_ir_sensor_2_checks_the_earth
  :field no_form_ir_sensor_1_checks_the_earth: id1.id2.no_form_ir_sensor_1_checks_the_earth
  :field no_form_count_of_attitude_control: id1.id2.no_form_count_of_attitude_control
  :field no_form_mode_spresense_1: id1.id2.no_form_mode_spresense_1
  :field no_form_mode_spresense_2: id1.id2.no_form_mode_spresense_2
  :field no_form_beacon_type: id1.id2.no_form_beacon_type

  :field no_form_thumbnail_preparation: id1.id2.no_form_thumbnail_preparation
  :field no_form_jpeg_image_preparation: id1.id2.no_form_jpeg_image_preparation
  :field no_form_gps_update: id1.id2.no_form_gps_update
  :field no_form_latitude_deg_only: id1.id2.no_form_latitude_deg_only
  :field no_form_longitude_deg_only: id1.id2.no_form_longitude_deg_only
  :field no_form_altitude_km: id1.id2.no_form_altitude_km
  :field no_form_gps_time: id1.id2.no_form_gps_time
  :field no_form_beacon_type: id1.id2.no_form_beacon_type

  :field no_form_battery_daughter_board_1_temp: id1.id2.no_form_battery_daughter_board_1_temp
  :field no_form_battery_heater: id1.id2.no_form_battery_heater
  :field no_form_power_flow_status: id1.id2.no_form_power_flow_status
  :field no_form_pdm_status_icm20948_2: id1.id2.no_form_pdm_status_icm20948_2
  :field no_form_pdm_status_icm20948_1: id1.id2.no_form_pdm_status_icm20948_1
  :field no_form_pdm_status_stx3: id1.id2.no_form_pdm_status_stx3
  :field no_form_pdm_status_spresense2: id1.id2.no_form_pdm_status_spresense2
  :field no_form_pdm_status_spresense1: id1.id2.no_form_pdm_status_spresense1
  :field no_form_pdm_status_gamma_ray_detector: id1.id2.no_form_pdm_status_gamma_ray_detector
  :field no_form_pdm_status_sbd: id1.id2.no_form_pdm_status_sbd
  :field no_form_pdm_status_nchrome_wire_cutter: id1.id2.no_form_pdm_status_nchrome_wire_cutter
  :field no_form_last_command_id_sbd: id1.id2.no_form_last_command_id_sbd
  :field no_form_uhf_communication_device_temp: id1.id2.no_form_uhf_communication_device_temp
  :field no_form_count_of_uplink_uhf: id1.id2.no_form_count_of_uplink_uhf
  :field no_form_voltage_of_received_radio: id1.id2.no_form_voltage_of_received_radio
  :field no_form_battery_voltage: id1.id2.no_form_battery_voltage
  :field no_form_beacon_type: id1.id2.no_form_beacon_type


seq:
  - id: id1
    type: type_t

types:
  type_t:
    seq:
      - id: id2
        type:
          switch-on: cw_beacon_length
          cases:
           0x8: cw1 # for plain beacon input use
           0x6: cw2
           0x7: cw3
           0x10: cw1_form # for use with http://db0smg.afug.uni-goettingen.de/~dl7ndr/arica2.html
           0x0e: cw2_form
           0x0f: cw3_form
           _: message

    instances:
      cw_beacon:
        type: u1
        repeat: eos
        pos: 0

      cw_beacon_length:
        value: cw_beacon.size



  cw1:
   seq:
     - id: no_form_command_id
       type: b4

     - id: no_form_setup_mode_completed
       type: b1

     - id: no_form_antenna_deployed
       type: b1

     - id: no_form_spresense1_subcore_status_sub1
       type: b1

     - id: no_form_spresense1_subcore_status_sub2
       type: b1

     - id: no_form_spresense1_subcore_status_sub3
       type: b1

     - id: no_form_spresense1_subcore_status_sub4
       type: b1

     - id: no_form_spresense1_subcore_status_sub5
       type: b1

     - id: no_form_spresense2_subcore_status_sub1
       type: b1

     - id: no_form_spresense2_subcore_status_sub2
       type: b1

     - id: no_form_spresense2_subcore_status_sub3
       type: b1

     - id: no_form_spresense2_subcore_status_sub5
       type: b1

     - id: no_form_device_error_eps
       type: b1

     - id: no_form_device_error_sbd
       type: b1

     - id: no_form_device_error_stx3
       type: b1

     - id: no_form_device_error_uhf
       type: b1

     - id: no_form_device_error_spr2
       type: b1

     - id: no_form_ir_sensor_1_sleep_mode
       type: b1

     - id: no_form_ir_sensor_2_power_on
       type: b1

     - id: no_form_adc_possible
       type: b1

     - id: no_form_motor_driver_power_on
       type: b1

     - id: no_form_imu_power_on
       type: b1

     - id: no_form_count_of_mode_change_to_power_saving_mode
       type: b4

     - id: no_form_reboot_count_of_spresense_1
       type: b3

     - id: no_form_reboot_count_of_spresense_2
       type: b3

     - id: no_form_communication_to_another_spresense
       type: b1

     - id: no_form_angular_velocity_x
       type: b5

     - id: no_form_angular_velocity_y
       type: b5

     - id: no_form_angular_velocity_z
       type: b5

     - id: no_form_ir_sensor_2_checks_the_earth
       type: b1

     - id: no_form_ir_sensor_1_checks_the_earth
       type: b1

     - id: not_used
       type: b2

     - id: no_form_count_of_attitude_control
       type: b3

     - id: no_form_mode_spresense_1
       type: b3

     - id: no_form_mode_spresense_2
       type: b3

   instances:
      no_form_beacon_type:
        value: "1"



  cw2:
   seq:
     - id: not_used
       type: b4

     - id: no_form_thumbnail_preparation
       type: b1

     - id: no_form_jpeg_image_preparation
       type: b1

     - id: no_form_gps_update
       type: b1

     - id: gps_time_hour
       type: b5
       valid:
         min: 0
         max: 23

     - id: gps_time_minute
       type: b6
       valid:
         min: 0
         max: 59

     - id: gps_time_second
       type: b6
       valid:
         min: 0
         max: 59

     - id: gps_add_info_1
       type: b1

     - id: latitude_raw
       type: b7
       valid:
         min: 0
         max: 90

     - id: gps_add_info_2
       type: b1

     - id: longitude_raw
       type: b8
       valid:
         min: 0
         max: 180

     - id: no_form_altitude_km
       type: b7

   instances:
      no_form_latitude_deg_only:
        value: latitude_raw * (2 * gps_add_info_1.to_i - 1) # negates the value, if gps_add_info_1 is 0 to show south

      no_form_longitude_deg_only:
        value: longitude_raw * (2 * gps_add_info_2.to_i - 1) # negates the value, if gps_add_info_2 is 0 to show west

      gps_time_hour_processed: #  adds "0" in front to pad the value to two digits
        value: 'gps_time_hour.to_s.length == 1 ? "0" + gps_time_hour.to_s : gps_time_hour.to_s'

      gps_time_minute_processed:
        value: 'gps_time_minute.to_s.length == 1 ? "0" + gps_time_minute.to_s : gps_time_minute.to_s'

      gps_time_second_processed:
        value: 'gps_time_second.to_s.length == 1 ? "0" + gps_time_second.to_s : gps_time_second.to_s'

      no_form_gps_time:
        value: 'gps_time_hour_processed + ":" + gps_time_minute_processed + ":" + gps_time_second_processed'

      no_form_beacon_type:
        value: "2"



  cw3:
   seq:
     - id: battery_daughter_board_1_temp_raw
       type: b9

     - id: no_form_battery_heater
       type: b1

     - id: no_form_power_flow_status
       type: b1

     - id: no_form_pdm_status_icm20948_2
       type: b1

     - id: no_form_pdm_status_icm20948_1
       type: b1

     - id: no_form_pdm_status_stx3
       type: b1

     - id: no_form_pdm_status_spresense2
       type: b1

     - id: no_form_pdm_status_spresense1
       type: b1

     - id: no_form_pdm_status_gamma_ray_detector
       type: b1

     - id: no_form_pdm_status_sbd
       type: b1

     - id: no_form_pdm_status_nchrome_wire_cutter
       type: b1

     - id: no_form_last_command_id_sbd
       type: b4

     - id: uhf_communication_device_temp_raw
       type: b9

     - id: no_form_count_of_uplink_uhf
       type: b4

     - id: voltage_of_received_radio_raw
       type: b9

     - id: not_used
       type: b3

     - id: battery_voltage_raw
       type: b8


   instances:
      no_form_battery_daughter_board_1_temp:
        value: (battery_daughter_board_1_temp_raw * 2 * 0.3976) - 238.57 + 0.3976/2 

      no_form_uhf_communication_device_temp:
        value: (1.0331-(uhf_communication_device_temp_raw * 5.04)/1023)/0.0056

      no_form_voltage_of_received_radio:
        value: voltage_of_received_radio_raw * 5.04/1023

      no_form_battery_voltage:
        value: battery_voltage_raw *0.008978 + 6.1

      no_form_beacon_type:
        value: "3"



  cw1_form:
   seq:
     - id: callsign # added by uploader form
       type: str
       size: 7
       encoding: UTF-8
       valid: '"arica-2"'

     - id: beacon_type # added by uploader form
       type: u1

     - id: command_id
       type: b4

     - id: setup_mode_completed
       type: b1

     - id: antenna_deployed
       type: b1

     - id: spresense1_subcore_status_sub1
       type: b1

     - id: spresense1_subcore_status_sub2
       type: b1

     - id: spresense1_subcore_status_sub3
       type: b1

     - id: spresense1_subcore_status_sub4
       type: b1

     - id: spresense1_subcore_status_sub5
       type: b1

     - id: spresense2_subcore_status_sub1
       type: b1

     - id: spresense2_subcore_status_sub2
       type: b1

     - id: spresense2_subcore_status_sub3
       type: b1

     - id: spresense2_subcore_status_sub5
       type: b1

     - id: device_error_eps
       type: b1

     - id: device_error_sbd
       type: b1

     - id: device_error_stx3
       type: b1

     - id: device_error_uhf
       type: b1

     - id: device_error_spr2
       type: b1

     - id: ir_sensor_1_sleep_mode
       type: b1

     - id: ir_sensor_2_power_on
       type: b1

     - id: adc_possible
       type: b1

     - id: motor_driver_power_on
       type: b1

     - id: imu_power_on
       type: b1

     - id: count_of_mode_change_to_power_saving_mode
       type: b4

     - id: reboot_count_of_spresense_1
       type: b3

     - id: reboot_count_of_spresense_2
       type: b3

     - id: communication_to_another_spresense
       type: b1

     - id: angular_velocity_x
       type: b5

     - id: angular_velocity_y
       type: b5

     - id: angular_velocity_z
       type: b5

     - id: ir_sensor_2_checks_the_earth
       type: b1

     - id: ir_sensor_1_checks_the_earth
       type: b1

     - id: not_used
       type: b2

     - id: count_of_attitude_control
       type: b3

     - id: mode_spresense_1
       type: b3

     - id: mode_spresense_2
       type: b3



  cw2_form:
   seq:
     - id: callsign # added by uploader form
       type: str
       size: 7
       encoding: UTF-8
       valid: '"arica-2"'

     - id: beacon_type # added by uploader form
       type: u1

     - id: not_used
       type: b4

     - id: thumbnail_preparation
       type: b1

     - id: jpeg_image_preparation
       type: b1

     - id: gps_update
       type: b1

     - id: gps_time_hour
       type: b5
       valid:
         min: 0
         max: 23

     - id: gps_time_minute
       type: b6
       valid:
         min: 0
         max: 59

     - id: gps_time_second
       type: b6
       valid:
         min: 0
         max: 59

     - id: gps_add_info_1
       type: b1

     - id: latitude_raw
       type: b7
       valid:
         min: 0
         max: 90

     - id: gps_add_info_2
       type: b1

     - id: longitude_raw
       type: b8
       valid:
         min: 0
         max: 180

     - id: altitude_km
       type: b7

   instances:
      latitude_deg_only:
        value: latitude_raw * (2 * gps_add_info_1.to_i - 1) # negates the value, if gps_add_info_1 is 0 to show south

      longitude_deg_only:
        value: longitude_raw * (2 * gps_add_info_2.to_i - 1) # negates the value, if gps_add_info_2 is 0 to show west

      gps_time_hour_processed: #  adds "0" in front to pad the value to two digits
        value: 'gps_time_hour.to_s.length == 1 ? "0" + gps_time_hour.to_s : gps_time_hour.to_s'

      gps_time_minute_processed:
        value: 'gps_time_minute.to_s.length == 1 ? "0" + gps_time_minute.to_s : gps_time_minute.to_s'

      gps_time_second_processed:
        value: 'gps_time_second.to_s.length == 1 ? "0" + gps_time_second.to_s : gps_time_second.to_s'

      gps_time:
        value: 'gps_time_hour_processed + ":" + gps_time_minute_processed + ":" + gps_time_second_processed'




  cw3_form:
   seq:
     - id: callsign # added by uploader form
       type: str
       size: 7
       encoding: UTF-8
       valid: '"arica-2"'

     - id: beacon_type # added by uploader form
       type: u1

     - id: battery_daughter_board_1_temp_raw
       type: b9

     - id: battery_heater
       type: b1

     - id: power_flow_status
       type: b1

     - id: pdm_status_icm20948_2
       type: b1

     - id: pdm_status_icm20948_1
       type: b1

     - id: pdm_status_stx3
       type: b1

     - id: pdm_status_spresense2
       type: b1

     - id: pdm_status_spresense1
       type: b1

     - id: pdm_status_gamma_ray_detector
       type: b1

     - id: pdm_status_sbd
       type: b1

     - id: pdm_status_nchrome_wire_cutter
       type: b1

     - id: last_command_id_sbd
       type: b4

     - id: uhf_communication_device_temp_raw
       type: b9

     - id: count_of_uplink_uhf
       type: b4

     - id: voltage_of_received_radio_raw
       type: b9

     - id: not_used
       type: b3

     - id: battery_voltage_raw
       type: b8


   instances:
      battery_daughter_board_1_temp:
        value: (battery_daughter_board_1_temp_raw * 2 * 0.3976) - 238.57 + 0.3976/2 

      uhf_communication_device_temp:
        value: (1.0331-(uhf_communication_device_temp_raw * 5.04)/1023)/0.0056

      voltage_of_received_radio:
        value: voltage_of_received_radio_raw * 5.04/1023

      battery_voltage:
        value: battery_voltage_raw *0.008978 + 6.1





  message:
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
          - id: message
            type: str
            encoding: UTF-8
            size-eos: true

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
            type: u2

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
            encoding: UTF-8
            size: 6
