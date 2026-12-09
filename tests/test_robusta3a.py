"""
`pytest` testing framework file for ROBUSTA-3A (NORAD 60243)
Frames: tests/fixtures/robusta3a_frames.json, real frames from public SatNOGS
Network observations (CC BY-SA, credited per frame in the fixture), plus
snapshots of the CSUM public dashboard
(https://ddp.csum.umontpellier.fr/rob3a/public), built by
telemetry/robusta3a_fixture.py.
No ROBUSTA-3A layout is published. Only fields that reproduce the dashboard
are named (evidence: reports/robusta3a.md); these tests check them against
the dashboard and against things outside the frame (SatNOGS reception time,
the HK file names the satellite sends).
"""
import datetime
import functools
import json
import pathlib
import re

import pytest

from satnogsdecoders import decoder
from tests.shared_methods import check_type, load_objects

FIXTURE = pathlib.Path(__file__).resolve().parent / 'fixtures' / \
    'robusta3a_frames.json'
DATA = json.loads(FIXTURE.read_text(encoding='utf-8'))
FRAMES = DATA['frames']
SNAPSHOTS = DATA['dashboard']
BEACONS = [f for f in FRAMES if f['role'] == 'beacon']
HK_FILES = [f for f in FRAMES if f['role'] == 'hk_file']
MIN_FRAMES = 100
MIN_BEACONS = 25
# 219 bytes until 2026-12-07 ~17:31Z, then 223 (EPS block 59 -> 63)
BEACON_LENS = (219, 223)
LEN_223 = 223
BEACON_SUBSYSTEMS = ['obdh', 'adcs', 'eps', 'ttc', 'mission_ctl']
HK_TAG = 0x39
# block unix time minus demod file time: -24..+29 s in 76 beacons (above
# +7 s only in five beacons of 2026-11-26/27; -24..+7 s from 2026-11-28 on)
CLOCK_WINDOW_S = (-30, 35)
U16 = 1 << 16
# the dashboard pane must sit within this many TTC tx counts of a frame
MAX_TX_GAP = 20
TX_PER_BEACON = 2
MAX_PAIR_S = 86400

# field -> (ham pane key, csum pane key)
EXACT = {
    'obdh_nb_of_scheduled_cmd': ('OBDH.NB_OF_SCHEDULED_CMD',) * 2,
    'obdh_nb_of_reset': ('OBDH.NB_OF_RESET',) * 2,
    'obdh_fat0_free_space_pct': ('OBDH.FAT0_FREE_SPACE',) * 2,
    'obdh_fat1_free_space_pct': ('OBDH.FAT1_FREE_SPACE',) * 2,
    'adcs_nb_of_reset': ('ADCS.NB_OF_RESET',) * 2,
    'eps_nb_of_reset': ('EPS.NB_OF_RESET',) * 2,
    'ttc_radio_rx_pkt_cntr': ('TTC.TTC_NET_STATUS.TTC_RADIO_RX_PKT_CNTR',
                              'TTC.NET_STATUS.TTC_RADIO_RX_PKT_CNTR'),
    'ttc_radio_rx_pkt_crc_fail_cntr': (
        'TTC.TTC_NET_STATUS.TTC_RADIO_RX_PKT_CRC_FAIL_CNTR',
        'TTC.NET_STATUS.TTC_RADIO_RX_PKT_CRC_FAIL_CNTR'),
    'ttc_radio_rx_pkt_format_fail': (
        'TTC.TTC_NET_STATUS.TTC_RADIO_RX_PKT_FORMAT_FAIL',
        'TTC.NET_STATUS.TTC_RADIO_RX_PKT_FORMAT_FAIL'),
    'ttc_nb_of_reset': ('TTC.NB_OF_RESET',) * 2,
    'mctl_nb_of_reset': ('MISSION_CTL.NB_OF_RESET',) * 2,
}
TX_KEY = ('TTC.TTC_NET_STATUS.TTC_RADIO_TX_PKT_CNTR',
          'TTC.NET_STATUS.TTC_RADIO_TX_PKT_CNTR')
