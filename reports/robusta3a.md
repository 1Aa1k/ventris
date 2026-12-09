# ROBUSTA-3A (NORAD 60243) telemetry: layout worked out from real frames and the CSUM dashboard

Decoder: `ksy/robusta3a.ksy` (proven fields only). Tests: `tests/test_robusta3a.py`, 3366
tests on 1624 real frames (147 distinct beacons, 32 of them 223-byte) plus 91 dashboard
snapshots in `tests/fixtures/robusta3a_frames.json`. All pass on a build machine; mutation check
`telemetry/robusta3a_mutate.sh`: 52 of 52 mutants caught (fields mis-read, shifted, swapped,
unsigned, wrong scale, no half-bin offset, beacon gate loosened, 11 on the 223-byte EPS
block). Suite runs in ~5 s.

**Verdict: PARTIAL, most of the beacon named.** No frame layout is published. The block
structure is proven (TLV records, five subsystem blocks with id and onboard Unix time).
Named fields reproduce the CSUM public dashboard:

- Counters (any pane within 20 tx counts): the five reset counters, OBDH scheduled commands
  and FAT0/FAT1 free space, TTC radio rx, CRC and format fail counters; TTC radio tx and CAN
  rx/tx on the counter track.
- **Exact tx-gap-0 pairs (2026-12-07, 8 pairs)**: ADCS pointing error, gyro x/y/z,
  magnetometer x/y/z, reaction wheels 1-3; EPS BMS voltage and current, bus voltage and
  current, DOD, battery / RW / S-band heater temperatures; TEMP_PA and the three SOM
  temperatures. Every one matches at every gap-0 pair carrying it (8/8, or 3/3 for the
  csum-only BMS and bus current) with at least two different nonzero values.

The 2026-12-05 near-pair rule (below) is retired: every field it named now passes the
strict rule.

## 2026-12-07 223-byte beacon: EPS block re-proven

From 2026-12-07 ~17:31Z the beacon is 223 bytes, after an onboard reset (the TTC tx and rx
counters restarted at 0, TTC NB_OF_RESET stepped). OBDH, ADCS, TTC and MISSION_CTL blocks
are unchanged; the EPS block grew 59 -> 63 bytes. Item layout (after the 6-byte block
header), tags proven where a field is named:

`0b bms_v u2 | 0c bms_i s2 | 0d dod u1 | 0e ?? u2 (new) | 1b sp_x sp_y xn xp yn yp (6 x u2) |
2f bus_v u2 | 30 bus_i s2 | 37 bat1 bat2 | 38 rw1 rw2 | 39 sband1 sband2 | 12 bytes tail |
f2 nb_of_reset u2 | ff 00 36`

Every item after DOD sits 3 bytes further on than in the 219-byte layout, the reset counter 4.

Evidence: SatNOGS frames around the post-change dashboard snapshots (17:20-17:50Z,
19:00-19:30Z; 1097 frames from 11 observations, 32 distinct 223-byte beacons) give **6 exact
tx-gap-0 panes on 5 distinct 223-byte beacons**: csum 17:33:04, 17:35:28, 17:36:27, 17:37:26,
19:12:37Z and ham 19:12:40Z (same beacon as the 19:12:37 csum pane).

A seventh pane, csum 19:11:36Z, shows tx 4799 like the PE0SAT-11 beacon of 19:11:27Z, but it
is not that beacon: wheels, gyro, magnetometer and pointing error (all proven fields) differ
(rw1 974 frame vs 945 pane), and its measurement time is 9-17 s from every block clock of
beacon 4799, while at all 8 true csum gap-0 panes so far (3 on 219-byte, 5 on 223-byte
beacons) the measurement time equals one block clock to the second. Pairing now requires that (csum
panes only, |dt| <= 2 s) and the same TTC NB_OF_RESET (so a pane after the reset cannot pair
with a beacon of the previous boot at a similar tx count).

Named on the 223-byte beacon (`eps_beacon_223`), each exact at every gap-0 pane carrying it
with at least two different nonzero values on 223-byte beacons alone:

- BMS voltage 5/5 (7666..7723 mV), BMS current 5/5 (-1409..-399 mA), bus current 5/5
  (371..1386 mA): csum pane only
- DOD 6/6 (1, 2 %), bus voltage 6/6 (7528..7696 mV)
- heater temperatures: battery 2 6/6 (15, 16), RW 1/2 6/6 (0..8, 1..7), S-band 1/2 6/6
  (-24..-21, -27..-19 degC)
