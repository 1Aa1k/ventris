---
meta:
  id: tigrisat
  title: TIGRISAT (NORAD 40043) AX.25 telemetry frame
  endian: le

doc-ref:
  - 'https://web.archive.org/web/20150305092143/http://www.tigrisatcubesat.com/telemetry.html'
  - 'https://www.dk3wn.info/files/tigrisat.zip'
  - 'https://www.satblog.info/category/tigrisat/'
  - 'https://network.satnogs.org/'
doc: |
  TIGRISAT (La Sapienza / Iraqi students, 3U CubeSat, NORAD 40043) 1k2 AFSK
  AX.25 UI frames, src HNATIG, dest CQ, PID 0xF0. The payload length names
  the block: 22 beacon text, 64 status, 100 sensors, 152 power (the four
  lengths the team's own decoder page accepted). Reverse engineered from
  real SatNOGS frames; reports/tigrisat-format.md holds the evidence for
  every named field. No document gives byte layouts or scalings, so every
  value is the raw integer as sent. Fields named st_unknown_NN, pw_unknown_NN
  and unknown_NN are unidentified
  and kept raw. Sensors field ORDER follows the DK3WN decoder's output
  labels (OBC time, gyro XYZ, magn XYZ, accel XYZ, CPU temp, FPGA temp);
  the byte layout and signedness are fitted to frames (LE spreads are
  narrow, BE spreads span the full 16-bit range). Some stations saved
  frames as hex text ("0x86 0xa2 ..."); telemetry/tigrisat_units.py prepare
  converts them to bytes before this parser runs.

  :field src_callsign: ax25_header.src_callsign_raw.callsign_ror.callsign
  :field dest_callsign: ax25_header.dest_callsign_raw.callsign_ror.callsign
  :field payload_len: payload_len
  :field beacon_text: payload.text
  :field st_unknown_00: payload.st_unknown_00
  :field st_unknown_01: payload.st_unknown_01
  :field st_unknown_02: payload.st_unknown_02
  :field st_unknown_03: payload.st_unknown_03
  :field st_unknown_04: payload.st_unknown_04
  :field st_unknown_05: payload.st_unknown_05
  :field st_unknown_06: payload.st_unknown_06
  :field st_unknown_07: payload.st_unknown_07
  :field st_unknown_08: payload.st_unknown_08
  :field st_unknown_09: payload.st_unknown_09
  :field st_unknown_10: payload.st_unknown_10
  :field st_unknown_11: payload.st_unknown_11
  :field st_unknown_12: payload.st_unknown_12
  :field st_unknown_13: payload.st_unknown_13
  :field st_unknown_14: payload.st_unknown_14
  :field st_unknown_15: payload.st_unknown_15
  :field st_unknown_16: payload.st_unknown_16
  :field st_unknown_17: payload.st_unknown_17
  :field st_unknown_18: payload.st_unknown_18
  :field st_unknown_19: payload.st_unknown_19
  :field st_unknown_20: payload.st_unknown_20
  :field st_unknown_21: payload.st_unknown_21
  :field st_unknown_43: payload.st_unknown_43
  :field st_unknown_47: payload.st_unknown_47
  :field st_unknown_48: payload.st_unknown_48
  :field st_unknown_49: payload.st_unknown_49
  :field obc_year: payload.obc_year
  :field obc_month: payload.obc_month
  :field obc_day: payload.obc_day
  :field obc_hour: payload.obc_hour
  :field obc_minute: payload.obc_minute
  :field obc_second: payload.obc_second
  :field gyro_x: payload.gyro_x
  :field gyro_y: payload.gyro_y
  :field gyro_z: payload.gyro_z
  :field magn_x: payload.magn_x
  :field magn_y: payload.magn_y
  :field magn_z: payload.magn_z
  :field accel_x: payload.accel_x
  :field accel_y: payload.accel_y
  :field accel_z: payload.accel_z
  :field temp_cpu_raw: payload.temp_cpu_raw
  :field temp_fpga_raw: payload.temp_fpga_raw
  :field pw_unknown_00: payload.pw_unknown_00
  :field pw_unknown_04: payload.pw_unknown_04
  :field pw_unknown_05: payload.pw_unknown_05
  :field pw_unknown_06: payload.pw_unknown_06
  :field pw_unknown_07: payload.pw_unknown_07
  :field pw_unknown_08: payload.pw_unknown_08
  :field pw_unknown_09: payload.pw_unknown_09
  :field pw_unknown_10: payload.pw_unknown_10
  :field pw_unknown_12: payload.pw_unknown_12
  :field pw_unknown_14: payload.pw_unknown_14
  :field pw_unknown_16: payload.pw_unknown_16
  :field pw_unknown_18: payload.pw_unknown_18
  :field pw_unknown_20: payload.pw_unknown_20
  :field pw_unknown_22: payload.pw_unknown_22
  :field pw_unknown_24: payload.pw_unknown_24
  :field pw_unknown_26: payload.pw_unknown_26
  :field pw_unknown_28: payload.pw_unknown_28
  :field pw_unknown_30: payload.pw_unknown_30
  :field pw_unknown_32: payload.pw_unknown_32
  :field pw_unknown_34: payload.pw_unknown_34
  :field pw_unknown_36: payload.pw_unknown_36
  :field pw_unknown_38: payload.pw_unknown_38
  :field pw_unknown_40: payload.pw_unknown_40
  :field pw_unknown_42: payload.pw_unknown_42
  :field pw_unknown_44: payload.pw_unknown_44
  :field pw_unknown_46: payload.pw_unknown_46
  :field pw_unknown_48: payload.pw_unknown_48
  :field pw_unknown_50: payload.pw_unknown_50
  :field pw_unknown_52: payload.pw_unknown_52
  :field pw_unknown_54: payload.pw_unknown_54
  :field pw_unknown_56: payload.pw_unknown_56
  :field pw_unknown_58: payload.pw_unknown_58
  :field pw_unknown_60: payload.pw_unknown_60
  :field pw_unknown_62: payload.pw_unknown_62
  :field pw_unknown_64: payload.pw_unknown_64
  :field pw_unknown_66: payload.pw_unknown_66
  :field pw_unknown_68: payload.pw_unknown_68
  :field pw_unknown_70: payload.pw_unknown_70
  :field pw_unknown_72: payload.pw_unknown_72
  :field pw_unknown_74: payload.pw_unknown_74
  :field pw_unknown_76: payload.pw_unknown_76
  :field pw_unknown_78: payload.pw_unknown_78
  :field pw_unknown_80: payload.pw_unknown_80
  :field pw_unknown_82: payload.pw_unknown_82
  :field pw_unknown_84: payload.pw_unknown_84
  :field pw_unknown_86: payload.pw_unknown_86
  :field pw_unknown_88: payload.pw_unknown_88
  :field pw_unknown_90: payload.pw_unknown_90
  :field pw_unknown_92: payload.pw_unknown_92
  :field pw_unknown_94: payload.pw_unknown_94
  :field pw_unknown_96: payload.pw_unknown_96
  :field pw_unknown_98: payload.pw_unknown_98
  :field pw_unknown_100: payload.pw_unknown_100
  :field pw_unknown_102: payload.pw_unknown_102
  :field pw_unknown_104: payload.pw_unknown_104
  :field pw_unknown_106: payload.pw_unknown_106

seq:
  - id: ax25_header
    type: ax25_header
  - id: payload
    size-eos: true
    type:
      switch-on: payload_len
      cases:
        22: beacon
        64: status
        100: sensors
        152: power

instances:
  payload_len:
    value: _io.size - 16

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
      - id: ctl
        type: u1
      - id: pid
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
  beacon:
    seq:
      - id: text
        type: str
        encoding: ASCII
        size: 22
  status:
    doc: >-
      64-byte status block. Only bytes 0, 3-7, 10, 16 and 47-49 have been
      seen to change; nothing is named (see the report).
    seq:
      - id: st_unknown_00
        type: u1
      - id: st_unknown_01
        type: u1
      - id: st_unknown_02
        type: u1
      - id: st_unknown_03
        type: u1
      - id: st_unknown_04
        type: u1
      - id: st_unknown_05
        type: u1
      - id: st_unknown_06
        type: u1
      - id: st_unknown_07
        type: u1
      - id: st_unknown_08
        type: u1
      - id: st_unknown_09
        type: u1
      - id: st_unknown_10
        type: u1
      - id: st_unknown_11
        type: u1
      - id: st_unknown_12
        type: u1
      - id: st_unknown_13
        type: u1
      - id: st_unknown_14
        type: u1
      - id: st_unknown_15
        type: u1
      - id: st_unknown_16
        type: u1
      - id: st_unknown_17
        type: u1
      - id: st_unknown_18
        type: u1
      - id: st_unknown_19
        type: u1
      - id: st_unknown_20
        type: u1
      - id: st_unknown_21
        type: u1
      - id: st_unknown_22_raw
        size: 21
        doc: bytes 22-42, observed constant
      - id: st_unknown_43
        type: u1
      - id: st_unknown_44_raw
        size: 3
        doc: bytes 44-46, observed constant
      - id: st_unknown_47
        type: u1
      - id: st_unknown_48
        type: u1
      - id: st_unknown_49
        type: u1
      - id: st_unknown_50_raw
        size: 14
        doc: bytes 50-63, observed constant
  sensors:
    doc: >-
      100-byte sensors block. A snapshot taken at the OBC time in bytes 0-5,
      re-sent unchanged for weeks to months. Bytes 28-99 were zero in every
      sample.
    seq:
      - id: obc_year
        type: u1
        doc: year - 2000 when the clock is set (0xa5, 0x96 seen when not)
      - id: obc_month
        type: u1
      - id: obc_day
        type: u1
      - id: obc_hour
        type: u1
      - id: obc_minute
        type: u1
      - id: obc_second
        type: u1
      - id: gyro_x
        type: s2
      - id: gyro_y
        type: s2
      - id: gyro_z
        type: s2
      - id: magn_x
        type: s2
      - id: magn_y
        type: s2
      - id: magn_z
        type: s2
      - id: accel_x
        type: s2
      - id: accel_y
        type: s2
      - id: accel_z
        type: s2
      - id: temp_cpu_raw
        type: u2
        doc: raw count, scaling unknown
      - id: temp_fpga_raw
        type: u2
        doc: raw count, scaling unknown
      - id: unknown_28_raw
        size: 72
  power:
    doc: >-
      152-byte power block. Bytes 10-105 are big-endian 16-bit words, nearly
      all within the 10-bit range 0-1023 (ADC counts) with 0xc000 at 74 and
      106; which word is which channel is not established. All raw.
    seq:
      - id: pw_unknown_00
        type: u4le
        doc: >-
          bytes 0-3; the same three bytes as status bytes 47-49 in
          reverse order in every paired sample, meaning unknown
      - id: pw_unknown_04
        type: u1
      - id: pw_unknown_05
        type: u1
      - id: pw_unknown_06
        type: u1
      - id: pw_unknown_07
        type: u1
      - id: pw_unknown_08
        type: u1
      - id: pw_unknown_09
        type: u1
      - id: pw_unknown_10
        type: u2be
      - id: pw_unknown_12
        type: u2be
      - id: pw_unknown_14
        type: u2be
      - id: pw_unknown_16
        type: u2be
      - id: pw_unknown_18
        type: u2be
      - id: pw_unknown_20
        type: u2be
      - id: pw_unknown_22
        type: u2be
      - id: pw_unknown_24
        type: u2be
      - id: pw_unknown_26
        type: u2be
      - id: pw_unknown_28
        type: u2be
      - id: pw_unknown_30
        type: u2be
      - id: pw_unknown_32
        type: u2be
      - id: pw_unknown_34
        type: u2be
      - id: pw_unknown_36
        type: u2be
      - id: pw_unknown_38
        type: u2be
      - id: pw_unknown_40
        type: u2be
      - id: pw_unknown_42
        type: u2be
      - id: pw_unknown_44
        type: u2be
      - id: pw_unknown_46
        type: u2be
      - id: pw_unknown_48
        type: u2be
      - id: pw_unknown_50
        type: u2be
      - id: pw_unknown_52
        type: u2be
      - id: pw_unknown_54
        type: u2be
      - id: pw_unknown_56
        type: u2be
      - id: pw_unknown_58
        type: u2be
      - id: pw_unknown_60
        type: u2be
      - id: pw_unknown_62
        type: u2be
      - id: pw_unknown_64
        type: u2be
      - id: pw_unknown_66
        type: u2be
      - id: pw_unknown_68
        type: u2be
      - id: pw_unknown_70
        type: u2be
      - id: pw_unknown_72
        type: u2be
      - id: pw_unknown_74
        type: u2be
      - id: pw_unknown_76
        type: u2be
      - id: pw_unknown_78
        type: u2be
      - id: pw_unknown_80
        type: u2be
      - id: pw_unknown_82
        type: u2be
      - id: pw_unknown_84
        type: u2be
      - id: pw_unknown_86
        type: u2be
      - id: pw_unknown_88
        type: u2be
      - id: pw_unknown_90
        type: u2be
      - id: pw_unknown_92
        type: u2be
      - id: pw_unknown_94
        type: u2be
      - id: pw_unknown_96
        type: u2be
      - id: pw_unknown_98
        type: u2be
      - id: pw_unknown_100
        type: u2be
      - id: pw_unknown_102
        type: u2be
      - id: pw_unknown_104
        type: u2be
      - id: pw_unknown_106
        type: u2be
      - id: pw_unknown_108_raw
        size: 44
        doc: bytes 108-151, all zero in every sample
