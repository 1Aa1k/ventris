---
meta:
  id: suomi100
  title: Suomi 100 (NORAD 43804) CSP beacon frame
  endian: be
  bit-endian: be

doc-ref:
  - 'https://github.com/daniestevez/gr-satellites/blob/cb5d0fca22ed439e9ce029516b755491a57c5764/python/telemetry/suomi100.py'
  - 'https://github.com/daniestevez/gr-satellites/blob/cb5d0fca22ed439e9ce029516b755491a57c5764/python/telemetry/csp.py'
  - 'https://en.wikipedia.org/wiki/Cubesat_Space_Protocol'
  - 'https://github.com/libcsp/libcsp'
doc: |
  Suomi 100 (Aalto University CubeSat, NORAD 43804) 9k6 telemetry frame as
  SatNOGS stores it after the AX100 ASM+Golay deframer: a 32-bit CSP v1
  header, one beacon (type 0 or type 1), then a 4-byte CSP CRC32C
  (Castagnoli) of everything before it. The layout is taken from the
  gr-satellites suomi100 parser (GPL-3.0-or-later, D. Estevez); no vendor
  document is public. Real frames carry 4 bytes between the beacon and the
  CRC that no source describes (kept as trailer, not decoded). The CRC is
  checked by telemetry/suomi100_units.py check_crc32c, not here: a frame
  that fails it must be dropped by the caller. Field values are raw
  integers as transmitted; the parser applies no scaling and none is
  published. Onboard timestamps are raw unix-second counters of the
  satellite clock (they read as year 2068 in real frames) and are not
  wall time.

  :field csp_priority: csp_header.priority
  :field csp_source: csp_header.source
  :field csp_destination: csp_header.destination
  :field csp_destination_port: csp_header.destination_port
  :field csp_source_port: csp_header.source_port
  :field csp_reserved: csp_header.reserved
  :field csp_fragmentation: csp_header.fragmentation
  :field csp_hmac: csp_header.hmac
  :field csp_xtea: csp_header.xtea
  :field csp_rdp: csp_header.rdp
  :field csp_crc: csp_header.crc
  :field beacon_type: beacon_type
  :field b0_eps_timestamp: beacon0.eps.timestamp
  :field b0_eps_pv_v_1: beacon0.eps.pv_v_1
  :field b0_eps_pv_v_2: beacon0.eps.pv_v_2
  :field b0_eps_pv_v_3: beacon0.eps.pv_v_3
  :field b0_eps_batt_v: beacon0.eps.batt_v
  :field b0_eps_output_cur_1: beacon0.eps.output_cur_1
  :field b0_eps_output_cur_2: beacon0.eps.output_cur_2
  :field b0_eps_output_cur_3: beacon0.eps.output_cur_3
  :field b0_eps_output_cur_4: beacon0.eps.output_cur_4
  :field b0_eps_output_cur_5: beacon0.eps.output_cur_5
  :field b0_eps_output_cur_6: beacon0.eps.output_cur_6
  :field b0_eps_output_cur_7: beacon0.eps.output_cur_7
  :field b0_eps_pv_cur_1: beacon0.eps.pv_cur_1
  :field b0_eps_pv_cur_2: beacon0.eps.pv_cur_2
  :field b0_eps_pv_cur_3: beacon0.eps.pv_cur_3
  :field b0_eps_batt_in_cur: beacon0.eps.batt_in_cur
  :field b0_eps_batt_out_cur: beacon0.eps.batt_out_cur
  :field b0_eps_temp_1: beacon0.eps.temp_1
  :field b0_eps_temp_2: beacon0.eps.temp_2
  :field b0_eps_temp_3: beacon0.eps.temp_3
  :field b0_eps_temp_4: beacon0.eps.temp_4
  :field b0_eps_temp_5: beacon0.eps.temp_5
  :field b0_eps_temp_6: beacon0.eps.temp_6
  :field b0_eps_batt_mode: beacon0.eps.batt_mode
  :field b0_com_timestamp: beacon0.com.timestamp
  :field b0_com_temp_1: beacon0.com.temp_1
  :field b0_com_temp_2: beacon0.com.temp_2
  :field b0_com_rssi: beacon0.com.rssi
  :field b0_com_rferr: beacon0.com.rferr
  :field b0_com_rssi_bgnd: beacon0.com.rssi_bgnd
  :field b0_obc_timestamp: beacon0.obc.timestamp
  :field b0_obc_cur_1: beacon0.obc.cur_1
  :field b0_obc_cur_2: beacon0.obc.cur_2
  :field b0_obc_cur_3: beacon0.obc.cur_3
  :field b0_obc_cur_4: beacon0.obc.cur_4
  :field b0_obc_cur_5: beacon0.obc.cur_5
  :field b0_obc_cur_6: beacon0.obc.cur_6
  :field b0_obc_temp_1: beacon0.obc.temp_1
  :field b0_obc_temp_2: beacon0.obc.temp_2
  :field b1_eps_timestamp: beacon1.eps.timestamp
  :field b1_eps_wdt_i2c: beacon1.eps.wdt_i2c
  :field b1_eps_wdt_gnd: beacon1.eps.wdt_gnd
  :field b1_eps_boot_count: beacon1.eps.boot_count
  :field b1_eps_wdt_i2c_count: beacon1.eps.wdt_i2c_count
  :field b1_eps_wdt_gnd_count: beacon1.eps.wdt_gnd_count
  :field b1_eps_wdt_csp_count_1: beacon1.eps.wdt_csp_count_1
  :field b1_eps_wdt_csp_count_2: beacon1.eps.wdt_csp_count_2
  :field b1_eps_wdt_csp_1: beacon1.eps.wdt_csp_1
  :field b1_eps_wdt_csp_2: beacon1.eps.wdt_csp_2
  :field b1_eps_boot_cause: beacon1.eps.boot_cause
  :field b1_eps_latchup_1: beacon1.eps.latchup_1
  :field b1_eps_latchup_2: beacon1.eps.latchup_2
  :field b1_eps_latchup_3: beacon1.eps.latchup_3
  :field b1_eps_latchup_4: beacon1.eps.latchup_4
  :field b1_eps_latchup_5: beacon1.eps.latchup_5
  :field b1_eps_latchup_6: beacon1.eps.latchup_6
  :field b1_eps_out_val_1: beacon1.eps.out_val_1
  :field b1_eps_out_val_2: beacon1.eps.out_val_2
  :field b1_eps_out_val_3: beacon1.eps.out_val_3
  :field b1_eps_out_val_4: beacon1.eps.out_val_4
  :field b1_eps_out_val_5: beacon1.eps.out_val_5
  :field b1_eps_out_val_6: beacon1.eps.out_val_6
  :field b1_eps_out_val_7: beacon1.eps.out_val_7
  :field b1_eps_out_val_8: beacon1.eps.out_val_8
  :field b1_eps_ppt_mode: beacon1.eps.ppt_mode
  :field b1_com_timestamp: beacon1.com.timestamp
  :field b1_com_tx_duty: beacon1.com.tx_duty
  :field b1_com_total_tx_count: beacon1.com.total_tx_count
  :field b1_com_total_rx_count: beacon1.com.total_rx_count
  :field b1_com_total_tx_bytes: beacon1.com.total_tx_bytes
  :field b1_com_total_rx_bytes: beacon1.com.total_rx_bytes
  :field b1_com_boot_count: beacon1.com.boot_count
  :field b1_com_boot_cause: beacon1.com.boot_cause
  :field b1_com_tx_bytes: beacon1.com.tx_bytes
  :field b1_com_rx_bytes: beacon1.com.rx_bytes
  :field b1_com_config: beacon1.com.config
  :field b1_com_tx_count: beacon1.com.tx_count
  :field b1_com_rx_count: beacon1.com.rx_count
  :field b1_obc_timestamp: beacon1.obc.timestamp
  :field b1_obc_pwr_1: beacon1.obc.pwr_1
  :field b1_obc_pwr_2: beacon1.obc.pwr_2
  :field b1_obc_pwr_3: beacon1.obc.pwr_3
  :field b1_obc_pwr_4: beacon1.obc.pwr_4
  :field b1_obc_pwr_5: beacon1.obc.pwr_5
  :field b1_obc_pwr_6: beacon1.obc.pwr_6
  :field b1_obc_sw_count: beacon1.obc.sw_count
  :field b1_obc_filesystem: beacon1.obc.filesystem
  :field b1_obc_boot_count: beacon1.obc.boot_count
  :field b1_obc_boot_cause: beacon1.obc.boot_cause
  :field b1_obc_clock: beacon1.obc.clock
  :field crc32c_received: crc32c_received