- **new**: SP_Y voltage 6/6 (3894 and 2 mV nonzero, 0 in shadow)
- EPS NB_OF_RESET 6/6 (28183, slow counter, as in the 219-byte layout)

Seen, not named:

- battery heater 1: equals the dashboard at 6/6 but read 16 degC at every one
- SP_X voltage and SP XN/XP/YN/YP currents: equal at 6/6, nonzero only in the one sunlit
  pair (7437 mV; 417, 0, 4, 3 mA)
- `0e` u2: 0x8408 in all 32 beacons; no dashboard number equals it
- tail `5a xx | 6e 02 | 6f 00 01 | 70 00 00 xx xx` (old `6f 00 09 56 00 57 00 5a 10 6e 01`):
  read as `70` + u4, the last four bytes fall by ~1 per second (21960 at 17:33:04Z, 15984 at
  19:12:37Z, 5976 counts in 5973 s), a countdown that would reach 0 near 23:39Z. The
  dashboard shows EOL_STAGE = START_IMMINENT and SS_MODE = EPS_STANDBY as text only, so
  nothing proves what it counts.

Gyro scale refit: with the 223-byte pairs (31 gap-0 gyro points), k = 0.007781 misses two
(1.724 and -0.339 deg/s); the feasible range with the half-bin offset is
[0.0077817, 0.0077826], so the decoder now uses 0.0077821 (equals 1/128.5 to 7 digits,
not claimed as the definition).

Data: SatNOGS Network frames (CC BY-SA 4.0), `out/robusta3a/net/frames_223_a.json`;
dashboard `out/robusta3a/dash.jsonl` (a scheduled poller).

## 2026-12-07 recheck: 8 exact pairs

A scheduled sampler sampled SatNOGS frames around each new dashboard snapshot from
2026-12-05 to 12-07 and found 8 panes carrying the same TTC tx count as a beacon:

- csum 2026-12-05 02:28:33Z = PE0SAT-31; csum 12-06 00:35:37Z = PE0SAT-11; ham 12-06
  17:46:36Z = EA5WA; ham 17:49:35Z and 17:50:35Z = SatNOGS_Pecna_1_UHF; ham 19:24:36Z and
  19:25:35Z = PE0SAT-21; csum 12-07 15:57:31Z = EU1AEM.

Findings:

- **Pointing error, magnetometer** were off by a constant factor at every pair (0.1820 and
  0.8193), so the offset was right and only the scale was wrong.
  - Pointing error = raw u16 * 0.00549325 deg. That is a hair above 180/32768: the raw
    30435 pair (dashboard 167.187) pins k to [0.00549323, 0.00549326], and 180/32768
    gives 167.184.
  - Magnetometer = (raw s16 + 0.5) * 0.122072 (about 1/8.192). Any k in [0.1220695,
    0.1220764] with offset 0.45-0.55 fits 24/24; plain raw/8.192 misses one by 0.0001.
- **Gyro** = (raw s16 + 0.5) * 0.007781, least squares over 24 points (raw -35..188),
  residuals inside the dashboard's 3-decimal rounding. No clean constant found for k.
  For gyro and magnetometer the dashboard shows the middle of each quantisation bin.
- **Wheels, BMS/bus current, DOD, RW heaters**: exact at every pair, values varying (wheel 1
  -1943..12000).
- **Bus current, ham pane**: the ham pane's `EPS.CURRENT` reads 176/188 while the beacon
  reads 369..825. It is a different quantity, so only the csum pane key is used.
- **Temperatures** (TEMP_PA, SOM x3) match 8/8 at gap 0 but drift up to 3 degC across the 20
  tx counts the old counter test allowed, so they are now tested at gap 0 only.
- **Two type-5 219-byte frames were stored housekeeping** (`03_15361.HK`, `03_15369.HK`, chunk
  5): the old beacon gate (type 5 and 219 bytes) let them through. The gate now also needs
  frame byte 21 = 0x30 (first record a subsystem block, not a 0x39 file name), in the ksy
  (`first_record_tag`) and in `robusta3a_check.is_beacon`.
- One HK frame (2026-12-05 18:00:01, 58 bytes) is cut short in reception; the fixture now
  keeps only frames whose TLV records end exactly at the last byte.
