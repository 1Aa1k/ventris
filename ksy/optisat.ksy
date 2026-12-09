meta:
  id: optisat
  title: OPTISAT (2026-067C) AX.25 telemetry beacon
  endian: le
doc-ref: |
  https://github.com/BramVH98/optisat-telemetry
doc: |
  :field dest_callsign: ax25_header.dest_callsign_raw.callsign_ror.callsign
  :field src_callsign: ax25_header.src_callsign_raw.callsign_ror.callsign
  :field battery_voltage_mv: battery_voltage_mv
  :field unknown_const_a: unknown_const_a
  :field frame_type: frame_type
  :field current_ma: current_ma
  :field unknown_const_b: unknown_const_b
  :field unknown_const_c: unknown_const_c
  :field reserved_block_1: reserved_block_1
  :field padding_1: padding_1
  :field reserved_block_2: reserved_block_2
  :field sentinel_1: sentinel_1
  :field unknown_a1: unknown_a1
  :field tag_marker_1: tag_marker_1
  :field unknown_b1: unknown_b1
  :field unknown_c1: unknown_c1
  :field unknown_d1: unknown_d1
  :field temp_1_raw: temp_1_raw
  :field padding_2: padding_2
  :field reserved_block_3: reserved_block_3
  :field unknown_a2: unknown_a2
  :field tag_marker_2: tag_marker_2
  :field unknown_b2: unknown_b2
  :field unknown_c2: unknown_c2
  :field unknown_d2: unknown_d2
  :field unknown_e2: unknown_e2
  :field temp_2_raw: temp_2_raw
  :field padding_3: padding_3
  :field reserved_block_4: reserved_block_4
  :field unknown_f1: unknown_f1
  :field unknown_h1: unknown_h1
  :field unknown_g1: unknown_g1
  :field unknown_i1: unknown_i1
  :field temp_3_raw: temp_3_raw
  :field padding_end: padding_end

seq:
  - id: ax25_header
    type: ax25_header

  - id: battery_voltage_mv
    type: u2
    doc: Battery/bus voltage in millivolts

  - id: unknown_const_a
    type: u1

  - id: frame_type
    type: u1
    doc: "0x33 = full telemetry, 0x80 = identity beacon (spells 'Endurosat'), 0x83 = sparse/status frame"

  - id: current_ma
    type: u2
    doc: Bus/subsystem current draw in milliamps

  - id: unknown_const_b
    type: u1
  - id: unknown_const_c
    type: u1

  - id: reserved_block_1
    size: 3
    doc: "Constant 00 03 0D - possible tag/type marker, unconfirmed"

  - id: padding_1
    size: 13
    doc: Always zero

  - id: reserved_block_2
    size: 4
    doc: "Constant 59 00 01 0D - possible channel/tag ID, unconfirmed"

  - id: sentinel_1
    size: 4
    doc: "Constant FE FF FF FF - possibly int32 -2, unconfirmed"

  - id: unknown_a1
    type: u1
    doc: Varies 7-219, weak correlation with temp_1 - meaning unknown

  - id: tag_marker_1
    type: u1
    doc: Always 0x3E - structural marker, meaning unknown

  - id: unknown_b1
    type: u1
  - id: unknown_c1
    type: u1
  - id: unknown_d1
    type: u1

  - id: temp_1_raw
    type: u1
    doc: Temperature sensor 1, raw value (range 58-73)

  - id: padding_2
    size: 2

  - id: reserved_block_3
    size: 5
    doc: "Constant 03 5B 00 01 08 - possible channel/tag ID, unconfirmed"

  - id: unknown_a2
    type: u1
    doc: Structurally paired with unknown_a1

  - id: tag_marker_2
    type: u1
    doc: Always 0x3E, second occurrence

  - id: unknown_b2
    type: u1
  - id: unknown_c2
    type: u1
  - id: unknown_d2
    type: u1
  - id: unknown_e2
    type: u1
    doc: Extra byte present in this sub-block only - structural asymmetry, unexplained

  - id: temp_2_raw
    type: u1
    doc: Temperature sensor 2, raw value (range 160-201, corr=0.97 with temp_1)

  - id: padding_3
    size: 1

  - id: reserved_block_4
    size: 4
    doc: "Constant 5D 00 01 06 - possible channel/tag ID, unconfirmed"

  - id: unknown_f1
    type: u1
    doc: Range 11-239, weak correlation with temp_1 - meaning unknown

  - id: unknown_h1
    type: u1
    doc: "Two distinct values (0x3C/0x3D) - meaning unknown"

  - id: unknown_g1
    type: u1
    doc: "Range 0-236, mostly zero - unconfirmed hypothesis: sun sensor (near-zero in eclipse, higher in sunlight)"

  - id: unknown_i1
    type: u1
    doc: "Two distinct values (0/1) - meaning unknown"

  - id: temp_3_raw
    type: u1
    doc: Temperature sensor 3, raw value (range 86-129, corr=0.94 with temp_1)

  - id: padding_end
    size: 1

types:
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
        valid:
          any-of:
            - '"ESGS01"'
            - '"ABCDEF"'

  ssid_mask:
    seq:
      - id: ssid_mask
        type: u1
    instances:
      ssid:
        value: (ssid_mask & 0x0f) >> 1