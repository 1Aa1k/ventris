#!/usr/bin/env python3
"""Blind scans over ERMIS-2 frames: clock-like words and shadow-tracking
words, per frame type. For reports/ermis2.md.

  clocks   every u32be in every type: a word that follows the frame time
           (u32be @11) at ~1 per second with a constant epoch inside each
           pass is a clock; epoch near 0 means a unix time, a recent
           epoch means seconds since that moment (uptime).
  shadow   every u8 / u16be / i16be / f32be in every type: Mann-Whitney
           AUC of sunlit vs Earth-shadow frames (cylindrical shadow from
           the observation's TLE at reception time), plus the pass-level
           transition test from csc1_check.

Usage:
  python3 telemetry/ermis2_scan.py \\
      out/ermis2/frames.json out/ermis2/tles.json --out out/ermis2/scan.json
"""

import argparse
import collections
import datetime
import json
import math
import pathlib
import statistics
import struct
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from csc1_check import auc  # noqa: E402
from ermis2_check import TIME_OFF, load, q, u32  # noqa: E402
from jy1sat_check import shadow_for  # noqa: E402

PAYLOAD_START = 17          # first byte after the per-type payload header
CRC_LEN = 4
MIN_PASSES = 3              # a clock must hold in at least this many passes
EPOCH_SPREAD_S = 30         # max spread of (time - word) inside one pass
RATE_TOL = 0.25             # |rate - 1| allowed for a clock
MIN_STATE_N = 8
AUC_REPORT = 0.95
WORDS = (('u8', 1, lambda b, o: b[o]),
         ('u16be', 2, lambda b, o: int.from_bytes(b[o:o + 2], 'big')),
         ('i16be', 2, lambda b, o: int.from_bytes(b[o:o + 2], 'big',
                                                  signed=True)),
         ('f32be', 4, lambda b, o: struct.unpack_from('>f', b, o)[0]))


def by_type(rows):
    groups = collections.defaultdict(list)
    for r in rows:
        if u32(r['b'], TIME_OFF):
            groups[r['kind']].append(r)
    return groups


def clock_scan(groups):
    found = {}
    for kind, rows in sorted(groups.items()):
        n = min(len(r['b']) for r in rows) - CRC_LEN
        hits = []
        for off in range(PAYLOAD_START, n - 3):
            epochs = collections.defaultdict(list)
            for r in rows:
                v = u32(r['b'], off)
                if v:
                    epochs[r['obs']].append((r['t'], u32(r['b'], TIME_OFF),
                                             v))
            spreads, rates, med = [], [], []
            for seq in epochs.values():
                if len(seq) < 2:
                    continue
                seq.sort()
                e = [t - v for _, t, v in seq]
                spreads.append(max(e) - min(e))
                med.append(statistics.median(e))
                if seq[-1][1] != seq[0][1]:
                    rates.append((seq[-1][2] - seq[0][2]) /
                                 (seq[-1][1] - seq[0][1]))
            if len(spreads) < MIN_PASSES or max(spreads) > EPOCH_SPREAD_S:
                continue
            if not rates or abs(statistics.median(rates) - 1) > RATE_TOL:
                continue
            hits.append({'offset': off, 'passes': len(spreads),
                         'max_epoch_spread_s': max(spreads),
                         'rate': q(rates),
                         'epochs_utc': sorted({datetime.datetime.fromtimestamp(
                             m, datetime.timezone.utc).isoformat(
                             timespec='seconds') for m in med})})
        if hits:
            found[str(kind)] = hits
    return found


def transition(rows, get, thresh, sunlit_high):
    by_obs = collections.defaultdict(list)
    for r in rows:
        by_obs[r['obs']].append(r)
    passes, ok, bad, dist = 0, 0, 0, []
    for seq in by_obs.values():
        if len({r['shadow'] for r in seq}) < 2:
            continue
        passes += 1
        seq.sort(key=lambda r: r['t'])
        edges = [b['t'] for a, b in zip(seq, seq[1:])
                 if a['shadow'] != b['shadow']]
        for r in seq:
            says_sun = (get(r) > thresh) == sunlit_high
            if says_sun == (not r['shadow']):
                ok += 1
            else:
                bad += 1
                dist.append(round(min(abs(r['t'] - e) for e in edges)))
    return {'passes': passes, 'agree': ok, 'disagree': bad,
            'disagree_s_from_edge': sorted(dist)}


def shadow_scan(groups):
    found = {}
    for kind, rows in sorted(groups.items()):
        have = [r for r in rows if r['shadow'] is not None]
        sun = [r for r in have if not r['shadow']]
        dark = [r for r in have if r['shadow']]
        entry = {'sunlit': len(sun), 'shadow': len(dark),
                 'sunlit_passes': len({r['obs'] for r in sun}),
                 'shadow_passes': len({r['obs'] for r in dark}), 'words': []}
        found[str(kind)] = entry
        if len(sun) < MIN_STATE_N or len(dark) < MIN_STATE_N:
            continue
        n = min(len(r['b']) for r in rows) - CRC_LEN
        for off in range(PAYLOAD_START, n):
            for name, size, read in WORDS:
                if off + size > n:
                    continue

                def get(r, off=off, read=read):
                    return read(r['b'], off)
                s, d = [get(r) for r in sun], [get(r) for r in dark]
                if len(set(s + d)) < 3 or any(
                        isinstance(x, float) and not math.isfinite(x)
                        for x in s + d):
                    continue
                a = auc(s, d)
                if max(a, 1 - a) < AUC_REPORT:
                    continue
                thresh = (statistics.median(s) + statistics.median(d)) / 2
                entry['words'].append({
                    'offset': off, 'type': name, 'auc': round(a, 4),
                    'sunlit': q(s), 'shadow': q(d),
                    'transition': transition(have, get, thresh, a > 0.5)})
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames')
    ap.add_argument('tles')
    ap.add_argument('--out', default='out/ermis2/scan.json')
    args = ap.parse_args()
    rows, _ = load(args.frames, args.tles)
    for r in rows:
        r['shadow'] = shadow_for(r['tle'], datetime.datetime.fromtimestamp(
            r['t'], datetime.timezone.utc)) if r['tle'] else None
    groups = by_type(rows)
    report = {'frames': len(rows), 'clocks': clock_scan(groups),
              'shadow': shadow_scan(groups)}
    with open(args.out, 'w') as fh:
        json.dump(report, fh, indent=1)
    print(json.dumps(report['clocks'], indent=0))
    for k, v in report['shadow'].items():
        print(k, v['sunlit'], v['shadow'], v['sunlit_passes'],
              v['shadow_passes'], [(w['offset'], w['type'], w['auc'],
                                    w['transition']['passes'],
                                    w['transition']['disagree'])
                                   for w in v['words']][:12])


if __name__ == '__main__':
    main()
