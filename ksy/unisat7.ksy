---
meta:
  id: unisat7
  title: UNISAT-7 (NORAD 47945) AX.25 telemetry frame, fields shown on air only
  endian: le

doc-ref: 'reports/unisat7.md (this repository)'
doc: |
  UNISAT-7 (NORAD 47945, 2021-022P, GAUSS Srl), 437.425 MHz 9k6 FSK G3RUH,
  AX.25 UI frames II0US -> CQ. No UniSat-7 layout is published
  (gr-satellites UNISAT-7.yml is "telemetry: ax25" only; nothing in
  satnogs-decoders or from GAUSS). The packet header follows the published
  UniSat-6 family ("US6" sync, packet index, packet type, payloadSize,
  rebootCounter, uptime ms, time; GAUSS 2014 radio amateur page and
  satnogs-decoders us6.ksy), but the UniSat-6 layout does NOT fit as is:
  the index is big-endian at frame byte 21 (UniSat-6: little-endian right
  after the sync) and the time fields sit in packet type 51 only. Every
  named field below was fixed from real SatNOGS frames against reception
  time and reboots; see reports/unisat7.md for the evidence. Everything
  else is unknown_<n>, n = first FRAME byte offset (0 = first byte of the
  AX.25 header), kept as raw bytes.

  Two kinds of frame: the 8-byte ASCII beacon "UniSat-7" (24 B frames,
  the analogue of the UniSat-6 "UNISAT-6" beacon) and "US7" packets.
  Frame byte 23 is the packet type (50-55, sent in rotation) and fixes
  the length (50: 32 B, 51: 45, 52: 117, 53: 194, 54: 215, 55: 83);
  frame byte 24 is the payload size, len - 25 in every frame seen.

  Seen on air but NOT named (not proven): in types 53 and 54 the u16le
  words at frame bytes 25, 27, 29 (about 306 in SGP4 Earth shadow, 1000-
  6000 sunlit) and 33, 35, 37 (near 0 in shadow, hundreds sunlit) switch
  with the computed shadow (AUC 0.93-1.0); their triplet norm is not
  constant (CV 0.35), so a Sun-vector or solar-panel reading is not shown
  and they stay inside unknown_25. No int16 or float32 triplet tracks the
  IGRF-14 field (best r 0.22). Type 55 payloads are all zero.

  :field dest_callsign: ax25_header.dest_callsign_raw.callsign_ror.callsign
  :field dest_ssid: ax25_header.dest_ssid
  :field src_callsign: ax25_header.src_callsign_raw.callsign_ror.callsign
  :field src_ssid: ax25_header.src_ssid
  :field ctl: ax25_header.ctl
  :field pid: ax25_header.pid
  :field sync: sync
  :field packet_index: body.packet_index
  :field packet_type: body.packet_type
  :field payload_size: body.payload_size
  :field uptime_ms: body.payload.uptime_ms
  :field clock_s: body.payload.clock_s
  :field reboot_count: body.payload.reboot_count
  :field beacon_text: body.beacon_text

seq:
  - id: ax25_header
    type: ax25_header
  - id: sync
    type: str
    encoding: ASCII
    size: 3
    doc: frame bytes 16-18; "US7" for packets, "Uni" for the text beacon
  - id: body
    type:
      switch-on: sync
      cases:
        '"US7"': us7_packet
        '"Uni"': text_beacon
        _: raw_frame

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
            - '"CQ    "'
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
            - '"II0US "'
  text_beacon:
    seq:
      - id: beacon_rest
        type: str
        encoding: ASCII
        size: 5
        valid:
          any-of:
            - '"Sat-7"'
        doc: frame bytes 19-23
    instances:
      beacon_text:
        value: '"Uni" + beacon_rest'
  us7_packet:
    seq:
      - id: unknown_19
        size: 2
        doc: frame bytes 19-20 (bits 152-167); 00 00 in every frame seen
      - id: packet_index
        type: u2be
        doc: |
          frame bytes 21-22, big-endian. +1 per packet: median 7.5 s per
          step inside passes, 7.28-7.31 s per step between passes of one
          boot hours to days apart; every decrease between passes (20 of
          20) falls where type 51 shows a reboot, none inside one boot.
      - id: packet_type
        type: u1
        doc: frame byte 23; 50-55, fixes the frame length
      - id: payload_size
        type: u1
        doc: frame byte 24; bytes after it (len - 25 in every frame)
      - id: payload
        size: payload_size
        type:
          switch-on: packet_type
          cases:
            51: type51_payload
            _: raw_payload
  type51_payload:
    seq:
      - id: uptime_ms
        type: u4
        doc: |
          frame bytes 25-28. Milliseconds since onboard boot: about 1000
          per second, restarts at every reboot together with packet_index
          and reboot_count; runs 1.0039-1.0044 ms/1000 per clock_s second
          inside one boot (an onboard clock about 0.4% fast).
      - id: clock_s
        type: u4
        doc: |
          frame bytes 29-32. Seconds counter that keeps running across
          reboots: 0.99997 s per second of SatNOGS reception time over
          138 days (2026-07..12), reception time minus clock_s stays
          669,728,105-669,728,460 s. The epoch is not shown, so this is
          not decoded as a date.
      - id: reboot_count
        type: u2
        doc: |
          frame bytes 33-34. +1 exactly where uptime_ms shows a reboot
          between passes, unchanged where it does not (68 of 68 pass
          pairs, 497-540 seen). UniSat-6 has rebootCounter u16 just
          before uptime.
      - id: unknown_35
        size-eos: true
        doc: frame bytes 35-44
  raw_payload:
    seq:
      - id: unknown_25
        size-eos: true
        doc: frame bytes 25 to end, packet types 50, 52-55, layout not shown
  raw_frame:
    seq:
      - id: unknown_19
        size-eos: true
        doc: frame bytes 19 to end
