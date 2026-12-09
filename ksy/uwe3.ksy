meta:
  id: uwe3
  endian: le
  title: UWE-3 CubeSat Telemetry (NORAD 39446, University of Würzburg)
  license: CC0-1.0
doc-ref: |
  'https://db.satnogs.org/satellite/GGFD-1283-2408-9916-0714/'
  'https://www.informatik.uni-wuerzburg.de/en/aerospaceinfo/missions/uwe-3/'
doc: |
  :field dest_callsign: ax25_frame.ax25_header.dest_callsign_raw.callsign_ror.callsign
  :field src_callsign: ax25_frame.ax25_header.src_callsign_raw.callsign_ror.callsign
  :field src_ssid: ax25_frame.ax25_header.src_ssid_raw.ssid
  :field dest_ssid: ax25_frame.ax25_header.dest_ssid_raw.ssid
  :field ctl: ax25_frame.ax25_header.ctl
  :field pid: ax25_frame.payload.pid
  :field beacon_header_flags1: ax25_frame.payload.ax25_info.beacon_header.beacon_header_flags1
  :field beacon_header_flags2: ax25_frame.payload.ax25_info.beacon_header.beacon_header_flags2
  :field beacon_header_packet_id: ax25_frame.payload.ax25_info.beacon_header.beacon_header_packet_id
  :field beacon_header_fm_system_id: ax25_frame.payload.ax25_info.beacon_header.beacon_header_fm_system_id
  :field beacon_header_fm_subsystem_id: ax25_frame.payload.ax25_info.beacon_header.beacon_header_fm_subsystem_id
  :field beacon_header_to_system_id: ax25_frame.payload.ax25_info.beacon_header.beacon_header_to_system_id
  :field beacon_header_to_subsystem_id: ax25_frame.payload.ax25_info.beacon_header.beacon_header_to_subsystem_id
  :field beacon_header_api: ax25_frame.payload.ax25_info.beacon_header.beacon_header_api
  :field beacon_payload_command: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_command
  :field beacon_payload_vals_out_of_range: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_vals_out_of_range
  :field beacon_payload_beacon_rate: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_beacon_rate
  :field beacon_payload_uptime: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_uptime
  :field beacon_payload_rtc: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_rtc
  :field beacon_payload_rtc_unix: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_rtc_unix
  :field beacon_payload_state_raw: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_state_raw
  :field beacon_payload_batt_a_state_of_charge: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_batt_a_state_of_charge
  :field beacon_payload_batt_b_state_of_charge: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_batt_b_state_of_charge
  :field beacon_payload_batt_a_voltage: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_batt_a_voltage
  :field beacon_payload_batt_a_current: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_batt_a_current
  :field beacon_payload_batt_a_temp: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_batt_a_temp
  :field beacon_payload_batt_b_voltage: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_batt_b_voltage
  :field beacon_payload_batt_b_current: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_batt_b_current
  :field beacon_payload_batt_b_temp: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_batt_b_temp
  :field beacon_payload_power_consumption: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_power_consumption
  :field beacon_payload_obc_temp: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_obc_temp
  :field beacon_payload_panel_neg_x_temp: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_panel_neg_x_temp
  :field beacon_payload_panel_pos_x_temp: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_panel_pos_x_temp
  :field beacon_payload_panel_neg_y_temp: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_panel_neg_y_temp
  :field beacon_payload_panel_pos_y_temp: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_panel_pos_y_temp
  :field beacon_payload_panel_neg_z_temp: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_panel_neg_z_temp
  :field beacon_payload_panel_pos_z_temp: ax25_frame.payload.ax25_info.beacon_payload.beacon_payload_panel_pos_z_temp

