#!/usr/bin/env python3
"""FUNcube-1 ageing analysis over the decoded stratified sample.

Input: out/ageing/decoded.json (ageing_decode.py). Output: charts in
reports/img/ and a machine-readable summary reports/funcube1-ageing.json
that the write-up quotes.

Method (all choices recorded here so the write-up can cite them):
  * Sunlit vs eclipse: a frame is 'eclipse' when total_photo_current (raw
    count) is <= ECLIPSE_MAX_PHOTO, else 'sunlit'. The threshold is read
    off the histogram of the sample (see summary 'photo_current_hist').
  * Per channel and state: monthly median and inter-quartile range.
  * Trend: OLS on monthly medians, y = a + b*years + c*sin(2 pi t) +
    d*cos(2 pi t); the annual terms soak up season. 95% CI on b from a
    whole-year block bootstrap (resample calendar years of monthly medians,
    BOOT reps, fixed seed), because neighbouring months are correlated and a
    plain OLS standard error would be too narrow. A trend is 'resolved'
    only when the CI excludes 0 and there are >= MIN_MONTHS months over
    >= MIN_YEARS distinct years.
  * Step changes: for each channel/state, the split month that best divides
    the monthly medians into two flat segments (>= 6 months each); reported
    when |delta| > STEP_SIGMAS x pooled MAD-sigma of the two segments.
"""

import json
import math
import pathlib
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import funcube1_units as units  # noqa: E402

ECLIPSE_MAX_PHOTO = 10
BOOT = 2000
SEED = 39444
MIN_MONTHS = 24
MIN_YEARS = 3
STEP_MIN_SEG = 6
STEP_SIGMAS = 4.0

# (field, label). '_conv' fields carry the cited gr-satellites conversion.
CHANNELS = {
    'Battery and power': [
        ('battery_voltage', 'Battery voltage'),
        ('total_system_current', 'Total system current'),
        ('battery_temp', 'Battery temperature'),
    ],
    'Solar panels': [
        ('total_photo_current', 'Total photo current'),
        ('photo_voltage_1', 'Photo voltage 1'),
        ('photo_voltage_2', 'Photo voltage 2'),
        ('photo_voltage_3', 'Photo voltage 3'),
    ],
    'Panel temperatures': [
        ('solar_panel_temp_x_plus_conv', 'Panel temp X+'),
        ('solar_panel_temp_x_minus_conv', 'Panel temp X-'),
        ('solar_panel_temp_y_plus_conv', 'Panel temp Y+'),
        ('solar_panel_temp_y_minus_conv', 'Panel temp Y-'),
    ],
    'Internal temperatures': [
        ('boost_converter_temp_1', 'Boost converter temp 1'),
        ('boost_converter_temp_2', 'Boost converter temp 2'),
        ('boost_converter_temp_3', 'Boost converter temp 3'),
        ('rf_temperature_conv', 'RF board temperature'),
        ('pa_board_temperature', 'PA board temperature'),
    ],
    'Transmitter': [
        ('pa_forward_power_conv', 'PA forward power'),
        ('pa_board_current_conv', 'PA board current'),
        ('bus_3v3_voltage_conv', '3.3 V bus voltage'),
        ('bus_5v_voltage_conv', '5 V bus voltage'),
    ],
}
# Station 1763 (M2Mstation): all 11 of its sampled frames carry reboot_count
# exactly 144 below the value every other station decoded in the same month,
# and battery_voltage ~13650 where the others read ~7744. Its frames pass the
# ksy but are not consistent with the satellite; excluded, and counted.
EXCLUDE_STATIONS = {1763: 'reboot_count -144 vs all other stations same month'}
COLORS = {'sunlit': '#257de0', 'eclipse': '#f47230'}  # dataviz slots 1, 2
TEXT2 = '#666666'
# Operating-mode events, each from an AMSAT-UK post (cited in the write-up).
EVENTS = [(2021 + (258 - 0.5) / 365, 'full sun'),   # 2021-09-15
          (2021 + (322 - 0.5) / 365, 'safe mode'),  # 2021-11-18
          (2022 + (164 - 0.5) / 365, ''),           # 2022-06-13 schedule
          (2023 + (347 - 0.5) / 365, 'transponder')]  # 2023-12-13


def unit_of(field):
    base = field[:-5] if field.endswith('_conv') else field
    if field.endswith('_conv'):
        return units.describe(base)['unit']
    return 'raw count'


def month_key(t):
    return t[:7]


def month_float(key):
    y, m = map(int, key.split('-'))
    return y + (m - 0.5) / 12


def load(path):
    doc = json.loads(pathlib.Path(path).read_text())
    rows = [r for r in doc['rows'] if r.get('total_photo_current') is not None
            and r['station_id'] not in EXCLUDE_STATIONS]
    doc['counts']['excluded_station'] = len(doc['rows']) - len(rows)
    for r in rows:
        r['state'] = ('eclipse' if r['total_photo_current'] <= ECLIPSE_MAX_PHOTO
                      else 'sunlit')
    return doc, rows


