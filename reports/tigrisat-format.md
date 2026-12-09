# TIGRISAT (NORAD 40043) frame format, reverse engineered

Decoder: `ksy/tigrisat.ksy`. Prep, gate and field list: `telemetry/tigrisat_units.py`.
Tests: `tests/test_tigrisat.py` (28 real frames in `tests/fixtures/tigrisat_frames.json`).
Dashboard: Grafana dashboard JSON in `grafana/dashboards/tigrisat.json`.

No document publishes TIGRISAT's byte layout or any scaling. Every value is stored as the raw
integer that was sent. No unit and no scaling is applied anywhere, so none is fitted or assumed.
A field gets a name only where the frames show a behaviour or correlation that supports it.
Everything else keeps its byte offset (`st_unknown_NN`, `pw_unknown_NN`, `unknown_NN_raw`).

## Method

1. **Sample.** `telemetry/tigrisat_sample.py` sampled SatNOGS Network observations with
   `status=good`. Data is CC BY-SA 4.0. The sampler sends at most 1 request every 5 s and
   honours `Retry-After` on 429.
   - Dense phase: 3 whole recent passes.
   - Spread phase: 2 observations per calendar quarter from 2014-Q3 to 2026-Q3 (run in three passes after 429 stops), from distinct
     stations, 8 demod files each.
   - Frame time is the demod file's timestamp.
   - Outputs: `out/tigrisat/frames*.json`, `out/tigrisat/sample.log`, `out/tigrisat/sample_gap.log` (local run output, not included in this repository).
2. **Group by length.** Frames were grouped by payload length after the 16-byte AX.25 header.
   Distinct payloads were deduplicated, because blocks are re-sent unchanged for months.
3. **Field order.** It comes from the output labels of DK3WN's TIGRISAT decoder (`tigrisat.zip`),
   read by static string inspection. The program was never executed. Its conversion formulas were
   not recovered, so no scaling comes from it.
4. **Byte layout and signedness.** Fitted to the frames: endianness by spread, dates by agreement
   with the reception time.

## Frame

| Offset | Size | Field | Type | Evidence | Confidence |
|---|---|---|---|---|---|
| 0 | 7 | dest_callsign / ssid | AX.25 address | Reads `CQ`; ssid byte `0x60`. 19 of 585 frames carry `0x44` in the last callsign byte (reads `CQ   "`). | high |
| 7 | 7 | src_callsign / ssid | AX.25 address | `HNATIG` on 583 of 585 frames; 2 read `HNATHG` (single bit flip) and are rejected by `check_struct`. | high |
| 14 | 1 | ctl | u1 | Always `0x03` (UI). | high |
| 15 | 1 | pid | u1 | Always `0xF0`. | high |
| 16 | n | payload | by length | n = 22, 64, 100 or 152. | high |

Other frames seen in the sample:
- 17-byte frames: a valid header plus a single `0x00`. There are 218, all from 2020-12 on.
- 3 frames shorter than 16 bytes, which are noise.

Both kinds are counted as bad and never stored.

**Hex-text files.** Some 2017-2018 stations saved frames as ASCII hex (`0x86 0xa2 ...`).
- Zero is written `0`, and single digits are unpadded (`0x3`).
- `prepare()` converts them to bytes.
- It bounds the token count first and raises on any token that is not `0`, `0xH` or `0xHH`.

## Block occurrence (sample)

| Period | Blocks heard |
|---|---|
| 2014-Q3 to 2017-Q2 | no demod files on SatNOGS |
| 2017 | sensors (100) only |
| 2018 to 2020-06 | beacon, status, sensors, power |
| 2020-12 to 2024-09 | 17-byte frames only |
| 2024-12 | beacon, status, 17-byte frames |
| 2025 | beacon, status, sensors (2025-03, 2025-06), power (2025-03), 17-byte frames |
| 2026-03 to 2026-12 | beacon, status, 17-byte frames |

Last distinct payload seen: sensors 2025-06-28, power 2025-03-31, status 2026-12-02.

Two frames in 2025 (18 and 20 bytes, 2025-06-30 and 2025-09-27) do not carry the TIGRISAT
AX.25 header. They are noise or another transmitter in the same pass and are not decoded.

## Beacon (payload 22)

| Offset | Size | Field | Type | Evidence | Confidence |
|---|---|---|---|---|---|
| 0 | 22 | beacon_text | ASCII | Always `TIGRISAT ABACUS BEACON`. | high |

## Sensors (payload 100)

There are 7 distinct blocks from 2017-2020, plus 2 from 2025 (see "2025 blocks" below). The
ranges in this table are from the 7 older blocks. Each one was re-sent for weeks or months, so these are stored
snapshots, not live readings.

