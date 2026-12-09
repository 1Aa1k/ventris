#!/usr/bin/env python3
"""Physics checks on real UNISAT-7 (NORAD 47945) frames, for reports/unisat7.md.

Every check compares a candidate field with something outside the frame:

  * structure: "US7" sync, byte 23 (packet type) fixes the length, byte 24
    equals len - 25 (the UniSat-6 payloadSize rule);
  * packet_index u16be @21: +1 per packet in a pass, rate against reception
    time, resets only where the type-51 boot epoch jumps;
  * type 51 uptime_ms u32le @25 and clock_s u32le @29: rate against
    reception time, (rx - clock_s) across months, boot epoch
    (clock_s - uptime_ms / 1000) per pass, reboot_count u16le @33 against
    the boot-epoch jumps;
  * shadow scan: every u8 / u16le of types 50-54 split by SGP4 Earth shadow
    (TLE that SatNOGS stored with the observation), Mann-Whitney AUC, then
    the edge test on passes that cross the computed shadow edge.

Frame times are the SatNOGS demod file names (1 s resolution). Stations
store the same packet more than once; duplicates are dropped by bytes.

Usage:
  unisat7_check.py out/unisat7/frames.json out/unisat7/tles.json \\
      --out out/unisat7/check.json
"""

import argparse
import collections
import datetime
import json
import pathlib
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from csc1_check import auc, quantiles, transition_check  # noqa: E402
from jy1sat_check import shadow_for  # noqa: E402

SYNC = b'US7'
TYPES = range(50, 56)
PAYLOAD_START = 25           # first byte after payloadSize
MIN_STATE_N = 15             # frames per state before a shadow verdict
AUC_REPORT = 0.9             # report words at least this separable
RATE_TOL = 0.01              # uptime_ms / clock_s rate within 1% = same boot


def u16be(b, off):
    return int.from_bytes(b[off:off + 2], 'big')


def u32le(b, off):
    return int.from_bytes(b[off:off + 4], 'little')


def same_boot(a, b):
    """(clock_s, uptime_ms) of two type-51 frames, a before b.

    uptime_ms runs ~0.4% fast against clock_s, so the boot epoch
    (clock_s - uptime_ms / 1000) drifts a few hundred s per day inside one
    boot; compare the two rates instead. True = same boot, False = a
    reboot in between (uptime smaller than the clock time elapsed),
    None = neither (ambiguous, counted separately).
    """
    (ca, ma), (cb, mb) = a, b
    dc = cb - ca
    if dc <= 0:
        return None
    if mb > ma and abs((mb - ma) / 1000 / dc - 1) < RATE_TOL:
        return True
    if mb / 1000 < dc:
        return False
    return None


def iso(ts):
    return datetime.datetime.fromtimestamp(
        ts, datetime.timezone.utc).isoformat(timespec='seconds')


def load(path):
    doc = json.load(open(path))
    rows, other, seen = [], collections.Counter(), set()
    for f in doc['frames']:
        if not f.get('hex'):
            continue
        b = bytes.fromhex(f['hex'])
        key = (f['observation_id'], b)
        if key in seen:
            continue
        seen.add(key)
        if b[16:19] != SYNC or len(b) < PAYLOAD_START:
            other[b[16:].decode('latin1') if len(b) == 24 else
                  f'len{len(b)}'] += 1
            continue
        t = datetime.datetime.fromisoformat(
            f['time'].replace('Z', '+00:00')).timestamp()
        rows.append({'b': b, 't': t, 'obs': f['observation_id'],
                     'url': f['url']})
    rows.sort(key=lambda r: (r['obs'], r['t']))
    return rows, other


def structure(rows):
    lengths = collections.defaultdict(collections.Counter)
    size_ok = 0
    for r in rows:
        lengths[r['b'][23]][len(r['b'])] += 1
        size_ok += r['b'][24] == len(r['b']) - PAYLOAD_START
    return {'us7_frames': len(rows),
            'header_bytes_0_15_distinct': len({r['b'][:16] for r in rows}),
            'bytes_19_20_values': dict(collections.Counter(
                r['b'][19:21].hex() for r in rows)),
            'payload_size_equals_len_minus_25': size_ok,
            'length_by_type': {t: dict(c) for t, c in sorted(lengths.items())}}


