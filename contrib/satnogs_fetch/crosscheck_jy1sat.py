#!/usr/bin/env python3
"""Build tests/fixtures/jy1sat_frames.json from sampled real JY1Sat frames.

Frames: out/jy1sat/frames.json (telemetry/jy1sat_sample.py, SatNOGS
Network, CC BY-SA 4.0). A spread of frames is picked: every calendar year
in the sample, both states of data_valid_eps, _asib and _imtq, each
in_eclipse_mode state seen,
and one whole consecutive run from one observation (for the counter test).

Oracle: gr-satellites python/telemetry/funcube.py RealTimeNayif1, pinned
and loaded raw (calibration adapters set to identity) by
crosscheck_funcube1.load_grsat. It is applied to bytes 2..55 of each frame;
gr-satellites itself only uses it for extheader 0x08, and the JY1Sat data
pack gives the same channel order and widths for JY1Sat (0x10).

Each frame also carries the pass TLE (from the observation record) and
sgp4_shadow, whether SGP4 puts the satellite in Earth shadow at reception.

Usage:
  crosscheck_jy1sat.py --frames out/jy1sat/frames.json \\
          out/jy1sat/frames_early.json \\
      --fixture tests/fixtures/jy1sat_frames.json --cache .cache/grsat
"""

import argparse
import collections
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / 'telemetry'))
import crosscheck_funcube1 as cf1  # noqa: E402
import jy1sat_check as chk  # noqa: E402
import jy1sat_rtt as rtt  # noqa: E402

PER_STRATUM = 3
RUN_LEN = 30


def leaves(container):
    for key, val in container.items():
        if key.startswith('_'):
            continue
        if hasattr(val, 'items'):
            yield from leaves(val)
        elif isinstance(val, list):
            yield from val
        else:
            yield val


def grsat_raw(mod, frame):
    parsed = mod.RealTimeNayif1.parse(frame[2:56])
    vals = [int(v) for v in leaves(parsed)]
    names = [n for n, _ in rtt.FIELDS]
    if len(vals) != len(names):
        raise ValueError(f'{len(vals)} leaves, want {len(names)}')
    out = {'sat_id': frame[0] >> 6, 'frame_type': frame[0] & 0x3F,
           'ext_header': frame[1]}
    out.update(zip(names, vals))
    return out


def pick(frames):
    """Deterministic spread: strata by (year, eps/asib/imtq valid, eclipse flag)."""
    strata = collections.defaultdict(list)
    for f in frames:
        d = f['_dec']
        strata[(f['time'][:4], d['data_valid_eps'], d['data_valid_asib'],
                d['data_valid_imtq'], d['in_eclipse_mode'])].append(f)
    chosen = {}
    for key in sorted(strata):
        group = sorted(strata[key], key=lambda f: f['url'])
        step = max(1, len(group) // PER_STRATUM)
        for f in group[::step][:PER_STRATUM]:
            chosen[f['url']] = f
    by_obs = collections.defaultdict(list)
    for f in frames:
        by_obs[f['observation_id']].append(f)
    # longest pass, preferring one with iMTQ data valid throughout so the
    # run exercises both counters (sequence_number and imtq_uptime)
    longest = max(by_obs.values(), key=lambda v: (
        all(f['_dec']['data_valid_imtq'] for f in v), len(v)))
    for f in sorted(longest, key=lambda f: f['url'])[:RUN_LEN]:
        f['_run'] = True
        chosen[f['url']] = f
    return sorted(chosen.values(), key=lambda f: (f['time'], f['url']))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--frames', nargs='+', default=['out/jy1sat/frames.json'])
    ap.add_argument('--fixture', default='tests/fixtures/jy1sat_frames.json')
    ap.add_argument('--cache', default='.cache/grsat')
    ap.add_argument('--obs-cache', default='~/.cache/satdecode-jy1sat',
                    help='Network API listings (for each pass TLE)')
    args = ap.parse_args()
    mod = cf1.load_grsat(pathlib.Path(args.cache), raw=True)
    tles = chk.tles_from_cache(args.obs_cache)
    good, seen = [], set()
    for f in (f for path in args.frames for f in
              json.loads(pathlib.Path(path).read_text())['frames']):
        if not f['hex'] or f['url'] in seen:
            continue
        seen.add(f['url'])
        try:
            f['_dec'] = rtt.decode(bytes.fromhex(f['hex']))
        except rtt.FrameError:
            continue
        good.append(f)
    out = []
    for f in pick(good):
        frame = bytes.fromhex(f['hex'])
        tle = tles[f['observation_id']]
        out.append({
            'observation_id': f['observation_id'],
            'observation_url': 'https://network.satnogs.org/observations/'
                               f'{f["observation_id"]}/',
            'station_id': f.get('station_id'),
            'station_name': f.get('station'),
            'time': f['time'],
            'payload_demod_url': f['url'],
            'consecutive_run': bool(f.get('_run')),
            'tle': list(tle),
            'sgp4_shadow': chk.shadow_for(tle, chk.parse_time(f['time'])),
            'frame_hex': f['hex'],
            'grsat_raw': grsat_raw(mod, frame),
        })
    doc = {
        'norad_cat_id': 43803,
        'source': 'SatNOGS Network observations',
        'licence': 'CC BY-SA 4.0',
        'credit': 'SatNOGS Network observers; each frame links its '
                  'observation',
        'oracle': f'gr-satellites {cf1.GRSAT_COMMIT[:12]} '
                  'python/telemetry/funcube.py RealTimeNayif1, raw',
        'frames': out,
    }
    path = pathlib.Path(args.fixture)
    path.write_text(json.dumps(doc, indent=1) + '\n')
    print(f'{len(out)} frames -> {path}')


if __name__ == '__main__':
    main()
