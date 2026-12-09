# Gaps: satellites SatNOGS hears but does not decode

Fetched 2026-12-01, no login:

- `https://db.satnogs.org/stats/`: per satellite, frames stored ("Data"), frames decoded ("Decoded"), latest frame time.
- `https://db.satnogs.org/api/satellites/` (2,898 satellites; `telemetries` = decoders the DB links) and
  `https://db.satnogs.org/api/transmitters/` (5,212 transmitters).
- `ksy/` in this repo (172 files) and the `.ksy` files in the 23 open upstream MRs ([MRS.md](MRS.md)).

**Filter:** status "in orbit", no decoder linked in the DB, **0 frames decoded**, latest frame in Nov/Dec 2026,
and an alive transmitter in a data mode. 379 satellites pass. Ranked by frames stored.

**Left out of the top 10 on purpose:**

- A decoder is already in an open upstream MR: INNOCUBE (!427, 842,383 frames), AISTECHSAT-2 (!553), PIXL-1 (!550), KSM1-A/B/C (!554).
- A matching `.ksy` is already in this repo but the DB doesn't link it: BISONSAT (`bisonsat.ksy`; junk values, use `bisonsatv2.ksy`, see reports/bisonsat.md).
- Monitor-4 (57182, 721,740 frames, "GMSK USP" mode). Upstream has the generic `sputnixusp.ksy`
  (Sputnix Unified Protocol), and the DB links no decoder. Linking that decoder may be all it needs.

## Top 10

