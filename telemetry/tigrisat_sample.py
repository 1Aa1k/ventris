#!/usr/bin/env python3
"""Frame sample of TIGRISAT (NORAD 40043) for reverse engineering its format.

For reports/tigrisat-format.md. Two phases, both polite:

  dense   newest status=good observations, walking cursor pages back from
          now; every demod file of up to --dense-obs observations that have
          at least --min-files files (whole passes give within-pass series
          for counters and slow channels).
  spread  per calendar quarter from --first to --last: one listing page,
          up to --obs observations from distinct stations, --frames demod
          files spread over each (long-term ranges, eclipse seasons).

Politeness: reuses ingest_satnogs.Polite (one request every 5 s across all
hosts, Retry-After honoured on 429/503) and its on-disk Cache, so a rerun
re-reads nothing it already has. Output is raw frame bytes with provenance;
the frame time is the demod file name's timestamp (UTC, 1 s resolution).

Data: SatNOGS Network, CC BY-SA 4.0 (https://network.satnogs.org/).

Usage:
  tigrisat_sample.py --cache ~/.cache/satdecode-tigrisat \\
      --out out/tigrisat/frames.json
"""

import argparse
import datetime
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ingest_satnogs as ing  # noqa: E402
from ageing_sample import spread  # noqa: E402

NORAD = 40043
MAX_FILES_PER_OBS = 160
STAMP = re.compile(r'(\d{4}-\d{2}-\d{2})T(\d{2})-(\d{2})-(\d{2})')


def file_time(url):
    """ISO UTC time from a demod file name, or None."""
    m = STAMP.search(url.rsplit('/', 1)[-1])
    if not m:
        return None
    return f'{m.group(1)}T{m.group(2)}:{m.group(3)}:{m.group(4)}Z'


def quarters(first, last):
    y, q = first
    while (y, q) <= last:
        yield y, q
        y, q = (y + 1, 1) if q == 4 else (y, q + 1)


def quarter_url(y, q):
    m = 3 * (q - 1) + 1
    ny, nm = (y + 1, 1) if q == 4 else (y, m + 3)
    return (f'{ing.API}?format=json&norad_cat_id={NORAD}&status=good'
            f'&start={y:04d}-{m:02d}-01T00:00:00Z'
            f'&end={ny:04d}-{nm:02d}-01T00:00:00Z')


class Sampler:

    def __init__(self, args):
        self.args = args
        self.http = ing.Polite()
        self.cache = ing.Cache(pathlib.Path(args.cache).expanduser())
        self.out = pathlib.Path(args.out)
        self.out.parent.mkdir(parents=True, exist_ok=True)
        self.frames, self.log = [], []
        self.seen_obs = set()

    def take(self, obs, urls, phase):
        for url in urls:
            try:
                body = ing.cached_get(self.http, self.cache, url)
            except ing.TransientError:
                ing.log(f'SKIPPED frame {url}')
                continue
            self.frames.append({
                'phase': phase, 'observation_id': obs['id'],
                'obs_start': obs['start'],
                'station_id': obs.get('ground_station'),
                'station': obs.get('station_name'),
                'time': file_time(url), 'url': url,
                'hex': None if body is None else body.hex(),
            })
        self.seen_obs.add(obs['id'])
        self.write()

    def dense(self):
        url = (f'{ing.API}?format=json&norad_cat_id={NORAD}&status=good')
        if self.args.dense_before:  # whole passes from an older era
            url += f'&end={self.args.dense_before}'
        taken = 0
        while url and taken < self.args.dense_obs:
            try:
                results, url = ing.listing(self.http, self.cache, url, True)
            except ing.TransientError as err:
                ing.log(f'dense listing SKIPPED ({err})')
                return
            for obs in results:
                urls = sorted(ing.demod_urls(obs))
                if len(urls) < self.args.min_files or taken >= \
                        self.args.dense_obs:
                    continue
                self.take(obs, urls[:MAX_FILES_PER_OBS], 'dense')
                taken += 1
                ing.log(f'dense obs {obs["id"]} ({len(urls)} files), '
                        f'frames {len(self.frames)}, '
                        f'requests {self.http.requests}')

    def spread(self):
        first = tuple(map(int, self.args.first.split('-Q')))
        last = tuple(map(int, self.args.last.split('-Q')))
        for y, q in quarters(first, last):
            try:
                results, _ = ing.listing(self.http, self.cache,
                                         quarter_url(y, q), True)
            except ing.TransientError as err:
                ing.log(f'{y}-Q{q}: SKIPPED listing ({err})')
                self.log.append({'quarter': f'{y}-Q{q}', 'skipped': True})
                continue
            seen, pool = set(), []
            for obs in results:
                st = obs.get('ground_station')
                if ing.demod_urls(obs) and st not in seen and \
                        obs['id'] not in self.seen_obs:
                    seen.add(st)
                    pool.append(obs)
            chosen = spread(pool, self.args.obs)
            self.log.append({'quarter': f'{y}-Q{q}', 'listed': len(results),
                             'chosen': [o['id'] for o in chosen]})
            for obs in chosen:
                urls = sorted(ing.demod_urls(obs))
                self.take(obs, spread(urls, self.args.frames), 'spread')
            ing.log(f'{y}-Q{q}: listed {len(results)}, chose {len(chosen)},'
                    f' frames {len(self.frames)}, '
                    f'requests {self.http.requests}')

    def write(self):
        doc = {
            'source': 'SatNOGS Network observations, CC BY-SA 4.0, '
                      'https://network.satnogs.org/',
            'norad': NORAD,
            'method': vars(self.args),
            'generated': datetime.datetime.now(datetime.timezone.utc)
            .isoformat(timespec='seconds'),
            'quarters': self.log,
            'frames': self.frames,
        }
        tmp = self.out.with_suffix('.tmp')
        tmp.write_text(json.dumps(doc, indent=0))
        tmp.replace(self.out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--cache', default='~/.cache/satdecode-tigrisat')
    ap.add_argument('--out', default='out/tigrisat/frames.json')
    ap.add_argument('--dense-obs', type=int, default=30)
    ap.add_argument('--min-files', type=int, default=30)
    ap.add_argument('--first', default='2014-Q3')
    ap.add_argument('--last', default='2026-Q4')
    ap.add_argument('--obs', type=int, default=2)
    ap.add_argument('--frames', type=int, default=10)
    ap.add_argument('--skip-dense', action='store_true')
    ap.add_argument('--dense-before', default=None,
                    help='ISO time: dense phase walks back from here')
    ap.add_argument('--skip-spread', action='store_true')
    args = ap.parse_args()
    s = Sampler(args)
    if not args.skip_dense:
        s.dense()
    if not args.skip_spread:
        s.spread()
    s.write()


if __name__ == '__main__':
    main()
