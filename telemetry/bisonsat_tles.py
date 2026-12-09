#!/usr/bin/env python3
"""Dump observation id -> TLE (as stored by SatNOGS Network) for BISONSAT.

Reads the Network API listings cached by telemetry/bisonsat_sample.py and
writes JSON {obs_id: [tle1, tle2]} so the checks can run on a machine that
does not hold the cache.

Usage: bisonsat_tles.py [--cache ~/.cache/satdecode-bisonsat] out.json
"""

import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from jy1sat_check import tles_from_cache  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', default='~/.cache/satdecode-bisonsat')
    ap.add_argument('out')
    args = ap.parse_args()
    tles = tles_from_cache(args.cache)
    pathlib.Path(args.out).write_text(json.dumps(
        {str(k): v for k, v in tles.items()}, indent=0))
    print(f'{len(tles)} observations with a TLE')


if __name__ == '__main__':
    main()