TRACK = {
    'ttc_can_rx_pkt_cntr': ('TTC.TTC_NET_STATUS.TTC_CAN_RX_PKT_CNTR',
                            'TTC.NET_STATUS.TTC_CAN_RX_PKT_CNTR'),
    'ttc_can_tx_pkt_cntr': ('TTC.TTC_NET_STATUS.TTC_CAN_TX_PKT_CNTR',
                            'TTC.NET_STATUS.TTC_CAN_TX_PKT_CNTR'),
}
PANES = {'ham': 0, 'csum': 1}

_HEATER = 'HEATER_THERMAL_CTL_SENSORS_'

# Fast fields, named 2026-12-07 on exact tx-gap-0 pairs only (8 in the
# fixture). field -> (ham pane key or None, csum pane key). Scaled fields are
# the ksy instances; they must equal the dashboard to its displayed digits.
_ADCS_G, _ADCS_M = 'GYRO_MEAS.ADCS_GYRO_MEAS_', 'MAG_MEAS.ADCS_MAG_MEAS_'
_RW = 'RW_SPEED_MEAS.wheel_speed_nb_'
FAST = {
    'adcs_point_err_deg': ('ADCS.ADCS_POINT_ERR', 'ADCS.POINT_ERR'),
    **{f'adcs_gyro_{a}': (f'ADCS.ADCS_{_ADCS_G}{a.upper()}',
                          f'ADCS.{_ADCS_G}{a.upper()}') for a in 'xyz'},
    **{f'adcs_mag_{a}': (f'ADCS.ADCS_{_ADCS_M}{a.upper()}',
                         f'ADCS.{_ADCS_M}{a.upper()}') for a in 'xyz'},
    **{f'adcs_rw{n}_rpm': (f'ADCS.ADCS_{_RW}{n}', f'ADCS.{_RW}{n}')
       for n in (1, 2, 3)},
    'eps_bms_current': (None, 'EPS.BMS_CURRENT'),
    'eps_dod': ('EPS.DOD', 'EPS.BMS_DOD'),
    # ham pane EPS.CURRENT is a different quantity (176/188 vs 369..825)
    'eps_bus_current': (None, 'EPS.DISTRIB_MAIN_POWER_BUS_CURRENT_MEAS'),
    # temperatures: matched both panes on the first snapshot at tx gap 2/14,
    # but they drift over MAX_TX_GAP counts (TEMP_PA by 3), so gap 0 only
    'adcs_som_temperature': ('ADCS.SOM_TEMPERATURE',) * 2,
    'ttc_temp_pa': ('TTC.TEMP_PA', 'TTC.RADIO_TEMP'),
    'ttc_som_temperature': ('TTC.SOM_TEMPERATURE',) * 2,
    'mctl_som_temperature': ('MISSION_CTL.SOM_TEMPERATURE',) * 2,
    # first named 2026-12-05 under the near-pair rule (one gap-0 pair); now
    # exact at 3 (bms) or 8 gap-0 pairs, so the strict rule covers them
    'eps_bms_voltage': (None, 'EPS.BMS_VOLTAGE'),
    'eps_bus_voltage': ('EPS.VOLTAGE', 'EPS.DISTRIB_MAIN_POWER_BUS_VOLTAGE_MEAS'),
    'eps_heater_bat_1': (f'EPS.EPS_{_HEATER}BAT.MEAS_1', f'EPS.{_HEATER}BAT.MEAS_1'),
    'eps_heater_bat_2': (f'EPS.EPS_{_HEATER}BAT.MEAS_2', f'EPS.{_HEATER}BAT.MEAS_2'),
    'eps_heater_sband_1': (f'EPS.EPS_{_HEATER}SBAND.MEAS_1_CONT',
                           f'EPS.{_HEATER}SBAND.MEAS_1_CONT'),
    'eps_heater_sband_2': (f'EPS.EPS_{_HEATER}SBAND.MEAS_2_ANT',
                           f'EPS.{_HEATER}SBAND.MEAS_2_ANT'),
    'eps_heater_rw_1': (f'EPS.EPS_{_HEATER}RW.MEAS_1', f'EPS.{_HEATER}RW.MEAS_1'),
    'eps_heater_rw_2': (f'EPS.EPS_{_HEATER}RW.MEAS_2', f'EPS.{_HEATER}RW.MEAS_2'),
}
# 219-byte EPS fields whose item in the 223-byte EPS block is not yet proven
# (heater_bat_1 read one value, 16 degC, at every 223-byte gap-0 pair)
NOT_IN_223 = {'eps_heater_bat_1'}
# EPS fields named on the 223-byte beacon (eps_beacon_223), each needing
# >= 2 exact tx-gap-0 pairs on 223-byte beacons with >= 2 nonzero values
_SP_Y = 'CONTROL_SP_MEAS.SP_Y_VOLTAGE'
FAST_223 = {
    **{f: FAST[f] for f in (
        'eps_bms_voltage', 'eps_bms_current', 'eps_dod', 'eps_bus_voltage',
        'eps_bus_current', 'eps_heater_bat_2', 'eps_heater_rw_1',
        'eps_heater_rw_2', 'eps_heater_sband_1', 'eps_heater_sband_2')},
    'eps_sp_y_voltage': (f'EPS.EPS_{_SP_Y}', f'EPS.{_SP_Y}'),
}
MIN_223_PAIRS = 2
IN_RATE_SHARE = 0.9   # panes inside the beacon-to-beacon rate range
MIN_FAST_PAIRS = 3      # bms/bus current: csum pane only, 3 gap-0 pairs