seq:
  - id: csp_header
    type: csp_header_t
  - id: beacon_type
    type: u1
    valid:
      any-of: [0, 1]
  - id: beacon0
    type: beacon0_t
    if: beacon_type == 0
  - id: beacon1
    type: beacon1_t
    if: beacon_type == 1
  - id: trailer
    size: _io.size - _io.pos - 4
  - id: crc32c_received
    type: u4

types:
  csp_header_t:
    doc: 'CSP v1 header, 32 bits (gr-satellites csp.py CSPHeader).'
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
        type: b3
      - id: fragmentation
        type: b1
      - id: hmac
        type: b1
      - id: xtea
        type: b1
      - id: rdp
        type: b1
      - id: crc
        type: b1
  beacon0_t:
    seq:
      - id: eps
        type: b0_eps
      - id: com
        type: b0_com
      - id: obc
        type: b0_obc
  b0_eps:
    seq:
      - id: timestamp
        type: u4
      - id: pv_v_1
        type: u2
      - id: pv_v_2
        type: u2
      - id: pv_v_3
        type: u2
      - id: batt_v
        type: u2
      - id: output_cur_1
        type: u2
      - id: output_cur_2
        type: u2
      - id: output_cur_3
        type: u2
      - id: output_cur_4
        type: u2
      - id: output_cur_5
        type: u2
      - id: output_cur_6
        type: u2
      - id: output_cur_7
        type: u2
      - id: pv_cur_1
        type: u2
      - id: pv_cur_2
        type: u2
      - id: pv_cur_3
        type: u2
      - id: batt_in_cur
        type: u2
      - id: batt_out_cur
        type: u2
      - id: temp_1
        type: u2
      - id: temp_2
        type: u2
      - id: temp_3
        type: u2
      - id: temp_4
        type: u2
      - id: temp_5
        type: u2
      - id: temp_6
        type: u2
      - id: batt_mode
        type: u1
  b0_com:
    seq:
      - id: timestamp
        type: u4
      - id: temp_1
        type: s2
      - id: temp_2
        type: s2
      - id: rssi
        type: s2
      - id: rferr
        type: s2
      - id: rssi_bgnd
        type: s2
  b0_obc:
    seq:
      - id: timestamp
        type: u4
      - id: cur_1
        type: u2
      - id: cur_2
        type: u2
      - id: cur_3
        type: u2
      - id: cur_4
        type: u2
      - id: cur_5
        type: u2
      - id: cur_6
        type: u2
      - id: temp_1
        type: s2
      - id: temp_2
        type: s2
  beacon1_t:
    seq:
      - id: eps
        type: b1_eps
      - id: com
        type: b1_com
      - id: obc
        type: b1_obc
  b1_eps:
    seq:
      - id: timestamp
        type: u4
      - id: wdt_i2c
        type: u4
      - id: wdt_gnd
        type: u4
      - id: boot_count
        type: u4
      - id: wdt_i2c_count
        type: u4
      - id: wdt_gnd_count
        type: u4
      - id: wdt_csp_count_1
        type: u4
      - id: wdt_csp_count_2
        type: u4
      - id: wdt_csp_1
        type: u1
      - id: wdt_csp_2
        type: u1
      - id: boot_cause
        type: u1
      - id: latchup_1
        type: u2
      - id: latchup_2
        type: u2
      - id: latchup_3
        type: u2
      - id: latchup_4
        type: u2
      - id: latchup_5
        type: u2
      - id: latchup_6
        type: u2
      - id: out_val_1
        type: u1
      - id: out_val_2
        type: u1
      - id: out_val_3
        type: u1
      - id: out_val_4
        type: u1
      - id: out_val_5
        type: u1
      - id: out_val_6
        type: u1
      - id: out_val_7
        type: u1
      - id: out_val_8
        type: u1
      - id: ppt_mode
        type: u1
  b1_com:
    seq:
      - id: timestamp
        type: u4
      - id: tx_duty
        type: u1
      - id: total_tx_count
        type: u4
      - id: total_rx_count
        type: u4
      - id: total_tx_bytes
        type: u4
      - id: total_rx_bytes
        type: u4
      - id: boot_count
        type: u2
      - id: boot_cause
        type: u4
      - id: tx_bytes
        type: u4
      - id: rx_bytes
        type: u4
      - id: config
        type: u1
      - id: tx_count
        type: u4
      - id: rx_count
        type: u4
  b1_obc:
    seq:
      - id: timestamp
        type: u4
      - id: pwr_1
        type: u1
      - id: pwr_2
        type: u1
      - id: pwr_3
        type: u1
      - id: pwr_4
        type: u1
      - id: pwr_5
        type: u1
      - id: pwr_6
        type: u1
      - id: sw_count
        type: u2
      - id: filesystem
        type: u1
      - id: boot_count
        type: u2
      - id: boot_cause
        type: u4
      - id: clock
        type: u4
