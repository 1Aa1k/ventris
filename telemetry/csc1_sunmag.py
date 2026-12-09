#!/usr/bin/env python3
"""Attitude-free test of the CSC-1 type-5 angle pair against the Sun.

For reports/csc1.md. In 178-byte type-5 frames the float32 pair at frame
offsets 69 and 73 is exactly 0.0 whenever SGP4 puts the satellite in
Earth shadow, and in sunlight reads like an azimuth in [-pi, pi] and an
elevation in [-pi/2, pi/2]. If the pair is the Sun direction in the body
frame, then with the float32 triplet at offset 56 (|v| tracks the IGRF
field, see csc1_mag.py) both are vectors in the SAME body frame, and the
angle between them does not depend on the (unknown) attitude:

    angle(B_body, S_body) == angle(B_igrf, S_model)   (both outside, ECI)

The body axis convention of the angle pair is unknown, so every signed
axis permutation (48) times both readings (az/el, el/az) is tried. To keep
that search honest, the convention is CHOSEN on the even-numbered
observations and SCORED only on the odd ones.

Model side: SGP4 (TLE stored with the observation), IGRF-14 via ppigrf as
a vector (geocentric r/theta/phi components rotated to Earth fixed, then
TEME with GMST), Sun vector from jy1sat_check (equatorial of date).

Usage:
  python3 telemetry/csc1_sunmag.py \\
      out/csc1/frames.json [more.json ...] --out out/csc1/sunmag.json
"""

import argparse
import datetime
import itertools
import json
import math
import pathlib
import statistics
import struct
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from jy1sat_check import sun_unit_vector, tles_from_cache  # noqa: E402
from csc1_stats import load  # noqa: E402

TYPE5_LEN = 178
ANGLE_OFF = 69       # float32 LE pair, frame offset
MAG_OFFS = (44, 56)  # float32 LE triplets, frame offsets


def model_vectors(tle, when):
    """(B_igrf, S) unit vectors in TEME, or None."""
    import numpy as np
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
    cg, sg = math.cos(g), math.sin(g)
    xe, ye, ze = r[0] * cg + r[1] * sg, -r[0] * sg + r[1] * cg, r[2]
    rad = math.sqrt(xe * xe + ye * ye + ze * ze)
    th = math.acos(ze / rad)
    ph = math.atan2(ye, xe)
    br, bt, bp = (float(np.ravel(c)[0]) for c in ppigrf.igrf_gc(
        rad, math.degrees(th), math.degrees(ph), when.replace(tzinfo=None)))
    st, ct, sp, cp = math.sin(th), math.cos(th), math.sin(ph), math.cos(ph)
    be = (br * st * cp + bt * ct * cp - bp * sp,
          br * st * sp + bt * ct * sp + bp * cp,
          br * ct - bt * st)
    b_teme = (be[0] * cg - be[1] * sg, be[0] * sg + be[1] * cg, be[2])
    return unit(b_teme), unit(sun_unit_vector(when))


def unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def angle(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, sum(
        x * y for x, y in zip(unit(a), unit(b)))))))


def sun_body(az, el, perm, signs):
    base = (math.cos(el) * math.cos(az), math.cos(el) * math.sin(az),
            math.sin(el))
    return tuple(signs[i] * base[perm[i]] for i in range(3))


CONVENTIONS = [(swap, perm, signs)
               for swap in (False, True)
               for perm in itertools.permutations(range(3))
               for signs in itertools.product((1, -1), repeat=3)]


def residuals(frames, mag_off, conv):
    swap, perm, signs = conv
    out = []
    for f in frames:
        a, e = f['pair'][::-1] if swap else f['pair']
        out.append(angle(f['mag'][mag_off], sun_body(a, e, perm, signs))
                   - f['model_angle'])
    return out


def score(res):
    absr = sorted(abs(x) for x in res)
    return {'n': len(res), 'median_abs_deg': round(statistics.median(absr), 2),
            'p90_abs_deg': round(absr[int(0.9 * len(absr))], 2),
            'max_abs_deg': round(absr[-1], 2)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames', nargs='+')
    ap.add_argument('--cache', default='~/.cache/satdecode-csc1')
    ap.add_argument('--out', default='out/csc1/sunmag.json')
    args = ap.parse_args()
    tles = tles_from_cache(args.cache)
    seen, frames = set(), []
    for path in args.frames:
        for r in load(path):
            b = r['b']
            if (len(b) != TYPE5_LEN or b[16] != 5 or b in seen
                    or r['obs'] not in tles):
                continue
            seen.add(b)
            pair = struct.unpack_from('<2f', b, ANGLE_OFF)
            if pair[1] == 0.0:      # shadow (both 0) or edge frame (-pi, 0)
                continue
            when = datetime.datetime.fromtimestamp(r['t'],
                                                   datetime.timezone.utc)
            mag = {o: struct.unpack_from('<3f', b, o) for o in MAG_OFFS}
            if not all(any(v) for v in mag.values()):
                continue            # all-zero field vector: no direction
            mv = model_vectors(tles[r['obs']], when)
            if not mv:
                continue
            frames.append({'obs': r['obs'], 'pair': pair, 'mag': mag,
                           'model_angle': angle(*mv)})
    obs_ids = sorted({f['obs'] for f in frames})
    train_ids = set(obs_ids[0::2])
    train = [f for f in frames if f['obs'] in train_ids]
    test = [f for f in frames if f['obs'] not in train_ids]
    model = [f['model_angle'] for f in frames]
    out = {'frames': len(frames), 'passes': len(obs_ids),
           'train_frames': len(train), 'test_frames': len(test),
           'model_angle_deg': {'min': round(min(model), 1),
                               'max': round(max(model), 1)},
           'by_mag_offset': {}}
    for mo in MAG_OFFS:
        ranked = sorted(CONVENTIONS, key=lambda c: statistics.median(
            abs(x) for x in residuals(train, mo, c)))
        best = ranked[0]
        # null: the same pipeline against shuffled model angles
        shuf = [dict(f, model_angle=m) for f, m in zip(
            test, [g['model_angle'] for g in test[1:] + test[:1]])]
        out['by_mag_offset'][mo] = {
            'convention': {'swap_az_el': best[0], 'perm': best[1],
                           'signs': best[2]},
            'train': score(residuals(train, mo, best)),
            'test': score(residuals(test, mo, best)),
            'test_null_shifted_model': score(residuals(shuf, mo, best)),
            'second_best_train': score(residuals(train, mo, ranked[1]))}
    pathlib.Path(args.out).write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