def _frame_id(frame):
    return f'{frame["observation_id"]}-{frame["payload_demod_url"][-19:]}'


def _parse(frame):
    return getattr(decoder, 'Robusta3a').from_bytes(
        bytes.fromhex(frame['frame_hex']))


def _fields(frame):
    return _fields_of(frame['frame_hex'])


@functools.lru_cache(maxsize=None)
def _fields_of(frame_hex):
    # decoded once per distinct frame: _beacons_by_time() runs in every
    # dashboard test and re-decoding all beacons each time made the file
    # take 5.5 min (1943 tests)
    return load_objects(decoder, 'Robusta3a', bytes.fromhex(frame_hex))


def _rx(frame):
    return datetime.datetime.fromisoformat(
        frame['time'].replace('Z', '+00:00')).timestamp()


def _num(text):
    return int(re.match(r'-?\d+', text).group())


def _when(text):
    text = text.replace(' UTC', '+00:00').replace(' ', 'T')
    return datetime.datetime.fromisoformat(text).timestamp()


@functools.lru_cache(maxsize=None)
def _beacons_by_time():
    """Distinct beacons (a beacon heard twice counts once), time order."""
    seen, out = set(), []
    for f in sorted(BEACONS, key=_rx):
        if f['frame_hex'] in seen:
            continue
        seen.add(f['frame_hex'])
        out.append((f, _fields(f)))
    return out


def _consecutive():
    """Pairs of beacons sent back to back (tx counter step of one beacon)."""
    rows = _beacons_by_time()
    return [(a, b) for (_, a), (_, b) in zip(rows, rows[1:])
            if b['ttc_radio_tx_pkt_cntr'] - a['ttc_radio_tx_pkt_cntr']
            == TX_PER_BEACON]


def _panes():
    for snap in SNAPSHOTS:
        for pane, idx in PANES.items():
            if pane in snap['panes'] and TX_KEY[idx] in snap['panes'][pane]:
                yield pane, idx, snap['panes'][pane]


