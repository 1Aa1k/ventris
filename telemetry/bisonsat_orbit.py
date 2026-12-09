#!/usr/bin/env python3
"""BISONSAT EPS words against orbit phase (time since the last shadow edge).

For reports/bisonsat.md. A sunlit/shadow split (bisonsat_check.py shadow)
cannot tell a temperature from anything else that changes with the Sun,
and a temperature lags the Sun. This walks SGP4 back from each beacon in
STEP_S steps to the last shadow entry or exit and reports, per EPS word:

  * shadow frames: Spearman rho of the 10-bit ADC value against time
    since shadow entry;
  * sunlit frames: the same against time since shadow exit;
  * the six panel currents and three pair voltages: share of shadow
    frames more than EDGE_S from an edge with all of them at 1023, and
    share of sunlit frames more than EDGE_S from an edge with any below;
  * battery voltages (@70, @78) through the published equations: per-
    frame difference and range.

Usage:
  python3 telemetry/bisonsat_orbit.py \\
      out/bisonsat/frames_full.json out/bisonsat/tles_full.json \\
      --out out/bisonsat/orbit.json
"""

import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from jy1sat_check import shadow_for  # noqa: E402
from bisonsat_check import ADC, load, q, u16  # noqa: E402

import datetime

STEP_S = 20
MAX_BACK_S = 6000          # one orbit is ~94 min
EDGE_S = 90                # penumbra + beacon spacing slack
CURRENTS = (40, 46, 52, 58, 62, 90)
PAIR_V = (44, 50, 56)
BAT_V = {70: (-0.013973418, 10.53968), 78: (-0.013623206, 10.49099522)}


def to_edge(tle, when, sign):
    """Seconds to the nearest change of shadow state, back (-1) or
    forward (+1), or None."""
    now = shadow_for(tle, when)
    for k in range(1, MAX_BACK_S // STEP_S + 1):
        s = shadow_for(tle, when + sign * datetime.timedelta(
            seconds=k * STEP_S))
        if s is None:
            return None
        if s != now:
            return (k - 0.5) * STEP_S
    return None


def since_edge(tle, when):
    """(in_shadow, seconds since the last edge, seconds to the next)."""
    now = shadow_for(tle, when)
    if now is None:
        return None
    return now, to_edge(tle, when, -1), to_edge(tle, when, 1)


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2
        i = j + 1
    return r


def spearman(a, b):
    if len(a) < 5:
        return None
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = (sum((x - ma) ** 2 for x in ra) *
           sum((y - mb) ** 2 for y in rb)) ** 0.5
    return None if den == 0 else round(num / den, 3)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames')
    ap.add_argument('tles')
    ap.add_argument('--out', default='out/bisonsat/orbit.json')
    args = ap.parse_args()
    rows, _ = load(args.frames, args.tles)
    lit, dark = [], []
    for r in rows:
        if not r['tle']:
            continue
        e = since_edge(r['tle'], r['when'])
        if not e or e[1] is None:
            continue
        r['dt'] = e[1]
        r['dt_next'] = e[2] if e[2] is not None else MAX_BACK_S
        (dark if e[0] else lit).append(r)
    res = {'lit': len(lit), 'dark': len(dark), 'rho_vs_time_since_edge': {}}
    for off, name, _k, _c in ADC:
        res['rho_vs_time_since_edge'][f'{off}:{name}'] = {
            'shadow': spearman([u16(r['rec'], off) & 0x3FF for r in dark],
                               [r['dt'] for r in dark]),
            'sunlit': spearman([u16(r['rec'], off) & 0x3FF for r in lit],
                               [r['dt'] for r in lit])}
    far_dark = [r for r in dark if min(r['dt'], r['dt_next']) > EDGE_S]
    far_lit = [r for r in lit if min(r['dt'], r['dt_next']) > EDGE_S]
    words = CURRENTS + PAIR_V

    def all_sat(r, offs):
        return all(u16(r['rec'], o) & 0x3FF == 1023 for o in offs)
    res['panels'] = {
        'shadow_far_n': len(far_dark), 'sunlit_far_n': len(far_lit),
        'shadow_all_1023': sum(all_sat(r, words) for r in far_dark),
        'sunlit_any_below': sum(not all_sat(r, words) for r in far_lit),
        'sunlit_any_current_below': sum(not all_sat(r, CURRENTS)
                                        for r in far_lit),
        'per_word_sunlit_below': {o: sum(u16(r['rec'], o) & 0x3FF < 1023
                                         for r in far_lit) for o in words},
        'shadow_exceptions': [
            {'obs': r['obs'], 't': r['when'].isoformat(), 'dt': r['dt'],
             'dt_next': r['dt_next'],
             'adc': [u16(r['rec'], o) & 0x3FF for o in words]}
            for r in far_dark if not all_sat(r, words)][:20]}
    volts = {o: [k * (u16(r['rec'], o) & 0x3FF) + c for r in rows]
             for o, (k, c) in BAT_V.items()}
    res['battery_v'] = {
        'bat1_70': q([round(v, 3) for v in volts[70]]),
        'bat0_78': q([round(v, 3) for v in volts[78]]),
        'diff_70_minus_78': q([round(a - b, 3)
                               for a, b in zip(volts[70], volts[78])]),
        'shadow_med_70': q([round(BAT_V[70][0] * (u16(r['rec'], 70) & 0x3FF)
                                  + BAT_V[70][1], 3) for r in dark]),
        'sunlit_med_70': q([round(BAT_V[70][0] * (u16(r['rec'], 70) & 0x3FF)
                                  + BAT_V[70][1], 3) for r in lit])}
    res['battery_temp_adc_68_minus_76'] = q(
        [(u16(r['rec'], 68) & 0x3FF) - (u16(r['rec'], 76) & 0x3FF)
         for r in rows])
    pathlib.Path(args.out).write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1)[:4000])


if __name__ == '__main__':
    main()
