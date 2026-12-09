#!/usr/bin/env python3
"""Test float32 triplets in CSC-1 type-5 frames against the IGRF field.

For reports/csc1.md. csc1_stats/csc1_check found float32 little-endian
words in the 178-byte type-5 frames whose triplet norm is a few 1e-5,
the size of the geomagnetic field in tesla at 500 km. This script checks
that guess against an outside model: for every frame, SGP4 (TLE stored with
the observation) gives the position, the position is rotated TEME -> Earth
fixed with GMST, and IGRF-14 (ppigrf) gives |B| there at that time.

A magnetometer triplet must track the model magnitude frame by frame
(the attitude does not change |B|). Reported per candidate offset: Pearson
r between |v| and |B_igrf|, the median ratio, and its spread.

Usage:
  python3 telemetry/csc1_mag.py out/csc1/frames.json \\
      --out out/csc1/mag.json
"""

import argparse
import datetime
import json
import math
import pathlib
import statistics
import struct
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from jy1sat_check import tles_from_cache  # noqa: E402
from csc1_stats import load  # noqa: E402

TYPE5_LEN = 178
CANDIDATES = range(44, 120, 4)   # every aligned triplet start in the block


def igrf_norm_tesla(tle, when):
    import ppigrf
    from sgp4.api import Satrec, jday
    from sgp4.propagation import gstime
    sat = Satrec.twoline2rv(*tle)
    jd, fr = jday(when.year, when.month, when.day, when.hour, when.minute,
                  when.second)
    err, r, _ = sat.sgp4(jd, fr)
    if err:
        return None
    g = gstime(jd + fr)
    x = r[0] * math.cos(g) + r[1] * math.sin(g)
    y = -r[0] * math.sin(g) + r[1] * math.cos(g)
    z = r[2]
    rad = math.sqrt(x * x + y * y + z * z)
    theta = math.degrees(math.acos(z / rad))
    phi = math.degrees(math.atan2(y, x))
    br, bt, bp = ppigrf.igrf_gc(rad, theta, phi,
                                when.replace(tzinfo=None))
    import numpy as np
    b = [float(np.ravel(c)[0]) for c in (br, bt, bp)]
    return math.sqrt(sum(c * c for c in b)) * 1e-9


def pearson(a, b):
    ma, mb = statistics.fmean(a), statistics.fmean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) *
                    sum((y - mb) ** 2 for y in b))
    return num / den if den else 0.0


def within_pass(keep, norms, min_frames=4):
    by_obs = {}
    for (r, m), n in zip(keep, norms):
        by_obs.setdefault(r['obs'], []).append((n, m))
    dev_n, dev_m = [], []
    for vals in by_obs.values():
        if len(vals) < min_frames:
            continue
        mn = statistics.fmean(v[0] for v in vals)
        mm = statistics.fmean(v[1] for v in vals)
        dev_n += [v[0] - mn for v in vals]
        dev_m += [v[1] - mm for v in vals]
    return dev_n, dev_m


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames', nargs='+')
    ap.add_argument('--cache', default='~/.cache/satdecode-csc1')
    ap.add_argument('--out', default='out/csc1/mag.json')
    args = ap.parse_args()
    tles = tles_from_cache(args.cache)
    rows = [r for path in args.frames for r in load(path)
            if len(r['b']) == TYPE5_LEN and r['b'][16] == 5
            and r['obs'] in tles]
    seen, uniq = set(), []
    for r in rows:              # one copy of each distinct frame
        if r['b'] not in seen:
            seen.add(r['b'])
            uniq.append(r)
    model = []
    for r in uniq:
        when = datetime.datetime.fromtimestamp(r['t'], datetime.timezone.utc)
        model.append(igrf_norm_tesla(tles[r['obs']], when))
    keep = [(r, m) for r, m in zip(uniq, model) if m]
    out = {'frames': len(keep),
           'passes': len({r['obs'] for r, _ in keep}),
           'igrf_tesla': {'min': min(m for _, m in keep),
                          'max': max(m for _, m in keep)},
           'candidates': []}
    for off in CANDIDATES:
        norms = []
        for r, _ in keep:
            v = struct.unpack_from('<3f', r['b'], off)
            norms.append(math.sqrt(sum(c * c for c in v)))
        if not all(math.isfinite(n) for n in norms):
            continue
        ratio = [n / m for n, (_, m) in zip(norms, keep)]
        # within pass: deviations from each pass's own mean, pooled, so the
        # slow pass-to-pass level (and any fixed scale error) cannot help
        dev_n, dev_m = within_pass(keep, norms)
        out['candidates'].append({
            'offset': off, 'pearson_r': round(pearson(
                norms, [m for _, m in keep]), 4),
            'ratio_median': round(statistics.median(ratio), 4),
            'ratio_p05': round(sorted(ratio)[len(ratio) // 20], 4),
            'ratio_p95': round(sorted(ratio)[-len(ratio) // 20], 4),
            'within_pass_r': round(pearson(dev_n, dev_m), 4),
            'within_pass_frames': len(dev_n),
            'norm_median_T': statistics.median(norms)})
    pathlib.Path(args.out).write_text(json.dumps(out, indent=1))
    print(f'{out["frames"]} distinct type-5 frames, {out["passes"]} passes,'
          f' IGRF |B| {out["igrf_tesla"]}')
    for c in out['candidates']:
        print(f'  f32 triplet @{c["offset"]}: r={c["pearson_r"]} '
              f'ratio {c["ratio_median"]} '
              f'[{c["ratio_p05"]}, {c["ratio_p95"]}] within-pass r='
              f'{c["within_pass_r"]} ({c["within_pass_frames"]} frames)')


if __name__ == '__main__':
    main()