def _pane_time(pane, values):
    """csum pane: onboard measurement time; ham pane: ground receive time"""
    key = 'GENERAL.measurement_date' if pane == 'csum' else 'GENERAL.timestamp'
    return _when(values[key])


def _nearest(tx, when, ttc_resets):
    """Beacon with the nearest tx count, within a day of the pane (the u16
    counter wraps about weekly) and from the same TTC boot (the tx counter
    restarts at an onboard reset, as on 2026-12-07 ~17:31Z)"""
    return min(((f, r) for f, r in _beacons_by_time()
                if abs(_rx(f) - when) < MAX_PAIR_S
                and r['ttc_nb_of_reset'] == ttc_resets),
               key=lambda fr: abs(fr[1]['ttc_radio_tx_pkt_cntr'] - tx),
               default=(None, None))


def _pair(pane, idx, values):
    """(frame, decoded fields, tx gap pane - frame) for one dashboard pane;
    (None, None, None) when no beacon of the same TTC boot is near"""
    tx = _num(values[TX_KEY[idx]])
    frame, result = _nearest(tx, _pane_time(pane, values),
                             _num(values['TTC.NB_OF_RESET']))
    if frame is None:
        return None, None, None
    return frame, result, tx - result['ttc_radio_tx_pkt_cntr']


# A csum pane carries the onboard measurement time; at every true tx-gap-0
# pair it equals one of the beacon's block clocks to the second. The csum
# pane of 2026-12-07 19:11:36Z shows tx 4799 but its ADCS values are another
# beacon's and its time is 9-17 s from every block clock of beacon 4799.
SAME_BEACON_S = 2
_CLOCKS = ('obdh_unix_time', 'adcs_unix_time', 'eps_unix_time',
           'ttc_unix_time', 'mctl_unix_time')


def _same_beacon(pane, values, result):
    if pane != 'csum':
        return True
    when = _pane_time(pane, values)
    return min(abs(when - result[c]) for c in _CLOCKS) <= SAME_BEACON_S


def test_fixture_has_enough_credited_frames():
    """
    The fixture holds real frames, each with its observation credited,
    and at least one dashboard snapshot
    """
    assert len(FRAMES) >= MIN_FRAMES
    assert len(BEACONS) >= MIN_BEACONS
    assert SNAPSHOTS
    for frame in FRAMES:
        assert frame['observation_url'].startswith(
            'https://network.satnogs.org/observations/')


@pytest.mark.parametrize('frame', FRAMES, ids=_frame_id)
def test_every_frame_decodes(frame):
    """
    Every fixture frame decodes, AX.25 FX6FRD -> F4KJX, and every listed
    field has a plain type
    """
    result = _fields(frame)

    assert check_type(result) == len(result)
    assert result['dest_callsign'] == 'F4KJX '
    assert result['src_callsign'] == 'FX6FRD'


def test_rejects_other_callsign():
    """
    A frame from another AX.25 source is not decoded as ROBUSTA-3A
    """
    raw = bytearray.fromhex(FRAMES[0]['frame_hex'])
    raw[7] = ord('X') << 1
    with pytest.raises(Exception):
        getattr(decoder, 'Robusta3a').from_bytes(bytes(raw))


@pytest.mark.parametrize('frame', BEACONS, ids=_frame_id)
def test_beacon_holds_five_subsystem_blocks(frame):
    """
    A packet type 5 beacon is 219 or 223 bytes and holds one block per subsystem,
    all decoded
    """
    parsed = _parse(frame)
    blocks = [r.body for r in parsed.body.records if r.tag == 0x30]
    result = _fields(frame)

    assert len(bytes.fromhex(frame['frame_hex'])) in BEACON_LENS
    assert 'eps_bms_voltage' in result
    assert parsed.packet_type == 5
    assert [b.subsystem.name for b in blocks] == BEACON_SUBSYSTEMS
    assert 'mctl_nb_of_reset' in result and 'obdh_nb_of_reset' in result


