#!/usr/bin/env python3
"""Physics checks on candidate ERMIS-2 (NORAD 68420) fields, real frames only.

For reports/ermis2.md. Candidates come from telemetry/ermis2_stats.py and
from reading the bytes; this script tests them against things outside the
frame. Offsets are FRAME byte offsets of the CSP packet (byte 0 = first
CSP header byte); frames whose station appended a second CRC32C are cut
back to the CSP packet first (see unwrap()).

  framing   CSP v1 header bytes 0-3, CRC32C over the payload in the last
            4 bytes (libcsp, big-endian); some stations add a second
            CRC32C over everything before it.
  time      u32be @11 against SatNOGS reception time (demod file name, 1 s).
  uptime    u32be @17 in types 6-11 against reception time; the boot
            epoch (time @11 - uptime) must stay constant within a pass.
  ecef      type 72: float64be x,y,z @21 and vx,vy,vz @49 against SGP4
            (TLE stored with the observation) rotated TEME -> ECEF by
            GMST, at the frame's own time @11 plus a scanned offset.
  geodetic  type 71: float64be @17/25/33 against the SGP4 WGS-84
            latitude (deg), longitude (deg), height (m).
  igrf      type 106: float32be triplets @17 and @29 |v| against IGRF-14
            |B| (microtesla) at the SGP4 position.

Needs sgp4 and ppigrf (the csc1-re venv has both).

Usage:
  python3 telemetry/ermis2_check.py \\
      out/ermis2/frames.json out/ermis2/tles.json --out out/ermis2/check.json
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
from suomi100_units import crc32c  # noqa: E402

TYPE_OFF = 5
TIME_OFF = 11
UPTIME_OFF = 17
UPTIME_TYPES = (6, 7, 8, 9, 10, 11)
OMEGA_EARTH = 7.2921150e-5          # rad/s
WGS84_A = 6378137.0
WGS84_F = 1 / 298.257223563
SEARCH_COARSE_S = range(-1500, 61, 5)   # state sample time vs time @11
FINE_HALF_WIDTH = 60                    # tenths of a second each side


def unwrap(b):
    """CSP packet without the station-appended outer CRC32C, or None if
    neither CRC layout verifies."""
    rx = int.from_bytes(b[-4:], 'big')
    if crc32c(b[4:-4]) == rx:
        return b
    if crc32c(b[:-4]) == rx and \
            crc32c(b[4:-8]) == int.from_bytes(b[-8:-4], 'big'):
        return b[:-4]
    return None


def parse_time(text):
    return datetime.datetime.fromisoformat(text.replace('Z', '+00:00'))


def load(frames_path, tles_path):
    tles = {int(k): v for k, v in json.load(open(tles_path)).items()}
    rows, bad = [], 0
    for f in json.load(open(frames_path))['frames']:
        if not f.get('hex'):
            continue
        b = unwrap(bytes.fromhex(f['hex']))
        if b is None:
            bad += 1
            continue
        rows.append({'b': b, 'kind': b[TYPE_OFF],
                     't': parse_time(f['time']).timestamp(),
                     'obs': f['observation_id'], 'station': f['station'],
                     'tle': tles.get(f['observation_id'])})
    return rows, bad


def u32(b, off):
    return int.from_bytes(b[off:off + 4], 'big')


def q(vals):
    vals = sorted(vals)
    if not vals:
        return None
    pick = (lambda x: vals[min(len(vals) - 1, int(x * len(vals)))])
    return {'n': len(vals), 'min': round(vals[0], 3),
            'p05': round(pick(0.05), 3), 'p50': round(pick(0.5), 3),
            'p95': round(pick(0.95), 3), 'max': round(vals[-1], 3)}


# ------------------------------------------------------------- clocks

def time_check(rows):
    lag = collections.defaultdict(list)
    zero = collections.Counter()
    for r in rows:
        v = u32(r['b'], TIME_OFF)
        if v == 0:
            zero[r['kind']] += 1
            continue
        lag[r['obs']].append(v - r['t'])
    per_pass = {str(o): q(v) for o, v in lag.items()}
    allv = [x for v in lag.values() for x in v]
    return {'zero_by_type': dict(zero), 'lag_s_all': q(allv),
            'lag_s_per_pass': per_pass}


def uptime_check(rows):
    boots = collections.defaultdict(list)
    pairs, rates = 0, []
    by_obs = collections.defaultdict(list)
    for r in rows:
        if r['kind'] in UPTIME_TYPES and u32(r['b'], TIME_OFF):
            by_obs[r['obs']].append(r)
            boots[r['obs']].append(u32(r['b'], TIME_OFF) -
                                   u32(r['b'], UPTIME_OFF))
    for seq in by_obs.values():
        seq.sort(key=lambda r: r['t'])
        for a, b in zip(seq, seq[1:]):
            dt = u32(b['b'], TIME_OFF) - u32(a['b'], TIME_OFF)
            if dt > 0:
                pairs += 1
                rates.append((u32(b['b'], UPTIME_OFF) -
                              u32(a['b'], UPTIME_OFF)) / dt)
    spread = {str(o): max(v) - min(v) for o, v in boots.items()}
    epochs = sorted({statistics.median(v) for v in boots.values()})
    return {'pairs': pairs, 'rate_per_s': q(rates),
            'boot_spread_s_within_pass': spread,
            'boot_epochs_utc': [datetime.datetime.fromtimestamp(
                e, datetime.timezone.utc).isoformat() for e in epochs]}


# ------------------------------------------------------------- orbit

def sgp4_ecef(tle, ts):
    from sgp4.api import Satrec, jday
    from sgp4.propagation import gstime
    when = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc)
    sat = Satrec.twoline2rv(*tle)
    jd, fr = jday(when.year, when.month, when.day, when.hour, when.minute,
                  when.second + when.microsecond / 1e6)
    err, r, v = sat.sgp4(jd, fr)
    if err:
        return None
    g = gstime(jd + fr)
    c, s = math.cos(g), math.sin(g)
    rx, ry = c * r[0] + s * r[1], -s * r[0] + c * r[1]
    vx, vy = c * v[0] + s * v[1], -s * v[0] + c * v[1]
    vx += OMEGA_EARTH * ry
    vy -= OMEGA_EARTH * rx
    return ([rx * 1e3, ry * 1e3, r[2] * 1e3],
            [vx * 1e3, vy * 1e3, v[2] * 1e3])


def geodetic(p):
    x, y, z = p
    e2 = WGS84_F * (2 - WGS84_F)
    lon = math.atan2(y, x)
    rho = math.hypot(x, y)
    lat = math.atan2(z, rho * (1 - e2))
    for _ in range(6):
        n = WGS84_A / math.sqrt(1 - e2 * math.sin(lat) ** 2)
        h = rho / math.cos(lat) - n
        lat = math.atan2(z, rho * (1 - e2 * n / (n + h)))
    return math.degrees(lat), math.degrees(lon), h


def dist(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def geodetic_to_ecef(lat, lon, h):
    e2 = WGS84_F * (2 - WGS84_F)
    la, lo = math.radians(lat), math.radians(lon)
    n = WGS84_A / math.sqrt(1 - e2 * math.sin(la) ** 2)
    return ((n + h) * math.cos(la) * math.cos(lo),
            (n + h) * math.cos(la) * math.sin(lo),
            (n * (1 - e2) + h) * math.sin(la))


def state_position(kind, b):
    """Earth-fixed position (m) a type 71 or 72 frame claims."""
    if kind == 72:
        return struct.unpack_from('>3d', b, 21)
    return geodetic_to_ecef(*struct.unpack_from('>3d', b, 17))


def best_state(tle, t, p):
    """SGP4 time (offset from t, 0.1 s steps) closest to position p.

    The state is not always fresh: it repeats unchanged for up to ~20 min
    while time @11 moves on, so each frame gets its own offset."""
    _, s = min((dist(p, sgp4_ecef(tle, t + s)[0]), s)
               for s in SEARCH_COARSE_S)
    _, s = min((dist(p, sgp4_ecef(tle, t + s / 10)[0]), s / 10)
               for s in range(s * 10 - FINE_HALF_WIDTH,
                              s * 10 + FINE_HALF_WIDTH + 1))
    r, v = sgp4_ecef(tle, t + s)
    return s, r, v


def state_check(rows, kind):
    """Per frame: best-fit SGP4 time, then position/velocity error there.
    Inertial (TEME, no rotation) is reported as the alternative frame."""
    sel = [r for r in rows if r['kind'] == kind and r['tle']
           and u32(r['b'], TIME_OFF)]
    if not sel:
        return {'frames': 0}
    perr, verr, offs, dh, stale = [], [], [], [], 0
    seen = set()
    for r in sel:
        p = state_position(kind, r['b'])
        off, m, mv = best_state(r['tle'], u32(r['b'], TIME_OFF), p)
        perr.append(dist(p, m) / 1e3)
        offs.append(off)
        body = r['b'][17:-4]
        stale += body in seen
        seen.add(body)
        if kind == 72:
            verr.append(dist(struct.unpack_from('>3d', r['b'], 49), mv))
        else:
            dh.append((struct.unpack_from('>d', r['b'], 33)[0] -
                       geodetic(m)[2]) / 1e3)
    out = {'frames': len(sel), 'passes': len({r['obs'] for r in sel}),
           'repeated_state_frames': stale,
           'pos_err_km': q(perr), 'sample_offset_s': q(offs)}
    if kind == 72:
        out['vel_err_m_s'] = q(verr)
        out['inertial_pos_err_km'] = q([teme_best(r) for r in sel[:20]])
        out['flag_17_values'] = sorted({u32(r['b'], 17) for r in sel})
        out['flag_17_eq_45'] = all(r['b'][17:21] == r['b'][45:49]
                                   for r in sel)
    else:
        out['height_err_km'] = q(dh)
    return out


def teme_best(r):
    """Best position error (km) reading the type 72 state as TEME."""
    from sgp4.api import Satrec, jday
    sat = Satrec.twoline2rv(*r['tle'])
    p = struct.unpack_from('>3d', r['b'], 21)
    best = None
    for s in SEARCH_COARSE_S:
        w = datetime.datetime.fromtimestamp(u32(r['b'], TIME_OFF) + s,
                                            datetime.timezone.utc)
        jd, fr = jday(w.year, w.month, w.day, w.hour, w.minute, w.second)
        err, pos, _ = sat.sgp4(jd, fr)
        if not err:
            e = dist(p, [c * 1e3 for c in pos]) / 1e3
            best = e if best is None else min(best, e)
    return best


def igrf_ut(tle, ts):
    import numpy as np
    import ppigrf
    m = sgp4_ecef(tle, ts)
    if m is None:
        return None
    x, y, z = (c / 1e3 for c in m[0])
    rad = math.sqrt(x * x + y * y + z * z)
    theta = math.degrees(math.acos(z / rad))
    phi = math.degrees(math.atan2(y, x))
    when = datetime.datetime.fromtimestamp(ts, datetime.timezone.utc)
    br, bt, bp = ppigrf.igrf_gc(rad, theta, phi, when.replace(tzinfo=None))
    b = [float(np.ravel(c)[0]) for c in (br, bt, bp)]
    return math.sqrt(sum(c * c for c in b)) / 1e3


def pearson(a, b):
    ma, mb = statistics.mean(a), statistics.mean(b)
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    if not sa or not sb:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


def within_pass_r(keep, norms, model):
    """Pearson r of |v| vs IGRF |B| after removing each pass mean."""
    by = collections.defaultdict(list)
    for r, n, m in zip(keep, norms, model):
        by[r['obs']].append((n, m))
    xs, ys = [], []
    for seq in by.values():
        if len(seq) < 4:
            continue
        mn = statistics.mean(s[0] for s in seq)
        mm = statistics.mean(s[1] for s in seq)
        xs += [s[0] - mn for s in seq]
        ys += [s[1] - mm for s in seq]
    return (round(pearson(xs, ys), 3) if xs else None), len(xs)


def igrf_check(rows):
    sel = [r for r in rows if r['kind'] == 106 and r['tle']
           and u32(r['b'], TIME_OFF)]
    out = {'frames': len(sel), 'passes': len({r['obs'] for r in sel})}
    model = [igrf_ut(r['tle'], u32(r['b'], TIME_OFF)) for r in sel]
    keep = [(r, m) for r, m in zip(sel, model) if m]
    for name, off in (('triplet_17', 17), ('triplet_29', 29)):
        norms = [math.sqrt(sum(c * c for c in
                               struct.unpack_from('>3f', r['b'], off)))
                 for r, _ in keep]
        ratio = [n / m for n, (_, m) in zip(norms, keep)]
        r_wp, n_wp = within_pass_r([k[0] for k in keep], norms,
                                   [k[1] for k in keep])
        out[name] = {'ratio_to_igrf': q(ratio),
                     'pooled_r': round(pearson(norms, [k[1] for k in keep]),
                                       3) if len(keep) > 2 else None,
                     'within_pass_r': r_wp, 'within_pass_frames': n_wp}
    out['igrf_ut'] = q([m for _, m in keep])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames')
    ap.add_argument('tles')
    ap.add_argument('--out', default='out/ermis2/check.json')
    args = ap.parse_args()
    rows, bad = load(args.frames, args.tles)
    report = {'frames': len(rows), 'crc_failed': bad,
              'observations': len({r['obs'] for r in rows}),
              'with_tle': sum(1 for r in rows if r['tle']),
              'types': dict(collections.Counter(r['kind'] for r in rows)),
              'time': time_check(rows), 'uptime': uptime_check(rows),
              'ecef': state_check(rows, 72),
              'geodetic': state_check(rows, 71),
              'igrf': igrf_check(rows)}
    with open(args.out, 'w') as fh:
        json.dump(report, fh, indent=1)
    brief = {k: v for k, v in report.items() if k != 'time'}
    brief['time'] = {k: v for k, v in report['time'].items()
                     if k != 'lag_s_per_pass'}
    print(json.dumps(brief, indent=1))


if __name__ == '__main__':
    main()