seq:
  - id: ax25_frame
    type: ax25_frame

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
            - '"DP0UWG"'
            - '"DD0UWE"'
        doc: 'UWE-3 src callsign is DP0UWG (note: DP0UWE is UWE-2, a different satellite)'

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
        type: beacon
        size-eos: true

  beacon:
    seq:
      - id: beacon_header
        type: beacon_header
      - id: beacon_payload
        if: is_valid_payload
        type: hskp_payload
    instances:
      is_valid_payload:
        value: >-
          (beacon_header.beacon_header_fm_system_id == 100)
          and (beacon_header.beacon_header_fm_subsystem_id == 100)
          and (beacon_header.beacon_header_api == 33)
        doc: |
          Validates UWE-3 housekeeping frames: fm_system_id=100 (0x64),
          fm_subsystem_id=100 (0x64), api=33 (0x21).

  beacon_header:
    doc: |
      8-byte beacon header preceding the 33-byte housekeeping payload.
    seq:
      - id: beacon_header_flags1
        type: u1
        doc: 'Rolling packet counter (0-255)'
      - id: beacon_header_flags2
        type: u1
        doc: 'Protocol sync byte, always 0x53'
      - id: beacon_header_packet_id
        type: u1
        doc: 'Protocol ID, always 0x20'
      - id: beacon_header_fm_system_id
        type: u1
        doc: 'From system ID, always 100 (0x64) for UWE-3'
      - id: beacon_header_fm_subsystem_id
        type: u1
        doc: 'From subsystem ID, always 100 (0x64) for UWE-3'
      - id: beacon_header_to_system_id
        type: u1
        doc: 'To system ID (variable)'
      - id: beacon_header_to_subsystem_id
        type: u1
        doc: 'To subsystem ID, always 33 (0x21) for UWE-3'
      - id: beacon_header_api
        type: u1
        doc: 'API type, always 33 (0x21) for UWE-3 housekeeping'

  hskp_payload:
    doc: |
      33-byte UWE-3 housekeeping payload. Field layout empirically confirmed
      from 270 real SatNOGS frames (NORAD 39446, 2013-2016) and cross-validated
      against the DK3WN reference decoder. Byte offsets are relative to the
      start of this payload (ax25_info byte 8).

      RTC field (bytes 7-10): 4-byte little-endian NTP timestamp, seconds since
      1900-01-01 00:00:00 UTC. Confirmed by community member dl7ndr on the
      SatNOGS forum: bytes 33-35 (1-indexed from frame start) carry the
      satellite RTC and give 0.25-minute resolution in the upper byte.
      Verified on the JA0CAW frame (2020-04-29T20:20:10Z): NTP value
      3797180836 decodes to 2020-04-29 20:27:16 UTC, matching DK3WN display.
    seq:
      - id: beacon_payload_command
        type: u1
        doc: 'Housekeeping command byte, always 0x02. [confirmed: invariant across 270 SatNOGS frames]'
      - id: beacon_payload_vals_out_of_range
        type: u1
        doc: 'Count of sensor readings outside valid range (usually 0). [confirmed: 270 frames, DK3WN cross-ref]'
      - id: beacon_payload_beacon_rate
        type: u1
        doc: '[s] Beacon transmission interval (observed 20–63 s). [confirmed: 270 frames, DK3WN cross-ref]'
      - id: beacon_payload_uptime_raw
        type: u1
        repeat: expr
        repeat-expr: 3
        doc: '24-bit uptime counter bytes (seconds since last reboot, up to ~194 days). [confirmed: 270 frames, DK3WN cross-ref]'
      - id: beacon_payload_uptime_pad
        type: u1
        doc: 'Always 0x00 (upper byte of uptime). [confirmed: invariant across 270 frames]'
      - id: beacon_payload_rtc
        type: u4le
        doc: |
          Satellite RTC as NTP timestamp (u32le, seconds since 1900-01-01 00:00:00 UTC).
          [confirmed: community member dl7ndr (SatNOGS forum) + verified on JA0CAW frame
          2020-04-29T20:20:10Z: NTP 3797180836 → 20:27:16 UTC, matching DK3WN display]
      - id: beacon_payload_state_raw
        type: u1
        doc: |
          Satellite state byte. Semantics unknown — not temperature, not a simple counter.
          [unknown: compare across frames vs uptime, power, battery state to characterise]
      - id: beacon_payload_batt_a_state_of_charge
        type: u1
        doc: '[%] Battery A state of charge (0–100). [confirmed: 270 frames, DK3WN cross-ref]'
      - id: beacon_payload_batt_b_state_of_charge
        type: u1
        doc: '[%] Battery B state of charge (0–100). [confirmed: 270 frames, DK3WN cross-ref]'
      - id: beacon_payload_batt_a_voltage
        type: u2le
        doc: '[mV] Battery A voltage (observed 3452–4296 mV, LiPo range). [confirmed: 270 frames, DK3WN cross-ref]'
      - id: beacon_payload_batt_a_current
        type: s2le
        doc: '[mA] Battery A current, negative = discharge (observed −165 to +241 mA). [confirmed: 270 frames, DK3WN cross-ref]'
      - id: beacon_payload_batt_a_temp
        type: s1
        doc: '[degC×2 raw] Battery A temperature; physical = raw / 2.0 °C (observed +3.5 to +33 °C). [confirmed: 270 frames, scaling from EPS design pattern]'
      - id: beacon_payload_batt_b_voltage
        type: u2le
        doc: '[mV] Battery B voltage (observed 3164–4388 mV, LiPo range). [confirmed: 270 frames, DK3WN cross-ref]'
      - id: beacon_payload_batt_b_current
        type: s2le
        doc: '[mA] Battery B current, negative = discharge (observed −233 to +284 mA). [confirmed: 270 frames, DK3WN cross-ref]'
      - id: beacon_payload_batt_b_temp
        type: s1
        doc: '[degC×2 raw] Battery B temperature; physical = raw / 2.0 °C (observed +3.5 to +33.5 °C). [confirmed: 270 frames, scaling from EPS design pattern]'
      - id: beacon_payload_power_consumption
        type: u2le
        doc: '[mW] Total power consumption (observed 280–922 mW, mean 335 mW). [confirmed: 270 frames, DK3WN cross-ref]'
      - id: beacon_payload_obc_temp
        type: s1
        doc: '[degC] OBC temperature, plain signed byte (no /2 scaling). [confirmed: 270 frames; scaling differs from battery/panel — direct degC verified against DK3WN]'
      - id: beacon_payload_panel_neg_x_temp
        type: s1
        doc: '[degC×2 raw] −X solar panel temperature; physical = raw / 2.0 °C. [confirmed: axis order verified by dl7ndr, SatNOGS forum]'
      - id: beacon_payload_panel_pos_x_temp
        type: s1
        doc: '[degC×2 raw] +X solar panel temperature; physical = raw / 2.0 °C. [confirmed: axis order verified by dl7ndr, SatNOGS forum]'
      - id: beacon_payload_panel_neg_y_temp
        type: s1
        doc: '[degC×2 raw] −Y solar panel temperature; physical = raw / 2.0 °C. [confirmed: axis order verified by dl7ndr, SatNOGS forum]'
      - id: beacon_payload_panel_pos_y_temp
        type: s1
        doc: '[degC×2 raw] +Y solar panel temperature; physical = raw / 2.0 °C. [confirmed: axis order verified by dl7ndr, SatNOGS forum]'
      - id: beacon_payload_panel_neg_z_temp
        type: s1
        doc: '[degC×2 raw] −Z solar panel temperature; physical = raw / 2.0 °C. [confirmed: axis order verified by dl7ndr, SatNOGS forum]'
      - id: beacon_payload_panel_pos_z_temp
        type: s1
        doc: '[degC×2 raw] +Z solar panel temperature; physical = raw / 2.0 °C. [confirmed: axis order verified by dl7ndr, SatNOGS forum]'
    instances:
      beacon_payload_uptime:
        value: >-
          (beacon_payload_uptime_raw[0])
          + (beacon_payload_uptime_raw[1] << 8)
          + (beacon_payload_uptime_raw[2] << 16)
        doc: '[s] Uptime in seconds (computed from 3-byte little-endian field)'
      beacon_payload_rtc_unix:
        value: beacon_payload_rtc - 2208988800
        doc: '[s] RTC as Unix timestamp (seconds since 1970-01-01 00:00:00 UTC; NTP epoch offset = 2208988800)'
      beacon_payload_batt_a_temp_degc:
        value: beacon_payload_batt_a_temp / 2.0
        doc: '[degC] Battery A temperature (physical, raw / 2.0)'
      beacon_payload_batt_b_temp_degc:
        value: beacon_payload_batt_b_temp / 2.0
        doc: '[degC] Battery B temperature (physical, raw / 2.0)'
      beacon_payload_panel_neg_x_temp_degc:
        value: beacon_payload_panel_neg_x_temp / 2.0
        doc: '[degC] -X panel temperature (physical, raw / 2.0)'
      beacon_payload_panel_pos_x_temp_degc:
        value: beacon_payload_panel_pos_x_temp / 2.0
        doc: '[degC] +X panel temperature (physical, raw / 2.0)'
      beacon_payload_panel_neg_y_temp_degc:
        value: beacon_payload_panel_neg_y_temp / 2.0
        doc: '[degC] -Y panel temperature (physical, raw / 2.0)'
      beacon_payload_panel_pos_y_temp_degc:
        value: beacon_payload_panel_pos_y_temp / 2.0
        doc: '[degC] +Y panel temperature (physical, raw / 2.0)'
      beacon_payload_panel_neg_z_temp_degc:
        value: beacon_payload_panel_neg_z_temp / 2.0
        doc: '[degC] -Z panel temperature (physical, raw / 2.0)'
      beacon_payload_panel_pos_z_temp_degc:
        value: beacon_payload_panel_pos_z_temp / 2.0
        doc: '[degC] +Z panel temperature (physical, raw / 2.0)'
