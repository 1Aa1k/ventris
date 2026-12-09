#!/usr/bin/env python3
"""Physics checks on candidate CSC-1 (NORAD 58022) fields, real frames only.

For reports/csc1.md. Candidates come from telemetry/csc1_stats.py; this
script tests them against things outside the frame:

  time    the 32-bit words at frame offsets 35 and 39 (u32le) against the
          reception time (demod file time stamp, UTC, 1 s), within a pass
          and across passes; the 32-bit word at offset 18 against the same.
  shadow  SGP4 on the TLE stored with each observation + a low-precision
          Sun vector + cylindrical shadow (same geometry as the JY1Sat
          check) gives sunlit / shadow per frame. Every 16-bit word at every
          offset of every frame type is scored by how well it separates the
          two states (rank AUC); the best ones are reported with medians
          and the overlap.

Needs sgp4 (the tigrisat-re venv has it). Output: JSON on --out and a
short summary on stdout.

Usage:
  python3 telemetry/csc1_check.py \\
      out/csc1/frames.json --cache ~/.cache/satdecode-csc1 \\
      --out out/csc1/check.json
"""

import argparse
import collections
import datetime
import json
import pathlib
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from jy1sat_check import shadow_for, tles_from_cache  # noqa: E402
from csc1_stats import load, group_key, same_pass_pairs  # noqa: E402

COMMON_TYPES = (1, 2, 3, 4, 5, 10)   # frames that carry the shared header
UNIX_OFF = 39                        # u32le, frame offset
UPTIME_OFF = 35                      # u32le, frame offset
CYCLE_OFF = 18                       # u32le, frame offset (types 1-5)
HEADER_END = 44                      # first byte after the shared header
AUC_REPORT = 0.95                    # report words separating better than
MIN_STATE_N = 30                     # frames needed in each state


def u32(b, off):
    return int.from_bytes(b[off:off + 4], 'little')


def iso(ts):
    return datetime.datetime.fromtimestamp(
        ts, datetime.timezone.utc).isoformat(timespec='seconds')


def quantiles(vals):
    vals = sorted(vals)
    pick = (lambda q: vals[min(len(vals) - 1, int(q * len(vals)))])
    return {'n': len(vals), 'min': vals[0], 'p01': pick(0.01),
            'p50': pick(0.5), 'p99': pick(0.99), 'max': vals[-1]}


# ------------------------------------------------------------- time

def unix_check(rows):
    """Offset 39 as Unix seconds minus reception time."""
    res = [u32(r['b'], UNIX_OFF) - r['t'] for r in rows]
    return {'residual_s': quantiles(res),
            'within_10s': sum(abs(x) <= 10 for x in res) / len(res),
            'within_60s': sum(abs(x) <= 60 for x in res) / len(res),
            'first': iso(min(u32(r['b'], UNIX_OFF) for r in rows)),
            'last': iso(max(u32(r['b'], UNIX_OFF) for r in rows))}


def counter_check(rows, off, name):
    """Step per second of a u32le word: within a pass (pairs of distinct
    frames) and across passes (first frame of each observation)."""
    pairs = list(same_pass_pairs(rows))
    rate_unix, rate_rx = [], []
    for a, b in pairs:
        d = u32(b['b'], off) - u32(a['b'], off)
        du = u32(b['b'], UNIX_OFF) - u32(a['b'], UNIX_OFF)
        if du > 0:
            rate_unix.append(d / du)
        if b['t'] > a['t']:
            rate_rx.append(d / (b['t'] - a['t']))
    decreases = sum(u32(b['b'], off) < u32(a['b'], off) for a, b in pairs)
    first = {}
    for r in rows:
        first.setdefault(r['obs'], r)
    seq = sorted(first.values(), key=lambda r: r['t'])
    steps = []
    for a, b in zip(seq, seq[1:]):
        du = u32(b['b'], UNIX_OFF) - u32(a['b'], UNIX_OFF)
        d = u32(b['b'], off) - u32(a['b'], off)
        steps.append({'from': iso(a['t']), 'to': iso(b['t']),
                      'delta': d, 'unix_delta': du,
                      'ratio': round(d / du, 5) if du else None})
    return {'field': name, 'offset': off, 'pairs': len(pairs),
            'pair_decreases': decreases,
            'rate_per_unix_s': quantiles(rate_unix) if rate_unix else None,
            'rate_per_rx_s': quantiles(rate_rx) if rate_rx else None,
            'across_passes': steps}


def boot_check(rows):
    """Unix time minus the 1 s counter = implied boot time. Constant
    between reboots if offset 35 counts seconds since boot."""
    boots = collections.Counter()
    for r in rows:
        boots[u32(r['b'], UNIX_OFF) - u32(r['b'], UPTIME_OFF)] += 1
    # merge boot times within 3 s (1 s quantisation on both words)
    merged = []
    for t in sorted(boots):
        if merged and t - merged[-1][1] <= 3:
            merged[-1][1] = t
            merged[-1][2] += boots[t]
        else:
            merged.append([t, t, boots[t]])
    return [{'boot_from': iso(a), 'boot_to': iso(b), 'frames': n}
            for a, b, n in merged]


# ----------------------------------------------------------- shadow

