#!/usr/bin/env python3
"""Dump observation id -> TLE for Connecta T1.2 from the sampler's listing cache.

The Network API listings the sampler cached carry the TLE SatNOGS used for
each observation. The cache lives on the host that ran the sampler (some
networks cannot reach network.satnogs.org), so this writes a
small JSON that the physics checks can read anywhere.

Usage: connectat12_tles.py [--cache ~/.cache/satdecode-connectat12] \\
           [--out out/connectat12/tles.json]
"""
import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from jy1sat_check import tles_from_cache  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--cache', default='~/.cache/satdecode-connectat12')
    ap.add_argument('--out', default='out/connectat12/tles.json')
    args = ap.parse_args()
    tles = tles_from_cache(args.cache)
    pathlib.Path(args.out).write_text(json.dumps(
        {str(k): v for k, v in sorted(tles.items())}, indent=0))
    print(f'{len(tles)} observations with a TLE -> {args.out}')


if __name__ == '__main__':
    main()
