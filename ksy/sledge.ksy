---
meta:
  id: sledge
  title: SLEDGE decoder struct
  endian: be
doc: |
  :field dest_callsign: ax25_frame.ax25_header.dest_callsign_raw.callsign_ror.callsign
  :field src_callsign: ax25_frame.ax25_header.src_callsign_raw.callsign_ror.callsign
  :field src_ssid: ax25_frame.ax25_header.src_ssid_raw.ssid
  :field dest_ssid: ax25_frame.ax25_header.dest_ssid_raw.ssid
  :field ctl: ax25_frame.ax25_header.ctl
  :field pid: ax25_frame.payload.pid
  :field adcs_mode: ax25_frame.payload.ax25_info.first_block.data.mode_word.adcs_mode
  :field adcs_control_mode: ax25_frame.payload.ax25_info.first_block.data.mode_word.adcs_control_mode
  :field adcs_determination_mode: ax25_frame.payload.ax25_info.first_block.data.mode_word.adcs_determination_mode
  :field eps_timestamp: ax25_frame.payload.ax25_info.first_block.data.eps_timestamp
  :field eps_switch_1: ax25_frame.payload.ax25_info.first_block.data.eps_switch_1
  :field eps_switch_2: ax25_frame.payload.ax25_info.first_block.data.eps_switch_2
  :field eps_switch_3: ax25_frame.payload.ax25_info.first_block.data.eps_switch_3
  :field eps_switch_4: ax25_frame.payload.ax25_info.first_block.data.eps_switch_4
  :field eps_switch_5: ax25_frame.payload.ax25_info.first_block.data.eps_switch_5
  :field eps_switch_6: ax25_frame.payload.ax25_info.first_block.data.eps_switch_6
  :field eps_switch_7: ax25_frame.payload.ax25_info.first_block.data.eps_switch_7
  :field eps_switch_8: ax25_frame.payload.ax25_info.first_block.data.eps_switch_8
  :field eps_switch_9: ax25_frame.payload.ax25_info.first_block.data.eps_switch_9
  :field eps_current_1: ax25_frame.payload.ax25_info.first_block.data.eps_current_1
  :field eps_current_2: ax25_frame.payload.ax25_info.first_block.data.eps_current_2
  :field eps_current_3: ax25_frame.payload.ax25_info.first_block.data.eps_current_3
  :field eps_current_4: ax25_frame.payload.ax25_info.first_block.data.eps_current_4
  :field eps_current_5: ax25_frame.payload.ax25_info.first_block.data.eps_current_5
  :field eps_current_6: ax25_frame.payload.ax25_info.first_block.data.eps_current_6
  :field eps_current_7: ax25_frame.payload.ax25_info.first_block.data.eps_current_7
  :field eps_current_8: ax25_frame.payload.ax25_info.first_block.data.eps_current_8
  :field eps_current_9: ax25_frame.payload.ax25_info.first_block.data.eps_current_9
  :field bat1_pack_voltage: ax25_frame.payload.ax25_info.eps_block2.bat1_pack_voltage
  :field bat1_temp1: ax25_frame.payload.ax25_info.eps_block2.bat1_temp1
  :field bat1_temp2: ax25_frame.payload.ax25_info.eps_block2.bat1_temp2
  :field bat2_pack_voltage: ax25_frame.payload.ax25_info.eps_block2.bat2_pack_voltage
  :field bat2_temp1: ax25_frame.payload.ax25_info.eps_block2.bat2_temp1
  :field bat2_temp2: ax25_frame.payload.ax25_info.eps_block2.bat2_temp2
  :field uhf_antenna_deployed: ax25_frame.payload.ax25_info.eps_block2.uhf_antenna_deployed
  :field solar_panel1_deployed: ax25_frame.payload.ax25_info.eps_block2.solar_panel1_deployed
  :field solar_panel2_deployed: ax25_frame.payload.ax25_info.eps_block2.solar_panel2_deployed

  SLEDGE (O&B Space), UHF downlink 401.775 MHz, 19k2 GFSK, AX.25 UI frames
  (G3RUH). The AX.25 information field carries one block of a longer
  telemetry packet: a 4-byte header, up to 65 data bytes and an 8-byte
  trailer (block byte offset, total packet length). The first block
  (offset 0) carries the packet header and is decoded by packet type; the
  second block of the 136-byte EPS packet (offset 65) is decoded by its
  offset and total length. Other blocks are kept as raw bytes.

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
        doc: 'Repeater flag is set if the LSB of the SSID byte is 0'
      - id: ctl
        type: u1

  repeater:
    seq:
      - id: rpt_instance
        type: repeaters
        repeat: until
        repeat-until: ((_.rpt_ssid_raw.ssid_mask & 0x1) == 0x1)
        doc: 'Repeat until no repeater flag is set'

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

  i_frame:
    seq:
      - id: pid
        type: u1
      - id: ax25_info
        size-eos: true

  ui_frame:
    seq:
      - id: pid
        type: u1
      - id: ax25_info
        size-eos: true
        type: sledge_block

  sledge_block:
    seq:
      - id: body
        size-eos: true
    instances:
      header_flags:
        pos: 3
        type: u1
        if: _io.size >= 4
      is_block:
        value: _io.size >= 12 and (header_flags & 0x10) != 0
        doc: 'Frames without the block flag (short command replies) are left as raw bytes'
      block_offset:
        pos: _io.size - 8
        type: u4
        if: is_block
        doc: 'Byte offset of this block within the telemetry packet'
      block_total:
        pos: _io.size - 4
        type: u4
        if: is_block
        doc: 'Total length of the telemetry packet in bytes'
      first_block:
        pos: 4
        size: _io.size - 12
        type: packet_head
        if: is_block and block_offset == 0
      eps_block2:
        pos: 4
        size: _io.size - 12
        type: apid_f1_block2
        if: is_block and block_offset == 65 and block_total == 136

  packet_head:
    doc: 'First block of a telemetry packet: 16-byte packet header, then application data'
    seq:
      - id: reserved_1
        type: b5
      - id: apid
        type: b11
      - id: reserved_2
        size: 14
      - id: data
        size-eos: true
        type:
          switch-on: apid
          cases:
            0xe0: apid_e0
            0xf1: apid_f1

  apid_e0:
    seq:
      - id: reserved_1
        size: 16
      - id: mode_word
        type: mode_word
      - id: reserved_2
        size-eos: true

  mode_word:
    seq:
      - id: adcs_control_mode
        type: b4
      - id: adcs_mode
        type: b4
        enum: adcs_mode
      - id: reserved_1
        type: b4
      - id: adcs_determination_mode
        type: b4
      - id: reserved_2
        type: b16

  apid_f1:
    seq:
      - id: eps_timestamp
        type: f8le
        doc: 'Unix time [s]'
      - id: eps_switch_1
        type: u1
        enum: switch_state
      - id: eps_switch_2
        type: u1
        enum: switch_state
      - id: eps_switch_3
        type: u1
        enum: switch_state
      - id: eps_switch_4
        type: u1
        enum: switch_state
      - id: eps_switch_5
        type: u1
        enum: switch_state
      - id: eps_switch_6
        type: u1
        enum: switch_state
      - id: eps_switch_7
        type: u1
        enum: switch_state
      - id: eps_switch_8
        type: u1
        enum: switch_state
      - id: eps_switch_9
        type: u1
        enum: switch_state
      - id: reserved_1
        size: 1
      - id: eps_current_1
        type: u2le
        doc: '[mA]'
      - id: eps_current_2
        type: u2le
        doc: '[mA]'
      - id: eps_current_3
        type: u2le
        doc: '[mA]'
      - id: eps_current_4
        type: u2le
        doc: '[mA]'
      - id: eps_current_5
        type: u2le
        doc: '[mA]'
      - id: eps_current_6
        type: u2le
        doc: '[mA]'
      - id: eps_current_7
        type: u2le
        doc: '[mA]'
      - id: eps_current_8
        type: u2le
        doc: '[mA]'
      - id: eps_current_9
        type: u2le
        doc: '[mA]'
      - id: reserved_2
        size-eos: true

  apid_f1_block2:
    doc: 'Second block (bytes 65..129) of the 136-byte EPS packet'
    seq:
      - id: reserved_1
        size: 3
      - id: bat1_pack_voltage
        type: f4le
        doc: '[V]'
      - id: reserved_2
        size: 12
      - id: bat1_temp1_raw
        type: s2le
      - id: bat1_temp2_raw
        type: s2le
      - id: reserved_3
        size: 16
      - id: bat2_pack_voltage
        type: f4le
        doc: '[V]'
      - id: reserved_4
        size: 12
      - id: bat2_temp1_raw
        type: s2le
      - id: bat2_temp2_raw
        type: s2le
      - id: uhf_antenna_deployed
        type: u1
        enum: deploy_state
      - id: solar_panel1_deployed
        type: u1
        enum: deploy_state
      - id: solar_panel2_deployed
        type: u1
        enum: deploy_state
      - id: reserved_5
        size-eos: true
    instances:
      bat1_temp1:
        value: bat1_temp1_raw * 0.1
        doc: '[degC]'
      bat1_temp2:
        value: bat1_temp2_raw * 0.1
        doc: '[degC]'
      bat2_temp1:
        value: bat2_temp1_raw * 0.1
        doc: '[degC]'
      bat2_temp2:
        value: bat2_temp2_raw * 0.1
        doc: '[degC]'

enums:
  switch_state:
    0: 'off'
    1: 'on'
  deploy_state:
    0: stowed
    1: deployed
  adcs_mode:
    0: hw_test
    1: no_control
    2: detumbling
    3: const_spin
    4: sun_capture
    5: sun_3d
    6: vvlh_rpy
    7: gps_pointing
    8: target_tracking
    9: inertial_pointing
    10: detumbling_gyro
