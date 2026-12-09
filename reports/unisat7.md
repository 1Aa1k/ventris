# UNISAT-7 (NORAD 47945) telemetry: layout worked out from real frames

Decoder: `ksy/unisat7.ksy` (proven fields only). Tests: `tests/test_unisat7.py`, 291 tests
on 281 real frames in `tests/fixtures/unisat7_frames.json`. All pass on the host, and
8 of 8 mutations (named fields shifted 1 byte, byte-swapped, or uptime and clock swapped) make
them fail (`telemetry/unisat7_mutate.sh`).

**Verdict: no UniSat-7 format is published.** The packet header belongs to the published
UniSat-6 family, but the UniSat-6 layout does not fit as is. The layout below comes from
1332 distinct real "US7" packets (75 SatNOGS passes, 2026-07-17 to 2026-12-02), checked against
reception time and reboots. Named: the AX.25 header, the "US7" sync, the packet index, the
packet type, the payload size, and in packet type 51 a millisecond uptime, a seconds clock and
a reboot counter. Everything else stays `unknown_<n>`.

## Premise check

- NORAD 47945, UNISAT-7, COSPAR 2021-022P, GAUSS Srl (Rome). 437.425 MHz, 9k6 FSK, AX.25 G3RUH.
  SatNOGS DB marks it "IARU Declined" (frequency not coordinated); the SatNOGS community limited
  it to 2 observations a day (community.libre.space t/9520).
- gr-satellites `UNISAT-7.yml` has `telemetry: ax25` only. No satnogs-decoders ksy, nothing on
  the GAUSS site (gaussteam.com, now gauss.space) or the SatNOGS forum. Searched 2026-12-04.
- **UniSat-6 is published**: GAUSS "Radio amateur information for UniSat-6" (2014; Wayback
  copy of 2016-02-04 at
  `web.archive.org/web/20160204081534/http://www.gaussteam.com/radio-amateur-information-for-unisat-6/`)
  and satnogs-decoders `us6.ksy`. Little-endian; sync "US6", packetIndex u16,
  groundIndexAck u16, packetType u8, payloadSize u8, rebootCounter u16, uptime u32 (ms),
  unixTime u32, then EPS values; plus a text beacon "UNISAT-6". GAUSS's `Unisat6_bin2txt`
  decoder link is dead and has no archived copy.
- **Fit of UniSat-6 to UNISAT-7: header family yes, layout no.**
  - "US7" sync at the same place, a text beacon "UniSat-7", packet type then payload size
    (= bytes that follow), and in type 51 reboot counter / uptime ms / a seconds clock, the
    same three UniSat-6 fields.
  - But bytes 19-20 are always 0, the packet index is **big-endian at byte 21** (UniSat-6:
    LE right after the sync), the clock and reboot counter sit only in type 51 and in the order
    uptime, clock, reboot counter, and the clock is not Unix time. Read with `us6.ksy` offsets,
    nothing lines up, so no UniSat-6 field is carried over by name without its own test.

## Data and method

- `telemetry/unisat7_sample.py` is the CSC-1 sampler pointed at 47945, run on the host
  (some networks cannot reach network.satnogs.org). Dense phase: all demod files of the 80 most
  recent good passes with at least 5 files; spread phase: 2 passes per quarter 2021-Q1 to
  2026-Q4. 1 listing call per 5 s, Retry-After honoured, files cached in
  `~/.cache/satdecode-unisat7`. The spread phase was cut short by the SatNOGS 429 rate limit (the IP is shared with another sampler), so the data is the dense phase (61 passes) plus 25 passes picked around SGP4 shadow entry/exit (11 already in the dense set, 75 passes in all) by `telemetry/unisat7_terminator.py`, merged into `out/unisat7/all.json`.
- `telemetry/unisat7_tles.py` dumps the TLE SatNOGS stored with each observation.
- `telemetry/unisat7_stats.py`: blind per-type stats (constant bytes, entropy, smoothness).
- `telemetry/unisat7_check.py`: structure, packet index, type-51 clocks and reboots, and the
  SGP4 shadow scan with the shadow-edge test.
- `telemetry/unisat7_mag.py`: every int16 (LE/BE) and float32 triplet in types 52-54 against
  IGRF-14 |B| at the SGP4 position.
- Frame times are the SatNOGS demod file names. Stations write those files in bursts, so a
  single gap between two packets can be off by up to ~10 s; rates are taken over long spans or
  as medians.

## Frame structure

- Bytes 0-15: constant AX.25 UI header, II0US-0 to CQ-0, ctl 0x03, pid 0xf0 (one value in all
  frames; II0US is the callsign N2YO lists for UNISAT-7). The ksy rejects other callsigns.
- 24 B frames: bytes 16-23 are the ASCII text `UniSat-7` (72 seen).
- "US7" packets: bytes 16-18 `US7`, bytes 19-20 `00 00` in every frame, bytes 21-22 the packet
  index (below), byte 23 the packet type, byte 24 the payload size.
- Packet type fixes the length: 50: 32 B, 51: 45, 52: 117, 53: 194, 54: 215, 55: 83. Byte 24
  equals len - 25 in 1332 of 1332 frames. The types come in rotation, one packet
  about every 7.5 s.
- A few fragments (1-100 B, 18 frames) are bad demods and are left alone.

## Proven fields

Offsets are frame bytes.

