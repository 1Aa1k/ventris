#!/usr/bin/env python3
"""Connecta T1.2 (NORAD 55012) layout checks against outside references.

Reproduces the evidence in reports/connecta-t12.md from the sampled frames
(connectat12_sample.py) and per-observation TLEs (connectat12_tles.py):

  1. families: CONT12 frames vs other Plan-S callsigns (CNTnnn), raw 0x0A /
     0x0D counts, record kinds and subtypes;
  2. escaping: the time words against reception time with the 0x5C map
     as found and with the 0x61/0x64 roles swapped;
  3. clocks: rx - unix_time ranges, boot epochs from uptime_s, counter
     rates in a pass;
  4. shadow: AUC per u16le offset, sunlit vs SGP4 Earth shadow, per pass
     (median per pass, so a long pass does not count many times);
  5. IGRF: Pearson r of int16 triplet norms against IGRF-14 |B|.

Needs a Python env with sgp4 and ppigrf.

Usage:
  python3 telemetry/connectat12_check.py \\
      out/connectat12/frames.json out/connectat12/tles.json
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
from csc1_mag import igrf_norm_tesla, pearson  # noqa: E402
from jy1sat_check import shadow_for  # noqa: E402

SRC = bytes(c << 1 for c in b'CONT12')
HEADER_LEN = 16
FIXED, SHORT, TEXT = b'\x01\x00', b'\x01\x01', b'IS'
MAP = {0x5C: 0x5C, 0x61: 0x0A, 0x64: 0x0D}
SWAPPED = {0x5C: 0x5C, 0x61: 0x0D, 0x64: 0x0A}
TIME_AT = {0: 46, 1: 18}         # subtype -> unix_time offset
UPTIME_AT = 22
COUNTER_AT = 58
TIME_TOL_S = 300
AUC_HIT = 0.9
MAG_AT = 45


def unescape(p, table=MAP):
    out, i = bytearray(), 0
    while i < len(p):
        if p[i] == 0x5C and i + 1 < len(p) and p[i + 1] in table:
            out.append(table[p[i + 1]])
            i += 2
        else:
            out.append(p[i])
            i += 1
    return bytes(out)


def when(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc)


def load(path):
    rows, other, seen = [], collections.Counter(), set()
    for f in json.load(open(path))['frames']:
        b = bytes.fromhex(f.get('hex') or '')
        if len(b) <= HEADER_LEN:
            continue
        if b[7:13] != SRC:
            other[bytes(c >> 1 for c in b[7:13]).decode('ascii', 'replace')] += 1
            continue
        if (f['observation_id'], f['hex']) in seen:
            continue
        seen.add((f['observation_id'], f['hex']))
        ts = datetime.datetime.fromisoformat(
            f['time'].replace('Z', '+00:00')).timestamp()
        raw = b[HEADER_LEN:]
        rows.append({'obs': f['observation_id'], 'ts': ts, 'raw': raw,
                     'p': unescape(raw)})
    for r in rows:
        p = r['p']
        r['k'] = (f'T{p[8]}' if p[:2] == FIXED else
                  f'S{len(p)}' if p[:2] == SHORT else
                  'X' if p[:2] == TEXT else '?')
    return rows, other


def families(rows, other):
    print('other callsigns (excluded):', dict(other))
    print('CONT12 frames', len(rows), 'raw 0A/0D:',
          sum(b'\x0a' in r['raw'] or b'\x0d' in r['raw'] for r in rows))
    print('kinds', dict(collections.Counter(r['k'] for r in rows)))


def escaping(rows):
    for name, table in (('as found', MAP), ('swapped', SWAPPED)):
        bad = n = 0
        for r in rows:
            p = unescape(r['raw'], table)
            if p[:2] != FIXED or p[8] not in TIME_AT:
                continue
            n += 1
            t = struct.unpack_from('<I', p, TIME_AT[p[8]])[0]
            bad += abs(r['ts'] - t) > TIME_TOL_S
        print(f'escape map {name}: {n - bad}/{n} time words within '
              f'{TIME_TOL_S} s')


def clocks(rows):
    for sub, at in TIME_AT.items():
        lag = [r['ts'] - struct.unpack_from('<I', r['p'], at)[0]
               for r in rows if r['k'] == f'T{sub}']
        print(f'subtype {sub} rx - unix_time: {min(lag):.0f}..{max(lag):.0f} s'
              f' ({len(lag)} frames)')
    boots = sorted({round((struct.unpack_from('<I', r['p'], 18)[0] -
                          struct.unpack_from('<I', r['p'], UPTIME_AT)[0]) / 600)
                    * 600 for r in rows if r['k'] == 'T1'})
    print('boot epochs (unix_time - uptime_s, 10 min bins):',
          [when(b).date().isoformat() for b in boots])
    by = collections.defaultdict(list)
    for r in rows:
        if r['k'] == 'T0':
            by[r['obs']].append((r['ts'], struct.unpack_from(
                '<I', r['p'], COUNTER_AT)[0]))
    rates = [(b[1] - a[1]) / (b[0] - a[0]) for v in by.values()
             for a, b in zip(sorted(v), sorted(v)[1:]) if b[0] - a[0] >= 20]
    print(f'subtype 0 counter @{COUNTER_AT} per rx second: median '
          f'{statistics.median(rates):.3f} ({len(rates)} pairs)')


def auc(a, b):
    s = sum(1 if x > y else 0.5 if x == y else 0 for x in a for y in b)
    return s / len(a) / len(b)


def shadow(rows, tles):
    for r in rows:
        tle = tles.get(str(r['obs']))
        r['sh'] = shadow_for(tle, when(r['ts'])) if tle else None
    for k in sorted({r['k'] for r in rows if r['k'] != '?'}):
        grp = [r for r in rows if r['k'] == k and r['sh'] is not None]
        if not grp:
            continue
        size = min(len(r['p']) for r in grp)
        hits = []
        for o in range(size - 1):
            per = collections.defaultdict(list)
            for r in grp:
                per[(r['obs'], r['sh'])].append(
                    struct.unpack_from('<H', r['p'], o)[0])
            lit = [statistics.median(v) for (_, s), v in per.items() if not s]
            dark = [statistics.median(v) for (_, s), v in per.items() if s]
            if not lit or not dark or len(set(lit + dark)) < 4:
                continue
            a = auc(lit, dark)
            if a > AUC_HIT or a < 1 - AUC_HIT:
                hits.append((o, round(a, 3), len(lit), len(dark)))
        print(f'shadow {k}: {len(grp)} frames, u16le hits {hits}')


def igrf(rows, tles):
    for k in ('T0', 'T1', 'T2'):
        grp = []
        for r in rows:
            tle = tles.get(str(r['obs']))
            if r['k'] == k and tle:
                grp.append((r, igrf_norm_tesla(tle, when(r['ts'])) * 1e9))
        size = min(len(r['p']) for r, _ in grp)
        best = []
        for o in range(HEADER_LEN, size - 5):
            n, m = [], []
            for r, b in grp:
                v = struct.unpack_from('<3h', r['p'], o)
                if v != (0, 0, 0):
                    n.append(math.sqrt(sum(x * x for x in v)))
                    m.append(b)
            if len(n) > 20:
                best.append((round(pearson(n, m), 3), o, len(n)))
        print(f'IGRF {k}: best int16le triplets (r, offset, n)',
              sorted(best, reverse=True)[:3])
    grp = [(r, igrf_norm_tesla(tles[str(r['obs'])], when(r['ts'])) * 1e9)
           for r in rows if r['k'] == 'T2' and str(r['obs']) in tles]
    gain = [b / math.sqrt(sum(x * x for x in struct.unpack_from(
        '<3h', r['p'], MAG_AT))) for r, b in grp
        if struct.unpack_from('<3h', r['p'], MAG_AT) != (0, 0, 0)]
    print(f'subtype 2 @{MAG_AT}: nT per count median '
          f'{statistics.median(gain):.2f} ({min(gain):.2f}..{max(gain):.2f})')


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames')
    ap.add_argument('tles')
    args = ap.parse_args()
    rows, other = load(args.frames)
    tles = json.load(open(args.tles))
    families(rows, other)
    escaping(rows)
    clocks(rows)
    shadow(rows, tles)
    igrf(rows, tles)


if __name__ == '__main__':
    main()