def monthly(rows, field, state):
    by = {}
    for r in rows:
        if r['state'] == state and isinstance(r.get(field), (int, float)) \
                and not isinstance(r.get(field), bool):
            by.setdefault(month_key(r['time']), []).append(float(r[field]))
    out = []
    for k in sorted(by):
        v = np.array(by[k])
        out.append((k, float(np.median(v)), float(np.percentile(v, 25)),
                    float(np.percentile(v, 75)), len(v)))
    return out


def design(t):
    return np.column_stack([np.ones_like(t), t - 2020.0,
                            np.sin(2 * np.pi * t), np.cos(2 * np.pi * t)])


def trend(series):
    """(slope per year, lo, hi, n_months, n_years, resolved) or None."""
    if len(series) < 6:
        return None
    t = np.array([month_float(k) for k, *_ in series])
    y = np.array([s[1] for s in series])
    years = np.floor(t).astype(int)
    uniq = np.unique(years)
    slope = np.linalg.lstsq(design(t), y, rcond=None)[0][1]
    rng = np.random.default_rng(SEED)
    boots = []
    for _ in range(BOOT):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        idx = np.concatenate([np.flatnonzero(years == yv) for yv in pick])
        if len(np.unique(np.floor(t[idx]))) < 2:
            continue
        coef = np.linalg.lstsq(design(t[idx]), y[idx], rcond=None)[0]
        boots.append(coef[1])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    ok = (len(series) >= MIN_MONTHS and len(uniq) >= MIN_YEARS
          and (lo > 0 or hi < 0))
    return {'slope_per_year': float(slope), 'ci95': [float(lo), float(hi)],
            'n_months': len(series), 'n_years': int(len(uniq)),
            'span': [series[0][0], series[-1][0]], 'resolved': bool(ok)}


def mad_sigma(v):
    return 1.4826 * float(np.median(np.abs(v - np.median(v))))


def step(series):
    if len(series) < 2 * STEP_MIN_SEG:
        return None
    y = np.array([s[1] for s in series])
    best = None
    for i in range(STEP_MIN_SEG, len(y) - STEP_MIN_SEG + 1):
        a, b = y[:i], y[i:]
        cost = np.sum(np.abs(a - np.median(a))) + np.sum(np.abs(b - np.median(b)))
        if best is None or cost < best[0]:
            best = (cost, i)
    i = best[1]
    a, b = y[:i], y[i:]
    delta = float(np.median(b) - np.median(a))
    sig = math.sqrt((mad_sigma(a) ** 2 + mad_sigma(b) ** 2) / 2)
    if sig == 0:  # quantised flat series: a step test has no scale
        return {'at_month': series[i][0], 'delta': float(np.median(b) - np.median(a)),
                'delta_over_sigma': None, 'flagged': False}
    return {'at_month': series[i][0], 'delta': delta,
            'delta_over_sigma': delta / sig,
            'flagged': bool(abs(delta) > STEP_SIGMAS * sig)}


