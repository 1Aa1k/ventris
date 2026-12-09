#!/usr/bin/env python3
"""Search UNISAT-7 frames for a magnetometer triplet, against IGRF-14.

For reports/unisat7.md. A three-axis magnetometer reading must track the
model field MAGNITUDE frame by frame whatever the attitude, so for every
offset in the type 52/53/54 payloads this tries three consecutive int16
(little and big endian) and float32 words, takes |v|, and compares it with
|B| from IGRF-14 at the SGP4 position (TLE that SatNOGS stored with the
observation). Reported per candidate: Pearson r of |v| against |B|, the
spread of |v| / |B| (coefficient of variation), and the same r computed on
deviations from each pass's own mean (so a slow level cannot help).

Usage:
  python3 telemetry/unisat7_mag.py \\
      out/unisat7/frames.json out/unisat7/tles.json --out out/unisat7/mag.json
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
from csc1_mag import igrf_norm_tesla, pearson, within_pass  # noqa: E402
from unisat7_check import load, PAYLOAD_START  # noqa: E402

TYPES = (52, 53, 54)
FORMATS = (('i16le', '<3h', 6), ('i16be', '>3h', 6), ('f32le', '<3f', 12))
MIN_DISTINCT = 10       # skip words that barely change
REPORT_R = 0.5          # print candidates at least this well correlated


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames')
    ap.add_argument('tles')
    ap.add_argument('--out', default='out/unisat7/mag.json')
    args = ap.parse_args()
    rows, _ = load(args.frames)
    tles = {int(k): v for k, v in json.load(open(args.tles)).items()}
    out = {}
    for typ in TYPES:
        keep = []
        for r in rows:
            if r['b'][23] != typ or r['obs'] not in tles:
                continue
            when = datetime.datetime.fromtimestamp(r['t'],
                                                   datetime.timezone.utc)
            m = igrf_norm_tesla(tles[r['obs']], when)
            if m:
                keep.append((r, m))
        model = [m for _, m in keep]
        n = len(keep[0][0]['b'])
        cands = []
        for name, fmt, size in FORMATS:
            for off in range(PAYLOAD_START, n - size + 1):
                vs = [struct.unpack_from(fmt, r['b'], off) for r, _ in keep]
                norms = [math.sqrt(sum(c * c for c in v)) for v in vs]
                if not all(math.isfinite(x) for x in norms) or \
                        len(set(vs)) < MIN_DISTINCT or min(norms) == 0:
                    continue
                ratio = [x / m for x, m in zip(norms, model)]
                dev_n, dev_m = within_pass(keep, norms)
                cands.append({
                    'offset': off, 'format': name,
                    'pearson_r': round(pearson(norms, model), 4),
                    'ratio_cv': round(statistics.pstdev(ratio) /
                                      statistics.fmean(ratio), 4),
                    'within_pass_r': round(pearson(dev_n, dev_m), 4)
                    if dev_n else None,
                    'norm_median': statistics.median(norms)})
        cands.sort(key=lambda c: -c['pearson_r'])
        out[typ] = {'frames': len(keep),
                    'passes': len({r['obs'] for r, _ in keep}),
                    'igrf_T': [min(model), max(model)],
                    'candidates_tried': len(cands), 'top': cands[:15]}
        print(f'type {typ}: {len(keep)} frames, {out[typ]["passes"]} passes,'
              f' {len(cands)} candidates; IGRF {min(model):.2e}..'
              f'{max(model):.2e} T')
        for c in cands[:5]:
            flag = '' if c['pearson_r'] >= REPORT_R else '  (weak)'
            print(f'   {c["format"]}@{c["offset"]} r={c["pearson_r"]} '
                  f'cv={c["ratio_cv"]} within-pass r={c["within_pass_r"]}'
                  f'{flag}')
    pathlib.Path(args.out).write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
