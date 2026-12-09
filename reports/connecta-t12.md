# Connecta T1.2 (NORAD 55012) telemetry: layout worked out from real frames

Decoder: `ksy/connectat12.ksy` (proven fields only) with the unescape routine
`satnogsdecoders/process/plans_unescape.py`. Tests: `tests/test_connectat12.py`, 432 tests on
419 real frames in `tests/fixtures/connectat12_frames.json`. All pass on the host (full
suite 5482 passed), and 13 of 13 mutations (unescape dropped, named fields shifted, byte-swapped,
or unix time and uptime swapped) make them fail (`telemetry/connectat12_mutate.sh`).

**Verdict: no Connecta T1.2 format is published.** The layout below comes from 419 distinct
CONT12 frames (49 SatNOGS passes, 2023-03-30 to 2026-12-03), checked against reception time,
reboots, SGP4 Earth shadow and IGRF-14. Named: the AX.25 header, the byte stuffing, the record
kind, a sequence byte, a subtype byte, two onboard unix clocks, an uptime, a 1 Hz counter, a
second unix stamp and a three-axis magnetometer. Four words in subtype 1 are proven sun-gated
but not named. The 0x0101 short records stay unknown.

## Premise check

- **The brief's premise was wrong.** NORAD 55012 is Connecta T1.2, built and run by **Plan-S
  (Turkiye)**. It is not Hungarian and not C3S. SatNOGS DB: launched 2023-01-03, countries
  TR, website `plan.space/technology/connecta-t1-2`, `telemetries: []`. COSPAR 2023-001D,
  SpaceX Transporter-6.
- SatNOGS DB transmitters, all on 401.525 MHz unless noted:
  - GFSK 4k8 AX.25: active
  - GMSK 9k6: inactive
  - GFSK 1k2: inactive
  - S-band 2223 MHz GMSK 115k2: active
- gr-satellites has no Connecta yml; the only Plan-S file is PLANETUM-1/PlantSat.
- satnogs-decoders has only `connectat11.ksy` (Connecta T1.1, MR !242, 2022). It cites no
  spec, accepts only CONT11 -> PLANS1, and needs a 32 B beacon header (260 B with data). T1.2
  frames are CONT12 and 19-77 B decoded, so it does not fit, and with no spec behind it none of
  its names is carried over.

## Data and method

- `telemetry/connectat12_sample.py` is the CSC-1/ERMIS-2 sampler pointed at 55012, run on
  the host (some networks cannot reach network.satnogs.org). Dense phase: all demod files of
  the 40 most recent good passes with at least 3 files. Spread phase: 2 passes per quarter,
  2023-Q1 to 2026-Q4. Listings are paced and Retry-After is honoured. 546 frames from 72
  observations and 32 stations.
- `telemetry/connectat12_tles.py` dumps the TLE SatNOGS stored with each observation.
- `telemetry/connectat12_check.py` reproduces every number below:
  - families and escaping
  - clocks and boots
  - a per-pass sunlit vs shadow AUC scan of every u16 offset
  - an int16-triplet scan against IGRF-14 |B| at the SGP4 position
- Frame times are the SatNOGS demod file names, good to several seconds.
- No terminator (shadow-edge) sampling: passes carry only 3-6 frames. Two sampled passes
  cross the shadow edge, and both are used below.

## Frame structure

- Bytes 0-15: AX.25 UI header CONT12-0 -> PLANS1-0, ctl 0x03, pid 0xf0, no FCS.
- **Contamination.** 118 sampled frames come from other Plan-S satellites, CNT000-CNT008
  (180-224 B, 2026-06 to 2026-11), plus about 10 bad demods. Both are excluded by callsign,
  and the ksy rejects them.
- **Byte stuffing** in the info field: `5C 61` = `0A`, `5C 64` = `0D`, `5C 5C` = `5C`.
  - Raw 0x0A and 0x0D never occur in 419 frames.
  - With this map 127/127 time words land near reception; with the 61/64 roles swapped,
    122/127 do.
  - The 0x0100 records are 93 B on air whatever the content, so each escape cuts one byte
    off the decoded tail (74-77 B decoded).
- **Offsets** below are decoded payload offsets: 0 = first byte after the AX.25 header,
  after unescaping.
- **Record kind, payload 0-1:**
  - 0x0100: 177 fixed records
  - 0x0101: 234 short records, 19-42 B decoded
  - "IS": 8 ASCII records, `ISTIKBAL GOKLERDEDIR! MUSTAFA KEMAL ATATURK` + NUL
- **0x0100 records:**
  - payload 2-3 is always `87 04`; payload 5-7 is always `00 01 03`
  - payload 8 is the subtype: 65 x 0, 62 x 1, 50 x 2
  - payload 9-15 is zero
  - payload 16-17 is `50 00`, `5d 00` or `49 00` for subtypes 0, 1 and 2