- **packet_index, u16 big-endian @21** (all "US7" packets):
  - +1 per packet: median 7.5 s per step in 1138 same-pass pairs, and 7.28-7.31 s per
    step between passes of one boot hours to days apart (40 pairs).
  - Between passes it went down 20 times, every time where type 51 shows a reboot, and
    never inside one boot.
  - Read little-endian it does not step by one (mutation test fails).
- **packet_type u8 @23, payload_size u8 @24**: structure above.
- **uptime_ms, u32 LE @25** (type 51):
  - Rises about 1000 per second of reception time inside a pass (median of same-pass pairs).
  - Restarts near 0 at reboots, together with packet_index and reboot_count.
  - Inside one boot it gains 1.0039-1.0044 per clock_s second over hours to days
    (46 pass pairs): the onboard millisecond tick is about 0.4% fast against clock_s.
- **clock_s, u32 LE @29** (type 51):
  - Least-squares rate 0.99997 s per second of reception time over 138 days (about
    2.5 s/day slow).
  - Does NOT restart at reboots: reception time minus clock_s stays within
    669,728,105-669,728,460 s over the whole span.
  - The epoch is not shown (reception - clock_s is about 21.2 years; no obvious epoch fits),
    so it is not decoded as a date. Name means "a seconds clock", nothing more.
- **reboot_count, u16 LE @33** (type 51; bytes 35-36 are 0):
  - Between consecutive passes it is unchanged where uptime_ms kept pace with clock_s (same
    boot) and rises where uptime_ms restarted: 68 of 68 pass pairs agree,
    22 reboots seen, values 497-540. Steps are +1 between passes that
    are close in time (505, 506, 507, 508 in August; 539 to 540 on 2026-12-02).
  - Same-boot rule used everywhere: uptime_ms rose by clock_s elapsed x (1 +- 1%); reboot if
    uptime_ms is smaller than the clock_s elapsed. (A fixed boot-epoch threshold is wrong
    here: the 0.4% drift moves clock_s - uptime_ms/1000 by ~370 s a day inside one boot.)

## Seen but not named

- **Sun-gated words in types 53 and 54.**
  - u16 LE @25, @27, @29: three nearly equal values, about 306 in SGP4 Earth shadow and
    1000-6000 in sunlight (type 53 AUC 0.93-0.98).
  - u16 LE @33, @35, @37 and byte @39: near 0 in shadow, hundreds in sunlight (AUC 0.98-1.0;
    type 54 @35: sunlit 124-1265, shadow 5-26).
  - Shadow-edge test: in the 7 type-53 passes that cross the computed shadow edge, @25/@27/@29 switch on the right side in 16-17 of 17 frame pairs, @33-@39 in 11-16 of 17; type 54 @32-@39 13-16 of 17 (6 passes).
  - Three channels that are bright in sunlight and floor at night look like sun sensors or
    panel currents, but the attitude-free test failed: the norm of the @33/@35/@37 triplet
    varies with a coefficient of variation of 0.35 in sunlight, where a Sun vector would hold
    its length. With no doc and no attitude, the meaning is not shown; they stay in
    `unknown_25`, as in CSC-1 and ERMIS-2.
- **No magnetometer found.** Best int16/float32 triplet against IGRF-14 |B|: r 0.22 (type 52
  int16 BE @52), ratio CV 0.51; nothing tracks the field. (The passes span only 34-44 uT, so
  the test is weak, but no candidate comes close.)
- **Type 51 byte 37**: 0x06 in every pass with uptime under ~27 h, 0x0c at 49 h and later.
  A mode or a boot-age flag; not shown which.
- **Slow monotone bytes**: type 53 u16 @123 (0xf2 in August to 0x101 in December), type 53 @135
  and type 54 @123 rise slowly; type 52 byte 51 (= byte 52) 5 in August, 0x0a in Oct-Nov,
  0x0c in December; type 52 bytes 54-57 a u32 counter echoed at 58-59. No outside handle.
- **Small values** in type 54 bytes 139/141/143/145 (7-16, temperature-like); no reference to
  test against.
- **Type 55**: payload all zero in every frame. **Type 50**: byte 25 always 0x44, byte 27 1 or
  2, most others 0x01.

## Unknown ranges

- All packets: bytes 19-20.
- Type 51: bytes 35-44. Types 50, 52, 53, 54, 55: bytes 25 to the end.

## Reproduce

```
python3 telemetry/unisat7_sample.py --dense-obs 80 --min-files 5 \
    --first 2021-Q1 --last 2026-Q4 --obs 2 --frames 20
python3 telemetry/unisat7_tles.py
python3 telemetry/unisat7_terminator.py --min-files 5
# merge: all.json = frames of frames.json + terminator.json, deduped by (observation_id, hex)
python3 telemetry/unisat7_stats.py out/unisat7/all.json
python3 telemetry/unisat7_check.py out/unisat7/all.json out/unisat7/tles.json
python3 telemetry/unisat7_mag.py out/unisat7/all.json out/unisat7/tles.json
python3 telemetry/unisat7_fixture.py out/unisat7/frames.json out/unisat7/terminator.json \
    --out tests/fixtures/unisat7_frames.json
'timeout -s INT 400 bash telemetry/unisat7_mutate.sh'
```

Frames come from SatNOGS Network observations (CC BY-SA 4.0). Each fixture frame links its
observation.

---
Note: the `out/` files named in this report are local run output and are not included in this repository.
