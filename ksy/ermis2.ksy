---
meta:
  id: ermis2
  title: ERMIS-2 (NORAD 68420) CSP telemetry frame, fields shown on air only
  endian: be

doc-ref: 'reports/ermis2.md (this repository)'
doc: |
  ERMIS-2 (NORAD 68420, NKUA / Hellenic Space Center, ESA-funded ERMIS
  mission), 401.25 MHz 9600 baud FSK, GomSpace AX100 Mode 5. No layout is
  published (none in gr-satellites, the satnogs-decoders tracker, or on
  the web, 2026-12-04). Every named field below was fixed from real
  SatNOGS frames against reception time, SGP4 or the IGRF-14 field; see
  reports/ermis2.md for the evidence. Everything else is unknown_<n>,
  n = first FRAME byte offset (0 = first CSP header byte), kept raw.

  Framing: a CSP v1 packet. Header 0x83878001 on every frame (prio 2,
  src 1, dst 24, dport 30, sport 0, CRC flag). The last 4 bytes are a
  CRC32C (Castagnoli, big-endian) over frame bytes 4..end-4 (the payload
  only, as libcsp does). Some SatNOGS stations deliver 4 more bytes: a
  second CRC32C over everything before it. Both CRCs stay inside the
  size-eos unknown tail of each body, so either form parses.

  Byte 5 selects the layout; the CSP packet length is fixed per value
  (1: 53 B, 3: 84, 5: 50, 6: 47, 7: 47, 8: 118, 9: 105, 10: 105, 11: 184,
  13: 170, 15: 127, 21: 23, 30: 55, 71: 45, 72: 77, 74: 22, 76: 27,
  100: 33, 105: 33, 106: 53). Type 13 was 186 B until 2026-09-26: the
  same bytes plus 16 zero bytes before the CRC. The types are sent in bursts every 10 s;
  every frame of a burst carries the same unix_time (bytes 11-14). In
  types 3, 13 and 15 the same word is 0, or (some Oct-Nov 2026 passes)
  an unchanging stamp hours to days older than reception.

  Named per type (offsets are frame bytes):
    6-11  uptime_s (17-20): seconds since boot. Each type's count runs
          off its own rate: the implied boots part by ~9 ppm of uptime
          (2-7 s after 0.7 Ms, 122 s after 14 Ms).
    1     unix_time_b (41-44); uptime_b_s (45-48), seconds since boot
          of a second clock (its boots: 2026-09-02, 09-16, 09-28, 11-06,
          11-18, 12-02; the last three within ~1 min of a types 6-11
          boot, the first three not).
    100   unix_time_b (21-24).
    71    WGS-84 latitude/longitude (deg) and height (m), float64.
    72    ECEF position (m) at 21-44 and velocity (m/s) at 49-72,
          float64. The state is a few seconds to ~25 min older than
          unix_time (it matches SGP4 at that earlier time to 0.14-0.5
          km). In a few mid-Nov 2026 passes it is wrong (off orbit, or
          20-470 km off), with no flag seen marking it.
    106   two 3-axis magnetometer readings in microtesla, float32, raw
          (each has its own constant offset of ~10 uT; after removing it
          |B| matches IGRF-14), axes of b = a permuted (x<->z, y flipped);
          unix_time_b (41-44).

  :field csp_priority: csp_header.priority
  :field csp_source: csp_header.source
  :field csp_destination: csp_header.destination
  :field csp_destination_port: csp_header.destination_port
  :field csp_source_port: csp_header.source_port
  :field csp_crc: csp_header.crc
  :field frame_type: frame_type
  :field unix_time: unix_time
  :field uptime_s: body.uptime_s
  :field unix_time_b: body.unix_time_b
  :field uptime_b_s: body.uptime_b_s
  :field latitude_deg: body.latitude_deg
  :field longitude_deg: body.longitude_deg
  :field height_m: body.height_m
  :field position_x_m: body.position_x_m
  :field position_y_m: body.position_y_m
  :field position_z_m: body.position_z_m
  :field velocity_x_m_s: body.velocity_x_m_s
  :field velocity_y_m_s: body.velocity_y_m_s
  :field velocity_z_m_s: body.velocity_z_m_s
  :field magnetic_field_a_x_ut: body.magnetic_field_a_x_ut
  :field magnetic_field_a_y_ut: body.magnetic_field_a_y_ut
  :field magnetic_field_a_z_ut: body.magnetic_field_a_z_ut
  :field magnetic_field_b_x_ut: body.magnetic_field_b_x_ut
  :field magnetic_field_b_y_ut: body.magnetic_field_b_y_ut
  :field magnetic_field_b_z_ut: body.magnetic_field_b_z_ut