"gr-satellites" lists the decoder in [gr-satellites](https://github.com/daniestevez/gr-satellites):
the satyaml file and its `telemetry:` key, read from `raw.githubusercontent.com/daniestevez/gr-satellites/main/python/satyaml/<file>.yml`.
`ax25` means the frames are deframed only, without field-level parsing.

| # | Satellite | NORAD | Transmitter (DB) | Frames in DB / latest | Public frame-format doc | gr-satellites |
|---|---|---|---|---|---|---|
| 1 | [TIGRISAT](https://db.satnogs.org/satellite/XCTT-8747-8578-2256-0351/) | 40043 | 9k6 FSK TLM, 435.0 MHz | 4,628,002 / 2026-11-30 | Partial: [JE9PEL page](https://www.asahi-net.or.jp/~ei7m-wkt/tigride1.htm) shows sample hex for 4 block types (22 B beacon, 64 B status, 152 B power, 100 B sensors). No offsets or scaling. | `TIGRISAT.yml`, `ax25` only |
| 2 | [Tyvak 0130](https://db.satnogs.org/satellite/KSSW-6265-7790-8248-7471/) | 48606 | FSK 9600 Bd, 400.7805 MHz | 1,639,103 / 2026-11-27 | None found. The DB's citation Google Doc is a transmitter-survey note, not a spec. | none |
| 3 | [ROBUSTA-3A](https://db.satnogs.org/satellite/AEYC-6866-6455-5236-7157/) | 60243 | GMSK 9k6 / 38k4 AX.25, 436.75 MHz | 1,347,740 / 2026-11-30 | None found ([CSUM project page](https://csum.umontpellier.fr/en/nanosatellites-projects-our-3u-projects/) has no frame data). **PARTIAL 2026-12-04**: block structure + 18 beacon fields proven against the CSUM dashboard (reports/robusta3a.md, ksy/robusta3a.ksy) | `ROBUSTA-3A.yml`, `ax25` only |
| 4 | [FUNCUBE-1 (AO-73)](https://db.satnogs.org/satellite/OTOF-8025-8953-4756-4779/) | 39444 | BPSK 1200 Bd, 145.935 MHz | 1,285,586 / 2026-11-30 | **Yes**: [AMSAT-UK FUNcube-1 downlink data spec, "as flown"](https://funcube.org.uk/wp-content/uploads/2010/11/funcube-1-downlink-data-spec_ver1-as_flown.pdf). 2048-bit frame: 2-bit sat ID, 6-bit frame type, 440-bit real-time telemetry, 1600-bit payload, every 5 s. | `AO-73.yml`, telemetry `funcube` |
| 5 | [AprizeSat 8](https://db.satnogs.org/satellite/WNBG-5222-9642-7959-5062/) | 39425 | GMSK 9600 Bd "store and dump", 400.553 MHz | 1,050,783 / 2026-11-19 | None found | none |
| 6 | [Taurus-1](https://db.satnogs.org/satellite/EJQU-9911-5613-4301-2109/) | 44530 | BPSK 9600 Bd TLM, 435.84 MHz | 778,756 / 2026-11-30 | None found ([AMSAT-UK launch post](https://amsat-uk.org/2019/09/13/taurus-1-with-codec-2-launched/) gives frequency only) | `Taurus-1.yml`, telemetry `taurus1` (defined in `python/telemetry/by70_1.py`) |
| 7 | [Centauri 7](https://db.satnogs.org/satellite/NVNE-0921-0696-6168-3956/) | 62708 | FSK 9600 Bd, 400.22 MHz | 666,511 / 2026-11-30 | None found | none |
| 8 | [OTP-2](https://db.satnogs.org/satellite/XBMS-1269-7435-8541-4310/) | 63235 | GFSK 4800 Bd AX.25 TLM, 400.5 MHz | 504,312 / 2026-11-16 | None found ([Rogue Space mission page](https://rogue.space/missions/otp-2/) has no telemetry details) | none |
| 9 | [JY1Sat](https://db.satnogs.org/satellite/KLYF-4722-0218-1441-3015/) | 43803 | BPSK 1200 Bd TLM, 145.84 MHz | 430,407 / 2026-11-30 | No JY1Sat-specific doc ([AMSAT-UK update](https://amsat-uk.org/2018/12/14/update-jy1sat-and-eseo-missions/) gives the beacon only). gr-satellites decodes it with the FUNcube parser. | `JY1-Sat.yml`, telemetry `funcube` |
| 10 | [GOMX-1](https://db.satnogs.org/satellite/ZFJP-4482-3637-6524-3782/) | 39430 | GMSK 4800 Bd, 437.25 MHz | 404,359 / 2026-11-30 | Community: [destevez.net post](https://destevez.net/?p=1601) (beacon A 212 B, beacon B 210 B, big-endian) + [gist with C struct layout](https://gist.github.com/daniestevez/68b7e2f87b94aac89c212ee4070e3fef) (`gomx-1-beacon.c`, field names + scaling comments) | `GOMX-1.yml`, telemetry `gomx_1` |

Next in rank (also undecoded, all with frames in late Nov 2026): CSC-1 (58022, 394,111), Connecta T1.2 (55012, 354,593; done 2026-12-04, PARTIAL),
UNISAT-7 (47945, 352,102; `UNISAT-7.yml` is `ax25` only), LILACSAT 2 (40908, 319,439), ERNST (60528), ERMIS-2 (68420), Suomi 100 (43804).
Full list of all 379: regenerate from the sources above.

## Takeaways

- **Fastest wins: FUNCUBE-1, JY1Sat, GOMX-1, Taurus-1.** Each has a public format (spec or C struct) and/or an open-source
  gr-satellites parser (GPL-3.0) to check our `.ksy` against. Together that is ~2.9 M stored frames with 0 decoded in the DB.
- TIGRISAT has the most stored frames (4.6 M) but only sample hex is public; it needs reverse engineering from frames.
- Tyvak 0130, AprizeSat 8, Centauri 7, OTP-2: commercial, no public format found. Reverse engineering only, lower priority.
- Raw frames for any of these are publicly downloadable through Network observations (see `telemetry/ingest_satnogs.py`).

## Decode screen 2026-12-02

Screen of the remaining candidates after GOMX-1 (noise) and JY1Sat (real frames, unpublished extheader 0x10 format) failed.
Method: the ~5 newest `status=good` SatNOGS Network demod frames per satellite, fetched with `telemetry/ingest_satnogs.py`
(`Polite` + `Cache`: 1 request / 5 s, Retry-After honoured; 48 requests total, 0 x 429, from a separate IP, so the running
FUNCUBE-1 ingest keeps its own budget). Oracles: this repo's `.ksy` compiled with kaitai-struct-compiler 0.10 and run through
`satnogsdecoders.decoder.get_fields`; gr-satellites `python/telemetry/*.py` (main, shallow clone 2026-12-02) run with `construct`.
Frames-stored counts are from `db.satnogs.org/stats/` fetched 2026-12-02. Small sample (5 frames each): "real" means structured
(valid AX.25 / CSP CRC / constant headers / ASCII), not a proof the whole stream is clean.

| Satellite (NORAD, frames stored) | Frames | Oracle | Fields decoding | Format source | Verdict |
|---|---|---|---|---|---|
| Suomi 100 (43804, 218,565) | Real: 5/5 parse; CSP CRC32C verifies on 3/5 (the 2 others are 92 B and 132 B, CRC bad) | gr-satellites `telemetry/suomi100.py` (`suomi100`) | Beacon 0 (4 of 5 frames): ~32 fields, all plausible: batt_v 6.80-7.03 V, pv_v 0.29-4.47 V, temps 7-16 C, batt_mode 3, COM rssi -114..-134. Beacon 1 (132 B, CRC bad): counters are garbage (wdt_i2c_count 4,278,269,957). Onboard timestamps read 2068-11-17: clock epoch offset, not used for time | Code: gr-satellites `suomi100.py` (GPL-3.0, D. Estevez); no vendor doc found | **GO**: needs a new `suomi100.ksy` (CSP header + beacon 0/1), CRC32C gate drops bad frames; time must come from the observation, not the frame |
| Monitor-4 (57182, 721,806) | Real: 5/5 AX.25 (R2ANF <- RS57S, pid 0xF0), all 105 B | Repo `ksy/sputnixusp.ksy` (compiled, upstream generic Sputnix USP); gr-satellites only `ax25` | 50 fields/frame parse. UHF block plausible and consistent: uuhf 7.88-7.90 V, current_uhf 40-41, rxbitrate 9600, time_uhf = 2026-12-02 / 11-27 / 11-21, matching each observation date. PS block (usb/isb/t1..t4_pw) differs between frames 1-2 (t1_pw 418, 443) and frames 3-5 (68, 81, 93; t3_pw negative): layout/mode mismatch not resolved | `sputnixusp.ksy` in this repo (upstream satnogs-decoders); no independent oracle, plausibility only | **GO (partial)**: no new ksy, the DB just does not link it; UHF block usable now, PS block needs a second oracle before charting |
| Taurus-1 (44530, 779,496) | Noise/voice: 0/5 parse; first bytes differ per frame, byte entropy 5.6-6.1 of max 5.9-6.3 | gr-satellites `by70_1.taurus1` | 0 | gr-satellites `by70_1.py`; satyaml shows a Codec2 voice stream beside telemetry | **NO**: the SatNOGS "good" frames are not telemetry (likely Codec2 / undecoded bits) |
| BISONSAT (40974, 356,118) | Real AX.25 (WH2XPM <- N7SKC); 147 B beacons carry the operator's published 124 B record at byte 23; short frames are fragments | `ksy/bisonsatv2.ksy` (new) + upstream `ksy/bisonsat.ksy` | Upstream ksy IS from this mission's table (MR !69) but reads EPS words without `& 0x3ff` and RTC bytes without flag masks, hence junk (issue #22). bisonsatv2: RTC, OSTicks, panel currents/pair voltages (raw), panel + battery temps, battery volts proven on 611 real beacons (reports/bisonsat.md) | `bisonsatv2.ksy` | **YES** (bisonsatv2; link it in the DB) |
| UNISAT-7 (47945, 352,529) | 2026-12-04: no published format; layout worked out from 1332 real "US7" packets, 75 passes (reports/unisat7.md). UniSat-6 header family, but index is u16 BE @21 and the clocks sit in type 51 only. Named: packet index/type/size, type 51 uptime_ms, clock_s, reboot_count; rest unknown. 24-215 B. `ksy/unisat7.ksy` | gr-satellites: `ax25` only | Header + 3 type-51 fields shown on air | GAUSS published UniSat-6 only (us6.ksy); does not fit as is | **PARTIAL**: proven fields only |
| LILACSAT 2 (40908, 319,568) | Real, but APRS digipeater traffic + KISS/filler (one 114 B frame is all 0xC0) | gr-satellites satyaml `LilacSat-2`: telemetry `unknown` | 0 telemetry fields | none | **NO**: no telemetry format exists in gr-satellites |
| CSC-1 (58022, 394,111) | 2026-12-04: no published format; layout worked out from 3447 real frames (reports/csc1.md). Byte 17 is always 0 (the old "counter in byte 17" note was wrong); counter is u32 @18. Named: frame type, uptime_s, unix_time, ticks_10s, two IGRF-checked field vectors (type 5); rest unknown. `ksy/csc1.ksy` | none (no gr-satellites entry) | 5 fields shown on air | none (operator: modulation only) | **PARTIAL**: proven fields only |
| Connecta T1.2 (55012, 354,593) | 2026-12-04: no published format (Plan-S, Turkiye; not C3S); layout worked out from 419 real CONT12 frames, 49 passes 2023-2026 (reports/connecta-t12.md). On-board byte stuffing 5C 61/64/5C, undone by process `plans_unescape`. Named: record kind, sequence, subtype; unix_time x2, uptime_s, seconds_counter, unix_time_50; 3-axis magnetometer (IGRF r 0.992). 0x0101 short records unknown. `ksy/connectat12.ksy` | none; `connectat11.ksy` (T1.1, no spec) does not fit | Header + clocks + magnetometer shown on air | none found | **PARTIAL**: proven fields only |
| ERNST (60528, 280,944) | Structured but short (9/14/24 B, repeated `4bb.47` prefix, incrementing 00..09 test pattern) | none | 0 | none found | **NO**: no format, not AX.25 |
| ERMIS-2 (68420, 250,605) | 2026-12-04: no published format; layout worked out from 7270 real frames (reports/ermis2.md). CSP v1 header `83878001` + CRC32C, byte 4 = 0x01, byte 5 = type; 20 types, 22-184 B (the old "22-127 B" was wrong). Named: frame type, unix_time, two uptime clocks, unix_time_b, type 71 GNSS lat/lon/height (SGP4-checked), type 72 Earth-fixed position/velocity (SGP4-checked), type 106 two magnetometer triplets (IGRF-14 |B|); rest unknown. `ksy/ermis2.ksy` | none | 0 | none found | **PARTIAL**: proven fields only |
| SNIPE D (56744, 187,336) | Not fetched | gr-satellites `SNIPE-4.yml`: telemetry `unknown` | n/a | none | **NO**: no parser |
| GOMX-1 | Earlier screen: noise | | | | **NO** (previous gates) |
| JY1Sat | 2026-12-04: RTT layout found in the FUNcube data pack (same as Nayif-1); checked on 3567 real frames, `ksy/jy1sat.ksy`, reports/jy1sat-rtt.md | | | | **YES** (RTT only; payload raw) |
| INNOCUBE, AISTECHSAT-2, PIXL-1 | Skipped on purpose | | | | Decoder already in open upstream MRs (!427, !553, !550) |

**GO list by frames stored:** 1. Monitor-4 (721,806; partial, no new ksy), 2. Suomi 100 (218,565).
**Best pick: Suomi 100.** It has the only independent oracle (gr-satellites parser) and a hard integrity check (CSP CRC32C
passes on 3/5), so a new ksy can be tested against real frames. Monitor-4 has 3.3x the frames and needs no new ksy, but its
PS block disagrees across frames and nothing independent confirms its layout; take it second, UHF block only.

## Screen 2026-12-04: Tyvak 0130 and ROBUSTA-3A

Light screen, not a decode. 10 `status=good` observations per satellite (5 newest + 5 from before a
mid-mission date), up to 12 demod files each, fetched on the host with a screening script (`out/` outputs not included)
(13 Network API requests, 429s honoured; 113 S3 GETs). The summary script is not included.

**Tyvak 0130 (48606)**: Tyvak/Terran Orbital + LLNL GEOStare2 telescope demo, launched 2021-05-15
([FLC note](https://federallabs.org/flc-highlights/federal-lab-news/tiny-space-telescope-developed-by-tyvak-and-llnl-joins-spacex-mission)).
No format anywhere (not in gr-satellites satyaml, not in satnogs-decoders, no IARU entry; 400.78 MHz is not an amateur band).
- 62 frames: 39 AX.25 (`GEOFUN-0 <- GEOFUN-0`, control 0x00, not UI), 23 short 17-64 B frames with no header (noise).
- Lengths: 2026 frames all 73 B; 2023 frames 84-256 B.
- Header: bytes 0-15 AX.25, byte 15 0x12 (73 B frames) or 0x26 (2023), bytes 16-19 a u32 LE that
  increments by 1 per frame (0x021db2f1 in 2023, 0x0365f758 in 2026: a packet counter, not seconds), bytes 20-27 constant `0000000009000000`.
- Payload after byte 28: 4,829 bytes, 7.96 bits/byte entropy, all 256 byte values. No repeats, no ASCII, no field structure across frames.
- **Verdict: NO.** The payload is encrypted or compressed. Only the 28 B header (counter) can be decoded, and there is no oracle.

**ROBUSTA-3A (60243)**: CSUM, Universite de Montpellier, callsign FX6FRD, launched 2024-07-09 (Ariane 6 flight 1).
No published byte layout. gr-satellites `ROBUSTA-3A.yml` is `telemetry: ax25` only. The CSUM MTCUBE-2/CELESTA decoding PDF covers
ROBUSTA-1F/1D, not 3A. **But CSUM runs a live decoded dashboard**, [ddp.csum.umontpellier.fr/rob3a/public](https://ddp.csum.umontpellier.fr/rob3a/public).
On 2026-12-04 it showed about 60 named fields with units and a receive timestamp: OBDH, ADCS (gyro, mag, wheel RPM, point error),
EPS (BMS 7694 mV / -402 mA, bus, heaters), TTC counters, mission control. That makes it an oracle for values matched by time.
- 51 frames: 42 AX.25 UI (`F4KJX <- FX6FRD`, 03 F0), 9 short fragments (1-38 B).
- Lengths fixed per type: 260 B x22, 219 B x14, 197 B x4, plus 240 and 93 B. Packet type at byte 20: 5 (219 B), 4 (197 B, 2025 only), 13 (260 B), 9 (240 B), 3 (93 B).
- Constant bytes: 154/219 for type 5, 205/260 for type 13.
- Big-endian u32 Unix times: in types 5 and 4 at bytes 25, 49 and 108, within 1-3 min of each observation start (2026-12-04 and 2025-05-30/31 alike).
- Type 13 carries ASCII `9.11_0C9B1.HK` (a housekeeping log file name) and 18 B records, each with its own past timestamp: stored HK history.
- **Verdict: YES, worth a full decode.** It is real structured telemetry: fixed-length typed packets, Unix times that match the pass, and a stored-HK record table.
  The CSUM dashboard gives decoded values to check fields against. Next: snapshot the dashboard alongside a fresh SatNOGS frame from the same pass.
  Done 2026-12-04: PARTIAL decode, see reports/robusta3a.md (one dashboard snapshot so far; fast fields still candidates).
