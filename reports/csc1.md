# CSC-1 (NORAD 58022) telemetry: layout worked out from real frames

Decoder: `ksy/csc1.ksy` (proven fields only). Tests: `tests/test_csc1.py`, 180 tests on
169 real frames in `tests/fixtures/csc1_frames.json`. All pass on the host, and 6 of 6
mutations (named fields shifted 1 byte or byte-swapped) make them fail
(`telemetry/csc1_mutate.sh`).

**Verdict: no published format exists.** The layout below comes from 3447 distinct real frames
(94 SatNOGS passes, 13 stations, 2023-12-27 to 2026-12-04), checked against things outside the
frame: reception time, reboots, SGP4 Earth shadow and the IGRF-14 field. Five fields are named:
the frame type, two clocks, a 10 s counter and two geomagnetic field vectors. Everything else
stays `unknown_<n>`.

## Premise check

- NORAD 58022, CSC-1, built by ISISpace. SatNOGS DB lists 401.175 MHz BPSK 1200 baud.
- Operator statement on the SatNOGS forum (community.libre.space t/10895): "AX.25 BPSK G3RUH
  1200 baud", and nothing on the payload.
- No gr-satellites satyaml, no satnogs-decoders ksy, no published beacon document.
  Searched 2026-12-02 and again 2026-12-04.
- GAPS.md said there was a "sequence counter in byte 17". **That is wrong.** Byte 17 is 0 in
  every frame. The counter is the u32 at bytes 18-21 (below).

## Data and method

- `telemetry/csc1_sample.py` is the JY1Sat sampler pointed at 58022. It runs a dense phase
  (all demod files of 60 recent passes) and a spread phase (2 passes per quarter, 2023-Q4 to
  2026-Q4). It is polite: 1 listing call per 5 s, and files are cached in
  `~/.cache/satdecode-csc1`.
- `telemetry/csc1_terminator.py` picks the 25 passes whose SGP4 track crosses the shadow edge
  and fetches every frame in them. That gives 1046 more frames. Because the orbit is
  sun-synchronous, shadow lines up with the evening passes, so only passes that cross the edge
  can separate "dark" from "evening".
- Next come blind stats by frame type (`csc1_stats.py`). Then the physics checks:
  - `csc1_check.py` for clocks, counters and the shadow scan with its edge test;
  - `csc1_mag.py` for IGRF |B|, pooled and within each pass;
  - `csc1_sunmag.py` for the attitude-free Sun test.
- Every frame has the TLE that SatNOGS stored with its observation. SGP4 runs on that TLE.

## Frame structure

- Bytes 0-15 are a constant AX.25 UI header, CSC1-0 to CSC1-1, ctl 0x03, pid 0xf0. The ksy
  rejects any other callsign.
- Byte 16 is the frame type, and it sets the length: 1: 177 B, 2: 115, 3: 161, 4: 158,
  5: 178, 10: 119, 0: 24, 11: 23.
  - The exception is type 1, which was 137 B in the 2023-12 and 2024-03 passes. Its clock and
    counter fields sit at the same offsets.
  - About 30 rare types (8, 22, 23, 118, 128-176) turn up 1-40 times each and are kept raw.
- Byte 17 is always 0 (`unknown_17`).

## Proven fields

Offsets are frame bytes, little-endian.

- **uptime_s, u32 @35** (types 1-5 and 10):
  - It rises 1.00 per second in 2668 same-pass pairs, with 0 decreases.
  - unix_time - uptime_s (the boot time) is constant within each pass and jumps forward at
    reboots. There are 69 boot epochs in the sample.
- **unix_time, u32 @39** (types 1-5 and 10):
  - It is never ahead of SatNOGS reception time. The median lag is 5 s, and 94% of frames are
    within 10 s. In the shadow-edge passes the lag is 2-9 s.
  - The worst lag is 429 s, in passes just after some reboots, and it is corrected later.
