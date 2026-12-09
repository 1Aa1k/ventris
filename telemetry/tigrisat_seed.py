#!/usr/bin/env python3
"""Write sampled TIGRISAT frames into InfluxDB, through the ingest decoder.

The live ingest unit walks SatNOGS newest-first, and TIGRISAT's 2026 passes
carry only beacon and status blocks; the sensors and power blocks were last
seen in 2017-2020. This seeds those years from the frames tigrisat_sample.py
already fetched (out/tigrisat/frames*.json), using the same Decoder,
obs_points and Influx writer as telemetry/ingest_satnogs.py, so the points
are identical to what the ingest would write. Re-running rewrites the same
points (same measurement, tags and timestamps), so it is idempotent.

Data: SatNOGS Network, CC BY-SA 4.0 (https://network.satnogs.org/).

Usage (on the host where InfluxDB listens on localhost):
  tigrisat_seed.py out/tigrisat/frames.json [more.json ...]
"""

import argparse
import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ingest_satnogs as ing  # noqa: E402

NORAD = 40043


def observations(paths):
    """{obs_id: (meta, {url: bytes})}, frames deduplicated by URL."""
    obs = collections.defaultdict(lambda: [None, {}])
    for path in paths:
        doc = json.loads(pathlib.Path(path).read_text())
        if doc.get('norad') != NORAD:
            raise SystemExit(f'{path}: not a TIGRISAT sample')
        for f in doc['frames']:
            if f.get('hex') is None:
                continue
            entry = obs[f['observation_id']]
            entry[0] = {'station_id': f.get('station_id'),
                        'station_name': f.get('station'), 'observer': None}
            entry[1][f['url']] = bytes.fromhex(f['hex'])
    return obs


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames', nargs='+')
    ap.add_argument('--influx', default='http://127.0.0.1:8086')
    ap.add_argument('--db', default='satdecode')
    args = ap.parse_args()
    ing.use_satellite(NORAD)
    decoder = ing.Decoder()
    influx = ing.Influx(args.influx, args.db)
    influx.create_db()
    total = bad = 0
    for obs_id, (meta, bodies) in sorted(observations(args.frames).items()):
        lines, n_bad = ing.obs_points(decoder, obs_id, meta, bodies)
        influx.write(lines)
        total += len(lines)
        bad += n_bad
    print(f'wrote {total} points to {args.db}.{NORAD}; {bad} frames '
          f'skipped (short or unknown block)')


if __name__ == '__main__':
    main()
