---
meta:
  id: robusta3a
  title: ROBUSTA-3A (NORAD 60243) AX.25 beacon, fields proven against the CSUM dashboard
  endian: be

doc-ref: 'reports/robusta3a.md (this repository)'
doc: |
  ROBUSTA-3A (NORAD 60243, CSUM / Universite de Montpellier, callsign
  FX6FRD), AX.25 UI frames FX6FRD -> F4KJX. No frame layout is published.
  The CSUM public dashboard (https://ddp.csum.umontpellier.fr/rob3a/public)
  shows decoded values of the last beacon only; it was polled and each
  snapshot paired with real SatNOGS frames (reports/robusta3a.md).

  Frame bytes 16-19 are a 4-byte header (byte 18 counts per packet, not
  named), byte 20 a packet type, then TLV records [tag u1, len u1, body]
  to the end of the frame. Tag 0x30 is a subsystem block: body = [0x00,
  subsystem id u1, unix time u4, items]. Subsystem ids 1 OBDH, 2 ADCS,
  3 EPS, 4 TTC, 11 MISSION_CTL: in stored-housekeeping frames (tag 0x39,
  an ASCII file name "NN_xxxxx.HK") the name prefix NN equals the id of
  every block in the frame (555 of 555 distinct frames; ".LOG" names
  carry no blocks), and each block's reset counter
  reproduces that subsystem's NB_OF_RESET on the dashboard.

  Items inside a block are [param id u1, value]; their layout is fixed per
  packet type. Only the real-time beacon (packet type 5, first record a
  0x30 block; stored-housekeeping chunk number 5 also puts 5 in byte 20 but
  starts with a 0x39 file name) is decoded below, and each block only when
  its length is the one proven here. 2026-12-07 from 17:31Z the beacon is
  223 bytes: OBDH/ADCS/TTC/MCTL blocks unchanged, EPS grew 59 -> 63 (new
  item 0x0e after DOD, tail reordered), decoded by eps_beacon_223 with
  the fields re-proven on 223-byte beacons only (5 distinct beacons, 6
  exact tx-gap-0 panes, 2026-12-07 17:33-19:12Z); param 0xf2 + u2 is NB_OF_RESET in all five blocks, 0xfa
  + s1 is SOM_TEMPERATURE in ADCS, TTC and MISSION_CTL. Everything not
  proven stays unknown_<n>, n = item offset inside its block.

  Evidence per named field (reports/robusta3a.md). Exact match on both
  dashboard panes (ham pane = the beacon after SatNOGS frame 2026-12-04
  19:51:32, TTC tx counter gap 2; csum pane = gap 14): NB_OF_RESET x5,
  NB_OF_SCHEDULED_CMD, FAT0/FAT1 free space, TTC radio rx, CRC fail and
  format fail counters, SOM temperatures (ADCS, TTC, MISSION_CTL) and
  TEMP_PA. TTC radio tx, CAN rx and CAN tx: both panes sit on the frame
  counter track (per-beacon steps measured between consecutive beacons).
  Byte offsets of unknown_<n> fields inside the 219-byte beacon: the five
  blocks start at frame bytes 21, 45, 104, 165, 201 (records 0-4).

  2026-12-07: 8 exact tx-gap-0 pairs (a scheduled sampler) named the fast
  fields: ADCS pointing error, gyro, magnetometer (scale + half-bin offset,
  see adcs_beacon), reaction wheel speeds; EPS BMS and bus current, DOD,
  RW heater temperatures.
  Still NOT named: ADCS 0x17 six u16 (all 0x8000 in shadow, sun sensor
  candidate), EPS 0x1b six u16 (solar X/Y match at gap 0 but only one
  nonzero pair). EPS BMS and bus voltage and four heater
  temperatures were first named under the near-pair rule (eps_beacon) and
  now also match 8/8 (voltages 3/3 and 8/8) at gap 0.

  :field dest_callsign: ax25_header.dest_callsign_raw.callsign_ror.callsign
  :field dest_ssid: ax25_header.dest_ssid
  :field src_callsign: ax25_header.src_callsign_raw.callsign_ror.callsign
  :field src_ssid: ax25_header.src_ssid
  :field ctl: ax25_header.ctl
  :field pid: ax25_header.pid
  :field packet_type: packet_type
  :field obdh_unix_time: body.records.0.body.unix_time
  :field obdh_nb_of_scheduled_cmd: body.records.0.body.items.nb_of_scheduled_cmd
  :field obdh_nb_of_reset: body.records.0.body.items.nb_of_reset
  :field obdh_fat0_free_space_pct: body.records.0.body.items.fat0_free_space_pct
  :field obdh_fat1_free_space_pct: body.records.0.body.items.fat1_free_space_pct
  :field adcs_unix_time: body.records.1.body.unix_time
  :field adcs_nb_of_reset: body.records.1.body.items.nb_of_reset
  :field adcs_som_temperature: body.records.1.body.items.som_temperature
  :field adcs_point_err_raw: body.records.1.body.items.point_err_raw
  :field adcs_point_err_deg: body.records.1.body.items.point_err_deg
  :field adcs_gyro_x_raw: body.records.1.body.items.gyro_x_raw
  :field adcs_gyro_y_raw: body.records.1.body.items.gyro_y_raw
  :field adcs_gyro_z_raw: body.records.1.body.items.gyro_z_raw
  :field adcs_gyro_x: body.records.1.body.items.gyro_x
  :field adcs_gyro_y: body.records.1.body.items.gyro_y
  :field adcs_gyro_z: body.records.1.body.items.gyro_z
  :field adcs_mag_x_raw: body.records.1.body.items.mag_x_raw
  :field adcs_mag_y_raw: body.records.1.body.items.mag_y_raw
  :field adcs_mag_z_raw: body.records.1.body.items.mag_z_raw
  :field adcs_mag_x: body.records.1.body.items.mag_x
  :field adcs_mag_y: body.records.1.body.items.mag_y
  :field adcs_mag_z: body.records.1.body.items.mag_z
  :field adcs_rw1_rpm: body.records.1.body.items.rw1_rpm
  :field adcs_rw2_rpm: body.records.1.body.items.rw2_rpm
  :field adcs_rw3_rpm: body.records.1.body.items.rw3_rpm
  :field eps_unix_time: body.records.2.body.unix_time
  :field eps_bms_voltage: body.records.2.body.items.bms_voltage
  :field eps_bus_voltage: body.records.2.body.items.bus_voltage
  :field eps_bms_current: body.records.2.body.items.bms_current
  :field eps_dod: body.records.2.body.items.dod
  :field eps_bus_current: body.records.2.body.items.bus_current
  :field eps_heater_rw_1: body.records.2.body.items.heater_rw_1
  :field eps_heater_rw_2: body.records.2.body.items.heater_rw_2
  :field eps_heater_bat_1: body.records.2.body.items.heater_bat_1
  :field eps_heater_bat_2: body.records.2.body.items.heater_bat_2
  :field eps_heater_sband_1: body.records.2.body.items.heater_sband_1
  :field eps_heater_sband_2: body.records.2.body.items.heater_sband_2
  :field eps_nb_of_reset: body.records.2.body.items.nb_of_reset
  :field eps_sp_y_voltage: body.records.2.body.items.sp_y_voltage
  :field ttc_unix_time: body.records.3.body.unix_time
  :field ttc_radio_rx_pkt_cntr: body.records.3.body.items.radio_rx_pkt_cntr
  :field ttc_radio_tx_pkt_cntr: body.records.3.body.items.radio_tx_pkt_cntr
  :field ttc_can_rx_pkt_cntr: body.records.3.body.items.can_rx_pkt_cntr
  :field ttc_can_tx_pkt_cntr: body.records.3.body.items.can_tx_pkt_cntr
  :field ttc_radio_rx_pkt_crc_fail_cntr: body.records.3.body.items.radio_rx_pkt_crc_fail_cntr
  :field ttc_radio_rx_pkt_format_fail: body.records.3.body.items.radio_rx_pkt_format_fail
  :field ttc_temp_pa: body.records.3.body.items.temp_pa
  :field ttc_som_temperature: body.records.3.body.items.som_temperature
  :field ttc_nb_of_reset: body.records.3.body.items.nb_of_reset
  :field mctl_unix_time: body.records.4.body.unix_time
  :field mctl_som_temperature: body.records.4.body.items.som_temperature
  :field mctl_nb_of_reset: body.records.4.body.items.nb_of_reset

seq:
  - id: ax25_header
    type: ax25_header
  - id: unknown_16
    size: 4
    doc: frame bytes 16-19; 0x83 0x02, a per-packet count, 0x00 in beacons
  - id: packet_type
    type: u1
    doc: |
      frame byte 20; 5 = real-time beacon (219 bytes to 2026-12-07 15:57Z,
      223 from 17:31Z). Stored-housekeeping chunk 5 also puts 5 here and can
      be 219 bytes too (03_15361.HK, 03_15369.HK, 2026-12-05/06), so the
      beacon gate needs the first record to be a block (tag 0x30, frame byte
      21), not a file name (0x39). Frame length is no longer part of it.
  - id: body
    size-eos: true
    type:
      switch-on: unknown_16[0] == 0x83 and unknown_16[1] == 0x02
      cases:
        true: tlv_records
        _: raw_body

instances:
  first_record_tag:
    pos: 21
    type: u1
    doc: 0x30 (subsystem block) in a real-time beacon, 0x39 (file name) in stored housekeeping

types:
  tlv_records:
    doc: TLV records to the end of the frame; a final odd byte is kept as tail
    seq:
      - id: records
        type: record
        repeat: until
        repeat-until: _io.size - _io.pos < 2
      - id: tail
        size-eos: true
  ax25_header:
    seq:
      - id: dest_callsign_raw
        type: dest_callsign_raw
      - id: dest_ssid_raw
        type: u1
      - id: src_callsign_raw
        type: src_callsign_raw
      - id: src_ssid_raw
        type: u1
      - id: ctl
        type: u1
      - id: pid
        type: u1
    instances:
      dest_ssid:
        value: (dest_ssid_raw >> 1) & 0x0f
      src_ssid:
        value: (src_ssid_raw >> 1) & 0x0f
  dest_callsign_raw:
    seq:
      - id: callsign_ror
        process: ror(1)
        size: 6
        type: dest_callsign
  dest_callsign:
    seq:
      - id: callsign
        type: str
        encoding: ASCII
        size: 6
        valid:
          any-of:
            - '"F4KJX "'
  src_callsign_raw:
    seq:
      - id: callsign_ror
        process: ror(1)
        size: 6
        type: src_callsign
  src_callsign:
    seq:
      - id: callsign
        type: str
        encoding: ASCII
        size: 6
        valid:
          any-of:
            - '"FX6FRD"'
  record:
    seq:
      - id: tag
        type: u1
      - id: len
        type: u1
      - id: body
        size: len
        type:
          switch-on: tag
          cases:
            0x30: block
            _: raw_body
  raw_body:
    seq:
      - id: data
        size-eos: true
  block:
    seq:
      - id: reserved
        type: u1
        doc: 0x00 in every block seen
      - id: subsystem
        type: u1
        enum: subsystem
      - id: unix_time
        type: u4
        doc: |
          onboard UTC, seconds since 1970. In type-5 beacons it sits within
          -24..+29 s of the SatNOGS demod file time (76 of 76 beacons;
          above +7 s only in five beacons of 2026-11-26/27, -24..+7 s from
          2026-11-28 on).
      - id: items
        size-eos: true
        type:
          switch-on: beacon_kind
          cases:
            1: obdh_beacon
            2: adcs_beacon
            3: eps_beacon
            0x103: eps_beacon_223
            4: ttc_beacon
            11: mctl_beacon
            _: raw_body
    instances:
      is_beacon:
        value: _root.packet_type == 5 and _root.first_record_tag == 0x30
      beacon_kind:
        doc: |
          Subsystem id when the block has its proven 219-byte-beacon length,
          0x103 for the 63-byte EPS block of the 223-byte beacon
          (2026-12-07 17:31Z on), -1 otherwise (left raw).
        value: >-
          not is_beacon ? -1 :
          _parent.len == block_len ? subsystem.to_i :
          subsystem == subsystem::eps and _parent.len == 63 ? 0x103 : -1
      block_len:
        value: >-
          subsystem == subsystem::obdh ? 22 :
          subsystem == subsystem::adcs ? 57 :
          subsystem == subsystem::eps ? 59 :
          subsystem == subsystem::ttc ? 34 :
          subsystem == subsystem::mission_ctl ? 16 : 0
  obdh_beacon:
    seq:
      - id: unknown_0
        size: 6
      - id: param_sched
        contents: [0x08]
      - id: nb_of_scheduled_cmd
        type: u2
      - id: param_reset
        contents: [0xf2]
      - id: nb_of_reset
        type: u2
      - id: param_fat0
        contents: [0xf6]
      - id: fat0_free_space_pct
        type: u1
      - id: param_fat1
        contents: [0xf7]
      - id: fat1_free_space_pct
        type: u1
  adcs_beacon:
    doc: |
      Fast fields named 2026-12-07 on 8 exact tx-gap-0 dashboard/beacon
      pairs (2026-12-05..07, csum and ham panes), 8/8 on every field below.
      Raw values are kept; the *_deg / *_dps / *_mag instances apply the
      dashboard's conversion. Gyro and magnetometer: the dashboard shows the
      middle of each quantisation bin, (raw + 0.5) * k.
    seq:
      - id: unknown_0
        size: 6
      - id: param_point_err
        contents: [0x09]
      - id: point_err_raw
        type: u2
        doc: |
          Dashboard ADCS.POINT_ERR = raw * 0.00549325 deg (a hair over
          180/32768; the raw 30435 = 167.187 pair pins k to [0.00549323,
          0.00549326]). Pairs span 0.197..167.187 deg.
      - id: param_gyro
        contents: [0x15]
      - id: gyro_x_raw
        type: s2
      - id: gyro_y_raw
        type: s2
      - id: gyro_z_raw
        type: s2
        doc: |
          Dashboard GYRO_MEAS_X/Y/Z = (raw + 0.5) * 0.007781, least-squares
          over 24 points (raw -35..188), residuals inside the 3-decimal
          display rounding. No clean constant found for k; unit as shown on
          the dashboard (not stated there).
      - id: param_mag
        contents: [0x16]
      - id: mag_x_raw
        type: s2
      - id: mag_y_raw
        type: s2
      - id: mag_z_raw
        type: s2
        doc: |
          Dashboard MAG_MEAS_X/Y/Z = (raw + 0.5) * 0.122072 (~1/8.192);
          24/24 for k in [0.1220695, 0.1220764] and offset 0.45..0.55.
          Range in pairs -291.0..356.0.
      - id: unknown_23
        size: 13
        doc: 0x17 + six u16, all 0x8000 in Earth shadow (sun sensor candidate, not named)
      - id: param_rw_speed
        contents: [0x44]
      - id: rw1_rpm
        type: s2
        doc: Dashboard RW_SPEED_MEAS.wheel_speed_nb_1, rpm. 8/8 exact, -1943..12000.
      - id: rw2_rpm
        type: s2
        doc: wheel_speed_nb_2, rpm. 8/8 exact, -6108..1233.
      - id: rw3_rpm
        type: s2
        doc: wheel_speed_nb_3, rpm. 8/8 exact, -4170..579.
      - id: param_reset
        contents: [0xf2]
      - id: nb_of_reset
        type: u2
      - id: param_som_temp
        contents: [0xfa]
      - id: som_temperature
        type: s1
      - id: unknown_48
        size-eos: true
    instances:
      point_err_deg:
        value: point_err_raw * 0.00549325
      gyro_x:
        value: (gyro_x_raw + 0.5) * 0.0077821
      gyro_y:
        value: (gyro_y_raw + 0.5) * 0.0077821
      gyro_z:
        value: (gyro_z_raw + 0.5) * 0.0077821
      mag_x:
        value: (mag_x_raw + 0.5) * 0.122072
      mag_y:
        value: (mag_y_raw + 0.5) * 0.122072
      mag_z:
        value: (mag_z_raw + 0.5) * 0.122072
  eps_beacon:
    doc: |
      Named under the near-pair rule for slow fields (reports/robusta3a.md,
      "Near-pair rule (slow fields)"), weaker than two exact gap-0 pairs:
      one exact gap-0 pair (csum pane 2026-12-05 02:28:33Z = PE0SAT-31
      beacon 02:28:34Z, TTC tx 54024) plus dashboard panes 2 tx counts (one
      beacon) away whose value lies inside the drift measured between
      beacons one step apart (37 pairs, tx step 2) in SatNOGS frames.
    seq:
      - id: param_bms_voltage
        contents: [0x0b]
      - id: bms_voltage
        type: u2
        doc: |
          mV, dashboard EPS.BMS_VOLTAGE. Gap 0: 7578 = 7578. Near: csum
          02:29:01Z gap +2 shows 7573 (|d| 5). Drift bound 27 mV per beacon
          step (43 over two), on 7529-7726.
      - id: param_bms_current
        contents: [0x0c]
      - id: bms_current
        type: s2
        doc: |
          mA, EPS.BMS_CURRENT (csum pane only). 3/3 exact at tx gap 0
          (2026-12-07): -1555, -401, -402.
      - id: param_dod
        contents: [0x0d]
      - id: dod
        type: u1
        doc: EPS.BMS_DOD (ham EPS.DOD), percent. 8/8 exact, values 1..3.
      - id: unknown_8
        size: 13
        doc: |
          0x1b + six u16. First two words equal dashboard SP_X/SP_Y_VOLTAGE
          at all 8 gap-0 pairs, but 7 read 0 (shadow) and only one is
          nonzero (6101 / 32), below the two-nonzero-match bar: not named.
      - id: param_bus_voltage
        contents: [0x2f]
      - id: bus_voltage
        type: u2
        doc: |
          mV, dashboard EPS.DISTRIB_MAIN_POWER_BUS_VOLTAGE_MEAS (ham pane
          EPS.VOLTAGE). Gap 0: 7432 = 7432. Near: csum 02:29:01Z gap +2
          7432 (|d| 0), ham 02:28:04Z gap -2 7440 (|d| 8), ham 2026-12-04
          19:52:04Z gap +2 7664 vs 7672 (|d| 8). Drift bound 80 mV per beacon
          step (96 over two), on 7384-7688.
      - id: param_bus_current
        contents: [0x30]
      - id: bus_current
        type: s2
        doc: |
          mA, EPS.DISTRIB_MAIN_POWER_BUS_CURRENT_MEAS (csum pane). 3/3 exact
          at tx gap 0: 1518, 371, 372. The ham pane's EPS.CURRENT is a
          different quantity (176/188 while this reads 369..825).
      - id: param_heater_bat
        contents: [0x37]
      - id: heater_bat_1
        type: s1
        doc: |
          degC, EPS.HEATER_THERMAL_CTL_SENSORS_BAT.MEAS_1. Gap 0: 7 = 7.
          Near: 02:29:01Z gap +2 7, 02:28:04Z gap -2 7, 2026-12-04 19:52:04Z
          gap +2 15 vs 16. Drift bound 1 degC per beacon step, on 5..16.
      - id: heater_bat_2
        type: s1
        doc: |
          degC, ..._BAT.MEAS_2. Gap 0: 6 = 6. Near: 6, 6, 15 vs 15 (same
          three panes). Drift bound 1 degC per step, on 4..15.
      - id: param_heater_rw
        contents: [0x38]
      - id: heater_rw_1
        type: s1
        doc: degC, ..._SENSORS_RW.MEAS_1. 8/8 exact at tx gap 0 (2026-12-07), 1..14.
      - id: heater_rw_2
        type: s1
        doc: degC, ..._SENSORS_RW.MEAS_2. 8/8 exact at tx gap 0.
      - id: param_heater_sband
        contents: [0x39]
      - id: heater_sband_1
        type: s1
        doc: |
          degC, ..._SBAND.MEAS_1_CONT. Gap 0: -29 = -29. Near: -29, -29,
          -22 vs -22. Drift bound 1 degC per step, on -30..-16.
      - id: heater_sband_2
        type: s1
        doc: |
          degC, ..._SBAND.MEAS_2_ANT. Gap 0: -34 = -34. Near: -34, -34,
          -23 vs -23. Drift bound 1 degC per step, on -35..-22.
      - id: unknown_36
        size: 11
      - id: param_reset
        contents: [0xf2]
      - id: nb_of_reset
        type: u2
      - id: unknown_50
        size-eos: true
  eps_beacon_223:
    doc: |
      EPS items of the 223-byte beacon (block length 63, from 2026-12-07
      ~17:31Z, after an onboard reset: the TTC tx counter restarted at 0).
      Same tags as eps_beacon up to DOD, then a new item 0x0e u2, so every
      later item sits 3 bytes further on; the tail after 0x39 grew by one
      byte. Named only where the field equals the CSUM dashboard at >= 2
      exact tx-gap-0 pairs on 223-byte beacons with >= 2 different nonzero
      values (5 distinct beacons, 6 panes: csum 17:33:04, 17:35:28,
      17:36:27, 17:37:26, 19:12:37Z, ham 19:12:40Z). A csum pane counts only
      when its measurement time equals a block clock of the beacon (0 s at
      all five csum panes); the csum pane of 19:11:36Z (tx 4799) fails that (9-17 s) and
      its ADCS values are another beacon's.
    seq:
      - id: param_bms_voltage
        contents: [0x0b]
      - id: bms_voltage
        type: u2
        doc: mV, EPS.BMS_VOLTAGE (csum). 5/5 exact, 7666..7723.
      - id: param_bms_current
        contents: [0x0c]
      - id: bms_current
        type: s2
        doc: mA, EPS.BMS_CURRENT (csum). 5/5 exact, -1409..-399.
      - id: param_dod
        contents: [0x0d]
      - id: dod
        type: u1
        doc: percent, EPS.BMS_DOD (ham EPS.DOD). 6/6 exact, values 1 and 2.
      - id: param_0e
        contents: [0x0e]
      - id: unknown_9
        type: u2
        doc: |
          New in the 223-byte beacon. 0x8408 in all 42 beacons sampled
          (17:31-19:13Z); no dashboard number equals it.
      - id: param_sp
        contents: [0x1b]
      - id: unknown_12
        type: u2
        doc: |
          Equals dashboard SP_X_VOLTAGE at 6/6 pairs, but only one is
          nonzero (7437 mV at 17:33:04Z): below the bar, not named.
      - id: sp_y_voltage
        type: u2
        doc: |
          mV, EPS.CONTROL_SP_MEAS.SP_Y_VOLTAGE. 6/6 exact; nonzero 3894
          (17:33:04Z) and 2 (17:35:28Z), 0 in shadow.
      - id: unknown_16
        size: 8
        doc: |
          Four u16 equal to dashboard SP_XN/XP/YN/YP_CURRENT at 6/6 pairs,
          but nonzero only at 17:33:04Z (417, 0, 4, 3 mA): not named.
      - id: param_bus_voltage
        contents: [0x2f]
      - id: bus_voltage
        type: u2
        doc: |
          mV, EPS.DISTRIB_MAIN_POWER_BUS_VOLTAGE_MEAS (ham EPS.VOLTAGE).
          6/6 exact, 7528..7696.
      - id: param_bus_current
        contents: [0x30]
      - id: bus_current
        type: s2
        doc: mA, EPS.DISTRIB_MAIN_POWER_BUS_CURRENT_MEAS (csum). 5/5 exact, 371..1386.
      - id: param_heater_bat
        contents: [0x37]
      - id: unknown_31
        type: s1
        doc: |
          Equals HEATER_THERMAL_CTL_SENSORS_BAT.MEAS_1 at 6/6 pairs (heater_bat_1
          in the 219-byte layout) but read 16 degC at every one: one value,
          not named here yet.
      - id: heater_bat_2
        type: s1
        doc: degC, ..._SENSORS_BAT.MEAS_2. 6/6 exact, 15 and 16.
      - id: param_heater_rw
        contents: [0x38]
      - id: heater_rw_1
        type: s1
        doc: degC, ..._SENSORS_RW.MEAS_1. 6/6 exact, 0..8.
      - id: heater_rw_2
        type: s1
        doc: degC, ..._SENSORS_RW.MEAS_2. 6/6 exact, 1..7.
      - id: param_heater_sband
        contents: [0x39]
      - id: heater_sband_1
        type: s1
        doc: degC, ..._SBAND.MEAS_1_CONT. 6/6 exact, -24..-21.
      - id: heater_sband_2
        type: s1
        doc: degC, ..._SBAND.MEAS_2_ANT. 6/6 exact, -27..-19.
      - id: unknown_39
        size: 12
        doc: |
          5a xx | 6e 02 | 6f 00 01 | 70 00 00 xx xx in every 223-byte beacon
          (old tail 6f 00 09 56 00 57 00 5a 10 6e 01). Tag boundaries are
          hypotheses: read as 70 + u4, the last four bytes fall by ~1 per
          second (21960 at 17:33:04Z, 15984 at 19:12:37Z), a countdown
          with no dashboard number to prove it. 0x5a byte 16 or 20.
      - id: param_reset
        contents: [0xf2]
      - id: nb_of_reset
        type: u2
        doc: |
          EPS.NB_OF_RESET, 28183 at all 6 pairs (slow counter, same item as
          the 219-byte layout, 4 bytes further on).
      - id: unknown_54
        size-eos: true
  ttc_beacon:
    seq:
      - id: param_net_status
        contents: [0x62]
      - id: radio_rx_pkt_cntr
        type: u2
      - id: radio_tx_pkt_cntr
        type: u2
      - id: can_rx_pkt_cntr
        type: u2
      - id: can_tx_pkt_cntr
        type: u2
      - id: radio_rx_pkt_crc_fail_cntr
        type: u2
      - id: radio_rx_pkt_format_fail
        type: u2
      - id: param_pa_temp
        contents: [0x36]
      - id: temp_pa
        type: s1
      - id: param_som_temp
        contents: [0xfa]
      - id: som_temperature
        type: s1
      - id: unknown_17
        size: 3
      - id: param_reset
        contents: [0xf2]
      - id: nb_of_reset
        type: u2
      - id: unknown_23
        size-eos: true
  mctl_beacon:
    seq:
      - id: unknown_0
        size: 3
      - id: param_som_temp
        contents: [0xfa]
      - id: som_temperature
        type: s1
      - id: unknown_5
        size: 2
      - id: param_reset
        contents: [0xf2]
      - id: nb_of_reset
        type: u2

enums:
  subsystem:
    1: obdh
    2: adcs
    3: eps
    4: ttc
    11: mission_ctl
