#!/usr/bin/env python3
"""Fetch ERMIS-2 passes that cross the Earth-shadow edge.

For reports/ermis2.md. ermis2_scan.py found words that separate sunlit
from shadow frames, but every pass sampled so far was entirely sunlit or
entirely in shadow, so a word that just differs between passes (orbit
node, local time, operator mode) looks the same as one that tracks the
Sun. Only a pass that crosses the shadow edge can tell them apart: the
word must flip within the pass, at the edge.

Walks the SatNOGS Network listing for 68420 (status=good, newest first,
same cache and politeness as ermis2_sample.py), computes the cylindrical
shadow state from each observation's own TLE at its first and last demod
file time (no extra requests), and fetches every demod file of the
observations whose state changes. Output has the ermis2_sample.py frame
format, so ermis2_check.py / ermis2_scan.py read it after a merge.

Data: SatNOGS Network, CC BY-SA 4.0 (https://network.satnogs.org/).

Usage:
  python3 telemetry/ermis2_terminator.py --want 12 --max-pages 120 \\
      --out out/ermis2/terminator.json
"""

import argparse
import datetime
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ermis2_sample as es  # noqa: E402
import ingest_satnogs as ing  # noqa: E402
import tigrisat_sample as ts  # noqa: E402
from jy1sat_check import shadow_for  # noqa: E402

MIN_FILES = 10


def when(url):
    return datetime.datetime.fromisoformat(
        ts.file_time(url).replace('Z', '+00:00'))


def crosses(obs, urls):
    tle = (obs.get('tle1'), obs.get('tle2'))
    if not all(tle):
        return False
    states = {shadow_for(tle, when(u)) for u in (urls[0], urls[-1])}
    return None not in states and len(states) == 2


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--cache', default='~/.cache/satdecode-ermis2')
    ap.add_argument('--out', default='out/ermis2/terminator.json')
    ap.add_argument('--want', type=int, default=12)
    ap.add_argument('--max-pages', type=int, default=120)
    args = ap.parse_args()
    smp = es.Sampler(argparse.Namespace(cache=args.cache, out=args.out))
    url = f'{ing.API}?format=json&norad_cat_id={es.NORAD}&status=good'
    pages = taken = 0
    while url and pages < args.max_pages and taken < args.want:
        try:
            results, url = ing.listing(smp.http, smp.cache, url, True)
        except ing.TransientError as err:
            ing.log(f'listing SKIPPED ({err})')
            break
        pages += 1
        for obs in results:
            urls = sorted(u for u in ing.demod_urls(obs) if ts.file_time(u))
            if len(urls) < MIN_FILES or not crosses(obs, urls) or \
                    taken >= args.want:
                continue
            smp.take(obs, urls[:ts.MAX_FILES_PER_OBS], 'terminator')
            taken += 1
            ing.log(f'terminator obs {obs["id"]} ({len(urls)} files), '
                    f'page {pages}, frames {len(smp.frames)}')
    ing.log(f'done: {taken} crossing passes from {pages} pages')


if __name__ == '__main__':
    main()
