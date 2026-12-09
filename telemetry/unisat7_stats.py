#!/usr/bin/env python3
"""Blind statistics over real UNISAT-7 (NORAD 47945) frames.

For reports/unisat7.md. No layout is assumed beyond what the frames show:
every frame is grouped by its length and frame byte 23 (packet type), then for each group

  * per byte: distinct values, Shannon entropy, constant or not;
  * per bit: share of frames with the bit set (0.0 / 1.0 = constant);
  * per candidate word (u8, u16le, u16be, u32le, u32be at every offset):
    within-pass monotonicity (share of consecutive same-pass pairs that do
    not decrease) and smoothness (median |delta| / spread), and the slope
    against reception time for words that only ever grow.

Offsets are FRAME byte offsets (0 = first byte of the AX.25 header).
Output: JSON (machine readable, cited by the report) and a short text
summary on stdout.

Usage:
  unisat7_stats.py out/unisat7/frames.json --out out/unisat7/stats.json
"""

import argparse
import collections
import datetime
import json
import math
import statistics

WIDTHS = (('u8', 1, 'little'), ('u16le', 2, 'little'),
          ('u16be', 2, 'big'), ('u32le', 4, 'little'),
          ('u32be', 4, 'big'))
MIN_PAIRS = 20          # fewer same-pass pairs: no counter verdict
COUNTER_MONO = 0.99     # share of non-decreasing pairs to call a counter


def parse_time(text):
    return datetime.datetime.fromisoformat(text.replace('Z', '+00:00'))


def load(path):
    """Real frames with bytes, reception time and observation id."""
    doc = json.load(open(path))
    rows = []
    for f in doc['frames']:
        if not f.get('hex'):
            continue
        rows.append({'b': bytes.fromhex(f['hex']),
                     't': parse_time(f['time']).timestamp(),
                     'obs': f['observation_id']})
    rows.sort(key=lambda r: (r['obs'], r['t']))
    return rows


def group_key(b):
    # "US7" frames: byte 23 is the packet type and fixes the length
    # (byte 24 = len - 25 in every frame). Everything else (the 24 B
    # "UniSat-7" text beacon, fragments) is grouped by length.
    if b[16:19] == b'US7' and len(b) > 24:
        return f'type{b[23]}_len{len(b)}'
    return f'other_len{len(b)}'


def entropy(values):
    n = len(values)
    return -sum(c / n * math.log2(c / n)
                for c in collections.Counter(values).values())


def same_pass_pairs(rows):
    """Consecutive frames of one group in one observation, distinct bytes
    (stations repeat a frame; duplicates say nothing about change)."""
    by_obs = collections.defaultdict(list)
    for r in rows:
        by_obs[r['obs']].append(r)
    for seq in by_obs.values():
        last = None
        for r in seq:
            if last is not None and r['b'] != last['b']:
                yield last, r
            last = r


def word(b, off, size, order):
    return int.from_bytes(b[off:off + size], order)


def byte_stats(rows):
    n = len(rows[0]['b'])
    out = []
    for i in range(n):
        vals = [r['b'][i] for r in rows]
        bits = [sum((v >> k) & 1 for v in vals) / len(vals)
                for k in range(7, -1, -1)]
        out.append({'offset': i, 'distinct': len(set(vals)),
                    'entropy': round(entropy(vals), 3),
                    'constant': len(set(vals)) == 1,
                    'value_if_constant': vals[0] if len(set(vals)) == 1
                    else None,
                    'bit_set_share_msb_first': [round(x, 3) for x in bits]})
    return out


def word_stats(rows, pairs):
    n = len(rows[0]['b'])
    out = []
    for name, size, order in WIDTHS:
        for off in range(0, n - size + 1):
            vals = [word(r['b'], off, size, order) for r in rows]
            if len(set(vals)) < 3:
                continue
            spread = max(vals) - min(vals)
            deltas = [word(b['b'], off, size, order) -
                      word(a['b'], off, size, order) for a, b in pairs]
            if len(deltas) < MIN_PAIRS:
                continue
            mono = sum(d >= 0 for d in deltas) / len(deltas)
            entry = {'offset': off, 'type': name,
                     'distinct': len(set(vals)),
                     'monotone_share': round(mono, 4),
                     'smooth': round(statistics.median(abs(d) for d in deltas)
                                     / spread, 5) if spread else None}
            if mono >= COUNTER_MONO:
                rates = [d / (b['t'] - a['t']) for (a, b), d
                         in zip(pairs, deltas) if b['t'] > a['t']]
                if rates:
                    entry['rate_per_s_median'] = round(
                        statistics.median(rates), 5)
            out.append(entry)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames')
    ap.add_argument('--out', default='out/unisat7/stats.json')
    args = ap.parse_args()
    rows = load(args.frames)
    groups = collections.defaultdict(list)
    for r in rows:
        groups[group_key(r['b'])].append(r)
    report = {'frames': len(rows),
              'observations': len({r['obs'] for r in rows}),
              'groups': {}}
    print(f'{len(rows)} frames, {report["observations"]} observations')
    for key in sorted(groups, key=lambda k: -len(groups[k])):
        g = groups[key]
        pairs = list(same_pass_pairs(g))
        bs = byte_stats(g)
        ws = word_stats(g, pairs)
        report['groups'][key] = {
            'frames': len(g), 'distinct_frames': len({r['b'] for r in g}),
            'same_pass_pairs': len(pairs), 'bytes': bs, 'words': ws}
        const = [b['offset'] for b in bs if b['constant']]
        counters = [w for w in ws if w['monotone_share'] >= COUNTER_MONO
                    and w.get('rate_per_s_median')]
        print(f'{key}: {len(g)} frames, {len(pairs)} pairs, '
              f'{len(const)}/{len(bs)} constant bytes')
        for w in counters:
            print(f'   counter? {w["type"]}@{w["offset"]} '
                  f'mono={w["monotone_share"]} '
                  f'rate={w["rate_per_s_median"]}/s')
    with open(args.out, 'w') as fh:
        json.dump(report, fh, indent=1)


if __name__ == '__main__':
    main()
