#!/usr/bin/env python3
"""Fetch UNISAT-7 (NORAD 47945) passes that cross the Earth-shadow edge.

For reports/unisat7.md. A field that differs between sunlit and shadow passes
may only differ between morning and evening passes (the orbit is sun
synchronous, so shadow is confounded with local time, pass direction and
station). A pass that crosses the shadow edge breaks that confound: inside
one pass, one station, one attitude regime, the field must switch at the
computed edge.

Method: walk the Network API listing back from --before (status=good),
compute SGP4 shadow (TLE stored with each observation, same geometry as
jy1sat_check) at the observation start, middle and end, and keep the ones
whose state changes and that have at least --min-files demod files. Every
demod file of the kept passes is fetched (cached, polite: listings 1 per
5 s, S3 files 0.25 s apart, one request at a time).

Usage:
  python3 telemetry/unisat7_terminator.py \\
      --out out/unisat7/terminator.json --passes 25 --pages 60
"""

import argparse
import datetime
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ingest_satnogs as ing  # noqa: E402
import unisat7_sample  # noqa: E402,F401  (sets tigrisat_sample.NORAD)
import tigrisat_sample as ts  # noqa: E402
from jy1sat_check import shadow_for  # noqa: E402


def crosses_edge(obs):
    if not (obs.get('tle1') and obs.get('tle2')):
        return False
    t0 = ing.parse_ts(obs['start'])   # epoch seconds
    t1 = ing.parse_ts(obs['end'])
    states = set()
    steps = 12
    for k in range(steps + 1):
        when = datetime.datetime.fromtimestamp(
            t0 + (t1 - t0) * k / steps, datetime.timezone.utc)
        states.add(shadow_for((obs['tle1'], obs['tle2']), when))
    return len(states - {None}) == 2


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--cache', default='~/.cache/satdecode-unisat7')
    ap.add_argument('--out', default='out/unisat7/terminator.json')
    ap.add_argument('--passes', type=int, default=25)
    ap.add_argument('--pages', type=int, default=60)
    ap.add_argument('--min-files', type=int, default=10)
    ap.add_argument('--before', default=None)
    args = ap.parse_args()
    # Reuse the CSC-1 sampler (pointed at 47945) for the polite clients and the writer.
    sargs = argparse.Namespace(cache=args.cache, out=args.out,
                               terminator=vars(args))
    s = unisat7_sample.Sampler(sargs)
    url = f'{ing.API}?format=json&norad_cat_id={ts.NORAD}&status=good'
    if args.before:
        url += f'&end={args.before}'
    pages = kept = 0
    while url and pages < args.pages and kept < args.passes:
        try:
            results, url = ing.listing(s.api_http, s.cache, url, True)
        except ing.TransientError as err:
            ing.log(f'listing SKIPPED ({err})')
            break
        pages += 1
        for obs in results:
            urls = sorted(ing.demod_urls(obs))
            if len(urls) < args.min_files or not crosses_edge(obs):
                continue
            s.take(obs, urls[:ts.MAX_FILES_PER_OBS], 'terminator')
            kept += 1
            ing.log(f'edge pass {obs["id"]} {obs["start"]} ({len(urls)} '
                    f'files), kept {kept}, frames {len(s.frames)}')
            if kept >= args.passes:
                break
    s.write()
    ing.log(f'pages {pages}, kept {kept}, at '
            f'{datetime.datetime.now(datetime.timezone.utc):%H:%M:%SZ}')


if __name__ == '__main__':
    main()
