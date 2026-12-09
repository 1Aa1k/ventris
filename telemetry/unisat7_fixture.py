#!/usr/bin/env python3
"""Build tests/fixtures/unisat7_frames.json from real UNISAT-7 frames.

For tests/test_unisat7.py. Picks, from frames sampled by unisat7_sample.py
/ unisat7_terminator.py (real SatNOGS Network demod files, CC BY-SA):

  * every distinct type-51 frame (uptime_ms, clock_s, reboot_count: the
    reboot tests need every pass);
  * the first "US7" frame of every pass (packet_index across reboots);
  * every "US7" frame of the --index-passes passes with the most of them
    (packet_index step per packet inside a pass);
  * one frame of every packet type and one "UniSat-7" text beacon.

Usage:
  python3 telemetry/unisat7_fixture.py out/unisat7/frames.json \\
      out/unisat7/terminator.json --out tests/fixtures/unisat7_frames.json
"""

import argparse
import collections
import datetime
import json
import pathlib

HEADER = bytes.fromhex('86a24040404060929260aaa640e103f0')   # CQ <- II0US
SYNC = b'US7'
BEACON = b'UniSat-7'
TIME_TYPE = 51


def records(paths):
    seen = set()
    for path in paths:
        if not pathlib.Path(path).exists():
            continue
        for f in json.load(open(path))['frames']:
            if not f.get('hex') or (f['observation_id'], f['hex']) in seen:
                continue
            seen.add((f['observation_id'], f['hex']))
            yield f


def when(f):
    return datetime.datetime.fromisoformat(f['time'].replace('Z', '+00:00'))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames', nargs='+')
    ap.add_argument('--out', default='tests/fixtures/unisat7_frames.json')
    ap.add_argument('--index-passes', type=int, default=2)
    args = ap.parse_args()
    pick, first, per_type, beacon = {}, {}, {}, None
    by_obs = collections.defaultdict(list)
    seen_hex = set()
    for f in sorted(records(args.frames), key=when):
        b = bytes.fromhex(f['hex'])
        if b[:16] != HEADER:
            continue                     # bad demod, not this satellite
        if b[16:] == BEACON:
            beacon = beacon or f
            continue
        if b[16:19] != SYNC or len(b) < 26 or b[24] != len(b) - 25:
            continue                     # fragment
        if b in seen_hex:
            continue                     # same packet stored twice
        seen_hex.add(b)
        first.setdefault(f['observation_id'], f)
        per_type.setdefault(b[23], f)
        by_obs[f['observation_id']].append(f)
        if b[23] == TIME_TYPE:
            pick[(f['observation_id'], f['hex'])] = (f, 'type51')
    for f in first.values():
        pick.setdefault((f['observation_id'], f['hex']), (f, 'pass_first'))
    best = sorted(by_obs, key=lambda o: -len(by_obs[o]))[:args.index_passes]
    for obs in best:
        for f in by_obs[obs]:
            pick.setdefault((obs, f['hex']), (f, 'index_pass'))
    for f in per_type.values():
        pick.setdefault((f['observation_id'], f['hex']), (f, 'other_type'))
    if beacon:
        pick[(beacon['observation_id'], beacon['hex'])] = (beacon, 'beacon')
    out = []
    for f, role in sorted(pick.values(), key=lambda p: when(p[0])):
        out.append({
            'observation_id': f['observation_id'],
            'observation_url': 'https://network.satnogs.org/observations/'
                               f'{f["observation_id"]}/',
            'station_id': f.get('station_id'),
            'station_name': f.get('station'),
            'time': f['time'],
            'payload_demod_url': f['url'],
            'role': role,
            'frame_hex': f['hex']})
    doc = {'norad_cat_id': 47945,
           'source': 'SatNOGS Network observations',
           'licence': 'CC BY-SA 4.0',
           'credit': 'SatNOGS Network observers; each frame links its '
                     'observation',
           'frames': out}
    pathlib.Path(args.out).write_text(json.dumps(doc, indent=1) + '\n')
    roles = collections.Counter(r['role'] for r in out)
    print(f'{len(out)} frames, {len({r["observation_id"] for r in out})} '
          f'passes {dict(roles)} -> {args.out}')


if __name__ == '__main__':
    main()
