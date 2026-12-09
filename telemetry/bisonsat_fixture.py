#!/usr/bin/env python3
"""Build tests/fixtures/bisonsat_frames.json from real BISONSAT beacons.

For tests/test_bisonsat.py. Picks, from frames sampled by
bisonsat_sample.py (real SatNOGS Network demod files, CC BY-SA):

  * the first and last 147 B beacon of every pass, so OSTicks and the RTC
    can be checked against reception time within and across passes;
  * every beacon of the --edge-passes passes that cross the SGP4 shadow
    boundary with the most beacons on each side, so the EPS words can be
    checked against sunlight;
  * one frame of every other length seen with the BISONSAT AX.25 header
    (fragments), to show they are not decoded as beacons.

SGP4 Earth shadow and the seconds since the last / to the next shadow
edge (bisonsat_orbit.since_edge) are stored per frame, so pytest needs no
sgp4.

Usage:
  python3 telemetry/bisonsat_fixture.py \\
      out/bisonsat/frames_full.json out/bisonsat/tles_full.json \\
      --out tests/fixtures/bisonsat_frames.json
"""

import argparse
import collections
import datetime
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from jy1sat_check import shadow_for  # noqa: E402
from bisonsat_orbit import since_edge  # noqa: E402

BEACON_LEN = 147
MAGIC_OFF = 23
MAGIC = b'BEAWH2XPM'
HEADER = bytes.fromhex('ae9064b0a09a609c6ea6968640e103f0')


def when(f):
    return datetime.datetime.fromisoformat(f['time'].replace('Z', '+00:00'))


def entry(f, tle, role):
    shadow = shadow_for(tle, when(f)) if tle else None
    edge = since_edge(tle, when(f)) if tle else None
    return {'observation_id': f['observation_id'],
            'observation_url': 'https://network.satnogs.org/observations/'
                               f'{f["observation_id"]}/',
            'station_id': f.get('station_id'),
            'station_name': f.get('station'),
            'time': f['time'], 'payload_demod_url': f['url'],
            'role': role, 'tle': tle, 'sgp4_shadow': shadow,
            's_since_shadow_edge': edge[1] if edge else None,
            's_to_shadow_edge': edge[2] if edge else None,
            'frame_hex': f['hex']}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames')
    ap.add_argument('tles')
    ap.add_argument('--out', default='tests/fixtures/bisonsat_frames.json')
    ap.add_argument('--edge-passes', type=int, default=3)
    args = ap.parse_args()
    tles = json.load(open(args.tles))
    seen, beacons, other = set(), collections.defaultdict(list), {}
    for f in sorted(json.load(open(args.frames))['frames'], key=when):
        if not f.get('hex'):
            continue
        b = bytes.fromhex(f['hex'])
        if (f['observation_id'], b) in seen:
            continue
        seen.add((f['observation_id'], b))
        tle = tles.get(str(f['observation_id']))
        if b[:16] != HEADER:        # bad demods, header bit errors
            continue
        if len(b) == BEACON_LEN and b[MAGIC_OFF:MAGIC_OFF + 9] == MAGIC:
            if tle:
                beacons[f['observation_id']].append((f, tle))
        else:
            other.setdefault(len(b), (f, tle))
    pick = {}
    for rows in beacons.values():
        for f, tle in (rows[0], rows[-1]):
            pick[(f['observation_id'], f['hex'])] = entry(f, tle,
                                                          'pass_ends')
    edge = []
    for obs, rows in beacons.items():
        flags = [shadow_for(t, when(f)) for f, t in rows]
        lit, dark = flags.count(False), flags.count(True)
        if lit and dark:
            edge.append((min(lit, dark), obs))
    for _, obs in sorted(edge, reverse=True)[:args.edge_passes]:
        for f, tle in beacons[obs]:
            pick[(obs, f['hex'])] = entry(f, tle, 'shadow_edge')
    for f, tle in other.values():
        pick[(f['observation_id'], f['hex'])] = entry(f, tle, 'fragment')
    frames = sorted(pick.values(), key=lambda e: e['time'])
    doc = {'norad_cat_id': 40974,
           'source': 'SatNOGS Network observations',
           'licence': 'CC BY-SA 4.0',
           'credit': 'SatNOGS Network observers; each frame links its '
                     'observation',
           'shadow': 'SGP4 (TLE stored with the observation), cylindrical '
                     'Earth shadow, as telemetry/jy1sat_check.py',
           'frames': frames}
    pathlib.Path(args.out).write_text(json.dumps(doc, indent=1) + '\n')
    print(f'{len(frames)} frames, {len(beacons)} passes, '
          f'{len(edge)} edge passes -> {args.out}')


if __name__ == '__main__':
    main()