def auc(sun, dark):
    """P(sunlit value > shadow value), ties half (Mann-Whitney)."""
    allv = sorted([(v, 1) for v in sun] + [(v, 0) for v in dark])
    rank, i, rsum = 0, 0, 0.0
    while i < len(allv):
        j = i
        while j < len(allv) and allv[j][0] == allv[i][0]:
            j += 1
        avg = (i + 1 + j) / 2
        rsum += avg * sum(1 for k in range(i, j) if allv[k][1])
        i = j
    ns, nd = len(sun), len(dark)
    return (rsum - ns * (ns + 1) / 2) / (ns * nd)


def transition_check(rows, off, signed, thresh, sunlit_high):
    """Passes that cross the computed shadow edge: does the word cross
    `thresh` at the same frame? Per misclassified frame, the time to the
    nearest computed state change in its pass is reported, so edge jitter
    (1 s file time, cylindrical shadow, penumbra) shows as small values."""
    by_obs = collections.defaultdict(list)
    for r in rows:
        if r['shadow'] is not None:
            by_obs[r['obs']].append(r)
    passes, ok, bad, bad_dist = 0, 0, 0, []
    for seq in by_obs.values():
        states = {r['shadow'] for r in seq}
        if len(states) < 2:
            continue
        passes += 1
        seq.sort(key=lambda r: r['t'])
        edges = [b['t'] for a, b in zip(seq, seq[1:])
                 if a['shadow'] != b['shadow']]
        for r in seq:
            v = int.from_bytes(r['b'][off:off + 2], 'little', signed=signed)
            says_sun = (v > thresh) == sunlit_high
            if says_sun == (not r['shadow']):
                ok += 1
            else:
                bad += 1
                bad_dist.append(min(abs(r['t'] - e) for e in edges))
    return {'transition_passes': passes, 'agree': ok, 'disagree': bad,
            'disagree_s_from_edge': sorted(bad_dist)}


def shadow_scan(groups):
    found = {}
    for key, rows in groups.items():
        have = [r for r in rows if r['shadow'] is not None]
        sun = [r for r in have if not r['shadow']]
        dark = [r for r in have if r['shadow']]
        if len(sun) < MIN_STATE_N or len(dark) < MIN_STATE_N:
            continue
        n = len(rows[0]['b'])
        hits = []
        for off in range(HEADER_END, n - 1):
            for name, signed in (('u16le', False), ('i16le', True)):
                def val(r):
                    return int.from_bytes(r['b'][off:off + 2], 'little',
                                          signed=signed)
                s = [val(r) for r in sun]
                d = [val(r) for r in dark]
                if len(set(s + d)) < 3:
                    continue
                a = auc(s, d)
                sep = max(a, 1 - a)
                if sep >= AUC_REPORT:
                    thresh = (statistics.median(s) +
                              statistics.median(d)) / 2
                    hits.append({
                        'transition': transition_check(
                            have, off, signed, thresh, a > 0.5),
                        'threshold': thresh,
                        'offset': off, 'type': name, 'auc': round(a, 4),
                        'sunlit': quantiles(s), 'shadow': quantiles(d),
                        'sunlit_passes': len({r['obs'] for r in sun}),
                        'shadow_passes': len({r['obs'] for r in dark})})
        found[key] = {'sunlit': len(sun), 'shadow': len(dark),
                      'words': hits}
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames')
    ap.add_argument('--cache', default='~/.cache/satdecode-csc1')
    ap.add_argument('--out', default='out/csc1/check.json')
    args = ap.parse_args()
    rows = load(args.frames)
    tles = tles_from_cache(args.cache)
    for r in rows:
        tle = tles.get(r['obs'])
        r['shadow'] = shadow_for(tle, datetime.datetime.fromtimestamp(
            r['t'], datetime.timezone.utc)) if tle else None
    common = [r for r in rows if len(r['b']) > HEADER_END
              and r['b'][16] in COMMON_TYPES]
    cyc = [r for r in common if r['b'][16] != 10]
    groups = collections.defaultdict(list)
    for r in rows:
        groups[group_key(r['b'])].append(r)
    out = {
        'frames': len(rows), 'with_tle': sum(r['shadow'] is not None
                                             for r in rows),
        'common_header_frames': len(common),
        'unix_time': unix_check(common),
        'uptime': counter_check(common, UPTIME_OFF, 'u32le@35'),
        'cycle': counter_check(cyc, CYCLE_OFF, 'u32le@18'),
        'boots': boot_check(common),
        'shadow': shadow_scan(groups),
    }
    pathlib.Path(args.out).write_text(json.dumps(out, indent=1))
    u = out['unix_time']
    print(f'frames {out["frames"]}, with TLE {out["with_tle"]}, '
          f'common header {len(common)}')
    print(f'unix@39 - rx: {u["residual_s"]}, within 10 s {u["within_10s"]:.4f}')
    for k in ('uptime', 'cycle'):
        c = out[k]
        print(f'{k} {c["field"]}: pairs {c["pairs"]}, decreases '
              f'{c["pair_decreases"]}, per unix s {c["rate_per_unix_s"]}')
    print(f'boots: {len(out["boots"])}')
    for key, s in out['shadow'].items():
        print(f'{key}: sunlit {s["sunlit"]} shadow {s["shadow"]}, '
              f'{len(s["words"])} words with AUC>={AUC_REPORT}')
        for w in s['words'][:12]:
            print(f'   {w["type"]}@{w["offset"]} auc={w["auc"]} '
                  f'sun p50={w["sunlit"]["p50"]} dark p50={w["shadow"]["p50"]}'
                  f' trans {w["transition"]["transition_passes"]}p '
                  f'{w["transition"]["agree"]}/{w["transition"]["disagree"]}')


if __name__ == '__main__':
    main()
