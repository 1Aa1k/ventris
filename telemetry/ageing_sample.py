#!/usr/bin/env python3
"""Stratified sample of FUNcube-1 (39444) frames across its SatNOGS history.

For the ageing study (reports/funcube1-ageing.md). Not a bulk pull: per
calendar month it reads ONE listing page of status=good observations that
started in that month, keeps up to --obs observations from distinct
stations spread over that page, and downloads --frames demod files spread
over each observation (first, middle, last ...).

Politeness: reuses ingest_satnogs.Polite (one request every 5 s across all
hosts, Retry-After honoured on 429/503) and its on-disk Cache, so a rerun
re-reads nothing it already has. Output is raw frame bytes (hex) with
provenance; decoding happens in ageing_analyse.py with the verified ksy.

Data: SatNOGS Network, CC BY-SA 4.0 (https://network.satnogs.org/).

Usage:
  ageing_sample.py --cache ~/.cache/satdecode-ageing \\
      --out out/ageing/frames.json --first 2015-10 --last 2026-11
"""

import argparse
import datetime
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ingest_satnogs as ing  # noqa: E402

NORAD = 39444


def months(first, last):
    """'YYYY-MM' strings from first to last inclusive."""
    y, m = map(int, first.split('-'))
    ly, lm = map(int, last.split('-'))
    while (y, m) <= (ly, lm):
        yield y, m
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def month_url(y, m):
    nxt = (y + 1, 1) if m == 12 else (y, m + 1)
    start = f'{y:04d}-{m:02d}-01T00:00:00Z'
    end = f'{nxt[0]:04d}-{nxt[1]:02d}-01T00:00:00Z'
    return (f'{ing.API}?format=json&norad_cat_id={NORAD}&status=good'
            f'&start={start}&end={end}')


def spread(items, k):
    """Up to k items evenly spaced over the list, ends included."""
    if len(items) <= k:
        return list(items)
    if k == 1:
        return [items[len(items) // 2]]
    step = (len(items) - 1) / (k - 1)
    return [items[round(i * step)] for i in range(k)]


def pick_obs(results, k):
    """Observations with demod files, one per station, spread over page."""
    seen, pool = set(), []
    for obs in results:
        if not ing.demod_urls(obs):
            continue
        station = obs.get('ground_station')
        if station in seen:
            continue
        seen.add(station)
        pool.append(obs)
    return spread(pool, k)


def sample(args):
    http = ing.Polite()
    cache = ing.Cache(pathlib.Path(args.cache).expanduser())
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    frames, months_log = [], []
    for y, m in months(args.first, args.last):
        try:
            results, _ = ing.listing(http, cache, month_url(y, m), True)
        except ing.TransientError as err:  # link drop: skip month, rerun later
            ing.log(f'{y:04d}-{m:02d}: SKIPPED listing ({err})')
            months_log.append({'month': f'{y:04d}-{m:02d}', 'skipped': True})
            continue
        chosen = pick_obs(results, args.obs)
        n_demod = sum(1 for o in results if ing.demod_urls(o))
        months_log.append({'month': f'{y:04d}-{m:02d}',
                           'listed': len(results), 'with_demod': n_demod,
                           'chosen': [o['id'] for o in chosen]})
        for obs in chosen:
            urls = sorted(ing.demod_urls(obs))
            for url in spread(urls, args.frames):
                try:
                    body = ing.cached_get(http, cache, url)
                except ing.TransientError:
                    ing.log(f'{y:04d}-{m:02d}: SKIPPED frame {url}')
                    continue
                frames.append({
                    'observation_id': obs['id'],
                    'obs_start': obs['start'],
                    'station_id': obs.get('ground_station'),
                    'station': obs.get('station_name'),
                    'n_demod_files': len(urls),
                    'url': url,
                    'hex': None if body is None else body.hex(),
                })
        ing.log(f'{y:04d}-{m:02d}: listed {len(results)}, demod {n_demod}, '
                f'chose {len(chosen)}, frames so far {len(frames)}, '
                f'requests {http.requests}')
        write(out, frames, months_log, args)
    return frames


def write(out, frames, months_log, args):
    doc = {
        'source': 'SatNOGS Network observations, CC BY-SA 4.0, '
                  'https://network.satnogs.org/',
        'norad': NORAD,
        'method': f'per month: 1 listing page (status=good, start in month);'
                  f' up to {args.obs} obs from distinct stations; up to '
                  f'{args.frames} demod files spread over each obs',
        'generated': datetime.datetime.now(datetime.timezone.utc)
        .isoformat(timespec='seconds'),
        'months': months_log,
        'frames': frames,
    }
    tmp = out.with_suffix('.tmp')
    tmp.write_text(json.dumps(doc, indent=0))
    tmp.replace(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--cache', default='~/.cache/satdecode-ageing')
    ap.add_argument('--out', default='out/ageing/frames.json')
    ap.add_argument('--first', default='2015-10')
    ap.add_argument('--last', default='2026-11')
    ap.add_argument('--obs', type=int, default=4)
    ap.add_argument('--frames', type=int, default=3)
    sample(ap.parse_args())


if __name__ == '__main__':
    main()
