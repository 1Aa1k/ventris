#!/usr/bin/env python3
"""Write grafana/dashboards/tigrisat.json in the FUNcube-1 panel style.

TIGRISAT (NORAD 40043). Layout reverse engineered from SatNOGS frames, see
reports/tigrisat-format.md. No scaling or unit is published for any field,
so every panel is a raw count; unidentified bytes keep their offset names.
Usage: python3 grafana/build_tigrisat_dashboard.py
"""

import importlib.util
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'grafana' / 'dashboards' / 'tigrisat.json'


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = _load('grafana/build_dashboard.py', 'build_dashboard')
U = _load('telemetry/tigrisat_units.py', 'tigrisat_units')
SRC = ('Raw value as transmitted. Byte layout reverse engineered from '
       'SatNOGS frames; evidence per field in ' + U.REPORT + '. No unit or '
       'scaling is published for this satellite, so none is applied.')
# Sensors and power blocks were downlinked 2017-2020 only; open wide.
TIME_FROM = 'now-10y'
WORDS_PER_PANEL = 13  # 49 power words in 4 panels (16 queries max each)


def ts(pid, title, fields, pos, desc=SRC):
    """Timeseries; every TIGRISAT field is a raw count."""
    panel = B.timeseries(pid, title, fields, pos, desc)
    # last(), not mean(): one interval can hold different blocks or status
    # states, and a mean of 0x13 and 0x33 or of 64 and 100 never existed.
    for t in panel['targets']:
        t['query'] = t['query'].replace('SELECT mean(', 'SELECT last(')
    labels = {U.FIELDS[f] for f in fields}
    if len(labels) != 1:
        raise ValueError(f'{title}: mixed units {labels}')
    label, unit = labels.pop()
    panel['title'] = f'{title} ({"raw count" if label == "raw" else label})'
    panel['fieldConfig']['defaults']['unit'] = unit
    panel['fieldConfig']['defaults']['custom']['axisLabel'] = label
    return panel


def stat_row():
    pos = lambda i: {'h': 4, 'w': 6, 'x': 6 * i, 'y': 0}  # noqa: E731
    return [
        B.stat(1, 'Last heard', B.last_query('payload_len'), pos(0),
               '/^Time$/', unit='dateTimeAsIso',
               description='Time of the newest frame in the database.'),
        B.stat(2, 'Station', B.last_query('payload_len', ', "station"'),
               pos(1), '/^station$/',
               description='SatNOGS station that received the newest frame.'),
        B.stat(3, 'Frames in range',
               'SELECT count("payload_len") FROM "$suid" WHERE $timeFilter',
               pos(2), '/^count$/',
               description='Decoded frames in the selected time range.'),
        B.stat(4, 'Last block', B.last_query('payload_len'), pos(3),
               '/^last$/', mappings=[{'type': 'value', 'options': {
                   str(n): {'text': f'{name} ({n} bytes)'}
                   for n, name in U.BLOCKS.items()}}],
               description='Payload length of the newest frame: 22 beacon, '
                           '64 status, 100 sensors, 152 power.'),
    ]


def ts_panels():
    w, h = 12, 9
    pos = lambda c, r: {'h': h, 'w': w, 'x': c * w, 'y': 4 + r * h}  # noqa
    st = lambda offs: [f'st_unknown_{o:02d}' for o in offs]  # noqa: E731
    pw = lambda offs: [f'pw_unknown_{o:02d}' for o in offs]  # noqa: E731
    words = U.POWER_WORDS
    return [
        ts(10, 'Gyroscope X Y Z', ['gyro_x', 'gyro_y', 'gyro_z'], pos(0, 0)),
        ts(11, 'Magnetometer X Y Z', ['magn_x', 'magn_y', 'magn_z'],
           pos(1, 0)),
        ts(12, 'Accelerometer X Y Z', ['accel_x', 'accel_y', 'accel_z'],
           pos(0, 1)),
        ts(13, 'CPU and FPGA temperature', ['temp_cpu_raw', 'temp_fpga_raw'],
           pos(1, 1)),
        ts(14, 'OBC clock date (year since 2000, month, day)',
           ['obc_year', 'obc_month', 'obc_day'], pos(0, 2)),
        ts(15, 'Block length per frame', ['payload_len'], pos(1, 2),
           'Payload bytes after the 16-byte AX.25 header: 22 beacon, '
           '64 status, 100 sensors, 152 power.'),
        ts(16, 'Status bytes 0-7', st(range(0, 8)), pos(0, 3)),
        ts(17, 'Status bytes 8-21', st(range(8, 22)), pos(1, 3)),
        ts(18, 'Status bytes 43, 47-49', st([43, 47, 48, 49]), pos(0, 4)),
        ts(19, 'Power header', pw([0] + list(range(4, 10))), pos(1, 4)),
    ] + [ts(pid, f'Power words {chunk[0]}-{chunk[-1]}', pw(chunk),
            pos(i % 2, 5 + i // 2))
         for i, (pid, chunk) in enumerate(zip(
             (20, 22, 23, 24),
             (words[i:i + WORDS_PER_PANEL]
              for i in range(0, len(words), WORDS_PER_PANEL))))]


CREDIT = """**Data:** [SatNOGS Network](https://network.satnogs.org/) \
observations of TIGRISAT (NORAD 40043), CC BY-SA 4.0. Every point is tagged \
with the observation id and the station that received it, and is stamped \
with the time of the demodulated frame.

**Decoding:** ksy/tigrisat.ksy in this repository, reverse engineered from \
those frames. No public byte layout exists; the evidence for every named \
field is in {report}. Sensor names follow the channel order shown by the \
DK3WN TIGRISAT decoder (OBC time, gyro, magnetometer, accelerometer, CPU \
and FPGA temperature) and were matched by value ranges and the OBC date.

**Units:** none. No scaling is published, so every value is the raw \
integer as sent. Status and power fields are not identified and keep \
their byte-offset names.

**When:** sensors and power blocks were heard 2017-2020; since 2020 the \
satellite sends only the beacon, status blocks and 1-byte frames.
"""


def credit_panel():
    return {
        'id': 21, 'type': 'text', 'title': 'Data source and credit',
        'gridPos': {'h': 9, 'w': 24, 'x': 0, 'y': 67},
        'options': {'mode': 'markdown',
                    'content': CREDIT.format(report=U.REPORT)},
    }


def dashboard():
    return {
        'uid': 'tigrisat', 'title': 'TIGRISAT', 'tags': ['satnogs'],
        'timezone': 'utc', 'editable': False, 'schemaVersion': 39,
        'refresh': '1h', 'time': {'from': TIME_FROM, 'to': 'now'},
        'templating': {'list': [{
            'name': 'suid', 'type': 'constant', 'hide': 2,
            'query': '40043', 'skipUrlSync': False,
            'current': {'text': '40043', 'value': '40043'},
        }]},
        'panels': stat_row() + ts_panels() + [credit_panel()],
    }


def main():
    OUT.write_text(json.dumps(dashboard(), indent=1) + '\n')
    print(f'{OUT}: {len(dashboard()["panels"])} panels')


if __name__ == '__main__':
    main()
