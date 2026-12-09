#!/usr/bin/env python3
"""ROBUSTA-3A: score a fixed field layout against every dashboard snapshot.

For reports/robusta3a.md. robusta3a_check.py search finds candidates; this
takes ONE hypothesis per dashboard field (LAYOUT below: subsystem, item
offset, type, scale) and, for each dashboard snapshot (both panes), finds
the SatNOGS beacon nearest in TTC tx-counter terms and prints decoded vs
dashboard. gap = dashboard tx - beacon tx: 0 means the same transmission
(exact pair); the counter rises by 2 per beacon.

A field is reported as proven only from gap-0 pairs, or, for a field that
stays put between beacons (counters of resets, files, commands, faults),
from pairs within --slow-gap.

Usage: robusta3a_verify.py FRAMES.json... --dash out/robusta3a/dash.jsonl
"""

import argparse
import collections
import json
import pathlib
import struct
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import robusta3a_check as rc  # noqa: E402

FMT = {'u1': 'B', 'i1': 'b', 'u2': 'H', 's2': 'h'}
NO_SUN = 0x8000      # shown by the dashboard as -100.0
GYRO = (0.007781, 0.5)   # (scale, raw offset): value = (raw + offset) * scale
MAG = (0.122072, 0.5)    # 24/24 for k in [0.1220695, 0.1220764], offset 0.45-0.55


def physical(raw, scale):
    """Apply a LAYOUT scale: a plain factor, or a (factor, raw offset) pair."""
    if isinstance(scale, tuple):
        k, off = scale
        return (raw + off) * k
    return raw * scale


