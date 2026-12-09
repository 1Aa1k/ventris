#!/usr/bin/env python3
"""Check the published BisonSat beacon layout against real SatNOGS frames.

For reports/bisonsat.md. The operator publishes a 124-byte beacon record
("BisonSat Beacon Data Format v2 2015/10/10", cubesat.skc.edu). In every
real frame that record sits at AX.25 info offset 7 (frame offset 23),
after 7 bytes the table does not describe. This script tests each table
field against things outside the frame:

  structure  frame lengths, AX.25 header, "BEA" + "WH2XPM" at record 0..8
  osticks    u32 LE @16: rate against SatNOGS reception time, within a pass
             and across passes
  rtc        @9..15 read as BCD and as binary, offset to reception time
  adc        the 26 uint16 EPS words @40..91: high 6 bits, 10-bit value
             range, the published equation applied
  shadow     SGP4 (TLE stored with the observation) + cylindrical shadow:
             panel currents / voltages, sunlit vs shadow (AUC)
  mag        hmb_magxyz as int16 x3: |m| against IGRF-14 |B| (pooled ratio
             spread and within-pass Pearson r)

Record offsets below are offsets into the 124-byte record (the table's own
"Byte Offset" column), not frame offsets.

Usage:
  python3 telemetry/bisonsat_check.py \\
      out/bisonsat/frames.json out/bisonsat/tles.json --out out/bisonsat/check.json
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
from jy1sat_check import shadow_for  # noqa: E402

INFO_OFF = 16          # AX.25: 7 dest + 7 src + ctl + pid
PREFIX_LEN = 7         # undocumented bytes before the record
REC_OFF = INFO_OFF + PREFIX_LEN
REC_LEN = 124
MAGIC = b'BEAWH2XPM'

# (record offset, name, slope, intercept) from the operator table
ADC = [
    (40, 'y_plus_current_ma', -2.654438173, 2122.714212),
    (42, 'y_plus_temperature_c', -0.163, 110.338),
    (44, 'y_pair_voltage_v', -0.02180794, 25.20339005),
    (46, 'x_minus_current_ma', -2.622765877, 2094.034732),
    (48, 'x_minus_temperature_c', -0.163, 110.338),
    (50, 'x_pair_voltage_v', -0.021605725, 25.09558713),
    (52, 'x_plus_current_ma', -2.697517539, 2153.457906),
    (54, 'x_plus_temperature_c', -0.163, 110.338),
    (56, 'z_pair_voltage_v', -0.021569775, 25.04472586),
    (58, 'z_plus_current_ma', -2.393681523, 1924.208701),
    (60, 'z_plus_temperature_c', -0.163, 110.338),
    (62, 'y_minus_current_ma', -2.704162537, 2151.8444),
    (64, 'y_minus_temperature_c', -0.163, 110.338),
    (66, 'battery_current_ma', -5.439926976, 4339.741671),
    (68, 'bat1_temperature_c', -0.325847181, 131.6688244),
    (70, 'bat1_full_voltage_v', -0.013973418, 10.53968),
    (72, 'bat1_current_direction', None, None),
    (74, 'bat1_current_ma', -3.556289641, 3057.8955),
    (76, 'bat0_temperature_c', -0.325847181, 131.6688244),
    (78, 'bat0_full_voltage_v', -0.013623206, 10.49099522),
    (80, 'bus_5v_current_ma', -7.088176451, 5655.60727),
    (82, 'bus_3v3_current_ma', -5.636993603, 4496.055437),
    (84, 'bat0_current_direction', None, None),
    (86, 'bat0_current_ma', -3.70517192, 3154.522264),
    (88, 'z_minus_temperature_c', -0.163, 110.338),
    (90, 'z_minus_current_ma', -2.514684983, 1999.765277),
]
MIN_PASS_FRAMES = 4


def parse_time(text):
    return datetime.datetime.fromisoformat(text.replace('Z', '+00:00'))


def load(frames_path, tles_path):
    doc = json.load(open(frames_path))
    tles = json.load(open(tles_path)) if tles_path else {}
    rows, other, seen = [], collections.Counter(), set()
    for f in doc['frames']:
        if not f.get('hex'):
            continue
        b = bytes.fromhex(f['hex'])
        key = (f['observation_id'], b)
        if key in seen:       # same frame heard twice in one obs
            continue
        seen.add(key)
        rec = b[REC_OFF:REC_OFF + REC_LEN]
        if len(b) != REC_OFF + REC_LEN or rec[:9] != MAGIC:
            other[len(b)] += 1
            continue
        rows.append({'b': b, 'rec': rec, 'obs': f['observation_id'],
                     'when': parse_time(f['time']),
                     'tle': tles.get(str(f['observation_id']))})
    rows.sort(key=lambda r: (r['obs'], r['when']))
    return rows, other


def q(vals):
    v = sorted(vals)
    if not v:
        return None
    pick = lambda p: v[min(len(v) - 1, int(p * (len(v) - 1) + 0.5))]  # noqa
    return {'n': len(v), 'min': v[0], 'p05': pick(.05), 'med': pick(.5),
            'p95': pick(.95), 'max': v[-1]}


def u16(rec, off):
    return struct.unpack_from('<H', rec, off)[0]


def by_pass(rows):
    out = collections.defaultdict(list)
    for r in rows:
        out[r['obs']].append(r)
    return out


# ------------------------------------------------------------ checks

def structure(rows, other):
    hdr = collections.Counter(r['b'][:INFO_OFF].hex() for r in rows)
    prefix = [collections.Counter(r['b'][INFO_OFF + i] for r in rows)
              for i in range(PREFIX_LEN)]
    return {'beacons': len(rows), 'passes': len(by_pass(rows)),
            'non_beacon_lengths': dict(other.most_common()),
            'ax25_headers': dict(hdr.most_common(5)),
            'prefix_byte_values': [dict(c.most_common(6)) for c in prefix]}


def osticks(rows):
    """Ticks per second of reception time."""
    within = []
    for frames in by_pass(rows).values():
        for a, b in zip(frames, frames[1:]):
            dt = (b['when'] - a['when']).total_seconds()
            if dt >= 5:
                ta = struct.unpack_from('<I', a['rec'], 16)[0]
                tb = struct.unpack_from('<I', b['rec'], 16)[0]
                within.append((tb - ta) / dt)
    firsts = [fr[0] for fr in by_pass(rows).values()]
    firsts.sort(key=lambda r: r['when'])
    across = []
    for a, b in zip(firsts, firsts[1:]):
        dt = (b['when'] - a['when']).total_seconds()
        if dt < 600:          # two stations on the same pass
            continue
        ta = struct.unpack_from('<I', a['rec'], 16)[0]
        tb = struct.unpack_from('<I', b['rec'], 16)[0]
        across.append({'dt_s': dt, 'rate': (tb - ta) / dt})
    return {'within_pass_rate': q(within),
            'decreasing_within_pass': sum(1 for w in within if w < 0),
            'across_passes': across[:40]}


# Constant high bits seen on every recent frame (month 0xc_, day 0xe_,
# hour 0x4_/0x5_, minute 0x8_..0xd_). They are not BCD digits, so they are
# masked off before the BCD read. The 2019 frame (issue #22) has none set.
RTC_MASKS = (0xFF, 0x1F, 0x3F, 0x3F, 0x7F, 0x7F, 0xFF)


def bcd(x):
    hi, lo = x >> 4, x & 15
    return None if hi > 9 or lo > 9 else hi * 10 + lo


def rtc_time(rec):
    """RTC @9..15 as a datetime (BCD after RTC_MASKS), or None."""
    f = [bcd(x & m) for x, m in zip(rec[9:16], RTC_MASKS)]
    if None in f:
        return None
    yy, mo, dd, hh, mi, ss, th = f
    try:
        return datetime.datetime(2000 + yy, mo, dd, hh, mi, ss, th * 10000,
                                 tzinfo=datetime.timezone.utc)
    except ValueError:
        return None


def rtc(rows):
    """RTC must tick 1 s per s of reception time with a fixed offset."""
    good = [(r, rtc_time(r['rec'])) for r in rows]
    valid = [(r, t) for r, t in good if t is not None]
    flags = [collections.Counter(r['rec'][9 + i] & ~m & 0xFF for r in rows)
             for i, m in enumerate(RTC_MASKS)]
    offs = [((t - r['when']).total_seconds(), r) for r, t in valid]
    within = []
    for frames in by_pass(rows).values():
        pts = [(r['when'], rtc_time(r['rec'])) for r in frames]
        pts = [p for p in pts if p[1] is not None]
        for (wa, ta), (wb, tb) in zip(pts, pts[1:]):
            dt = (wb - wa).total_seconds()
            if dt >= 30:
                within.append((tb - ta).total_seconds() / dt)
    # rate across the whole sample: first vs last frame
    offs.sort(key=lambda o: o[1]['when'])
    span = None
    if len(offs) > 1:
        dt = (offs[-1][1]['when'] - offs[0][1]['when']).total_seconds()
        span = {'span_s': dt, 'offset_change_s': offs[-1][0] - offs[0][0],
                'rate_minus_1': (offs[-1][0] - offs[0][0]) / dt if dt else
                None}
    vt = [t for _r, t in valid]
    return {'n': len(rows), 'valid': len(valid),
            'flag_bits_per_byte': [dict(c) for c in flags],
            'rtc_minus_rx_s': q([o for o, _r in offs]),
            'within_pass_rate': q(within), 'whole_sample': span,
            'rtc_first': min(vt).isoformat() if vt else None,
            'rtc_last': max(vt).isoformat() if vt else None}


def ticks_vs_rtc(rows):
    """OSTicks per RTC second, same frame pairs."""
    pts = sorted(((rtc_time(r['rec']), struct.unpack_from('<I', r['rec'],
                                                          16)[0])
                  for r in rows if rtc_time(r['rec'])), key=lambda p: p[0])
    rates = []
    for (ta, ka), (tb, kb) in zip(pts, pts[1:]):
        dt = (tb - ta).total_seconds()
        if dt >= 600 and kb > ka:
            rates.append((kb - ka) / dt)
    return q(rates)

def adc(rows):
    out = {}
    for off, name, k, c in ADC:
        raw = [u16(r['rec'], off) for r in rows]
        top = collections.Counter(v >> 10 for v in raw)
        val = [v & 0x3FF for v in raw]
        ent = {'top6_bits': dict(top.most_common(4)), 'adc10': q(val),
               'adc10_1023_share': round(sum(v == 1023 for v in val)
                                         / max(1, len(val)), 3)}
        if k is not None:
            ent['eng'] = q([round(k * v + c, 3) for v in val])
        out[f'{off}:{name}'] = ent
    return out


def auc(pos, neg):
    if not pos or not neg:
        return None
    wins = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def shadow(rows):
    lit, dark = [], []
    for r in rows:
        if not r['tle']:
            continue
        s = shadow_for(r['tle'], r['when'])
        if s is None:
            continue
        (dark if s else lit).append(r)
    res = {'lit': len(lit), 'dark': len(dark), 'fields': {}}
    for off, name, _k, _c in ADC:
        a = [u16(r['rec'], off) & 0x3FF for r in lit]
        b = [u16(r['rec'], off) & 0x3FF for r in dark]
        res['fields'][f'{off}:{name}'] = {
            'auc_lit_gt_dark': None if auc(a, b) is None
            else round(auc(a, b), 3),
            'lit_med': statistics.median(a) if a else None,
            'dark_med': statistics.median(b) if b else None}
    # passes that cross the shadow edge: per frame state + panel currents
    edges = []
    for obs, frames in by_pass(rows).items():
        st = [shadow_for(r['tle'], r['when']) if r['tle'] else None
              for r in frames]
        if True in st and False in st:
            edges.append({'obs': obs, 'frames': [
                {'t': r['when'].strftime('%H:%M:%S'), 'shadow': s,
                 'cur_adc': [u16(r['rec'], o) & 0x3FF
                             for o in (40, 46, 52, 58, 62, 90)],
                 'pair_v_adc': [u16(r['rec'], o) & 0x3FF
                                for o in (44, 50, 56)]}
                for r, s in zip(frames, st)]})
    res['edge_passes'] = edges
    return res


def igrf_norm_nt(tle, when):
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
    x = r[0] * math.cos(g) + r[1] * math.sin(g)
    y = -r[0] * math.sin(g) + r[1] * math.cos(g)
    z = r[2]
    rad = math.sqrt(x * x + y * y + z * z)
    theta = math.degrees(math.acos(z / rad))
    phi = math.degrees(math.atan2(y, x))
    b = ppigrf.igrf_gc(rad, theta, phi, when.replace(tzinfo=None))
    return math.sqrt(sum(float(np.ravel(c)[0]) ** 2 for c in b))


def pearson(a, b):
    if len(a) < 3:
        return None
    ma, mb = statistics.fmean(a), statistics.fmean(b)
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    if sa == 0 or sb == 0:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


def mag(rows, off, fmt):
    """|v| of a 3-word block against IGRF |B|, pooled and within pass."""
    norms, model, cen_v, cen_m = [], [], [], []
    for frames in by_pass(rows).values():
        pv, pm = [], []
        for r in frames:
            if not r['tle']:
                continue
            v = struct.unpack_from('<3' + fmt, r['rec'], off)
            n = math.sqrt(sum(c * c for c in v))
            m = igrf_norm_nt(r['tle'], r['when'])
            if m is None or n == 0:
                continue
            pv.append(n)
            pm.append(m)
        norms += pv
        model += pm
        if len(pv) >= MIN_PASS_FRAMES:
            mv, mm = statistics.fmean(pv), statistics.fmean(pm)
            cen_v += [x - mv for x in pv]
            cen_m += [x - mm for x in pm]
    ratio = [n / m for n, m in zip(norms, model)]
    rq = q(ratio)
    return {'n': len(norms), 'ratio_counts_per_nt': rq,
            'ratio_spread_p95_over_p05': None if not rq
            else round(rq['p95'] / rq['p05'], 3),
            'pooled_r': pearson(norms, model),
            'within_pass_r': pearson(cen_v, cen_m),
            'within_pass_n': len(cen_v)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('frames')
    ap.add_argument('tles', nargs='?')
    ap.add_argument('--out', default='out/bisonsat/check.json')
    args = ap.parse_args()
    rows, other = load(args.frames, args.tles)
    res = {'structure': structure(rows, other), 'osticks': osticks(rows),
           'rtc': rtc(rows), 'ticks_per_rtc_s': ticks_vs_rtc(rows),
           'adc': adc(rows)}
    if args.tles:
        res['shadow'] = shadow(rows)
        res['mag'] = {f'{o}:{fmt}': mag(rows, o, fmt)
                      for o in (92, 100, 106) for fmt in ('h', 'H')}
    pathlib.Path(args.out).write_text(json.dumps(res, indent=1,
                                                 default=str))
    s = res['structure']
    print(f"beacons {s['beacons']} in {s['passes']} passes; "
          f"other lengths {s['non_beacon_lengths']}")
    print('osticks within-pass rate', res['osticks']['within_pass_rate'])
    r = res['rtc']
    print('rtc valid', r['valid'], '/', r['n'], 'within-pass rate',
          r['within_pass_rate'], 'rtc-rx', r['rtc_minus_rx_s'],
          'whole', r['whole_sample'])
    print('ticks per rtc s', res['ticks_per_rtc_s'])
    if args.tles:
        print('lit/dark', res['shadow']['lit'], res['shadow']['dark'])
        for k, v in res['shadow']['fields'].items():
            print(' ', k, v)
        for k, v in res['mag'].items():
            print(' mag', k, v['ratio_spread_p95_over_p05'],
                  v['pooled_r'], v['within_pass_r'])


if __name__ == '__main__':
    main()
