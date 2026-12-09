# JY1Sat (NORAD 43803) real-time telemetry, published layout checked on air

Decoder: `ksy/jy1sat.ksy`. Reference decode and field table: `telemetry/jy1sat_rtt.py`.
Tests: `tests/test_jy1sat.py` (42 real frames in `tests/fixtures/jy1sat_frames.json`, 47 tests).
Checks: `telemetry/jy1sat_check.py` (output `out/jy1sat/check.json`, plots below).

**Verdict: the layout is published.** No brute force was needed. The FUNcube team's JY1Sat
data pack gives the 54-byte real-time telemetry (RTT) block channel by channel. Its order and
widths are the same as Nayif-1's RTT block. All 3567 real JY1Sat frames agree field for field
with an independent decoder, and the fields that can be tested against physics behave as named.
Some channels were never exercised in the sample. Those rest on the published sheet alone and
are listed as such below.

## Source of the layout

- **Data pack:** `jy1sat_data_budget-with-tlm-equations-2f.xls`, sheet "Real time telemetry".
  It is linked from the FUNcube JY1Sat page (https://funcube.org.uk/2018/11/15/jy1sat/) and was
  last saved 2018-11-21.
  - The sheet lists 63 channels in transmission order with bit widths summing to 432 bits
    (54 bytes): EPS 170, iMTQ 14, ASIB 100, RF 48, PA plus antenna temperatures 48,
    antenna deployment 4, software 48.
  - It also has a calibration column. That column is quoted in `jy1sat_rtt.CALIBRATION` and the
    ksy doc, but it is not applied anywhere.
- **gr-satellites** (`python/telemetry/funcube.py`, pinned at `ce0571b0efa6`) has the same channel
  list as `RealTimeNayif1`. It applies that list only to extended header 0x08 and treats 0x10 as
  opaque `Bytes(54)`. Every JY1Sat frame carries 0x10.
- **Calibration disagreements** between the sheet and gr-satellites. None of these is resolved
  here: they affect units only, not the layout.

  | Channel | Sheet | gr-satellites |
  |---|---|---|
  | 3V3 / 5V bus | ADC/4, ADC/6 | ADC×4, ADC×6 |
  | RF temperature | -0.98x+234.58 | -0.857x+193.672 |
  | tx 5 V current | 0.636x | 1.272x |

## Method

1. **Premise check.** Looked for an existing JY1Sat RTT decoder or layout.
   - Upstream satnogs-decoders: no JY1Sat or FUNcube ksy, no open merge request.
   - gr-satellites: no 0x10 case; `funcube.py` unchanged since 2021.
   - destevez.net (?p=6426): calls the format unknown.
   - FUNcube JY1Sat page: links the data pack above.
2. **Sample.** `telemetry/jy1sat_sample.py` reuses the TIGRISAT sampler. The Network API is
   held to 1 request per 5 s; demod files on the S3 bucket are fetched at 0.25 s spacing.
   - Dense phase 1: the newest 40 `status=good` passes with at least 20 demod files.
   - Dense phase 2: 30 more passes before 2026-11-27T10:00Z.
   - Spread phase: 2 passes per quarter, 2019-Q1 to 2026-Q4.
   - Result: 72 passes from 5 stations, 2026-11-17 to 2026-12-04. 3617 demod files, of which
     3567 are 256-byte frames with sat id 3 and extended header 0x10.
   - The 50 other files are the only demod data the spread phase found before November 2026:
     SSDV JPEGs (2021), CW transponder text (2024-2025) and one 599-byte non-frame file (2020).
     Across all cached listings, BPSK observations before 2026-11 have no demod files. Their
     frames went to SatNOGS DB, whose telemetry API needs a token.
3. **Oracle.** `contrib/satnogs_fetch/crosscheck_jy1sat.py` decodes bytes 2..55 of every frame
   with gr-satellites `RealTimeNayif1`, calibration adapters set to identity.
   - The 3V3 and 5V bus raw values are compared after undoing gr-satellites' ×4/×6.
   - Float-only leaves are skipped.
4. **Physics.** For every frame, SGP4 is run on the TLE stored in its own observation record.
   With a low-precision Sun vector and a cylindrical shadow test, this says whether the satellite
   was in Earth shadow.
5. **Counters.** Counters are compared with reception time (the demod file timestamp), both
   within one pass and across passes.

## Results

**Oracle agreement:** 199,752 integer field comparisons over 3567 frames, **0 mismatches**.

### Header (proven)
- `sat_id` = 3 and `ext_header` = 0x10 on all 3567 frames.

### `sequence_number`, 24 bits (proven)
- **Within a pass:** 3495 of 3495 consecutive-frame pairs advance within 1 step of
  Δt/120 s, across 72 passes. Median residual is -0.08 step.
- **Across passes:** two stations hearing the same moment report the same value (or 1 apart at
  a frame boundary).
- **Over 17.5 days:** 10,760 steps against 12,587 expected. All of the deficit is one stall: from
  2026-11-21T19:47Z to 11-24T17:57Z the counter advanced 253 steps where 2105 were expected.
  Outside that stall, the count runs 0.2% fast against reception time.
- It never decreased.

![sequence number vs time](img/jy1sat-seq.png)

### `imtq_uptime`, 20 bits (proven)
- Valid in 976 frames from 19 passes, 2026-11-17 to 11-21. After that, iMTQ data is invalid.
- **Within a pass:** 951 of 957 pairs advance within 1 tick of Δt/5 s, and every pair is within
  2.2 ticks.
- **Across passes:** 77,463 ticks over 4.48 days against 77,353 expected (ratio 1.0014).
- The 5 s tick is the sheet's own definition.

### `sun_sensor_x_plus/x_minus/y_plus/y_minus/z_plus/z_minus`, 10 bits each (proven)
This test uses the brightest of the six sensors, over the 2755 frames where `data_valid_asib`
is set:

| SGP4 state | Frames | Passes | Min | Median | Max |
|---|---|---|---|---|---|
| Sunlit | 1591 | 29 | 987 | 999 | 1002 |
| Earth shadow | 1164 | 25 | 8 | 8 | 9 |

- There is no overlap: every sunlit frame has a sensor near full scale, and every shadow frame
  has all six near zero.
- Each sensor on its own shows the same split: shadow p90 ≤ 8, sunlit median 213 to 992.
- No pass in the sample crosses the shadow edge, so this compares passes, not a transition.

![sun sensors vs shadow](img/jy1sat-eclipse.png)

### `data_valid_*` flags (proven as block gates)
When a flag is clear, its block's channels reduce to a zero block or one fixed fill:

| Flag | Clear: frames / distinct tuples | Set: frames / distinct tuples |
|---|---|---|
| `data_valid_eps` | 3509 / 2 | 58 / 35 |
| `data_valid_imtq` | 2591 / 2 | 976 / 10 |
| `data_valid_asib` | 812 / 5 | 2755 / 1899 |
| `data_valid_rf` | 812 / 2 | 2755 / 1238 |
| `data_valid_pa` | 812 / 2 | 2755 / 2501 |

- The ASIB fill is 0x55 starting exactly at the sheet's ASIB boundary. The sun sensors then read
  341 = 0b0101010101.
- The ASIB count includes `imtq_uptime`, which sits inside the ASIB bit range.
- `data_valid_asib`, `_rf` and `_pa` were equal on every frame. All three cleared from
  2026-12-02 on.
- `data_valid_ants_bus_a` and `_b` follow the same pattern (2755 set / 812 clear).

### Consistent with the sheet, not proven
These are the 58 EPS-valid frames, all from one shadow pass and its overlapping neighbour on
2026-12-01 near 20:00Z:

- `battery_voltage`: 8031..8069 (mV per the sheet).
- `photo_current_1/2/3`: 0, 0, 6; `total_photo_current`: 32. Near zero, as expected in shadow.
- `photo_voltage_1/2/3`: 303, 313, 293.
- `total_system_current`: 167..248.
- `battery_temp`: 6..8; `boost_converter_temp_1/2/3`: 4..8.
- `reboot_count` 38, `reset_cause` 3, `power_point_tracking_mode` 1.

No EPS-valid frame was taken in sunlight. Without one, the photo channels cannot be shown to
respond to the Sun, so the EPS names are not counted as proven.

**Exhaustive Network pull (2026-12-04, `telemetry/jy1sat_eps_hunt.py`).** To get sunlit EPS frames
without a SatNOGS DB token, every demod file of every SatNOGS Network observation that still has
any was fetched (polite: listings 1 per 5 s, full Retry-After on 429; S3 files one at a time):

- All 85 `status=good` observations from 2026-11-13 to 12-04 carry 0x10 frames (1935+ files).
  EPS is valid in exactly 2 of them, the same 2026-12-01 ~20:00Z shadow pass seen by two
  stations: the same 58 frames as above. Sunlit EPS-valid frames: **0**.
- Observations before 2026-11-13 (walked back to 2026-01-23 before a 52-minute 429) list no
  demod files, or only files with no 0x10 frame (SSDV/CW, as the quarterly sample found back
  to 2019).
- Observations in any other vetting state (`unknown`, `failed`, `future`) list no demod data.

So the Network API holds 58 EPS-valid frames, all in shadow, and nothing else. The ~200 sunlit
plus shadow frames the solar-split test needs do not exist there today; no EPS field is
promoted. Rerunning `jy1sat_eps_hunt.py` picks up any new EPS-valid pass (bodies are cached),
and `jy1sat_check.py --frames ... out/jy1sat/eps_hunt.json` already reports the split
(`eclipse.eps_by_shadow`).

### Published only (no on-air behaviour that tests the name)
- **iMTQ:** `imtq_mode` (0 in every valid frame), `imtq_error_code` (0),
  `imtq_configuration_set` (1). `imtq_mcu_temperature` reads 0..8 and 255.
- **ASIB buses:** `bus_3v3_voltage` reads 511/512; `bus_5v_voltage` reads 0.
- **RF:** `rx_doppler` 148..211, `rx_rssi` 255, `rf_temperature` 229..242, `rx_current` 63..64,
  `tx_current_3v3` 116..147, `tx_current_5v` 54..60.
- **PA and antennas:** `pa_reverse_power` 33..82, `pa_forward_power` 41..255,
  `pa_board_temperature` 187..204, `pa_board_current` 126..255, `ants_temp_0/1` 160..175.
- **Antenna deployment:** `ants_deployment_0..3` are all 1.
- **DTMF:** `dtmf_command_count`, `dtmf_last_command`, `dtmf_command_success` vary, but have no
  outside reference.
- **Status flags:**
  - `in_eclipse_mode` reads **1 on every frame**: 2015 sunlit and 1552 in shadow. In this
    period it does not track Earth shadow. The bit position is fixed by the oracle; what the
    flag means could not be tested.
  - `in_safe_mode` 0, `hardware_abf` 1, `software_abf` 0, `deployment_wait_at_next_boot` 0.
    All constant.

## Tests
The tests (`tests/test_jy1sat.py`) run on real frames only:

- every field equals the gr-satellites decode of the same frame;
- a frame with extended header 0x08 is rejected;
- `sequence_number` follows 120 s steps and `imtq_uptime` follows 5 s steps through a 30-frame
  run from one pass;
- the sun sensors go dark in SGP4 shadow. Each fixture frame carries its pass TLE and the
  computed shadow state.

**Mutation check.** The RTT block was shifted one bit either way. A shift of +1 breaks both
counter checks. A shift of -1 breaks the uptime and sun-sensor checks.

The tests ran on the host: 47 passed.

## Caveats
- **Narrow window.** All usable frames are from 2026-11-17 to 2026-12-04. In older eras, Network
  demod files hold only SSDV images and CW text. EPS, iMTQ mode and the payload were never
  exercised beyond what is listed here.
- **Frame time is the demod file timestamp.** Pairs from overlapping stations can disagree by a
  few seconds. That is why the uptime slack in the test is 3 ticks.
- **Payload not decoded.** The 200-byte payload (whole orbit, high resolution, fitter, SSDV) is
  left as raw bytes; its JY1Sat layout was not checked.
- **No units.** Nothing is converted to physical units, because the sheet and gr-satellites
  disagree on several calibrations.

## Sources
- FUNcube JY1Sat page and data pack:
  https://funcube.org.uk/2018/11/15/jy1sat/,
  https://funcube.org.uk/wp-content/uploads/2018/11/jy1sat_data_budget-with-tlm-equations-2f.xls
- gr-satellites `python/telemetry/funcube.py` at `ce0571b0efa6b5d76951c55a0300af81cd518600`.
- SatNOGS Network observations and demod files for NORAD 43803 (CC BY-SA 4.0); each fixture
  frame links its observation: https://network.satnogs.org/
- TLEs are those stored in each SatNOGS observation record.

---
Note: the `out/` files named in this report are local run output and are not included in this repository.
