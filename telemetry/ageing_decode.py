#!/usr/bin/env python3
"""Decode the ageing sample (ageing_sample.py output) with the verified ksy.

Uses exactly the decoder the live ingest uses (ingest_satnogs.Decoder:
ksy/funcube1.ksy via satnogsdecoders, plus the cited conversions in
telemetry/funcube1_units.py). Nothing is repaired: a file that is missing,
not 256 bytes, or that the ksy rejects is dropped and counted by reason.

Output JSON: {'counts': {...}, 'rows': [{time, observation_id, station,
frame_type, payload_kind, <real-time fields raw and *_conv>}, ...]}

Usage: ageing_decode.py out/ageing/frames.json out/ageing/decoded.json
"""

import collections
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ingest_satnogs as ing  # noqa: E402

FRAME_LEN = 256


def decode(frames):
    dec = ing.Decoder()
    counts = collections.Counter()
    rows = []
    for fr in frames:
        counts['files'] += 1
        if fr['hex'] is None:
            counts['missing_404'] += 1
            continue
        body = bytes.fromhex(fr['hex'])
        if len(body) != FRAME_LEN:
            counts[f'wrong_length'] += 1
            continue
        try:
            fields = dec.fields(body)
            ts = dec.build.frame_time(fr['url'])
        except Exception as err:  # hostile bytes: count, never crash
            counts[f'ksy_reject:{type(err).__name__}'] += 1
            continue
        counts['decoded'] += 1
        row = {'time': ts, 'observation_id': fr['observation_id'],
               'station': fr['station'], 'station_id': fr['station_id']}
        row.update({k: v for k, v in fields.items()
                    if isinstance(v, (int, float, bool, str))})
        rows.append(row)
    return counts, rows


def main():
    src, dst = sys.argv[1], sys.argv[2]
    doc = json.loads(pathlib.Path(src).read_text())
    counts, rows = decode(doc['frames'])
    out = {'source': doc['source'], 'method': doc['method'],
           'months': doc['months'], 'counts': dict(counts), 'rows': rows}
    pathlib.Path(dst).write_text(json.dumps(out))
    print(json.dumps(dict(counts), indent=1))


if __name__ == '__main__':
    main()