# name: (subsystem id, item offset, type, scale, slow, ham key, csum key)
LAYOUT = {
    'obdh_sched_cmds': (1, 7, 'u2', 1, True, 'OBDH.NB_OF_SCHEDULED_CMD', 'OBDH.NB_OF_SCHEDULED_CMD'),
    'obdh_resets': (1, 10, 'u2', 1, True, 'OBDH.NB_OF_RESET', 'OBDH.NB_OF_RESET'),
    'obdh_fat0_free': (1, 13, 'u1', 1, True, 'OBDH.FAT0_FREE_SPACE', 'OBDH.FAT0_FREE_SPACE'),
    'obdh_fat1_free': (1, 15, 'u1', 1, True, 'OBDH.FAT1_FREE_SPACE', 'OBDH.FAT1_FREE_SPACE'),
    # 2026-12-07, 8 tx-gap-0 pairs: point_err was off by a constant 0.1820 and
    # mag by 0.8193 on every pair, so only the scale was wrong. The dashboard
    # shows the MIDDLE of each quantisation bin, (raw + 0.5) * k, for mag and
    # gyro. point_err is a plain scale 0.00549325 deg (a hair over 180/32768;
    # the 30435 pair pins it to [0.00549323, 0.00549326]). mag k ~ 1/8.192 (least-squares over
    # 24 points gives 1/8.19207, offset 0.478), gyro k = 0.007781 (fit over 24
    # points, raw -35..188; no clean constant found for it).
    'adcs_point_err': (2, 7, 'u2', 0.00549325, False, 'ADCS.ADCS_POINT_ERR', 'ADCS.POINT_ERR'),
    'adcs_gyro_x': (2, 10, 's2', GYRO, False, 'ADCS.ADCS_GYRO_MEAS.ADCS_GYRO_MEAS_X', 'ADCS.GYRO_MEAS.ADCS_GYRO_MEAS_X'),
    'adcs_gyro_y': (2, 12, 's2', GYRO, False, 'ADCS.ADCS_GYRO_MEAS.ADCS_GYRO_MEAS_Y', 'ADCS.GYRO_MEAS.ADCS_GYRO_MEAS_Y'),
    'adcs_gyro_z': (2, 14, 's2', GYRO, False, 'ADCS.ADCS_GYRO_MEAS.ADCS_GYRO_MEAS_Z', 'ADCS.GYRO_MEAS.ADCS_GYRO_MEAS_Z'),
    'adcs_mag_x': (2, 17, 's2', MAG, False, 'ADCS.ADCS_MAG_MEAS.ADCS_MAG_MEAS_X', 'ADCS.MAG_MEAS.ADCS_MAG_MEAS_X'),
    'adcs_mag_y': (2, 19, 's2', MAG, False, 'ADCS.ADCS_MAG_MEAS.ADCS_MAG_MEAS_Y', 'ADCS.MAG_MEAS.ADCS_MAG_MEAS_Y'),
    'adcs_mag_z': (2, 21, 's2', MAG, False, 'ADCS.ADCS_MAG_MEAS.ADCS_MAG_MEAS_Z', 'ADCS.MAG_MEAS.ADCS_MAG_MEAS_Z'),
    'adcs_rw1_rpm': (2, 37, 's2', 1, False, 'ADCS.ADCS_RW_SPEED_MEAS.wheel_speed_nb_1', 'ADCS.RW_SPEED_MEAS.wheel_speed_nb_1'),
    'adcs_rw2_rpm': (2, 39, 's2', 1, False, 'ADCS.ADCS_RW_SPEED_MEAS.wheel_speed_nb_2', 'ADCS.RW_SPEED_MEAS.wheel_speed_nb_2'),
    'adcs_rw3_rpm': (2, 41, 's2', 1, False, 'ADCS.ADCS_RW_SPEED_MEAS.wheel_speed_nb_3', 'ADCS.RW_SPEED_MEAS.wheel_speed_nb_3'),
    'adcs_resets': (2, 44, 'u2', 1, True, 'ADCS.NB_OF_RESET', 'ADCS.NB_OF_RESET'),
    'adcs_som_temp': (2, 47, 'i1', 1, False, 'ADCS.SOM_TEMPERATURE', 'ADCS.SOM_TEMPERATURE'),
    'eps_bms_voltage': (3, 1, 'u2', 1, False, None, 'EPS.BMS_VOLTAGE'),
    'eps_bms_current': (3, 4, 's2', 1, False, None, 'EPS.BMS_CURRENT'),
    'eps_dod': (3, 7, 'u1', 1, False, 'EPS.DOD', 'EPS.BMS_DOD'),
    'eps_sp_x_voltage': (3, 9, 'u2', 1, False, 'EPS.EPS_CONTROL_SP_MEAS.SP_X_VOLTAGE', 'EPS.CONTROL_SP_MEAS.SP_X_VOLTAGE'),
    'eps_sp_y_voltage': (3, 11, 'u2', 1, False, 'EPS.EPS_CONTROL_SP_MEAS.SP_Y_VOLTAGE', 'EPS.CONTROL_SP_MEAS.SP_Y_VOLTAGE'),
    'eps_bus_voltage': (3, 22, 'u2', 1, False, 'EPS.VOLTAGE', 'EPS.DISTRIB_MAIN_POWER_BUS_VOLTAGE_MEAS'),
    # ham pane EPS.CURRENT (176/188 while the beacon reads 369-825) is some
    # other sensor, not this field; csum pane matches 3/3 at tx gap 0.
    'eps_bus_current': (3, 25, 's2', 1, False, None, 'EPS.DISTRIB_MAIN_POWER_BUS_CURRENT_MEAS'),
    'eps_heater_bat_1': (3, 28, 'i1', 1, False, 'EPS.EPS_HEATER_THERMAL_CTL_SENSORS_BAT.MEAS_1', 'EPS.HEATER_THERMAL_CTL_SENSORS_BAT.MEAS_1'),
    'eps_heater_bat_2': (3, 29, 'i1', 1, False, 'EPS.EPS_HEATER_THERMAL_CTL_SENSORS_BAT.MEAS_2', 'EPS.HEATER_THERMAL_CTL_SENSORS_BAT.MEAS_2'),
    'eps_heater_rw_1': (3, 31, 'i1', 1, False, 'EPS.EPS_HEATER_THERMAL_CTL_SENSORS_RW.MEAS_1', 'EPS.HEATER_THERMAL_CTL_SENSORS_RW.MEAS_1'),
    'eps_heater_rw_2': (3, 32, 'i1', 1, False, 'EPS.EPS_HEATER_THERMAL_CTL_SENSORS_RW.MEAS_2', 'EPS.HEATER_THERMAL_CTL_SENSORS_RW.MEAS_2'),
    'eps_heater_sband_1': (3, 34, 'i1', 1, False, 'EPS.EPS_HEATER_THERMAL_CTL_SENSORS_SBAND.MEAS_1_CONT', 'EPS.HEATER_THERMAL_CTL_SENSORS_SBAND.MEAS_1_CONT'),
    'eps_heater_sband_2': (3, 35, 'i1', 1, False, 'EPS.EPS_HEATER_THERMAL_CTL_SENSORS_SBAND.MEAS_2_ANT', 'EPS.HEATER_THERMAL_CTL_SENSORS_SBAND.MEAS_2_ANT'),
    'eps_resets': (3, 48, 'u2', 1, True, 'EPS.NB_OF_RESET', 'EPS.NB_OF_RESET'),
    'ttc_radio_rx': (4, 1, 'u2', 1, True, 'TTC.TTC_NET_STATUS.TTC_RADIO_RX_PKT_CNTR', 'TTC.NET_STATUS.TTC_RADIO_RX_PKT_CNTR'),
    'ttc_radio_tx': (4, 3, 'u2', 1, False, 'TTC.TTC_NET_STATUS.TTC_RADIO_TX_PKT_CNTR', 'TTC.NET_STATUS.TTC_RADIO_TX_PKT_CNTR'),
    'ttc_can_rx': (4, 5, 'u2', 1, False, 'TTC.TTC_NET_STATUS.TTC_CAN_RX_PKT_CNTR', 'TTC.NET_STATUS.TTC_CAN_RX_PKT_CNTR'),
    'ttc_can_tx': (4, 7, 'u2', 1, False, 'TTC.TTC_NET_STATUS.TTC_CAN_TX_PKT_CNTR', 'TTC.NET_STATUS.TTC_CAN_TX_PKT_CNTR'),
    'ttc_crc_fail': (4, 9, 'u2', 1, True, 'TTC.TTC_NET_STATUS.TTC_RADIO_RX_PKT_CRC_FAIL_CNTR', 'TTC.NET_STATUS.TTC_RADIO_RX_PKT_CRC_FAIL_CNTR'),
    'ttc_format_fail': (4, 11, 'u2', 1, True, 'TTC.TTC_NET_STATUS.TTC_RADIO_RX_PKT_FORMAT_FAIL', 'TTC.NET_STATUS.TTC_RADIO_RX_PKT_FORMAT_FAIL'),
    'ttc_pa_temp': (4, 14, 'i1', 1, False, 'TTC.TEMP_PA', 'TTC.RADIO_TEMP'),
    'ttc_som_temp': (4, 16, 'i1', 1, False, 'TTC.SOM_TEMPERATURE', 'TTC.SOM_TEMPERATURE'),
    'ttc_resets': (4, 21, 'u2', 1, True, 'TTC.NB_OF_RESET', 'TTC.NB_OF_RESET'),
    'mctl_som_temp': (11, 4, 'i1', 1, False, 'MISSION_CTL.SOM_TEMPERATURE', 'MISSION_CTL.SOM_TEMPERATURE'),
    'mctl_resets': (11, 8, 'u2', 1, True, 'MISSION_CTL.NB_OF_RESET', 'MISSION_CTL.NB_OF_RESET'),
}

