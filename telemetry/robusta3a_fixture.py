#!/usr/bin/env python3
"""Build tests/fixtures/robusta3a_frames.json from real ROBUSTA-3A frames.

For tests/test_robusta3a.py. Takes frames sampled by robusta3a_sample.py
(real SatNOGS Network demod files, CC BY-SA 4.0) and snapshots polled by
robusta3a_dash.py (CSUM public dashboard), and keeps:

  * every distinct 219-byte type-5 beacon (clock, counter and dashboard
    tests need all of them);
  * every stored-housekeeping frame (tag 0x39 file name "NN_xxxxx.HK"),
    for the subsystem-id test, and other file chunks (".LOG");
  * every dashboard snapshot (both panes) with its fetch time, as the
    oracle the tests compare against.

Usage:
  python3 telemetry/robusta3a_fixture.py FRAMES.json... \\
      --dash out/robusta3a/dash.jsonl --out tests/fixtures/robusta3a_frames.json
"""

import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import robusta3a_check as rc  # noqa: E402

OBS_URL = 'https://network.satnogs.org/observations/{}/'
DASH_URL = 'https://ddp.csum.umontpellier.fr/rob3a/public'
HK_TAG = 0x39


def complete(b):
    """True when the TLV records tile the frame to its last byte. A frame cut
    short in reception (one 58-byte HK chunk of 2026-12-05 18:00:01 ends 23
    bytes into a 35-byte record) is not a layout case and is left out."""
    recs = rc.tlv(b)
    return bool(recs) and recs[-1][0] + 2 + len(recs[-1][2]) == len(b)


def role(f):
    if not complete(f['b']):
        return None
    if rc.is_beacon(f):
        return 'beacon'
    recs = rc.tlv(f['b'])
    if recs and recs[0][1] == HK_TAG:
        # tag 0x39 carries a file name: "NN_xxxxx.HK" (stored housekeeping,
        # tag 0x30 blocks follow) or "NN_xxxxx.LOG" (no blocks)
        return 'hk_file' if b'.HK' in recs[0][2] else 'file_chunk'
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames', nargs='+')
    ap.add_argument('--dash', default='out/robusta3a/dash.jsonl')
    ap.add_argument('--out', default='tests/fixtures/robusta3a_frames.json')
    a = ap.parse_args()
    frames, seen = [], set()
    for f in rc.load_frames(a.frames):
        r = role(f)
        if r is None or f['b'] in seen:
            continue
        seen.add(f['b'])
        frames.append({
            'observation_id': f['observation_id'],
            'observation_url': OBS_URL.format(f['observation_id']),
            'station_name': f['station'],
            'time': f['time'],
            'payload_demod_url': f['url'],
            'role': r,
            'frame_hex': f['hex'],
        })
    snaps = []
    for line in open(a.dash):
        rec = json.loads(line)
        snaps.append({'fetched': rec['fetched'], 'panes': rec['panes']})
    out = {
        'norad_cat_id': 60243,
        'source': 'SatNOGS Network observations; CSUM public dashboard',
        'licence': 'frames CC BY-SA 4.0 (SatNOGS Network)',
        'credit': 'SatNOGS Network observers (each frame links its '
                  'observation); dashboard values from ' + DASH_URL,
        'frames': frames,
        'dashboard': snaps,
    }
    pathlib.Path(a.out).write_text(json.dumps(out, indent=1) + '\n')
    n = sum(f['role'] == 'beacon' for f in frames)
    print(f'{len(frames)} frames ({n} beacons), {len(snaps)} dashboard snapshots')


if __name__ == '__main__':
    main()