- The dashboard tx counter can run late: csum 12-06 00:36:13 is 39 s after a beacon 2 counts
  earlier (beacon steps measure 13.5-18.5 s per count). The counter counts packets sent, so
  a skipped beacon stretches the time without moving the count. The test now requires
  panes never faster than the beacons and 90% inside the range.

## Premise check

- NORAD 60243, ROBUSTA-3A, CSUM (Centre Spatial Universitaire de Montpellier). AX.25 UI
  frames, source FX6FRD, destination F4KJX.
- No satnogs-decoders ksy, no gr-satellites telemetry definition beyond AX.25, no published
  frame description.
- The CSUM public dashboard `https://ddp.csum.umontpellier.fr/rob3a/public` is static HTML
  (read with plain HTTP, no browser). It has two panes: "ham" (values from amateur uploads,
  with a ground reception time) and "csum" (values from the CSUM station, with an onboard
  time). Both show decoded values of the latest beacon only, under the dashboard's own field
  names (e.g. `OBDH.NB_OF_RESET`, `TTC.RADIO_TEMP`).

## Data and method

- `telemetry/robusta3a_dash.py poll` fetched the dashboard every 60 s and stored a snapshot
  whenever the values changed (`out/robusta3a/dash.jsonl`, raw pages in
  `out/robusta3a/dash_html/`). One distinct snapshot arrived (fetched 2026-12-05 00:12Z):
  ham pane ground time 2026-12-04 19:52:04, csum pane onboard time 19:54:59. The amateur
  uploader feeding the ham pane passes rarely, so no second snapshot came in before writing.
- `telemetry/robusta3a_sample.py` (run on a build machine, one Network API request
  every 5 s, Retry-After honoured) pulled every demod file of observations in two windows:
  2026-11-20 to 12-01 (543 frames, earliest beacon Nov 28) and 2026-12-01 to 12-05 (226 frames). After dedup:
  662 frames from 21 observations, 8 stations (9V1KG, DEX-X, EU1AEM, PE0SAT-11/12/21/31,
  UX5UL): 43 distinct real-time beacons, 555 stored-housekeeping frames, 64 log-file chunks.
- `telemetry/robusta3a_verify.py` pairs each dashboard pane with the nearest beacon on the
  TTC radio tx counter (within 24 h) and compares every candidate field.
- `telemetry/robusta3a_physics.py` checks clock, counters, Earth shadow (SGP4) and
  magnetometer norm (IGRF) across all 43 beacons (`out/robusta3a/physics.json`).
- A name is given only when the field reproduces the dashboard value. Everything else is
  `unknown_<n>`.

## Frame structure

- Bytes 0-15: AX.25 header, FX6FRD to F4KJX, ctl 0x03, pid 0xf0.
- Bytes 16-19: `83 02 <count> 00` (the count byte changes per packet; not named).
- Byte 20: packet type. 5 = real-time beacon (219 bytes). Stored-housekeeping chunk number 5
  also puts 5 here, so the beacon decode is gated on type 5 AND 219 bytes.
- From byte 21: TLV records `[tag u1, len u1, body]` to the end of the frame.
  - Tag 0x30, subsystem block: `[0x00, subsystem id u1, unix time u4 BE, items]`.
  - Tag 0x39, file name: `NN_xxxxx.HK` (stored housekeeping, 0x30 blocks follow) or
    `NN_xxxxx.LOG` (no blocks).
- **Subsystem ids**: 1 OBDH, 2 ADCS, 3 EPS, 4 TTC, 11 MISSION_CTL. In 555 of 555 distinct
  HK frames, the file-name prefix NN equals the id of every block in the frame (02 x362,
  01 x105, 11 x68, 03 x17, 04 x3), and each block's reset counter reproduces that
  subsystem's NB_OF_RESET on the dashboard.
- **Beacon**: records 0-4 = OBDH, ADCS, EPS, TTC, MISSION_CTL blocks, at frame offsets
  21/45/104/165/201. Inside a block, items are `[param id u1, value]` in a fixed layout.
  Param 0xf2 + u2 is NB_OF_RESET in all five blocks; 0xfa + s1 is SOM_TEMPERATURE in ADCS,
  TTC and MISSION_CTL.
- **Onboard clock**: block unix time minus SatNOGS demod file time lies in -24..+7 s in
  43 of 43 beacons (per-block medians: OBDH -2, ADCS -3, EPS -11, TTC -4, MCTL -11 s).
  The 2026-12-04 fixture rebuild (76 beacons) adds five beacons of 2026-11-26/27 at up to
  +29 s (PE0SAT-11, PE0SAT-31, DEX-ONE); the test window is now -30..+35 s.

