---
meta:
  id: csc1
  title: CSC-1 (NORAD 58022) AX.25 telemetry frame, fields shown on air only
  endian: le

doc-ref: 'reports/csc1.md (this repository)'
doc: |
  CSC-1 (NORAD 58022, ISISpace), 401.175 MHz BPSK 1200 baud G3RUH, AX.25
  UI frames CSC1-0 -> CSC1-1. No layout is published (operator: "AX.25
  BPSK G3RUH 1200 baud" only, community.libre.space t/10895). Every named
  field below was fixed from real SatNOGS frames, against reception time,
  SGP4 Earth shadow or the IGRF-14 field; see reports/csc1.md for the
  evidence. Everything else is unknown_<n>, n = first FRAME byte offset
  (0 = first byte of the AX.25 header), kept as raw bytes.

  Frame byte 16 selects the layout; the frame length is fixed per value
  (1: 177 B, 2: 115, 3: 161, 4: 158, 5: 178, 10: 119, 0: 24, 11: 23),
  except type 1, which was 137 B in the 2023-12 and 2024-03 frames (same
  ticks/uptime/unix fields). About 30 rarer values (8, 22, 23, 118,
  128-176) appear in a few frames each and are left raw.
  Types 1-5 and 10 share uptime_s (frame bytes 35-38) and unix_time
  (39-42). Types 1-5 also carry ticks_10s (18-21); type 10 has something
  else there. Type 5 carries two geomagnetic field vectors in tesla, same
  axes, at frame bytes 44-55 and 56-67 (float32 x3 each).

  Seen on air but NOT named (not proven): type-5 float32 pair at frame
  bytes 69-76 reads exactly 0.0 while SGP4 puts the satellite in Earth
  shadow (537 of 540 frames agree; the 3 others within 15 s of the
  computed edge or in one pass), switching at the computed edge in 5
  passes that cross it. What the values mean is not shown (a Sun
  direction reading failed an attitude-free test), so it stays inside
  unknown_68.

  :field dest_callsign: ax25_header.dest_callsign_raw.callsign_ror.callsign
  :field dest_ssid: ax25_header.dest_ssid
  :field src_callsign: ax25_header.src_callsign_raw.callsign_ror.callsign
  :field src_ssid: ax25_header.src_ssid
  :field ctl: ax25_header.ctl
  :field pid: ax25_header.pid
  :field frame_type: frame_type
  :field ticks_10s: body.ticks_10s
  :field uptime_s: body.common.uptime_s
  :field unix_time: body.common.unix_time
  :field magnetic_field_a_x_t: body.magnetic_field_a_x_t
  :field magnetic_field_a_y_t: body.magnetic_field_a_y_t
  :field magnetic_field_a_z_t: body.magnetic_field_a_z_t
  :field magnetic_field_b_x_t: body.magnetic_field_b_x_t
  :field magnetic_field_b_y_t: body.magnetic_field_b_y_t
  :field magnetic_field_b_z_t: body.magnetic_field_b_z_t

seq:
  - id: ax25_header
    type: ax25_header
  - id: frame_type
    type: u1
    doc: frame byte 16; selects layout and length
  - id: unknown_17
    type: u1
    doc: frame byte 17 (bits 136-143); 0 on every frame seen
  - id: body
    type:
      switch-on: frame_type
      cases:
        1: hk_frame
        2: hk_frame
        3: hk_frame
        4: hk_frame
        5: type5_frame
        10: type10_frame
        _: raw_frame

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
            - '"CSC1  "'

  common:
    doc: frame bytes 22-43, shared by types 1-5 and 10
    seq:
      - id: unknown_22
        size: 13
        doc: frame bytes 22-34 (bits 176-279)
      - id: uptime_s
        type: u4
        doc: |
          frame bytes 35-38. Seconds since onboard boot: +1.00 per unix
          second inside passes (0 decreases), resets at reboots seen as
          jumps in implied boot time (unix_time - uptime_s).
      - id: unix_time
        type: u4
        doc: |
          frame bytes 39-42. Onboard clock, Unix seconds UTC: median 5 s
          before the SatNOGS reception time (94% within 10 s); runs several minutes slow
          after some reboots until corrected.
      - id: unknown_43
        size: 1
        doc: frame byte 43 (bits 344-351)

  hk_frame:
    seq:
      - id: ticks_10s
        type: u4
        doc: |
          frame bytes 18-21. Counts 10 s periods: 0.1000-0.1001 per
          second of reception time between passes weeks apart; kept
          across most reboots that reset uptime_s, restarted 3 times seen
          (zero near 2023-12-22, 2024-03-29, 2024-06-22, 2025-01-28).
      - id: common
        type: common
      - id: unknown_44
        size-eos: true
        doc: frame bytes 44 to end

  type5_frame:
    seq:
      - id: ticks_10s
        type: u4
        doc: frame bytes 18-21, as in hk_frame
      - id: common
        type: common
      - id: magnetic_field_a_x_t
        type: f4
        doc: |
          frame bytes 44-47. With y and z: a geomagnetic field vector in
          tesla, |B| / IGRF-14 |B| at the SGP4 position median 1.01,
          within-pass r 0.60 (423 frames, 67 passes). Same axes as magnetic_field_b (median 4 deg
          apart); a noisier copy (raw vs filtered, or a second sensor:
          not settled).
      - id: magnetic_field_a_y_t
        type: f4
        doc: frame bytes 48-51
      - id: magnetic_field_a_z_t
        type: f4
        doc: frame bytes 52-55
      - id: magnetic_field_b_x_t
        type: f4
        doc: |
          frame bytes 56-59. With y and z: a geomagnetic field vector in
          tesla, |B| / IGRF-14 |B| median 0.984, within-pass r 0.89.
          Body axes and whether measured or an onboard model value are
          not settled.
      - id: magnetic_field_b_y_t
        type: f4
        doc: frame bytes 60-63
      - id: magnetic_field_b_z_t
        type: f4
        doc: frame bytes 64-67
      - id: unknown_68
        size-eos: true
        doc: frame bytes 68-177

  type10_frame:
    seq:
      - id: unknown_18
        size: 4
        doc: frame bytes 18-21 (bits 144-175); not the 10 s counter here
      - id: common
        type: common
      - id: unknown_44
        size-eos: true
        doc: frame bytes 44-118

  raw_frame:
    seq:
      - id: unknown_18
        size-eos: true
        doc: frame bytes 18 to end, layout not examined per type