## Proven fields

- **sequence, payload 4 (u8).** Takes only the 39 values 89-127. Within a pass it moves
  forward mod 39 between records, by 1 between records received in the same second
  (median), and by 3-5 per ~30 s. It cycles 127 -> 89. What the gaps count (the
  interleaved 0x0101 records, perhaps) is not shown.
- **Subtype 0 unix_time, payload 46 (u32le).** rx - unix_time is -129..134 s in 65/65
  frames, 2023-2026.
- **Subtype 0 unix_time_50, payload 50 (u32le).** A unix time, the same in every frame of a
  pass, 0.05-12 days before unix_time. Which event it stamps is not known.
- **Subtype 0 seconds_counter, payload 58 (u32le).** Rises 1.000 per second of reception
  time (median of 38 in-pass pairs). In 2026 frames it equals unix_time - unix_time_50 -
  about 279 s; in 2023 it does not.
- **Subtype 1 unix_time, payload 18 (u32le).** rx - unix_time is -36..159 s in 62/62
  frames. The offset drifts (about +150 s in 2025-12 to 2026-03) and resets later, so this is
  an onboard clock that is set from time to time.
- **Subtype 1 uptime_s, payload 22 (u32le).** unix_time - uptime_s is the same within 2 s
  in every pass, so the field counts seconds since a boot. Boot dates come out as
  2023-01-27, 2023-06-22, 2023-09-13, 2023-12-27, 2024-04-08, 2025-03-20, 2025-06-22,
  2025-12-30, 2026-03-13, 2026-03-31 and 2026-07-05. All are after launch and before
  reception.
- **Subtype 2 mag_field_0..2, payload 45, 47, 49 (s16le).**
  - The norm tracks IGRF-14 |B| at the SGP4 position with r = 0.992 (37 frames, 18 passes).
  - Within passes r is also 0.992 (31 frames), so this is not one offset per pass.
  - Scale is 10.24 nT per count (9.76-10.49).
  - Next best triplet anywhere in the 0x0100 records: r 0.36.
  - Axis order and sign are not known.
  - All three read 0 in the 2025-12 frames and in every frame from 2026-07 on (nonzero in
    2026-03).

## Seen but not named

- **Subtype 1 u16le at payload 42, 44, 46, 48 are sun-gated (AUC 0.95, 0.95, 1.0, 0.96 per
  pass; 17 sunlit vs 12 shadow passes).**
  - In SGP4 shadow they hold near 366-374, 393-398, 456-460 and 384-393 (a floor).
  - In sunlight they read up to ~18000.
  - Shadow-edge test: pass 8244563 reads (366, 398, 456, 384) in shadow and (17756,
    15913, 5783, 17680) after the computed edge. Pass 11309384 reads 456 -> 576 at
    payload 46 in the first frame 32 s after the edge (sunrise).
  - Four channels fit sun sensors or solar-panel readings, but nothing outside the frame says
    which, so they stay `unknown_42..48`. The ksy types them as u16 so the tests can check the
    shadow behaviour.
- Subtype 1 payload 50-59 (five u16) reads 0 in shadow and small values in sunlight. Payload
  60-61 is ~8000 in every frame. Neither is named.
- Subtype 0 payload 41-45 is always `3c 0f 6a cc 00`. Payload 54 is a u32 that was 576 in
  2023 and 1 in 2026.
- Subtype 0 payload 22 and subtype 2 payload 30 are counters that rise ~0.94 per second of
  reception time. The rate is off 1 and the meaning is unknown.
- 0x0101 records: no u16 offset separates sunlit and shadow passes, and no unix time or
  counter was found. Extra bytes appear at payload 2 in some of them.

## Unknown ranges

Everything else is `unknown_<n>` (raw bytes) in the ksy:
- all three subtypes: 0x0100 payload 2-3 and 5-7
- subtype 0: payload 9-45, 54-57 and 62 to the end
- subtype 1: payload 9-17, 26-41, 42-48 (typed), 50 to the end
- subtype 2: payload 9-44, 51 to the end
- every 0x0101 record

## Reproduce

```
cd <repo root>
python3 telemetry/connectat12_sample.py --dense-obs 40 --min-files 3 \
    --first 2023-Q1 --last 2026-Q4 --obs 2 --frames 20
python3 telemetry/connectat12_tles.py
python3 telemetry/connectat12_check.py out/connectat12/frames.json \
    out/connectat12/tles.json
python3 telemetry/connectat12_fixture.py out/connectat12/frames.json \
    out/connectat12/tles.json --out tests/fixtures/connectat12_frames.json
'timeout -s INT 500 bash telemetry/connectat12_mutate.sh'
```

Frames come from SatNOGS Network observations (CC BY-SA 4.0). Each fixture frame links its
observation.

---
Note: the `out/` files named in this report are local run output and are not included in this repository.