seq:
  - id: csp_header
    type: csp_header
  - id: unknown_4
    type: u1
    doc: frame byte 4; 0x01 on every frame seen
  - id: frame_type
    type: u1
    doc: frame byte 5; selects layout and length
  - id: unknown_6
    size: 5
    doc: frame bytes 6-10; constant within each frame type
  - id: unix_time
    type: u4
    doc: frame bytes 11-14; unix seconds (types 3, 13, 15 - 0 or an older stamp)
  - id: unknown_15
    size: 2
    doc: frame bytes 15-16
  - id: body
    type:
      switch-on: frame_type
      cases:
        1: type_1
        6: uptime_body
        7: uptime_body
        8: uptime_body
        9: uptime_body
        10: uptime_body
        11: uptime_body
        71: type_71
        72: type_72
        100: type_100
        106: type_106
        _: unknown_body

types:
  csp_header:
    seq:
      - id: priority
        type: b2
      - id: source
        type: b5
      - id: destination
        type: b5
      - id: destination_port
        type: b6
      - id: source_port
        type: b6
      - id: reserved
        type: b4
      - id: hmac
        type: b1
      - id: xtea
        type: b1
      - id: rdp
        type: b1
      - id: crc
        type: b1

  unknown_body:
    seq:
      - id: unknown_17
        size-eos: true
        doc: frame byte 17 to the end, CRC32C(s) included

  uptime_body:
    doc: types 6-11
    seq:
      - id: uptime_s
        type: u4
        doc: frame bytes 17-20; seconds since boot
      - id: unknown_21
        size-eos: true
        doc: frame byte 21 to the end, CRC32C(s) included

  type_1:
    seq:
      - id: unknown_17
        size: 24
        doc: frame bytes 17-40
      - id: unix_time_b
        type: u4
        doc: frame bytes 41-44; unix seconds
      - id: uptime_b_s
        type: u4
        doc: frame bytes 45-48; seconds since boot
      - id: unknown_49
        size-eos: true
        doc: frame byte 49 to the end, CRC32C(s) included

  type_100:
    seq:
      - id: unknown_17
        size: 4
        doc: frame bytes 17-20
      - id: unix_time_b
        type: u4
        doc: frame bytes 21-24; unix seconds
      - id: unknown_25
        size-eos: true
        doc: frame byte 25 to the end, CRC32C(s) included

  type_71:
    seq:
      - id: latitude_deg
        type: f8
        doc: frame bytes 17-24; WGS-84 geodetic latitude, degrees
      - id: longitude_deg
        type: f8
        doc: frame bytes 25-32; longitude, degrees east
      - id: height_m
        type: f8
        doc: frame bytes 33-40; height above the WGS-84 ellipsoid, metres
      - id: unknown_41
        size-eos: true
        doc: frame byte 41 to the end, CRC32C(s) included

  type_72:
    seq:
      - id: unknown_17
        size: 4
        doc: frame bytes 17-20; 0, 1 or 13 in every frame seen
      - id: position_x_m
        type: f8
        doc: frame bytes 21-28; Earth-fixed (ECEF) x, metres
      - id: position_y_m
        type: f8
      - id: position_z_m
        type: f8
      - id: unknown_45
        size: 4
        doc: frame bytes 45-48; 0, 1 or 13, nearly always equal to bytes 17-20
      - id: velocity_x_m_s
        type: f8
        doc: frame bytes 49-56; Earth-fixed velocity x, m/s
      - id: velocity_y_m_s
        type: f8
      - id: velocity_z_m_s
        type: f8
      - id: unknown_73
        size-eos: true
        doc: frame byte 73 to the end, CRC32C(s) included

  type_106:
    seq:
      - id: magnetic_field_a_x_ut
        type: f4
        doc: frame bytes 17-20; raw magnetometer a, microtesla
      - id: magnetic_field_a_y_ut
        type: f4
      - id: magnetic_field_a_z_ut
        type: f4
      - id: magnetic_field_b_x_ut
        type: f4
        doc: frame bytes 29-32; raw magnetometer b, microtesla
      - id: magnetic_field_b_y_ut
        type: f4
      - id: magnetic_field_b_z_ut
        type: f4
      - id: unix_time_b
        type: u4
        doc: frame bytes 41-44; unix seconds
      - id: unknown_45
        size-eos: true
        doc: frame byte 45 to the end, CRC32C(s) included
