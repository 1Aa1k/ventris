#!/usr/bin/env python3
"""Add an independent decode of each FUNcube-1 fixture frame to the fixture.

Oracle: gr-satellites, python/telemetry/funcube.py by Daniel Estevez,
SPDX-License-Identifier GPL-3.0-or-later (repository LICENSE: GPL-3.0,
https://github.com/daniestevez/gr-satellites/blob/main/LICENSE).
Pinned to commit GRSAT_COMMIT; the file is downloaded, not vendored here.

gr-satellites applies calibration adapters to some channels. The ksy emits
raw counts, so the adapters' _decode is replaced with identity before
parsing: the comparison is then about bit layout only, which is what the
ksy defines. Needs `construct` (pip install construct).

Usage:
  crosscheck_funcube1.py --fixture tests/fixtures/funcube1_frames.json \
      --cache .cache/grsat
"""

import argparse
import importlib.util
import json
import pathlib
import urllib.request

GRSAT_COMMIT = 'ce0571b0efa6b5d76951c55a0300af81cd518600'
GRSAT_URL = ('https://raw.githubusercontent.com/daniestevez/gr-satellites/'
             f'{GRSAT_COMMIT}/python/telemetry/funcube.py')

DATA_VALID = ['asib', 'eps', 'pa', 'rf', 'mse', 'ants_bus_b', 'ants_bus_a']
PAYLOAD_KINDS = {
    'WO': 'whole_orbit',
    'HR': 'high_resolution',
    'FM': 'fitter_message'
}
HR_SUN = ['x_plus', 'y_plus', 'y_minus', 'z_plus', 'z_minus']


def load_grsat(cache, raw):
    """Import the pinned funcube.py; raw=True disables its calibration."""
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / f'funcube_{GRSAT_COMMIT[:12]}.py'
    if not path.exists():
        with urllib.request.urlopen(GRSAT_URL, timeout=60) as resp:
            path.write_bytes(resp.read())
    name = 'grsat_funcube_raw' if raw else 'grsat_funcube_eng'
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not raw:
        return mod
    import construct  # pylint: disable=import-outside-toplevel
    for obj in vars(mod).values():
        # Only adapters defined in funcube.py: its star import also puts
        # construct's own Enum etc. in vars(), which must stay intact.
        if (isinstance(obj, type) and issubclass(obj, construct.Adapter)
                and obj.__module__ == mod.__name__
                and obj.__name__ != 'FrameTypeAdapter'):
            obj._decode = lambda self, o, c, p=None: o
    return mod


def flatten(parsed):
    """Map a gr-satellites parse onto the ksy field names."""
    eps, bob, rf = parsed.realtime.eps, parsed.realtime.bob, parsed.realtime.rf
    pa, ants, sw = parsed.realtime.pa, parsed.realtime.ants, parsed.realtime.sw
    out = {
        'sat_id': parsed.header.satid.intvalue,
        'frame_type': parsed.header.frametype.intvalue,
        'total_photo_current': eps.photocurrent,
        'battery_voltage': eps.batteryvoltage,
        'total_system_current': eps.systemcurrent,
        'reboot_count': eps.rebootcount,
        'eps_software_errors': eps.softwareerrors,
        'battery_temp': eps.batterytemp,
        'latch_up_count_5v1': eps.latchupcount5v,
        'latch_up_count_3v3_1': eps.latchupcount3v3,
        'reset_cause': eps.resetcause,
        'power_point_tracking_mode': eps.MPPTmode,
        'sun_sensor_x_plus': bob.sunsensor[0],
        'sun_sensor_y_plus': bob.sunsensor[1],
        'sun_sensor_z_plus': bob.sunsensor[2],
        'solar_panel_temp_x_plus': bob['paneltempX+'],
        'solar_panel_temp_x_minus': bob['paneltempX-'],
        'solar_panel_temp_y_plus': bob['paneltempY+'],
        'solar_panel_temp_y_minus': bob['paneltempY-'],
        'bus_3v3_voltage': bob['3v3voltage'],
        'bus_3v3_current': bob['3v3current'],
        'bus_5v_voltage': bob['5voltage'],
        'rx_doppler': rf.rxdoppler,
        'rx_rssi': rf.rxrssi,
        'rf_temperature': rf.temp,
        'rx_current': rf.rxcurrent,
        'tx_current_3v3': rf.tx3v3current,
        'tx_current_5v': rf.tx5vcurrent,
        'pa_reverse_power': pa.revpwr,
        'pa_forward_power': pa.fwdpwr,
        'pa_board_temperature': pa.boardtemp,
        'pa_board_current': pa.boardcurr,
        'ants_temp_0': ants.temp[0],
        'ants_temp_1': ants.temp[1],
        'sequence_number': sw.seqnumber,
        'dtmf_command_count': sw.dtmfcmdcount,
        'dtmf_last_command': sw.dtmflastcmd,
        'dtmf_command_success': sw.dtmfcmdsuccess,
        'in_eclipse_mode': sw.eclipse,
        'in_safe_mode': sw.safemode,
        'hardware_abf': sw.hwabf,
        'software_abf': sw.swabf,
        'deployment_wait_at_next_boot': sw.deploymentwait,
    }
    for i in range(3):
        out[f'photo_voltage_{i + 1}'] = eps.photovoltage[i]
        out[f'boost_converter_temp_{i + 1}'] = eps.boostconvertertemp[i]
    for i in range(4):
        out[f'ants_deployment_{i}'] = ants.deployment[i]
    for i, name in enumerate(DATA_VALID):
        out[f'data_valid_{name}'] = sw.datavalid[i]
    out['payload_kind'] = PAYLOAD_KINDS[parsed.header.frametype[:2]]
    if parsed.header.frametype[:2] == 'HR':
        out['high_resolution'] = [
            dict(
                {
                    f'sun_sensor_{n}': s.sunsensor[i]
                    for i, n in enumerate(HR_SUN)
                },
                total_photo_current=s.photocurrent,
                battery_voltage=s.batteryvoltage) for s in parsed.payload
        ]
    return {
        k: (v if isinstance(v, (list, bool, str, float)) else int(v))
        for k, v in out.items()
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fixture', type=pathlib.Path, required=True)
    ap.add_argument('--cache', type=pathlib.Path, required=True)
    args = ap.parse_args()
    # Two separate imports: one with gr-satellites' calibration replaced by
    # identity (bit layout check), one untouched (engineering units check).
    mod_raw = load_grsat(args.cache, raw=True)
    mod_eng = load_grsat(args.cache, raw=False)
    fixture = json.loads(args.fixture.read_text())
    for frame in fixture['frames']:
        data = bytes.fromhex(frame['frame_hex'])
        frame['grsat_raw'] = flatten(mod_raw.Frame.parse(data))
        eng = flatten(mod_eng.Frame.parse(data))
        eng.pop('high_resolution', None)
        frame['grsat_eng'] = eng
    fixture['oracle'] = {
        'tool':
        'gr-satellites python/telemetry/funcube.py',
        'url':
        GRSAT_URL,
        'licence':
        'GPL-3.0-or-later',
        'note': ('grsat_raw: calibration adapters replaced by identity '
                 '(raw counts); grsat_eng: the file as published'),
    }
    args.fixture.write_text(json.dumps(fixture, indent=1) + '\n')
    print(f'oracle decode added to {len(fixture["frames"])} frames')


if __name__ == '__main__':
    main()
