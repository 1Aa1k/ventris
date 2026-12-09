"""
`pytest` testing framework file for BISONSAT (NORAD 40974), ksy/bisonsatv2
Frames: tests/fixtures/bisonsat_frames.json, real frames from public
SatNOGS Network observations 2018-2026 (CC BY-SA, credited per frame in
the fixture), built by telemetry/bisonsat_fixture.py.
The layout is the operator's published 124-byte beacon record at frame
byte 23. Only table fields whose behaviour real frames show are named
(evidence: reports/bisonsat.md), and these tests check that behaviour
against things outside the frame: SatNOGS reception time and SGP4 Earth
shadow (stored per frame in the fixture with the time to the shadow edge).
"""
import collections
import datetime
import json
import pathlib
import statistics

import pytest

from satnogsdecoders import decoder
from tests.shared_methods import check_type, load_objects

FIXTURE = pathlib.Path(__file__).resolve().parent / 'fixtures' / \
    'bisonsat_frames.json'
FRAMES = json.loads(FIXTURE.read_text(encoding='utf-8'))['frames']
BEACON_LEN = 147
MIN_BEACONS = 200
PREFIX = bytes.fromhex('50000000000100')
TICKS_PER_S = 100.0
TICKS_PER_RTC_S = (99.98, 100.005)   # 99.993..99.995 seen in-pass
TICK_RTC_AGREE_S = 0.5               # ticks/100 vs RTC within a pass
RTC_RATE = (0.99, 1.01)              # RTC s per reception s, pass pairs
RTC_PAIR_GAP_S = (3600, 5 * 86400)
RTC_PAIR_SHARE = 0.9                 # 106 of 108 pairs in the sample
EDGE_S = 90                          # penumbra + one beacon period
SHADOW_ALL_1023_SHARE = 0.95         # 245 of 247 in the sample
ADC_MAX = 1023
PANEL_CURRENTS = ('y_plus', 'x_minus', 'x_plus', 'z_plus', 'y_minus',
                  'z_minus')
PAIR_VOLTAGES = ('y_pair', 'x_pair', 'z_pair')
PANEL_TEMPS = ('y_plus', 'x_plus', 'y_minus', 'z_minus')
TEMP_RHO_MIN = 0.6                   # 0.87..0.99 over the whole sample
MIN_RHO_FRAMES = 20
BAT_V_RANGE = (7.0, 8.6)             # 2-cell Li-ion
BAT_V_AGREE = 0.1                    # p05..p95 of the gap: -0.04..0.03 V
BAT_T_AGREE_ADC = 5                  # p05..p95: -1..3
AGREE_SHARE = 0.95


def _frame_id(frame):
    return f'{frame["observation_id"]}-{frame["payload_demod_url"][-19:]}'


def _parse(frame):
    return getattr(decoder, 'Bisonsatv2').from_bytes(bytes.fromhex(
        frame['frame_hex']))


def _rx(frame):
    return datetime.datetime.fromisoformat(
        frame['time'].replace('Z', '+00:00')).timestamp()