def index_check(rows, boots):
    """packet_index within passes, and its resets against reboots."""
    by_obs = collections.defaultdict(list)
    for r in rows:
        by_obs[r['obs']].append(r)
    steps, rates, down = [], [], 0
    for seq in by_obs.values():
        seq = sorted({u16be(r['b'], 21): r for r in seq}.items())
        for (ia, a), (ib, b) in zip(seq, seq[1:]):
            dt = b['t'] - a['t']
            if dt <= 0:
                continue
            steps.append(ib - ia)
            rates.append(dt / (ib - ia))
    # Between passes in one boot: packets per second of reception time.
    pass_first = sorted((min(r['t'] for r in seq),
                         min(u16be(r['b'], 21) for r in seq), obs)
                        for obs, seq in by_obs.items())
    boot_of = {b['obs']: b['cm'] for b in boots}
    long_rates, resets_at_reboot, resets_without = [], 0, 0
    for (ta, ia, oa), (tb, ib, ob) in zip(pass_first, pass_first[1:]):
        sb = same_boot(boot_of[oa], boot_of[ob]) \
            if oa in boot_of and ob in boot_of else None
        same = sb is True
        if ib < ia:
            down += 1
            if sb is True:
                resets_without += 1
            elif sb is False:
                resets_at_reboot += 1
        elif same and tb - ta > 3600:
            long_rates.append((tb - ta) / (ib - ia))
    return {'same_pass_pairs': len(steps),
            's_per_packet_in_pass': quantiles(rates),
            's_per_packet_between_passes_same_boot': quantiles(long_rates),
            'decreases_between_passes': down,
            'decreases_where_rebooted': resets_at_reboot,
            'decreases_in_same_boot': resets_without}


def type51_check(rows):
    g = sorted((r for r in rows if r['b'][23] == 51), key=lambda r: r['t'])
    lag = [r['t'] - u32le(r['b'], 29) for r in g]
    # clock_s against reception time over the whole span (least squares)
    xs = [r['t'] for r in g]
    ys = [u32le(r['b'], 29) for r in g]
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / \
        sum((x - mx) ** 2 for x in xs)
    # one boot epoch per pass, and the reboot counter
    per_obs = collections.defaultdict(list)
    for r in g:
        per_obs[r['obs']].append(r)
    boots = []
    for obs, seq in per_obs.items():
        ep = [u32le(r['b'], 29) - u32le(r['b'], 25) / 1000 for r in seq]
        boots.append({'obs': obs, 't': seq[0]['t'],
                      'boot_epoch': statistics.median(ep),
                      'boot_epoch_spread_s': max(ep) - min(ep),
                      'reboot_count': {u32le(r['b'], 33) & 0xFFFF
                                       for r in seq},
                      'byte_37': {r['b'][37] for r in seq},
                      'uptime_h': u32le(seq[0]['b'], 25) / 3.6e6,
                      'cm': (u32le(seq[0]['b'], 29), u32le(seq[0]['b'], 25))})
    boots.sort(key=lambda b: b['t'])
    jumps, counter_ok, counter_bad, ms_rates, ambiguous = 0, 0, [], [], 0
    for a, b in zip(boots, boots[1:]):
        ca, cb = max(a['reboot_count']), min(b['reboot_count'])
        sb = same_boot(a['cm'], b['cm'])
        if sb is None:
            ambiguous += 1
            continue
        jumped = not sb
        jumps += jumped
        if (cb > ca) == jumped:
            counter_ok += 1
        else:
            counter_bad.append({'from': iso(a['t']), 'to': iso(b['t']),
                                'count': [ca, cb], 'boot_jump': jumped})
    # uptime_ms rate against clock_s within a boot (whole boot span)
    for a, b in zip(boots, boots[1:]):
        if same_boot(a['cm'], b['cm']):
            ra = per_obs[a['obs']][0]
            rb = per_obs[b['obs']][0]
            ds = u32le(rb['b'], 29) - u32le(ra['b'], 29)
            if ds > 3600:
                ms_rates.append((u32le(rb['b'], 25) -
                                 u32le(ra['b'], 25)) / 1000 / ds)
    return {
        'frames': len(g), 'passes': len(boots),
        'rx_minus_clock_s': quantiles(lag),
        'clock_s_per_rx_s_least_squares': slope,
        'span_days': (xs[-1] - xs[0]) / 86400,
        'boot_epoch_spread_in_pass_s_max': max(b['boot_epoch_spread_s']
                                               for b in boots),
        'reboots_between_passes': jumps,
        'pass_pairs_ambiguous': ambiguous,
        'reboot_count_agrees_with_jumps': counter_ok,
        'reboot_count_disagrees': counter_bad,
        'reboot_count_range': [min(min(b['reboot_count']) for b in boots),
                               max(max(b['reboot_count']) for b in boots)],
        'uptime_ms_s_per_clock_s_same_boot': quantiles(ms_rates),
        'byte_37_by_uptime_h': sorted(
            (round(b['uptime_h'], 1), sorted(b['byte_37'])) for b in boots),
    }, boots


