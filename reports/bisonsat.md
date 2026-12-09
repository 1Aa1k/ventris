# BISONSAT (NORAD 40974) telemetry: published layout checked against real frames

Decoder: `ksy/bisonsatv2.ksy` (published fields whose behaviour shows on
air; everything else `unknown_<n>`). Tests: `tests/test_bisonsat.py`, 412
tests on 398 real frames in `tests/fixtures/bisonsat_frames.json`.
Mutation check: `telemetry/bisonsat_mutate.sh` (9 of 9 mutants killed).

## Verdict

The format is published, and the published layout is right. The operator
(Salish Kootenai College) publishes the 124-byte beacon record:
"BisonSat Beacon Data Format v2 2015/10/10" (T. Trickel),
<https://cubesat.skc.edu/wp-content/uploads/2017/07/skc-bisonsat-beacon-record-format-v2.pdf>,
linked from <http://cubesat.skc.edu/beacon-decoding-information/>. Real
frames carry it at frame byte 23. The junk in the existing decoder comes
from reading the EPS words without the 10-bit mask, and the RTC bytes
without masking their flag bits, not from a wrong mission.

GAPS.md said upstream `ksy/bisonsat.ksy` was written from "a different
mission". That was wrong. It came from this same operator table (MR !69,
merged 2019). Issue #22, which reports junk values, is still open. MR !175
(2020) proposed `& 0x3ff` masking and was closed unmerged in 2025.
`bisonsat.ksy` is left untouched; the new decoder is `bisonsatv2`. The id
has no underscore because the decoder loader drops underscores from the
class name.

## Sample

- `telemetry/bisonsat_sample.py`: token-free SatNOGS Network API pulls with
  429 backoff.
  - Coverage: 2015-Q4 to 2026-Q4, 2 observations a quarter, plus 300 dense
    observations.
  - Yield: 1195 frames, of which 611 distinct beacons from 224 passes,
    2018-06 to 2026-12. Most of the 2026 frames are from 2026-07-03..07
    and 2026-11-25..12-04.
- `telemetry/bisonsat_tles.py`: the TLE stored with each observation
  (1527 observations).
  - Observations through 2023/24 used NORAD 40968 TLEs; later ones used
    40974.
  - gr-satellites and the libre.space forum (t/12094) give 40974.
  - The 2026 panel currents switch exactly at the shadow edge computed
    from the 40974 TLEs.
- Frame layout:
  - 147 B = 16 B AX.25 UI header (N7SKC -> WH2XPM, ctl 03, pid f0)
    + 7 B prefix + 124 B record.
  - The prefix is `50 00 00 00 00 01 00` in every beacon, 2018-2026. It is
    not in the table, so it is `unknown_16`.
  - 17 B frames are the header plus one 0x00 byte. Shorter frames without
    the header are bad demods.
  - One 2018 beacon had a bit error in the header (`N7SKC\x00`). The
    decoder rejects it, and the fixture builder skips it.

## Proven fields (record offsets)

| field | evidence |
|---|---|
| RTC, BCD `yy mm dd hh mm ss th` @9 | 611 of 611 decode to a valid date (see "RTC masks"); advances 1.000008 s per s of reception time (median, 106 of 108 pass pairs 1 h to 5 d apart); hundredths valid BCD |
| `os_ticks` u32 LE @16 | 99.994 ticks per RTC second and per reception second (median over pass ends); within a pass ticks/100 and the BCD RTC agree to < 0.5 s |
| 6 panel currents @40 +Y, @46 -X, @52 +X, @58 +Z, @62 -Y, @90 -Z and 3 pair voltages @44 Y, @50 X, @56 Z (10-bit raw ADC) | all nine read 1023 in 245 of 247 shadow frames more than 90 s from a shadow edge; every one of 273 such sunlit frames has a current below 1023; in all 7 shadow-exit passes, the currents leave 1023 at the computed exit or one beacon before it (1014 = penumbra) |
| panel temperatures @42 +Y, @54 +X, @64 -Y, @88 -Z, `110.338 - 0.163*adc` | in shadow, Spearman rho of ADC against time since shadow entry is 0.988 / 0.963 / 0.969 / 0.873 (cooling); in sunlight -0.6 to -0.7 (warming) |
| battery voltages @70 bat1 `10.53968 - 0.013973418*adc`, @78 bat0 `10.49099522 - 0.013623206*adc` | two different equations agree (median gap 0.001 V, p05..p95 within 0.03 V); p05..p95 7.21-8.43 V (2S Li-ion); medians 8.04 V sunlit and 7.70 V in shadow; falls through eclipse (rho 0.64 on ADC) |
| battery temperatures @68 bat1, @76 bat0, `131.6688244 - 0.325847181*adc` | the two agree within -1..+3 ADC (p05..p95); in shadow rho 0.50 and 0.52 (cooling), with lag into sunlight (sunlit rho 0.39-0.41); the weakest evidence of the set |

