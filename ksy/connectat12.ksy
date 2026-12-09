---
meta:
  id: connectat12
  title: Connecta T1.2 (NORAD 55012) AX.25 telemetry frame, fields shown on air only
  endian: le

doc-ref: 'reports/connecta-t12.md (this repository)'
doc: |
  Connecta T1.2 (NORAD 55012, 2023-001D, Plan-S, Turkiye), 401.525 MHz
  GFSK 4k8, AX.25 UI frames CONT12 -> PLANS1, no FCS in the demod files.
  No Connecta T1.2 layout is published: SatNOGS DB lists no decoder,
  gr-satellites has no Connecta file, and satnogs-decoders connectat11.ksy
  (Connecta T1.1, no spec cited) accepts only CONT11 and needs a 32 B
  beacon header. Every named field below was fixed from real SatNOGS
  frames against reception time, SGP4 Earth shadow and IGRF-14; see
  reports/connecta-t12.md for the evidence.

  The info field is byte-stuffed on board: 0x5C 0x61 = 0x0A, 0x5C 0x64 =
  0x0D, 0x5C 0x5C = 0x5C (raw 0x0A / 0x0D never occur; with this map every
  time word lands within 300 s of reception, with the 0x61/0x64 roles
  swapped 5 do not). The process routine satnogsdecoders.process.
  plans_unescape undoes it. Frames are cut at a fixed raw length (93 B for
  the 0x0100 records), so each escape shortens the decoded tail by a byte.

  Offsets in names are DECODED payload offsets: 0 = first byte after the
  16-byte AX.25 header, after unescaping. Everything not named is
  unknown_<n>, kept as raw bytes, except the sun-gated words in subtype 1,
  which are typed (u16) but not named: their link to sunlight is shown,
  their quantity is not.

  Three record kinds, by the first two payload bytes: 0x0100 (fixed
  records with a subtype byte at payload 8: 0, 1 or 2, sent in turn with
  a sequence byte at payload 4), 0x0101 (variable length, 19-40 B
  decoded, no field proven) and the ASCII text "ISTIKBAL GOKLERDEDIR!
  MUSTAFA KEMAL ATATURK".

  :field dest_callsign: ax25_header.dest_callsign_raw.callsign_ror.callsign
  :field dest_ssid: ax25_header.dest_ssid
  :field src_callsign: ax25_header.src_callsign_raw.callsign_ror.callsign
  :field src_ssid: ax25_header.src_ssid
  :field ctl: ax25_header.ctl
  :field pid: ax25_header.pid
  :field record_kind: payload.record_kind
  :field sequence: payload.body.sequence
  :field subtype: payload.body.subtype
  :field unix_time: payload.body.record.unix_time
  :field unix_time_50: payload.body.record.unix_time_50
  :field seconds_counter: payload.body.record.seconds_counter
  :field uptime_s: payload.body.record.uptime_s
  :field mag_field_0: payload.body.record.mag_field_0
  :field mag_field_1: payload.body.record.mag_field_1
  :field mag_field_2: payload.body.record.mag_field_2
  :field text: payload.body.text

seq:
  - id: ax25_header
    type: ax25_header
  - id: payload
    size-eos: true
    process: satnogsdecoders.process.plans_unescape
    type: payload

types:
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
            - '"PLANS1"'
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
            - '"CONT12"'

  payload:
    seq:
      - id: record_kind
        type: u2be
        doc: payload 0-1; 0x0100 fixed records, 0x0101 short records, 0x4953 "IS" text
      - id: body
        type:
          switch-on: record_kind
          cases:
            0x0100: fixed_record
            0x4953: text_record
            _: raw_record

  fixed_record:
    seq:
      - id: unknown_2
        size: 2
        doc: 87 04 in every frame seen
      - id: sequence
        type: u1
        doc: |
          payload 4; +1 per record within a pass across subtypes (wraps,
          e.g. 127 -> 89; the wrap rule is not known)
      - id: unknown_5
        size: 3
        doc: 00 01 03 in every frame seen
      - id: subtype
        type: u1
        doc: payload 8; 0, 1 or 2
      - id: record
        type:
          switch-on: subtype
          cases:
            0: subtype_0
            1: subtype_1
            2: subtype_2
            _: raw_record

  subtype_0:
    seq:
      - id: unknown_9
        size: 37
        doc: payload 9-45; 3c 0f 6a cc 00 at 41-45 in every frame seen
      - id: unix_time
        type: u4
        doc: payload 46; seconds since 1970, within 300 s of reception in 65/65 frames
      - id: unix_time_50
        type: u4
        doc: |
          payload 50; a unix time constant within a pass, 0.05-12 days before
          unix_time; what event it stamps is not known
      - id: unknown_54
        size: 4
      - id: seconds_counter
        type: u4
        doc: |
          payload 58; +1 per second of reception time inside a pass; in 2026
          frames it equals unix_time - unix_time_50 - about 279 s
      - id: unknown_62
        size-eos: true

  subtype_1:
    seq:
      - id: unknown_9
        size: 9
      - id: unix_time
        type: u4
        doc: payload 18; seconds since 1970, onboard clock (drifts up to -159 s)
      - id: uptime_s
        type: u4
        doc: |
          payload 22; seconds since boot: unix_time - uptime_s is constant
          within a pass and steps to a later date at each reboot
      - id: unknown_26
        size: 16
      - id: unknown_42
        type: u2
        doc: sun-gated, 366-374 in SGP4 Earth shadow, thousands sunlit
      - id: unknown_44
        type: u2
        doc: sun-gated, 393-398 in shadow
      - id: unknown_46
        type: u2
        doc: sun-gated, 456 in shadow (AUC 1.0 per pass)
      - id: unknown_48
        type: u2
        doc: sun-gated, 384-393 in shadow
      - id: unknown_50
        size-eos: true

  subtype_2:
    seq:
      - id: unknown_9
        size: 36
      - id: mag_field_0
        type: s2
        doc: |
          payload 45; magnetometer axis, ~10.2 nT per count. The norm of
          mag_field_0..2 tracks the IGRF-14 field at the SGP4 position
          (r = 0.992, 37 frames, 18 passes). Axis order and sign unknown.
          All three read 0 in the 2025-12 frames and in every frame from
          2026-07 on (nonzero again in 2026-03).
      - id: mag_field_1
        type: s2
        doc: payload 47
      - id: mag_field_2
        type: s2
        doc: payload 49
      - id: unknown_51
        size-eos: true

  text_record:
    seq:
      - id: text_rest
        type: strz
        encoding: ASCII
        size-eos: true
        doc: NUL-terminated
    instances:
      text:
        value: '"IS" + text_rest'

  raw_record:
    seq:
      - id: unknown
        size-eos: true
