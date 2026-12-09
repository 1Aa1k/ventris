#!/usr/bin/env python3
"""Write grafana/dashboards/suomi-100.json in the FUNcube-1 panel style.

Reuses the panel builders of build_dashboard.py. Suomi 100 has no published
calibration or unit (telemetry/suomi100_units.py), so every channel is a raw
count as transmitted and every panel title says so.

Usage: python3 grafana/build_suomi100_dashboard.py
"""

import importlib.util
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'grafana' / 'dashboards' / 'suomi-100.json'


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = _load('grafana/build_dashboard.py', 'build_dashboard')
U = _load('telemetry/suomi100_units.py', 'suomi100_units')
SRC = ('Raw values exactly as transmitted; no scaling or unit is published. '
       'Layout: ' + U.GRSAT_FILE)


def rng(prefix, n):
    return [f'{prefix}_{i}' for i in range(1, n + 1)]


def stat_row():
    pos = lambda i: {'h': 4, 'w': 4, 'x': 4 * i, 'y': 0}  # noqa: E731
    return [
        B.stat(1, 'Last heard', B.last_query('csp_priority'), pos(0),
               '/^Time$/', unit='dateTimeAsIso',
               description='Time of the newest frame in the database.'),
        B.stat(2, 'Station', B.last_query('csp_priority', ', "station"'),
               pos(1), '/^station$/',
               description='SatNOGS station that received the newest frame.'),
        B.stat(3, 'Frames today',
               'SELECT count("csp_priority") FROM "$suid" WHERE $timeFilter',
               pos(2), '/^count$/', time_from='now/d',
               description=('CRC-verified frames stored since 00:00 UTC '
                            'today.')),
        B.stat(4, 'Battery raw', B.last_query('b0_eps_batt_v'), pos(3),
               '/^last$/',
               description=('Battery voltage channel as transmitted. No '
                            'calibration is published, so no volts.')),
        B.stat(5, 'Battery mode', B.last_query('b0_eps_batt_mode'), pos(4),
               '/^last$/',
               description=('EPS battery mode code as transmitted; its '
                            'meaning is not published.')),
        B.stat(6, 'Boots', B.last_query('b1_eps_boot_count'), pos(5),
               '/^last$/',
               description='EPS boot counter in the newest beacon 1 frame.'),
    ]


def ts_panels():
    w, h = 12, 9
    pos = lambda c, r: {'h': h, 'w': w, 'x': c * w, 'y': 4 + r * h}  # noqa
    e = 'b0_eps_'
    return [
        B.timeseries(10, 'EPS voltages (beacon 0)',
                     [e + 'batt_v'] + rng(e + 'pv_v', 3), pos(0, 0), SRC),
        B.timeseries(11, 'EPS solar and battery currents (beacon 0)',
                     rng(e + 'pv_cur', 3) + [e + 'batt_in_cur',
                                             e + 'batt_out_cur'],
                     pos(1, 0), SRC),
        B.timeseries(12, 'EPS output currents (beacon 0)',
                     rng(e + 'output_cur', 7), pos(0, 1), SRC),
        B.timeseries(13, 'EPS temperatures (beacon 0)', rng(e + 'temp', 6),
                     pos(1, 1), SRC),
        B.timeseries(14, 'COM radio levels (beacon 0)',
                     ['b0_com_rssi', 'b0_com_rferr', 'b0_com_rssi_bgnd'],
                     pos(0, 2), SRC),
        B.timeseries(15, 'COM temperatures (beacon 0)',
                     rng('b0_com_temp', 2), pos(1, 2), SRC),
        B.timeseries(16, 'OBC currents (beacon 0)', rng('b0_obc_cur', 6),
                     pos(0, 3), SRC),
        B.timeseries(17, 'OBC temperatures (beacon 0)',
                     rng('b0_obc_temp', 2), pos(1, 3), SRC),
        B.timeseries(18, 'Boot counters (beacon 1)',
                     ['b1_eps_boot_count', 'b1_com_boot_count',
                      'b1_obc_boot_count'], pos(0, 4), SRC),
        B.timeseries(19, 'COM traffic counters (beacon 1)',
                     ['b1_com_total_tx_count', 'b1_com_total_rx_count'],
                     pos(1, 4), SRC),
    ]


CREDIT = """**Data:** [SatNOGS Network](https://network.satnogs.org/) \
observations of Suomi 100 (NORAD 43804), CC BY-SA. Every point is tagged \
with the observation id and the station that received it, and is stamped \
with the time of the observation, not the satellite's own clock (which \
reads year 2068).

**Decoding:** the Suomi 100 ksy decoder in this repository, written from \
the [gr-satellites suomi100 parser]({grsat}) (GPL-3.0-or-later). Frames \
whose CSP CRC32C does not verify are skipped and counted, never decoded.

**Units:** none. No calibration or unit is published for this satellite, so \
every value is a raw count as transmitted.
"""


def credit_panel():
    return {
        'id': 21, 'type': 'text', 'title': 'Data source and credit',
        'gridPos': {'h': 6, 'w': 24, 'x': 0, 'y': 49},
        'options': {'mode': 'markdown',
                    'content': CREDIT.format(grsat=U.GRSAT_FILE)},
    }


def dashboard():
    return {
        'uid': 'suomi-100', 'title': 'Suomi 100', 'tags': ['satnogs'],
        'timezone': 'utc', 'editable': False, 'schemaVersion': 39,
        'refresh': '5m', 'time': {'from': 'now-7d', 'to': 'now'},
        'templating': {'list': [{
            'name': 'suid', 'type': 'constant', 'hide': 2,
            'query': '43804', 'skipUrlSync': False,
            'current': {'text': '43804', 'value': '43804'},
        }]},
        'panels': stat_row() + ts_panels() + [credit_panel()],
    }


def main():
    OUT.write_text(json.dumps(dashboard(), indent=1) + '\n')
    print(f'{OUT}: {len(dashboard()["panels"])} panels')


if __name__ == '__main__':
    main()
