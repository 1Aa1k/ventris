#!/usr/bin/env python3
"""Sample ROBUSTA-3A (60243) frames from SatNOGS Network inside time windows.

The CSUM dashboard (robusta3a_dash.py) shows only the newest beacon, so the
oracle is a set of snapshots at known times; this pulls every demod file of
every observation that overlaps a window around those times, plus optional
extra windows for spread across the mission.

Politeness: Network API listings use ingest_satnogs.Polite (one request every
5 s, Retry-After honoured; the IP is shared with other samplers). Demod files
live on S3 and get their own sequential client S3_INTERVAL_S apart. Bodies are
cached in --cache, so a rerun re-reads nothing. Listing pages are cached only
for windows that ended more than a day ago (newer ones can still grow).

Data: SatNOGS Network, CC BY-SA 4.0 (https://network.satnogs.org/).

Usage:
  robusta3a_sample.py --window 2026-12-03T00:00:00Z/2026-12-05T06:00:00Z \\
      --out out/robusta3a/net/frames.json [--max-obs 60]
"""

import argparse
import datetime
import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ingest_satnogs as ing  # noqa: E402
from tigrisat_sample import file_time  # noqa: E402

NORAD = 60243
S3_INTERVAL_S = 0.25
MAX_FILES_PER_OBS = 400
MAX_PAGES_PER_WINDOW = 20
CACHE_AFTER_S = 24 * 3600


class S3Polite(ing.Polite):
    """ing.Polite with its own (shorter) spacing for S3 media."""

    def _space(self):
        if self._last is not None:
            wait = self._last + S3_INTERVAL_S - self._clock()
            if wait > 0:
                self._sleep(wait)
        self._last = self._clock()


def parse_window(text):
    a, b = text.split('/')
    return a, b


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--window', action='append', required=True,
                    help='START/END in ISO UTC; repeatable')
    ap.add_argument('--out', default='out/robusta3a/net/frames.json')
    ap.add_argument('--cache', default='~/.cache/satdecode-robusta3a')
    ap.add_argument('--max-obs', type=int, default=80)
    args = ap.parse_args()
    api, s3 = ing.Polite(), S3Polite()
    cache = ing.Cache(pathlib.Path(args.cache).expanduser())
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    frames, seen, n_obs = [], set(), 0
    if out.exists():
        old = json.loads(out.read_text())
        frames = old['frames']
        seen = {f['observation_id'] for f in frames}
    now = time.time()
    for win in args.window:
        start, end = parse_window(win)
        use_cache = ing.parse_ts(end) < now - CACHE_AFTER_S
        url = (f'{ing.API}?format=json&norad_cat_id={NORAD}'
               f'&start={start}&end={end}')
        pages = 0
        while url and pages < MAX_PAGES_PER_WINDOW and n_obs < args.max_obs:
            try:
                results, url = ing.listing(api, cache, url, use_cache)
            except ing.TransientError as err:
                ing.log(f'listing SKIPPED ({err})')
                break
            pages += 1
            for obs in results:
                urls = sorted(ing.demod_urls(obs))
                if not urls or obs['id'] in seen or n_obs >= args.max_obs:
                    continue
                for u in urls[:MAX_FILES_PER_OBS]:
                    try:
                        body = ing.cached_get(s3, cache, u)
                    except ing.TransientError:
                        ing.log(f'SKIPPED frame {u}')
                        continue
                    frames.append({
                        'observation_id': obs['id'], 'obs_start': obs['start'],
                        'obs_end': obs.get('end'),
                        'station_id': obs.get('ground_station'),
                        'station': obs.get('station_name'),
                        'status': obs.get('status'),
                        'tle1': obs.get('tle1'), 'tle2': obs.get('tle2'),
                        'time': file_time(u), 'url': u,
                        'hex': None if body is None else body.hex()})
                seen.add(obs['id'])
                n_obs += 1
                ing.log(f'obs {obs["id"]} {obs["start"]} {obs.get("station_name")}: '
                        f'{len(urls)} files, api {api.requests}, s3 {s3.requests}')
                out.write_text(json.dumps({'frames': frames}))
    out.write_text(json.dumps({'frames': frames}))
    ing.log(f'done: {len(frames)} frames, {len(seen)} obs, '
            f'api {api.requests}, s3 {s3.requests}, '
            f'{datetime.datetime.now(datetime.timezone.utc).isoformat()}')


if __name__ == '__main__':
    main()