def plot_group(rows, title, chans, path, summary):
    n = len(chans)
    fig, axes = plt.subplots(n, 1, figsize=(9, 2.3 * n), sharex=True)
    axes = np.atleast_1d(axes)
    for ax, (field, label) in zip(axes, chans):
        for state in ('sunlit', 'eclipse'):
            ser = monthly(rows, field, state)
            if not ser:
                continue
            t = [month_float(s[0]) for s in ser]
            ax.fill_between(t, [s[2] for s in ser], [s[3] for s in ser],
                            color=COLORS[state], alpha=0.18, linewidth=0,
                            step='mid')
            ax.plot(t, [s[1] for s in ser], 'o-', color=COLORS[state],
                    linewidth=1.5, markersize=3.5, label=state)
            tr = summary['channels'].get(field, {}).get(state, {}).get('trend')
            if tr and tr['resolved']:
                tt = np.linspace(t[0], t[-1], 50)
                mid = np.median([s[1] for s in ser]) + tr['slope_per_year'] * (
                    tt - np.median(t))
                ax.plot(tt, mid, '--', color=COLORS[state], linewidth=1)
        for x, _ in EVENTS:
            ax.axvline(x, color='#999999', linewidth=0.8, linestyle=':')
        ax.set_title(f'{label} ({unit_of(field)})', fontsize=9, loc='left',
                     color='#191919')
        ax.grid(axis='y', color='#e5e5e5', linewidth=0.6)
        for side in ('top', 'right'):
            ax.spines[side].set_visible(False)
        ax.tick_params(labelsize=8, colors=TEXT2)
    axes[0].legend(fontsize=8, frameon=False, loc='upper right', ncol=2)
    for x, name in EVENTS:
        if name:
            axes[0].annotate(name, (x, 1.0), xycoords=('data', 'axes fraction'),
                             fontsize=7, color=TEXT2, rotation=90, va='top',
                             ha='right')
    fig.suptitle(f'FUNcube-1 {title}: monthly median (line) and IQR (band)',
                 fontsize=10, x=0.01, ha='left')
    fig.text(0.01, 0.003, 'Data: SatNOGS Network observations (CC BY-SA 4.0), '
             'decoded with ksy/funcube1.ksy. Dashed: resolved trend. Dotted: AMSAT-UK mode events.',
             fontsize=7, color=TEXT2)
    fig.tight_layout(rect=(0, 0.015, 1, 0.97))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def plot_coverage(doc, rows, path):
    months = sorted({month_key(r['time']) for r in rows})
    t = [month_float(k) for k in months]
    fig, axes = plt.subplots(3, 1, figsize=(9, 6), sharex=True)
    for state in ('sunlit', 'eclipse'):
        cnt = [sum(1 for r in rows if month_key(r['time']) == k
                   and r['state'] == state) for k in months]
        axes[0].bar(t, cnt, width=1 / 14, color=COLORS[state], label=state,
                    bottom=None if state == 'sunlit' else
                    [sum(1 for r in rows if month_key(r['time']) == k
                         and r['state'] == 'sunlit') for k in months])
    axes[0].set_title('Decoded frames per month', fontsize=9, loc='left')
    axes[0].legend(fontsize=8, frameon=False, ncol=2)
    for ax, field, label in ((axes[1], 'in_eclipse_mode', 'in_eclipse_mode flag'),
                             (axes[2], 'in_safe_mode', 'in_safe_mode flag')):
        frac = []
        for k in months:
            v = [bool(r.get(field)) for r in rows if month_key(r['time']) == k
                 and field in r]
            frac.append(np.mean(v) if v else np.nan)
        ax.plot(t, frac, 'o-', color='#257de0', markersize=3.5, linewidth=1.5)
        ax.set_ylim(-0.05, 1.05)
        ax.set_title(f'Share of frames with {label} set', fontsize=9, loc='left')
    for ax in axes:
        for x, _ in EVENTS:
            ax.axvline(x, color='#999999', linewidth=0.8, linestyle=':')
        ax.grid(axis='y', color='#e5e5e5', linewidth=0.6)
        for side in ('top', 'right'):
            ax.spines[side].set_visible(False)
        ax.tick_params(labelsize=8, colors=TEXT2)
    fig.suptitle('FUNcube-1 sample coverage and mode flags', fontsize=10,
                 x=0.01, ha='left')
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else 'out/ageing/decoded.json'
    img = pathlib.Path('reports/img')
    img.mkdir(parents=True, exist_ok=True)
    doc, rows = load(src)
    photo = np.array([r['total_photo_current'] for r in rows])
    hist, edges = np.histogram(photo, bins=[0, 1, 5, 10, 20, 50, 100, 200,
                                            400, 800, 1600, 65536])
    summary = {
        'counts': doc['counts'], 'n_rows': len(rows),
        'n_observations': len({r['observation_id'] for r in rows}),
        'n_stations': len({r['station_id'] for r in rows}),
        'first': min(r['time'] for r in rows),
        'last': max(r['time'] for r in rows),
        'months_with_data': sorted({month_key(r['time']) for r in rows}),
        'eclipse_max_photo': ECLIPSE_MAX_PHOTO,
        'photo_current_hist': {f'{int(a)}-{int(b)}': int(h)
                               for a, b, h in zip(edges, edges[1:], hist)},
        'state_counts': {s: sum(1 for r in rows if r['state'] == s)
                         for s in ('sunlit', 'eclipse')},
        'reboot_count': [(r['time'], r['reboot_count']) for r in
                         sorted(rows, key=lambda r: r['time'])
                         if 'reboot_count' in r],
        'channels': {},
    }
    for group, chans in CHANNELS.items():
        for field, label in chans:
            entry = {'label': label, 'unit': unit_of(field)}
            for state in ('sunlit', 'eclipse'):
                ser = monthly(rows, field, state)
                entry[state] = {'n_frames': sum(s[4] for s in ser),
                                'trend': trend(ser), 'step': step(ser),
                                'first_median': ser[0] if ser else None,
                                'last_median': ser[-1] if ser else None}
            summary['channels'][field] = entry
    for group, chans in CHANNELS.items():
        slug = group.lower().replace(' ', '-')
        plot_group(rows, group, chans, img / f'funcube1-{slug}.png', summary)
    plot_coverage(doc, rows, img / 'funcube1-coverage.png')
    pathlib.Path('reports/funcube1-ageing.json').write_text(
        json.dumps(summary, indent=1))
    print(json.dumps({k: summary[k] for k in ('counts', 'n_rows', 'first',
                                              'last', 'state_counts',
                                              'photo_current_hist')}, indent=1))


if __name__ == '__main__':
    main()
