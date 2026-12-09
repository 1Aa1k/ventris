# FUNcube-1 (AO-73, NORAD 39444) ageing study

Question: how have battery, temperatures and solar-panel outputs changed over the satellite's life?

Short answer: the public frame record covers only **2020-11 to 2026-11** (6 years of a 13-year life), not launch onward. Over that window, sunlit **battery voltage, system current, total photo current and two of the three panel voltages show no resolved trend**. The one large change is a **step in 2021-09/10**: total photo current rose (raw ~200 to ~360) and all three panel voltages fell (~4300 to ~3800 raw). It coincides with AMSAT-UK's report that the satellite returned to full sunlight (2021-09-15). It is not a gradual decline. Several temperatures show small resolved full-period declines of about 1 to 1.7 per year, in raw counts or unpublished units. After the 2021 step, only one of those stays resolved, solar panel X− at −0.68/yr.

Machine-readable numbers: `reports/funcube1-ageing.json`. Charts: `reports/img/`.

## 1. Source and licence

| Source | What it holds | Usable? |
|---|---|---|
| SatNOGS Network, https://network.satnogs.org/ (data CC BY-SA 4.0) | Observations from 2015-10-15 (obs id 49). Demodulated frame files on Wasabi S3. | **Yes, from 2020-08.** Earlier observations carry `demoddata: []` |
| archive.org `satnogs-observations-*` items | Archived SatNOGS observations, about 10 GB zips of 1000 observations each | Audio only. The zip listing for obs 1785001-1786000 had 934 `.ogg` and no frame files |
| AMSAT-UK FUNcube Data Warehouse, http://data.amsat-uk.org/ui/fc1-fm and API http://data.funcube.org.uk/fcdwfuncube1/data/realtime | Latest values only | No history endpoint found. The old weekly WOD CSV page returns 404. No data licence stated |
| SatNOGS DB `/api/telemetry/?satellite=39444` | Decoded telemetry | Needs a token (HTTP 401) |

The earliest SatNOGS frames found come from the 2020-08 sample (1 of 25 listed observations had frames). Those 2020-08 to 2020-10 files were not 256-byte frames. The first decodable frame is **2020-11-30T06:07:22Z**. Pre-2020 FUNcube-1 data would mean demodulating the archived audio, which was not done here.

## 2. Sample (not a bulk pull)

