#!/usr/bin/env python3
"""Hunt SatNOGS Network for JY1Sat frames that carry valid EPS data.

Only ~2% of recent JY1Sat frames set data_valid_eps, so the dense sampler
(jy1sat_sample.py) found 58, all in shadow. This walks the status=good
observation listing back from the newest, probes each observation with a
few demod files, and pulls every file of any observation whose probe shows
an EPS-valid frame. Each frame is tagged with the SGP4 shadow flag computed
from that observation's own TLE, and the walk stops once both the sunlit
and the shadow EPS-valid counts reach --target.

Politeness: listings go through ingest_satnogs.Polite (one request every
5 s, full Retry-After on 429); demod files through jy1sat_sample.S3Polite
(sequential). Every body is cached on disk, so a rerun refetches nothing.

Output has the same shape as jy1sat_sample.py (frames list), plus 'shadow'
per frame, so jy1sat_check.py --frames reads it.

Data: SatNOGS Network, CC BY-SA 4.0 (https://network.satnogs.org/).
"""

import argparse
import datetime
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ingest_satnogs as ing  # noqa: E402
import jy1sat_check as chk  # noqa: E402
import jy1sat_rtt as rtt  # noqa: E402
import jy1sat_sample as smp  # noqa: E402
import tigrisat_sample as ts  # noqa: E402

PROBE_FILES = 4          # demod files probed per observation
MAX_FILES_PER_OBS = 160  # same cap as the dense sampler


def eps_valid(body):
    """True/False for a JY1Sat 0x10 frame, None for anything else."""
    try:
        return bool(rtt.decode(body)['data_valid_eps'])
    except rtt.FrameError:
        return None


def probe_pick(urls, n):
    if len(urls) <= n:
        return urls
    step = (len(urls) - 1) / (n - 1)
    return [urls[round(i * step)] for i in range(n)]


class Hunt:

    def __init__(self, args):
        self.args = args
        self.api = ing.Polite()
        self.s3 = smp.S3Polite()
        self.cache = ing.Cache(pathlib.Path(args.cache).expanduser())
        self.out = pathlib.Path(args.out)
        self.out.parent.mkdir(parents=True, exist_ok=True)
        self.frames, self.obs_log = [], []
        self.count = {'sunlit': 0, 'shadow': 0}

    def get(self, url):
        try:
            return ing.cached_get(self.s3, self.cache, url)
        except ing.TransientError:
            ing.log(f'SKIPPED frame {url}')
            return None

    def shadow(self, obs, url):
        when = ts.file_time(url)
        if not (when and obs.get('tle1') and obs.get('tle2')):
            return None
        return chk.shadow_for((obs['tle1'], obs['tle2']),
                              chk.parse_time(when))

    def visit(self, obs):
        urls = sorted(ing.demod_urls(obs))
        if not urls:
            return
        probes = probe_pick(urls, self.args.probe)
        flags = [eps_valid(b) for b in map(self.get, probes) if b]
        entry = {'id': obs['id'], 'start': obs['start'], 'files': len(urls),
                 'probe_frames': sum(f is not None for f in flags),
                 'probe_eps': sum(bool(f) for f in flags)}
        self.obs_log.append(entry)
        if not entry['probe_eps']:
            return
        for url in urls[:MAX_FILES_PER_OBS]:
            body = self.get(url)
            valid = eps_valid(body) if body else None
            if valid is None:
                continue
            shadow = self.shadow(obs, url)
            if valid and shadow is not None:
                self.count['shadow' if shadow else 'sunlit'] += 1
            self.frames.append({
                'phase': 'eps_hunt', 'observation_id': obs['id'],
                'obs_start': obs['start'],
                'station_id': obs.get('ground_station'),
                'station': obs.get('station_name'),
                'time': ts.file_time(url), 'url': url, 'hex': body.hex(),
                'tle': [obs.get('tle1'), obs.get('tle2')],
                'shadow': shadow,
            })
        ing.log(f'obs {obs["id"]} {obs["start"]}: EPS-valid so far '
                f'sunlit {self.count["sunlit"]} shadow '
                f'{self.count["shadow"]}')
        self.write()

    def done(self):
        return min(self.count.values()) >= self.args.target

    def run(self):
        url = f'{ing.API}?format=json&norad_cat_id={smp.NORAD}'
        if self.args.status != 'any':
            url += f'&status={self.args.status}'
        if self.args.before:
            url += f'&end={self.args.before}'
        if self.args.after:
            url += f'&start={self.args.after}'
        pages = 0
        while url and pages < self.args.max_pages and not self.done():
            try:
                results, url = ing.listing(self.api, self.cache, url, True)
            except ing.TransientError as err:
                ing.log(f'listing SKIPPED ({err}); stopping')
                break
            pages += 1
            for obs in results:
                self.visit(obs)
                if self.done():
                    break
            last = results[-1]['start'] if results else '?'
            ing.log(f'page {pages} (back to {last}): obs probed '
                    f'{len(self.obs_log)}, frames kept {len(self.frames)}, '
                    f'api requests {self.api.requests}')
            self.write()
        self.write()

    def write(self):
        doc = {
            'source': 'SatNOGS Network observations, CC BY-SA 4.0, '
                      'https://network.satnogs.org/',
            'norad': smp.NORAD, 'method': vars(self.args),
            'generated': datetime.datetime.now(datetime.timezone.utc)
            .isoformat(timespec='seconds'),
            'eps_valid_counts': self.count,
            'observations': self.obs_log, 'frames': self.frames,
        }
        tmp = self.out.with_suffix('.tmp')
        tmp.write_text(json.dumps(doc, indent=0))
        tmp.replace(self.out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--cache', default='~/.cache/satdecode-jy1sat')
    ap.add_argument('--out', default='out/jy1sat/eps_hunt.json')
    ap.add_argument('--target', type=int, default=200,
                    help='stop when sunlit and shadow EPS-valid both reach')
    ap.add_argument('--max-pages', type=int, default=400)
    ap.add_argument('--probe', type=int, default=PROBE_FILES,
                    help='demod files probed per observation')
    ap.add_argument('--status', default='good',
                    help="Network vetting filter, or 'any' for none")
    ap.add_argument('--after', default=None, help='ISO start= filter')
    ap.add_argument('--before', default=None, help='ISO end= filter')
    Hunt(ap.parse_args()).run()


if __name__ == '__main__':
    main()