- **ticks_10s, u32 @18** (types 1-5 only; type 10 has something else at 18):
  - Between passes days to months apart it advances 0.1000-0.1001 per second of reception time.
  - Its implied zero (rx - 10 x ticks) stays put across most reboots that reset uptime_s: one
    epoch runs from 2025-01-28 to 2026-12-04 through at least 12 reboots.
  - It restarted 3 times in the sample, giving zeros near 2023-12-22, 2024-03-29, 2024-06-22 and
    2025-01-28.
  - The zero drifts about 36 s/day, so its clock is 0.04% off reception time.
- **magnetic_field_b_{x,y,z}_t, float32 x3 @56** (type 5):
  - |B| / IGRF-14 |B| at the SGP4 position has median 0.984 (p05-p95 0.93-1.01).
  - Within a pass, with pass means removed, |B| tracks IGRF with r = 0.89 (423 frames, 67
    passes).
- **magnetic_field_a_{x,y,z}_t, float32 x3 @44** (type 5):
  - The ratio median is 1.01 (0.93-1.10), and the within-pass r is 0.60.
  - It points the same way as field b: 3.7 deg median apart, 9.7 deg p99, 10.8 deg max, over
    537 frames.
  - Bytes 44-67 are six floats between byte 43 (unknown) and byte 68 (not field-like), so 3+3
    is the only split. Triplets read at 48 or 52 also give an IGRF-like |B|, but only because
    a is nearly equal to b.
- 3 of 540 type-5 frames read all 0.0 in both vectors. The tests leave them out.

The fields are named in tesla. What is not settled: the body axes, whether a and b are raw and
filtered readings or two sensors, and whether b is measured or an onboard model value.

## Seen but not named

- **Type-5 float32 pair @69/73.**
  - It reads exactly 0.0 whenever SGP4 puts the satellite in shadow. 537 of 540 frames agree.
    Two of the misses are within 15 s of the computed edge, and one is in a sunlit-only pass.
  - It switches at the computed edge in all 5 passes that cross it, for example 14819820: last
    dark frame 20:07:35, first lit frame 20:07:50.
  - In sunlight its values range like an azimuth and an elevation in radians.
  - The obvious reading, a Sun direction in body axes, failed an attitude-free test. The angle
    from field b to that direction should equal the model angle between B and the Sun. The test
    tried 96 axis conventions, chosen on even passes and scored on odd ones. Held-out median
    error was 12.8 deg against 15.4 deg when the model angles were shuffled, which is barely
    better than chance.
  - So the pair is Sun-gated, and what it measures is unknown. It stays inside `unknown_68`.
- **Shadow AUC hits that fail the edge test** are confounded with evening passes:
  - type 2 u16 @84/85;
  - type 10 @99/103;
  - type 1 i16 @83/89.
  On the shadow-edge passes alone, type 2 and type 10 fall below AUC 0.95. Type 10 @99/103
  changed inside shadow. None is named.

## Unknown ranges

- All types: byte 17, bytes 22-34 and byte 43. Types 1-4: bytes 44 to the end. Type 5:
  bytes 68-177. Type 10: bytes 18-21 and 44-118.
- Types 0, 11 and the rare types: everything after byte 16.

## Reproduce

```
python3 telemetry/csc1_sample.py --out out/csc1/frames.json \
    --dense-obs 60 --min-files 20 --first 2023-Q4 --last 2026-Q4 --obs 2 --frames 30
python3 telemetry/csc1_terminator.py --out out/csc1/terminator.json \
    --passes 25 --pages 60
python3 telemetry/csc1_check.py out/csc1/frames.json
python3 telemetry/csc1_mag.py out/csc1/frames.json
python3 telemetry/csc1_sunmag.py out/csc1/frames.json out/csc1/terminator.json
python3 telemetry/csc1_fixture.py out/csc1/frames.json \
    out/csc1/terminator.json --mag-passes 3 --out tests/fixtures/csc1_frames.json
'timeout -s INT 280 bash telemetry/csc1_mutate.sh'
```

Frames come from SatNOGS Network observations (CC BY-SA 4.0). Each fixture frame links its
observation.

---
Note: the `out/` files named in this report are local run output and are not included in this repository.