def shadow_scan(rows):
    found = {}
    for typ in TYPES:
        g = [r for r in rows if r['b'][23] == typ and
             r['shadow'] is not None]
        sun = [r for r in g if not r['shadow']]
        dark = [r for r in g if r['shadow']]
        entry = {'sunlit': len(sun), 'shadow': len(dark),
                 'sunlit_passes': len({r['obs'] for r in sun}),
                 'shadow_passes': len({r['obs'] for r in dark}),
                 'words': []}
        found[typ] = entry
        if len(sun) < MIN_STATE_N or len(dark) < MIN_STATE_N:
            continue
        n = len(g[0]['b'])
        for off in range(PAYLOAD_START, n):
            for name, size in (('u8', 1), ('u16le', 2)):
                if off + size > n:
                    continue

                def val(r):
                    return int.from_bytes(r['b'][off:off + size], 'little')
                s = [val(r) for r in sun]
                d = [val(r) for r in dark]
                if len(set(s + d)) < 3:
                    continue
                a = auc(s, d)
                if max(a, 1 - a) < AUC_REPORT:
                    continue
                thresh = (statistics.median(s) + statistics.median(d)) / 2
                tr = transition_check(g, off, False, thresh, a > 0.5) \
                    if size == 2 else None
                entry['words'].append({
                    'offset': off, 'type': name, 'auc': round(a, 4),
                    'threshold': thresh, 'sunlit': quantiles(s),
                    'shadow': quantiles(d), 'transition': tr})
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames')
    ap.add_argument('tles')
    ap.add_argument('--out', default='out/unisat7/check.json')
    args = ap.parse_args()
    rows, other = load(args.frames)
    tles = {int(k): v for k, v in json.load(open(args.tles)).items()}
    for r in rows:
        tle = tles.get(r['obs'])
        r['shadow'] = shadow_for(tle, datetime.datetime.fromtimestamp(
            r['t'], datetime.timezone.utc)) if tle else None
    t51, boots = type51_check(rows)
    out = {
        'non_us7_frames': dict(other.most_common()),
        'structure': structure(rows),
        'type51': t51,
        'packet_index': index_check(rows, boots),
        'shadow': shadow_scan(rows),
        'with_tle': sum(r['shadow'] is not None for r in rows),
        'passes': len({r['obs'] for r in rows}),
        'first': iso(min(r['t'] for r in rows)),
        'last': iso(max(r['t'] for r in rows)),
    }
    with open(args.out, 'w') as fh:
        json.dump(out, fh, indent=1, default=lambda o: sorted(o)
                  if isinstance(o, set) else str(o))
    s = out['structure']
    print(f'{s["us7_frames"]} US7 frames, {out["passes"]} passes, '
          f'{out["first"]} .. {out["last"]}, with TLE {out["with_tle"]}')
    print('lengths', s['length_by_type'], 'size rule',
          s['payload_size_equals_len_minus_25'])
    print('type51', {k: v for k, v in t51.items()
                     if k != 'byte_37_by_uptime_h'})
    print('index', out['packet_index'])
    for typ, e in out['shadow'].items():
        print(f'type {typ}: sun {e["sunlit"]}/{e["sunlit_passes"]}p '
              f'dark {e["shadow"]}/{e["shadow_passes"]}p')
        for w in e['words']:
            tr = w['transition']
            print(f'   {w["type"]}@{w["offset"]} auc={w["auc"]} '
                  f'sun={w["sunlit"]} dark={w["shadow"]} '
                  + (f'edge {tr["agree"]}/{tr["agree"] + tr["disagree"]} '
                     f'in {tr["transition_passes"]} passes' if tr else ''))


if __name__ == '__main__':
    main()