# EPS items of the 223-byte beacon (from 2026-12-07 ~17:31Z, block 59 -> 63
# bytes): a new 0x0e u2 item after DOD shifts the rest by 3, and the tail
# grew by one byte, so the reset counter moved by 4. Offsets for the 53-byte
# (219-byte beacon) EPS items stay in LAYOUT.
EPS_ITEMS_219, EPS_ITEMS_223 = 53, 57
EPS_OFF_223 = {
    'eps_bms_voltage': 1, 'eps_bms_current': 4, 'eps_dod': 7,
    'eps_sp_x_voltage': 12, 'eps_sp_y_voltage': 14,
    'eps_bus_voltage': 25, 'eps_bus_current': 28,
    'eps_heater_bat_1': 31, 'eps_heater_bat_2': 32,
    'eps_heater_rw_1': 34, 'eps_heater_rw_2': 35,
    'eps_heater_sband_1': 37, 'eps_heater_sband_2': 38, 'eps_resets': 52,
}


def item_offset(bl, name, sid, off):
    """LAYOUT offset, or the 223-byte EPS offset when the EPS block is 57
    item bytes; None when the EPS block has neither known length."""
    if sid != 3 or sid not in bl:
        return off
    n = len(bl[sid][2])
    if n == EPS_ITEMS_219:
        return off
    if n == EPS_ITEMS_223:
        return EPS_OFF_223.get(name)
    return None


