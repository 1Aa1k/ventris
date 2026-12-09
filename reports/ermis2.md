# ERMIS-2 (NORAD 68420) telemetry: layout worked out from real frames

Decoder: `ksy/ermis2.ksy` (proven fields only). Tests: `tests/test_ermis2.py` on 881 real
frames in `tests/fixtures/ermis2_frames.json` (20 passes covered type by type, plus 60
distinct type 71, 72 and 106 frames each from all passes). Mutation check:
`telemetry/ermis2_mutate.sh` (13 mutations: named fields shifted 1 byte or byte-swapped).
On the host, 2026-12-04: 1775 tests pass on the real decoder, and each of the 13
mutations fails 1-11 of them.

**Verdict: no published format exists.** The layout below comes from 7270 real frames (66
SatNOGS passes, 11 stations, 2026-09-09 to 2026-12-04). Every frame was checked against
things outside it: CRC32C, SatNOGS reception time, SGP4 orbit, Earth shadow and IGRF-14.
Named: the frame type, a unix time, two uptime clocks, three more unix stamps, the GNSS
geodetic position (type 71), the Earth-fixed state vector (type 72) and two magnetometer
triplets (type 106). Everything else is `unknown_<n>` (n = first frame byte).

## Premise check

- NORAD 68420, ERMIS-2, from the ERMIS mission (NKUA / Hellenic Space Center, ESA-funded).
  Launched on Transporter-16, 2026-03-30. SatNOGS DB: 401.25 MHz, 9600 baud FSK, framed as
  GomSpace AX100 Mode 5.
- No gr-satellites satyaml, no satnogs-decoders ksy, no beacon document. Searched on
  2026-12-04.
- GAPS.md said: "constant 5-byte header `83878001 01` + type byte, 22-127 B". The header
  part is right; it is a CSP v1 header plus one more byte. The lengths are wrong: the longest
  type is 184 B (11).

## Data and method

- `telemetry/ermis2_sample.py` is the TIGRISAT sampler pointed at 68420. Its dense phase
  takes every demod file from recent passes. It is polite: 1 listing call per 5 s, S3 files
  0.25 s apart, everything cached in `~/.cache/satdecode-ermis2`. It runs on the host,
  because SatNOGS can refuse some IPs.
- `telemetry/ermis2_terminator.py` walks the same listing. From each observation's own
  TLE it keeps the 12 passes whose SGP4 track crosses the shadow edge (1736 frames).
- `telemetry/ermis2_stats.py` does per-type lengths, constant bytes and CRC forms.
- `telemetry/ermis2_check.py` checks framing, clocks, the type 71/72 SGP4 fits and IGRF.
- `telemetry/ermis2_scan.py` runs blind scans: every u32 for a clock, and every
  u8/u16/i16/f32 for a shadow split plus the edge test.
- `telemetry/ermis2_fixture.py` builds the test fixture. SGP4 and IGRF reference values are
  stored per frame, so pytest needs neither library.

## Framing

- Every frame starts `83 87 80 01`. That is a CSP v1 header: prio 2, src 1, dst 24,
  dport 30, sport 0, CRC flag set.
- The last 4 bytes are CRC32C (big-endian) over frame bytes 4..end-4, the CSP payload as
  libcsp computes it. 7269 of 7270 frames pass, and the one failure is a single corrupt
  frame.
- Four stations (Antenna Test Lab, JF6FYI, PE0SAT-31, X3NX) deliver 4 more bytes: a second
  CRC32C over everything before it. Both forms parse, because the CRCs sit in each body's
  size-eos tail.
- Byte 4 is 0x01 in every frame. Byte 5 is the frame type, and it fixes the CSP length:
  1: 53, 3: 84, 5: 50, 6: 47, 7: 47, 8: 118, 9: 105, 10: 105, 11: 184, 13: 170, 15: 127,
  21: 23, 30: 55, 71: 45, 72: 77, 74: 22, 76: 27, 100: 33, 105: 33, 106: 53. One
  exception: type 13 was 186 B in every pass up to 2026-09-26 (6 passes), the same bytes
  plus 16 zero bytes before the CRC, and 170 B from 2026-09-29 on. The type 1 clock
  rebooted on 09-28, between the two.
- Bytes 6-10 are constant within each type.
- The 20 types go out in bursts every 10 s.

## Proven fields

- **`unix_time`, u32 @11**
  - Lag behind reception: median -4 s, p05..p95 -6..0 s, range -11..+16 s (6536 frames).
    The +9..+16 s frames come from one station (N5ZKK) and one outlier.
  - Every frame of a burst carries the same value.
  - Types 3, 13 and 15 hold 0. In three Oct-Nov passes (DEX-X) they instead hold an
    unchanging stamp 14 h to 254 h older than reception. Never newer.
- **`uptime_s`, u32 @17, types 6-11**
  - unix_time - uptime_s stays constant within every pass and type: spread ≤6 s, rate
    1.00 (p05..p95 0.98-1.01, 61 passes).
  - Across types 6-11 the implied boots part slowly with uptime, about 9 ppm: 0-7 s in
    passes under 0.75 Ms of uptime, 122-124 s in the two Sep passes at 14 Ms (boot
    2026-03-31). Each type's count runs at its own rate.
  - The boot instants it gives are 2026-03-31 09:58, 09-13 12:03, 10-05 06:46,
    11-06 01:21, 11-18 12:35 and 12-02 12:36. All are after launch, and the jumps between
    them are reboots.
