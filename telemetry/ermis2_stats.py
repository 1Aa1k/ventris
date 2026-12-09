#!/usr/bin/env python3
"""Blind statistics over real ERMIS-2 (NORAD 68420) frames.

For reports/ermis2.md. Reuses the CSC-1 byte/word statistics
(telemetry/csc1_stats.py) with a different grouping: every frame is
grouped by its length and frame byte 5 (the byte after the constant
83 87 80 01 01 seen in every frame), then for each group

  * per byte: distinct values, Shannon entropy, constant or not;
  * per bit: share of frames with the bit set;
  * per candidate word (u8, u16le/be, u32le/be at every offset):
    within-pass monotonicity and smoothness, and the rate against
    reception time for words that only grow.

It also tests the CSP reading of the header: frame bytes 0-3 read as a
CSP v1 header (big-endian 32 bit: prio 2, src 5, dst 5, dport 6, sport 6,
flags 8). If flag bit 0 (CRC) is set, libcsp appends a CRC32C (big-endian)
over the payload; that and CRC32C over everything before the last 4 bytes
are checked. Result on real frames: 'payload' for most stations; the
'header+payload' frames are 4 bytes longer and carry the payload CRC at
[-8:-4] with a second, station-side CRC32C over all before it in the last
4 bytes (ermis2_check.unwrap strips it).

Offsets are FRAME byte offsets (0 = first byte of the demod file).

Usage:
  ermis2_stats.py out/ermis2/frames.json --out out/ermis2/stats.json
"""

import argparse
import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from csc1_stats import (COUNTER_MONO, byte_stats, load,  # noqa: E402
                        same_pass_pairs, word_stats)
from suomi100_units import crc32c  # noqa: E402

TYPE_OFF = 5
CRC_LEN = 4
CSP_HDR_LEN = 4


def group_key(b):
    kind = b[TYPE_OFF] if len(b) > TYPE_OFF else 'na'
    return f'len{len(b)}_type{kind}'


def csp_fields(b):
    h = int.from_bytes(b[:CSP_HDR_LEN], 'big')
    return {'prio': h >> 30, 'src': (h >> 25) & 31, 'dst': (h >> 20) & 31,
            'dport': (h >> 14) & 63, 'sport': (h >> 8) & 63,
            'flags': h & 255}


def crc_variants(b):
    """Which CRC32C reading (if any) matches the last 4 bytes."""
    if len(b) <= CSP_HDR_LEN + CRC_LEN:
        return 'short'
    rx = int.from_bytes(b[-CRC_LEN:], 'big')
    if crc32c(b[CSP_HDR_LEN:-CRC_LEN]) == rx:
        return 'payload'
    if crc32c(b[:-CRC_LEN]) == rx:
        return 'header+payload'
    if int.from_bytes(b[-CRC_LEN:], 'little') in (
            crc32c(b[CSP_HDR_LEN:-CRC_LEN]), crc32c(b[:-CRC_LEN])):
        return 'little-endian'
    return 'none'


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames')
    ap.add_argument('--out', default='out/ermis2/stats.json')
    args = ap.parse_args()
    rows = load(args.frames)
    headers = collections.Counter(r['b'][:CSP_HDR_LEN + 1].hex()
                                  for r in rows)
    crc = collections.Counter(crc_variants(r['b']) for r in rows)
    print(f'{len(rows)} frames, {len({r["obs"] for r in rows})} obs')
    print('first 5 bytes:', headers.most_common(5))
    for hx, _ in headers.most_common(3):
        print('  CSP read of', hx[:8], csp_fields(bytes.fromhex(hx)))
    print('CRC32C:', dict(crc))
    groups = collections.defaultdict(list)
    for r in rows:
        groups[group_key(r['b'])].append(r)
    report = {'frames': len(rows),
              'observations': len({r['obs'] for r in rows}),
              'headers': dict(headers), 'crc32c': dict(crc), 'groups': {}}
    for key in sorted(groups, key=lambda k: -len(groups[k])):
        g = groups[key]
        pairs = list(same_pass_pairs(g))
        bs = byte_stats(g)
        ws = word_stats(g, pairs)
        gcrc = collections.Counter(crc_variants(r['b']) for r in g)
        report['groups'][key] = {
            'frames': len(g), 'distinct_frames': len({r['b'] for r in g}),
            'same_pass_pairs': len(pairs), 'crc32c': dict(gcrc),
            'bytes': bs, 'words': ws}
        const = [b['offset'] for b in bs if b['constant']]
        print(f'{key}: {len(g)} frames ({len({r["b"] for r in g})} '
              f'distinct), {len(pairs)} pairs, {len(const)}/{len(bs)} '
              f'constant bytes, crc {dict(gcrc)}')
        for w in ws:
            if w['monotone_share'] >= COUNTER_MONO and \
                    w.get('rate_per_s_median'):
                print(f'   counter? {w["type"]}@{w["offset"]} '
                      f'mono={w["monotone_share"]} '
                      f'rate={w["rate_per_s_median"]}/s')
    with open(args.out, 'w') as fh:
        json.dump(report, fh, indent=1)


if __name__ == '__main__':
    main()
