#!/usr/bin/env python3
"""Write grafana/dashboards/funcube-1.json from the cited units table.

Layout copies the public SatNOGS dashboards (dashboard.satnogs.org, e.g.
Delfi-PQ uid O-wbcw1nk, UWE-4 uid fmJ8wnlmk): latest-value stat panels on
top, one time-series panel per subsystem below, InfluxQL against a
measurement named by the NORAD id held in a constant `suid` variable.

Units come only from telemetry/funcube1_units.py: a Grafana unit is set only
where UNITS cites one (the PA channels). A converted channel without a cited
unit says "unit not published"; everything else is labelled a raw count.

Usage: python3 grafana/build_dashboard.py
"""

import importlib.util
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'grafana' / 'dashboards' / 'funcube-1.json'
DS = {'type': 'influxdb', 'uid': 'satdecode-influx'}
GRAFANA_UNIT = {'mW': 'mwatt', 'mA': 'mamp'}  # Grafana's unit ids
# A pass is ~10 min of frames; break the line between passes.
PASS_GAP_MS = 15 * 60 * 1000


def _units():
    path = ROOT / 'telemetry' / 'funcube1_units.py'
    spec = importlib.util.spec_from_file_location('funcube1_units', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


U = _units()


def series_unit(field):
    """(grafana unit, label suffix) for a stored field name."""
    base = field[:-5] if field.endswith('_conv') else field
    if field.endswith('_conv'):
        if base in U.UNITS:
            unit = U.UNITS[base][0]
            return GRAFANA_UNIT[unit], unit
        return 'none', 'cited conversion, unit not published'
    return 'none', 'raw count'


def target(ref, field, alias):
    return {
        'refId': ref, 'datasource': DS, 'rawQuery': True,
        'resultFormat': 'time_series', 'alias': alias,
        'query': (f'SELECT mean("{field}") FROM "$suid" WHERE $timeFilter '
                  'GROUP BY time($__interval) fill(none)'),
    }


def timeseries(pid, title, fields, pos, description):
    units = {series_unit(f) for f in fields}
    if len(units) != 1:
        raise ValueError(f'{title}: mixed units {units}')
    unit, label = units.pop()
    refs = 'ABCDEFGHIJKLMNOP'
    return {
        'id': pid, 'type': 'timeseries', 'title': f'{title} ({label})',
        'description': description, 'datasource': DS, 'gridPos': pos,
        'targets': [target(refs[i], f, f.removesuffix('_conv'))
                    for i, f in enumerate(fields)],
        'fieldConfig': {
            'defaults': {
                'unit': unit,
                'custom': {
                    'drawStyle': 'line', 'lineWidth': 1, 'pointSize': 4,
                    'showPoints': 'always', 'spanNulls': False,
                    'insertNulls': PASS_GAP_MS, 'axisLabel': label,
                },
            },
            'overrides': [],
        },
        'options': {'legend': {'displayMode': 'list', 'placement': 'bottom'},
                    'tooltip': {'mode': 'multi'}},
    }


def stat(pid, title, query, pos, field_regex, unit='none', mappings=None,
         description='', time_from=None):
    panel = {
        'id': pid, 'type': 'stat', 'title': title, 'datasource': DS,
        'description': description, 'gridPos': pos,
        'targets': [{'refId': 'A', 'datasource': DS, 'rawQuery': True,
                     'resultFormat': 'table', 'query': query}],
        'fieldConfig': {'defaults': {
            'unit': unit, 'mappings': mappings or [],
            'color': {'mode': 'fixed', 'fixedColor': 'text'},
            'thresholds': {'mode': 'absolute',
                           'steps': [{'color': 'text', 'value': None}]},
        }, 'overrides': []},
        'options': {
            'reduceOptions': {'calcs': ['lastNotNull'], 'values': False,
                              'fields': field_regex},
            'textMode': 'value', 'colorMode': 'none', 'graphMode': 'none',
            'justifyMode': 'center',
        },
    }
    if time_from:
        panel['timeFrom'] = time_from
        panel['hideTimeOverride'] = True
    return panel


def last_query(field, extra=''):
    return f'SELECT last("{field}"){extra} FROM "$suid"'


def stat_row():
    pos = lambda i: {'h': 4, 'w': 4, 'x': 4 * i, 'y': 0}  # noqa: E731
    eclipse = [{'type': 'value', 'options': {
        '0': {'text': 'Sunlit', 'index': 0},
        '1': {'text': 'Eclipse', 'index': 1}}}]
    return [
        stat(1, 'Last heard', last_query('reboot_count'), pos(0),
             '/^Time$/', unit='dateTimeAsIso',
             description='Time of the newest frame in the database.'),
        stat(2, 'Station', last_query('reboot_count', ', "station"'),
             pos(1), '/^station$/',
             description='SatNOGS station that received the newest frame.'),
        stat(3, 'Frames today',
             'SELECT count("reboot_count") FROM "$suid" WHERE $timeFilter',
             pos(2), '/^count$/', time_from='now/d',
             description='Frames stored since 00:00 UTC today.'),
        stat(4, 'Battery raw', last_query('battery_voltage'), pos(3),
             '/^last$/',
             description=('Battery voltage channel as transmitted. AMSAT-UK '
                          'publishes no calibration for it, so no volts.')),
        stat(5, 'Sun/eclipse', last_query('in_eclipse_mode'), pos(4),
             '/^last$/', mappings=eclipse,
             description=('The satellite\'s own "in eclipse mode" flag '
                          '(spec section 4), in the newest frame.')),
        stat(6, 'Restarts', last_query('reboot_count'), pos(5),
             '/^last$/', description='EPS reboot counter, newest frame.'),
    ]


def ts_panels():
    w, h = 12, 9
    pos = lambda c, r: {'h': h, 'w': w, 'x': c * w, 'y': 4 + r * h}  # noqa
    conv = lambda *n: [f'{x}_conv' for x in n]  # noqa: E731
    src = 'Spec: ' + U.HANDBOOK + ' and the AMSAT-UK downlink spec.'
    cite = 'Conversions: ' + U.GRSAT_FILE
    return [
        timeseries(10, 'EPS', [
            'battery_voltage', 'photo_voltage_1', 'photo_voltage_2',
            'photo_voltage_3', 'total_photo_current', 'total_system_current'
        ], pos(0, 0), 'EPS channels exactly as transmitted. ' + src),
        timeseries(11, 'Bus voltages', conv('bus_3v3_voltage',
                                            'bus_5v_voltage'), pos(1, 0),
                   cite),
        timeseries(12, 'Temperatures', conv(
            'solar_panel_temp_x_plus', 'solar_panel_temp_x_minus',
            'solar_panel_temp_y_plus', 'solar_panel_temp_y_minus',
            'rf_temperature'), pos(0, 1), cite),
        timeseries(13, 'Temperatures', [
            'battery_temp', 'boost_converter_temp_1', 'boost_converter_temp_2',
            'boost_converter_temp_3', 'pa_board_temperature', 'ants_temp_0',
            'ants_temp_1'
        ], pos(1, 1), 'No published conversion for these channels. ' + src),
        timeseries(14, 'PA RF power', conv('pa_forward_power',
                                           'pa_reverse_power'), pos(0, 2),
                   cite + ' Unit (mW): ' + U.HANDBOOK),
        timeseries(15, 'PA current', conv('pa_board_current'), pos(1, 2),
                   cite + ' Unit (mA): ' + U.HANDBOOK),
        timeseries(16, 'RF board currents', conv(
            'rx_current', 'tx_current_3v3', 'tx_current_5v'), pos(0, 3),
                   cite),
        timeseries(17, 'Sun sensors', [
            'sun_sensor_x_plus', 'sun_sensor_y_plus', 'sun_sensor_z_plus'
        ], pos(1, 3), 'Real-time sun sensor channels. ' + src),
    ]


def fitter_table():
    return {
        'id': 20, 'type': 'table', 'title': 'Latest fitter messages',
        'datasource': DS, 'gridPos': {'h': 12, 'w': 24, 'x': 0, 'y': 40},
        'description': ('Text of fitter-message frames (frame types 14, 17 '
                        'and 18), newest first, with the receiving station.'),
        'targets': [{
            'refId': 'A', 'datasource': DS, 'rawQuery': True,
            'resultFormat': 'table',
            'query': ('SELECT "fitter_text", "station", "observation_id" '
                      'FROM "$suid" WHERE "fitter_text" != \'\' AND $timeFilter '
                      'ORDER BY time DESC '
                      'LIMIT 50'),
        }],
        'fieldConfig': {'defaults': {'unit': 'none'}, 'overrides': [
            {'matcher': {'id': 'byName', 'options': 'fitter_text'},
             'properties': [{'id': 'displayName', 'value': 'message'},
                            {'id': 'custom.cellOptions',
                             'value': {'type': 'auto', 'wrapText': True}}]},
            {'matcher': {'id': 'byName', 'options': 'Time'},
             'properties': [{'id': 'custom.width', 'value': 190}]},
            {'matcher': {'id': 'byName', 'options': 'station'},
             'properties': [{'id': 'custom.width', 'value': 200}]},
            {'matcher': {'id': 'byName', 'options': 'observation_id'},
             'properties': [{'id': 'custom.width', 'value': 130}]},
        ]},
        'options': {'showHeader': True, 'cellHeight': 'sm'},
    }


CREDIT = """**Data:** [SatNOGS Network](https://network.satnogs.org/) \
observations of FUNcube-1 (AO-73, NORAD 39444), CC BY-SA. Every point is \
tagged with the observation id and the station that received it.

**Decoding:** the FUNcube-1 ksy decoder in this repository, against the \
AMSAT-UK downlink spec.

**Units:** a value is converted only where a conversion is published \
([gr-satellites funcube.py]({grsat})). Only the PA power (mW) and PA \
current (mA) have a published unit ([FUNcube Handbook]({hb})). Everything \
else is a raw count as transmitted.
"""


def credit_panel():
    return {
        'id': 21, 'type': 'text', 'title': 'Data source and credit',
        'gridPos': {'h': 6, 'w': 24, 'x': 0, 'y': 52},
        'options': {'mode': 'markdown', 'content': CREDIT.format(
            grsat=U.GRSAT_FILE, hb=U.HANDBOOK)},
    }


def dashboard():
    return {
        'uid': 'funcube-1', 'title': 'FUNcube-1', 'tags': ['satnogs'],
        'timezone': 'utc', 'editable': False, 'schemaVersion': 39,
        'refresh': '5m', 'time': {'from': 'now-7d', 'to': 'now'},
        'templating': {'list': [{
            'name': 'suid', 'type': 'constant', 'hide': 2,
            'query': '39444', 'skipUrlSync': False,
            'current': {'text': '39444', 'value': '39444'},
        }]},
        'panels': (stat_row() + ts_panels() + [fitter_table(),
                                               credit_panel()]),
    }


def main():
    OUT.write_text(json.dumps(dashboard(), indent=1) + '\n')
    print(f'{OUT}: {len(dashboard()["panels"])} panels')


if __name__ == '__main__':
    main()
