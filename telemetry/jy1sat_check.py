#!/usr/bin/env python3
"""Check the published JY1Sat RTT layout (telemetry/jy1sat_rtt.py) on real frames.

Input: out/jy1sat/frames.json from telemetry/jy1sat_sample.py, plus the
sampler's on-disk cache of Network API listings, which carries the
Space-Track TLE each observation was scheduled with (tle1/tle2).

Checks, each written to the summary JSON:
  1. header gate: sat id 3, extended header 0x10;
  2. independent decoder: gr-satellites RealTimeNayif1 (path given with
     --grsat, GPL file not vendored) gives the same integers, leaf by leaf;
  3. counters: sequence_number vs reception time, imtq_uptime vs time;
  4. data-valid flags vs the content of each subsystem's fields;
  5. eclipse: Earth-shadow from SGP4 + the observation's TLE + a
     low-precision Sun vector (cylindrical shadow), against in_eclipse_mode
     and against the solar-array currents/voltages;
  6. ranges per calendar year for the EPS channels.

Needs: sgp4, matplotlib (plots), construct (gr-satellites cross-check).

Usage:
  jy1sat_check.py --frames out/jy1sat/frames.json \\
      --cache ~/.cache/satdecode-jy1sat --grsat /path/to/funcube.py \\
      --out out/jy1sat/check.json --img reports/img
"""

import argparse
import collections
import datetime
import importlib.util
import json
import math
import pathlib
import re
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import jy1sat_rtt as rtt  # noqa: E402

EARTH_RADIUS_KM = 6378.137
SEQ_PERIOD_S = 120.0     # 24 frames x 5 s per sequence-number step (seen)
UPTIME_TICK_S = 5.0      # sheet: imtq_uptime counts 5 s periods
EPS_FIELDS = ('photo_voltage_1', 'photo_voltage_2', 'photo_voltage_3',
              'battery_voltage', 'photo_current_1', 'photo_current_2',
              'photo_current_3', 'total_photo_current',
              'total_system_current', 'battery_temp', 'reboot_count')
SUBSYSTEM_FIELDS = {
    'data_valid_eps': [n for n, _ in rtt.FIELDS[:18]],
    'data_valid_imtq': [n for n, _ in rtt.FIELDS[18:22]],
    'data_valid_asib': [n for n, _ in rtt.FIELDS[22:31]],
    'data_valid_rf': [n for n, _ in rtt.FIELDS[31:37]],
    'data_valid_pa': [n for n, _ in rtt.FIELDS[37:41]],
}


def parse_time(text):
    return datetime.datetime.fromisoformat(text.replace('Z', '+00:00'))


# ------------------------------------------------------------ geometry

def sun_unit_vector(when):
    """Unit Sun vector, equatorial of date (USNO low-precision, ~0.01 deg)."""
    jd = when.timestamp() / 86400.0 + 2440587.5
    d = jd - 2451545.0
    g = math.radians((357.529 + 0.98560028 * d) % 360)
    q = (280.459 + 0.98564736 * d) % 360
    lam = math.radians(q + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g))
    eps = math.radians(23.439 - 0.00000036 * d)
    return (math.cos(lam), math.cos(eps) * math.sin(lam),
            math.sin(eps) * math.sin(lam))


def in_shadow(r_km, sun):
    """Cylindrical Earth-shadow test. TEME vs of-date frame error is
    far below the shadow-edge resolution a 5 s frame gives."""
    dot = sum(a * b for a, b in zip(r_km, sun))
    if dot >= 0:
        return False
    perp2 = sum(a * a for a in r_km) - dot * dot
    return perp2 < EARTH_RADIUS_KM ** 2


def shadow_for(tle, when):
    from sgp4.api import Satrec, jday  # imported here: optional dep
    sat = Satrec.twoline2rv(tle[0], tle[1])
    jd, fr = jday(when.year, when.month, when.day, when.hour, when.minute,
                  when.second + when.microsecond / 1e6)
    err, r, _ = sat.sgp4(jd, fr)
    if err:
        return None
    return in_shadow(r, sun_unit_vector(when))


