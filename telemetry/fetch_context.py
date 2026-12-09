#!/usr/bin/env python3
"""Fetch the public context the plain-language page needs, with sources.

Writes <out>/<id>_context.json holding, each with the URL it came from:
  - the satellite record from the SatNOGS DB (launch date, names, website),
  - the CelesTrak SATCAT record (launch date, launch site, orbit size),
  - the current CelesTrak two-line orbit (so the page can work out whether
    the satellite is in sunlight right now),
  - the location of every SatNOGS station that heard a frame in
    <data>/<id>.json. A station whose API record has no position is left
    out of 'stations' and listed in 'stations_without_location'.
Also caches Natural Earth 110m land (public domain, via the world-atlas
package) as <out>/land-110m.json for the map.

Usage:
  fetch_context.py --data web/data/funcube1.json --out web/data
"""

import argparse
import datetime
import json
import pathlib
import urllib.request

SATNOGS_DB = ('https://db.satnogs.org/api/satellites/'
              '?norad_cat_id={norad}&format=json')
SATCAT = 'https://celestrak.org/satcat/records.php?CATNR={norad}'
GP_TLE = 'https://celestrak.org/NORAD/elements/gp.php?CATNR={norad}&FORMAT=tle'
STATION = 'https://network.satnogs.org/api/stations/?id={id}&format=json'
LAND = 'https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/land-110m.json'
TIMEOUT_S = 30
MAX_BYTES = 2_000_000


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'satdecode'})
    with urllib.request.urlopen(req, timeout=TIMEOUT_S) as resp:
        body = resp.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError(f'response over {MAX_BYTES} bytes: {url}')
    return body.decode('utf-8')


def get_json(url):
    return json.loads(get(url))


def tle(norad):
    url = GP_TLE.format(norad=norad)
    lines = [ln.rstrip() for ln in get(url).splitlines() if ln.strip()]
    if len(lines) != 3 or not lines[1].startswith('1 ') \
            or not lines[2].startswith('2 '):
        raise ValueError(f'unexpected TLE response from {url}: {lines!r}')
    return {'name': lines[0], 'line1': lines[1], 'line2': lines[2],
            'source': url}


def stations(frames):
    ids = sorted({f['station_id'] for f in frames})
    located, missing = [], []
    for sid in ids:
        url = STATION.format(id=sid)
        rows = get_json(url)
        row = rows[0] if rows else {}
        if row.get('lat') is None or row.get('lng') is None:
            missing.append({'id': sid, 'source': url})
            continue
        located.append({
            'id': sid,
            'name': row['name'],
            'lat': row['lat'],
            'lng': row['lng'],
            'source': url,
        })
    return located, missing


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--data', type=pathlib.Path, required=True)
    parser.add_argument('--out', type=pathlib.Path, required=True)
    args = parser.parse_args()
    doc = json.loads(args.data.read_text(encoding='utf-8'))
    norad = doc['satellite']['norad_cat_id']
    db_url = SATNOGS_DB.format(norad=norad)
    cat_url = SATCAT.format(norad=norad)
    located, missing = stations(doc['frames'])
    context = {
        'fetched_at': datetime.datetime.now(
            datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'satnogs_db': {'record': get_json(db_url)[0], 'source': db_url},
        'satcat': {'record': get_json(cat_url)[0], 'source': cat_url},
        'tle': tle(norad),
        'stations': located,
        'stations_without_location': missing,
    }
    out = args.out / f'{doc["satellite"]["id"]}_context.json'
    out.write_text(json.dumps(context, indent=1) + '\n', encoding='utf-8')
    (args.out / 'land-110m.json').write_text(get(LAND), encoding='utf-8')
    print(f'{out}: {len(located)} stations located, {len(missing)} without')


if __name__ == '__main__':
    main()
