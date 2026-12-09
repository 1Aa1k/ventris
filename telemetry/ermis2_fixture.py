#!/usr/bin/env python3
"""Build tests/fixtures/ermis2_frames.json from real ERMIS-2 frames.

For tests/test_ermis2.py. From frames sampled by ermis2_sample.py (real
SatNOGS Network demod files, CC BY-SA, credited per frame) it keeps:

  * in --passes observations spread evenly over the sample, the first
    and the last frame of every type (clock checks need two points per
    pass);
  * every distinct type 71 / 72 / 106 frame, up to --cap per type, with
    the outside reference stored next to it so pytest needs neither sgp4
    nor ppigrf:
      71, 72  SGP4 state at the best-fit sample time (0.1 s steps,
              searched from -1500 s to +60 s around the frame time @11),
              ECEF metres and m/s, and WGS-84 geodetic;
      106     IGRF-14 |B| in microtesla at the SGP4 position at the frame
              time @11.

Frames are stored exactly as delivered (some stations append a second
CRC32C, see ermis2_check.unwrap).

Usage:
  python3 telemetry/ermis2_fixture.py \\
      out/ermis2/frames.json out/ermis2/tles.json \\
      --out tests/fixtures/ermis2_frames.json
"""

import argparse
import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ermis2_check import (TIME_OFF, best_state, geodetic,  # noqa: E402
                          igrf_ut, state_position, unwrap, u32)

STATE_TYPES = (71, 72)
OBS_URL = 'https://network.satnogs.org/observations/{}/'


def record(f, tles):
    b = unwrap(bytes.fromhex(f['hex']))
    tle = tles.get(f['observation_id'])
    out = {'observation_id': f['observation_id'],
           'observation_url': OBS_URL.format(f['observation_id']),
           'station': f['station'], 'time': f['time'],
           'payload_demod_url': f['url'], 'frame_hex': f['hex'],
           'csp_len': len(b)}
    kind, t = b[5], u32(b, TIME_OFF)
    if kind in STATE_TYPES and tle and t:
        s, r, v = best_state(tle, t, state_position(kind, b))
        lat, lon, h = geodetic(r)
        out.update({'sgp4_offset_s': s,
                    'sgp4_ecef_m': [round(x, 1) for x in r],
                    'sgp4_vel_m_s': [round(x, 2) for x in v],
                    'sgp4_geodetic': [round(lat, 5), round(lon, 5),
                                      round(h, 1)]})
    if kind == 106 and tle and t:
        out['igrf_ut'] = round(igrf_ut(tle, t), 4)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames')
    ap.add_argument('tles')
    ap.add_argument('--out', default='tests/fixtures/ermis2_frames.json')
    ap.add_argument('--cap', type=int, default=60)
    ap.add_argument('--passes', type=int, default=20)
    args = ap.parse_args()
    tles = {int(k): v for k, v in json.load(open(args.tles)).items()}
    frames = [f for f in json.load(open(args.frames))['frames']
              if f.get('hex') and unwrap(bytes.fromhex(f['hex']))]
    frames.sort(key=lambda f: (f['observation_id'], f['time']))
    obs_ids = sorted({f['observation_id'] for f in frames})
    step = max(1, len(obs_ids) / args.passes)
    chosen = {obs_ids[int(i * step)] for i in range(args.passes)
              if int(i * step) < len(obs_ids)}
    last = {}
    for f in frames:
        last[(f['observation_id'], unwrap(bytes.fromhex(f['hex']))[5])] = f
    keep, first, body, per_type = [], set(), set(), collections.Counter()
    for f in frames:
        b = unwrap(bytes.fromhex(f['hex']))
        kind = b[5]
        key = (f['observation_id'], kind)
        take = f['observation_id'] in chosen and (
            key not in first or last[key] is f)
        first.add(key)
        if kind in (71, 72, 106) and b[11:-4] not in body and \
                per_type[kind] < args.cap:
            body.add(b[11:-4])
            per_type[kind] += 1
            take = True
        if take:
            keep.append(record(f, tles))
    doc = {'satellite': 'ERMIS-2', 'norad': 68420,
           'source': 'SatNOGS Network observations, CC BY-SA 4.0; '
                     'credited per frame (observation_url, station)',
           'built_by': 'telemetry/ermis2_fixture.py', 'frames': keep}
    pathlib.Path(args.out).write_text(json.dumps(doc, indent=1) + '\n',
                                      encoding='utf-8')
    print(len(keep), 'frames', dict(per_type))


if __name__ == '__main__':
    main()