- **`uptime_b_s`, u32 @45, type 1**
  - The same test holds in 59 passes, spread ≤3 s, but the boots differ: 09-02, 09-16,
    09-28, 11-06, 11-18, 12-02.
  - The last three are within ~1 min of a types 6-11 boot; the first three are not. So it
    is a second computer's clock.
- **`unix_time_b`**
  - At @41 in type 1, @21 in type 100 and @41 in type 106. The blind clock scan puts its
    epoch at 1970-01-01 ±2 s in 59 passes.
  - Equal to unix_time within 15 s.
- **Type 71: f8 latitude @17, longitude @25, height @33 (WGS-84, deg / m)**
  - These match the SGP4 geodetic position at a best-fit sample time a few s to 25 min
    before unix_time. Error 0.15-0.5 km, height within ±0.2 km.
  - The fit holds in most frames across 64 passes. A few mid-Nov passes are wrong (see the
    type 72 entry).
- **Type 72: f8 Earth-fixed position @21-44 (m) and velocity @49-72 (m/s)**
  - 308 of 386 frames match SGP4 in the Earth-fixed frame (GMST rotation, velocity
    corrected for Earth rotation). Position error 0.14-0.5 km, velocity 0.08-7 m/s.
  - The sample time is -1506..+2 s from unix_time (median -380 s). 247 frames repeat an
    earlier state unchanged.
  - Read as inertial (TEME), the same numbers miss by 714-6047 km.
  - The other 78 frames sit in mid-Nov passes (15464766-15530272, 15158295). They are
    either off orbit (|r| 1343-1503 km) or 20-470 km away from SGP4 at any time in the 3
    days before. No flag was seen marking them: u32 @17 and @45 read 0, 1 or 13 in good and
    bad frames alike.
- **Type 106: two f4 magnetometer triplets, a @17-28 and b @29-40 (µT, raw)**
  - Each triplet gets one constant offset, fitted by least squares with |v - bias| =
    IGRF-14 |B| at the SGP4 position. After that, |v| matches |B|:
    - b: bias (-5.3, -9.2, -9.6) µT, rms 0.38 µT, leave-one-pass-out 0.39 µT.
    - a: bias (-2.5, 1.1, 6.0), rms 1.34 µT, held out 1.37 µT.
    - Null: pairing each frame with another frame's IGRF gives ≥3.36 µT (253 distinct
      frames).
  - The best rotation from a to b is an axis permutation: b_x = a_z, b_y = -a_y,
    b_z = a_x, median misfit 3.8 deg. So both triplets see the same field in differently
    mounted axes.
  - Not settled: which sensor is which, and the body axes.

## Seen but not named

- **Sun-gated words.** These pass the shadow-edge test: inside the 12 passes that cross the
  shadow edge they flip at the computed edge, with 0 or 1 disagreements, and each
  disagreement is within 30 s of the edge.
  - Types 9 and 10: i16 triplets from @31. Type 10 has two lit triplets, @31-35 and @37-41.
    In sunlight they read 370-460; in shadow, -7..4. Type 10 @79-87 u16 reads 180-1150 lit
    and 0 dark. Type 9 @43-47 decays from ~4000 to ~900 within minutes of entering shadow.
  - Type 6 and 7, u16 @41: 0 in sunlight, 63-75 in shadow (9 edge passes, 1 disagreement,
    at the edge).
  - Type 8, i16 @52: 16-74 lit, about -130 dark (7 edge passes, 0 disagreements). Type 8
    @25 is 19-22 lit and 18-19 dark.
  - Type 1, u16 @25: 10-11 lit, 8-9 dark (5 edge passes, 1 disagreement 30 s from the
    edge).
  - They plainly follow sunlight. What they measure (panel current or voltage, sun sensor,
    heater state) needs attitude or a document, so they stay inside `unknown_*`.
- **Shadow splits that fail the edge test**
  - Type 5 @17-20: 21-33 disagreements in 7 edge passes.
  - Type 106 @25 and @29: these sit inside the magnetometer floats, and the split comes
    from geography.
- **Others**
  - Type 105: a near-unit vector quantised to 0.0025.
  - Type 76: rising u16s.
  - Type 106 u32 @45: values below 1e9, such as 0, 1e6, 2e8, 6e8, 8e8. It looks like
    nanoseconds; not shown.
  - Type 72 u32 @17 / @45: 0, 1 or 13.

## Reproduce

```
# on a host SatNOGS accepts
python3 telemetry/ermis2_sample.py --out out/ermis2/frames.json --dense-obs 60
python3 telemetry/ermis2_terminator.py --want 12 --max-pages 120
# merge frames.json + terminator.json (dedupe by url) into out/ermis2/all.json, TLEs via
# jy1sat_check.tles_from_cache('~/.cache/satdecode-ermis2') -> out/ermis2/tles.json
python3 telemetry/ermis2_check.py out/ermis2/all.json out/ermis2/tles.json
python3 telemetry/ermis2_scan.py out/ermis2/all.json out/ermis2/tles.json
python3 telemetry/ermis2_fixture.py out/ermis2/all.json out/ermis2/tles.json
bash telemetry/ermis2_mutate.sh   # compile + tests + 13 mutations
```

Data: SatNOGS Network observations, CC BY-SA 4.0, credited per frame in the fixture.

---
Note: the `out/` files named in this report are local run output and are not included in this repository.