def _beacons():
    return [(f, _parse(f)) for f in FRAMES
            if len(f['frame_hex']) // 2 == BEACON_LEN]


def _rtc(beacon):
    whole = datetime.datetime(
        2000 + beacon.rtc_year, beacon.rtc_month, beacon.rtc_day,
        beacon.rtc_hour, beacon.rtc_minute, beacon.rtc_second,
        tzinfo=datetime.timezone.utc).timestamp()
    return whole + beacon.rtc_hundredths / 100


def _far_from_edge(frame):
    since, until = frame['s_since_shadow_edge'], frame['s_to_shadow_edge']
    return since is not None and since > EDGE_S and \
        (until is None or until > EDGE_S)


def _ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == \
                values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = (i + j) / 2
        i = j + 1
    return ranks


def _spearman(a, b):
    ra, rb = _ranks(a), _ranks(b)
    ma, mb = statistics.mean(ra), statistics.mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = (sum((x - ma) ** 2 for x in ra) *
           sum((y - mb) ** 2 for y in rb)) ** 0.5
    return num / den


def test_fixture_has_enough_credited_frames():
    """
    The fixture holds real beacons, each with its observation credited
    """
    assert len(_beacons()) >= MIN_BEACONS
    for frame in FRAMES:
        assert frame['observation_url'].startswith(
            'https://network.satnogs.org/observations/')


@pytest.mark.parametrize('frame', FRAMES, ids=_frame_id)
def test_every_frame_decodes(frame):
    """
    Every fixture frame decodes, AX.25 N7SKC -> WH2XPM UI, and every
    listed field has a plain type; a beacon carries "BEA" + "WH2XPM"
    """
    raw = bytes.fromhex(frame['frame_hex'])
    result = load_objects(decoder, 'Bisonsatv2', raw)

    assert check_type(result) == len(result)
    assert result['dest_callsign'] == 'WH2XPM'
    assert result['src_callsign'] == 'N7SKC '
    assert (result['ctl'], result['pid']) == (0x03, 0xf0)
    if len(raw) == BEACON_LEN:
        assert result['preamble'] == 'BEA'
        assert result['beacon_callsign'] == 'WH2XPM'


def test_fragments_are_not_beacons():
    """
    Short frames with the BISONSAT header decode without a beacon
    """
    short = [f for f in FRAMES if len(f['frame_hex']) // 2 != BEACON_LEN]
    assert short
    for frame in short:
        assert getattr(_parse(frame), 'beacon', None) is None


def test_prefix_is_constant():
    """
    The 7 bytes before the record, which the table does not describe, are
    the same in every beacon 2018-2026
    """
    for _, parsed in _beacons():
        assert parsed.unknown_16 == PREFIX


def test_rejects_other_callsign():
    """
    A frame for another AX.25 destination is not decoded as BISONSAT
    """
    raw = bytearray.fromhex(_beacons()[0][0]['frame_hex'])
    raw[0] = ord('X') << 1
    with pytest.raises(Exception):
        getattr(decoder, 'Bisonsatv2').from_bytes(bytes(raw))


def test_rtc_is_a_valid_date_running_at_one_second_per_second():
    """
    The masked BCD RTC is a valid date in every beacon, and between
    passes an hour to five days apart it advances one second per second
    of reception time (it is set years behind UTC, so only its rate is
    checked)
    """
    seq = sorted(((_rx(f), _rtc(p.beacon)) for f, p in _beacons()))
    rates = [(rb - ra) / (tb - ta) for (ta, ra), (tb, rb) in zip(seq, seq[1:])
             if RTC_PAIR_GAP_S[0] < tb - ta < RTC_PAIR_GAP_S[1]]
    assert len(rates) >= 20
    good = sum(RTC_RATE[0] < r < RTC_RATE[1] for r in rates)
    assert good / len(rates) >= RTC_PAIR_SHARE


def test_os_ticks_count_hundredths_of_an_rtc_second():
    """
    Within a pass os_ticks advances 100 per RTC second (the RTC carries
    hundredths): ticks / 100 and the BCD RTC agree to half a second
    between the first and last beacon, and it advances 100 per second of
    reception time
    """
    by_obs = collections.defaultdict(list)
    for frame, parsed in _beacons():
        by_obs[frame['observation_id']].append((frame, parsed.beacon))
    per_rtc, per_rx, d_rtcs = [], [], []
    for seq in by_obs.values():
        if len(seq) < 2:
            continue
        (fa, a), (fb, b) = seq[0], seq[-1]
        d_rtc = _rtc(b) - _rtc(a)
        if d_rtc <= 0 or b.os_ticks <= a.os_ticks:
            continue
        per_rtc.append((b.os_ticks - a.os_ticks) / d_rtc)
        d_rtcs.append(d_rtc)
        if _rx(fb) > _rx(fa):
            per_rx.append((b.os_ticks - a.os_ticks) / (_rx(fb) - _rx(fa)))
    assert len(per_rtc) >= 20
    med = statistics.median(per_rtc)
    close = sum(abs(r - TICKS_PER_S) * d < TICKS_PER_S * TICK_RTC_AGREE_S
                for r, d in zip(per_rtc, d_rtcs))
    assert close / len(per_rtc) >= RTC_PAIR_SHARE
    assert TICKS_PER_RTC_S[0] < med < TICKS_PER_RTC_S[1]
    assert abs(statistics.median(per_rx) - TICKS_PER_S) < 1.0


def _panel_words(beacon):
    return [getattr(beacon, f'{p}_current_adc') for p in PANEL_CURRENTS] + \
        [getattr(beacon, f'{p}_voltage_adc') for p in PAIR_VOLTAGES]


def test_panel_words_are_dead_in_shadow_and_live_in_sun():
    """
    In SGP4 Earth shadow, away from the edge, the six panel currents and
    three pair voltages all read 1023 (no output); in sunlight every
    beacon has at least one panel current below 1023
    """
    dark = [p.beacon for f, p in _beacons()
            if f['sgp4_shadow'] is True and _far_from_edge(f)]
    lit = [p.beacon for f, p in _beacons()
           if f['sgp4_shadow'] is False and _far_from_edge(f)]
    assert len(dark) >= 20 and len(lit) >= 20
    dead = sum(all(w == ADC_MAX for w in _panel_words(b)) for b in dark)
    assert dead / len(dark) >= SHADOW_ALL_1023_SHARE
    for b in lit:
        assert any(getattr(b, f'{p}_current_adc') < ADC_MAX
                   for p in PANEL_CURRENTS)


@pytest.mark.parametrize('panel', PANEL_TEMPS)
def test_panel_temperature_cools_through_shadow(panel):
    """
    Each live panel temperature, through the published equation, falls
    the longer the satellite has been in shadow
    """
    pairs = [(f['s_since_shadow_edge'],
              getattr(p.beacon, f'{panel}_temperature_c'))
             for f, p in _beacons()
             if f['sgp4_shadow'] is True and _far_from_edge(f)]
    assert len(pairs) >= MIN_RHO_FRAMES
    rho = _spearman([t for t, _ in pairs], [v for _, v in pairs])
    assert rho <= -TEMP_RHO_MIN


def test_battery_voltages_agree_through_two_equations():
    """
    bat0 and bat1 voltage words, through their two different published
    equations, give the same 2-cell Li-ion voltage
    """
    beacons = [p.beacon for _, p in _beacons()]
    gaps = [b.bat1_full_voltage_v - b.bat0_full_voltage_v for b in beacons]
    agree = sum(abs(g) <= BAT_V_AGREE for g in gaps) / len(gaps)
    assert agree >= AGREE_SHARE
    in_range = sum(BAT_V_RANGE[0] <= b.bat1_full_voltage_v <= BAT_V_RANGE[1]
                   for b in beacons) / len(beacons)
    assert in_range >= AGREE_SHARE


def test_battery_voltage_falls_through_shadow():
    """
    Battery voltage drops the longer the satellite has been in shadow
    (discharge)
    """
    pairs = [(f['s_since_shadow_edge'], p.beacon.bat0_full_voltage_v)
             for f, p in _beacons()
             if f['sgp4_shadow'] is True and _far_from_edge(f)]
    assert len(pairs) >= MIN_RHO_FRAMES
    assert _spearman([t for t, _ in pairs], [v for _, v in pairs]) < 0


def test_battery_temperatures_agree():
    """
    The two battery temperature words read the same within a few counts
    """
    beacons = [p.beacon for _, p in _beacons()]
    agree = sum(abs(b.bat1_temperature_adc - b.bat0_temperature_adc)
                <= BAT_T_AGREE_ADC for b in beacons) / len(beacons)
    assert agree >= AGREE_SHARE