def tles_from_cache(root):
    """observation id -> (tle1, tle2) from cached Network API listings."""
    out = {}
    for path in pathlib.Path(root).expanduser().glob('*/*'):
        if path.suffix or path.stat().st_size < 200:
            continue
        head = path.read_bytes()[:12]
        if not head.startswith(b'{"results"'):
            continue
        for obs in json.loads(path.read_bytes())['results']:
            if obs.get('tle1') and obs.get('tle2'):
                out[obs['id']] = (obs['tle1'], obs['tle2'])
    return out


# ------------------------------------------------------------ checks

def grsat_leaves(container):
    """Leaf values of a construct Container in field order."""
    for key, val in container.items():
        if key.startswith('_'):
            continue
        if hasattr(val, 'items'):
            yield from grsat_leaves(val)
        elif isinstance(val, list):
            yield from val
        else:
            yield val


# gr-satellites ASIB adapters return raw*4 and raw*6 for the two bus
# voltages (the JY1Sat sheet says divide by 4 and 6); compare raw to raw.
GRSAT_INT_SCALE = {'bus_3v3_voltage': 4, 'bus_5v_voltage': 6}


def crosscheck_grsat(path, rows):
    spec = importlib.util.spec_from_file_location('grsat_funcube', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    names = [n for n, _ in rtt.FIELDS]
    compared = mismatched = calibrated = 0
    examples = []
    for row in rows:
        block = bytes.fromhex(row['hex'])[2:56]
        leaves = list(grsat_leaves(mod.RealTimeNayif1.parse(block)))
        if len(leaves) != len(names):
            raise ValueError(f'{len(leaves)} gr-satellites leaves')
        for name, theirs in zip(names, leaves):
            if isinstance(theirs, float):
                calibrated += 1   # gr-satellites applied a calibration
                continue
            compared += 1
            if int(theirs) != row['rtt'][name] * \
                    GRSAT_INT_SCALE.get(name, 1):
                mismatched += 1
                if len(examples) < 5:
                    examples.append((row['observation_id'], name,
                                     int(theirs), row['rtt'][name]))
    return {'frames': len(rows), 'integer_fields_compared': compared,
            'mismatches': mismatched, 'calibrated_fields_skipped':
            calibrated, 'examples': examples}


def counter_check(rows, field, period_s, need_valid=None):
    """Per observation: does field advance by dt/period between frames?"""
    by_obs = collections.defaultdict(list)
    for row in rows:
        if need_valid and not row['rtt'][need_valid]:
            continue
        by_obs[row['observation_id']].append(row)
    steps = good = 0
    residuals = []
    for obs_rows in by_obs.values():
        obs_rows.sort(key=lambda r: r['t'])
        first = obs_rows[0]
        for row in obs_rows[1:]:
            dt = (row['t'] - first['t']).total_seconds()
            dv = row['rtt'][field] - first['rtt'][field]
            expect = dt / period_s
            steps += 1
            residuals.append(dv - expect)
            # within one step of expectation (frame timestamps are
            # file-write times, a few seconds after the frame)
            if abs(dv - expect) <= 1.0:
                good += 1
    return {'observations': len(by_obs), 'pairs': steps, 'within_1': good,
            'median_residual': statistics.median(residuals)
            if residuals else None}


def counter_across_observations(rows, field, period_s):
    """Steps counted vs steps expected from wall time, first to last frame.
    Lists decreases (two stations decoding one frame boundary can differ by
    one step, so a drop of 1 is not counted) and stalls: gaps between
    consecutive frames over STALL_MIN_GAP_S where the counter advanced less
    than half the expected steps."""
    rows = sorted(rows, key=lambda r: r['t'])
    first, last = rows[0], rows[-1]
    expect = (last['t'] - first['t']).total_seconds() / period_s
    got = last['rtt'][field] - first['rtt'][field]
    drops, stalls = [], []
    for a, b in zip(rows, rows[1:]):
        step = b['rtt'][field] - a['rtt'][field]
        gap = (b['t'] - a['t']).total_seconds()
        if step < -1:
            drops.append([a['t'].isoformat(), a['rtt'][field],
                          b['rtt'][field]])
        if gap > STALL_MIN_GAP_S and step < 0.5 * gap / period_s:
            stalls.append({'from': a['t'].isoformat(),
                           'to': b['t'].isoformat(),
                           'steps_expected': round(gap / period_s),
                           'steps_counted': step})
    return {'span_days': round(expect * period_s / 86400, 2),
            'steps_expected': round(expect, 1), 'steps_counted': got,
            'ratio': round(got / expect, 5) if expect else None,
            'decreases': drops, 'stalls': stalls}


STALL_MIN_GAP_S = 3600


def valid_flag_check(rows):
    out = {}
    for flag, fields in SUBSYSTEM_FIELDS.items():
        res = {}
        for state in (0, 1):
            sel = [r for r in rows if r['rtt'][flag] == state]
            distinct = {tuple(r['rtt'][f] for f in fields) for r in sel}
            allzero = sum(all(r['rtt'][f] == 0 for f in fields) for r in sel)
            res[str(state)] = {'frames': len(sel),
                               'distinct_tuples': len(distinct),
                               'all_zero_frames': allzero}
        out[flag] = res
    return out


def eclipse_check(rows):
    have = [r for r in rows if r['shadow'] is not None]
    table = collections.Counter((r['shadow'], r['rtt']['in_eclipse_mode'])
                                for r in have)
    eps = [r for r in have if r['rtt']['data_valid_eps']]
    asib = [r for r in have if r['rtt']['data_valid_asib']]
    return {'frames_with_tle': len(have),
            'shadow_vs_flag': {f'shadow={k[0]} flag={k[1]}': v
                               for k, v in sorted(table.items())},
            'eps_valid_frames': len(eps),
            'eps_by_shadow': split_by_shadow(eps, EPS_SPLIT),
            'asib_valid_frames': len(asib),
            'asib_by_shadow': split_by_shadow(asib, ASIB_SPLIT)}


EPS_SPLIT = ('total_photo_current', 'photo_current_1', 'photo_current_2',
             'photo_current_3', 'photo_voltage_1', 'photo_voltage_2',
             'photo_voltage_3', 'battery_voltage', 'total_system_current')
ASIB_SPLIT = ('sun_sensor_x_plus', 'sun_sensor_x_minus', 'sun_sensor_y_plus',
              'sun_sensor_y_minus', 'sun_sensor_z_plus', 'sun_sensor_z_minus',
              'bus_3v3_voltage', 'bus_5v_voltage')


def split_by_shadow(rows, names):
    """Per field: sunlit vs shadow medians and the tails that matter."""
    split = {}
    for name in names:
        sun = [r['rtt'][name] for r in rows if not r['shadow']]
        dark = [r['rtt'][name] for r in rows if r['shadow']]
        split[name] = {
            'sunlit_n': len(sun), 'shadow_n': len(dark),
            'sunlit_median': statistics.median(sun) if sun else None,
            'shadow_median': statistics.median(dark) if dark else None,
            'sunlit_p10': quantile(sun, 0.1), 'sunlit_p90':
            quantile(sun, 0.9), 'shadow_p10': quantile(dark, 0.1),
            'shadow_p90': quantile(dark, 0.9)}
    return split


def quantile(vals, q):
    if not vals:
        return None
    s = sorted(vals)
    return s[min(len(s) - 1, int(q * len(s)))]


def ranges_by_year(rows):
    out = {}
    for year in sorted({r['t'].year for r in rows}):
        sel = [r for r in rows if r['t'].year == year]
        valid = [r for r in sel if r['rtt']['data_valid_eps']]
        entry = {'frames': len(sel), 'eps_valid': len(valid)}
        for name in EPS_FIELDS:
            vals = [r['rtt'][name] for r in valid]
            if vals:
                entry[name] = [min(vals), statistics.median(vals), max(vals)]
        out[str(year)] = entry
    return out


# ------------------------------------------------------------ plots

def plots(rows, img):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    img.mkdir(parents=True, exist_ok=True)
    # sequence number over the mission
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.plot([r['t'] for r in rows], [r['rtt']['sequence_number']
            for r in rows], '.', ms=2)
    ax.set_ylabel('sequence_number (raw)')
    ax.set_title('JY1Sat sequence_number vs reception time')
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(img / 'jy1sat-seq.png', dpi=110)
    plt.close(fig)
    # brightest sun sensor per ASIB-valid frame vs SGP4 shadow. No pass in
    # the sample crosses the shadow edge, so this compares passes, not a
    # transition. (EPS is never valid in sunlight in the 2026 sample, so the
    # photo currents cannot be used for this.)
    asib = [r for r in rows if r['rtt']['data_valid_asib']
            and r['shadow'] is not None]
    if not asib:
        return []
    fig, ax = plt.subplots(figsize=(8, 3.2))
    for shade, colour in ((False, 'tab:orange'), (True, 'tab:blue')):
        pick = [r for r in asib if r['shadow'] == shade]
        ax.plot([r['t'] for r in pick],
                [max(r['rtt'][n] for n in ASIB_SPLIT[:6]) for r in pick],
                '.', ms=3, color=colour,
                label=f'{"Earth shadow" if shade else "sunlit"} (SGP4), '
                      f'{len(pick)} frames')
    ax.set_ylabel('brightest sun_sensor_* (raw)')
    ax.set_title('JY1Sat sun sensors vs computed Earth shadow')
    ax.legend(fontsize=7)
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(img / 'jy1sat-eclipse.png', dpi=110)
    plt.close(fig)
    return sorted({r['observation_id'] for r in asib})


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--frames', nargs='+', default=['out/jy1sat/frames.json'])
    ap.add_argument('--cache', default='~/.cache/satdecode-jy1sat')
    ap.add_argument('--grsat', default=None)
    ap.add_argument('--out', default='out/jy1sat/check.json')
    ap.add_argument('--img', default='reports/img')
    args = ap.parse_args()

    doc = {'frames': [f for path in args.frames for f in
                      json.loads(pathlib.Path(path).read_text())['frames']]}
    tles = tles_from_cache(args.cache)
    gate = collections.Counter()
    rows, seen = [], set()
    for f in doc['frames']:
        if not f['hex']:
            gate['empty'] += 1
            continue
        key = (f['observation_id'], f['url'])
        if key in seen:
            continue
        seen.add(key)
        try:
            dec = rtt.decode(bytes.fromhex(f['hex']))
        except rtt.FrameError as err:
            gate[re.sub(r'\d+ bytes', 'N bytes', str(err))] += 1
            continue
        gate['ok'] += 1
        t = parse_time(f['time'])
        tle = tles.get(f['observation_id']) or (
            tuple(f['tle']) if all(f.get('tle') or [None]) else None)
        rows.append({'observation_id': f['observation_id'], 'url': f['url'],
                     'hex': f['hex'], 't': t, 'rtt': dec,
                     'shadow': shadow_for(tle, t) if tle else None})
    summary = {
        'frames_in': len(doc['frames']), 'gate': dict(gate),
        'observations': len({r['observation_id'] for r in rows}),
        'first': min(r['t'] for r in rows).isoformat(),
        'last': max(r['t'] for r in rows).isoformat(),
        'observations_with_tle': len({r['observation_id'] for r in rows
                                      if r['shadow'] is not None}),
        'sequence_number': counter_check(rows, 'sequence_number',
                                         SEQ_PERIOD_S),
        'sequence_across_observations': counter_across_observations(
            rows, 'sequence_number', SEQ_PERIOD_S),
        'imtq_uptime_across_observations': counter_across_observations(
            [r for r in rows if r['rtt']['data_valid_imtq']], 'imtq_uptime',
            UPTIME_TICK_S),
        'imtq_uptime': counter_check(rows, 'imtq_uptime', UPTIME_TICK_S,
                                     need_valid='data_valid_imtq'),
        'valid_flags': valid_flag_check(rows),
        'eclipse': eclipse_check(rows),
        'ranges_by_year': ranges_by_year(rows),
    }
    if args.grsat:
        summary['grsat_crosscheck'] = crosscheck_grsat(args.grsat, rows)
    summary['eclipse_plot_obs'] = plots(rows, pathlib.Path(args.img))
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=1, default=str))
    print(json.dumps(summary, indent=1, default=str))


if __name__ == '__main__':
    main()
