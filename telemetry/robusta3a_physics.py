#!/usr/bin/env python3
"""ROBUSTA-3A: physics checks on real type-5 beacons (no dashboard needed).

For reports/robusta3a.md. Every check uses only the frame, its SatNOGS demod
file time and the TLE SatNOGS stored with the observation:

  clock   block unix time (per subsystem) minus demod file time. A real
          onboard UTC clock sits a few seconds before reception.
  counter TTC words after param 0x62 against block time: a packet counter
          must rise monotonically at the beacon rate across passes and days.
  shadow  cylindrical Earth shadow (SGP4 + low-precision Sun) at block time,
          against the EPS 0x1b words (solar panels: zero in shadow), the
          ADCS 0x17 words (sun sensors: 0x8000 = no Sun) and the EPS 0x0c
          word sign (battery current: discharge in shadow).
  mag     norm of the ADCS 0x16 i16 triplet at 0.1 mGa against the IGRF norm
          at the SGP4 position (Pearson r and ratio).

Needs sgp4 + ppigrf (install both before running).

Usage: robusta3a_physics.py FRAMES.json... [--json out.json]
"""

import argparse
import datetime
import json
import pathlib
import statistics
import struct
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import robusta3a_check as rc  # noqa: E402

OBDH, ADCS, EPS, TTC, MCTL = 1, 2, 3, 4, 11
# item offsets inside each subsystem block (see the constant-byte map in
# reports/robusta3a.md): param id byte, value follows
SP_OFF = 9          # EPS 0x1b at item 8, six u16 BE from item 9
BMS_I_OFF = 4       # EPS 0x0c at item 3, i16 BE from item 4
SUN_OFF = 24        # ADCS 0x17 at item 23, six u16 BE from item 24
MAG_OFF = 17        # ADCS 0x16 at item 16, three i16 BE from item 17
TTC_CNT_OFF = 1     # TTC 0x62 at item 0, six u16 BE from item 1
MGA_TO_T = 1e-7
U16 = 1 << 16


def utc(t):
    return datetime.datetime.fromtimestamp(t, datetime.timezone.utc)


def beacons(paths):
    out, seen = [], set()
    for f in rc.load_frames(paths):
        b = f['b']
        if len(b) != rc.BEACON_LEN or b[rc.TYPE_OFF] != rc.BEACON_TYPE:
            continue
        if b in seen:          # same beacon heard by two stations
            continue
        seen.add(b)
        bl = rc.blocks(b)
        if not all(k in bl for k in (OBDH, ADCS, EPS, TTC, MCTL)):
            continue
        out.append(dict(f, bl=bl))
    return out


def words(items, off, n, fmt='H'):
    return struct.unpack('>' + fmt * n, items[off:off + 2 * n])


def clock(frames):
    res = {}
    for sid in (OBDH, ADCS, EPS, TTC, MCTL):
        d = [f['bl'][sid][1] - f['t'] for f in frames]
        res[rc.SUBSYS[sid]] = dict(n=len(d), min=min(d), max=max(d),
                                   median=statistics.median(d))
    return res


def counters(frames):
    rows = [(f['bl'][TTC][1], words(f['bl'][TTC][2], TTC_CNT_OFF, 6))
            for f in frames]
    rows.sort()
    tx = [(t, w[1]) for t, w in rows]
    # u16 counter: a step is forward when it is under half the range
    # (gaps between beacons here are days, the counter wraps in ~7 days)
    steps = [((b[1] - a[1]) % U16, b[0] - a[0]) for a, b in zip(tx, tx[1:])]
    mono = all(0 < dv < U16 // 2 for dv, _ in steps)
    rate = sum(dv for dv, _ in steps) / (tx[-1][0] - tx[0][0])
    rx = [w[0] for _, w in rows]
    return dict(n=len(rows), tx_monotonic_mod_u16=mono, tx_wraps=sum(b[1] < a[1] for a, b in zip(tx, tx[1:])), tx_rate_per_s=rate,
                tx_first=tx[0], tx_last=tx[-1],
                rx_monotonic=all(b >= a for a, b in zip(rx, rx[1:])),
                crc_fail=sorted({w[4] for _, w in rows}),
                format_fail=sorted({w[5] for _, w in rows}))


def shadow(frames):
    from jy1sat_check import shadow_for
    rows = []
    for f in frames:
        tle = (f['tle1'], f['tle2'])
        when = utc(f['bl'][EPS][1])
        sh = shadow_for(tle, when)
        sp = words(f['bl'][EPS][2], SP_OFF, 6)
        sun = words(f['bl'][ADCS][2], SUN_OFF, 6)
        bms_i = words(f['bl'][EPS][2], BMS_I_OFF, 1, 'h')[0]
        rows.append(dict(time=f['time'], shadow=sh, sp=sp, sun=sun,
                         bms_i=bms_i))
    def table(pred):
        t = {}
        for r in rows:
            k = (r['shadow'], pred(r))
            t[str(k)] = t.get(str(k), 0) + 1
        return t
    return dict(
        rows=rows,
        sp_all_zero_vs_shadow=table(lambda r: all(v == 0 for v in r['sp'])),
        sun_all_8000_vs_shadow=table(lambda r: all(v == 0x8000
                                                   for v in r['sun'])),
        bms_i_negative_vs_shadow=table(lambda r: r['bms_i'] < 0))


def mag(frames):
    from csc1_mag import igrf_norm_tesla, pearson
    meas, model = [], []
    for f in frames:
        x, y, z = words(f['bl'][ADCS][2], MAG_OFF, 3, 'h')
        m = igrf_norm_tesla((f['tle1'], f['tle2']), utc(f['bl'][ADCS][1]))
        if m is None:
            continue
        meas.append((x * x + y * y + z * z) ** 0.5 * 0.1 * MGA_TO_T)
        model.append(m)
    ratio = [a / b for a, b in zip(meas, model)]
    return dict(n=len(meas), pearson=pearson(meas, model),
                ratio_median=statistics.median(ratio),
                ratio_min=min(ratio), ratio_max=max(ratio),
                meas_T=[min(meas), max(meas)], igrf_T=[min(model), max(model)])


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames', nargs='+')
    ap.add_argument('--json')
    a = ap.parse_args()
    frames = beacons(a.frames)
    out = dict(beacons=len(frames), clock=clock(frames),
               counters=counters(frames))
    try:
        out['shadow'] = shadow(frames)
        out['mag'] = mag(frames)
    except ImportError as e:
        out['physics_skipped'] = str(e)
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(out, indent=1))
    brief = {k: v for k, v in out.items() if k != 'shadow'}
    if 'shadow' in out:
        brief['shadow'] = {k: v for k, v in out['shadow'].items()
                           if k != 'rows'}
    print(json.dumps(brief, indent=1, default=str))


if __name__ == '__main__':
    main()