## Proven fields

Dashboard pairing: the ham pane is the beacon 2 TTC tx counts after the SatNOGS frame of
2026-12-04 19:51:32 (PE0SAT-21, tx 52436, dashboard tx 52438); the csum pane is 14 counts
after it (tx 52450). Slow counters and temperatures must match exactly at both gaps.

- `obdh_nb_of_reset` (1524), `adcs_nb_of_reset` (642), `eps_nb_of_reset` (28181),
  `ttc_nb_of_reset` (1036), `mctl_nb_of_reset` (193): exact on both panes; also equal the
  reset counters in HK blocks with the matching subsystem id.
- `obdh_nb_of_scheduled_cmd` (15), `obdh_fat0_free_space_pct` (69),
  `obdh_fat1_free_space_pct` (87): exact on both panes; FAT0/FAT1 swap is a killed mutation.
- `adcs_som_temperature` (18), `ttc_som_temperature` (18), `mctl_som_temperature` (23),
  `ttc_temp_pa` (11, dashboard `TTC.RADIO_TEMP` / PA temperature): exact on both panes.
- `ttc_radio_rx_pkt_cntr` (581), `ttc_radio_rx_pkt_crc_fail_cntr` (0),
  `ttc_radio_rx_pkt_format_fail` (0): exact on both panes; rx monotonic across 43 beacons,
  CRC and format fail 0 in all.
- `ttc_radio_tx_pkt_cntr`: monotonic mod 2^16 across 43 beacons (one wrap, Nov 29-30),
  0.124 counts/s; the pane gaps (2 and 14 counts) match their time offsets (32 s and 211 s,
  about 16 s and 15 s per count against 13.5-18 s measured between consecutive beacons).
- `ttc_can_rx_pkt_cntr`, `ttc_can_tx_pkt_cntr`: both panes sit on the frame track. Between
  consecutive beacons CAN rx grows 69-92.5 and CAN tx 1.5-2.5 per tx count; the ham pane
  gives 140/2 = 70 and 4/2 = 2, the csum pane 1066/14 = 76 and 24/14 = 1.7.
- `{obdh,adcs,eps,ttc,mctl}_unix_time`: onboard clock within -24..+29 s of reception, above.

The signed type (s1) of the temperatures is not proven: every value seen is positive. The
dashboard does show negative temperatures elsewhere (SBAND heaters -22), so s1 is the
working read.

## Seen but not named

- ADCS item 0x17, six u16: all 0x8000 in every shadow frame, other values when sunlit. Looks
  like sun sensors with an invalid marker; not on the dashboard.
- EPS item 0x1b, six u16. The first two equal the dashboard's solar X/Y voltage at all 8
  gap-0 pairs, but 7 of those read 0 (shadow) and only one is nonzero (6101 / 32). That is
  below the two-different-nonzero-values bar, so not named. Words 3-6 are not on the
  dashboard.

## Near-pair rule (slow fields) - RETIRED 2026-12-07

Kept for the record. All six fields below now match exactly at 3 or 8 gap-0 pairs, so
the strict rule covers them and the near-pair tests were removed. heater_sband_2's one-step
drift rose to 2 in the larger fixture, so it would no longer count as slow anyway.


Approved on 2026-12-04 as a looser rule for slow-changing fields only. **This is
weaker evidence than the two-exact-gap-0 rule used for every other named field**: the
second match is a dashboard pane one beacon away, compared within a measured drift bound,
not the same transmission.

Rule:
1. Slow is measured, not assumed. In the SatNOGS frames (76 distinct beacons), consecutive
   beacons step the TTC tx counter by 2 (37 pairs, about 30 s apart; 28 pairs at 4 counts).
   Each candidate's max change over one beacon step (tx +2) and two (tx +4) is its drift
   bound. Slow = drift small against the value (voltages: under 2%) or, for temperatures in
   degC, at most 1 LSB and under 10% of the observed span.
2. For slow fields only, a dashboard pane whose nearest beacon is within |gap| <= 2 tx counts
   (one beacon step, the strict reading of "2 transmissions") is the second match if the
   dashboard value lies within the one-step drift bound of the beacon value.
3. Zero or constant values never count (solar X/Y stay unknown).
4. Fast fields (wheel RPM, currents) still need a second exact gap-0 pair.
5. No invented frames or values: every number below is from `out/robusta3a/net/frames*.json`
   and `out/robusta3a/dash.jsonl` (6 snapshots) and is in the test fixture.