| Offset | Size | Field | Type | Evidence | Confidence |
|---|---|---|---|---|---|
| 0 | 1 | obc_year | u1, years since 2000 | Bytes 0-5 read as YY MM DD hh mm ss give a valid date and time on all 7 blocks. In the 6 blocks with a sane year, that date is at or before the reception time and in the reception year. One block (2019-09) has year `0xA5`, which looks like an unset clock. | high |
| 1 | 1 | obc_month | u1 | as above | high |
| 2 | 1 | obc_day | u1 | as above | high |
| 3 | 1 | obc_hour | u1 | as above | high |
| 4 | 1 | obc_minute | u1 | as above | high |
| 5 | 1 | obc_second | u1 | as above | high |
| 6 | 2 | gyro_x | s2 LE | Label order. LE range -437..-341; BE range -29954..20990. | medium |
| 8 | 2 | gyro_y | s2 LE | LE 440..489; BE -18431..-5887. | medium |
| 10 | 2 | gyro_z | s2 LE | LE -126..46; BE -32001..11776. | medium |
| 12 | 2 | magn_x | s2 LE | LE -907..-645. | medium |
| 14 | 2 | magn_y | s2 LE | LE -762..-404. | medium |
| 16 | 2 | magn_z | s2 LE | LE 91..693. The vector magnitude stays at 872-1253 counts across 7 blocks while the components swing, which fits a field vector seen by a tumbling satellite. | medium |
| 18 | 2 | accel_x | s2 LE | LE 4..5. | medium |
| 20 | 2 | accel_y | s2 LE | LE -3..-1. | medium |
| 22 | 2 | accel_z | s2 LE | LE 3..4. All three axes sit near zero, as expected in free fall. | medium |
| 24 | 2 | temp_cpu_raw | u2 LE | LE 64..176, always a multiple of 8. No scaling is known. | medium |
| 26 | 2 | temp_fpga_raw | u2 LE | LE 48..176, always a multiple of 8. | medium |
| 28 | 72 | unknown_28_raw | bytes | All zero in every block. | - |

OBC time against reception time:

| Received (UTC) | OBC time (YY-MM-DD hh:mm:ss) |
|---|---|
| 2017-09-30 03:34 | 17-05-19 21:27:48 |
| 2018-03-31 11:45 | 18-03-22 13:05:21 |
| 2018-06-30 20:09 | 18-06-29 23:57:16 |
| 2018-09-30 19:25 | 18-09-26 21:59:36 |
| 2019-09-30 23:11 | (0xA5)-12-18 11:20:58 |
| 2020-03-31 20:59 | 20-02-23 19:41:44 |
| 2020-06-30 23:49 | 20-06-27 06:26:54 |
| 2025-03-31 | 25-03-30 03:26:25 |
| 2025-06-28 | 25-06-13 16:17:21 |

**2025 blocks.** Both 2025 sensors blocks give a valid OBC date before the reception time and
in the reception year, the same check the older blocks pass. Their magnetometer readings are
(-638, -798, 1091) and (-795, -333, 410), magnitudes 1495 and 954 counts. The first one is
outside the 872-1253 magnitude range and the magn_z range of the older blocks, so those ranges
are not limits of the field. The 4 new 2024-2025 status blocks are within 1-3 bytes of an older
status block. The 2025-03 status block carries `D7 E7 51` at bytes 47-49, and the 2025-03-31
power block starts `51 E7 D7`, so the reversal holds there too. The 2025 power block
keeps the triple pattern, with words 605 and 604 in the ~605 cluster.

**Why little-endian.** Each LE word keeps a narrow, stable range across three years. The same
bytes read BE jump across the full 16-bit range. The accelerometer LE values of ±5 read BE as
256-multiples (768, 1024, 1280), which are the low byte shifted up.

**Medium confidence.** The order rests on DK3WN's labels and the ranges. No independent decoder
output exists to check the values one by one.

## Status (payload 64)

There are 12 distinct blocks (5 before 2024). The DK3WN decoder labels this block as "Operation Mode" plus ten
on/off flags:
- Gyroscope, Magnetometer, Temperature uC, Temperature FPGA, FPGA
- SubSystem Power, Coil Power
- Payload CPU, Payload Camera, Payload SBand TX

**Bytes stored:** 0-21, 43 and 47-49. All of them stay `st_unknown_NN`, because no byte-to-label
mapping can be proven from two states.

Two states are seen. They differ at bytes 0, 3-7, 10 and 16:

| Byte | State A | State B |
|---|---|---|
| 0 | `0x33` | `0x13` |
| 3-7 | `01` each | `00` each |
| 10 | `0x05` | `0x01` |
| 16 | `0x02` | `0x01` |

Byte 15 is `0x00` in every block except state-B blocks from 2025-06-30, 2025-09-27, 2025-09-30
and 2026-06-29, where it is `0x02`.