@pytest.mark.parametrize('frame', HK_FILES, ids=_frame_id)
def test_hk_file_name_prefix_is_the_subsystem_id(frame):
    """
    In stored-housekeeping frames, the "NN_xxxxx.HK" name prefix equals
    the subsystem id of every block in the frame
    """
    records = _parse(frame).body.records
    # body = ASCII name "NN_xxxxx.HK", then 10 bytes not named
    name = records[0].body.data.split(b'.HK')[0].decode('ascii') + '.HK'
    blocks = [r.body for r in records if r.tag == 0x30]

    assert records[0].tag == HK_TAG
    assert re.fullmatch(r'\d\d_[0-9A-F]+\.HK', name)
    assert blocks
    for block in blocks:
        assert block.subsystem.value == int(name[:2])


@pytest.mark.parametrize('frame', BEACONS, ids=_frame_id)
def test_unix_time_sits_just_before_reception(frame):
    """
    Every block's unix time is a few seconds before the SatNOGS demod
    file time
    """
    result = _fields(frame)
    rx = _rx(frame)

    for sub in ('obdh', 'adcs', 'eps', 'ttc', 'mctl'):
        lag = result[f'{sub}_unix_time'] - rx
        assert CLOCK_WINDOW_S[0] <= lag <= CLOCK_WINDOW_S[1], (sub, lag)


