#!/usr/bin/env python3
"""Fetch a small set of demodulated frames from the public SatNOGS Network.

Polite by construction:
  * at most one HTTP request every MIN_INTERVAL_S seconds (all hosts),
  * on HTTP 429 it sleeps for the full Retry-After before retrying,
  * every response is cached on disk by URL and never fetched again.

No account or token is used. Network observation data is published under
CC BY-SA ("All observations results are public and all data are distributed
freely under the Creative Commons Attribution-Share Alike license",
https://network.satnogs.org/).

Usage:
  fetch_frames.py --norad 39444 --frames 20 --per-obs 4 \
      --cache .cache/satnogs --out tests/fixtures/funcube1_frames.json
"""

import argparse
import hashlib
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

API = 'https://network.satnogs.org/api/observations/'
MIN_INTERVAL_S = 5.0
MAX_RETRIES = 3
USER_AGENT = 'satdecode-research/0.1'
CREDIT = ('SatNOGS Network observations, https://network.satnogs.org/, '
          'CC BY-SA. Each frame credits the station that received it.')

_last_request = [0.0]


def _cache_path(cache, url):
    return cache / hashlib.sha256(url.encode()).hexdigest()


def fetch(url, cache):
    """Return the body of url, from the disk cache when present."""
    path = _cache_path(cache, url)
    if path.exists():
        return path.read_bytes()
    for _ in range(MAX_RETRIES):
        wait = _last_request[0] + MIN_INTERVAL_S - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        _last_request[0] = time.monotonic()
        req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = resp.read()
        except urllib.error.HTTPError as err:
            if err.code != 429:
                raise
            retry_after = int(err.headers.get('Retry-After', '60'))
            print(f'429 on {url}; sleeping full Retry-After {retry_after}s',
                  file=sys.stderr, flush=True)
            time.sleep(retry_after)
            continue
        path.write_bytes(body)
        return body
    raise RuntimeError(f'gave up on {url} after {MAX_RETRIES} attempts')


def demod_urls(obs):
    data = obs.get('demoddata') or []
    if isinstance(data, str):
        return []
    return [d['payload_demod'] for d in data if d.get('payload_demod')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--norad', type=int, required=True)
    ap.add_argument('--frames', type=int, default=20)
    ap.add_argument('--per-obs', type=int, default=4)
    ap.add_argument('--frame-len', type=int, default=0,
                    help='keep only frames of exactly this many bytes')
    ap.add_argument('--cache', type=pathlib.Path, required=True)
    ap.add_argument('--out', type=pathlib.Path, required=True)
    args = ap.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)

    url = (f'{API}?format=json&norad_cat_id={args.norad}&status=good')
    page = json.loads(fetch(url, args.cache))
    observations = page['results'] if isinstance(page, dict) else page

    frames = []
    for obs in observations:
        taken = 0
        for durl in demod_urls(obs):
            if len(frames) >= args.frames or taken >= args.per_obs:
                break
            body = fetch(durl, args.cache)
            if args.frame_len and len(body) != args.frame_len:
                continue
            frames.append({
                'observation_id': obs['id'],
                'observation_url':
                    f'https://network.satnogs.org/observations/{obs["id"]}/',
                'station_id': obs.get('ground_station'),
                'station_name': obs.get('station_name'),
                'observer': obs.get('observer'),
                'start': obs.get('start'),
                'payload_demod_url': durl,
                'frame_hex': body.hex(),
            })
            taken += 1
        if len(frames) >= args.frames:
            break

    out = {
        'norad_cat_id': args.norad,
        'source': url,
        'licence': 'CC BY-SA',
        'credit': CREDIT,
        'frames': frames,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=1) + '\n')
    print(f'{len(frames)} frames from '
          f'{len({f["observation_id"] for f in frames})} observations '
          f'-> {args.out}')


if __name__ == '__main__':
    main()
