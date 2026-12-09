#!/usr/bin/env python3
"""Build tests/fixtures/connectat12_frames.json from real Connecta T1.2 frames.

For tests/test_connectat12.py. Keeps every distinct CONT12 -> PLANS1 frame
sampled by connectat12_sample.py (real SatNOGS Network demod files, CC
BY-SA) and drops frames from other Plan-S satellites (CNT000-CNT008) and
bad demods. Each frame carries reference values computed here so pytest
needs neither sgp4 nor ppigrf:

  * shadow: SGP4 Earth shadow at reception time (TLE per observation from
    connectat12_tles.py; null when no TLE);
  * igrf_nt: IGRF-14 field strength at the SGP4 position, nT (subtype-2
    records only).

Needs a Python env with sgp4 and ppigrf.

Usage:
  python3 telemetry/connectat12_fixture.py \\
      out/connectat12/frames.json out/connectat12/tles.json \\
      --out tests/fixtures/connectat12_frames.json
"""

import argparse
import collections
import datetime
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from csc1_mag import igrf_norm_tesla  # noqa: E402
from jy1sat_check import shadow_for  # noqa: E402
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from satnogsdecoders.process.plans_unescape import PlansUnescape  # noqa: E402,E501

SRC = bytes(c << 1 for c in b'CONT12')
DST = bytes(c << 1 for c in b'PLANS1')
HEADER_LEN = 16
FIXED = b'\x01\x00'
SUBTYPE_AT = 8
MAG_SUBTYPE = 2


def when(f):
    return datetime.datetime.fromisoformat(f['time'].replace('Z', '+00:00'))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames')
    ap.add_argument('tles')
    ap.add_argument('--out', default='tests/fixtures/connectat12_frames.json')
    args = ap.parse_args()
    tles = json.load(open(args.tles))
    seen, out = set(), []
    for f in sorted(json.load(open(args.frames))['frames'], key=when):
        b = bytes.fromhex(f.get('hex') or '')
        if len(b) <= HEADER_LEN or b[0:6] != DST or b[7:13] != SRC:
            continue                     # other satellite or bad demod
        if (f['observation_id'], f['hex']) in seen:
            continue
        seen.add((f['observation_id'], f['hex']))
        tle = tles.get(str(f['observation_id']))
        shadow = shadow_for(tle, when(f)) if tle else None
        rec = {
            'observation_id': f['observation_id'],
            'observation_url': 'https://network.satnogs.org/observations/'
                               f'{f["observation_id"]}/',
            'station_id': f.get('station_id'),
            'station_name': f.get('station'),
            'time': f['time'],
            'payload_demod_url': f['url'],
            'shadow': None if shadow is None else bool(shadow),
            'frame_hex': f['hex']}
        p = bytes(PlansUnescape().decode(b[HEADER_LEN:]))
        if tle and p[:2] == FIXED and len(p) > SUBTYPE_AT and \
                p[SUBTYPE_AT] == MAG_SUBTYPE:
            rec['igrf_nt'] = round(igrf_norm_tesla(tle, when(f)) * 1e9, 1)
        out.append(rec)
    doc = {'norad_cat_id': 55012,
           'source': 'SatNOGS Network observations',
           'licence': 'CC BY-SA 4.0',
           'credit': 'SatNOGS Network observers; each frame links its '
                     'observation',
           'frames': out}
    pathlib.Path(args.out).write_text(json.dumps(doc, indent=1) + '\n')
    kinds = collections.Counter(bytes.fromhex(r['frame_hex'])[16:18].hex()
                                for r in out)
    print(f'{len(out)} frames, {len({r["observation_id"] for r in out})} '
          f'passes {dict(kinds)} -> {args.out}')


if __name__ == '__main__':
    main()
