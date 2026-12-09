---
meta:
  id: bisonsatv2
  title: BISONSAT (NORAD 40974) beacon, published fields shown on air
  endian: le

doc-ref: 'https://cubesat.skc.edu/wp-content/uploads/2017/07/skc-bisonsat-beacon-record-format-v2.pdf ; reports/bisonsat.md (this repository)'
doc: |
  BISONSAT (NORAD 40974, Salish Kootenai College), 437.375 MHz 9k6 FSK
  G3RUH, AX.25 UI frames N7SKC -> WH2XPM. The operator publishes the
  124-byte beacon record ("BisonSat Beacon Data Format v2 2015/10/10",
  cubesat.skc.edu/beacon-decoding-information/). On air that record sits
  at frame byte 23, after 7 bytes the table does not describe (prefix
  50 00 00 00 00 01 00 in every beacon, 2018-2026). Record offset r is frame
  byte
  r + 23.

  Only table fields whose behaviour real SatNOGS frames confirm against
  something outside the frame (reception time, SGP4 Earth shadow) are
  named; see reports/bisonsat.md for the evidence. Every other table
  field is kept as raw bytes named unknown_<n>, n = first FRAME byte
  offset, with the table's own name in its doc.

  The RTC bytes are BCD. Since 2021 they carry flag bits the table does
  not mention (month and day 0xC0, hour 0x40, minute 0x80); the rtc_*
  instances mask them. The RTC runs at 1 s per s of reception time but
  was set to a date years behind (2010-05 in 2018 frames, 2020-02 in
  2026-12) and jumped once (2021, +1.5 y), so it is not UTC. The EPS words
  carry 0b111100 in their top 6 bits;
  the 10-bit ADC value is word & 0x3ff (the upstream bisonsat.ksy reads
  the whole word, hence its 62463-type junk).

  17-byte frames (header + one 0x00 byte) are fragments, not beacons:
  beacon is absent and the rest is unknown_16.

  :field dest_callsign: ax25_header.dest_callsign_raw.callsign_ror.callsign
  :field dest_ssid: ax25_header.dest_ssid
  :field src_callsign: ax25_header.src_callsign_raw.callsign_ror.callsign
  :field src_ssid: ax25_header.src_ssid
  :field ctl: ax25_header.ctl
  :field pid: ax25_header.pid
  :field preamble: beacon.preamble
  :field beacon_callsign: beacon.beacon_callsign
  :field rtc_year: beacon.rtc_year
  :field rtc_month: beacon.rtc_month
  :field rtc_day: beacon.rtc_day
  :field rtc_hour: beacon.rtc_hour
  :field rtc_minute: beacon.rtc_minute
  :field rtc_second: beacon.rtc_second
  :field rtc_hundredths: beacon.rtc_hundredths
  :field os_ticks: beacon.os_ticks
  :field y_plus_current_adc: beacon.y_plus_current_adc
  :field y_plus_temperature_adc: beacon.y_plus_temperature_adc
  :field y_plus_temperature_c: beacon.y_plus_temperature_c
  :field y_pair_voltage_adc: beacon.y_pair_voltage_adc
  :field x_minus_current_adc: beacon.x_minus_current_adc
  :field x_pair_voltage_adc: beacon.x_pair_voltage_adc
  :field x_plus_current_adc: beacon.x_plus_current_adc
  :field x_plus_temperature_adc: beacon.x_plus_temperature_adc
  :field x_plus_temperature_c: beacon.x_plus_temperature_c
  :field z_pair_voltage_adc: beacon.z_pair_voltage_adc
  :field z_plus_current_adc: beacon.z_plus_current_adc
  :field y_minus_current_adc: beacon.y_minus_current_adc
  :field y_minus_temperature_adc: beacon.y_minus_temperature_adc
  :field y_minus_temperature_c: beacon.y_minus_temperature_c
  :field bat1_temperature_adc: beacon.bat1_temperature_adc
  :field bat1_temperature_c: beacon.bat1_temperature_c
  :field bat1_full_voltage_adc: beacon.bat1_full_voltage_adc
  :field bat1_full_voltage_v: beacon.bat1_full_voltage_v
  :field bat0_temperature_adc: beacon.bat0_temperature_adc
  :field bat0_temperature_c: beacon.bat0_temperature_c
  :field bat0_full_voltage_adc: beacon.bat0_full_voltage_adc
  :field bat0_full_voltage_v: beacon.bat0_full_voltage_v
  :field z_minus_temperature_adc: beacon.z_minus_temperature_adc
  :field z_minus_temperature_c: beacon.z_minus_temperature_c
  :field z_minus_current_adc: beacon.z_minus_current_adc

