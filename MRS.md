# Open upstream merge requests

Snapshot of the 23 open MRs on
[librespacefoundation/satnogs/satnogs-decoders](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests),
fetched 2026-12-01 from the public GitLab API
(`/api/v4/projects/8931806/merge_requests?state=opened`, `.../merge_requests/<iid>/pipelines`, `.../diffs`).
Nothing here is merged into this fork yet.

Columns:

- **Satellite (NORAD)**: matched by name against `db.satnogs.org/api/satellites/` on 2026-12-01.
- **Upstream CI**: status of the latest MR pipeline. "0 jobs; never ran" means the pipeline object exists with
  no jobs, no start time and no duration (the jobs list on the source project is empty).
- **Tests**: whether the MR adds anything under `tests/`.
- **Our check**: each MR's `.ksy` fetched at the MR head SHA and compiled here with kaitai-struct-compiler 0.10
  (`--target python --import-path ksy`), plus `yamllint -s -c .yamllint` (upstream's lint config).
  Compile only; no MR has been decoded against real frames yet.

| MR | Title | Satellite (NORAD) | Author | Opened | Updated | Draft | Merge status | Upstream CI | Kind | Tests | Our check |
|---|---|---|---|---|---|---|---|---|---|---|---|
| [!563](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/563) | Add_MOMIJI_decoder | MOMIJI (98185, DB status "future") | citgardens | 2026-11-30 | 2026-11-30 | no | not_approved | failed (pipeline has 0 jobs; never ran) | new decoder | no | momiji.ksy: compiles; yamllint fails |
| [!559](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/559) | Add FRAMSAT-1 decoder | FRAMSAT-1 (98914) | acpatrick14 | 2026-11-27 | 2026-11-29 | no | not_approved | success | new decoder | no | framsat1.ksy: compiles; yamllint ok |
| [!558](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/558) | Draft: Add SAKHACUBE-CHOLBON packet definitions | SAKHACUBE-CHOLBON (67290) | thepetrovich | 2026-11-27 | 2026-11-29 | yes | unchecked | success | new decoder | no | sakhacubecholbon.ksy: compiles; yamllint ok |
| [!557](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/557) | Fix OBJECT E data-zone REC-I alignment: constant at +34, not +35 | OBJECT E = DB "Unknown 2026-106E" (69101) | jasonvetter92 | 2026-11-23 | 2026-11-23 | no | unchecked | failed (pipeline has 0 jobs; never ran) | new decoder | no | object_e_69101_datazone_v2.ksy: compiles; yamllint fails |
| [!556](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/556) | Add OBJECT E (NORAD 69101) data-zone record types grammar | OBJECT E = DB "Unknown 2026-106E" (69101) | jasonvetter92 | 2026-11-23 | 2026-11-23 | no | unchecked | failed (pipeline has 0 jobs; never ran) | new decoder | no | object_e_69101_datazone_v2.ksy: compiles; yamllint fails |
| [!555](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/555) | Add OBJECT E (NORAD 69101) decoder | OBJECT E = DB "Unknown 2026-106E" (69101) | jasonvetter92 | 2026-11-23 | 2026-11-23 | no | not_approved | failed (pipeline has 0 jobs; never ran) | new decoder | no | objecte69101.ksy: compiles; yamllint fails |
| [!554](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/554) | Add KSM1 telemetry decoder | KSM1 (DB has KSM1-A/B/C/D: 46912, 46914, 46906, 46907) | jasonvetter92 | 2026-11-23 | 2026-11-23 | no | unchecked | failed (pipeline has 0 jobs; never ran) | new decoder | no | ksm1.ksy: compiles; yamllint fails |
| [!553](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/553) | Add AISTECHSAT-2 decoder | AISTECHSAT-2 (43768) | jasonvetter92 | 2026-11-23 | 2026-11-23 | no | unchecked | failed (pipeline has 0 jobs; never ran) | new decoder | no | aistechsat2.ksy: compiles; yamllint fails |
| [!552](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/552) | Add GRITSS decoder | GRITSS (69931) | jasonvetter92 | 2026-11-23 | 2026-11-23 | no | unchecked | failed (pipeline has 0 jobs; never ran) | new decoder | no | gritss.ksy: compiles; yamllint fails |
| [!551](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/551) | Add KINEIS-1A decoder | KINEIS-1A (60084) | jasonvetter92 | 2026-11-23 | 2026-11-23 | no | unchecked | failed (pipeline has 0 jobs; never ran) | new decoder | no | kineis1a.ksy: compiles; yamllint fails |
| [!550](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/550) | Add PIXL-1 decoder | PIXL-1 (47448) | jasonvetter92 | 2026-11-23 | 2026-11-23 | no | unchecked | failed (pipeline has 0 jobs; never ran) | new decoder | no | pixl1.ksy: compiles; yamllint fails |
| [!547](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/547) | Add OrigamiSat-2 decoder | OrigamiSat-2 (68795) | JF9SOM | 2026-10-27 | 2026-11-16 | no | discussions_not_resolved | success | new decoder | no | origamisat2.ksy: compiles; yamllint ok |
| [!535](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/535) | Add HADES-SA temperature decoder | HADES-SA (68446) | kocwh | 2026-09-08 | 2026-09-09 | no | not_approved | success | new decoder | no | hadessa.ksy: compiles; yamllint fails |
| [!529](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/529) | Add SUCHAI-4 | SUCHAI-4 (98265) | carlgonz | 2026-07-08 | 2026-07-24 | no | unchecked | success | new decoder | no | suchai4.ksy: compiles; yamllint fails |
| [!524](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/524) | Add NORBI (46494) LoRa telemetry decoder | NORBI (46494) | lw2dtz | 2026-06-17 | 2026-06-17 | no | discussions_not_resolved | success | new decoder | no | norbi.ksy: compiles; yamllint fails |
| [!427](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/427) | INNOCUBE decoder | INNOCUBE (62616) | TilCreator | 2025-01-16 | 2025-07-04 | no | not_approved | success | new decoder | no | innocube.ksy: compiles; yamllint fails |
| [!426](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/426) | Draft:  Add new API to support storing historic telemetry records | n/a (TUBIN jq filter + DB API) | kerel-fs | 2025-01-12 | 2025-07-21 | yes | unchecked | failed (static job) | infra/API | no | n/a (no .ksy) |
| [!350](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/350) | Added first sonate2 simple decoding structure | SONATE-2 (59112) | TomThomson | 2024-03-06 | 2024-05-11 | no | discussions_not_resolved | success | new decoder | no | sonate2.ksy: compiles; yamllint fails |
| [!254](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/254) | Add STECCO & ASTROBIO decoder | STECCO (47962), ASTROBIO (53107) | martea81 | 2022-07-21 | 2025-03-04 | no | not_approved | failed (pipeline has 0 jobs; never ran) | new decoder | no | Astrobios.ksy: FAILS: mr-ksy/254/Astrobios.ksy:84:13: 	error: found duplicate key 235; yamllint fails<br>stecco.ksy: FAILS: mr-ksy/254/stecco.ksy:520:9: 	error: found duplicate key type; yamllint fails |
| [!208](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/208) | Draft: Add BINAR-1 decoder struct | BINAR-1 (49272) | DL4PD | 2021-08-30 | 2021-10-06 | yes | draft_status | success | new decoder | no | binar1.ksy: compiles; yamllint ok |
| [!201](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/201) | Draft: MIR-SAT1: add pacsat protocol | MIR-SAT1 (48868) | DL4PD | 2021-06-28 | 2021-06-28 | yes | unchecked | success | decoder change | no | mirsat1.ksy: compiles; yamllint ok |
| [!131](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/131) | WIP: Add Floripasat-1's kaitai struct | FloripaSat-1 (44885) | Yuri-M-Dias | 2019-12-19 | 2019-12-20 | no | discussions_not_resolved | success | new decoder | no | floripasat1.ksy: compiles; yamllint ok |
| [!126](https://gitlab.com/librespacefoundation/satnogs/satnogs-decoders/-/merge_requests/126) | Add Nexus decoder | Nexus (43937) | deckbsd | 2019-11-12 | 2023-05-28 | no | not_approved | success | new decoder | no | nexus.ksy: compiles; yamllint ok |

## Summary

- 22 of 23 touch `ksy/`; 21 add a new decoder, 1 extends one (MIR-SAT1 PACSAT), 1 is infra (!426 historic telemetry API).
- Upstream CI: 12 success, 11 failed. 10 of the failures are pipelines that never ran any job, so they say nothing about the code.
- Our compile: 21 of 23 `.ksy` files compile; both files in !254 (STECCO, ASTROBIO) fail on duplicate YAML keys.
- yamllint: 16 of 23 files fail. Most are one missing `---` document start; the two !254 files fail to parse; !427 INNOCUBE and !350 SONATE-2 have many comment/line issues.
- None of the 23 MRs adds a test.
- Easiest merges (compile + lint clean, upstream CI green): !559 FRAMSAT-1, !558 SAKHACUBE-CHOLBON (draft), !547 OrigamiSat-2, !208 BINAR-1 (draft), !131 FloripaSat-1, !126 Nexus, !201 MIR-SAT1 (draft).
- jasonvetter92 opened 8 MRs on 2026-11-23 (!550 to !557); !556 and !557 add the same file name.
