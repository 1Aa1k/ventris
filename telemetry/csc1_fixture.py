#!/usr/bin/env python3
"""Build tests/fixtures/csc1_frames.json from real CSC-1 frames.

For tests/test_csc1.py. Picks, from frames sampled by csc1_sample.py /
csc1_terminator.py (real SatNOGS Network demod files, CC BY-SA):

  * the first common-header frame (types 1-5) of every pass, so the
    10 s counter and the uptime reset can be checked across reboots;
  * every distinct type-5 frame of the --mag-passes passes with the most
    of them, with IGRF-14 |B| at the SGP4 position stored per frame
    (pytest then needs neither sgp4 nor ppigrf);
  * one frame of every other frame type seen;
  * SGP4 Earth shadow per frame (same geometry as jy1sat_check).

Usage:
  python3 telemetry/csc1_fixture.py \\
      out/csc1/frames.json out/csc1/terminator.json \\
      --out tests/fixtures/csc1_frames.json
"""

import argparse
import collections
import datetime
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from jy1sat_check import shadow_for, tles_from_cache  # noqa: E402
from csc1_mag import igrf_norm_tesla  # noqa: E402

HK_TYPES = (1, 2, 3, 4, 5)
TYPE5_LEN = 178
CSC1_HEADER = bytes.fromhex('86a686624040e286a6866240406103f0')


def records(paths):
    seen = set()
    for path in paths:
        for f in json.load(open(path))['frames']:
            if not f.get('hex') or f['hex'] in seen:
                continue
            seen.add(f['hex'])
            yield f


def when(f):
    return datetime.datetime.fromisoformat(f['time'].replace('Z', '+00:00'))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames', nargs='+')
    ap.add_argument('--cache', default='~/.cache/satdecode-csc1')
    ap.add_argument('--out', default='tests/fixtures/csc1_frames.json')
    ap.add_argument('--mag-passes', type=int, default=2)
    args = ap.parse_args()
    tles = tles_from_cache(args.cache)
    recs = sorted((f for f in records(args.frames)
                   if f['observation_id'] in tles), key=when)
    pick = {}
    first_hk = {}
    other = {}
    type5 = collections.defaultdict(list)
    for f in recs:
        b = bytes.fromhex(f['hex'])
        if b[:16] != CSC1_HEADER:
            continue                # not a CSC-1 frame (bad demod)
        kind = b[16]
        if kind in HK_TYPES and len(b) > 44:
            first_hk.setdefault(f['observation_id'], f)
        elif kind not in HK_TYPES:
            other.setdefault((kind, len(b)), f)
        if kind == 5 and len(b) == TYPE5_LEN:
            type5[f['observation_id']].append(f)
    for f in first_hk.values():
        pick[f['hex']] = (f, 'pass_first')
    for f in other.values():
        pick[f['hex']] = (f, 'other_type')
    best = sorted(type5, key=lambda o: -len(type5[o]))[:args.mag_passes]
    for obs in best:
        for f in type5[obs]:
            pick[f['hex']] = (f, 'mag_pass')
    out = []
    for f, role in sorted(pick.values(), key=lambda p: when(p[0])):
        tle = tles[f['observation_id']]
        b = bytes.fromhex(f['hex'])
        rec = {
            'observation_id': f['observation_id'],
            'observation_url': 'https://network.satnogs.org/observations/'
                               f'{f["observation_id"]}/',
            'station_id': f.get('station_id'),
            'station_name': f.get('station'),
            'time': f['time'],
            'payload_demod_url': f['url'],
            'role': role,
            'tle': list(tle),
            'sgp4_shadow': shadow_for(tle, when(f)),
            'frame_hex': f['hex']}
        if len(b) == TYPE5_LEN and b[16] == 5:
            rec['igrf_norm_t'] = igrf_norm_tesla(tle, when(f))
        out.append(rec)
    doc = {'norad_cat_id': 58022,
           'source': 'SatNOGS Network observations',
           'licence': 'CC BY-SA 4.0',
           'credit': 'SatNOGS Network observers; each frame links its '
                     'observation',
           'igrf': 'IGRF-14 via ppigrf at the SGP4 position (TLE stored '
                   'with the observation), |B| in tesla',
           'frames': out}
    pathlib.Path(args.out).write_text(json.dumps(doc, indent=1) + '\n')
    roles = collections.Counter(r['role'] for r in out)
    print(f'{len(out)} frames {dict(roles)} -> {args.out}')


if __name__ == '__main__':
    main()