def test_ttc_packet_counters_count_up():
    """
    Radio tx counter only steps forward (u16, wraps) and rx never falls
    across passes and days; no CRC or
    format failures are reported
    """
    rows = [r for _, r in _beacons_by_time()]
    # both counters restart at a TTC reset (2026-12-07 ~17:31Z), so they are
    # checked within one TTC boot
    boots = {}
    for r in rows:
        boots.setdefault(r['ttc_nb_of_reset'], []).append(r)

    assert len(boots) >= 2
    for boot in boots.values():
        tx = [r['ttc_radio_tx_pkt_cntr'] for r in boot]
        rx = [r['ttc_radio_rx_pkt_cntr'] for r in boot]
        # u16 counter that wraps: every step between distinct beacons is
        # forward (under half the range); beacons are days apart at most
        steps = [(b - a) % U16 for a, b in zip(tx, tx[1:])]
        assert all(0 < s < U16 // 2 for s in steps)
        assert rx == sorted(rx)
    assert {r['ttc_radio_rx_pkt_crc_fail_cntr'] for r in rows} == {0}
    assert {r['ttc_radio_rx_pkt_format_fail'] for r in rows} == {0}


@pytest.mark.parametrize('field', sorted(EXACT))
def test_field_equals_the_dashboard(field):
    """
    The beacon nearest each dashboard pane (by TTC tx counter) carries the
    value the dashboard shows
    """
    checked = 0
    for pane, idx, values in _panes():
        _, result, gap = _pair(pane, idx, values)
        if gap is None or not 0 <= gap <= MAX_TX_GAP:
            continue
        assert result[field] == _num(values[EXACT[field][idx]])
        checked += 1
    assert checked >= 1


def test_dashboard_tx_counter_follows_onboard_time():
    """
    The dashboard tx counter is the frame tx counter carried forward at
    the beacon rate: seconds per count between the nearest frame and the
    pane are never faster than consecutive beacons, and nearly all fall
    inside their range
    """
    rows = _beacons_by_time()
    rates = [(b['ttc_unix_time'] - a['ttc_unix_time']) / TX_PER_BEACON
             for a, b in _consecutive()]
    per_count = []
    for pane, idx, values in _panes():
        frame, result, gap = _pair(pane, idx, values)
        if gap is None or not 0 < gap <= MAX_TX_GAP:
            continue
        # csum pane: onboard measurement time; ham pane: ground receive
        # time, compared with the frame's own SatNOGS reception time
        ref = result['ttc_unix_time'] if pane == 'csum' else _rx(frame)
        per_count.append(((_pane_time(pane, values) - ref) / gap, pane, gap))
    # The counter counts packets sent, so a skipped or late beacon stretches
    # the time without moving the count (csum 2026-12-06 00:36:13: one step
    # took 39 s). A pane can be late, never early, and most sit in range.
    inside = [r for r, _, _ in per_count if min(rates) <= r <= max(rates)]

    assert rows and per_count
    assert all(r >= min(rates) for r, _, _ in per_count), per_count
    assert len(inside) >= IN_RATE_SHARE * len(per_count)


@pytest.mark.parametrize('field', sorted(TRACK))
def test_can_counter_lies_on_the_frame_track(field):
    """
    The dashboard CAN counter equals the nearest frame's value advanced by
    the tx gap at a per-count step inside the range seen between
    consecutive beacons (u16, wraps)
    """
    steps = [((b[field] - a[field]) % U16) / TX_PER_BEACON
             for a, b in _consecutive()]
    checked = 0
    for pane, idx, values in _panes():
        _, result, gap = _pair(pane, idx, values)
        if gap is None or not 0 < gap <= MAX_TX_GAP:
            continue
        step = ((_num(values[TRACK[field][idx]]) - result[field]) % U16) / gap
        assert min(steps) <= step <= max(steps), (field, step, gap)
        checked += 1
    assert checked >= 1


def _shown(text):
    """(value, decimals) of a dashboard number as displayed"""
    m = re.match(r'-?\d+(?:\.(\d+))?', text.strip())
    return float(m.group()), len(m.group(1) or '')


def _gap0(field):
    """(dashboard text, decoded value) for every pane at tx gap 0"""
    for pane, idx, values in _panes():
        key = FAST[field][idx]
        if key is None or key not in values:
            continue
        frame, result, gap = _pair(pane, idx, values)
        if gap != 0 or not _same_beacon(pane, values, result):
            continue
        if field not in result and _is_223(frame) and field in NOT_IN_223:
            continue
        yield values[key], result[field]


def _is_223(frame):
    return len(bytes.fromhex(frame['frame_hex'])) == LEN_223


@pytest.mark.parametrize('field', sorted(FAST))
def test_fast_field_equals_the_dashboard_at_gap_0(field):
    """
    Every pane carrying the same TTC tx count as a beacon shows the beacon's
    value, to the digits the dashboard displays
    """
    pairs = list(_gap0(field))

    assert len(pairs) >= MIN_FAST_PAIRS
    for text, got in pairs:
        want, dec = _shown(text)
        assert abs(got - want) <= 0.5 * 10 ** -dec + 1e-9, (text, got)


@pytest.mark.parametrize('field', sorted(FAST))
def test_fast_field_matches_are_not_one_constant(field):
    """
    The gap-0 matches cover at least two different nonzero values, so a
    constant or all-zero field cannot pass by coincidence
    """
    nonzero = {text for text, _ in _gap0(field) if _shown(text)[0] != 0}

    assert len(nonzero) >= 2


# 223-byte beacon, PE0SAT-31, SatNOGS obs 15607267, 2026-12-07 ~17:32Z: the
# beacon grew 4 bytes. OBDH/ADCS/TTC/MCTL blocks keep their proven length and
# layout; the EPS block grew (59 -> 63) and must stay raw, not mis-decode.
BEACON_223 = bytes.fromhex(
    '8c689694b040e08cb06c8ca488e103f08302ec0005301600016b16ee0301000607'
    '00050800 0cf205f8f62ff755303900026b16ee0602000105 00ff0908be15003aff'
    'e9014016fb54f735f8491780008000800080008000800044f3cbf7dff13ff20287fa'
    '11ff0023303f00036b16ee020b1e0d0cfc200d010e84081b000000000000000000'
    '0000002f1db03003c237101038010139eaea5a106e026f000170000055 92f26e17ff'
    '0036302200046b16ee066200290 0cb04fc004400000000360cfa11ff0043f2040e0b'
    '00000000301000 0b6b16edfdff00b0fa160201f200c3'.replace(' ', ''))


def test_223_byte_beacon_decodes_its_eps_block():
    """
    The unchanged blocks decode with the proven layout (wheel speeds read as
    s16) and the 63-byte EPS block with the 223-byte layout, the 0x0e item
    shifting every later item by 3 bytes
    """
    parsed = getattr(decoder, 'Robusta3a').from_bytes(BEACON_223)
    fields = load_objects(decoder, 'Robusta3a', BEACON_223)

    assert len(BEACON_223) == LEN_223
    assert (fields['adcs_rw1_rpm'], fields['adcs_rw2_rpm'],
            fields['adcs_rw3_rpm']) == (-3125, -2081, -3777)
    assert 'ttc_radio_tx_pkt_cntr' in fields
    record = parsed.body.records[2]
    assert record.len == 63 and record.body.subsystem.value == 3
    # 0b 1e0d | 0c fc20 | 0d 01 | 0e 8408 | 1b ... | 2f 1db0 | 30 03c2 |
    # 37 10 10 | 38 01 01 | 39 ea ea | ... | f2 6e17
    assert (fields['eps_bms_voltage'], fields['eps_bms_current'],
            fields['eps_dod']) == (7693, -992, 1)
    assert (fields['eps_bus_voltage'], fields['eps_bus_current']) == (7600, 962)
    assert (fields['eps_heater_bat_2'], fields['eps_heater_rw_1'],
            fields['eps_heater_rw_2']) == (16, 1, 1)
    assert (fields['eps_heater_sband_1'],
            fields['eps_heater_sband_2']) == (-22, -22)
    assert fields['eps_sp_y_voltage'] == 0
    assert fields['eps_nb_of_reset'] == 0x6e17
    assert 'eps_heater_bat_1' not in fields


def _gap0_223(field):
    """(dashboard text, decoded value) at tx gap 0 on 223-byte beacons"""
    for pane, idx, values in _panes():
        key = FAST_223[field][idx]
        if key is None or key not in values:
            continue
        frame, result, gap = _pair(pane, idx, values)
        if gap == 0 and _is_223(frame) and _same_beacon(pane, values, result):
            yield values[key], result[field]


@pytest.mark.parametrize('field', sorted(FAST_223))
def test_223_eps_field_equals_the_dashboard_at_gap_0(field):
    """
    On 223-byte beacons each named EPS field shows the dashboard value at
    every exact tx-gap-0 pane, over at least two different nonzero values
    """
    pairs = list(_gap0_223(field))
    nonzero = {text for text, _ in pairs if _shown(text)[0] != 0}

    assert len(pairs) >= MIN_223_PAIRS
    assert len(nonzero) >= 2
    for text, got in pairs:
        want, dec = _shown(text)
        assert abs(got - want) <= 0.5 * 10 ** -dec + 1e-9, (text, got)


def test_csum_pane_with_a_foreign_clock_is_not_a_gap_0_pair():
    """
    The csum pane of 2026-12-07 19:11:36Z carries tx 4799 but another
    beacon's values; the block-clock check keeps it out of the gap-0 pairs
    """
    hits = []
    for pane, idx, values in _panes():
        if pane == 'csum' and _num(values[TX_KEY[idx]]) == 4799:
            frame, result, gap = _pair(pane, idx, values)
            hits.append((gap, _same_beacon(pane, values, result),
                         result['adcs_rw1_rpm'], _num(values['ADCS.RW_SPEED_MEAS.wheel_speed_nb_1'])))

    assert hits
    for gap, same, rw_frame, rw_pane in hits:
        assert gap == 0 and not same and rw_frame != rw_pane
