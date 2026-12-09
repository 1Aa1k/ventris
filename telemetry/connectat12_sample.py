#!/usr/bin/env python3
"""Sample Connecta T1.2 (55012) frames from SatNOGS Network for reverse engineering its telemetry layout.

Reuses the TIGRISAT sampler (telemetry/tigrisat_sample.py):
  * dense phase: whole recent passes, every demod file (frames 5 s apart),
    for frame-to-frame smoothness and eclipse transitions;
  * spread phase: a few observations per calendar quarter, for ranges
    across the mission.

Politeness: Network API listings keep ingest_satnogs.Polite (one request
every 5 s, Retry-After honoured). Demod files live on Wasabi S3, not on the
Network API, so they get their own sequential client, S3_INTERVAL_S apart
(still one at a time). Every body is cached on disk, so a rerun re-reads
nothing.

Data: SatNOGS Network, CC BY-SA 4.0 (https://network.satnogs.org/).

Usage:
  connectat12_sample.py --out out/connectat12/frames.json --dense-obs 40 \\
      --first 2023-Q4 --last 2026-Q4 --obs 2 --frames 20
"""

import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ingest_satnogs as ing  # noqa: E402
import tigrisat_sample as ts  # noqa: E402

NORAD = 55012
# Seconds between S3 demod GETs. S3 is not the rate-limited Network API,
# but one request at a time with a gap keeps the load trivial.
S3_INTERVAL_S = 0.25

ts.NORAD = NORAD  # quarter_url() and Sampler.dense() read this global


class S3Polite(ing.Polite):
    """ing.Polite with its own (shorter) spacing for S3 media."""

    def _space(self):
        if self._last is not None:
            wait = self._last + S3_INTERVAL_S - self._clock()
            if wait > 0:
                self._sleep(wait)
        self._last = self._clock()


class Sampler(ts.Sampler):

    def __init__(self, args):
        super().__init__(args)
        self.api_http = self.http
        self.s3_http = S3Polite()

    def take(self, obs, urls, phase):
        # Frame bodies come from S3; listings keep the 5 s client.
        self.http = self.s3_http
        try:
            super().take(obs, urls, phase)
        finally:
            self.http = self.api_http


def main():
    defaults = {'--cache': '~/.cache/satdecode-connectat12',
                '--out': 'out/connectat12/frames.json'}
    for flag, value in defaults.items():
        if flag not in sys.argv:
            sys.argv += [flag, value]
    t0 = time.time()
    ts.Sampler = Sampler
    ts.main()
    ing.log(f'done in {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