All 26 EPS words (record 40-91) have their top 6 bits set to `0b111100`
in every beacon, so the value is `word & 0x3ff`. Upstream reads the raw
u16, which is where its 62463 (0xF3FF) comes from.

The panel-current equation in the table gives about -590 mA at 1023, so
its scale does not fit what is seen. The currents and pair voltages are
exposed as raw ADC only. The temperature and battery equations are
exposed because their sign and range fit the physics above.

## RTC masks, epoch, jumps; tick resets

- Flag bits in the RTC bytes (month 0xC0, day 0xC0, hour 0x40,
  minute 0x80) appear from 2021 on, in 575 beacons. None appear in
  2018-2020.
- The decoder masks with (0xFF, 0x1F, 0x3F, 0x3F, 0x7F, 0x7F, 0xFF)
  before BCD.
- The RTC is set years behind UTC:
  - 2010-05-30 in the 2018-06 frames;
  - 2020-02 in the 2026-12 frames.
- It jumped once, between 2021-03 and 2021-06, from 2013-03 to 2014-09.
- Two steps were seen in 2026-12: -71 s and -42 s.
- Only its rate is tested.
- OSTicks resets to near 0 about once a year, in late June most years:
  2019, 2020, 2021, 2022, 2024, 2025 and 2026-07.
- Record byte 39 (table: cdhResetEvents) changes at those resets but is
  not monotonic, so it stays unknown.

## Unknown (left as `unknown_<n>`)

- @48 and @60 (table: temperatures) read 0-4 ADC. These look like dead
  sensors.
- @66 (battery current) is mostly 1023.
- @72, @74, @80, @82, @84 and @86 show no clear signal against orbit
  phase.
- Record 20-39: command number, status and queue, file names, reset
  events.
- Record 92-123: hmb accel/temp/gyro/mag, task status, WDT events,
  eps_status. hmb_mag is all zero, and none of the int16 triplets tracks
  IGRF.
- On 2026-07-05 only, frames are garbled: the EPS words come in identical
  runs of 3-4.

## Tests and mutation check

`tests/test_bisonsat.py` checks behaviour against data from outside the
frame: SatNOGS reception time, plus SGP4 shadow and time to the shadow
edge, which `telemetry/bisonsat_fixture.py` stores per frame.

`telemetry/bisonsat_mutate.sh` applies each of these mutations, and the
tests fail for every one:

- ticks read as u4be;
- RTC seconds read as binary;
- the EPS block shifted one word;
- a current reading its temperature word;
- a temperature reading a current;
- battery voltage and battery temperature swapped;
- the mask dropped;
- the temperature-equation sign flipped.

## Scripts

```
python3 telemetry/bisonsat_sample.py --dense-obs 300 --min-files 2 \
    --first 2015-Q4 --last 2026-Q4 --obs 2 --frames 20 \
    --out out/bisonsat/frames_full.json          
python3 telemetry/bisonsat_tles.py out/bisonsat/tles_full.json
python3 telemetry/bisonsat_check.py \
    out/bisonsat/frames_full.json out/bisonsat/tles_full.json --out out/bisonsat/check.json
python3 telemetry/bisonsat_orbit.py \
    out/bisonsat/frames_full.json out/bisonsat/tles_full.json --out out/bisonsat/orbit.json
python3 telemetry/bisonsat_fixture.py \
    out/bisonsat/frames_full.json out/bisonsat/tles_full.json --out tests/fixtures/bisonsat_frames.json
bash telemetry/bisonsat_mutate.sh
```

---
Note: the `out/` files named in this report are local run output and are not included in this repository.
