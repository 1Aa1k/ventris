#!/usr/bin/env python3
"""Write grafana/dashboards/monitor-4.json in the FUNcube-1 panel style.
UHF beacon and power-supply blocks, checked against SatsDecoder.
Usage: python3 grafana/build_monitor4_dashboard.py
"""

import importlib.util
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'grafana' / 'dashboards' / 'monitor-4.json'


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = _load('grafana/build_dashboard.py', 'build_dashboard')
U = _load('telemetry/monitor4_units.py', 'monitor4_units')
N_FRAMES = len(json.loads((ROOT / 'tests' / 'fixtures' /
                           'monitor4_frames.json').read_text())['frames'])
SRC = ('UHF beacon (0x4246) and power-supply (0xED21) blocks decoded by the '
       'ksy layout and checked field by field against SatsDecoder usp.py. '
       'Units as stated there. Layout: ' + U.KSY_FILE + ' Oracle: ' + U.ORACLE_URL)


def ts(pid, title, fields, pos, desc=SRC):
    """Timeseries with units from monitor4_units (all fields share one)."""
    panel = B.timeseries(pid, title, fields, pos, desc)
    labels = {U.FIELDS[f] for f in fields}
    if len(labels) != 1:
        raise ValueError(f'{title}: mixed units {labels}')
    label, unit = labels.pop()
    panel['title'] = f'{title} ({"raw count" if label == "raw" else label})'
    panel['fieldConfig']['defaults']['unit'] = unit
    panel['fieldConfig']['defaults']['custom']['axisLabel'] = label
    return panel


def stat_row():
    pos = lambda i: {'h': 4, 'w': 4, 'x': 4 * i, 'y': 0}  # noqa: E731
    return [
        B.stat(1, 'Last heard', B.last_query('uuhf'), pos(0), '/^Time$/',
               unit='dateTimeAsIso',
               description='Time of the newest frame in the database.'),
        B.stat(2, 'Station', B.last_query('uuhf', ', "station"'), pos(1),
               '/^station$/',
               description='SatNOGS station that received the newest frame.'),
        B.stat(3, 'Frames today',
               'SELECT count("uuhf") FROM "$suid" WHERE $timeFilter',
               pos(2), '/^count$/', time_from='now/d',
               description='Frames stored since 00:00 UTC today.'),
        B.stat(4, 'UHF voltage', B.last_query('uuhf'), pos(3), '/^last$/',
               unit='mvolt',
               description='uuhf, UHF voltage in mV per the ksy field doc.'),
        B.stat(5, 'UHF temperature', B.last_query('t_uhf'), pos(4),
               '/^last$/', unit='celsius',
               description='t_uhf, degree C per the ksy field doc.'),
        B.stat(6, 'UHF resets', B.last_query('nres_uhf'), pos(5), '/^last$/',
               description='nres_uhf, UHF reset counter.'),
    ]


def ts_panels():
    w, h = 12, 9
    pos = lambda c, r: {'h': h, 'w': w, 'x': c * w, 'y': 4 + r * h}  # noqa
    return [
        ts(10, 'UHF voltage', ['uuhf'], pos(0, 0)),
        ts(11, 'UHF temperatures', ['t_amp', 't_uhf'], pos(1, 0)),
        ts(12, 'UHF radio power', ['pf', 'pb'], pos(0, 1)),
        ts(13, 'UHF noise idle RSSI (negative)', ['rssi_idle'], pos(1, 1)),
        ts(14, 'UHF current', ['current_uhf'], pos(0, 2)),
        ts(15, 'UHF uptime', ['uptime_uhf'], pos(1, 2)),
        ts(16, 'UHF reset counter', ['nres_uhf'], pos(0, 3)),
        ts(17, 'UHF service flags', ['fl_uhf'], pos(1, 3)),
        ts(18, 'Uplink bitrate', ['rxbitrate'], pos(0, 4)),
        ts(19, 'Schedule executor',
           ['num_active_schedules', 'backup_sch_active',
            'reset_during_sch'], pos(1, 4)),
        ts(20, 'Battery voltage', ['uab'], pos(0, 5)),
        ts(22, 'Battery current (negative = discharging)', ['iab'],
           pos(1, 5)),
        ts(23, 'Solar panel voltage', ['usb1', 'usb2', 'usb3'], pos(0, 6)),
        ts(24, 'Solar panel current', ['isb1', 'isb2', 'isb3'], pos(1, 6)),
        ts(25, 'Battery temperatures',
           ['t1_pw_conv', 't2_pw_conv', 't3_pw_conv', 't4_pw_conv'],
           pos(0, 7)),
        ts(26, 'Channel currents',
           ['ich1', 'ich2', 'ich3', 'ich4', 'ich5'], pos(1, 7)),
        ts(27, 'Power system counters', ['reg_tel_id', 'nres_ps', 'fl_ps'],
           pos(0, 8)),
        ts(28, 'Power system flag bytes', ['flags1', 'flags2', 'flags3'],
           pos(1, 8)),
    ]


CREDIT = """**Data:** [SatNOGS Network](https://network.satnogs.org/) \
observations of Monitor-4 (NORAD 57182), CC BY-SA. Every point is tagged \
with the observation id and the station that received it, and is stamped \
with the time of the observation.

**Decoding:** the Sputnix USP ksy decoder in this repository \
([sputnixusp.ksy]({ksy}), satnogs-decoders, GPL-3.0-or-later). Every stored \
field of the UHF beacon (0x4246) and power-supply (0xED21) packets agrees \
exactly with a second, independent decoder, \
[SatsDecoder usp.py]({oracle}) (MIT, A. Baskikh), on all {n} test frames.

**Units:** as stated in that decoder's field comments (degree C, dBm, mV, \
mA, seconds). Battery temperatures are sent in hundredths of a degree and \
shown divided by 100. Everything else is a raw count as transmitted.

**Not shown:** the power-supply packet's own clock, which reads 2018 on \
every frame (unset), and the reserved byte.
"""


def credit_panel():
    return {
        'id': 21, 'type': 'text', 'title': 'Data source and credit',
        'gridPos': {'h': 9, 'w': 24, 'x': 0, 'y': 85},
        'options': {'mode': 'markdown',
                    'content': CREDIT.format(ksy=U.KSY_FILE, oracle=U.ORACLE_URL, n=N_FRAMES)},
    }


def dashboard():
    return {
        'uid': 'monitor-4', 'title': 'Monitor-4', 'tags': ['satnogs'],
        'timezone': 'utc', 'editable': False, 'schemaVersion': 39,
        'refresh': '5m', 'time': {'from': 'now-7d', 'to': 'now'},
        'templating': {'list': [{
            'name': 'suid', 'type': 'constant', 'hide': 2,
            'query': '57182', 'skipUrlSync': False,
            'current': {'text': '57182', 'value': '57182'},
        }]},
        'panels': stat_row() + ts_panels() + [credit_panel()],
    }


def main():
    OUT.write_text(json.dumps(dashboard(), indent=1) + '\n')
    print(f'{OUT}: {len(dashboard()["panels"])} panels')


if __name__ == '__main__':
    main()
