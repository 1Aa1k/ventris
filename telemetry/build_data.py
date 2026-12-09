#!/usr/bin/env python3
"""Turn cached SatNOGS frames into static JSON, one file per satellite.

Input: a frames file written by contrib/satnogs_fetch/fetch_frames.py (the
frames plus their observation provenance). Each frame is decoded with this
repo's ksy decoder, then given engineering units where a cited conversion
exists (see telemetry/funcube1_units.py). Output: <out>/<decoder>.json
with field metadata, latest values, time series, high-resolution samples,
fitter-message text and per-frame provenance.

Frame time is the timestamp SatNOGS puts in each demodulated file's name
(data_<observation>_<YYYY-MM-DDTHH-MM-SS>...), the moment the station
saved that frame.

Usage:
  build_data.py --frames tests/fixtures/funcube1_frames.json --out web/data
"""

import argparse
import importlib.util
import json
import pathlib
import re

from satnogsdecoders import decoder

HERE = pathlib.Path(__file__).resolve().parent
SATELLITES = {
    39444: {
        'id':
        'funcube1',
        'name':
        'FUNcube-1 (AO-73)',
        'decoder':
        'Funcube1',
        'units':
        'funcube1_units.py',
        'spec': ('https://funcube.org.uk/wp-content/uploads/2010/11/'
                 'funcube-1-downlink-data-spec_ver1-as_flown.pdf'),
        # Spec section 4: real-time telemetry every 5 s, high-resolution
        # samples every 1 s.
        'hr_sample_period_s':
        1,
    },
    43804: {
        'id': 'suomi100',
        'name': 'Suomi 100',
        'decoder': 'Suomi100',
        'units': 'suomi100_units.py',
        'spec': ('https://github.com/daniestevez/gr-satellites/blob/'
                 'cb5d0fca22ed439e9ce029516b755491a57c5764/python/'
                 'telemetry/suomi100.py'),
    },
    57182: {
        'id': 'monitor4',
        'name': 'Monitor-4',
        'decoder': 'Sputnixusp',
        'units': 'monitor4_units.py',
        'spec': ('https://gitlab.com/librespacefoundation/satnogs/'
                 'satnogs-decoders/-/blob/master/ksy/sputnixusp.ksy'),
    },
    40043: {
        'id': 'tigrisat',
        'name': 'TIGRISAT',
        'decoder': 'Tigrisat',
        'units': 'tigrisat_units.py',
        # Reverse engineered from SatNOGS frames; no published layout.
        'spec': 'reports/tigrisat-format.md',
    },
}
FILE_TIME = re.compile(r'data_\d+_(\d{4}-\d\d-\d\d)T(\d\d)-(\d\d)-(\d\d)')


def load_units(name):
    spec = importlib.util.spec_from_file_location(name[:-3], HERE / name)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def frame_time(url):
    match = FILE_TIME.search(url)
    if not match:
        raise ValueError(f'no timestamp in demod file name: {url}')
    day, hour, minute, second = match.groups()
    return f'{day}T{hour}:{minute}:{second}Z'


def fitter_text(payload):
    """Printable text of a fitter-message payload, trailing padding cut."""
    text = payload.rstrip(b'\x00').decode('ascii', errors='replace')
    return text.rstrip('.').rstrip()


def decode_frame(sat, units, frame):
    data = bytes.fromhex(frame['frame_hex'])
    struct = getattr(decoder, sat['decoder']).from_bytes(data)
    raw = decoder.get_fields(struct)
    record = {
        'raw': raw,
        'value': {
            k: units.convert(k, v)
            for k, v in raw.items()
        },
    }
    kind = raw['payload_kind']
    if kind == 'high_resolution':
        record['high_resolution'] = [{
            k: getattr(s, k)
            for k in ('sun_sensor_x_plus', 'sun_sensor_y_plus',
                      'sun_sensor_y_minus', 'sun_sensor_z_plus',
                      'sun_sensor_z_minus', 'total_photo_current',
                      'battery_voltage')
        } for s in struct.payload.samples]
    elif kind == 'fitter_message':
        record['fitter_text'] = fitter_text(struct.payload)
    return record


def provenance(frame, index, decoded, credit):
    return {
        'index':
        index,
        'time':
        frame_time(frame['payload_demod_url']),
        'observation_id':
        frame['observation_id'],
        'observation_url':
        frame['observation_url'],
        'observation_start':
        frame['start'],
        'station_id':
        frame['station_id'],
        'station_name':
        frame['station_name'],
        'observer':
        frame['observer'],
        'demod_file':
        frame['payload_demod_url'],
        'frame_hex':
        frame['frame_hex'],
        'frame_type':
        decoded['raw']['frame_type'],
        'payload_kind':
        decoded['raw']['payload_kind'],
        'credit': (f'{credit} Received by station {frame["station_name"]} '
                   f'(observation {frame["observation_id"]}).'),
    }


def build(frames_doc):
    sat = SATELLITES[frames_doc['norad_cat_id']]
    units = load_units(sat['units'])
    frames = sorted(frames_doc['frames'],
                    key=lambda f: frame_time(f['payload_demod_url']))
    decoded = [decode_frame(sat, units, f) for f in frames]
    fields = list(decoded[0]['raw'])
    prov = [
        provenance(f, i, d, frames_doc['credit'])
        for i, (f, d) in enumerate(zip(frames, decoded))
    ]
    last = len(decoded) - 1
    return {
        'schema':
        1,
        'satellite': {
            'norad_cat_id': frames_doc['norad_cat_id'],
            'id': sat['id'],
            'name': sat['name'],
            'spec': sat['spec'],
            'hr_sample_period_s': sat['hr_sample_period_s'],
        },
        'source':
        frames_doc['source'],
        'licence':
        frames_doc['licence'],
        'credit':
        frames_doc['credit'],
        'fields': {
            f: units.describe(f)
            for f in fields
        },
        'latest': {
            f: {
                'value': decoded[last]['value'][f],
                'raw': decoded[last]['raw'][f],
                'frame': last,
            }
            for f in fields
        },
        # One entry per frame, aligned with 'frames'.
        'series': {
            f: [d['value'][f] for d in decoded]
            for f in fields
        },
        'high_resolution': [{
            'frame': i,
            'samples': d['high_resolution']
        } for i, d in enumerate(decoded) if 'high_resolution' in d],
        'fitter_messages': [{
            'frame': i,
            'text': d['fitter_text']
        } for i, d in enumerate(decoded) if 'fitter_text' in d],
        'frames':
        prov,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--frames', type=pathlib.Path, required=True)
    parser.add_argument('--out', type=pathlib.Path, required=True)
    args = parser.parse_args()
    doc = build(json.loads(args.frames.read_text(encoding='utf-8')))
    args.out.mkdir(parents=True, exist_ok=True)
    out = args.out / f'{doc["satellite"]["id"]}.json'
    out.write_text(json.dumps(doc, indent=1) + '\n', encoding='utf-8')
    print(f'{out}: {len(doc["frames"])} frames, {len(doc["fields"])} fields')


if __name__ == '__main__':
    main()