def decode(bl, sid, off, typ, scale):
    if sid not in bl:
        return None
    items = bl[sid][2]
    size = struct.calcsize(FMT[typ])
    if off + size > len(items):
        return None
    return struct.unpack('>' + FMT[typ], items[off:off + size])[0] * scale


MAX_PAIR_S = 86400
# A csum pane carries the onboard measurement time. At every true gap-0 pair
# it equals one of the beacon's block clocks to the second (8/8 csum gap-0 panes); on
# 2026-12-07 19:11:36Z a csum pane showed tx 4799 while its ADCS values
# (wheels, gyro, mag) were those of a later beacon and its time sat 9-17 s
# from every block clock of beacon 4799. Such a pane is not that beacon.
SAME_BEACON_S = 2


def same_beacon(snap, bl):
    """False for a csum pane whose measurement time matches no block clock."""
    if snap['pane'] != 'csum':
        return True
    return min(abs(snap['t'] - unix) for _, unix, _ in bl.values()) <= SAME_BEACON_S


def nearest(frames, snap):
    want = next((rc.numeric(snap['vals'][k])[0] for k in rc.TX_KEYS
                 if k in snap['vals']), None)
    # the u16 tx counter wraps about weekly, so only beacons within a day
    # of the snapshot can carry the same count
    beacons = [f for f in frames if rc.is_beacon(f) and rc.frame_tx(f) is not None
               and abs(f['t'] - snap['t']) < MAX_PAIR_S]
    if want is None or not beacons:
        return None, None
    f = min(beacons, key=lambda f: (abs(rc.frame_tx(f) - want), abs(f['t'] - snap['t'])))
    return f, int(want - rc.frame_tx(f))


def score(frames, snaps, slow_gap, verbose):
    tally = collections.defaultdict(lambda: [0, 0])     # name: [match, n]
    for s in snaps:
        f, gap = nearest(frames, s)
        if f is None:
            continue
        bl = rc.blocks(f['b'])
        same = same_beacon(s, bl)
        if verbose:
            print(f"\n{s['pane']} {rc_time(s['t'])}  beacon {f['time']} {f['station']}"
                  f"  tx gap {gap}")
        for name, (sid, off, typ, scale, slow, hk, ck) in LAYOUT.items():
            key = hk if s['pane'] == 'ham' else ck
            got = rc.numeric(s['vals'].get(key or '', '') or '')
            if got is None:
                continue
            want, dec = got
            off = item_offset(bl, name, sid, off)
            raw = None if off is None else decode(bl, sid, off, typ, 1)
            if raw is None:
                continue
            val = physical(raw, scale)
            ok = abs(val - want) <= 0.5 * 10 ** -dec + 1e-9
            usable = ((gap == 0 and same) or (slow and abs(gap) <= slow_gap))
            if usable:
                tally[name][0] += ok
                tally[name][1] += 1
            if verbose:
                print(f"  {'OK ' if ok else '   '}{name:20s} frame {val:g}  dash {want:g}"
                      f"{'' if usable else '  (not same beacon)'}")
    return tally


def rc_time(t):
    import datetime
    return datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime(
        '%Y-%m-%dT%H:%M:%SZ')


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('frames', nargs='+')
    ap.add_argument('--dash', default='out/robusta3a/dash.jsonl')
    ap.add_argument('--slow-gap', type=int, default=40,
                    help='max |tx gap| at which slow fields still count')
    ap.add_argument('-q', action='store_true', help='summary only')
    ap.add_argument('--json')
    a = ap.parse_args()
    frames = rc.load_frames(a.frames)
    snaps = rc.load_dash(a.dash)
    tally = score(frames, snaps, a.slow_gap, not a.q)
    print('\nfield: matches / usable pairs')
    for name in LAYOUT:
        m, n = tally.get(name, (0, 0))
        print(f'  {name:20s} {m}/{n}')
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(dict(tally), indent=1))


if __name__ == '__main__':
    main()