Script: `telemetry/ageing_sample.py`. For each calendar month 2019-01 to 2026-11 it reads one listing page (`status=good`, 25 observations), takes up to 4 observations from distinct stations that have frame files, and up to 3 files spread over each observation. Requests were spaced at 5 s or more, Retry-After was honoured, and there were 0 HTTP 429 responses. The run ended with requests counter 654 (the counter restarts with the process, so this is the resumed run's count). Raw output (`out/ageing/frames.json`) and run log are not included in this repository; the frames can be re-fetched from SatNOGS Network with the script.

Decoding used `ksy/funcube1.ksy` only (`telemetry/ageing_decode.py`):

| Count | Frames |
|---|---|
| Files fetched | 612 |
| Not 256 bytes (sizes 0 B to 2.5 MB; not FUNcube frames) | 32 |
| Rejected by the ksy (`ValidationGreaterThanError`) | 2 |
| Decoded | 578 |
| Excluded: station 1763 (M2Mstation), see below | 11 |
| **Analysed** | **567 frames, 207 observations, 44 stations, 71 months** |

Months per year: 2020: 2, 2021: 12, 2022: 12, 2023: 12, 2024: 12, 2025: 11, 2026: 10.

FEC failures cannot be counted. gr-satellites drops a frame that fails Reed-Solomon before it is published (`lib/decode_rs_impl.cc` L150-154 at commit ce0571b), so such frames never reach SatNOGS.

**Station 1763 exclusion.** All 11 of its frames show `reboot_count` exactly 144 below the value every other station decoded in the same month (1321 vs 1465, 1328 vs 1472, 1331 vs 1475). Its `battery_voltage` reads about 13650 against about 7744 from the others. These frames pass the ksy but are inconsistent with the satellite, so they are excluded and counted above.

## 3. Method

Script: `telemetry/ageing_analyse.py`.
- **Sunlit vs eclipse.** A frame is in eclipse when `total_photo_current` is 10 or less (raw). The sample histogram has a clean gap: 41 frames at 0-4 and none from 5 to 99. Result: 526 sunlit and 41 eclipse frames.
- **Monthly summary.** Per channel and state: the monthly median, with the IQR shown as a band in the charts.
- **Trend.** OLS on the monthly medians: y = a + b·years + annual sin/cos. The 95% CI on b comes from a whole-calendar-year block bootstrap (2000 reps, seed 39444). A trend is "resolved" only if the CI excludes 0 and the series has at least 24 months over at least 3 years.
- **Step.** The best two-segment split, with each segment at least 6 months. It is flagged when |Δ| > 4 × the pooled MAD-sigma.

## 4. Results, sunlit frames (slope per year, 95% CI)

Units: raw count unless stated. "Units not published" means the gr-satellites conversion is applied, but no source states the unit (`telemetry/funcube1_units.py`).

| Channel | Median 2020-11 → 2026-11 | Full-period slope | Resolved? | Since 2021-10 |
|---|---|---|---|---|
| Battery voltage | 8292 → 7826 | −25.8 [−129.4, 70.0] | no | +46.1 [−23.1, 81.4] |
| Total system current | 146 → 221.5 | +2.5 [−6.0, 11.5] | no | −1.3 [−9.6, 11.9] |
| Total photo current | 156 → 341.5 | +16.1 [−9.5, 47.4] | no; **step +161.5 at 2021-10** | −6.6 [−12.7, 5.0] |
| Photo voltage 1 | 4315 → 3655.5 | −64.8 [−149.6, 8.5] | no | −0.8 [−33.9, 17.4] |
| Photo voltage 2 | 4293 → 3745 | −86.7 [−143.9, −32.5] | **yes**; step −537 at 2021-10 | −29.6 [−58.9, 4.3], no |
| Photo voltage 3 | 4298 → 3756 | −68.3 [−148.6, 2.7] | no; step −514 at 2021-10 | +2.8 [−11.6, 37.0] |
| Battery temp | 28 → 20.5 | −1.27 [−2.99, −0.10] | yes | −0.95 [−4.03, 0.63], no |
| Boost converter temp 1 / 2 / 3 | about 28 → 20 | −1.34 / −1.36 / −1.24, all CIs exclude 0 | yes | not refit |
| RF board temp (units not published) | 30.0 → 22.3 | −1.25 [−3.02, −0.02] | yes | not refit |
| Panel temp X+ (units not published) | 9.0 → 21.1 | −0.70 [−1.34, −0.12] | yes | not refit |
| Panel temp X− (units not published) | 39.7 → 21.2 | −1.24 [−2.49, −0.37] | yes | −0.68 [−1.70, −0.01], **yes** |
| Panel temp Y+ (units not published) | 15.8 → 19.7 | −0.40 [−1.34, 0.93] | no | not refit |
| Panel temp Y− (units not published) | 30.3 → 16.1 | −1.66 [−3.41, −0.56] | yes | −0.78 [−2.33, 0.39], no |
| PA board temp | 121 → 131 | +3.74 [0.35, 8.79] | yes | +1.98 [−1.45, 8.41], no |
| PA forward power (mW, Handbook) | 35.9 → 330.3 | −4.0 [−35.8, 40.9] | no | not refit |
| PA board current (mA, Handbook) | 37.7 → 106.4 | +0.7 [−6.2, 10.7] | no | not refit |
| 3.3 V / 5 V bus (units not published) | 3276 / 4956, flat | ≈0 | no | not refit |

Note the X+ row: its fitted slope is negative while its endpoint medians rise. The fit includes annual terms and uses every month, so a slope and two endpoints can disagree.

Eclipse frames: only 17 months have any. No eclipse trend meets the 24-month rule. The eclipse photo-voltage series are near 0 by construction.

Every full-period resolved temperature trend fits on a series that contains the 2021 change into full sunlight. Refit on 2021-10 onward, only panel X− stays resolved. Treat the full-period temperature slopes as orbit and mode effects first; cell ageing is not supported by this data.

## 5. Steps, gaps and modes (with sources)

Dotted lines on the charts mark these events:
- 2020-06-01, eclipses return after about 8 months in continuous sun: https://amsat-uk.org/2020/06/01/funcube-1-no-longer-in-full-sunlight/
- 2021-09-15, back to full sunlight and continuous telemetry: https://amsat-uk.org/2021/09/15/funcube-1-ao73-returns-to-full-sunlight-and-continuous-telemetry-mode/. This matches the photo-current and panel-voltage step found at 2021-10.
- 2021-11-18, switched to safe mode: https://amsat-uk.org/2021/11/21/funcube-1-ao73-celebrating-eight-years-in-orbit/. `in_safe_mode` is set in 10 frames in 2021 and 8 in 2023.
- 2022-06-13, high-power telemetry in sunlight, receive only in eclipse: https://amsat-uk.org/2022/06/13/funcube-1-ao73-update/ (also https://amsat-uk.org/2022/11/22/funcube-1-nine-years-in-orbit/)
- 2023-12-13, transponder back after a year of battery management; battery quoted "between 8.13 in sunlight and 7.8V at the end of eclipse": https://amsat-uk.org/2023/12/13/ao-73-back-in-transponder-mode/
- Earlier context: 2014-04-07, weekend transponder (https://amsat-uk.org/2014/04/07/funcube-1-transponder-to-be-active-weekends/); 2018-10-08, full-time amateur mode (https://amsat-uk.org/2018/10/08/funcube-operations/).
- `in_eclipse_mode` frames per year: 2020: 6, 2021: 29, 2022: 33, 2023: 13, 2024: 84, 2025: 84, 2026: 30. See `reports/img/funcube1-coverage.png`.
- `reboot_count` (excluding station 1763) rose from 1377 to 1475 over the window. The largest jump, 1377 → 1463, falls between the 2021-11-30 and 2021-12-31 samples, around the 2021-11-18 safe-mode switch.
- Gaps: 2020-08 to 2020-10 had files but none decodable. From 2020-11 on, two months have no data, 2025-11 and 2026-03: none of their 25 listed observations had frame files.

Observation, not a unit claim: the warehouse API returned `batteryVolts` 7795, and our sunlit raw `battery_voltage` medians are about 7700-8300. AMSAT-UK quotes 7.8-8.13 V. That suggests millivolts, but no source publishes it, so it stays a raw count here.

## 6. Caveats

1. **No 2013-2020 baseline.** The ageing since launch cannot be measured from public frames. The demodulated record starts in 2020-11.
2. **Orbit confounder.** Eclipse fraction changed over the years (sections above), so sunlit temperatures and panel voltages track orbit and operating mode as much as age.
3. **Late-month bias.** Listing page 1 is the newest 25 observations of each month, so nearly every sample frame falls in the last 1-2 days of its month (for example 2020-11-30T06:07). Monthly medians describe those days.
4. **Small eclipse sample**: 41 frames.
5. Raw counts are not converted where no unit is published (`telemetry/funcube1_units.py`).
6. **Network.** The sampler ran from a different IP than the three ingest units, so it did not share their SatNOGS API budget. It was network-bound with about 0 CPU. The link dropped once (DNS), the month was retried from cache, and no month ended up skipped.

## 7. Charts

- `reports/img/funcube1-battery-and-power.png`
- `reports/img/funcube1-solar-panels.png`
- `reports/img/funcube1-panel-temperatures.png`
- `reports/img/funcube1-internal-temperatures.png`
- `reports/img/funcube1-transmitter.png`
- `reports/img/funcube1-coverage.png`: frames per month and mode-flag shares

Data: SatNOGS Network contributors, CC BY-SA 4.0. Derived numbers in this report and in `reports/funcube1-ageing.json` are shared under the same licence.