seq:
  - id: ax25_header
    type: ax25_header
  - id: unknown_16
    size: '_io.size == 147 ? 7 : _io.size - 16'
    doc: |
      frame bytes 16-22 of a beacon, not in the table (50 00 00 00 00 01
      00 in every beacon 2018-2026); in a fragment, everything after the header
  - id: beacon
    type: beacon
    size: 124
    if: _io.size == 147

types:
  ax25_header:
    seq:
      - id: dest_callsign_raw
        type: callsign_raw
      - id: dest_ssid_raw
        type: u1
      - id: src_callsign_raw
        type: callsign_raw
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
            - '"WH2XPM"'
            - '"N7SKC "'

  beacon:
    doc: the 124-byte table record; offsets in docs are record offsets
    seq:
      - id: preamble
        type: str
        encoding: ASCII
        size: 3
        valid: '"BEA"'
        doc: record 0-2 (frame 23-25), table "Preamble"
      - id: beacon_callsign
        type: str
        encoding: ASCII
        size: 6
        valid: '"WH2XPM"'
        doc: record 3-8, table "Call Sign"
      - id: rtc_year_raw
        type: u1
      - id: rtc_month_raw
        type: u1
      - id: rtc_day_raw
        type: u1
      - id: rtc_hour_raw
        type: u1
      - id: rtc_minute_raw
        type: u1
      - id: rtc_second_raw
        type: u1
      - id: rtc_hundredths_raw
        type: u1
        doc: record 9-15 (frame 32-38), table "RTC" yy mm dd hh mm ss th
      - id: os_ticks
        type: u4
        doc: |
          record 16-19 (frame 39-42), table "OSTicks", low byte first.
          100 per second: 99.994 ticks per RTC second (median over pass
          pairs), 99.994 per second of reception time. Resets to near 0
          about once a year (late June in most years 2019-2026).
      - id: unknown_43
        size: 20
        doc: |
          record 20-39, table: last command number and status, command
          queue length, JPEG and RAW filenames, cdhResetEvents. Not named:
          record 39 changes at the yearly OSTicks resets but is not a
          monotonic counter, so the table name is not shown on air.
      - id: y_plus_current_raw
        type: u2
        doc: |
          record 40-41 (frame 63), table "y_plus_current". Top 6 bits
          0b111100 in all 611 beacons.
          The nine panel words (6 currents, 3 pair voltages) are all 1023
          in 245 of 247 shadow frames more than 90 s from a shadow edge;
          every one of 273 such sunlit frames has a current below 1023.
          The table equation gives about -590 mA at 1023, so its scale is
          not confirmed; raw ADC only.
      - id: y_plus_temperature_raw
        type: u2
        doc: |
          record 42-43 (frame 65), table "y_plus_temperature". Top 6 bits
          0b111100 in all 611 beacons.
          ADC rises steadily through Earth shadow (cooling, Spearman
          rho 0.87-0.99 against time since shadow entry) and falls
          in sunlight. Sign matches the table equation (negative
          slope); the scale is the table's.
      - id: y_pair_voltage_raw
        type: u2
        doc: |
          record 44-45 (frame 67), table "y_pair_voltage". Top 6 bits
          0b111100 in all 611 beacons.
          1023 in shadow (see y_plus_current), lower in sunlight.
          Table equation not confirmed; raw ADC only.
      - id: x_minus_current_raw
        type: u2
        doc: |
          record 46-47 (frame 69), table "x_minus_current". Top 6 bits
          0b111100 in all 611 beacons.
          The nine panel words (6 currents, 3 pair voltages) are all 1023
          in 245 of 247 shadow frames more than 90 s from a shadow edge;
          every one of 273 such sunlit frames has a current below 1023.
          The table equation gives about -590 mA at 1023, so its scale is
          not confirmed; raw ADC only.
      - id: unknown_71
        size: 2
        doc: 'record 48-49, table: -X temperature (reads 0-4 ADC in
        nearly every frame: dead or open sensor). Not named.'
      - id: x_pair_voltage_raw
        type: u2
        doc: |
          record 50-51 (frame 73), table "x_pair_voltage". Top 6 bits
          0b111100 in all 611 beacons.
          1023 in shadow (see y_plus_current), lower in sunlight.
          Table equation not confirmed; raw ADC only.
      - id: x_plus_current_raw
        type: u2
        doc: |
          record 52-53 (frame 75), table "x_plus_current". Top 6 bits
          0b111100 in all 611 beacons.
          The nine panel words (6 currents, 3 pair voltages) are all 1023
          in 245 of 247 shadow frames more than 90 s from a shadow edge;
          every one of 273 such sunlit frames has a current below 1023.
          The table equation gives about -590 mA at 1023, so its scale is
          not confirmed; raw ADC only.
      - id: x_plus_temperature_raw
        type: u2
        doc: |
          record 54-55 (frame 77), table "x_plus_temperature". Top 6 bits
          0b111100 in all 611 beacons.
          ADC rises steadily through Earth shadow (cooling, Spearman
          rho 0.87-0.99 against time since shadow entry) and falls
          in sunlight. Sign matches the table equation (negative
          slope); the scale is the table's.
      - id: z_pair_voltage_raw
        type: u2
        doc: |
          record 56-57 (frame 79), table "z_pair_voltage". Top 6 bits
          0b111100 in all 611 beacons.
          1023 in shadow (see y_plus_current), lower in sunlight.
          Table equation not confirmed; raw ADC only.
      - id: z_plus_current_raw
        type: u2
        doc: |
          record 58-59 (frame 81), table "z_plus_current". Top 6 bits
          0b111100 in all 611 beacons.
          The nine panel words (6 currents, 3 pair voltages) are all 1023
          in 245 of 247 shadow frames more than 90 s from a shadow edge;
          every one of 273 such sunlit frames has a current below 1023.
          The table equation gives about -590 mA at 1023, so its scale is
          not confirmed; raw ADC only.
      - id: unknown_83
        size: 2
        doc: 'record 60-61, table: +Z temperature (reads 0-4 ADC in
        nearly every frame: dead or open sensor). Not named.'
      - id: y_minus_current_raw
        type: u2
        doc: |
          record 62-63 (frame 85), table "y_minus_current". Top 6 bits
          0b111100 in all 611 beacons.
          The nine panel words (6 currents, 3 pair voltages) are all 1023
          in 245 of 247 shadow frames more than 90 s from a shadow edge;
          every one of 273 such sunlit frames has a current below 1023.
          The table equation gives about -590 mA at 1023, so its scale is
          not confirmed; raw ADC only.
      - id: y_minus_temperature_raw
        type: u2
        doc: |
          record 64-65 (frame 87), table "y_minus_temperature". Top 6 bits
          0b111100 in all 611 beacons.
          ADC rises steadily through Earth shadow (cooling, Spearman
          rho 0.87-0.99 against time since shadow entry) and falls
          in sunlight. Sign matches the table equation (negative
          slope); the scale is the table's.
      - id: unknown_89
        size: 2
        doc: 'record 66-67, table: battery current (mostly 1023, no
        shadow or orbit-phase signal). Not named.'
      - id: bat1_temperature_raw
        type: u2
        doc: |
          record 68-69 (frame 91), table "bat1_temperature". Top 6 bits
          0b111100 in all 611 beacons.
          bat0 and bat1 agree within -1..+3 ADC (p05..p95); higher
          ADC (cooler) later in shadow (rho 0.5) with lag into
          sunlight. Sign matches the table; scale is the table's.
      - id: bat1_full_voltage_raw
        type: u2
        doc: |
          record 70-71 (frame 93), table "bat1_full_voltage". Top 6 bits
          0b111100 in all 611 beacons.
          bat0 and bat1 words, through their two different table
          equations, agree within 0.03 V (p05..p95, 611 beacons
          2018-2026); 7.2-8.46 V, a 2-cell Li-ion range; falls
          through shadow (rho 0.64).
      - id: unknown_95
        size: 4
        doc: 'record 72-75, table: bat1 current direction, bat1
        current (no shadow or orbit-phase signal). Not named.'
      - id: bat0_temperature_raw
        type: u2
        doc: |
          record 76-77 (frame 99), table "bat0_temperature". Top 6 bits
          0b111100 in all 611 beacons.
          bat0 and bat1 agree within -1..+3 ADC (p05..p95); higher
          ADC (cooler) later in shadow (rho 0.5) with lag into
          sunlight. Sign matches the table; scale is the table's.
      - id: bat0_full_voltage_raw
        type: u2
        doc: |
          record 78-79 (frame 101), table "bat0_full_voltage". Top 6 bits
          0b111100 in all 611 beacons.
          bat0 and bat1 words, through their two different table
          equations, agree within 0.03 V (p05..p95, 611 beacons
          2018-2026); 7.2-8.46 V, a 2-cell Li-ion range; falls
          through shadow (rho 0.64).
      - id: unknown_103
        size: 8
        doc: 'record 80-87, table: 5V bus current, 3.3V bus current,
        bat0 current direction, bat0 current (no clear shadow or
        orbit-phase signal). Not named.'
      - id: z_minus_temperature_raw
        type: u2
        doc: |
          record 88-89 (frame 111), table "z_minus_temperature". Top 6 bits
          0b111100 in all 611 beacons.
          ADC rises steadily through Earth shadow (cooling, Spearman
          rho 0.87-0.99 against time since shadow entry) and falls
          in sunlight. Sign matches the table equation (negative
          slope); the scale is the table's.
      - id: z_minus_current_raw
        type: u2
        doc: |
          record 90-91 (frame 113), table "z_minus_current". Top 6 bits
          0b111100 in all 611 beacons.
          The nine panel words (6 currents, 3 pair voltages) are all 1023
          in 245 of 247 shadow frames more than 90 s from a shadow edge;
          every one of 273 such sunlit frames has a current below 1023.
          The table equation gives about -590 mA at 1023, so its scale is
          not confirmed; raw ADC only.
      - id: unknown_115
        size: 32
        doc: |
          record 92-123, table: hmb accel/temperature/gyro/mag, task status
          bytes, cdhWDTEvents, eps_status. Not named: hmb_mag is all zero,
          the other int16 triplets do not track IGRF-14 (within-pass r ~0).
    instances:
      rtc_year:
        value: (rtc_year_raw >> 4) * 10 + (rtc_year_raw & 0x0f)
      rtc_month:
        value: ((rtc_month_raw & 0x1f) >> 4) * 10 + (rtc_month_raw & 0x0f)
      rtc_day:
        value: ((rtc_day_raw & 0x3f) >> 4) * 10 + (rtc_day_raw & 0x0f)
      rtc_hour:
        value: ((rtc_hour_raw & 0x3f) >> 4) * 10 + (rtc_hour_raw & 0x0f)
      rtc_minute:
        value: ((rtc_minute_raw & 0x7f) >> 4) * 10 + (rtc_minute_raw & 0x0f)
      rtc_second:
        value: ((rtc_second_raw & 0x7f) >> 4) * 10 + (rtc_second_raw & 0x0f)
      rtc_hundredths:
        value: (rtc_hundredths_raw >> 4) * 10 + (rtc_hundredths_raw & 0x0f)
      y_plus_current_adc:
        value: y_plus_current_raw & 0x3ff
      y_plus_temperature_adc:
        value: y_plus_temperature_raw & 0x3ff
      y_plus_temperature_c:
        value: 110.338 - 0.163 * y_plus_temperature_adc
        doc: table equation
      y_pair_voltage_adc:
        value: y_pair_voltage_raw & 0x3ff
      x_minus_current_adc:
        value: x_minus_current_raw & 0x3ff
      x_pair_voltage_adc:
        value: x_pair_voltage_raw & 0x3ff
      x_plus_current_adc:
        value: x_plus_current_raw & 0x3ff
      x_plus_temperature_adc:
        value: x_plus_temperature_raw & 0x3ff
      x_plus_temperature_c:
        value: 110.338 - 0.163 * x_plus_temperature_adc
        doc: table equation
      z_pair_voltage_adc:
        value: z_pair_voltage_raw & 0x3ff
      z_plus_current_adc:
        value: z_plus_current_raw & 0x3ff
      y_minus_current_adc:
        value: y_minus_current_raw & 0x3ff
      y_minus_temperature_adc:
        value: y_minus_temperature_raw & 0x3ff
      y_minus_temperature_c:
        value: 110.338 - 0.163 * y_minus_temperature_adc
        doc: table equation
      bat1_temperature_adc:
        value: bat1_temperature_raw & 0x3ff
      bat1_temperature_c:
        value: 131.6688244 - 0.325847181 * bat1_temperature_adc
        doc: table equation
      bat1_full_voltage_adc:
        value: bat1_full_voltage_raw & 0x3ff
      bat1_full_voltage_v:
        value: 10.53968 - 0.013973418 * bat1_full_voltage_adc
        doc: table equation
      bat0_temperature_adc:
        value: bat0_temperature_raw & 0x3ff
      bat0_temperature_c:
        value: 131.6688244 - 0.325847181 * bat0_temperature_adc
        doc: table equation
      bat0_full_voltage_adc:
        value: bat0_full_voltage_raw & 0x3ff
      bat0_full_voltage_v:
        value: 10.49099522 - 0.013623206 * bat0_full_voltage_adc
        doc: table equation
      z_minus_temperature_adc:
        value: z_minus_temperature_raw & 0x3ff
      z_minus_temperature_c:
        value: 110.338 - 0.163 * z_minus_temperature_adc
        doc: table equation
      z_minus_current_adc:
        value: z_minus_current_raw & 0x3ff