- **When each state appears.** State A appears only in passes that also downlinked sensors or
  power blocks (2018-06, 2019-09). State B appears only in passes with beacon and status only
  (2019-06, 2024-12, 2025-06-30 to 2026-12). In 2025, state A came with sensors or power
  blocks on 2025-03-31 and 2025-06-28. One exception: the 8 sampled frames of the 2025-03-20
  pass hold state A and beacons only, but 8 frames are a small part of a pass, so sensors or
  power blocks may have gone out in that pass unsampled. Bytes 3-7 switching together fits a run of subsystem on/off flags. That is
  a candidate reading, not a proven one.
- **Constant bytes.** 8 = `0xFF`, 12 = `0x01`, 17 = `0x01`, 18 = `0xA0`, 20 = `0xFF`,
  21 = `0xF0`, 43 = `0x20`.
- **Zero bytes.** 22-42 and 50-63 are always zero (kept as raw byte runs).
- **Bytes 47-49:**
  - 2018-2019: `9F B7 D3` and `1F B7 D3`.
  - 2026-12-01: `D7 B7 51`. 2026-12-02: `D7 E7 51`. Byte 48 rose by `0x30` in a day.
  - 2024-2026 status blocks also carry `D2 A5 51`, `96 A7 51`, `D6 F7 51`, `D6 A5 51`,
    `96 B7 51` and `D6 F5 51`. No power block was captured with these values reversed.
  - The power block's bytes 0-2 hold the same three bytes reversed (`D3 B7 9F` / `D3 B7 1F`,
    and `51 E7 D7` in 2025-03),
    so it is one value sent in both blocks. Its meaning is not identified.

## Power (payload 152)

There are 9 distinct blocks, 2018-06 to 2020-03. DK3WN's decoder shows 14 power labels, but
none could be tied to an offset. **All power fields stay unknown.**

| Offset | Size | Field | Type | Evidence | Confidence |
|---|---|---|---|---|---|
| 0 | 4 | pw_unknown_00 | u4 LE | `0x009FB7D3` / `0x001FB7D3`: the status bytes 47-49 value (see above). | layout only |
| 4 | 1 | pw_unknown_04 | u1 | Always 0. | - |
| 5 | 1 | pw_unknown_05 | u1 | Always 0. | - |
| 6 | 1 | pw_unknown_06 | u1 | Varies widely between blocks. | - |
| 7 | 1 | pw_unknown_07 | u1 | 3 or 4. | - |
| 8 | 1 | pw_unknown_08 | u1 | `0x7F` or `0xFF`. | - |
| 9 | 1 | pw_unknown_09 | u1 | 3-11. | - |
| 10-106 | 2 each | pw_unknown_10 .. pw_unknown_106 | u2 BE | See the notes below. | layout: high; meaning: none |
| 108 | 44 | pw_unknown_108_raw | bytes | All zero. | - |

Notes on the 49 words at offsets 10-106:
- Every word is at most `0x3FF` (1023, a 10-bit ADC full scale), except offsets 74 and 106,
  which are always `0xC000`.
- Read LE instead, these words would exceed 10 bits.
- Offsets 10-38 form five triples whose third word is 0-7.
- 1023 (saturated) is common in offsets 12-34.
- Offsets 40-68 cluster at 602-608, with 772-795 at offsets 44, 62 and 64.
- Offsets 86-104 cluster at 544-547.

Power snapshots are stale (re-sent for months), so they cannot be lined up with eclipse or
sunlight.

## Caveats

- **Stale blocks.** The satellite re-sends stored blocks. A value's timestamp is when the frame
  was heard, not when the block was measured. The OBC time in the sensors block is the only
  measurement time available.
- **Small samples.** There are 9 sensors, 10 power and 12 status distinct blocks (7, 9 and 5 before 2024). Ranges are those
  of the sample.
- **Unknown fields stay raw.** No temperature, voltage or current is given in physical units,
  because none is published and none was fitted.
- **Dashboard aggregation.** Panels plot `last()` per interval, never `mean()`. One interval can
  hold different blocks or status states, and their mean would be a value that was never sent.
- **Seeded history.** The live ingest (`satdecode-ingest-tigrisat`) walks SatNOGS newest-first.
  The 2017-2020 history on the dashboard was seeded from the sampled frames by
  `telemetry/tigrisat_seed.py`, through the same decoder and writer.

## Sources

- **SatNOGS Network** observations and demod files for NORAD 40043 (CC BY-SA 4.0):
  https://network.satnogs.org/
- **TIGRISAT team telemetry page** (archived), which accepted the four block lengths:
  https://web.archive.org/web/20150305092143/http://www.tigrisatcubesat.com/telemetry.html
- **DK3WN TIGRISAT decoder:** https://www.dk3wn.info/files/tigrisat.zip. Only labels and field
  order were read, by static inspection; the program was not run.
- **DK3WN satblog TIGRISAT posts:** https://www.satblog.info/category/tigrisat/