Measured drift (max |change|, one step / two steps, range over all beacons):

- Slow: BMS voltage 27 / 43 mV on 7529-7726; bus voltage 80 / 96 mV on 7384-7688; heater
  BAT 1 and 2, SBAND 1 and 2: 1 / 1 degC on spans of 11-14 degC.
- Not slow: wheels 888-9101 RPM per step, BMS current 1027, bus current 584 (mA scale), RW
  heaters 2 / 2 and 1 / 2 on 0..7, DOD 1 / 1 on 1..7.

Gap-0 pair for all six: csum pane 2026-12-05 02:28:33Z = PE0SAT-31 beacon 02:28:34Z, tx 54024.
Near panes: A = csum 02:29:01Z (gap +2), B = ham 02:28:04Z (gap -2), C = ham 2026-12-04
19:52:04Z (gap +2 from PE0SAT-21 beacon 19:51:32Z, tx 52436; a different pass). The ham
pane has no BMS voltage.

- **eps_bms_voltage** (EPS 0x0b u16, mV): gap 0 7578 = 7578; A 7573 vs 7578 (|d| 5);
  bound 27.
- **eps_bus_voltage** (EPS 0x2f u16, mV): gap 0 7432 = 7432; A 7432 (|d| 0), B 7440 (8),
  C 7664 vs 7672 (8); bound 80.
- **eps_heater_bat_1** (EPS 0x37 first s8, degC): gap 0 7 = 7; A 7, B 7, C 15 vs 16 (1);
  bound 1.
- **eps_heater_bat_2** (EPS 0x37 second s8): gap 0 6 = 6; A 6, B 6, C 15 vs 15; bound 1.
- **eps_heater_sband_1** (EPS 0x39 first s8, MEAS_1_CONT): gap 0 -29 = -29; A -29, B -29,
  C -22 vs -22; bound 1.
- **eps_heater_sband_2** (EPS 0x39 second s8, MEAS_2_ANT): gap 0 -34 = -34; A -34, B -34,
  C -23 vs -23; bound 1.

The tests check all three legs per field: the one-step drift in the fixture equals the stated
bound and the field is not constant; the gap-0 value equals the dashboard and is nonzero;
every pane within 2 tx counts is nonzero and within the bound.

## Unknown ranges

All bytes in the type-5 beacon not named above stay `unknown_<n>` (n = item offset inside its
block): OBDH 0-5, ADCS 0-5, 23-35 (0x17 block) and 48-end, EPS 8-20 (0x1b block), 36-46
and 50-end, TTC 17-19 and 23-end, MISSION_CTL 0-2 and 5-6. Stored-housekeeping blocks and
other packet types are kept raw.

## Reproduce

```
# dashboard poller (local, plain HTTP, one GET a minute)
python3 telemetry/robusta3a_dash.py poll --out out/robusta3a/dash.jsonl \
    --html-dir out/robusta3a/dash_html --every 60 --hours 30
# frames
python3 telemetry/robusta3a_sample.py \
    --window 2026-12-04T12:00:00Z/2026-12-05T06:00:00Z --window 2026-12-01T00:00:00Z/2026-12-04T12:00:00Z \
    --max-obs 70 --out out/robusta3a/net/frames.json
python3 telemetry/robusta3a_sample.py \
    --window 2026-11-20T00:00:00Z/2026-12-01T00:00:00Z --max-obs 40 --out out/robusta3a/net/frames_nov.json
# analysis (local)
python3 telemetry/robusta3a_verify.py out/robusta3a/net/frames*.json \
    --dash out/robusta3a/dash.jsonl
python3 telemetry/robusta3a_physics.py out/robusta3a/net/frames*.json \
    --json out/robusta3a/physics.json
# frames from the scheduled sampler go in out/robusta3a/net/
python3 telemetry/robusta3a_fixture.py out/robusta3a/net/*.json \
    --dash out/robusta3a/dash.jsonl --out tests/fixtures/robusta3a_frames.json
# tests and mutation check
timeout -s INT 300 python3 -m pytest -q tests/test_robusta3a.py
timeout -s INT 2400 bash telemetry/robusta3a_mutate.sh
```

Next: the 0x17 sun sensors and 0x1b solar words need dashboard values in sunlight; a second
sunlit gap-0 pair would settle solar X/Y. the scheduled sampler is stopped; rerun the sampler by hand if wanted.
